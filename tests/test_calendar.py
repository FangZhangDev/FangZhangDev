"""提示日历的时间范围与短窗口排版回归检查。"""

import unittest
import xml.etree.ElementTree as ET
from datetime import date

import render


class CalendarTests(unittest.TestCase):
    def parse_card(self, calendar, end, theme, window=None):
        summary = {"prompt_calendar": calendar, "prompt_sources": {"codex": 1}}
        return ET.fromstring(render.card_calendar(summary, end, theme, window))

    def test_anniversary_keeps_recent_history(self):
        for theme in render.THEMES:
            root = self.parse_card(
                {"2025-09-30": 10, "2026-09-29": 20, "2026-10-25": 3},
                date(2026, 10, 25), theme,
            )
            heading = next(node.text for node in root.iter() if node.get("class") == "h")
            self.assertIn("23 prompts", heading)
            self.assertIn("2025-10-26", "".join(root.itertext()))
            cells = [node for node in root.iter() if node.tag.endswith("}use")]
            self.assertEqual(len({node.get("x") for node in cells}), 53)

    def test_short_window_footer_has_room(self):
        root = self.parse_card(
            {"2026-10-25": 3}, date(2026, 10, 25), render.LIGHT,
            (date(2026, 10, 25), date(2026, 10, 25)),
        )
        note = next(node for node in root.iter() if node.get("class") == "foot")
        legend = next(node for node in root.iter() if node.text == "Less")
        self.assertGreater(float(legend.get("x")) - float(note.get("x")), 600)

    def test_alignment_days_do_not_add_prompts(self):
        root = self.parse_card(
            {"2026-09-27": 100, "2026-09-30": 2}, date(2026, 10, 1), render.LIGHT,
            (date(2026, 9, 30), date(2026, 10, 1)),
        )
        heading = next(node.text for node in root.iter() if node.get("class") == "h")
        self.assertIn("2 prompts", heading)
        first = next(node for node in root.iter() if node.tag.endswith("}use"))
        self.assertEqual(first.get("fill"), render.ramp_for(render.PRIMARY_RAMP, render.LIGHT)[0])

    def test_leap_year_stays_within_card(self):
        root = self.parse_card({"2024-02-29": 1}, date(2024, 3, 1), render.DARK)
        self.assertIn("2023-03-03", "".join(root.itertext()))
        for node in root.iter():
            if node.tag.endswith("}use"):
                self.assertLessEqual(float(node.get("x")) + render.CELL, render.CARD_WIDTH - 16)


if __name__ == "__main__":
    unittest.main()
