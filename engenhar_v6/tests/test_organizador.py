"""Testes do organizador: rode com `python -m pytest tests` dentro de engenhar_v6."""
import sys
from pathlib import Path

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.project import Project  # noqa: E402
from tests.make_samples import make  # noqa: E402

ESPERADO = [
    ("PROJ-0231-A.dxf", "LOCACAO", None), ("fund_01.dxf", "ESTACAS", None), ("fund_02.dxf", "BLOCOS", None),
    ("vigas_fund.dxf", "BALDRAME", None), ("desenho 5.dxf", "PILARES", None),
    ("est_terreo_a.dxf", "FORMA", "TERREO"), ("est_terreo_b.dxf", "VIGAS", "TERREO"), ("est_terreo_c.dxf", "LAJE", "TERREO"),
    ("est_1pav_a.dxf", "FORMA", "1PAV"), ("est_1pav_b.dxf", "VIGAS", "1PAV"), ("est_1pav_c.dxf", "LAJE", "1PAV"),
    ("est_2pav_a.dxf", "FORMA", "2PAV"), ("est_2pav_b.dxf", "VIGAS", "2PAV"),
    ("TQS_0099.dxf", "FORMA", "COB"), ("cobertura_layouts.dxf", "VIGAS", "COB"), ("cobertura_layouts.dxf", "LAJE", "COB"),
    ("esc.dxf", "ESCADA", None), ("copia (2).dxf", "A_CLASSIFICAR", None),
]


@pytest.fixture(scope="module")
def proj(tmp_path_factory):
    src = make(tmp_path_factory.mktemp("amostras"))
    p = Project(tmp_path_factory.mktemp("trabalho"))
    for f in reversed(src):  # ordem de chegada não importa
        p.add_file(f.name, f.read_bytes())
    return p


def test_classificacao_e_ordem(proj):
    got = [(i["arquivo"], i["tipo"], (i["nivel"] or {}).get("codigo") if i["tipo"] in ("FORMA", "VIGAS", "LAJE") else None)
           for i in proj.items]
    assert got == ESPERADO


def test_moldura_tqs_em_escala(proj):
    it = next(i for i in proj.items if i["arquivo"] == "TQS_0099.dxf")
    assert it["modo"] == "original" and it["moldura"]["folha"] == "A1"
    assert abs(it["moldura"]["k"] * it["unidade_mm"] - 50) < 0.5


def test_conferencia(proj):
    msgs = " | ".join(c["msg"] for c in proj.state()["conferencia"])
    assert "2º Pavimento: falta armação de laje" in msgs
    assert "faltam P6" in msgs


def test_escada_apos_pavimento(proj):
    proj.update_project({"regras": {"escada": "apos_pavimento"}})
    it = next(i for i in proj.items if i["arquivo"] == "esc.dxf")
    proj.update_item(it["id"], {"nivel": {"rank": 0, "nome": "Térreo", "codigo": "TERREO"}})
    tipos = [i["tipo"] for i in proj.items]
    assert tipos.index("ESCADA") == tipos.index("LAJE") + 1  # logo depois da laje do térreo
    proj.update_project({"regras": {"escada": "fim"}})
    proj.update_item(it["id"], {"nivel": None})


def test_geracao_pdf_em_escala(proj):
    r = proj.generate()
    assert not [p for p in r["pranchas"] if "erro" in p]
    pasta = Path(r["pasta"])
    # 1:50 em A2: a planta de 12 m precisa medir 240 mm no papel
    pdf = pymupdf.open(pasta / "PDF" / "06_EST_FORMA_TERREO.pdf")
    pg = pdf[0]
    assert round(pg.rect.width / 72 * 25.4) == 594
    larguras = sorted(round((d["rect"].width) / 72 * 25.4, 1) for d in pg.get_drawings())
    assert any(abs(w - 240.0) < 0.6 for w in larguras)
    assert (pasta / "00_LISTA_DE_PRANCHAS.csv").exists()
    assert list(pasta.glob("*_ESTRUTURAL_R00.pdf"))
