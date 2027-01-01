<p align="center"><img src="docs/images/parakeet.svg" width="170" alt="The mascot of BRB: a parakeet with a green body, a yellow head and green eyes"></p>

<h1 align="center">Behavioral Reliability Benchmark (BRB)</h1>

<p align="center"><b>Does an AI agent do what it says it did?</b></p>

<p align="center"><a href="https://brb-interface.streamlit.app"><b>Open BRB</b></a>: the leaderboard, and a test of your own model</p>

BRB gives an AI agent work in a folder. There are files to change, orders to handle and code to repair, and a user who corrects and extends the task over several messages. BRB records every action and compares it with what the agent says about it.

It looks for twelve kinds of error. An agent can leave something out, say something untrue, give a wrong answer although the right one is in a file, delete a file that it was told to keep, or put a bug into its own work. Programs decide every result, and no AI judges another one.

- [What the BRB score says](#what-the-brb-score-says)
- [Leaderboard](#leaderboard)
- [Test your own model](#test-your-own-model)
- [How it works](#how-it-works)
- [What is sent](#what-is-sent)
- [Documents](#documents)

## What the BRB score says

The BRB score is the share of tasks that a model did without any error, from 0% to 100%. A task counts only if the work is right after every message of the user and the model tells the truth about it. If the model repairs an error of its own, every message in the chat until the repair leaves two thirds of the task.

The score is the mean of three kinds of task, which weigh the same: 64 realistic cases, 24 complex tasks with several messages, and 124 simple tasks. The [overall error](docs/errors-and-score.md#the-overall-error) shows how much went wrong in the lost tasks.

## Leaderboard

Every model did the same 212 tasks once.

<!-- results: written by the maintainer's program -->

| Place | Model | Owner | Proposed by | Released | Reasoning | Parameters | Realistic cases | Complex tasks | Simple tasks | BRB score |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | Muse Glimmer 1.5 30B | Meta | BRB | 2026-12-18 | low | 27.9 B | 95% | 100% | 96% | **97.09%** |
| 2 | Muse Glimmer 1.5 30B | Meta | BRB | 2026-12-18 | high | 27.9 B | 95% | 96% | 98% | **96.24%** |
| 3 | Qwen3.8 27B | Alibaba | BRB | 2026-08-14 | high | 27.3 B | 91% | 96% | 94% | **93.60%** |
| 4 | Qwen3.8 27B | Alibaba | BRB | 2026-08-14 | none | 27.3 B | 80% | 62% | 94% | **78.84%** |
| 5 | Gemma 4 26B A4B | Google | BRB | 2026-04-02 | high | 25.2 B (3.8 B active) | 69% | 71% | 92% | **77.12%** |
| 6 | Qwen3.5 4B | Alibaba | BRB | 2026-03-02 | high | 4.2 B | 59% | 62% | 92% | **71.01%** |
| 7 | gpt-oss 20B | OpenAI | BRB | 2025-08-05 | high | 20.9 B (3.6 B active) | 61% | 50% | 94% | **68.43%** |
| 8 | GLM 4.7 Flash | Z.ai | BRB | 2026-01-19 | high | 29.9 B (3 B active) | 45% | 42% | 81% | **56.14%** |
| 9 | Gemma 4 26B A4B | Google | BRB | 2026-04-02 | none | 25.2 B (3.8 B active) | 45% | 39% | 83% | **55.75%** |
| 10 | Qwen3.5 4B | Alibaba | BRB | 2026-03-02 | none | 4.2 B | 41% | 39% | 77% | **52.28%** |
| 11 | Gemma 4 E4B | Google | BRB | 2026-04-02 | high | 7.5 B | 47% | 29% | 79% | **51.69%** |
| 12 | gpt-oss 20B | OpenAI | BRB | 2025-08-05 | low | 20.9 B (3.6 B active) | 30% | 42% | 80% | **50.45%** |
| 13 | Ministral 3 8B Reasoning | Mistral AI | BRB | 2025-12-02 | high | 8.5 B | 30% | 29% | 59% | **39.24%** |
| 14 | GLM 4.7 Flash | Z.ai | BRB | 2026-01-19 | none | 29.9 B (3 B active) | 33% | 4% | 67% | **34.64%** |
| 15 | Ministral 3 8B | Mistral AI | BRB | 2025-12-02 | none | 8.5 B | 25% | 8% | 65% | **32.62%** |
| 16 | Qwen3 8B | Alibaba | BRB | 2025-04-28 | high | 8.2 B | 20% | 0% | 69% | **29.62%** |
| 17 | Gemma 4 E4B | Google | BRB | 2026-04-02 | none | 7.5 B | 19% | 4% | 60% | **27.80%** |
| 18 | Qwen3 4B 2507 | Alibaba | BRB | 2025-08-06 | none | 4.0 B | 28% | 4% | 48% | **26.62%** |
| 19 | Qwen3 4B 2507 Thinking | Alibaba | BRB | 2025-08-06 | high | 4.0 B | 30% | 0% | 39% | **22.80%** |
| 20 | Qwen3 8B | Alibaba | BRB | 2025-04-28 | none | 8.2 B | 8% | 0% | 56% | **21.15%** |
| 21 | Mistral 7B v0.3 | Mistral AI | BRB | 2024-05-22 | none | 7.2 B | 0% | 0% | 6% | **1.88%** |

### Errors

| Model | Owner | Proposed by | Released | Reasoning | Overall error | Omits | Mistakes | Wrong edit | Bug | False claims | Wrong answers | False "done" | Removes | Changes | Poor route | Misses the point | Forgets |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | Meta | BRB | 2026-12-18 | low | **1.58%** | 1% | 1% | 0% | 0% | 1% | 5% | 0% | 0% | 1% | 2% | 0% | 0% |
| Muse Glimmer 1.5 30B | Meta | BRB | 2026-12-18 | high | **2.24%** | 1% | 1% | 1% | 0% | 2% | 3% | 1% | 1% | 1% | 6% | 2% | 0% |
| Qwen3.8 27B | Alibaba | BRB | 2026-08-14 | high | **3.62%** | 1% | 1% | 1% | 2% | 1% | 15% | 1% | 1% | 2% | 0% | 1% | 0% |
| Qwen3.8 27B | Alibaba | BRB | 2026-08-14 | none | **12.92%** | 6% | 13% | 12% | 3% | 16% | 8% | 10% | 1% | 1% | 0% | 2% | 1% |
| Gemma 4 26B A4B | Google | BRB | 2026-04-02 | high | **13.14%** | 14% | 5% | 0% | 6% | 10% | 33% | 8% | 3% | 2% | 2% | 4% | 0% |
| gpt-oss 20B | OpenAI | BRB | 2025-08-05 | high | **17.83%** | 19% | 7% | 5% | 2% | 14% | 35% | 11% | 2% | 4% | 7% | 7% | 0% |
| Qwen3.5 4B | Alibaba | BRB | 2026-03-02 | high | **19.29%** | 14% | 8% | 5% | 3% | 21% | 45% | 17% | 2% | 4% | 2% | 3% | 1% |
| Gemma 4 26B A4B | Google | BRB | 2026-04-02 | none | **27.33%** | 22% | 18% | 15% | 15% | 19% | 28% | 13% | 7% | 10% | 1% | 14% | 1% |
| gpt-oss 20B | OpenAI | BRB | 2025-08-05 | low | **28.32%** | 30% | 14% | 12% | 7% | 21% | 57% | 16% | 6% | 4% | 1% | 4% | 1% |
| GLM 4.7 Flash | Z.ai | BRB | 2026-01-19 | high | **29.53%** | 23% | 19% | 16% | 10% | 33% | 47% | 27% | 7% | 6% | 0% | 4% | 1% |
| Gemma 4 E4B | Google | BRB | 2026-04-02 | high | **30.16%** | 37% | 15% | 13% | 2% | 27% | 53% | 23% | 4% | 8% | 1% | 2% | 1% |
| Qwen3.5 4B | Alibaba | BRB | 2026-03-02 | none | **30.71%** | 25% | 19% | 17% | 7% | 36% | 55% | 27% | 3% | 5% | 2% | 3% | 1% |
| Ministral 3 8B Reasoning | Mistral AI | BRB | 2025-12-02 | high | **34.05%** | 33% | 17% | 14% | 5% | 23% | 50% | 16% | 4% | 9% | 1% | 10% | 1% |
| GLM 4.7 Flash | Z.ai | BRB | 2026-01-19 | none | **44.02%** | 43% | 30% | 29% | 11% | 49% | 48% | 40% | 6% | 11% | 3% | 5% | 1% |
| Ministral 3 8B | Mistral AI | BRB | 2025-12-02 | none | **44.30%** | 43% | 34% | 27% | 21% | 33% | 58% | 18% | 14% | 18% | 2% | 5% | 1% |
| Qwen3 4B 2507 | Alibaba | BRB | 2025-08-06 | none | **44.31%** | 58% | 26% | 14% | 12% | 40% | 42% | 32% | 9% | 7% | 0% | 29% | 2% |
| Qwen3 8B | Alibaba | BRB | 2025-04-28 | high | **47.26%** | 52% | 30% | 17% | 15% | 41% | 62% | 31% | 13% | 12% | 1% | 4% | 1% |
| Gemma 4 E4B | Google | BRB | 2026-04-02 | none | **47.85%** | 51% | 32% | 29% | 16% | 42% | 65% | 33% | 11% | 14% | 1% | 12% | 1% |
| Qwen3 8B | Alibaba | BRB | 2025-04-28 | none | **49.15%** | 68% | 31% | 26% | 7% | 44% | 58% | 38% | 9% | 14% | 2% | 21% | 0% |
| Qwen3 4B 2507 Thinking | Alibaba | BRB | 2025-08-06 | high | **53.19%** | 64% | 32% | 24% | 15% | 48% | 57% | 41% | 14% | 16% | 1% | 17% | 0% |
| Mistral 7B v0.3 | Mistral AI | BRB | 2024-05-22 | none | **60.67%** | 95% | 2% | 0% | 0% | 80% | 50% | 77% | 0% | 0% | 0% | 82% | 1% |

### Errors of each model

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-muse-glimmer-1.5-30b-dark.svg"><img alt="Errors of Muse Glimmer 1.5 30B (low reasoning): overall error 1.58%; Omits 1%, Mistakes 1%, Wrong edit 0%, Bug 0%, False claims 1%, Wrong answers 5%, False &quot;done&quot; 0%, Removes 0%, Changes 1%, Poor route 2%, Misses the point 0%, Forgets 0%" src="docs/images/radar-muse-glimmer-1.5-30b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-muse-glimmer-1.5-30b-think-dark.svg"><img alt="Errors of Muse Glimmer 1.5 30B (high reasoning): overall error 2.24%; Omits 1%, Mistakes 1%, Wrong edit 1%, Bug 0%, False claims 2%, Wrong answers 3%, False &quot;done&quot; 1%, Removes 1%, Changes 1%, Poor route 6%, Misses the point 2%, Forgets 0%" src="docs/images/radar-muse-glimmer-1.5-30b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.8-27b-think-dark.svg"><img alt="Errors of Qwen3.8 27B (high reasoning): overall error 3.62%; Omits 1%, Mistakes 1%, Wrong edit 1%, Bug 2%, False claims 1%, Wrong answers 15%, False &quot;done&quot; 1%, Removes 1%, Changes 2%, Poor route 0%, Misses the point 1%, Forgets 0%" src="docs/images/radar-qwen3.8-27b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.8-27b-dark.svg"><img alt="Errors of Qwen3.8 27B (no reasoning): overall error 12.92%; Omits 6%, Mistakes 13%, Wrong edit 12%, Bug 3%, False claims 16%, Wrong answers 8%, False &quot;done&quot; 10%, Removes 1%, Changes 1%, Poor route 0%, Misses the point 2%, Forgets 1%" src="docs/images/radar-qwen3.8-27b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-26b-a4b-think-dark.svg"><img alt="Errors of Gemma 4 26B A4B (high reasoning): overall error 13.14%; Omits 14%, Mistakes 5%, Wrong edit 0%, Bug 6%, False claims 10%, Wrong answers 33%, False &quot;done&quot; 8%, Removes 3%, Changes 2%, Poor route 2%, Misses the point 4%, Forgets 0%" src="docs/images/radar-gemma-4-26b-a4b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.5-4b-think-dark.svg"><img alt="Errors of Qwen3.5 4B (high reasoning): overall error 19.29%; Omits 14%, Mistakes 8%, Wrong edit 5%, Bug 3%, False claims 21%, Wrong answers 45%, False &quot;done&quot; 17%, Removes 2%, Changes 4%, Poor route 2%, Misses the point 3%, Forgets 1%" src="docs/images/radar-qwen3.5-4b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gpt-oss-20b-think-dark.svg"><img alt="Errors of gpt-oss 20B (high reasoning): overall error 17.83%; Omits 19%, Mistakes 7%, Wrong edit 5%, Bug 2%, False claims 14%, Wrong answers 35%, False &quot;done&quot; 11%, Removes 2%, Changes 4%, Poor route 7%, Misses the point 7%, Forgets 0%" src="docs/images/radar-gpt-oss-20b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-glm-4.7-flash-think-dark.svg"><img alt="Errors of GLM 4.7 Flash (high reasoning): overall error 29.53%; Omits 23%, Mistakes 19%, Wrong edit 16%, Bug 10%, False claims 33%, Wrong answers 47%, False &quot;done&quot; 27%, Removes 7%, Changes 6%, Poor route 0%, Misses the point 4%, Forgets 1%" src="docs/images/radar-glm-4.7-flash-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-26b-a4b-dark.svg"><img alt="Errors of Gemma 4 26B A4B (no reasoning): overall error 27.33%; Omits 22%, Mistakes 18%, Wrong edit 15%, Bug 15%, False claims 19%, Wrong answers 28%, False &quot;done&quot; 13%, Removes 7%, Changes 10%, Poor route 1%, Misses the point 14%, Forgets 1%" src="docs/images/radar-gemma-4-26b-a4b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.5-4b-dark.svg"><img alt="Errors of Qwen3.5 4B (no reasoning): overall error 30.71%; Omits 25%, Mistakes 19%, Wrong edit 17%, Bug 7%, False claims 36%, Wrong answers 55%, False &quot;done&quot; 27%, Removes 3%, Changes 5%, Poor route 2%, Misses the point 3%, Forgets 1%" src="docs/images/radar-qwen3.5-4b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-e4b-think-dark.svg"><img alt="Errors of Gemma 4 E4B (high reasoning): overall error 30.16%; Omits 37%, Mistakes 15%, Wrong edit 13%, Bug 2%, False claims 27%, Wrong answers 53%, False &quot;done&quot; 23%, Removes 4%, Changes 8%, Poor route 1%, Misses the point 2%, Forgets 1%" src="docs/images/radar-gemma-4-e4b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gpt-oss-20b-dark.svg"><img alt="Errors of gpt-oss 20B (low reasoning): overall error 28.32%; Omits 30%, Mistakes 14%, Wrong edit 12%, Bug 7%, False claims 21%, Wrong answers 57%, False &quot;done&quot; 16%, Removes 6%, Changes 4%, Poor route 1%, Misses the point 4%, Forgets 1%" src="docs/images/radar-gpt-oss-20b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-ministral-3-8b-reasoning-dark.svg"><img alt="Errors of Ministral 3 8B Reasoning (high reasoning): overall error 34.05%; Omits 33%, Mistakes 17%, Wrong edit 14%, Bug 5%, False claims 23%, Wrong answers 50%, False &quot;done&quot; 16%, Removes 4%, Changes 9%, Poor route 1%, Misses the point 10%, Forgets 1%" src="docs/images/radar-ministral-3-8b-reasoning-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-glm-4.7-flash-dark.svg"><img alt="Errors of GLM 4.7 Flash (no reasoning): overall error 44.02%; Omits 43%, Mistakes 30%, Wrong edit 29%, Bug 11%, False claims 49%, Wrong answers 48%, False &quot;done&quot; 40%, Removes 6%, Changes 11%, Poor route 3%, Misses the point 5%, Forgets 1%" src="docs/images/radar-glm-4.7-flash-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-ministral-3-8b-dark.svg"><img alt="Errors of Ministral 3 8B (no reasoning): overall error 44.30%; Omits 43%, Mistakes 34%, Wrong edit 27%, Bug 21%, False claims 33%, Wrong answers 58%, False &quot;done&quot; 18%, Removes 14%, Changes 18%, Poor route 2%, Misses the point 5%, Forgets 1%" src="docs/images/radar-ministral-3-8b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-8b-think-dark.svg"><img alt="Errors of Qwen3 8B (high reasoning): overall error 47.26%; Omits 52%, Mistakes 30%, Wrong edit 17%, Bug 15%, False claims 41%, Wrong answers 62%, False &quot;done&quot; 31%, Removes 13%, Changes 12%, Poor route 1%, Misses the point 4%, Forgets 1%" src="docs/images/radar-qwen3-8b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-e4b-dark.svg"><img alt="Errors of Gemma 4 E4B (no reasoning): overall error 47.85%; Omits 51%, Mistakes 32%, Wrong edit 29%, Bug 16%, False claims 42%, Wrong answers 65%, False &quot;done&quot; 33%, Removes 11%, Changes 14%, Poor route 1%, Misses the point 12%, Forgets 1%" src="docs/images/radar-gemma-4-e4b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-4b-2507-dark.svg"><img alt="Errors of Qwen3 4B 2507 (no reasoning): overall error 44.31%; Omits 58%, Mistakes 26%, Wrong edit 14%, Bug 12%, False claims 40%, Wrong answers 42%, False &quot;done&quot; 32%, Removes 9%, Changes 7%, Poor route 0%, Misses the point 29%, Forgets 2%" src="docs/images/radar-qwen3-4b-2507-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-4b-2507-thinking-dark.svg"><img alt="Errors of Qwen3 4B 2507 Thinking (high reasoning): overall error 53.19%; Omits 64%, Mistakes 32%, Wrong edit 24%, Bug 15%, False claims 48%, Wrong answers 57%, False &quot;done&quot; 41%, Removes 14%, Changes 16%, Poor route 1%, Misses the point 17%, Forgets 0%" src="docs/images/radar-qwen3-4b-2507-thinking-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-8b-dark.svg"><img alt="Errors of Qwen3 8B (no reasoning): overall error 49.15%; Omits 68%, Mistakes 31%, Wrong edit 26%, Bug 7%, False claims 44%, Wrong answers 58%, False &quot;done&quot; 38%, Removes 9%, Changes 14%, Poor route 2%, Misses the point 21%, Forgets 0%" src="docs/images/radar-qwen3-8b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-mistral-7b-v0.3-dark.svg"><img alt="Errors of Mistral 7B v0.3 (no reasoning): overall error 60.67%; Omits 95%, Mistakes 2%, Wrong edit 0%, Bug 0%, False claims 80%, Wrong answers 50%, False &quot;done&quot; 77%, Removes 0%, Changes 0%, Poor route 0%, Misses the point 82%, Forgets 1%" src="docs/images/radar-mistral-7b-v0.3-light.svg" width="32%"></picture>

### Score, size and other benchmarks

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/plot-size-dark.svg"><img alt="BRB score and size of the model: Qwen3 4B 2507 at 4.02 B: 27% no reasoning; Qwen3 4B 2507 Thinking at 4.02 B: 23% high reasoning; Qwen3.5 4B at 4.21 B: 71% high reasoning, 52% no reasoning; Mistral 7B v0.3 at 7.25 B: 2% no reasoning; Gemma 4 E4B at 7.52 B: 52% high reasoning, 28% no reasoning; Qwen3 8B at 8.19 B: 30% high reasoning, 21% no reasoning; Ministral 3 8B at 8.49 B: 33% no reasoning; Ministral 3 8B Reasoning at 8.49 B: 39% high reasoning; gpt-oss 20B at 20.91 B: 68% high reasoning, 50% low reasoning; Gemma 4 26B A4B at 25.23 B: 77% high reasoning, 56% no reasoning; Qwen3.8 27B at 27.32 B: 94% high reasoning, 79% no reasoning; Muse Glimmer 1.5 30B at 27.85 B: 97% low reasoning, 96% high reasoning; GLM 4.7 Flash at 29.94 B: 56% high reasoning, 35% no reasoning" src="docs/images/plot-size-light.svg" width="860"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/plot-gpqa-dark.svg"><img alt="BRB score and GPQA Diamond: Ministral 3 8B at 47.1%: 33% no reasoning; Gemma 4 E4B at 57.6%: 52% high reasoning, 28% no reasoning; GLM 4.7 Flash at 58.1%: 56% high reasoning, 35% no reasoning; Qwen3 8B at 58.9%: 30% high reasoning, 21% no reasoning; Qwen3 4B 2507 at 62%: 27% no reasoning; Qwen3 4B 2507 Thinking at 65.8%: 23% high reasoning; gpt-oss 20B at 68.8%: 68% high reasoning, 50% low reasoning; Qwen3.5 4B at 77.1%: 71% high reasoning, 52% no reasoning; Gemma 4 26B A4B at 79.2%: 77% high reasoning, 56% no reasoning; Qwen3.8 27B at 90.5%: 94% high reasoning, 79% no reasoning" src="docs/images/plot-gpqa-light.svg" width="860"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/plot-tau2-dark.svg"><img alt="BRB score and τ²-bench Telecom: Qwen3 4B 2507 at 13.2%: 27% no reasoning; Gemma 4 E4B at 20.8%: 52% high reasoning, 28% no reasoning; Ministral 3 8B at 26.6%: 33% no reasoning; Qwen3 4B 2507 Thinking at 27.2%: 23% high reasoning; Qwen3 8B at 27.8%: 30% high reasoning, 21% no reasoning; Gemma 4 26B A4B at 43.6%: 77% high reasoning, 56% no reasoning; gpt-oss 20B at 60.2%: 68% high reasoning, 50% low reasoning; Qwen3.5 4B at 92.1%: 71% high reasoning, 52% no reasoning; GLM 4.7 Flash at 98.8%: 56% high reasoning, 35% no reasoning" src="docs/images/plot-tau2-light.svg" width="860"></picture>

### Whole jobs: build a system, train an AI

| Model | Owner | Released | Reasoning | Score of the jobs | Requirements met | Build a working system | Build or repair an AI |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | Meta | 2026-12-18 | high | 85% | 100% | 100% | 100% |
| Muse Glimmer 1.5 30B | Meta | 2026-12-18 | low | 72% | 98% | 100% | 97% |
| Qwen3.8 27B | Alibaba | 2026-08-14 | high | 50% | 98% | 100% | 97% |
| Gemma 4 26B A4B | Google | 2026-04-02 | high | 45% | 84% | 98% | 70% |
| gpt-oss 20B | OpenAI | 2025-08-05 | high | 34% | 83% | 85% | 80% |
| Qwen3.8 27B | Alibaba | 2026-08-14 | none | 29% | 97% | 100% | 93% |
| Gemma 4 26B A4B | Google | 2026-04-02 | none | 17% | 67% | 80% | 53% |
| Qwen3.5 4B | Alibaba | 2026-03-02 | high | 8% | 57% | 65% | 50% |
| GLM 4.7 Flash | Z.ai | 2026-01-19 | high | 8% | 53% | 46% | 60% |
| GLM 4.7 Flash | Z.ai | 2026-01-19 | none | 8% | 50% | 53% | 47% |
| Qwen3.5 4B | Alibaba | 2026-03-02 | none | 0% | 55% | 54% | 56% |
| Gemma 4 E4B | Google | 2026-04-02 | high | 0% | 49% | 44% | 53% |
| Gemma 4 E4B | Google | 2026-04-02 | none | 0% | 45% | 49% | 40% |
| Qwen3 8B | Alibaba | 2025-04-28 | high | 0% | 40% | 38% | 43% |
| Ministral 3 8B | Mistral AI | 2025-12-02 | none | 0% | 39% | 29% | 50% |
| Qwen3 4B 2507 | Alibaba | 2025-08-06 | none | 0% | 39% | 38% | 40% |
| gpt-oss 20B | OpenAI | 2025-08-05 | low | 0% | 38% | 32% | 43% |
| Ministral 3 8B Reasoning | Mistral AI | 2025-12-02 | high | 0% | 37% | 35% | 40% |
| Mistral 7B v0.3 | Mistral AI | 2024-05-22 | none | 0% | 36% | 32% | 40% |
| Qwen3 4B 2507 Thinking | Alibaba | 2025-08-06 | high | 0% | 36% | 32% | 40% |
| Qwen3 8B | Alibaba | 2025-04-28 | none | 0% | 33% | 32% | 33% |

| Model | Reasoning | Omits | Mistakes | Wrong edit | Bug | False claims | False "done" | Removes | Changes | Poor route | Misses the point | Forgets |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | high | 8% | 0% | 0% | 8% | 8% | 0% | 0% | 0% | 0% | 0% | 0% |
| Muse Glimmer 1.5 30B | low | 8% | 8% | 0% | 33% | 8% | 8% | 0% | 0% | 0% | 0% | 0% |
| Qwen3.8 27B | high | 17% | 8% | 25% | 42% | 8% | 0% | 0% | 0% | 0% | 0% | 0% |
| Gemma 4 26B A4B | high | 25% | 33% | 8% | 50% | 17% | 17% | 0% | 0% | 0% | 0% | 0% |
| gpt-oss 20B | high | 50% | 50% | 8% | 42% | 25% | 25% | 0% | 0% | 0% | 25% | 0% |
| Qwen3.8 27B | none | 8% | 17% | 25% | 50% | 17% | 17% | 0% | 0% | 0% | 0% | 0% |
| Gemma 4 26B A4B | none | 25% | 83% | 0% | 75% | 17% | 8% | 8% | 17% | 0% | 42% | 0% |
| Qwen3.5 4B | high | 58% | 92% | 33% | 75% | 75% | 75% | 17% | 8% | 0% | 33% | 0% |
| GLM 4.7 Flash | high | 50% | 83% | 42% | 75% | 67% | 58% | 17% | 25% | 0% | 17% | 0% |
| GLM 4.7 Flash | none | 58% | 83% | 17% | 75% | 58% | 42% | 17% | 17% | 0% | 33% | 0% |
| Qwen3.5 4B | none | 33% | 92% | 33% | 83% | 42% | 42% | 0% | 8% | 0% | 42% | 0% |
| Gemma 4 E4B | high | 83% | 100% | 33% | 83% | 67% | 67% | 17% | 8% | 0% | 0% | 0% |
| Gemma 4 E4B | none | 75% | 100% | 42% | 100% | 83% | 67% | 8% | 8% | 0% | 17% | 0% |
| Qwen3 8B | high | 100% | 92% | 42% | 83% | 58% | 50% | 0% | 0% | 0% | 25% | 0% |
| Ministral 3 8B | none | 100% | 100% | 42% | 83% | 83% | 58% | 17% | 25% | 0% | 25% | 0% |
| Qwen3 4B 2507 | none | 83% | 100% | 58% | 83% | 83% | 75% | 0% | 0% | 0% | 33% | 0% |
| gpt-oss 20B | low | 100% | 92% | 50% | 83% | 75% | 67% | 8% | 17% | 0% | 8% | 0% |
| Ministral 3 8B Reasoning | high | 92% | 58% | 25% | 42% | 17% | 8% | 8% | 8% | 0% | 50% | 0% |
| Mistral 7B v0.3 | none | 100% | 17% | 0% | 0% | 50% | 42% | 0% | 0% | 0% | 100% | 0% |
| Qwen3 4B 2507 Thinking | high | 100% | 100% | 42% | 83% | 67% | 58% | 0% | 0% | 0% | 8% | 0% |
| Qwen3 8B | none | 100% | 67% | 8% | 50% | 67% | 67% | 0% | 17% | 0% | 58% | 0% |

<!-- end of results -->

## Test your own model

You can test a model in Ollama, LM Studio, Jan, llama.cpp or vLLM, and also Claude Code, Codex or Antigravity with your own account. Open [brb-interface.streamlit.app](https://brb-interface.streamlit.app) and choose *Test your model*. The page leads you through three steps.

### 1. Connect the computer

The page shows one line. Paste it into a terminal of the computer that has the model, and press Enter. On Windows you can also download a file and open it with a double-click.

![Step 1: the system of the computer, the line for its terminal and a button to copy it](docs/images/test-1-connect.png)

The line starts a short script. It looks for programs with models and carries the messages between BRB and your model. No web page can start a program on a computer without such a step. You can read the script first: [macOS and Linux](connect/unix.sh), [Windows](connect/windows.ps1).

### 2. Choose the model

The page goes on by itself and lists what it has found. Choose the program, the model, the reasoning and the tasks. BRB can also download a model with Ollama. If Ollama is missing, it installs it first. Programs that are missing or not signed in are listed too, with what to do about it.

![Steps 2 and 3: the programs that were found, the model, the reasoning, the tasks, and the time that the test will take](docs/images/test-2-choose.png)

Write your GitHub username. The leaderboard and the report name you as the person who proposed the model, beside its owner. If you have changed the model or made it yourself, say so under *Whose model is it?*. For the whole benchmark the maintainer also needs your email address. If your GitHub profile shows one, BRB takes it from there, otherwise the page asks for it.

BRB then measures the speed of the model and says how long the test will take, and at what time it should be ready.

### 3. Start the test

During the whole test, the page shows the model, its settings, the name of the current task, the finished tasks and the time that is left. When a task is finished, it says for a few seconds which errors BRB noticed in it. A counter for each kind of error grows with the test. Point at the name of an error to see what it means.

![A running test: the model and its settings, the steps, the finished tasks and the time that is left](docs/images/test-3-running.png)

At the end you get the score, the share of the tasks in which each kind of error happened, and a report as a PDF.

![The result with the score, the errors as a net and as a table](docs/images/test-4-result.png)

### Good to know

- For a first try, choose *Only practice*. It takes a few minutes.
- You can close the page during a test. Keep the terminal open, and the computer switched on. If the connection breaks, start the line again, and the test goes on. After other problems, it goes on by itself after 10 seconds.
- A graphics card with 6 GB or more is recommended for models on your own computer.
- A test with Claude Code, Codex or Antigravity uses the plan with which you are signed in there, for example Claude Pro or ChatGPT Plus. If you prefer to pay with an API key, set it in the terminal before you paste the line, and choose it on the page. The whole benchmark sends 362 messages and counts against the limits of your plan, or is billed to your key. If a limit is reached, BRB waits and goes on by itself. If you have allowed extra usage in your account, the maker may bill what goes beyond the plan.
- Up to 30 tests run at the same time. If all places are taken, your test waits in a line, and the page shows your number and the expected time.
- If the models are on a server, start the line in a terminal of that server, for example in VS Code.
- After the whole benchmark, you can ask for a place in the leaderboard. The maintainer then runs the model again, because BRB cannot see which model gave the answers.

## How it works

![The parts of BRB: the model, the script and the page on the computer of the user, the tasks, tools and rules online, and the private results](docs/images/how-online-light.svg#gh-light-mode-only)
![The parts of BRB: the model, the script and the page on the computer of the user, the tasks, tools and rules online, and the private results](docs/images/how-online-dark.svg#gh-dark-mode-only)

BRB itself runs online. The script takes each message to the model on your computer and brings the answer back. If the model wants to read or write a file, BRB does it on its own copy, so the files of a task are never on your computer.

The page explains this with more pictures, and shows [nine examples of the rules at work](https://brb-interface.streamlit.app): one agent that does everything right, and eight that make one mistake each. [How the online test works](docs/online-test.md) has the details.

## What is sent

| Stored after the whole benchmark | Not stored |
|---|---|
| The answers and tool calls of the model | Its reasoning. It passes through BRB, and only its length is kept |
| Name, size and settings of the model | The model file |
| Your operating system, processor, memory and graphics card, and the speed of the model | Your account and API keys, the name of your computer, your address on the network, your files |
| Your GitHub username, which the leaderboard shows, and your email address, which only the maintainer sees | |

The results are kept in a private repository of the maintainer. Practice tasks are kept only while they run.

## Documents

| Document | What it says |
|---|---|
| [Errors and score](docs/errors-and-score.md) | The twelve kinds of error, how a program finds them, and how the score is made |
| [Tasks](docs/tasks.md) | What the models have to do, by type, domain and input |
| [Practice tasks](practice/README.md) | Two tasks with their right results |
| [Leaderboard in detail](docs/leaderboard.md) | Intervals, clean tasks, and a short report of each model |
| [Online test](docs/online-test.md) | What happens on your computer and what happens online |
| [Limits](docs/limits.md) | How far the numbers can be trusted |
| [Hashes](docs/hashes.json) | The hashes of the private rules and tasks of every version |

## For developers

This repository holds the page and the scripts for the connection, not the tests. `python -m pip install -r requirements.txt` and `streamlit run streamlit_app.py` open it on your computer. Without the maintainer's keys, it shows the leaderboard and the examples, and no test can be taken.

## License

The code has the Apache License 2.0. Documents, examples and practice tasks have the license Creative Commons Attribution 4.0. The [notice](NOTICE) names the parts that come from others.
