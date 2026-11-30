# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pandas",
#   "numpy",
#   "matplotlib",
# ]
# ///

"""Validasi konsep Labi dengan data OASIS (Marcus dkk., 2007; 2010).
Pertanyaan: apakah tes sekali dengan ambang populasi (MMSE < 24) melewatkan tahap sangat awal,
dan apakah perubahan baru terlihat bila dipantau terhadap nilai awal orang itu sendiri?"""
import sys, pandas as pd, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L = pd.read_csv(sys.argv[1]); C = pd.read_csv(sys.argv[2]); OUT = sys.argv[3]
CUT = 24
res = {}
for nm, d in [('OASIS-2 (kunjungan pertama)', L[L.Visit == 1]), ('OASIS-1', C.dropna(subset=['CDR', 'MMSE']))]:
    v = d[d.CDR == 0.5]
    res[nm] = dict(n=len(v), lolos=int((v.MMSE >= CUT).sum()), pct=round((v.MMSE >= CUT).mean() * 100, 1),
                   ge27=round((v.MMSE >= 27).mean() * 100, 1), median=v.MMSE.median())
# converter: CDR 0 di awal lalu naik ke 0.5
conv = []
for s, g in L[L.Group == 'Converted'].sort_values(['Subject ID', 'Visit']).groupby('Subject ID'):
    g = g.reset_index(drop=True)
    if g.CDR[0] != 0: continue  # buang subjek yang sudah CDR 0.5 di awal
    i = g.index[g.CDR >= 0.5][0]
    conv.append(dict(id=s, sex=g['M/F'][0], age0=g.Age[0], educ=g.EDUC[0], mmse0=g.MMSE[0], mmse_conv=g.MMSE[i],
                     tahun=round(g['MR Delay'][i] / 365.25, 1), drop=g.MMSE[0] - g.MMSE[i],
                     years=list(g['MR Delay'] / 365.25), mmse=list(g.MMSE), conv_i=i))
K = pd.DataFrame(conv)
assert len(K) == 13
res['converter'] = dict(n=len(K), lolos=int((K.mmse_conv >= CUT).sum()), ge27=int((K.mmse_conv >= 27).sum()),
                        tahun_median=K.tahun.median(), turun2=int((K['drop'] >= 2).sum()))
for k, v in res.items(): print(k, v)
print(K[['id', 'sex', 'age0', 'educ', 'mmse0', 'mmse_conv', 'tahun', 'drop']].to_string(index=False))

plt.rcParams.update({'font.family': 'serif', 'font.serif': ['TeX Gyre Termes', 'Liberation Serif'], 'font.size': 9.5,
                     'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 300})
T, G = '#A8553F', '#BDBDBD'
fig, (a, b) = plt.subplots(1, 2, figsize=(6.4, 2.5), gridspec_kw={'width_ratios': [1, 1.35], 'wspace': 0.32})
v = L[(L.Visit == 1) & (L.CDR == 0.5)].MMSE
bins = np.arange(14.5, 31.5, 1)
cnt, _ = np.histogram(v, bins)
a.bar(bins[:-1] + 0.5, cnt, width=0.85, color=[T if x >= CUT else G for x in bins[:-1] + 0.5])
a.axvline(CUT - 0.5, color='#222', ls='--', lw=0.8)
a.text(15, cnt.max() * 0.98, f'{res["OASIS-2 (kunjungan pertama)"]["pct"]:.0f}% di atas\nambang 24'.replace('.', ','),
       fontsize=8.5, color=T, va='top', ha='left')
a.set_xlabel('Skor MMSE'); a.set_ylabel('Jumlah orang')
a.set_title('(a) Demensia sangat awal (CDR 0,5), n = 52', fontsize=9.5)
for _, r in K.iterrows():
    hl = r.id == 'OAS2_0020'
    b.plot(r.years, r.mmse, color='#2F6F73' if hl else '#9E9E9E', lw=1.6 if hl else 0.8, alpha=1 if hl else 0.8, zorder=3 if hl else 1)
    b.plot(r.years[r.conv_i], r.mmse[r.conv_i], 'o', color=T, ms=4)
b.axhline(CUT, color='#222', ls='--', lw=0.8); b.text(7.3, CUT + 0.12, 'ambang populasi 24', fontsize=8.5, va='bottom', ha='right')
b.set_ylim(20.8, 30.8); b.set_xlabel('Tahun sejak kunjungan pertama'); b.set_ylabel('Skor MMSE')
b.set_title('(b) 13 orang yang beralih ke CDR 0,5', fontsize=9.5)
b.plot([], [], 'o', color=T, ms=4, label='saat CDR naik ke 0,5'); b.plot([], [], color='#2F6F73', lw=1.6, label='subjek OAS2_0020 (cermin persona)')
b.legend(frameon=False, fontsize=7.8, loc='lower left', bbox_to_anchor=(0, -0.02))
fig.subplots_adjust(left=0.08, right=0.99, bottom=0.18, top=0.88)
fig.savefig(OUT)
