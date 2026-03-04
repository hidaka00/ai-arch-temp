# Overview Architecture

本書（`docs/spec/overview-architecture.md`）は、プロジェクト全体に横断して効く **アーキテクチャ方針の SoT** とする。
個別機能・モジュールの縦割り仕様は `docs/spec/plan/*.md` に置き、本書の制約と整合させる。

---

## 0. Meta

- Project: `ai-arch-test-image`
- Status: Draft
- Owner: -
- Last-Updated: 2026-03-03

---

## 1. Purpose / Scope（目的・対象範囲）

- 目的: 新しい画像認識アーキテクチャを ViT・ResNet と同一条件で比較できる研究用フレームワークの境界・責務・依存方向を固定する
- 本書が決めること（横断）:
  - 境界と責務の原則
  - 依存方向と層（レイヤ）ルール
  - 主要コンポーネントとインターフェースの切り方
  - 横断的な品質属性（再現性・外部依存最小化）
- 本書が決めないこと（縦割りへ委譲）: 各コンポーネントの内部アルゴリズム・API シグネチャ詳細・テスト要件（`docs/spec/plan/*.md` 参照）

---

## 2. Architectural Principles（原則）

- **外部依存最小化**: データローダー・評価関数は外部ライブラリに依存せず自前実装とする。許可する依存は PyTorch・NumPy・PyYAML・Pillow のみ。
- **YAML 駆動の設定管理**: モデルアーキテクチャ・学習設定・レイヤパラメータはすべて YAML で管理し、コード変更なしに切り替えられる。
- **再現性の担保**: 固定シードと YAML 設定で同一実験が再現できること。大規模実験管理基盤は持たない。
- **比較可能性の維持**: バックボーンを差し替えても評価条件（データ・指標・epoch 数）が変わらない構造にする。
- **拡張性**: 新しいバックボーン・Head は登録規約に従ってコードを追加するだけで組み込める。

---

## 3. System Context（外部との境界）

### 3.1 Actors / External Systems

- **User / Operator**: ML エンジニア・研究者。CLI からスクリプトを実行する。
- **External Systems**:
  - COCO2017 データセット（ローカルディスク上のファイル群）
  - ローカル GPU 環境（PyTorch CUDA）

### 3.2 External Interfaces（外部 I/F の種類）

- CLI エントリポイント: `scripts/train.py`, `scripts/evaluate.py`
- 設定 I/F: YAML ファイル（`configs/*.yaml`）→ `docs/spec/plan/config.md`
- データ I/F: COCO 形式 JSON + 画像ファイル → `docs/spec/plan/data-pipeline.md`
- 出力: チェックポイントファイル（`.pth`）、評価結果（標準出力 / ログファイル）

---

## 4. Diagrams（Mermaid）

### 4.1 System Context

```mermaid
flowchart LR
  user[ML エンジニア・研究者]
  coco[COCO2017 データセット]
  gpu[GPU 環境]
  sys[ai-arch-test-image]

  user -- YAML 設定 + CLI --> sys
  coco -- 画像・アノテーション --> sys
  gpu <--> sys
  sys -- チェックポイント・評価結果 --> user
```

### 4.2 Components

```mermaid
flowchart TB
  subgraph sys[ai-arch-test-image]
    cfg[Config Loader\nYAML → dataclass]
    dp[Data Pipeline\nCOCO DataLoader + Augmentation]
    bb[Backbone\nViT / ResNet]
    head[Detection Head\nBBox / Segmentation]
    trainer[Trainer\n学習ループ + チェックポイント]
    eval[Evaluator\nmAP / FPS / Epoch]
  end

  cfg --> trainer
  cfg --> dp
  cfg --> bb
  cfg --> head
  dp --> trainer
  bb --> head
  head --> trainer
  trainer --> eval
```

### 4.3 Dependency Direction

```mermaid
flowchart LR
  cfg[Config Layer] --> core[Core Layer\nBackbone / Head / DataPipeline]
  core --> runtime[Runtime Layer\nTrainer / Evaluator]
```

### 4.4 Training Sequence

```mermaid
sequenceDiagram
  participant U as ユーザー
  participant T as Trainer
  participant D as DataLoader
  participant M as Model (Backbone + Head)
  participant E as Evaluator

  U->>T: train.py --config xxx.yaml
  T->>D: データ読み込み（バッチ）
  D-->>T: images, annotations
  T->>M: forward(images)
  M-->>T: predictions
  T->>T: 損失計算 + バックプロパゲーション
  T->>T: ベストモデル判定 → チェックポイント保存
  T->>E: evaluate(predictions, annotations)
  E-->>T: mAP / FPS
  T-->>U: 評価結果出力
```

---

## 5. Components & Boundaries（コンポーネントと境界）

### 5.1 Components（一覧）

| Component | Responsibility | Owns Data | Provides | Depends On |
|---|---|---|---|---|
| `Config Loader` | YAML を読み込み設定オブジェクト化 | YAML 設定 | 設定 dataclass | PyYAML |
| `Data Pipeline` | COCO データセット読み込み・前処理・バッチ化 | 画像・アノテーション | DataLoader イテレータ | PyTorch, NumPy, Pillow |
| `Backbone` | 画像の特徴マップ抽出（ViT / ResNet） | モデル重み | 特徴マップ（Tensor） | PyTorch |
| `Detection Head` | 特徴マップから BBox / Mask を予測 | モデル重み | 予測結果（BBox / Mask） | PyTorch, Backbone |
| `Trainer` | 学習ループ・損失計算・チェックポイント管理 | チェックポイント | 学習済みモデル | PyTorch, DataPipeline, Model |
| `Evaluator` | mAP・FPS・推論時間の計算・出力 | - | 評価メトリクス | PyTorch, NumPy |

### 5.2 Boundary Rules（境界ルール）

- Backbone は Detection Head の詳細を知らない（Head は Backbone の出力 Tensor だけを受け取る）
- DataPipeline は Model の詳細を知らない（画像 + アノテーション Tensor を返すだけ）
- Trainer は Config から生成された設定オブジェクトのみを介してコンポーネントを組み立てる
- 評価ロジック（mAP 計算等）は Trainer から独立した Evaluator に置き、学習ループから分離する

---

## 6. Dependency Direction（依存方向・レイヤ）

### 6.1 Layering

- `Config Layer` → `Core Layer（Backbone / Head / DataPipeline）` → `Runtime Layer（Trainer / Evaluator）`

### 6.2 Allowed / Forbidden Dependencies

- **Allowed**: 上位レイヤ → 下位レイヤへの依存（Config → Core → Runtime は禁止、Runtime → Core → Config は可）
- **Forbidden**: Backbone が Head に依存すること / DataPipeline が Model に依存すること / 外部検出フレームワーク（detectron2 等）への依存

---

## 7. Cross-Cutting Concerns（横断関心事）

### 7.1 Observability

- Logs: 学習ループの各 epoch の損失・mAP を標準出力とログファイルに記録する
- Metrics: epoch ごとの train loss、validation mAP、FPS を出力する
- Tracing: 詳細なプロファイリングは Phase 1 スコープ外（必要に応じて PyTorch Profiler を任意で使用可）

### 7.2 Security

- ローカル研究用途のため、セキュリティ要件は Phase 1 では考慮しない

### 7.3 Compatibility / Versioning

- Python 3.10+、PyTorch 2.x を前提とする
- YAML スキーマの破壊的変更は `docs/spec/plan/config.md` に変更理由を記録する

---

## 8. Decisions（確定事項）

| Date | Decision | Rationale |
|---|---|---|
| 2026-03-03 | データローダー・評価関数を外部ライブラリに頼らず自前実装 | 依存最小化 + 実装理解の深化 |
| 2026-03-03 | COCO 形式に固定（COCO2017 のみ） | スコープ管理・比較条件の統一 |
| 2026-03-03 | ViT・ResNet は外部実装を使わず自前再現実装 | アーキテクチャ比較の公平性・研究目的 |
| 2026-03-03 | 実験管理基盤（MLflow 等）は持たない。YAML + 固定シードで再現性担保 | シンプル設計優先 |

---

## 9. Open Issues（未決事項）

- バックボーンの登録規約（レジストリパターン or 直接 import）の詳細設計
- ViT の入力解像度と Patch Size のデフォルト値
- Detection Head のアーキテクチャ（Anchor-based vs Anchor-free）の選択
- 事前学習済み重みのロードを Phase 2 でどの程度サポートするか

---

## 10. References

- Index: `docs/spec/specdoc-index-map.md`
- Overview Requirements: `docs/spec/overview-req.md`
- Phase 1 Scope: `docs/spec/phase1-scope.md`
- Plan Modules: `docs/spec/plan/*.md`
- 目標定義元: `docs/ai-arch-test-image-goals.md`
