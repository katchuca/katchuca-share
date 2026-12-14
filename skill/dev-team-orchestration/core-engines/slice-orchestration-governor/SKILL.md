---
name: slice-orchestration-governor
version: 9.0.0
description: >-
  Plug-and-play Total-Autonomy engineering governor (v9.0.0) with zero-dependency Python 3
  stdlib quota-saving engine (SQLite FTS5 recall, AST/diff context packer, transcript impasse
  monitor, unified Design/Security/Perf/Clean auditor, /run-workflow templates), Antigravity v9
  hooks (ephemeralMessage, PreToolUse.overwrite, PostToolUse, zero false-positive auto-intake),
  compact AGENTS.md + 9-section DESIGN.md + anti-pill AGY_UX_V2, Dual-Model Orchestrator /
  /run-workflow / /swarm routing, continuous /learn & /grill-me, and Zero-Shadow global runtime.
---

# Slice Orchestration Governor v9.0.0

## Core Rule & Governance Precedence
**Total Autonomy + Quota Economy inside Governance.** Under `AUTONOMY_FIRST` + `QUALIFIED_AUTO`, resolve technical details locally using zero-token Python stdlib helpers before spending LLM quota; auto-update `TODO.md` + `CHANGELOG.md` + `MASTER_SLICE_CHECKLIST.md`; capture tool errors (`PostToolUse`) and learnings (`/learn` + `autoLearn`); run bounded 3-round self-repair; and interrupt the owner **only** for material product/scope/irreversible decisions, high impasse score (`>= 80`), or unconfigured browser/visual gates (`MATERIAL_ONLY`).

```text
EXPLICIT USER INSTRUCTIONS (current task)
  > PROJECT CONSTITUTION (AGENTS.md <150 lines, above AGYBOT_BOOTSTRAP) & CANONICAL SPEC
    > PROJECT DESIGN SYSTEM (9-section DESIGN.md) & TASTE WAIVERS (.slices/DESIGN_TASTE.md)
      > ZERO-TOKEN PYTHON HYGIENE/SECURITY/CLEAN AUDIT & GLOBAL GOVERNOR DEFAULTS
```

> [!IMPORTANT]
> **HOOK UNBLOCK & ZERO-FALSE-BLOCK RULE:**
> NEVER read hook source (`antigravity-hook.mjs`) to diagnose denials. Routine scoped work under `AUTONOMY_FIRST` auto-intakes seamlessly. If a high-risk command (`deploy`/`remote`/`worktree`) or `READ_ONLY` turn returns `BLOQUEADO_POR_INTAKE`, execute the exact `intake --directive` command printed in the denial.

---

## Modern Antigravity Orchestration & Quota Routing
Choose the cheapest execution mechanism that finishes reliably:
- **Focused Class A / B tasks:** **Dual-Model Orchestrator** (high-reasoning Planner + fast Builder, `/plan /grill-me` first) + isolated `QA`/`Reviewer`.
- **Repeated fan-out, PR reviews, or bounded test-and-fix loops:** **`/run-workflow`** (Python Dynamic Workflows using `phase`, `agent(model="flash")`, `parallel`, `pipeline`, `trajectory` — scaffold via `agybot workflow-gen`).
- **Multi-file parallel work needing cross-agent discussion:** **`/swarm`** (only after single-agent baseline works; verify disjoint scopes with `agybot scope-check`).
- **Multi-hour/day milestones:** **`/teamwork`** (milestone + reviewer gate) or **`/goal`** (finish-line loop). Side queries without interrupting: **`/btw`**. Persist corrections: **`/learn`** + `agybot promote-rule`.
- **Class C / D (Auth/RLS, Billing, SQL Migrations, Security):** Run `context-pack --mode security` + `hygiene-audit --changed` first, enforce 3-layer architectural truth (*runtime schema / code ownership / future intent*), additive-first migrations, and Red-Team review (`file:line | P0–P3 | 1-line fix`).

---

## Zero-Dependency Python 3 Stdlib Engine (`scripts/py/`, `0` pip installs)
Run these local scripts to slash token usage and catch defects before LLM review:
1. **`agybot recall --query "<topic>"`** — SQLite + FTS5 incremental search across `AGENTS.md`, `DESIGN.md`, `docs/`, `.slices/`, and `.agy-vault/` returning exact `file:line` excerpts.
2. **`agybot context-pack --mode spec|security|performance|logic`** — Token-budgeted AST outlines + `git diff -U3` + Red-Team attack vectors (`< 1.5k` tokens).
3. **`agybot hygiene-audit --changed`** — Single-pass zero-token static audit covering Anti-Pill/Anti-Slop (`U1`–`U26`, `D1_HSCREEN` `100dvh`, `D2_EMOJI_UI`, `D3_SCROLL_LISTENER`, `D4_FAKE_PLACEHOLDER`, `D5_META_LABEL`, `D6_NESTED_CARD`), Security (`S1_PII_LOG`, `S2_SQL_CONCAT`, `S3_DANGEROUS_HTML`, `S4_UNSAFE_TLS_OR_DEBUG`), Perf/SQL (`P1_N_PLUS_ONE`, `P2_SELECT_STAR`, `P3_UNSAFE_MIGRATION`), and Clean Code (`C1_LONG_FUNCTION`, `C2_HIGH_ARITY`).
4. **`agybot impasse-check`** — Automatic `PreInvocation` + CLI analysis of `transcript.jsonl` & `FRICTION_LOG.jsonl` (`score 0–100`; injects `ephemeralMessage` pivot at `>= 55` and `/grill-me` escalation at `>= 80`).
5. **`agybot workflow-gen --kind fanout-review|test-fix-loop|migration-audit`** — Emits Antigravity `/run-workflow` Python scripts.

---

## References (Progressive Disclosure — Read Only When Needed)
- `references/v9-orchestration-and-workflows.md` — Dual-Model Orchestrator, `/run-workflow`, `/swarm`, Python quota engine, root-cause debugging, Class C SQL/security checklists.
- `references/greenfield-and-brownfield-playbooks.md` — Compact `AGENTS.md` (<150 lines, `agents-audit`, monorepo `--subdir`), 9-section `DESIGN.md` (`design-md-init`), `promote-rule`, `/learn`.
- `references/onboarding-and-autonomy.md` — 7-step setup (`tracking` + `browser-mode` + conversational shortcut tour), `doctor`, `autoLearn`, `autoUpdateChangelog`, `hawd`.
- `references/browser-verification-and-preflight.md` — `/browser`, `chrome://inspect/#remote-debugging` (`chrome_devtools` MCP) + Playwright headless, guided `/grill-me`, `1280x720` + `390x844` + reload persistence.
- `references/visual-ux-polish-gate.md` + `references/taste-file-spec.md` — `AGY_UX_V2` (`U1`–`U26`, `D1`–`D6`), `DESIGN.md` + `.slices/DESIGN_TASTE.md`.
- `references/global-runtime-and-project-binding.md` — Zero-Shadow global engine (`~/.gemini/config/skills/slice-orchestration-governor`), `.git/info/exclude`, `agybot-v9` hooks.

## Key Commands (`.slices/agybot.mjs`)
```bash
node .slices/agybot.mjs doctor                    # Git/Node/Python stdlib, Zero-Shadow, AGENTS health, browser
node .slices/agybot.mjs lifecycle-probe           # Detect GREENFIELD vs BROWNFIELD + AGENTS/DESIGN.md gaps
node .slices/agybot.mjs scaffold-constitution     # Compact AGENTS.md (<150 lines) with exact commands & index
node .slices/agybot.mjs agents-audit              # Check AGENTS.md token budget, commands & DoD
node .slices/agybot.mjs design-md-init            # Create 9-section DESIGN.md absorbing repo CSS/Tailwind tokens
node .slices/agybot.mjs design-taste-init         # Initialize .slices/DESIGN_TASTE.md anti-pill/anti-slop rules
node .slices/agybot.mjs promote-rule --target agents|design|taste|learned --rule "..."
node .slices/agybot.mjs recall --query "..."      # Instant SQLite FTS5 memory/docs lookup (file:line)
node .slices/agybot.mjs context-pack --mode spec  # Compact AST + diff + Red-Team review packet
node .slices/agybot.mjs hygiene-audit --changed   # Zero-token Design + Security + Perf + Clean Code audit
node .slices/agybot.mjs impasse-check             # Transcript loop/thrashing score (0-100)
node .slices/agybot.mjs workflow-gen --list       # Generate Antigravity /run-workflow Python scripts
node .slices/agybot.mjs record --type feat --summary "..." # Log ad-hoc fix/feat/deploy to TODO+CHANGELOG+MASTER
node .slices/agybot.mjs q -- <test-cmd>           # Unpiped quiet runner + 2-fail LOOP_DETECTED breaker
node .slices/agybot.mjs handoff-verify            # Physical parity + secret scan + integrity + auto tracking
```
