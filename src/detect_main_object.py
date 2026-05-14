from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path


class DetectionError(RuntimeError):
    """Raised when DXF loading or object detection fails."""


@dataclass
class BoundingBox:
    min_x: float
    min_y: float
    max_x: float
    max_y: float


@dataclass
class CandidateObject:
    entity_type: str
    handle: str
    layer: str
    points: list[tuple[float, float]]
    area: float
    bbox: BoundingBox

    def to_dict(self) -> dict:
        payload = asdict(self)
        payload["bbox"] = asdict(self.bbox)
        return payload


def _require_ezdxf():
    try:
        import ezdxf
    except ImportError as exc:
        raise DetectionError(
            "The 'ezdxf' package is required for DXF inspection. Install it with "
            "'pip install -r requirements.txt'."
        ) from exc

    return ezdxf


def _polygon_area(points: list[tuple[float, float]]) -> float:
    area = 0.0
    for index, (x1, y1) in enumerate(points):
        x2, y2 = points[(index + 1) % len(points)]
        area += (x1 * y2) - (x2 * y1)
    return abs(area) / 2.0


def _make_bbox(points: list[tuple[float, float]]) -> BoundingBox:
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    return BoundingBox(min(xs), min(ys), max(xs), max(ys))


def _lwpolyline_points(entity) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y, *_ in entity.get_points("xy")]


def _polyline_points(entity) -> list[tuple[float, float]]:
    return [(float(vertex.dxf.location.x), float(vertex.dxf.location.y)) for vertex in entity.vertices]


def _collect_closed_polylines(modelspace) -> list[CandidateObject]:
    candidates: list[CandidateObject] = []

    for entity in modelspace.query("LWPOLYLINE"):
        if not entity.closed:
            continue
        points = _lwpolyline_points(entity)
        if len(points) < 3:
            continue
        candidates.append(
            CandidateObject(
                entity_type=entity.dxftype(),
                handle=entity.dxf.handle,
                layer=entity.dxf.layer,
                points=points,
                area=_polygon_area(points),
                bbox=_make_bbox(points),
            )
        )

    for entity in modelspace.query("POLYLINE"):
        if not entity.is_2d_polyline or not entity.is_closed:
            continue
        points = _polyline_points(entity)
        if len(points) < 3:
            continue
        candidates.append(
            CandidateObject(
                entity_type=entity.dxftype(),
                handle=entity.dxf.handle,
                layer=entity.dxf.layer,
                points=points,
                area=_polygon_area(points),
                bbox=_make_bbox(points),
            )
        )

    return candidates


def detect_main_object(dxf_path: Path) -> tuple[CandidateObject, list[CandidateObject]]:
    if dxf_path.suffix.lower() != ".dxf":
        raise DetectionError(f"Expected a DXF file, got: {dxf_path}")
    if not dxf_path.exists():
        raise DetectionError(f"DXF file not found: {dxf_path}")

    ezdxf = _require_ezdxf()

    try:
        document = ezdxf.readfile(dxf_path)
    except Exception as exc:  # pragma: no cover - depends on third-party parser details
        raise DetectionError(f"Failed to load DXF '{dxf_path}': {exc}") from exc

    modelspace = document.modelspace()
    candidates = _collect_closed_polylines(modelspace)
    if not candidates:
        raise DetectionError(
            "No closed LWPOLYLINE or 2D POLYLINE entities were found. "
            "The detection rule may need to be expanded for this drawing."
        )

    main_object = max(candidates, key=lambda candidate: candidate.area)
    return main_object, candidates
