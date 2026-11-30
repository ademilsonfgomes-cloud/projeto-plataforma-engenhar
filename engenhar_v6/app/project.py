"""Projeto de trabalho: arquivos recebidos, análise, ordem e geração da entrega."""
from __future__ import annotations

import csv
import io
import json
import shutil
import threading
import time
import uuid
import zipfile
from datetime import date
from pathlib import Path

import pymupdf

from . import cargas, classifier, config, converter, ordering, sheets

DEFAULT_PROJECT = {
    "empresa": "ENGENHAR", "cliente": "", "obra": "", "endereco": "",
    "rt": "Ademilson F. Gomes", "crea": "", "data": date.today().strftime("%d/%m/%Y"),
    "revisao": "R00", "desenho": "",
    "formato": "auto", "formato_max": "A0", "escala_preferida": 50,
    "pdf_cor": "preto", "espessuras": "penas", "penas": {str(k): v for k, v in sheets.DEFAULT_PENS.items()},
    "notas": "", "notas_todas": True, "prefixo": "EST",
    "regras": dict(config.DEFAULT_RULES),
    "saidas": {"pdf_unico": True, "pdf_separados": True, "dxf": True, "dwg": True, "lista": True},
}

EDITABLE = {"tipo", "nivel", "titulo", "modo", "escala", "formato", "unidade_mm", "incluir"}


class Project:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.lock = threading.RLock()
        for d in ("originais", "dxf", "miniaturas", "saida", "modelos", "cargas"):
            (self.root / d).mkdir(parents=True, exist_ok=True)
        self.file = self.root / "projeto.json"
        self.data = {"projeto": dict(DEFAULT_PROJECT), "itens": [], "ordem_manual": False}
        if self.file.exists():
            try:
                saved = json.loads(self.file.read_text("utf-8"))
                self.data.update(saved)
                self.data["projeto"] = {**DEFAULT_PROJECT, **saved.get("projeto", {})}
            except Exception:
                pass

    # ------------------------------------------------------------------
    def save(self):
        with self.lock:
            tmp = self.file.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=1), "utf-8")
            tmp.replace(self.file)

    @property
    def items(self) -> list[dict]:
        return self.data["itens"]

    def state(self) -> dict:
        with self.lock:
            items = self.items
            inc = [i for i in items if i.get("incluir", True)]
            names = dict(zip((i["id"] for i in inc),
                             ordering.file_names(inc, self.data["projeto"].get("prefixo", "EST"))))
            out = []
            for it in items:
                d = {k: v for k, v in it.items() if k not in ("dxf",)}
                d["nome_saida"] = names.get(it["id"], "— fora da entrega —")
                d["titulo_final"] = ordering.title_for(it)
                d["tipo_nome"] = config.TYPES[it["tipo"]]["nome"]
                out.append(d)
            return {
                "projeto": self.data["projeto"], "itens": out,
                "conferencia": ordering.checks([i for i in items if i.get("incluir", True)]),
                "conversor": converter.status(),
                "tipos": [{"id": k, "nome": v["nome"]} for k, v in config.TYPES.items()],
                "niveis": [{"rank": r, "nome": n, "codigo": c} for r, n, c in config.LEVEL_CHOICES],
                "ordem_manual": self.data.get("ordem_manual", False),
                "campos_carimbo": config.STAMP_FIELDS,
                "cargas": self.data.get("cargas"),
            }

    # ------------------------------------------------------------------
    def add_file(self, filename: str, content: bytes) -> list[dict]:
        safe = Path(filename).name.replace("\\", "_")
        fid = uuid.uuid4().hex[:10]
        orig = self.root / "originais" / f"{fid}_{safe}"
        orig.write_bytes(content)
        ext = orig.suffix.lower()
        if ext == ".dwg":
            dxf = converter.dwg_to_dxf(orig, self.root / "dxf" / fid)
        elif ext == ".dxf":
            dxf = orig
        else:
            raise ValueError("Formato não suportado (use DWG ou DXF).")
        res = classifier.analyze(dxf, safe)
        new = []
        for r in res["pranchas"]:
            it = {"id": uuid.uuid4().hex[:10], "arquivo": safe, "original": str(orig), "dxf": str(dxf),
                  "incluir": True, "auto": {"tipo": r["tipo"], "nivel": r["nivel"]}, **r}
            new.append(it)
        with self.lock:
            self.items.extend(new)
            if not self.data.get("ordem_manual"):
                self._auto_order()
            self.save()
        return new

    # ------------------------------------------------------------------
    # Planta de cargas -> tabela + locação
    def process_cargas(self, filename: str, content: bytes) -> dict:
        safe = Path(filename).name.replace("\\", "_")
        cid = uuid.uuid4().hex[:8]
        pasta = self.root / "cargas" / cid
        pasta.mkdir(parents=True)
        orig = pasta / safe
        orig.write_bytes(content)
        if orig.suffix.lower() == ".dwg":
            dxf = converter.dwg_to_dxf(orig, pasta)
        elif orig.suffix.lower() == ".dxf":
            dxf = orig
        else:
            raise ValueError("Envie a planta de cargas em DWG ou DXF.")
        data = cargas.parse(dxf)
        res = {"id": cid, "arquivo": safe, "dxf_origem": str(dxf), "pasta": str(pasta.relative_to(self.root))}
        res.update(self._cargas_saidas(data, pasta, safe, float(self.data["projeto"].get("ref_min", 1.0))))
        with self.lock:
            self.data["cargas"] = res
            self.save()
        return res

    def fundacoes_efetivas(self, data: dict | None = None) -> dict:
        """Fundação de cada pilar: a digitada ou, se não houver, o tipo padrão da obra."""
        salvas = self.data.get("fundacoes", {})
        padrao = self.data["projeto"].get("fundacao_padrao") or ""
        nomes = [p_["nome"] for p_ in data["pilares"]] if data else list(salvas)
        out = {}
        for n in nomes:
            f = salvas.get(n)
            if f and f.get("tipo"):
                out[n] = f
            elif padrao:
                out[n] = {"tipo": padrao}
        return out

    def _cargas_saidas(self, data: dict, pasta: Path, safe: str, gap: float) -> dict:
        proj = self.data["projeto"]
        base = Path(safe).stem
        fund = self.fundacoes_efetivas(data)
        loc = pasta / f"LOCACAO_{base}.dxf"
        linhas = cargas.locacao_dxf(data, loc, escala=100, min_gap=gap, fund=fund)
        info = {**proj, "arquivo": safe}
        xlsx = pasta / f"QUADRO_DE_CARGAS_{base}.xlsx"
        pdf = pasta / f"QUADRO_DE_CARGAS_{base}.pdf"
        cargas.to_xlsx(data, xlsx, info=info, fund=fund)
        cargas.to_pdf(data, pdf, info=info, fund=fund)
        self._atualiza_prancha_locacao(loc)
        return {
            "unidade_forca": data["unidade_forca"], "hipoteses": data["hipoteses"],
            "unidade_desenho": data["unidade_desenho"], "problemas": data["problemas"], "ref_min": gap,
            "linhas": linhas, "pilares": cargas.rows_totais(data, fund),
            "fundacoes": self.data.get("fundacoes", {}), "fundacao_padrao": proj.get("fundacao_padrao") or "",
            "fund_tipos": cargas.FUND_TIPOS, "fund_campos": cargas.FUND_CAMPOS, "estaca_tipos": cargas.ESTACA_TIPOS,
            "espacamento_estacas": cargas.ESPACAMENTO_ESTACAS,
            "total_axial": round(sum(p_["total"]["Axial"] for p_ in data["pilares"]), 2),
            "xlsx": str(xlsx.relative_to(self.root)), "pdf": str(pdf.relative_to(self.root)),
            "dxf": str(loc.relative_to(self.root)),
        }

    def _atualiza_prancha_locacao(self, loc: Path):
        """Se a locação já está na lista de pranchas, troca o desenho pelo atualizado."""
        for it in self.items:
            if it.get("arquivo") == loc.name and Path(it["dxf"]).exists():
                Path(it["dxf"]).write_bytes(loc.read_bytes())
                r = classifier.analyze(Path(it["dxf"]), it["arquivo"])["pranchas"][0]
                it["extensao"] = r["extensao"]
                (self.root / "miniaturas" / f"{it['id']}.png").unlink(missing_ok=True)

    def refazer_cargas(self, gap: float | None = None, **_) -> dict:
        c = self.data.get("cargas")
        if not c:
            raise ValueError("Nenhuma planta de cargas processada.")
        with self.lock:
            if gap is not None:
                self.data["projeto"]["ref_min"] = float(gap)
            data = cargas.parse(Path(c["dxf_origem"]))
            c.update(self._cargas_saidas(data, self.root / c["pasta"], c["arquivo"],
                                         float(self.data["projeto"].get("ref_min", 1.0))))
            self.data["cargas"] = c
            self.save()
        return c

    def salvar_fundacao(self, pilares: list[str], dados: dict | None):
        """Grava as dimensões da fundação nos pilares indicados (dados=None apaga)."""
        tipos = {t for t, _ in cargas.FUND_TIPOS}
        with self.lock:
            fs = self.data.setdefault("fundacoes", {})
            for n in pilares:
                if not dados or not dados.get("tipo"):
                    fs.pop(n, None)
                    continue
                t = dados["tipo"]
                if t not in tipos:
                    raise ValueError("Tipo de fundação inválido.")
                campos = {k for k, _ in cargas.FUND_CAMPOS[t]}
                fs[n] = {"tipo": t, **{k: str(v).strip() for k, v in dados.items() if k in campos and str(v or "").strip()}}
        return self.refazer_cargas()

    def fundacao_padrao(self, tipo: str):
        with self.lock:
            self.data["projeto"]["fundacao_padrao"] = tipo if tipo in {t for t, _ in cargas.FUND_TIPOS} else ""
        return self.refazer_cargas()

    def add_locacao(self) -> list[dict]:
        c = self.data.get("cargas")
        if not c:
            raise ValueError("Nenhuma planta de cargas processada.")
        path = self.root / c["dxf"]
        if any(it.get("arquivo") == path.name for it in self.items):
            raise ValueError("A locação já está na lista de pranchas (ela é atualizada sozinha).")
        new = self.add_file(path.name, path.read_bytes())
        for it in new:
            self.update_item(it["id"], {"tipo": "LOCACAO", "escala": 100,
                                        "titulo": "LOCAÇÃO DOS PILARES E CARGAS NA FUNDAÇÃO"})
        return new

    def _auto_order(self):
        self.data["itens"] = ordering.auto_order(self.items, self.data["projeto"].get("regras", {}))

    def auto_order(self):
        with self.lock:
            self._auto_order()
            self.data["ordem_manual"] = False
            self.save()

    def update_item(self, iid: str, changes: dict):
        with self.lock:
            it = next(i for i in self.items if i["id"] == iid)
            for k, v in changes.items():
                if k in EDITABLE:
                    it[k] = v
            if "tipo" in changes or "nivel" in changes:
                it["confianca"] = 1.0
                it["manual"] = True
                if not self.data.get("ordem_manual"):
                    self._auto_order()
            self.save()

    def move(self, iid: str, new_index: int):
        with self.lock:
            idx = next(n for n, i in enumerate(self.items) if i["id"] == iid)
            it = self.items.pop(idx)
            self.items.insert(max(0, min(new_index, len(self.items))), it)
            self.data["ordem_manual"] = True
            self.save()

    def remove(self, iid: str):
        with self.lock:
            self.data["itens"] = [i for i in self.items if i["id"] != iid]
            self.save()

    def clear(self):
        with self.lock:
            self.data["itens"] = []
            self.data["ordem_manual"] = False
            for d in ("originais", "dxf", "miniaturas"):
                shutil.rmtree(self.root / d, ignore_errors=True)
                (self.root / d).mkdir()
            self.save()

    def update_project(self, changes: dict):
        with self.lock:
            p = self.data["projeto"]
            for k, v in changes.items():
                if not k.startswith("_"):
                    p[k] = v
            if "regras" in changes and not self.data.get("ordem_manual"):
                self._auto_order()
            self.save()

    def set_template(self, filename: str, content: bytes):
        safe = Path(filename).name
        dest = self.root / "modelos" / safe
        dest.write_bytes(content)
        if dest.suffix.lower() == ".dwg":
            dest = converter.dwg_to_dxf(dest, self.root / "modelos")
        if dest.suffix.lower() == ".ctb":
            self.data["projeto"]["_ctb_path"] = str(dest)
            self.data["projeto"]["_ctb_nome"] = safe
            self.save()
            return {"ctb": safe}
        info = sheets.template_info(dest)
        p = self.data["projeto"]
        p["_template_path"], p["_template_size"], p["_template_nome"] = str(dest), info["tamanho"], safe
        p["_template_campos"] = info["campos"]
        self.save()
        return info

    def clear_template(self, kind: str):
        with self.lock:
            p = self.data["projeto"]
            keys = ("_ctb_path", "_ctb_nome") if kind == "ctb" else ("_template_path", "_template_size", "_template_nome", "_template_campos")
            for k in keys:
                p.pop(k, None)
            self.save()

    def thumbnail(self, iid: str) -> Path:
        it = next(i for i in self.items if i["id"] == iid)
        out = self.root / "miniaturas" / f"{iid}.png"
        if not out.exists():
            sheets.thumbnail(Path(it["dxf"]), it.get("layout", "Model"), out)
        return out

    # ------------------------------------------------------------------
    def generate(self, progress=None) -> dict:
        with self.lock:
            items = [dict(i) for i in self.items if i.get("incluir", True)]
            proj = dict(self.data["projeto"])
        if not items:
            raise ValueError("Nenhuma prancha para gerar.")
        stamp = time.strftime("%Y%m%d_%H%M%S")
        out = self.root / "saida" / stamp
        (out / "PDF").mkdir(parents=True)
        (out / "DXF").mkdir()
        saidas = proj.get("saidas", {})
        names = ordering.file_names(items, proj.get("prefixo", "EST"))
        total = len(items)
        conv = converter.status()
        merged = pymupdf.open()
        results, avisos = [], []
        for n, (it, name) in enumerate(zip(items, names), 1):
            if progress:
                progress(n, total, name)
            fields = {k: proj.get(k, "") for k, _ in config.STAMP_FIELDS}
            fields.update(titulo=ordering.title_for(it), pavimento=(it.get("nivel") or {}).get("nome", ""),
                          folha=f"{n:02d}/{total:02d}", arquivo=name)
            r = {"n": n, "nome": name, "titulo": fields["titulo"], "arquivo_origem": it["arquivo"],
                 "pavimento": fields["pavimento"]}
            try:
                info = sheets.build_sheet(it, proj, fields, out / "DXF" / f"{name}.dxf")
                pdf = sheets.render_pdf(Path(info["dxf"]), info["layout"], info["w"], info["h"], proj)
                (out / "PDF" / f"{name}.pdf").write_bytes(pdf)
                merged.insert_pdf(pymupdf.open("pdf", pdf))
                r.update(formato=info["formato"], escala=info["escala_txt"], modo=info["modo"])
                if info.get("aviso"):
                    avisos.append(f"{name}: {info['aviso']}")
                if saidas.get("dwg", True) and conv.get("grava_dwg"):
                    try:
                        (out / "DWG").mkdir(exist_ok=True)
                        converter.dxf_to_dwg(Path(info["dxf"]), out / "DWG")
                    except converter.ConversionError as e:
                        avisos.append(f"{name}: {e}")
                prev = out / "previa" / f"{name}.png"
                prev.parent.mkdir(exist_ok=True)
                pg = pymupdf.open("pdf", pdf)[0]
                pg.get_pixmap(dpi=40).save(str(prev))
                r["previa"] = str(prev.relative_to(self.root))
                r["pdf"] = str((out / "PDF" / f"{name}.pdf").relative_to(self.root))
            except Exception as e:  # uma prancha com problema não derruba a entrega
                r["erro"] = f"{type(e).__name__}: {e}"
                avisos.append(f"{name}: falhou ({r['erro']})")
            results.append(r)
        if saidas.get("dwg", True) and not conv.get("grava_dwg"):
            avisos.append("DWG não gerado: para gravar DWG instale o ODA File Converter (gratuito). "
                          "As pranchas estão em DXF, que abre em qualquer CAD.")

        ok = [r for r in results if "erro" not in r]
        lista_pdf = self._list_pdf(proj, ok)
        if saidas.get("lista", True):
            (out / "00_LISTA_DE_PRANCHAS.pdf").write_bytes(lista_pdf)
            buf = io.StringIO()
            w = csv.writer(buf, delimiter=";")
            w.writerow(["Folha", "Arquivo", "Título", "Pavimento", "Formato", "Escala", "Revisão", "Origem"])
            for r in ok:
                w.writerow([f"{r['n']:02d}", r["nome"], r["titulo"], r["pavimento"], r.get("formato"), r.get("escala"),
                            proj.get("revisao"), r["arquivo_origem"]])
            (out / "00_LISTA_DE_PRANCHAS.csv").write_text(buf.getvalue(), "utf-8-sig")
        obra = "".join(c if c.isalnum() else "_" for c in (proj.get("obra") or "PROJETO")).strip("_")[:40] or "PROJETO"
        if saidas.get("pdf_unico", True) and merged.page_count:
            if saidas.get("lista", True):
                merged.insert_pdf(pymupdf.open("pdf", lista_pdf), start_at=0)
            merged.save(str(out / f"{obra}_ESTRUTURAL_{proj.get('revisao', 'R00')}.pdf"))
        if not saidas.get("pdf_separados", True):
            shutil.rmtree(out / "PDF")
        if not saidas.get("dxf", True) and (out / "DWG").exists():
            shutil.rmtree(out / "DXF")
        zpath = out.parent / f"{obra}_{stamp}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(out.rglob("*")):
                if f.is_file() and "previa" not in f.parts:
                    z.write(f, f.relative_to(out))
        return {"pasta": str(out), "zip": str(zpath.relative_to(self.root)), "pranchas": results, "avisos": avisos,
                "conferencia": ordering.checks(items)}

    def _list_pdf(self, proj: dict, rows: list[dict]) -> bytes:
        doc = pymupdf.open()
        W, H = 595, 842  # A4 em pontos
        page = doc.new_page(width=W, height=H)
        y = 60

        def t(x, yy, s, size=9, bold=False):
            page.insert_text((x, yy), str(s or ""), fontsize=size, fontname="hebo" if bold else "helv")

        t(40, y, "LISTA DE PRANCHAS - PROJETO ESTRUTURAL", 14, True)
        y += 20
        t(40, y, f"Obra: {proj.get('obra', '')}    Cliente: {proj.get('cliente', '')}")
        y += 13
        t(40, y, f"Resp. técnico: {proj.get('rt', '')} {proj.get('crea', '')}    Revisão: {proj.get('revisao', '')}    Data: {proj.get('data', '')}")
        y += 24
        cols = [(40, "Folha"), (80, "Arquivo"), (235, "Título"), (450, "Formato"), (500, "Escala")]
        for x, c in cols:
            t(x, y, c, 9, True)
        page.draw_line((40, y + 4), (W - 40, y + 4))
        y += 16
        for r in rows:
            if y > H - 50:
                page = doc.new_page(width=W, height=H)
                y = 60
            vals = [f"{r['n']:02d}", r["nome"][:30], r["titulo"][:42], r.get("formato", ""), r.get("escala", "")]
            for (x, _), v in zip(cols, vals):
                t(x, y, v, 8)
            y += 13
        return doc.tobytes()
