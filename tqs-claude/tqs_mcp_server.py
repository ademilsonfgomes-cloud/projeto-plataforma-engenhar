"""
Servidor MCP que conecta o TQS ao Claude (Claude Desktop ou Claude Code).

Roda no mesmo computador Windows onde o TQS esta instalado.
Usa a API Python oficial do TQS (pacote TQSPythonInterface, que vem em
C:\\TQSW\\EXEC\\PYTHON) e o SDK oficial do MCP (pip install "mcp[cli]<2").

Variaveis de ambiente (opcionais):
  TQS_ROOT    pasta dos projetos (padrao C:\\TQS)
  TQSW        pasta dos programas TQS (padrao C:\\TQSW)
  TQS_PYTHON  python.exe que tem o pacote do TQS (padrao: o mesmo deste servidor)
  TQS_TIMEOUT tempo maximo, em segundos, de cada script (padrao 600)
"""
import fnmatch
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from mcp.server.fastmcp import FastMCP

TQS_ROOT = Path(os.environ.get("TQS_ROOT", r"C:\TQS"))
TQSW = Path(os.environ.get("TQSW", r"C:\TQSW"))
TQS_EXEC = TQSW / "EXEC"
TQS_PY_DIR = TQS_EXEC / "PYTHON"
PYTHON = os.environ.get("TQS_PYTHON", sys.executable)
TIMEOUT = int(os.environ.get("TQS_TIMEOUT", "600"))
MAX_SAIDA = 60_000

mcp = FastMCP("tqs")

# Codigo colocado no inicio de todo script: deixa as DLLs do TQS visiveis.
PREAMBULO = f'''# -*- coding: utf-8 -*-
import os, sys
_exec = r"{TQS_EXEC}"
if os.path.isdir(_exec):
    os.environ["PATH"] = _exec + os.pathsep + os.environ.get("PATH", "")
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(_exec)
os.chdir(r"{TQS_ROOT}") if os.path.isdir(r"{TQS_ROOT}") else None
'''


def _dentro(base: Path, caminho: str) -> Path:
    """Resolve 'caminho' e garante que ele fica dentro de 'base'."""
    p = (base / caminho).resolve()
    if p != base.resolve() and base.resolve() not in p.parents:
        raise ValueError(f"Caminho fora de {base}: {caminho}")
    return p


def _cortar(texto: str) -> str:
    if len(texto) > MAX_SAIDA:
        return texto[:MAX_SAIDA] + f"\n... [saida cortada em {MAX_SAIDA} caracteres]"
    return texto


def _rodar(codigo: str) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False,
                                     encoding="utf-8") as f:
        f.write(PREAMBULO + "\n" + codigo)
        arquivo = f.name
    try:
        r = subprocess.run([PYTHON, arquivo], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=TIMEOUT,
                           cwd=str(TQS_ROOT) if TQS_ROOT.is_dir() else None)
        saida = f"[codigo de saida {r.returncode}]\n"
        if r.stdout:
            saida += "--- saida ---\n" + r.stdout
        if r.stderr:
            saida += "\n--- erros ---\n" + r.stderr
        return _cortar(saida)
    except subprocess.TimeoutExpired:
        return f"O script passou de {TIMEOUT} s e foi interrompido."
    finally:
        os.remove(arquivo)


@mcp.tool()
def testar_conexao() -> str:
    """Confere se o Python enxerga a API do TQS e mostra pastas e versao."""
    codigo = r'''
import importlib, importlib.metadata as md
try:
    print("TQSPythonInterface", md.version("TQSPythonInterface"))
except Exception as e:
    print("Versao do pacote nao encontrada:", e)
for m in ("TQSDwg", "TQSBuild", "TQSExec"):
    try:
        importlib.import_module("TQS." + m)
        print("OK   TQS." + m)
    except Exception as e:
        print("ERRO TQS." + m, "->", repr(e))
'''
    info = (f"Projetos: {TQS_ROOT} (existe: {TQS_ROOT.is_dir()})\n"
            f"Programas: {TQSW} (existe: {TQSW.is_dir()})\n"
            f"Python: {PYTHON}\n\n")
    return info + _rodar(codigo)


@mcp.tool()
def listar_edificios() -> str:
    """Lista as pastas de edificios (projetos) dentro da pasta de projetos do TQS."""
    if not TQS_ROOT.is_dir():
        return f"Pasta de projetos nao encontrada: {TQS_ROOT}"
    nomes = sorted(p.name for p in TQS_ROOT.iterdir() if p.is_dir())
    return "\n".join(nomes) or "(nenhuma pasta)"


@mcp.tool()
def listar_arquivos(edificio: str, subpasta: str = "", padrao: str = "*",
                    recursivo: bool = False) -> str:
    """Lista arquivos de um edificio. Ex.: padrao='*.DWG' ou '*.LST'.
    subpasta e relativa ao edificio (ex.: 'TIPO', 'ESPACIAL', 'GERAIS')."""
    base = _dentro(TQS_ROOT, os.path.join(edificio, subpasta))
    if not base.is_dir():
        return f"Pasta nao encontrada: {base}"
    itens = base.rglob("*") if recursivo else base.iterdir()
    linhas = []
    for p in sorted(itens):
        if fnmatch.fnmatch(p.name.upper(), padrao.upper()):
            rel = p.relative_to(base)
            linhas.append(f"{'[pasta] ' if p.is_dir() else ''}{rel}"
                          f"{'' if p.is_dir() else f'  ({p.stat().st_size} bytes)'}")
        if len(linhas) >= 2000:
            linhas.append("... (lista cortada em 2000 itens)")
            break
    return "\n".join(linhas) or "(nada encontrado)"


@mcp.tool()
def ler_arquivo_texto(caminho: str, max_caracteres: int = 40_000) -> str:
    """Le um arquivo de texto do TQS (.LST, .DAT, .TXT, .CSV...), relativo a
    pasta de projetos. Ex.: 'MEU PREDIO\\ESPACIAL\\RELGER.LST'."""
    p = _dentro(TQS_ROOT, caminho)
    if not p.is_file():
        return f"Arquivo nao encontrado: {p}"
    dados = p.read_bytes()
    for cod in ("utf-8", "cp1252", "latin-1"):
        try:
            texto = dados.decode(cod)
            break
        except UnicodeDecodeError:
            continue
    return texto[:max_caracteres] + ("\n... [cortado]" if len(texto) > max_caracteres else "")


@mcp.tool()
def listar_exemplos_tqs() -> str:
    """Lista o manual e os exemplos oficiais da API Python que vem com o TQS
    (pasta C:\\TQSW\\EXEC\\PYTHON). Consulte-os antes de escrever codigo."""
    if not TQS_PY_DIR.is_dir():
        return f"Pasta nao encontrada: {TQS_PY_DIR}"
    return "\n".join(sorted(p.name for p in TQS_PY_DIR.iterdir()))


@mcp.tool()
def ler_exemplo_tqs(nome: str) -> str:
    """Le um exemplo oficial (ex.: um arquivo TST*.PY) da pasta da API Python do TQS."""
    p = _dentro(TQS_PY_DIR, nome)
    if not p.is_file():
        return f"Arquivo nao encontrado: {p}"
    return _cortar(p.read_text(encoding="cp1252", errors="replace"))


@mcp.tool()
def executar_script_tqs(codigo: str, descricao: str) -> str:
    """Executa um script Python com a API do TQS disponivel (from TQS import ...).
    Use print() para devolver resultados. ATENCAO: o script pode alterar arquivos
    do projeto; descreva em 'descricao' o que ele faz e prefira trabalhar em copias."""
    return f"Script: {descricao}\n" + _rodar(codigo)


if __name__ == "__main__":
    mcp.run()
