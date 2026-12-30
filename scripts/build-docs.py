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

from tex_blocks import markdown_to_tex_body, tex_escape

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class PressDoc:
    """One document: its text, its look, and the lines on its cover."""

    md_rel: str
    theme: str  # "dusk" or "porcelain"
    orientation: str  # "portrait" or "landscape"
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
        kicker="BRIEFING",
        badge="SLIDES",
        cover_title="Beonux Briefing",
        cover_subtitle="Five pictures of what changes when you sit down at Beonux.",
        is_deck=True,
    ),
    PressDoc(
        md_rel="briefing-deck/beonux-briefing-deck-fr.md",
        theme="dusk",
        orientation="landscape",
        kicker="PRÉSENTATION",
        badge="DIAPOSITIVES",
        cover_title="Voici Beonux",
        cover_subtitle="Cinq images de ce qui change avec Beonux.",
        is_deck=True,
        lang="fr",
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


# A French page says its language to a screen reader, and is not cut by the rules for English words.
FRENCH = ["\\hypersetup{pdflang={fr}}", "\\hyphenpenalty=10000"]


def prepared(text: str, doc: PressDoc) -> str:
    """A single sheet has its subtitle in the band, and French signs keep the word beside them on their line."""
    if doc.one_sheet:
        text = text.replace(f"\n*{doc.cover_subtitle}*\n", "", 1)
    return re.sub(r" (?=[:;!?»])|(?<=«) ", "\u00a0", text) if doc.lang == "fr" else text


def generate_tex(doc: PressDoc) -> str:
    """The document in TeX, made from its Markdown."""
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
        "\\beonuxDate{}",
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
    """Make the PDF of a document. The answer holds its name, the exit status and what TeX said."""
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
    """Draw every page of the PDFs as a picture, to look at them."""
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


def write_tex() -> None:
    """Write the LaTeX of every document."""
    for doc in DOCS:
        (ROOT / doc.md_rel).with_suffix(".tex").write_text(generate_tex(doc), encoding="utf-8")
    print(f"[build-docs] Rendered {len(DOCS)} semantic .tex files from Markdown.")


def write_pdfs() -> None:
    """Set every document, up to four at the same time."""
    engine = shutil.which("xelatex") or shutil.which("pdflatex") or shutil.which("lualatex")
    if not engine:
        raise SystemExit("No xelatex, pdflatex or lualatex engine found on PATH")
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(len(DOCS), 4)) as pool:
        for rel, pages, size in pool.map(lambda doc: compile_one(doc, engine), DOCS):
            print(f"  [PDF] {rel:<52} {pages} page(s)  ({size})")


def check_document(doc: PressDoc) -> None:
    """The three forms of a document are there and belong together."""
    source = ROOT / doc.md_rel
    tex, pdf = source.with_suffix(".tex"), source.with_suffix(".pdf")
    for path, what in ((source, "Markdown source"), (tex, "TeX source")):
        if not path.is_file():
            raise SystemExit(f"Missing {what}: {path.relative_to(ROOT)}")
    if tex.read_text(encoding="utf-8") != generate_tex(doc):
        raise SystemExit(f"Stale TeX file (run make build): {tex.relative_to(ROOT)}")
    if not pdf.is_file():
        raise SystemExit(f"Missing rendered PDF: {pdf.relative_to(ROOT)}")
    raw = pdf.read_bytes()
    if not raw.startswith(b"%PDF-") or len(raw) < 4096:
        raise SystemExit(f"Invalid PDF file: {pdf.relative_to(ROOT)}")


def main() -> int:
    """Do what was asked for, or check when nothing was."""
    parser = argparse.ArgumentParser(description="Build and verify Beonux Press MD/TeX/CLS/PDF kit.")
    parser.add_argument("--render-tex", action="store_true", help="Generate .tex files from .md sources")
    parser.add_argument("--build", action="store_true", help="Generate .tex and compile all .pdf files")
    parser.add_argument("--check", action="store_true", help="Verify .cls, .md, .tex, and .pdf parity")
    parser.add_argument("--previews", help="Render PNG previews of all PDFs into directory")
    args = parser.parse_args()

    if not (ROOT / "tex/beonux-press.cls").is_file():
        raise SystemExit("Missing tex/beonux-press.cls")
    if args.render_tex or args.build:
        write_tex()
    if args.build:
        write_pdfs()
    if args.check or not any((args.render_tex, args.build, args.previews)):
        for doc in DOCS:
            check_document(doc)
        print(f"[build-docs] OK: verified tex/beonux-press.cls + {len(DOCS)} MD/TeX/PDF press artefacts.")
    if args.previews:
        render_previews(Path(args.previews))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
