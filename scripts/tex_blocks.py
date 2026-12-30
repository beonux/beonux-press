# SPDX-License-Identifier: MIT
"""Turn the Markdown of a press document into the LaTeX of beonux-press.cls."""

from __future__ import annotations

import re

SLIDE_PICTURES = {
    1: "pictures/desktop-dark-en.jpg",
    2: "pictures/search-dark-en.jpg",
    3: "pictures/desktop-light-en.jpg",
    4: "pictures/files-dark-en.jpg",
    5: "slide-computers.jpg",
}

CONTACT = [
    r"\vspace{8pt}",
    r"\begin{beonuxrule}[MEDIA \& VERIFICATION CONTACT]",
    r"High-resolution Dusk and Porcelain screenshots, canonical plain \beonuxcode{b} vector marks, and SHA-256 checksums are bundled in \href{https://github.com/beonux/beonux-press}{github.com/beonux/beonux-press}. Press and review enquiries: \href{mailto:press@beonux.com}{press@beonux.com}.",
    r"\end{beonuxrule}",
]
SWATCHES = [
    r"\begin{tabularx}{\linewidth}{XX}",
    r"\fcolorbox{beonuxHair}{beonuxDusk}{\parbox[c][20mm]{0.92\linewidth}{\centering\includegraphics[height=10mm]{\beonux@assetDir/beonux-symbol-white.png}\\[4pt]{\fontsize{8}{10}\selectfont\color{white}Dusk surface (\#0D0D18)}}} &",
    r"\fcolorbox{beonuxHair}{beonuxSurface}{\parbox[c][20mm]{0.92\linewidth}{\centering\includegraphics[height=10mm]{\beonux@assetDir/beonux-symbol-black.png}\\[4pt]{\fontsize{8}{10}\selectfont\color{beonuxInk}Porcelain surface (\#F3F4F8)}}} \\",
    r"\end{tabularx}",
]


def tex_escape(text: str) -> str:
    """Escape plain text for LaTeX while keeping clean typography."""
    repl = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    # All at once, so the braces of one replacement are not escaped by the next.
    out = text.translate(str.maketrans(dict(repl)))
    out = out.replace("—", "---").replace("–", "--").replace("·", r"\beonuxdot{}")
    out = out.replace("→", r"\beonuxarrow{}").replace("×", r"\beonuxtimes{}")
    out = out.replace("’", "'").replace("‘", "`").replace("“", "``").replace("”", "''")
    return out


def tex_link(label: str, url: str) -> str:
    """A link. One that leads into the repository is shown as a name."""
    if url.startswith(("http://", "https://", "mailto:")):
        safe_url = url.replace("%", r"\%").replace("#", r"\#")
        return r"\href{" + safe_url + "}{" + tex_escape(label) + "}"
    return r"\beonuxkey{" + tex_escape(label) + "}"


# What each sign in Markdown becomes, in the order in which they are looked for.
INLINE = (
    (r"`([^`]+)`", lambda m: r"\beonuxcode{" + tex_escape(m[1]) + "}"),
    (r"\[([^\]]+)\]\(([^)]+)\)", lambda m: tex_link(m[1], m[2])),
    (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", lambda m: r"\href{mailto:" + m[0] + "}{" + tex_escape(m[0]) + "}"),
    (r"\*\*([^*]+)\*\*", lambda m: r"\beonuxkey{" + tex_escape(m[1]) + "}"),
    (r"\*([^*]+)\*", lambda m: r"\emph{" + tex_escape(m[1]) + "}"),
)


def convert_inline(text: str) -> str:
    """Convert inline Markdown (code, links, bold, italic) to semantic Beonux LaTeX macros."""
    done: list[str] = []

    def stash(made: str) -> str:
        """Put finished LaTeX aside, so that nothing changes it again."""
        done.append(made)
        return f"@@TOK{len(done) - 1}@@"

    for sign, make in INLINE:
        text = re.sub(sign, lambda found, make=make: stash(make(found)), text)
    text = tex_escape(text)
    # A finished piece can hold another one.
    for _ in range(3):
        for number, made in enumerate(done):
            text = text.replace(f"@@TOK{number}@@", made)
    return text


def render_table(lines: list[str]) -> str:
    """A Markdown table as a TeX table."""
    rows: list[list[str]] = []
    for raw in lines:
        stripped = raw.strip().strip("|")
        cells = [c.strip() for c in stripped.split("|")]
        if all(re.fullmatch(r"[:\- ]+", c) for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return ""
    ncols = len(rows[0])
    if ncols == 2:
        colspec = r">{\raggedright\arraybackslash}p{0.28\linewidth} >{\raggedright\arraybackslash}X"
    elif ncols == 3:
        colspec = r">{\raggedright\arraybackslash}p{0.2\linewidth} >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}p{0.38\linewidth}"
    else:
        colspec = " ".join([r">{\raggedright\arraybackslash}X"] * ncols)

    out = [
        r"\vspace{4pt}",
        r"\begin{tabularx}{\linewidth}{" + colspec + "}",
    ]
    header = " & ".join(r"{\fontsize{8.5}{11}\selectfont\bfseries\color{beonuxSlate}" + convert_inline(c) + "}" for c in rows[0])
    out.append(header + r" \\")
    out.append(r"\midrule")
    for row in rows[1:]:
        padded = row + [""] * (ncols - len(row))
        out.append(" & ".join(convert_inline(c) for c in padded[:ncols]) + r" \\")
    out.append(r"\bottomrule")
    out.append(r"\end{tabularx}")
    out.append(r"\vspace{6pt}")
    return "\n".join(out)


def read_paragraph(lines: list[str]) -> list[str]:
    """The lines up to the next block. A line that starts no known block is an error."""
    para: list[str] = []
    for line in map(str.strip, lines):
        if not line or line.startswith(("#", "|", "- ", "```", "---")) or re.match(r"\d+\.\s+", line):
            break
        para.append(line)
    if not para:
        raise SystemExit(f"Cannot turn this line into LaTeX: {lines[0].strip()}")
    return para


class Body:
    """The blocks of one document, from the first line to the last."""

    def __init__(self, text: str, doc) -> None:
        self.lines, self.at, self.doc = text.splitlines(), 0, doc
        self.out: list[str] = []
        self.slide, self.titled = 0, False

    def take(self, start: str) -> list[str]:
        """This line and those after it that begin in the same way."""
        found = []
        while self.at < len(self.lines) and re.match(start, self.lines[self.at].strip()):
            found.append(self.lines[self.at].strip())
            self.at += 1
        return found

    def rule(self, _line: str) -> None:
        """An empty line or a rule stands for nothing."""
        self.at += 1

    def title(self, line: str) -> None:
        """The first title is on the cover already."""
        if self.titled:
            self.paragraph(line)
        else:
            self.titled = True
            self.at += 1

    def draft(self, line: str) -> None:
        """The notice of a draft is a card of its own."""
        words = line.replace("**", "").removeprefix("Draft. ")
        self.out += [r"\begin{beonuximportant}[DRAFT]", convert_inline(words), r"\end{beonuximportant}"]
        self.at += 1

    def section(self, line: str) -> None:
        """A section, or one slide of the briefing."""
        self.at += 1
        heading = convert_inline(line[3:].strip())
        if not self.doc.is_deck:
            self.out.append(r"\section{" + heading + "}")
            return
        self.slide += 1
        self.out.append(r"\beonuxslide{" + heading + "}")
        self.out.append(r"\beonuxslidepicture{\beonux@assetDir/" + SLIDE_PICTURES.get(self.slide, "slide-peak-dark.jpg") + "}")

    def subsection(self, line: str) -> None:
        """A heading below a section."""
        self.out.append(r"\subsection{" + convert_inline(line[4:].strip()) + "}")
        self.at += 1

    def code(self, _line: str) -> None:
        """Lines of code up to the closing fence."""
        rest = self.lines[self.at + 1 :]
        long = next((number for number, line in enumerate(rest) if line.strip().startswith("```")), len(rest))
        self.out += [r"\begin{beonuxcodeblock}", r"\\".join(map(tex_escape, rest[:long])), r"\end{beonuxcodeblock}"]
        self.at += long + 2

    def table(self, _line: str) -> None:
        """Rows with bars."""
        self.out.append(render_table(self.take(r"\|")))

    def items(self, _line: str) -> None:
        """A list, or a list to tick off."""
        self.out.append(r"\begin{itemize}")
        for line in self.take("- "):
            text = line[2:].strip()
            box = {"[ ] ": r"\item[\beonuxbox] ", "[x] ": r"\item[\beonuxboxdone] "}.get(text[:4].lower())
            self.out.append(box + convert_inline(text[4:]) if box else r"\item " + convert_inline(text))
        self.out.append(r"\end{itemize}")

    def steps(self, _line: str) -> None:
        """A list with numbers."""
        found = [r"\item " + convert_inline(re.sub(r"^\d+\.\s+", "", line)) for line in self.take(r"\d+\.\s+")]
        self.out += [r"\begin{enumerate}", *found, r"\end{enumerate}"]

    def paragraph(self, _line: str) -> None:
        """Everything else."""
        found = read_paragraph(self.lines[self.at :])
        self.at += len(found)
        self.out.append(convert_inline(" ".join(found)) + "\n")

    BLOCKS = (
        (r"$|---$", rule),
        ("# ", title),
        (r"\*\*Draft", draft),
        ("## ", section),
        ("### ", subsection),
        ("```", code),
        (r"\|", table),
        ("- ", items),
        (r"\d+\.\s+", steps),
        ("", paragraph),
    )

    def write(self) -> str:
        """Each line is given to the first kind of block that it begins."""
        while self.at < len(self.lines):
            line = self.lines[self.at].strip()
            block = next(block for start, block in self.BLOCKS if re.match(start, line))
            block(self, line)
        extra = CONTACT * self.doc.add_desktop_figure + SWATCHES * self.doc.add_brand_swatches
        return "\n".join(self.out + extra).strip() + "\n"


def markdown_to_tex_body(text: str, doc) -> str:
    """The body of a document. Names of colours get a sample beside them."""
    body = Body(text, doc).write()
    if doc.add_brand_swatches:
        for name in ("Dusk", "Porcelain", "Periwinkle", "Indigo"):
            colour = "beonuxSurface" if name == "Porcelain" else f"beonux{name}"
            body = body.replace(rf"\beonuxkey{{{name}}} &", rf"\beonuxswatch{{{colour}}}\beonuxkey{{{name}}} &")
    return body
