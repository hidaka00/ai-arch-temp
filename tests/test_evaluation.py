import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# metrics.py は torch 不要。evaluator.py は torch 依存なので直接インポートしない。
from ai_arch_test_image.evaluation.metrics import compute_iou_np, compute_map


def test_iou_full_overlap():
    b = [0., 0., 10., 10.]
    assert compute_iou_np(b, b) == pytest.approx(1.0, abs=1e-4)


def test_iou_no_overlap():
    b1 = [0., 0., 5., 5.]
    b2 = [10., 10., 15., 15.]
    assert compute_iou_np(b1, b2) == pytest.approx(0.0, abs=1e-4)


def test_iou_half_overlap():
    # b1=[0,0,4,4], b2=[2,0,6,4] → inter=2*4=8, union=4*4+4*4-8=24, iou=8/24
    b1 = [0., 0., 4., 4.]
    b2 = [2., 0., 6., 4.]
    iou = compute_iou_np(b1, b2)
    assert iou == pytest.approx(8 / 24, abs=1e-4)


def test_map_perfect_predictions():
    """予測が GT と完全一致するとき mAP ≒ 1.0"""
    box = [0., 0., 10., 10.]
    preds = [{"image_id": 1, "box": box, "score": 0.99, "label": 0}]
    gts   = [{"image_id": 1, "box": box, "label": 0}]
    result = compute_map(preds, gts, num_classes=1)
    assert result.map_50 == pytest.approx(1.0, abs=0.02)
    assert result.map_50_95 == pytest.approx(1.0, abs=0.05)


def test_map_no_predictions():
    """予測なし → mAP = 0.0"""
    gts = [{"image_id": 1, "box": [0., 0., 10., 10.], "label": 0}]
    result = compute_map([], gts, num_classes=1)
    assert result.map_50 == pytest.approx(0.0, abs=1e-4)
    assert result.map_50_95 == pytest.approx(0.0, abs=1e-4)


def test_map_wrong_class():
    """クラス違いの予測 → mAP = 0.0"""
    preds = [{"image_id": 1, "box": [0., 0., 10., 10.], "score": 0.9, "label": 1}]
    gts   = [{"image_id": 1, "box": [0., 0., 10., 10.], "label": 0}]
    result = compute_map(preds, gts, num_classes=2)
    assert result.map_50 == pytest.approx(0.0, abs=1e-4)


def test_map_low_iou():
    """IoU が閾値 0.5 未満の予測 → AP50 = 0.0"""
    preds = [{"image_id": 1, "box": [0., 0., 10., 10.], "score": 0.9, "label": 0}]
    gts   = [{"image_id": 1, "box": [8., 8., 18., 18.], "label": 0}]  # 重複小
    result = compute_map(preds, gts, num_classes=1)
    assert result.map_50 == pytest.approx(0.0, abs=1e-4)
