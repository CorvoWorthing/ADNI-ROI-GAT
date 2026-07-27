# 单一 Jupyter Lab RO-GAT 课程项目实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**目标：** 使用一份可从头运行、可展示完整过程的 Jupyter Notebook，完成 ADNI ROI 脑区图上的 CN / MCI / AD 三分类，并比较 GraphSAGE、普通 GAT 与关系感知图注意力网络 RO-GAT。

**架构：** Notebook 包含数据展示、数据清理、清理后数据读取、固定脑区图构建、基线模型、RO-GAT、训练循环、最佳参数保存、重新加载、测试评估与解释性分析。最终提交只包含这一个 `.ipynb` 文件；所有模型类与辅助函数必须定义在该 Notebook 内，不能依赖未提交的 `src/` 模块。

**技术栈：** Python、Jupyter Lab、PyTorch、NumPy、Pandas、scikit-learn、Matplotlib。

---

## 1. 项目目标与最终约束

### 1.1 任务目标

给定每位受试者最早一次带诊断标签的 T1 MRI 所导出的 FreeSurfer ROI 结构测量，将其分类为：

- `CN`：认知正常；
- `MCI`：轻度认知障碍；
- `AD`：阿尔茨海默病。

每位受试者是一张脑区图，每个 ROI 是一个节点。主模型 RO-GAT 的核心问题是：脑区之间的左右对称关系与统计协变关系是否应由不同的消息传递规则建模，以及节点是否应自主决定更依赖哪一种关系。

### 1.2 最终提交约束

最终只提交一份 Notebook：

```text
ADNI_ROGAT_Final_Submission.ipynb
```

该文件必须满足：

1. 从上到下执行时不依赖未提交的自定义 `.py` 文件；
2. 内含数据展示、数据清理代码、清理后数据读取、模型定义、训练、评估与解释；
3. 内含充分的 Markdown 说明和关键代码注释；
4. 在运行过程中保存验证集最优参数，并在独立单元格重新加载；
5. 测试集指标、混淆矩阵和解释结果必须由重新加载后的模型得到；
6. 提交前执行一次 `Restart Kernel and Run All Cells`，保留表格、图像和结论输出；
7. 不以测试集选择模型、超参数或最佳 epoch。

### 1.3 开发文件与提交文件的区别

开发阶段可以参考已有文件：

```text
notebooks/02_data_cleaning_and_split.ipynb
notebooks/gat.ipynb
notebooks/graphsage_mean.ipynb
src/roi_gnn/data.py
src/roi_gnn/gat.py
src/roi_gnn/graphsage_mean.py
src/roi_gnn/training.py
```

但最终 Notebook 必须把需要的函数和模型类复制为自身的代码单元格。运行时可生成：

```text
runtime_outputs/
runtime_checkpoints/
```

它们仅用于本次 Notebook 运行；最终交付不应要求评分者手动寻找额外模型源码或 checkpoint 文件。

## 2. 总体设计

### 2.1 技术主线

```text
原始数据概览
  -> 数据清理与 RID 级划分
  -> 读取清理后的标准化数据
  -> 每位受试者构造固定 94 节点 ROI 图
  -> GraphSAGE / 普通 GAT 基线
  -> RO-GAT-B：分关系 attention
  -> RO-GAT-C：分关系 attention + 节点关系门控
  -> 以验证集选择最终版本
  -> 保存最佳参数
  -> 重新实例化并加载参数
  -> 测试评估、收敛展示与解释性分析
```

### 2.2 为什么采用固定 ROI 图

每名受试者对应一张图：

\[
G_s=(V,E,X_s),\qquad |V|=94
\]

其中：

- \(V\) 是固定的 ROI 节点集合；
- \(E\) 是由训练集确定、所有受试者共享的固定拓扑；
- \(X_s\) 是受试者 \(s\) 的 ROI 特征。

固定拓扑使不同受试者图的语义一致，也保证验证集和测试集不参与建边。模型学习的是：在同一种脑区关系下，哪些邻居信息对当前分类更有用。

### 2.3 课程项目的最小可行范围

必须完成：

1. GraphSAGE 基线；
2. 普通 GAT 基线；
3. RO-GAT-B：三种关系使用独立参数；
4. RO-GAT-C：在 B 基础上加入节点级关系门控；
5. 完整收敛、分类、参数规模、混淆矩阵和解释结果。

可选扩展：

1. 基于训练集 CN 样本的偏离特征；
2. CN < MCI < AD 的有序辅助损失；
3. ROI 遮挡实验。

可选扩展不能阻塞主线交付。第一版不引入 PET、多模态数据、原始 MRI 图像特征或纵向轨迹。

## 3. Notebook 的完整章节结构

Notebook 应使用清晰编号。每一大节开头必须有 Markdown 单元格，解释目的、输入、输出和无泄漏约束。

| 节 | 标题 | 内容 | 主要输出 |
| --- | --- | --- | --- |
| 0 | 项目标题与摘要 | 任务、模型、贡献、成员分工 | 项目概览 |
| 1 | 环境与可复现设置 | 依赖、路径、随机种子、设备 | 运行配置 |
| 2 | 原始数据展示 | 数据来源、样本、标签、缺失值、特征概览 | 图表与摘要表 |
| 3 | 数据清理与划分 | 清理规则、最早扫描、RID 划分、标准化 | 清理后 CSV |
| 4 | 读取清理后数据 | 验证文件与切分、类别分布 | 数据检查表 |
| 5 | ROI 图构建 | 节点、特征、三类边、边数量 | 图结构表 |
| 6 | 共用训练和指标工具 | Dataset、训练、验证、指标、绘图 | 可复用函数 |
| 7 | 基线一：GraphSAGE | 模型、训练、保存参数 | 基线结果 |
| 8 | 基线二：普通 GAT | 模型、训练、保存参数 | 基线结果 |
| 9 | 主模型：RO-GAT | 分关系 attention、门控、读出 | 主模型定义 |
| 10 | 消融实验 | B 与 C 的公平对比 | 验证集对比 |
| 11 | 保存与加载最佳参数 | checkpoint、重新实例化、加载验证 | 可复现加载 |
| 12 | 最终测试指标 | 测试指标、参数量、结果表 | 总结果表 |
| 13 | 收敛与类别表现图 | 损失、Macro-F1、类别指标、混淆矩阵 | 关键图表 |
| 14 | 可解释性分析 | 节点权重、边 attention、关系门控 | 解释图表 |
| 15 | 结论与局限 | 研究问题回答、结果、限制 | 最终总结 |

## 4. 第 0–1 节：摘要、环境与可复现设置

### 4.1 标题 Markdown

标题应写明：

```markdown
# Relation-aware Ordinal Graph Attention Network for ADNI ROI Classification
## 使用结构 MRI ROI 图进行 CN / MCI / AD 三分类
```

随后用中文说明：

1. 每位受试者由 94 个 ROI 节点构成；
2. 主模型区分左右同名边、结构协变边和自环；
3. 通过与 GraphSAGE、普通 GAT 的比较检验关系感知建模；
4. 主指标为 Macro-F1，重点观察 MCI。

### 4.2 导入与路径

使用一个独立代码单元格导入所有库：

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Optional
import copy
import gc
import json
import random

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
    recall_score,
    roc_auc_score,
)
```

路径只使用相对项目根目录的写法：

```python
PROJECT_ROOT = Path.cwd().resolve()
if PROJECT_ROOT.name == "notebooks":
    PROJECT_ROOT = PROJECT_ROOT.parent

DATA_DIR = PROJECT_ROOT / "Data" / "cleaned_roi_gat"
RUNTIME_DIR = PROJECT_ROOT / "runtime_outputs"
CHECKPOINT_DIR = PROJECT_ROOT / "runtime_checkpoints"

RUNTIME_DIR.mkdir(exist_ok=True)
CHECKPOINT_DIR.mkdir(exist_ok=True)
```

禁止在 Notebook 中保留个人电脑绝对路径。

### 4.3 随机种子和设备

定义统一函数：

```python
def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def choose_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


DEVICE = choose_device()
SEEDS = [1, 42, 2026]
QUICK_TEST = True
print(f"Device: {DEVICE}")
```

Markdown 说明：`QUICK_TEST=True` 仅用于检查所有单元格、张量形状、checkpoint 和图表流程；正式结果必须设为 `False`。

## 5. 第 2 节：原始数据展示

### 5.1 目的

该节让评分者先理解数据，而不是直接看到模型。展示应简洁，避免打印巨大 DataFrame。

### 5.2 必须展示的内容

1. 原始数据行数、列数；
2. 前 5 行；
3. 原始诊断标签及数量；
4. 关键列缺失值数；
5. MRI ROI 特征数；
6. 诊断标签柱状图；
7. 数据清理前后样本数变化。

### 5.3 图表

至少使用：

```text
图 A：原始诊断标签分布柱状图
图 B：清理流程中每一步剩余样本数
图 C：训练 / 验证 / 测试集中 CN、MCI、AD 的数量
```

### 5.4 注释要点

必须在 Markdown 中说明：

- 原始数据不直接用于模型；
- 主模型只使用 FreeSurfer ROI 结构特征；
- 诊断标签最终限制为 CN、MCI、AD；
- 清理后的每名受试者只保留最早一次带标签扫描。

## 6. 第 3 节：数据清理与 RID 划分

### 6.1 目的

Notebook 必须保留完整清理逻辑，即使当前已存在清理后的 CSV。这样可展示数据来自何处、为什么不会泄漏，以及如何重新得到模型输入。

### 6.2 控制开关

```python
REBUILD_CLEAN_DATA = False
```

- `False`：默认读取已生成的清理结果，适合正式展示和快速复现；
- `True`：从原始数据重新执行清理流程，并更新 `Data/cleaned_roi_gat/` 下的结果。

当 `REBUILD_CLEAN_DATA=False` 时，仍应保留全部清理函数定义和清理流程的 Markdown 说明。

### 6.3 必须实现的清理规则

1. 读取原始诊断表和 FreeSurfer ROI 表；
2. 以受试者和访问标识合并相关信息；
3. 保留 CN、MCI、AD 三类标签；
4. 保留已有 harmonized 的 `_combat` ROI 特征；
5. 排除没有诊断标签或 ROI 特征缺失的扫描；
6. 每个 RID 保留最早一次带标签扫描；
7. 以 RID 为单位分层得到 train / valid / test；
8. 仅在训练集拟合 `StandardScaler`；
9. 将同一标准化参数应用于 train / valid / test；
10. 保存清理结果、切分表、特征 schema 和训练集标准化参数。

### 6.4 必须保存或读取的文件

```text
Data/cleaned_roi_gat/subject_first_scan.csv
Data/cleaned_roi_gat/subject_first_scan_scaled.csv
Data/cleaned_roi_gat/rid_splits_seed42.csv
Data/cleaned_roi_gat/feature_scaler_train.csv
Data/cleaned_roi_gat/roi_feature_schema.csv
Data/cleaned_roi_gat/cleaning_summary.csv
```

### 6.5 无泄漏断言

```python
assert train_rids.isdisjoint(valid_rids)
assert train_rids.isdisjoint(test_rids)
assert valid_rids.isdisjoint(test_rids)
assert scaler_was_fit_on_train_only
```

Markdown 必须明确写出：验证集和测试集不能参与标准化、边构建、类别权重计算、过采样或超参数选择。

## 7. 第 4 节：读取清理后数据

### 7.1 读取主输入

后续所有模型只读取：

```python
subject_first = pd.read_csv(DATA_DIR / "subject_first_scan_scaled.csv")
schema = pd.read_csv(DATA_DIR / "roi_feature_schema.csv")
split_table = pd.read_csv(DATA_DIR / "rid_splits_seed42.csv")
```

### 7.2 读取后检查

必须输出：

1. 样本总数；
2. 唯一 RID 数；
3. 每个 split 的样本数；
4. 每个 split × diagnosis 的交叉表；
5. 标签集合；
6. 是否存在缺失的 `split`；
7. 训练集、验证集、测试集 RID 是否两两不相交。

建议断言：

```python
assert subject_first["RID"].nunique() == len(subject_first)
assert set(subject_first["diagnosis_label"].unique()) == {"CN", "MCI", "AD"}
assert set(subject_first["split"].unique()) == {"train", "valid", "test"}
```

## 8. 第 5 节：ROI 图构建

### 8.1 节点定义

每个受试者图有 94 个节点：左、右半球各 47 个 ROI。每个节点都对应一个固定的 `(roi_name, hemisphere)` 组合。

节点特征包含：

| 特征组 | 维度 | 说明 |
| --- | ---: | --- |
| 体积 | 1 | 标准化 ROI 体积 |
| 厚度 | 1 | 标准化皮层厚度；无此指标时填 0 |
| 厚度可用标记 | 1 | 区分无厚度测量的 ROI |
| 半球 one-hot | 2 | 左、右半球 |
| ROI 身份 one-hot | 47 | ROI 类型 |
| 合计 | 52 | 每节点输入维度 |

最终张量：

\[
X\in\mathbb{R}^{N_{subjects}\times94\times52}
\]

### 8.2 边定义

定义三个关系：

| 关系 | 名称 | 构造方式 | 意义 |
| --- | --- | --- | --- |
| 自环 | `self` | 每个节点连接自己 | 保留本 ROI 信息 |
| 同名对侧 | `bilateral` | 左右半球同名 ROI 双向连接 | 脑区对称先验 |
| 结构协变 | `covariance` | 同半球训练集体积相关 top-k 邻居 | 共同变化关系 |

协变关系构建：

\[
C=\operatorname{corr}(V_{train})
\]

对每个节点，仅在同一半球的其他节点中选择相关性最大的 \(k=4\) 个候选。候选边合并为无向脑区对，再展开成双向边。

### 8.3 关系边索引

Notebook 中应构建：

```python
relation_edge_index = {
    "self": self_edge_index,
    "bilateral": bilateral_edge_index,
    "covariance": covariance_edge_index,
}
```

保留一个组合后的 `combined_edge_index`，供 GraphSAGE 与普通 GAT 使用。RO-GAT 只接收按关系拆分的索引。

### 8.4 图构建检查

```python
assert num_nodes == 94
assert x.shape[1:] == (94, 52)
assert relation_edge_index["self"].shape[1] == 94
assert all_edges_in_covariance_stay_within_same_hemisphere
assert all_edges_in_bilateral_link_same_roi_name
```

展示：

1. 节点表前 10 行；
2. 三类边的数量；
3. 5 条 bilateral 边；
4. 5 条 covariance 边及其训练集相关系数；
5. 固定图规则说明。

## 9. 第 6 节：共用数据、训练与评估工具

### 9.1 数据集与加载器

定义：

```python
class SplitDataset(Dataset):
    ...

def make_loaders(...):
    ...
```

训练加载器使用 `shuffle=True`，验证集和测试集使用 `shuffle=False`。

### 9.2 类别权重

只从训练集标签计算：

\[
w_c=\frac{N_{train}}{3n_c}
\]

代码：

```python
train_labels = y[splits == "train"].numpy()
class_counts = np.bincount(train_labels, minlength=3)
class_weights = len(train_labels) / (3 * class_counts)
criterion = nn.CrossEntropyLoss(
    weight=torch.tensor(class_weights, dtype=torch.float32, device=DEVICE)
)
```

### 9.3 训练函数

训练函数必须：

1. 设置 `model.train()`；
2. 前向传播；
3. 计算类别加权交叉熵；
4. 反向传播；
5. 梯度裁剪，最大范数为 5.0；
6. 更新 AdamW；
7. 返回本 epoch 的平均训练损失。

### 9.4 验证与测试函数

`evaluate()` 必须：

1. 设置 `model.eval()`；
2. 使用 `torch.no_grad()`；
3. 收集真实标签、预测类别、三类概率；
4. 返回损失、指标字典与预测 DataFrame；
5. 可接收普通边索引或关系边索引。

### 9.5 每 epoch 应记录的历史

```python
history.append({
    "epoch": epoch,
    "train_loss": train_loss,
    "valid_loss": valid_loss,
    "train_macro_f1": train_macro_f1,
    "valid_macro_f1": valid_macro_f1,
})
```

其中 `train_macro_f1` 应在 epoch 结束后，以 `eval()` 状态重新评估训练集，不要将训练模式且带 dropout 的即时输出作为收敛指标。

## 10. 指标规范

所有模型、所有随机种子使用完全相同的指标函数。

### 10.1 总体指标

| 指标 | 代码 | 含义 |
| --- | --- | --- |
| Test Accuracy | `accuracy_score` | 测试集总体预测正确率 |
| Balanced Accuracy | `balanced_accuracy_score` | 三类 recall 平均值；报告为 Macro Accuracy |
| Macro-F1 | `f1_score(..., average="macro")` | 三类 F1 平均值；主指标 |
| Macro Recall | `recall_score(..., average="macro")` | 三类 recall 平均值 |
| Cohen's Kappa | `cohen_kappa_score` | 校正随机一致后的分类一致性 |
| Macro ROC-AUC | `roc_auc_score(..., multi_class="ovr")` | 补充的概率区分能力 |
| 参数量 | `sum(p.numel()...)` | 模型规模 |

注意：报告中的“Macro Accuracy”必须明确标成：

```text
Balanced Accuracy (Macro Recall)
```

不要使用包含大量真负例的 one-vs-rest accuracy 平均值。

### 10.2 类别指标

必须报告 CN、MCI、AD 分别的：

- Precision；
- Recall；
- F1；
- Support。

使用：

```python
precision, recall, f1, support = precision_recall_fscore_support(
    y_true,
    y_pred,
    labels=[0, 1, 2],
    zero_division=0,
)
```

### 10.3 参数量函数

```python
def count_trainable_parameters(model: nn.Module) -> int:
    return sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )
```

每个模型都记录参数量。RO-GAT 参数更多时应如实展示，不可只报告性能。

## 11. 第 7 节：GraphSAGE 基线

### 11.1 目的

GraphSAGE 使用均匀均值聚合，不学习 attention。它回答的问题是：仅靠固定图邻居均值能达到怎样的结果？

### 11.2 模型

两层 Mean GraphSAGE：

```text
52 维节点输入
  -> Mean GraphSAGE (64 dim)
  -> LayerNorm + ELU + Dropout
  -> Mean GraphSAGE (64 dim)
  -> mean pooling + max pooling
  -> MLP
  -> 3 类输出
```

使用组合后的非自环图边，不使用关系类型。

### 11.3 输出

每个随机种子保存：

```text
runtime_checkpoints/graphsage_seed{seed}_best.pt
runtime_outputs/graphsage_seed{seed}_history.csv
runtime_outputs/graphsage_seed{seed}_valid_metrics.json
```

## 12. 第 8 节：普通 GAT 基线

### 12.1 目的

普通 GAT 学习邻居注意力，但把 bilateral 与 covariance 边放进同一个邻居集合。它是检验“关系区分是否必要”的直接基线。

### 12.2 模型设置

```text
两层 GAT
每层 4 个 attention head
每个 head 16 维
隐藏维度 64
dropout = 0.4
attention dropout = 0.2
```

读出：

\[
z=z_{mean}\Vert z_{max}
\]

随后通过 MLP 输出 CN、MCI、AD 的 logits。

### 12.3 attention 公式

对于传入边 \(j\rightarrow i\)：

\[
e_{ij}=\operatorname{LeakyReLU}
\left(a_s^\top Wh_j+a_d^\top Wh_i\right)
\]

\[
\alpha_{ij}=\operatorname{softmax}_{j\in\mathcal N(i)}(e_{ij})
\]

\[
h_i'=\sum_{j\in\mathcal N(i)}\alpha_{ij}Wh_j
\]

需要在代码注释中说明：softmax 对每个目标节点的传入邻居分别计算。

## 13. 第 9 节：RO-GAT 主模型

### 13.1 模型定位

RO-GAT 不把不同语义的边强行共享投影和 attention 参数。它分别处理：

```text
self：自身 ROI 信息
bilateral：左右同名 ROI 的对称关系
covariance：训练集内同半球的结构协变关系
```

### 13.2 关系内 attention

对于每层 \(l\)、关系 \(q\)、注意力头 \(h\)：

\[
u_{i,q,h}^{(l)}=W_{q,h}^{(l)}h_i^{(l)}
\]

\[
e_{ij,q,h}^{(l)}=
\operatorname{LeakyReLU}
\left(
(a_{q,h}^{src})^\top u_{j,q,h}^{(l)}+
(a_{q,h}^{dst})^\top u_{i,q,h}^{(l)}
\right)
\]

\[
\alpha_{ij,q,h}^{(l)}=
\operatorname{softmax}_{j\in\mathcal N_q(i)}
\left(e_{ij,q,h}^{(l)}\right)
\]

\[
m_{i,q}^{(l)}=
\Vert_{h=1}^{H}
\left(
\sum_{j\in\mathcal N_q(i)}
\alpha_{ij,q,h}^{(l)}u_{j,q,h}^{(l)}
\right)
\]

`self` 每个节点只含自身一个邻居，因此该关系内 attention 为 1；它的价值来自独立变换和门控权重。

### 13.3 RO-GAT-B：分关系参数、等权融合

RO-GAT-B 是第一个消融版本。它用三套独立 GAT 参数得到三种关系消息，但不使用自适应门控：

\[
h_i^{(l+1)}=
\operatorname{ELU}
\left[
\operatorname{LayerNorm}
\left(P^{(l)}h_i^{(l)}+
\frac{1}{3}\sum_qm_{i,q}^{(l)}
\right)
\right]
\]

该版本验证“仅仅区分边类型”是否有价值。

### 13.4 RO-GAT-C：节点级关系门控

对每个节点计算关系权重：

\[
g_i^{(l)}=
\operatorname{softmax}\left(\operatorname{MLP}_g(h_i^{(l)})\right)
\in\mathbb{R}^3
\]

\[
\sum_qg_{i,q}^{(l)}=1
\]

使用门控融合：

\[
h_i^{(l+1)}=
\operatorname{ELU}
\left[
\operatorname{LayerNorm}
\left(P^{(l)}h_i^{(l)}+
\sum_qg_{i,q}^{(l)}m_{i,q}^{(l)}
\right)
\right]
\]

其中 \(P^{(l)}\) 是残差投影。第一层必须用线性投影把 52 维映射至 64 维；第二层可使用恒等映射。

### 13.5 图级读出

RO-GAT 使用三种读出：

\[
z_{mean}=\frac{1}{94}\sum_ih_i
\]

\[
z_{max}=\max_ih_i
\]

\[
\beta_i=\operatorname{softmax}_i
\left(w^\top\tanh(W_ph_i)\right),
\qquad
z_{att}=\sum_i\beta_ih_i
\]

\[
z=z_{mean}\Vert z_{max}\Vert z_{att}
\]

隐藏维度为 64 时，\(z\) 的维度为 192。分类头：

```text
Linear(192, 64) -> ELU -> Dropout(0.4) -> Linear(64, 3)
```

### 13.6 建议的类接口

Notebook 中定义：

```python
class RelationGATLayer(nn.Module):
    def forward(self, x, relation_edge_index, return_attention=False):
        ...


class AttentionPooling(nn.Module):
    def forward(self, x):
        ...


class ROGATClassifier(nn.Module):
    def forward(self, x, relation_edge_index, return_explanations=False):
        ...
```

当 `return_explanations=True` 时，返回：

```python
{
    "logits": logits,
    "node_attention": node_attention,
    "relation_gates": relation_gates,
    "edge_attention": edge_attention,
}
```

## 14. 第 10 节：训练配置与消融设计

### 14.1 统一训练设置

| 设置 | 值 |
| --- | --- |
| Optimizer | AdamW |
| Learning rate | 0.001 |
| Weight decay | 0.0001 |
| Batch size | 64 |
| 最大 epoch | 200 |
| Early stopping patience | 25 |
| Early stopping 指标 | Validation Macro-F1 |
| Dropout | 0.4 |
| Attention dropout | 0.2 |
| Gradient clipping | 最大范数 5.0 |
| 协变边 top-k | 4 |

### 14.2 消融实验

| 版本 | 模型 | 关系参数 | 门控 | 目的 |
| --- | --- | --- | --- | --- |
| A | 普通 GAT | 共享 | 无 | 单关系 attention 基线 |
| B | RO-GAT-B | 独立 | 等权 | 检验关系区分 |
| C | RO-GAT-C | 独立 | 自适应 | 最终主模型 |

GraphSAGE 是更早的均匀聚合基线。

### 14.3 运行顺序

1. 设置 `QUICK_TEST=True`，对所有模型运行 3 epoch；
2. 检查无错误、所有输出形状正确、checkpoint 成功生成；
3. 设置 `QUICK_TEST=False`；
4. 对每个模型、每个随机种子训练；
5. 仅用验证集平均 Macro-F1 选择 A、B、C 中的最终版本；
6. 固定最终版本后，再对测试集生成最终比较结果；
7. 对最终 checkpoint 重载后生成所有测试图与解释结果。

## 15. 第 11 节：checkpoint 保存与重新加载

### 15.1 原则

展示阶段不能使用训练结束后仍留在内存中的 `model`。必须：

1. 保存验证集最优参数；
2. 删除训练模型；
3. 重新实例化相同结构；
4. 从磁盘加载参数；
5. 用加载后模型完成测试、预测和解释。

### 15.2 checkpoint 内容

```python
torch.save(
    {
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "best_epoch": best_epoch,
        "best_valid_macro_f1": best_valid_macro_f1,
        "model_name": model_name,
        "seed": seed,
        "input_dim": input_dim,
        "num_nodes": num_nodes,
        "num_classes": 3,
        "k_neighbors": 4,
        "use_relation_gate": use_relation_gate,
        "label_mapping": {"CN": 0, "MCI": 1, "AD": 2},
    },
    checkpoint_path,
)
```

checkpoint 命名：

```text
runtime_checkpoints/graphsage_seed1_best.pt
runtime_checkpoints/gat_seed1_best.pt
runtime_checkpoints/rogat_b_seed1_best.pt
runtime_checkpoints/rogat_c_seed1_best.pt
```

### 15.3 加载单元格

```python
loaded_model = build_model_from_config(final_model_config).to(DEVICE)

checkpoint = torch.load(
    FINAL_CHECKPOINT_PATH,
    map_location=DEVICE,
    weights_only=True,
)

assert checkpoint["input_dim"] == input_dim
assert checkpoint["num_nodes"] == num_nodes
assert checkpoint["num_classes"] == 3
assert checkpoint["k_neighbors"] == 4

loaded_model.load_state_dict(checkpoint["model_state_dict"])
loaded_model.eval()
```

随后：

```python
del model
gc.collect()
```

### 15.4 加载验证

对一个固定 batch 执行前向传播：

```python
with torch.no_grad():
    logits = forward_model(loaded_model, sample_x, graph_inputs)

assert logits.shape == (len(sample_x), 3)
```

所有后续结果必须只使用 `loaded_model`。

## 16. 第 12 节：最终测试指标与参数量

### 16.1 测试集规则

测试集只能用于最终版本的性能报告。不要通过测试集选择关系门控、学习率、dropout、top-k 或最佳 epoch。

### 16.2 结果表

每个模型报告：

| Model | Parameters | Best Epoch | Test Accuracy | Balanced Accuracy | Macro-F1 | Macro Recall | Cohen's Kappa | Macro ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GraphSAGE |  |  |  |  |  |  |  |  |
| GAT |  |  |  |  |  |  |  |  |
| RO-GAT-B |  |  |  |  |  |  |  |  |
| RO-GAT-C |  |  |  |  |  |  |  |  |

若使用三随机种子，性能列记录 `均值 ± 标准差`；参数量不随种子变化，记录单个整数。

### 16.3 类别结果表

最终选择的 RO-GAT 另输出：

| Class | Precision | Recall | F1 | Support |
| --- | ---: | ---: | ---: | ---: |
| CN |  |  |  |  |
| MCI |  |  |  |  |
| AD |  |  |  |  |

MCI recall 与 MCI F1 需要在 Markdown 结论中单独解释。

## 17. 第 13 节：必须生成的图表

### 17.1 收敛图

一张双子图：

```text
左图：Train Loss 与 Validation Loss 对 epoch 的变化
右图：Train Macro-F1 与 Validation Macro-F1 对 epoch 的变化
```

要求：

1. 标注最佳验证集 Macro-F1；
2. 标注最佳 epoch；
3. 标注 early stopping 的训练终止点；
4. 图标题写明模型版本和随机种子；
5. 不绘制每 epoch 测试集曲线。

### 17.2 模型总体表现对比图

对四个模型绘制分组柱状图，包含：

```text
Test Accuracy
Balanced Accuracy (Macro Recall)
Macro-F1
Cohen's Kappa
```

如果有多种子，柱状图显示均值，误差线显示标准差。

### 17.3 各类别指标图

对最终模型绘制分组柱状图：

```text
横轴：CN、MCI、AD
柱子：Precision、Recall、F1
纵轴：0 至 1
```

### 17.4 混淆矩阵

使用加载后模型的最终测试预测绘制 3 × 3 混淆矩阵：

```text
行：真实类别
列：预测类别
标签：CN、MCI、AD
单元格：样本数量
```

### 17.5 参数量图或表

可以使用表格，也可以使用柱状图。若绘制柱状图，纵轴为 trainable parameters，横轴为模型名称。

## 18. 第 14 节：可解释性分析

解释性只针对最终加载的 RO-GAT checkpoint。

### 18.1 节点读出权重

由 attention pooling 的 \(\beta_i\) 得到。对测试样本按真实类别分组，计算平均节点权重。

输出：

1. 每类排名前 10 的 ROI 表；
2. ROI 权重柱状图；
3. 对应脑区名称与半球。

### 18.2 关系内边 attention

分别汇总：

```text
bilateral 边：平均 attention 最高的 10 条
covariance 边：平均 attention 最高的 10 条
```

不能把两种关系混到同一排名中，因为它们使用不同参数、不同邻居集合和不同医学语义。

### 18.3 关系门控

每个节点、每个样本都有：

\[
g_i=[g_{i,self},g_{i,bilateral},g_{i,covariance}]
\]

按真实类别分别计算平均门控：

| Class | Self Gate | Bilateral Gate | Covariance Gate |
| --- | ---: | ---: | ---: |
| CN |  |  |  |
| MCI |  |  |  |
| AD |  |  |  |

并使用分组柱状图展示。

### 18.4 解释边界

Markdown 必须包含以下含义：

> attention、节点读出权重和关系门控刻画模型的预测依赖模式，不构成脑区变化导致疾病的因果证据。

## 19. 注释与 Markdown 规范

### 19.1 Markdown 的职责

每个主章节的 Markdown 至少回答：

1. 这一节做什么；
2. 使用什么输入；
3. 产生什么输出；
4. 为什么这样设计；
5. 如何避免数据泄漏或保证公平比较。

### 19.2 代码注释的职责

注释应解释不直观的设计，而不是逐行翻译 Python。例如：

```python
# 仅用训练集拟合标准化参数，避免验证集和测试集信息泄漏。

# 对每个目标节点的传入邻居做 softmax，使 attention 在该邻域内可比较。

# 三类关系的 gate 使用 softmax，保证权重非负且和为 1。

# 测试阶段重新实例化并加载 checkpoint，避免依赖训练过程中的内存状态。
```

### 19.3 应避免的做法

1. 在模型实现中混入数据清理代码；
2. 在测试集上反复查看结果后再改配置；
3. 对每个测试受试者单独重新建 kNN 图；
4. 使用未提交的自定义 `.py` 文件；
5. 只展示 accuracy 而不展示 MCI、Macro-F1 和混淆矩阵；
6. 只展示训练后的内存模型而不加载 checkpoint；
7. 将 attention 表述为医学因果证据。

## 20. 分步实施任务

### 任务 1：创建最终 Notebook 外壳

**文件：**

- 创建：`notebooks/ADNI_ROGAT_Final_Submission.ipynb`

**步骤：**

1. 建立第 0–15 节的 Markdown 标题；
2. 复制环境导入、路径和随机种子代码；
3. 执行 Notebook，确认导入成功；
4. 保存一个可打开的基础版本。

**验收：** 所有标题存在，第一节能正确输出设备和项目根目录。

### 任务 2：合并数据展示与清理逻辑

**参考：**

- `notebooks/01_adni_data_overview.ipynb`
- `notebooks/02_data_cleaning_and_split.ipynb`

**步骤：**

1. 加入原始数据概览图表；
2. 加入完整清理函数和 `REBUILD_CLEAN_DATA` 开关；
3. 加入清理后文件读取；
4. 加入 RID 不相交和训练集标准化检查；
5. 运行并确认清理后的主输入可读取。

**验收：** Notebook 输出训练、验证、测试的样本数和类别交叉表，且无 RID 重叠。

### 任务 3：实现图构建单元格

**参考：**

- `src/roi_gnn/data.py`

**步骤：**

1. 建立 94 节点表；
2. 建立 52 维节点特征；
3. 建立 bilateral、covariance、self 三类边；
4. 生成组合边索引；
5. 加入图结构断言和展示表。

**验收：** `x.shape == [样本数, 94, 52]`，三类关系边均非空且语义正确。

### 任务 4：实现共用训练与指标函数

**步骤：**

1. 实现 Dataset 与 DataLoader；
2. 实现类别权重函数；
3. 实现训练、评估、早停和历史记录；
4. 实现所有总体和类别指标；
5. 实现收敛图、混淆矩阵和结果表函数。

**验收：** 使用一个极小 batch 和 3 epoch 快速测试，能产生 history 与指标字典。

### 任务 5：合并 GraphSAGE 与普通 GAT 基线

**参考：**

- `src/roi_gnn/graphsage_mean.py`
- `src/roi_gnn/gat.py`

**步骤：**

1. 将所需类复制进 Notebook；
2. 对每个模型执行一次 `QUICK_TEST`；
3. 保存最佳验证 checkpoint；
4. 输出参数量和验证集结果。

**验收：** 两个基线均能训练、保存、加载并输出三类 logits。

### 任务 6：实现 RO-GAT-B 与 RO-GAT-C

**步骤：**

1. 实现关系专属 `ModuleDict`；
2. 实现关系消息计算；
3. 实现等权融合，得到 RO-GAT-B；
4. 实现 gate MLP 和 softmax 融合，得到 RO-GAT-C；
5. 实现 attention pooling；
6. 增加 `return_explanations=True` 输出。

**验收：**

```python
assert logits.shape == (batch_size, 3)
assert gates.shape[-1] == 3
assert torch.allclose(
    gates.sum(dim=-1),
    torch.ones_like(gates[..., 0]),
)
```

### 任务 7：完成正式训练、checkpoint 和加载展示

**步骤：**

1. 将 `QUICK_TEST` 改为 `False`；
2. 按 `SEEDS=[1, 42, 2026]` 运行各模型；
3. 保存每次训练的最佳验证 checkpoint；
4. 根据验证集结果确定最终版本；
5. 删除训练模型；
6. 重新实例化并加载最终 checkpoint；
7. 用加载后的模型生成测试结果。

**验收：** 加载模型能完成预测，checkpoint 中的输入维度、节点数、类别数和配置均通过断言。

### 任务 8：生成全部图表、解释与结论

**步骤：**

1. 输出总体结果表和类别结果表；
2. 绘制收敛图；
3. 绘制模型总体性能对比图；
4. 绘制类别 Precision / Recall / F1 图；
5. 绘制最终混淆矩阵；
6. 绘制节点、边 attention 和关系门控结果；
7. 撰写结论和局限 Markdown。

**验收：** 所有图表可见，且全部最终测试与解释输出来自 `loaded_model`。

## 21. 最终提交前检查清单

### 21.1 可运行性

- [ ] 使用 `Restart Kernel and Run All Cells` 从头运行成功；
- [ ] 没有硬编码的个人绝对路径；
- [ ] 不依赖未提交的 `src/roi_gnn` 代码；
- [ ] 所有图像、表格和结论保留在 Notebook 输出中；
- [ ] `QUICK_TEST=False` 用于最终结果。

### 21.2 数据与公平性

- [ ] 数据展示、清理、清理后读取都已出现；
- [ ] 每名受试者只保留最早一次带标签扫描；
- [ ] RID 在 train / valid / test 间无重叠；
- [ ] 标准化、协变边和类别权重只由训练集得到；
- [ ] 所有模型使用相同节点、同一固定图、同一划分与同一训练设置。

### 21.3 模型与复现

- [ ] GraphSAGE、普通 GAT、RO-GAT-B、RO-GAT-C 都已实现；
- [ ] 每个模型记录参数量；
- [ ] 最佳参数由验证集 Macro-F1 保存；
- [ ] 测试和展示前重新实例化并加载 checkpoint；
- [ ] 不通过测试集选择模型或最佳 epoch。

### 21.4 结果与解释

- [ ] 有训练 / 验证 loss 收敛图；
- [ ] 有训练 / 验证 Macro-F1 收敛图；
- [ ] 有 Test Accuracy、Balanced Accuracy、Macro-F1、Macro Recall、Kappa、参数量；
- [ ] 有 CN、MCI、AD 的 Precision、Recall、F1 图；
- [ ] 有最终测试混淆矩阵；
- [ ] 有节点、边 attention 和关系门控展示；
- [ ] Markdown 明确说明解释结果不是因果证据。

## 22. 结论写作模板

最终 Notebook 可使用以下逻辑总结：

1. 数据层面：说明使用严格 RID 切分、训练集标准化和训练集建边；
2. 方法层面：说明 RO-GAT 分别建模自环、双侧同名和协变关系，并通过节点级门控融合；
3. 性能层面：报告 RO-GAT 与 GraphSAGE、普通 GAT 的 Macro-F1、Balanced Accuracy、MCI 指标和 Kappa；
4. 收敛层面：说明训练和验证曲线是否稳定、早停 epoch 位于何处；
5. 解释层面：说明高权重 ROI、bilateral 边、covariance 边和门控模式；
6. 限制层面：说明结果仅适用于当前固定 ROI 图、当前数据划分和课程项目范围，attention 不代表因果关系。

最终目标不是宣称模型一定优于所有方法，而是用清楚、可复现、可解释的实验回答：**在 ROI 脑区图的 CN / MCI / AD 分类中，区分脑区关系并进行节点级关系融合是否带来稳定价值。**
