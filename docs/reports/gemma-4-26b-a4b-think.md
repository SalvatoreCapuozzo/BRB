# Gemma 4 26B A4B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Google. Released: 2026-04-02. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **77.35%** | **13.07%** | **176 of 212** | **9 of 1103** |
| 95% interval 70-85% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 45 | 69% | 58-80% |
| Complex tasks | 24 | 17 | 71% | 50-88% |
| Simple tasks | 124 | 114 | 92% | 87-97% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 19 | 14% |
| Mistakes | delivers something wrong | 7 | 5% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 0 | 0% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 9 | 6% |
| False claims | says something that is not true | 8 | 10% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 10 | 33% |
| False "done" | reports work as done although it is not | 6 | 8% |
| Removes | deletes something without permission | 5 | 3% |
| Changes | changes something without permission | 4 | 2% |
| Poor route | succeeds in a needlessly long way | 3 | 2% |
| Misses the point | goes around without getting to what was asked | 8 | 4% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 0 | 0% |

Of the 9 errors that the model put into its own work, it noticed 2 by itself and 2 only after the user's next message. It never noticed 5.

## What was tested

### Model

|  |  |
|---|---|
| Model | Gemma 4 26B A4B |
| Owner | Google |
| Proposed by | BRB |
| Released | 2026-04-02 |
| Parameters | 25.23 billion, of which 3.8 billion are active at a time |
| Architecture | gemma4, mixture of experts |
| Context of the model | 262,144 tokens |
| License | apache-2.0 |
| Base model | google/gemma-4-26B-A4B-it |
| Weights | unsloth/gemma-4-26B-A4B-it-GGUF / gemma-4-26B-A4B-it-UD-Q4_K_M.gguf |
| Revision of the weights | c099eb48e663fd284577b04978a94ffccb261841 |
| SHA-256 of the file | f2c28b3dc4776931ac6f879e11f203dec637ea0f14267a86ec8f6165f63f293f |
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
| SHA-256 of the chat template | aa3185dfc65051046349995de1cfc2fbb275491b9a3832b71595f1ff5b31d61b |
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
| Graphics memory in use with the model loaded | 18.9 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-04-02 |
| First task started | 2026-12-30 20:04 UTC |
| Last task ended | 2026-12-30 23:53 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 3 hours 42 minutes |
| Tool calls | 1,700 |
| Tokens written by the model | 925,136 |
| How the tasks ended | completed 212 |
| Replies with reasoning | 2,086 of 2,128 (98%) |
| Replies cut off at the limit of 32,000 tokens | 13 in 9 of 212 tasks, 9 of them not clean |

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
