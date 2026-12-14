#!/usr/bin/env python3
"""
Antigravity Dynamic Workflow (/run-workflow) Python Template Generator
Emits quota-efficient deterministic orchestration scripts using Antigravity's
native run_workflow primitives (phase, agent, parallel, pipeline, trajectory, log).
"""
import argparse
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

TEMPLATES = {
    "fanout-review": {
        "description": "Parallel multi-angle review (Security + Performance + Logic) with quota-efficient flash tier and structured JSON schema.",
        "script": '''# Antigravity /run-workflow: Quota-Efficient Parallel Multi-Angle Review
phase("Discover Changed Files")
files = await agent(
    "List changed product files under {target} using git status/diff. Return relative paths only.",
    schema={{"type": "array", "items": {{"type": "string"}}}},
    role="Diff Scout",
    model="{model}",
)
log(f"Reviewing {{len(files)}} file(s)")

angles = [
    ("Security", "Audit for auth/RLS gaps, PII in logs, SQL/HTML injection, missing rate limits."),
    ("Performance", "Audit for N+1 queries, SELECT *, heavy payloads, layout thrashing."),
    ("Logic", "Audit for race conditions, boundary inputs, error recovery, spec mismatches."),
]

phase("Parallel Red-Team Review")
results = await parallel(
    angles,
    lambda item: agent(
        f"Role: {{item[0]}} Reviewer.\\nFiles: {{files}}\\nFocus: {{item[1]}}\\n"
        "Return ONLY real defects as 'file:line | P0-P3 | why it breaks | 1-line fix' or 'PASS'.",
        schema={{"type": "object", "properties": {{"angle": {{"type": "string"}}, "verdict": {{"type": "string"}}, "findings": {{"type": "array", "items": {{"type": "string"}}}}}}, "required": ["angle", "verdict", "findings"]}},
        role=f"{{item[0]}} Reviewer",
        model="{model}",
    ),
)
for r in results:
    log(f"[{{r['angle']}}] {{r['verdict']}} ({{len(r['findings'])}} finding(s))")
results
''',
    },
    "test-fix-loop": {
        "description": "Bounded 3-round test-and-fix deterministic loop preventing prompt drift and runaway retries.",
        "script": '''# Antigravity /run-workflow: Bounded 3-Round Test-and-Fix Loop
phase("Bounded Self-Repair")
fixer = agent(
    "You are a surgical Builder. Fix ONLY the root cause of failing tests in {target}. Never skip tests or delete assertions.",
    role="Surgical Builder",
    model="{model}",
)
final_status = {{"passed": False, "rounds": 0, "summary": ""}}
for attempt in range(1, 4):
    phase(f"Round {{attempt}}")
    check = await agent(
        "Run the project test command unpiped via node .slices/agybot.mjs q -- <test-cmd> and return pass/fail + raw failing file:line.",
        schema={{"type": "object", "properties": {{"passed": {{"type": "boolean"}}, "errorExcerpt": {{"type": "string"}}}}, "required": ["passed", "errorExcerpt"]}},
        role=f"QA Check #{{attempt}}",
        model="flash",
    )
    final_status["rounds"] = attempt
    if check["passed"]:
        final_status["passed"] = True
        final_status["summary"] = f"Tests passed on round {{attempt}}."
        log(final_status["summary"])
        break
    log(f"Round {{attempt}} failed: {{check['errorExcerpt'][:200]}}")
    fix_note = await fixer(
        f"Tests failed with:\\n{{check['errorExcerpt']}}\\nApply minimal root-cause fix and summarize changed file:line.",
        schema={{"type": "string"}},
    )
    final_status["summary"] = fix_note
del fixer
final_status
''',
    },
    "migration-audit": {
        "description": "Staged pipeline for multi-file migrations with per-file worker isolation and reviewer gate.",
        "script": '''# Antigravity /run-workflow: Staged Multi-File Migration Pipeline
phase("Inventory")
items = await agent(
    "Identify independent modules under {target} that need migration. Return relative directory paths.",
    schema={{"type": "array", "items": {{"type": "string"}}}},
    role="Migration Planner",
    model="inherit",
)
log(f"Planned {{len(items)}} disjoint slice(s)")

phase("Sequential / Parallel Execution")
outcomes = await pipeline(
    items,
    lambda mod: agent(
        f"Migrate module {{mod}} preserving behavior, run targeted tests, and return concise verification summary.",
        schema={{"type": "object", "properties": {{"module": {{"type": "string"}}, "ok": {{"type": "boolean"}}, "tests": {{"type": "string"}}}}, "required": ["module", "ok", "tests"]}},
        role=f"Migrate {{mod}}",
        model="{model}",
    ),
)
outcomes
''',
    },
}


def main():
    parser = argparse.ArgumentParser(description="Generate Antigravity /run-workflow Python scripts.")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--kind", choices=list(TEMPLATES.keys()), default="fanout-review")
    parser.add_argument("--target", default=".")
    parser.add_argument("--model", choices=["flash_lite", "flash", "pro", "inherit"], default="flash")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    if args.list:
        print(json.dumps({k: v["description"] for k, v in TEMPLATES.items()}, indent=2))
        return 0

    rendered = TEMPLATES[args.kind]["script"].format(target=args.target, model=args.model)
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(rendered, encoding="utf-8")
        print(json.dumps({"ok": True, "kind": args.kind, "out": str(out_p)}, indent=2))
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    sys.exit(main())
