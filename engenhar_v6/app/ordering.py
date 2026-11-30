"""Ordenação das pranchas, nomes de arquivo, títulos e conferências."""
from __future__ import annotations

import re
from collections import defaultdict

from . import config

TITLES = {
    "LOCACAO": "PLANTA DE LOCAÇÃO",
    "ESTACAS": "DETALHAMENTO DE ESTACAS",
    "BLOCOS": "DETALHAMENTO DE BLOCOS / SAPATAS",
    "BALDRAME": "VIGAS BALDRAME",
    "ARRIMO": "MURO DE ARRIMO / CORTINA",
    "LAJE_PISO": "LAJE DE PISO / RADIER",
    "PILARES": "DETALHAMENTO DE PILARES",
    "FORMA": "PLANTA DE FORMA",
    "VIGAS": "ARMAÇÃO DE VIGAS",
    "LAJE": "ARMAÇÃO DE LAJES",
    "ESCADA": "ESCADA",
    "DETALHES": "DETALHES E NOTAS GERAIS",
    "A_CLASSIFICAR": "A CLASSIFICAR",
}


def _natural(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s or "")]


def sort_key(it: dict, rules: dict):
    tipo = it["tipo"]
    grupo = config.TYPES[tipo]["grupo"]
    lv = it.get("nivel") or {}
    lrank = lv.get("rank", 10000) if lv else 10000
    tie = (_natural(it.get("arquivo", "")), _natural(it.get("layout", "")))
    if grupo == "infra":
        return (0, config.INFRA_ORDER.index(tipo), 0, 0, tie)
    if grupo == "pilares":
        return (1, 0, 0, 0, tie)
    if grupo == "nivel":
        return (2, lrank, config.LEVEL_ORDER.index(tipo), 0, tie)
    if tipo == "ESCADA" and rules.get("escada") == "apos_pavimento" and lv:
        return (2, lrank, len(config.LEVEL_ORDER), 0, tie)
    if grupo == "complementar":
        return (3, config.COMPLEMENTAR_ORDER.index(tipo), lrank, 0, tie)
    return (4, 0, 0, 0, tie)


def auto_order(items: list[dict], rules: dict) -> list[dict]:
    return sorted(items, key=lambda it: sort_key(it, rules))


def title_for(it: dict) -> str:
    if it.get("titulo"):
        return it["titulo"]
    base = TITLES.get(it["tipo"], it["tipo"])
    lv = it.get("nivel")
    if lv and config.TYPES[it["tipo"]]["grupo"] in ("nivel",) or (lv and it["tipo"] == "ESCADA"):
        return f"{base} - {lv['nome'].upper()}"
    return base


def file_names(ordered: list[dict], prefix: str = "EST") -> list[str]:
    names, used = [], defaultdict(int)
    for i, it in enumerate(ordered, 1):
        code = config.TYPES[it["tipo"]]["codigo"]
        lv = it.get("nivel")
        parts = [f"{i:02d}", prefix, code]
        if lv and (config.TYPES[it["tipo"]]["grupo"] == "nivel" or it["tipo"] == "ESCADA"):
            parts.append(lv["codigo"])
        base = "_".join(p for p in parts if p)
        key = base[3:]
        used[key] += 1
        names.append(base)
    return names


def checks(items: list[dict]) -> list[dict]:
    """Conferências. Só aponta; quem decide é o engenheiro."""
    out = []

    def add(nivel, msg):
        out.append({"nivel": nivel, "msg": msg})

    if not items:
        return out
    pend = [it for it in items if it["tipo"] == "A_CLASSIFICAR"]
    for it in pend:
        add("erro", f"'{it['arquivo']}'{' / ' + it['layout'] if it.get('layout') not in (None, 'Model') else ''}: "
                    "não foi possível identificar o tipo. Escolha o tipo na lista.")
    tipos = {it["tipo"] for it in items}
    for t in ("LOCACAO", "PILARES"):
        if t not in tipos:
            add("aviso", f"Nenhuma prancha de {config.TYPES[t]['nome'].lower()} encontrada.")
    if not tipos & {"ESTACAS", "BLOCOS", "LAJE_PISO"}:
        add("aviso", "Nenhuma prancha de fundação (estacas, blocos/sapatas ou radier) encontrada.")

    # Pavimentos: forma/vigas/laje sem nível e conjuntos incompletos
    per_level = defaultdict(set)
    names = {}
    for it in items:
        if config.TYPES[it["tipo"]]["grupo"] != "nivel":
            continue
        lv = it.get("nivel")
        if not lv:
            add("aviso", f"'{it['arquivo']}' ({config.TYPES[it['tipo']]['nome']}): pavimento não identificado.")
            continue
        per_level[lv["rank"]].add(it["tipo"])
        names[lv["rank"]] = lv["nome"]
    for rank, ts in sorted(per_level.items()):
        falta = [config.TYPES[t]["nome"].lower() for t in config.LEVEL_ORDER if t not in ts]
        if falta:
            add("aviso", f"{names[rank]}: falta {', '.join(falta)}.")
    numbered = sorted(r for r in per_level if isinstance(r, int) and 1 <= r < 50)
    for a, b in zip(numbered, numbered[1:]):
        if b - a > 1:
            add("aviso", f"Pavimentos pulados entre {a}º e {b}º pavimento.")

    # Duplicidades
    seen = defaultdict(list)
    for it in items:
        lv = (it.get("nivel") or {}).get("codigo", "") if config.TYPES[it["tipo"]]["grupo"] == "nivel" else ""
        seen[(it["tipo"], lv)].append(it["arquivo"])
    for (t, lv), arqs in seen.items():
        if len(arqs) > 1 and t not in ("DETALHES", "A_CLASSIFICAR", "PILARES", "VIGAS", "LAJE"):
            add("info", f"{config.TYPES[t]['nome']} {lv}: {len(arqs)} pranchas ({', '.join(arqs[:4])}). Confira se não há repetição.")

    # Pilares: numeração e correspondência locação x pilares
    loc = set().union(*[set(it.get("pilares") or []) for it in items if it["tipo"] == "LOCACAO"]) if "LOCACAO" in tipos else set()
    pil = set().union(*[set(it.get("pilares") or []) for it in items if it["tipo"] == "PILARES"]) if "PILARES" in tipos else set()
    if loc:
        gaps = sorted(set(range(1, max(loc) + 1)) - loc)
        if gaps:
            add("aviso", "Locação: numeração de pilares com saltos (faltam " + ", ".join(f"P{n}" for n in gaps[:15]) +
                ("…" if len(gaps) > 15 else "") + ").")
    if loc and pil:
        a, b = sorted(loc - pil), sorted(pil - loc)
        if a:
            add("aviso", "Pilares na locação sem detalhamento: " + ", ".join(f"P{n}" for n in a[:15]) + ("…" if len(a) > 15 else ""))
        if b:
            add("aviso", "Pilares detalhados que não aparecem na locação: " + ", ".join(f"P{n}" for n in b[:15]) + ("…" if len(b) > 15 else ""))
    return out
