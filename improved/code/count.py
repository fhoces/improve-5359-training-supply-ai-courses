"""Clean text, match the AI keywords, count AI-related records and their share."""
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S
from keywords import read_ai_keywords


def clean(s, lowercase=None, collapse=None):
    lowercase = S.LOWERCASE if lowercase is None else lowercase
    collapse = S.COLLAPSE_SPACE if collapse is None else collapse
    if lowercase:
        s = s.lower()
    s = "".join(ch for ch in s if not unicodedata.category(ch).startswith("P"))
    if collapse:
        s = re.sub(r"\s+", " ", s).strip()
    return s


def keyword_list(text_path, lowercase=None):
    drop = {clean(k, True) for k in S.DROP_KEYWORDS}
    kws = []
    for k, counts in read_ai_keywords(text_path):
        ck = clean(k, lowercase)
        if clean(k, True) in drop or not ck:
            continue
        kws.append((k, ck, counts))
    return kws


def matcher(kws, mode=None):
    mode = mode or S.MATCH
    if mode == "substring":
        return lambda text: [k for k, ck, _ in kws if ck in text]
    if mode == "word":
        pats = [(k, re.compile(r"(?<!\w)" + re.escape(ck) + r"(?!\w)")) for k, ck, _ in kws]
        return lambda text: [k for k, p in pats if p.search(text)]
    sys.exit(f"STOP: unknown MATCH {mode}")


def count(records, kws, mode=None, lowercase=None):
    m = matcher(kws, mode)
    hits_by_kw = {k: 0 for k, _, _ in kws}
    n_ai = 0
    for _, text in records:
        hits = m(clean(text, lowercase))
        if hits:
            n_ai += 1
            for k in set(hits):
                hits_by_kw[k] += 1
    n = len(records)
    return n_ai, n, (100.0 * n_ai / n if n else float("nan")), hits_by_kw
