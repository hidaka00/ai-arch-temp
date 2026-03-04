"""ResNet 自前実装。
外部の torchvision は使わない。He et al. 2015 に準拠。
resnet18/34: BasicBlock、resnet50/101: Bottleneck。
"""
from __future__ import annotations

import torch.nn as nn
from torch import Tensor


class BasicBlock(nn.Module):
    expansion = 1

    def __init__(self, in_channels: int, out_channels: int, stride: int = 1) -> None:
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, out_channels, 3, stride=stride, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(out_channels)
        self.conv2 = nn.Conv2d(out_channels, out_channels, 3, stride=1, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(out_channels)
        self.relu = nn.ReLU(inplace=True)

        self.downsample: nn.Module | None = None
        if stride != 1 or in_channels != out_channels:
            self.downsample = nn.Sequential(
                nn.Conv2d(in_channels, out_channels, 1, stride=stride, bias=False),
                nn.BatchNorm2d(out_channels),
            )

    def forward(self, x: Tensor) -> Tensor:
        identity = x
        out = self.relu(self.bn1(self.conv1(x)))
        out = self.bn2(self.conv2(out))
        if self.downsample is not None:
            identity = self.downsample(x)
        return self.relu(out + identity)


class Bottleneck(nn.Module):
    expansion = 4

    def __init__(self, in_channels: int, mid_channels: int, stride: int = 1) -> None:
        super().__init__()
        out_channels = mid_channels * self.expansion
        self.conv1 = nn.Conv2d(in_channels, mid_channels, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(mid_channels)
        self.conv2 = nn.Conv2d(mid_channels, mid_channels, 3, stride=stride, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(mid_channels)
        self.conv3 = nn.Conv2d(mid_channels, out_channels, 1, bias=False)
        self.bn3 = nn.BatchNorm2d(out_channels)
        self.relu = nn.ReLU(inplace=True)

        self.downsample: nn.Module | None = None
        if stride != 1 or in_channels != out_channels:
            self.downsample = nn.Sequential(
                nn.Conv2d(in_channels, out_channels, 1, stride=stride, bias=False),
                nn.BatchNorm2d(out_channels),
            )

    def forward(self, x: Tensor) -> Tensor:
        identity = x
        out = self.relu(self.bn1(self.conv1(x)))
        out = self.relu(self.bn2(self.conv2(out)))
        out = self.bn3(self.conv3(out))
        if self.downsample is not None:
            identity = self.downsample(x)
        return self.relu(out + identity)


def _make_layer(
    block_cls,
    in_channels: int,
    mid_channels: int,
    num_blocks: int,
    stride: int,
) -> tuple[nn.Sequential, int]:
    """ステージを構築し (layer, out_channels) を返す。"""
    layers = []
    if block_cls is BasicBlock:
        out_channels = mid_channels
        layers.append(block_cls(in_channels, out_channels, stride=stride))
        for _ in range(1, num_blocks):
            layers.append(block_cls(out_channels, out_channels))
    else:  # Bottleneck
        out_channels = mid_channels * Bottleneck.expansion
        layers.append(block_cls(in_channels, mid_channels, stride=stride))
        for _ in range(1, num_blocks):
            layers.append(block_cls(out_channels, mid_channels))
    return nn.Sequential(*layers), out_channels


class ResNet(nn.Module):
    """ResNet バックボーン。
    出力: [B, C_out, H//32, W//32]
    out_channels プロパティで Detection Head が使用するチャネル数を取得できる。
    """

    _CONFIGS: dict[str, tuple[type, list[int], list[int]]] = {
        # variant: (block_cls, default_layers, mid_channels_per_stage)
        "resnet18":  (BasicBlock,  [2, 2, 2, 2],  [64, 128, 256, 512]),
        "resnet34":  (BasicBlock,  [3, 4, 6, 3],  [64, 128, 256, 512]),
        "resnet50":  (Bottleneck,  [3, 4, 6, 3],  [64, 128, 256, 512]),
        "resnet101": (Bottleneck,  [3, 4, 23, 3], [64, 128, 256, 512]),
    }

    def __init__(self, variant: str = "resnet50", layers: list[int] | None = None) -> None:
        super().__init__()
        if variant not in self._CONFIGS:
            raise ValueError(f"Unknown ResNet variant: {variant}")
        block_cls, default_layers, mid_ch = self._CONFIGS[variant]
        num_blocks = layers if layers is not None else default_layers

        # Stem
        self.stem = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3, bias=False),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=3, stride=2, padding=1),
        )

        # Stages
        in_ch = 64
        self.layer1, in_ch = _make_layer(block_cls, in_ch, mid_ch[0], num_blocks[0], stride=1)
        self.layer2, in_ch = _make_layer(block_cls, in_ch, mid_ch[1], num_blocks[1], stride=2)
        self.layer3, in_ch = _make_layer(block_cls, in_ch, mid_ch[2], num_blocks[2], stride=2)
        self.layer4, in_ch = _make_layer(block_cls, in_ch, mid_ch[3], num_blocks[3], stride=2)
        self._out_channels = in_ch

        # Weight init
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, mode="fan_out", nonlinearity="relu")
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.ones_(m.weight)
                nn.init.zeros_(m.bias)

    @property
    def out_channels(self) -> int:
        return self._out_channels

    def forward(self, x: Tensor) -> Tensor:
        # x: [B, 3, H, W] → [B, C_out, H//32, W//32]
        x = self.stem(x)
        x = self.layer1(x)
        x = self.layer2(x)
        x = self.layer3(x)
        x = self.layer4(x)
        return x
