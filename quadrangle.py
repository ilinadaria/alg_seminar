import argparse
import math
from collections import defaultdict
from pathlib import Path

import networkx as nx
from tqdm import tqdm


parser = argparse.ArgumentParser()
parser.add_argument("--input", required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()


G = nx.read_graphml(args.input)

# Convert to a simple undirected graph
G = nx.Graph(G)
G.remove_edges_from(nx.selfloop_edges(G))
G.graph.clear()

edges = list(G.edges())

# Store quadrangle count for every edge
q_edge = {
    tuple(sorted((u, v))): 0
    for u, v in edges
}

neighbors = {
    node: set(G.neighbors(node))
    for node in G.nodes()
}

# Process lower-degree nodes first
order = sorted(
    G.nodes(),
    key=lambda node: G.degree[node]
)

rank = {
    node: index
    for index, node in enumerate(order)
}


print("Computing quadrangle counts")

for v in tqdm(order):
    possible_paths = defaultdict(list)

    for u in neighbors[v]:
        if rank[u] <= rank[v]:
            continue

        for w in neighbors[u]:
            if w == v:
                continue

            if rank[w] <= rank[v]:
                continue

            possible_paths[w].append(u)

    for w, middle_vertices in possible_paths.items():
        path_count = len(middle_vertices)

        if path_count < 2:
            continue

        for u in middle_vertices:
            q_edge[tuple(sorted((v, u)))] += path_count - 1
            q_edge[tuple(sorted((u, w)))] += path_count - 1


# Calculate total quadrangle count around each node
q_node = {
    node: 0
    for node in G.nodes()
}

for u, v in tqdm(edges):
    key = tuple(sorted((u, v)))
    quadrangle_count = q_edge[key]

    q_node[u] += quadrangle_count
    q_node[v] += quadrangle_count


# Calculate normalized quadrilateral weights
quad_weight = {}

print("Computing quadrilateral weights")

for u, v in tqdm(edges):
    key = tuple(sorted((u, v)))
    quadrangle_count = q_edge[key]

    denominator = math.sqrt(q_node[u] * q_node[v])

    if denominator == 0:
        weight = 0.0
    else:
        weight = quadrangle_count / denominator

    quad_weight[key] = weight

    G[u][v]["quadrangle_count"] = int(quadrangle_count)
    G[u][v]["quadrilateral_weight"] = float(weight)


# Rank each node's neighbors by quadrilateral weight
ranked_neighbors = {}

print("Ranking neighbors")

for u in tqdm(G.nodes()):
    node_neighbors = list(G.neighbors(u))

    node_neighbors.sort(
        key=lambda v: quad_weight[tuple(sorted((u, v)))],
        reverse=True
    )

    ranked_neighbors[u] = node_neighbors


# Calculate the final edge score
print("Computing final scores")

for u, v in tqdm(edges):
    u_neighbors = ranked_neighbors[u]
    v_neighbors = ranked_neighbors[v]

    max_k = min(len(u_neighbors), len(v_neighbors))

    best_score = 0.0

    prefix_u = set()
    prefix_v = set()
    common_count = 0

    for k in range(max_k):
        neighbor_u = u_neighbors[k]
        neighbor_v = v_neighbors[k]

        if neighbor_u not in prefix_u:
            if neighbor_u in prefix_v:
                common_count += 1

            prefix_u.add(neighbor_u)

        if neighbor_v not in prefix_v:
            if neighbor_v in prefix_u:
                common_count += 1

            prefix_v.add(neighbor_v)

        union_size = len(prefix_u) + len(prefix_v) - common_count

        if union_size == 0:
            current_score = 0.0
        else:
            current_score = common_count / union_size

        if current_score > best_score:
            best_score = current_score

    G[u][v]["score"] = float(best_score)


Path(args.output).parent.mkdir(parents=True, exist_ok=True)
nx.write_graphml(G, args.output)

scores = [
    float(data["score"])
    for _, _, data in G.edges(data=True)
]

print("Saved:", args.output)
print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())

if scores:
    print("Minimum score:", min(scores))
    print("Maximum score:", max(scores))