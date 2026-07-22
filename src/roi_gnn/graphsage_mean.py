from __future__ import annotations

import torch
from torch import nn
from torch.nn import functional as F


class MeanSAGELayer(nn.Module):
    """GraphSAGE layer using an unweighted mean of neighboring node features."""

    def __init__(self, in_dim: int, out_dim: int) -> None:
        super().__init__()
        self.linear = nn.Linear(in_dim * 2, out_dim)

    def forward(self, x: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        # x: [batch, nodes, features], directed edge source -> destination.
        source, destination = edge_index
        batch_size, num_nodes, feature_dim = x.shape

        messages = x[:, source, :]
        aggregated = torch.zeros(
            batch_size, num_nodes, feature_dim, device=x.device, dtype=x.dtype
        )
        scatter_index = destination.view(1, -1, 1).expand(batch_size, -1, feature_dim)
        aggregated.scatter_add_(1, scatter_index, messages)

        degree = torch.zeros(num_nodes, device=x.device, dtype=x.dtype)
        degree.scatter_add_(0, destination, torch.ones_like(destination, dtype=x.dtype))
        neighbor_mean = aggregated / degree.clamp_min(1.0).view(1, num_nodes, 1)

        return self.linear(torch.cat([x, neighbor_mean], dim=-1))


class GraphSAGEMeanClassifier(nn.Module):
    def __init__(
        self,
        input_dim: int,
        num_classes: int = 3,
        hidden_dim: int = 64,
        dropout: float = 0.4,
    ) -> None:
        super().__init__()
        self.layer1 = MeanSAGELayer(input_dim, hidden_dim)
        self.norm1 = nn.LayerNorm(hidden_dim)
        self.layer2 = MeanSAGELayer(hidden_dim, hidden_dim)
        self.norm2 = nn.LayerNorm(hidden_dim)
        self.dropout = dropout
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(self, x: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        x = self.layer1(x, edge_index)
        x = self.norm1(x)
        x = F.relu(x)
        x = F.dropout(x, p=self.dropout, training=self.training)

        x = self.layer2(x, edge_index)
        x = self.norm2(x)
        x = F.relu(x)

        graph_mean = x.mean(dim=1)
        graph_max = x.max(dim=1).values
        return self.classifier(torch.cat([graph_mean, graph_max], dim=-1))
