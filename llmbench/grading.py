"""Turn a model reply into a pass/fail (or a score). No model is used for grading."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile

_THINK = re.compile(r"<think>.*?(</think>|$)", re.DOTALL | re.IGNORECASE)
_ANSWER = re.compile(r"ANSWER\s*[:：]\s*(.+)", re.IGNORECASE)
_CODE = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def strip_thinking(text: str) -> str:
    """Drop <think>...</think> blocks some models put in the visible reply."""
    return _THINK.sub("", text or "").strip()


def extract_answer(text: str) -> str | None:
    """The value on the last 'ANSWER:' line, or None if the model never gave one."""
    found = _ANSWER.findall(strip_thinking(text))
    if not found:
        return None
    value = found[-1].strip()
    value = re.sub(r"^[*_`$\\(\[]+|[*_`$\\)\].]+$", "", value).strip()  # markdown bold, latex, final period
    return value


def _norm_number(s: str):
    s = s.replace(",", "").replace("$", "").strip()
    m = re.search(r"-?\d+(\.\d+)?", s)
    if not m:
        return None
    value = float(m.group())
    return int(value) if value.is_integer() else value


def answer_matches(given: str | None, expected: str, match: str) -> bool:
    if given is None:
        return False
    if match == "number":
        return _norm_number(given) is not None and _norm_number(given) == _norm_number(expected)
    if match == "list":
        def parts(s):
            return sorted(p.strip().lower() for p in re.split(r",|\band\b", s) if p.strip())
        return parts(given) == parts(expected)
    return given.strip().lower().rstrip(".") == expected.strip().lower()


def extract_code(text: str) -> str:
    """Code from the last ```python block (falls back to the whole reply)."""
    body = strip_thinking(text)
    blocks = _CODE.findall(body)
    if blocks:
        return max(blocks, key=len) if len(blocks) > 1 and "def " not in blocks[-1] else blocks[-1]
    return body


def run_tests(code: str, tests: list, prelude: str = "", timeout: float = 10.0) -> dict:
    """Run model code + assert-style tests in a separate Python process.

    Isolation is basic (own process, temp dir, timeout, -I so nothing local is
    imported). The code comes from a model on your own machine; read the
    README's note before pointing this at an untrusted server.
    """
    lines = [prelude, f"SOURCE = {code!r}", code, "", "_failed = []"]
    for i, test in enumerate(tests):
        lines.append("try:\n"
                     f"    _ok = bool({test})\n"
                     "except Exception as _e:\n"
                     "    _ok = False\n"
                     f"if not _ok: _failed.append({i})")
    lines.append("print('FAILED', _failed)")
    script = "\n".join(lines)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "check.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(script)
        try:
            proc = subprocess.run([sys.executable, "-I", path], cwd=tmp, capture_output=True, text=True,
                                  timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"passed": False, "tests_passed": 0, "tests_total": len(tests), "error": "timeout"}
    m = re.search(r"FAILED \[(.*?)\]", proc.stdout)
    if not m:
        err = (proc.stderr.strip().splitlines() or ["no output"])[-1][:200]
        return {"passed": False, "tests_passed": 0, "tests_total": len(tests), "error": err}
    failed = [x for x in m.group(1).split(",") if x.strip()]
    passed = len(tests) - len(failed)
    return {"passed": not failed, "tests_passed": passed, "tests_total": len(tests),
            "error": "" if not failed else f"failed tests {m.group(1)}"}
