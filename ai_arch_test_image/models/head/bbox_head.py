"""Anchor-free BBox Detection Head (FCOS スタイル)。
各特徴マップ位置で (l, t, r, b) = GT BBox の左・上・右・下辺までの距離を予測する。
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch import Tensor

from .nms import nms


@dataclass
class DetectionOutput:
    boxes: Tensor   # [N, 4] (x1,y1,x2,y2) ピクセル座標
    scores: Tensor  # [N]
    labels: Tensor  # [N] int64


@dataclass
class DetectionLoss:
    total_loss: Tensor
    cls_loss: Tensor
    bbox_loss: Tensor


class AnchorFreeBBoxHead(nn.Module):
    """Anchor-free Detection Head。
    ViT 出力 [B,N,D] は内部で [B,D,H',W'] に reshape してから処理する。
    ResNet 出力 [B,C,H,W] はそのまま処理する。
    """

    def __init__(
        self,
        in_channels: int,
        num_classes: int = 80,
        num_convs: int = 4,
        feat_channels: int = 256,
        nms_threshold: float = 0.5,
        score_threshold: float = 0.05,
        # ViT 使用時に reshape に必要
        vit_feature_map_size: int | None = None,
    ) -> None:
        super().__init__()
        self.num_classes = num_classes
        self.nms_threshold = nms_threshold
        self.score_threshold = score_threshold
        self.vit_feature_map_size = vit_feature_map_size  # H' = W' = image_size / patch_size

        # 特徴次元を統一する投影層
        self.input_proj = nn.Conv2d(in_channels, feat_channels, 1)

        # 分類 / 回帰 共有 conv スタック
        cls_convs: list[nn.Module] = []
        reg_convs: list[nn.Module] = []
        for _ in range(num_convs):
            cls_convs += [nn.Conv2d(feat_channels, feat_channels, 3, padding=1), nn.ReLU(inplace=True)]
            reg_convs += [nn.Conv2d(feat_channels, feat_channels, 3, padding=1), nn.ReLU(inplace=True)]
        self.cls_convs = nn.Sequential(*cls_convs)
        self.reg_convs = nn.Sequential(*reg_convs)

        # 出力層
        self.cls_out = nn.Conv2d(feat_channels, num_classes, 1)
        self.reg_out = nn.Conv2d(feat_channels, 4, 1)  # (l, t, r, b)

        self._init_weights()

    def _init_weights(self) -> None:
        prior_prob = 0.01
        bias_init = -math.log((1 - prior_prob) / prior_prob)
        nn.init.constant_(self.cls_out.bias, bias_init)
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.normal_(m.weight, 0, 0.01)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)

    def _reshape_vit(self, x: Tensor) -> Tensor:
        """ViT 出力 [B,N,D] → [B,D,H',W'] に reshape する。"""
        B, N, D = x.shape
        H = W = self.vit_feature_map_size
        assert H * W == N, f"Expected N={H*W}, got N={N}"
        return x.transpose(1, 2).reshape(B, D, H, W)

    def _extract_features(self, features: Tensor) -> Tensor:
        """Backbone 出力を [B, feat_channels, H, W] に変換する。"""
        if features.dim() == 3:
            features = self._reshape_vit(features)
        feat = self.input_proj(features)
        cls_feat = self.cls_convs(feat)
        reg_feat = self.reg_convs(feat)
        return cls_feat, reg_feat

    def forward_train(
        self,
        features: Tensor,
        targets: list[dict],
        image_size: tuple[int, int],
    ) -> DetectionLoss:
        """学習時: 損失を計算して返す。
        Args:
            features: Backbone 出力 [B,N,D] or [B,C,H,W]
            targets: [{"boxes": [N,4], "labels": [N]}]
            image_size: (H, W) 入力画像サイズ
        """
        cls_feat, reg_feat = self._extract_features(features)
        cls_logits = self.cls_out(cls_feat)   # [B, num_classes, H, W]
        bbox_pred  = self.reg_out(reg_feat)   # [B, 4, H, W]
        bbox_pred  = F.relu(bbox_pred)        # l,t,r,b ≥ 0

        B, _, fH, fW = cls_logits.shape
        stride_h = image_size[0] / fH
        stride_w = image_size[1] / fW

        cls_loss_total = cls_logits.new_tensor(0.0)
        bbox_loss_total = cls_logits.new_tensor(0.0)
        num_pos = 0

        for b in range(B):
            gt_boxes  = targets[b]["boxes"].to(cls_logits.device)   # [M, 4]
            gt_labels = targets[b]["labels"].to(cls_logits.device)  # [M]

            # 各位置のアンカー点座標 (center of cell)
            ys = (torch.arange(fH, device=cls_logits.device).float() + 0.5) * stride_h
            xs = (torch.arange(fW, device=cls_logits.device).float() + 0.5) * stride_w
            grid_y, grid_x = torch.meshgrid(ys, xs, indexing="ij")
            pts = torch.stack([grid_x, grid_y], dim=-1).reshape(-1, 2)  # [fH*fW, 2]

            if gt_boxes.numel() == 0:
                # positive なし → 分類損失のみ (全 negative)
                tgt_cls = torch.zeros(fH * fW, self.num_classes, device=cls_logits.device)
                pred_cls = cls_logits[b].permute(1, 2, 0).reshape(-1, self.num_classes)
                cls_loss_total = cls_loss_total + F.binary_cross_entropy_with_logits(
                    pred_cls, tgt_cls, reduction="mean"
                )
                continue

            # positive assignment: GT BBox 内にある位置を positive とする
            px, py = pts[:, 0], pts[:, 1]
            # pts: [P, 2], gt_boxes: [M, 4]
            inside = (
                (px[:, None] >= gt_boxes[None, :, 0]) &
                (px[:, None] <= gt_boxes[None, :, 2]) &
                (py[:, None] >= gt_boxes[None, :, 1]) &
                (py[:, None] <= gt_boxes[None, :, 3])
            )  # [P, M]

            # 各位置に最小面積 GT を割り当て
            areas = (gt_boxes[:, 2] - gt_boxes[:, 0]) * (gt_boxes[:, 3] - gt_boxes[:, 1])
            areas_for_assign = areas[None].expand(pts.shape[0], -1).clone()
            areas_for_assign[~inside] = float("inf")
            min_area_idx = areas_for_assign.argmin(dim=1)   # [P]
            is_pos = areas_for_assign[torch.arange(pts.shape[0]), min_area_idx] < float("inf")  # [P]

            # 分類ターゲット
            tgt_cls = torch.zeros(fH * fW, self.num_classes, device=cls_logits.device)
            if is_pos.any():
                pos_labels = gt_labels[min_area_idx[is_pos]]
                tgt_cls[is_pos, pos_labels] = 1.0

            pred_cls = cls_logits[b].permute(1, 2, 0).reshape(-1, self.num_classes)
            cls_loss_total = cls_loss_total + F.binary_cross_entropy_with_logits(
                pred_cls, tgt_cls, reduction="mean"
            )

            # 回帰損失（positive のみ）
            if is_pos.any():
                pred_ltrb = bbox_pred[b].permute(1, 2, 0).reshape(-1, 4)[is_pos]  # [P_pos, 4]
                pos_pts = pts[is_pos]                                               # [P_pos, 2]
                assigned_gt = gt_boxes[min_area_idx[is_pos]]                        # [P_pos, 4]

                # GT → l,t,r,b エンコード
                tgt_ltrb = torch.stack([
                    pos_pts[:, 0] - assigned_gt[:, 0],  # l
                    pos_pts[:, 1] - assigned_gt[:, 1],  # t
                    assigned_gt[:, 2] - pos_pts[:, 0],  # r
                    assigned_gt[:, 3] - pos_pts[:, 1],  # b
                ], dim=1)
                tgt_ltrb = tgt_ltrb.clamp(min=0)

                bbox_loss_total = bbox_loss_total + F.smooth_l1_loss(pred_ltrb, tgt_ltrb)
                num_pos += is_pos.sum().item()

        total = cls_loss_total + bbox_loss_total
        return DetectionLoss(
            total_loss=total,
            cls_loss=cls_loss_total,
            bbox_loss=bbox_loss_total,
        )

    @torch.no_grad()
    def forward_eval(
        self,
        features: Tensor,
        image_size: tuple[int, int],
    ) -> list[DetectionOutput]:
        """推論時: NMS 適用済み予測リストを返す。"""
        cls_feat, reg_feat = self._extract_features(features)
        cls_logits = self.cls_out(cls_feat)   # [B, num_classes, H, W]
        bbox_pred  = self.reg_out(reg_feat)   # [B, 4, H, W]
        bbox_pred  = F.relu(bbox_pred)

        B, _, fH, fW = cls_logits.shape
        stride_h = image_size[0] / fH
        stride_w = image_size[1] / fW

        ys = (torch.arange(fH, device=cls_logits.device).float() + 0.5) * stride_h
        xs = (torch.arange(fW, device=cls_logits.device).float() + 0.5) * stride_w
        grid_y, grid_x = torch.meshgrid(ys, xs, indexing="ij")
        pts = torch.stack([grid_x, grid_y], dim=-1).reshape(-1, 2)  # [fH*fW, 2]

        results: list[DetectionOutput] = []
        for b in range(B):
            cls_prob = cls_logits[b].permute(1, 2, 0).reshape(-1, self.num_classes).sigmoid()
            ltrb = bbox_pred[b].permute(1, 2, 0).reshape(-1, 4)

            # l,t,r,b → x1,y1,x2,y2
            x1 = (pts[:, 0] - ltrb[:, 0]).clamp(min=0)
            y1 = (pts[:, 1] - ltrb[:, 1]).clamp(min=0)
            x2 = (pts[:, 0] + ltrb[:, 2]).clamp(max=image_size[1])
            y2 = (pts[:, 1] + ltrb[:, 3]).clamp(max=image_size[0])
            boxes_all = torch.stack([x1, y1, x2, y2], dim=1)

            scores_all, labels_all = cls_prob.max(dim=1)

            # スコア閾値フィルタ
            mask = scores_all >= self.score_threshold
            if not mask.any():
                results.append(DetectionOutput(
                    boxes=torch.zeros(0, 4),
                    scores=torch.zeros(0),
                    labels=torch.zeros(0, dtype=torch.long),
                ))
                continue

            boxes_f  = boxes_all[mask]
            scores_f = scores_all[mask]
            labels_f = labels_all[mask]

            # クラスごとに NMS
            keep_indices: list[int] = []
            for cls_id in labels_f.unique():
                cls_mask = labels_f == cls_id
                keep = nms(boxes_f[cls_mask], scores_f[cls_mask], self.nms_threshold)
                idx = cls_mask.nonzero(as_tuple=False).squeeze(1)[keep]
                keep_indices.append(idx)

            if keep_indices:
                keep_idx = torch.cat(keep_indices)
                results.append(DetectionOutput(
                    boxes=boxes_f[keep_idx],
                    scores=scores_f[keep_idx],
                    labels=labels_f[keep_idx],
                ))
            else:
                results.append(DetectionOutput(
                    boxes=torch.zeros(0, 4),
                    scores=torch.zeros(0),
                    labels=torch.zeros(0, dtype=torch.long),
                ))

        return results


def build_detection_head(
    config,
    in_channels: int,
    vit_feature_map_size: int | None = None,
) -> AnchorFreeBBoxHead:
    """config.detection_head.type に応じて Head を返す。"""
    hc = config.detection_head
    if hc.type != "simple_bbox":
        raise ValueError(f"Unknown detection head type: '{hc.type}'")
    return AnchorFreeBBoxHead(
        in_channels=in_channels,
        num_classes=hc.num_classes,
        vit_feature_map_size=vit_feature_map_size,
    )
