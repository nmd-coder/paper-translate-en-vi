# /// script
# requires-python = ">=3.10"
# dependencies = ["pymupdf==1.28.2"]
# ///
"""Inspect a text PDF or typeset reviewed translations within PDF coordinates."""

import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

vendor = Path(__file__).resolve().parent / "vendor"
if vendor.is_dir():
    sys.path.insert(0, str(vendor))
import pymupdf as pdf


@lru_cache
def font(style):
    if style == "math":
        return pdf.Font(
            fontfile=str(Path(os.environ["WINDIR"]) / "Fonts" / "cambria.ttc")
        )
    suffix = {"bold": "bd", "italic": "i", "regular": ""}[style]
    return pdf.Font(
        fontfile=str(Path(os.environ["WINDIR"]) / "Fonts" / f"times{suffix}.ttf")
    )


def inspect_document(doc):
    for page in doc:
        for index, block in enumerate(page.get_text("blocks")):
            yield {
                "id": f"{page.number + 1}.{index}",
                "box": list(block[:4]),
                "source": block[4],
            }


def paragraphs(region):
    style = region.get("style", "regular")
    text = region["text"]
    if region.get("readable"):
        # Keep numeric citation groups together without changing their text.
        text = re.sub(
            r"\[\d+(?:,\s*\d+)+\]",
            lambda match: re.sub(r"\s+", "\u00a0", match[0]),
            text,
        )
    for paragraph in text.split("||"):
        words = []
        for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", paragraph):
            face = font(
                "bold"
                if part.startswith("**")
                else "italic"
                if part.startswith("*")
                else style
            )
            for word in re.findall(r"[^ \t\r\n]+", part.strip("*")):
                word_face = (
                    font("italic")
                    if word.strip(".,()") in region.get("italic_words", [])
                    else face
                )
                if any(not word_face.has_glyph(ord(c)) for c in word):
                    word_face = font("math")
                if any(not word_face.has_glyph(ord(c)) for c in word):
                    raise ValueError(f"Missing glyph in {word}")
                words.append((word, word_face, word_face.text_length(word, fontsize=1)))
        if not words:
            raise ValueError("Empty translation")
        yield words


def wrap(parts, width):
    for words in parts:
        line = []
        length = 0
        for item in words:
            if line and length + 0.25 + item[2] > width:
                yield line, length, False
                line = []
                length = 0
            length += item[2] + (0.25 if line else 0)
            line.append(item)
        yield line, length, True


def typeset(writer, region):
    rect = pdf.Rect(region["box"])
    size = region.get("size", 9)
    parts = list(paragraphs(region))
    minimum = region.get("min_size", size * 0.8)
    if not 0 < minimum <= size <= 500:
        raise ValueError("Invalid font size range")
    while size >= minimum - 0.001:
        lines = list(wrap(parts, rect.width / size))
        if (len(lines) - 1) * size * 1.15 + size <= rect.height + 0.15 and all(
            w * size <= rect.width + 0.01 for _, w, _ in lines
        ):
            break
        size = round(size - 0.05, 3)
    else:
        raise ValueError(f"Rewrite or resize overflowing region: {region}")
    leading = min(1.37 * size, (rect.height - size) / max(1, len(lines) - 1))
    y = (
        rect.y0
        + 0.81 * size
        + (
            0
            if region.get("top")
            else max(0, (rect.height - size - leading * (len(lines) - 1)) / 2)
        )
    )
    align = region.get("align", "justify")
    for line, width, last in lines:
        spare = rect.width - width * size
        x = rect.x0 + {"center": 0.5, "right": 1}.get(align, 0) * spare
        extra = spare / max(1, len(line) - 1) if not last and align == "justify" else 0
        maximum_spacing = 0.12 if region.get("readable") else 0.45
        if extra > maximum_spacing * size:
            extra = 0
        for i, (word, face, advance) in enumerate(line):
            writer.append(
                (x, y),
                word + (" " if i < len(line) - 1 else ""),
                font=face,
                fontsize=size,
            )
            x += (advance + 0.25) * size + extra
        y += leading
    return round(size, 2)


def normalized(text):
    glyph_aliases = str.maketrans({"\xad": "-", ";": ";", "ꞏ": "·"})
    return re.sub(r"[\s*|]", "", text.translate(glyph_aliases))


def restore_links(page, original, anchors):
    # Preserve the original actions and named destinations. Move only their hit boxes.
    doc = page.parent
    kind, value, links = original
    if not links:
        return
    if kind == "xref":
        value = doc.xref_object(int(value.split()[0]))
    if not value.startswith("["):
        raise ValueError("Unsupported annotation array")
    raw = page.get_text("rawdict", flags=0)
    chars = [
        c
        for block in raw["blocks"]
        for line in block.get("lines", [])
        for span in line["spans"]
        for c in span["chars"]
        if normalized(c["c"])
    ]
    text = "".join(normalized(c["c"]) for c in chars)
    for xref, body in links.items():
        doc.update_object(xref, body)
        if str(xref) not in anchors:
            continue
        token, occurrence = anchors[str(xref)]
        key = normalized(token)
        positions = list(re.finditer(re.escape(key), text))
        if not key or not 0 <= occurrence < len(positions):
            raise ValueError(f"Missing link anchor {token} #{occurrence}")
        found = positions[occurrence]
        hit = pdf.Rect()
        for char in chars[found.start() : found.end()]:
            hit |= pdf.Rect(char["bbox"])
        if hit.height > 24:
            raise ValueError(f"Anchor spans multiple lines: {token}")
        rect = hit * ~page.transformation_matrix
        doc.xref_set_key(xref, "Rect", "[" + " ".join(map(str, rect)) + "]")
    doc.xref_set_key(page.xref, "Annots", value)


def replace(page, regions, anchors):
    if not regions:
        return []
    if page.rotation or any(a.type[0] == pdf.PDF_ANNOT_REDACT for a in page.annots()):
        raise ValueError("Resolve rotation or pending redactions before editing")
    doc = page.parent
    original = (
        *doc.xref_get_key(page.xref, "Annots"),
        {a["xref"]: doc.xref_object(a["xref"]) for a in page.get_links() if a["xref"]},
    )
    writer = pdf.TextWriter(page.rect)
    sizes = []
    inserted = []
    for item in regions:
        box = pdf.Rect(item.get("erase", item["box"]))
        if (
            not page.rect.contains(box)
            or box.is_empty
            or not page.rect.contains(pdf.Rect(item["box"]))
        ):
            raise ValueError(f"Invalid box: {item}")
        if pdf.Rect(item["box"]).is_empty or not item["text"].strip():
            raise ValueError("Missing text or empty region")
        if item.get("insert"):
            if "erase" in item:
                raise ValueError("Inserted text cannot specify an erase box")
            # Allow localizations next to figures only in genuinely empty space.
            area = page.get_pixmap(clip=box, matrix=pdf.Matrix(2, 2), annots=True)
            if min(area.samples, default=0) < 250:
                raise ValueError(f"Insertion box contains source content: {box}")
            if any(box.intersects(rect) for rect in inserted) or any(
                box.intersects(pdf.Rect(other["box"]))
                for other in regions
                if other is not item and not other.get("insert")
            ):
                raise ValueError(f"Insertion box overlaps a text region: {box}")
            inserted.append(box)
        sizes.append(typeset(writer, item))
        if item.get("insert"):
            continue
        inset = min(2, box.height * 0.24)
        page.add_redact_annot(box + (0, inset, 0, -inset), fill=False, cross_out=False)
    if len(inserted) < len(regions):
        page.apply_redactions(images=0, graphics=0, text=0)
    writer.write_text(page)
    restore_links(page, original, anchors)
    return sizes


def verify(source, result, plan):
    if len(source) != len(result):
        raise ValueError("Page count changed")
    for before, after in zip(source, result):
        if (
            before.rect != after.rect
            or before.mediabox != after.mediabox
            or before.cropbox != after.cropbox
            or before.rotation != after.rotation
        ):
            raise ValueError("Page dimensions changed")

        def destinations(page):
            return [
                (link["kind"], link.get("page"), link.get("uri"), link.get("nameddest"))
                for link in page.get_links()
            ]

        if destinations(before) != destinations(after):
            raise ValueError(f"Links missing on page {before.number + 1}")
        full = normalized(after.get_text())
        for region in plan["pages"].get(str(before.number + 1), []):
            if normalized(region["text"]) not in full:
                raise ValueError(
                    f"Translation missing on page {before.number + 1}: {region['text'][:50]}"
                )
        for box in plan.get("protect", {}).get(str(before.number + 1), []):
            clip = pdf.Rect(box)
            if clip.is_empty or not before.rect.contains(clip):
                raise ValueError("Invalid protected region")

            def pixels(page, clip=clip):
                return page.get_pixmap(
                    clip=clip, matrix=pdf.Matrix(2, 2), annots=False
                ).digest

            if pixels(before) != pixels(after):
                raise ValueError(
                    f"Protected region changed: page {before.number + 1}, {box}"
                )


def write_viewer(html, result):
    # Render pages locally so even browsers without PDF plug-ins can display them.
    with (
        html.open("x", encoding="utf8") as out,
        pdf.open(stream=result, filetype="pdf") as doc,
    ):
        out.write("""<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bản dịch tiếng Việt</title>
<style>
body{margin:0;background:#e6e8ec}
img{width:100%;max-width:1020px;display:block;margin:16px auto;background:white;box-shadow:0 2px 8px #0002}
@media print{body{background:white}img{margin:0;box-shadow:none;break-after:page}img:last-child{break-after:auto}}
</style><body>""")
        for page in doc:
            pix = page.get_pixmap(matrix=pdf.Matrix(2.25, 2.25))
            encoded = base64.b64encode(pix.tobytes("png")).decode("ascii")
            out.write(
                f'<img loading="lazy" alt="Trang {page.number + 1}" src="data:image/png;base64,{encoded}">'
            )
        out.write("</body></html>")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--plan", type=Path)
    args = parser.parse_args()
    target = args.output
    if target.exists():
        raise FileExistsError(target)
    data = args.source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    with pdf.open(stream=data, filetype="pdf") as doc:
        if not args.plan:
            scan = {
                "pages": {
                    str(p.number + 1): {"size": list(p.rect), "rotation": p.rotation}
                    for p in doc
                },
                "links": {
                    str(p.number + 1): [
                        {
                            "xref": a["xref"],
                            "box": list(a["from"]),
                            "name": a.get("nameddest", ""),
                        }
                        for a in p.get_links()
                    ]
                    for p in doc
                },
                "sha256": digest,
                "blocks": list(inspect_document(doc)),
            }
            with target.open("x", encoding="utf8") as stream:
                json.dump(scan, stream, ensure_ascii=False, indent=2)
            return
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        if not any(plan["pages"].values()):
            raise ValueError("Translation plan is empty")
        if (
            digest != plan["sha256"]
            or not plan["pages"]
            or set(plan["pages"]) != {str(i + 1) for i in range(len(doc))}
        ):
            raise ValueError("Plan does not match source")
        html = target.with_suffix(".html")
        if html.exists() or target.suffix.lower() != ".pdf":
            raise ValueError("Choose a fresh PDF and HTML filename")
        if not set(plan.get("protect", {})).issubset(
            {str(i + 1) for i in range(len(doc))}
        ):
            raise ValueError("Invalid protected page")
        for page in doc:
            key = str(page.number + 1)
            sizes = replace(page, plan["pages"].get(key, []), plan.get("anchors", {}))
            print(
                f"Page {key}: {len(sizes)} regions, smallest size {min(sizes, default=0)} pt"
            )
        if plan.get("title"):
            doc.set_metadata({**doc.metadata, "title": plan["title"]})
        doc.subset_fonts()
        result = doc.tobytes(garbage=4, deflate=True)
    with (
        pdf.open(stream=data, filetype="pdf") as source,
        pdf.open(stream=result, filetype="pdf") as output,
    ):
        verify(source, output, plan)
    with tempfile.TemporaryDirectory(dir=target.parent) as temporary:
        staged_pdf = Path(temporary) / "result.pdf"
        staged_html = Path(temporary) / "result.html"
        staged_pdf.write_bytes(result)
        write_viewer(staged_html, result)
        with (
            exclusive_output(target) as out_pdf,
            exclusive_output(html) as out_html,
            staged_pdf.open("rb") as source_pdf,
            staged_html.open("rb") as source_html,
        ):
            shutil.copyfileobj(source_pdf, out_pdf)
            shutil.copyfileobj(source_html, out_html)


@contextmanager
def exclusive_output(path):
    stream = path.open("xb")
    try:
        with stream:
            yield stream
    except BaseException:
        path.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    main()
