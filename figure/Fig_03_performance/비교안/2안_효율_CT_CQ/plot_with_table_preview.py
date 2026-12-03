from pathlib import Path
import csv
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator, FuncFormatter

OUT = Path(__file__).resolve().parent
ROOT = Path(r'D:\KJJ_2026\ansys_data_20260831\latex\261124_AIAA(2)')
protected = ['main.pdf', '03_results.tex', 'picture/Fig_03_performance.png',
             'table/Table_01_bemt_performance.tex', 'figure/Fig_03_performance/placement.tex']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
hashes = {name: sha(ROOT/name) for name in protected}
with (OUT/'preview_source.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
cases = ['C1', 'C2', 'C3']
colors = {'C1': 'black', 'C2': '#e00000', 'C3': '#1717ff'}
markers = {'C1': 's', 'C2': 'o', 'C3': 'D'}
data = {}
for c in cases:
    rr = sorted((r for r in rows if r['manuscript_case']==c), key=lambda r: float(r['velocity_m_s']))
    assert len(rr)==41
    data[c] = {k: np.array([float(r[k]) for r in rr]) for k in ['velocity_m_s','CT','CQ','efficiency']}

plt.rcParams.update({'font.family':'Times New Roman', 'mathtext.fontset':'stix',
                     'font.size':16, 'axes.labelsize':19, 'axes.linewidth':1.1,
                     'xtick.labelsize':15, 'ytick.labelsize':15,
                     'legend.frameon':False, 'savefig.facecolor':'white'})

# Match the existing Fig. 3 raster canvas: 1950 x 1860 pixels.
fig, ax = plt.subplots(figsize=(6.5, 6.2))
fig.subplots_adjust(left=.145, right=.865, bottom=.14, top=.86)
ax.set_xlim(0,40)
ax.set_ylim(0,.105)
ax.set_xlabel(r'$V$ (m/s)')
ax.set_ylabel(r'$C_T,\;10C_Q$', labelpad=5)
ax.xaxis.set_major_locator(MultipleLocator(10))
ax.xaxis.set_minor_locator(MultipleLocator(5))
ax.yaxis.set_major_locator(MultipleLocator(.02))
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p: '' if abs(x)<1e-10 else f'{x:.2f}'))
ax.tick_params(which='both', direction='in', top=True, right=False)
right = ax.twinx()
right.set_ylim(0,1)
right.set_ylabel(r'$\eta$', rotation=0, labelpad=10)
right.yaxis.set_major_locator(MultipleLocator(.2))
right.yaxis.set_major_formatter(FuncFormatter(lambda x,p: '' if abs(x)<1e-10 else f'{x:.1f}'))
right.tick_params(direction='in')
for c in cases:
    d=data[c]
    ax.plot(d['velocity_m_s'], d['CT'], color=colors[c], lw=1.8, ls=(0,(5,3)))
    ax.plot(d['velocity_m_s'], 10*d['CQ'], color=colors[c], lw=1.8, ls=(0,(1.2,2.4)))
    right.plot(d['velocity_m_s'], d['efficiency'], color=colors[c], lw=2.4,
               ls='-', marker=markers[c], markersize=5, markevery=[10,20,30,40])
case_handles = [Line2D([],[],color=colors[c],marker=markers[c],lw=2,markersize=5,label=c) for c in cases]
quantity_handles = [Line2D([],[],color='black',lw=2.4,ls='-',label=r'$\eta$'),
                    Line2D([],[],color='black',lw=1.8,ls=(0,(5,3)),label=r'$C_T$'),
                    Line2D([],[],color='black',lw=1.8,ls=(0,(1.2,2.4)),label=r'$10C_Q$')]
fig.legend(handles=case_handles, loc='upper center', bbox_to_anchor=(.5,.997), ncol=3,
           fontsize=14, columnspacing=1.5, handlelength=1.8)
fig.legend(handles=quantity_handles, loc='upper center', bbox_to_anchor=(.5,.94), ncol=3,
           fontsize=13.5, columnspacing=1.5, handlelength=2)
standalone=OUT/'Fig_03_combined_eta_solid_square.png'
fig.savefig(standalone,dpi=300)
plt.close(fig)

# A standalone composition preview, using the current manuscript's 0.48/0.49 widths.
fig=plt.figure(figsize=(13,6.8))
left=fig.add_axes([0,.10,.48,.48*13*(1860/1950)/6.8])
left.imshow(plt.imread(standalone))
left.set_axis_off()
fig.text(.24,.055,'Fig. 3  BEMT performance at 6000 rpm.',ha='center',va='center',fontsize=16,fontweight='bold')
table=fig.add_axes([.51,.18,.49,.68])
table.set_axis_off()
table.set_xlim(0,1)
table.set_ylim(0,1)
table.text(.5,.92,'Table 1  BEMT performance at 6000 rpm.',ha='center',va='center',fontsize=16,fontweight='bold')
x=[.035,.50,.70,.90]
for yy in [.85,.838]:
    table.plot([.02,.98],[yy,yy],color='black',lw=.75)
for xx,label in zip(x,['Metric','C1','C2','C3']):
    table.text(xx,.795,label,ha='left' if xx==x[0] else 'center',va='center',fontsize=16)
table.plot([.02,.98],[.758,.758],color='black',lw=.65)
entries=[(.714,r'$\overline{\eta}$',['0.54','0.62','0.62']),
         (.650,r'$\overline{\eta}$ gain (%)',['–','+13.08','+13.51']),
         (.510,r'$T$ (N)',['78.69','101.80','100.90']),
         (.443,r'$P$ (W)',['1988.00','2272.00','2261.32']),
         (.376,r'$\mathrm{FM}$',['0.46','0.60','0.59']),
         (.309,r'$\mathrm{FM}$ gain (%)',['–','+28.75','+27.65'])]
for yy,label,values in entries:
    table.text(x[0],yy,label,ha='left',va='center',fontsize=16)
    for xx,value in zip(x[1:],values):
        table.text(xx,yy,value,ha='center',va='center',fontsize=16)
table.plot([.02,.98],[.612,.612],color='black',lw=.65)
table.text(x[0],.568,'Under hovering conditions',ha='left',va='center',fontsize=15,fontstyle='italic')
for yy in [.266,.254]:
    table.plot([.02,.98],[yy,yy],color='black',lw=.75)
table.text(.5,.172,r'$\overline{\eta}$ is averaged over the optimization speed range.',ha='center',va='center',fontsize=15)
table.text(.5,.110,'Gains are relative to C1.',ha='center',va='center',fontsize=15)
composition=OUT/'Fig_03_combined_eta_solid_with_table_preview.png'
fig.savefig(composition,dpi=220)
plt.close(fig)
assert all(sha(ROOT/name)==value for name,value in hashes.items())
report={'preview_only':True,'main_pdf_and_manuscript_unchanged':True,
        'canvas_pixels':[1950,1860], 'line_styles':{'efficiency':'solid','CT':'dashed','10CQ':'dotted'},
        'composition':str(composition),'source_unchanged_hashes':hashes}
(OUT/'square_table_preview_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
