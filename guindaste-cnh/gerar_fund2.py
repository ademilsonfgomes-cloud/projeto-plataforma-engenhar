# FUND-01 — guindaste de coluna 1 t: bloco B1 + tubulão T1, no padrão das pranchas do Engenhar Muros
import sys, os, math, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from englib import *
import englib
englib.W, englib.H = 841.0, 594.0
KGM = {6.3: .245, 8: .395, 10: .617, 12.5: .963}
def f(v, n=2): return ('%.*f' % (n, v)).replace('.', ',')
def circ(c, r, ly='FORMA', w=.25, dash=False):
    PL([(c[0] + r * math.cos(2 * math.pi * i / 72), c[1] + r * math.sin(2 * math.pi * i / 72)) for i in range(72)], ly, w, True, dash)
def rect(x0, y0, x1, y1, ly='FORMA', w=.25, dash=False): PL([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ly, w, True, dash)
def lead(p, q, s, h=2.6, bold=True, al='L'):
    L(p, q, 'TEXTO', .13); qq = (q[0] + (3 if al == 'L' else -3), q[1]); L(q, qq, 'TEXTO', .13)
    T((qq[0] + (.8 if al == 'L' else -.8), qq[1]), s, h, 'TEXTO', al, mid=True, bold=bold)
def hd(x, y, t, sub=()):
    T((x, y), t, 4.2, 'TITULO', bold=True)
    for i, s in enumerate(sub): T((x, y - 6 - i * 4.5), s, 2.1)
def panel(x0, yt, x1, yb, t):
    rect(x0, yb, x1, yt, 'TABELA', .35); T((x0 + 3, yt - 6), t, 3.0, 'TITULO', bold=True)
def tick(p):  # marca de cota (barra inclinada) estilo Muros
    L((p[0] - .9, p[1] - .9), (p[0] + .9, p[1] + .9), 'COTAS', .25)
def dimH(x1, x2, y, t, yref=None, h=2.2):
    if yref is not None:
        L((x1, yref), (x1, y - 1.5 if y < yref else y + 1.5), 'COTAS', .13); L((x2, yref), (x2, y - 1.5 if y < yref else y + 1.5), 'COTAS', .13)
    L((x1 - 1.5, y), (x2 + 1.5, y), 'COTAS', .13); tick((x1, y)); tick((x2, y)); T(((x1 + x2) / 2, y + 1.2), t, h, 'COTAS', 'C')
def dimV(y1, y2, x, t, xref=None, h=2.2):
    if xref is not None:
        L((xref, y1), (x - 1.5 if x < xref else x + 1.5, y1), 'COTAS', .13); L((xref, y2), (x - 1.5 if x < xref else x + 1.5, y2), 'COTAS', .13)
    L((x, y1 - 1.5), (x, y2 + 1.5), 'COTAS', .13); tick((x, y1)); tick((x, y2)); T((x - 1.2, (y1 + y2) / 2), t, h, 'COTAS', 'C', 90)
def brkH(x0, x1, y):  # linha de interrupção
    m = (x0 + x1) / 2; PL([(x0, y), (m - 4, y - 2), (m + 1, y + 1), (x1, y - 1)], 'FORMA', .5)

# ---------------- moldura ----------------
PL([(0, 0), (841, 0), (841, 594), (0, 594)], 'MOLDURA', .18, True)
rect(20, 11, 830, 584, 'MOLDURA', .7)

# ================= T1 — TUBULÃO =================
hd(25, 572, 'T1 — DETALHAMENTO DO TUBULÃO · 1 UN.', ('CORTE LONGITUDINAL • SEÇÕES • ARMADURAS', 'ESC. 1:25 • COTAS EM cm'))
k = .4; cx, y0 = 62, 530           # y0 = topo do bloco (±0,00)
Y = lambda z: y0 + z * k; X = lambda x: cx + x * k
rect(X(-60), Y(-120), X(60), Y(0), 'FORMA', .18, True); T((X(0), Y(5)), 'BLOCO B1 (TRACEJADO)', 1.9, 'TEXTO', 'C')
rect(X(-40), Y(-320), X(40), Y(-120), 'FORMA', .5)
for x in (-34, -20, 20, 34): L((X(x), Y(-315)), (X(x), Y(-8)), 'ARMACAO', .5)
L((X(-34), Y(-8)), (X(-20), Y(-8)), 'ARMACAO', .5); L((X(34), Y(-8)), (X(20), Y(-8)), 'ARMACAO', .5)
zs = [-125 - 10 * i for i in range(10)] + [-235 - 20 * i for i in range(5)]
for z in zs: L((X(-35), Y(z)), (X(35), Y(z)), 'ESTRIBO', .35)
L((X(-45), Y(-280)), (X(45), Y(-280)), 'EIXO', .25, True); T((X(-48), Y(-280)), 'A', 2.6, al='R', mid=True, bold=True); T((X(48), Y(-280)), 'A', 2.6, mid=True, bold=True)
dimH(X(-40), X(40), Y(14), 'Ø80', Y(0))
dimV(Y(-320), Y(-120), X(-75), '200', X(-40)); dimV(Y(-120), Y(0), X(-75), '120', X(-60)); dimV(Y(-320), Y(0), X(-90), '320')
dimV(Y(-220), Y(-120), X(-55), '100 · ZONA REFORÇADA c/10', X(-40), 1.9)
L((X(70), Y(-315)), (X(70), Y(-8)), 'ARMACAO', .7)
T((X(75), Y(-160)), 'N1 · 10Ø12,5 · C=335 cm', 3.0, 'TEXTO', 'C', 90, bold=True)
T((X(42), Y(-326)), '−3,20 FUNDO', 2.0); T((X(42), Y(-340)), 'SEM BASE ALARGADA', 2.0)
T((X(42), Y(-128)), '−1,20', 2.0)
# corte A
ca = (150, 500); r = 16
T((ca[0], ca[1] + 22), 'CORTE A', 2.4, al='C', bold=True)
circ(ca, r, 'FORMA', .5); circ(ca, 14, 'ESTRIBO', .45)
for i in range(10):
    t = 2 * math.pi * i / 10 + .31; CI((ca[0] + 13.2 * math.cos(t), ca[1] + 13.2 * math.sin(t)), .65, 'ARMACAO', True)
lead((ca[0] + 13.2 * math.cos(.31), ca[1] + 13.2 * math.sin(.31)), (ca[0] + 24, ca[1] + 10), '10 N1', 3.0)
lead((ca[0] - 14 * math.cos(.6), ca[1] - 14 * math.sin(.6)), (ca[0] - 26, ca[1] - 12), 'N2', 3.0, al='R')
dimH(ca[0] - r, ca[0] + r, ca[1] - 22, 'Ø80', ca[1] - r)
# N2 verdadeira grandeza
cn = (160, 445)
T((cn[0], cn[1] + 20), 'N2', 3.0, al='C', bold=True)
circ(cn, 14, 'ESTRIBO', .5); L((cn[0] - 1.5, cn[1] + 14), (cn[0] - 1, cn[1] + 11), 'ESTRIBO', .5); L((cn[0] + 1.5, cn[1] + 14), (cn[0] + 1, cn[1] + 11), 'ESTRIBO', .5)
dimH(cn[0] - 14, cn[0] + 14, cn[1] - 19, 'Ø70', cn[1])
T((cn[0], cn[1] - 30), 'N2 · 10Ø6,3 · c/10 NO TOPO · C=250 cm', 2.8, al='C', bold=True)
T((cn[0], cn[1] - 36), 'N2 · 5Ø6,3 · c/20 · C=250 cm', 2.8, al='C', bold=True)
T((cn[0], cn[1] - 41), 'circular, traspasse 30 cm', 2.1, al='C')
# N1 verdadeira grandeza
T((25, 362), 'N1 (FORMA)', 2.4, bold=True)
PL([(30, 352), (152, 352), (152, 364)], 'ARMACAO', .6)
T((91, 348), '305', 2.2, 'COTAS', 'C'); T((154, 358), '30', 2.2, 'COTAS', 'L', mid=True)
T((30, 342), 'gancho 90° no topo, dentro do bloco, sob a malha superior', 2.1)

# ================= B1 — BLOCO =================
bx = 222
hd(bx, 572, 'B1 — BLOCO DE COROAMENTO · 1 UN.', ('PLANTA • CORTES A–A / B–B • FORMATOS DAS ARMADURAS', 'ESC. 1:25 • COTAS EM cm · NÍVEIS EM m'))
pc = (262, 508); P_ = lambda x, y: (pc[0] + x * k, pc[1] + y * k)
T((pc[0], 543), 'PLANTA', 2.4, al='C', bold=True)
rect(*P_(-60, -60), *P_(60, 60), 'FORMA', .5)
rect(*P_(-55, -55), *P_(55, 55), 'ESTRIBO', .45)          # N4 costela
sp = [-52.5 + 15 * i for i in range(8)]
for s in sp:
    L(P_(-54, s), P_(54, s), 'ARMACAO', .35); L(P_(s, -54), P_(s, 54), 'ARMACAO', .35)
circ(pc, 40 * k, 'FORMA', .25, True)
rect(*P_(-50, -50), *P_(50, 50), 'PERSP', .18, True)
for x in (-45, 0, 45):
    for y in (-45, 0, 45):
        if x or y: CI(P_(x, y), .9, 'PERSP', True)
L(P_(-72, 0), P_(-64, 0), 'EIXO', .3); L(P_(64, 0), P_(72, 0), 'EIXO', .3); T(P_(-74, 0), 'A', 2.6, al='R', mid=True, bold=True); T(P_(74, 0), 'A', 2.6, mid=True, bold=True)
L(P_(0, 64), P_(0, 70), 'EIXO', .3); L(P_(0, -64), P_(0, -66), 'EIXO', .3); L(P_(0, -86), P_(0, -90), 'EIXO', .3); T(P_(0, 72), 'B', 2.6, al='C', bold=True); T(P_(0, -94), 'B', 2.6, al='C', bold=True)
dimH(P_(-60, 0)[0], P_(-45, 0)[0], P_(0, -70)[1], '15', P_(0, -60)[1], 1.9); dimH(P_(-45, 0)[0], P_(0, 0)[0], P_(0, -70)[1], '45', P_(0, -60)[1], 1.9)
dimH(P_(0, 0)[0], P_(45, 0)[0], P_(0, -70)[1], '45', P_(0, -60)[1], 1.9); dimH(P_(45, 0)[0], P_(60, 0)[0], P_(0, -70)[1], '15', P_(0, -60)[1], 1.9)
dimH(P_(-60, 0)[0], P_(60, 0)[0], P_(0, -82)[1], '120')
dimV(P_(0, -60)[1], P_(0, 60)[1], P_(-80, 0)[0], '120', P_(-60, 0)[0])
lx, ly = 300, 528
for i, (s, lyr, w) in enumerate([('N3 — 8 ESTR. VERTICAIS EM X · c/15', 'ARMACAO', .6), ('N3 — 8 ESTR. VERTICAIS EM Y · c/15', 'ARMACAO', .6),
                                  ('N4 — 7 ESTR. HORIZONTAIS (COSTELA) · c/15', 'ESTRIBO', .6), ('8 CHUMBADORES M30 (FABRICANTE)', 'PERSP', .9),
                                  ('PLACA BASE 100×100 (TRACEJADO FINO)', 'PERSP', .2), ('TUBULÃO Ø80 (TRACEJADO)', 'FORMA', .2)]):
    L((lx, ly - i * 6), (lx + 5, ly - i * 6), lyr, w); T((lx + 7, ly - i * 6), s, 2.2, mid=True)

def corte(ox, lab, side):
    k2 = .4; C = lambda x, z: (ox + x * k2, 410 + z * k2)
    T((ox, 436), lab, 2.4, al='C', bold=True)
    # coluna e placa
    PL([C(-20, 40), C(-20, 7), C(20, 7), C(20, 40)], 'PERSP', .4); brkH(C(-20, 0)[0], C(20, 0)[0], C(0, 40)[1])
    rect(*C(-50, 0), *C(50, 4), 'PERSP', .35); rect(*C(-50, 4), *C(50, 7), 'PERSP', .25)
    for x in (-45, 0, 45): L(C(x, 12), C(x, -65), 'PERSP', .5); L(C(x - 4, -65), C(x + 4, -65), 'PERSP', .7)
    # bloco + fuste
    PL([C(-40, -150), C(-40, -120), C(-60, -120), C(-60, 0), C(60, 0), C(60, -120), C(40, -120), C(40, -150)], 'FORMA', .5)
    brkH(C(-40, 0)[0], C(40, 0)[0], C(0, -150)[1])
    rect(*C(-60, -125), *C(-40, -120), 'FORMA', .18); rect(*C(40, -125), *C(60, -120), 'FORMA', .18)
    FILL([C(-60, -125), C(-40, -125), C(-40, -120), C(-60, -120)], 'HACHURA', .7); FILL([C(40, -125), C(60, -125), C(60, -120), C(40, -120)], 'HACHURA', .7)
    rect(*C(-54, -115), *C(54, -5), 'ARMACAO', .55)                      # N3 no plano do corte
    for s in sp: CI(C(s, -6.5), .5, 'ARMACAO', True); CI(C(s, -113.5), .5, 'ARMACAO', True)
    for i in range(7):
        z = -20 - i * 14.5; CI(C(-55.5, z), .45, 'ESTRIBO', True); CI(C(55.5, z), .45, 'ESTRIBO', True)
        L(C(-54, z), C(54, z), 'ESTRIBO', .2, True)
    for x in (-34, -20, 20, 34): L(C(x, -150), C(x, -8), 'ARMACAO2', .45)
    L(C(-34, -8), C(-20, -8), 'ARMACAO2', .45); L(C(34, -8), C(20, -8), 'ARMACAO2', .45)
    lead(C(54, -10), C(72, -14), '8 N3', 3.0)
    lead(C(55.5, -63.5), C(72, -56), '7 N4', 3.0)
    lead(C(54, -110), C(72, -98), '8 N3', 3.0)
    lead(C(-34, -140), C(-70, -140), 'T1 · N1', 2.4, al='R')
    dimV(C(0, -120)[1], C(0, 0)[1], C(-72, 0)[0], '120', C(-60, 0)[0]); dimV(C(0, -125)[1], C(0, -120)[1], C(-72, 0)[0], '5')
    dimH(C(-60, 0)[0], C(60, 0)[0], C(0, -162)[1], '120', C(0, -125)[1])
corte(262, 'CORTE A–A', 1)
corte(372, 'CORTE B–B', 0)
L((397, 410), (478, 410), 'TEXTO', .13); T((440, 411.5), '±0,00 TOPO DO BLOCO = PISO', 2.0, al='C')
L((397, 362), (478, 362), 'TEXTO', .13); T((440, 358.5), '−1,20 FUNDO · −1,25 LASTRO', 2.0, al='C')
T((317, 446), 'CHUMBADORES E PLACA: FORNECIMENTO OMEGA', 1.9, al='C')
# formatos
T((bx, 330), 'FORMATOS DAS ARMADURAS · VERDADEIRA GRANDEZA · FECHAMENTO 10Ø', 2.4, bold=True)
def forma(x0, y0, w, h, ly, gl, cap1, cap2):
    rect(x0, y0, x0 + w * k, y0 + h * k, ly, .6)
    L((x0 + w * k - 3, y0 + h * k - .5), (x0 + w * k - .5, y0 + h * k - 3), ly, .6); L((x0 + w * k - 4, y0 + h * k - 1), (x0 + w * k - 1, y0 + h * k - 4), ly, .6)
    T((x0 + w * k + 2, y0 + h * k - 3), gl, 2.1)
    dimH(x0, x0 + w * k, y0 - 5, str(w), y0); dimV(y0, y0 + h * k, x0 - 5, str(h), x0)
    T((x0, y0 - 14), cap1, 2.9, bold=True); T((x0, y0 - 19.5), cap2, 2.1)
forma(240, 268, 108, 110, 'ARMACAO', '10Ø=10', 'N3 · 16Ø10 · c/15 · C=456 cm', '(8 EM X + 8 EM Y)')
forma(345, 268, 110, 110, 'ESTRIBO', '10Ø=8', 'N4 · 7Ø8 · c/15 · C=456 cm', '(COSTELA)')
T((bx, 236), 'COBRIMENTO 5 cm · COSTELAS POR FORA DOS ESTRIBOS VERTICAIS · LASTRO 5 cm · FUSTE CONCRETADO JUNTO COM O BLOCO', 2.0)
T((bx, 231), 'AFASTAR AS BARRAS DE N3 O NECESSÁRIO PARA PASSAR OS CHUMBADORES M30 (GABARITO DO FABRICANTE)', 2.0)

# ================= ESFORÇOS / VERIFICAÇÕES (faixa inferior esquerda) =================
panel(25, 222, 485, 160, 'CARGAS NA BASE E VERIFICAÇÕES')
lines = [
 ('Guindaste Omega Cranes OS 2026-5931 · 1 t · alcance 5,0 m · altura 5,0 m · giro 270° · 1412 kg', False),
 ('Serviço (ψ = 1,15): N = 2,6 tf · M = 7,3 tf·m (qualquer direção) · H = 0,07 tf', True),
 ('Cálculo (γf = 1,4): Md = 10,2 tf·m · prova de carga 1,25 t: M = 7,7 tf·m', False),
 ('Solo adotado (sem sondagem): σadm = 2,0 kgf/cm² · φ = 28° · γ = 1,8 tf/m³', False),
 ('Tombamento (empuxo passivo): Mu = 22,3 tf·m → FS = 3,0 ≥ 2,0', False),
 ('Fundo: σ = 1,91 ≤ 2,0 kgf/cm² · Fuste 10Ø12,5: MRd = 18,3 ≥ Md = 10,2 tf·m', False),
 ('Chumbador mais tracionado: ≈ 3,5 tf em serviço (fabricante: 2,85 tf)', False)]
for i, (s, b) in enumerate(lines): T((29 + (i // 4) * 228, 207 - (i % 4) * 11), s, 2.15, bold=b)

# ================= COLUNA DE QUADROS (x 491–641) =================
ax0, ax1 = 491, 641
panel(ax0, 576, ax1, 548, 'ÍNDICE DE PRANCHAS')
T((ax0 + 3, 559), '01', 2.1, bold=True); T((ax0 + 11, 559), 'FUNDAÇÃO DO GUINDASTE — BLOCO B1 · TUBULÃO T1', 2.0); T((ax1 - 3, 559), 'INDICADA', 2.0, al='R')
panel(ax0, 543, ax1, 508, 'QUADRO DE FUNDAÇÕES')
T((ax0 + 3, 530), 'TIPO', 2.0); T((ax0 + 17, 530), 'QTD', 2.0); T((ax0 + 30, 530), 'CARACTERÍSTICAS (cm)', 2.0)
T((ax0 + 3, 522), 'T1', 2.1, bold=True); T((ax0 + 19, 522), '1', 2.1); T((ax0 + 30, 522), 'TUBULÃO Ø80 · SEM BASE · PROF. 320 (200 ABAIXO DO BLOCO)', 1.9)
T((ax0 + 3, 515), 'B1', 2.1, bold=True); T((ax0 + 19, 515), '1', 2.1); T((ax0 + 30, 515), 'BLOCO 120×120×120 cm', 1.9)
rel = [(1, 'T1', 12.5, 'L', 10, 335), (2, 'T1', 6.3, 'O', 15, 250), (3, 'B1', 10, 'R', 16, 456), (4, 'B1', 8, 'R', 7, 456)]
tot = {}
for n, e, d, fm, q, c in rel: tot[d] = tot.get(d, 0) + q * c / 100
panel(ax0, 503, ax1, 448, 'RESUMO GERAL DE AÇO')
for j, h in enumerate(('AÇO', 'Ø (mm)', 'COMPR. (m)', 'PESO (kg)', 'BARRAS 12 m')): T((ax0 + 3 + j * 29, 489), h, 1.9)
pk = 0
for i, d in enumerate(sorted(tot)):
    kg = tot[d] * KGM[d]; pk += kg * 1.1
    for j, v in enumerate(('CA50', f(d, 1), f(tot[d], 1), f(kg * 1.1, 1), str(math.ceil(tot[d] * 1.1 / 12)))): T((ax0 + 3 + j * 29, 482 - i * 6), v, 2.0)
T((ax0 + 3, 453), 'PESO TOTAL (+10%%): CA50 %s kg' % f(pk, 1), 2.0)
vol = 1.2 ** 3 + math.pi * .4 ** 2 * 2.0
panel(ax0, 443, ax1, 398, 'QUADRO DE QUANTITATIVOS')
for i, (a, b) in enumerate([('Concreto estrutural (fck 25 MPa)', '%s m³' % f(vol)), ('Concreto magro (lastro)', '%s m³' % f((1.44 - math.pi * .16) * .05)),
                            ('Forma (bloco)', '5,76 m²'), ('Aço CA50 (+10%)', '%s kg' % f(pk, 1)), ('Taxa de aço', '%d kg/m³' % round(pk / vol))]):
    T((ax0 + 3, 428 - i * 6.5), a, 2.0); T((ax1 - 3, 428 - i * 6.5), b, 2.0, al='R')
panel(ax0, 393, ax1, 343, 'RELAÇÃO DE AÇO')
cw = [0, 8, 34, 46, 58, 76, 88, 110, 150]
hh = ('N', 'ELEMENTOS', 'AÇO', 'Ø (mm)', 'FORMA', 'QTD', 'UNIT. (cm)', 'TOTAL (m)')
ty = 382; rh = 6.5
for j in range(len(rel) + 2): L((ax0 + 1, ty - j * rh), (ax1 - 1, ty - j * rh), 'TABELA', .13)
for x in cw[1:-1]: L((ax0 + x + 1, ty), (ax0 + x + 1, ty - (len(rel) + 1) * rh), 'TABELA', .13)
for j, h in enumerate(hh): T((ax0 + 1 + (cw[j] + cw[j + 1]) / 2, ty - rh / 2), h, 1.8, al='C', mid=True)
for i, (n, e, d, fm, q, c) in enumerate(rel):
    yc = ty - (i + 1.5) * rh
    for j, v in enumerate((str(n), e, 'CA50', f(d, 1), '', str(q), str(c), f(q * c / 100))): T((ax0 + 1 + (cw[j] + cw[j + 1]) / 2, yc), v, 2.0, al='C', mid=True, bold=(j == 0))
    fx = ax0 + 1 + (cw[4] + cw[5]) / 2
    if fm == 'L': L((fx - 7, yc), (fx + 7, yc), 'TEXTO', .4)
    elif fm == 'O': circ((fx, yc), 1.7, 'TEXTO', .35)
    else: rect(fx - 3.5, yc - 1.5, fx + 3.5, yc + 1.5, 'TEXTO', .35); L((fx + 2.5, yc + 1.5), (fx + 3.5, yc + .5), 'TEXTO', .35)

# ================= COLUNA DIREITA (x 650–830) =================
bx0, bx1 = 650, 830
panel(bx0, 584, bx1, 446, 'NOTAS EXECUTIVAS')
notas = ['01. Concreto estrutural: fck = 25 MPa; classe de agressividade e cobrimentos conforme projeto.',
 '02. Aço CA-50 (fyk = 500 MPa), conforme detalhamento.',
 '03. Sem sondagem: solo adotado σadm = 2,0 kgf/cm². Conferir o solo na escavação.',
 '04. Tubulão a céu aberto, sem base alargada. Engenheiro inspeciona o fundo antes',
 '     de concretar: solo natural firme e sem água; havendo aterro, aprofundar o fuste.',
 '05. Conferir locação, cotas e solo de apoio; suspender o serviço em caso de divergências.',
 '06. Conferir formas, armaduras, espaçadores e chumbadores antes de concretar.',
 '07. Concretar fuste e bloco de uma vez (ou escarificar e limpar a junta).',
 '08. Chumbadores M30 com gabarito do fabricante; conferir posição, prumo e nível.',
 '09. Cobrimento nominal: 50 mm (fundação em contato com o solo).',
 '10. Graute não retrátil sob a placa após nivelar a coluna.',
 '11. Porca e contraporca nos chumbadores; reapertar após 30 dias de uso.',
 '12. Liberar o guindaste para operação somente após 28 dias de cura.',
 '13. Respeitar bitolas, posições, espaçamentos, dobras e ancoragens do detalhamento.']
for i, s in enumerate(notas): T((bx0 + 3, 570 - i * 8.6), s, 2.05)
panel(bx0, 160, bx1, 88, 'DOBRAMENTO E TRANSPASSE')
dh = ('Ø (mm)', 'AÇO', 'PINO BARRA', 'PINO ESTR.', 'GANCHO 90°', 'GANCHO EST.', 'TRANSP. 65Ø')
dw = [0, 22, 44, 66, 89, 112, 135, 180]
dt = 147
for j in range(6): L((bx0, dt - j * 7 + 3.5 if j == 0 else dt - j * 7 + 3.5), (bx1, dt - j * 7 + 3.5), 'TABELA', .13)
for x in dw[1:-1]: L((bx0 + x, dt + 3.5), (bx0 + x, dt - 31.5), 'TABELA', .13)
for j, h in enumerate(dh): T((bx0 + (dw[j] + dw[j + 1]) / 2, dt), h, 1.8, al='C', mid=True)
for i, d in enumerate((6.3, 8, 10, 12.5)):
    vals = (f(d, 1), 'CA50', f(5 * d / 10, 1), f(3 * d / 10, 1), f(8 * d / 10, 1), f(max(5 * d / 10, 5), 1), f(65 * d / 10, 1))
    for j, v in enumerate(vals): T((bx0 + (dw[j] + dw[j + 1]) / 2, dt - 7 * (i + 1)), v, 2.0, al='C', mid=True, bold=(j == 0))
T((bx0 + 3, 106), 'VALORES EM cm. PINOS: DIÂMETRO INTERNO DE DOBRAMENTO (NBR 6118, 9.3.2).', 1.9)
T((bx0 + 3, 100), 'GANCHO 90°: PONTA RETA 8Ø · ESTRIBO: MÁX(5Ø; 5 cm) · TRANSPASSE 65Ø — VERIFICAR.', 1.9)
panel(bx0, 441, bx1, 165, 'CONJUNTO — GUINDASTE + FUNDAÇÃO (ESC. 1:50)')
T((bx0 + 3, 429), 'Guindaste em tracejado, conforme layout Omega Cranes OS 2026-5931 · medidas do equipamento em mm', 1.8)
k3 = 10 / 50; G = lambda x, z: (682 + x * k3, 262 + z * k3)   # x, z em cm; z = 0 no piso
def gl(pts, w=.3): PL([G(*p) for p in pts], 'PERSP', w, False, True)
# fundação (cheia)
fp = [(-60, 0), (60, 0), (60, -120), (40, -120), (40, -320), (-40, -320), (-40, -120), (-60, -120)]
FILL([G(*p) for p in fp], 'HACHURA', .88); PL([G(*p) for p in fp], 'FORMA', .45, True)
for sx in (-1, 1):
    L(G(sx * 60, 0), G(sx * (150 if sx < 0 else 690), 0), 'FORMA', .3)
    for i in range(6): x0 = sx * (68 + i * 18); L(G(x0, 0), G(x0 + sx * 10, -10), 'HACHURA', .13)
T(G(-150, 4), '±0,00 PISO', 1.8); T(G(64, -125), '−1,20', 1.8); T(G(44, -330), '−3,20', 1.8)
T(G(-40, -345), 'B1 120×120×120 + T1 Ø80 · PROF. 3,20 m', 1.9, bold=True)
# guindaste (tracejado)
gl([(-50, 0), (50, 0), (50, 3), (-50, 3), (-50, 0)])                          # placa base
for x in (-35, 35): gl([(x, 3), (-20 if x < 0 else 20, 30)], .2)               # nervuras
gl([(-20, 3), (-20, 380), (20, 380), (20, 3)])                                 # coluna
gl([(-26, 380), (-26, 470), (26, 470), (26, 380), (-26, 380)])                 # cabeçote / giro
gl([(-12, 470), (-12, 500), (12, 500), (12, 470)])                             # topo
gl([(26, 460), (500, 460), (500, 490), (26, 490)], .35)                        # lança
gl([(40, 460), (40, 405), (26, 405)], .2)                                     # suporte da lança
for x in (110, 220, 330, 440): gl([(x, 460), (x, 490)], .15)
# talha na ponta + carga
gl([(470, 460), (470, 452), (494, 452), (494, 460)], .3)                       # trole
gl([(474, 452), (474, 425), (490, 425), (490, 452), (474, 452)], .3)          # talha
gl([(482, 425), (482, 255)], .2)                                               # cabo
gl([(478, 255), (482, 248), (486, 255)], .25)                                  # gancho
gl([(452, 248), (512, 248), (512, 190), (452, 190), (452, 248)], .35)          # carga
T(G(482, 219), '1 t', 2.6, 'PERSP', 'C', mid=True, bold=True)
# setas de carga e momento
L(G(530, 248), G(530, 190), 'COTAS', .35); L(G(530, 190), (G(530, 190)[0] - .9, G(530, 190)[1] + 1.8), 'COTAS', .35); L(G(530, 190), (G(530, 190)[0] + .9, G(530, 190)[1] + 1.8), 'COTAS', .35)
T((G(536, 230)[0], G(536, 230)[1]), 'Q = 1.000 kg', 2.0, 'COTAS', bold=True); T((G(536, 205)[0], G(536, 205)[1]), '+ talha', 1.8, 'COTAS')
c = G(0, 25); ar = [(c[0] + 9 * math.cos(math.radians(t)), c[1] + 4 * math.sin(math.radians(t))) for t in range(160, 19, -10)]
PL(ar, 'COTAS', .35); e = ar[-1]; L(e, (e[0] - 2.2, e[1] + .4), 'COTAS', .35); L(e, (e[0] - .8, e[1] + 1.9), 'COTAS', .35)
T((c[0], c[1] + 6), 'M', 2.2, 'COTAS', 'C', bold=True)
T((G(60, 60)[0], G(60, 60)[1]), 'NA BASE (serviço):', 1.9, bold=True)
T((G(60, 40)[0], G(60, 40)[1]), 'N = 2,6 tf · M = 7,3 tf·m', 1.9); T((G(60, 22)[0], G(60, 22)[1]), 'H = 0,07 tf · Mt = 0,2 tf·m', 1.9)
# cotas do equipamento (mm)
dimH(G(0, 0)[0], G(500, 0)[0], G(0, 560)[1], 'ALCANCE 5000', G(0, 500)[1], 1.9)
dimH(G(83.6, 0)[0], G(500, 0)[0], G(0, 525)[1], 'PERCURSO ÚTIL 4164', G(0, 490)[1], 1.8)
dimV(G(0, 0)[1], G(0, 500)[1], G(-95, 0)[0], 'ALTURA TOTAL 5000', G(-50, 0)[0], 1.9)
dimV(G(0, 0)[1], G(0, 460)[1], G(-70, 0)[0], '4598', G(-26, 0)[0], 1.8)
L(G(0, -335), G(0, 515), 'EIXO', .18, True)
T(G(-30, 590), 'GIRO 270° · 1 RPM', 1.8, 'PERSP')

# ================= CARIMBO (padrão Engenhar Muros) =================
c0, c1, ct = 650, 830, 83
rect(c0, 11, c1, ct, 'CARIMBO', .5)
L((c0, 61), (c1, 61), 'CARIMBO', .3); L((c0, 50), (c1, 50), 'CARIMBO', .3)
T(((c0 + c1) / 2, 55.5), 'PROJETO ESTRUTURAL', 6.0, 'CARIMBO', 'C', mid=True, bold=True)
cr = 766
for y in (44, 38, 32, 26, 20): L((c0, y), (cr, y), 'CARIMBO', .2)
L((c0, 20), (c1, 20), 'CARIMBO', .3); L((cr, 50), (cr, 20), 'CARIMBO', .3)
for y in (44, 38): L((cr, y), (c1, y), 'CARIMBO', .2)
L((717, 38), (717, 26), 'CARIMBO', .2); L((740, 38), (740, 26), 'CARIMBO', .2); L((680, 26), (680, 20), 'CARIMBO', .2); L((800, 20), (800, 11), 'CARIMBO', .2)
def kv(x, y, k_, v): T((x, y), k_, 2.0, 'CARIMBO', mid=True, bold=True); T((x + len(k_) * 1.9 + 1.5, y), v, 2.0, 'CARIMBO', mid=True)
kv(c0 + 1.5, 47, 'CONTRATANTE:', 'CNH'); kv(c0 + 1.5, 41, 'ENDEREÇO:', ''); kv(c0 + 1.5, 35, 'COMPLEMENTO:', 'OMEGA · OS 2026-5931')
kv(718.5, 35, 'LOTE:', ''); kv(741.5, 35, 'QUADRA:', ''); kv(c0 + 1.5, 29, 'CIDADE:', ''); kv(718.5, 29, 'ESTADO:', ''); kv(741.5, 29, 'FORMATO:', 'A1')
kv(c0 + 1.5, 23, 'REVISÃO:', '00'); kv(681.5, 23, 'UNIDADES:', 'COTAS cm · NÍVEIS m')
kv(cr + 1.5, 47, 'CPF/CNPJ:', ''); kv(cr + 1.5, 41, 'BAIRRO:', '')
T((cr + 2, 35), 'RESPONSÁVEL TÉCNICO:', 2.0, 'CARIMBO', mid=True, bold=True)
T(((cr + c1) / 2, 29.5), 'ADEMILSON FIGUEIREDO GOMES', 2.0, 'CARIMBO', 'C', mid=True, bold=True)
T(((cr + c1) / 2, 24), 'CREA-MG 229.868/D', 2.0, 'CARIMBO', 'C', mid=True)
kv(c0 + 1.5, 15.5, 'CONTEÚDO:', 'FUNDAÇÃO DO GUINDASTE — BLOCO B1 · TUBULÃO T1')
T((801.5, 17.5), 'DATA: 13/12/2026', 2.0, 'CARIMBO', mid=True); T((801.5, 13.3), 'FOLHA: 01/01', 2.0, 'CARIMBO', mid=True, bold=True)
LOGO = (700, 62.3, 80, 80 * 142 / 592)   # x, y(base), largura, altura
T((c0 + 90, 72), 'ENGENHAR', 5.0, 'CARIMBO', 'C', mid=True, bold=True) if len(sys.argv) > 3 and sys.argv[3] == 'dxf-logo-text' else None

englib.P = P
to_dxf(sys.argv[1])
to_svg(sys.argv[2])
s = open(sys.argv[2]).read()
s = s.replace('Liberation Sans Narrow, DejaVu Sans Condensed, Arial Narrow, sans-serif', 'Liberation Sans, Arial, sans-serif')
b64 = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo_engenhar.png'), 'rb').read()).decode()
img = '<image x="%.2f" y="%.2f" width="%.2f" height="%.2f" href="data:image/png;base64,%s"/>' % (LOGO[0], 594 - LOGO[1] - LOGO[3], LOGO[2], LOGO[3], b64)
s = s.replace('</g></svg>', '</g>' + img + '</svg>')
open(sys.argv[2], 'w').write(s)
print('aco', {k_: round(v, 2) for k_, v in tot.items()}, 'kg', round(pk, 1), 'vol', round(vol, 2))
