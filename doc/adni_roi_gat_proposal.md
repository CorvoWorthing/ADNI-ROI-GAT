# 基于 ADNI ROI 图的图神经网络多模型比较：阿尔茨海默病阶段分类 Proposal

## 1. 研究主题

本项目将 ADNI 中每位受试者最早一次带标签扫描表示为一张固定 ROI 图。图中的节点是由 FreeSurfer 分割得到的脑区，节点特征来自 MRI 结构指标。以普通图注意力网络（GAT）为主模型，并在相同数据划分、相同节点输入和相同图拓扑下，与 MLP、无注意力消息传递 GNN、GCN 和 GraphSAGE 比较，目标是区分 CN、MCI 和 AD，并通过注意力权重分析模型关注的关键脑区。

推荐英文题目：

```text
Comparing Graph Attention and Message-Passing Networks for Alzheimer's Disease Stage Classification Using ADNI Brain ROI Features
```

## 2. 背景与动机

阿尔茨海默病并不是只影响单一脑区，而是会表现为多个脑区的结构变化，例如海马体萎缩、内嗅皮层变薄、脑室扩大，以及颞叶相关区域退化。传统 CNN 通常把 MRI 当作三维规则网格输入模型，但这种做法对课程项目来说前处理成本较高，也较难直接解释脑区层面的贡献。

本项目采用更稳妥的 ROI 图建模路线：先使用 ADNI 已提供的 FreeSurfer 派生结构特征，将大脑抽象为脑区网络，再用图神经网络学习脑区之间的退化模式。这样做的优势是：

- 数据规模和处理难度更适合课程项目。
- 脑区节点与医学解释更直接对应。
- GAT 的注意力权重可以辅助分析模型关注的脑区和连接。
- 可以在相同输入下清晰比较 MLP、GNN、GCN、GraphSAGE 与 GAT 的机制差异。

## 3. 数据集描述

数据来源为 ADNI，即 Alzheimer's Disease Neuroimaging Initiative。ADNI 提供纵向的影像、临床、人口学和生物标志物数据。项目第一阶段聚焦 MRI 派生 ROI 特征，不直接使用全量原始影像作为模型输入。

本项目计划使用的数据类型包括：

| 数据类型 | 作用 | 预期文件 |
|---|---|---|
| 诊断标签 | 提供 CN、MCI、AD 分类标签 | ADNIMERGE，或 Diagnostic Summary |
| 受试者信息 | 提供 RID 和访问索引，用于去重与按人划分 | ADNIMERGE，或 Subject Demographics |
| MRI ROI 特征 | 提供 FreeSurfer 脑区结构特征 | Composite T1 FreeSurfer Scores |
| 字段解释 | 解释变量名、单位和编码方式 | Data Dictionary，Merged ADNI Data Dictionary |
| 方法说明 | 说明 T1 MRI 特征如何生成 | Composite T1 FreeSurfer/MUSE Scores Methods PDF |
| 原始 MRI 样例 | 仅用于展示数据来源，不作为第一版模型输入 | 少量 T1 MRI 样本，可选 |

主要分类标签：

| 标签 | 含义 |
|---|---|
| CN | Cognitively Normal，认知正常 |
| MCI | Mild Cognitive Impairment，轻度认知障碍 |
| AD | Alzheimer's Disease，阿尔茨海默病 |

关键索引字段：

| 字段 | 含义 |
|---|---|
| RID | 受试者编号，用于按人划分训练集、验证集和测试集 |
| VISCODE | 访问时间点，例如 baseline、month 6、month 12 |
| DX | 诊断标签或诊断状态字段，具体字段名以下载表为准 |
| IMAGEUID 或 IMAGEID | 影像编号，用于追踪影像记录，具体字段名以下载表为准 |

## 4. 数据整理方案

建议项目目录结构如下：

```text
Project/
  Data/
    raw/
      clinical/
      mri_roi/
      dictionary/
      sample_images/
    processed/
      tables/
      graphs/
  doc/
    adni_roi_gat_proposal.md
  notebooks/
    01_data_overview.ipynb
    02_roi_graph_demo.ipynb
  src/
    data/
    models/
    training/
```

第一阶段整理步骤：

1. 下载诊断和人口学表，优先使用 ADNIMERGE；如果找不到 ADNIMERGE，则使用 Diagnostic Summary 和 Subject Demographics。
2. 下载 Composite T1 FreeSurfer Scores，作为 MRI ROI 节点特征来源。
3. 下载 Data Dictionary 和 T1 FreeSurfer/MUSE 方法说明，用于解释字段含义。
4. 按 RID 和访问索引合并诊断表与 ROI 特征表；人口学变量不进入模型输入。
5. 统一诊断标签，只保留 CN、MCI、AD 三类。
6. 每位 RID 仅保留最早一次带标签扫描，降低同一受试者多时间点带来的泄漏风险。
7. 对缺失值进行统计、筛选和填补。
8. 对 ROI 特征进行标准化，例如 z-score。
9. 按 RID 做 train、validation、test 划分，避免同一受试者出现在多个集合。

## 5. 脑区图构建

每个受试者的一次访问记录对应一张图：

```text
Graph_i = (V_i, E_i, X_i, y_i)
```

其中：

- V_i 表示 ROI 节点集合。
- E_i 表示 ROI 之间的边。
- X_i 表示节点特征矩阵。
- y_i 表示图级标签，即 CN、MCI 或 AD。

### 5.1 节点定义

最终节点为 FreeSurfer 分割得到的 94 个 ROI（左右半球各 47 个），所有图共享节点顺序。候选脑区包括：

- hippocampus
- amygdala
- entorhinal cortex
- lateral ventricle
- temporal lobe 相关皮层区域
- parahippocampal gyrus
- precuneus
- posterior cingulate

初始版本可以选择与阿尔茨海默病相关性较强、字段较稳定的一组 ROI；后续再扩展到完整 FreeSurfer ROI 集合。

### 5.2 节点特征

所有神经模型共享每个 ROI 的 56 维节点特征：

| 特征 | 含义 |
|---|---|
| 原始结构测量与 ROI 身份 | 52 维，包括体积、厚度可用性、半球与 ROI 身份 |
| 相对 CN 的体积与厚度偏离 | 2 维，仅用训练集 CN 统计量构造 |
| 左右同名 ROI 的体积与厚度差异 | 2 维，表示同一受试者的左右不对称性 |

所有标准化参数与 CN 参考统计量仅由训练集拟合；验证集和测试集只应用固定参数。

### 5.3 边定义

最终固定图包含三类边：

| 建图方式 | 描述 | 用途 |
|---|---|---|
| self | 每个 ROI 的自环 | 保留自身结构测量 |
| bilateral | 连接左右半球同名 ROI | 表示对称脑区关系 |
| covariance | 训练集内同半球 ROI 体积正相关 top-k 边 | 表示稳定的结构协变关系 |

协变边只由训练集计算。以 combined 图为主结构，并在验证集上做 self-only、bilateral-only、covariance-only 与 52/56 维输入消融，检验结构选择是否真正有帮助。

## 6. 研究方法

### 6.1 Baseline 模型

为证明图模型是否有价值，先建立非图 baseline：

| 模型 | 输入 | 目的 |
|---|---|---|
| Random Forest | 展平后的 ROI 特征 | 非线性传统模型基线 |
| SVM | 展平后的 ROI 特征 | 标准化后的非线性表格基线 |
| MLP | 展平后的 ROI 特征 | 非图深度学习基线 |

### 6.2 图神经网络模型

主要模型包括：

| 模型 | 作用 |
|---|---|
| GCN | 图模型基线，用于验证图结构是否有效 |
| GAT | 使用注意力机制学习邻居 ROI 的重要性 |
| GraphSAGE | 拼接自身节点与邻居均值，检验该类归纳式聚合 |
| GAT（主模型） | 使用多头注意力学习不同邻居的重要性 |

所有神经模型的基本流程：

1. 输入每个受试者的 ROI 图。
2. 多层图注意力卷积更新节点表示。
3. 使用统一的 mean + max 图级读出得到图级表示。
4. 通过分类器输出 CN、MCI、AD 的概率。
5. 使用 cross entropy loss 训练模型。

### 6.3 解释性分析

模型训练完成后，分析注意力权重：

- 找出在不同类别中权重较高的 ROI 和边。
- 对比 CN、MCI、AD 三类样本的关注模式。
- 检查 hippocampus、entorhinal cortex、temporal lobe、ventricle 等关键区域是否稳定出现。
- 分析 MCI 样本容易被误分到 CN 或 AD 的原因。

注意力权重只能作为模型解释线索，不能直接解释为疾病因果机制。

## 7. 实验设计

计划实验如下：

| 实验 | 方法 | 目标 |
|---|---|---|
| Exp 1 | SVM / Random Forest / XGBoost | 建立传统 baseline |
| Exp 2 | MLP | 检查非图深度模型性能 |
| Exp 3 | GCN | 验证图结构是否有帮助 |
| Exp 4 | GraphSAGE | 比较自特征与邻居均值聚合 |
| Exp 5 | GAT（主模型） | 验证自适应邻居注意力是否带来稳定收益 |
| Exp 6 | GAT 图关系消融 | 比较 self、bilateral、covariance 与 combined 图 |
| Exp 7 | 52 维 vs 56 维输入 | 检查 CN 偏离与左右差异特征的贡献 |

评价指标：

- Accuracy
- Balanced accuracy
- Macro-F1
- Per-class precision、recall、F1
- Confusion matrix
- ROC-AUC，可按 one-vs-rest 计算

重点关注：

- MCI 类别是否明显难于 CN 和 AD。
- 图模型是否优于展平 ROI 特征的 MLP。
- GAT 是否相对其他图模型和 MLP 显示稳定的验证集优势。
- 高注意力 ROI 是否与已知相关脑区一致。

## 8. 预期展示内容

给组员和 tutor 的展示可以包括：

1. ADNI 数据来源和下载文件列表。
2. 诊断标签分布柱状图。
3. 受试者数量、访问次数、缺失值比例。
4. FreeSurfer ROI 特征表样例。
5. 一个受试者的 ROI 特征条形图。
6. ROI 图示意图：节点为脑区，边为脑区关系。
7. 模型流程图：ROI 表格到脑区图，再到五个神经模型的公平比较。
8. 初步 baseline 结果和混淆矩阵。
9. 注意力权重热力图或关键 ROI 排名。

## 9. 风险与控制

| 风险 | 影响 | 控制策略 |
|---|---|---|
| 找不到 ADNIMERGE | 标签和人口学字段整理变复杂 | 使用 Diagnostic Summary 和 Subject Demographics 替代 |
| ROI 字段命名复杂 | 合并和建图容易出错 | 先使用核心 ROI 子集，再扩展 |
| 缺失值较多 | 样本减少或特征不稳定 | 统计缺失率，设置特征保留阈值 |
| 数据泄漏 | 性能虚高 | 严格按 RID 划分数据 |
| MCI 类别难分 | 三分类效果受影响 | 同时报告二分类 CN vs AD 作为补充 |
| 注意力解释被过度解读 | 报告结论不严谨 | 将注意力表述为模型关注模式，不表述为因果 |

## 10. 预期贡献

本项目的预期贡献包括：

- 建立一个基于 ADNI FreeSurfer ROI 特征的脑区图数据处理流程。
- 比较 MLP、GNN、GCN、GraphSAGE 和 GAT 在 CN、MCI、AD 分类上的表现。
- 通过图关系与特征消融检验图构建策略的贡献。
- 利用注意力权重提供脑区层面的模型解释。
- 为后续加入 PET 特征或纵向建模提供可扩展基础。

## 11. 最小可行版本

如果时间有限，项目应优先完成以下最小版本：

1. 使用 Diagnostic Summary 或 ADNIMERGE 获取 CN、MCI、AD 标签。
2. 使用 Composite T1 FreeSurfer Scores 获取 MRI ROI 特征。
3. 选择一组核心 ROI 构建固定结构脑区图。
4. 完成 MLP、GNN、GCN、GraphSAGE、GAT 五个模型。
5. 使用 RID 级别划分数据。
6. 输出分类指标、混淆矩阵和注意力 ROI 排名。

一句话总结：

```text
We model each participant's earliest labelled ADNI scan as a brain ROI graph, compare MLP and four message-passing models under the same input and split, and use GAT attention weights as cautious ROI-level model evidence.
```

## 12. Motivation and Problem Statement Draft

### Motivation

Alzheimer's disease is associated with progressive and spatially distributed structural changes in the brain. These changes are not limited to a single region, but may involve hippocampal atrophy, cortical thinning in temporal regions, ventricular enlargement, and degeneration across related anatomical structures. For this reason, a model that treats each MRI scan only as an unstructured feature vector may lose useful information about how brain regions relate to one another.

Many deep learning approaches for Alzheimer's disease classification use three-dimensional MRI volumes as input. Although voxel-based CNN models can learn rich image representations, they usually require substantial preprocessing, larger computational resources, and careful control of image registration and normalization. They can also be difficult to interpret at the level of clinically meaningful brain regions. In contrast, ADNI provides FreeSurfer-derived ROI measurements such as volume, cortical thickness, and surface area. These features offer a more compact representation of brain structure and allow model outputs to be analyzed in relation to named anatomical regions.

This project therefore models each ADNI subject visit as a brain ROI graph. Each node represents a brain region, node attributes are derived from structural MRI measurements, and edges encode predefined or data-driven relationships between regions. Graph Attention Networks are suitable for this setting because they can aggregate information across connected ROIs while assigning different attention weights to different neighboring regions. This provides a practical way to evaluate whether graph-based inductive bias improves Alzheimer's disease stage classification, while also producing ROI-level attention patterns that can support cautious interpretability analysis.

### Problem Statement

The project addresses the problem of classifying Alzheimer's disease stage from ADNI FreeSurfer-derived brain ROI features. Given the earliest labelled scan for each participant, the goal is to construct a graph representation and predict whether the participant belongs to the CN, MCI, or AD class. The main technical question is whether GAT can use fixed ROI relationships more effectively than a flattened MLP and other standard message-passing mechanisms.

The project will compare traditional tabular baselines (SVM, random forest and XGBoost) separately from neural models (MLP, GNN, GCN, GraphSAGE and GAT). Neural models receive identical 94 x 56 ROI tensors; GAT comparisons therefore isolate the use of attention rather than different inputs. Model performance will be assessed using accuracy, balanced accuracy, macro-F1, per-class recall, confusion matrices, and one-vs-rest ROC-AUC where appropriate. Particular attention will be given to the MCI class, since it represents an intermediate clinical stage and may be more difficult to distinguish from both CN and AD.

In addition to predictive performance, the project will analyze attention weights from the graph attention models to identify which ROIs and connections are emphasized by the trained classifier. These attention patterns will be compared with known Alzheimer's disease related regions such as the hippocampus, entorhinal cortex, temporal lobe regions, and ventricles. However, the attention analysis will be interpreted as model-level evidence rather than direct causal evidence about disease mechanisms.

The central research questions are:

1. Can graph-based ROI models improve CN, MCI, and AD classification compared with non-graph models using the same FreeSurfer-derived features?
2. Does GAT provide a measurable validation advantage over MLP, GNN, GCN or GraphSAGE under a matched input protocol?
3. How do the fixed graph relations and the four additional node features affect GAT performance and model stability?
4. Are the high-attention ROIs consistent with neuroanatomical regions commonly associated with Alzheimer's disease progression?
