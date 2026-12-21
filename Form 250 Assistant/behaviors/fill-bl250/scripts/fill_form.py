"""Offline Hebrew overlay for the exact bundled July 2026 BL/250 template."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata

# These are bundled, unmodified pure-Python dependencies, not runtime downloads.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
from bidi.algorithm import get_display
from pypdf import PdfReader, PdfWriter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent.parent
FONT = "BL250Alef"


def load_json(path):
    with Path(path).open(encoding="utf-8") as handle:
        return json.load(handle)


def visual(text, direction=None):
    if direction is None:
        direction = "R" if any(unicodedata.bidirectional(c) in ("R", "AL") for c in text) else "L"
    return get_display(text, base_dir=direction)


def parse_date(value, field):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value, flags=re.ASCII):
        raise ValueError(f"{field}: expected YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field}: invalid calendar date") from exc


def prepare(data, mapping):
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object")
    allowed = set(mapping["text"]) | set(mapping["characters"]) | set(mapping["checkboxes"])
    unknown = set(data) - allowed
    if unknown:
        raise ValueError("Unknown fields: " + ", ".join(sorted(unknown)))
    missing = [key for key in mapping["required"] if not isinstance(data.get(key), str) or not data[key].strip()]
    if missing:
        raise ValueError("Missing required string fields: " + ", ".join(missing))
    result = {}
    for key, value in data.items():
        if not isinstance(value, str):
            raise ValueError(f"{key}: expected a string")
        value = value.strip()
        if len(value) > 4000:
            raise ValueError(f"{key}: maximum input length is 4000 characters")
        multiline = mapping["text"].get(key, {}).get("multiline", False)
        if any(unicodedata.category(c) in ("Cc", "Cf", "Cs") and not (c == "\n" and multiline) for c in value):
            raise ValueError(f"{key}: unsupported control or bidirectional formatting character")
        if value:
            result[key] = value
    for key, choices in mapping["checkboxes"].items():
        if result.get(key) not in choices:
            raise ValueError(f"{key}: expected one of {', '.join(choices)}")
    for choice, explanation in (("employment_type", "employment_type_other"), ("accident_location_type", "accident_location_other")):
        if result[choice] == "other" and not result.get(explanation):
            raise ValueError(f"{explanation}: required when {choice} is other")
        if result[choice] != "other" and result.get(explanation):
            raise ValueError(f"{explanation}: only valid when {choice} is other")
    for key, spec in mapping["text"].items():
        if key in result and spec.get("date"):
            result[key] = parse_date(result[key], key).strftime("%d/%m/%Y")
    for key, spec in mapping["characters"].items():
        if key not in result:
            continue
        value = result[key]
        if spec.get("date"):
            value = parse_date(value, key).strftime("%d%m%Y")
        elif spec.get("time"):
            if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
                raise ValueError(f"{key}: expected HH:MM in 24-hour time")
            value = value.replace(":", "")
        elif not re.fullmatch(spec["pattern"], value, flags=re.ASCII):
            raise ValueError(f"{key}: invalid characters or length")
        for character in spec.get("strip", ""):
            value = value.replace(character, "")
        if len(value) > len(spec["centers"]):
            raise ValueError(f"{key}: value exceeds the printed character boxes")
        if key in ("employer_phone", "employer_fax") and not 7 <= len(value) <= 10:
            raise ValueError(f"{key}: expected 7-10 digits")
        result[key] = value
    return result


def text_layout(value, spec, field):
    x0, y0, x1, y1 = spec["rect"]
    width, height = x1 - x0, y1 - y0
    maximum = spec.get("size", 9)
    minimum = min(7, maximum)
    for step in range(int((maximum - minimum) * 2) + 1):
        size = maximum - step / 2
        lines = []
        if spec.get("multiline"):
            for paragraph in value.split("\n"):
                current = ""
                for word in paragraph.split():
                    candidate = (current + " " + word).strip()
                    if pdfmetrics.stringWidth(visual(candidate), FONT, size) <= width:
                        current = candidate
                    else:
                        if current:
                            lines.append(current)
                        current = word
                lines.append(current)
        else:
            lines = [value]
        displayed = [visual(line, spec.get("direction")) for line in lines]
        leading = spec.get("leading", size + 2)
        ascent, descent = pdfmetrics.getAscentDescent(FONT, size)
        needed = ascent - descent + (len(lines) - 1) * leading
        if needed <= height and all(pdfmetrics.stringWidth(line, FONT, size) <= width for line in displayed):
            first = y1 - ascent if spec.get("multiline") else y0 + (height - (ascent - descent)) / 2 - descent
            return size, [(x1, first - i * leading, line) for i, line in enumerate(displayed)]
    raise ValueError(f"{field}: text does not fit; shorten it (nothing was truncated)")


def create_pdf(data, output, demo=False):
    mapping = load_json(ROOT / "assets/field-map.json")
    template = ROOT / "assets/bl250-original.pdf"
    font_path = ROOT / "assets/Alef-Regular.ttf"
    for resource in (template, font_path):
        if not resource.is_file():
            raise FileNotFoundError(f"Missing bundled resource: {resource}")
    if hashlib.sha256(template.read_bytes()).hexdigest() != mapping["template_sha256"]:
        raise ValueError("Template fingerprint mismatch; the field map must match the original PDF")
    output = Path(output).expanduser().resolve()
    if output == ROOT or ROOT in output.parents:
        raise ValueError("Output must be outside the read-only skill resource directory")
    if output.suffix.lower() != ".pdf":
        raise ValueError("Output must have a .pdf extension")
    if output.exists():
        raise FileExistsError(f"Output already exists; choose a new path: {output}")
    prepared = prepare(data, mapping)
    font = TTFont(FONT, str(font_path))
    pdfmetrics.registerFont(font)
    for key, value in prepared.items():
        missing = sorted({c for c in visual(value) if not c.isspace() and ord(c) not in font.face.charToGlyph})
        if missing:
            raise ValueError(f"{key}: bundled font lacks glyphs for {missing!r}")
    reader = PdfReader(template)
    if len(reader.pages) != 2 or reader.is_encrypted:
        raise ValueError("Expected the unencrypted two-page original PDF")
    for page in reader.pages:
        if [float(page.mediabox.width), float(page.mediabox.height)] != mapping["page_size"] or page.rotation != 0:
            raise ValueError("Unexpected template geometry or rotation")
    page2 = reader.pages[1].get_contents().get_data()
    # Preflight all text before producing any output file.
    layouts = {key: text_layout(prepared[key], spec, key) for key, spec in mapping["text"].items() if key in prepared}
    overlay_bytes = io.BytesIO()
    pdf = canvas.Canvas(overlay_bytes, pagesize=tuple(mapping["page_size"]))
    pdf.setFillColorRGB(0.03, 0.15, 0.35)
    for size, lines in layouts.values():
        pdf.setFont(FONT, size)
        for x, y, line in lines:
            pdf.drawRightString(x, y, line)
    pdf.setFont(FONT, 10)
    for key, spec in mapping["characters"].items():
        for x, character in zip(spec["centers"], prepared.get(key, "")):
            pdf.drawCentredString(x, spec["baseline"], character)
    pdf.setStrokeColorRGB(0.03, 0.15, 0.35)
    pdf.setLineWidth(1.2)
    for key, choices in mapping["checkboxes"].items():
        x, y = choices[prepared[key]]
        pdf.line(x - 2, y - 2, x + 2, y + 2)
        pdf.line(x - 2, y + 2, x + 2, y - 2)
    if demo:
        pdf.setFillColorRGB(0.7, 0, 0)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(43, 777, "SYNTHETIC DEMO - NOT FOR SUBMISSION")
        pdf.setFont(FONT, 9)
        pdf.drawRightString(565, 777, visual("נתונים פיקטיביים בלבד - לא להגשה"))
    pdf.showPage()
    pdf.save()
    overlay_bytes.seek(0)
    overlay = PdfReader(overlay_bytes)
    writer = PdfWriter()
    writer.append(reader)
    writer.pages[0].merge_page(overlay.pages[0])
    writer.add_metadata({"/Title": "BL/250 - SYNTHETIC DEMO" if demo else "BL/250 - unsigned draft"})
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, suffix=".pdf", delete=False) as handle:
            temporary = Path(handle.name)
            writer.write(handle)
        check = PdfReader(temporary)
        if len(check.pages) != 2 or check.pages[1].get_contents().get_data() != page2:
            raise ValueError("Output verification failed: page count or explanatory page changed")
        if not temporary.stat().st_size:
            raise ValueError("Output verification failed: empty PDF")
        # Same-directory hard link publishes atomically without replacing a file.
        os.link(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return {"success": True, "output": str(output), "pages": 2, "demo": demo, "page_2_preserved": True,
            "signatures": "blank", "font": "embedded Alef", "bidi": "bundled python-bidi 0.4.2"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--data", type=Path, help="UTF-8 JSON with supplied real-draft field values")
    source.add_argument("--demo", action="store_true", help="Use fictional data with a visible demo warning")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = load_json(ROOT / "assets/demo-data.json" if args.demo else args.data)
        print(json.dumps(create_pdf(data, args.output, args.demo), ensure_ascii=False))
    except (ValueError, OSError) as exc:
        print(json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
