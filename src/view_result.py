from __future__ import annotations

from pathlib import Path

if __package__ in (None, ""):
    from detect_main_object import CandidateObject
else:
    from .detect_main_object import CandidateObject


class RenderError(RuntimeError):
    """Raised when preview rendering cannot be completed."""


def _require_matplotlib():
    try:
        import matplotlib

        matplotlib.use("Agg")
        from matplotlib import pyplot as plt
    except ImportError as exc:
        raise RenderError(
            "The 'matplotlib' package is required for graphical previews. Install it "
            "with 'pip install -r requirements.txt'."
        ) from exc

    return plt


def render_detection_preview(
    candidates: list[CandidateObject],
    main_object: CandidateObject,
    output_path: Path,
) -> Path:
    plt = _require_matplotlib()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    figure, axis = plt.subplots(figsize=(10, 10))

    for candidate in candidates:
        xs = [point[0] for point in candidate.points] + [candidate.points[0][0]]
        ys = [point[1] for point in candidate.points] + [candidate.points[0][1]]
        axis.plot(xs, ys, color="#b8b8b8", linewidth=0.8)

    main_xs = [point[0] for point in main_object.points] + [main_object.points[0][0]]
    main_ys = [point[1] for point in main_object.points] + [main_object.points[0][1]]
    axis.plot(main_xs, main_ys, color="#d62828", linewidth=2.2, label="Detected main object")

    bbox = main_object.bbox
    bbox_xs = [bbox.min_x, bbox.max_x, bbox.max_x, bbox.min_x, bbox.min_x]
    bbox_ys = [bbox.min_y, bbox.min_y, bbox.max_y, bbox.max_y, bbox.min_y]
    axis.plot(
        bbox_xs,
        bbox_ys,
        color="#1d4ed8",
        linewidth=1.3,
        linestyle="--",
        label="Bounding box",
    )

    axis.set_title("Main Object Detection Preview")
    axis.set_aspect("equal", adjustable="box")
    axis.grid(True, alpha=0.2)
    axis.legend()

    figure.tight_layout()
    figure.savefig(output_path, dpi=200)
    plt.close(figure)
    return output_path
