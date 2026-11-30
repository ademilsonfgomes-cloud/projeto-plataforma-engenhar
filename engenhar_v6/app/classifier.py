"""Leitura e classificação de um desenho (DXF).

Identifica, para cada desenho:
  - tipo da prancha (locação, estacas, forma, vigas...) com grau de confiança;
  - pavimento (térreo, 1º pav, cobertura...);
  - unidade e extensão do desenho;
  - se o desenho já vem montado em folha (moldura + carimbo), e em que escala;
  - layouts de papel com conteúdo (um DWG pode ter várias pranchas).
Nunca chuta: abaixo do limite de confiança, o tipo fica "A_CLASSIFICAR".
"""
from __future__ import annotations

import re
import statistics
import unicodedata
from collections import Counter
from pathlib import Path

import ezdxf
from ezdxf import bbox

from . import config

MAX_TEXTS = 30000
MIN_SCORE = 12          # pontuação mínima para aceitar um tipo
MIN_MARGIN = 1.25       # o 1º colocado precisa ser 25% maior que o 2º


# ---------------------------------------------------------------------------
# Texto
# ---------------------------------------------------------------------------
def normalize(s: str) -> str:
    s = str(s or "")
    s = re.sub(r"%%[dD]", "o", s)           # código de grau do AutoCAD
    s = s.replace("°", "o").replace("º", "o").replace("ª", "a")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace("_", " ")
    s = re.sub(r"[\r\n\t]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _text_of(e) -> tuple[str, float] | None:
    t = e.dxftype()
    try:
        if t == "TEXT" or t == "ATTRIB":
            return e.dxf.text, float(e.dxf.get("height", 0) or 0)
        if t == "MTEXT":
            return e.plain_text(), float(e.dxf.get("char_height", 0) or 0)
    except Exception:
        return None
    return None


def collect_texts(doc, layout) -> list[dict]:
    """Textos de um layout, incluindo atributos e textos dentro de blocos (carimbos)."""
    out: list[dict] = []
    seen_blocks: set[str] = set()
    for e in layout:
        if len(out) >= MAX_TEXTS:
            break
        r = _text_of(e)
        if r:
            out.append({"t": r[0], "h": r[1], "src": "ent", "layer": e.dxf.get("layer", "")})
            continue
        if e.dxftype() == "INSERT":
            sy = abs(float(e.dxf.get("yscale", 1) or 1))
            for a in getattr(e, "attribs", []):
                r = _text_of(a)
                if r:
                    out.append({"t": r[0], "h": r[1], "src": "attrib", "layer": a.dxf.get("layer", "")})
            name = e.dxf.name
            if name in seen_blocks:
                continue
            seen_blocks.add(name)
            blk = doc.blocks.get(name)
            if blk is None:
                continue
            for be in blk:
                r = _text_of(be)
                if r:
                    out.append({"t": r[0], "h": r[1] * sy, "src": "block", "layer": be.dxf.get("layer", "")})
    for o in out:
        o["n"] = normalize(o["t"])
    return [o for o in out if o["n"]]


def _titles(texts: list[dict]) -> list[dict]:
    """Textos que provavelmente são títulos: grandes, atributos, ou começando com palavra de título."""
    heights = [o["h"] for o in texts if o["h"] > 0]
    med = statistics.median(heights) if heights else 0
    starts = re.compile(r"^(planta|armacao|armadura|detalhamento|detalhe|forma|locacao|corte|"
                        r"estacas?|blocos?|sapatas?|pilares|vigas|lajes?|escada|baldrame|arrimo|"
                        r"cortina|radier|notas)\b")
    out = []
    for o in texts:
        big = med > 0 and o["h"] >= 1.8 * med
        if o["src"] == "attrib" or big or (starts.match(o["n"]) and len(o["n"]) <= 90):
            out.append(o)
    return out


# ---------------------------------------------------------------------------
# Classificação
# ---------------------------------------------------------------------------
_KW = {k: [(re.compile(p), w) for p, w in v] for k, v in config.KEYWORDS.items()}
_SIG = {k: [(re.compile(p), w, cap) for p, w, cap in v] for k, v in config.CONTENT_SIGNALS.items()}
_LAY = {k: [re.compile(p) for p in v] for k, v in config.LAYER_HINTS.items()}
_LEVELS = [(re.compile(p), f) for p, f in config.LEVEL_PATTERNS]
_LEVELS.insert(5, (re.compile(r"\bpav(?:imento|\.)?\s*(\d+)\b"),
                   lambda m: (int(m.group(1)), f"{int(m.group(1))}º Pavimento", f"{int(m.group(1))}PAV")))

OVERRIDES = [  # termo no título -> tipo, aplicado sobre o vencedor indicado
    (re.compile(r"\bescadas?\b"), "ESCADA", {"LAJE", "FORMA", "VIGAS", "DETALHES"}),
    (re.compile(r"\b(baldrames?|vigas? de fundacao|cintas?)\b"), "BALDRAME", {"VIGAS", "FORMA", "BLOCOS"}),
    (re.compile(r"\b(arrimo|cortina|contencao)\b"), "ARRIMO", {"VIGAS", "FORMA", "DETALHES", "LAJE"}),
    (re.compile(r"\b(radier|laje de piso)\b"), "LAJE_PISO", {"LAJE", "FORMA"}),
    (re.compile(r"\bloca(cao|coes)\b.*\b(pilares|estacas|eixos)\b"), "LOCACAO", {"PILARES", "ESTACAS", "BLOCOS"}),
]


def score_types(texts: list[dict], filename: str, layers: list[str]) -> dict[str, float]:
    titles = _titles(texts)
    title_set = list(dict.fromkeys(o["n"] for o in titles))
    other_set = list(dict.fromkeys(o["n"] for o in texts))[:5000]
    fname = normalize(Path(filename).stem.replace("-", " "))
    scores: dict[str, float] = {k: 0.0 for k in _KW}
    for k, rules in _KW.items():
        for rx, w in rules:
            nt = sum(1 for s in title_set if rx.search(s))
            no = sum(1 for s in other_set if rx.search(s))
            scores[k] += w * 3 * min(nt, 2) + w * 3 * (1 if rx.search(fname) else 0) + w * min(no, 3)
    for k, sigs in _SIG.items():
        for rx, w, cap in sigs:
            n = sum(1 for o in texts if rx.search(o["n"]))
            scores[k] += min(n * w, cap)
    for k, rxs in _LAY.items():
        for lay in layers:
            if any(rx.search(lay) for rx in rxs):
                scores[k] += 2
    scores["_titles"] = title_set + [fname]  # type: ignore[assignment]
    return scores


def decide_type(scores: dict) -> tuple[str, float, list]:
    title_strs = scores.pop("_titles", [])
    ranked = sorted(((v, k) for k, v in scores.items()), reverse=True)
    top_v, top_k = ranked[0]
    second_v = ranked[1][0] if len(ranked) > 1 else 0
    for rx, target, over in OVERRIDES:
        if top_k in over and top_v >= MIN_SCORE and any(rx.search(s) for s in title_strs):
            # o título é explícito (ex.: "vigas baldrame"): a regra de prioridade decide
            return target, 0.9, [(target, "título")] + [(k, round(v, 1)) for v, k in ranked[:3]]
    ranked_out = [(k, round(v, 1)) for v, k in ranked[:4]]
    if top_v < MIN_SCORE or (second_v > 0 and top_v < MIN_MARGIN * second_v):
        conf = 0.0 if top_v < MIN_SCORE else min(0.49, top_v / (top_v + second_v))
        return "A_CLASSIFICAR", round(conf, 2), ranked_out
    conf = top_v / (top_v + second_v) if (top_v + second_v) else 1
    return top_k, round(min(conf, 0.99), 2), ranked_out


def detect_level(texts: list[dict], filename: str):
    """Retorna (rank, nome, codigo) ou None. Títulos e nome do arquivo têm prioridade."""
    def find(strings):
        c: Counter = Counter()
        found = {}
        for s in strings:
            for rx, f in _LEVELS:
                m = rx.search(s)
                if m:
                    lv = f(m)
                    c[lv[2]] += 1
                    found[lv[2]] = lv
                    break
        if not c:
            return None
        return found[c.most_common(1)[0][0]]

    fname = normalize(Path(filename).stem.replace("-", " "))
    titles = [o["n"] for o in _titles(texts)]
    return find([fname]) or find(titles) or find([o["n"] for o in texts[:3000]])


# ---------------------------------------------------------------------------
# Geometria: unidade, extensão, moldura
# ---------------------------------------------------------------------------
def _layout_extents(layout):
    try:
        ext = bbox.extents(layout, fast=True)
    except Exception:
        return None
    if not ext.has_data:
        return None
    (x0, y0, _), (x1, y1, _) = ext.extmin, ext.extmax
    if x1 - x0 <= 0 or y1 - y0 <= 0:
        return None
    return [x0, y0, x1, y1]


def guess_unit_mm(doc, ext, texts=None) -> tuple[float, str]:
    """Unidade do desenho (mm por unidade).

    Confere o cabeçalho com a altura dos textos: no papel eles ficam entre ~0,4 e 25 mm
    (supondo plotagem entre 1:25 e 1:200). O CYPECAD, por exemplo, grava "mm" no
    cabeçalho de desenhos feitos em metros."""
    hs = sorted(o["h"] for o in (texts or []) if o["h"] > 0)
    med = hs[len(hs) // 2] if hs else 0
    hdr = config.INSUNITS_TO_MM.get(doc.header.get("$INSUNITS", 0))

    def ok(u):
        return med > 0 and 0.4 <= med * u / 100 <= 25

    if hdr and (not med or ok(hdr)):
        return hdr, "cabeçalho do arquivo"
    for unit, nome in ((1.0, "mm"), (10.0, "cm"), (1000.0, "m")):
        if ok(unit):
            extra = "; o cabeçalho indicava outra unidade" if hdr else ""
            return unit, f"{nome} (pela altura dos textos{extra})"
    if hdr:
        return hdr, "cabeçalho do arquivo"
    if not ext:
        return 1.0, "padrão (mm)"
    w = max(ext[2] - ext[0], ext[3] - ext[1])
    if w < 400:
        return 1000.0, "estimada pelo tamanho (m)"
    if w < 20000:
        return 10.0, "estimada pelo tamanho (cm)"
    return 1.0, "estimada pelo tamanho (mm)"


_FRAME_BLOCK = re.compile(r"(^|[^a-z])(a0|a1|a2|a3|a4|folha|formato|carimbo|selo|margem|moldura|legenda)([^a-z]|$)")


def _rects(layout):
    for e in layout.query("LWPOLYLINE POLYLINE"):
        try:
            if not e.is_closed:
                continue
            pts = [tuple(p[:2]) for p in (e.get_points("xy") if e.dxftype() == "LWPOLYLINE" else
                                          [v.dxf.location for v in e.vertices])]
        except Exception:
            continue
        if len(pts) not in (4, 5):
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        yield [min(xs), min(ys), max(xs), max(ys)]


def detect_frame(doc, layout, ext, unit_mm=1.0):
    """Procura moldura de folha. Retorna dict(rect, folha, k) com k = unidades do desenho por mm de papel.

    As folhas A0-A3 têm a mesma proporção; vence a combinação folha/escala que dá escala padrão
    (ex.: moldura de 4205 x 2970 cm = A1 em 1:50, e não A0 em 1:35,4)."""
    if not ext:
        return None
    cands = list(_rects(layout))
    for ins in layout.query("INSERT"):
        if _FRAME_BLOCK.search(normalize(ins.dxf.name)):
            try:
                b = bbox.extents([ins], fast=True)
                if b.has_data:
                    cands.append([b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y])
            except Exception:
                pass
    area_ext = (ext[2] - ext[0]) * (ext[3] - ext[1])
    options = []
    for r in cands:
        w, h = r[2] - r[0], r[3] - r[1]
        if w <= 0 or h <= 0 or w * h < 0.7 * area_ext:
            continue
        for sname, (sw, sh, _m) in config.SHEETS.items():
            for (fw, fh) in ((sw, sh), (sh, sw)):
                k1, k2 = w / fw, h / fh
                if abs(k1 - k2) / max(k1, k2) < 0.02:
                    k = (k1 + k2) / 2
                    den = k * unit_mm
                    std = min(config.STANDARD_SCALES + [1, 2, 5, 10], key=lambda s: abs(s - den))
                    err = abs(std - den) / std
                    options.append((err > 0.01, -(w * h), err, {"rect": r, "folha": sname, "k": k, "retrato": fh > fw}))
    if not options:
        return None
    options.sort(key=lambda o: o[:3])
    return options[0][3]


_PILAR = re.compile(r"^p ?(\d{1,3})[a-z]?\b")


def analyze(dxf_path: Path, filename: str) -> dict:
    doc = ezdxf.readfile(str(dxf_path))
    msp = doc.modelspace()
    layers = [normalize(l.dxf.name) for l in doc.layers]

    paper = []
    for lay in doc.layouts:
        if lay.is_modelspace:
            continue
        n = sum(1 for e in lay if e.dxftype() != "VIEWPORT")
        if n >= 5:
            paper.append(lay.name)

    msp_texts = collect_texts(doc, msp)
    ext = _layout_extents(msp)
    unit_mm, unit_src = guess_unit_mm(doc, ext, msp_texts)
    frame = detect_frame(doc, msp, ext, unit_mm)

    results = []
    base = {"unidade_mm": unit_mm, "unidade_origem": unit_src}

    def classify(texts, fname, extra):
        sc = score_types(texts, fname, layers)
        tipo, conf, ranking = decide_type(sc)
        lv = detect_level(texts, fname)
        pilares = sorted({int(m.group(1)) for o in texts if (m := _PILAR.match(o["n"]))})
        title = next((o["t"] for o in sorted(_titles(texts), key=lambda o: -o["h"])
                      if len(o["n"]) > 6 and any(rx.search(o["n"]) for rules in _KW.values() for rx, _ in rules)), "")
        r = {**base, **extra, "tipo": tipo, "confianca": conf, "ranking": ranking,
             "nivel": ({"rank": lv[0], "nome": lv[1], "codigo": lv[2]} if lv else None),
             "pilares": pilares, "titulo_original": title.strip()[:120], "n_textos": len(texts)}
        return r

    if paper and (len(paper) > 1 or not frame):
        # Pranchas já montadas em layouts de papel: uma prancha por layout.
        for name in paper:
            lay = doc.layouts.get(name)
            lay_texts = collect_texts(doc, lay)
            texts = lay_texts + msp_texts if len(paper) == 1 else (lay_texts or msp_texts)
            pw, ph = float(lay.dxf.get("paper_width", 0) or 0), float(lay.dxf.get("paper_height", 0) or 0)
            lext = _layout_extents(lay)
            results.append(classify(texts, filename + (" " + name if len(paper) > 1 else ""), {
                "layout": name, "modo": "layout", "extensao": lext,
                "papel_mm": [pw, ph] if pw > 0 and ph > 0 else None}))
        return {"pranchas": results}

    mode = "original" if frame else "encaixar"
    results.append(classify(msp_texts, filename, {
        "layout": "Model", "modo": mode, "extensao": ext, "moldura": frame}))
    return {"pranchas": results}
