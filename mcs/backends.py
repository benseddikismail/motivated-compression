"""Generation backends.

* VLLMBackend   - offline batched inference on a GPU (used on the A5000 machines).
* OpenAIBackend - any OpenAI-compatible server (Ollama, vLLM serve, ...); used for local smoke tests.

All prompts are sent as a single user turn (no system role) because several open models' chat
templates (e.g. Gemma, Mistral) reject or silently drop system messages. This keeps the input
identical across model families.
"""
import re
from concurrent.futures import ThreadPoolExecutor

THINK_RE = re.compile(r"<think>.*?</think>", re.S)


def clean(text: str) -> str:
    text = THINK_RE.sub("", text or "")
    return text.replace("<think>", "").replace("</think>", "").strip()


class VLLMBackend:
    def __init__(self, model, max_model_len=4096, gpu_memory_utilization=0.88, tensor_parallel_size=1,
                 quantization=None, dtype="auto"):
        from vllm import LLM
        kw = dict(model=model, max_model_len=max_model_len, gpu_memory_utilization=gpu_memory_utilization,
                  tensor_parallel_size=tensor_parallel_size, dtype=dtype, trust_remote_code=True,
                  enable_prefix_caching=True)
        if quantization:
            kw["quantization"] = quantization
        self.llm = LLM(**kw)
        self.model = model

    def generate(self, prompts, params):
        """prompts: list[str]; params: list[dict(temperature, max_tokens, seed)]"""
        from vllm import SamplingParams
        sps = [SamplingParams(temperature=p["temperature"], top_p=0.95 if p["temperature"] > 0 else 1.0,
                              max_tokens=p["max_tokens"], seed=p.get("seed")) for p in params]
        msgs = [[{"role": "user", "content": pr}] for pr in prompts]
        # enable_thinking=False switches off reasoning traces for Qwen3-style templates; other
        # templates ignore unknown variables.
        outs = self.llm.chat(msgs, sampling_params=sps, use_tqdm=True,
                             chat_template_kwargs={"enable_thinking": False})
        return [clean(o.outputs[0].text) for o in outs]


class OpenAIBackend:
    def __init__(self, model, base_url="http://localhost:11434/v1", api_key="ollama", workers=4,
                 reasoning_effort="none"):
        from openai import OpenAI
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.model, self.workers = model, workers
        # Reasoning ("thinking") models otherwise spend the whole max_tokens on hidden reasoning and
        # return empty content; we study the communicated message, so reasoning is switched off.
        self.extra = {"reasoning_effort": reasoning_effort} if reasoning_effort else {}

    def _one(self, args):
        prompt, p = args
        r = self.client.chat.completions.create(
            model=self.model, messages=[{"role": "user", "content": prompt}],
            temperature=p["temperature"], max_tokens=p["max_tokens"], seed=p.get("seed"), **self.extra)
        return clean(r.choices[0].message.content)

    def generate(self, prompts, params):
        with ThreadPoolExecutor(self.workers) as ex:
            return list(ex.map(self._one, zip(prompts, params)))


def make_backend(kind, model, **kw):
    if kind == "vllm":
        return VLLMBackend(model, **{k: v for k, v in kw.items() if k in
                                     ("max_model_len", "gpu_memory_utilization", "tensor_parallel_size",
                                      "quantization", "dtype")})
    if kind == "openai":
        return OpenAIBackend(model, **{k: v for k, v in kw.items() if k in ("base_url", "api_key", "workers")})
    raise ValueError(kind)
