"""How common is non-standard Sorani spelling in real web text?

Counts, in the Sorani part of FineWeb-2 (HuggingFaceFW/fineweb-2, config ckb_Arab, licence ODC-By),
the letters that the spelling test in kemb/normalize.py swaps:
  yeh       Arabic yeh U+064A               against Kurdish yeh U+06CC
  kaf       Arabic kaf U+0643               against keheh U+06A9
  heh_zwnj  heh + zero-width non-joiner     against ae U+06D5
  heh       any heh U+0647                  against ae U+06D5
Standard text has some heh too (the consonant h): in FLORES Sorani, heh is 8% of heh + ae.
A much higher share means heh is being used for the vowel.
Also counts all zero-width non-joiners, to see whether the corpus kept them.

Usage: python tools/spelling_in_corpus.py <fineweb2 ckb parquet file> [out.json]     (needs pyarrow)
"""
import json, sys
import pyarrow.parquet as pq

PAIRS = {"yeh": ("ي", "ی"), "kaf": ("ك", "ک"),
         "heh_zwnj": ("ه‌", "ە"), "heh": ("ه", "ە")}
pf = pq.ParquetFile(sys.argv[1])
tot = {k: [0, 0] for k in PAIRS}
any_variant = {k: 0 for k in PAIRS}
mostly = {k: 0 for k in PAIRS}
pages = zwnj = 0
for batch in pf.iter_batches(batch_size=2000, columns=["text"]):
    for t in batch.column("text").to_pylist():
        pages += 1
        zwnj += t.count("‌")
        for k, (old, std) in PAIRS.items():
            a, b = t.count(old), t.count(std)
            tot[k][0] += a; tot[k][1] += b
            any_variant[k] += a > 0
            mostly[k] += (a + b >= 20 and a > b)
out = {"corpus": "FineWeb-2 ckb_Arab (train)", "pages": pages, "zero_width_non_joiners_total": zwnj, "letters": {}}
for k in PAIRS:
    a, b = tot[k]
    out["letters"][k] = {"variant_count": a, "standard_count": b, "variant_share_of_letters": a / (a + b),
                         "pages_with_any": any_variant[k] / pages, "pages_where_variant_is_the_majority": mostly[k] / pages}
print(json.dumps(out, indent=1))
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
