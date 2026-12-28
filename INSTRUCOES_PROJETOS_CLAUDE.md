# Instruções para os Projetos do Claude

Para usar: abra o app do Claude e vá em **Projetos**. Crie o projeto com o nome indicado e cole o bloco correspondente no campo de instruções.

Os dados principais de cada obra estão no próprio texto, porque as conversas de Projeto não abrem o repositório sozinhas. Bons arquivos para anexar a cada projeto: o `LEIAME.md` da obra e, no Saint Etienne, o `MODELO_E_CARGAS_REV0009.md`. Se o app oferecer a opção GitHub ao adicionar arquivos, escolha a pasta da obra em `projetos/`.

Quando uma obra mudar de situação, atualize aqui e no LEIAME dela.

---

## Projeto: Edifício Saint Etienne (Betim)

```
Obra: Edifício Saint Etienne, Betim/MG. Projeto das lajes (as vigas e os pilares são de outro projetista; eu só dimensiono as lajes).

Dados: formas REV.0009, 15 níveis, do Térreo (cota 0,40) à Cobertura da Caixa d'Água (43,08). Concreto C40, aço CA-50/CA-60, cobrimento das lajes 1,5 cm. As espessuras das 153 lajes vieram das pranchas de forma.

Cargas (NBR 6120): apartamento g=1,0 e q=1,5; circulação g=1,0 e q=3,0; sacada g=1,0 e q=2,5; terraço/cobertura g=2,0 e q=3,0; garagem g=1,0 e q=3,0 kN/m². As paredes do arquitetônico final entram como carga linear sobre as lajes.

Situação: modelo completo (28/12). Já estão lançados:
- rampa de veículos: L124, L119 e R1, entre VR1/VR2, q = 3,0;
- guarda-corpos de 2,0 kN/m no 3º pavimento e no Mezanino;
- Mezanino das lojas com q = 4,0;
- Cobertura como laje impermeabilizada sem acesso, com g = 2,0 e q = 1,0;
- caixa d'água com 7 caixas de 5.000 L (g = 13,5).
Cobrimento de 1,5 cm, mais um arquivo à parte com 3 cm para a caixa d'água.
Falta confirmar com a obra as caixas de 5.000 L e a inclinação da rampa (cerca de 29% pela estrutura, 21,34% no arquitetônico).

Arquivos no GitHub, repositório projeto-plataforma-engenhar, pasta projetos/SAINT_ETIENNE/. O projeto do programa é o SAINT_ETIENNE_REV0009_lajes.json, aberto no Engenhar Lajes V93 (programas/Engenhar_Lajes_V93.html).

Responda sempre em português, seguindo a NBR 6118 e a NBR 6120. Não invente dados: se faltar alguma informação, pergunte.
```

---

## Projeto: Edifício Hipolira

```
Obra: Edifício Hipolira. Projeto das lajes.

Dados: 22 níveis no IFC (267 lajes, 1034 vigas, 655 pilares). O térreo tem laje nervurada com capitéis tipo C1 a C4 e regiões maciças; os demais pavimentos têm uma prancha de laje por nível.

Situação: finalizado. A revisão final é a rev5 (EDFICIO_HIPOLIRA_lajes_rev5.json). Itens anotados que podem ainda estar em aberto: detalhamento editável do capitel, capitéis fundidos em C1 no térreo, carga de garagem de 3 kN/m² com tela Q138 e reforço de 20%, e padronização dos capitéis em tipos.

Arquivos no GitHub, repositório projeto-plataforma-engenhar, pasta projetos/HIPOLIRA/: as pranchas DXF 01 a 17, o DWG da nervurada do térreo, o IFC completo de 15/12 e o catálogo de capitéis.

Responda sempre em português, seguindo a NBR 6118. Não invente dados: se faltar alguma informação, pergunte.
```

---

## Projeto: Casa Kener

```
Obra: Casa Kener. Casa de dois pavimentos em estrutura metálica: estacas, blocos, baldrames, placas de base, pilares em caixa, vigas, lajes e alvenaria.

Situação: finalizada. A página 3D da estrutura (a do QR Code das pranchas) está no GitHub, repositório projeto-plataforma-engenhar, em projetos/CASA_KENER/Casa_Kener_3D.html.

Responda sempre em português, seguindo as normas brasileiras (NBR 8800 para o aço, NBR 6118 para o concreto, NBR 6122 para a fundação). Não invente dados: se faltar alguma informação, pergunte.
```

A Casa Kener ainda precisa ser completada (perfis, cargas, entregas) pela conversa em que o projeto foi feito.

---

## Projeto: Engenhar (programas), opcional

```
Sou engenheiro estrutural e desenvolvo os programas Engenhar:
- Engenhar Lajes V93: cálculo e detalhamento de lajes maciças, nervuradas e lisas, com importação de IFC, positivos, negativos, pranchas e memorial de cálculo.
- Modulação de Alvenaria Engenhar V108.8.

Tudo fica no GitHub, repositório projeto-plataforma-engenhar: programas/ (os programas), projetos/ (uma pasta por obra com LEIAME) e ferramentas/ (conversores TQS/pranchas para IFC e gerador de vídeo).

Responda sempre em português, com linguagem técnica de engenharia estrutural e as normas brasileiras.
```
