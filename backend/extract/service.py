from anthropic import Anthropic
from db.neo4j import get_session
from config import EXTRACT_MODEL, MAX_TOKENS_EXTRACT, CHUNK_SIZE
import os
import json
import re

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def chunk_text(text: str, max_chars: int = CHUNK_SIZE) -> list[str]:
    chunks = []
    paragraphs = text.split("\n")
    current = ""

    for para in paragraphs:
        if len(current + para) > max_chars:
            if current:
                chunks.append(current.strip())
            current = para
        else:
            current += "\n" + para

    if current.strip():
        chunks.append(current.strip())

    return chunks


def get_existing_graph() -> tuple[list[str], list[str]]:
    with get_session() as session:
        nodes_result = session.run("MATCH (n:Entity) RETURN n")
        edges_result = session.run(
            "MATCH (a:Entity)-[r:RELATION]->(b:Entity) RETURN a.id AS source, r.type AS relation, b.id AS target"
        )

        nodes = [
            f"{r['n']['id']} ({r['n']['label']}, {r['n']['type']})"
            for r in nodes_result
        ]
        edges = [
            f"{r['source']} -[{r['relation']}]-> {r['target']}"
            for r in edges_result
        ]

    return nodes, edges


def save_graph(graph: dict):
    if not graph["nodes"] and not graph["edges"]:
        return

    with get_session() as session:
        for del_edge in graph.get("deletions", []):
            if not all([del_edge.get("source"), del_edge.get("target"), del_edge.get("relation")]):
                continue
            session.run(
                """MATCH (a:Entity {id: $source})-[r:RELATION {type: $relation}]->(b:Entity {id: $target})
                   DELETE r""",
                source=del_edge["source"],
                target=del_edge["target"],
                relation=del_edge["relation"],
            )

        for node in graph["nodes"]:
            session.run(
                """MERGE (n:Entity {id: $id})
                   SET n.label = $label, n.type = $type, n.description = $description""",
                id=node["id"],
                label=node["label"],
                type=node["type"],
                description=node.get("description", ""),
            )

        for edge in graph["edges"]:
            if not edge.get("source") or not edge.get("target"):
                continue
            session.run(
                """MATCH (a:Entity {id: $source})
                   MATCH (b:Entity {id: $target})
                   MERGE (a)-[:RELATION {type: $relation}]->(b)""",
                source=edge["source"],
                target=edge["target"],
                relation=edge["relation"],
            )


_extract_prompt_template = None


def load_extract_prompt() -> str:
    global _extract_prompt_template
    if _extract_prompt_template is None:
        import pathlib
        prompt_file = pathlib.Path(__file__).parent.parent / "prompts" / "extract.md"
        with open(prompt_file, "r") as f:
            _extract_prompt_template = f.read()
    return _extract_prompt_template


def build_prompt(chunk: str, existing_nodes: list[str], existing_edges: list[str]) -> str:
    template = load_extract_prompt()
    return template.format(
        nodes="\n".join(existing_nodes) if existing_nodes else "Noch keine vorhanden",
        edges="\n".join(existing_edges) if existing_edges else "Noch keine vorhanden",
        chunk=chunk,
    )


def extract_and_store(text: str, model: str = EXTRACT_MODEL, max_tokens: int = MAX_TOKENS_EXTRACT) -> dict:
    chunks = chunk_text(text)
    print(f"Text aufgeteilt in {len(chunks)} Chunks")

    existing_nodes, existing_edges = get_existing_graph()

    all_nodes = []
    all_edges = []
    all_deletions = []

    for i, chunk in enumerate(chunks):
        print(f"Verarbeite Chunk {i + 1}/{len(chunks)}")

        current_nodes = existing_nodes + [f"{n['id']} ({n['label']}, {n['type']})" for n in all_nodes]
        current_edges = existing_edges + [f"{e['source']} -[{e['relation']}]-> {e['target']}" for e in all_edges]

        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": build_prompt(chunk, current_nodes, current_edges)}],
        )

        raw = response.content[0].text if response.content[0].type == "text" else ""
        cleaned = re.sub(r"```json\n?|\n?```", "", raw).strip()

        try:
            graph = json.loads(cleaned)
            all_nodes.extend(graph.get("nodes", []))
            all_edges.extend(graph.get("edges", []))
            all_deletions.extend(graph.get("deletions", []))
        except json.JSONDecodeError:
            print(f"Chunk {i + 1} konnte nicht geparst werden – übersprungen")

    result = {"nodes": all_nodes, "edges": all_edges, "deletions": all_deletions}
    save_graph(result)
    return result