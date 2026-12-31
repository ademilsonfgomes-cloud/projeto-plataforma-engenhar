# Edifício Saint Etienne (Betim): lajes

**Situação:** em andamento. O modelo e as cargas estão montados; faltam as confirmações abaixo para fechar o JSON final.

Formas REV.0009, 15 níveis, C40, cobrimento de 1,5 cm. As vigas são de outro projetista; aqui só se dimensionam as lajes. As espessuras de todas as 153 lajes vieram das pranchas (`h=`).

## Arquivos

- `SAINT_ETIENNE_REV0009_lajes.json`: projeto do Engenhar Lajes V93, com o IFC, as paredes e as cargas de cada nível.
- `EDIFICIO_SAINT_ETIENNE_REV0009.ifc`: IFC montado das pranchas de forma REV.0009.
- `EDIFICIO_SAINT_ETIENNE_do_TQS.ifc`: IFC extraído do arquivo do TQS.
- `MODELO_E_CARGAS_REV0009.md`: níveis, cargas e o que foi assumido.
- `paredes/`: paredes do arquitetônico sobre as lajes.
- `Saint_Etienne_Engenhar_Lajes_Story.mp4`: vídeo do Instagram Story.

## Pranchas de laje (REV 00)

Pasta `pranchas/`. São 12 pranchas em DXF, cada uma também em PDF. O arquivo `SAINT_ETIENNE_PRANCHAS_LAJES_REV00.pdf` junta todas (26 folhas).

- Ordem: 01 Térreo, 02 Mezanino, 03 Rampa, 04 Estacionamento, 05 3º pav (Tipo-1), 06 Tipo 4º a 8º (×5), 07 9º, 08 10º, 09 Cobertura, 10 Casa de Máquina, 11 Caixa d'Água e 12 Cobertura da Caixa d'Água.
- O programa numera as lajes como L1, L2… A correspondência com a forma (L101…) está em `00_CORRESPONDENCIA_LAJES.md`.
- O carimbo sai sem responsável técnico e sem CREA. Preencher antes de emitir.

## Pranchas no padrão do estrutural (31/12, para aprovação)

`pranchas_padrao_estrutural/SAINT_ETIENNE_LAJES_FL59a71_REV00.pdf`: folhas 59 a 71 de 71, com a planta de forma do estrutural ao fundo e o carimbo do projeto original (BASE Engenharia). O DXF sai depois da aprovação do PDF, inserido abaixo das folhas que já existem no arquivo do estrutural.

## Situação (28/12)

- Rampa lançada: L124 e L119 no Térreo, e R1 no novo nível "Rampa".
- Guarda-corpos lançados no 3º pavimento e no Mezanino.
- Mezanino com carga de loja, Cobertura como laje sem acesso e caixa d'água com as 7 caixas de 5.000 L.
- `SAINT_ETIENNE_REV0009_lajes_cobrimento3cm.json`: mesma versão com cobrimento de 3 cm, para usar no nível da caixa d'água.

## Pendências

1. Confirmar com a obra as 7 caixas de 5.000 L.
2. Conferir a inclinação da rampa: cerca de 29% pela estrutura e 21,34% no arquitetônico.
