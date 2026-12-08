import math, sys, ezdxf
from ezdxf.enums import TextEntityAlignment as TA

# ---------------- geometria (cm, origem no centro C) ----------------
RI, RE, RA = 120.0, 140.0, 130.0          # raio interno, externo, eixo
LEG_L, LEG_R = 62.0, 57.0                  # pernas retas (face V122a / face P27)
ARC = math.pi * RA                         # 408,4 no eixo
S_A0, S_A1 = LEG_L, LEG_L + ARC            # inicio/fim do arco (s no eixo)
S_P27 = S_A1 + LEG_R                       # face do P27 (527,4)
COB, ST = 2.0, 0.63                        # cobrimento, estribo

def pt(r, s):
    if s <= S_A0: return (-r, LEG_L - s)
    if s >= S_A1: return (r, s - S_A1)
    t = math.pi + (s - S_A0) / RA
    return (r * math.cos(t), r * math.sin(t))

def bar_parts(r, s1, s2):
    """primitivas (L/A) de uma barra no raio r entre secoes s1,s2 do eixo"""
    out = []
    a, b = s1, min(s2, S_A0)
    if b > a: out.append(('L', pt(r, a), pt(r, b)))
    a, b = max(s1, S_A0), min(s2, S_A1)
    if b > a:
        t0 = 180 + math.degrees((a - S_A0) / RA); t1 = 180 + math.degrees((b - S_A0) / RA)
        out.append(('A', (0, 0), r, t0, t1))
    a, b = max(s1, S_A1), s2
    if b > a: out.append(('L', pt(r, a), pt(r, b)))
    return out

def true_len(r, s1, s2):
    reto = max(0, min(s2, S_A0) - s1) + max(0, s2 - max(s1, S_A1))
    arco = max(0, min(s2, S_A1) - max(s1, S_A0)) / RA
    return reto, arco * r, math.degrees(arco)

def ceil5(v): return int(math.ceil(v / 5.0 - 1e-9) * 5)

# barras (quantidades/bitolas do calculo original; extremidades nas mesmas secoes)
off = lambda d: COB + ST + d / 2
def rr(face, d):  # raio da barra conforme face
    return {'E': RE - off(d), 'I': RI + off(d), 'C': RA}[face]
d16 = 1.6; o1 = RE - off(d16); o4 = RI + off(d16); sp = (o1 - o4) / 3
BARS = [  # pos, n, diam, face, raios, s1, s2, gancho, camada
    ('N1E', 2, 16, 'EXTERNA', [o1, o1 - sp], -17.5, 284.5, 43, 'sup'),
    ('N1I', 2, 16, 'INTERNA', [o4 + sp, o4], -17.5, 284.5, 43, 'sup'),
    ('N2E', 1, 10, 'EXTERNA', [rr('E', 1.0)], 248.0, 570.0, 38, 'sup'),
    ('N2I', 1, 10, 'INTERNA', [rr('I', 1.0)], 248.0, 570.0, 38, 'sup'),
    ('N3E', 1, 10, 'EXTERNA', [rr('E', 1.0)], -18.0, 572.0, 15, 'inf'),
    ('N3C', 1, 10, 'CENTRAL', [RA], -18.0, 572.0, 15, 'inf'),
    ('N3I', 1, 10, 'INTERNA', [rr('I', 1.0)], -18.0, 572.0, 15, 'inf'),
    ('N5E', 3, 6.3, 'EXTERNA', [rr('E', .63)], -17.0, 571.0, 0, 'lat'),
    ('N5I', 3, 6.3, 'INTERNA', [rr('I', .63)], -17.0, 571.0, 0, 'lat'),
]
def _ext(b):
    reto, arco, ang = true_len(max(b[4]), b[5], b[6])
    return b + (reto, arco, ang, ceil5(reto + arco + b[7]))
BARS = [_ext(b) for b in BARS]
N_EST, EST_C = 60, 156
EST_S = [4 + i * (S_P27 - 8) / (N_EST - 1) for i in range(N_EST)]
KGM = {6.3: .245, 10: .617, 16: 1.578}

# ---------------- desenho (mm de folha, y para cima) ----------------
W, H = 841.0, 594.0
P = []  # primitivas
def L(p, q, ly='FORMA', w=.25, dash=False): P.append(('L', p, q, ly, w, dash))
def PL(pts, ly='FORMA', w=.25, closed=False, dash=False): P.append(('PL', pts, ly, w, closed, dash))
def A(c, r, a0, a1, ly='FORMA', w=.25, dash=False): P.append(('A', c, r, a0, a1, ly, w, dash))
def CI(c, r, ly='ARMACAO', fill=True, w=.18): P.append(('C', c, r, ly, fill, w))
def FILL(pts, ly='HACHURA', g=.85): P.append(('F', pts, ly, g))

import re as _re
_ACC = {'LOCACAO':'LOCAÇÃO','ELEVACAO':'ELEVAÇÃO','ARMACAO':'ARMAÇÃO','INICIO':'INÍCIO','Inicio':'Início','inicio':'início',
 'ACO':'AÇO','CONTEUDO':'CONTEÚDO','RESPONSAVEL':'RESPONSÁVEL','TECNICO':'TÉCNICO','OBSERVACAO':'OBSERVAÇÃO','TORCAO':'TORÇÃO',
 'VAO':'VÃO','SO':'SÓ','ANGULO':'ÂNGULO','Angulo':'Ângulo','comeca':'começa','posicao':'posição','posicoes':'posições',
 'calculo':'cálculo','sao':'são','Nao':'Não','nao':'não','NAO':'NÃO','mao':'mão','elevacao':'elevação','Espacamento':'Espaçamento',
 'espacadores':'espaçadores','especificacoes':'especificações','Tracar':'Traçar','tracar':'traçar','pre-curvado':'pré-curvado',
 'distancia':'distância','proprio':'próprio','LOCACAO:':'LOCAÇÃO:','ganch.':'gancho','eixo':'eixo'}
def _acc(s): return _re.sub(r'[A-Za-z\-]+', lambda m: _ACC.get(m.group(0), m.group(0)), s)

def T(p, s, h=2.5, ly='TEXTO', al='L', rot=0, bold=False, mid=False): P.append(('T', p, _acc(s), h, ly, al, rot, bold, mid))

class V:
    def __init__(s, ox, oy, sc): s.ox, s.oy, s.k = ox, oy, 10.0 / sc
    def __call__(s, p): return (s.ox + s.k * p[0], s.oy + s.k * p[1])
def draw_parts(v, parts, ly, w, dash=False):
    for pr in parts:
        if pr[0] == 'L': L(v(pr[1]), v(pr[2]), ly, w, dash)
        else: A(v(pr[1]), pr[2] * v.k, pr[3], pr[4], ly, w, dash)

def dim(p1, p2, offs, txt, h=2.2, ly='COTAS'):
    ux, uy = p2[0] - p1[0], p2[1] - p1[1]; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l
    nx, ny = -uy, ux
    a = (p1[0] + nx * offs, p1[1] + ny * offs); b = (p2[0] + nx * offs, p2[1] + ny * offs)
    sg = 1 if offs >= 0 else -1
    for p, q in ((p1, a), (p2, b)):
        L((p[0] + nx * sg * 1, p[1] + ny * sg * 1), (q[0] + nx * sg * 1.5, q[1] + ny * sg * 1.5), ly, .13)
    L(a, b, ly, .13)
    for q in (a, b):
        L((q[0] - (ux + nx) * .9, q[1] - (uy + ny) * .9), (q[0] + (ux + nx) * .9, q[1] + (uy + ny) * .9), ly, .25)
    ang = math.degrees(math.atan2(uy, ux))
    if ang > 90.1 or ang < -89.9: ang += 180
    m = ((a[0] + b[0]) / 2 + nx * 1.0 * (1 if ny >= 0 or abs(ny) < 1e-9 else -1), (a[1] + b[1]) / 2 + ny * 1.0)
    T(((a[0] + b[0]) / 2 - math.sin(math.radians(ang)) * 1.0, (a[1] + b[1]) / 2 + math.cos(math.radians(ang)) * 1.0), txt, h, 'COTAS', 'C', ang)

def title(p, s, sub=None, w=None):
    T(p, s, 4.5, 'TITULO', 'C', bold=True)
    tw = w or len(s) * 3.2
    L((p[0] - tw / 2, p[1] - 1.8), (p[0] + tw / 2, p[1] - 1.8), 'TITULO', .5)
    if sub: T((p[0], p[1] - 6.5), sub, 2.6, 'TITULO', 'C')

def brk(p, q, ly='FORMA'):
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; ux, uy = q[0] - p[0], q[1] - p[1]; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l
    nx, ny = -uy, ux
    pts = [(p[0] - ux * 2, p[1] - uy * 2), (mx - ux * 1.5, my - uy * 1.5), (mx - ux * .5 + nx * 2, my - uy * .5 + ny * 2),
           (mx + ux * .5 - nx * 2, my + uy * .5 - ny * 2), (mx + ux * 1.5, my + uy * 1.5), (q[0] + ux * 2, q[1] + uy * 2)]
    PL(pts, ly, .18)

def beam_plan(v, labels=True, light=False):
    w = .18 if light else .35
    for r in (RI, RE): draw_parts(v, bar_parts(r, 0, S_P27), 'FORMA', w)
    L(v((-RE, LEG_L)), v((-RI, LEG_L)), 'FORMA', .18)
    # V122a (apoio esquerdo) e viga acima, com cortes
    PL([v((-RE - 90, LEG_L)), v((-RE, LEG_L))], 'FORMA', w); PL([v((-RE - 90, LEG_L + 20)), v((-RE, LEG_L + 20))], 'FORMA', w)
    PL([v((-RI, LEG_L)), v((-RI, LEG_L + 20))], 'FORMA', .18, dash=True)
    PL([v((-RE, LEG_L + 20)), v((-RE, LEG_L + 45))], 'FORMA', w); PL([v((-RI, LEG_L + 20)), v((-RI, LEG_L + 45))], 'FORMA', w)
    brk(v((-RE - 90, LEG_L - 3)), v((-RE - 90, LEG_L + 23))); brk(v((-RE - 3, LEG_L + 45)), v((-RI + 3, LEG_L + 45)))
    # P27
    p27 = [v((RI, LEG_R)), v((RE, LEG_R)), v((RE, LEG_R + 60)), v((RI, LEG_R + 60))]
    FILL(p27, 'HACHURA', .55); PL(p27, 'FORMA', .5, True)
    L(v((RE, LEG_R + 24)), v((RE + 30, LEG_R + 24)), 'FORMA', w); L(v((RE, LEG_R + 36)), v((RE + 30, LEG_R + 36)), 'FORMA', w)
    brk(v((RE + 30, LEG_R + 21)), v((RE + 30, LEG_R + 39)))
    L(v((RI, LEG_R + 60)), v((RI, LEG_R + 80)), 'FORMA', w); L(v((RE, LEG_R + 60)), v((RE, LEG_R + 80)), 'FORMA', w)
    brk(v((RI - 3, LEG_R + 80)), v((RE + 3, LEG_R + 80)))
    if labels:
        T(v((-RE - 55, LEG_L + 10)), 'V122a', 2.8, 'TEXTO', 'C', mid=True)
        T(v((RE + 4, LEG_R + 50)), 'P27 (20x60)', 2.5, 'TEXTO', 'L', mid=True)
        T(v((RE + 48, LEG_R + 22)), 'V112a', 2.2, 'TEXTO', 'L', mid=True)

# ======================= MOLDURA =======================
PL([(0, 0), (W, 0), (W, H), (0, H)], 'MOLDURA', .18, True)
PL([(25, 10), (831, 10), (831, 584), (25, 584)], 'MOLDURA', .7, True)

# ======================= 1) PLANTA DE FORMA / LOCACAO 1:20 =======================
vf = V(152, 488, 20)
beam_plan(vf)
# eixo e centro
draw_parts(vf, bar_parts(RA, 0, S_P27), 'EIXO', .13, dash=True)
c = vf((0, 0))
L((c[0] - 4, c[1]), (c[0] + 4, c[1]), 'EIXO', .25); L((c[0], c[1] - 4), (c[0], c[1] + 4), 'EIXO', .25)
CI(c, .8, 'EIXO', False, .25)
T((c[0] + 1.5, c[1] + 2.2), 'C', 3.5, 'TEXTO', 'L', bold=True)
L(vf((-RE, 0)), vf((RE, 0)), 'EIXO', .13, dash=True)
T(vf((-RI + 4, -4)), 'LINHA DE INICIO DAS CURVAS', 1.9, 'TEXTO', 'L', mid=True)
# raios
for r, ang, lab in ((RI, 235, 'R=120 (FACE INTERNA)'), (RE, 300, 'R=140 (FACE EXTERNA)'), (RA, 270, 'R=130 (EIXO)')):
    q = vf((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))))
    L(c, q, 'COTAS', .18)
    L(q, (q[0] - .9 * math.cos(math.radians(ang - 20)) * 2.2, q[1] - .9 * math.sin(math.radians(ang - 20)) * 2.2), 'COTAS', .18)
    L(q, (q[0] - .9 * math.cos(math.radians(ang + 20)) * 2.2, q[1] - .9 * math.sin(math.radians(ang + 20)) * 2.2), 'COTAS', .18)
    m = ((c[0] + q[0]) / 2, (c[1] + q[1]) / 2); rot = ang - 180 if ang < 270 else ang - 360
    if ang == 270: T((m[0] - 1.5, m[1] - 8), lab, 2.2, 'COTAS', 'C', 90)
    else: T((m[0] + (1.2 if ang > 270 else -1.2), m[1] + 1.5), lab, 2.2, 'COTAS', 'C', rot)
# marcacao a cada 30 graus (pontos da tabela)
for i in range(0, 7):
    t = math.radians(180 + 30 * i)
    for r in (RI, RE):
        q = vf((r * math.cos(t), r * math.sin(t))); CI(q, .55, 'COTAS', True)
    q = vf(((RE + 9) * math.cos(t), (RE + 9) * math.sin(t))); T(q, 'P%d' % i, 2.2, 'COTAS', 'C', mid=True)
# cotas
dim(vf((-RE, 0)), vf((-RI, 0)), -8, '20')
dim(vf((-RI, LEG_L)), vf((-RI, 0)), 22, '62') if False else None
dim(vf((-RE, 0)), vf((-RE, LEG_L)), 8, '62')
dim(vf((RE, LEG_R)), vf((RE, 0)), 8, '57')
dim(vf((-RI, -RE - 6)), vf((RI, -RE - 6)), -4, '240 (VAO INTERNO)')
dim(vf((-RE, -RE - 18)), vf((RE, -RE - 18)), -4, '280 (EXTERNO)')
dim(vf((-RI, 0)), vf((0, 0)), 5, '120')
T(vf((0, -55)), 'VAZIO DA ESCADA', 2.6, 'TEXTO', 'C', mid=True)
T(vf((-25, 30)), 'V123a 20/50', 3.2, 'TEXTO', 'C', bold=True)
title((152, 572), 'PLANTA DE FORMA E LOCACAO DA V123', 'ESCALA 1:20 · REPETE A PLANTA DE FORMA, SO A V123', 112)

# tabela de locacao
tx, ty = 262, 566
T((tx + 52, ty + 8), 'TABELA DE LOCACAO (ORIGEM NO CENTRO C)', 2.8, 'TEXTO', 'C', bold=True)
cols = [0, 13, 27, 47, 67, 87, 104]
hdr = ['PONTO', 'ANGULO', 'FACE INT. X', 'FACE INT. Y', 'FACE EXT. X', 'FACE EXT. Y']
rows = []
for i in range(7):
    a = 30 * i; t = math.radians(180 + a)
    rows.append(['P%d' % i, '%d°' % a, '%.1f' % (RI * math.cos(t)), '%.1f' % (RI * math.sin(t)), '%.1f' % (RE * math.cos(t)), '%.1f' % (RE * math.sin(t))])
rh = 6.0
nrow = len(rows) + 1
for j in range(nrow + 1): L((tx + cols[0], ty - j * rh), (tx + cols[-1], ty - j * rh), 'TABELA', .35 if j in (0, 1, nrow) else .13)
for x in cols: L((tx + x, ty), (tx + x, ty - nrow * rh), 'TABELA', .35 if x in (cols[0], cols[-1]) else .13)
for k, h in enumerate(hdr): T((tx + (cols[k] + cols[k + 1]) / 2, ty - rh / 2), h, 1.9, 'TEXTO', 'C', mid=True, bold=True)
for j, r in enumerate(rows):
    for k, val in enumerate(r): T((tx + (cols[k] + cols[k + 1]) / 2, ty - (j + 1.5) * rh), val.replace('.', ','), 2.2, 'TEXTO', 'C', mid=True)
yy = ty - nrow * rh - 6
for s in ['Medidas em cm. X para a direita, Y para cima (sentido',
          'das pernas). Angulo medido a partir da perna esquerda.',
          'Arco entre pontos (30°): face int. 62,8 · face ext. 73,3',
          'Na obra: cravar prego no centro C e tracar as faces',
          'com linha/trena: R=120 (interna) e R=140 (externa).',
          'C fica sobre a linha de inicio das curvas, a 62 cm da',
          'face da V122a e a 120 cm da face interna da perna.']:
    T((tx, yy), s, 2.2); yy -= 4.6

# ======================= 2) PLANTAS DE ARMACAO 1:20 =======================
vs = V(487, 488, 20)
beam_plan(vs, labels=True, light=True)
cols_sup = {'N1E': 'ARMACAO', 'N1I': 'ARMACAO', 'N2E': 'ARMACAO2', 'N2I': 'ARMACAO2'}
for b in BARS:
    if b[8] != 'sup': continue
    for r in b[4]: draw_parts(vs, bar_parts(r, b[5], b[6]), cols_sup[b[0]], .45)
# fim das barras: linha radial + texto
def radial_mark(v, s, txt, side=1):
    p, q = v(pt(RI - 6, s)), v(pt(RE + 6, s)); L(p, q, 'COTAS', .25, dash=False)
    T((q[0] + 1, q[1] - 1), txt, 2.1, 'COTAS', 'L', mid=True)
ang1 = math.degrees((284.5 - S_A0) / RA)
radial_mark(vs, 284.5, 'FIM N1 (ganch. 43 p/ baixo)')
L(vs(pt(RI - 6, 248)), vs(pt(RE + 6, 248)), 'COTAS', .25)
q = vs(pt(RE + 6, 248)); T((q[0] - 1, q[1] - 2.5), 'INICIO N2', 2.1, 'COTAS', 'R', mid=True)
T(vs((-RE - 60, LEG_L - 14)), '4 N1 Ø16', 2.6, 'ARMACAO', 'C', bold=True)
T(vs((-RE - 60, LEG_L - 19)), '(N1E + N1I)', 2.2, 'ARMACAO', 'C')
L(vs((-RE - 40, LEG_L - 15)), vs((-RI - 4, LEG_L - 25)), 'COTAS', .18)
T(vs((RE + 12, -5)), '2 N2 Ø10', 2.6, 'ARMACAO2', 'L', bold=True)
T(vs((RE + 12, -10)), '(N2E + N2I)', 2.2, 'ARMACAO2', 'L')
d1 = RE * math.radians(ang1); d2 = RE * (248 - S_A0) / RA
T(vs((0, -RE - 27)), 'N1 termina a %d cm do inicio da curva (medido na face externa)' % round(d1), 2.2, 'COTAS', 'C')
T(vs((0, -RE - 32)), 'N2 comeca a %d cm do inicio da curva (medido na face externa)' % round(d2), 2.2, 'COTAS', 'C')
T(vs((0, -55)), 'VAZIO', 2.4, 'TEXTO', 'C', mid=True)
title((487, 572), 'ARMADURA SUPERIOR (PLANTA)', 'ESCALA 1:20', 92)

vi = V(712, 488, 20)
beam_plan(vi, labels=False, light=True)
for b in BARS:
    if b[8] == 'inf':
        for r in b[4]: draw_parts(vi, bar_parts(r, b[5], b[6]), 'ARMACAO', .45)
for s in EST_S:
    L(vi(pt(RI + 2, s)), vi(pt(RE - 2, s)), 'ESTRIBO', .2)
T(vi((-RE - 52, LEG_L - 12)), '3 N3 Ø10', 2.6, 'ARMACAO', 'C', bold=True)
T(vi((-RE - 52, LEG_L - 17)), '(N3E+N3C+N3I)', 2.2, 'ARMACAO', 'C')
L(vi((-RE - 34, LEG_L - 13)), vi((-RI - 4, LEG_L - 20)), 'COTAS', .18)
T(vi((0, -RE - 13)), '60 N4 Ø6,3 c/9 RADIAIS (medido no eixo)', 2.5, 'ESTRIBO', 'C', bold=True)
T(vi((0, -RE - 18.5)), 'face externa c/9,7 · face interna c/8,3', 2.2, 'ESTRIBO', 'C')
T(vi((0, -55)), 'VAZIO', 2.4, 'TEXTO', 'C', mid=True)
q1 = vi(pt(RE, S_A0 + 150)); T((q1[0] - 3, q1[1] - 4), 'estribos apontam', 2.0, 'COTAS', 'R'); T((q1[0] - 3, q1[1] - 7), 'para o centro C', 2.0, 'COTAS', 'R')
c2 = vi((0, 0)); L((c2[0] - 3, c2[1]), (c2[0] + 3, c2[1]), 'EIXO', .25); L((c2[0], c2[1] - 3), (c2[0], c2[1] + 3), 'EIXO', .25)
T((c2[0] + 1.2, c2[1] + 1.8), 'C', 3, 'TEXTO', 'L', bold=True)
for s in EST_S[::6]:
    L(c2, vi(pt(RI + 2, s)), 'EIXO', .1, dash=True) if S_A0 < s < S_A1 else None
title((712, 572), 'ARMADURA INFERIOR E ESTRIBOS (PLANTA)', 'ESCALA 1:20 · COSTELAS N5 NA ELEVACAO/CORTES', 120)

# ======================= 3) ELEVACAO DESENVOLVIDA 1:20 =======================
ve = V(66, 336, 20)
E = lambda s, z: ve((s, z))
# viga
L(E(0, 50), E(S_P27, 50), 'FORMA', .5); L(E(0, 0), E(S_P27, 0), 'FORMA', .5)
FILL([E(S_A0, 0), E(S_A1, 0), E(S_A1, 50), E(S_A0, 50)], 'HACHURA', .93)
# V122a em corte
v1 = [E(-20, 0), E(0, 0), E(0, 50), E(-20, 50)]; FILL(v1, 'HACHURA', .55); PL(v1, 'FORMA', .5, True)
T(E(-10, 58), 'V122a', 2.4, 'TEXTO', 'C')
# P27
for x in (S_P27, S_P27 + 60): L(E(x, -18), E(x, 68), 'FORMA', .5)
brk(E(S_P27 - 3, 68), E(S_P27 + 63, 68)); brk(E(S_P27 - 3, -18), E(S_P27 + 63, -18))
T(E(S_P27 + 30, 25), 'P27', 2.8, 'TEXTO', 'C', 90, mid=True)
for s in (S_A0, S_A1): L(E(s, -10), E(s, 64), 'EIXO', .25, dash=True)
T(E(S_A0, 66), 'INICIO DA CURVA', 2.2, 'COTAS', 'C'); T(E(S_A1, 66), 'FIM DA CURVA', 2.2, 'COTAS', 'C')
T(E((S_A0 + S_A1) / 2, 57), 'TRECHO CURVO: 408 cm NO EIXO (R=130) · 440 na face ext. · 377 na face int.', 2.4, 'TEXTO', 'C', bold=True)
# barras na elevacao
for b in BARS:
    z = {'sup': 50 - COB - ST - b[2] / 20, 'inf': COB + ST + b[2] / 20}.get(b[8])
    if b[8] == 'lat':
        for z in (14, 25, 36): L(E(b[5], z), E(b[6], z), 'ARMACAO', .25)
        continue
    L(E(b[5], z), E(b[6], z), 'ARMACAO', .45)
for s in EST_S: L(E(s, COB), E(s, 50 - COB), 'ESTRIBO', .13)
dim(E(0, 0), E(S_A0, 0), -6, '62'); dim(E(S_A0, 0), E(S_A1, 0), -6, '408 (no eixo)'); dim(E(S_A1, 0), E(S_P27, 0), -6, '57')
dim(E(S_P27, 0), E(S_P27 + 60, 0), -6, '60'); dim(E(-20, 0), E(0, 0), -6, '20')
dim(E(S_P27 + 60, 0), E(S_P27 + 60, 50), -10, '50')
T(E(180, 30), '60 N4 c/9 (no eixo)', 2.3, 'ESTRIBO', 'C', bold=True)
title((222, 392), 'ELEVACAO DESENVOLVIDA (RETIFICADA) DA V123 20/50', 'ESCALA 1:20 · COMPRIMENTOS MEDIDOS NO EIXO DA VIGA · VER CORTES A E B', 160)
# cortes indicados
for s, lb in ((25, 'B'), (300, 'A')):
    L(E(s, -14), E(s, 64), 'COTAS', .35, dash=True)
    T(E(s + 3, -16), lb, 3.2, 'COTAS', 'L', bold=True); T(E(s + 3, 68), lb, 3.2, 'COTAS', 'L', bold=True)

# barras desenvolvidas (uma linha por posicao)
yb = 316
for b in BARS:
    pos, n, d, face, rs, s1, s2, hk, lay, reto, arco, ang, C = b
    y = yb
    x1, x2 = E(s1, 0)[0], E(s2, 0)[0]
    col = 'ARMACAO'
    L((x1, y), (x2, y), col, .45)
    if hk:
        if lay == 'sup': L((x1, y), (x1, y - 4), col, .45); T((x1 - 1, y - 3), str(hk), 1.9, 'COTAS', 'R', mid=True)
        if lay == 'sup' and pos.startswith('N2'): pass
        if lay == 'inf': L((x1, y), (x1, y + 4), col, .45); T((x1 - 1, y + 2.5), str(hk), 1.9, 'COTAS', 'R', mid=True)
    # marcas de inicio/fim do arco
    a0, a1 = max(s1, S_A0), min(s2, S_A1)
    for s in (a0, a1):
        xs = E(s, 0)[0]; L((xs, y - 1.2), (xs, y + 1.2), 'COTAS', .25)
    r = max(rs)
    segs = []
    if S_A0 > s1: segs.append((s1, a0, '%d' % round(S_A0 - s1)))
    segs.append((a0, a1, 'arco %d (R=%d)' % (round(arco), round(r))))
    if s2 > S_A1: segs.append((a1, s2, '%d' % round(s2 - S_A1)))
    for sa, sb, tt in segs: T(((E(sa, 0)[0] + E(sb, 0)[0]) / 2, y + 1.1), tt, 1.9, 'COTAS', 'C')
    T((x2 + 3, y), '%d %s Ø%s C=%d' % (n, pos, ('%g' % d).replace('.', ','), C), 2.5, 'ARMACAO', 'L', mid=True, bold=True)
    T((x2 + 3, y + 3.6), 'face %s' % face.lower(), 1.9, 'TEXTO', 'L', mid=True)
    yb -= 10.4

# ======================= 4) CORTES 1:5 =======================
def corte(ox, oy, lab, top):
    v = V(ox, oy, 5)
    sec = [v((0, 0)), v((20, 0)), v((20, 50)), v((0, 50))]
    PL(sec, 'FORMA', .5, True)
    PL([v((COB, COB)), v((20 - COB, COB)), v((20 - COB, 50 - COB)), v((COB, 50 - COB))], 'ESTRIBO', .35, True)
    L(v((20 - COB, 50 - COB)), v((20 - COB - 4, 50 - COB - 4)), 'ESTRIBO', .35); L(v((20 - COB - 3.4, 50 - COB)), v((20 - COB - 7.4, 50 - COB - 4)), 'ESTRIBO', .35)
    o = COB + ST
    # x=0 face interna, x=20 face externa
    for x in (o + .5, 10, 20 - o - .5): CI(v((x, o + .5)), .5 * v.k, 'ARMACAO')
    for z in (14, 25, 36):
        for x in (o + .315, 20 - o - .315): CI(v((x, z)), .315 * v.k, 'ARMACAO')
    if top == 16:
        xs = [o + .8 + i * (20 - 2 * o - 1.6) / 3 for i in range(4)]
        for x in xs: CI(v((x, 50 - o - .8)), .8 * v.k, 'ARMACAO')
    else:
        for x in (o + .5, 20 - o - .5): CI(v((x, 50 - o - .5)), .5 * v.k, 'ARMACAO')
    T(v((10, 58)), lab, 4, 'TITULO', 'C', bold=True)
    T(v((10, 54)), 'ESC. 1:5', 2.2, 'TITULO', 'C')
    T(v((-7.5, 25)), 'FACE INTERNA (lado do vazio / centro C)', 2.1, 'TEXTO', 'C', 90)
    T(v((23.5, 25)), 'FACE EXTERNA', 2.1, 'TEXTO', 'C', 90)
    lx = v((20, 0))[0] + 11
    if top == 16: T((lx, v((0, 47))[1]), '2 N1E + 2 N1I Ø16', 2.2, 'ARMACAO', 'L', mid=True)
    else: T((lx, v((0, 47))[1]), 'N2E / N2I Ø10', 2.2, 'ARMACAO', 'L', mid=True)
    T((lx, v((0, 25))[1]), 'N5E / N5I', 2.2, 'ARMACAO', 'L', mid=True)
    T((lx, v((0, 21))[1]), '3+3 Ø6,3 (costela)', 2.0, 'ARMACAO', 'L', mid=True)
    T((lx, v((0, 4))[1]), 'N3I · N3C · N3E', 2.2, 'ARMACAO', 'L', mid=True)
    T((lx, v((0, 0.5))[1]), '3 Ø10', 2.0, 'ARMACAO', 'L', mid=True)
    T((lx, v((0, 34))[1]), 'N4 Ø6,3 c/9', 2.2, 'ESTRIBO', 'L', mid=True)
    dim(v((0, 0)), v((20, 0)), -5, '20'); dim(v((0, 50)), v((0, 0)), -6, '50') if False else dim(v((0, 0)), v((0, 50)), 3.5, '50')
corte(420, 232, 'CORTE A', 10)
corte(517, 232, 'CORTE B', 16)

# estribo
ve2 = V(603, 248, 5)
sx = [ve2((0, 0)), ve2((16, 0)), ve2((16, 46)), ve2((0, 46))]
PL(sx, 'ESTRIBO', .5, True)
L(ve2((16, 46)), ve2((12, 42)), 'ESTRIBO', .5); L(ve2((16 - 0.0, 46)), ve2((16, 46)), 'ESTRIBO', .5)
L(ve2((13, 46)), ve2((9, 42)), 'ESTRIBO', .5)
dim(ve2((0, 0)), ve2((16, 0)), -5, '16'); dim(ve2((16, 0)), ve2((16, 46)), -5, '46')
T(ve2((8, 58)), 'ESTRIBO N4', 4, 'TITULO', 'C', bold=True); T(ve2((8, 54)), 'ESC. 1:5', 2.2, 'TITULO', 'C')
T(ve2((8, -12)), '60 N4 Ø6,3 C=156', 2.5, 'ESTRIBO', 'C', bold=True)
T(ve2((8, -16)), 'FECHADO · GANCHOS 135° (TORCAO)', 2.0, 'ESTRIBO', 'C')
T(ve2((8, -19.5)), 'alternar a posicao dos ganchos', 2.0, 'ESTRIBO', 'C')

# ======================= 5) PERSPECTIVA =======================
phi, alp = math.radians(-18), math.radians(32)
iox, ioy, ik = 738, 318, 0.5
def iso(x, y, z):
    xr = x * math.cos(phi) - y * math.sin(phi); yr = x * math.sin(phi) + y * math.cos(phi)
    return (iox + ik * xr, ioy + ik * (yr * math.sin(alp) + z * math.cos(alp)))
def iso_path(r, s1, s2, z, step=6):
    n = max(2, int((s2 - s1) / step)); return [iso(*pt(r, s1 + (s2 - s1) * i / n), z) for i in range(n + 1)]
for r, z in ((RI, 50), (RE, 50), (RE, 0), (RI, 0)):
    PL(iso_path(r, 0, S_P27, z), 'PERSP', .25 if (r, z) != (RI, 0) else .13, dash=(r, z) == (RI, 0))
for s in (0, S_P27):
    PL([iso(*pt(RI, s), 0), iso(*pt(RE, s), 0), iso(*pt(RE, s), 50), iso(*pt(RI, s), 50)], 'PERSP', .25, True)
for k, s in enumerate(EST_S):
    if k % 2: continue
    PL([iso(*pt(RI + 2, s), 2), iso(*pt(RE - 2, s), 2), iso(*pt(RE - 2, s), 48), iso(*pt(RI + 2, s), 48)], 'ESTRIBO', .15, True)
for b in BARS:
    z = {'sup': 50 - 3.4, 'inf': 3.3}.get(b[8])
    if b[8] == 'lat':
        for zz in (14, 25, 36): PL(iso_path(b[4][0], max(b[5], 0), min(b[6], S_P27), zz), 'ARMACAO', .2)
        continue
    for r in b[4]: PL(iso_path(r, max(b[5], 0), min(b[6], S_P27), z), 'ARMACAO', .35)
cc = iso(0, 0, 0); L((cc[0] - 2, cc[1]), (cc[0] + 2, cc[1]), 'EIXO', .25); L((cc[0], cc[1] - 2), (cc[0], cc[1] + 2), 'EIXO', .25)
T((cc[0] + 1.5, cc[1] + 1.5), 'C', 2.6, 'TEXTO', 'L', bold=True)
q = iso(*pt(RE, 0), 25); T((q[0] - 3, q[1]), 'V122a', 2.2, 'TEXTO', 'R', mid=True)
q = iso(*pt(RE, S_P27), 25); T((q[0] + 3, q[1]), 'P27', 2.2, 'TEXTO', 'L', mid=True)
title((738, 392), 'PERSPECTIVA DA ARMACAO', 'SEM ESCALA · ESTRIBOS DESENHADOS 1 SIM 1 NAO', 80)

# ======================= 6) QUADRO DE ACO =======================
qx, qy = 32, 192
T((qx + 148, qy + 2), 'QUADRO DE ACO — V123 (CA-50 / CA-60)', 3.4, 'TITULO', 'C', bold=True)
cw = [0, 18, 30, 42, 66, 84, 104, 296]
hd = ['POS.', 'Ø', 'QTD', 'FACE', 'C. UNIT.', 'C. TOTAL', 'FORMA DA BARRA (comprimentos reais da face)']
rows = []
for b in BARS:
    pos, n, d, face, rs, s1, s2, hk, lay, reto, arco, ang, C = b
    r = max(rs); parts = []
    if S_A0 > s1: parts.append('%d reto' % round(S_A0 - s1))
    parts.append('%d em arco R=%d' % (round(arco), round(r)))
    if s2 > S_A1: parts.append('%d reto' % round(s2 - S_A1))
    if hk: parts.append('gancho %d' % hk)
    rows.append([pos, ('%g' % d).replace('.', ','), str(n), face, str(C), ('%.2f' % (n * C / 100)).replace('.', ','), ' + '.join(parts)])
rows.append(['N4', '6,3', str(N_EST), 'RADIAL', str(EST_C), ('%.2f' % (N_EST * EST_C / 100)).replace('.', ','), 'estribo fechado 16x46, ganchos 135° (ver detalhe)'])
rh = 7.2
for j in range(len(rows) + 2): L((qx, qy - 4 - j * rh), (qx + cw[-1], qy - 4 - j * rh), 'TABELA', .35 if j in (0, 1, len(rows) + 1) else .13)
for x in cw: L((qx + x, qy - 4), (qx + x, qy - 4 - (len(rows) + 1) * rh), 'TABELA', .35 if x in (0, cw[-1]) else .13)
for k, h in enumerate(hd): T((qx + (cw[k] + cw[k + 1]) / 2, qy - 4 - rh / 2), h, 2.1, 'TEXTO', 'C', mid=True, bold=True)
for j, r in enumerate(rows):
    for k, val in enumerate(r):
        al = 'L' if k == 6 else 'C'
        xx = qx + cw[k] + 2 if al == 'L' else qx + (cw[k] + cw[k + 1]) / 2
        T((xx, qy - 4 - (j + 1.5) * rh), val, 2.4, 'TEXTO', al, mid=True, bold=(k == 0))
# resumo
tot = {}
for b in BARS: tot[b[2]] = tot.get(b[2], 0) + b[1] * b[12] / 100
tot[6.3] = tot.get(6.3, 0) + N_EST * EST_C / 100
ry = qy - 4 - (len(rows) + 1) * rh - 8
T((qx, ry), 'RESUMO:', 2.6, 'TEXTO', 'L', bold=True)
tx0 = qx + 20; pt_kg = 0
for d in sorted(tot):
    kg = tot[d] * KGM[d] * 1.1; pt_kg += kg
    T((tx0, ry), 'Ø%s: %.1f m · %.1f kg' % (('%g' % d).replace('.', ','), tot[d], kg), 2.4, 'TEXTO', 'L'); tx0 += 62
T((tx0, ry), 'TOTAL c/ 10%%: %.1f kg' % pt_kg, 2.6, 'TEXTO', 'L', bold=True)
T((qx, ry - 6), 'Bitolas e quantidades mantidas do calculo original da V123; comprimentos recalculados para o raio de cada face (E=externa, C=central, I=interna).', 2.1, 'TEXTO', 'L')

# ======================= 7) NOTAS =======================
nx0, ny0 = 342, 196
T((nx0, ny0), 'COMO EXECUTAR A VIGA CURVA', 3.4, 'TITULO', 'L', bold=True)
notes = [
 '1. Medidas em cm. A elevacao desenvolvida e a viga "esticada": os comprimentos dela sao medidos no EIXO (R=130).',
 '2. LOCACAO: marcar o centro C (planta 1:20 e tabela). Tracar as faces com linha a partir de C: R=120 e R=140.',
 '3. FORMA CURVA: laterais em compensado fino (6 a 10 mm) ou sarrafos verticais, travados por gabaritos de',
 '    compensado cortados nos raios 120 e 140. Fundo da forma em gomos. Conferir os pontos P0...P6 da tabela.',
 '4. BARRAS CURVAS: Ø6,3 e Ø10 sao curvados a mao na montagem. Ø16 (N1) deve ser pre-curvado a frio em',
 '    gabarito no raio indicado (cavalete com pinos). Nao aquecer as barras.',
 '5. Cada posicao tem comprimento proprio por face: a barra da face EXTERNA e mais longa que a da INTERNA.',
 '    Identificar os feixes com etiqueta (ex.: N3E, N3C, N3I) para nao trocar na montagem.',
 '6. ESTRIBOS sempre RADIAIS, apontando para o centro C. Espacamento 9 cm medido no eixo = 9,7 cm na face',
 '    externa e 8,3 cm na interna. Marcar as posicoes a giz no fundo da forma antes de montar.',
 '7. Viga curva trabalha a TORCAO: estribos fechados com ganchos a 135° e costelas N5 em todas as faces,',
 '    amarradas em todos os estribos. Ancorar N1, N3 e N5 dentro da V122a e do P27 como indicado.',
 '8. Na curva as barras tracionadas tendem a "puxar" para dentro: amarrar todas as barras em todos os',
 '    estribos e usar espacadores no fundo e nas laterais a cada 50 cm.',
 '9. Fim de N1 e inicio de N2 sao marcados na planta pela distancia medida na face externa da forma.',
 '10. Concreto, cobrimento e demais especificacoes conforme as notas gerais do projeto estrutural.',
]
yy = ny0 - 8
for s in notes: T((nx0, yy), s, 2.25); yy -= 5.3

# ======================= CARIMBO =======================
bx0, by0, bx1, by1 = 656, 10, 831, 100
PL([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], 'CARIMBO', .5, True)
for y in (82, 62, 44, 28): L((bx0, y), (bx1, y), 'CARIMBO', .25)
L((760, 10), (760, 28), 'CARIMBO', .25); L((800, 10), (800, 28), 'CARIMBO', .25)
T((bx0 + 3, 96), 'PROJETO ESTRUTURAL', 2.0); T((bx0 + 3, 88), 'SAINT-ETIENNE', 4.0, bold=True)
T((bx0 + 3, 78), 'CONTEUDO', 2.0)
T((bx0 + 3, 72), 'V123 — VIGA CURVA 20/50: FORMA E LOCACAO, ARMACAO EM', 2.5, bold=True)
T((bx0 + 3, 66.5), 'PLANTA, ELEVACAO DESENVOLVIDA, CORTES E QUADRO DE ACO', 2.5, bold=True)
T((bx0 + 3, 58), 'RESPONSAVEL TECNICO', 2.0)
T((bx0 + 3, 51), 'ADEMILSON FIGUEIREDO GOMES', 3.0, bold=True); T((bx0 + 3, 47), 'CREA-MG 229.868/D', 2.4)
L((bx0 + 100, 48), (bx1 - 5, 48), 'CARIMBO', .18); T(((bx0 + 100 + bx1 - 5) / 2, 45.5), 'assinatura', 1.8, al='C')
T((bx0 + 3, 40), 'OBSERVACAO', 2.0); T((bx0 + 3, 33.5), 'Substitui o detalhe retificado anterior da V123.', 2.3)
T((bx0 + 3, 24), 'ESCALAS', 2.0); T((bx0 + 3, 16), 'INDICADAS · A1', 3.0, bold=True)
T((763, 24), 'DATA', 2.0); T((763, 16), 'DEZ/2026', 3.0, bold=True)
T((803, 24), 'PRANCHA', 2.0); T((815, 14), 'V123', 4.2, al='C', bold=True)

# ---------------- exportacao ----------------
LAYERS = {'FORMA': 7, 'EIXO': 8, 'COTAS': 4, 'TEXTO': 7, 'TITULO': 7, 'ARMACAO': 1, 'ARMACAO2': 6, 'ESTRIBO': 3,
          'HACHURA': 9, 'TABELA': 7, 'CARIMBO': 7, 'MOLDURA': 7, 'PERSP': 8}
SVGC = {'FORMA': '#000', 'EIXO': '#777', 'COTAS': '#0a5a8a', 'TEXTO': '#000', 'TITULO': '#000', 'ARMACAO': '#c00000',
        'ARMACAO2': '#b0007a', 'ESTRIBO': '#007a1f', 'TABELA': '#000', 'CARIMBO': '#000', 'MOLDURA': '#000', 'PERSP': '#888'}

def to_dxf(fn):
    doc = ezdxf.new('R2010', setup=True, units=4); msp = doc.modelspace()
    doc.header['$LTSCALE'] = 1.0
    for n, c in LAYERS.items(): doc.layers.add(n, color=c)
    st = doc.styles.get('Standard'); st.dxf.font = 'arial.ttf'
    for p in P:
        k = p[0]
        if k == 'L':
            e = msp.add_line(p[1], p[2], dxfattribs={'layer': p[3], 'lineweight': int(p[4] * 100)})
            if p[5]: e.dxf.linetype = 'DASHED'; e.dxf.ltscale = 4
        elif k == 'PL':
            e = msp.add_lwpolyline(p[1], close=p[4], dxfattribs={'layer': p[2], 'lineweight': int(p[3] * 100)})
            if p[5]: e.dxf.linetype = 'DASHED'; e.dxf.ltscale = 4
        elif k == 'A':
            e = msp.add_arc(p[1], p[2], p[3], p[4], dxfattribs={'layer': p[5], 'lineweight': int(p[6] * 100)})
            if p[7]: e.dxf.linetype = 'DASHED'; e.dxf.ltscale = 4
        elif k == 'C':
            if p[4]:
                h = msp.add_hatch(color=256, dxfattribs={'layer': p[3]}); h.paths.add_edge_path().add_arc(p[1], p[2], 0, 360)
            msp.add_circle(p[1], p[2], dxfattribs={'layer': p[3], 'lineweight': int(p[5] * 100)})
        elif k == 'F':
            if p[3] < .9:
                h = msp.add_hatch(color=256, dxfattribs={'layer': p[2]}); h.set_pattern_fill('ANSI31', scale=.5); h.paths.add_polyline_path(p[1], is_closed=True)
        elif k == 'T':
            _, pos, s, hh, ly, al, rot, bold, mid = p
            e = msp.add_text(s, height=hh, rotation=rot, dxfattribs={'layer': ly, 'style': 'Standard', 'width': .85})
            a = {('L', False): TA.LEFT, ('C', False): TA.CENTER, ('R', False): TA.RIGHT,
                 ('L', True): TA.MIDDLE_LEFT, ('C', True): TA.MIDDLE_CENTER, ('R', True): TA.MIDDLE_RIGHT}[(al, mid)]
            e.set_placement(pos, align=a)
    doc.saveas(fn)

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def to_svg(fn):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="594mm" viewBox="0 0 841 594">',
         '<rect width="841" height="594" fill="#fff"/>',
         '<g fill="none" stroke-linecap="round" stroke-linejoin="round" font-family="Liberation Sans Narrow, DejaVu Sans Condensed, Arial Narrow, sans-serif">']
    Y = lambda y: H - y
    def stl(ly, w, dash):
        return 'stroke="%s" stroke-width="%.2f"%s' % (SVGC.get(ly, '#000'), w, ' stroke-dasharray="2.2 1.2"' if dash else '')
    for p in P:
        k = p[0]
        if k == 'F':
            g = int(255 * p[3]); o.append('<polygon points="%s" fill="rgb(%d,%d,%d)" stroke="none"/>' % (' '.join('%.2f,%.2f' % (x, Y(y)) for x, y in p[1]), g, g, g))
    for p in P:
        k = p[0]
        if k == 'L': o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" %s/>' % (p[1][0], Y(p[1][1]), p[2][0], Y(p[2][1]), stl(p[3], p[4], p[5])))
        elif k == 'PL':
            tag = 'polygon' if p[4] else 'polyline'
            o.append('<%s points="%s" %s/>' % (tag, ' '.join('%.2f,%.2f' % (x, Y(y)) for x, y in p[1]), stl(p[2], p[3], p[5])))
        elif k == 'A':
            c, r, a0, a1 = p[1], p[2], math.radians(p[3]), math.radians(p[4])
            x0, y0 = c[0] + r * math.cos(a0), Y(c[1] + r * math.sin(a0)); x1, y1 = c[0] + r * math.cos(a1), Y(c[1] + r * math.sin(a1))
            la = 1 if (a1 - a0) % (2 * math.pi) > math.pi else 0
            o.append('<path d="M%.2f %.2f A%.2f %.2f 0 %d 0 %.2f %.2f" %s/>' % (x0, y0, r, r, la, x1, y1, stl(p[5], p[6], p[7])))
        elif k == 'C':
            o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" %s %s/>' % (p[1][0], Y(p[1][1]), p[2], stl(p[3], p[5], False), 'fill="%s"' % SVGC.get(p[3], '#000') if p[4] else ''))
        elif k == 'T':
            _, pos, s, hh, ly, al, rot, bold, mid = p
            anc = {'L': 'start', 'C': 'middle', 'R': 'end'}[al]
            o.append('<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="%s"%s fill="%s" stroke="none"%s%s>%s</text>' % (
                pos[0], Y(pos[1]), hh * 1.38, anc, ' dominant-baseline="central"' if mid else '', SVGC.get(ly, '#000'),
                ' font-weight="bold"' if bold else '', ' transform="rotate(%.2f %.2f %.2f)"' % (-rot, pos[0], Y(pos[1])) if rot else '', esc(s)))
    o.append('</g></svg>'); open(fn, 'w').write('\n'.join(o))

to_dxf(sys.argv[1]); to_svg(sys.argv[2])
for b in BARS: print(b[0], b[1], b[2], [round(x, 1) for x in b[4]], 'reto %.1f arco %.1f (%.1f°) C=%d' % (b[9], b[10], b[11], b[12]))
print('tot', {k: round(v, 2) for k, v in tot.items()}, 'kg', round(pt_kg, 1))
