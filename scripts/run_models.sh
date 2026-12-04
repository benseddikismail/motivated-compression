#!/usr/bin/env bash
# Run run_experiment.py sequentially for several models on this machine's single GPU (no judge).
#   setsid nohup bash scripts/run_models.sh model1 model2 ... > logs/run_models.log 2>&1 < /dev/null &
cd "$(dirname "$0")/.."
. .venv-gpu/bin/activate
mkdir -p logs results
for m in "$@"; do
  tag=${m//\//__}
  echo "$(date +%T) START $m"
  python scripts/run_experiment.py --backend vllm --model "$m" --out_root results ${EXTRA:-} > "logs/${tag}.log" 2>&1 \
    && echo "$(date +%T) DONE $m" || echo "$(date +%T) FAILED $m"
done
echo "$(date +%T) ALL_FINISHED"
