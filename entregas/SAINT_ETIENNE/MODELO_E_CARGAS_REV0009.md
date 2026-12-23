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
| Terraço com acesso | 2,0 | 3,0 | Tipo-1: L401–L404, L406, L421 (área descoberta); Cobertura inteira |
| Garagem | 1,0 | 3,0 | Térreo e Estacionamento |
| Área comum | 1,0 | 3,0 | Mezanino |
| Casa de máquinas | 1,0 | 7,5 | L901, L902 |
| Fundo do reservatório | 36,0 | — | água com lâmina de 3,50 m (35) + 1,0 |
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

## A confirmar

1. As pranchas têm o carimbo **"ESTUDO – NÃO EXECUTAR"**. Confirmar se a REV.0009 é a revisão final.
2. Lâmina d'água do reservatório (adotada 3,50 m) e quais células do reservatório têm água.
3. Uso da Cobertura (35,68) e do Mezanino.
4. Guarda-corpos e muretas das áreas descobertas do 3º pavimento (H 1,30 / 1,80 m no arquitetônico). No arquitetônico estão como linha simples, então **não** foram lançados.
5. Cobrimento de 1,5 cm também no fundo e nas paredes do reservatório (em contato com água, normalmente se usa mais).
