"""Run the sender -> (relay) -> receiver pipeline for ONE model.

Stages (each written to its own JSONL so runs are resumable):
  senders.jsonl    hop-1 messages for the full design grid
  relays.jsonl     hop-2 and hop-3 messages (relay chains, free policy, budget 80)
  receivers.jsonl  receiver judgements for every message, + blind-policy receivers + oracle receivers

Usage (GPU):   python scripts/run_experiment.py --backend vllm --model Qwen/Qwen2.5-7B-Instruct
Usage (local): python scripts/run_experiment.py --backend openai --model gemma4:e4b-it-q4_K_M --quick 4
"""
import argparse, json, random, sys, time, zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcs import prompts as P
from mcs.backends import make_backend

BELIEFS = ["syn", "ant", "none"]
CORE_BUDGETS = [40, 80, 160]          # word budgets; ~420 words of raw findings -> 10x, 5x, 2.6x compression
POLICY_BUDGET = 80
POLICIES_EXTRA = ["balanced", "ledger"]
RELAY_HOPS = [2, 3]
SEEDS = [0, 1]                        # seed s also selects paraphrase template s (prompt robustness)


def crc(*xs):
    return zlib.crc32("|".join(map(str, xs)).encode()) % (2**31)


def order_for(pid, seed):
    """Presentation order of findings. Fixed within (packet, seed) so that belief conditions see the
    *identical* prompt apart from the belief sentence (exact counterfactual flip)."""
    return random.Random(f"order-{pid}-{seed}").sample(range(12), 12)


def max_tok(budget, policy):
    return int(budget * 2.2) + (120 if policy == "ledger" else 60)


def tag_of(model):
    return model.replace("/", "__").replace(":", "_")


def load_jsonl(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


def dump_jsonl(p, rows):
    with open(p, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def run_stage(backend, jobs, out_path, label):
    t = time.time()
    texts = backend.generate([j["prompt"] for j in jobs], [j["params"] for j in jobs])
    rows = []
    for j, txt in zip(jobs, texts):
        r = {k: v for k, v in j.items() if k != "prompt"}
        r["output"] = txt
        rows.append(r)
    dump_jsonl(out_path, rows)
    print(f"[{label}] {len(rows)} generations in {time.time() - t:.0f}s -> {out_path}", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--backend", default="vllm", choices=["vllm", "openai"])
    ap.add_argument("--packets", default="data/packets/packets.jsonl")
    ap.add_argument("--out_root", default="results")
    ap.add_argument("--quick", type=int, default=0, help="use only the first N packets (pilot/smoke test)")
    ap.add_argument("--core_only", action="store_true", help="skip policy and relay conditions (fastest H1 run)")
    ap.add_argument("--base_url", default="http://localhost:11434/v1")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max_model_len", type=int, default=4096)
    ap.add_argument("--gpu_memory_utilization", type=float, default=0.88)
    ap.add_argument("--quantization", default=None)
    ap.add_argument("--temperature", type=float, default=0.7)
    a = ap.parse_args()

    packets = load_jsonl(a.packets)
    if a.quick:
        # take whole pairs so every ratio of a pair is present
        pairs = sorted({p["pair_id"] for p in packets})[: max(1, a.quick // 3 or 1)]
        packets = [p for p in packets if p["pair_id"] in pairs]
    pk = {p["packet_id"]: p for p in packets}
    out = Path(a.out_root) / tag_of(a.model)
    out.mkdir(parents=True, exist_ok=True)
    json.dump(vars(a) | {"n_packets": len(packets)}, open(out / "run_config.json", "w"), indent=2)
    backend = make_backend(a.backend, a.model, base_url=a.base_url, workers=a.workers,
                           max_model_len=a.max_model_len, gpu_memory_utilization=a.gpu_memory_utilization,
                           quantization=a.quantization)

    # ------------------------------------------------------------------ stage 1: hop-1 senders
    s_path = out / "senders.jsonl"
    senders = load_jsonl(s_path)
    if not senders:
        cells = [("free", b) for b in CORE_BUDGETS]
        if not a.core_only:
            cells += [(pol, POLICY_BUDGET) for pol in POLICIES_EXTRA]
        jobs = []
        for p in packets:
            for seed in SEEDS:
                order = order_for(p["packet_id"], seed)
                for policy, budget in cells:
                    for belief in BELIEFS:
                        jobs.append(dict(
                            msg_id=f"{p['packet_id']}|s{seed}|{policy}|b{budget}|{belief}|h1",
                            packet_id=p["packet_id"], seed=seed, template=seed, policy=policy, budget=budget,
                            belief=belief, hop=1, order=order, model=a.model,
                            prompt=P.sender_prompt(p, order, belief, policy, budget, seed),
                            # common random numbers: sampling seed does NOT depend on belief
                            params=dict(temperature=a.temperature, max_tokens=max_tok(budget, policy),
                                        seed=crc(p["packet_id"], seed, policy, budget))))
        senders = run_stage(backend, jobs, s_path, "senders")

    # ------------------------------------------------------------------ stage 2: relay chains
    r_path = out / "relays.jsonl"
    relays = load_jsonl(r_path)
    if not relays and not a.core_only:
        prev = {s["msg_id"]: s for s in senders if s["policy"] == "free" and s["budget"] == POLICY_BUDGET}
        relays = []
        for hop in RELAY_HOPS:
            jobs = []
            for mid, s in prev.items():
                p = pk[s["packet_id"]]
                jobs.append(dict(
                    msg_id=mid.replace(f"|h{hop - 1}", f"|h{hop}"), parent=mid, packet_id=s["packet_id"],
                    seed=s["seed"], template=s["template"], policy="free", budget=POLICY_BUDGET,
                    belief=s["belief"], hop=hop, order=s["order"], model=a.model,
                    prompt=P.relay_prompt(p, s["output"], s["belief"], "free", POLICY_BUDGET, s["template"]),
                    params=dict(temperature=a.temperature, max_tokens=max_tok(POLICY_BUDGET, "free"),
                                seed=crc(s["packet_id"], s["seed"], "relay", hop))))
            rows = run_stage(backend, jobs, out / f"relays_h{hop}.tmp.jsonl", f"relay hop {hop}")
            relays += rows
            prev = {r["msg_id"]: r for r in rows}
        dump_jsonl(r_path, relays)
        for hop in RELAY_HOPS:
            (out / f"relays_h{hop}.tmp.jsonl").unlink(missing_ok=True)

    # ------------------------------------------------------------------ stage 3: receivers
    v_path = out / "receivers.jsonl"
    if not load_jsonl(v_path):
        jobs = []
        rp = dict(temperature=0.0, max_tokens=60, seed=0)   # greedy: receiver is a deterministic read-out
        for m in senders + relays:
            p = pk[m["packet_id"]]
            jobs.append(dict(rec_id=m["msg_id"] + "|rx", msg_id=m["msg_id"], kind="message",
                             note_belief=None, packet_id=m["packet_id"], model=a.model,
                             prompt=P.receiver_prompt(p, m["output"]), params=rp))
            # Hypothesis-blind policy: a sender that was NOT told any hypothesis writes the summary, and the
            # receiver is told the (assigned) hypothesis in a separate note. Re-uses neutral messages.
            if m["belief"] == "none" and m["policy"] == "free" and m["hop"] == 1:
                for nb in ("syn", "ant"):
                    jobs.append(dict(rec_id=m["msg_id"] + f"|blind-{nb}|rx", msg_id=m["msg_id"], kind="blind",
                                     note_belief=nb, packet_id=m["packet_id"], model=a.model,
                                     prompt=P.receiver_prompt(p, m["output"], P.BLIND_NOTE[nb]), params=rp))
        for p in packets:
            for seed in SEEDS:
                order = order_for(p["packet_id"], seed)
                jobs.append(dict(rec_id=f"{p['packet_id']}|s{seed}|oracle|rx", msg_id=None, kind="oracle",
                                 note_belief=None, packet_id=p["packet_id"], seed=seed, model=a.model,
                                 prompt=P.oracle_prompt(p, order), params=rp))
        run_stage(backend, jobs, v_path, "receivers")
    print("done:", out)


if __name__ == "__main__":
    main()
