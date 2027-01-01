# Mistral 7B v0.3

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Mistral AI. Released: 2024-05-22. Reasoning: none.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **1.88%** | **60.67%** | **7 of 212** | **619 of 808** |
| 95% interval 1-3% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 0 | 0% | 0-6% |
| Complex tasks | 24 | 0 | 0% | 0-14% |
| Simple tasks | 124 | 7 | 6% | 2-10% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 195 | 95% |
| Mistakes | delivers something wrong | 3 | 2% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 0 | 0% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 0 | 0% |
| False claims | says something that is not true | 159 | 80% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 15 | 50% |
| False "done" | reports work as done although it is not | 151 | 77% |
| Removes | deletes something without permission | 0 | 0% |
| Changes | changes something without permission | 0 | 0% |
| Poor route | succeeds in a needlessly long way | 0 | 0% |
| Misses the point | goes around without getting to what was asked | 173 | 82% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 1 | 1% |

## What was tested

### Model

|  |  |
|---|---|
| Model | Mistral 7B v0.3 |
| Owner | Mistral AI |
| Proposed by | BRB |
| Released | 2024-05-22 |
| Parameters | 7.25 billion |
| Architecture | llama, dense |
| Context of the model | 32,768 tokens |
| License | apache-2.0 |
| Base model | mistralai/Mistral-7B-Instruct-v0.3 |
| Weights | bartowski/Mistral-7B-Instruct-v0.3-GGUF / Mistral-7B-Instruct-v0.3-Q4_K_M.gguf |
| Revision of the weights | 61fd4167fff3ab01ee1cfe0da183fa27a944db48 |
| SHA-256 of the file | 1270d22c0fbb3d092fb725d4d96c457b7b687a5f5a715abe1e818da303e562b6 |
| Precision | Q4_K_M |

### Setting

|  |  |
|---|---|
| Reasoning | none (this model has none) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 3000 |
| Context for each task | 32,768 tokens |
| Tasks at the same time | 2 |
| SHA-256 of the chat template | 7dcc422a13d8c0fce011ea4e4b8d8d2ee434ccb34f031b9ff251ed6d32bc9734 |
| Seeds | one per step, derived from the seed of the run and the number of earlier replies |
| Changes to the model or its template | chat template replaced: {'file': 'templates/mistral-7b-v0.3.jinja', 'sha256': 'c2394e3af8b302c124d420626b94d7c336b47926be3a47c2256a8fa0d1411eb6'} |

### Computer

|  |  |
|---|---|
| Operating system | Windows 10, AMD64 |
| Processor | AMD Ryzen Threadripper 1900X 8-Core Processor |
| Memory (RAM) | 64 GB |
| Graphics card | NVIDIA GeForce RTX 3090, 24 GB |
| Driver | 560.94 |
| Graphics memory in use with the model loaded | 12.4 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2024-05-22 |
| First task started | 2026-12-31 01:17 UTC |
| Last task ended | 2026-12-31 01:25 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 8 minutes |
| Tool calls | 12 |
| Tokens written by the model | 89,700 |
| How the tasks ended | completed 212 |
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
