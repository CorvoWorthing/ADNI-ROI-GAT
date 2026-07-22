from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import ConfusionMatrixDisplay
from torch import nn
from torch.utils.data import DataLoader, Dataset

from .data import INDEX_TO_LABEL, GraphDataBundle, load_roi_graph_data
from .gat import GATClassifier
from .graphsage_mean import GraphSAGEMeanClassifier
from .metrics import classification_metrics


@dataclass
class ExperimentConfig:
    model: str
    project_root: str | Path
    seed: int = 42
    k_neighbors: int = 4
    epochs: int = 200
    patience: int = 25
    batch_size: int = 64
    learning_rate: float = 1e-3
    weight_decay: float = 1e-4
    hidden_dim: int = 64
    heads: int = 4
    head_dim: int = 16
    dropout: float = 0.4
    attention_dropout: float = 0.2
    num_workers: int = 0
    device: str = "auto"

    def __post_init__(self) -> None:
        if self.model not in {"gat", "graphsage_mean"}:
            raise ValueError("model must be 'gat' or 'graphsage_mean'.")
        self.project_root = Path(self.project_root).resolve()


class SplitDataset(Dataset):
    def __init__(self, bundle: GraphDataBundle, indices: np.ndarray) -> None:
        self.bundle = bundle
        self.indices = np.asarray(indices, dtype=np.int64)

    def __len__(self) -> int:
        return len(self.indices)

    def __getitem__(self, item: int):
        index = int(self.indices[item])
        return self.bundle.x[index], self.bundle.y[index], index


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def choose_device(requested: str) -> torch.device:
    if requested == "cpu":
        return torch.device("cpu")
    if requested == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA requested but not available.")
        return torch.device("cuda")
    if requested == "mps":
        if not torch.backends.mps.is_available():
            raise RuntimeError("MPS requested but not available.")
        return torch.device("mps")
    if requested != "auto":
        raise ValueError("device must be auto, cpu, cuda, or mps.")
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def make_loaders(
    bundle: GraphDataBundle, batch_size: int, num_workers: int
) -> Dict[str, DataLoader]:
    loaders: Dict[str, DataLoader] = {}
    for split in ("train", "valid", "test"):
        indices = np.flatnonzero(bundle.splits == split)
        loaders[split] = DataLoader(
            SplitDataset(bundle, indices),
            batch_size=batch_size,
            shuffle=(split == "train"),
            num_workers=num_workers,
            pin_memory=torch.cuda.is_available(),
        )
    return loaders


def build_model(config: ExperimentConfig, bundle: GraphDataBundle) -> nn.Module:
    if config.model == "gat":
        return GATClassifier(
            input_dim=bundle.input_dim,
            num_classes=bundle.num_classes,
            heads=config.heads,
            head_dim=config.head_dim,
            dropout=config.dropout,
            attention_dropout=config.attention_dropout,
        )
    return GraphSAGEMeanClassifier(
        input_dim=bundle.input_dim,
        num_classes=bundle.num_classes,
        hidden_dim=config.hidden_dim,
        dropout=config.dropout,
    )


def evaluate(
    model: nn.Module,
    loader: DataLoader,
    edge_index: torch.Tensor,
    device: torch.device,
    criterion: nn.Module,
) -> Tuple[float, Dict[str, object], pd.DataFrame]:
    model.eval()
    loss_total = 0.0
    y_true: List[int] = []
    probabilities: List[np.ndarray] = []
    row_indices: List[int] = []

    with torch.no_grad():
        for x, y, indices in loader:
            x = x.to(device)
            y = y.to(device)
            logits = model(x, edge_index)
            loss_total += float(criterion(logits, y).item()) * len(y)
            probability = torch.softmax(logits, dim=-1)
            y_true.extend(y.cpu().tolist())
            probabilities.append(probability.cpu().numpy())
            row_indices.extend(indices.tolist())

    y_true_array = np.asarray(y_true, dtype=np.int64)
    probability_array = np.concatenate(probabilities, axis=0)
    y_pred = probability_array.argmax(axis=1)
    metrics = classification_metrics(y_true_array, y_pred, probability_array)
    predictions = pd.DataFrame(
        {
            "row_index": row_indices,
            "true_index": y_true_array,
            "predicted_index": y_pred,
            "true_label": [INDEX_TO_LABEL[int(value)] for value in y_true_array],
            "predicted_label": [INDEX_TO_LABEL[int(value)] for value in y_pred],
            "prob_CN": probability_array[:, 0],
            "prob_MCI": probability_array[:, 1],
            "prob_AD": probability_array[:, 2],
        }
    )
    return loss_total / len(loader.dataset), metrics, predictions


def save_common_graph_artifacts(
    bundle: GraphDataBundle, config: ExperimentConfig, common_dir: Path
) -> None:
    common_dir.mkdir(parents=True, exist_ok=True)
    bundle.node_table.to_csv(common_dir / "node_table.csv", index=False)
    bundle.edge_table.to_csv(common_dir / "fixed_graph_edges.csv", index=False)
    np.save(common_dir / "edge_index.npy", bundle.edge_index.cpu().numpy())
    np.save(common_dir / "gat_edge_index.npy", bundle.gat_edge_index.cpu().numpy())
    graph_config = {
        "num_nodes": bundle.num_nodes,
        "input_dim": bundle.input_dim,
        "num_classes": bundle.num_classes,
        "k_neighbors": config.k_neighbors,
        "graph_rule": "bilateral homologue edges plus training-only within-hemisphere top-k volume correlations",
        "label_mapping": {"CN": 0, "MCI": 1, "AD": 2},
    }
    with open(common_dir / "graph_config.json", "w", encoding="utf-8") as handle:
        json.dump(graph_config, handle, ensure_ascii=False, indent=2)


def plot_training_history(history: pd.DataFrame, output_path: Path) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].plot(history["epoch"], history["train_loss"], label="Train loss")
    axes[0].plot(history["epoch"], history["valid_loss"], label="Validation loss")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].legend()
    axes[0].set_title("Training and validation loss")

    axes[1].plot(history["epoch"], history["valid_macro_f1"], label="Validation Macro-F1")
    axes[1].plot(
        history["epoch"],
        history["valid_balanced_accuracy"],
        label="Validation balanced accuracy",
    )
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Score")
    axes[1].legend()
    axes[1].set_title("Validation metrics")
    figure.tight_layout()
    figure.savefig(output_path, dpi=180)
    plt.close(figure)


def export_gat_attention(
    model: GATClassifier,
    loader: DataLoader,
    edge_index: torch.Tensor,
    bundle: GraphDataBundle,
    device: torch.device,
    output_path: Path,
) -> None:
    model.eval()
    edge_count = edge_index.shape[1]
    class_sum = np.zeros((3, edge_count), dtype=np.float64)
    class_count = np.zeros(3, dtype=np.int64)
    overall_sum = np.zeros(edge_count, dtype=np.float64)
    overall_count = 0

    with torch.no_grad():
        for x, y, _ in loader:
            x = x.to(device)
            _, attention = model(x, edge_index, return_attention=True)
            attention_np = attention.mean(dim=1).cpu().numpy()
            overall_sum += attention_np.sum(axis=0)
            overall_count += len(y)
            for class_index in range(3):
                mask = y.numpy() == class_index
                if mask.any():
                    class_sum[class_index] += attention_np[mask].sum(axis=0)
                    class_count[class_index] += int(mask.sum())

    source = edge_index[0].cpu().numpy()
    destination = edge_index[1].cpu().numpy()
    result = pd.DataFrame(
        {
            "source_node": source,
            "destination_node": destination,
            "source_roi": [
                f"{bundle.node_table.iloc[node]['hemisphere']}::{bundle.node_table.iloc[node]['roi_name']}"
                for node in source
            ],
            "destination_roi": [
                f"{bundle.node_table.iloc[node]['hemisphere']}::{bundle.node_table.iloc[node]['roi_name']}"
                for node in destination
            ],
            "mean_attention_all": overall_sum / max(overall_count, 1),
        }
    )
    for class_index, label in INDEX_TO_LABEL.items():
        result[f"mean_attention_{label}"] = class_sum[class_index] / max(
            class_count[class_index], 1
        )
    result.sort_values("mean_attention_all", ascending=False).to_csv(output_path, index=False)


def run_experiment(config: ExperimentConfig) -> Dict[str, object]:
    set_seed(config.seed)
    device = choose_device(config.device)

    project_root = Path(config.project_root)
    data_dir = project_root / "Data" / "cleaned_roi_gat"
    output_dir = project_root / "outputs" / config.model / f"seed{config.seed}"
    parameter_dir = project_root / "processed" / config.model / f"seed{config.seed}"
    common_graph_dir = project_root / "processed" / "gnn"
    output_dir.mkdir(parents=True, exist_ok=True)
    parameter_dir.mkdir(parents=True, exist_ok=True)

    bundle = load_roi_graph_data(data_dir, k_neighbors=config.k_neighbors)
    save_common_graph_artifacts(bundle, config, common_graph_dir)
    loaders = make_loaders(bundle, config.batch_size, config.num_workers)
    model = build_model(config, bundle).to(device)
    edge_index = (
        bundle.gat_edge_index if config.model == "gat" else bundle.edge_index
    ).to(device)

    train_y = bundle.y[bundle.splits == "train"].numpy()
    class_counts = np.bincount(train_y, minlength=bundle.num_classes)
    class_weights = len(train_y) / (bundle.num_classes * class_counts)
    criterion = nn.CrossEntropyLoss(
        weight=torch.tensor(class_weights, dtype=torch.float32, device=device)
    )
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay
    )

    history_rows: List[dict] = []
    best_macro_f1 = -np.inf
    best_epoch = -1
    epochs_without_improvement = 0
    checkpoint_path = parameter_dir / "best_model.pt"

    print(
        f"Model={config.model} device={device} samples={len(bundle.y)} "
        f"nodes={bundle.num_nodes} input_dim={bundle.input_dim} edges={edge_index.shape[1]}"
    )
    print(
        f"Training class counts={class_counts.tolist()} "
        f"weights={class_weights.round(4).tolist()}"
    )

    for epoch in range(1, config.epochs + 1):
        model.train()
        train_loss_total = 0.0
        for x, y, _ in loaders["train"]:
            x = x.to(device)
            y = y.to(device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(x, edge_index)
            loss = criterion(logits, y)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
            optimizer.step()
            train_loss_total += float(loss.item()) * len(y)

        train_loss = train_loss_total / len(loaders["train"].dataset)
        valid_loss, valid_metrics, _ = evaluate(
            model, loaders["valid"], edge_index, device, criterion
        )
        valid_macro_f1 = float(valid_metrics["macro_f1"])
        history_rows.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "valid_loss": valid_loss,
                "valid_accuracy": valid_metrics["accuracy"],
                "valid_balanced_accuracy": valid_metrics["balanced_accuracy"],
                "valid_macro_f1": valid_macro_f1,
                "valid_macro_ovr_roc_auc": valid_metrics["macro_ovr_roc_auc"],
            }
        )
        print(
            f"Epoch {epoch:03d} train_loss={train_loss:.4f} "
            f"valid_loss={valid_loss:.4f} valid_macro_f1={valid_macro_f1:.4f}"
        )

        if valid_macro_f1 > best_macro_f1 + 1e-6:
            best_macro_f1 = valid_macro_f1
            best_epoch = epoch
            epochs_without_improvement = 0
            torch.save(
                {
                    "model_state_dict": model.state_dict(),
                    "config": _serializable_config(config),
                    "input_dim": bundle.input_dim,
                    "num_nodes": bundle.num_nodes,
                },
                checkpoint_path,
            )
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= config.patience:
                print(f"Early stopping at epoch {epoch}; best epoch was {best_epoch}.")
                break

    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)
    model.load_state_dict(checkpoint["model_state_dict"])

    valid_loss, valid_metrics, valid_predictions = evaluate(
        model, loaders["valid"], edge_index, device, criterion
    )
    test_loss, test_metrics, test_predictions = evaluate(
        model, loaders["test"], edge_index, device, criterion
    )

    for predictions in (valid_predictions, test_predictions):
        predictions["RID"] = bundle.rids[predictions["row_index"].to_numpy()]
    valid_predictions.to_csv(output_dir / "valid_predictions.csv", index=False)
    test_predictions.to_csv(output_dir / "test_predictions.csv", index=False)

    history = pd.DataFrame(history_rows)
    history.to_csv(output_dir / "training_history.csv", index=False)
    plot_training_history(history, output_dir / "training_curves.png")

    confusion = np.asarray(test_metrics["confusion_matrix"])
    display = ConfusionMatrixDisplay(
        confusion_matrix=confusion, display_labels=["CN", "MCI", "AD"]
    )
    display.plot(cmap="Blues", values_format="d")
    plt.title(f"{config.model} test confusion matrix")
    plt.tight_layout()
    plt.savefig(output_dir / "test_confusion_matrix.png", dpi=180)
    plt.close()

    if config.model == "gat":
        export_gat_attention(
            model,
            loaders["test"],
            edge_index,
            bundle,
            device,
            output_dir / "test_attention_edges.csv",
        )

    summary: Dict[str, object] = {
        "model": config.model,
        "seed": config.seed,
        "device": str(device),
        "best_epoch": best_epoch,
        "best_valid_macro_f1": best_macro_f1,
        "valid_loss": valid_loss,
        "test_loss": test_loss,
        "valid_metrics": valid_metrics,
        "test_metrics": test_metrics,
        "class_counts_train": class_counts.tolist(),
        "class_weights": class_weights.tolist(),
        "num_nodes": bundle.num_nodes,
        "input_dim": bundle.input_dim,
        "directed_edges_used": int(edge_index.shape[1]),
        "output_dir": str(output_dir),
        "parameter_dir": str(parameter_dir),
    }
    with open(output_dir / "metrics.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)

    serializable = _serializable_config(config)
    with open(parameter_dir / "run_config.json", "w", encoding="utf-8") as handle:
        json.dump(serializable, handle, ensure_ascii=False, indent=2)
    with open(parameter_dir / "best_hyperparameters.json", "w", encoding="utf-8") as handle:
        json.dump(
            {
                **serializable,
                "best_epoch": best_epoch,
                "best_valid_macro_f1": best_macro_f1,
                "class_weights": class_weights.tolist(),
            },
            handle,
            ensure_ascii=False,
            indent=2,
        )

    print(json.dumps(test_metrics, ensure_ascii=False, indent=2))
    print(f"Results: {output_dir}")
    print(f"Model parameters/config: {parameter_dir}")
    return summary


def _serializable_config(config: ExperimentConfig) -> Dict[str, object]:
    result = asdict(config)
    result["project_root"] = str(result["project_root"])
    return result
