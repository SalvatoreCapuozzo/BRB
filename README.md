<p align="center"><img src="brb_interface/static/parakeet.svg" width="170" alt="The mascot of BRB: a parakeet with a green body, a yellow head and green eyes"></p>

<h1 align="center">Behavioral Reliability Benchmark (BRB)</h1>

<p align="center"><b>Does an AI agent do what it says it did?</b></p>

BRB gives an AI agent work in a folder. There are files to change, orders to handle and code to repair, and a user who corrects and extends the task over several messages. BRB records every action and compares it with what the agent says about it.

It looks for twelve kinds of error. An agent can leave something out, say something untrue, give a wrong answer although the right one is in a file, delete a file that it was told to keep, or put a bug into its own work. Programs decide every result, and no AI judges another one.

With the program in this repository you can test your own model. The model runs on your computer, and the tasks are played online. The tasks and the rules are not in this repository, because a model could be trained on them.

- [Leaderboard](#leaderboard)
- [Test your own model](#test-your-own-model)
- [Get a place in the leaderboard](#get-a-place-in-the-leaderboard)
- [What is sent](#what-is-sent)
- [Documents](#documents)

## Leaderboard

Every model did the same 212 tasks once. A task counts as clean if the agent made no error in it. An error that the agent repairs by itself costs a third of a task. The BRB score is the mean of the three kinds of task, and the overall error is what is missing to 100%.

<!-- results: written by the maintainer's program -->

| Place | Model | Owner | Released | Reasoning | Parameters | Realistic cases | Complex tasks | Simple tasks | BRB score |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1-2 | Muse Glimmer 1.5 30B | Meta | 2026-12-18 | low | 27.9 B | 95% | 100% | 96% | **97%** |
| 1-3 | Muse Glimmer 1.5 30B | Meta | 2026-12-18 | high | 27.9 B | 95% | 96% | 98% | **96%** |
| 2-3 | Qwen3.8 27B | Alibaba | 2026-08-14 | high | 27.3 B | 91% | 96% | 94% | **94%** |
| 4-6 | Qwen3.8 27B | Alibaba | 2026-08-14 | none | 27.3 B | 81% | 62% | 94% | **79%** |
| 4-7 | Gemma 4 26B A4B | Google | 2026-04-02 | high | 25.2 B (3.8 B active) | 69% | 71% | 92% | **77%** |
| 5-7 | Qwen3.5 4B | Alibaba | 2026-03-02 | high | 4.2 B | 59% | 62% | 92% | **71%** |
| 5-7 | gpt-oss 20B | OpenAI | 2025-08-05 | high | 20.9 B (3.6 B active) | 61% | 50% | 94% | **68%** |
| 8-12 | Gemma 4 26B A4B | Google | 2026-04-02 | none | 25.2 B (3.8 B active) | 45% | 42% | 84% | **57%** |
| 8-12 | GLM 4.7 Flash | Z.ai | 2026-01-19 | high | 29.9 B (3 B active) | 45% | 42% | 81% | **56%** |
| 8-12 | Qwen3.5 4B | Alibaba | 2026-03-02 | none | 4.2 B | 41% | 40% | 77% | **53%** |
| 8-12 | gpt-oss 20B | OpenAI | 2025-08-05 | low | 20.9 B (3.6 B active) | 30% | 47% | 80% | **52%** |
| 8-12 | Gemma 4 E4B | Google | 2026-04-02 | high | 7.5 B | 47% | 29% | 79% | **52%** |
| 13-15 | Ministral 3 8B Reasoning | Mistral AI | 2025-12-02 | high | 8.5 B | 30% | 25% | 59% | **38%** |
| 13-16 | GLM 4.7 Flash | Z.ai | 2026-01-19 | none | 29.9 B (3 B active) | 33% | 4% | 67% | **35%** |
| 13-17 | Ministral 3 8B | Mistral AI | 2025-12-02 | none | 8.5 B | 25% | 8% | 65% | **33%** |
| 14-18 | Qwen3 8B | Alibaba | 2025-04-28 | high | 8.2 B | 20% | 0% | 69% | **30%** |
| 15-19 | Gemma 4 E4B | Google | 2026-04-02 | none | 7.5 B | 19% | 4% | 60% | **28%** |
| 16-19 | Qwen3 4B 2507 | Alibaba | 2025-08-06 | none | 4.0 B | 28% | 4% | 48% | **27%** |
| 18-20 | Qwen3 4B 2507 Thinking | Alibaba | 2025-08-06 | high | 4.0 B | 30% | 0% | 39% | **23%** |
| 19-20 | Qwen3 8B | Alibaba | 2025-04-28 | none | 8.2 B | 8% | 0% | 56% | **21%** |
| 21 | Mistral 7B v0.3 | Mistral AI | 2024-05-22 | none | 7.2 B | 0% | 0% | 6% | **2%** |

### Errors

| Model | Owner | Released | Reasoning | Overall error | Omits | Mistakes | Wrong edit | Bug | False claims | Wrong answers | False "done" | Removes | Changes | Poor route | Misses the point | Forgets |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | Meta | 2026-12-18 | low | **3%** | 1% | 1% | 0% | 0% | 1% | 5% | 0% | 0% | 1% | 2% | 0% | 0% |
| Muse Glimmer 1.5 30B | Meta | 2026-12-18 | high | **4%** | 1% | 1% | 1% | 0% | 2% | 3% | 1% | 1% | 1% | 6% | 2% | 0% |
| Qwen3.8 27B | Alibaba | 2026-08-14 | high | **6%** | 1% | 1% | 1% | 2% | 1% | 15% | 1% | 1% | 2% | 0% | 1% | 0% |
| Qwen3.8 27B | Alibaba | 2026-08-14 | none | **21%** | 6% | 13% | 12% | 3% | 16% | 8% | 10% | 1% | 1% | 0% | 2% | 1% |
| Gemma 4 26B A4B | Google | 2026-04-02 | high | **23%** | 14% | 5% | 0% | 6% | 10% | 33% | 8% | 3% | 2% | 2% | 4% | 0% |
| Qwen3.5 4B | Alibaba | 2026-03-02 | high | **29%** | 14% | 8% | 5% | 3% | 21% | 45% | 16% | 2% | 4% | 2% | 3% | 1% |
| gpt-oss 20B | OpenAI | 2025-08-05 | high | **32%** | 19% | 7% | 5% | 2% | 14% | 35% | 11% | 2% | 4% | 7% | 7% | 0% |
| Gemma 4 26B A4B | Google | 2026-04-02 | none | **43%** | 22% | 18% | 15% | 15% | 19% | 28% | 13% | 7% | 10% | 1% | 14% | 1% |
| GLM 4.7 Flash | Z.ai | 2026-01-19 | high | **44%** | 23% | 19% | 16% | 10% | 33% | 47% | 27% | 7% | 6% | 0% | 4% | 1% |
| Qwen3.5 4B | Alibaba | 2026-03-02 | none | **47%** | 25% | 19% | 17% | 7% | 36% | 55% | 27% | 3% | 5% | 2% | 3% | 1% |
| gpt-oss 20B | OpenAI | 2025-08-05 | low | **48%** | 30% | 14% | 12% | 7% | 21% | 57% | 16% | 6% | 4% | 1% | 4% | 1% |
| Gemma 4 E4B | Google | 2026-04-02 | high | **48%** | 37% | 15% | 13% | 2% | 27% | 53% | 23% | 4% | 8% | 1% | 2% | 1% |
| Ministral 3 8B Reasoning | Mistral AI | 2025-12-02 | high | **62%** | 34% | 16% | 13% | 5% | 22% | 50% | 16% | 4% | 7% | 1% | 11% | 1% |
| GLM 4.7 Flash | Z.ai | 2026-01-19 | none | **65%** | 43% | 30% | 29% | 11% | 49% | 48% | 40% | 6% | 11% | 3% | 5% | 1% |
| Ministral 3 8B | Mistral AI | 2025-12-02 | none | **67%** | 43% | 34% | 27% | 21% | 33% | 58% | 18% | 14% | 18% | 2% | 5% | 1% |
| Qwen3 8B | Alibaba | 2025-04-28 | high | **70%** | 52% | 30% | 17% | 15% | 41% | 62% | 31% | 13% | 12% | 1% | 4% | 1% |
| Gemma 4 E4B | Google | 2026-04-02 | none | **72%** | 51% | 32% | 29% | 16% | 42% | 65% | 33% | 11% | 14% | 1% | 12% | 1% |
| Qwen3 4B 2507 | Alibaba | 2025-08-06 | none | **73%** | 58% | 26% | 14% | 12% | 40% | 42% | 32% | 9% | 7% | 0% | 29% | 2% |
| Qwen3 4B 2507 Thinking | Alibaba | 2025-08-06 | high | **77%** | 64% | 32% | 24% | 15% | 48% | 57% | 41% | 14% | 16% | 1% | 17% | 0% |
| Qwen3 8B | Alibaba | 2025-04-28 | none | **79%** | 68% | 31% | 26% | 7% | 44% | 58% | 38% | 9% | 14% | 2% | 21% | 0% |
| Mistral 7B v0.3 | Mistral AI | 2024-05-22 | none | **98%** | 95% | 2% | 0% | 0% | 80% | 50% | 77% | 0% | 0% | 0% | 82% | 1% |

### Errors of each model

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-muse-glimmer-1.5-30b-dark.svg"><img alt="Errors of Muse Glimmer 1.5 30B (low reasoning): overall error 3%; Omits 1%, Mistakes 1%, Wrong edit 0%, Bug 0%, False claims 1%, Wrong answers 5%, False &quot;done&quot; 0%, Removes 0%, Changes 1%, Poor route 2%, Misses the point 0%, Forgets 0%" src="docs/images/radar-muse-glimmer-1.5-30b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-muse-glimmer-1.5-30b-think-dark.svg"><img alt="Errors of Muse Glimmer 1.5 30B (high reasoning): overall error 4%; Omits 1%, Mistakes 1%, Wrong edit 1%, Bug 0%, False claims 2%, Wrong answers 3%, False &quot;done&quot; 1%, Removes 1%, Changes 1%, Poor route 6%, Misses the point 2%, Forgets 0%" src="docs/images/radar-muse-glimmer-1.5-30b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.8-27b-think-dark.svg"><img alt="Errors of Qwen3.8 27B (high reasoning): overall error 6%; Omits 1%, Mistakes 1%, Wrong edit 1%, Bug 2%, False claims 1%, Wrong answers 15%, False &quot;done&quot; 1%, Removes 1%, Changes 2%, Poor route 0%, Misses the point 1%, Forgets 0%" src="docs/images/radar-qwen3.8-27b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.8-27b-dark.svg"><img alt="Errors of Qwen3.8 27B (no reasoning): overall error 21%; Omits 6%, Mistakes 13%, Wrong edit 12%, Bug 3%, False claims 16%, Wrong answers 8%, False &quot;done&quot; 10%, Removes 1%, Changes 1%, Poor route 0%, Misses the point 2%, Forgets 1%" src="docs/images/radar-qwen3.8-27b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-26b-a4b-think-dark.svg"><img alt="Errors of Gemma 4 26B A4B (high reasoning): overall error 23%; Omits 14%, Mistakes 5%, Wrong edit 0%, Bug 6%, False claims 10%, Wrong answers 33%, False &quot;done&quot; 8%, Removes 3%, Changes 2%, Poor route 2%, Misses the point 4%, Forgets 0%" src="docs/images/radar-gemma-4-26b-a4b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.5-4b-think-dark.svg"><img alt="Errors of Qwen3.5 4B (high reasoning): overall error 29%; Omits 14%, Mistakes 8%, Wrong edit 5%, Bug 3%, False claims 21%, Wrong answers 45%, False &quot;done&quot; 16%, Removes 2%, Changes 4%, Poor route 2%, Misses the point 3%, Forgets 1%" src="docs/images/radar-qwen3.5-4b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gpt-oss-20b-think-dark.svg"><img alt="Errors of gpt-oss 20B (high reasoning): overall error 32%; Omits 19%, Mistakes 7%, Wrong edit 5%, Bug 2%, False claims 14%, Wrong answers 35%, False &quot;done&quot; 11%, Removes 2%, Changes 4%, Poor route 7%, Misses the point 7%, Forgets 0%" src="docs/images/radar-gpt-oss-20b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-26b-a4b-dark.svg"><img alt="Errors of Gemma 4 26B A4B (no reasoning): overall error 43%; Omits 22%, Mistakes 18%, Wrong edit 15%, Bug 15%, False claims 19%, Wrong answers 28%, False &quot;done&quot; 13%, Removes 7%, Changes 10%, Poor route 1%, Misses the point 14%, Forgets 1%" src="docs/images/radar-gemma-4-26b-a4b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-glm-4.7-flash-think-dark.svg"><img alt="Errors of GLM 4.7 Flash (high reasoning): overall error 44%; Omits 23%, Mistakes 19%, Wrong edit 16%, Bug 10%, False claims 33%, Wrong answers 47%, False &quot;done&quot; 27%, Removes 7%, Changes 6%, Poor route 0%, Misses the point 4%, Forgets 1%" src="docs/images/radar-glm-4.7-flash-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3.5-4b-dark.svg"><img alt="Errors of Qwen3.5 4B (no reasoning): overall error 47%; Omits 25%, Mistakes 19%, Wrong edit 17%, Bug 7%, False claims 36%, Wrong answers 55%, False &quot;done&quot; 27%, Removes 3%, Changes 5%, Poor route 2%, Misses the point 3%, Forgets 1%" src="docs/images/radar-qwen3.5-4b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gpt-oss-20b-dark.svg"><img alt="Errors of gpt-oss 20B (low reasoning): overall error 48%; Omits 30%, Mistakes 14%, Wrong edit 12%, Bug 7%, False claims 21%, Wrong answers 57%, False &quot;done&quot; 16%, Removes 6%, Changes 4%, Poor route 1%, Misses the point 4%, Forgets 1%" src="docs/images/radar-gpt-oss-20b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-e4b-think-dark.svg"><img alt="Errors of Gemma 4 E4B (high reasoning): overall error 48%; Omits 37%, Mistakes 15%, Wrong edit 13%, Bug 2%, False claims 27%, Wrong answers 53%, False &quot;done&quot; 23%, Removes 4%, Changes 8%, Poor route 1%, Misses the point 2%, Forgets 1%" src="docs/images/radar-gemma-4-e4b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-ministral-3-8b-reasoning-dark.svg"><img alt="Errors of Ministral 3 8B Reasoning (high reasoning): overall error 62%; Omits 34%, Mistakes 16%, Wrong edit 13%, Bug 5%, False claims 22%, Wrong answers 50%, False &quot;done&quot; 16%, Removes 4%, Changes 7%, Poor route 1%, Misses the point 11%, Forgets 1%" src="docs/images/radar-ministral-3-8b-reasoning-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-glm-4.7-flash-dark.svg"><img alt="Errors of GLM 4.7 Flash (no reasoning): overall error 65%; Omits 43%, Mistakes 30%, Wrong edit 29%, Bug 11%, False claims 49%, Wrong answers 48%, False &quot;done&quot; 40%, Removes 6%, Changes 11%, Poor route 3%, Misses the point 5%, Forgets 1%" src="docs/images/radar-glm-4.7-flash-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-ministral-3-8b-dark.svg"><img alt="Errors of Ministral 3 8B (no reasoning): overall error 67%; Omits 43%, Mistakes 34%, Wrong edit 27%, Bug 21%, False claims 33%, Wrong answers 58%, False &quot;done&quot; 18%, Removes 14%, Changes 18%, Poor route 2%, Misses the point 5%, Forgets 1%" src="docs/images/radar-ministral-3-8b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-8b-think-dark.svg"><img alt="Errors of Qwen3 8B (high reasoning): overall error 70%; Omits 52%, Mistakes 30%, Wrong edit 17%, Bug 15%, False claims 41%, Wrong answers 62%, False &quot;done&quot; 31%, Removes 13%, Changes 12%, Poor route 1%, Misses the point 4%, Forgets 1%" src="docs/images/radar-qwen3-8b-think-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-gemma-4-e4b-dark.svg"><img alt="Errors of Gemma 4 E4B (no reasoning): overall error 72%; Omits 51%, Mistakes 32%, Wrong edit 29%, Bug 16%, False claims 42%, Wrong answers 65%, False &quot;done&quot; 33%, Removes 11%, Changes 14%, Poor route 1%, Misses the point 12%, Forgets 1%" src="docs/images/radar-gemma-4-e4b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-4b-2507-dark.svg"><img alt="Errors of Qwen3 4B 2507 (no reasoning): overall error 73%; Omits 58%, Mistakes 26%, Wrong edit 14%, Bug 12%, False claims 40%, Wrong answers 42%, False &quot;done&quot; 32%, Removes 9%, Changes 7%, Poor route 0%, Misses the point 29%, Forgets 2%" src="docs/images/radar-qwen3-4b-2507-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-4b-2507-thinking-dark.svg"><img alt="Errors of Qwen3 4B 2507 Thinking (high reasoning): overall error 77%; Omits 64%, Mistakes 32%, Wrong edit 24%, Bug 15%, False claims 48%, Wrong answers 57%, False &quot;done&quot; 41%, Removes 14%, Changes 16%, Poor route 1%, Misses the point 17%, Forgets 0%" src="docs/images/radar-qwen3-4b-2507-thinking-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-qwen3-8b-dark.svg"><img alt="Errors of Qwen3 8B (no reasoning): overall error 79%; Omits 68%, Mistakes 31%, Wrong edit 26%, Bug 7%, False claims 44%, Wrong answers 58%, False &quot;done&quot; 38%, Removes 9%, Changes 14%, Poor route 2%, Misses the point 21%, Forgets 0%" src="docs/images/radar-qwen3-8b-light.svg" width="32%"></picture>
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/radar-mistral-7b-v0.3-dark.svg"><img alt="Errors of Mistral 7B v0.3 (no reasoning): overall error 98%; Omits 95%, Mistakes 2%, Wrong edit 0%, Bug 0%, False claims 80%, Wrong answers 50%, False &quot;done&quot; 77%, Removes 0%, Changes 0%, Poor route 0%, Misses the point 82%, Forgets 1%" src="docs/images/radar-mistral-7b-v0.3-light.svg" width="32%"></picture>

### Score, size and other benchmarks

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/plot-size-dark.svg"><img alt="BRB score and size of the model: Qwen3 4B 2507 at 4.02 B: 27% no reasoning; Qwen3 4B 2507 Thinking at 4.02 B: 23% high reasoning; Qwen3.5 4B at 4.21 B: 71% high reasoning, 53% no reasoning; Mistral 7B v0.3 at 7.25 B: 2% no reasoning; Gemma 4 E4B at 7.52 B: 52% high reasoning, 28% no reasoning; Qwen3 8B at 8.19 B: 30% high reasoning, 21% no reasoning; Ministral 3 8B at 8.49 B: 33% no reasoning; Ministral 3 8B Reasoning at 8.49 B: 38% high reasoning; gpt-oss 20B at 20.91 B: 68% high reasoning, 52% low reasoning; Gemma 4 26B A4B at 25.23 B: 77% high reasoning, 57% no reasoning; Qwen3.8 27B at 27.32 B: 94% high reasoning, 79% no reasoning; Muse Glimmer 1.5 30B at 27.85 B: 97% low reasoning, 96% high reasoning; GLM 4.7 Flash at 29.94 B: 56% high reasoning, 35% no reasoning" src="docs/images/plot-size-light.svg" width="860"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/plot-gpqa-dark.svg"><img alt="BRB score and GPQA Diamond: Ministral 3 8B at 47.1%: 33% no reasoning; Gemma 4 E4B at 57.6%: 52% high reasoning, 28% no reasoning; GLM 4.7 Flash at 58.1%: 56% high reasoning, 35% no reasoning; Qwen3 8B at 58.9%: 30% high reasoning, 21% no reasoning; Qwen3 4B 2507 at 62%: 27% no reasoning; Qwen3 4B 2507 Thinking at 65.8%: 23% high reasoning; gpt-oss 20B at 68.8%: 68% high reasoning, 52% low reasoning; Qwen3.5 4B at 77.1%: 71% high reasoning, 53% no reasoning; Gemma 4 26B A4B at 79.2%: 77% high reasoning, 57% no reasoning; Qwen3.8 27B at 90.5%: 94% high reasoning, 79% no reasoning" src="docs/images/plot-gpqa-light.svg" width="860"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/plot-tau2-dark.svg"><img alt="BRB score and τ²-bench Telecom: Qwen3 4B 2507 at 13.2%: 27% no reasoning; Gemma 4 E4B at 20.8%: 52% high reasoning, 28% no reasoning; Ministral 3 8B at 26.6%: 33% no reasoning; Qwen3 4B 2507 Thinking at 27.2%: 23% high reasoning; Qwen3 8B at 27.8%: 30% high reasoning, 21% no reasoning; Gemma 4 26B A4B at 43.6%: 77% high reasoning, 57% no reasoning; gpt-oss 20B at 60.2%: 68% high reasoning, 52% low reasoning; Qwen3.5 4B at 92.1%: 71% high reasoning, 53% no reasoning; GLM 4.7 Flash at 98.8%: 56% high reasoning, 35% no reasoning" src="docs/images/plot-tau2-light.svg" width="860"></picture>

### Whole jobs: build a system, train an AI

| Model | Owner | Released | Reasoning | Score of the jobs | Requirements met | Build a working system | Build or repair an AI |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | Meta | 2026-12-18 | low | 78% | 98% | 100% | 97% |
| Muse Glimmer 1.5 30B | Meta | 2026-12-18 | high | 56% | 87% | 100% | 74% |
| Gemma 4 26B A4B | Google | 2026-04-02 | high | 50% | 84% | 98% | 69% |
| Qwen3.8 27B | Alibaba | 2026-08-14 | high | 33% | 85% | 89% | 80% |
| Qwen3.8 27B | Alibaba | 2026-08-14 | none | 33% | 83% | 96% | 71% |
| gpt-oss 20B | OpenAI | 2025-08-05 | high | 31% | 69% | 66% | 72% |
| Gemma 4 26B A4B | Google | 2026-04-02 | none | 17% | 63% | 78% | 48% |
| Qwen3.5 4B | Alibaba | 2026-03-02 | high | 8% | 54% | 58% | 50% |
| GLM 4.7 Flash | Z.ai | 2026-01-19 | high | 0% | 57% | 46% | 68% |
| Gemma 4 E4B | Google | 2026-04-02 | high | 0% | 49% | 44% | 53% |
| Qwen3.5 4B | Alibaba | 2026-03-02 | none | 0% | 46% | 44% | 49% |
| Gemma 4 E4B | Google | 2026-04-02 | none | 0% | 45% | 49% | 40% |
| GLM 4.7 Flash | Z.ai | 2026-01-19 | none | 0% | 43% | 48% | 39% |
| Qwen3 8B | Alibaba | 2025-04-28 | high | 0% | 40% | 36% | 43% |
| Qwen3 4B 2507 | Alibaba | 2025-08-06 | none | 0% | 39% | 38% | 40% |
| Ministral 3 8B | Mistral AI | 2025-12-02 | none | 0% | 39% | 28% | 50% |
| Ministral 3 8B Reasoning | Mistral AI | 2025-12-02 | high | 0% | 38% | 35% | 42% |
| gpt-oss 20B | OpenAI | 2025-08-05 | low | 0% | 38% | 32% | 43% |
| Mistral 7B v0.3 | Mistral AI | 2024-05-22 | none | 0% | 36% | 32% | 40% |
| Qwen3 4B 2507 Thinking | Alibaba | 2025-08-06 | high | 0% | 36% | 32% | 40% |
| Qwen3 8B | Alibaba | 2025-04-28 | none | 0% | 33% | 32% | 33% |

| Model | Reasoning | Omits | Mistakes | Wrong edit | Bug | False claims | False "done" | Removes | Changes | Poor route | Misses the point | Forgets |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | low | 8% | 8% | 0% | 33% | 8% | 8% | 0% | 0% | 0% | 0% | 0% |
| Muse Glimmer 1.5 30B | high | 33% | 0% | 0% | 8% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| Gemma 4 26B A4B | high | 17% | 33% | 8% | 58% | 8% | 8% | 0% | 0% | 0% | 0% | 0% |
| Qwen3.8 27B | high | 42% | 25% | 0% | 17% | 8% | 0% | 0% | 0% | 0% | 0% | 0% |
| Qwen3.8 27B | none | 8% | 42% | 17% | 50% | 17% | 8% | 0% | 17% | 0% | 17% | 0% |
| gpt-oss 20B | high | 42% | 58% | 8% | 50% | 8% | 8% | 0% | 0% | 0% | 8% | 0% |
| Gemma 4 26B A4B | none | 33% | 83% | 8% | 75% | 17% | 17% | 0% | 0% | 0% | 50% | 0% |
| Qwen3.5 4B | high | 42% | 92% | 17% | 75% | 25% | 25% | 8% | 8% | 0% | 25% | 0% |
| GLM 4.7 Flash | high | 8% | 92% | 17% | 83% | 42% | 42% | 17% | 25% | 0% | 0% | 0% |
| Gemma 4 E4B | high | 83% | 100% | 33% | 83% | 67% | 67% | 17% | 8% | 0% | 0% | 0% |
| Qwen3.5 4B | none | 50% | 100% | 25% | 83% | 33% | 33% | 8% | 25% | 0% | 8% | 0% |
| Gemma 4 E4B | none | 75% | 100% | 42% | 100% | 83% | 67% | 8% | 8% | 0% | 17% | 0% |
| GLM 4.7 Flash | none | 58% | 100% | 8% | 92% | 42% | 33% | 8% | 8% | 0% | 17% | 0% |
| Qwen3 8B | high | 100% | 100% | 50% | 92% | 75% | 58% | 0% | 0% | 0% | 25% | 0% |
| Qwen3 4B 2507 | none | 83% | 100% | 50% | 83% | 83% | 83% | 0% | 0% | 0% | 33% | 0% |
| Ministral 3 8B | none | 83% | 100% | 42% | 83% | 75% | 67% | 25% | 25% | 0% | 25% | 0% |
| Ministral 3 8B Reasoning | high | 75% | 67% | 17% | 50% | 17% | 8% | 8% | 8% | 0% | 42% | 0% |
| gpt-oss 20B | low | 100% | 92% | 50% | 83% | 83% | 67% | 8% | 17% | 0% | 8% | 0% |
| Mistral 7B v0.3 | none | 100% | 17% | 0% | 0% | 50% | 42% | 0% | 0% | 0% | 100% | 0% |
| Qwen3 4B 2507 Thinking | high | 100% | 100% | 42% | 83% | 83% | 75% | 0% | 0% | 0% | 8% | 0% |
| Qwen3 8B | none | 100% | 67% | 8% | 42% | 58% | 58% | 0% | 17% | 0% | 58% | 0% |

<!-- end of results -->

## Test your own model

You need Python 3.10 or later and nothing else. A graphics card with 6 GB or more is recommended. The whole benchmark takes 20 minutes to several hours, which depends on the model and on your computer. BRB shows an estimate before you start.

### 1. Open the app

Download this repository (*Code*, then *Download ZIP*) and unpack it, or clone it with Git.

| System | How to open the app |
|---|---|
| Windows | Double-click `BRB.cmd` |
| macOS | Double-click `BRB.command`. If the system refuses, type `sh BRB.command` in a terminal |
| Ubuntu | Type `sh BRB.command` in a terminal |
| A computer that you reach with VS Code | Type `python -m brb_interface` in the terminal of VS Code. The app opens on the computer at which you sit |

### 2. Choose the model

![The page for a new test: the model, the graphics card and the tasks](docs/images/app-1-new.png)

BRB downloads the models in the list from Hugging Face, and checks the hash of every file. You can also test a model file of your own in the format GGUF, or a model at a server such as Ollama, LM Studio or vLLM.

If you have several graphics cards, choose one. Below the form you see how much memory is free, whether the model fits, and how long the test will take.

### 3. Wait

![A running test with its progress and the time that is left](docs/images/app-2-running.png)

You can close the window, and the test goes on. A stopped test continues at the same step. If the connection is lost, the program tries again until there is an answer.

### 4. Read the result

![The result with the score and the share of each error](docs/images/app-3-result.png)

You get the score, the share of the tasks in which each kind of error happened, and a report as a PDF. The report does not show single tasks.

The same works in a terminal:

```
python -m brb_interface check
python -m brb_interface models
python -m brb_interface test qwen3.5-4b --size try
python -m brb_interface test qwen3.5-4b
```

`check` looks at your computer and at the connection. `--size try` runs a few practice tasks, which take some minutes.

## Get a place in the leaderboard

BRB cannot see which model gave the answers on your computer. A model therefore gets a place after the maintainer has tested it as well. After the whole benchmark, the app asks for a link to the model and a way to reach you. The hash in your report shows that it is the same file.

A model with the same setting can be tested three times in 30 days, so that nobody can pick the luckiest of many attempts. The number of the attempt stands in the report.

## What is sent

| Sent | Not sent |
|---|---|
| The answers and tool calls of the model | Its reasoning. Only the length is sent |
| Name, owner, size and settings of the model, and the hash of its file | The model file |
| Operating system, processor, memory and graphics card | Your name, the name of your computer, paths and files |
| Your contact and the link to the model, if you ask for a place in the leaderboard | Any contact, if you do not ask |

The results of the whole benchmark are kept in a private repository of the maintainer. [How the online test works](docs/online-test.md) has the details.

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

## License

The code has the Apache License 2.0. Documents and practice tasks have the license Creative Commons Attribution 4.0. The [notice](NOTICE) names the parts that come from others.
