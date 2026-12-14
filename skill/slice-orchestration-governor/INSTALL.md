# Install — Slice Orchestration Governor v9.0.0

## Distribution model (GitHub & Cross-Machine Plug-and-Play)

One clean global engine per user/machine:

```text
~/.gemini/config/skills/slice-orchestration-governor
```

When upgrading, the single prior version backup is kept **outside discovery** at `~/.gemini/backups/skills/slice-orchestration-governor-prev` (maximum 1 backup, zero stale shadows inside `~/.gemini/config/skills/`).

Each bound repository stays clean:
- Portable forwarders in `.slices/` (`agy-hook.mjs`, `agybot.mjs`, `slice-governor.mjs`, `secret-scan.mjs`, `design-lint.mjs`, `q.mjs`) pointing to `~/.gemini/config/skills/slice-orchestration-governor` (including zero-dependency Python 3 stdlib modules under `scripts/py/`);
- Managed Antigravity hook key `agybot-v9` in `.agents/hooks.json` using normalized machine-local absolute paths (`SessionStart`, `PreInvocation` + `ephemeralMessage`, `PreToolUse` + `overwrite`, `PostToolUse`, `PostInvocation`, `Stop`), automatically migrating/removing legacy `agybot-v7` and `agybot-v8` keys;
- `.slices/`, `.agy-vault/`, `.agy-backups/`, `.scratch/` (plus untracked `.agents/hooks.json`) automatically added to local `.git/info/exclude` so Git stays clean for PRs;
- Compact managed bootstrap block in `AGENTS.md` below the project's own Product Constitution.

## Quick Install / Upgrade (Any Computer)

**Windows:** extract the release folder or clone from GitHub and run `INSTALAR_WINDOWS.bat`

**macOS / Linux:**
```bash
bash INSTALAR_MAC_LINUX.sh
```

Or install global engine only via CLI:
```bash
node scripts/install.mjs --non-interactive --global-only
```

## Bind or Upgrade Any Existing Project

Inside (or targeting) any project repository:
```bash
node ~/.gemini/config/skills/slice-orchestration-governor/scripts/install.mjs --non-interactive --bind-only --bind-project /path/to/project
```

Check full environment readiness (Git, Node, Python 3 stdlib engine, Zero-Shadow, `AGENTS.md` token health, `DESIGN.md`, hooks, and Chrome Remote Debugging `chrome://inspect/#remote-debugging` vs Playwright):
```bash
node .slices/agybot.mjs doctor
```

Existing `onboardedAt`, Vault, `tracking`, and project rules are preserved automatically (zero re-onboarding), while predictive v9.0.0 Total Autonomy defaults (`autoLearn`, `autoUpdateTodo`, `autoUpdateChangelog`, `autoRepairMaxRounds=3`, `testIntegrityGuard`, `browserTesting`, and Python stdlib helpers) activate immediately.

## Authoritative Verification Gate

```bash
node --check scripts/agybot.mjs scripts/autonomy-engine.mjs scripts/antigravity-hook.mjs scripts/install.mjs scripts/slice-governor.mjs scripts/secret-scan.mjs scripts/design-lint.mjs scripts/q.mjs scripts/self-test-v9.0.0.mjs
python -m py_compile scripts/py/impasse_monitor.py scripts/py/context_packer.py scripts/py/vault_index.py scripts/py/hygiene_ast_audit.py scripts/py/workflow_templates.py
node scripts/self-test-v9.0.0.mjs
```
