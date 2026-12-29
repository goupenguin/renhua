#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local SQLite + FTS5 ledger for renhua v0.1 negative specimens, hard tasks, and cross-model blind arena."""

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "renhua_arena.db"

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS negative_specimens (
    id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    register TEXT NOT NULL,
    source_note TEXT NOT NULL,
    bad_excerpt TEXT NOT NULL,
    pathology_diagnosis TEXT NOT NULL,
    clean_rewrite TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS negative_specimens_fts USING fts5(
    id UNINDEXED,
    category,
    bad_excerpt,
    pathology_diagnosis,
    clean_rewrite
);

CREATE TABLE IF NOT EXISTS arena_tasks (
    id TEXT PRIMARY KEY,
    split TEXT NOT NULL CHECK (split IN ('dev', 'holdout')),
    register TEXT NOT NULL,
    task_type TEXT NOT NULL CHECK (task_type IN ('write_from_facts', 'rewrite_bad_draft')),
    title TEXT NOT NULL,
    prompt_input TEXT NOT NULL,
    fact_anchors_json TEXT NOT NULL,
    trap_notes TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS arena_generations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    round_tag TEXT NOT NULL,
    task_id TEXT NOT NULL REFERENCES arena_tasks(id),
    variant TEXT NOT NULL,
    writer_model TEXT NOT NULL,
    output_text TEXT NOT NULL,
    fact_check_json TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS blind_verdicts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    round_tag TEXT NOT NULL,
    task_id TEXT NOT NULL REFERENCES arena_tasks(id),
    judge_model TEXT NOT NULL,
    label_map_json TEXT NOT NULL,
    winner_variant TEXT NOT NULL,
    recall_accuracy_json TEXT NOT NULL,
    stumble_quotes_json TEXT NOT NULL,
    removable_tails_json TEXT NOT NULL,
    rationale TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phase TEXT NOT NULL,
    summary TEXT NOT NULL,
    evidence TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS literature_vault (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL CHECK (kind IN ('paper', 'github_repo', 'linguistics', 'postmortem_trap')),
    title TEXT NOT NULL,
    authors_or_org TEXT NOT NULL,
    year_or_venue TEXT NOT NULL,
    url_or_ref TEXT NOT NULL,
    core_finding TEXT NOT NULL,
    anti_overfit_rule TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS literature_vault_fts USING fts5(
    id UNINDEXED,
    title,
    authors_or_org,
    core_finding,
    anti_overfit_rule
);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def connect(db_path: Path = DEFAULT_DB) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def upsert_specimen(conn: sqlite3.Connection, item: dict) -> None:
    ts = now_iso()
    conn.execute(
        """
        INSERT INTO negative_specimens
        (id, category, register, source_note, bad_excerpt, pathology_diagnosis, clean_rewrite, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            category=excluded.category,
            register=excluded.register,
            source_note=excluded.source_note,
            bad_excerpt=excluded.bad_excerpt,
            pathology_diagnosis=excluded.pathology_diagnosis,
            clean_rewrite=excluded.clean_rewrite
        """,
        (
            item["id"],
            item["category"],
            item["register"],
            item["source_note"],
            item["bad_excerpt"],
            item["pathology_diagnosis"],
            item["clean_rewrite"],
            ts,
        ),
    )
    conn.execute("DELETE FROM negative_specimens_fts WHERE id = ?", (item["id"],))
    conn.execute(
        "INSERT INTO negative_specimens_fts (id, category, bad_excerpt, pathology_diagnosis, clean_rewrite) VALUES (?, ?, ?, ?, ?)",
        (item["id"], item["category"], item["bad_excerpt"], item["pathology_diagnosis"], item["clean_rewrite"]),
    )


def upsert_task(conn: sqlite3.Connection, item: dict) -> None:
    ts = now_iso()
    conn.execute(
        """
        INSERT INTO arena_tasks
        (id, split, register, task_type, title, prompt_input, fact_anchors_json, trap_notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            split=excluded.split,
            register=excluded.register,
            task_type=excluded.task_type,
            title=excluded.title,
            prompt_input=excluded.prompt_input,
            fact_anchors_json=excluded.fact_anchors_json,
            trap_notes=excluded.trap_notes
        """,
        (
            item["id"],
            item["split"],
            item["register"],
            item["task_type"],
            item["title"],
            item["prompt_input"],
            json.dumps(item["fact_anchors"], ensure_ascii=False),
            item["trap_notes"],
            ts,
        ),
    )


def log_decision(conn: sqlite3.Connection, phase: str, summary: str, evidence: str) -> None:
    conn.execute(
        "INSERT INTO decisions (phase, summary, evidence, created_at) VALUES (?, ?, ?, ?)",
        (phase, summary, evidence, now_iso()),
    )


def upsert_literature(conn: sqlite3.Connection, item: dict) -> None:
    ts = now_iso()
    conn.execute(
        """
        INSERT INTO literature_vault
        (id, kind, title, authors_or_org, year_or_venue, url_or_ref, core_finding, anti_overfit_rule, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            kind=excluded.kind,
            title=excluded.title,
            authors_or_org=excluded.authors_or_org,
            year_or_venue=excluded.year_or_venue,
            url_or_ref=excluded.url_or_ref,
            core_finding=excluded.core_finding,
            anti_overfit_rule=excluded.anti_overfit_rule
        """,
        (
            item["id"], item["kind"], item["title"], item["authors_or_org"],
            item["year_or_venue"], item["url_or_ref"], item["core_finding"], item["anti_overfit_rule"], ts,
        ),
    )
    conn.execute("DELETE FROM literature_vault_fts WHERE id = ?", (item["id"],))
    conn.execute(
        "INSERT INTO literature_vault_fts (id, title, authors_or_org, core_finding, anti_overfit_rule) VALUES (?, ?, ?, ?, ?)",
        (item["id"], item["title"], item["authors_or_org"], item["core_finding"], item["anti_overfit_rule"]),
    )


def cmd_status(args: argparse.Namespace) -> None:
    conn = connect(args.db)
    spec_n = conn.execute("SELECT COUNT(*) FROM negative_specimens").fetchone()[0]
    lit_n = conn.execute("SELECT COUNT(*) FROM literature_vault").fetchone()[0]
    task_rows = conn.execute("SELECT split, register, COUNT(*) AS c FROM arena_tasks GROUP BY split, register ORDER BY split, register").fetchall()
    gen_n = conn.execute("SELECT COUNT(*) FROM arena_generations").fetchone()[0]
    verdict_rows = conn.execute(
        "SELECT round_tag, winner_variant, COUNT(*) AS c FROM blind_verdicts GROUP BY round_tag, winner_variant ORDER BY round_tag, c DESC"
    ).fetchall()
    decisions = conn.execute("SELECT id, phase, summary, created_at FROM decisions ORDER BY id DESC LIMIT 8").fetchall()

    print(f"Renhua Arena DB: {args.db}")
    print(f"  Literature & repos : {lit_n}")
    print(f"  Negative specimens : {spec_n}")
    print("  Arena tasks        :")
    for r in task_rows:
        print(f"    - {r['split']:7s} | {r['register']:9s} : {r['c']}")
    print(f"  Generations stored : {gen_n}")
    if verdict_rows:
        print("  Blind verdicts     :")
        for r in verdict_rows:
            print(f"    - {r['round_tag']} -> {r['winner_variant']}: {r['c']}")
    if decisions:
        print("  Recent decisions   :")
        for d in decisions:
            print(f"    [{d['id']}] ({d['phase']}) {d['summary']}")


def cmd_search(args: argparse.Namespace) -> None:
    conn = connect(args.db)
    rows = conn.execute(
        """
        SELECT s.id, s.category, s.register, s.bad_excerpt, s.pathology_diagnosis
        FROM negative_specimens_fts f
        JOIN negative_specimens s ON s.id = f.id
        WHERE negative_specimens_fts MATCH ?
        LIMIT 10
        """,
        (args.query,),
    ).fetchall()
    for r in rows:
        print(f"[{r['id']}] ({r['category']} / {r['register']})")
        print(f"  坏句: {r['bad_excerpt']}")
        print(f"  病根: {r['pathology_diagnosis']}\n")


def cmd_import(args: argparse.Namespace) -> None:
    payload = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
    conn = connect(args.db)
    with conn:
        for sp in payload.get("specimens", []):
            upsert_specimen(conn, sp)
        for tk in payload.get("tasks", []):
            upsert_task(conn, tk)
        for lit in payload.get("literature", []):
            upsert_literature(conn, lit)
        if payload.get("decision"):
            d = payload["decision"]
            log_decision(conn, d["phase"], d["summary"], d["evidence"])
    print(
        f"Imported {len(payload.get('specimens', []))} specimens, "
        f"{len(payload.get('tasks', []))} tasks, {len(payload.get('literature', []))} literature entries."
    )


def cmd_lit_search(args: argparse.Namespace) -> None:
    conn = connect(args.db)
    if args.query:
        rows = conn.execute(
            """
            SELECT l.id, l.kind, l.title, l.year_or_venue, l.core_finding, l.anti_overfit_rule
            FROM literature_vault_fts f
            JOIN literature_vault l ON l.id = f.id
            WHERE literature_vault_fts MATCH ?
            ORDER BY l.id
            """,
            (args.query,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT id, kind, title, year_or_venue, core_finding, anti_overfit_rule FROM literature_vault ORDER BY id").fetchall()
    for r in rows:
        print(f"[{r['id']}] ({r['kind']} | {r['year_or_venue']}) {r['title']}")
        print(f"  发现: {r['core_finding']}")
        print(f"  防过拟合工程约束: {r['anti_overfit_rule']}\n")


def cmd_record_decision(args: argparse.Namespace) -> None:
    conn = connect(args.db)
    with conn:
        log_decision(conn, args.phase, args.summary, args.evidence)
    print("Recorded decision.")


def main() -> None:
    p = argparse.ArgumentParser(description="Renhua v0.1 SQLite Arena Ledger CLI")
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status").set_defaults(func=cmd_status)

    sp_s = sub.add_parser("search")
    sp_s.add_argument("query")
    sp_s.set_defaults(func=cmd_search)

    sp_i = sub.add_parser("import")
    sp_i.add_argument("json_file")
    sp_i.set_defaults(func=cmd_import)

    sp_d = sub.add_parser("decide")
    sp_d.add_argument("--phase", required=True)
    sp_d.add_argument("--summary", required=True)
    sp_d.add_argument("--evidence", required=True)
    sp_d.set_defaults(func=cmd_record_decision)

    sp_l = sub.add_parser("lit")
    sp_l.add_argument("query", nargs="?", default="")
    sp_l.set_defaults(func=cmd_lit_search)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
