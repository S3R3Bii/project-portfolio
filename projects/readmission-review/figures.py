"""Render the portfolio charts directly from the aggregate evaluation."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "results/results.json").read_text())
queue = data["queue"]
rows = queue["rows"]
r = next(x for x in rows if x["percent"] == 10)
k = r["k"]
navy, teal, slate, ink, line = "#163550", "#006E6A", "#52708B", "#354F64", "#DDE7EC"


def canvas(title, subtitle, label):
    fig = plt.figure(figsize=(10, 6), dpi=190, facecolor="white")
    fig.text(.06, .90, title, color=navy, fontsize=22, weight="bold")
    fig.text(.06, .827, subtitle, color=ink, fontsize=15)
    fig.text(.06, .042, label, color=ink, fontsize=12)
    return fig


def save(fig, name):
    fig.savefig(HERE / "results" / (name+".png"), metadata={"Software":"Matplotlib"})
    plt.close(fig)


fig = canvas("Which charts make the list?",
             f"Each method selects {k:,} of {queue['n']:,} charts for review.",
             "UCI diabetes encounters  •  Return recorded in under 30 days  •  Internal test set")
ax = fig.add_axes([.065,.245,.865,.50])
ax.set_xlim(0, 250)
ax.set_ylim(-.44, 2.62)
ax.axis("off")
for j, (label, key, color) in enumerate([
    ("Prior inpatient stays","prior",slate), ("Three visit counts","util",navy),
    ("Full logistic model","model",teal)]):
    y = 2-j
    ax.text(0,y+.22,label,size=15,color=color,weight="bold")
    ax.barh(y-.10, 250, height=.3, color="#EFF4F7")
    ax.barh(y-.10, r[key], height=.3, color=color)
    ax.text(r[key]-3,y-.10,f"{r[key]}",ha="right",va="center",size=14,
            color="white",weight="bold")
    ax.text(250,y+.22,f"{r[key]/k:.1%} yield",ha="right",size=14,color=color)
for x in range(0,251,50):
    ax.text(x,-.57,str(x),ha="center",va="top",fontsize=12,color=ink)
fig.text(.5,.105,"Charts with a recorded early return",ha="center",color=navy,fontsize=14)
save(fig,"review-yield")

fig = canvas("How much did the full model add?",
             "Difference in chart yield at 10% capacity, in percentage points.",
             "2,000 paired bootstrap samples  •  Fixed fitted models  •  Intervals include zero")
ax = fig.add_axes([.085,.255,.845,.495])
ax.set_xlim(-1.25, 2.75)
ax.set_ylim(-.45, 1.6)
ax.spines[:].set_visible(False)
ax.tick_params(axis="both",length=0,labelsize=13,labelcolor=ink,pad=8)
ax.set_yticks([])
ax.set_xticks([-1,0,1,2])
ax.axvline(0,color="#718798",dashes=(4,3),lw=1.5,zorder=0)
for i,(key,label,color) in enumerate([("prior","Prior stays",teal),("util","Visit counts",navy)]):
    ci = data["precision_difference_95"]["model_minus_"+key+"_pp"]
    effect = (r["model"] - r[key])/k*100
    y = 1-i
    ax.errorbar(effect,y,xerr=[[effect-ci[0]],[ci[1]-effect]],fmt="o",capsize=9,
                capthick=2.6,markersize=12,lw=3,color=color)
    ax.text(-1.25,y+.28,"vs. "+label,weight="bold",size=15,color=color)
    ax.text(2.75,y+.28,f"{effect:+.2f}   (95% CI  {ci[0]:.2f} to {ci[1]:+.2f})",
            ha="right",color=color,size=14)
fig.text(.50,.105,"Higher values favor the full model",ha="center",color=navy,fontsize=14)
save(fig,"uncertainty")

fig = canvas("Predicted and observed returns",
             "Average recorded return rate in each tenth of the test set.",
             "Lowest to highest predicted risk  •  Groups of 1,373 or 1,374 charts")
ax = fig.add_axes([.1,.244,.83,.54])
ax.spines[:].set_visible(False)
ax.set_ylim(0,.20)
ax.set_yticks([0,.05,.1,.15,.2],["0%","5%","10%","15%","20%"])
ax.set_xticks(range(1,11))
ax.tick_params(axis="both",length=0,labelsize=13,labelcolor=ink,pad=7)
ax.set_axisbelow(True)
ax.grid(axis="y", color=line)
a = data["calibration"]
ax.bar(np.arange(1,11),[g["observed"] for g in a],width=.64,color=teal,label="Observed")
ax.plot(np.arange(1,11),[g["predicted"] for g in a],marker="o",lw=2.8,
        color=navy,markeredgecolor="white",markersize=9,label="Predicted")
ax.legend(loc="upper left",frameon=False,fontsize=13,ncol=2)
fig.text(.5,.108,"Predicted risk group",color=navy,ha="center",size=14)
save(fig,"calibration")
