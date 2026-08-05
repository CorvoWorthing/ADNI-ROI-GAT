# Lecture Review Spoken Script — Slides 3–4

*Word-for-word delivery script. Target: ~1–1.5 minutes. 153 words.*

---

## [SLIDE 3 — Problem Statement]

We classify ADNI subjects into CN, MCI, and AD from structural MRI, processed with FreeSurfer into ROI features and represented as a fixed 94-node brain graph.

Our research question: does learning different neighbor importance improve classification? So we run a matched comparison of five models on the same graph, same inputs, same split — GAT, MLP, GNN, GCN, and GraphSAGE. We separately check tabular baselines: SVM, Random Forest, and XGBoost.

## [SLIDE 4 — Why GAT]

So why GAT? It comes down to how each model aggregates its neighbors. GraphSAGE uses neighbor-mean aggregation — every neighbor counts equally. GCN uses graph-structure-based aggregation — fixed by the graph, not learned. GAT is different: it learns its own attention weight for each neighbor, and that can differ from subject to subject.

Our hypothesis is that important regions may receive higher attention — that's what this comparison is designed to test.

*[Transition]*

With that, we'll hand it over to walk through the data.
