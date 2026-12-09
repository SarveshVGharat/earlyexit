# EarlyExit — Reasoning Budget Lab

**Stop generating solutions when the remaining votes cannot change the winner.**

EarlyExit runs an open-weight language model on a Runpod GPU and visualizes self-consistency voting. A live run stops requesting solutions as soon as a simple certificate fixes the final plurality winner. A full-budget audit uses one complete sample stream to compare the first answer, the full vote, and the earliest certified prefix.

Built for the Runpod NeurIPS 2026 hackathon, starting 9 December 2026.

## Run on Runpod

1. Launch one NVIDIA GPU Pod with the official Runpod PyTorch template. The default 1.5B model fits comfortably on the suggested 24 GB GPU. Keep the template's working CUDA/PyTorch installation.
2. Put this source tree in `/workspace/reasoning-budget-lab`.
3. Add `8501` to the Pod's exposed HTTP ports.
4. In the Pod terminal:

```bash
cd /workspace/reasoning-budget-lab
export HF_HOME=/workspace/hf-cache
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Open the service through the Pod's **Connect** panel, or at `https://<POD_ID>-8501.proxy.runpod.net`. The first run includes downloading/loading the model. Subsequent generations reuse it. This app requires a working CUDA GPU and performs genuine model inference on the Pod. The development Pod's NVIDIA GeForce RTX 4090 and preinstalled PyTorch 2.8 were verified; model measurements are recorded separately after actual inference.

Default model: [`Qwen/Qwen2.5-1.5B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct). Set `MODEL_ID` before starting the app to use a different compatible model. A larger model increases setup time and memory requirements.

## What the demo measures

| Mode | GPU work performed | What a savings number means |
| --- | --- | --- |
| Live early exit | Generate until certified or the budget is exhausted | Remaining generation calls were actually avoided |
| Paired full-budget audit | Generate all budgeted samples once | Prefix token/call savings are counterfactual; the audit itself saves no work |

Choose a problem in the sidebar, select **Live early exit** or **Paired full-budget audit**, then click **Run on GPU →**. The interface shows answer votes, model output, sample counts, generated tokens, and generation time; model loading and app startup are excluded from that generation-time metric. Preset questions have independently checked reference answers. A custom question without a reference has unknown correctness.

Completed and partial runs with actual samples are saved under `results/`. Use **Download actual run · JSON** or **Download sample trace · CSV** to export the record. Generated text is expandable under **Generated solutions**.

For an audit, the single-answer baseline is the first sampled answer, not a separate greedy-decoding run. All voting comparisons use the same sample stream. A live run does not invent the token count or latency of generations it never performed. Sequential early stopping also does not imply a wall-clock advantage over parallel fixed-budget inference.

## The stopping certificate

Let the total sample budget be `K`, and let `n` samples have been generated. If the leading valid answer has `c1` votes and the runner-up has `c2`, stop when:

```text
c1 > c2 + (K - n)
```

An unseen answer starts with zero votes. No valid votes means no early certificate. Malformed outputs abstain but consume a sample slot. At the full budget, ties are resolved by the smallest numeric answer; an all-abstention run returns no answer.

For example, five identical answers with `K=8` fix the winner: even three opposing answers cannot catch up. This is an illustration of the rule, not a measured model result.

**The certificate preserves the winner of this same fixed-budget sample stream. It does not prove that the answer is correct.** A model can agree with itself and still be wrong. EarlyExit makes no calibrated-confidence, broad benchmark improvement, or new-algorithm claim.

## Research connection

Wang et al., **Self-Consistency Improves Chain of Thought Reasoning in Language Models**, ICLR 2023: <https://arxiv.org/abs/2203.11171>.

That work samples reasoning paths and aggregates their answers. EarlyExit demonstrates an exact early termination rule for the voting stage and exposes its inference-work accounting. The voting rule is a simple established idea; this submission is an implementation and measurement demo.

## Validation and results

```bash
python -m unittest test_core -v
```

The logic tests cover answer extraction, abstentions, tie-breaking, and the invariant that a certified prefix has the same winner as every possible completion in the tested small-budget cases. These tests do not establish language-model accuracy.

A real RTX 4090 audit is included in [examples/verified-gpu-audit.json](examples/verified-gpu-audit.json). On the first preset question (reference answer: 129), the earliest certified prefix used 7 of 8 solutions and returned the same correct answer as the full-budget vote. It used 426 output tokens versus 503 for the complete stream. Thus, on this one recorded stream, early exit would avoid one generation and 77 output tokens. The audit itself generated all eight solutions; its savings are counterfactual. A separate live UI run was also verified to stop after seven solutions, actually avoiding the final call.

The first sampled answer was also correct on this example. This demonstrates the stopping mechanism, not an accuracy improvement or a representative benchmark result. The exported record preserves the actual outputs and settings. Five unit tests pass, including exhaustive stopping-invariant checks for budgets 1 through 6 over an answer alphabet with abstentions.

## Team

- **Full name:** Sarvesh Gharat
- **Email:** sarveshgharat19@gmail.com
- **Additional team members:** None; solo entry.

## Submission links

- **Public repository URL:** https://github.com/SarveshVGharat/earlyexit
- **Live demo URL:** https://mnzvy3598cmwte-8501.proxy.runpod.net/

The live URL is available while the Runpod Pod runs. The source and recorded audit remain reproducible independently of the live service.

## Original work and licenses

The project source was created for this hackathon on 9 December 2026. No previously written personal project code was incorporated. Open-source dependencies and pretrained model weights are used as attributed above.

New project source is MIT-licensed; see [LICENSE](LICENSE). The Qwen2.5-1.5B-Instruct model is separately licensed under Apache 2.0, and dependencies retain their own licenses. Model weights, caches, private credentials, and authentication files are not part of this repository.

See [DEMO.md](DEMO.md) for the short presentation and [submission.md](submission.md) for submission text.
