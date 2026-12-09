// V157 — Pilares de concreto lançados no próprio projeto (sem IFC).
//  1. Painel "Pilares de concreto": lista com nome, seção, altura, armadura longitudinal, estribos e fck; editar e excluir.
//  2. "Ler do DXF": procura retângulos na camada PILAR (ou PILARES) do DXF da planta aberta e cria os pilares na posição.
//  3. "Lançar com clique": clique na planta = centro do pilar; tecla R gira 90° antes de clicar.
//  4. Na planta: pilar cheio em cinza-concreto com o nome e a seção. Gravado no projeto (dentro de loads77).
//  5. Quantitativo: concreto (m³), fôrma (m²) e aço (kg) por pilar e total, com barras e estribos.
(function () {
  'use strict';
  const N = v => { const x = Number(String(v ?? '').replace(',', '.')); return Number.isFinite(x) ? x : 0; };
  const $id = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const fx = (v, d = 2) => Number(v).toFixed(d).replace('.', ',');
  const msg = t => { const s = $id('planStatus'); if (s) s.textContent = t; };
  const S = () => { let s = null; try { s = window.loads77?.S?.(); } catch {} s = s || (state.pil157s ??= {}); return s; };
  const lista = () => (S().pil157 ??= []);
  const pagina = () => N($id('page')?.value) || 1;
  const KG = { 5: 0.154, 6.3: 0.245, 8: 0.395, 10: 0.617, 12.5: 0.963, 16: 1.578, 20: 2.466, 25: 3.853 };
  const kgm = d => KG[d] || (Math.PI * d * d / 4 * 7.85e-3);
  const PADRAO = { b: 15, h: 35, alt: 325, n: 6, d: 10, de: 5, s: 15, fck: 25, c: 2.5, espera: 50 };

  // ---------------------------------------------------------------- geometria (coordenadas do projeto, cm)
  const toPg = (pg, p) => window.toPage74 ? window.toPage74(pg, p) : p;
  const toW = (pg, p) => window.world74 ? window.world74(pg, p) : p;
  function cantos(P) {
    const a = N(P.ang) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), bx = N(P.b) / 2, hy = N(P.h) / 2;
    return [[-bx, -hy], [bx, -hy], [bx, hy], [-bx, hy]].map(([u, v]) => ({ x: N(P.x) + u * c - v * s, y: N(P.y) + u * s + v * c }));
  }
  function proximoNome() { let k = 1; const usados = new Set(lista().map(p => String(p.nome).toUpperCase())); while (usados.has('P' + k)) k++; return 'P' + k; }
  function novo(o) { const P = Object.assign({ id: 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), nome: proximoNome(), page: pagina(), ang: 0 }, PADRAO, o); lista().push(P); return P; }

  // ---------------------------------------------------------------- quantitativo
  function quant(P) {
    const b = N(P.b), h = N(P.h), alt = N(P.alt), c = N(P.c) || 2.5, d = N(P.d), de = N(P.de), s = N(P.s) || 15;
    const conc = b * h * alt / 1e6, forma = 2 * (b + h) * alt / 1e4;
    const Lb = (alt + N(P.espera)) / 100, kgL = N(P.n) * Lb * kgm(d);
    const ne = Math.floor(alt / s) + 1, Le = (2 * (b - 2 * c) + 2 * (h - 2 * c) + 2 * 10 * de / 10) / 100, kgE = ne * Le * kgm(de);
    return { conc, forma, Lb, kgL, ne, Le, kgE, kg: kgL + kgE };
  }

  // ---------------------------------------------------------------- planta
  function desenhar() {
    const pg = pagina(), L = lista().filter(p => N(p.page) === pg); if (!L.length) return;
    const c = $id('plan'); if (!c || c.width < 2) return;
    const ctx = c.getContext('2d'), o = c.planOrigin25 || { x: 0, y: 0 }, r = c.getBoundingClientRect(), px = r.width ? c.width / r.width : 1;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, -o.x, -o.y);
    for (const P of L) {
      const q = cantos(P).map(p => toPg(pg, p));
      ctx.beginPath(); q.forEach((t, k) => k ? ctx.lineTo(t.x, t.y) : ctx.moveTo(t.x, t.y)); ctx.closePath();
      ctx.fillStyle = 'rgba(100,116,139,.85)'; ctx.fill(); ctx.lineWidth = 1.4 * px; ctx.strokeStyle = '#0f172a'; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(q[0].x, q[0].y); ctx.lineTo(q[2].x, q[2].y); ctx.moveTo(q[1].x, q[1].y); ctx.lineTo(q[3].x, q[3].y); ctx.lineWidth = .6 * px; ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.stroke();
      const cx = q.reduce((a, t) => a + t.x / 4, 0), top = Math.min(...q.map(t => t.y));
      ctx.font = `bold ${11 * px}px Segoe UI,Arial`; ctx.textAlign = 'center'; ctx.textBaseline = 'bottom';
      const t = P.nome + ' ' + fx(P.b, 0) + '×' + fx(P.h, 0);
      ctx.lineWidth = 3 * px; ctx.strokeStyle = '#fff'; ctx.strokeText(t, cx, top - 6 * px); ctx.fillStyle = "#334155"; ctx.fillText(t, cx, top - 6 * px);
    }
    if (lancando && mouse) { const P = Object.assign({}, PADRAO, { ang: girar ? 90 : 0 }, toW(pg, mouse)), q = cantos(P).map(p => toPg(pg, p)); ctx.beginPath(); q.forEach((t, k) => k ? ctx.lineTo(t.x, t.y) : ctx.moveTo(t.x, t.y)); ctx.closePath(); ctx.setLineDash([4 * px, 3 * px]); ctx.strokeStyle = '#e11d48'; ctx.lineWidth = 1.5 * px; ctx.stroke(); }
    ctx.restore();
  }
  try { const dp = drawPlan; drawPlan = function (...a) { const r = dp.apply(this, a); try { desenhar(); } catch (e) { console.error('V157 planta', e); } return r; }; } catch (e) { console.error('V157', e); }

  // ---------------------------------------------------------------- ler da camada PILAR do DXF
  function lerDXF() {
    const pg = pagina(), src = (window.plants36 || (typeof plants36 !== 'undefined' ? plants36 : [])).find(s => s.type === 'dxf' && (s.pages || []).map(N).includes(pg));
    const m = src?.canvas?.map74;
    if (!src || !m) { msg('Pilares: a planta aberta não é um DXF (ou ainda não foi lido).'); return 0; }
    const calib = N(state.pageScales23?.[pg]) > 0 || (state.walls || []).some(w => N(w.page || 1) === pg && N(w.planScale) > 0);
    if (!calib) { msg('Pilares: calibre a planta primeiro (cota conhecida) para o programa saber a medida em cm.'); return 0; }
    let txt = ''; try { txt = atob(src.data); } catch { msg('Pilares: não consegui ler o DXF.'); return 0; }
    const ln = txt.split(/\r?\n/), segs = [];
    let i = 0; const ent = ln.indexOf('ENTITIES'); if (ent > 0) i = ent;
    while (i < ln.length - 1) {
      if (ln[i].trim() !== '0') { i++; continue; }
      const tipo = ln[i + 1].trim(); if (tipo !== 'LINE' && tipo !== 'LWPOLYLINE') { i += 2; continue; }
      let j = i + 2, lay = '', xs = [], ys = [], fech = 0, x2 = null, y2 = null;
      while (j < ln.length - 1 && ln[j].trim() !== '0') { const g = ln[j].trim(), v = ln[j + 1].trim(); if (g === '8') lay = v; else if (g === '10') xs.push(N(v)); else if (g === '20') ys.push(N(v)); else if (g === '11') x2 = N(v); else if (g === '21') y2 = N(v); else if (g === '70') fech = N(v) & 1; j += 2; }
      if (/^PILAR(ES)?$/i.test(lay)) {
        if (tipo === 'LINE' && x2 != null) segs.push([{ x: xs[0], y: ys[0] }, { x: x2, y: y2 }]);
        else { const p = xs.map((x, k) => ({ x, y: ys[k] })); for (let k = 0; k + 1 < p.length; k++) segs.push([p[k], p[k + 1]]); if (fech && p.length > 2) segs.push([p[p.length - 1], p[0]]); }
      }
      i = j;
    }
    if (!segs.length) { msg('Pilares: nenhuma linha na camada PILAR deste DXF.'); return 0; }
    // agrupa linhas que se tocam
    const grupos = []; const perto = (a, b) => Math.hypot(a.x - b.x, a.y - b.y) < 1;
    for (const sg of segs) { const gs = grupos.filter(g => g.some(t => t.some(p => sg.some(q => perto(p, q))))); if (!gs.length) grupos.push([sg]); else { gs[0].push(sg); for (const g of gs.slice(1)) { gs[0].push(...g); grupos.splice(grupos.indexOf(g), 1); } } }
    const toCanvas = (x, y) => ({ x: m.margin + (x - m.minX) * m.scale, y: m.margin + (m.maxY - y) * m.scale });
    const novos = [];
    for (const g of grupos) {
      // retângulo mínimo pela direção da linha mais longa
      const pts = g.flat().map(p => toW(pg, toCanvas(p.x, p.y)));
      const lg = g.map(([a, b]) => [toW(pg, toCanvas(a.x, a.y)), toW(pg, toCanvas(b.x, b.y))]).sort((u, v) => Math.hypot(v[1].x - v[0].x, v[1].y - v[0].y) - Math.hypot(u[1].x - u[0].x, u[1].y - u[0].y))[0];
      const a = Math.atan2(lg[1].y - lg[0].y, lg[1].x - lg[0].x), c = Math.cos(a), s = Math.sin(a);
      const u = pts.map(p => p.x * c + p.y * s), v = pts.map(p => -p.x * s + p.y * c);
      const du = Math.max(...u) - Math.min(...u), dv = Math.max(...v) - Math.min(...v); if (du < 5 || dv < 5 || du > 300 || dv > 300) continue;
      const mu = (Math.max(...u) + Math.min(...u)) / 2, mv = (Math.max(...v) + Math.min(...v)) / 2, cx = mu * c - mv * s, cy = mu * s + mv * c;
      if (lista().some(P => N(P.page) === pg && Math.hypot(N(P.x) - cx, N(P.y) - cy) < 5)) continue;
      // b = menor lado, h = maior lado
      let ang = a * 180 / Math.PI, b = du, h = dv; if (du > dv) { b = dv; h = du; ang += 90; }
      ang = ((Math.round(ang * 10) / 10) % 180 + 180) % 180;
      novos.push({ x: cx, y: cy, b: Math.round(b * 2) / 2, h: Math.round(h * 2) / 2, ang, page: pg });
    }
    // numeração em ordem de leitura: de cima para baixo, da esquerda para a direita
    novos.sort((p, q) => Math.abs(q.y - p.y) > 20 ? q.y - p.y : p.x - q.x).forEach(o => novo(o));
    return novos.length;
  }

  // ---------------------------------------------------------------- lançar com clique
  let lancando = false, girar = false, mouse = null;
  const ponto = e => { const c = $id('plan'), r = c.getBoundingClientRect(); return { x: (e.clientX - r.left) * c.width / r.width + (c.planOrigin25?.x || 0), y: (e.clientY - r.top) * c.height / r.height + (c.planOrigin25?.y || 0) }; };
  document.addEventListener('pointerdown', e => {
    if (!lancando || e.button !== 0 || e.target?.id !== 'plan') return;
    e.preventDefault(); e.stopImmediatePropagation();
    const w = toW(pagina(), ponto(e)), P = novo({ x: w.x, y: w.y, ang: girar ? 90 : 0 });
    lancando = false; mouse = null; painel(); try { drawPlan(); } catch {} msg('Pilar ' + P.nome + ' lançado. Confira seção e armadura no painel.');
  }, true);
  document.addEventListener('pointermove', e => { if (!lancando || e.target?.id !== 'plan') return; mouse = ponto(e); try { drawPlan(); } catch {} }, true);
  document.addEventListener('keydown', e => { if (!lancando) return; if (e.key === 'Escape') { lancando = false; mouse = null; try { drawPlan(); } catch {} msg('Lançamento de pilar cancelado.'); } if (e.key === 'r' || e.key === 'R') { girar = !girar; try { drawPlan(); } catch {} } }, true);

  // ---------------------------------------------------------------- painel
  const css = document.createElement('style');
  css.textContent = `#pil157{position:fixed;left:190px;top:130px;width:auto;max-width:calc(100vw - 220px);max-height:calc(100vh - 180px);z-index:62;display:none;flex-direction:column;background:#fff;border:1px solid #b9c6d3;border-radius:9px;box-shadow:0 8px 24px rgba(16,46,75,.22);font:12px 'Segoe UI',Arial,sans-serif;color:#1d2b38}
#pil157.on{display:flex}#pil157 .t{display:flex;align-items:center;gap:6px;padding:6px 8px;background:#334155;color:#fff;border-radius:8px 8px 0 0;cursor:move;user-select:none}#pil157 .t b{flex:1}#pil157 .t button{background:none!important;border:0!important;color:#e2e8f0!important;cursor:pointer;font-size:13px;min-height:0!important;padding:0 3px!important}
#pil157 .c{padding:7px 9px;overflow:auto}#pil157 .bt{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}#pil157 .bt button,#pil157 td button{font-size:11.5px!important;padding:3px 8px!important;min-height:0!important;height:auto!important;border-radius:5px!important;border:1px solid #475569!important;background:#f1f5f9!important;color:#1e293b!important;cursor:pointer}#pil157 .bt button.pri{background:#475569!important;color:#fff!important}
#pil157 table{border-collapse:collapse;width:100%;margin:4px 0}#pil157 th,#pil157 td{border:1px solid #d5dde6;padding:2px 4px;text-align:center;white-space:nowrap}#pil157 th{background:#eef2f6;font-size:11px}#pil157 td input{width:44px!important;font-size:11.5px!important;padding:1px 2px!important;min-height:0!important;height:auto!important;text-align:center;margin:0!important}#pil157 td input.nm{width:38px!important}#pil157 .n{color:#6a7c8e;font-size:11px;margin:4px 0}#pil157 tfoot td{font-weight:600;background:#f8fafc}`;
  document.head.append(css);
  const box = document.createElement('div'); box.id = 'pil157'; box.className = 'noPrint';
  box.innerHTML = '<div class="t"><b>▮ Pilares de concreto</b><button data-a="x" title="Fechar">✕</button></div><div class="c"></div>';
  document.body.append(box);
  const corpo = box.querySelector('.c');
  const CAMPOS = [['nome', 'Nome', 'nm'], ['b', 'b (cm)'], ['h', 'h (cm)'], ['alt', 'Altura (cm)'], ['n', 'Nº barras'], ['d', 'Ø long. (mm)'], ['de', 'Ø estribo (mm)'], ['s', 'Estribo c/ (cm)'], ['fck', 'fck (MPa)']];
  function painel() {
    const pg = pagina(), L = lista().filter(p => N(p.page) === pg), T = { conc: 0, forma: 0, kg: 0 };
    const linhas = L.map(P => { const q = quant(P); T.conc += q.conc; T.forma += q.forma; T.kg += q.kg; return `<tr data-id="${P.id}">${CAMPOS.map(([k, , cl]) => `<td><input data-k="${k}" class="${cl || ''}" value="${esc(k === 'nome' ? P[k] : fx(P[k], k === 'd' || k === 'de' ? 1 : 0).replace(/,0$/, ''))}"></td>`).join('')}<td>${fx(q.conc, 3)}</td><td>${fx(q.kg, 1)}</td><td><button data-a="gira" title="Girar 90°">⟳</button> <button data-a="del" title="Excluir">🗑</button></td></tr>`; }).join('');
    corpo.innerHTML = `<div class="bt"><button class="pri" data-a="dxf">📥 Ler do DXF (camada PILAR)</button><button data-a="lancar">➕ Lançar com clique</button><button data-a="quant">📋 Quantitativo</button></div>
${L.length ? `<table><thead><tr>${CAMPOS.map(c => `<th>${c[1]}</th>`).join('')}<th>Concreto (m³)</th><th>Aço (kg)</th><th></th></tr></thead><tbody>${linhas}</tbody><tfoot><tr><td colspan="${CAMPOS.length}">Total desta planta · fôrma ${fx(T.forma, 2)} m²</td><td>${fx(T.conc, 3)}</td><td>${fx(T.kg, 1)}</td><td></td></tr></tfoot></table>` : '<p class="n">Nenhum pilar nesta planta.</p>'}
<p class="n">Altura = do piso ao topo do pilar. Aço: barras longitudinais com ${PADRAO.espera} cm de espera/arranque + estribos com ganchos (cobrimento ${fx(PADRAO.c, 1)} cm). Lançar com clique: R gira 90°, Esc cancela.</p>`;
  }
  function quantitativo() {
    const L = lista(); if (!L.length) { msg('Nenhum pilar lançado.'); return; }
    const pgNome = pg => { try { return (pages36 || []).find(p => N(p.id) === N(pg))?.name || ('Planta ' + pg); } catch { return 'Planta ' + pg; } };
    let tc = 0, tf = 0; const aco = {};
    const rows = L.map(P => { const q = quant(P); tc += q.conc; tf += q.forma; aco[P.d] = (aco[P.d] || 0) + q.kgL; aco[P.de] = (aco[P.de] || 0) + q.kgE; return `<tr><td>${esc(P.nome)}</td><td>${esc(pgNome(P.page))}</td><td>${fx(P.b, 0)}×${fx(P.h, 0)}</td><td>${fx(P.alt / 100, 2)}</td><td>C${fx(P.fck, 0)}</td><td>${P.n} Ø${fx(P.d, 1).replace(/,0$/, '')} · L=${fx(q.Lb, 2)} m</td><td>${q.ne} Ø${fx(P.de, 1).replace(/,0$/, '')} c/${fx(P.s, 0)} · L=${fx(q.Le, 2)} m</td><td>${fx(q.conc, 3)}</td><td>${fx(q.forma, 2)}</td><td>${fx(q.kg, 1)}</td></tr>`; }).join('');
    const ta = Object.entries(aco).sort((a, b) => N(a[0]) - N(b[0])).map(([d, k]) => `<tr><td>CA-${N(d) <= 6 ? 60 : 50} Ø${fx(d, 1).replace(/,0$/, '')} mm</td><td>${fx(k, 1)} kg</td><td>${fx(k * 1.1, 1)} kg (+10% perdas)</td></tr>`).join('');
    const w = window.open('', '_blank'); if (!w) { msg('Libere as janelas do navegador para ver o quantitativo.'); return; }
    w.document.write(`<!doctype html><meta charset="utf-8"><title>Pilares de concreto — quantitativo</title><style>body{font:12px Segoe UI,Arial,sans-serif;margin:18px;color:#1d2b38}table{border-collapse:collapse;margin:8px 0}th,td{border:1px solid #b9c6d3;padding:3px 7px;text-align:center}th{background:#eef2f6}h2{margin:0 0 4px}</style>
<h2>Pilares de concreto — quantitativo</h2><div>${esc($id('project')?.value || '')}</div>
<table><tr><th>Pilar</th><th>Planta</th><th>Seção (cm)</th><th>Altura (m)</th><th>Concreto</th><th>Longitudinal</th><th>Estribos</th><th>Concreto (m³)</th><th>Fôrma (m²)</th><th>Aço (kg)</th></tr>${rows}
<tr><th colspan="7">Total</th><th>${fx(tc, 3)}</th><th>${fx(tf, 2)}</th><th>${fx(Object.values(aco).reduce((a, b) => a + b, 0), 1)}</th></tr></table>
<h3>Aço por bitola</h3><table><tr><th>Bitola</th><th>Peso</th><th>Compra</th></tr>${ta}</table>
<p>Barras longitudinais com espera/arranque de ${PADRAO.espera} cm. Estribos com cobrimento de ${fx(PADRAO.c, 1)} cm e ganchos de 10Ø em cada ponta. Concreto sem perdas.</p>`);
    w.document.close();
  }
  box.addEventListener('click', e => {
    const a = e.target.closest('[data-a]')?.dataset.a; if (!a) return;
    if (a === 'x') { box.classList.remove('on'); return; }
    if (a === 'dxf') { const n = lerDXF(); painel(); try { drawPlan(); } catch {} if (n) msg(n + ' pilar(es) lido(s) da camada PILAR. Confira armadura e altura no painel.'); else if (!/Pilares:/.test($id('planStatus')?.textContent || '')) msg('Nenhum pilar novo na camada PILAR.'); return; }
    if (a === 'lancar') { lancando = true; girar = false; msg('Clique na planta no centro do pilar (' + PADRAO.b + '×' + PADRAO.h + '). R gira 90°, Esc cancela.'); return; }
    if (a === 'quant') { quantitativo(); return; }
    const id = e.target.closest('tr[data-id]')?.dataset.id, P = lista().find(p => p.id === id); if (!P) return;
    if (a === 'del') { if (!confirm('Excluir o pilar ' + P.nome + '?')) return; lista().splice(lista().indexOf(P), 1); }
    if (a === 'gira') P.ang = (N(P.ang) + 90) % 180;
    painel(); try { drawPlan(); } catch {}
  });
  box.addEventListener('change', e => {
    const k = e.target.dataset.k, id = e.target.closest('tr[data-id]')?.dataset.id, P = lista().find(p => p.id === id); if (!k || !P) return;
    if (k === 'nome') P.nome = e.target.value.trim() || P.nome; else { const v = N(e.target.value); if (v > 0) P[k] = v; }
    painel(); try { drawPlan(); } catch {}
  });
  { const t = box.querySelector('.t'); let d = null;
    t.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; const r = box.getBoundingClientRect(); d = { dx: e.clientX - r.left, dy: e.clientY - r.top }; t.setPointerCapture(e.pointerId); });
    t.addEventListener('pointermove', e => { if (!d) return; box.style.left = Math.max(0, e.clientX - d.dx) + 'px'; box.style.top = Math.max(0, e.clientY - d.dy) + 'px'; });
    t.addEventListener('pointerup', () => { d = null; }); }
  function abrirPainel() { box.classList.add('on'); painel(); }
  window.pil157 = { abrirPainel, lerDXF, lista, quant, novo, painel };
})();
