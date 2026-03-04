# Steering Handbook

`ai-arch-test-image` 全体で共有する基本方針と運用ルールをまとめたドキュメント。
仕様・実装・CI のいずれでも本書の指針を最優先で適用する。

## 1. Purpose & Identity

- プロジェクト名: `ai-arch-test-image`
- 提供価値: PyTorch ベースの画像物体検出フレームワーク。YAML 設定切り替えで ViT・ResNet 等のアーキテクチャを同一条件で比較・検証できる研究用基盤。
- 公開インターフェース方針:
  - エントリポイントは Python スクリプト（`train.py`, `evaluate.py`）
  - モデル・学習設定はすべて YAML ファイルで管理する
  - 内部実装言語: Python（PyTorch）

## 2. Directory & Naming

- `docs/spec/`: 仕様
- `docs/spec/overview-architecture.md`: 横断アーキテクチャ方針（SoT）
- `docs/spec/plan/`: 縦割り仕様（SoT）
- `docs/spec/specdoc-index-map.md`: 入口/索引。新規ドキュメントを追加したら追記する
- ソースコード構成（予定）:
  - `src/` または `ai_arch_test_image/`: フレームワーク本体
  - `configs/`: YAML 設定ファイル
  - `tests/`: テスト
  - `scripts/`: 学習・評価スクリプト（`train.py`, `evaluate.py`）

命名:
- Python コード: `snake_case`（クラス名は `PascalCase`）
- YAML キー: `snake_case`
- ファイル名: `snake_case`

## 3. Build / Test Policy

- 実行環境: Python 3.10+、PyTorch（バージョンは `requirements.txt` で固定）
- 学習の入口コマンド: `python scripts/train.py --config configs/<name>.yaml`
- 評価の入口コマンド: `python scripts/evaluate.py --config configs/<name>.yaml`
- テスト実行: `pytest tests/`
- 外部依存は最小限に保ち、データローダー・評価関数は自前実装とする
- 許可する主な外部依存: PyTorch、NumPy、PyYAML、Pillow（画像読み込み）
- 禁止する依存: torchvision のデータセット/モデル実装、detectron2、mmdetection 等の検出フレームワーク

## 4. Documentation Workflow

- 横断方針の SoT は `docs/spec/overview-architecture.md`、縦割り仕様の SoT は `docs/spec/plan/*.md` に集約し、他ファイルはリンクで繋ぐ。
- `docs/spec/overview-architecture.md` は「方針（policy/constitution）」として扱い、縦割り仕様は本書に整合させる。
- 実装を始める前に `docs/spec/implementation-phase.md` に「着手予定メモ」を残し、完了後に実パスへ置換する。
- 新しい plan/spec を追加したら `docs/spec/specdoc-index-map.md` にリンクを追加する。

## 5. Review / Decision Rules

- 仕様変更は該当する仕様の SoT（`docs/spec/overview-architecture.md` または `docs/spec/plan/*.md`）に入れてレビューする（コード先行を避ける）。
- 重要な意思決定は該当する仕様の `Decisions` に残す（横断は `docs/spec/overview-architecture.md`、縦割りは `docs/spec/plan/*.md`）。

矛盾が起きた場合の優先順位（上ほど強い）:
- `docs/spec/steering.md`（運用ルール）
- `docs/spec/overview-architecture.md`（横断方針）
- `docs/spec/plan/*.md`（縦割り仕様）

補足:
- `docs/spec/specdoc-index-map.md` は入口/索引であり、優先順位の SoT は本書とする。
