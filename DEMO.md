# Approximately 60-second demo

**0–10 seconds — problem.**

“Sampling several AI solutions can improve an answer, but a fixed budget keeps generating even after the vote is settled. EarlyExit shows when we can stop.”

**10–35 seconds — live GPU run.**

Select a preset question and set **Maximum solutions** to eight. Select **Live early exit**, then click **Run on GPU →**. Point out that the open-weight model is generating on the Runpod GPU. Show the answer votes updating and the real token and sample counters. If the stopping certificate triggers, explain the displayed vote margin and avoided calls. If it does not trigger, say that this problem used the whole budget.

**35–50 seconds — audit.**

Show a previously recorded real **Paired full-budget audit**, or run a short audit if time permits. Under **One sample stream. Three decisions.**, compare the first answer, final vote, and certified prefix from that same stream. Explain: “The audit completes all eight samples, so these prefix savings are counterfactual. The live mode actually stops generation.”

**50–60 seconds — result and limit.**

“The certificate preserves the final vote's winner. It does not guarantee correctness: agreement can still be wrong. This is a small, inspectable test-time-compute demo built and run on Runpod.”

## Before presenting

- Check the public URL on another browser tab.
- Keep one genuine run ready; label saved runs as recorded results.
- Show actual numbers only. Do not promise a particular accuracy gain or latency reduction.
- Keep the source paper, run instructions, and complete team information in the public repository.
- Keep the Pod running for the demonstration and monitor its ongoing charge.
