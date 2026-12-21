import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

from pypdf import PdfReader
import pypdfium2 as pdfium


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "Form 250 Assistant/behaviors/fill-bl250"
spec = importlib.util.spec_from_file_location("fill_form", SKILL / "scripts/fill_form.py")
form = importlib.util.module_from_spec(spec)
spec.loader.exec_module(form)


class FormTests(unittest.TestCase):
    def setUp(self):
        self.data = form.load_json(SKILL / "assets/demo-data.json")
        self.mapping = form.load_json(SKILL / "assets/field-map.json")

    def test_demo_preserves_page_two_and_signature_and_receipt_regions(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "demo.pdf"
            result = form.create_pdf(self.data, target, demo=True)
            self.assertTrue(result["page_2_preserved"])
            self.assertIn("SYNTHETIC DEMO", PdfReader(target).pages[0].extract_text())
            with pdfium.PdfDocument(SKILL / "assets/bl250-original.pdf") as original, pdfium.PdfDocument(target) as filled:
                before = original[0].render(scale=2).to_pil()
                after = filled[0].render(scale=2).to_pil()
                for rect in ((68, 692, 196, 750), (390, 238, 468, 259), (58, 53, 121, 78)):
                    x0, y0, x1, y1 = rect
                    box = (x0 * 2, (792 - y1) * 2, x1 * 2, (792 - y0) * 2)
                    self.assertEqual(before.crop(box).tobytes(), after.crop(box).tobytes())
                self.assertEqual(original[1].render().to_pil().tobytes(), filled[1].render().to_pil().tobytes())
                self.assertNotEqual(before.tobytes(), after.tobytes())
            fonts = PdfReader(target).pages[0]["/Resources"]["/Font"]
            self.assertTrue(any("/FontDescriptor" in font.get_object() and "/FontFile2" in font.get_object()["/FontDescriptor"] for font in fonts.values()))

    def test_missing_and_invalid_values(self):
        cases = (
            ("employer_name", "", "Missing required"),
            ("employee_gender", "unknown", "expected one of"),
            ("accident_date", "2026-02-30", "invalid calendar date"),
            ("accident_time", "25:61", "HH:MM"),
            ("employee_identity", "1234567890", "invalid characters or length"),
            ("employer_phone", "12345678901", "exceeds"),
            ("employee_first_name", "a\u2067b", "control"),
            ("accident_location_type", "other", "accident_location_other"),
        )
        for field, value, error in cases:
            with self.subTest(field=field):
                data = copy.deepcopy(self.data)
                data[field] = value
                with self.assertRaisesRegex(ValueError, error):
                    form.prepare(data, self.mapping)

    def test_overflow_fails_without_creating_output(self):
        self.data["accident_description"] = "תיאור ארוך " * 150
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "must-not-exist.pdf"
            with self.assertRaisesRegex(ValueError, "does not fit"):
                form.create_pdf(self.data, path)
            self.assertFalse(path.exists())

    def test_bidi_preserves_numeric_order_and_reorders_hebrew(self):
        displayed = form.visual("מחסן A מדף 12 בשעה 09:35")
        self.assertIn("09:35", displayed)
        self.assertIn("12", displayed)
        self.assertIn("ןסחמ", displayed)
        self.assertNotIn("53:90", displayed)

    def test_refuses_unsupported_glyphs_and_existing_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "result.pdf"
            path.write_bytes(b"existing")
            with self.assertRaises(FileExistsError):
                form.create_pdf(self.data, path)
            self.assertEqual(path.read_bytes(), b"existing")
            path.unlink()
            self.data["employee_first_name"] = "😀"
            with self.assertRaisesRegex(ValueError, "lacks glyphs"):
                form.create_pdf(self.data, path)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
