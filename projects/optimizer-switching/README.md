# Switching versus restarting under a shared objective-evaluation budget

Switching from Powell to L-BFGS-B improved the average score by **0.013** across 120 matched comparisons. Across the six rows below, the two strategies tied in **69 of 120** cases. Before changing solvers, compare the proposed handoff with restarting Powell at the same point and with the same remaining budget.

[Study overview](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/index.html) · [Full working manuscript](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/Manuscript.pdf) · [Technical supplement](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/technical-supplement/Technical_Supplement.pdf)

<a id="primary-paired-results"></a>

## Where did switching earn its cost?

The score rewards reaching fixed accuracy targets in fewer evaluations of the objective function. The table subtracts the restart score from the switch score. Positive values favor switching. The differences have no units.

| Variables | Calls allowed | Mean difference | Switch higher | Tie | Restart higher |
|---:|---:|---:|---:|---:|---:|
| 5 | 250 | +0.0168 | 6 | 8 | 6 |
| 5 | 500 | +0.0411 | 5 | 15 | 0 |
| 10 | 500 | +0.0031 | 5 | 10 | 5 |
| 10 | 1,000 | +0.0144 | 5 | 15 | 0 |
| 20 | 1,000 | −0.0012 | 6 | 10 | 4 |
| 20 | 2,000 | +0.0056 | 5 | 11 | 4 |

*The strongest average gain came with five variables and 500 calls. In that group switching won on five problems, while the remaining fifteen tied.*

With 20 variables and 1,000 calls, switching won more often than restarting, yet its mean score was slightly lower. Counting wins alone hides the size of the losses. The six groups each contain four functions and five instances per function. The [120 individual paired contrasts](execution/paired_contrasts.csv) retain the exact differences. The mean before rounding was +0.01330947.

## Matched switch versus restart

A solver change also gives the search a fresh start. To separate those effects, both policies followed the same first stage and used the same handoff point. Each paid for its own evaluations. The checks confirmed matching first-stage histories for all 120 comparisons and the same starting conditions across four policies per problem.

The comparison describes this finite benchmark. Use the matching dimension and budget as a starting point for a test on the intended workload. The average across these problems cannot establish which policy will win on a new function.

<details>
<summary>How the four policies used the evaluation budget</summary>

<a id="calls-and-terminations"></a>

| Policy | Fresh jobs | Objective calls | ABNORMAL runs | Undefined relative gaps |
|---|---:|---:|---:|---:|
| lbfgsb_fd | 120 | 64396 | 0 | 0 |
| powell | 120 | 88820 | 0 | 0 |
| powell_restart | 120 | 92755 | 0 | 0 |
| powell_to_lbfgsb | 120 | 79524 | 1 | 0 |

All 480 planned jobs are included, with 325,495 objective calls against a total allowance of 420,000. The switching group includes one abnormal termination. No job was retried or replaced. The full archive contains termination reasons, call counts, secondary outcomes and all 24 function-specific groups.

</details>

## Inspect the code and results

The [experiment runner](mechanism.py) and [solver policies](mechanism_policy.py) show how the start, handoff and call counts are recorded. With Python and Matplotlib installed, run this command from the project directory to rebuild the six-panel comparison.

~~~sh
python figure2/rebuild_figure.py
~~~

The [plotting script](figure2/rebuild_figure.py) reads the [paired results](execution/paired_contrasts.csv). For a full experiment rerun, extract [Online Resource 9](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/ESM_9.zip) for the environment, frozen dependencies, notebooks, run records and verification instructions.

This methods study is awaiting author review. The [original research page](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/index.html) covers the other experiments and their limitations.
