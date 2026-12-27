"""The measured results as LaTeX (results.tex), made from the same HTML that the web report shows, so both versions carry the same numbers.

A tag or a symbol that it does not know raises an error. Standard library only."""

from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

SYMBOLS = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "<": r"$<$", ">": r"$>$",
           "×": r"$\times$", "·": r"$\cdot$", "–": "--", "“": "``", "”": "''", "\u00a0": "~"}
TAGS = {"strong": "textbf", "em": "textit", "code": "texttt"}


def inline(text: str) -> str:
    out = []
    for part in re.split(r"(<[^>]+>)", text):
        if not part.startswith("<"):
            out.append("".join(SYMBOLS.get(ch, ch) for ch in html.unescape(part)))
        elif part[1:-1].strip("/") in TAGS:
            out.append("}" if part[1] == "/" else f"\\{TAGS[part[1:-1]]}{{")
        else:
            raise ValueError(f"unknown tag {part}")
    odd = {ch for ch in "".join(out) if ord(ch) > 127 and not ch.isalpha()}
    if odd:
        raise ValueError(f"symbols that LaTeX may not know: {odd}")
    return "".join(out)


def caption(body: str) -> str:
    """Without the "Hình n." in front: LaTeX numbers the captions itself."""
    return inline(re.search(r"<(figcaption|caption)><strong>[^<]*</strong> (.*?)</\1>", body, re.S).group(2))


def table(anchor: str, body: str) -> str:
    rows = [[inline(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)] for row in re.findall(r"<tr>(.*?)</tr>", body, re.S)]
    lines = [" & ".join(row) + r" \\" for row in rows]
    wide = lambda k: max(len(row[k]) for row in rows) > 34  # noqa: E731 - a column of sentences wraps
    columns = "".join("X" if k == 0 or wide(k) else "r" for k in range(len(rows[0])))
    return "\n".join([r"\begin{table}[H]", r"\centering\footnotesize\setlength{\tabcolsep}{4pt}", f"\\caption{{{caption(body)}}}", f"\\label{{{anchor}}}",
                      f"\\begin{{tabularx}}{{\\textwidth}}{{@{{}}{columns}@{{}}}}", r"\toprule", lines[0], r"\midrule", *lines[1:], r"\bottomrule", r"\end{tabularx}", r"\end{table}"])


def write(section: str, sources: set[Path], report: Path) -> None:
    """`section` is the HTML of the results. Writes results.tex and copies its pictures to Figures/results."""
    folder = report / "Figures" / "results"
    folder.mkdir(parents=True, exist_ok=True)
    files = {}
    for path in sorted(sources):
        drawn = path.with_suffix(".pdf")                 # the vector version of a plot; photos have none
        best = drawn if drawn.exists() else path
        shutil.copy2(best, folder / best.name)
        files[path.name] = best.name
    out = ["% Sinh tự động bởi web/build.py từ số liệu đo. Không sửa tay; sửa web/results.py rồi chạy web/refresh.sh."]
    block = re.compile(r'<h(?P<level>[23]) id="(?P<hid>[^"]+)">[\d.]+ (?P<title>.*?)</h[23]>|<p>(?P<p>.*?)</p>|<figure id="(?P<fid>[^"]+)">(?P<figure>.*?)</figure>'
                       r'|<div class="wide" id="(?P<tid>[^"]+)">(?P<table>.*?)</div>|<ul>(?P<ul>.*?)</ul>', re.S)
    at = 0
    for m in block.finditer(section):
        if section[at:m.start()].strip():
            raise ValueError(f"not understood: {section[at:m.start()][:120]!r}")
        at = m.end()
        if m["level"]:
            out.append(f"\\{'section' if m['level'] == '2' else 'subsection'}{{{inline(m['title'])}}}\n\\label{{{m['hid']}}}")
        elif m["p"] is not None:
            out.append(inline(m["p"]))
        elif m["figure"]:
            name = files[re.search(r'<img src="figures/([^"]+)"', m["figure"]).group(1)]
            out.append("\n".join([r"\begin{figure}[H]", r"\centering", f"\\includegraphics[width=\\textwidth,height=0.78\\textheight,keepaspectratio]{{Figures/results/{name}}}",
                                  f"\\caption{{{caption(m['figure'])}}}", f"\\label{{{m['fid']}}}", r"\end{figure}"]))
        elif m["table"]:
            out.append(table(m["tid"], m["table"]))
        else:
            out.append("\n".join([r"\begin{itemize}", *(f"    \\item {inline(i)}" for i in re.findall(r"<li>(.*?)</li>", m["ul"], re.S)), r"\end{itemize}"]))
    if section[at:].strip():
        raise ValueError(f"not understood: {section[at:][:120]!r}")
    (report / "results.tex").write_text("\n\n".join(out) + "\n")
