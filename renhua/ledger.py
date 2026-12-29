"""十万字书稿跨章连续性账本与本机私密分体裁真迹库（纯标准库 SQLite）。"""

from contextlib import closing
import hashlib, random, re, sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, val TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chapters (num INTEGER PRIMARY KEY, title TEXT NOT NULL, summary TEXT NOT NULL, opening_mold TEXT NOT NULL, opening_line TEXT NOT NULL, ending_line TEXT NOT NULL, chars INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS anchors (kind TEXT NOT NULL CHECK (kind IN ('entity', 'metaphor', 'term')), name TEXT NOT NULL, first_ch INTEGER NOT NULL, rule TEXT NOT NULL, PRIMARY KEY (kind, name));
"""
VAULT_SCHEMA = "CREATE TABLE IF NOT EXISTS vault (id TEXT PRIMARY KEY, register TEXT NOT NULL, source TEXT NOT NULL, mold TEXT NOT NULL, text TEXT NOT NULL);"
DEFAULT_VAULT = Path.home() / ".renhua_local" / "vault.db"
RE_EN_GLOSS, RE_YEAR_OPEN = re.compile(r"[（(]([A-Za-z][A-Za-z .·'-]{2,45})[）)]"), re.compile(r"^(?:公元\s*)?\d{3,4}\s*年")


def _open(db_path: Path, schema: str = SCHEMA) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path)); conn.row_factory = sqlite3.Row; conn.executescript(schema)
    return conn


def init_ledger(db_path: Path, title: str = "") -> None:
    with closing(_open(db_path)) as conn, conn:
        if title: conn.execute("INSERT OR REPLACE INTO meta (key, val) VALUES ('title', ?)", (title,))


def _first_and_last_line(text: str) -> tuple[str, str, int]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip() and not p.strip().startswith("#")]
    chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    if not paras: return "", "", chars
    last_sents = [s.strip() for s in re.split(r"[。！？!?]", paras[-1]) if s.strip()]
    return re.split(r"[。！？!?]", paras[0])[0].strip()[:60], (last_sents[-1][:60] if last_sents else ""), chars


def log_chapter(db_path: Path, num: int, title: str, summary: str, mold: str, text: str = "", entities: list[str] = (), metaphors: list[str] = (), terms: list[str] = ()) -> None:
    open_l, end_l, chars = _first_and_last_line(text)
    with closing(_open(db_path)) as conn, conn:
        conn.execute("INSERT OR REPLACE INTO chapters VALUES (?, ?, ?, ?, ?, ?, ?)", (num, title, summary, mold, open_l, end_l, chars))
        for kind, items in (("entity", entities), ("metaphor", metaphors), ("term", terms)):
            for raw in items:
                name, _, rule = raw.partition("="); name, rule = name.strip(), rule.strip()
                old = conn.execute("SELECT first_ch FROM anchors WHERE kind=? AND name=?", (kind, name)).fetchone()
                conn.execute("INSERT OR REPLACE INTO anchors VALUES (?, ?, ?, ?)", (kind, name, min(old["first_ch"], num) if old else num, rule))


def build_brief(db_path: Path, next_ch: int) -> str:
    with closing(_open(db_path)) as conn:
        title_row = conn.execute("SELECT val FROM meta WHERE key='title'").fetchone()
        recent = conn.execute("SELECT * FROM chapters WHERE num < ? ORDER BY num DESC LIMIT 3", (next_ch,)).fetchall()
        anchors = conn.execute("SELECT * FROM anchors WHERE first_ch < ? ORDER BY kind, first_ch, name", (next_ch,)).fetchall()
    lines = [f"# 整书连续性账本简报（准备撰写第 {next_ch} 章" + (f"｜《{title_row['val']}》）" if title_row else "）")]
    if recent:
        lines.append(f"\n## 近 {len(recent)} 章前情与开篇防撞（近期切口：{' → '.join(r['opening_mold'] for r in reversed(recent))}，本章请换不同切口）")
        lines.extend(f"- 第 {r['num']} 章《{r['title']}》[{r['opening_mold']}]：{r['summary']}" for r in reversed(recent))
    for k, head, fmt in (
        ("term", "\n## 全书锁定译名、汇率与口径（严禁漂移）", lambda a: f"- {a['name']}：{a['rule']}"),
        ("entity", "\n## 已出场人物与核心概念（直接称呼，勿再挂头衔或英文全名作初见介绍）", lambda a: f"- {a['name']}（第 {a['first_ch']} 章已出场）" + (f"：{a['rule']}" if a["rule"] else "")),
        ("metaphor", "\n## 已封存核心比喻（前文已用透，本章勿重复同一比方）", lambda a: f"- {a['name']}（第 {a['first_ch']} 章已用）"),
    ):
        if group := [a for a in anchors if a["kind"] == k]:
            lines.append(head); lines.extend(fmt(a) for a in group)
    return "\n".join(lines)


def audit_ledger(db_path: Path, chapter_texts: dict[int, str] | None = None) -> dict:
    with closing(_open(db_path)) as conn:
        ch_rows = [dict(r) for r in conn.execute("SELECT * FROM chapters ORDER BY num").fetchall()]
        anchors = conn.execute("SELECT * FROM anchors ORDER BY first_ch").fetchall()
    issues = [f"开篇同模：第 {a['num']} 章与第 {b['num']} 章连续使用「{a['opening_mold']}」" for a, b in zip(ch_rows, ch_rows[1:]) if a["opening_mold"] and a["opening_mold"] == b["opening_mold"]]
    if len(year_chs := [r["num"] for r in ch_rows if RE_YEAR_OPEN.search(r["opening_line"])]) >= 3:
        issues.append(f"年份起手偏密：第 {year_chs} 章首句均以年份开头，建议错开切口")
    for ch_num, txt in sorted((chapter_texts or {}).items()):
        en_hits = set(RE_EN_GLOSS.findall(txt))
        for a in anchors:
            if ch_num <= a["first_ch"]: continue
            if a["kind"] == "metaphor" and a["name"] in txt:
                issues.append(f"第 {ch_num} 章复用了第 {a['first_ch']} 章已封存比喻「{a['name']}」")
            elif a["kind"] == "entity" and a["name"] in txt:
                issues.extend(f"第 {ch_num} 章对已出场「{a['name']}」重复初见英文括注：{m.group(0)}" for m in re.finditer(re.escape(a["name"]) + r"\s*[（(][A-Za-z][^）)]{2,45}[）)]", txt))
                if a["rule"].startswith("英文:") and a["rule"][3:].strip() in en_hits:
                    issues.append(f"第 {ch_num} 章重复括注第 {a['first_ch']} 章已出场的 {a['rule'][3:].strip()}")
            elif a["kind"] == "term" and "禁用:" in a["rule"]:
                issues.extend(f"第 {ch_num} 章出现禁用口径「{b.strip()}」（应统一为「{a['name']}」）" for b in re.split(r"[,，/、]", a["rule"].split("禁用:", 1)[1]) if b.strip() and b.strip() in txt)
    return {"chapters": ch_rows, "issues": issues, "clean": not issues}


def vault_add(register: str, text: str, source: str = "manual", mold: str = "自然推进", db_path: Path = DEFAULT_VAULT) -> str:
    clean = text.strip(); sid = hashlib.sha1(f"{register}:{clean}".encode("utf-8")).hexdigest()[:12]
    with closing(_open(db_path, VAULT_SCHEMA)) as conn, conn:
        conn.execute("INSERT OR REPLACE INTO vault VALUES (?, ?, ?, ?, ?)", (sid, register, source, mold, clean))
    return sid


def vault_pick(register: str, n: int = 2, seed: int | None = None, db_path: Path = DEFAULT_VAULT) -> list[dict]:
    if not db_path.exists(): return []
    with closing(_open(db_path, VAULT_SCHEMA)) as conn:
        rows = [dict(r) for r in conn.execute("SELECT * FROM vault WHERE register = ?", (register,)).fetchall()]
    random.Random(seed).shuffle(rows); picked, seen = [], set()
    for r in rows:
        if r["mold"] not in seen:
            picked.append(r); seen.add(r["mold"])
            if len(picked) >= n: return picked
    return (picked + [r for r in rows if r not in picked])[:n]


def vault_stats(db_path: Path = DEFAULT_VAULT) -> dict[str, dict]:
    if not db_path.exists(): return {}
    with closing(_open(db_path, VAULT_SCHEMA)) as conn:
        rows = conn.execute("SELECT register, COUNT(*) AS cnt, COUNT(DISTINCT mold) AS molds FROM vault GROUP BY register").fetchall()
    return {r["register"]: {"count": r["cnt"], "molds": r["molds"]} for r in rows}
