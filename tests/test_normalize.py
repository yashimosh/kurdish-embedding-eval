from kemb.normalize import to_legacy, to_standard, ZWNJ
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
