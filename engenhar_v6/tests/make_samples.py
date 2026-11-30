"""Gera desenhos DXF fictícios que imitam pranchas reais (TQS, CYPECAD e manuais).

Os nomes de arquivo são propositalmente bagunçados: a classificação precisa vir do conteúdo.
Uso: python tests/make_samples.py <pasta>
"""
import random
import sys
from pathlib import Path

import ezdxf

random.seed(7)


def new(units=5, version="R2018"):
    doc = ezdxf.new(version, setup=True)
    doc.header["$INSUNITS"] = units
    return doc


def title(msp, text, x, y, h):
    msp.add_text(text, height=h).set_placement((x, y))


def plan(msp, k=1.0, labels=True, pil=range(1, 9), skip=()):
    """Planta 12 x 8 m com pilares e vigas; k = unidades por metro."""
    xs, ys = [0, 4, 8, 12], [0, 4, 8]
    n = 0
    for y in ys:
        for x in xs:
            n += 1
            if n not in pil or n in skip:
                continue
            msp.add_lwpolyline([((x - .1) * k, (y - .2) * k), ((x + .1) * k, (y - .2) * k),
                                ((x + .1) * k, (y + .2) * k), ((x - .1) * k, (y + .2) * k)], close=True,
                               dxfattribs={"layer": "PILARES"})
            if labels:
                msp.add_text(f"P{n} (20x40)", height=.15 * k).set_placement(((x + .2) * k, (y + .3) * k))
    for y in ys:
        msp.add_line((0, y * k), (12 * k, y * k), dxfattribs={"layer": "VIGAS"})
    for x in xs:
        msp.add_line((x * k, 0), (x * k, 8 * k), dxfattribs={"layer": "VIGAS"})


def make(out: Path):
    out.mkdir(parents=True, exist_ok=True)

    # 1) Locação em cm, nome genérico; falta o P6
    d = new(5); m = d.modelspace()
    plan(m, 100, skip=(6,))
    for i, x in enumerate([0, 400, 800, 1200]):
        m.add_line((x, -150), (x, 950), dxfattribs={"layer": "EIXOS"})
        m.add_text(str(i + 1), height=30).set_placement((x, 980))
    title(m, "PLANTA DE LOCAÇÃO DOS PILARES E ESTACAS", 0, -300, 40)
    m.add_text("Ver notas gerais na prancha de detalhes", height=12).set_placement((0, -360))
    d.saveas(out / "PROJ-0231-A.dxf")

    # 2) Estacas (m)
    d = new(6); m = d.modelspace()
    for i in range(6):
        m.add_circle((i * 1.5, 0), .15)
        m.add_text(f"ESTACA E{i+1} Ø30 cm - L=8,00 m", height=.12).set_placement((i * 1.5, -.5))
    title(m, "DETALHAMENTO DAS ESTACAS - HÉLICE CONTÍNUA", 0, 1.5, .3)
    m.add_text("Cota de arrasamento: -0,80", height=.12).set_placement((0, 1.0))
    d.saveas(out / "fund_01.dxf")

    # 3) Blocos (cm), CYPECAD-like
    d = new(5); m = d.modelspace()
    for i in range(4):
        m.add_lwpolyline([(i * 200, 0), (i * 200 + 120, 0), (i * 200 + 120, 120), (i * 200, 120)], close=True)
        m.add_text(f"B{i+1} - 120x120x60", height=12).set_placement((i * 200, -30))
    title(m, "ARMAÇÃO DOS BLOCOS DE COROAMENTO", 0, 250, 35)
    d.saveas(out / "fund_02.dxf")

    # 4) Baldrame: título diz "vigas", mas é baldrame
    d = new(5); m = d.modelspace()
    for i in range(5):
        m.add_line((0, i * 80), (600, i * 80))
        m.add_text(f"VB{i+1} 15x40", height=10).set_placement((0, i * 80 + 10))
        m.add_text(f"2 N{i+1} ø10 C=610", height=8).set_placement((200, i * 80 + 10))
    title(m, "ARMAÇÃO DAS VIGAS BALDRAME", 0, 450, 30)
    d.saveas(out / "vigas_fund.dxf")

    # 5) Pilares
    d = new(5); m = d.modelspace()
    for i in range(1, 10):
        m.add_lwpolyline([(i * 100, 0), (i * 100 + 20, 0), (i * 100 + 20, 600), (i * 100, 600)], close=True)
        m.add_text(f"P{i}", height=15).set_placement((i * 100, 620))
        m.add_text("LANCE 1 - ARRANQUE", height=8).set_placement((i * 100, -20))
    title(m, "DETALHAMENTO DE PILARES", 100, 700, 35)
    d.saveas(out / "desenho 5.dxf")

    # 6-8) Formas, vigas e lajes por pavimento (arquivos com nomes sem sentido)
    for nome, lvl in (("TÉRREO", "terreo"), ("1º PAVIMENTO", "1pav"), ("2º PAVIMENTO", "2pav")):
        d = new(5); m = d.modelspace(); plan(m, 100)
        for i in range(1, 7):
            m.add_text(f"L{i} h=10", height=12).set_placement((random.uniform(50, 1100), random.uniform(50, 700)))
            m.add_text(f"V{i} 14x40", height=10).set_placement((random.uniform(0, 1100), random.uniform(0, 800)))
        title(m, f"PLANTA DE FORMA DO {nome}", 0, -250, 40)
        d.saveas(out / f"est_{lvl}_a.dxf")

        d = new(5); m = d.modelspace()
        for i in range(1, 6):
            m.add_line((0, i * 120), (800, i * 120))
            m.add_text(f"V{i} (14x40)", height=12).set_placement((0, i * 120 + 15))
            m.add_text(f"3 N{i} ø12.5 C=820", height=8).set_placement((300, i * 120 + 15))
            m.add_text(f"N{i+5} ø5.0 c/15 - estribos", height=8).set_placement((300, i * 120 - 15))
        title(m, f"ARMAÇÃO DAS VIGAS - {nome}", 0, 800, 35)
        d.saveas(out / f"est_{lvl}_b.dxf")

        if lvl != "2pav":  # 2º pav sem laje -> conferência deve avisar
            d = new(5); m = d.modelspace(); plan(m, 100, labels=False)
            for i in range(12):
                m.add_text(f"N{i+1} ø8.0 c/15", height=8).set_placement((random.uniform(0, 1100), random.uniform(0, 800)))
            title(m, f"ARMAÇÃO POSITIVA E NEGATIVA DAS LAJES - {nome}", 0, -250, 40)
            d.saveas(out / f"est_{lvl}_c.dxf")

    # 9) Prancha já montada (TQS-like): cm, moldura A1 em 1:50, carimbo em bloco com atributos
    d = new(5); m = d.modelspace()
    k = 5.0  # cm por mm de papel (1:50)
    W, H = 841 * k, 594 * k
    m.add_lwpolyline([(0, 0), (W, 0), (W, H), (0, H)], close=True, dxfattribs={"layer": "MOLDURA"})
    m.add_lwpolyline([(25 * k, 10 * k), (W - 10 * k, 10 * k), (W - 10 * k, H - 10 * k), (25 * k, H - 10 * k)], close=True)
    m.add_line((200, 300), (200, 300))
    blk = d.blocks.new("CARIMBO_TQS")
    blk.add_lwpolyline([(0, 0), (175 * k, 0), (175 * k, 60 * k), (0, 60 * k)], close=True)
    blk.add_attdef("TITULO", (5 * k, 30 * k), dxfattribs={"height": 5 * k})
    ins = m.add_blockref("CARIMBO_TQS", (W - 185 * k, 10 * k))
    ins.add_attrib("TITULO", "FORMA DA COBERTURA", (W - 180 * k, 40 * k)).dxf.height = 5 * k
    for i in range(4):
        m.add_lwpolyline([(1000 + i * 400, 800), (1020 + i * 400, 800), (1020 + i * 400, 840), (1000 + i * 400, 840)], close=True)
        m.add_text(f"V{i+1} 14x30", height=15).set_placement((1000 + i * 400, 900))
    d.saveas(out / "TQS_0099.dxf")

    # 10) DWG com 2 layouts já montados (lajes e vigas da cobertura)
    d = new(5); m = d.modelspace(); plan(m, 100)
    for nm, tt in (("COB-LAJES", "ARMAÇÃO DAS LAJES - COBERTURA"), ("COB-VIGAS", "ARMAÇÃO DE VIGAS - COBERTURA")):
        lay = d.layouts.new(nm)
        lay.page_setup(size=(594, 420), margins=(0, 0, 0, 0), units="mm")
        lay.add_lwpolyline([(25, 7), (587, 7), (587, 413), (25, 413)], close=True)
        lay.add_viewport(center=(250, 220), size=(400, 300), view_center_point=(600, 400), view_height=300 * 50 / 10)  # 1:50 em cm
        lay.add_text(tt, height=5).set_placement((420, 30))
        lay.add_text("ENGENHAR - PROJETO ESTRUTURAL", height=3).set_placement((420, 20))
        lay.add_text("ESCALA 1:50", height=2.5).set_placement((420, 14))
        lay.add_line((420, 12), (580, 12))
    d.saveas(out / "cobertura_layouts.dxf")

    # 11) Escada (DXF R12 antigo, unidade não informada, em cm)
    d = new(0, "R12"); m = d.modelspace()
    for i in range(10):
        m.add_line((i * 28, i * 17.5), ((i + 1) * 28, i * 17.5))
        m.add_line(((i + 1) * 28, i * 17.5), ((i + 1) * 28, (i + 1) * 17.5))
    m.add_text("ESCADA - CORTE E ARMAÇÃO", dxfattribs={"height": 15}).set_placement((0, 250))
    m.add_text("DEGRAUS 17,5 x 28", dxfattribs={"height": 8}).set_placement((0, 220))
    d.saveas(out / "esc.dxf")

    # 12) Arquivo sem identificação
    d = new(4); m = d.modelspace()
    for _ in range(30):
        m.add_line((random.uniform(0, 5000), random.uniform(0, 3000)), (random.uniform(0, 5000), random.uniform(0, 3000)))
    m.add_text("REV 02 - CONFORME COMBINADO", height=50).set_placement((0, -200))
    d.saveas(out / "copia (2).dxf")
    return sorted(out.glob("*.dxf"))


if __name__ == "__main__":
    for f in make(Path(sys.argv[1] if len(sys.argv) > 1 else "amostras")):
        print(f.name)
