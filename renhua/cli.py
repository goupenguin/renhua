"""renhua 极简命令行：check / diff / ledger（兼容旧版 scan 调用习惯）。"""

import argparse
import json
import re
import sys
from pathlib import Path

from . import REGISTERS, __version__, audit_ledger, build_brief, diff_facts, init_ledger, log_chapter, scan_signals

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _read_utf8(path: Path) -> str:
    return path.read_bytes().decode("utf-8-sig")


def _iter_docs(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv", "local_voices", "arena_runs"}
    return [
        p for p in sorted(target.rglob("*"))
        if p.is_file() and p.suffix.lower() in {".md", ".markdown", ".txt"} and not p.name.endswith(".private.md")
        and not any(part in skip or part.startswith(".") for part in p.relative_to(target).parts)
    ]


def _print_fact_diff(fd: dict, indent: str = "") -> None:
    if fd["clean"]:
        print(f"{indent}✅ 原稿硬事实核对：数字、直接引语、代码链接与限定词组均未丢失")
        return
    print(f"{indent}⚠️ 原稿硬事实变动清单（请逐项确认是否为有意调整）：")
    for label, val in (
        ("消失的数字/比例", ", ".join(fd["dropped_numbers"])),
        ("新增的数字/比例", ", ".join(fd["added_numbers"])),
        ("变动的直接引语", str(fd["dropped_quotes"]) if fd["dropped_quotes"] else ""),
        ("消失的代码/链接", str(fd["dropped_code"] + fd["dropped_links"]) if (fd["dropped_code"] or fd["dropped_links"]) else ""),
        ("消失的限定语气", "; ".join(f"{g['group']}({','.join(g['source_words'])})" for g in fd["dropped_hedge_groups"])),
    ):
        if val:
            print(f"{indent}  · {label}: {val}")


def _run_ledger(args: argparse.Namespace) -> int:
    if args.lcmd == "init":
        init_ledger(args.db, args.title)
        print(f"✅ 已初始化整书账本: {args.db}")
        return 0
    if args.lcmd == "log":
        txt = _read_utf8(args.file) if args.file else ""
        log_chapter(args.db, args.ch, args.title, args.summary, args.mold, txt, args.entity, args.metaphor, args.term)
        print(f"✅ 已记入第 {args.ch} 章《{args.title}》")
        return 0
    if args.lcmd == "brief":
        print(build_brief(args.db, args.next_ch))
        return 0
    ch_texts = {}
    for fp in args.files or []:
        m = re.search(r"(\d+)", fp.stem)
        if m:
            ch_texts[int(m.group(1))] = _read_utf8(fp)
    rep = audit_ledger(args.db, ch_texts)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        for r in rep["chapters"]:
            print(f"  第 {r['num']:02d} 章 [{r['opening_mold']}] 《{r['title']}》 首句: {r['opening_line']}")
        print("✅ 跨章一致性核对通过" if rep["clean"] else "⚠️ 跨章一致性提醒：\n  - " + "\n  - ".join(rep["issues"]))
    return 0 if rep["clean"] else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="renhua", description="人话 — 中文表面套话路标、硬事实核对与十万字整书账本")
    parser.add_argument("--version", action="version", version=f"renhua {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name in ("check", "scan"):
        p = sub.add_parser(name, help="扫描文稿表面套话路标，可选对照原稿事实")
        p.add_argument("path", type=Path)
        p.add_argument("--against", type=Path, default=None)
        p.add_argument("--register", choices=REGISTERS, default="book")
        p.add_argument("--reader-mode", action="store_true")
        p.add_argument("--min-score", type=float, default=None)
        p.add_argument("--json", action="store_true")

    p_diff = sub.add_parser("diff", help="对比原稿与改稿的数字、引语、代码链接和限定词")
    p_diff.add_argument("source", type=Path)
    p_diff.add_argument("revised", type=Path)
    p_diff.add_argument("--json", action="store_true")

    p_led = sub.add_parser("ledger", help="十万字书稿跨章连续性账本（init / log / brief / audit）")
    lsub = p_led.add_subparsers(dest="lcmd", required=True)
    li = lsub.add_parser("init"); li.add_argument("db", type=Path); li.add_argument("--title", default="")
    ll = lsub.add_parser("log"); ll.add_argument("db", type=Path); ll.add_argument("--ch", type=int, required=True)
    ll.add_argument("--title", required=True); ll.add_argument("--summary", required=True); ll.add_argument("--mold", required=True)
    ll.add_argument("--file", type=Path, default=None); ll.add_argument("--entity", action="append", default=[])
    ll.add_argument("--metaphor", action="append", default=[]); ll.add_argument("--term", action="append", default=[])
    lb = lsub.add_parser("brief"); lb.add_argument("db", type=Path); lb.add_argument("--next-ch", type=int, required=True)
    la = lsub.add_parser("audit"); la.add_argument("db", type=Path); la.add_argument("--files", type=Path, nargs="*", default=[])
    la.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "ledger":
        return _run_ledger(args)
    if args.cmd == "diff":
        res = diff_facts(_read_utf8(args.source), _read_utf8(args.revised))
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else "", end="")
        if not args.json:
            _print_fact_diff(res)
        return 1 if res["hard_alerts"] else 0

    docs = _iter_docs(args.path)
    if not docs:
        print("未找到可检查的文稿。", file=sys.stderr)
        return 2
    src_text = _read_utf8(args.against) if args.against else None
    results, exit_code = [], 0
    for doc in docs:
        txt = _read_utf8(doc)
        rep = scan_signals(txt, register=args.register, reader_mode=args.reader_mode)
        fdiff = diff_facts(src_text, txt) if (src_text is not None and len(docs) == 1) else None
        rep["file"] = str(doc)
        if fdiff is not None:
            rep["fact_diff"] = fdiff
        results.append(rep)
        if rep["has_reader_leak"] or (fdiff and fdiff["hard_alerts"]) or (args.min_score is not None and rep["score"] < args.min_score):
            exit_code = 1
        if not args.json:
            head = f"📄 {doc.name} ({rep['zh_chars']} 字 | 语域: {rep['register']})"
            print(f"{head} → 表面未见明显套话路标（仍请通读中段指代与结尾）" if not rep["signal_count"] else f"{head} → 标出 {rep['signal_count']} 处建议重读的位置：")
            for s in rep["signals"][:15]:
                print(f"  - [{'L' + str(s['line']) if s['line'] else '全文'}] {s['token']}：{s['hint']}")
            if fdiff is not None:
                _print_fact_diff(fdiff, "  ")
            for rp in rep["reading_prompts"]:
                print(f"  🔍 {rp['position']}：{rp['question']}\n     「{rp['excerpt']}」")
    if args.json:
        print(json.dumps(results[0] if (args.path.is_file() and len(results) == 1) else {"files": results}, ensure_ascii=False, indent=2))
    return exit_code
