#!/usr/bin/env python3
"""
AST & Git Diff Context Packer + Red-Team Packet Builder (Python stdlib only)
Produces compact, token-budgeted architectural & adversarial review packets
so subagents (SPEC, QA, Auditor) do not waste quota reading full files repeatedly.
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

MODE_VECTORS = {
    "spec": [
        "Separate current persisted runtime/schema from code ownership and future intent.",
        "Classify key architectural claims as Evidence, Inference, or Unknown.",
        "Identify exact write scopes and smallest reversible evolution path.",
    ],
    "security": [
        "Auth, RBAC, and tenant isolation (RLS / ownership checks on every mutation).",
        "Secrets & PII hygiene (zero tokens/CPF/passwords/emails in logs or responses).",
        "Injection vectors (SQL concatenation, raw HTML, shell interpolation, SSRF).",
        "Rate limits, idempotency keys, and safe defaults (fail-closed).",
    ],
    "performance": [
        "N+1 database/network calls inside loops; missing bulk/prefetch/indexes.",
        "Payload bloat (SELECT * or unfiltered joins) and missing cursor pagination.",
        "UI layout thrashing (scroll listeners, animating top/left/width/height).",
        "Cache invalidation correctness and hot-path contention.",
    ],
    "logic": [
        "Race conditions, concurrent writes, and non-atomic state transitions.",
        "Boundary inputs: null, empty arrays/strings, zero/negative numbers, timezone drift.",
        "Partial failure recovery (post-commit side effects vs rolled-back transactions).",
        "Regression edge cases and broken invariants against canonical spec.",
    ],
}

JS_IMPORT_RE = re.compile(r"""^\s*import\s+.*?\s+from\s+['"]([^'"]+)['"]""", re.MULTILINE)
JS_SYMBOL_RE = re.compile(
    r"""^\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function|class|const|let)\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:=\s*(?:async\s*)?\(([^)]*)\)\s*=>|\(([^)]*)\)|\{|extends\b)""",
    re.MULTILINE,
)


def run_git(root, args):
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        return proc.returncode, proc.stdout
    except Exception:
        return 1, ""


def changed_files_from_git(root, base):
    files = []
    rc, out = run_git(root, ["diff", "--name-only", "--diff-filter=ACMR", base])
    if rc == 0 and out.strip():
        files.extend(line.strip().replace("\\", "/") for line in out.splitlines() if line.strip())
    rc2, out2 = run_git(root, ["status", "--porcelain"])
    if rc2 == 0 and out2.strip():
        for line in out2.splitlines():
            if len(line) > 3 and not line.startswith(" D"):
                p = line[3:].strip().strip('"').replace("\\", "/")
                if " -> " in p:
                    p = p.split(" -> ", 1)[1].strip().strip('"')
                if p:
                    files.append(p)
    seen = set()
    ordered = []
    for f in files:
        if f not in seen and not f.startswith((".slices/", ".agy-vault/", ".agy-backups/", "node_modules/")):
            seen.add(f)
            ordered.append(f)
    return ordered


def extract_python_outline(content):
    imports = []
    symbols = []
    try:
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                end = getattr(node, "end_lineno", node.lineno)
                symbols.append({
                    "kind": "async_def" if isinstance(node, ast.AsyncFunctionDef) else "def",
                    "name": node.name,
                    "line": node.lineno,
                    "lines": max(1, end - node.lineno + 1),
                    "args": len(node.args.args) + len(node.args.kwonlyargs),
                })
            elif isinstance(node, ast.ClassDef):
                end = getattr(node, "end_lineno", node.lineno)
                methods = [n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                symbols.append({
                    "kind": "class",
                    "name": node.name,
                    "line": node.lineno,
                    "lines": max(1, end - node.lineno + 1),
                    "methods": methods[:15],
                })
    except SyntaxError:
        pass
    return sorted(set(imports))[:25], symbols[:40]


def extract_js_outline(content):
    imports = sorted(set(JS_IMPORT_RE.findall(content)))[:25]
    symbols = []
    lines = content.splitlines()
    for m in JS_SYMBOL_RE.finditer(content):
        name = m.group(1)
        params_raw = m.group(2) or m.group(3) or ""
        params = [p.strip() for p in params_raw.split(",") if p.strip()]
        line_no = content.count("\n", 0, m.start()) + 1
        symbols.append({"kind": "symbol", "name": name, "line": line_no, "args": len(params)})
    return imports, symbols[:40], len(lines)


def file_diff_snippet(root, rel, base, limit_chars):
    rc, out = run_git(root, ["diff", "-U3", base, "--", rel])
    if rc == 0 and out.strip():
        text = out.strip()
        if len(text) > limit_chars:
            return text[:limit_chars] + "\n... [diff truncated for token budget]"
        return text
    # Untracked new file: head preview
    p = Path(root) / rel
    if p.is_file():
        raw = p.read_text(encoding="utf-8", errors="replace")
        if len(raw) > limit_chars:
            return raw[:limit_chars] + "\n... [new file truncated for token budget]"
        return raw
    return ""


def build_packet(root, mode, files, base, max_chars):
    root_path = Path(root).resolve()
    target_files = files if files else changed_files_from_git(str(root_path), base)
    per_file_budget = max(400, (max_chars // max(1, len(target_files))) if target_files else max_chars)

    entries = []
    total_chars = 0
    truncated_files = 0

    for rel in target_files:
        abs_path = root_path / rel
        if not abs_path.is_file():
            continue
        try:
            content = abs_path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        ext = abs_path.suffix.lower()
        line_count = content.count("\n") + 1
        if ext == ".py":
            imports, symbols = extract_python_outline(content)
        elif ext in (".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx"):
            imports, symbols, _ = extract_js_outline(content)
        else:
            imports, symbols = [], []

        remaining = max(0, max_chars - total_chars)
        snippet_cap = min(per_file_budget, remaining)
        diff_txt = file_diff_snippet(str(root_path), rel, base, snippet_cap) if snippet_cap >= 120 else ""
        if snippet_cap < 120:
            truncated_files += 1
        total_chars += len(diff_txt)

        entries.append({
            "file": rel,
            "lines": line_count,
            "imports": imports,
            "symbols": symbols,
            "diffOrPreview": diff_txt,
        })

    return {
        "ok": True,
        "engine": "python-stdlib",
        "mode": mode,
        "root": str(root_path),
        "base": base,
        "fileCount": len(entries),
        "truncatedFiles": truncated_files,
        "approxTokens": max(1, (total_chars + len(entries) * 160) // 4),
        "vectors": MODE_VECTORS.get(mode, MODE_VECTORS["spec"]),
        "files": entries,
    }


def render_markdown(packet):
    lines = [
        f"# Context & Review Packet ({packet['mode'].upper()})",
        f"- Files: {packet['fileCount']} | Approx tokens: ~{packet['approxTokens']} | Base: `{packet['base']}`",
        "",
        "## Focus Vectors",
    ]
    for v in packet["vectors"]:
        lines.append(f"- {v}")
    lines.append("")
    for item in packet["files"]:
        lines.append(f"## `{item['file']}` ({item['lines']} lines)")
        if item["imports"]:
            lines.append(f"- Imports: `{', '.join(item['imports'][:12])}`")
        if item["symbols"]:
            syms = ", ".join(f"{s['name']}:{s['line']}" for s in item["symbols"][:15])
            lines.append(f"- Symbols: `{syms}`")
        if item["diffOrPreview"]:
            lines.append("```diff")
            lines.append(item["diffOrPreview"])
            lines.append("```")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Token-budgeted AST + git diff context packer.")
    parser.add_argument("--root", default=".", help="Project root")
    parser.add_argument("--mode", choices=["spec", "security", "performance", "logic"], default="spec")
    parser.add_argument("--files", default="", help="Comma-separated relative file paths")
    parser.add_argument("--base", default="HEAD", help="Git diff base")
    parser.add_argument("--max-chars", type=int, default=6000, help="Character budget across diffs")
    parser.add_argument("--format", choices=["json", "markdown"], default="json")
    args = parser.parse_args()

    file_list = [f.strip().replace("\\", "/") for f in args.files.split(",") if f.strip()] if args.files else []
    packet = build_packet(args.root, args.mode, file_list, args.base, args.max_chars)
    if args.format == "markdown":
        print(render_markdown(packet))
    else:
        print(json.dumps(packet, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
