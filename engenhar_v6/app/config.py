"""Regras do organizador: tipos de prancha, palavras-chave, pavimentos e ordem.

Tudo que é "regra de escritório" fica aqui, para ser ajustado sem mexer no resto.
Os textos são comparados sem acento e em minúsculas (ver classifier.normalize).
"""

# ---------------------------------------------------------------------------
# Tipos de prancha
# grupo: infra | pilares | nivel | complementar | pendente
# ---------------------------------------------------------------------------
TYPES = {
    "LOCACAO":     {"nome": "Locação",                 "codigo": "LOCACAO",   "grupo": "infra"},
    "ESTACAS":     {"nome": "Estacas / tubulões",      "codigo": "ESTACAS",   "grupo": "infra"},
    "BLOCOS":      {"nome": "Blocos / sapatas",        "codigo": "BLOCOS",    "grupo": "infra"},
    "BALDRAME":    {"nome": "Vigas baldrame",          "codigo": "BALDRAME",  "grupo": "infra"},
    "ARRIMO":      {"nome": "Muro de arrimo / cortina","codigo": "ARRIMO",    "grupo": "infra"},
    "LAJE_PISO":   {"nome": "Laje de piso / radier",   "codigo": "PISO",      "grupo": "infra"},
    "PILARES":     {"nome": "Pilares",                 "codigo": "PILARES",   "grupo": "pilares"},
    "FORMA":       {"nome": "Forma",                   "codigo": "FORMA",     "grupo": "nivel"},
    "VIGAS":       {"nome": "Armação de vigas",        "codigo": "VIGAS",     "grupo": "nivel"},
    "LAJE":        {"nome": "Armação de laje",         "codigo": "LAJE",      "grupo": "nivel"},
    "ESCADA":      {"nome": "Escada",                  "codigo": "ESCADA",    "grupo": "complementar"},
    "DETALHES":    {"nome": "Detalhes / notas gerais", "codigo": "DETALHES",  "grupo": "complementar"},
    "A_CLASSIFICAR": {"nome": "A CLASSIFICAR",         "codigo": "A_CLASSIFICAR", "grupo": "pendente"},
}

# Ordem padrão (pesquisa: sequência de execução da obra).
INFRA_ORDER = ["LOCACAO", "ESTACAS", "BLOCOS", "BALDRAME", "ARRIMO", "LAJE_PISO"]
LEVEL_ORDER = ["FORMA", "VIGAS", "LAJE"]          # dentro de cada pavimento
COMPLEMENTAR_ORDER = ["ESCADA", "DETALHES"]

DEFAULT_RULES = {
    "escada": "fim",        # "fim" ou "apos_pavimento"
}

# ---------------------------------------------------------------------------
# Palavras-chave. Cada entrada: (regex, peso). Procuradas em:
#   - títulos (textos grandes, atributos de carimbo)  -> peso x 3
#   - nome do arquivo                                  -> peso x 3
#   - demais textos                                    -> peso x 1
#   - nomes de layers                                  -> peso x 0.5
# ---------------------------------------------------------------------------
KEYWORDS = {
    "LOCACAO": [
        (r"\bloca(cao|coes)\b", 10), (r"\bgabarito\b", 6),
        (r"locacao (dos |de )?(pilares|estacas|eixos)", 14), (r"\bplanta de cargas\b", 6),
    ],
    "ESTACAS": [
        (r"\bestacas?\b", 8), (r"\btubul(ao|oes)\b", 9), (r"\bhelice continua\b", 6),
        (r"\barrasamento\b", 5), (r"\bstrauss\b", 6), (r"armacao (das |de )?estacas", 14),
    ],
    "BLOCOS": [
        (r"\bblocos?\b", 8), (r"\bsapatas?\b", 9), (r"armacao (dos |de )?blocos", 14),
        (r"\bblocos? de (coroamento|fundacao)\b", 12),
    ],
    "BALDRAME": [
        (r"\bbaldrames?\b", 12), (r"\bvigas? de fundacao\b", 12), (r"\bcintas?\b", 5),
        (r"\bvb ?\d+", 2),
    ],
    "ARRIMO": [
        (r"\barrimo\b", 14), (r"\bcortina\b", 10), (r"\bmuro\b", 5), (r"\bcontencao\b", 8),
    ],
    "LAJE_PISO": [
        (r"\bradier\b", 14), (r"\blaje de piso\b", 12), (r"\bcontrapiso\b", 4), (r"\bpiso\b", 2),
    ],
    "PILARES": [
        (r"\bpilares\b", 9), (r"\bpilar\b", 4), (r"\blances?\b", 5), (r"\barranque\b", 4),
        (r"(armacao|detalhamento) (dos |de )?pilares", 14), (r"\bpilar(es)? - ", 4),
    ],
    "FORMA": [
        (r"\bformas?\b", 10), (r"\bplanta de formas?\b", 14), (r"\bformas? do\b", 8),
        (r"\bfôrmas?\b", 10), (r"\bcorte [a-z]-[a-z]\b", 2),
    ],
    "VIGAS": [
        (r"\bvigas\b", 7), (r"(armacao|detalhamento) (das |de )?vigas", 14),
        (r"\bestribos?\b", 2),
    ],
    "LAJE": [
        (r"\blajes?\b", 6), (r"(armacao|detalhamento) (das |de )?lajes?", 14),
        (r"\b(armadura|armacao) (positiva|negativa)\b", 10), (r"\bpositiva\b", 3), (r"\bnegativa\b", 3),
    ],
    "ESCADA": [
        (r"\bescadas?\b", 12), (r"\bdegraus?\b", 4), (r"\bpatamar\b", 4), (r"\brampa\b", 4),
    ],
    "DETALHES": [
        (r"\bdetalhes?\b", 5), (r"\bnotas gerais\b", 10), (r"\bresumo (de|do) aco\b", 8),
        (r"\bquadro de\b", 3), (r"\bespecificac", 4), (r"\bcaixa de passagem\b", 4),
    ],
}

# Sinais de conteúdo (contagem de textos que casam); peso por ocorrência, com teto.
CONTENT_SIGNALS = {
    "VIGAS":   [(r"^v ?\d+[a-z]?\b.*\d+ ?x ?\d+", 0.6, 12), (r"^\d+ ?n ?\d+", 0.25, 6)],
    "LAJE":    [(r"c ?/ ?\d+", 0.25, 8)],
    "FORMA":   [(r"^l ?\d+[a-z]?\b.*h ?= ?\d+", 0.8, 10), (r"^p ?\d+[a-z]?\b ?\(?\d+ ?x ?\d+", 0.4, 8)],
    "PILARES": [(r"\blance\b", 1.0, 6)],
    "ESTACAS": [(r"\bestaca\b", 0.5, 5)],
    "BLOCOS":  [(r"^b ?\d+\b", 0.4, 6)],
}

# Layers típicos (nome do layer, já normalizado)
LAYER_HINTS = {
    "LOCACAO": [r"loca", r"eixo"],
    "ESTACAS": [r"estaca", r"tubul"],
    "BLOCOS":  [r"bloco", r"sapata"],
    "BALDRAME": [r"baldrame"],
    "PILARES": [r"pilar"],
    "FORMA":   [r"forma"],
    "VIGAS":   [r"viga", r"ferro", r"arma"],
    "LAJE":    [r"laje"],
    "ESCADA":  [r"escada"],
}

# ---------------------------------------------------------------------------
# Pavimentos. rank define a ordem (de baixo para cima).
# ---------------------------------------------------------------------------
LEVEL_PATTERNS = [
    # (regex, função -> (rank, nome, codigo))
    (r"\b(\d+)\s*(?:o|º|°|ª)?\s*sub-?solo\b", lambda m: (-int(m.group(1)), f"{m.group(1)}º Subsolo", f"SUB{m.group(1)}")),
    (r"\bsub-?solo\b", lambda m: (-1, "Subsolo", "SUB")),
    (r"\b(fundacao|infraestrutura)\b", lambda m: (-0.5, "Fundação", "FUND")),
    (r"\bterreo\b", lambda m: (0, "Térreo", "TERREO")),
    (r"\bmezanino\b", lambda m: (0.5, "Mezanino", "MEZ")),
    (r"\b(\d+)\s*(?:o|º|°|ª)?\s*(?:pav(?:imento|\.)?|andar|piso)\b", lambda m: (int(m.group(1)), f"{int(m.group(1))}º Pavimento", f"{int(m.group(1))}PAV")),
    (r"\b(primeiro)\s+(pavimento|andar)\b", lambda m: (1, "1º Pavimento", "1PAV")),
    (r"\b(segundo)\s+(pavimento|andar)\b", lambda m: (2, "2º Pavimento", "2PAV")),
    (r"\b(terceiro)\s+(pavimento|andar)\b", lambda m: (3, "3º Pavimento", "3PAV")),
    (r"\b(pavimento )?tipo\b", lambda m: (50, "Pavimento tipo", "TIPO")),
    (r"\b(cobertura|telhado|atico|forro)\b", lambda m: (900, "Cobertura", "COB")),
    (r"\bbarrilete\b", lambda m: (950, "Barrilete", "BARR")),
    (r"\bcasa de maquinas\b", lambda m: (960, "Casa de máquinas", "CMAQ")),
    (r"\b(caixa d.? ?agua|cx\.? ?d.? ?agua|reservatorio( superior)?)\b", lambda m: (990, "Caixa d'água", "CXAGUA")),
]

# Pavimentos sugeridos no seletor da interface
LEVEL_CHOICES = [
    (-2, "2º Subsolo", "SUB2"), (-1, "Subsolo", "SUB"), (0, "Térreo", "TERREO"),
    (0.5, "Mezanino", "MEZ"), (1, "1º Pavimento", "1PAV"), (2, "2º Pavimento", "2PAV"),
    (3, "3º Pavimento", "3PAV"), (4, "4º Pavimento", "4PAV"), (5, "5º Pavimento", "5PAV"),
    (50, "Pavimento tipo", "TIPO"), (900, "Cobertura", "COB"), (950, "Barrilete", "BARR"),
    (990, "Caixa d'água", "CXAGUA"),
]

# ---------------------------------------------------------------------------
# Folhas (NBR 10068): tamanho, margens (esq, dir, sup, inf) em mm
# ---------------------------------------------------------------------------
SHEETS = {
    "A0": (1189, 841, (25, 10, 10, 10)),
    "A1": (841, 594, (25, 10, 10, 10)),
    "A2": (594, 420, (25, 7, 7, 7)),
    "A3": (420, 297, (25, 7, 7, 7)),
}
SHEET_ORDER_SMALL_TO_BIG = ["A3", "A2", "A1", "A0"]
STANDARD_SCALES = [20, 25, 50, 75, 100, 125, 150, 200, 250, 500, 1000]

# Unidades do DXF ($INSUNITS) -> fator para mm
INSUNITS_TO_MM = {1: 25.4, 2: 304.8, 4: 1.0, 5: 10.0, 6: 1000.0, 14: 100.0}

# Campos do carimbo (chave, rótulo)
STAMP_FIELDS = [
    ("empresa", "Empresa"), ("cliente", "Cliente"), ("obra", "Obra"), ("endereco", "Endereço"),
    ("rt", "Responsável técnico"), ("crea", "CREA / CAU"), ("data", "Data"), ("revisao", "Revisão"),
    ("desenho", "Desenho"),
]
