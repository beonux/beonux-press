# SPDX-License-Identifier: MIT
"""Reading ease: Flesch for English, Kandel and Moles for French."""

from __future__ import annotations

import re

EN_VOWELS = "aeiouy"
FR_VOWELS = "aeiouyàâäéèêëîïôöùûüœæ"

EN_PASSIVE_RE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being)\s+(?:[a-z]+ly\s+)?(?:[a-z]{3,}(?:ed|en)|built|made|kept|set|put|run|sent|done|seen|shown|written|given|taken|found|stored|used|served|loaded|mounted|verified|installed|configured)\b",
    re.I,
)
FR_PASSIVE_RE = re.compile(
    r"\b(?:est|sont|était|étaient|sera|seront|soit|soient|été)\s+(?:[a-zàâäéèêëîïôöùûüœæç]{3,}(?:é|ée|és|ées|it|ite|its|ites|is|ise|ises|u|ue|us|ues))\b",
    re.I,
)


def count_syllables_en(word: str) -> int:
    """The syllables of an English word, counted by its groups of vowels."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


def count_syllables_fr(word: str) -> int:
    """The syllables of a French word, without the endings that nobody hears."""
    w = re.sub(r"[^a-zàâäéèêëîïôöùûüœæ]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    # Mute trailing -e / -es / -ent (rough French orthographic rule)
    if len(w) > 4 and w.endswith("ent"):
        w = w[:-3]
    elif len(w) > 3 and w.endswith("es"):
        w = w[:-2]
    elif len(w) > 2 and w.endswith("e"):
        w = w[:-1]
    groups = re.findall(f"[{FR_VOWELS}]+", w)
    return max(1, len(groups))


def split_sentences(text: str) -> list[str]:
    """The sentences of a text. A point inside a number or a name ends none."""
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    # Protect common decimals/versions like 0.0.1 or 3.0 or 127.0.0.1
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", clean)
    protected = re.sub(r"([a-z])\.([a-z])", r"\1<DOT>\2", protected, flags=re.I)
    parts = re.split(r"(?<=[.!?])\s+", protected)
    out = []
    for p in parts:
        s = p.replace("<DOT>", ".").strip()
        if re.search(r"[A-Za-zÀ-ÿ0-9]", s):
            out.append(s)
    return out


def extract_words(text: str) -> list[str]:
    """The words of a sentence. A name with a slash or a point is more than one."""
    return re.findall(r"[A-Za-zÀ-ÿ0-9]+(?:[-'’][A-Za-zÀ-ÿ0-9]+)*", text)


def reading_ease(sentences: list[str], lang: str) -> tuple[float, float, int, float]:
    """The reading ease, the middle and the longest length of a sentence, and the share of passive ones."""
    words: list[str] = []
    max_len = 0
    passive_sents = 0
    passive_re = FR_PASSIVE_RE if lang == "fr" else EN_PASSIVE_RE

    for s in sentences:
        ws = extract_words(s)
        if not ws:
            continue
        words.extend(ws)
        if len(ws) > max_len:
            max_len = len(ws)
        if passive_re.search(s):
            passive_sents += 1

    if not sentences or not words:
        return 100.0, 0.0, 0, 0.0

    asl = len(words) / len(sentences)
    syll_fn = count_syllables_fr if lang == "fr" else count_syllables_en
    total_syll = sum(syll_fn(w) for w in words)
    asw = total_syll / len(words)

    if lang == "fr":
        # Kandel & Moles French Reading Ease
        score = 207.0 - 1.015 * asl - 73.6 * asw
    else:
        # Flesch Reading Ease (English)
        score = 206.835 - 1.015 * asl - 84.6 * asw

    passive_ratio = (passive_sents / len(sentences)) * 100.0
    return round(score, 1), round(asl, 1), max_len, round(passive_ratio, 1)
