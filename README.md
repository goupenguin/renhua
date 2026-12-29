# 人话 · renhua (v0.8)

融合 `natural-talk`、`Humanizer-zh v3`、`renwei`、`zh-humanizer-literary`、`qu-ai-wei`、`shuorenhua` 与 `plainspoken-writing` 七大 MIT 开源成熟基底的**跨 Agent 通用中文自然表达技能**、硬事实核对器、真人亲改对比学习与十万字整书连续性账本。

> **难读的写法**
> 外科医生的脑容量不是保险箱，记忆褶皱会漏项。2008 年世卫组织在 8 家医院塞进一张 19 项核对表，追踪 7688 例成人非心脏手术。这张纸只是低成本的注意力锚点。结果 30 天内住院死亡率从 1.5% 掉到 0.8%，并发症从 11.0% 降到 7.0%。越简单的规矩，越考验场域里的真敬畏。
>
> **改写后**
> 外科医生技术再熟，一台手术要盯十几个步骤，忙起来也难免漏掉一两项。2008 年，世卫组织在 8 家医院试了一张只有 19 项的手术核对表，一共跟踪了 7688 例成人非心脏手术。表上写的都不是高深技术，无非是划刀前护士当众核一遍抗生素用过没有、主刀医生停下手一起确认病人身份和手术部位。就这么一张纸，让术后 30 天内的住院死亡率从 1.5% 降到了 0.8%，手术并发症从 11.0% 降到了 7.0%。

“成人非心脏手术”的范围不能丢，四个数字也不能变；至于“记忆褶皱”“注意力锚点”和结尾的口号，全拿掉反而更好懂。

[在线核对与提示词复制](https://goupenguin.github.io/renhua/) · [核心技能](SKILL.md) · [小说叙事专册](references/fiction-narrative.md) · [网页聊天提示词](PROMPT.md) · [25 项开源与酒馆方法核对](docs/memory/rp-writing.md)

---

## `v0.8` 怎么做到“一套通用技能覆盖全场景且不过拟合”？

把所有规则混成一锅汤喂给模型，写菜馆建议会串出民国小品掌柜腔（*“撤几道菜倒是划算 / 备几样鲜货 / 味道稳些”*），改技术复盘又可能误删已排除的故障原因。`renhua v0.8` 横向吸收了 25 个公开中文改稿与酒馆去套话项目的长处（详见 [CREDITS.md](CREDITS.md) 与 [rp-writing.md](docs/memory/rp-writing.md)），用**入口五模式严格分流 + `N1–N13` 豁免白名单**从根上切断串味：

| 模式 | 适用任务 | 核心机制（只开当前模式需要的规则） | 确定度与边界 |
|---|---|---|---|
| **1. 既有稿清理 (`clean`)** | 草稿润色、语音转写去机器味 | 前后三句微创定位窗；**未命中明确病灶逐字不改**；绝不跨层删句，绝不替作者编造动作细节 | **极稳**（纯减法，锁死原意与硬事实） |
| **2. 日常直答 (`chat`)** | 日常问答、方案拍板、报进度 | 首句直给**禁复述题干**；禁先抑后扬假让步；禁 `D6`“但这并不意味着”；**现代平实普通话，禁扮小品掌柜假俗语** | **稳**（砍掉四段申论与假熟人演戏） |
| **3. 原典写作 (`book / seminar / social / tech`)** | 十万字书稿、论文讲课、微博、故障复盘 | 先分**内容债 vs 语言债**（缺事实直标 `[待补]` 不注水）；三秒常识底图；范围融进主句禁挂免责尾巴；十万字配 `ledger` | **极稳**（一手资料越扎实，成品越接近出版级） |
| **4. 小说与对白 (`fiction / readaloud`)** | 故事、小说、绘本、剧本与 RP | 独立加载 [fiction-narrative.md](references/fiction-narrative.md)（`B1–B9`）：空间受力代情绪标签，清掉生理套话词表、兽化比喻与连续干瘪短对白 | **稳**（去网文/酒馆八股，保留创作自由） |
| **5. 诊断与亲改学习 (`diagnose / learn`)** | 只挑刺不改字、学习个人真实文风 | 诊断只报 `位置 + 编号`；`renhua learn` 对比 AI 初稿与真人亲改稿提取真实删改对，不污染全局规则 | **零过拟合**（只认你亲手改过的真句子） |

> **执笔模型硬约束**：中文成稿起草与改稿统一使用 `GPT-6.3 Astra`、`Gemini 4 Carbon` 或 `Claude Opus / Sonnet`，**彻底排除 Grok**（Grok 仅用于找逻辑漏洞与反例）。

---

## 安装与使用

### 1. 跨 Agent 一键同步技能（Codex / Gemini CLI / Claude Code 通用）

```powershell
foreach ($root in @("$HOME/.codex/skills/renhua", "$HOME/.gemini/config/skills/renhua", "$HOME/.claude/skills/renhua")) {
    New-Item -ItemType Directory -Path $root -Force | Out-Null
    Copy-Item -LiteralPath "SKILL.md","PROMPT.md","CREDITS.md","references","exemplars" -Destination $root -Recurse -Force
}
```

普通网页聊天窗口直接打开 [PROMPT.md](PROMPT.md)，按当前任务只复制对应的 1 段。

### 2. 命令行核对、亲改学习与十万字账本（Python ≥ 3.9，纯标准库 `≤ 500` 行）

```bash
pip install -e .
renhua --version

# 1. 扫描表面套话路标（带前后三句微创定位窗与跨段回声检查）+ 对照原稿核对硬事实
renhua check revised.md --against draft.md --register book --reader-mode

# 2. 对比 AI 初稿与你的亲手改稿，自动提取真实删改习惯到本地私密档案
renhua learn ai_draft.md my_edited.md --out ~/.renhua_local/edits.private.md

# 3. 只核对原稿与改稿的数字、直接引语、代码命令、链接与限定词
renhua diff draft.md revised.md

# 4. 十万字多章书稿连续性账本（锁译名汇率、免重介熟人、封存旧比喻、防开篇撞车）
renhua ledger init data/book.db --title "书名"
renhua ledger brief data/book.db --next-ch 4
renhua ledger log data/book.db --ch 4 --title "章标题" --mold "现场处境" --summary "本章核心推进" --file chapters/ch04.md
renhua ledger audit data/book.db --files chapters/ch01.md chapters/ch02.md chapters/ch03.md chapters/ch04.md
```

`--register` 可选 `chat`、`book`、`seminar`、`social`、`fiction`、`readaloud`、`tech`。

---

## 目录一览

- [SKILL.md](SKILL.md)：五模式入口路由、通用编辑底线与 `N1–N13` 豁免白名单（≤3,200 汉字门禁）
- [CREDITS.md](CREDITS.md)：七大 MIT 开源基底致谢与方法论参考声明
- [references/selective-edit.md](references/selective-edit.md)：按段选用的组合改稿与人物数字归属复核单
- [references/fiction-narrative.md](references/fiction-narrative.md)：小说、故事与角色对白去套路专册（`B1–B9` + 公版名家三工法）
- [references/market-patterns-31.md](references/market-patterns-31.md)：31 项成熟中文去 AI 味模式与跨模型口癖手册
- [references/voice-slot.md](references/voice-slot.md)：本地个人口吻插槽与 `renhua learn` 真人亲改对比学习
- [references/polish-workflow.md](references/polish-workflow.md) / [blind-reader-protocol.md](references/blind-reader-protocol.md)：长文三拍盲读精修流
- [references/longform-momentum.md](references/longform-momentum.md) / [book-scale-100k.md](references/book-scale-100k.md)：长章中腹防注水与十万字整书账本
- [exemplars/](exemplars/)：七种物理隔离体裁单选示例（`chat / social / book / seminar / tech / fiction / readaloud`）
- [docs/memory/rp-writing.md](docs/memory/rp-writing.md)：25 个公开改稿与酒馆预设项目核对索引
- [renhua/](renhua/)：纯标准库命令行核心（`≤ 500` 行红线，零第三方依赖）

运行测试：

```bash
python -m unittest discover -s tests -v
```

[MIT License](LICENSE)
