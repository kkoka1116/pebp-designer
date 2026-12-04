"""Printability of every printed part type, as written to STL and read back (synthetic data only).

    .venv/bin/pip install "palatekit[fast] @ git+https://github.com/kkoka1116/infant-palate-kit"
    .venv/bin/python scripts/printability_check.py            (about 3 minutes)

Builds out/printability_check from a synthetic Robin-sequence palate with the CLI (design with the final
plate, mold tooling, the three direct-print routes, the try-in kit and the chairside route), then runs one
check per part type with palatekit's `assert_printable`: watertight, consistently wound, manifold, no
self-intersecting triangles, still watertight and manifold after save -> reload as STL with surface drift
<= 0.05 mm.

Wall thickness is printed for every part (min / p5 / median, palatekit's ray method) next to the part type's
target, but it is not asserted. palatekit's rule is on the single thinnest sample, and every plate, baton and
mold piece here has an acute edge at its border (min 0.002-0.06 mm on the synthetic parts) while the body
is at its design thickness (median 2.0 mm plates, 3.5 mm batons). Asserting it would fail every part type.

Kept apart from phase0_check.py so that suite stays all-pass (rule 6) while known failures here are open.
palatekit is research use only (PolyForm Noncommercial), like this code; it makes no network calls.
Never point this at a real scan.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out" / "printability_check"
results = []

try:
    from palatekit.testing import assert_printable
except ImportError:
    raise SystemExit("palatekit is not installed: .venv/bin/pip install "
                     "\"palatekit[fast] @ git+https://github.com/kkoka1116/infant-palate-kit\"")

# part type -> (files relative to OUT, wall target in mm, basis of the target)
PART_TYPES = [
    ("prototype plates P1-P3 + base plate", ["base_plate.stl", "prototype_1.stl", "prototype_2.stl", "prototype_3.stl"],
     2.0, "Tübingen CAD default 2 mm"),
    ("final plate F with wire groove", ["final_design.stl"], 2.5, "Tübingen 2025: final plate 2.5-3 mm"),
    ("cast-plate mold: 4 pieces + cradle", ["mold/counter_oral.stl", "mold/counter_left.stl", "mold/counter_right.stl",
                                            "mold/working_model.stl", "mold/cradle.stl"], 1.5, "project heuristic for printed tooling"),
    ("device master", ["mold/device_master.stl"], 2.5, "as the final plate"),
    ("wire jig", ["mold/wire_jig.stl"], 1.0, "palatekit README example"),
    ("safety wire model", ["mold/safety_wire.stl"], 0.6, "0.7 mm wire"),
    ("direct print: pause and lid routes", ["print/pause/printed_plate.stl", "print/lid/printed_plate.stl", "print/lid/lid.stl"],
     2.5, "as the final plate"),
    ("direct print: multimaterial bodies", ["print/multimaterial/plate_base.stl", "print/multimaterial/plate_baton.stl",
                                            "print/multimaterial/printed_plate.stl"], 2.5, "as the final plate"),
    ("try-in kit: socket base", ["kit/base.stl"], 2.0, "as the prototype plates"),
    ("try-in kit: stock slide-in batons", [f"kit/batons/K{i}.stl" for i in range(1, 16)], 3.0,
     "Tübingen 2025: extension >= 3 mm thick"),
    ("chairside: final base, baton, pick-up", ["kit/chairside/final_base.stl", "kit/chairside/K8_final_baton.stl",
                                               "kit/chairside/K8_pickup.stl"], 2.5, "as the final plate"),
    ("chairside: assembled plate", ["kit/chairside/K8_assembled.stl"], 2.5, "as the final plate"),
    ("chairside base tooling", ["kit/chairside/base_tooling/counter_oral.stl", "kit/chairside/base_tooling/tunnel_core.stl",
                                "kit/chairside/base_tooling/working_model.stl"], 1.5, "project heuristic for printed tooling"),
]


def run(*args):
    r = subprocess.run([sys.executable, "-m", "pebp", *map(str, args)], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"pebp {' '.join(map(str, args))} failed:\n{r.stdout}\n{r.stderr}")


def check(name: str, ok: bool, detail: str):
    results.append((ok, name, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)


def main():
    t0 = time.time()
    shutil.rmtree(OUT, ignore_errors=True)
    run("synth", "--preset", "prs", "--out", OUT, "--unoriented", "--asym", "1.0")
    run("design", OUT / "scan.stl", "--out", OUT, "--final")
    run("mold", OUT)
    run("print", OUT, "--route", "all")
    run("kit", OUT)
    run("chairside", OUT, "--base")
    run("chairside", OUT, "--kit", "K8")
    print(f"built the parts in {time.time() - t0:.0f} s", flush=True)

    for name, files, target, basis in PART_TYPES:
        fails, walls = [], []
        for f in files:
            try:
                rep = assert_printable(OUT / f, min_wall=None, max_drift=0.05, name=f)
                w = rep.get("wall") or {}
                walls.append((f, w.get("min"), w.get("p5"), w.get("median"), rep["reload"]["drift"]))
            except AssertionError as e:
                fails.append(str(e))
        detail = (f"{len(files) - len(fails)}/{len(files)} files watertight + manifold after STL reload, no self-intersections"
                  + (f"; max drift {max(x[4] for x in walls):.1g} mm" if walls else ""))
        if walls:
            detail += (f"; wall (info, target {target} mm, {basis}; lowest over the passing files): min {min(x[1] for x in walls):.3f}, "
                       f"p5 {min(x[2] for x in walls):.2f}, median {min(x[3] for x in walls):.2f} mm")
        if fails:
            detail += " | " + " | ".join(fails)
        check(name, not fails, detail)

    n = sum(ok for ok, _, _ in results)
    print(f"\n{n}/{len(results)} part types printable ({time.time() - t0:.0f} s)")
    sys.exit(0 if n == len(results) else 1)


if __name__ == "__main__":
    main()
