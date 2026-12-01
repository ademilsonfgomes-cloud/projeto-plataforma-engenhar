# Engenhar CAD AI V6 — Organizador de pranchas estruturais

Você arrasta os desenhos (DWG ou DXF, de TQS, CYPECAD ou feitos à mão). O programa:

1. **lê cada desenho** (título, carimbo, textos e layers) e identifica o **tipo** e o **pavimento**;
2. **coloca na ordem** do projeto (abaixo);
3. **confere** o conjunto: faltas, pavimentos pulados, numeração de pilares e locação × pilares;
4. **monta as pranchas** na folha (A0–A3, NBR 10068) com **carimbo** e **escala real**;
5. **entrega**: PDF único, um PDF por prancha, DXF/DWG por prancha, lista de pranchas e um ZIP.

Quando não tem certeza, ele **não chuta**: marca **A CLASSIFICAR** e você escolhe o tipo na lista.

## Ordem padrão (sequência de execução da obra)

| Grupo | Pranchas |
|---|---|
| Infraestrutura | Locação → Estacas/tubulões → Blocos/sapatas → Vigas baldrame → Arrimo/cortina → Laje de piso/radier |
| Pilares | Detalhamento de pilares |
| Cada pavimento, de baixo para cima | Forma → Vigas → Laje (Térreo, 1º Pav, 2º Pav… Cobertura, Caixa d'água) |
| Complementares | Escada (ou logo depois do pavimento onde nasce, se você escolher) → Detalhes/notas |

Os nomes dos arquivos seguem o padrão `NN_EST_TIPO_PAVIMENTO`, por exemplo `01_EST_LOCACAO` e `09_EST_FORMA_1PAV`.

## Como instalar (Windows)

1. Instale o **Python 3.11 ou mais novo**: https://www.python.org/downloads/
   (na instalação, marque **"Add python.exe to PATH"**).
2. Dê dois cliques em **`iniciar.bat`**. Na primeira vez ele prepara tudo e **baixa sozinho o leitor de DWG**
   (LibreDWG, gratuito), o que leva 1 ou 2 minutos.
3. (Opcional) Para **gravar** as pranchas em **DWG**, instale o **ODA File Converter** (gratuito):
   https://www.opendesign.com/guestfiles/oda_file_converter
   Sem ele, as pranchas saem em **DXF**, que abre em qualquer CAD e pode ser salvo como DWG.
   Depois, o navegador abre sozinho em `http://127.0.0.1:8765`.

Tudo roda **no seu computador**. Nenhum desenho é enviado para a internet.
Os arquivos de trabalho e as entregas ficam na pasta `trabalho/`, ao lado do programa.

## Cargas e locação (planta de cargas do CYPECAD)

Na aba **Cargas e locação**, envie a planta de cargas (DWG ou DXF). O programa:

- lê o quadro de cada pilar ("P1: Hipótese | Axial | Mx | My | Qx | Qy") e **soma as hipóteses**
  (peso próprio + cargas permanentes + sobrecarga...): N, Mx, My, Qx e Qy totais por pilar e o **total geral**;
- gera o **quadro de cargas em PDF** (A4 deitado) e em planilha, com as colunas da fundação
  (TIPO, DIMENSÕES, PROF./COMPR., BLOCO) e a legenda das siglas
  (HC = hélice contínua, ESC = escavada, STR = Strauss, PM = pré-moldada, RAI = raiz, TUB = tubulão, SAP = sapata).
  Pilar sem fundação definida sai com a linha em branco, para preencher à mão;
- desenha a **locação**: poucas **linhas de referência** (A, B, C... em cima; 1, 2, 3... à esquerda),
  distantes entre si pelo menos 1,00 m (ajustável), passando pelo centro do maior número de pilares.
  Pilar fora de uma linha recebe **cota até a linha mais próxima**. O quadro de cargas vai na própria prancha.
- **Adicionar locação às pranchas** coloca a locação na lista, pronta para sair com carimbo (A1, 1:100).

### Fundação de cada pilar (só dimensões, sem cálculo)

Escolha a **fundação padrão da obra** e depois clique num pilar (ou marque vários) para preencher:

| Tipo | Campos |
|---|---|
| Sapata | B, L, h, h0 (cm) e profundidade de apoio (m) |
| Estaca + bloco | tipo de estaca, Ø ou seção (cm; "20x20" para pré-moldada quadrada), quantidade, comprimento (m); bloco A (dir. X), B (dir. Y) e h (cm) |
| Tubulão + bloco | Ø fuste, Ø base, altura da base (cm), profundidade (m); bloco opcional |

Ao salvar, o programa refaz sozinho o **quadro (PDF e planilha)** e a **prancha de locação**, inclusive a que já
está na lista de pranchas. Na planta ele desenha a fundação em volta de cada pilar (no ângulo do pilar):
sapata B x L (L no lado maior do pilar), bloco A x B, estacas na disposição padrão com **3 x Ø entre eixos**,
tubulão com o fuste e a base tracejada; e escreve um resumo embaixo da carga (ex.: `HC 2xØ30 L=8.00`).

Os valores são os característicos (sem majorar), como vêm do CYPECAD.

## Como usar

1. **Pranchas**: arraste os arquivos ou a pasta inteira. Confira a lista, ajuste o tipo e o pavimento quando precisar e arraste para mudar a ordem.
2. **Projeto e carimbo**: preencha cliente, obra, responsável técnico, revisão e as notas gerais. Escolha o formato, a escala preferida, a cor do PDF e a espessura das penas.
3. **Gerar entrega**: escolha o que quer receber e clique em **Gerar pranchas**.

### Os três tipos de montagem

- **Montar na folha**: o desenho solto vai para uma folha nova, com moldura e carimbo. O programa escolhe a menor folha em que o desenho cabe na escala preferida (ou na que você fixar).
- **Já é prancha**: o desenho já tem moldura e carimbo (comum em arquivos do TQS). O programa reconhece a moldura e a escala, por exemplo A1 em 1:50, e plota do jeito que está.
- **Layout original**: o DWG já tem a prancha montada num layout. Se houver vários layouts, cada um vira uma prancha.

### Seu próprio carimbo

Desenhe o carimbo em DWG/DXF em **milímetros**, na escala 1:1 do papel. Onde vão os dados, escreva textos como
`{TITULO}`, `{PAVIMENTO}`, `{ESCALA}`, `{FOLHA}`, `{ARQUIVO}`, `{CLIENTE}`, `{OBRA}`, `{ENDERECO}`,
`{RT}`, `{CREA}`, `{DATA}`, `{REVISAO}`, `{DESENHO}` e `{EMPRESA}`.
Também funcionam atributos (ATTDEF) com esses nomes.
Envie o arquivo em *Projeto e carimbo → Enviar modelo de carimbo*. O canto inferior direito do seu desenho fica encostado no canto da moldura.

### Espessura das linhas

Por padrão, a espessura sai **pela cor** (tabela de penas editável na tela), como num CTB.
Se você enviar o seu arquivo **`.ctb`**, ele passa a valer.

## Para o desenvolvedor

```
app/config.py      regras: tipos, palavras-chave, pavimentos, ordem, folhas
app/classifier.py  leitura do DXF e classificação (tipo, pavimento, unidade, moldura, layouts)
app/ordering.py    ordem, nomes de arquivo, títulos e conferências
app/sheets.py      montagem da folha (moldura, carimbo, viewport em escala) e PDF
app/converter.py   DWG <-> DXF (lê com LibreDWG ou ODA; grava DWG com ODA)
app/cargas.py      planta de cargas -> quadro de cargas (PDF/xlsx) + locação com linhas de referência
app/project.py     projeto de trabalho e geração da entrega
app/server.py      servidor local (só 127.0.0.1)
web/index.html     interface
tests/             desenhos de exemplo e testes (python -m pytest tests)
```

Para ajustar o reconhecimento ao padrão do seu escritório, edite as palavras-chave em `app/config.py`.

## Limites desta versão

- PDF de entrada não é aceito: para montar a folha, o programa precisa do desenho vetorial (DWG/DXF).
- Nos modos "Já é prancha" e "Layout original", o carimbo de origem é mantido; o programa não escreve por cima dele.
- Fontes SHX do CAD são trocadas por uma fonte TrueType parecida no PDF.
- A conferência de pilares usa os rótulos `P1`, `P2`… encontrados nos textos.

## Versão para navegador (sem instalar nada)

`navegador/Engenhar_CAD_AI.html` roda direto no navegador (Chrome ou Edge), com dois cliques no arquivo.
Precisa de internet para carregar o leitor de DWG e o gerador de PDF; os dados ficam só naquele navegador.

1. **Cargas e fundação** — planta de cargas do CYPECAD (DWG/DXF) → quadro de cargas (PDF e CSV), fundação por
   pilar (sapata, estaca + bloco, tubulão + bloco; só dimensões e armadura), agrupamento S1/B1/T1, quantitativos e
   importação da planilha preenchida.
2. **Prancha de locação** — linhas de referência A, B, C… / 1, 2, 3…, cotas, fundações desenhadas em planta,
   quadros e carimbo; PDF em tamanho real e DXF.
3. **Pranchas da obra** — arraste todos os DWG/DXF da obra (ou a pasta). O programa lê cada desenho, identifica
   tipo e pavimento, coloca na ordem (infra → pilares → forma/vigas/laje por pavimento → complementares) e monta
   cada prancha no padrão Engenhar: desenho à esquerda com título, notas executivas e carimbo com a logo à direita,
   índice de pranchas na primeira e "FOLHA nn/NN". Desenhos que já são pranchas (moldura e carimbo do TQS/CYPECAD)
   ou layouts de papel saem como estão, em tamanho real. Gera um PDF único com todas e a lista de pranchas (CSV);
   cada folha também sai em PDF e DXF.
4. **Projeto e carimbo** — dados do carimbo, notas executivas, escala preferida, prefixo e posição da escada.
