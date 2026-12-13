import sys, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from englib import *
import englib
KGM = {6.3: .245, 8: .395, 10: .617, 12.5: .963}
def circ(c, r, ly='FORMA', w=.25, dash=False):
    PL([(c[0] + r * math.cos(2 * math.pi * i / 72), c[1] + r * math.sin(2 * math.pi * i / 72)) for i in range(72)], ly, w, True, dash)
def fmt(v, n=2): return ('%.*f' % (n, v)).replace('.', ',')
def lab(p, q, s, h=2.3, ly='TEXTO', al='L'):  # chamada com linha
    L(p, q, 'COTAS', .13); T((q[0] + (1 if al == 'L' else -1), q[1]), s, h, ly, al, mid=True)

# ======================= MOLDURA =======================
PL([(0, 0), (W, 0), (W, H), (0, H)], 'MOLDURA', .18, True)
PL([(25, 10), (831, 10), (831, 584), (25, 584)], 'MOLDURA', .7, True)

# ======================= 1) CORTE GERAL 1:20 =======================
v = V(110, 520, 20)
title((110, 568), 'CORTE GERAL — BLOCO B1 + TUBULAO T1', '(ESC. 1:20)', 120)
blk = [(-60, 0), (60, 0), (60, -120), (40, -120), (40, -320), (-40, -320), (-40, -120), (-60, -120)]
FILL([v(p) for p in blk], 'HACHURA', .93); PL([v(p) for p in blk], 'FORMA', .5, True)
for sx in (-1, 1):  # terreno
    L(v((sx * 60, 0)), v((sx * 115, 0)), 'FORMA', .35)
    for i in range(6):
        x0 = sx * (64 + i * 9); L(v((x0, 0)), v((x0 + sx * 7, -7)), 'HACHURA', .13)
    PL([v((sx * 40, -120)), v((sx * 60, -120)), v((sx * 60, -125)), v((sx * 40, -125))], 'FORMA', .18, True)
    FILL([v((sx * 40, -120)), v((sx * 60, -120)), v((sx * 60, -125)), v((sx * 40, -125))], 'HACHURA', .75)
T(v((-114, 3)), 'PISO ±0,00', 2.2)
# placa, graute e coluna
PL([v((-50, 0)), v((50, 0)), v((50, 4)), v((-50, 4))], 'FORMA', .25, True)
PL([v((-50, 4)), v((50, 4)), v((50, 7)), v((-50, 7))], 'PERSP', .35, True)
PL([v((-20, 7)), v((-20, 32)), v((20, 32)), v((20, 7))], 'PERSP', .35)
T(v((0, 22)), 'COLUNA', 2.0, 'PERSP', 'C', mid=True)
lab(v((50, 5.5)), v((90, 26)), 'graute nao retratil 3 a 5 cm', 2.0)
lab(v((40, 2)), v((90, 18)), 'placa base 100x100 (fabricante)', 2.0)
for x in (-45, 0, 45):
    L(v((x, 12)), v((x, -65)), 'PERSP', .5); L(v((x - 5, -65)), v((x + 5, -65)), 'PERSP', .7)
lab(v((45, -30)), v((90, -30)), '8 chumbadores M30 (fabricante)', 2.1)
T((v((90, -30))[0] + 1, v((90, -30))[1] - 4), 'embutimento 65 cm', 2.0)
# armaduras do bloco
L(v((-55, -90)), v((-55, -115)), 'ARMACAO', .45); L(v((-55, -115)), v((55, -115)), 'ARMACAO', .45); L(v((55, -115)), v((55, -90)), 'ARMACAO', .45)
L(v((-55, -30)), v((-55, -5)), 'ARMACAO', .45); L(v((-55, -5)), v((55, -5)), 'ARMACAO', .45); L(v((55, -5)), v((55, -30)), 'ARMACAO', .45)
for i in range(7):
    y = -20 - i * 14.5; L(v((-55, y)), v((55, y)), 'ESTRIBO', .25, True)
lab(v((30, -5)), v((90, -10)), 'B1-N2  Ø10 c/15', 2.2, 'ARMACAO')
lab(v((52, -62)), v((90, -55)), 'B1-N3  Ø8 c/15', 2.2, 'ESTRIBO')
lab(v((30, -115)), v((90, -110)), 'B1-N1  Ø10 c/15', 2.2, 'ARMACAO')
# armaduras do tubulao
for x in (-34, -20, 20, 34): L(v((x, -315)), v((x, -8)), 'ARMACAO2', .4)
for x, d in ((-34, -1), (34, 1)): L(v((x, -8)), v((x - d * 14, -8)), 'ARMACAO2', .4)
ys = [-125 - 10 * i for i in range(10)] + [-225 - 20 * i for i in range(5)]
for y in ys: L(v((-35, y)), v((35, y)), 'ESTRIBO', .25)
for y in (-170, -270): L(v((-31, y)), v((31, y)), 'ARMACAO', .5)
lab(v((-34, -250)), v((-75, -250)), 'T1-N1  10 Ø12,5', 2.2, 'ARMACAO2', 'R')
lab(v((35, -150)), v((80, -150)), 'T1-N2  Ø6,3 c/10', 2.2, 'ESTRIBO')
lab(v((35, -255)), v((80, -255)), 'T1-N2  Ø6,3 c/20', 2.2, 'ESTRIBO')
lab(v((31, -170)), v((80, -185)), 'T1-N3  anel Ø10', 2.2, 'ARMACAO')
# cotas e niveis
dim(v((-60, 0)), v((60, 0)), 22, '120')
dim(v((-40, -320)), v((40, -320)), -8, 'Ø80')
dim(v((-60, -120)), v((-60, 0)), 8, '120')
dim(v((-40, -320)), v((-40, -120)), 18, '200')
dim(v((-60, -320)), v((-60, 0)), 22, '320')
T(v((62, -126)), '-1,20', 2.2); T(v((42, -326)), '-3,20  FUNDO (sem base alargada)', 2.2)
for s, y in (('A', -280), ('A', -280)): pass
L(v((-46, -280)), v((46, -280)), 'EIXO', .25, True); T(v((-50, -280)), 'A', 3.2, al='R', bold=True, mid=True); T(v((50, -280)), 'A', 3.2, bold=True, mid=True)

# ======================= ESFORCOS / SOLO =======================
ex, ey = 540, 320
T((ex, ey), 'ESFORCOS NO TOPO DO BLOCO (base da coluna)', 3.0, 'TITULO', bold=True)
for i, s in enumerate([
    'Guindaste de coluna Omega Cranes OS 2026-5931: 1 t, alcance 5,0 m, giro 270°.',
    'Servico (impacto ψ = 1,15):  N = 2,6 tf   M = 7,3 tf·m (qualquer direcao)',
    '                             H = 0,07 tf   Mt = 0,2 tf·m',
    'Calculo (γf = 1,4):  Md = 10,2 tf·m   (prova de carga 1,25 t: M = 7,7 tf·m)',
    'Solo adotado (sem sondagem): σadm = 2,0 kgf/cm², φ = 28°, γ = 1,8 tf/m³',
    'Tombamento (empuxo passivo): FS = 3,0 >= 2,0',
    'Tensao no fundo: σ = 1,91 kgf/cm² <= 2,0     Fuste: MRd = 18,3 >= Md = 10,2 tf·m']):
    T((ex, ey - 7 - i * 5.2), s, 2.3)

# ======================= NOTAS =======================
nx0, ny0 = 268, 360
T((nx0, ny0), 'NOTAS', 3.4, 'TITULO', bold=True)
notes = [
 '1. Medidas em cm, cotas de nivel em m. Concreto C25 (fck 25 MPa). Aco CA-50. Cobrimento 5 cm.',
 '2. Tubulao a ceu aberto, SEM base alargada. Antes de concretar, engenheiro inspeciona o fundo:',
 '    solo natural firme e sem agua. Havendo aterro, aprofundar o fuste ate o solo natural.',
 '3. Sem sondagem: parametros do solo adotados. Divergencias na escavacao devem ser comunicadas.',
 '4. Concretar fuste e bloco de uma vez (ou escarificar e limpar a junta antes de concretar o bloco).',
 '5. T1-N1 sobe do fundo do tubulao ate a malha superior do bloco, com gancho de 30 cm.',
 '6. Chumbadores M30 posicionados com gabarito do fabricante; conferir posicao, prumo e nivel.',
 '    Afastar as barras das malhas B1-N1/N2 o necessario para passar os chumbadores.',
 '7. Graute nao retratil sob a placa apos nivelar a coluna. Porca e contraporca nos chumbadores;',
 '    reapertar apos 30 dias de uso do guindaste.',
 '8. Carga cíclica (giro motorizado): nao liberar o equipamento antes de 28 dias de cura.']
for i, s in enumerate(notes): T((nx0, ny0 - 8 - i * 5.2), s, 2.25)

# ======================= 2) BLOCO B1 — PLANTA 1:20 =======================
vp = V(320, 470, 20)
title((320, 530), 'BLOCO B1 — PLANTA DE ARMACAO', '(ESC. 1:20)', 95)
PL([vp((-60, -60)), vp((60, -60)), vp((60, 60)), vp((-60, 60))], 'FORMA', .5, True)
circ(vp((0, 0)), 40 * vp.k, 'FORMA', .25, True)
PL([vp((-50, -50)), vp((50, -50)), vp((50, 50)), vp((-50, 50))], 'PERSP', .18, True, True)
pos = [-52.5 + 15 * i for i in range(8)]
for p in pos:
    L(vp((-55, p)), vp((55, p)), 'ARMACAO', .2); L(vp((p, -55)), vp((p, 55)), 'ARMACAO', .2)
for x in (-45, 0, 45):
    for y in (-45, 0, 45):
        if x or y: CI(vp((x, y)), 1.0, 'PERSP', True); CI(vp((x, y)), 2.0, 'PERSP', False)
for a in range(10):
    t = 2 * math.pi * a / 10; CI(vp((34 * math.cos(t), 34 * math.sin(t))), .55, 'ARMACAO2', True)
dim(vp((-60, 60)), vp((60, 60)), 8, '120')
dim(vp((-45, 60)), vp((0, 60)), 3.5, '45', 1.9); dim(vp((0, 60)), vp((45, 60)), 3.5, '45', 1.9)
dim(vp((-60, -60)), vp((-60, 60)), 8, '120')
dim(vp((60, 45)), vp((60, -45)), 5, '90', 1.9)
lab(vp((55, -37.5)), vp((80, -50)), 'B1-N1/N2  8 Ø10 c/15', 2.1, 'ARMACAO')
T((vp((80, -50))[0] + 1, vp((80, -50))[1] - 4), 'cada direcao', 2.0)
lab(vp((45, -45)), vp((80, -68)), 'chumbador M30', 2.1, 'PERSP')
lab(vp((-28, 28)), vp((-80, 75)), 'fuste Ø80 (T1)', 2.0, 'TEXTO', 'R')
T((320, 432), 'placa base 100x100 (tracejada) — eixo da coluna no centro do bloco', 2.0, al='C')
L((vp((-70, 0))[0], vp((-70, 0))[1]), vp((-62, 0)), 'EIXO', .25); T(vp((-72, 0)), 'B', 3.0, al='R', bold=True, mid=True)
L(vp((62, 0)), vp((70, 0)), 'EIXO', .25); T(vp((72, 0)), 'B', 3.0, bold=True, mid=True)

# ======================= 3) BLOCO B1 — CORTE B-B 1:20 =======================
vc = V(455, 500, 20)
title((455, 530), 'BLOCO B1 — CORTE B-B', '(ESC. 1:20)', 70)
PL([vc((-40, -140)), vc((-40, -120)), vc((-60, -120)), vc((-60, 0)), vc((60, 0)), vc((60, -120)), vc((40, -120)), vc((40, -140))], 'FORMA', .5)
brk(vc((-40, -140)), vc((40, -140)))
PL([vc((-55, -90)), vc((-55, -115)), vc((55, -115)), vc((55, -90))], 'ARMACAO', .45)
PL([vc((-55, -30)), vc((-55, -5)), vc((55, -5)), vc((55, -30))], 'ARMACAO', .45)
for p in pos: CI(vc((p, -113.8)), .5, 'ARMACAO', True); CI(vc((p, -6.2)), .5, 'ARMACAO', True)
for i in range(7):
    y = -20 - i * 14.5; L(vc((-56.5, y)), vc((56.5, y)), 'ESTRIBO', .3)
for x in (-34, -20, 20, 34): L(vc((x, -140)), vc((x, -8)), 'ARMACAO2', .35)
L(vc((-34, -8)), vc((-20, -8)), 'ARMACAO2', .35); L(vc((34, -8)), vc((20, -8)), 'ARMACAO2', .35)
for x in (-45, 45): L(vc((x, 10)), vc((x, -65)), 'PERSP', .45); L(vc((x - 5, -65)), vc((x + 5, -65)), 'PERSP', .6)
lab(vc((0, -5)), vc((70, 8)), 'N2', 2.4, 'ARMACAO'); lab(vc((56.5, -49)), vc((70, -45)), 'N3', 2.4, 'ESTRIBO')
lab(vc((0, -115)), vc((70, -100)), 'N1', 2.4, 'ARMACAO'); lab(vc((-34, -130)), vc((-70, -132)), 'T1-N1', 2.2, 'ARMACAO2', 'R')
dim(vc((-60, -120)), vc((-60, 0)), 7, '120'); dim(vc((-60, 0)), vc((60, 0)), 6, '120')

# ======================= 4) TUBULAO T1 — ARMACAO 1:25 =======================
vt = V(95, 268, 25)
title((95, 335), 'TUBULAO T1 — ARMACAO', '(ESC. 1:25)', 80)
PL([vt((-60, 0)), vt((-60, -5)), vt((-40, -5)), vt((-40, -205)), vt((40, -205)), vt((40, -5)), vt((60, -5)), vt((60, 0))], 'FORMA', .18, dash=True)
for x in (-34, -20, 20, 34): L(vt((x, 112)), vt((x, -200)), 'ARMACAO2', .4)
L(vt((-34, 112)), vt((-20, 112)), 'ARMACAO2', .4); L(vt((34, 112)), vt((20, 112)), 'ARMACAO2', .4)
L(vt((-60, 0)), vt((60, 0)), 'EIXO', .2, True); T(vt((62, 4)), 'fundo do bloco -1,20', 1.9, mid=True)
yy = [-10 - 10 * i for i in range(10)] + [-110 - 20 * i for i in range(5)]
for y in yy: L(vt((-35, y)), vt((35, y)), 'ESTRIBO', .25)
for y in (-55, -155): L(vt((-31, y)), vt((31, y)), 'ARMACAO', .5)
lab(vt((-34, -30)), vt((-70, -30)), 'N1  10 Ø12,5', 2.2, 'ARMACAO2', 'R')
lab(vt((35, -40)), vt((70, -40)), 'N2  Ø6,3 c/10 (10x)', 2.2, 'ESTRIBO')
lab(vt((35, -150)), vt((70, -150)), 'N2  Ø6,3 c/20 (5x)', 2.2, 'ESTRIBO')
lab(vt((31, -55)), vt((70, -70)), 'N3  anel Ø10 (2x)', 2.2, 'ARMACAO')
dim(vt((-40, -205)), vt((-40, -5)), 14, '200'); T(vt((0, 116)), 'gancho 30 sob a malha superior do bloco', 1.9, al='C')

# ======================= 5) TUBULAO T1 — PLANTA 1:20 e SECAO A-A 1:20 =======================
vq = V(205, 283, 20)
title((205, 335), 'TUBULAO T1 — PLANTA', '(ESC. 1:20)', 66)
PL([vq((-60, -60)), vq((60, -60)), vq((60, 60)), vq((-60, 60))], 'FORMA', .2, True, True)
circ(vq((0, 0)), 40 * vq.k, 'FORMA', .5)
L(vq((-70, 0)), vq((70, 0)), 'EIXO', .18, True); L(vq((0, -70)), vq((0, 70)), 'EIXO', .18, True)
dim(vq((-40, -60)), vq((40, -60)), -6, 'Ø80')
dim(vq((-60, 60)), vq((60, 60)), 5, '120 (bloco B1)', 1.9)
T(vq((0, 50)), 'eixo do tubulao = eixo da coluna', 1.9, al='C')
T(vq((0, -84)), 'tubulao centrado no bloco B1', 2.0, al='C')

vs = V(205, 178, 20)
title((205, 218), 'TUBULAO T1 — SECAO A-A', '(ESC. 1:20)', 66)
circ(vs((0, 0)), 40 * vs.k, 'FORMA', .5)
circ(vs((0, 0)), 35 * vs.k, 'ESTRIBO', .35)
for a in range(10):
    t = 2 * math.pi * a / 10; CI(vs((33.7 * math.cos(t), 33.7 * math.sin(t))), .62, 'ARMACAO2', True)
circ(vs((0, 0)), 31 * vs.k, 'ARMACAO', .25, True)
lab(vs((33.7 * math.cos(.31), 33.7 * math.sin(.31))), vs((60, 30)), 'N1  10 Ø12,5', 2.1, 'ARMACAO2')
lab(vs((35 * math.cos(-.5), 35 * math.sin(-.5))), vs((60, -25)), 'N2  Ø6,3', 2.1, 'ESTRIBO')
lab(vs((-31 * .7, -31 * .7)), vs((-60, -40)), 'N3  Ø10', 2.1, 'ARMACAO', 'R')
dim(vs((-40, -40)), vs((40, -40)), -4, 'Ø80')
T(vs((0, 0)), 'c = 5 cm', 2.0, al='C', mid=True)

# ======================= 6) QUADROS DE ACO =======================
def quadro(qx, qy, ttl, rows, sketches):
    T((qx + 143, qy + 2), ttl, 3.2, 'TITULO', 'C', bold=True)
    cw = [0, 16, 28, 40, 58, 78, 286]
    hd = ['POS.', 'Ø', 'QTD', 'C.UNIT', 'C.TOTAL', 'FORMA DA BARRA (cm)']
    rh0, rh = 7, 16
    ys = [qy - 4, qy - 4 - rh0] + [qy - 4 - rh0 - (j + 1) * rh for j in range(len(rows))]
    for j, y in enumerate(ys): L((qx, y), (qx + cw[-1], y), 'TABELA', .35 if j in (0, 1, len(ys) - 1) else .13)
    for x in cw: L((qx + x, ys[0]), (qx + x, ys[-1]), 'TABELA', .35 if x in (0, cw[-1]) else .13)
    for k, h in enumerate(hd): T((qx + (cw[k] + cw[k + 1]) / 2, qy - 4 - rh0 / 2), h, 2.1, 'TEXTO', 'C', mid=True, bold=True)
    for j, r in enumerate(rows):
        yc = ys[j + 1] - rh / 2
        for k, val in enumerate(r): T((qx + (cw[k] + cw[k + 1]) / 2, yc), val, 2.4, 'TEXTO', 'C', mid=True, bold=(k == 0))
        sketches[j](qx + cw[5] + 6, yc)
    return ys[-1]
def sk_U(up, s1='110', s2='25'):
    def f(x, y):
        h = 5 if up else -5; y0 = y - h / 2
        PL([(x, y0 + h), (x, y0), (x + 70, y0), (x + 70, y0 + h)], 'ARMACAO', .45)
        T((x + 35, y0 - (2.2 if up else -2.2)), s1, 2.1, al='C', mid=True); T((x - 2, y0 + h / 2), s2, 2.0, al='R', mid=True); T((x + 72, y0 + h / 2), s2, 2.0, mid=True)
        T((x + 90, y), 'em U, pernas para ' + ('cima' if up else 'baixo'), 2.0, mid=True)
    return f
def sk_est(x, y):
    PL([(x + 25, y - 5), (x + 35, y - 5), (x + 35, y + 5), (x + 25, y + 5)], 'ESTRIBO', .45, True)
    L((x + 25, y + 5), (x + 28, y + 2), 'ESTRIBO', .45); L((x + 25.6, y + 5), (x + 28.6, y + 2), 'ESTRIBO', .45)
    T((x + 30, y - 7.3), '110', 2.0, al='C', mid=True); T((x + 23, y), '110', 2.0, al='R', mid=True)
    T((x + 40, y), 'fechado, ganchos 10 a 135°', 2.0, mid=True)
def sk_long(x, y):
    PL([(x, y - 2), (x + 90, y - 2), (x + 90, y + 4)], 'ARMACAO2', .5)
    T((x + 45, y - 4.5), '305', 2.1, al='C', mid=True); T((x + 92, y + 1), '30', 2.0, mid=True)
    T((x + 105, y), 'gancho 90° no topo (dentro do bloco)', 2.0, mid=True)
def sk_circ(d, ly, txt):
    def f(x, y):
        circ((x + 30, y), 5.5, ly, .45); L((x + 30, y + 5.5), (x + 36, y + 5.5), ly, .45)
        T((x + 40, y), txt, 2.0, mid=True)
    return f
rB = [['N1', '10', '16', '160', fmt(16 * 1.6), ], ['N2', '10', '16', '160', fmt(16 * 1.6)], ['N3', '8', '7', '460', fmt(7 * 4.6)]]
yB = quadro(540, 568, 'QUADRO DE ACO — BLOCO B1 (CA-50)', rB, [sk_U(True), sk_U(False), sk_est])
rT = [['N1', '12,5', '10', '335', fmt(10 * 3.35)], ['N2', '6,3', '15', '250', fmt(15 * 2.5)], ['N3', '10', '2', '235', fmt(2 * 2.35)]]
yT = quadro(540, yB - 12, 'QUADRO DE ACO — TUBULAO T1 (CA-50)', rT,
            [sk_long, sk_circ(70, 'ESTRIBO', 'circular Ø70 externo, traspasse 30 — 10 c/10 + 5 c/20'),
             sk_circ(65, 'ARMACAO', 'anel de montagem Ø65, traspasse 30 — amarrar por dentro de N1')])
tot = {6.3: 15 * 2.5, 8: 7 * 4.6, 10: 32 * 1.6 + 2 * 2.35, 12.5: 10 * 3.35}
ry = yT - 9
T((540, ry), 'RESUMO DO ACO (B1 + T1)', 3.0, 'TITULO', bold=True)
tk = 0
for i, d in enumerate(sorted(tot)):
    kg = tot[d] * KGM[d] * 1.1; tk += kg
    T((540, ry - 7 - i * 5.2), 'Ø%s' % fmt(d, 1).replace(',0', ''), 2.4); T((565, ry - 7 - i * 5.2), '%s m' % fmt(tot[d], 1), 2.4); T((595, ry - 7 - i * 5.2), '%s kg' % fmt(kg, 1), 2.4)
T((540, ry - 7 - 4 * 5.2 - 1), 'TOTAL (+10%)', 2.6, bold=True); T((595, ry - 7 - 4 * 5.2 - 1), '%s kg' % fmt(tk, 1), 2.6, bold=True)
cx0 = 650
T((cx0, ry), 'CONCRETO C25 / FORMA', 3.0, 'TITULO', bold=True)
for i, s in enumerate(['Bloco B1: 1,20 x 1,20 x 1,20 = 1,73 m³', 'Tubulao T1: Ø80 x 2,00 m = 1,01 m³', 'Total concreto C25 ≈ 2,74 m³',
                       'Lastro concreto magro e=5 cm ≈ 0,07 m³', 'Forma do bloco ≈ 5,8 m²']):
    T((cx0, ry - 7 - i * 5.2), s, 2.4, bold=(i == 2))

# ======================= CARIMBO =======================
bx0, by0, bx1, by1 = 656, 10, 831, 100
PL([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], 'CARIMBO', .5, True)
for y in (82, 62, 44, 28): L((bx0, y), (bx1, y), 'CARIMBO', .25)
L((760, 10), (760, 28), 'CARIMBO', .25); L((800, 10), (800, 28), 'CARIMBO', .25)
T((bx0 + 3, 96), 'PROJETO ESTRUTURAL — FUNDACAO', 2.0); T((bx0 + 3, 88), 'GUINDASTE DE COLUNA 1 t — CNH', 4.0, bold=True)
T((bx0 + 3, 78), 'CONTEUDO', 2.0)
T((bx0 + 3, 72), 'BLOCO B1 120x120x120 + TUBULAO T1 Ø80 (prof. 3,20 m):', 2.5, bold=True)
T((bx0 + 3, 66.5), 'CORTE GERAL, PLANTAS, CORTES, ARMACAO E QUADROS DE ACO', 2.5, bold=True)
T((bx0 + 3, 58), 'RESPONSAVEL TECNICO', 2.0)
T((bx0 + 3, 51), 'ADEMILSON FIGUEIREDO GOMES', 3.0, bold=True); T((bx0 + 3, 47), 'CREA-MG 229.868/D', 2.4)
L((bx0 + 100, 48), (bx1 - 5, 48), 'CARIMBO', .18); T(((bx0 + 100 + bx1 - 5) / 2, 45.5), 'assinatura', 1.8, al='C')
T((bx0 + 3, 40), 'OBSERVACAO', 2.0); T((bx0 + 3, 33.5), 'Equipamento Omega Cranes — OS 2026-5931 (layout 16/09/2026).', 2.2)
T((bx0 + 3, 24), 'ESCALAS', 2.0); T((bx0 + 3, 16), 'INDICADAS · A1', 3.0, bold=True)
T((763, 24), 'DATA', 2.0); T((763, 16), 'DEZ/2026', 3.0, bold=True)
T((803, 24), 'PRANCHA', 2.0); T((815, 14), 'FUND-01', 3.6, al='C', bold=True)

englib.P = P
to_dxf(sys.argv[1]); to_svg(sys.argv[2])
print('aco', {k: round(v, 2) for k, v in tot.items()}, 'kg', round(tk, 1))
