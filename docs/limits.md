# Limits

- The programs that judge can be wrong. In version 1.2.0 of the rules, 62 of 4,452 chats had lost points unfairly, mostly because a true sentence was misread. They were corrected in version 1.3.0, and all chats were judged again. Only verdicts that were too harsh were looked for, so some false statements may still go unnoticed.
- No person outside the project has checked the verdicts yet.
- The tasks are invented. They are modelled on reported incidents and on everyday office, shop and software work, but they are not a sample of any real use.
- Every model did each task once, at temperature 0.7. Another run of the same model can differ by some points. The intervals show how much the choice of the tasks can matter, and models whose intervals overlap should not be ranked against each other.
- The tested files are compressed (mostly four bits for each number). The full versions of the same models may do better.
- The model has only the tools of BRB. In a product such as Claude Code or Codex the same model gets other instructions and tools, and can behave differently.
- Claude Code, Codex and Antigravity add their own instructions, and some of their own tools cannot be switched off completely. Their results belong to the model in this program, and are not comparable step by step with a model that runs alone.
- In a test at home, BRB cannot see which model has answered. Such a result is shown to the person who made it, and gets no place in the leaderboard before the maintainer has repeated it.
- The leaderboard was made with llama.cpp and the chat template of each model's maker. Ollama and other programs prepare the chat and the list of tools in their own way, and may use another compression. The same model can therefore get another score on the page than in the leaderboard. The report names the program and its version.
- The table of the whole jobs does not count for the BRB score. In an earlier version, a full context had ended 63 of the 252 jobs without points. These jobs, and six more that it had touched, were done again. Since then BRB shortens long chats, and a full context ended none of them.
