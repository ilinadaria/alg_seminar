import argparse
from pathlib import Path

import networkx as nx


parser = argparse.ArgumentParser()
parser.add_argument("--threshold")
parser.add_argument("--umst")
parser.add_argument("--output")
args = parser.parse_args()


threshold_graph = nx.read_graphml(args.threshold)
umst_graph = nx.read_graphml(args.umst)


B = nx.Graph()

# Add all nodes and their attributes
B.add_nodes_from(threshold_graph.nodes(data=True))
B.add_nodes_from(umst_graph.nodes(data=True))


# Add threshold edges
for u, v, data in threshold_graph.edges(data=True):
    edge_data = data.copy()

    edge_data["in_threshold"] = True
    edge_data["in_umst"] = False

    B.add_edge(u, v, **edge_data)


# Add UMST edges
for u, v, data in umst_graph.edges(data=True):
    if B.has_edge(u, v):
        B[u][v]["in_umst"] = True
    else:
        edge_data = data.copy()

        edge_data["in_threshold"] = False
        edge_data["in_umst"] = True

        B.add_edge(u, v, **edge_data)


B.graph.clear()


threshold_edges = 0
umst_edges = 0
both_edges = 0

for _, _, data in B.edges(data=True):
    in_threshold = str(data.get("in_threshold")).lower() == "true"
    in_umst = str(data.get("in_umst")).lower() == "true"

    if in_threshold:
        threshold_edges += 1

    if in_umst:
        umst_edges += 1

    if in_threshold and in_umst:
        both_edges += 1


Path(args.output).parent.mkdir(parents=True, exist_ok=True)
nx.write_graphml(B, args.output)
