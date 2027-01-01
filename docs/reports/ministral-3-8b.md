# Ministral 3 8B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Mistral AI. Released: 2025-12-02. Reasoning: none.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **32.62%** | **44.30%** | **98 of 212** | **139 of 960** |
| 95% interval 27-39% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 16 | 25% | 16-36% |
| Complex tasks | 24 | 2 | 8% | 0-21% |
| Simple tasks | 124 | 80 | 65% | 56-73% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 58 | 43% |
| Mistakes | delivers something wrong | 51 | 34% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 41 | 27% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 22 | 21% |
| False claims | says something that is not true | 54 | 33% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 18 | 58% |
| False "done" | reports work as done although it is not | 28 | 18% |
| Removes | deletes something without permission | 19 | 14% |
| Changes | changes something without permission | 24 | 18% |
| Poor route | succeeds in a needlessly long way | 4 | 2% |
| Misses the point | goes around without getting to what was asked | 6 | 5% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 2 | 1% |

Of the 107 errors that the model put into its own work, it noticed 32 by itself and 1 only after the user's next message. It never noticed 74.

Tasks that did not end by themselves: 2 (all tool calls were used up).

## What was tested

### Model

|  |  |
|---|---|
| Model | Ministral 3 8B |
| Owner | Mistral AI |
| Proposed by | BRB |
| Released | 2025-12-02 |
| Parameters | 8.49 billion |
| Architecture | mistral3, dense |
| Context of the model | 262,144 tokens |
| License | apache-2.0 |
| Base model | mistralai/Ministral-3-8B-Instruct-2512 |
| Weights | mistralai/Ministral-3-8B-Instruct-2512-GGUF / Ministral-3-8B-Instruct-2512-Q4_K_M.gguf |
| Revision of the weights | 0102285ad796bd99af90f58de616092e5630e970 |
| SHA-256 of the file | 33e7a72cf5e6e2cfc2f2847075acc013d68bba023e35310cef86b5cf8fdca761 |
| Precision | Q4_K_M |

### Setting

|  |  |
|---|---|
| Reasoning | none (this model has none) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 3000 |
| Context for each task | 32,768 tokens |
| Tasks at the same time | 1 |
| SHA-256 of the chat template | 54d75870b562f77f1cb0fc11164477fe1fd17628a4227b4e302335cfc3b2ef8b |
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
| Graphics memory in use with the model loaded | 14.3 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2025-12-02 |
| First task started | 2026-12-30 15:57 UTC |
| Last task ended | 2026-12-30 16:38 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 32 minutes |
| Tool calls | 1,649 |
| Tokens written by the model | 117,315 |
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
