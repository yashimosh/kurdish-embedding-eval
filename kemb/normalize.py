"""Sorani (Central Kurdish, Arabic script) spelling variants.

The same Sorani word is typed in more than one way on the web. Standard Unicode Kurdish uses its own
letters (U+06D5 ae, U+06CC yeh, U+06A9 kaf). Text typed on an Arabic keyboard, or converted from old
fonts, uses Arabic letters instead. How common each variant is in real web text is measured by
tools/spelling_in_corpus.py (numbers in results/spelling_in_corpus.json).

  to_standard(text)   fold the variants that a table can fold into standard Unicode Kurdish
  VARIANTS            rewrites of standard text, one per variant, to test how a model copes

Every table line is one well-known substitution. Edit them by hand.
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

KAF = [("ک", "ك")]                 # keheh -> Arabic kaf
YEH = [("ی", "ي")]                 # yeh   -> Arabic yeh
HEH_ZWNJ = [("ە", "ه" + ZWNJ)]     # ae    -> heh + ZWNJ (can be folded back)
HEH = [("ە", "ه")]                 # ae    -> bare heh   (cannot be folded back by a table:
                                             #          the same letter also writes the consonant h)


def _apply(text, table):
    for a, b in table:
        text = text.replace(a, b)
    return text


def to_standard(text):
    text = _apply(text, STANDARD)
    return re.sub(ZWNJ + r"(?=\s|$)", "", text)      # a non-joiner before a space does nothing


def _variant(*tables):
    def fn(text):
        text = to_standard(text)
        for t in tables:
            text = _apply(text, t)
        return text
    return fn


to_legacy = _variant(HEH_ZWNJ, YEH, KAF)

# name -> function. "std" and "legacy" must stay first and second (the embed step relies on the order).
VARIANTS = {
    "std": to_standard,
    "legacy": to_legacy,              # all three letters, with the non-joiner kept
    "kaf": _variant(KAF),
    "yeh": _variant(YEH),
    "heh_zwnj": _variant(HEH_ZWNJ),
    "heh": _variant(HEH),
}
