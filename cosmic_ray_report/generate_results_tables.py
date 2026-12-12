"""Build report figures and compact tables from saved measurements only.

No simulations run here. The report uses its own readable figure layout;
full-size presentation plots and the source measurements remain untouched.
"""
from pathlib import Path
from statistics import median
import json
import os

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'python_implementation/results_current'
os.environ.setdefault('MPLCONFIGDIR', str(ROOT.parent / 'tmp/report-review/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator, NullLocator, StrMethodFormatter

METHODS = ('full', 'tt', 'mpo', 'qtt')
CASES = ('single', 'multimode', 'localized')
NAMES = {'single': 'Single mode', 'multimode': 'Multimode', 'localized': 'Localized'}
LABELS = {'full': 'Full grid', 'tt': 'TT/Kronecker', 'mpo': 'TT/MPO', 'qtt': 'QTT/MPO'}
COLORS = {'full': '#333333', 'tt': '#1565c0', 'mpo': '#c36b00', 'qtt': '#9333a0'}
DATA = json.loads((SOURCE / 'results.json').read_text())
GROUPS = {}
for row in DATA['samples']:
    GROUPS.setdefault((row['case'], row['model'], row['method'], row['n']), []).append(row)
ROWS = []
for group in GROUPS.values():
    row = dict(group[0])
    for key in ('error', 'runtime_s', 'storage_bytes', 'peak_bytes'):
        row[key] = median(item[key] for item in group)
    ROWS.append(row)


def sample(case, model, method, n=128):
    return next(row for row in ROWS if (row['case'], row['model'], row['method'], row['n']) == (case, model, method, n))


def tables():
    lines = [r'\begin{table}[H]\centering\small',
             r'\renewcommand{\arraystretch}{1.12}',
             r'\caption{Finest-grid relative weighted $L^2$ error (percent), using TT/MPO at $n=128,m=512$. All tensor methods agree to the shown precision.}',
             r'\label{tab:summary-error}',
             r'\begin{tabular}{lrrr}\toprule',
             r'Initial profile & Model I & Model II & Model III\\\midrule']
    for case in CASES:
        values = [f"{100*sample(case, model, 'mpo')['error']:.6f}" for model in (1, 2, 3)]
        lines.append(NAMES[case] + ' & ' + ' & '.join(values) + r'\\')
    lines += [r'\bottomrule\end{tabular}\end{table}']
    (ROOT / 'tables/summary-errors.tex').write_text('\n'.join(lines) + '\n')
    for metric, filename, label, caption, unit, scale in (
        ('runtime_s', 'current-results', 'summary-cost',
         'Finest-grid setup-plus-evolution runtime. Each timing is one measured run at $n=128,m=512$.', 's', 1),
        ('storage_bytes', 'summary-storage', 'summary-storage',
         'Finest-grid final density storage at $n=128,m=512$, excluding operators and workspaces.', 'KiB', 1/1024),
    ):
        lines = [r'\begin{table}[H]\centering\small',
                 r'\renewcommand{\arraystretch}{1.1}\setlength{\tabcolsep}{5pt}',
                 r'\caption{' + caption + '}',
                 r'\label{tab:' + label + '}',
                 r'\begin{tabular}{lrrrrrr}\toprule',
                 r' & \multicolumn{2}{c}{Model I (' + unit + r')} & \multicolumn{2}{c}{Model II (' + unit + r')} & \multicolumn{2}{c}{Model III (' + unit + r')}\\',
                 r'\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}',
                 r'Profile & TT/MPO & QTT/MPO & TT/MPO & QTT/MPO & TT/MPO & QTT/MPO\\\midrule']
        for case in CASES:
            values = [f"{sample(case, model, method)[metric]*scale:.2f}"
                      for model in (1, 2, 3) for method in ('mpo', 'qtt')]
            lines.append(NAMES[case] + ' & ' + ' & '.join(values) + r'\\')
        lines += [r'\bottomrule\end{tabular}\end{table}']
        (ROOT / ('tables/' + filename + '.tex')).write_text('\n'.join(lines) + '\n')



def figures():
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8,
                         'axes.titlesize': 9, 'axes.labelsize': 8.5,
                         'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'pdf.fonttype': 42, 'axes.edgecolor': '#818a94'})
    specs = [('error', 'Relative weighted L² error (%)', 100),
             ('runtime_s', 'Setup + evolution (s)', 1),
             ('storage_bytes', 'Final density storage (KiB)', 1/1024),
             ('peak_bytes', 'Peak process memory (MiB)', 1/2**20),
             ('rank', 'Largest retained final state rank', 1)]
    for metric, title, scale in specs:
        fig, axes = plt.subplots(3, 3, figsize=(6.6, 4.55), layout='constrained')
        for i, case in enumerate(CASES):
            for j, model in enumerate((1, 2, 3)):
                ax = axes[i, j]
                for method in METHODS:
                    if metric == 'rank' and method == 'full':
                        continue
                    rows = sorted((r for r in ROWS if (r['case'], r['model'], r['method']) == (case, model, method)), key=lambda r: r['n'])
                    vals = [max(r['ranks']) if metric == 'rank' else r[metric]*scale for r in rows]
                    ax.plot([r['n'] for r in rows], vals, color=COLORS[method],
                            marker={'full':'o','tt':'s','mpo':'^','qtt':'x'}[method],
                            linestyle={'full':'-','tt':'--','mpo':':','qtt':'-.'}[method],
                            fillstyle='none', markersize=3.3, linewidth=1, markeredgewidth=.8,
                            label=LABELS[method])
                ax.set_xscale('log', base=2)
                ax.set_xticks([4,8,16,32,64,128], labels=['4','8','16','32','64','128'])
                if i != 2:
                    ax.tick_params(labelbottom=False)
                else:
                    ax.set_xlabel('Spatial count n')
                if j == 0:
                    ax.set_ylabel(NAMES[case])
                if i == 0:
                    ax.set_title(['Model I','Model II','Model III'][j], color='#173e67', fontweight='bold')
                if metric != 'rank':
                    ax.set_yscale('log')
                    if metric == 'peak_bytes':
                        lower, upper = ax.get_ylim()
                        ax.set_yticks(np.geomspace(lower, upper, 3))
                        ax.yaxis.set_major_formatter(StrMethodFormatter('{x:.0f}'))
                        ax.yaxis.set_minor_locator(NullLocator())
                else:
                    ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=4))
                ax.grid(alpha=.16, linewidth=.6)
        fig.suptitle(title, fontsize=9, color='#173e67')
        handles, labels = axes[0,0].get_legend_handles_labels()
        fig.legend(handles, labels, loc='outside lower center', ncol=len(labels), frameon=False, fontsize=8)
        fig.savefig(ROOT / 'figures' / f'{metric}.pdf', bbox_inches='tight')
        plt.close(fig)


def physical_figures():
    """Replot the existing n=32 states; no numerical evolution is performed."""
    n, m = 32, 128
    x = np.arange(1, n + 1) / (n + 1)
    energy = 10.0 ** (np.arange(m) / m)
    centers = (.4, .5, .6)
    factors = [np.sin(np.pi*x) * np.exp(-((x-c)/.18)**2) for c in centers]
    spectrum = energy**-3 * (1-energy/10)**4
    initial = np.einsum('i,j,k,q->ijkq', *factors, spectrum)
    values = [np.load(SOURCE / f'localized_model{k}.npy') for k in (1,2,3)]
    assert all(v.shape == initial.shape == (n,n,n,m) for v in values)
    ix, iy, iz = [int(np.argmin(abs(x-c))) for c in centers]
    qs = [int(np.argmin(abs(energy-e))) for e in (2.,5.)]
    coords = np.r_[0,x,1]
    fig, axes = plt.subplots(2,4,figsize=(6.6,3.4),layout='constrained')
    for row,q in enumerate(qs):
        planes = [energy[q]**3*v[:,:,iz,q] for v in [initial]+values]
        maximum = max(p.max() for p in planes)
        for col,(plane,title) in enumerate(zip(planes, ['Initial','Model I','Model II','Model III'])):
            ax = axes[row,col]
            im = ax.pcolormesh(coords,coords,np.pad(plane,1).T,cmap='viridis',
                               vmin=0,vmax=maximum,shading='auto',rasterized=True)
            ax.set(aspect='equal',xticks=[0,.5,1],yticks=[0,.5,1])
            ax.set_xlabel('x')
            if col == 0:
                ax.set_ylabel(f'E={energy[q]:.2f}\ny')
            else:
                ax.tick_params(labelleft=False)
            if row == 0:
                ax.set_title(title, color='#173e67',fontweight='bold')
        cb = fig.colorbar(im,ax=axes[row,:],shrink=.88,aspect=18,pad=.015)
        cb.set_label('E³ N',fontsize=8)
        cb.ax.tick_params(labelsize=7)
    fig.suptitle(f'Localized density: z={x[iz]:.3f}; initial t=0, models t=0.2',fontsize=9,color='#173e67')
    fig.savefig(ROOT / 'figures/spatial_maps.pdf',bbox_inches='tight',dpi=220)
    plt.close(fig)
    fig,axes = plt.subplots(2,2,figsize=(6.6,4.4),layout='constrained')
    colors = ['#58636f','#1565c0','#c36b00','#9333a0']
    for v,name,color in zip([initial]+values,['Initial','Model I','Model II','Model III'],colors):
        for ax,q in zip(axes[0],qs):
            ax.plot(coords,np.r_[0,energy[q]**3*v[:,iy,iz,q],0],label=name,color=color,linewidth=1.3)
            ax.set(xlabel='x',ylabel='E³ N',title=f'Spatial slice, E={energy[q]:.2f}')
        axes[1,0].plot(energy,energy**3*v[ix,iy,iz,:],label=name,color=color,linewidth=1.3)
        axes[1,1].plot(energy,energy**3*v.sum(axis=(0,1,2))/(n+1)**3,label=name,color=color,linewidth=1.3)
    axes[1,0].set(xlabel='Energy E',ylabel='E³ N',title=f'Local observer spectrum\n({x[ix]:.3f}, {x[iy]:.3f}, {x[iz]:.3f})')
    axes[1,1].set(xlabel='Energy E',ylabel='E³ ∫ N dV',title='Spatially integrated spectrum')
    for ax in axes.flat:
        ax.grid(alpha=.16)
        ax.title.set_color('#173e67')
    handles,labels = axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=4,frameon=False,fontsize=8)
    fig.savefig(ROOT / 'figures/physical_slices.pdf',bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'figures').mkdir(exist_ok=True)
    (ROOT / 'tables').mkdir(exist_ok=True)
    (ROOT / 'data/current-results.json').write_text(json.dumps(DATA, indent=2))
    tables()
    figures()
    physical_figures()
