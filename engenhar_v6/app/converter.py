"""Conversão DWG <-> DXF.

Usa o ODA File Converter (gratuito, https://www.opendesign.com/guestfiles/oda_file_converter)
ou, como alternativa, as ferramentas do LibreDWG (dwg2dxf / dxf2dwg).

O caminho do ODA pode ser informado pela variável de ambiente ODA_CONVERTER.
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


def status() -> dict:
    oda = _find_oda()
    if oda:
        return {"dwg": True, "ferramenta": "ODA File Converter", "caminho": oda}
    if shutil.which("dwg2dxf"):
        return {"dwg": True, "ferramenta": "LibreDWG", "caminho": shutil.which("dwg2dxf"),
                "grava_dwg": bool(shutil.which("dxf2dwg"))}
    return {"dwg": False, "ferramenta": None, "caminho": None}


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
    oda = _find_oda()
    if oda:
        return _run_oda(oda, src, out_dir, "DXF")
    tool = shutil.which("dwg2dxf")
    if tool:
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / (src.stem + ".dxf")
        r = subprocess.run([tool, "-y", "-o", str(dest), str(src)], capture_output=True, timeout=TIMEOUT)
        if dest.exists():
            return dest
        raise ConversionError("LibreDWG não conseguiu converter: " + r.stderr.decode(errors="ignore")[-300:])
    raise ConversionError(
        "Nenhum conversor de DWG instalado. Instale o ODA File Converter (gratuito) "
        "ou salve o arquivo como DXF no seu CAD.")


def dxf_to_dwg(src: Path, out_dir: Path) -> Path:
    oda = _find_oda()
    if oda:
        return _run_oda(oda, src, out_dir, "DWG")
    tool = shutil.which("dxf2dwg")
    if tool:
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / (src.stem + ".dwg")
        subprocess.run([tool, "-y", "-o", str(dest), str(src)], capture_output=True, timeout=TIMEOUT)
        if dest.exists():
            return dest
    raise ConversionError("Sem conversor para gravar DWG; as pranchas foram entregues em DXF.")
