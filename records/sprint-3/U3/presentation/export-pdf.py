"""Render the fixed slide layout with an embedded font covering Chinese text."""
import os
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


HERE = Path(__file__).parent
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
EMU_PER_POINT = 12700
FONT = "Presentation"
FONT_PATH = os.environ.get(
    "SCONNECT_PDF_FONT", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
)


def color(parent, xpath, fallback):
    el = parent.find(xpath, NS)
    return HexColor("#" + el.get("val")) if el is not None else HexColor(fallback)


def coordinates(properties, height):
    off = properties.find("a:xfrm/a:off", NS)
    ext = properties.find("a:xfrm/a:ext", NS)
    x, y, w, h = (int(v) / EMU_PER_POINT for v in (
        off.get("x"), off.get("y"), ext.get("cx"), ext.get("cy"),
    ))
    return x, height - y - h, w, h


def wrap(value, size, width):
    result = []
    line = ""
    for piece in re.findall(r"[A-Za-z0-9][A-Za-z0-9./%+_-]*|.", value):
        candidate = line + piece
        if line and pdfmetrics.stringWidth(candidate, FONT, size) > width:
            result.append(line.rstrip())
            line = piece.lstrip()
        else:
            line = candidate
    result.append(line.rstrip())
    return result


def draw_text(pdf, body, x, y, w, h, urls):
    entries = []
    for paragraph in body.findall("a:p", NS):
        run = paragraph.find("a:r", NS)
        if run is None:
            continue
        style = run.find("a:rPr", NS)
        value = "".join(t.text or "" for t in paragraph.findall("a:r/a:t", NS))
        size = int(style.get("sz", "1800")) / 100
        props = paragraph.find("a:pPr", NS)
        align = props.get("algn", "l") if props is not None else "l"
        for line in wrap(value, size, w):
            entries.append((line, size, color(style, "a:solidFill/a:srgbClr", "#152C39"),
                            align, style.get("b") == "1"))
        link = style.find("a:hlinkClick", NS)
        if link is not None:
            target = urls.get(link.get("{" + NS["r"] + "}id"))
            if target:
                pdf.linkURL(target, (x, y, x + w, y + h), relative=0)
    if not entries:
        return
    text_height = sum(size * 1.24 for _, size, *_ in entries)
    top = y + h
    if body.find("a:bodyPr", NS).get("anchor") == "ctr":
        top -= (h - text_height) / 2
    assert text_height <= h + 2, f"Text overflows slide frame: {entries[0][0]}"
    for value, size, ink, align, bold in entries:
        length = pdfmetrics.stringWidth(value, FONT, size)
        offset = {"ctr": (w - length) / 2, "r": w - length}.get(align, 0)
        pdf.setFillColor(ink)
        pdf.setStrokeColor(ink)
        pdf.setLineWidth(0.3)
        label = pdf.beginText(x + offset, top - size)
        label.setFont(FONT, size)
        label.setTextRenderMode(2 if bold else 0)
        label.textOut(value)
        pdf.drawText(label)
        top -= size * 1.24


def render(source, destination):
    pdfmetrics.registerFont(TTFont(FONT, FONT_PATH))
    with ZipFile(source) as slides:
        presentation = ET.fromstring(slides.read("ppt/presentation.xml"))
        slide_size = presentation.find("p:sldSz", NS)
        size = tuple(int(slide_size.get(axis)) / EMU_PER_POINT for axis in ("cx", "cy"))
        pdf = canvas.Canvas(str(destination), pagesize=size)
        pdf.setTitle("SConnect 电网仿真与软件测试")
        count = len(presentation.findall("p:sldIdLst/p:sldId", NS))
        for index in range(1, count + 1):
            slide = ET.fromstring(slides.read(f"ppt/slides/slide{index}.xml"))
            rels = ET.fromstring(slides.read(f"ppt/slides/_rels/slide{index}.xml.rels"))
            urls = {rel.get("Id"): rel.get("Target") for rel in rels
                    if rel.get("TargetMode") == "External"}
            for element in slide.findall("p:cSld/p:spTree/*", NS):
                properties = element.find("p:spPr", NS)
                if properties is None:
                    continue
                x, y, w, h = coordinates(properties, size[1])
                body = element.find("p:txBody", NS)
                if body is not None:
                    draw_text(pdf, body, x, y, w, h, urls)
                elif properties.find("a:prstGeom", NS).get("prst") == "line":
                    line = properties.find("a:ln", NS)
                    ink = color(line, "a:solidFill/a:srgbClr", "#CBDDDA")
                    pdf.setStrokeColor(ink)
                    pdf.setLineWidth(int(line.get("w", "12700")) / EMU_PER_POINT)
                    pdf.line(x, y + h, x + w, y)
                    tail = line.find("a:tailEnd", NS)
                    if tail is not None and tail.get("type") == "triangle":
                        tip = pdf.beginPath()
                        tip.moveTo(x + w, y)
                        tip.lineTo(x + w - 7, y + 3)
                        tip.lineTo(x + w - 7, y - 3)
                        tip.close()
                        pdf.setFillColor(ink)
                        pdf.drawPath(tip, stroke=0, fill=1)
                else:
                    pdf.setFillColor(color(properties, "a:solidFill/a:srgbClr", "#EDF4F4"))
                    pdf.rect(x, y, w, h, stroke=0, fill=1)
            pdf.showPage()
        pdf.save()


if __name__ == "__main__":
    render(HERE / "SConnect-课程汇报.pptx", HERE / "SConnect-课程汇报.pdf")
