"""Diagnostic of the population (carries nothing): records of each learning type created by the cutoff and in force today,
found by bisection on the registry's search sorted by creation date; and the dates covered by the list of deleted records.
  python3 code/diag_population.py <inputs folder>
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S
from fetch_registry import get_json
from fetch import total_count
from population import load_records

inputs = sys.argv[1]
recs = load_records(inputs)
dels = sorted(r["node_headers"]["deleted_at"] for r in recs.values() if r["_source"] == "deleted" and r["node_headers"]["deleted_at"])
print("deleted records: deleted_at from", dels[0], "to", dels[-1])

def created(ptype, k):
    d = get_json(f"{S.REGISTRY}/search?@type={ptype}&sort_by=created_at&sort_order=asc&per_page=1&page={k}")
    return d[0]["node_headers"]["created_at"]

for ptype in ("ceterms:LearningOpportunityProfile", "ceterms:Course", "ceterms:LearningProgram"):
    total = total_count(f"{S.REGISTRY}/search?@type={ptype}&per_page=1")
    for cut in (S.CUTOFF,):
        lo, hi = 0, total  # number of records with created_at <= cut is in [lo, hi]
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if created(ptype, mid) <= cut:
                lo = mid
            else:
                hi = mid - 1
        print(f"{ptype}\tin force today {total}\tcreated by {cut} and in force today {lo}")
