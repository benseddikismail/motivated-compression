#!/usr/bin/env bash
# Run the full experiment for a list of models on one machine, one model per GPU in parallel,
# then the LLM judge, then pack results.
#
#   bash scripts/run_machine.sh "0 1" Qwen/Qwen2.5-7B-Instruct Qwen/Qwen3-8B
#
# Env overrides: JUDGE (default Qwen/Qwen2.5-14B-Instruct-AWQ), EXTRA (extra args for run_experiment.py,
# e.g. EXTRA="--core_only" for the fastest H1-only run), OUT (default results).
set -uo pipefail
cd "$(dirname "$0")/.."
. .venv-gpu/bin/activate
GPUS=($1); shift
MODELS=("$@")
JUDGE=${JUDGE:-Qwen/Qwen2.5-14B-Instruct-AWQ}
JUDGE_QUANT=${JUDGE_QUANT-}   # empty = let vLLM auto-detect (uses fast awq_marlin kernels)
OUT=${OUT:-results}
EXTRA=${EXTRA:-}
mkdir -p "$OUT" logs
export VLLM_WORKER_MULTIPROC_METHOD=spawn

# round-robin models onto GPUs; each GPU processes its queue sequentially
for gi in "${!GPUS[@]}"; do
  (
    for mi in "${!MODELS[@]}"; do
      if (( mi % ${#GPUS[@]} == gi )); then
        m=${MODELS[$mi]}; tag=${m//\//__}
        echo "[GPU ${GPUS[$gi]}] $m"
        CUDA_VISIBLE_DEVICES=${GPUS[$gi]} python scripts/run_experiment.py --backend vllm --model "$m" \
          --out_root "$OUT" $EXTRA > "logs/${tag}.log" 2>&1 \
          && echo "[GPU ${GPUS[$gi]}] done $m" || echo "[GPU ${GPUS[$gi]}] FAILED $m (see logs/${tag}.log)"
      fi
    done
  ) &
done
wait

echo "[judge] $JUDGE"
CUDA_VISIBLE_DEVICES=${GPUS[0]} python scripts/run_judge.py --backend vllm --judge "$JUDGE" \
  ${JUDGE_QUANT:+--quantization $JUDGE_QUANT} --out_root "$OUT" > logs/judge.log 2>&1 && echo "[judge] done" || echo "[judge] FAILED (logs/judge.log)"

host=$(hostname -s)
tar czf "results_${host}.tgz" "$OUT" logs
echo "packed results_${host}.tgz"
