import pytest
from pathlib import Path
from ai_arch_test_image.config import load_config, ConfigValidationError


CONFIGS_DIR = Path(__file__).resolve().parents[1] / "configs"
VIT_YAML = CONFIGS_DIR / "vit_bbox.yaml"
RESNET_YAML = CONFIGS_DIR / "resnet_bbox.yaml"

# COCO データセットのパスが存在しなくてもロードできるか検証するため
# root の validate は存在確認しないので問題なし


def test_load_vit_config():
    cfg = load_config(str(VIT_YAML))
    assert cfg.task == "bbox"
    assert cfg.model.backbone == "vit"
    assert cfg.model.vit.patch_size == 16
    assert cfg.training.seed == 42


def test_load_resnet_config():
    cfg = load_config(str(RESNET_YAML))
    assert cfg.model.backbone == "resnet"
    assert cfg.model.resnet.variant == "resnet50"


def test_missing_task_raises(tmp_path):
    yaml_file = tmp_path / "bad.yaml"
    yaml_file.write_text("dataset:\n  root: /tmp\n")
    with pytest.raises(ConfigValidationError, match="task"):
        load_config(str(yaml_file))


def test_invalid_backbone_raises(tmp_path):
    yaml_file = tmp_path / "bad.yaml"
    yaml_file.write_text(
        "task: bbox\ndataset:\n  root: /tmp\nmodel:\n  backbone: bert\n"
    )
    with pytest.raises(ConfigValidationError, match="backbone"):
        load_config(str(yaml_file))


def test_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/path.yaml")


def test_subset_size_none(tmp_path):
    yaml_file = tmp_path / "cfg.yaml"
    yaml_file.write_text(
        "task: bbox\ndataset:\n  root: /tmp\n  subset_size: null\n"
    )
    cfg = load_config(str(yaml_file))
    assert cfg.dataset.subset_size is None
