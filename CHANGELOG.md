# Changelog

## Unreleased

- Licence of the code changed from MIT to Apache-2.0 (adds `NOTICE`). Release 2.0.0 was published under MIT and stays so.

## 2.0.0 (2026-12-08)

- Rebuilt as a benchmark: `kemb` package and command, model registry, auto-built leaderboard and figures.
- 13 models (16 settings), 11 languages including five control languages.
- Protocol: thresholds set on FLORES-200 dev, numbers on devtest, 95% bootstrap intervals.
- Cosine and ratio-margin scoring; one shared threshold and per-pair thresholds.
- Sorani spelling test, one variant at a time, with counts from 554,993 FineWeb-2 pages.
- Checked against MTEB's published FloresBitextMining scores (`docs/VALIDATION.md`).
- Model revisions pinned; licences listed.
- 13 tests, including the whole scoring and report path on made-up vectors.

## 1.0.0 (2026-11-27)

- One model (bge-m3), six languages, pooled FLORES-200 splits, fixed 0.75 threshold, plus the Kurdish news parallel corpus. Kept in `archive/v1`.
