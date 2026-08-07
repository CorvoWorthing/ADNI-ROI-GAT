# COMP9444 项目答辩逐页内容提纲

## 五个大板块与页面对应

| 板块 | 对应页面 | 作用 |
| --- | --- | --- |
| 1. 专业介绍 | 第 1–2 页 | 建立 AD 分型任务的医学与工程背景 |
| 2. Lecture Review | 第 3–4 页 | 回顾 AD 临床与影像研究、深度学习、图神经网络与注意力机制的发展 |
| 3. Data 介绍 | 第 5–7 页 | 说明样本、划分与模型输入 |
| 4. 方法说明 | 第 8–10 页 | 说明固定 ROI 图、注意力计算与完整 GAT 结构 |
| 5. 结果展示与总结 | 第 11–12 页 | 汇报验证结果、结论边界与下一步 |

---

# 板块 1｜专业介绍

## 第 1 页｜项目题目与研究问题

### 本页讲什么

- 项目任务：使用 ADNI 结构 MRI ROI 特征完成 CN、MCI、AD 三分类。
- 研究问题：在相同输入和相同实验条件下，GAT 是否优于其他神经模型。
- 结论预告：GAT 在匹配输入的神经模型中取得最高验证 Macro-F1。

### PPT 应放什么

- 研究问题：`Does GAT improve ROI-graph classification under a fair comparison?`
- 结果预告：`GAT validation Macro-F1: 0.6355 ± 0.0046`。

### 核心要点

GAT 的结论来自与 MLP、GNN、GCN、GraphSAGE 的公平验证对比，而不是单次运行或不同输入空间之间的直接排名。

## 第 2 页｜为什么将脑区数据建模为图

### 本页讲什么

- AD 相关结构变化通常涉及多个脑区，而非单一特征。
- 左右同名脑区和同一半球脑区之间存在有意义的关系。
- MCI 是三分类中最困难的类别，因此需要整合分布式信息。
- 注意力权重提供模型层面的解释线索，但不代表医学因果关系。

### PPT 应放什么

- 三项简短动机：`Distributed ROI changes`、`MCI is hardest`、`ROI-level interpretation`。
- 一张 MRI / ROI 示意图，配合少量标注说明脑区是模型单位。
- 不放大段疾病背景文字，避免遮蔽研究问题。

### 核心要点

ROI 图的价值是让模型能够显式利用脑区关系；它不是将注意力权重直接解释为疾病成因。

---

# 板块 2｜Lecture Review：AD 研究从临床影像走向图注意力

## 第 3 页｜临床诊断与结构 MRI：从症状到区域生物标志物

### 本页讲什么

- 早期 AD 诊断以临床症状和神经心理评估为核心；NIA-AA 诊断框架保留临床标准，同时将 MRI、脑脊液和 PET 等生物标志物纳入研究性诊断支持 [3]。
- 结构 MRI 研究证明内侧颞叶和海马体萎缩与 AD 密切相关。Scheltens 等在 1992 年显示，MRI 上的内侧颞叶萎缩可区分 AD 患者与年龄匹配对照 [1]。
- Jack 等在 1999 年对 MCI 人群进行纵向随访，发现基线海马体积与之后转归为 AD 的风险相关 [2]。
- 这类医学与影像研究奠定了“ROI 结构特征可以支持 AD 分型”的基础，但通常聚焦少数标志物或人工定义的测量，难以同时建模大量脑区之间的关系。

### PPT 应放什么

- 一条三阶段时间线：`1992 MRI 内侧颞叶萎缩 → 1999 海马体积预测 MCI 转归 → 2011 临床标准与生物标志物整合`。
- 一张标出海马和内侧颞叶的结构 MRI 示意图。
- 每个时间节点只保留一条发现和一个文献编号 `[1]`、`[2]`、`[3]`。
- 页脚用小字体列出作者、年份、期刊和 DOI；不放性能数字或长段摘要。

### 核心要点

传统临床与 MRI 研究已经证明 ROI 结构信息具有诊断价值；后续计算模型的任务，是更系统地整合多个脑区和它们之间的关系。

## 第 4 页｜深度学习、图神经网络与注意力：从特征学习到关系建模

### 本页讲什么

- 深度学习首先减少了对人工特征工程的依赖。Suk 等在 2014 年使用深度表示学习融合 MRI 和 PET，以替代单纯的手工特征拼接 [4]。
- 图神经网络进一步将关系显式纳入模型。Parisot 等在 2018 年以 ADNI 为例构建**人群图**：节点是受试者，边编码受试者之间的表型关系，并用 GCN 预测 MCI 向 AD 的转归 [5]。
- 同在 2018 年，Veličković 等提出 GAT，使节点可以对不同邻居学习不同权重，而非使用固定或均匀的聚合规则 [6]。
- 在 AD 任务中，Zhou 等于 2024 年提出 BGAN，在脑图上结合局部邻居注意力和全局节点注意力进行 AD 分类 [7]。这表明图注意力可以服务于脑区级关系建模，但具体图定义、数据集和评估协议会显著影响结论。

### PPT 应放什么

- 一条四阶段技术演进图：`临床/MRI 标志物 → 深度学习特征表示 → GCN 关系建模 → GAT 自适应邻居权重`。
- 每阶段只用“方法 + 研究贡献 + 引用编号”的三行内容。
- 画出两种图的对照：Parisot 的人群图（节点=受试者）与本项目 ROI 图（节点=脑区），明确两者不同。
- 在 GAT 阶段突出一句：`GAT learns which neighbours matter more for each node.`

### 核心要点

本项目沿用“脑区关系值得建模”的研究方向，但采用受试者内的 ROI 图，并通过 GAT 与 MLP、GNN、GCN、GraphSAGE 的共同输入对比来检验注意力聚合是否带来增益。

### 本部分参考文献

1. Scheltens P, et al. *Atrophy of medial temporal lobes on MRI in probable Alzheimer's disease and normal ageing: diagnostic value and neuropsychological correlates.* **J Neurol Neurosurg Psychiatry**, 1992. DOI: [10.1136/jnnp.55.10.967](https://doi.org/10.1136/jnnp.55.10.967).
2. Jack CR Jr, et al. *Prediction of AD with MRI-based hippocampal volume in mild cognitive impairment.* **Neurology**, 1999. DOI: [10.1212/WNL.52.7.1397](https://doi.org/10.1212/WNL.52.7.1397).
3. McKhann GM, et al. *The diagnosis of dementia due to Alzheimer's disease: recommendations from the NIA-AA workgroups on diagnostic guidelines for Alzheimer's disease.* **Alzheimer's & Dementia**, 2011. DOI: [10.1016/j.jalz.2011.03.005](https://doi.org/10.1016/j.jalz.2011.03.005).
4. Suk HI, Lee SW, Shen D. *Hierarchical feature representation and multimodal fusion with deep learning for AD/MCI diagnosis.* **NeuroImage**, 2014. DOI: [10.1016/j.neuroimage.2014.06.077](https://doi.org/10.1016/j.neuroimage.2014.06.077).
5. Parisot S, et al. *Disease prediction using graph convolutional networks: Application to autism spectrum disorder and Alzheimer's disease.* **Medical Image Analysis**, 2018. DOI: [10.1016/j.media.2018.06.001](https://doi.org/10.1016/j.media.2018.06.001).
6. Veličković P, et al. *Graph Attention Networks.* **ICLR**, 2018. [OpenReview paper](https://openreview.net/forum?id=rJXMpikCZ).
7. Zhou Z, et al. *A novel graph neural network method for Alzheimer's disease classification.* **Computers in Biology and Medicine**, 2024. DOI: [10.1016/j.compbiomed.2024.108869](https://doi.org/10.1016/j.compbiomed.2024.108869).

---

# 板块 3｜Data 介绍

## 第 5 页｜数据集来源：ADNI 与本项目的数据范围

### 本页讲什么

- ADNI 是纵向、多中心、观察性研究，涵盖临床评估、MRI、PET、生物体液标志物、遗传与人口学数据 [8]。
- 本项目不使用全部模态；仅使用 T1 结构 MRI 经 FreeSurfer 处理得到的 ROI 结构测量，以及对应的 CN、MCI、AD 诊断标签。
- FreeSurfer 将结构 MRI 分割、分区并输出可用于形态学分析的区域测量 [9]。
- 年龄、性别、教育程度和其他临床协变量不作为本项目模型输入；这使比较聚焦于 ROI 结构信息。

### PPT 应放什么

- 左侧放 ADNI 官方研究页面或官方脑 MRI 图像，标注 `Longitudinal, multicentre, observational study`，并在页脚标出数据来源 [8]。
- 右侧放“ADNI 全部模态”到“本项目使用模态”的漏斗式示意：`Clinical / MRI / PET / Genetics / Biomarkers → T1 MRI + FreeSurfer ROI + diagnosis label`。
- 使用一张带 ROI 分区覆盖层的 T1 MRI 图，说明模型读取的是脑区级测量，而不是原始图像体素。
- 页面只保留“ADNI 是什么”和“我们实际使用什么”两层信息，避免把全部 ADNI 变量罗列成表格。

### 核心要点

ADNI 提供多模态纵向资源，但本项目刻意收窄到结构 MRI 的 ROI 特征和诊断标签，以获得清晰、可比较的图分类输入。

## 第 6 页｜队列构建与诊断分布：从访问记录到受试者级样本

### 本页讲什么

- 原始 FreeSurfer 访问记录共有 10,526 行；清理后保留 8,516 条有标签访问记录。
- 为消除同一受试者多次扫描造成的泄漏，每个 RID 仅保留最早一次有效、有标签 T1 扫描，得到 2,760 名独立受试者。
- 诊断标签总数为：CN 1,207、MCI 1,160、AD 393；AD 类相对较少，类别不平衡需要在训练中被明确处理。
- 受试者级划分为训练集 1,932 人、验证集 414 人、盲测集 414 人；三类诊断均出现在每个集合中。

### PPT 应放什么

- 左侧使用项目已有图 [`outputs/figures/diagnosis_and_visit_distribution.png`](../../outputs/figures/diagnosis_and_visit_distribution.png)，标题改为“清理前有标签访问的诊断与访视分布”；必须注明它展示的是**访问记录**，不是最终受试者数。
- 右侧放一个四步数据漏斗：`10,526 FreeSurfer visits → 8,516 labelled visits → 2,760 first-scan subjects → 1,932 / 414 / 414 split`。
- 漏斗下方放小型受试者级堆叠柱状图：训练集 `845 / 812 / 275`、验证集 `181 / 174 / 59`、盲测集 `181 / 174 / 59`（顺序为 CN / MCI / AD）。
- 可在角落附上 [`outputs/figures/age_scanner_overview.png`](../../outputs/figures/age_scanner_overview.png) 的缩略图，说明原始数据来自多个年龄段、场强和扫描仪厂商；不要将其误读为模型输入。

### 核心要点

模型单位是 2,760 名独立受试者而非 8,516 次访问；RID 级划分同时避免重复扫描泄漏，并保留独立盲测集。

## 第 7 页｜ROI 特征如何成为模型输入

### 本页讲什么

- 经过训练集参数标准化后，项目保留 193 个 harmonized ROI 特征作为表格模型输入。
- 神经模型将脑区组织为 94 个固定节点，并统一使用 `94×56` 节点张量；每个节点对应一个可解释的 ROI 身份。
- 56 个通道包含 ROI 结构测量和基于训练集构造的增强特征；所有神经模型使用完全相同的节点张量。
- 因此，GAT 与 MLP、GNN、GCN、GraphSAGE 的差异来自聚合机制，而非从数据集中获得更多变量。

### PPT 应放什么

- 以项目已有图 [`outputs/figures/selected_roi_boxplots.png`](../../outputs/figures/selected_roi_boxplots.png) 作为主图，展示海马、杏仁核、内嗅皮层和侧脑室等真实 ROI 特征在 CN / MCI / AD 三类间的分布；标注该图是特征示例，不是分类结果。
- 在图旁放紧凑的数据表示流程：`193 ROI features → 94 ROI nodes × 56 channels → neural models`。
- 用三个数字标签解释 `193`、`94`、`56`，并在底部区分 `Tabular reference` 与 `Matched neural input`。
- 不展示完整 193 列 CSV；用一张真实特征分布图加一张简洁的张量示意图即可。

### 核心要点

数据展示应让观众看到“真实 ROI 测量如何变化”以及“这些测量如何被重组为图输入”；193 维表格模型是参考，GAT 的直接对手是共享 `94×56` 输入的神经模型。

### 数据来源与图片署名

8. [ADNI Data](https://adni.loni.usc.edu/data-samples/adni-data/)：ADNI 的官方数据范围说明；ADNI 图像与网站截图应在幻灯片页脚署名 `Source: ADNI`。
9. [FreeSurfer](https://surfer.nmr.mgh.harvard.edu/fswiki)：结构 MRI 分析与可视化工具说明；如使用其分区示意图，应在页脚注明 `Source: FreeSurfer`。
10. `outputs/figures/diagnosis_and_visit_distribution.png`、`outputs/figures/age_scanner_overview.png`、`outputs/figures/selected_roi_boxplots.png`：本项目从 ADNI 数据生成的图，页脚标注 `Source: project data; ADNI`。

---

# 板块 4｜方法说明：图结构与 GAT

## 本板块的图设计规则

- 只保留三页、四张必要图：第 8 页包含 ROI 边设计图和图构建逻辑小流程；第 9 页是单注意力头计算图；第 10 页是完整 GAT 结构图。
- 统一视觉语义：蓝色为预先固定的图边，紫色为模型学习的注意力，浅灰为节点或张量，橙色为图级读出和分类输出。所有消息箭头使用 `source → destination`。
- 图只画 5–7 个示例 ROI，不能画完整 94 节点网络；相关系数用于训练集上的选边，不能画成 GAT 的固定注意力权重。

## 第 8 页｜固定 ROI 图：边定义与构建逻辑

### 本页讲什么

- 每个受试者使用相同的 94 个 ROI 节点和固定拓扑；图的作用是限定哪些脑区之间允许消息传递。
- 图由三类边组成：每个节点的自连接 `i → i`、左右同名 ROI 的双向连接、同侧半球内的正相关 ROI 连接。
- 同侧相关边只由训练集 ROI 体积计算：对每个节点选择正相关最高的 top-4 邻居，配对去重后双向化为固定 `edge_index`。验证集和盲测集不参与图构建。
- 相关性只决定边是否存在；某名受试者中各邻居的相对重要性由 GAT 在这些允许边上学习，而不是由相关系数直接决定。

### PPT 应放什么

- 左侧放主图：左右半球各画海马、杏仁核、内嗅皮层等 3 个示例节点。图例必须区分灰色自连接、蓝色左右同名连接、浅蓝色同侧正相关连接。

```mermaid
flowchart LR
    subgraph L["左半球：示例 ROI"]
      LH["L Hippocampus"]
      LA["L Amygdala"]
      LE["L Entorhinal"]
    end
    subgraph R["右半球：示例 ROI"]
      RH["R Hippocampus"]
      RA["R Amygdala"]
      RE["R Entorhinal"]
    end
    LH <--> RH
    LA <--> RA
    LE <--> RE
    LH <--> LA
    LA <--> LE
```

- 右侧放小型构图流程，不独立成页：`训练集 ROI volume → 同侧相关矩阵 → positive top-4 → 去重并双向化 → fixed edge_index`。
- 页脚用一句话明确：`GAT receives the selected adjacency, not a fixed correlation weight.`

### 核心要点

ROI 图先定义受解剖左右对应和训练集群体关系约束的稀疏通信范围；GAT 只在这个范围内学习“哪个邻居更重要”。

## 第 9 页｜单注意力头：同一目标节点的入边竞争权重

### 本页讲什么

- 对目标节点 `i`，一个注意力头接收所有允许的入边 `j → i`，其中包含自连接 `i → i`。
- 该头先将节点表示投影至 16 维：`z_j^(k) = W^(k)h_j`；再结合源节点与目标节点计算边分数：`e_(j→i)^(k) = LeakyReLU(a_src^T z_j + a_dst^T z_i)`。
- softmax 只在同一目标节点 `i` 的入边内进行：`α_(j→i)^(k) = exp(e_(j→i)) / Σ_(u→i) exp(e_(u→i))`。每个目标节点的入边注意力和为 1。
- 加权聚合输出为 `m_i^(k) = Σ_(j→i) α_(j→i)^(k)z_j`；训练时对注意力使用 0.1 dropout。不同受试者的节点表征不同，因此注意力也不同。

### PPT 应放什么

- 用入边星形图作为整页主图：中心是目标节点 `i`（例如左海马），周围放 4 个邻居，其中一个是 `i` 自身。所有箭头均指向中心。

```mermaid
flowchart LR
    J1["j₁"] -->|"α₁"| I["target node i"]
    J2["j₂"] -->|"α₂"| I
    J3["j₃"] -->|"α₃"| I
    SI["self i"] -->|"αself"| I
    I --> M["single-head output
m_i^(k) ∈ R^16"]
```

- 浅蓝细线表示允许边存在，紫色箭头的深浅和粗细表示该受试者学习到的 `α_(j→i)`；不要使用相关系数大小表示注意力。
- 图侧边只保留三个步骤：`16-D projection → edge score + LeakyReLU → softmax over incoming edges`。

### 核心要点

注意力不重新构造图；它在固定允许邻居中，对每个目标 ROI 和每名受试者重新分配信息权重。

## 第 10 页｜完整 GAT：两层多头注意力完成受试者级分类

### 本页讲什么

- 主模型有两层稀疏 GAT。每层有 4 个独立注意力头，每头输出 16 维，拼接后每个节点为 64 维。
- 第 1 层将 `94×56` 节点特征更新为 `94×64`，随后经过 LayerNorm、ELU 与 dropout 0.3；第 2 层保持 `94×64`，随后经过 LayerNorm 与 ELU。
- 两层后，对 94 个节点分别做 mean pooling 和 max pooling，拼接为 128 维受试者表示；分类器为 `128→64→3`，输出 CN、MCI、AD logits。
- 主模型不使用残差连接，共 16,771 个可训练参数。

### PPT 应放什么

- 用一条横向管线作为本板块最重要的主图：

```mermaid
flowchart LR
    X["节点特征 X_s
94 × 56"] --> L1["GAT layer 1
4 heads × 16 = 64
LayerNorm → ELU → Dropout 0.3"]
    EI["固定 edge_index"] --> L1
    L1 --> L2["GAT layer 2
4 heads × 16 = 64
LayerNorm → ELU"]
    EI --> L2
    L2 --> P["Graph readout
mean(94×64) ⊕ max(94×64)
= 128"]
    P --> C["Classifier
Linear 128→64 → ELU → Dropout 0.3 → Linear 64→3"]
    C --> Y["CN / MCI / AD logits"]
```

- 将两个 GAT 方框均画成 4 条并行紫色窄带，每条标 `16-D head`，在出口汇合为 `64-D concat`。蓝色 `fixed edge_index` 作为侧输入同时连入两层。
- 在池化处画 94 个节点收缩为两根 64 维条带，再拼接为 128 维向量；不要将 mean 与 max 画成二选一。
- 右下角加参数卡：`2 attention layers · 4 heads/layer · 16,771 parameters`。

### 核心要点

主 GAT 的计算链路是“固定通信范围 → 受试者特异的多头注意力 → 图级读出 → 三分类”，最终预测的是受试者诊断而非单个脑区类别。


---

# 板块 5｜结果展示与总结

## 第 11 页｜GAT 在神经模型对比中表现最佳

### 本页讲什么

- GAT 的三种子验证 Macro-F1 为 `0.6355 ± 0.0046`。
- 在共享 `94×56` 输入下，GAT 高于：GNN `0.6104 ± 0.0168`、GraphSAGE `0.6040 ± 0.0011`、MLP `0.6039 ± 0.0173`、GCN `0.5878 ± 0.0086`。
- GAT 相比完整 MLP 的优势为 `0.0316`，相比参数量匹配 MLP 的优势为 `0.0521`。
- MCI 仍是困难类别；盲测尚未执行。

### PPT 应放什么

- 以 GAT 为视觉焦点的神经模型比较表或柱状图。
- Macro-F1 的均值和标准差；不要只展示单次最佳分数。
- 一条结论标签：`Highest validation Macro-F1 within matched neural inputs`。
- 一条边界标签：`Validation result only — no blind-test claim.`

### 核心要点

在共同输入、共同受试者划分与共同实验协议下，GAT 的验证表现优于其他神经对照模型；其中图模型共享同一拓扑。这一结论只限于验证阶段。

## 第 12 页｜总结与下一步

### 本页讲什么

- 项目完成了受试者级划分、训练集专属统计量和固定 ROI 图的可复现流程。
- GAT 在公平神经对比中取得最高验证 Macro-F1，因此进入最终评估。
- 当前没有盲测结果，也不作临床可用性或因果结论。
- 下一步是冻结配置、执行一次受保护盲测，并报告全量指标。

### PPT 应放什么

- 三个结论框：`Fair`、`Selected`、`Bounded`。
- 一条下一步流程：`Freeze → Handoff → Run once → Report all outputs`。
- 结尾保留简洁的 `Questions`。

### 核心要点

当前可靠结论是 GAT 的验证选择；下一项有效工作不是继续调参，而是在配置冻结后进行一次盲测并完整报告结果。
