"""Build current localized-case tables from recorded experiments only."""
from pathlib import Path
import json
from statistics import median
import shutil
ROOT=Path(__file__).resolve().parent
source=ROOT.parent/'python_implementation/results_current'
data=json.loads((source/'results.json').read_text())
rows=data['samples']
(ROOT/'data/current-results.json').write_text(json.dumps(data,indent=2))
(ROOT/'figures').mkdir(exist_ok=True)
for p in source.glob('*.pdf'):
    shutil.copy2(p,ROOT/'figures'/p.name)
for p in (source/'report_compact').glob('*.pdf'):
    shutil.copy2(p,ROOT/'figures'/p.name)
methods=('full','tt','mpo','qtt')
tables=[]
for metric,title,unit,scale in [('error','Relative weighted $L^2$ error','percent',100),
 ('runtime_s','Setup-plus-evolution runtime','seconds',1),
 ('storage_bytes','Final density storage','KiB',1/1024)]:
    lines=[r'\begin{table}[!htbp]\centering\footnotesize',
           r'\renewcommand{\arraystretch}{0.95}',
           r'\caption{'+title+' for the localized case ('+unit+'). A dash means not run.}',
           r'\begin{tabular}{rr rrrr}\toprule',
           r'$n$ & Model & Full & TT/Kronecker & TT/MPO & QTT/MPO\\\midrule']
    for n in (4,8,16,32,64,128):
        for model in (1,2,3):
            values=[]
            for method in methods:
                found=[r for r in rows if r['n']==n and r['model']==model and r['case']=='localized' and r['method']==method]
                values.append(f'{median(r[metric] for r in found)*scale:.4f}' if found else '--')
            lines.append(f'{n} & {model} & '+' & '.join(values)+r'\\')
    lines += [r'\bottomrule\end{tabular}\end{table}']
    tables.extend(lines)
(ROOT/'tables/current-results.tex').write_text('\n'.join(tables))
