"""Makes the PDF files that students download. The page sends a list of blocks, so every page can use it (static/js/pdf.js)."""
import logging
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fpdf import FPDF
from fpdf.fonts import FontFace

FONTS = Path(__file__).parent / "fonts"                  # DejaVu knows ₹, arrows and maths signs
INDIA = timezone(timedelta(hours=5, minutes=30))
BLUE, INK, GREY = (0, 90, 192), (29, 29, 31), (95, 95, 102)
HEADINGS = {"h1": 17, "h2": 15, "h3": 12, "h4": 11}
MOST_BLOCKS, MOST_LETTERS = 20_000, 1_000_000
logging.getLogger("fontTools").setLevel(logging.ERROR)
logging.getLogger("fpdf").setLevel(logging.ERROR)        # it warns about every sign that the font does not have


class Paper(FPDF):
    def footer(self):
        self.set_y(-13)
        self.set_font("Body", size=8.5)
        self.set_text_color(*GREY)
        self.cell(0, 6, f"PrepGenie AI     Page {self.page_no()} of {{nb}}", align="C")


def read_blocks(blocks):
    """Checks what the browser sent: [[kind, text]] or ["table", [[cell]]]. None if something is wrong."""
    if not isinstance(blocks, list) or not 0 < len(blocks) <= MOST_BLOCKS:
        return None
    clean, letters = [], 0
    for block in blocks:
        if not isinstance(block, list) or len(block) != 2:
            return None
        kind, content = block
        if kind == "table":
            if not isinstance(content, list) or not content or not all(isinstance(row, list) and 0 < len(row) <= 12 and all(isinstance(cell, str) for cell in row) for row in content):
                return None
            wide = max(len(row) for row in content)
            content = [[_plain(cell) for cell in row] + [""] * (wide - len(row)) for row in content]
            letters += sum(len(cell) for row in content for cell in row)
        elif kind in ("p", "li", "pre", *HEADINGS) and isinstance(content, str):
            content = _plain(content)
            letters += len(content)
        else:
            return None
        clean.append((kind, content))
    return clean if letters <= MOST_LETTERS else None


def _plain(text):
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f\ud800-\udfff]", "", text.replace("\t", "    ")).strip("\n ")


def make_pdf(title, blocks):
    pdf = Paper(format="A4")
    pdf.add_font("Body", "", FONTS / "DejaVuSans.ttf")
    pdf.add_font("Body", "B", FONTS / "DejaVuSans-Bold.ttf")
    pdf.add_font("Code", "", FONTS / "DejaVuSansMono.ttf")
    pdf.set_title(title)
    pdf.set_margins(17, 16)
    pdf.set_auto_page_break(True, margin=18)
    pdf.add_page()

    def write(text, size=10, bold=False, colour=INK, font="Body", left=0, **more):
        pdf.set_font(font, "B" if bold else "", size)
        pdf.set_text_color(*colour)
        pdf.set_x(pdf.l_margin + left)
        pdf.multi_cell(pdf.epw - left, size * .53, text, new_x="LMARGIN", new_y="NEXT", align="L", **more)

    write("PrepGenie AI", 9, True, BLUE)
    write(title, 20, True)
    write(f"{datetime.now(INDIA):%d %B %Y}", 9, colour=GREY)
    pdf.ln(3)
    for kind, content in blocks:
        if not content:
            continue
        if kind in HEADINGS:
            if pdf.will_page_break(24):                   # a heading never stands alone at the end of a page
                pdf.add_page()
            pdf.ln(4 if kind in ("h1", "h2") else 2)
            write(content, HEADINGS[kind], True, BLUE if kind in ("h1", "h2") else INK)
            pdf.ln(1)
        elif kind == "li":
            write("•", left=2)
            pdf.set_y(pdf.get_y() - 5.3)
            write(content, left=7)
            pdf.ln(.8)
        elif kind == "pre":
            pdf.set_fill_color(242, 243, 247)
            write(content, 8.5, font="Code", fill=True, padding=2)
            pdf.ln(2)
        elif kind == "table":
            pdf.set_font("Body", "", 9)
            pdf.set_text_color(*INK)
            with pdf.table(line_height=5, padding=1, text_align="LEFT", headings_style=FontFace(emphasis="BOLD", fill_color=(232, 241, 253))) as table:
                for row in content:
                    table.row(row)
            pdf.ln(2)
        else:
            write(content)
            pdf.ln(1.2)
    return bytes(pdf.output())
