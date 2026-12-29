#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从本机用户已认可作品（《融化》24集等）抽取多切口满意真迹，灌入本机私密 ~/.renhua_local/vault.db（绝不入公开Git库）。"""

import re
from pathlib import Path
from renhua import DEFAULT_VAULT, vault_add, vault_stats

ROOT = Path(__file__).resolve().parents[1]
TOKERU_EP_DIR = ROOT.parent / "deepread-studio" / "examples" / "tokeru-daio-paper" / "episodes"

# 《融化》各集代表性切口映射（确保长书抽屉有 ≥12 种不同叙事切口轮换，防单一节奏雷同）
BOOK_EP_MOLDS = [
    ("ep01_singapore_48_hours.md", "封闭现场与尺度折算", 0),
    ("ep02_macau_junket_and_magic_moment.md", "行规暗语与账面陷阱", 0),
    ("ep03_ehime_tyrant_and_elite_shell.md", "家族旧宅与人物反差", 0),
    ("ep04_turnaround_and_black_overtime.md", "一线救火与经营硬仗", 0),
    ("ep05_reign_and_omnipotence_trap.md", "权力顶点与伏笔切入", 0),
    ("ep06_ginza_rolex_and_dopamine.md", "具体器物与折价细节", 0),
    ("ep07_seven_subsidiaries_106_billion.md", "账单明细与时间撞车", 0),
    ("ep08_audit_and_governance_collapse.md", "制度防线与一通电话", 0),
    ("ep09_tokuso_and_hostage_justice.md", "司法交锋与地库现场", 0),
    ("ep11_kitsuregawa_2815_and_pfi_prison.md", "身体体感与编号细节", 0),
    ("ep13_walkerhill_four_days_900_million.md", "复发冲动与四天狂飙", 0),
    ("ep15_hokuetsu_and_uncle_betrayal.md", "商战股权与牌桌换位", 0),
    ("ep19_ikawa_vs_mizuhara.md", "双人镜像与跨案对照", 0),
    ("ep21_selfmedia_books_and_ikawa_juku.md", "下半场转型与现实落差", 0),
]

# 《融化》中用户认可的跨学科/脑科学/法律机制精讲段落（灌入 seminar 讲课抽屉）
SEMINAR_EP_KEYWORDS = [
    ("ep01_singapore_48_hours.md", "支付痛感", "脑科学·支付痛感日常推演"),
    ("ep01_singapore_48_hours.md", "前景理论", "行为经济·亏损区风险偏好反转"),
    ("ep06_ginza_rolex_and_dopamine.md", "多巴胺", "神经科学·奖赏预测误差机制"),
    ("ep08_audit_and_governance_collapse.md", "审计", "公司治理·多层防线同步失灵"),
    ("ep14_satiation_burnout_and_empathy_gap.md", "冷热共情", "心理学·冷热状态共情鸿沟"),
    ("ep16_30_billion_cb_and_corporate_law.md", "可转债", "商法判例·股权稀释攻防拆解"),
    ("ep18_hijacked_brain_and_absorbing_barrier.md", "吸收壁", "概率数学·赌徒破产吸收壁定理"),
    ("ep23_algorithm_slot_machine.md", "变比率", "行为机制·变比率强化时间表"),
]


def _extract_clean_blocks(md_text: str) -> list[str]:
    lines = []
    for raw in md_text.splitlines():
        s = raw.strip()
        if s.startswith((">", "![", "|", "```", "---", "#")):
            lines.append("\n---SPLIT---\n")
        else:
            lines.append(s)
    joined = "\n".join(lines)
    chunks = []
    for sec in joined.split("---SPLIT---"):
        paras = [re.sub(r"\*\*([^*]+)\*\*", r"\1", p.strip()) for p in re.split(r"\n\s*\n", sec) if len(re.findall(r"[\u4e00-\u9fff]", p)) >= 35]
        for i in range(len(paras)):
            combo = "\n\n".join(paras[i : i + 3])
            zh_len = len(re.findall(r"[\u4e00-\u9fff]", combo))
            if 180 <= zh_len <= 460 and not combo.endswith(("：", ":")):
                chunks.append(combo)
    return chunks


def main() -> None:
    added = 0
    if TOKERU_EP_DIR.exists():
        for fname, mold, idx in BOOK_EP_MOLDS:
            fp = TOKERU_EP_DIR / fname
            if fp.exists() and (blocks := _extract_clean_blocks(fp.read_text(encoding="utf-8"))):
                vault_add("book", blocks[min(idx, len(blocks) - 1)], source=f"《融化》{fname[:4]}", mold=mold)
                added += 1
        for fname, kw, mold in SEMINAR_EP_KEYWORDS:
            fp = TOKERU_EP_DIR / fname
            if not fp.exists():
                continue
            matches = [b for b in _extract_clean_blocks(fp.read_text(encoding="utf-8")) if kw in b]
            if matches:
                vault_add("seminar", matches[0], source=f"《融化·机制拆解》{fname[:4]}", mold=mold)
                added += 1

    # 补充其余体裁的干净实测锚点（social / chat / tech / fiction / readaloud）
    CURATED = [
        ("social", "真迹·医院洗手实验帖", "现场改动直起", "2011 年，心理学家亚当·格兰特和霍夫曼在美国一家医院做了个实验。水池边的牌子原本写着“洗干净手，保护你自己免受疾病侵害”，他们只把一部分病房里的“你自己”换成了“你的病人”。\n\n两周下来，换过牌子的病房多用了约 45% 的肥皂和消毒凝胶。观察员在走廊里悄悄记录了医护人员数百次进出。牌子没换的病房，洗手的人占比没怎么变；换了牌子的病房，这个比例从约 35% 升到了约 39%。"),
        ("social", "真迹·手术核对表短帖", "反差事实起手", "外科医生技术再熟，一台手术要盯十几个步骤，忙起来也难免漏掉一两项。2008 年，世卫组织在 8 家医院试了一张只有 19 项的手术核对表，一共跟踪了 7688 例成人非心脏手术。\n\n表上写的都不是高深技术，无非是划刀前护士当众核一遍抗生素用过没有、主刀医生停下手一起确认病人身份和手术部位。就这么一张纸，让术后 30 天内的住院死亡率从 1.5% 降到了 0.8%，手术并发症从 11.0% 降到了 7.0%。"),
        ("social", "真迹·托儿所迟到罚款帖", "价格改写默契", "2000 年，经济学家格尼茨和鲁斯蒂奇尼在以色列海法挑了 10 家托儿所做观察，专门盯下午四点以后才来接孩子的家长。第 5 周起，其中 6 家开始对迟到超过 10 分钟的家长罚款，每名孩子每次罚 10 新谢克尔（当时约合 2.5 美元）。\n\n罚款挂出来以后，这 6 家托儿所平均每周的迟到人次从前 4 周的约 8 次一路翻倍，涨到了近 20 次；另外 4 家没罚款的对照组几乎没变。到第 17 周取消罚款，迟到人数也没再降回去。"),
        ("chat", "真迹·SaaS定价拍板", "首句直给加账本测算", "下个月保留 29 元月付，同时推出 298 元年付，让用户自己选。\n\n你的用户一个月只用两三次，花 29 元把这次月报做完，可能愿意。要他今天就掏 298 元，他得想想明年还用不用得上。愿意付 29 元的人已经是付费客户了，砍掉月付，可能连这笔钱也收不到。\n\n你先查一下过去一年买过月付的人平均付了几个月，再看下个月两种套餐同时摆出来有多少人主动选年付。4000 月活里有多少人愿意持续掏钱，比同行当月收了多少钱更有用。"),
        ("chat", "真迹·技术选型拍板", "结论先行与边界条件", "直接用现有的 PostgreSQL，加一层进程内 30 秒本地内存缓存就够了，不用多维护一套 Redis。内部配置表读多写少、总量不到几千行，本地缓存挡掉 99% 的读请求后主库几乎没压力；只有以后需要跨几十个实例毫秒级同步失效时，再上 Redis 才划算。"),
        ("chat", "真迹·故障进度同步", "根因直报加未测项", "超时原因查出来了：文档超过 40 页又用到没缓存的思源宋体时，去 CDN 拉字体要卡约 12 秒，撞上了网关 15 秒的超时线，跟渲染算力没关系。我打算下午先把常用的 3 款字体打进本地镜像，预计耗时能降 70% 左右；并发超过 20 路时的内存峰值还没测，测完同步你。"),
        ("tech", "真迹·连接池故障复盘", "时间线与排除项并列", "周二晚高峰 21:05，订单导出接口平均响应从 42ms 涨到了 380ms，日志里连续报“连接池等待超时”。排查后发现，新上线的报表脚本没关游标，占满了数据库的 200 个连接（`max_connections=200`）。排查时已排除主库磁盘慢的可能。值班同学在 21:18 杀掉僵死连接并回滚了脚本，接口延迟随即回到 45ms 左右。"),
        ("tech", "真迹·PG子事务锁争用摘要", "先机制常识再挂指标", "11 月 15 日晚高峰（18,500 QPS），核心账单主库（PostgreSQL 15.4）写入与点查延迟从均值 4.2ms 升至 3200ms 以上，结账 API 的 5xx 错误率最高达 41%。头半小时慢查询日志里没有全表扫描，NVMe IOPS 不到上限的 30%，64 核 CPU 内核态占比（`sys`）却冲到 78%。根因是团购单循环开启超 64 个子事务溢出，叠加财务长事务钉住 `xmin`，导致普通点查全部退化到争抢 `SubtransSLRU` 轻量锁。"),
        ("fiction", "真迹·干货铺查账对峙", "账本动作加推进短对白", "周正把总账往回翻了几页，从腊月十七那天起，逐笔又对了一遍。\n\n这家开了八年的南北干货铺向来只收现钱。小到一把瓜子，卖了多少钱，账上都查得着。可进货单上明明写着四十箱香菇，总账里却找不出这笔账来。\n\n“小陈，腊月十七进的那四十箱香菇，怎么没入总账？”\n\n柜台后的学徒小陈低头看着柜面。“掌柜的让我先压着。”\n\n“压了多久？”\n\n“三天。”\n\n周正起身拿了茶几上那本红皮进货单，走到柜台前，摊开来按在小陈跟前。小陈的目光落在他手指底下那行字上。\n\n“货还在后院？”\n\n“昨晚拉走了。”"),
        ("fiction", "公版名家·朱自清《背影》动作重力", "肢体受阻零心理剖析", "他用两手攀着上面，两脚再向上缩；他肥胖的身子向左微倾，显出努力的样子。这时我看见他的背影，我的泪很快地流下来了。我赶紧拭干了泪。怕他看见，也怕别人看见。我再向外看时，他已抱了朱红的橘子往回走了。"),
        ("readaloud", "真迹·睡前故事换人点名", "顺时短句避同音代词", "小松鼠阿栗抱着个小布袋，里面装满了三颗松果。爬到树杈上时，阿栗碰见了喜鹊大婶，大风把鸟窝吹歪了，大婶正忙着修呢。\n\n阿栗想搭把手，帮大婶扶住那根最粗的树枝。谁知爪子一滑，布袋里的松果滚出去两颗，骨碌碌掉进了树洞，袋里只剩下一颗了。好在树洞只有一掌深，喜鹊大婶赶紧飞下去，把两颗松果一颗接一颗叼了上来。"),
    ]
    for reg, src, mold, txt in CURATED:
        vault_add(reg, txt, source=src, mold=mold)
        added += 1

    print(f"✅ 已向本机私密真迹库 {DEFAULT_VAULT} 灌入/更新 {added} 段真迹：")
    for k, v in sorted(vault_stats().items()):
        print(f"  · {k}: {v['count']} 段（{v['molds']} 种不同切口）")


if __name__ == "__main__":
    main()
