"""Unit tests on small hand-made records. Run: python3 -I test/test_units.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from count import clean, matcher, count
from population import in_population, at_cutoff_revision, record_text

T = "LearningOpportunityProfile"
fails = 0


def check(name, cond):
    global fails
    print(("PASS " if cond else "FAIL ") + name)
    fails += 0 if cond else 1


# cleaning: lowercase, punctuation deleted, white space collapsed
check("clean", clean("Intro to Machine-Learning!\n\n (AI)") == "intro to machinelearning ai")
kws = [("Machine Learning", "machine learning", {}), ("BERT*", "bert", {}), ("Cyber-Physical Systems", "cyberphysical systems", {})]
sub, word = matcher(kws, "substring"), matcher(kws, "word")
check("substring finds inside a word", sub(clean("Robert Smith teaches")) == ["BERT*"])
check("word match does not", word(clean("Robert Smith teaches")) == [])
check("hyphenated keyword", sub(clean("Cyber-physical systems lab")) == ["Cyber-Physical Systems"])
check("no match", sub(clean("Welding I")) == [])

# the date rule
def env(created, deleted=None, hist=None, ctype="ceterms:" + T):
    return {"envelope_ctdl_type": ctype, "node_headers": {"created_at": created, "deleted_at": deleted,
                                                         "revision_history": hist or []}}
cut = "2023-11-30T23:59:59Z"
check("created before, alive", in_population(env("2022-01-01T00:00:00Z"), cut, "ceterms:" + T))
check("created after", not in_population(env("2024-01-01T00:00:00Z"), cut, "ceterms:" + T))
check("deleted before cutoff", not in_population(env("2022-01-01T00:00:00Z", "2023-05-01T00:00:00Z"), cut, "ceterms:" + T))
check("deleted after cutoff", in_population(env("2022-01-01T00:00:00Z", "2024-05-01T00:00:00Z"), cut, "ceterms:" + T))
check("other type", not in_population(env("2022-01-01T00:00:00Z", ctype="ceterms:Course"), cut, "ceterms:" + T))

# revision in force at the cutoff
h = [{"created_at": "2021-01-01T00:00:00Z", "head": False, "url": "/ce-registry/envelopes/a/revisions/1"},
     {"created_at": "2023-06-01T00:00:00Z", "head": False, "url": "/ce-registry/envelopes/a/revisions/2"},
     {"created_at": "2025-01-01T00:00:00Z", "head": True, "url": "/ce-registry/envelopes/a"}]
check("revision in force", at_cutoff_revision(env("2021-01-01T00:00:00Z", hist=h), cut) == "/ce-registry/envelopes/a/revisions/2")
check("head in force", at_cutoff_revision(env("2021-01-01T00:00:00Z", hist=h[:2] + [dict(h[2], created_at="2023-07-01T00:00:00Z")]), cut) is None)

# record text: title and description, language maps
e = {"envelope_ceterms_ctid": "ce-1", "decoded_resource": {"@graph": [
    {"ceterms:ctid": "ce-1", "ceterms:name": {"en-US": "Data Mining"}, "ceterms:description": {"en-US": "Learn things."}}]}}
check("record text", record_text(e) == "Data Mining Learn things.")
check("title only differs", record_text(e, ["ceterms:name"]) == "Data Mining")

# counting
n_ai, n, share, _ = count([("a", "machine learning 101"), ("b", "welding"), ("c", "Herbert's class"), ("d", "x")], kws)
check("count and share", (n_ai, n, share) == (2, 4, 50.0))
sys.exit(1 if fails else 0)
