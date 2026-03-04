# Documentation Index（Monorepo Root Template）

本ファイル（`docs/spec/specdoc-index-map.md`）を **モノレポ全体の入口** とし、ここから各プロジェクトの仕様入口へ辿れるようにする。

モノレポでは、原則として「プロジェクトごとの仕様はプロジェクト配下で自己完結」させる:
- 各プロジェクトの SoT（要求/スコープ/横断方針/plan/進捗）は `{{PROJECTS_ROOT}}/<project>/docs/spec/` に置く
- モノレポ横断の共通方針や共通仕様が必要な場合のみ、`docs/spec/shared/` に置く

（このテンプレートは別プロジェクトへコピーして利用する想定。`{{...}}` はプロジェクトに合わせて置換する。）

---

## 1. Directory Convention（推奨構成）

- モノレポ入口: `docs/spec/specdoc-index-map.md`（本ファイル）
- モノレポ共通ルール: `docs/spec/steering.md`
- モノレポ共通仕様（任意）: `docs/spec/shared/`
- プロジェクト仕様: `{{PROJECTS_ROOT}}/<project>/docs/spec/`
  - プロジェクト入口: `{{PROJECTS_ROOT}}/<project>/docs/spec/specdoc-index-map.md`
  - プロジェクトルール: `{{PROJECTS_ROOT}}/<project>/docs/spec/steering.md`
  - プロジェクト横断方針: `{{PROJECTS_ROOT}}/<project>/docs/spec/overview-architecture.md`
  - 縦割り仕様（SoT）: `{{PROJECTS_ROOT}}/<project>/docs/spec/plan/*.md`

補足:
- `{{PROJECTS_ROOT}}` は `projects` / `apps` / `services` 等に合わせて変更してよい。
- 1 つのプロジェクトだけのリポジトリなら、従来どおり `docs/spec/` 直下に仕様一式を置いてもよい（このファイルは「入口」用途なので共存できる）。

---

## 2. SoT（優先順位の基本）

矛盾が起きた場合の優先順位（上ほど強い）:
1. `docs/spec/steering.md`（モノレポ運用ルール）
2. `docs/spec/shared/*`（モノレポ共通仕様。任意）
3. `{{PROJECTS_ROOT}}/<project>/docs/spec/steering.md`（プロジェクト運用ルール）
4. `{{PROJECTS_ROOT}}/<project>/docs/spec/overview-architecture.md`（プロジェクト横断方針）
5. `{{PROJECTS_ROOT}}/<project>/docs/spec/base-style.md`（UI 基礎スタイル。UI がある場合）
6. `{{PROJECTS_ROOT}}/<project>/docs/spec/plan/*.md`（縦割り仕様）

本ファイル（`docs/spec/specdoc-index-map.md`）は入口/索引であり、内容の SoT にはしない。

---

## 3. Projects（各プロジェクトの入口）

このセクションを “リンク集” として維持する。

| Project | Spec Index | Notes |
|---|---|---|
| `{{PROJECT_1_NAME}}` | `{{PROJECTS_ROOT}}/{{PROJECT_1_DIR}}/docs/spec/specdoc-index-map.md` | `{{PROJECT_1_NOTES}}` |
| `{{PROJECT_2_NAME}}` | `{{PROJECTS_ROOT}}/{{PROJECT_2_DIR}}/docs/spec/specdoc-index-map.md` | `{{PROJECT_2_NOTES}}` |

---

## 4. Shared Specs（任意）

モノレポ全体で共通の前提・契約・規約が必要な場合のみ作る（増やしすぎない）。

- `docs/spec/shared/overview-architecture.md`: モノレポ横断の境界・依存方向など（任意）
- `docs/spec/shared/base-style.md`: UI 共通トークン/アクセシビリティ基準（任意）
- `docs/spec/shared/public-api.md`: 全体で共有する公開 API 規約（任意）

---

## 5. For AI Assistants / 開発フローガイド

1. モノレポ全体の作業を行うときは本ファイルを起点に対象プロジェクトの入口へ進む。
2. 個別プロジェクトの仕様作業は、`{{PROJECTS_ROOT}}/<project>/docs/spec/specdoc-index-map.md` を起点に推奨読順で読む。
3. 矛盾があれば、優先順位の SoT に従う（上の章）。
4. 新しいプロジェクトを追加したら、本ファイルの `Projects` に入口リンクを追加する。
