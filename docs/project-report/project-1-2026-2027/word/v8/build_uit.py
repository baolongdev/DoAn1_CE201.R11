"""The same report in the layout of the UIT thesis templates (Phụ lục 2 and 3, oep.uit.edu.vn/vi/mau-khoa-luan-tot-nghiep).

    SOFFICE_SH=... ~/robotarm-vla/venv/bin/python word/v8/build_uit.py     -> word/Bao_cao_Do_an_1_mau_UIT.docx and .pdf

Differences from build_v8.py: margins 3/3.5/3.5/2 cm (top/bottom/left/right), line spacing 1.5, chapter titles 14 pt,
abstract after the lists and without keywords or an English version, page 1 at the abstract, figures
and tables numbered by chapter. The text of the chapters is the same.
"""
import re
import subprocess

import build_v8 as v
from build_v8 import AL, Cm, Pt, base, el, qn

W, H, LINE = 15.5, 23.2, 1.5
for mod in (v, base):
    mod.TEXT_W, mod.TEXT_H = W, H
base.para_format.__defaults__ = (0, 6, AL.JUSTIFY, 0.0, 0.0, LINE)
v.OUT = v.HERE.parent / "Bao_cao_Do_an_1_mau_UIT.docx"
ABSTRACT = "TÓM TẮT ĐỒ ÁN"
V8, print_v8 = v.Report, v.for_print


class Report(V8):
    def read(self):
        super().read()
        t = self.body
        a, b, c = t.index(r"\section*{TÓM TẮT}"), t.index(r"\section*{ABSTRACT}"), t.index(r"\tableofcontents")
        end = next(s for s, n in self.spans if n[:2] == "01")
        abstract = re.sub(r"\\noindent \\textbf\{Từ khóa:\}[^\n]*", "", t[a:b]).replace("TÓM TẮT", ABSTRACT, 1)
        front = t[:a] + t[c:end] + "\n\n" + abstract + "\n\n"
        assert len(front) <= end
        self.body = front.ljust(end, "\n") + t[end:]

    def _numbers(self):
        out = super()._numbers()
        chap, n, appendix, count = 0, "", False, {}
        for m in re.finditer(r"\\begin\{(figure|table|longtable)\}(.*?)\\end\{\1\}|\\section\{|\\(appendix)\b", self.body, re.S):
            if m[3]:
                chap, appendix = 0, True
            elif not m[1]:
                chap, count = chap + 1, {}
                n = chr(64 + chap) if appendix else str(chap)
            elif m[1] != "longtable" or r"\caption" in m[2]:
                env = "figure" if m[1] == "figure" else "table"
                count[env] = count.get(env, 0) + 1
                for lab in re.findall(r"\\label\{(.*?)\}", m[2]):
                    out[lab] = f"{n}.{count[env]}"
        return out

    # ---------------------------------------------------------------- styles
    def _styles(self):
        super()._styles()
        st = self.doc.styles
        for name in ("Heading 1", "Appendix Heading 1", "Heading Unnumbered", "Front Title"):
            st[name].font.size = Pt(14)
        for k in ("1", "A1"):
            self.tab[k] = round(self.tab[k] * 14 / 13, 2)
        for name, k in (("Heading 1", "1"), ("Appendix Heading 1", "A1")):
            pf = st[name].paragraph_format
            pf.left_indent, pf.first_line_indent = Cm(self.tab[k]), Cm(-self.tab[k])
            pf.tab_stops.clear_all()
            pf.tab_stops.add_tab_stop(Cm(self.tab[k]))
        st["table of figures"].paragraph_format.space_after = Pt(1)
        for i, before in ((1, 6), (2, 10), (3, 6)):
            st[f"Heading {i}"].paragraph_format.space_before = Pt(before)
        for name in ("Heading Unnumbered", "Front Title"):
            st[name].paragraph_format.alignment = AL.CENTER
            st[name].paragraph_format.space_before = Pt(6)

    def _numbering(self):
        super()._numbering()
        for lvl in self.doc.part.numbering_part.element.iter(qn("w:lvl")):
            s = lvl.find(qn("w:pStyle"))
            if s is not None and s.get(qn("w:val")) in ("Heading1", "AppendixHeading1"):
                lvl.find(qn("w:rPr") + "/" + qn("w:sz")).set(qn("w:val"), "28")

    # ---------------------------------------------------------------- sections
    @staticmethod
    def page(sec):
        V8.page(sec)
        sec.top_margin, sec.bottom_margin, sec.left_margin, sec.right_margin = Cm(3), Cm(3.5), Cm(3.5), Cm(2)
        sec.footer_distance = Cm(2)

    def section(self, numbered: bool):
        sec = super().new_section("decimal", None)
        p = sec.footer.paragraphs[0]
        if not numbered:
            for r in list(p.runs):
                r._r.getparent().remove(r._r)
        else:
            bdr = el("w:pBdr")
            bdr.append(el("w:top", w_val="single", w_sz=6, w_space=4, w_color="000000"))
            ppr = p._p.get_or_add_pPr()
            after = [c for c in ppr if c.tag in {qn("w:pStyle"), qn("w:keepNext"), qn("w:keepLines"), qn("w:pageBreakBefore"), qn("w:framePr"), qn("w:widowControl"), qn("w:numPr"), qn("w:suppressLineNumbers")}]
            after[-1].addnext(bdr) if after else ppr.insert(0, bdr)
        return sec

    def new_section(self, fmt, header):
        return self.section(False)                             # called once, after the covers

    def cover_section(self):
        return self.section(False)

    def build(self):
        super().build()
        for s in self.doc.sections:
            s.footer_distance = Cm(2)
        self.after_covers()
        for s in self.doc.sections:
            s.footer_distance = Cm(2)

    # ---------------------------------------------------------------- headings, lists, captions
    def toc_field(self, title, instr, entries, listed, style):
        super().toc_field(title, instr, entries, False, style)  # the lists before the abstract are not in the contents
        self.contents_done = False

    def heading(self, level, title, label, look="number", same_page=False):
        if title == ABSTRACT:
            self.section(True)
            for p in self.doc.element.body.iterchildren(qn("w:p")):     # after a table the break needs its own paragraph: make it 1 pt high
                if p.find(qn("w:pPr") + "/" + qn("w:sectPr")) is not None and not "".join(x.text or "" for x in p.iter(qn("w:t"))):
                    fmt = v.Paragraph(p, self.doc).paragraph_format
                    fmt.space_before = fmt.space_after = Pt(0)
                    fmt.line_spacing_rule, fmt.line_spacing = v.base.WD_LINE_SPACING.EXACTLY, Pt(1)
            self.contents_done = True
        super().heading(level, title, label, look, same_page)
        p = self.doc.paragraphs[-1]
        p.paragraph_format.space_before = None                 # always the space of the style, as in the template
        if level == 1 and look in ("number", "appendix"):
            self.chap = self.heading_labels[("A" if look == "appendix" else "") + "1"][self.seen[("A" if look == "appendix" else "") + "1"]].rstrip(".").split()[-1]
            self.in_chapter = {}

    def caption(self, kind, text, label, above):
        p = self.add(style="Caption", kind="caption")
        p.paragraph_format.keep_with_next = above
        self.n[kind] += 1
        k = self.in_chapter[kind] = self.in_chapter.get(kind, 0) + 1
        number, label = f"{self.chap}.{k}", label or f"auto-{kind}-{self.n[kind]}"
        if self.cached.get(label, number) != number and not self.errors:
            raise ValueError(f"số của {label} không khớp: {number} và {self.cached[label]}")
        outer, inner = self.mark(label), self.number_mark(label)
        self.bookmark(p, outer, True)
        first = self._open
        p.add_run(kind + "\u00a0").bold = True
        self.bookmark(p, inner, True)
        letter = self.chap.isalpha()
        self.field(p, 'STYLEREF "Appendix Heading 1" \\s' if letter else "STYLEREF 1 \\s", self.chap, bold=True)
        p.add_run(".").bold = True
        # Word restarts "\s 1" at Heading 1 only; the first one of an appendix says so itself
        self.field(p, f"SEQ {kind} \\* ARABIC" + (" \\r 1" if letter and k == 1 else "" if letter else " \\s 1"), str(k), bold=True)
        self.bookmark(p, inner, False)
        self._open = first
        self.bookmark(p, outer, False)
        p.add_run(":").bold = True
        p.add_run(" ")
        text = text.strip().removesuffix(".")
        self.inline(p, text)
        self.cap_entries[kind].append((f"{kind}\u00a0{number}: " + self.plain(text), outer))


def for_print(docx):
    """Also STYLEREF and SEQ as plain text in the printed copy: LibreOffice counts them in its own way."""
    print_v8(docx)
    doc = v.Document(str(docx))
    for p in doc.paragraphs:                                   # LibreOffice would leave only the head of this table at the foot of a page
        if p.style.name == "Caption" and "Bỏ từng thành phần của phiên bản đầu" in p.text:
            p.paragraph_format.page_break_before = True
    for p in doc.element.body.iter(qn("w:p")):
        runs = []
        for r in list(p.iter(qn("w:r"))):
            f = r.find(qn("w:fldChar"))
            kind = f.get(qn("w:fldCharType")) if f is not None else None
            if kind == "begin":
                runs = []
            runs.append(r)
            if kind == "end":
                code = next((x.find(qn("w:instrText")).text for x in runs if x.find(qn("w:instrText")) is not None), "")
                if code.split()[:1] in (["STYLEREF"], ["SEQ"]):
                    for x in runs:
                        if x.find(qn("w:t")) is None:
                            x.getparent().remove(x)
                runs = []
    doc.save(str(docx))


def front_pages(pdf) -> int:
    """How many pages stand before the abstract, which is page 1."""
    pages = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout.split("\f")
    return next(i for i, p in enumerate(pages) if p.strip().startswith(ABSTRACT))


pages_v8 = v.pages_of


def pages_of(pdf):
    skip = front_pages(pdf) - 2
    return {k: n - skip for k, n in pages_v8(pdf).items()}


v.Report, v.for_print, v.pages_of = Report, for_print, pages_of
if __name__ == "__main__":
    v.main()
