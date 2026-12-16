// V164 — PAREDE DE VEDAÇÃO: parede interna que não é estrutural (para passar instalações).
//  • no cartão da parede: caixa "Parede de vedação (sem elevação)";
//  • na planta (tela e prancha): o nome sai "Parede N — vedação";
//  • nas pranchas: a parede não gera elevação, corte nem fiadas;
//  • na laje (módulo de cargas): a parede não apoia nem divide a laje (ver 21-v77, V164);
//  • nas notas: "Paredes de vedação: P5, P12 — alvenaria de vedação, sem graute e sem armadura, encunhamento flexível no topo".
(function () {
  'use strict';
  const ved = w => !!w?.vedacao160;
  const lista = () => (state.walls || []).map((w, i) => ved(w) ? i + 1 : 0).filter(Boolean);
  window.vedacao160 = { de: ved, lista };

  const css = document.createElement('style'); css.id = 'ved160css';
  css.textContent = '#wcard85 .ved160c{display:flex;gap:6px;align-items:center;margin-top:6px;font-size:12px;font-weight:600;color:#5b3d00}#wcard85 .ved160c input{width:auto}';
  document.head.append(css);

  const refaz = () => { try { plotSignature26 = ''; } catch {} try { drawPlan(); } catch {} try { window.L7?.().touch?.(); } catch {} };

  // cartão da parede
  function cartao() {
    const box = document.getElementById('wcard85'); if (!box) return;
    const i = Number(document.getElementById('wsel85')?.value ?? -1), w = state.walls?.[i];
    let c = box.querySelector('.ved160c');
    if (!w) { c?.remove(); return; }
    if (!c) {
      c = document.createElement('label'); c.className = 'ved160c';
      c.innerHTML = '<input type="checkbox"><span>Parede de vedação (sem elevação; não apoia a laje)</span>';
      box.append(c);
      c.querySelector('input').addEventListener('change', e => { const j = Number(document.getElementById('wsel85')?.value ?? -1), W = state.walls?.[j]; if (!W) return; if (e.target.checked) W.vedacao160 = 1; else delete W.vedacao160; refaz(); });
    }
    const inp = c.querySelector('input'); if (inp.checked !== ved(w)) inp.checked = ved(w);
  }
  new MutationObserver(() => cartao()).observe(document.body, { childList: true, subtree: true });

  // nome na planta (prancha / SVG)
  try {
    const gs = generalSVG;
    generalSVG = function (g, ...rest) {
      let r = gs.call(this, g, ...rest);
      try {
        if (typeof r === 'string' && lista().length)
          r = r.replace(/(<g data-wall-label28="(\d+)"[^>]*>[\s\S]*?<text[^>]*>)Parede (\d+)(<\/text>)/g, (m, a, i, n, b) => ved(state.walls[Number(i)]) ? a + 'Parede ' + n + ' — vedação' + b : m);
      } catch (e) { console.error('V164 planta', e); }
      return r;
    };
  } catch {}

  // nome na planta (tela)
  try {
    const dp = drawPlan;
    drawPlan = function (...a) {
      const r = dp.apply(this, a);
      try {
        const L = lista(); if (!L.length) return r;
        const c = document.getElementById('plan'), ctx = c?.getContext('2d'); if (!ctx) return r;
        const O = c.planOrigin25 || { x: 0, y: 0 }, pg = Number(document.getElementById('page')?.value) || 1;
        ctx.save(); ctx.translate(-O.x, -O.y);
        for (const l of PlanEngine.labels(state.walls, pg, image)) {
          if (!ved(state.walls[l.wall - 1])) continue;
          ctx.save(); ctx.translate(l.x, l.y); ctx.rotate(readableAngle(l.angle) * Math.PI / 180);
          ctx.font = 'bold 7px Arial'; ctx.fillStyle = '#8a3b00'; ctx.textAlign = 'center'; ctx.fillText('vedação', 0, 11);
          ctx.restore();
        }
        ctx.restore();
      } catch (e) { console.error('V164 tela', e); }
      return r;
    };
  } catch {}

  // pranchas: sem elevação para parede de vedação; nota agrupada
  try {
    const cp = collectPlot26;
    collectPlot26 = function (...a) {
      const res = cp.apply(this, a);
      try {
        const L = new Set(lista()); if (!L.size || !res?.items) return res;
        res.items = res.items.filter(it => { const m = String(it.title || '').match(/^Parede (\d+)\b/); return !(m && L.has(Number(m[1]))); });
      } catch (e) { console.error('V164 pranchas', e); }
      return res;
    };
  } catch {}

  // notas executivas das pranchas
  try {
    const np = window.notasParedes152;
    if (typeof np === 'function') window.notasParedes152 = function (...a) {
      const out = np.apply(this, a) || [];
      try { const L = lista(); if (L.length) out.push('PAREDES DE VEDAÇÃO — ' + L.map(n => 'P' + n).join(', ') + ': alvenaria de vedação, sem graute e sem armadura, não apoiam a laje; sem elevação; encunhamento flexível no topo.'); } catch {}
      return out;
    };
  } catch {}
})();
