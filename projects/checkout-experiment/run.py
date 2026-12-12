"""Seeded synthetic A/B test. Costs, variance and effect are simulation inputs."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import norm, t

# Business assumption: checkout licensing costs $0.20 per assigned user.
COST, MDE, SD = .20, .60, 12.
alpha, power = .05, .80
n = int(np.ceil(2 * ((norm.ppf(1-alpha/2)+norm.ppf(power))*SD/MDE)**2))
rng = np.random.default_rng(617)
z = rng.permutation(np.repeat([0,1], n))
pre = rng.gamma(2, 7, 2*n)
# Lock the CUPED coefficient on a separate historical simulation.
def margin(x):
    return .8*x + rng.normal(0, 8, len(x))
hist = rng.gamma(2, 7, 2*n)
theta = np.cov(hist, margin(hist))[0,1]/hist.var(ddof=1)
post = margin(pre) + z*MDE

def estimate(values):
    a,b = (values[z==i] for i in [1,0])
    va,vb = a.var(ddof=1)/n, b.var(ddof=1)/n
    delta = a.mean()-b.mean()
    df = (va+vb)**2 / ((va**2+vb**2)/(n-1))
    half = t.ppf(1-alpha/2,df)*np.sqrt(va+vb)
    return dict(delta=float(delta),low=float(delta-half),high=float(delta+half))

raw = estimate(post)
adjusted = estimate(post-theta*(pre-pre.mean()))
ship = adjusted['low'] > COST
assert z.sum() == n and len(z) == 2*n
assert abs(estimate(post+7)['delta']-raw['delta']) < 1e-10
assert np.isclose(adjusted['delta'],raw['delta']-theta*estimate(pre)['delta'])
assert 0 < theta < 1.5
result = dict(synthetic=True, per_arm=n, preperiod_weight=theta, unadjusted=raw,
              cuped=adjusted, cost=COST, decision='Ship' if ship else 'Hold')
Path('result.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
def xx(v):return 220+620*(v-lo)/(hi-lo)
lo=min(0,raw['low'],adjusted['low'])-.1
hi=max(COST,raw['high'],adjusted['high'])+.1
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" font-family="Arial,sans-serif">
<rect width="960" height="340" fill="#0a2337" rx="16"/><g fill="#fff" font-size="23">
<text x="40" y="55" font-weight="bold" font-size="32">{result['decision']} · CUPED lower bound ${adjusted['low']:.2f} vs ${COST:.2f} cost</text>
<text x="40" y="96" fill="#bdd5de">Synthetic checkout test · margin per user · 95% confidence intervals</text>
<path d="M{xx(COST)} 136v148" stroke="#ffb777" stroke-width="3" stroke-dasharray="5 4"/>
<text x="{xx(COST)}" y="316" text-anchor="middle" fill="#ffb777">Cost</text>"""
for y,label,r,c in [(170,'Raw',raw,'#a3bdce'),(252,'CUPED',adjusted,'#77eee0')]:
    svg += f"""<text x="40" y="{y+8}">{label}</text><path d="M{xx(r['low'])} {y} H{xx(r['high'])}" stroke="{c}" stroke-width="7"/><circle cx="{xx(r['delta'])}" cy="{y}" r="13" fill="{c}"/><text x="865" y="{y+8}">${r['delta']:.2f}</text>"""
Path('impact.svg').write_text(svg+'</g></svg>\n')
