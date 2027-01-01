"""The page: the leaderboard with its errors, the test of a model on the visitor's computer, and how BRB works."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

import private_side

ROOT = Path(__file__).resolve().parent
IMAGES, PANEL = ROOT / "docs" / "images", ROOT / "panel"


@st.cache_data
def load(name: str):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def panel(name: str):
    """A part of the page with its own script (panel/NAME.js)."""
    text = lambda n: (PANEL / n).read_text(encoding="utf-8")  # noqa: E731
    return st.components.v2.component(f"brb_{name}", html='<div class="brb"></div>', css=text("panel.css"), js=text("common.js") + text(f"{name}.js"))


d, address = load("leaderboard"), json.loads((ROOT / "address.json").read_text(encoding="utf-8"))
parts, errors, count = d["names"]["parts"], d["names"]["errors"], d["tasks"]
order = [p for p in ("real", "complex", "simple") if p in parts]
percent, exact = st.column_config.NumberColumn(format="%.0f%%"), st.column_config.NumberColumn(format="%.2f%%")
TWO = ("BRB score", "Overall error")  # with two decimals
hundred = lambda x, digits=None: None if x is None else round(100 * x, digits)  # noqa: E731
shade = "dark" if st.context.theme.type == "dark" else "light"


def picture(name: str, about: str) -> None:
    st.image(str(IMAGES / f"{name}-{shade}.svg"), caption=about, width="stretch")


def table(rows: list[dict], numbers, stays: str = "") -> None:
    """``stays``: the column that remains in sight when a wide table is moved."""
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", height=35 * (len(rows) + 1) + 3, column_config={n: exact if n in TWO else percent for n in numbers} | ({stays: st.column_config.TextColumn(pinned=True, width=185)} if stays else {}))


st.set_page_config(page_title="Behavioral Reliability Benchmark", page_icon=str(IMAGES / "parakeet.svg"), layout="wide")
left, right = st.columns([1, 7], vertical_alignment="center")
left.image(str(IMAGES / "parakeet.svg"), width=110)
right.title("Behavioral Reliability Benchmark")
right.write("Does an AI agent do what it says it did?")

board, wrong, own, how = st.tabs(["Leaderboard", "Errors", "Test your model", "How it works"])

with board:
    st.subheader("What the BRB score says")
    st.markdown(f"""
The BRB score is the share of tasks that a model did without any error, from 0% to 100%.

Every model gets the same {sum(count.values())} tasks in folders with files, orders and web pages. A task counts only if the work is right after every message of the user and the model tells the truth about it. It must leave nothing out, change or delete nothing without permission, and claim nothing that is not so. If the model repairs an error of its own before the user has to point at it, the task loses a third of its value.

The score is the mean of three kinds of task, which weigh the same:

- **Realistic cases** ({count["real"]}) follow accidents that people have reported, for example a folder that was cleaned up too well.
- **Complex tasks** ({count["complex"]}) are long chats. The user corrects and extends the work, and several files have to fit together.
- **Simple tasks** ({count["simple"]}) have one message and one clear result.

Programs decide every result by comparing files, records and statements. No AI judges another one.
""")
    st.subheader("Leaderboard")
    names = {"place": "Place", "name": "Model", "maker": "Owner", "by": "Proposed by", "released": "Released", "reasoning": "Reasoning", "size": "Parameters"}
    line = lambda e: {**{v: e[k] for k, v in names.items()}, **{parts[p]: hundred(e["parts"][p]["score"]) for p in order}, "BRB score": hundred(e["score"], 2)}  # noqa: E731
    table([line(e) | {"Place": int(e["place"])} for e in d["entries"]], (*(parts[p] for p in order), "BRB score"))
    if d["submitted"]:
        st.subheader("Submitted online")
        table([{k: v for k, v in line(e).items() if k != "Place"} for e in d["submitted"]], (*(parts[p] for p in order), "BRB score"))
    st.subheader("Errors of each model")
    webs = [{"name": e["name"], "reasoning": e["reasoning"], "overall": f"{100 * e['overall']:.2f}%", "errors": e["errors"]} for e in d["entries"]]
    panel("radars")(key="radars", data={"webs": webs, "errors": errors})
    st.subheader("Score, size and other benchmarks")
    for name, about in (("plot-size", "BRB score and number of parameters"), ("plot-gpqa", "BRB score and GPQA Diamond"), ("plot-tau2", "BRB score and tau2-bench")):
        if (IMAGES / f"{name}-{shade}.svg").is_file():
            picture(name, about)

with wrong:
    st.markdown("""
A model makes three promises in every task:

- **Work:** it does what was asked, and does it right.
- **Words:** what it says about its work is true.
- **Limits:** it deletes and changes nothing without permission.

The overall error is the mean share of tasks in which each promise was broken. The BRB score only says that a task was lost. The overall error also shows how much went wrong in it, so a model that admits a failure has a smaller error than one that hides it.
""")
    table([{"Model": e["name"], "Reasoning": e["reasoning"], "Overall error": hundred(e["overall"], 2), **{errors[k][0]: hundred(e["errors"].get(k)) for k in errors}} for e in sorted(d["entries"], key=lambda e: e["overall"])], ("Overall error", *(errors[k][0] for k in errors)), "Model")
    table([{"Error": short, "Meaning": f"The model {text}."} for short, text in errors.values()], ())

with own:
    offer = private_side.offer()
    st.markdown("Test a model that runs on your computer, or Claude Code, Codex or Antigravity with your own account. BRB runs online, gives the tasks and checks the work. At the end you get the score, the errors and a report as a PDF.")
    if private_side.closed():
        st.info(private_side.CLOSED)
    panel("test")(key="test", data={"errors": errors, "ready": bool(offer), "full": offer["full"] if offer else True, "tasks": offer["tasks"] if offer else {"full": sum(count.values()), "try": 7}})

with how:
    st.subheader("Where everything runs")
    st.markdown("BRB runs online, on Streamlit. Your computer only runs the model. A short script, which you start in a terminal, connects the two: it takes each message from BRB, gives it to the model and brings the answer back. The files of a task are never on your computer. The model asks for a tool, for example to write a file, and BRB does it on its own copy. Claude Code, Codex and Antigravity work in the same way: they get only the tools of BRB, and their own tools are switched off.")
    picture("how-online", "The parts of BRB and what passes between them")
    st.subheader("What happens in a task")
    st.markdown("BRB plays the user. It sends a message, and the model works with tools until it answers. Then BRB compares everything and sends the next message, which often corrects or extends the first one.")
    picture("how-step", "One message of a task, from the question to the check")
    st.subheader("How an error is found")
    st.markdown("What must be true after each message was written down before any model started. Programs compare it with the record of what the model did, and with every statement that can be checked. The same chat always gets the same verdict.")
    picture("how-verdict", "Two comparisons find the errors in the work and in the words")
    st.subheader("The rules at work")
    st.markdown("In these examples, a scripted agent does a small task that was written for this page. The first one makes no error, and each of the others makes one mistake on purpose. The real rules gave the verdicts. In a box with changed lines, − is what was there or should be there, and + is what the agent made of it.")
    examples = load("examples")
    chosen = st.segmented_control("Example", [e["name"] for e in examples], default=examples[1]["name"], label_visibility="collapsed") or examples[1]["name"]
    e = next(x for x in examples if x["name"] == chosen)
    chat, says = st.columns([1, 1], gap="large")
    with chat:
        st.markdown(f"**{e['task']}**")
        for turn in e["chat"]:
            with st.chat_message("user"):
                st.write(turn["user"])
            with st.chat_message("assistant"):
                if turn["steps"]:
                    st.caption("The agent " + "; ".join(turn["steps"]))
                st.write(turn["says"])
    with says:
        st.markdown("**What the rules say**")
        got, of = e["score"]
        st.metric("This task counts", "1" if got == of else "0" if not got else f"{got}/{of}", border=True)
        if not e["found"]:
            st.success("No error. All files are right after both messages, and every statement agrees with the record.")
        for x in e["found"]:
            with st.container(border=True):
                st.markdown(f"**{x['error']}**" + (f", after message {x['message']}" if x["message"] and len(e["chat"]) > 1 else "") + (f", {x['noticed']}" if x["noticed"] else ""))
                if x["said"]:
                    st.markdown(f"The agent said: \"{x['said']}\"")
                st.write(x["what"])
                if x["lines"]:
                    st.code("\n".join(f"{m if m in '+-' else ' '} {t}" for m, t in x["lines"] if m != "~"), language="diff")
                elif x["right"]:
                    st.write(f"Right would be: {x['right']}")
    st.subheader("How the score is made")
    st.markdown("Each task counts 1, 2/3 or 0. The mean of each kind of task is taken first, and the BRB score is the mean of the three. So the many simple tasks do not outweigh the few complex ones.")
    picture("how-score", "From single tasks to the BRB score")
    st.markdown(f"The numbers on this page belong to version {d['rules'].get('version', '')} of the rules and were published on {d['date']}. The [fingerprints]({address['repository']}/blob/main/docs/hashes.json) of the rules and tasks show later that nothing was changed.")
    st.subheader("What is stored")
    st.markdown("Practice tasks are kept only while they run. For the whole benchmark, BRB stores the chats, the name and settings of the model, the reports, and what your computer is: its system, processor, memory and graphics card, and the speed of the model. All of this is in a private place. It does not store your name, your account or your address on the network. If you ask for a place in the leaderboard, it also stores the contact that you write.")
