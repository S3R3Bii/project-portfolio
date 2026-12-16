# TrialOps AI Copilot | Should unflagged tickets skip review?

<a id="trialops-ai-copilot--human-handoffs"></a>

Have a supervisor check unflagged tickets before closing them. On 60 synthetic clinical operations tickets, the local rule missed **7 of 23 required handoffs**. Following the flags alone would also have sent 21 tickets to a reviewer unnecessarily.

## Handoff results

The baseline makes one decision per ticket. A flag sends it to a person. The evaluation compares that decision with whether the ticket required a handoff.

| Flag | Needed | Unneeded | Total |
| --- | ---: | ---: | ---: |
| Yes | 16 | 21 | 37 |
| No | 7 | 16 | 23 |
| Total | 23 | 37 | 60 |

*Read down “Needed” to check the 23 tickets that required a handoff. Read across “Yes” to see the 37 tickets a reviewer would receive.*

The rule caught 16 of the 23 required handoffs, giving 69.6% recall. The portfolio rounds that to 70%. Of the 37 flags a supervisor would receive, only 16 were necessary, giving 43.2% precision. The two totals of 23 describe different groups. One is the set that needed help. The other is the set the rule left unflagged.

## How the workflow works

For a question about a missing lab result, the application retrieves a protocol passage, quotes it alongside a draft and flags the ticket. A reviewer can check the source, edit the answer and approve the next step. Support-system exports remain drafts.

[Open the application](https://trialops-jjean.streamlit.app/) · [Watch the recorded workflow and review the evaluation](https://james-jean-data-science.s3r3bii.chatgpt.site/#trialops)

The table scores the local flagging rule alone. It cannot establish whether retrieval found the correct passage, a language model drafted a sound answer or reviewers made better decisions. The application source and ticket records are private. The public counts reveal neither the individual triggers nor the reasons for the misses.

## What to check before changing the rule

Start with the seven misses. Ask supervisors which detail in each ticket warranted escalation. Then inspect the 21 unnecessary flags for wording that also appears in routine questions. Test any revised rule on a separate labeled set and compare both counts before relaxing oversight.

These are synthetic cases. The public record gives no operating period or sampling design that would support an estimate of live escalation rates.

## Reproduce the metrics

From `projects/trialops-handoffs`, run the [aggregate calculation](handoff_metrics.py) with Python 3.10 or later. It uses only the standard library.

```sh
python handoff_metrics.py
```

The script reconstructs the counts, recall and precision from four published totals. It does not contact the app or rerun the private ticket evaluation.
