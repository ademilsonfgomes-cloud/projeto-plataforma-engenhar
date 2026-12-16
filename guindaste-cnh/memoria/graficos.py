# Gráficos da memória de cálculo (esforços, chumbadores, solo, tombamento, aço)
import json, os, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, 'R.json')))
C1, C2, TX, T2, GR = '#257de0', '#f47230', '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 9, 'axes.edgecolor': '#999', 'axes.labelcolor': TX,
                     'xtick.color': T2, 'ytick.color': T2, 'axes.grid': True, 'grid.color': GR, 'grid.linewidth': .6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'lines.linewidth': 2})
g = 9.80665 / 1000
def br(v, n=1): return ('%.*f' % (n, v)).replace('.', ',')
def save(fig, fn): fig.tight_layout(); fig.savefig(os.path.join(D, fn), dpi=200); plt.close(fig)

# 1 — momentos na lança e na coluna
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.7), gridspec_kw={'width_ratios': [1.5, 1]})
xs = [i * 0.05 for i in range(101)]
def Ml(x, psi): return ((1000 + 100) * psi * max(0, 5.0 - x) + 350 * max(0, 2.6 - x)) * g
for psi, c, lab in ((1.0, C1, 'Estático'), (1.15, C2, 'Serviço (ψ = 1,15)')):
    ax[0].plot(xs, [Ml(x, psi) for x in xs], color=c, label=lab)
ax[0].set_xlabel('Distância ao eixo da coluna (m)'); ax[0].set_ylabel('M na lança (kN·m)'); ax[0].set_title('Lança — momento fletor', fontsize=9.5, color=TX, loc='left')
ax[0].annotate('%s kN·m' % br(Ml(0, 1.15)), (0, Ml(0, 1.15)), xytext=(8, -2), textcoords='offset points', color=TX, fontsize=8)
ax[0].legend(fontsize=8)
hs = [0, 5]
ax[1].plot([R['Mres'], R['Mres']], hs, color=C1, label='Serviço'); ax[1].plot([R['Md'], R['Md']], hs, color=C2, label='ELU')
ax[1].set_xlim(0, 120); ax[1].set_ylim(0, 5.2); ax[1].set_xlabel('M na coluna (kN·m)'); ax[1].set_ylabel('Altura (m)')
ax[1].set_title('Coluna — momento (constante)', fontsize=9.5, color=TX, loc='left')
ax[1].text(R['Mres'] - 2, 4.6, br(R['Mres']), ha='right', fontsize=8, color=TX); ax[1].text(R['Md'] + 2, 4.6, br(R['Md']), ha='left', fontsize=8, color=TX)
ax[1].legend(fontsize=8, loc='lower left')
save(fig, 'g_lanca.png')

# 2 — tração no chumbador mais solicitado em função da direção do momento
bolts = [(0.45 * math.cos(math.radians(a)) * (math.sqrt(2) if a % 90 else 1), 0.45 * math.sin(math.radians(a)) * (math.sqrt(2) if a % 90 else 1)) for a in range(0, 360, 45)]
S = sum(x * x for x, y in bolts) * 2 / 2
S = sum(x * x for x, y in bolts)
th = list(range(0, 361, 2))
def Tmax(M, N): return [max((M * (x * math.cos(math.radians(t)) + y * math.sin(math.radians(t))) / S - N / 8) for x, y in bolts) for t in th]
fig, ax = plt.subplots(figsize=(7.2, 2.6))
ax.plot(th, Tmax(R['Mk_s'] * g, R['Nk'] * g), color=C1, label='Estático')
ax.plot(th, Tmax(R['Md'], R['N']), color=C2, label='ELU (γf = 1,4)')
ax.axhline(27.94, color=T2, ls='--', lw=1.2); ax.text(362, 27.94, ' fabricante 27,9 kN', va='center', fontsize=8, color=T2)
ax.axhline(R['FtRd'], color=T2, ls=':', lw=1.2); ax.text(362, R['FtRd'], ' Ft,Rd %s kN' % br(R['FtRd'], 0), va='center', fontsize=8, color=T2)
ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 45)); ax.set_ylim(0, 170)
ax.set_xlabel('Direção do momento em relação ao eixo da placa (°)'); ax.set_ylabel('T máx. no chumbador (kN)')
ax.legend(fontsize=8, loc='center left', bbox_to_anchor=(0.0, 0.62))
save(fig, 'g_chumb.png')

# 3 — diagramas ao longo da profundidade (bloco + fuste)
z = R['zz']
fig, ax = plt.subplots(1, 3, figsize=(7.2, 3.6), sharey=True)
for a in ax:
    a.axhspan(0, 1.2, color='#f3f3f3', zorder=0); a.axhline(R['z0'], color=T2, lw=.8, ls='--'); a.axvline(0, color='#999', lw=.8)
ax[0].plot(R['pp'], z, color=C1, label='Serviço'); ax[0].plot([1.4 * v for v in R['pp']], z, color=C2, label='ELU')
ax[0].set_xlabel('Reação do solo p (kN/m)'); ax[0].set_ylabel('Profundidade (m)')
ax[0].text(ax[0].get_xlim()[0] * .95, 0.6, 'BLOCO', fontsize=7.5, color=T2); ax[0].text(ax[0].get_xlim()[0] * .95, R['z0'] - .08, 'z0 = %s m' % br(R['z0'], 2), fontsize=7.5, color=T2)
ax[1].plot(R['VV'], z, color=C1); ax[1].plot([1.4 * v for v in R['VV']], z, color=C2); ax[1].set_xlabel('Cortante V (kN)')
ax[2].plot(R['MM'], z, color=C1); ax[2].plot([1.4 * v for v in R['MM']], z, color=C2); ax[2].set_xlabel('Momento M (kN·m)')
ax[2].plot([R['MRd'], R['MRd']], [1.2, 3.2], color=T2, ls=':', lw=1.4); ax[2].text(R['MRd'] - 3, 3.12, 'MRd fuste\n%s' % br(R['MRd'], 0), ha='right', fontsize=7.5, color=T2)
ax[0].invert_yaxis(); h_, l_ = ax[0].get_legend_handles_labels(); ax[2].legend(h_, l_, fontsize=8, loc='center right')
for a, t in zip(ax, ('a) Reação do solo', 'b) Cortante', 'c) Momento fletor')): a.set_title(t, fontsize=9, color=TX, loc='left')
save(fig, 'g_solo.png')

# 4 — fator de segurança ao tombamento x profundidade
dep = R['dep']; Ls = [d[0] for d in dep]
fig, ax = plt.subplots(figsize=(7.2, 2.7))
ax.plot(Ls, [d[2] for d in dep], color=C1, marker='o', ms=3, label='Broms (3·Kp, efeito 3D)')
ax.plot(Ls, [d[1] for d in dep], color=C2, marker='o', ms=3, label='Rankine 2D, Kp − Ka (limite inferior)')
ax.axhline(2.0, color=T2, ls='--', lw=1); ax.text(2.0, 2.12, 'FS mín. 2,0 (Broms)', fontsize=7.5, color=T2)
ax.axhline(1.5, color=T2, ls=':', lw=1); ax.text(2.0, 1.12, 'FS mín. 1,5 (limite inferior)', fontsize=7.5, color=T2)
ax.axvline(3.2, color=TX, lw=1); ax.text(3.22, 7.6, 'adotado\nL = 3,20 m', fontsize=8, color=TX, va='top')
ax.set_xlabel('Profundidade total L = bloco + fuste (m)'); ax.set_ylabel('FS ao tombamento'); ax.set_ylim(0, 8.8)
ax.legend(fontsize=8, loc='upper left')
save(fig, 'g_fs.png')

# 5 — peso de aço por posição
pos = [('N1 · T1 · 10Ø12,5', 33.5 * .963), ('N2 · T1 · 15Ø6,3', 37.5 * .245), ('N5 · T1 · 2Ø10', 4.70 * .617),
       ('N3 · B1 · 16Ø10', 72.96 * .617), ('N4 · B1 · 7Ø8', 31.92 * .395)]
fig, ax = plt.subplots(figsize=(7.2, 2.4))
ys = list(range(len(pos)))[::-1]
for y, (n, kg) in zip(ys, pos):
    ax.barh(y, kg, height=.55, color=C1 if 'T1' in n else C2)
    ax.text(kg + .6, y, '%s kg' % br(kg), va='center', fontsize=8, color=TX)
ax.set_yticks(ys); ax.set_yticklabels([p[0] for p in pos]); ax.set_xlabel('Peso sem perdas (kg)'); ax.grid(axis='y', visible=False)
ax.set_xlim(0, 55)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=C1, label='Tubulão T1'), Patch(color=C2, label='Bloco B1')], fontsize=8, loc='lower right')
save(fig, 'g_aco.png')
print('ok')
