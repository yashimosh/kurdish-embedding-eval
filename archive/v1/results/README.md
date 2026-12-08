# Results

`bge-m3/` holds the run of 2026-11-12 (bge-m3 through ollama, text cut at 300 characters, threshold 0.75).

- `headline_all_pairs.csv`: every metric for the 15 FLORES pairs and the 3 news-corpus pairs, plus the equal-miss threshold for each.
- `flores_trunc_pairs.csv`, `flores_full_pairs.csv`: raw FLORES metrics, with and without the 300-character cut.
- `news_pairs.csv`: raw metrics for the Kurdish news corpus. Numbers only: no corpus text is included.
- `sensitivity_full_vs_300chars.csv`: the cut changes nothing to the third decimal.
- `summary_printout.txt`: console output of `summarise.py`.

Column names say `075` (for example `true_below_075`) because the run used 0.75. If you set `EVAL_THRESHOLD`, the values follow your threshold but the names do not change.

Licence: these numbers are derived from FLORES-200 (CC BY-SA 4.0) and from the Kurdish news parallel corpus (CC BY-NC-SA 4.0). They are shared under CC BY-SA 4.0 for the FLORES rows and CC BY-NC-SA 4.0 for the news rows.
