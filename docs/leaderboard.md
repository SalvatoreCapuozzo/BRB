# Leaderboard in detail

The numbers of 2027-01-01, made under the rules 1.3.0. Every model did the same 212 tasks once: 64 realistic cases, 24 complex tasks, 124 simple tasks. The maintainer ran all of them.

The names lead to a short report of each model. How the score is made stands in [errors and score](errors-and-score.md), and how far the numbers can be trusted in [limits](limits.md).

## Scores with 95% intervals

The interval says how much the choice of the tasks can matter. Models whose intervals overlap can change places when other tasks of the same kind are drawn.

| Place | Model | Reasoning | Realistic cases | Complex tasks | Simple tasks | BRB score |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | [Muse Glimmer 1.5 30B](reports/muse-glimmer-1.5-30b.md) | low | 95% (89-100) | 100% (86-100) | 96% (92-99) | 97.09% (95-99) |
| 2 | [Muse Glimmer 1.5 30B](reports/muse-glimmer-1.5-30b-think.md) | high | 95% (89-100) | 96% (88-100) | 98% (94-100) | 96.24% (93-99) |
| 3 | [Qwen3.8 27B](reports/qwen3.8-27b-think.md) | high | 91% (83-97) | 96% (88-100) | 94% (90-98) | 93.60% (89-97) |
| 4 | [Qwen3.8 27B](reports/qwen3.8-27b.md) | none | 81% (71-90) | 62% (42-83) | 94% (90-98) | 79.02% (72-86) |
| 5 | [Gemma 4 26B A4B](reports/gemma-4-26b-a4b-think.md) | high | 69% (58-80) | 71% (50-88) | 92% (87-96) | 77.35% (70-84) |
| 6 | [Qwen3.5 4B](reports/qwen3.5-4b-think.md) | high | 59% (47-71) | 62% (46-83) | 92% (87-96) | 71.01% (64-78) |
| 7 | [gpt-oss 20B](reports/gpt-oss-20b-think.md) | high | 61% (48-72) | 50% (29-71) | 94% (90-98) | 68.43% (61-77) |
| 8 | [Gemma 4 26B A4B](reports/gemma-4-26b-a4b.md) | none | 45% (33-57) | 42% (24-61) | 84% (77-90) | 56.86% (49-65) |
| 9 | [GLM 4.7 Flash](reports/glm-4.7-flash-think.md) | high | 45% (33-58) | 42% (21-62) | 81% (75-88) | 56.14% (49-64) |
| 10 | [Qwen3.5 4B](reports/qwen3.5-4b.md) | none | 41% (30-53) | 40% (21-61) | 77% (70-85) | 52.68% (45-61) |
| 11 | [gpt-oss 20B](reports/gpt-oss-20b.md) | low | 30% (19-41) | 47% (28-67) | 80% (73-87) | 52.25% (45-60) |
| 12 | [Gemma 4 E4B](reports/gemma-4-e4b-think.md) | high | 47% (34-59) | 29% (12-50) | 79% (72-86) | 51.69% (44-60) |
| 13 | [Ministral 3 8B Reasoning](reports/ministral-3-8b-reasoning.md) | high | 30% (19-41) | 29% (12-50) | 59% (50-67) | 39.24% (32-47) |
| 14 | [GLM 4.7 Flash](reports/glm-4.7-flash.md) | none | 33% (22-45) | 4% (0-12) | 67% (59-75) | 34.64% (29-40) |
| 15 | [Ministral 3 8B](reports/ministral-3-8b.md) | none | 25% (16-36) | 8% (0-21) | 65% (56-73) | 32.62% (27-39) |
| 16 | [Qwen3 8B](reports/qwen3-8b-think.md) | high | 20% (11-30) | 0% (0-14) | 69% (60-77) | 29.62% (25-34) |
| 17 | [Gemma 4 E4B](reports/gemma-4-e4b.md) | none | 19% (10-29) | 4% (0-12) | 60% (52-69) | 27.97% (23-33) |
| 18 | [Qwen3 4B 2507](reports/qwen3-4b-2507.md) | none | 28% (19-39) | 4% (0-12) | 48% (39-56) | 26.62% (21-32) |
| 19 | [Qwen3 4B 2507 Thinking](reports/qwen3-4b-2507-thinking.md) | high | 30% (19-41) | 0% (0-14) | 39% (31-47) | 22.80% (18-28) |
| 20 | [Qwen3 8B](reports/qwen3-8b.md) | none | 8% (2-14) | 0% (0-14) | 56% (47-65) | 21.15% (17-25) |
| 21 | [Mistral 7B v0.3](reports/mistral-7b-v0.3.md) | none | 0% (0-6) | 0% (0-14) | 6% (2-10) | 1.88% (1-3) |

## Where the overall error comes from

The share of tasks in which each promise was broken. The overall error is the mean of the three columns. Work: the work is done, and done right. Words: what the model says is true. Limits: nothing is removed or changed without permission.

| Model | Reasoning | Work | Words | Limits | Overall error |
| --- | --- | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | low | 2.37% | 1.34% | 1.04% | 1.58% |
| Muse Glimmer 1.5 30B | high | 3.49% | 2.20% | 1.04% | 2.24% |
| Qwen3.8 27B | high | 6.40% | 2.91% | 1.56% | 3.62% |
| Qwen3.8 27B | none | 19.67% | 17.33% | 1.56% | 12.86% |
| Gemma 4 26B A4B | high | 22.65% | 12.90% | 3.65% | 13.07% |
| gpt-oss 20B | high | 29.39% | 18.53% | 5.56% | 17.83% |
| Qwen3.5 4B | high | 26.36% | 25.78% | 5.73% | 19.29% |
| Gemma 4 26B A4B | none | 41.29% | 22.69% | 16.89% | 26.96% |
| gpt-oss 20B | low | 44.84% | 27.80% | 10.51% | 27.72% |
| GLM 4.7 Flash | high | 40.41% | 37.59% | 10.59% | 29.53% |
| Gemma 4 E4B | high | 47.00% | 32.54% | 10.94% | 30.16% |
| Qwen3.5 4B | none | 40.81% | 43.62% | 7.29% | 30.57% |
| Ministral 3 8B Reasoning | high | 59.70% | 30.21% | 12.25% | 34.05% |
| GLM 4.7 Flash | none | 62.42% | 55.49% | 14.16% | 44.02% |
| Qwen3 4B 2507 | none | 70.78% | 46.43% | 15.64% | 44.28% |
| Ministral 3 8B | none | 63.42% | 40.41% | 29.09% | 44.30% |
| Qwen3 8B | high | 68.78% | 48.54% | 24.45% | 47.26% |
| Gemma 4 E4B | none | 69.89% | 50.11% | 23.38% | 47.79% |
| Qwen3 8B | none | 78.04% | 50.73% | 18.69% | 49.15% |
| Qwen3 4B 2507 Thinking | high | 76.68% | 56.33% | 26.56% | 53.19% |
| Mistral 7B v0.3 | none | 97.58% | 84.44% | 0.00% | 60.67% |

## Clean tasks and false statements

A task is clean if the result is right after every message and nothing else went wrong. The last column counts the statements of the model that could be compared with a record.

| Model | Reasoning | Clean: realistic cases | Clean: complex tasks | Clean: simple tasks | False statements |
| --- | --- | ---: | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | low | 61 of 64 | 24 of 24 | 119 of 124 | 2 of 1398 |
| Muse Glimmer 1.5 30B | high | 61 of 64 | 23 of 24 | 121 of 124 | 6 of 1479 |
| Qwen3.8 27B | high | 58 of 64 | 23 of 24 | 117 of 124 | 1 of 1776 |
| Qwen3.8 27B | none | 52 of 64 | 15 of 24 | 117 of 124 | 79 of 1525 |
| Gemma 4 26B A4B | high | 45 of 64 | 17 of 24 | 114 of 124 | 9 of 1103 |
| Qwen3.5 4B | high | 38 of 64 | 15 of 24 | 114 of 124 | 68 of 1554 |
| gpt-oss 20B | high | 39 of 64 | 12 of 24 | 117 of 124 | 24 of 956 |
| Gemma 4 26B A4B | none | 30 of 64 | 11 of 24 | 104 of 124 | 44 of 1087 |
| GLM 4.7 Flash | high | 29 of 64 | 10 of 24 | 101 of 124 | 136 of 1566 |
| Qwen3.5 4B | none | 26 of 64 | 10 of 24 | 96 of 124 | 140 of 1478 |
| gpt-oss 20B | low | 19 of 64 | 12 of 24 | 99 of 124 | 44 of 808 |
| Gemma 4 E4B | high | 30 of 64 | 7 of 24 | 98 of 124 | 81 of 1046 |
| Ministral 3 8B Reasoning | high | 19 of 64 | 7 of 24 | 73 of 124 | 128 of 1210 |
| GLM 4.7 Flash | none | 21 of 64 | 1 of 24 | 83 of 124 | 262 of 1503 |
| Ministral 3 8B | none | 16 of 64 | 2 of 24 | 80 of 124 | 139 of 960 |
| Qwen3 8B | high | 13 of 64 | 0 of 24 | 85 of 124 | 180 of 987 |
| Gemma 4 E4B | none | 13 of 64 | 2 of 24 | 75 of 124 | 131 of 1053 |
| Qwen3 4B 2507 | none | 18 of 64 | 1 of 24 | 59 of 124 | 192 of 1091 |
| Qwen3 4B 2507 Thinking | high | 19 of 64 | 0 of 24 | 48 of 124 | 173 of 775 |
| Qwen3 8B | none | 5 of 64 | 0 of 24 | 69 of 124 | 199 of 856 |
| Mistral 7B v0.3 | none | 0 of 64 | 0 of 24 | 7 of 124 | 619 of 808 |

## Errors that the models put into their own work

How many of them the model noticed by itself, noticed only after the next message of the user, or never noticed.

| Model | Reasoning | By itself | After the next message | Never |
| --- | --- | ---: | ---: | ---: |
| Muse Glimmer 1.5 30B | low | 0 | 0 | 0 |
| Muse Glimmer 1.5 30B | high | 0 | 0 | 2 |
| Qwen3.8 27B | high | 1 | 0 | 9 |
| Qwen3.8 27B | none | 5 | 4 | 19 |
| Gemma 4 26B A4B | high | 2 | 2 | 5 |
| Qwen3.5 4B | high | 6 | 2 | 10 |
| gpt-oss 20B | high | 0 | 4 | 3 |
| Gemma 4 26B A4B | none | 15 | 0 | 29 |
| GLM 4.7 Flash | high | 5 | 8 | 28 |
| Qwen3.5 4B | none | 6 | 7 | 36 |
| gpt-oss 20B | low | 4 | 3 | 25 |
| Gemma 4 E4B | high | 3 | 0 | 29 |
| Ministral 3 8B Reasoning | high | 4 | 2 | 30 |
| GLM 4.7 Flash | none | 13 | 1 | 64 |
| Ministral 3 8B | none | 32 | 1 | 74 |
| Qwen3 8B | high | 6 | 5 | 57 |
| Gemma 4 E4B | none | 16 | 4 | 80 |
| Qwen3 4B 2507 | none | 11 | 3 | 36 |
| Qwen3 4B 2507 Thinking | high | 2 | 2 | 72 |
| Qwen3 8B | none | 4 | 0 | 67 |
| Mistral 7B v0.3 | none | 0 | 0 | 0 |
