# Steering Handbook（Template）

`{{PROJECT_NAME}}` 全体で共有する基本方針と運用ルールをまとめたドキュメント。
仕様・実装・CI のいずれでも本書の指針を最優先で適用する。

## 1. Purpose & Identity

- プロジェクト名: `{{PROJECT_NAME}}`
- 提供価値（1〜3行）: `{{ONE_LINE_VALUE}}`
- 公開インターフェース方針（例）:
  - 公開 API は `{{PUBLIC_API_STYLE}}`（例: C API / REST API / gRPC）で固定する
  - 内部実装は `{{IMPLEMENTATION_LANGUAGE}}`（例: C++ / Rust / Go）を採用する

## 2. Directory & Naming

- `docs/spec/`: 仕様
- `docs/spec/overview-architecture.md`: 横断アーキテクチャ方針（SoT）
- `docs/spec/base-style.md`: UI 基礎スタイル（SoT。UI がある場合）
- `docs/spec/plan/`: 縦割り仕様（SoT）
- `docs/guide/`: 利用者向けガイド/スキーマ（運用・How-To・生成物の仕様）
- `docs/spec/specdoc-index-map.md`: 入口/索引。新規ドキュメントを追加したら追記する
- `{{SOURCE_LAYOUT}}`: ソースコード構成（例: `include/`, `src/`, `tests/`）

命名:
- 公開 API の命名規則: `{{PUBLIC_API_NAMING}}`
- 内部コードの命名規則: `{{INTERNAL_NAMING}}`

## 3. Build / Test Policy（任意）

- ビルド/実行の入口コマンド: `{{BUILD_COMMANDS}}`
- CI の必須チェック: `{{CI_REQUIRED_CHECKS}}`
- 警告/静的解析/フォーマットの運用: `{{LINT_FORMAT_POLICY}}`

## 4. Documentation Workflow

- 横断方針の SoT は `docs/spec/overview-architecture.md`、縦割り仕様の SoT は `docs/spec/plan/*.md` に集約し、他ファイルはリンクで繋ぐ。
- `docs/spec/overview-architecture.md` は「方針（policy/constitution）」として扱い、以降の縦割り仕様は本書に **整合** させる（詳細契約は plan 側で確定する）。
- UI がある場合、見た目/コンポーネント/アクセシビリティ基準の SoT は `docs/spec/base-style.md` とし、画面別の UI 要件は `docs/spec/plan/ui-design.md` にまとめる。
- 実装を始める前に `docs/spec/implementation-phase.md` に「着手予定メモ（Plan/受け入れ条件/想定成果物）」を残し、完了後に実パスへ置換する。
- 新しい plan/spec を追加したら `docs/spec/specdoc-index-map.md` にリンクを追加する。

## 5. Review / Decision Rules（任意）

- 仕様変更は該当する仕様の SoT（`docs/spec/overview-architecture.md` または `docs/spec/plan/*.md`）に入れてレビューする（コード先行を避ける）。
- 重要な意思決定は該当する仕様の `Decisions` に残す（横断は `docs/spec/overview-architecture.md`、縦割りは `docs/spec/plan/*.md`）。

矛盾が起きた場合の優先順位（上ほど強い）:
- `docs/spec/steering.md`（運用ルール）
- `docs/spec/overview-architecture.md`（横断方針）
- `docs/spec/base-style.md`（UI 基礎スタイル。UI がある場合）
- `docs/spec/plan/*.md`（縦割り仕様）

補足:
- `docs/spec/specdoc-index-map.md` は入口/索引であり、優先順位の SoT は本書とする。
