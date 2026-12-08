# Kurdish embedding eval

[![test](https://github.com/yashimosh/kurdish-embedding-eval/actions/workflows/test.yml/badge.svg)](https://github.com/yashimosh/kurdish-embedding-eval/actions/workflows/test.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

How well do multilingual embedding models handle **Sorani** (Central Kurdish, Arabic script) and **Kurmanji** (Northern Kurdish, Latin script)?

A reproducible benchmark on FLORES-200: 13 open models, 11 languages, thresholds set on dev and measured on devtest, 95% bootstrap intervals. Ranking scores are checked against the ones MTEB publishes for the same models: 808 of 840 comparisons agree within 0.3 points ([`docs/VALIDATION.md`](docs/VALIDATION.md)). It tests three things that ranking leaderboards do not show:

1. whether a similarity threshold tuned on large languages still works for Kurdish,
2. whether the problem is Kurdish or any less-resourced language,
3. what a different spelling of the same Sorani sentence does to a model.

Full tables: [`results/LEADERBOARD.md`](results/LEADERBOARD.md). Method: [`docs/METHOD.md`](docs/METHOD.md).

![Accuracy@1 by model for reference languages, Sorani and Kurmanji](results/figures/accuracy.svg)

## Findings (run of 2026-12-08)

"Sorani" below means Sorani paired with English, Persian, Arabic and Turkish, averaged. "Reference" means those four languages paired with each other.

**1. For Sorani, the choice of model decides almost everything.** The right translation ranks first between 12.9% and 99.9% of the time, depending on the model. On the reference languages all 13 models are between 95.2% and 100%.

| Model | Reference | Sorani | Kurmanji |
|---|---:|---:|---:|
| SONAR (200 languages) | 99.9 | 99.9 | 99.6 |
| multilingual-e5-large-instruct | 100.0 | 99.7 | 99.8 |
| multilingual-e5-large | 99.9 | 94.1 | 95.4 |
| multilingual-e5-base | 99.7 | 89.6 | 89.8 |
| multilingual-e5-small | 98.8 | 87.2 | 80.1 |
| paraphrase-multilingual-MiniLM-L12-v2 | 98.6 | 87.0 | 38.6 |
| Qwen3-Embedding-0.6B | 99.5 | 85.4 | 67.1 |
| paraphrase-multilingual-mpnet-base-v2 | 99.2 | 84.8 | 75.7 |
| bge-m3 | 99.9 | 76.3 | 98.9 |
| LaBSE | 100.0 | 35.5 | 99.5 |
| snowflake-arctic-embed-l-v2.0 | 99.4 | 30.7 | 88.5 |
| nomic-embed-text-v2-moe | 98.4 | 16.6 | 74.8 |
| granite-embedding-278m-multilingual | 95.2 | 12.9 | 59.8 |

Accuracy@1 in %, cosine, FLORES-200 devtest. Intervals are in the leaderboard. Each model runs with the setting its model card gives for symmetric tasks. The three e5 models score higher on Kurdish without their `query: ` prefix (e5-large: Sorani 97.7%, Kurmanji 98.7%); both settings are in table 7 of the leaderboard.

**2. In several popular models this is a Sorani gap, not a small-language gap.** bge-m3 scores 99.3% on Uyghur and 99.5% on Pashto, and 76.3% on Sorani. LaBSE scores 99.8% on Uyghur and 35.5% on Sorani. The same holds for arctic-embed, nomic and granite. In e5 small, base and large, Sorani behaves like Uyghur (both between 86 and 94%).

**3. Ranking first is not the same as scoring high.** multilingual-e5-large-instruct ranks the right Sorani translation first 99.7% of the time. But at the line where the reference languages have equal errors (0.9% missed), **28.8% of real Sorani pairs fall under the line**. For multilingual-e5-large it is 72.0%, for bge-m3 93.4%. A product that links texts above one threshold silently drops Kurdish. Of the 13 models, only SONAR holds one line for all (2.7% of Sorani pairs missed, against 2.3% for the reference languages).

**4. Margin scoring helps a lot and does not close the gap.** With the ratio margin instead of plain cosine, missed Sorani pairs at the shared line fall from 28.8% to 5.8% (e5-large-instruct), from 72.0% to 18.1% (e5-large), and from 93.4% to 54.6% (bge-m3).

**5. A separate line per language pair, with margin scoring, is the best cheap fix.** It brings e5-large-instruct to 0.7% missed and 0.8% false links for Sorani, and e5-large to 3.4% and 3.5%. It cannot rescue a model that ranks badly: bge-m3 stays at 19.6% and 18.6%.

**6. Non-standard spelling costs points, and one common variant cannot be undone by a table.** In 555,000 real Sorani web pages (FineWeb-2), Arabic kaf is the usual form on 25% of pages, and heh is used for the vowel "e" far more often than standard spelling allows (40% of heh + ae letters, against 8% in FLORES). Arabic yeh is rare (1.1% of yeh letters). Retyping the FLORES sentences with one variant at a time:

| Variant | Loss across the 13 models (points) | Largest loss | Can a table fold it back? |
|---|---:|---:|---|
| Arabic kaf | 0.0 to 3.2 | mpnet | yes |
| Arabic yeh | 0.2 to 9.2 | e5-small | yes |
| Heh for the vowel e | -3.3 to 11.4 | mpnet | no: the same letter also writes the consonant h |
| All three together (with a non-joiner after heh) | -0.8 to 24.6 | MiniLM | yes |

A negative loss is a gain: LaBSE, which ranks Sorani badly to begin with, does slightly better with heh.

SONAR and e5-large-instruct lose 1.5 points or less in every case; bge-m3 loses 2.6, 4.0 and 7.7. The fold-back table is [`kemb/normalize.py`](kemb/normalize.py). The corpus count is [`tools/spelling_in_corpus.py`](tools/spelling_in_corpus.py).

![Sorani accuracy with standard spelling, Arabic kaf, and heh for the vowel e](results/figures/spelling.svg)

**7. The tokenizer alone does not explain it.** Ten of the 13 models share one vocabulary (XLM-R), which cuts Sorani into pieces of 1.83 characters on average, against 3.68 for Persian. With that same vocabulary, Sorani accuracy runs from 12.9% to 99.7%. So short pieces do not stop a model from handling Sorani. This benchmark does not show what does make the difference; training data is the likely candidate, and it is not tested here.

### If you build with Kurdish text

- Test on Kurdish before choosing a model. A high rank on a general multilingual leaderboard says little about Sorani.
- Normalise Sorani spelling before embedding (kaf and yeh are safe to fold; heh needs care).
- For e5 models, try both with and without the `query: ` prefix.
- Do not reuse a similarity threshold tuned on English, Arabic, Persian or Turkish. Use margin scoring and, if you can, a line per language pair.

## Run it

Needs Python 3.10 or later. Scoring needs numpy only; embedding needs a GPU and the model libraries.

```bash
git clone https://github.com/yashimosh/kurdish-embedding-eval && cd kurdish-embedding-eval
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-models.txt && pip install --no-deps -e .
```

Data (25 MB, not included in this repo):

```bash
mkdir -p data && curl -sL https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz | tar xz -C data
```

Run one model and rebuild the leaderboard:

```bash
kemb list                      # models in models.json
kemb run --model me5-small     # embed + score, a few minutes on one GPU
kemb report                    # results/LEADERBOARD.md, leaderboard.csv, figures
```

A model that is not in the list:

```bash
kemb run --model my-model --id org/name-on-hugging-face --prefix "query: "
```

To add it for everyone, see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## What is in the repo

| Path | What |
|---|---|
| `kemb/metrics.py` | the metrics, numpy only, with tests |
| `kemb/normalize.py` | the two Sorani spelling tables |
| `kemb/backends.py` | model loaders: sentence-transformers, SONAR, any ollama-style endpoint |
| `kemb/score.py`, `kemb/report.py` | vectors to tables, tables to leaderboard |
| `models.json` | the models, the exact settings and the pinned revision of each |
| `tools/compare_mteb.py`, `results/validation_mteb.csv` | the check against MTEB's published scores |
| `tools/spelling_in_corpus.py`, `results/spelling_in_corpus.json` | how common each spelling variant is in real web text |
| `results/<model>/pairs.csv` | every metric for each of the 35 language pairs, cosine and margin |
| `results/<model>/summary.json` | group results, model revision, library versions, tokenizer statistics |
| `results/leaderboard.csv` | all models and groups in one file |
| `archive/v1/` | the first version of this repo (bge-m3 only, pooled splits, fixed 0.75 line) and its results |

## Not run yet

These four are listed in `models.json` under `not_run`, with the reason. Pull requests welcome.

| Model | Why |
|---|---|
| `Alibaba-NLP/gte-multilingual-base` | its custom model code did not load with the pinned transformers version |
| `jinaai/jina-embeddings-v3` | its custom model code did not load with the pinned transformers version |
| `Snowflake/snowflake-arctic-embed-m-v2.0` | needs the `xformers` package |
| `google/embeddinggemma-300m` | gated model, licence not accepted on the machine that ran this |

API-only models (OpenAI, Cohere, Voyage, Gemini) are not included.

## Limits

Read these before quoting a number. More in [`docs/METHOD.md`](docs/METHOD.md).

- FLORES sentences are encyclopedic and carefully translated. Real news and social text will score worse.
- 1,012 candidates is a small pool. Against tens of thousands, ranking is harder.
- "Translation of" is a stricter match than "about the same event".
- Sorani is tested in Arabic script and Kurmanji in Latin script only. Other Kurdish varieties are not in FLORES-200.
- Where a model card leaves the prefix for symmetric tasks open, the choice in `models.json` is ours. Another choice may change that model's numbers.
- The spelling variants are applied to every matching letter of every sentence. Real text mixes spellings. The web corpus used for the counts holds almost no non-joiners, so it cannot show whether pages were typed with heh + non-joiner or bare heh.
- SONAR comes from the project that also made FLORES-200, and FLORES dev data was used in that project's model selection. Its score here may be higher than on other data. It was run through a community port of the encoder, and no published MTEB score was available to check it against.
- Qwen3-Embedding differs from MTEB's published numbers by 0.4 points on average (up to 1.7), most likely from a different instruction text.

## Background

This benchmark came out of building a multilingual news product that groups stories across languages. Version 1 measured one model; its results are kept in `archive/v1`.

## Cite

Citation details are in `CITATION.cff` (GitHub shows a "Cite this repository" button). Please also cite FLORES-200 (NLLB Team et al., 2022, arXiv 2207.04672). The spelling counts use FineWeb-2 (HuggingFaceFW/fineweb-2, ODC-By).

## Licence

Code: MIT. Result tables are derived from FLORES-200 and shared under CC BY-SA 4.0. See `results/README.md`.
