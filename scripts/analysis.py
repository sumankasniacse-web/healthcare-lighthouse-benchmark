"""
Reproduces the statistics, tables and figures of the healthcare-website Lighthouse paper.
Input : data/scores_all.csv  (one row per website x platform; 'included' = Yes/No)
Output: results/tables.txt and results/Fig2..Fig5 PNG files
Run   : python3 scripts/analysis.py
"""
import csv, os, itertools
from collections import Counter, defaultdict
import numpy as np, scipy.stats as ss
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'results'); os.makedirs(OUT, exist_ok=True)
NM = ['Performance', 'Accessibility', 'Best Practices', 'SEO']
W = [0.248, 0.327, 0.177, 0.248]          # normalised expert weights (paper Table 4)
COLS = ['performance', 'accessibility', 'best_practices', 'seo']

# ---------- load (only valid audits are analysed)
P = {'desktop': {}, 'mobile': {}}
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'scores_all.csv'))):
    if r['included'] != 'Yes': continue
    P[r['platform']][r['website']] = [float(r[c]) if r[c] != '' else None for c in COLS]
D, M = P['desktop'], P['mobile']

def foqi(v):
    n = sum(a*b for a, b in zip(W, v) if b is not None); d = sum(a for a, b in zip(W, v) if b is not None); return n/d/100
def oqi(v):
    x = [b for b in v if b is not None]; return sum(x)/len(x)/100
def cat(x): return 'Excellent' if x >= .9 else 'Good' if x >= .8 else 'Average' if x >= .7 else 'Needs Improvement'

log = []
def say(s=''): log.append(s); print(s)

say(f'N valid: desktop={len(D)}, mobile={len(M)}, mobile Performance={sum(v[0] is not None for v in M.values())}')
# ---------- Table 5 / 6
say('\nTable 5/6  (N, min, Q1, median, Q3, max, mean, SD)')
for k in range(4):
    for lab, X in (('Desktop', D), ('Mobile', M)):
        a = np.array([v[k] for v in X.values() if v[k] is not None]); q = np.percentile(a, [25, 50, 75])
        say(f'{NM[k]:15s}{lab:8s} N={len(a):3d} min={a.min():.0f} Q1={q[0]:.2f} med={q[1]:.2f} Q3={q[2]:.2f} max={a.max():.0f} mean={a.mean():.2f} SD={a.std(ddof=1):.2f}')
# ---------- Table 7/8
say('\nTable 7/8  desktop vs mobile (paired websites)')
res = []
for k in range(4):
    pr = [(D[u][k], M[u][k]) for u in D if u in M and D[u][k] is not None and M[u][k] is not None]
    d = np.array([a for a, b in pr]); m = np.array([b for a, b in pr]); sh = ss.shapiro(d-m)
    if sh.pvalue > .05:
        t = ss.ttest_rel(d, m); res.append((NM[k], len(pr), sh.pvalue, 'paired t', f't={t.statistic:.2f}', t.pvalue, f'd={(d-m).mean()/(d-m).std(ddof=1):.2f}'))
    else:
        nz = (m-d)[(m-d) != 0]; r = ss.rankdata(abs(nz)); wp, wm = r[nz > 0].sum(), r[nz < 0].sum()
        w = ss.wilcoxon(m, d, zero_method='wilcox', method='auto'); res.append((NM[k], len(pr), sh.pvalue, 'Wilcoxon', f'W={w.statistic:.1f}', w.pvalue, f'RBC(desktop-mobile)={-(wp-wm)/(wp+wm):.3f}'))
ps = np.array([r[5] for r in res]); order = np.argsort(ps); holm = np.zeros(4); prev = 0
for rank, i in enumerate(order): prev = max(prev, min(1, ps[i]*(4-rank))); holm[i] = prev
for r, h in zip(res, holm): say(f'{r[0]:15s} N={r[1]} Shapiro p={r[2]:.4f} {r[3]} {r[4]} p={r[5]:.4f} {r[6]} Holm p={h:.3f}')
# ---------- correlations
CORR = {}
for lab, X in (('desktop', D), ('mobile', M)):
    C = np.eye(4)
    for i, j in itertools.combinations(range(4), 2):
        pr = np.array([(v[i], v[j]) for v in X.values() if v[i] is not None and v[j] is not None]); C[i, j] = C[j, i] = np.corrcoef(pr[:, 0], pr[:, 1])[0, 1]
    CORR[lab] = C; say(f'\nPearson r ({lab}):'); say(str(np.round(C, 2)))
# ---------- Top 10 (ties broken by FOQI)
def top(X, k):
    c = [(u, v[k]) for u, v in X.items() if v[k] is not None]; c.sort(key=lambda x: (-x[1], -foqi(X[x[0]]), x[0])); return c[:10]
TOP = {'desktop': [top(D, k) for k in range(4)], 'mobile': [top(M, k) for k in range(4)]}
for lab in TOP:
    say(f'\nTable {"9" if lab=="desktop" else "10"}  top-10 {lab}')
    for i in range(10): say('  '.join(f'{NM[k][:4]} {TOP[lab][k][i][1]:.0f} {TOP[lab][k][i][0]:28s}' for k in range(4)))
tops = defaultdict(lambda: {'desktop': [], 'mobile': []})
for lab in TOP:
    for k in range(4):
        for u, _ in TOP[lab][k]: tops[u][lab].append(NM[k])
both = sorted(((u, v) for u, v in tops.items() if v['desktop'] and v['mobile']), key=lambda kv: (-(len(kv[1]['desktop'])+len(kv[1]['mobile'])), kv[0]))
say(f'\nTable 11/12  {len(both)} websites in top 10 on both platforms')
for u, v in both: say(f'{u:28s} desktop={",".join(v["desktop"])} | mobile={",".join(v["mobile"])} | total={len(v["desktop"])+len(v["mobile"])}')
# ---------- Table 13 + 14
say('\nTable 13')
for nm, f in (('Equal-weight OQI', oqi), ('Fuzzy-weighted OQI', foqi)):
    for lab, X in (('desktop', D), ('mobile', M)):
        c = Counter(cat(f(v)) for v in X.values()); say(f'{nm:20s}{lab:8s}' + ' '.join(f'{k}={c[k]}' for k in ['Excellent', 'Good', 'Average', 'Needs Improvement']))
for lab, X in (('desktop', D), ('mobile', M)):
    a = [oqi(v) for v in X.values()]; b = [foqi(v) for v in X.values()]
    say(f'Spearman rho OQI vs FOQI ({lab}) = {ss.spearmanr(a, b)[0]:.3f}; Kendall tau = {ss.kendalltau(a, b)[0]:.3f}')
    rk = sorted(((foqi(v), u) for u, v in X.items()), reverse=True); n = len(rk)
    say(f'Table 14 {lab} (N={n}): top ' + ', '.join(f'{i+1}.{u} {f:.4f}' for i, (f, u) in enumerate(rk[:10])))
    say(f'                bottom ' + ', '.join(f'{n-9+i}.{u} {f:.4f}' for i, (f, u) in enumerate(rk[-10:])))
open(os.path.join(OUT, 'tables.txt'), 'w').write('\n'.join(log))
# ---------- figures
CB = {'Desktop': '#0072B2', 'Mobile': '#E69F00'}
fig, axs = plt.subplots(1, 4, figsize=(13, 4.2))
for k, ax in enumerate(axs):
    d = [v[k] for v in D.values() if v[k] is not None]; m = [v[k] for v in M.values() if v[k] is not None]
    bp = ax.boxplot([d, m], tick_labels=[f'Desktop\n(n={len(d)})', f'Mobile\n(n={len(m)})'], patch_artist=True, widths=.55, medianprops=dict(color='black', lw=1.6))
    for pa, c in zip(bp['boxes'], CB.values()): pa.set_facecolor(c); pa.set_alpha(.75)
    ax.set_title(f'({"abcd"[k]}) {NM[k]}', fontweight='bold'); ax.set_ylim(0, 105); ax.grid(axis='y', alpha=.3)
    if k == 0: ax.set_ylabel('Lighthouse score (0-100)')
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'Fig2_boxplots.png'), dpi=300); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 4.6)); x = np.arange(4); w = .36
for j, (lab, X) in enumerate((('Desktop', D), ('Mobile', M))):
    mu = [np.mean([v[k] for v in X.values() if v[k] is not None]) for k in range(4)]; sd = [np.std([v[k] for v in X.values() if v[k] is not None], ddof=1) for k in range(4)]
    ax.bar(x+(j-.5)*w, mu, w, yerr=sd, capsize=3, label=lab, color=CB[lab], alpha=.85)
    for xi, mv in zip(x+(j-.5)*w, mu): ax.text(xi, mv+3, f'{mv:.1f}', ha='center', fontsize=8, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(NM); ax.set_ylim(0, 115); ax.set_ylabel('Mean score (± SD)'); ax.legend(); ax.grid(axis='y', alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'Fig3_mean_scores.png'), dpi=300); plt.close(fig)
fig, axs = plt.subplots(1, 2, figsize=(13, 5.2))
for ax, lab, ttl in zip(axs, ('desktop', 'mobile'), ('(a) Desktop Evaluation', '(b) Mobile Evaluation')):
    C = CORR[lab]; im = ax.imshow(C, cmap='viridis', vmin=-.3, vmax=1)
    for i in range(4):
        for j in range(4): ax.text(j, i, f'{C[i,j]:.2f}', ha='center', va='center', color='black' if C[i, j] > .6 else 'white', fontweight='bold')
    ax.set_xticks(range(4)); ax.set_yticks(range(4)); ax.set_xticklabels(NM, rotation=20, ha='right'); ax.set_yticklabels(NM); ax.set_title(ttl, fontweight='bold')
fig.colorbar(im, ax=axs, fraction=.025, pad=.03).set_label('Pearson Correlation (r)')
fig.savefig(os.path.join(OUT, 'Fig4_correlation.png'), dpi=300, bbox_inches='tight'); plt.close(fig)
names = [u for u, v in both][::-1]; dd = [len(v['desktop']) for u, v in both][::-1]; mm = [len(v['mobile']) for u, v in both][::-1]
fig, ax = plt.subplots(figsize=(8, 6)); y = np.arange(len(names))
ax.barh(y, dd, color=CB['Desktop'], label='Desktop'); ax.barh(y, mm, left=dd, color=CB['Mobile'], label='Mobile')
for yi, (a, b) in enumerate(zip(dd, mm)): ax.text(a+b+.05, yi, str(a+b), va='center', fontsize=9)
ax.set_yticks(y); ax.set_yticklabels(names); ax.set_xlabel('Top-10 appearances across the four dimensions'); ax.set_xlim(0, max(a+b for a, b in zip(dd, mm))+.8); ax.legend(loc='lower right'); ax.grid(axis='x', alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(OUT, 'Fig5_frequency.png'), dpi=300); plt.close(fig)
print('\nDone. Results written to', OUT)
