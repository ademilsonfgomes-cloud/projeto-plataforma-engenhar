# Quadros 2D do vídeo no formato vertical 9:16 (1080x1920) para Instagram Stories
# Área útil: textos entre y = 270 e y = 1620 (topo e rodapé ficam livres para a interface do Stories)
import os, sys
from PIL import Image, ImageDraw, ImageFilter
import slides as S
from slides import F, seg, ease, card, fit, blend, NAVY, GREY, ACC, OK, LE, LU

W, H, FPS = 1080, 1920, 30
OUT = S.OUT

def base(): return Image.new('RGB', (W, H), S.BG)
def wrap(d, txt, f, maxw):
    out, cur = [], ''
    for w in txt.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out
def header(im, ttl, sub=None):
    d = ImageDraw.Draw(im); y = 270
    for l in wrap(d, ttl, F(52, 'Bold'), 960): d.text((60, y), l, font=F(52, 'Bold'), fill=NAVY); y += 62
    if sub:
        y += 8
        for l in wrap(d, sub, F(30), 960): d.text((62, y), l, font=F(30), fill=GREY); y += 40
    return y
def caption(im, txt):
    if not txt: return
    d = ImageDraw.Draw(im); f = F(40); ls = wrap(d, txt, f, 920)
    h = 52 * len(ls) + 52; y1 = H - 300; y0 = y1 - h
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((40, y0, W - 40, y1), 18, fill=(10, 20, 40, 205))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    for i, l in enumerate(ls):
        w = d.textlength(l, font=f); d.text(((W - w) / 2, y0 + 24 + i * 52), l, font=f, fill='white')
def ctext(d, y, s, f, c):
    w = d.textlength(s, font=f); d.text(((W - w) / 2, y), s, font=f, fill=c)

def intro(t):
    im = base(); a = seg(t, .2, 1.2)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); card(lay, (60, 300 + int(30 * (1 - a)), 1020, 560 + int(30 * (1 - a))), 18)
    le = fit(LE, 380, 110); lu = fit(LU, 380, 120); yy = 300 + int(30 * (1 - a))
    lay.paste(le, (100, yy + (260 - le.height) // 2), le); lay.paste(lu, (980 - lu.width, yy + (260 - lu.height) // 2), lu)
    ImageDraw.Draw(lay).line([(540, yy + 50), (540, yy + 210)], fill=(200, 205, 215), width=3)
    blend(im, lay, (0, 0), a)
    b = seg(t, 1.0, 2.0); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ctext(ld, 650, 'PROJETO DE FUNDAÇÃO', F(32, 'SemiBold'), ACC)
    ctext(ld, 705, 'Guindaste de coluna', F(76, 'Bold'), NAVY); ctext(ld, 795, '1 t — CNH', F(76, 'Bold'), NAVY)
    ctext(ld, 920, 'Bloco B1 120×120×120 cm', F(36), GREY); ctext(ld, 968, 'sobre tubulão T1 Ø80 · profundidade 3,20 m', F(36), GREY)
    blend(im, lay, (0, int(20 * (1 - b))), b)
    c = seg(t, 1.8, 2.8); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ctext(ld, 1080, 'Contratante', F(30, 'SemiBold'), ACC)
    ctext(ld, 1124, 'União Engenharia e Arquitetura Ltda', F(38, 'SemiBold'), NAVY)
    ctext(ld, 1186, 'Equipamento: Omega Cranes · OS 2026-5931', F(30), GREY)
    ctext(ld, 1228, 'Prancha FUND-01 · revisão 01', F(30), GREY)
    blend(im, lay, (0, 0), c)
    caption(im, 'Programa de Fundações Engenhar' if t > 2.6 else '')
    return im

def flow(t):
    im = base(); y0 = header(im, 'Programa de Fundações Engenhar', 'Do layout do fabricante à prancha executiva') + 40
    ch, gap = 160, 34
    for i, (tt, ds) in enumerate(S.STEPS):
        a = seg(t, .5 + i * .8, 1.2 + i * .8)
        if a <= 0: continue
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = y0 + i * (ch + gap); ld = ImageDraw.Draw(lay)
        card(lay, (60, y, 1020, y + ch), 16); ld.rounded_rectangle((60, y, 70, y + ch), 4, fill=ACC)
        ld.ellipse((100, y + ch // 2 - 44, 188, y + ch // 2 + 44), fill=ACC)
        s = str(i + 1); f = F(48, 'Bold'); w = ld.textlength(s, font=f); ld.text((144 - w / 2, y + ch // 2 - 30), s, font=f, fill='white')
        ld.text((220, y + 26), tt, font=F(38, 'Bold'), fill=NAVY)
        ld.text((220, y + 84), ' '.join(ds), font=F(26), fill=GREY) if ld.textlength(' '.join(ds), font=F(26)) < 780 else \
            [ld.text((220, y + 78 + k * 32), l, font=F(26), fill=GREY) for k, l in enumerate(ds)]
        if i < len(S.STEPS) - 1:
            ld.polygon([(144 - 16, y + ch + 6), (144 + 16, y + ch + 6), (144, y + ch + gap - 6)], fill=ACC)
        blend(im, lay, (0, int(24 * (1 - a))), a)
    caption(im, 'Neste projeto: talha de 1 t na ponta da lança de 5,00 m' if t > 4.6 else 'Fluxo de trabalho do programa')
    return im

def chart(k, ttl, cap):
    ci = fit(S.CHI[k], 1000, 820)
    t1, t2 = ttl.split(' — ', 1)
    def fn(t):
        im = base(); y0 = header(im, t2, t1 + ' · memória de cálculo')
        z = 1 + .03 * seg(t, 0, 4.5); c2 = ci.resize((int(ci.width * z), int(ci.height * z)), Image.LANCZOS)
        cx = W // 2; cy = (y0 + 1440) // 2
        card(im, (cx - c2.width // 2 - 20, cy - c2.height // 2 - 24, cx + c2.width // 2 + 20, cy + c2.height // 2 + 24), 16)
        r = seg(t, .15, 1.6); cw = max(1, int(c2.width * r))
        im.paste(c2.crop((0, 0, cw, c2.height)), (cx - c2.width // 2, cy - c2.height // 2))
        caption(im, cap if t > 1.0 else '')
        return im
    return fn

def verif(t):
    im = base(); y0 = header(im, 'Resumo das verificações', 'Com impacto ψ = 1,15 (NBR 8400) e γf = 1,4') + 30
    rh = 112
    card(im, (40, y0, 1040, y0 + rh * len(S.VER) + 24), 16, top=ACC)
    for i, (a, b, c) in enumerate(S.VER):
        al = seg(t, .4 + i * .42, .8 + i * .42)
        if al <= 0: continue
        y = y0 + 20 + i * rh
        lay = Image.new('RGBA', (W, rh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        if i: ld.line([(70, 2), (1010, 2)], fill=(225, 229, 236), width=2)
        ld.text((70, 16), a, font=F(32, 'SemiBold'), fill=NAVY)
        ld.text((70, 60), b + '   ≤   ' + c, font=F(28), fill=GREY)
        ld.rounded_rectangle((895, 30, 1005, 78), 10, fill=OK); f = F(28, 'Bold')
        w = ld.textlength('OK', font=f); ld.text((950 - w / 2, 36), 'OK', font=f, fill='white')
        blend(im, lay, (0, y), al)
    caption(im, 'Todas as verificações atendidas' if t > 3.9 else '')
    return im

def prancha(t):
    im = base(); y0 = header(im, 'Prancha FUND-01 · revisão 01', 'Locação · tubulão T1 · bloco B1 · notas · aço e quantitativos')
    V = S.VIEWS
    for (ta, va), (tb, vb) in zip(V, V[1:]):
        if ta <= t <= tb: v = S.lerp(va, vb, ease((t - ta) / (tb - ta))); break
    else: v = V[-1][1]
    aw, ah = 1000, 900; ax, ay = 40, y0 + 50
    x0, y_0, x1, y1 = v; s = min(aw / (x1 - x0), ah / (y1 - y_0))
    cx, cy = (x0 + x1) / 2, (y_0 + y1) / 2; cw, chh = aw / s, ah / s
    box = (cx - cw / 2, cy - chh / 2, cx + cw / 2, cy + chh / 2)
    crop = S.PR.crop(tuple(int(round(b)) for b in box)).resize((aw, ah), Image.LANCZOS if s < .5 else Image.BICUBIC)
    card(im, (ax - 10, ay - 10, ax + aw + 10, ay + ah + 10), 10); im.paste(crop, (ax, ay))
    caps = [(0, 'Prancha executiva em PDF e DWG — formato A1'), (3.0, 'Tubulão T1: N1 10Ø12,5 com ganchos de 30 cm, estribos N2 e anéis N5'),
            (6.4, 'Bloco B1: estribos N3, costelas N4 e chumbadores M30')]
    c = ''
    for a, x in caps:
        if t >= a: c = x
    caption(im, c)
    return im

PGV = None
def memoria(t):
    global PGV
    if PGV is None: PGV = [fit(p, 640, 900) for p in S.PG]
    im = base(); y0 = header(im, 'Memória de cálculo', 'Revisão 01 · 10 páginas')
    for i, p in enumerate(PGV):
        a = seg(t, .3 + i * .45, 1.1 + i * .45)
        if a <= 0: continue
        x = 70 + i * 150; y = y0 + 50 + i * 70 + int(40 * (1 - a))
        sh = Image.new('RGBA', (p.width + 40, p.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle((20, 24, p.width + 20, p.height + 24), fill=(0, 0, 0, 70)); sh = sh.filter(ImageFilter.GaussianBlur(10))
        blend(im, sh, (x - 20, y - 20), a); blend(im, p, (x, y), a)
    caption(im, 'Normas, ações, esforços, gráficos, verificações e quantitativos' if t > 1.2 else '')
    return im

def fim(t):
    im = base(); a = seg(t, .2, 1.2)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    le = fit(LE, 600, 170); card(lay, ((W - le.width) // 2 - 50, 400, (W + le.width) // 2 + 50, 430 + le.height + 30), 18)
    lay.paste(le, ((W - le.width) // 2, 430), le)
    ctext(ld, 700, 'Programa de Fundações', F(60, 'Bold'), NAVY); ctext(ld, 775, 'Engenhar', F(60, 'Bold'), NAVY)
    ctext(ld, 890, 'Responsável técnico', F(30, 'SemiBold'), ACC)
    ctext(ld, 934, 'Ademilson Figueiredo Gomes', F(40, 'SemiBold'), NAVY); ctext(ld, 990, 'CREA-MG 229.868/D', F(34), GREY)
    blend(im, lay, (0, 0), a)
    b = seg(t, 1.2, 2.2); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.line([(W // 2 - 260, 1100), (W // 2 + 260, 1100)], fill=(190, 196, 208), width=2)
    ctext(ld, 1140, 'Contratante', F(30, 'SemiBold'), ACC)
    lu = fit(LU, 520, 160); lay.paste(lu, ((W - lu.width) // 2, 1200), lu)
    blend(im, lay, (0, 0), b)
    return im

def save(name, dur, fn):
    d = os.path.join(OUT, 'vfr_' + name); os.makedirs(d, exist_ok=True)
    for i in range(int(round(dur * FPS))): fn(i / FPS).save(os.path.join(d, 'f%05d.jpg' % i), quality=92)
    print(name)

JOBS = [('01_intro', 5, intro), ('02_fluxo', 7, flow)] + \
       [('%02d_%s' % (5 + i, c[0]), 4.5, chart(*c)) for i, c in enumerate(S.CH)] + \
       [('10_verif', 6.5, verif), ('11_prancha', 9.5, prancha), ('12_memoria', 5, memoria), ('13_fim', 5, fim)]
if __name__ == '__main__':
    only = sys.argv[1:]
    for n, d, f in JOBS:
        if not only or any(o in n for o in only): save(n, d, f)
