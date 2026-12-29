# 人话 · renhua (v0.5)

把中文写清楚、讲自然的写作技能（Agent Skill）、三拍盲读精修工作流与十万字整书连续性账本。

> **难读的写法**
> 外科医生的脑容量不是保险箱，记忆褶皱会漏项。2008 年世卫组织在 8 家医院塞进一张 19 项核对表，追踪 7688 例成人非心脏手术。这张纸只是低成本的注意力锚点。结果 30 天内住院死亡率从 1.5% 掉到 0.8%，并发症从 11.0% 降到 7.0%。越简单的规矩，越考验场域里的真敬畏。
>
> **改写后**
> 外科医生技术再熟，一台手术要盯十几个步骤，忙起来也难免漏掉一两项。2008 年，世卫组织在 8 家医院试了一张只有 19 项的手术核对表，一共跟踪了 7688 例成人非心脏手术。表上写的都不是高深技术，无非是划刀前护士当众核一遍抗生素用过没有、主刀医生停下手一起确认病人身份和手术部位。就这么一张纸，让术后 30 天内的住院死亡率从 1.5% 降到了 0.8%，手术并发症从 11.0% 降到了 7.0%。

“成人非心脏手术”的范围不能丢，四个数字也不能变；至于“记忆褶皱”“注意力锚点”和结尾的口号，全拿掉反而更好懂。

[在线核对与提示词复制](https://goupenguin.github.io/renhua/) · [核心技能](SKILL.md) · [网页聊天提示词](PROMPT.md) · [跨模型双盲评测报告](docs/evaluation.md)

---

## 核心设计：代码做减法，算力花在真盲读与整书账本上

很多“去 AI 味”工具靠列几千条禁词表、算四字成语配额、设 88 分及格线，结果逼着模型写出了没有禁用词、却让人每句都要猜主语的**电报哑谜腔**；而一旦拉长到三四千字单章或十万字书稿，单靠提示词又会出现**中段车轱辘注水、篇尾总复习、老熟人反复重新介绍、全书二十章同一个年份开头**。

`renhua v0.5` 严守两条硬红线（写进单测自动门禁：**核心技能 `SKILL.md ≤ 1600` 汉字，Python 全包 `≤ 500` 行纯标准库**），把功夫花在三件实测管用的事上：

1. **双挡位写作与三拍盲读精修流（[SKILL.md](SKILL.md) / [polish-workflow.md](references/polish-workflow.md)）**
   - **日常挡**：普通问答和工作沟通直接给结果、依据和待定边界，零额外耗时。
   - **精修挡（三拍工作流）**：① **三切口起手竞稿**（器物单据 / 现场两难 / 硬数据对撞三选一，掐掉平庸开头；技术排障文档则直接按故障现象分条列清）→ ② **异构空白子代理零背景盲读**（三句复述查漏条件 + 3,000 字长章中腹 40%～80% 逐段新事实增量抽检）→ ③ **靶向缝合与机械事实锁**（只对病灶动刀，禁推倒瞎改全文）。
2. **十万字整书连续性账本（`renhua ledger`，[book-scale-100k.md](references/book-scale-100k.md)）**
   - 内置轻量 SQLite 整书账本：每章动笔前 `renhua ledger brief` 输出约 400 字前情简报（近 3 章切口防撞、全书锁定译名与双币汇率口径、已出场人物免重介、已封存比喻禁复用）；写完 `renhua ledger audit` 自动横排全书各章首句并拦截跨章撞车。
3. **确定性硬事实核对器（`renhua check / diff`）**
   - 只干程序 100% 稳的机械活：核对改稿前后**数字、百分比、直接引语、代码命令、链接**和**“部分 / 约 / 可能 / 仅 / 同时 / 计划 / 尚未”等限定词组**有没有丢，拦截漏进读者正文的后台工具词。不做脆弱的主宾语义正则猜测，不拿规则分冒充好文章裁判。

---

## 安装与使用

### 1. 作为 Agent Skill 安装（无需装 Python 也能用）

把 `SKILL.md`、`PROMPT.md`、`references/` 和 `exemplars/` 复制进对应助手的技能目录即可（支持 Claude Code、Codex、Antigravity、Cursor、OpenClaw 等）：

```powershell
foreach ($root in @("$HOME/.codex/skills/renhua", "$HOME/.gemini/config/skills/renhua", "$HOME/.claude/skills/renhua")) {
    New-Item -ItemType Directory -Path $root -Force | Out-Null
    Copy-Item -LiteralPath "SKILL.md","PROMPT.md","references","exemplars" -Destination $root -Recurse -Force
}
```

如果只是在普通网页聊天窗口使用，直接打开 [PROMPT.md](PROMPT.md) 复制对应段落。

### 2. 安装命令行核对与整书账本工具（Python ≥ 3.9，零第三方依赖）

```bash
git clone https://github.com/goupenguin/renhua.git
cd renhua
pip install -e .
renhua --version
```

常用命令：

```bash
# 1. 单篇：扫描表面套话路标 + 对照原稿核对数字、引语、代码链接与限定词
renhua check revised.md --against draft.md --register book --reader-mode

# 2. 单篇：只对比两份稿子的硬事实变化
renhua diff draft.md revised.md

# 3. 十万字书稿：初始化账本 → 取下一章动笔简报 → 登记新章 → 跨章一致性审计
renhua ledger init data/book.db --title "书名"
renhua ledger brief data/book.db --next-ch 4
renhua ledger log data/book.db --ch 4 --title "章标题" --mold "器物切入" \
  --summary "本章核心推进" --file chapters/ch04.md \
  --entity "卡梅勒=英文:Colin Camerer" --metaphor "雨天顶灯熄灭" --term "损失厌恶=禁用:亏损规避"
renhua ledger audit data/book.db --files chapters/ch01.md chapters/ch02.md chapters/ch03.md chapters/ch04.md
```

`--register` 可选 `chat`（日常沟通）、`book`（通识长文与书稿）、`social`（社媒短文）、`readaloud`（有声朗读）、`tech`（技术说明）。输出 JSON 加 `--json`。

---

## 目录一览

- [SKILL.md](SKILL.md)：核心双挡位写作与改稿技能（≤1,600 汉字红线）
- [PROMPT.md](PROMPT.md)：网页端可直接复制的三段提示词
- [exemplars/](exemplars/)：五种场合的高级坏稿 → 自然人话对照
- [references/polish-workflow.md](references/polish-workflow.md)：Token 充裕时的三拍精修工作流（三切口竞稿 → 异构零背景盲读 → 靶向缝合）
- [references/longform-momentum.md](references/longform-momentum.md)：3,000～5,000 字长章呼吸节奏、中腹防注水与跨段数字账自洽
- [references/book-scale-100k.md](references/book-scale-100k.md)：10 万字以上多章书稿连续性账本与三章连读抽检
- [references/blind-reader-protocol.md](references/blind-reader-protocol.md)：零背景试读者盲读标准提示词与靶向修稿表
- [references/negative-patterns.md](references/negative-patterns.md)：六类常见高级 AI 腔负面标本拆解
- [references/voice-slot.md](references/voice-slot.md)：本地个人口吻插槽与隐私隔离说明
- [renhua/](renhua/)：纯标准库事实核对、表面路标扫描与整书账本包（≤500 行红线）

运行测试：

```bash
python -m unittest discover -s tests -v
```

[MIT License](LICENSE)
