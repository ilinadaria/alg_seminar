import argparse
from pathlib import Path
import networkx as nx


parser = argparse.ArgumentParser()
parser.add_argument("--input")
parser.add_argument("--output")
parser.add_argument("--ratio", type=float, default=0.5)
args = parser.parse_args()

G = nx.read_graphml(args.input)

edges = sorted(
    G.edges(data=True),
    key=lambda e: float(e[2]["score"]),
    reverse=True
)

keep_count = int(args.ratio * len(edges))

if args.ratio >= 1:
    kept = edges
elif args.ratio <= 0:
    kept = []
else:
    kept = edges[:max(1, keep_count)]

B = nx.Graph()
B.add_nodes_from(G.nodes(data=True))

for u, v, data in kept:
    B.add_edge(u, v, **data)

Path(args.output).parent.mkdir(parents=True, exist_ok=True)
nx.write_graphml(B, args.output)

print("Saved:", args.output)
print("Edges:", B.number_of_edges())