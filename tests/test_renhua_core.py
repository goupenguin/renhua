import tempfile
import unittest
from pathlib import Path

from renhua import __version__, audit_ledger, build_brief, diff_facts, init_ledger, log_chapter, scan_signals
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

    def test_diff_preserves_synonym_hedges_and_catches_dropped_numbers(self):
        src = "据印厂反馈，首批约 300 册仅计划在周六试印，耗时 12.5%。参见 [说明](https://example.com/a) 与 `app.db`。"
        good_rev = "印厂反馈说，周六只打算试印大约 300 册，耗时 12.5%。详见 [文档](https://example.com/a) 里的 `app.db`。"
        self.assertTrue(diff_facts(src, good_rev)["clean"])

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

    def test_signals_exempt_legit_tech_terms_and_flag_slop(self):
        clean_tech = "机器人抓手通过闭环控制调节力度，统计颗粒度精确到 10ms。"
        self.assertEqual(scan_signals(clean_tech, register="tech", reader_mode=True)["signal_count"], 0)

        slop = "值得注意的是，这不仅赋能了全链路，而且让流程变得更加高效。参见 SKILL.md。"
        rep_slop = scan_signals(slop, register="book", reader_mode=True)
        kinds = {s["kind"] for s in rep_slop["signals"]}
        self.assertTrue({"cliche", "not_only_but", "vague_causative", "reader_leak"}.issubset(kinds))
        self.assertTrue(rep_slop["has_reader_leak"])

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
