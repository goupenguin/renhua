# 开源基底来源与致谢（Credits & Licenses）

`renhua v0.8+` 的五模式分流架构、31 项中文模式清单、小说叙事 `B1–B9` 规范与真人亲改对比学习工具，直接建立在以下经过大规模社区验证的 **MIT License** 开源项目基底之上，特此致谢原作者与贡献者：

1. **[chengzhi-c/natural-talk](https://github.com/chengzhi-c/natural-talk)**（MIT License, Copyright (c) 2026 Natural Talk Contributors）
   - 嫁接核心：五模式入口分流（清理模式无规则编号逐字不改、日常直答 `D1–D6` 首句直给禁复述题干与禁 `D6`“但这并不意味着”、诊断模式只标编号不改字）、通用规则 `R1–R8`、豁免白名单 `N1–N13` 以及小说叙事去套路规范 `B1–B9`（[references/fiction-narrative.md](references/fiction-narrative.md)）。
2. **[op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)**（MIT License, Copyright (c) 2026 歸藏 & Contributors）与 **[blader/humanizer](https://github.com/blader/humanizer)**（MIT License, v3.0.0，源自维基百科 *Signs of AI Writing*）
   - 嫁接核心：编辑优先级、A–F 共 31 项中文模式分类（[references/market-patterns-31.md](references/market-patterns-31.md)）与 `[改写前 / 改写后 / 保留边界]` 选择性微创原则。
3. **[MAXCUK/renwei](https://github.com/MAXCUK/renwei)**（MIT License, Copyright (c) 2026 mol）
   - 嫁接核心：“AI 初稿 vs 真人亲改稿”并排对比提取真实修改习惯的思路，由本项目以 Python 纯标准库全新实现为 `renhua learn` 命令（[references/voice-slot.md](references/voice-slot.md)）。
4. **[mengke-wang/zh-humanizer-literary](https://github.com/mengke-wang/zh-humanizer-literary)**（MIT License, Copyright (c) 2026 好事引力，出品与方法设计：王梦珂 Mengke｜好事发生 App 开发者｜好事引力创始人）
   - 嫁接核心：改稿前先区分 `内容债`（缺事实、缺案例、缺判断时直接标出需补信息，绝不拿口水话注水）与 `语言债`（套话与连接词过重），宁留清晰判断不写成假客观空泛平衡。
5. **[LifelongLazyLearner/qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei)**（MIT License, Copyright (c) 2026 @LifelongLazyLearner，中文翻译腔参考 yage.ai 及 CCL 2023 / CCL 2025 / ACL Findings 2026 C-ReD 实证线索）
   - 嫁接核心：顺着读者自然疑问推进的阅读顺序重组、名词化动作还原与搭配漂移防线。
6. **[MrGeDiao/shuorenhua](https://github.com/MrGeDiao/shuorenhua)**（MIT License, Copyright (c) 2026 MrGeDiao）
   - 嫁接核心：起草时严禁把受众设定念进正文（防背景穿帮）、多信源出入并列保留与无病灶段落原样保留边界。
7. **[taxueseek/plainspoken-writing](https://github.com/taxueseek/plainspoken-writing)**（MIT License, Copyright (c) 2026 Humanizer 中文版 Contributors）与 **[hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)**（MIT License, Hardik Pandya）
   - 嫁接核心：格赖斯语用减法（撤重连接词改汉语意合、范围融进主句不挂防杠尾巴）、提示词注入隔离与跨模型口癖清单。

### 方法论参考说明（未复制任何非 MIT 源码或预设文本）

本项目在设计 `renhua check` 的跨段整句回声检测与前后三句微创上下文窗时，方法论上参考了酒馆社区对长期多轮对话套话的观察（详见 [docs/memory/rp-writing.md](docs/memory/rp-writing.md) 对 25 个公开项目的许可核对与索引，包括 `SillyTavern-Roleplay-AntiSlop-Manager` 的同条/跨条重复区分思路与 `kyk-prose-cleaner` 青简的前后邻句定位思路），所有检测与命令行逻辑均由本项目使用 Python 标准库独立编写，统一以 [MIT License](LICENSE) 开源分发。
