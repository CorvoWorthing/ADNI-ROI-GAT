# Lecture Review Spoken Script — Slides 3–4

*Word-for-word delivery script. Target: ~2 minutes. 221 words.*

---

## [SLIDE 3 — Problem Statement]

The problem: Alzheimer's disease progresses gradually — from cognitively normal, through mild cognitive impairment, to Alzheimer's — and MCI is the hardest stage to classify.

We use structural MRI from ADNI, processed with FreeSurfer into per-region volume and thickness features, represented as one fixed graph per subject — ninety-four nodes, one per region per hemisphere.

That gives us our research question: does learning to weigh neighboring regions differently actually help? So we run a matched comparison of five models — same graph, same inputs, same split: GAT, a plain MLP with no graph, a baseline GNN, a GCN, and GraphSAGE. The only difference between them is how each aggregates its neighbors. We separately check tabular baselines like SVM, Random Forest, and XGBoost.

## [SLIDE 4 — Why GAT]

So why is GAT a strong candidate here? It comes down to aggregation. GraphSAGE uses a neighbor-mean — every neighbor counts equally. GCN also aggregates neighbors, but the weighting is determined by the graph structure itself. GAT is different: it learns its own attention weight for each neighbor, rather than treating them all the same.

Our hypothesis is that if some regions are genuinely more informative than others, letting the model learn that weighting could help — and that's exactly what this comparison is designed to test.

*[Transition]*

With that, we'll hand it over to walk through the data.
