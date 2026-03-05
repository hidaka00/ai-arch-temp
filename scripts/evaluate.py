"""評価エントリポイント。
使用例:
  python scripts/evaluate.py --config configs/vit_bbox.yaml --checkpoint checkpoints/best_model.pth
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
from torch.utils.data import DataLoader

from ai_arch_test_image.config import load_config
from ai_arch_test_image.data import COCODataset, coco_collate_fn
from ai_arch_test_image.models import build_detector
from ai_arch_test_image.evaluation import Evaluator


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate ai-arch-test-image detector")
    parser.add_argument("--config",     required=True, help="YAML 設定ファイルのパス")
    parser.add_argument("--checkpoint", required=True, help="チェックポイント .pth のパス")
    args = parser.parse_args()

    config = load_config(args.config)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    dc = config.dataset
    image_size = tuple(dc.image_size)

    val_root = dc.val_root if dc.val_root else dc.root.replace("train2017", "val2017")

    def _resolve(ann_path: str, img_root: str) -> str:
        p = Path(ann_path)
        return str(p) if p.is_absolute() else str(Path(img_root).parent / ann_path)

    val_ds = COCODataset(
        root=val_root,
        annotation_path=_resolve(dc.annotation_val, val_root),
        image_size=image_size,
        train=False,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=config.evaluation.batch_size,
        shuffle=False,
        num_workers=2,
        collate_fn=coco_collate_fn,
    )

    model = build_detector(config).to(device)
    ckpt = torch.load(args.checkpoint, map_location=device)
    model.load_state_dict(ckpt["model_state_dict"])
    print(f"[evaluate] Loaded checkpoint from {args.checkpoint}")
    print(f"[evaluate] backbone={config.model.backbone}, val samples={len(val_ds)}")

    evaluator = Evaluator(num_classes=config.model.detection_head.num_classes)
    result = evaluator.evaluate(model, val_loader, device, image_size)

    print(f"\n=== Evaluation Results ===")
    print(f"mAP@[.5:.95] : {result.map_50_95:.4f}")
    print(f"AP50         : {result.map_50:.4f}")
    print(f"AP75         : {result.map_75:.4f}")
    print(f"FPS          : {result.fps:.1f}")
    print(f"ms/image     : {result.ms_per_image:.1f}")


if __name__ == "__main__":
    main()
