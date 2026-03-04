"""Backbone + Head を組み合わせた検出器モデル。"""
from __future__ import annotations

import torch.nn as nn
from torch import Tensor

from ..config import Config
from .backbone import build_backbone, ViT
from .head import build_detection_head
from .head.bbox_head import DetectionLoss, DetectionOutput


class Detector(nn.Module):
    """Backbone + Detection Head を束ねた検出器。"""

    def __init__(self, config: Config) -> None:
        super().__init__()
        self.config = config
        self.image_size = tuple(config.dataset.image_size)  # (H, W)

        self.backbone = build_backbone(config.model)

        # ViT の場合は特徴マップサイズを Head に渡す
        vit_fmap_size = None
        if isinstance(self.backbone, ViT):
            vit_fmap_size = self.backbone.feature_map_size

        self.head = build_detection_head(
            config.model,
            in_channels=self.backbone.out_channels,
            vit_feature_map_size=vit_fmap_size,
        )

    def forward_train(self, images: Tensor, targets: list[dict]) -> DetectionLoss:
        features = self.backbone(images)
        return self.head.forward_train(features, targets, self.image_size)

    def forward_eval(self, images: Tensor) -> list[DetectionOutput]:
        features = self.backbone(images)
        return self.head.forward_eval(features, self.image_size)


def build_detector(config: Config) -> Detector:
    return Detector(config)
