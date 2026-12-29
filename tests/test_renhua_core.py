import json
import tempfile
import unittest
from pathlib import Path

from renhua import __version__, diff_facts, scan_signals
from renhua.cli import main


class TestRenhuaCore(unittest.TestCase):
    def test_version_matches_pyproject(self):
        pyproject = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'version = "{__version__}"', pyproject)

    def test_diff_preserves_synonym_hedges_and_catches_dropped_numbers(self):
        src = "据印厂反馈，首批约 300 册仅计划在周六试印，耗时 12.5%。参见 [说明](https://example.com/a) 与 `app.db`。"
        good_rev = "印厂反馈说，周六只打算试印大约 300 册，耗时 12.5%。详见 [文档](https://example.com/a) 里的 `app.db`。"
        res_good = diff_facts(src, good_rev)
        self.assertTrue(res_good["clean"], msg=str(res_good))

        bad_rev = "首批 300 册周末就会开印，耗时下降。"
        res_bad = diff_facts(src, bad_rev)
        self.assertTrue(res_bad["hard_alerts"])
        self.assertIn("12.5%", res_bad["dropped_numbers"])
        self.assertIn("app.db", res_bad["dropped_code"])
        self.assertIn("https://example.com/a", res_bad["dropped_links"])
        dropped_groups = {g["group"] for g in res_bad["dropped_hedge_groups"]}
        self.assertEqual(dropped_groups, {"约数估算", "排他限制", "计划未定"})

    def test_diff_does_not_lock_metaphor_measure_words(self):
        # 吸取旧版教训：删掉“一块时间插座”这种烂比喻时，绝不把汉字“一块”当成丢失的计量报错
        src = "他给周末装上了一块时间插座，在晚 8 点关门。"
        rev = "周末改为晚 8 点关门。"
        res = diff_facts(src, rev)
        self.assertTrue(res["clean"], msg=str(res))

    def test_signals_exempt_legit_tech_terms_and_flag_slop(self):
        clean_tech = "机器人抓手通过闭环控制调节力度，统计颗粒度精确到 10ms。"
        rep_clean = scan_signals(clean_tech, register="tech", reader_mode=True)
        self.assertEqual(rep_clean["signal_count"], 0)

        slop = "值得注意的是，这不仅赋能了全链路，而且让流程变得更加高效。参见 SKILL.md。"
        rep_slop = scan_signals(slop, register="book", reader_mode=True)
        kinds = {s["kind"] for s in rep_slop["signals"]}
        self.assertIn("cliche", kinds)
        self.assertIn("not_only_but", kinds)
        self.assertIn("vague_causative", kinds)
        self.assertIn("reader_leak", kinds)
        self.assertTrue(rep_slop["has_reader_leak"])

    def test_cli_check_and_legacy_scan_alias(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "draft.md"
            p.write_text("周三下午 4 点在原会议室开会。", encoding="utf-8")
            self.assertEqual(main(["check", str(p)]), 0)
            self.assertEqual(main(["scan", str(p), "--min-score", "88", "--reader-mode"]), 0)


if __name__ == "__main__":
    unittest.main()
