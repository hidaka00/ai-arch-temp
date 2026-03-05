from __future__ import annotations

import yaml
from dataclasses import dataclass, field
from pathlib import Path


class ConfigValidationError(ValueError):
    pass


VALID_TASKS = {"bbox", "segmentation"}
VALID_BACKBONES = {"vit", "resnet"}
VALID_OPTIMIZERS = {"adam", "adamw", "sgd"}
VALID_LR_SCHEDULERS = {"cosine", "step", "none"}
VALID_RESNET_VARIANTS = {"resnet18", "resnet34", "resnet50", "resnet101"}


@dataclass
class ViTConfig:
    image_size: int = 640
    patch_size: int = 16
    num_layers: int = 12
    num_heads: int = 8
    hidden_dim: int = 768
    mlp_dim: int = 3072
    dropout: float = 0.0

    def validate(self) -> None:
        if self.hidden_dim % self.num_heads != 0:
            raise ConfigValidationError(
                f"hidden_dim ({self.hidden_dim}) must be divisible by num_heads ({self.num_heads})"
            )
        if self.image_size % self.patch_size != 0:
            raise ConfigValidationError(
                f"image_size ({self.image_size}) must be divisible by patch_size ({self.patch_size})"
            )


@dataclass
class ResNetConfig:
    variant: str = "resnet50"
    layers: list[int] = field(default_factory=lambda: [3, 4, 6, 3])

    def validate(self) -> None:
        if self.variant not in VALID_RESNET_VARIANTS:
            raise ConfigValidationError(
                f"resnet variant must be one of {VALID_RESNET_VARIANTS}, got '{self.variant}'"
            )


@dataclass
class DetectionHeadConfig:
    type: str = "simple_bbox"
    num_classes: int = 80

    def validate(self) -> None:
        if self.num_classes <= 0:
            raise ConfigValidationError(f"num_classes must be > 0, got {self.num_classes}")


@dataclass
class ModelConfig:
    backbone: str = "vit"
    vit: ViTConfig = field(default_factory=ViTConfig)
    resnet: ResNetConfig = field(default_factory=ResNetConfig)
    detection_head: DetectionHeadConfig = field(default_factory=DetectionHeadConfig)

    def validate(self) -> None:
        if self.backbone not in VALID_BACKBONES:
            raise ConfigValidationError(
                f"model.backbone must be one of {VALID_BACKBONES}, got '{self.backbone}'"
            )
        self.vit.validate()
        self.resnet.validate()
        self.detection_head.validate()


@dataclass
class DatasetConfig:
    name: str = "coco2017"
    root: str = ""               # train 画像ディレクトリ
    val_root: str = ""           # val 画像ディレクトリ（省略時は root から自動導出）
    annotation_train: str = "annotations/instances_train2017.json"  # 絶対パスまたは root の親からの相対パス
    annotation_val: str = "annotations/instances_val2017.json"      # 絶対パスまたは val_root の親からの相対パス
    subset_size: int | None = None
    image_size: list[int] = field(default_factory=lambda: [640, 640])

    def validate(self) -> None:
        if not self.root:
            raise ConfigValidationError("dataset.root must not be empty")
        if len(self.image_size) != 2:
            raise ConfigValidationError("dataset.image_size must be [H, W]")


@dataclass
class TrainingConfig:
    max_epochs: int = 12
    batch_size: int = 8
    lr: float = 1e-4
    weight_decay: float = 1e-4
    optimizer: str = "adamw"
    lr_scheduler: str = "cosine"
    seed: int = 42
    checkpoint_dir: str = "checkpoints/"
    save_best_only: bool = True

    def validate(self) -> None:
        if self.optimizer not in VALID_OPTIMIZERS:
            raise ConfigValidationError(
                f"training.optimizer must be one of {VALID_OPTIMIZERS}, got '{self.optimizer}'"
            )
        if self.lr_scheduler not in VALID_LR_SCHEDULERS:
            raise ConfigValidationError(
                f"training.lr_scheduler must be one of {VALID_LR_SCHEDULERS}, got '{self.lr_scheduler}'"
            )
        if self.max_epochs <= 0:
            raise ConfigValidationError(f"training.max_epochs must be > 0, got {self.max_epochs}")


@dataclass
class EvaluationConfig:
    batch_size: int = 8
    metrics: list[str] = field(default_factory=lambda: ["map", "fps"])


@dataclass
class Config:
    task: str
    dataset: DatasetConfig
    model: ModelConfig
    training: TrainingConfig
    evaluation: EvaluationConfig

    def validate(self) -> None:
        if self.task not in VALID_TASKS:
            raise ConfigValidationError(
                f"task must be one of {VALID_TASKS}, got '{self.task}'"
            )
        self.dataset.validate()
        self.model.validate()
        self.training.validate()


def _parse_vit(d: dict) -> ViTConfig:
    return ViTConfig(
        image_size=d.get("image_size", 640),
        patch_size=d.get("patch_size", 16),
        num_layers=d.get("num_layers", 12),
        num_heads=d.get("num_heads", 8),
        hidden_dim=d.get("hidden_dim", 768),
        mlp_dim=d.get("mlp_dim", 3072),
        dropout=d.get("dropout", 0.0),
    )


def _parse_resnet(d: dict) -> ResNetConfig:
    return ResNetConfig(
        variant=d.get("variant", "resnet50"),
        layers=d.get("layers", [3, 4, 6, 3]),
    )


def _parse_detection_head(d: dict) -> DetectionHeadConfig:
    return DetectionHeadConfig(
        type=d.get("type", "simple_bbox"),
        num_classes=d.get("num_classes", 80),
    )


def _parse_model(d: dict) -> ModelConfig:
    return ModelConfig(
        backbone=d.get("backbone", "vit"),
        vit=_parse_vit(d.get("vit", {})),
        resnet=_parse_resnet(d.get("resnet", {})),
        detection_head=_parse_detection_head(d.get("detection_head", {})),
    )


def _parse_dataset(d: dict) -> DatasetConfig:
    return DatasetConfig(
        name=d.get("name", "coco2017"),
        root=d.get("root", ""),
        val_root=d.get("val_root", ""),
        annotation_train=d.get("annotation_train", "annotations/instances_train2017.json"),
        annotation_val=d.get("annotation_val", "annotations/instances_val2017.json"),
        subset_size=d.get("subset_size", None),
        image_size=d.get("image_size", [640, 640]),
    )


def _parse_training(d: dict) -> TrainingConfig:
    return TrainingConfig(
        max_epochs=d.get("max_epochs", 12),
        batch_size=d.get("batch_size", 8),
        lr=d.get("lr", 1e-4),
        weight_decay=d.get("weight_decay", 1e-4),
        optimizer=d.get("optimizer", "adamw"),
        lr_scheduler=d.get("lr_scheduler", "cosine"),
        seed=d.get("seed", 42),
        checkpoint_dir=d.get("checkpoint_dir", "checkpoints/"),
        save_best_only=d.get("save_best_only", True),
    )


def _parse_evaluation(d: dict) -> EvaluationConfig:
    return EvaluationConfig(
        batch_size=d.get("batch_size", 8),
        metrics=d.get("metrics", ["map", "fps"]),
    )


def load_config(path: str) -> Config:
    """YAML ファイルを読み込み Config オブジェクトを返す。
    必須フィールド欠落時は ConfigValidationError を送出する。
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(p, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    if raw is None:
        raise ConfigValidationError("Config file is empty")

    if "task" not in raw:
        raise ConfigValidationError("Missing required field: 'task'")

    config = Config(
        task=raw["task"],
        dataset=_parse_dataset(raw.get("dataset", {})),
        model=_parse_model(raw.get("model", {})),
        training=_parse_training(raw.get("training", {})),
        evaluation=_parse_evaluation(raw.get("evaluation", {})),
    )
    config.validate()
    return config
