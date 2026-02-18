import { useEffect, useRef } from "react";
import cytoscape from "cytoscape";

export interface Graph {
  nodes: { id: string; label: string; type: string }[];
  edges: { source: string; target: string; relation: string }[];
}

interface Props {
  graph: Graph;
}

const typeColors: Record<string, string> = {
  Person: "#6366f1",
  Technologie: "#3b82f6",
  Skill: "#8b5cf6",
  Projekt: "#ec4899",
  Kunde: "#f59e0b",
  Arbeitgeber: "#f97316",
  Branche: "#06b6d4",
  Methode: "#10b981",
  Bildung: "#14b8a6",
  Ort: "#10b981",
  Datum: "#6366f1",
  Eigenschaft: "#a78bfa",
  Sprache: "#fbbf24",
  Sonstiges: "#94a3b8",
};

export default function GraphView({ graph }: Props) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!ref.current || !graph.nodes.length) return;

    const nodeIds = new Set(graph.nodes.map((n) => n.id));
    const validEdges = graph.edges.filter(
      (e) => nodeIds.has(e.source) && nodeIds.has(e.target),
    );

    const cy = cytoscape({
      container: ref.current,
      elements: [
        ...graph.nodes.map((n) => ({
          data: { id: n.id, label: n.label, type: n.type },
        })),
        ...validEdges.map((e, i) => ({
          data: {
            id: `e${i}`,
            source: e.source,
            target: e.target,
            label: e.relation,
          },
        })),
      ],
      style: [
        {
          selector: "node",
          style: {
            label: "data(label)",
            "background-color": (ele: any) =>
              typeColors[ele.data("type")] || "#94a3b8",
            color: "#fff",
            "text-valign": "center",
            "text-halign": "center",
            "font-size": "11px",
            width: 70,
            height: 70,
          },
        },
        {
          selector: "edge",
          style: {
            label: "data(label)",
            "curve-style": "bezier",
            "target-arrow-shape": "triangle",
            "line-color": "#cbd5e1",
            "target-arrow-color": "#cbd5e1",
            "font-size": "9px",
            color: "#64748b",
            "text-background-color": "#fff",
            "text-background-opacity": 1,
            "text-background-padding": "2px",
          },
        },
      ],
      layout: { name: "cose", padding: 30 } as any,
    });

    return () => cy.destroy();
  }, [graph]);

  return (
    <div
      ref={ref}
      className="w-full rounded-lg border border-base-300 mt-4"
      style={{ height: "400px" }}
    />
  );
}
