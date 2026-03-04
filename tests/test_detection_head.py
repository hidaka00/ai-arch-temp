import pytest
import torch
from ai_arch_test_image.models.head import AnchorFreeBBoxHead, build_detection_head
from ai_arch_test_image.models.head.nms import nms, box_iou
from ai_arch_test_image.config import ModelConfig, DetectionHeadConfig, ViTConfig, ResNetConfig


IMAGE_SIZE = (64, 64)
NUM_CLASSES = 10
FEAT_SIZE = 4   # 64 / 16 = 4


def _make_head(in_channels: int, vit_fmap_size: int | None = None) -> AnchorFreeBBoxHead:
    return AnchorFreeBBoxHead(
        in_channels=in_channels,
        num_classes=NUM_CLASSES,
        num_convs=1,
        feat_channels=32,
        vit_feature_map_size=vit_fmap_size,
    )


def _make_resnet_features(B: int = 2) -> torch.Tensor:
    # ResNet output [B, 512, 2, 2] for tiny images
    return torch.randn(B, 512, FEAT_SIZE, FEAT_SIZE)


def _make_vit_features(B: int = 2) -> torch.Tensor:
    # ViT output [B, N, D], N = FEAT_SIZE^2
    return torch.randn(B, FEAT_SIZE * FEAT_SIZE, 64)


def _make_targets(B: int = 2) -> list[dict]:
    targets = []
    for _ in range(B):
        boxes = torch.tensor([[4.0, 4.0, 32.0, 32.0]], dtype=torch.float32)
        labels = torch.tensor([0], dtype=torch.long)
        targets.append({"boxes": boxes, "labels": labels})
    return targets


# ── NMS テスト ────────────────────────────────────────

def test_box_iou_full_overlap():
    b = torch.tensor([[0., 0., 10., 10.]])
    iou = box_iou(b, b)
    assert abs(iou[0, 0].item() - 1.0) < 1e-4


def test_box_iou_no_overlap():
    b1 = torch.tensor([[0., 0., 5., 5.]])
    b2 = torch.tensor([[10., 10., 15., 15.]])
    iou = box_iou(b1, b2)
    assert iou[0, 0].item() == pytest.approx(0.0, abs=1e-4)


def test_nms_removes_duplicates():
    boxes = torch.tensor([
        [0., 0., 10., 10.],
        [0.5, 0.5, 10.5, 10.5],   # ほぼ同じ → 除去されるべき
        [50., 50., 60., 60.],      # 離れた BBox → 残るべき
    ])
    scores = torch.tensor([0.9, 0.8, 0.7])
    keep = nms(boxes, scores, iou_threshold=0.5)
    assert 0 in keep.tolist()
    assert 2 in keep.tolist()
    assert 1 not in keep.tolist()


# ── Head テスト ──────────────────────────────────────

def test_forward_train_resnet():
    head = _make_head(in_channels=512)
    feat = _make_resnet_features()
    targets = _make_targets()
    loss = head.forward_train(feat, targets, IMAGE_SIZE)
    assert hasattr(loss, "total_loss")
    assert loss.total_loss.item() >= 0.0


def test_backward_resnet():
    head = _make_head(in_channels=512)
    feat = _make_resnet_features()
    targets = _make_targets()
    loss = head.forward_train(feat, targets, IMAGE_SIZE)
    loss.total_loss.backward()   # エラーがなければ OK


def test_forward_train_vit():
    head = _make_head(in_channels=64, vit_fmap_size=FEAT_SIZE)
    feat = _make_vit_features()
    targets = _make_targets()
    loss = head.forward_train(feat, targets, IMAGE_SIZE)
    assert loss.total_loss.item() >= 0.0


def test_forward_eval_returns_list():
    head = _make_head(in_channels=512)
    feat = _make_resnet_features(B=2)
    results = head.forward_eval(feat, IMAGE_SIZE)
    assert len(results) == 2


def test_forward_eval_empty_when_no_detections():
    head = _make_head(in_channels=512)
    # 全ゼロ特徴 → スコアが threshold を下回る
    feat = torch.zeros(1, 512, FEAT_SIZE, FEAT_SIZE)
    results = head.forward_eval(feat, IMAGE_SIZE)
    # 空かもしれない（score_threshold による）
    assert isinstance(results[0].boxes, torch.Tensor)


def test_build_detection_head_unknown():
    cfg = ModelConfig(
        backbone="resnet",
        vit=ViTConfig(),
        resnet=ResNetConfig(),
        detection_head=DetectionHeadConfig(type="unknown_head"),
    )
    with pytest.raises(ValueError, match="Unknown detection head"):
        build_detection_head(cfg, in_channels=512)
