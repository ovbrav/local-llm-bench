"""Run every suite against one model and save one JSON line per item.

Results are appended as they finish, so an interrupted overnight run picks up
where it stopped (items already in the file are skipped).
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from . import grading
from .suites import coding, prompting, reasoning

SUITES = ("code", "reason", "prompt")


def slug(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model).strip("_")


def build_items(suites=SUITES, limit: int | None = None) -> list:
    items = []
    if "code" in suites:
        items += [("code", it) for it in coding.build()][:limit]
    if "reason" in suites:
        items += [("reason", it) for it in reasoning.build()][:limit]
    if "prompt" in suites:
        items += [("prompt", it) for it in prompting.build()][:limit]
    return items


def grade(suite: str, item: dict, text: str) -> dict:
    if suite == "code":
        code = grading.extract_code(text)
        result = grading.run_tests(code, item["tests"], prelude=coding.TEST_PRELUDE)
        return {"score": 1.0 if result["passed"] else 0.0, "detail": result}
    if suite == "reason":
        given = grading.extract_answer(text)
        ok = grading.answer_matches(given, item["answer"], item["match"])
        return {"score": 1.0 if ok else 0.0, "detail": {"given": given, "expected": item["answer"],
                                                        "answered": given is not None}}
    prompt, valid = prompting.parse_reply(text)
    return {"score": prompting.score_prompt(prompt), "detail": {"valid_json": valid,
                                                                "baseline": prompting.baseline(item)}}


def messages_for(suite: str, item: dict) -> list:
    return {"code": coding.messages, "reason": reasoning.messages, "prompt": prompting.messages}[suite](item)


def done_ids(path: Path) -> set:
    if not path.exists():
        return set()
    ids = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            ids.add(json.loads(line)["id"])
        except (json.JSONDecodeError, KeyError):
            continue
    return ids


def run_model(client, model: str, out_dir: Path, suites=SUITES, limit: int | None = None,
              max_tokens: int = 8192, label: str | None = None, on_item=None) -> Path:
    """Benchmark one model. `label` names the results file (defaults to the model id)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{slug(label or model)}.jsonl"
    skip = done_ids(path)
    items = [(s, it) for s, it in build_items(suites, limit) if it["id"] not in skip]
    with open(path, "a", encoding="utf-8") as fh:
        for n, (suite, item) in enumerate(items, 1):
            reply = client.chat(model, messages_for(suite, item), max_tokens=max_tokens)
            graded = grade(suite, item, reply.text) if not reply.error else {"score": 0.0, "detail": {}}
            row = {
                "id": item["id"], "suite": suite, "kind": item["kind"], "model": model, "label": label or model,
                "score": graded["score"], "detail": graded["detail"], "error": reply.error,
                "truncated": reply.truncated, "prompt_tokens": reply.prompt_tokens,
                "completion_tokens": reply.completion_tokens, "ttft_s": round(reply.ttft_s, 3),
                "total_s": round(reply.total_s, 3), "tok_s": round(reply.tokens_per_s, 2),
                "reply": reply.text[-4000:], "reasoning_chars": len(reply.reasoning),
                "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            if on_item:
                on_item(n, len(items), row)
    return path
