"""确定性硬事实提取与原稿对照（只做 100% 明确的机械提取：数字、引文、限定词、代码与链接，不做脆弱语义猜测）。"""

from collections import Counter
import re

RE_FENCED_CODE = re.compile(r"```[\s\S]*?```")
RE_INLINE_CODE = re.compile(r"`([^`\r\n]+)`")
RE_MD_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
RE_NUMBER = re.compile(r"(?<![A-Za-z0-9_])[+-]?\d+(?:,\d{3})*(?:\.\d+)?(?:%|℃|°C|ms|s|GiB|MiB|KB|MB|GB)?")
RE_CN_QUANTITY = re.compile(
    r"(?:半数|一半|[一二两三四五六七八九十百千万]+(?:成|倍|分之[一二三四五六七八九十]+|十?万|亿))"
)
RE_QUOTED = re.compile(r"“([^”\n]{4,160})”|「([^」\n]{4,160})」")

HEDGE_GROUPS = {
    "约数估算": ("大约", "约", "左右", "上下", "大致"),
    "可能性": ("可能", "也许", "大概", "大概率", "未必", "疑似", "或许"),
    "排他限制": ("仅仅", "仅限", "仅", "只限", "只有", "只"),
    "计划未定": ("计划", "打算", "拟于", "拟", "暂定", "暂时", "尚未", "还没", "未最终"),
    "上下界": ("至少", "不少于", "至多", "不超过", "不足", "不到", "以上", "以下"),
}


def strip_protected(text: str) -> tuple[str, list[str], list[str]]:
    """剥离代码块、行内代码与链接目标，返回 (纯正文, 代码片段列表, 链接URL列表)。"""
    code_spans: list[str] = []

    def _save(span: str, repl: str) -> str:
        code_spans.append(span.strip())
        return repl

    prose = RE_FENCED_CODE.sub(lambda m: _save(m.group(0), "\n"), text)
    prose = RE_INLINE_CODE.sub(lambda m: _save(m.group(1), " "), prose)
    links = [m.group(1).strip() for m in RE_MD_LINK.finditer(prose)]
    prose = RE_MD_LINK.sub(lambda m: m.group(0).split("](")[0].lstrip("![") + " ", prose)
    return prose, code_spans, links


def _normalize_num(token: str) -> str:
    return token.replace(",", "").replace("°C", "℃").lstrip("+")


def extract_facts(text: str) -> dict:
    """从文本中提取确定性事实锚点。"""
    prose, code_spans, links = strip_protected(text)
    raw_nums = [_normalize_num(m.group(0)) for m in RE_NUMBER.finditer(prose)]
    cn_quants = [m.group(0) for m in RE_CN_QUANTITY.finditer(prose)]
    quotes = [(m.group(1) or m.group(2)).strip() for m in RE_QUOTED.finditer(prose) if (m.group(1) or m.group(2) or "").strip()]
    hedge_hits: dict[str, list[str]] = {}
    for group_name, words in HEDGE_GROUPS.items():
        found, masked = [], prose
        for w in sorted(words, key=len, reverse=True):
            cnt = masked.count(w)
            if cnt:
                found.extend([w] * cnt)
                masked = masked.replace(w, " ")
        if found:
            hedge_hits[group_name] = found
    return {
        "numbers": Counter(raw_nums),
        "cn_quantities": Counter(cn_quants),
        "quotes": quotes,
        "hedges": hedge_hits,
        "code_spans": sorted(set(code_spans)),
        "links": sorted(set(links)),
    }


def diff_facts(source_text: str, revised_text: str) -> dict:
    """对比原稿与改稿中的硬事实变化，只输出核对清单，不做脆弱的主宾语义强锁。"""
    src, rev = extract_facts(source_text), extract_facts(revised_text)
    rev_all = revised_text.replace(",", "").replace("°C", "℃")
    dropped_numbers = [n for n, cnt in src["numbers"].items() if rev["numbers"][n] < cnt and n not in rev_all]
    added_numbers = [n for n in rev["numbers"] if n not in src["numbers"] and n not in source_text.replace(",", "")]
    dropped_cn = [q for q in src["cn_quantities"] if q not in rev["cn_quantities"] and q not in revised_text]
    dropped_quotes = [q for q in src["quotes"] if q not in revised_text]
    dropped_code = [c for c in src["code_spans"] if c not in revised_text]
    dropped_links = [u for u in src["links"] if u not in revised_text]
    dropped_hedges = [{"group": g, "source_words": sorted(set(w))} for g, w in src["hedges"].items() if g not in rev["hedges"]]
    hard = bool(dropped_numbers or dropped_quotes or dropped_code or dropped_links)
    notes = bool(added_numbers or dropped_cn or dropped_hedges)
    return {
        "clean": not (hard or notes),
        "hard_alerts": hard,
        "dropped_numbers": sorted(dropped_numbers),
        "added_numbers": sorted(added_numbers),
        "dropped_cn_quantities": sorted(dropped_cn),
        "dropped_quotes": dropped_quotes,
        "dropped_code": dropped_code,
        "dropped_links": dropped_links,
        "dropped_hedge_groups": dropped_hedges,
    }
