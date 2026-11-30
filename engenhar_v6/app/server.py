"""Servidor local do Engenhar CAD AI V6.

Roda só no seu computador (127.0.0.1). Abra pelo iniciar.bat (Windows) ou iniciar.sh.
"""
from __future__ import annotations

import json
import mimetypes
import os
import subprocess
import sys
import threading
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from .project import Project

BASE = Path(__file__).resolve().parent.parent
WEB = BASE / "web"
WORK = Path(os.environ.get("ENGENHAR_TRABALHO", BASE / "trabalho"))
PORT = int(os.environ.get("ENGENHAR_PORTA", "8765"))

project = Project(WORK)
job = {"rodando": False, "atual": 0, "total": 0, "nome": "", "resultado": None, "erro": None}


def _generate():
    def prog(n, total, nome):
        job.update(atual=n, total=total, nome=nome)
    try:
        job["resultado"] = project.generate(prog)
    except Exception as e:
        traceback.print_exc()
        job["erro"] = str(e)
    finally:
        job["rodando"] = False


class Handler(BaseHTTPRequestHandler):
    server_version = "EngenharV6"

    def log_message(self, fmt, *args):  # silencioso
        pass

    # ---------------------------------------------------------------- util
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> bytes:
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def _json(self) -> dict:
        b = self._body()
        return json.loads(b.decode("utf-8")) if b else {}

    def _file(self, path: Path, download=False):
        if not path.is_file():
            return self._send(404, {"erro": "Arquivo não encontrado."})
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{path.name}"')
        self.end_headers()
        self.wfile.write(data)

    def _safe(self, rel: str) -> Path | None:
        p = (WORK / unquote(rel)).resolve()
        return p if str(p).startswith(str(WORK.resolve())) else None

    # ---------------------------------------------------------------- rotas
    def do_GET(self):
        u = urlparse(self.path)
        parts = [p for p in u.path.split("/") if p]
        try:
            if not parts:
                return self._file(WEB / "index.html")
            if parts == ["api", "estado"]:
                return self._send(200, project.state())
            if parts[:2] == ["api", "miniatura"]:
                return self._file(project.thumbnail(parts[2]))
            if parts == ["api", "gerar"]:
                return self._send(200, job)
            if parts[0] == "arquivos":
                p = self._safe("/".join(parts[1:]))
                return self._file(p, download=p is not None and p.suffix.lower() in (".zip", ".dxf", ".dwg", ".csv")) if p else self._send(403, {})
            return self._send(404, {"erro": "não encontrado"})
        except StopIteration:
            return self._send(404, {"erro": "Item não encontrado."})
        except Exception as e:
            traceback.print_exc()
            return self._send(500, {"erro": str(e)})

    def do_POST(self):
        parts = [p for p in urlparse(self.path).path.split("/") if p]
        try:
            if parts == ["api", "arquivo"]:
                nome = unquote(self.headers.get("X-Nome", "arquivo.dxf"))
                novos = project.add_file(nome, self._body())
                return self._send(200, {"novos": [n["id"] for n in novos], "estado": project.state()})
            if parts == ["api", "cargas"]:
                nome = unquote(self.headers.get("X-Nome", "cargas.dwg"))
                project.process_cargas(nome, self._body())
                return self._send(200, project.state())
            if parts == ["api", "cargas", "refazer"]:
                project.refazer_cargas(self._json().get("ref_min"))
            elif parts == ["api", "fundacao"]:
                j = self._json()
                project.salvar_fundacao(list(j.get("pilares") or []), j.get("dados"))
            elif parts == ["api", "fundacao", "padrao"]:
                project.fundacao_padrao(self._json().get("tipo") or "")
            elif parts == ["api", "cargas", "locacao"]:
                project.add_locacao()
            elif parts[:2] == ["api", "item"]:
                project.update_item(parts[2], self._json())
            elif parts[:2] == ["api", "mover"]:
                project.move(parts[2], int(self._json()["pos"]))
            elif parts == ["api", "ordenar"]:
                project.auto_order()
            elif parts == ["api", "limpar"]:
                project.clear()
            elif parts == ["api", "projeto"]:
                project.update_project(self._json())
            elif parts == ["api", "modelo"]:
                nome = unquote(self.headers.get("X-Nome", "carimbo.dxf"))
                info = project.set_template(nome, self._body())
                return self._send(200, {"info": info, "estado": project.state()})
            elif parts == ["api", "gerar"]:
                if job["rodando"]:
                    return self._send(409, {"erro": "Já está gerando."})
                job.update(rodando=True, atual=0, total=0, nome="", resultado=None, erro=None)
                threading.Thread(target=_generate, daemon=True).start()
                return self._send(200, job)
            elif parts == ["api", "abrir-pasta"]:
                pasta = self._json().get("pasta") or str(WORK / "saida")
                if sys.platform.startswith("win"):
                    os.startfile(pasta)  # type: ignore[attr-defined]
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", pasta])
                else:
                    subprocess.Popen(["xdg-open", pasta])
            else:
                return self._send(404, {"erro": "não encontrado"})
            return self._send(200, project.state())
        except StopIteration:
            return self._send(404, {"erro": "Item não encontrado."})
        except Exception as e:
            traceback.print_exc()
            return self._send(400, {"erro": str(e)})

    def do_DELETE(self):
        parts = [p for p in urlparse(self.path).path.split("/") if p]
        try:
            if parts[:2] == ["api", "item"]:
                project.remove(parts[2])
            elif parts[:2] == ["api", "modelo"]:
                project.clear_template(parts[2])
            else:
                return self._send(404, {})
            return self._send(200, project.state())
        except Exception as e:
            return self._send(400, {"erro": str(e)})


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print(f"Engenhar CAD AI V6 rodando em {url}")
    print(f"Pasta de trabalho: {WORK}")
    print("Para encerrar, feche esta janela (ou Ctrl+C).")
    if os.environ.get("ENGENHAR_SEM_NAVEGADOR") != "1":
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
