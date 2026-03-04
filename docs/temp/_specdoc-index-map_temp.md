# Documentation Index（Template）

本ファイル（`docs/spec/specdoc-index-map.md`）を **入口** とし、ここから目的に応じて関連ドキュメントへ辿る。
基本の流れは `docs/spec/overview-req.md` で全体要求を固め、`docs/spec/phase1-scope.md` で Phase 1 への切り出しを確定し、`docs/spec/overview-architecture.md` で横断アーキテクチャ方針を固定したうえで、`docs/spec/plan/*.md` を縦割り仕様のソース・オブ・トゥルースとして実装する。

このテンプレートは別プロジェクトへコピーして利用する想定。`{{...}}` はプロジェクトに合わせて置換する。

注記:
- 本テンプレートは **単一プロジェクト**（リポジトリ=プロジェクト、仕様は `docs/spec/` 直下）向け。
- モノレポ（ルート配下に複数プロジェクト）の場合は `docs/spec/temp/_monorepo-setup_temp.md` を参照し、入口テンプレートを使い分ける。

## {{PHASE_NAME}} の最短ルート（推奨読順）

{{PHASE_NAME}} の実装を進めるときは、まずスコープを確定し、次に “実装のソース・オブ・トゥルース” である Plan Modules を上流から順に読む。

1. `docs/spec/phase1-scope.md`（{{PHASE_NAME}} の対象範囲・優先度）
2. `docs/spec/overview-architecture.md`（境界・責務・依存方向、横断 SoT）
3. `docs/spec/base-style.md`（UI 基礎スタイル/Design System、横断 SoT。UI がある場合）
4. `docs/spec/plan/ui-design.md`（画面/導線/状態、縦割り SoT。UI がある場合）
5. `docs/spec/plan/public-api.md`（公開 API の全体像・命名・所有権）
6. `docs/spec/plan/abi.md`（ABI 互換・version/size・ハンドル）
7. `docs/spec/plan/<module>.md`（以降、プロジェクトの Plan Modules を上流から）

実装タスクに落とす段階では `docs/spec/implementation-phase.md` に Phase/Tier と進捗を記録し、Plan とコード変更を追跡できるようにする。

## ドキュメントの責務（SoT の所在）

同じ話題が複数ファイルに登場しても「同じ内容を二重管理する」ことは避け、**参照（リンク）で繋ぐ**ことを原則とする。

- `docs/spec/specdoc-index-map.md`: **入口/索引**。推奨読順と関連リンク、文書の優先順位を示す（内容の SoT にはしない）。
- `docs/spec/overview-architecture.md`: **横断方針の SoT**。境界・責務・依存方向など、全 Plan に効く前提をここで確定する。
- `docs/spec/base-style.md`: **UI 基礎スタイルの SoT**（任意）。UI がある場合、トークン/コンポーネント/アクセシビリティ基準をここで確定する。
- `docs/spec/plan/*.md`: **縦割り仕様の SoT**。外部から観測できる契約（API/ABI/状態遷移/Diagnostics/保存形式など）と受け入れ基準（Test Requirements を含む）をここで確定する。
- `docs/spec/implementation-phase.md`: **進捗/紐づけログ**。どの Plan のどの項目を実装したか、対応するコード/テストへの参照を記録する（契約の SoT にはしない）。
- `docs/guide/`: **利用者向けガイド/スキーマ**。運用手順や JSON Schema 等、実装・利用のためのドキュメントを置く。

矛盾が起きた場合は、優先順位の SoT である `docs/spec/steering.md` に従う。

## テンプレート文書（いじらない）

`docs/spec/temp/` 配下はテンプレート文書の置き場。直接編集せず、コピーして使う。

- `docs/spec/temp/_specdoc-index-map_temp.md`: specdoc-index-map のテンプレート
- `docs/spec/temp/_specdoc-index-map_monorepo-root_temp.md`: モノレポ入口（ルート用）のテンプレート
- `docs/spec/temp/_specdoc-index-map_subproject_temp.md`: モノレポ配下のサブプロジェクト入口のテンプレート
- `docs/spec/temp/_steering_temp.md`: steering のテンプレート
- `docs/spec/temp/_steering_monorepo-root_temp.md`: モノレポ運用ルール（ルート用）のテンプレート
- `docs/spec/temp/_overview-req_temp.md`: overview-req のテンプレート
- `docs/spec/temp/_phase1-scope_temp.md`: phase1-scope のテンプレート
- `docs/spec/temp/_overview-architecture_temp.md`: overview-architecture のテンプレート
- `docs/spec/temp/_base-style_temp.md`: base-style のテンプレート
- `docs/spec/temp/_ui-design_temp.md`: ui-design のテンプレート
- `docs/spec/temp/_implementation-phase_temp.md`: implementation-phase のテンプレート
- `docs/spec/temp/_plan_temp.md`: Plan Modules のテンプレート
- `docs/spec/temp/_monorepo-setup_temp.md`: モノレポ構成のセットアップガイド

モノレポ（ルート配下に複数プロジェクト）の場合は、まず `docs/spec/temp/_monorepo-setup_temp.md` を参照する。

## Overview

このセクションはリンク集として維持し、推奨読順（最短ルート）は上のセクションを正とする。

- `docs/spec/overview-req.md`: システムの最終的な機能目標
- `docs/spec/phase1-scope.md`: overview-req.md のうち {{PHASE_NAME}} で作成する機能一覧、仕様とスコープと優先度
- `docs/spec/overview-architecture.md`: 全体アーキテクチャ方針（境界・責務・依存方向、横断 SoT）
- `docs/spec/base-style.md`: UI 基礎スタイル（トークン/コンポーネント/アクセシビリティ、UI がある場合）
- `docs/spec/implementation-phase.md`: Phase/Tier ごとの実行計画と進捗ログ、plan 配下の集約先
- `docs/spec/steering.md`: フォルダ構成・命名・レビューフローなど、全体で守るべきルールと原則

## Plan Modules

plan/ 配下では、各テーマ・機能ごとに
1. 何を満たすべきか（要求・要件）
2. そのための前提・設計方針（詳細設計）
3. 実装に落とし込むための具体的なタスク（TODO）
を整理し、実装の内容を具体化して、仕様駆動開発を行う。

- `docs/spec/plan/ui-design.md`: 画面/導線/状態（UI がある場合）
- `docs/spec/plan/public-api.md`: 外部公開 API（例）
- `docs/spec/plan/abi.md`: ABI 仕様（例）
- `docs/spec/plan/<module>.md`: 追加の Plan Modules（プロジェクトに合わせて列挙）

## Guides / Schemas（任意）

- `docs/guide/`: 利用者向けドキュメント（How-To, JSON Schema, 仕様の展開物など）

## For AI Assistants / 開発フローガイド

1. 仕様・実装に関する作業を行うときは、まず本ファイルを起点に推奨読順（最短ルート）で読む。
2. 矛盾があれば、優先順位の SoT である `docs/spec/steering.md` に従う。
3. 新しい仕様や要件が出た場合は、該当ドキュメント（横断: `docs/spec/*.md` / 縦割り: `docs/spec/plan/*.md`）を作成または更新し、本ファイルにリンクを追加する。
4. 実装を進める際は `docs/spec/implementation-phase.md` に紐づけを記録し、Plan とコード変更を追跡可能にする。
