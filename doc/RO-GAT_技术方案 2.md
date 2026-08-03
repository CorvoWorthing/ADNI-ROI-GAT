# RO-GAT：关系感知、有序进展图注意力网络技术方案

## 1. 目标与问题定义

本项目的目标是：基于每位受试者一次 T1 MRI 所得到的 FreeSurfer ROI 结构测量，将受试者分类为 CN、MCI 或 AD。

主模型为 **Relation-aware Ordinal GAT（RO-GAT）**，中文为“关系感知、有序进展图注意力网络”。模型针对两个问题设计：

1. 脑区边具有不同语义：左右同名脑区的解剖对称关系，与训练样本中得到的结构协变关系不应共享同一套消息传递参数。
2. CN、MCI、AD 具有疾病进展顺序，尤其 MCI 是中间状态；仅使用普通三分类损失无法显式表达这种顺序。

RO-GAT 的贡献是把解剖先验、训练集结构协变和阶段有序信息结合到严格无泄漏的 ROI 图分类中，而不是宣称提出了新的基础 GAT 算子。

## 2. 总体流程

```mermaid
flowchart TD
    A["训练集 ROI 测量表"] --> B["训练集拟合标准化与 CN 参考统计量"]
    B --> C["每名受试者：94 个 ROI 节点"]
    A --> D["训练集内体积相关性"]
    D --> E["协变边"]
    F["左右同名 ROI 映射"] --> G["双侧同名边"]
    C --> H["固定关系图"]
    E --> H
    G --> H
    H --> I["两层关系感知 GAT"]
    I --> J["mean / max / 节点加权读出"]
    J --> K["CN / MCI / AD 三分类头"]
    J --> L["两个有序辅助头"]
```

所有受试者使用相同的节点定义与固定拓扑，只有节点测量值随受试者变化。验证集只用于模型选择与早停；测试集只在方案冻结后用于最终评估。

## 3. 数据划分与无泄漏要求

1. 每位受试者只保留最早一次带标签扫描。
2. 以 RID 为单位划分 train / valid / test，保证同一受试者不出现在多个集合。
3. 以下所有统计量只能在训练集上拟合：
   - 体积和厚度的标准化参数；
   - CN 参考分布的均值与标准差；
   - ROI 间体积相关矩阵；
   - 协变边的 top-k 选择；
   - 类别权重。
4. 验证集用于选择超参数、早停 epoch 及有序损失权重；测试集不参与任何调参。

## 4. 图定义

对受试者 \(s\)，构建图：

\[
G_s=(V,E,X_s),\qquad |V|=94
\]

其中 \(V\) 为 94 个脑区节点，左、右半球各 47 个 ROI；\(E\) 是所有受试者共享的固定关系边；\(X_s\) 是受试者 \(s\) 的节点特征矩阵。

### 4.1 节点

每个节点对应一个具有明确半球归属的 FreeSurfer ROI，例如左海马和右海马是两个不同节点。节点顺序固定为 `(roi_name, hemisphere)`，从而确保每张图中的同一索引始终代表同一脑区。

### 4.2 节点特征

对于受试者 \(s\) 的脑区 \(r\)，动态测量为：

\[
x_{s,r}=[v_{s,r},t_{s,r}]
\]

其中 \(v_{s,r}\) 为标准化 ROI 体积，\(t_{s,r}\) 为标准化皮层厚度。没有厚度测量的 ROI 将厚度填为 0，并使用可用性标记使模型能够区分“真实为零”与“没有该指标”。

当前基础输入为 52 维：

| 特征组 | 维度 | 说明 |
| --- | ---: | --- |
| 体积、厚度 | 2 | 每位受试者变化的结构测量 |
| 厚度可用标记 | 1 | 标记该 ROI 是否存在皮层厚度 |
| 半球 one-hot | 2 | 左半球或右半球 |
| ROI 身份 one-hot | 47 | 标记 ROI 类型 |
| 合计 | 52 | 基础节点输入 |

#### 可选：CN 偏离特征

为突出疾病相关的结构偏离，可增加两维相对 CN 参考分布的偏离特征：

\[
d_{s,r}=
\frac{x_{s,r}-\mu^{\mathrm{train,CN}}_r}
{\sigma^{\mathrm{train,CN}}_r+\epsilon}
\]

最终节点输入为：

\[
h^{(0)}_{s,r}=
[x_{s,r}\Vert d_{s,r}\Vert\mathrm{availability}_r
\Vert\mathrm{hemisphere}_r\Vert\mathrm{ROI\text{-}id}_r]
\]

启用该特征时输入维度由 52 变为 54。它是消融项，不是最小可行版本的必要条件。

### 4.3 边

每张图使用三种关系：

| 关系 | 记号 | 构造 | 含义 |
| --- | --- | --- | --- |
| 自身保留 | `self` | 每个节点一条自环 | 保留原始 ROI 信息 |
| 双侧同名 | `bilateral` | 左右半球中同名 ROI 双向相连 | 解剖对称性 |
| 结构协变 | `covariance` | 每个半球内，训练集体积相关性最高的 top-k 邻居 | 脑区共同变化模式 |

协变边仅由训练集构造。令训练集所有样本的 ROI 体积相关矩阵为 \(C\)，对节点 \(i\) 在同一半球内选择：

\[
\mathcal N_{\mathrm{covariance}}(i)=
\operatorname{TopK}_{j\ne i} C_{ij}
\]

默认 \(k=4\)。先将候选脑区对合并成无向对，再展开为双向消息传递边。当前设置中，非自环部分有 656 条有向边；加上 94 条自环后，共使用 750 条有向边。

不为每个测试样本单独构造 kNN 图。这样能保持所有受试者图定义一致，使训练、对比和解释稳定且可复现。

## 5. 关系感知 attention 层

设第 \(l\) 层输入节点表示为 \(h_i^{(l)}\)，关系集合为：

\[
q\in\{\mathrm{self},\mathrm{bilateral},\mathrm{covariance}\}
\]

每种关系、每一层、每个注意力头都有独立的投影参数和注意力参数。

### 5.1 关系内多头 attention

对关系 \(q\) 的第 \(h\) 个头：

\[
u_{i,q,h}^{(l)}=W_{q,h}^{(l)}h_i^{(l)}
\]

对于传入边 \(j\rightarrow i\)，计算注意力得分：

\[
e_{ij,q,h}^{(l)}=
\operatorname{LeakyReLU}
\left(
(a_{q,h}^{src})^\top u_{j,q,h}^{(l)}+
(a_{q,h}^{dst})^\top u_{i,q,h}^{(l)}
\right)
\]

只在关系 \(q\) 的传入邻居中做 softmax：

\[
\alpha_{ij,q,h}^{(l)}=
\operatorname{softmax}_{j\in\mathcal N_q(i)}
\left(e_{ij,q,h}^{(l)}\right)
\]

得到关系消息：

\[
m_{i,q}^{(l)}=
\Vert_{h=1}^{H}
\left(
\sum_{j\in\mathcal N_q(i)}
\alpha_{ij,q,h}^{(l)}u_{j,q,h}^{(l)}
\right)
\]

`self` 关系只含一个自身邻居，因此其 attention 系数为 1；它是否被使用主要取决于独立投影和关系门控。

### 5.2 节点级关系门控

不同脑区不应被迫用相同方式融合三类关系。为每个节点学习关系权重：

\[
g_i^{(l)}=
\operatorname{softmax}(\operatorname{MLP}_g(h_i^{(l)}))
\in\mathbb R^3
\]

\[
g_{i,q}^{(l)}\ge 0,
\qquad
\sum_qg_{i,q}^{(l)}=1
\]

层更新为：

\[
h_i^{(l+1)}=
\operatorname{ELU}
\left[
\operatorname{LayerNorm}
\left(
P^{(l)}h_i^{(l)}+
\sum_qg_{i,q}^{(l)}m_{i,q}^{(l)}
\right)
\right]
\]

其中 \(P^{(l)}\) 是残差投影。第一层需要将 52 或 54 维输入投影到隐藏维度；第二层输入输出维度一致时可使用恒等映射。

### 5.3 推荐网络配置

| 项目 | 建议值 |
| --- | --- |
| 关系注意力层数 | 2 |
| 注意力头数 | 4 |
| 每头维度 | 16 |
| 隐藏维度 | 64 |
| 节点 dropout | 0.4 |
| attention dropout | 0.2 |
| 激活函数 | ELU |
| 注意力激活 | LeakyReLU，负斜率 0.2 |

两层足以整合直接邻居与两跳信息。小样本任务不宜盲目增加深度，以免出现过平滑。若模型参数量显著超过普通 GAT，可将每头维度调整为 12 或 14，以做更公平的比较。

## 6. 图级读出与三分类头

设第二层输出的节点表示为 \(h_i\)。使用三种互补读出：

\[
z_{\mathrm{mean}}=\frac{1}{94}\sum_i h_i
\]

\[
z_{\mathrm{max}}=\max_i h_i
\]

\[
\beta_i=
\operatorname{softmax}_i\left(w^\top\tanh(W_ph_i)\right),
\qquad
z_{\mathrm{att}}=\sum_i\beta_i h_i
\]

最终图表示：

\[
z=z_{\mathrm{mean}}\Vert z_{\mathrm{max}}\Vert z_{\mathrm{att}}
\]

当隐藏维度为 64 时，\(z\) 是 192 维。分类头采用：

```text
192 -> Linear(64) -> ELU -> Dropout(0.4) -> Linear(3)
```

输出三个 logit，对应 CN、MCI 和 AD。

## 7. 有序辅助任务与损失函数

主任务保持三分类，同时从图表示 \(z\) 输出两个阈值任务：

\[
o_1=\mathbb{1}[y\geq\mathrm{MCI}]
\]

\[
o_2=\mathbb{1}[y\geq\mathrm{AD}]
\]

标签编码如下：

| 类别 | \(o_1\) | \(o_2\) |
| --- | ---: | ---: |
| CN | 0 | 0 |
| MCI | 1 | 0 |
| AD | 1 | 1 |

总损失为：

\[
\mathcal L=
\mathcal L_{\mathrm{weighted\text{-}CE}}(\hat y,y)+
\lambda
\left[
\operatorname{BCE}(\hat o_1,o_1)+
\operatorname{BCE}(\hat o_2,o_2)
\right]
\]

类别权重仅从训练集类别计数 \(n_c\) 得到：

\[
w_c=\frac{N_{\mathrm{train}}}{3n_c}
\]

在验证集上从 \(\lambda\in\{0,0.1,0.2,0.3\}\) 选择最优值。最终预测和评价仍以主三分类头为准；有序头只提供辅助信号。

## 8. 训练设置

| 项目 | 推荐设置 |
| --- | --- |
| 优化器 | AdamW |
| 学习率 | \(10^{-3}\) |
| 权重衰减 | \(10^{-4}\) |
| batch size | 64 |
| 最大 epoch | 200 |
| 早停耐心值 | 25 |
| 早停指标 | 验证集 Macro-F1 |
| 梯度裁剪 | 最大范数 5.0 |

保存最佳验证集 Macro-F1 对应的模型权重、最佳 epoch、随机种子、全部开关与超参数。

## 9. 实现方案

### 9.1 `src/roi_gnn/data.py`

1. 保留现有节点表与 RID 级数据划分。
2. 将混合边拆分为 `self`、`bilateral`、`covariance` 三套 `edge_index`。
3. 为每条边输出 `edge_type`，并保存训练集相关性值以供审计。
4. 新增训练集 CN 统计量的拟合、保存和加载。
5. 新增 `use_cn_deviation` 开关。

### 9.2 `src/roi_gnn/rogat.py`

实现以下模块：

1. `RelationGATLayer`：关系专属投影、关系内 attention、多头聚合、关系门控、残差投影与归一化。
2. `ROGATClassifier`：两层关系注意力、三种图级读出、三分类头和两个有序头。
3. 分析输出：按关系的边 attention、每个节点的关系门控、节点读出权重。

不修改现有 `gat.py`，以确保普通 GAT 基线可复现。

### 9.3 `src/roi_gnn/training.py`

1. 支持 `model="rogat"`。
2. 支持 `ordinal_lambda`、`use_relation_gate`、`use_cn_deviation` 配置。
3. 为 RO-GAT 传入按关系划分的边索引。
4. 保存每个消融版本的配置、最佳 epoch、随机种子和结果。

### 9.4 `src/roi_gnn/metrics.py`

新增：

1. 五个随机种子的均值和标准差汇总；
2. 按边类型分开的 attention 导出；
3. 节点遮挡实验；
4. 节点读出权重与关系门控的分组统计。

## 10. 实验设计

### 10.1 对比模型

| 编号 | 模型 | 作用 |
| --- | --- | --- |
| B1 | Logistic Regression / Random Forest | 传统表格基线 |
| B2 | MLP | 不使用图结构的深度基线 |
| B3 | Mean GraphSAGE | 均匀邻居聚合基线 |
| B4 | 普通 GAT | 单关系 attention 基线 |
| Ours | RO-GAT | 分关系、门控与有序辅助目标 |

时间有限时，至少保留 B2、B3、B4 和 RO-GAT。

### 10.2 消融实验

| 版本 | 相对普通 GAT 的改动 | 要回答的问题 |
| --- | --- | --- |
| A | 普通 GAT | 单关系基准性能 |
| B | A + 分关系参数 | 区分边类型是否有效 |
| C | B + 关系门控 | 不同 ROI 是否需要不同关系组合 |
| D | C + CN 偏离特征 | 相对健康参考是否有价值 |
| E | D + 有序辅助任务 | 是否改善 MCI 识别 |

每次只增加一个组件。若某个新增组件在验证集上没有稳定收益，应保留效果更可靠的较简版本作为最终模型。

### 10.3 评价指标

主指标为 **Macro-F1**。同时报告：

1. balanced accuracy；
2. CN、MCI、AD 各自的 precision、recall 和 F1；
3. MCI recall 与 MCI F1；
4. 三分类混淆矩阵；
5. one-vs-rest macro ROC-AUC；
6. 五个随机种子的均值与标准差。

推荐成功标准：RO-GAT 的五随机种子平均 Macro-F1 高于普通 GAT，且 MCI F1 或 MCI recall 有稳定改善。若总分略升但 MCI 明显下降，应如实报告该权衡。

## 11. 可解释性与结论边界

输出三类解释证据：

1. **节点读出权重**：按类别和样本统计 \(\beta_i\)，识别图级判断中高权重 ROI。
2. **关系内边 attention**：分别导出 bilateral 与 covariance 边，不能将不同关系的权重混成一个排名。
3. **遮挡实验**：将某 ROI 的动态特征替换为训练集均值，或移除其关联边，记录分类概率和 Macro-F1 的变化。

最后检查高频 ROI 是否涉及海马、内嗅皮层、颞叶相关区域和脑室等已有研究常关注的结构。attention、关系门控和读出权重只说明模型的预测依赖模式，不能单独作为疾病因果证据。

## 12. 最小可行版本与边界

最小可行版本包含：

1. 三类边的独立参数；
2. 节点级关系门控；
3. 三分类头。

CN 偏离特征和有序辅助任务属于第二优先级。PET、多模态融合、原始 MRI 端到端特征提取、纵向轨迹建模不纳入当前主实验。

这样可先回答最核心的问题：**不同来源的脑区关系是否应使用不同的消息传递规则，以及这种建模是否能稳定提升三分类，特别是 MCI 的识别。**
