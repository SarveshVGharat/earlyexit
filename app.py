"""EarlyExit: a live, auditable self-consistency demonstration on Runpod."""
import csv
import io
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

from core import audit, certificate, winner
from problems import PROBLEMS

st.set_page_config(page_title="EarlyExit · Reasoning Budget Lab", page_icon="⚡", layout="wide")
st.markdown("""<style>
.stApp {background: #0b101a;}
.block-container {max-width: 1160px; padding-top: 2.5rem;}
h1 {letter-spacing: -.045em; font-size: 3.6rem !important;}
[data-testid="stMetric"] {background: #131d2d; padding: 1rem 1.2rem; border-radius: 12px; border: 1px solid #27344b;}
[data-testid="stMetricValue"] {color: #7cebb3;}
div.stButton > button[kind="primary"] {background:#72e7ae; color:#09160f; border:0; font-weight:700;}
</style>""", unsafe_allow_html=True)


@st.cache_resource
def get_engine():
    from inference import Engine
    return Engine()


@st.cache_resource
def get_run_lock():
    return threading.Lock()


def save_run(run):
    """Persist actual generated outputs only; failure does not lose the UI result."""
    folder = Path(os.environ.get("EARLYEXIT_RESULTS", "results"))
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    (folder / f"run-{stamp}.json").write_text(json.dumps(run, indent=2), encoding="utf-8")


def render_metrics(run, slot):
    samples, budget = run["samples"], run["budget"]
    answers = [s["answer"] for s in samples]
    cert = certificate(answers, budget)
    with slot.container():
        a, b, c, d = st.columns(4)
        a.metric("Solutions generated", f"{len(samples)} / {budget}")
        b.metric("Output tokens used", sum(s["output_tokens"] for s in samples))
        c.metric("Generation time", f"{sum(s['seconds'] for s in samples):.1f}s")
        avoided = budget - len(samples) if run["mode"] == "Live early exit" and cert["certified"] else 0
        d.metric("Generation calls avoided", avoided)


def render_votes(samples, slot):
    from collections import Counter
    counts = Counter(str(s["answer"]) for s in samples if s["answer"] is not None)
    with slot.container():
        st.markdown("**Answer votes**")
        if counts:
            frame = pd.DataFrame([{"Answer": k, "Votes": v} for k, v in sorted(counts.items(), key=lambda x: (-x[1], int(x[0])))])
            st.bar_chart(frame.set_index("Answer"), color="#72e7ae", height=220)
        else:
            st.caption("Waiting for a valid final answer.")
        abstentions = sum(s["answer"] is None for s in samples)
        if abstentions:
            st.caption(f"{abstentions} unparseable output(s) counted as abstentions.")


st.caption("RUNPOD × NEURIPS 2026  /  PAPER TO ENDPOINT")
st.title("Think enough. Then stop.")
st.markdown("### EarlyExit · Reasoning Budget Lab")
st.markdown("Watch an open model solve a problem several ways. **Stop when the remaining votes cannot change the winner.**")
st.caption("Built on self-consistency decoding · Exact vote stopping · Real GPU inference")

with st.sidebar:
    st.markdown("### Experiment")
    selected = st.selectbox("Problem", options=list(range(len(PROBLEMS))) + [-1], format_func=lambda i: "Write your own" if i == -1 else PROBLEMS[i]["title"])
    if selected == -1:
        question = st.text_area("Question (integer answer)", max_chars=2000, height=120)
        known = st.checkbox("I know the reference answer")
        reference = int(st.number_input("Reference answer", value=0, step=1)) if known else None
        problem_id = "custom"
    else:
        p = PROBLEMS[selected]
        question, reference, problem_id = p["question"], p["answer"], p["id"]
    budget = st.slider("Maximum solutions", 4, 16, 8, step=1)
    mode = st.radio("Run mode", ["Live early exit", "Paired full-budget audit"])
    if mode == "Live early exit":
        st.caption("Actually stops generating when the vote is settled.")
    else:
        st.caption("Generates every solution. Measures what early stopping would have saved on this same stream.")
    with st.expander("Sampling settings"):
        seed = int(st.number_input("Seed", value=42, min_value=0, max_value=2**31-17, step=1))
        temperature = st.slider("Temperature", .1, 1.2, .8, step=.1)
        max_tokens = st.select_slider("Maximum new tokens per solution", options=[128, 256, 384, 512], value=256)
    st.divider()
    st.caption(f"Model: {os.environ.get('MODEL_ID', 'Qwen/Qwen2.5-1.5B-Instruct')}")
    st.caption("Inference runs on a Runpod GPU. Model loading and app startup are excluded from generation time.")

st.markdown("**The problem**")
st.write(question or "Enter a question in the sidebar.")
if reference is not None:
    with st.expander("Reference answer · used only for scoring"):
        st.write(reference)

run_clicked = st.button("Run on GPU →", type="primary", disabled=not bool(question.strip()))
status = st.empty()
metrics_slot = st.empty()
votes_slot = st.empty()

if run_clicked:
    lock = get_run_lock()
    if not lock.acquire(blocking=False):
        st.warning("Another experiment is running. Try again when it finishes.")
    else:
        run = {"mode": mode, "question": question, "problem_id": problem_id, "reference": reference,
               "budget": budget, "seed": seed, "temperature": temperature, "max_tokens": max_tokens,
               "started_at": datetime.now(timezone.utc).isoformat(), "samples": [], "completed": False}
        st.session_state["run"] = run
        try:
            status.info("Loading the GPU model… The first run downloads the model if it is not cached.")
            engine = get_engine()
            run["model_id"] = os.environ.get("MODEL_ID", "Qwen/Qwen2.5-1.5B-Instruct")
            for i in range(budget):
                status.info(f"Generating solution {i+1} of {budget} on the GPU…")
                sample = engine.sample(question, i, seed=seed, temperature=temperature, max_tokens=max_tokens)
                run["samples"].append(sample)
                render_metrics(run, metrics_slot)
                render_votes(run["samples"], votes_slot)
                cert = certificate([s["answer"] for s in run["samples"]], budget)
                if mode == "Live early exit" and cert["certified"]:
                    break
            run["completed"] = True
        except Exception as exc:
            run["error"] = str(exc)
        finally:
            lock.release()
            if run["samples"]:
                try:
                    save_run(run)
                except OSError:
                    st.warning("Could not save this run to disk; download it below.")

run = st.session_state.get("run")
if run and run["samples"]:
    samples = run["samples"]
    render_metrics(run, metrics_slot)
    render_votes(samples, votes_slot)
    answer = winner([s["answer"] for s in samples])
    cert = certificate([s["answer"] for s in samples], run["budget"])
    if run.get("error"):
        status.error("Experiment interrupted. Partial outputs are retained below.")
        st.error(run["error"])
    elif run["mode"] == "Live early exit" and cert["certified"]:
        avoided = run['budget'] - len(samples)
        status.success(f"Vote settled after {len(samples)} solutions: {answer}. {avoided} generation {'call' if avoided == 1 else 'calls'} avoided.")
        st.markdown(f"**Stopping certificate:** leader **{cert['leader']}** > runner-up **{cert['runner_up']}** + remaining **{cert['remaining']}**.")
        st.caption("Even if every remaining vote went to the strongest challenger, it could not win. No claim is made that the settled answer is correct.")
    else:
        status.success(f"Completed {len(samples)} solutions. Vote winner: {answer if answer is not None else 'abstained'}.")
    if run["reference"] is not None:
        correct = answer == run["reference"]
        st.markdown(f"**Correctness:** {'✅ correct' if correct else '❌ incorrect / abstained'} against the known reference answer.")
    else:
        st.caption("Correctness unknown: no reference answer was supplied.")

    if run["mode"] == "Paired full-budget audit" and run.get("completed"):
        comparison = audit(samples, run["budget"])
        st.markdown("### One sample stream. Three decisions.")
        prefix_n = comparison["prefix_n"]
        first, prefix = samples[:1], samples[:prefix_n]
        rows = []
        for label, subset in [("Single sample", first), ("Fixed-budget vote", samples), ("Certified early-exit prefix", prefix)]:
            predicted = winner([s["answer"] for s in subset])
            rows.append({"Strategy": label, "Answer": str(predicted) if predicted is not None else "Abstain", "Correct": "Unknown" if run["reference"] is None else ("Yes" if predicted == run["reference"] else "No"), "Generations": len(subset), "Output tokens": sum(s["output_tokens"] for s in subset)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        avoided = len(samples) - prefix_n
        potential_tokens = sum(s["output_tokens"] for s in samples[prefix_n:])
        st.info(f"Paired audit: early-exit and full-budget winners {'match' if comparison['matched'] else 'DO NOT MATCH'}. The prefix would avoid {avoided} generation calls and {potential_tokens} output tokens. This audit generated all {len(samples)} solutions; these are counterfactual savings.")
        st.caption("The single sample is the first sampled solution, not greedy decoding. Prefix timing is not a separately measured live adaptive run; parallel fixed-budget inference can have different latency.")

    st.markdown("### Generated solutions")
    trace = [{"Sample": i+1, "Answer": str(s["answer"]) if s["answer"] is not None else "Abstain", "Output tokens": s["output_tokens"], "Seconds": round(s["seconds"], 2), "Finish": s.get("finish_reason", "unknown")} for i,s in enumerate(samples)]
    st.dataframe(pd.DataFrame(trace), hide_index=True, width="stretch")
    for i, sample in enumerate(samples):
        with st.expander(f"Solution {i+1} · answer {sample['answer'] if sample['answer'] is not None else 'abstained'}"):
            st.code(sample["raw"], language=None, wrap_lines=True)
    a,b = st.columns(2)
    a.download_button("Download actual run · JSON", json.dumps(run, indent=2), file_name="earlyexit-run.json", mime="application/json")
    buf = io.StringIO()
    fields = ["index", "answer", "prompt_tokens", "output_tokens", "seconds", "finish_reason", "model_id", "timestamp", "raw"]
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for sample in samples:
        writer.writerow({k: ("'"+str(v) if isinstance(v,str) and v.startswith(("=", "+", "-", "@")) else v) for k,v in sample.items()})
    b.download_button("Download sample trace · CSV", buf.getvalue(), file_name="earlyexit-samples.csv", mime="text/csv")
elif run and run.get("error"):
    status.error(run["error"])
else:
    status.info("Ready for a real GPU experiment. Choose a problem, then run.")

with st.expander("Research connection and the stopping rule"):
    st.markdown("[Self-Consistency Improves Chain of Thought Reasoning in Language Models](https://arxiv.org/abs/2203.11171), Wang et al., ICLR 2023, samples multiple reasoning paths and aggregates their answers. This demo adds an exact early-termination rule for fixed-budget plurality voting.")
    st.latex(r"c_1 > c_2 + (K-n)")
    st.markdown("Here c₁ is the leading answer's vote count, c₂ is the strongest challenger's, K is the maximum number of solutions, and n have already been generated. Full-budget ties choose the smallest numeric answer. Invalid outputs abstain and still consume one generation.")
    st.caption("An engineering demonstration of existing ideas. Matching a fixed-budget vote does not establish accuracy; a small demo set does not establish benchmark performance. Token counts do not directly equal GPU cost savings.")
