"""推論・評価の実行と FPS 計測。"""
from __future__ import annotations

import time
from dataclasses import dataclass

import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from .metrics import APResult, compute_map

WARMUP_BATCHES = 10


@dataclass
class EvaluationResult:
    map_50_95: float
    map_50: float
    map_75: float
    fps: float
    ms_per_image: float
    best_epoch: int | None = None


class Evaluator:
    def __init__(self, num_classes: int = 80) -> None:
        self.num_classes = num_classes

    def evaluate(
        self,
        model: nn.Module,
        loader: DataLoader,
        device: torch.device,
        image_size: tuple[int, int],
    ) -> EvaluationResult:
        """model を eval モードで全 val データを推論し EvaluationResult を返す。"""
        model.eval()

        predictions: list[dict] = []
        ground_truths: list[dict] = []

        # ウォームアップ + FPS 計測
        total_images = 0
        total_time = 0.0
        warmup_done = False
        warmup_count = 0

        with torch.no_grad():
            for batch in loader:
                images = batch["images"].to(device)
                targets = batch["targets"]
                image_ids = batch["image_ids"]
                B = images.shape[0]

                t0 = time.perf_counter()
                preds = model.forward_eval(images)
                if device.type == "cuda":
                    torch.cuda.synchronize()
                elapsed = time.perf_counter() - t0

                # ウォームアップ期間は FPS 計測から除外
                if warmup_count < WARMUP_BATCHES:
                    warmup_count += 1
                else:
                    total_time += elapsed
                    total_images += B

                # 予測を収集
                for b, (pred, img_id) in enumerate(zip(preds, image_ids)):
                    boxes  = pred.boxes.cpu()
                    scores = pred.scores.cpu()
                    labels = pred.labels.cpu()
                    for n in range(boxes.shape[0]):
                        predictions.append({
                            "image_id": img_id,
                            "box": boxes[n].tolist(),
                            "score": float(scores[n]),
                            "label": int(labels[n]),
                        })
                    for gt_box, gt_label in zip(
                        targets[b]["boxes"].tolist(),
                        targets[b]["labels"].tolist(),
                    ):
                        ground_truths.append({
                            "image_id": img_id,
                            "box": gt_box,
                            "label": gt_label,
                        })

        ap_result: APResult = compute_map(predictions, ground_truths, self.num_classes)

        fps = total_images / total_time if total_time > 0 else 0.0
        ms = (total_time / total_images * 1000) if total_images > 0 else 0.0

        return EvaluationResult(
            map_50_95=ap_result.map_50_95,
            map_50=ap_result.map_50,
            map_75=ap_result.map_75,
            fps=fps,
            ms_per_image=ms,
        )
