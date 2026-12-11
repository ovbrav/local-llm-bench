"""Render docs/demo.gif from REAL saved results: a sped-up replay of `llmbench run`.

Every line shown comes from results/runs/*.jsonl and results/SUMMARY.md, the
same files the README numbers come from. Only the timing is sped up.
Needs Pillow:  python scripts/make_demo_gif.py [results-dir]
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
COLS, ROWS = 112, 34
FONT_SIZE, LINE_H, PAD = 14, 19, 18
BG, FG, DIM = (30, 30, 46), (205, 214, 244), (127, 132, 156)
GREEN, RED, YELLOW, BLUE = (166, 227, 161), (243, 139, 168), (249, 226, 175), (137, 180, 250)


def font(bold=False):
    for name in (["DejaVuSansMono-Bold.ttf"] if bold else ["DejaVuSansMono.ttf"]) + ["Menlo.ttc", "Consolas.ttf"]:
        for base in ("/usr/share/fonts/truetype/dejavu/", "/System/Library/Fonts/", "C:/Windows/Fonts/", ""):
            try:
                return ImageFont.truetype(base + name, FONT_SIZE)
            except OSError:
                continue
    return ImageFont.load_default()


FONT = font()
CHAR_W = FONT.getlength("M")


def progress_line(n, total, row):
    if row["suite"] == "prompt":
        mark, color = f"{row['score']:.1f}", YELLOW
    elif row["score"] >= 1:
        mark, color = "PASS", GREEN
    else:
        mark, color = "fail", RED
    extra = " (cut off)" if row["truncated"] else ""
    head = f"  [{n:>3}/{total}] {row['id']:<38} "
    tail = f"  {row['total_s']:6.1f}s  {row['tok_s']:5.1f} tok/s{extra}"
    return [(head, FG), (f"{mark:>4}", color), (tail, DIM)]


def render(lines, cursor):
    img = Image.new("RGB", (int(PAD * 2 + COLS * CHAR_W), PAD * 2 + ROWS * LINE_H + 24), BG)
    d = ImageDraw.Draw(img)
    for i, c in enumerate([RED, YELLOW, GREEN]):
        d.ellipse((PAD + i * 20, 10, PAD + i * 20 + 12, 22), fill=c)
    visible = lines[-ROWS:]
    for r, runs in enumerate(visible):
        x, y = PAD, PAD + 24 + r * LINE_H
        for text, color in runs:
            d.text((x, y), text[: COLS], font=FONT, fill=color)
            x += len(text) * CHAR_W
        if cursor and r == len(visible) - 1:
            d.rectangle((x, y + 2, x + CHAR_W - 1, y + LINE_H - 2), fill=FG)
    return img


def main():
    results = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results"
    runs = sorted((results / "runs").glob("*.jsonl"))
    if not runs:
        sys.exit(f"no results in {results / 'runs'}; run llmbench first")
    rows = [json.loads(x) for x in runs[0].read_text().splitlines() if x.strip()]
    data = json.loads((results / "summary.json").read_text())
    head = f"{'Model':<28}{'Code':>8}{'Reasoning':>11}{'Prompt/10':>11}{'tok/s':>8}{'1st token':>11}"
    summary = [head, "-" * len(head)]
    for label, s in data.items():
        summary.append(f"{label[:27]:<28}{100 * s['code']['rate']:>7.0f}%{100 * s['reason']['rate']:>10.0f}%"
                       f"{s['prompt']['mean']:>11.1f}{s['speed']['tok_s_median']:>8.1f}"
                       f"{s['speed']['ttft_median_s']:>10.1f}s")
    if data:
        base = next(iter(data.values()))["prompt"]["baseline"]
        summary.append(f"{'PromptTinker (no model)':<28}{'':>8}{'':>11}{base:>11.1f}")

    lines, frames = [[("$ ", BLUE)]], []

    def snap(ms, cursor=True):
        frames.append((render(lines, cursor), ms))

    cmd = f'llmbench run --model {rows[0]["model"]}'
    for i in range(0, len(cmd), 3):
        lines[-1] = [("$ ", BLUE), (cmd[: i + 3], FG)]
        snap(40)
    snap(500)
    lines.append([(f"== {rows[0]['label']} ==", BLUE)])
    total = len(rows)
    # Show a few items from each suite, then skip ahead.
    shown = []
    for suite in ("code", "reason", "prompt"):
        idx = [i for i, r in enumerate(rows) if r["suite"] == suite]
        shown += idx[:5] + (["skip"] if len(idx) > 5 else [])
    for i in shown:
        if i == "skip":
            lines.append([("  ...", DIM)])
            snap(300)
            continue
        lines.append(progress_line(i + 1, total, rows[i]))
        snap(220)
    lines.append([])
    for line in summary:
        lines.append([(line, FG)])
        snap(120)
    lines.append([("$ ", BLUE)])
    frames[-1] = (render(lines, cursor=False), 7000)

    sample = frames[-1][0].copy()
    sw = ImageDraw.Draw(sample)
    for i, c in enumerate([BG, FG, DIM, GREEN, RED, YELLOW, BLUE]):
        sw.rectangle((i * 12, 0, i * 12 + 11, 8), fill=c)
    pal = sample.quantize(colors=48, dither=Image.Dither.NONE)
    images = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f, _ in frames]
    out = ROOT / "docs" / "demo.gif"
    out.parent.mkdir(exist_ok=True)
    images[0].save(out, save_all=True, append_images=images[1:], duration=[ms for _, ms in frames], loop=0,
                   optimize=True)
    print(f"wrote {out} ({len(frames)} frames, {out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
