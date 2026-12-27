"""Checks of the finished Word report and its PDF (structure of the file, and the printed pages through pdftotext/pdfinfo).

    ~/robotarm-vla/venv/bin/python word/v8/check_v8.py [file.docx]        exit code 1 when something fails

It does not open Microsoft Word: the pages are those LibreOffice printed.
"""
from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
import zipfile
from collections import Counter
from io import BytesIO
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from PIL import Image

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import omml  # noqa: E402,F401  (registers the math prefix)
from build_v8 import OUT, pages_of  # noqa: E402

DOCX = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else OUT
PDF = DOCX.with_suffix(".pdf")
UIT = "mau_UIT" in DOCX.stem                                   # the layout of build_uit.py
LEFT, WIDE, LINE, SEP = (3.5, 15.5, 1.5, ":") if UIT else (3.0, 16.0, 1.3, ".")
BEFORE = {1: 6, 2: 10, 3: 6} if UIT else {1: 12, 2: 12, 3: 6}
if UIT:
    from build_uit import front_pages, pages_of  # noqa: E402,F811
SKIP = front_pages(PDF) - 1 if UIT else 1                      # pages before page 1, less the cover that is always there
BIG = {"Heading 1", "Appendix Heading 1", "Heading Unnumbered", "Front Title"} if UIT else set()
TW = 1 / 567                                                   # cm per twip
EMU = 1 / 360000
bad: list[str] = []


def check(name: str, errors: list, note=""):
    print(("ĐẠT  " if not errors else "LỖI  ") + name + (f" ({note})" if note else ""))
    for e in errors[:15]:
        print("       -", e)
    if len(errors) > 15:
        print(f"       ... và {len(errors) - 15} lỗi nữa")
    bad.extend(errors)


doc = Document(str(DOCX))
body = doc.element.body
styles = doc.styles
blocks = [b for b in body if b.tag in (qn("w:p"), qn("w:tbl"))]
sid = {s.style_id: s.name for s in styles}


def style(p):
    s = p.find(f"{qn('w:pPr')}/{qn('w:pStyle')}")
    return sid[s.get(qn("w:val"))] if s is not None else "Normal"


def text(e):
    return "".join("\t" if t.tag == qn("w:tab") else t.text or "" for t in e.iter(qn("w:t"), qn("m:t"), qn("w:tab")) if t.getparent().tag != qn("w:tabs"))


def effective(p, get):
    """A paragraph property: direct, then through the chain of styles."""
    ppr = p.find(qn("w:pPr"))
    if ppr is not None and (v := get(ppr)) is not None:
        return v
    s = styles[style(p)]
    while s is not None:
        if s.element.pPr is not None and (v := get(s.element.pPr)) is not None:
            return v
        s = s.base_style
    return None


def attr(tag, name):
    return lambda ppr: (lambda e: e.get(qn(name)) if e is not None else None)(ppr.find(qn(tag)))


heading_level = {**{f"Heading {i}": i for i in range(1, 4)}, **{f"Appendix Heading {i}": i for i in range(1, 4)}, "Heading Unnumbered": 1, "Front Title": 1}

# ---------------------------------------------------------------- page, fonts, spacing
err = []
for k, s in enumerate(doc.sections):
    got = [round(x.cm, 2) for x in (s.page_width, s.page_height, s.left_margin, s.right_margin, s.top_margin, s.bottom_margin)] + [round((s.gutter or 0) / 360000, 2)]
    if got != ([21.0, 29.7, 2.54, 2.0, 2.0, 1.5, 0] if k < 2 else [21.0, 29.7, 3.5, 2.0, 3.0, 3.5, 0] if UIT else [21.0, 29.7, 3.0, 2.0, 2.0, 2.0, 0]):
        err.append(f"section {k + 1}: {got}")
check("khổ A4, lề " + ("trên 3, dưới 3,5, trái 3,5, phải 2 cm (bìa theo mẫu)" if UIT else "3/2/2/2 cm (bìa theo mẫu Phụ lục 3)"), err, f"{len(doc.sections)} section")

err = []
mono = {"Source Code", "Code Char"}
cover_end = [i for i, b in enumerate(blocks) if b.find(f".//{qn('w:sectPr')}") is not None][1]
for i, b in enumerate(blocks):
    for r in b.iter(qn("w:r")):
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            continue
        f, z, c = rpr.find(qn("w:rFonts")), rpr.find(qn("w:sz")), rpr.find(qn("w:color"))
        if f is not None and f.get(qn("w:ascii")) != "Times New Roman":
            err.append(f"phông {f.get(qn('w:ascii'))}: {text(r)[:40]!r}")
        if z is not None and i > cover_end and z.get(qn("w:val")) != "26":
            err.append(f"cỡ {int(z.get(qn('w:val'))) / 2}: {text(r)[:40]!r}")
        if c is not None and c.get(qn("w:val")) not in ("000000", "auto"):
            err.append(f"màu {c.get(qn('w:val'))}: {text(r)[:40]!r}")
used = {style(p) for p in body.iter(qn("w:p"))}
for name in used - mono:
    s = f = styles[name]
    while s.font.size is None:
        s = s.base_style
    while f.font.name is None:
        f = f.base_style
    if s.font.size.pt != (14 if name in BIG else 13) or f.font.name != "Times New Roman":
        err.append(f"style {name}: {f.font.name} {s.font.size.pt}")
check("Times New Roman 13 pt" + (", tên chương 14 pt" if UIT else "") + ", đen (mã nguồn dùng phông đơn cách; bìa giữ cỡ riêng)", err, f"{len(used)} style đang dùng")

want = {**{f"Heading {i}": (BEFORE[i], 6, LINE) for i in BEFORE}, "Normal": (0, 6, LINE), "Caption": (6, 6, LINE)}
err = []
for name, (b, a, line) in want.items():
    f = styles[name].paragraph_format
    got = (f.space_before.pt, f.space_after.pt, round(f.line_spacing, 2))
    if got != (b, a, line):
        err.append(f"{name}: {got}")
if round(styles["Normal"].paragraph_format.first_line_indent.cm, 2) != 1.0:
    err.append("Normal không thụt 1 cm")
check("khoảng cách trong style đúng bảng cấu hình " + ("mẫu UIT" if UIT else "ĐỒ ÁN"), err)

err, heads = [], []
flat = blocks[cover_end + 1:]
for i, b in enumerate(flat):
    name = style(b) if b.tag == qn("w:p") else None
    if name not in heading_level:
        if name == "Normal" and b.find(f"{qn('w:pPr')}/{qn('w:spacing')}") is not None and flat[i - 1].tag != qn("w:tbl"):
            err.append(f"đoạn thường có khoảng cách riêng: {text(b)[:50]!r}")
        continue
    lvl = heading_level[name]
    heads.append((lvl, text(b), b))
    before, after = (int(effective(b, attr("w:spacing", w)) or 0) / 20 for w in ("w:before", "w:after"))
    prev = flat[i - 1] if i else None
    brk = effective(b, lambda p: (lambda e: None if e is None else e.get(qn("w:val")) not in ("0", "false"))(p.find(qn("w:pageBreakBefore"))))
    follows = prev is not None and prev.tag == qn("w:p") and style(prev) in heading_level
    target = BEFORE[lvl] if UIT else 0 if brk or follows else BEFORE[lvl]
    if (before, after) != (target, 6):
        err.append(f"{text(b)[:50]!r}: trước {before}, sau {after}, cần {target}/6")
    if (effective(b, attr("w:jc", "w:val")) or "left") not in (("center",) if name in ("Heading Unnumbered", "Front Title") and UIT else ("left", "start")):
        err.append(f"{text(b)[:50]!r}: căn lề sai")
    left, hang = (int(effective(b, attr("w:ind", w)) or 0) for w in ("w:left", "w:hanging"))
    if abs(left - hang) > 1:
        err.append(f"{text(b)[:50]!r}: số mục không ở 0 cm")
    if lvl == 1 and not brk:
        print("  chú ý: đề mục cấp 1 không sang trang mới:", text(b)[:60])
check("đề mục căn đúng lề, 0 cm, khoảng cách" + (" theo mẫu" if UIT else " và hai ngoại lệ (liền nhau 6 pt, đầu trang 0 pt)"), err, f"{len(heads)} đề mục")

err = [f"{t[:60]!r}" for _, t, _ in heads if re.match(r"\s*(\d+[.)]|chương|phụ lục [A-Z]\b)", t, re.I)]
check("không có số mục gõ tay trong đề mục", err)
err = [f"đoạn trắng sau {text(flat[i - 1])[:40]!r}" for i, b in enumerate(flat) if b.tag == qn("w:p") and not text(b).strip() and b.find(f".//{qn('w:drawing')}") is None and b.find(f".//{qn('w:sectPr')}") is None]
check("không dùng đoạn trắng", err)

# ---------------------------------------------------------------- tables
err, data = [], 0
for i, b in enumerate(blocks):
    if b.tag != qn("w:tbl") or i < cover_end:
        continue
    data += 1
    name = f"bảng thứ {data} ({text(b)[:30]!r})"
    pr = b.find(qn("w:tblPr"))
    width = sum(int(g.get(qn("w:w"))) for g in b.find(qn("w:tblGrid"))) * TW
    if width > WIDE + 0.02:
        err.append(f"{name}: rộng {width:.2f} cm")
    if pr.find(qn("w:tblInd")).get(qn("w:w")) != "0" or pr.find(qn("w:jc")).get(qn("w:val")) != "left":
        err.append(f"{name}: không căn trái ở 0 cm")
    rows = b.findall(qn("w:tr"))
    if rows[0].find(f"{qn('w:trPr')}/{qn('w:tblHeader')}") is None:
        err.append(f"{name}: hàng đầu không lặp lại")
    for r in rows:
        if abs(sum(int(w.get(qn("w:w"))) for w in r.iter(qn("w:tcW"))) * TW - width) > 0.02:
            err.append(f"{name}: tổng bề rộng ô khác bề rộng bảng")
            break
    for p in b.iter(qn("w:p")):
        if int(effective(p, attr("w:ind", "w:firstLine")) or 0):
            err.append(f"{name}: ô có thụt đầu dòng")
            break
check("bảng trong vùng văn bản, ở 0 cm, hàng đầu lặp lại", err, f"{data} bảng dữ liệu")

# ---------------------------------------------------------------- pictures
err, figures = [], 0
for i, b in enumerate(blocks):
    for d in b.iter(qn("w:drawing")):
        if i < cover_end:
            continue
        figures += 1
        ext = d.find(f".//{qn('wp:extent')}")
        w, h = int(ext.get("cx")) * EMU, int(ext.get("cy")) * EMU
        blip = d.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")
        if blip.get(qn("r:embed")) is None:
            err.append(f"ảnh {figures} không nhúng trong tệp")
            continue
        with Image.open(BytesIO(doc.part.related_parts[blip.get(qn("r:embed"))].blob)) as im:
            pw, ph = im.size
        if abs(w / h / (pw / ph) - 1) > 0.01:
            err.append(f"ảnh {figures} méo: {w:.1f}x{h:.1f} cm, gốc {pw}x{ph}")
        if w > WIDE + 0.02:
            err.append(f"ảnh {figures} rộng {w:.1f} cm")
        if d.find(f".//{qn('wp:docPr')}").get("descr") in (None, ""):
            err.append(f"ảnh {figures} thiếu mô tả thay thế")
        if pw / (w / 2.54) < 150:
            print(f"  chú ý: ảnh {figures} chỉ {pw / (w / 2.54):.0f} ppi ở cỡ in")
check("hình nhúng, đúng tỷ lệ, không quá " + f"{WIDE:g} cm, có mô tả", err, f"{figures} ảnh")

# ---------------------------------------------------------------- captions, lists, references
marks = Counter(b.get(qn("w:name")) for b in body.iter(qn("w:bookmarkStart")))
err = [f"bookmark trùng: {k}" for k, n in marks.items() if n > 1] + [f"tên bookmark dài quá 40 ký tự: {k}" for k in marks if len(k) > 40]
starts, ends = ([b.get(qn("w:id")) for b in body.iter(qn(t))] for t in ("w:bookmarkStart", "w:bookmarkEnd"))
if sorted(starts) != sorted(ends) or len(set(starts)) != len(starts):
    err.append("bookmark mở và đóng không khớp")
codes, cur = [], []                                            # a field may run over many paragraphs (TOC)
for p in body.iter(qn("w:p")):
    for e in p.iter(qn("w:fldChar"), qn("w:instrText"), qn("w:t")):
        if e.tag == qn("w:fldChar"):
            kind = e.get(qn("w:fldCharType"))
            if kind == "begin":
                cur.append(["", "", False])
            elif kind == "separate":
                cur[-1][2] = True
            else:
                codes.append((cur[-1][0].strip(), cur[-1][1], p))
                cur.pop()
        elif cur and e.tag == qn("w:instrText"):
            cur[-1][0] += e.text
        elif cur and cur[-1][2]:
            cur[-1][1] += e.text or ""
if cur:
    err.append("có trường không đóng")
for code, shown, p in codes:
    m = re.match(r"(REF|PAGEREF) (\S+)", code)
    if m and m[2] not in marks:
        err.append(f"{code} không có đích")
    if m and not shown.strip():
        err.append(f"{code} không có kết quả")
for h in body.iter(qn("w:hyperlink")):
    a = h.get(qn("w:anchor"))
    if a and a not in marks:
        err.append(f"liên kết tới bookmark không có: {a}")
check("bookmark và trường REF/PAGEREF có đích", err, f"{sum(c.startswith('REF') for c, _, _ in codes)} REF, {sum(c.startswith('PAGEREF') for c, _, _ in codes)} PAGEREF")

order = {id(b): i for i, b in enumerate(blocks)}


def top(p):
    while p.getparent() is not body:
        p = p.getparent()
    return order[id(p)]


count = {}
for kind in ("Hình", "Bảng"):
    err, caps = [], []
    for i, b in enumerate(blocks):
        if b.tag != qn("w:p") or style(b) != "Caption" or not text(b).startswith(kind):
            continue
        t = text(b).replace("\u00a0", " ")
        caps.append((t, {x.get(qn("w:name"))[5:] for x in b.iter(qn("w:bookmarkStart"))}, i))
        near = blocks[i - 1] if kind == "Hình" else blocks[i + 1]
        if not (near.find(f".//{qn('w:drawing')}") is not None if kind == "Hình" else near.tag == qn("w:tbl")):
            err.append(f"chú thích không đi cùng đối tượng: {t[:60]}")
        if t.endswith("."):
            err.append(f"dấu chấm cuối chú thích: {t[:60]}")
    if UIT:                                                    # 4.1, 4.2 ...: from 1 in every chapter, the chapter is the one it stands in
        split = [re.match(rf"{kind} (\w+)\.(\d+):", t).groups() for t, _, _ in caps]
        nums, chap, heads1 = [int(k) for _, k in split], {}, 0
        for i, b in enumerate(blocks):
            if b.tag == qn("w:p") and style(b) in ("Heading 1", "Appendix Heading 1"):
                heads1 += 1
                chap[i] = str(heads1) if style(b) == "Heading 1" else chr(64 + heads1 - 5)
        want_n, seen_n = [], Counter()
        for _, _, i in caps:
            c = chap[max(k for k in chap if k < i)]
            seen_n[c] += 1
            want_n.append((c, str(seen_n[c])))
        if split != want_n:
            err.append(f"số theo chương sai: {[(a, b) for a, b in zip(split, want_n) if a != b][:5]}")
        if [s for c, s, p in codes if c.startswith("STYLEREF") and text(p).startswith(kind)] != [c for c, _ in split]:
            err.append("số chương trong chú thích không phải trường STYLEREF")
    else:
        nums = [int(re.match(rf"{kind} (\d+)\.", t)[1]) for t, _, _ in caps]
        if nums != list(range(1, len(nums) + 1)):
            err.append(f"số không liên tục: {nums}")
    count[kind] = len(caps)
    if [int(s) for c, s, _ in codes if c.startswith(f"SEQ {kind}")] != nums:
        err.append("số trong chú thích không phải trường SEQ")
    listed = [re.sub(r"\t\d+$", "", text(p)).replace("\u00a0", " ") for p in body.iter(qn("w:p")) if style(p) == "table of figures" and text(p).startswith(kind)]
    if listed != [t for t, _, _ in caps]:
        err += [f"khác giữa chú thích và danh mục: {x[:70]}" for x in sorted(set(listed) ^ {t for t, _, _ in caps})] or ["thứ tự danh mục khác thứ tự chú thích"]
    for t, names, i in caps:
        hits = [(shown.replace("\u00a0", " "), top(p)) for c, shown, p in codes if (m := re.match(r"REF _(?:Ref|Num)_(\S+)", c)) and m[1] in names]
        label = t.split(SEP)[0]
        if not hits:
            err.append(f"chưa được dẫn trong bài: {t[:70]}")
        elif min(at for _, at in hits) > i:
            print(f"  chú ý: câu dẫn đầu tiên đứng sau đối tượng: {t[:60]}")
        err += [f"tham chiếu ghi {shown!r}, đích là {label!r}" for shown, _ in hits if shown not in (label, label.split()[-1])]
    check(f"{kind}: chú thích, danh mục và tham chiếu khớp nhau", err, f"{len(caps)} chú thích" + (f", {figures} ảnh" if kind == "Hình" else f", {data - len(caps)} bảng không chú thích"))
if data - count["Bảng"] > 2:
    print("  chú ý: hơn hai bảng không có chú thích (chỉ dành cho từ viết tắt và ký hiệu)")

shown_heads = [t for _, t, b in heads if style(b) != "Front Title"]
toc = [text(p) for p in body.iter(qn("w:p")) if style(p) in ("toc 1", "toc 2", "toc 3")]
got = [re.sub(r"\t\d+$", "", t).split("\t")[-1] for t in toc]
check("mục lục khớp với đề mục thật", [f"khác nhau: {x[:70]}" for x in sorted(set(got) ^ set(shown_heads))] or ([] if got == shown_heads else ["thứ tự khác nhau"]), f"{len(toc)} dòng")
toc_code = [c for c, _, _ in codes if c.startswith("TOC")]
check("ba trường TOC thật", [] if len(toc_code) == 3 else [f"chỉ có {toc_code}"], "; ".join(toc_code))
eq = [text(p) for p in body.iter(qn("w:p")) if style(p) == "Equation"]
nums = [int(s) for c, s, _ in codes if c.startswith("SEQ Phương_trình")]
check("công thức là Word Equation, số bằng SEQ, liên tục", [] if nums == list(range(1, len(nums) + 1)) else [str(nums)],
      f"{len(eq)} công thức riêng dòng, {len(nums)} có số, {sum(1 for _ in body.iter(qn('m:oMath')))} oMath")

# ---------------------------------------------------------------- leftovers in the text
err = []
patterns = [r"Error!", r"\bTODO\b", r"\bTBD\b", r"\?\?", r"\[(\.\.\.|…)\]", r"\\[a-zA-Z]{2,}", r"(?i)lorem|placeholder", r"\b\d+\.\d+\.\d+\.\d+\b", r"/home/|/tmp/|\.ts\.net", r"\[[a-zà-ỹ ]{6,}\]"]
for p in body.iter(qn("w:p")):
    t = text(p)
    for pat in patterns:
        if m := re.search(pat, t):
            err.append(f"{m[0]!r} trong {t[max(0, m.start() - 30):m.end() + 30]!r}")
check("không còn Error!, TODO, ??, ô điền, lệnh LaTeX, đường dẫn hay địa chỉ máy", err)
sp = [text(p) for p in body.iter(qn("w:p")) if style(p) != "Source Code" and re.search(r"\S  +\S", "".join("x" if t.tag == qn("m:oMath") else t.text or "" for t in p.iter(qn("w:t"), qn("m:oMath"))))]
check("không có dấu cách kép", [repr(t[:60]) for t in sp])

# ---------------------------------------------------------------- the two covers
COVER = ["ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", "KHOA KỸ THUẬT MÁY TÍNH", "BÁO CÁO KỸ THUẬT ĐỒ ÁN 1", "HỆ THỐNG ĐIỀU KHIỂN PHÂN TẦNG ĐA PHƯƠNG THỨC CHO CÁNH TAY ROBOT 6 BẬC TỰ DO DỰA TRÊN THỊ GIÁC VÀ NGÔN NGỮ",
         "A Hierarchical Multimodal Control System for a 6-DoF Robotic Arm Based on Vision and Language", "LÊ BẢO LONG", "PHẠM DUY HƯNG", "LỚP CE201.R11", "HỌC KỲ 1, NĂM HỌC 2026–2027", "TP. HỒ CHÍ MINH, 2026"]
INNER = ["LÊ BẢO LONG – 24520998", "PHẠM DUY HƯNG – 24520619", "GIẢNG VIÊN HƯỚNG DẪN", "ThS. NGUYỄN DUY XUÂN BÁCH"]
three = [" ".join(p.split()) for p in subprocess.run(["pdftotext", "-l", "3", str(PDF), "-"], capture_output=True, text=True, check=True).stdout.split("\f")]
err = [f"bìa {i + 1} thiếu {x!r}" for i, want_ in enumerate((COVER, COVER + INNER)) for x in want_ if x not in three[i]]
err += [f"bìa chính có {x!r} của bìa phụ" for x in INNER if x in three[0]]
err += [f"section {i + 1}: khung viền {'thiếu' if i < 2 else 'thừa'}" for i, s in enumerate(doc.sections) if (s._sectPr.find(qn("w:pgBorders")) is not None) != (i < 2)]
if not three[2].startswith("MỤC LỤC" if UIT else "TÓM TẮT"):
    err.append(f"trang 3 bắt đầu bằng {three[2][:40]!r}")
check("đúng hai bìa có khung kép, trang 3 là " + ("Mục lục" if UIT else "Tóm tắt"), err)

# ---------------------------------------------------------------- the printed pages
raw = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True, check=True).stdout.split("\f")[:-1]
norm = lambda s: re.sub(r"[\W_]+", "", s).lower()  # noqa: E731
pages = [[x for x in p.split("\n") if x.strip()] for p in raw]
n = len(pages)
feet = [p[-1].strip() if p else "" for p in pages]
err = [f"trang {i + 1}: chân trang {f!r}" for i, f in enumerate(feet) if i > SKIP and f != str(i - SKIP)] + [f"trang {i + 1} trước trang 1 mà có số {f!r}" for i, f in enumerate(feet[:SKIP + 1]) if f.isdigit()]
check("số trang: " + ("bìa và các danh mục không số, từ Tóm tắt là 1" if UIT else "hai bìa không số, Tóm tắt là 1") + ", liên tục", err, f"{n} trang PDF")
listing = subprocess.run(["pdfimages", "-list", str(PDF)], capture_output=True, text=True).stdout.split("\n")[2:]
images = Counter(int(x.split()[0]) for x in listing if x.strip())
check("không có trang trắng", [f"trang in {i}" for i, p in enumerate(pages) if i and len(p) <= 1 and not images[i + 1]])

# every paragraph and table cell of the file is printed: table cells whole, other paragraphs (they may cross a page) by their first and last words
solid = lambda s: re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", s)).lower()  # noqa: E731
printed = [solid(subprocess.run(["pdftotext", *o, str(PDF), "-"], capture_output=True, text=True, check=True).stdout) for o in ((), ("-raw",))]
err, seen = [], 0
for p in body.iter(qn("w:p")):
    if style(p).startswith(("toc", "table of")) or next(p.iter(qn("m:oMath")), None) is not None:
        continue
    whole = solid("".join(t.text or "" for t in p.iter(qn("w:t"))))
    cell = any(True for _ in p.iterancestors(qn("w:tc")))
    seen += bool(whole)
    for part in {whole} if cell else {whole[:25], whole[-25:]}:
        if part and not any(part in x for x in printed):
            err.append(f"{text(p)[:60]!r}")
            break
check("mọi đoạn và ô bảng trong tệp Word đều có trong PDF", err, f"{seen} đoạn")

# ---- every Word equation must really be printed (LibreOffice without its Math part leaves them blank, silently)
def plain(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not c.isspace() and not unicodedata.combining(c)).replace("∗", "*").replace("−", "-")


raw_pages = subprocess.run(["pdftotext", "-raw", str(PDF), "-"], capture_output=True, text=True, check=True).stdout.split("\f")
flat = plain("".join("\n".join(ln for ln in pg.rstrip().split("\n")[:None if not pg.rstrip().split("\n")[-1].strip().isdigit() else -1]) for pg in raw_pages))
blocks = [b for b in body.iter(qn("w:p"), qn("w:tr")) if b.tag == qn("w:tr") or not any(True for _ in b.iterancestors(qn("w:tr")))]
line = []                                                      # the whole document as ("t", text) and ("m", equation), in reading order
for b in blocks:
    for e in b.iter(qn("w:t"), qn("m:oMath")):
        if e.tag == qn("m:oMath"):
            line.append(("m", plain("".join(t.text or "" for t in e.iter(qn("m:t"))))))
        elif line and line[-1][0] == "t":
            line[-1] = ("t", line[-1][1] + plain(e.text or ""))
        else:
            line.append(("t", plain(e.text or "")))
err, equations, k = [], 0, 0
while k < len(line):
    if line[k][0] == "t":
        k += 1
        continue
    last = k                                                   # equations with only a few characters between them are read together
    while last + 2 < len(line) and line[last + 1][0] == "t" and len(line[last + 1][1]) < 12:
        last += 2
    want = "".join(s for _, s in line[k:last + 1])
    before, after = line[k - 1][1][-14:], line[last + 1][1][:14]
    found = [m[1] for m in re.finditer(re.escape(before) + "(.{0,%d}?)" % (len(want) + 40) + re.escape(after), flat)]
    lost = [Counter(want) - Counter(g) for g in found]
    if not found or all(lost):
        err.append(f"sau {before!r}: cần {want!r}, trong PDF {found[:1]}")
    equations += sum(kind == "m" for kind, _ in line[k:last + 1])
    k = last + 1
omml = sum(1 for _ in body.iter(qn("m:oMath")))
if equations != omml:
    err.append(f"chỉ đối chiếu được {equations}/{omml} công thức")
check("mọi công thức Word đều hiện trong PDF", err, f"{equations}/{omml} công thức")

fonts = [ln.split()[0].split("+")[-1] for ln in subprocess.run(["pdffonts", str(PDF)], capture_output=True, text=True, check=True).stdout.split("\n")[2:] if ln.strip()]
known = ("TimesNewRoman", "STIX", "OpenSymbol", "LiberationMono", "NimbusRoman", "CourierNew", "CambriaMath", "SymbolMT")
err = [f"font lạ: {f}" for f in fonts if not f.startswith(known)] + ([] if any(f.startswith("TimesNewRoman") for f in fonts) else ["không nhúng Times New Roman"])
check("PDF nhúng Times New Roman, không có font lạ", err, ", ".join(sorted(set(fonts))))

where = pages_of(PDF)
err = []
for p in body.iter(qn("w:p")):
    if style(p) not in ("toc 1", "toc 2", "toc 3", "table of figures"):
        continue
    mark = p.find(qn("w:hyperlink")).get(qn("w:anchor"))
    t = text(p)
    shown = int(t.rsplit("\t", 1)[1])
    title = re.sub(r"\t\d+$", "", t).split("\t")[-1]
    if where.get(mark) != shown:
        err.append(f"{title[:50]!r}: ghi {shown}, đích ở {where.get(mark)}")
    elif norm(title)[:30] not in norm("".join(pages[shown + SKIP])):
        err.append(f"{title[:50]!r}: không thấy chữ trên trang {shown}")
err += [f"{c}: ghi {shown}, đích ở {where.get(m[1])}" for c, shown, _ in codes if (m := re.match(r"PAGEREF (\S+)", c)) and str(where.get(m[1])) != shown]
check("số trang trong mục lục, danh mục và PAGEREF khớp trang in", err, f"{len(where)} đích")

err, half = [], []
boxes = subprocess.run(["pdftotext", "-bbox-layout", str(PDF), "-"], capture_output=True, text=True, check=True).stdout.split("<page ")[1:]
titles = {norm(t) for _, t, _ in heads if t}
group_rows = {norm(text(tr)) for tr in body.iter(qn("w:tr")) if len(tr.findall(qn("w:tc"))) == 1}
for i, pg in enumerate(boxes):
    if i < 2:
        continue
    lines = sorted((float(m[4]), float(m[1]), float(m[3]), " ".join(re.findall(r">([^<]+)</word>", m[5])))
                   for m in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', pg, re.S))
    for y, x0, x1, t in lines:
        if x0 / 72 * 2.54 < LEFT - 0.1 or x1 / 72 * 2.54 > 19.15:
            err.append(f"trang in {i}: chữ ra ngoài lề ({x0 / 72 * 2.54:.2f}–{x1 / 72 * 2.54:.2f} cm): {t[:50]!r}")
    inside = [x for x in lines if x[0] < (745 if UIT else 788)]
    if not inside:
        continue
    y, x0, _, t = inside[-1]
    at_margin = abs(x0 / 72 * 2.54 - LEFT) < 0.08 and "....." not in t     # not a table cell, not a line of the contents
    k = norm(re.sub(r"^((CHƯƠNG|PHỤ LỤC) \w+\.|[\dA-Z]+(\.\d+)+\.)\s*", "", t))
    if k and at_margin and any(k == x or (len(k) > 12 and x.startswith(k)) for x in titles):
        err.append(f"trang in {i}: đề mục nằm cuối trang: {t[:60]!r}")
    if "....." not in t and re.match(r"Bảng\s[\w.]+[.:]\s", t):
        err.append(f"trang in {i}: tên bảng nằm cuối trang: {t[:60]!r}")
    if norm(t) in group_rows:
        err.append(f"trang in {i}: dòng nhóm của bảng nằm cuối trang: {t[:60]!r}")
    if y < 520 and not images[i + 1] and i + 1 < n:
        half.append(f"{i - SKIP} (chữ dừng ở {y / 72 * 2.54:.0f}/{26.2 if UIT else 27.7} cm)")
check("không có đề mục hay tên bảng mồ côi, không có chữ ngoài lề", err)
if half:
    print("  chú ý: trang còn trống nhiều (cuối chương thì được):", ", ".join(half))

print(f"\nTổng: {n} trang, {figures} ảnh trong {count['Hình']} hình, {count['Bảng']} bảng có tên trên {data} bảng dữ liệu, {len(nums)} công thức có số")
print("KẾT QUẢ:", "đạt" if not bad else f"{len(bad)} lỗi")
sys.exit(bool(bad))
