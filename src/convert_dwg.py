from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


class ConversionError(RuntimeError):
    """Raised when DWG to DXF conversion cannot be completed."""


DEFAULT_CONVERTER_VERSION = "ACAD2018"


def find_converter_executable() -> str | None:
    env_override = os.environ.get("ODA_FILE_CONVERTER")
    if env_override:
        return env_override

    for candidate in ("ODAFileConverter", "odafileconverter", "TeighaFileConverter"):
        resolved = shutil.which(candidate)
        if resolved:
            return resolved

    return None


def convert_dwg_to_dxf(
    source_dwg: Path,
    output_dir: Path,
    *,
    converter_path: str | None = None,
    output_version: str = DEFAULT_CONVERTER_VERSION,
    audit: bool = True,
) -> Path:
    if source_dwg.suffix.lower() != ".dwg":
        raise ConversionError(f"Expected a DWG file, got: {source_dwg}")
    if not source_dwg.exists():
        raise ConversionError(f"DWG file not found: {source_dwg}")

    converter = converter_path or find_converter_executable()
    if not converter:
        raise ConversionError(
            "Could not find ODA File Converter. Set ODA_FILE_CONVERTER or install "
            "a converter binary such as ODAFileConverter."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    source_dir = source_dwg.parent.resolve()
    target_dir = output_dir.resolve()

    command = [
        converter,
        str(source_dir),
        str(target_dir),
        output_version,
        "DXF",
        "0",  # recurse into subdirectories
        "1" if audit else "0",
        source_dwg.name,
    ]

    try:
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        raise ConversionError(f"Failed to start converter: {exc}") from exc

    output_dxf = target_dir / source_dwg.with_suffix(".dxf").name
    if result.returncode != 0:
        raise ConversionError(
            "DWG to DXF conversion failed.\n"
            f"Command: {' '.join(command)}\n"
            f"Exit code: {result.returncode}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )
    if not output_dxf.exists():
        raise ConversionError(
            "Converter command completed but the expected DXF was not created.\n"
            f"Expected output: {output_dxf}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )

    return output_dxf
