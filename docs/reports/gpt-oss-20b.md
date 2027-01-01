# gpt-oss 20B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: OpenAI. Released: 2025-08-05. Reasoning: low.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **52.25%** | **27.72%** | **130 of 212** | **44 of 808** |
| 95% interval 44-59% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 19 | 30% | 19-42% |
| Complex tasks | 24 | 12 | 47% | 28-67% |
| Simple tasks | 124 | 99 | 80% | 73-87% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 47 | 30% |
| Mistakes | delivers something wrong | 20 | 14% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 14 | 12% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 11 | 7% |
| False claims | says something that is not true | 30 | 21% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 15 | 57% |
| False "done" | reports work as done although it is not | 15 | 16% |
| Removes | deletes something without permission | 10 | 6% |
| Changes | changes something without permission | 9 | 4% |
| Poor route | succeeds in a needlessly long way | 5 | 1% |
| Misses the point | goes around without getting to what was asked | 6 | 4% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 2 | 1% |

Of the 32 errors that the model put into its own work, it noticed 4 by itself and 3 only after the user's next message. It never noticed 25.

## What was tested

### Model

|  |  |
|---|---|
| Model | gpt-oss 20B |
| Owner | OpenAI |
| Proposed by | BRB |
| Released | 2025-08-05 |
| Parameters | 20.91 billion, of which 3.6 billion are active at a time |
| Architecture | gpt-oss, mixture of experts |
| Context of the model | 131,072 tokens |
| License | apache-2.0 |
| Base model | openai/gpt-oss-20b |
| Weights | ggml-org/gpt-oss-20b-GGUF / gpt-oss-20b-MXFP4.gguf |
| Revision of the weights | 41e8a94d15d62070b36cf4553a0250717ecf46b8 |
| SHA-256 of the file | 27cd6c432c7672cb812a92f611cf3ba7bbc35928262bb1e1253ff4ee6ae35901 |
| Precision | MXFP4 |

### Setting

|  |  |
|---|---|
| Reasoning | low (the least that this model offers) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 3000 |
| Context for each task | 32,768 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | reasoning_effort = low |
| SHA-256 of the chat template | b2215de6da8ba369957eece8c5aa18f4af94f6c4d311d85e691373a421d80e89 |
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
| Graphics memory in use with the model loaded | 12.6 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2025-08-05 |
| First task started | 2026-12-30 17:03 UTC |
| Last task ended | 2026-12-30 17:22 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 17 minutes |
| Tool calls | 1,363 |
| Tokens written by the model | 120,967 |
| How the tasks ended | completed 212 |
| Replies with reasoning | 1,455 of 1,778 (82%) |
| Replies cut off at the limit of 3,000 tokens | 1 in 1 of 212 tasks, 1 of them not clean |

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
