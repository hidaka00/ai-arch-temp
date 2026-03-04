"""Vision Transformer (ViT) 自前実装。
外部の torchvision / timm は使わない。論文 "An Image is Worth 16x16 Words" に準拠。
"""
from __future__ import annotations

import math
import torch
import torch.nn as nn
from torch import Tensor


class PatchEmbedding(nn.Module):
    """画像をパッチに分割し線形投影する。"""

    def __init__(self, image_size: int, patch_size: int, in_channels: int, hidden_dim: int) -> None:
        super().__init__()
        assert image_size % patch_size == 0, "image_size must be divisible by patch_size"
        self.num_patches = (image_size // patch_size) ** 2
        self.proj = nn.Conv2d(in_channels, hidden_dim, kernel_size=patch_size, stride=patch_size)

    def forward(self, x: Tensor) -> Tensor:
        # x: [B, C, H, W] → [B, N, D]
        x = self.proj(x)          # [B, D, H/p, W/p]
        x = x.flatten(2)          # [B, D, N]
        x = x.transpose(1, 2)    # [B, N, D]
        return x


class MultiHeadSelfAttention(nn.Module):
    def __init__(self, hidden_dim: int, num_heads: int, dropout: float = 0.0) -> None:
        super().__init__()
        assert hidden_dim % num_heads == 0
        self.num_heads = num_heads
        self.head_dim = hidden_dim // num_heads
        self.scale = self.head_dim ** -0.5

        self.qkv = nn.Linear(hidden_dim, hidden_dim * 3)
        self.proj = nn.Linear(hidden_dim, hidden_dim)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x: Tensor) -> Tensor:
        B, N, D = x.shape
        qkv = self.qkv(x).reshape(B, N, 3, self.num_heads, self.head_dim)
        qkv = qkv.permute(2, 0, 3, 1, 4)   # [3, B, heads, N, head_dim]
        q, k, v = qkv.unbind(0)

        attn = (q @ k.transpose(-2, -1)) * self.scale  # [B, heads, N, N]
        attn = attn.softmax(dim=-1)
        attn = self.dropout(attn)

        x = (attn @ v).transpose(1, 2).reshape(B, N, D)
        x = self.proj(x)
        return x


class MLP(nn.Module):
    def __init__(self, hidden_dim: int, mlp_dim: int, dropout: float = 0.0) -> None:
        super().__init__()
        self.fc1 = nn.Linear(hidden_dim, mlp_dim)
        self.act = nn.GELU()
        self.fc2 = nn.Linear(mlp_dim, hidden_dim)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x: Tensor) -> Tensor:
        return self.fc2(self.dropout(self.act(self.fc1(x))))


class TransformerBlock(nn.Module):
    def __init__(self, hidden_dim: int, num_heads: int, mlp_dim: int, dropout: float = 0.0) -> None:
        super().__init__()
        self.norm1 = nn.LayerNorm(hidden_dim)
        self.attn = MultiHeadSelfAttention(hidden_dim, num_heads, dropout)
        self.norm2 = nn.LayerNorm(hidden_dim)
        self.mlp = MLP(hidden_dim, mlp_dim, dropout)

    def forward(self, x: Tensor) -> Tensor:
        x = x + self.attn(self.norm1(x))
        x = x + self.mlp(self.norm2(x))
        return x


class ViT(nn.Module):
    """Vision Transformer バックボーン。
    出力: [B, N, hidden_dim]  (N = num_patches)
    out_channels プロパティで Detection Head が使用する次元数を取得できる。
    """

    def __init__(
        self,
        image_size: int = 640,
        patch_size: int = 16,
        num_layers: int = 12,
        num_heads: int = 8,
        hidden_dim: int = 768,
        mlp_dim: int = 3072,
        dropout: float = 0.0,
    ) -> None:
        super().__init__()
        self.patch_size = patch_size
        self.hidden_dim = hidden_dim
        self.image_size = image_size

        self.patch_embed = PatchEmbedding(image_size, patch_size, 3, hidden_dim)
        num_patches = self.patch_embed.num_patches

        # 学習可能な位置エンコーディング（CLS token なし、patch token のみ）
        self.pos_embed = nn.Parameter(torch.zeros(1, num_patches, hidden_dim))
        nn.init.trunc_normal_(self.pos_embed, std=0.02)

        self.dropout = nn.Dropout(dropout)
        self.blocks = nn.Sequential(*[
            TransformerBlock(hidden_dim, num_heads, mlp_dim, dropout)
            for _ in range(num_layers)
        ])
        self.norm = nn.LayerNorm(hidden_dim)

    @property
    def out_channels(self) -> int:
        return self.hidden_dim

    @property
    def feature_map_size(self) -> int:
        return self.image_size // self.patch_size

    def forward(self, x: Tensor) -> Tensor:
        # x: [B, 3, H, W]
        x = self.patch_embed(x)          # [B, N, D]
        x = x + self.pos_embed
        x = self.dropout(x)
        x = self.blocks(x)
        x = self.norm(x)
        return x                          # [B, N, D]
