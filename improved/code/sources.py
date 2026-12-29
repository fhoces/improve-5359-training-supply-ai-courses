"""Write <inputs>/SOURCES.tsv: file, public address, date fetched, sha256.  python3 code/sources.py <inputs folder>"""
import datetime, glob, hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S

inputs = sys.argv[1]
rows = []
q = {"active": f"search?@type={S.POPULATION_TYPE}&sort_by=created_at&sort_order=asc",
     "deleted": "envelopes?include_deleted=only&sort_by=created_at&sort_order=asc"}
for name in ("active", "deleted"):
    for f in sorted(glob.glob(os.path.join(inputs, name, "page-*.json"))):
        page = int(os.path.basename(f)[5:9])
        rows.append((f, f"{S.REGISTRY}/{q[name]}&per_page={S.PER_PAGE}&page={page}"))
for f in sorted(glob.glob(os.path.join(inputs, "revisions", "*.json"))):
    env, rev = os.path.basename(f)[:-5].split("_")
    rows.append((f, f"{S.REGISTRY}/envelopes/{env}/revisions/{rev}"))
with open(os.path.join(inputs, "SOURCES.tsv"), "w") as out:
    out.write("file\taddress\tdate\tsha256\n")
    out.write("(report text, not in this folder)\thttps://doi.org/10.1787/7600d16d-en (Annex B, Table A B.2)\t\t\n")
    for f, url in rows:
        d = datetime.date.fromtimestamp(os.path.getmtime(f)).isoformat()
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        out.write(f"{os.path.relpath(f, inputs)}\t{url}\t{d}\t{h}\n")
print(len(rows), "files listed")
