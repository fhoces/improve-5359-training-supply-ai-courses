"""Planted errors on the real inputs: each must change the result of the frozen chain.

  python3 -I test/planted.py <inputs folder> <report text file>
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import settings as S
from count import keyword_list, count
from population import population

inputs, text_path = sys.argv[1], sys.argv[2]
kws = keyword_list(text_path)
base_recs, _ = population(inputs, S.CUTOFF, S.TEXT_AT)
base = count(base_recs, kws)[:3]
print("frozen chain: AI", base[0], "population", base[1], "share %.4f" % base[2])

planted = {
    "wrong filter: no date rule (records in force today)": lambda: count(population(inputs, "9999-12-31T00:00:00Z", "current")[0], kws),
    "wrong type: ceterms:Course": lambda: count(population(inputs, S.CUTOFF, "current", ptype="ceterms:Course",
                                                           require_revisions=False)[0], kws),
    "wrong field: title only": lambda: count(population(inputs, S.CUTOFF, S.TEXT_AT, fields=["ceterms:name"])[0], kws),
    "wrong cleaning: case-sensitive": lambda: count(base_recs, keyword_list(text_path, lowercase=False), lowercase=False),
}
fails = 0
for name, f in planted.items():
    r = f()[:3]
    moved = (r[0], r[1]) != (base[0], base[1])
    print(("CAUGHT " if moved else "MISSED ") + f"{name}: AI {r[0]} population {r[1]} share {r[2]:.4f}")
    fails += 0 if moved else 1
sys.exit(1 if fails else 0)
