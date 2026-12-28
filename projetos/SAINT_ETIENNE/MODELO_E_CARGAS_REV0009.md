# Saint Etienne — modelo das pranchas de forma REV.0009 + cargas (proposta)

**Arquivos**
- `EDIFICIO_SAINT_ETIENNE_REV0009.ifc`: modelo lido das pranchas de forma `PROJ-EX-EST-SAINT-ETIENNE-REV.0009.dwg`. Está no mesmo referencial do IFC do TQS e do arquitetônico.
- `SAINT_ETIENNE_REV0009_lajes.json`: projeto do Engenhar Lajes V93. O IFC já vai embutido. Para usar, abra pelo botão de abrir projeto.
- `paredes/*.png`: paredes do arquitetônico FINAL que caem sobre as lajes. Vermelho é alvenaria e verde é drywall.

## Níveis (cotas da prancha)

| Nível | Cota (m) | Lajes | Observação |
|---|---|---|---|
| Térreo | 0,40 | 25 | V119 de transição 110/140 (pilares P106, P13, P109, P22 nascem nela) |
| Mezanino | 3,28 | 7 | |
| Estacionamento | 6,16 | 22 | V302/V324 de transição 70/180 |
| Tipo-1 (3º pav) | 9,40 | 23 | |
| Tipo ×5 (4º a 8º) | 12,64 / 15,88 / 19,12 / 22,36 / 25,60 | 17 | |
| 9º Pavimento | 28,84 | 17 | |
| 10º Pavimento | 32,08 | 18 | |
| Cobertura | 35,68 | 9 | |
| Casa de Máquina | 36,68 | 2 | |
| Caixa d'Água (fundo) | 38,88 | 10 | paredes do reservatório 20/100 |
| Cobertura Caixa d'Água | 43,08 | 3 | |

**Materiais (notas da prancha):** C40 (Ecs 35,5 GPa), CA-50/CA-60, cobrimento das lajes 1,5 cm.

**Fora do cálculo:** lajes de contorno curvo ou inclinado (L407, L1010, L1103) e faixas estreitas com menos de 30 cm.

**Pilares-parede em L (P18 e P26):** entram como apoio linear das lajes. Nas pranchas da casa de máquinas e da caixa d'água eles aparecem com outros números: P19 = P18, P27 = P26, P21 = P20 e P28 = P27.

## Cargas de piso (proposta: NBR 6120:2019)

O revestimento entra como carga permanente g; o peso próprio é calculado pelo programa.

| Uso | g revest. (kN/m²) | q (kN/m²) | Onde |
|---|---|---|---|
| Apartamento | 1,0 | 1,5 | Tipo-1, Tipo, 9º e 10º (demais lajes) |
| Circulação / hall comum | 1,0 | 3,0 | L410–L414, L507–L509, L607–L609, L706–L708 |
| Sacada / varanda | 1,0 | 2,5 | L419, L420, L422, L423; L501, L502, L514–L517; L601, L602, L614–L617; L701, L715–L718 |
| Terraço com acesso | 2,0 | 3,0 | Tipo-1: L401–L404, L421 (área descoberta) |
| Garagem | 1,0 | 3,0 | Térreo e Estacionamento |
| Mezanino das lojas | 1,0 | 4,0 | L201–L206 (mezanino das Lojas 01 e 02) |
| Hall do mezanino | 1,0 | 3,0 | L207 |
| Rampa de veículos | 1,15 | 3,0 | L124, L119 (Térreo) e R1 (nível Rampa) |
| Casa de máquinas | 1,0 | 7,5 | L901, L902 |
| Piso da caixa d'água | 13,5 | 1,5 | L1001–L1009: 7 caixas de 5.000 L (12,5 sob cada caixa) + 1,0 |
| Cobertura (35,68) | 2,0 | 1,0 | L801–L810: laje impermeabilizada sem acesso, i = 2% |
| Cobertura sem acesso | 1,0 | 1,0 | L1101–L1103 |

## Paredes sobre laje (arquitetônico FINAL)

Mesma convenção do arquivo TQS:

- **Drywall** (parede de 10 cm na planta): 0,05 tf/m² × H, com H = pé-direito − 0,07. No tipo, H = 3,17 m, o que dá 0,16 tf/m.
- **Alvenaria TJVAZ15** (15–20 cm): 0,18 tf/m² × H, com H = pé-direito − 0,32. No tipo, H = 2,92 m, o que dá 0,53 tf/m.
- **Alvenaria TJVAZ25** (25 cm ou mais): 0,30 tf/m² × H.

Paredes sobre vigas ou pilares não entram, porque carregam a viga e não a laje.

| Nível | Alvenaria (m) | Drywall (m) |
|---|---|---|
| Térreo | 27,2 | 1,7 |
| Mezanino | 2,4 | — |
| Estacionamento | 3,8 | — |
| Tipo-1 | 52,9 | 12,1 |
| Tipo (cada) | 42,7 | 12,3 |
| 9º | 44,2 | 12,3 |
| 10º | 42,5 | 1,1 |

## Rampa de veículos

Lida no estrutural (vigas VR1 e VR2, 20/60, detalhadas inclinadas) e no arquitetônico ("SOBE RAMPA").

- Fica na faixa leste do prédio, entre VR1 e VR2 (vão transversal de 4,05 m). Sobe da Rua Tapajós até o patamar L305, no Estacionamento (6,16).
- Inclinação da estrutura: cerca de 16° (≈ 29%). O arquitetônico indica 21,34%; vale conferir com o arquiteto.
- Trechos no modelo:
  - **L124** (P27 até a rua) e **L119** (P20–P27): já estavam no Térreo.
  - **R1** (P201/P11 até P20/P19, 4,05 × 6,50 m): novo, no nível "Rampa" (cota média 4,70). Apoios: VR1, VR2, V324 (alto) e a viga 15/50 da linha P20–P19 (baixo).
- As lajes da rampa são calculadas pela projeção horizontal. O peso próprio a mais pela inclinação (×1/cos 16° ≈ 1,04) entrou no g: 1,0 de revestimento + 0,15.

## Guarda-corpos (carga de norma)

Carga vertical de 2,0 kN/m, equivalente a uma mureta de 1,10–1,30 m. Lançados como carga linear na borda das lajes:

- **Tipo-1 (3º pav):**
  - borda norte dos terraços L401, L402, L403, L421 e L404;
  - lado oeste da L401;
  - lado leste da L404 e da L406;
  - borda sul e laterais das sacadas L422, L419, L420 e L423.
- **Mezanino:** borda da L205/L206 voltada para o pé-direito duplo das lojas.

A carga horizontal de 1,0 kN/m da NBR 6120 no topo do guarda-corpo vai para a fixação e para a borda da laje. Ela não entra no cálculo de placa e deve ser verificada no detalhe do guarda-corpo.

## Cobrimento

Prédio todo: 1,5 cm.

A caixa d'água usa 7 caixas de polietileno de 5.000 L, então a água não encosta no concreto. Por isso, 1,5 cm já atende. Como foi pedido 3 cm, há também o arquivo `SAINT_ETIENNE_REV0009_lajes_cobrimento3cm.json`, com 3 cm. Use desse arquivo só o nível da Caixa d'Água.

## Situação das confirmações

1. Carimbo "ESTUDO – NÃO EXECUTAR": seguir com a REV.0009 (confirmado).
2. Caixa d'água: o arquitetônico mostra 7 caixas de 5.000 L (35.000 L), e não reservatório de concreto. A carga foi ajustada para isso. Falta confirmar com a obra.
3. Mezanino = mezanino das lojas (4,0 kN/m²). Cobertura = laje impermeabilizada sem acesso (q = 1,0). Os dois foram lidos no arquitetônico.
4. Guarda-corpos: lançados com carga de norma (confirmado).
5. Cobrimento: ver acima.
