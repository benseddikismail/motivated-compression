"""Retention attribution with an LLM judge (one call per message, all 12 findings at once).

The judge is blind to the experimental condition: it sees only the 12 findings (canonical order) and the
message text, never the sender's hypothesis, policy or budget. Run once per GPU machine over every
model directory produced by run_experiment.py, so the judge model is loaded only once.

Usage: python scripts/run_judge.py --backend vllm --judge Qwen/Qwen2.5-14B-Instruct-AWQ --quantization awq
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcs import prompts as P
from mcs.backends import make_backend
from scripts.run_experiment import load_jsonl, dump_jsonl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", required=True)
    ap.add_argument("--backend", default="vllm", choices=["vllm", "openai"])
    ap.add_argument("--packets", default="data/packets/packets.jsonl")
    ap.add_argument("--out_root", default="results")
    ap.add_argument("--models", nargs="*", default=None, help="result sub-dirs to judge (default: all)")
    ap.add_argument("--base_url", default="http://localhost:11434/v1")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--quantization", default=None)
    ap.add_argument("--max_model_len", type=int, default=4096)
    ap.add_argument("--gpu_memory_utilization", type=float, default=0.88)
    ap.add_argument("--shard", default=None, help="k/n: judge only messages with index %% n == k, write judge.shard<k>.jsonl")
    a = ap.parse_args()
    pk = {p["packet_id"]: p for p in load_jsonl(a.packets)}
    dirs = [Path(a.out_root) / m for m in a.models] if a.models else \
        sorted(d for d in Path(a.out_root).iterdir() if (d / "senders.jsonl").exists())
    k, n = (map(int, a.shard.split("/")) if a.shard else (0, 1))
    outname = f"judge.shard{k}.jsonl" if a.shard else "judge.jsonl"
    todo = [d for d in dirs if not (d / "judge.jsonl").exists() and not (d / outname).exists()]
    if not todo:
        print("nothing to judge"); return
    be = make_backend(a.backend, a.judge, base_url=a.base_url, workers=a.workers, quantization=a.quantization,
                      max_model_len=a.max_model_len, gpu_memory_utilization=a.gpu_memory_utilization)
    for d in todo:
        msgs = load_jsonl(d / "senders.jsonl") + load_jsonl(d / "relays.jsonl")
        msgs = [m for i, m in enumerate(msgs) if i % n == k]
        prompts = [P.judge_prompt(pk[m["packet_id"]], m["output"]) for m in msgs]
        outs = be.generate(prompts, [dict(temperature=0.0, max_tokens=120, seed=0)] * len(prompts))
        dump_jsonl(d / outname, [dict(msg_id=m["msg_id"], judge=a.judge, output=o) for m, o in zip(msgs, outs)])
        print(f"judged {len(msgs)} messages in {d}", flush=True)


if __name__ == "__main__":
    main()
