# Greenfield & Brownfield Playbooks, AGENTS.md Economy & 9-Section DESIGN.md — v9.0.0

Agy Bot adapts automatically whether a repository starts **from scratch (`GREENFIELD`)** or has **existing code/docs (`BROWNFIELD`)**. Inspect any workspace with:

```powershell
node .slices/agybot.mjs lifecycle-probe
node .slices/agybot.mjs agents-audit
```

---

## 1. Compact `AGENTS.md` Standard (Token Economy + Progressive Disclosure)

Follow these open `AGENTS.md` best practices on every project (both Greenfield and Brownfield):
- **Keep root `AGENTS.md` short (< 150 lines; warn at > 250 lines):** Every line in `AGENTS.md` loads into session context. Bloated files waste quota and cause agents to miss critical rules. Audit anytime via `node .slices/agybot.mjs agents-audit`.
- **Exact Executable Commands:** Replace vague advice (*"run tests"*) with concrete repo commands (`pnpm test`, `pytest tests/unit/...`, `cargo test`). `agybot scaffold-constitution` auto-detects the package manager (`pnpm`/`yarn`/`bun`/`npm` from lockfiles) and exact scripts from `package.json`/`pyproject.toml`/`Cargo.toml`/`go.mod`.
- **Progressive Disclosure Index:** Keep deep specs, API schemas, and visual guides in separate files (`DESIGN.md`, `.slices/DESIGN_TASTE.md`, `docs/SPEC.md`, `docs/ARCHITECTURE_C4.md`) and list them in a small table in `AGENTS.md` stating **when** to read each file.
- **Nested Monorepo `AGENTS.md`:** For monorepos, keep global rules at root and package-specific rules in subpackages (`node .slices/agybot.mjs scaffold-constitution --subdir packages/web`).
- **Start Small & Evolve via `/learn`:** Begin with ~30–50 lines and add rules only when recurring mistakes or project gotchas appear, treating `AGENTS.md` edits like code review.

---

## 2. 9-Section `DESIGN.md` Standard (Project-Owned Visual System)

Every UI project should own a concise **`DESIGN.md`** at repository root (following the 9-section standard popularized across modern AI coding agents) that captures its **own** palette, typography, components, and anti-slop rules:

```powershell
node .slices/agybot.mjs design-md-init
```

`design-md-init` automatically scans existing CSS custom properties (`globals.css`, `index.css`, `tokens.css`), Tailwind configs, and `docs/brand`/`public/brand` directories to absorb the repository's existing tokens into 9 structured sections:
1. **Visual Theme & Atmosphere** (one clear aesthetic thesis; *"the page is one room inside the building of the global theme"*)
2. **Color Palette & Roles** (semantic roles, max 1 primary accent, no pure `#000000` or generic purple glows)
3. **Typography Rules** (distinct font pairing, Hero `<h1>` max 2–3 lines via `clamp`, no serif on operational dashboards)
4. **Component Stylings** (`REUSE -> VARIANT -> EXTEND -> NEW`, Loading/Empty/Error/Tactile states, no nested cards)
5. **Layout Principles** (4px/8px grid, `grid-flow-dense` Bento grids with zero empty cells, `min-h-[100dvh]` instead of `h-screen`)
6. **Depth & Elevation** (hairline `1px` borders / subtle tinted elevation over heavy shadows)
7. **Do's and Don'ts** (Anti-Pill `U1`/`U9`/`U26`, zero emojis in code/UI `D2`, zero fake placeholders `D4`, zero cheap meta-labels `D5`, zero scroll listeners `D3`)
8. **Responsive Behavior** (`1280x720` + `390x844`, single-column collapse below `768px`, zero horizontal scroll)
9. **Agent Prompt Guide** (micro-prompt snippet + optional `## Keep` / `## Off` lint waivers synced with `.slices/DESIGN_TASTE.md`).

---

## 3. Greenfield Workflow ("Projeto do Zero")

When `lifecycle-probe` reports `mode: "GREENFIELD"`:
1. **Discovery Before Code (`/plan /grill-me`):** Clarify mission, primary user workflows, stack, auth/privacy/billing boundaries, hosting/cost limits, and visual direction.
2. **Compact Constitution (`scaffold-constitution`):** Creates `AGENTS.md` (<150 lines) above `<!-- AGYBOT_BOOTSTRAP:START -->` with exact commands and Progressive Disclosure index.
3. **Living Specs (`docs/` + `source-register`):** Author concise `docs/SPEC.md`, `docs/ARCHITECTURE_C4.md`, and `docs/ROADMAP.md`, then register via `source-register --persistence LIVING` and index via `agybot brain-index`.
4. **Lock Design System Before Generating UI:** Run `design-md-init` + `design-taste-init` before creating components.
5. **Automatic Ledger Upkeep:** `dispatch` opens TODOs; verified `handoff-verify` (or `agybot record`) closes TODOs, prepends `CHANGELOG.md`, and logs non-slice deliveries to `MASTER_SLICE_CHECKLIST.md`.

---

## 4. Brownfield Workflow ("Projeto Existente")

When `lifecycle-probe` reports `mode: "BROWNFIELD"`:
1. **Read-Only Discovery & Zero Unsolicited Restyling:** Strictly enforce `UNMENTIONED_UI_IS_FROZEN` and 3-layer truth (*runtime schema / code ownership / future intent*). Run `agybot doctor`, `agybot agents-audit`, and baseline checks via `agybot q -- <cmd>`.
2. **Capture Existing Reality into `AGENTS.md`:** If `constitutionPresent: false`, run `scaffold-constitution` to capture verified commands/invariants without touching `AGYBOT_BOOTSTRAP`. If `agentsHealth === 'HEAVY'` (`> 250` lines), move verbose guides to `docs/` and link them.
3. **Absorb Existing Visual Tokens (`design-md-init` + `design-taste-init`):** Capture existing CSS/Tailwind tokens into `DESIGN.md` and list intentional legacy badges/exceptions under `## Keep` / `## Off`.
4. **Index & Adopt Existing Docs:** Keep `PROJECT_OWN_DOCS` when `ROADMAP.md`/`TODO.md`/`CHANGELOG.md` exist, bind canonical docs via `source-register --persistence LIVING`, and run `agybot brain-index` so agents use fast `agybot recall` instead of scanning whole directories.

---

## 5. Continuous Self-Learning (`/learn` + `/grill-me` + `promote-rule`)

When the owner corrects behavior or establishes a durable preference in chat, persist it immediately in the right layer (never duplicate rules across layers):

| Feedback Kind | Destination | Command |
|---|---|---|
| Architecture, package manager, build/test command, safety invariant | `AGENTS.md` (above `AGYBOT_BOOTSTRAP`, or `--subdir`) | `node .slices/agybot.mjs promote-rule --target agents --rule "..."` |
| Visual system, typography, color, layout Do/Don't | `DESIGN.md` (`## 7. Do's and Don'ts`, `## Keep`, `## Off`) | `node .slices/agybot.mjs promote-rule --target design --rule "..."` |
| Lint waiver or granular anti-slop ban | `.slices/DESIGN_TASTE.md` (`## Bans`, `## Keep`, `## Off`) | `node .slices/agybot.mjs promote-rule --target taste --section Bans --rule "..."` |
| Operational debug/tool/loop discovery | `.slices/AUTO_LEARNINGS.json` + `.agy-vault/learnings/` | `node .slices/agybot.mjs promote-rule --target learned --rule "..."` |
