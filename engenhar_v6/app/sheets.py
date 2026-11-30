"""Montagem das pranchas (folha, moldura, carimbo, viewport em escala) e geração de PDF.

Cada prancha de saída é o próprio desenho original (nada é redesenhado) com um
layout de papel "PRANCHA" novo:
  - modo "encaixar": moldura + carimbo Engenhar + viewport do desenho na escala escolhida;
  - modo "original": o desenho já tem moldura e carimbo; a viewport mostra exatamente a
    moldura, na escala em que ela foi desenhada;
  - modo "layout": o DWG já tem a prancha montada num layout; ele é usado como está.
O PDF é gerado a partir desse layout, em tamanho real de folha (escala garantida).
"""
from __future__ import annotations

import re
from pathlib import Path

import ezdxf
from ezdxf.addons import Importer
from ezdxf.addons.drawing import Frontend, RenderContext, config as dcfg, layout as dlayout, pymupdf as dpdf
from ezdxf.enums import TextEntityAlignment

from . import config

STAMP_W = 180.0
STAMP_H = 104.0
GAP = 6.0
PAD = 3.0
L_FRAME, L_STAMP, L_TXT, L_CUT, L_VP = "ENG-MOLDURA", "ENG-CARIMBO", "ENG-CARIMBO-TXT", "ENG-CORTE", "ENG-VIEWPORT"

DEFAULT_PENS = {  # cor ACI -> espessura (mm). Padrão comum em escritórios de estrutura.
    1: 0.15, 2: 0.20, 3: 0.30, 4: 0.25, 5: 0.35, 6: 0.40, 7: 0.25, 8: 0.10, 9: 0.10,
}
DEFAULT_PEN_OTHER = 0.18


# ---------------------------------------------------------------------------
# Escala e formato
# ---------------------------------------------------------------------------
def sheet_dims(fmt: str):
    w, h, (ml, mr, mt, mb) = config.SHEETS[fmt]
    return w, h, (ml, mr, mt, mb)


def stamp_block_size(project: dict) -> tuple[float, float]:
    tpl = project.get("_template_size")
    w, h = (tpl if tpl else (STAMP_W, STAMP_H))
    notes = (project.get("notas") or "").strip()
    if notes and project.get("notas_todas", True):
        lines = sum(max(1, len(l) // 95 + 1) for l in notes.splitlines())
        h += lines * 2.5 * 1.7 + 10
    return w, h


def _fits(fmt, s, dw_mm, dh_mm, sw, sh):
    w, h, (ml, mr, mt, mb) = sheet_dims(fmt)
    iw, ih = w - ml - mr, h - mt - mb
    pw, ph = dw_mm / s + 2 * PAD, dh_mm / s + 2 * PAD
    if pw <= iw - sw - GAP and ph <= ih:
        return "esquerda"
    if pw <= iw and ph <= ih - sh - GAP:
        return "acima"
    return None


def plan(item: dict, project: dict) -> dict:
    """Escolhe formato e escala para o modo 'encaixar'."""
    ext = item.get("extensao")
    u = float(item.get("unidade_mm") or 1)
    if not ext:
        raise ValueError("Desenho vazio.")
    dw, dh = (ext[2] - ext[0]) * u, (ext[3] - ext[1]) * u
    sw, sh = stamp_block_size(project)
    fmt_pref = item.get("formato") or project.get("formato", "auto")
    esc_item = item.get("escala")
    pref = int(project.get("escala_preferida") or 50)
    if esc_item and str(esc_item) != "auto":
        scales = [int(esc_item)]
    else:
        scales = [s for s in config.STANDARD_SCALES if s >= pref] or [pref]
    fmts = config.SHEET_ORDER_SMALL_TO_BIG if fmt_pref == "auto" else [fmt_pref]
    if fmt_pref == "auto":
        maxf = project.get("formato_max", "A0")
        fmts = fmts[: fmts.index(maxf) + 1]
    for s in scales:
        for f in fmts:
            where = _fits(f, s, dw, dh, sw, sh)
            if where:
                return {"formato": f, "escala": s, "posicao": where}
    # não coube: maior formato, menor escala que caiba (mesmo fora da lista)
    f = fmts[-1]
    w, h, (ml, mr, mt, mb) = sheet_dims(f)
    s_need = max(dw / (w - ml - mr - 2 * PAD), dh / (h - mt - mb - sh - GAP - 2 * PAD))
    s = next((x for x in config.STANDARD_SCALES if x >= s_need), int(s_need) + 1)
    return {"formato": f, "escala": s, "posicao": "acima", "aviso": f"Só coube na escala 1:{s}."}


# ---------------------------------------------------------------------------
# Elementos gráficos
# ---------------------------------------------------------------------------
def _layers(doc):
    for name, color, lw in ((L_FRAME, 7, 50), (L_STAMP, 7, 35), (L_TXT, 7, 18), (L_CUT, 8, 13), (L_VP, 8, 13)):
        if name not in doc.layers:
            lay = doc.layers.add(name, color=color)
            lay.dxf.lineweight = lw
    doc.layers.get(L_VP).dxf.plot = 0
    if "ENG" not in doc.styles:
        doc.styles.add("ENG", font="arial.ttf")


def _rect(lay, x0, y0, x1, y1, layer):
    lay.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": layer})


def _fit_h(text: str, width: float, h: float) -> float:
    n = max(1, len(text))
    return max(1.2, min(h, width / (0.62 * n)))


def _txt(lay, text, x, y, h, width=None, align=TextEntityAlignment.LEFT, layer=L_TXT):
    text = str(text or "")
    if width:
        h = _fit_h(text, width, h)
    t = lay.add_text(text, height=h, dxfattribs={"layer": layer, "style": "ENG"})
    t.set_placement((x, y), align=align)
    return t


def draw_frame(lay, w, h, m):
    ml, mr, mt, mb = m
    _rect(lay, 0, 0, w, h, L_CUT)                       # linha de corte (borda da folha)
    _rect(lay, ml, mb, w - mr, h - mt, L_FRAME)         # moldura (NBR 10068)


def draw_stamp(lay, x1, y0, fields: dict):
    """Carimbo padrão Engenhar. (x1, y0) = canto inferior direito, dentro da moldura."""
    W, H = STAMP_W, STAMP_H
    x0 = x1 - W
    _rect(lay, x0, y0, x1, y0 + H, L_STAMP)
    rows = [14, 9, 9, 9, 18, 9, 9, 14, 13]  # de cima para baixo, soma = 104
    ys = [y0 + H]
    for r in rows:
        ys.append(ys[-1] - r)
    for y in ys[1:-1]:
        lay.add_line((x0, y), (x1, y), dxfattribs={"layer": L_STAMP})

    def cell(row, label, value, xa, xb, hv=2.6):
        top, bot = ys[row], ys[row + 1]
        _txt(lay, label, xa + 1.5, top - 2.8, 1.6, layer=L_TXT)
        _txt(lay, value, xa + 1.5, bot + 1.6, hv, width=(xb - xa - 3))

    xm = x0 + 110
    lay.add_line((xm, ys[0]), (xm, ys[1]), dxfattribs={"layer": L_STAMP})
    _txt(lay, fields.get("empresa") or "ENGENHAR", x0 + 3, ys[1] + 4.2, 6, width=104)
    _txt(lay, "PROJETO ESTRUTURAL", xm + 3, ys[1] + 5, 3.2, width=64)
    cell(1, "CLIENTE", fields.get("cliente"), x0, x1)
    cell(2, "OBRA", fields.get("obra"), x0, x1)
    cell(3, "ENDEREÇO", fields.get("endereco"), x0, x1)
    top, bot = ys[4], ys[5]
    _txt(lay, "TÍTULO DA PRANCHA", x0 + 1.5, top - 2.8, 1.6)
    _txt(lay, fields.get("titulo"), x0 + W / 2, bot + 5.5, 4.5, width=W - 6, align=TextEntityAlignment.BOTTOM_CENTER)
    xa = x0 + 110
    lay.add_line((xa, ys[5]), (xa, ys[6]), dxfattribs={"layer": L_STAMP})
    cell(5, "PAVIMENTO", fields.get("pavimento") or "-", x0, xa)
    cell(5, "ESCALA", fields.get("escala"), xa, x1)
    xb, xc = x0 + 60, x0 + 110
    for x in (xb, xc):
        lay.add_line((x, ys[6]), (x, ys[7]), dxfattribs={"layer": L_STAMP})
    cell(6, "DATA", fields.get("data"), x0, xb)
    cell(6, "REVISÃO", fields.get("revisao"), xb, xc)
    cell(6, "DESENHO", fields.get("desenho"), xc, x1)
    xr = x0 + 110
    lay.add_line((xr, ys[7]), (xr, ys[8]), dxfattribs={"layer": L_STAMP})
    cell(7, "RESPONSÁVEL TÉCNICO", fields.get("rt"), x0, xr)
    cell(7, "CREA / CAU", fields.get("crea"), xr, x1)
    xf = x0 + 60
    lay.add_line((xf, ys[8]), (xf, ys[9]), dxfattribs={"layer": L_STAMP})
    _txt(lay, "FOLHA", x0 + 1.5, ys[8] - 2.8, 1.6)
    _txt(lay, fields.get("folha"), x0 + 30, ys[9] + 2.5, 6, width=54, align=TextEntityAlignment.BOTTOM_CENTER)
    cell(8, "ARQUIVO", fields.get("arquivo"), xf, x1, hv=2.2)


_PH = re.compile(r"\{([A-Za-z_]+)\}")


def template_info(path: Path) -> dict:
    doc = ezdxf.readfile(str(path))
    from ezdxf import bbox
    ext = bbox.extents(doc.modelspace(), fast=True)
    if not ext.has_data:
        raise ValueError("Modelo de carimbo vazio.")
    u = config.INSUNITS_TO_MM.get(doc.header.get("$INSUNITS", 4), 1.0)
    w = (ext.extmax.x - ext.extmin.x) * u
    h = (ext.extmax.y - ext.extmin.y) * u
    fields = sorted({m.group(1).lower() for e in doc.modelspace().query("TEXT MTEXT ATTDEF")
                     for m in _PH.finditer(e.dxf.get("text", "") or "")} |
                    {e.dxf.tag.lower() for e in doc.modelspace().query("ATTDEF")})
    return {"tamanho": [round(w, 1), round(h, 1)], "campos": fields}


def draw_template_stamp(doc, lay, x1, y0, tpl_path: Path, fields: dict):
    """Carimbo do usuário: desenho em mm com textos {CAMPO} ou ATTDEF de mesma tag."""
    src = ezdxf.readfile(str(tpl_path))
    from ezdxf import bbox
    ext = bbox.extents(src.modelspace(), fast=True)
    u = config.INSUNITS_TO_MM.get(src.header.get("$INSUNITS", 4), 1.0)
    name = "ENG_CARIMBO_USUARIO"
    if name not in doc.blocks:
        imp = Importer(src, doc)
        blk = doc.blocks.new(name, base_point=(ext.extmax.x, ext.extmin.y))
        imp.import_entities(src.modelspace(), blk)
        imp.finalize()
    blk = doc.blocks.get(name)
    up = {k.upper(): str(v or "") for k, v in fields.items()}
    # textos com {CAMPO} são copiados como texto preenchido no layout (o bloco fica sem eles)
    ins = lay.add_blockref(name, (x1, y0), dxfattribs={"xscale": u, "yscale": u, "layer": L_STAMP})
    for e in list(blk):
        if e.dxftype() in ("TEXT", "MTEXT"):
            txt = e.dxf.text
            if _PH.search(txt):
                new = _PH.sub(lambda m: up.get(m.group(1).upper(), ""), txt)
                c = e.copy()
                c.dxf.text = new
                c.translate(-ext.extmax.x, -ext.extmin.y, 0)
                c.scale_uniform(u)
                c.translate(x1, y0, 0)
                lay.add_entity(c)
                blk.delete_entity(e)
        elif e.dxftype() == "ATTDEF":
            tag = e.dxf.tag.upper()
            a = ins.add_attrib(tag, up.get(tag, ""), insert=(0, 0))
            a.dxf.height = e.dxf.height * u
            a.dxf.insert = ((e.dxf.insert.x - ext.extmax.x) * u + x1, (e.dxf.insert.y - ext.extmin.y) * u + y0)
            a.dxf.layer = L_TXT


# ---------------------------------------------------------------------------
# Montagem
# ---------------------------------------------------------------------------
def _open_source(dxf_path: Path):
    doc = ezdxf.readfile(str(dxf_path))
    if doc.dxfversion < "AC1015":  # R12 não tem layouts: copia para um DXF novo
        new = ezdxf.new("R2018")
        new.header["$INSUNITS"] = doc.header.get("$INSUNITS", 0)
        imp = Importer(doc, new)
        imp.import_modelspace()
        imp.finalize()
        doc = new
    return doc


def _fresh_layout(doc, name, w, h, keep: str | None = None):
    for lay in list(doc.layouts):
        if not lay.is_modelspace and lay.name == name:
            doc.layouts.delete(name)
    lay = doc.layouts.new(name)
    lay.page_setup(size=(w, h), margins=(0, 0, 0, 0), units="mm")
    for other in [l.name for l in doc.layouts if not l.is_modelspace and l.name not in (name, keep)]:
        try:
            doc.layouts.delete(other)
        except Exception:
            pass
    doc.layouts.set_active_layout(name)
    return lay


def build_sheet(item: dict, project: dict, fields: dict, out_dxf: Path) -> dict:
    """Gera o DXF da prancha. Retorna informações para o PDF (layout, tamanho, escala)."""
    doc = _open_source(Path(item["dxf"]))
    _layers(doc)
    modo = item.get("modo", "encaixar")
    info: dict = {"modo": modo}

    if modo == "layout":
        lay = doc.layouts.get(item["layout"])
        pw, ph = item.get("papel_mm") or [0, 0]
        if not pw:
            e = item.get("extensao") or [0, 0, 841, 594]
            pw, ph = e[2] - e[0], e[3] - e[1]
        for other in [l.name for l in doc.layouts if not l.is_modelspace and l.name != lay.name]:
            doc.layouts.delete(other)
        doc.layouts.set_active_layout(lay.name)
        info.update(layout=lay.name, w=pw, h=ph, escala_txt="conforme desenho", formato=_nearest_sheet(pw, ph))
    elif modo == "original":
        fr = item["moldura"]
        r, k, fmt = fr["rect"], fr["k"], fr["folha"]
        w, h, _ = sheet_dims(fmt)
        if fr.get("retrato"):
            w, h = h, w
        lay = _fresh_layout(doc, "PRANCHA", w, h)
        _rect(lay, 0, 0, w, h, L_CUT)
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        lay.add_viewport(center=(w / 2, h / 2), size=(w, h), view_center_point=(cx, cy),
                         view_height=r[3] - r[1], dxfattribs={"layer": L_VP})
        den = k * float(item.get("unidade_mm") or 1)
        std = min(config.STANDARD_SCALES, key=lambda s: abs(s - den))
        esc = f"1:{std}" if abs(std - den) / std < 0.03 else "conforme desenho"
        info.update(layout="PRANCHA", w=w, h=h, escala_txt=esc, formato=fmt)
    else:
        p = plan(item, project)
        fmt, s = p["formato"], p["escala"]
        w, h, m = sheet_dims(fmt)
        ml, mr, mt, mb = m
        lay = _fresh_layout(doc, "PRANCHA", w, h)
        draw_frame(lay, w, h, m)
        sw, sh = stamp_block_size(project)
        x1, y0 = w - mr, mb
        fields = {**fields, "escala": f"1:{s}"}
        tpl = project.get("_template_path")
        if tpl and Path(tpl).exists():
            draw_template_stamp(doc, lay, x1, y0, Path(tpl), fields)
            th = project["_template_size"][1]
        else:
            draw_stamp(lay, x1, y0, fields)
            th = STAMP_H
        notes = (project.get("notas") or "").strip()
        if notes and project.get("notas_todas", True):
            _txt(lay, "NOTAS GERAIS", x1 - sw + 1.5, y0 + sh - 4, 2.5)
            mt_ = lay.add_mtext(notes, dxfattribs={"layer": L_TXT, "style": "ENG", "char_height": 2.0,
                                                   "width": sw - 3})
            mt_.set_location((x1 - sw + 1.5, y0 + sh - 7))
        ext = item["extensao"]
        u = float(item.get("unidade_mm") or 1)
        dw, dh = (ext[2] - ext[0]) * u / s + 2 * PAD, (ext[3] - ext[1]) * u / s + 2 * PAD
        if p["posicao"] == "esquerda":
            ax0, ay0, ax1, ay1 = ml, mb, w - mr - sw - GAP, h - mt
        else:
            ax0, ay0, ax1, ay1 = ml, mb + sh + GAP, w - mr, h - mt
        cx, cy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
        lay.add_viewport(center=(cx, cy), size=(dw, dh),
                         view_center_point=((ext[0] + ext[2]) / 2, (ext[1] + ext[3]) / 2),
                         view_height=dh * s / u, dxfattribs={"layer": L_VP})
        info.update(layout="PRANCHA", w=w, h=h, escala_txt=f"1:{s}", formato=fmt, aviso=p.get("aviso"))
    out_dxf.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(str(out_dxf))
    info["dxf"] = str(out_dxf)
    return info


def _nearest_sheet(w, h):
    w, h = max(w, h), min(w, h)
    best = min(config.SHEETS, key=lambda f: abs(config.SHEETS[f][0] - w) + abs(config.SHEETS[f][1] - h))
    bw, bh, _ = config.SHEETS[best]
    return best if abs(bw - w) < 15 and abs(bh - h) < 15 else f"{round(w)}x{round(h)}"


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
def _pen_override(pens: dict):
    def f(entity, props):
        try:
            props.lineweight = float(pens.get(int(props.pen), pens.get("outras", DEFAULT_PEN_OTHER)))
        except Exception:
            pass
    return f


def render_pdf(dxf_path: Path, layout_name: str, w: float, h: float, project: dict) -> bytes:
    doc = ezdxf.readfile(str(dxf_path))
    lay = doc.layouts.get(layout_name) if layout_name != "Model" else doc.modelspace()
    ctb = project.get("_ctb_path")
    ctx = RenderContext(doc, ctb=ctb if ctb and Path(ctb).exists() else "")
    cor = project.get("pdf_cor", "preto")
    cfg = dcfg.Configuration(
        background_policy=dcfg.BackgroundPolicy.WHITE,
        color_policy=dcfg.ColorPolicy.BLACK if cor == "preto" else (
            dcfg.ColorPolicy.MONOCHROME_LIGHT_BG if cor == "cinza" else dcfg.ColorPolicy.COLOR),
        lineweight_policy=dcfg.LineweightPolicy.ABSOLUTE,
        min_lineweight=0.05,
    )
    be = dpdf.PyMuPdfBackend()
    fe = Frontend(ctx, be, config=cfg)
    if project.get("espessuras", "penas") == "penas" and not ctb:
        pens = {int(k): float(v) for k, v in (project.get("penas") or DEFAULT_PENS).items() if str(k).isdigit()}
        fe.push_property_override_function(_pen_override(pens))
    fe.draw_layout(lay, finalize=True)
    page = dlayout.Page(w, h, dlayout.Units.mm, margins=dlayout.Margins.all(0))
    return be.get_pdf_bytes(page, settings=dlayout.Settings(fit_page=False, scale=1))


def thumbnail(dxf_path: Path, layout_name: str, out_png: Path):
    doc = ezdxf.readfile(str(dxf_path))
    lay = doc.modelspace() if layout_name in (None, "Model") else doc.layouts.get(layout_name)
    ctx = RenderContext(doc)
    be = dpdf.PyMuPdfBackend()
    cfg = dcfg.Configuration(background_policy=dcfg.BackgroundPolicy.WHITE,
                             color_policy=dcfg.ColorPolicy.BLACK,
                             lineweight_policy=dcfg.LineweightPolicy.RELATIVE)
    Frontend(ctx, be, config=cfg).draw_layout(lay, finalize=True)
    page = dlayout.Page(240, 170, dlayout.Units.mm, margins=dlayout.Margins.all(4))
    png = be.get_pixmap_bytes(page, fmt="png", settings=dlayout.Settings(fit_page=True), dpi=50)
    out_png.write_bytes(png)
