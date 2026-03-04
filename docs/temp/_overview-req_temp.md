---
プロジェクト名 `{{PROJECT_NAME}}`。本書は *実装方針に触れず、何を実現すべきかのみ* を記述する（要求の集約）。
---

# Overview Requirements（Template）

## 1. 目的 / 背景

- 何を解決するプロジェクトか（問題/背景）: `{{PROBLEM_STATEMENT}}`
- 想定ユーザー/利用環境: `{{TARGET_USERS}}`
- 非ゴール（今回はやらない）: `{{NON_GOALS}}`

## 2. 想定ユースケース

- `{{USE_CASE_1}}`
- `{{USE_CASE_2}}`
- `{{USE_CASE_3}}`

## 3. 想定最小処理フロー（MVP Flow）

この章では「ユーザーが価値を得る最短経路」を共有する。  
実装方式・技術選定・内部責務の分割は書かず、要求としての流れのみを定義する。

### 3.1 フローチャート（Mermaid）

```mermaid
flowchart LR
  start[開始: {{FLOW_TRIGGER}}]
  input[入力: {{FLOW_INPUT}}]
  gate{判定: {{FLOW_VALIDATION}}}
  core[最小処理: {{FLOW_CORE_ACTION}}]
  done[完了: {{FLOW_OUTPUT}}]
  fail[失敗時: {{FLOW_ERROR_PATH}}]

  start --> input --> gate
  gate -- Yes --> core --> done
  gate -- No --> fail
```

### 3.2 補足（最低限）

- 正常系の完了条件: `{{FLOW_SUCCESS_CRITERIA}}`
- 失敗/例外時の最小期待動作: `{{FLOW_ERROR_CRITERIA}}`
- ユースケースとの対応: `{{FLOW_TO_USECASE_MAPPING}}`

## 4. 機能目標（高レベル）

- `{{FEATURE_GOAL_1}}`
- `{{FEATURE_GOAL_2}}`
- `{{FEATURE_GOAL_3}}`

## 5. 非機能目標（Quality Attributes）

- 互換性/移行: `{{COMPAT_POLICY}}`
- 性能/スケール: `{{PERF_POLICY}}`
- 信頼性/観測性: `{{OBSERVABILITY_POLICY}}`
- セキュリティ（必要なら）: `{{SECURITY_POLICY}}`

## 6. 参照

- 仕様入口: `docs/spec/specdoc-index-map.md`
- ルール: `docs/spec/steering.md`
- 横断アーキテクチャ方針: `docs/spec/overview-architecture.md`
- Phase スコープ: `docs/spec/phase1-scope.md`
