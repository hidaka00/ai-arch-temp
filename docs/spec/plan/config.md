# Config Specification

Status: Draft
Owner: -
Last-Updated: 2026-03-03

YAML 設定ファイルのスキーマ・読み込み規約・バリデーション仕様をまとめる Plan Module。
フレームワーク全体の設定の SoT であり、モデル・データ・学習・評価の切り替えはすべてここを経由する。

---

## 1. Purpose / Scope

- YAML ファイル一枚でモデルアーキテクチャ・学習設定・レイヤパラメータ・タスク種別を切り替えられる設定管理機構を定義する。
- YAML を変えるだけで同一データ・同一評価条件での比較実験が成立すること。
- 上位要求: `docs/spec/overview-req.md` F6, F7 / `docs/spec/phase1-scope.md` G1〜G3

---

## 2. Requirements

### 2.1 Functional Requirements

- **CR-01**: YAML ファイルを読み込み、設定オブジェクト（dataclass または dict）として返す
- **CR-02**: `task` フィールドで `bbox` / `segmentation` を切り替えられる（Phase 1 は `bbox` のみ）
- **CR-03**: `model.backbone` フィールドでバックボーン種別（`vit` / `resnet` 等）を指定できる
- **CR-04**: モデルのレイヤパラメータ（例: ViT の `patch_size`, `num_heads`; ResNet の `layers`）を YAML で変更できる
- **CR-05**: `dataset.root`, `dataset.annotation_path` でデータセットパスを指定できる
- **CR-06**: `training.seed` で乱数シードを固定できる
- **CR-07**: `training.max_epochs`, `training.batch_size`, `training.lr` 等の学習ハイパーパラメータを指定できる
- **CR-08**: `training.subset_size`（または `training.subset_fraction`）で少データ学習（デフォルト比較用）を設定できる
- **CR-09**: 必須フィールドが欠落している場合は読み込み時にエラーを返す

### 2.2 Non-Functional Requirements

- **再現性**: seed を含む設定が完全に YAML に記録されていること
- **可読性**: キー名は `snake_case`、ネスト深さは最大 3 階層までを目安にする
- **拡張性**: 新しいモデルや Head が追加されても既存 YAML の破壊的変更が不要な設計にする

---

## 3. Design Details

### 3.1 Concepts / Terminology

- **Config**: YAML ファイルを読み込んだ設定オブジェクト（1 実験 = 1 YAML）
- **Subset**: 少 epoch・少データでの比較実験のために COCO2017 からランダム抽出するサブセット

### 3.2 YAML スキーマ（想定）

```yaml
# ai-arch-test-image config schema

# タスク種別: bbox | segmentation
task: bbox

# データセット設定
dataset:
  name: coco2017
  root: /path/to/coco2017
  annotation_train: annotations/instances_train2017.json
  annotation_val: annotations/instances_val2017.json
  subset_size: 5000            # null で全データ使用
  image_size: [640, 640]       # [H, W]

# モデル設定
model:
  backbone: vit                # vit | resnet
  vit:
    image_size: 640
    patch_size: 16
    num_layers: 12
    num_heads: 8
    hidden_dim: 768
    mlp_dim: 3072
  resnet:
    variant: resnet50          # resnet18 | resnet34 | resnet50 | resnet101
    layers: [3, 4, 6, 3]       # 各ステージのブロック数（ResNet50 デフォルト）
  detection_head:
    type: simple_bbox          # Phase 1 固定
    num_classes: 80            # COCO クラス数

# 学習設定
training:
  max_epochs: 12
  batch_size: 8
  lr: 1e-4
  weight_decay: 1e-4
  optimizer: adamw             # adam | adamw | sgd
  lr_scheduler: cosine         # cosine | step | none
  seed: 42
  checkpoint_dir: checkpoints/
  save_best_only: true         # true: ベストモデルのみ保存

# 評価設定
evaluation:
  batch_size: 8
  metrics: [map, fps]
```

### 3.3 State Model / Lifecycle

1. YAML ファイルを読み込む
2. 必須フィールドのバリデーション
3. 設定オブジェクト（dataclass）に変換して返す
4. 各コンポーネント（DataPipeline, Backbone, Head, Trainer）が設定オブジェクトを受け取り初期化

### 3.4 API / Behavior Specification

```python
# 想定インターフェース
def load_config(path: str) -> Config:
    """
    YAML ファイルを読み込んで Config オブジェクトを返す。
    必須フィールド欠落時は ConfigValidationError を送出する。
    """

@dataclass
class Config:
    task: str           # "bbox" | "segmentation"
    dataset: DatasetConfig
    model: ModelConfig
    training: TrainingConfig
    evaluation: EvaluationConfig
```

### 3.5 Validation / Error Handling

- 必須フィールド欠落: `ConfigValidationError` を送出し、欠落フィールド名を明示する
- 不正な列挙値（例: `task: classification`）: `ConfigValidationError` を送出する
- ファイルが存在しない: `FileNotFoundError` をそのまま伝播する

---

## 4. Test Requirements

### 4.1 Acceptance Criteria

- 正常な YAML を渡すと Config オブジェクトが返る
- `task`, `model.backbone` の不正値で `ConfigValidationError` が出る
- 必須フィールドが欠けた YAML で `ConfigValidationError` が出る
- `subset_size: null` のとき全データ利用を意味する（None として扱われる）

### 4.2 Test Matrix

| ID | Case | Given | When | Then |
|---|---|---|---|---|
| T1 | 正常系（ViT） | 完全な vit_bbox.yaml | `load_config()` | Config オブジェクトが返る |
| T2 | 正常系（ResNet） | 完全な resnet_bbox.yaml | `load_config()` | Config オブジェクトが返る |
| T3 | 必須フィールド欠落 | `task` フィールドなし | `load_config()` | `ConfigValidationError` |
| T4 | 不正 backbone | `model.backbone: bert` | `load_config()` | `ConfigValidationError` |
| T5 | ファイル不在 | 存在しないパス | `load_config()` | `FileNotFoundError` |
| T6 | subset_size null | `subset_size: null` | `load_config()` | `config.dataset.subset_size is None` |

### 4.3 Traceability

- 実装予定: `src/config/` または `ai_arch_test_image/config/`
- テスト予定: `tests/test_config.py`

---

## 5. Open Issues / Decisions

### 5.1 Decisions

- YAML スキーマは dataclass で型付けする（dict 直渡しは避ける）

### 5.2 Open Issues

- `backbone` フィールドの列挙型は Enum にするか文字列バリデーションにするか
- 新しい Detection Head を追加する際の YAML スキーマ拡張規約

---

## 6. TODO List

- [ ] SPEC: 必須フィールド一覧の確定（全コンポーネントのレビュー後）
- [ ] IMPL: `load_config()` と Config dataclass の実装
- [ ] IMPL: YAML バリデーションロジックの実装
- [ ] IMPL: `configs/vit_bbox.yaml` と `configs/resnet_bbox.yaml` の作成
- [ ] TEST: `tests/test_config.py` の作成

---

## 7. References

### 7.1 Upstream / Inputs

- `docs/spec/overview-req.md`（F6, F7）
- `docs/spec/phase1-scope.md`
- `docs/spec/steering.md`
- `docs/spec/overview-architecture.md`

### 7.2 Related Specifications / Plan Modules

- `docs/spec/plan/data-pipeline.md`（DatasetConfig を消費）
- `docs/spec/plan/backbone.md`（ModelConfig を消費）
- `docs/spec/plan/training.md`（TrainingConfig を消費）
- `docs/spec/plan/evaluation.md`（EvaluationConfig を消費）
