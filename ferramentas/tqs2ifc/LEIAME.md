# TQS → IFC (formas)

Converte o lançamento de um edifício TQS (arquivo `.TQS`, que é um zip) em IFC 2x3, que o Engenhar Lajes lê.

Passos usados no Saint Etienne:
1. Descompactar o `.TQS`.
2. Converter `<pavimento>/Modelo.DWG` (DWG R10) em JSON com LibreDWG: `dwgread -O JSON -o X.json Modelo.DWG`.
3. `tqs2ifc.py` lê as camadas de forma do TQS:
   - 1 = faces de viga;
   - 2 = pilar que nasce; 3 = pilar que passa; 4 = pilar que morre;
   - 8/11 = nome e seção das vigas;
   - 9/12 = nome e seção dos pilares;
   - 10/13 = nome e espessura das lajes;
   - 138 = X de vazio.
4. `mkifc.py` monta os pavimentos e gera o IFC. As cotas vêm do `EDIFICIO.BDE`.

Limitações:
- Só geometria: pilares, vigas b×h e lajes maciças com h.
- Cargas não são importadas.
- Vigas curvas saem em trechos retos.
- Lajes de contorno curvo ficam fora do cálculo no app.
