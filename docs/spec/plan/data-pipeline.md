# Data Pipeline Specification

Status: Draft
Owner: -
Last-Updated: 2026-03-03

COCO2017 データセットの読み込み・前処理・バッチ化を担う自前 DataLoader の仕様。
外部ライブラリ（torchvision.datasets 等）は使わず、COCO 形式 JSON と画像ファイルを直接扱う。

---

## 1. Purpose / Scope

- COCO2017 の BBox アノテーション（`instances_train2017.json`, `instances_val2017.json`）を読み込み、学習・評価に必要なバッチを提供する。
- Phase 1 では BBox（Object Detection）のみ対応。Instance Segmentation の mask 読み込みは Phase 2。
- 上位要求: `docs/spec/overview-req.md` F3, F4 / `docs/spec/phase1-scope.md` G1

---

## 2. Requirements

### 2.1 Functional Requirements

- **DP-01**: COCO2017 形式の JSON ファイルを読み込み、画像 ID・ファイルパス・アノテーション（BBox・カテゴリ）を取得できる
- **DP-02**: 画像ファイルを読み込み、RGB Tensor（`[3, H, W]`、`float32`、0〜1 正規化）に変換できる
- **DP-03**: BBox アノテーションを `[x_min, y_min, x_max, y_max]`（正規化なし、ピクセル座標）で取得できる
- **DP-04**: カテゴリ ID をゼロ始まり連番に再マッピングする（COCO のカテゴリ ID は不連続なため）
- **DP-05**: PyTorch `DataLoader` 互換の `Dataset` クラスを実装する
- **DP-06**: 複数枚画像のバッチをコラージュ（`collate_fn`）できる（画像サイズが異なる場合のパディング対応）
- **DP-07**: `subset_size` が指定された場合、固定シードで指定件数をランダム抽出する
- **DP-08**: 最小限の Augmentation（リサイズ・ランダム水平フリップ）を学習時に適用する。推論・評価時はリサイズのみ。

### 2.2 Non-Functional Requirements

- **再現性**: `subset_size` 使用時は設定 seed で同一サブセットが再現されること
- **外部依存最小化**: `pycocotools` は使わず JSON を直接パースする（評価 API 相当は Evaluator 側で自前実装）
- **メモリ**: 画像は遅延読み込み（`__getitem__` 呼び出し時）とし、全画像を事前ロードしない

---

## 3. Design Details

### 3.1 Concepts / Terminology

- **Annotation**: COCO 形式のアノテーション 1 件（`id`, `image_id`, `category_id`, `bbox` 等）
- **BBox**: `[x, y, width, height]`（COCO 形式）→ 内部では `[x_min, y_min, x_max, y_max]` に変換して扱う
- **Subset**: 固定シードで全データからランダム抽出した一部

### 3.2 Data Structures

```python
@dataclass
class Annotation:
    bbox: list[float]       # [x_min, y_min, x_max, y_max] ピクセル座標
    category_id: int        # ゼロ始まり再マッピング済み
    image_id: int

@dataclass
class Sample:
    image: Tensor           # [3, H, W] float32 0-1
    boxes: Tensor           # [N, 4] float32 ピクセル座標
    labels: Tensor          # [N] int64 ゼロ始まり
    image_id: int
```

### 3.3 State Model / Lifecycle

1. `COCODataset.__init__`: JSON を読み込み、画像 ID リスト・アノテーション辞書を構築
2. サブセット指定時: seed で `random.sample` してサブセット ID リストを作成
3. `__getitem__`: 画像ファイル読み込み → Augmentation → Tensor 変換 → `Sample` 返却
4. `collate_fn`: バッチ内の画像を指定サイズにパディング・スタックし、boxes/labels はリストのまま返す

### 3.4 API / Behavior Specification

```python
class COCODataset(torch.utils.data.Dataset):
    def __init__(
        self,
        root: str,
        annotation_path: str,
        image_size: tuple[int, int],
        transform: Callable | None = None,
        subset_size: int | None = None,
        seed: int = 42,
    ): ...

    def __len__(self) -> int: ...

    def __getitem__(self, idx: int) -> Sample: ...


def coco_collate_fn(batch: list[Sample]) -> dict[str, Any]:
    """
    バッチリストを images Tensor と targets リストに変換する。
    Returns:
        {
          "images": Tensor [B, 3, H, W],
          "targets": list[{"boxes": Tensor [N,4], "labels": Tensor [N]}]
        }
    """
```

### 3.5 Validation / Error Handling

- JSON ファイルが存在しない: `FileNotFoundError`
- 画像ファイルが存在しない: ログ警告を出してスキップ（壊れた画像に対する堅牢性）
- BBox が画像範囲外にクリップされる場合: `[0, 0, W, H]` にクリップして扱う

### 3.6 Examples / Workflows

```python
dataset = COCODataset(
    root="/data/coco2017/train2017",
    annotation_path="/data/coco2017/annotations/instances_train2017.json",
    image_size=(640, 640),
    subset_size=5000,
    seed=42,
)
loader = DataLoader(dataset, batch_size=8, collate_fn=coco_collate_fn)
for batch in loader:
    images = batch["images"]   # [8, 3, 640, 640]
    targets = batch["targets"] # list of dicts
```

---

## 4. Test Requirements

### 4.1 Acceptance Criteria

- `COCODataset` が正常に初期化され、`len()` が正しい件数を返す
- `__getitem__` が `Sample` を返し、`image` が `[3, H, W]` の `float32` Tensor である
- `boxes` が `[x_min, y_min, x_max, y_max]` 形式でピクセル座標であること
- `subset_size=N, seed=42` で2回呼んだとき同一インデックス列を返す（再現性）
- `collate_fn` でバッチが正しくスタックされる

### 4.2 Test Matrix

| ID | Case | Given | When | Then |
|---|---|---|---|---|
| T1 | 正常読み込み | 有効な COCO JSON + 画像 | `__getitem__(0)` | Sample.image shape が [3,H,W] |
| T2 | BBox 変換 | COCO [x,y,w,h] アノテーション | `__getitem__` | boxes が [x1,y1,x2,y2] 形式 |
| T3 | サブセット再現性 | subset_size=100, seed=42 | 2 回初期化して index 比較 | 同一 index 列 |
| T4 | collate_fn | 異なるサイズの Sample リスト | `coco_collate_fn(batch)` | images が [B,3,H,W] にパディング済み |
| T5 | カテゴリ再マッピング | COCO カテゴリ ID (不連続) | `__getitem__` | labels が 0〜79 の連番 |

### 4.3 Traceability

- 実装予定: `src/data/` または `ai_arch_test_image/data/`
- テスト予定: `tests/test_data_pipeline.py`

---

## 5. Open Issues / Decisions

### 5.1 Decisions

- `pycocotools` は使わない（依存最小化）
- BBox は内部的に `[x_min, y_min, x_max, y_max]`（ピクセル座標）に統一する

### 5.2 Open Issues

- Augmentation の種類・強度（Phase 1 は最小限の flip + resize に絞る予定）
- マルチプロセス DataLoader の worker 数のデフォルト値

---

## 6. TODO List

- [ ] SPEC: Augmentation 詳細（flip 確率・リサイズ補間方法）の確定
- [ ] IMPL: `COCODataset` クラスの実装
- [ ] IMPL: `coco_collate_fn` の実装
- [ ] IMPL: カテゴリ ID 再マッピングの実装
- [ ] TEST: `tests/test_data_pipeline.py` の作成（小さなモック JSON で動作確認）

---

## 7. References

### 7.1 Upstream / Inputs

- `docs/spec/overview-req.md`（F3, F4）
- `docs/spec/phase1-scope.md`
- `docs/spec/overview-architecture.md`
- `docs/spec/plan/config.md`（DatasetConfig）

### 7.2 Related Specifications / Plan Modules

- `docs/spec/plan/training.md`（DataLoader を消費）
- `docs/spec/plan/evaluation.md`（評価時にも使用）
