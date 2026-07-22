from __future__ import annotations

from typing import Optional, Tuple

import torch
from torch import nn
from torch.nn import functional as F


class SparseGATLayer(nn.Module):
    """Multi-head graph attention layer implemented with ordinary PyTorch."""

    def __init__(
        self,
        in_dim: int,
        out_dim_per_head: int,
        heads: int = 4,
        concat: bool = True,
        attention_dropout: float = 0.2,
        negative_slope: float = 0.2,
    ) -> None:
        super().__init__()
        self.out_dim_per_head = out_dim_per_head
        self.heads = heads
        self.concat = concat
        self.attention_dropout = attention_dropout
        self.negative_slope = negative_slope

        self.projection = nn.Linear(in_dim, heads * out_dim_per_head, bias=False)
        self.attention_source = nn.Parameter(torch.empty(heads, out_dim_per_head))
        self.attention_destination = nn.Parameter(torch.empty(heads, out_dim_per_head))
        output_dim = heads * out_dim_per_head if concat else out_dim_per_head
        self.bias = nn.Parameter(torch.zeros(output_dim))
        self.reset_parameters()

    @property
    def output_dim(self) -> int:
        return self.heads * self.out_dim_per_head if self.concat else self.out_dim_per_head

    def reset_parameters(self) -> None:
        nn.init.xavier_uniform_(self.projection.weight)
        nn.init.xavier_uniform_(self.attention_source)
        nn.init.xavier_uniform_(self.attention_destination)
        nn.init.zeros_(self.bias)

    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        return_attention: bool = False,
    ) -> Tuple[torch.Tensor, Optional[torch.Tensor]]:
        # x: [batch, nodes, features], directed edge source -> destination.
        source, destination = edge_index
        batch_size, num_nodes, _ = x.shape
        edge_count = source.numel()

        transformed = self.projection(x).view(
            batch_size, num_nodes, self.heads, self.out_dim_per_head
        )
        transformed = transformed.permute(0, 2, 1, 3)

        source_features = transformed[:, :, source, :]
        destination_features = transformed[:, :, destination, :]

        score = (
            source_features * self.attention_source.view(1, self.heads, 1, -1)
        ).sum(dim=-1)
        score = score + (
            destination_features
            * self.attention_destination.view(1, self.heads, 1, -1)
        ).sum(dim=-1)
        score = F.leaky_relu(score, negative_slope=self.negative_slope)

        # Stable softmax over incoming edges for each destination node.
        destination_index = destination.view(1, 1, edge_count).expand(
            batch_size, self.heads, edge_count
        )
        max_per_destination = torch.full(
            (batch_size, self.heads, num_nodes),
            -torch.inf,
            device=x.device,
            dtype=x.dtype,
        )
        max_per_destination.scatter_reduce_(
            2, destination_index, score, reduce="amax", include_self=True
        )
        stabilized = score - max_per_destination.gather(2, destination_index)
        exp_score = stabilized.exp()

        denominator = torch.zeros(
            batch_size, self.heads, num_nodes, device=x.device, dtype=x.dtype
        )
        denominator.scatter_add_(2, destination_index, exp_score)
        attention = exp_score / denominator.gather(2, destination_index).clamp_min(1e-12)
        dropped_attention = F.dropout(
            attention, p=self.attention_dropout, training=self.training
        )

        messages = dropped_attention.unsqueeze(-1) * source_features
        output = torch.zeros(
            batch_size,
            self.heads,
            num_nodes,
            self.out_dim_per_head,
            device=x.device,
            dtype=x.dtype,
        )
        destination_index_4d = destination.view(1, 1, edge_count, 1).expand(
            batch_size, self.heads, edge_count, self.out_dim_per_head
        )
        output.scatter_add_(2, destination_index_4d, messages)

        if self.concat:
            output = output.permute(0, 2, 1, 3).reshape(
                batch_size, num_nodes, self.heads * self.out_dim_per_head
            )
        else:
            output = output.mean(dim=1)
        output = output + self.bias
        return output, attention if return_attention else None


class GATClassifier(nn.Module):
    def __init__(
        self,
        input_dim: int,
        num_classes: int = 3,
        heads: int = 4,
        head_dim: int = 16,
        dropout: float = 0.4,
        attention_dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.gat1 = SparseGATLayer(
            input_dim,
            out_dim_per_head=head_dim,
            heads=heads,
            concat=True,
            attention_dropout=attention_dropout,
        )
        self.norm1 = nn.LayerNorm(self.gat1.output_dim)
        self.gat2 = SparseGATLayer(
            self.gat1.output_dim,
            out_dim_per_head=head_dim,
            heads=heads,
            concat=True,
            attention_dropout=attention_dropout,
        )
        self.norm2 = nn.LayerNorm(self.gat2.output_dim)
        self.dropout = dropout
        hidden_dim = self.gat2.output_dim
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.ELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(
        self,
        x: torch.Tensor,
        edge_index: torch.Tensor,
        return_attention: bool = False,
    ):
        x, _ = self.gat1(x, edge_index, return_attention=False)
        x = self.norm1(x)
        x = F.elu(x)
        x = F.dropout(x, p=self.dropout, training=self.training)

        x, attention = self.gat2(x, edge_index, return_attention=return_attention)
        x = self.norm2(x)
        x = F.elu(x)

        graph_mean = x.mean(dim=1)
        graph_max = x.max(dim=1).values
        logits = self.classifier(torch.cat([graph_mean, graph_max], dim=-1))
        if return_attention:
            return logits, attention
        return logits
