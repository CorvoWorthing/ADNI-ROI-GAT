# 基于 ADNI ROI 图与图注意力网络的阿尔茨海默病阶段分类 Proposal

## 1. 研究主题

本项目拟将 ADNI 中每个受试者的大脑表示为一张 ROI 图。图中的节点是由 FreeSurfer 分割得到的脑区，节点特征来自 MRI 结构指标，例如体积、皮层厚度和表面积。模型使用 GAT 或 GATv2 对每张脑区图进行图级分类，目标是区分 CN、MCI 和 AD，并通过注意力权重分析模型关注的关键脑区。

推荐英文题目：

```text
Graph Attention Network for Alzheimer's Disease Stage Classification Using ADNI FreeSurfer-Derived Brain ROI Features
```

## 2. 背景与动机

阿尔茨海默病并不是只影响单一脑区，而是会表现为多个脑区的结构变化，例如海马体萎缩、内嗅皮层变薄、脑室扩大，以及颞叶相关区域退化。传统 CNN 通常把 MRI 当作三维规则网格输入模型，但这种做法对课程项目来说前处理成本较高，也较难直接解释脑区层面的贡献。

本项目采用更稳妥的 ROI 图建模路线：先使用 ADNI 已提供的 FreeSurfer 派生结构特征，将大脑抽象为脑区网络，再用图神经网络学习脑区之间的退化模式。这样做的优势是：

- 数据规模和处理难度更适合课程项目。
- 脑区节点与医学解释更直接对应。
- GAT 的注意力权重可以辅助分析模型关注的脑区和连接。
- 可以清晰比较非图模型、GCN、GAT 和 GATv2 的差异。

## 3. 数据集描述

数据来源为 ADNI，即 Alzheimer's Disease Neuroimaging Initiative。ADNI 提供纵向的影像、临床、人口学和生物标志物数据。项目第一阶段聚焦 MRI 派生 ROI 特征，不直接使用全量原始影像作为模型输入。

本项目计划使用的数据类型包括：

| 数据类型 | 作用 | 预期文件 |
|---|---|---|
| 诊断标签 | 提供 CN、MCI、AD 分类标签 | ADNIMERGE，或 Diagnostic Summary |
| 受试者信息 | 提供 RID、年龄、性别、教育年限等变量 | ADNIMERGE，或 Subject Demographics |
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
4. 按 RID 和 VISCODE 合并诊断表、人口学表和 ROI 特征表。
5. 统一诊断标签，只保留 CN、MCI、AD 三类。
6. 优先使用 baseline 访问记录，降低同一受试者多时间点带来的泄漏风险。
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

节点为 FreeSurfer 分割得到的脑区 ROI。候选脑区包括：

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

每个 ROI 节点可包含以下特征：

| 特征 | 含义 |
|---|---|
| volume | 脑区体积 |
| cortical thickness | 皮层厚度 |
| surface area | 皮层表面积 |
| hemisphere flag | 左右半球标记 |
| ROI type flag | 皮层区、皮层下结构或脑室等类型标记 |

如果某些 ROI 只有体积而没有厚度或表面积，可以使用缺失值标记或只保留共同可用的结构指标。

### 5.3 边定义

项目计划比较三种建图方式：

| 建图方式 | 描述 | 用途 |
|---|---|---|
| 左右同名连接 | 连接左右半球同名 ROI | 表示对称脑区关系 |
| 同类脑区连接 | 连接同一脑叶或同一功能区域内的 ROI | 表示局部结构关系 |
| kNN 特征相似边 | 根据 ROI 特征相似度连接最近的 k 个节点 | 检验数据驱动图结构 |

第一版建议使用固定边结构，确保每个受试者图的节点和边一致；第二版再加入 kNN 边进行消融实验。

## 6. 研究方法

### 6.1 Baseline 模型

为证明图模型是否有价值，先建立非图 baseline：

| 模型 | 输入 | 目的 |
|---|---|---|
| Logistic Regression | 展平后的 ROI 特征 | 简单线性基线 |
| Random Forest | 展平后的 ROI 特征 | 非线性传统模型基线 |
| MLP | 展平后的 ROI 特征 | 非图深度学习基线 |

### 6.2 图神经网络模型

主要模型包括：

| 模型 | 作用 |
|---|---|
| GCN | 图模型基线，用于验证图结构是否有效 |
| GAT | 使用注意力机制学习邻居 ROI 的重要性 |
| GATv2 | 使用更灵活的注意力机制，作为主模型候选 |

GAT/GATv2 的基本流程：

1. 输入每个受试者的 ROI 图。
2. 多层图注意力卷积更新节点表示。
3. 使用 global mean pooling 或 attention pooling 得到图级表示。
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
| Exp 1 | Logistic Regression / Random Forest | 建立传统 baseline |
| Exp 2 | MLP | 检查非图深度模型性能 |
| Exp 3 | GCN | 验证图结构是否有帮助 |
| Exp 4 | GAT | 验证注意力机制是否提升效果 |
| Exp 5 | GATv2 | 测试更灵活的图注意力结构 |
| Exp 6 | 固定边 vs kNN 边 | 比较不同建图策略 |
| Exp 7 | 核心 ROI vs 全 ROI | 检查 ROI 选择对性能和解释的影响 |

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
- GATv2 是否优于 GAT。
- 高注意力 ROI 是否与已知相关脑区一致。

## 8. 预期展示内容

给组员和 tutor 的展示可以包括：

1. ADNI 数据来源和下载文件列表。
2. 诊断标签分布柱状图。
3. 受试者数量、访问次数、缺失值比例。
4. FreeSurfer ROI 特征表样例。
5. 一个受试者的 ROI 特征条形图。
6. ROI 图示意图：节点为脑区，边为脑区关系。
7. 模型流程图：ROI 表格到脑区图，再到 GAT/GATv2 分类。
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
- 比较非图模型、GCN、GAT 和 GATv2 在 CN、MCI、AD 分类上的表现。
- 探索不同图构建策略对分类结果的影响。
- 利用注意力权重提供脑区层面的模型解释。
- 为后续加入 PET 特征或纵向建模提供可扩展基础。

## 11. 最小可行版本

如果时间有限，项目应优先完成以下最小版本：

1. 使用 Diagnostic Summary 或 ADNIMERGE 获取 CN、MCI、AD 标签。
2. 使用 Composite T1 FreeSurfer Scores 获取 MRI ROI 特征。
3. 选择一组核心 ROI 构建固定结构脑区图。
4. 完成 MLP、GCN、GATv2 三个模型。
5. 使用 RID 级别划分数据。
6. 输出分类指标、混淆矩阵和注意力 ROI 排名。

一句话总结：

```text
We model each ADNI subject visit as a brain ROI graph, use FreeSurfer-derived structural features as node attributes, and train GAT/GATv2 models to classify CN, MCI, and AD while analyzing attention weights for interpretable ROI-level patterns.
```

## 12. Motivation and Problem Statement Draft

### Motivation

Alzheimer's disease is associated with progressive and spatially distributed structural changes in the brain. These changes are not limited to a single region, but may involve hippocampal atrophy, cortical thinning in temporal regions, ventricular enlargement, and degeneration across related anatomical structures. For this reason, a model that treats each MRI scan only as an unstructured feature vector may lose useful information about how brain regions relate to one another.

Many deep learning approaches for Alzheimer's disease classification use three-dimensional MRI volumes as input. Although voxel-based CNN models can learn rich image representations, they usually require substantial preprocessing, larger computational resources, and careful control of image registration and normalization. They can also be difficult to interpret at the level of clinically meaningful brain regions. In contrast, ADNI provides FreeSurfer-derived ROI measurements such as volume, cortical thickness, and surface area. These features offer a more compact representation of brain structure and allow model outputs to be analyzed in relation to named anatomical regions.

This project therefore models each ADNI subject visit as a brain ROI graph. Each node represents a brain region, node attributes are derived from structural MRI measurements, and edges encode predefined or data-driven relationships between regions. Graph Attention Networks are suitable for this setting because they can aggregate information across connected ROIs while assigning different attention weights to different neighboring regions. This provides a practical way to evaluate whether graph-based inductive bias improves Alzheimer's disease stage classification, while also producing ROI-level attention patterns that can support cautious interpretability analysis.

### Problem Statement

The project addresses the problem of classifying Alzheimer's disease stage from ADNI FreeSurfer-derived brain ROI features. Given a subject visit with structural measurements for a selected set of ROIs, the goal is to construct a graph representation and predict whether the subject belongs to the CN, MCI, or AD class. The main technical challenge is to determine whether graph neural networks, especially GAT and GATv2, can capture useful relationships among brain regions beyond what is available to non-graph baseline models that use flattened ROI features.

The project will compare traditional and neural baselines, including logistic regression, random forest, MLP, GCN, GAT, and GATv2. It will also evaluate different graph construction strategies, such as fixed anatomical edges and kNN feature-similarity edges. Model performance will be assessed using classification metrics such as accuracy, balanced accuracy, macro-F1, per-class recall, confusion matrices, and one-vs-rest ROC-AUC where appropriate. Particular attention will be given to the MCI class, since it represents an intermediate clinical stage and may be more difficult to distinguish from both CN and AD.

In addition to predictive performance, the project will analyze attention weights from the graph attention models to identify which ROIs and connections are emphasized by the trained classifier. These attention patterns will be compared with known Alzheimer's disease related regions such as the hippocampus, entorhinal cortex, temporal lobe regions, and ventricles. However, the attention analysis will be interpreted as model-level evidence rather than direct causal evidence about disease mechanisms.

The central research questions are:

1. Can graph-based ROI models improve CN, MCI, and AD classification compared with non-graph models using the same FreeSurfer-derived features?
2. Does GATv2 provide a measurable advantage over GAT or GCN for this ROI graph classification task?
3. How do different graph construction strategies affect classification performance and model stability?
4. Are the high-attention ROIs consistent with neuroanatomical regions commonly associated with Alzheimer's disease progression?
