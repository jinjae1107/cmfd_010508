"""Regenerate Fig. 7 display data with Tecplot's native Smooth operation.

Use Python with PyTecplot and a licensed Tecplot installation. The output
directory is a review staging directory; original inputs are never overwritten.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re

import numpy as np

TEC_BIN = Path(r"C:\Program Files\Tecplot\Tecplot 360 EX 2025 R2\bin")
os.environ["PATH"] = str(TEC_BIN) + os.pathsep + os.environ["PATH"]
import tecplot as tp
from tecplot.constant import BoundaryCondition


def digest(array):
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def build(output_dir, passes=50, weight=0.5):
    assert passes > 0 and 0 < weight < 1
    suffix = f"p{passes}_w{round(weight * 100):03d}"
    root = Path(__file__).resolve().parents[2]
    folder = root / "figure/Fig_06_separation_tip_flow_V20"
    layout = folder / "Fig_06_separation_tip_flow_V20.lay"
    output_dir = output_dir.resolve()
    data_dir = output_dir / "display_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    original_text = layout.read_text(encoding="utf-8")
    os.chdir(folder)
    tp.load_layout(str(layout))
    frames = list(tp.frames())
    assert len(frames) == 26
    report = {"smooth_passes": passes, "smooth_weight": weight,
              "boundary": "Fixed", "wall_cases": {}, "velocity_ranges": {"ch": [-15, 0], "r": [-5, 5]}}

    for case, frame_index in enumerate((1, 2, 3), 1):
        frame = frames[frame_index]
        dataset = frame.dataset
        assert dataset.num_variables == 17
        original = {(z.index, v.index): digest(z.values(v).as_numpy_array())
                    for z in dataset.zones() for v in list(dataset.variables())[:16]}
        changes = []
        for zone in dataset.zones():
            display = zone.values(16)
            raw = zone.values(13).as_numpy_array()
            display[:] = raw
            if zone.num_points > 8:
                tp.data.operate.smooth(display, num_passes=passes, weight=weight,
                                       boundary_condition=BoundaryCondition.Fixed, frame=frame)
            changes.append({"zone": zone.name, "points": zone.num_points,
                            "max_display_change": float(np.max(np.abs(display.as_numpy_array() - raw)))})
        for z in dataset.zones():
            for v in list(dataset.variables())[:16]:
                assert digest(z.values(v).as_numpy_array()) == original[(z.index, v.index)], (case, z.name, v.name)
        dataset.variable(16).name = f"Rotating shear DISPLAY ONLY {passes}passes w{weight:g} (Pa)"
        name = f"C{case}_walls_display_smooth_{suffix}.plt"
        tp.data.save_tecplot_plt(str(data_dir / name), dataset=dataset, associate_with_layout=False)
        report["wall_cases"][f"C{case}"] = {"original_variables_1_to_16_unchanged": True,
                                              "file": name, "zones": changes}
        print(f"C{case}: native Smooth complete; raw variables unchanged", flush=True)

    # Change only the original layout's paths, velocity colors and radial label.
    final_text = original_text
    for case in range(1, 4):
        pattern = rf"(?m)^(\$!VarSet \|LFDSFN{case}\| = ).*$"
        line = f"'\"./display_data/C{case}_walls_display_smooth_{suffix}.plt\"'"
        final_text, n = re.subn(pattern, lambda m: m.group(1) + line, final_text)
        assert n == 1
    blocks = re.split(r"(?=### Frame Number \d+ ###)", final_text)
    changed_frames = []
    for i, block in enumerate(blocks):
        match = re.match(r"### Frame Number (\d+) ###", block)
        if not match:
            continue
        number = int(match.group(1))
        if number in (13, 17, 21, 23):
            lo, hi, increment = -15, 0, 5
        elif number in (15, 19, 22, 25):
            lo, hi, increment = -5, 5, 2.5
        else:
            continue
        pattern = r"(?ms)(\$!GlobalContour\s+1\b.*?)(?=\$!GlobalContour\s+2\b)"
        def contour(m):
            group = m.group(1)
            group, count = re.subn(r"(?m)^(\s+CMin = ).*$", lambda q: q.group(1) + str(lo), group)
            assert count == 1
            group, count = re.subn(r"(?m)^(\s+CMax = ).*$", lambda q: q.group(1) + str(hi), group)
            assert count == 1
            group = re.sub(r"(?m)^(\s+LabelIncrement = ).*$", lambda q: q.group(1) + str(increment), group)
            levels = "31\n" + "\n".join(f"{v:.12g}" for v in np.linspace(lo, hi, 31)) + "\n"
            group, count = re.subn(r"(?ms)(\$!ContourLevels New\s+ContourGroup = 1\s+RawData\s*\n).*\Z",
                                    lambda q: q.group(1) + levels, group)
            assert count == 1
            return group
        blocks[i], count = re.subn(pattern, contour, block, count=1)
        assert count == 1
        changed_frames.append(number)
    assert len(changed_frames) == 8
    final_text = "".join(blocks)
    final_text = final_text.replace("<i>v</i><sub>rad</sub> (m/s)", "<i>v</i><sub>r</sub> (m/s)")
    final_path = output_dir / layout.name
    line_ending = "\r\n" if b"\r\n" in layout.read_bytes() else "\n"
    final_path.write_bytes(final_text.replace("\n", line_ending).encode("utf-8"))

    preview_text = final_text
    inputs = {}
    for n in range(1, 7):
        pattern = rf"(?m)^(\$!VarSet \|LFDSFN{n}\| = )'\"([^\"]+)\"'.*$"
        def absolute_path(m):
            target = (output_dir / m.group(2)) if n <= 3 else (folder / m.group(2))
            target = target.resolve()
            assert target.exists(), target
            inputs[n] = str(target)
            return m.group(1) + "'\"" + target.as_posix() + "\"'"
        preview_text, count = re.subn(pattern, absolute_path, preview_text)
        assert count == 1
    preview_layout = output_dir / "preview_absolute_paths.lay"
    preview_layout.write_text(preview_text, encoding="utf-8")
    tp.load_layout(str(preview_layout))
    tp.export.save_png(str(output_dir / "Fig_06_separation_tip_flow_V20.png"), width=3900, supersample=2)
    report["modified_contour_frames"] = changed_frames
    report["radial_scatter_values_unchanged"] = True
    report["native_reverse_flow_boundary_unchanged"] = True
    report["notes"] = "Velocity values outside displayed limits use endpoint colors; no cells or points are removed."
    (output_dir / "display_update_manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Layout and 3900-pixel native Tecplot export complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--passes", type=int, default=50)
    parser.add_argument("--weight", type=float, default=0.5)
    args = parser.parse_args()
    build(args.output_dir, args.passes, args.weight)
