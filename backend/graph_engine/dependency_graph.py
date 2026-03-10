from __future__ import annotations

from typing import Any, Dict, List

import networkx as nx

from parser.terraform_parser import TerraformResource, extract_references_from_attributes


def build_dependency_graph(resources: List[TerraformResource]) -> nx.DiGraph:
    graph = nx.DiGraph()

    for r in resources:
        node_id = f"{r.resource_type}.{r.name}"
        graph.add_node(node_id, **r.attributes)

    for r in resources:
        src_id = f"{r.resource_type}.{r.name}"
        refs = extract_references_from_attributes(r.attributes)
        for ref in refs:
            if graph.has_node(ref):
                graph.add_edge(src_id, ref, type="reference")

        depends_on = r.attributes.get("depends_on", [])
        if isinstance(depends_on, list):
            for dep in depends_on:
                if isinstance(dep, str) and graph.has_node(dep):
                    graph.add_edge(src_id, dep, type="depends_on")

    return graph


def summarize_graph_for_ai(graph: nx.DiGraph) -> Dict[str, Any]:
    nodes = list(graph.nodes())
    edges = [{"source": u, "target": v, "type": graph.edges[u, v].get("type", "unknown")} for u, v in graph.edges()]

    public_exposure_candidates = [
        n for n in nodes if "0.0.0.0/0" in str(graph.nodes[n])
    ]

    return {
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": nodes[:200],
        "edges": edges[:500],
        "public_exposure_candidates": public_exposure_candidates[:100],
    }

