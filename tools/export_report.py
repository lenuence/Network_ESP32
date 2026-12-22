"""Export the Markdown design and results report. Requires reportlab; no board connection."""
from html import escape
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/design-report.md"
TARGET = ROOT / "docs/design-report.pdf"


def export():
    styles = getSampleStyleSheet()
    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 14
    story = []
    for block in SOURCE.read_text(encoding="utf-8").split("\n\n"):
        if block.startswith("- "):
            items = []
            for line in block.splitlines():
                if line.startswith("- "):
                    items.append(line[2:])
                elif items:
                    items[-1] += " " + line.strip()
            for item in items:
                story.append(Paragraph(escape(item).replace("`", ""),
                                       styles["BodyText"], bulletText="-"))
                story.append(Spacer(1, 2 * mm))
            continue
        text = " ".join(block.splitlines()).strip()
        if not text:
            continue
        style = "BodyText"
        if text.startswith("# "):
            style, text = "Title", text[2:]
        elif text.startswith("## "):
            style, text = "Heading2", text[3:]
        text = escape(text).replace("**", "").replace("`", "")
        story.append(Paragraph(text, styles[style]))
        if style == "BodyText":
            story.append(Spacer(1, 3 * mm))

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.drawString(20 * mm, 13 * mm, "Team 16 - design and verification report")
        canvas.drawRightString(A4[0] - 20 * mm, 13 * mm, str(doc.page))
        canvas.restoreState()

    SimpleDocTemplate(str(TARGET), pagesize=A4, rightMargin=20 * mm,
                      leftMargin=20 * mm, topMargin=18 * mm,
                      bottomMargin=23 * mm, title="ESP32 design and results report").build(
                          story, onFirstPage=footer, onLaterPages=footer)
    print(TARGET)


if __name__ == "__main__":
    export()
