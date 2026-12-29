# 人话 · renhua (v0.7)

融合 `Humanizer-zh v3`、`qu-ai-wei`、`shuorenhua` 与 `plainspoken-writing` 四大 MIT 开源成熟基底的中文自然表达技能（Agent Skill）、六体裁物理隔离示例与十万字整书连续性账本。

> **难读的写法**
> 外科医生的脑容量不是保险箱，记忆褶皱会漏项。2008 年世卫组织在 8 家医院塞进一张 19 项核对表，追踪 7688 例成人非心脏手术。这张纸只是低成本的注意力锚点。结果 30 天内住院死亡率从 1.5% 掉到 0.8%，并发症从 11.0% 降到 7.0%。越简单的规矩，越考验场域里的真敬畏。
>
> **改写后**
> 外科医生技术再熟，一台手术要盯十几个步骤，忙起来也难免漏掉一两项。2008 年，世卫组织在 8 家医院试了一张只有 19 项的手术核对表，一共跟踪了 7688 例成人非心脏手术。表上写的都不是高深技术，无非是划刀前护士当众核一遍抗生素用过没有、主刀医生停下手一起确认病人身份和手术部位。就这么一张纸，让术后 30 天内的住院死亡率从 1.5% 降到了 0.8%，手术并发症从 11.0% 降到了 7.0%。

“成人非心脏手术”的范围不能丢，四个数字也不能变；至于“记忆褶皱”“注意力锚点”和结尾的口号，全拿掉反而更好懂。

[在线核对与提示词复制](https://goupenguin.github.io/renhua/) · [核心技能](SKILL.md) · [网页聊天提示词](PROMPT.md) · [评测与防过拟合复盘](docs/evaluation.md)

---

## 为什么在 `v0.7` 直接嫁接四大市场验证开源基底（并把 Grok 踢出中文写稿）

在 `v0.6` 真人实测中，我们验证了两件事：
1. **执笔模型语感决定下限**：`GPT-6.3 Astra` 写的长书纪实段一次就达到了出版级流畅度；而默认路由里的 **Grok** 原生中文语感极差，习惯按英文碎句思维生造词典里没有的双字缩略词（把“原来的牌子”压成“原牌 / 新牌”）、硬凑错位搭配（“菜单瘦一点”）、漏掉先行词搞悬空指代（“可那个号说”）并挂重逻辑路标（“真要改，先调……”）。**因此中文成稿写作与改稿必须锁死旗舰模型（`GPT-6.3 Astra / Claude Opus / Gemini 4 Carbon`），彻底排除 Grok。**
2. **站在成熟开源基底肩膀上，不从零闭门造车**：我们早先自己从零写的“结尾交代一句话适用边界”，反而把模型逼出了药品说明书式的文末防御免责腔（*“不过该结论仅来自……不能直接等同于……”*）。而在经过数万用户检验的 **[op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh) v3**（31 项中文模式）、**[LifelongLazyLearner/qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei)**（搭配漂移与阅读顺序）、**[MrGeDiao/shuorenhua](https://github.com/MrGeDiao/shuorenhua)**（起草防背景穿帮）与 **[taxueseek/plainspoken-writing](https://github.com/taxueseek/plainspoken-writing)**（撤连接词改汉语意合 + 跨模型口癖表）中，这几类病灶早有精确的 `[改写前 / 改写后 / 保留边界]` 处方。

`renhua v0.7` 直接将上述四大 MIT 开源基底的核心规则与 [31 项模式手册](references/market-patterns-31.md) 正式合入（详见 [CREDITS.md](CREDITS.md)），并继续严守 **Python 全包 `≤ 500` 行纯标准库**红线，保留我们独有的三层工程护栏：
- **六体裁真迹物理隔离（`book / seminar / social / chat / tech / readaloud`）**：每次动笔只读匹配的 1 份示例防串味，实验范围自然融进主句，砍净文末防杠免责尾巴。
- **十万字整书连续性账本（`renhua ledger`）**：SQLite 管住多章书稿的译名汇率、已出场人物免重介、比喻封存与开篇切口轮换。
- **确定性硬事实核对器（`renhua check / diff`）**：机械核对数字、直接引语、代码命令、链接与限定词零丢失。

---

## 安装与使用

### 1. 作为 Agent Skill 安装（无需装 Python 也能用）

```powershell
foreach ($root in @("$HOME/.codex/skills/renhua", "$HOME/.gemini/config/skills/renhua", "$HOME/.claude/skills/renhua")) {
    New-Item -ItemType Directory -Path $root -Force | Out-Null
    Copy-Item -LiteralPath "SKILL.md","PROMPT.md","references","exemplars" -Destination $root -Recurse -Force
}
```

普通网页聊天窗口直接打开 [PROMPT.md](PROMPT.md)，按当前文体只复制对应的一段。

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
renhua ledger log data/book.db --ch 4 --title "章标题" --mold "现场处境" \
  --summary "本章核心推进" --file chapters/ch04.md \
  --entity "卡梅勒=英文:Colin Camerer" --metaphor "雨天顶灯熄灭" --term "损失厌恶=禁用:亏损规避"
renhua ledger audit data/book.db --files chapters/ch01.md chapters/ch02.md chapters/ch03.md chapters/ch04.md
```

`--register` 可选 `chat`（沟通与支招）、`book`（非虚构长文与书稿）、`seminar`（论文讲课）、`social`（微博短帖）、`tech`（技术复盘与速查）、`readaloud`（有声朗读）。

---

## 目录一览

- [SKILL.md](SKILL.md)：融合四大 MIT 成熟基底的核心写作与改稿技能（≤3,200 汉字门禁）
- [CREDITS.md](CREDITS.md)：四大开源基底来源说明与 MIT 许可致谢
- [references/market-patterns-31.md](references/market-patterns-31.md)：31 项成熟中文去 AI 味模式与跨模型口癖手册（含改写前/后/保留边界）
- [PROMPT.md](PROMPT.md)：按体裁拆分的网页端即拷即用提示词
- [exemplars/](exemplars/)：六种物理隔离体裁的坏稿 → 自然人话对照（`chat / social / book / seminar / tech / readaloud`）
- [references/polish-workflow.md](references/polish-workflow.md)：防过拟合三拍精修工作流
- [references/blind-reader-protocol.md](references/blind-reader-protocol.md)：目标读者耳朵试读协议
- [references/longform-momentum.md](references/longform-momentum.md)：3,000～5,000 字长章中腹防注水与数字账自洽
- [references/book-scale-100k.md](references/book-scale-100k.md)：10 万字多章书稿连续性账本规范
- [references/negative-patterns.md](references/negative-patterns.md)：常见高级 AI 腔负面标本拆解
- [references/voice-slot.md](references/voice-slot.md)：本机个人口吻插槽与隐私隔离说明
- [renhua/](renhua/)：纯标准库事实核对、表面路标与整书账本包（≤500 行红线）

运行测试：

```bash
python -m unittest discover -s tests -v
```

[MIT License](LICENSE)
