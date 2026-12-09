"""Comparison plots and dimensionless physical slices from saved experiments."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache' / 'matplotlib'))
import json
from statistics import median
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from cosmic_rays.model import Grid, Model, exact

OUT = ROOT / 'results_current'
METHODS = ('full', 'tt', 'mpo', 'qtt')
LABELS = {'full':'Full grid', 'tt':'TT / Kronecker', 'mpo':'TT / MPO', 'qtt':'QTT / MPO'}
COLORS = dict(zip(METHODS, ('#333333','#1565c0','#e07a00','#9c27b0')))
CASES = ('single','multimode','localized')


def comparisons(rows, compact=False):
    target = OUT / 'report_compact' if compact else OUT
    target.mkdir(exist_ok=True)
    specs = [('error','Relative weighted L² error (%)',100),
             ('runtime_s','Setup + evolution (s)',1),
             ('storage_bytes','Final density storage (KiB)',1/1024),
             ('peak_bytes','Peak process memory (MiB)',1/2**20),
             ('rank','Largest final state rank',1)]
    for metric, label, scale in specs:
        fig, axes = plt.subplots(3,3,figsize=(9,5.7) if compact else (9,7.6),
                                 constrained_layout=True)
        for i,case in enumerate(CASES):
            for j,model in enumerate((1,2,3)):
                ax=axes[i,j]
                for method in METHODS:
                    data=sorted([r for r in rows if r['case']==case and r['model']==model
                                 and r['method']==method],key=lambda r:r['n'])
                    if metric=='rank' and method=='full':
                        continue
                    values=[max(r['ranks']) if metric=='rank' else r[metric]*scale for r in data]
                    # Open, differing markers keep coincident error curves visible.
                    marker={'full':'o','tt':'s','mpo':'^','qtt':'x'}[method]
                    ax.plot([r['n'] for r in data],values,marker=marker,
                            fillstyle='none',color=COLORS[method],label=LABELS[method],
                            linestyle={'full':'-','tt':'--','mpo':':','qtt':'-.'}[method])
                ax.set(title=f'{case.capitalize()} | Model {model}',xlabel='Spatial count n',
                       ylabel=label,xscale='log',xticks=[4,8,16,32,64,128])
                ax.set_xticklabels(['4','8','16','32','64','128'])
                if metric!='rank': ax.set_yscale('log')
                ax.grid(alpha=.2)
                if compact:
                    ax.tick_params(labelsize=7)
                    ax.title.set_fontsize(9)
                    ax.xaxis.label.set_fontsize(8)
                    ax.yaxis.label.set_fontsize(8)
        handles,labels=axes[0,0].get_legend_handles_labels()
        fig.legend(handles,labels,loc='outside lower center',ncol=4,
                   fontsize=8 if compact else 10)
        fig.savefig(target/f'{metric}.png',dpi=180,bbox_inches='tight')
        fig.savefig(target/f'{metric}.pdf',bbox_inches='tight')
        plt.close(fig)


def physics():
    g=Grid(n=32,m=128)
    initial=exact(g,Model(1),'localized',0)
    values=[np.load(OUT/f'localized_model{k}.npy') for k in (1,2,3)]
    ix,iy,iz=[int(np.argmin(abs(x-c))) for x,c in zip(g.xyz,(.4,.5,.6))]
    qs=[int(np.argmin(abs(g.energy-e))) for e in (2.,5.)]
    fig,axes=plt.subplots(2,4,figsize=(12,6),constrained_layout=True)
    for row,q in enumerate(qs):
        planes=[g.energy[q]**3 * v[:,:,iz,q] for v in [initial]+values]
        maximum=max(p.max() for p in planes)
        for col,(plane,title) in enumerate(zip(planes,['Initial','Model I','Model II','Model III'])):
            # Add known zero boundary values to the plotting coordinates.
            coords=np.r_[0,g.xyz[0],1]
            img=axes[row,col].pcolormesh(coords,coords,np.pad(plane,1).T,
                                       cmap='viridis',vmin=0,vmax=maximum,shading='auto')
            axes[row,col].set(xlabel='x',ylabel='y',title=f'{title}; E={g.energy[q]:.2f}',aspect='equal')
        fig.colorbar(img,ax=axes[row,:],label='E³ N (common scale within row)',shrink=.8)
    fig.suptitle(f'Localized density: z={g.xyz[2][iz]:.3f}; initial t=0, models t=0.2')
    fig.savefig(OUT/'spatial_maps.png',dpi=180);fig.savefig(OUT/'spatial_maps.pdf');plt.close(fig)

    fig,axes=plt.subplots(2,2,figsize=(10,7),constrained_layout=True)
    names=['Initial','Model I','Model II','Model III']
    for v,name in zip([initial]+values,names):
        for ax,q in zip(axes[0],qs):
            ax.plot(np.r_[0,g.xyz[0],1],np.r_[0,g.energy[q]**3*v[:,iy,iz,q],0],label=name)
            ax.set(xlabel='x',ylabel='E³ N',title=f'Spatial slice, E={g.energy[q]:.2f}')
        axes[1,0].plot(g.energy,g.energy**3*v[ix,iy,iz,:],label=name)
        axes[1,1].plot(g.energy,g.energy**3*v.sum(axis=(0,1,2))*g.volume_element,label=name)
    axes[1,0].set(xlabel='Energy E',ylabel='E³ N',title=f'Observer spectrum at ({g.xyz[0][ix]:.3f}, {g.xyz[1][iy]:.3f}, {g.xyz[2][iz]:.3f})')
    axes[1,1].set(xlabel='Energy E',ylabel='E³ ∫ N dV',title='Spatially integrated spectrum')
    for ax in axes.flat:
        ax.legend(fontsize=8);ax.grid(alpha=.2)
    fig.savefig(OUT/'physical_slices.png',dpi=180);fig.savefig(OUT/'physical_slices.pdf');plt.close(fig)


if __name__=='__main__':
    rows=json.loads((OUT/'results.json').read_text())['samples']
    groups = {}
    for row in rows:
        key = (row['case'], row['model'], row['method'], row['n'])
        groups.setdefault(key, []).append(row)
    aggregated = []
    for group in groups.values():
        row = dict(group[0])
        for key in ('error', 'runtime_s', 'storage_bytes', 'peak_bytes'):
            row[key] = median(item[key] for item in group)
        aggregated.append(row)
    comparisons(aggregated)
    comparisons(aggregated, compact=True)
    physics()
