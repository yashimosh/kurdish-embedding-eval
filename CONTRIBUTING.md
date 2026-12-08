# Contributing

## Add a model

1. Add an entry to `models.json`:
   ```json
   {"name": "short-name", "id": "org/model-on-hugging-face", "params_m": 300}
   ```
   Optional fields: `prefix` (text put before every sentence, both sides), `trust_remote_code`, `encode_kwargs`, `batch_size`, `max_seq_length`, `backend` (`sentence-transformers` by default, or `ollama`, `sonar`).
2. Run it (one GPU, a few minutes):
   ```bash
   kemb run --model short-name
   kemb report
   ```
3. Open a pull request with `models.json`, `results/short-name/` and the rebuilt `results/LEADERBOARD.md`, `results/leaderboard.csv` and `results/figures/`.

If the model card recommends a different prefix or instruction for symmetric tasks than the one you used, say so in the pull request.

API-only models: write a small backend in `kemb/backends.py` (a class with `encode(texts, lang_code)` that returns one vector per sentence) and register it in `BACKENDS`.

## Change the method

Open an issue first. The protocol in `docs/METHOD.md` is fixed within a major version so that results stay comparable. A change that alters numbers means re-running every model.

## Corrections

If you read Kurdish and see a mistake in the spelling tables in `kemb/normalize.py`, or know a spelling variant that should be tested, please open an issue. Each table line is one substitution, so a fix is one line.

## Tests

```bash
pip install -e ".[test]"
pytest -q
```

The tests cover the metric code and the spelling tables. They need numpy only.
