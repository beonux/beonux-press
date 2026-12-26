%% SPDX-License-Identifier: MIT
%% Copyright (c) 2026 Sebastien Rousseau and Beonux Contributors
%%
%% beonux-press.cls — Official Beonux OS Press Kit Document Class
%% Base design: Beonux Build Workbook (0.0.1) & Beonux Design Guidelines (0.0.4)
%% Architecture: Semantic-macro separation & Type 1 print-safe typography from Inclusio.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{beonux-press}[2026/12/20 Beonux OS Press Kit Class]

%% ── Class options ───────────────────────────────────────────────────────
\newif\ifbeonux@dusk      \beonux@dusktrue
\newif\ifbeonux@landscape \beonux@landscapefalse

\DeclareOption{dusk}{\beonux@dusktrue}
\DeclareOption{porcelain}{\beonux@duskfalse}
\DeclareOption{portrait}{\beonux@landscapefalse}
\DeclareOption{landscape}{\beonux@landscapetrue}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax

\ifbeonux@landscape
  \LoadClass[10.5pt,a4paper,landscape]{article}
\else
  \LoadClass[10.5pt,a4paper]{article}
\fi

%% ── Core packages (print-safe Type 1 Helvetica + microtype, per Inclusio)
\PassOptionsToPackage{final}{graphicx}
\PassOptionsToPackage{final}{hyperref}

\RequirePackage{iftex}
\newcommand{\beonuxcoverface}{\bfseries}
\ifXeTeX
  \RequirePackage{fontspec}
  \setsansfont{BeonuxSans-Regular.ttf}[
    Path=../tex/fonts/, BoldFont=BeonuxSans-Bold.ttf,
    ItalicFont=BeonuxSans-Italic.ttf, BoldItalicFont=BeonuxSans-BoldItalic.ttf]
  \setmonofont{BeonuxSansMono-Regular.ttf}[Path=../tex/fonts/, BoldFont=BeonuxSansMono-Bold.ttf]
  \newfontface\beonuxheadline[Path=../tex/fonts/]{BeonuxSans-SemiBold.ttf}
  \renewcommand{\beonuxcoverface}{\beonuxheadline}
  % Beonux Sans draws these itself, so no TeX symbol font is embedded.
  \newcommand{\beonuxdot}{\symbol{"00B7}}
  \newcommand{\beonuxarrow}{\symbol{"2192}}
  \newcommand{\beonuxtimes}{\symbol{"00D7}}
  \newcommand{\beonuxbox}{\symbol{"25A1}}
  \newcommand{\beonuxboxdone}{\rlap{\symbol{"25A1}}\symbol{"00D7}}
  \newcommand{\beonuxbullet}{\symbol{"2022}}
\else
  \RequirePackage[T1]{fontenc}
  \RequirePackage[utf8]{inputenc}
  \RequirePackage{lmodern}
  \RequirePackage{helvet}
  \renewcommand{\sfdefault}{phv}
  \newcommand{\beonuxdot}{$\cdot$}
  \newcommand{\beonuxarrow}{$\rightarrow$}
  \newcommand{\beonuxtimes}{$\times$}
  \newcommand{\beonuxbox}{$\square$}
  \newcommand{\beonuxboxdone}{$\boxtimes$}
  \newcommand{\beonuxbullet}{\textbullet}
\fi
\renewcommand{\familydefault}{\sfdefault}

\ifXeTeX
  \PassOptionsToPackage{expansion=false}{microtype}
\else
  \PassOptionsToPackage{expansion=true}{microtype}
\fi
\RequirePackage[protrusion=true,verbose=silent,patch=none]{microtype}
\RequirePackage[table]{xcolor}
\RequirePackage{graphicx}
\RequirePackage{tikz}
\RequirePackage{geometry}
\RequirePackage{fancyhdr}
\RequirePackage{titlesec}
\RequirePackage{booktabs}
\RequirePackage{tabularx}
\RequirePackage{array}
\RequirePackage{enumitem}
\RequirePackage[skins,breakable]{tcolorbox}
\RequirePackage{hyperref}
\RequirePackage{parskip}
\RequirePackage{etoolbox}
\RequirePackage{amssymb}

%% ── Page geometry ───────────────────────────────────────────────────────
\ifbeonux@landscape
  \geometry{
    a4paper,
    landscape,
    top=22mm,
    bottom=22mm,
    left=24mm,
    right=24mm,
    footskip=11mm
  }
\else
  \geometry{
    a4paper,
    top=22mm,
    bottom=24mm,
    left=22mm,
    right=22mm,
    footskip=12mm
  }
\fi

\linespread{1.22}
\setlength{\parskip}{6pt}
\setlength{\parindent}{0pt}
% File and package names in code cannot be hyphenated, so let the words around them stretch.
\tolerance=2000
\setlength{\emergencystretch}{6em}
\raggedbottom

%% ── Canonical Beonux Dusk & Porcelain colour tokens ─────────────────────
\definecolor{beonuxDusk}{HTML}{0D0D18}
\definecolor{beonuxInk}{HTML}{14131A}
\definecolor{beonuxBody}{HTML}{222338}
\definecolor{beonuxSlate}{HTML}{5A5D72}
\definecolor{beonuxMuted}{HTML}{8E92A8}
\definecolor{beonuxHair}{HTML}{E2E4EE}
\definecolor{beonuxPorcelain}{HTML}{F7F6F2}
\definecolor{beonuxSurface}{HTML}{F3F4F8}
\definecolor{beonuxIndigo}{HTML}{4349C8}
\definecolor{beonuxPeriwinkle}{HTML}{9CA2FF}
\definecolor{beonuxRuleBg}{HTML}{EEF0FD}
\definecolor{beonuxRuleInk}{HTML}{353AB0}
\definecolor{beonuxWarnBg}{HTML}{FDF0ED}
\definecolor{beonuxWarnInk}{HTML}{B83B2E}
\definecolor{beonuxBadgeDark}{HTML}{4B5268}
\definecolor{beonuxCoverSub}{HTML}{CFD3E6}
\definecolor{beonuxCoverFoot}{HTML}{B8BDD6}

\color{beonuxBody}

%% ── Metadata storage & hyperref setup ───────────────────────────────────
\def\beonux@docTitle{Beonux OS Press Kit}
\def\beonux@docSubtitle{}
\def\beonux@docVersion{0.0.1}
\def\beonux@docDate{December 2026}
\def\beonux@docKicker{PRESS KIT}
\def\beonux@docBadge{PREVIEW}
\def\beonux@assetDir{assets}

\newcommand{\beonuxTitle}[1]{\def\beonux@docTitle{#1}}
\newcommand{\beonuxSubtitle}[1]{\def\beonux@docSubtitle{#1}}
\newcommand{\beonuxVersion}[1]{\def\beonux@docVersion{#1}}
\newcommand{\beonuxDate}[1]{\def\beonux@docDate{#1}}
\newcommand{\beonuxKicker}[1]{\def\beonux@docKicker{#1}}
\newcommand{\beonuxBadge}[1]{\def\beonux@docBadge{#1}}
\newcommand{\beonuxAssetDir}[1]{\def\beonux@assetDir{#1}}

\AtBeginDocument{%
  \hypersetup{
    colorlinks=true,
    linkcolor=beonuxIndigo,
    urlcolor=beonuxIndigo,
    citecolor=beonuxIndigo,
    pdfborder={0 0 0},
    pdftitle={\beonux@docTitle},
    pdfauthor={Sebastien Rousseau and Beonux Contributors},
    pdfsubject={Beonux OS \beonux@docVersion\ Press Kit},
    pdfkeywords={Beonux OS, Linux, Niri, Beonux Shell, CachyOS, EROFS, dm-verity, AppImage, Distrobox}
  }%
}

%% ── Quiet Beonux running footer (Build Workbook & Design Guidelines) ────
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0.4pt}
\renewcommand{\footrule}{\hbox to\headwidth{\color{beonuxHair}\leaders\hrule height \footrulewidth\hfill}}
\fancyfoot[L]{\fontsize{8}{10}\selectfont\color{beonuxSlate}beonux \beonux@docTitle\ \beonuxdot{} \beonux@docVersion}
\fancyfoot[R]{\fontsize{8}{10}\selectfont\color{beonuxSlate}\thepage}

%% ── Section & subsection typography ─────────────────────────────────────
\setcounter{secnumdepth}{0}
\titleformat{\section}
  {\fontsize{18}{22}\selectfont\bfseries\color{beonuxInk}}
  {}
  {0pt}
  {}
\titlespacing*{\section}{0pt}{16pt}{6pt}

\titleformat{\subsection}
  {\fontsize{12.5}{16}\selectfont\bfseries\color{beonuxInk}}
  {}
  {0pt}
  {}
\titlespacing*{\subsection}{0pt}{12pt}{4pt}

%% ── List spacing (explicit leftmargin for TeX Live 2026 compatibility) ──
\setlist{
  leftmargin=1.6em,
  itemsep=3pt,
  parsep=1pt,
  topsep=4pt
}
\setlist[itemize]{label=\textcolor{beonuxIndigo}{\beonuxbullet}}

%% ── Clean horizontal-rule tables (zero vertical rules) ──────────────────
\renewcommand{\arraystretch}{1.38}
\arrayrulecolor{beonuxHair}

%% ── Semantic inline macros (Inclusio contract) ──────────────────────────
\newcommand{\beonuxcode}[1]{%
  \texttt{\fontsize{9.2}{11}\selectfont\color{beonuxInk}#1}%
}
\newcommand{\beonuxkey}[1]{\textbf{\color{beonuxInk}#1}}
\newcommand{\beonuxpill}[2][beonuxBadgeDark]{%
  \tikz[baseline=(pill.base)]{%
    \node[
      fill=#1,
      text=white,
      rounded corners=6pt,
      inner xsep=6pt,
      inner ysep=2.2pt,
      font=\fontsize{7}{8}\selectfont\bfseries
    ] (pill) {#2};%
  }%
}
\newcommand{\beonuxsectiontag}[2]{%
  \par\vspace{6pt}%
  {\fontsize{7.5}{9}\selectfont\bfseries\color{beonuxSlate}\MakeUppercase{#1}}\hspace{6pt}\beonuxpill{#2}%
  \par\vspace{-2pt}%
}
\newcommand{\beonuxswatch}[3]{%
  \tikz[baseline=(s.base)]{%
    \node[fill=#1, draw=beonuxHair, rounded corners=3pt, minimum width=12pt, minimum height=9pt, inner sep=0pt] (s) {};%
  }\hspace{5pt}\textbf{\color{beonuxInk}#2}\ (\beonuxcode{#3})%
}

%% ── Callout cards (Build Workbook p. 4: RULE & IMPORTANT) ───────────────
\newtcolorbox{beonuxrule}[1][NOTE]{
  enhanced,
  breakable,
  colback=beonuxRuleBg,
  colframe=beonuxRuleBg,
  arc=6pt,
  boxrule=0pt,
  left=12pt,
  right=12pt,
  top=9pt,
  bottom=9pt,
  before skip=10pt,
  after skip=10pt,
  fontupper=\fontsize{9.5}{13.5}\selectfont\color{beonuxBody},
  before upper={{\fontsize{8}{10}\selectfont\bfseries\color{beonuxRuleInk}#1}\par\vspace{3pt}}
}

\newtcolorbox{beonuximportant}[1][IMPORTANT]{
  enhanced,
  breakable,
  colback=beonuxWarnBg,
  colframe=beonuxWarnBg,
  arc=6pt,
  boxrule=0pt,
  left=12pt,
  right=12pt,
  top=9pt,
  bottom=9pt,
  before skip=10pt,
  after skip=10pt,
  fontupper=\fontsize{9.5}{13.5}\selectfont\color{beonuxBody},
  before upper={{\fontsize{8}{10}\selectfont\bfseries\color{beonuxWarnInk}#1}\par\vspace{3pt}}
}

\newtcolorbox{beonuxcodeblock}{
  enhanced,
  breakable,
  colback=beonuxSurface,
  colframe=beonuxHair,
  arc=5pt,
  boxrule=0.5pt,
  left=10pt,
  right=10pt,
  top=8pt,
  bottom=8pt,
  before skip=8pt,
  after skip=8pt,
  fontupper=\ttfamily\fontsize{8.8}{12.5}\selectfont\color{beonuxInk}
}

%% ── Cover page (Dusk full-bleed fold OR Porcelain clean white) ──────────
\newcommand{\makebeonuxcover}{%
  \thispagestyle{empty}%
  \ifbeonux@dusk
    % Full-bleed Dusk fold wallpaper cover (Beonux Build Workbook style)
    \begin{tikzpicture}[remember picture, overlay]
      \node[anchor=center, inner sep=0pt] at (current page.center) {%
        \includegraphics[width=\paperwidth, height=\paperheight]{\beonux@assetDir/wallpaper-dark.jpg}%
      };
      % Subtle dark legibility veil over left/lower area
      \fill[beonuxDusk, fill opacity=0.22] (current page.south west) rectangle (current page.north east);
      % Top-left canonical plain white b mark (no circle)
      \node[anchor=north west, inner sep=0pt] at ([xshift=22mm, yshift=-20mm]current page.north west) {%
        \includegraphics[height=14mm]{\beonux@assetDir/beonux-symbol-white.png}%
      };
      % Bottom hairline + wordmark & version metadata
      \draw[white, draw opacity=0.25, line width=0.5pt]
        ([xshift=22mm, yshift=25mm]current page.south west) -- ([xshift=-22mm, yshift=25mm]current page.south east);
      \node[anchor=south west, inner sep=0pt, text=white, font=\fontsize{12}{14}\selectfont\bfseries]
        at ([xshift=22mm, yshift=16mm]current page.south west) {beonux};
      \node[anchor=south east, inner sep=0pt, text=beonuxCoverFoot, font=\fontsize{8.5}{10}\selectfont]
        at ([xshift=-22mm, yshift=16.5mm]current page.south east)
        {Version \beonux@docVersion\ \beonuxdot{} \beonux@docDate\ \beonuxdot{} Beonux Press Kit};
    \end{tikzpicture}%
    \null\par\vspace*{0.27\textheight}%
    {\fontsize{9}{11}\selectfont\bfseries\color{beonuxPeriwinkle}\MakeUppercase{\beonux@docKicker}\hspace{8pt}\beonuxpill[beonuxIndigo]{\beonux@docBadge}\par}
    \vspace{10pt}
    {\fontsize{38}{43}\selectfont\beonuxcoverface\color{white}\raggedright\beonux@docTitle\par}
    \vspace{12pt}
    {\fontsize{13.5}{19}\selectfont\color{beonuxCoverSub}\raggedright\beonux@docSubtitle\par}
  \else
    % Porcelain pure white cover (Beonux Design Guidelines style)
    \begin{tikzpicture}[remember picture, overlay]
      \node[anchor=north west, inner sep=0pt] at ([xshift=22mm, yshift=-20mm]current page.north west) {%
        \includegraphics[height=14mm]{\beonux@assetDir/beonux-symbol-black.png}%
      };
      \draw[beonuxHair, line width=0.6pt]
        ([xshift=22mm, yshift=25mm]current page.south west) -- ([xshift=-22mm, yshift=25mm]current page.south east);
      \node[anchor=south west, inner sep=0pt, text=beonuxInk, font=\fontsize{12}{14}\selectfont\bfseries]
        at ([xshift=22mm, yshift=16mm]current page.south west) {beonux};
      \node[anchor=south east, inner sep=0pt, text=beonuxSlate, font=\fontsize{8.5}{10}\selectfont]
        at ([xshift=-22mm, yshift=16.5mm]current page.south east)
        {Version \beonux@docVersion\ \beonuxdot{} \beonux@docDate\ \beonuxdot{} Beonux Press Kit};
    \end{tikzpicture}%
    \null\par\vspace*{0.29\textheight}%
    {\fontsize{9}{11}\selectfont\bfseries\color{beonuxIndigo}\MakeUppercase{\beonux@docKicker}\hspace{8pt}\beonuxpill[beonuxBadgeDark]{\beonux@docBadge}\par}
    \vspace{10pt}
    {\fontsize{38}{43}\selectfont\beonuxcoverface\color{beonuxInk}\raggedright\beonux@docTitle\par}
    \vspace{12pt}
    {\fontsize{13.5}{19}\selectfont\color{beonuxSlate}\raggedright\beonux@docSubtitle\par}
  \fi
  \clearpage
}

%% ── Slide helper for widescreen landscape Briefing Deck ─────────────────
\newcommand{\beonuxslide}[3]{%
  \clearpage
  \beonuxsectiontag{#1}{#2}
  \section*{#3}
  \vspace{4pt}
}

\endinput
