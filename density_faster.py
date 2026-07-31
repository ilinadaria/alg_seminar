import argparse
from pathlib import Path

import networkx as nx
from tqdm import tqdm


parser = argparse.ArgumentParser()
parser.add_argument("--input")
parser.add_argument("--output")
parser.add_argument("--with-triangle-part", action="store_true")
args = parser.parse_args()


G = nx.read_graphml(args.input)
G = nx.Graph(G)
G.remove_edges_from(nx.selfloop_edges(G))

G = nx.convert_node_labels_to_integers(
    G,
    label_attribute="original_id"
)


print("Building neighbor sets")

neighbors = {
    node: set(G.neighbors(node))
    for node in tqdm(G.nodes())
}

edges = list(G.edges())


print("Computing density scores")

for u, v in tqdm(edges):
    u_neighbors = neighbors[u]
    v_neighbors = neighbors[v]

    # Neighbors shared by u and v
    common = u_neighbors & v_neighbors

    # Neighbors belonging only to u or only to v
    only_u = u_neighbors - common - {v}
    only_v = v_neighbors - common - {u}


    # Density between only_u and common
    if only_u and common:
        edge_count = sum(
            len(neighbors[node] & common)
            for node in only_u
        )

        density_u_common = edge_count / (
            len(only_u) * len(common)
        )
    else:
        density_u_common = 0.0


    # Density between common and only_v
    if common and only_v:
        edge_count = sum(
            len(neighbors[node] & only_v)
            for node in common
        )

        density_common_v = edge_count / (
            len(common) * len(only_v)
        )
    else:
        density_common_v = 0.0


    # Density inside the common-neighbor set
    if len(common) >= 2:
        edges_twice = sum(
            len(neighbors[node] & common)
            for node in common
        )

        density_common = edges_twice / (
            len(common) * (len(common) - 1)
        )
    else:
        density_common = 0.0


    # Density between only_u and only_v
    if only_u and only_v:
        edge_count = sum(
            len(neighbors[node] & only_v)
            for node in only_u
        )

        density_u_v = edge_count / (
            len(only_u) * len(only_v)
        )
    else:
        density_u_v = 0.0


    score = (
        density_u_common
        + density_common_v
        + density_common
        + density_u_v
    )


    if args.with_triangle_part:
        total_neighbors = (
            len(only_u)
            + len(common)
            + len(only_v)
        )

        if total_neighbors == 0:
            triangle_part = 0.0
        else:
            triangle_part = len(common) / total_neighbors

        score += triangle_part


    G[u][v]["score"] = float(score)


Path(args.output).parent.mkdir(parents=True, exist_ok=True)
nx.write_graphml(G, args.output)


scores = [
    float(data["score"])
    for _, _, data in G.edges(data=True)
]