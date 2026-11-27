"""Build the headline tables from results/*.csv|npz. Usage: summarise.py <resultsdir>"""
import sys, csv, numpy as np
R = sys.argv[1]
import os
THR = float(os.environ.get("EVAL_THRESHOLD", "0.75"))
NONK = ["eng-pes", "eng-arb", "eng-tur", "pes-arb", "pes-tur", "arb-tur"]
def rd(f): return {r["pair"]: {k: (float(v) if k not in ("pair", "a", "b") else v) for k, v in r.items()} for r in csv.DictReader(open(f))}
fl = rd(f"{R}/flores_trunc_pairs.csv"); nw = rd(f"{R}/news_pairs.csv")
m0 = float(np.mean([fl[p]["true_below_075"] for p in NONK]))
m0max = float(max(fl[p]["true_below_075"] for p in NONK))
EDGES = np.linspace(-1, 1, 2002)
def block(src, name, M, tsims, hist, bw):
    out = []
    for p, m in M.items():
        t = tsims[p]; h = hist[p]; b = bw[p]
        thr = float(np.quantile(t, m0))                 # threshold giving the reference miss rate m0
        thr = round(thr, 3)
        tot = h.sum()
        wge = float(h[EDGES[:-1] >= thr - 1e-9].sum() / tot)
        bwge = float((b >= thr).mean())
        out.append(dict(set=name, pair=p, n=int(m["n"]), acc1_fwd=m["acc1_fwd"], acc1_rev=m["acc1_rev"], acc1_mean=(m["acc1_fwd"] + m["acc1_rev"]) / 2,
                        acc5_mean=(m["acc5_fwd"] + m["acc5_rev"]) / 2, true_p10=m["true_p10"], true_median=m["true_median"], true_p90=m["true_p90"],
                        wrong_median=m["wrong_median"], wrong_p90=m["wrong_p90"], wrong_p99=m["wrong_p99"], lift_true_minus_wrong_median=m["true_median"] - m["wrong_median"],
                        true_below_075=m["true_below_075"], wrong_ge_075=m["wrong_ge_075"], bestwrong_median=m["bestwrong_median"], bestwrong_ge_075=m["bestwrong_ge_075"],
                        equal_miss_threshold=thr, wrong_ge_equal_thr=wge, bestwrong_ge_equal_thr=bwge))
    return out
fl_rows = block("f", "flores", fl, np.load(f"{R}/flores_trunc_true_sims.npz"), np.load(f"{R}/flores_trunc_wrong_hist.npz"), np.load(f"{R}/flores_trunc_bestwrong.npz"))
nw_rows = block("n", "news", nw, np.load(f"{R}/news_true_sims.npz"), np.load(f"{R}/news_wrong_hist.npz"), np.load(f"{R}/news_bestwrong.npz"))
allr = fl_rows + nw_rows
with open(f"{R}/headline_all_pairs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(allr[0].keys())); w.writeheader(); w.writerows(allr)
print("reference miss rate at 0.75 (mean of 6 non-Kurdish FLORES pairs): %.4f  (max %.4f)" % (m0, m0max))
for r in allr:
    print(r["set"], r["pair"], "n=%d acc1 %.3f/%.3f acc5 %.3f | true p10 %.3f med %.3f p90 %.3f | miss@.75 %.3f | wrong med %.3f ge.75 %.5f | bestwrong>=.75 %.3f | eq-thr %.3f wrong>=thr %.4f bestwrong>=thr %.3f" % (
        r["n"], r["acc1_fwd"], r["acc1_rev"], r["acc5_mean"], r["true_p10"], r["true_median"], r["true_p90"], r["true_below_075"], r["wrong_median"], r["wrong_ge_075"], r["bestwrong_ge_075"], r["equal_miss_threshold"], r["wrong_ge_equal_thr"], r["bestwrong_ge_equal_thr"]))
# sensitivity: full-length text
fu = rd(f"{R}/flores_full_pairs.csv")
with open(f"{R}/sensitivity_full_vs_300chars.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["pair", "acc1_mean_300", "acc1_mean_full", "true_below_075_300", "true_below_075_full", "true_median_300", "true_median_full"])
    for p in fl:
        w.writerow([p, (fl[p]["acc1_fwd"] + fl[p]["acc1_rev"]) / 2, (fu[p]["acc1_fwd"] + fu[p]["acc1_rev"]) / 2, fl[p]["true_below_075"], fu[p]["true_below_075"], fl[p]["true_median"], fu[p]["true_median"]])
