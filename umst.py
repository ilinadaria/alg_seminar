import argparse
from collections import defaultdict
from pathlib import Path

import networkx as nx


parser = argparse.ArgumentParser()
parser.add_argument("--input")
parser.add_argument("--output")
args = parser.parse_args()


G = nx.read_graphml(args.input)

score_attribute = "score"
precision = 12

parent = {
    node: node
    for node in G.nodes()
}


def find(node):
    while parent[node] != node:
        parent[node] = parent[parent[node]]
        node = parent[node]

    return node


def union(u, v):
    root_u = find(u)
    root_v = find(v)

    if root_u != root_v:
        parent[root_v] = root_u


# Group edges that have the same score
edges_by_score = defaultdict(list)

for u, v, data in G.edges(data=True):
    score = round(float(data[score_attribute]), precision)
    edges_by_score[score].append((u, v))


umst_edges = set()

print("Computing UMST")

# Process the strongest edges first
for score in sorted(edges_by_score, reverse=True):
    candidate_edges = []

    # Find edges that connect different components before merging anything
    for u, v in edges_by_score[score]:
        if find(u) != find(v):
            candidate_edges.append((u, v))

    # All equally strong candidate edges belong to the UMST
    for u, v in candidate_edges:
        key = tuple(sorted((u, v)))
        umst_edges.add(key)

    # Merge the connected components afterwards
    for u, v in candidate_edges:
        union(u, v)


# Build the backbone graph
B = nx.Graph()
B.add_nodes_from(G.nodes(data=True))

for u, v in umst_edges:
    edge_data = G.edges[u, v].copy()

    edge_data["in_threshold"] = False
    edge_data["in_umst"] = True

    B.add_edge(u, v, **edge_data)

B.graph.clear()


Path(args.output).parent.mkdir(parents=True, exist_ok=True)
nx.write_graphml(B, args.output)


if B.number_of_edges() > 0:
    largest_component = max(
        nx.connected_components(B),
        key=len
    )