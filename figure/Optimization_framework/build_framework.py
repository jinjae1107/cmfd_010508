"""Draw the classic flowchart used for the sequential optimization overview.

Run with Python and Matplotlib. --output-dir exports a review candidate;
without it, update the SVG/PNG here and the PDF under picture/.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "aiaa_framework_mpl_cache"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle


def build(output_dir: Path | None = None) -> None:
    matplotlib.rcParams.update({
        "font.family": "Times New Roman",
        "mathtext.fontset": "stix",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "axes.unicode_minus": False,
    })
    width, height = 600, 366
    fig = plt.figure(figsize=(width / 72, height / 72), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, width), ylim=(0, height))
    ax.set_axis_off()
    labels = []
    ink, red, blue = "#000000", "#C00000", "#0000C0"

    def box(x, y, w, h):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=ink, linewidth=0.85))
        return (x + 5, y + 4, x + w - 5, y + h - 4)

    def label(x, y, text, size=11.5, color=ink, ha="center", region=None):
        artist = ax.text(x, y, text, fontsize=size, weight="bold", color=color, ha=ha, va="center")
        labels.append((artist, region))

    def arrow(start, end, lw=0.8):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=9,
                                    linewidth=lw, color=ink, shrinkA=0, shrinkB=0))

    def route(points, lw=0.8):
        ax.plot([p[0] for p in points[:-1]], [p[1] for p in points[:-1]],
                color=ink, linewidth=lw, solid_capstyle="butt", solid_joinstyle="miter")
        arrow(points[-2], points[-1], lw)

    def decision(x, y):
        ax.add_patch(Polygon([(x - 36, y), (x, y + 24), (x + 36, y), (x, y - 24)],
                             closed=True, facecolor="white", edgecolor=ink, linewidth=0.85))
        label(x, y, "GA stop?", 11.5, region=(x - 31, y - 10, x + 31, y + 10))

    # Stage 1: independent airfoil optimization. Reynolds number belongs to
    # the XFOIL evaluation node, leaving the geometry flow easy to follow.
    label(12, 351, "Airfoil optimization", 13.5, ha="left")
    label(588, 351, "10 independent spanwise stations", 11.5, ha="right")

    bounds = box(12, 242, 86, 64)
    label(55, 285, "C1: Baseline", 12.0, region=bounds)
    label(55, 264, r"APC 22$\times$13", 11.8, region=bounds)

    bounds = box(114, 242, 116, 64)
    label(172, 285, "PARSEC", 12.5, region=bounds)
    label(172, 264, "parameters", 12.5, region=bounds)

    bounds = box(246, 242, 134, 64)
    label(313, 285, r"XFOIL: maximize $c_l/c_d$", 11.7, region=bounds)
    label(313, 264, "at local Reynolds number", 10.7, region=bounds)

    decision(432, 274)
    bounds = box(484, 236, 104, 76)
    label(536, 299, "C2: Optimized", 12.0, red, region=bounds)
    label(536, 284, "airfoils", 12.0, red, region=bounds)
    label(536, 264, "Baseline chord", 10.8, region=bounds)
    label(536, 249, "and twist retained", 10.8, region=bounds)

    for start, end in [(98, 114), (230, 246), (380, 396), (468, 484)]:
        arrow((start, 274), (end, 274))
    label(476, 284, "Yes", 10.0)
    route([(432, 298), (432, 324), (172, 324), (172, 306)])
    label(302, 334, "GA update", 11.0)
    label(443, 310, "No", 10.0, ha="left")

    # The forward C2 -> Stage 2 route occupies only the gap between lanes.
    route([(536, 236), (536, 212), (4, 212), (4, 108), (12, 108)])

    # Stage 2: chord and twist are optimized together after the airfoils.
    label(12, 178, "Chord/twist optimization", 13.5, ha="left")
    bounds = box(12, 76, 168, 64)
    label(96, 118, "10 chord lengths +", 11.5, region=bounds)
    label(96, 98, "10 twist angles", 11.5, region=bounds)

    bounds = box(204, 66, 176, 84)
    label(292, 130, r"QPROP: maximize $\overline{\eta}$", 12.3, region=bounds)
    label(292, 108, r"6000 rpm, $V=0$–$40$ m/s", 11.6, region=bounds)
    label(292, 84, r"subject to $\overline{T}\geq\overline{T}_{\mathrm{ref}}$", 11.8, region=bounds)

    decision(432, 108)
    bounds = box(484, 76, 104, 64)
    label(536, 127, "C3: Sequentially", 11.6, blue, region=bounds)
    label(536, 110, "optimized", 11.6, blue, region=bounds)
    label(536, 93, "geometry", 11.6, blue, region=bounds)

    for start, end in [(180, 204), (380, 396), (468, 484)]:
        arrow((start, 108), (end, 108))
    label(476, 118, "Yes", 10.0)
    route([(432, 84), (432, 54), (96, 54), (96, 76)])
    label(264, 42, "GA update", 11.0)
    label(443, 69, "No", 10.0, ha="left")

    # The final assessment includes the baseline as well as both designs.
    bounds = box(12, 6, 576, 26)
    label(300, 19, "CFD assessment", 12.3, region=bounds)
    arrow((536, 76), (536, 32))

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inverse = ax.transData.inverted()
    geometry = []
    for artist, region in labels:
        bounds = artist.get_window_extent(renderer).transformed(inverse)
        allowed = region or (1, 1, width - 1, height - 1)
        assert (bounds.x0 >= allowed[0] - 0.3 and bounds.y0 >= allowed[1] - 0.3
                and bounds.x1 <= allowed[2] + 0.3 and bounds.y1 <= allowed[3] + 0.3), (
                    artist.get_text(), tuple(bounds.extents), allowed)
        geometry.append({"text": artist.get_text(), "bounds_pt": list(bounds.extents)})

    if output_dir is None:
        root = Path(__file__).resolve().parents[2]
        targets = {
            "svg": root / "figure/Optimization_framework/Optimization_framework.svg",
            "png": root / "figure/Optimization_framework/Optimization_framework.png",
            "pdf": root / "picture/Optimization_framework.pdf",
        }
    else:
        output_dir.mkdir(parents=True, exist_ok=True)
        targets = {ext: output_dir / f"Optimization_framework.{ext}" for ext in ("svg", "png", "pdf")}
        (output_dir / "text_geometry.json").write_text(json.dumps(geometry, indent=2), encoding="utf-8")
    for ext, target in targets.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        metadata = {"Title": "Sequential propeller optimization framework"}
        if ext == "pdf":
            metadata["Subject"] = "Classic flowchart; sequential airfoil and chord/twist optimization"
        fig.savefig(target, format=ext, dpi=450, metadata=metadata)
        print(target)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path)
    build(parser.parse_args().output_dir)
