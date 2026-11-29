#!/usr/bin/env python3
"""Deterministically rebuild all 52 Wave 2-4 Wizarding World Beodeul-standard sprites
from the 4 track generators and stage them into tiledata/wizarding-ogv2-v2/pieces/
and tiledata/wizarding-ogv2-v4/pieces/.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V2_PIECES = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"
V4_ROOT = ROOT / "tiledata" / "wizarding-ogv2-v4"
V4_PIECES = V4_ROOT / "pieces"

EXPECTED_TRACK_PNGS: dict[str, list[str]] = {
    "indoor_arch": [
        "wall-castle-stone.png",
        "wall-oak-wainscot.png",
        "wall-greenhouse-brick.png",
        "wall-shop-plaster.png",
        "wall-dungeon-slate.png",
        "wall-infirmary-lime.png",
        "edge-stone.png",
        "edge-oak.png",
        "edge-dungeon.png",
        "door-gothic-arch.png",
        "door-oak-frame.png",
        "sidedoor-stone.png",
        "sidedoor-oak.png",
        "wz-v4-in-gothic-window.png",
        "wz-v4-in-portrait-cluster.png",
        "wz-v4-in-wall-sconce-pair.png",
        "wz-v4-stair-stone-up.png",
        "wz-v4-stair-stone-down.png",
        "wz-v4-stair-oak-up.png",
        "wz-v4-stair-oak-down.png",
    ],
    "outdoor_nature": [
        "wz-v2-nat-forbidden-pine.png",
        "wz-v2-nat-whomping-willow.png",
        "wz-v2-nat-pumpkin-patch.png",
        "wz-v4-nat-snow-pine.png",
        "wz-v4-nat-snow-pine-small.png",
        "wz-v4-nat-highland-oak.png",
        "wz-v4-nat-courtyard-hedge.png",
        "wz-v4-nat-lake-reeds-rock.png",
    ],
    "outdoor_structs": [
        "wz-v2-wall-cloister-h.png",
        "wz-v2-wall-cloister-v.png",
        "wz-v2-prop-viaduct-bridge.png",
        "wz-v2-gate-boar-arch.png",
        "wz-v2-prop-thestral-carriage.png",
        "wz-v2-prop-courtyard-fountain.png",
        "wz-v2-qd-tower-crimson.png",
        "wz-v2-qd-tower-emerald.png",
        "wz-v2-qd-tower-cobalt.png",
        "wz-v2-qd-tower-amber.png",
        "wz-v2-qd-goal-hoops.png",
        "wz-v2-prop-magic-boat.png",
    ],
    "buildings_and_props": [
        "wz-v2-bld-honeydukes.png",
        "wz-v2-bld-joke-shop.png",
        "wz-v2-bld-tome-scroll-shop.png",
        "wz-v2-bld-greenhouse.png",
        "wz-v2-bld-hagrid-hut.png",
        "wz-v2-bld-three-broomsticks.png",
        "wz-v2-in-candy-shelves.png",
        "wz-v2-in-candy-table.png",
        "wz-v2-in-infirmary-bed.png",
        "wz-ogv2-house-hourglass-pedestal.png",
        "wz-ogv2-floating-candelabra-hearth.png",
        "wz-ogv2-sorting-lectern-owl.png",
    ],
}


def _validate_manifest_uniqueness() -> None:
    seen: set[str] = set()
    dups: list[str] = []
    for names in EXPECTED_TRACK_PNGS.values():
        for name in names:
            if name in seen:
                dups.append(name)
            seen.add(name)
    if dups:
        raise RuntimeError(f"Duplicate destination basenames in EXPECTED_TRACK_PNGS: {dups}")


def main() -> None:
    _validate_manifest_uniqueness()

    # Ensure track staging directories start completely empty before running generators
    for tr in EXPECTED_TRACK_PNGS:
        tdir = V4_ROOT / tr
        if tdir.exists():
            shutil.rmtree(tdir)

    cmds = [
        [sys.executable, str(HERE / "indoor_arch" / "build_all.py")],
        [sys.executable, str(HERE / "outdoor_nature" / "generate_outdoor_nature.py")],
        [sys.executable, str(HERE / "outdoor_structs" / "build_all.py")],
        [sys.executable, str(HERE / "buildings_and_props" / "verify_and_sheet.py")],
    ]
    try:
        for cmd in cmds:
            subprocess.run(cmd, cwd=ROOT, check=True)

        # Validate all expected current-run outputs before copying anything into pieces/
        staged_pairs: list[tuple[Path, Path]] = []
        seen_dests: set[Path] = set()
        for tr, expected_names in EXPECTED_TRACK_PNGS.items():
            tdir = V4_ROOT / tr
            if not tdir.is_dir():
                raise RuntimeError(f"Track output directory was not created: {tdir}")
            expected_set = set(expected_names)
            actual_set = {p.name for p in tdir.glob("*.png") if not p.name.startswith("_")}
            missing = sorted(expected_set - actual_set)
            unexpected = sorted(actual_set - expected_set)
            if missing:
                raise RuntimeError(f"Track {tr} missing expected outputs: {missing}")
            if unexpected:
                raise RuntimeError(f"Track {tr} produced unexpected PNGs: {unexpected}")

            for name in expected_names:
                src = tdir / name
                dst = (V2_PIECES if name.startswith("wz-v2-") else V4_PIECES) / name
                if dst in seen_dests:
                    raise RuntimeError(f"Duplicate destination path detected: {dst}")
                seen_dests.add(dst)
                staged_pairs.append((src, dst))

        V2_PIECES.mkdir(parents=True, exist_ok=True)
        V4_PIECES.mkdir(parents=True, exist_ok=True)
        for src, dst in staged_pairs:
            shutil.copy2(src, dst)
    finally:
        for tr in EXPECTED_TRACK_PNGS:
            tdir = V4_ROOT / tr
            if tdir.exists():
                shutil.rmtree(tdir)

    dg_full = Image.open(V4_PIECES / "door-gothic-arch.png").convert("RGBA")
    dg_full.crop((0, 16, 16, 48)).save(V2_PIECES / "wz-v2-in-door-gothic.png")
    print(f"Rebuilt and staged all {len(staged_pairs)} v2-updated and v4 sprites cleanly.")


if __name__ == "__main__":
    main()
