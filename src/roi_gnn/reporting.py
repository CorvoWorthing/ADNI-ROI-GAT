from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import json
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import Image, Markdown, display
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    balanced_accuracy_score,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    recall_score,
)

from .data import load_roi_graph_data
from .training import ExperimentConfig, build_model


def standardize_existing_results(
    project_root: str | Path,
    config: ExperimentConfig,
    display_seed: int | None = None,
) -> pd.DataFrame:
    """Create and display the eight standardized outputs from existing runs.

    This function does not retrain the model. It reads each existing
    ``outputs/<model>/seed*/test_predictions.csv`` and ``training_history.csv``.
    """
    project_root = Path(project_root).resolve()
    model_name = config.model
    model_output_root = project_root / "outputs" / model_name
    data_dir = project_root / "Data" / "cleaned_roi_gat"

    bundle = load_roi_graph_data(data_dir, k_neighbors=config.k_neighbors)
    model = build_model(config, bundle)
    total_parameters = sum(parameter.numel() for parameter in model.parameters())
    trainable_parameters = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )

    config_dict: dict[str, Any] = asdict(config)
    config_dict["project_root"] = str(config_dict["project_root"])

    seed_directories = sorted(
        [path for path in model_output_root.glob("seed*") if path.is_dir()],
        key=lambda path: int(path.name.replace("seed", "")),
    )
    if not seed_directories:
        raise FileNotFoundError(
            f"No seed result folders were found in: {model_output_root}"
        )

    all_seed_rows: list[dict[str, Any]] = []

    for seed_dir in seed_directories:
        prediction_path = seed_dir / "test_predictions.csv"
        history_path = seed_dir / "training_history.csv"
        if not prediction_path.exists() or not history_path.exists():
            print(f"Skipped {seed_dir.name}: missing predictions or training history")
            continue

        predictions = pd.read_csv(prediction_path)
        y_true = predictions["true_index"].to_numpy()
        y_pred = predictions["predicted_index"].to_numpy()

        test_accuracy = float(accuracy_score(y_true, y_pred))
        macro_accuracy = float(balanced_accuracy_score(y_true, y_pred))
        macro_f1 = float(
            f1_score(y_true, y_pred, average="macro", zero_division=0)
        )
        macro_recall = float(
            recall_score(y_true, y_pred, average="macro", zero_division=0)
        )
        kappa = float(cohen_kappa_score(y_true, y_pred))
        class_recalls = recall_score(
            y_true,
            y_pred,
            labels=[0, 1, 2],
            average=None,
            zero_division=0,
        )

        _save_learning_curve(history_path, seed_dir)
        matrix = _save_confusion_matrix(y_true, y_pred, model_name, seed_dir)

        experiment_summary = pd.DataFrame(
            {
                "indicator": [
                    "Learning convergence curve",
                    "Confusion matrix",
                    "Macro Accuracy",
                    "Test Accuracy",
                    "Macro-F1",
                    "Recall (Macro)",
                    "Cohen's Kappa",
                    "Parameters (Trainable)",
                ],
                "test_value_or_file": [
                    "learning_convergence_curve.png",
                    "confusion_matrix.png",
                    macro_accuracy,
                    test_accuracy,
                    macro_f1,
                    macro_recall,
                    kappa,
                    trainable_parameters,
                ],
            }
        )
        experiment_summary.to_csv(
            seed_dir / "experiment_summary.csv", index=False
        )

        pd.DataFrame(
            {
                "class": ["CN", "MCI", "AD"],
                "recall": class_recalls,
            }
        ).to_csv(seed_dir / "test_class_recall.csv", index=False)

        with open(
            seed_dir / "model_parameters.json", "w", encoding="utf-8"
        ) as file:
            json.dump(
                {
                    "model": model_name,
                    "seed": int(seed_dir.name.replace("seed", "")),
                    "total_parameters": total_parameters,
                    "trainable_parameters": trainable_parameters,
                    "hyperparameters": config_dict,
                },
                file,
                ensure_ascii=False,
                indent=2,
            )

        all_seed_rows.append(
            {
                "seed": int(seed_dir.name.replace("seed", "")),
                "macro_accuracy": macro_accuracy,
                "test_accuracy": test_accuracy,
                "macro_f1": macro_f1,
                "macro_recall": macro_recall,
                "cohen_kappa": kappa,
                "recall_CN": float(class_recalls[0]),
                "recall_MCI": float(class_recalls[1]),
                "recall_AD": float(class_recalls[2]),
                "trainable_parameters": trainable_parameters,
                "confusion_matrix": matrix.tolist(),
            }
        )

    all_seed_summary = pd.DataFrame(all_seed_rows).sort_values("seed")
    all_seed_summary.to_csv(
        model_output_root / "all_seeds_summary.csv", index=False
    )

    display(Markdown(f"## {model_name}: standardized results for all seeds"))
    display(all_seed_summary.drop(columns=["confusion_matrix"]))

    selected_seed = config.seed if display_seed is None else display_seed
    selected_dir = model_output_root / f"seed{selected_seed}"
    if selected_dir.exists() and (selected_dir / "experiment_summary.csv").exists():
        display(Markdown(f"## Eight required outputs: seed {selected_seed}"))
        display(pd.read_csv(selected_dir / "experiment_summary.csv"))

        display(Markdown("### Recall by class"))
        display(pd.read_csv(selected_dir / "test_class_recall.csv"))

        display(Markdown("### Learning convergence curve"))
        display(
            Image(filename=str(selected_dir / "learning_convergence_curve.png"))
        )

        display(Markdown("### Confusion matrix"))
        display(Image(filename=str(selected_dir / "confusion_matrix.png")))

    print("Saved to:", model_output_root)
    print(
        "Macro Accuracy is defined as balanced accuracy, so it equals Macro Recall "
        "for this multiclass task. Per-class recalls are saved separately."
    )
    return all_seed_summary


def _save_learning_curve(history_path: Path, seed_dir: Path) -> None:
    history = pd.read_csv(history_path)
    figure, axes = plt.subplots(1, 2, figsize=(11, 4))

    axes[0].plot(history["epoch"], history["train_loss"], label="Train loss")
    axes[0].plot(
        history["epoch"], history["valid_loss"], label="Validation loss"
    )
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].set_title("Learning convergence curve")
    axes[0].legend()

    axes[1].plot(
        history["epoch"],
        history["valid_macro_f1"],
        label="Validation Macro-F1",
    )
    if "valid_balanced_accuracy" in history.columns:
        axes[1].plot(
            history["epoch"],
            history["valid_balanced_accuracy"],
            label="Validation Macro Accuracy",
        )
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Score")
    axes[1].set_title("Validation metrics")
    axes[1].legend()

    figure.tight_layout()
    figure.savefig(seed_dir / "learning_convergence_curve.png", dpi=180)
    plt.close(figure)


def _save_confusion_matrix(
    y_true,
    y_pred,
    model_name: str,
    seed_dir: Path,
):
    matrix = confusion_matrix(y_true, y_pred, labels=[0, 1, 2])
    pd.DataFrame(
        matrix,
        index=["true_CN", "true_MCI", "true_AD"],
        columns=["pred_CN", "pred_MCI", "pred_AD"],
    ).to_csv(seed_dir / "confusion_matrix.csv")

    matrix_display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=["CN", "MCI", "AD"],
    )
    matrix_display.plot(cmap="Blues", values_format="d")
    plt.title(f"{model_name} test confusion matrix - {seed_dir.name}")
    plt.tight_layout()
    plt.savefig(seed_dir / "confusion_matrix.png", dpi=180)
    plt.close()
    return matrix
