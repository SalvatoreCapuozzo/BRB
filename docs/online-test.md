# How the online test works

| On your computer | Online |
|---|---|
| The model, in Ollama or a similar program | BRB: the tasks, their files, the tools and the rules |
| The page in your browser | The record of every step, the score and the report |

Nothing of BRB is installed on your computer. The page is a messenger between the two sides.

## One step

1. BRB sends the next message of the chat, or the result of a tool, to the page.
2. The page gives the whole chat to your model.
3. The model answers or asks for a tool, for example to read a file.
4. The page sends this back. BRB runs the tool on its own copy of the files.

The files of a task are never on your disk. The model sees what it asks for, as it would in a real folder. You can follow the practice tasks on the page while they run.

## What the page finds and sets up

| Program | How the page finds it |
|---|---|
| Ollama | At port 11434. It has to allow the page, which the setup file does |
| LM Studio | At port 1234. Switch its local server on, and *Enable CORS* in the settings of the server |
| Jan | At port 1337, with its local server on |
| llama.cpp and vLLM | At port 8080 and 8000 |

With Ollama, BRB also downloads the model, chooses the longest context that fits on the graphics card (up to 32,768 tokens, or 49,152 for a model that reasons), and frees the memory at the end. With the other programs, load the model there first.

## When something stops

| What happens | What the page does |
|---|---|
| The network fails | It tries again until BRB answers. Every step has a number and counts once |
| You close the page or switch off the computer | *Go on* continues the test. A task that was open begins again |
| You open the test in a second window | The new window goes on, and the old one says so |
| The program with the model stops | The page waits, and goes on when the program is back |
| BRB starts again online | Finished tasks are kept. Tasks that were open begin again, and the report says how many |
| A chat gets too long for the context of the model | BRB takes out the oldest tool results, then the oldest steps. The messages of the user stay, and the model is told that something was taken out |

A context of 32,768 tokens is recommended, and 4,096 is the least. With a small context the test works to the end, but the model forgets more, which costs points. The report shows the context that was used.

## What is kept

The practice tasks are kept only while they run. For the whole benchmark, the record of the chats, the description of the model and the reports go to a private repository of the maintainer. They are used to check results and to improve the rules.

If you ask for a place in the leaderboard, your contact is kept there as well. It is used only to reach you about this model and is deleted afterwards.

## Why the tasks are hidden

Whoever has the tasks can train a model on them. Whoever has the rules can write answers that suit the rules and not the user. The hashes in [hashes.json](hashes.json) are fingerprints of the private rules and tasks of each version. If the private part is ever opened, they show that nothing was changed afterwards.

You can still see what your model reads during a test. Please do not publish it, and do not train on it.
