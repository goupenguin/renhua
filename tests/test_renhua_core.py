import tempfile
import unittest
from pathlib import Path

from renhua import __version__, audit_ledger, build_brief, diff_facts, init_ledger, learn_edits, log_chapter, scan_signals, vault_add, vault_pick, vault_stats
from renhua.cli import main

ROOT = Path(__file__).resolve().parents[1]


class TestRenhuaCore(unittest.TestCase):
    def test_version_and_anti_bloat_redlines(self):
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'version = "{__version__}"', pyproject)
        total_py_lines = sum(len(p.read_text(encoding="utf-8").splitlines()) for p in (ROOT / "renhua").glob("*.py"))
        self.assertLessEqual(total_py_lines, 500, f"renhua/*.py exceeded 500-line redline: {total_py_lines}")
        skill_rep = scan_signals((ROOT / "SKILL.md").read_text(encoding="utf-8"), register="tech")
        self.assertLessEqual(skill_rep["zh_chars"], 3200, f"SKILL.md exceeded 3200 zh chars: {skill_rep['zh_chars']}")
        self.assertEqual(skill_rep["signal_count"], 0)
        self.assertEqual(scan_signals("先看极端情况，再命名机制。", register="seminar")["register"], "seminar")
        self.assertEqual(scan_signals("他把碗扣在桌上，转身出了门。", register="fiction")["register"], "fiction")

    def test_diff_preserves_synonym_hedges_and_catches_dropped_numbers(self):
        src = "据印厂反馈，首批约 300 册仅计划在周六试印，耗时 12.5%。参见 [说明](https://example.com/a) 与 `app.db`。"
        good_rev = "印厂反馈说，周六只打算试印大约 300 册，耗时 12.5%。详见 [文档](https://example.com/a) 里的 `app.db`。"
        self.assertTrue(diff_facts(src, good_rev)["clean"])
        self.assertTrue(diff_facts("这不仅影响了后台对账，而且拖慢了导出。", "后台对账和导出都受到了影响。")["clean"])

        bad_rev = "首批 300 册周末就会开印，耗时下降。"
        res_bad = diff_facts(src, bad_rev)
        self.assertTrue(res_bad["hard_alerts"])
        self.assertIn("12.5%", res_bad["dropped_numbers"])
        self.assertIn("app.db", res_bad["dropped_code"])
        self.assertIn("https://example.com/a", res_bad["dropped_links"])
        self.assertEqual({g["group"] for g in res_bad["dropped_hedge_groups"]}, {"约数估算", "排他限制", "计划未定"})

    def test_diff_does_not_lock_metaphor_measure_words_and_allows_scale_anchors(self):
        src = "他给周末装上了一块时间插座，在晚 8 点关门，亏损 1200 万美元。"
        rev = "周末改为晚 8 点关门，亏损 1200 万美元（相当于当地约 240 名普通职员干一年）。"
        res = diff_facts(src, rev)
        self.assertTrue(res["clean"])
        self.assertIn("240", res["added_numbers"])

    def test_signals_exempt_legit_tech_terms_and_flag_slop_with_surgical_window(self):
        clean_tech = "机器人抓手通过闭环控制调节力度，接口保持幂等与解耦，统计颗粒度精确到 10ms。"
        self.assertEqual(scan_signals(clean_tech, register="tech", reader_mode=True)["signal_count"], 0)

        slop = "前一句保持不动。值得注意的是，一句话总结：这不仅赋能了全链路，而且让流程变得更加高效，但这并不意味着可以跳过回归。后一句也保持不动。参见 SKILL.md。"
        rep_slop = scan_signals(slop, register="book", reader_mode=True)
        kinds = {s["kind"] for s in rep_slop["signals"]}
        self.assertTrue({"cliche", "colon_lead", "not_only_but", "vague_causative", "unasked_disclaimer", "reader_leak"}.issubset(kinds))
        self.assertTrue(rep_slop["has_reader_leak"])
        win = next(s["window"] for s in rep_slop["signals"] if s["kind"] == "colon_lead")
        self.assertIn("前一句保持不动。【值得注意的是", win)
        self.assertIn("】后一句也保持不动。", win)

    def test_fiction_register_isolation_and_cross_paragraph_echo(self):
        med_lecture = "强光照射视网膜时，正常受试者会出现双侧瞳孔收缩反射。"
        self.assertEqual(scan_signals(med_lecture, register="seminar")["signal_count"], 0)

        bad_fiction = (
            "他瞳孔猛地收缩，像受惊的小兽，沉声道：“别动。”当晚码头上的探照灯扫过潮湿的集装箱顶盖，远处传来两声闷响。\n\n"
            "他倒吸一口凉气，空气仿佛凝固了。\n\n"
            "他感到深深的无力感。当晚码头上的探照灯扫过潮湿的集装箱顶盖，远处传来两声闷响。"
        )
        rep = scan_signals(bad_fiction, register="fiction")
        kinds = {s["kind"] for s in rep["signals"]}
        self.assertTrue({"fiction_cliche", "animal_simile", "opener_repeat", "cross_para_echo"}.issubset(kinds))

    def test_context_keeps_dialogue_and_parallel_records_separate(self):
        quote = "“再说一遍。雨停以前，咱们谁都不能把这盏灯从门口的石头上拿下来。”"
        records = "记录甲组开始时间。\n\n记录乙组开始时间。\n\n记录丙组开始时间。"
        refrain = "我在岸上等。\n\n我在桥上等。\n\n我在车站等。"
        for reg in ("book", "fiction", "readaloud"):
            report = scan_signals(quote + "\n\n隔了几天。\n\n" + quote, reg)
            self.assertNotIn("cross_para_echo", {s["kind"] for s in report["signals"]})
        for reg in ("tech", "chat", "seminar", "social", "book"):
            self.assertNotIn("opener_repeat", {s["kind"] for s in scan_signals(records, reg)["signals"]})
        self.assertIn("opener_repeat", {s["kind"] for s in scan_signals(refrain, "fiction")["signals"]})

    def test_learn_edits_and_cli_learn(self):
        draft = "好问题！让我们先看看背景。超时是因为拉取思源宋体卡了 12 秒。他感到一阵心酸。"
        edited = "超时是因为拉取思源宋体卡了 12 秒，直接撞上了 15 秒超时线。他把烟掐了，又点了一根。"
        res = learn_edits(draft, edited)
        self.assertEqual(res["deleted_count"], 2)
        self.assertEqual(res["replaced_count"], 2)
        pairs = {(e["before"], e["after"]) for e in res["edits"] if e["op"] == "replace"}
        self.assertIn(("他感到一阵心酸。", "他把烟掐了，又点了一根。"), pairs)
        with tempfile.TemporaryDirectory() as td:
            d_p, e_p, o_p = Path(td) / "draft.md", Path(td) / "edited.md", Path(td) / "learned.md"
            d_p.write_text(draft, encoding="utf-8")
            e_p.write_text(edited, encoding="utf-8")
            self.assertEqual(main(["learn", str(d_p), str(e_p), "--out", str(o_p)]), 0)
            self.assertIn("他把烟掐了，又点了一根。", o_p.read_text(encoding="utf-8"))

    def test_local_vault_register_isolation_and_diverse_mold_pick(self):
        with tempfile.TemporaryDirectory() as td:
            vdb = Path(td) / "vault.db"
            vault_add("book", "房间里没有窗户，也没有挂钟。桌上的筹码刚好二十亿日元。", "融化01", "现场处境", vdb)
            vault_add("book", "翻开调查报告第七页，二十六笔借款的日期排成一列。", "融化07", "账单切入", vdb)
            vault_add("social", "水池边只换了三个字，两周多用了四成半洗手液。", "洗手帖", "反差起手", vdb)
            self.assertEqual(vault_stats(vdb)["book"], {"count": 2, "molds": 2})
            picked = vault_pick("book", n=2, seed=7, db_path=vdb)
            self.assertEqual(len(picked), 2)
            self.assertEqual({p["mold"] for p in picked}, {"现场处境", "账单切入"})
            self.assertTrue(all(p["register"] == "book" for p in picked))
            self.assertEqual(main(["vault", "pick", "--register", "book", "-n", "1", "--db", str(vdb)]), 0)

    def test_cli_check_and_legacy_scan_alias(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "draft.md"
            p.write_text("周三下午 4 点在原会议室开会。", encoding="utf-8")
            self.assertEqual(main(["check", str(p)]), 0)
            self.assertEqual(main(["scan", str(p), "--min-score", "88", "--reader-mode"]), 0)

    def test_book_ledger_brief_and_cross_chapter_audit(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "book.db"
            ch1 = Path(td) / "ch01.md"
            ch2_bad = Path(td) / "ch02.md"
            ch1.write_text("# 第一章\n\n一张褪色的收据压在抽屉底。塞勒（Richard Thaler）管这叫心理账户，像聚光灯一样。", encoding="utf-8")
            ch2_bad.write_text("# 第二章\n\n另一张账单摆上桌。塞勒（Richard Thaler）发现亏损规避就像聚光灯。", encoding="utf-8")
            self.assertEqual(main(["ledger", "init", str(db), "--title", "测试书稿"]), 0)
            self.assertEqual(main([
                "ledger", "log", str(db), "--ch", "1", "--title", "账本", "--mold", "器物切入",
                "--summary", "提出心理账户", "--file", str(ch1),
                "--entity", "塞勒=英文:Richard Thaler", "--metaphor", "聚光灯", "--term", "损失厌恶=禁用:亏损规避",
            ]), 0)
            brief = build_brief(db, 2)
            self.assertIn("塞勒（第 1 章已出场）", brief)
            self.assertIn("聚光灯（第 1 章已用）", brief)
            log_chapter(db, 2, "续章", "测试撞车", "器物切入", ch2_bad.read_text(encoding="utf-8"))
            rep = audit_ledger(db, {1: ch1.read_text(encoding="utf-8"), 2: ch2_bad.read_text(encoding="utf-8")})
            self.assertFalse(rep["clean"])
            joined = "\n".join(rep["issues"])
            self.assertIn("开篇同模", joined)
            self.assertIn("聚光灯", joined)
            self.assertIn("Richard Thaler", joined)
            self.assertIn("亏损规避", joined)


if __name__ == "__main__":
    unittest.main()
