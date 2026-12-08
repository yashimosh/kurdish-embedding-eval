# Kurdish embedding eval

A small, reproducible test of how a multilingual embedding model handles **Sorani** (Central Kurdish, Arabic script) and **Kurmanji** (Northern Kurdish, Latin script), next to English, Persian, Arabic and Turkish.

It asks one practical question: if you link two texts as "the same" when their embeddings score above a line, how many true translations do you miss in each language, and what does it cost to lower the line?

## Result for bge-m3 (run 2026-11-12)

FLORES-200, 2,009 sentences per language, threshold 0.75. Full table: `results/bge-m3/headline_all_pairs.csv`.

| Pair | Accuracy@1 | True pairs under 0.75 | Line for the same miss rate as the other languages (11.35%) | Sentences with a wrong neighbour above that line |
|---|---|---|---|---|
| English-Persian | 1.000 | 5.3% | reference | 0.4% at 0.75 |
| Arabic-Turkish | 0.999 | 21.6% | reference | 0.1% at 0.75 |
| English-Kurmanji | 0.98 to 0.99 | 40.8% | 0.667 | 6.5% |
| English-Sorani | 0.72 to 0.74 | 98.4% | 0.491 | 85.8% |
| Sorani-Persian | 0.76 to 0.78 | 97.0% | 0.508 | 83.8% |
| Sorani-Kurmanji | 0.76 to 0.79 | 95.2% | 0.550 | 74.0% |

In short: Sorani is the outlier. The model ranks the right Sorani translation first only about three times in four, and nearly every true Sorani pair scores under 0.75. Lowering the line far enough to catch them puts a wrong neighbour above it for most sentences. Kurmanji ranks well but still scores low. To this model the two Kurdish dialects behave like two unrelated languages.

## What is measured

For each language pair, sentence i on one side is the translation of sentence i on the other.

- **Accuracy@1 / @5:** is the true translation the nearest (or in the 5 nearest) of all candidates? Both directions.
- **True-pair similarity:** 10th percentile, median, 90th percentile.
- **Miss rate:** share of true pairs under the threshold.
- **Wrong pairs:** the distribution of all non-matching pairs, and the share above the threshold.
- **Best wrong neighbour:** for each sentence, the most similar sentence that is not its translation. This is the realistic false-link risk.
- **Equal-miss threshold:** the line at which a Kurdish pair misses as many true pairs as the six non-Kurdish pairs do at the threshold, and how many wrong neighbours sit above it.

## Run it on your model

Needs Python 3.10 or later and an embedding endpoint that speaks the ollama `/api/embed` format (`{"model": ..., "input": [...]}` in, `{"embeddings": [...]}` out).

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

Data (not included):
- FLORES-200 from `github.com/facebookresearch/flores` (dev and devtest files for `eng_Latn`, `ckb_Arab`, `kmr_Latn`, `pes_Arab`, `arb_Arab`, `tur_Latn`, one sentence per line, named like `eng_Latn.dev`).
- Optional: the Kurdish news parallel corpus from `github.com/KurdishBLARK/InterdialectCorpus` (Ahmadi, Hassani and Jaff, arXiv 2010.01554), research use only.

```bash
export EMBED_URL=http://127.0.0.1:11434/api/embed   # default
export EMBED_MODEL=bge-m3                           # default
export EVAL_THRESHOLD=0.75                          # default

python -I eval/run_flores.py data/flores out trunc  # text cut at 300 characters
python -I eval/run_flores.py data/flores out full   # no cut (sensitivity)
python -I eval/run_news.py   data/news   out        # optional
python -I eval/summarise.py  out                    # needs both FLORES runs and the news run
```

FLORES takes about 3 minutes per run on one GPU with bge-m3; the news corpus about 10.

## Limits

- FLORES sentences are encyclopedic. Short news headlines score differently.
- 2,009 candidates is an easy pool. A real system comparing against tens of thousands of texts a day will rank worse.
- The news corpus was aligned semi-automatically by its authors, then checked by hand; Sorani-Kurmanji pairs are not always word-for-word.
- The equal-miss reference is the mean of six non-Kurdish pairs, whose own miss rates range from 4% to 22%. Another reference gives other lines.
- Same-dialect linking (two Sorani texts about one event) is not tested here.
- No normalisation of Sorani letter variants was tested.

## Background

This test came out of building a multilingual news product that groups stories across languages. A longer write-up, including what happened after switching models, is planned on yashimosh.com.

## Cite

Citation details are in `CITATION.cff` (GitHub shows a "Cite this repository" button). If you use the FLORES rows, also cite FLORES-200 (NLLB Team et al., 2022, arXiv 2207.04672). If you use the news rows, also cite Ahmadi, Hassani and Jaff (arXiv 2010.01554).

Results for other models are welcome: open a pull request that adds `results/<model>/` from the same scripts.

## Licence

Code: MIT. Result tables: see `results/README.md`.
