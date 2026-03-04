# docs/spec/temp/（テンプレート置き場）

`docs/spec/temp/` は「仕様ドキュメント一式を、別プロジェクトでも同じ型で運用する」ためのテンプレート置き場です。
ここにあるファイルは **直接編集せず**、コピーして `docs/spec/` 配下の実体ファイルとして利用してください。

基本方針:
- **基本は単一プロジェクト用テンプレート**（`_specdoc-index-map_temp.md` / `_steering_temp.md`）で運用する
- **モノレポ（ルート配下に複数プロジェクト）** の場合のみ、モノレポ用テンプレートを利用する

## どれを使うか（早見表）

| 形態 | 作る場所 | 入口（索引）テンプレ | ルール（steering）テンプレ |
|---|---|---|---|
| 単一プロジェクト | `docs/spec/` | `docs/spec/temp/_specdoc-index-map_temp.md` | `docs/spec/temp/_steering_temp.md` |
| モノレポ（ルート） | `docs/spec/` | `docs/spec/temp/_specdoc-index-map_monorepo-root_temp.md` | `docs/spec/temp/_steering_monorepo-root_temp.md` |
| モノレポ（各プロジェクト） | `{{PROJECTS_ROOT}}/<project>/docs/spec/` | `docs/spec/temp/_specdoc-index-map_subproject_temp.md` | `docs/spec/temp/_steering_temp.md` |

## 使い方（単一プロジェクト / リポジトリ=プロジェクトの場合）

1. `docs/spec/` を作成する（既にある場合はスキップ）
2. 入口（索引）を作る: `docs/spec/specdoc-index-map.md` を作成し、`docs/spec/temp/_specdoc-index-map_temp.md` からコピーする
3. ルール/方針を作る: `docs/spec/steering.md` を `docs/spec/temp/_steering_temp.md` からコピーする
4. 全体要求とスコープを作る:
   - `docs/spec/overview-req.md` を `docs/spec/temp/_overview-req_temp.md` からコピーする
   - `docs/spec/phase1-scope.md` を `docs/spec/temp/_phase1-scope_temp.md` からコピーする
5. 全体アーキテクチャ（横断 SoT）を作る: `docs/spec/overview-architecture.md` を `docs/spec/temp/_overview-architecture_temp.md` からコピーする
6. UI がある場合の基礎スタイル（SoT）を作る: `docs/spec/base-style.md` を `docs/spec/temp/_base-style_temp.md` からコピーする
7. UI がある場合の画面/導線（縦割り SoT）を作る: `docs/spec/plan/ui-design.md` を `docs/spec/temp/_ui-design_temp.md` からコピーする
8. Plan Modules（縦割り）を作る: `docs/spec/plan/<module>.md` を必要数作成し、`docs/spec/temp/_plan_temp.md` をコピーして埋める
9. 実装の追跡表を作る: `docs/spec/implementation-phase.md` を `docs/spec/temp/_implementation-phase_temp.md` からコピーする
10. すべての新規ファイルを `docs/spec/specdoc-index-map.md` へリンクして「入口」から辿れる状態にする

## 使い方（モノレポ / ルート配下に複数プロジェクトがある場合）

`docs/spec/temp/_monorepo-setup_temp.md` を参照してください（ルート入口 + サブプロジェクト入口の作り方、パス表記のルールをまとめています）。

## 置いてあるテンプレート

単一プロジェクト（基本）:
- `docs/spec/temp/_specdoc-index-map_temp.md`: 入口/索引（推奨読順・SoT の所在・リンク集）
- `docs/spec/temp/_steering_temp.md`: 最上位ルール（構成・命名・レビューフロー等）

モノレポ（必要な場合のみ）:
- `docs/spec/temp/_specdoc-index-map_monorepo-root_temp.md`: モノレポ入口/索引（各プロジェクト入口へのリンク集）
- `docs/spec/temp/_steering_monorepo-root_temp.md`: モノレポ運用ルール（ルート用）
- `docs/spec/temp/_specdoc-index-map_subproject_temp.md`: サブプロジェクト入口/索引（モノレポ配下での運用向け）
- `docs/spec/temp/_monorepo-setup_temp.md`: モノレポ構成のセットアップガイド

共通（単一/モノレポ共通で使う）:
- `docs/spec/temp/_overview-req_temp.md`: 全体要求（What を固定する）
- `docs/spec/temp/_phase1-scope_temp.md`: Phase 1 のスコープ（やる/やらない、優先度）
- `docs/spec/temp/_overview-architecture_temp.md`: 全体アーキテクチャ（境界・責務・依存方向、横断 SoT）
- `docs/spec/temp/_base-style_temp.md`: UI 基礎スタイル/Design System（UI がある場合、横断 SoT）
- `docs/spec/temp/_ui-design_temp.md`: UI 画面/導線/状態（UI がある場合、縦割り SoT）
- `docs/spec/temp/_plan_temp.md`: Plan Modules のテンプレート（要求→設計→テスト要求→TODO）
- `docs/spec/temp/_implementation-phase_temp.md`: 進捗/紐づけログのテンプレート

## 運用メモ

- 横断方針の SoT は `docs/spec/overview-architecture.md` とし、縦割り仕様の SoT は `docs/spec/plan/*.md` に寄せる。
- `specdoc-index-map.md` は内容の SoT にせず、入口として「推奨読順」「リンク」「優先順位」を維持する。
- テンプレートは「増やす」は OK。「既存テンプレートの破壊的変更」は避け、互換性を意識して更新する。
