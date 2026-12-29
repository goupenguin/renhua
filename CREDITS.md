# 开源基底来源与致谢（Credits & Licenses）

`renhua v0.7+` 的中文去套话编辑规则、31 项检查清单与跨模型口癖防线，直接建立在以下经过大规模社区验证的 **MIT License** 开源项目基底之上，特此致谢原作者与贡献者：

1. **[op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)**（MIT License, Copyright (c) 2026 歸藏 & Contributors）与 **[blader/humanizer](https://github.com/blader/humanizer)**（MIT License, v3.0.0，源自维基百科 *Signs of AI Writing*）
   - 嫁接核心：四层编辑优先级、A–F 共 31 项中文模式分类（含“与假想敌辩论 / 免责填充”“生造复合词”“层叠的字”“进行+动词”等）以及 `[改写前 / 改写后 / 保留边界]` 选择性微创原则。
2. **[LifelongLazyLearner/qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei)**（MIT License, Copyright (c) 2026 @LifelongLazyLearner；中文翻译腔参考 yage.ai 及 CCL 2023 / CCL 2025 / ACL Findings 2026 C-ReD 实证线索）
   - 嫁接核心：顺着读者自然疑问推进的阅读顺序重组、名词化动作还原，以及“搭配漂移（防止动作词脱离自然对象硬凑生硬口语）”检查。
3. **[MrGeDiao/shuorenhua](https://github.com/MrGeDiao/shuorenhua)**（MIT License, Copyright (c) 2026 MrGeDiao）
   - 嫁接核心：起草时严禁把受众设定念进正文（防角色背景穿帮）、免责叠甲外壳剥离与无问题段落原样保留边界。
4. **[taxueseek/plainspoken-writing](https://github.com/taxueseek/plainspoken-writing)**（MIT License, Copyright (c) 2026 Humanizer 中文版 Contributors）与 **[hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)**（MIT License, Hardik Pandya）
   - 嫁接核心：格赖斯语用四准则减法（撤掉重逻辑连接词改用汉语自然意合、断言范围融进主句不塞表演式坦诚补丁）、提示词注入隔离以及跨模型口癖清单。

在此基底之上，本项目原创维护纯标准库硬事实防丢核对器（`renhua check / diff`）、十万字书稿跨章连续性 SQLite 账本（`renhua ledger`）及六体裁物理隔离示例库（`exemplars/`），统一以 [MIT License](LICENSE) 开源分发。
