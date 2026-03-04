# Steering Handbook（Monorepo Root Template）

`{{REPO_NAME}}`（モノレポ）全体で共有する基本方針と運用ルールをまとめたドキュメント。
仕様・実装・CI のいずれでも本書の指針を最優先で適用する。

（このテンプレートは別プロジェクトへコピーして利用する想定。`{{...}}` はプロジェクトに合わせて置換する。）

---

## 1. Purpose & Identity

- リポジトリ名: `{{REPO_NAME}}`
- 提供価値（1〜3行）: `{{ONE_LINE_VALUE}}`
- モノレポ構成の意図（任意）: `{{WHY_MONOREPO}}`

---

## 2. Directory & Naming（推奨）

- `docs/spec/`: モノレポ共通仕様（入口/ルール/共有仕様）
  - `docs/spec/specdoc-index-map.md`: モノレポの入口/索引（各プロジェクト入口へのリンク集）
  - `docs/spec/steering.md`: モノレポ運用ルール（本書）
  - `docs/spec/shared/`: 共有 SoT（任意。必要最小限）
- `{{PROJECTS_ROOT}}/<project>/`: 各プロジェクトのルート
  - `{{PROJECTS_ROOT}}/<project>/docs/spec/`: 各プロジェクト仕様（自己完結）
  - `{{PROJECTS_ROOT}}/<project>/docs/spec/specdoc-index-map.md`: プロジェクト仕様の入口
  - `{{PROJECTS_ROOT}}/<project>/docs/spec/steering.md`: プロジェクト運用ルール（本書に整合）

命名:
- `{{PROJECTS_ROOT}}/<project>` の命名規則: `{{PROJECT_DIR_NAMING}}`（例: `kebab-case`）
- 仕様ファイルの命名規則: `{{SPEC_NAMING}}`（例: `kebab-case.md`）

---

## 3. Build / Test Policy（任意）

- 各プロジェクトは `{{PROJECTS_ROOT}}/<project>/README.md` に「ビルド/実行/テストの入口」を記載する。
- ルートの CI は “全体” と “プロジェクト別” のどちらを回すかを明記する: `{{CI_SCOPE_POLICY}}`

---

## 4. Documentation Workflow（仕様運用）

- プロジェクト固有の仕様は `{{PROJECTS_ROOT}}/<project>/docs/spec/` に置き、他プロジェクトへ漏らさない（依存が必要なら “共有仕様” として抽出する）。
- 共有仕様（`docs/spec/shared/`）は増やしすぎない。追加前に “本当に共有すべきか” をレビューで確認する。
- 各プロジェクトは `{{PROJECTS_ROOT}}/<project>/docs/spec/specdoc-index-map.md` を入口として維持する（新規ドキュメント作成時は追記）。
- 新しいプロジェクトを追加したら、`docs/spec/specdoc-index-map.md` の `Projects` に入口リンクを追加する。

矛盾が起きた場合の優先順位（上ほど強い）:
- `docs/spec/steering.md`（運用ルール）
- `docs/spec/shared/*`（共有仕様。任意）
- `{{PROJECTS_ROOT}}/<project>/docs/spec/steering.md`（プロジェクト運用ルール）
- `{{PROJECTS_ROOT}}/<project>/docs/spec/overview-architecture.md`（プロジェクト横断方針）
- `{{PROJECTS_ROOT}}/<project>/docs/spec/base-style.md`（UI 基礎スタイル。UI がある場合）
- `{{PROJECTS_ROOT}}/<project>/docs/spec/plan/*.md`（縦割り仕様）

補足:
- `docs/spec/specdoc-index-map.md` は入口/索引であり、優先順位の SoT は本書とする。
