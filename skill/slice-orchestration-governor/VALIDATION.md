# Validation — Slice Orchestration Governor v9.0.0

Run on the **unedited package**:

```bash
node --check scripts/agybot.mjs scripts/autonomy-engine.mjs scripts/antigravity-hook.mjs scripts/install.mjs scripts/slice-governor.mjs scripts/verify-slice-gate.mjs scripts/secret-scan.mjs scripts/design-lint.mjs scripts/q.mjs scripts/agentapi.mjs scripts/self-test-v9.0.0.mjs
python -m py_compile scripts/py/impasse_monitor.py scripts/py/context_packer.py scripts/py/vault_index.py scripts/py/hygiene_ast_audit.py scripts/py/workflow_templates.py
node scripts/self-test-v9.0.0.mjs
node scripts/secret-scan.mjs --dir . --json
```

`self-test-v9.0.0.mjs` covers (`T1`–`T55`):
- `T1`–`T45`: Full v8.3.0 baseline (Hardening-3, quote-aware `splitCommandSegments`, non-deadlocking `LIVING`/`FROZEN` source drift, `NATIVE_SUBAGENTS`, `secret-scan`, `design-lint`, `q.mjs`, `handoff-verify`, Zero-Shadow single-backup outside discovery, `.git/info/exclude`, universal multilingual intent, `intake --directive` mid-turn unblock, `doctor`, `browser-config`, Layer-2 `test-integrity`, `autoLearn`, `scope-check`, 7-step Total-Autonomy onboarding, auto TODO/CHANGELOG/MASTER audit tracking, duplicate projection collapse, Greenfield/Brownfield playbooks, Anti-Pill `U1/U9/U26/U26_DENSITY`, white-label hygiene gate);
- `T46`: Python `impasse_monitor.py` (`CLEAR` vs `IMPASSE` score `>= 80` + `-25` scorePenalty) + live `PreInvocation` `ephemeralMessage` injection of `IMPASSE_ALERT`;
- `T47`: Zero false-positive `PreToolUse` auto-intake under `AUTONOMY_FIRST` for routine edits/tests while keeping high-risk `worktree`/`remote` commands gated;
- `T48`: `PreToolUse.overwrite` (Command-Only prompt strip + automatic `q.mjs` unpipe rewrite), `PostToolUse` automatic `FRICTION_LOG.jsonl` error telemetry, and `PostInvocation`;
- `T49`: Python `context_packer.py` (AST outline + diff + anti-overflow token cap + Red-Team vectors for `spec`/`security`/`performance`/`logic`);
- `T50`: Python `vault_index.py` SQLite + FTS5 incremental indexing (`brain-index`) and `recall --query` exact `file:line` snippets;
- `T51`: Python `hygiene_ast_audit.py` unified zero-token auditor (`D1`–`D6`, `U1/U9/U26`, `S1`–`S4`, `P1`–`P3`, `C1`–`C2` + `DESIGN.md` `## Off` waiver);
- `T52`: 9-section `DESIGN.md` creation (`design-md-init`) absorbing repo CSS variables + idempotency + `promote-rule --target design`;
- `T53`: Compact `AGENTS.md` (`scaffold-constitution` auto-detecting `pnpm` + scripts + Progressive Disclosure + monorepo `--subdir`) and `agents-audit` (`OPTIMAL` vs `HEAVY` > 250 lines);
- `T54`: Python `workflow_templates.py` (`workflow-gen --list` and `/run-workflow` Python script generation);
- `T55`: `install.mjs --bind-only` writes `agybot-v9` (cleaning legacy `agybot-v7`/`agybot-v8`) with all 6 lifecycle hooks and `doctor` reports `pythonEngine.available: true` with all 5 stdlib modules.
