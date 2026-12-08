"""The whole scoring and report path on made-up vectors: no model, no GPU, no FLORES needed."""
import json
import os

import numpy as np

from kemb import data, report, score
from kemb.normalize import VARIANTS


def fake_model(out, noise):
    """Every language is the same 'meaning' vectors plus noise; noise[key] sets how hard a language is."""
    rng = np.random.default_rng(0)
    os.makedirs(os.path.join(out, "emb"))
    for split, n in data.SPLITS.items():
        base = rng.normal(size=(n, 32))
        for key in data.KEY.values():
            names = [key] + ([f"ckb.{v}" for v in VARIANTS] if key == "ckb" else [])
            for name in names:
                E = base + noise.get(key, 0.1) * rng.normal(size=base.shape)
                np.save(os.path.join(out, "emb", f"{split}.{name}.npy"), E.astype(np.float32))


def test_score_and_report(tmp_path):
    out = str(tmp_path / "out" / "fake")
    fake_model(out, {"ckb": 1.5})                      # Sorani is the noisy one
    rows, summary = score.score_model(out, B=50)
    assert len(rows) == 2 * len(data.all_pairs())      # cosine and margin
    g = summary["groups"]["cosine"]
    assert g["reference"]["acc1"] > 0.99
    assert g["sorani"]["acc1"] < g["kurmanji"]["acc1"]
    assert g["sorani"]["miss_global"] > g["reference"]["miss_global"]      # one line drops the noisy language
    assert g["sorani"]["true_median"] < g["reference"]["true_median"]
    assert g["sorani"]["acc1_lo"] <= g["sorani"]["acc1"] <= g["sorani"]["acc1_hi"]
    assert set(summary["spelling"]["accuracy"]) == {"raw", *VARIANTS}

    results = str(tmp_path / "results")
    meta = {"name": "fake", "id": "org/fake", "params_m": 1, "license": "MIT", "revision": "0" * 40,
            "token_stats": {}}
    score.write(results, "fake", rows, summary, meta)
    report.build(results)
    board = open(os.path.join(results, "LEADERBOARD.md"), encoding="utf-8").read()
    assert "org/fake" in board and "## 5. Sorani spelling" in board
    assert json.load(open(os.path.join(results, "fake", "summary.json")))["model"]["license"] == "MIT"
