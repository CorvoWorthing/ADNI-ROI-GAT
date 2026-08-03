# 单一 Jupyter Lab GAT 课程项目实施计划

## 状态与范围

本计划取代早期的关系感知模型主线。普通 GAT 是最终主模型；MLP、通用 GNN、GCN 和 GraphSAGE 是公平对比模型。关系感知 V2 只作为未被采纳的探索记录，不进入最终主结果表。

最终仅提交：

```text
notebooks/ADNI_ROGAT_Final_Submission.ipynb
```

Notebook 必须可从上到下运行，所有模型类、数据处理、图构建、训练、评估和绘图函数都定义在 Notebook 内，不依赖额外自定义源码。

## 1. 研究问题

在 94 节点的固定 ADNI ROI 脑图上，普通 GAT 的受试者特异性邻居注意力是否相对以下模型有稳定优势：

1. MLP：不使用图结构；
2. 通用消息传递 GNN：可学习消息与更新，但没有注意力归一化；
3. GCN：固定归一化图卷积；
4. GraphSAGE：自身表示与邻居均值聚合；
5. GAT：主模型，学习对传入邻居的注意力权重。

这是一项机制比较，而不是新算子声明。主指标为验证和测试 Macro-F1，特别报告 MCI 的 F1 与 recall。

## 2. 数据与公平性约束

### 2.1 共同输入

所有神经模型共享 94 x 56 节点特征：原 52 维特征、2 维 train-CN 偏离、2 维左右同名 ROI 差异。MLP 将同一张量展平；其余模型在同一个 fixed graph 上工作。

### 2.2 固定图

图由 self、bilateral、covariance 三类边组成：

- bilateral：左右同名 ROI 的双向边；
- covariance：仅利用训练集体积相关性，在同一半球选正相关 top-k 邻居；
- self：每个节点的自环。

训练集是唯一允许拟合标准化器、CN 统计量、协变边、协变边权和类别权重的集合。

### 2.3 测试集隔离

在验证选择结束前，Notebook 只能物化 train/valid 数据。测试数据、test loader、测试预测和任何测试指标仅能位于 `if configuration_frozen:` 分支中。历史测试 CSV 不得用于选择模型、超参数、随机种子或最佳 epoch。

## 3. Notebook 章节

| 节 | 内容 | 验证产物 |
| --- | --- | --- |
| 0-4 | 标题、可复现设置、数据概览、清理和固定 split | 数据规模、类别分布、RID 互斥断言 |
| 5 | 94 节点、56 维特征与训练集固定图 | 形状、边数、CN 统计和边权检查 |
| 6 | 共享训练、验证、指标与 checkpoint 工具 | 三 epoch 快速集成检查 |
| 7 | MLP、GNN、GCN、GraphSAGE、GAT 定义 | 参数量和 logits 形状 |
| 8 | 验证集调参和三种子复验 | 配置表、历史、验证预测 |
| 9 | 配置冻结后的测试表 | 每模型三种子测试结果和汇总 |
| 10 | 图表、GAT attention 与结论 | 收敛图、混淆矩阵、注意力边 |

## 4. 验证选择与测试流程

1. 对每个模型在 seed 42 上做预先声明的小型验证搜索；候选至少包含学习率、dropout、weight decay 和隐藏维度。GAT 额外搜索 attention dropout；MLP 搜索隐藏维度。
2. 按验证 Macro-F1 排序；同分时优先 MCI F1，再选参数较少的配置。
3. 每个模型的最佳配置使用 seeds `1/42/2026` 完整复验；选择模型配置只看三种子验证均值。
4. 冻结五个匹配输入神经模型与传统表格模型的配置。盲测执行者随后在每个冻结种子上各执行一次测试评估，所有测试模型都重新实例化并加载其最佳验证 checkpoint。
5. 测试开关默认关闭；只有未查看既有测试输出的执行者才能开启。输出均值与标准差；不得用测试结果重新选择配置、种子或模型。

建议的搜索规模应可在课程项目期限内完成：每种模型 8 至 16 个验证配置，随后只复验前 1 个配置。若算力有限，首先保证 GAT 与每个对比模型均完成相同级别的验证选择，而不是只调优 GAT。

## 5. 最低实现和检查清单

- [ ] 数据读取时，调参阶段只保留 train/valid 行；
- [ ] 56 维特征、左右差异反对称性和 train-CN 统计通过断言；
- [ ] covariance 图和边权只由训练集生成；
- [ ] MLP、GNN、GCN、GraphSAGE、GAT 的 logits 均为 `[batch, 3]`；
- [ ] 每个模型通过 3 epoch checkpoint/重载/验证预测快速集成检查；
- [ ] 每个正式训练写入配置、验证历史、最佳 checkpoint 和验证预测；
- [ ] 所有模型完成三种子验证复验后才构造 test loader；
- [ ] 最终表包括参数量、Accuracy、Balanced Accuracy、Macro-F1、Macro Recall、Kappa、Macro ROC-AUC 和每类 Precision/Recall/F1；
- [ ] GAT 输出训练曲线、混淆矩阵、attention 边权重和谨慎的解释文字；
- [ ] `Restart Kernel and Run All Cells` 无错误后保留输出。

## 6. 已知历史产物与处理方式

组员提交的 `notebooks/03_mlp_baseline.ipynb`、`notebooks/04_gcn_baseline.ipynb`、`notebooks/gat.ipynb` 与 `notebooks/graphsage_mean.ipynb` 均为有效结构来源。最终 Notebook 会内嵌并迁移其核心网络：两层 MLP、两层 GCN、mean-aggregation GraphSAGE 和四头稀疏 GAT；不得依赖 `src/roi_gnn/` 才能运行。

这些文件的历史结果不可直接进入最终主表：MLP 使用 164 个扁平 ROI 特征，GCN 使用 96 x 6 节点特征，独立 GAT/GraphSAGE 使用 94 x 52 节点特征，且训练阶段均已构造测试对象。迁移后的五个神经模型必须共享 94 x 56 输入并重新完成 train/valid 选择和冻结后测试。

`notebooks/03_baseline_ml_models.ipynb` 的 SVM、Random Forest、XGBoost 使用 193 维表格 ROI 特征。最终 Notebook 将沿用其验证集选参网格并重训，结果单独标为传统表格基线，不能与 56 维神经模型混为同一机制对比表。Logistic Regression 留作历史来源：它在当前环境的训练中持续出现数值溢出警告，因此不冻结、不进入盲测。

关系感知 V2 的验证门槛未通过，测试分支已跳过；该结果应在局限性中简短说明，而不应作为最终主模型。

## 7. 2026-07-30 审计、整合与验证记录

| 项目 | 当前状态 | 验证结果或交付 |
| --- | --- | --- |
| 最终 Notebook 的控制流 | V2 门控已移除；测试分支默认关闭 | `RUN_FINAL_TEST=False` 时不创建测试对象或产物 |
| GAT-56 matched（主模型） | 迁移四头稀疏普通 GAT；与其余主神经模型共享 94 x 56 输入 | Macro-F1 `0.6355 ± 0.0046`；MCI F1 `0.5179` |
| MLP | 迁移两层全连接结构到 94 x 56 展平输入 | Macro-F1 `0.6039 ± 0.0173` |
| 参数量匹配 MLP | 约 15.8k 参数的附加公平性对照 | Macro-F1 `0.5833 ± 0.0228` |
| GCN | 迁移两层图卷积到共同图 | Macro-F1 `0.5878 ± 0.0086` |
| 通用 GNN | Notebook 内无注意力均匀消息传递对照 | Macro-F1 `0.6104 ± 0.0168` |
| GraphSAGE | 迁移 mean-aggregation、LayerNorm、mean+max readout | Macro-F1 `0.6040 ± 0.0011` |
| 传统 ML 基线 | 193 维表格输入；SVM 使用 train-only `StandardScaler` 管道 | 单次验证最高 SVM `0.6383`，独立列报；不稳定的 LR 不冻结 |
| GAT 消融 | 52/56 维和 self/bilateral/covariance/combined 图 | 结果写入 `gat_ablation_validation_summary.csv` |
| 最终解释 | 主 GAT-56 seed 42 checkpoint | 训练曲线、attention 边和训练集 covariance 边；测试解释待盲测 |

候选搜索中的 52 维残差 GAT 在验证中接近主模型，但不进入主比较或盲测，因为它不满足主表的共同 56 维输入约束。
