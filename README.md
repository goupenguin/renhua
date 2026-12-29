# 人话 · renhua (v0.6)

防跨体裁串味、防规则过拟合的中文自然表达技能（Agent Skill）、目标读者耳朵试读工作流与十万字整书连续性账本。

> **难读的写法**
> 外科医生的脑容量不是保险箱，记忆褶皱会漏项。2008 年世卫组织在 8 家医院塞进一张 19 项核对表，追踪 7688 例成人非心脏手术。这张纸只是低成本的注意力锚点。结果 30 天内住院死亡率从 1.5% 掉到 0.8%，并发症从 11.0% 降到 7.0%。越简单的规矩，越考验场域里的真敬畏。
>
> **改写后**
> 外科医生技术再熟，一台手术要盯十几个步骤，忙起来也难免漏掉一两项。2008 年，世卫组织在 8 家医院试了一张只有 19 项的手术核对表，一共跟踪了 7688 例成人非心脏手术。表上写的都不是高深技术，无非是划刀前护士当众核一遍抗生素用过没有、主刀医生停下手一起确认病人身份和手术部位。就这么一张纸，让术后 30 天内的住院死亡率从 1.5% 降到了 0.8%，手术并发症从 11.0% 降到了 7.0%。

“成人非心脏手术”的范围不能丢，四个数字也不能变；至于“记忆褶皱”“注意力锚点”和结尾的口号，全拿掉反而更好懂。

[在线核对与提示词复制](https://goupenguin.github.io/renhua/) · [核心技能](SKILL.md) · [网页聊天提示词](PROMPT.md) · [评测与防过拟合复盘](docs/evaluation.md)

---

## 为什么升级到 `v0.6`：防住“AI 裁判满分、真人看不懂”的第二代过拟合

在 `v0.1 → v0.5` 演进中，我们曾靠跨模型双盲评测刷出过 `24 胜 0 负` 的账面成绩，但真人盲测一眼揪出了**闭环规则叠加与 AI 裁判自嗨**带来的新病灶：为了躲几十条禁令、讨好爱挑刺的机器评委，模型退化出了**缺三秒常识底图就冷甩十几个缩写、25 字超长“……的”英译中定语链、居高临下的知乎顾问腔，以及“四舍五入到十位数”这类活人绝不会写的防杠免责补丁**。

结合 2024～2026 语域分析（Yang & Carpuat 2025）、英译中翻译腔消除（ACL 2025 *Lost in Literalism*）、局部跨度微创修稿（Chakrabarty et al. 2025）与开源社区的“无菌室防退化”经验，`renhua v0.6` 进一步收紧两条硬红线（写进单测门禁：**核心技能 `SKILL.md ≤ 1350` 汉字，Python 全包 `≤ 500` 行纯标准库**），确立四项核心机制：

1. **双旋钮路由 + 六体裁真迹物理隔离（防鸡同鸭讲、防跨文体串味）**
   - **旋钮一（对齐读者底图）**：给大众、学生或跨团队同事看时，前两句先搭清**三秒能看懂的现场或物理死结**（辅以日常体感尺度参照），最后再挂专业术语；给同工种老手看排障手册则省掉比方直列命令。
   - **旋钮二（单体裁隔离加载）**：将非虚构长书（`book`）、科学论文讲课（`seminar`）、微博短帖（`social`）、技术复盘/速查（`tech`）、日常沟通与熟人支招（`chat`）、有声朗读（`readaloud`）拆为 6 份独立标杆，**每次动笔只读匹配的 1 份**，彻底杜绝拿长书笔法写微博、拿顾问口吻聊家常。
2. **先放开写活 + 顺口好句保护锁（告别无菌室翻译腔）**
   - 初稿动笔时不背禁词表；定稿出声念一遍，**凡是一眼能看懂、念着像活人顺嘴说的话一字不改**，只对超长“……的”翻译腔定语、知乎顾问腔/角色穿帮话、防杠补丁词和公文套话做局部微创替换。
3. **目标读者耳朵试读（充裕 Token 花在单篇做深，不搞 AI 评委闭环刷分）**
   - 重要文稿由空白异构子代理扮演**真实目标读者**（如不懂底层内核的隔壁组工程师、第一次翻书的读者），只查“哪儿缺底图没看懂”和“哪句念出声像翻译腔”，严禁算术吹毛求疵（见 [目标读者耳朵试读协议](references/blind-reader-protocol.md) 与 [三拍精修工作流](references/polish-workflow.md)）。
4. **十万字整书连续性账本 + 确定性硬事实锁（`renhua ledger / check`）**
   - SQLite 整书账本管住 10 万字书稿的跨章译名汇率、人物免重介、比喻防撞与开篇轮换；`renhua check` 机械核对原稿数字、引语、代码链接与限定词零丢失（同时允许自然补充日常尺度参照）。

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

- [SKILL.md](SKILL.md)：核心双旋钮路由与两步微创技能（≤1,350 汉字红线）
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
