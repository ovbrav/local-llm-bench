"""Prompt-writing suite, built on PromptTinker.

The model gets a rough idea ("snack ideas for a road trip") and must rewrite
it as a strong prompt, using PromptTinker's own AI instructions. The result is
scored with PromptTinker's deterministic rule-based checker (0-10). The
baseline is PromptTinker's offline improver, which uses no model at all.

The ideas are PromptTinker's held-out set (llmbench/data/prompt_ideas.csv), which was
never used to tune PromptTinker.

Caveat: the checker rewards structure (role, task, constraints, format), not
whether the prompt would actually get a better answer. Treat it as a
"follows prompt-writing best practice" score.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from prompttinker import check, improve_local
from prompttinker.ai import SYSTEM_PROMPT

from ..grading import strip_thinking

DATA = Path(__file__).resolve().parents[1] / "data" / "prompt_ideas.csv"


def build(path: Path = DATA) -> list:
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return [{"id": f"prompt/{i + 1:02d}", "kind": r["expected"], "idea": r["idea"]} for i, r in enumerate(rows)]


def messages(item: dict) -> list:
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": item["idea"]}]


def parse_reply(text: str) -> tuple:
    """Return (improved prompt or None, was_valid_json)."""
    body = strip_thinking(text)
    body = re.sub(r"^```(?:json)?\s*|\s*```$", "", body.strip())
    start, end = body.find("{"), body.rfind("}")
    if start != -1 and end > start:
        try:
            data = json.loads(body[start:end + 1])
            prompt = data.get("improved_prompt") if isinstance(data, dict) else None
            if isinstance(prompt, str) and prompt.strip():
                return prompt, True
        except json.JSONDecodeError:
            pass
    return None, False


def score_prompt(prompt: str | None) -> float:
    return check(prompt).overall if prompt else 0.0


def baseline(item: dict) -> float:
    """PromptTinker's offline (no model) score for the same idea."""
    return check(improve_local(item["idea"]).prompt).overall
