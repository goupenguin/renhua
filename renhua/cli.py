"""renhua 极简命令行：check / diff / learn / vault / ledger（兼容旧版 scan）。"""

import argparse, json, re, sys
from pathlib import Path
from . import DEFAULT_VAULT, REGISTERS, __version__, audit_ledger, build_brief, diff_facts, init_ledger, learn_edits, log_chapter, scan_signals, vault_add, vault_pick, vault_stats

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
_read = lambda p: p.read_bytes().decode("utf-8-sig")


def _iter_docs(target: Path) -> list[Path]:
    if target.is_file(): return [target]
    skip = {".git", "node_modules", "__pycache__", ".venv", "venv", "local_voices", "arena_runs", "upstream_bases"}
    return [p for p in sorted(target.rglob("*")) if p.is_file() and p.suffix.lower() in {".md", ".markdown", ".txt"} and not p.name.endswith(".private.md") and not any(x in skip or x.startswith(".") for x in p.relative_to(target).parts)]


def _print_fact_diff(fd: dict, indent: str = "") -> None:
    if fd["clean"]:
        print(f"{indent}未发现可提取项目的遗漏。请对照原文核实数字归属、条件、否定和判断时间。"); return
    print(f"{indent}⚠️ 原稿硬事实变动清单（请逐项确认是否为有意调整）：")
    for label, val in (
        ("消失的数字/比例", ", ".join(fd["dropped_numbers"])), ("新增的数字/比例", ", ".join(fd["added_numbers"])),
        ("变动的直接引语", str(fd["dropped_quotes"]) if fd["dropped_quotes"] else ""),
        ("消失的代码/链接", str(fd["dropped_code"] + fd["dropped_links"]) if (fd["dropped_code"] or fd["dropped_links"]) else ""),
        ("消失的限定语气", "; ".join(f"{g['group']}({','.join(g['source_words'])})" for g in fd["dropped_hedge_groups"])),
    ):
        if val: print(f"{indent}  · {label}: {val}")


def _run_ledger(args: argparse.Namespace) -> int:
    if args.lcmd == "init": init_ledger(args.db, args.title); print(f"✅ 已初始化整书账本: {args.db}"); return 0
    if args.lcmd == "log":
        log_chapter(args.db, args.ch, args.title, args.summary, args.mold, _read(args.file) if args.file else "", args.entity, args.metaphor, args.term)
        print(f"✅ 已记入第 {args.ch} 章《{args.title}》"); return 0
    if args.lcmd == "brief": print(build_brief(args.db, args.next_ch)); return 0
    rep = audit_ledger(args.db, {int(m.group(1)): _read(fp) for fp in (args.files or []) if (m := re.search(r"(\d+)", fp.stem))})
    if args.json: print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        for r in rep["chapters"]: print(f"  第 {r['num']:02d} 章 [{r['opening_mold']}] 《{r['title']}》 首句: {r['opening_line']}")
        print("✅ 跨章一致性核对通过" if rep["clean"] else "⚠️ 跨章一致性提醒：\n  - " + "\n  - ".join(rep["issues"]))
    return 0 if rep["clean"] else 1


def _run_learn(args: argparse.Namespace) -> int:
    draft_t, edit_t = _read(args.draft), _read(args.edited)
    res = learn_edits(draft_t, edit_t)
    if args.vault_register: res["vault_id"] = vault_add(args.vault_register, edit_t, source=args.edited.name, mold="亲改定稿", db_path=args.vault_db)
    if args.json: print(json.dumps(res, ensure_ascii=False, indent=2)); return 0
    lines = [f"# 真人亲改对比记录（初稿 {res['draft_chars']} 字 → 亲改 {res['edited_chars']} 字，Δ {res['delta_chars']:+d} 字）", f"- 整句删去 {res['deleted_count']} 处｜改写替换 {res['replaced_count']} 处｜新增补充 {res['inserted_count']} 处\n"]
    for idx, e in enumerate(res["edits"][: args.limit], 1):
        lines.append(f"{idx}. [删句] ~~{e['before']}~~" if e["op"] == "delete" else (f"{idx}. [改写]\n   - 原：{e['before']}\n   - 改：{e['after']}" if e["op"] == "replace" else f"{idx}. [新增] {e['after']}"))
    out_txt = "\n".join(lines) + "\n"
    if args.out: args.out.parent.mkdir(parents=True, exist_ok=True); args.out.write_text(out_txt, encoding="utf-8")
    print(out_txt, end=""); return 0


def _run_vault(args: argparse.Namespace) -> int:
    if args.vcmd == "add":
        sid = vault_add(args.register, _read(args.file) if args.file else (args.text or ""), args.source, args.mold, args.db)
        print(f"✅ 已存入本机真迹库 [{args.register}｜{args.mold}] id={sid} ({args.db})"); return 0
    if args.vcmd == "stats":
        st = vault_stats(args.db)
        print(json.dumps(st, ensure_ascii=False, indent=2) if args.json else ("\n".join(f"  · {k}: {v['count']} 段（{v['molds']} 种切口）" + (" ⚠️ 样本偏少，建议 ≥8 段防节奏雷同" if v["count"] < 5 else "") for k, v in sorted(st.items())) or "本机真迹库为空。")); return 0
    items = vault_pick(args.register, args.n, args.seed, args.db)
    if args.json: print(json.dumps(items, ensure_ascii=False, indent=2)); return 0
    if not items: print(f"本机真迹库尚无 [{args.register}] 样本，请回退读取 exemplars/{args.register}.md。"); return 0
    print(f"# 第一棒放开起草参照（体裁: {args.register}｜仅学句子长短搭配与推进呼吸，严禁借用下方专名、数字与题材）\n")
    for i, it in enumerate(items, 1): print(f"### 真迹 {i}（{it['source']}｜切口：{it['mold']}）\n{it['text']}\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="renhua", description="人话 — 表面套话路标、硬事实核对、本机真迹库、亲改学习与整书账本")
    parser.add_argument("--version", action="version", version=f"renhua {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("check", "scan"):
        p = sub.add_parser(name); p.add_argument("path", type=Path); p.add_argument("--against", type=Path, default=None); p.add_argument("--register", choices=REGISTERS, default="book")
        p.add_argument("--reader-mode", action="store_true"); p.add_argument("--min-score", type=float, default=None); p.add_argument("--json", action="store_true")
    p_diff = sub.add_parser("diff"); p_diff.add_argument("source", type=Path); p_diff.add_argument("revised", type=Path); p_diff.add_argument("--json", action="store_true")
    p_lrn = sub.add_parser("learn"); p_lrn.add_argument("draft", type=Path); p_lrn.add_argument("edited", type=Path); p_lrn.add_argument("--out", type=Path, default=None)
    p_lrn.add_argument("--limit", type=int, default=20); p_lrn.add_argument("--vault-register", choices=REGISTERS, default=None); p_lrn.add_argument("--vault-db", type=Path, default=DEFAULT_VAULT); p_lrn.add_argument("--json", action="store_true")
    vsub = sub.add_parser("vault").add_subparsers(dest="vcmd", required=True)
    va = vsub.add_parser("add"); va.add_argument("--register", choices=REGISTERS, required=True); va.add_argument("--source", default="manual"); va.add_argument("--mold", default="自然推进"); va.add_argument("--file", type=Path, default=None); va.add_argument("--text", default=""); va.add_argument("--db", type=Path, default=DEFAULT_VAULT)
    vp = vsub.add_parser("pick"); vp.add_argument("--register", choices=REGISTERS, required=True); vp.add_argument("-n", type=int, default=2); vp.add_argument("--seed", type=int, default=None); vp.add_argument("--db", type=Path, default=DEFAULT_VAULT); vp.add_argument("--json", action="store_true")
    vs = vsub.add_parser("stats"); vs.add_argument("--db", type=Path, default=DEFAULT_VAULT); vs.add_argument("--json", action="store_true")
    lsub = sub.add_parser("ledger").add_subparsers(dest="lcmd", required=True)
    li = lsub.add_parser("init"); li.add_argument("db", type=Path); li.add_argument("--title", default="")
    ll = lsub.add_parser("log"); ll.add_argument("db", type=Path); ll.add_argument("--ch", type=int, required=True); ll.add_argument("--title", required=True); ll.add_argument("--summary", required=True); ll.add_argument("--mold", required=True)
    ll.add_argument("--file", type=Path, default=None); ll.add_argument("--entity", action="append", default=[]); ll.add_argument("--metaphor", action="append", default=[]); ll.add_argument("--term", action="append", default=[])
    lb = lsub.add_parser("brief"); lb.add_argument("db", type=Path); lb.add_argument("--next-ch", type=int, required=True)
    la = lsub.add_parser("audit"); la.add_argument("db", type=Path); la.add_argument("--files", type=Path, nargs="*", default=[]); la.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "ledger": return _run_ledger(args)
    if args.cmd == "learn": return _run_learn(args)
    if args.cmd == "vault": return _run_vault(args)
    if args.cmd == "diff":
        res = diff_facts(_read(args.source), _read(args.revised))
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else "", end="")
        if not args.json: _print_fact_diff(res)
        return 1 if res["hard_alerts"] else 0

    if not (docs := _iter_docs(args.path)): print("未找到可检查的文稿。", file=sys.stderr); return 2
    src_text, results, exit_code = (_read(args.against) if args.against else None), [], 0
    for doc in docs:
        txt = _read(doc); rep = scan_signals(txt, register=args.register, reader_mode=args.reader_mode)
        fdiff = diff_facts(src_text, txt) if (src_text is not None and len(docs) == 1) else None
        rep["file"] = str(doc)
        if fdiff is not None: rep["fact_diff"] = fdiff
        results.append(rep)
        if rep["has_reader_leak"] or (fdiff and fdiff["hard_alerts"]) or (args.min_score is not None and rep["score"] < args.min_score): exit_code = 1
        if not args.json:
            head = f"📄 {doc.name} ({rep['zh_chars']} 字 | 语域: {rep['register']})"
            print(f"{head} → 表面未见明显套话路标（仍请通读中段指代与结尾）" if not rep["signal_count"] else f"{head} → 标出 {rep['signal_count']} 处建议重读的位置：")
            for s in rep["signals"][:15]:
                print(f"  - [{'L' + str(s['line']) if s['line'] else '跨段'}] {s['token']}：{s['hint']}" + (f"\n      ↳ 上下文窗：{s['window']}" if s.get("window") else ""))
            if fdiff is not None: _print_fact_diff(fdiff, "  ")
            for rp in rep["reading_prompts"]: print(f"  🔍 {rp['position']}：{rp['question']}\n     「{rp['excerpt']}」")
    if args.json: print(json.dumps(results[0] if (args.path.is_file() and len(results) == 1) else {"files": results}, ensure_ascii=False, indent=2))
    return exit_code
