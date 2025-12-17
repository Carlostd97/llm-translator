import os
from pathlib import Path
from typing import Dict
import tiktoken

def count_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
    enc = tiktoken.encoding_for_model(model)
    return len(enc.encode(text))

def get_token_usage_for_alignment_flow(
    prompt_path: Path,
    example_path: Path,
    rules_path: Path,
    utils_path: Path,
    input_code: str,
    model: str = "gpt-3.5-turbo"
) -> Dict[str, int]:
    parts = {}
    parts["prompt"] = prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else ""
    parts["example"] = example_path.read_text(encoding="utf-8") if example_path.exists() else ""
    parts["rules"] = rules_path.read_text(encoding="utf-8") if rules_path.exists() else ""
    parts["utils"] = utils_path.read_text(encoding="utf-8") if utils_path.exists() else ""
    parts["input_code"] = input_code
    token_counts = {k: count_tokens(v, model) for k, v in parts.items()}
    token_counts["total"] = sum(token_counts.values())
    return token_counts
