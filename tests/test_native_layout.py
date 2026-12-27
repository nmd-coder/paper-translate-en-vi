# /// script
# requires-python = ">=3.10"
# dependencies = ["pymupdf==1.28.2"]
# ///
"""Portable regression for the packaged native renderer on Windows."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf as pdf

RENDERER = (
    Path(__file__).resolve().parents[1]
    / "skills/translate-paper-en-vi/scripts/native_pdf.py"
)


class NativeLayoutTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.source = self.directory / "synthetic.pdf"
        self.output = self.directory / "translated.pdf"
        self.config = self.directory / "plan.json"
        self.protected = [53, 200, 560, 270]
        with pdf.open() as document:
            page = document.new_page(width=612, height=792)
            page.insert_text((54, 100), "Experimental results", fontsize=12)
            page.insert_text((318, 100), "Forecasting", fontsize=11)
            page.draw_rect(pdf.Rect(54, 201, 559, 269), color=(0, 0, 0))
            page.insert_text((507, 251), "0.474", fontsize=9)
            page.insert_text((60, 231), "y = f(x)", fontsize=11)
            page.insert_link(
                {
                    "kind": pdf.LINK_URI,
                    "from": pdf.Rect(54, 88, 180, 102),
                    "uri": "https://example.invalid/reference",
                }
            )
            document.save(self.source)
        with pdf.open(self.source) as document:
            xref = str(document[0].get_links()[0]["xref"])
        self.plan = {
            "sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "pages": {
                "1": [
                    {
                        "box": [54, 87, 290, 110],
                        "erase": [53, 86, 189, 104],
                        "text": "Kết quả thực nghiệm",
                        "style": "bold",
                        "size": 11,
                        "top": True,
                    },
                    {
                        "box": [318, 87, 558, 110],
                        "erase": [317, 86, 390, 104],
                        "text": "Dự báo với x∈A [1, 2]; y·z.",
                        "readable": True,
                    },
                    {
                        "box": [54, 277, 558, 291],
                        "text": "Chú giải của hình",
                        "insert": True,
                    },
                ]
            },
            "protect": {"1": [self.protected]},
            "anchors": {xref: ["Kết quả thực nghiệm", 0]},
        }

    def render(self):
        self.config.write_text(
            json.dumps(self.plan, ensure_ascii=False), encoding="utf8"
        )
        return subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(RENDERER),
                str(self.source),
                str(self.output),
                "--plan",
                str(self.config),
            ],
            capture_output=True,
            encoding="utf8",
            check=False,
        )

    def assert_rejected(self, expected_error):
        result = self.render()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(expected_error, result.stderr)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.output.with_suffix(".html").exists())

    def test_outputs_keep_page_graphics_table_and_link(self):
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        with pdf.open(self.source) as before, pdf.open(self.output) as after:
            page = after[0]
            self.assertEqual(page.rect, before[0].rect)
            self.assertIn("0.474", page.get_text())
            self.assertIn("x∈A", page.get_text())
            opts = {"clip": pdf.Rect(self.protected), "matrix": pdf.Matrix(2, 2)}
            self.assertEqual(
                page.get_pixmap(**opts).digest, before[0].get_pixmap(**opts).digest
            )
            self.assertEqual(
                page.get_links()[0]["uri"], before[0].get_links()[0]["uri"]
            )
            self.assertIn("thực", page.get_textbox(page.get_links()[0]["from"]))
        self.assertIn(
            "data:image/png;base64,",
            self.output.with_suffix(".html").read_text(encoding="utf8"),
        )

    def test_rejects_insert_over_source_content(self):
        self.plan["pages"]["1"][-1]["box"] = [54, 202, 560, 265]
        self.assert_rejected("Insertion box contains source content")

    def test_rejects_overflow(self):
        self.plan["pages"]["1"][0]["box"] = [54, 87, 57, 95]
        self.assert_rejected("overflowing region")

    def test_rejects_wrong_source(self):
        self.plan["sha256"] = "0" * 64
        self.assert_rejected("Plan does not match source")


if __name__ == "__main__":
    unittest.main()
