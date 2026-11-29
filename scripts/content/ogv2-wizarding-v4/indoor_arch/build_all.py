#!/usr/bin/env python3
"""Build & strictly verify all 20 Wizarding v4 Indoor Architecture PNGs + 2x _sheet.png."""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ALLOWED_RGB, OUT_DIR, render_contact_sheet, verify_sprite  # noqa: E402
from gen_doors_props_stairs import build_doors_props_stairs  # noqa: E402
from gen_walls_edges import build_walls_and_edges  # noqa: E402


EXPECTED: list[tuple[str, tuple[int, int], str]] = [
    # A) 6 Calm Beodeul-Standard 48x32 Indoor Walls
    ("wall-castle-stone.png", (48, 32), "wall"),
    ("wall-oak-wainscot.png", (48, 32), "wall"),
    ("wall-greenhouse-brick.png", (48, 32), "wall"),
    ("wall-shop-plaster.png", (48, 32), "wall"),
    ("wall-dungeon-slate.png", (48, 32), "wall"),
    ("wall-infirmary-lime.png", (48, 32), "wall"),
    # B) 3 Beodeul-Standard 48x48 9-Patch Wall-Top Borders
    ("edge-stone.png", (48, 48), "edge"),
    ("edge-oak.png", (48, 48), "edge"),
    ("edge-dungeon.png", (48, 48), "edge"),
    # C) 4 Partition Doors & Open Sidedoors (16x48)
    ("door-gothic-arch.png", (16, 48), "door"),
    ("door-oak-frame.png", (16, 48), "door"),
    ("sidedoor-stone.png", (16, 48), "sidedoor"),
    ("sidedoor-oak.png", (16, 48), "sidedoor"),
    # D) 3 Wall-Hung Focal Accents & 4 Grounded 3/4 Stairs
    ("wz-v4-in-gothic-window.png", (32, 32), "hang"),
    ("wz-v4-in-portrait-cluster.png", (48, 32), "hang"),
    ("wz-v4-in-wall-sconce-pair.png", (32, 32), "hang"),
    ("wz-v4-stair-stone-up.png", (32, 48), "stair"),
    ("wz-v4-stair-stone-down.png", (32, 32), "stair"),
    ("wz-v4-stair-oak-up.png", (32, 48), "stair"),
    ("wz-v4-stair-oak-down.png", (32, 32), "stair"),
]


def check_edge_geometry(im: Image.Image, fname: str) -> None:
    px = im.load()
    if px is None:
        raise RuntimeError(f"{fname}: pixel load failed")
    for y in range(48):
        for x in range(48):
            a = px[x, y][3]
            in_ring = (8 <= x < 40 and 8 <= y < 40) and not (16 <= x < 32 and 16 <= y < 32)
            if in_ring and a != 255:
                raise AssertionError(f"{fname}: expected alpha=255 in 8px ring at ({x},{y}), got {a}")
            if (not in_ring) and a != 0:
                raise AssertionError(f"{fname}: expected alpha=0 outside 8px ring at ({x},{y}), got {a}")


def check_door_geometry(im: Image.Image, fname: str, grp: str) -> None:
    px = im.load()
    if px is None:
        raise RuntimeError(f"{fname}: pixel load failed")
    if grp == "door":
        # Open passage center around (8, 30) must be transparent; bottom threshold (8, 45) opaque
        if px[8, 30][3] != 0:
            raise AssertionError(f"{fname}: door center passage at (8,30) should be transparent")
        if px[8, 45][3] != 255:
            raise AssertionError(f"{fname}: door threshold sill at (8,45) should be opaque")
    elif grp == "sidedoor":
        # Top 32 rows opaque end-cap; bottom 16 rows transparent outer sides, opaque center strip
        for y in range(32):
            for x in range(16):
                if px[x, y][3] != 255:
                    raise AssertionError(f"{fname}: sidedoor end-cap at ({x},{y}) must be opaque")
        if px[1, 40][3] != 0 or px[14, 40][3] != 0:
            raise AssertionError(f"{fname}: sidedoor side floor margins at y=40 must be transparent")
        for x in range(4, 12):
            if px[x, 40][3] != 255:
                raise AssertionError(f"{fname}: sidedoor threshold strip at ({x},40) must be opaque")


def main() -> None:
    built = build_walls_and_edges() + build_doors_props_stairs()
    if [x[:2] for x in built] != [x[:2] for x in EXPECTED]:
        raise AssertionError("Built list mismatch against EXPECTED manifest")

    print(f"{'#':>2}  {'Filename':<30} {'Size':<7} {'Grp':<8} {'Opaque':>6} {'Cols':>4} {'pv':>2} {'av':>2} {'blk':>3} {'dL':>6} {'adj_dL':>6}")
    print("-" * 92)

    for idx, (fname, exp_sz, grp) in enumerate(EXPECTED, 1):
        fpath = OUT_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing {fpath}")
        im = Image.open(fpath).convert("RGBA")
        if im.size != exp_sz:
            raise AssertionError(f"{fname}: size {im.size} != expected {exp_sz}")

        max_dl = 28.0 if grp == "wall" else None
        rep = verify_sprite(
            fpath,
            ALLOWED_RGB,
            forbid_pure_black=True,
            max_oklab_dl=max_dl,
        )
        if not rep.ok or rep.palette_violations > 0 or rep.alpha_violations > 0 or rep.pure_black_pixels > 0:
            raise AssertionError(f"{fname} failed verify_sprite: {rep}")

        if grp == "wall":
            if rep.opaque_pixels != 48 * 32:
                raise AssertionError(f"{fname}: wall must be 100% opaque, got {rep.opaque_pixels}/1536")
            if rep.oklab_dl_span > 28.0:
                raise AssertionError(f"{fname}: wall OKLab dL {rep.oklab_dl_span:.2f} > 28.0")
        elif grp == "edge":
            check_edge_geometry(im, fname)
        elif grp in ("door", "sidedoor"):
            check_door_geometry(im, fname, grp)
        elif grp == "hang":
            px = im.load()
            assert px is not None and px[0, 0][3] == 0 and px[im.width - 1, im.height - 1][3] == 0, f"{fname}: hang corners must be transparent"

        print(
            f"{idx:2d}  {fname:<30} {f'{im.width}x{im.height}':<7} {grp:<8} "
            f"{rep.opaque_pixels:6d} {rep.unique_colors:4d} {rep.palette_violations:2d} "
            f"{rep.alpha_violations:2d} {rep.pure_black_pixels:3d} {rep.oklab_dl_span:6.2f} {rep.adj_oklab_dl:6.2f}"
        )

    sheet_path = render_contact_sheet(EXPECTED)
    actual_pngs = sorted(p.name for p in OUT_DIR.glob("*.png") if p.name != "_sheet.png")
    if len(actual_pngs) != 20:
        raise AssertionError(f"Expected exactly 20 piece PNGs, found {len(actual_pngs)}: {actual_pngs}")
    print("-" * 92)
    print(f"ALL 20 PNGs VERIFIED PASS (pv=0, av=0, pure_black=0, wall dL<=28.0). Contact sheet: {sheet_path}")


if __name__ == "__main__":
    main()
