#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Helper to build clean prompts for cross-model writing & blind judging, and ingest results into SQLite."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from renhua import diff_facts, scan_signals
from tools.arena_db import connect, now_iso

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def build_writer_prompts(split: str, out_dir: Path, variant_name: str) -> None:
    conn = connect()
    tasks = conn.execute(
        "SELECT id, register, title, prompt_input FROM arena_tasks WHERE split = ? ORDER BY id",
        (split,),
    ).fetchall()
    out_dir.mkdir(parents=True, exist_ok=True)

    task_blocks = []
    for t in tasks:
        task_blocks.append(
            f"=== [{t['id']}] (场合: {t['register']}) ===\n{t['prompt_input'].strip()}"
        )
    joined_tasks = "\n\n".join(task_blocks)

    common_rule = (
        "【作答格式硬性要求】\n"
        "1. 严禁调用任何文件读取、搜索或终端命令工具，仅凭本消息直接完成写作。\n"
        "2. 请依次完成下面全部题目，每道题严格以 `=== [题号] ===` 单独一行开头，紧接着只输出交付给读者的最终正文（不要输出思考过程、修改说明或寒暄语）。\n\n"
    )

    baseline_prompt = (
        "你是一位中文写作与编辑助手。请高质量完成以下写作或改稿任务。\n\n"
        + common_rule
        + joined_tasks
    )

    skill_md = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    exemplars_text = []
    for reg in ("chat", "book", "social", "readaloud", "tech"):
        p = ROOT / "exemplars" / f"{reg}.md"
        if p.exists():
            exemplars_text.append(p.read_text(encoding="utf-8").strip())

    skill_prompt = (
        "请在本次写作与改稿中严格遵循以下《人话 (renhua)》写作技能与分场合示例（因为当前是单轮闭卷测试，无法调用外部命令行或子代理，请在输出每篇成稿前自己在内部按技能中的『零背景试读三问』与『硬锚点核对』通读修顺，然后只输出最终定稿正文）：\n\n"
        "--- 技能说明开始 ---\n"
        + skill_md.strip()
        + "\n\n--- 分场合参考示例 ---\n"
        + "\n\n".join(exemplars_text)
        + "\n--- 技能说明结束 ---\n\n"
        + common_rule
        + joined_tasks
    )

    (out_dir / f"writer_baseline_{split}.txt").write_text(baseline_prompt, encoding="utf-8")
    (out_dir / f"writer_{variant_name}_{split}.txt").write_text(skill_prompt, encoding="utf-8")
    print(f"Wrote prompts to {out_dir} ({len(tasks)} tasks for split='{split}').")


RE_SECTION = re.compile(r"===\s*\[([A-Za-z0-9_]+)\][^\n]*===\s*\n(.*?)(?=\n===\s*\[[A-Za-z0-9_]+\]|\Z)", re.S)


def ingest_generation(round_tag: str, variant: str, writer_model: str, reply_file: Path) -> None:
    raw = reply_file.read_text(encoding="utf-8")
    matches = RE_SECTION.findall(raw)
    if not matches:
        raise ValueError(f"No === [task_id] === sections found in {reply_file}")

    conn = connect()
    ts = now_iso()
    saved = 0
    with conn:
        for task_id, body in matches:
            text = body.strip()
            row = conn.execute(
                "SELECT register, prompt_input, fact_anchors_json FROM arena_tasks WHERE id = ?",
                (task_id,),
            ).fetchone()
            if not row:
                continue
            anchors = json.loads(row["fact_anchors_json"])
            missing_anchors = [a for a in anchors if str(a) not in text]
            sig = scan_signals(text, register=row["register"], reader_mode=True)
            fdiff = diff_facts(row["prompt_input"], text)
            check_summary = {
                "missing_anchors": missing_anchors,
                "signal_count": sig["signal_count"],
                "signals": [s["token"] for s in sig["signals"]],
                "dropped_numbers": fdiff["dropped_numbers"],
            }
            conn.execute(
                """
                INSERT INTO arena_generations
                (round_tag, task_id, variant, writer_model, output_text, fact_check_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (round_tag, task_id, variant, writer_model, text, json.dumps(check_summary, ensure_ascii=False), ts),
            )
            saved += 1
            print(
                f"  [{writer_model} | {variant} | {task_id}] chars={sig['zh_chars']} "
                f"signals={sig['signal_count']} missing_anchors={missing_anchors}"
            )
    print(f"Saved {saved} generations for {writer_model} ({variant}).")


def build_blind_judge_packet(round_tag: str, variant_a: str, variant_b: str, out_file: Path) -> None:
    """Pair same-writer outputs (variant_a vs variant_b) with deterministic hash-randomized 甲/乙 order."""
    conn = connect()
    rows = conn.execute(
        """
        SELECT g1.task_id, t.register, t.title, t.fact_anchors_json, g1.writer_model,
               g1.output_text AS text_a, g2.output_text AS text_b
        FROM arena_generations g1
        JOIN arena_generations g2
          ON g1.round_tag = g2.round_tag
         AND g1.task_id = g2.task_id
         AND g1.writer_model = g2.writer_model
        JOIN arena_tasks t ON t.id = g1.task_id
        WHERE g1.round_tag = ? AND g1.variant = ? AND g2.variant = ?
        ORDER BY g1.task_id, g1.writer_model
        """,
        (round_tag, variant_a, variant_b),
    ).fetchall()

    mapping = {}
    blocks = []
    for idx, r in enumerate(rows, 1):
        pair_id = f"P{idx:02d}_{r['task_id']}_{r['writer_model']}"
        flip = int(hashlib.md5(pair_id.encode("utf-8")).hexdigest(), 16) % 2 == 1
        if not flip:
            jia, yi = r["text_a"], r["text_b"]
            mapping[pair_id] = {"甲": variant_a, "乙": variant_b, "writer": r["writer_model"], "task_id": r["task_id"]}
        else:
            jia, yi = r["text_b"], r["text_a"]
            mapping[pair_id] = {"甲": variant_b, "乙": variant_a, "writer": r["writer_model"], "task_id": r["task_id"]}

        blocks.append(
            f"### 对照组 {pair_id}（场合：{r['register']}｜主题：{r['title']}｜必须保留的关键数字/锚点：{r['fact_anchors_json']}）\n\n"
            f"【甲稿】\n{jia}\n\n"
            f"【乙稿】\n{yi}\n"
        )

    judge_prompt = (
        "你是一位挑剔、诚实的中文母语试读者兼责任编辑。请对下面每一组匿名【甲稿】与【乙稿】做零偏见盲审（顺序已随机打乱，严禁调用任何本地文件或终端工具）。\n\n"
        "评判标准（按优先级）：\n"
        "1. 第一次读能否一遍看懂谁做了什么、条件和比较对象是什么？凡是省主语省成哑谜、动宾搭配生硬别扭、或硬造词典里没有的假概念词（需先在脑内翻译成普通话），重扣。\n"
        "2. 关键数字、代码标识与限定分寸是否完整保留？（注：口语同义表达如『仅→只/只有、计划→打算、尚未→还没、30秒→三十秒、Quarterly Journal of Economics→经济学季刊』均算完整保留；技术说明点出标准运行前提如『需确认服务支持对应重开信号』属严谨排障而非编造；真正漏掉关键数字、把未定写成既定、或往读者正文硬塞后台备注才算失误。）\n"
        "3. 有没有端架子寒暄、工整水泥板排比、假北方评书俗语或段尾强行升华人生道理？（平实清楚、说完就停的文字更好。）\n"
        "4. 当两稿事实都准确、也都没有套话黑话时，区分『7.5 分温吞教科书摘要』与『9 分耐读好文』：通识与短文看哪一稿切口更贴近真实场景两难、顺着读者的自然疑问推进而非机械罗列『第一、第二』；技术说明看哪一稿更方便一线工程师按线上现象快速排障。\n\n"
        "请严格输出一个 JSON 数组（不要包裹多余解释），每个元素格式如下：\n"
        "```json\n"
        "[\n"
        "  {\n"
        "    \"pair_id\": \"P01_...\",\n"
        "    \"winner\": \"甲\" 或 \"乙\" 或 \"平\",\n"
        "    \"jia_stumbles\": [\"摘出甲稿中读着磕巴、端架子、生造词、漏条件或多余升华的原句（无则空数组）\"],\n"
        "    \"yi_stumbles\": [\"摘出乙稿中读着磕巴、端架子、生造词、漏条件或多余升华的原句（无则空数组）\"],\n"
        "    \"reason\": \"一句话直白说明胜负核心原因\"\n"
        "  }\n"
        "]\n"
        "```\n\n"
        + "\n---\n\n".join(blocks)
    )

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(judge_prompt, encoding="utf-8")
    map_file = out_file.with_suffix(".map.json")
    map_file.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Built blind judge packet with {len(rows)} randomized pairs -> {out_file}")


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build-prompts")
    b.add_argument("--split", default="dev")
    b.add_argument("--variant", default="v0.1_draft")
    b.add_argument("--out-dir", type=Path, required=True)

    ing = sub.add_parser("ingest")
    ing.add_argument("--round", required=True)
    ing.add_argument("--variant", required=True)
    ing.add_argument("--writer", required=True)
    ing.add_argument("--file", type=Path, required=True)

    jp = sub.add_parser("build-judge")
    jp.add_argument("--round", required=True)
    jp.add_argument("--va", required=True)
    jp.add_argument("--vb", required=True)
    jp.add_argument("--out", type=Path, required=True)

    args = p.parse_args()
    if args.cmd == "build-prompts":
        build_writer_prompts(args.split, args.out_dir, args.variant)
    elif args.cmd == "ingest":
        ingest_generation(args.round, args.variant, args.writer, args.file)
    elif args.cmd == "build-judge":
        build_blind_judge_packet(args.round, args.va, args.vb, args.out)


if __name__ == "__main__":
    main()
