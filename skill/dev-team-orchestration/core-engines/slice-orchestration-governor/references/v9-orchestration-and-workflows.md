# Orchestration, Dynamic Workflows, Python Quota Engine & Class C Rigor — v9.0.0

## 1. Antigravity Execution Routing (Right Tool, Minimum Quota)

Always start with the lightest mechanism that finishes reliably and escalate only when complexity demands it:

| Situation | Mechanism | Why / Quota Discipline |
|---|---|---|
| Quick side question during long work | **`/btw`** | Answers without interrupting main execution or polluting active plan |
| Single focused feature / Class A–B task | **Dual-Model Orchestrator** (Planner + Builder) + `/plan /grill-me` | High-reasoning Planner explores/plans once; fast Builder writes/tests code |
| Repeated checks, multi-PR review, or bounded test-and-fix loops | **`/run-workflow`** (Python Dynamic Workflow via `agybot workflow-gen`) | Deterministic Python control flow (`phase`, `agent(model="flash")`, `parallel`, `pipeline`, `trajectory`) with zero prompt drift |
| Multi-file / multi-module parallel changes needing peer coordination | **`/swarm`** | Only after single-agent baseline works; disjoint ownership enforced via `agybot scope-check`; waiting workers use zero tokens |
| Multi-hour / multi-day epics with milestone reviews | **`/teamwork`** | Breaks into milestones; reviewer group approves each before advancing |
| Long finish-line refactors/migrations | **`/goal`** | Runs autonomously until explicit build/test finish line passes |
| Live UI/visual verification | **`/browser`** + `chrome://inspect/#remote-debugging` / Playwright | Real clicks, `console.error == 0`, `1280x720` + `390x844`, reload persistence |
| Turning session corrections into permanent rules | **`/learn`** + `agybot promote-rule` | Routes durable lessons into `AGENTS.md`, `DESIGN.md`, `.slices/DESIGN_TASTE.md`, or `.agy-vault/learnings/` |
| Recurring unattended checks (CI triage, issue hygiene) | **`/automation`** | Clean-slate scheduled jobs (desktop app) |

---

## 2. Zero-Dependency Python 3 Stdlib Quota Engine (`scripts/py/`)

All Python helpers rely exclusively on Python 3 standard library (`ast`, `sqlite3`, `json`, `re`, `hashlib`, `subprocess`, `pathlib`) — **zero `pip install` or `venv` required**, with safe Node fallback when Python is unavailable.

1. **Pre-SPEC / Pre-Review Context Slicing (`agybot context-pack`):**
   - Run `node .slices/agybot.mjs context-pack --mode spec|security|performance|logic --max-chars 6000` before launching subagents.
   - Replaces expensive multi-file `read_file` sweeps with AST outlines, imports, compact `git diff -U3`, and mode-specific Red-Team attack vectors.
2. **Local SQLite FTS5 Brain Recall (`agybot recall` / `agybot brain-index`):**
   - Incrementally indexes `AGENTS.md`, `DESIGN.md`, `docs/`, `.slices/`, and `.agy-vault/` into `.slices/brain.db` (skipping unchanged files via `mtime`/`sha256`).
   - Returns top matching `file:line` excerpts in ~250 tokens instead of reading whole documentation folders.
3. **Transcript Impasse Monitor (`impasse_monitor.py` + `PreInvocation` `ephemeralMessage`):**
   - Streams the last 12 turns of `transcript.jsonl` + `FRICTION_LOG.jsonl` automatically in `PreInvocation`.
   - Scores `0–100` across apology/retry loops, repeated same-file read thrashing, consecutive tool failures, and friction spikes:
     - `score >= 55` (`WARNING`, slice score penalty `-10`): injects 1-line `ephemeralMessage` forcing a strategy pivot.
     - `score >= 80` (`IMPASSE`, slice score penalty `-25`): injects `IMPASSE_ALERT` halting blind retries and escalating cleanly via `/grill-me`.
4. **Unified Zero-Token Pre-Handoff Audit (`agybot hygiene-audit --changed`):**
   - Single local pass covering:
     - **Design / Anti-Pill / Anti-Slop:** `U1`, `U9`, `U10`, `U17`–`U26`, `U26_DENSITY`, `D1_HSCREEN` (`min-h-[100dvh]`), `D2_EMOJI_UI`, `D3_SCROLL_LISTENER`, `D4_FAKE_PLACEHOLDER`, `D5_META_LABEL`, `D6_NESTED_CARD`.
     - **Security Pre-Audit:** `S1_PII_LOG`, `S2_SQL_CONCAT`, `S3_DANGEROUS_HTML`, `S4_UNSAFE_TLS_OR_DEBUG`.
     - **Performance & SQL:** `P1_N_PLUS_ONE`, `P2_SELECT_STAR`, `P3_UNSAFE_MIGRATION`.
     - **Clean Code Metrics:** `C1_LONG_FUNCTION` (`>65` lines), `C2_HIGH_ARITY` (`>=6` params).
5. **Antigravity Native v9 Hook Automation (`agybot-v9`):**
   - `PreInvocation` uses `ephemeralMessage` so transient receipts never bloat permanent context.
   - `PreToolUse.overwrite` automatically cleans accidentally pasted shell prompt prefixes (`PS C:\>`) and routes piped test commands (`npm test | tail`) through `.slices/q.mjs` without wasting an LLM denial+retry turn.
   - `PostToolUse` captures real tool execution failures (`error`) straight into `.slices/FRICTION_LOG.jsonl`.

---

## 3. Subagent Prompt Economy & Root-Cause Debugging

### Prompt Economy Contract (Every Subagent Prompt)
- **Context is expensive:** Include only facts that change the answer (pass `context-pack` / `recall` pointers, never paste whole unchanged files).
- **One primary objective + explicit output contract:** State exact format (`file:line | severity | 1-line fix` or JSON schema) and explicit fallback when input is missing.
- **Skip ceremony when trivial:** Do not run multi-stage architecture scaffolds on a 5-line Class A fix.

### Systematic Root-Cause Debugging Protocol (`BUILDER` / `QA`)
1. **Collect Evidence First:** Capture full raw stack trace, exact runtime env/flags, and failing command log via `agybot q -- <cmd>`. Never guess.
2. **Root Cause & Causal Chain:** Distinguish user-visible symptom from broken invariant (*why* was this bug possible? missing validation, race condition, stale cache, config drift?).
3. **Surgical Fix + Regression Vaccine:** Fix the root cause (not a symptom band-aid), prove red-to-green with a targeted test, and verify Layer-2 `test-integrity`.

---

## 4. Architecture & Class C Rigor (SQL, Performance & Offensive Security)

### 3-Layer Architectural Truth (`SPEC`)
Always separate and label:
1. **Current Persisted Runtime / Schema** (truth in code, migrations, and tests — wins whenever docs drift)
2. **Current Code Ownership & Domain Boundaries**
3. **Future Architectural Intent**
Mark non-trivial claims explicitly as **`Evidence`**, **`Inference`**, or **`Unknown`**. Prefer phased evolution (*modular monolith -> facade -> adapter -> strangler*) over disruptive rewrites.

### Class C Database & Performance Checklist
- Follow low-risk migration order: `1) constraints/indexes -> 2) query cleanup -> 3) additive columns/tables -> 4) dual-read/backfill -> 5) destructive drops only when strongly justified`.
- Eliminate N+1 queries (prefer joins/prefetch/batching), avoid `SELECT *`, prefer cursor pagination on large tables, and document cache invalidation triggers explicitly.

### Class C Offensive Security Review Checklist (Red-Team Mode)
- **Zero-Trust Auth & Tenant Isolation:** Every mutation/query enforces auth + tenant/ownership scope server-side (fail closed).
- **Data & Log Hygiene:** Mask PII (`password`, `token`, `cpf`, `email`, `phone`) in logs (`[REDACTED]`), hide stack traces in production responses, remove `X-Powered-By`/`Server` leaks.
- **Hardening & Abuse Prevention:** Apply HSTS/CSP/`X-Frame-Options`, parameterized queries only, rate limits on auth/public/billing endpoints, and immutable audit trails for destructive or financial events.
