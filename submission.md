# Submission draft

**Project:** EarlyExit — Reasoning Budget Lab

**Summary:** EarlyExit is an interactive demonstration of compute-aware LLM reasoning built on self-consistency decoding. An open-weight model runs on a Runpod GPU and generates candidate solutions while the app visualizes their answer votes. Generation stops once the leading answer cannot be overtaken within the remaining sample budget. A paired full-budget audit compares a single sampled answer, full-budget voting, and the earliest certified prefix from the same sample stream. The interface makes inference work visible through actual generation counts, token usage, and elapsed time, while separating live avoided calls from counterfactual audit savings. The stopping certificate preserves the fixed-budget vote's winner; it does not guarantee answer correctness.

**Research source:** Wang et al., Self-Consistency Improves Chain of Thought Reasoning in Language Models, ICLR 2023 — https://arxiv.org/abs/2203.11171

**Runpod use:** Real GPU model inference and hosting of the interactive Streamlit application on a Runpod Pod.

**Measured outcome:** In a recorded RTX 4090 audit, the earliest certified prefix used 7 of 8 solutions, with the same correct answer as the full vote. Its 426 output tokens compare with 503 for the full stream; the audit itself generated all eight samples. A separate live UI run actually stopped at seven. This is one illustrative example, not a benchmark result.

**Repository:** https://github.com/SarveshVGharat/earlyexit

**Live demonstration:** https://mnzvy3598cmwte-8501.proxy.runpod.net/

**Team:** Sarvesh Gharat, sarveshgharat19@gmail.com. Solo entry.

**Prior personal code:** None. New project code was created during the hackathon on 9 December 2026. Pretrained models and open-source dependencies are attributed in the README.
