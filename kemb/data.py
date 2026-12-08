"""FLORES-200 loading and the fixed language set of this benchmark."""
import os

# code -> (short key used in tables, English name, role)
LANGS = {
    "ckb_Arab": ("ckb", "Sorani (Central Kurdish)", "kurdish"),
    "kmr_Latn": ("kmr", "Kurmanji (Northern Kurdish)", "kurdish"),
    "eng_Latn": ("eng", "English", "reference"),
    "pes_Arab": ("pes", "Persian", "reference"),
    "arb_Arab": ("arb", "Arabic", "reference"),
    "tur_Latn": ("tur", "Turkish", "reference"),
    "urd_Arab": ("urd", "Urdu", "control"),
    "pbt_Arab": ("pbt", "Pashto", "control"),
    "uig_Arab": ("uig", "Uyghur", "control"),
    "azb_Arab": ("azb", "South Azerbaijani", "control"),
    "azj_Latn": ("azj", "North Azerbaijani", "control"),
}
KEY = {code: v[0] for code, v in LANGS.items()}
CODE = {v[0]: code for code, v in LANGS.items()}
NAME = {v[0]: v[1] for v in LANGS.values()}
REFERENCE = [v[0] for v in LANGS.values() if v[2] == "reference"]
CONTROL = [v[0] for v in LANGS.values() if v[2] == "control"]
SPLITS = {"dev": 997, "devtest": 1012}


def load(root, key, split):
    """One sentence per line. root is the unpacked flores200_dataset folder."""
    code = CODE[key]
    path = os.path.join(os.path.expanduser(root), split, f"{code}.{split}")
    with open(path, encoding="utf-8") as f:
        lines = [x.rstrip("\n").strip() for x in f]
    assert len(lines) == SPLITS[split], (path, len(lines))
    return lines


def groups():
    """Named sets of language pairs. Every pair is (a, b) with a fixed order."""
    ref = REFERENCE
    g = {"reference": [(a, b) for i, a in enumerate(ref) for b in ref[i + 1:]],
         "sorani": [("ckb", r) for r in ref],
         "kurmanji": [("kmr", r) for r in ref],
         "sorani_kurmanji": [("ckb", "kmr")]}
    for c in CONTROL:
        g[c] = [(c, r) for r in ref]
    return g


def all_pairs():
    seen, out = set(), []
    for pairs in groups().values():
        for p in pairs:
            if p not in seen:
                seen.add(p)
                out.append(p)
    return out
