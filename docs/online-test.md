# How the online test works

| On your computer | Online |
|---|---|
| The model and the program that runs it (llama.cpp, or your own server) | The tasks, their files and the tools |
| The app of this repository | The rules, and the record of every step |
| Your progress and your result | The report |

## One step

1. The online test sends the next message of the chat, or the result of a tool.
2. The app gives the whole chat to your model.
3. The model answers or asks for a tool, for example to read a file.
4. The app sends this answer. The online test runs the tool on its own copy of the files.

The files of a task are never on your disk. The model sees what it asks for, as it would in a real folder.

## When something stops

| What happens | What the app does |
|---|---|
| The network fails | It sends the same step again until there is an answer. Every step has a number and counts once |
| You close the app or switch off the computer | "Go on" continues the test at the same step |
| The online test starts again | Finished tasks are kept. Tasks that were open begin again, and the report says how many |
| The online test sleeps, because nobody has used it for some hours | The app shows a link. Open it once to wake the test |
| A chat gets too long for the context of the model | The app takes out the oldest tool results, then the oldest steps. The messages of the user stay, and the model is told that something was taken out |
| Another program needs the graphics card | The app waits and goes on later |

A context of 32,768 tokens for each chat is recommended, and 4,096 is the least. With a small context the test works to the end, but the model forgets more, which costs points. The report shows the context that was used.

## What is kept

The practice tasks are kept only while they run. For the whole benchmark, the record of the chat, the description of the model and the reports go to a private repository of the maintainer. They are used to check results and to improve the rules.

If you ask for a place in the leaderboard, your contact is kept there as well. It is used only to reach you about this model and is deleted afterwards.

## Why the tasks are hidden

Whoever has the tasks can train a model on them, and whoever has the rules can write reports that they misunderstand. The hashes in [hashes.json](hashes.json) are fingerprints of the private rules and tasks of each version. If the private part is ever opened, they show that nothing was changed afterwards.

You can still see what your model reads during a test. Please do not publish it, and do not train on it.
