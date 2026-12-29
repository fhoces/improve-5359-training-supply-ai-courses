"""Download the inputs from Credential Engine's public registry (no key, no sign-in).

  python3 code/fetch_registry.py <inputs folder> pages
  python3 code/fetch_registry.py <inputs folder> revisions

pages:      every record now in force of the population type (search, sorted by creation date), and every deleted
            envelope (all types; filtered later). Raw pages are kept as downloaded.
revisions:  for each record of the population at CUTOFF that changed after CUTOFF, the revision in force at CUTOFF.
Each file is written once; a file already there is not fetched again (so the step can resume).
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S
from population import load_records, at_cutoff_revision, in_population, unavailable


import fetch as sf


def get_json(url, tries=4, allow_404=False):
    for k in range(tries):
        code, final, body = sf.fetch(url, max_time=180)
        if allow_404 and code == "404":
            return None
        if code == "200" and body:
            try:
                return json.loads(body)
            except ValueError:
                pass
        time.sleep(5 * (k + 1))
    sys.exit(f"STOP: no answer from {url} (last code {code})")


def fetch_pages(inputs, name, query):
    folder = os.path.join(inputs, name)
    os.makedirs(folder, exist_ok=True)
    page = 1
    while True:
        f = os.path.join(folder, f"page-{page:04d}.json")
        if not os.path.exists(f):
            url = f"{S.REGISTRY}/{query}&per_page={S.PER_PAGE}&page={page}"
            d = get_json(url)
            json.dump(d, open(f, "w"))
            time.sleep(0.5)
        d = json.load(open(f))
        print(name, page, len(d), flush=True)
        if len(d) < S.PER_PAGE:
            break
        page += 1


def fetch_revisions(inputs, reverse=False):
    folder = os.path.join(inputs, "revisions")
    os.makedirs(folder, exist_ok=True)
    recs = load_records(inputs)
    todo = []
    for r in recs.values():
        if in_population(r, S.CUTOFF) or in_population(r, S.CUTOFF_DIAGNOSTIC):
            for cut in (S.CUTOFF, S.CUTOFF_DIAGNOSTIC):
                url = at_cutoff_revision(r, cut)
                if url:
                    todo.append(url)
    todo = sorted(set(todo), reverse=reverse)
    print("revisions to fetch:", len(todo), flush=True)
    for n, url in enumerate(todo, 1):
        f = os.path.join(folder, url.strip("/").split("/envelopes/")[1].replace("/revisions/", "_") + ".json")
        if os.path.exists(f) or url in unavailable(inputs):
            continue
        d = get_json("https://credentialengineregistry.org" + url, allow_404=True)
        if d is None:
            # the registry does not serve revisions of deleted records (log/frozen.txt, added line)
            with open(os.path.join(folder, "unavailable.tsv"), "a") as u:
                u.write(url + "\t404\n")
            continue
        json.dump(d, open(f, "w"))
        if n % 200 == 0:
            print("revisions", n, "of", len(todo), flush=True)
        time.sleep(0.2)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    inputs, step = sys.argv[1], sys.argv[2]
    if step == "pages":
        fetch_pages(inputs, "active", f"search?@type={S.POPULATION_TYPE}&sort_by=created_at&sort_order=asc")
        fetch_pages(inputs, "deleted", "envelopes?include_deleted=only&sort_by=created_at&sort_order=asc")
    elif step == "revisions":
        fetch_revisions(inputs, reverse="--reverse" in sys.argv)
    else:
        sys.exit("step must be pages or revisions")
