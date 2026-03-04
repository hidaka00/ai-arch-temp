# Monorepo Setup Guide（Template）

本テンプレートは「ルート直下に複数プロジェクトがあるモノレポ」で、仕様駆動開発のドキュメント構成を立ち上げる手順をまとめたガイドです。

---

## 0. 前提（推奨）

- プロジェクトルート配下に `{{PROJECTS_ROOT}}/` を置く（例: `projects/`, `apps/`, `services/`）
- 各プロジェクトは `{{PROJECTS_ROOT}}/<project>/` 配下で **自己完結** する
- モノレポ共通の SoT は必要最小限だけ `docs/spec/shared/` に置く

---

## 1. モノレポ “入口” を作る（ルート）

1. `docs/spec/` を作成する（既にある場合はスキップ）
2. 入口（索引）を作る: `docs/spec/specdoc-index-map.md` を `docs/spec/temp/_specdoc-index-map_monorepo-root_temp.md` からコピーする
3. ルール/方針を作る: `docs/spec/steering.md` を `docs/spec/temp/_steering_monorepo-root_temp.md` からコピーする
4. 共有仕様が必要なら作る（任意）:
   - `docs/spec/shared/overview-architecture.md`（共通の境界/依存方向などがある場合）
   - `docs/spec/shared/base-style.md`（UI を共通化する場合）

---

## 2. 各プロジェクトの “入口” を作る（サブプロジェクト）

例: `{{PROJECTS_ROOT}}/my-service/`

1. `{{PROJECTS_ROOT}}/<project>/docs/spec/` を作成する
2. 入口（索引）を作る: `{{PROJECTS_ROOT}}/<project>/docs/spec/specdoc-index-map.md` を `docs/spec/temp/_specdoc-index-map_subproject_temp.md` からコピーする
3. ルール/方針を作る: `{{PROJECTS_ROOT}}/<project>/docs/spec/steering.md` を `docs/spec/temp/_steering_temp.md` からコピーする
4. 全体要求とスコープを作る:
   - `{{PROJECTS_ROOT}}/<project>/docs/spec/overview-req.md` を `docs/spec/temp/_overview-req_temp.md` からコピーする
   - `{{PROJECTS_ROOT}}/<project>/docs/spec/phase1-scope.md` を `docs/spec/temp/_phase1-scope_temp.md` からコピーする
5. 全体アーキテクチャ（横断 SoT）を作る: `{{PROJECTS_ROOT}}/<project>/docs/spec/overview-architecture.md` を `docs/spec/temp/_overview-architecture_temp.md` からコピーする
6. UI がある場合:
   - `{{PROJECTS_ROOT}}/<project>/docs/spec/base-style.md` を `docs/spec/temp/_base-style_temp.md` からコピーする
   - `{{PROJECTS_ROOT}}/<project>/docs/spec/plan/ui-design.md` を `docs/spec/temp/_ui-design_temp.md` からコピーする
7. Plan Modules（縦割り）を作る: `{{PROJECTS_ROOT}}/<project>/docs/spec/plan/<module>.md` を必要数作成し、`docs/spec/temp/_plan_temp.md` をコピーして埋める
8. 実装の追跡表を作る: `{{PROJECTS_ROOT}}/<project>/docs/spec/implementation-phase.md` を `docs/spec/temp/_implementation-phase_temp.md` からコピーする
9. すべての新規ファイルを `{{PROJECTS_ROOT}}/<project>/docs/spec/specdoc-index-map.md` へリンク（列挙）して「入口」から辿れる状態にする

---

## 3. ルート入口へ “プロジェクト追加” を反映する

- `docs/spec/specdoc-index-map.md` の `Projects` に、追加したプロジェクトの入口を追記する:
  - `{{PROJECTS_ROOT}}/<project>/docs/spec/specdoc-index-map.md`

---

## 4. パス表記の注意（重要）

- 各プロジェクトの仕様の中で出てくる `docs/spec/...` は **プロジェクトルート（`{{PROJECTS_ROOT}}/<project>/`）基準**として扱う。
- モノレポ入口や共有仕様の参照が必要な場合は、リポジトリルート基準のパス（例: `docs/spec/specdoc-index-map.md`, `docs/spec/shared/*`）を明示する。
