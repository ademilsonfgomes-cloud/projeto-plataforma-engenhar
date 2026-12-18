import json, base64, os
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, 'R.json')))
def f(v, n=1): return ('{:,.%df}' % n).format(v).replace(',', 'X').replace('.', ',').replace('X', '.')
def img(fn, w='100%'): return '<img src="data:image/png;base64,%s" style="width:%s">' % (base64.b64encode(open(os.path.join(D, fn), 'rb').read()).decode(), w)
tf = lambda kn: kn / 9.80665
def logo(fn, w): return '<img src="data:image/png;base64,%s" style="width:%s">' % (base64.b64encode(open(os.path.join(D, '..', fn), 'rb').read()).decode(), w)
def tab(head, rows, cls=''):
    h = ''.join('<th>%s</th>' % x for x in head)
    b = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % x for x in r) for r in rows)
    return '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (cls, h, b)
ok = '<b class="ok">OK</b>'
html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 22mm 16mm 18mm 16mm; }}
body {{ font-family: "Liberation Sans", Arial, sans-serif; font-size: 9.6pt; color:#111; line-height:1.38; }}
h1 {{ font-size: 17pt; margin: 0 0 4px; }} h2 {{ font-size: 12.5pt; margin: 14px 0 5px; break-after: avoid; }}
h3 {{ font-size: 10.5pt; margin: 10px 0 4px; break-after: avoid; }}
p {{ margin: 4px 0 6px; }} table {{ width:100%; border-collapse: collapse; margin: 6px 0 8px; font-size: 8.8pt; }}
th {{ text-align:left; border-bottom: 1px solid #333; padding: 3px 5px; background:#f1f1f1; }}
tr {{ break-inside: avoid; }}
td {{ border-bottom: .5px solid #ccc; padding: 3px 5px; vertical-align: top; }}
td:last-child, th:last-child {{ text-align: right; }} table.l td:last-child, table.l th:last-child {{ text-align:left; }}
.eq {{ font-family: "Liberation Mono", monospace; font-size: 8.8pt; background:#f6f6f6; border-left: 3px solid #4848c8; padding: 5px 8px; margin: 5px 0 7px; white-space: pre-wrap; break-inside: avoid; }}
.ok {{ color:#1a7a1a; }} .note {{ font-size: 8.6pt; color:#444; }} .box {{ border:1px solid #bbb; padding:6px 9px; margin:8px 0; break-inside: avoid; }}
figure {{ margin: 8px 0; text-align:center; break-inside: avoid; }} figcaption {{ font-size: 8.4pt; color:#444; }}
.cover {{ border-bottom: 2px solid #4848c8; padding-bottom: 6px; margin-bottom: 8px; }}
</style></head><body>
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">{logo('logo_engenhar.png', '42mm')}{logo('logo_uniao.png', '52mm')}</div>
<div class="cover"><h1>MEMÓRIA DE CÁLCULO</h1>
<b>Fundação do guindaste de coluna 1 t — bloco B1 + tubulão T1</b><br>
Contratante: União Engenharia e Arquitetura Ltda · Obra: CNH · Equipamento: Omega Cranes, OS 2026-5931 · Prancha FUND-01 · Revisão 02 · 18/12/2026</div>

<div class="box note"><b>Revisão 02 (18/12/2026).</b> (1) Chumbadores passam a ser os insertos CH1 em J (Ø30, rosca M30, embutimento de 65 cm, gancho 180°), com gabarito de montagem GB1, cantoneiras de apoio CT1 e travamento TR1, detalhados na prancha FUND-01 no lugar do isométrico do fabricante. Incluída a verificação de arrancamento do gancho (item 8). (2) Para permitir a descida da gaiola dos chumbadores, os estribos N3 do bloco passam a ser em U aberto em cima e foi incluída a posição N6 (U invertido, traspasse de 65 cm com N3). Quantitativos atualizados.</div>
<div class="box note"><b>Revisão 01 (16/12/2026).</b> (1) Tombamento recalculado com o bloco e o fuste girando em torno de um ponto do fuste, sem cortante na base (a revisão 00 admitia rotação no fundo, o que exigia da base um cortante que ela não absorve). Verificação pelo método de Broms e, como limite inferior, por Rankine em estado plano; a profundidade de 3,20 m foi mantida. (2) Cortante do fuste tirado do diagrama de esforços. (3) Incluído o anel de montagem N5 (2 Ø10). (4) Incluídos os gráficos de esforços, a planta de locação e o isométrico do equipamento.</div>
<h2>1. Objeto</h2>
<p>Memória de cálculo da fundação do guindaste de coluna (braço giratório motorizado), capacidade 1.000 kg, alcance 5,00 m e altura 5,00 m, instalado com a lança em posição fixa. A fundação é um <b>bloco de coroamento B1 de 120 × 120 × 120 cm</b> sobre um <b>tubulão T1 de Ø 80 cm sem base alargada</b>, com profundidade total de 3,20 m. O detalhamento está na prancha FUND-01.</p>
<p>O cálculo determina os esforços na base da coluna a partir do layout do fabricante, verifica os chumbadores, a tensão no solo, o tombamento, o fuste e o bloco.</p>

<h2>2. Normas</h2>
<p>ABNT NBR 6118:2023 (estruturas de concreto) · NBR 6122:2022 (fundações) · NBR 8681:2003 (ações e segurança) · NBR 8400 (equipamentos de levantamento e movimentação de cargas, coeficiente dinâmico) · NBR 6120:2019 (ações) · NBR 8800:2008 (chumbadores).</p>

<h2>3. Dados do equipamento (layout Omega Cranes OS 2026-5931, 16/09/2026)</h2>
{tab(['Item', 'Valor'], [
 ['Capacidade de carga', '1.000 kg'], ['Altura total', '5.000 mm'], ['Alcance da lança (do eixo da coluna)', '5.000 mm'],
 ['Percurso útil do trole', '4.164 mm'], ['Altura livre sob a lança', '4.598 mm'], ['Giro', 'motorizado, 270° (máx.), 1 rpm'],
 ['Peso aproximado do guindaste', '1.412 kg'], ['Placa de base', '1.000 × 1.000 mm, 8 chumbadores M30 a 450 mm do centro'],
 ['Tração por chumbador informada pelo fabricante', 'T = 2.849,4 kgf (27,9 kN)'], ['Folga acima do topo da coluna', '100 mm (mín.)'],
 ['Alimentação elétrica', '380 V / 24 Vac / 60 Hz, cabo por festoon na lança'], ['Ambiente', 'fechado']], 'l')}
<figure>{img('fig_iso.png', '34%')}<figcaption>Figura 1 — Isométrico do guindaste. Detalhe retirado do projeto Omega Cranes, OS 2026-5931, layout de aprovação de 16/09/2026.</figcaption></figure>

<h2>4. Materiais</h2>
{tab(['Material', 'Uso', 'Propriedades'], [
 ['Concreto C25', 'bloco e tubulão', 'fck 25 MPa · fcd = 17,9 MPa · fctd = %s MPa' % f(R['fctd'], 2)],
 ['Aço CA-50', 'armaduras', 'fyk 500 MPa · fyd = 434,8 MPa · Es = 210 GPa'],
 ['Chumbadores CH1 (insertos em J)', 'fixação da placa de base · 8 un.', 'barra Ø30 SAE 1020 / ASTM A36, fu ≥ 400 MPa · rosca laminada M30 × 200 mm galvanizada'],
 ['Gabarito GB1, CT1, TR1', 'montagem dos chumbadores', 'chapa 6,3 mm, L 2"×3/16", chata 1½"×¼" · ASTM A36 · solda E7018'],
 ['Graute não retrátil', 'sob a placa de base', 'espessura 3 a 5 cm'],
 ['Cobrimento', 'fundação em contato com o solo', '5 cm']], 'l')}

<h2>5. Parâmetros do solo (adotados)</h2>
<p>Parâmetros do solo adotados, compatíveis com a tensão admissível de projeto:</p>
{tab(['Parâmetro', 'Valor'], [['Tensão admissível no fundo do tubulão', 'σadm = 2,0 kgf/cm² (196 kPa)'], ['Ângulo de atrito', 'φ = 28°'], ['Peso específico', 'γ = 18 kN/m³'],
 ['Empuxo passivo (Rankine)', 'Kp = tan²(45° + φ/2) = %s' % f(R['Kp'], 2)], ['Empuxo ativo', 'Ka = 1/Kp = %s' % f(R['Ka'], 2)], ['Coeficiente líquido', 'Kp − Ka = %s' % f(R['K'], 2)]], 'l')}


<h2>6. Ações</h2>
<h3>6.1 Modelo estrutural</h3>
<p>Coluna em balanço engastada na placa de base, com a lança no topo. A carga içada e a talha ficam na ponta da lança, a 5,00 m do eixo (posição mais desfavorável). Na instalação a lança fica em <b>posição fixa</b>. O layout do fabricante prevê giro motorizado de até 270°; por isso, e para não depender da direção da lança no local, a fundação foi verificada para o momento em <b>qualquer direção</b> e armada de forma simétrica. Isso cobre as duas situações.</p>
<figure>{img('fig_conjunto.png', '40%')}<figcaption>Figura 2 — Conjunto guindaste (tracejado) + fundação, conforme prancha FUND-01.</figcaption></figure>
<h3>6.2 Cargas</h3>
<p>O peso total (1.412 kg) é o do fabricante. A distribuição entre as partes foi adotada pela geometria do layout. Ela reproduz a tração no chumbador informada pelo fabricante (item 8), o que confirma o modelo.</p>
{tab(['Carga', 'Valor (kgf)', 'Braço até o eixo (m)', 'Momento (kgf·m)'], [
 ['Carga içada Q (variável)', '1.000', '5,00', '5.000'], ['Talha + trole (adotado)', '100', '5,00', '500'],
 ['Lança (adotado)', '350', '2,60', '910'], ['Cabeçote, motor e painel (adotado)', '200', '0,30', '60'],
 ['Coluna e placa (restante)', '%d' % R['col'], '0', '0'], ['<b>Total estático</b>', '<b>%s</b>' % f(R['Nk'], 0), '', '<b>%s</b>' % f(R['Mk_s'], 0)]])}
<h3>6.3 Coeficiente dinâmico (impacto)</h3>
<p>No içamento a carga sofre um acréscimo dinâmico. Para talha de velocidade normal adota-se <b>ψ = 1,15</b> (NBR 8400), aplicado à carga içada e à talha.</p>
<div class="eq">M,serv = (1.000 + 100) × 1,15 × 5,00 + 350 × 2,60 + 200 × 0,30 = {f(R['Mk_d'], 0)} kgf·m = {f(R['M'], 1)} kN·m
N,serv = 1.412 + (1.000 + 100) × 1,15 = {f(R['Nk_d'], 0)} kgf = {f(R['N'], 1)} kN</div>
<h3>6.4 Ações horizontais e torção</h3>
<p>Com a lança fixa, as ações horizontais vêm da movimentação do trole e da talha e do balanço da carga. A favor da segurança, mantém-se a hipótese do fabricante de giro a 1 rpm: velocidade na ponta ≈ 0,52 m/s. Com aceleração e frenagem em ~2 s, a aceleração é ≈ 3% de g. Adotou-se, a favor da segurança, <b>H = 5%</b> das massas móveis (carga, talha e lança), aplicado no topo (5,00 m).</p>
<div class="eq">H = 0,05 × (1.000 + 100 + 350) kgf = {f(R['H'], 2)} kN  →  M,H = {f(R['H'], 2)} × 5,00 = {f(R['MH'], 2)} kN·m (direção perpendicular)
M,resultante = √({f(R['M'], 1)}² + {f(R['MH'], 2)}²) = {f(R['Mres'], 1)} kN·m
Mt (torção, caso o giro seja acionado) ≈ 2 kN·m</div>
<figure>{img('g_lanca.png', '92%')}<figcaption>Gráfico 1 — Momento fletor ao longo da lança (carga na ponta) e na coluna (constante, transmitido à base).</figcaption></figure>
<h3>6.5 Prova de carga</h3>
<div class="eq">M,ensaio = (1.250 + 100) × 5,00 + 910 + 60 = {f(R['Mtest'], 0)} kgf·m = {f(R['Mtest'] * 9.80665 / 1000, 1)} kN·m</div>

<h2>7. Esforços na base da coluna (topo do bloco)</h2>
{tab(['Esforço', 'Estático (sem impacto)', 'Com impacto ψ = 1,15 (serviço)', 'ELU com impacto (γf = 1,4)'], [
 ['Normal N', '%s kN (%s tf)' % (f(R['Nk'] * .00980665, 1), f(R['Nk'] / 1000, 2)), '%s kN (%s tf)' % (f(R['N'], 1), f(tf(R['N']), 2)), '%s kN · usar 1,0 × N quando favorável' % f(R['Nd'], 1)],
 ['Momento M (qualquer direção)', '%s kN·m (%s tf·m)' % (f(R['Mk_s'] * .00980665, 1), f(R['Mk_s'] / 1000, 2)), '<b>%s kN·m (%s tf·m)</b>' % (f(R['Mres'], 1), f(tf(R['Mres']), 2)), '<b>%s kN·m (%s tf·m)</b>' % (f(R['Md'], 1), f(tf(R['Md']), 1))],
 ['Cortante H', '—', '%s kN' % f(R['H'], 2), '%s kN' % f(1.4 * R['H'], 2)], ['Torção Mt', '—', '2,0 kN·m', '2,8 kN·m']])}

<h2>8. Chumbadores CH1 (insertos em J, Ø30 · M30)</h2>
<p>Distribuição elástica nos 8 chumbadores (cantos e meios dos lados, a 450 mm do centro). O momento polar dos chumbadores é igual em qualquer direção:</p>
<div class="eq">Σd² = 6 × 0,45² = {f(R['S'], 3)} m²
Momento na diagonal (pior caso, chumbador de canto a d = 0,636 m):
T = M × 0,636 / {f(R['S'], 3)} − N/8 = {f(R['c_diag'], 3)} × M − N/8
Estático:   T = {f(R['c_diag'], 3)} × {f(R['Mk_s'] * .00980665, 1)} − {f(R['Nk'] * .00980665, 1)}/8 = {f(R['T_s'], 1)} kN ({f(tf(R['T_s']), 2)} tf)  · fabricante: 27,9 kN (2,85 tf)
Serviço:    T = {f(R['T_d'], 1)} kN ({f(tf(R['T_d']), 2)} tf)
ELU:        Td = {f(R['c_diag'], 3)} × {f(R['Md'], 1)} − {f(R['N'], 1)}/8 = {f(R['T_ELU'], 1)} kN</div>
<figure>{img('g_chumb.png', '92%')}<figcaption>Gráfico 2 — Tração no chumbador mais solicitado conforme a direção do momento. O máximo ocorre com o momento na diagonal (45°, 135°…).</figcaption></figure>
<p>O valor estático confere com o informado pelo fabricante (diferença de ~8%, devida às estimativas da talha e da posição da carga), o que valida o modelo.</p>
<div class="eq">Resistência à tração do M30 (NBR 8800): Ft,Rd = 0,75 × Ab × fub / 1,35 = 0,75 × {f(R['Ab'], 2)} × 40 / 1,35 = {f(R['FtRd'], 0)} kN ≥ {f(R['T_ELU'], 1)} kN  {ok}
Arrancamento (cone de concreto, hef = 650 mm, concreto fissurado): NRd ≈ 7,7 × √25 × 650^1,5 / 1,5 = {f(R['NRd'], 0)} kN ≥ {f(R['T_ELU'], 1)} kN  {ok}</div>
<h3>8.1 Ancoragem pelo gancho</h3>
<p>Cada chumbador CH1 é uma barra Ø30 com rosca M30 no topo (projeção de 160 mm), embutimento reto de 650 mm e gancho de 180° com raio interno de 90 mm e ponta de 135 mm (4,5 Ø). A tração é transferida ao concreto pelo apoio do gancho (ACI 318-19, 17.6.3.2.2b), com concreto fissurado (ψc,P = 1,0):</p>
<div class="eq">eh = 4,5 × da = 4,5 × 30 = {f(R['eh'], 0)} mm
Np = 0,9 × fc × eh × da = 0,9 × 25 × {f(R['eh'], 0)} × 30 = {f(R['Np'], 1)} kN
φNp = 0,70 × {f(R['Np'], 1)} = {f(R['NpRd'], 1)} kN ≥ Td = {f(R['T_ELU'], 1)} kN  {ok}  (aproveitamento {f(100 * R['T_ELU'] / R['NpRd'], 0)}%)</div>
<p>Comparação de diâmetros: com Ø24 o gancho resiste a 40,8 kN (insuficiente); com Ø27, a 51,7 kN (95% de aproveitamento). O Ø30 foi mantido: tem folga e é o diâmetro da furação da placa de base do fabricante (M30).</p>
<h3>8.2 Gabarito e montagem</h3>
<p>Os 8 chumbadores são montados no gabarito GB1 (chapa 6,3 mm, 1000 × 1000, vazado 700 × 700, furos Ø32 nas posições da placa de base) e soldados ao travamento TR1 (barra chata 1½"×¼", a −480 mm), formando uma gaiola rígida. O gabarito apoia-se em duas cantoneiras CT1 sobre calços fora do bloco e é retirado após 3 dias. Os ganchos dos cantos são voltados para o centro e os do meio dos lados ficam paralelos à borda, para não interferir com as barras N1. Detalhes, soldas, tolerâncias e lista de materiais na prancha FUND-01.</p>
<figure>{img('fig_chumb.png', '60%')}<figcaption>Figura 3 — Chumbadores CH1 e gabarito de montagem GB1 (prancha FUND-01).</figcaption></figure>
<p class="note">Porca de nivelamento, placa, arruela, porca e contraporca. Graute não retrátil de 50 mm. Reaperto após 30 dias de uso.</p>

<h2>9. Geometria da fundação</h2>
{tab(['Elemento', 'Dimensões', 'Peso próprio'], [['Bloco B1', '120 × 120 × 120 cm, topo no piso (±0,00), fundo em −1,20', '1,728 m³ × 25 = %s kN' % f(R['Wb'], 1)],
 ['Tubulão T1', 'fuste Ø 80 cm × 2,00 m, sem base alargada, fundo em −3,20', '0,503 × 2,00 × 25 = %s kN' % f(R['Wf'], 1)],
 ['Lastro', 'concreto magro e = 5 cm sob o bloco', '—']], 'l')}
<figure>{img('fig_locacao.png', '46%')}<figcaption>Figura 4 — Planta de locação (prancha FUND-01).</figcaption></figure>
<figure>{img('fig_tubulao.png', '50%')} {img('fig_bloco.png', '48%')}<figcaption>Figura 5 — Detalhamento do tubulão T1 (N1 dobrado em verdadeira grandeza, N2 e N5) e do bloco B1 (prancha FUND-01).</figcaption></figure>

<h2>10. Tensão no fundo do tubulão</h2>
<p>Desprezando o atrito lateral e o alívio do solo escavado (a favor da segurança):</p>
<div class="eq">N,base = N + P,bloco + P,fuste = {f(R['N'], 1)} + {f(R['Wb'], 1)} + {f(R['Wf'], 1)} = {f(R['Nb'], 1)} kN
A,base = π × 0,80² / 4 = {f(R['A'], 3)} m²
σ = {f(R['Nb'], 1)} / {f(R['A'], 3)} = {f(R['sig'], 0)} kPa = {f(R['sigk'], 2)} kgf/cm² ≤ σadm = 2,0 kgf/cm²  {ok}</div>
<p>O momento é absorvido pelo empuxo lateral do solo (item 11). Só uma parcela pequena chega ao fundo, o que é coberto pela folga do atrito lateral desprezado.</p>

<h2>11. Tombamento</h2>
<p>A carga vertical é pequena (excentricidade M/N ≈ {f(R['Mres'] / R['Nb'], 2)} m, maior que o raio do fuste). O momento é resistido pelo <b>empuxo passivo</b> do solo contra o bloco e o fuste. O conjunto é tratado como elemento curto e rígido, que gira em torno de um ponto z0 do fuste. Acima de z0 o solo reage de um lado; abaixo, do outro. Não se conta com cortante na base. As duas incógnitas (z0 e o fator de segurança F) saem do equilíbrio de forças e de momentos no estado limite:</p>
<div class="eq">ΣH = 0:   F·H = ∫₀^z0 pu(z)·dz − ∫z0^L pu(z)·dz
ΣM = 0:   F·M = ∫z0^L pu(z)·z·dz − ∫₀^z0 pu(z)·z·dz          (momentos em relação ao topo)
b(z) = 1,20 m no bloco (0 a 1,20 m) e 0,80 m no fuste (1,20 a 3,20 m)    L = 3,20 m</div>
<h3>11.1 Método de Broms (solo não coesivo)</h3>
<div class="eq">pu(z) = 3 · Kp · γ · z · b(z)       (o fator 3 representa o efeito tridimensional do empuxo)
z0 = {f(R['z0'], 2)} m  ·  Mu = {f(R['Mu'], 0)} kN·m ({f(tf(R['Mu']), 1)} tf·m)
FS = Mu / M = {f(R['Mu'], 0)} / {f(R['Mbase'], 1)} = {f(R['FS'], 2)} ≥ 2,0  {ok}</div>
<h3>11.2 Limite inferior — Rankine em estado plano</h3>
<p>Verifica-se também o caso mais desfavorável: empuxo passivo líquido de Rankine, sem efeito 3D.</p>
<div class="eq">pu(z) = (Kp − Ka) · γ · z · b(z) = {f(R['K'], 2)} × 18 × z × b(z)
z0 = {f(R['z0'], 2)} m (mesma forma de pressão)  ·  Mu = {f(R['Mur'], 0)} kN·m
FS = {f(R['Mur'], 0)} / {f(R['Mbase'], 1)} = {f(R['FSr'], 2)} ≥ 1,5  {ok}</div>
<figure>{img('g_fs.png', '92%')}<figcaption>Gráfico 3 — Fator de segurança ao tombamento em função da profundidade total. Pelo método de Broms, FS = 2,0 seria atingido com cerca de 2,2 m. A profundidade de 3,20 m foi escolhida para atender também o limite inferior de Rankine (FS ≥ 1,5 a partir de cerca de 3,0 m), pela carga cíclica do equipamento.</figcaption></figure>
<p>Prova de carga (M = {f(R['Mtest'] * .00980665, 1)} kN·m): FS = {f(R['FStest'], 2)} (Broms) e {f(R['FSr_test'], 2)} (Rankine 2D). Deslizamento e torção: H = {f(R['H'], 2)} kN e Mt = 2 kN·m são desprezíveis diante do empuxo passivo e do atrito lateral mobilizáveis.</p>
<h3>11.3 Esforços ao longo da profundidade</h3>
<p>Em serviço, admite-se a reação do solo com a mesma forma da distribuição limite, reduzida pelo fator de segurança: p(z) = pu(z)/FS. Os diagramas resultam da integração a partir do topo e fecham com V = 0 e M = 0 no fundo (V,fundo = {f(R['Vbase_check'], 2)} kN e M,fundo = {f(R['Mbase_check'], 2)} kN·m). O ELU é o serviço × 1,4.</p>
<figure>{img('g_solo.png', '96%')}<figcaption>Gráfico 4 — Reação do solo, cortante e momento fletor ao longo do bloco (faixa cinza) e do fuste. Linha tracejada: ponto de rotação z0. Linha pontilhada: momento resistente do fuste.</figcaption></figure>
<div class="eq">Momento no topo do fuste (z = 1,20 m): serviço {f(R['M_fuste_top'], 1)} kN·m · ELU {f(1.4 * R['M_fuste_top'], 1)} kN·m
Cortante máximo no fuste (em z0): serviço {f(R['Vk'], 1)} kN · ELU {f(R['Vd'], 1)} kN</div>

<h2>12. Fuste do tubulão</h2>
<h3>12.1 Flexão</h3>
<p>Seção circular Ø 80 cm, C25, CA-50, 10 Ø 12,5 (As = {f(R['As'], 2)} cm², ρ = {f(R['rho'] * 100, 2)}%), centro das barras a 6 cm da face. Cálculo no ELU por equilíbrio da seção (diagrama retangular 0,8x, 0,85fcd, εcu = 3,5‰), desprezando a compressão (a favor da segurança):</p>
<div class="eq">Md = {f(R['Md'], 1)} kN·m — adotado o momento total da base, sem descontar o empuxo no bloco
       (pelo diagrama, Md no topo do fuste = {f(1.4 * R['M_fuste_top'], 1)} kN·m; o valor adotado fica a favor da segurança)
MRd = {f(R['MRd'], 0)} kN·m  (linha neutra x = {f(R['xLN'] * 100, 1)} cm)
MRd / Md = {f(R['MRd'] / R['Md'], 2)}  {ok}</div>
<p>Armadura mínima de flexão (NBR 6118, C25): As,min = 0,15% × Ac = 0,0015 × 5.027 = 7,5 cm² ≤ 12,27 cm² {ok}. A folga em MRd foi mantida pelo caráter cíclico da carga.</p>
<h3>12.2 Cisalhamento</h3>
<div class="eq">Vk = {f(R['Vk'], 1)} kN (diagrama do item 11.3, em z0)  →  Vd = 1,4 × Vk = {f(R['Vd'], 1)} kN
Seção equivalente: bw = 0,80 m, d ≈ 0,72 × D = 0,576 m
Vc = 0,6 × fctd × bw × d = {f(R['Vc'], 0)} kN ≥ Vd  ·  VRd2 = {f(R['VRd2'], 0)} kN ≥ Vd  {ok}</div>
<p>O concreto resiste ao cortante. Os estribos circulares Ø 6,3 têm função construtiva e de confinamento: c/10 no primeiro metro abaixo do bloco (zona de maior momento) e c/20 no restante.</p>
<h3>12.3 Ancoragem de N1 no bloco</h3>
<div class="eq">fbd = 2,25 × fctd = {f(R['fbd'], 2)} MPa  ·  lb = (Ø/4) × (fyd/fbd) = (12,5/4) × (434,8/{f(R['fbd'], 2)}) = {f(R['lb'] / 10, 0)} cm
Comprimento disponível no bloco ≈ 112 cm + gancho de 30 cm ≥ {f(R['lb'] / 10, 0)} cm  {ok}</div>

<h2>13. Bloco de coroamento B1</h2>
<div class="eq">Rigidez: h = 120 cm ≥ (a − ap)/3 = (120 − 80)/3 = {f(R['h_rig'] * 100, 0)} cm → bloco rígido  {ok}
Tração na fileira de chumbadores (ELU, momento perpendicular à face, 3 chumbadores):
  T,face = 3 × (0,45/{f(R['S'], 3)} × {f(R['Md'], 1)} − {f(R['N'], 1)}/8) = {f(R['Tface'], 1)} kN
Armadura de suspensão até o fuste: As = {f(R['Tface'], 1)} / 43,48 = {f(R['As_susp'], 2)} cm²
  Pernas verticais de N3 em cada face: 8 Ø 10 = {f(R['As_legs'], 2)} cm²  {ok}
Traspasse N3 (U) × N6 (U invertido), Ø10: lb = {f(R['lb10'] / 10, 1)} cm · lb,nec = lb × As,calc/As,ef = {f(R['lbnec_N6'] / 10, 1)} cm
  l0t = 2,0 × lb,nec = {f(R['l0t_N6'] / 10, 0)} cm ≤ 65 cm adotado  {ok}
Compressão sob a placa (graute): σ ≈ N/A + M/W = {f(R['N'], 1)}/1,0 + {f(R['Mres'], 1)}/0,167 = {f(R['sig_plate'], 2)} MPa ≪ fcd = 17,9 MPa  {ok}</div>
<p>Os chumbadores (embutimento de 65 cm) e as barras N1 do tubulão (que sobem até a malha superior do bloco) se sobrepõem em altura, formando a ligação direta entre a coluna e o fuste. Os estribos verticais N3 em U (8 em X + 8 em Y, Ø 10 c/15) formam a malha inferior e a suspensão; os N6 em U invertido (Ø 10 c/15), colocados depois de descer a gaiola dos chumbadores, formam a malha superior com traspasse de 65 cm; as costelas N4 (Ø 8 c/15) confinam as faces laterais.</p>

<h2>14. Armaduras e quantitativos</h2>
{tab(['N', 'Elemento', 'Ø (mm)', 'Qtd', 'Comp. unit. (cm)', 'Comp. total (m)'], [
 ['1', 'T1 — longitudinal (305 + gancho 30)', '12,5', '10', '335', '33,50'], ['2', 'T1 — estribo circular Ø70 (10 c/10 + 5 c/20)', '6,3', '15', '250', '37,50'],
 ['3', 'B1 — estribo vertical em U 108 × 110 (8 X + 8 Y)', '10,0', '16', '328', '52,48'], ['4', 'B1 — estribo horizontal (costela) 110 × 110', '8,0', '7', '456', '31,92'],
 ['5', 'T1 — anel de montagem Ø65, em −1,70 e −2,70', '10,0', '2', '235', '4,70'], ['6', 'B1 — estribo superior em U invertido 108 × 65 (8 X + 8 Y)', '10,0', '16', '238', '38,08']])}
{tab(['Ø (mm)', 'Comprimento (m)', 'kg/m', 'Peso sem perdas (kg)', 'Peso +10% (kg)', 'Barras de 12 m'], [
 ['6,3', '37,50', '0,245', '9,2', '10,1', '4'], ['8,0', '31,92', '0,395', '12,6', '13,9', '3'], ['10,0', '95,26', '0,617', '58,8', '64,7', '9'],
 ['12,5', '33,50', '0,963', '32,3', '35,5', '4'], ['<b>Total</b>', '', '', '<b>112,8</b>', '<b>%s</b>' % f(R['kgT'], 1), '<b>20</b>']])}
<figure>{img('g_aco.png', '92%')}<figcaption>Gráfico 5 — Peso de aço por posição (sem perdas).</figcaption></figure>
{tab(['Peças metálicas (chumbadores e gabarito)', 'Quantidade'], [['CH1 — chumbador em J Ø30, L = 1.280 mm, SAE 1020', '8 un. · 56,6 kg'], ['GB1 — chapa 6,3 mm 1000 × 1000 vazada', '1 un. · 25,2 kg'], ['CT1 — cantoneira L 2"×3/16" × 1.600', '2 un. · 11,6 kg'], ['TR1 — barra chata 1½"×¼" (2 × 870 + 2 × 857)', '4 pç. · 6,6 kg'], ['Porcas M30 / arruelas M30 galvanizadas', '24 / 8 un.'], ['Graute não retrátil (fck ≥ 40 MPa)', '5 sacos de 25 kg']], 'l')}
{tab(['Material', 'Quantidade'], [['Aço CA-50 (+10%)', '%s kg' % f(R['kgT'], 1)], ['Concreto C25', '%s m³' % f(R['vol'], 2)], ['Concreto magro (lastro)', '0,05 m³'], ['Forma do bloco', '5,76 m²'], ['Taxa de aço', '%d kg/m³' % round(R['kgT'] / R['vol'])]])}

<h2>15. Resumo das verificações</h2>
{tab(['Verificação', 'Solicitante', 'Resistente / limite', 'Situação'], [
 ['Tração no chumbador CH1 (ELU)', '%s kN' % f(R['T_ELU'], 1), '%s kN' % f(R['FtRd'], 0), ok],
 ['Arrancamento do gancho CH1', '%s kN' % f(R['T_ELU'], 1), '%s kN' % f(R['NpRd'], 1), ok],
 ['Tensão no fundo do tubulão', '%s kgf/cm²' % f(R['sigk'], 2), '2,00 kgf/cm²', ok],
 ['Tombamento — Broms', '%s kN·m' % f(R['Mbase'], 1), '%s kN·m → FS = %s ≥ 2,0' % (f(R['Mu'], 0), f(R['FS'], 2)), ok],
 ['Tombamento — Rankine 2D (limite inferior)', '%s kN·m' % f(R['Mbase'], 1), '%s kN·m → FS = %s ≥ 1,5' % (f(R['Mur'], 0), f(R['FSr'], 2)), ok],
 ['Flexão do fuste', '%s kN·m' % f(R['Md'], 1), '%s kN·m' % f(R['MRd'], 0), ok],
 ['Cisalhamento do fuste', '%s kN' % f(R['Vd'], 1), '%s kN (Vc)' % f(R['Vc'], 0), ok],
 ['Suspensão no bloco', '%s cm²' % f(R['As_susp'], 2), '%s cm²' % f(R['As_legs'], 2), ok],
 ['Ancoragem de N1 no bloco', 'lb = %s cm' % f(R['lb'] / 10, 0), '112 + 30 cm (gancho)', ok]])}

<h2>16. Recomendações executivas</h2>
<p>1. Tubulão a céu aberto, sem base alargada. Inspeção do fundo por engenheiro antes de concretar: solo natural firme e sem água.<br>
2. Concretar fuste e bloco de uma vez, ou escarificar e limpar a junta.<br>
3. Montar os chumbadores CH1 no gabarito GB1 furado com a placa de base do fabricante como matriz; soldar TR1; descer a gaiola antes dos N6; ajustar eixos, nível e prumo (tolerâncias na prancha).<br>
4. Graute não retrátil sob a placa após nivelar a coluna.<br>
5. Liberar o guindaste somente após 28 dias de cura. Fazer a prova de carga (1,25 t) e conferir o prumo da coluna depois dela.<br>
6. Reapertar as porcas dos chumbadores após 30 dias de uso.<br>
7. Amarrar o anel N5 por dentro das barras N1 em −1,70 e −2,70 para manter a gaiola do tubulão no gabarito.<br>
8. Deixar folga mínima de 100 mm acima do topo da coluna e a área de trabalho sob a lança (alcance 5,00 m) livre de obstáculos.<br>
9. Locação pelo eixo da coluna do guindaste, conforme layout Omega OS 2026-5931.</p>
<div class="box note"><b>Premissas.</b> Solo adotado: σadm = 2,0 kgf/cm², φ = 28°, γ = 18 kN/m³. Esforços com coeficiente de impacto ψ = 1,15 (NBR 8400) e γf = 1,4 (NBR 8681). Momento verificado em qualquer direção, com armadura simétrica.</div>
<p style="margin-top:22px">__________________________________________<br><b>ADEMILSON FIGUEIREDO GOMES</b><br>CREA-MG 229.868/D</p>
</body></html>'''
open(os.path.join(D, 'memoria.html'), 'w').write(html)
