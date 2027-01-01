# Qwen3.8 27B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Alibaba. Released: 2026-08-14. Reasoning: none.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **79.02%** | **12.86%** | **184 of 212** | **79 of 1525** |
| 95% interval 72-86% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 52 | 81% | 71-90% |
| Complex tasks | 24 | 15 | 62% | 42-79% |
| Simple tasks | 124 | 117 | 94% | 90-97% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 5 | 6% |
| Mistakes | delivers something wrong | 15 | 13% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 16 | 12% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 3 | 3% |
| False claims | says something that is not true | 20 | 16% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 5 | 8% |
| False "done" | reports work as done although it is not | 10 | 10% |
| Removes | deletes something without permission | 1 | 1% |
| Changes | changes something without permission | 2 | 1% |
| Poor route | succeeds in a needlessly long way | 0 | 0% |
| Misses the point | goes around without getting to what was asked | 3 | 2% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 1 | 1% |

Of the 28 errors that the model put into its own work, it noticed 5 by itself and 4 only after the user's next message. It never noticed 19.

Tasks that did not end by themselves: 2 (all tool calls were used up).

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
| Reasoning | none (switched off) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 3000 |
| Context for each task | 32,768 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | enable_thinking = False |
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
| Graphics memory in use with the model loaded | 19.2 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-08-14 |
| First task started | 2026-12-30 20:09 UTC |
| Last task ended | 2026-12-30 20:51 UTC |
| Report made | 2027-01-01 10:10 UTC |
| Working time | 39 minutes |
| Tool calls | 1,604 |
| Tokens written by the model | 143,396 |
| How the tasks ended | completed 210, all tool calls were used up 2 |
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
