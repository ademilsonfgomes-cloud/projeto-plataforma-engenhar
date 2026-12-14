// V158 — 3D: lajes em degrau (parte da casa com pé-direito mais alto) e beirais.
//  1. A laje mais baixa não passa mais por baixo da parte elevada: o trecho coberto pela laje mais alta sai da laje baixa.
//  2. Beirais / balanços lançados em Cargas (itens "edge" da cobertura) entram no 3D, cada um na altura da sua laje:
//     o item pode guardar o degrau (it.d75, em cm, 0 = laje do pavimento); sem isso vale o topo da parede mais próxima.
//  Só age quando o pavimento tem paredes com topos diferentes (desnível); o resto do 3D fica como estava.
(function () {
  'use strict';
  const N = v => { const x = Number(v); return Number.isFinite(x) ? x : 0; };
  const cellOf = (S, x, y) => { const ix = Math.floor((x - S.minX) / S.C), iy = Math.floor((y - S.minY) / S.C); return ix < 0 || iy < 0 || ix >= S.nx || iy >= S.ny ? -1 : iy * S.nx + ix; };
  const has = (S, x, y) => { if (!S) return false; const i = cellOf(S, x, y); return i >= 0 && !!S.in(i); };
  const inPoly = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a.y > y) !== (b.y > y) && x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x) c = !c; } return c; };
  const distSeg = (p, a, b) => { const dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L)); return Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy); };

  function beirais(ctx) {
    const s = window.loads77?.S?.(); if (!s || !ctx.top) return [];
    const pages = new Set(ctx.l.walls.map(w => N(w.page || 1)));
    const out = [];
    for (const it of s.items || []) {
      if (it.kind !== 'edge' || (it.tgt || 'piso') !== 'cob' || !pages.has(N(it.page))) continue;
      let P = null; try { P = window.loads77.polyOf(it); } catch {} if (!P || P.length < 3) continue;
      let d = it.d75;
      if (!Number.isFinite(Number(d))) {
        const c = P.reduce((a, q) => ({ x: a.x + q.x / P.length, y: a.y + q.y / P.length }), { x: 0, y: 0 });
        let best = Infinity; d = 0;
        for (const w of ctx.l.walls) { if (!w.line) continue; const A = ctx.world(N(w.page || 1), w.line[0]), B = ctx.world(N(w.page || 1), w.line[1]), e = distSeg(c, A, B); if (e < best) { best = e; d = N(w.top87); } }
      }
      const xs = P.map(q => q.x), ys = P.map(q => q.y);
      out.push({ P, d: N(d), x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) });
    }
    // áreas de laje só para o 3D (ex.: cômodo com um lado livre fechado por viga de borda): S().fill75 = [{page, pts, d75}]
    for (const f of s.fill75 || []) {
      if (!pages.has(N(f.page)) || !(f.pts || []).length) continue;
      const P = f.pts.map(q => window.world74(N(f.page), q)), xs = P.map(q => q.x), ys = P.map(q => q.y);
      out.push({ P, d: N(f.d75), fill: true, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) });
    }
    return out;
  }

  window.slabSteps75 = function (grp, ctx) {
    for (const g of grp) g.d0 = g.d;
    // pé-direito de base = altura da parede menos o degrau do topo (o 3D usa a altura mais comum, que pode ser a da parte elevada)
    try {
      const hs = {}; for (const w of ctx.l.walls) { const b = Math.round(N(w.height) - N(w.top87) + N(w.base87)); hs[b] = (hs[b] || 0) + 1; }
      const H0 = N(Object.entries(hs).sort((a, b) => b[1] - a[1])[0]?.[0]);
      if (H0 > 0 && Math.abs(H0 - N(ctx.l.H)) > .5) for (const g of grp) g.d = g.d + H0 - N(ctx.l.H);
    } catch {}
    const ok = grp.filter(g => g.S);
    if (ok.length < 2) return;
    const orig = new Map(ok.map(g => [g, g.S]));
    const B = beirais(ctx);
    for (const g of ok) {
      const S0 = orig.get(g), acima = ok.filter(h => h.d > g.d).map(h => orig.get(h)), meus = B.filter(b => Math.abs(b.d - g.d0) < 1);
      // V161 — área de laje só do 3D (fill75) num nível mais alto também sai da laje mais baixa (ex.: corredor coberto pela laje alta)
      const acimaF = B.filter(b => b.fill && b.d > g.d0 + .5);
      // grade aumentada para caber os beirais
      let minX = S0.minX, minY = S0.minY, maxX = S0.minX + S0.nx * S0.C, maxY = S0.minY + S0.ny * S0.C;
      for (const b of meus) { minX = Math.min(minX, b.x0 - S0.C); minY = Math.min(minY, b.y0 - S0.C); maxX = Math.max(maxX, b.x1 + S0.C); maxY = Math.max(maxY, b.y1 + S0.C); }
      const C = S0.C, nx = Math.ceil((maxX - minX) / C), ny = Math.ceil((maxY - minY) / C), m = new Uint8Array(nx * ny);
      for (let iy = 0; iy < ny; iy++) for (let ix = 0; ix < nx; ix++) {
        const x = minX + (ix + .5) * C, y = minY + (iy + .5) * C;
        let v = has(S0, x, y) && !acima.some(S => has(S, x, y)) && !acimaF.some(b => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1 && inPoly(b.P, x, y));
        if (!v) for (const b of meus) if (x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1 && inPoly(b.P, x, y)) { v = true; break; }
        if (v) m[iy * nx + ix] = 1;
      }
      g.S = { C, nx, ny, minX, minY, in: i => !!m[i], closed: S0.closed };
    }
  };
})();
