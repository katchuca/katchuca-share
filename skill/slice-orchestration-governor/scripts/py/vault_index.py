#!/usr/bin/env python3
"""
Local SQLite + FTS5 Project Brain Indexer & Recall (Python stdlib only)
Incrementally indexes AGENTS.md, DESIGN.md, .slices/, docs/, and Vault markdown
into .slices/brain.db so agents retrieve exact snippets (file:line) in milliseconds
instead of reading dozens of full files.
"""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "build", "coverage", "__pycache__", ".venv", "venv", ".agy-backups", ".scratch"}
ALLOWED_EXT = {".md", ".txt", ".json"}
ROOT_DOCS = ("AGENTS.md", "DESIGN.md", "README.md", "ROADMAP.md", "TODO.md", "CHANGELOG.md", "SPEC.md", "PRD.md")
SLICES_DOCS = ("DESIGN_TASTE.md", "TODO.md", "CHANGELOG.md", "MASTER_SLICE_CHECKLIST.md", "REQUIREMENTS.json", "AUTO_LEARNINGS.json")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def discover_files(root, vault_rel=".agy-vault"):
    root_p = Path(root).resolve()
    found = []

    for name in ROOT_DOCS:
        p = root_p / name
        if p.is_file():
            found.append(p)

    slices_p = root_p / ".slices"
    for name in SLICES_DOCS:
        p = slices_p / name
        if p.is_file():
            found.append(p)

    for sub in ("docs", "specs", vault_rel):
        sub_p = (root_p / sub) if not os.path.isabs(sub) else Path(sub)
        if not sub_p.is_dir():
            continue
        for cur, dirs, files in os.walk(sub_p):
            dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS]
            for fn in sorted(files):
                fp = Path(cur) / fn
                if fp.suffix.lower() in ALLOWED_EXT and fp.stat().st_size <= 512_000:
                    found.append(fp)

    # Also nested monorepo AGENTS.md / DESIGN.md up to depth 3
    for cur, dirs, files in os.walk(root_p):
        rel = Path(cur).relative_to(root_p)
        depth = len(rel.parts)
        dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS and not d.startswith(".")]
        if depth > 3:
            dirs[:] = []
            continue
        for special in ("AGENTS.md", "DESIGN.md"):
            if special in files:
                found.append(Path(cur) / special)

    dedup = []
    seen = set()
    for p in found:
        rp = str(p.resolve())
        if rp not in seen:
            seen.add(rp)
            dedup.append(p)
    return dedup


def chunk_document(text, rel_path):
    lines = text.splitlines()
    chunks = []
    cur_heading = os.path.basename(rel_path)
    cur_start = 1
    buf = []

    def flush():
        nonlocal buf
        body = "\n".join(buf).strip()
        if body:
            chunks.append((cur_heading, cur_start, body[:2000]))
        buf = []

    for idx, line in enumerate(lines, start=1):
        if re.match(r"^#{1,4}\s+\S", line):
            flush()
            cur_heading = line.lstrip("#").strip()[:120]
            cur_start = idx
        buf.append(line)
        if len(buf) >= 35:
            flush()
            cur_start = idx + 1
    flush()
    return chunks


def init_db(conn):
    conn.execute("CREATE TABLE IF NOT EXISTS files (rel_path TEXT PRIMARY KEY, sha256 TEXT, mtime REAL)")
    conn.execute("CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY AUTOINCREMENT, rel_path TEXT, heading TEXT, line_no INTEGER, body TEXT)")
    has_fts = True
    try:
        conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(rel_path, heading, body, content='chunks', content_rowid='id')")
    except sqlite3.OperationalError:
        has_fts = False
    return has_fts


def rebuild_index(root, db_path, vault_rel=".agy-vault"):
    root_p = Path(root).resolve()
    db_p = Path(db_path)
    db_p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_p))
    try:
        has_fts = init_db(conn)
        existing = {row[0]: (row[1], row[2]) for row in conn.execute("SELECT rel_path, sha256, mtime FROM files")}
        files = discover_files(root_p, vault_rel=vault_rel)
        active_rels = set()
        indexed = 0
        skipped = 0

        for fp in files:
            try:
                rel = str(fp.resolve().relative_to(root_p)).replace("\\", "/")
            except ValueError:
                rel = str(fp.resolve()).replace("\\", "/")
            active_rels.add(rel)
            st = fp.stat()
            prev = existing.get(rel)
            if prev and abs(prev[1] - st.st_mtime) < 0.01:
                skipped += 1
                continue
            raw = fp.read_bytes()
            digest = sha256_bytes(raw)
            if prev and prev[0] == digest:
                conn.execute("UPDATE files SET mtime=? WHERE rel_path=?", (st.st_mtime, rel))
                skipped += 1
                continue

            text = raw.decode("utf-8", errors="replace")
            conn.execute("DELETE FROM chunks WHERE rel_path=?", (rel,))
            for heading, line_no, body in chunk_document(text, rel):
                conn.execute("INSERT INTO chunks(rel_path, heading, line_no, body) VALUES (?, ?, ?, ?)", (rel, heading, line_no, body))
            conn.execute("INSERT OR REPLACE INTO files(rel_path, sha256, mtime) VALUES (?, ?, ?)", (rel, digest, st.st_mtime))
            indexed += 1

        removed = 0
        for stale_rel in set(existing.keys()) - active_rels:
            conn.execute("DELETE FROM chunks WHERE rel_path=?", (stale_rel,))
            conn.execute("DELETE FROM files WHERE rel_path=?", (stale_rel,))
            removed += 1

        if has_fts and (indexed > 0 or removed > 0):
            conn.execute("INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')")
        conn.commit()
        total_files = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
        total_chunks = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        return {
            "ok": True,
            "engine": "sqlite-fts5" if has_fts else "sqlite-like",
            "dbPath": str(db_p),
            "indexed": indexed,
            "skippedUnchanged": skipped,
            "removed": removed,
            "totalFiles": total_files,
            "totalChunks": total_chunks,
        }
    finally:
        conn.close()


def recall_query(root, db_path, query, limit=5, vault_rel=".agy-vault"):
    index_meta = rebuild_index(root, db_path, vault_rel=vault_rel)
    tokens = [t for t in re.findall(r"[A-Za-z0-9_\-]{2,}", query) if len(t) >= 2]
    if not tokens:
        return {"ok": True, "query": query, "hits": [], "index": index_meta}

    conn = sqlite3.connect(str(db_path))
    hits = []
    try:
        if index_meta["engine"] == "sqlite-fts5":
            fts_q = " OR ".join(f'"{t}"*' for t in tokens[:8])
            rows = conn.execute(
                """
                SELECT c.rel_path, c.heading, c.line_no, c.body, bm25(chunks_fts) AS rank
                FROM chunks_fts
                JOIN chunks c ON c.id = chunks_fts.rowid
                WHERE chunks_fts MATCH ?
                ORDER BY rank
                LIMIT ?
                """,
                (fts_q, limit),
            ).fetchall()
            for rel, heading, line_no, body, rank in rows:
                excerpt = re.sub(r"\s+", " ", body).strip()[:280]
                hits.append({"file": rel, "line": line_no, "heading": heading, "score": round(-float(rank), 3), "excerpt": excerpt})
        else:
            rows = conn.execute("SELECT rel_path, heading, line_no, body FROM chunks").fetchall()
            scored = []
            low_tokens = [t.lower() for t in tokens[:8]]
            for rel, heading, line_no, body in rows:
                hay = f"{rel} {heading} {body}".lower()
                sc = sum(hay.count(t) for t in low_tokens)
                if sc > 0:
                    scored.append((sc, rel, heading, line_no, body))
            scored.sort(key=lambda x: x[0], reverse=True)
            for sc, rel, heading, line_no, body in scored[:limit]:
                excerpt = re.sub(r"\s+", " ", body).strip()[:280]
                hits.append({"file": rel, "line": line_no, "heading": heading, "score": sc, "excerpt": excerpt})
    finally:
        conn.close()

    return {"ok": True, "query": query, "hitCount": len(hits), "hits": hits, "index": index_meta}


def main():
    parser = argparse.ArgumentParser(description="SQLite + FTS5 local project brain indexer & recall.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_idx = sub.add_parser("index")
    p_idx.add_argument("--root", default=".")
    p_idx.add_argument("--db", default=".slices/brain.db")
    p_idx.add_argument("--vault", default=".agy-vault")

    p_rec = sub.add_parser("recall")
    p_rec.add_argument("--root", default=".")
    p_rec.add_argument("--db", default=".slices/brain.db")
    p_rec.add_argument("--vault", default=".agy-vault")
    p_rec.add_argument("--query", required=True)
    p_rec.add_argument("--limit", type=int, default=5)

    args = parser.parse_args()
    db_abs = args.db if os.path.isabs(args.db) else str(Path(args.root).resolve() / args.db)

    if args.cmd == "index":
        print(json.dumps(rebuild_index(args.root, db_abs, vault_rel=args.vault), indent=2, ensure_ascii=False))
    else:
        print(json.dumps(recall_query(args.root, db_abs, args.query, limit=args.limit, vault_rel=args.vault), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
