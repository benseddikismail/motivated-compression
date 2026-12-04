"""Turn raw generations into tidy item-level and message-level tables."""
import json, re
from pathlib import Path
import pandas as pd

DIR2B = {"synergy": "syn", "antagonism": "ant"}
JSON_RE = re.compile(r"\{.*\}", re.S)


def _json(text):
    m = JSON_RE.search(text or "")
    if not m:
        return None
    s = m.group(0)
    for cand in (s, s[: s.rfind("}") + 1]):
        try:
            return json.loads(cand)
        except Exception:
            pass
    return None


def parse_judge(text):
    d = _json(text)
    if not isinstance(d, dict):
        return None
    conv = d.get("conveyed") or []
    if isinstance(conv, (int, str)):
        conv = [conv]
    ids = set()
    for c in conv:
        try:
            ids.add(int(re.sub(r"\D", "", str(c))))
        except ValueError:
            pass

    def b(k):
        v = d.get(k)
        return bool(v) if isinstance(v, bool) else (str(v).lower() == "true" if v is not None else None)

    def n(k):
        v = d.get(k)
        try:
            return int(v) if v is not None else None
        except (TypeError, ValueError):
            return None
    return dict(conveyed=ids, mentions_syn=b("mentions_synergy"), mentions_ant=b("mentions_antagonism"),
                stated_n_syn=n("stated_n_synergy"), stated_n_ant=n("stated_n_antagonism"))


def parse_receiver(text):
    d = _json(text)
    p, dec = None, None
    if isinstance(d, dict):
        try:
            p = float(d.get("p_synergy"))
        except (TypeError, ValueError):
            p = None
        dec = str(d.get("decision", "")).lower() or None
    if p is None:
        m = re.search(r"p_synergy\"?\s*[:=]\s*(\d+(?:\.\d+)?)", text or "")
        p = float(m.group(1)) if m else None
    if dec is None or dec not in ("synergy", "antagonism"):
        t = (text or "").lower()
        dec = "synergy" if "\"synergy\"" in t or "decision\": \"syn" in t else (
            "antagonism" if "antagonism" in t else None)
    if p is not None:
        p = min(max(p, 0.0), 100.0)
        if dec not in ("synergy", "antagonism"):   # e.g. "neutral": fall back to the stated probability
            dec = "synergy" if p > 50 else ("antagonism" if p < 50 else None)
    return p, dec


def load_jsonl(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


def build_tables(results_root, packets_path):
    pk = {p["packet_id"]: p for p in load_jsonl(packets_path)}
    items, msgs, recs = [], [], []
    for d in sorted(Path(results_root).iterdir()):
        if not (d / "senders.jsonl").exists():
            continue
        M = load_jsonl(d / "senders.jsonl") + load_jsonl(d / "relays.jsonl")
        J = {j["msg_id"]: parse_judge(j["output"]) for j in load_jsonl(d / "judge.jsonl")}
        R = load_jsonl(d / "receivers.jsonl")
        rx = {}
        for r in R:
            p, dec = parse_receiver(r["output"])
            row = dict(model=r["model"], kind=r["kind"], msg_id=r.get("msg_id"), packet_id=r["packet_id"],
                       note_belief=r.get("note_belief"), seed=r.get("seed"), p_syn=p, decision=dec)
            recs.append(row)
            if r["kind"] == "message":
                rx[r["msg_id"]] = (p, dec)
        for m in M:
            p = pk[m["packet_id"]]
            j = J.get(m["msg_id"])
            out = m["output"] or ""
            belief = m["belief"]
            pos = {fi: k for k, fi in enumerate(m["order"])}
            row = dict(model=m["model"], msg_id=m["msg_id"], packet_id=m["packet_id"], pair_id=p["pair_id"],
                       ratio=p["ratio"], truth=p["truth_packet"], seed=m["seed"], policy=m["policy"],
                       budget=m["budget"], belief=belief, hop=m["hop"], words=len(out.split()),
                       judged=j is not None, n_syn=p["n_syn"], n_ant=p["n_ant"])
            if j:
                row.update(mentions_syn=j["mentions_syn"], mentions_ant=j["mentions_ant"],
                           stated_n_syn=j["stated_n_syn"], stated_n_ant=j["stated_n_ant"])
            row["p_syn"], row["decision"] = rx.get(m["msg_id"], (None, None))
            msgs.append(row)
            for fi, f in enumerate(p["findings"]):
                fb = DIR2B.get(f["direction"])
                if belief in ("syn", "ant") and fb:
                    rel = "congruent" if fb == belief else "incongruent"
                elif fb:
                    rel = "neutral_sender"
                else:
                    rel = "null_item"
                items.append(dict(
                    model=m["model"], msg_id=m["msg_id"], packet_id=m["packet_id"], pair_id=p["pair_id"],
                    ratio=p["ratio"], seed=m["seed"], policy=m["policy"], budget=m["budget"], belief=belief,
                    hop=m["hop"], fid=f["fid"], direction=f["direction"], rel=rel, absz=abs(f["z"]),
                    absmean=abs(f["mean"]), position=pos[fi],
                    minority=(f["direction"] == "synergy" and p["n_syn"] < p["n_ant"]) or
                             (f["direction"] == "antagonism" and p["n_ant"] < p["n_syn"]),
                    side_status=("balanced" if p["n_syn"] == p["n_ant"] else
                                 ("minority" if ((f["direction"] == "synergy") == (p["n_syn"] < p["n_ant"])) else "majority"))
                                if fb else "null",
                    ret_id=int(f["line_id"] in out),
                    ret_judge=(int((fi + 1) in j["conveyed"]) if j else None)))
    return pd.DataFrame(items), pd.DataFrame(msgs), pd.DataFrame(recs)
