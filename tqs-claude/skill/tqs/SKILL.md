---
name: tqs
description: Trabalhar com projetos estruturais do TQS pela API Python oficial (TQSDwg, TQSBuild, TQSExec). Use quando o usuario pedir para ler, conferir, extrair dados, gerar relatorios, renomear ou automatizar desenhos, pavimentos e edificios do TQS.
---

# TQS pela API Python oficial

## Onde as coisas ficam (padrao)
- Projetos (edificios): `C:\TQS\<NOME DO EDIFICIO>\...` (pastas por pavimento, `ESPACIAL`, `GERAIS`, `FUNDAC`...).
- Programas: `C:\TQSW\EXEC`.
- API Python, manual e exemplos: `C:\TQSW\EXEC\PYTHON`
  (`TQSPythonInterface-*.whl`, `Programacao_TQS_Python.pdf`, exemplos `TST*.PY`).

## Como trabalhar
1. Comece com a ferramenta `testar_conexao`. Se falhar, pare e explique o erro.
2. Antes de escrever codigo, consulte `listar_exemplos_tqs` e `ler_exemplo_tqs`.
   Use apenas funcoes que aparecem nos exemplos ou no manual. Nao invente metodos.
3. Use `listar_edificios` e `listar_arquivos` para achar o edificio e os arquivos.
   Confirme com o usuario o edificio e o pavimento certos.
4. Rode codigo com `executar_script_tqs`, sempre com `print()` dos resultados.

## Padroes da API (dos exemplos oficiais)
```python
from TQS import TQSDwg, TQSBuild, TQSExec

dwg = TQSDwg.Dwg()
if dwg.file.Open(r"C:\TQS\EDIFICIO\TIPO\DESENHO") != 0:   # 0 = abriu
    print("Nao abri o desenho")

build = TQSBuild.Building()
build.file.Open("EDIFICIO")   # nome relativo a C:\TQS
```
- Arquivos texto do TQS costumam estar em `cp1252`.

## Seguranca (obrigatorio)
- Leitura e livre. Para ALTERAR desenhos, pavimentos, criterios ou rodar
  processamento global: explique o que vai mudar e peca confirmacao antes.
- Antes de alterar, faca copia do arquivo (ex.: `ARQUIVO_BKP_aaaammdd.DWG`).
- Nunca apague arquivos do projeto.
- O engenheiro responsavel confere o resultado: avise que dados extraidos
  e calculos devem ser verificados no proprio TQS.

## Respostas
- Responda em portugues do Brasil, com linguagem simples.
- Ao final, diga quais arquivos foram lidos ou alterados.
