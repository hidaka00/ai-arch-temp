# UI Design（Template）

本書（`docs/spec/plan/ui-design.md`）は、UI の画面/フロー/状態を定義し、要件を具体化するための仕様（縦割り SoT）とする。  
スタイル/コンポーネント規約は `docs/spec/base-style.md`（SoT）を参照し、画面ごとの独自スタイルを増やしすぎない。

---

## 0. Meta Information

Status: Draft | In Review | Approved | Implemented  
Owner: `{{OWNER}}`  
Last-Updated: `{{YYYY-MM-DD}}`

対象プラットフォーム: `{{PLATFORM}}`（Web / Desktop / Mobile）

---

## 1. Purpose / Scope（目的・対象範囲）

- 目的: `{{UI_PURPOSE}}`
- 対象ユーザー: `{{USERS}}`
- 非ゴール: `{{NON_GOALS}}`

---

## 2. Screen List（画面一覧）

| Screen ID | Name | Primary Users | Entry Points | UI Prototype | Notes |
|---|---|---|---|---|---|
| `S1` | `{{SCREEN_1}}` | `{{USERS_1}}` | `{{ENTRY_1}}` | [prototype](../ui-samples/S1-prototype.html) | `{{NOTES_1}}` |

---

## 3. Navigation / Routing（遷移・導線）

```mermaid
flowchart LR
  s1[{{SCREEN_1}}]
  s2[{{SCREEN_2}}]
  s1 --> s2
```

- Deep link / URL（任意）: `{{ROUTING_POLICY}}`
- 戻る/キャンセルの扱い: `{{BACK_CANCEL_POLICY}}`

---

## 4. Screen Specs（画面別仕様）

### 4.1 `{{SCREEN_ID_1}}` – `{{SCREEN_NAME_1}}`

> **UI Prototype (SoT):** [`{{SCREEN_ID_1}}-prototype.html`](../ui-samples/{{SCREEN_ID_1}}-prototype.html)
> Status: `Draft` | Version: `1` | Last-Updated: `{{YYYY-MM-DD}}`

#### Purpose

- `{{SCREEN_PURPOSE_1}}`

#### UI Elements / Actions

| Element/Action | Type | Validation | Error Message | Notes |
|---|---|---|---|---|
| `{{FIELD_1}}` | `{{TYPE_1}}` | `{{VALIDATION_1}}` | `{{ERROR_MSG_1}}` | `{{NOTES_FIELD_1}}` |

#### States（最低限）

- Loading: `{{LOADING_1}}`
- Empty: `{{EMPTY_1}}`
- Error: `{{ERROR_1}}`
- Success: `{{SUCCESS_1}}`

#### Permissions（必要なら）

- `{{PERMISSION_1}}`

#### Analytics / Logging（任意）

- Event: `{{EVENT_1}}`

---

## 5. Data & API Touchpoints（データ・API との接点）

| Screen ID | Action | API/Usecase | Request | Response | Errors |
|---|---|---|---|---|---|
| `{{SCREEN_ID}}` | `{{ACTION}}` | `{{API_NAME}}` | `{{REQ}}` | `{{RES}}` | `{{ERR}}` |

---

## 6. Base Style Compliance（スタイル準拠）

- Base style SoT: `docs/spec/base-style.md`
- 例外（必要なら）: `{{STYLE_EXCEPTIONS}}`（なぜ必要か、影響範囲）

---

## 7. Test Requirements（受け入れ基準）

### 7.1 Acceptance Criteria

- `{{AC_1}}`
- `{{AC_2}}`

### 7.2 Test Matrix

| ID | Case | Given | When | Then |
|---|---|---|---|---|
| `T1` | 正常系 | `{{G1}}` | `{{W1}}` | `{{T1}}` |

---

## 8. Open Issues / Decisions

### 8.1 Decisions

| Date | Decision | Rationale |
|---|---|---|
| `{{YYYY-MM-DD}}` | `{{DECISION_1}}` | `{{RATIONALE_1}}` |

### 8.2 Open Issues

- `{{OPEN_ISSUE_1}}`

---

## 9. References

- Index: `docs/spec/specdoc-index-map.md`
- Overview Requirements: `docs/spec/overview-req.md`
- Overview Architecture: `docs/spec/overview-architecture.md`
- Base Style: `docs/spec/base-style.md`
- UI Samples: `docs/spec/ui-samples/`（HTML プロトタイプ置き場 — 視覚的 SoT）
