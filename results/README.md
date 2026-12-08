# Results

Run of 2026-12-08, FLORES-200, protocol in [`docs/METHOD.md`](../docs/METHOD.md).

- `LEADERBOARD.md`, `leaderboard.csv`, `figures/`: built by `kemb report`. Do not edit by hand.
- `validation_mteb.csv`: our accuracy@1 next to the score MTEB publishes, per model, pair and direction (`tools/compare_mteb.py`).
- `spelling_in_corpus.json`: letter counts in FineWeb-2 Sorani (`tools/spelling_in_corpus.py`). FineWeb-2 is ODC-By.
- `<model>/pairs.csv`: one row per language pair and score type (cosine, margin). Columns ending in `_lo` and `_hi` are the 95% bootstrap interval.
- `<model>/summary.json`: group means, the global line per score type, the spelling test, tokenizer statistics, the model's Hugging Face revision and the library versions used.

Column guide for `pairs.csv`:

| Column | Meaning |
|---|---|
| `acc1`, `acc5` | accuracy@1 and @5, both directions averaged |
| `acc1_a_to_b`, `acc1_b_to_a` | accuracy@1 per direction |
| `miss_global`, `false_global` | missed and false-link rate at the model's global line |
| `miss_pair`, `false_pair` | the same at this pair's own line (set on dev) |
| `true_p10`, `true_median`, `true_p90` | scores of real translation pairs |
| `best_wrong_median`, `best_wrong_p90` | scores of each sentence's best wrong neighbour |
| `eer`, `eer_threshold` | equal error rate on devtest and the line where it occurs |
| `auroc` | separability of real pairs from best wrong neighbours |
| `threshold_pair_dev`, `threshold_global_dev` | the lines set on dev |

No sentence text is included: numbers only.

Licence: these numbers are derived from FLORES-200 (CC BY-SA 4.0) and are shared under CC BY-SA 4.0. The v1 results in `archive/v1/results` have their own note.
