# Method

## The question

A system that groups texts across languages (news clustering, deduplication, bitext mining, cross-lingual search) usually does it like this: embed both texts, compare the vectors, and link them when the score is at or above a line. This benchmark asks how well that works when one side is Kurdish:

1. **Ranking.** Is the real translation of a Kurdish sentence the nearest sentence in the other language?
2. **One line for all languages.** If the line is set where well-supported languages work, what happens to Kurdish pairs?
3. **Remedies.** How much do three cheap fixes help: margin scoring, a separate line per language pair, and spelling normalisation?

Ranking alone (what bitext-mining leaderboards report) hides question 2. A model can rank Kurdish translations first and still give them scores so low that a production threshold drops them.

## Data

[FLORES-200](https://github.com/facebookresearch/flores) (NLLB Team, 2022): the same sentences, translated by professionals into 200 languages. Sentence *i* in one language is the translation of sentence *i* in every other language.

- **dev** split, 997 sentences: used only to set lines (thresholds).
- **devtest** split, 1,012 sentences: every reported number.

Eleven languages:

| Role | Languages |
|---|---|
| Kurdish | Sorani (`ckb_Arab`, Arabic script), Kurmanji (`kmr_Latn`, Latin script) |
| Reference | English, Persian, Arabic, Turkish. The large languages Kurdish text is most often paired with. |
| Control | Urdu, Pashto, Uyghur, South Azerbaijani (Arabic script); North Azerbaijani (Latin script). Less-resourced languages of the wider region, to tell "Kurdish is hard" from "small languages are hard" and from "Arabic script is hard". |

Language pairs are grouped: *reference* (the 6 pairs among the four reference languages), *Sorani* (Sorani with each reference language, 4 pairs), *Kurmanji* (4 pairs), *Sorani to Kurmanji* (1 pair), and one group per control language (4 pairs each). A group's number is the plain mean over its pairs.

## Embedding

- Each model embeds each sentence once, with the settings in [`models.json`](../models.json). If a model wants a prefix or instruction, the same one is used on both sides, because the task is symmetric.
- Full sentences, no character cut. Model default maximum length. Vectors are L2-normalised, 32-bit floats.
- The model's Hugging Face revision and the library versions are saved in each `results/<model>/summary.json`.

## Scores

For a language pair, `S[i, j]` is the cosine between sentence *i* of language A and sentence *j* of language B.

- **cosine**: `S` itself.
- **margin**: the ratio margin of Artetxe and Schwenk (2019) with k = 4: `S[i, j]` divided by the average of (mean cosine of *i* to its 4 nearest in B) and (mean cosine of *j* to its 4 nearest in A). It is the standard fix for sentences, or whole languages, that sit close to everything.

## Per-query numbers

Each sentence searches the other language (both directions, so 2,024 queries per pair):

- `true`: score of its real translation
- `best_wrong`: highest score among the 1,011 sentences that are not its translation
- `rank`: number of wrong sentences scoring higher (a tie counts against the model)

## Metrics

| Metric | Definition |
|---|---|
| Accuracy@1, @5 | share of queries with `rank` 0, or under 5 |
| Missed (miss rate) at line *t* | share of queries with `true < t`. Real translations the system would not link. |
| False (false-link rate) at line *t* | share of queries with `best_wrong >= t`. Sentences that get at least one wrong link. |
| EER | the error at the line where missed = false. One number for how well real pairs separate from wrong neighbours. |
| AUROC | chance that a random real pair scores above a random query's best wrong neighbour |

Accuracy@1 with cosine is 1 minus the xSIM error rate used in the SONAR / NLLB papers; with margin it is 1 minus xSIM with margin scoring.

## Where the line goes

- **Global line** (table 3): one line per model and score type, set on dev at the equal-error point of the six reference pairs pooled. This imitates a system tuned on large languages and then given Kurdish.
- **Per-pair line** (table 4): set on dev at the equal-error point of that language pair. This is what you get if you have labelled data for every pair.

Both are then measured on devtest.

## Sorani spelling test

Sorani on the web is typed in more than one way. FLORES Sorani is clean standard Unicode. To test robustness, the Sorani side is rewritten by the small tables in [`kemb/normalize.py`](../kemb/normalize.py), one variant at a time:

| Variant | Rewrite | In real web text |
|---|---|---|
| Arabic kaf | keheh (U+06A9) → Arabic kaf (U+0643) | 29% of kaf letters; the majority form on 25% of pages |
| Arabic yeh | Kurdish yeh (U+06CC) → Arabic yeh (U+064A) | 1.1% of yeh letters; majority form on 1% of pages |
| Heh for e | ae (U+06D5) → heh (U+0647) | heh is 40% of heh + ae letters (8% in FLORES); heh outnumbers ae on 33% of pages |
| Heh + non-joiner for e | ae → heh + zero-width non-joiner | cannot be measured: see below |
| All three | kaf, yeh, heh + non-joiner together | a worst case, not a typical page |

The "real web text" column is counted on the Sorani part of FineWeb-2 (554,993 pages) by [`tools/spelling_in_corpus.py`](../tools/spelling_in_corpus.py); the output is `results/spelling_in_corpus.json`. That corpus contains almost no zero-width non-joiners (167 in total), so its text processing most likely removed them. It therefore cannot tell heh + non-joiner from bare heh. The heh share also includes Arabic and Persian words quoted in Kurdish pages, so it is an upper estimate of heh used for the vowel.

`to_standard` folds Arabic kaf, Arabic yeh, alef maksura, teh marbuta, heh doachashmee and heh + non-joiner back to standard letters and removes tatweel. It does not touch bare heh: the same letter writes the consonant h, and telling the two apart needs a dictionary.

A person who reads Sorani can read all variants, though the difference is visible in some positions. We report accuracy@1 for each variant.

## Checked against MTEB

Accuracy@1 with cosine, per pair and direction, is the same quantity as the `accuracy` field of MTEB's `FloresBitextMining` task. [`tools/compare_mteb.py`](../tools/compare_mteb.py) compares the two for every model that has published MTEB results. See [`VALIDATION.md`](VALIDATION.md).

## Uncertainty

95% intervals are percentile bootstrap intervals, 1,000 resamples of the 1,012 devtest sentences (seed 0). The same resampled sentences are used for both directions and all pairs of a group. The intervals cover sampling of sentences only: not other domains, not other candidate-pool sizes.

## Limits

- FLORES sentences are encyclopedic and carefully translated. Real news, social posts and short headlines will score differently, usually worse.
- A pool of 1,012 candidates is small. Against tens of thousands of candidates, ranking is harder and false links are more frequent.
- Translations are exact. "Two articles about the same event" is a looser match than "translation"; it is not measured here.
- Spelling variants are applied to every matching letter. Text that mixes spellings inside one page is not tested.
- SONAR was trained in the project that created FLORES-200, which used FLORES dev data for model selection, and it is run here through a community port (`cointegrated/SONAR_200_text_encoder`) with no published MTEB score to check against. Treat its numbers as an upper estimate.
- Kurmanji is tested in Latin script only, Sorani in Arabic script only (what FLORES has). Zazaki, Gorani and Southern Kurdish are not covered: FLORES-200 does not include them.
- Prefix and instruction choices are ours where a model card leaves the symmetric case open. They are listed in `models.json`; a different choice may change a model's numbers.
- Models are run at 32-bit precision through sentence-transformers. API-only models are not included yet.

## Related work

- **MTEB** (Muennighoff et al., 2023, arXiv 2210.07316) and **MMTEB** (Enevoldsen et al., 2025, arXiv 2502.13595) include FLORES bitext mining with both Kurdish varieties and report ranking scores. This benchmark reproduces those scores ([`VALIDATION.md`](VALIDATION.md)) and adds the threshold view, the controls, the remedies and the spelling test, on a small fixed language set.
- **FLORES-200 / NLLB**: NLLB Team et al., 2022, "No Language Left Behind", arXiv 2207.04672.
- **SONAR**: Duquenne, Schwenk and Sagot, 2023, arXiv 2308.11466.
- **Margin scoring**: Artetxe and Schwenk, 2019, "Margin-based Parallel Corpus Mining with Neural Machine Translation", arXiv 1811.01136.
- **xSIM / xSIM++**: Chen et al., 2023, arXiv 2306.12907, a proxy for bitext mining quality in low-resource languages.
- **KurdSTS** (2025, arXiv 2510.02336): a Sorani semantic-similarity dataset; monolingual, complementary to this cross-lingual test.
- **Kurdish news parallel corpus**: Ahmadi, Hassani and Jaff, 2020, arXiv 2010.01554. Used in v1 of this repo (`archive/v1`).
- **FineWeb-2**: the multilingual web corpus `HuggingFaceFW/fineweb-2` (ODC-By), used here only to count spelling variants.
