"""Word report of Đồ án 1 (five chapters + appendices) from word/v8/00..06*.tex.

    ~/robotarm-vla/venv/bin/python word/v8/build_v8.py --check      only read the chapters, list every error with file:line
    ~/robotarm-vla/venv/bin/python word/v8/build_v8.py              -> word/Bao_cao_Do_an_1_Formatted.docx and .pdf
    ... --src DIR --out DIR/NAME.docx                                other chapters / output, for trials

The PDF comes from LibreOffice: `soffice` on the PATH, or the command in $SOFFICE_SH (called with the .docx path and an
output folder). The page number of every bookmark is read back from the PDF and written into the contents, the two lists
and the page references; this repeats until no number changes, so the file is right when opened, without updating fields.
All fields are real (TOC, TOC \\c, SEQ, REF, PAGEREF, PAGE), so Word can still update them.
"""
from __future__ import annotations

import argparse
import hashlib
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

from docx.enum.style import WD_STYLE_TYPE  # noqa: E402
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL  # noqa: E402
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER  # noqa: E402
from docx.opc.constants import RELATIONSHIP_TYPE  # noqa: E402
from docx.shared import Cm, Pt  # noqa: E402
from docx.table import _Cell  # noqa: E402
from docx.text.paragraph import Paragraph  # noqa: E402
from PIL import Image, ImageFont  # noqa: E402

import build_docx as base  # noqa: E402
from build_docx import FONT, REPORT, SIZE, TEXT_H, TEXT_W, Builder, Document, el, group, para_format, qn, set_font  # noqa: E402
from omml import SYMBOL, omath  # noqa: E402

OUT = HERE.parent / "Bao_cao_Do_an_1_Formatted.docx"
FILES = ["00-phan-dau.tex", "01-gioi-thieu.tex", "02-co-so-ly-thuyet.tex", "03-thiet-ke.tex", "04-thu-nghiem.tex", "05-ket-luan.tex", "06-phu-luc.tex"]
TITLE = "Hệ thống điều khiển phân tầng đa phương thức cho cánh tay robot 6 bậc tự do dựa trên thị giác và ngôn ngữ"
ENGLISH = "A Hierarchical Multimodal Control System for a 6-DoF Robotic Arm Based on Vision and Language"
AUTHORS = "Lê Bảo Long, Phạm Duy Hưng"
MONO, MONO_SIZE = "Courier New", 11.5
TERM = {"figure": "Hình", "table": "Bảng", "equation": "Phương_trình"}
REFS = "TÀI LIỆU THAM KHẢO"
PAD = 0.42                                                    # cm, left + right cell margins (0.21 cm each)
HEAD_FILL, GROUP_FILL, RULE = "DCE6F0", "F1F4F8", "7F8C9B"     # tables: heading row, group rows, thin rules
STATUS = {"Đạt": "DDEFE0", "Chưa đạt": "F8DCD6", "Chưa đánh giá": "ECECEC"}   # the word says it, the colour only helps
PT = 2.54 / 72


def face(file: str):
    for f in (file, f"/usr/share/fonts/truetype/liberation/{file}"):
        try:
            return ImageFont.truetype(f, 100)
        except OSError:
            continue
    raise SystemExit(f"thiếu phông {file} (cùng bề rộng chữ với Times New Roman), cần để tính bề rộng cột")


SERIF, BOLD = face("LiberationSerif-Regular.ttf"), face("LiberationSerif-Bold.ttf")


def cm(text: str, bold=False, size=SIZE) -> float:
    return (BOLD if bold else SERIF).getlength(text) / 100 * size * PT


class BuildErrors(Exception):
    pass


class Report(Builder):
    def __init__(self, src: Path, prev=None, pages=None, strict=True):
        self.src, self.strict = src, strict
        self.read()
        self.doc = Document()
        self.errors: list[str] = []
        self.notes: list[str] = []
        self.n = {"Hình": 0, "Bảng": 0, "Phương_trình": 0}
        self.bookmark_id = 0
        self.labels = {}
        self.cached = self._numbers()
        self.refs = self._bibliography()
        self.toc_entries, self.cap_entries = [], {"Hình": [], "Bảng": []}
        self.prev = prev or {"toc": [], "cap": {"Hình": [], "Bảng": []}}
        self.pages = pages or {}
        self.contents_done, self.unlabelled = False, 0
        self.last = "start"                                   # start | heading | table | text
        self._styles()
        self._numbering()
        self._settings()

    # ------------------------------------------------------------------------------------ the chapters
    def read(self):
        """All chapters in one string; comments go, line breaks stay, so a position still gives file and line."""
        self.spans, self.missing, text = [], [], ""
        for name in FILES:
            f = self.src / name
            if not f.exists():
                self.missing.append(name)
                continue
            raw = f.read_text()
            keep = re.split(r"(\\begin\{verbatim\}.*?\\end\{verbatim\})", raw, flags=re.S)
            raw = "".join(s if i % 2 else re.sub(r"(?<!\\)%[^\n]*", "", s) for i, s in enumerate(keep))
            if name[:2] == "06":
                raw = "\\appendix " + raw
            elif name[:2] == "05":
                raw += "\n\\printbibliography\n"
            self.spans.append((len(text), name))
            text += raw + "\n\n"
        if r"\tableofcontents" not in text:
            front = next((s for s, n in self.spans if n[:2] == "01"), 0)
            m = re.search(r"\\section\*(\[\w+\])?\{[^}]*(viết tắt|VIẾT TẮT)[^}]*\}", text[:front or None])
            at = m.start() if m else front
            ins = "\\tableofcontents \\listoffigures \\listoftables "       # same line: line numbers stay right
            text = text[:at] + ins + text[at:]
            self.spans = [(s + (len(ins) if s >= at and s else 0), n) for s, n in self.spans]
        self.body = text

    def where(self, pos: int) -> str:
        start, name = max(((s, n) for s, n in self.spans if s <= pos), default=(0, "?"))
        return f"{name}:{self.body.count(chr(10), start, pos) + 1}"

    def fail(self, pos: int, msg):
        self.errors.append(f"{self.where(pos)}: {msg}")

    def _numbers(self) -> dict[str, str]:
        """label -> shown number; self.kind: label -> what it is. The same walk gives the widest heading labels."""
        out, count, heads, appendix = {}, {"figure": 0, "table": 0, "equation": 0}, [0, 0, 0], False
        self.kind: dict[str, str] = {}
        self.alias: dict[str, str] = {}
        self.heading_labels = {k: [] for k in ("1", "2", "3", "A1", "A2", "A3")}
        body = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", lambda m: re.sub(r"[^\n]", " ", m[0]), self.body, flags=re.S)
        pat = re.compile(r"\\begin\{(figure|table|equation|longtable)\}(.*?)\\end\{\1\}|\\((?:sub){0,2})section\{|\\(appendix)\b", re.S)

        def put(label, kind, number, pos):
            if label in out:
                self.fail(pos, f"nhãn {label} đã dùng ở chỗ khác")
            out[label], self.kind[label] = number, kind

        at = 0
        while m := pat.search(body, at):
            at = m.end()
            if m[4]:
                appendix, heads = True, [0, 0, 0]
            elif m[1]:
                env = "table" if m[1] == "longtable" else m[1]
                if m[1] == "longtable" and r"\caption" not in m[2]:
                    continue
                count[env] += 1
                for lab in re.findall(r"\\label\{(.*?)\}", m[2]):
                    put(lab, env, str(count[env]), m.start())
            else:
                level = len(m[3]) // 3
                heads = heads[:level] + [heads[level] + 1] + [0] * (2 - level)
                if level and not heads[level - 1]:
                    self.fail(m.start(), "đề mục nhảy cấp")
                first = chr(64 + heads[0]) if appendix else str(heads[0])
                number = ".".join([first] + [str(h) for h in heads[1:level + 1]])
                shown = ("PHỤ LỤC " if appendix else "CHƯƠNG ") + number if level == 0 else number
                self.heading_labels[("A" if appendix else "") + str(level + 1)].append(shown + ".")
                _, at = group(body, m.end() - 1)
                first_label = None
                while lab := re.match(r"\s*\\label\{(.*?)\}", body[at:]):     # several labels: all lead to this heading
                    at += lab.end()
                    put(lab[1], "appendix" if appendix and level == 0 else "chapter" if level == 0 else "section", number, m.start())
                    first_label = first_label or lab[1]
                    self.alias[lab[1]] = first_label
        return out

    def _bibliography(self):
        text, known = (REPORT / "references.bib").read_text(), []
        known = re.findall(r"@\w+\{([^,]+),", text)
        for m in re.finditer(r"\\cite\{(.*?)\}", self.body):
            for k in m[1].split(","):
                if k.strip() not in known:
                    self.fail(m.start(), f"nguồn {k.strip()!r} không có trong references.bib")
        return super()._bibliography()

    # ------------------------------------------------------------------------------------ styles and numbering
    def _styles(self):
        super()._styles()
        st = self.doc.styles
        tab = {k: max([cm(x, True) for x in v] or [0.0]) + 0.2 for k, v in self.heading_labels.items()}
        tab = {k: math.ceil(v * 100) / 100 for k, v in tab.items()}       # number at 0, text at the widest label + 0.2 cm
        self.tab = tab

        def hang(s, w):
            s.paragraph_format.left_indent, s.paragraph_format.first_line_indent = Cm(w), Cm(-w)
            for t in list(s.paragraph_format.tab_stops):
                s.paragraph_format.tab_stops.clear_all()
                break
            if w:
                s.paragraph_format.tab_stops.add_tab_stop(Cm(w))
            else:                                              # say "no hanging" outright, the parent style has one
                ind = s.element.pPr.find(qn("w:ind"))
                ind.attrib.pop(qn("w:firstLine"), None)
                ind.set(qn("w:hanging"), "0")

        def new(name, sid, parent, outline=None, nxt="Normal", **font):
            s = st.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            s.element.set(qn("w:styleId"), sid)
            s.base_style = st[parent]
            if font:
                set_font(s, **font)
            if nxt:
                s.next_paragraph_style = st[nxt]
            if outline is not None:
                ppr = s.element.get_or_add_pPr()
                ppr.append(el("w:outlineLvl", w_val=outline))
            return s

        for i in (1, 2, 3):
            hang(st[f"Heading {i}"], tab[str(i)])
        st["Heading 1"].paragraph_format.page_break_before = True
        st["Heading 1"].font.all_caps = True
        for i in range(4, 10):                                # not used in the text, but right when someone uses them
            s = st[f"Heading {i}"]
            set_font(s, bold=True, italic=False)
            para_format(s.paragraph_format, before=6, align=AL.LEFT)
            s.paragraph_format.keep_with_next = s.paragraph_format.keep_together = True
        for i in (1, 2, 3):
            hang(new(f"Appendix Heading {i}", f"AppendixHeading{i}", f"Heading {i}", outline=i - 1), tab[f"A{i}"])
        hang(new("Heading Unnumbered", "HeadingUnnumbered", "Heading 1", outline=0), 0)
        title = st["Front Title"]                              # the title of the contents itself: not in the contents
        para_format(title.paragraph_format, before=0, after=6, align=AL.LEFT)
        title.paragraph_format.page_break_before = title.paragraph_format.keep_with_next = True
        title.font.all_caps = True

        toc1 = max(tab["1"], tab["A1"])
        left = 0.0
        for lvl, w in ((1, toc1), (2, max(tab["2"], tab["A2"])), (3, max(tab["3"], tab["A3"]))):
            s = st[f"toc {lvl}"]
            s.paragraph_format.tab_stops.clear_all()
            left = {1: 0.0, 2: 0.6, 3: 1.2}[lvl]
            s.paragraph_format.left_indent, s.paragraph_format.first_line_indent = Cm(left + w), Cm(-w)
            s.paragraph_format.tab_stops.add_tab_stop(Cm(left + w))
            s.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            s.paragraph_format.right_indent = Cm(1.0)
        st["toc 1"].font.all_caps = True
        st["toc 1"].font.bold = True
        lof = st["table of figures"]
        lof.paragraph_format.right_indent = Cm(1.0)

        lst = st["List Text"]
        lst.paragraph_format.space_after = Pt(3)
        cap = st["Caption"]
        cap.paragraph_format.keep_together = True
        cell = st["Table Text"]
        cell.paragraph_format.space_before = cell.paragraph_format.space_after = Pt(2)
        for name, parent, align in (("Table Head", "Table Text", AL.CENTER),):
            s = new(name, name.replace(" ", ""), parent, nxt=None)
            s.paragraph_format.alignment, s.font.bold = align, True
            s.paragraph_format.keep_with_next = True
        s = new("Source Note", "SourceNote", "Normal", size=SIZE, italic=True)
        para_format(s.paragraph_format, before=3, after=6, align=AL.LEFT)
        s = new("Equation", "Equation", "Normal", size=SIZE)
        para_format(s.paragraph_format, before=3, after=6, align=AL.LEFT)
        s.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
        s.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        s = new("Body No Indent", "BodyNoIndent", "Normal", size=SIZE)
        s.paragraph_format.first_line_indent = Cm(0)
        code = st["Source Code"]
        set_font(code, size=11, name=MONO)
        bib = st["Bibliography Entry"]
        w = cm(f"[{max(len(self.refs), 1)}]") + 0.25
        hang(bib, round(w, 2))
        self.bib_tab = round(w, 2)
        c = st.add_style("Code Char", WD_STYLE_TYPE.CHARACTER)
        c.element.set(qn("w:styleId"), "CodeChar")
        set_font(c, size=MONO_SIZE, name=MONO)
        c = st.add_style("Hyperlink", WD_STYLE_TYPE.CHARACTER) if "Hyperlink" not in [x.name for x in st] else st["Hyperlink"]
        set_font(c)
        c.font.underline = True

    def _numbering(self):
        numbering = self.doc.part.numbering_part.element

        def lvl(ilvl, fmt, text, tab, start=0.0, style=None, bold=False, caps=False):
            x = el("w:lvl", w_ilvl=ilvl)
            x.append(el("w:start", w_val=1))
            x.append(el("w:numFmt", w_val=fmt))
            if style:
                x.append(el("w:pStyle", w_val=style))
            x.append(el("w:suff", w_val="tab"))
            x.append(el("w:lvlText", w_val=text))
            x.append(el("w:lvlJc", w_val="left"))
            ppr, tabs = el("w:pPr"), el("w:tabs")
            tabs.append(el("w:tab", w_val="num", w_pos=round(tab * 567)))
            ppr.append(tabs)
            ppr.append(el("w:ind", w_left=round(tab * 567), w_hanging=round((tab - start) * 567)))
            x.append(ppr)
            rpr = el("w:rPr")
            rpr.append(el("w:rFonts", w_ascii=FONT, w_hAnsi=FONT, w_cs=FONT, w_eastAsia=FONT))
            rpr.append(el("w:b", w_val=int(bold)))
            rpr.append(el("w:i", w_val=0))
            if caps:
                rpr.append(el("w:caps"))
            rpr.append(el("w:color", w_val="000000"))
            rpr.append(el("w:sz", w_val=SIZE * 2))
            x.append(rpr)
            return x

        t = self.tab
        # the label text is "Chương\u00a0%1." shown in capitals, so a REF to it reads "Chương 1" inside a sentence
        lists = {90: [lvl(0, "decimal", "Chương\u00a0%1.", t["1"], style="Heading1", bold=True, caps=True), lvl(1, "decimal", "%1.%2.", t["2"], style="Heading2", bold=True),
                      lvl(2, "decimal", "%1.%2.%3.", t["3"], style="Heading3", bold=True)],
                 93: [lvl(0, "upperLetter", "Phụ lục\u00a0%1.", t["A1"], style="AppendixHeading1", bold=True, caps=True),
                      lvl(1, "decimal", "%1.%2.", t["A2"], style="AppendixHeading2", bold=True), lvl(2, "decimal", "%1.%2.%3.", t["A3"], style="AppendixHeading3", bold=True)],
                 91: [lvl(0, "bullet", "•", 1.0, 0.5), lvl(1, "bullet", "–", 1.6, 1.1)],
                 92: [lvl(0, "decimal", "%1.", 1.0, 0.4), lvl(1, "lowerLetter", "%2)", 1.6, 1.0)],
                 94: [lvl(0, "decimal", "[%1]", self.bib_tab, style="BibliographyEntry")]}
        for aid, levels in lists.items():
            a = el("w:abstractNum", w_abstractNumId=aid)
            a.append(el("w:multiLevelType", w_val="multilevel"))
            for x in levels:
                a.append(x)
            first = numbering.find(qn("w:num"))
            first.addprevious(a) if first is not None else numbering.append(a)
        for aid, names in ((90, [f"Heading {i}" for i in (1, 2, 3)]), (93, [f"Appendix Heading {i}" for i in (1, 2, 3)]), (94, ["Bibliography Entry"])):
            num = self._num(aid)
            for i, name in enumerate(names):
                numpr = self.doc.styles[name].element.get_or_add_pPr().get_or_add_numPr()
                numpr.get_or_add_ilvl().val, numpr.get_or_add_numId().val = i, num
        numpr = self.doc.styles["Heading Unnumbered"].element.get_or_add_pPr().get_or_add_numPr()
        numpr.get_or_add_numId().val = 0

    def _settings(self):
        super()._settings()
        s = self.doc.settings.element
        if (zoom := s.find(qn("w:zoom"))) is not None:
            zoom.set(qn("w:percent"), "100")
        s.remove(s.find(qn("w:updateFields")))                # results are already right; no question when the file opens

    # ------------------------------------------------------------------------------------ fields and marks
    @staticmethod
    def mark(label: str) -> str:
        return "_Ref_" + re.sub(r"[^A-Za-z0-9]", "_", label)[:24] + "_" + hashlib.md5(label.encode()).hexdigest()[:6]

    def number_mark(self, label: str) -> str:
        return self.mark(label).replace("_Ref_", "_Num_")

    def shown_page(self, mark: str) -> str:
        return str(self.pages.get(mark, "0"))

    def reference(self, par, label: str, before: str, bold: bool) -> str:
        """A REF field; returns the text of `before` that stays in front of it ("Hình~" goes into the field)."""
        if label not in self.cached and self.missing:          # trial build: the chapter with this label is not written yet
            self.notes.append(f"nhãn {label!r} chưa có (còn thiếu chương)")
            return before, ("QUOTE ??", "??")
        if label not in self.cached:
            raise ValueError(f"\\ref tới nhãn không tồn tại: {label!r}")
        kind, number, mark = self.kind[label], self.cached[label], self.mark(self.alias.get(label, label))
        m = re.search(r"(Hình|Bảng|Chương|Phụ lục|hình|bảng|chương|phụ lục|[Mm]ục|\()[\u00a0 ]?$", before)
        word = m[1] if m else None
        want = {"figure": "Hình", "table": "Bảng", "chapter": "Chương", "appendix": "Phụ lục"}.get(kind)
        if word and word != "(" and (want or "mục") != word.capitalize().replace("Mục", "mục"):
            raise ValueError(f"\\ref{{{label}}} là {want or ('công thức' if kind == 'equation' else 'mục')}, nhưng trong câu ghi {word!r}")
        if want and word == want:                             # the whole of "Hình 3", "Chương 2" is the field
            text = f"{word}\u00a0{number}"
            return before[:m.start()], (f"REF {mark} \\h" if kind in ("figure", "table") else f"REF {mark} \\w \\h", text)
        if kind in ("figure", "table"):
            return before, (f"REF {self.number_mark(label)} \\h", number)
        if kind == "equation":                                # the bookmark covers "(3)"
            if before.endswith("("):
                self.eat = ")"
                before = before[:-1]
            return before, (f"REF {mark} \\h", f"({number})")
        if want:
            raise ValueError(f"viết '{want}~\\ref{{{label}}}' (viết hoa chữ đầu, có ~)")
        return before, (f"REF {mark} \\w \\h", number)

    def hyperlink(self, par, url: str, text: str | None = None):
        rid = par.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
        h, r, rpr, t = el("w:hyperlink", r_id=rid, w_history=1), el("w:r"), el("w:rPr"), el("w:t")
        rpr.append(el("w:rStyle", w_val="Hyperlink"))
        t.text = text or url
        t.set(qn("xml:space"), "preserve")
        for a, b in ((r, rpr), (r, t), (h, r), (par._p, h)):
            a.append(b)

    # ------------------------------------------------------------------------------------ text inside a paragraph
    WRAP = {"textbf": "bold", "textit": "italic", "emph": "italic", "texttt": "mono", "code": "mono", "underline": "under", "textsubscript": "low", "textsuperscript": "high"}

    def inline(self, par, text: str, **look):
        text = re.sub(r"[ \t\n]+", " ", text.strip(" \t\n") if not look.pop("keep", False) else text)
        buf: list[str] = []

        def flush():
            if buf:
                shown = "".join(buf)
                if look.get("mono") and len(shown) > 24:       # a long path may break after "/": otherwise the line before it is stretched
                    shown = shown.replace("/", "/\u200b").removesuffix("\u200b")
                r = par.add_run(shown)
                if look.get("mono"):
                    r.style = self.doc.styles["Code Char"]
                r.bold, r.italic, r.underline = look.get("bold") or None, look.get("italic") or None, look.get("under") or None
                r.font.subscript, r.font.superscript = look.get("low") or None, look.get("high") or None
                buf.clear()

        i = 0
        while i < len(text):
            ch = text[i]
            if ch == "\\":
                m = re.match(r"\\([A-Za-z]+)\*?|\\(.)", text[i:])
                if not m:
                    raise ValueError("dấu \\ lẻ ở cuối")
                word, sym = m[1], m[2]
                i += m.end()
                if sym:
                    if sym == "\\":
                        flush()
                        par.add_run().add_break()
                    elif sym == "(":
                        end = text.index("\\)", i)
                        flush()
                        par._p.append(omath(text[i:end]))
                        i = end + 2
                    elif sym in "_%& #${}":
                        buf.append(sym)
                    elif sym == ",":
                        buf.append("\u202f")
                    else:
                        raise ValueError(f"lệnh lạ \\{sym}")
                elif word in self.WRAP:
                    inside, i = group(text, i)
                    flush()
                    self.inline(par, inside, keep=True, **{**look, self.WRAP[word]: True})
                elif word == "cite":
                    inside, i = group(text, i)
                    order = [e["key"] for e in self.refs]
                    nums = sorted(order.index(k.strip()) + 1 for k in inside.split(","))
                    flush()
                    for k, n in enumerate(nums):
                        if k:
                            par.add_run(", ")
                        self.field(par, f"REF {self.mark('bib:' + order[n - 1])} \\r \\h", f"[{n}]", bold=look.get("bold", False))
                elif word in ("ref", "eqref"):
                    inside, i = group(text, i)
                    self.eat = ""
                    kept, (instr, shown) = self.reference(par, inside, "".join(buf), look.get("bold", False))
                    buf[:] = [kept] if kept else []
                    flush()
                    self.field(par, instr, shown, bold=look.get("bold", False))
                    if self.eat and text.startswith(self.eat, i):
                        i += 1
                elif word == "pageref":
                    inside, i = group(text, i)
                    if inside not in self.cached:
                        raise ValueError(f"\\pageref tới nhãn không tồn tại: {inside!r}")
                    flush()
                    mark = self.mark(self.alias.get(inside, inside))
                    self.field(par, f"PAGEREF {mark} \\h", self.shown_page(mark))
                elif word == "url":
                    inside, i = group(text, i)
                    flush()
                    self.hyperlink(par, inside.replace("\\_", "_").replace("\\%", "%"))
                elif word == "href":
                    url, i = group(text, i)
                    inside, i = group(text, i)
                    flush()
                    self.hyperlink(par, url.replace("\\_", "_").replace("\\%", "%").replace("\\#", "#"), self.plain(inside))
                elif word in ("ldots", "dots"):
                    buf.append("…")
                    i += text.startswith("{}", i) * 2
                elif word == "noindent":
                    i += text.startswith(" ", i)
                else:
                    raise ValueError(f"lệnh lạ \\{word}")
            elif ch == "$":
                end = re.compile(r"(?<!\\)\$").search(text, i + 1)
                if not end:
                    raise ValueError("thiếu dấu $ đóng")
                flush()
                if m := re.fullmatch(r"\^\{?([-\d]+)\}?", text[i + 1:end.start()]):      # "m/s$^2$": plain superscript
                    self.inline(par, m[1].replace("-", "−"), **{**look, "high": True})
                elif sign := self.sign(text[i + 1:end.start()]):      # a lone "<" or "×" between words is text, not an equation
                    self.inline(par, sign, keep=True, **look)
                else:
                    par._p.append(omath(text[i + 1:end.start()]))
                i = end.end()
            elif text.startswith("---", i):
                buf.append("—")
                i += 3
            elif text.startswith("--", i) and not look.get("mono"):
                buf.append("–")
                i += 2
            elif text.startswith("``", i) or text.startswith("''", i):
                buf.append("“" if ch == "`" else "”")
                i += 2
            elif ch == "~":
                buf.append("\u00a0")
                i += 1
            elif ch in "{}":
                raise ValueError(f"ngoặc {ch} lẻ gần {text[max(0, i - 30):i + 30]!r}")
            else:
                buf.append(ch)
                i += 1
        flush()

    @staticmethod
    def sign(src: str) -> str | None:
        src = src.strip()
        return src if src in ("<", ">", "=", "+") else "−" if src == "-" else SYMBOL.get(src[1:]) if src.startswith("\\") and src[1:] not in ("quad", "qquad") else None

    def plain(self, text: str) -> str:
        scratch = Paragraph(el("w:p"), self.doc._body)
        self.inline(scratch, text)
        return "".join(t.text or "" if t.tag != qn("w:tab") else " " for t in scratch._p.iter(qn("w:t"), qn("m:t")))

    # ------------------------------------------------------------------------------------ blocks
    def add(self, style=None, kind="text"):
        p = self.doc.add_paragraph(style=style)
        if self.last == "table" and kind != "note":           # space under a table that has no source line
            p.paragraph_format.space_before = Pt(max(6, (p.style.paragraph_format.space_before or Pt(0)).pt))
        self.last = kind
        return p

    def paragraph(self, text: str, style=None):
        if style is None and re.match(r"\\noindent\b|\\textbf\{(Từ khóa|Keywords)", text):
            style = "Body No Indent"
        p = self.add(style=style)
        self.inline(p, text)
        return p

    def heading(self, level: int, title: str, label: str | None, look="number", same_page=False):
        before = self.last
        listed = look != "plain" or self.contents_done         # the abstract stands before the contents: not listed there
        style = {"number": f"Heading {level}", "appendix": f"Appendix Heading {level}", "plain": "Heading Unnumbered" if listed else "Front Title"}[look]
        p = self.add(style=style, kind="heading")
        fmt = p.paragraph_format
        if level == 1 and not same_page:
            fmt.space_before = Pt(0)                           # top of a page
        elif before == "heading":
            fmt.space_before = Pt(0)                           # 6 pt between two headings
        elif before == "table":
            fmt.space_before = None                            # the style's own 12 or 6 pt
        if same_page:
            fmt.page_break_before = False
        key = {"number": "", "appendix": "A"}.get(look)
        number = ""
        if key is not None:
            seen = self.__dict__.setdefault("seen", {})
            k = seen[key + str(level)] = seen.get(key + str(level), -1) + 1
            number = self.heading_labels[key + str(level)][k]
        self.unlabelled += not label
        name = self.mark(label) if label else self.mark(f"toc:{self.unlabelled}").replace("_Ref_", "_Toc_")
        self.bookmark(p, name, True)
        self.inline(p, title)
        self.bookmark(p, name, False)
        if listed:
            self.toc_entries.append((level, (number + "\t" if number else "") + self.plain(title), name))

    def caption(self, kind: str, text: str, label: str | None, above: bool):
        p = self.add(style="Caption", kind="caption")
        p.paragraph_format.keep_with_next = above
        self.n[kind] += 1
        label = label or f"auto-{kind}-{self.n[kind]}"
        if self.cached.get(label, str(self.n[kind])) != str(self.n[kind]) and not self.errors:
            raise ValueError(f"số của {label} không khớp: {self.n[kind]} và {self.cached[label]}")
        outer, inner = self.mark(label), self.number_mark(label)
        self.bookmark(p, outer, True)
        first = self._open
        p.add_run(kind + "\u00a0").bold = True
        self.bookmark(p, inner, True)
        self.field(p, f"SEQ {kind} \\* ARABIC", str(self.n[kind]), bold=True)
        self.bookmark(p, inner, False)
        self._open = first
        self.bookmark(p, outer, False)
        p.add_run(".").bold = True
        p.add_run(" ")
        text = text.strip().removesuffix(".")
        self.inline(p, text)
        self.cap_entries[kind].append((f"{kind}\u00a0{self.n[kind]}. " + self.plain(text), outer))

    @staticmethod
    def raster(path: Path) -> Path:
        if path.suffix.lower() != ".pdf":
            return path
        out = HERE / "build" / (path.stem + ".png")
        out.parent.mkdir(exist_ok=True)
        if not out.exists() or out.stat().st_mtime < path.stat().st_mtime:
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-scale-to-x", "1890", "-scale-to-y", "-1", str(path), str(out.with_suffix(""))], check=True)
        return out

    def notes_of(self, body: str) -> list[tuple[str, str]]:
        return [(m[1], group(body, m.end() - 1)[0]) for m in re.finditer(r"\\(nguon|ghichu)\{", body)]

    def source(self, notes, keep=None):
        for k, (what, text) in enumerate(notes):
            head = {"nguon": "Nguồn: ", "ghichu": "Ghi chú: "}[what]
            p = self.add(style="Source Note", kind="note")
            self.inline(p, text if text.startswith(head.strip()) else head + text)
            p.paragraph_format.keep_with_next = k < len(notes) - 1 or None

    def known(self, body: str, allowed: str):
        """Any command of a float outside the ones read here is an error, so nothing disappears silently."""
        for word in re.findall(r"\\([A-Za-z]+)", body):
            if word not in allowed.split():
                raise ValueError(f"lệnh lạ \\{word} trong khối")

    def cut(self, body: str, word: str) -> tuple[str | None, str]:
        m = re.search(rf"\\{word}\s*(?:\[[^\]]*\])?\{{", body)
        if not m:
            return None, body
        inside, end = group(body, m.end() - 1)
        return inside, body[:m.start()] + body[end:]

    def figure(self, body: str):
        caption, rest = self.cut(body, "caption")
        label, rest = self.cut(rest, "label")
        alt, rest = self.cut(rest, "alt")
        notes = self.notes_of(rest)
        for w in ("nguon", "ghichu"):
            while f"\\{w}{{" in rest:
                _, rest = self.cut(rest, w)
        if not caption or not label:
            raise ValueError("figure cần \\caption và \\label")
        images = re.findall(r"\\includegraphics\s*(?:\[([^\]]*)\])?\{(.*?)\}", rest)
        rest = re.sub(r"\\includegraphics\s*(\[[^\]]*\])?\{.*?\}", "", rest)
        self.known(rest, "centering small footnotesize hfill quad")
        if not images:
            raise ValueError("figure không có \\includegraphics (hình TikZ phải là ảnh)")
        sizes = []
        for opt, path in images:
            m = re.search(r"width=([\d.]*)\\(?:text|line|column)width", opt or "")
            c = re.search(r"width=([\d.]+)cm", opt or "")
            want = float(c[1]) if c else TEXT_W * float(m[1] or 1) if m else TEXT_W
            f = REPORT / path
            if not f.exists():
                raise ValueError(f"không có tệp ảnh {path}")
            sizes.append((self.raster(f), min(want, TEXT_W)))
        p = None
        used = TEXT_W + 1
        for image, width in sizes:
            with Image.open(image) as im:
                w, h = im.size
            top = TEXT_H - 5.7 if len(sizes) == 1 else 12.0            # room for the caption and the source on the same page
            if width * h / w > top:
                self.notes.append(f"{label}: thu nhỏ còn {top * w / h:.1f} cm để vừa trang")
                width = top * w / h
            if w / (width / 2.54) < 150:
                self.notes.append(f"{label}: chỉ {w / (width / 2.54):.0f} ppi ở cỡ in")
            if used + width > TEXT_W + 0.01:
                p, used = self.add(style="Figure"), 0.0
            pic = p.add_run().add_picture(str(image), width=Cm(width))
            pic._inline.docPr.set("descr", self.plain(alt or caption))
            for side in ("distT", "distB", "distL", "distR"):   # without these LibreOffice adds 0.3 cm on the left
                pic._inline.set(side, "0")
            pic._inline.docPr.set("name", f"Hình {self.n['Hình'] + 1}")
            used += width
        self.caption("Hình", caption, label, above=False)
        if notes:
            self.doc.paragraphs[-1].paragraph_format.keep_with_next = True
        self.source(notes)

    # ---- tables
    @staticmethod
    def split_rows(text: str) -> list[str]:
        """Split at \\\\ outside braces, math and environments."""
        out, cur, i, depth, dollar, env = [], "", 0, 0, False, 0
        while i < len(text):
            if text.startswith(r"\begin{", i) or text.startswith(r"\end{", i):
                env += 1 if text[i + 1] == "b" else -1
            if text.startswith("\\\\", i) and not (depth or dollar or env):
                out.append(cur)
                cur, i = "", i + 2
                if m := re.match(r"\s*\[[\d.]+(pt|em|ex|cm|mm)\]", text[i:]):
                    i += m.end()
                continue
            if text[i] == "\\":
                cur, i = cur + text[i:i + 2], i + 2
                continue
            dollar ^= text[i] == "$"
            depth += (text[i] == "{") - (text[i] == "}")
            cur, i = cur + text[i], i + 1
        return [r for r in out + [cur] if r.strip()]

    @staticmethod
    def split_cells(row: str) -> list[str]:
        out, depth, dollar, i = [""], 0, False, 0
        while i < len(row):
            if row[i] == "\\":
                out[-1], i = out[-1] + row[i:i + 2], i + 2
                continue
            dollar ^= row[i] == "$"
            depth += (row[i] == "{") - (row[i] == "}")
            if row[i] == "&" and not depth and not dollar:
                out.append("")
            else:
                out[-1] += row[i]
            i += 1
        return [c.strip() for c in out]

    def cells(self, row: str, n: int) -> list[tuple[str, int, str | None]]:
        out = []
        for c in self.split_cells(row):
            if m := re.match(r"\\multicolumn\{(\d+)\}\{([^{}]*(?:\{[^}]*\})?[^{}]*)\}\s*", c):
                inside, end = group(c, m.end())
                if c[end:].strip():
                    raise ValueError(f"chữ thừa sau \\multicolumn: {c[end:]!r}")
                out.append((inside, int(m[1]), next((x for x in m[2] if x in "lcr"), "l")))
            else:
                out.append((c, 1, None))
        if (total := sum(s for _, s, _ in out)) != n:
            raise ValueError(f"hàng có {total} ô, bảng có {n} cột: {row.strip()[:70]!r}")
        return out

    NUMBER = re.compile(r"[-−–+±<>≤≥≈~\d.,%\s\u00a0]*\d[-−–+±<>≤≥≈~\d.,%\s\u00a0]*")
    EMPTY = {"", "-", "–", "—", "−"}

    def fit(self, cols, head, rows) -> list[float]:
        """Column widths (sum 16 cm): never narrower than the longest word, the rest shared so that the table is short."""
        n = len(cols)
        words = [[] for _ in rows]
        need = [0.8] * n
        for r, row in enumerate(rows):
            at = 0
            for text, span, _ in row:
                shown = self.plain(text)
                mono = r"\texttt" in text or r"\code" in text
                sums = re.search(r"(?<!\\)\$", text) and not self.sign(text.strip("$ "))      # an equation is set wider than its letters
                if sums:
                    shown = unicodedata.normalize("NFKC", shown)
                size = [cm(w, r < head or shown.strip() in STATUS) * (1.22 if mono else 1.0) + (0.15 * len(w) if sums and len(w) < 14 else 0) for w in re.split(r"[ \u200b]+", shown) if w]
                words[r].append((at, span, size))
                if span == 1:
                    need[at] = max([need[at]] + [min(s, 6.0) + PAD + 0.06 for s in size])
                at += span
        fixed = [float(p) * TEXT_W if p else 0 for p, _ in cols]
        if sum(need) > TEXT_W + 0.01:
            raise ValueError(f"bảng quá rộng: riêng từ dài nhất của các cột đã cần {sum(need):.1f} cm > 16 cm ({', '.join(f'{x:.1f}' for x in need)}); tách bảng hoặc rút gọn đầu cột")
        width = list(need)
        given = None
        if all(fixed):                                         # every width given: keep the proportions, unless the table gets much longer
            want = [f * TEXT_W / sum(fixed) for f in fixed]
            width = [max(a, b) for a, b in zip(want, need)]
            while (over := sum(width) - TEXT_W) > 0.001:
                k = max(range(n), key=lambda i: width[i] - need[i])
                width[k] -= min(over, 0.1, width[k] - need[k])
            given, width = width, list(need)

        def lines(size, room):
            count, x = 1, 0.0
            for s in size:
                if s > room:                                   # a path or address longer than the column breaks inside
                    count, s = count + int(s / room), s % room
                if x and x + 0.115 + s > room:
                    count, x = count + 1, s
                else:
                    x += s + (0.115 if x else 0)
            return count

        def height(w):
            total = 0.0
            for row in words:
                ls = [lines(size, sum(w[at:at + span]) - PAD) for at, span, size in row]
                total += max(ls) + 0.06 * sum(ls)
            return total
        now = height(width)
        while TEXT_W - sum(width) > 0.05:
            step = min(0.15, TEXT_W - sum(width))
            best, gain = None, 1e-9
            for reach in (1, 3, 8, 16, 30):                            # one step may not remove a line; look further
                d = min(step * reach, TEXT_W - sum(width))
                for i in range(n):
                    g = (now - height([w + d * (k == i) for k, w in enumerate(width)])) / d
                    if g > gain:
                        best, gain, by = i, g, d
                if best is not None:
                    break
            if best is None:                                   # nothing left to win: share the rest evenly over the columns
                rest = TEXT_W - sum(width)
                width = [w + rest * (w / sum(width)) for w in width]
                break
            width[best] += by
            now = height(width)
        width = [w * TEXT_W / sum(width) for w in width]
        return given if given and height(given) <= 1.0 * height(width) else width

    def table(self, colspec: str, body: str, caption, notes=()):
        spec = re.sub(r"@\{[^}]*\}|\||>\{[^}]*(\{[^}]*\})?[^}]*\}", "", colspec)
        cols = re.findall(r"[pm]\{([0-9.]+)\\(?:text|line)width\}|([Xlrc])", spec)
        cols = [(p, k) for p, k in cols]
        if re.sub(r"[pm]\{[0-9.]+\\(?:text|line)width\}|[Xlrc\s]", "", spec):
            raise ValueError(f"khai báo cột không đọc được: {colspec!r}")
        body = re.sub(r"\\(toprule|bottomrule|hline|addlinespace(\[[^\]]*\])?|cmidrule(\([lr]+\))?\{[^}]*\})", "", body)
        for w in ("endfirsthead", "endfoot", "endlastfoot"):
            if f"\\{w}" in body:
                raise ValueError(f"bỏ \\{w}: hàng đầu tự lặp lại")
        body = body.replace(r"\endhead", "")
        if r"\midrule" not in body:
            raise ValueError("bảng cần một hàng đầu rồi \\midrule")
        head, rest = body.split(r"\midrule", 1)
        n = len(cols)
        top = [self.cells(r, n) for r in self.split_rows(head)]
        rows = top + [self.cells(r, n) for r in self.split_rows(rest.replace(r"\midrule", ""))]
        top_n = len(top)
        if not top_n or len(rows) == top_n:
            raise ValueError("bảng thiếu hàng đầu hoặc thiếu dữ liệu")
        widths = self.fit(cols, top_n, rows)
        align = []
        for i in range(n):                                     # one alignment for the whole column
            col = []
            for row in rows[top_n:]:
                at = 0
                for text, span, _ in row:
                    if at == i and span == 1:
                        col.append(self.plain(text))
                    at += span
            full = [c for c in col if c not in self.EMPTY]
            share = sum(bool(self.NUMBER.fullmatch(c)) for c in full) / max(len(full), 1)
            if full and share == 1:
                align.append(AL.RIGHT if cols[i][1] != "c" else AL.CENTER)
            elif cols[i][1] in ("r", "c") and (cols[i][1] == "c" or any(re.search(r"\d", c) for c in full)):
                align.append(AL.CENTER if max(map(len, full), default=0) <= 28 else AL.LEFT)
            else:
                align.append(AL.LEFT)
        if caption:
            self.caption("Bảng", caption[0], caption[1], above=True)
        else:
            self.last = "text"

        t = self.doc.add_table(rows=len(rows), cols=n)
        t.alignment, t.autofit = WD_TABLE_ALIGNMENT.LEFT, False
        pr = t._tbl.tblPr
        for child in list(pr):
            pr.remove(child)
        twips = [round(w * 567) for w in widths]
        twips[-1] -= max(0, sum(twips) - round(TEXT_W * 567))
        borders, margins = el("w:tblBorders"), el("w:tblCellMar")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(el(f"w:{side}", w_val="single", w_sz=4, w_space=0, w_color=RULE))
        for side in ("left", "right"):
            margins.append(el(f"w:{side}", w_w=round(PAD / 2 * 567), w_type="dxa"))
        for e in (el("w:tblW", w_w=sum(twips), w_type="dxa"), el("w:jc", w_val="left"), el("w:tblInd", w_w=0, w_type="dxa"), borders, el("w:tblLayout", w_type="fixed"), margins,
                  el("w:tblLook", w_val="0020", w_firstRow=1, w_lastRow=0, w_firstColumn=0, w_lastColumn=0, w_noHBand=1, w_noVBand=1)):
            pr.append(e)
        for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), twips):
            g.set(qn("w:w"), str(w))
        # a table lower than a quarter of a page stays in one piece, with its caption and source
        # (one with group rows, up to 0.4 of a page: LibreOffice cannot keep a group row with the row after it, Word can)
        group = [r >= top_n and len(cells) == 1 and n > 1 for r, cells in enumerate(rows)]
        tall = self.height(rows, widths, top_n) / TEXT_H
        short = len(rows) <= 9 and tall < 0.25 or any(group) and tall < 0.4
        for r, cells in enumerate(rows):
            tr = t.rows[r]._tr
            trpr = tr.get_or_add_trPr()
            trpr.append(el("w:cantSplit"))
            if r < top_n:
                trpr.append(el("w:tblHeader"))
            tcs, at = list(tr.tc_lst), 0
            for text, span, forced in cells:
                tc = tcs[at]
                for extra in tcs[at + 1:at + span]:
                    tr.remove(extra)
                tcpr = tc.get_or_add_tcPr()
                for child in list(tcpr):
                    tcpr.remove(child)
                tcpr.append(el("w:tcW", w_w=sum(twips[at:at + span]), w_type="dxa"))
                if span > 1:
                    tcpr.append(el("w:gridSpan", w_val=span))
                shown = self.plain(text).strip()
                fill = HEAD_FILL if r < top_n else GROUP_FILL if group[r] else STATUS.get(shown) if at + span == n else None
                if fill:
                    tcpr.append(el("w:shd", w_val="clear", w_color="auto", w_fill=fill))
                cell = _Cell(tc, t)
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = cell.paragraphs[0]
                p.style = self.doc.styles["Table Head" if r < top_n else "Table Text"]
                if r >= top_n:
                    side = {"l": AL.LEFT, "c": AL.CENTER, "r": AL.RIGHT}[forced] if forced else align[at]
                    if side != AL.LEFT:
                        p.alignment = side
                    if short and (r < len(rows) - 1 or notes) or not short and (r == top_n or group[r] or r == len(rows) - 2 or r == len(rows) - 1 and notes):
                        p.paragraph_format.keep_with_next = True
                self.inline(p, re.sub(r"^\\textbf\{(.*)\}$", r"\1", text) if r < top_n and text.count(r"\textbf") == 1 else r"\textbf{" + text + "}" if fill in STATUS.values() else text)
                at += span
        self.last = "table"
        self.source(notes)

    def height(self, rows, widths, head) -> float:
        line = SIZE * 1.15 * 1.15 * PT
        total = 0.0
        for r, row in enumerate(rows):
            at, most = 0, 1
            for text, span, _ in row:
                room = sum(widths[at:at + span]) - PAD
                most = max(most, math.ceil(cm(self.plain(text), r < head) / room * 1.08))
                at += span
            total += most * line + 3 * PT
        return total

    # ---- lists, code, equations
    def listing(self, kind: str, body: str, level=0):
        body = re.sub(r"^\s*\[[^\]]*\]", "", body)
        num = self._num(91 if kind == "itemize" else 92)
        parts, depth, cur = [], 0, None
        for tok in re.split(r"(\\begin\{(?:itemize|enumerate)\}|\\end\{(?:itemize|enumerate)\}|\\item\b)", body):
            if tok == r"\item" and depth == 0:
                if cur is not None:
                    parts.append(cur)
                cur = ""
                continue
            depth += tok.startswith(r"\begin{") - tok.startswith(r"\end{")
            if cur is None:
                if tok.strip():
                    raise ValueError(f"chữ trước \\item đầu tiên: {tok.strip()[:40]!r}")
                continue
            cur += tok
        parts.append(cur or "")
        for item in parts:
            text, *inner = re.split(r"(?=\\begin\{(?:itemize|enumerate)\})", item, maxsplit=1)
            p = self.add(style="List Text")
            numpr = p._p.get_or_add_pPr().get_or_add_numPr()
            numpr.get_or_add_ilvl().val, numpr.get_or_add_numId().val = level, num
            self.inline(p, text)
            if inner:
                if level:
                    raise ValueError("danh sách lồng quá hai cấp")
                m = re.fullmatch(r"\\begin\{(\w+)\}(.*)\\end\{\1\}\s*", inner[0], re.S)
                if not m:
                    raise ValueError("chữ sau danh sách con: tách thành \\item khác")
                self.listing(m[1], m[2], 1)
        if level == 0:
            self.doc.paragraphs[-1].paragraph_format.space_after = Pt(6)

    def code(self, body: str):
        lines = body.strip("\n").split("\n")
        if (longest := max(map(len, lines))) > 68:
            self.notes.append(f"dòng mã dài {longest} ký tự, Word sẽ tự xuống dòng")
        p = self.add(style="Source Code")
        for k, line in enumerate(lines):
            if k:
                p.add_run().add_break()
            p.add_run(line)
        p.paragraph_format.keep_together = len(lines) <= 30

    def equation(self, body: str, numbered: bool):
        label, src = self.cut(body, "label")
        p = self.add(style="Equation")
        if self.doc.paragraphs[-2].style.name in ("Normal", "Body No Indent"):
            self.doc.paragraphs[-2].paragraph_format.keep_with_next = True
        p.add_run("\t")
        p._p.append(omath(src.strip()))
        if numbered:
            if not label:
                raise ValueError("equation cần \\label (hoặc dùng \\[ \\] nếu không đánh số)")
            self.n["Phương_trình"] += 1
            p.add_run("\t")
            self.bookmark(p, self.mark(label), True)
            p.add_run("(")
            self.field(p, "SEQ Phương_trình \\* ARABIC", str(self.n["Phương_trình"]))
            p.add_run(")")
            self.bookmark(p, self.mark(label), False)

    def block(self, kind: str, options: str, body: str):
        if kind in ("itemize", "enumerate"):
            self.listing(kind, body)
        elif kind == "verbatim":
            self.code(body)
        elif kind == "figure":
            self.figure(body)
        elif kind == "equation":
            self.equation(body, True)
        elif kind in ("table", "longtable"):
            caption, rest = self.cut(body, "caption")
            label, rest = self.cut(rest, "label")
            notes = self.notes_of(rest)
            for w in ("nguon", "ghichu"):
                while f"\\{w}{{" in rest:
                    _, rest = self.cut(rest, w)
            if kind == "table":
                m = re.search(r"\\begin\{(tabularx?|longtable)\}(?:\{\\(?:text|line)width\})?(.*)\\end\{\1\}", rest, re.S)
                if not m or not caption or not label:
                    raise ValueError("table cần \\caption, \\label và một tabularx")
                self.known(re.sub(r"\\(setlength|renewcommand)\{[^}]*\}\{[^}]*\}", "", rest[:m.start()] + rest[m.end():]), "centering small footnotesize scriptsize normalsize")
                inner = m[2].strip()
            else:
                inner = rest.strip()
                if caption and not label:
                    raise ValueError("longtable có \\caption thì cần \\label")
            spec, at = group(inner, 0)
            data = re.sub(r"^\s*\\\\", "", inner[at:])           # the \\ after \caption\label of a longtable
            self.table(spec, data, (caption, label) if caption else None, notes)
        else:
            raise ValueError(f"môi trường lạ {kind}")

    # ------------------------------------------------------------------------------------ front matter and the end
    def cover_section(self):
        """The section that starts at the inner cover; the footer of both covers stays empty."""
        sec = self.new_section("decimal", None)
        for r in list(sec.footer.paragraphs[0].runs):
            r._r.getparent().remove(r._r)
        return sec

    def cover(self):
        """Main cover and inner cover, after the first two pages of Phụ lục 3 (double frame, no logo)."""
        def line(text, size=13, before=0):
            p = self.doc.add_paragraph(style="Cover")
            p.paragraph_format.space_before, p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(before), Pt(4), 1.5
            r = p.add_run(text)
            r.font.size, r.bold = Pt(size), True

        def head():
            line("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", 14)
            line("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", 16)
            line("KHOA KỸ THUẬT MÁY TÍNH", 16)

        def title(before):
            line("BÁO CÁO KỸ THUẬT ĐỒ ÁN 1", 14, before)
            line(TITLE.upper(), 16, 6)
            line(ENGLISH, 14, 6)

        def course(before):
            line("LỚP CE201.R11", 13, before)
            line("HỌC KỲ 1, NĂM HỌC 2026–2027", 13)

        def frame(sec, kinds, size):
            sec.top_margin, sec.bottom_margin, sec.left_margin, sec.right_margin = Cm(2), Cm(1.5), Cm(2.54), Cm(2)
            b = el("w:pgBorders", w_offsetFrom="page")
            for side, kind in zip(("top", "left", "bottom", "right"), kinds):
                b.append(el(f"w:{side}", w_val=kind, w_sz=size, w_space=24, w_color="000000"))
            sec._sectPr.find(qn("w:pgMar")).addnext(b)
        self.page(self.doc.sections[0])
        head()
        line("LÊ BẢO LONG", 14, 80)
        line("PHẠM DUY HƯNG", 14)
        title(70)
        course(45)
        line("TP. HỒ CHÍ MINH, 2026", 13, 120)
        inner = self.cover_section()
        frame(self.doc.sections[0], ("thinThickSmallGap",) * 2 + ("thickThinSmallGap",) * 2, 24)
        head()
        line("LÊ BẢO LONG – 24520998", 14, 60)
        line("PHẠM DUY HƯNG – 24520619", 14)
        title(50)
        course(30)
        line("GIẢNG VIÊN HƯỚNG DẪN", 13, 40)
        line("ThS. NGUYỄN DUY XUÂN BÁCH", 13)
        line("TP. HỒ CHÍ MINH, 2026", 13, 72)
        frame(inner, ("double",) * 4, 4)

    def after_covers(self):
        """A new section copies the frame and the margins of the one before: give the text its own."""
        for s in self.doc.sections[2:]:
            for b in s._sectPr.findall(qn("w:pgBorders")):
                s._sectPr.remove(b)
            self.page(s)

    def toc_field(self, title: str, instr: str, entries, listed: bool, style: str):
        if listed:
            self.heading(1, title, None, look="plain")
        else:
            self.add(style="Front Title", kind="heading").add_run(title)
            self.contents_done = True
        pars = []
        for level, text, mark in entries:
            pars.append((self.add(style=f"toc {level}" if style == "toc" else style), text, mark))
        if not pars:
            pars = [(self.add(style="toc 1" if style == "toc" else style), "", None)]

        def char(par, kind):
            par.add_run()._r.append(el("w:fldChar", w_fldCharType=kind))

        def code(par, text):
            it = el("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {text} "
            par.add_run()._r.append(it)
        char(pars[0][0], "begin")
        code(pars[0][0], instr)
        char(pars[0][0], "separate")
        for p, text, mark in pars:
            if not mark:
                continue
            h = el("w:hyperlink", w_anchor=mark, w_history=1)
            start = len(p._p)
            for k, bit in enumerate(text.split("\t")):
                if k:
                    p.add_run("\t")
                p.add_run(bit)
            p.add_run("\t")
            self.field(p, f"PAGEREF {mark} \\h", self.shown_page(mark))
            for x in list(p._p)[start:]:
                h.append(x)
            p._p.append(h)
        char(pars[-1][0], "end")

    def bibliography(self):
        self.heading(1, REFS, None, look="plain")
        for e in self.refs:
            p = self.add(style="Bibliography Entry")
            name = self.mark("bib:" + e["key"])
            self.bookmark(p, name, True)
            authors = e["author"].replace(" and others", " và cộng sự").replace(" and ", "; ")
            self.inline(p, f"{authors.rstrip('.')}. “{e['title']}”. \\textit{{{e['journal']}}}, {e['year']}. ")
            self.bookmark(p, name, False)
            p.add_run(" ")
            self.hyperlink(p, e["url"])

    # ------------------------------------------------------------------------------------ the document
    TOKEN = re.compile(r"\\begin\{(\w+)\}(\[[^\]]*\])?(.*?)\\end\{\1\}|\\((?:sub){0,2})section(\*)?(?:\[(\w+)\])?\{|\\\[(.*?)\\\]"
                       r"|\\(tableofcontents|listoffigures|listoftables|appendix|printbibliography)\b|\\(nguon|ghichu)\{", re.S)

    def build(self):
        self.cover()
        sec = self.new_section("decimal", None)
        self.after_covers()
        for s in self.doc.sections:
            s.footer_distance = Cm(1.0)
        assert sec is self.doc.sections[-1] or True
        text, at, appendix = self.body, 0, False
        lists = {"tableofcontents": lambda: self.toc_field("Mục lục", 'TOC \\o "1-3" \\h \\z \\u', self.prev["toc"], False, "toc"),
                 "listoffigures": lambda: self.toc_field("Danh mục hình", 'TOC \\h \\z \\c "Hình"', [(1, *e) for e in self.prev["cap"]["Hình"]], True, "table of figures"),
                 "listoftables": lambda: self.toc_field("Danh mục bảng", 'TOC \\h \\z \\c "Bảng"', [(1, *e) for e in self.prev["cap"]["Bảng"]], True, "table of figures"),
                 "printbibliography": self.bibliography}
        while m := self.TOKEN.search(text, at):
            self.paragraphs(at, m.start())
            pos, at = m.start(), m.end()
            try:
                if m[1]:
                    if m[1] in ("itemize", "enumerate"):       # nested lists: find the matching end
                        at = self.close(text, pos, m[1])
                        inner = text[m.end(1) + 1 + len(m[2] or ""):at - len(m[1]) - 6]
                        self.block(m[1], "", inner)
                    else:
                        self.block(m[1], m[2] or "", m[3])
                elif m[7] is not None:
                    self.equation(m[7], False)
                elif m[8] == "appendix":
                    appendix = True
                elif m[8]:
                    lists[m[8]]()
                elif m[9]:
                    inside, at = group(text, m.end() - 1)
                    self.source([(m[9], inside)])
                else:
                    title, at = group(text, m.end() - 1)
                    lab = re.match(r"\s*\\label\{(.*?)\}(?:\s*\\label\{.*?\})*", text[at:])
                    at += lab.end() if lab else 0
                    if m[6] not in (None, "same"):
                        raise ValueError(f"tùy chọn lạ [{m[6]}] của \\section")
                    if m[5] and m[4]:
                        raise ValueError("chỉ \\section* được, \\subsection* thì không")
                    self.heading(1 + len(m[4]) // 3, title, lab[1] if lab else None, "plain" if m[5] else "appendix" if appendix else "number", m[6] == "same")
            except (ValueError, KeyError, AssertionError, StopIteration, IndexError) as e:
                self.fail(pos, e)
        self.paragraphs(at, len(text))
        cp = self.doc.core_properties
        cp.title, cp.author, cp.last_modified_by, cp.language, cp.comments = TITLE, AUTHORS, AUTHORS, "vi-VN", ""
        cp.subject = "Báo cáo kỹ thuật Đồ án 1, CE201.R11"

    @staticmethod
    def close(text, pos, kind):
        depth = 0
        for m in re.finditer(r"\\(begin|end)\{(itemize|enumerate)\}", text[pos:]):
            depth += 1 if m[1] == "begin" else -1
            if depth == 0:
                return pos + m.end()
        raise ValueError(f"thiếu \\end{{{kind}}}")

    def paragraphs(self, start: int, end: int):
        at = start
        for part in re.split(r"(\n\s*\n)", self.body[start:end]):
            clean = re.sub(r"\\(clearpage|newpage|bigskip|medskip|smallskip|centering)\b", "", part).strip()
            if clean:
                pos = at + len(part) - len(part.lstrip())
                try:
                    self.paragraph(clean)
                except (ValueError, KeyError, AssertionError, IndexError) as e:
                    self.fail(pos, e)
            at += len(part)


# ---------------------------------------------------------------------------------------- PDF and page numbers
def for_print(docx: Path):
    """LibreOffice breaks a line inside the result of a REF field ("Hình / 18"), Word does not. In the copy that is printed,
    such a field is its result with a link; everything else is the same file."""
    doc = Document(str(docx))
    for p in list(doc.element.body.iter(qn("w:p"))):
        runs, start = [], None
        for r in list(p.iter(qn("w:r"))):
            fld, code = r.find(qn("w:fldChar")), r.find(qn("w:instrText"))
            kind = fld.get(qn("w:fldCharType")) if fld is not None else None
            if kind == "begin":
                runs, start = [], r
            if start is not None:
                runs.append(r)
            if code is not None and not code.text.strip().startswith("REF "):
                start = None
            if kind == "end" and start is not None:
                target = next(x.find(qn("w:instrText")).text for x in runs if x.find(qn("w:instrText")) is not None).split()[1]
                link = el("w:hyperlink", w_anchor=target, w_history=1)
                start.addprevious(link)
                for x in runs:
                    if x.find(qn("w:t")) is not None:
                        link.append(x)
                    else:
                        x.getparent().remove(x)
                start = None
    # LibreOffice may lose the last rows of a table that is allowed to break but has "keep with next" on some rows
    for t in doc.element.body.iter(qn("w:tbl")):
        rows = [[p for p in tr.iter(qn("w:p"))] for tr in t.findall(qn("w:tr")) if tr.find(qn("w:trPr") + "/" + qn("w:tblHeader")) is None]
        kept = [all(p.find(qn("w:pPr") + "/" + qn("w:keepNext")) is not None for p in ps) for ps in rows]
        if not all(kept[:-1]):
            for ps in rows:
                for p in ps:
                    for k in p.findall(qn("w:pPr") + "/" + qn("w:keepNext")):
                        k.getparent().remove(k)
    doc.save(str(docx))


def to_pdf(docx: Path, folder: Path) -> Path:
    opts = 'pdf:writer_pdf_Export:{"ExportBookmarksToPDFDestination":{"type":"boolean","value":"true"},"UseTaggedPDF":{"type":"boolean","value":"true"}}'
    cmd = [os.environ["SOFFICE_SH"], str(docx), str(folder), opts] if "SOFFICE_SH" in os.environ else ["soffice", "--headless", "--convert-to", opts, "--outdir", str(folder), str(docx)]
    run = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    pdf = folder / (docx.stem + ".pdf")
    if not pdf.exists():
        raise SystemExit(f"LibreOffice không tạo được PDF: {run.stdout}{run.stderr}")
    return pdf


def pages_of(pdf: Path) -> dict[str, int]:
    """bookmark -> printed page number (the two covers are not counted)."""
    out = subprocess.run(["pdfinfo", "-dests", str(pdf)], capture_output=True, text=True, check=True).stdout
    # LibreOffice writes "_" as "5F" in these names; the hash in our marks is lower case, so this is safe to undo
    return {m[2].replace("5F", "_"): int(m[1]) - 2 for m in re.finditer(r'^\s*(\d+)\s+\[.*?\]\s+"(.*?)"', out, re.M)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--src", type=Path, default=HERE)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--partial", action="store_true", help="build even when chapters are missing")
    a = ap.parse_args()
    r = Report(a.src)
    r.build()
    for note in dict.fromkeys(r.notes):
        print("lưu ý:", note)
    for name in r.missing:
        print("chưa có tệp:", name)
    if r.errors:
        print(f"{len(r.errors)} lỗi:", *r.errors, sep="\n  ")
        sys.exit(1)
    if a.check:
        print("cú pháp đạt:", r.n)
        return
    if r.missing and not a.partial:
        sys.exit("chưa đủ bảy tệp, không dựng (thêm --partial để dựng thử)")
    prev, pages = {"toc": r.toc_entries, "cap": r.cap_entries}, {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for turn in range(1, 9):
            r = Report(a.src, prev, pages)
            r.build()
            prev = {"toc": r.toc_entries, "cap": r.cap_entries}
            docx = tmp / a.out.name
            r.doc.save(docx)
            printed = tmp / "in" / a.out.name
            printed.parent.mkdir(exist_ok=True)
            shutil.copyfile(docx, printed)
            for_print(printed)
            pdf = to_pdf(printed, tmp)
            new = pages_of(pdf)
            print(f"lần {turn}: {sum(new.get(k) != pages.get(k) for k in new)} số trang thay đổi")
            if new == pages:
                break
            pages = new
            pdf.unlink()
        else:
            sys.exit("số trang không ổn định sau 8 lần")
        shutil.copyfile(docx, a.out)
        shutil.copyfile(pdf, a.out.with_suffix(".pdf"))
    print(a.out)


if __name__ == "__main__":
    main()
