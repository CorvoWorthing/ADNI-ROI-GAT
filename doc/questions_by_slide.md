# PPT 逐页老师提问题库与标准答案

本文件严格按照 `COMP9444_GAT_Final_Presentation_with_Methods.pptx` 的 18 页顺序编排。每一题都有：中文标准答案，以及可直接口述的英文答案。

## 使用前的必要修正

- 第 13 页的 `0.6355 ± 0.0046`、第 14 页的 `0.641 ± 0.0046` 与当前验证汇总并不一致。当前验证汇总的 GAT 三种子结果是 `0.633957 ± 0.006805`。答辩前必须统一所有数字、排名和误差条。
- `0.640962` 是一个单独 seed 的最佳验证结果，不能写成三种子平均结果。
- 第 14 页的蓝红柱状图实际上接近“GAT 单次最好结果与其他模型单次较低结果”的极值展示，不适合作为主比较。主比较应是每个模型各一个“三种子均值 ± 标准差”的柱。
- 讲稿备注第 6 至 12 页有错位。尤其是构图、attention 和完整模型的备注，答辩前要移到相应页面。

---

## Slide 1 — Title, team, and validation-only scope

### Q1. 这个项目最终要解决的任务是什么？

**中文标准答案：**

这是基于 ADNI 结构性 T1 MRI 的 ROI 测量，对受试者进行 CN、MCI、AD 三分类的任务。核心问题不是单纯追求最高分，而是检验：在相同输入和相同数据划分下，GAT 的自适应邻居加权是否比固定聚合更有效。

**English answer:**

This project uses ROI measurements from ADNI structural T1 MRI to classify subjects as CN, MCI, or AD. The main question is not only to obtain a high score, but to test whether GAT's adaptive neighbour weighting is more effective than fixed aggregation under the same inputs and data split.

### Q2. 为什么标题强调 ROI features，而不是直接用原始 MRI？

**中文标准答案：**

原始 MRI 是高维体素数据，需要更大的样本规模和更复杂的视觉模型。我们使用 FreeSurfer 提取的 ROI 测量，把问题聚焦在可追溯的脑区层面，并能够明确构造节点与边。

**English answer:**

Raw MRI consists of high-dimensional voxel data and normally requires larger datasets and more complex vision models. We use FreeSurfer ROI measurements to work at a traceable brain-region level, where nodes and edges can be defined explicitly.

### Q3. 为什么你们只报告 validation，而不是 test result？

**中文标准答案：**

当前报告的是模型选择阶段的验证证据。测试集必须在模型、超参数和解释策略冻结后，由未见测试结果的人进行一次性评估；否则测试集会被反复用于调参，失去独立评估意义。

**English answer:**

This presentation reports validation evidence from the model-selection stage. The test set must be evaluated once after the model, hyperparameters, and interpretation plan are frozen, ideally by someone who has not seen test outcomes. Otherwise, the test set would become another tuning set.

---

## Slide 2 — Motivation: why model ROI relationships?

### Q1. 什么叫“分布式 ROI 变化”？

**中文标准答案：**

它表示疾病相关的结构差异未必只出现在一个脑区，而可能以多个脑区的细微组合变化表现出来。因此，只把所有 ROI 当作彼此独立的表格列，可能忽略跨脑区的信息模式。

**English answer:**

Distributed ROI change means that disease-related structural differences may appear as a subtle combination across several regions rather than a change in one isolated region. Treating all ROIs as independent table columns can miss these cross-region patterns.

### Q2. 为什么 MCI 在图中被描述为 ambiguous？

**中文标准答案：**

MCI 位于正常老化和 AD 的连续谱中，部分受试者的结构特征接近 CN，部分又接近 AD，因此类别边界更模糊。这个生物学与数据分布上的重叠，解释了为什么 MCI 通常是最难分类的一类。

**English answer:**

MCI lies on a continuum between normal ageing and AD. Some subjects have structural patterns closer to CN and others closer to AD, so its class boundary is less clear. This overlap explains why MCI is usually the most difficult class to classify.

### Q3. 如果 ROI 之间有关系，为什么不直接用全连接图？

**中文标准答案：**

全连接图会让每个节点接收过多且可能无关的信息，增加参数学习难度，也更容易产生过平滑。我们使用稀疏固定图，只保留自连接、左右同名连接和训练集支持的同侧关系，再由 GAT 学习这些允许边的重要性。

**English answer:**

A fully connected graph would allow every node to receive a large amount of potentially irrelevant information, making learning harder and increasing the risk of oversmoothing. We use a sparse fixed graph with self-links, bilateral homologous links, and training-supported within-hemisphere relations, then let GAT learn the importance of the permitted edges.

### Q4. 图中的脑网络是不是对真实大脑连接的医学声明？

**中文标准答案：**

不是。这里的图是一个建模结构，用来规定哪些 ROI 可以交换信息。它不等同于个体的功能连接、解剖纤维连接，也不构成医学因果结论。

**English answer:**

No. The graph is a modelling structure that specifies which ROIs may exchange information. It is not an individual's functional connectivity, anatomical fibre connectivity, or a medical causal conclusion.

---

## Slide 3 — Professional introduction and research question

### Q1. ADNI 在这个项目中提供了什么？

**中文标准答案：**

ADNI 是一个纵向、多中心的阿尔茨海默病研究数据库。它提供 MRI、临床评估、PET、遗传和其他资料；本项目只使用 T1 结构 MRI 的 FreeSurfer ROI 测量，以及对应的诊断标签。

**English answer:**

ADNI is a longitudinal, multi-centre Alzheimer's disease research dataset. It provides MRI, clinical assessments, PET, genetics, and other data. This project uses only FreeSurfer ROI measurements from structural T1 MRI and the corresponding diagnostic labels.

### Q2. FreeSurfer 在流程中起什么作用？

**中文标准答案：**

FreeSurfer 对结构 MRI 进行脑区分割和测量，输出各 ROI 的体积、皮层厚度等数值。它把影像转成有明确脑区语义的表格特征，供后续图模型使用。

**English answer:**

FreeSurfer segments the structural MRI and measures regions, producing values such as ROI volume and cortical thickness. It converts images into tabular features with explicit regional meaning for the later graph model.

### Q3. 为什么研究问题强调 fair neural-model comparison？

**中文标准答案：**

如果不同模型使用不同特征、不同受试者或不同切分，分数差异不能归因于模型机制。我们的直接神经对照共享同一批样本、同一 `94×56` 输入和同一数据划分，因此主要比较的是聚合机制。

**English answer:**

If models use different features, subjects, or splits, score differences cannot be attributed to the model mechanism. Our direct neural controls share the same subjects, the same 94 by 56 input, and the same split, so the main comparison is between aggregation mechanisms.

### Q4. 你们是在做疾病阶段分类还是疾病进展预测？

**中文标准答案：**

当前是横断面的三分类任务，不是纵向转换预测。虽然原始数据有随访记录，但主实验只保留每位受试者最早一次有标签扫描，以优先保证独立受试者级验证。

**English answer:**

The current task is cross-sectional three-class classification, not longitudinal conversion prediction. Although the source dataset contains follow-up visits, the main experiment retains the earliest labelled scan for each subject to prioritise independent subject-level evaluation.

---

## Slide 4 — Why graph-based ROI modelling?

### Q1. 为什么所有受试者使用相同的节点顺序？

**中文标准答案：**

固定节点语义让每个张量位置始终对应同一个半球、同一个 ROI。这样模型比较和 attention 输出才可以审计；否则第十个节点在不同受试者中代表不同脑区，解释会失去意义。

**English answer:**

Fixed node semantics ensure that the same tensor position always represents the same ROI and hemisphere. This makes model comparison and attention outputs auditable. Otherwise, a node index could refer to different regions across subjects, making interpretation meaningless.

### Q2. 为什么图中既有 self、bilateral，又有 correlation edge？

**中文标准答案：**

self-loop 保留每个 ROI 自己的信息；bilateral edge 表示左右同名脑区的自然对应；correlation edge 则提供训练集支持的同侧结构协变候选关系。三者结合，但不把任何一种边解释为疾病因果。

**English answer:**

Self-loops retain each ROI's own information. Bilateral edges represent the natural correspondence between matching left and right ROIs. Correlation edges provide training-supported candidates for within-hemisphere structural covariance. Their combination is not interpreted as disease causality.

### Q3. 固定图会不会限制模型，忽略个体差异？

**中文标准答案：**

固定图限制的是候选信息通道，以保证结构一致和避免泄漏；个体差异仍由每个人的 ROI 特征和 subject-specific attention 表达。它是在可比性、可解释性和灵活性之间的有意取舍。

**English answer:**

The fixed graph restricts the candidate information channels to keep structure consistent and prevent leakage. Individual differences are still represented through each subject's ROI features and subject-specific attention. This is an intentional trade-off between comparability, interpretability, and flexibility.

### Q4. 为什么这页特别写“not causal inference”？

**中文标准答案：**

因为模型能预测或关注某些 ROI 关系，并不说明这些关系导致 AD。数据是观察性数据，且 attention 是预测模型内部权重，所以只能产生可检验的假设，不能替代因果研究或临床证据。

**English answer:**

Prediction performance or attention on an ROI relation does not show that the relation causes AD. The data are observational and attention is an internal predictive weight, so the model can only generate testable hypotheses rather than replace causal studies or clinical evidence.

---

## Slide 5 — Problem statement and model comparison

### Q1. 94 个节点是怎么得到的？

**中文标准答案：**

我们保留 47 个 ROI 名称，并把每个名称的左、右半球分别表示为一个节点，因此得到 `47 × 2 = 94` 个节点。

**English answer:**

We retain 47 ROI names and represent the left and right hemispheres of each ROI as separate nodes, giving 47 times 2, or 94 nodes.

### Q2. “learning different neighbour importance”具体是什么意思？

**中文标准答案：**

它表示对目标 ROI 来说，模型不假设所有允许邻居同等重要，而是根据该受试者的特征学习每条入边的相对权重。这个机制是 GAT 相对固定聚合模型的核心差异。

**English answer:**

It means that, for a target ROI, the model does not assume that all permitted neighbours are equally important. It learns the relative weight of each incoming edge from the current subject's features. This is GAT's main difference from fixed aggregation models.

### Q3. MLP 明明没有边，为什么也属于 matched comparison？

**中文标准答案：**

MLP 与图模型共享同一批受试者、同一 `94×56` 节点特征和同一切分，但它会展平输入并故意不使用边。它是“没有任何图聚合时，深度模型能做到什么”的对照，因此不能说它共享图边，只能说它共享输入与评估协议。

**English answer:**

The MLP shares the same subjects, the same 94 by 56 node features, and the same split as the graph models, but it flattens the input and deliberately uses no edges. It tests what a deep model can do without graph aggregation. Therefore, it shares inputs and evaluation protocol, not graph edges.

### Q4. 为什么要有 parameter-matched MLP？

**中文标准答案：**

完整 MLP 的参数量远大于 GAT。parameter-matched MLP 把容量压到接近 GAT，用来排除“GAT 只是因为模型大小不同才表现更好”的解释。

**English answer:**

The full MLP has far more parameters than GAT. The parameter-matched MLP reduces capacity to approximately the GAT size, helping rule out the explanation that GAT performs better simply because of a different parameter count.

### Q5. 为什么 SVM、Random Forest、XGBoost 被称为 external baselines？

**中文标准答案：**

它们使用 193 维展平 ROI 特征，而不是神经模型的 `94×56` 节点张量，因此输入表示不同。它们可作为传统表格学习的参考，但不能和主神经表混成单一“谁最好”的排名。

**English answer:**

They use 193-dimensional flattened ROI features rather than the 94 by 56 node tensor used by the neural models. They are useful references for traditional tabular learning, but they must not be merged into one overall ranking with the matched neural comparison.

---

## Slide 6 — Literature review: aggregation mechanisms

### Q1. GraphSAGE 的“neighbour mean”到底做了什么？

**中文标准答案：**

它把一个节点所有邻居的信息按平均方式汇总。它允许利用邻域信息，但不区分哪个邻居在当前样本中更重要。

**English answer:**

GraphSAGE aggregates a node's neighbour messages by averaging them. It uses neighbourhood information, but it does not distinguish which neighbour is more important for the current sample.

### Q2. GCN 的“fixed, not learned”指什么？

**中文标准答案：**

这里指邻居相对贡献主要由固定图结构和归一化规则决定，而不是像 GAT 那样为每个受试者、每个目标节点重新学习 attention 权重。GCN 仍学习层参数，但不学习每条边的样本自适应相对权重。

**English answer:**

Here, fixed means that relative neighbour contribution is mainly determined by the graph structure and normalization rule, rather than by subject-specific attention weights. GCN still learns layer parameters, but it does not learn sample-adaptive relative weights for individual edges as GAT does.

### Q3. “Important regions may receive higher attention”是不是预先假定海马一定最重要？

**中文标准答案：**

不是。它只是可检验假设：模型可能在预测时更重视某些 ROI 或关系。我们不能预先指定某个脑区必须重要，更不能把训练出的高 attention 直接解释成病因。

**English answer:**

No. It is a testable hypothesis that the model may rely more on some ROIs or relations during prediction. We do not pre-specify that any region must be important, and high learned attention cannot be interpreted directly as a cause of disease.

### Q4. 文献综述在这个项目中支持什么，而不支持什么？

**中文标准答案：**

它支持 FreeSurfer ROI 测量、图神经网络聚合机制和 GAT 的方法动机；但文献不能替代本项目自己的验证。我们仍需用同一数据协议比较 GAT、GCN、GraphSAGE 等模型。

**English answer:**

The literature supports the motivation for FreeSurfer ROI measurements, graph aggregation, and GAT. However, it cannot replace validation in this project. We still need to compare GAT, GCN, GraphSAGE, and other models under the same data protocol.

---

## Slide 7 — Data range and project scope

### Q1. 为什么强调 ADNI 是 longitudinal、multicentre、observational？

**中文标准答案：**

纵向说明同一受试者可能有多次扫描，多中心说明存在扫描仪与站点差异，观察性说明不能做因果结论。这三个属性直接决定了我们必须按 RID 划分、控制输入范围，并谨慎解释结果。

**English answer:**

Longitudinal data mean that one subject may have multiple scans. Multi-centre data imply scanner and site variation. Observational data do not support causal conclusions. These properties motivate RID-level splitting, controlled input scope, and cautious interpretation.

### Q2. 为什么只使用 T1 MRI 和诊断标签？

**中文标准答案：**

这是一个有意缩小的研究范围：先检验结构 MRI ROI 图本身能否支持分类及图聚合比较。PET、遗传、体液指标和临床变量没有进入模型，因此结果不能被说成多模态诊断结果。

**English answer:**

This is an intentional scope restriction: we first test whether a structural MRI ROI graph supports classification and graph-aggregation comparison. PET, genetics, fluid markers, and clinical variables are not model inputs, so the result must not be presented as a multimodal diagnostic result.

### Q3. 既然年龄、性别、教育会影响脑结构，为什么排除它们？

**中文标准答案：**

排除它们是为了让所有模型比较聚焦于 MRI ROI 信息，而不是让临床变量改变模型间的信息条件。这也意味着残余混杂仍是局限，后续可在明确的多模态设计中加入协变量。

**English answer:**

They are excluded so that model comparisons focus on MRI ROI information rather than giving some models additional clinical information. This means residual confounding remains a limitation, and future work could include covariates in an explicitly multimodal design.

### Q4. 多中心扫描仪差异如何处理？

**中文标准答案：**

我们只保留数据中已经 harmonised 的 ROI 数值列，并在训练集上拟合标准化参数，再冻结并应用到验证和未来测试。这样减少了部分批次差异，但不能替代真正的外部站点泛化验证。

**English answer:**

We retain the ROI measurement columns that have already been harmonised in the dataset, fit standardisation parameters on training data only, and freeze them for validation and future testing. This reduces some batch effects but does not replace genuine external site-generalisation validation.

---

## Slide 8 — Cohort construction

### Q1. 10,526、8,516、2,760 分别代表什么？

**中文标准答案：**

10,526 是 FreeSurfer 访问记录数，8,516 是有标签的访问记录数，2,760 是每位 RID 只保留最早一次有标签 T1 后的独立受试者数。三者不是同一层级，不能相互替代。

**English answer:**

10,526 is the number of FreeSurfer visit records, 8,516 is the number of labelled visit records, and 2,760 is the number of independent subjects after retaining the earliest labelled T1 scan for each RID. These are different data levels and must not be used interchangeably.

### Q2. 为什么只保留 first scan？会不会浪费纵向信息？

**中文标准答案：**

会放弃一部分纵向信息，但这是为了让主实验成为干净的受试者级分类比较，并避免同一人跨训练与验证的泄漏。纵向变化预测是另一个合理任务，应单独设计时间序列和按 RID 分组的实验。

**English answer:**

It does discard some longitudinal information, but it makes the main experiment a clean subject-level classification comparison and prevents one person from appearing across training and validation. Longitudinal change prediction is a valid separate task that should use a dedicated temporal design with RID grouping.

### Q3. 训练、验证、测试的具体人数和类别数是多少？

**中文标准答案：**

训练集是 1,932 人：CN 845、MCI 812、AD 275；验证集是 414 人：CN 181、MCI 174、AD 59；测试集也保留 414 人，并保持相同类别数。当前选择模型时只使用训练和验证数据。

**English answer:**

The training set contains 1,932 subjects: 845 CN, 812 MCI, and 275 AD. The validation set contains 414 subjects: 181 CN, 174 MCI, and 59 AD. The test set also contains 414 subjects with the same class counts. Only training and validation data are used for current model selection.

### Q4. 这页为什么同时展示 visit-level 图和 subject-level split 图？

**中文标准答案：**

左侧背景图用于说明原始数据的访问、年龄、设备和诊断分布；右侧卡片才定义冻结的受试者级主实验切分。展示两者是为了透明说明数据来源，但汇报结果时必须以右侧 subject-level split 为准。

**English answer:**

The background charts describe the source data at the visit level, including visits, age, devices, and diagnoses. The cards on the right define the frozen subject-level split for the main experiment. Both are shown for transparency, but reported model results must use the subject-level split.

### Q5. AD 类少很多，会不会让结果偏向 CN 和 MCI？

**中文标准答案：**

这是风险，所以训练使用仅由训练集频数计算的反比类别权重；选择模型主要看 Macro-F1 和每类指标，而不是整体 Accuracy。AD 的召回和 F1 会被单独检查，不能被多数类掩盖。

**English answer:**

Yes, this is a risk. Training uses inverse class weights calculated only from training frequencies. We select models mainly by Macro-F1 and inspect per-class metrics rather than relying on overall accuracy. AD recall and F1 are examined separately and cannot be hidden by majority-class performance.

### Q6. 测试集既然显示在图上，是否已经被使用？

**中文标准答案：**

没有。图中显示测试集是为了说明冻结的切分规模；当前验证流程不读取测试行、不用测试集选择模型，也不据此修改任何超参数。

**English answer:**

No. The test set is shown only to document the frozen split size. The current validation workflow does not read test rows, select models with the test set, or modify hyperparameters based on test outcomes.

---

## Slide 9 — Features become input

### Q1. 193 ROI features 和 94×56 的关系是什么？

**中文标准答案：**

193 是传统表格模型使用的展平 ROI 特征数。神经模型把可配对的左右 ROI 组织为 94 个节点，并为每个节点建立 56 维特征，因此输入形状是 `subjects × 94 × 56`。

**English answer:**

193 is the number of flattened ROI features used by traditional tabular models. Neural models organise paired left-right ROIs into 94 nodes and construct 56 features per node, giving an input shape of subjects by 94 by 56.

### Q2. 56 个节点通道具体包含什么？

**中文标准答案：**

52 个基础通道包含体积、厚度、厚度可用性、半球标识和 ROI 身份标识；额外 4 维是相对训练集 CN 参考的体积与厚度偏离，以及左右同名 ROI 的体积与厚度差。这四维不包含年龄、性别或其他临床资料。

**English answer:**

The 52 base channels include volume, thickness, thickness availability, hemisphere identity, and ROI identity. The extra four are volume and thickness deviation from the training-CN reference, plus volume and thickness differences between bilateral homologues. These four do not include age, sex, or other clinical variables.

### Q3. 为什么有些节点需要 thickness availability？

**中文标准答案：**

不是所有 ROI 都有同类型的皮层厚度测量。availability 指示器明确告诉模型该厚度值是否真实可用，避免把“没有该测量”误解为“厚度恰好为零”。

**English answer:**

Not every ROI has the same type of cortical-thickness measurement. The availability indicator tells the model whether a thickness value is genuinely available, preventing it from interpreting a missing measurement as a true thickness of zero.

### Q4. CN deviation 特征会不会泄漏诊断标签？

**中文标准答案：**

不会。它使用的是训练集 CN 受试者的 ROI 均值和标准差作为固定参考，再计算所有样本相对该参考的偏离；验证和测试样本的标签不参与任何参考统计的估计。

**English answer:**

No. It uses ROI means and standard deviations estimated from training CN subjects as a fixed reference, then calculates each sample's deviation from that reference. Validation and test labels do not participate in estimating any reference statistic.

### Q5. 为什么传统模型和神经模型输入不同，还要同时展示？

**中文标准答案：**

它们回答不同问题。传统模型给出“直接用展平 ROI 表格时能达到什么参考水平”，神经主比较则检验“在同一节点张量下，不同聚合机制有什么差异”。必须分组报告，不可把它们混成一个机制排名。

**English answer:**

They answer different questions. Traditional models show the reference level achievable from flattened ROI tables, while the neural comparison tests how aggregation mechanisms differ under the same node tensor. They must be reported in separate groups and not combined into one mechanism ranking.

---

## Slide 10 — Fixed ROI graph: edge design and construction

### Q1. 三种边各自的作用是什么？

**中文标准答案：**

self-loop 让节点保留自己的转换后特征；bilateral edge 连接左右同名 ROI；covariance edge 连接同一半球中训练集体积正相关较强的 ROI。它们共同定义可传递信息的候选通道。

**English answer:**

Self-loops let a node retain its own transformed features. Bilateral edges connect matching left-right ROIs. Covariance edges connect strongly positively correlated ROI volumes within the same hemisphere, using training data. Together they define candidate information channels.

### Q2. 为什么 correlation 只能从训练集计算？

**中文标准答案：**

因为选边本身是一种从数据学习结构的步骤。若用验证或测试样本计算相关性，模型在训练前就已经接触到评估集分布，属于数据泄漏。

**English answer:**

Edge selection is itself a data-derived learning step. If validation or test samples were used to calculate correlations, the model would access evaluation-distribution information before training, which would be data leakage.

### Q3. 为什么只在同一半球内选择 correlation neighbours？

**中文标准答案：**

左右同名 ROI 的跨半球关系已经由 bilateral edge 单独、明确地建模。把 correlation selection 限制在同侧，能减少重复关系并保持图设计可解释。

**English answer:**

Cross-hemisphere relations between matching ROIs are already modelled explicitly through bilateral edges. Restricting correlation selection to within-hemisphere neighbours reduces duplicated relations and keeps the graph design interpretable.

### Q4. 为什么选正相关 top-4，而不是所有相关边？

**中文标准答案：**

top-4 让图保持稀疏，减少大量弱关系带来的噪声与过平滑风险。正相关只是选边规则，不是疾病机制声明；不同 K 的敏感性分析可以作为后续工作。

**English answer:**

Top-four selection keeps the graph sparse and reduces noise and oversmoothing from many weak relations. Positive correlation is only an edge-selection rule, not a disease-mechanism claim. Sensitivity analysis with different K values is a reasonable future extension.

### Q5. correlation value 会不会直接作为边权？

**中文标准答案：**

不会。correlation 只决定边是否进入固定 topology；对 GAT 而言，真正的信息传递权重是根据当前受试者特征学习出的 attention。

**English answer:**

No. Correlation only decides whether an edge enters the fixed topology. In GAT, the actual information-propagation weights are attention values learned from the current subject's features.

### Q6. 为什么要去重并补反向边？

**中文标准答案：**

两个节点可能互相把对方选为 top-4，因此需要去重，避免同一无向关系重复计数。之后补充两个方向，使两个节点都能在消息传递中接收对方的信息。

**English answer:**

Two nodes may select each other as top-four neighbours, so pairs are deduplicated to avoid counting one undirected relation twice. Reverse edges are then added so both nodes can receive information from each other during message passing.

---

## Slide 11 — One GAT attention head

### Q1. 这页的 j → i 表示什么？

**中文标准答案：**

它表示源节点 j 向目标节点 i 发送消息。GAT 会为每一条指向 i 的允许边计算 attention，然后把来自不同 j 的消息加权聚合到 i。

**English answer:**

It means that source node j sends a message to target node i. GAT computes attention for each permitted edge entering i and then aggregates messages from different j nodes into i using those weights.

### Q2. 浅蓝线和紫色粗线分别表示什么？

**中文标准答案：**

浅蓝线表示由固定图允许存在的候选边；紫色线宽表示某个受试者、某个 attention head 中学习到的 attention 大小。允许存在不等于一定重要。

**English answer:**

Pale-blue lines are candidate edges permitted by the fixed graph. Purple line width represents the learned attention magnitude for one subject and one attention head. Being permitted does not mean that an edge is always important.

### Q3. 为什么要先做 16 维线性投影？

**中文标准答案：**

线性投影把原始 56 维节点特征映射到一个适合学习关系的隐藏表示。每个 head 输出 16 维，四个 head 拼接后形成 64 维节点表示。

**English answer:**

The linear projection maps the original 56-dimensional node features into a hidden representation suitable for learning relations. Each head outputs 16 dimensions, and four heads are concatenated into a 64-dimensional node representation.

### Q4. LeakyReLU 在 attention score 中起什么作用？

**中文标准答案：**

它在边分数计算后引入非线性，同时在负值区域保留小梯度，减少普通 ReLU 将负值完全截断造成的训练问题。它是标准 GAT attention 打分的一部分。

**English answer:**

LeakyReLU introduces nonlinearity after edge-score calculation while retaining a small gradient for negative values. This avoids completely discarding negative scores as ordinary ReLU would. It is part of the standard GAT attention-scoring mechanism.

### Q5. 为什么 softmax 只对 incoming edges 做？

**中文标准答案：**

对于目标节点 i，我们需要比较“它该从哪些候选邻居接收多少信息”。在同一目标节点的入边之间做 softmax，attention 才表示一组总和为 1 的相对信息分配。

**English answer:**

For target node i, we need to compare how much information it should receive from each candidate neighbour. Applying softmax over incoming edges to the same target makes attention a relative allocation that sums to one.

### Q6. attention 是否会随受试者变化？

**中文标准答案：**

会。固定的是候选边集合，attention score 由当前受试者的节点特征计算，所以相同边可以在不同受试者中有不同权重。这是 subject-adaptive 的含义。

**English answer:**

Yes. The candidate-edge set is fixed, but attention scores are calculated from the current subject's node features. Therefore, the same edge can have different weights for different subjects. This is what subject-adaptive means.

---

## Slide 12 — Complete GAT architecture

### Q1. 请从输入到输出完整讲一遍模型。

**中文标准答案：**

每位受试者输入是 `94×56` 的节点张量。它经过两层稀疏 GAT；每层有 4 个 attention heads，每头 16 维，因此节点隐藏表示是 64 维。两层之间使用 LayerNorm、ELU 和 Dropout。最后对所有节点做 mean 和 max pooling，拼接成 128 维图表示，经 `128→64→3` 分类器输出 CN、MCI、AD。

**English answer:**

Each subject enters as a 94 by 56 node tensor. It passes through two sparse GAT layers, each with four attention heads and 16 dimensions per head, producing 64-dimensional node representations. LayerNorm, ELU, and dropout are used between layers. Finally, mean and max pooling over nodes are concatenated into a 128-dimensional graph representation, and a 128-to-64-to-3 classifier outputs CN, MCI, and AD.

### Q2. 为什么两层 GAT，不是一层或更多层？

**中文标准答案：**

两层允许进行两次局部消息聚合，使节点能够结合更丰富的邻域信息。层数过多可能增加过平滑和过拟合风险，因此这里使用了一个较小、冻结的架构，并用验证指标选择 checkpoint。

**English answer:**

Two layers allow two rounds of local message aggregation, so nodes can combine richer neighbourhood information. Too many layers can increase oversmoothing and overfitting risk. We therefore use a small frozen architecture and select checkpoints by validation performance.

### Q3. 多头 attention 的价值是什么？

**中文标准答案：**

不同 head 可以从不同表示子空间学习邻居关系，避免只依赖单一注意力模式。四个 head 的输出被拼接，而不是把一个 head 当作唯一正确的脑网络解释。

**English answer:**

Different heads can learn neighbour relations in different representation subspaces, rather than relying on one single attention pattern. The four outputs are concatenated; no individual head is treated as the uniquely correct brain-network explanation.

### Q4. LayerNorm、ELU 和 Dropout 分别解决什么问题？

**中文标准答案：**

LayerNorm 稳定隐藏表示的尺度，ELU 提供非线性，Dropout 在训练中随机屏蔽部分激活以降低过拟合。它们是训练稳定化组件，不是额外的医学特征。

**English answer:**

LayerNorm stabilises the scale of hidden representations, ELU provides nonlinearity, and dropout randomly suppresses some activations during training to reduce overfitting. They are optimisation and regularisation components, not additional medical features.

### Q5. 为什么同时用 mean pooling 和 max pooling？

**中文标准答案：**

mean pooling 概括整个脑图的平均模式，max pooling 保留最强的局部响应。两者拼接可同时保留全局和显著局部信息，比只使用一种读出更全面。

**English answer:**

Mean pooling summarises the average pattern across the whole graph, while max pooling preserves the strongest local response. Concatenating them retains both global and salient local information more completely than either readout alone.

### Q6. 主 GAT 是 residual GAT 吗？

**中文标准答案：**

不是。主比较使用的是普通四头稀疏 GAT，且与其他神经对照共享 56 维输入。残差 GAT 是探索性消融的一部分，不能与主模型结果混写。

**English answer:**

No. The main comparison uses an ordinary four-head sparse GAT with the same 56-dimensional input as the other neural controls. Residual GAT is an exploratory ablation and must not be mixed with the main-model result.

---

## Slide 13 — Results at a glance

### Q1. 你们的主要结果应该怎样准确表述？

**中文标准答案：**

正确表述是：在共享 `94×56` 输入、相同受试者切分和相同固定图的直接神经对照中，普通 GAT 取得最高的验证 Macro-F1。它是验证集上的机制比较结论，不是最终测试或临床结论。

**English answer:**

The accurate statement is: among direct neural controls sharing the 94 by 56 input, subject split, and fixed graph, ordinary GAT achieves the highest validation Macro-F1. This is a validation-stage mechanism-comparison conclusion, not a final test or clinical conclusion.

### Q2. 这页的 GAT 数字到底应该是多少？

**中文标准答案：**

答辩前必须统一。当前验证汇总文件报告的三种子 GAT 结果是 `0.633957 ± 0.006805`，可口述为 `0.634 ± 0.007`。不能同时保留这页的旧数字和下一页的单次 seed 数字。

**English answer:**

This must be unified before the presentation. The current validation summary reports a three-seed GAT result of 0.633957 plus or minus 0.006805, which can be spoken as 0.634 plus or minus 0.007. The older value on this slide and a single-seed value on the next slide must not both remain.

### Q3. 为什么结果排序和 PPT 中某些文字可能不同？

**中文标准答案：**

因为项目中存在不同日期的验证运行。答辩时必须以同一个冻结的 `neural_validation_summary` 重画全部结果图。当前汇总的顺序是 GAT、GraphSAGE、GNN、MLP、GCN、parameter-matched MLP；不要混用旧运行的排序。

**English answer:**

The project contains validation runs from different dates. Before presenting, every result figure should be regenerated from one frozen neural-validation summary. In the current summary, the order is GAT, GraphSAGE, GNN, MLP, GCN, and parameter-matched MLP. Do not mix rankings from older runs.

### Q4. 为什么要单独报告 class-level metrics？

**中文标准答案：**

因为 Macro-F1 是总体平均，仍不能显示每个类别具体错在哪里。逐类 Precision、Recall、F1 和混淆矩阵可以揭示 MCI 是否被系统性错分，以及 AD 的少数类表现是否被总体分数掩盖。

**English answer:**

Macro-F1 is an overall average and does not show exactly where each class fails. Per-class precision, recall, F1, and the confusion matrix reveal whether MCI is systematically misclassified and whether minority-class AD performance is hidden by the overall score.

### Q5. 为什么模型选择只能看 validation performance？

**中文标准答案：**

因为训练集用于拟合参数，验证集用于选择配置与 checkpoint，测试集用于最后一次独立评估。若用测试分数选择模型，测试结果就不再代表泛化能力。

**English answer:**

Training data fit model parameters, validation data select configurations and checkpoints, and test data are reserved for the final independent evaluation. If test scores select the model, they no longer represent generalisation performance.

---

## Slide 14 — Validation comparison chart

### Q1. 为什么每一组蓝色 GAT 柱几乎相同？

**中文标准答案：**

这正是该页需要修正的原因。现有图形接近把同一个 GAT 单次最好结果重复拿去和不同模型的单次较低结果比较；它只能作为极值示意，不能支持主结论。主图应改为每个模型一根柱，显示三种子均值与标准差。

**English answer:**

This is why the slide needs correction. The current graphic effectively repeats one best GAT run against lower single runs from other models. It can only be an extreme-case illustration and cannot support the main conclusion. The main chart should have one bar per model, showing the three-seed mean and standard deviation.

### Q2. `0.641` 可以怎么解释？

**中文标准答案：**

它接近 GAT seed 42 的单次最佳验证 Macro-F1 `0.640962`。如果保留，应明确标注为 representative best single run；它不能写成 `mean ± SD across three seeds`。

**English answer:**

It is close to the best single validation Macro-F1 for GAT seed 42, which is 0.640962. If it is retained, it must be labelled as a representative best single run. It cannot be labelled as a mean plus standard deviation across three seeds.

### Q3. 为什么要使用三个随机种子？

**中文标准答案：**

神经网络的随机初始化、训练顺序和 dropout 会带来波动。三个种子不能完全解决统计不确定性，但能避免只展示一次偶然表现较好的运行，并给出初步稳定性信息。

**English answer:**

Random initialisation, training order, and dropout create variation in neural-network outcomes. Three seeds do not eliminate statistical uncertainty, but they avoid presenting one accidentally favourable run and provide an initial measure of stability.

### Q4. GAT 高于其他模型，是否代表具有统计显著性？

**中文标准答案：**

不能直接这样说。三种子均值和标准差支持“在当前验证协议下表现更高”的描述，但正式显著性声明需要预先规定检验方法，并最好在独立测试或重复重采样下验证。

**English answer:**

Not directly. Three-seed means and standard deviations support the statement that GAT performs higher under the current validation protocol, but a formal significance claim needs a pre-specified testing method and ideally independent-test or repeated-resampling evidence.

---

## Slide 15 — Training behaviour and early stopping

### Q1. 为什么 training loss 降低，但 validation loss 后期上升或波动？

**中文标准答案：**

这通常表示模型继续拟合训练数据，但对未见验证数据的泛化不再改善，甚至可能开始过拟合。它不是模型“训练失败”，而是需要以验证指标选择合适 checkpoint 的信号。

**English answer:**

This usually means that the model continues to fit training data while generalisation to unseen validation data no longer improves and may begin to overfit. It is not necessarily training failure; it signals the need to select an appropriate checkpoint using validation metrics.

### Q2. 为什么 early stopping 监控 Macro-F1，而不是 validation loss？

**中文标准答案：**

主任务关注类别不平衡下的三类分类质量，Macro-F1 与最终选择目标一致。validation loss 仍被记录用于诊断训练过程，但 checkpoint 以验证 Macro-F1 最优为准。

**English answer:**

The main task concerns three-class performance under class imbalance, and Macro-F1 aligns with the final model-selection objective. Validation loss is still recorded to diagnose training behaviour, but checkpoints are selected by the best validation Macro-F1.

### Q3. 为什么图中只展示 seed 42？

**中文标准答案：**

这页明确是 representative run，用来解释 early stopping 如何工作，不代表三种子平均结果。主性能结论仍必须来自三种子汇总表。

**English answer:**

This slide is explicitly a representative run used to explain how early stopping works; it does not represent the three-seed average. The main performance conclusion must still come from the three-seed summary.

### Q4. 选了最佳 checkpoint 后，会不会又在验证集上过拟合？

**中文标准答案：**

验证集确实参与 checkpoint 选择，因此它提供的是模型选择证据，而不是完全独立泛化估计。这正是测试集仍需保持锁定、且最终只进行一次评估的原因。

**English answer:**

The validation set does participate in checkpoint selection, so it provides model-selection evidence rather than a fully independent generalisation estimate. This is exactly why the test set must remain locked and be evaluated only once at the end.

---

## Slide 16 — Error analysis and class-level performance

### Q1. 左侧 Precision、Recall、F1 各代表什么？

**中文标准答案：**

Precision 表示被预测为该类的样本中有多少正确；Recall 表示真实属于该类的样本中有多少被找回；F1 是二者的调和平均。三者一起看能区分“漏掉该类”和“误报该类”两种问题。

**English answer:**

Precision is the proportion of predicted cases of a class that are correct. Recall is the proportion of true cases of that class that are recovered. F1 is their harmonic mean. Together they distinguish missed cases from false positive cases.

### Q2. 这张混淆矩阵的行和列分别是什么？

**中文标准答案：**

行是真实类别，列是预测类别，并且每一行已归一化。因此对角线数值是该真实类别被正确预测的比例；例如 MCI 行中约 0.42 被预测为 MCI，约 0.43 被错分为 CN。

**English answer:**

Rows are true classes and columns are predicted classes, with each row normalised. Therefore, a diagonal value is the proportion of that true class predicted correctly. For example, about 0.42 of MCI cases are predicted as MCI, while about 0.43 are misclassified as CN.

### Q3. 为什么 MCI 常被预测为 CN，而不总是预测为 AD？

**中文标准答案：**

这反映当前结构 ROI 输入下，一部分 MCI 的模式更接近 CN，或者 MCI 的细微异常还不足以和正常老化稳定区分。它是当前数据和模型下的误差模式，不是所有 MCI 的医学结论。

**English answer:**

Under the current structural ROI input, some MCI patterns are closer to CN, or their subtle abnormalities are not sufficient to distinguish them reliably from normal ageing. This is an error pattern in the current data and model, not a medical conclusion about every MCI subject.

### Q4. 这一页是 seed 42，还是三种子平均？

**中文标准答案：**

当前版面存在口径混合风险：左图标注为 seed 42 的代表性逐类指标，右侧矩阵标注为三种子平均。答辩时应明确分别说明，或把标题拆开，避免让老师误以为两图来自同一统计层级。

**English answer:**

The current layout risks mixing statistical scopes: the left chart is labelled as representative seed-42 class metrics, while the matrix is labelled as a three-seed mean. The presentation should state this distinction clearly or split the titles, so the audience does not assume both plots use the same aggregation level.

---

## Slide 17 — Discussion and conclusion

### Q1. 你们所说的 interpretability 是什么层面的可解释性？

**中文标准答案：**

它是模型层面的可追溯性：每个节点对应明确 ROI，候选边有明确构建规则，attention 可显示模型在预测时如何分配信息。它不等于临床可解释性，也不等于因果解释。

**English answer:**

It is model-level traceability: each node corresponds to a defined ROI, candidate edges have explicit construction rules, and attention shows how the model allocates information during prediction. It is not the same as clinical interpretability or causal explanation.

### Q2. attention pattern 怎样成为 scientific value？

**中文标准答案：**

它可以提示在当前模型和数据切分下，哪些 ROI 关系被模型持续强调，从而提出可在独立队列、纵向数据或生物学研究中验证的假设。科学价值来自“提出并验证假设”，不是直接把权重当医学事实。

**English answer:**

It can indicate which ROI relations are consistently emphasised by the model under the current data and split, generating hypotheses that can be tested in independent cohorts, longitudinal data, or biological studies. Its scientific value comes from proposing and validating hypotheses, not from treating weights as medical facts.

### Q3. 为什么不可以把模型直接用于临床诊断？

**中文标准答案：**

它目前只有内部验证阶段的结果，没有独立外部验证、临床工作流验证、前瞻性研究或完整的风险评估。并且模型只使用 ROI 特征，未整合临床判断所需的全部信息。

**English answer:**

It currently has only internal validation-stage evidence and lacks independent external validation, clinical-workflow validation, prospective studies, and a complete risk assessment. It also uses only ROI features and does not integrate all information needed for clinical judgement.

### Q4. 你们最终的贡献是什么？

**中文标准答案：**

贡献不只是一个分数，而是一个可审计的比较流程：受试者级切分、训练集限定预处理、固定 ROI 图、匹配神经对照、类别敏感指标、三种子验证和测试集锁定。结果显示自适应邻居加权在这一受控比较中具有价值。

**English answer:**

The contribution is not only one score, but an auditable comparison workflow: subject-level splitting, training-only preprocessing, a fixed ROI graph, matched neural controls, class-sensitive metrics, three-seed validation, and a locked test set. The result indicates that adaptive neighbour weighting is useful in this controlled comparison.

---

## Slide 18 — Q&A page: closing answers to high-level challenges

### Q1. 如果只能用一句话总结，应该怎么说？

**中文标准答案：**

在按 RID 切分、训练集限定预处理和固定 ROI 图的条件下，普通 GAT 在共享 `94×56` 输入的神经对照中取得最高验证 Macro-F1，说明 subject-adaptive 邻居加权在当前分类任务中具有价值，但仍需盲测和外部验证。

**English answer:**

With RID-level splitting, training-only preprocessing, and a fixed ROI graph, ordinary GAT achieves the highest validation Macro-F1 among neural controls sharing the 94 by 56 input. This suggests that subject-adaptive neighbour weighting is useful for the current task, but blind testing and external validation are still required.

### Q2. 你们下一步最重要的工作是什么？

**中文标准答案：**

第一步是在不再改动模型的前提下完成一次性盲测；之后在独立站点或外部队列验证泛化性。再进一步，才是开展纵向转换预测、图结构敏感性分析和明确的多模态扩展。

**English answer:**

The first priority is a one-time blind test without further model changes. The next step is validating generalisation on an independent site or external cohort. Only after that should we extend to longitudinal conversion prediction, graph-structure sensitivity analysis, and explicitly designed multimodal models.

### Q3. 如果老师说“这只是工程，不是医学发现”，怎么回答？

**中文标准答案：**

我们同意当前结果首先是方法学和预测建模证据，而不是医学发现。项目的医学价值在于用透明、可追溯的 ROI 图流程提出可检验的神经影像假设，并为后续独立验证提供一个可复现的框架。

**English answer:**

We agree that the current result is first methodological and predictive-modelling evidence, not a medical discovery. Its medical value is to use a transparent and traceable ROI-graph workflow to generate testable neuroimaging hypotheses and provide a reproducible framework for later independent validation.
