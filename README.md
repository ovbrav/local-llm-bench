# local-llm-bench

**Which local model should I actually use?** This benchmark scores the LLMs on my Mac Studio
(M5 Max, 64 GB, LM Studio) on three things I use them for: writing Python, step-by-step reasoning, and
writing prompts. It also measures how fast each one is. It works with any OpenAI-compatible server
(LM Studio, Ollama, llama.cpp).

![demo](docs/demo.gif)

## Results

<!-- RESULTS:START -->
_Results from the first full run on the Mac Studio go here._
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
pip install "git+https://github.com/ovbrav/local-llm-bench"    # Python 3.9+
llmbench demo                                     # fake offline model, see how it works
llmbench models                                   # what LM Studio has
llmbench run --model qwen3.8-27b                  # one model
llmbench run --all --lms                          # every model, loading them one at a time with LM Studio's `lms` CLI
llmbench run --model X --limit 3                  # quick smoke test: 3 items per suite
llmbench report                                   # rebuild results/SUMMARY.md + results/chart.png
```

Results are saved one line per item in `results/runs/<model>.jsonl` as they finish. An interrupted run
continues where it stopped. Use `--base-url http://localhost:11434/v1` for Ollama.

## How it works

```
llmbench/
  client.py      streaming OpenAI-compatible client (standard library only): text, timing, token counts
  suites/        coding.py (tasks + tests), reasoning.py (puzzle generators), prompting.py (PromptTinker)
  grading.py     answer extraction, code extraction, sandboxed test runner
  runner.py      runs suites, writes resumable JSONL
  report.py      summary table, confidence intervals, chart
```

`pytest` runs 74 tests, including checks of the benchmark itself (every reference solution passes, every
logic puzzle has one answer, and the puzzle set is identical on every run).

## License
MIT
