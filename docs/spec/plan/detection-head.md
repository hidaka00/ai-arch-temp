# Detection Head Specification

Status: Draft
Owner: -
Last-Updated: 2026-03-03

バックボーンの出力特徴マップを受け取り、BBox / Instance Segmentation の予測を行う Head の仕様。
Phase 1 は BBox（Object Detection）Head のみ実装する。Segmentation Head は Phase 2。

---

## 1. Purpose / Scope

- Backbone が出力した特徴マップから BBox と クラス スコアを予測する Head を実装する。
- Phase 1: BBox Object Detection のみ。シンプルな Anchor-based または Anchor-free の Simple Head。
- Phase 2: Instance Segmentation Head（mask 予測）。
- 上位要求: `docs/spec/overview-req.md` F1, F2 / `docs/spec/phase1-scope.md` G1, G2

---

## 2. Requirements

### 2.1 Functional Requirements

- **DH-01**: Backbone の出力 Tensor を受け取り、BBox 座標とクラス確率を予測できる
- **DH-02**: ViT バックボーン出力（`[B, N, D]`）と ResNet バックボーン出力（`[B, C, H, W]`）の両方に対応できる（または Head 側で reshape する）
- **DH-03**: COCO の 80 クラス分の分類スコアを出力する
- **DH-04**: BBox 予測は `[x_min, y_min, x_max, y_max]` 形式（正規化座標 0〜1）で出力する
- **DH-05**: 学習時は損失を計算し、`loss` と `predictions` を返す
- **DH-06**: 推論時は NMS（Non-Maximum Suppression）を適用した最終予測 BBox リストを返す
- **DH-07**: Head のアーキテクチャタイプ（Phase 1 は `simple_bbox` 固定）を YAML で指定できる

### 2.2 Non-Functional Requirements

- **比較公平性**: ViT・ResNet いずれのバックボーンを使っても同じ Head が乗ること
- **外部依存なし**: NMS も含めて自前実装する

---

## 3. Design Details

### 3.1 Concepts / Terminology

- **BBox Head**: 特徴マップ → BBox 座標 + クラススコアに変換するモジュール
- **NMS（Non-Maximum Suppression）**: 重複した予測 BBox を除去する後処理
- **Anchor-based**: あらかじめ定めたアンカー BBox との差分を予測する方式
- **Anchor-free**: アンカーを使わずピクセル単位でオブジェクト中心・サイズを直接予測する方式
- **Phase 2 候補**: Segmentation Head（Mask R-CNN スタイルの mask 予測）

### 3.2 Data Structures

```python
@dataclass
class DetectionOutput:
    """推論時の Head 出力"""
    boxes: Tensor    # [N, 4] float32 正規化座標 [x1,y1,x2,y2]
    scores: Tensor   # [N] float32
    labels: Tensor   # [N] int64

@dataclass
class DetectionLoss:
    """学習時の Head 出力"""
    total_loss: Tensor
    cls_loss: Tensor
    bbox_loss: Tensor
```

### 3.3 State Model / Lifecycle

1. Backbone の `forward()` 出力を Head の入力に接続
2. 学習時: `head.forward_train(features, targets) -> DetectionLoss`
3. 推論時: `head.forward_eval(features) -> list[DetectionOutput]`
4. NMS: 推論時に `forward_eval` 内部で自動適用

### 3.4 API / Behavior Specification

```python
class BBoxHead(nn.Module):
    def __init__(
        self,
        in_channels: int,       # Backbone 出力チャネル数
        num_classes: int = 80,  # COCO クラス数
        nms_threshold: float = 0.5,
        score_threshold: float = 0.05,
    ): ...

    def forward_train(
        self,
        features: Tensor,
        targets: list[dict],  # [{"boxes": Tensor[N,4], "labels": Tensor[N]}]
    ) -> DetectionLoss: ...

    def forward_eval(
        self,
        features: Tensor,
    ) -> list[DetectionOutput]: ...


def build_detection_head(config: ModelConfig, backbone_out_channels: int) -> nn.Module:
    """
    config.detection_head.type に応じて Head を返す。
    Phase 1 は "simple_bbox" のみ対応。
    """
```

### 3.5 Validation / Error Handling

- `build_detection_head` に未知の type: `ValueError`
- `targets` の BBox が `[x1, y1, x2, y2]` 形式でない（x1 > x2 等）: `ValueError`
- NMS 後に残る予測が 0 件: 空リスト `[]` を返す（エラーにしない）

### 3.6 Examples / Workflows

```python
# 学習時
backbone = build_backbone(config.model)
head = build_detection_head(config.model, backbone.out_channels)

features = backbone(images)          # [B, C, H, W] or [B, N, D]
loss = head.forward_train(features, targets)
loss.total_loss.backward()

# 推論時
head.eval()
with torch.no_grad():
    features = backbone(images)
    predictions = head.forward_eval(features)  # list[DetectionOutput]
```

---

## 4. Test Requirements

### 4.1 Acceptance Criteria

- `forward_train` が `DetectionLoss`（`total_loss`, `cls_loss`, `bbox_loss`）を返す
- `total_loss` が微分可能であること（`.backward()` でエラーが出ない）
- `forward_eval` が `list[DetectionOutput]` を返し、各 `boxes` が `[N, 4]` の正規化座標
- NMS 後に重複 BBox が除去されていること
- ViT 出力・ResNet 出力の両方を Head が受け付けられること

### 4.2 Test Matrix

| ID | Case | Given | When | Then |
|---|---|---|---|---|
| T1 | 学習 forward | バッチ features + targets | `forward_train()` | DetectionLoss が返る |
| T2 | loss 微分可能 | T1 の DetectionLoss | `.backward()` | エラーなし |
| T3 | 推論 forward | バッチ features | `forward_eval()` | list[DetectionOutput] |
| T4 | NMS 動作 | 重複 BBox が多い予測 | `forward_eval()` | 重複が除去されている |
| T5 | ViT 出力対応 | ViT [B,N,D] features | `forward_train()` | エラーなし |
| T6 | 予測 0 件 | score threshold で全除去 | `forward_eval()` | 空リスト [] |

### 4.3 Traceability

- 実装予定: `src/models/head/` または `ai_arch_test_image/models/head/`
- テスト予定: `tests/test_detection_head.py`

---

## 5. Open Issues / Decisions

### 5.1 Decisions

- Phase 1 は `simple_bbox` タイプの Head 1 種のみ実装する
- NMS は外部ライブラリを使わず自前実装する
- **Head アーキテクチャ: Anchor-free（FCOS スタイル）** に決定。各位置で `(l, t, r, b)` を直接予測する。アンカー設計不要で ViT との接続が自然。
- **ViT → Head 接続: Head 内で reshape のみ**。`[B, N, D]` → `[B, D, H', W']` に reshape してから Head に渡す。Neck なし。
- 損失関数: 分類は BCE（Sigmoid）、回帰は Smooth L1 / GIoU

### 5.2 Open Issues

- （解決済み）Head アーキテクチャ → Anchor-free (FCOS スタイル) に決定
- （解決済み）ViT 出力の reshape → Head 内で reshape のみに決定

---

## 6. TODO List

- [ ] SPEC: Head アーキテクチャ（Anchor-based / Anchor-free）の選択・確定
- [ ] SPEC: ViT 出力の reshape 仕様確定（backbone.md との調整）
- [ ] IMPL: `BBoxHead` クラスの実装
- [ ] IMPL: 自前 NMS の実装
- [ ] IMPL: `build_detection_head()` ファクトリ関数の実装
- [ ] TEST: `tests/test_detection_head.py` の作成

---

## 7. References

### 7.1 Upstream / Inputs

- `docs/spec/overview-req.md`（F1, F2）
- `docs/spec/phase1-scope.md`
- `docs/spec/overview-architecture.md`
- `docs/spec/plan/config.md`（ModelConfig.detection_head）

### 7.2 Related Specifications / Plan Modules

- `docs/spec/plan/backbone.md`（特徴マップを提供）
- `docs/spec/plan/training.md`（損失計算に使用）
- `docs/spec/plan/evaluation.md`（予測出力を評価に使用）
