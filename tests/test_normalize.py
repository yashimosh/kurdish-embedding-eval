from kemb.normalize import VARIANTS, to_legacy, to_standard, ZWNJ
from kemb import data


def test_standard_folds_arabic_letters():
    assert to_standard("كوردي") == "کوردی"      # kaf, yeh
    assert to_standard("نامه" + ZWNJ + "یەک") == "نامەیەک"
    assert to_standard("کــورد") == "کورد"    # tatweel


def test_round_trip():
    s = "ئەم کتێبە زۆر باشە هەیە"
    leg = to_legacy(s)
    assert leg != s and "ە" not in leg and "ی" not in leg and "ک" not in leg
    assert to_standard(leg) == s
    assert to_standard(s) == s


def test_pairs_and_groups():
    g = data.groups()
    assert len(g["reference"]) == 6 and len(g["sorani"]) == 4
    assert ("ckb", "kmr") in data.all_pairs()
    assert len(data.all_pairs()) == len(set(data.all_pairs())) == 6 + 4 + 4 + 1 + 5 * 4


def test_single_letter_variants():
    s = "\u06a9\u062a\u06ce\u0628\u06d5\u06a9\u06d5\u06cc \u0647\u06d5\u06cc\u06d5"
    assert list(VARIANTS)[:2] == ["std", "legacy"]
    assert VARIANTS["kaf"](s).count("\u0643") == 2 and "\u06a9" not in VARIANTS["kaf"](s)
    assert VARIANTS["yeh"](s).count("\u064a") == 2
    for v in ("kaf", "yeh", "heh_zwnj", "legacy"):
        assert to_standard(VARIANTS[v](s)) == s          # these can be folded back by the table
    assert "\u06d5" not in VARIANTS["heh"](s)
    assert to_standard(VARIANTS["heh"](s)) != s          # bare heh cannot
