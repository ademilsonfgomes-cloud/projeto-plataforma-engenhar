"""Leitura de planta de cargas (formato CYPECAD) e geração da locação."""
import sys
from pathlib import Path

import ezdxf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import cargas  # noqa: E402

HIP = ["Peso próprio", "Cargas permanentes", "Sobrecarga"]
# pilar: (cx, cy, tipo, dims) e cargas axiais por hipótese
PIL = {
    "P1": ((10.0, 10.0), "ret", (0.4, 0.6), [2.84, 4.29, 0.24]),
    "P2": ((15.0, 10.0), "ret", (0.4, 0.6), [5.41, 6.42, 1.90]),
    "P3": ((10.0, 15.05), "ret", (1.0, 0.3), [7.72, 12.40, 3.57]),
    "X1": ((15.02, 15.0), "circ", 0.8, [3.84, 3.79, 1.67]),
}


def planta_cypecad(path: Path):
    """Imita a exportação do CYPECAD: desenho em metros com cabeçalho dizendo mm."""
    d = ezdxf.new("R2018")
    d.header["$INSUNITS"] = 4
    m = d.modelspace()
    for nome, ((cx, cy), tipo, dim, ax) in PIL.items():
        if tipo == "ret":
            a, b = dim
            m.add_lwpolyline([(cx - a / 2, cy - b / 2), (cx + a / 2, cy - b / 2), (cx + a / 2, cy + b / 2),
                              (cx - a / 2, cy + b / 2)], close=True, dxfattribs={"layer": "SEC_SECAO"})
        else:
            m.add_circle((cx, cy), dim / 2, dxfattribs={"layer": "SEC_SECAO"})
        m.add_text(nome, height=0.3).set_placement((cx + 0.5, cy + 0.5))
        hx, hy = cx - 1, cy + 2.5
        m.add_text(f"{nome}: Hipótese", height=0.2).set_placement((hx, hy))
        for j, c in enumerate(cargas.COLS):
            m.add_text(c, height=0.2).set_placement((hx + 2.9 + 0.8 * j, hy))
        for i, h in enumerate(HIP):
            y = hy - 0.4 * (i + 1)
            m.add_text(h, height=0.2).set_placement((hx, y))
            vals = [ax[i], 0.1 * (i + 1), -0.2, 0.5, -0.05 * i]
            for j, v in enumerate(vals):
                m.add_text(f"{v:.2f}", height=0.2).set_placement((hx + 2.9 + 0.8 * j, y))
    m.add_text("Axial:t", height=0.3, dxfattribs={"layer": "TABLAS"}).set_placement((30, 30))
    d.saveas(path)


@pytest.fixture(scope="module")
def dados(tmp_path_factory):
    p = tmp_path_factory.mktemp("cargas") / "cargas.dxf"
    planta_cypecad(p)
    return cargas.parse(p), p.parent


def test_leitura(dados):
    d, _ = dados
    assert d["unidade_forca"] == "tf"
    assert d["hipoteses"] == HIP
    assert not d["problemas"]
    got = {p["nome"]: p for p in d["pilares"]}
    assert set(got) == set(PIL)
    for nome, (_, tipo, dim, ax) in PIL.items():
        assert got[nome]["total"]["Axial"] == pytest.approx(sum(ax), abs=0.005)
        s = got[nome]["secao"]
        assert s["tipo"] == tipo
    assert got["P3"]["secao"]["txt"] == "100x30"
    assert got["X1"]["secao"]["txt"] == "Ø80"
    assert sum(p["total"]["Axial"] for p in d["pilares"]) == pytest.approx(sum(sum(v[3]) for v in PIL.values()), abs=0.01)


def test_locacao_e_planilha(dados):
    d, pasta = dados
    linhas = cargas.locacao_dxf(d, pasta / "loc.dxf", min_gap=1.0)
    # P1/P3 em x=10 e P2/X1 em x=15 (X1 a 2 cm: mesma linha); y=10 e y=15/15,05
    assert [n for n, _ in linhas["verticais"]] == ["A", "B"]
    assert [n for n, _ in linhas["horizontais"]] == ["1", "2"]
    doc = ezdxf.readfile(pasta / "loc.dxf")
    assert doc.header["$INSUNITS"] == 6
    medidas = sorted(round(e.get_measurement(), 3) for e in doc.modelspace().query("DIMENSION"))
    assert 5.0 in medidas            # entre linhas de referência
    assert 0.02 in medidas           # X1 fora da linha B: cota de 2 cm
    cargas.to_xlsx(d, pasta / "c.xlsx")
    cargas.to_pdf(d, pasta / "c.pdf")
    from openpyxl import load_workbook
    ws = load_workbook(pasta / "c.xlsx")["Quadro de cargas"]
    assert any(c.value == "TOTAL" for c in ws["A"])
    import pymupdf
    assert "486" not in pymupdf.open(pasta / "c.pdf")[0].get_text()  # só confirma que o PDF abre
    assert "TOTAL" in pymupdf.open(pasta / "c.pdf")[0].get_text()


def test_linhas_espacamento_minimo():
    vals = [0, 0.179, 0.335, 4.405, 4.405, 12.105, 12.305, 12.405, 15.0]
    out = cargas.escolher_linhas(vals, 1.0)
    assert all(b - a >= 1.0 for a, b in zip(out, out[1:]))
    assert 4.405 in out and 12.105 in out


def test_resumo_da_fundacao():
    assert cargas.fund_resumo({"tipo": "EST", "estaca": "HC", "diam": "30", "qtd": "2", "comp": "8",
                               "bA": "160", "bB": "60", "bh": "50"}) == {
        "sigla": "HC", "dims": "2 x Ø30", "prof": "8.00", "bloco": "160 x 60 x 50", "curto": "HC 2xØ30 L=8.00"}
    r = cargas.fund_resumo({"tipo": "SAP", "B": "120", "L": "150", "h": "50", "h0": "25", "prof": "1,5"})
    assert r["sigla"] == "SAP" and r["dims"].startswith("120 x 150") and r["prof"] == "1.50"
    r = cargas.fund_resumo({"tipo": "TUB", "fuste": "80", "base": "140", "prof": "6.5"})
    assert r["dims"] == "fuste Ø80 / base Ø140" and r["curto"] == "TUB Ø80/Ø140 P=6.50"
    assert cargas.fund_resumo({"tipo": "EST"})["sigla"] == "EST"   # só o tipo padrão, sem dados
    assert cargas.fund_resumo(None)["sigla"] == ""


def test_arranjo_das_estacas_3_diametros():
    import itertools
    import math as m
    s = 3 * 0.30
    for n in (2, 3, 4, 5, 6, 8):
        pts = cargas.arranjo_estacas(n, s)
        assert len(pts) == n
        menor = min(m.dist(a, b) for a, b in itertools.combinations(pts, 2))
        assert menor >= s - 1e-9          # nunca mais perto que 3 x Ø
        cx = sum(p[0] for p in pts) / n
        assert abs(cx) < 1e-9             # centrado no pilar (em X)
    assert cargas.arranjo_estacas(2, s, ao_longo_de_y=True) == [(0, -s / 2), (0, s / 2)] or \
        all(abs(x) < 1e-12 for x, _ in cargas.arranjo_estacas(2, s, ao_longo_de_y=True))


def test_fundacao_no_quadro_e_no_desenho(dados, tmp_path):
    d, _ = dados
    fund = {"P1": {"tipo": "EST", "estaca": "HC", "diam": "30", "qtd": "2", "comp": "8", "bA": "160", "bB": "60", "bh": "50"},
            "P2": {"tipo": "SAP", "B": "120", "L": "150", "prof": "1.5"},
            "X1": {"tipo": "TUB", "fuste": "80", "base": "140", "prof": "6"}}
    cargas.locacao_dxf(d, tmp_path / "loc.dxf", fund=fund)
    msp = ezdxf.readfile(tmp_path / "loc.dxf").modelspace()
    assert len(msp.query('CIRCLE[layer=="LOC-ESTACAS"]')) == 2
    assert len(msp.query('LWPOLYLINE[layer=="LOC-FUNDACAO"]')) == 2       # bloco de P1 + sapata de P2
    assert len(msp.query('CIRCLE[layer=="LOC-FUND-OCULTO"]')) == 1        # base do tubulão
    textos = [e.dxf.text for e in msp.query("TEXT")]
    assert "HC 2xØ30 L=8.00" in textos and "TUB Ø80/Ø140 P=6.00" in textos
    cargas.to_pdf(d, tmp_path / "q.pdf", fund=fund)
    cargas.to_xlsx(d, tmp_path / "q.xlsx", fund=fund)
    import pymupdf
    txt = pymupdf.open(tmp_path / "q.pdf")[0].get_text()
    assert "160 x 60 x 50" in txt and "LEGENDA" in txt
    from openpyxl import load_workbook
    ws = load_workbook(tmp_path / "q.xlsx")["Quadro de cargas"]
    linha = [c.value for c in next(r for r in ws.iter_rows() if r[0].value == "P1")]
    assert "Estaca + bloco" in linha and "HC" in linha and 160 in linha
