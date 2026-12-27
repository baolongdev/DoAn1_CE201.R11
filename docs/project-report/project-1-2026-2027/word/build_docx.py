"""Turn main.tex (+ results.tex) into an editable Word file, word for word, with the house formatting.

    ~/robotarm-vla/venv/bin/python word/build_docx.py            -> word/main_Formatted.docx

Only formatting is decided here; every sentence comes from the .tex files. Unknown LaTeX raises an
error, so no text can be dropped silently. Needs python-docx and pdftoppm (for the PDF charts).

Formatting: A4, margins 3/2/2/2 cm; Times New Roman 13 pt, black, line spacing 1.3, 0/6 pt, justified,
first line 1 cm. Headings use Word styles linked to a multilevel list (numbers at 0 cm, left aligned).
Captions use SEQ fields (Hình, Bảng numbered separately), cross references are REF fields to
bookmarks, the contents and both lists are TOC fields, page numbers are PAGE fields. Word is asked to
update the fields when the file is opened, which fills in the page numbers.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
FONT, SIZE = "Times New Roman", 13
TEXT_W = 16.0                     # cm: 21 - 3 - 2
TEXT_H = 25.7                     # cm: 29.7 - 2 - 2
FIGURES = {"SystemArchitectureFigure": "fig-system-architecture-standalone.png", "VLAPipelineFigure": "fig-vla-action-pipeline-standalone.png",
           "SafetyRecoveryFigure": "fig-safety-recovery-standalone.png", "ControlPipelineFigure": "fig-project-1-control-pipeline-horizontal.png"}
MATH = {r"\pi_0": ("π", "0"), "<": ("<", None), r"\times": ("×", None), r"\cdot": ("·", None)}


def group(text: str, start: int) -> tuple[str, int]:
    depth = 0
    for i in range(start, len(text)):
        depth += (text[i] == "{" and text[i - 1] != "\\") - (text[i] == "}" and text[i - 1] != "\\")
        if depth == 0:
            return text[start + 1:i], i + 1
    raise ValueError(f"unclosed brace: {text[start:start + 60]!r}")


def el(tag: str, **attrs) -> OxmlElement:
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k.replace("_", ":", 1)), str(v))
    return e


def set_font(rpr_owner, size=SIZE, bold=None, italic=None, name=FONT):
    """Fonts on a style or run: all four scripts, no theme font, black."""
    font = rpr_owner.font
    font.name, font.size, font.color.rgb = name, Pt(size), RGBColor(0, 0, 0)
    if bold is not None:
        font.bold = bold
    if italic is not None:
        font.italic = italic
    rpr = rpr_owner.element.get_or_add_rPr() if hasattr(rpr_owner, "element") else rpr_owner._element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        fonts.attrib.pop(qn(a), None)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(a), name)
    color = rpr.find(qn("w:color"))
    for a in ("w:themeColor", "w:themeShade"):
        color.attrib.pop(qn(a), None)


def para_format(pf, before=0, after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first=0.0, left=0.0, line=1.3):
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing_rule, pf.line_spacing = WD_LINE_SPACING.MULTIPLE, line
    pf.alignment, pf.first_line_indent, pf.left_indent, pf.right_indent = align, Cm(first), Cm(left), Cm(0)
    pf.widow_control = True


class Builder:
    def __init__(self):
        main = (REPORT / "main.tex").read_text()
        results = (REPORT / "results.tex").read_text()
        body = main.split(r"\begin{document}")[1].split(r"\end{document}")[0]
        self.body = body.replace(r"\input{results.tex}", results.split("\n", 1)[1])   # drop the 'generated' comment line
        self.doc = Document()
        self.n = {"Hình": 0, "Bảng": 0}
        self.heads = [0, 0]
        self.bookmark_id = 0
        self.labels: dict[str, tuple[str, str]] = {}           # label -> (bookmark, shown text)
        self.cached = self._numbers()
        self.refs = self._bibliography()
        self.toc_entries: list[tuple[int, str, str]] = []     # level, shown, bookmark
        self.cap_entries: dict[str, list[tuple[str, str]]] = {"Hình": [], "Bảng": []}
        self._styles()
        self._numbering()
        self._settings()

    # ---------------------------------------------------------------- set-up
    def _numbers(self) -> dict[str, str]:
        """Numbers shown before Word updates the fields (same order as the LaTeX output)."""
        out, count, heads = {}, {"figure": 0, "table": 0}, [0, 0]
        for m in re.finditer(r"\\begin\{(figure|table)\}(.*?)\\end\{\1\}|\\(sub)?section\{(.*?)\}\s*(\\label\{(.*?)\})?", self.body, re.S):
            if m.group(1):
                count[m.group(1)] += 1
                out[re.search(r"\\label\{(.*?)\}", m.group(2)).group(1)] = str(count[m.group(1)])
            else:
                heads = [heads[0], heads[1] + 1] if m.group(3) else [heads[0] + 1, 0]
                if m.group(6):
                    out[m.group(6)] = f"{heads[0]}.{heads[1]}" if m.group(3) else str(heads[0])
        return out

    def _bibliography(self) -> list[dict]:
        cited = {k.strip() for keys in re.findall(r"\\cite\{(.*?)\}", self.body) for k in keys.split(",")}
        text, entries = (REPORT / "references.bib").read_text(), []
        for m in re.finditer(r"@\w+\{([^,]+),", text):
            chunk, entry = text[m.end():].split("\n}")[0], {"key": m.group(1)}
            for f in re.finditer(r"(\w+)=\{", chunk):
                entry[f.group(1)] = group(chunk, f.end() - 1)[0]
            entries.append(entry)
        return sorted((e for e in entries if e["key"] in cited), key=lambda e: e["author"])

    def _styles(self):
        st = self.doc.styles
        normal = st["Normal"]
        set_font(normal)
        para_format(normal.paragraph_format, first=1.0)
        # the default template's document defaults add 10 pt after every paragraph; Normal overrides them
        for name, before in (("Heading 1", 12), ("Heading 2", 12), ("Heading 3", 6)):
            s = st[name]
            set_font(s, bold=True, italic=False)
            para_format(s.paragraph_format, before=before, align=WD_ALIGN_PARAGRAPH.LEFT)
            s.paragraph_format.keep_with_next = s.paragraph_format.keep_together = True
        cap = st["Caption"]
        set_font(cap, bold=False, italic=False)
        para_format(cap.paragraph_format, before=6, after=6, align=WD_ALIGN_PARAGRAPH.CENTER)

        def add(name, sid, base="Normal", **fmt):
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            s.element.set(qn("w:styleId"), sid)
            s.base_style = st[base]
            set_font(s, size=fmt.pop("size", SIZE), bold=fmt.pop("bold", False), name=fmt.pop("font", FONT))
            para_format(s.paragraph_format, **fmt)
            return s

        add("Front Title", "FrontTitle", bold=True, before=0, after=12, align=WD_ALIGN_PARAGRAPH.LEFT)
        for lvl, (left, num) in zip((1, 2, 3), ((0.0, 0.85), (0.85, 1.4), (2.25, 1.85))):   # Word's own names, so the TOC field uses them
            s = add(f"toc {lvl}", f"TOC{lvl}", after=3, align=WD_ALIGN_PARAGRAPH.LEFT, left=left + num, first=-num)
            s.paragraph_format.tab_stops.add_tab_stop(Cm(left + num), WD_TAB_ALIGNMENT.LEFT)
            s.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        s = add("table of figures", "TableofFigures", after=3, align=WD_ALIGN_PARAGRAPH.LEFT, left=1.0, first=-1.0)
        s.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        add("List Text", "ListText", align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        code = add("Source Code", "SourceCode", size=12, font="Courier New", after=6, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
        code.paragraph_format.keep_together = True
        add("Table Text", "TableText", after=0, line=1.15, align=WD_ALIGN_PARAGRAPH.LEFT)
        add("Figure", "Figure", before=6, after=0, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER).paragraph_format.keep_with_next = True
        add("Bibliography Entry", "BibliographyEntry", align=WD_ALIGN_PARAGRAPH.LEFT, left=1.0, first=-1.0).paragraph_format.tab_stops.add_tab_stop(Cm(1.0))
        add("Cover", "Cover", after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
        for s in ("Header", "Footer"):
            if s in [x.name for x in st]:
                set_font(st[s])

    def _numbering(self):
        """abstractNum 90: headings 1 / 1.1 / 1.1.1 at 0 cm; 91: bullets; 92: decimal lists."""
        numbering = self.doc.part.numbering_part.element

        def lvl(ilvl, fmt, text, ind, hang, style=None, bold=False):
            l = el("w:lvl", w_ilvl=ilvl)
            l.append(el("w:start", w_val=1))
            l.append(el("w:numFmt", w_val=fmt))
            if style:
                l.append(el("w:pStyle", w_val=style))
            l.append(el("w:lvlText", w_val=text))
            l.append(el("w:lvlJc", w_val="left"))
            ppr = el("w:pPr")
            tabs = el("w:tabs")
            tabs.append(el("w:tab", w_val="num", w_pos=int(ind * 567)))
            ppr.append(tabs)
            ppr.append(el("w:ind", w_left=int(ind * 567), w_hanging=int(hang * 567)))
            l.append(ppr)
            rpr = el("w:rPr")
            rpr.append(el("w:rFonts", w_ascii=FONT, w_hAnsi=FONT, w_cs=FONT, w_eastAsia=FONT))
            if bold:
                rpr.append(el("w:b"))
            l.append(rpr)
            return l

        def abstract(aid, levels):
            a = el("w:abstractNum", w_abstractNumId=aid)
            a.append(el("w:multiLevelType", w_val="multilevel"))
            for l in levels:
                a.append(l)
            first_num = numbering.find(qn("w:num"))
            if first_num is not None:
                first_num.addprevious(a)
            else:
                numbering.append(a)

        # widest labels: "15" -> 0.8 cm, "15.18" -> 1.35 cm, "15.18.9" -> 1.8 cm (13 pt bold), plus 0.2 cm
        abstract(90, [lvl(0, "decimal", "%1", 0.85, 0.85, "Heading1", True), lvl(1, "decimal", "%1.%2", 1.4, 1.4, "Heading2", True),
                      lvl(2, "decimal", "%1.%2.%3", 1.85, 1.85, "Heading3", True)])
        abstract(91, [lvl(0, "bullet", "•", 1.0, 0.5)])
        abstract(92, [lvl(0, "decimal", "%1.", 1.0, 0.6)])
        self.heading_num = self._num(90)
        for i in (1, 2, 3):
            numpr = self.doc.styles[f"Heading {i}"].element.get_or_add_pPr().get_or_add_numPr()
            numpr.get_or_add_ilvl().val = i - 1
            numpr.get_or_add_numId().val = self.heading_num

    def _num(self, abstract_id: int) -> int:
        numbering = self.doc.part.numbering_part.element
        ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
        nid = max(ids + [0]) + 1
        num = el("w:num", w_numId=nid)
        num.append(el("w:abstractNumId", w_val=abstract_id))
        if abstract_id == 92:                               # every numbered list starts from 1
            o = el("w:lvlOverride", w_ilvl=0)
            o.append(el("w:startOverride", w_val=1))
            num.append(o)
        numbering.append(num)
        return nid

    def _settings(self):
        s = self.doc.settings.element
        upd = el("w:updateFields", w_val="true")             # Word refreshes the contents, lists and page numbers on open
        nxt = next(c for c in s if c.tag in {qn("w:hdrShapeDefaults"), qn("w:footnotePr"), qn("w:endnotePr"), qn("w:compat")})
        nxt.addprevious(upd)
        for c in s.iter(qn("w:compatSetting")):
            if c.get(qn("w:name")) == "compatibilityMode":
                c.set(qn("w:val"), "15")                      # table indent measured to the table edge
        lang = self.doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
        old = lang.find(qn("w:lang"))
        if old is not None:
            lang.remove(old)
        lang.append(el("w:lang", w_val="vi-VN", w_eastAsia="vi-VN", w_bidi="ar-SA"))
        ppr_default = self.doc.styles.element.find(qn("w:docDefaults")).find(qn("w:pPrDefault"))
        if ppr_default is not None:
            ppr_default.getparent().remove(ppr_default)

    # ---------------------------------------------------------------- fields, bookmarks
    def field(self, par, instr: str, shown: str = "", bold=False, size=None):
        def run(child=None, text=None):
            r = par.add_run(text)
            if bold:
                r.bold = True
            if size:
                r.font.size = Pt(size)
            if child is not None:
                r._r.append(child)
            return r
        run(el("w:fldChar", w_fldCharType="begin"))
        it = el("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = f" {instr} "
        run(it)
        run(el("w:fldChar", w_fldCharType="separate"))
        run(text=shown)
        run(el("w:fldChar", w_fldCharType="end"))

    def bookmark(self, par, name: str, start: bool):
        if start:
            self.bookmark_id += 1
            self._open = self.bookmark_id
            par._p.append(el("w:bookmarkStart", w_id=self.bookmark_id, w_name=name))
        else:
            par._p.append(el("w:bookmarkEnd", w_id=self._open))

    @staticmethod
    def mark(label: str) -> str:
        return "_Ref_" + re.sub(r"[^A-Za-z0-9]", "_", label)[:34]

    def hyperlink(self, par, url: str):
        rid = self.doc.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
        h = el("w:hyperlink", r_id=rid)
        r = el("w:r")
        rpr = el("w:rPr")
        rpr.append(el("w:rStyle", w_val="Hyperlink"))
        rpr.append(el("w:u", w_val="single"))
        r.append(rpr)
        t = el("w:t")
        t.text = url
        r.append(t)
        h.append(r)
        par._p.append(h)

    # ---------------------------------------------------------------- inline text
    def inline(self, par, text: str, bold=False, italic=False, mono=False):
        text = re.sub(r"\s+", " ", text.strip())
        buf: list[str] = []

        def flush():
            if buf:
                r = par.add_run("".join(buf))
                r.bold, r.italic = bold or None, italic or None
                if mono:
                    r.font.name = "Courier New"
                    r._r.rPr.rFonts.set(qn("w:hAnsi"), "Courier New")
                buf.clear()

        i = 0
        wraps = {"textbf": "b", "textit": "i", "texttt": "m", "code": "m"}
        while i < len(text):
            ch = text[i]
            if ch == "\\":
                m = re.match(r"\\([A-Za-z]+)\*?|\\(.)", text[i:])
                word, sym = m.group(1), m.group(2)
                i += m.end()
                if sym:
                    if sym == "\\":
                        flush()
                        par.add_run().add_break()
                    else:
                        buf.append({"_": "_", "%": "%", "&": "&", " ": " ", "#": "#"}[sym])
                elif word in wraps:
                    inside, i = group(text, i)
                    flush()
                    kind = wraps[word]
                    self.inline(par, inside, bold=bold or kind == "b", italic=italic or kind == "i", mono=mono or kind == "m")
                elif word == "cite":
                    inside, i = group(text, i)
                    order = [e["key"] for e in self.refs]
                    buf.append("[" + ", ".join(str(n) for n in sorted(order.index(k.strip()) + 1 for k in inside.split(","))) + "]")
                elif word == "ref":
                    inside, i = group(text, i)
                    joined = "".join(buf)
                    kind = next((k for k in ("Hình", "Bảng") if joined.endswith(k + "\u00a0")), None)
                    if kind:               # "Hình~\ref{x}" -> one REF field showing "Hình 3"
                        buf[:] = [joined[: -len(kind) - 1]]
                        flush()
                        self.field(par, f"REF {self.mark(inside)} \\h", f"{kind}\u00a0{self.cached[inside]}", bold=bold)
                    else:                  # "mục~\ref{muc-15}" -> the heading number
                        flush()
                        self.field(par, f"REF {self.mark(inside)} \\w \\h", self.cached[inside], bold=bold)
                else:
                    raise ValueError(f"unknown command \\{word} in {text[:80]!r}")
            elif ch == "$":
                end = text.index("$", i + 1)
                sym, sub = MATH[text[i + 1:end]]
                buf.append(sym)
                if sub:
                    flush()
                    r = par.add_run(sub)
                    r.font.subscript, r.bold = True, bold or None
                i = end + 1
            elif text.startswith("--", i):
                buf.append("–")
                i += 2
            elif text.startswith("``", i) or text.startswith("''", i):
                buf.append("“" if ch == "`" else "”")
                i += 2
            elif ch == "~":
                buf.append("\u00a0")
                i += 1
            elif ch in "{}":
                raise ValueError(f"unexpected {ch} in {text[:80]!r}")
            else:
                buf.append(ch)
                i += 1
        flush()

    def plain(self, text: str) -> str:
        scratch = Document().add_paragraph()
        self.inline(scratch, text)
        return scratch.text

    def add(self, style=None):
        p = self.doc.add_paragraph(style=style)
        if getattr(self, "after_table", False):
            p.paragraph_format.space_before = Pt(max(6, (p.style.paragraph_format.space_before or Pt(0)).pt))
            self.after_table = False
        return p

    # ---------------------------------------------------------------- blocks
    def paragraph(self, text: str, style=None):
        p = self.add(style=style)
        self.inline(p, text)
        return p

    def heading(self, level: int, title: str, label: str | None):
        p = self.add(style=f"Heading {level}")
        if level == 1:
            self.heads = [self.heads[0] + 1, 0]
            number = str(self.heads[0])
        else:
            self.heads[1] += 1
            number = f"{self.heads[0]}.{self.heads[1]}"
        name = self.mark(label) if label else f"_Toc_muc_{number.replace('.', '_')}"
        self.bookmark(p, name, True)
        self.inline(p, title)
        self.bookmark(p, name, False)
        self.toc_entries.append((level, f"{number}\t" + self.plain(title), name))

    def caption(self, kind: str, text: str, label: str, above: bool):
        p = self.add(style="Caption")
        p.paragraph_format.keep_with_next = above
        self.n[kind] += 1
        name = self.mark(label)
        self.bookmark(p, name, True)
        r = p.add_run(kind + "\u00a0")
        r.bold = True
        self.field(p, f"SEQ {kind} \\* ARABIC", str(self.n[kind]), bold=True)
        self.bookmark(p, name, False)
        p.add_run(".").bold = True
        p.add_run(" ")
        self.inline(p, text)
        self.cap_entries[kind].append((f"{kind} {self.n[kind]}. " + self.plain(text), name))
        assert str(self.n[kind]) == self.cached[label], label

    def picture(self, image: Path, frac: float = 1.0):
        from PIL import Image
        with Image.open(image) as im:
            w, h = im.size
        width = TEXT_W * frac
        height = width * h / w
        if height > 0.78 * TEXT_H:
            height = 0.78 * TEXT_H
            width = height * w / h
        p = self.add(style="Figure")
        p.add_run().add_picture(str(image), width=Cm(width))

    def figure(self, body: str):
        label = re.search(r"\\label\{(.*?)\}", body).group(1)
        caption = group(body, body.index(r"\caption") + 8)[0]
        if r"\includegraphics" in body:
            path = re.search(r"\\includegraphics(\[[^\]]*\])?\{(.*?)\}", body).group(2)
            image = self.raster(REPORT / path)
            frac = 1.0
        else:
            name = next(n for n in FIGURES if n in body)
            image = REPORT / "Figures" / FIGURES[name]
            m = re.search(r"resizebox\{([0-9.]*)\\textwidth", body)
            frac = float(m.group(1) or 1) if m else 1.0
        self.picture(image, frac)
        self.caption("Hình", caption, label, above=False)

    @staticmethod
    def raster(path: Path) -> Path:
        """PDF charts -> PNG 1890 px wide (16 cm at 300 ppi)."""
        if path.suffix.lower() != ".pdf":
            return path
        out = HERE / "build" / (path.stem + ".png")
        out.parent.mkdir(exist_ok=True)
        if not out.exists() or out.stat().st_mtime < path.stat().st_mtime:
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-scale-to-x", "1890", "-scale-to-y", "-1", str(path), str(out.with_suffix(""))], check=True)
        return out

    def table(self, colspec: str, body: str, caption: tuple[str, str] | None):
        if caption:
            self.caption("Bảng", caption[0], caption[1], above=True)
        cols = re.findall(r"p\{([0-9.]+)\\textwidth\}|([XlrcX])", re.sub(r"@\{\}", "", colspec))
        body = re.sub(r"\\(toprule|bottomrule)", "", body)
        head, rows = body.split(r"\midrule")
        split = lambda row: [c.strip() for c in re.split(r"(?<!\\)&", row.strip().removesuffix("\\\\"))]  # noqa: E731
        head_cells = [re.sub(r"^\\textbf\{(.*)\}$", r"\1", c) for c in split(head)]
        lines = [split(r) for r in re.split(r"\\\\\s*\n", rows.strip() + "\n") if r.strip()]
        assert all(len(r) == len(cols) for r in [head_cells] + lines), colspec
        widths = self.widths(cols, [head_cells] + lines)
        t = self.doc.add_table(rows=1 + len(lines), cols=len(cols))
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        t.autofit = False
        tblpr = t._tbl.tblPr
        for tag in ("w:tblW", "w:tblInd", "w:tblBorders", "w:tblLayout"):
            for old in tblpr.findall(qn(tag)):
                tblpr.remove(old)
        borders = el("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(el(f"w:{side}", w_val="single", w_sz=4, w_space=0, w_color="000000"))
        new = [el("w:tblW", w_w=int(sum(widths) * 567), w_type="dxa"), el("w:tblInd", w_w=0, w_type="dxa"), borders, el("w:tblLayout", w_type="fixed")]
        jc = tblpr.find(qn("w:jc"))
        jc.addprevious(new[0])
        anchor = jc
        for e in new[1:]:
            anchor.addnext(e)
            anchor = e
        grid = t._tbl.tblGrid
        for g, w in zip(grid.findall(qn("w:gridCol")), widths):
            g.set(qn("w:w"), str(int(w * 567)))
        for r, cells in enumerate([head_cells] + lines):
            row = t.rows[r]
            trpr = row._tr.get_or_add_trPr()
            trpr.append(el("w:cantSplit"))
            if r == 0:
                trpr.append(el("w:tblHeader"))
            for c, text in enumerate(cells):
                cell = row.cells[c]
                cell.width = Cm(widths[c])
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = cell.paragraphs[0]
                p.style = self.doc.styles["Table Text"]
                numeric = re.fullmatch(r"[-$<0-9.,%/() ]+|\d+ \(giới hạn\)|-", text) is not None
                kind = cols[c][1]
                if r == 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif kind == "r" and numeric:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                self.inline(p, text, bold=r == 0)
        self.after_table = True                                # the next paragraph gets 6 pt before it

    @staticmethod
    def widths(cols, rows) -> list[float]:
        fixed = {i: float(p) * TEXT_W for i, (p, _) in enumerate(cols) if p}
        plain = lambda s: re.sub(r"\\[a-z]+\{|[{}$\\]", "", s)  # noqa: E731
        want = {}
        for i, (p, kind) in enumerate(cols):
            if p:
                continue
            longest = max(len(plain(r[i])) for r in rows[1:]) if len(rows) > 1 else 4
            head_word = max(len(w) for w in plain(rows[0][i]).split())
            if kind == "X":
                want[i] = None
            else:
                want[i] = max(longest, head_word) * 0.24 + 0.45
        free = TEXT_W - sum(fixed.values()) - sum(v for v in want.values() if v)
        flex = [i for i, v in want.items() if v is None]
        if flex and free < 3.0 * len(flex):       # numbers too wide: shrink them, keep 3 cm per text column
            scale = (TEXT_W - sum(fixed.values()) - 3.0 * len(flex)) / sum(v for v in want.values() if v)
            want = {i: (v * scale if v else None) for i, v in want.items()}
            free = 3.0 * len(flex)
        out = []
        for i in range(len(cols)):
            out.append(fixed.get(i) or want.get(i) or free / max(len(flex), 1))
        total = sum(out)
        return [w * min(1.0, TEXT_W / total) for w in out]

    def listing(self, kind: str, body: str):
        num = self._num(91 if kind == "itemize" else 92)
        for item in body.split(r"\item")[1:]:
            p = self.add(style="List Text")
            numpr = p._p.get_or_add_pPr().get_or_add_numPr()
            numpr.get_or_add_ilvl().val = 0
            numpr.get_or_add_numId().val = num
            self.inline(p, item)

    def code(self, body: str):
        lines = body.strip("\n").split("\n")
        p = self.add(style="Source Code")
        for k, line in enumerate(lines):
            if k:
                p.add_run().add_break()
            r = p.add_run(line)
            r._r.get_or_add_rPr()
        p.paragraph_format.left_indent = Cm(0)

    def block(self, kind: str, options: str, body: str):
        if kind == "longtable":
            spec, at = group(body, 0)
            self.table(spec, body[at:], None)
        elif kind in ("itemize", "enumerate"):
            self.listing(kind, re.sub(r"^\[[^\]]*\]", "", body.strip()))
        elif kind == "verbatim":
            self.code(body)
        elif kind == "figure":
            self.figure(body)
        elif kind == "table":
            label = re.search(r"\\label\{(.*?)\}", body).group(1)
            caption = group(body, body.index(r"\caption") + 8)[0]
            m = re.search(r"\\begin\{tabularx\}\{\\textwidth\}(.*)\\end\{tabularx\}", body, re.S)
            spec, at = group(m.group(1), 0)
            self.table(spec, m.group(1)[at:], (caption, label))
        else:
            raise ValueError(f"unknown environment {kind}")

    # ---------------------------------------------------------------- the document
    def cover(self):
        sec = self.doc.sections[0]
        self.page(sec)
        rows = [("ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", 14, False, 0), ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", 14, False, 0),
                ("BÁO CÁO KỸ THUẬT ĐỒ ÁN 1", 16, True, 90),
                ("HỆ THỐNG ĐIỀU KHIỂN PHÂN TẦNG ĐA PHƯƠNG THỨC CHO CÁNH TAY ROBOT 6 BẬC TỰ DO DỰA TRÊN THỊ GIÁC VÀ NGÔN NGỮ", 18, True, 40)]
        for text, size, bold, before in rows:
            p = self.doc.add_paragraph(style="Cover")
            p.paragraph_format.space_before = Pt(before)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(text)
            r.font.size, r.bold = Pt(size), bold or None
        info = [("Sinh viên:", " Lê Bảo Long, Phạm Duy Hưng"), ("MSSV:", " 24520998, 24520619"), ("Lớp:", " CE201.R11"),
                ("Giảng viên hướng dẫn:", " ThS. Nguyễn Duy Xuân Bách")]
        for k, (label, value) in enumerate(info):
            p = self.doc.add_paragraph(style="Cover")
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(150 if k == 0 else 0)
            p.paragraph_format.space_after = Pt(4)
            p.add_run(label).bold = True
            p.add_run(value)
        p = self.doc.add_paragraph(style="Cover")
        p.paragraph_format.space_before = Pt(120)
        p.add_run("Thành phố Hồ Chí Minh, 2026").font.size = Pt(14)

    @staticmethod
    def page(sec):
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(2), Cm(2), Cm(2)
        sec.header_distance, sec.footer_distance = Cm(1.0), Cm(1.0)
        sec.gutter = Cm(0)

    def new_section(self, fmt: str, header: str | None):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self.page(sec)
        sec.footer.is_linked_to_previous = False
        sec.header.is_linked_to_previous = False
        for old in sec._sectPr.findall(qn("w:pgNumType")):
            sec._sectPr.remove(old)
        nxt = next(c for c in sec._sectPr if c.tag in {qn("w:cols"), qn("w:formProt"), qn("w:vAlign"), qn("w:noEndnote"), qn("w:titlePg"), qn("w:textDirection"), qn("w:bidi"), qn("w:rtlGutter"), qn("w:docGrid")})
        nxt.addprevious(el("w:pgNumType", w_fmt=fmt, w_start=1))
        f = sec.footer.paragraphs[0]
        f.text = ""
        para_format(f.paragraph_format, after=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0)
        self.field(f, "PAGE", "1" if fmt == "decimal" else "i", size=SIZE)
        h = sec.header.paragraphs[0]
        h.text = ""
        para_format(h.paragraph_format, after=0, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0)
        if header:
            self.inline(h, header)
        return sec

    def toc_field(self, title: str, instr: str, entries, style: str, levels=False):
        t = self.doc.add_paragraph(style="Front Title")
        t.add_run(title)
        paragraphs = []
        for entry in entries:
            level, text, mark = entry if levels else (1, *entry)
            p = self.doc.add_paragraph(style=f"toc {level}" if levels else style)
            paragraphs.append((p, text, mark))
        if not paragraphs:
            paragraphs.append((self.doc.add_paragraph(style=style), "", None))
        first, last = paragraphs[0][0], paragraphs[-1][0]
        # begin in the first entry, end in the last: Word replaces everything in between when it updates
        r = first.add_run()
        r._r.append(el("w:fldChar", w_fldCharType="begin"))
        it = el("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = f" {instr} "
        first.add_run()._r.append(it)
        first.add_run()._r.append(el("w:fldChar", w_fldCharType="separate"))
        for p, text, mark in paragraphs:
            if mark:
                h = el("w:hyperlink", w_anchor=mark, w_history=1)
                r = el("w:r")
                tt = el("w:t")
                tt.set(qn("xml:space"), "preserve")
                tt.text = text.split("\t")[0]
                r.append(tt)
                if "\t" in text:
                    r.append(el("w:tab"))
                    t2 = el("w:t")
                    t2.set(qn("xml:space"), "preserve")
                    t2.text = text.split("\t", 1)[1]
                    r.append(t2)
                r2 = el("w:r")
                r2.append(el("w:tab"))
                h.append(r)
                h.append(r2)
                p._p.append(h)
        last.add_run()._r.append(el("w:fldChar", w_fldCharType="end"))

    def build(self) -> Path:
        self.cover()
        front_at = len(self.doc.paragraphs)
        self.new_section("lowerRoman", None)
        # the entries are written after the body is known; placeholders are filled below
        marker_toc = self.doc.add_paragraph()
        brk = self.doc.add_paragraph()
        brk.add_run().add_break(WD_BREAK.PAGE)
        marker_lists = self.doc.add_paragraph()
        self.new_section("decimal", r"Báo cáo kỹ thuật Đồ án 1 -- Robot Arm VLA")
        start = self.body.index(r"\pagenumbering{arabic}") + len(r"\pagenumbering{arabic}")
        text = self.body[start:self.body.index(r"\printbibliography")]
        pattern = re.compile(r"\\begin\{(\w+)\}(\[[^\]]*\])?(.*?)\\end\{\1\}|\\(sub)?section\{", re.S)
        at = 0
        while m := pattern.search(text, at):
            self.paragraphs(text[at:m.start()])
            if m.group(1):
                self.block(m.group(1), m.group(2) or "", m.group(3))
                at = m.end()
            else:
                title, at = group(text, m.end() - 1)
                lab = re.match(r"\s*\\label\{(.*?)\}", text[at:])
                if lab:
                    at += lab.end()
                self.heading(2 if m.group(4) else 1, title, lab.group(1) if lab else None)
        self.paragraphs(text[at:])
        self.bibliography()
        self.fill_front(marker_toc, marker_lists)
        out = HERE / "main_Formatted.docx"
        self.doc.core_properties.title = "Hệ thống điều khiển phân tầng đa phương thức cho cánh tay robot 6 bậc tự do dựa trên thị giác và ngôn ngữ"
        self.doc.core_properties.author = "Lê Bảo Long, Phạm Duy Hưng"
        self.doc.save(out)
        return out

    def paragraphs(self, text: str):
        for part in re.split(r"\n\s*\n", text):
            part = re.sub(r"\\(clearpage|label\{[^}]*\})", "", part).strip()
            if part:
                self.paragraph(part)

    def bibliography(self):
        p = self.doc.add_paragraph(style="Heading 1")
        numpr = p._p.get_or_add_pPr().get_or_add_numPr()          # no number, still in the contents
        numpr.get_or_add_ilvl().val = 0
        numpr.get_or_add_numId().val = 0
        self.bookmark(p, "_Toc_tai_lieu", True)
        p.add_run("Tài liệu tham khảo")
        self.bookmark(p, "_Toc_tai_lieu", False)
        self.toc_entries.append((1, "Tài liệu tham khảo", "_Toc_tai_lieu"))
        for n, e in enumerate(self.refs, 1):
            p = self.doc.add_paragraph(style="Bibliography Entry")
            p.add_run(f"[{n}]\t")
            authors = e["author"].replace(" and others", " và cộng sự").replace(" and ", "; ")
            p.add_run(f"{authors}. “")
            self.inline(p, e["title"])
            p.add_run("”. ")
            p.add_run(e["journal"]).italic = True
            p.add_run(f", {e['year']}. ")
            self.hyperlink(p, e["url"])

    def fill_front(self, marker_toc, marker_lists):
        """Write the contents and the two lists where the markers are (fields, pre-filled with the entries)."""
        body = self.doc.element.body

        def move_after(marker, build):
            before = len(body)
            build()
            new = list(body)[before - 1:-1] if body[-1].tag == qn("w:sectPr") else list(body)[before:]
            anchor = marker._p
            for e in new:
                anchor.addnext(e)
                anchor = e
            marker._p.getparent().remove(marker._p)

        move_after(marker_toc, lambda: self.toc_field("MỤC LỤC", 'TOC \\o "1-3" \\h \\z \\u', self.toc_entries, "toc 1", levels=True))

        def lists():
            self.toc_field("DANH MỤC HÌNH", 'TOC \\h \\z \\c "Hình"', self.cap_entries["Hình"], "table of figures")
            p = self.doc.add_paragraph()
            p.add_run().add_break(WD_BREAK.PAGE)
            self.toc_field("DANH MỤC BẢNG", 'TOC \\h \\z \\c "Bảng"', self.cap_entries["Bảng"], "table of figures")
        move_after(marker_lists, lists)


if __name__ == "__main__":
    path = Builder().build()
    print(path)
    sys.exit(0)
