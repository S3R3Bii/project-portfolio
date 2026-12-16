# Switching versus restarting under a shared objective-evaluation budget

**The advantage of switching depended on the problem and budget.** Compare the solver change with a restart at the same point before choosing a policy. These results describe the tested benchmarks. They cannot establish that one solver policy works best across applications.

[Study overview](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/index.html) · [Full working manuscript](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/Manuscript.pdf) · [Technical supplement](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/technical-supplement/Technical_Supplement.pdf)

## Matched switch versus restart

This report covers the matched-restart experiment within the larger study. All 480 planned jobs are retained, with 120 exactly matched switch/restart first-stage prefixes and handoff records. Each policy paid for its own objective evaluations. No scientific job was retried or replaced.

Actual consumption was 325,495 objective calls against the maximum allowance of 420,000. The first-stage checks verified identical problem metadata and starts across all four policies on each problem.

## Primary paired results

The score measures how quickly the solvers reach fixed accuracy targets. Positive differences favor switching. Negative differences favor restarting. Each stratum contains 20 problems (four functions and five instances). Scores and their contrasts are dimensionless.

| Dimension | Budget | Mean switch − restart area | Switch higher | Tie | Restart higher |
|---:|---:|---:|---:|---:|---:|
| 5 | 250 | +0.01678182 | 6 | 8 | 6 |
| 5 | 500 | +0.04113636 | 5 | 15 | 0 |
| 10 | 500 | +0.00313636 | 5 | 10 | 5 |
| 10 | 1000 | +0.01437727 | 5 | 15 | 0 |
| 20 | 1000 | -0.00118636 | 6 | 10 | 4 |
| 20 | 2000 | +0.00561136 | 5 | 11 | 4 |

The mean switch-minus-restart score across the 120 pairs was +0.01330947. The [120 individual paired contrasts](execution/paired_contrasts.csv) and all 24 function-specific strata are in the full archive. The individual contrasts show how performance varies by function.

## Calls and terminations

| Policy | Fresh jobs | Objective calls | ABNORMAL runs | Undefined relative gaps |
|---|---:|---:|---:|---:|
| lbfgsb_fd | 120 | 64396 | 0 | 0 |
| powell | 120 | 88820 | 0 | 0 |
| powell_restart | 120 | 92755 | 0 | 0 |
| powell_to_lbfgsb | 120 | 79524 | 1 | 0 |

The study retains one abnormal solver termination in the switching group. Full reason counts, per-run call counts and secondary endpoints are in the full archive.

## Inspect the code and results

- [Experiment runner](mechanism.py) and [solver policies](mechanism_policy.py) show the shared start, handoff and evaluation accounting.
- [Figure code](figure2/rebuild_figure.py) uses the [paired results](execution/paired_contrasts.csv). With Python and Matplotlib installed, run it from this directory using the command below.
- [Online Resource 9](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/ESM_9.zip) contains the complete execution environment instructions, frozen dependencies, run records, notebooks and independent checks. Use the extracted archive for a full experiment rerun.

~~~sh
python figure2/rebuild_figure.py
~~~

This is an independent methods study awaiting author review. The [original research page](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/optimizer-journal12/index.html) describes the other experiments and their limitations.
