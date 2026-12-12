"""Rebuild the vector figures from the included, unmodified benchmark data.
Run: python -m pip install matplotlib numpy && python rebuild_figures.py
"""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / 'data', ROOT / 'assets'
font_manager.fontManager.addfont(str(Path(matplotlib.get_data_path()) / 'fonts/ttf/cmss10.ttf'))
plt.rcParams.update({'font.family': 'cmss10', 'font.size': 18,
    'mathtext.fontset': 'cm', 'axes.unicode_minus': False, 'axes.labelsize': 18, 'axes.titlesize': 20,
    'xtick.labelsize': 16, 'ytick.labelsize': 16, 'pdf.fonttype': 42,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.edgecolor': '#B3BDC8', 'axes.linewidth': .7,
    'grid.color': '#D6DFE8', 'grid.linewidth': .65})
COLORS = ['#252525', '#0072B2', '#D55E00', '#009E73']
METHODS = ['full', 'tt', 'mpo', 'qtt']
LABELS = ['Full-grid LU', 'TT / Kronecker', 'TT / MPO', 'QTT / MPO']
MARKERS, SIZES = ['o', 's', '^', 'D'], [11, 10, 8, 5]
CASES = ['single', 'multimode', 'localized']
NS = [4, 8, 16, 32, 64, 128]
rows = json.loads((DATA / 'results.json').read_text())['samples']
lookup = {(r['case'], r['model'], r['method'], r['n']): r for r in rows}

# The plotted coordinates are the exact transforms used in the previous deck.
metrics = {
 'error': (lambda r: np.log10(100*r['error']), r'$\log_{10}$(error in %)', (-4, 2)),
 'runtime': (lambda r: np.log10(r['runtime_s']), r'$\log_{10}$(seconds)', (-3, 2)),
 'storage': (lambda r: np.log10(r['storage_bytes']/1024), r'$\log_{10}$(KiB)', (-1, 4)),
 'rank': (lambda r: max(r['ranks']), 'Maximum final rank', None),
 'peak': (lambda r: r['peak_bytes']/1024**2, 'Process peak (MiB)', (0, 1200)),
}
for metric, (transform, ylabel, limits) in metrics.items():
 for ci, case in enumerate(CASES):
  fig, axes = plt.subplots(1, 3, figsize=(12.5, 5.1))
  fig.subplots_adjust(left=.075, right=.985, bottom=.27, top=.88, wspace=.38)
  selected = range(1, 4) if metric == 'rank' else range(4)
  handles = []
  for model, ax in enumerate(axes, 1):
   for method in selected:
    y = [transform(lookup[case, model, METHODS[method], n])
         if (case, model, METHODS[method], n) in lookup else np.nan for n in NS]
    line, = ax.plot(NS, y, color=COLORS[method], marker=MARKERS[method],
        markersize=SIZES[method], markeredgewidth=.4, linewidth=1.9, label=LABELS[method])
    if model == 1: handles.append(line)
   ax.set_xscale('log', base=2)
   ax.set_xticks(NS, labels=[str(n) for n in NS])
   ax.minorticks_off()
   ax.set_xlim(2.8, 182)
   ax.set_ylim(limits or (0, [10, 14, 55][ci]))
   if metric == 'rank' and case == 'multimode':
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
   ax.set_xlabel('Spatial count $n$')
   ax.set_ylabel(ylabel)
   ax.set_title(['Model I', 'Model II', 'Model III'][model-1], loc='left', color='#005FCC', pad=12)
   ax.grid(axis='y')
  fig.legend(handles, [h.get_label() for h in handles], loc='lower center',
      ncol=len(handles), frameon=False, fontsize=18, handlelength=1.7,
      columnspacing=1.7, bbox_to_anchor=(.5, .015))
  fig.savefig(OUT / f'{metric}-{case}.pdf')
  plt.close(fig)

# Initial coordinate slices, exactly as specified in the experiment.
x = np.linspace(0, 1, 321)
y, z, E = .4, .6, 1.
def phi(a, b, c): return np.sin(a*np.pi*x)*np.sin(b*np.pi*y)*np.sin(c*np.pi*z)
def g(alpha, e): return np.asarray(e,dtype=float)**(-alpha)*(1-np.asarray(e)/10)**4
def f(q, c): return np.sin(np.pi*q)*np.exp(-((q-c)/.18)**2)
profiles = [phi(1,1,1)*g(3,E), phi(1,1,1)*g(3,E)+.02*phi(2,1,2)*g(2.5,E)+.015*phi(1,3,2)*g(2,E),
            f(x,.4)*f(y,.5)*f(z,.6)*g(3,E)]
fig, axes = plt.subplots(1,3,figsize=(12.5,4.4))
fig.subplots_adjust(left=.06,right=.965,bottom=.20,top=.88,wspace=.3)
for i, ax in enumerate(axes):
 ax.plot(x,profiles[i]/np.max(profiles[i]),color=COLORS[i+1],linewidth=2.5)
 ax.set(xlim=(0,1),ylim=(0,1.06),xlabel='$x$',title=['Single mode','Multimode','Localized'][i])
 ax.grid(axis='y');ax.set_yticks([0,.5,1])
axes[0].set_ylabel('Normalized density')
fig.savefig(OUT/'initial-profiles.pdf');plt.close(fig)
fig, ax = plt.subplots(figsize=(6,4.3));fig.subplots_adjust(left=.16,right=.97,bottom=.20,top=.95)
es=np.linspace(1,10,301)
ax.plot(es,g(3,es)/g(3,1),color=COLORS[1],linewidth=2.7)
ax.set(xlim=(1,10),ylim=(0,1.02),xlabel='Energy $E$',ylabel='$g_3(E)/g_3(1)$');ax.grid(axis='y')
fig.savefig(OUT/'initial-spectrum.pdf');plt.close(fig)

# Four physical diagnostics from the n=32, m=128 density data.
p = json.loads((DATA/'physical.json').read_text())
fig, axes = plt.subplots(2,2,figsize=(12.5,6.5))
fig.subplots_adjust(left=.07,right=.985,bottom=.22,top=.90,hspace=.63,wspace=.25)
labels=['Initial','Model I','Model II','Model III']
for ei, ax in enumerate(axes[0]):
 for i in range(4):ax.plot(p['x'], p['spatial'][ei][i],color=COLORS[i],linewidth=2,label=labels[i])
 ax.set(xlabel='$x$',ylabel='$E^3N$',title=f"Spatial slice, $E={p['energies'][ei]:.2f}$")
 ax.grid(axis='y')
for ax, field, title, ylabel in zip(axes[1],['observer_spectra','integrated_spectra'],
 ['Local observer spectrum','Spatially integrated spectrum'],['$E^3N$',r'$E^3\!\int_\Omega N\,\mathrm{d}V$']):
 for i in range(4):ax.plot(p['energy'],p[field][i],color=COLORS[i],linewidth=2)
 ax.set(xlabel='Energy $E$',ylabel=ylabel,title=title,xlim=(1,10));ax.grid(axis='y')
fig.legend(*axes[0,0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,.005))
fig.savefig(OUT/'physical-slices.pdf');plt.close(fig)
print('Rebuilt 18 vector figures from 189 benchmark records and the physical diagnostics.')
