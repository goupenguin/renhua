"""高信噪比表面机器腔路标与长文通读提问（只指路标，不拿规则分冒充好文章裁判）。"""

import math
import re
from .facts import strip_protected

REGISTERS = ("chat", "book", "social", "readaloud", "tech")

# 确定性表面套话与夸张黑话（正规学科术语自动豁免）
LEGIT_TERMS = (
    "闭环控制", "控制闭环", "反馈闭环", "闭环系统",
    "数据颗粒度", "时间颗粒度", "统计颗粒度",
    "机器人抓手", "机械抓手", "机械臂抓手",
)

CLICHE_WORDS = (
    "赋能", "抓手", "底层逻辑", "全链路", "降维打击", "垂直护城河", "沉淀飞轮",
    "单调收敛门禁", "四族六路", "满配拉满", "脱胎换骨", "磨刀砍柴",
    "综上所述", "总而言之", "归根结底", "值得注意的是", "值得一提的是",
    "毋庸置疑", "不言而喻", "不禁让人深思", "具有深远的意义",
)

PSEUDO_COLLOQUIAL = (
    "说白了就是", "最魔幻的是", "不得不说", "干货满满", "挺上头的", "被劝退了",
    "你一瞅", "逗闷子", "扒个精光", "扒得干干净净", "轴劲儿",
)

READER_META_LEAKS = (
    "SKILL.md", "PROMPT.md", "html_render", "html_preview", "slop_scorer",
    "renhua scan", "renhua check", "去 AI 味", "去AI味", "方案 C", "2x Retina",
)

PATTERNS = (
    ("not_x_but_y", "少套『不是…而是…』模具，直接讲实际是什么", re.compile(r"(?:不是|并非|不只是)[^。！？\n]{1,28}(?:而是|更是)")),
    ("surface_essence", "少套『表面…本质…』，直接摆证据", re.compile(r"(?:表面[上是]?|看似)[^。！？\n]{1,24}(?:本质[上是]?|实则)")),
    ("not_only_but", "删掉『不仅…而且…』路标词，把两件事顺着写", re.compile(r"(?:不仅|不光)[^。！？\n]{1,30}(?:而且|还进一步)")),
    ("jinxing_verb", "把『对…进行…』还原成具体动词", re.compile(r"对[^，。！？\n]{1,14}进行(?:了)?[\u4e00-\u9fff]{2,4}")),
    ("vague_causative", "别写『让…变得更加高效/顺畅』，直接写快了多少或省了哪步", re.compile(r"(?:让|使得?)[^，。；\n]{1,16}?变得(?:更加|更为|愈发)?(?:高效|顺畅|清晰|便捷|稳健|完善|简单)")),
    ("event_it", "避免欧化『；它提醒/。它说明』用它指代整件事", re.compile(r"(?:[；;]\s*(?:可|但)?它|[。！？]\s*它(?:提醒|告诉|说明|深刻揭示))")),
    ("literary_wrap", "去掉『那份/那种…的』翻译腔外壳，直接写动作", re.compile(r"那(?:份|种|股|抹)[^，。！？\n]{2,14}的[\u4e00-\u9fff]{2,4}")),
)

RE_LIST_MOLD = re.compile(r"[:：]\s*(?:拆的是|本质是|核心是|关键在于)")
RE_QUOTED_SPAN = re.compile(r"“[^”\n]{1,120}”|「[^」\n]{1,120}」|\"[^\"\n]{1,120}\"")


def scan_signals(text: str, register: str = "book", reader_mode: bool = False) -> dict:
    """扫描文本中的表面机器腔信号并生成中后段通读提问。"""
    if register not in REGISTERS:
        raise ValueError(f"未知语域: {register}（可选: {', '.join(REGISTERS)}）")

    prose, _, _ = strip_protected(text)
    lines = prose.splitlines()
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", prose))
    unit_k = max(0.5, zh_chars / 1000.0)

    signals: list[dict] = []
    mold_lines = 0

    for line_no, raw_line in enumerate(lines, 1):
        line = raw_line.strip()
        if not line:
            continue
        masked = RE_QUOTED_SPAN.sub(" ", line)
        for term in LEGIT_TERMS:
            if term in masked:
                masked = masked.replace(term, " ")

        for w in CLICHE_WORDS:
            if w in masked:
                signals.append({"line": line_no, "kind": "cliche", "token": w, "hint": "换成具体事实或普通动词", "excerpt": line[:80]})
        for w in PSEUDO_COLLOQUIAL:
            if w in masked:
                signals.append({"line": line_no, "kind": "pseudo_slang", "token": w, "hint": "去掉自媒体口头禅或假评书俗语", "excerpt": line[:80]})
        for kind, hint, pat in PATTERNS:
            for m in pat.finditer(masked):
                signals.append({"line": line_no, "kind": kind, "token": m.group(0)[:24], "hint": hint, "excerpt": line[:80]})
        if RE_LIST_MOLD.search(masked):
            mold_lines += 1
        if reader_mode:
            for leak in READER_META_LEAKS:
                if leak in raw_line:
                    signals.append({"line": line_no, "kind": "reader_leak", "token": leak, "hint": "面向读者正文混入了后台工具词，必须删净", "excerpt": line[:80]})

    if mold_lines >= 3:
        signals.append({"line": 1, "kind": "parallel_mold", "token": f"连续 {mold_lines} 处", "hint": "列表反复套用『：拆的是/本质是』同一模具，拆开按事实重讲", "excerpt": ""})

    semicolons = prose.count("；")
    dashes = prose.count("——")
    exclaims = prose.count("！") + prose.count("!")
    semi_per_k = round(semicolons / unit_k, 2)
    dash_per_k = round(dashes / unit_k, 2)

    if semi_per_k > 3.2:
        signals.append({"line": 1, "kind": "semicolon_dense", "token": f"{semi_per_k}/千字", "hint": "分号对称句偏密，检查是否掉进了水泥板排比", "excerpt": ""})
    if dash_per_k > 6.5:
        signals.append({"line": 1, "kind": "dash_dense", "token": f"{dash_per_k}/千字", "hint": "破折号偏多，能用普通逗号或句号讲清就别总挂破折号", "excerpt": ""})

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose) if p.strip() and not p.strip().startswith(("#", "|", ">"))]
    sents = [s.strip() for s in re.split(r"[。！？!?\n]+", "\n".join(paragraphs)) if len(s.strip()) >= 6]
    if len(sents) >= 6:
        lens = [len(s) for s in sents]
        mean_l = sum(lens) / len(lens)
        cv = round(math.sqrt(sum((x - mean_l) ** 2 for x in lens) / len(lens)) / max(1.0, mean_l), 3)
        if len(sents) >= 12 and cv < 0.30:
            signals.append({"line": 1, "kind": "uniform_rhythm", "token": f"CV={cv}", "hint": "全篇句长过于整齐，读一遍看是否像同一模具印出来的", "excerpt": ""})
    else:
        cv = 0.5

    # 长文中后段通读提问（提醒人或主模型重读最容易塌陷的位置）
    reading_prompts = []
    if len(paragraphs) >= 3:
        mid_idx = len(paragraphs) // 2
        reading_prompts.append({
            "position": "中段抽检",
            "excerpt": paragraphs[mid_idx][:90],
            "question": "单看这一段，清楚是谁在做什么、跟谁比较吗？有没有省过头变成哑谜？",
        })
        reading_prompts.append({
            "position": "结尾抽检",
            "excerpt": paragraphs[-1][-90:],
            "question": "把最后一句挡住，会漏掉限制条件或结果吗？如果只是替读者升华道理，删掉它。",
        })

    # 仅保留供老脚本过渡的兼容表面指标，CLI 默认不展示分数以免误导写作者凑分
    leak_cnt = sum(1 for s in signals if s["kind"] == "reader_leak")
    compat_score = max(0.0, round(100.0 - (len(signals) - leak_cnt) * 4.5 - leak_cnt * 15.0, 1))

    return {
        "register": register,
        "zh_chars": zh_chars,
        "signal_count": len(signals),
        "has_reader_leak": leak_cnt > 0,
        "signals": signals,
        "reading_prompts": reading_prompts,
        "metrics": {
            "sentence_count": len(sents),
            "sentence_cv": cv,
            "semicolon_per_1k": semi_per_k,
            "dash_per_1k": dash_per_k,
            "exclaim_count": exclaims,
        },
        "score": compat_score,
        "score_note": "surface_signals_only_not_quality",
    }
