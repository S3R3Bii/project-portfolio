# Should we ship the shorter checkout?

**Ship in this simulation.** Adjusted incremental contribution was $0.63 per assigned user. Even the lower end of the 95% interval ($0.35 to $0.91) cleared the modeled $0.20 license cost.

![Raw and CUPED differences with the cost line](impact.svg)

## Reproduce

From this folder run `python -m pip install -r requirements.txt` and `python run.py`. The fixed seed regenerates synthetic pre-period and test margins, checks the adjustment algebra and exports the figure and [result](result.json).

## Design

- **Planning inputs** — A two-sided 5% test, 80% power, $12 assumed standard deviation and $0.60 minimum detectable difference from zero give 6,280 users per arm by normal approximation. This power target concerns the zero-effect test. Clearing cost is a stricter decision.
- **Assignment** — Randomize returning users equally before exposure. Analyze all assigned users. Estimate the CUPED weight on a separate historical simulation using only pre-period margin as the control variable.
- **Rule** — Ship only when the adjusted Welch interval lies entirely above incremental cost. The raw estimate is a diagnostic. Neither result represents a real launch.
