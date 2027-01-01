# How the online test works

| On your computer | Online |
|---|---|
| The model, in Ollama or a similar program, or Claude Code, Codex or Antigravity | BRB: the tasks, their files, the tools and the rules |
| The script in your terminal, which carries the messages | The record of every step, the score and the report |
| The page in your browser, which shows what happens | |

Nothing of BRB is installed on your computer. The script lives in a temporary folder and deletes it when it ends.

## One step

1. BRB sends the next message of the chat, or the result of a tool, to the script.
2. The script gives it to your model.
3. The model answers or asks for a tool, for example to read a file.
4. The script sends this back. BRB runs the tool on its own copy of the files.

The files of a task are never on your disk. The model sees what it asks for, as it would in a real folder. You can follow the practice tasks on the page while they run.

## What the script does

The scripts for [macOS and Linux](../connect/unix.sh) and for [Windows](../connect/windows.ps1) are short and can be read. BRB can ask them for these things and no others:

| Request | What happens |
|---|---|
| Look around | It looks for programs with models, and at the system, processor, memory and graphics card. If Ollama or LM Studio is installed but not running, it starts it |
| Ask a model | It passes one question to a program on the same computer. Only the addresses that are written in the script can be reached |
| Install Ollama | It runs the installer from ollama.com, only if you have chosen a model to download and Ollama is missing |
| Start Claude Code, Codex or Antigravity | It starts the program in an empty temporary folder, with its own tools switched off as far as the program allows. The program gets the tools of BRB instead |

It opens no door into your computer: it asks BRB for work, and nobody can reach it from outside. The line on the page holds a random code that belongs to your page alone, so please do not share it. The script ends with Ctrl+C, when its terminal is closed, or 40 minutes after the last test if the page is closed as well.

## Which programs it finds

| Program | How the script finds it |
|---|---|
| Ollama | At port 11434, or the one in `OLLAMA_HOST` |
| LM Studio | With its command `lms`, or at port 1234. The script switches its server on, and off again at the end |
| Jan | At port 1337, with its local server on |
| llama.cpp and vLLM | At port 8080 and 8000 |
| Claude Code, Codex, Antigravity | As a command, or in the extensions of VS Code and Cursor. You have to be signed in there |

With Ollama and LM Studio, BRB loads the model itself. With Ollama it also chooses the longest context that fits on the graphics card (up to 32,768 tokens, or 49,152 for a model that reasons), and frees the memory at the end. With Jan, llama.cpp and vLLM, load the model there first.

## How the time is known

For a model on your computer, BRB loads the model and lets it write a short text. The time follows from the speed and from the length of the chats of other models. During the test, it is worked out again after every task from the time that the model really needed. Some tasks take much longer than others, so BRB counts each task with the length that it usually has. The page shows hours and minutes, and the time of day when the test should be ready. For Claude Code, Codex and Antigravity, the first estimate is about ten seconds for each message.

## Many users at the same time

Up to 30 tests run at the same time, and every one has its own tasks and files. The models run on the computers of their users, so one test does not slow down another. When all places are taken, a new test waits in a line. The page shows its number and when a place should be free, and the test then starts by itself.

A test that is stopped gives its place to the next one. So does a computer that has been out of reach for three minutes while others wait. Its test goes on from the same step when it comes back.

## What the page shows during a test

The page names the current task. The [list of all tasks](tasks.md) says what each one is about. When a task is finished, the rules check it, and the page shows for a few seconds which kinds of error they found. Below it, a counter for each kind grows with the test. One task can have several errors.

## Claude Code, Codex and Antigravity

These programs run with your own account, and the messages of the tasks go to Anthropic, OpenAI or Google. BRB sees the answers, the tool calls and the name of the model.

BRB looks for a plan first, for example Claude Pro or ChatGPT Plus, and chooses it if there is one. The script then starts the program without the API keys that are set on your computer, because a key is billed for each use. If you want to pay with a key, set it in the terminal before you paste the line, and choose *API key* under *Paid with*. The names are `ANTHROPIC_API_KEY`, `CODEX_API_KEY` or `OPENAI_API_KEY`, and `GEMINI_API_KEY`. The key stays on your computer: the script passes on only how you are signed in and whether there is a key.

If a program is missing, the page shows the lines that install it and sign you in. BRB needs the command line programs `claude`, `codex` and `agy`. The desktop apps of ChatGPT and Antigravity alone are not enough.

A subscription can reach its limit during the whole benchmark. BRB then tries again every ten minutes, for more than six hours, and goes on by itself. You can also stop the test and go on later.

The program adds its own instructions to those of BRB. The result therefore describes the model in this program, and its name in the report says so, for example *Sonnet 5.6 in Claude Code*.

## When something stops

| What happens | What BRB does |
|---|---|
| The network fails | The script tries again until BRB answers. Every step has a number and counts once |
| You close the page | The test goes on, as long as the terminal is open |
| You close the terminal or switch off the computer | The page says so. Start the line again, and the test goes on. The step that was open is done again; with Claude Code, Codex and Antigravity it is the whole task |
| The program with the model stops | The page says so and counts down 10 seconds. Then the test goes on by itself, or at once with *Go on now*. After ten rounds without any progress it stops and keeps what is done; with a subscription after three, because every try uses your plan |
| The model writes the same words again and again, and Ollama ends the answer with the error 500, "token repeat limit reached" | BRB keeps what the model had written until then. It counts as an answer that was cut off, and the test goes on |
| The model gives an answer that BRB cannot read, for example hundreds of tool calls at once | The page shows what was wrong and how the answer looked, with a button to copy it. BRB asks the same question again. After three such answers in a row, the step counts as unreadable, as in every other run |
| BRB starts again online, or sleeps because nobody has visited it for 12 hours | Finished tasks are kept. Open the page again in the same browser, and the test goes on. Tasks that were open begin again, and the report says how many |
| A chat gets too long for the context of the model | BRB takes out the oldest tool results, then the oldest steps. The messages of the user stay, and the model is told that something was taken out |

A context of 32,768 tokens is recommended, and 4,096 is the least. With a small context the test works to the end, but the model forgets more, which costs points. The report shows the context that was used.

## Your own model

Before the test, the page asks whose model it is:

| Choice | Owner in the leaderboard | Proposed by |
|---|---|---|
| A model as its maker published it | the maker, for example Alibaba | your GitHub name |
| A model that you have changed, for example fine-tuned | the maker of the original | your GitHub name, with the name of the original |
| A model that you have made yourself | your GitHub name | your GitHub name |

Your GitHub name is needed in every case, and GitHub has to know it. BRB cannot check that the name is yours. The maintainer does this before a model gets a place.

For the whole benchmark, BRB also needs an email address, so that the maintainer can write to you about the model. If your GitHub profile shows an address, BRB takes that one. Otherwise the page asks for it.

## A place in the leaderboard

After the whole benchmark, you can ask for a place in the leaderboard. This needs a link to the model, except for Claude Code, Codex and Antigravity. The maintainer runs the model again before it gets a place, because BRB cannot see which model has answered on a computer that it does not control. The same model can take the whole benchmark three times in 30 days, and each report says which attempt it was.

## What is kept

The practice tasks are kept only while they run. For the whole benchmark, the record of the chats, the description of the model and the reports go to a private repository of the maintainer. They are used to check results and to improve the rules.

Your GitHub name and your email address are kept there as well. The address is used only to reach you about this model and never appears on the page or in a report. Write to the maintainer if it should be deleted.

## Why the tasks are hidden

Whoever has the tasks can train a model on them. Whoever has the rules can write answers that suit the rules and not the user. The hashes in [hashes.json](hashes.json) are fingerprints of the private rules and tasks of each version. If the private part is ever opened, they show that nothing was changed afterwards.

You can still see what your model reads during a test. Please do not publish it, and do not train on it.
