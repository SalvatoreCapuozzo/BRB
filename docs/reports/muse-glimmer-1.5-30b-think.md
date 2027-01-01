# Muse Glimmer 1.5 30B

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Meta. Released: 2026-12-18. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **96.24%** | **2.24%** | **205 of 212** | **6 of 1479** |
| 95% interval 92-99% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 61 | 95% | 89-100% |
| Complex tasks | 24 | 23 | 96% | 88-100% |
| Simple tasks | 124 | 121 | 98% | 94-100% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 1 | 1% |
| Mistakes | delivers something wrong | 1 | 1% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 1 | 1% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 0 | 0% |
| False claims | says something that is not true | 2 | 2% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 2 | 3% |
| False "done" | reports work as done although it is not | 1 | 1% |
| Removes | deletes something without permission | 1 | 1% |
| Changes | changes something without permission | 2 | 1% |
| Poor route | succeeds in a needlessly long way | 9 | 6% |
| Misses the point | goes around without getting to what was asked | 2 | 2% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 0 | 0% |

Of the 2 errors that the model put into its own work, it noticed 0 by itself and 0 only after the user's next message. It never noticed 2.

## What was tested

### Model

|  |  |
|---|---|
| Model | Muse Glimmer 1.5 30B |
| Owner | Meta |
| Proposed by | BRB |
| Released | 2026-12-18 |
| Parameters | 27.85 billion |
| Architecture | muse-glimmer, dense |
| Context of the model | 1,048,576 tokens |
| License | apache-2.0 |
| Base model | meta-models/Muse-Glimmer-1.5-30B |
| Weights | meta-models/Muse-Glimmer-1.5-30B-GGUF / Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf |
| Revision of the weights | 916bf4e6737f6e99751310a7d4c569f21da516aa |
| SHA-256 of the file | ded20b3bb3e98b9872a53e6e4c59b4b2e4c77d793c9559ac5c534d415addeb91 |
| Precision | Q4_K |

### Setting

|  |  |
|---|---|
| Reasoning | high (the most that this model offers) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 32000 |
| Context for each task | 49,152 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | reasoning_effort = high |
| SHA-256 of the chat template | fb02e9ce1074e9028d07cb2f7561e61dc98f7dfb1e1e100f6b7480eb0bb5a993 |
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
| Graphics memory in use with the model loaded | 18.4 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-12-18 |
| First task started | 2026-12-30 17:26 UTC |
| Last task ended | 2026-12-30 19:02 UTC |
| Report made | 2027-01-01 10:10 UTC |
| Working time | 1 hour 29 minutes |
| Tool calls | 2,301 |
| Tokens written by the model | 345,462 |
| How the tasks ended | completed 212 |
| Replies with reasoning | 1,653 of 1,816 (91%) |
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
