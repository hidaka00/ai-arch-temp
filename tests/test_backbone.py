import pytest
import torch
from ai_arch_test_image.models.backbone import ViT, ResNet, build_backbone
from ai_arch_test_image.config import ModelConfig, ViTConfig, ResNetConfig, DetectionHeadConfig


def _make_model_config(backbone: str) -> ModelConfig:
    return ModelConfig(
        backbone=backbone,
        vit=ViTConfig(image_size=64, patch_size=16, num_layers=2, num_heads=4, hidden_dim=64, mlp_dim=128),
        resnet=ResNetConfig(variant="resnet18", layers=[1, 1, 1, 1]),
        detection_head=DetectionHeadConfig(num_classes=10),
    )


@pytest.fixture
def images():
    return torch.randn(2, 3, 64, 64)


def test_vit_forward_shape(images):
    model = ViT(image_size=64, patch_size=16, num_layers=2, num_heads=4, hidden_dim=64, mlp_dim=128)
    out = model(images)
    # N = (64/16)^2 = 16
    assert out.shape == (2, 16, 64), f"Unexpected shape: {out.shape}"


def test_resnet18_forward_shape(images):
    model = ResNet(variant="resnet18", layers=[1, 1, 1, 1])
    out = model(images)
    # 64x64 → 64//32 = 2
    assert out.shape[0] == 2
    assert out.shape[2] == out.shape[3] == 2


def test_resnet50_forward_shape():
    images = torch.randn(2, 3, 64, 64)
    model = ResNet(variant="resnet50", layers=[1, 1, 1, 1])
    out = model(images)
    assert out.shape[0] == 2
    assert out.shape[2] == out.shape[3] == 2
    assert out.shape[1] == 2048  # Bottleneck: 512 * 4


def test_build_backbone_vit():
    cfg = _make_model_config("vit")
    bb = build_backbone(cfg)
    assert isinstance(bb, ViT)


def test_build_backbone_resnet():
    cfg = _make_model_config("resnet")
    bb = build_backbone(cfg)
    assert isinstance(bb, ResNet)


def test_build_backbone_unknown():
    cfg = _make_model_config("bert")
    with pytest.raises(ValueError, match="Unknown backbone"):
        build_backbone(cfg)


def test_vit_out_channels():
    model = ViT(image_size=64, patch_size=16, num_layers=2, num_heads=4, hidden_dim=64, mlp_dim=128)
    assert model.out_channels == 64


def test_resnet_out_channels():
    model = ResNet(variant="resnet18")
    assert model.out_channels == 512
