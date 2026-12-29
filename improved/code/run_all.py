"""One command for the whole chain, from the downloaded registry files to the share of AI-related US training records.

  python3 code/run_all.py <inputs folder> <report text file> [<out folder>]

<inputs folder> holds active/, deleted/ and revisions/ as written by code/fetch_registry.py.
<report text file> is the text of the report, from which Annex B, Table A B.2 (the AI keywords) is read.
Writes out/main.txt, out/checks.txt, out/choices.tsv, out/keywords-us.tsv, out/diagnostics.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S
from count import keyword_list, count
from population import population

if len(sys.argv) < 3:
    sys.exit(__doc__)
inputs, text_path = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
os.makedirs(out, exist_ok=True)
if not os.path.exists(text_path):
    sys.exit(f"STOP: report text not found: {text_path}")

kws = keyword_list(text_path)
stats = {}
recs, _ = population(inputs, S.CUTOFF, S.TEXT_AT, stats=stats)
n_ai, n, share, by_kw = count(recs, kws)

with open(os.path.join(out, "main.txt"), "w") as f:
    f.write(f"keywords used\t{len(kws)}\npopulation\t{n}\nai_records\t{n_ai}\nshare_percent\t{share:.4f}\n"
            f"records with text from the revision in force at the cutoff\t{stats['revision_used']}\n"
            f"records whose revision the registry does not serve (last stored text used)\t{stats['revision_unavailable']}\n")

# keyword hits in the US against the US column of Table A B.2 (diagnostic)
with open(os.path.join(out, "keywords-us.tsv"), "w") as f:
    f.write("keyword\tours\tprinted_us\n")
    for k, ck, c in kws:
        if by_kw[k] or c["United States"]:
            f.write(f"{k}\t{by_kw[k]}\t{c['United States']}\n")


def within(x, target, pct=4.0):
    return abs(x - target) <= pct / 100 * abs(target)


checks = [
    ("share of AI-related records, percent (main)", share, 0.6,
     within(share, 0.6) and round(share, 1) == 0.6),
    ("AI-related records (side)", n_ai, 189, within(n_ai, 189)),
    ("population of records (side)", n, 32307, within(n, 32307)),
    ("keyword hits summed over keywords (diagnostic, carries nothing)", sum(by_kw.values()),
     sum(c["United States"] for _, _, c in kws), None),
]
with open(os.path.join(out, "checks.txt"), "w") as f:
    for name, ours, target, ok in checks:
        tag = "diagnostic" if ok is None else ("passed" if ok else "failed")
        line = f"{name}\tours {ours:.4f}\tprinted {target}\t{tag}" if isinstance(ours, float) else \
               f"{name}\tours {ours}\tprinted {target}\t{tag}"
        f.write(line + "\n")
        print(line)

with open(os.path.join(out, "choices.tsv"), "w") as f:
    f.write("switch\tvalue\tplace in the report\n")
    for k, place in [("POPULATION_TYPE", "page 20, only learning opportunities are used"),
                     ("CUTOFF", "page 20, exported in November 2023 (day not printed)"),
                     ("TEXT_AT", "page 20, export date; our rebuild from the registry's record history"),
                     ("FIELDS", "page 20, Table 2.1, title and description"),
                     ("LOWERCASE", "page 20, conversion to lowercase"),
                     ("COLLAPSE_SPACE", "not printed; our choice"),
                     ("MATCH", "page 21, the wind/window passage implies substring search"),
                     ("DROP_KEYWORDS", "page 21, bee colony removed")]:
        f.write(f"{k}\t{getattr(S, k)}\t{place}\n")
    f.write("DUPLICATES\tkept\tpage 20\nLIFECYCLE\tno filter\tnot printed\n")
    f.write("REVISION_NOT_SERVED\tlast stored text of the record\tnot printed; the registry does not serve old versions of deleted records (frozen note, added line)\n")

# diagnostics, marked as such: each changes one switch
diag = []
for label, cut, text_at, mode in [("cutoff 1 November 2023", S.CUTOFF_DIAGNOSTIC, S.TEXT_AT, S.MATCH),
                                  ("today's text in place of the text at the cutoff", S.CUTOFF, "current", S.MATCH),
                                  ("whole-word match in place of substring", S.CUTOFF, S.TEXT_AT, "word")]:
    r, _ = population(inputs, cut, text_at)
    a, m, s, _ = count(r, kws, mode)
    diag.append(f"{label}\tpopulation {m}\tAI {a}\tshare {s:.4f}")
r, _ = population(inputs, "9999-12-31T00:00:00Z", "current")
a, m, s, _ = count(r, kws)
diag.append(f"records in force today, today's text (no date rule)\tpopulation {m}\tAI {a}\tshare {s:.4f}")
with open(os.path.join(out, "diagnostics.txt"), "w") as f:
    f.write("Diagnostics, carry nothing. Each changes one switch of the frozen choices.\n" + "\n".join(diag) + "\n")
print("\n".join(diag))
