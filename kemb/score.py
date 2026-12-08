"""Turn saved embeddings into result tables for one model.

Protocol (see docs/METHOD.md):
  - every line (threshold) is chosen on the FLORES dev split (997 sentences)
  - every number in the tables is measured on the devtest split (1,012 sentences)
  - two scores are compared: plain cosine, and the ratio margin (k = 4)
  - three ways to draw the line are compared:
      global   one line for all languages, set where the four reference languages have equal errors
      per-pair one line per language pair, set where that pair has equal errors on dev
"""
import csv
import json
import os

import numpy as np

from . import data, metrics

SCORINGS = ("cosine", "margin")
VARIANT_PARTNERS = ["eng", "pes", "arb", "tur", "kmr"]


def _emb(out_dir, split, key, variant=None):
    name = f"{split}.{key}" + (f".{variant}" if variant else "") + ".npy"
    return np.load(os.path.join(out_dir, "emb", name))


def _score_matrix(A, B, scoring):
    S = metrics.cosine_matrix(A, B)
    return metrics.margin_matrix(S) if scoring == "margin" else S


def _pq(out_dir, split, a, b, scoring, va=None):
    return metrics.per_query(_score_matrix(_emb(out_dir, split, a, va), _emb(out_dir, split, b), scoring))


def score_model(out_dir, B=1000, seed=0):
    """out_dir holds emb/*.npy and meta.json for one model. Returns (pair_rows, summary dict)."""
    pairs = data.all_pairs()
    groups = data.groups()
    n_test = data.SPLITS["devtest"]
    idx = metrics.boot_idx(n_test, B=B, seed=seed)
    rows, summary = [], {"groups": {}, "global_threshold": {}}

    for scoring in SCORINGS:
        dev = {p: _pq(out_dir, "dev", p[0], p[1], scoring) for p in pairs}
        test = {p: _pq(out_dir, "devtest", p[0], p[1], scoring) for p in pairs}

        ref = groups["reference"]
        t_global, _ = metrics.eer(np.concatenate([dev[p]["true"].ravel() for p in ref]),
                                  np.concatenate([dev[p]["best_wrong"].ravel() for p in ref]))
        summary["global_threshold"][scoring] = t_global

        per_sentence = {}   # pair -> per-sentence vectors (mean of the two directions), for group bootstraps
        for p in pairs:
            d, t = dev[p], test[p]
            true, bw, rank = t["true"], t["best_wrong"], t["rank"]
            t_pair, _ = metrics.eer(d["true"], d["best_wrong"])
            t_own, eer_own = metrics.eer(true, bw)
            v = {"acc1": (rank == 0).mean(axis=0),
                 "acc5": (rank < 5).mean(axis=0),
                 "miss_global": (true < t_global).mean(axis=0),
                 "false_global": (bw >= t_global).mean(axis=0),
                 "miss_pair": (true < t_pair).mean(axis=0),
                 "false_pair": (bw >= t_pair).mean(axis=0)}
            per_sentence[p] = v
            row = {"scoring": scoring, "pair": f"{p[0]}-{p[1]}", "a": p[0], "b": p[1], "n": n_test,
                   "acc1_a_to_b": float((rank[0] == 0).mean()), "acc1_b_to_a": float((rank[1] == 0).mean())}
            for k, x in v.items():
                lo, hi = metrics.boot_ci(x, idx)
                row[k] = float(x.mean()); row[k + "_lo"] = lo; row[k + "_hi"] = hi
            row.update(true_p10=float(np.percentile(true, 10)), true_median=float(np.median(true)),
                       true_p90=float(np.percentile(true, 90)),
                       best_wrong_median=float(np.median(bw)), best_wrong_p90=float(np.percentile(bw, 90)),
                       auroc=metrics.auroc(true, bw), eer=eer_own, eer_threshold=t_own,
                       threshold_pair_dev=t_pair, threshold_global_dev=t_global)
            rows.append(row)

        summary["groups"][scoring] = {}
        for g, gp in groups.items():
            entry = {"pairs": [f"{a}-{b}" for a, b in gp]}
            for k in ("acc1", "acc5", "miss_global", "false_global", "miss_pair", "false_pair"):
                x = np.mean([per_sentence[p][k] for p in gp], axis=0)   # per sentence, mean over pairs
                lo, hi = metrics.boot_ci(x, idx)
                entry[k] = float(x.mean()); entry[k + "_lo"] = lo; entry[k + "_hi"] = hi
            entry["eer"] = float(np.mean([r["eer"] for r in rows if r["scoring"] == scoring
                                          and (r["a"], r["b"]) in gp]))
            entry["auroc"] = float(np.mean([r["auroc"] for r in rows if r["scoring"] == scoring
                                            and (r["a"], r["b"]) in gp]))
            for k in ("true_median", "best_wrong_median"):
                entry[k] = float(np.mean([r[k] for r in rows if r["scoring"] == scoring and (r["a"], r["b"]) in gp]))
            summary["groups"][scoring][g] = entry

    summary["spelling"] = spelling(out_dir, idx)
    return rows, summary


def spelling(out_dir, idx):
    """Sorani typed three ways: as in FLORES (raw), folded to standard Unicode (std), Arabic-keyboard
    style (legacy). Reports ranking accuracy against the other languages for each spelling, and whether
    the model still sees the standard and the legacy spelling of one sentence as the same sentence."""
    from .normalize import VARIANTS
    out = {"accuracy": {}, "same_sentence": {}}
    for variant in [None] + list(VARIANTS):
        name = variant or "raw"
        accs = []
        for b in VARIANT_PARTNERS:
            q = _pq(out_dir, "devtest", "ckb", b, "cosine", va=variant)
            accs.append((q["rank"] == 0).mean(axis=0))
        x = np.mean(accs, axis=0)
        lo, hi = metrics.boot_ci(x, idx)
        out["accuracy"][name] = {"acc1": float(x.mean()), "acc1_lo": lo, "acc1_hi": hi}
        if variant and variant != "std":
            # the standard and the variant spelling of one sentence: does the model see one sentence?
            q = metrics.per_query(metrics.cosine_matrix(_emb(out_dir, "devtest", "ckb", "std"),
                                                        _emb(out_dir, "devtest", "ckb", variant)))
            out["same_sentence"][name] = {"cosine_median": float(np.median(q["true"])),
                                          "cosine_p10": float(np.percentile(q["true"], 10)),
                                          "acc1": float((q["rank"] == 0).mean())}
    return out


def write(results_dir, key, rows, summary, meta):
    d = os.path.join(results_dir, key)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "pairs.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})
    with open(os.path.join(d, "summary.json"), "w") as f:
        json.dump({"model": meta, **summary}, f, indent=1, ensure_ascii=False)
