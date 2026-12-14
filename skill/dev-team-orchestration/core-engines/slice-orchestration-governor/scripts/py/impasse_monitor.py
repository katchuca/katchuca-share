#!/usr/bin/env python3
"""
Transcript & Friction Impasse Detector (Python stdlib only)
Analyzes Antigravity transcript.jsonl & FRICTION_LOG.jsonl with zero LLM tokens
to detect apology loops, read thrashing, and consecutive tool failure streaks.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

APOLOGY_RE = re.compile(
    r"\b(sorry|apologize|apologies|desculpe|desculpa|perd[aã]o|my mistake|erro meu|"
    r"let me try again|vou tentar novamente|still failing|ainda falhando|again failed|"
    r"parece que falhou de novo|attempting again)\b",
    re.IGNORECASE,
)

READ_TOOLS = {"read_file", "view_file", "view_file_outline", "view_code_item", "grep_search", "find_by_name"}
WRITE_TOOLS = {"write_file", "edit_file", "write_to_file", "replace_file_content", "multi_replace_file_content"}


def extract_text(obj):
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        parts = []
        for k in ("text", "content", "message", "output", "error", "reason"):
            v = obj.get(k)
            if isinstance(v, str) and v.strip():
                parts.append(v)
            elif isinstance(v, list):
                for item in v:
                    t = extract_text(item)
                    if t:
                        parts.append(t)
        return "\n".join(parts)
    if isinstance(obj, list):
        return "\n".join(x for x in (extract_text(i) for i in obj) if x)
    return ""


def parse_transcript_lines(lines, lookback):
    records = []
    for raw in lines:
        raw = raw.strip()
        if not raw:
            continue
        try:
            rec = json.loads(raw)
            if isinstance(rec, dict):
                records.append(rec)
        except Exception:
            records.append({"type": "RAW", "text": raw})
    return records[-(lookback * 4):] if lookback > 0 else records


def analyze_records(records, friction_recent=0, threshold_warn=55, threshold_impasse=80):
    if not records and friction_recent == 0:
        return {
            "status": "UNKNOWN",
            "score": 0,
            "confidence": 0.0,
            "reasons": [],
            "recommendation": "CONTINUE",
            "scorePenalty": 0,
            "metrics": {
                "recordsAnalyzed": 0,
                "apologyHits": 0,
                "readCalls": 0,
                "writeCalls": 0,
                "maxSameFileReads": 0,
                "maxErrorStreak": 0,
                "recentFrictionDenials": friction_recent,
            },
        }

    apology_hits = 0
    read_calls = 0
    write_calls = 0
    read_paths = Counter()
    error_streak = 0
    max_error_streak = 0
    tool_calls_seen = 0

    for rec in records:
        rtype = str(rec.get("type") or rec.get("role") or rec.get("source") or "").upper()
        tool_name = str(
            rec.get("tool")
            or rec.get("toolName")
            or (rec.get("toolCall") or {}).get("name")
            or ""
        ).strip().lower()
        status = str(rec.get("status") or "").upper()
        err = str(rec.get("error") or "").strip()

        if tool_name:
            tool_calls_seen += 1
            args = rec.get("args") or (rec.get("toolCall") or {}).get("args") or {}
            if tool_name in READ_TOOLS:
                read_calls += 1
                p = ""
                if isinstance(args, dict):
                    p = str(args.get("Path") or args.get("path") or args.get("AbsolutePath") or args.get("TargetFile") or "").strip()
                if p:
                    read_paths[p] += 1
            elif tool_name in WRITE_TOOLS:
                write_calls += 1

            if status == "ERROR" or bool(err):
                error_streak += 1
                if error_streak > max_error_streak:
                    max_error_streak = error_streak
            elif status in ("DONE", "OK", "SUCCESS"):
                error_streak = 0
        else:
            if "USER" not in rtype:
                txt = extract_text(rec)
                if txt and APOLOGY_RE.search(txt):
                    apology_hits += 1

    max_same_file = read_paths.most_common(1)[0][1] if read_paths else 0

    score = 0
    reasons = []

    if apology_hits >= 2:
        pts = min(45, 20 + (apology_hits - 2) * 12)
        score += pts
        reasons.append(f"Apology/retry loop detected ({apology_hits} occurrences)")

    if max_same_file >= 3:
        score += 35
        top_path = read_paths.most_common(1)[0][0]
        reasons.append(f"Repeated reads of same file ({max_same_file}x: {os.path.basename(top_path)})")
    elif read_calls >= 6 and write_calls == 0:
        score += 25
        reasons.append(f"Read thrashing without edits ({read_calls} reads, 0 writes)")

    if max_error_streak >= 3:
        score += 40
        reasons.append(f"Consecutive tool error streak ({max_error_streak} in a row)")
    elif max_error_streak == 2:
        score += 20
        reasons.append("Repeated tool failure streak (2 consecutive errors)")

    if friction_recent >= 3:
        score += 25
        reasons.append(f"Recent hook friction spike ({friction_recent} denials in window)")

    score = min(100, score)
    if score >= threshold_impasse:
        status_out = "IMPASSE"
        rec_out = "ESCALATE_GRILL_ME"
        penalty = -25
    elif score >= threshold_warn:
        status_out = "WARNING"
        rec_out = "PIVOT_STRATEGY"
        penalty = -10
    else:
        status_out = "CLEAR"
        rec_out = "CONTINUE"
        penalty = 0

    confidence = round(min(0.98, 0.45 + (score / 180.0) + min(0.2, len(records) / 40.0)), 2) if score > 0 else 0.9

    return {
        "status": status_out,
        "score": score,
        "confidence": confidence,
        "reasons": reasons,
        "recommendation": rec_out,
        "scorePenalty": penalty,
        "metrics": {
            "recordsAnalyzed": len(records),
            "toolCallsSeen": tool_calls_seen,
            "apologyHits": apology_hits,
            "readCalls": read_calls,
            "writeCalls": write_calls,
            "maxSameFileReads": max_same_file,
            "maxErrorStreak": max_error_streak,
            "recentFrictionDenials": friction_recent,
        },
    }


def count_recent_friction(friction_path, minutes=10):
    p = Path(friction_path)
    if not p.is_file():
        return 0
    now_ts = datetime.now(timezone.utc).timestamp()
    cutoff = now_ts - minutes * 60
    count = 0
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()[-30:]
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                ts_str = str(obj.get("ts") or "")
                if ts_str:
                    dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                    if dt.timestamp() >= cutoff:
                        count += 1
            except Exception:
                continue
    except Exception:
        return 0
    return count


def main():
    parser = argparse.ArgumentParser(description="Zero-token transcript impasse detector.")
    parser.add_argument("--transcript", default="", help="Path to transcript.jsonl")
    parser.add_argument("--content", default="", help="Direct text/jsonl content to analyze")
    parser.add_argument("--friction-log", default="", help="Optional path to FRICTION_LOG.jsonl")
    parser.add_argument("--lookback", type=int, default=12, help="Number of recent turns to inspect")
    parser.add_argument("--warn", type=int, default=55, help="Warning score threshold")
    parser.add_argument("--impasse", type=int, default=80, help="Impasse score threshold")
    args = parser.parse_args()

    lines = []
    if args.content:
        lines = args.content.splitlines()
    elif args.transcript and Path(args.transcript).is_file():
        try:
            with open(args.transcript, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.readlines()
        except Exception as exc:
            print(json.dumps({"status": "UNKNOWN", "score": 0, "error": str(exc)}))
            return 0

    records = parse_transcript_lines(lines, args.lookback)
    friction_recent = count_recent_friction(args.friction_log) if args.friction_log else 0
    result = analyze_records(records, friction_recent=friction_recent, threshold_warn=args.warn, threshold_impasse=args.impasse)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
