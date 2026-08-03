# COMP9444 项目答辩逐页内容提纲

## 五个大板块与页面对应

| 板块 | 对应页面 | 作用 |
| --- | --- | --- |
| 1. 专业介绍 | 第 1–2 页 | 建立 AD 分型任务的医学与工程背景 |
| 2. Lecture Review | 第 3–4 页 | 回顾 AD 临床与影像研究、深度学习、图神经网络与注意力机制的发展 |
| 3. Data 介绍 | 第 5–7 页 | 说明样本、划分与模型输入 |
| 4. 方法说明 | 第 8–9 页 | 说明 GAT 与其他模型的公平比较 |
| 5. 结果展示与总结 | 第 10–11 页 | 汇报验证结果、结论边界与下一步 |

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

# 板块 4｜方法说明

## 第 8 页｜GAT 如何聚合脑区信息

### 本页讲什么

- GAT 在固定 ROI 图上执行两层、每层四头的注意力聚合。
- 每个节点根据当前特征为邻居信息学习不同权重。
- 节点表示经过图级池化后，输出 CN、MCI、AD 三分类。
- 与其他模型的差异在于聚合方式，而不是输入来源。

### PPT 应放什么

- `Subject features → 94 ROI nodes → Fixed graph → CN/MCI/AD logits` 流程。
- 标注两层、四头、注意力权重和图级池化。
- 一行对比：MLP 无边；GNN 均匀聚合；GCN 固定归一化；GraphSAGE 邻居均值；GAT 学习邻居权重。

### 核心要点

GAT 的核心能力是根据受试者的节点表示，自适应地强调不同邻居的信息。

## 第 9 页｜两个比较范围必须分开解读

### 本页讲什么

- 表格范围：SVM、随机森林、XGBoost 使用 193 维特征。
- 神经范围：MLP、GNN、GCN、GraphSAGE、GAT 使用共享 `94×56` 输入。
- 只有神经范围可以直接回答“哪种聚合机制更有效”。
- 不同输入空间的结果不能合并为一个绝对排名。

### PPT 应放什么

- 左右两列：`Tabular reference` 与 `Matched neural comparison`。
- 左列列出 SVM / RF / XGBoost 与 193 维输入。
- 右列列出 MLP / GNN / GCN / GraphSAGE / GAT 与 `94×56` 输入。
- 底部用醒目文字说明：`Rank only within the same comparison scope.`

### 核心要点

GAT 的主结论是“在匹配输入的神经模型中表现最佳”，不是“在所有不完全相同的模型中绝对最佳”。

---

# 板块 5｜结果展示与总结

## 第 10 页｜GAT 在神经模型对比中表现最佳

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

在共享输入、共享图和共享实验协议下，GAT 的验证表现优于其他神经对照模型；这一结论只限于验证阶段。

## 第 11 页｜总结与下一步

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
