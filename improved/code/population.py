"""The population of registry records at a cutoff date, and the text of each record at that date."""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S


def load_records(inputs):
    """All envelopes of the active and deleted pages, by envelope id. Stops when a page folder is missing."""
    recs = {}
    for name in ("active", "deleted"):
        files = sorted(glob.glob(os.path.join(inputs, name, "page-*.json")))
        if not files:
            sys.exit(f"STOP: no pages in {os.path.join(inputs, name)}; run code/fetch_registry.py first")
        for f in files:
            for e in json.load(open(f)):
                e["_source"] = name
                old = recs.get(e["envelope_id"])
                if old is not None and old["_source"] != name:
                    # the same envelope in both lists: keep the deleted copy, which carries deleted_at
                    if name != "deleted":
                        continue
                recs[e["envelope_id"]] = e
    return recs


def in_population(r, cut, ptype=None):
    ptype = ptype or S.POPULATION_TYPE
    if r.get("envelope_ctdl_type") != ptype:
        return False
    h = r["node_headers"]
    if h["created_at"] > cut:
        return False
    d = h.get("deleted_at")
    return d is None or d > cut


def at_cutoff_revision(r, cut):
    """The url of the revision in force at `cut`, or None when the record's present state is the one in force."""
    hist = r["node_headers"].get("revision_history") or []
    before = [x for x in hist if x["created_at"] <= cut]
    if not before:
        return None
    last = before[-1]
    if last.get("head") and r["node_headers"].get("deleted_at") is None:
        return None
    if len(before) == len(hist) and r["node_headers"].get("deleted_at") is None:
        return None
    return last["url"] if "/revisions/" in last["url"] else None


def main_node(envelope):
    res = envelope.get("decoded_resource") or {}
    graph = res.get("@graph") or [res]
    ctid = envelope.get("envelope_ceterms_ctid")
    for g in graph:
        if g.get("ceterms:ctid") == ctid:
            return g
    return graph[0] if graph else {}


def field_text(node, field):
    v = node.get(field)
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    if isinstance(v, dict):
        return " ".join(str(x) for x in v.values() if isinstance(x, str))
    if isinstance(v, list):
        return " ".join(field_text({"x": x}, "x") for x in v)
    return ""


def record_text(envelope, fields=None):
    node = main_node(envelope)
    return " ".join(field_text(node, f) for f in (fields or S.FIELDS))


def revision_file(inputs, url):
    return os.path.join(inputs, "revisions",
                        url.strip("/").split("/envelopes/")[1].replace("/revisions/", "_") + ".json")


_UNAV = {}


def unavailable(inputs):
    """Revision urls the registry answered with 404 (revisions of deleted records)."""
    if inputs not in _UNAV:
        f = os.path.join(inputs, "revisions", "unavailable.tsv")
        _UNAV[inputs] = {l.split("\t")[0] for l in open(f)} if os.path.exists(f) else set()
    return _UNAV[inputs]


def population(inputs, cut, text_at, ptype=None, fields=None, require_revisions=True, stats=None):
    """List of (envelope id, text) for the population at `cut`."""
    out, missing = [], 0
    stats = stats if stats is not None else {}
    stats.update(revision_used=0, revision_unavailable=0)
    for eid, r in load_records(inputs).items():
        if not in_population(r, cut, ptype):
            continue
        env = r
        if text_at == "revision":
            url = at_cutoff_revision(r, cut)
            if url:
                f = revision_file(inputs, url)
                if os.path.exists(f):
                    env = json.load(open(f))
                    stats["revision_used"] += 1
                elif url in unavailable(inputs):
                    stats["revision_unavailable"] += 1
                else:
                    missing += 1
        out.append((eid, record_text(env, fields)))
    if missing and require_revisions:
        sys.exit(f"STOP: {missing} revisions missing; run code/fetch_registry.py <inputs> revisions")
    return out, missing
