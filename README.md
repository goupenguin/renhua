# 人话 · renhua (v0.1)

把中文写清楚、讲自然的写作技能（Agent Skill）与极简事实核对工具。

> **难读的写法**
> 外科医生的脑容量不是保险箱，记忆褶皱会漏项。2008 年世卫组织在 8 家医院塞进一张 19 项核对表，追踪 7688 例成人非心脏手术。这张纸只是低成本的注意力锚点。结果 30 天内住院死亡率从 1.5% 掉到 0.8%，并发症从 11.0% 降到 7.0%。越简单的规矩，越考验场域里的真敬畏。
>
> **改写后**
> 外科医生技术再熟，一台手术要盯十几个步骤，忙起来也难免漏掉一两项。2008 年，世卫组织在 8 家医院试了一张只有 19 项的手术核对表，一共跟踪了 7688 例成人非心脏手术。表上写的都不是高深技术，无非是划刀前护士当众核一遍抗生素用过没有、主刀医生停下手一起确认病人身份和手术部位。就这么一张纸，让术后 30 天内的住院死亡率从 1.5% 降到了 0.8%，手术并发症从 11.0% 降到了 7.0%。

“成人非心脏手术”的范围不能丢，四个数字也不能变；至于“记忆褶皱”“注意力锚点”和结尾的口号，全拿掉反而更好懂。

[在线核对与提示词复制](https://goupenguin.github.io/renhua/) · [核心技能](SKILL.md) · [网页聊天提示词](PROMPT.md) · [跨模型盲审报告](docs/evaluation.md)

---

## 为什么重做这版 v0.1

很多“去 AI 味”工具靠列禁词表、算四字成语配额、设 88 分及格线，结果逼着模型写出了没有禁用词、却让人每句都要猜主语的**电报哑谜腔**，或者硬造“因果律插座 / 防卫耳机墙”这类假概念。

`renhua v0.1` 只做两件真正管用的事：

1. **薄而准的写作与盲读工作流（[SKILL.md](SKILL.md) / [PROMPT.md](PROMPT.md)）**
   - **日常挡**：普通问答和工作沟通直接给结果、依据和未测边界，零额外耗时。
   - **精修挡**：写重要长文、书稿、推文时，先放开原稿看着事实重讲，再开一个**没看过原稿与提纲的零背景子代理**做闭卷三句复述挑刺（复述错或漏条件，就说明正文省过了头）。
2. **不到 350 行纯标准库的确定性核对器（`renhua` CLI）**
   - 只干程序 100% 稳的机械活：核对改稿前后**数字、百分比、直接引语、代码命令、链接**和**“约 / 可能 / 仅 / 计划 / 尚未”等限定词组**有没有丢，标出常见套话与后台工具词泄漏供人重读。不做脆弱的正则句意猜测，也不拿规则分评判文笔好坏。

---

## 安装与使用

### 1. 作为 Agent Skill 安装（无需装 Python 也能用）

把 `SKILL.md`、`references/` 和 `exemplars/` 复制进对应助手的技能目录即可（支持 Claude Code、Codex、Antigravity、Cursor、OpenClaw 等）：

```powershell
# 示例：安装到 Codex 与 Gemini/Antigravity 技能目录
foreach ($root in @("$HOME/.codex/skills/renhua", "$HOME/.gemini/config/skills/renhua")) {
    New-Item -ItemType Directory -Path $root -Force | Out-Null
    Copy-Item -LiteralPath "SKILL.md","PROMPT.md","references","exemplars" -Destination $root -Recurse -Force
}
```

如果只是在普通网页聊天窗口使用，直接打开 [PROMPT.md](PROMPT.md) 复制对应段落。

### 2. 安装命令行事实核对工具（Python ≥ 3.9，零第三方依赖）

```bash
git clone https://github.com/goupenguin/renhua.git
cd renhua
pip install -e .
renhua --version
```

常用命令：

```bash
# 扫描表面套话路标 + 对照原稿核对数字、引语、代码链接与限定词
renhua check revised.md --against draft.md --register book --reader-mode

# 只对比两份稿子的硬事实变化
renhua diff draft.md revised.md
```

`--register` 可选 `chat`（日常沟通）、`book`（通识长文）、`social`（社媒短文）、`readaloud`（有声朗读）、`tech`（技术说明）。输出 JSON 加 `--json`。

---

## 目录一览

- [SKILL.md](SKILL.md)：核心双挡位写作与改稿技能
- [PROMPT.md](PROMPT.md)：网页端可直接复制的三段短提示词
- [exemplars/](exemplars/)：五种场合的真实高级坏稿 → 自然人话对照
- [references/negative-patterns.md](references/negative-patterns.md)：六类常见高级 AI 腔负面标本拆解
- [references/blind-reader-protocol.md](references/blind-reader-protocol.md)：零背景试读者盲读标准提示词与修稿指南
- [references/voice-slot.md](references/voice-slot.md)：本地个人口吻插槽与隐私隔离说明
- [renhua/](renhua/)：纯标准库事实核对与表面路标扫描包

运行测试：

```bash
python -m unittest discover -s tests -v
```

[MIT License](LICENSE)
