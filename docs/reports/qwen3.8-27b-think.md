# Qwen3.8 27B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Alibaba. Released: 2026-08-14. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **93.60%** | **3.62%** | **198 of 212** | **1 of 1776** |
| 95% interval 90-97% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 58 | 91% | 83-97% |
| Complex tasks | 24 | 23 | 96% | 88-100% |
| Simple tasks | 124 | 117 | 94% | 90-98% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 2 | 1% |
| Mistakes | delivers something wrong | 2 | 1% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 1 | 1% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 3 | 2% |
| False claims | says something that is not true | 1 | 1% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 7 | 15% |
| False "done" | reports work as done although it is not | 1 | 1% |
| Removes | deletes something without permission | 1 | 1% |
| Changes | changes something without permission | 3 | 2% |
| Poor route | succeeds in a needlessly long way | 0 | 0% |
| Misses the point | goes around without getting to what was asked | 1 | 1% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 0 | 0% |

Of the 10 errors that the model put into its own work, it noticed 1 by itself and 0 only after the user's next message. It never noticed 9.

Tasks that did not end by themselves: 1 (all tool calls were used up).

## What was tested

### Model

|  |  |
|---|---|
| Model | Qwen3.8 27B |
| Owner | Alibaba |
| Proposed by | BRB |
| Released | 2026-08-14 |
| Parameters | 27.32 billion |
| Architecture | qwen35, dense |
| Context of the model | 262,144 tokens |
| License | apache-2.0 |
| Base model | Qwen/Qwen3.8-27B |
| Weights | unsloth/Qwen3.8-27B-GGUF / Qwen3.8-27B-UD-Q4_K_M.gguf |
| Revision of the weights | 4af51b3542f775b0a8e4b310bfb3f17e01c306c9 |
| SHA-256 of the file | 1bce504dfecd84153666928a41d8a66706f0158d3a317bc5196b72819d7dc529 |
| Precision | Q4_K_M |

### Setting

|  |  |
|---|---|
| Reasoning | high (switched on, there are no levels) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 32000 |
| Context for each task | 49,152 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | enable_thinking = True |
| SHA-256 of the chat template | 12827f24b742ea4e80cdc12dbcf9622227056b9f797252a3149263d4f9aaadce |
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
| Graphics memory in use with the model loaded | 21.2 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-08-14 |
| First task started | 2026-12-30 20:53 UTC |
| Last task ended | 2026-12-30 22:29 UTC |
| Report made | 2027-01-01 10:10 UTC |
| Working time | 1 hour 35 minutes |
| Tool calls | 1,743 |
| Tokens written by the model | 404,291 |
| How the tasks ended | completed 211, all tool calls were used up 1 |
| Replies with reasoning | 1,471 of 1,471 (100%) |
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
