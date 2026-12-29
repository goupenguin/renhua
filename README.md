# 人话 · renhua (v0.9)

融合 `natural-talk`、`Humanizer-zh v3`、`renwei`、`zh-humanizer-literary`、`qu-ai-wei`、`shuorenhua` 与 `plainspoken-writing` 七大 MIT 开源成熟基底的**跨 Agent 通用中文自然表达技能**、本机私密分体裁真迹库、写改分离与开头抽卡流、逐句一键撤回网页审阅台与十万字整书连续性账本。

> **难读的写法**
> 外科医生的脑容量不是保险箱，记忆褶皱会漏项。2008 年世卫组织在 8 家医院塞进一张 19 项核对表，追踪 7688 例成人非心脏手术。这张纸只是低成本的注意力锚点。结果 30 天内住院死亡率从 1.5% 掉到 0.8%，并发症从 11.0% 降到 7.0%。越简单的规矩，越考验场域里的真敬畏。
>
> **改写后**
> 外科医生技术再熟，一台手术要盯十几个步骤，忙起来也难免漏掉一两项。2008 年，世卫组织在 8 家医院试了一张只有 19 项的手术核对表，一共跟踪了 7688 例成人非心脏手术。表上写的都不是高深技术，无非是划刀前护士当众核一遍抗生素用过没有、主刀医生停下手一起确认病人身份和手术部位。就这么一张纸，让术后 30 天内的住院死亡率从 1.5% 降到了 0.8%，手术并发症从 11.0% 降到了 7.0%。

“成人非心脏手术”的范围不能丢，四个数字也不能变；至于“记忆褶皱”“注意力锚点”和结尾的口号，全拿掉反而更好懂。

[在线逐句撤回审阅与提示词复制](https://goupenguin.github.io/renhua/) · [核心技能](SKILL.md) · [写改分离与开头抽卡流](references/draft-then-clean.md) · [小说叙事专册](references/fiction-narrative.md) · [25 项开源与酒馆方法核对](docs/memory/rp-writing.md)

---

## 怎么选用这些方法

[组合改稿](references/selective-edit.md) 从 [25 个项目](docs/memory/rp-writing.md) 中挑出能互相配合的做法。只用本次任务需要的部分，不靠禁词数量或句长给文章定好坏。下表说明使用范围，实际效果还需要作者试读。

| 模式 | 适用任务 | 怎么用 | 哪些要保留 |
|---|---|---|---|
| 既有稿清理 | 润色、转写稿 | 看前后文，按段选方法，可原样交回 | 有意重复、作者判断、原有事实 |
| 日常直答 | 问答、进度、建议 | 先说最需要的结论 | 尚未弄清的情况和真实分歧 |
| 资料写作 | 书稿、讲课、短帖、复盘 | 对照原始资料，长文可查整书账本 | 数字归属、条件、时间、来源 |
| 小说与对白 | 故事、绘本、剧本、RP | 参考[小说叙事与对白](references/fiction-narrative.md)，区分续写和改稿 | 说话人的习惯、节奏和视角 |
| 诊断与亲改学习 | 挑问题、比较亲改稿 | `renhua learn` 列出实际修改 | 个人偏好留在本地，单次修改不升级为通用规则 |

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

# 1. 本机私密分体裁真迹库（只存你认可或亲改过的真文字，第一棒零禁词放开起草参照）
renhua vault add --register book --source "《融化》第01集" --mold "现场处境" --file snippet.md
renhua vault pick --register book -n 2
renhua vault stats

# 2. 扫描表面套话路标（带前后三句微创定位窗与跨段回声检查）+ 对照原稿核对硬事实
renhua check revised.md --against draft.md --register book --reader-mode

# 3. 对比 AI 初稿与你的亲手改稿，提取真实删改习惯并可选同步入本机真迹库
renhua learn ai_draft.md my_edited.md --vault-register book --out ~/.renhua_local/edits.private.md

# 4. 只核对原稿与改稿的数字、直接引语、代码命令、链接与限定词
renhua diff draft.md revised.md

# 5. 十万字多章书稿连续性账本（锁译名汇率、免重介熟人、封存旧比喻、防开篇撞车）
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
- [references/draft-then-clean.md](references/draft-then-clean.md)：写前补硬货、本机真迹放开起草、双模型 200 字开头抽卡与微创除味流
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
