# TrialOps AI Copilot | Human handoffs

**Keep a human reviewer in the loop.** A rule-based baseline caught 16 of 23 required handoffs in 60 synthetic tickets. It missed seven cases and routed 21 additional tickets to reviewers unnecessarily.

## How the workflow works

For a question about a missing lab result, the app retrieves the relevant protocol passage, quotes it alongside the draft and flags the ticket for review. A reviewer can check the source, edit the answer and approve the next step. Support-system exports remain drafts.

[Open the app](https://trialops-jjean.streamlit.app/) · [View the recorded workflow and evaluation](https://james-jean-data-science.s3r3bii.chatgpt.site/#trialops)

## Handoff results

| Baseline decision | Handoff required | Handoff unnecessary | Total |
| --- | ---: | ---: | ---: |
| Flagged for review | 16 | 21 | 37 |
| Left unflagged | 7 | 16 | 23 |
| **Total** | **23** | **37** | **60** |

- **Recall** was 16 / 23, or **69.6%**. The portfolio rounds that to 70%.
- **Precision** was 16 / 37, or **43.2%**. Fewer than half of the baseline’s flags were required.

The first priority is to understand the seven missed cases. Review the unnecessary handoffs separately to assess the extra review workload.

## Reproduce the metrics

Run the [Python calculation](handoff_metrics.py) with Python 3.10 or later. It uses the four published aggregate counts and the standard library.

~~~sh
python handoff_metrics.py
~~~

These figures score the local rules on synthetic tickets. The application source and ticket-level evaluation stay private. Live language-model performance and production outcomes require separate evaluation.
