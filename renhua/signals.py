"""高信噪比表面机器腔路标、前后三句微创定位窗与跨段重复检查（只指路标，不拿规则分冒充好文章裁判）。"""

import math
import re
from .facts import strip_protected

REGISTERS = ("chat", "book", "seminar", "social", "fiction", "readaloud", "tech")
LEGIT_TERMS = ("闭环控制", "控制闭环", "反馈闭环", "闭环系统", "幂等", "解耦", "数据中台", "业务中台", "数据颗粒度", "时间颗粒度", "统计颗粒度", "机器人抓手", "机械抓手", "机械臂抓手")
CLICHE_WORDS = ("赋能", "抓手", "底层逻辑", "全链路", "降维打击", "垂直护城河", "沉淀飞轮", "单调收敛门禁", "四族六路", "满配拉满", "脱胎换骨", "磨刀砍柴", "综上所述", "总而言之", "归根结底", "值得注意的是", "值得一提的是", "毋庸置疑", "不言而喻", "不禁让人深思", "具有深远的意义")
PSEUDO_COLLOQUIAL = ("说白了就是", "说穿了", "先说结论", "最魔幻的是", "不得不说", "干货满满", "挺上头的", "被劝退了", "好问题！", "希望这对你有帮助", "你一瞅", "逗闷子", "扒个精光", "扒得干干净净", "轴劲儿")
FICTION_CLICHES = ("瞳孔收缩", "瞳孔猛地收缩", "喉结滚动", "喉头滚动", "倒吸一口凉气", "倒吸凉气", "指节发白", "呼吸一窒", "空气仿佛凝固", "空气凝固", "命运的齿轮", "沉声道", "冷声道", "深深的无力感", "莫名的情绪涌上心头")
READER_META_LEAKS = ("SKILL.md", "PROMPT.md", "html_render", "html_preview", "slop_scorer", "renhua scan", "renhua check", "renhua ledger", "renhua learn", "去 AI 味", "去AI味", "方案 C", "2x Retina")
PATTERNS = (
    ("not_x_but_y", "少套『不是…而是…』翻案模具，直接讲实际是什么 (R1)", re.compile(r"(?:不是|并非|不只是)[^。！？\n]{1,28}(?:而是|更是)")),
    ("surface_essence", "少套『表面…本质…』，直接摆证据", re.compile(r"(?:表面[上是]?|看似)[^。！？\n]{1,24}(?:本质[上是]?|实则)")),
    ("not_only_but", "删掉『不仅…而且…』路标词，把两件事顺着写", re.compile(r"(?:不仅|不光)[^。！？\n]{1,30}(?:而且|还进一步)")),
    ("colon_lead", "删掉前置提示语加冒号，直接陈述结论 (R3)", re.compile(r"(?:一句话总结|直接给答案|核心结论|原因如下|简单来说)[:：]")),
    ("unasked_disclaimer", "删掉『但这并不意味着/代表』虚空叠甲，直接写适用条件 (D6)", re.compile(r"(?:但这|这)并不(?:意味着|代表|等于)")),
    ("animal_simile", "删换人物兽化或陈旧套话比喻 (R6/B3)", re.compile(r"像(?:一只)?(?:受惊的小兽|炸毛的(?:猫|兽)|受伤的困兽|巡视领地的(?:头狼|雄狮)|蓄势待发的猎豹|一潭死水|溺水者抓住浮木)")),
    ("jinxing_verb", "把『对…进行…』还原成具体动词", re.compile(r"对[^，。！？\n]{1,14}进行(?:了)?[\u4e00-\u9fff]{2,4}")),
    ("vague_causative", "别写『让…变得更加高效/顺畅』，直接写快了多少或省了哪步", re.compile(r"(?:让|使得?)[^，。；\n]{1,16}?变得(?:更加|更为|愈发)?(?:高效|顺畅|清晰|便捷|稳健|完善|简单)")),
    ("event_it", "避免欧化『；它提醒/。它说明』用它指代整件事", re.compile(r"(?:[；;]\s*(?:可|但)?它|[。！？]\s*它(?:提醒|告诉|说明|深刻揭示))")),
    ("literary_wrap", "去掉『那份/那种…的』翻译腔外壳，直接写动作", re.compile(r"那(?:份|种|股|抹)[^，。！？\n]{2,14}的[\u4e00-\u9fff]{2,4}")),
)
RE_LIST_MOLD = re.compile(r"[:：]\s*(?:拆的是|本质是|核心是|关键在于)")
RE_QUOTED_SPAN = re.compile(r"“[^”\n]{1,120}”|「[^」\n]{1,120}」|\"[^\"\n]{1,120}\"")


def _window(line: str, token: str) -> str:
    sents = [s.strip() for s in re.split(r"(?<=[。！？!?])", line) if s.strip()]
    if not sents:
        return line[:120]
    i = next((k for k, s in enumerate(sents) if token in s), 0)
    return "".join([sents[i - 1] if i > 0 else "", f"【{sents[i]}】", sents[i + 1] if i + 1 < len(sents) else ""])[:160]


def scan_signals(text: str, register: str = "book", reader_mode: bool = False) -> dict:
    """扫描文本中的表面机器腔信号、前后三句微创定位窗与跨段重复提示。"""
    if register not in REGISTERS:
        raise ValueError(f"未知语域: {register}（可选: {', '.join(REGISTERS)}）")
    prose, _, _ = strip_protected(text)
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", prose))
    unit_k = max(0.5, zh_chars / 1000.0)
    signals, mold_lines, is_story = [], 0, register in ("fiction", "readaloud")
    add = lambda ln, kind, tok, hint, raw="": signals.append({"line": ln, "kind": kind, "token": tok, "hint": hint, "excerpt": raw[:80], "window": _window(raw, tok) if raw else ""})

    for line_no, raw_line in enumerate(prose.splitlines(), 1):
        if not (line := raw_line.strip()):
            continue
        masked = RE_QUOTED_SPAN.sub(" ", line)
        for term in LEGIT_TERMS:
            masked = masked.replace(term, " ") if term in masked else masked
        for w in CLICHE_WORDS:
            if w in masked:
                add(line_no, "cliche", w, "换成具体事实或普通动词", line)
        for w in PSEUDO_COLLOQUIAL:
            if w in masked:
                add(line_no, "pseudo_slang", w, "去掉迎合起手式、口头禅或假评书俗语", line)
        if is_story:
            for w in FICTION_CLICHES:
                if w in masked:
                    add(line_no, "fiction_cliche", w, "看这处反应有没有说明人物状态或动作后果。有用就留，别凭空补动作。", line)
        for kind, hint, pat in PATTERNS:
            for m in pat.finditer(masked):
                add(line_no, kind, m.group(0)[:24], hint, line)
        mold_lines += int(bool(RE_LIST_MOLD.search(masked)))
        if reader_mode:
            for leak in READER_META_LEAKS:
                if leak in raw_line:
                    add(line_no, "reader_leak", leak, "面向读者正文混入了后台工具词，必须删净", line)

    if mold_lines >= 3:
        add(1, "parallel_mold", f"连续 {mold_lines} 处", "列表反复套用『：拆的是/本质是』同一模具，拆开按事实重讲")
    semi_per_k, dash_per_k, exclaims = round(prose.count("；") / unit_k, 2), round(prose.count("——") / unit_k, 2), prose.count("！") + prose.count("!")
    if semi_per_k > 3.2:
        add(1, "semicolon_dense", f"{semi_per_k}/千字", "分号对称句偏密，检查是否掉进了水泥板排比")
    if dash_per_k > 6.5:
        add(1, "dash_dense", f"{dash_per_k}/千字", "破折号偏多，解释说明处改用逗号或正常断句 (R4/B2)")

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose) if p.strip() and not p.strip().startswith(("#", "|", ">", "- ", "* ")) and not re.match(r"^\d+[.、]", p.strip())]
    story = paragraphs if is_story else []
    for a, b, c in zip(story, story[1:], story[2:]):
        tok = a[0] if (a[0] in "他她你我" and a[0] == b[0] == c[0]) else (a[:2] if (re.match(r"^[\u4e00-\u9fff]{2}$", a[:2]) and not a.startswith("第") and a[:2] == b[:2] == c[:2]) else "")
        if tok:
            add(0, "opener_repeat", tok, "相邻段落起笔相同。读起来生硬才合并，有意强调或需要点清人物时保留。", a)
            break
    seen_s, echoed = set(), set()
    for p in paragraphs:
        # Exclude quoted material before splitting so punctuation inside speech cannot leak into narration.
        narration = re.sub(r'“[^”]*”|「[^」]*」|"[^"]*"', '\n', p)
        sentences = dict.fromkeys(x.strip() for x in re.split(r"[。！？!?\n]+", narration))
        for s in sentences:
            if len(re.findall(r"[\u4e00-\u9fff]", s)) < 22:
                continue
            if s in seen_s and s not in echoed:
                echoed.add(s)
                add(0, "cross_para_echo", s[:16] + "…", "这句话在多段出现。先检查是否用于对照、呼应或独立摘要，再决定是否删去。", s)
            seen_s.add(s)

    sents = [s.strip() for s in re.split(r"[。！？!?\n]+", "\n".join(paragraphs)) if len(s.strip()) >= 6]
    cv = 0.5
    if len(sents) >= 6:
        mean_l = sum(len(s) for s in sents) / len(sents)
        cv = round(math.sqrt(sum((len(s) - mean_l) ** 2 for s in sents) / len(sents)) / max(1.0, mean_l), 3)
        if len(sents) >= 12 and cv < 0.30:
            add(1, "uniform_rhythm", f"CV={cv}", "全篇句长过于整齐，读一遍看是否像同一模具印出来的")

    reading_prompts = [] if len(paragraphs) < 3 else [
        {"position": "中段抽检", "excerpt": paragraphs[len(paragraphs) // 2][:90], "question": "单看这一段，清楚是谁在做什么、跟谁比较吗？有没有省过头变成哑谜？"},
        {"position": "结尾抽检", "excerpt": paragraphs[-1][-90:], "question": "把最后一句挡住，会漏掉限制条件或结果吗？如果只是替读者升华道理，删掉它。"},
    ]
    leak_cnt = sum(1 for s in signals if s["kind"] == "reader_leak")
    return {
        "register": register, "zh_chars": zh_chars, "signal_count": len(signals), "has_reader_leak": leak_cnt > 0,
        "signals": signals, "reading_prompts": reading_prompts,
        "metrics": {"sentence_count": len(sents), "sentence_cv": cv, "semicolon_per_1k": semi_per_k, "dash_per_1k": dash_per_k, "exclaim_count": exclaims},
        "score": max(0.0, round(100.0 - (len(signals) - leak_cnt) * 4.5 - leak_cnt * 15.0, 1)), "score_note": "surface_signals_only_not_quality",
    }
