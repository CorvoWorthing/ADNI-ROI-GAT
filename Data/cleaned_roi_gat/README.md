# 清理后数据使用说明

本目录由 `notebooks/02_data_cleaning_and_split.ipynb` 生成。原始 ADNI 包保持不变；重新运行笔记本会更新本目录中的 CSV 文件。

## 建模主输入

| 文件 | 内容 | 使用方式 |
| --- | --- | --- |
| `subject_first_scan.csv` | 每名受试者最早一次有标签 T1 扫描，未标准化 | 用于检查样本、绘图与需自行变换的实验 |
| `subject_first_scan_scaled.csv` | 同一批受试者，193 个 `_combat` ROI 特征已按训练集参数标准化 | ML 与 GAT 主实验的推荐输入 |
| `rid_splits_seed42.csv` | 每个 `RID` 的 train、valid、test 切分 | 所有模型必须复用，禁止重新按行随机切分 |
| `feature_scaler_train.csv` | 每个 ROI 特征在训练集上的均值与标准差 | 新样本或独立复现实验使用 |
| `roi_feature_schema.csv` | 特征名、脑区名、半球、指标类型与 ROI 候选标记 | 构造节点特征与固定边前使用 |

标签列为 `diagnosis_label`，取值仅为 `CN`、`MCI`、`AD`。`split` 列仅存在于受试者级主数据中。

## 其他产物

| 文件 | 内容 |
| --- | --- |
| `labeled_visits_clean.csv` | 有标签、已去重的访问级数据；仅用于后续纵向扩展 |
| `exclusion_log.csv` | 无标签访问与未保留重复扫描的记录和原因 |
| `cleaning_summary.csv` | 各清理阶段的行数 |
| `output_index.csv` | 本目录文件索引 |

## GAT 使用规则

1. 使用 `subject_first_scan_scaled.csv` 作为主实验输入。
2. 从 `roi_feature_schema.csv` 选择固定的脑区节点列；不要将全脑汇总量或标识列当作节点。
3. 所有模型都使用 `rid_splits_seed42.csv` 的同一切分。
4. 不在测试集上重新拟合标准化、特征筛选、过采样或类别权重。
5. `labeled_visits_clean.csv` 不可与受试者级主数据混用；若做纵向实验，仍须按 `RID` 分组切分。

## 复现

从项目目录打开并依次运行 `02_data_cleaning_and_split.ipynb` 的所有单元格。运行环境需要 `pandas`、`numpy`、`pyreadr` 与 `scikit-learn`。
