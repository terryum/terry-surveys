from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from shared.build_site import build_chapter_html, md_to_html_content


class BuildSiteTests(unittest.TestCase):
    def test_claim_anchor_is_not_rendered(self):
        markdown = """# Chapter

## Evidence

<!-- claim:ch01-c01 -->

        Supported reader-facing prose. <!-- claim:ch01-c02 -->
"""

        rendered = md_to_html_content(markdown, 1, "en")

        self.assertNotIn("claim:ch01-c01", rendered)
        self.assertNotIn("claim:ch01-c02", rendered)
        self.assertNotIn("<p></p>", rendered)
        self.assertIn("<p>Supported reader-facing prose.</p>", rendered)

    def test_references_sidebar_points_to_rendered_section(self):
        meta = {1: {"title": "Chapter", "part": "Part I", "part_num": 1}}
        with TemporaryDirectory() as directory:
            chapter = Path(directory) / "ch01.md"
            for lang, heading in (("ko", "참고문헌"), ("en", "References")):
                for has_references in (True, False):
                    with self.subTest(lang=lang, has_references=has_references):
                        entries = "1. Author (2024). A reference.\n" if has_references else ""
                        chapter.write_text(
                            f"## 1.1 Topic\n\nText.\n\n## {heading}\n\n{entries}", encoding="utf-8",
                        )
                        html = build_chapter_html(1, lang, meta, directory, lang, [1])

                        self.assertIn('data-section="sec-1-1"', html)
                        self.assertEqual(html.count('data-section="sec-references"'), int(has_references))
                        self.assertEqual(html.count('id="sec-references"'), int(has_references))


if __name__ == "__main__":
    unittest.main()
