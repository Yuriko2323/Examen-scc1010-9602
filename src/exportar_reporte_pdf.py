"""Exporta reporte/reporte.md a reporte/reporte.pdf con tablas reales e imágenes incrustadas."""
from pathlib import Path
import re
from xml.sax.saxutils import escape
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image as RLImage, HRFlowable, Preformatted
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reporte" / "reporte.md"
DEST = ROOT / "reporte" / "reporte.pdf"
CONTENT_WIDTH = A4[0] - 76  # Ancho útil en puntos (A4 menos márgenes de 38 pt)


def fmt_inline(text: str) -> str:
    code_spans: list[str] = []

    def save_code(match: re.Match) -> str:
        code_spans.append(f'<font name="Courier" size="8">{escape(match.group(1))}</font>')
        return f"@@CODE{len(code_spans) - 1}@@"

    s = re.sub(r'`([^`]+)`', save_code, text)
    s = escape(s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', s)
    for idx, span in enumerate(code_spans):
        s = s.replace(f"@@CODE{idx}@@", span)
    return s


def build_table(rows_raw: list[str], cell_style: ParagraphStyle, hdr_style: ParagraphStyle) -> Table:
    parsed = []
    for r in rows_raw:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        parsed.append(cells)
    n_cols = max(len(r) for r in parsed)
    for r in parsed:
        while len(r) < n_cols:
            r.append("")

    col_lens = [max(len(r[c]) for r in parsed) + 4 for c in range(n_cols)]
    col_lens = [min(max(length, 8), 45) for length in col_lens]
    total_l = sum(col_lens)
    col_widths = [CONTENT_WIDTH * (length / total_l) for length in col_lens]

    table_data = []
    for r_idx, r in enumerate(parsed):
        st = hdr_style if r_idx == 0 else cell_style
        table_data.append([Paragraph(fmt_inline(c), st) for c in r])

    tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7FA")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tbl


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="SmallBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=9, leading=12.5, spaceAfter=5, alignment=TA_LEFT
    ))
    styles.add(ParagraphStyle(
        name="SubBullet", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=8.8, leading=12, leftIndent=14, spaceAfter=3.5, alignment=TA_LEFT
    ))
    styles.add(ParagraphStyle(
        name="QuoteBody", parent=styles["BodyText"], fontName="Helvetica-Oblique",
        fontSize=8.5, leading=11.5, leftIndent=12, rightIndent=8,
        textColor=colors.HexColor("#334155"), spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="CodeBlock", fontName="Courier", fontSize=7.3, leading=9.5,
        leftIndent=10, textColor=colors.HexColor("#1E293B")
    ))
    styles.add(ParagraphStyle(
        name="CaptionStyle", parent=styles["BodyText"], fontName="Helvetica-Oblique",
        fontSize=8, leading=10.5, alignment=TA_CENTER,
        textColor=colors.HexColor("#475569"), spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name="H1x", parent=styles["Heading1"], fontSize=15, leading=19,
        textColor=colors.HexColor("#1B365D"), spaceBefore=4, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="H2x", parent=styles["Heading2"], fontSize=11.5, leading=15,
        textColor=colors.HexColor("#1F6E6D"), spaceBefore=10, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="H3x", parent=styles["Heading3"], fontSize=10, leading=13,
        textColor=colors.HexColor("#1B365D"), spaceBefore=6, spaceAfter=3
    ))
    cell_style = ParagraphStyle(
        name="TblCell", fontName="Helvetica", fontSize=7.5, leading=9.5, alignment=TA_LEFT
    )
    hdr_style = ParagraphStyle(
        name="TblHdr", fontName="Helvetica-Bold", fontSize=7.5, leading=9.5,
        textColor=colors.white, alignment=TA_LEFT
    )

    story = []
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        raw_line = lines[i].rstrip()
        if not raw_line:
            story.append(Spacer(1, 4))
            i += 1
            continue

        if raw_line.strip() == "---":
            story.append(Spacer(1, 3))
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#CBD5E1")))
            story.append(Spacer(1, 5))
            i += 1
            continue

        # Bloque de código sangrado con 4 espacios
        if raw_line.startswith("    "):
            code_lines = []
            while i < len(lines) and (lines[i].startswith("    ") or not lines[i].strip()):
                if not lines[i].strip() and (i + 1 >= len(lines) or not lines[i + 1].startswith("    ")):
                    break
                code_lines.append(lines[i][4:] if lines[i].startswith("    ") else "")
                i += 1
            story.append(Spacer(1, 3))
            story.append(Preformatted("\n".join(code_lines), styles["CodeBlock"]))
            story.append(Spacer(1, 5))
            continue

        # Imagen Markdown: ![alt](ruta)
        img_match = re.match(r'^!\[(.*?)\]\((.*?)\)$', raw_line.strip())
        if img_match:
            alt_text, rel_path = img_match.group(1), img_match.group(2)
            img_path = (SOURCE.parent / rel_path).resolve()
            if img_path.exists():
                with PILImage.open(img_path) as pil_im:
                    w_px, h_px = pil_im.size
                aspect = h_px / float(w_px)
                draw_w = min(CONTENT_WIDTH * 0.92, 460)
                draw_h = draw_w * aspect
                if draw_h > 330:
                    draw_h = 330
                    draw_w = draw_h / aspect
                story.append(Spacer(1, 4))
                img_obj = RLImage(str(img_path), width=draw_w, height=draw_h)
                img_obj.hAlign = "CENTER"
                story.append(img_obj)
                if alt_text:
                    story.append(Spacer(1, 2))
                    story.append(Paragraph(fmt_inline(alt_text), styles["CaptionStyle"]))
            else:
                story.append(Paragraph(f"<i>[Imagen no encontrada: {escape(rel_path)}]</i>", styles["SmallBody"]))
            i += 1
            continue

        # Tabla Markdown
        if raw_line.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_s = lines[i].strip()
                if not re.match(r'^\|[\s\-:|]+\|$', row_s):
                    tbl_lines.append(row_s)
                i += 1
            if tbl_lines:
                story.append(Spacer(1, 3))
                story.append(build_table(tbl_lines, cell_style, hdr_style))
                story.append(Spacer(1, 6))
            continue

        if raw_line.startswith("# "):
            story.append(Paragraph(fmt_inline(raw_line[2:]), styles["H1x"]))
        elif raw_line.startswith("## "):
            story.append(Paragraph(fmt_inline(raw_line[3:]), styles["H2x"]))
        elif raw_line.startswith("### "):
            story.append(Paragraph(fmt_inline(raw_line[4:]), styles["H3x"]))
        elif raw_line.startswith("> "):
            story.append(Paragraph(fmt_inline(raw_line[2:]), styles["QuoteBody"]))
        elif raw_line.startswith("  - "):
            story.append(Paragraph("◦ " + fmt_inline(raw_line[4:]), styles["SubBullet"]))
        elif raw_line.startswith("- "):
            story.append(Paragraph("• " + fmt_inline(raw_line[2:]), styles["SmallBody"]))
        else:
            story.append(Paragraph(fmt_inline(raw_line), styles["SmallBody"]))
        i += 1

    doc = SimpleDocTemplate(
        str(DEST), pagesize=A4, rightMargin=38, leftMargin=38, topMargin=38, bottomMargin=38
    )
    doc.build(story)
    print(f"PDF generado correctamente: {DEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()