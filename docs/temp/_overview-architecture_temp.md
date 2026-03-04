# Overview Architecture（Template）

本書（`docs/spec/overview-architecture.md`）は、プロジェクト全体に横断して効く **アーキテクチャ方針の SoT** とする。  
個別機能・モジュールの縦割り仕様は `docs/spec/plan/*.md` に置き、本書の制約と整合させる。

---

## 0. Meta

- Project: `{{PROJECT_NAME}}`
- Status: Draft | In Review | Approved | Implemented
- Owner: `{{OWNER}}`
- Last-Updated: `{{YYYY-MM-DD}}`

---

## 1. Purpose / Scope（目的・対象範囲）

- 目的: `{{ARCH_PURPOSE}}`
- 本書が決めること（横断）:
  - 境界と責務の原則
  - 依存方向と層（レイヤ）ルール
  - 主要コンポーネントとインターフェースの切り方
  - 横断的な品質属性（Observability / Security / Compatibility など）の最低限
- 本書が決めないこと（縦割りへ委譲）: `{{DELEGATED_TO_PLANS}}`

---

## 2. Architectural Principles（原則）

- `{{PRINCIPLE_1}}`
- `{{PRINCIPLE_2}}`
- `{{PRINCIPLE_3}}`

---

## 3. System Context（外部との境界）

### 3.1 Actors / External Systems

- User / Operator: `{{ACTOR_USER}}`
- External Systems: `{{EXTERNAL_SYSTEMS}}`

### 3.2 External Interfaces（外部 I/F の種類）

- Public API: `docs/spec/plan/public-api.md`
- ABI / Binary Interface（必要なら）: `docs/spec/plan/abi.md`
- Storage / Format（必要なら）: `{{STORAGE_FORMAT_DOCS}}`

---

## 4. Diagrams（Mermaid）

Mermaid が使える環境では、文章だけでなく “矢印” と “境界” をここで固定する。  
（Mermaid が使えない環境でもレビュー可能なように、図の意図は本文側にも短く書く。）

運用ルール:
- 図は理解促進のための表現であり、**矛盾した場合は本文/表（例: Components 表、Dependency ルール）を正**とする。
- 図の更新が必要な変更は、本文/表の更新と同じ PR/レビュー単位で行う。

### 4.1 System Context（例）

```mermaid
flowchart LR
  user[User/Operator]
  ext[External Systems]
  sys[{{PROJECT_NAME}}]

  user --> sys
  ext <--> sys
```

### 4.2 Components（例）

```mermaid
flowchart TB
  subgraph sys[{{PROJECT_NAME}}]
    a[{{COMP_A}}]
    b[{{COMP_B}}]
  end

  a --> b
```

### 4.3 Dependency Direction（例）

```mermaid
flowchart LR
  l1[{{LAYER_1}}] --> l2[{{LAYER_2}}] --> l3[{{LAYER_3}}]
```

### 4.4 Key Workflow / Sequence（任意・例）

```mermaid
sequenceDiagram
  participant U as User
  participant S as System
  U->>S: {{REQUEST}}
  S-->>U: {{RESPONSE}}
```

---

## 5. Components & Boundaries（コンポーネントと境界）

### 5.1 Components（一覧）

| Component | Responsibility | Owns Data | Provides | Depends On |
|---|---|---|---|---|
| `{{COMP_A}}` | `{{RESP_A}}` | `{{DATA_A}}` | `{{PROVIDES_A}}` | `{{DEPENDS_A}}` |
| `{{COMP_B}}` | `{{RESP_B}}` | `{{DATA_B}}` | `{{PROVIDES_B}}` | `{{DEPENDS_B}}` |

### 5.2 Boundary Rules（境界ルール）

- `{{BOUNDARY_RULE_1}}`
- `{{BOUNDARY_RULE_2}}`

---

## 6. Dependency Direction（依存方向・レイヤ）

### 6.1 Layering（例）

- `{{LAYER_1}}` → `{{LAYER_2}}` → `{{LAYER_3}}`

### 6.2 Allowed / Forbidden Dependencies

- Allowed: `{{ALLOWED_DEPENDENCIES}}`
- Forbidden: `{{FORBIDDEN_DEPENDENCIES}}`

---

## 7. Cross-Cutting Concerns（横断関心事）

### 7.1 Observability

- Logs: `{{LOG_POLICY}}`
- Metrics: `{{METRIC_POLICY}}`
- Tracing: `{{TRACE_POLICY}}`

### 7.2 Security（必要なら）

- Threat model / assumptions: `{{SECURITY_ASSUMPTIONS}}`
- Data handling: `{{DATA_HANDLING_POLICY}}`

### 7.3 Compatibility / Versioning（必要なら）

- `{{COMPAT_POLICY}}`

---

## 8. Decisions（確定事項）

| Date | Decision | Rationale |
|---|---|---|
| `{{YYYY-MM-DD}}` | `{{DECISION_1}}` | `{{RATIONALE_1}}` |

---

## 9. Open Issues（未決事項）

- `{{OPEN_ISSUE_1}}`
- `{{OPEN_ISSUE_2}}`

---

## 10. References

- Index: `docs/spec/specdoc-index-map.md`
- Overview Requirements: `docs/spec/overview-req.md`
- Phase 1 Scope: `docs/spec/phase1-scope.md`
- Plan Modules: `docs/spec/plan/*.md`
