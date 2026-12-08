"""Command line.

  kemb list                                   models in models.json
  kemb embed  --model KEY [--data DIR] [--out DIR]     sentences -> vectors (needs the model libraries)
  kemb score  --model KEY [--out DIR] [--results DIR]  vectors -> result tables (numpy only)
  kemb run    --model KEY ...                          embed, then score
  kemb report [--results DIR]                          rebuild the leaderboard and figures from all results

A model that is not in models.json can be given inline:
  kemb run --model my-model --id org/name [--prefix "query: "] [--trust-remote-code]
"""
import argparse
import json
import os
import sys
import time

from . import data
from .normalize import VARIANTS

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def registry(path=None):
    with open(path or os.path.join(HERE, "models.json"), encoding="utf-8") as f:
        return {m["name"]: m for m in json.load(f)["models"]}


def spec_for(args):
    reg = registry(args.models)
    if args.model in reg:
        return dict(reg[args.model])
    if not args.id:
        sys.exit(f"'{args.model}' is not in models.json; pass --id org/name to run it anyway.")
    spec = {"name": args.model, "id": args.id, "backend": args.backend}
    if args.prefix:
        spec["prefix"] = args.prefix
    if args.trust_remote_code:
        spec["trust_remote_code"] = True
    return spec


def cmd_embed(args):
    import numpy as np
    from . import backends
    spec = spec_for(args)
    probe = os.path.join(os.path.expanduser(args.data), "devtest", "ckb_Arab.devtest")
    if not os.path.exists(probe):
        sys.exit(f"FLORES-200 not found at {args.data}/ . Get it (25 MB) with:\n  mkdir -p data && curl -sL "
                 "https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz | tar xz -C data")
    out = os.path.join(args.out, spec["name"])
    os.makedirs(os.path.join(out, "emb"), exist_ok=True)
    t0 = time.time()
    be = backends.make(spec, device=args.device)
    meta = {**spec, "token_stats": {}, "versions": versions(), "revision": spec.get("revision") or revision(spec)}
    for split in data.SPLITS:
        for key in data.KEY.values():
            texts = data.load(args.data, key, split)
            jobs = [(None, texts)]
            if key == "ckb":
                jobs += [(v, [fn(t) for t in texts]) for v, fn in VARIANTS.items()]
            for variant, tx in jobs:
                path = os.path.join(out, "emb", f"{split}.{key}" + (f".{variant}" if variant else "") + ".npy")
                if os.path.exists(path) and not args.force:
                    continue
                E = be.encode(tx, data.CODE[key])
                assert E.shape[0] == len(tx) and np.isfinite(E).all(), path
                np.save(path, E.astype(np.float32))
                print(f"{spec['name']} {split} {key} {variant or ''} {E.shape}", flush=True)
            if split == "devtest" and hasattr(be, "token_stats"):
                try:
                    meta["token_stats"][key] = be.token_stats(texts, data.CODE[key])
                    if key == "ckb":
                        meta["token_stats"]["ckb.legacy"] = be.token_stats(jobs[2][1], data.CODE[key])
                except Exception as e:      # some custom tokenizers do not expose this
                    meta["token_stats"][key] = {"error": str(e)[:200]}
    meta["dim"] = int(E.shape[1])
    meta["embed_seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(out, "meta.json"), "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)


def cmd_score(args):
    from . import score
    spec = spec_for(args)
    out = os.path.join(args.out, spec["name"])
    if not os.path.exists(os.path.join(out, "meta.json")):
        sys.exit(f"No vectors for '{spec['name']}' in {out}/ . Run first:  kemb embed --model {spec['name']}")
    with open(os.path.join(out, "meta.json")) as f:
        meta = json.load(f)
    meta = {**meta, **spec}              # settings come from models.json; measurements from the embed step
    meta.pop("embed_seconds", None)      # timing differs on every run; it stays in out/ only
    rows, summary = score.score_model(out)
    score.write(args.results, spec["name"], rows, summary, meta)
    g = summary["groups"]["cosine"]
    print(f"{spec['name']}: acc@1 reference {g['reference']['acc1']:.3f} | sorani {g['sorani']['acc1']:.3f} "
          f"| kurmanji {g['kurmanji']['acc1']:.3f} | sorani-kurmanji {g['sorani_kurmanji']['acc1']:.3f}")


def versions():
    out = {"python": sys.version.split()[0]}
    for m in ("numpy", "torch", "transformers", "sentence_transformers"):
        try:
            out[m] = __import__(m).__version__
        except Exception:
            pass
    return out


def revision(spec):
    if spec.get("backend", "sentence-transformers") == "ollama":
        return None
    try:
        from huggingface_hub import HfApi
        return HfApi().model_info(spec["id"]).sha
    except Exception:
        return None


def main(argv=None):
    p = argparse.ArgumentParser(prog="kemb", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["list", "embed", "score", "run", "report"])
    p.add_argument("--model")
    p.add_argument("--id")
    p.add_argument("--backend", default="sentence-transformers")
    p.add_argument("--prefix")
    p.add_argument("--trust-remote-code", action="store_true")
    p.add_argument("--models", help="path to a models.json (default: the one in this repo)")
    p.add_argument("--data", default="data/flores200_dataset")
    p.add_argument("--out", default="out", help="where vectors are kept (not committed)")
    p.add_argument("--results", default="results")
    p.add_argument("--device")
    p.add_argument("--force", action="store_true")
    a = p.parse_args(argv)
    if a.command == "list":
        for k, m in registry(a.models).items():
            print(f"{k:28} {m['id']}")
        return
    if a.command == "report":
        from . import report
        return report.build(a.results)
    if not a.model:
        sys.exit("--model is required")
    if a.command in ("embed", "run"):
        cmd_embed(a)
    if a.command in ("score", "run"):
        cmd_score(a)


if __name__ == "__main__":
    main()
