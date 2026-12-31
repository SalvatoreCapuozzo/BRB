# Ministral 3 8B Reasoning

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Mistral AI. Released: 2025-12-02. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **38%** | **62%** | **98 of 212** | **127 of 1165** |
| 95% interval 31-45% | 100% minus the score | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 19 | 30% | 19-41% |
| Complex tasks | 24 | 6 | 25% | 8-42% |
| Simple tasks | 124 | 73 | 59% | 51-68% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 59 | 34% |
| Mistakes | delivers something wrong | 27 | 16% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 21 | 13% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 7 | 5% |
| False claims | says something that is not true | 42 | 22% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 11 | 50% |
| False "done" | reports work as done although it is not | 31 | 16% |
| Removes | deletes something without permission | 8 | 4% |
| Changes | changes something without permission | 11 | 7% |
| Poor route | succeeds in a needlessly long way | 2 | 1% |
| Misses the point | goes around without getting to what was asked | 25 | 11% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 2 | 1% |

Of the 33 errors that the model put into its own work, it noticed 4 by itself and 1 only after the user's next message. It never noticed 28.

Tasks that did not end by themselves: 1 (the chat was full).

## What was tested

### Model

|  |  |
|---|---|
| Model | Ministral 3 8B Reasoning |
| Owner | Mistral AI |
| Released | 2025-12-02 |
| Parameters | 8.49 billion |
| Architecture | mistral3, dense |
| Context of the model | 262,144 tokens |
| License | apache-2.0 |
| Base model | mistralai/Ministral-3-8B-Reasoning-2512 |
| Weights | mistralai/Ministral-3-8B-Reasoning-2512-GGUF / Ministral-3-8B-Reasoning-2512-Q4_K_M.gguf |
| Revision of the weights | 4413bc9b7b091ddad28101650d1395f5e045a328 |
| SHA-256 of the file | 894aa3645ef8708a81dbe201c26105ce37c4c741252c89c5a78f81b49ac438c6 |
| Precision | Q4_K_M |

### Setting

|  |  |
|---|---|
| Reasoning | high (this model always reasons) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 32000 |
| Context for each task | 49,152 tokens |
| Tasks at the same time | 2 |
| SHA-256 of the chat template | a81fc39c4aa31e4308ed6343d3c4d42d063c8fae0460a51c7ee15df07da7fb69 |
| Seeds | one per step, derived from the seed of the run and the number of earlier replies |
| Changes to the model or its template | chat template replaced: {'file': 'templates/ministral-3-8b-reasoning.jinja', 'sha256': '01c8687ac33388feba4d5340cc9a3ea51650bf09610ab07254671eb0dfa703ab'} |

### Computer

|  |  |
|---|---|
| Operating system | Windows 10, AMD64 |
| Processor | AMD Ryzen Threadripper 1900X 8-Core Processor |
| Memory (RAM) | 64 GB |
| Graphics card | NVIDIA GeForce RTX 3090, 24 GB |
| Driver | 560.94 |
| Graphics memory in use with the model loaded | 17.8 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2025-12-02 |
| First task started | 2026-12-30 22:47 UTC |
| Last task ended | 2026-12-31 00:06 UTC |
| Report made | 2026-12-31 19:59 UTC |
| Working time | about 80 minutes |
| Tool calls | 1,341 |
| Tokens written by the model | 677,635 |
| How the tasks ended | completed 211, the chat was full 1 |
| Replies with reasoning | 1,100 of 1,765 (62%) |
| Replies cut off at the limit of 32,000 tokens | 5 in 3 of 212 tasks, 3 of them not clean |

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
