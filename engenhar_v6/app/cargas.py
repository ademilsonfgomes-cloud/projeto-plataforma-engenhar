"""Planta de cargas -> tabela de cargas + planta de locação.

Lê a planta de cargas exportada pelo CYPECAD (quadros "P1: Hipótese | Axial Mx My Qx Qy"
com as linhas Peso próprio / Cargas permanentes / Sobrecarga / Vento...), associa cada
quadro à seção do pilar e gera:
  - planilha (.xlsx) com as cargas por hipótese, a soma por pilar e o total geral;
  - desenho de locação (.dxf) com linhas de referência, eixos dos pilares, cotas
    acumuladas a partir da origem, cotas parciais e o quadro de cargas.
Os valores são os do arquivo (característicos, sem majorar), somados por pilar.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import ezdxf
from ezdxf.enums import TextEntityAlignment

from . import classifier, config

COLS = ["Axial", "Mx", "My", "Qx", "Qy"]
_NUM = re.compile(r"^-?\d+(?:[.,]\d+)?$")
_HEAD = re.compile(r"^\s*([A-Za-z]{1,3}\d+[A-Za-z]?)\s*:\s*hip", re.I)
_LABEL = re.compile(r"^[A-Za-z]{1,3}\d+[A-Za-z]?$")


def _num(s: str) -> float:
    return float(s.replace(",", "."))


def _texts(msp):
    out = []
    for e in msp.query("TEXT MTEXT"):
        t = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
        p = e.dxf.insert
        h = e.dxf.char_height if e.dxftype() == "MTEXT" else e.dxf.height
        out.append({"t": (t or "").strip(), "x": p.x, "y": p.y, "h": float(h or 0), "layer": e.dxf.layer})
    return out


def _units(doc, texts) -> tuple[float, str]:
    return classifier.guess_unit_mm(doc, None, texts)


def _sections(msp):
    """Seções de pilar: polilinhas fechadas de 4 lados e círculos."""
    secs = []
    for e in msp.query("LWPOLYLINE POLYLINE"):
        try:
            if e.dxftype() == "LWPOLYLINE":
                pts = [tuple(p[:2]) for p in e.get_points("xy")]
                closed = e.closed
            else:
                pts = [(v.dxf.location.x, v.dxf.location.y) for v in e.vertices]
                closed = e.is_closed
        except Exception:
            continue
        if len(pts) == 5 and math.dist(pts[0], pts[-1]) < 1e-6:
            pts, closed = pts[:4], True
        if not closed or len(pts) != 4:
            continue
        a, b = math.dist(pts[0], pts[1]), math.dist(pts[1], pts[2])
        cx, cy = sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4
        ang = math.degrees(math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]))
        secs.append({"tipo": "ret", "cx": cx, "cy": cy, "a": a, "b": b, "ang": ang, "pts": pts, "layer": e.dxf.layer})
    for e in msp.query("CIRCLE"):
        c = e.dxf.center
        secs.append({"tipo": "circ", "cx": c.x, "cy": c.y, "d": 2 * e.dxf.radius, "layer": e.dxf.layer})
    return secs


def parse(dxf_path: Path) -> dict:
    doc = ezdxf.readfile(str(dxf_path))
    msp = doc.modelspace()
    T = _texts(msp)
    unit_mm, unit_src = _units(doc, T)
    m = 1000.0 / unit_mm  # unidades do desenho por metro
    heads = [(mm.group(1).upper(), t) for t in T if (mm := _HEAD.match(t["t"]))]
    if not heads:
        raise ValueError("Não encontrei quadros de cargas no formato 'P1: Hipótese | Axial | Mx | My | Qx | Qy'.")
    hmax = max(t["h"] for _, t in heads)
    tol = hmax * 0.25
    labels = {}
    for t in T:
        if _LABEL.match(t["t"]) and t["h"] > hmax * 1.2:
            labels.setdefault(t["t"].upper(), t)
    pilares = []
    for name, h in heads:
        cols = {}
        for t in sorted((t for t in T if abs(t["y"] - h["y"]) < tol and h["x"] < t["x"] < h["x"] + 40 * hmax and t["t"] in COLS),
                        key=lambda t: t["x"]):
            cols.setdefault(t["t"], t["x"])  # a coluna mais próxima à direita do título deste quadro
        rows = {}
        for t in T:
            if (h["y"] - 8 * hmax < t["y"] < h["y"] - tol and h["x"] - tol < t["x"] < h["x"] + 6 * hmax
                    and not _NUM.match(t["t"]) and not _LABEL.match(t["t"]) and t["h"] <= hmax * 1.05
                    and not re.search(r"%%|\(|ø|Ø", t["t"])):
                rows.setdefault(t["t"], t["y"])
        # linhas contíguas: para no primeiro "buraco" (evita pegar o quadro de baixo)
        ys = sorted(rows.items(), key=lambda kv: -kv[1])
        keep, last = [], h["y"]
        step = None
        for k, y in ys:
            gap = last - y
            if step is None:
                step = gap
            if gap > step * 1.8:
                break
            keep.append((k, y))
            last = y
        hip = {}
        for r, ry in keep:
            vals = {}
            for c, cx in cols.items():
                cand = [(abs(t["x"] - cx), t["t"]) for t in T if abs(t["y"] - ry) < tol and abs(t["x"] - cx) < 2.3 * hmax and _NUM.match(t["t"])]
                vals[c] = _num(min(cand)[1]) if cand else None
            hip[r] = vals
        pilares.append({"nome": name, "hipoteses": hip, "_head": (h["x"], h["y"])})

    # seção de cada pilar: a mais próxima do rótulo (cada seção usada uma vez)
    secs = _sections(msp)
    pairs = []
    for p in pilares:
        lb = labels.get(p["nome"])
        if not lb:
            continue
        for i, s in enumerate(secs):
            pairs.append((math.hypot(s["cx"] - lb["x"], s["cy"] - lb["y"]), p["nome"], i))
    used_p, used_s = {}, set()
    for dist, nome, i in sorted(pairs):
        if nome in used_p or i in used_s or dist > 3 * m:
            continue
        used_p[nome], _ = i, used_s.add(i)
    for p in pilares:
        i = used_p.get(p["nome"])
        if i is None:
            p["secao"] = None
            continue
        s = secs[i]
        sec = {"tipo": s["tipo"], "cx": s["cx"] / m, "cy": s["cy"] / m}
        if s["tipo"] == "ret":
            a, b, ang = s["a"] / m, s["b"] / m, s["ang"]
            # dimensões na direção X e Y (para pilar girado, informa o ângulo)
            rot = ((ang + 45) % 180) - 45
            bx, by = (a, b) if abs(rot) < 45 else (b, a)
            sec.update(bx=round(bx * 100, 1), by=round(by * 100, 1), ang=round(rot if abs(rot) < 45 else rot - 90, 2),
                       pts=[(x / m, y / m) for x, y in s["pts"]], txt=f"{bx*100:.0f}x{by*100:.0f}")
        else:
            sec.update(d=round(s["d"] / m * 100, 1), txt=f"Ø{s['d']/m*100:.0f}")
        p["secao"] = sec
        lb = labels[p["nome"]]
        extra = [t["t"].replace("%%c", "ø").replace("%%C", "ø") for t in T
                 if ("%%c" in t["t"].lower() or "ø" in t["t"]) and math.hypot(t["x"] - lb["x"], t["y"] - lb["y"]) < 3 * hmax * 4]
        if extra:
            p["armadura"] = extra[0]
    hips = []
    for p in pilares:
        for k in p["hipoteses"]:
            if k not in hips:
                hips.append(k)
        p["total"] = {c: round(sum((v.get(c) or 0) for v in p["hipoteses"].values()), 2) for c in COLS}
        p.pop("_head", None)
    pilares.sort(key=lambda p: (re.sub(r"\d.*", "", p["nome"]), int(re.sub(r"\D", "", p["nome"]) or 0)))
    unidade_forca = "tf"
    for t in T:
        if re.match(r"axial\s*:\s*(\w+)", t["t"], re.I):
            u = re.match(r"axial\s*:\s*(\w+)", t["t"], re.I).group(1).lower()
            unidade_forca = {"t": "tf", "tf": "tf", "kn": "kN"}.get(u, u)
    problemas = []
    for p in pilares:
        if not p.get("secao"):
            problemas.append(f"{p['nome']}: seção não encontrada no desenho.")
        for h, v in p["hipoteses"].items():
            falt = [c for c, x in v.items() if x is None]
            if falt:
                problemas.append(f"{p['nome']} / {h}: valor ilegível em {', '.join(falt)}.")
    return {"pilares": pilares, "hipoteses": hips, "unidade_forca": unidade_forca,
            "unidade_desenho": unit_src, "problemas": problemas}


# ---------------------------------------------------------------------------
# Fundação de cada pilar: só dimensões (o cálculo é do engenheiro)
# ---------------------------------------------------------------------------
ESTACA_TIPOS = [("HC", "hélice contínua"), ("ESC", "escavada"), ("STR", "Strauss"),
                ("PM", "pré-moldada"), ("RAI", "raiz")]
SIGLAS = [(s, "estaca " + n) for s, n in ESTACA_TIPOS] + [("TUB", "tubulão"), ("SAP", "sapata")]
ESTACAS = {s for s, _ in ESTACA_TIPOS}
FUND_TIPOS = [("SAP", "Sapata"), ("EST", "Estaca + bloco"), ("TUB", "Tubulão + bloco")]
FUND_CAMPOS = {
    "SAP": [("B", "B (cm)"), ("L", "L (cm)"), ("h", "h (cm)"), ("h0", "h0 - borda (cm)"), ("prof", "Prof. de apoio (m)")],
    "EST": [("estaca", "Tipo de estaca"), ("diam", "Ø ou seção (cm)"), ("qtd", "Quantidade"), ("comp", "Comprimento (m)"),
            ("bA", "Bloco A - dir. X (cm)"), ("bB", "Bloco B - dir. Y (cm)"), ("bh", "Bloco h (cm)")],
    "TUB": [("fuste", "Ø fuste (cm)"), ("base", "Ø base (cm)"), ("hbase", "Altura da base (cm)"), ("prof", "Profundidade (m)"),
            ("bA", "Bloco A - dir. X (cm)"), ("bB", "Bloco B - dir. Y (cm)"), ("bh", "Bloco h (cm)")],
}
ESPACAMENTO_ESTACAS = 3.0  # x Ø, de eixo a eixo


def _f(v):
    """Número digitado (aceita vírgula). None se vazio/ inválido."""
    if v is None:
        return None
    try:
        x = float(str(v).strip().replace(",", "."))
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _cm(v):
    x = _f(v)
    return "" if x is None else (f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:g}")


def _m(v):
    x = _f(v)
    return "" if x is None else f"{x:.2f}"


def _secao_estaca(v):
    """'30' -> ('circ', 30); '20x20' -> ('quad', 20, 20)."""
    s = str(v or "").lower().replace(" ", "").replace("ø", "")
    m = re.match(r"^(\d+(?:[.,]\d+)?)x(\d+(?:[.,]\d+)?)$", s)
    if m:
        return ("quad", _f(m.group(1)), _f(m.group(2)))
    x = _f(s)
    return ("circ", x) if x else None


def fund_resumo(f: dict | None) -> dict:
    """Textos da fundação para quadro e desenho."""
    out = {"sigla": "", "dims": "", "prof": "", "bloco": "", "curto": ""}
    if not f or not f.get("tipo"):
        return out
    t = f["tipo"]
    bloco = " x ".join(x for x in (_cm(f.get("bA")), _cm(f.get("bB")), _cm(f.get("bh"))) if x)
    if t == "SAP":
        bl = " x ".join(x for x in (_cm(f.get("B")), _cm(f.get("L"))) if x)
        hh = "/".join(x for x in (_cm(f.get("h")), _cm(f.get("h0"))) if x)
        out.update(sigla="SAP", dims=(bl + (f"  h={hh}" if hh else "")).strip(), prof=_m(f.get("prof")))
        out["curto"] = " ".join(x for x in ("SAP", bl, f"P={out['prof']}" if out["prof"] else "") if x)
    elif t == "EST":
        sig = f.get("estaca") or "EST"
        sec = _secao_estaca(f.get("diam"))
        d = ("Ø" + _cm(f.get("diam"))) if sec and sec[0] == "circ" else (str(f.get("diam") or "").strip())
        q = _cm(f.get("qtd"))
        dims = f"{q} x {d}" if q and d else (d or (f"{q} estacas" if q else ""))
        out.update(sigla=sig, dims=dims, prof=_m(f.get("comp")), bloco=bloco)
        out["curto"] = " ".join(x for x in (sig, dims.replace(" ", ""), f"L={out['prof']}" if out["prof"] else "") if x)
    elif t == "TUB":
        fu, ba, hb = _cm(f.get("fuste")), _cm(f.get("base")), _cm(f.get("hbase"))
        dims = " / ".join(x for x in (f"fuste Ø{fu}" if fu else "", f"base Ø{ba}" if ba else "", f"hb={hb}" if hb else "") if x)
        out.update(sigla="TUB", dims=dims, prof=_m(f.get("prof")), bloco=bloco)
        fb = "/".join(x for x in (f"Ø{fu}" if fu else "", f"Ø{ba}" if ba else "") if x)
        out["curto"] = " ".join(x for x in ("TUB", fb, f"P={out['prof']}" if out["prof"] else "") if x)
    return out


def rows_totais(data: dict, fund: dict | None = None) -> list[dict]:
    fund = fund or {}
    out = []
    for p in data["pilares"]:
        out.append({"nome": p["nome"], "secao": (p.get("secao") or {}).get("txt", "?"),
                    **{c: p["total"][c] for c in COLS},
                    "fund": fund.get(p["nome"]), "fres": fund_resumo(fund.get(p["nome"]))})
    return out


def to_xlsx(data: dict, path: Path, info: dict | None = None, fund: dict | None = None, **_):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    uf = data["unidade_forca"]
    info = info or {}
    wb = Workbook()
    thin = Side(style="thin", color="999999")
    bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    hfill, tfill = PatternFill("solid", fgColor="1C3046"), PatternFill("solid", fgColor="E3F2EF")
    ffill, efill = PatternFill("solid", fgColor="7A5B12"), PatternFill("solid", fgColor="FFF8E1")
    hfont = Font(bold=True, color="FFFFFF")

    ws = wb.active
    ws.title = "Quadro de cargas"
    ws.append(["QUADRO DE CARGAS NA FUNDAÇÃO"])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append([f"Obra: {info.get('obra') or ''}    Cliente: {info.get('cliente') or ''}    Arquivo de origem: {info.get('arquivo') or ''}"])
    ws.append([f"Cargas: valores característicos (sem majorar) = soma das hipóteses ({', '.join(data['hipoteses'])}). "
               f"Forças em {uf}, momentos em {uf}·m. Fundação: dimensões em cm, profundidade/comprimento em m."])
    ws.append([])
    fcols = [("tipo", "Fundação"), ("estaca", "Tipo de estaca"), ("diam", "Estaca Ø/seção (cm)"), ("qtd", "Qtd estacas"),
             ("comp", "Comprimento (m)"), ("fuste", "Ø fuste (cm)"), ("base", "Ø base (cm)"), ("hbase", "h base (cm)"),
             ("B", "Sapata B (cm)"), ("L", "Sapata L (cm)"), ("h", "Sapata h (cm)"), ("h0", "Sapata h0 (cm)"),
             ("prof", "Prof. (m)"), ("bA", "Bloco A (cm)"), ("bB", "Bloco B (cm)"), ("bh", "Bloco h (cm)")]
    head = ["Pilar", "Seção (cm)", f"N ({uf})", f"Mx ({uf}·m)", f"My ({uf}·m)", f"Qx ({uf})", f"Qy ({uf})"] + [t for _, t in fcols]
    ws.append(head)
    r0, nl = ws.max_row, 7
    for c in range(1, len(head) + 1):
        cell = ws.cell(r0, c)
        cell.font, cell.fill, cell.border = hfont, (hfill if c <= nl else ffill), bd
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[r0].height = 32
    tnome = dict(FUND_TIPOS)
    for r in rows_totais(data, fund):
        f = r["fund"] or {}
        vals = []
        for k, _ in fcols:
            v = f.get(k)
            if k == "tipo":
                v = tnome.get(v, "")
            elif k not in ("estaca", "diam"):
                v = _f(v)
            vals.append(v if v not in ("", None) else None)
        ws.append([r["nome"], r["secao"]] + [r[c] for c in COLS] + vals)
        rr = ws.max_row
        for c in range(1, len(head) + 1):
            ws.cell(rr, c).border = bd
            ws.cell(rr, c).alignment = Alignment(horizontal="center")
            if 3 <= c <= 7:
                ws.cell(rr, c).number_format = "0.00"
            if c > nl:
                ws.cell(rr, c).fill = efill
        ws.cell(rr, 3).font = Font(bold=True)
    r1, r2 = r0 + 1, ws.max_row
    dv1 = DataValidation(type="list", formula1='"' + ",".join(n for _, n in FUND_TIPOS) + '"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1='"' + ",".join(s for s, _ in ESTACA_TIPOS) + '"', allow_blank=True)
    ws.add_data_validation(dv1)
    ws.add_data_validation(dv2)
    dv1.add(f"{get_column_letter(nl + 1)}{r1}:{get_column_letter(nl + 1)}{r2}")
    dv2.add(f"{get_column_letter(nl + 2)}{r1}:{get_column_letter(nl + 2)}{r2}")
    ws.append(["TOTAL", f"{r2 - r1 + 1} pilares", f"=SUM(C{r1}:C{r2})"])
    rr = ws.max_row
    for c in range(1, nl + 1):
        ws.cell(rr, c).font, ws.cell(rr, c).fill, ws.cell(rr, c).border = Font(bold=True), tfill, bd
    ws.cell(rr, 3).number_format = "0.00"
    ws.append([])
    ws.append(["Legenda: " + " · ".join(f"{s} = {n}" for s, n in SIGLAS)])
    ws.append(["Bloco A = dimensão na direção X; B = direção Y. Sapata: L no lado maior do pilar."])
    for i, w in enumerate([8, 11, 10, 11, 11, 10, 10] + [12] * len(fcols), 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.column_dimensions[get_column_letter(nl + 1)].width = 16
    ws.freeze_panes = ws.cell(r0 + 1, 2)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0

    ws2 = wb.create_sheet("Por hipótese (conferência)")
    ws2.append(["Pilar", "Hipótese"] + [f"{c} ({uf}{'·m' if c in ('Mx', 'My') else ''})" for c in COLS])
    for c in range(1, 8):
        ws2.cell(1, c).font, ws2.cell(1, c).fill = hfont, hfill
    for p in data["pilares"]:
        for h in data["hipoteses"]:
            v = p["hipoteses"].get(h) or {}
            ws2.append([p["nome"], h] + [v.get(c) for c in COLS])
        ws2.append([p["nome"], "TOTAL"] + [p["total"][c] for c in COLS])
        for c in range(1, 8):
            ws2.cell(ws2.max_row, c).font, ws2.cell(ws2.max_row, c).fill = Font(bold=True), tfill
    for i, w in enumerate([8, 22, 10, 10, 10, 10, 10], 1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    wb.save(str(path))


def to_pdf(data: dict, path: Path, info: dict | None = None, fund: dict | None = None, **_):
    """Quadro de cargas em PDF (A4 deitado), com a fundação de cada pilar (ou em branco para preencher)."""
    import pymupdf

    info = info or {}
    uf = data["unidade_forca"]
    rows = rows_totais(data, fund)
    algum = any(r["fres"]["sigla"] for r in rows)
    doc = pymupdf.open()
    W, H = 841.9, 595.3
    mm = 72 / 25.4
    L, R = 14 * mm, W - 10 * mm
    cols = [("PILAR", 12), ("SEÇÃO (cm)", 16), (f"N ({uf})", 15), (f"Mx ({uf}.m)", 15), (f"My ({uf}.m)", 15),
            (f"Qx ({uf})", 13), (f"Qy ({uf})", 13),
            ("TIPO", 12), ("FUNDAÇÃO - DIMENSÕES (cm)", 50), ("PROF./COMPR. (m)", 20), ("BLOCO A x B x h (cm)", 28)]
    nl = 7
    scale = (R - L) / (sum(w for _, w in cols) * mm)
    cols = [(n, w * mm * scale) for n, w in cols]
    rh = 5.6 * mm
    xsplit = L + sum(w for _, w in cols[:nl])

    def txt(pg, x, y, s, size=8, bold=False, align="l", w=0, color=(0, 0, 0)):
        font = "hebo" if bold else "helv"
        s = str(s)
        while w and pymupdf.get_text_length(s, fontname=font, fontsize=size) > w - 3 and size > 5:
            size -= 0.3
        tw = pymupdf.get_text_length(s, fontname=font, fontsize=size)
        if align == "c":
            x = x + (w - tw) / 2
        elif align == "r":
            x = x + w - tw - 2
        pg.insert_text((x, y), s, fontsize=size, fontname=font, color=color)

    def new_page():
        pg = doc.new_page(width=W, height=H)
        pg.draw_rect(pymupdf.Rect(L - 4 * mm, 7 * mm, R + 3 * mm, H - 7 * mm), width=0.8)
        y = 17 * mm
        txt(pg, L, y, info.get("empresa") or "ENGENHAR", 13, True)
        txt(pg, L, y + 5.5 * mm, "PROJETO ESTRUTURAL", 8)
        txt(pg, L + 80 * mm, y, "QUADRO DE CARGAS NA FUNDAÇÃO", 13, True)
        txt(pg, L + 80 * mm, y + 5.5 * mm, "Cargas: valores característicos (sem majorar) - soma das hipóteses", 8)
        y += 11 * mm
        pg.draw_line((L, y), (R, y), width=0.6)
        y += 4.5 * mm
        txt(pg, L, y, f"Obra: {info.get('obra') or ''}", 8.5)
        txt(pg, L + 95 * mm, y, f"Cliente: {info.get('cliente') or ''}", 8.5)
        txt(pg, L + 190 * mm, y, f"Data: {info.get('data') or ''}    Revisão: {info.get('revisao') or ''}", 8.5)
        y += 4.4 * mm
        txt(pg, L, y, f"Resp. técnico: {info.get('rt') or ''} {info.get('crea') or ''}", 8.5)
        txt(pg, L + 95 * mm, y, f"Origem das cargas: {info.get('arquivo') or ''} ({', '.join(data['hipoteses']).lower()})", 7.5)
        return pg, y + 5 * mm

    def header(pg, y):
        hh = rh * 1.5
        x = L
        for j, (n, w) in enumerate(cols):
            fill = (0.11, 0.19, 0.27) if j < nl else (0.48, 0.36, 0.07)
            pg.draw_rect(pymupdf.Rect(x, y, x + w, y + hh), color=None, fill=fill)
            txt(pg, x, y + hh * 0.62, n, 6.8, True, "c", w, (1, 1, 1))
            x += w
        txt(pg, xsplit + 2, y - 1.4 * mm, "FUNDAÇÃO" if algum else "PREENCHER", 6.5, True, color=(0.48, 0.36, 0.07))
        return y + hh

    pg, y = new_page()
    y = header(pg, y)
    grid = (0.6, 0.6, 0.6)
    for i, r in enumerate(rows + [None]):
        if y > H - 15 * mm:
            pg, y = new_page()
            y = header(pg, y)
        if r is None:
            tot = sum(x["Axial"] for x in rows)
            pg.draw_rect(pymupdf.Rect(L, y, xsplit, y + rh), color=None, fill=(0.89, 0.95, 0.94))
            vals = ["TOTAL", f"{len(rows)} pil.", f"{tot:.2f}", "", "", "", "", "", "", "", ""]
        else:
            if i % 2:
                pg.draw_rect(pymupdf.Rect(L, y, xsplit, y + rh), color=None, fill=(0.96, 0.97, 0.98))
            pg.draw_rect(pymupdf.Rect(xsplit, y, R, y + rh), color=None, fill=(1, 0.985, 0.93))
            fr = r["fres"]
            vals = [r["nome"], r["secao"]] + [f"{r[c]:.2f}" for c in COLS] + [fr["sigla"], fr["dims"], fr["prof"], fr["bloco"]]
        x = L
        for j, ((n, w), v) in enumerate(zip(cols, vals)):
            al = "c" if j < 2 or j >= nl else "r"
            txt(pg, x, y + rh * 0.7, v, 8, r is None or j == 2, al, w)
            pg.draw_line((x, y), (x, y + rh), width=0.3 if j != nl else 0.9, color=grid if j != nl else (0, 0, 0))
            x += w
        pg.draw_line((R, y), (R, y + rh), width=0.3, color=grid)
        pg.draw_line((L, y + rh), (R, y + rh), width=0.3, color=grid)
        y += rh
    y += 5 * mm
    notas = [("LEGENDA:  " + "   ".join(f"{s} = {n}" for s, n in SIGLAS), True),
             ("N = força axial; Mx, My = momentos fletores; Qx, Qy = forças cortantes (soma algébrica das hipóteses).", False),
             ("Fundação: dimensões em cm; profundidade de apoio (sapata/tubulão) e comprimento (estaca) em m. "
              "Bloco: A na direção X, B na direção Y.", False),
             ("Para o dimensionamento, aplicar as combinações e coeficientes da NBR 6118 / NBR 6122.", False)]
    for n, b in notas:
        if y > H - 12 * mm:
            pg, y = new_page()
        txt(pg, L, y, n, 7.8 if b else 7.5, b)
        y += 4.2 * mm
    for i, p in enumerate(doc):
        txt(p, R - 22 * mm, H - 10 * mm, f"Página {i + 1}/{doc.page_count}", 7)
    doc.save(str(path))


# ---------------------------------------------------------------------------
# Geometria da fundação em planta (coordenadas locais do pilar, em metros)
# ---------------------------------------------------------------------------
def arranjo_estacas(n: int, s: float, ao_longo_de_y: bool = False) -> list[tuple[float, float]]:
    """Posição dos centros das estacas (disposição padrão), espaçamento s entre eixos."""
    r3 = math.sqrt(3)
    if n <= 1:
        pts = [(0.0, 0.0)]
    elif n == 2:
        pts = [(-s / 2, 0), (s / 2, 0)]
    elif n == 3:
        pts = [(-s / 2, -s * r3 / 6), (s / 2, -s * r3 / 6), (0, s * r3 / 3)]
    elif n == 4:
        pts = [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)]
    elif n == 5:
        a = s / math.sqrt(2)
        pts = [(-a, -a), (a, -a), (a, a), (-a, a), (0, 0)]
    elif n == 6:
        pts = [(x, y) for y in (-s / 2, s / 2) for x in (-s, 0, s)]
    else:
        nc = math.ceil(math.sqrt(n * 1.5))
        nr = math.ceil(n / nc)
        pts = []
        for i in range(n):
            r_, c_ = divmod(i, nc)
            na = min(nc, n - r_ * nc)
            pts.append(((c_ - (na - 1) / 2) * s, ((nr - 1) / 2 - r_) * s))
    if ao_longo_de_y:
        pts = [(-y, x) for x, y in pts]
    return pts


# ---------------------------------------------------------------------------
# Linhas de referência
# ---------------------------------------------------------------------------
def _cluster(vals, tol):
    """Agrupa coordenadas quase iguais. Retorna [(posição, quantidade)]."""
    vals = sorted(vals)
    groups = []
    for v in vals:
        if groups and v - groups[-1][-1] <= tol:
            groups[-1].append(v)
        else:
            groups.append([v])
    out = []
    for g in groups:  # a linha passa exatamente pelo centro de um pilar (o valor mais repetido)
        cnt = {}
        for v in g:
            cnt[round(v, 3)] = cnt.get(round(v, 3), 0) + 1
        pos = min(cnt, key=lambda v: (-cnt[v], v))
        out.append((pos, len(g)))
    return out


def escolher_linhas(vals, min_gap: float, tol: float = 0.025) -> list[float]:
    """Escolhe poucas linhas de referência, distantes entre si pelo menos min_gap,
    passando pelo maior número possível de centros de pilar (programação dinâmica)."""
    cl = _cluster(vals, tol)
    n = len(cl)
    best = [0] * n
    prev = [-1] * n
    for i, (pi, ci) in enumerate(cl):
        best[i], prev[i] = ci, -1
        for j in range(i):
            if pi - cl[j][0] >= min_gap - 1e-9 and best[j] + ci > best[i]:
                best[i], prev[i] = best[j] + ci, j
    if not n:
        return []
    i = max(range(n), key=lambda k: (best[k], -k))
    out = []
    while i >= 0:
        out.append(cl[i][0])
        i = prev[i]
    out = sorted(out)
    return out


def _letters(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# ---------------------------------------------------------------------------
# Desenho de locação (em metros, coordenadas do desenho original)
# ---------------------------------------------------------------------------
def locacao_dxf(data: dict, path: Path, escala: int = 100, min_gap: float = 1.0,
                titulo: str = "PLANTA DE LOCAÇÃO DOS PILARES E CARGAS NA FUNDAÇÃO", fund: dict | None = None) -> dict:
    fund = fund or {}
    pil = [p for p in data["pilares"] if p.get("secao")]
    if not pil:
        raise ValueError("Nenhum pilar com seção encontrada.")
    k = escala / 100.0
    th = 0.20 * k
    doc = ezdxf.new("R2018", setup=True)
    doc.header["$INSUNITS"] = 6
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LTSCALE"] = 0.5 * k
    for name, color, lw, lt in (("LOC-REFERENCIA", 1, 25, "DASHDOT"), ("LOC-PILARES", 7, 50, "CONTINUOUS"),
                                ("LOC-HACHURA", 8, 0, "CONTINUOUS"), ("LOC-TEXTO", 7, 25, "CONTINUOUS"),
                                ("LOC-COTAS", 3, 18, "CONTINUOUS"), ("LOC-CARGAS", 4, 18, "CONTINUOUS"),
                                ("LOC-QUADRO", 7, 25, "CONTINUOUS"), ("LOC-FUNDACAO", 5, 35, "CONTINUOUS"),
                                ("LOC-ESTACAS", 6, 25, "CONTINUOUS"), ("LOC-FUND-OCULTO", 5, 18, "DASHED")):
        lay = doc.layers.add(name, color=color, linetype=lt if lt in doc.linetypes else "CONTINUOUS")
        lay.dxf.lineweight = lw
    if "ENG" not in doc.styles:
        doc.styles.add("ENG", font="arial.ttf")
    msp = doc.modelspace()
    ds = {50: "EZ_M_50_H25_CM", 100: "EZ_M_100_H25_CM"}.get(escala, "EZ_M_100_H25_CM")
    ov = {"dimdec": 1, "dimzin": 8, "dimrnd": 0.1}
    da = {"layer": "LOC-COTAS"}

    def T(text, x, y, h=th, align=TextEntityAlignment.MIDDLE_CENTER, layer="LOC-TEXTO"):
        e = msp.add_text(str(text), height=h, dxfattribs={"layer": layer, "style": "ENG"})
        e.set_placement((x, y), align=align)
        return e

    def half(s):
        if s["tipo"] == "ret":
            return s["bx"] / 200, s["by"] / 200
        return s["d"] / 200, s["d"] / 200

    def fund_geom(p):
        """Entidades da fundação em coordenadas locais do pilar (m) + meia-largura em X e Y."""
        s = p["secao"]
        f = fund.get(p["nome"]) or {}
        t = f.get("tipo")
        rects, circs, ocultos, est = [], [], [], []
        cm = lambda v: (_f(v) or 0) / 100.0
        long_y = s["tipo"] == "ret" and s["by"] > s["bx"]
        if t == "SAP" and cm(f.get("B")) and cm(f.get("L")):
            B, Lr = cm(f.get("B")), cm(f.get("L"))
            rects.append((B, Lr) if long_y or s["tipo"] != "ret" else (Lr, B))
        if t in ("EST", "TUB") and cm(f.get("bA")) and cm(f.get("bB")):
            rects.append((cm(f.get("bA")), cm(f.get("bB"))))
        if t == "EST":
            sec = _secao_estaca(f.get("diam"))
            n = int(_f(f.get("qtd")) or 0)
            if sec and n > 0:
                d = sec[1] / 100.0
                sp = ESPACAMENTO_ESTACAS * (max(sec[1], sec[2]) / 100.0 if sec[0] == "quad" else d)
                if cm(f.get("bA")) and cm(f.get("bB")):
                    ay = cm(f.get("bB")) > cm(f.get("bA"))
                else:
                    ay = long_y
                for (ex, ey) in arranjo_estacas(n, sp, ay):
                    est.append((ex, ey, sec))
        if t == "TUB":
            if cm(f.get("fuste")):
                circs.append(cm(f.get("fuste")) / 2)
            if cm(f.get("base")):
                ocultos.append(cm(f.get("base")) / 2)
        hx_, hy_ = 0.0, 0.0
        for w, h in rects:
            hx_, hy_ = max(hx_, w / 2), max(hy_, h / 2)
        for r in circs + ocultos:
            hx_, hy_ = max(hx_, r), max(hy_, r)
        for ex, ey, sec in est:
            rr = (sec[1] / 200.0) if sec[0] == "circ" else max(sec[1], sec[2]) / 200.0
            hx_, hy_ = max(hx_, abs(ex) + rr), max(hy_, abs(ey) + rr)
        return {"rects": rects, "circs": circs, "ocultos": ocultos, "est": est, "hx": hx_, "hy": hy_}

    geoms = {p["nome"]: fund_geom(p) for p in pil}
    xs = [p["secao"]["cx"] for p in pil]
    ys = [p["secao"]["cy"] for p in pil]
    gm = max([max(g["hx"], g["hy"]) for g in geoms.values()] + [0])
    vx = escolher_linhas(xs, min_gap)          # linhas verticais: A, B, C...
    hy = escolher_linhas(ys, min_gap)          # linhas horizontais: 1, 2, 3... (de cima para baixo)
    hy_desc = sorted(hy, reverse=True)
    mg = max(1.0 * k, gm + 0.4 * k)
    xmin, xmax = min(min(xs), vx[0]) - mg, max(max(xs), vx[-1]) + mg
    ymin, ymax = min(min(ys), hy[0]) - mg, max(max(ys), hy[-1]) + mg
    rb = 0.38 * k  # raio do círculo da referência

    # Linhas de referência com círculos (A, B, C... em cima; 1, 2, 3... à esquerda)
    top = ymax + 2.0 * k
    left = xmin - 2.0 * k
    nomes_v, nomes_h = [], []
    for i, x in enumerate(vx):
        nm = _letters(i)
        nomes_v.append((nm, x))
        msp.add_line((x, ymin), (x, top), dxfattribs={"layer": "LOC-REFERENCIA"})
        msp.add_circle((x, top + rb), rb, dxfattribs={"layer": "LOC-TEXTO"})
        T(nm, x, top + rb, th * 1.6)
    for i, y in enumerate(hy_desc):
        nm = str(i + 1)
        nomes_h.append((nm, y))
        msp.add_line((left, y), (xmax, y), dxfattribs={"layer": "LOC-REFERENCIA"})
        msp.add_circle((left - rb, y), rb, dxfattribs={"layer": "LOC-TEXTO"})
        T(nm, left - rb, y, th * 1.6)

    # Cotas entre as linhas de referência (parciais) e total
    for a, b in zip(vx, vx[1:]):
        msp.add_linear_dim(base=(0, ymax + 0.6 * k), p1=(a, ymax), p2=(b, ymax), dimstyle=ds, override=ov, dxfattribs=da).render()
    if len(vx) > 2:
        msp.add_linear_dim(base=(0, ymax + 1.3 * k), p1=(vx[0], ymax), p2=(vx[-1], ymax), dimstyle=ds, override=ov, dxfattribs=da).render()
    for a, b in zip(hy, hy[1:]):
        msp.add_linear_dim(base=(xmin - 0.6 * k, 0), p1=(xmin, a), p2=(xmin, b), angle=90, dimstyle=ds, override=ov, dxfattribs=da).render()
    if len(hy) > 2:
        msp.add_linear_dim(base=(xmin - 1.3 * k, 0), p1=(xmin, hy[0]), p2=(xmin, hy[-1]), angle=90, dimstyle=ds, override=ov, dxfattribs=da).render()

    # Pilares + cota até a linha de referência mais próxima quando não estão sobre ela
    tol = 0.005
    for p in pil:
        s = p["secao"]
        cx, cy = s["cx"], s["cy"]
        hx, hh = half(s)
        if s["tipo"] == "ret":
            msp.add_lwpolyline(s["pts"], close=True, dxfattribs={"layer": "LOC-PILARES"})
            hatch = msp.add_hatch(color=8, dxfattribs={"layer": "LOC-HACHURA"})
            hatch.paths.add_polyline_path(s["pts"], is_closed=True)
        else:
            msp.add_circle((cx, cy), hx, dxfattribs={"layer": "LOC-PILARES"})
            hatch = msp.add_hatch(color=8, dxfattribs={"layer": "LOC-HACHURA"})
            hatch.paths.add_edge_path().add_arc((cx, cy), hx, 0, 360)
        # fundação (desenhada no ângulo do pilar)
        g = geoms[p["nome"]]
        a = math.radians(s.get("ang") or 0)
        ca, sa = math.cos(a), math.sin(a)
        G = lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)
        for w, h in g["rects"]:
            msp.add_lwpolyline([G(-w / 2, -h / 2), G(w / 2, -h / 2), G(w / 2, h / 2), G(-w / 2, h / 2)], close=True,
                               dxfattribs={"layer": "LOC-FUNDACAO"})
        for r in g["circs"]:
            msp.add_circle((cx, cy), r, dxfattribs={"layer": "LOC-FUNDACAO"})
        for r in g["ocultos"]:
            msp.add_circle((cx, cy), r, dxfattribs={"layer": "LOC-FUND-OCULTO"})
        for ex, ey, sec in g["est"]:
            px, py = G(ex, ey)
            if sec[0] == "circ":
                msp.add_circle((px, py), sec[1] / 200.0, dxfattribs={"layer": "LOC-ESTACAS"})
            else:
                w2, h2 = sec[1] / 200.0, sec[2] / 200.0
                msp.add_lwpolyline([G(ex - w2, ey - h2), G(ex + w2, ey - h2), G(ex + w2, ey + h2), G(ex - w2, ey + h2)],
                                   close=True, dxfattribs={"layer": "LOC-ESTACAS"})
            c = 0.06 * k
            msp.add_line((px - c, py), (px + c, py), dxfattribs={"layer": "LOC-ESTACAS"})
            msp.add_line((px, py - c), (px, py + c), dxfattribs={"layer": "LOC-ESTACAS"})
        ang = f" ({s['ang']:+.1f}°)" if s.get("ang") else ""
        fr = fund_resumo(fund.get(p["nome"]))
        lx, ly = cx + max(hx, g["hx"]) + 0.12 * k, cy + max(hh, g["hy"]) + 0.05 * k
        linhas_txt = [(f"{p['nome']} ({s['txt']}){ang}", th * 1.2, "LOC-TEXTO"),
                      (f"N={p['total']['Axial']:.2f} {data['unidade_forca']}", th, "LOC-CARGAS")]
        if fr["curto"]:
            linhas_txt.append((fr["curto"], th, "LOC-FUNDACAO"))
        yy = ly + th * 0.2 + (len(linhas_txt) - 1) * th * 1.45
        for t_, h_, l_ in linhas_txt:
            T(t_, lx, yy, h_, TextEntityAlignment.BOTTOM_LEFT, l_)
            yy -= th * 1.45
        hx, hh = max(hx, g["hx"]), max(hh, g["hy"])
        xr = min(vx, key=lambda v: abs(v - cx))
        if abs(xr - cx) > tol:   # cota horizontal: linha de referência -> centro do pilar
            msp.add_linear_dim(base=(0, cy - hh - 0.45 * k), p1=(xr, cy), p2=(cx, cy), dimstyle=ds,
                               override=ov, dxfattribs=da).render()
        yr = min(hy, key=lambda v: abs(v - cy))
        if abs(yr - cy) > tol:   # cota vertical
            msp.add_linear_dim(base=(cx - hx - 0.45 * k, 0), p1=(cx, yr), p2=(cx, cy), angle=90, dimstyle=ds,
                               override=ov, dxfattribs=da).render()

    # Título
    T(titulo, (xmin + xmax) / 2, ymin - 1.0 * k, th * 2)
    T(f"ESCALA 1:{escala}", (xmin + xmax) / 2, ymin - 1.55 * k, th * 1.3)

    # Quadro de cargas (só totais)
    uf = data["unidade_forca"]
    heads = ["PILAR", "SEÇÃO", f"N ({uf})", f"Mx ({uf}.m)", f"My ({uf}.m)", f"Qx ({uf})", f"Qy ({uf})"]
    widths = [0.9, 1.1, 1.15, 1.25, 1.25, 1.05, 1.05]
    rt = rows_totais(data, fund)
    com_fund = any(r["fres"]["sigla"] for r in rt)
    if com_fund:
        heads += ["TIPO", "FUNDAÇÃO (cm)", "PROF.(m)", "BLOCO (cm)"]
        widths += [0.8, 3.9, 1.15, 1.9]
    widths = [w * k for w in widths]
    rh = 0.42 * k
    rows = []
    for r in rt:
        row = [r["nome"], r["secao"]] + [f"{r[c]:.2f}" for c in COLS]
        if com_fund:
            fr = r["fres"]
            row += [fr["sigla"], fr["dims"], fr["prof"], fr["bloco"]]
        rows.append(row)
    rows.append(["TOTAL", "", f"{sum(p['total']['Axial'] for p in data['pilares']):.2f}"] + [""] * (len(heads) - 3))
    qx0 = xmax + 2.0 * k
    y0 = top + 2 * rb
    tw = sum(widths)
    n = len(rows) + 1
    T("QUADRO DE CARGAS NA FUNDAÇÃO", qx0, y0 + 0.45 * k, th * 1.4, TextEntityAlignment.BOTTOM_LEFT, "LOC-QUADRO")
    for i in range(n + 1):
        msp.add_line((qx0, y0 - i * rh), (qx0 + tw, y0 - i * rh), dxfattribs={"layer": "LOC-QUADRO"})
    xx = qx0
    for w in [0] + widths:
        xx += w
        msp.add_line((xx, y0), (xx, y0 - n * rh), dxfattribs={"layer": "LOC-QUADRO"})
    for i, row in enumerate([heads] + rows):
        xx = qx0
        for v, w in zip(row, widths):
            T(v, xx + w / 2, y0 - rh * (i + 0.5), th * (1.0 if i == 0 or row[0] == "TOTAL" else 0.95), layer="LOC-QUADRO")
            xx += w
    yn = y0 - n * rh - 0.5 * k
    notas = ["NOTAS:",
             "1. Cotas em centímetros, do eixo das linhas de referência ao centro dos pilares.",
             f"2. Cargas na fundação em {uf} e {uf}.m, valores característicos (sem majorar),",
             f"   soma das hipóteses: {', '.join(data['hipoteses']).lower()}.",
             "3. N = força axial; Mx, My = momentos fletores; Qx, Qy = forças cortantes.",
             "4. Conferir a locação com a arquitetura e o levantamento topográfico antes da marcação."]
    if com_fund:
        notas += ["5. Fundação: dimensões em cm; prof. de apoio (sapata/tubulão) e comprimento (estaca) em m.",
                  f"   Estacas em disposição padrão, espaçamento {ESPACAMENTO_ESTACAS:g} x Ø entre eixos. "
                  "Bloco: A na direção X, B na direção Y.",
                  "   " + "  ".join(f"{s_}={n_}" for s_, n_ in SIGLAS)]
    for i, t in enumerate(notas):
        T(t, qx0, yn - i * th * 1.9, th * (1.1 if i == 0 else 0.95), TextEntityAlignment.TOP_LEFT, "LOC-QUADRO")
    doc.saveas(str(path))
    return {"verticais": [(nm, round(x, 3)) for nm, x in nomes_v], "horizontais": [(nm, round(y, 3)) for nm, y in nomes_h]}
