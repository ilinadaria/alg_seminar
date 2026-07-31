# Graph Backbone Algorithms

Includes algorithms for ranking edges by how likely they are to belong to a cohesive group:

- Based on Jaccard similarity, as described by [Satuluri et al.](https://dl.acm.org/doi/pdf/10.1145/1989323.1989399)
- Using density metrics, as described by [Auber et al.](https://tulip.labri.fr/publi_tulip/auberIV03Seattle.pdf)
- Using the triadic Simmelian backbone, as described by [Nick et al.](https://www.uni-konstanz.de/algo/publications/nlcb-sb-13.pdf)
- Using the quadrilateral Simmelian backbone, as described by [Nocaj et al.](https://jgaa.info/index.php/jgaa/article/download/paper370/2582)

## Pipeline
<div align="center">
<pre>
Original GraphML graph
↓
Score edges using a chosen algorithm
↓
┌──────────┴──────────┐
↓                     ↓
Apply threshold         Extract UMST
↓                     ↓
└──────────┬──────────┘
↓
Combine
↓
Visualize using a force-directed layout
</pre>
</div>

## Visualization
<p align="center">
  <img src="report/pic.png" width="600">
</p>

<p align="center">
  <em>Cluster separation across algorithms.</em>
</p>
