"""Reconstruct Figure 2 from all 120 exact paired contrasts.

Six panels keep dimension and allowance together. Small vertical offsets separate
five instances within each function; only horizontal position encodes an effect.
"""
from pathlib import Path
from fractions import Fraction
import csv, hashlib, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
source = ROOT/'execution/paired_contrasts.csv'
output = ROOT/'figure2'
output.mkdir(exist_ok=True)
rows = list(csv.DictReader(source.open(encoding='utf-8', newline='')))
assert len(rows)==120
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42,'ps.fonttype':42,
                     'axes.labelcolor':'#202020','text.color':'#202020','xtick.color':'#202020','ytick.color':'#202020'})
fig, axes = plt.subplots(3,2,figsize=(6.85,7.05),sharex=True,sharey=True)
offsets=(-.16,-.08,0,.08,.16)
families=(2,7,8,15)
names=('Ellipsoid (f2)','Step-ellipsoid (f7)','Rosenbrock (f8)','Rastrigin (f15)')
values=[float(Fraction(r['switch_minus_restart_area_exact'])) for r in rows]
extent=max(abs(min(values)),abs(max(values)),.01)*1.13
data=[]
for di,d in enumerate((5,10,20)):
    for bi,b in enumerate((50,100)):
        ax=axes[di,bi]
        for fi,f in enumerate(families):
            subset=sorted((r for r in rows if int(r['dimension'])==d and int(r['budget_per_dimension'])==b and int(r['function'])==f),key=lambda r:int(r['instance']))
            exact=[Fraction(r['switch_minus_restart_area_exact']) for r in subset]
            assert len(subset)==5
            for k,r in enumerate(subset):
                x=float(exact[k]);y=3-fi+offsets[k]
                ax.scatter(x,y,s=23,marker='o',facecolor='white',edgecolor='#4a4a4a',linewidth=.8,zorder=3)
                data.append(dict(r,plot_x=x,plot_y=y,vertical_offset=offsets[k]))
            ax.scatter(float(sum(exact)/5),3-fi,s=30,marker='D',facecolor='#151515',edgecolor='white',linewidth=.5,zorder=4)
        ax.axvline(0,color='#404040',lw=.8)
        ax.set_xlim(-extent,extent);ax.set_ylim(-.5,3.5)
        ax.set_yticks(range(4),labels=names[::-1])
        ax.spines[['top','right']].set_visible(False)
        ax.spines[['left','bottom']].set_color('#7a7a7a')
        ax.tick_params(labelsize=8,length=3)
        ax.grid(axis='x',color='#dedede',lw=.5)
        # Panel labels encode design conditions, not an asserted conclusion.
        ax.set_title(f'({chr(97+di*2+bi)})  d = {d}, B = {d*b} ({b}d)',loc='left',fontsize=9,pad=8)
        if di==2:ax.set_xlabel('Switch minus restart area',fontsize=9)
fig.subplots_adjust(left=.235,right=.98,bottom=.085,top=.96,hspace=.39,wspace=.12)
for extension in ('pdf','svg','png'):
    fig.savefig(output/f'Fig2.{extension}',dpi=200,metadata={'Creator':'Matplotlib; source-backed scientific figure'} if extension=='pdf' else None)
with (output/'figure2_source_values.csv').open('w',newline='',encoding='utf-8') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
(output/'FIGURE_PROVENANCE.json').write_text(json.dumps({'source':'Online Resource 9: execution/paired_contrasts.csv',
    'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'rows':120,'panels':6,'points_per_panel':20,
    'point':'one function-dimension-instance-budget pair','diamond':'mean of five instances of one function',
    'scale':'same horizontal axis in all panels; zero included','vertical_offsets':'nonquantitative overlap separation',
    'uncertainty':'no confidence intervals; finite-panel dispersion only','colors':'grayscale only'},indent=2)+'\n')
print(json.dumps({'points':len(rows),'extent':extent,'output':str(output)}))

