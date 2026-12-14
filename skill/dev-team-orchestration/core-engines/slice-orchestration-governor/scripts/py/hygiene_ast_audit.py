#!/usr/bin/env python3
"""
Unified Zero-Token Hygiene, Anti-Slop, Security & Clean-Code Auditor (Python stdlib only)
Combines Design/Anti-Pill (AGY_UX_V2 + DESIGN.md), Security Pre-Audit, Class-C SQL/Perf,
and AST Clean-Code checks in one deterministic local pass before invoking LLM reviewers.
"""
import argparse
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "build", "coverage", ".slices", ".agents", ".agy-vault", ".agy-backups", ".scratch", "__pycache__"}
UI_EXT = {".tsx", ".jsx", ".css", ".html"}
CODE_EXT = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".sql"}

INTERACTIVE_RE = re.compile(
    r"""<(?:button|a|input|select|textarea)\b|onClick=|onChange=|href=|role=["'](?:button|tab|switch|link)["']|type=["'](?:submit|button)["']""",
    re.IGNORECASE,
)
NON_PILL_CIRCLE_RE = re.compile(
    r"""\b(?:avatar|spinner|animate-spin|sr-only|aria-hidden|switch|toggle|progress|skeleton)\b""",
    re.IGNORECASE,
)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u26FF\u2700-\u27BF]")
FAKE_PLACEHOLDER_RE = re.compile(r"\b(?:John Doe|Jane Doe|Sarah Chan|Acme Corp|Acme Inc|SmartFlow|1234567|99\.99%)\b", re.IGNORECASE)
META_LABEL_RE = re.compile(r">\s*(?:SECTION|QUESTION|STEP|BLOCK)\s+0?\d\s*<", re.IGNORECASE)
PII_LOG_RE = re.compile(
    r"""\b(?:console\.(?:log|info|warn|debug)|logger\.(?:info|debug|warn|error)|print)\s*\([^)]*\b(?:password|passwd|secret|token|apiKey|api_key|cpf|ssn|creditCard|credit_card|authorization)\b""",
    re.IGNORECASE,
)
SQL_CONCAT_RE = re.compile(
    r"""(?:["'`]\s*(?:SELECT|INSERT|UPDATE|DELETE)\b[^"'`]*\$\{|f["']\s*(?:SELECT|INSERT|UPDATE|DELETE)\b[^"']*\{)""",
    re.IGNORECASE,
)
UNSAFE_MIGRATION_RE = re.compile(r"\b(?:DROP\s+TABLE|DROP\s+COLUMN|TRUNCATE\s+TABLE)\b", re.IGNORECASE)
SELECT_STAR_RE = re.compile(r"""["'`]\s*SELECT\s+\*\s+FROM\b""", re.IGNORECASE)


def load_disabled_rules(root):
    disabled = set()
    for rel in ("DESIGN.md", ".slices/DESIGN_TASTE.md", ".unslop-ui/taste.md"):
        p = Path(root) / rel
        if not p.is_file():
            continue
        in_off = False
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if re.match(r"^##\s+Off\b", line, re.IGNORECASE):
                in_off = True
                continue
            if re.match(r"^##\s+", line):
                in_off = False
                continue
            if in_off:
                m = re.match(r"^\s*[-*]\s*([A-Z]\d+(?:_[A-Z0-9]+)?)\b", line, re.IGNORECASE)
                if m:
                    disabled.add(m.group(1).upper())
    return disabled


def collect_files(root, target_dir=None, single_file=None, changed=False, base="HEAD"):
    root_p = Path(root).resolve()
    if single_file:
        return [single_file.replace("\\", "/")]
    if changed:
        out = []
        for cmd in (["git", "diff", "--name-only", "--diff-filter=ACMR", base], ["git", "status", "--porcelain"]):
            try:
                p = subprocess.run(cmd, cwd=str(root_p), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", timeout=10)
                if p.returncode == 0:
                    for line in p.stdout.splitlines():
                        if cmd[1] == "status":
                            if len(line) > 3 and not line.startswith(" D"):
                                rel = line[3:].strip().strip('"').replace("\\", "/")
                                if " -> " in rel:
                                    rel = rel.split(" -> ", 1)[1].strip().strip('"')
                                out.append(rel)
                        elif line.strip():
                            out.append(line.strip().replace("\\", "/"))
            except Exception:
                pass
        return sorted(set(f for f in out if Path(f).suffix.lower() in (UI_EXT | CODE_EXT) and not f.startswith((".slices/", ".agents/", "node_modules/"))))

    base_dir = (root_p / target_dir) if target_dir else root_p
    acc = []
    if not base_dir.exists():
        return acc
    for cur, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS]
        for fn in sorted(files):
            fp = Path(cur) / fn
            if fp.suffix.lower() in (UI_EXT | CODE_EXT):
                acc.append(str(fp.relative_to(root_p)).replace("\\", "/"))
    return acc


def is_test_file(rel):
    low = rel.lower()
    return any(tok in low for tok in (".test.", ".spec.", "__tests__", "/tests/", "test_", "self-test"))


def audit_ui_file(rel, lines, disabled, surface_mode):
    findings = []
    pills = 0
    card_depth = 0
    for idx, line in enumerate(lines):
        if re.search(r"design-lint:\s*ok|hygiene-audit:\s*ok", line, re.IGNORECASE):
            continue
        lno = idx + 1
        interactive = bool(INTERACTIVE_RE.search(line))
        non_pill_circle = bool(NON_PILL_CIRCLE_RE.search(line)) or (
            bool(re.search(r"\bw-(?:1|1\.5|2|2\.5|3|3\.5|6|7|8|9|10|11|12)\b", line))
            and bool(re.search(r"\bh-(?:1|1\.5|2|2\.5|3|3\.5|6|7|8|9|10|11|12)\b", line))
            and not bool(re.search(r"\bpx-\d+", line))
        )

        # U1: Eyebrow pill/uppercase above h1-h3
        if "U1" not in disabled and not interactive and re.search(r"<(?:span|div|p)\b[^>]*?(?:\brounded-full\b|\buppercase\b[^>\n]*\btracking-(?:wider|widest)\b)", line, re.IGNORECASE):
            nearby = "\n".join(lines[idx + 1: idx + 5])
            if re.search(r"<h[1-3]\b", nearby, re.IGNORECASE):
                findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "U1", "message": "Decorative eyebrow/pill above heading"})

        # U9: Hardcoded promo badge
        if "U9" not in disabled and not interactive and not re.search(r"\{[^}]*(?:&&|\?)", line):
            if re.search(r"<(?:span|div)\b[^>]*?(?:\brounded-full\b|\bbadge\b|\bpill\b)[^>]*>[^<{]*\b(?:LIVE|AO VIVO|NEW|NOVO|AI|IA|PRO|BETA|FREE|GR[AÁ]TIS|HOT|POPULAR|FEATURED)\b", line, re.IGNORECASE):
                findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "U9", "message": "Hardcoded promotional/status pill without live conditional state"})

        # U26: Non-interactive decorative rounded-full pill
        if "U26" not in disabled and not interactive and not non_pill_circle:
            if re.search(r"<(?:span|div)\b[^>]*\brounded-full\b[^>]*>", line, re.IGNORECASE) and re.search(r"\b(?:px-|py-|border\b|bg-)", line, re.IGNORECASE):
                pills += 1
                findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "U26", "message": "Non-interactive decorative rounded-full pill"})

        if "U10" not in disabled and "animate-pulse" in line and not re.search(r"skeleton|placeholder", line, re.IGNORECASE):
            findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "U10", "message": "Static animate-pulse without skeleton semantics"})

        if "U24" not in disabled and re.search(r"\b(border-l-4|border-t-\[3px\]|border-r-4|shadow-\[inset_4px_0_0_)", line) and not re.search(r'role=["\']alert["\']|alert|error|warning', line, re.IGNORECASE):
            findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "U24", "message": "Unsemantic colored edge accent stripe"})

        if "U19" not in disabled and re.search(r"\b(font-black|font-extrabold)\b|font-weight\s*:\s*(800|900)\b", line):
            findings.append({"category": "design", "severity": "LOW", "file": rel, "line": lno, "rule": "U19", "message": "Extra-heavy font weight (prefer 500/600 tokens unless canonical)"})

        if "U20" not in disabled and re.search(r"\b(transition-all|animate-bounce|whileInView)\b", line):
            findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "U20", "message": "Decorative motion or transition-all (use explicit transform/opacity 150ms)"})

        if "U21" not in disabled and re.search(r">[^<\n]{1,40}\s→\s*<\/|\b(Learn more|Saiba mais|Clique aqui|Click here)\s*→", line):
            findings.append({"category": "design", "severity": "LOW", "file": rel, "line": lno, "rule": "U21", "message": "Decorative arrow glyph after button/link text"})

        if surface_mode and "U17" not in disabled and re.search(r"\bbg-clip-text\b|shadow-\[0_0_\d+px_", line):
            findings.append({"category": "design", "severity": "LOW", "file": rel, "line": lno, "rule": "U17", "message": "Decorative gradient text or neon glow (--surface)"})

        # New v9 Design Taste rules
        if "D1_HSCREEN" not in disabled and re.search(r"\bh-screen\b", line) and "100dvh" not in line:
            findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "D1_HSCREEN", "message": "Use min-h-[100dvh] instead of h-screen for mobile viewport stability"})

        if "D2_EMOJI_UI" not in disabled and EMOJI_RE.search(line):
            findings.append({"category": "design", "severity": "LOW", "file": rel, "line": lno, "rule": "D2_EMOJI_UI", "message": "Emoji found in UI source; use project icon primitives/SVG"})

        if "D3_SCROLL_LISTENER" not in disabled and re.search(r"window\.addEventListener\s*\(\s*['\"]scroll['\"]|transition-(?:all|width|height)\b", line):
            findings.append({"category": "design", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "D3_SCROLL_LISTENER", "message": "Avoid raw window scroll listeners or layout-property transitions"})

        if "D4_FAKE_PLACEHOLDER" not in disabled and FAKE_PLACEHOLDER_RE.search(line):
            findings.append({"category": "design", "severity": "LOW", "file": rel, "line": lno, "rule": "D4_FAKE_PLACEHOLDER", "message": "Generic AI placeholder data detected (use realistic domain fixtures)"})

        if "D5_META_LABEL" not in disabled and META_LABEL_RE.search(line):
            findings.append({"category": "design", "severity": "LOW", "file": rel, "line": lno, "rule": "D5_META_LABEL", "message": "Cheap meta-label (SECTION 01 / QUESTION 05) detected"})

        # Simple card nesting heuristic
        if "D6_NESTED_CARD" not in disabled:
            if re.search(r"<(?:div|section|article|Card)\b[^>]*className=[^>]*\b(?:rounded-(?:xl|2xl|lg)\b[^>]*\bborder\b|\bcard\b)", line, re.IGNORECASE):
                card_depth += 1
                if card_depth >= 3:
                    findings.append({"category": "design", "severity": "LOW", "file": rel, "line": lno, "rule": "D6_NESTED_CARD", "message": "Deep card-inside-card nesting detected; flatten with border-t/divide-y or spacing"})
            if re.search(r"</(?:div|section|article|Card)>", line) and card_depth > 0:
                card_depth -= 1

    if pills >= 3 and "U26_DENSITY" not in disabled and "U26" not in disabled:
        findings.append({"category": "design", "severity": "HIGH", "file": rel, "line": 1, "rule": "U26_DENSITY", "message": f"Excessive pill density ({pills} non-interactive rounded-full pills in one file)"})
    return findings


def audit_code_file(rel, content, lines, disabled, check_sec, check_perf, check_clean):
    findings = []
    ext = Path(rel).suffix.lower()
    in_test = is_test_file(rel)

    in_loop_depth = 0
    for idx, line in enumerate(lines):
        if re.search(r"hygiene-audit:\s*ok", line, re.IGNORECASE):
            continue
        lno = idx + 1
        if check_sec and not in_test:
            if "S1_PII_LOG" not in disabled and PII_LOG_RE.search(line) and "[FILTRADO]" not in line and "[REDACTED]" not in line:
                findings.append({"category": "security", "severity": "HIGH", "file": rel, "line": lno, "rule": "S1_PII_LOG", "message": "Potential PII/secret logged directly without masking"})
            if "S2_SQL_CONCAT" not in disabled and SQL_CONCAT_RE.search(line):
                findings.append({"category": "security", "severity": "HIGH", "file": rel, "line": lno, "rule": "S2_SQL_CONCAT", "message": "Interpolated SQL query string detected; use parameterized queries"})
            if "S3_DANGEROUS_HTML" not in disabled and re.search(r"dangerouslySetInnerHTML|\binnerHTML\s*=", line):
                findings.append({"category": "security", "severity": "HIGH", "file": rel, "line": lno, "rule": "S3_DANGEROUS_HTML", "message": "Raw HTML injection surface detected; ensure strict sanitization"})
            if "S4_UNSAFE_TLS_OR_DEBUG" not in disabled and re.search(r"rejectUnauthorized\s*:\s*false|verify\s*=\s*False\b", line):
                findings.append({"category": "security", "severity": "HIGH", "file": rel, "line": lno, "rule": "S4_UNSAFE_TLS_OR_DEBUG", "message": "TLS verification disabled"})

        if check_perf and not in_test:
            if re.search(r"\b(?:for\s*\(|for\s+\w+\s+in\b|\.map\s*\(\s*async\b|\.forEach\s*\(\s*async\b|while\s*\()", line):
                in_loop_depth += 1
            if in_loop_depth > 0 and "P1_N_PLUS_ONE" not in disabled and re.search(r"\bawait\s+(?:prisma|db|knex|sequelize|fetch|axios|client\.query|pool\.query)\b|\.objects\.(?:get|filter)\(", line):
                findings.append({"category": "performance", "severity": "MEDIUM", "file": rel, "line": lno, "rule": "P1_N_PLUS_ONE", "message": "Potential N+1 query/network call inside loop"})
            if "}" in line and in_loop_depth > 0:
                in_loop_depth = max(0, in_loop_depth - 1)
            if "P2_SELECT_STAR" not in disabled and SELECT_STAR_RE.search(line):
                findings.append({"category": "performance", "severity": "LOW", "file": rel, "line": lno, "rule": "P2_SELECT_STAR", "message": "SELECT * detected; project explicit columns"})
            if ext == ".sql" and "P3_UNSAFE_MIGRATION" not in disabled and UNSAFE_MIGRATION_RE.search(line) and "safe-migration" not in line.lower():
                findings.append({"category": "performance", "severity": "HIGH", "file": rel, "line": lno, "rule": "P3_UNSAFE_MIGRATION", "message": "Destructive SQL migration detected without explicit safe-migration justification"})

    if check_clean and not in_test and ext == ".py":
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    end = getattr(node, "end_lineno", node.lineno)
                    length = end - node.lineno + 1
                    arity = len(node.args.args) + len(node.args.kwonlyargs)
                    if "C1_LONG_FUNCTION" not in disabled and length > 65:
                        findings.append({"category": "clean", "severity": "INFO", "file": rel, "line": node.lineno, "rule": "C1_LONG_FUNCTION", "message": f"Function '{node.name}' spans {length} lines (>65); consider decomposition"})
                    if "C2_HIGH_ARITY" not in disabled and arity >= 6:
                        findings.append({"category": "clean", "severity": "INFO", "file": rel, "line": node.lineno, "rule": "C2_HIGH_ARITY", "message": f"Function '{node.name}' takes {arity} parameters (>=6); consider options object"})
        except SyntaxError:
            pass

    return findings


def main():
    parser = argparse.ArgumentParser(description="Zero-token hygiene, anti-slop, security & clean-code auditor.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--dir", default=None)
    parser.add_argument("--file", default=None)
    parser.add_argument("--changed", action="store_true")
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("--surface", action="store_true")
    parser.add_argument("--categories", default="all", help="Comma-separated: all|design|security|performance|clean")
    parser.add_argument("--strict-clean", action="store_true", help="Treat clean-code INFO findings as failing")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    cats = {c.strip().lower() for c in args.categories.split(",") if c.strip()}
    if "all" in cats:
        cats = {"design", "security", "performance", "clean"}

    root_p = Path(args.root).resolve()
    disabled = load_disabled_rules(str(root_p))
    files = collect_files(str(root_p), target_dir=args.dir, single_file=args.file, changed=args.changed, base=args.base)

    all_findings = []
    for rel in files:
        fp = root_p / rel
        if not fp.is_file():
            continue
        content = fp.read_text(encoding="utf-8", errors="replace")
        lines = content.splitlines()
        ext = fp.suffix.lower()
        if "design" in cats and ext in UI_EXT:
            all_findings.extend(audit_ui_file(rel, lines, disabled, args.surface))
        if ext in CODE_EXT:
            all_findings.extend(
                audit_code_file(
                    rel, content, lines, disabled,
                    check_sec="security" in cats,
                    check_perf="performance" in cats,
                    check_clean="clean" in cats,
                )
            )

    summary = {k: sum(1 for f in all_findings if f["category"] == k) for k in ("design", "security", "performance", "clean")}
    blocking = [f for f in all_findings if f["severity"] in ("HIGH", "MEDIUM") or (args.strict_clean and f["category"] == "clean")]
    deduction = min(40, sum(8 if f["severity"] == "HIGH" else 4 if f["severity"] == "MEDIUM" else 1 for f in all_findings))
    payload = {
        "ok": len(blocking) == 0,
        "engine": "python-stdlib",
        "filesScanned": len(files),
        "disabledRules": sorted(disabled),
        "summary": summary,
        "blockingCount": len(blocking),
        "scoreDeduction": deduction,
        "findings": all_findings[:80],
    }

    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        if all_findings:
            for f in all_findings[:40]:
                print(f"HYGIENE_AUDIT {f['file']}:{f['line']} [{f['rule']}/{f['severity']}] {f['message']}")
            print(f"HYGIENE_AUDIT_{'FAIL' if blocking else 'WARN'} blocking={len(blocking)} total={len(all_findings)} files={len(files)}")
        else:
            print(f"HYGIENE_AUDIT_PASS files={len(files)}")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
