"""Independent recount of the population on the downloaded files, written in the second check.

  python3 -I test/test_population.py <inputs folder>

Reads the raw pages without the code of code/population.py, applies the date rule of log/frozen.txt and compares the set of
records with the one the chain uses. A record dropped or added in silence (for example the records deleted after the cutoff)
makes it fail.
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import settings as S
from population import population

inputs = sys.argv[1]
ids, deleted_since = set(), set()
for name in ("active", "deleted"):
    for f in sorted(glob.glob(os.path.join(inputs, name, "page-*.json"))):
        for e in json.load(open(f)):
            if e["envelope_ctdl_type"] != S.POPULATION_TYPE:
                continue
            h = e["node_headers"]
            if h["created_at"] <= S.CUTOFF and (h.get("deleted_at") is None or h["deleted_at"] > S.CUTOFF):
                ids.add(e["envelope_id"])
                if h.get("deleted_at") is not None:
                    deleted_since.add(e["envelope_id"])
chain = {eid for eid, _ in population(inputs, S.CUTOFF, S.TEXT_AT)[0]}
ok = chain == ids and deleted_since <= chain
print(f"recount {len(ids)} (deleted since the cutoff {len(deleted_since)}); chain {len(chain)}; "
      f"only in recount {len(ids - chain)}; only in chain {len(chain - ids)}: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
