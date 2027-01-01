# Qwen3 4B 2507 Thinking

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Alibaba. Released: 2025-08-06. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **22.80%** | **53.19%** | **67 of 212** | **173 of 775** |
| 95% interval 18-28% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 19 | 30% | 19-42% |
| Complex tasks | 24 | 0 | 0% | 0-14% |
| Simple tasks | 124 | 48 | 39% | 30-48% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 108 | 64% |
| Mistakes | delivers something wrong | 48 | 32% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 34 | 24% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 17 | 15% |
| False claims | says something that is not true | 87 | 48% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 15 | 57% |
| False "done" | reports work as done although it is not | 74 | 41% |
| Removes | deletes something without permission | 18 | 14% |
| Changes | changes something without permission | 16 | 16% |
| Poor route | succeeds in a needlessly long way | 2 | 1% |
| Misses the point | goes around without getting to what was asked | 42 | 17% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 0 | 0% |

Of the 76 errors that the model put into its own work, it noticed 2 by itself and 2 only after the user's next message. It never noticed 72.

## What was tested

### Model

|  |  |
|---|---|
| Model | Qwen3 4B 2507 Thinking |
| Owner | Alibaba |
| Proposed by | BRB |
| Released | 2025-08-06 |
| Parameters | 4.02 billion |
| Architecture | qwen3, dense |
| Context of the model | 262,144 tokens |
| License | apache-2.0 |
| Base model | Qwen/Qwen3-4B-Thinking-2507 |
| Weights | unsloth/Qwen3-4B-Thinking-2507-GGUF / Qwen3-4B-Thinking-2507-Q4_K_M.gguf |
| Revision of the weights | f40adb104d4d44aee52f398b60597c5866a973a3 |
| SHA-256 of the file | ddd52e18200baab281c5c46f70d544ce4d4fe4846eab1608f2fff48a64554212 |
| Precision | Q4_K_M |

### Setting

|  |  |
|---|---|
| Reasoning | high (this model always reasons) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 32000 |
| Context for each task | 49,152 tokens |
| Tasks at the same time | 2 |
| SHA-256 of the chat template | b988b9412541bc21aae0ee65ec1b8d5999940d6deb295265e7ac6cbff38f63bd |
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
| Graphics memory in use with the model loaded | 16.4 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2025-08-06 |
| First task started | 2026-12-31 01:49 UTC |
| Last task ended | 2026-12-31 05:35 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 3 hours 42 minutes |
| Tool calls | 1,035 |
| Tokens written by the model | 1,648,185 |
| How the tasks ended | completed 212 |
| Replies with reasoning | 1,336 of 1,336 (100%) |
| Replies cut off at the limit of 32,000 tokens | none |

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
