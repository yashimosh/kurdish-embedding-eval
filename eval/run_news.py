"""Ahmadi/Hassani/Jaff Kurdish news corpus (CC BY-NC-SA 4.0, research use). Numbers only are written.
Usage: run_news.py <corpus_dir> <outdir>   (corpus_dir holds the *_no_tag.txt files from KurdishBLARK/InterdialectCorpus)"""
import sys, os, csv, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import kemb
d = os.path.expanduser(sys.argv[1])
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def rd(f): return [x.rstrip("\n").strip() for x in open(f"{d}/{f}", encoding="utf-8")]
sets = {"ckb-kmr": ("CKB-KMR_ckb_no_tag.txt", "CKB-KMR_kmr_no_tag.txt"),
        "eng-kmr": ("KMR-ENG.ENG_no_tag.txt", "KMR-ENG.KMR_no_tag.txt"),
        "eng-ckb": ("CKB-ENG.ENG_no_tag.txt", "CKB-ENG.CKB_no_tag.txt")}
rows = []; diags = {}; hists = {}; bws = {}
for pair, (fa, fb) in sets.items():
    A, B = rd(fa), rd(fb)
    raw = len(A); assert len(A) == len(B), (pair, len(A), len(B))
    keep = [(a, b) for a, b in zip(A, B) if a and b]
    seen = set(); uniq = []
    for p in keep:
        if p not in seen: seen.add(p); uniq.append(p)
    A = [p[0] for p in uniq]; B = [p[1] for p in uniq]
    lens = np.array([len(x) for x in A + B])
    EA, _ = kemb.embed(A); EB, _ = kemb.embed(B)
    m, dg, h, bw = kemb.pair_metrics(EA, EB)
    m.update(pair=pair, raw_lines=raw, after_dedupe=len(A), mean_chars=float(lens.mean()), share_over_300=float((lens > 300).mean()))
    rows.append(m); diags[pair] = dg; hists[pair] = h; bws[pair] = bw.astype(np.float32)
    print(pair, {k: round(v, 3) for k, v in m.items() if isinstance(v, float)}, flush=True)
np.savez_compressed(f"{out}/news_true_sims.npz", **diags)
np.savez_compressed(f"{out}/news_wrong_hist.npz", edges=kemb.EDGES, **hists)
np.savez_compressed(f"{out}/news_bestwrong.npz", **bws)
with open(f"{out}/news_pairs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
