from langchain_neo4j import Neo4jGraph, GraphCypherQAChain
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import PromptTemplate
from config import QUERY_MODEL, LANGCHAIN_VERBOSE, ALLOW_DANGEROUS_CYPHER
import os
import pathlib

graph = Neo4jGraph(
    url=os.getenv("NEO4J_URI"),
    username=os.getenv("NEO4J_USER"),
    password=os.getenv("NEO4J_PASSWORD"),
)

def load_prompt_file(filename: str) -> str:
    prompt_path = pathlib.Path(__file__).parent.parent / "prompts" / filename
    with open(prompt_path, "r") as f:
        return f.read()


llm = ChatAnthropic(
    model=QUERY_MODEL,
    anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
)

CYPHER_PROMPT = PromptTemplate(
    input_variables=["schema", "question"],
    template=load_prompt_file("cypher.md")
)

QA_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template=load_prompt_file("qa.md")
)

chain = GraphCypherQAChain.from_llm(
    llm=llm,
    graph=graph,
    verbose=LANGCHAIN_VERBOSE,
    allow_dangerous_requests=ALLOW_DANGEROUS_CYPHER,
    cypher_prompt=CYPHER_PROMPT,
    qa_prompt=QA_PROMPT,
)


def query_graph(question: str) -> str:
    result = chain.invoke({"query": question})
    return result["result"]