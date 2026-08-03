# ADNI ROI GAT Proposal PPT 结构稿

## 1. 汇报定位

目标听众：COMP9444 tutor、同学和项目组成员。

汇报目的：说明本项目为什么选择 ADNI FreeSurfer ROI 特征和图神经网络多模型比较，证明当前数据已经能支持一个可完成、可评价、可解释的课程项目。

核心结论：本项目把每位受试者最早一次带标签扫描表示为一张 94 节点脑区 ROI 图，用共享的 56 维节点特征公平比较 MLP、GNN、GCN、GraphSAGE 与普通 GAT；GAT 是主模型，注意力仅作为模型关注模式的解释线索。

建议页数：11-13 页。若课堂汇报时间较短，保留第 1-10 页和最后一页即可。

## 2. 推荐叙事线

1. 阿尔茨海默病阶段分类需要关注多个脑区的结构变化。
2. 直接使用原始 MRI 体数据成本较高，ROI 图建模更适合本课程项目。
3. FreeSurfer、Desikan atlas 和既有 ADNI 图模型研究为该路线提供文献依据。
4. 当前数据已经包含标签和足够多的 harmonized ROI 特征；年龄、性别、教育等临床协变量不进入模型。
5. 基于每位受试者的最早扫描构图后，可以系统比较 MLP、GNN、GCN、GraphSAGE 与 GAT。
6. 项目重点不是只追求准确率，而是严格按 RID 划分、只用验证集选参、报告多指标，并解释关键 ROI 关注模式。

## 3. Slide-by-slide 结构

### Slide 1. Title

标题：Graph Attention Network for Alzheimer's Disease Stage Classification Using ADNI FreeSurfer-Derived Brain ROI Features

页面内容：
- Project proposal
- Course / group / presenter names
- Date

建议视觉：
- 简洁标题页，可以放一个浅色脑区网络示意图或 MRI/ROI 背景图。

讲述重点：
- 一句话说明项目任务：用 ADNI ROI 图做 CN、MCI、AD 分类，并分析模型关注的脑区。

### Slide 2. Research Problem

标题：Alzheimer's disease affects distributed brain regions, not just one location

页面内容：
- AD 相关结构变化常见于 hippocampus、entorhinal cortex、temporal lobe 和 ventricles。
- MCI 是过渡阶段，影像差异更弱，因此三分类比 AD vs CN 更难。
- 研究问题：能否用 ROI 之间的结构关系改进阶段分类，并提供脑区层面的解释？

建议视觉：
- 左侧：CN、MCI、AD 三阶段箭头。
- 右侧：关键脑区列表或简化脑区网络。

讲述重点：
- 先建立为什么需要多脑区关系建模，再自然引出图神经网络。

### Slide 3. Why ROI Graphs Instead of Raw 3D MRI

标题：ROI graph modeling gives a feasible and interpretable route for this project

页面内容：
- Raw 3D MRI：前处理复杂、计算成本高、结果解释更难。
- ROI features：ADNI 已提供 FreeSurfer 派生结构指标，数据整理更可控。
- Graph view：每个 ROI 是节点，边表示脑区关系，适合表达疾病相关的区域变化模式。
- GAT：可以学习邻居 ROI 的重要性，并输出注意力线索；其余模型用于隔离注意力机制的实际贡献。

建议视觉：
- 三步流程：ADNI tables -> fixed ROI graph -> matched neural-model comparison。

讲述重点：
- 这页要回答 tutor 可能问的“为什么不直接做 CNN”。

### Slide 4. Literature Foundation

标题：Prior work supports ROI extraction, strict evaluation, and graph-based reasoning

页面内容：
- Fischl (2012)：FreeSurfer 支持自动脑结构分割和皮层厚度估计。
- Desikan et al. (2006)：自动皮层 ROI 标注为节点定义提供基础。
- Wen et al. (2020)：AD 分类研究必须避免 subject leakage，并报告多指标。
- Liu et al. (2018)：局部脑区特征有助于关注疾病相关区域。
- Zhang et al. (2023)：多关系图推理说明 ROI 关系建模适合 ADNI 分类任务，但 MCI 仍较难。

建议视觉：
- 一张文献脉络表：Preprocessing / ROI definition / Evaluation / ROI learning / Graph reasoning。

讲述重点：
- 不要逐篇长讲；强调这些文献共同导向本项目设计。

### Slide 5. Data Sources and Current Files

标题：The downloaded ADNI data contains the tables needed for ROI graph modeling

页面内容：
- Image_Analyses.zip：FreeSurfer PHC T1 ROI 表和 MUSE ROI 表。
- Data___Database.zip：ADNIMERGE2、DXSUM、PTDEMOG，用于诊断标签和人口学信息。
- Quick_Start：data dictionary 和方法说明文件。
- 主数据源：FreeSurfer PHC T1 ROI table。
- 辅助数据源：MUSE ROI table、人口学和扫描仪字段。

建议视觉：
- 使用 notebook 中的 package table 或简化成三列数据来源表。

讲述重点：
- 明确 MRI ROI 特征和诊断标签来自不同表，所以合并是项目第一步。

### Slide 6. Data Feasibility Check

标题：The merged FreeSurfer data supports subject-level supervised learning

页面内容：
- FreeSurfer PHC T1：10,526 scan records；建模时每位 RID 仅保留最早一次带标签扫描。
- Unique subjects：2,964。
- 可合并 CN/MCI/AD 标签：8,519 rows。
- Model-ready unique subjects：2,760。
- 类别分布：CN 3,529；MCI 3,547；AD 1,443。
- 主要数据问题：AD 类较少，需要 balanced accuracy、Macro-F1 和 class weight。

建议视觉：
- `Project/outputs/figures/diagnosis_and_visit_distribution.png`
- 可加一个小表显示样本数和受试者数。

讲述重点：
- 这页证明项目不是停留在想法阶段，已经有可用数据。

### Slide 7. ROI Feature Availability

标题：Harmonized FreeSurfer features provide interpretable node attributes

页面内容：
- Numeric columns：403。
- Harmonized ROI-like `_combat` columns：193。
- Volume-like ROI columns：94。
- Thickness ROI columns：70。
- 示例 ROI：hippocampus、amygdala、entorhinal cortex、lateral ventricle。
- 这些特征可转化为每个 ROI 节点的 volume、thickness 等属性。

建议视觉：
- `Project/outputs/figures/selected_roi_boxplots.png`
- `Project/outputs/figures/selected_roi_correlation.png`
- 如空间不足，优先用 boxplot。

讲述重点：
- 强调特征既能训练模型，也能与医学含义对应。

### Slide 8. Graph Construction

标题：Each participant's earliest labelled scan becomes one brain ROI graph

页面内容：
- 图定义：Graph_i = (V_i, E_i, X_i, y_i)。
- V_i：94 个 FreeSurfer ROI 节点（左右各 47 个）。
- X_i：共享的 56 维特征：52 维原始结构/身份信息，2 维训练集 CN 偏离，2 维左右差异。
- E_i：固定 self、bilateral 与训练集协变边；不在测试集重建边。
- y_i：CN、MCI 或 AD。
- 所有图共享节点和边；以 combined 图为主，并在验证集做图关系和特征消融。

建议视觉：
- 自画一张简洁流程图：subject visit -> ROI nodes -> graph -> label。
- 节点可用不同颜色表示左右半球或 ROI 类型。

讲述重点：
- 这页要让听众清楚表格数据如何变成 GNN 输入。

### Slide 9. Modeling Pipeline

标题：Baselines and graph models will be compared under the same split

页面内容：
- Tabular baseline：SVM、Random Forest、XGBoost（单独列报；不稳定的 Logistic Regression 不冻结）。
- Neural comparison：MLP、GNN、GCN、GraphSAGE、GAT（主模型）。
- Neural models share the same 94 x 56 input, graph topology and split.
- Pooling：mean + max graph pooling。
- Output：三分类概率 CN / MCI / AD。
- Loss：cross entropy，可加入 class weight。

建议视觉：
- Pipeline：ROI table -> preprocessing -> graph dataset -> model comparison -> metrics。

讲述重点：
- 说明 baseline 的作用：证明图结构和注意力机制是否真的带来价值。

### Slide 10. Experimental Design and Evaluation

标题：Evaluation focuses on fair subject-level comparison, not only accuracy

页面内容：
- Split by RID，避免同一受试者不同 visit 同时进入训练和测试。
- Metrics：accuracy、balanced accuracy、Macro-F1、per-class precision / recall / F1、confusion matrix、one-vs-rest ROC-AUC。
- Main comparisons：
- MLP vs GNN vs GCN vs GraphSAGE vs GAT。
- GAT combined graph vs self/bilateral/covariance-only 图消融。
- GAT 52 维基础输入 vs 56 维增强输入。
- 重点观察：MCI 是否比 CN 和 AD 更难分类。

建议视觉：
- 实验矩阵表，行是模型，列是输入、边定义、评价目标。

讲述重点：
- 这页对应文献综述中关于数据泄漏和评价规范的要求。

### Slide 11. Current Validation Snapshot

标题：Matched-input validation supports GAT as the neural main model, with clear limits

页面内容：
- 普通 GAT（94 x 56 输入）三种子验证 Macro-F1：`0.6355 ± 0.0046`。
- 对照：GNN `0.6104`、GraphSAGE `0.6040`、MLP `0.6039`、GCN `0.5878`。
- 参数量匹配 MLP：`0.5833`；GAT 比它高 `0.0521`。
- 193 维表格 SVM 为 `0.6383`（单次验证），输入不同，单独列报。
- 测试分支关闭：这些只能说明验证集比较，不能宣称最终泛化优势。

建议视觉：
- 使用 `runtime_outputs/gat_validation_optimization_v1/figures/neural_validation_comparison.png`。
- 柱状图上标明均值与标准差；表格 SVM 以脚注而非同图柱子呈现。

讲述重点：
- 将结论控制为“GAT 在匹配输入的神经模型中最好”，而不是“GAT 对所有模型绝对最优”。

### Slide 12. Interpretability Plan

标题：Attention weights will be used as model-level evidence, not causal proof

页面内容：
- 提取不同类别中高注意力 ROI 和边。
- 比较 CN、MCI、AD 的关注模式。
- 检查 hippocampus、entorhinal cortex、temporal lobe、ventricle 是否稳定出现。
- 用特征与图关系消融验证结论是否稳定。
- 注意力结果只解释模型关注模式，不直接解释疾病因果机制。

建议视觉：
- 关键 ROI 排名条形图占位。
- 或 attention heatmap 占位。

讲述重点：
- 提前说明解释边界，避免过度宣称。

### Slide 13. Risks, Controls, and MVP

标题：The minimum viable project is clear even if time is limited

页面内容：
- Data leakage：按 RID 划分。
- Class imbalance：使用 balanced metrics、class weight 或 sampling。
- ROI naming complexity：使用已固定、可审计的 94 节点映射。
- Missing values：统计缺失率，设置保留阈值并进行填补。
- Scanner and cohort effects：检查 ADNI phase、scanner manufacturer 和 field strength。
- 盲测：冻结配置后由未查看既有测试输出的成员运行一次；不得据此重新调参。
- MVP：完成 MLP、GNN、GCN、GraphSAGE、GAT，输出验证集多指标、消融和 attention ROI ranking；盲测结果在交接后补入。

建议视觉：
- 风险-控制表。

讲述重点：
- 用这页收束 proposal：项目范围可控，最小版本明确，后续可扩展到 PET 或纵向建模。

## 4. 如果需要压缩到 8 页

1. Title。
2. Research problem and motivation。
3. Literature foundation。
4. Data sources and feasibility。
5. ROI feature availability。
6. Graph construction and model pipeline。
7. Experimental design and evaluation。
8. Risks, MVP, and expected contribution。

## 5. 可直接复用的 ending statement

This proposal presents a feasible ROI graph learning comparison for ADNI-based Alzheimer's disease stage classification. The project uses matched FreeSurfer-derived node features, subject-level splits and multi-class metrics to test whether graph attention adds value beyond other neural message-passing models, while using attention only as cautious ROI-level model evidence.
