#!/usr/bin/env bash
# One-time setup on a Linux GPU machine (CUDA 12.x driver). Creates ./.venv-gpu with vLLM.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv-gpu
. .venv-gpu/bin/activate
pip install -U pip
pip install -r requirements-gpu.txt
python -c "import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.device_count(), 'GPUs')"
