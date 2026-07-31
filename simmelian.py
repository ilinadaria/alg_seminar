import argparse
from pathlib import Path

import networkx as nx
from tqdm import tqdm


parser = argparse.ArgumentParser()
parser.add_argument("--input", required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()


G = nx.read_graphml(args.input)
G = nx.Graph(G)
G.remove_edges_from(nx.selfloop_edges(G))

adj = {
    node: set(G.neighbors(node))
    for node in G.nodes()
}

for u, v in tqdm(G.edges()):
    triangle_strength = len(adj[u] & adj[v])

    G[u][v]["triangle_strength"] = triangle_strength
    G[u][v]["score"] = float(triangle_strength)


Path(args.output).parent.mkdir(parents=True, exist_ok=True)
nx.write_graphml(G, args.output)

print("Saved:", args.output)
print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())