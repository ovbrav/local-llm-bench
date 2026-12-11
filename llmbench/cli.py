"""Command line: llmbench models | run | report | demo."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import __version__, report, runner
from .client import DEFAULT_BASE_URL, ChatClient, ClientError, ScriptedClient

RUNS = Path("results/runs")
OUT = Path("results")


def _progress(n: int, total: int, row: dict) -> None:
    if row["suite"] == "prompt":
        mark = f"{row['score']:.1f}"
    else:
        mark = "PASS" if row["score"] >= 1 else "fail"
    extra = " (cut off)" if row["truncated"] else (f" ({row['error'][:60]})" if row["error"] else "")
    print(f"  [{n:>3}/{total}] {row['id']:<38} {mark:>4}  {row['total_s']:6.1f}s  {row['tok_s']:5.1f} tok/s{extra}",
          flush=True)


def _lms(*args: str) -> bool:
    """Use LM Studio's `lms` CLI to load/unload models one at a time (optional)."""
    exe = shutil.which("lms") or str(Path("~/.lmstudio/bin/lms").expanduser())
    try:
        subprocess.run([exe, *args], check=True, timeout=600)
        return True
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"  lms {' '.join(args)} failed: {exc}", file=sys.stderr)
        return False


def cmd_models(args) -> int:
    try:
        for m in ChatClient(args.base_url).list_models():
            print(m)
    except ClientError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


def cmd_run(args) -> int:
    client = ChatClient(args.base_url, timeout=args.timeout)
    models = list(args.model or [])
    if args.all:
        try:
            models += [m for m in client.list_models() if "embed" not in m.lower()]
        except ClientError as exc:
            print(exc, file=sys.stderr)
            return 1
    if not models:
        print("Name a model with --model (see `llmbench models`), or use --all.", file=sys.stderr)
        return 2
    suites = tuple(args.suites.split(","))
    for model in models:
        label = args.label if args.label and len(models) == 1 else model
        print(f"\n== {label} ==", flush=True)
        if args.lms:
            _lms("unload", "--all")
            if not _lms("load", model, "-y", "--context-length", str(args.context)):
                continue
        path = runner.run_model(client, model, Path(args.out) / "runs", suites=suites, limit=args.limit,
                                max_tokens=args.max_tokens, label=label, on_item=_progress)
        print(f"  saved {path}")
    if args.lms:
        _lms("unload", "--all")
    summaries = report.write_report(Path(args.out) / "runs", Path(args.out))
    print("\n" + report.markdown(summaries))
    return 0


def cmd_report(args) -> int:
    summaries = report.write_report(Path(args.out) / "runs", Path(args.out), make_chart=not args.no_chart)
    print(report.markdown(summaries))
    return 0


def _demo_answer(messages: list) -> str:
    """A fake 'model' that knows the answer key for the first half of each suite."""
    from .suites import coding, reasoning

    user = messages[-1]["content"]
    for t in coding.TASKS[: len(coding.TASKS) // 2]:
        if user.startswith(t["signature"]):
            return "```python\n" + t["reference"].strip() + "\n```"
    for it in reasoning.build()[::2]:
        if it["question"] == user:
            return f"Let me think.\nANSWER: {it['answer']}"
    if "improve prompts" in messages[0]["content"]:
        return ('{"improved_prompt": "You are an expert. Task: ' + user + '. Requirements: keep it under 200 words. '
                'Output format: a numbered list.", "changes": [], "questions": []}')
    return "I am not sure."


def cmd_demo(args) -> int:
    out = Path(tempfile.mkdtemp(prefix="llmbench-demo-"))
    print(f"Demo with a fake offline model (no LM Studio needed). Results in {out}")
    runner.run_model(ScriptedClient(_demo_answer), "demo-model", out / "runs", limit=args.limit,
                     on_item=_progress)
    print("\n" + report.markdown(report.write_report(out / "runs", out, make_chart=False)))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="llmbench", description="Benchmark local LLMs on coding, reasoning and "
                                "prompt-writing tasks.")
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("--base-url", default=DEFAULT_BASE_URL, help="OpenAI-compatible server (default: LM Studio)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("models", help="list models the server offers").set_defaults(fn=cmd_models)

    r = sub.add_parser("run", help="benchmark one or more models")
    r.add_argument("--model", action="append", help="model id (repeatable)")
    r.add_argument("--all", action="store_true", help="every non-embedding model the server lists")
    r.add_argument("--label", help="name for the results (one model only), e.g. 'qwen3.8-27b 4-bit'")
    r.add_argument("--suites", default="code,reason,prompt")
    r.add_argument("--limit", type=int, help="only the first N items of each suite (quick check)")
    r.add_argument("--max-tokens", type=int, default=8192)
    r.add_argument("--timeout", type=float, default=900)
    r.add_argument("--lms", action="store_true", help="load/unload each model with LM Studio's lms CLI")
    r.add_argument("--context", type=int, default=16384, help="context length when loading with --lms")
    r.add_argument("--out", default=str(OUT))
    r.set_defaults(fn=cmd_run)

    rep = sub.add_parser("report", help="rebuild SUMMARY.md and chart.png from saved results")
    rep.add_argument("--out", default=str(OUT))
    rep.add_argument("--no-chart", action="store_true")
    rep.set_defaults(fn=cmd_report)

    d = sub.add_parser("demo", help="run against a fake offline model to see how it works")
    d.add_argument("--limit", type=int, default=4)
    d.set_defaults(fn=cmd_demo)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
