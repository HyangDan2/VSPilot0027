from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parent))
    from convert_dwg import ConversionError, convert_dwg_to_dxf
    from detect_main_object import DetectionError, detect_main_object
    from view_result import RenderError, render_detection_preview
else:
    from .convert_dwg import ConversionError, convert_dwg_to_dxf
    from .detect_main_object import DetectionError, detect_main_object
    from .view_result import RenderError, render_detection_preview


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert DWG to DXF, detect the main object, and render a preview."
    )
    parser.add_argument(
        "input_file",
        type=Path,
        help="Path to the DWG file to process. A DXF file is also accepted for debugging.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory where converted files and reports will be saved.",
    )
    parser.add_argument(
        "--converter",
        type=str,
        default=None,
        help="Optional explicit path to ODA File Converter.",
    )
    return parser.parse_args()


def _resolve_dxf(input_file: Path, output_dir: Path, converter: str | None) -> Path:
    if input_file.suffix.lower() == ".dxf":
        return input_file
    return convert_dwg_to_dxf(
        input_file,
        output_dir / "converted",
        converter_path=converter,
    )


def _write_detection_report(
    input_file: Path,
    dxf_path: Path,
    main_object,
    candidate_count: int,
    output_dir: Path,
) -> Path:
    reports_dir = output_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"{dxf_path.stem}_main_object.json"

    payload = {
        "input_file": str(input_file.resolve()),
        "dxf_file": str(dxf_path.resolve()),
        "detection_rule": "largest_closed_polyline",
        "candidate_count": candidate_count,
        "main_object": main_object.to_dict(),
    }
    report_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return report_path


def main() -> int:
    args = parse_args()
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        dxf_path = _resolve_dxf(args.input_file, output_dir, args.converter)
        main_object, candidates = detect_main_object(dxf_path)
        preview_path = render_detection_preview(
            candidates,
            main_object,
            output_dir / "previews" / f"{dxf_path.stem}_detection.png",
        )
        report_path = _write_detection_report(
            args.input_file,
            dxf_path,
            main_object,
            len(candidates),
            output_dir,
        )
    except (ConversionError, DetectionError, RenderError) as exc:
        print(f"Error: {exc}")
        return 1

    print(f"DXF file: {dxf_path}")
    print(f"Detected main object handle: {main_object.handle}")
    print(f"Detected main object layer: {main_object.layer}")
    print(f"Detected main object area: {main_object.area:.3f}")
    print(f"Preview image: {preview_path}")
    print(f"Detection report: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
