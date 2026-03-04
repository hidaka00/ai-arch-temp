# Backbone Specification

Status: Draft
Owner: -
Last-Updated: 2026-03-03

ViT（Vision Transformer）および ResNet のベースライン自前実装仕様。
外部の実装済みアーキテクチャは使わず、論文準拠で再現実装する。YAML でパラメータを変更できる。

---

## 1. Purpose / Scope

- ViT・ResNet を外部ライブラリに依存せず自前コードで実装し、比較ベースラインとして提供する。
- YAML の `model.backbone` / `model.vit` / `model.resnet` セクションでパラメータを切り替えられる。
- Backbone は画像 Tensor を受け取り、Detection Head が消費する特徴マップを出力する。
- 上位要求: `docs/spec/overview-req.md` F5, F6 / `docs/spec/phase1-scope.md` G2

---

## 2. Requirements

### 2.1 Functional Requirements

- **BB-01**: `ViT` クラスを自前コードで実装する（外部の torchvision.models 等は使わない）
- **BB-02**: `ResNet` クラスを自前コードで実装する（外部の torchvision.models 等は使わない）
- **BB-03**: 両 Backbone は `forward(images: Tensor) -> Tensor` の共通インターフェースを持つ
- **BB-04**: ViT のハイパーパラメータ（`patch_size`, `num_layers`, `num_heads`, `hidden_dim`, `mlp_dim`）を YAML で変更できる
- **BB-05**: ResNet のバリアント（`resnet18` / `resnet34` / `resnet50` / `resnet101`）と各ステージのブロック数を YAML で変更できる
- **BB-06**: Backbone はファクトリ関数（または Registry パターン）で名前から生成できる
- **BB-07**: ViT は事前学習済み重みのロードを将来サポートできる構造にする（Phase 1 では実装不要）

### 2.2 Non-Functional Requirements

- **外部依存なし**: Backbone の実装に torchvision や timm は使わない
- **テスト可能性**: 小さなパラメータ設定（小さい `hidden_dim` 等）でも動作し、ユニットテストが高速に走る
- **比較公平性**: ViT と ResNet が同じ入力 Tensor → 出力 Tensor のインターフェースを持つ

---

## 3. Design Details

### 3.1 Concepts / Terminology

- **Backbone**: 画像から特徴マップを抽出するモジュール。Neck/Head への入力を提供する。
- **FPN（Feature Pyramid Network）**: Phase 1 スコープ外。将来的に Multi-scale 特徴を提供する場合に追加。
- **Patch Embedding（ViT）**: 画像を固定サイズパッチに分割し、線形投影する処理。
- **Residual Block（ResNet）**: skip connection を持つ畳み込みブロック。Bottleneck と Basic の 2 種類。

### 3.2 Data Structures

```python
class Backbone(nn.Module, ABC):
    """全バックボーンの抽象基底クラス"""
    @abstractmethod
    def forward(self, x: Tensor) -> Tensor:
        """
        Args:
            x: [B, 3, H, W] float32 0-1 正規化済み画像
        Returns:
            feature_map: [B, C, H', W']（ResNet）または [B, N, D]（ViT）
        """

class ViT(Backbone):
    def __init__(
        self,
        image_size: int,
        patch_size: int,
        num_layers: int,
        num_heads: int,
        hidden_dim: int,
        mlp_dim: int,
        dropout: float = 0.0,
    ): ...

class ResNet(Backbone):
    def __init__(
        self,
        layers: list[int],   # 各ステージのブロック数（例: [3,4,6,3] for ResNet50）
        block_type: str,     # "basic" | "bottleneck"
    ): ...
```

### 3.3 State Model / Lifecycle

1. `build_backbone(config: ModelConfig) -> Backbone`: YAML 設定から Backbone を生成
2. `Backbone.forward(images)`: 学習・推論時に呼び出される
3. 将来: `Backbone.load_pretrained(path)` で重みをロード（Phase 1 では未実装）

### 3.4 API / Behavior Specification

```python
def build_backbone(config: ModelConfig) -> Backbone:
    """
    config.backbone の値に応じて ViT または ResNet インスタンスを返す。
    未知の backbone 名の場合は ValueError を送出する。
    """
```

**ViT の出力形状**:
- 入力: `[B, 3, H, W]`
- 出力: `[B, (H/patch_size)*(W/patch_size), hidden_dim]`（CLS token を除く patch token）
- Detection Head は ViT 出力を `[B, C, H', W']` に reshape して使う

**ResNet の出力形状**:
- 入力: `[B, 3, H, W]`
- 出力: `[B, C_out, H//32, W//32]`（最終ステージの特徴マップ）

### 3.5 Validation / Error Handling

- `build_backbone` に未知の backbone 名: `ValueError`
- YAML のパラメータが不正（例: `num_heads` が `hidden_dim` の約数でない）: 初期化時に `ValueError`

### 3.6 Examples / Workflows

```python
# ViT バックボーン生成例
config = load_config("configs/vit_bbox.yaml")
backbone = build_backbone(config.model)
images = torch.randn(2, 3, 640, 640)
features = backbone(images)  # [2, 1600, 768]（patch_size=16, hidden_dim=768）

# ResNet バックボーン生成例
config = load_config("configs/resnet_bbox.yaml")
backbone = build_backbone(config.model)
features = backbone(images)  # [2, 2048, 20, 20]（ResNet50, input 640）
```

---

## 4. Test Requirements

### 4.1 Acceptance Criteria

- ViT forward pass が `[B, N, D]` の Tensor を返す（B, N=パッチ数, D=hidden_dim）
- ResNet forward pass が `[B, C, H//32, W//32]` の Tensor を返す
- `build_backbone("vit", ...)` が ViT インスタンスを、`build_backbone("resnet", ...)` が ResNet インスタンスを返す
- 未知の backbone 名で `ValueError` が出る
- 小パラメータ設定（`hidden_dim=64`, `num_layers=2`）でも forward が通る

### 4.2 Test Matrix

| ID | Case | Given | When | Then |
|---|---|---|---|---|
| T1 | ViT forward | batch [2,3,640,640], patch_size=16 | `forward()` | 出力 [2, 1600, 768] |
| T2 | ResNet50 forward | batch [2,3,640,640] | `forward()` | 出力 [2, 2048, 20, 20] |
| T3 | ResNet18 forward | batch [2,3,640,640] | `forward()` | 出力 [2, 512, 20, 20] |
| T4 | build_backbone 正常 | config.backbone="vit" | `build_backbone()` | ViT インスタンス |
| T5 | build_backbone 異常 | config.backbone="bert" | `build_backbone()` | `ValueError` |
| T6 | 小パラメータ ViT | hidden_dim=64, num_layers=2 | `forward()` | エラーなし |

### 4.3 Traceability

- 実装予定: `src/models/backbone/` または `ai_arch_test_image/models/backbone/`
- テスト予定: `tests/test_backbone.py`

---

## 5. Open Issues / Decisions

### 5.1 Decisions

- ViT・ResNet は torchvision/timm を使わず自前実装とする（比較の公平性・研究目的）
- Backbone の共通インターフェースは抽象基底クラス `Backbone(nn.Module)` で定義する

### 5.2 Open Issues

- （解決済み）ViT 出力の受け渡し → Head 内で `[B,N,D]→[B,D,H',W']` reshape のみ（Neck なし）
- ResNet の FPN 追加タイミング（Phase 2 候補）
- 事前学習済み重みのロードをいつ実装するか（将来対応）
- ViT の位置エンコーディング: 学習可能（learnable）に決定

---

## 6. TODO List

- [ ] SPEC: ViT 出力 → Detection Head の reshape 仕様確定
- [ ] IMPL: `ViT` クラスの実装（Patch Embedding, Transformer Block, MLP）
- [ ] IMPL: `ResNet` クラスの実装（BasicBlock, Bottleneck, 各バリアント）
- [ ] IMPL: `build_backbone()` ファクトリ関数の実装
- [ ] TEST: `tests/test_backbone.py` の作成

---

## 7. References

### 7.1 Upstream / Inputs

- `docs/spec/overview-req.md`（F5, F6）
- `docs/spec/phase1-scope.md`
- `docs/spec/overview-architecture.md`
- `docs/spec/plan/config.md`（ModelConfig）

### 7.2 Related Specifications / Plan Modules

- `docs/spec/plan/detection-head.md`（Backbone 出力を消費）
- `docs/spec/plan/training.md`（Backbone を学習ループ内で使用）
