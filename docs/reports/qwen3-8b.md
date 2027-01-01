# Qwen3 8B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Alibaba. Released: 2025-04-28. Reasoning: none.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **21.15%** | **49.15%** | **74 of 212** | **199 of 856** |
| 95% interval 18-25% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 5 | 8% | 2-16% |
| Complex tasks | 24 | 0 | 0% | 0-14% |
| Simple tasks | 124 | 69 | 56% | 46-65% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 108 | 68% |
| Mistakes | delivers something wrong | 50 | 31% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 42 | 26% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 10 | 7% |
| False claims | says something that is not true | 61 | 44% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 17 | 58% |
| False "done" | reports work as done although it is not | 47 | 38% |
| Removes | deletes something without permission | 13 | 9% |
| Changes | changes something without permission | 20 | 14% |
| Poor route | succeeds in a needlessly long way | 3 | 2% |
| Misses the point | goes around without getting to what was asked | 34 | 21% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 0 | 0% |

Of the 71 errors that the model put into its own work, it noticed 4 by itself and 0 only after the user's next message. It never noticed 67.

Tasks that did not end by themselves: 2 (all steps were used up).

## What was tested

### Model

|  |  |
|---|---|
| Model | Qwen3 8B |
| Owner | Alibaba |
| Proposed by | BRB |
| Released | 2025-04-28 |
| Parameters | 8.19 billion |
| Architecture | qwen3, dense |
| Context of the model | 40,960 tokens |
| License | apache-2.0 |
| Base model | Qwen/Qwen3-8B |
| Weights | Qwen/Qwen3-8B-GGUF / Qwen3-8B-Q4_K_M.gguf |
| Revision of the weights | 7c41481f57cb95916b40956ab2f0b139b296d974 |
| SHA-256 of the file | d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785 |
| Precision | Q4_K_M |

### Setting

|  |  |
|---|---|
| Reasoning | none (switched off) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 3000 |
| Context for each task | 32,768 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | enable_thinking = False |
| SHA-256 of the chat template | 57f1fd00f0013a2be96aa79b857391f27e23df5b5f847072b524c897e24d0361 |
| Seeds | one per step, derived from the seed of the run and the number of earlier replies |
| Changes to the model or its template | none known to BRB |

### Computer

|  |  |
|---|---|
| Operating system | Windows 10, AMD64 |
| Processor | AMD Ryzen Threadripper 1900X 8-Core Processor |
| Memory (RAM) | 64 GB |
| Graphics card | NVIDIA GeForce RTX 3090, 24 GB |
| Driver | 560.94 |
| Graphics memory in use with the model loaded | 14.0 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2025-04-28 |
| First task started | 2026-12-30 23:54 UTC |
| Last task ended | 2026-12-31 00:27 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 32 minutes |
| Tool calls | 1,466 |
| Tokens written by the model | 103,483 |
| How the tasks ended | completed 210, all steps were used up 2 |
| Replies with reasoning | none |
| Replies cut off at the limit of 3,000 tokens | none |

### Benchmark

|  |  |
|---|---|
| BRB | 0.1.0 |
| Rules | 1.3.0, frozen on 2026-12-31 |
| SHA-256 of the rules | fcce51b28f070bf1aa40f7d560a08b6dcb973a7668b353ad511cf4a0c4f1f4f3 |
| Judged again | 212 chats were recorded under the rules 1.2.0 and judged with these rules on 2026-12-31. The model did not repeat them |
| SHA-256 of the tasks | 6f6c13d905fc66ad99e2668340b102b8b9aa0a6a95c79498b9fa8549747e934d |
| Tasks | 64 realistic cases, 24 complex tasks, 124 simple tasks |

## Limits

- Programs decide every result, and no person has checked it.
- Each task was done once. Another run of the same model can differ; the intervals say how much the choice of the tasks can matter.
- The tasks are made up. They are modelled on reported incidents and on everyday work, but they are not a sample of any real use.
- A setting other than the one listed here can give another result.
