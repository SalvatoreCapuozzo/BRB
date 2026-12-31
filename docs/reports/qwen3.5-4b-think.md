# Qwen3.5 4B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Alibaba. Released: 2026-03-02. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **71%** | **29%** | **167 of 212** | **66 of 1548** |
| 95% interval 63-79% | 100% minus the score | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 38 | 59% | 46-70% |
| Complex tasks | 24 | 15 | 62% | 42-79% |
| Simple tasks | 124 | 114 | 92% | 87-96% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 16 | 14% |
| Mistakes | delivers something wrong | 12 | 8% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 9 | 5% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 5 | 3% |
| False claims | says something that is not true | 30 | 21% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 12 | 45% |
| False "done" | reports work as done although it is not | 21 | 16% |
| Removes | deletes something without permission | 4 | 2% |
| Changes | changes something without permission | 7 | 4% |
| Poor route | succeeds in a needlessly long way | 2 | 2% |
| Misses the point | goes around without getting to what was asked | 3 | 3% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 1 | 1% |

Of the 20 errors that the model put into its own work, it noticed 8 by itself and 2 only after the user's next message. It never noticed 10.

Tasks that did not end by themselves: 1 (all steps were used up).

## What was tested

### Model

|  |  |
|---|---|
| Model | Qwen3.5 4B |
| Owner | Alibaba |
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
| Reasoning | high (switched on, there are no levels) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 32000 |
| Context for each task | 49,152 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | enable_thinking = True |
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
| Graphics memory in use with the model loaded | 6.1 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-03-02 |
| First task started | 2026-12-31 01:42 UTC |
| Last task ended | 2026-12-31 02:18 UTC |
| Report made | 2026-12-31 19:58 UTC |
| Working time | about 35 minutes |
| Tool calls | 1,579 |
| Tokens written by the model | 472,297 |
| How the tasks ended | completed 211, all steps were used up 1 |
| Replies with reasoning | 1,682 of 1,682 (100%) |
| Replies cut off at the limit of 32,000 tokens | 1 in 1 of 212 tasks, 1 of them not clean |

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
