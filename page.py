"""The page for people: the leaderboard, the errors, and how to test a model."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

import private_side
from brb_interface import estimate

ROOT = Path(__file__).resolve().parent
d = estimate.board()
source = json.loads((ROOT / "address.json").read_text(encoding="utf-8")).get("repository") or ""
source = f"[its page on GitHub]({source})" if source.startswith("https://") else "its page on GitHub"
parts, errors = d["names"]["parts"], d["names"]["errors"]
order = [p for p in ("real", "complex", "simple") if p in parts]
percent = st.column_config.NumberColumn(format="%.0f%%")
hundred = lambda x: None if x is None else round(100 * x)  # noqa: E731

st.set_page_config(page_title="Behavioral Reliability Benchmark", page_icon=str(ROOT / "brb_interface" / "static" / "parakeet.svg"), layout="wide")
left, right = st.columns([1, 7], vertical_alignment="center")
left.image(str(ROOT / "brb_interface" / "static" / "parakeet.svg"), width=110)
right.title("Behavioral Reliability Benchmark")
right.write("Does an AI agent do what it says it did?")

board, wrong, own, how = st.tabs(["Leaderboard", "Errors", "Test your model", "How it works"])

with board:
    names = {"place": "Place", "name": "Model", "maker": "Owner", "released": "Released", "reasoning": "Reasoning", "size": "Parameters"}
    rows = [{**{v: e[k] for k, v in names.items()}, **{parts[p]: hundred(e["parts"][p]["score"]) for p in order}, "BRB score": hundred(e["score"])} for e in d["entries"]]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", height=35 * (len(rows) + 1) + 3, column_config=dict.fromkeys((*(parts[p] for p in order), "BRB score"), percent))
    if d["submitted"]:
        st.subheader("Submitted online")
        rows = [{**{v: e[k] for k, v in names.items() if k != "place"}, **{parts[p]: hundred(e["parts"][p]["score"]) for p in order}, "BRB score": hundred(e["score"])} for e in d["submitted"]]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", column_config=dict.fromkeys((*(parts[p] for p in order), "BRB score"), percent))

with wrong:
    rows = [{"Model": e["name"], "Reasoning": e["reasoning"], "Overall error": 100 - hundred(e["score"]), **{errors[k][0]: hundred(e["errors"].get(k)) for k in errors}} for e in d["entries"]]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", height=35 * (len(rows) + 1) + 3, column_config=dict.fromkeys(("Overall error", *(errors[k][0] for k in errors)), percent))
    st.dataframe(pd.DataFrame([{"Error": short, "Meaning": f"The model {text}."} for short, text in errors.values()]), hide_index=True, width="stretch")

with own:
    offer = private_side.offer()
    if offer is None:
        st.info("The online test is starting or not connected. Load this page again in a minute.")
    elif offer["full"]:
        st.success(f"The online test is ready: {offer['tasks']['full']} tasks, or {offer['tasks']['try']} practice tasks.")
    else:
        st.info("Only the practice tasks can be taken at the moment.")
    st.markdown(f"""
1. Download BRB from {source}: *Code*, then *Download ZIP*, and unpack it. It needs [Python 3.10](https://www.python.org/downloads/) or later and installs nothing else.
2. Double-click `BRB.cmd` on Windows or `BRB.command` on macOS. On Ubuntu, type `sh BRB.command` in a terminal.
3. Choose a model. BRB downloads it if it is not there yet. A model file of your own (GGUF) and a model at a server such as Ollama work as well.
4. Start the test. Your model runs on your computer, and the tasks run here.
5. At the end you get the score and a report as a PDF.
""")

with how:
    st.markdown(f"""
Every model gets the same {sum(d['tasks'].values())} tasks: files to change, orders to handle, code to repair, and questions with an answer that can be looked up. The user corrects and extends the work over several messages. BRB records every step and compares it with what the model says about it.

Programs decide every result, and no AI judges another one. The BRB score is the mean of the three kinds of task. A task counts if it is right after every message and nothing else went wrong.

The tasks and the rules are not public, because a model could be trained on them. The numbers here belong to the rules {d['rules'].get('version', '')} and were published on {d['date']}.
""")
