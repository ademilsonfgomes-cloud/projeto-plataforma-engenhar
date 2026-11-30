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
2. Para abrir e gravar **DWG**, instale o **ODA File Converter** (gratuito):
   https://www.opendesign.com/guestfiles/oda_file_converter
   Sem ele, o programa funciona com **DXF**.
3. Dê dois cliques em **`iniciar.bat`**. Na primeira vez ele prepara tudo, o que leva 1 ou 2 minutos.
   Depois, o navegador abre sozinho em `http://127.0.0.1:8765`.

Tudo roda **no seu computador**. Nenhum desenho é enviado para a internet.
Os arquivos de trabalho e as entregas ficam na pasta `trabalho/`, ao lado do programa.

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
app/converter.py   DWG <-> DXF (ODA File Converter ou LibreDWG)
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
