from __future__ import annotations

import torch.nn as nn

from ...config import ModelConfig
from .vit import ViT
from .resnet import ResNet


def build_backbone(config: ModelConfig) -> nn.Module:
    """config.backbone の値に応じて Backbone インスタンスを返す。"""
    if config.backbone == "vit":
        c = config.vit
        return ViT(
            image_size=c.image_size,
            patch_size=c.patch_size,
            num_layers=c.num_layers,
            num_heads=c.num_heads,
            hidden_dim=c.hidden_dim,
            mlp_dim=c.mlp_dim,
            dropout=c.dropout,
        )
    elif config.backbone == "resnet":
        c = config.resnet
        return ResNet(variant=c.variant, layers=c.layers)
    else:
        raise ValueError(f"Unknown backbone: '{config.backbone}'")
