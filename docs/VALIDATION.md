# Validation against MTEB

MTEB publishes scores for the task `FloresBitextMining` in the repository [`embeddings-benchmark/results`](https://github.com/embeddings-benchmark/results). Its `accuracy` field, per language pair and direction on FLORES-200 devtest, is the same quantity as this benchmark's accuracy@1 with cosine. If our model settings were wrong, the two would disagree.

`tools/compare_mteb.py` compares them for the 35 language pairs used here, both directions (70 comparisons per model). Every row is in `results/validation_mteb.csv`.

| Model (our setting) | MTEB version of the published run | Mean difference (points) | Largest difference | Sorani pairs: ours / MTEB |
|---|---|---:|---:|---:|
| bge-m3 | 1.12.75 | 0.02 | 0.20 | 77.2 / 77.2 |
| multilingual-e5-base, `query: ` | 1.12.75 | 0.00 | 0.00 | 90.6 / 90.6 |
| multilingual-e5-small, no prefix | 2.1.17 | 0.00 | 0.00 | 87.4 / 87.4 |
| multilingual-e5-large, no prefix | 1.38.3 | 0.00 | 0.00 | 98.0 / 98.0 |
| multilingual-e5-large-instruct | 1.12.75 | 0.04 | 0.30 | 99.6 / 99.6 |
| LaBSE | 1.12.75 | 0.00 | 0.00 | 36.4 / 36.4 |
| paraphrase-multilingual-MiniLM-L12-v2 | 1.12.75 | 0.00 | 0.00 | 75.3 / 75.3 |
| paraphrase-multilingual-mpnet-base-v2 | 1.12.94 | 0.00 | 0.00 | 80.3 / 80.3 |
| snowflake-arctic-embed-l-v2.0 | 1.18.0 | 0.00 | 0.00 | 31.8 / 31.8 |
| granite-embedding-278m-multilingual | 1.18.0 | 0.07 | 0.30 | 13.3 / 13.2 |
| nomic-embed-text-v2-moe | 2.18.13 | 0.00 | 0.00 | 18.1 / 18.1 |
| Qwen3-Embedding-0.6B | 1.38.9 | 0.42 | 1.68 | 79.7 / 80.1 |

"Sorani pairs" here is the mean over Sorani with English, Persian, Arabic, Turkish and Kurmanji, both directions.

Of 840 comparisons, 708 are identical to the published digit and 808 are within 0.3 points. The other 32 are all Qwen3-Embedding.

## What the check found

- **The low Sorani scores are not a setup error.** LaBSE, arctic-embed, nomic and granite reproduce MTEB's published Sorani numbers exactly or within 0.1 points.
- **e5 and the `query: ` prefix.** MTEB's published runs for multilingual-e5-small and -large match ours only without a prefix; its run for multilingual-e5-base matches ours with `query: `. Without the prefix the e5 models score higher on Kurdish (table 7 of the leaderboard). The main tables keep `query: `, the model card's advice for symmetric tasks, and the no-prefix runs are reported next to them.
- **Qwen3-Embedding** differs by 0.4 points on average. The instruction text used here (`Instruct: Retrieve parallel sentences.` on both sides) is probably not the one MTEB used. The difference does not change any finding.

## Not checked

- **SONAR**: no published MTEB result for the port used here.
- The margin scores, thresholds and spelling tests are specific to this benchmark and have no outside reference. Their code is covered by the unit tests in `tests/`.

## Redo the check

```bash
# for each model: results/<org>__<model>/<revision>/FloresBitextMining.json  ->  mteb/<name in models.json>.json
python tools/compare_mteb.py mteb/
```
