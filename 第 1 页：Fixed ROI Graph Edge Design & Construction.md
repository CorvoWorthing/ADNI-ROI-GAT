阿尔茨海默病的结构性 MRI 差异往往不是单一脑区的孤立变化，而可能分布在多个脑区；尤其 MCI 介于 CN 和 AD 之间，其 ROI 特征更容易重叠，因此分类最困难。若只把各脑区特征独立处理，可能忽略脑区间的关联信息。我们将每位受试者表示为固定的 ROI 图，在保留区域测量的同时建模脑区关系，并检验 GAT 的自适应邻居加权能否在相同输入与相同数据划分下改善阶段分类。



Alzheimer’s disease stage classification is challenging because structural MRI differences may be subtle and distributed across multiple brain regions, especially for MCI. Treating ROI measurements as isolated features can miss informative relationships between regions. We therefore model each subject as a fixed ROI graph and test whether GAT’s adaptive neighbour weighting improves classification under the same input and evaluation setting.

### 第 1 页：Fixed ROI Graph: Edge Design & Construction

中文：

这一页说明我们如何把每位受试者的 ROI 特征组织成同一个固定图。图中共有 94 个节点，对应左右半球各 47 个脑区。我们使用三类边：第一类是每个 ROI 的自连接，保留自身信息；第二类是左右同名脑区之间的双侧连接；第三类是在同一半球内，根据训练集 ROI 体积的正相关性选择的连接。

右侧流程展示了构图过程：只使用训练集 ROI 体积计算同侧相关性；每个 ROI 选择正相关最高的四个邻居；之后去重并补充反向边，得到固定的 `edge_index`。因此，验证集和测试集不会参与图构建。

需要强调的是，相关性只决定哪些边允许存在，并不直接作为模型权重。真正的边重要性会在后续由 GAT 根据每位受试者的特征自适应学习。

English:

This slide explains how we organize each subject’s ROI features into one shared fixed graph. The graph has 94 nodes, representing 47 ROIs in each hemisphere. We use three edge types: self-loops to retain each ROI’s own information, bilateral links between matching left and right ROIs, and within-hemisphere links selected from positive correlations in the training data.

The flow on the right shows the construction process. We compute within-hemisphere correlations using training-set ROI volumes only, select the top four positive neighbours for each ROI, then deduplicate pairs and add reverse edges to obtain a fixed `edge_index`. Validation and test data are not used to construct the graph.

Importantly, correlation only determines which edges are allowed. It is not used as a fixed edge weight. The GAT later learns the importance of each allowed edge separately for each subject.

### 第 2 页：One GAT Attention Head: Adaptive Neighbour Weighting

中文：

固定图定义了信息可以从哪些邻居传入，但并不认为所有邻居同样重要。这正是 GAT 注意力机制的作用。

对于目标节点 i，所有邻居 j，以及节点自身，首先被投影到 16 维表示。接着，模型为每条从 j 到 i 的边计算一个分数，并通过 LeakyReLU 进行非线性变换。之后，模型在所有指向节点 i 的边上进行 Softmax 归一化，得到注意力权重 alpha。

图中浅蓝色线表示允许存在的边，而紫色线的粗细表示学习到的注意力大小。最后，模型根据这些权重对邻居信息加权聚合，形成节点 i 的新表示。

因此，我们的图拓扑保持固定且可解释，但信息传递强度可以随受试者的 ROI 特征而变化。

English:

The fixed graph tells us which neighbours may send information to a node, but it does not assume that all neighbours are equally important. This is where GAT attention is useful.

For a target node i, each neighbour j, as well as the node itself, is first projected into a 16-dimensional representation. The model then computes a score for every edge from j to i and applies LeakyReLU. Next, Softmax normalizes these scores over all incoming edges to node i, producing attention weights alpha.

In the diagram, pale-blue lines are permitted edges, while the width of the purple lines represents learned attention. The model then aggregates neighbour messages using these weights to form an updated representation for node i.

So, the graph topology remains fixed and interpretable, while the strength of information flow can adapt to each subject’s ROI features.

### 第 3 页：Complete GAT: 94 × 56 ROI Graph to 3 Classes

中文：

最后，这一页展示完整的主模型。每位受试者输入为 94 个 ROI 节点，每个节点有 56 维特征，因此输入尺寸是 94 乘以 56。

模型首先经过两层稀疏 GAT。每一层使用 4 个注意力头，每个头输出 16 维特征，拼接后得到 64 维节点表示。两层之间使用 LayerNorm、ELU 和 Dropout，以稳定训练并减少过拟合。

经过第二层后，我们需要把节点级表示转为图级表示。为此，我们同时使用 mean pooling 和 max pooling，并拼接为 128 维向量。最后，分类器将其从 128 维映射到 64 维，再输出三类结果：CN、MCI 和 AD。

整个模型的核心思想是：利用固定 ROI 图保留清晰的脑区关系，同时利用多头注意力学习哪些关系对具体受试者最重要。

English:

Finally, this slide shows the complete primary model. Each subject is represented by 94 ROI nodes, with 56 features per node, so the input has shape 94 by 56.

The input passes through two sparse GAT layers. Each layer uses four attention heads, and each head outputs 16 dimensions. Concatenating the heads gives a 64-dimensional node representation. LayerNorm, ELU, and Dropout are used between layers to stabilize training and reduce overfitting.

After the second GAT layer, we convert node-level representations into a graph-level representation. We use both mean pooling and max pooling, then concatenate them into a 128-dimensional vector. The classifier maps this vector from 128 to 64 dimensions and finally predicts one of three classes: CN, MCI, or AD.

The key idea is to combine an interpretable fixed ROI graph with multi-head attention that learns which brain-region relationships matter most for each subject.



MRI 是“磁共振成像”。你可以把它理解成一种不用开刀、也不使用 X 光辐射的检查方式：人躺进扫描仪后，机器利用强磁场和无线电信号，生成身体内部的清晰图像。

在这个项目里，用的是结构 MRI，重点看大脑的形状和结构，例如某些脑区的体积、厚度有没有变化。阿尔茨海默病相关变化常会影响海马、内嗅皮层等区域。

ROI 是 “Region of Interest”，意思是“感兴趣区域”。在这里，它指一个具体的脑区。



MRI stands for "Magnetic Resonance Imaging". You can think of it as a non-invasive and X-ray-free examination method: when a person lies inside the scanner, the machine uses a strong magnetic field and radio signals to create clear images of the inside of the body. 
In this project, structural MRI was used. The focus was on observing the shape and structure of the brain, such as whether there were any changes in the volume and thickness of certain brain regions. Changes related to Alzheimer's disease often affect areas like the hippocampus and the entorhinal cortex. 
ROI stands for "Region of Interest", which means "region of interest". Here, it refers to a specific brain area.





通俗比喻：

- MRI 像一张高分辨率的大脑照片。
- ROI 像把照片划分成许多有名字的小区域，例如左海马、右海马、杏仁核。
- FreeSurfer 是把 MRI 自动分区、测量每个 ROI 的工具。
- 你们的模型不是直接看整张 MRI，而是读取每个 ROI 的测量数据，再分析不同脑区之间的关系。

你讲的时候可以这样说：

> MRI 是一种无创的大脑成像技术，可以提供脑部结构图像。ROI 指我们在 MRI 中关注的具体脑区，例如海马和杏仁核。我们先用 FreeSurfer 把整张 MRI 划分成多个 ROI，并提取每个脑区的结构特征；模型最后学习的是这些脑区的特征和它们之间的关系。



可以把它们理解为认知状态的一条连续谱：**CN → MCI → AD**，但这不是每个人都必然经历的固定路径。

| 缩写    | 全称                      | 简单解释                                                     |
| ------- | ------------------------- | ------------------------------------------------------------ |
| **CN**  | Cognitively Normal        | 认知正常组：记忆、思考能力与日常生活功能没有明显临床损害。   |
| **MCI** | Mild Cognitive Impairment | 轻度认知障碍：记忆或思考能力比同龄人更明显地下降，但通常仍能独立完成日常活动。它可能是 AD 的早期风险状态，但并非所有 MCI 都会发展为 AD。 [NIA: MCI](https://www.nia.nih.gov/health/memory-loss-and-forgetfulness/what-mild-cognitive-impairment) |
| **AD**  | Alzheimer’s Disease       | 阿尔茨海默病：一种逐渐损害记忆和思维能力的脑部疾病，认知下降已明显影响日常生活。 |





这三页其实是在依次回答三个问题：

1. 脑区之间“谁可以和谁交流”？
2. 如果多个脑区都能给某个脑区传信息，模型“更重视谁”？
3. 从一个人的 94 个脑区数据开始，模型如何最终输出 CN、MCI、AD 三分类结果？

可以把整个方法想成一张“脑区通信地图”：先规定道路，再让模型判断每条道路在不同受试者身上的重要程度，最后综合整张地图做分类。

------

## 第 1 页：ROI 图边设计与图构建流程

### 这一页在讲什么？

这一页解释：我们如何把原本的一张表格数据，变成一张“脑区图”。

每位受试者有 94 个 ROI（感兴趣脑区）。在图神经网络中：

- 一个 ROI 就是一个“节点”
- 两个 ROI 之间的关系就是一条“边”
- 每个节点携带该脑区的 56 个数值特征
- 图规定了哪些脑区之间允许交换信息

最重要的是：这张图的连接规则对所有受试者都相同；不同的是每个人自己的脑区特征，以及模型在不同连接上赋予的注意力权重。

### 左侧：ROI 图边设计图怎么读？

图中的左右两侧代表左、右半球。圆点代表脑区节点，线代表脑区之间允许进行信息传递的路径。

图中有三类边。

#### 1. 自连接 Self-loop

每个节点连回自己，通常画成节点旁边的小环。

含义很简单：脑区在吸收邻居信息时，不能忘记自己的原始信息。

例如，海马区在更新特征时，不仅可以参考其他脑区，也必须保留自己的体积、皮层厚度等信息。否则，模型可能把一个脑区自身最重要的病理线索冲淡。

#### 2. 左右同名脑区连接 Bilateral connection

左右半球中相同名称的脑区被连接起来，例如左海马和右海马。

它表达的是一种对称性先验：大脑许多结构在左右半球成对出现，阿尔兹海默症相关的结构变化也可能呈现双侧关系。因此，让左右同名脑区可以交换信息是合理的。

但要注意：这条边并不是在宣称左右脑区存在某一种确定的疾病因果关系；它只是让模型有机会利用这种已知的解剖对应关系。

#### 3. 同侧正相关 top-4 连接

这类边只在同一个半球内部建立。

做法是：在训练集里观察不同脑区的体积变化趋势。如果两个脑区往往一起变大或一起变小，它们的相关性是正的。对每一个脑区，只保留正相关程度最高的 4 个同侧邻居。

例如，如果某个左侧脑区与另外 4 个左侧脑区在训练人群中表现出最强的正相关，那么图中就允许它和这 4 个脑区交换信息。

这里的 “top-4” 很重要：并不是让每个脑区与所有其他脑区相连。否则图会过于密集，模型容易学习到杂乱、偶然的关系。只保留最相关的少数邻居，相当于为模型提供一个更克制、更可审计的局部网络。

### 图中的颜色和线条表示什么？

- 灰色小环：自连接
- 深色跨半球线：左右同名脑区连接
- 浅色同侧线：训练集中得到的正相关 top-4 连接

这是一张结构示意图，重点是解释“边的类型”，而不是展示每一条真实选中的连接。

### 右侧：图构建流程图怎么读？

右侧流程图把边的建立过程拆成五步：

1. **只取训练集的 ROI 体积数据**
   图结构只能从训练集计算，不能利用验证集或测试集的信息。否则测试数据会提前泄露给模型，结果会显得不真实地好。
2. **在同一半球内计算 ROI–ROI 相关性**
   比较每对脑区在训练人群中的体积变化是否同步。
3. **只保留正相关的候选连接**
   负相关关系不进入这一部分的候选边。
4. **每个 ROI 选出正相关最高的 4 个邻居**
   这就是 positive top-4。
5. **去重并双向化，得到固定的 `edge_index`**
   如果 A 连到 B、B 也连到 A，只保留一次重复关系；随后将连接变成双向，使两个脑区都能接收对方信息。最终形成模型训练时固定使用的图结构。

### 这一页真正要传达的核心

图结构规定的是“允许谁向谁传递信息”，不是直接给出某条边的重要程度。

相关性只用于筛选允许存在的边；后续每位受试者中，真正哪条边更重要，是由注意力机制动态学习的。

------

## 第 2 页：单注意力头计算图

### 这一页在讲什么？

这一页解释 GAT 最核心的机制：一个目标脑区 \(i\) 同时接收多个邻居的信息时，模型如何决定更重视哪一个邻居。

可以把它理解成一次小型讨论会：

- 脑区 \(i\) 是正在做判断的目标脑区
- \(j_1, j_2, j_3\) 是它允许参考的邻居
- 每个邻居都提供信息
- 但模型不会平均听取所有人的意见，而是根据当前受试者的特征分配不同权重

### 图从左到右怎么读？

#### 1. 邻居节点汇入目标节点

图左侧的 \(j_1\)、\(j_2\)、\(j_3\) 和 \(i\) 自身，都向目标节点 \(i\) 提供信息。

这里包含自连接，所以 \(i\) 自己也是信息来源之一。模型不会只听邻居，也会保留目标脑区自身的数据。

#### 2. 特征投影 Projection

每个脑区原始有 56 个特征。模型首先用一组可学习参数，把这些特征转换到新的表示空间：

\[ z_i = W h_i \]

不必把这个公式理解得很复杂。它的作用相当于把原始的多项脑区指标重新编码，使模型更容易发现对分类有用的模式。

- \(h_i\)：原始脑区特征
- \(W\)：训练过程中学习到的转换规则
- \(z_i\)：转换后的脑区表示

#### 3. 为每一条边打分 Edge scoring

接下来，模型会同时看目标节点 \(i\) 和邻居节点 \(j\) 的转换后特征，为边 \(j \rightarrow i\) 计算一个分数：

\[ e_{ij} \]

这个分数可以理解为：“对于当前受试者而言，邻居 \(j\) 的信息对更新目标脑区 \(i\) 有多值得参考？”

注意，这个分数不是训练集相关系数，也不是医学上已被证实的连接强度。它是模型根据当前输入样本计算出的内部相关性分数。

#### 4. 入边 Softmax：转成可比较的注意力权重

一个节点可能有多个邻居，因此原始分数不能直接使用。模型会对所有“流入 \(i\)”的边做 Softmax 归一化，得到注意力权重：

\[ \alpha_{ij} = \frac{\exp(e_{ij})} {\sum_{k \in \mathcal{N}(i)} \exp(e_{ik})} \]

这样，所有流入 \(i\) 的权重相加等于 1。

例如，假设三个邻居和自身的权重是：

- \(j_1 \rightarrow i\)：0.50
- \(j_2 \rightarrow i\)：0.25
- \(j_3 \rightarrow i\)：0.15
- \(i \rightarrow i\)：0.10

那么模型在更新 \(i\) 时，会最重视 \(j_1\) 提供的信息，但也会保留其他来源的贡献。

图中紫色线越粗，代表这条边的注意力权重越高。

#### 5. 加权聚合 Weighted aggregation

最后，模型把所有邻居信息按照注意力权重加权求和，生成目标节点 \(i\) 的新特征：

\[ h_i' = \sum_{j \in \mathcal{N}(i)} \alpha_{ij} z_j \]

用人话说就是：

> 目标脑区 \(i\) 更新后的表示，不是简单平均周围脑区的信息，而是“更重视当前个体中模型认为更有用的邻居”。

### 什么是“单注意力头”？

这一页只画了一个注意力头，也就是一套“打分—归一化—加权汇总”的规则。

完整模型中有 4 个注意力头。可以理解为让 4 组不同的观察者同时看同一个脑区网络：

- 有的头可能更关注左右对称关系
- 有的头可能更关注局部同侧协同变化
- 有的头可能更敏感于某类结构异常模式

最后模型将这些不同角度的信息合并。

### 这一页真正要传达的核心

注意力机制不是让图结构改变，而是在固定的允许连接中，为每位受试者动态决定“哪些信息传递更值得重视”。

因此，注意力权重可以帮助我们提出候选影像学假设，例如：“在某类受试者中，哪些脑区之间的信息传递反复被模型赋予较高优先级？”
但它不自动等于因果发现，也不能直接解释为临床结论。

------

## 第 3 页：完整 GAT 模型结构图

### 这一页在讲什么？

前两页分别讲了“图怎么建”和“一个脑区如何接收邻居信息”。这一页把整个模型从输入到最终分类的过程连起来。

从左到右可以概括为：

\[ 94 \times 56 \rightarrow \text{GAT Layer 1} \rightarrow \text{GAT Layer 2} \rightarrow \text{Mean + Max Pooling} \rightarrow 128 \rightarrow 64 \rightarrow 3 \]

### 1. 输入：94 × 56

每位受试者被表示成一张图：

- **94 个节点**：94 个 ROI 脑区
- **56 个特征**：每个脑区对应的结构 MRI 数值特征

因此，\(94 \times 56\) 的意思不是有 94 位受试者，而是“一个受试者有 94 个脑区，每个脑区有 56 个特征”。

这时，模型还没有得到一个人的最终诊断信息；它只看到了很多分散的脑区数据。

### 2. 第一层 GAT：4 × 16

第一层图注意力网络让每个 ROI 从自己的邻居中收集信息。

- 有 **4 个注意力头**
- 每个头输出 **16 维特征**
- 4 个头合并后，每个 ROI 得到 \(4 \times 16 = 64\) 维的新特征

这一步的作用是：让每个脑区从一跳邻居中学习局部上下文。

例如，某个海马区节点不仅保留自身信息，也吸收了左右对应脑区、同侧高相关脑区等传来的加权信息。

### 3. 第二层 GAT：4 × 16

第二层重复类似的过程，但输入已经不是原始 MRI 特征，而是第一层学习后的脑区表示。

经过第二层，每个脑区可以间接利用更远一层的网络信息。直观地说：

- 第一层：看直接邻居
- 第二层：通过邻居，间接整合更广的局部脑网络信息

仍然使用 4 个注意力头，每个头 16 维，因此输出仍为每个 ROI 64 维特征。

模型只使用两层，是为了在获得一定网络上下文的同时，避免层数过深后不同脑区特征越来越相似、失去区分度。

### 4. Mean Pooling + Max Pooling：从 94 个脑区变成一个人

经过两层 GAT 后，仍然有 94 个脑区，每个脑区各有 64 维表示。但分类任务要输出的是“这个人属于哪一类”，所以必须把所有脑区的信息汇总为一个受试者级别的向量。

这里使用两种互补的汇总方式。

#### Mean Pooling：平均池化

对 94 个脑区的每一维特征取平均。

它回答的是：

> 整体而言，这位受试者的大脑网络呈现什么样的平均模式？

它比较适合捕捉广泛、分布式的脑结构变化。

#### Max Pooling：最大池化

对 94 个脑区的每一维特征取最大值。

它回答的是：

> 有没有某一个脑区出现了特别强的异常模式？

它比较适合保留局部最显著的信号，例如某个脑区的结构特征特别突出。

两者各得到 64 维，拼接后形成：

\[ 64 + 64 = 128 \]

这就是一个受试者的全脑图表示。

### 5. 分类器：128 → 64 → 3

最后，128 维全脑表示进入一个小型全连接分类器：

\[ 128 \rightarrow 64 \rightarrow 3 \]

输出的 3 个数对应三个类别：

- CN：认知正常
- MCI：轻度认知障碍
- AD：阿尔兹海默症

经过 Softmax 后，模型会得到三个类别的预测概率。例如：

- CN：0.08
- MCI：0.24
- AD：0.68

模型会选择概率最高的 AD 作为预测结果。

### 图中其他训练模块如何理解？

如果图中标有 LayerNorm、ELU、Dropout，它们可以简单理解为训练稳定装置：

- **LayerNorm**：让不同层的数值尺度更稳定，训练不容易波动。
- **ELU**：给模型加入非线性能力，使它能表达更复杂的脑区模式。
- **Dropout**：训练时随机暂时忽略部分信息，降低模型死记训练数据、在新数据上表现变差的风险。

这些模块不是方法叙述的主角，但它们让 GAT 更稳定、更不容易过拟合。

------

## 三页之间的逻辑关系

| 页面    | 解决的问题                   | 一句话理解                                       |
| ------- | ---------------------------- | ------------------------------------------------ |
| 第 1 页 | 哪些脑区允许交换信息？       | 先画好一张有医学与数据依据的脑区通信地图。       |
| 第 2 页 | 多个邻居中更重视谁？         | 对每位受试者，动态计算每条允许连接的重要程度。   |
| 第 3 页 | 如何从脑区网络得到诊断类别？ | 两层 GAT 整合全脑信息，再输出 CN、MCI、AD 分类。 |

最后可以用一句最通俗的话概括整个方法：

> 我们不是把 94 个脑区当成彼此独立的数字来分类，而是先让它们按照明确的图结构进行信息交流，再让注意力机制找出对当前受试者更值得关注的信息路径，最后基于整个脑网络给出分类结果。