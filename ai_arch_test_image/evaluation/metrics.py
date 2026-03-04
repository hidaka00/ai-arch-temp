"""mAP 計算（COCO 基準）の自前実装。外部ライブラリ不使用。"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class APResult:
    map_50_95: float
    map_50: float
    map_75: float


def compute_iou_np(box1: list[float], box2: list[float]) -> float:
    """2 つの BBox の IoU を計算する。box: [x1, y1, x2, y2]"""
    ix1 = max(box1[0], box2[0])
    iy1 = max(box1[1], box2[1])
    ix2 = min(box1[2], box2[2])
    iy2 = min(box1[3], box2[3])
    inter_w = max(0.0, ix2 - ix1)
    inter_h = max(0.0, iy2 - iy1)
    inter = inter_w * inter_h
    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area1 + area2 - inter
    return inter / (union + 1e-6)


def _voc_ap(rec: np.ndarray, prec: np.ndarray) -> float:
    """COCO 方式の 101 点補間 AP を計算する。"""
    ap = 0.0
    for t in np.linspace(0, 1, 101):
        p = prec[rec >= t]
        ap += p.max() if p.size > 0 else 0.0
    return ap / 101.0


def compute_ap_single(
    predictions: list[dict],
    ground_truths: list[dict],
    class_id: int,
    iou_threshold: float,
) -> float:
    """単一クラス・単一 IoU 閾値の AP を計算する。
    predictions: [{"image_id", "box":[x1,y1,x2,y2], "score", "label"}]
    ground_truths: [{"image_id", "box":[x1,y1,x2,y2], "label"}]
    """
    cls_preds = [p for p in predictions if p["label"] == class_id]
    cls_gts_by_img: dict[int, list] = {}
    for g in ground_truths:
        if g["label"] == class_id:
            cls_gts_by_img.setdefault(g["image_id"], []).append(g)

    num_gt = sum(len(v) for v in cls_gts_by_img.values())
    if num_gt == 0:
        return 0.0
    if not cls_preds:
        return 0.0

    cls_preds = sorted(cls_preds, key=lambda x: x["score"], reverse=True)

    matched: dict[int, list[bool]] = {
        img_id: [False] * len(gts)
        for img_id, gts in cls_gts_by_img.items()
    }

    tp = np.zeros(len(cls_preds))
    fp = np.zeros(len(cls_preds))

    for i, pred in enumerate(cls_preds):
        img_id = pred["image_id"]
        gts = cls_gts_by_img.get(img_id, [])
        best_iou = -1.0
        best_j = -1
        for j, gt in enumerate(gts):
            iou = compute_iou_np(pred["box"], gt["box"])
            if iou > best_iou:
                best_iou = iou
                best_j = j
        if best_iou >= iou_threshold and best_j >= 0 and not matched[img_id][best_j]:
            tp[i] = 1.0
            matched[img_id][best_j] = True
        else:
            fp[i] = 1.0

    cum_tp = np.cumsum(tp)
    cum_fp = np.cumsum(fp)
    rec = cum_tp / num_gt
    prec = cum_tp / (cum_tp + cum_fp + 1e-6)
    return _voc_ap(rec, prec)


def compute_map(
    predictions: list[dict],
    ground_truths: list[dict],
    num_classes: int,
    iou_thresholds: list[float] | None = None,
) -> APResult:
    """COCO mAP を計算する。
    Args:
        predictions: [{"image_id", "box":[x1,y1,x2,y2], "score", "label"}]
        ground_truths: [{"image_id", "box":[x1,y1,x2,y2], "label"}]
        num_classes: クラス数
        iou_thresholds: None でデフォルト [0.5, 0.55, ..., 0.95]
    """
    if iou_thresholds is None:
        iou_thresholds = [round(0.5 + 0.05 * i, 2) for i in range(10)]

    all_ap: list[float] = []
    ap_50_per_cls: list[float] = []
    ap_75_per_cls: list[float] = []

    for c in range(num_classes):
        aps_for_class = []
        for t in iou_thresholds:
            ap = compute_ap_single(predictions, ground_truths, c, t)
            aps_for_class.append(ap)
        all_ap.extend(aps_for_class)
        ap_50_per_cls.append(compute_ap_single(predictions, ground_truths, c, 0.50))
        ap_75_per_cls.append(compute_ap_single(predictions, ground_truths, c, 0.75))

    return APResult(
        map_50_95=float(np.mean(all_ap)) if all_ap else 0.0,
        map_50=float(np.mean(ap_50_per_cls)) if ap_50_per_cls else 0.0,
        map_75=float(np.mean(ap_75_per_cls)) if ap_75_per_cls else 0.0,
    )
