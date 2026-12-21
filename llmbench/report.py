"""Summarize result files into a table (SUMMARY.md, summary.json) and a chart (chart.png)."""

from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

# Categorical colors, fixed order: model N always gets slot N.
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
TEXT, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def wilson(k: int, n: int, z: float = 1.96) -> tuple:
    """95% confidence interval for a pass rate (better than +/- for small n)."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def load(run_dir: Path) -> dict:
    runs = {}
    for path in sorted(run_dir.glob("*.jsonl")):
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        if rows:
            runs[rows[0]["label"]] = rows
    return runs


def summarize(rows: list) -> dict:
    out = {"items": len(rows)}
    for suite in ("code", "reason"):
        r = [x for x in rows if x["suite"] == suite]
        k = sum(1 for x in r if x["score"] >= 1)
        lo, hi = wilson(k, len(r))
        out[suite] = {"n": len(r), "passed": k, "rate": k / len(r) if r else 0.0, "ci": [lo, hi],
                      "truncated": sum(1 for x in r if x["truncated"]), "errors": sum(1 for x in r if x["error"])}
        if suite == "code":
            for level in ("easy", "medium", "hard"):
                lv = [x for x in r if x["kind"] == level]
                out[suite][level] = sum(1 for x in lv if x["score"] >= 1) / len(lv) if lv else 0.0
        else:
            out[suite]["no_answer"] = sum(1 for x in r if not x["detail"].get("answered", True))
            kinds = sorted({x["kind"] for x in r})
            out[suite]["by_kind"] = {kd: sum(x["score"] for x in r if x["kind"] == kd) /
                                     max(1, sum(1 for x in r if x["kind"] == kd)) for kd in kinds}
    p = [x for x in rows if x["suite"] == "prompt"]
    scores = [x["score"] for x in p]
    out["prompt"] = {
        "n": len(p),
        "mean": statistics.mean(scores) if scores else 0.0,
        "sd": statistics.stdev(scores) if len(scores) > 1 else 0.0,
        "valid_json": sum(1 for x in p if x["detail"].get("valid_json")) / len(p) if p else 0.0,
        "baseline": statistics.mean(x["detail"]["baseline"] for x in p) if p else 0.0,
        "beats_baseline": sum(1 for x in p if x["score"] > x["detail"]["baseline"]),
    }
    ok = [x for x in rows if not x["error"]]
    out["speed"] = {
        "tok_s_median": statistics.median([x["tok_s"] for x in ok if x["tok_s"] > 0] or [0]),
        "ttft_median_s": statistics.median([x["ttft_s"] for x in ok] or [0]),
        "seconds_per_item_median": statistics.median([x["total_s"] for x in ok] or [0]),
        "total_minutes": sum(x["total_s"] for x in rows) / 60,
        "completion_tokens_median": statistics.median([x["completion_tokens"] for x in ok] or [0]),
    }
    return out


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def markdown(summaries: dict) -> str:
    lines = [
        "| Model | Code pass@1 | Reasoning | Prompt score (/10) | Tokens/s | First token | Median s/item | Total min |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for label, s in summaries.items():
        c, r, p, sp = s["code"], s["reason"], s["prompt"], s["speed"]
        lines.append(
            f"| {label} | {pct(c['rate'])} ({c['passed']}/{c['n']}) | {pct(r['rate'])} ({r['passed']}/{r['n']}) "
            f"| {p['mean']:.1f} | {sp['tok_s_median']:.1f} | {sp['ttft_median_s']:.1f} s "
            f"| {sp['seconds_per_item_median']:.1f} | {sp['total_minutes']:.0f} |"
        )
    if summaries:
        base = next(iter(summaries.values()))["prompt"]["baseline"]
        lines.append(f"| PromptTinker offline (no model) | | | {base:.1f} | | | | |")
    lines += ["", "95% confidence intervals (Wilson):", ""]
    for label, s in summaries.items():
        c, r = s["code"], s["reason"]
        lines.append(f"- {label}: code {pct(c['ci'][0])}-{pct(c['ci'][1])}, reasoning {pct(r['ci'][0])}-"
                     f"{pct(r['ci'][1])}; replies cut off by max_tokens: {c['truncated'] + r['truncated']}; "
                     f"reasoning replies with no ANSWER line: {r['no_answer']}; prompt replies that were valid "
                     f"JSON: {pct(s['prompt']['valid_json'])}")
    lines += ["", "Code pass rate by difficulty:", "", "| Model | Easy | Medium | Hard |", "|---|---|---|---|"]
    for label, s in summaries.items():
        c = s["code"]
        lines.append(f"| {label} | {pct(c['easy'])} | {pct(c['medium'])} | {pct(c['hard'])} |")
    kinds = sorted({k for s in summaries.values() for k in s["reason"]["by_kind"]})
    if kinds:
        lines += ["", "Reasoning accuracy by puzzle type:", "", "| Model | " + " | ".join(kinds) + " |",
                  "|---|" + "---|" * len(kinds)]
        for label, s in summaries.items():
            lines.append(f"| {label} | " + " | ".join(pct(s["reason"]["by_kind"].get(k, 0)) for k in kinds) + " |")
    return "\n".join(lines) + "\n"


def chart(summaries: dict, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = list(summaries)
    colors = [SERIES[i % len(SERIES)] for i in range(len(labels))]
    panels = [
        ("Coding: unit tests passed", [s["code"]["rate"] * 100 for s in summaries.values()],
         [s["code"]["ci"] for s in summaries.values()], 100, "%"),
        ("Reasoning: correct answers", [s["reason"]["rate"] * 100 for s in summaries.values()],
         [s["reason"]["ci"] for s in summaries.values()], 100, "%"),
        ("Prompt writing (PromptTinker score)", [s["prompt"]["mean"] for s in summaries.values()], None, 10, ""),
        ("Speed: tokens per second", [s["speed"]["tok_s_median"] for s in summaries.values()], None, None, ""),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(15, 1.2 + 0.55 * len(labels) + 1.0), dpi=150, sharey=True)
    y = list(range(len(labels)))[::-1]
    for ax, (title, values, cis, top, unit) in zip(axes, panels):
        ax.barh(y, values, color=colors, height=0.55)
        if cis:
            for yi, (lo, hi) in zip(y, cis):
                ax.plot([lo * 100, hi * 100], [yi, yi], color=TEXT, lw=1.2, solid_capstyle="butt")
        upper = top or max(values + [1]) * 1.25
        for yi, v in zip(y, values):
            ax.text(v + upper * 0.02, yi + 0.3, f"{v:.0f}{unit}" if unit else f"{v:.1f}", va="center",
                    fontsize=9, color=TEXT)
        if title.startswith("Prompt") and summaries:
            base = next(iter(summaries.values()))["prompt"]["baseline"]
            ax.axvline(base, color=MUTED, lw=1, ls="--")
            ax.text(base, -0.75, f" PromptTinker, no model: {base:.1f}", fontsize=8, color=MUTED, va="center",
                    ha="right" if base > 6 else "left")
        ax.set_xlim(0, upper)
        ax.set_ylim(-1.05, len(labels) - 0.5)
        ax.set_title(title, fontsize=10, color=TEXT, loc="left")
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=MUTED, labelsize=8, length=0)
    axes[0].set_yticks(y, labels, fontsize=9, color=TEXT)
    fig.text(0.01, 0.01, "Bars on coding/reasoning show 95% confidence intervals. Same tasks, temperature 0, "
             "one run per model.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def write_report(run_dir: Path, out_dir: Path, make_chart: bool = True) -> dict:
    summaries = {label: summarize(rows) for label, rows in load(run_dir).items()}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    (out_dir / "SUMMARY.md").write_text(markdown(summaries), encoding="utf-8")
    if make_chart and summaries:
        try:
            chart(summaries, out_dir / "chart.png")
        except ModuleNotFoundError as exc:
            print(f"No chart: {exc.name} is not installed (pip install matplotlib).", file=sys.stderr)
    return summaries
