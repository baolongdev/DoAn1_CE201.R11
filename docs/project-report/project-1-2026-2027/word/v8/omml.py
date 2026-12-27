"""LaTeX math -> Word Equation (OMML). Unknown commands raise ValueError, nothing is dropped."""
from __future__ import annotations

import re

from docx.oxml import OxmlElement
from docx.oxml.ns import nsmap, qn

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
nsmap.setdefault("m", M)

GREEK = dict(zip("alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma tau upsilon phi varphi chi psi omega "
                 "Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega".split(),
                 "α β γ δ ϵ ε ζ η θ ϑ ι κ λ μ ν ξ π ρ σ τ υ ϕ φ χ ψ ω Γ Δ Θ Λ Ξ Π Σ Υ Φ Ψ Ω".split()))
SYMBOL = {"cdot": "·", "times": "×", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ne": "≠", "neq": "≠", "approx": "≈", "sim": "∼", "equiv": "≡", "in": "∈",
          "notin": "∉", "to": "→", "rightarrow": "→", "leftarrow": "←", "Rightarrow": "⇒", "mapsto": "↦", "infty": "∞", "partial": "∂", "nabla": "∇", "ldots": "…",
          "dots": "…", "cdots": "⋯", "vdots": "⋮", "ddots": "⋱", "circ": "∘", "top": "⊤", "pm": "±", "mp": "∓", "ll": "≪", "gg": "≫", "subset": "⊂", "subseteq": "⊆",
          "cup": "∪", "cap": "∩", "emptyset": "∅", "forall": "∀", "exists": "∃", "lVert": "‖", "rVert": "‖", "Vert": "‖", "lvert": "|", "rvert": "|", "mid": "∣",
          "langle": "⟨", "rangle": "⟩", "lfloor": "⌊", "rfloor": "⌋", "lceil": "⌈", "rceil": "⌉", "wedge": "∧", "vee": "∨", "neg": "¬", "ast": "∗", "star": "⋆", "div": "÷",
          "quad": "\u2003", "qquad": "\u2003\u2003", "degree": "°", "ell": "ℓ", "prime": "′", "propto": "∝", "odot": "⊙", "otimes": "⊗", "oplus": "⊕"}
ESCAPED = {",": "\u2009", ";": "\u2005", ":": "\u2005", " ": " ", "!": "", "%": "%", "_": "_", "&": "&", "#": "#", "{": "{", "}": "}", "|": "‖", "$": "$"}
NARY = {"sum": "∑", "prod": "∏", "int": "∫", "oint": "∮", "bigcup": "⋃", "bigcap": "⋂"}
FUNC = "sin cos tan cot arcsin arccos arctan sinh cosh tanh log ln exp det dim ker deg gcd".split()
LIMIT = {"max": "max", "min": "min", "lim": "lim", "sup": "sup", "inf": "inf", "argmin": "arg min", "argmax": "arg max", "arg": "arg"}
ACCENT = {"hat": "\u0302", "widehat": "\u0302", "tilde": "\u0303", "dot": "\u0307", "ddot": "\u0308", "bar": "\u0305", "overline": "\u0305", "vec": "\u20d7"}
STYLE = {"mathbf": "b", "boldsymbol": "bi", "bm": "bi", "mathrm": "rm", "text": "text", "textrm": "text", "operatorname": "rm", "mathit": "i"}
SCRIPT = {"mathbb": "double-struck", "mathcal": "script", "mathfrak": "fraktur", "mathsf": "sans-serif"}
FENCE = {"bmatrix": ("[", "]"), "pmatrix": ("(", ")"), "vmatrix": ("|", "|"), "Vmatrix": ("‖", "‖"), "matrix": None, "cases": ("{", "")}
RELATION = set("=<>≤≥≈≠∼≡∈→⇒,;")
ACCENTS = "".join(set(ACCENT.values()))


def el(tag, val=None):
    e = OxmlElement(tag)
    if val is not None:
        e.set(qn("m:val"), val)
    return e


def tokens(src: str) -> list[str]:
    return re.findall(r"\\begin\{\w+\*?\}|\\end\{\w+\*?\}|\\[A-Za-z]+|\\.|\d+(?:[.,]\d+)*|\s+|.", src, re.S)


class Math:
    def __init__(self, src: str, size=13):
        self.t, self.i, self.half, self.src = tokens(src), 0, int(size * 2), src

    # ---- building blocks
    @staticmethod
    def bold(text, italic):
        """Unicode mathematical bold letters: shown bold in Word and in LibreOffice (which ignores m:sty)."""
        out = ""
        greek = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡϴΣΤΥΦΧΨΩ∇αβγδεζηθικλμνξοπρςστυφχψω∂ϵϑϰϕϱϖ"
        for c in text:
            if c.isascii() and c.isalpha():
                out += chr((0x1D468 if italic else 0x1D400) + ord(c) - (65 if c.isupper() else 71))
            elif c.isdigit():
                out += chr(0x1D7CE + int(c))
            elif c in greek:
                out += chr((0x1D71C if italic else 0x1D6A8) + greek.index(c))
            else:
                out += c
        return out

    def run(self, text, sty=None, scr=None, normal=False):
        if sty in ("b", "bi"):
            text, sty = self.bold(text, sty == "bi"), "p"
        name = sty == "p" and len(text.strip()) > 1 and text.strip().isascii() and text.strip().isalpha()   # max, sin: upright in both programs
        r = el("m:r")
        if sty or scr or normal or name:
            pr = el("m:rPr")
            if normal or name:
                pr.append(el("m:nor"))
            if scr:
                pr.append(el("m:scr", scr))
            if sty and not normal and not name:
                pr.append(el("m:sty", sty))
            r.append(pr)
        w = OxmlElement("w:rPr")
        f = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            f.set(qn(a), "Times New Roman" if normal else "Cambria Math")
        w.append(f)
        if sty in (None, "i") and not normal:
            w.append(OxmlElement("w:i"))
        for tag in ("w:sz", "w:szCs"):
            z = OxmlElement(tag)
            z.set(qn("w:val"), str(self.half))
            w.append(z)
        r.append(w)
        t = el("m:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r.append(t)
        return r

    @staticmethod
    def box(tag, items):
        e = el(tag)
        for x in items:
            e.append(x)
        return e

    def fenced(self, left, right, items):
        d, pr = el("m:d"), el("m:dPr")
        pr.append(el("m:begChr", left))
        pr.append(el("m:endChr", right))
        d.append(pr)
        d.append(self.box("m:e", items))
        return d

    # ---- reading
    def peek(self):
        while self.i < len(self.t) and self.t[self.i].isspace():
            self.i += 1
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        tok = self.peek()
        if tok is None:
            raise ValueError(f"công thức kết thúc giữa chừng: {self.src!r}")
        self.i += 1
        return tok

    def raw_group(self) -> str:
        if self.next() != "{":
            raise ValueError(f"thiếu {{ trong công thức {self.src!r}")
        depth, out = 1, []
        while True:
            if self.i >= len(self.t):
                raise ValueError(f"thiếu }} trong công thức {self.src!r}")
            tok = self.t[self.i]
            self.i += 1
            depth += (tok == "{") - (tok == "}")
            if depth == 0:
                return "".join(out)
            out.append(tok)

    def sub(self, src, **kw):
        m = Math(src, self.half / 2)
        return m.seq(**kw)

    def arg(self, **kw):
        """One argument: a {group} or a single atom."""
        if self.peek() == "{":
            return self.sub(self.raw_group(), **kw)
        return self.atom(**kw)

    def scripts(self):
        lower = upper = None
        while self.peek() in ("_", "^", "'"):
            tok = self.next()
            if tok == "'":
                upper = [self.run("′")]
            elif tok == "_":
                lower = self.arg()
            else:
                upper = self.arg()
        return lower, upper

    def with_scripts(self, base):
        lower, upper = self.scripts()
        if lower is None and upper is None:
            return base
        tag = "m:sSubSup" if lower is not None and upper is not None else "m:sSub" if lower is not None else "m:sSup"
        e = self.box(tag, [self.box("m:e", base)])
        if lower is not None:
            e.append(self.box("m:sub", lower))
        if upper is not None:
            e.append(self.box("m:sup", upper))
        return [e]

    def seq(self, stop=(), sty=None, scr=None, until_relation=False):
        out = []
        while (tok := self.peek()) is not None and tok not in stop:
            if until_relation and (tok in RELATION or SYMBOL.get(tok[1:]) in RELATION or tok in (")", "]", r"\qquad", r"\quad", r"\right")):
                break
            if tok in ("_", "^"):                                # a bare exponent such as "m$^2$"
                out += self.with_scripts([self.run("\u200b", "p")])
                continue
            out += self.with_scripts(self.atom(sty=sty, scr=scr))
        return merge(out)

    def atom(self, sty=None, scr=None):
        tok = self.next()
        if tok == "{":
            self.i -= 1
            return self.sub(self.raw_group(), sty=sty, scr=scr)
        if tok in ("}", "&"):
            raise ValueError(f"{tok} không đúng chỗ trong công thức {self.src!r}")
        if not tok.startswith("\\"):
            if tok.isalpha():
                return [self.run(tok, sty, scr)]
            return [self.run({"-": "−", "~": "\u00a0", "*": "∗"}.get(tok, tok), sty if sty in ("b", "bi") else "p", scr)]
        if m := re.fullmatch(r"\\begin\{(\w+)\}", tok):
            return [self.matrix(m[1])]
        word = tok[1:]
        if word in GREEK:
            return [self.run(GREEK[word], sty or ("p" if word[0].isupper() else None))]
        if word in SYMBOL:
            return [self.run(SYMBOL[word], "p")]
        if word in ESCAPED:
            return [self.run(ESCAPED[word], "p")] if ESCAPED[word] else []
        if word in FUNC:
            return [self.run(word, "p")] + ([] if self.peek() in ("(", "_", "^", None) else [self.run("\u2009", "p")])
        if word in LIMIT:
            name = self.run(LIMIT[word], "p")
            if self.peek() == "_":
                self.next()
                name = self.box("m:limLow", [self.box("m:e", [name]), self.box("m:lim", self.arg())])
            return [name, self.run("\u2009", "p")]
        if word in STYLE:
            if STYLE[word] == "text":
                return [self.run(self.raw_group().replace("~", "\u00a0").replace("--", "–"), normal=True)]
            if STYLE[word] == "rm":
                if self.peek() == "{" and re.fullmatch(r"\{\s*[^\\{}_^$]+\}", "".join(self.t[self.i:self.t.index("}", self.i) + 1])):
                    return [self.run(self.raw_group().strip(), normal=True)]
                return self.arg(sty="p")
            return self.arg(sty=STYLE[word])
        if word in SCRIPT:
            return self.arg(sty="p", scr=SCRIPT[word])
        if word in ACCENT:
            e, pr = el("m:acc"), el("m:accPr")
            pr.append(el("m:chr", ACCENT[word]))
            e.append(pr)
            e.append(self.box("m:e", self.arg(sty=sty)))
            return [e]
        if word in ("frac", "dfrac", "tfrac"):
            return [self.box("m:f", [self.box("m:num", self.arg()), self.box("m:den", self.arg())])]
        if word == "sqrt":
            e, pr = el("m:rad"), el("m:radPr")
            deg = []
            if self.peek() == "[":
                self.next()
                deg = self.seq(stop=("]",))
                self.next()
            else:
                pr.append(el("m:degHide", "1"))
            for x in (pr, self.box("m:deg", deg), self.box("m:e", self.arg())):
                e.append(x)
            return [e]
        if word in NARY:
            lower, upper = self.scripts()
            e, pr = el("m:nary"), el("m:naryPr")
            pr.append(el("m:chr", NARY[word]))
            pr.append(el("m:limLoc", "subSup" if "int" in word else "undOvr"))
            for tag, x in (("m:subHide", lower), ("m:supHide", upper)):
                if x is None:
                    pr.append(el(tag, "1"))
            for x in (pr, self.box("m:sub", lower or []), self.box("m:sup", upper or []), self.box("m:e", self.seq(stop=(r"\right",), until_relation=True))):
                e.append(x)
            return [e]
        if word == "left":
            left = self.delimiter()
            inner = self.seq(stop=(r"\right",))
            self.next()
            return [self.fenced(left, self.delimiter(), inner)]
        if word in ("displaystyle", "limits", "nolimits"):
            return []
        raise ValueError(f"lệnh toán lạ \\{word} trong {self.src.strip()!r}")

    def delimiter(self):
        tok = self.next()
        if tok == ".":
            return ""
        return SYMBOL.get(tok[1:]) or ESCAPED[tok[1:]] if tok.startswith("\\") else tok

    def matrix(self, name):
        if name not in FENCE:
            raise ValueError(f"môi trường toán lạ {name} trong {self.src.strip()!r}")
        depth, inner = 1, []
        while True:
            if self.i >= len(self.t):
                raise ValueError(f"thiếu \\end{{{name}}}")
            tok = self.t[self.i]
            self.i += 1
            depth += tok.startswith(r"\begin{") - tok.startswith(r"\end{")
            if depth == 0:
                break
            inner.append(tok)
        rows, depth = [[[]]], 0
        for tok in inner:
            depth += tok.startswith((r"\begin{", "{")) - tok.startswith((r"\end{", "}"))
            if depth == 0 and tok == r"\\":
                rows.append([[]])
            elif depth == 0 and tok == "&":
                rows[-1].append([])
            else:
                rows[-1][-1].append(tok)
        rows = [r for r in rows if any("".join(c).strip() for c in r)]
        n = max(len(r) for r in rows)
        m, pr, mcs, mc, mcpr = (el(x) for x in ("m:m", "m:mPr", "m:mcs", "m:mc", "m:mcPr"))
        mcpr.append(el("m:count", str(n)))
        mcpr.append(el("m:mcJc", "left" if name == "cases" else "center"))
        mc.append(mcpr)
        mcs.append(mc)
        pr.append(mcs)
        m.append(pr)
        for r in rows:
            m.append(self.box("m:mr", [self.box("m:e", self.sub("".join(c))) for c in r + [[]] * (n - len(r))]))
        return self.fenced(*FENCE[name], [m]) if FENCE[name] else m


def merge(items):
    """Neighbouring runs with the same look become one run, so that Word shows a clean equation."""
    out = []
    for e in items:
        if out and e.tag == qn("m:r") and out[-1].tag == qn("m:r"):
            sig = lambda r: [(x.tag, tuple(x.attrib.items())) for x in r.iter() if x.tag != qn("m:t")]  # noqa: E731
            if sig(e) == sig(out[-1]):
                out[-1].find(qn("m:t")).text += e.find(qn("m:t")).text
                continue
        out.append(e)
    return out


def omath(src: str, size=13):
    m = Math(src, size)
    e = el("m:oMath")
    for x in merge(m.seq()):
        e.append(x)
    if m.peek() is not None:
        raise ValueError(f"thừa {m.peek()!r} trong công thức {src!r}")
    return e
