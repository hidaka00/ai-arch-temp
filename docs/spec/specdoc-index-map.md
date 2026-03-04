# Documentation Index

本ファイル（`docs/spec/specdoc-index-map.md`）を **入口** とし、ここから目的に応じて関連ドキュメントへ辿る。

基本の流れは `docs/spec/overview-req.md` で全体要求を固め、`docs/spec/phase1-scope.md` で Phase 1 への切り出しを確定し、`docs/spec/overview-architecture.md` で横断アーキテクチャ方針を固定したうえで、`docs/spec/plan/*.md` を縦割り仕様のソース・オブ・トゥルースとして実装する。

---

## Phase 1 の最短ルート（推奨読順）

Phase 1 の実装を進めるときは、まずスコープを確定し、次に実装の SoT である Plan Modules を上流から順に読む。

1. `docs/spec/phase1-scope.md`（Phase 1 の対象範囲・優先度・マイルストーン）
2. `docs/spec/overview-architecture.md`（境界・責務・依存方向、横断 SoT）
3. `docs/spec/plan/config.md`（YAML 設定スキーマ – 最初に全体を把握する）
4. `docs/spec/plan/data-pipeline.md`（COCO DataLoader）
5. `docs/spec/plan/backbone.md`（ViT / ResNet 自前実装）
6. `docs/spec/plan/detection-head.md`（BBox Detection Head）
7. `docs/spec/plan/training.md`（学習ループ・チェックポイント）
8. `docs/spec/plan/evaluation.md`（mAP / FPS 計算）

実装タスクに落とす段階では `docs/spec/implementation-phase.md` に Phase/Status と進捗を記録し、Plan とコード変更を追跡できるようにする。

---

## ドキュメントの責務（SoT の所在）

同じ話題が複数ファイルに登場しても「同じ内容を二重管理する」ことは避け、**参照（リンク）で繋ぐ**ことを原則とする。

- `docs/spec/specdoc-index-map.md`: **入口/索引**。推奨読順と関連リンク、文書の優先順位を示す（内容の SoT にはしない）。
- `docs/spec/overview-architecture.md`: **横断方針の SoT**。境界・責務・依存方向など、全 Plan に効く前提をここで確定する。
- `docs/spec/plan/*.md`: **縦割り仕様の SoT**。外部から観測できる契約（API/データ構造/テスト要件）と受け入れ基準をここで確定する。
- `docs/spec/implementation-phase.md`: **進捗/紐づけログ**。どの Plan のどの項目を実装したか、対応するコード/テストへの参照を記録する（契約の SoT にはしない）。

矛盾が起きた場合は、優先順位の SoT である `docs/spec/steering.md` に従う。

---

## テンプレート文書（直接編集しない）

`docs/temp/` 配下はテンプレート文書の置き場。直接編集せず、コピーして使う。

---

## Overview（リンク集）

- `docs/spec/overview-req.md`: システムの最終的な機能目標
- `docs/spec/phase1-scope.md`: Phase 1 で実現する機能一覧・スコープ・優先度
- `docs/spec/overview-architecture.md`: 全体アーキテクチャ方針（境界・責務・依存方向、横断 SoT）
- `docs/spec/implementation-phase.md`: Phase 1 の実行計画と進捗ログ
- `docs/spec/steering.md`: フォルダ構成・命名・レビューフローなど、全体で守るべきルールと原則

---

## Plan Modules

plan/ 配下では、各テーマ・機能ごとに
1. 何を満たすべきか（要求・要件）
2. そのための前提・設計方針（詳細設計）
3. 実装に落とし込むための具体的なタスク（TODO）
を整理する。

- `docs/spec/plan/config.md`: YAML 設定スキーマ・読み込み・バリデーション
- `docs/spec/plan/data-pipeline.md`: COCO2017 自前 DataLoader（BBox 対応）
- `docs/spec/plan/backbone.md`: ViT・ResNet 自前実装（比較ベースライン）
- `docs/spec/plan/detection-head.md`: BBox Detection Head・NMS（Phase 1）
- `docs/spec/plan/training.md`: 学習ループ・チェックポイント・再現性
- `docs/spec/plan/evaluation.md`: mAP・FPS・推論時間の自前実装

---

## For AI Assistants / 開発フローガイド

1. 仕様・実装に関する作業を行うときは、まず本ファイルを起点に推奨読順（最短ルート）で読む。
2. 矛盾があれば、優先順位の SoT である `docs/spec/steering.md` に従う。
3. 新しい仕様や要件が出た場合は、該当ドキュメント（横断: `docs/spec/*.md` / 縦割り: `docs/spec/plan/*.md`）を作成または更新し、本ファイルにリンクを追加する。
4. 実装を進める際は `docs/spec/implementation-phase.md` に紐づけを記録し、Plan とコード変更を追跡可能にする。
