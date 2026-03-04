# Base Style（Template）

本書（`docs/spec/base-style.md`）は、プロジェクトの UI に適用する **基礎スタイル/Design System 方針の SoT** とする。  
画面ごとの UI 要件は `docs/spec/plan/ui-design.md` にまとめ、本書のルールに整合させる。

---

## 0. Meta

- Project: `{{PROJECT_NAME}}`
- Status: Draft | In Review | Approved | Implemented
- Owner: `{{OWNER}}`
- Last-Updated: `{{YYYY-MM-DD}}`

---

## 1. Scope（対象範囲）

- 対象 UI: `{{TARGET_UI}}`（例: Web / Desktop / Mobile）
- 適用範囲: `{{APPLIES_TO}}`（例: 全画面 / 管理画面のみ / 公開画面のみ）
- 非対象: `{{OUT_OF_SCOPE}}`（例: 生成 PDF / メールテンプレ 等）

---

## 2. Design Principles（原則）

- `{{PRINCIPLE_1}}`
- `{{PRINCIPLE_2}}`
- `{{PRINCIPLE_3}}`

---

## 3. Tokens（デザイントークン）

### 3.1 Color

- Brand / Primary: `{{COLOR_PRIMARY}}`
- Neutral scale: `{{COLOR_NEUTRAL_SCALE}}`
- Semantic: `{{COLOR_SEMANTIC}}`（success/warn/error/info）

### 3.2 Typography

- Font family: `{{FONT_FAMILY}}`
- Base size/scale: `{{FONT_SCALE}}`
- Line-height policy: `{{LINE_HEIGHT_POLICY}}`

### 3.3 Spacing / Layout

- Spacing scale: `{{SPACING_SCALE}}`
- Grid/breakpoints: `{{BREAKPOINTS}}`

### 3.4 Motion（任意）

- Duration/easing: `{{MOTION_POLICY}}`
- Reduce motion: `{{REDUCE_MOTION_POLICY}}`

---

## 4. Components（コンポーネント規約）

### 4.1 Component Set（一覧）

| Component | Variants | States | Notes |
|---|---|---|---|
| Button | `{{BTN_VARIANTS}}` | `{{BTN_STATES}}` | `{{BTN_NOTES}}` |
| Input | `{{INPUT_VARIANTS}}` | `{{INPUT_STATES}}` | `{{INPUT_NOTES}}` |

### 4.2 State Rules（共通）

- Loading: `{{LOADING_RULE}}`
- Empty: `{{EMPTY_RULE}}`
- Error: `{{ERROR_RULE}}`
- Disabled: `{{DISABLED_RULE}}`

---

## 5. Accessibility（最低基準）

- Keyboard: `{{KEYBOARD_POLICY}}`
- Focus: `{{FOCUS_POLICY}}`
- Contrast: `{{CONTRAST_POLICY}}`
- Labels/ARIA: `{{ARIA_POLICY}}`

---

## 6. Content & i18n（任意）

- Tone/voice: `{{TONE_POLICY}}`
- Date/number formats: `{{FORMAT_POLICY}}`
- Copy constraints（文字数など）: `{{COPY_CONSTRAINTS}}`

---

## 7. Decisions / Open Issues

### 7.1 Decisions

| Date | Decision | Rationale |
|---|---|---|
| `{{YYYY-MM-DD}}` | `{{DECISION_1}}` | `{{RATIONALE_1}}` |

### 7.2 Open Issues

- `{{OPEN_ISSUE_1}}`

---

## 8. References

- Index: `docs/spec/specdoc-index-map.md`
- Overview Architecture: `docs/spec/overview-architecture.md`
- UI Design: `docs/spec/plan/ui-design.md`
