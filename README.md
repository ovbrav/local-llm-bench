# local-llm-bench

**Which local model should I actually use?** This benchmark scores the LLMs on my Mac Studio
(M5 Max, 64 GB, LM Studio) on three things I use them for: writing Python, step-by-step reasoning, and
writing prompts. It also measures how fast each one is. It works with any OpenAI-compatible server
(LM Studio, Ollama, llama.cpp).

![demo](docs/demo.gif)

## Results

<!-- RESULTS:START -->
Run on 11 December 2026 on a Mac Studio (M5 Max, 64 GB) with LM Studio (app 1.2.6+2, `lms` CLI f2451dc, MLX models). Temperature 0, max_tokens 8192, context 16384, one run per model.

![results chart](results/chart.png)

| Model | Code pass@1 | Reasoning | Prompt score (/10) | Tokens/s | First token | Median s/item | Total min |
|---|---|---|---|---|---|---|---|
| gemma-4-e4b 4-bit | 83% (25/30) | 98% (39/40) | 6.5 | 93.8 | 0.1 s | 11.5 | 23 |
| qwen3.5-2b 4-bit | 20% (6/30) | 65% (26/40) | 4.9 | 309.9 | 0.0 s | 1.2 | 8 |
| qwen3.8-27b 4-bit | 73% (22/30) | 100% (40/40) | 6.2 | 31.9 | 0.2 s | 22.2 | 68 |
| PromptTinker offline (no model) | | | 8.0 | | | | |

**Takeaways**
- On coding, gemma-4-e4b (83%, 95% CI 66–93%) and qwen3.8-27b (73%, CI 56–86%) are not clearly different because their intervals overlap. All 7 of qwen3.8-27b's cut-off replies were coding tasks where it was still thinking at 8192 tokens.
- On reasoning, qwen3.8-27b (100%, CI 91–100%) and gemma-4-e4b (98%, CI 87–100%) also overlap. qwen3.5-2b (65%, CI 50–78%) is clearly lower.
- qwen3.5-2b had 13 replies cut off by max_tokens (6 code, 6 reasoning, 1 prompt). gemma-4-e4b had none.
- No model beat PromptTinker's rule-based improver, which scores 8.0 with no model. The models scored 6.5, 6.2 and 4.9.
- The reasoning puzzles are close to the ceiling for the two stronger models (100% and 98%), so this suite can't separate them. A harder puzzle set is the next improvement.
- gemma-4-e4b ran at about 3× the speed of qwen3.8-27b (94 vs 32 tokens/s) and finished the whole benchmark in 23 minutes instead of 68.
<!-- RESULTS:END -->

## What it tests

| Suite | Items | How it's graded | Why it's fair |
|---|---|---|---|
| **Coding** | 30 Python functions (10 easy, 10 medium, 10 hard), some drone-themed (haversine distance, bearings, NMEA GPS parsing, track association) | The function runs against hidden unit tests in a separate process with a timeout. All tests must pass to count (pass@1). | I wrote the tasks for this benchmark, so they aren't copied from HumanEval or MBPP and can't have been memorized. Every task has a reference solution, and the test suite checks that each reference passes and that a stub fails. |
| **Reasoning** | 40 puzzles in 8 types: money word problems, calendar math, letter counting, knights-and-knaves logic, number sequences, height ordering, clock math, combinations | The model must end with `ANSWER: ...`. The answer is checked exactly (numbers are normalized). | The puzzles are generated from a fixed seed, so they're new but identical on every run. The answer key is computed by code, not typed by hand. Logic puzzles are checked to have exactly one solution. |
| **Prompt writing** | The 30 held-out ideas from [PromptTinker](https://github.com/ovbrav/prompttinker) | The model rewrites a rough idea into a full prompt using PromptTinker's own instructions. PromptTinker's rule-based checker scores it from 0 to 10. | It's compared with PromptTinker's offline improver, which uses no model at all. Does a 27B model beat a rule-based tool? |

It also records time to first token, tokens per second, total time, replies cut off by `max_tokens`,
and replies that ignored the answer format.

### Honest limits
- **Small sample.** With 30 to 40 items per suite, a 10-point gap can be noise. The chart shows 95% confidence
  intervals (Wilson), and differences are only reported as real when the intervals don't overlap much.
- **One run at temperature 0.** This shows each model's single best guess. It doesn't measure how much it varies.
- **The prompt score measures structure** (role, task, constraints, format). It doesn't measure whether the prompt
  would get a better answer, so it can be gamed by stuffing in keywords.
- **Thinking models** can spend all their tokens thinking. Those replies are counted as wrong and reported
  separately as "cut off". Nothing is retried.
- **Model code runs on your machine**: in its own process, in a temp folder, with a 10 s timeout, but it isn't
  a real sandbox. Only use it with models you trust.

## Use it

```bash
python3 -m venv .venv && source .venv/bin/activate              # Python 3.10+
pip install "llmbench[chart] @ git+https://github.com/ovbrav/local-llm-bench"
llmbench demo                                     # fake offline model, see how it works
llmbench models                                   # what LM Studio has
llmbench run --model qwen3.8-27b                  # one model
llmbench run --all --lms                          # every model, loading them one at a time with LM Studio's `lms` CLI
llmbench run --model X --limit 3                  # quick smoke test: 3 items per suite
llmbench report                                   # rebuild results/SUMMARY.md + results/chart.png
```

Results are saved one line per item in `results/runs/<model>.jsonl` as they finish. An interrupted run
continues where it stopped. For Ollama, put the server address before the command:
`llmbench --base-url http://localhost:11434/v1 run --model llama3.1`.

## How it works

```
llmbench/
  client.py      streaming OpenAI-compatible client (standard library only): text, timing, token counts
  suites/        coding.py (tasks + tests), reasoning.py (puzzle generators), prompting.py (PromptTinker)
  grading.py     answer extraction, code extraction, sandboxed test runner
  runner.py      runs suites, writes resumable JSONL
  report.py      summary table, confidence intervals, chart
```

`pytest` (in a clone, after `pip install -e ".[dev]"`) runs 74 tests, including checks of the benchmark itself (every reference solution passes, every
logic puzzle has one answer, and the puzzle set is identical on every run).

## License
MIT
