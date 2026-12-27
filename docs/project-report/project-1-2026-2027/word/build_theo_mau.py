"""The report in the SVUIT course-project template (Word), from the same main.tex and results.tex.

    ~/robotarm-vla/venv/bin/python word/build_theo_mau.py        -> word/bao-cao-theo-mau.docx

The template file itself (word/mau/, from https://svuit.org/mmtt/docs/Templates/doanmonhoc.html) is opened and
filled in, so its cover, logo, page border, header, margins and styles are the originals. The sections of
main.tex are regrouped into the four chapters of the template; typed section numbers follow the new numbering.
If word/build/trang.json exists (bookmark -> page), those page numbers are shown until Word updates the fields.
"""
from __future__ import annotations

import copy
import json
import re

from PIL import ImageFont

import build_docx as base
from build_docx import HERE, REPORT, Builder, Cm, Document, Pt, WD_ALIGN_PARAGRAPH, WD_STYLE_TYPE, WD_TAB_ALIGNMENT, WD_TAB_LEADER, el, group, para_format, qn, set_font

base.TEXT_W, base.TEXT_H = 15.9, 24.6                        # A4 with the template's 2.54 cm margins
TEMPLATE = HERE / "mau" / "Template_Do_An_Mon_Hoc_VN.docx"
base.FIGURES.update(SystemArchitectureFigure="so-do-kien-truc.png", VLAPipelineFigure="so-do-vla.png", SafetyRecoveryFigure="so-do-an-toan.png",
                    ControlPipelineFigure="so-do-luong-xu-ly.png")          # drawn by ve_so_do.py
OUT = HERE / "bao-cao-theo-mau.docx"
TITLE = "HỆ THỐNG ĐIỀU KHIỂN PHÂN TẦNG ĐA PHƯƠNG THỨC CHO CÁNH TAY ROBOT 6 BẬC TỰ DO DỰA TRÊN THỊ GIÁC VÀ NGÔN NGỮ"
# chapter -> sections of main.tex (1..16, in the order of the file) with the title to show; 0 is the theory section
CHAPTERS = [
    ("I", "TỔNG QUAN", [(2, "Giới thiệu đề tài"), (1, "Thông tin đề tài"), (4, None), (5, None), (0, "Cơ sở lý thuyết"), (3, None)]),
    ("II", "THIẾT KẾ HỆ THỐNG", [(6, None), (14, None), (12, None)]),
    ("III", "TRIỂN KHAI HỆ THỐNG", [(7, None), (9, None), (8, None), (10, None), (11, None), (16, None)]),
    ("IV", "KẾT LUẬN", [(15, None), (13, None)]),
]


BOLD = ImageFont.truetype("LiberationSerif-Bold.ttf", 100)   # same letter widths as Times New Roman Bold


class TemplateBuilder(Builder):
    def __init__(self):
        main = (REPORT / "main.tex").read_text()
        results = (REPORT / "results.tex").read_text().split("\n", 1)[1]
        body = main.split(r"\begin{document}")[1].split(r"\printbibliography")[0].replace(r"\input{results.tex}", results)
        self.body = self.regroup(body[body.index(r"\pagenumbering{arabic}") + 24:])
        self.doc = Document(str(TEMPLATE))
        self.n, self.heads, self.bookmark_id, self.labels = {"Hình": 0, "Bảng": 0}, [0, 0], 1000, {}
        self.cached = self._numbers()
        self.refs = self._bibliography()
        self.toc_entries, self.cap_entries = [], {"Hình": [], "Bảng": []}
        pages = HERE / "build" / "trang.json"
        self.pages = json.loads(pages.read_text()) if pages.exists() else {}
        self._styles()
        self._numbering()
        self._settings()

    # ---------------------------------------------------------------- text of the report, regrouped
    def regroup(self, body: str) -> str:
        parts = re.split(r"\\section\{([^}]*)\}\s*(?:\\label\{([^}]*)\})?", body)
        old = {i: (parts[3 * i - 2], parts[3 * i - 1], parts[3 * i]) for i in range(1, len(parts) // 3 + 1)}
        assert len(old) == 16 and sorted(n for _, _, s in CHAPTERS for n, _ in s) == list(range(17))
        old[0] = ("Cơ sở lý thuyết", None, (HERE / "co-so-ly-thuyet.tex").read_text().split("\n", 1)[1])
        found = re.search(r"\\textbf\{Tóm tắt\.\} (.*?)\n\s*\n", old[2][2], re.S)
        self.summary = found.group(1)
        old[2] = (old[2][0], old[2][1], old[2][2].replace(found.group(0), ""))
        self.shown: dict[str, str] = {}                      # label -> number shown in a reference
        out = []
        for roman, name, sections in CHAPTERS:
            out.append(f"\\section{{Chương {roman}. {name}.}}")
            for k, (n, title) in enumerate(sections, 1):
                own_title, label, text = old[n]
                self.shown[f"muc-{n}"] = f"{roman}.{k}"
                assert label in (None, f"muc-{n}"), label
                out.append(f"\\subsection{{{k}. {title or own_title}.}}\\label{{muc-{n}}}")
                bits = re.split(r"\\subsection\{([^}]*)\}\s*(?:\\label\{([^}]*)\})?", text)
                out.append(bits[0])
                for j in range(1, len(bits) // 3 + 1):
                    sub, lab, inner = bits[3 * j - 2: 3 * j + 1]
                    assert lab in (None, f"muc-{n}-{j}"), lab
                    self.shown[f"muc-{n}-{j}"] = f"{roman}.{k}.{j}"
                    out.append(f"\\subsubsection{{{k}.{j}. {sub}.}}\\label{{muc-{n}-{j}}}\n{inner}")
        text = "\n\n".join(out)
        # typed numbers: "mục 16.8, 16.10 và 16.11", "mục 10", and the cells of the table of versions
        text = re.sub(r"(?<![\d.,{-])16\.(\d{1,2})(?!\d|,\d)", lambda m: f"\\ref{{muc-16-{m[1]}}}", text)
        text = re.sub(r"(?<=[Mm]ục )(\d{1,2})(?:\.(\d))?(?![\d.]*\d)", lambda m: f"\\ref{{muc-{m[1]}{'-' + m[2] if m[2] else ''}}}", text)
        assert not re.search(r"(?<![\d.,])16\.\d", text), "a typed section number was left"
        return text

    def _numbers(self) -> dict[str, str]:
        out, count = dict(self.shown), {"figure": 0, "table": 0}
        for m in re.finditer(r"\\begin\{(figure|table)\}(.*?)\\end\{\1\}", self.body, re.S):
            count[m[1]] += 1
            out[re.search(r"\\label\{(.*?)\}", m[2])[1]] = str(count[m[1]])
        return out

    # ---------------------------------------------------------------- the template's own styles are kept
    def _styles(self):
        st = self.doc.styles

        def add(name, sid, size=13, font=base.FONT, **fmt):
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            s.element.set(qn("w:styleId"), sid)
            s.base_style = st["Normal"]
            set_font(s, size=size, name=font)
            para_format(s.paragraph_format, **{"line": 1.15, **fmt})
            return s
        add("Front Title", "FrontTitle")
        add("List Text", "ListText", after=4)
        add("Source Code", "SourceCode", size=11, font="Courier New", line=1.0, after=10, align=WD_ALIGN_PARAGRAPH.LEFT).paragraph_format.keep_together = True
        add("Table Text", "TableText", size=12, before=2, after=2, line=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
        add("Figure", "Figure", before=6, after=4, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER).paragraph_format.keep_with_next = True
        add("Bibliography Entry", "BibliographyEntry", align=WD_ALIGN_PARAGRAPH.LEFT, left=1.0, first=-1.0).paragraph_format.tab_stops.add_tab_stop(Cm(1.0))
        for name in ("toc 1", "toc 2", "toc 3", "table of figures"):
            st[name].paragraph_format.tab_stops.add_tab_stop(Cm(base.TEXT_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            st[name].paragraph_format.right_indent = Cm(1.0)

    def _numbering(self):
        super()._numbering()                                 # bullets and lists; chapter numbers are typed, as in the template
        numbering = self.doc.part.numbering_part.element
        for i in (1, 2, 3):
            ppr = self.doc.styles[f"Heading {i}"].element.pPr
            ppr.remove(ppr.numPr)
        for x in list(numbering):
            ref = x.find(qn("w:abstractNumId"))
            if x.get(qn("w:abstractNumId")) == "90" or (ref is not None and ref.get(qn("w:val")) == "90"):
                numbering.remove(x)

    def _settings(self):
        s = self.doc.settings.element
        nxt = next(c for c in s if c.tag in {qn("w:hdrShapeDefaults"), qn("w:footnotePr"), qn("w:endnotePr"), qn("w:compat")})
        if s.find(qn("w:updateFields")) is None:
            nxt.addprevious(el("w:updateFields", w_val="true"))
        rpr = self.doc.styles.element.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr"))
        rpr.find(qn("w:lang")).set(qn("w:val"), "vi-VN")

    # ---------------------------------------------------------------- blocks
    def field(self, par, instr, shown="", bold=False, size=None):
        if instr.startswith("REF ") and instr.endswith("\\w \\h"):     # a section number: a link with the typed number
            h = el("w:hyperlink", w_anchor=instr.split()[1], w_history=1)
            r = el("w:r")
            if bold:
                rpr = el("w:rPr")
                rpr.append(el("w:b"))
                r.append(rpr)
            t = el("w:t")
            t.text = shown
            r.append(t)
            h.append(r)
            par._p.append(h)
        else:
            super().field(par, instr, shown, bold, size)

    def paragraph(self, text, style=None):
        p = super().paragraph(text, style)
        if style is None:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    def heading(self, level, title, label, break_before=True):
        p = self.add(style=f"Heading {level}")
        if level == 1 and break_before:
            p.paragraph_format.page_break_before = True
        name = self.mark(label) if label else f"_Toc_chuong_{len(self.toc_entries)}"
        self.bookmark(p, name, True)
        self.inline(p, title)
        self.bookmark(p, name, False)
        self.toc_entries.append((level, self.plain(title), name))

    def caption(self, kind, text, label, above):
        super().caption(kind, text, label, above)
        for r in self.doc.paragraphs[-1].runs:               # italic 11 pt from the template's style, no bold
            r.bold = None

    def picture(self, image, frac=1.0):
        super().picture(image, 0.97)

    @staticmethod
    def widths(cols, rows):
        """Full text width; no column narrower than its longest word (12 pt bold), taken from the widest column."""
        out = Builder.widths(cols, rows)
        out = [w * base.TEXT_W / sum(out) for w in out]
        plain = lambda s: re.sub(r"\\[a-z]+\{|[{}$\\]", "", s)  # noqa: E731
        need = [max(BOLD.getlength(w) for r in rows for w in (plain(r[i]).split() or [""]) if len(w) < 16 or r is rows[0]) / 100 * 12 / 72 * 2.54 + 0.5 for i in range(len(cols))]
        for i, n in enumerate(need):
            if out[i] < n:
                spare = max(range(len(out)), key=lambda k: out[k] - need[k])
                out[spare] -= n - out[i]
                out[i] = n
        assert min(out) > 0.6 and abs(sum(out) - base.TEXT_W) < 0.01, out
        return out

    def table(self, colspec, body, caption):
        super().table(colspec, body, None)
        if caption:                                          # the template puts the caption under the table
            rows = self.doc.tables[-1].rows                   # a short table stays on one page, with its caption
            for row in list(rows) if len(rows) <= 12 else [rows[0], rows[-1]]:
                for p in row.cells[0].paragraphs:
                    p.paragraph_format.keep_with_next = True
            self.caption("Bảng", caption[0], caption[1], above=False)
            self.after_table = False

    # ---------------------------------------------------------------- cover and front pages
    def cover(self):
        body = self.doc.element.body
        pars = {p.text.strip(): p for p in self.doc.paragraphs}

        def fill(start, parts):
            """Replace the text of the paragraph beginning with `start`; parts = [(text, bold)], fonts of its first run."""
            p = next(p for t, p in pars.items() if t.startswith(start))
            first = copy.deepcopy(p.runs[0]._r)
            for r in list(p.runs):
                r._r.getparent().remove(r._r)
            for text, bold in parts:
                r = p._p.append(copy.deepcopy(first)) or p.runs[-1]
                r.text, r.bold = text, bold
            return p
        fill("KHOA", [("KHOA KỸ THUẬT MÁY TÍNH", True)])
        fill("ĐỀ TÀI", [("ĐỀ TÀI: " + TITLE, True)])
        fill("Môn học", [("Môn học: ", True), ("CE201.R11 - Đồ án 1", False)])
        fill("Giảng viên", [("Giảng viên hướng dẫn: ", True), ("ThS. Nguyễn Duy Xuân Bách", False)])
        fill("Thực hiện bởi", [("Thực hiện bởi nhóm N07, bao gồm:", True)])
        fill("Họ tên thành viên 01", [("Lê Bảo Long\t\t24520998\t\tThành viên", False)])
        fill("Họ tên thành viên 02", [("Phạm Duy Hưng\t24520619\t\tThành viên", False)])
        third = next(p for t, p in pars.items() if t.startswith("Họ tên thành viên 03"))._p
        third.getparent().remove(third)
        last = fill("Thời gian thực hiện", [("Thời gian thực hiện: ", True), ("Học kỳ 1, năm học 2026–2027", False)])
        for e in list(last._p.itersiblings()):
            if e.tag != qn("w:sectPr"):
                body.remove(e)
        for tag in ("w:bookmarkStart", "w:bookmarkEnd"):     # halves of the sample's own bookmarks
            for b in list(body.iter(qn(tag))):
                b.getparent().remove(b)
        used = set(re.findall(r'r:(?:embed|id)="(rId\d+)"', body.xml))
        for rid, rel in list(self.doc.part.rels.items()):    # the sample's pictures and links
            if rel.reltype.endswith(("/image", "/hyperlink")) and rid not in used:
                del self.doc.part.rels[rid]
        head = self.doc.sections[0].header.paragraphs[0]
        for r in head.runs:
            r.text = r.text if not r.text.strip() else r.text.replace("Báo cáo Đồ án <Tên môn học>", "Báo cáo Đồ án 1").replace("Nhóm XX", "Nhóm N07")

    def split_cover(self):
        """The template asks for the border on the first page only; some readers ignore that, so the cover gets its own section."""
        last = self.doc.element.body.sectPr
        first = copy.deepcopy(last)
        self.doc.paragraphs[-1]._p.get_or_add_pPr().append(first)
        for tag in ("w:pgBorders", "w:pgNumType", "w:titlePg"):
            for e in last.findall(qn(tag)):
                last.remove(e)
        for e in last.findall(qn("w:headerReference")) + last.findall(qn("w:footerReference")):
            assert e.get(qn("w:type")) == "default"

    def toc_field(self, title, instr, entries, style, levels=False):
        super().toc_field(title, instr, entries, style, levels)
        for h in [h for p in self.doc.paragraphs for h in p._p.findall(qn("w:hyperlink"))]:
            page = self.pages.get(h.get(qn("w:anchor")))
            if page and h[-1].find(qn("w:tab")) is not None and h[-1].find(qn("w:t")) is None:
                t = el("w:t")
                t.text = str(page)
                h[-1].append(t)

    def build(self):
        self.cover()
        self.split_cover()
        marker = self.doc.add_paragraph()
        self.heading(1, "TÓM TẮT", None)
        self.paragraph(self.summary)
        pattern = re.compile(r"\\begin\{(\w+)\}(\[[^\]]*\])?(.*?)\\end\{\1\}|\\((?:sub)*)section\{", re.S)
        text, at = self.body, 0
        while m := pattern.search(text, at):
            self.paragraphs(text[at:m.start()])
            if m[1]:
                self.block(m[1], m[2] or "", m[3])
                at = m.end()
            else:
                title, at = group(text, m.end() - 1)
                lab = re.match(r"\\label\{(.*?)\}", text[at:])
                at += lab.end() if lab else 0
                self.heading(1 + len(m[4]) // 3, title, lab[1] if lab else None)
        self.paragraphs(text[at:])
        self.heading(1, "NGUỒN THAM KHẢO", None)
        n = len(self.doc.paragraphs)
        self.bibliography()
        extra = self.doc.paragraphs[n]._p                    # the base class writes its own heading
        extra.getparent().remove(extra)
        self.toc_entries.pop()
        for p in self.doc.paragraphs[n:]:
            for r in p.runs:
                if r.text.endswith(".. “"):
                    r.text = r.text.replace(".. “", ". “")
        self.front(marker)
        self.doc.core_properties.title = TITLE
        self.doc.core_properties.author = self.doc.core_properties.last_modified_by = "Lê Bảo Long, Phạm Duy Hưng"
        self.doc.save(OUT)
        return OUT

    def front(self, marker):
        body, before = self.doc.element.body, len(self.doc.element.body)
        entries = self.toc_entries
        self.toc_entries = []
        self.heading(1, "MỤC LỤC", None)
        toc_name = "_Toc_muc_luc"
        front = [(1, "MỤC LỤC", toc_name), (1, "DANH SÁCH HÌNH, BẢNG", "_Toc_danh_sach")]
        self.rename(toc_name)
        self.lists('TOC \\o "1-3" \\h \\z \\u', front + entries, "toc 1", True)
        self.heading(1, "DANH SÁCH HÌNH, BẢNG", None)
        self.rename("_Toc_danh_sach")
        self.lists('TOC \\h \\z \\c "Hình"', self.cap_entries["Hình"], "table of figures", False)
        self.doc.add_paragraph()
        self.lists('TOC \\h \\z \\c "Bảng"', self.cap_entries["Bảng"], "table of figures", False)
        anchor = marker._p
        for e in list(body)[before - 1:-1]:
            anchor.addnext(e)
            anchor = e
        body.remove(marker._p)
        self.toc_entries = front + entries

    def rename(self, name):
        self.doc.paragraphs[-1]._p.find(qn("w:bookmarkStart")).set(qn("w:name"), name)

    def lists(self, instr, entries, style, levels):
        n = len(self.doc.paragraphs)
        self.toc_field("", instr, entries, style, levels)
        empty = self.doc.paragraphs[n]._p                    # the base class writes a title paragraph; ours is a Heading 1
        empty.getparent().remove(empty)


if __name__ == "__main__":
    builder = TemplateBuilder()
    print(builder.build())
    (HERE / "build" / "muc.json").write_text(json.dumps({"toc": builder.toc_entries, "cap": builder.cap_entries}, ensure_ascii=False))
