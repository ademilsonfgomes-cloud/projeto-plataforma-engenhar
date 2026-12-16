import math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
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

# ---------------- exportacao ----------------
LAYERS = {'FORMA': 7, 'EIXO': 8, 'COTAS': 4, 'TEXTO': 7, 'TITULO': 7, 'ARMACAO': 1, 'ARMACAO2': 6, 'ESTRIBO': 3,
          'HACHURA': 9, 'TABELA': 7, 'CARIMBO': 7, 'MOLDURA': 7, 'PERSP': 8}
SVGC = {'FORMA': '#000', 'EIXO': '#777', 'COTAS': '#0a5a8a', 'TEXTO': '#000', 'TITULO': '#000', 'ARMACAO': '#c00000',
        'ARMACAO2': '#b0007a', 'ESTRIBO': '#007a1f', 'TABELA': '#000', 'CARIMBO': '#000', 'MOLDURA': '#000', 'PERSP': '#888'}

def to_dxf(fn):
    import os as _os; doc = ezdxf.new(_os.environ.get('DXFVER', 'R2010'), setup=True, units=4); msp = doc.modelspace()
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
