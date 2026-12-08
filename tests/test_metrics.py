import numpy as np

from kemb import metrics as m


def test_perfect_alignment():
    E = np.eye(5, dtype=np.float32)
    q = m.per_query(m.cosine_matrix(E, E))
    assert (q["rank"] == 0).all()
    assert np.allclose(q["true"], 1) and np.allclose(q["best_wrong"], 0)


def test_swapped_pair_is_wrong_in_both_directions():
    S = np.eye(4, dtype=np.float32)
    S[[0, 1]] = S[[1, 0]]                    # sentence 0 and 1 point at each other's translation
    q = m.per_query(S)
    assert (q["rank"][:, :2] > 0).all() and (q["rank"][:, 2:] == 0).all()


def test_tie_counts_as_miss():
    S = np.array([[0.9, 0.9], [0.1, 0.8]], dtype=np.float32)
    assert m.per_query(S)["rank"][0][0] == 1


def test_miss_and_false_link():
    true = np.array([0.2, 0.6, 0.9, 0.95])
    bw = np.array([0.1, 0.3, 0.5, 0.92])
    assert m.miss_rate(true, 0.75) == 0.5
    assert m.false_link_rate(bw, 0.75) == 0.25
    assert m.false_link_rate(bw, 0.5) == 0.5      # ">= t" counts as a link


def test_eer_separable_and_overlapping():
    t, e = m.eer(np.array([0.8, 0.9, 1.0]), np.array([0.1, 0.2, 0.3]))
    assert e == 0.0 and 0.3 < t <= 0.8
    t, e = m.eer(np.array([0.1, 0.2, 0.3]), np.array([0.8, 0.9, 1.0]))
    assert e > 0.4
    rng = np.random.default_rng(0)
    true, bw = rng.normal(1, 1, 20000), rng.normal(0, 1, 20000)
    t, e = m.eer(true, bw)                         # two unit normals one apart: EER = Phi(-0.5) = 0.3085
    assert abs(t - 0.5) < 0.05 and abs(e - 0.3085) < 0.01


def test_auroc():
    assert m.auroc([2, 3], [0, 1]) == 1.0
    assert m.auroc([0, 1], [2, 3]) == 0.0
    assert m.auroc([1, 1], [1, 1]) == 0.5
    rng = np.random.default_rng(1)
    a = m.auroc(rng.normal(1, 1, 20000), rng.normal(0, 1, 20000))   # Phi(1/sqrt 2) = 0.7602
    assert abs(a - 0.7602) < 0.01


def test_margin_fixes_a_hub():
    # sentence 0 of B is a "hub": it is close to everything. Cosine ranks it first for query 1; margin does not.
    S = np.array([[0.90, 0.20, 0.20, 0.20, 0.20],
                  [0.75, 0.70, 0.10, 0.10, 0.10],
                  [0.75, 0.10, 0.80, 0.10, 0.10],
                  [0.75, 0.10, 0.10, 0.80, 0.10],
                  [0.75, 0.10, 0.10, 0.10, 0.80]], dtype=np.float32)
    assert m._one_direction(S)[2][1] == 1
    assert m._one_direction(m.margin_matrix(S, k=2))[2][1] == 0


def test_bootstrap_interval_covers_mean():
    x = np.random.default_rng(2).random(1012) < 0.7
    lo, hi = m.boot_ci(x, m.boot_idx(1012, B=500, seed=0))
    assert lo < x.mean() < hi and hi - lo < 0.08
