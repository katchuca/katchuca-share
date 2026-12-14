---
name: "{{PROJECT_NAME}}-Design-System"
standard: "DESIGN.md-9-section"
tailwindDetected: false
brandAssetsDetected: false
---

# DESIGN.md — {{PROJECT_NAME}}

> Source of visual truth for AI coding agents. Precedence: `AGENTS.md` > `DESIGN.md` > `.slices/DESIGN_TASTE.md` > automated `hygiene-audit`.
> Scope lock: `UNMENTIONED_UI_IS_FROZEN` — never restyle unrelated screens outside task scope.

## 1. Visual Theme & Atmosphere
- **Product Visual Thesis:** Crisp, intentional, production-grade UI for **{{PROJECT_NAME}}** (authored feel, zero generic template clutter).
- **Density & Mood:** Clean hierarchy, generous whitespace on landing pages, high-clarity tables/hairlines on dense dashboards.

## 2. Color Palette & Roles
- **Canvas / Surface:** Define neutral base (avoid pure `#000000` or oversaturated purple glows).
- **Primary Accent:** Max 1 primary brand accent reserved for key actions (saturation < 80%).
- **Text Hierarchy:** Primary ink, muted secondary ink, and hairline borders (`1px`).

## 3. Typography Rules
- **Font Pairing:** Use the repository font stack (prefer distinct sans/mono pairings over generic defaults; never use serif on operational dashboards).
- **Hero & Heading Discipline:** Keep hero `<h1>` within 2–3 lines (`clamp(...)`, wide container); avoid extra-heavy `font-black` (`U19`) unless canonical.

## 4. Component Stylings
- **Reuse Order:** Strictly follow `REUSE -> VARIANT -> EXTEND -> NEW` using existing repo primitives first.
- **Interactive States:** Every interactive flow requires Loading (skeletons), Empty, Error (inline), and Tactile Active states.
- **Controls & Cards:** Keep real interactive `<button>`/`<a>`/`[role="tab"]` clearly styled; avoid card-inside-card nesting (`D6_NESTED_CARD`) — use `border-t` / `divide-y` in dense views.

## 5. Layout Principles
- **Grid & Rhythm:** 4px/8px spacing scale (no off-scale `mt-[13px]` `U18`); use CSS Grid + `grid-flow-dense` for Bento layouts so zero empty dead cells appear.
- **Viewport Stability:** Always use `min-h-[100dvh]` instead of `h-screen` (`D1_HSCREEN`) to prevent mobile browser jumps.

## 6. Depth & Elevation
- Prefer crisp `1px` hairline borders and subtle background-tinted elevation over heavy drop shadows or neon outer glows (`U17`).

## 7. Do's and Don'ts
- **Do:** Verify `package.json` before importing any UI/icon/motion library; preserve accessibility (`<label>`, `aria-label`, `alt`, contrast AA+).
- **Don't (Anti-Pill `U1`/`U9`/`U26`):** Never scatter decorative `rounded-full` eyebrow/meta pills above headings or across cards, nor fake hardcoded `NEW`/`AI`/`PRO`/`LIVE` badges without live runtime state.
- **Don't (Anti-Slop):** Zero emojis in code/UI (`D2_EMOJI_UI`), zero cheap meta-labels (`SECTION 01`, `D5_META_LABEL`), zero cliché placeholders (`John Doe`, `Acme`, `99.99%`, `D4_FAKE_PLACEHOLDER`), zero raw `window.addEventListener("scroll")` or layout-property animations (`D3_SCROLL_LISTENER` / `U20`).

## 8. Responsive Behavior
- Verify both desktop (`1280x720`) and mobile (`390x844`) with zero horizontal overflow, zero overlap, and single-column collapse below `768px`.

## 9. Agent Prompt Guide
- *"Follow DESIGN.md for {{PROJECT_NAME}}: reuse existing tokens/components, keep hero <=3 lines, avoid decorative pill clutter, and run `node .slices/agybot.mjs hygiene-audit --changed` before handoff."*

## Keep
- *(List intentional brand badges/patterns that automated lint must preserve.)*

## Off
- *(List specific lint rule IDs waived for this repo only when intentional, e.g. `- D2_EMOJI_UI`.)*
