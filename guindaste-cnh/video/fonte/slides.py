# Gera os quadros 2D do vídeo de apresentação (1920x1080, 30 fps)
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pymupdf

W, H, FPS = 1920, 1080, 30
REPO = '/home/user/projeto-plataforma-engenhar/guindaste-cnh'
OUT = os.path.dirname(os.path.abspath(__file__))
BG = (223, 230, 236); NAVY = (19, 33, 58); GREY = (52, 70, 95); ACC = (72, 72, 200)
C1 = (37, 125, 224); C2 = (244, 114, 48); OK = (22, 140, 70)
FD = '/usr/share/fonts/opentype/inter/'
def F(sz, w='Regular'): return ImageFont.truetype(FD + 'Inter-%s.otf' % w, sz)

def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))

def base():
    im = Image.new('RGB', (W, H), BG); return im
def header(im, ttl, sub=None, a=1.):
    d = ImageDraw.Draw(im)
    d.text((60, 46), ttl, font=F(46, 'Bold'), fill=NAVY)
    if sub: d.text((62, 110), sub, font=F(28), fill=GREY)
def caption(im, txt):
    if not txt: return
    ov = Image.new('RGBA', (W, 120), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for y in range(120):
        k = min(1, y / 42); od.line([(0, y), (W, y)], fill=(10, 20, 40, int(.78 * 255 * k)))
    im.paste(ov, (0, H - 120), ov)
    d = ImageDraw.Draw(im); f = F(38)
    w = d.textlength(txt, font=f); d.text(((W - w) / 2, H - 34 - 40), txt, font=f, fill='white')
def card(im, box, r=14, fill='white', top=None):
    d = ImageDraw.Draw(im); d.rounded_rectangle(box, r, fill=fill)
    if top: d.rounded_rectangle((box[0], box[1], box[2], box[1] + 8), 4, fill=top)
def fit(img, w, h):
    s = min(w / img.width, h / img.height); return img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
def blend(im, layer, pos, a):
    if a <= 0: return
    layer = layer.convert('RGBA')
    if a < 1:
        al = layer.split()[3].point(lambda v: int(v * a)); layer.putalpha(al)
    im.paste(layer, pos, layer)

LE = Image.open(REPO + '/logo_engenhar.png').convert('RGBA')
LE.putdata([(r, g, b, 0) if min(r, g, b) > 238 else (r, g, b, a) for r, g, b, a in LE.getdata()])
LU = Image.open(REPO + '/logo_uniao.png').convert('RGBA')

def save(seg_name, dur, fn):
    d = os.path.join(OUT, 'fr_' + seg_name); os.makedirs(d, exist_ok=True)
    n = int(round(dur * FPS))
    for i in range(n):
        fn(i / FPS).save(os.path.join(d, 'f%05d.jpg' % i), quality=92)
    print(seg_name, n)

# ---------- 1. abertura ----------
def intro(t):
    im = base(); d = ImageDraw.Draw(im)
    a = seg(t, .2, 1.2); y0 = int(30 * (1 - a))
    cw, ch = 1100, 250; cx = (W - cw) // 2; cy = 150 + y0
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); card(lay, (cx, cy, cx + cw, cy + ch), 18)
        le = fit(LE, 400, 120); lu = fit(LU, 430, 140)
        lay.paste(le, (cx + 90, cy + (ch - le.height) // 2), le); lay.paste(lu, (cx + cw - 90 - lu.width, cy + (ch - lu.height) // 2), lu)
        ImageDraw.Draw(lay).line([(cx + cw // 2, cy + 50), (cx + cw // 2, cy + ch - 50)], fill=(200, 205, 215), width=3)
        blend(im, lay, (0, 0), a)
    b = seg(t, 1.0, 2.0)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    def ctext(y, s, f, c):
        w = ld.textlength(s, font=f); ld.text(((W - w) / 2, y), s, font=f, fill=c)
    ctext(470, 'PROJETO DE FUNDAÇÃO', F(30, 'SemiBold'), ACC)
    ctext(520, 'Guindaste de coluna 1 t — CNH', F(78, 'Bold'), NAVY)
    ctext(630, 'Bloco B1 120×120×120 cm sobre tubulão T1 Ø80 · profundidade 3,20 m', F(34), GREY)
    blend(im, lay, (0, int(20 * (1 - b))), b)
    c = seg(t, 1.8, 2.8)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ctext(735, 'Contratante: União Engenharia e Arquitetura Ltda', F(32, 'SemiBold'), NAVY)
    ctext(785, 'Equipamento: Omega Cranes · OS 2026-5931 · prancha FUND-01 rev. 01', F(28), GREY)
    blend(im, lay, (0, 0), c)
    caption(im, 'Programa de Fundações Engenhar' if t > 2.6 else '')
    return im

# ---------- 2. fluxo do programa ----------
STEPS = [('Dados do fabricante', ['Layout Omega OS 2026-5931', 'pesos, geometria, placa base']),
         ('Esforços na base', ['N, M e H · estático, com', 'impacto ψ = 1,15 e ELU']),
         ('Verificações', ['solo, tombamento, chumbadores,', 'fuste e bloco de coroamento']),
         ('Detalhamento', ['armaduras N1 a N5, dobramento', 'e quantitativos']),
         ('Entregáveis', ['prancha em PDF e DWG', '+ memória de cálculo'])]
def flow(t):
    im = base(); header(im, 'Programa de Fundações Engenhar', 'Do layout do fabricante à prancha executiva — cálculo, desenho e memória integrados')
    n = len(STEPS); cw, ch, gap = 332, 380, 34; x0 = (W - (n * cw + (n - 1) * gap)) // 2; y = 330
    for i, (tt, ds) in enumerate(STEPS):
        a = seg(t, .5 + i * .8, 1.2 + i * .8)
        if a <= 0: continue
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = x0 + i * (cw + gap)
        card(lay, (x, y, x + cw, y + ch), 16, top=ACC); ld = ImageDraw.Draw(lay)
        ld.ellipse((x + cw // 2 - 48, y + 50, x + cw // 2 + 48, y + 146), fill=ACC)
        s = str(i + 1); f = F(52, 'Bold'); w = ld.textlength(s, font=f); ld.text((x + cw / 2 - w / 2, y + 66), s, font=f, fill='white')
        f = F(32, 'Bold'); w = ld.textlength(tt, font=f); ld.text((x + cw / 2 - w / 2, y + 185), tt, font=f, fill=NAVY)
        for k, l in enumerate(ds):
            f = F(21); w = ld.textlength(l, font=f); ld.text((x + cw / 2 - w / 2, y + 250 + k * 36), l, font=f, fill=GREY)
        if i < n - 1:
            ax = x + cw + 6; ay = y + ch // 2
            ld.polygon([(ax, ay - 16), (ax + 30, ay), (ax, ay + 16)], fill=ACC)
        blend(im, lay, (0, int(24 * (1 - a))), a)
    caption(im, 'Neste projeto: talha de 1 t na ponta da lança de 5,00 m' if t > 4.6 else 'Fluxo de trabalho do programa')
    return im

# ---------- 3. gráficos ----------
CH = [('g_lanca', 'Gráfico 1 — Momento na lança e na coluna', 'Momento na base da coluna: 71,6 kN·m em serviço · 100,3 kN·m no ELU'),
      ('g_chumb', 'Gráfico 2 — Tração nos chumbadores M30', 'Tração máxima no ELU 49,2 kN ≤ Ft,Rd 157 kN — momento em qualquer direção'),
      ('g_solo', 'Gráfico 3 — Esforços ao longo do tubulão', 'Rotação em z0 = 2,19 m · momento no fuste 100,3 kN·m ≤ MRd 183 kN·m'),
      ('g_fs', 'Gráfico 4 — Segurança ao tombamento × profundidade', 'Com 3,20 m: FS = 6,08 (Broms) e FS = 1,76 (Rankine 2D, limite inferior)'),
      ('g_aco', 'Gráfico 5 — Peso de aço por posição', 'Aço CA-50: 102,0 kg sem perdas · 112,2 kg com perdas · concreto 2,73 m³')]
CHI = {k: Image.open(REPO + '/memoria/%s.png' % k).convert('RGB') for k, _, _ in CH}
def chart(k, ttl, cap):
    img = CHI[k]; ci = fit(img, 1640, 760)
    def fn(t):
        im = base(); header(im, ttl, 'Memória de cálculo · fundação do guindaste')
        z = 1 + .035 * seg(t, 0, 4.5)
        c2 = ci.resize((int(ci.width * z), int(ci.height * z)), Image.LANCZOS)
        cx, cy = W // 2, 175 + 395
        bx = (cx - c2.width // 2 - 30, cy - c2.height // 2 - 24, cx + c2.width // 2 + 30, cy + c2.height // 2 + 24)
        card(im, bx, 16)
        r = seg(t, .15, 1.6)  # revela da esquerda para a direita
        cw = max(1, int(c2.width * r)); im.paste(c2.crop((0, 0, cw, c2.height)), (cx - c2.width // 2, cy - c2.height // 2))
        caption(im, cap if t > 1.0 else '')
        return im
    return fn

# ---------- 4. verificações ----------
VER = [('Tração no chumbador (ELU)', '49,2 kN', '157 kN'),
       ('Tensão no fundo do tubulão', '1,92 kgf/cm²', '2,00 kgf/cm²'),
       ('Tombamento — Broms', '71,6 kN·m', '436 kN·m · FS 6,08 ≥ 2,0'),
       ('Tombamento — Rankine 2D (limite inferior)', '71,6 kN·m', '126 kN·m · FS 1,76 ≥ 1,5'),
       ('Flexão do fuste', '100,3 kN·m', '183 kN·m'),
       ('Cisalhamento do fuste', '74,9 kN', '355 kN'),
       ('Suspensão no bloco', '2,34 cm²', '6,28 cm²'),
       ('Ancoragem de N1 no bloco', 'lb = 47 cm', '112 + 30 cm (gancho)')]
def verif(t):
    im = base(); header(im, 'Resumo das verificações', 'Dimensionamento com impacto ψ = 1,15 (NBR 8400) e γf = 1,4')
    x0, x1, y0, rh = 150, 1770, 190, 82
    card(im, (x0, y0, x1, y0 + 70 + rh * len(VER) + 20), 16, top=ACC); d = ImageDraw.Draw(im)
    cols = [x0 + 40, x0 + 800, x0 + 1080, x0 + 1480]
    for s, x in zip(['Verificação', 'Solicitante', 'Resistente / limite', 'Situação'], cols):
        d.text((x, y0 + 28), s, font=F(26, 'SemiBold'), fill=GREY)
    for i, (a, b, c) in enumerate(VER):
        al = seg(t, .4 + i * .42, .8 + i * .42)
        if al <= 0: continue
        y = y0 + 80 + i * rh
        lay = Image.new('RGBA', (W, rh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.line([(x0 + 30, 2), (x1 - 30, 2)], fill=(225, 229, 236), width=2)
        ld.text((cols[0], 22), a, font=F(30, 'SemiBold'), fill=NAVY)
        ld.text((cols[1], 22), b, font=F(30), fill=NAVY); ld.text((cols[2], 22), c, font=F(30), fill=NAVY)
        ld.rounded_rectangle((cols[3], 16, cols[3] + 110, 64), 10, fill=OK); f = F(28, 'Bold')
        w = ld.textlength('OK', font=f); ld.text((cols[3] + 55 - w / 2, 22), 'OK', font=f, fill='white')
        blend(im, lay, (0, y), al)
    caption(im, 'Todas as verificações atendidas' if t > 3.9 else '')
    return im

# ---------- 5. prancha ----------
PR0 = Image.open(OUT + '/prancha.png').convert('RGB')   # 6623 x 4678 (841 x 594 mm)
k = PR0.width / 841.
PADX = 2300; PADY = 1200; PR = Image.new('RGB', (PR0.width + 2 * PADX, PR0.height + 2 * PADY), 'white'); PR.paste(PR0, (PADX, PADY))
def mm(x0, x1, ytop, ybot): return (x0 * k + PADX, (594 - ytop) * k + PADY, x1 * k + PADX, (594 - ybot) * k + PADY)
FULL = (PADX, PADY, PADX + PR0.width, PADY + PR0.height)
VIEWS = [(0, FULL), (2.3, FULL),
         (4.0, mm(200, 430, 585, 380)), (5.6, mm(200, 430, 585, 380)), (7.3, mm(425, 655, 585, 330)), (9.0, mm(425, 655, 585, 330))]
def lerp(a, b, s): return tuple(p + (q - p) * s for p, q in zip(a, b))
def prancha(t):
    im = base(); header(im, 'Prancha FUND-01 · revisão 01', 'Locação · tubulão T1 · bloco B1 · notas · relação de aço e quantitativos')
    for (ta, va), (tb, vb) in zip(VIEWS, VIEWS[1:]):
        if ta <= t <= tb: v = lerp(va, vb, ease((t - ta) / (tb - ta))); break
    else: v = VIEWS[-1][1]
    aw, ah = 1800, 790; ax, ay = 60, 165
    x0, y0, x1, y1 = v; cw, ch = x1 - x0, y1 - y0
    s = min(aw / cw, ah / ch); ow, oh = int(cw * s), int(ch * s)
    # expande o recorte para preencher a área com proporção correta
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; cw, ch = aw / s, ah / s
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    crop = PR.crop(tuple(int(round(b)) for b in box)).resize((aw, ah), Image.LANCZOS if s < .5 else Image.BICUBIC)
    card(im, (ax - 10, ay - 10, ax + aw + 10, ay + ah + 10), 10)
    im.paste(crop, (ax, ay))
    caps = [(0, 'Prancha executiva em PDF e DWG — formato A1'), (3.0, 'Tubulão T1: N1 10Ø12,5 com ganchos de 30 cm, estribos N2 e anéis N5'),
            (6.4, 'Bloco B1: estribos verticais N3, costelas N4 e chumbadores M30')]
    c = ''; [c := x for a, x in caps if t >= a]; caption(im, c)
    return im

# ---------- 6. memória ----------
md = pymupdf.open(REPO + '/Memoria_de_Calculo_Fundacao_Guindaste.pdf')
PG = []
for i in (0, 4, 8):
    pm = md[i].get_pixmap(dpi=130); PG.append(Image.frombytes('RGB', (pm.width, pm.height), pm.samples))
PG = [fit(p, 540, 740) for p in PG]
def memoria(t):
    im = base(); header(im, 'Memória de cálculo', 'Fundação do guindaste de coluna 1 t — revisão 01 · 10 páginas')
    for i, p in enumerate(PG):
        a = seg(t, .3 + i * .45, 1.1 + i * .45)
        if a <= 0: continue
        x = 210 + i * 520; y = 185 + int(40 * (1 - a))
        sh = Image.new('RGBA', (p.width + 40, p.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle((20, 24, p.width + 20, p.height + 24), fill=(0, 0, 0, 60)); sh = sh.filter(ImageFilter.GaussianBlur(10))
        blend(im, sh, (x - 20, y - 20), a); blend(im, p, (x, y), a)
    caption(im, 'Normas, ações, esforços, gráficos, verificações e quantitativos' if t > 1.2 else '')
    return im

# ---------- 7. encerramento ----------
def fim(t):
    im = base(); a = seg(t, .2, 1.2)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    le = fit(LE, 520, 150); card(lay, ((W - le.width) // 2 - 60, 190, (W + le.width) // 2 + 60, 220 + le.height + 30), 18); lay.paste(le, ((W - le.width) // 2, 220), le)
    def ctext(y, s, f, c):
        w = ld.textlength(s, font=f); ld.text(((W - w) / 2, y), s, font=f, fill=c)
    ctext(420, 'Programa de Fundações Engenhar', F(56, 'Bold'), NAVY)
    ctext(510, 'Responsável técnico: Ademilson Figueiredo Gomes · CREA-MG 229.868/D', F(34), GREY)
    blend(im, lay, (0, 0), a)
    b = seg(t, 1.2, 2.2)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.line([(W // 2 - 300, 610), (W // 2 + 300, 610)], fill=(190, 196, 208), width=2)
    ctext(645, 'Contratante', F(26, 'SemiBold'), ACC)
    lu = fit(LU, 420, 130); lay.paste(lu, ((W - lu.width) // 2, 695), lu)
    blend(im, lay, (0, 0), b)
    return im

if __name__ == '__main__':
    only = sys.argv[1:]
    jobs = [('01_intro', 5, intro), ('02_fluxo', 7, flow)] + \
           [('%02d_%s' % (5 + i, c[0]), 4.5, chart(*c)) for i, c in enumerate(CH)] + \
           [('10_verif', 6.5, verif), ('11_prancha', 9.5, prancha), ('12_memoria', 5, memoria), ('13_fim', 5, fim)]
    for n, d, f in jobs:
        if not only or any(o in n for o in only): save(n, d, f)
