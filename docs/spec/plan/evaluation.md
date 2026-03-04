# Evaluation Specification

Status: Draft
Owner: -
Last-Updated: 2026-03-03

mAP・FPS・推論時間・最高精度エポック数の計算・出力仕様。外部ライブラリ（pycocotools 等）に依存せず自前実装する。

---

## 1. Purpose / Scope

- 物体検出の評価指標（mAP、FPS、推論時間）を自前実装し、アーキテクチャ間の定量比較を可能にする。
- COCO 評価基準（IoU=0.50:0.95 の平均 AP）に準拠した mAP 計算を実装する。
- 上位要求: `docs/spec/overview-req.md` F8 / `docs/spec/phase1-scope.md` G3

---

## 2. Requirements

### 2.1 Functional Requirements

- **EV-01**: IoU 閾値 0.50〜0.95（0.05 刻み、10 点）の平均 AP（= COCO mAP）を計算できる
- **EV-02**: IoU=0.50 単一閾値の AP（AP50）を計算できる
- **EV-03**: IoU=0.75 単一閾値の AP（AP75）を計算できる
- **EV-04**: 推論速度（FPS: 1 秒あたりの処理画像枚数）を計測できる
- **EV-05**: 推論時間（ms/image）を計測できる
- **EV-06**: 学習ログから「最高 mAP を達成したエポック番号」を出力できる
- **EV-07**: `scripts/evaluate.py --config <path> --checkpoint <path>` で呼び出せる CLI を提供する
- **EV-08**: 評価結果を標準出力と CSV ファイルに出力できる

### 2.2 Non-Functional Requirements

- **COCO 準拠**: AP 計算は `pycocotools` の公式実装と同等の結果になること（既知サンプルで検証）
- **外部依存なし**: `pycocotools` を使わず JSON と NumPy のみで実装する
- **速度計測精度**: GPU ウォームアップ後に計測する（最初の N バッチは除外）

---

## 3. Design Details

### 3.1 Concepts / Terminology

- **AP（Average Precision）**: 単一クラス・単一 IoU 閾値での Precision-Recall 曲線の下面積
- **mAP（mean Average Precision）**: 全クラスの AP の平均
- **COCO mAP**: IoU=0.50〜0.95 (0.05 刻み) の mAP を平均した値（= AP@[.5:.95]）
- **IoU（Intersection over Union）**: 予測 BBox と GT BBox の重なり比率
- **True Positive (TP)**: IoU ≥ 閾値 かつ クラスが一致する予測
- **FPS**: 1 秒あたりに推論できる画像枚数（バッチ推論の実スループット）

### 3.2 Data Structures

```python
@dataclass
class EvaluationResult:
    map_50_95: float    # COCO mAP (IoU=0.50:0.95)
    map_50: float       # AP50
    map_75: float       # AP75
    fps: float          # images / second
    ms_per_image: float
    best_epoch: int | None  # 学習ログから（evaluate.py 単体実行時は None）

@dataclass
class Prediction:
    image_id: int
    boxes: list[list[float]]    # [[x1,y1,x2,y2], ...]
    scores: list[float]
    labels: list[int]

@dataclass
class GroundTruth:
    image_id: int
    boxes: list[list[float]]    # [[x1,y1,x2,y2], ...]
    labels: list[int]
```

### 3.3 State Model / Lifecycle

1. val データローダーでバッチを取得
2. モデル（Backbone + Head）で推論（`forward_eval`）
3. 全 val データの `Prediction` リストを収集
4. `Evaluator.compute_map(predictions, ground_truths)` で AP を計算
5. FPS を計算（ウォームアップ後の純推論時間）
6. `EvaluationResult` を返す

### 3.4 AP 計算アルゴリズム

```
for each IoU threshold t in [0.50, 0.55, ..., 0.95]:
    for each class c:
        predictions_c = 全予測から class=c を抽出し score 降順ソート
        TP, FP を計算（IoU ≥ t かつ GT 未使用 → TP、それ以外 → FP）
        Precision-Recall 曲線を計算
        AP_c_t = 101 点補間 AUC（COCO 方式）
    AP_t = mean(AP_c_t for all c)
mAP = mean(AP_t for all t)
```

### 3.5 API / Behavior Specification

```python
class Evaluator:
    def evaluate(
        self,
        model: nn.Module,
        loader: DataLoader,
        device: torch.device,
    ) -> EvaluationResult:
        """model を eval モードで推論し、EvaluationResult を返す"""

    def compute_map(
        self,
        predictions: list[Prediction],
        ground_truths: list[GroundTruth],
        iou_thresholds: list[float] | None = None,  # None で COCO デフォルト
    ) -> dict[str, float]:
        """
        Returns:
            {"map_50_95": ..., "map_50": ..., "map_75": ...}
        """

    @staticmethod
    def compute_iou(box1: list[float], box2: list[float]) -> float:
        """2 つの BBox の IoU を計算する"""
```

### 3.6 Validation / Error Handling

- `predictions` が空リスト: mAP = 0.0 を返す（エラーにしない）
- `ground_truths` が空リスト: `ValueError`（評価データなしは設定ミス）
- FPS 計測時の GPU ウォームアップ: 最初の 10 バッチを除外して計測する

### 3.7 Examples / Workflows

```python
# scripts/evaluate.py
config = load_config(args.config)
checkpoint = torch.load(args.checkpoint)
model.load_state_dict(checkpoint["model_state_dict"])

evaluator = Evaluator()
result = evaluator.evaluate(model, val_loader, device)

print(f"mAP@[.5:.95]: {result.map_50_95:.4f}")
print(f"AP50: {result.map_50:.4f}")
print(f"FPS: {result.fps:.1f}")
```

---

## 4. Test Requirements

### 4.1 Acceptance Criteria

- `compute_iou()` が正しい IoU 値を返す（既知の BBox ペアで検証）
- `compute_map()` が pycocotools 相当の mAP を返す（小サンプルで誤差 < 0.01）
- 予測が空のとき mAP = 0.0 を返す
- FPS の計測結果が正の数値であること

### 4.2 Test Matrix

| ID | Case | Given | When | Then |
|---|---|---|---|---|
| T1 | IoU 計算 | 完全重複 BBox | `compute_iou()` | 1.0 |
| T2 | IoU 計算 | 重複なし BBox | `compute_iou()` | 0.0 |
| T3 | IoU 計算 | 半分重複 BBox | `compute_iou()` | ≈ 0.333 |
| T4 | mAP 完全正解 | 予測 = GT | `compute_map()` | 1.0 |
| T5 | mAP 予測なし | predictions=[] | `compute_map()` | 0.0 |
| T6 | COCO 準拠 | 既知サンプル | `compute_map()` | pycocotools と差 < 0.01 |
| T7 | FPS 計測 | 小モデル + 小バッチ | `evaluate()` | fps > 0 |

### 4.3 Traceability

- 実装予定: `src/evaluation/` または `ai_arch_test_image/evaluation/`
- テスト予定: `tests/test_evaluation.py`

---

## 5. Open Issues / Decisions

### 5.1 Decisions

- `pycocotools` は使わず NumPy で自前実装する（依存最小化）
- AP 計算は COCO 公式の 101 点補間方式を採用する

### 5.2 Open Issues

- FPS 計測の除外バッチ数（デフォルト: 10 バッチ）の適切な値
- 評価結果の CSV 出力フォーマット（カラム定義）
- クラスごとの AP 内訳出力を Phase 1 に含めるか

---

## 6. TODO List

- [ ] SPEC: 評価結果 CSV のフォーマット確定
- [ ] IMPL: `compute_iou()` の実装
- [ ] IMPL: `compute_map()` の実装（101 点補間 COCO 方式）
- [ ] IMPL: `Evaluator.evaluate()` の実装（FPS 計測含む）
- [ ] IMPL: `scripts/evaluate.py` CLI エントリポイントの実装
- [ ] TEST: `tests/test_evaluation.py` の作成（既知サンプルで mAP 検証）

---

## 7. References

### 7.1 Upstream / Inputs

- `docs/spec/overview-req.md`（F8）
- `docs/spec/phase1-scope.md`
- `docs/spec/overview-architecture.md`
- `docs/spec/plan/config.md`（EvaluationConfig）

### 7.2 Related Specifications / Plan Modules

- `docs/spec/plan/data-pipeline.md`（val DataLoader を使用）
- `docs/spec/plan/detection-head.md`（`forward_eval()` の出力を受け取る）
- `docs/spec/plan/training.md`（val mAP の計算に使用）
