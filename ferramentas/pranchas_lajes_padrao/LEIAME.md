# Pranchas de laje no padrão do estrutural do cliente

Monta as folhas de armação das lajes com a cara das pranchas do estrutural (DWG REV.0009): a planta de forma do próprio estrutural ao fundo, as armaduras do Engenhar Lajes por cima, a coluna de notas e o carimbo do projeto original.

Passos usados no Saint Etienne:
1. `prim.py est.dxf est_prim.pkl`: primitivas do DXF do estrutural (o DWG convertido com LibreDWG).
2. `node dumpdr.js projeto.json drw.json`: desenhos de forma, positiva e negativa de cada pavimento, tirados do Engenhar Lajes. Usa uma cópia do HTML que só expõe as funções de desenho; o programa não é alterado.
3. `reglv.py` e depois `reg2lv.py`: encaixam cada pavimento na folha de forma do estrutural, pelas linhas das vigas.
4. `main.py`: monta as folhas e tira as sobreposições de texto.
5. `render.py saida.pdf`: gera o PDF.

Conferência do cálculo, por fora: `node res.js projeto.json res.json` e depois `python3 cmp.py res.json`.
