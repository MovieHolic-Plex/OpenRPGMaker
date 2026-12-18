#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for occult_zombie (oz_stall2).

Outputs (inside OUT_ROOT only):
  - parts/oz-stall2-roof-l.png       (16x16)
  - parts/oz-stall2-roof-m.png       (16x16)
  - parts/oz-stall2-roof-r.png       (16x16)
  - parts/oz-stall2-bay-l.png        (16x32)
  - parts/oz-stall2-bay-m.png        (16x32)
  - parts/oz-stall2-bay-r.png        (16x32)
  - parts/oz-stall2-ov-talismans.png (16x32)
  - parts/oz-stall2-ov-rations.png   (16x32)
  - parts/oz-stall2-ov-hardware.png  (16x32)
  - parts/oz-stall2-ov-wetmarket.png (16x32)
  - parts/oz-stall2-seat-crates.png  (32x32)
  - preview_4x.png                   (768x240, 4x nearest-neighbor composite)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    LoadedPalette,
    load_palette,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "occult-zombie.json"
OUT_ROOT = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/oz_stall2"
)
PARTS_DIR = OUT_ROOT / "parts"

RGB = tuple[int, int, int]


def new_canvas(w: int, h: int) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def px(arr: np.ndarray, x: int, y: int, rgb: RGB) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h:
        arr[y, x, 0] = rgb[0]
        arr[y, x, 1] = rgb[1]
        arr[y, x, 2] = rgb[2]
        arr[y, x, 3] = 255


def clear_px(arr: np.ndarray, x: int, y: int) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h:
        arr[y, x] = (0, 0, 0, 0)


def hline(arr: np.ndarray, x0: int, x1: int, y: int, rgb: RGB) -> None:
    for x in range(x0, x1 + 1):
        px(arr, x, y, rgb)


def vline(arr: np.ndarray, x: int, y0: int, y1: int, rgb: RGB) -> None:
    for y in range(y0, y1 + 1):
        px(arr, x, y, rgb)


def put_row(arr: np.ndarray, y: int, mapping: dict[int, RGB]) -> None:
    for x, col in mapping.items():
        px(arr, x, y, col)


# ---------------------------------------------------------------------------
# 1. Structural Canopy Roof (16x16): roof-l, roof-m, roof-r
# ---------------------------------------------------------------------------


def roof_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGB | None:
    """Periodic 4px weathered olive + slate-blue corrugated tarp canopy
    on a 0-degree horizontal galvanized steel pipe frame.

    x % 4 in (0, 3) -> flat base sheet, 1 -> corrugation groove, 2 -> NW rib crest.
    Because 15 % 4 == 3 and 0 % 4 == 0 are both base, col[15] == col[0] 100%.
    """
    R = pal.ramps
    phase = x % 4  # 0=base, 1=groove, 2=crest, 3=base

    if y < 2:
        return None
    if y == 2:
        # North top outline above 0-degree horizontal metal pipe frame
        return R["kuro"][0]
    if y == 3:
        # 0-degree horizontal rear galvanized metal pipe crossbar
        if phase == 1:
            return R["steel"][3]
        if phase == 2:
            return R["steel"][5]
        return R["steel"][4]
    if y == 4:
        # Pipe under-shadow + tarp tie-down nylon cord wraps on phase == 2
        if phase == 2:
            return R["kinari"][3]
        if phase == 1:
            return R["moss"][0]
        return R["moss"][1]

    # Upper sloped weathered olive-drab corrugated poly/canvas tarp (y=5..7)
    if y == 5:
        if phase == 1:
            return R["moss"][1]
        if phase == 2:
            return R["moss"][4]
        return R["moss"][3]
    if y == 6:
        if phase == 1:
            return R["midori"][1]
        if phase == 2:
            return R["moss"][4]
        return R["moss"][2]
    if y == 7:
        if phase == 1:
            return R["midori"][1]
        if phase == 2:
            return R["moss"][3]
        return R["moss"][2]

    # Horizontal patched tarpaulin overlap seam (y=8)
    if y == 8:
        if phase == 1:
            return R["kuro"][1]
        if phase == 2:
            return R["tile"][3]
        return R["moss"][1]

    # Lower sloped weathered slate-blue corrugated poly tarp (y=9..10)
    if y == 9:
        if phase == 1:
            return R["tile"][1]
        if phase == 2:
            return R["tile"][4]
        return R["tile"][3]
    if y == 10:
        if phase == 1:
            return R["tile"][1]
        if phase == 2:
            return R["tile"][3]
        return R["tile"][2]

    # 0-degree horizontal front eave metal pipe frame + tarp ties (y=11)
    if y == 11:
        if phase == 1:
            return R["steel"][2]
        if phase == 2:
            return R["steel"][5]
        return R["steel"][4]

    # Hanging weathered slate-blue & olive tarp valance skirt (y=12..14)
    if y == 12:
        # Crisp shadow under front eave pipe
        if phase == 1:
            return R["tile"][0]
        return R["tile"][1]
    if y == 13:
        if phase == 1:
            return R["tile"][1]
        if phase == 2:
            return R["tile"][4]
        return R["tile"][2]
    if y == 14:
        # Weathered olive hem band along bottom of valance
        if phase == 1:
            return R["moss"][1]
        if phase == 2:
            return R["moss"][3]
        return R["moss"][2]

    # Bottom valance drip silhouette (y=15)
    return R["kuro"][0]


def build_roof_l(pal: LoadedPalette) -> np.ndarray:
    """16x16 Left canopy end (x=0 transparent, x=1..15 solid, col[15] == core[15])."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(1, 16):
            col = roof_core_pixel(pal, x, y)
            if col is not None:
                px(c, x, y, col)

    # Strictly vertical left outer outline at x=1
    vline(c, 1, 2, 15, R["kuro"][0])

    # NW-lit left steel side-rafter pipe & cast pipe L-joints (x=2..3)
    px(c, 2, 2, R["kuro"][0])
    px(c, 3, 2, R["kuro"][0])
    px(c, 2, 3, R["steel"][6])  # Rear corner pipe elbow joint
    px(c, 3, 3, R["steel"][5])
    vline(c, 2, 4, 10, R["steel"][5])
    vline(c, 3, 4, 10, R["steel"][2])
    px(c, 2, 6, R["kinari"][4])  # Nylon bungee lashing knot around left pipe
    px(c, 3, 6, R["kinari"][2])
    px(c, 2, 9, R["kinari"][3])
    px(c, 3, 9, R["tile"][1])
    px(c, 2, 11, R["steel"][6])  # Front corner pipe elbow joint
    px(c, 3, 11, R["steel"][4])

    # Left valance corner seam & brass grommet eyelet (x=2..3, y=12..15)
    px(c, 2, 12, R["tile"][1])
    px(c, 3, 12, R["tile"][0])
    px(c, 2, 13, R["tile"][3])
    px(c, 3, 13, R["cha"][5])  # Brass corner grommet ring
    px(c, 2, 14, R["moss"][3])
    px(c, 3, 14, R["moss"][1])
    hline(c, 2, 3, 15, R["kuro"][0])

    # Weathered grey duct-tape tarp patch (x=5..8, y=6..7) away from x=15 seam
    px(c, 5, 6, R["ibushi"][3])
    px(c, 6, 6, R["ibushi"][4])
    px(c, 7, 6, R["ibushi"][3])
    px(c, 6, 7, R["ibushi"][3])
    px(c, 7, 7, R["ibushi"][2])

    return c


def build_roof_m(pal: LoadedPalette) -> np.ndarray:
    """16x16 Seamless middle canopy (x=0..15, col[15] == col[0])."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(0, 16):
            col = roof_core_pixel(pal, x, y)
            if col is not None:
                px(c, x, y, col)

    # Central metal pipe coupler sleeve & tarp batten seam at x=7..8 (away from x=0, 15)
    px(c, 7, 3, R["steel"][3])
    px(c, 8, 3, R["steel"][6])
    px(c, 7, 4, R["kuro"][1])
    px(c, 8, 4, R["kinari"][3])

    # Weathered overlap batten & duct-tape repair detail at x=7..8
    px(c, 7, 5, R["moss"][1])
    px(c, 8, 5, R["moss"][3])
    px(c, 7, 6, R["ibushi"][2])
    px(c, 8, 6, R["ibushi"][4])
    px(c, 7, 7, R["ibushi"][2])
    px(c, 8, 7, R["ibushi"][3])
    px(c, 7, 8, R["kuro"][1])
    px(c, 8, 8, R["tile"][3])
    px(c, 7, 9, R["tile"][1])
    px(c, 8, 9, R["tile"][3])
    px(c, 7, 10, R["tile"][1])
    px(c, 8, 10, R["tile"][2])

    # Front eave pipe T-clamp coupler at x=7..8, y=11
    px(c, 7, 11, R["steel"][3])
    px(c, 8, 11, R["steel"][6])
    px(c, 7, 13, R["tile"][1])
    px(c, 8, 13, R["tile"][3])

    return c


def build_roof_r(pal: LoadedPalette) -> np.ndarray:
    """16x16 Right canopy end (x=0..14 solid, x=15 transparent, col[0] == core[0])."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(0, 15):
            col = roof_core_pixel(pal, x, y)
            if col is not None:
                px(c, x, y, col)

    # Subtle right-side tarp shade approaching right rafter (x=11)
    for y in (5, 6, 7):
        px(c, 11, y, R["moss"][1])
    for y in (9, 10):
        px(c, 11, y, R["tile"][1])

    # Shaded right steel side-rafter pipe & pipe L-joints (x=12..13) + vertical outline x=14
    vline(c, 14, 2, 15, R["kuro"][0])
    px(c, 12, 2, R["kuro"][0])
    px(c, 13, 2, R["kuro"][0])
    px(c, 12, 3, R["steel"][3])
    px(c, 13, 3, R["steel"][2])
    vline(c, 12, 4, 10, R["steel"][3])
    vline(c, 13, 4, 10, R["steel"][1])
    px(c, 12, 6, R["kinari"][2])
    px(c, 13, 6, R["steel"][2])
    px(c, 12, 9, R["kinari"][1])
    px(c, 12, 11, R["steel"][4])
    px(c, 13, 11, R["steel"][2])

    # Shaded right valance corner & grommet (x=12..13, y=12..15)
    px(c, 12, 12, R["tile"][0])
    px(c, 13, 12, R["kuro"][1])
    px(c, 12, 13, R["cha"][4])
    px(c, 13, 13, R["tile"][1])
    px(c, 12, 14, R["moss"][1])
    px(c, 13, 14, R["moss"][0])
    hline(c, 12, 13, 15, R["kuro"][0])

    return c


# ---------------------------------------------------------------------------
# 2. Structural Stall Bays (16x32): bay-l, bay-m, bay-r
# ---------------------------------------------------------------------------


def bay_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGB:
    """Periodic 4px column pattern for 16x32 night-market stall bay.

    Zones:
      - y=0..1   : Under-eave shadow + horizontal black insulated power wire
      - y=2..10  : Dark recessed stall interior + subtle steel back-bar at y=6
      - y=11..18 : Scuffed stainless-steel counter top over exposed plywood lip (y=18)
      - y=19..28 : Faded vertical-striped Korean pojangmacha vinyl apron
      - y=29..31 : Recessed kick-gap + grounded contact shadow
    """
    R = pal.ramps
    phase = x % 4  # {0, 3} = dirty cream stripe (2px across seam), {1, 2} = faded rust-red stripe (2px)

    if y == 0:
        return R["kuro"][0]
    if y == 1:
        # Horizontal under-eave power cord
        return R["steel"][2] if phase == 2 else R["kuro"][1]

    # Dark recessed interior (low-contrast, non-dark0 colors so dark0_ratio stays tiny)
    if y in (2, 3, 4, 5):
        return R["ibushi"][0] if y <= 3 else R["asphalt"][0]
    if y == 6:
        # Subtle horizontal angle-iron back shelf bar
        return R["steel"][2] if phase == 2 else R["steel"][1]
    if y == 7:
        return R["kuro"][1]
    if y in (8, 9):
        return R["asphalt"][0]
    if y == 10:
        return R["asphalt"][1]

    # Counter zone (y=11..18): rear curb (y=11..12), scuffed stainless top (y=13..17), plywood edge (y=18)
    if y == 11:
        return R["kuro"][1]
    if y == 12:
        return R["steel"][2]
    if y == 13:
        return R["steel"][4]
    if y == 14:
        return R["steel"][5]
    if y == 15:
        return R["ibushi"][4] if phase == 1 else R["steel"][5]
    if y == 16:
        return R["steel"][4]
    if y == 17:
        # Folded stainless front bullnose lip
        return R["steel"][6] if phase == 2 else R["steel"][5]
    if y == 18:
        # Exposed weathered plywood sub-counter edge
        if phase == 1:
            return R["floorwood"][2]
        if phase == 2:
            return R["cedar"][4]
        return R["floorwood"][3]

    # Faded striped vinyl apron (y=19..28)
    if y == 19:
        # Counter overhang shadow across top of striped vinyl apron
        if phase in (1, 2):
            return R["aka"][0]
        return R["asphalt"][1]
    if 20 <= y <= 22:
        if phase == 1:
            return R["aka"][3]
        if phase == 2:
            return R["brick"][2]
        return R["kinari"][2]
    if 23 <= y <= 25:
        if phase == 1:
            return R["aka"][2]
        if phase == 2:
            return R["aka"][1]
        return R["straw"][2]
    if y == 26:
        # Rain-stained / alley-grime lower apron fade
        if phase == 1:
            return R["aka"][1]
        if phase == 2:
            return R["soil"][1]
        return R["straw"][1]
    if y == 27:
        if phase in (1, 2):
            return R["soil"][1]
        return R["asphalt"][2]
    if y == 28:
        # Lower horizontal pipe stretcher / vinyl bottom hem
        return R["steel"][2] if phase == 2 else R["kuro"][2]

    # Recessed kick-space & grounded contact shadow (y=29..31)
    if y == 29:
        return R["asphalt"][0]
    if y == 30:
        return R["ink"][0]
    return R["kuro"][0]


def build_bay_l(pal: LoadedPalette) -> np.ndarray:
    """16x32 Left stall bay (x=0 transparent, x=1..2 vertical galvanized pipe frame, col[15] == core[15])."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(32):
        for x in range(1, 16):
            px(c, x, y, bay_core_pixel(pal, x, y))

    # Crisp vertical left outline at x=1
    vline(c, 1, 0, 30, R["kuro"][0])
    px(c, 1, 31, R["asphalt"][0])

    # Vertical galvanized metal pipe corner post at x=2 (y=1..12) + pipe shadow x=3
    px(c, 2, 0, R["kuro"][0])
    for y in range(1, 13):
        px(c, 2, y, R["steel"][5] if y < 8 else R["steel"][4])
    for y in range(2, 12):
        if y != 6:
            px(c, 3, y, R["kuro"][1])
    px(c, 2, 5, R["steel"][6])   # Pipe joint collar
    px(c, 2, 11, R["steel"][6])  # Counter bracket collar

    # Counter left end-cap & scuffed stainless highlights (y=13..18)
    vline(c, 2, 13, 16, R["steel"][5])
    px(c, 2, 17, R["coolwhite"][4])
    px(c, 2, 18, R["floorwood"][2])
    hline(c, 5, 9, 14, R["coolwhite"][3])  # Brushed stainless sheen
    px(c, 11, 15, R["steel"][3])           # Surface scuff scratch
    px(c, 12, 15, R["steel"][3])

    # Lower left steel pipe leg (x=2, y=19..30) + vinyl tie-cords at x=3
    vline(c, 2, 19, 28, R["steel"][4])
    px(c, 2, 20, R["steel"][5])
    px(c, 2, 28, R["steel"][5])
    px(c, 3, 21, R["kinari"][3])  # Tarp tie cord loop around left pipe
    px(c, 3, 25, R["kinari"][2])
    px(c, 2, 29, R["steel"][2])   # Rubber/steel pipe foot
    px(c, 2, 30, R["kuro"][1])

    return c


def build_bay_m(pal: LoadedPalette) -> np.ndarray:
    """16x32 Seamless middle stall bay with hanging bare work-bulb & scuffed counter."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(32):
        for x in range(16):
            px(c, x, y, bay_core_pixel(pal, x, y))

    # Hanging bare work-bulb from overhead power cord at x=7..8, y=1..4
    # (Cleanly covered whenever any of the 4 vendor overlays is mounted, visible on empty bays!)
    px(c, 7, 1, R["cha"][4])      # Brass bulb socket
    px(c, 8, 1, R["cha"][3])
    px(c, 7, 2, R["yellow"][5])   # Glowing tungsten bulb upper glass
    px(c, 8, 2, R["aka"][7])
    px(c, 7, 3, R["aka"][7])      # Warm filament glow core
    px(c, 8, 3, R["aka"][6])
    px(c, 7, 4, R["orange"][3])   # Subtle warm tip falloff
    px(c, 8, 4, R["cha"][2])

    # Subtle recessed wall plywood seam & junction box (low-contrast)
    vline(c, 4, 2, 5, R["kuro"][1])
    vline(c, 4, 8, 10, R["kuro"][1])

    # Scuffed brushed stainless counter details (away from x=0, 15 seams)
    hline(c, 3, 6, 14, R["coolwhite"][3])
    px(c, 8, 14, R["steel"][3])  # Counter plate seam / knife scuff
    px(c, 8, 15, R["steel"][3])
    px(c, 9, 15, R["ibushi"][3])
    hline(c, 10, 13, 16, R["steel"][5])
    px(c, 5, 17, R["coolwhite"][4])

    # Small faded grey duct-tape patch on striped vinyl apron (x=6..9, y=23..24)
    px(c, 6, 23, R["ibushi"][3])
    px(c, 7, 23, R["ibushi"][4])
    px(c, 8, 23, R["ibushi"][3])
    px(c, 7, 24, R["ibushi"][2])
    px(c, 8, 24, R["ibushi"][3])
    px(c, 9, 24, R["ibushi"][2])

    return c


def build_bay_r(pal: LoadedPalette) -> np.ndarray:
    """16x32 Right stall bay (x=0..14 solid, x=15 transparent, col[0] == core[0])."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(32):
        for x in range(15):
            px(c, x, y, bay_core_pixel(pal, x, y))

    # Crisp vertical right outline at x=14
    vline(c, 14, 0, 30, R["kuro"][0])
    px(c, 14, 31, R["asphalt"][0])

    # Shaded right vertical galvanized metal pipe corner post at x=13 (y=1..12)
    px(c, 13, 0, R["kuro"][0])
    for y in range(1, 13):
        px(c, 13, y, R["steel"][3] if y < 8 else R["steel"][2])
    for y in range(2, 12):
        if y != 6:
            px(c, 12, y, R["kuro"][1])
    px(c, 13, 5, R["steel"][4])
    px(c, 13, 11, R["steel"][4])

    # Shaded right counter end-cap & scuffs (y=13..18)
    hline(c, 3, 6, 14, R["coolwhite"][3])
    px(c, 9, 15, R["steel"][3])
    vline(c, 13, 13, 16, R["steel"][3])
    px(c, 13, 17, R["steel"][4])
    px(c, 13, 18, R["floorwood"][1])

    # Shaded lower right steel pipe leg (x=13, y=19..30) + vinyl tie loops at x=12
    vline(c, 13, 19, 28, R["steel"][2])
    px(c, 13, 20, R["steel"][3])
    px(c, 13, 28, R["steel"][3])
    px(c, 12, 21, R["kinari"][2])
    px(c, 12, 25, R["kinari"][1])
    px(c, 13, 29, R["steel"][1])
    px(c, 13, 30, R["kuro"][0])

    return c


# ---------------------------------------------------------------------------
# 3. Four Transparent Upper Vendor Overlays (16x32)
#    Aligned cleanly with eave (y=0..8) and counter (y=11..18), >=45% transparent
# ---------------------------------------------------------------------------


def build_ov_talismans(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay:
    - Eave (y=1..8): braided red exorcism cord + 3 yellow-and-red paper talisman strips
    - Counter (y=11..17): smoking antique brass incense burner + ritual brass hand-bell
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Braided red-and-straw exorcism cord under eave (y=1, x=3..12)
    put_row(
        c,
        1,
        {
            3: R["steel"][4],
            4: R["red"][3],
            5: R["yellow"][3],
            6: R["red"][4],
            7: R["red"][4],
            8: R["yellow"][4],
            9: R["red"][3],
            10: R["yellow"][3],
            11: R["red"][3],
            12: R["steel"][3],
        },
    )

    # 3 hanging yellow-and-red paper talisman strips (bu-jeok):
    #   Left strip: x=3..4 (y=2..7)
    #   Center master strip: x=7..8 (y=2..8, cleanly covering bay-m bulb x=7..8, y=1..4)
    #   Right strip: x=10..11 (y=2..6)
    put_row(
        c,
        2,
        {
            3: R["yellow"][5],
            4: R["red"][3],
            7: R["yellow"][5],
            8: R["yellow"][4],
            10: R["yellow"][5],
            11: R["yellow"][4],
        },
    )
    put_row(
        c,
        3,
        {
            3: R["red"][4],
            4: R["yellow"][4],
            7: R["red"][4],
            8: R["red"][3],
            10: R["yellow"][4],
            11: R["red"][3],
        },
    )
    put_row(
        c,
        4,
        {
            3: R["yellow"][5],
            4: R["red"][3],
            7: R["yellow"][5],
            8: R["red"][4],
            10: R["red"][4],
            11: R["yellow"][3],
        },
    )
    put_row(
        c,
        5,
        {
            3: R["red"][3],
            4: R["yellow"][4],
            7: R["red"][3],
            8: R["yellow"][4],
            10: R["yellow"][4],
            11: R["red"][2],
        },
    )
    put_row(
        c,
        6,
        {
            3: R["yellow"][4],
            4: R["yellow"][3],
            7: R["yellow"][5],
            8: R["red"][3],
            10: R["yellow"][3],
        },
    )
    put_row(
        c,
        7,
        {
            3: R["red"][3],
            7: R["red"][4],
            8: R["yellow"][3],
        },
    )
    put_row(c, 8, {7: R["yellow"][4]})

    # Counter-top (y=11..17):
    #   Left (x=3..8): Three-legged brass incense burner w/ glowing incense stick & smoke
    #   Right (x=10..12): Ritual brass bell (mu-dang bang-ul)
    put_row(c, 11, {5: R["coolwhite"][4], 6: R["glass"][5]})  # Rising pale incense smoke
    put_row(
        c,
        12,
        {
            4: R["coolwhite"][5],
            5: R["red"][4],     # Glowing red incense ember tip
            6: R["aka"][7],
            11: R["cha"][6],    # Brass bell handle finial
        },
    )
    put_row(
        c,
        13,
        {
            4: R["cha"][6],
            5: R["straw"][4],   # Grey incense ash bed
            6: R["straw"][3],
            7: R["cha"][4],
            11: R["wood"][2],   # Dark wood bell grip
        },
    )
    put_row(
        c,
        14,
        {
            3: R["aka"][7],     # Left censer ring ear
            4: R["cha"][6],
            5: R["aka"][7],     # NW specular brass belly
            6: R["cha"][5],
            7: R["cha"][3],
            8: R["cha"][2],     # Right censer ring ear
            10: R["aka"][7],    # Brass bell upper shoulder
            11: R["cha"][6],
            12: R["cha"][4],
        },
    )
    put_row(
        c,
        15,
        {
            4: R["cha"][5],
            5: R["cha"][6],
            6: R["cha"][4],
            7: R["cha"][2],
            10: R["yellow"][5],  # Flared brass bell skirt NW gleam
            11: R["cha"][5],
            12: R["cha"][3],
        },
    )
    put_row(
        c,
        16,
        {
            4: R["cha"][4],      # Left tripod leg
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["cha"][2],      # Right tripod leg
            10: R["cha"][5],     # Bell bottom rim
            11: R["kuro"][1],    # Bell clapper hollow
            12: R["cha"][3],
        },
    )
    # 1px grounded contact shadow on stainless counter (y=17)
    put_row(
        c,
        17,
        {
            4: R["kuro"][2],
            5: R["steel"][2],
            6: R["steel"][2],
            7: R["kuro"][2],
            10: R["steel"][2],
            11: R["kuro"][2],
            12: R["steel"][2],
        },
    )
    return c


def build_ov_rations(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay:
    - Eave (y=1..4): flickering cool-white/cyan fluorescent work-lamp
    - Counter (y=11..17): stacked canned food, clear bottled water, rugged battery pack
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Eave (y=1..4): Hanging flickering fluorescent work-lamp (covers x=7..8, y=1..4)
    put_row(
        c,
        1,
        {
            4: R["steel"][3],
            7: R["steel"][2],  # Central ballast mount
            8: R["kuro"][2],
            11: R["steel"][2],
        },
    )
    put_row(
        c,
        2,
        {
            3: R["kuro"][2],
            4: R["steel"][5],
            5: R["steel"][4],
            6: R["steel"][4],
            7: R["steel"][3],
            8: R["steel"][3],
            9: R["steel"][3],
            10: R["steel"][2],
            11: R["steel"][2],
            12: R["kuro"][1],
        },
    )
    put_row(
        c,
        3,
        {
            3: R["kuro"][2],
            4: R["white"][6],
            5: R["white"][6],
            6: R["glass"][6],
            7: R["white"][6],
            8: R["glass"][5],
            9: R["glass"][1],   # Flickering dark-cyan plasma gap in tube!
            10: R["white"][6],
            11: R["glass"][6],
            12: R["kuro"][2],
        },
    )
    put_row(
        c,
        4,
        {
            5: R["glass"][4],
            6: R["glass"][4],
            7: R["glass"][3],
            8: R["glass"][2],
            10: R["glass"][4],
        },
    )

    # Counter-top (y=11..17):
    #   x=2..6 : Stacked canned food pyramid (dark contour against light steel counter!)
    #   x=7..9 : Clear plastic bottled water w/ blue cap & crisp silhouette
    #   x=10..13: Portable battery pack w/ red+/blue- terminals & green LED
    put_row(c, 11, {8: R["blue"][3], 9: R["blue"][2]})  # Water bottle blue screw cap
    put_row(
        c,
        12,
        {
            3: R["white"][6],   # Top ration can shiny tin lid
            4: R["coolwhite"][4],
            5: R["steel"][2],
            8: R["white"][6],   # Clear bottle neck
            9: R["glass"][3],
        },
    )
    put_row(
        c,
        13,
        {
            3: R["red"][4],     # Top can red/yellow label
            4: R["yellow"][5],
            5: R["red"][1],
            7: R["glass"][3],   # Water bottle upper shoulder
            8: R["white"][6],
            9: R["glass"][2],
            10: R["red"][4],    # Battery + terminal
            11: R["kuro"][2],   # Battery handle
            12: R["kuro"][1],
            13: R["blue"][4],   # Battery - terminal
        },
    )
    put_row(
        c,
        14,
        {
            2: R["white"][5],   # Bottom-left can lid
            3: R["coolwhite"][4],
            4: R["steel"][2],
            5: R["white"][5],   # Bottom-right can lid
            6: R["steel"][2],
            7: R["blue"][3],    # Water bottle blue label band
            8: R["blue"][5],
            9: R["blue"][1],
            10: R["kuro"][2],   # Battery case top bezel
            11: R["kuro"][3],
            12: R["kuro"][2],
            13: R["kuro"][1],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["midori"][4],  # Bottom-left olive ration can
            3: R["yellow"][5],
            4: R["midori"][1],
            5: R["aka"][5],     # Bottom-right orange-red ration can
            6: R["aka"][2],
            7: R["glass"][5],   # Clear water lower half
            8: R["white"][6],
            9: R["glass"][2],
            10: R["kuro"][2],
            11: R["green"][5],  # Glowing green battery charge LED
            12: R["yellow"][5], # Hazard voltage decal
            13: R["kuro"][1],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["midori"][2],
            3: R["midori"][1],
            4: R["kuro"][2],
            5: R["aka"][3],
            6: R["aka"][1],
            7: R["glass"][3],
            8: R["glass"][4],
            9: R["glass"][1],
            10: R["kuro"][1],
            11: R["kuro"][2],
            12: R["kuro"][1],
            13: R["kuro"][1],
        },
    )
    # 1px counter contact shadow (y=17)
    put_row(
        c,
        17,
        {
            2: R["kuro"][2],
            3: R["kuro"][2],
            4: R["steel"][2],
            5: R["kuro"][2],
            6: R["steel"][2],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["steel"][2],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


def build_ov_hardware(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay:
    - Eave (y=1..5): utility hook bar w/ hanging silver duct-tape ring & heavy brass padlock
    - Counter (y=11..17): crimson-and-steel crowbar, brass padlock, duct tape roll,
                          anodized flashlight & olive hand-crank radio
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Eave utility hook bar (y=1..5, covers x=7..8, y=1..4 cleanly)
    put_row(
        c,
        1,
        {
            4: R["steel"][4],
            5: R["steel"][3],
            6: R["steel"][3],
            7: R["steel"][4],
            8: R["steel"][3],
            9: R["steel"][3],
            10: R["steel"][3],
            11: R["steel"][2],
        },
    )
    put_row(
        c,
        2,
        {
            4: R["coolwhite"][4],  # Hanging silver duct-tape roll top
            5: R["steel"][4],
            7: R["steel"][5],      # Heavy padlock steel U-shackle
            8: R["steel"][3],
            11: R["red"][4],       # Hanging red tool strap
        },
    )
    put_row(
        c,
        3,
        {
            4: R["steel"][5],
            5: R["kuro"][1],       # Tape roll hollow core
            6: R["steel"][2],
            7: R["steel"][5],      # Shackle legs
            8: R["kuro"][2],
            9: R["steel"][3],
            11: R["red"][3],
        },
    )
    put_row(
        c,
        4,
        {
            4: R["steel"][3],
            5: R["steel"][2],
            7: R["yellow"][5],     # Heavy brass padlock body
            8: R["cha"][5],
            9: R["cha"][3],
            11: R["steel"][4],
        },
    )
    put_row(
        c,
        5,
        {
            7: R["cha"][6],
            8: R["kuro"][1],       # Keyhole
            9: R["cha"][2],
            11: R["steel"][2],
        },
    )

    # Counter-top (y=11..17): high-contrast silhouettes against light steel[4..5] counter!
    #   x=2..6 : Crimson-painted forged steel crowbar + compact brass padlock (x=2..3)
    #   x=5..7 : Silver duct-tape roll w/ dark cardboard core & dark base rim
    #   x=8..9 : Dark anodized flashlight w/ bright warm beam lens
    #   x=10..13: Olive survival hand-crank radio w/ silver whip antenna & crank arm
    put_row(c, 11, {2: R["kuro"][2], 3: R["white"][6], 13: R["white"][6]})  # Crowbar claw + radio antenna tip
    put_row(
        c,
        12,
        {
            2: R["steel"][2],      # Forged dark-steel crowbar hook
            3: R["red"][4],        # Red-enameled crowbar upper shaft
            13: R["steel"][4],     # Radio antenna shaft
        },
    )
    put_row(
        c,
        13,
        {
            3: R["red"][2],
            4: R["red"][4],        # Diagonal red crowbar shaft
            6: R["white"][6],      # Duct-tape roll bright top rim
            7: R["steel"][3],
            11: R["midori"][4],    # Hand-crank radio top case
            12: R["midori"][3],
            13: R["midori"][1],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["kuro"][2],       # Padlock dark steel shackle
            3: R["steel"][2],
            4: R["red"][2],
            5: R["red"][4],        # Crowbar lower shaft
            6: R["cha"][3],        # Duct-tape brown cardboard core
            7: R["kuro"][2],       # Duct-tape outer shadow edge
            8: R["kuro"][2],       # Anodized black flashlight rear barrel
            9: R["kuro"][1],
            10: R["white"][6],     # Folding silver hand-crank arm on radio!
            11: R["yellow"][5],    # Glowing AM/FM dial
            12: R["aka"][6],
            13: R["midori"][1],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["yellow"][5],     # Brass padlock body
            3: R["cha"][5],
            5: R["kuro"][2],       # Forged dark pry chisel tip
            6: R["steel"][3],      # Duct-tape lower cylinder wall
            7: R["kuro"][2],
            8: R["kuro"][2],       # Flashlight mid barrel
            9: R["kuro"][1],
            10: R["steel"][2],     # Crank handle pivot
            11: R["midori"][3],    # Radio front panel
            12: R["kuro"][1],      # Speaker grille
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["cha"][5],
            3: R["cha"][2],
            8: R["white"][6],      # Flashlight bright beam lens!
            9: R["yellow"][5],
            11: R["midori"][1],
            12: R["kuro"][1],
            13: R["kuro"][1],
        },
    )
    # 1px counter contact shadow (y=17)
    put_row(
        c,
        17,
        {
            2: R["kuro"][2],
            3: R["steel"][2],
            6: R["kuro"][2],
            7: R["steel"][2],
            8: R["kuro"][2],
            9: R["steel"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


def build_ov_wetmarket(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay:
    - Eave (y=1..6): hanging red-plastic market spring scale + dimmed bulb under tin cone shade
    - Counter (y=11..17): blue & red plastic market crates overflowing with Napa cabbages & daikon produce
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Eave (y=1..6):
    #   x=3..6 : Hanging red-plastic market scale w/ white dial & galvanized pan
    #   x=7..11: Conical rusted-tin shade + dimmed warm bulb (covers x=7..8, y=1..4 100%)
    put_row(c, 1, {5: R["steel"][4], 7: R["kuro"][2], 8: R["kuro"][2], 9: R["cha"][3]})
    put_row(
        c,
        2,
        {
            4: R["red"][4],     # Red-plastic scale upper body
            5: R["red"][4],
            6: R["red"][3],
            7: R["steel"][3],   # Tin cone shade upper neck
            8: R["ibushi"][3],
            9: R["cha"][2],
            10: R["kuro"][2],
        },
    )
    put_row(
        c,
        3,
        {
            4: R["red"][4],
            5: R["white"][6],   # Round white weight dial face
            6: R["red"][3],
            7: R["ibushi"][4],  # Flared tin cone shade
            8: R["ibushi"][3],
            9: R["steel"][2],
            10: R["cha"][2],
            11: R["kuro"][2],
        },
    )
    put_row(
        c,
        4,
        {
            4: R["red"][3],
            5: R["red"][2],
            6: R["red"][2],
            7: R["kuro"][2],
            8: R["yellow"][3],  # Dimmed warm tungsten bulb under shade!
            9: R["orange"][3],
            10: R["kuro"][2],
        },
    )
    put_row(c, 5, {4: R["steel"][3], 6: R["steel"][2]})  # Scale suspension chains
    put_row(
        c,
        6,
        {
            3: R["steel"][5],   # Galvanized weighing pan
            4: R["steel"][5],
            5: R["steel"][4],
            6: R["steel"][3],
            7: R["steel"][2],
        },
    )

    # Counter-top (y=11..17):
    #   x=2..7 : Blue perforated plastic market crate overflowing w/ leafy green Napa cabbages
    #   x=8..12: Red plastic market crate w/ white daikon radish & red produce
    put_row(c, 11, {4: R["green"][5], 5: R["green"][4]})  # Tall Napa cabbage crown
    put_row(
        c,
        12,
        {
            3: R["green"][5],
            4: R["yellow"][5],  # Crisp pale cabbage heart
            5: R["green"][4],
            6: R["foliage"][4],
            10: R["white"][6],  # White daikon radish root
            11: R["green"][4],  # Daikon green leaf tuft
        },
    )
    put_row(
        c,
        13,
        {
            2: R["green"][4],
            3: R["green"][5],
            4: R["midori"][6],
            5: R["green"][3],
            6: R["green"][4],
            7: R["foliage"][3],
            8: R["red"][4],     # Red peppers / tomatoes in second crate
            9: R["aka"][5],
            10: R["white"][5],  # Daikon body
            11: R["white"][4],
            12: R["green"][3],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["blue"][4],    # Blue plastic market crate top rim
            3: R["blue"][5],
            4: R["blue"][4],
            5: R["blue"][4],
            6: R["blue"][3],
            7: R["blue"][2],
            8: R["red"][4],     # Red plastic crate top rim
            9: R["red"][4],
            10: R["red"][3],
            11: R["red"][3],
            12: R["red"][2],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["blue"][3],
            3: R["blue"][1],    # Perforated crate vent slot
            4: R["blue"][4],
            5: R["blue"][1],    # Perforated crate vent slot
            6: R["blue"][3],
            7: R["blue"][2],
            8: R["red"][3],
            9: R["red"][1],     # Crate handle cutout
            10: R["red"][3],
            11: R["red"][1],
            12: R["red"][2],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["blue"][3],
            3: R["blue"][3],
            4: R["blue"][3],
            5: R["blue"][2],
            6: R["blue"][2],
            7: R["blue"][1],
            8: R["red"][2],
            9: R["red"][2],
            10: R["red"][2],
            11: R["red"][1],
            12: R["red"][1],
        },
    )
    # 1px counter contact shadow (y=17)
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["steel"][2],
            8: R["kuro"][2],
            9: R["kuro"][2],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["steel"][2],
        },
    )
    return c


# ---------------------------------------------------------------------------
# 4. Lower Courtyard Seating (32x32): oz-stall2-seat-crates.png
# ---------------------------------------------------------------------------


def _draw_plastic_market_stool(
    c: np.ndarray,
    pal: LoadedPalette,
    x0: int,
    y0: int,
    ramp_name: str,
) -> None:
    """Draw a squat 7x10 weathered molded plastic Korean night-market stool (x0..x0+6, y0..y0+9)
    with iconic center oval carry-hole, molded leg arches, and grounded contact shadow.
    """
    R = pal.ramps
    P = R[ramp_name]  # blue (len 6) or red (len 6)

    # Grounded contact shadow beneath splayed plastic legs (y0+8..9)
    for sx in range(x0 + 1, x0 + 6):
        px(c, sx, y0 + 8, R["asphalt"][0])
    px(c, x0, y0 + 8, R["ink"][0])
    px(c, x0 + 6, y0 + 8, R["ink"][0])
    for sx in range(x0 + 1, x0 + 6):
        px(c, sx, y0 + 9, R["ink"][0])

    # Recessed rear inner plastic legs (y0+4..7)
    for dy in range(4, 8):
        px(c, x0 + 2, y0 + dy, P[1])
        px(c, x0 + 4, y0 + dy, P[1])

    # Molded side arch brace connecting front legs (y0+4..5)
    put_row(
        c,
        y0 + 5,
        {
            x0 + 1: P[3],
            x0 + 2: P[3],
            x0 + 3: P[2],
            x0 + 4: P[2],
            x0 + 5: P[1],
        },
    )

    # Splayed outer molded plastic legs (x0..x0+1 on left, x0+5..x0+6 on right, y0+4..8)
    for dy in range(4, 8):
        px(c, x0, y0 + dy, P[4] if dy <= 5 else P[3])
        px(c, x0 + 1, y0 + dy, P[3] if dy <= 5 else P[2])
        px(c, x0 + 5, y0 + dy, P[2] if dy <= 5 else P[1])
        px(c, x0 + 6, y0 + dy, P[1])
    px(c, x0, y0 + 8, P[2])
    px(c, x0 + 6, y0 + 8, P[1])

    # Molded square-rounded 3/4 plastic stool seat top (y0..y0+3) with iconic center finger-hole!
    put_row(
        c,
        y0,
        {
            x0 + 1: P[4],
            x0 + 2: P[5],  # Sun-bleached weathered NW plastic highlight
            x0 + 3: P[4],
            x0 + 4: P[4],
            x0 + 5: P[3],
        },
    )
    put_row(
        c,
        y0 + 1,
        {
            x0: P[4],
            x0 + 1: P[5],
            x0 + 2: P[4],
            x0 + 3: R["kuro"][1],  # Iconic center carry-hole!
            x0 + 4: P[3],
            x0 + 5: P[3],
            x0 + 6: P[2],
        },
    )
    put_row(
        c,
        y0 + 2,
        {
            x0: P[4],
            x0 + 1: P[4],
            x0 + 2: P[4],
            x0 + 3: P[3],
            x0 + 4: P[3],
            x0 + 5: P[2],
            x0 + 6: P[2],
        },
    )
    # Rolled plastic seat lip & weathered scuff mark (y0+3)
    put_row(
        c,
        y0 + 3,
        {
            x0: P[3],
            x0 + 1: P[4],
            x0 + 2: P[3],
            x0 + 3: P[3],
            x0 + 4: P[2],
            x0 + 5: P[2],
            x0 + 6: P[1],
        },
    )


def build_seat_crates(pal: LoadedPalette) -> np.ndarray:
    """32x32 lower courtyard snap:
    Weathered blue & red plastic market stools + folding round aluminum night-market table
    with glowing warm lantern & green soju bottle + grounded contact shadow.
    """
    R = pal.ramps
    c = new_canvas(32, 32)

    # 1. Flanking squat weathered plastic market stools:
    #    Left  = weathered Blue plastic stool (x=1..7, y=15..24)
    #    Right = weathered Red plastic stool  (x=24..30, y=15..24)
    _draw_plastic_market_stool(c, pal, x0=1, y0=15, ramp_name="blue")
    _draw_plastic_market_stool(c, pal, x0=24, y0=15, ramp_name="red")

    # 2. Grounded contact shadow beneath folding aluminum table (y=22..26):
    #    Soft asphalt[0] core + crisp ink[0] outer shadow rim
    shadow_rows = {
        22: (12, 20),
        23: (10, 22),
        24: (10, 22),
        25: (11, 21),
        26: (13, 19),
    }
    for sy, (sx0, sx1) in shadow_rows.items():
        for sx in range(sx0, sx1 + 1):
            is_outer = sy in (22, 26) or sx in (sx0, sx1)
            px(c, sx, sy, R["ink"][0] if is_outer else R["asphalt"][0])

    # 3. Scissor X-folded tubular aluminum legs under tabletop (y=14..24, x=11..20)
    #    Clean crossed X-frame silhouette with open negative space on sides!
    for step in range(10):
        y_leg = 15 + step
        x_diag_a = 11 + step         # NW-to-SE aluminum tube (11,15 -> 20,24)
        x_diag_b = 20 - step         # NE-to-SW aluminum tube (20,15 -> 11,24)
        # Rear parallel scissor brace (2px inward, darker steel)
        if 1 <= step <= 8:
            px(c, x_diag_a + 1 if step < 5 else x_diag_a - 1, y_leg, R["steel"][2])
        px(c, x_diag_b, y_leg, R["steel"][3] if step < 5 else R["steel"][4])
        px(c, x_diag_a, y_leg, R["steel"][5] if step < 5 else R["steel"][3])

    #    Center scissor X-pivot bolt at (15..16, 19..20) & rubber leg caps at y=24
    px(c, 15, 19, R["white"][6])
    px(c, 16, 19, R["steel"][5])
    px(c, 15, 20, R["steel"][4])
    px(c, 16, 20, R["steel"][3])
    px(c, 11, 24, R["kuro"][2])
    px(c, 20, 24, R["kuro"][1])

    # 4. 3/4 Round Folding Aluminum Night-Market Tabletop (x=9..22, y=7..14)
    table_spans = {
        7: (13, 18),
        8: (11, 20),
        9: (10, 21),
        10: (9, 22),
        11: (9, 22),
        12: (10, 21),
        13: (11, 20),
        14: (13, 18),
    }
    for ty, (x0, x1) in table_spans.items():
        for tx in range(x0, x1 + 1):
            is_rim = ty in (7, 14) or tx in (x0, x1)
            if is_rim:
                if ty <= 10 and tx <= 16:
                    col = R["coolwhite"][4]
                elif ty == 14:
                    col = R["steel"][3]
                else:
                    col = R["steel"][4]
                px(c, tx, ty, col)
            else:
                # Subtle brushed aluminum gradient + warm lantern bounce pool near (15..16, 9..11)
                dist_lantern = abs(tx - 15) + abs(ty - 10)
                if dist_lantern <= 2:
                    col = R["yellow"][4]
                elif dist_lantern == 3:
                    col = R["yellow"][3]
                elif (tx + ty) <= 23:
                    col = R["steel"][6]
                elif (tx + ty) <= 27:
                    col = R["steel"][5]
                else:
                    col = R["steel"][4]
                px(c, tx, ty, col)

    # Folded aluminum tabletop center leaf seam (x=15..16) & rolled front lip bevel
    for tx in range(13, 19):
        px(c, tx, 14, R["steel"][3] if tx >= 16 else R["steel"][4])
    px(c, 11, 13, R["steel"][4])
    px(c, 12, 13, R["steel"][4])
    px(c, 19, 13, R["steel"][3])
    px(c, 20, 13, R["steel"][2])

    # 5. Tabletop Props:
    #    Center (x=14..17, y=4..10): Warm night-market lantern
    #    Left   (x=11..12, y=7..10): Green glass soju bottle
    #    Right  (x=19..20, y=9..10): Small metal drinking cup
    put_row(c, 4, {15: R["steel"][4], 16: R["steel"][3]})        # Lantern wire handle
    put_row(c, 5, {14: R["red"][3], 15: R["red"][4], 16: R["red"][3], 17: R["red"][2]})  # Lantern hood
    put_row(
        c,
        6,
        {
            14: R["aka"][6],
            15: R["white"][6],   # Bright warm lantern mantle core
            16: R["yellow"][5],
            17: R["aka"][5],
        },
    )
    put_row(
        c,
        7,
        {
            11: R["green"][5],   # Soju bottle cap/neck
            14: R["aka"][7],
            15: R["yellow"][5],
            16: R["white"][6],
            17: R["aka"][6],
        },
    )
    put_row(
        c,
        8,
        {
            11: R["green"][4],
            14: R["aka"][6],
            15: R["aka"][7],
            16: R["yellow"][5],
            17: R["orange"][3],
        },
    )
    put_row(
        c,
        9,
        {
            11: R["green"][4],   # Green soju bottle body
            12: R["green"][2],
            14: R["red"][4],     # Lantern fuel tank base
            15: R["red"][4],
            16: R["red"][3],
            17: R["red"][2],
            19: R["white"][5],   # Small stainless cup
            20: R["steel"][4],
        },
    )
    put_row(
        c,
        10,
        {
            11: R["foliage"][2],
            12: R["kuro"][2],
            14: R["kuro"][2],
            15: R["cha"][3],
            16: R["cha"][2],
            17: R["kuro"][2],
            19: R["steel"][3],
            20: R["kuro"][2],
        },
    )

    return c


# ---------------------------------------------------------------------------
# 5. Verification Gates & 4x Composite Preview
# ---------------------------------------------------------------------------


def check_seam(arr_left: np.ndarray, x_left: int, arr_right: np.ndarray, x_right: int, label: str) -> None:
    col_a = arr_left[:, x_left, :]
    col_b = arr_right[:, x_right, :]
    alpha_mismatch = int(((col_a[:, 3] == 255) != (col_b[:, 3] == 255)).sum())
    pixel_mismatch = int((col_a != col_b).any(axis=1).sum())
    max_rgb_diff = int(np.abs(col_a[:, :3].astype(int) - col_b[:, :3].astype(int)).max())
    print(
        f"[SEAM] {label:26s} | rows={col_a.shape[0]:2d} "
        f"alpha_mismatch={alpha_mismatch} pixel_mismatch={pixel_mismatch} max_rgb_diff={max_rgb_diff}"
    )
    if alpha_mismatch != 0 or pixel_mismatch != 0:
        raise ValueError(f"Seam continuity check failed for {label}")


def check_overlay_rules(name: str, arr: np.ndarray) -> float:
    if arr.shape != (32, 16, 4):
        raise ValueError(f"{name}: expected shape (32, 16, 4), got {arr.shape}")
    alpha = arr[:, :, 3]
    total = 32 * 16
    opaque = int((alpha == 255).sum())
    trans_ratio = (total - opaque) / total
    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")
    if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
        raise ValueError(f"{name}: overlay touches seam columns x=0 or x=15")
    if int(alpha[9:11, :].sum()) != 0:
        raise ValueError(f"{name}: y=9..10 gap between eave (0..8) and counter (11..18) must stay clear")
    if int(alpha[19:, :].sum()) != 0:
        raise ValueError(f"{name}: y=19..31 below counter must stay clear")
    return trans_ratio


def alpha_over(dst: np.ndarray, src: np.ndarray, ox: int, oy: int) -> None:
    sh, sw, _ = src.shape
    for y in range(sh):
        for x in range(sw):
            if src[y, x, 3] == 255:
                dst[oy + y, ox + x] = src[y, x]


def render_preview_4x(
    parts: dict[str, np.ndarray],
    pal: LoadedPalette,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite (192x60 -> 768x240) showing:
    - Left (64x48) : 4x3 assembled stall with all 4 overlays mounted cleanly across cols 0..3
    - Mid  (76x32) : 4 raw 16x32 overlays over subtle dark neutral checkerboard
    - Right(32x32) : 32x32 oz-stall2-seat-crates on dark neutral alley pavement
    Uses strictly locked occult-zombie palette colors so preview_4x.png also passes verify_part_image.
    """
    R = pal.ramps
    stage_w, stage_h = 192, 60
    stage = new_canvas(stage_w, stage_h)

    # Dark neutral alley ground backdrop (asphalt[1] lum=41.9 -> dark0_ratio stays near 0)
    for y in range(stage_h):
        for x in range(stage_w):
            col = R["tarmac"][0] if (x + y) % 11 == 0 else R["asphalt"][1]
            px(stage, x, y, col)

    # 1. Left: 4x3 assembled stall (x=4..67, y=6..53) + all 4 overlays
    stall_ox, stall_oy = 4, 6
    roof_cols = [
        parts["oz-stall2-roof-l.png"],
        parts["oz-stall2-roof-m.png"],
        parts["oz-stall2-roof-m.png"],
        parts["oz-stall2-roof-r.png"],
    ]
    bay_cols = [
        parts["oz-stall2-bay-l.png"],
        parts["oz-stall2-bay-m.png"],
        parts["oz-stall2-bay-m.png"],
        parts["oz-stall2-bay-r.png"],
    ]
    ov_cols = [
        parts["oz-stall2-ov-talismans.png"],
        parts["oz-stall2-ov-rations.png"],
        parts["oz-stall2-ov-hardware.png"],
        parts["oz-stall2-ov-wetmarket.png"],
    ]
    for idx in range(4):
        alpha_over(stage, roof_cols[idx], stall_ox + idx * 16, stall_oy)
        alpha_over(stage, bay_cols[idx], stall_ox + idx * 16, stall_oy + 16)
        alpha_over(stage, ov_cols[idx], stall_ox + idx * 16, stall_oy + 16)

    # 2. Middle: 4 raw transparent overlays over subtle dark 2px checkerboard (y=14..45)
    raw_ox, raw_oy = 74, 14
    for idx, ov_arr in enumerate(ov_cols):
        bx = raw_ox + idx * 20
        # 1px dark frame around each 16x32 checker cell
        for fy in range(raw_oy - 1, raw_oy + 33):
            for fx in range(bx - 1, bx + 17):
                px(stage, fx, fy, R["asphalt"][0])
        for cy in range(32):
            for cx in range(16):
                chk = R["asphalt"][2] if ((cx // 2) + (cy // 2)) % 2 == 0 else R["asphalt"][1]
                px(stage, bx + cx, raw_oy + cy, chk)
        alpha_over(stage, ov_arr, bx, raw_oy)

    # 3. Right: 32x32 market seating on subtle paved alley square (x=156..187, y=14..45)
    seat_ox, seat_oy = 156, 14
    for sy in range(32):
        for sx in range(32):
            if sx % 16 == 0 or sy % 16 == 0:
                gcol = R["asphalt"][0]
            elif (sx * 3 + sy * 5) % 13 == 0:
                gcol = R["asphalt"][2]
            else:
                gcol = R["asphalt"][1]
            px(stage, seat_ox + sx, seat_oy + sy, gcol)
    alpha_over(stage, parts["oz-stall2-seat-crates.png"], seat_ox, seat_oy)

    im_1x = Image.fromarray(stage, mode="RGBA")
    im_4x = im_1x.resize((stage_w * 4, stage_h * 4), resample=Image.Resampling.NEAREST)
    im_4x.save(out_path)


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    parts: dict[str, np.ndarray] = {
        "oz-stall2-roof-l.png": build_roof_l(pal),
        "oz-stall2-roof-m.png": build_roof_m(pal),
        "oz-stall2-roof-r.png": build_roof_r(pal),
        "oz-stall2-bay-l.png": build_bay_l(pal),
        "oz-stall2-bay-m.png": build_bay_m(pal),
        "oz-stall2-bay-r.png": build_bay_r(pal),
        "oz-stall2-ov-talismans.png": build_ov_talismans(pal),
        "oz-stall2-ov-rations.png": build_ov_rations(pal),
        "oz-stall2-ov-hardware.png": build_ov_hardware(pal),
        "oz-stall2-ov-wetmarket.png": build_ov_wetmarket(pal),
        "oz-stall2-seat-crates.png": build_seat_crates(pal),
    }

    if len(parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(parts)}")

    print(f"Loaded locked palette '{pal.name}' ({len(pal.allowed_rgb)} colors)")
    print("-" * 108)

    for fname, arr in parts.items():
        out_path = PARTS_DIR / fname
        im = Image.fromarray(arr, mode="RGBA")
        im.save(out_path)
        rep = verify_part_image(out_path, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"[PART] {fname:28s} | ok={str(rep.ok):5s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:4.1f}%) | "
            f"cols={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"blk={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise ValueError(f"Verification failed for {out_path}: {rep.errors}")

    print("-" * 108)
    for ov_name in (
        "oz-stall2-ov-talismans.png",
        "oz-stall2-ov-rations.png",
        "oz-stall2-ov-hardware.png",
        "oz-stall2-ov-wetmarket.png",
    ):
        tr = check_overlay_rules(ov_name, parts[ov_name])
        print(f"[OVERLAY] {ov_name:28s} | transparent={tr * 100:.1f}% (>=45.0%) | eave(0..8) & counter(11..18) aligned")

    print("-" * 108)
    check_seam(parts["oz-stall2-roof-l.png"], 15, parts["oz-stall2-roof-m.png"], 0, "roof-l[15] == roof-m[0]")
    check_seam(parts["oz-stall2-roof-m.png"], 15, parts["oz-stall2-roof-m.png"], 0, "roof-m[15] == roof-m[0]")
    check_seam(parts["oz-stall2-roof-m.png"], 15, parts["oz-stall2-roof-r.png"], 0, "roof-m[15] == roof-r[0]")
    check_seam(parts["oz-stall2-bay-l.png"], 15, parts["oz-stall2-bay-m.png"], 0, "bay-l[15]  == bay-m[0]")
    check_seam(parts["oz-stall2-bay-m.png"], 15, parts["oz-stall2-bay-m.png"], 0, "bay-m[15]  == bay-m[0]")
    check_seam(parts["oz-stall2-bay-m.png"], 15, parts["oz-stall2-bay-r.png"], 0, "bay-m[15]  == bay-r[0]")

    preview_path = OUT_ROOT / "preview_4x.png"
    render_preview_4x(parts, pal, preview_path)
    prev_rep = verify_part_image(preview_path, pal)
    print("-" * 108)
    print(
        f"[PREVIEW] {preview_path.name:25s} | ok={str(prev_rep.ok):5s} | "
        f"{prev_rep.width}x{prev_rep.height} | pv={prev_rep.palette_violations} "
        f"av={prev_rep.alpha_violations} blk={prev_rep.pure_black_pixels} "
        f"dark0={prev_rep.interior_dark0_ratio:.3f}"
    )
    if (
        not prev_rep.ok
        or prev_rep.palette_violations != 0
        or prev_rep.alpha_violations != 0
        or prev_rep.pure_black_pixels != 0
    ):
        raise ValueError(f"Preview verification failed: {prev_rep.errors}")


if __name__ == "__main__":
    main()
