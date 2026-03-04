"""学習エントリポイント。
使用例:
  python scripts/train.py --config configs/vit_bbox.yaml
"""
import argparse
import sys
from pathlib import Path

# パッケージルートを sys.path に追加
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai_arch_test_image.config import load_config
from ai_arch_test_image.training import Trainer


def main() -> None:
    parser = argparse.ArgumentParser(description="Train ai-arch-test-image detector")
    parser.add_argument("--config", required=True, help="YAML 設定ファイルのパス")
    args = parser.parse_args()

    config = load_config(args.config)
    trainer = Trainer(config)
    trainer.train()


if __name__ == "__main__":
    main()
