"""Build results/LEADERBOARD.md, results/leaderboard.csv and the figures from every results/<model>/summary.json.
Nothing here is typed by hand: run `kemb report` after adding a model."""
import csv
import glob
import json
import os

from . import data

SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
C_REF, C_CKB, C_KMR = "#2a78d6", "#eb6834", "#1baf7a"


def load(results):
    out = []
    for path in sorted(glob.glob(os.path.join(results, "*", "summary.json"))):
        with open(path) as f:
            s = json.load(f)
        s["name"] = os.path.basename(os.path.dirname(path))
        out.append(s)
    out.sort(key=lambda s: -s["groups"]["cosine"]["sorani"]["acc1"])
    return out


def pct(e, k):
    return f"{100 * e[k]:.1f} ({100 * e[k + '_lo']:.1f} to {100 * e[k + '_hi']:.1f})"


def two(e, a, b):
    return f"{100 * e[a]:.1f} / {100 * e[b]:.1f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] + ["---:"] * (len(head) - 1)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def name(s):
    return f"[{s['name']}](https://huggingface.co/{s['model']['id']})"


def build(results="results"):
    S = load(results)
    if not S:
        raise SystemExit(f"no results in {results}/")
    cos = lambda s: s["groups"]["cosine"]
    mar = lambda s: s["groups"]["margin"]
    md = ["# Leaderboard", "",
          "Built by `kemb report` from the files in this folder. Do not edit by hand.", "",
          "All numbers: FLORES-200 **devtest** (1,012 sentences per language), both search directions averaged. "
          "Lines (thresholds) are set on the **dev** split. In brackets: 95% bootstrap interval over sentences. "
          "Method: [`docs/METHOD.md`](../docs/METHOD.md).", "",
          "Reference languages: English, Persian, Arabic, Turkish. \"Sorani\" means Sorani paired with each of "
          "the four reference languages, averaged; the same for Kurmanji and for the control languages.", "",
          "## 1. Does the right translation rank first?", "",
          "Accuracy@1 in %, cosine similarity. Sorted by the Sorani column.", "",
          table(["Model", "Size (M)", "Reference", "Sorani", "Kurmanji", "Sorani to Kurmanji"],
                [[name(s), s["model"].get("params_m", ""), pct(cos(s)["reference"], "acc1"),
                  pct(cos(s)["sorani"], "acc1"), pct(cos(s)["kurmanji"], "acc1"),
                  pct(cos(s)["sorani_kurmanji"], "acc1")] for s in S]), "",
          "With margin scoring (ratio margin, k = 4) instead of plain cosine:", "",
          table(["Model", "Reference", "Sorani", "Kurmanji", "Sorani to Kurmanji"],
                [[name(s), pct(mar(s)["reference"], "acc1"), pct(mar(s)["sorani"], "acc1"),
                  pct(mar(s)["kurmanji"], "acc1"), pct(mar(s)["sorani_kurmanji"], "acc1")] for s in S]), "",
          "![Accuracy by model](figures/accuracy.svg)", "",
          "## 2. Is it Kurdish, or any low-resource language?", "",
          "Accuracy@1 in %, cosine, each control language paired with the four reference languages.", "",
          table(["Model", "Sorani", "Kurmanji"] + [data.NAME[c] for c in data.CONTROL],
                [[name(s), f"{100 * cos(s)['sorani']['acc1']:.1f}", f"{100 * cos(s)['kurmanji']['acc1']:.1f}"]
                 + [f"{100 * cos(s)[c]['acc1']:.1f}" for c in data.CONTROL] for s in S]), "",
          "## 3. One line for all languages", "",
          "A system links two texts when their score is at or above a line. Here the line is set once per model, "
          "where the reference languages have equal errors on dev. Each cell: **missed % / false %**. "
          "Missed = real translations under the line. False = sentences with a wrong sentence at or above the line.", "",
          "Plain cosine:", "",
          table(["Model", "Line", "Reference", "Sorani", "Kurmanji", "Sorani to Kurmanji"],
                [[name(s), f"{s['global_threshold']['cosine']:.3f}"]
                 + [two(cos(s)[g], "miss_global", "false_global")
                    for g in ("reference", "sorani", "kurmanji", "sorani_kurmanji")] for s in S]), "",
          "Margin score:", "",
          table(["Model", "Line", "Reference", "Sorani", "Kurmanji", "Sorani to Kurmanji"],
                [[name(s), f"{s['global_threshold']['margin']:.3f}"]
                 + [two(mar(s)[g], "miss_global", "false_global")
                    for g in ("reference", "sorani", "kurmanji", "sorani_kurmanji")] for s in S]), "",
          "## 4. A line of its own for each language pair", "",
          "The line is set per language pair on dev (equal errors), then measured on devtest. "
          "Each cell: **missed % / false %**. This is the best a per-language line can do.", "",
          table(["Model", "Sorani, cosine", "Sorani, margin", "Kurmanji, cosine", "Kurmanji, margin"],
                [[name(s), two(cos(s)["sorani"], "miss_pair", "false_pair"),
                  two(mar(s)["sorani"], "miss_pair", "false_pair"),
                  two(cos(s)["kurmanji"], "miss_pair", "false_pair"),
                  two(mar(s)["kurmanji"], "miss_pair", "false_pair")] for s in S]), "",
          "## 5. Sorani spelling", "",
          "The same Sorani sentences typed three ways: as in FLORES, folded to standard Unicode Kurdish, and "
          "Arabic-keyboard style (Arabic yeh and kaf, heh + non-joiner for the vowel e). Accuracy@1 in %, cosine, "
          "Sorani against English, Persian, Arabic, Turkish and Kurmanji. Last column: median cosine between the "
          "standard and the Arabic-keyboard spelling of one and the same sentence (1.0 = the model sees no difference).", "",
          table(["Model", "As in FLORES", "Standard", "Arabic keyboard", "Drop (points)", "Same sentence, cosine"],
                [[name(s), pct(s["spelling"]["accuracy"]["raw"], "acc1"),
                  f"{100 * s['spelling']['accuracy']['std']['acc1']:.1f}",
                  pct(s["spelling"]["accuracy"]["legacy"], "acc1"),
                  f"{100 * (s['spelling']['accuracy']['std']['acc1'] - s['spelling']['accuracy']['legacy']['acc1']):.1f}",
                  f"{s['spelling']['same_sentence']['cosine_median']:.3f}"] for s in S]), "",
          "![Spelling](figures/spelling.svg)", "",
          "## 6. How the tokenizer cuts each language", "",
          "Characters per token on devtest (higher = the tokenizer knows longer pieces of the language).", "",
          table(["Model", "English", "Persian", "Arabic", "Turkish", "Kurmanji", "Sorani", "Sorani, Arabic keyboard"],
                [[name(s)] + [tok(s, k) for k in ("eng", "pes", "arb", "tur", "kmr", "ckb", "ckb.legacy")] for s in S]), ""]
    with open(os.path.join(results, "LEADERBOARD.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    with open(os.path.join(results, "leaderboard.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "hf_id", "params_m", "scoring", "group", "acc1", "acc1_lo", "acc1_hi", "acc5",
                    "miss_global", "false_global", "miss_pair", "false_pair", "eer", "auroc", "global_threshold"])
        for s in S:
            for sc in ("cosine", "margin"):
                for g, e in s["groups"][sc].items():
                    w.writerow([s["name"], s["model"]["id"], s["model"].get("params_m", ""), sc, g]
                               + [round(e[k], 6) for k in ("acc1", "acc1_lo", "acc1_hi", "acc5", "miss_global",
                                                           "false_global", "miss_pair", "false_pair", "eer", "auroc")]
                               + [round(s["global_threshold"][sc], 6)])
    figures(S, os.path.join(results, "figures"))
    print(f"{len(S)} models -> {results}/LEADERBOARD.md")


def tok(s, k):
    t = s["model"].get("token_stats", {}).get(k, {})
    return f"{t['chars_per_token']:.2f}" if "chars_per_token" in t else "n/a"


def figures(S, out):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed: figures skipped")
        return
    os.makedirs(out, exist_ok=True)
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "kemb", "font.size": 10, "axes.edgecolor": GRID,
                         "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK})
    keys = [s["name"] for s in S][::-1]

    def dumbbell(series, title, xlabel, fname):
        fig, ax = plt.subplots(figsize=(8, 0.42 * len(keys) + 1.6), facecolor=SURFACE)
        ax.set_facecolor(SURFACE)
        for i in range(len(keys)):
            xs = [vals[i] for _, _, vals in series]
            ax.plot([min(xs), max(xs)], [i, i], color=GRID, lw=2, zorder=1, solid_capstyle="round")
        for label, color, vals in series:
            ax.scatter(vals, range(len(keys)), s=64, color=color, edgecolor=SURFACE, linewidth=2, zorder=3, label=label)
        ax.set_yticks(range(len(keys)), keys)
        ax.set_xlim(0, 100.5)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(length=0)
        ax.set_title(title, loc="left", fontsize=12, color=INK, pad=28)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(series), frameon=False,
                  handletextpad=0.3, columnspacing=1.4, borderaxespad=0.2)
        fig.tight_layout()
        fig.savefig(os.path.join(out, fname), facecolor=SURFACE, metadata={"Date": None})
        plt.close(fig)

    g = lambda grp: [100 * s["groups"]["cosine"][grp]["acc1"] for s in S][::-1]
    dumbbell([("Reference languages", C_REF, g("reference")), ("Sorani", C_CKB, g("sorani")),
              ("Kurmanji", C_KMR, g("kurmanji"))],
             "Does the right translation rank first?", "Accuracy@1, % (FLORES-200 devtest, cosine)", "accuracy.svg")
    sp = lambda v: [100 * s["spelling"]["accuracy"][v]["acc1"] for s in S][::-1]
    dumbbell([("Standard spelling", C_REF, sp("std")), ("Arabic-keyboard spelling", C_CKB, sp("legacy"))],
             "Sorani: same sentences, two spellings", "Accuracy@1, % (Sorani against five languages, cosine)",
             "spelling.svg")
