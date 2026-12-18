# FUND-01 rev.01 — guindaste de coluna 1 t: locação + tubulão T1 + bloco B1 + notas (padrão Engenhar Muros)
import sys, os, math, base64, json, textwrap
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from englib import *
import englib
englib.W, englib.H = 841.0, 594.0
englib.LAYERS['ISO'] = 250; englib.SVGC['ISO'] = '#333'; englib.LAYERS['METAL'] = 5; englib.SVGC['METAL'] = '#1f3a93'
R = json.load(open(os.path.join(HERE, 'memoria', 'R.json')))
OMEGA = sys.argv[3] if len(sys.argv) > 3 else None   # PDF do layout Omega (para o isométrico)
KGM = {6.3: .245, 8: .395, 10: .617, 12.5: .963}
G9 = 9.80665
def f(v, n=2): return ('%.*f' % (n, v)).replace('.', ',')
def tf(kn): return kn / G9
def circ(c, r, ly='FORMA', w=.25, dash=False, a0=0, a1=360, n=72):
    closed = (a1 - a0) >= 360
    m = n if closed else max(8, int(n * (a1 - a0) / 360))
    pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / m)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / m))) for i in range(m if closed else m + 1)]
    PL(pts, ly, w, closed, dash)
def rect(x0, y0, x1, y1, ly='FORMA', w=.25, dash=False): PL([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ly, w, True, dash)
def lead(p, q, s, h=2.6, bold=True, al='L'):
    L(p, q, 'TEXTO', .13); qq = (q[0] + (3 if al == 'L' else -3), q[1]); L(q, qq, 'TEXTO', .13)
    T((qq[0] + (.8 if al == 'L' else -.8), qq[1]), s, h, 'TEXTO', al, mid=True, bold=bold)
def hd(x, y, t, sub=()):
    T((x, y), t, 4.2, 'TITULO', bold=True)
    for i, s in enumerate(sub): T((x, y - 6 - i * 4.5), s, 2.1)
def panel(x0, yt, x1, yb, t):
    rect(x0, yb, x1, yt, 'TABELA', .35); T((x0 + 3, yt - 6), t, 3.0, 'TITULO', bold=True)
def tick(p): L((p[0] - .9, p[1] - .9), (p[0] + .9, p[1] + .9), 'COTAS', .25)
def dimH(x1, x2, y, t, yref=None, h=2.2):
    if yref is not None:
        L((x1, yref), (x1, y - 1.5 if y < yref else y + 1.5), 'COTAS', .13); L((x2, yref), (x2, y - 1.5 if y < yref else y + 1.5), 'COTAS', .13)
    L((x1 - 1.5, y), (x2 + 1.5, y), 'COTAS', .13); tick((x1, y)); tick((x2, y)); T(((x1 + x2) / 2, y + 1.2), t, h, 'COTAS', 'C')
def dimV(y1, y2, x, t, xref=None, h=2.2):
    if xref is not None:
        L((xref, y1), (x - 1.5 if x < xref else x + 1.5, y1), 'COTAS', .13); L((xref, y2), (x - 1.5 if x < xref else x + 1.5, y2), 'COTAS', .13)
    L((x, y1 - 1.5), (x, y2 + 1.5), 'COTAS', .13); tick((x, y1)); tick((x, y2)); T((x - 1.2, (y1 + y2) / 2), t, h, 'COTAS', 'C', 90)
def brkH(x0, x1, y):
    m = (x0 + x1) / 2; PL([(x0, y), (m - 4, y - 2), (m + 1, y + 1), (x1, y - 1)], 'FORMA', .5)
def grid(x0, ty, cw, nrows, rh):
    for j in range(nrows + 1): L((x0 + 1, ty - j * rh + rh / 2), (x0 + cw[-1] + 1, ty - j * rh + rh / 2), 'TABELA', .13)
    for x in cw[1:-1]: L((x0 + x + 1, ty + rh / 2), (x0 + x + 1, ty - nrows * rh + rh / 2), 'TABELA', .13)
def row(x0, y, cw, vals, h=2.0, bold0=False, aligns=None):
    for j, v in enumerate(vals):
        al = (aligns or 'C' * len(vals))[j]
        x = x0 + 1 + (cw[j] + cw[j + 1]) / 2 if al == 'C' else x0 + 2.5 + cw[j]
        T((x, y), v, h, 'TEXTO', al, mid=True, bold=(bold0 and j == 0))

# ---------------- moldura ----------------
PL([(0, 0), (841, 0), (841, 594), (0, 594)], 'MOLDURA', .18, True)
rect(20, 11, 830, 584, 'MOLDURA', .7)

# ================= 1 — PLANTA DE LOCAÇÃO (x 25–200) =================
hd(25, 572, '1 — PLANTA DE LOCAÇÃO', ('BLOCO B1 · TUBULÃO T1 · EIXO DO GUINDASTE · LANÇA EM POSIÇÃO FIXA', 'ESC. 1:50 • COTAS EM cm'))
kl = .2; cL = (70, 485)
LP = lambda x, y: (cL[0] + x * kl, cL[1] + y * kl)
# eixos do guindaste
L((40, 485), (190, 485), 'EIXO', .25, True); L((70, 444), (70, 545), 'EIXO', .25, True)
T((44, 487), 'EIXO', 1.7, 'EIXO')
# bloco + tubulão + placa base e chumbadores
FILL([LP(-60, -60), LP(60, -60), LP(60, 60), LP(-60, 60)], 'HACHURA', .85)
rect(*LP(-60, -60), *LP(60, 60), 'FORMA', .5); circ(cL, 40 * kl, 'FORMA', .2, True)
rect(*LP(-50, -50), *LP(50, 50), 'PERSP', .25, True)
for x in (-45, 0, 45):
    for y in (-45, 0, 45):
        if x or y: CI(LP(x, y), .45, 'PERSP', True)
circ(cL, 20 * kl, 'PERSP', .35)
lead(LP(60, -60), (92, 462), 'B1 120×120 · T1 Ø80', 2.0)
dimH(LP(-60, 0)[0], LP(60, 0)[0], LP(0, -60)[1] - 5, '120', LP(0, -60)[1], 1.9)
# lança fixa (tracejado) — direção conforme layout da CNH
rect(*LP(26, -15), *LP(500, 15), 'PERSP', .3, True); rect(*LP(470, -12), *LP(494, 12), 'PERSP', .3, True)
CI(LP(482, 0), .6, 'PERSP', True)
T(LP(250, 22), 'LANÇA FIXA — POSIÇÃO DE TRABALHO', 1.9, 'PERSP', 'C', bold=True)
T(LP(482, 20), 'TALHA 1 t', 1.7, 'PERSP', 'C')
dimH(cL[0], LP(500, 0)[0], LP(0, 60)[1] + 14, 'ALCANCE 500', LP(0, 60)[1], 2.0)
# quadro de locação
panel(25, 420, 200, 380, 'QUADRO DE LOCAÇÃO')
cwl = [0, 12, 92, 133, 172]
ty = 406; grid(25, ty, cwl, 3, 6)
row(25, ty, cwl, ('ELEM.', 'LOCAÇÃO', 'TOPO', 'FUNDO'), 1.8)
row(25, ty - 6, cwl, ('B1', 'EIXO DA COLUNA DO GUINDASTE', '±0,00 (PISO)', '−1,20'), 1.9, True)
row(25, ty - 12, cwl, ('T1', 'CONCÊNTRICO AO BLOCO B1', '−1,20', '−3,20'), 1.9, True)
T((28, 384), 'LOCAÇÃO PELO EIXO DA COLUNA DO GUINDASTE, CONFORME LAYOUT OMEGA OS 2026-5931.', 1.7)

# ================= 2 — T1 TUBULÃO (x 205–425) =================
hd(205, 572, '2 — T1 · DETALHAMENTO DO TUBULÃO · 1 UN.', ('CORTE LONGITUDINAL • CORTE A • ARMADURAS N1, N2, N5', 'ESC. 1:25 • COTAS EM cm'))
k = .4; cx, y0 = 250, 530
Y = lambda z: y0 + z * k; X = lambda x: cx + x * k
rect(X(-60), Y(-120), X(60), Y(0), 'FORMA', .18, True); T((X(0), Y(5)), 'BLOCO B1 (TRACEJADO)', 1.9, 'TEXTO', 'C')
rect(X(-40), Y(-320), X(40), Y(-120), 'FORMA', .5)
for x in (-34, -20, 0, 20, 34): L((X(x), Y(-313)), (X(x), Y(-8)), 'ARMACAO', .5)
L((X(-34), Y(-8)), (X(-34 + 30), Y(-8)), 'ARMACAO', .5); L((X(34), Y(-8)), (X(34 - 30), Y(-8)), 'ARMACAO', .5)   # ganchos só nas barras das extremidades, para dentro
zs = [-125 - 10 * i for i in range(10)] + [-235 - 20 * i for i in range(5)]
for z in zs: L((X(-35), Y(z)), (X(35), Y(z)), 'ESTRIBO', .35)
for z in (-170, -270): L((X(-31), Y(z)), (X(31), Y(z)), 'ARMACAO', .7)            # N5 anel de montagem
L((X(-45), Y(-280)), (X(45), Y(-280)), 'EIXO', .25, True); T((X(-48), Y(-280)), 'A', 2.6, al='R', mid=True, bold=True); T((X(48), Y(-280)), 'A', 2.6, mid=True, bold=True)
dimH(X(-40), X(40), Y(14), 'Ø80', Y(0))
dimV(Y(-320), Y(-120), X(-75), '200', X(-40)); dimV(Y(-120), Y(0), X(-75), '120', X(-60)); dimV(Y(-320), Y(0), X(-90), '320')
dimV(Y(-220), Y(-120), X(-55), '100 · ZONA c/10', X(-40), 1.9)
lead((X(35), Y(-145)), (X(52), Y(-150)), 'N2 c/10', 2.3)
lead((X(31), Y(-170)), (X(52), Y(-185)), 'N5', 2.3)
lead((X(35), Y(-255)), (X(52), Y(-250)), 'N2 c/20', 2.3)
lead((X(31), Y(-270)), (X(52), Y(-275)), 'N5', 2.3)
lead((X(34), Y(-300)), (X(52), Y(-300)), 'N1', 2.3)
T((X(42), Y(-327)), '−3,20 FUNDO', 2.0); T((X(42), Y(-335)), 'SEM BASE ALARGADA', 1.8)
T((X(42), Y(-128)), '−1,20', 2.0)
# N1 — barra dobrada em verdadeira grandeza, na vertical, ao lado do corte (mesma escala e mesma altura)
xb = X(125)
PL([(xb, Y(-313)), (xb, Y(-8)), (xb - 30 * k, Y(-8))], 'ARMACAO', .8)
T((xb - 6, Y(0) + 9), 'N1', 3.0, 'TEXTO', 'C', bold=True)
dimH(xb - 30 * k, xb, Y(-8) + 5, '30', Y(-8), 2.0)
dimV(Y(-313), Y(-8), xb + 6, '305', xb, 2.2)
T((xb + 12, Y(-160)), 'N1 · 10Ø12,5 · C=335 cm', 2.9, 'TEXTO', 'C', 90, bold=True)
T((xb + 16.5, Y(-160)), 'GANCHO 90° DE 30 cm NO TOPO, DENTRO DO BLOCO', 1.8, 'TEXTO', 'C', 90)
# corte A
ca = (368, 505); r = 16
T((ca[0], ca[1] + 22), 'CORTE A', 2.4, al='C', bold=True)
circ(ca, r, 'FORMA', .5); circ(ca, 14, 'ESTRIBO', .45); circ(ca, 12.3, 'ARMACAO', .25)
for i in range(10):
    t = 2 * math.pi * i / 10 + .31; CI((ca[0] + 13.2 * math.cos(t), ca[1] + 13.2 * math.sin(t)), .65, 'ARMACAO', True)
    L((ca[0] + 12.4 * math.cos(t), ca[1] + 12.4 * math.sin(t)), (ca[0] + (13.2 - 30 * k) * math.cos(t), ca[1] + (13.2 - 30 * k) * math.sin(t)), 'ARMACAO', .3, True)   # gancho 30 cm p/ o centro
lead((ca[0] + 13.2 * math.cos(.31), ca[1] + 13.2 * math.sin(.31)), (ca[0] + 24, ca[1] + 10), '10 N1', 3.0)
lead((ca[0] - 14 * math.cos(.6), ca[1] - 14 * math.sin(.6)), (ca[0] - 26, ca[1] - 12), 'N2', 3.0, al='R')
lead((ca[0] + 12.3 * math.cos(2.5), ca[1] + 12.3 * math.sin(2.5)), (ca[0] - 26, ca[1] + 12), 'N5', 3.0, al='R')
dimH(ca[0] - r, ca[0] + r, ca[1] - 22, 'Ø80', ca[1] - r)
T((ca[0] + 20, ca[1] - 12), 'TRACEJADO: GANCHO', 1.6)
T((ca[0] + 20, ca[1] - 15.5), 'DE N1 (30 cm) NO TOPO,', 1.6)
T((ca[0] + 20, ca[1] - 19), 'P/ O CENTRO', 1.6)
T((ca[0] + 20, ca[1] - 22.5), 'N5: −1,70 E −2,70', 1.6)
# N2 verdadeira grandeza
cn = (345, 447)
T((cn[0], cn[1] + 19), 'N2', 3.0, al='C', bold=True)
circ(cn, 14, 'ESTRIBO', .5); L((cn[0] - 1.5, cn[1] + 14), (cn[0] - 1, cn[1] + 11), 'ESTRIBO', .5); L((cn[0] + 1.5, cn[1] + 14), (cn[0] + 1, cn[1] + 11), 'ESTRIBO', .5)
dimH(cn[0] - 14, cn[0] + 14, cn[1] - 19, 'Ø70', cn[1])
T((cn[0], cn[1] - 30), 'N2 · 10Ø6,3 · c/10 NO TOPO · C=250', 2.6, al='C', bold=True)
T((cn[0], cn[1] - 35.5), 'N2 · 5Ø6,3 · c/20 · C=250', 2.6, al='C', bold=True)
T((cn[0], cn[1] - 40.5), 'circular, traspasse 30 cm', 2.0, al='C')
# N5 verdadeira grandeza
c5 = (401, 447)
T((c5[0], c5[1] + 19), 'N5', 3.0, al='C', bold=True)
circ(c5, 13, 'ARMACAO', .55); L((c5[0] - 1.5, c5[1] + 13), (c5[0] - 1, c5[1] + 10), 'ARMACAO', .5); L((c5[0] + 1.5, c5[1] + 13), (c5[0] + 1, c5[1] + 10), 'ARMACAO', .5)
dimH(c5[0] - 13, c5[0] + 13, c5[1] - 19, 'Ø65', c5[1])
T((c5[0], c5[1] - 30), 'N5 · 2Ø10 · C=235', 2.6, al='C', bold=True)
T((c5[0], c5[1] - 35.5), 'ANEL DE MONTAGEM', 2.0, al='C')
T((c5[0], c5[1] - 40.5), 'EM −1,70 E −2,70 · TRASP. 30', 1.8, al='C')

# ================= 3 — B1 BLOCO (x 430–645) =================
hd(430, 572, '3 — B1 · BLOCO DE COROAMENTO · 1 UN.', ('PLANTA • CORTES A–A / B–B • FORMATOS N3, N4, N6', 'ESC. 1:25 (FORMATOS 1:50) • COTAS EM cm · NÍVEIS EM m'))
pc = (470, 512); P_ = lambda x, y: (pc[0] + x * k, pc[1] + y * k)
T((pc[0], 545), 'PLANTA', 2.4, al='C', bold=True)
rect(*P_(-60, -60), *P_(60, 60), 'FORMA', .5)
rect(*P_(-55, -55), *P_(55, 55), 'ESTRIBO', .45)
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
for a_, b_, t_ in ((-60, -45, '15'), (-45, 0, '45'), (0, 45, '45'), (45, 60, '15')):
    dimH(P_(a_, 0)[0], P_(b_, 0)[0], P_(0, -70)[1], t_, P_(0, -60)[1], 1.9)
dimH(P_(-60, 0)[0], P_(60, 0)[0], P_(0, -82)[1], '120')
dimV(P_(0, -60)[1], P_(0, 60)[1], P_(-80, 0)[0], '120', P_(-60, 0)[0])
# formatos N3 / N4 (1:50)
T((512, 537), 'FORMATOS · VERDADEIRA GRANDEZA (1:50)', 2.2, bold=True)
k5 = .2
def forma(x0, y0, w, h, ly, gl, cap1, cap2):
    rect(x0, y0, x0 + w * k5, y0 + h * k5, ly, .6)
    L((x0 + w * k5 - 3, y0 + h * k5 - .5), (x0 + w * k5 - .5, y0 + h * k5 - 3), ly, .6); L((x0 + w * k5 - 4, y0 + h * k5 - 1), (x0 + w * k5 - 1, y0 + h * k5 - 4), ly, .6)
    T((x0 + w * k5 + 1.5, y0 + h * k5 - 2), gl, 1.9)
    dimH(x0, x0 + w * k5, y0 - 4, str(w), y0, 2.0); dimV(y0, y0 + h * k5, x0 - 4, str(h), x0, 2.0)
    T((x0 - 4, y0 - 12), cap1, 2.5, bold=True); T((x0 - 4, y0 - 16.5), cap2, 1.9)
def formU(x0, y0, w, h, inv, cap1, cap2):
    if inv: PL([(x0, y0), (x0, y0 + h * k5), (x0 + w * k5, y0 + h * k5), (x0 + w * k5, y0)], 'ARMACAO', .6)
    else: PL([(x0, y0 + h * k5), (x0, y0), (x0 + w * k5, y0), (x0 + w * k5, y0 + h * k5)], 'ARMACAO', .6)
    dimH(x0, x0 + w * k5, y0 - 4, str(w), y0, 2.0); dimV(y0, y0 + h * k5, x0 - 4, str(h), x0, 2.0)
    T((x0 - 4, y0 - 12), cap1, 2.3, bold=True); T((x0 - 4, y0 - 16.5), cap2, 1.75)
formU(518, 504, 108, 110, False, 'N3 · 16Ø10 c/15 · C=328', 'U (8 X + 8 Y)')
formU(560, 504, 108, 65, True, 'N6 · 16Ø10 c/15 · C=238', 'U INVERTIDO · TRASP. 65')
forma(604, 504, 110, 110, 'ESTRIBO', '10Ø=8', 'N4 · 7Ø8 c/15 · C=456', '(COSTELA)')

def corte(ox, lab):
    yb = 440; C = lambda x, z: (ox + x * k, yb + z * k)
    T((ox, yb + 26), lab, 2.4, al='C', bold=True)
    PL([C(-20, 40), C(-20, 7), C(20, 7), C(20, 40)], 'PERSP', .4); brkH(C(-20, 0)[0], C(20, 0)[0], C(0, 40)[1])
    rect(*C(-50, 0), *C(50, 4), 'PERSP', .35); rect(*C(-50, 4), *C(50, 7), 'PERSP', .25)
    for x in (-45, 0, 45):
        L(C(x, 16), C(x, -65), 'METAL', .5); s_ = 1 if x <= 0 else -1
        A(C(x + s_ * 10.5, -65), 10.5 * k, 180, 360, 'METAL', .5); L(C(x + s_ * 21, -65), C(x + s_ * 21, -51.5), 'METAL', .5)
    PL([C(-40, -150), C(-40, -120), C(-60, -120), C(-60, 0), C(60, 0), C(60, -120), C(40, -120), C(40, -150)], 'FORMA', .5)
    brkH(C(-40, 0)[0], C(40, 0)[0], C(0, -150)[1])
    rect(*C(-60, -125), *C(-40, -120), 'FORMA', .18); rect(*C(40, -125), *C(60, -120), 'FORMA', .18)
    FILL([C(-60, -125), C(-40, -125), C(-40, -120), C(-60, -120)], 'HACHURA', .7); FILL([C(40, -125), C(60, -125), C(60, -120), C(40, -120)], 'HACHURA', .7)
    PL([C(-54, -5), C(-54, -115), C(54, -115), C(54, -5)], 'ARMACAO', .55)
    PL([C(-52.5, -71.5), C(-52.5, -6.5), C(52.5, -6.5), C(52.5, -71.5)], 'ARMACAO', .55)
    for s in sp: CI(C(s, -6.5), .5, 'ARMACAO', True); CI(C(s, -113.5), .5, 'ARMACAO', True)
    for i in range(7):
        z = -20 - i * 14.5; CI(C(-55.5, z), .45, 'ESTRIBO', True); CI(C(55.5, z), .45, 'ESTRIBO', True)
        L(C(-54, z), C(54, z), 'ESTRIBO', .2, True)
    for x in (-34, -20, 0, 20, 34): L(C(x, -150), C(x, -8), 'ARMACAO2', .45)
    L(C(-34, -8), C(-34 + 30, -8), 'ARMACAO2', .45); L(C(34, -8), C(34 - 30, -8), 'ARMACAO2', .45)
    lead(C(52.5, -30), C(72, -22), '8 N6', 2.8); lead(C(54, -8), C(72, -10), '8 N3', 2.4)
    lead(C(55.5, -63.5), C(72, -56), '7 N4', 2.8)
    lead(C(54, -110), C(72, -98), '8 N3', 2.8)
    lead(C(-34, -140), C(-70, -140), 'T1 · N1', 2.3, al='R'); lead(C(-45, -40), C(-70, -45), 'CH1', 2.3, al='R')
    dimV(C(0, -120)[1], C(0, 0)[1], C(-72, 0)[0], '120', C(-60, 0)[0]); dimV(C(0, -125)[1], C(0, -120)[1], C(-72, 0)[0], '5')
    dimH(C(-60, 0)[0], C(60, 0)[0], C(0, -162)[1], '120', C(0, -125)[1])
    T(C(56, 3), '±0,00', 1.9, 'COTAS'); T(C(42, -134), '−1,20 / LASTRO −1,25', 1.7, 'COTAS')
corte(480, 'CORTE A–A')
corte(588, 'CORTE B–B')
T((534, 472), 'PLACA BASE: OMEGA · CHUMBADORES CH1: VER DETALHE', 1.8, al='C')
lx = 434
for i, (s, lyr, w, dsh) in enumerate([('N3 — ESTRIBOS VERTICAIS EM U (8 X + 8 Y) · c/15', 'ARMACAO', .6, False), ('N6 — ESTRIBOS SUPERIORES EM U INVERTIDO · c/15', 'ARMACAO', .6, False),
                                      ('N4 — ESTRIBOS HORIZONTAIS (COSTELA) · c/15', 'ESTRIBO', .6, False), ('N1 DO TUBULÃO DENTRO DO BLOCO', 'ARMACAO2', .6, False),
                                      ('8 CHUMBADORES CH1 EM J (VER DETALHE)', 'METAL', .9, False), ('PLACA BASE 100×100 (TRACEJADO FINO)', 'PERSP', .2, True),
                                      ('TUBULÃO Ø80 (TRACEJADO)', 'FORMA', .2, True)]):
    xx = lx + (i // 4) * 108; yy = 365 - (i % 4) * 5
    L((xx, yy), (xx + 5, yy), lyr, w, dsh); T((xx + 7, yy), s, 1.9, mid=True)
T((lx, 340), 'COBRIMENTO 5 cm · COSTELAS POR FORA DOS ESTRIBOS VERTICAIS · LASTRO 5 cm · FUSTE CONCRETADO JUNTO COM O BLOCO', 1.85)
T((lx, 335.5), 'N6 COLOCADO DEPOIS DE DESCER A GAIOLA DOS CHUMBADORES (VER SEQUÊNCIA NAS NOTAS) · TRASPASSE N3/N6 = 65 cm', 1.85)

# ================= FAIXA INFERIOR =================
# --- chumbadores CH1 em J + gabarito GB1 (substitui o isométrico do fabricante)
panel(25, 312, 175, 20, 'CHUMBADORES CH1 E GABARITO DE MONTAGEM GB1')
MT = 'METAL'
def weld(p, q, size, extra='', both=True, h=1.35):
    L(p, q, 'COTAS', .15); L(p, (p[0] + (q[0] - p[0]) * .12 + .5, p[1] + (q[1] - p[1]) * .12 + .6), 'COTAS', .25)
    r_ = (q[0] + 13, q[1]); L(q, r_, 'COTAS', .18); x_ = q[0] + 3.2
    PL([(x_, q[1]), (x_ + 1.4, q[1]), (x_, q[1] + 1.4)], 'COTAS', .18, True)
    if both: PL([(x_, q[1]), (x_ + 1.4, q[1]), (x_, q[1] - 1.4)], 'COTAS', .18, True)
    T((x_ - .5, q[1] + .8), size, h, 'COTAS', 'R'); T((x_ + 2.2, q[1] + .8), extra, h, 'COTAS')
    if both: T((x_ - .5, q[1] - 2.2), size, h, 'COTAS', 'R'); T((x_ + 2.2, q[1] - 2.2), extra, h, 'COTAS')
# ---- CH1 (1:10)
T((28, 299.5), 'CH1 — CHUMBADOR EM J · 8 UN. · 1:10', 2.2, bold=True)
xs, yt_, yc = 62, 293, 277
for dx in (-1.5, 1.5): L((xs + dx, yt_), (xs + dx, yc - 65), MT, .45)
L((xs - 1.5, yt_), (xs + 1.5, yt_), MT, .45)
yy = yt_
while yy > yt_ - 20: L((xs - 1.5, yy), (xs + 1.5, yy - .9), MT, .12); yy -= 1.1
ch_c = (xs - 10.5, yc - 65)
A(ch_c, 9, 180, 360, MT, .45); A(ch_c, 12, 180, 360, MT, .45)
for xx in (xs - 19.5, xs - 22.5): L((xx, yc - 65), (xx, yc - 51.5), MT, .45)
L((xs - 22.5, yc - 51.5), (xs - 19.5, yc - 51.5), MT, .45)
L((xs - 30, yc), (xs + 6, yc), 'EIXO', .2, True); T((xs - 30, yc + 1), 'TOPO DO BLOCO ±0,00', 1.45, 'COTAS')
dimV(yc, yt_, xs + 8, '160', xs + 1.5, 1.6); dimV(yc - 65, yc, xs + 8, '650', xs + 1.5, 1.6); dimV(yc - 77, yc - 65, xs + 8, '120', xs + 1.5, 1.5)
dimV(yt_ - 20, yt_, xs + 15, 'ROSCA 200', xs + 1.5, 1.5); dimV(yc - 77, yt_, xs + 22, '930', xs + 1.5, 1.6)
dimH(xs - 22.5, xs + 1.5, yc - 82, '240', yc - 77, 1.6); dimV(yc - 65, yc - 51.5, xs - 27, '135', xs - 22.5, 1.5)
T(ch_c, 'Ri 90', 1.45, 'COTAS', 'C'); lead((xs + 1.5, 240), (xs + 5, 236), 'Ø30', 1.7)
# ---- GB1 em planta (1:25)
T((100, 299.5), 'GB1 — GABARITO · PLANTA · 1:25', 2.2, bold=True)
T((100, 295.5), 'CHAPA 6,3 mm (1/4") ASTM A36 · CORTE PLASMA CNC · 1 UN.', 1.45)
kg_ = .04; cg = (137, 250); Gp = lambda x, y: (cg[0] + x * kg_, cg[1] + y * kg_)
for yy_ in (-385, 385):   # cantoneiras CT1 sob o gabarito (L 50 x 50, aba de 50 sob a chapa)
    rect(*Gp(-800, yy_ - 25), *Gp(-500, yy_ + 25), MT, .3); rect(*Gp(500, yy_ - 25), *Gp(800, yy_ + 25), MT, .3)
    rect(*Gp(-500, yy_ - 25), *Gp(500, yy_ + 25), MT, .2, True)
FILL([Gp(-500, -500), Gp(500, -500), Gp(500, 500), Gp(-500, 500)], 'HACHURA', .93)
rect(*Gp(-500, -500), *Gp(500, 500), MT, .5); rect(*Gp(-350, -350), *Gp(350, 350), MT, .5)
rect(*Gp(-435, -435), *Gp(435, 435), MT, .2, True)   # TR1 (tracejado)
for x in (-450, 0, 450):
    for y in (-450, 0, 450):
        if x or y:
            circ(Gp(x, y), 16 * kg_, MT, .3, n=24)
            if x and y: v_ = (-math.copysign(1, x) * .7071, -math.copysign(1, y) * .7071)
            else: v_ = (0, 1) if x else (1, 0)
            L(Gp(x, y), Gp(x + v_[0] * 225, y + v_[1] * 225), MT, .2, True)
L(Gp(-560, 0), Gp(560, 0), 'EIXO', .15, True); L(Gp(0, -560), Gp(0, 560), 'EIXO', .15, True)
dimH(Gp(-500, 0)[0], Gp(-450, 0)[0], Gp(0, 500)[1] + 3, '50', Gp(0, 500)[1], 1.3); dimH(Gp(-450, 0)[0], Gp(0, 0)[0], Gp(0, 500)[1] + 3, '450', Gp(0, 500)[1], 1.5)
dimH(Gp(0, 0)[0], Gp(450, 0)[0], Gp(0, 500)[1] + 3, '450', Gp(0, 500)[1], 1.5); dimH(Gp(450, 0)[0], Gp(500, 0)[0], Gp(0, 500)[1] + 3, '50', Gp(0, 500)[1], 1.3)
dimH(Gp(-500, 0)[0], Gp(500, 0)[0], Gp(0, 500)[1] + 8, '1000', Gp(0, 500)[1], 1.5)
dimV(Gp(0, -500)[1], Gp(0, 500)[1], Gp(-500, 0)[0] - 13, '1000', Gp(-800, 0)[0], 1.5)
dimH(Gp(-350, 0)[0], Gp(350, 0)[0], Gp(0, -500)[1] - 4, 'VAZADO 700', Gp(0, -350)[1], 1.4)
dimH(Gp(-800, 0)[0], Gp(800, 0)[0], Gp(0, -500)[1] - 9, 'CT1 · 1600', Gp(0, -410)[1], 1.4)
T(Gp(0, -100), '8 FUROS Ø32', 1.45, 'COTAS', 'C'); T(Gp(0, -170), 'NOS EIXOS DA PLACA', 1.3, 'COTAS', 'C'); T(Gp(0, -230), 'BASE OMEGA', 1.3, 'COTAS', 'C')
T(Gp(0, 140), 'TRACEJADO:', 1.3, 'COTAS', 'C'); T(Gp(0, 80), 'GANCHOS DE CH1, TR1', 1.3, 'COTAS', 'C'); T(Gp(0, 20), 'E CT1 SOB A CHAPA', 1.3, 'COTAS', 'C')
dimV(Gp(0, 360)[1], Gp(0, 410)[1], Gp(800, 0)[0] + 3, '50', Gp(800, 0)[0], 1.3)
# ---- montagem em elevação (1:30)
T((28, 187), 'MONTAGEM · ELEVAÇÃO · 1:30', 2.1, bold=True)
km = 1 / 30; cm_ = (62, 175); Mp = lambda x, z: (cm_[0] + x * km, cm_[1] + z * km)
FILL([Mp(-600, 0), Mp(600, 0), Mp(600, -1200), Mp(-600, -1200)], 'HACHURA', .9); rect(*Mp(-600, -1200), *Mp(600, 0), 'FORMA', .35)
L(Mp(-900, 0), Mp(-600, 0), 'FORMA', .25); L(Mp(600, 0), Mp(900, 0), 'FORMA', .25)
for x in (-450, 0, 450):
    L(Mp(x, 160), Mp(x, -650), MT, .45)
    s_ = 1 if x <= 0 else -1
    A(Mp(x + s_ * 105, -650), 105 * km, 180, 360, MT, .45); L(Mp(x + s_ * 210, -650), Mp(x + s_ * 210, -515), MT, .45)
    rect(*Mp(x - 23, 74), *Mp(x + 23, 100), MT, .2); rect(*Mp(x - 23, 106), *Mp(x + 23, 132), MT, .2)
rect(*Mp(-500, 100), *Mp(500, 106.3), MT, .45)
rect(*Mp(-800, 50), *Mp(800, 100), MT, .3)
for x in (-760, 760): rect(*Mp(x - 40, 0), *Mp(x + 40, 50), 'FORMA', .25); FILL([Mp(x - 40, 0), Mp(x + 40, 0), Mp(x + 40, 50), Mp(x - 40, 50)], 'HACHURA', .75)
L(Mp(-435, -480), Mp(435, -480), MT, .7)
lead(Mp(380, 106), (93, 183.5), 'GB1', 1.5); lead(Mp(800, 75), (93, 179), 'CT1', 1.5); lead(Mp(780, 25), (93, 174.5), 'CALÇO', 1.5)
lead(Mp(300, -480), (93, 159), 'TR1', 1.5); lead(Mp(450, -250), (93, 164), 'CH1', 1.5)
dimV(Mp(0, 0)[1], Mp(0, 160)[1], Mp(-600, 0)[0] - 3, '160', Mp(-450, 0)[0], 1.3)
dimV(Mp(0, -480)[1], Mp(0, 0)[1], Mp(-600, 0)[0] - 3, '480', Mp(-450, 0)[0], 1.3)
dimV(Mp(0, -650)[1], Mp(0, 0)[1], Mp(-600, 0)[0] - 7.5, '650', Mp(-450, 0)[0], 1.3)
dimV(Mp(0, -1200)[1], Mp(0, 0)[1], Mp(-600, 0)[0] - 12, '1200', Mp(-600, 0)[0], 1.3)
T(Mp(0, -1110), 'ARMADURAS DO BLOCO OMITIDAS', 1.3, 'COTAS', 'C')
# ---- detalhe 1: fixação no gabarito (1:5)
T((110, 187), 'DET. 1 — CH1 NO GABARITO · 1:5', 2.0, bold=True)
k1 = .2; d1 = (142, 140); D1 = lambda x, z: (d1[0] + x * k1, d1[1] + z * k1)
L(D1(-140, 0), D1(60, 0), 'FORMA', .35); T(D1(-140, 1.5 / k1), 'TOPO DO BLOCO ±0,00', 1.25, 'COTAS')
for dx in (-15, 15): L(D1(dx, -15), D1(dx, 160), MT, .4)
L(D1(-15, 160), D1(15, 160), MT, .4); L(D1(-15, -15), D1(15, -15), 'FORMA', .2, True)
rect(*D1(-130, 100), *D1(50, 106.3), MT, .45); FILL([D1(-130, 100), D1(50, 100), D1(50, 106.3), D1(-130, 106.3)], 'HACHURA', .7)
rect(*D1(-23, 74.4), *D1(23, 100), MT, .35); rect(*D1(-23, 106.3), *D1(23, 131.9), MT, .35)
PL([D1(-110, 100), D1(-60, 100), D1(-60, 95.2), D1(-105.2, 95.2), D1(-105.2, 50), D1(-110, 50)], MT, .4, True)
weld(D1(-60, 98), (111, 172), '4', '50-200')
T(D1(-120, 35), 'CT1', 1.4, 'COTAS', 'C')
lead(D1(40, 106), (156, 164), 'GB1 · CH 6,3', 1.35); lead(D1(23, 125), (156, 169.5), 'PORCA M30', 1.35); lead(D1(23, 85), (156, 158.5), 'PORCA M30', 1.35)
dimV(D1(0, 0)[1], D1(0, 100)[1], D1(40, 0)[0], '100', D1(15, 0)[0], 1.25); dimV(D1(0, 0)[1], D1(0, 160)[1], D1(-15, 0)[0] - 4, '160', D1(-15, 0)[0], 1.25)
dimH(D1(-110, 0)[0], D1(-60, 0)[0], D1(0, 112)[1] + 1.5, '50', D1(0, 106.3)[1], 1.2)
# ---- detalhe 2: solda TR1 x CH1 (planta 1:5)
T((28, 127), 'DET. 2 — SOLDA TR1 × CH1 · PLANTA 1:5', 2.0, bold=True)
k2 = .2; d2 = (58, 113); D2 = lambda x, y: (d2[0] + x * k2, d2[1] + y * k2)
circ(D2(0, 0), 15 * k2, MT, .45, n=36)
rect(*D2(-140, -21.35), *D2(140, -15), MT, .45); FILL([D2(-140, -21.35), D2(140, -21.35), D2(140, -15), D2(-140, -15)], 'HACHURA', .7)
for sx in (-1, 1): PL([D2(sx * 6, -15), D2(sx * 16, -15), D2(sx * 6, -10)], MT, .3, True); FILL([D2(sx * 6, -15), D2(sx * 16, -15), D2(sx * 6, -10)], 'HACHURA', .4)
T(D2(0, 0), 'CH1', 1.2, 'COTAS', 'C', mid=True); T(D2(-140, -36), 'TR1 · CHATA 1½"×¼" (38 × 6,35) EM PÉ', 1.3, 'COTAS')
weld(D2(-10, -13), (70, 121.5), '5', '40')
for i, s_ in enumerate(['TR1: 4 PEÇAS (2 × 870 + 2 × 857 mm)', 'na face interna dos CH1, a −480 do topo', 'Cantos de TR1: filete 5 mm em todo o contorno',
                        'CT1 × GB1: filete 4 mm, 50 a cada 200 mm, 2 lados', 'TR1 × CH1: filete 5 mm × 40 mm, 2 lados']):
    T((100, 121 - i * 3.6), s_, 1.4)
# ---- lista de materiais
T((28, 99), 'LISTA DE MATERIAIS — CHUMBADORES E GABARITO', 2.1, bold=True)
cwm = [0, 9, 82, 109, 120, 148]
tym = 94.5; rhm = 3.95
itens = [('ITEM', 'DESCRIÇÃO', 'MATERIAL', 'QTD', 'PESO (kg)'),
         ('CH1', 'Chumbador em J Ø30 · L = 1.280 · rosca M30×200 galv.', 'SAE 1020', '8', '56,6'),
         ('GB1', 'Gabarito: chapa 6,3 · 1000×1000, vazado 700 · 8 furos Ø32', 'ASTM A36', '1', '25,2'),
         ('CT1', 'Cantoneira L 2"×3/16" × 1.600 (apoio do gabarito)', 'ASTM A36', '2', '11,6'),
         ('TR1', 'Barra chata 1½"×¼" · 2 × 870 + 2 × 857 (travamento)', 'ASTM A36', '4', '6,6'),
         ('PO', 'Porca sextavada M30 galvanizada', 'ISO 4032-5', '24', '—'),
         ('AR', 'Arruela lisa M30 (Ø31 × 56 × 4) galvanizada', 'ISO 7089', '8', '—'),
         ('—', 'Eletrodo E7018 Ø2,5 mm', 'AWS A5.1', '1 kg', '—'),
         ('—', 'Graute não retrátil, fck ≥ 40 MPa, e = 50 mm sob a placa', '—', '5 sc 25 kg', '—'),
         ('—', 'Tubo PVC Ø40 · proteção das roscas (8 × 200 mm)', 'PVC', '1,6 m', '—'),
         ('', 'TOTAL DE AÇO (PEÇAS METÁLICAS)', '', '', '100,0')]
grid(25, tym, cwm, len(itens) - 1, rhm)
for i, r_ in enumerate(itens): row(25, tym - i * rhm, cwm, r_, 1.35, i > 0, 'CLCCC')
# ---- notas de fabricação
T((28, 48), 'FABRICAÇÃO E INSTALAÇÃO', 2.1, bold=True)
for i, s_ in enumerate(['Solda: eletrodo E7018, AWS D1.1, soldador qualificado. Nunca soldar no trecho roscado.',
                        'CH1: dobra a frio com raio interno de 90 mm; rosca laminada M30×3,5 (6g).',
                        'Galvanizar a fogo os 200 mm roscados; porcas e arruelas galvanizadas.',
                        'GB1: furos Ø32 em CNC; tolerância entre centros ±0,5 mm; diagonais ±1 mm.',
                        'Furar GB1 com a placa base Omega como matriz (mesma posição dos furos).',
                        'Instalação: posição ±3 mm · topo dos chumbadores ±5 mm · prumo 1:200.',
                        'Projeção de 160 mm: graute 50 + placa até 38 + arruela + porca + contraporca.',
                        'GB1 e CT1 são de montagem: retirar 3 dias após a concretagem (reaproveitáveis).',
                        'Ganchos de canto voltados para o centro; ganchos do meio paralelos à borda.']):
    T((28, 44 - i * 2.75), '• ' + s_, 1.35)

# --- conjunto guindaste + fundação
panel(180, 312, 360, 20, 'CONJUNTO — GUINDASTE + FUNDAÇÃO (1:50)')
T((183, 300.5), 'Guindaste em tracejado, conforme layout Omega OS 2026-5931 · medidas do equipamento em mm', 1.6)
k3 = 10 / 50; G = lambda x, z: (212 + x * k3, 135 + z * k3)
def gl(pts, w=.3): PL([G(*p) for p in pts], 'PERSP', w, False, True)
fp = [(-60, 0), (60, 0), (60, -120), (40, -120), (40, -320), (-40, -320), (-40, -120), (-60, -120)]
FILL([G(*p) for p in fp], 'HACHURA', .88); PL([G(*p) for p in fp], 'FORMA', .45, True)
for sx in (-1, 1):
    L(G(sx * 60, 0), G(sx * (140 if sx < 0 else 680), 0), 'FORMA', .3)
    for i in range(6): x0 = sx * (68 + i * 18); L(G(x0, 0), G(x0 + sx * 10, -10), 'HACHURA', .13)
T(G(-135, 4), '±0,00 PISO', 1.8); T(G(64, -125), '−1,20', 1.8); T(G(44, -330), '−3,20', 1.8)
T(G(-40, -350), 'B1 120×120×120 + T1 Ø80 · PROF. 3,20 m', 1.9, bold=True)
gl([(-50, 0), (50, 0), (50, 3), (-50, 3), (-50, 0)])
for x in (-35, 35): gl([(x, 3), (-20 if x < 0 else 20, 30)], .2)
gl([(-20, 3), (-20, 380), (20, 380), (20, 3)])
gl([(-26, 380), (-26, 470), (26, 470), (26, 380), (-26, 380)])
gl([(-12, 470), (-12, 500), (12, 500), (12, 470)])
gl([(26, 460), (500, 460), (500, 490), (26, 490)], .35)
gl([(40, 460), (40, 405), (26, 405)], .2)
for x in (110, 220, 330, 440): gl([(x, 460), (x, 490)], .15)
gl([(470, 460), (470, 452), (494, 452), (494, 460)], .3)
gl([(474, 452), (474, 425), (490, 425), (490, 452), (474, 452)], .3)
gl([(482, 425), (482, 255)], .2)
gl([(478, 255), (482, 248), (486, 255)], .25)
gl([(452, 248), (512, 248), (512, 190), (452, 190), (452, 248)], .35)
T(G(482, 219), '1 t', 2.6, 'PERSP', 'C', mid=True, bold=True)
L(G(530, 248), G(530, 190), 'COTAS', .35); L(G(530, 190), (G(530, 190)[0] - .9, G(530, 190)[1] + 1.8), 'COTAS', .35); L(G(530, 190), (G(530, 190)[0] + .9, G(530, 190)[1] + 1.8), 'COTAS', .35)
T(G(536, 230), 'Q = 1.000 kg', 2.0, 'COTAS', bold=True); T(G(536, 205), '+ talha', 1.8, 'COTAS')
c = G(0, 25); ar = [(c[0] + 9 * math.cos(math.radians(t)), c[1] + 4 * math.sin(math.radians(t))) for t in range(160, 19, -10)]
PL(ar, 'COTAS', .35); e = ar[-1]; L(e, (e[0] - 2.2, e[1] + .4), 'COTAS', .35); L(e, (e[0] - .8, e[1] + 1.9), 'COTAS', .35)
T((c[0], c[1] + 6), 'M', 2.2, 'COTAS', 'C', bold=True)
T(G(60, 60), 'NA BASE (serviço):', 1.9, bold=True)
T(G(60, 40), 'N = %s tf · M = %s tf·m' % (f(R['Nk_d'] / 1000, 1), f(tf(R['Mres']), 1)), 1.9); T(G(60, 22), 'H = %s tf · Mt = 0,2 tf·m' % f(tf(R['H']), 2), 1.9)
dimH(G(0, 0)[0], G(500, 0)[0], G(0, 560)[1], 'ALCANCE 5000', G(0, 500)[1], 1.9)
dimH(G(83.6, 0)[0], G(500, 0)[0], G(0, 525)[1], 'PERCURSO ÚTIL 4164', G(0, 490)[1], 1.8)
dimV(G(0, 0)[1], G(0, 500)[1], G(-95, 0)[0], 'ALTURA TOTAL 5000', G(-50, 0)[0], 1.9)
dimV(G(0, 0)[1], G(0, 460)[1], G(-70, 0)[0], '4598', G(-26, 0)[0], 1.8)
L(G(0, -335), G(0, 515), 'EIXO', .18, True)
T(G(-30, 585), 'FOLGA MÍN. 100 mm ACIMA DA COLUNA', 1.7, 'PERSP')

# --- quadros (coluna 365–502)
ax0, ax1 = 365, 502
panel(ax0, 312, ax1, 279, 'QUADRO DE FUNDAÇÕES')
T((ax0 + 3, 298), 'TIPO', 1.8); T((ax0 + 14, 298), 'QTD', 1.8); T((ax0 + 24, 298), 'CARACTERÍSTICAS (cm)', 1.8)
T((ax0 + 3, 291), 'T1', 2.1, bold=True); T((ax0 + 16, 291), '1', 2.0); T((ax0 + 24, 291), 'TUBULÃO Ø80 · SEM BASE · PROF. 320 (200 ABAIXO DO BLOCO)', 1.75)
T((ax0 + 3, 284.5), 'B1', 2.1, bold=True); T((ax0 + 16, 284.5), '1', 2.0); T((ax0 + 24, 284.5), 'BLOCO 120×120×120 cm', 1.75)
rel = [(1, 'T1', 12.5, 'L', 10, 335), (2, 'T1', 6.3, 'O', 15, 250), (3, 'B1', 10, 'U', 16, 328), (4, 'B1', 8, 'R', 7, 456), (5, 'T1', 10, 'O', 2, 235), (6, 'B1', 10, 'N', 16, 238)]
tot = {}
for n, e_, d, fm, q, c_ in rel: tot[d] = tot.get(d, 0) + q * c_ / 100
panel(ax0, 274, ax1, 222, 'RESUMO GERAL DE AÇO')
cwr = [0, 20, 44, 72, 101, 135]
row(ax0, 260, cwr, ('AÇO', 'Ø (mm)', 'COMPR. (m)', 'PESO (kg)', 'BARRAS 12 m'), 1.8)
pk = 0
for i, d in enumerate(sorted(tot)):
    kg = tot[d] * KGM[d]; pk += kg * 1.1
    row(ax0, 253.5 - i * 5.8, cwr, ('CA50', f(d, 1), f(tot[d], 1), f(kg * 1.1, 1), str(math.ceil(tot[d] * 1.1 / 12))), 1.95)
T((ax0 + 3, 226), 'PESO TOTAL (+10%%): CA50 %s kg' % f(pk, 1), 2.0, bold=True)
vol = 1.2 ** 3 + math.pi * .4 ** 2 * 2.0
panel(ax0, 217, ax1, 172, 'QUADRO DE QUANTITATIVOS')
for i, (a_, b_) in enumerate([('Concreto estrutural (fck 25 MPa)', '%s m³' % f(vol)), ('Concreto magro (lastro)', '%s m³' % f((1.44 - math.pi * .16) * .05)),
                              ('Forma (bloco)', '5,76 m²'), ('Aço CA50 (+10%)', '%s kg' % f(pk, 1)), ('Taxa de aço', '%d kg/m³' % round(pk / vol))]):
    T((ax0 + 3, 203 - i * 6.2), a_, 1.95); T((ax1 - 3, 203 - i * 6.2), b_, 1.95, al='R')
panel(ax0, 167, ax1, 145, 'ÍNDICE DE PRANCHAS')
T((ax0 + 3, 152), '01', 2.0, bold=True); T((ax0 + 10, 152), 'FUNDAÇÃO DO GUINDASTE — B1 · T1', 1.9); T((ax1 - 3, 152), 'INDICADA', 1.9, al='R')
panel(ax0, 140, ax1, 20, 'DOBRAMENTO E TRANSPASSE')
dh = ('Ø (mm)', 'AÇO', 'PINO BARRA', 'PINO ESTR.', 'GANCHO 90°', 'GANCHO EST.', 'TRANSP. 65Ø')
dw = [0, 15, 29, 49, 68, 87, 107, 135]
dt = 124
grid(ax0, dt, dw, 5, 7)
row(ax0, dt, dw, dh, 1.55)
for i, d in enumerate((6.3, 8, 10, 12.5)):
    row(ax0, dt - 7 * (i + 1), dw, (f(d, 1), 'CA50', f(5 * d / 10, 1), f(3 * d / 10, 1), f(8 * d / 10, 1), f(max(5 * d / 10, 5), 1), f(65 * d / 10, 1)), 1.9, True)
T((ax0 + 3, 82), 'VALORES EM cm. PINOS: DIÂMETRO INTERNO DE DOBRAMENTO', 1.75)
T((ax0 + 3, 77), '(NBR 6118, 9.3.2). GANCHO 90°: PONTA RETA 8Ø.', 1.75)
T((ax0 + 3, 72), 'ESTRIBO: MÁX(5Ø; 5 cm). EMENDA SÓ EM N3/N6 (65 cm).', 1.75)

# --- relação de aço, esforços e verificações (coluna 507–645)
bx0, bx1 = 507, 645
panel(bx0, 312, bx1, 256, 'RELAÇÃO DE AÇO')
cw = [0, 7, 25, 38, 51, 66, 76, 96, 136]
ty = 299; rh = 5.5
grid(bx0, ty, cw, len(rel) + 1, rh)
row(bx0, ty, cw, ('N', 'ELEM.', 'AÇO', 'Ø (mm)', 'FORMA', 'QTD', 'UNIT. (cm)', 'TOTAL (m)'), 1.6)
for i, (n, e_, d, fm, q, c_) in enumerate(rel):
    yc = ty - (i + 1) * rh
    row(bx0, yc, cw, (str(n), e_, 'CA50', f(d, 1), '', str(q), str(c_), f(q * c_ / 100)), 1.9, True)
    fx = bx0 + 1 + (cw[4] + cw[5]) / 2
    if fm == 'L': PL([(fx - 6, yc - 1), (fx + 5, yc - 1), (fx + 5, yc + 1.4)], 'TEXTO', .4)
    elif fm == 'O': circ((fx, yc), 1.7, 'TEXTO', .35)
    elif fm == 'U': PL([(fx - 3.5, yc + 1.5), (fx - 3.5, yc - 1.5), (fx + 3.5, yc - 1.5), (fx + 3.5, yc + 1.5)], 'TEXTO', .35)
    elif fm == 'N': PL([(fx - 3.5, yc - 1.5), (fx - 3.5, yc + 1.5), (fx + 3.5, yc + 1.5), (fx + 3.5, yc - 1.5)], 'TEXTO', .35)
    else: rect(fx - 3.5, yc - 1.5, fx + 3.5, yc + 1.5, 'TEXTO', .35); L((fx + 2.5, yc + 1.5), (fx + 3.5, yc + .5), 'TEXTO', .35)
panel(bx0, 251, bx1, 196, 'ESFORÇOS NA BASE DA COLUNA')
ce = [0, 52, 76, 106, 136]
grid(bx0, 238, ce, 5, 6)
row(bx0, 238, ce, ('SITUAÇÃO', 'N (tf)', 'M (tf·m)', 'H (tf)'), 1.7)
Nt = (1412 + 1250 + 100) / 1000
for i, v in enumerate([('Estático (sem impacto)', f(R['Nk'] / 1000), f(R['Mk_s'] / 1000), '—'),
                       ('Com impacto ψ = 1,15 (serviço)', f(R['Nk_d'] / 1000), f(tf(R['Mres'])), f(tf(R['H']))),
                       ('Prova de carga (1,25 t)', f(Nt), f(R['Mtest'] / 1000), '—'),
                       ('ELU com impacto (γf = 1,4)', f(tf(R['Nd'])), f(tf(R['Md'])), f(tf(1.4 * R['H'])))]):
    row(bx0, 232 - i * 6, ce, v, 1.9, False, 'LCCC')
T((bx0 + 3, 202), 'Dimensionamento com impacto (ψ = 1,15) · momento em qualquer direção', 1.7)
panel(bx0, 191, bx1, 20, 'VERIFICAÇÕES (DETALHES NA MEMÓRIA DE CÁLCULO)')
cv = [0, 46, 75, 112, 136]
grid(bx0, 178, cv, 10, 6.0)
row(bx0, 178, cv, ('ITEM', 'ATUANTE', 'RESISTENTE', 'SITUAÇÃO'), 1.7)
ver = [('Chumbador CH1 M30 — tração', '%s tf' % f(tf(R['T_ELU']), 1), '%s tf' % f(tf(R['FtRd']), 1)),
       ('Gancho CH1 — arrancamento', '%s tf' % f(tf(R['T_ELU']), 1), '%s tf' % f(tf(R['NpRd']), 1)),
       ('Tensão no fundo', '%s kgf/cm²' % f(R['sigk']), '2,00 kgf/cm²'),
       ('Tombamento Broms (FS %s)' % f(R['FS']), '%s tf·m' % f(tf(R['Mbase']), 1), '%s tf·m' % f(tf(R['Mu']), 1)),
       ('Tomb. Rankine 2D (FS %s ≥ 1,5)' % f(R['FSr']), '%s tf·m' % f(tf(R['Mbase']), 1), '%s tf·m' % f(tf(R['Mur']), 1)),
       ('Flexão do fuste', '%s tf·m' % f(tf(R['Md']), 1), '%s tf·m' % f(tf(R['MRd']), 1)),
       ('Cisalhamento do fuste', '%s tf' % f(tf(R['Vd']), 1), '%s tf' % f(tf(R['Vc']), 1)),
       ('Suspensão no bloco', '%s cm²' % f(R['As_susp']), '%s cm²' % f(R['As_legs'])),
       ('Ancoragem de N1 no bloco', 'lb = %d cm' % round(R['lb'] / 10), '112 + 30 cm')]
for i, (a_, b_, c_) in enumerate(ver): row(bx0, 178 - (i + 1) * 6.0, cv, (a_, b_, c_, 'OK'), 1.8, False, 'LCCC')
yv = 111
for s in ['Solo adotado: σadm = 2,0 kgf/cm² · φ = 28° · γ = 1,8 tf/m³',
          'Kp = %s · Ka = %s · bloco + fuste rígidos girando em z0 = %s m' % (f(R['Kp']), f(R['Ka']), f(R['z0'])),
          'Prof. 3,20 m: limite inferior Rankine 2D com FS ≥ 1,5',
          'Coeficiente dinâmico ψ = 1,15 (NBR 8400) · γf = 1,4 (NBR 8681)',
          'Fuste: 10Ø12,5 · As = %s cm² · seção circular Ø80, C25, CA-50' % f(R['As']),
          'Chumbadores: tração estática calculada %s tf ≈ fabricante 2,85 tf' % f(tf(R['T_s'])),
          'Prova de carga 1,25 t: FS Broms = %s · Rankine 2D = %s' % (f(R['FStest']), f(R['FSr_test']))]:
    T((bx0 + 3, yv), s, 1.75); yv -= 6.6
T((bx0 + 3, yv - 2), 'Memória de cálculo: MC-FUND-01 (rev. 02)', 1.8, bold=True)

# ================= COLUNA DIREITA (x 650–830): NOTAS + CONVENÇÕES =================
cx0, cx1 = 650, 830
panel(cx0, 584, cx1, 205, 'NOTAS')
groups = [('GERAIS', ['Concreto estrutural C25 (fck = 25 MPa) e aço CA-50. Cobrimento nominal de 50 mm (fundação em contato com o solo).',
                      'Cotas em cm e níveis em m. ±0,00 = piso acabado = topo do bloco B1.',
                      'Executar locação, cotas e níveis conforme este projeto; em caso de divergência na obra, suspender o serviço e consultar o projetista.']),
          ('FUNDAÇÃO', ['Solo adotado: σadm = 2,0 kgf/cm² · φ = 28° · γ = 18 kN/m³.',
                        'Tubulão a céu aberto Ø80, sem base alargada, fundo em −3,20, apoiado em solo natural firme e sem água. Fundo liberado pelo engenheiro responsável antes da concretagem.',
                        'Lastro de concreto magro de 5 cm sob o bloco.',
                        'Concretar fuste e bloco de uma vez (ou escarificar e limpar a junta).']),
          ('ARMADURAS', ['N1 com gancho de 30 cm no topo, dentro do bloco, sob a malha superior de N6.',
                         'N5 (anel de montagem Ø10) em −1,70 e −2,70, amarrado por dentro das barras N1.',
                         'Bloco: N3 em U aberto em cima e N6 em U invertido, com traspasse de 65 cm. Respeitar bitolas, posições, espaçamentos, dobras e ancoragens.',
                         'Formas, armaduras, espaçadores e chumbadores posicionados conforme este projeto antes da concretagem.']),
          ('CHUMBADORES CH1 E GABARITO GB1 — SEQUÊNCIA', ['Na serralheria: furar GB1 com a placa base Omega como matriz; montar os 8 CH1 no GB1 (porca e contraporca, projeção de 160 mm) e soldar o travamento TR1 a −480.',
                         'Na obra: montar N1, N5, N3 (U) e N4. Retirar GB1, descer a gaiola CH1 + TR1 por dentro do bloco e colocar os N6 passando entre os chumbadores.',
                         'Recolocar GB1 com as cantoneiras CT1 apoiadas em calços fora do bloco. Ajustar eixos, nível e prumo e travar. Proteger as roscas.',
                         'Concretar e vibrar pelo vazado de GB1. Retirar GB1 e CT1 após 3 dias.']),
          ('EQUIPAMENTO (CONFORME PROJETO OMEGA CRANES OS 2026-5931)',
                        ['Placa de base 1000×1000 (furação 450/450) fornecida pelo fabricante; chumbadores CH1 conforme este projeto. Tração indicada pelo fabricante: 2.849,4 kgf.',
                         'Porca de nivelamento, placa, arruela, porca e contraporca. Graute não retrátil de 50 mm após nivelar. Reapertar após 30 dias de uso.',
                         'Deixar folga mínima de 100 mm entre o topo da coluna e qualquer obstáculo (cobertura, vigas, tubulações).',
                         'Lança em posição fixa (direção conforme layout da CNH). Manter livre a área de trabalho sob a lança (alcance 5,00 m).',
                         'Alimentação elétrica 380 V por festoon na lança, conforme projeto do fabricante.']),
          ('LIBERAÇÃO', ['Liberar o guindaste somente após 28 dias de cura do concreto.',
                         'Fazer a prova de carga com 1,25 t e conferir o prumo da coluna depois do ensaio.'])]
lines = []; n = 0
for g, its in groups:
    lines.append(('H', g))
    for s_ in its:
        n += 1
        for j, w in enumerate(textwrap.wrap(s_, 108)): lines.append(('N' if j == 0 else 'C', ('%02d. ' % n if j == 0 else '') + w))
nN = sum(1 for l in lines if l[0] == 'N'); nC = sum(1 for l in lines if l[0] == 'C')
avail = 584 - 16 - 213; step = min(11.0, avail / (nN + .55 * nC + 1.6 * len(groups)))
yn = 570
for kind, s_ in lines:
    if kind == 'H': yn -= step * .6; T((cx0 + 3, yn), s_, 2.2, bold=True); yn -= step
    elif kind == 'N': yn -= step * .0; T((cx0 + 4, yn), s_, 2.1); yn -= step
    else: yn += step * .45; T((cx0 + 10.2, yn), s_, 2.1); yn -= step
panel(cx0, 200, cx1, 133, 'CONVENÇÕES')
for i, (lyr, w, dsh, s) in enumerate([('ARMACAO', .7, False, 'ARMADURA PRINCIPAL (N1, N3, N5, N6)'), ('ESTRIBO', .7, False, 'ESTRIBOS E COSTELAS (N2, N4)'),
                                      ('ARMACAO2', .7, False, 'N1 DO TUBULÃO DENTRO DO BLOCO (NOS CORTES DO B1)'), ('PERSP', .35, True, 'EQUIPAMENTO E PLACA BASE — FORNECIMENTO OMEGA'), ('METAL', .7, False, 'CHUMBADORES CH1, GABARITO E PEÇAS METÁLICAS'),
                                      ('FORMA', .25, True, 'CONTORNO EM VISTA / ELEMENTO DE REFERÊNCIA'), ('EIXO', .25, True, 'EIXOS E REFERÊNCIAS DE LOCAÇÃO'),
                                      ('COTAS', .25, False, 'COTAS (cm) E NÍVEIS (m)')]):
    yy = 189 - i * 7.2; L((cx0 + 6, yy), (cx0 + 22, yy), lyr, w, dsh); T((cx0 + 27, yy), s, 2.0, mid=True)

# ================= CARIMBO (padrão Engenhar Muros) =================
c0, c1, ct = 650, 830, 128
rect(c0, 11, c1, ct, 'CARIMBO', .5)
L((c0, 61), (c1, 61), 'CARIMBO', .3); L((c0, 50), (c1, 50), 'CARIMBO', .3)
T(((c0 + c1) / 2, 55.5), 'PROJETO ESTRUTURAL', 6.0, 'CARIMBO', 'C', mid=True, bold=True)
cr = 766
for y in (44, 38, 32, 26, 20): L((c0, y), (cr, y), 'CARIMBO', .2)
L((c0, 20), (c1, 20), 'CARIMBO', .3); L((cr, 50), (cr, 20), 'CARIMBO', .3)
for y in (44, 38): L((cr, y), (c1, y), 'CARIMBO', .2)
L((717, 38), (717, 26), 'CARIMBO', .2); L((740, 38), (740, 26), 'CARIMBO', .2); L((680, 26), (680, 20), 'CARIMBO', .2); L((800, 20), (800, 11), 'CARIMBO', .2)
def kv(x, y, k_, v): T((x, y), k_, 2.0, 'CARIMBO', mid=True, bold=True); T((x + len(k_) * 1.9 + 1.5, y), v, 2.0, 'CARIMBO', mid=True)
kv(c0 + 1.5, 47, 'CONTRATANTE:', 'UNIÃO ENGENHARIA E ARQUITETURA LTDA'); kv(c0 + 1.5, 41, 'ENDEREÇO:', ''); kv(c0 + 1.5, 35, 'COMPLEMENTO:', 'CNH · OMEGA OS 2026-5931')
kv(718.5, 35, 'LOTE:', ''); kv(741.5, 35, 'QUADRA:', ''); kv(c0 + 1.5, 29, 'CIDADE:', ''); kv(718.5, 29, 'ESTADO:', ''); kv(741.5, 29, 'FORMATO:', 'A1')
kv(c0 + 1.5, 23, 'REVISÃO:', '02'); kv(681.5, 23, 'UNIDADES:', 'COTAS cm · NÍVEIS m')
kv(cr + 1.5, 47, 'CPF/CNPJ:', ''); kv(cr + 1.5, 41, 'BAIRRO:', '')
T((cr + 2, 35), 'RESPONSÁVEL TÉCNICO:', 2.0, 'CARIMBO', mid=True, bold=True)
T(((cr + c1) / 2, 29.5), 'ADEMILSON FIGUEIREDO GOMES', 2.0, 'CARIMBO', 'C', mid=True, bold=True)
T(((cr + c1) / 2, 24), 'CREA-MG 229.868/D', 2.0, 'CARIMBO', 'C', mid=True)
kv(c0 + 1.5, 15.5, 'CONTEÚDO:', 'LOCAÇÃO E FUNDAÇÃO DO GUINDASTE — B1 · T1')
T((801.5, 17.5), 'DATA: 18/12/2026', 2.0, 'CARIMBO', mid=True); T((801.5, 13.3), 'FOLHA: 01/01', 2.0, 'CARIMBO', mid=True, bold=True)
L((c0 + 8, 103), (c1 - 8, 103), 'CARIMBO', .15)
LOGO = (700, 106, 80, 80 * 142 / 592)
LOGO2 = (684, 66.5, 112, 112 * 421 / 1445)
if os.environ.get('DXF_LOGO_TEXT'):
    T((c0 + 90, 115), 'ENGENHAR', 6.0, 'CARIMBO', 'C', mid=True, bold=True)
    T((c0 + 90, 86), 'UNIÃO ENGENHARIA', 6.0, 'CARIMBO', 'C', mid=True, bold=True); T((c0 + 90, 76), 'E ARQUITETURA LTDA', 3.5, 'CARIMBO', 'C', mid=True)

englib.P = P
to_dxf(sys.argv[1])
to_svg(sys.argv[2])
s = open(sys.argv[2]).read()
s = s.replace('Liberation Sans Narrow, DejaVu Sans Condensed, Arial Narrow, sans-serif', 'Liberation Sans, Arial, sans-serif')
def imgtag(fn, lg):
    b = base64.b64encode(open(os.path.join(HERE, fn), 'rb').read()).decode()
    return '<image x="%.2f" y="%.2f" width="%.2f" height="%.2f" href="data:image/png;base64,%s"/>' % (lg[0], 594 - lg[1] - lg[3], lg[2], lg[3], b)
s = s.replace('</g></svg>', '</g>' + imgtag('logo_engenhar.png', LOGO) + imgtag('logo_uniao.png', LOGO2) + '</svg>')
open(sys.argv[2], 'w').write(s)
print('aco', {k_: round(v, 2) for k_, v in tot.items()}, 'kg', round(pk, 1), 'vol', round(vol, 2))
