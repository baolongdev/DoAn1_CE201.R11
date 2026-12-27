"""Build the web version of the report: main.tex word for word, then the measured results.
Also writes the same results as ../results.tex, which main.tex includes.

    python3 build.py --plots <figures of report_figures.py> --photos <pictures> --data <results and videos> --out <site>

The site is plain files with relative links. The monitor (VlaRunner/train_monitor.py) serves it at /bao-cao/."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import struct
from datetime import datetime
from pathlib import Path

from data_page import publish as publish_data
from gallery import publish
from results import Results
from results_tex import write as write_tex
from tex2html import FIGURES, Document

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
WIDTHS = {"fig-vla-action-pipeline-standalone.png": 11.5}  # cm; 0.72 of the text width in main.tex


def cover(doc: Document) -> str:
    """The title page of main.tex, its words unchanged."""
    page = doc.body[doc.body.index(r"\begin{titlepage}"):doc.body.index(r"\end{titlepage}")]
    info = page[page.index(r"\begin{flushleft}") + 17:page.index(r"\end{flushleft}")]
    rest = [line.strip() for line in page.split("\n") if line.startswith((r"{\large", r"{\Large", r"{\LARGE"))]
    words = [doc.inline(line[1:-1].split(" ", 1)[1].removesuffix("\\\\")) for line in rest]
    return (f'<section class="cover"><p>{words[0]}</p><p>{words[1]}</p><p class="kind">{words[2]}</p><h1>{words[3]}</h1>'
            f'<p class="who">{doc.inline(info)}</p><p class="place">{words[4]}</p></section>')


def contents(doc: Document) -> str:
    items = "".join(f'<li class="l{level}"><a href="#{anchor}"><span>{number}. {title}</span></a></li>' for level, number, title, anchor in doc.toc)
    return items + '<li class="l1"><a href="#tai-lieu-tham-khao"><span>Tài liệu tham khảo</span></a></li>'


def captions(doc: Document, kind: str, word: str) -> str:
    return "".join(f'<li class="l1"><a href="#{anchor}"><span>{word} {number}. {text}</span></a></li>' for number, text, anchor in doc.captions[kind])


def size(path: Path) -> str:
    """Width of a picture on the page, fixed before it loads so that the page breaks are right at once."""
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG")
    width, height = struct.unpack(">II", head[16:24])
    widest = WIDTHS.get(path.name, 16.0)
    return f'width="{width}" height="{height}" style="width:min(100%, {min(widest, 19.5 * width / height):.2f}cm)"'


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plots", type=Path, required=True)
    parser.add_argument("--photos", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True, help="folder with method_study/ and report_study/")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    doc = Document(REPORT / "main.tex", REPORT / "references.bib")
    front, text = cover(doc), doc.convert()
    first_added = doc.numbers[0] + 1
    clips = publish(args.data, args.out)
    player = '<div id="gallery" data-count="%d"></div>' % len(clips) if clips else '<p class="pending">Video đang được dựng từ dữ liệu ghi lại của từng lượt.</p>'
    results = Results(doc, args.plots, args.photos)
    added = results.build(player)
    printed = Document(REPORT / "main.tex", REPORT / "references.bib")
    printed.convert()
    paper = Results(printed, args.plots, args.photos)
    write_tex(paper.build(f"<p>{len(clips)} video của các lượt chạy được trình bày trong bản web của báo cáo, kèm câu lệnh, điều kiện và kết quả của từng lượt.</p>"), paper.used, REPORT)
    figures = args.out / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    for name in FIGURES.values():
        shutil.copy2(REPORT / "Figures" / name, figures / name)
    for path in sorted(results.used):
        shutil.copy2(path, figures / path.name)
    (args.out / "videos.json").write_text(json.dumps(clips, ensure_ascii=False))
    for name in ("report.css", "report.js", "paginate.js"):
        shutil.copy2(HERE / name, args.out / name)
    runs = publish_data(args.data, args.out)
    page = (HERE / "page.html").read_text()
    for key, value in {"COVER": front, "CONTENTS": contents(doc), "FIGURES": captions(doc, "figure", "Hình"), "TABLES": captions(doc, "table", "Bảng"), "BODY": text, "RESULTS": added,
                       "REFERENCES": doc.bibliography(), "RESULTS_ID": f"muc-{first_added}", "BUILT": datetime.now().strftime("%H:%M ngày %d/%m/%Y")}.items():
        page = page.replace("{{" + key + "}}", value)
    page = re.sub(r'<img src="(figures/[^"]+)"', lambda m: f'<img src="{m.group(1)}" {size(args.out / m.group(1))}', page)
    (args.out / "index.html").write_text(page)
    print(f"{args.out}/index.html: {len(doc.toc)} mục, {len(doc.captions['figure'])} hình, {len(doc.captions['table'])} bảng, {len(clips)} video, {runs} lượt trong bảng số liệu")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
