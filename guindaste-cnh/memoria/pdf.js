const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage();
await p.goto('file://'+process.argv[2]); await p.waitForTimeout(500);
const H='<div style="font-family:Liberation Sans,Arial;font-size:8px;width:100%;margin:0 16mm;display:flex;justify-content:space-between;border-bottom:.5px solid #999;padding-bottom:2px"><b>ENGENHAR · Memória de cálculo</b><span>FUNDAÇÃO DO GUINDASTE DE COLUNA 1 t · CNH · OS 2026-5931</span></div>';
const F='<div style="font-family:Liberation Sans,Arial;font-size:8px;width:100%;margin:0 16mm;display:flex;justify-content:space-between"><span>Responsável técnico: Ademilson Figueiredo Gomes · CREA-MG 229.868/D · 13/12/2026</span><span>Página <span class="pageNumber"></span>/<span class="totalPages"></span></span></div>';
await p.pdf({path:process.argv[3],format:'A4',printBackground:true,displayHeaderFooter:true,headerTemplate:H,footerTemplate:F,margin:{top:'22mm',bottom:'18mm',left:'16mm',right:'16mm'}});
await b.close();})();
