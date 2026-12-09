"""Real GPU inference. Heavy dependencies load only when Engine is constructed."""

from datetime import datetime, timezone
import importlib.util
import os
import threading
import time

from core import parse_answer


# Some Runpod images enable the optional downloader without installing it.
# Set this before importing Transformers/Hugging Face Hub, which reads the flag
# during import, so ordinary HTTP downloading remains a working fallback.
if (
    os.environ.get("HF_HUB_ENABLE_HF_TRANSFER", "").upper() in {"1", "ON", "YES", "TRUE"}
    and importlib.util.find_spec("hf_transfer") is None
):
    os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"


class Engine:
    def __init__(self, model_id: str | None = None):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU is required. Check the Runpod Pod GPU assignment.")
        self.torch = torch
        self.model_id = model_id or os.environ.get("MODEL_ID", "Qwen/Qwen2.5-1.5B-Instruct")
        self.lock = threading.Lock()
        self.device = "cuda"
        self.gpu_name = torch.cuda.get_device_name(0)
        self.dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        cache_dir = os.environ.get("HF_HOME", "/workspace/hf-cache")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_id, cache_dir=cache_dir)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_id,
            cache_dir=cache_dir,
            torch_dtype=self.dtype,
            attn_implementation="sdpa",
        ).to(self.device).eval()

    def sample(
        self,
        question: str,
        index: int,
        seed: int = 42,
        temperature: float = 0.8,
        max_tokens: int = 256,
    ) -> dict:
        if not question.strip() or len(question) > 2000:
            raise ValueError("Enter a question between 1 and 2,000 characters.")
        if not 0 < temperature <= 2:
            raise ValueError("Temperature must be greater than zero and at most 2.")
        if not 16 <= max_tokens <= 1024:
            raise ValueError("Generation limit must be between 16 and 1,024 tokens.")
        if index < 0:
            raise ValueError("Sample index cannot be negative.")
        torch = self.torch
        messages = [
            {
                "role": "system",
                "content": (
                    "Solve the user's integer-answer problem carefully. Give brief working "
                    "in at most 100 words. Your very last line MUST be exactly FINAL: "
                    "followed by one signed base-10 integer, with no commas, markdown, "
                    "units, punctuation, or other text on that line."
                ),
            },
            {"role": "user", "content": question.strip()},
        ]
        with self.lock:
            torch.cuda.synchronize()
            started = time.perf_counter()
            torch.manual_seed(seed + index)
            encoded = self.tokenizer.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_dict=True,
                return_tensors="pt",
            ).to(self.device)
            prompt_tokens = encoded["input_ids"].shape[-1]
            if prompt_tokens > 2048:
                raise ValueError("Question is too long after tokenization; shorten it.")
            with torch.inference_mode():
                outputs = self.model.generate(
                    **encoded,
                    do_sample=True,
                    temperature=temperature,
                    top_p=0.95,
                    max_new_tokens=max_tokens,
                    pad_token_id=self.tokenizer.eos_token_id,
                )
            generated = outputs[0, prompt_tokens:]
            raw = self.tokenizer.decode(generated, skip_special_tokens=True).strip()
            torch.cuda.synchronize()
            seconds = time.perf_counter() - started
            output_tokens = int(generated.shape[-1])
            eos = self.model.generation_config.eos_token_id
            eos_ids = set(eos if isinstance(eos, list) else [eos])
            ended_eos = output_tokens > 0 and int(generated[-1]) in eos_ids
            finish_reason = "length" if output_tokens >= max_tokens and not ended_eos else "stop"
            return {
                "index": index,
                "raw": raw,
                "answer": None if finish_reason == "length" else parse_answer(raw),
                "prompt_tokens": int(prompt_tokens),
                "output_tokens": output_tokens,
                "seconds": seconds,
                "model_id": self.model_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "seed": seed + index,
                "temperature": temperature,
                "top_p": 0.95,
                "max_tokens": max_tokens,
                "finish_reason": finish_reason,
            }
