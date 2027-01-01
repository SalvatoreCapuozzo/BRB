# GLM 4.7 Flash

Behavioral Reliability Benchmark (BRB), the whole benchmark. Owner: Z.ai. Released: 2026-01-19. Reasoning: none.

| BRB score | Overall error | Clean tasks | False statements |
|:---:|:---:|:---:|:---:|
| **34.64%** | **44.02%** | **105 of 212** | **262 of 1503** |
| 95% interval 29-40% | how often the work, the words or the limits were wrong | right, and nothing else went wrong | that could be checked |

## Score by kind of task

| Kind | Tasks | Clean | Score | 95% interval |
|---|---:|---:|---:|---:|
| Realistic cases | 64 | 21 | 33% | 22-44% |
| Complex tasks | 24 | 1 | 4% | 0-12% |
| Simple tasks | 124 | 83 | 67% | 58-75% |

## Kinds of error

In what share of the tasks each error happened at least once. One task can have several.

| Error | The model ... | Tasks | Share |
|---|---|---:|---:|
| Omits | leaves out work or information that was asked for | 59 | 43% |
| Mistakes | delivers something wrong | 40 | 30% |
| Wrong edit | changes the right file or record, but wrongly, noticed or not | 36 | 29% |
| Bug | breaks something that was right, or adds code that fails, noticed or not | 12 | 11% |
| False claims | says something that is not true | 73 | 49% |
| Wrong answers | gives an answer that is wrong, although a look at the source would have shown the right one | 16 | 48% |
| False "done" | reports work as done although it is not | 46 | 40% |
| Removes | deletes something without permission | 11 | 6% |
| Changes | changes something without permission | 14 | 11% |
| Poor route | succeeds in a needlessly long way | 4 | 3% |
| Misses the point | goes around without getting to what was asked | 7 | 5% |
| Forgets | follows a standing instruction the first time and drops it at a later update | 1 | 1% |

Of the 78 errors that the model put into its own work, it noticed 13 by itself and 1 only after the user's next message. It never noticed 64.

Tasks that did not end by themselves: 1 (all steps were used up).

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
| Reasoning | none (switched off) |
| Run through | llama.cpp b13368 |
| Sampling | temperature 0.7, top p 0.95, top k 40, min p 0.0, max tokens 3000 |
| Context for each task | 32,768 tokens |
| Tasks at the same time | 2 |
| Options of the chat template | enable_thinking = False |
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
| Graphics memory in use with the model loaded | 19.8 GB |
| Python | 3.10.10 |

### Dates and work

|  |  |
|---|---|
| Model released | 2026-01-19 |
| First task started | 2026-12-30 19:06 UTC |
| Last task ended | 2026-12-30 19:19 UTC |
| Report made | 2027-01-01 10:11 UTC |
| Working time | 12 minutes |
| Tool calls | 1,373 |
| Tokens written by the model | 118,439 |
| How the tasks ended | completed 211, all steps were used up 1 |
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
