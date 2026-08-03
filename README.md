# ADNI-ROI-GAT

课程项目当前采用普通 GAT 作为 ROI 图分类主模型，并与 MLP、通用 GNN、GCN、GraphSAGE 做公平比较。主神经模型表中的五个模型共享 94 x 56 ROI 节点输入、固定图拓扑和 RID 级划分。

已纳入组员的 MLP、GCN、GAT、GraphSAGE 及四个传统 ML 基线实现；最终 Notebook 会重新执行验证选择，历史测试文件仅作为开发记录。

2026-07-30 的正式验证运行（seeds `1/42/2026`）中，匹配输入的普通 GAT 验证 Macro-F1 为 `0.6355 ± 0.0046`，高于 MLP 的 `0.6039 ± 0.0173`、GNN 的 `0.6104 ± 0.0168`、GraphSAGE 的 `0.6040 ± 0.0011` 和 GCN 的 `0.5878 ± 0.0086`。它也比参数量匹配 MLP 高 `0.0521`。193 维表格 SVM 的单次验证值为 `0.6383`，因此不能将 GAT 写为全模型绝对最优；其优势应限定为匹配输入的神经模型比较。

## 当前入口

- [主模型技术说明](doc/我们的模型完整方案.md)
- [单 Notebook 实施计划](docs/plans/2026-07-27-rogat-single-jupyter-submission.md)
- [最终提交 Notebook](notebooks/ADNI_ROGAT_Final_Submission.ipynb)

最终交付只提交该 Notebook。测试分支目前保持关闭，当前运行未加载、构造或评估任何测试样本。盲测只能由未查看既有测试输出的成员在配置冻结后执行一次。

`doc/RO-GAT_技术方案.md` 仅保存未采纳的关系感知探索结论，不属于最终主结果。

`gat_residual_52` 类候选仅作为输入消融记录：在残差 GAT 中，52 维基础输入与 combined 图的验证 Macro-F1 为 `0.6349 ± 0.0089`，而 56 维版本为 `0.6272 ± 0.0193`。这不替代主表中的 56 维普通 GAT，也不用于扩大机制结论。
