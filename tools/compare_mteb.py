"""Compare this benchmark's accuracy@1 (cosine, FLORES-200 devtest) with the scores published by MTEB
for the same model and language pair (task FloresBitextMining, results repo embeddings-benchmark/results).

Usage: python tools/compare_mteb.py <dir with one <model>.json per model> [results dir]
Get the files from https://github.com/embeddings-benchmark/results :
  results/<org>__<model>/<revision>/FloresBitextMining.json  ->  <dir>/<name in models.json>.json
Writes results/validation_mteb.csv and prints one line per model.
"""
import csv, glob, json, os, sys
from kemb import data

src = sys.argv[1]
res = sys.argv[2] if len(sys.argv) > 2 else "results"
rows = []
for path in sorted(glob.glob(os.path.join(src, "*.json"))):
    name = os.path.basename(path)[:-5]
    ours_path = os.path.join(res, name, "pairs.csv")
    if not os.path.exists(ours_path):
        continue
    d = json.load(open(path))
    pub = {x["hf_subset"]: x["accuracy"] for x in d["scores"]["devtest"]}
    for r in csv.DictReader(open(ours_path)):
        if r["scoring"] != "cosine":
            continue
        a, b = data.CODE[r["a"]], data.CODE[r["b"]]
        for sub, ours in ((f"{a}-{b}", float(r["acc1_a_to_b"])), (f"{b}-{a}", float(r["acc1_b_to_a"]))):
            if sub in pub:
                rows.append({"model": name, "subset": sub, "ours": round(ours, 6), "mteb": pub[sub],
                             "diff": round(ours - pub[sub], 6), "mteb_version": d.get("mteb_version", "")})
with open(os.path.join(res, "validation_mteb.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for m in sorted({r["model"] for r in rows}):
    x = [r for r in rows if r["model"] == m]
    k = [r for r in x if "ckb_Arab" in r["subset"]]
    ad = [abs(r["diff"]) for r in x]
    worst = max(x, key=lambda r: abs(r["diff"]))
    print(f"{m:22} n={len(x):3} mean|diff|={100*sum(ad)/len(ad):5.2f} max|diff|={100*max(ad):5.2f} ({worst['subset']} ours {100*worst['ours']:.1f} mteb {100*worst['mteb']:.1f})"
          f" | Sorani pairs: ours {100*sum(r['ours'] for r in k)/len(k):5.1f} mteb {100*sum(r['mteb'] for r in k)/len(k):5.1f}")
