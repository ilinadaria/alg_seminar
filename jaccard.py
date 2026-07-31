import argparse
from pathlib import Path

import networkx as nx
from tqdm import tqdm


parser = argparse.ArgumentParser()
parser.add_argument("--input")
parser.add_argument("--output")
args = parser.parse_args()


G = nx.read_graphml(args.input)

G = nx.Graph(G)
G.remove_edges_from(nx.selfloop_edges(G))

G = nx.convert_node_labels_to_integers(
    G,
    label_attribute="original_id"
)


neighbors = {
    node: set(G.neighbors(node))
    for node in G.nodes()
}

for u, v in tqdm(G.edges()):
    u_neighbors = neighbors[u]
    v_neighbors = neighbors[v]

    common = u_neighbors & v_neighbors
    union = u_neighbors | v_neighbors

    if union:
        score = len(common) / len(union)
    else:
        score = 0.0

    G[u][v]["score"] = float(score)


Path(args.output).parent.mkdir(parents=True, exist_ok=True)
nx.write_graphml(G, args.output)


scores = [
    float(data["score"])
    for _, _, data in G.edges(data=True)
]