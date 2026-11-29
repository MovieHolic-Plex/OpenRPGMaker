#!/usr/bin/env python3
"""OGv2 Wizarding World v3 Worker WZ-F3: Indoor Floors — Castle, Classrooms, Dorms & Dungeons.

Generates 4 calm, low-contrast, toroidal-seamless 64x64 (4x4 tiles, opaque=4096) indoor floor PNGs
into `tiledata/wizarding-ogv2-v3/pieces/` locked strictly to `fable-city.json`:
  1. wz-v3-in-floor-flagstone.png       — Hogwarts Great Hall & Corridor wide staggered ashlar limestone
  2. wz-v3-in-floor-oak-wide.png        — Classrooms, Library & Pub wide staggered warm honey-oak planks
  3. wz-v3-in-floor-carpet-burgundy.png — Gryffindor Common Room & Dorms tone-on-tone burgundy wool rug
  4. wz-v3-in-floor-dungeon-slate.png   — Potions Lab & Apothecary calm deep cool blue-green slate slabs
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3" / "pieces"

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
        for name, hexes in raw.items()
    }


def srgb_to_oklab_l(rgb: RGB) -> float:
    """Return OKLab lightness L on a 0..100 scale for an 8-bit sRGB triple."""
    def lin(ch: int) -> float:
        c = ch / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    lr, lg, lb = lin(rgb[0]), lin(rgb[1]), lin(rgb[2])
    l_ = (0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb) ** (1.0 / 3.0)
    m_ = (0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb) ** (1.0 / 3.0)
    s_ = (0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb) ** (1.0 / 3.0)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0


# ==============================================================================
# 1. wz-v3-in-floor-flagstone.png (64x64, opaque=4096)
#    Hogwarts Great Hall & Corridor wide staggered ashlar limestone floor.
#    Allowed ONLY: lane[0..4] (#6f6a7c, #7c7786, #85808d, #8d8894, #969199)
# ==============================================================================
def make_floor_flagstone(ramps: dict[str, list[RGBA]]) -> tuple[Image.Image, set[RGB]]:
    lane = ramps["lane"]
    l0, l1, l2, l3, l4 = lane[0], lane[1], lane[2], lane[3], lane[4]
    allowed = {c[:3] for c in (l0, l1, l2, l3, l4)}

    img = Image.new("RGBA", (64, 64), l3)
    px = img.load()

    # 4 courses of height 16px shifted by y_off=5 so horizontal mortar lines fall at
    # y = 4, 20, 36, 52 (never on 16px tile seams 0/16/32/48 and never on 63/0 wrap).
    # Each course has 2 wide slabs (widths summing to 64) wrapping mod 64:
    #   Course 0: x_off=5,  widths=(28, 36) -> vertical joints at x=5, 33
    #   Course 1: x_off=21, widths=(32, 32) -> vertical joints at x=21, 53
    #   Course 2: x_off=11, widths=(34, 30) -> vertical joints at x=11, 45
    #   Course 3: x_off=27, widths=(30, 34) -> vertical joints at x=27, 57
    course_specs = [
        (5, 28, 36),
        (21, 32, 32),
        (11, 34, 30),
        (27, 30, 34),
    ]
    next_v_joints = [
        {21, 53},
        {11, 45},
        {27, 57},
        {5, 33},
    ]

    for y in range(64):
        cy = (y - 5) % 64
        course = cy // 16
        sy = cy % 16
        x_off, w_a, w_b = course_specs[course]
        cur_v_joints = {x_off, (x_off + w_a) % 64}
        adj_v_joints = cur_v_joints | next_v_joints[course]

        for x in range(64):
            cx = (x - x_off) % 64
            if cx < w_a:
                slab_id = 0
                sx = cx
                sw = w_a
            else:
                slab_id = 1
                sx = cx - w_a
                sw = w_b

            slab_idx = course * 2 + slab_id

            if sy == 15:
                # Soft 1px horizontal mortar joint
                if x in adj_v_joints or ((x * 7 + course * 11) % 15 == 0):
                    col = l0
                elif (x * 5 + course * 3) % 19 == 0:
                    col = l2
                else:
                    col = l1
            elif sx == 0:
                # Soft 1px vertical mortar joint
                if sy in (0, 7, 14):
                    col = l0
                elif sy in (4, 11):
                    col = l2
                else:
                    col = l1
            else:
                # Calm interior dressed ashlar limestone grain in lane[2..4]
                warm_slab = slab_idx in (0, 3, 5, 6)
                grain_wave = ((x + slab_idx * 9) // 5 + sy * 2 + slab_idx) % 7

                if sy == 0:
                    # Gentle top stone arris (subtle lane[4]/lane[3], never bright white)
                    if 2 <= sx <= sw - 3 and grain_wave in (0, 1, 2, 3):
                        col = l4 if warm_slab else l3
                    else:
                        col = l3
                elif sy == 14 or sx == sw - 1:
                    # Soft lower/right dressed stone margin in lane[2]/lane[3]
                    col = l2 if ((sx + sy + slab_idx) % 3 != 0) else l3
                elif sx == 1:
                    col = l4 if (warm_slab and 1 <= sy <= 6) else l3
                else:
                    # Broad horizontal sedimentary ashlar limestone streaks
                    band = ((x + slab_idx * 13) // 6 + sy * 3) % 8
                    if warm_slab:
                        if sy <= 5 and band in (0, 1, 2):
                            col = l4
                        elif sy >= 10 and band in (5, 6):
                            col = l2
                        elif band == 7:
                            col = l2
                        else:
                            col = l3
                    else:
                        if sy <= 4 and band in (0, 1):
                            col = l4
                        elif band in (2, 3, 4):
                            col = l3
                        else:
                            col = l2

            px[x, y] = col

    return img, allowed


# ==============================================================================
# 2. wz-v3-in-floor-oak-wide.png (64x64, opaque=4096)
#    Classrooms, Library & Three Broomsticks Pub wide staggered warm honey-oak floorboards.
#    Allowed ONLY: cedar[2] (#7a543e), wood[4] (#7e5536), earth[2] (#8d6b4f),
#                  cedar[3] (#9a7048), earth[3] (#9c7a5a)
# ==============================================================================
def make_floor_oak_wide(ramps: dict[str, list[RGBA]]) -> tuple[Image.Image, set[RGB]]:
    c2 = ramps["cedar"][2]
    w4 = ramps["wood"][4]
    e2 = ramps["earth"][2]
    c3 = ramps["cedar"][3]
    e3 = ramps["earth"][3]
    allowed = {c[:3] for c in (c2, w4, e2, c3, e3)}

    img = Image.new("RGBA", (64, 64), c3)
    px = img.load()

    # 8 plank courses (8px tall each = 64px) shifted by y_off=3 so horizontal seams sit at
    # y = 2, 10, 18, 26, 34, 42, 50, 58 (never on 0/16/32/48 and never on 63/0 wrap).
    # Each row has two 32px planks with staggered butt-joints NEVER at 0, 16, 32, 48, or 63.
    butt_offsets = [7, 23, 13, 29, 5, 19, 11, 27]

    for y in range(64):
        py = (y - 3) % 64
        row = py // 8
        ry = py % 8
        x_off = butt_offsets[row]
        next_off = butt_offsets[(row + 1) % 8]
        near_joints = {
            x_off,
            (x_off + 32) % 64,
            next_off,
            (next_off + 32) % 64,
        }

        for x in range(64):
            cx = (x - x_off) % 64
            plank_id = cx // 32
            u = cx % 32
            board_idx = row * 2 + plank_id
            golden_board = board_idx in (0, 3, 4, 7, 9, 10, 13, 14)

            if ry == 7:
                # 1px horizontal plank course seam
                if x in near_joints or ((x + row * 5) % 9 == 0):
                    col = c2
                elif (x + row * 7) % 16 == 8:
                    col = e2
                else:
                    col = w4
            elif u == 0:
                # 1px staggered vertical butt-joint in cedar[2] / wood[4]
                col = c2 if ry in (0, 3, 6) else w4
            else:
                # Gentle longitudinal honey-oak woodgrain streaks wrapping smoothly mod 64
                streak_x = (x + board_idx * 11) % 64
                grain = (streak_x // 4 + ry * 3 + board_idx) % 7

                if ry == 0:
                    # Subtle top plank bevel catching warm room light
                    if 2 <= u <= 29 and grain in (0, 1, 2, 3):
                        col = e3 if golden_board else c3
                    else:
                        col = c3 if golden_board else e2
                elif ry == 6:
                    # Calm lower plank edge shadow-side grain
                    col = e2 if grain not in (1, 2) else c3
                elif u in (1, 31):
                    # Gentle board-end taper next to butt-joint
                    col = e2 if ry >= 4 else c3
                else:
                    # Interior plank grain (ry in 1..5, u in 2..30)
                    cathedral = ((u - 16) * (u - 16)) // 36 + ry
                    if golden_board:
                        if ry in (1, 2) and grain in (0, 1, 2):
                            col = e3
                        elif cathedral in (3, 5) and grain in (3, 4):
                            col = e3
                        elif grain == 6:
                            col = e2
                        else:
                            col = c3
                    else:
                        if ry == 2 and grain in (0, 1):
                            col = e3
                        elif grain in (2, 3, 4):
                            col = c3
                        else:
                            col = e2

            px[x, y] = col

    return img, allowed


# ==============================================================================
# 3. wz-v3-in-floor-carpet-burgundy.png (64x64, opaque=4096)
#    Gryffindor Common Room, Dorms & Inn Parlor calm tone-on-tone burgundy wool rug.
#    Allowed ONLY: maple[2] (#701c2c), brick[2] (#6b2c2b), brick[3] (#893437),
#                  maple[3] (#942c30), aka[3] (#8e3c38)
#    ZERO yellow/gold/cream pixels!
# ==============================================================================
def make_floor_carpet_burgundy(ramps: dict[str, list[RGBA]]) -> tuple[Image.Image, set[RGB]]:
    m2 = ramps["maple"][2]
    b2 = ramps["brick"][2]
    b3 = ramps["brick"][3]
    m3 = ramps["maple"][3]
    a3 = ramps["aka"][3]
    allowed = {c[:3] for c in (m2, b2, b3, m3, a3)}

    img = Image.new("RGBA", (64, 64), b2)
    px = img.load()

    # 32x32 (2x2 cell) symmetric woven diagonal lattice & Tudor damask motif
    # shifted by (+8, +8) so medallions sit at (8,8), (24,24), (40,40), (56,56)
    # and diagonal trellis ribs sweep smoothly across all 16px boundaries and 64px wraps.
    for y in range(64):
        cy = (y + 8) % 32
        uy = cy if cy <= 16 else 32 - cy

        for x in range(64):
            cx = (x + 8) % 32
            ux = cx if cx <= 16 else 32 - cx

            d_main = ux + uy
            d_sec = (16 - ux) + (16 - uy)
            twill = (x + y * 2) % 4
            weave_even = (x + y) % 2 == 0

            # Base soft burgundy wool twill ground
            if twill == 0:
                ground = m2
            elif twill == 2 and ((x * 3 + y * 5) % 8 == 0):
                ground = b3
            else:
                ground = b2

            if d_main == 16:
                # Primary woven diagonal diamond trellis rib
                if max(ux, uy) >= 15:
                    col = a3
                elif weave_even:
                    col = a3 if ((ux // 2) % 2 == 0) else m3
                else:
                    col = b3
            elif d_main in (15, 17):
                # Soft woven trellis selvedge transition
                if max(ux, uy) == 16 and min(ux, uy) == 1:
                    col = m3
                elif (ux - uy) % 4 == 0:
                    col = b3
                else:
                    col = ground
            elif d_main <= 7:
                # Primary Tudor damask quatrefoil medallion (centered at ux=0, uy=0)
                if ux == 0 and uy == 0:
                    col = a3
                elif d_main == 1:
                    col = m3
                elif ux == 1 and uy == 1:
                    col = a3
                elif (ux in (2, 3, 4) and uy == 0) or (uy in (2, 3, 4) and ux == 0):
                    col = a3 if max(ux, uy) == 3 else m3
                elif (ux in (2, 3) and uy == 1) or (uy in (2, 3) and ux == 1):
                    col = b3 if max(ux, uy) == 3 else m3
                elif ux == 2 and uy == 2:
                    col = b3
                elif (ux == 5 and uy == 0) or (uy == 5 and ux == 0):
                    col = b3
                else:
                    col = ground
            elif d_sec <= 5:
                # Secondary smaller woven lozenge floret (centered at ux=16, uy=16)
                sx_d = 16 - ux
                sy_d = 16 - uy
                if sx_d == 0 and sy_d == 0:
                    col = a3
                elif d_sec == 1:
                    col = m3
                elif (sx_d in (2, 3) and sy_d == 0) or (sy_d in (2, 3) and sx_d == 0):
                    col = m3 if max(sx_d, sy_d) == 2 else b3
                elif sx_d == 1 and sy_d == 1:
                    col = b3
                else:
                    col = ground
            else:
                col = ground

            px[x, y] = col

    return img, allowed


# ==============================================================================
# 4. wz-v3-in-floor-dungeon-slate.png (64x64, opaque=4096)
#    Potions Lab & Apothecary calm deep cool blue-green dungeon flagstones.
#    Allowed ONLY: kawara[1] (#2a2c4a), midori[1] (#1c3638), ibushi[1] (#302e42),
#                  kawara[2] (#3b4263), midori[2] (#2a4e48)
#    ZERO bright green moss blotches!
# ==============================================================================
def make_floor_dungeon_slate(ramps: dict[str, list[RGBA]]) -> tuple[Image.Image, set[RGB]]:
    k1 = ramps["kawara"][1]
    m1 = ramps["midori"][1]
    i1 = ramps["ibushi"][1]
    k2 = ramps["kawara"][2]
    m2 = ramps["midori"][2]
    allowed = {c[:3] for c in (k1, m1, i1, k2, m2)}

    img = Image.new("RGBA", (64, 64), i1)
    px = img.load()

    # 4 courses of height 16px shifted by y_off=9 so horizontal joints sit at
    # y = 8, 24, 40, 56 (never on 0/16/32/48 and never on 63/0 wrap: y=63 is sy=6, y=0 is sy=7).
    # Wide staggered 28+36 and 32+32 slate slabs wrapping mod 64:
    #   Course 0: x_off=6,  widths=(28, 36) -> vertical joints at x=6, 34
    #   Course 1: x_off=22, widths=(32, 32) -> vertical joints at x=22, 54
    #   Course 2: x_off=14, widths=(36, 28) -> vertical joints at x=14, 50
    #   Course 3: x_off=30, widths=(28, 36) -> vertical joints at x=30, 58
    course_specs = [
        (6, 28, 36),
        (22, 32, 32),
        (14, 36, 28),
        (30, 28, 36),
    ]

    for y in range(64):
        cy = (y - 9) % 64
        course = cy // 16
        sy = cy % 16
        x_off, w_a, w_b = course_specs[course]

        for x in range(64):
            cx = (x - x_off) % 64
            if cx < w_a:
                slab_id = 0
                sx = cx
                sw = w_a
            else:
                slab_id = 1
                sx = cx - w_a
                sw = w_b

            slab_idx = course * 2 + slab_id
            teal_leaning = slab_idx in (1, 2, 5, 6)

            if sy == 15:
                # Soft 1px horizontal slate mortar joint in kawara[1] / midori[1]
                if (sx in (0, 1, sw - 1)) or (((x + course * 7) // 5) % 3 == 0):
                    col = m1
                else:
                    col = k1
            elif sx == 0:
                # Soft 1px vertical slate joint in kawara[1] / midori[1]
                col = m1 if sy in (0, 4, 5, 11, 14) else k1
            else:
                # Full-height flat 3/4 dungeon slate slab:
                # Strictly horizontal damp slate sheen streaks in kawara[2]/midori[2]
                # with smooth multi-pixel ibushi[1] margin softening (no zipper dots, no diagonals).
                row_phase = (sy * 29 + slab_idx * 17) % 64
                h_run = ((x + row_phase) % 64) // 8
                sub_run = ((x + row_phase * 3) % 64) // 4

                if sy == 14 and sx == sw - 1:
                    col = k1
                elif sy == 14:
                    col = i1 if (sub_run % 3 != 0) else k2
                elif sx == sw - 1:
                    col = i1 if ((sy // 3 + slab_idx) % 2 == 0) else k2
                elif sy in (4, 10) and (4 <= sx <= sw - 5) and (h_run in (1, 5)):
                    # Calm horizontal slate bedding vein in ibushi[1]
                    col = i1
                else:
                    if teal_leaning:
                        col = m2 if (h_run in (0, 1, 4, 5) and sy in (1, 2, 3, 6, 7, 8, 11, 12)) else k2
                    else:
                        col = m2 if (h_run in (2, 6) and sy in (2, 3, 7, 8, 12)) else k2

            px[x, y] = col

    return img, allowed


def validate_and_measure(
    path: Path,
    global_palette: set[RGB],
    sprite_allowed: set[RGB],
) -> dict[str, object]:
    rep = verify_sprite(path, global_palette, forbid_pure_black=True)
    if rep.palette_violations != 0:
        raise ValueError(f"{path.name}: pv={rep.palette_violations} != 0")
    if rep.alpha_violations != 0:
        raise ValueError(f"{path.name}: av={rep.alpha_violations} != 0")
    if rep.pure_black_pixels != 0:
        raise ValueError(f"{path.name}: pure_black={rep.pure_black_pixels} != 0")
    if rep.opaque_pixels != 4096:
        raise ValueError(f"{path.name}: opaque_pixels={rep.opaque_pixels} != 4096")
    if rep.width != 64 or rep.height != 64:
        raise ValueError(f"{path.name}: size={rep.width}x{rep.height} != 64x64")
    if rep.unique_colors < 4:
        raise ValueError(f"{path.name}: unique_colors={rep.unique_colors} < 4")
    if not rep.ok:
        raise ValueError(f"{path.name}: verify_sprite errors={rep.errors}")

    im = Image.open(path).convert("RGBA")
    pix = im.load()
    l_grid: list[list[float]] = [[0.0] * 64 for _ in range(64)]
    min_l = 1000.0
    max_l = -1000.0

    for y in range(64):
        for x in range(64):
            r, g, b, a = pix[x, y]
            if a != 255:
                raise ValueError(f"{path.name}: non-opaque pixel at ({x},{y}) a={a}")
            rgb = (r, g, b)
            if rgb not in sprite_allowed:
                raise ValueError(
                    f"{path.name}: unauthorized color #{r:02x}{g:02x}{b:02x} at ({x},{y})"
                )
            lv = srgb_to_oklab_l(rgb)
            l_grid[y][x] = lv
            if lv < min_l:
                min_l = lv
            if lv > max_l:
                max_l = lv

    dl = max_l - min_l
    if dl > 14.5:
        raise ValueError(f"{path.name}: OKLab dL={dl:.2f} exceeds 14.5")

    seam_dx = sum(abs(l_grid[y][63] - l_grid[y][0]) for y in range(64)) / 64.0
    seam_dy = sum(abs(l_grid[63][x] - l_grid[0][x]) for x in range(64)) / 64.0

    if seam_dx > 4.5:
        raise ValueError(f"{path.name}: toroidal seam_dx={seam_dx:.2f} exceeds 4.5")
    if seam_dy > 4.5:
        raise ValueError(f"{path.name}: toroidal seam_dy={seam_dy:.2f} exceeds 4.5")

    return {
        "name": path.name,
        "size": f"{rep.width}x{rep.height}",
        "colors": rep.unique_colors,
        "dL": dl,
        "seam_dx": seam_dx,
        "seam_dy": seam_dy,
        "sha256": rep.pixel_sha256,
    }


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    global_palette = load_palette(PALETTE_PATH)

    builders: list[tuple[str, Callable[[dict[str, list[RGBA]]], tuple[Image.Image, set[RGB]]]]] = [
        ("wz-v3-in-floor-flagstone.png", make_floor_flagstone),
        ("wz-v3-in-floor-oak-wide.png", make_floor_oak_wide),
        ("wz-v3-in-floor-carpet-burgundy.png", make_floor_carpet_burgundy),
        ("wz-v3-in-floor-dungeon-slate.png", make_floor_dungeon_slate),
    ]

    results: list[dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="wz-v3-f03-") as tmp_str:
        tmp_dir = Path(tmp_str)
        staged: list[Path] = []

        for filename, fn in builders:
            img, sprite_allowed = fn(ramps)
            stage_path = tmp_dir / filename
            img.save(stage_path, format="PNG")
            metrics = validate_and_measure(stage_path, global_palette, sprite_allowed)
            results.append(metrics)
            staged.append(stage_path)

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for stage_path in staged:
            dest = OUT_DIR / stage_path.name
            shutil.copy2(stage_path, dest)
            # Re-verify copied destination file as well
            rep = verify_sprite(dest, global_palette, forbid_pure_black=True)
            if not rep.ok or rep.opaque_pixels != 4096:
                raise ValueError(f"Copied destination failed verification: {dest}")

    for r in results:
        print(
            f"{r['name']:34s} | {r['size']} | colors={r['colors']} | "
            f"dL={r['dL']:5.2f} | seam_dx={r['seam_dx']:4.2f} | seam_dy={r['seam_dy']:4.2f} | "
            f"sha256={r['sha256']}"
        )


if __name__ == "__main__":
    main()
