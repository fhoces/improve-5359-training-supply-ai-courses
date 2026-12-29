"""Read the AI keyword list (Annex B, Table A B.2 of the report) from the report's text file at run time.

The table has one block per keyword: the keyword on one line, then four counts in the order of the column heads
(Australia, United States, Singapore, Germany). The heads are read from the file and checked on every page.
"""
import re
import sys

COUNTRIES = ["Australia", "United States", "Singapore", "Germany"]


def read_ai_keywords(text_path):
    lines = [l.strip() for l in open(text_path, encoding="utf-8")]
    starts = [i for i, l in enumerate(lines) if l.startswith("Table A B.2. AI keywords")]
    # the first hit is the table of contents; the table itself is the last hit
    i = starts[-1] + 1
    rows, heads_seen = [], 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("Note: Keyword list"):
            break
        if l == "Keyword":
            heads = lines[i + 1:i + 5]
            if heads != COUNTRIES:
                sys.exit(f"STOP: unexpected column heads {heads}")
            heads_seen += 1
            i += 5
            continue
        if l.startswith("=== PAGE"):
            # page marker, page number, running head: skip to the line after the running head
            j = i + 1
            while j < len(lines) and "TRAINING SUPPLY FOR THE GREEN AND AI TRANSITIONS" not in lines[j]:
                j += 1
            if j - i > 4:
                sys.exit(f"STOP: no running head after the page marker {l!r}")
            i = j + 1
            continue
        if l == "":
            i += 1
            continue
        # a keyword line followed by four integer lines
        nums = lines[i + 1:i + 5]
        if len(nums) == 4 and all(re.fullmatch(r"\d{1,3}( \d{3})*", n) for n in nums):
            rows.append((l, dict(zip(COUNTRIES, (int(n.replace(" ", "")) for n in nums)))))
            i += 5
            continue
        sys.exit(f"STOP: cannot read the table near: {l!r} {nums}")
    if heads_seen == 0 or not rows:
        sys.exit("STOP: table A B.2 not found")
    return rows


if __name__ == "__main__":
    rows = read_ai_keywords(sys.argv[1])
    print(len(rows), "keywords")
    for k, c in rows:
        print(f"{k}\t" + "\t".join(str(c[x]) for x in COUNTRIES))
