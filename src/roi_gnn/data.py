from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import torch


LABEL_TO_INDEX: Dict[str, int] = {"CN": 0, "MCI": 1, "AD": 2}
INDEX_TO_LABEL: Dict[int, str] = {value: key for key, value in LABEL_TO_INDEX.items()}
HEMISPHERE_ORDER = {"left": 0, "right": 1}


@dataclass
class GraphDataBundle:
    x: torch.Tensor
    y: torch.Tensor
    rids: np.ndarray
    splits: np.ndarray
    node_table: pd.DataFrame
    edge_index: torch.Tensor
    gat_edge_index: torch.Tensor
    edge_table: pd.DataFrame
    input_dim: int
    num_nodes: int
    num_classes: int


def _prepare_schema(schema: pd.DataFrame) -> pd.DataFrame:
    schema = schema.copy()

    # In FreeSurfer, "Accumbens area" is the anatomical structure name, not a
    # cortical surface-area metric. The cleaning notebook's string rule labels
    # these two columns as metric="area", so correct them here.
    accumbens_mask = schema["feature"].str.contains("Accumbens_area", regex=False)
    schema.loc[accumbens_mask, "metric"] = "volume_or_summary"

    # MeanThickness is a hemisphere-level summary, not an anatomical ROI node.
    schema = schema[
        schema["is_roi_candidate"].astype(bool)
        & schema["hemisphere"].isin(["left", "right"])
        & schema["roi_name"].ne("MeanThickness")
    ].copy()
    return schema


def _build_node_table(schema: pd.DataFrame) -> pd.DataFrame:
    rows: List[dict] = []
    for (roi_name, hemisphere), group in schema.groupby(["roi_name", "hemisphere"], sort=False):
        volume_features = group.loc[group["metric"].eq("volume_or_summary"), "feature"].tolist()
        thickness_features = group.loc[group["metric"].eq("thickness"), "feature"].tolist()

        if len(volume_features) != 1:
            raise ValueError(
                f"Expected exactly one volume feature for {hemisphere} {roi_name}, "
                f"found {volume_features}."
            )
        if len(thickness_features) > 1:
            raise ValueError(
                f"Expected at most one thickness feature for {hemisphere} {roi_name}, "
                f"found {thickness_features}."
            )

        rows.append(
            {
                "roi_name": roi_name,
                "hemisphere": hemisphere,
                "volume_feature": volume_features[0],
                "thickness_feature": thickness_features[0] if thickness_features else None,
                "has_thickness": int(bool(thickness_features)),
            }
        )

    node_table = pd.DataFrame(rows)
    node_table["hemisphere_order"] = node_table["hemisphere"].map(HEMISPHERE_ORDER)
    node_table = node_table.sort_values(["roi_name", "hemisphere_order"]).reset_index(drop=True)
    node_table.insert(0, "node_id", np.arange(len(node_table), dtype=int))
    node_table = node_table.drop(columns="hemisphere_order")

    counts = node_table.groupby("hemisphere").size().to_dict()
    if counts != {"left": 47, "right": 47}:
        raise ValueError(f"Expected 47 ROIs per hemisphere after filtering, got {counts}.")
    return node_table


def _build_node_features(main: pd.DataFrame, node_table: pd.DataFrame) -> np.ndarray:
    volume_columns = node_table["volume_feature"].tolist()
    volume = main[volume_columns].to_numpy(dtype=np.float32)

    thickness = np.zeros_like(volume, dtype=np.float32)
    for node_id, feature in enumerate(node_table["thickness_feature"]):
        if isinstance(feature, str) and feature:
            thickness[:, node_id] = main[feature].to_numpy(dtype=np.float32)

    has_thickness = node_table["has_thickness"].to_numpy(dtype=np.float32)
    has_thickness = np.broadcast_to(has_thickness[None, :, None], (len(main), len(node_table), 1))

    hemisphere_one_hot = np.zeros((len(node_table), 2), dtype=np.float32)
    hemisphere_one_hot[:, 0] = node_table["hemisphere"].eq("left").astype(np.float32)
    hemisphere_one_hot[:, 1] = node_table["hemisphere"].eq("right").astype(np.float32)
    hemisphere_one_hot = np.broadcast_to(
        hemisphere_one_hot[None, :, :], (len(main), len(node_table), 2)
    )

    roi_names = sorted(node_table["roi_name"].unique().tolist())
    roi_to_index = {name: idx for idx, name in enumerate(roi_names)}
    roi_one_hot = np.zeros((len(node_table), len(roi_names)), dtype=np.float32)
    for node_id, roi_name in enumerate(node_table["roi_name"]):
        roi_one_hot[node_id, roi_to_index[roi_name]] = 1.0
    roi_one_hot = np.broadcast_to(
        roi_one_hot[None, :, :], (len(main), len(node_table), len(roi_names))
    )

    dynamic = np.stack([volume, thickness], axis=-1)
    features = np.concatenate(
        [dynamic, has_thickness, hemisphere_one_hot, roi_one_hot], axis=-1
    ).astype(np.float32, copy=False)
    return features


def _build_fixed_edges(
    main: pd.DataFrame,
    node_table: pd.DataFrame,
    k_neighbors: int,
) -> Tuple[torch.Tensor, torch.Tensor, pd.DataFrame]:
    if k_neighbors < 1:
        raise ValueError("k_neighbors must be at least 1.")

    train_mask = main["split"].eq("train").to_numpy()
    volume_columns = node_table["volume_feature"].tolist()
    train_volume = main.loc[train_mask, volume_columns].to_numpy(dtype=np.float64)
    correlation = np.corrcoef(train_volume, rowvar=False)
    correlation = np.nan_to_num(correlation, nan=0.0, posinf=0.0, neginf=0.0)

    undirected: Dict[Tuple[int, int], dict] = {}

    # Training-only structural covariance edges within each hemisphere.
    for hemisphere in ("left", "right"):
        node_ids = node_table.loc[node_table["hemisphere"].eq(hemisphere), "node_id"].to_numpy()
        for node_id in node_ids:
            candidates = node_ids[node_ids != node_id]
            candidate_corr = correlation[node_id, candidates]
            top_order = np.argsort(candidate_corr)[::-1][:k_neighbors]
            for candidate_pos in top_order:
                other = int(candidates[candidate_pos])
                pair = tuple(sorted((int(node_id), other)))
                corr_value = float(correlation[pair[0], pair[1]])
                previous = undirected.get(pair)
                if previous is None or corr_value > previous["correlation"]:
                    undirected[pair] = {
                        "edge_type": "train_volume_correlation",
                        "correlation": corr_value,
                    }

    # Anatomically matched left-right edges.
    for roi_name, group in node_table.groupby("roi_name"):
        if set(group["hemisphere"]) != {"left", "right"}:
            continue
        left_id = int(group.loc[group["hemisphere"].eq("left"), "node_id"].iloc[0])
        right_id = int(group.loc[group["hemisphere"].eq("right"), "node_id"].iloc[0])
        pair = tuple(sorted((left_id, right_id)))
        undirected[pair] = {
            "edge_type": "bilateral_homologue",
            "correlation": float(correlation[pair[0], pair[1]]),
        }

    edge_rows: List[dict] = []
    directed_edges: List[Tuple[int, int]] = []
    for (node_a, node_b), metadata in sorted(undirected.items()):
        directed_edges.extend([(node_a, node_b), (node_b, node_a)])
        a = node_table.iloc[node_a]
        b = node_table.iloc[node_b]
        edge_rows.append(
            {
                "node_a": node_a,
                "node_b": node_b,
                "roi_a": f"{a['hemisphere']}::{a['roi_name']}",
                "roi_b": f"{b['hemisphere']}::{b['roi_name']}",
                "edge_type": metadata["edge_type"],
                "train_volume_correlation": metadata["correlation"],
            }
        )

    edge_index = torch.tensor(directed_edges, dtype=torch.long).t().contiguous()

    # GAT needs self loops so every node can retain its own transformed feature.
    self_loops = torch.arange(len(node_table), dtype=torch.long).repeat(2, 1)
    gat_edge_index = torch.cat([edge_index, self_loops], dim=1)

    edge_table = pd.DataFrame(edge_rows)
    return edge_index, gat_edge_index, edge_table


def load_roi_graph_data(
    data_dir: str | Path,
    k_neighbors: int = 4,
) -> GraphDataBundle:
    data_dir = Path(data_dir)
    main_path = data_dir / "subject_first_scan_scaled.csv"
    schema_path = data_dir / "roi_feature_schema.csv"

    if not main_path.exists() or not schema_path.exists():
        raise FileNotFoundError(
            f"Could not find model inputs under {data_dir}. Expected "
            "subject_first_scan_scaled.csv and roi_feature_schema.csv."
        )

    main = pd.read_csv(main_path)
    schema = _prepare_schema(pd.read_csv(schema_path))
    node_table = _build_node_table(schema)

    required_columns = {"RID", "diagnosis_label", "split"}
    missing = required_columns.difference(main.columns)
    if missing:
        raise ValueError(f"Missing required columns in main data: {sorted(missing)}")
    if not set(main["diagnosis_label"].unique()).issubset(LABEL_TO_INDEX):
        raise ValueError("Unexpected diagnosis labels found.")
    if not set(main["split"].unique()).issubset({"train", "valid", "test"}):
        raise ValueError("Unexpected split labels found.")

    x = _build_node_features(main, node_table)
    y = main["diagnosis_label"].map(LABEL_TO_INDEX).to_numpy(dtype=np.int64)
    edge_index, gat_edge_index, edge_table = _build_fixed_edges(
        main, node_table, k_neighbors=k_neighbors
    )

    return GraphDataBundle(
        x=torch.from_numpy(x.copy()),
        y=torch.from_numpy(y),
        rids=main["RID"].to_numpy(),
        splits=main["split"].to_numpy(),
        node_table=node_table,
        edge_index=edge_index,
        gat_edge_index=gat_edge_index,
        edge_table=edge_table,
        input_dim=int(x.shape[-1]),
        num_nodes=int(x.shape[1]),
        num_classes=len(LABEL_TO_INDEX),
    )
