#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Inclusio-inspired Markdown -> LaTeX (beonux-press.cls) -> PDF builder and verifier.

Generates deterministic semantic .tex files from canonical .md press artefacts,
compiles them in parallel using lualatex/pdflatex with tex/beonux-press.cls,
and verifies PDF structure and metadata.

Usage:
    python3 scripts/build-docs.py --render-tex   # regenerate .tex from .md
    python3 scripts/build-docs.py --build        # regenerate .tex and compile all PDFs
    python3 scripts/build-docs.py --check        # verify .md, .tex, .cls, and .pdf parity
    python3 scripts/build-docs.py --previews DIR # render PNG page previews for visual QA
"""

from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class PressDoc:
    """Class `PressDoc`."""
    md_rel: str
    theme: str          # "dusk" or "porcelain"
    orientation: str    # "portrait" or "landscape"
    kicker: str
    badge: str
    cover_title: str
    cover_subtitle: str
    is_deck: bool = False
    add_brand_swatches: bool = False
    add_desktop_figure: bool = False
    lang: str = "en"
    one_sheet: bool = False


DOCS: list[PressDoc] = [
    PressDoc(
        md_rel="press-release/beonux-v0.0.1-launch.md",
        theme="dusk",
        orientation="portrait",
        kicker="PRESS RELEASE",
        badge="",
        cover_title="Beonux Brings Quiet to the Desktop",
        cover_subtitle="A free, open desktop built for busy minds.",
        one_sheet=True,
    ),
    PressDoc(
        md_rel="press-release/beonux-v0.0.1-launch-fr.md",
        theme="dusk",
        orientation="portrait",
        kicker="COMMUNIQUÉ DE PRESSE",
        badge="",
        cover_title="Beonux ramène le calme sur le bureau",
        cover_subtitle="Un bureau libre et gratuit, pensé pour les esprits bien occupés.",
        lang="fr",
        one_sheet=True,
    ),
    PressDoc(
        md_rel="fact-sheet/beonux-v0.0.1-fact-sheet.md",
        theme="porcelain",
        orientation="portrait",
        kicker="TECHNICAL FACT SHEET",
        badge="SPEC SHEET",
        cover_title="Fact Sheet",
        cover_subtitle="Beonux OS 0.0.1 architecture, scrolling desktop, CPU profiles, and security posture at a glance.",
    ),
    PressDoc(
        md_rel="reviewers-guide/beonux-v0.0.1-reviewers-guide.md",
        theme="dusk",
        orientation="portrait",
        kicker="REVIEWER'S GUIDE",
        badge="DRAFT",
        cover_title="Reviewer's Guide",
        cover_subtitle="Hands-on evaluation route, and measurement method for Beonux OS 0.0.1.",
        add_desktop_figure=True,
    ),
    PressDoc(
        md_rel="faq/beonux-faq.md",
        theme="porcelain",
        orientation="portrait",
        kicker="FREQUENTLY ASKED QUESTIONS",
        badge="Q&A",
        cover_title="Press FAQ",
        cover_subtitle="Clear answers on Arch and CachyOS compatibility, AppImages, Distrobox, A/B recovery, privacy, and post-quantum SSH.",
    ),
    PressDoc(
        md_rel="briefing-deck/beonux-briefing-deck.md",
        theme="dusk",
        orientation="landscape",
        kicker="GUIDED BRIEFING DECK",
        badge="SLIDES",
        cover_title="Beonux Briefing",
        cover_subtitle="Five-part widescreen press walkthrough covering scrolling windows, the read-only core, Dusk and Porcelain, AppImages, and verifiable evidence.",
        is_deck=True,
    ),
    PressDoc(
        md_rel="brand-guidelines/trademark-and-asset-usage.md",
        theme="porcelain",
        orientation="portrait",
        kicker="BRAND & LEGAL GUIDELINES",
        badge="IDENTITY",
        cover_title="Brand Guidelines",
        cover_subtitle="Name capitalisation, plain b logo clear-space rules, and canonical Dusk and Porcelain colour tokens.",
        add_brand_swatches=True,
    ),
    PressDoc(
        md_rel="outreach/distro-launch-and-release-plan.md",
        theme="dusk",
        orientation="portrait",
        kicker="RELEASE OPERATIONS",
        badge="LAUNCH PLAN",
        cover_title="Launch Plan",
        cover_subtitle="Release phases and a checklist, with Linux press, YouTube, podcast, and directory outreach.",
    ),
]


# A slide without a capture of its own shows the wallpaper, so nothing untested looks shown.
SLIDE_PICTURES = {1: "screen-desktop.jpg", 3: "screen-launcher.jpg", 4: "screen-files.jpg"}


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


def convert_inline(text: str) -> str:
    """Convert inline Markdown (code, links, bold, italic) to semantic Beonux LaTeX macros."""
    tokens: list[str] = []

    def stash(val: str) -> str:
        """Function `stash`."""
        idx = len(tokens)
        tokens.append(val)
        return f"@@TOK{idx}@@"

    # 1. Inline code
    def tex_code(m: re.Match[str]) -> str:
        """Set a piece of code in LaTeX."""
        return stash(r"\beonuxcode{" + tex_escape(m.group(1)) + "}")

    work = re.sub(r"`([^`]+)`", tex_code, text)

    # 2. Markdown links [label](url)
    def tex_link(m: re.Match[str]) -> str:
        """Set a link in LaTeX."""
        label = tex_escape(m.group(1))
        url = m.group(2)
        if url.startswith(("http://", "https://", "mailto:")):
            safe_url = url.replace("%", r"\%").replace("#", r"\#")
            return stash(r"\href{" + safe_url + "}{" + label + "}")
        # Relative repo link -> display cleanly as bold reference
        return stash(r"\beonuxkey{" + label + "}")

    work = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", tex_link, work)

    # 3. Bare emails like press@beonux.com
    def tex_email(m: re.Match[str]) -> str:
        """Set an email address in LaTeX."""
        addr = m.group(0)
        return stash(r"\href{mailto:" + addr + "}{" + tex_escape(addr) + "}")

    work = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", tex_email, work)

    # 4. Bold **...**
    def tex_bold(m: re.Match[str]) -> str:
        """Set bold words in LaTeX."""
        inner = m.group(1)
        # Re-expand tokens inside bold if any
        return stash(r"\beonuxkey{" + tex_escape(inner) + "}")

    work = re.sub(r"\*\*([^*]+)\*\*", tex_bold, work)

    # 5. Italic *...*
    def tex_italic(m: re.Match[str]) -> str:
        """Set italic words in LaTeX."""
        return stash(r"\emph{" + tex_escape(m.group(1)) + "}")

    work = re.sub(r"\*([^*]+)\*", tex_italic, work)

    # Escape remaining plain text
    work = tex_escape(work)

    # Restore tokens (handles nested tokens if any)
    for _ in range(3):
        if "@@TOK" not in work:
            break
        for idx, val in enumerate(tokens):
            work = work.replace(f"@@TOK{idx}@@", val)
    return work


def render_table(lines: list[str]) -> str:
    """Function `render_table`."""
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
    header = " & ".join(
        r"{\fontsize{8.5}{11}\selectfont\bfseries\color{beonuxSlate}" + convert_inline(c) + "}"
        for c in rows[0]
    )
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


def markdown_to_tex_body(md_text: str, doc: PressDoc) -> str:
    """Function `markdown_to_tex_body`."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    slide_num = 0
    skipped_h1 = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Top-level H1 is already rendered on the Beonux cover page
        if stripped.startswith("# ") and not skipped_h1:
            skipped_h1 = True
            i += 1
            continue

        # Draft notice -> prominent IMPORTANT card (Build Workbook style)
        if stripped.startswith("**Draft"):
            clean = stripped.replace("**", "").removeprefix("Draft. ")
            out.append(r"\begin{beonuximportant}[DRAFT]")
            out.append(convert_inline(clean))
            out.append(r"\end{beonuximportant}")
            i += 1
            continue

        # H2 section (or Slide in Briefing Deck)
        if stripped.startswith("## "):
            heading = stripped[3:].strip()
            if doc.is_deck:
                slide_num += 1
                badge = f"SLIDE {slide_num:02d}"
                out.append(
                    r"\beonuxslide{" + tex_escape(doc.kicker) + "}{" + badge + "}{" + convert_inline(heading) + "}"
                )
                picture = SLIDE_PICTURES.get(slide_num, "wallpaper-dark.jpg")
                out.append(r"\beonuxslidepicture{\beonux@assetDir/" + picture + "}")
            else:
                out.append(r"\section{" + convert_inline(heading) + "}")
            i += 1
            continue

        # H3 subsection
        if stripped.startswith("### "):
            heading = stripped[4:].strip()
            out.append(r"\subsection{" + convert_inline(heading) + "}")
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(tex_escape(lines[i]))
                i += 1
            i += 1
            out.append(r"\begin{beonuxcodeblock}")
            out.append(r"\\".join(code_lines))
            out.append(r"\end{beonuxcodeblock}")
            continue

        # Markdown table
        if stripped.startswith("|"):
            tbl_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            out.append(render_table(tbl_lines))
            continue

        # Unordered list / checklist
        if stripped.startswith("- "):
            items: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                raw_item = lines[i].strip()[2:].strip()
                if raw_item.startswith("[ ] "):
                    items.append(r"\item[\beonuxbox] " + convert_inline(raw_item[4:]))
                elif raw_item.startswith(("[x] ", "[X] ")):
                    items.append(r"\item[\beonuxboxdone] " + convert_inline(raw_item[4:]))
                else:
                    items.append(r"\item " + convert_inline(raw_item))
                i += 1
            out.append(r"\begin{itemize}")
            out.extend(items)
            out.append(r"\end{itemize}")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                raw_item = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(r"\item " + convert_inline(raw_item))
                i += 1
            out.append(r"\begin{enumerate}")
            out.extend(items)
            out.append(r"\end{enumerate}")
            continue

        para = read_paragraph(lines[i:])
        i += len(para)
        out.append(convert_inline(" ".join(para)) + "\n")

    # Optional visual enrichments grounded in official press assets
    if doc.add_desktop_figure:
        out.extend(
            [
                r"\vspace{8pt}",
                r"\begin{beonuxrule}[MEDIA \& VERIFICATION CONTACT]",
                r"High-resolution Dusk and Porcelain screenshots, canonical plain \beonuxcode{b} vector marks, and SHA-256 checksums are bundled in \href{https://github.com/beonux/beonux-press}{github.com/beonux/beonux-press}. Press and review enquiries: \href{mailto:press@beonux.com}{press@beonux.com}.",
                r"\end{beonuxrule}",
            ]
        )

    if doc.add_brand_swatches:
        out.extend(
            [
                r"\begin{tabularx}{\linewidth}{XX}",
                r"\fcolorbox{beonuxHair}{beonuxDusk}{\parbox[c][20mm]{0.92\linewidth}{\centering\includegraphics[height=10mm]{\beonux@assetDir/beonux-symbol-white.png}\\[4pt]{\fontsize{8}{10}\selectfont\color{white}Dusk surface (\#0D0D18)}}} &",
                r"\fcolorbox{beonuxHair}{beonuxSurface}{\parbox[c][20mm]{0.92\linewidth}{\centering\includegraphics[height=10mm]{\beonux@assetDir/beonux-symbol-black.png}\\[4pt]{\fontsize{8}{10}\selectfont\color{beonuxInk}Porcelain surface (\#F3F4F8)}}} \\",
                r"\end{tabularx}",
            ]
        )

    body = "\n".join(out).strip() + "\n"
    if doc.add_brand_swatches:
        for name in ("Dusk", "Porcelain", "Periwinkle", "Indigo"):
            colour = "beonuxSurface" if name == "Porcelain" else f"beonux{name}"
            body = body.replace(rf"\beonuxkey{{{name}}} &", rf"\beonuxswatch{{{colour}}}\beonuxkey{{{name}}} &")
    return body


# A French page says its language to a screen reader, and is not cut by the rules for English words.
FRENCH = ["\\hypersetup{pdflang={fr}}", "\\hyphenpenalty=10000"]


def prepared(text: str, doc: PressDoc) -> str:
    """A single sheet has its subtitle in the band, and French signs keep the word beside them on their line."""
    if doc.one_sheet:
        text = text.replace(f"\n*{doc.cover_subtitle}*\n", "", 1)
    return re.sub(r" (?=[:;!?»])|(?<=«) ", "\u00a0", text) if doc.lang == "fr" else text


def generate_tex(doc: PressDoc) -> str:
    """Function `generate_tex`."""
    md_path = ROOT / doc.md_rel
    md_text = md_path.read_text(encoding="utf-8")
    body = markdown_to_tex_body(prepared(md_text, doc), doc)
    # Asset dir relative to the .tex file (all press docs sit 1 level below repo root)
    asset_dir = "../assets"

    header = [
        # REUSE-IgnoreStart
        "% SPDX-License-Identifier: MIT",
        # REUSE-IgnoreEnd
        f"% Generated deterministically from {doc.md_rel} via scripts/build-docs.py",
        f"\\documentclass[{doc.theme},{doc.orientation}]{{beonux-press}}",
        "",
        f"\\beonuxTitle{{{tex_escape(doc.cover_title)}}}",
        f"\\beonuxSubtitle{{{tex_escape(doc.cover_subtitle)}}}",
        "\\beonuxVersion{0.0.1}",
        f"\\beonuxDate{{{'' if doc.one_sheet else 'December 2026'}}}",
        *(FRENCH if doc.lang == "fr" else []),
        f"\\beonuxKicker{{{tex_escape(doc.kicker)}}}",
        f"\\beonuxBadge{{{tex_escape(doc.badge)}}}",
        f"\\beonuxAssetDir{{{asset_dir}}}",
        *(["\\beonuxonesheet"] if doc.one_sheet else []),
        "",
        "\\begin{document}",
        "\\makebeonuxcover",
        "",
    ]
    # Allow internal \beonux@assetDir access cleanly inside document if referenced
    tex = "\n".join(header) + body.replace(r"\beonux@assetDir", asset_dir) + "\n\\end{document}\n"
    return tex


def compile_one(doc: PressDoc, engine: str) -> tuple[str, int, str]:
    """Function `compile_one`."""
    tex_path = (ROOT / doc.md_rel).with_suffix(".tex")
    pdf_path = (ROOT / doc.md_rel).with_suffix(".pdf")
    env = dict(os.environ)
    env["TEXINPUTS"] = f"{ROOT / 'tex'}:{env.get('TEXINPUTS', '')}"

    with tempfile.TemporaryDirectory() as build_dir:
        cmd = [
            engine,
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-output-directory={build_dir}",
            str(tex_path.name),
        ]
        # Two passes for accurate cross-references, bookmarks, and TikZ overlay positioning
        for _ in range(2):
            res = subprocess.run(
                cmd,
                cwd=str(tex_path.parent),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode != 0:
                log_tail = "\n".join((res.stdout + "\n" + res.stderr).splitlines()[-30:])
                raise RuntimeError(f"TeX failed on {tex_path.relative_to(ROOT)}:\n{log_tail}")

        built_pdf = Path(build_dir) / pdf_path.name
        if not built_pdf.is_file():
            raise RuntimeError(f"Expected PDF missing: {built_pdf}")
        shutil.copy2(built_pdf, pdf_path)

    # Verify PDF metadata & page count via pdfinfo
    pages = 0
    if shutil.which("pdfinfo"):
        info = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
        m = re.search(r"^Pages:\s+(\d+)", info, re.M)
        pages = int(m.group(1)) if m else 0
    size_kb = pdf_path.stat().st_size / 1024.0
    return str(pdf_path.relative_to(ROOT)), pages, f"{size_kb:.1f} KB"


def render_previews(out_dir: Path) -> None:
    """Function `render_previews`."""
    if not shutil.which("pdftoppm"):
        raise SystemExit("pdftoppm is required to render preview PNGs")
    out_dir.mkdir(parents=True, exist_ok=True)
    for doc in DOCS:
        pdf_path = (ROOT / doc.md_rel).with_suffix(".pdf")
        stem = pdf_path.stem
        subprocess.run(
            ["pdftoppm", "-png", "-r", "120", str(pdf_path), str(out_dir / stem)],
            check=True,
        )
    print(f"[build-docs] Rendered PNG previews into {out_dir}")


def main() -> int:
    """Function `main`."""
    parser = argparse.ArgumentParser(description="Build and verify Beonux Press MD/TeX/CLS/PDF kit.")
    parser.add_argument("--render-tex", action="store_true", help="Generate .tex files from .md sources")
    parser.add_argument("--build", action="store_true", help="Generate .tex and compile all .pdf files")
    parser.add_argument("--check", action="store_true", help="Verify .cls, .md, .tex, and .pdf parity")
    parser.add_argument("--previews", help="Render PNG previews of all PDFs into directory")
    args = parser.parse_args()

    if not any((args.render_tex, args.build, args.check, args.previews)):
        args.check = True

    if not (ROOT / "tex/beonux-press.cls").is_file():
        raise SystemExit("Missing tex/beonux-press.cls")

    if args.render_tex or args.build:
        for doc in DOCS:
            tex_path = (ROOT / doc.md_rel).with_suffix(".tex")
            tex_path.write_text(generate_tex(doc), encoding="utf-8")
        print(f"[build-docs] Rendered {len(DOCS)} semantic .tex files from Markdown.")

    if args.build:
        engine = shutil.which("xelatex") or shutil.which("pdflatex") or shutil.which("lualatex")
        if not engine:
            raise SystemExit("No xelatex, pdflatex or lualatex engine found on PATH")
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(len(DOCS), 4)) as pool:
            futs = [pool.submit(compile_one, d, engine) for d in DOCS]
            for fut in futs:
                rel, pages, size = fut.result()
                print(f"  [PDF] {rel:<52} {pages} page(s)  ({size})")

    if args.check:
        for doc in DOCS:
            md_path = ROOT / doc.md_rel
            tex_path = md_path.with_suffix(".tex")
            pdf_path = md_path.with_suffix(".pdf")
            if not md_path.is_file():
                raise SystemExit(f"Missing Markdown source: {md_path.relative_to(ROOT)}")
            if not tex_path.is_file():
                raise SystemExit(f"Missing TeX source: {tex_path.relative_to(ROOT)}")
            expected_tex = generate_tex(doc)
            if tex_path.read_text(encoding="utf-8") != expected_tex:
                raise SystemExit(f"Stale TeX file (run make build): {tex_path.relative_to(ROOT)}")
            if not pdf_path.is_file():
                raise SystemExit(f"Missing rendered PDF: {pdf_path.relative_to(ROOT)}")
            raw = pdf_path.read_bytes()
            if not raw.startswith(b"%PDF-") or len(raw) < 4096:
                raise SystemExit(f"Invalid PDF file: {pdf_path.relative_to(ROOT)}")
        print(f"[build-docs] OK: verified tex/beonux-press.cls + {len(DOCS)} MD/TeX/PDF press artefacts.")

    if args.previews:
        render_previews(Path(args.previews))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
