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
    ItalicFont=BeonuxSans-Italic.ttf, BoldItalicFont=BeonuxSans-BoldItalic.ttf,
    Contextuals=AlternateOff] % the hyphen it puts between capitals is lost when the text is copied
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
% A4 in the golden ratio. Portrait: a text block of 155 by 250.8 mm, with 17.6 mm above and 28.6 mm below.
% Landscape: the words take 94.3 mm and the picture 152.7 mm of the 247 mm between the margins.
\ifbeonux@landscape
  \geometry{a4paper, landscape, top=18mm, bottom=24mm, left=20mm, right=20mm, footskip=11mm}
\else
  \geometry{a4paper, top=17.6mm, bottom=28.6mm, left=27.5mm, right=27.5mm, footskip=12mm}
\fi
\newlength{\beonuxfullwidth}
\ifbeonux@landscape\setlength{\beonuxfullwidth}{257mm}\else\setlength{\beonuxfullwidth}{155mm}\fi

\linespread{1.22}
\setlength{\parskip}{6pt}
\setlength{\parindent}{0pt}
% File and package names in code cannot be hyphenated, so let the words around them stretch.
\tolerance=2000
\setlength{\emergencystretch}{6em}
\raggedright
\raggedbottom
\widowpenalty=10000
\clubpenalty=10000

%% ── Canonical Beonux Dusk & Porcelain colour tokens ─────────────────────
\definecolor{beonuxDusk}{HTML}{0D0D18}
\definecolor{beonuxInk}{HTML}{14131A}
\definecolor{beonuxPaper}{HTML}{FBF8F3}
\definecolor{beonuxBody}{HTML}{222338}
\definecolor{beonuxSlate}{HTML}{4A4D60}
\definecolor{beonuxHair}{HTML}{E2E4EE}
\definecolor{beonuxPorcelain}{HTML}{F2ECE3}
\definecolor{beonuxSurface}{HTML}{F3F4F8}
\definecolor{beonuxIndigo}{HTML}{393D8F}
\definecolor{beonuxPeriwinkle}{HTML}{ACB2FF}
\definecolor{beonuxRuleBg}{HTML}{EEF0FD}
\definecolor{beonuxRuleInk}{HTML}{353AB0}
\definecolor{beonuxWarnBg}{HTML}{FDF0ED}
\definecolor{beonuxWarnInk}{HTML}{961F17}
\definecolor{beonuxBadgeDark}{HTML}{4B5268}
\definecolor{beonuxCoverSub}{HTML}{CFD3E6}
\definecolor{beonuxCoverFoot}{HTML}{B8BDD6}

\color{beonuxBody}

%% ── Metadata storage & hyperref setup ───────────────────────────────────
\def\beonux@docTitle{Beonux OS Press Kit}
\def\beonux@docSubtitle{}
\def\beonux@docVersion{0.0.1}
\def\beonux@docDate{}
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
    pdfkeywords={Beonux OS, Linux, scrolling windows, Beonux Shell, CachyOS, EROFS, dm-verity, AppImage, Distrobox}
  }%
}

%% ── Quiet Beonux running footer (Build Workbook & Design Guidelines) ────
\pagestyle{fancy}
\setlength{\headwidth}{\beonuxfullwidth}
\fancyhfoffset[R]{\dimexpr\beonuxfullwidth-\textwidth\relax}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0.4pt}
\renewcommand{\footrule}{\hbox to\headwidth{\color{beonuxHair}\leaders\hrule height \footrulewidth\hfill}}
\fancyfoot[L]{\fontsize{8}{10}\selectfont\color{beonuxSlate}media.beonux.com}
\fancyfoot[R]{\fontsize{8}{10}\selectfont\color{beonuxSlate}\thepage}

%% ── Section & subsection typography ─────────────────────────────────────
\setcounter{secnumdepth}{0}
\titleformat{\section}
  {\fontsize{16.2}{19.4}\selectfont\bfseries\color{beonuxInk}}
  {}
  {0pt}
  {}
\titlespacing*{\section}{0pt}{16.2pt}{4pt}

\titleformat{\subsection}
  {\fontsize{10.5}{14}\selectfont\bfseries\color{beonuxInk}}
  {}
  {0pt}
  {}
\titlespacing*{\subsection}{0pt}{10pt}{2pt}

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
% A colour chip before the name of a colour in a table.
%% The middle of the sample stands at half the height of a capital letter.
\newcommand{\beonuxswatch}[1]{%
  \tikz[baseline={([yshift=-0.36em]s.center)}]{%
    \node[fill=#1, draw=beonuxHair, rounded corners=3pt, minimum width=12pt, minimum height=9pt, inner sep=0pt] (s) {};%
  }\hspace{5pt}%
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
  fontupper=\fontsize{9.5}{13.5}\selectfont\color{beonuxBody}\raggedright,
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
  fontupper=\fontsize{9.5}{13.5}\selectfont\color{beonuxBody}\raggedright,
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

%% ── Opening: a full cover for slides, a title band for documents ────────
% A document of one or two pages does not spend a sheet on its cover. The band takes 70.1 mm,
% the height of the sheet divided three times by the golden ratio.
\def\beonux@bandtop{-29mm}
% A document that must stay on one sheet has smaller section titles, and room for a title of two lines.
\newcommand{\beonuxonesheet}{%
  \def\beonux@bandtop{-24.5mm}%
  \titleformat{\section}{\fontsize{12}{15}\selectfont\bfseries\color{beonuxInk}}{}{0pt}{}%
  \titlespacing*{\section}{0pt}{10pt}{2pt}%
}
\newcommand{\beonux@band}{%
  \begin{tikzpicture}[remember picture, overlay]
    \ifbeonux@dusk
      \begin{scope}
        \clip (current page.north west) rectangle ([yshift=-70.1mm]current page.north east);
        \node[anchor=north, inner sep=0pt] at (current page.north) {%
          \includegraphics[width=1.4\paperwidth]{\beonux@assetDir/cover-peak.jpg}};
        \fill[beonuxDusk, fill opacity=0.45] (current page.north west) rectangle ([yshift=-70.1mm]current page.north east);
      \end{scope}
      \node[anchor=north west, inner sep=0pt] at ([xshift=27.5mm, yshift=-12mm]current page.north west) {%
        \includegraphics[height=8mm]{\beonux@assetDir/beonux-symbol-white.png}};
      \node[anchor=north east, inner sep=0pt, text=beonuxCoverFoot, font=\fontsize{8}{10}\selectfont]
        at ([xshift=-27.5mm, yshift=-14.5mm]current page.north east) {Version \beonux@docVersion\ifx\beonux@docDate\@empty\else\ \beonuxdot{} \beonux@docDate\fi};
    \else
      \draw[beonuxHair, line width=0.6pt] ([xshift=27.5mm, yshift=-70.1mm]current page.north west) -- ([xshift=-27.5mm, yshift=-70.1mm]current page.north east);
      \node[anchor=north west, inner sep=0pt] at ([xshift=27.5mm, yshift=-12mm]current page.north west) {%
        \includegraphics[height=8mm]{\beonux@assetDir/beonux-symbol-black.png}};
      \node[anchor=north east, inner sep=0pt, text=beonuxSlate, font=\fontsize{8}{10}\selectfont]
        at ([xshift=-27.5mm, yshift=-14.5mm]current page.north east) {Version \beonux@docVersion\ifx\beonux@docDate\@empty\else\ \beonuxdot{} \beonux@docDate\fi};
    \fi
    \node[anchor=north west, inner sep=0pt, text width=155mm, align=left] at ([xshift=27.5mm, yshift=\beonux@bandtop]current page.north west) {%
      \ifbeonux@dusk\color{beonuxPeriwinkle}\else\color{beonuxIndigo}\fi
      {\fontsize{8}{10}\selectfont\bfseries\MakeUppercase{\beonux@docKicker}\hspace{6pt}%
        \ifx\beonux@docBadge\@empty\else\ifbeonux@dusk\beonuxpill[beonuxIndigo]{\beonux@docBadge}\else\beonuxpill{\beonux@docBadge}\fi\fi\par}
      \vspace{6.2pt}
      {\fontsize{26.2}{30}\selectfont\beonuxcoverface\ifbeonux@dusk\color{white}\else\color{beonuxInk}\fi\beonux@docTitle\par}
      \vspace{6.2pt}
      {\fontsize{10}{15}\selectfont\ifbeonux@dusk\color{beonuxCoverSub}\else\color{beonuxSlate}\fi\beonux@docSubtitle\par}};
  \end{tikzpicture}%
  \null\par\vspace*{52.5mm}%
}
\newcommand{\beonux@cover}{%
  \thispagestyle{empty}%
    % The wallpaper Peak on the whole page, in its own proportions: the words stand on the dark sky
    \begin{tikzpicture}[remember picture, overlay]
      \clip (current page.south west) rectangle (current page.north east);
      \node[anchor=north, inner sep=0pt] at (current page.north) {%
        \includegraphics[height=1.236\paperheight]{\beonux@assetDir/cover-peak.jpg}%
      };
      % Subtle dark legibility veil over left/lower area
      \fill[beonuxDusk, fill opacity=0.26] (current page.south west) rectangle (current page.north east);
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
        {Version \beonux@docVersion\ifx\beonux@docDate\@empty\else\ \beonuxdot{} \beonux@docDate\fi\ \beonuxdot{} Beonux Press};
    \end{tikzpicture}%
    \null\par\vspace*{0.27\textheight}%
    {\fontsize{9}{11}\selectfont\bfseries\color{white}\MakeUppercase{\beonux@docKicker}\hspace{8pt}\beonuxpill[beonuxIndigo]{\beonux@docBadge}\par}
    \vspace{10pt}
    {\fontsize{38}{43}\selectfont\beonuxcoverface\color{white}\raggedright\beonux@docTitle\par}
    \vspace{12pt}
    {\fontsize{13.5}{19}\selectfont\color{white}\raggedright\beonux@docSubtitle\par}
  \clearpage
}
\newcommand{\makebeonuxcover}{\ifbeonux@landscape\beonux@cover\else\beonux@band\fi}

%% ── Slides: large words on the left, a picture on the right ─────────────
\newcommand{\beonuxslide}[1]{%
  \clearpage\centering
  {\fontsize{30}{36}\selectfont\beonuxcoverface\color{beonuxInk}#1\par}
  \vspace{2pt}
  \fontsize{14}{20}\selectfont\leftskip=18mm plus 1fil\rightskip=18mm plus 1fil\hyphenpenalty=10000
}
% One picture for each slide, 200 by 125 mm, as large as the page lets it be below two lines of words.
\newcommand{\beonuxslidepicture}[1]{%
  \begin{tikzpicture}[remember picture, overlay]
    \begin{scope}
      \clip[rounded corners=6pt] ([xshift=-100mm, yshift=27mm]current page.south) rectangle ++(200mm,125mm);
      \fill[beonuxPaper] ([xshift=-100mm, yshift=27mm]current page.south) rectangle ++(200mm,125mm);
      \node[anchor=center, inner sep=0pt] at ([yshift=89.5mm]current page.south)
        {\includegraphics[width=200.2mm]{#1}};
    \end{scope}
  \end{tikzpicture}\ignorespaces
}

\endinput
