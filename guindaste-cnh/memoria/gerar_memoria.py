import json, base64, os
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, 'R.json')))
def f(v, n=1): return ('{:,.%df}' % n).format(v).replace(',', 'X').replace('.', ',').replace('X', '.')
def img(fn, w='100%'): return '<img src="data:image/png;base64,%s" style="width:%s">' % (base64.b64encode(open(os.path.join(D, fn), 'rb').read()).decode(), w)
tf = lambda kn: kn / 9.80665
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
<div class="cover"><h1>MEMÓRIA DE CÁLCULO</h1>
<b>Fundação do guindaste de coluna 1 t — bloco B1 + tubulão T1</b><br>
Contratante: CNH · Equipamento: Omega Cranes, OS 2026-5931 · Prancha FUND-01 · Revisão 00 · 13/12/2026</div>

<h2>1. Objeto</h2>
<p>Memória de cálculo da fundação do guindaste de coluna (braço giratório motorizado), capacidade 1.000 kg, alcance 5,00 m, altura 5,00 m e giro de 270°. A fundação é um <b>bloco de coroamento B1 de 120 × 120 × 120 cm</b> sobre um <b>tubulão T1 de Ø 80 cm sem base alargada</b>, com profundidade total de 3,20 m. O detalhamento está na prancha FUND-01.</p>
<p>O cálculo determina os esforços na base da coluna a partir do layout do fabricante, verifica os chumbadores, a tensão no solo, o tombamento, o fuste e o bloco. Os resultados devem ser conferidos pelo responsável técnico antes da execução.</p>

<h2>2. Normas</h2>
<p>ABNT NBR 6118:2023 (estruturas de concreto) · NBR 6122:2022 (fundações) · NBR 8681:2003 (ações e segurança) · NBR 8400 (equipamentos de levantamento e movimentação de cargas, coeficiente dinâmico) · NBR 6120:2019 (ações) · NBR 8800:2008 (chumbadores).</p>

<h2>3. Dados do equipamento (layout Omega Cranes OS 2026-5931, 16/09/2026)</h2>
{tab(['Item', 'Valor'], [
 ['Capacidade de carga', '1.000 kg'], ['Altura total', '5.000 mm'], ['Alcance da lança (do eixo da coluna)', '5.000 mm'],
 ['Percurso útil do trole', '4.164 mm'], ['Altura livre sob a lança', '4.598 mm'], ['Giro', 'motorizado, 270° (máx.), 1 rpm'],
 ['Peso aproximado do guindaste', '1.412 kg'], ['Placa de base', '1.000 × 1.000 mm, 8 chumbadores M30 a 450 mm do centro'],
 ['Tração por chumbador informada pelo fabricante', 'T = 2.849,4 kgf (27,9 kN)'], ['Ambiente', 'fechado']], 'l')}

<h2>4. Materiais</h2>
{tab(['Material', 'Uso', 'Propriedades'], [
 ['Concreto C25', 'bloco e tubulão', 'fck 25 MPa · fcd = 17,9 MPa · fctd = %s MPa' % f(R['fctd'], 2)],
 ['Aço CA-50', 'armaduras', 'fyk 500 MPa · fyd = 434,8 MPa · Es = 210 GPa'],
 ['Chumbadores M30', 'fornecimento do fabricante', 'admitido fu ≥ 400 MPa (ASTM A36), a confirmar'],
 ['Graute não retrátil', 'sob a placa de base', 'espessura 3 a 5 cm'],
 ['Cobrimento', 'fundação em contato com o solo', '5 cm']], 'l')}

<h2>5. Parâmetros do solo (adotados)</h2>
<p>Não há sondagem. Foram adotados parâmetros compatíveis com a tensão admissível indicada pelo contratante:</p>
{tab(['Parâmetro', 'Valor'], [['Tensão admissível no fundo do tubulão', 'σadm = 2,0 kgf/cm² (196 kPa)'], ['Ângulo de atrito', 'φ = 28°'], ['Peso específico', 'γ = 18 kN/m³'],
 ['Empuxo passivo (Rankine)', 'Kp = tan²(45° + φ/2) = %s' % f(R['Kp'], 2)], ['Empuxo ativo', 'Ka = 1/Kp = %s' % f(R['Ka'], 2)], ['Coeficiente líquido', 'Kp − Ka = %s' % f(R['K'], 2)]], 'l')}
<p class="note">Os parâmetros devem ser confirmados na escavação por engenheiro. Havendo aterro ou solo mole, aprofundar o fuste até o solo natural firme.</p>

<h2>6. Ações</h2>
<h3>6.1 Modelo estrutural</h3>
<p>Coluna em balanço engastada na placa de base, com a lança no topo. A carga içada e a talha ficam na ponta da lança, a 5,00 m do eixo (posição mais desfavorável). Como a lança gira 270°, o momento na base pode atuar em <b>qualquer direção</b>, e a fundação é verificada e armada de forma simétrica.</p>
<figure>{img('fig_conjunto.png', '46%')}<figcaption>Figura 1 — Conjunto guindaste (tracejado) + fundação, conforme prancha FUND-01.</figcaption></figure>
<h3>6.2 Cargas</h3>
<p>O fabricante informa só o peso total (1.412 kg). A separação abaixo é estimada e deve ser substituída pelos valores do fabricante, se disponíveis.</p>
{tab(['Carga', 'Valor (kgf)', 'Braço até o eixo (m)', 'Momento (kgf·m)'], [
 ['Carga içada Q (variável)', '1.000', '5,00', '5.000'], ['Talha + trole (estimado)', '100', '5,00', '500'],
 ['Lança (estimado)', '350', '2,60', '910'], ['Cabeçote, motor e painel (estimado)', '200', '0,30', '60'],
 ['Coluna e placa (restante)', '%d' % R['col'], '0', '0'], ['<b>Total estático</b>', '<b>%s</b>' % f(R['Nk'], 0), '', '<b>%s</b>' % f(R['Mk_s'], 0)]])}
<h3>6.3 Coeficiente dinâmico (impacto)</h3>
<p>No içamento a carga sofre um acréscimo dinâmico. Para talha de velocidade normal adota-se <b>ψ = 1,15</b> (NBR 8400), aplicado à carga içada e à talha.</p>
<div class="eq">M,serv = (1.000 + 100) × 1,15 × 5,00 + 350 × 2,60 + 200 × 0,30 = {f(R['Mk_d'], 0)} kgf·m = {f(R['M'], 1)} kN·m
N,serv = 1.412 + (1.000 + 100) × 1,15 = {f(R['Nk_d'], 0)} kgf = {f(R['N'], 1)} kN</div>
<h3>6.4 Ações horizontais e torção</h3>
<p>Giro a 1 rpm: velocidade na ponta ≈ 0,52 m/s. Com aceleração e frenagem em ~2 s, a aceleração é ≈ 3% de g. Adotou-se, a favor da segurança, <b>H = 5%</b> das massas móveis (carga, talha e lança), aplicado no topo (5,00 m).</p>
<div class="eq">H = 0,05 × (1.000 + 100 + 350) kgf = {f(R['H'], 2)} kN  →  M,H = {f(R['H'], 2)} × 5,00 = {f(R['MH'], 2)} kN·m (direção perpendicular)
M,resultante = √({f(R['M'], 1)}² + {f(R['MH'], 2)}²) = {f(R['Mres'], 1)} kN·m
Mt (torção do giro) ≈ 2 kN·m</div>
<h3>6.5 Prova de carga</h3>
<div class="eq">M,ensaio = (1.250 + 100) × 5,00 + 910 + 60 = {f(R['Mtest'], 0)} kgf·m = {f(R['Mtest'] * 9.80665 / 1000, 1)} kN·m</div>

<h2>7. Esforços na base da coluna (topo do bloco)</h2>
{tab(['Esforço', 'Característico estático', 'Serviço (ψ = 1,15)', 'Cálculo ELU (γf = 1,4)'], [
 ['Normal N', '%s kN (%s tf)' % (f(R['Nk'] * .00980665, 1), f(R['Nk'] / 1000, 2)), '%s kN (%s tf)' % (f(R['N'], 1), f(tf(R['N']), 2)), '%s kN · usar 1,0 × N quando favorável' % f(R['Nd'], 1)],
 ['Momento M (qualquer direção)', '%s kN·m (%s tf·m)' % (f(R['Mk_s'] * .00980665, 1), f(R['Mk_s'] / 1000, 2)), '<b>%s kN·m (%s tf·m)</b>' % (f(R['Mres'], 1), f(tf(R['Mres']), 2)), '<b>%s kN·m (%s tf·m)</b>' % (f(R['Md'], 1), f(tf(R['Md']), 1))],
 ['Cortante H', '—', '%s kN' % f(R['H'], 2), '%s kN' % f(1.4 * R['H'], 2)], ['Torção Mt', '—', '2,0 kN·m', '2,8 kN·m']])}

<h2>8. Chumbadores M30</h2>
<p>Distribuição elástica nos 8 chumbadores (cantos e meios dos lados, a 450 mm do centro). O momento polar dos chumbadores é igual em qualquer direção:</p>
<div class="eq">Σd² = 6 × 0,45² = {f(R['S'], 3)} m²
Momento na diagonal (pior caso, chumbador de canto a d = 0,636 m):
T = M × 0,636 / {f(R['S'], 3)} − N/8 = {f(R['c_diag'], 3)} × M − N/8
Estático:   T = {f(R['c_diag'], 3)} × {f(R['Mk_s'] * .00980665, 1)} − {f(R['Nk'] * .00980665, 1)}/8 = {f(R['T_s'], 1)} kN ({f(tf(R['T_s']), 2)} tf)  · fabricante: 27,9 kN (2,85 tf)
Serviço:    T = {f(R['T_d'], 1)} kN ({f(tf(R['T_d']), 2)} tf)
ELU:        Td = {f(R['c_diag'], 3)} × {f(R['Md'], 1)} − {f(R['N'], 1)}/8 = {f(R['T_ELU'], 1)} kN</div>
<p>O valor estático confere com o informado pelo fabricante (diferença de ~8%, devida às estimativas da talha e da posição da carga), o que valida o modelo.</p>
<div class="eq">Resistência à tração do M30 (NBR 8800): Ft,Rd = 0,75 × Ab × fub / 1,35 = 0,75 × {f(R['Ab'], 2)} × 40 / 1,35 = {f(R['FtRd'], 0)} kN ≥ {f(R['T_ELU'], 1)} kN  {ok}
Arrancamento (cone de concreto, hef = 650 mm, concreto fissurado): NRd ≈ 7,7 × √25 × 650^1,5 / 1,5 = {f(R['NRd'], 0)} kN ≥ {f(R['T_ELU'], 1)} kN  {ok}</div>
<p class="note">Material, comprimento e ancoragem dos chumbadores conforme o fabricante. Porca e contraporca; reaperto após 30 dias de uso.</p>

<h2>9. Geometria da fundação</h2>
{tab(['Elemento', 'Dimensões', 'Peso próprio'], [['Bloco B1', '120 × 120 × 120 cm, topo no piso (±0,00), fundo em −1,20', '1,728 m³ × 25 = %s kN' % f(R['Wb'], 1)],
 ['Tubulão T1', 'fuste Ø 80 cm × 2,00 m, sem base alargada, fundo em −3,20', '0,503 × 2,00 × 25 = %s kN' % f(R['Wf'], 1)],
 ['Lastro', 'concreto magro e = 5 cm sob o bloco', '—']], 'l')}
<figure>{img('fig_tubulao.png', '48%')} {img('fig_bloco.png', '50%')}<figcaption>Figura 2 — Detalhamento do tubulão T1 e do bloco B1 (prancha FUND-01).</figcaption></figure>

<h2>10. Tensão no fundo do tubulão</h2>
<p>Desprezando o atrito lateral e o alívio do solo escavado (a favor da segurança):</p>
<div class="eq">N,base = N + P,bloco + P,fuste = {f(R['N'], 1)} + {f(R['Wb'], 1)} + {f(R['Wf'], 1)} = {f(R['Nb'], 1)} kN
A,base = π × 0,80² / 4 = {f(R['A'], 3)} m²
σ = {f(R['Nb'], 1)} / {f(R['A'], 3)} = {f(R['sig'], 0)} kPa = {f(R['sigk'], 2)} kgf/cm² ≤ σadm = 2,0 kgf/cm²  {ok}</div>
<p>O momento é absorvido pelo empuxo lateral do solo (item 11). Só uma parcela pequena chega ao fundo, o que é coberto pela folga do atrito lateral desprezado.</p>

<h2>11. Tombamento</h2>
<p>A carga vertical é pequena (excentricidade M/N ≈ {f(R['Mres'] / R['Nb'], 2)} m na base, maior que o raio do fuste). Por isso o momento é resistido pelo <b>empuxo passivo</b> do solo contra o bloco e o fuste. O conjunto é tratado como um elemento curto e rígido girando em torno do fundo, com empuxo passivo líquido de Rankine, sem majoração (mais conservador que o método de Broms, que usa 3·Kp):</p>
<div class="eq">p(z) = (Kp − Ka) × γ × z × b(z)     b = 1,20 m no bloco (0 a 1,20 m) e 0,80 m no fuste (1,20 a 3,20 m)
Mu = ∫₀ᴸ (Kp − Ka) × γ × z × b(z) × (L − z) dz,   L = 3,20 m
Mu = {f(R['Mu'], 0)} kN·m ({f(tf(R['Mu']), 1)} tf·m)
M,atuante no fundo = M + H × L = {f(R['Mres'], 1)} + {f(R['H'], 2)} × 3,20 = {f(R['Mbase'], 1)} kN·m
FS = {f(R['Mu'], 0)} / {f(R['Mbase'], 1)} = {f(R['FS'], 2)} ≥ 2,0  {ok}</div>
<p>Com 2,80 m de profundidade o FS seria {f(R['FS28'], 2)} (mínimo). Foram adotados 3,20 m (FS ≈ 3,0) pela ausência de sondagem e pela carga cíclica do giro. Na prova de carga (M = {f(R['Mtest'] * .00980665, 1)} kN·m) o FS fica em {f(R['Mu'] / (R['Mtest'] * .00980665 + R['H'] * 3.2), 2)}.</p>
<p>Deslizamento e torção: H = {f(R['H'], 2)} kN e Mt = 2 kN·m são desprezíveis diante do empuxo passivo e do atrito lateral mobilizáveis.</p>

<h2>12. Fuste do tubulão</h2>
<h3>12.1 Flexão</h3>
<p>Seção circular Ø 80 cm, C25, CA-50, 10 Ø 12,5 (As = {f(R['As'], 2)} cm², ρ = {f(R['rho'] * 100, 2)}%), centro das barras a 6 cm da face. Cálculo no ELU por equilíbrio da seção (diagrama retangular 0,8x, 0,85fcd, εcu = 3,5‰), desprezando a compressão (a favor da segurança):</p>
<div class="eq">Md = {f(R['Md'], 1)} kN·m (seção mais solicitada, logo abaixo do bloco)
MRd = {f(R['MRd'], 0)} kN·m  (linha neutra x = {f(R['xLN'] * 100, 1)} cm)
MRd / Md = {f(R['MRd'] / R['Md'], 2)}  {ok}</div>
<p>Armadura mínima de flexão (NBR 6118, C25): As,min = 0,15% × Ac = 0,0015 × 5.027 = 7,5 cm² ≤ 12,27 cm² {ok}. A folga em MRd foi mantida pelo caráter cíclico da carga.</p>
<h3>12.2 Cisalhamento</h3>
<div class="eq">Vk ≈ 1,5 × M,fundo / L = 1,5 × {f(R['Mbase'], 1)} / 3,20 = {f(R['Vk'], 1)} kN  →  Vd = {f(R['Vd'], 1)} kN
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
Compressão sob a placa (graute): σ ≈ N/A + M/W = {f(R['N'], 1)}/1,0 + {f(R['Mres'], 1)}/0,167 = {f(R['sig_plate'], 2)} MPa ≪ fcd = 17,9 MPa  {ok}</div>
<p>Os chumbadores (embutimento de 65 cm) e as barras N1 do tubulão (que sobem até a malha superior do bloco) se sobrepõem em altura, formando a ligação direta entre a coluna e o fuste. Os estribos verticais N3 (8 em X + 8 em Y, Ø 10 c/15) formam as malhas superior e inferior e a suspensão; as costelas N4 (Ø 8 c/15) confinam as faces laterais.</p>

<h2>14. Armaduras e quantitativos</h2>
{tab(['N', 'Elemento', 'Ø (mm)', 'Qtd', 'Comp. unit. (cm)', 'Comp. total (m)'], [
 ['1', 'T1 — longitudinal (305 + gancho 30)', '12,5', '10', '335', '33,50'], ['2', 'T1 — estribo circular Ø70 (10 c/10 + 5 c/20)', '6,3', '15', '250', '37,50'],
 ['3', 'B1 — estribo vertical fechado 108 × 110 (8 X + 8 Y)', '10,0', '16', '456', '72,96'], ['4', 'B1 — estribo horizontal (costela) 110 × 110', '8,0', '7', '456', '31,92']])}
{tab(['Material', 'Quantidade'], [['Aço CA-50 (+10%)', '%s kg' % f(R['kgT'], 1)], ['Concreto C25', '%s m³' % f(R['vol'], 2)], ['Concreto magro (lastro)', '0,05 m³'], ['Forma do bloco', '5,76 m²'], ['Taxa de aço', '%d kg/m³' % round(R['kgT'] / R['vol'])]])}

<h2>15. Resumo das verificações</h2>
{tab(['Verificação', 'Solicitante', 'Resistente / limite', 'Situação'], [
 ['Tração no chumbador (ELU)', '%s kN' % f(R['T_ELU'], 1), '%s kN' % f(R['FtRd'], 0), ok],
 ['Tensão no fundo do tubulão', '%s kgf/cm²' % f(R['sigk'], 2), '2,00 kgf/cm²', ok],
 ['Tombamento (FS)', '%s kN·m' % f(R['Mbase'], 1), '%s kN·m → FS = %s ≥ 2,0' % (f(R['Mu'], 0), f(R['FS'], 2)), ok],
 ['Flexão do fuste', '%s kN·m' % f(R['Md'], 1), '%s kN·m' % f(R['MRd'], 0), ok],
 ['Cisalhamento do fuste', '%s kN' % f(R['Vd'], 1), '%s kN (Vc)' % f(R['Vc'], 0), ok],
 ['Suspensão no bloco', '%s cm²' % f(R['As_susp'], 2), '%s cm²' % f(R['As_legs'], 2), ok]])}

<h2>16. Recomendações executivas</h2>
<p>1. Tubulão a céu aberto, sem base alargada. Inspeção do fundo por engenheiro antes de concretar: solo natural firme e sem água.<br>
2. Concretar fuste e bloco de uma vez, ou escarificar e limpar a junta.<br>
3. Posicionar os chumbadores com o gabarito do fabricante; conferir posição, prumo e nível antes e depois da concretagem.<br>
4. Graute não retrátil sob a placa após nivelar a coluna.<br>
5. Liberar o guindaste somente após 28 dias de cura. Fazer a prova de carga (1,25 t) e conferir o prumo da coluna depois dela.<br>
6. Reapertar as porcas dos chumbadores após 30 dias de uso.</p>
<div class="box note"><b>Limitações.</b> Sem sondagem: parâmetros do solo adotados (σadm = 2,0 kgf/cm², φ = 28°, γ = 18 kN/m³). A separação do peso do guindaste (lança, talha, cabeçote) é estimada; se o fabricante fornecer as reações na base, os esforços devem ser atualizados. Esta memória deve ser conferida e assinada pelo responsável técnico.</div>
<p style="margin-top:22px">__________________________________________<br><b>ADEMILSON FIGUEIREDO GOMES</b><br>CREA-MG 229.868/D</p>
</body></html>'''
open(os.path.join(D, 'memoria.html'), 'w').write(html)
