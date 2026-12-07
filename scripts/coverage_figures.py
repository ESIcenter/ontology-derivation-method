"""Steps S4: coverage heat map and pairwise overlap from a coverage matrix.

Usage: python3 coverage_figures.py <coverage-matrix.csv> <out_dir> [--machine-readable "R1,R3"]

The CSV has one row per dimension and one column per resource, with cells ● (primary), ○ (partial) or – (none);
the letters P, p and - are accepted too. Writes coverage-heatmap.png/.svg, overlap.png/.svg and coverage-stats.json.
"""
import json, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

import csv, argparse
ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('out'); ap.add_argument('--machine-readable', default='')
a = ap.parse_args()
rows = list(csv.reader(open(a.csv, encoding='utf-8')))
T = {'frameworks': rows[0][1:], 'rows': rows[1:]}
out = a.out
fw = T['frameworks']
dims = [r[0] for r in T['rows']]
val = {'●': 2, '○': 1, '–': 0, 'P': 2, 'p': 1, '-': 0, '': 0}
M = np.array([[val[c.strip()] for c in r[1:]] for r in T['rows']])
ink, ink2, grid = '#1F2933', '#5B6675', '#FFFFFF'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': ink2})
seq = ['#EEF1F5', '#8EA9CC', '#0F2D52']
mr = {x.strip() for x in a.machine_readable.split(',') if x.strip()}   # published in machine-readable form

# ── Figure 4.1: heatmap sorted by coverage, with marginal counts ─────────────
score = M.sum(axis=1)
order = np.argsort(-score, kind='stable')
Ms = M[order]; ds = [dims[i] for i in order]
colscore = M.sum(axis=0); corder = np.argsort(-colscore, kind='stable')
Ms = Ms[:, corder]; fws = [fw[j] for j in corder]
fig = plt.figure(figsize=(max(7.0, 2.6 + 0.66 * len(fw)), max(3.5, 1.2 + 0.33 * len(dims))), dpi=220)
gs = fig.add_gridspec(1, 2, width_ratios=[10, 3.2], wspace=0.04)
ax = fig.add_subplot(gs[0]); bx = fig.add_subplot(gs[1], sharey=ax)
ax.imshow(Ms, cmap=ListedColormap(seq), vmin=0, vmax=2, aspect='auto')
sym = {2: '●', 1: '○', 0: '–'}
for i in range(Ms.shape[0]):
    for j in range(Ms.shape[1]):
        v = Ms[i, j]
        ax.text(j, i, sym[v], ha='center', va='center', fontsize=10 if v else 9,
                color='white' if v == 2 else ink)
ax.set_xticks(range(len(fws)))
ax.set_xticklabels([f + ('*' if f in mr else '') for f in fws], rotation=40, ha='right', color=ink)
ax.set_yticks(range(len(ds))); ax.set_yticklabels(ds, color=ink)
ax.set_xticks(np.arange(-.5, len(fws), 1), minor=True); ax.set_yticks(np.arange(-.5, len(ds), 1), minor=True)
ax.grid(which='minor', color=grid, linewidth=2); ax.tick_params(which='both', length=0)
for s in ax.spines.values(): s.set_visible(False)
prim = (Ms == 2).sum(axis=1); part = (Ms == 1).sum(axis=1)
y = np.arange(len(ds))
bx.barh(y, prim, color=seq[2], height=0.62, label='primary')
bx.barh(y, part, left=prim + 0.08, color=seq[1], height=0.62, label='partial')
for i in range(len(ds)):
    bx.text(prim[i] + part[i] + 0.35, i, f'{prim[i]} + {part[i]}', va='center', fontsize=8, color=ink2)
bx.set_xlim(0, len(fw) + 1.5); bx.tick_params(axis='y', length=0, labelleft=False); bx.tick_params(axis='x', colors=ink2, labelsize=8)
bx.set_xticks(list(range(0, len(fw) + 1, 5))); bx.set_xlabel('sources covering\n(primary + partial)', color=ink2, fontsize=8)
for s in ['top', 'right', 'left']: bx.spines[s].set_visible(False)
bx.legend(loc='lower right', frameon=False, fontsize=8)
fig.text(0.01, 0.005, '● primary   ○ partial   – none      * published in machine-readable form', fontsize=8, color=ink2)
fig.savefig(f'{out}/coverage-heatmap.png', bbox_inches='tight', facecolor='white')
fig.savefig(f'{out}/coverage-heatmap.svg', bbox_inches='tight', facecolor='white')

# ── Figure 4.2: shared primary dimensions between frameworks ─────────────────
P = (M == 2).astype(int)
S = P.T @ P
n = len(fw)
fig, ax = plt.subplots(figsize=(max(4.5, 0.62 * len(fw) + 1.6), max(4.0, 0.56 * len(fw) + 1)), dpi=220)
mask = np.triu(np.ones_like(S, dtype=bool), k=1)
Sm = np.ma.array(S, mask=mask)
cmap = matplotlib.colormaps['Blues'].copy(); cmap.set_bad('white')
ax.imshow(Sm, cmap=ListedColormap(['#F4F6F9', '#D6E0EC', '#A9BED9', '#6F8FBA', '#3E6397', '#1F4675', '#0F2D52']),
          vmin=0, vmax=max(6, int(S.max())))
for i in range(n):
    for j in range(n):
        if j <= i:
            v = S[i, j]
            ax.text(j, i, str(v), ha='center', va='center', fontsize=8.5,
                    color='white' if v >= 4 else ink, fontweight='bold' if i == j else 'normal')
ax.set_xticks(range(n)); ax.set_xticklabels(fw, rotation=40, ha='right', color=ink)
ax.set_yticks(range(n)); ax.set_yticklabels(fw, color=ink)
ax.set_xticks(np.arange(-.5, n, 1), minor=True); ax.set_yticks(np.arange(-.5, n, 1), minor=True)
ax.grid(which='minor', color='white', linewidth=2); ax.tick_params(which='both', length=0)
for s in ax.spines.values(): s.set_visible(False)
fig.text(0.02, 0.01, 'Cells: number of dimensions covered primarily by both sources; diagonal: by the source itself.',
         fontsize=8, color=ink2)
fig.savefig(f'{out}/overlap.png', bbox_inches='tight', facecolor='white')
fig.savefig(f'{out}/overlap.svg', bbox_inches='tight', facecolor='white')
json.dump({'dims_sorted': ds, 'prim': prim.tolist(), 'part': part.tolist(), 'shared': S.tolist(), 'fw': fw,
           'fw_primary': P.sum(axis=0).tolist(), 'fw_partial': (M == 1).sum(axis=0).tolist()},
          open(f'{out}/coverage-stats.json', 'w'), indent=0)
print('ok')
