"""Conversão DWG <-> DXF.

Leitura de DWG (DWG -> DXF):
  1. LibreDWG embutido em tools/libredwg (o iniciar.bat baixa sozinho no Windows), ou no PATH;
  2. ODA File Converter, se instalado.
Gravação de DWG (DXF -> DWG): só pelo ODA File Converter (gratuito,
https://www.opendesign.com/guestfiles/oda_file_converter). A gravação do LibreDWG ainda é
experimental e falha em desenhos reais, por isso não é usada.

Caminhos podem ser informados pelas variáveis ODA_CONVERTER e LIBREDWG_DIR.
"""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

TIMEOUT = 180


def _find_oda() -> str | None:
    env = os.environ.get("ODA_CONVERTER")
    if env and Path(env).is_file():
        return env
    for name in ("ODAFileConverter", "ODAFileConverter.exe"):
        p = shutil.which(name)
        if p:
            return p
    patterns = [
        r"C:\Program Files\ODA\ODAFileConverter*\ODAFileConverter.exe",
        r"C:\Program Files (x86)\ODA\ODAFileConverter*\ODAFileConverter.exe",
        "/usr/bin/ODAFileConverter",
        "/opt/ODAFileConverter*/ODAFileConverter",
        "/Applications/ODAFileConverter.app/Contents/MacOS/ODAFileConverter",
    ]
    for pat in patterns:
        found = sorted(glob.glob(pat))
        if found:
            return found[-1]  # versão mais nova
    return None


BASE = Path(__file__).resolve().parent.parent


def _find_libredwg() -> str | None:
    dirs = [os.environ.get("LIBREDWG_DIR", ""), str(BASE / "tools" / "libredwg"),
            str(BASE / "tools" / "libredwg" / "bin")]
    for d in dirs:
        if not d:
            continue
        for name in ("dwg2dxf.exe", "dwg2dxf"):
            p = Path(d) / name
            if p.is_file():
                return str(p)
    return shutil.which("dwg2dxf")


def _libredwg_env(tool: str) -> dict:
    env = dict(os.environ)
    d = Path(tool).parent
    for lib in (d, d.parent / "lib"):
        if lib.is_dir():
            env["LD_LIBRARY_PATH"] = str(lib) + os.pathsep + env.get("LD_LIBRARY_PATH", "")
            env["PATH"] = str(d) + os.pathsep + env.get("PATH", "")
    return env


def status() -> dict:
    oda, lib = _find_oda(), _find_libredwg()
    leitor = "LibreDWG" if lib else ("ODA File Converter" if oda else None)
    return {"dwg": bool(lib or oda), "ferramenta": leitor, "caminho": lib or oda,
            "grava_dwg": bool(oda), "oda": oda}


class ConversionError(RuntimeError):
    pass


def _run_oda(oda: str, src: Path, out_dir: Path, out_type: str, version: str = "ACAD2018") -> Path:
    with tempfile.TemporaryDirectory() as tin, tempfile.TemporaryDirectory() as tout:
        shutil.copy2(src, Path(tin) / src.name)
        # ODAFileConverter <entrada> <saida> <versao> <tipo> <recursivo> <auditar> [filtro]
        cmd = [oda, tin, tout, version, out_type, "0", "1", "*" + src.suffix.upper()]
        try:
            subprocess.run(cmd, capture_output=True, timeout=TIMEOUT, check=False)
        except subprocess.TimeoutExpired as e:
            raise ConversionError("O conversor demorou demais.") from e
        results = list(Path(tout).glob("*." + out_type.lower())) + list(Path(tout).glob("*." + out_type.upper()))
        if not results:
            raise ConversionError("O ODA File Converter não gerou o arquivo. Verifique se o DWG abre no CAD.")
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / (src.stem + "." + out_type.lower())
        shutil.move(str(results[0]), dest)
        return dest


def dwg_to_dxf(src: Path, out_dir: Path) -> Path:
    errors = []
    lib = _find_libredwg()
    if lib:
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / (src.stem + ".dxf")
        try:
            r = subprocess.run([lib, "-y", "-o", str(dest), str(src)], capture_output=True,
                               timeout=TIMEOUT, env=_libredwg_env(lib))
            if dest.exists() and dest.stat().st_size > 0:
                return dest
            errors.append("LibreDWG: " + r.stderr.decode(errors="ignore")[-300:])
        except subprocess.TimeoutExpired:
            errors.append("LibreDWG demorou demais.")
    oda = _find_oda()
    if oda:
        return _run_oda(oda, src, out_dir, "DXF")
    if errors:
        raise ConversionError("Não foi possível ler o DWG. " + " ".join(errors))
    raise ConversionError(
        "Leitor de DWG não encontrado. Abra o programa pelo iniciar.bat (ele baixa o leitor) "
        "ou salve o arquivo como DXF no seu CAD.")


def dxf_to_dwg(src: Path, out_dir: Path) -> Path:
    oda = _find_oda()
    if oda:
        return _run_oda(oda, src, out_dir, "DWG")
    raise ConversionError("Para gravar DWG instale o ODA File Converter (gratuito). "
                          "As pranchas foram entregues em DXF, que abre e salva como DWG em qualquer CAD.")
