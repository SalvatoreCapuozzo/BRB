# Gemma 4 E4B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Google. Released: 2026-04-02. Reasoning: none.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **27.97%** | **47.79%** | **90 of 212** | **131 of 1053** |
| 95% interval 23-33% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 13 | 19% | 10-30% |
| Complex tasks | 24 | 2 | 4% | 0-12% |
| Simple tasks | 124 | 75 | 60% | 52-69% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 73 | 51% |
| Mistakes | delivers something wrong | 44 | 32% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 38 | 29% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 21 | 16% |
| False claims | says something that is not true | 60 | 42% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 18 | 65% |
| False "done" | reports work as done although it is not | 42 | 33% |
| Removes | deletes something without permission | 16 | 11% |
| Changes | changes something without permission | 19 | 14% |
| Poor route | succeeds in a needlessly long way | 2 | 1% |
| Misses the point | goes around without getting to what was asked | 21 | 12% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 2 | 1% |

Of the 100 errors that the model put into its own work, it noticed 16 by itself and 4 only after the user's next message. It never noticed 80.

## What was tested

### Model

|  |  |
|---|---|
| Model | Gemma 4 E4B |
| Owner | Google |
| Proposed by | BRB |
| Released | 2026-04-02 |
| Parameters | 7.52 billion |
| Architecture | gemma4, dense |
| Context of the model | 131,072 tokens |
| License | apache-2.0 |
| Base model | google/gemma-4-E4B-it |
| Weights | unsloth/gemma-4-E4B-it-GGUF / gemma-4-E4B-it-Q4_K_M.gguf |
| Revision of the weights | bfc15c382204943c3a8fff0c750b94ae2364d7a3 |
| SHA-256 of the file | 85a896a047553e842f25297ee5b031d64ff30147d9c4af17b1e4b394cd1fab87 |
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
| SHA-256 of the chat template | 74a88f94c57c14e22dcdbe08e94127f42b87c6f584cb73838e73e32126f3f6b3 |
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
| Graphics memory in use with the model loaded | 10.2 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-04-02 |
| First task started | 2026-12-30 15:22 UTC |
| Last task ended | 2026-12-30 15:55 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 33 minutes |
| Tool calls | 1,464 |
| Tokens written by the model | 123,881 |
| How the tasks ended | completed 212 |
| Replies with reasoning | 10 of 2,180 (0%) |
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
