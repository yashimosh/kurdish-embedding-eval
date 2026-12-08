"""Pure-numpy metrics for parallel-sentence evaluation. No model code here, so it is easy to test.

Setting: two languages A and B, N sentences each, sentence i in A is the translation of sentence i in B.
A score matrix M (N x N) holds the score of every A-sentence against every B-sentence.

Per query (one sentence searching the other language) we keep three numbers:
  true        score of its real translation
  best_wrong  highest score of any sentence that is NOT its translation
  rank        how many wrong sentences score strictly higher than the real one (0 = ranked first)
Everything else (accuracy, miss rate, false-link rate, EER, AUROC) is computed from those.
"""
import numpy as np


def unit(E):
    """L2-normalise rows."""
    E = np.asarray(E, dtype=np.float32)
    n = np.linalg.norm(E, axis=1, keepdims=True)
    return E / np.clip(n, 1e-12, None)


def cosine_matrix(A, B):
    return unit(A) @ unit(B).T


def margin_matrix(S, k=4):
    """Ratio margin of Artetxe and Schwenk (2019): the cosine divided by the mean cosine of the
    k nearest neighbours of both sentences. It corrects for sentences (or whole languages) that sit
    close to everything."""
    k = min(k, S.shape[0] - 1, S.shape[1] - 1)
    row = np.partition(S, -k, axis=1)[:, -k:].mean(axis=1)   # each A-sentence: mean of its k best in B
    col = np.partition(S, -k, axis=0)[-k:, :].mean(axis=0)   # each B-sentence: mean of its k best in A
    return S / ((row[:, None] + col[None, :]) / 2.0)


def _one_direction(M):
    true = np.diag(M).copy()
    W = M.copy()
    np.fill_diagonal(W, -np.inf)
    best_wrong = W.max(axis=1)
    rank = (W > true[:, None]).sum(axis=1)
    # a tie between the real translation and a wrong sentence counts as a miss
    tie = (W == true[:, None]).any(axis=1)
    rank = rank + tie.astype(rank.dtype)
    return true, best_wrong, rank


def per_query(M):
    """Both directions. Returns arrays of shape (2, N): row 0 = A searching B, row 1 = B searching A."""
    f = _one_direction(M)
    r = _one_direction(M.T)
    return {"true": np.stack([f[0], r[0]]).astype(np.float32),
            "best_wrong": np.stack([f[1], r[1]]).astype(np.float32),
            "rank": np.stack([f[2], r[2]])}


def miss_rate(true, t):
    """Share of real translation pairs that score under the line t (they would not be linked)."""
    return float((np.asarray(true) < t).mean())


def false_link_rate(best_wrong, t):
    """Share of sentences that have at least one wrong sentence at or above the line t."""
    return float((np.asarray(best_wrong) >= t).mean())


def eer(true, best_wrong):
    """Equal error rate: the line where miss rate and false-link rate are equal.
    Returns (threshold, error). Lower error = real pairs and wrong neighbours are easier to tell apart."""
    true = np.sort(np.asarray(true, dtype=np.float64).ravel())
    bw = np.sort(np.asarray(best_wrong, dtype=np.float64).ravel())
    cand = np.unique(np.concatenate([true, bw]))
    miss = np.searchsorted(true, cand, side="left") / true.size        # true < t
    fl = 1.0 - np.searchsorted(bw, cand, side="left") / bw.size        # bw >= t
    i = int(np.argmin(np.abs(miss - fl)))
    return float(cand[i]), float((miss[i] + fl[i]) / 2.0)


def auroc(true, best_wrong):
    """Chance that a random real pair scores higher than a random sentence's best wrong neighbour."""
    true = np.asarray(true, dtype=np.float64).ravel()
    bw = np.sort(np.asarray(best_wrong, dtype=np.float64).ravel())
    lo = np.searchsorted(bw, true, side="left")
    hi = np.searchsorted(bw, true, side="right")
    return float((lo + 0.5 * (hi - lo)).mean() / bw.size)


def boot_idx(n, B=1000, seed=0):
    """Bootstrap sample of sentence indices, shape (B, n). The same sentences are drawn for both
    directions and for every language pair, so comparisons stay paired."""
    return np.random.default_rng(seed).integers(0, n, size=(B, n))


def boot_ci(x, idx):
    """95% interval of the mean of a per-sentence vector x (length n)."""
    m = np.asarray(x, dtype=np.float64)[idx].mean(axis=1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return float(lo), float(hi)
