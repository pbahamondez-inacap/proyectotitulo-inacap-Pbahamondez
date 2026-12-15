"""Generador de manuales DOCX/PDF para el SGSI.

Contiene un constructor de documentos con la identidad visual del Hospital Clínico
Félix Bulnes Cerda y utilidades para calcular el índice con números de página.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x00, 0x00, 0x98)
CRIMSON = RGBColor(0xE8, 0x0B, 0x46)
INK = RGBColor(0x26, 0x26, 0x26)
MUTED = RGBColor(0x5B, 0x61, 0x6B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = "D9DDE3"
NODE = Path(
    "/Applications/DeepSeek Harness.app/Contents/Resources/runtime/primary-runtime/dependencies/node/bin/node"
)
CLI = Path(
    "/Applications/DeepSeek Harness.app/Contents/Resources/app.asar.unpacked/dsh/"
    "node_modules/@deepseek-ai/libreoffice-kit/lib/cli.js"
)


def _rgb(hex_value: str) -> RGBColor:
    value = hex_value.lstrip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def _shade_paragraph(paragraph, fill: str) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def _shade_cell(cell, fill: str) -> None:
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def _cell_margins(table, top: int = 50, start: int = 90, bottom: int = 50, end: int = 90) -> None:
    tblpr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tblpr.append(mar)


def _table_borders(table, color: str = LINE, size: int = 4) -> None:
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(size))
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)
        borders.append(node)
    tblpr.append(borders)


def _no_borders(table) -> None:
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "nil")
        borders.append(node)
    tblpr.append(borders)


def _fixed_layout(table, widths_cm: list[float]) -> None:
    tblpr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)
    width = OxmlElement("w:tblW")
    width.set(qn("w:w"), str(int(sum(widths_cm) / 2.54 * 1440)))
    width.set(qn("w:type"), "dxa")
    tblpr.append(width)
    table.autofit = False
    for index, width in enumerate(widths_cm):
        table.columns[index].width = Cm(width)
    for row in table.rows:
        for index, cell in enumerate(row.cells):
            cell.width = Cm(widths_cm[index])


def _row_props(row, height_cm: float | None = None, header: bool = False) -> None:
    trpr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trpr.append(cant)
    if header:
        repeat = OxmlElement("w:tblHeader")
        repeat.set(qn("w:val"), "true")
        trpr.append(repeat)
    if height_cm:
        h = OxmlElement("w:trHeight")
        h.set(qn("w:val"), str(int(height_cm * 567)))
        h.set(qn("w:hRule"), "atLeast")
        trpr.append(h)


def _pPr_border(ppr, edge: str, color: str, size: int = 8, space: int = 4) -> None:
    pbdr = ppr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        ppr.append(pbdr)
    node = OxmlElement(f"w:{edge}")
    node.set(qn("w:val"), "single")
    node.set(qn("w:sz"), str(size))
    node.set(qn("w:space"), str(space))
    node.set(qn("w:color"), color)
    pbdr.append(node)


def _paragraph_border(paragraph, edge: str, color: str, size: int = 8, space: int = 4) -> None:
    _pPr_border(paragraph._p.get_or_add_pPr(), edge, color, size, space)


def _letter_spacing(run, twips: int) -> None:
    rpr = run._r.get_or_add_rPr()
    spacing = OxmlElement("w:spacing")
    spacing.set(qn("w:val"), str(twips))
    rpr.append(spacing)


def _add_field(paragraph, instruction: str, size: float = 8.5, color: RGBColor = MUTED) -> None:
    def field_run(kind: str, text: str | None = None) -> None:
        run = paragraph.add_run()
        run.font.size = Pt(size)
        run.font.color.rgb = color
        run.font.name = "Calibri"
        if kind == "instr":
            node = OxmlElement("w:instrText")
            node.set(qn("xml:space"), "preserve")
            node.text = text or ""
        else:
            node = OxmlElement("w:fldChar")
            node.set(qn("w:fldCharType"), kind)
        run._r.append(node)

    field_run("begin")
    field_run("instr", instruction)
    field_run("separate")
    paragraph.add_run("1")
    field_run("end")


_RICH_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")


def _rich(paragraph, text: str, size: float | None = None, color: RGBColor | None = None,
          bold: bool = False, italic: bool = False) -> None:
    """Agrega texto con soporte para **negrita** y `código`."""
    lines = str(text).split("\n")
    for line_index, line in enumerate(lines):
        if line_index:
            paragraph.add_run().add_break()
        for token in _RICH_RE.split(line):
            if not token:
                continue
            run = paragraph.add_run()
            if token.startswith("**") and token.endswith("**"):
                run.text = token[2:-2]
                run.bold = True
            elif token.startswith("`") and token.endswith("`"):
                run.text = token[1:-1]
                run.font.name = "Consolas"
                run.font.size = Pt((size or 10.5) - 1.2)
                run.font.color.rgb = NAVY
            else:
                run.text = token
            if size:
                run.font.size = Pt(size)
            if color:
                run.font.color.rgb = color
            if bold:
                run.bold = True
            if italic:
                run.italic = True


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\u00a0", " ")).strip()


class ManualBuilder:
    """Construye un manual con portada, control documental, índice y contenido."""

    def __init__(self, path: Path, document_title: str, short_title: str, version: str,
                 date_label: str, logo_path: Path):
        self.path = Path(path)
        self.document_title = document_title
        self.short_title = short_title
        self.version = version
        self.date_label = date_label
        self.logo_path = Path(logo_path)
        self.doc = Document()
        self.headings: list[tuple[int, str]] = []
        self._counters = [0, 0, 0]
        self._figures = 0
        self._tables = 0
        self._toc_marker = None
        self._setup_page()
        self._setup_styles()
        self._setup_header_footer()
        self._configure_metadata()

    # ------------------------------------------------------------------ setup
    def _setup_page(self) -> None:
        section = self.doc.sections[0]
        section.page_width = Cm(21)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)
        section.header_distance = Cm(0.9)
        section.footer_distance = Cm(0.9)
        section.different_first_page_header_footer = True

    def _setup_styles(self) -> None:
        styles = self.doc.styles
        normal = styles["Normal"]
        normal.font.name = "Calibri"
        normal.font.size = Pt(10.5)
        normal.font.color.rgb = INK
        normal.paragraph_format.space_after = Pt(6)
        normal.paragraph_format.line_spacing = 1.13
        rpr = normal.element.get_or_add_rPr()
        lang = OxmlElement("w:lang")
        lang.set(qn("w:val"), "es-CL")
        rpr.append(lang)

        heading1 = styles["Heading 1"]
        heading1.font.name = "Calibri"
        heading1.font.size = Pt(19)
        heading1.font.bold = True
        heading1.font.color.rgb = NAVY
        heading1.paragraph_format.page_break_before = False
        heading1.paragraph_format.space_before = Pt(24)
        heading1.paragraph_format.space_after = Pt(12)
        heading1.paragraph_format.keep_with_next = True
        _pPr_border(heading1.element.get_or_add_pPr(), "bottom", "000098", 8, 6)

        heading2 = styles["Heading 2"]
        heading2.font.name = "Calibri"
        heading2.font.size = Pt(13)
        heading2.font.bold = True
        heading2.font.color.rgb = CRIMSON
        heading2.paragraph_format.space_before = Pt(14)
        heading2.paragraph_format.space_after = Pt(5)
        heading2.paragraph_format.keep_with_next = True

        heading3 = styles["Heading 3"]
        heading3.font.name = "Calibri"
        heading3.font.size = Pt(11)
        heading3.font.bold = True
        heading3.font.color.rgb = NAVY
        heading3.paragraph_format.space_before = Pt(10)
        heading3.paragraph_format.space_after = Pt(3)
        heading3.paragraph_format.keep_with_next = True

        for name in ("List Bullet", "List Number"):
            style = styles[name]
            style.font.name = "Calibri"
            style.font.size = Pt(10.5)
            style.paragraph_format.space_after = Pt(3)
            style.paragraph_format.line_spacing = 1.1

        caption = styles.add_style("SGSI Caption", 1)
        caption.base_style = styles["Normal"]
        caption.font.name = "Calibri"
        caption.font.size = Pt(8.5)
        caption.font.italic = True
        caption.font.color.rgb = MUTED
        caption.paragraph_format.space_before = Pt(2)
        caption.paragraph_format.space_after = Pt(10)

        front = styles.add_style("SGSI Front Heading", 1)
        front.base_style = styles["Normal"]
        front.font.name = "Calibri"
        front.font.size = Pt(16)
        front.font.bold = True
        front.font.color.rgb = NAVY
        front.paragraph_format.space_before = Pt(0)
        front.paragraph_format.space_after = Pt(10)
        front.paragraph_format.keep_with_next = True

    def _setup_header_footer(self) -> None:
        for style_name in ("Header", "Footer"):
            self.doc.styles[style_name].paragraph_format.tab_stops.clear_all()
        section = self.doc.sections[0]
        header = section.header
        paragraph = header.paragraphs[0]
        paragraph.text = ""
        paragraph.paragraph_format.space_after = Pt(2)
        paragraph.paragraph_format.tab_stops.clear_all()
        paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(16.5), WD_TAB_ALIGNMENT.RIGHT)
        run = paragraph.add_run(f"{self.short_title}")
        run.font.size = Pt(8)
        run.font.color.rgb = NAVY
        run.bold = True
        run = paragraph.add_run("\tHospital Clínico Félix Bulnes Cerda")
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED
        _paragraph_border(paragraph, "bottom", LINE, 6, 4)

        footer = section.footer
        paragraph = footer.paragraphs[0]
        paragraph.text = ""
        paragraph.paragraph_format.tab_stops.clear_all()
        paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(16.5), WD_TAB_ALIGNMENT.RIGHT)
        run = paragraph.add_run(f"Documento interno · Versión {self.version} · {self.date_label}")
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED
        run = paragraph.add_run("\tPágina ")
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED
        _add_field(paragraph, " PAGE ")
        run = paragraph.add_run(" de ")
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED
        _add_field(paragraph, " NUMPAGES ")

    def _configure_metadata(self) -> None:
        props = self.doc.core_properties
        props.title = self.document_title
        props.subject = "Sistema de Gestión de Seguridad de la Información — Hospital Clínico Félix Bulnes Cerda"
        props.author = "Priscila Bahamondez"
        props.category = "Documentación de proyecto"
        props.comments = f"{self.short_title} · Versión {self.version}"
        props.language = "es-CL"
        settings = self.doc.settings.element
        update = OxmlElement("w:updateFields")
        update.set(qn("w:val"), "true")
        settings.append(update)

    # ------------------------------------------------------------------ portada
    def _band(self, fill: str, height_pt: float) -> None:
        paragraph = self.doc.add_paragraph()
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = Pt(height_pt)
        run = paragraph.add_run(" ")
        run.font.size = Pt(1)
        _shade_paragraph(paragraph, fill)

    def cover(self, organization: str, title: str, subtitle: str, meta: list[tuple[str, str]],
              confidentiality: str) -> None:
        self._band("000098", 13)
        self._band("E80B46", 4)

        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(26)

        logo = self.doc.add_paragraph()
        logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        logo.paragraph_format.space_after = Pt(6)
        logo.add_run().add_picture(str(self.logo_path), width=Cm(6.2))

        org = self.doc.add_paragraph()
        org.alignment = WD_ALIGN_PARAGRAPH.CENTER
        org.paragraph_format.space_after = Pt(2)
        run = org.add_run(organization.upper())
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = NAVY
        run.font.name = "Calibri"
        _letter_spacing(run, 50)

        rule = self.doc.add_paragraph()
        rule.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rule.paragraph_format.space_before = Pt(4)
        rule.paragraph_format.space_after = Pt(34)
        _paragraph_border(rule, "bottom", "E80B46", 12, 1)

        heading = self.doc.add_paragraph()
        heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
        heading.paragraph_format.space_after = Pt(8)
        heading.paragraph_format.line_spacing = 1.0
        run = heading.add_run(title)
        run.bold = True
        run.font.size = Pt(31)
        run.font.color.rgb = NAVY
        run.font.name = "Calibri"

        sub = self.doc.add_paragraph()
        sub.paragraph_format.space_after = Pt(40)
        sub.paragraph_format.line_spacing = 1.15
        run = sub.add_run(subtitle)
        run.font.size = Pt(14)
        run.font.color.rgb = MUTED
        run.font.name = "Calibri"

        version = self.doc.add_paragraph()
        version.paragraph_format.space_after = Pt(26)
        run = version.add_run(f"  Versión {self.version}   ·   {self.date_label}  ")
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = WHITE
        _shade_paragraph(version, "000098")

        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(0)
        spacer.paragraph_format.line_spacing = Pt(92)

        table = self.doc.add_table(rows=0, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.LEFT
        _no_borders(table)
        _cell_margins(table, top=30, start=0, bottom=30, end=120)
        for label, value in meta:
            row = table.add_row()
            cell = row.cells[0]
            cell.width = Cm(4.2)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(label.upper())
            run.bold = True
            run.font.size = Pt(8)
            run.font.color.rgb = NAVY
            _letter_spacing(run, 20)
            cell = row.cells[1]
            cell.width = Cm(12.2)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(5)
            _rich(p, value, size=10)
        _fixed_layout(table, [4.2, 12.2])

        note = self.doc.add_paragraph()
        note.paragraph_format.space_before = Pt(30)
        note.paragraph_format.space_after = Pt(0)
        _paragraph_border(note, "top", LINE, 4, 6)
        run = note.add_run(confidentiality)
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED
        run.italic = True

    # ------------------------------------------------------------------ páginas iniciales
    def front_heading(self, text: str) -> None:
        self.doc.add_paragraph(text, style="SGSI Front Heading")

    def page_break(self) -> None:
        self.doc.add_page_break()

    def document_control(self, rows: list[list[str]], approval_rows: list[list[str]],
                         note: str) -> None:
        self.front_heading("Control del documento")
        self.p(note)
        self.table(
            ["Versión", "Fecha", "Autor", "Descripción del cambio"],
            rows,
            [1.8, 2.4, 4.4, 8.0],
            caption="Historial de versiones",
        )
        self.table(
            ["Nombre", "Cargo", "Firma", "Fecha"],
            approval_rows,
            [4.6, 4.8, 4.0, 3.2],
            caption="Aprobación del documento",
        )
        self.p(
            "El presente documento es de uso interno del Hospital Clínico Félix Bulnes Cerda. "
            "Su reproducción total o parcial debe ser autorizada por el Encargado de Ciberseguridad.",
            size=9,
            color=MUTED,
        )

    def start_toc(self) -> None:
        self.front_heading("Contenido")
        self._toc_marker = self.doc.add_paragraph()

    def render_toc(self, pages: dict[str, int] | None) -> None:
        if self._toc_marker is None:
            return
        marker = self._toc_marker
        for level, label in self.headings:
            paragraph = self.doc.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(5 if level == 1 else 0)
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.paragraph_format.left_indent = Cm(0 if level == 1 else 0.7)
            paragraph.paragraph_format.tab_stops.add_tab_stop(
                Cm(16.6), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
            )
            run = paragraph.add_run(label)
            run.font.size = Pt(10.5 if level == 1 else 9.8)
            run.bold = level == 1
            run.font.color.rgb = NAVY if level == 1 else INK
            page = pages.get(label) if pages else None
            run = paragraph.add_run(f"\t{page if page else '—'}")
            run.font.size = Pt(10 if level == 1 else 9.5)
            run.font.color.rgb = MUTED if not page else INK
            marker._p.addprevious(paragraph._p)
        marker._p.getparent().remove(marker._p)
        self._toc_marker = None

    # ------------------------------------------------------------------ contenido
    def h1(self, title: str) -> None:
        self._counters[0] += 1
        self._counters[1] = 0
        self._counters[2] = 0
        label = f"{self._counters[0]}. {title}"
        paragraph = self.doc.add_paragraph(label, style="Heading 1")
        if not self.headings:
            paragraph.paragraph_format.page_break_before = True
        self.headings.append((1, label))

    def h2(self, title: str) -> None:
        self._counters[1] += 1
        self._counters[2] = 0
        label = f"{self._counters[0]}.{self._counters[1]}. {title}"
        self.doc.add_paragraph(label, style="Heading 2")
        self.headings.append((2, label))

    def h3(self, title: str) -> None:
        self._counters[2] += 1
        label = f"{self._counters[0]}.{self._counters[1]}.{self._counters[2]}. {title}"
        self.doc.add_paragraph(label, style="Heading 3")

    def p(self, text: str, size: float | None = None, color: RGBColor | None = None,
          space_after: float | None = None, align=None) -> None:
        paragraph = self.doc.add_paragraph()
        if space_after is not None:
            paragraph.paragraph_format.space_after = Pt(space_after)
        if align is not None:
            paragraph.alignment = align
        _rich(paragraph, text, size=size, color=color)

    def lead(self, text: str) -> None:
        paragraph = self.doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(10)
        _rich(paragraph, text, size=11, color=MUTED)

    def bullets(self, items: list[str], style: str = "List Bullet") -> None:
        for item in items:
            paragraph = self.doc.add_paragraph(style=style)
            _rich(paragraph, item)

    def steps(self, items: list[str]) -> None:
        for index, item in enumerate(items, start=1):
            paragraph = self.doc.add_paragraph()
            paragraph.paragraph_format.left_indent = Cm(0.8)
            paragraph.paragraph_format.first_line_indent = Cm(-0.8)
            paragraph.paragraph_format.space_after = Pt(4)
            paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(0.8))
            run = paragraph.add_run(f"{index}.")
            run.bold = True
            run.font.color.rgb = CRIMSON
            paragraph.add_run("\t")
            _rich(paragraph, item)

    def checklist(self, items: list[str]) -> None:
        for item in items:
            paragraph = self.doc.add_paragraph()
            paragraph.paragraph_format.left_indent = Cm(0.8)
            paragraph.paragraph_format.first_line_indent = Cm(-0.8)
            paragraph.paragraph_format.space_after = Pt(3)
            paragraph.paragraph_format.tab_stops.add_tab_stop(Cm(0.8))
            run = paragraph.add_run("☐")
            run.font.name = "Segoe UI Symbol"
            run.font.size = Pt(11)
            run.font.color.rgb = NAVY
            paragraph.add_run("\t")
            _rich(paragraph, item)

    def table(self, headers: list[str], rows: list[list[str]], widths: list[float],
              caption: str | None = None, font_size: float = 8.8,
              header_fill: str = "000098", first_col_bold: bool = False,
              align_center_cols: list[int] | None = None, keep_together: bool | None = None) -> None:
        if caption:
            self._tables += 1
            paragraph = self.doc.add_paragraph(style="SGSI Caption")
            paragraph.paragraph_format.keep_with_next = True
            run = paragraph.add_run(f"Tabla {self._tables}. {caption}")
            run.bold = True
            run.font.color.rgb = NAVY
            run.font.size = Pt(8.5)
            run.italic = False
        table = self.doc.add_table(rows=1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = "Table Grid"
        _fixed_layout(table, widths)
        _table_borders(table)
        _cell_margins(table)
        header_row = table.rows[0]
        _row_props(header_row, 0.7, header=True)
        for index, text in enumerate(headers):
            cell = header_row.cells[index]
            _shade_cell(cell, header_fill)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(text)
            run.bold = True
            run.font.size = Pt(font_size)
            run.font.color.rgb = WHITE
            if align_center_cols and index in align_center_cols:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for row_index, row in enumerate(rows):
            cells = table.add_row().cells
            _row_props(table.rows[-1])
            for index, text in enumerate(row):
                cell = cells[index]
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                if row_index % 2 == 1:
                    _shade_cell(cell, "F6F7F9")
                paragraph = cell.paragraphs[0]
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.0
                _rich(paragraph, text, size=font_size, bold=(first_col_bold and index == 0))
                if align_center_cols and index in align_center_cols:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if keep_together is None:
            keep_together = len(rows) <= 8
        if keep_together:
            for row in table.rows[:-1]:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        paragraph.paragraph_format.keep_with_next = True
        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(2)
        spacer.paragraph_format.line_spacing = Pt(4)

    def image(self, path: Path, caption: str, width_cm: float = 16.4) -> None:
        self._figures += 1
        paragraph = self.doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_before = Pt(4)
        paragraph.paragraph_format.space_after = Pt(2)
        paragraph.paragraph_format.keep_with_next = True
        paragraph.add_run().add_picture(str(path), width=Cm(width_cm))
        cap = self.doc.add_paragraph(style="SGSI Caption")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(f"Figura {self._figures}. {caption}")
        run.bold = True
        run.italic = False
        run.font.color.rgb = MUTED
        run.font.size = Pt(8.5)

    def callout(self, label: str, text: str, kind: str = "info") -> None:
        palette = {
            "info": ("EEF0FF", "000098"),
            "warning": ("FFF1F3", "E80B46"),
            "success": ("EAF7EF", "1E7B45"),
            "tip": ("FFF8E6", "8A6100"),
        }
        fill, accent = palette.get(kind, palette["info"])
        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        _fixed_layout(table, [16.4])
        _cell_margins(table, top=110, start=160, bottom=110, end=160)
        tblpr = table._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "bottom", "right", "insideH", "insideV"):
            node = OxmlElement(f"w:{edge}")
            node.set(qn("w:val"), "nil")
            borders.append(node)
        node = OxmlElement("w:left")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "24")
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), accent)
        borders.append(node)
        tblpr.append(borders)
        cell = table.rows[0].cells[0]
        _shade_cell(cell, fill)
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.08
        run = paragraph.add_run(f"{label}  ")
        run.bold = True
        run.font.size = Pt(9.2)
        run.font.color.rgb = _rgb(accent)
        _rich(paragraph, text, size=9.2)
        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(2)
        spacer.paragraph_format.line_spacing = Pt(4)

    def code(self, text: str, caption: str | None = None) -> None:
        if caption:
            paragraph = self.doc.add_paragraph(style="SGSI Caption")
            paragraph.paragraph_format.keep_with_next = True
            run = paragraph.add_run(caption)
            run.bold = True
            run.font.color.rgb = NAVY
            run.font.size = Pt(8.5)
            run.italic = False
        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        _fixed_layout(table, [16.4])
        _table_borders(table, "D5D9E0", 4)
        _cell_margins(table, top=90, start=140, bottom=90, end=140)
        cell = table.rows[0].cells[0]
        _shade_cell(cell, "F5F6F8")
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        run = paragraph.add_run(text.rstrip("\n"))
        run.font.name = "Consolas"
        run.font.size = Pt(8.3)
        run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(2)
        spacer.paragraph_format.line_spacing = Pt(4)

    # ------------------------------------------------------------------ salida
    def save(self) -> Path:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(self.path)
        return self.path


def convert_to_pdf(docx_path: Path, pdf_path: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    if pdf_path.exists():
        pdf_path.unlink()
    result = subprocess.run(
        [str(NODE), str(CLI), "convert", "--input", str(docx_path), "--output", str(pdf_path)],
        capture_output=True,
        text=True,
        timeout=420,
    )
    if result.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError(
            f"Falló la conversión a PDF.\nstdout: {result.stdout}\nstderr: {result.stderr}"
        )


def extract_page_numbers(pdf_path: Path, headings: list[tuple[int, str]]) -> tuple[dict[str, int], list[str]]:
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    page_lines: list[set[str]] = []
    page_text: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        page_text.append(_normalize(text))
        page_lines.append({_normalize(line) for line in text.splitlines() if _normalize(line)})

    pages: dict[str, int] = {}
    missing: list[str] = []
    for _, label in headings:
        found = None
        for index, lines in enumerate(page_lines):
            if label in lines:
                found = index + 1
                break
        if found is None:
            for index, text in enumerate(page_text):
                if label in text:
                    found = index + 1
                    break
        if found is None:
            missing.append(label)
        else:
            pages[label] = found
    return pages, missing


def build_manual(docx_path: Path, pdf_path: Path, build_fn, attempts: int = 3) -> dict[str, int]:
    """Compila el documento dos veces para fijar los números de página del índice."""
    pages: dict[str, int] | None = None
    last_missing: list[str] = []
    builder = None
    for _ in range(attempts):
        builder = build_fn(pages)
        builder.render_toc(pages)
        builder.save()
        convert_to_pdf(docx_path, pdf_path)
        new_pages, missing = extract_page_numbers(pdf_path, builder.headings)
        last_missing = missing
        if pages is not None and new_pages == pages and not missing:
            break
        pages = new_pages
    if last_missing:
        print("Advertencia: no se encontraron en el PDF:", ", ".join(last_missing))
    print(f"Generado: {docx_path}")
    print(f"Generado: {pdf_path} ({len(pages or {})} secciones indexadas)")
    return pages or {}
