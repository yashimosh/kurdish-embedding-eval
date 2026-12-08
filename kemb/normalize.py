"""Sorani (Central Kurdish, Arabic script) spelling variants.

The same Sorani word is typed in more than one way on the web. Standard Unicode Kurdish uses its own
letters (U+06D5 ae, U+06CC yeh, U+06A9 kaf). Text typed on an Arabic keyboard, or converted from old
fonts, uses the Arabic letters instead, and writes the vowel "e" as Arabic heh plus a zero-width
non-joiner. A reader sees the same word; a model sees different characters.

  to_standard(text)  fold the common variants into standard Unicode Kurdish
  to_legacy(text)    rewrite standard text the Arabic-keyboard way (to test how a model copes)

Both tables are short on purpose: every line is one well-known substitution. Edit them by hand.
"""
import re

ZWNJ = "‌"

STANDARD = [
    ("ه" + ZWNJ, "ە"),   # heh + ZWNJ      -> ae
    ("ة", "ە"),          # teh marbuta     -> ae
    ("ي", "ی"),          # Arabic yeh      -> Farsi/Kurdish yeh
    ("ى", "ی"),          # alef maksura    -> yeh
    ("ك", "ک"),          # Arabic kaf      -> keheh
    ("ھ", "ه"),          # heh doachashmee -> heh
    ("ـ", ""),                # tatweel (stretching line) removed
]

LEGACY = [
    ("ە", "ه" + ZWNJ),   # ae    -> heh + ZWNJ
    ("ی", "ي"),          # yeh   -> Arabic yeh
    ("ک", "ك"),          # keheh -> Arabic kaf
]


def _apply(text, table):
    for a, b in table:
        text = text.replace(a, b)
    return text


def to_standard(text):
    text = _apply(text, STANDARD)
    return re.sub(ZWNJ + r"(?=\s|$)", "", text)      # a non-joiner before a space does nothing


def to_legacy(text):
    # The non-joiner is kept at the end of a word, as converted old-font text has it. Text that drops
    # it there cannot be folded back without a dictionary (final heh could be "h" or "e"); not tested here.
    return _apply(to_standard(text), LEGACY)


VARIANTS = {"std": to_standard, "legacy": to_legacy}
