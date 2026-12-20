"""Turn main.tex into HTML word for word: only the constructs that this report uses.

Anything it does not know raises an error, so no text can get lost silently. Standard library only."""

from __future__ import annotations

import html
import re
from pathlib import Path

FIGURES = {"SystemArchitectureFigure": "fig-system-architecture-standalone.png", "VLAPipelineFigure": "fig-vla-action-pipeline-standalone.png",
           "SafetyRecoveryFigure": "fig-safety-recovery-standalone.png", "ControlPipelineFigure": "fig-project-1-control-pipeline-horizontal.png"}


def group(text: str, start: int) -> tuple[str, int]:
    """The {...} that opens at `start` -> (inside, position after it)."""
    depth = 0
    for i in range(start, len(text)):
        depth += (text[i] == "{" and text[i - 1] != "\\") - (text[i] == "}" and text[i - 1] != "\\")
        if depth == 0:
            return text[start + 1:i], i + 1
    raise ValueError(f"unclosed brace: {text[start:start + 60]!r}")


class Document:
    def __init__(self, tex: Path, bib: Path):
        source = tex.read_text()
        self.body = source.split(r"\begin{document}")[1].split(r"\end{document}")[0]
        self.numbers: list[int] = [0, 0]
        self.toc: list[tuple[int, str, str, str]] = []       # level, number, title, anchor
        self.captions: dict[str, list[tuple[int, str, str]]] = {"figure": [], "table": []}
        self.labels = self._labels()
        self.references = self._bibliography(bib)

    # -- numbers that are used before they are defined
    def _labels(self) -> dict[str, int]:
        found, count = {}, {"figure": 0, "table": 0}
        for kind, body in re.findall(r"\\begin\{(figure|table)\}(.*?)\\end\{\1\}", self.body, re.S):
            count[kind] += 1
            found[re.search(r"\\label\{(.*?)\}", body).group(1)] = count[kind]
        results = self.body.count(r"\section{") + 1            # results.tex follows the sections written by hand
        return found | {f"muc-{results}": results}

    def _bibliography(self, path: Path) -> list[dict]:
        cited = {key.strip() for keys in re.findall(r"\\cite\{(.*?)\}", self.body) for key in keys.split(",")}
        entries = []
        for match in re.finditer(r"@\w+\{([^,]+),", path.read_text()):
            text, entry = path.read_text()[match.end():].split("\n}")[0], {"key": match.group(1)}
            for name in re.finditer(r"(\w+)=\{", text):
                entry[name.group(1)] = group(text, name.end() - 1)[0]
            entries.append(entry)
        return sorted((e for e in entries if e["key"] in cited), key=lambda e: e["author"])  # biblatex nyt

    def cite(self, keys: str) -> str:
        order = [e["key"] for e in self.references]
        numbers = sorted(order.index(key.strip()) + 1 for key in keys.split(","))
        return "[" + ", ".join(f'<a href="#ref-{n}">{n}</a>' for n in numbers) + "]"

    # -- text inside a paragraph
    def inline(self, text: str) -> str:
        out, i, text = [], 0, text.strip()
        wraps = {"textbf": "strong", "texttt": "code", "textit": "em", "code": "code"}
        while i < len(text):
            ch = text[i]
            if ch == "\\":
                name = re.match(r"\\([A-Za-z]+)\*?|\\(.)", text[i:])
                word, symbol = name.group(1), name.group(2)
                i += name.end()
                if symbol:
                    out.append({"\\": "<br>", "_": "_", "%": "%", "&": "&amp;", " ": " ", "#": "#"}[symbol])
                elif word in wraps:
                    inside, i = group(text, i)
                    out.append(f"<{wraps[word]}>{self.inline(inside)}</{wraps[word]}>")
                elif word == "cite":
                    inside, i = group(text, i)
                    out.append(self.cite(inside))
                elif word == "ref":
                    inside, i = group(text, i)
                    out.append(f'<a href="#{inside}">{self.labels[inside]}</a>')
                else:
                    raise ValueError(f"unknown command \\{word}")
            elif text.startswith("$\\pi_0$", i):
                out.append("<i>π</i><sub>0</sub>")
                i += 7
            elif text.startswith("--", i):
                out.append("–")
                i += 2
            elif text.startswith("``", i) or text.startswith("''", i):
                out.append("“" if ch == "`" else "”")
                i += 2
            elif ch == "~":
                out.append("&nbsp;")
                i += 1
            elif ch in "{}$":
                raise ValueError(f"unexpected {ch} in {text[:80]!r}")
            else:
                out.append(html.escape(ch, quote=False))
                i += 1
        return "".join(out)

    def heading(self, level: int, title: str) -> str:
        if level == 1:
            self.numbers = [self.numbers[0] + 1, 0]
            number = str(self.numbers[0])
        else:
            self.numbers[1] += 1
            number = f"{self.numbers[0]}.{self.numbers[1]}"
        anchor, shown = f"muc-{number.replace('.', '-')}", self.inline(title)
        self.toc.append((level, number, shown, anchor))
        return f'<h{level + 1} id="{anchor}">{number}. {shown}</h{level + 1}>'

    def caption(self, kind: str, text: str, anchor: str) -> str:
        """`text` is HTML. Returns the caption with the next number of its kind."""
        number, word = len(self.captions[kind]) + 1, "Hình" if kind == "figure" else "Bảng"
        self.captions[kind].append((number, text, anchor))
        tag = "figcaption" if kind == "figure" else "caption"
        return f"<{tag}><strong>{word} {number}.</strong> {text}</{tag}>"

    def table(self, body: str, caption: str = "") -> str:
        body = re.sub(r"\\(toprule|bottomrule)", "", body)
        head, rows = body.split(r"\midrule")
        cells = lambda row: [self.inline(re.sub(r"^\\textbf\{(.*)\}$", r"\1", c.strip()) if row is head else c) for c in re.split(r"(?<!\\)&", row)]  # noqa: E731
        head = head.strip().removesuffix(r"\\")
        lines = [r for r in re.split(r"\\\\\s*\n", rows.strip() + "\n") if r.strip()]
        return ('<div class="wide"><table>' + caption + "<thead><tr>" + "".join(f"<th>{c}</th>" for c in cells(head)) + "</tr></thead><tbody>"
                + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in cells(row)) + "</tr>" for row in lines) + "</tbody></table></div>")

    def block(self, kind: str, options: str, body: str) -> str:
        if kind == "longtable":
            return self.table(body[group(body, 0)[1]:])
        if kind in ("itemize", "enumerate"):
            tag = "ul" if kind == "itemize" else "ol"
            return f"<{tag}>" + "".join(f"<li>{self.inline(item)}</li>" for item in body.split(r"\item")[1:]) + f"</{tag}>"
        if kind == "verbatim":
            return f"<pre>{html.escape(body.strip(chr(10)))}</pre>"
        if kind == "figure":
            name = next(name for name in FIGURES if name in body)
            anchor, text = re.search(r"\\label\{(.*?)\}", body).group(1), self.inline(group(body, body.index(r"\caption") + 8)[0])
            return (f'<figure id="{anchor}"><a href="figures/{FIGURES[name]}"><img src="figures/{FIGURES[name]}" alt="{html.escape(re.sub("<.*?>", "", text))}" loading="lazy"></a>'
                    + self.caption("figure", text, anchor) + "</figure>")
        if kind == "table":
            anchor, text = re.search(r"\\label\{(.*?)\}", body).group(1), self.inline(group(body, body.index(r"\caption") + 8)[0])
            inner = re.search(r"\\begin\{tabularx\}\{\\textwidth\}(.*)\\end\{tabularx\}", body, re.S).group(1)
            return f'<div id="{anchor}">' + self.table(inner[group(inner, 0)[1]:], self.caption("table", text, anchor)) + "</div>"
        raise ValueError(f"unknown environment {kind}")

    def convert(self) -> str:
        """Everything after the cover and the automatic lists, up to the bibliography."""
        text = self.body[self.body.index(r"\pagenumbering{arabic}") + len(r"\pagenumbering{arabic}"):self.body.index(r"\input{results.tex}")]
        out = []
        pattern = re.compile(r"\\begin\{(\w+)\}(\[[^\]]*\])?(.*?)\\end\{\1\}|\\(sub)?section\{", re.S)
        at = 0
        while match := pattern.search(text, at):
            out += self.paragraphs(text[at:match.start()])
            if match.group(1):
                out.append(self.block(match.group(1), match.group(2) or "", match.group(3)))
                at = match.end()
            else:
                title, at = group(text, match.end() - 1)
                out.append(self.heading(2 if match.group(4) else 1, title))
        out += self.paragraphs(text[at:])
        return "\n".join(out)

    def paragraphs(self, text: str) -> list[str]:
        return [f"<p>{self.inline(re.sub(r'\s+', ' ', part))}</p>" for part in re.split(r"\n\s*\n", text) if part.strip()]

    def bibliography(self) -> str:
        out = []
        for n, e in enumerate(self.references, 1):
            title = self.inline(e["title"])
            authors = e["author"].replace(" and others", " và cộng sự").replace(" and ", "; ")
            out.append(f'<li id="ref-{n}">{html.escape(authors)}. “{title}”. <em>{html.escape(e["journal"])}</em>, {e["year"]}. <a href="{e["url"]}">{e["url"]}</a></li>')
        return '<ol class="refs">' + "".join(out) + "</ol>"
