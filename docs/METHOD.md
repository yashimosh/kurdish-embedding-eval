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

Sorani on the web is typed in more than one way. FLORES Sorani is clean standard Unicode. To test robustness, the Sorani side is rewritten by two small tables in [`kemb/normalize.py`](../kemb/normalize.py):

- **standard**: fold Arabic yeh, kaf, alef maksura, teh marbuta, heh doachashmee, and heh + zero-width non-joiner into the standard Kurdish letters; remove tatweel.
- **Arabic keyboard**: the reverse for the three most frequent letters: Kurdish yeh → Arabic yeh, keheh → Arabic kaf, ae → heh + zero-width non-joiner.

A person reads all three versions as the same text. We report accuracy@1 for each, and the cosine between the standard and the Arabic-keyboard spelling of the same sentence.

## Uncertainty

95% intervals are percentile bootstrap intervals, 1,000 resamples of the 1,012 devtest sentences (seed 0). The same resampled sentences are used for both directions and all pairs of a group. The intervals cover sampling of sentences only: not other domains, not other candidate-pool sizes.

## Limits

- FLORES sentences are encyclopedic and carefully translated. Real news, social posts and short headlines will score differently, usually worse.
- A pool of 1,012 candidates is small. Against tens of thousands of candidates, ranking is harder and false links are more frequent.
- Translations are exact. "Two articles about the same event" is a looser match than "translation"; it is not measured here.
- One Sorani spelling perturbation is tested. Text that also drops the non-joiner at word ends, or mixes spellings inside one text, is not.
- Kurmanji is tested in Latin script only, Sorani in Arabic script only (what FLORES has). Zazaki, Gorani and Southern Kurdish are not covered: FLORES-200 does not include them.
- Prefix and instruction choices are ours where a model card leaves the symmetric case open. They are listed in `models.json`; a different choice may change a model's numbers.
- Models are run at 32-bit precision through sentence-transformers. API-only models are not included yet.

## Related work

- **MTEB / MMTEB** (Muennighoff et al., 2023; Enevoldsen et al., 2025) include FLORES bitext mining with both Kurdish varieties and report ranking scores. This benchmark adds the threshold view, the controls, the remedies and the spelling test, on a small fixed language set.
- **Margin scoring**: Artetxe and Schwenk, 2019, "Margin-based Parallel Corpus Mining with Neural Machine Translation".
- **xSIM / xSIM++**: Chen et al., 2023, a proxy for bitext mining quality in low-resource languages.
- **KurdSTS** (2025, arXiv 2510.02336): a Sorani semantic-similarity dataset; monolingual, complementary to this cross-lingual test.
- **Kurdish news parallel corpus**: Ahmadi, Hassani and Jaff, 2020, arXiv 2010.01554. Used in v1 of this repo (`archive/v1`).
