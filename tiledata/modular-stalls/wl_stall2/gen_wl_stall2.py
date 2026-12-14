#!/usr/bin/env python3
"""Generate the complete 11-part 2-Layer Modular Stall Kit for wasteland_ruins (wl_stall2).

Outputs (inside the target scratch directory only):
  - parts/wl-stall2-roof-l.png    (16x16)
  - parts/wl-stall2-roof-m.png    (16x16)
  - parts/wl-stall2-roof-r.png    (16x16)
  - parts/wl-stall2-bay-l.png     (16x32)
  - parts/wl-stall2-bay-m.png     (16x32)
  - parts/wl-stall2-bay-r.png     (16x32)
  - parts/wl-stall2-ov-scrap.png  (16x32)
  - parts/wl-stall2-ov-water.png  (16x32)
  - parts/wl-stall2-ov-ammo.png   (16x32)
  - parts/wl-stall2-ov-meds.png   (16x32)
  - parts/wl-stall2-seat-drum.png (32x32)
  - preview_4x.png                (768x400, 4x nearest-neighbor composite preview)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "wasteland-ruins.json"
OUT_ROOT = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2c_draw/wl_stall2"
)
PARTS_DIR = OUT_ROOT / "parts"

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def new_canvas(w: int, h: int) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def px(arr: np.ndarray, x: int, y: int, rgb: RGB) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h:
        arr[y, x, 0] = rgb[0]
        arr[y, x, 1] = rgb[1]
        arr[y, x, 2] = rgb[2]
        arr[y, x, 3] = 255


def hline(arr: np.ndarray, x0: int, x1: int, y: int, rgb: RGB) -> None:
    for x in range(x0, x1 + 1):
        px(arr, x, y, rgb)


def vline(arr: np.ndarray, x: int, y0: int, y1: int, rgb: RGB) -> None:
    for y in range(y0, y1 + 1):
        px(arr, x, y, rgb)


def rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, rgb: RGB) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(arr, x, y, rgb)


def put_row(arr: np.ndarray, y: int, mapping: dict[int, RGB]) -> None:
    for x, rgb in mapping.items():
        px(arr, x, y, rgb)


# ---------------------------------------------------------------------------
# 1. Structural Canopy Roof (16x16): corrugated rusted sheet-metal + 0-deg beam + faded olive tarp
# ---------------------------------------------------------------------------


def roof_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """Periodic 4px corrugated rusted sheet-metal canopy + 0-degree horizontal steel beam
    + faded olive military canvas tarp edge.

    4px phase:
      x % 4 in (0, 3) -> sheet base (ensures col[0] == col[15] pixel-for-pixel!)
      x % 4 == 1      -> rusted corrugation trough
      x % 4 == 2      -> NW-lit raised corrugation rib crest
    """
    R = pal.ramps
    phase = x % 4

    def rgba(c: RGB) -> RGBA:
        return (c[0], c[1], c[2], 255)

    if y < 2:
        return TRANSPARENT
    if y == 2:
        # 0-degree horizontal north ridge silhouette outline
        return rgba(R["kuro"][0])
    if y == 3:
        # 0-degree horizontal welded I-beam header pipe (gunmetal + oxidized rust spots)
        if phase == 1:
            return rgba(R["cha"][4])
        if phase == 2:
            return rgba(R["steel"][5])
        return rgba(R["steel"][4])
    if y == 4:
        # Under-beam clamp shadow & rusted bolt line
        if phase == 1:
            return rgba(R["kuro"][1])
        if phase == 2:
            return rgba(R["cha"][4])
        return rgba(R["cha"][2])

    # Upper corrugated galvanized/rusted sheet slope (y=5..7)
    if y == 5:
        if phase == 1:
            return rgba(R["ibushi"][2])
        if phase == 2:
            return rgba(R["ibushi"][6])
        return rgba(R["ibushi"][4])
    if y == 6:
        if phase == 1:
            return rgba(R["cha"][2])
        if phase == 2:
            return rgba(R["ibushi"][5])
        return rgba(R["ibushi"][3])
    if y == 7:
        if phase == 1:
            return rgba(R["cha"][2])
        if phase == 2:
            return rgba(R["cha"][5])
        return rgba(R["ibushi"][3])

    # 0-degree horizontal sheet-metal overlap seam across canopy (y=8)
    if y == 8:
        if phase == 1:
            return rgba(R["kuro"][1])
        if phase == 2:
            return rgba(R["cha"][4])
        return rgba(R["cha"][2])

    # Lower oxidized rust corrugated sheet slope (y=9..11)
    if y == 9:
        if phase == 1:
            return rgba(R["cha"][2])
        if phase == 2:
            return rgba(R["cha"][6])
        return rgba(R["cha"][4])
    if y == 10:
        if phase == 1:
            return rgba(R["aka"][2])
        if phase == 2:
            return rgba(R["aka"][5])
        return rgba(R["cha"][3])
    if y == 11:
        if phase == 1:
            return rgba(R["kuro"][2])
        if phase == 2:
            return rgba(R["ibushi"][4])
        return rgba(R["cha"][2])

    # Grommet & rope-lashing strip fastening the faded olive tarp valance (y=12)
    if y == 12:
        if phase == 2:
            return rgba(R["yellow"][3])  # khaki rope lashing knot
        if phase == 1:
            return rgba(R["kuro"][1])
        return rgba(R["midori"][1])

    # Faded olive military canvas tarp valance (y=13..14)
    if y == 13:
        if phase == 2:
            return rgba(R["midori"][5])
        if phase == 1:
            return rgba(R["midori"][3])
        return rgba(R["midori"][4])
    if y == 14:
        if phase == 2:
            return rgba(R["midori"][4])
        if phase == 1:
            return rgba(R["midori"][2])
        return rgba(R["midori"][3])

    # Hemmed dark olive tarp bottom drip edge (y=15)
    if phase == 2:
        return rgba(R["midori"][1])
    return rgba(R["kuro"][0])


def build_roof_l(pal: LoadedPalette) -> np.ndarray:
    """16x16 Left canopy end (x=0 transparent, x=1..15 solid, rebar barge strut + riveted tin patch)."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(1, 16):
            c[y, x] = roof_core_pixel(pal, x, y)

    # Strictly vertical left outer silhouette at x=1
    vline(c, 1, 2, 15, R["kuro"][0])

    # Left welded steel rebar / angle-iron eave strut (x=2..3, y=2..11)
    px(c, 2, 2, R["kuro"][0])
    px(c, 3, 2, R["kuro"][0])
    px(c, 2, 3, R["steel"][6])
    px(c, 3, 3, R["steel"][4])
    for y in range(4, 12):
        # Ribbed rebar texture alternating steel & rust on NW-lit left edge
        px(c, 2, y, R["steel"][5] if y % 2 == 0 else R["cha"][5])
        px(c, 3, y, R["cha"][2] if y != 8 else R["kuro"][1])
    px(c, 3, 5, R["aka"][4])   # weld bead spot
    px(c, 3, 10, R["aka"][4])  # weld bead spot

    # Left olive tarp corner tie-down knot & frayed canvas trim (x=2..4, y=12..15)
    px(c, 2, 12, R["yellow"][4])
    px(c, 3, 12, R["yellow"][3])
    px(c, 2, 13, R["midori"][5])
    px(c, 3, 13, R["midori"][4])
    px(c, 2, 14, R["midori"][3])
    px(c, 3, 14, R["midori"][2])
    px(c, 4, 14, R["moss"][2])
    hline(c, 2, 4, 15, R["kuro"][0])

    # Riveted galvanized scrap-metal patch welded over corrugated roof (x=6..11, y=5..8)
    rect(c, 6, 5, 11, 7, R["ibushi"][5])
    hline(c, 6, 11, 5, R["steel"][6])  # NW top bevel highlight
    vline(c, 6, 5, 7, R["steel"][6])   # NW left bevel highlight
    vline(c, 11, 6, 7, R["ibushi"][3])
    px(c, 7, 6, R["kuro"][2])          # rivet
    px(c, 10, 6, R["kuro"][2])         # rivet
    px(c, 8, 7, R["cha"][4])           # rust streak across patch
    px(c, 9, 7, R["cha"][3])
    hline(c, 6, 11, 8, R["cha"][1])    # patch lap shadow

    return c


def build_roof_m(pal: LoadedPalette) -> np.ndarray:
    """16x16 Seamless middle canopy (x=0..15 full width; x=0..2 and x=13..15 untouched core)."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(0, 16):
            c[y, x] = roof_core_pixel(pal, x, y)

    # Oxidized rust/copper scrap sheet patch riveted across center (x=5..10, y=6..10)
    rect(c, 5, 6, 10, 9, R["cha"][5])
    hline(c, 5, 10, 6, R["cha"][6])
    vline(c, 5, 6, 9, R["aka"][5])
    vline(c, 10, 7, 9, R["cha"][3])
    hline(c, 5, 10, 10, R["cha"][2])   # under-patch shadow seam
    # Corner rivets & diagonal rust oxidation detail
    px(c, 6, 7, R["steel"][5])
    px(c, 9, 7, R["kuro"][2])
    px(c, 7, 8, R["aka"][4])
    px(c, 8, 8, R["aka"][3])
    px(c, 6, 9, R["kuro"][2])
    px(c, 9, 9, R["steel"][4])

    # Beam weld collar at x=7..8, y=3..4
    px(c, 7, 3, R["steel"][6])
    px(c, 8, 3, R["cha"][3])
    px(c, 7, 4, R["cha"][3])

    # Stitched sun-bleached khaki canvas patch on olive tarp edge (x=7..10, y=13..14)
    px(c, 7, 13, R["yellow"][4])
    px(c, 8, 13, R["yellow"][3])
    px(c, 9, 13, R["moss"][4])
    px(c, 7, 14, R["yellow"][3])
    px(c, 8, 14, R["yellow"][2])
    px(c, 9, 14, R["midori"][2])

    return c


def build_roof_r(pal: LoadedPalette) -> np.ndarray:
    """16x16 Right canopy end (x=0..14 solid, x=15 transparent; x=0..2 untouched core)."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(0, 15):
            c[y, x] = roof_core_pixel(pal, x, y)

    # Strictly vertical right outer silhouette at x=14
    vline(c, 14, 2, 15, R["kuro"][0])

    # Salvaged gunmetal road-sign patch on lower-middle slope (x=4..9, y=8..11)
    rect(c, 4, 8, 9, 10, R["steel"][3])
    hline(c, 4, 9, 8, R["steel"][5])
    px(c, 5, 9, R["yellow"][4])  # faded highway sign stripe remnant
    px(c, 6, 9, R["yellow"][4])
    px(c, 7, 9, R["cha"][4])
    px(c, 4, 10, R["steel"][4])
    px(c, 8, 10, R["kuro"][2])
    hline(c, 4, 9, 11, R["kuro"][2])

    # Shaded right welded rebar eave strut (x=12..13, y=2..11)
    px(c, 12, 2, R["kuro"][0])
    px(c, 13, 2, R["kuro"][0])
    px(c, 12, 3, R["steel"][3])
    px(c, 13, 3, R["steel"][2])
    for y in range(4, 12):
        px(c, 12, y, R["steel"][3] if y % 2 == 0 else R["cha"][3])
        px(c, 13, y, R["kuro"][2] if y % 2 == 0 else R["cha"][2])
    px(c, 12, 6, R["aka"][3])
    px(c, 12, 10, R["aka"][3])

    # Shaded right tarp corner & tie-down (x=11..13, y=12..15)
    px(c, 12, 12, R["yellow"][2])
    px(c, 13, 12, R["kuro"][1])
    px(c, 11, 13, R["midori"][3])
    px(c, 12, 13, R["midori"][2])
    px(c, 13, 13, R["midori"][1])
    px(c, 11, 14, R["midori"][2])
    px(c, 12, 14, R["midori"][1])
    px(c, 13, 14, R["midori"][1])
    hline(c, 11, 13, 15, R["kuro"][0])

    return c


# ---------------------------------------------------------------------------
# 2. Structural Bays (16x32): welded steel rebar posts + scrap-metal plate & cut oil-drum counter
# ---------------------------------------------------------------------------


def bay_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """Seamless 4px-periodic base pattern for 16x32 wasteland barter bay.

    col[0] (phase 0) and col[15] (phase 3) are both `base`, guaranteeing
    exact pixel-for-pixel seam equality across bay-l -> bay-m -> bay-m -> bay-r.
    """
    R = pal.ramps
    phase = x % 4

    def rgba(c: RGB) -> RGBA:
        return (c[0], c[1], c[2], 255)

    # y=0..1: Canopy & olive-tarp cast shadow
    if y == 0:
        return rgba(R["kuro"][0])
    if y == 1:
        return rgba(R["midori"][0] if phase in (1, 2) else R["kuro"][1])

    # y=2..13: Dark recessed scrapyard booth back wall (low-contrast, non-dark0 ramps)
    if y == 2:
        return rgba(R["kuro"][1])
    if y in (3, 4, 5, 6):
        if phase == 1 and y >= 4:
            return rgba(R["ibushi"][0])
        return rgba(R["asphalt"][1])
    if y == 7:
        # Welded rusted angle-iron interior cross-bar
        return rgba(R["cha"][2] if phase != 2 else R["steel"][2])
    if y == 8:
        return rgba(R["kuro"][1])
    if y in (9, 10, 11, 12):
        if y >= 11:
            return rgba(R["soil"][0] if phase != 1 else R["ibushi"][0])
        return rgba(R["asphalt"][1])
    if y == 13:
        return rgba(R["kuro"][1])

    # y=14..18: Salvaged scrap-metal plate counter top
    if y == 14:
        # Welded dark steel back curb
        return rgba(R["cha"][2] if phase == 1 else R["kuro"][2])
    if y == 15:
        return rgba(R["steel"][4] if phase == 1 else R["ibushi"][5])
    if y == 16:
        return rgba(R["ibushi"][5] if phase == 2 else R["steel"][4])
    if y == 17:
        return rgba(R["cha"][3] if phase == 1 else R["ibushi"][3])
    if y == 18:
        # Welded front angle-iron counter lip (col[0] and col[15] both ibushi[5])
        if phase == 2:
            return rgba(R["steel"][6])
        if phase == 1:
            return rgba(R["cha"][5])
        return rgba(R["ibushi"][5])

    # y=19..29: Welded Cut Oil-Drum Counter Apron (col[0] & col[15] form vertical welded drum-join flange)
    if y == 19:
        # Upper rolled oil-drum chime under counter lip
        return rgba(R["kuro"][1] if phase in (0, 3) else R["cha"][2])
    if y in (20, 21):
        return rgba(R["steel"][2] if phase in (0, 3) else R["cha"][3])
    if y == 22:
        # Stamped oil-drum rolling hoop #1 highlight
        return rgba(R["steel"][3] if phase in (0, 3) else R["cha"][5])
    if y == 23:
        # Rolling hoop #1 under-shadow
        return rgba(R["kuro"][1] if phase in (0, 3) else R["cha"][2])
    if y in (24, 25):
        return rgba(R["cha"][2] if phase in (0, 3) else R["cha"][3])
    if y == 26:
        # Stamped oil-drum rolling hoop #2 highlight
        return rgba(R["steel"][3] if phase in (0, 3) else R["cha"][5])
    if y == 27:
        # Rolling hoop #2 under-shadow
        return rgba(R["kuro"][1] if phase in (0, 3) else R["cha"][1])
    if y == 28:
        return rgba(R["kuro"][2] if phase in (0, 3) else R["cha"][2])
    if y == 29:
        # Bottom rolled oil-drum chime rim
        return rgba(R["steel"][2] if phase in (0, 3) else R["steel"][3])

    # y=30..31: Grounded contact crevice & crisp ground shadow
    if y == 30:
        return rgba(R["asphalt"][0])
    return rgba(R["kuro"][0])


def _paint_cut_drum_shell(c: np.ndarray, pal: LoadedPalette, x0: int, x1: int, variant: str) -> None:
    """Paint a curved 3/4 half-cut 55-gallon rusted oil-drum shell across x0..x1, y=19..29.

    Never touches x=0 or x=15 when x0 >= 1 and x1 <= 14, preserving exact bay seams.
    """
    R = pal.ramps
    w = x1 - x0 + 1
    for i, x in enumerate(range(x0, x1 + 1)):
        # Normalized horizontal cylinder coordinate t in [0, 1]
        t = i / max(1, w - 1)
        if t < 0.09:
            body_hi, body_lo, rib_hi, rib_lo, rim_c = (
                R["cha"][4],
                R["cha"][3],
                R["steel"][5],
                R["cha"][2],
                R["steel"][4],
            )
        elif t < 0.45:
            # Wide NW-lit oxidized rust & salvaged drum highlight zone
            body_hi, body_lo, rib_hi, rib_lo, rim_c = (
                R["aka"][5],
                R["cha"][5],
                R["cha"][6],
                R["cha"][2],
                R["steel"][5],
            )
        elif t < 0.78:
            body_hi, body_lo, rib_hi, rib_lo, rim_c = (
                R["cha"][4],
                R["cha"][3],
                R["cha"][5],
                R["cha"][2],
                R["steel"][4],
            )
        elif t < 0.92:
            body_hi, body_lo, rib_hi, rib_lo, rim_c = (
                R["cha"][3],
                R["cha"][2],
                R["cha"][4],
                R["kuro"][1],
                R["steel"][3],
            )
        else:
            # Right cylinder edge with subtle metallic bounce beside weld seam
            body_hi, body_lo, rib_hi, rib_lo, rim_c = (
                R["steel"][3],
                R["kuro"][2],
                R["steel"][4],
                R["kuro"][1],
                R["steel"][2],
            )

        # Subtle 1px cylindrical curvature sag in center columns
        sag = 1 if 0.22 <= t <= 0.78 else 0

        px(c, x, 19, R["kuro"][1] if t > 0.65 else R["cha"][2])
        px(c, x, 20, body_hi)
        px(c, x, 21, body_hi if sag == 0 else body_lo)

        # Rolling rib #1
        px(c, x, 21 + sag, body_hi)
        px(c, x, 22 + sag, rib_hi)
        px(c, x, 23 + sag, rib_lo)

        # Center drum belly between ribs
        for by in range(24 + sag, 26 + sag):
            px(c, x, by, body_lo)

        # Rolling rib #2
        px(c, x, 26 + sag, rib_hi)
        px(c, x, 27 + sag, rib_lo)

        if 28 + sag <= 28:
            px(c, x, 28, body_lo)
        # Rolled bottom steel drum chime at y=29
        px(c, x, 29, rim_c)

    # Faded painted stencil band / peeling olive or blue drum paint remnant in center belly
    mid_x = (x0 + x1) // 2
    if variant == "center":
        for sx in range(x0 + 2, x1 - 2):
            px(c, sx, 24, R["midori"][3] if sx <= mid_x else R["midori"][2])
        px(c, mid_x - 1, 25, R["yellow"][4])
        px(c, mid_x + 1, 25, R["yellow"][3])
    elif variant == "left":
        for sx in range(x0 + 2, min(x1 - 1, x0 + 6)):
            px(c, sx, 24, R["tile"][3])
        px(c, x0 + 3, 25, R["yellow"][4])
    elif variant == "right":
        for sx in range(max(x0 + 1, x1 - 5), x1 - 1):
            px(c, sx, 24, R["yellow"][2])
        px(c, x1 - 4, 25, R["aka"][4])


def build_bay_l(pal: LoadedPalette) -> np.ndarray:
    """16x32 Left bay: x=0 transparent, x=1..3 welded steel rebar post, x=4..14 cut oil-drum counter."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(0, 32):
        for x in range(1, 16):
            c[y, x] = bay_core_pixel(pal, x, y)

    # Paint left cut oil-drum half-shell at x=4..14 (leaving x=15 untouched bay_core_pixel!)
    _paint_cut_drum_shell(c, pal, 4, 14, "left")

    # Scrap-metal plate counter patch & weld rivets on left bay (x=4..13, y=15..18)
    hline(c, 5, 10, 15, R["steel"][6])
    hline(c, 6, 11, 16, R["ibushi"][5])
    px(c, 5, 16, R["kuro"][2])
    px(c, 11, 16, R["cha"][4])
    px(c, 12, 17, R["cha"][3])
    hline(c, 4, 9, 18, R["steel"][6])

    # Outer vertical dark outline at x=1
    vline(c, 1, 0, 30, R["kuro"][0])
    px(c, 1, 31, R["asphalt"][0])

    # Welded twin steel rebar corner post (x=2..3, y=0..30)
    px(c, 2, 0, R["kuro"][0])
    px(c, 3, 0, R["kuro"][0])
    for y in range(1, 14):
        px(c, 2, y, R["steel"][5] if y % 2 == 1 else R["cha"][4])
        px(c, 3, y, R["cha"][3] if y % 2 == 1 else R["kuro"][2])
        px(c, 4, y, R["kuro"][1])
    for wy in (4, 10):
        px(c, 2, wy, R["steel"][6])
        px(c, 3, wy, R["aka"][4])

    # Counter left welded steel end-plate (x=2..3, y=14..18)
    px(c, 2, 14, R["cha"][3])
    px(c, 3, 14, R["kuro"][2])
    vline(c, 2, 15, 17, R["steel"][6])
    vline(c, 3, 15, 17, R["ibushi"][5])
    px(c, 2, 18, R["white"][5])
    px(c, 3, 18, R["steel"][6])

    # Lower rebar post continuing down beside cut oil-drum apron (x=2..3, y=19..30)
    for y in range(19, 29):
        px(c, 2, y, R["steel"][4] if y % 2 == 1 else R["cha"][4])
        px(c, 3, y, R["cha"][2] if y % 2 == 1 else R["kuro"][2])
    for wy in (21, 26):
        px(c, 2, wy, R["steel"][5])
        px(c, 3, wy, R["aka"][4])
    px(c, 2, 29, R["steel"][5])
    px(c, 3, 29, R["steel"][3])
    px(c, 2, 30, R["kuro"][2])
    px(c, 3, 30, R["kuro"][1])

    return c


def build_bay_m(pal: LoadedPalette) -> np.ndarray:
    """16x32 Seamless middle bay: x=0 and x=15 untouched bay_core_pixel; x=1..14 cut oil-drum shell."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(0, 32):
        for x in range(0, 16):
            c[y, x] = bay_core_pixel(pal, x, y)

    # Paint full 14px-wide cut 55-gallon oil-drum shell across x=1..14
    _paint_cut_drum_shell(c, pal, 1, 14, "center")

    # Subtle recessed scrap-wall vertical weld seam & hanging hook eyes (low-contrast)
    vline(c, 8, 2, 6, R["kuro"][1])
    vline(c, 8, 9, 12, R["kuro"][1])
    px(c, 7, 7, R["cha"][3])
    px(c, 4, 4, R["ibushi"][1])
    px(c, 11, 10, R["cha"][1])

    # Patched scrap-metal counter deck plates & rivets (x=2..13, y=15..18; x=0 & x=15 untouched!)
    hline(c, 2, 6, 15, R["steel"][6])
    vline(c, 8, 15, 17, R["cha"][3])
    px(c, 7, 15, R["kuro"][2])
    px(c, 9, 16, R["steel"][6])
    hline(c, 10, 13, 16, R["ibushi"][5])
    px(c, 12, 17, R["cha"][4])
    hline(c, 3, 6, 18, R["steel"][6])

    return c


def build_bay_r(pal: LoadedPalette) -> np.ndarray:
    """16x32 Right bay: x=0 untouched bay_core_pixel, x=1..11 cut oil-drum shell, x=12..14 rebar post, x=15 transparent."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(0, 32):
        for x in range(0, 15):
            c[y, x] = bay_core_pixel(pal, x, y)

    # Paint right cut oil-drum half-shell at x=1..11 (leaving x=0 untouched!)
    _paint_cut_drum_shell(c, pal, 1, 11, "right")

    # Scrap-metal counter plate details on right bay (x=2..11, y=15..18)
    hline(c, 2, 6, 15, R["steel"][6])
    px(c, 7, 16, R["cha"][4])
    px(c, 8, 16, R["cha"][3])
    hline(c, 3, 7, 18, R["steel"][6])

    # Outer vertical dark outline at x=14
    vline(c, 14, 0, 30, R["kuro"][0])
    px(c, 14, 31, R["asphalt"][0])

    # Shaded right welded twin rebar post (x=12..13, y=0..30)
    px(c, 12, 0, R["kuro"][0])
    px(c, 13, 0, R["kuro"][0])
    for y in range(1, 14):
        px(c, 11, y, R["kuro"][1])
        px(c, 12, y, R["steel"][3] if y % 2 == 1 else R["cha"][3])
        px(c, 13, y, R["kuro"][2] if y % 2 == 1 else R["cha"][1])
    for wy in (4, 10):
        px(c, 12, wy, R["steel"][4])
        px(c, 13, wy, R["aka"][3])

    # Shaded right counter end-plate (x=12..13, y=14..18)
    px(c, 12, 14, R["kuro"][2])
    px(c, 13, 14, R["kuro"][1])
    vline(c, 12, 15, 17, R["ibushi"][4])
    vline(c, 13, 15, 17, R["steel"][3])
    px(c, 12, 18, R["steel"][5])
    px(c, 13, 18, R["steel"][3])

    # Lower shaded rebar post (x=12..13, y=19..30)
    for y in range(19, 29):
        px(c, 12, y, R["steel"][3] if y % 2 == 1 else R["cha"][3])
        px(c, 13, y, R["kuro"][2] if y % 2 == 1 else R["cha"][1])
    for wy in (21, 26):
        px(c, 12, wy, R["steel"][4])
        px(c, 13, wy, R["aka"][3])
    px(c, 12, 29, R["steel"][3])
    px(c, 13, 29, R["steel"][2])
    px(c, 12, 30, R["kuro"][1])
    px(c, 13, 30, R["kuro"][1])

    return c


# ---------------------------------------------------------------------------
# 3. Four Transparent Upper Overlays (16x32)
#    Aligned strictly to eave (y=0..8) and counter (y=11..18), >=45% transparent,
#    x in 3..12 for y<=13 and x in 2..13 for y in 14..17 so rebar posts stay clear!
# ---------------------------------------------------------------------------


def build_ov_scrap(pal: LoadedPalette) -> np.ndarray:
    """16x32 upper overlay: hanging tire-strip sign + car battery, salvaged gears, heavy wrench, circuit boards."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # EAVE (y=1..6, x=3..12): Hanging salvaged tire-strip sign w/ sun-bleached rubber tread lugs & brass gear emblem
    put_row(c, 1, {4: R["steel"][5], 11: R["steel"][4]})
    put_row(
        c,
        2,
        {
            3: R["kuro"][4],
            4: R["ibushi"][4],
            5: R["kuro"][2],
            6: R["ibushi"][4],
            7: R["kuro"][3],
            8: R["ibushi"][4],
            9: R["kuro"][2],
            10: R["ibushi"][3],
            11: R["kuro"][3],
            12: R["kuro"][2],
        },
    )
    put_row(
        c,
        3,
        {
            3: R["ibushi"][4],
            4: R["kuro"][2],
            5: R["cha"][5],
            6: R["cha"][6],
            7: R["yellow"][5],
            8: R["cha"][6],
            9: R["cha"][5],
            10: R["cha"][4],
            11: R["kuro"][2],
            12: R["kuro"][4],
        },
    )
    put_row(
        c,
        4,
        {
            3: R["kuro"][3],
            4: R["kuro"][4],
            5: R["cha"][4],
            6: R["yellow"][5],
            7: R["kuro"][1],
            8: R["yellow"][4],
            9: R["white"][5],
            10: R["cha"][3],
            11: R["kuro"][3],
            12: R["kuro"][2],
        },
    )
    put_row(
        c,
        5,
        {
            3: R["ibushi"][3],
            4: R["kuro"][2],
            5: R["cha"][4],
            6: R["cha"][5],
            7: R["yellow"][4],
            8: R["cha"][4],
            9: R["cha"][3],
            10: R["steel"][5],
            11: R["kuro"][2],
            12: R["kuro"][3],
        },
    )
    put_row(
        c,
        6,
        {
            4: R["kuro"][3],
            5: R["kuro"][4],
            6: R["kuro"][2],
            7: R["kuro"][4],
            8: R["kuro"][2],
            9: R["kuro"][4],
            10: R["kuro"][2],
            11: R["kuro"][3],
        },
    )

    # COUNTER (y=11..17): Car battery (left) + salvaged gears & heavy wrench (center) + green circuit boards (right)
    put_row(c, 11, {7: R["cha"][6], 8: R["steel"][5]})
    put_row(
        c,
        12,
        {
            3: R["red"][5],    # (+) red battery terminal
            5: R["blue"][5],   # (-) blue battery terminal
            6: R["cha"][5],
            7: R["cha"][7],
            8: R["kuro"][2],
            9: R["steel"][6],
            11: R["green"][5], # standing green PCB top
            12: R["cha"][6],
        },
    )
    put_row(
        c,
        13,
        {
            3: R["steel"][4],
            4: R["steel"][5],
            5: R["steel"][3],
            6: R["cha"][6],
            7: R["cha"][5],
            8: R["steel"][5],
            9: R["steel"][4],
            10: R["green"][4],
            11: R["yellow"][5],
            12: R["green"][3],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["kuro"][3],
            3: R["kuro"][2],
            4: R["yellow"][4],
            5: R["kuro"][2],
            6: R["white"][5],  # heavy wrench open C-jaw upper prong
            7: R["cha"][4],
            8: R["steel"][6],
            9: R["steel"][5],
            10: R["green"][4],
            11: R["kuro"][2],
            12: R["cha"][6],
            13: R["green"][2],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["kuro"][2],
            3: R["red"][3],
            4: R["yellow"][3],
            5: R["kuro"][1],
            6: R["steel"][5],  # heavy wrench C-jaw lower prong
            7: R["steel"][6],
            8: R["steel"][4],
            9: R["white"][5],
            10: R["steel"][4],
            11: R["green"][3],
            12: R["yellow"][4],
            13: R["green"][1],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["kuro"][2],
            3: R["kuro"][2],
            4: R["kuro"][1],
            5: R["kuro"][1],
            7: R["cha"][3],
            8: R["kuro"][2],
            9: R["steel"][3],
            10: R["kuro"][2],
            11: R["green"][2],
            12: R["cha"][4],
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["steel"][2],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["kuro"][2],
            10: R["steel"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


def build_ov_water(pal: LoadedPalette) -> np.ndarray:
    """16x32 upper overlay: hanging water-drop sign & metal canteens + blue/olive jerrycans & copper water filter."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # EAVE (y=1..6, x=3..12): Hanging water-drop board flanked by 2 hanging metal canteens
    put_row(c, 1, {4: R["yellow"][3], 7: R["steel"][4], 8: R["steel"][3], 11: R["yellow"][3]})
    put_row(
        c,
        2,
        {
            4: R["cha"][5],
            6: R["wood"][3],
            7: R["wood"][4],
            8: R["wood"][4],
            9: R["wood"][2],
            11: R["cha"][5],
        },
    )
    put_row(
        c,
        3,
        {
            3: R["steel"][5],
            4: R["steel"][6],
            5: R["steel"][3],
            6: R["wood"][4],
            7: R["blue"][5],
            8: R["blue"][4],
            9: R["wood"][2],
            10: R["moss"][4],
            11: R["steel"][5],
            12: R["moss"][2],
        },
    )
    put_row(
        c,
        4,
        {
            3: R["steel"][6],
            4: R["coolwhite"][4],
            5: R["steel"][3],
            6: R["wood"][3],
            7: R["glass"][6],
            8: R["blue"][4],
            9: R["wood"][2],
            10: R["moss"][4],
            11: R["moss"][3],
            12: R["steel"][2],
        },
    )
    put_row(
        c,
        5,
        {
            3: R["steel"][4],
            4: R["steel"][3],
            5: R["kuro"][2],
            6: R["wood"][2],
            7: R["blue"][4],
            8: R["blue"][3],
            9: R["wood"][1],
            10: R["steel"][4],
            11: R["steel"][3],
            12: R["kuro"][2],
        },
    )
    put_row(
        c,
        6,
        {
            4: R["kuro"][2],
            6: R["kuro"][2],
            7: R["wood"][2],
            8: R["wood"][2],
            9: R["kuro"][1],
            11: R["kuro"][2],
        },
    )

    # COUNTER (y=11..17): Blue plastic jerrycan (left) + Copper water filter (center) + Olive plastic jerrycan (right)
    put_row(
        c,
        11,
        {
            3: R["red"][4],
            4: R["blue"][5],
            7: R["cha"][7],
            8: R["cha"][5],
        },
    )
    put_row(
        c,
        12,
        {
            3: R["blue"][5],
            4: R["blue"][3],
            5: R["blue"][4],
            6: R["cha"][6],
            7: R["aka"][6],
            8: R["cha"][5],
            9: R["cha"][3],
            10: R["yellow"][4],
            11: R["midori"][5],
            12: R["midori"][4],
        },
    )
    put_row(
        c,
        13,
        {
            3: R["blue"][5],
            4: R["blue"][5],
            5: R["blue"][3],
            6: R["cha"][5],
            7: R["glass"][6],
            8: R["blue"][4],
            9: R["cha"][3],
            10: R["midori"][5],
            11: R["midori"][4],
            12: R["midori"][3],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["blue"][4],
            3: R["blue"][5],
            4: R["blue"][2],
            5: R["blue"][3],
            6: R["aka"][5],
            7: R["glass"][5],
            8: R["glass"][3],
            9: R["cha"][3],
            10: R["midori"][4],
            11: R["midori"][5],
            12: R["midori"][2],
            13: R["midori"][3],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["blue"][4],
            3: R["blue"][2],
            4: R["blue"][4],
            5: R["blue"][2],
            6: R["cha"][5],
            7: R["cha"][6],
            8: R["yellow"][5],
            9: R["cha"][2],
            10: R["midori"][4],
            11: R["midori"][2],
            12: R["midori"][4],
            13: R["midori"][2],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["blue"][3],
            3: R["blue"][3],
            4: R["blue"][2],
            5: R["blue"][1],
            6: R["cha"][4],
            7: R["cha"][3],
            8: R["cha"][2],
            9: R["kuro"][2],
            10: R["midori"][3],
            11: R["midori"][2],
            12: R["midori"][2],
            13: R["midori"][1],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][2],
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


def build_ov_ammo(pal: LoadedPalette) -> np.ndarray:
    """16x32 upper overlay: hanging ordnance stencil board + olive military ammo crates, red flare tubes, duct-tape rolls."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # EAVE (y=1..5, x=3..12): Hanging olive military ordnance stencil plate
    put_row(c, 1, {4: R["steel"][4], 11: R["steel"][3]})
    put_row(
        c,
        2,
        {
            3: R["kuro"][2],
            4: R["midori"][4],
            5: R["midori"][4],
            6: R["midori"][3],
            7: R["midori"][4],
            8: R["midori"][3],
            9: R["midori"][3],
            10: R["red"][4],
            11: R["red"][3],
            12: R["kuro"][2],
        },
    )
    put_row(
        c,
        3,
        {
            3: R["midori"][3],
            4: R["midori"][1],
            5: R["yellow"][5],
            6: R["midori"][1],
            7: R["yellow"][5],
            8: R["midori"][1],
            9: R["yellow"][4],
            10: R["midori"][1],
            11: R["red"][4],
            12: R["kuro"][1],
        },
    )
    put_row(
        c,
        4,
        {
            3: R["midori"][3],
            4: R["midori"][1],
            5: R["cha"][6],
            6: R["midori"][1],
            7: R["cha"][6],
            8: R["midori"][1],
            9: R["cha"][5],
            10: R["midori"][2],
            11: R["yellow"][4],
            12: R["kuro"][1],
        },
    )
    put_row(
        c,
        5,
        {
            3: R["kuro"][2],
            4: R["midori"][2],
            5: R["midori"][2],
            6: R["midori"][2],
            7: R["midori"][2],
            8: R["midori"][2],
            9: R["midori"][2],
            10: R["midori"][1],
            11: R["midori"][1],
            12: R["kuro"][1],
        },
    )

    # COUNTER (y=11..17): Olive military ammo crates (left) + Red flare tubes (center) + Duct-tape rolls (right)
    put_row(c, 11, {8: R["yellow"][5], 9: R["yellow"][4]})
    put_row(
        c,
        12,
        {
            3: R["midori"][5],
            4: R["midori"][5],
            5: R["midori"][4],
            6: R["steel"][5],
            7: R["yellow"][4],
            8: R["red"][5],
            9: R["red"][4],
        },
    )
    put_row(
        c,
        13,
        {
            3: R["midori"][5],
            4: R["yellow"][4],
            5: R["yellow"][3],
            6: R["midori"][3],
            7: R["red"][4],
            8: R["white"][5],
            9: R["red"][3],
            11: R["ibushi"][6],
            12: R["white"][5],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["midori"][4],
            3: R["steel"][5],
            4: R["midori"][3],
            5: R["steel"][4],
            6: R["midori"][2],
            7: R["red"][5],
            8: R["red"][4],
            9: R["white"][4],
            10: R["red"][3],
            11: R["ibushi"][5],
            12: R["cha"][3],
            13: R["ibushi"][4],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["midori"][3],
            3: R["midori"][3],
            4: R["yellow"][4],
            5: R["midori"][2],
            6: R["midori"][1],
            7: R["red"][4],
            8: R["red"][3],
            9: R["red"][3],
            10: R["red"][2],
            11: R["ibushi"][6],
            12: R["ibushi"][5],
            13: R["ibushi"][3],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["midori"][2],
            3: R["midori"][2],
            4: R["midori"][2],
            5: R["midori"][1],
            6: R["kuro"][2],
            7: R["kuro"][2],
            8: R["red"][2],
            9: R["kuro"][2],
            10: R["red"][2],
            11: R["ibushi"][4],
            12: R["ibushi"][3],
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["kuro"][2],
            10: R["steel"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


def build_ov_meds(pal: LoadedPalette) -> np.ndarray:
    """16x32 upper overlay: chipped enamel red-cross sign + scuffed white-and-red first-aid box, tin ration cans, glowing green stim vials."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # EAVE (y=1..6, x=4..11): Hanging chipped white enamel medical sign w/ bold red cross
    put_row(c, 1, {5: R["steel"][4], 10: R["steel"][3]})
    put_row(
        c,
        2,
        {
            4: R["cha"][4],
            5: R["white"][5],
            6: R["white"][6],
            7: R["red"][4],
            8: R["red"][3],
            9: R["white"][5],
            10: R["white"][4],
            11: R["kuro"][2],
        },
    )
    put_row(
        c,
        3,
        {
            4: R["white"][5],
            5: R["white"][6],
            6: R["red"][4],
            7: R["red"][4],
            8: R["red"][4],
            9: R["red"][3],
            10: R["white"][4],
            11: R["cream"][2],
        },
    )
    put_row(
        c,
        4,
        {
            4: R["white"][4],
            5: R["cream"][4],
            6: R["red"][4],
            7: R["red"][3],
            8: R["red"][3],
            9: R["red"][2],
            10: R["cream"][3],
            11: R["cha"][3],
        },
    )
    put_row(
        c,
        5,
        {
            4: R["cream"][3],
            5: R["white"][5],
            6: R["white"][4],
            7: R["red"][3],
            8: R["red"][2],
            9: R["cream"][4],
            10: R["cream"][3],
            11: R["kuro"][2],
        },
    )
    put_row(
        c,
        6,
        {
            5: R["kuro"][2],
            6: R["cha"][3],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["kuro"][2],
            10: R["kuro"][1],
        },
    )

    # COUNTER (y=11..17): Scuffed white-and-red first-aid box + tin ration cans + glowing green stim vials
    put_row(
        c,
        11,
        {
            3: R["steel"][4],
            4: R["steel"][5],
            11: R["steel"][6],
            12: R["steel"][5],
        },
    )
    put_row(
        c,
        12,
        {
            3: R["white"][6],
            4: R["white"][5],
            5: R["cream"][5],
            6: R["cha"][4],
            8: R["white"][5],
            9: R["ibushi"][5],
            11: R["green"][5],
            12: R["green"][5],
        },
    )
    put_row(
        c,
        13,
        {
            3: R["white"][5],
            4: R["red"][4],
            5: R["cream"][4],
            6: R["cream"][2],
            8: R["cha"][5],
            9: R["cha"][4],
            11: R["green"][5],
            12: R["foliage"][5],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["white"][5],
            3: R["red"][4],
            4: R["red"][4],
            5: R["red"][3],
            6: R["cream"][2],
            7: R["white"][5],
            8: R["ibushi"][5],
            9: R["white"][5],
            10: R["ibushi"][4],
            11: R["foliage"][6],
            12: R["green"][5],
            13: R["green"][4],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["cream"][3],
            3: R["white"][4],
            4: R["red"][3],
            5: R["cream"][3],
            6: R["cha"][3],
            7: R["midori"][4],
            8: R["steel"][3],
            9: R["ibushi"][5],
            10: R["steel"][3],
            11: R["green"][4],
            12: R["foliage"][5],
            13: R["green"][3],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["cream"][2],
            3: R["cream"][2],
            4: R["cream"][2],
            5: R["white"][2],
            6: R["kuro"][2],
            7: R["steel"][4],
            8: R["kuro"][2],
            9: R["steel"][4],
            10: R["kuro"][2],
            11: R["steel"][3],
            12: R["steel"][4],
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][2],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["steel"][2],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["kuro"][2],
            10: R["steel"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


# ---------------------------------------------------------------------------
# 4. Lower Courtyard Snap (32x32): wl-stall2-seat-drum.png
#    Rusted oil-drum barter table + two wooden ammo-crate stools + warm camp lantern + grounded contact shadow
# ---------------------------------------------------------------------------


def _draw_ammo_crate_stool(c: np.ndarray, pal: LoadedPalette, x0: int, y0: int, side: str) -> None:
    """Draw a 7x11 3/4 wooden military ammo-crate stool at x0..x0+6, y0..y0+10 + grounded shadow."""
    R = pal.ramps

    # Grounded contact & drop shadow (y0+10..y0+11, shifted +1px down-right)
    for sx in range(x0 + 1, x0 + 7):
        px(c, sx, y0 + 10, R["kuro"][0])
    for sx in range(x0 + 2, x0 + 7):
        px(c, sx, y0 + 11, R["asphalt"][0])

    # 3/4 Slatted wooden crate top seat plane (y0..y0+2, x0..x0+6)
    put_row(
        c,
        y0,
        {
            x0 + 1: R["steel"][4],
            x0 + 2: R["cedar"][5],
            x0 + 3: R["cedar"][5],
            x0 + 4: R["cedar"][4],
            x0 + 5: R["cedar"][4],
            x0 + 6: R["steel"][3],
        },
    )
    put_row(
        c,
        y0 + 1,
        {
            x0: R["cedar"][5],
            x0 + 1: R["floorwood"][4],
            x0 + 2: R["wood"][3],
            x0 + 3: R["floorwood"][4],
            x0 + 4: R["floorwood"][3],
            x0 + 5: R["floorwood"][3],
            x0 + 6: R["wood"][3],
        },
    )
    put_row(
        c,
        y0 + 2,
        {
            x0: R["steel"][5],
            x0 + 1: R["cedar"][5],
            x0 + 2: R["cedar"][4],
            x0 + 3: R["cedar"][4],
            x0 + 4: R["floorwood"][3],
            x0 + 5: R["steel"][4],
            x0 + 6: R["wood"][2],
        },
    )

    if side == "left":
        for dy in range(3, 10):
            y = y0 + dy
            for fx in range(x0, x0 + 5):
                if dy == 3 or dy == 6:
                    col = R["wood"][2]
                elif fx == x0 or fx == x0 + 4:
                    col = R["floorwood"][3]
                else:
                    col = R["floorwood"][2] if dy < 6 else R["wood"][3]
                px(c, fx, y, col)
            px(c, x0 + 5, y, R["wood"][2] if dy != 5 else R["yellow"][3])
            px(c, x0 + 6, y, R["wood"][1] if dy != 5 else R["yellow"][2])
        px(c, x0 + 1, y0 + 5, R["midori"][4])
        px(c, x0 + 2, y0 + 5, R["yellow"][4])
        px(c, x0 + 3, y0 + 5, R["midori"][3])
        px(c, x0, y0 + 9, R["steel"][3])
        px(c, x0 + 4, y0 + 9, R["steel"][2])
    else:
        for dy in range(3, 10):
            y = y0 + dy
            px(c, x0, y, R["floorwood"][3] if dy != 5 else R["yellow"][4])
            px(c, x0 + 1, y, R["wood"][3] if dy != 5 else R["yellow"][3])
            for fx in range(x0 + 2, x0 + 7):
                if dy == 3 or dy == 6:
                    col = R["wood"][2]
                elif fx == x0 + 2 or fx == x0 + 6:
                    col = R["wood"][3]
                else:
                    col = R["floorwood"][2] if dy < 6 else R["wood"][2]
                px(c, fx, y, col)
        px(c, x0 + 3, y0 + 5, R["midori"][3])
        px(c, x0 + 4, y0 + 5, R["yellow"][3])
        px(c, x0 + 5, y0 + 5, R["midori"][2])
        px(c, x0 + 2, y0 + 9, R["steel"][3])
        px(c, x0 + 6, y0 + 9, R["steel"][2])


def build_seat_drum(pal: LoadedPalette) -> np.ndarray:
    """32x32 lower courtyard snap: rusted oil-drum barter table + two wooden ammo-crate stools
    + warm camp lantern + grounded contact shadow.
    """
    R = pal.ramps
    c = new_canvas(32, 32)

    # 1. Flanking wooden ammo-crate stools: left at x=2..8 (y=14..25), right at x=23..29 (y=14..25)
    _draw_ammo_crate_stool(c, pal, x0=2, y0=14, side="left")
    _draw_ammo_crate_stool(c, pal, x0=23, y0=14, side="right")

    # 2. Central Oil-Drum Barter Table Grounded Contact & Cast Shadow (y=24..28, shifted +1px SE)
    shadow_rows = {
        24: (10, 22),
        25: (10, 23),
        26: (10, 23),
        27: (11, 22),
        28: (13, 20),
    }
    for sy, (sx0, sx1) in shadow_rows.items():
        for sx in range(sx0, sx1 + 1):
            is_rim = sy == 28 or sx in (sx0, sx1)
            px(c, sx, sy, R["kuro"][0] if is_rim else R["asphalt"][0])

    # 3. Rusted 55-gallon Oil-Drum Cylinder Body (x=10..21, y=12..26)
    drum_body = {
        10: R["cha"][2],
        11: R["cha"][4],
        12: R["aka"][5],
        13: R["cha"][5],
        14: R["cha"][5],
        15: R["cha"][4],
        16: R["cha"][3],
        17: R["aka"][2],
        18: R["cha"][2],
        19: R["cha"][1],
        20: R["kuro"][2],
        21: R["steel"][2],
    }
    rib_hi = {
        10: R["steel"][3],
        11: R["cha"][5],
        12: R["cha"][6],
        13: R["cha"][6],
        14: R["steel"][5],
        15: R["cha"][5],
        16: R["cha"][4],
        17: R["cha"][3],
        18: R["cha"][3],
        19: R["cha"][2],
        20: R["kuro"][2],
        21: R["steel"][3],
    }
    rib_lo = {
        10: R["kuro"][1],
        11: R["cha"][2],
        12: R["cha"][2],
        13: R["cha"][2],
        14: R["cha"][2],
        15: R["cha"][1],
        16: R["cha"][1],
        17: R["kuro"][1],
        18: R["kuro"][1],
        19: R["kuro"][1],
        20: R["kuro"][1],
        21: R["kuro"][2],
    }
    sag = {10: 0, 11: 1, 12: 1, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2, 19: 1, 20: 1, 21: 0}

    for bx in range(10, 22):
        s = sag[bx]
        y_bot = 24 + s
        for by in range(12, y_bot + 1):
            px(c, bx, by, drum_body[bx])

        px(c, bx, 12 + (1 if s >= 1 else 0), R["cha"][1] if bx <= 16 else R["kuro"][1])

        px(c, bx, 15 + s, rib_hi[bx])
        px(c, bx, 16 + s, rib_lo[bx])

        px(c, bx, 19 + s, rib_hi[bx])
        px(c, bx, 20 + s, rib_lo[bx])

        px(c, bx, y_bot - 1, rib_hi[bx])
        px(c, bx, y_bot, R["steel"][3] if bx <= 15 else R["kuro"][2])

    # Peeling faded olive-drab drum paint band & hazard stencil between rolling hoops
    for bx in range(12, 19):
        px(c, bx, 19, R["midori"][3] if bx <= 15 else R["midori"][2])
    px(c, 13, 18, R["yellow"][4])
    px(c, 14, 18, R["kuro"][2])
    px(c, 15, 18, R["yellow"][3])

    # 4. 3/4 Elliptical Patched Scrap-Metal Drum Tabletop (x=9..22, y=7..13)
    lid_rows = {
        7: (13, 18),
        8: (11, 20),
        9: (10, 21),
        10: (9, 22),
        11: (9, 22),
        12: (10, 21),
        13: (12, 19),
    }
    for ty, (tx0, tx1) in lid_rows.items():
        for tx in range(tx0, tx1 + 1):
            is_rim = (
                ty in (7, 13)
                or tx in (tx0, tx1)
                or (ty in (8, 12) and tx in (tx0 + 1, tx1 - 1))
            )
            if is_rim:
                if ty <= 9 and tx <= 16:
                    col = R["steel"][6]
                elif ty == 13:
                    col = R["cha"][4] if tx <= 16 else R["steel"][3]
                else:
                    col = R["ibushi"][4] if tx <= 16 else R["steel"][3]
                px(c, tx, ty, col)
            else:
                dist = abs(tx - 16) + abs(ty - 9)
                if dist <= 2:
                    col = R["cha"][7]
                elif dist <= 4:
                    col = R["cha"][6]
                elif tx <= 14:
                    col = R["ibushi"][5]
                else:
                    col = R["ibushi"][4]
                px(c, tx, ty, col)

    # Small tin barter mug & brass tokens on left of drum table (x=11..13, y=8..10)
    put_row(c, 8, {11: R["white"][5], 12: R["steel"][5]})
    put_row(c, 9, {11: R["steel"][5], 12: R["steel"][3]})
    put_row(c, 10, {11: R["cha"][2], 12: R["cha"][2], 13: R["yellow"][5]})

    # 5. Warm Camp Lantern sitting on the barter drum tabletop (x=15..18, y=4..10)
    put_row(c, 4, {16: R["steel"][4], 17: R["steel"][3]})
    put_row(c, 5, {15: R["red"][3], 16: R["red"][4], 17: R["red"][3], 18: R["cha"][3]})
    put_row(
        c,
        6,
        {
            15: R["aka"][6],
            16: R["yellow"][5],
            17: R["aka"][7],
            18: R["red"][4],
        },
    )
    put_row(
        c,
        7,
        {
            15: R["red"][5],
            16: R["white"][6],
            17: R["yellow"][5],
            18: R["aka"][6],
        },
    )
    put_row(
        c,
        8,
        {
            15: R["cha"][5],
            16: R["aka"][7],
            17: R["red"][5],
            18: R["cha"][4],
        },
    )
    put_row(
        c,
        9,
        {
            15: R["red"][4],
            16: R["red"][4],
            17: R["red"][3],
            18: R["maple"][2],
        },
    )
    put_row(
        c,
        10,
        {
            15: R["cha"][3],
            16: R["kuro"][2],
            17: R["kuro"][2],
            18: R["cha"][2],
        },
    )

    return c


# ---------------------------------------------------------------------------
# 5. Verification Gates (raises ValueError on any contract mismatch)
# ---------------------------------------------------------------------------


def check_seam(arr_left: np.ndarray, x_left: int, arr_right: np.ndarray, x_right: int, label: str) -> None:
    col_a = arr_left[:, x_left, :]
    col_b = arr_right[:, x_right, :]
    if col_a.shape != col_b.shape:
        raise ValueError(f"Seam height mismatch for {label}: {col_a.shape} vs {col_b.shape}")
    alpha_mismatch = int(((col_a[:, 3] == 255) != (col_b[:, 3] == 255)).sum())
    pixel_mismatch = int((col_a != col_b).any(axis=1).sum())
    max_rgb_diff = int(np.abs(col_a[:, :3].astype(int) - col_b[:, :3].astype(int)).max())
    print(
        f"[SEAM] {label:26s} | rows={col_a.shape[0]:2d} | alpha_mismatch={alpha_mismatch} | "
        f"pixel_mismatch={pixel_mismatch} | max_rgb_diff={max_rgb_diff}"
    )
    if alpha_mismatch != 0 or pixel_mismatch != 0:
        raise ValueError(
            f"Seam continuity failed for {label}: alpha_mismatch={alpha_mismatch}, pixel_mismatch={pixel_mismatch}"
        )


def check_overlay_contract(name: str, arr: np.ndarray) -> float:
    if arr.shape != (32, 16, 4):
        raise ValueError(f"{name}: expected shape (32, 16, 4), got {arr.shape}")
    alpha = arr[:, :, 3]
    total_px = 32 * 16
    opaque_px = int((alpha == 255).sum())
    trans_ratio = (total_px - opaque_px) / total_px
    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")
    if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
        raise ValueError(f"{name}: opaque pixels spilled onto seam columns x=0 or x=15")
    if int(alpha[:14, 1].sum()) != 0 or int(alpha[:14, 2].sum()) != 0:
        raise ValueError(f"{name}: upper pixels collided with left rebar post x=1..2")
    if int(alpha[:14, 13].sum()) != 0 or int(alpha[:14, 14].sum()) != 0:
        raise ValueError(f"{name}: upper pixels collided with right rebar post x=13..14")
    outside_bands = int(alpha[9:11, :].sum()) + int(alpha[19:32, :].sum())
    if outside_bands != 0:
        raise ValueError(f"{name}: pixels found outside eave (y=0..8) and counter (y=11..18) bands")
    if int(alpha[1:7, :].sum()) == 0:
        raise ValueError(f"{name}: missing eave details in y=0..8")
    if int(alpha[11:18, :].sum()) == 0 or int(alpha[17, :].sum()) == 0:
        raise ValueError(f"{name}: missing grounded counter merchandise in y=11..18")
    return trans_ratio


# ---------------------------------------------------------------------------
# 6. Composite 4x Preview (768x400)
# ---------------------------------------------------------------------------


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
    """Render 4x nearest-neighbor composite showing:
    - Left: 4x3 assembled stall WITH all 4 overlays (64x48) + 32x32 barter seating in courtyard below
    - Top-Right: 4x3 bare structural stall (64x48) + raw 32x32 barter seating on dark checker
    - Bottom-Right: 4 raw 16x32 transparent overlays on dark checker
    """
    R = pal.ramps
    stage_w, stage_h = 192, 100
    stage = new_canvas(stage_w, stage_h)

    for y in range(stage_h):
        for x in range(stage_w):
            if x % 16 == 0 or y % 16 == 0:
                col = R["asphalt"][0]
            elif (x * 5 + y * 3) % 19 == 0:
                col = R["tarmac"][1]
            else:
                col = R["asphalt"][1]
            px(stage, x, y, col)

    def fill_checker(ox: int, oy: int, w: int, h: int) -> None:
        for cy in range(h):
            for cx in range(w):
                chk = R["asphalt"][2] if ((cx // 2) + (cy // 2)) % 2 == 0 else R["asphalt"][1]
                px(stage, ox + cx, oy + cy, chk)

    roof_seq = [
        parts["wl-stall2-roof-l.png"],
        parts["wl-stall2-roof-m.png"],
        parts["wl-stall2-roof-m.png"],
        parts["wl-stall2-roof-r.png"],
    ]
    bay_seq = [
        parts["wl-stall2-bay-l.png"],
        parts["wl-stall2-bay-m.png"],
        parts["wl-stall2-bay-m.png"],
        parts["wl-stall2-bay-r.png"],
    ]
    ov_names = [
        "wl-stall2-ov-scrap.png",
        "wl-stall2-ov-water.png",
        "wl-stall2-ov-ammo.png",
        "wl-stall2-ov-meds.png",
    ]

    # 1. Left scene: 4x3 assembled stall WITH overlays at (8, 8) + courtyard seat-drum at (24, 60)
    for idx, rim in enumerate(roof_seq):
        alpha_over(stage, rim, 8 + idx * 16, 8)
    for idx, bim in enumerate(bay_seq):
        alpha_over(stage, bim, 8 + idx * 16, 24)
        alpha_over(stage, parts[ov_names[idx]], 8 + idx * 16, 24)
    alpha_over(stage, parts["wl-stall2-seat-drum.png"], 24, 60)

    # 2. Top-Right: 4x3 bare structural stall at (80, 8) + raw seat-drum on checker at (152, 16)
    for idx, rim in enumerate(roof_seq):
        alpha_over(stage, rim, 80 + idx * 16, 8)
    for idx, bim in enumerate(bay_seq):
        alpha_over(stage, bim, 80 + idx * 16, 24)

    fill_checker(152, 16, 32, 32)
    alpha_over(stage, parts["wl-stall2-seat-drum.png"], 152, 16)

    # 3. Bottom-Right: 4 raw 16x32 overlays on dark neutral checker at y=60
    for idx, ov_name in enumerate(ov_names):
        ox = 80 + idx * 24
        fill_checker(ox, 60, 16, 32)
        alpha_over(stage, parts[ov_name], ox, 60)

    im_1x = Image.fromarray(stage, mode="RGBA")
    im_4x = im_1x.resize((stage_w * 4, stage_h * 4), resample=Image.Resampling.NEAREST)
    im_4x.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    print(f"Loaded palette '{pal.name}' ({len(pal.allowed_rgb)} unique locked colors)")
    print("-" * 108)

    parts: dict[str, np.ndarray] = {
        "wl-stall2-roof-l.png": build_roof_l(pal),
        "wl-stall2-roof-m.png": build_roof_m(pal),
        "wl-stall2-roof-r.png": build_roof_r(pal),
        "wl-stall2-bay-l.png": build_bay_l(pal),
        "wl-stall2-bay-m.png": build_bay_m(pal),
        "wl-stall2-bay-r.png": build_bay_r(pal),
        "wl-stall2-ov-scrap.png": build_ov_scrap(pal),
        "wl-stall2-ov-water.png": build_ov_water(pal),
        "wl-stall2-ov-ammo.png": build_ov_ammo(pal),
        "wl-stall2-ov-meds.png": build_ov_meds(pal),
        "wl-stall2-seat-drum.png": build_seat_drum(pal),
    }

    if len(parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(parts)}")

    for fname, arr in parts.items():
        out_path = PARTS_DIR / fname
        im = Image.fromarray(arr, mode="RGBA")
        im.save(out_path)
        rep = verify_part_image(out_path, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"[PART] {fname:25s} | ok={str(rep.ok):4s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:5.1f}%) | "
            f"cols={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"Mechanical verification failed for {out_path}: {rep.errors}")

    print("-" * 108)
    check_seam(parts["wl-stall2-roof-l.png"], 15, parts["wl-stall2-roof-m.png"], 0, "roof-l[15] == roof-m[0]")
    check_seam(parts["wl-stall2-roof-m.png"], 15, parts["wl-stall2-roof-m.png"], 0, "roof-m[15] == roof-m[0]")
    check_seam(parts["wl-stall2-roof-m.png"], 15, parts["wl-stall2-roof-r.png"], 0, "roof-m[15] == roof-r[0]")
    check_seam(parts["wl-stall2-bay-l.png"], 15, parts["wl-stall2-bay-m.png"], 0, "bay-l[15]  == bay-m[0]")
    check_seam(parts["wl-stall2-bay-m.png"], 15, parts["wl-stall2-bay-m.png"], 0, "bay-m[15]  == bay-m[0]")
    check_seam(parts["wl-stall2-bay-m.png"], 15, parts["wl-stall2-bay-r.png"], 0, "bay-m[15]  == bay-r[0]")

    print("-" * 108)
    for ov_name in (
        "wl-stall2-ov-scrap.png",
        "wl-stall2-ov-water.png",
        "wl-stall2-ov-ammo.png",
        "wl-stall2-ov-meds.png",
    ):
        tr = check_overlay_contract(ov_name, parts[ov_name])
        print(f"[OVERLAY] {ov_name:25s} | transparent_ratio={tr:.3f} (>= 0.450) | bands=eave(0..8)+counter(11..18)")

    preview_path = OUT_ROOT / "preview_4x.png"
    render_preview_4x(parts, pal, preview_path)
    prev_rep = verify_part_image(preview_path, pal)
    print("-" * 108)
    print(
        f"[PREVIEW] {preview_path.name:22s} | ok={str(prev_rep.ok):4s} | {prev_rep.width}x{prev_rep.height} | "
        f"pv={prev_rep.palette_violations} av={prev_rep.alpha_violations} "
        f"pure_black={prev_rep.pure_black_pixels} dark0={prev_rep.interior_dark0_ratio:.3f}"
    )
    if (
        not prev_rep.ok
        or prev_rep.palette_violations != 0
        or prev_rep.alpha_violations != 0
        or prev_rep.pure_black_pixels != 0
    ):
        raise ValueError(f"Preview verification failed for {preview_path}: {prev_rep.errors}")
    print("ALL GATES PASSED.")


if __name__ == "__main__":
    main()
