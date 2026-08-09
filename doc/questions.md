# Potential Teacher Questions and Answers

This document is a rehearsal guide for the presentation. Each answer has a concise Chinese version followed by an English version that can be spoken directly.

> Before presenting, make sure every result slide uses one frozen validation summary. Do not mix a single-seed score with a three-seed mean and standard deviation.

## 1. What is the real research question?

**中文回答：**

我们不是要证明某个脑区导致疾病，而是在相同 ROI 输入、相同受试者划分下，检验“自适应地学习邻居重要性”是否比固定或均匀聚合更有利于 CN、MCI、AD 三分类。

**English answer:**

We are not trying to prove that a particular brain region causes disease. Under the same ROI input and subject split, we test whether adaptively learning neighbour importance improves CN, MCI, and AD classification compared with fixed or uniform aggregation.

## 2. Why use a graph instead of a standard MLP?

**中文回答：**

MLP 可以学习各 ROI 的组合，但没有显式利用脑区之间的信息传递关系。图模型把 ROI 作为节点，把合理的脑区关系作为允许传递信息的边；GAT 进一步允许不同受试者对不同邻居赋予不同权重。我们也保留了 MLP，正是为了检验图关系是否真正带来价值。

**English answer:**

An MLP can learn combinations of ROI features, but it does not explicitly model information exchange between regions. Our graph treats ROIs as nodes and plausible regional relationships as permitted edges. GAT can then assign different neighbour weights for different subjects. We retain an MLP as a control to test whether graph-based aggregation adds value.

## 3. Is this graph an individual brain connectome?

**中文回答：**

不是。每个人共享同一张固定 ROI 拓扑，变化的是该受试者的节点特征和 GAT 学到的 attention。它是可控的建模支架，不是个体功能连接组或真实因果网络。

**English answer:**

No. All subjects share one fixed ROI topology. What changes across subjects are the node features and the attention learned by GAT. It is a controlled modelling scaffold, not an individual functional connectome or a causal brain network.

## 4. Why is MCI the hardest class?

**中文回答：**

MCI 处在正常老化和 AD 的连续谱中，结构 MRI 的 ROI 特征可能同时与 CN、AD 重叠，所以边界最模糊。混淆矩阵也显示 MCI 的召回率和 F1 最低，且常被预测成 CN。

**English answer:**

MCI lies between normal ageing and AD on a disease continuum. Its structural MRI ROI pattern can overlap with both CN and AD, so its decision boundary is less clear. Our confusion matrix also shows that MCI has the lowest recall and F1, and it is often predicted as CN.

## 5. What is the key difference between GAT, GCN, and GraphSAGE?

**中文回答：**

三者使用相同节点和固定候选边。GCN 主要按固定归一化规则聚合，GraphSAGE 使用邻居均值，均匀 GNN 也是固定平均式消息传递；GAT 会针对当前受试者、当前目标节点，学习每个允许邻居的相对权重。

**English answer:**

They use the same nodes and the same candidate edges. GCN uses fixed normalized aggregation, GraphSAGE uses neighbour means, and the uniform GNN also uses fixed message aggregation. GAT learns the relative importance of every permitted neighbour for the current subject and target node.

## 6. Does high attention prove that an ROI is a disease biomarker or cause?

**中文回答：**

不能这样解释。attention 只说明模型在这个任务、这个数据划分和这个预测过程中更依赖哪条信息路径；它可以提出后续验证的影像学假设，但不能推出疾病因果关系。

**English answer:**

No. Attention only describes which information paths the model relies on for this task, split, and prediction process. It can generate neuroimaging hypotheses for future validation, but it cannot establish disease causality.

## 7. Why do more than ten thousand visits become 2,760 subjects?

**中文回答：**

一万多是 FreeSurfer 随访记录，带标签的记录有 8,516 条。主实验为避免同一人的重复扫描跨集合造成泄漏，每名受试者只保留最早一次有标签 T1 扫描，所以最终是 2,760 名独立受试者。

**English answer:**

The larger number refers to FreeSurfer follow-up records, of which 8,516 are labelled visits. To avoid repeated scans from one person crossing data partitions, the main experiment retains only the earliest labelled T1 scan for each subject. This gives 2,760 independent subjects.

## 8. Why split by RID rather than randomly by rows?

**中文回答：**

同一人的不同扫描高度相似。若一条扫描在训练、另一条在验证，模型可能记住个体特征而不是疾病模式，验证分数会虚高。因此整个流程按 RID 分组切分。

**English answer:**

Different scans from the same person are highly similar. If one scan is in training and another is in validation, the model may memorise person-specific patterns rather than disease-related patterns, which would inflate validation performance. Therefore, all splitting is grouped by RID.

## 9. How do you address class imbalance?

**中文回答：**

类别权重只由训练集标签频数计算，少数类 AD 被分错的损失更高；模型选择以 Macro-F1 为主，而不是整体 Accuracy；同时报告每类 Precision、Recall、F1 和混淆矩阵。我们不简单复制 AD 随访记录，以免扩大重复扫描偏差。

**English answer:**

Class weights are calculated only from the training-label frequencies, so misclassifying the smaller AD class receives a larger loss penalty. We select models by Macro-F1 rather than overall accuracy and report per-class precision, recall, F1, and confusion matrices. We do not simply duplicate AD visits because that could amplify repeated-scan bias.

## 10. Why exclude age, sex, education, and clinical variables?

**中文回答：**

这是有意控制范围。我们想先隔离结构 MRI ROI 图本身的价值，避免临床变量成为模型差异的来源。代价是不能消除所有潜在混杂，也不代表多模态模型一定没有更好表现。

**English answer:**

This is an intentional scope control. We first isolate the value of the structural MRI ROI graph itself, so clinical variables do not become an extra source of model differences. The trade-off is that we do not remove every possible confounder, and a multimodal model may perform differently.

## 11. How are scanner and site differences handled?

**中文回答：**

多中心、不同扫描仪确实会影响医学影像结果。我们只保留经过 harmonisation 的 ROI 数值列，并且训练集拟合标准化参数，再固定应用到验证和未来测试数据。但跨中心泛化仍是局限，需要独立外部队列验证。

**English answer:**

Multi-centre and scanner differences can affect medical-imaging results. We retain harmonised ROI measurement columns and fit standardisation parameters on the training set only, then apply the frozen parameters to validation and future test data. However, cross-site generalisation remains a limitation and needs external-cohort validation.

## 12. Why do 193 ROI features become 94 graph nodes?

**中文回答：**

193 个是展平的 ROI 测量。图模型选取 47 个 ROI 名称，并为左右半球分别建节点，因此是 94 个节点；一个节点可包含体积、厚度以及身份和半球信息。

**English answer:**

The 193 features are flattened ROI measurements. For the graph, we select 47 ROI names and create separate left- and right-hemisphere nodes, giving 94 nodes. Each node can contain its volume, thickness, ROI identity, and hemisphere information.

## 13. What are the 56 node channels?

**中文回答：**

前 52 维描述节点本身：体积、厚度、厚度是否可用、半球标识和 ROI 身份。后 4 维是相对训练集 CN 参考的体积/厚度偏离，以及左右同名 ROI 的体积/厚度差异。CN 参考统计只从训练集 CN 估计。

**English answer:**

The first 52 channels describe the node itself: volume, thickness, thickness availability, hemisphere identity, and ROI identity. The final four channels describe volume and thickness deviation from the training-CN reference, plus left-right volume and thickness differences. The CN reference statistics are estimated only from training CN subjects.

## 14. How are graph edges constructed?

**中文回答：**

有三类：每个节点的 self-loop、左右同名 ROI 的双侧连接、以及在同一半球内由训练集 ROI 体积正相关选出的 top-4 邻居。去重后再补反向边，所有受试者使用同一拓扑。

**English answer:**

There are three edge types: a self-loop for each node, bilateral links between matching left and right ROIs, and the top four positively correlated volume neighbours within each hemisphere, selected from the training set. We deduplicate pairs, add reverse edges, and use the same topology for every subject.

## 15. Why use only positive top-four correlation neighbours?

**中文回答：**

这样能保持图稀疏，只保留每个 ROI 最强的一小组同侧结构协变候选，减少噪声和过密连接带来的过平滑。top-4 是冻结的结构超参数；更系统的 K 敏感性分析是合理的后续工作。

**English answer:**

This keeps the graph sparse and retains a small set of the strongest within-hemisphere structural-covariance candidates for each ROI. It reduces noise and avoids excessive graph density and oversmoothing. Top-four is a frozen structural hyperparameter; a broader sensitivity analysis over K is a reasonable next step.

## 16. How do you avoid leakage in graph construction?

**中文回答：**

相关性只在训练集 ROI 体积上计算；验证和测试数据都不参与选边。标准化、CN 参考统计和类别权重也遵守同样的训练集限定原则。

**English answer:**

The correlations are computed only from training-set ROI volumes; validation and test data do not participate in edge selection. Standardisation, CN-reference statistics, and class weights follow the same training-only rule.

## 17. Is correlation the same as the GAT edge weight?

**中文回答：**

不是。相关性只决定一条边是否允许存在，不作为固定传播权重。GAT 随后对允许的入边做 attention 打分和 softmax，因此同一条边对不同受试者可以有不同重要性。

**English answer:**

No. Correlation only determines whether an edge is permitted; it is not used as a fixed propagation weight. GAT then scores the permitted incoming edges and applies softmax, so the same edge can have different importance for different subjects.

## 18. What happens inside one attention head?

**中文回答：**

对目标节点 i 和每个邻居 j，先把特征投影到低维表示；然后根据 i、j 的表示计算边分数，经 LeakyReLU 后，在所有指向 i 的边上做 softmax；最后按权重加总邻居消息，得到 i 的新表示。

**English answer:**

For target node i and each neighbour j, features are first projected into a lower-dimensional representation. The model computes an edge score from the representations of i and j, applies LeakyReLU, normalises scores with softmax over edges entering i, and then aggregates neighbour messages using those weights to form an updated representation of i.

## 19. Why normalise attention over incoming edges?

**中文回答：**

因为问题是目标节点 i 应该从哪些信息源接收多少信息。对同一目标节点的候选消息归一化后，权重才是可比较的相对分配，并且总和为 1。

**English answer:**

The question is how much information target node i should receive from each candidate source. Normalising candidate incoming messages for the same target makes the weights comparable relative allocations that sum to one.

## 20. Why use four attention heads with 16 dimensions each?

**中文回答：**

多头让模型可以从不同子空间学习不同的邻居关系；每头 16 维，拼接后是 64 维。在模型容量和稳定性之间，这是冻结后的主模型配置，而不是唯一具有生物学意义的设定。

**English answer:**

Multiple heads allow the model to learn different neighbour relations in different representation subspaces. Each head has 16 dimensions, producing 64 dimensions after concatenation. This is the frozen main-model configuration for capacity and stability, not a uniquely biological setting.

## 21. Why use two GAT layers and mean-plus-max pooling?

**中文回答：**

两层允许信息经过两次局部聚合。最后 mean pooling 概括全脑的平均模式，max pooling 保留最突出的局部异常，再拼接成 128 维图级表示用于三分类。

**English answer:**

Two layers allow two rounds of local information aggregation. Mean pooling summarises global average patterns, while max pooling preserves the strongest local signals. They are concatenated into a 128-dimensional graph representation for three-class prediction.

## 22. Is the GAT result only due to having more parameters?

**中文回答：**

主 GAT 有 16,771 个可训练参数。我们额外加入了约 15,819 参数的 matched MLP；GAT 仍更好，因此结果不能只归因于模型容量。

**English answer:**

The main GAT has 16,771 trainable parameters. We also include a parameter-matched MLP with about 15,819 parameters. GAT still performs better, so the result cannot be explained only by model capacity.

## 23. How should the validation comparison bar chart be read?

**中文回答：**

应看三种子验证的平均 Macro-F1 和标准差，而不是单次最高分。主结论是 GAT 在共享 94×56 输入的匹配神经对照中平均最好；误差条反映随机初始化带来的波动。

**English answer:**

The relevant quantity is the mean Macro-F1 and standard deviation across three seeds, not the best single run. The main conclusion is that GAT has the highest average performance among matched neural controls using the shared 94 by 56 input. Error bars reflect variation from random initialisation.

## 24. Why select Macro-F1 rather than accuracy?

**中文回答：**

因为三类数量不平衡，而且我们特别关心 MCI、AD 不能被多数类表现掩盖。Macro-F1 先分别计算 CN、MCI、AD 的 F1，再等权平均。

**English answer:**

The classes are imbalanced, and we do not want performance on CN to hide weak MCI or AD performance. Macro-F1 computes F1 separately for CN, MCI, and AD, then gives each class equal weight in the final average.

## 25. Why does the confusion matrix show that MCI is difficult?

**中文回答：**

这是按真实类别逐行归一化的矩阵，所以每一行表示该真实类别被预测到各类的比例。MCI 只有约 0.42 被正确识别，约 0.43 被错分为 CN；CN 和 AD 的对角线比例更高。

**English answer:**

The matrix is row-normalised by true class, so each row shows how that true class is predicted. Only about 0.42 of MCI cases are correctly identified, while about 0.43 are predicted as CN. CN and AD have higher diagonal proportions.

## 26. What do the training curves indicate?

**中文回答：**

训练损失总体下降，但验证损失后期波动，说明后期可能开始过拟合。因此我们不取最后一个 epoch，而是以验证 Macro-F1 最好的 checkpoint 为模型；早停用于限制这种后期偏离。

**English answer:**

Training loss generally decreases, while validation loss fluctuates later in training, which suggests possible overfitting. Therefore, we do not use the final epoch. We retain the checkpoint with the best validation Macro-F1, and early stopping limits later deterioration.

## 27. Why not claim that SVM is better than GAT, or that GAT is best overall?

**中文回答：**

因为 SVM、随机森林、XGBoost 使用的是 193 维表格输入，GAT 使用的是 94×56 图节点输入，回答的机制问题不同。正确说法是：GAT 在匹配输入的神经模型中最好；表格模型是独立参考，不能混成单一排名。

**English answer:**

SVM, random forest, and XGBoost use 193-dimensional tabular inputs, whereas GAT uses 94 by 56 graph-node inputs. They address different modelling questions. The correct statement is that GAT is best among the matched-input neural models; the tabular models are separate references and should not be merged into one ranking.

## 28. Do you have a formal statistical-significance test?

**中文回答：**

当前展示的是三种子均值和标准差，用于观察稳定性；我们没有把它包装成正式显著性声明。若要更严格比较，需要预先规定检验策略，并在独立测试或重复交叉验证中评估。

**English answer:**

The current presentation reports three-seed means and standard deviations to describe stability; we do not present this as a formal significance claim. A stricter comparison would require a pre-specified testing strategy and evaluation on an independent test set or repeated cross-validation.

## 29. Why is the test set not reported now?

**中文回答：**

测试集必须保留到模型、超参数和解释策略冻结后的一次性评估。当前汇报只报告验证结论；如果提前反复查看测试结果再调模型，测试集就会变成另一个验证集。

**English answer:**

The test set must remain reserved for a one-time evaluation after the model, hyperparameters, and interpretation plan are frozen. This presentation reports validation conclusions only. Repeatedly viewing test results and then changing the model would turn the test set into another validation set.

## 30. What are the main limitations?

**中文回答：**

第一，当前是单一验证切分的结果，仍需盲测和外部队列验证；第二，MCI 仍然困难；第三，固定图和 top-4 是建模假设；第四，没有使用临床协变量；第五，attention 不能解释为疾病因果或临床诊断依据。

**English answer:**

First, this is a result from one validation split and still needs a blind test and external-cohort validation. Second, MCI remains difficult. Third, the fixed graph and top-four rule are modelling assumptions. Fourth, clinical covariates are not included. Finally, attention cannot be interpreted as disease causality or as a basis for clinical diagnosis.

## Closing statement

**中文回答：**

在按 RID 切分、训练集限定预处理和固定 ROI 图的条件下，GAT 在共享 94×56 输入的神经对照中取得最高验证 Macro-F1，说明样本自适应的邻居加权在这个分类任务中具有价值；但它仍是验证阶段的研究结果，不是临床诊断结论。

**English answer:**

With RID-level splitting, training-only preprocessing, and a fixed ROI graph, GAT achieves the highest validation Macro-F1 among neural controls using the shared 94 by 56 input. This suggests that subject-adaptive neighbour weighting is useful for this classification task. However, it remains a validation-stage research result, not a clinical diagnostic conclusion.
