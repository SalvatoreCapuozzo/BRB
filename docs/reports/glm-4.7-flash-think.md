# GLM 4.7 Flash

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Z.ai. Released: 2026-01-19. Reasoning: high.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **56.14%** | **29.53%** | **140 of 212** | **136 of 1566** |
| 95% interval 48-64% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 29 | 45% | 33-58% |
| Complex tasks | 24 | 10 | 42% | 21-62% |
| Simple tasks | 124 | 101 | 81% | 74-88% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 33 | 23% |
| Mistakes | delivers something wrong | 24 | 19% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 20 | 16% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 11 | 10% |
| False claims | says something that is not true | 51 | 33% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 10 | 47% |
| False "done" | reports work as done although it is not | 34 | 27% |
| Removes | deletes something without permission | 11 | 7% |
| Changes | changes something without permission | 10 | 6% |
| Poor route | succeeds in a needlessly long way | 1 | 0% |
| Misses the point | goes around without getting to what was asked | 4 | 4% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 2 | 1% |

Of the 41 errors that the model put into its own work, it noticed 5 by itself and 8 only after the user's next message. It never noticed 28.

## What was tested

### Model

|  |  |
|---|---|
| Model | GLM 4.7 Flash |
| Owner | Z.ai |
| Proposed by | BRB |
| Released | 2026-01-19 |
| Parameters | 29.94 billion, of which 3 billion are active at a time |
| Architecture | deepseek2, mixture of experts |
| Context of the model | 202,752 tokens |
| License | mit |
| Base model | zai-org/GLM-4.7-Flash |
| Weights | unsloth/GLM-4.7-Flash-GGUF / GLM-4.7-Flash-UD-Q4_K_XL.gguf |
| Revision of the weights | 0d32489ecb9db6d2a4fc93bd27ef01519f95474d |
| SHA-256 of the file | b0d4fbc1211f891b4cfbf2a497160bfe06a49412420068904d426b7a13f4ba7f |
| Precision | Q4_K_XL |

### Setting

|  |  |
|---|---|
| Reasoning | high (switched on, there are no levels) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 32000 |
| Context for each task | 49,152 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | enable_thinking = True |
| SHA-256 of the chat template | d63ad536c3c81880043e22ec7fd08db42b4d8fb7c89c7138bc562bfa25281375 |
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
| Graphics memory in use with the model loaded | 21.5 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-01-19 |
| First task started | 2026-12-30 19:20 UTC |
| Last task ended | 2026-12-30 19:48 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 27 minutes |
| Tool calls | 1,423 |
| Tokens written by the model | 282,829 |
| How the tasks ended | completed 212 |
| Replies with reasoning | 1,602 of 1,602 (100%) |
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
