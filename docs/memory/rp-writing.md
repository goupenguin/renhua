# 酒馆玩家怎么改掉套话，哪些办法适合中文改稿

2026-12-29 · 公开资料首批整理 · 对照 renhua v0.7，提交 2e8eb5b

建议先试两件事。改稿时把前后文放在一起看，找出读者已经知道、作者还要再讲一次的地方。学个人口吻时，把同一段的初稿和作者亲改稿放在一起看，找出作者留下了哪些本来可以删的句子。

## 一段可单独试用的改稿提示

> 通读这段和它前后的内容。读者读到这里，已经知道什么？如果一句话只是把标题、上段或对方刚说的话再讲一次，试着跳过它。跳过后丢了条件、人物态度、对照关系或说话人的口气，就放回来。写当时的场景，只用当事人那时能知道的事。只改你能说清理由的地方，其余照旧。

这段供选读，未加到默认技能。遇到口述史或访谈，直接引语照录。写研究或事故经过时，后来的判断可以写，交代清楚是谁在什么时候得出的。

## 三篇旧稿试读

以下取自本地评测库的模型旧稿，属于编辑示范。没有核查旧稿中的研究结论或真实事故，也没有让插件自动改写。编号对应 arena_generations.id。

### 书稿 117 ｜ 标题已经说过，正文又预告一次

小标题是“2005 年的复核：这不算铁律”。下面紧跟了这一段。

> 这个故事如果停在这里，会显得过于整齐，整齐到可疑。好在后来有人认真复核过。

试着整段拿掉。标题后直接读下一段的开头。

> 2005 年，普林斯顿大学经济学家亨利·法伯（Henry Farber）用另一批独立的电子计价器样本，重新检验了纽约出租车司机的停工概率……

标题已经交代了复核，下一句交代了谁拿什么复核。“整齐到可疑”是作者的评论。如果作者有意在这里表示怀疑，就留这句，删去最后那句预告也够了。这个判断借鉴了[xujing-rp-prompts](https://github.com/XuJing-team/xujing-rp-prompts/blob/HEAD/dist/sillytavern/xujing-deepseek-v3-static.json#L35-L61)对前文的处理。

### 短帖 143 ｜ 对照组不能省

> 观察员在走廊里悄悄记了数百次医护人员进出，挂原来牌子的那边，洗手的人占比没怎么变，换过牌子的这边，从约 35% 升到了约 39%。

试改

> 观察员在走廊里悄悄记录了医护人员数百次进出。牌子没换的病房，洗手的人占比没怎么变。换了牌子的病房，这个比例从约 35% 升到了约 39%。

“换过牌子的”在原稿同一段出现两次。其中一次交代用品用量，另一次交代洗手比例。第二次仍要说清是哪一组。[SillyTavern-Roleplay-AntiSlop-Manager](https://github.com/ABnerccc/SillyTavern-Roleplay-AntiSlop-Manager/blob/HEAD/analysis.js#L78-L120)把同一条内的重复和跨条重复分开统计，这里借用它的思路。

### 技术复盘 113 ｜ 术语保留，拆开时间顺序

> 故障期间转入异步补偿队列的约 14.6 万笔实时扣款在主库恢复后按限速策略回放，于 22:02 全部消费完毕。

试改

> 故障期间，约 14.6 万笔实时扣款转入异步补偿队列。主库恢复后，系统按限速策略回放这批扣款，到 22:02 全部处理完毕。

全稿里“异步补偿队列”出现 4 次，分布在事故摘要和时间线两处。两个地方可能各自被单独阅读，留下同一个名字有用。[kyk-prose-cleaner](https://github.com/cszgezi-lab/kyk-prose-cleaner/blob/HEAD/README.md#L20-L30)让模型读相邻句再动笔。这里也只改一句，术语照用。

三篇全文替换前后都跑过本地事实对比与读者模式检查。没有新增或遗漏数字，未报引语、限定词或工具名泄漏。检查程序无法代替原始资料核查，也不能确定读者偏好。

## 哪些东西可以接着用

- **值得尝试的现成基底**。[renwei](https://github.com/MAXCUK/renwei/blob/HEAD/skills/renwei-style/SKILL.md#L15-L19)把初稿和人改稿并排比较，[natural-talk](https://github.com/chengzhi-c/natural-talk/blob/HEAD/SKILL.md#L62)区分多轮对话和文章。两者根目录许可均为 MIT，实际复用时保留对应版权和许可声明。只从作者真的改过或明确认可的样本提炼偏好。
- **只参考设计**。[SillyTavern-Roleplay-AntiSlop-Manager](https://github.com/ABnerccc/SillyTavern-Roleplay-AntiSlop-Manager/blob/HEAD/analysis.js#L78-L120)的[人物视角和对白规则](https://github.com/ABnerccc/SillyTavern-Roleplay-AntiSlop-Manager/blob/HEAD/defaults.js#L5-L17)很适合访谈和叙事。写会议记录时，“对方没有回复”不能擅自写成“对方默认同意”。[sillytavern-SloppySeconds](https://github.com/pixelnull/sillytavern-SloppySeconds/blob/HEAD/src/refine.js#L367)可以逐项撤销，方便作者保住喜欢的句子。
- **适合当反例**。[RUBY](https://github.com/xm212617-code/RUBY/blob/HEAD/src/sanitizer.js#L65-L69)只对内部分析结果删掉某些否定转折的前半句。若把这个处理搬到正文，“故障不是出在上传，而是出在保存”就会丢掉已经排除上传的事实。[GrayWill-ST](https://github.com/Komeiji-Shiki/GrayWill-ST/blob/HEAD/README.md#L58-L63)还明确提示几种优化选项最多开一个。
- **怎样判断有没有用**。同一份原料、同一模型、同一篇幅要求，一次只试一种办法。把版本名遮住，让作者选想保留的句子，也可以选原稿。分清“读起来更好”“信息丢了”“没有差别”。这一步还没做。

## 来源索引

17 个酒馆预设、插件及相关工具，另有 8 个中文写作项目。末尾 4 项已在 v0.7 项目库。本次查了公开 GitHub 仓库，没有覆盖私群、付费包、删除的预设或全部分支。链接指向默认分支，短编号是核对时该文件的 Git blob 前缀。许可待核表示没有确认可复用授权。下面记录的是文档或源码描述，未经安装验证。

### 酒馆及相关工具

1. **[SillyTavern-Roleplay-AntiSlop-Manager](https://github.com/ABnerccc/SillyTavern-Roleplay-AntiSlop-Manager/blob/HEAD/analysis.js#L78-L120)** · 许可待核 · `465d40bc`

   按不同回复统计重复，旧回复逐渐减重。默认回看最近 12 条，至少两条出现才算跨轮。 先判断这句话在这里干了什么。对白、引语、术语和用于比较的复现应另看。窗口大小不照搬。

2. **[xujing-rp-prompts](https://github.com/XuJing-team/xujing-rp-prompts/blob/HEAD/dist/sillytavern/xujing-deepseek-v3-static.json#L35-L61)** · MITNC-1.0，含 Claude 限制 · `813da043`

   把历史对照和动作描写分开。Gemini 版也开历史对照，细节密度模块默认关闭。 书稿可查上文已说过什么。非虚构稿不补眼神、动作和声音。只研究方法。

3. **[kyk-prose-cleaner](https://github.com/cszgezi-lab/kyk-prose-cleaner/blob/HEAD/README.md#L20-L30)** · 许可待核 · `66876482`

   把可疑句连同前后各一句交给模型，原则上只改中间一句。 先看够上下文。指代或结论跨段时要扩大阅读范围。保留原件，跳过自动删否定词的处理。

4. **[sillytavern-SloppySeconds](https://github.com/pixelnull/sillytavern-SloppySeconds/blob/HEAD/src/refine.js#L367)** · README 标 MIT，完整许可待核 · `918456ad`

   先定位修改位置，再替换。用户可逐项撤销。 验收最小单位可以是一处改动。遇到相同原句要核对具体位置。

5. **[anti-slop](https://github.com/aika636/anti-slop/blob/HEAD/README.en.md#L23-L34)** · MIT · `02220332`

   列出重复短语、出现位置和频率变化，能忽略误报。 适合参考交互。作者列出的分析语言是俄语和英语，中文分词效果未知。

6. **[GrayWill-ST](https://github.com/Komeiji-Shiki/GrayWill-ST/blob/HEAD/README.md#L58-L63)** · 许可待核 · `cb4c2cdf`

   作者提示多种优化及抗八股选项最多开一个，第 145 行还提到极端写法兼容性差。 收集时都留着，同一次只试一个差异。不要把作者给的备选项全开。

7. **[RUBY](https://github.com/xm212617-code/RUBY/blob/HEAD/src/sanitizer.js#L65-L69)** · 许可待核 · `95df14e1`

   分析结果写入世界书前，对某类否定转折只留后半句。README 明确排除了聊天正文。 不能移到通用正文。排错记录里被排除的原因也是信息。

8. **[Ny-bagu-remover](https://github.com/Naya1-1/Ny-bagu-remover/blob/HEAD/README.md#L5-L15)** · 限制许可，私下改源码也需事先书面授权 · `1d5bd08c`

   近义表达轮换，同一批用完前避免重复。 同一个术语换三种叫法会让读者以为有三件事。仅记方法与来源。

9. **[SillyTavern_Preset_for_Gemini](https://github.com/Yukikaze030/SillyTavern_Preset_for_Gemini/blob/HEAD/Local_31B_SillyTavern_Preset.json#L46-L52)** · README 说明未独立授权 · `30a87532`

   本地版把中文叙事节奏、动作数量和篇幅目标写进预设。 场景写作可以参考，日常答复不设字数或动作配额。

10. **[rewrite](https://github.com/bei-leng/rewrite/blob/HEAD/README.md#L23-L38)** · 许可待核 · `8c03539c`

   把情节初稿与文笔重写分给不同模型。 保留原稿和改稿对照。剧情和台词是否保持要单独核对。

11. **[redpen](https://github.com/dempfi/redpen/blob/HEAD/README.md#L105-L142)** · 扩展 AGPL-3.0，权重 CC BY-NC 4.0 · `8ac33ee9`

   用分类器找疑似套话，支持截句或去尾，文档注明仅限英文。 中文不直接采用。句尾有时是限制条件。模型与扩展分开看许可。

12. **[TavernWeave](https://github.com/LiarMTTT/TavernWeave/blob/HEAD/README.md#L122)** · PolyForm Noncommercial 1.0.0 · `3e602ec5`

   可区分轻度润色、结构改写和深度重写，保护角色设定、数字、宏和变量。 借鉴编辑范围的区分。原件不并入通用发行包。

13. **[maomaomz-release](https://github.com/mzrodyu/maomaomz-release/blob/HEAD/README.md#L136)** · AFPL v9 · `4e54917b`

   把检查对象扩展到开场白、角色卡和世界书。 成稿里反复出现某种语气时，也要回头看示例里是否反复示范了它。

14. **[SillyTavern-Slop-Guard](https://github.com/inathael-58/SillyTavern-Slop-Guard/blob/HEAD/README.md#L45-L59)** · AGPL-3.0 · `0c5d1936`

   支持短语或正则匹配，也能引用捕获组替换。 可借鉴查找方式，不能据此判断作者的语气或决定删句。

15. **[SillyTavern-Self-Check](https://github.com/chenxyeah/SillyTavern-Self-Check/blob/HEAD/README.md#L83)** · MIT · `a4c0e24f`

   把写前检查拆成不同问题，问题可以分别要求依据。 对纪实对话只问和这段有关的问题，例如当事人当时知道什么。

16. **[st-style-manager](https://github.com/Silentforfar/st-style-manager/blob/HEAD/README.md#L11-L15)** · MIT · `ce64529f`

   按所选顺序拼接风格标签。 适合管理备选材料。多个标签可能互相矛盾，选择次序也会影响结果。

17. **[sillytavern-story-preset](https://github.com/ch998244353/sillytavern-story-preset/blob/HEAD/README.md#L5-L12)** · MIT · `6bc61443`

   文风、叙事视角和角色状态分开设置。较早事件可压缩，近期保留原文。 长文查重可留最近几段原文。事实、译名仍查原始记录。

### 中文写作工具

18. **[renwei](https://github.com/MAXCUK/renwei/blob/HEAD/skills/renwei-style/SKILL.md#L15-L19)** · MIT · `a8979a8d`

   把模型初稿和作者亲手改过的同一段并排看，寻找作者的修改习惯。 只把人实际改过的稿当偏好证据。一次改法先留在该体裁，不自动追加全局禁词。

19. **[natural-talk](https://github.com/chengzhi-c/natural-talk/blob/HEAD/SKILL.md#L62)** · MIT · `685eadbd`

   多轮对话直接答新增问题，沿用对方的叫法，避免复述已给过的结论。 对方在纠错、指代不明或要确认原话时，保留必要的复述。

20. **[zh-humanizer-literary](https://github.com/mengke-wang/zh-humanizer-literary/blob/HEAD/skills/zh-humanizer-literary/SKILL.md#L34-L44)** · MIT · `47da2b37`

   区分缺信息和措辞问题，需要增加文采时才调用另一份参考。 把缺材料的地方标出来。不能为了画面感替作者补经历。

21. **[humanize-chinese](https://github.com/swaylq/humanize-chinese/blob/HEAD/scripts/pipeline/guards.py#L23-L37)** · 自定义非商业许可 · `5d40691b`

   分开检查数字、拉丁字母组成的词和段落。 表面都在也可能把对象写反，仍需读原句。

### 项目已有的四个来源

22. **[Humanizer-zh](https://github.com/op7418/Humanizer-zh/blob/HEAD/SKILL.md#L60-L70)** · MIT · `ef07b54d`

   给出该改和应当保留的例子，区分空对比和事实纠错。 沿用项目已有的保留边界。原文目前分 A 至 F 六组，共 31 项。

23. **[qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei/blob/HEAD/SKILL.md#L62-L102)** · MIT · `687dd0c3`

   先找不能丢的意思，再按读者需要的顺序组织信息。 缺掉的前提必须补回，不能只删连接词。

24. **[shuorenhua](https://github.com/MrGeDiao/shuorenhua/blob/HEAD/README.md#L44-L52)** · MIT · `bdaf97e2`

   示例把纪要和表格中不同的交付日期一并列出，保留尚未确认的状态。 两个来源矛盾时先说清各自写了什么，不擅自决定哪个对。

25. **[plainspoken-writing](https://github.com/taxueseek/plainspoken-writing/blob/HEAD/skills/plainspoken-writing/SKILL.md#L16-L22)** · MIT · `dc5ac094`

   先诊断再决定是否需要修改。另有程序检查数字等内容。 段落不通顺的原因可能是材料不全，不能默认归为措辞问题。
