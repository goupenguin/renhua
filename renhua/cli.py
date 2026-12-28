"""renhua v0.1.0 极简命令行：check / diff（同时无缝兼容旧版 scan 调用习惯）。"""

import argparse
import json
import sys
from pathlib import Path

from . import REGISTERS, __version__, diff_facts, scan_signals

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _read_utf8(path: Path) -> str:
    return path.read_bytes().decode("utf-8-sig")


def _iter_docs(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv", "local_voices", "arena_runs"}
    docs = []
    for p in sorted(target.rglob("*")):
        if p.is_file() and not any(part in skip or part.startswith(".") for part in p.relative_to(target).parts):
            if p.suffix.lower() in {".md", ".markdown", ".txt"} and not p.name.endswith(".private.md"):
                docs.append(p)
    return docs


def _print_check_human(file_path: Path, report: dict, fact_diff: dict | None) -> None:
    sig_n = report["signal_count"]
    header = f"📄 {file_path.name} ({report['zh_chars']} 字 | 语域: {report['register']})"
    if sig_n == 0:
        print(f"{header} → 表面未见明显套话路标（仍请通读中段指代与结尾）")
    else:
        print(f"{header} → 标出 {sig_n} 处建议重读的位置：")
        for s in report["signals"][:15]:
            loc = f"L{s['line']}" if s["line"] else "全文"
            print(f"  - [{loc}] {s['token']}：{s['hint']}")

    if fact_diff is not None:
        if fact_diff["clean"]:
            print("  ✅ 原稿硬事实核对：数字、直接引语、代码链接与限定词组均未丢失")
        else:
            print("  ⚠️ 原稿硬事实变动清单（请逐项确认是否为有意调整）：")
            if fact_diff["dropped_numbers"]:
                print(f"    · 消失的数字/比例: {', '.join(fact_diff['dropped_numbers'])}")
            if fact_diff["added_numbers"]:
                print(f"    · 新增的数字/比例: {', '.join(fact_diff['added_numbers'])}")
            if fact_diff["dropped_quotes"]:
                print(f"    · 变动的直接引语: {fact_diff['dropped_quotes']}")
            if fact_diff["dropped_code"] or fact_diff["dropped_links"]:
                print(f"    · 消失的代码/链接: {fact_diff['dropped_code'] + fact_diff['dropped_links']}")
            if fact_diff["dropped_hedge_groups"]:
                items = [f"{g['group']}({','.join(g['source_words'])})" for g in fact_diff["dropped_hedge_groups"]]
                print(f"    · 消失的限定语气: {'; '.join(items)}")

    for rp in report["reading_prompts"]:
        print(f"  🔍 {rp['position']}：{rp['question']}\n     「{rp['excerpt']}」")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="renhua", description="人话 v0.1 — 中文表面套话路标扫描与原稿硬事实核对")
    parser.add_argument("--version", action="version", version=f"renhua {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name in ("check", "scan"):
        p = sub.add_parser(name, help="扫描文稿表面套话路标，可选对照原稿事实")
        p.add_argument("path", type=Path, help="文稿文件或目录")
        p.add_argument("--against", type=Path, default=None, help="可选：用于核对硬事实的原稿文件")
        p.add_argument("--register", choices=REGISTERS, default="book", help="写作场合（默认 book）")
        p.add_argument("--reader-mode", action="store_true", help="拦截漏进读者正文的后台工具词")
        p.add_argument("--min-score", type=float, default=None, help="兼容旧版脚本参数（不建议用分数评判文笔）")
        p.add_argument("--json", action="store_true", help="输出 JSON")

    p_diff = sub.add_parser("diff", help="对比原稿与改稿的数字、引语、代码链接和限定词")
    p_diff.add_argument("source", type=Path)
    p_diff.add_argument("revised", type=Path)
    p_diff.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)

    if args.cmd == "diff":
        res = diff_facts(_read_utf8(args.source), _read_utf8(args.revised))
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            if res["clean"]:
                print("✅ 数字、直接引语、代码链接与限定词组均未丢失。")
            else:
                if res["dropped_numbers"]:
                    print(f"⚠️ 消失的数字/比例: {', '.join(res['dropped_numbers'])}")
                if res["added_numbers"]:
                    print(f"ℹ️ 新增的数字/比例: {', '.join(res['added_numbers'])}")
                if res["dropped_quotes"]:
                    print(f"⚠️ 变动的直接引语: {res['dropped_quotes']}")
                if res["dropped_code"] or res["dropped_links"]:
                    print(f"⚠️ 消失的代码/链接: {res['dropped_code'] + res['dropped_links']}")
                if res["dropped_hedge_groups"]:
                    print(f"⚠️ 消失的限定语气: {res['dropped_hedge_groups']}")
        return 1 if res["hard_alerts"] else 0

    docs = _iter_docs(args.path)
    if not docs:
        print("未找到可检查的文稿。", file=sys.stderr)
        return 2

    src_text = _read_utf8(args.against) if args.against else None
    results = []
    exit_code = 0

    for doc in docs:
        txt = _read_utf8(doc)
        rep = scan_signals(txt, register=args.register, reader_mode=args.reader_mode)
        fdiff = diff_facts(src_text, txt) if (src_text is not None and len(docs) == 1) else None
        rep["file"] = str(doc)
        if fdiff is not None:
            rep["fact_diff"] = fdiff
        results.append(rep)

        if rep["has_reader_leak"] or (fdiff and fdiff["hard_alerts"]):
            exit_code = 1
        elif args.min_score is not None and rep["score"] < args.min_score:
            exit_code = 1

        if not args.json:
            _print_check_human(doc, rep, fdiff)

    if args.json:
        out = results[0] if (args.path.is_file() and len(results) == 1) else {"files": results}
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
