"""学習ループ・チェックポイント管理。"""
from __future__ import annotations

import random
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingLR, StepLR
from torch.utils.data import DataLoader

from ..config import Config
from ..data import COCODataset, coco_collate_fn
from ..models import build_detector
from ..evaluation import Evaluator


def _set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def _build_optimizer(model: nn.Module, config: Config) -> optim.Optimizer:
    tc = config.training
    if tc.optimizer == "adamw":
        return optim.AdamW(model.parameters(), lr=tc.lr, weight_decay=tc.weight_decay)
    elif tc.optimizer == "adam":
        return optim.Adam(model.parameters(), lr=tc.lr, weight_decay=tc.weight_decay)
    elif tc.optimizer == "sgd":
        return optim.SGD(model.parameters(), lr=tc.lr, momentum=0.9, weight_decay=tc.weight_decay)
    raise ValueError(f"Unknown optimizer: {tc.optimizer}")


def _build_scheduler(optimizer: optim.Optimizer, config: Config):
    tc = config.training
    if tc.lr_scheduler == "cosine":
        return CosineAnnealingLR(optimizer, T_max=tc.max_epochs, eta_min=tc.lr * 0.01)
    elif tc.lr_scheduler == "step":
        return StepLR(optimizer, step_size=max(1, tc.max_epochs // 3), gamma=0.1)
    return None  # "none"


class Trainer:
    def __init__(self, config: Config) -> None:
        self.config = config
        _set_seed(config.training.seed)

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        if self.device.type == "cpu":
            print("[WARNING] GPU not available. Training on CPU.")

        dc = config.dataset
        image_size = tuple(dc.image_size)  # (H, W)

        # アノテーションパス解決（絶対パスならそのまま、相対なら画像ルートの親から解決）
        def _resolve(ann_path: str, img_root: str) -> str:
            p = Path(ann_path)
            return str(p) if p.is_absolute() else str(Path(img_root).parent / ann_path)

        val_root = dc.val_root if dc.val_root else dc.root.replace("train2017", "val2017")

        # DataLoaders
        train_ds = COCODataset(
            root=dc.root,
            annotation_path=_resolve(dc.annotation_train, dc.root),
            image_size=image_size,
            train=True,
            subset_size=dc.subset_size,
            seed=config.training.seed,
        )
        val_ds = COCODataset(
            root=val_root,
            annotation_path=_resolve(dc.annotation_val, val_root),
            image_size=image_size,
            train=False,
            subset_size=None,
            seed=config.training.seed,
        )

        tc = config.training
        self.train_loader = DataLoader(
            train_ds,
            batch_size=tc.batch_size,
            shuffle=True,
            num_workers=2,
            collate_fn=coco_collate_fn,
            pin_memory=(self.device.type == "cuda"),
        )
        self.val_loader = DataLoader(
            val_ds,
            batch_size=config.evaluation.batch_size,
            shuffle=False,
            num_workers=2,
            collate_fn=coco_collate_fn,
            pin_memory=(self.device.type == "cuda"),
        )

        self.model = build_detector(config).to(self.device)
        self.optimizer = _build_optimizer(self.model, config)
        self.scheduler = _build_scheduler(self.optimizer, config)
        self.evaluator = Evaluator(num_classes=config.model.detection_head.num_classes)
        self.image_size = image_size

        self.checkpoint_dir = Path(config.training.checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        self.best_val_map = 0.0
        self.best_epoch = -1

    def train_one_epoch(self, epoch: int) -> float:
        self.model.train()
        total_loss = 0.0
        for batch in self.train_loader:
            images  = batch["images"].to(self.device)
            targets = [{k: v.to(self.device) for k, v in t.items()} for t in batch["targets"]]

            self.optimizer.zero_grad()
            loss_obj = self.model.forward_train(images, targets)
            loss = loss_obj.total_loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=10.0)
            self.optimizer.step()

            total_loss += loss.item()

        return total_loss / max(len(self.train_loader), 1)

    def save_checkpoint(self, epoch: int, val_map: float) -> None:
        path = self.checkpoint_dir / "best_model.pth"
        torch.save({
            "epoch": epoch,
            "model_state_dict": self.model.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "best_val_map": val_map,
            "config_task": self.config.task,
            "config_backbone": self.config.model.backbone,
        }, path)
        print(f"  [checkpoint] Saved best model → {path} (epoch={epoch}, mAP={val_map:.4f})")

    def load_checkpoint(self, path: str) -> None:
        ckpt = torch.load(path, map_location=self.device)
        self.model.load_state_dict(ckpt["model_state_dict"])
        self.optimizer.load_state_dict(ckpt["optimizer_state_dict"])
        self.best_val_map = ckpt.get("best_val_map", 0.0)
        print(f"[checkpoint] Loaded from {path}")

    def train(self) -> None:
        tc = self.config.training
        print(f"[train] device={self.device}, epochs={tc.max_epochs}, backbone={self.config.model.backbone}")
        print(f"[train] train samples={len(self.train_loader.dataset)}, val samples={len(self.val_loader.dataset)}")

        for epoch in range(1, tc.max_epochs + 1):
            t0 = time.perf_counter()
            train_loss = self.train_one_epoch(epoch)

            val_result = self.evaluator.evaluate(
                self.model, self.val_loader, self.device, self.image_size
            )

            if self.scheduler is not None:
                self.scheduler.step()

            elapsed = time.perf_counter() - t0
            print(
                f"Epoch [{epoch:3d}/{tc.max_epochs}] "
                f"loss={train_loss:.4f}  "
                f"mAP={val_result.map_50_95:.4f}  "
                f"AP50={val_result.map_50:.4f}  "
                f"FPS={val_result.fps:.1f}  "
                f"({elapsed:.1f}s)"
            )

            if val_result.map_50_95 > self.best_val_map:
                self.best_val_map = val_result.map_50_95
                self.best_epoch = epoch
                self.save_checkpoint(epoch, val_result.map_50_95)

        print(
            f"\n[summary] best_epoch={self.best_epoch}, "
            f"best_mAP={self.best_val_map:.4f}"
        )
