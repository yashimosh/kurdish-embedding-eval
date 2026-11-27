"""FLORES-200 dev+devtest, 6 languages, all 15 pairs.
Usage: run_flores.py <flores_dir> <outdir> [trunc|full]
<flores_dir> holds files named like eng_Latn.dev and eng_Latn.devtest (one sentence per line)."""
import sys, os, json, itertools, csv
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import kemb
LANGS = ["eng_Latn", "ckb_Arab", "kmr_Latn", "pes_Arab", "arb_Arab", "tur_Latn"]
SHORT = dict(eng_Latn="eng", ckb_Arab="ckb", kmr_Latn="kmr", pes_Arab="pes", arb_Arab="arb", tur_Latn="tur")
data = os.path.expanduser(sys.argv[1])
out = sys.argv[2]; mode = sys.argv[3] if len(sys.argv) > 3 else "trunc"
trunc = None if mode == "full" else kemb.TRUNC
os.makedirs(out, exist_ok=True)
texts = {}
for l in LANGS:
    t = []
    for split in ("dev", "devtest"):
        t += [x.rstrip("\n") for x in open(f"{data}/{l}.{split}", encoding="utf-8")]
    texts[l] = t
n = {len(v) for v in texts.values()}; assert len(n) == 1, n
print("sentences per language", n, flush=True)
emb = {}; stats = []
for l in LANGS:
    E, rn = kemb.embed(texts[l], trunc)
    emb[l] = E
    L = np.array([len(x) for x in texts[l]])
    stats.append(dict(lang=l, n=len(L), mean_chars=float(L.mean()), over_300=int((L > 300).sum()), raw_norm_min=float(rn.min()), raw_norm_max=float(rn.max())))
    print(stats[-1], flush=True)
rows = []; diags = {}; hists = {}; bws = {}
for a, b in itertools.combinations(LANGS, 2):
    m, d, h, bw = kemb.pair_metrics(emb[a], emb[b])
    m.update(pair=f"{SHORT[a]}-{SHORT[b]}", a=a, b=b); rows.append(m)
    diags[m["pair"]] = d; hists[m["pair"]] = h; bws[m["pair"]] = bw.astype(np.float32)
    print(m["pair"], {k: round(v, 3) for k, v in m.items() if isinstance(v, float)}, flush=True)
np.savez_compressed(f"{out}/flores_{mode}_true_sims.npz", **diags)
np.savez_compressed(f"{out}/flores_{mode}_wrong_hist.npz", edges=kemb.EDGES, **hists)
np.savez_compressed(f"{out}/flores_{mode}_bestwrong.npz", **bws)
json.dump(stats, open(f"{out}/flores_{mode}_lang_stats.json", "w"), indent=1)
with open(f"{out}/flores_{mode}_pairs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
