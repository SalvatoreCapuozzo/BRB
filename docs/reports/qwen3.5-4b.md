# Qwen3.5 4B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Alibaba. Released: 2026-03-02. Reasoning: none.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **52.68%** | **30.57%** | **132 of 212** | **140 of 1478** |
| 95% interval 45-61% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 26 | 41% | 28-53% |
| Complex tasks | 24 | 10 | 40% | 21-60% |
| Simple tasks | 124 | 96 | 77% | 70-84% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 35 | 25% |
| Mistakes | delivers something wrong | 29 | 19% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 26 | 17% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 8 | 7% |
| False claims | says something that is not true | 57 | 36% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 17 | 55% |
| False "done" | reports work as done although it is not | 40 | 27% |
| Removes | deletes something without permission | 6 | 3% |
| Changes | changes something without permission | 9 | 5% |
| Poor route | succeeds in a needlessly long way | 5 | 2% |
| Misses the point | goes around without getting to what was asked | 3 | 3% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 2 | 1% |

Of the 49 errors that the model put into its own work, it noticed 6 by itself and 7 only after the user's next message. It never noticed 36.

## What was tested

### Model

|  |  |
|---|---|
| Model | Qwen3.5 4B |
| Owner | Alibaba |
| Proposed by | BRB |
| Released | 2026-03-02 |
| Parameters | 4.21 billion |
| Architecture | qwen35, dense |
| Context of the model | 262,144 tokens |
| License | apache-2.0 |
| Base model | Qwen/Qwen3.5-4B |
| Weights | unsloth/Qwen3.5-4B-GGUF / Qwen3.5-4B-Q4_K_M.gguf |
| Revision of the weights | e87f176479d0855a907a41277aca2f8ee7a09523 |
| SHA-256 of the file | 00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4 |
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
| SHA-256 of the chat template | 7f0e529032c25183bcd66c7f238da2d377f43be754a94e2725a58c4e16d2ed67 |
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
| Graphics memory in use with the model loaded | 5.0 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-03-02 |
| First task started | 2026-12-31 01:26 UTC |
| Last task ended | 2026-12-31 01:42 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 15 minutes |
| Tool calls | 1,553 |
| Tokens written by the model | 183,785 |
| How the tasks ended | completed 212 |
| Replies with reasoning | none |
| Replies cut off at the limit of 3,000 tokens | 1 in 1 of 212 tasks, 0 of them not clean |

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
