"""Shared helpers: embed through an ollama-style /api/embed endpoint, and pair metrics.
Set EMBED_URL (default http://127.0.0.1:11434/api/embed) and EMBED_MODEL (default bge-m3)."""
import json, os, time, urllib.request
import numpy as np
from concurrent.futures import ThreadPoolExecutor

URL = os.environ.get("EMBED_URL", "http://127.0.0.1:11434/api/embed")
MODEL = os.environ.get("EMBED_MODEL", "bge-m3")
B = 64            # batch size
TRUNC = 300       # text cut to 300 characters, as the news product does for headlines
THR = float(os.environ.get("EVAL_THRESHOLD", "0.75"))  # same-story threshold under test


def embed(texts, trunc=TRUNC, workers=2):
    """Return L2-normalised float32 embeddings and the raw vector norms."""
    texts = [t[:trunc] if trunc else t for t in texts]
    def one(a):
        body = json.dumps({"model": MODEL, "input": texts[a:a + B]}).encode()
        err = None
        for k in range(6):
            try:
                r = urllib.request.urlopen(urllib.request.Request(URL, body, {"Content-Type": "application/json"}), timeout=300)
                return np.array(json.load(r)["embeddings"], dtype=np.float32)
            except Exception as e:
                err = e; time.sleep(3 * (k + 1))
        raise err
    with ThreadPoolExecutor(workers) as ex:
        parts = list(ex.map(one, range(0, len(texts), B)))
    E = np.concatenate(parts)
    raw_norm = np.linalg.norm(E, axis=1)
    E = E / np.clip(np.linalg.norm(E, axis=1, keepdims=True), 1e-6, None)
    return E, raw_norm


NB = 2001  # histogram bins over [-1,1]: 0.001 resolution
EDGES = np.linspace(-1, 1, NB + 1)


def pair_metrics(A, B_):
    """A[i] and B_[i] are translations. Returns dict of metrics + true sims + wrong-pair histogram."""
    n = len(A)
    S = A @ B_.T
    diag = np.diag(S).copy()
    # accuracy@1 / @5, both directions
    out = {"n": n}
    for name, M in (("fwd", S), ("rev", S.T)):
        rank = (M > np.diag(M)[:, None]).sum(axis=1)   # number of candidates strictly better than the truth
        out["acc1_" + name] = float((rank == 0).mean())
        out["acc5_" + name] = float((rank < 5).mean())
    # histogram of ALL pairs, then subtract true pairs -> wrong-pair histogram (exact, 0.001 resolution)
    h_all = np.zeros(NB, dtype=np.int64)
    for a in range(0, n, 2000):
        h_all += np.histogram(S[a:a + 2000], bins=EDGES)[0]
    h_true = np.histogram(diag, bins=EDGES)[0]
    h_wrong = h_all - h_true
    # hardest wrong neighbour per sentence (false-link risk for the best competitor)
    S2 = S.copy(); np.fill_diagonal(S2, -2)
    best_wrong_fwd = S2.max(axis=1); best_wrong_rev = S2.max(axis=0)
    out["true_mean"] = float(diag.mean())
    out["true_p10"], out["true_median"], out["true_p90"] = [float(x) for x in np.percentile(diag, [10, 50, 90])]
    out["true_below_075"] = float((diag < THR).mean())
    # wrong pairs
    cdf = np.cumsum(h_wrong); tot = cdf[-1]
    def wq(q):
        i = int(np.searchsorted(cdf, q * tot)); return float(EDGES[min(i, NB - 1) + 1])
    out["wrong_p10"], out["wrong_median"], out["wrong_p90"], out["wrong_p99"] = wq(.10), wq(.5), wq(.90), wq(.99)
    out["wrong_ge_075"] = float(h_wrong[EDGES[:-1] >= THR - 1e-9].sum() / tot)
    out["bestwrong_median"] = float(np.median(np.concatenate([best_wrong_fwd, best_wrong_rev])))
    out["bestwrong_ge_075"] = float((np.concatenate([best_wrong_fwd, best_wrong_rev]) >= THR).mean())
    return out, diag, h_wrong, np.stack([best_wrong_fwd, best_wrong_rev])
