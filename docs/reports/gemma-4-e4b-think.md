# Gemma 4 E4B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Google. Released: 2026-04-02. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **51.69%** | **30.16%** | **135 of 212** | **81 of 1046** |
| 95% interval 44-60% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 30 | 47% | 34-59% |
| Complex tasks | 24 | 7 | 29% | 12-50% |
| Simple tasks | 124 | 98 | 79% | 72-86% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 51 | 37% |
| Mistakes | delivers something wrong | 21 | 15% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 18 | 13% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 2 | 2% |
| False claims | says something that is not true | 33 | 27% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 14 | 53% |
| False "done" | reports work as done although it is not | 26 | 23% |
| Removes | deletes something without permission | 7 | 4% |
| Changes | changes something without permission | 11 | 8% |
| Poor route | succeeds in a needlessly long way | 1 | 1% |
| Misses the point | goes around without getting to what was asked | 7 | 2% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 2 | 1% |

Of the 32 errors that the model put into its own work, it noticed 3 by itself and 0 only after the user's next message. It never noticed 29.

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
| Reasoning | high (switched on, there are no levels) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 32000 |
| Context for each task | 49,152 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | enable_thinking = True |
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
| Graphics memory in use with the model loaded | 5.1 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-04-02 |
| First task started | 2026-12-31 00:28 UTC |
| Last task ended | 2026-12-31 01:48 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 1 hour 18 minutes |
| Tool calls | 1,246 |
| Tokens written by the model | 403,636 |
| How the tasks ended | completed 212 |
| Replies with reasoning | 1,679 of 1,679 (100%) |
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
