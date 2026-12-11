| Model | Code pass@1 | Reasoning | Prompt score (/10) | Tokens/s | First token | Median s/item | Total min |
|---|---|---|---|---|---|---|---|
| gemma-4-e4b 4-bit | 83% (25/30) | 98% (39/40) | 6.5 | 93.8 | 0.1 s | 11.5 | 23 |
| qwen3.5-2b 4-bit | 20% (6/30) | 65% (26/40) | 4.9 | 309.9 | 0.0 s | 1.2 | 8 |
| qwen3.8-27b 4-bit | 73% (22/30) | 100% (40/40) | 6.2 | 31.9 | 0.2 s | 22.2 | 68 |
| PromptTinker offline (no model) | | | 8.0 | | | | |

95% confidence intervals (Wilson):

- gemma-4-e4b 4-bit: code 66%-93%, reasoning 87%-100%; replies cut off by max_tokens: 0; reasoning replies with no ANSWER line: 0; prompt replies that were valid JSON: 100%
- qwen3.5-2b 4-bit: code 10%-37%, reasoning 50%-78%; replies cut off by max_tokens: 12; reasoning replies with no ANSWER line: 6; prompt replies that were valid JSON: 93%
- qwen3.8-27b 4-bit: code 56%-86%, reasoning 91%-100%; replies cut off by max_tokens: 7; reasoning replies with no ANSWER line: 0; prompt replies that were valid JSON: 100%

Code pass rate by difficulty:

| Model | Easy | Medium | Hard |
|---|---|---|---|
| gemma-4-e4b 4-bit | 90% | 90% | 70% |
| qwen3.5-2b 4-bit | 40% | 20% | 0% |
| qwen3.8-27b 4-bit | 90% | 70% | 60% |

Reasoning accuracy by puzzle type:

| Model | clock | combos | knights | letters | ordering | sequence | shop | weekday |
|---|---|---|---|---|---|---|---|---|
| gemma-4-e4b 4-bit | 100% | 100% | 100% | 80% | 100% | 100% | 100% | 100% |
| qwen3.5-2b 4-bit | 40% | 20% | 60% | 60% | 80% | 60% | 100% | 100% |
| qwen3.8-27b 4-bit | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
