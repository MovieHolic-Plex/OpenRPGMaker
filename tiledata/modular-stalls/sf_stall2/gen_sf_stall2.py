#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for `sf_station` (`sf_stall2`, prefix `sf-stall2`).

Strict 3/4 Orthographic RPG top-down pixel art locked to `hunter-gate.json`.
Outputs (inside this scratch directory only):
  - parts/sf-stall2-roof-l.png   (16x16)
  - parts/sf-stall2-roof-m.png   (16x16)
  - parts/sf-stall2-roof-r.png   (16x16)
  - parts/sf-stall2-bay-l.png    (16x32)
  - parts/sf-stall2-bay-m.png    (16x32)
  - parts/sf-stall2-bay-r.png    (16x32)
  - parts/sf-stall2-ov-noodle.png (16x32)
  - parts/sf-stall2-ov-tech.png  (16x32)
  - parts/sf-stall2-ov-med.png   (16x32)
  - parts/sf-stall2-ov-synth.png (16x32)
  - parts/sf-stall2-seat-pod.png (32x32)
  - preview_4x.png               (768x384, 4x nearest-neighbor composite preview)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "hunter-gate.json"
OUT_ROOT = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2d_draw/sf_stall2"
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


def rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, rgb: RGB) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(arr, x, y, rgb)


def put_row(arr: np.ndarray, y: int, mapping: dict[int, RGB]) -> None:
    for x, col in mapping.items():
        px(arr, x, y, col)


# ---------------------------------------------------------------------------
# 1. Structural Canopy Roof Tiles (16x16): roof-l, roof-m, roof-r
# ---------------------------------------------------------------------------


def roof_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """8px-periodic chamfered white/cool-steel orbital hull canopy with cyan LED valance.

    8px modular hull plate rhythm:
      - x % 8 == 3 -> precision panel seam groove
      - x % 8 == 4 -> NW-lit chamfered plate edge catch
      - x % 8 in (0, 1, 2, 5, 6, 7) -> smooth white/cool-steel spacecraft hull plate
    Because x=0 (0 % 8 == 0) and x=15 (15 % 8 == 7) are both `plate`,
    col[0] and col[15] match 100% pixel-for-pixel across all roof seams!
    """
    R = pal.ramps
    phase = x % 8  # 3=groove, 4=chamfer-hilite, others=plate

    def rgba(c: RGB) -> RGBA:
        return (c[0], c[1], c[2], 255)

    if y < 2:
        return TRANSPARENT

    # y=2: 0-degree horizontal dorsal bulkhead silhouette line
    if y == 2:
        return rgba(R["kuro"][0])

    # y=3: Rear dorsal titanium docking beam (NW-lit upper flange)
    if y == 3:
        if phase == 3:
            return rgba(R["steel"][3])
        if phase == 4:
            return rgba(R["white"][6])
        return rgba(R["coolwhite"][5])

    # y=4: Recessed dorsal expansion channel behind white hull plates
    if y == 4:
        if phase == 3:
            return rgba(R["kuro"][1])
        if phase == 4:
            return rgba(R["steel"][5])
        return rgba(R["steel"][3])

    # y=5..7: 3/4 Top sloped white spacecraft hull plates (visible top surface)
    if y == 5:
        if phase == 3:
            return rgba(R["coolwhite"][2])
        if phase == 4:
            return rgba(R["white"][6])
        return rgba(R["white"][5])
    if y == 6:
        if phase == 3:
            return rgba(R["coolwhite"][2])
        if phase == 4:
            return rgba(R["white"][5])
        return rgba(R["white"][4])
    if y == 7:
        if phase == 3:
            return rgba(R["coolwhite"][1])
        if phase == 4:
            return rgba(R["white"][4])
        return rgba(R["coolwhite"][4])

    # y=8: 0-degree horizontal chamfered knuckle ridge catching overhead concourse light
    if y == 8:
        if phase == 3:
            return rgba(R["coolwhite"][3])
        if phase == 4:
            return rgba(R["white"][6])
        return rgba(R["white"][5])

    # y=9..11: Front chamfered cool-steel fascia sloping down to LED valance
    if y == 9:
        if phase == 3:
            return rgba(R["steel"][3])
        if phase == 4:
            return rgba(R["coolwhite"][4])
        return rgba(R["coolwhite"][3])
    if y == 10:
        if phase == 3:
            return rgba(R["steel"][2])
        if phase == 4:
            return rgba(R["coolwhite"][3])
        return rgba(R["coolwhite"][2])
    if y == 11:
        # Subtle upward cyan reflection along lower metal fascia
        if phase == 3:
            return rgba(R["glass"][2])
        if phase == 4:
            return rgba(R["glass"][5])
        return rgba(R["steel"][4])

    # y=12: Dark titanium LED channel bezel
    if y == 12:
        if phase == 4:
            return rgba(R["glass"][2])
        return rgba(R["kuro"][1])

    # y=13..14: Glowing cyan LED strip trim along 0-degree horizontal bulkhead edge
    if y == 13:
        if phase == 3:
            return rgba(R["glass"][4])
        if phase == 4:
            return rgba(R["white"][6])
        return rgba(R["glass"][6])
    if y == 14:
        if phase == 3:
            return rgba(R["teal"][2])
        if phase == 4:
            return rgba(R["teal"][5])
        return rgba(R["teal"][4])

    # y=15: Crisp 0-degree horizontal bulkhead lower drip frame
    return rgba(R["kuro"][0])


def build_roof_l(pal: LoadedPalette) -> np.ndarray:
    """16x16 Left chamfered hull canopy (x=0 transparent, x=1..15 solid, col[15]==roof-m[0])."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(1, 16):
            rgba = roof_core_pixel(pal, x, y)
            if rgba[3] == 255:
                px(c, x, y, rgba[:3])

    # Crisp 1px machined corner chamfer at (1, 2), vertical bulkhead edge x=1, y=3..15
    clear_px(c, 1, 2)
    px(c, 2, 2, R["kuro"][0])
    px(c, 3, 2, R["kuro"][0])
    vline(c, 1, 3, 15, R["kuro"][0])

    # NW-lit machined white/titanium left end-rib cowling (x=2..3, y=3..11)
    px(c, 2, 3, R["white"][6])
    px(c, 3, 3, R["coolwhite"][4])
    vline(c, 2, 4, 8, R["white"][6])
    vline(c, 2, 9, 11, R["coolwhite"][4])
    px(c, 2, 8, R["white"][6])
    vline(c, 3, 4, 11, R["steel"][3])
    px(c, 3, 6, R["steel"][1])   # precision hex fastener
    px(c, 3, 10, R["steel"][1])  # precision hex fastener

    # Left corner sapphire/cyan bulkhead beacon node (x=2..4, y=12..14)
    hline(c, 2, 4, 12, R["kuro"][1])
    px(c, 2, 13, R["blue"][5])
    px(c, 3, 13, R["white"][6])
    px(c, 4, 13, R["kuro"][2])   # insulated bezel coupler before cyan valance strip
    px(c, 2, 14, R["blue"][3])
    px(c, 3, 14, R["blue"][4])
    px(c, 4, 14, R["kuro"][1])
    hline(c, 2, 4, 15, R["kuro"][0])
    return c


def build_roof_m(pal: LoadedPalette) -> np.ndarray:
    """16x16 Seamless middle orbital hull canopy (x=0..15, col[15]==col[0])."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(0, 16):
            rgba = roof_core_pixel(pal, x, y)
            if rgba[3] == 255:
                px(c, x, y, rgba[:3])

    # Central flush dorsal hull inspection plate & micro-beacon (x=6..9, y=5..8; away from seams)
    hline(c, 6, 9, 5, R["coolwhite"][3])
    px(c, 6, 6, R["coolwhite"][3])
    px(c, 7, 6, R["white"][5])
    px(c, 8, 6, R["glass"][5])   # flush cyan dorsal telemetry dot
    px(c, 9, 6, R["coolwhite"][2])
    hline(c, 6, 9, 7, R["white"][5])

    # Central titanium LED strip retainer clip at x=7..8, y=12..14
    px(c, 7, 12, R["steel"][3])
    px(c, 8, 12, R["steel"][4])
    px(c, 7, 13, R["glass"][5])
    px(c, 8, 13, R["coolwhite"][4])
    px(c, 8, 14, R["steel"][3])
    return c


def build_roof_r(pal: LoadedPalette) -> np.ndarray:
    """16x16 Right chamfered hull canopy (x=0..14 solid, x=15 transparent, col[0]==roof-m[15])."""
    R = pal.ramps
    c = new_canvas(16, 16)
    for y in range(2, 16):
        for x in range(0, 15):
            rgba = roof_core_pixel(pal, x, y)
            if rgba[3] == 255:
                px(c, x, y, rgba[:3])

    # Crisp 1px machined corner chamfer at (14, 2), vertical bulkhead edge x=14, y=3..15
    clear_px(c, 14, 2)
    px(c, 12, 2, R["kuro"][0])
    px(c, 13, 2, R["kuro"][0])
    vline(c, 14, 3, 15, R["kuro"][0])

    # Subtle east-side shade transition at x=11 + shaded titanium right end-rib cowling (x=12..13)
    for y in (5, 6, 7, 9, 10):
        px(c, 11, y, R["coolwhite"][2] if y <= 7 else R["steel"][3])
    px(c, 12, 3, R["coolwhite"][3])
    px(c, 13, 3, R["steel"][3])
    vline(c, 12, 4, 11, R["steel"][2])
    px(c, 12, 6, R["kuro"][2])
    px(c, 12, 10, R["kuro"][2])
    vline(c, 13, 4, 8, R["coolwhite"][2])
    vline(c, 13, 9, 11, R["steel"][3])
    px(c, 13, 8, R["coolwhite"][3])

    # Shaded right corner sapphire/cyan bulkhead beacon node (x=11..13, y=12..14)
    hline(c, 11, 13, 12, R["kuro"][1])
    px(c, 11, 13, R["kuro"][2])
    px(c, 12, 13, R["blue"][5])
    px(c, 13, 13, R["blue"][3])
    px(c, 11, 14, R["kuro"][1])
    px(c, 12, 14, R["blue"][3])
    px(c, 13, 14, R["blue"][2])
    hline(c, 11, 13, 15, R["kuro"][0])
    return c


# ---------------------------------------------------------------------------
# 2. Structural Kiosk Bay Tiles (16x32): bay-l, bay-m, bay-r
# ---------------------------------------------------------------------------


def bay_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """8px-periodic orbital bay interior, brushed titanium counter (y=13..18),
    glowing terminal band (y=19..21), and dark alloy lower hull panels (y=22..31).

    Matches roof_core_pixel 8px periodicity so col[0] == col[15] across all bay seams.
    """
    R = pal.ramps
    phase = x % 8  # 3=groove, 4=chamfer-hilite, others=plate

    def rgba(c: RGB) -> RGBA:
        return (c[0], c[1], c[2], 255)

    # y=0..1: Under-canopy shadow + subtle cyan valance glow spill
    if y == 0:
        return rgba(R["kuro"][0])
    if y == 1:
        return rgba(R["glass"][1] if phase not in (3,) else R["kuro"][1])

    # y=2..8: Recessed dark orbital header zone (overlays align header props to y=0..8)
    if y == 2:
        return rgba(R["kuro"][1])
    if y in (3, 4, 5, 6):
        if phase == 3:
            return rgba(R["kuro"][1])
        return rgba(R["tile"][0] if y <= 5 else R["asphalt"][1])
    if y == 7:
        # Clean horizontal modular equipment rail along rear bulkhead
        return rgba(R["steel"][2] if phase != 3 else R["kuro"][2])
    if y == 8:
        return rgba(R["kuro"][1])

    # y=9..12: Dark recessed slate-alloy rear backsplash (low-contrast so counter props POP)
    if y in (9, 10, 11, 12):
        if phase == 3 and y in (10, 11):
            return rgba(R["kuro"][1])
        return rgba(R["asphalt"][1] if y <= 10 else R["pavement"][0])

    # y=13..18: Brushed titanium counter top (3/4 top plane y=14..17 + bright front lip y=18)
    if y == 13:
        # Rear counter curb crease
        return rgba(R["kuro"][2])
    if y == 14:
        return rgba(R["steel"][5])
    if y == 15:
        return rgba(R["coolwhite"][3])
    if y == 16:
        return rgba(R["steel"][6])
    if y == 17:
        return rgba(R["steel"][5])
    if y == 18:
        # Crisp 0-degree specular brushed-titanium front counter lip
        return rgba(R["coolwhite"][5] if phase != 3 else R["coolwhite"][4])

    # y=19..21: Glowing orbital terminal band beneath counter lip
    if y == 19:
        return rgba(R["kuro"][1])
    if y == 20:
        if phase == 3:
            return rgba(R["tile"][1])
        if phase == 4:
            return rgba(R["white"][6])
        if phase in (1, 5):
            return rgba(R["teal"][4])
        return rgba(R["glass"][6])
    if y == 21:
        # Subtle downward cyan terminal glow spill
        return rgba(R["glass"][2] if phase != 3 else R["kuro"][2])

    # y=22..28: Dark alloy lower hull panels
    if y == 22:
        # Upper chamfered titanium armor rail
        if phase == 3:
            return rgba(R["kuro"][2])
        if phase == 4:
            return rgba(R["steel"][5])
        return rgba(R["steel"][4])
    if 23 <= y <= 26:
        if phase == 3:
            return rgba(R["kuro"][1])
        if phase == 4:
            return rgba(R["steel"][3] if y <= 24 else R["ibushi"][3])
        return rgba(R["tile"][1] if y <= 24 else R["ibushi"][1])
    if y == 27:
        # Lower titanium bumper rail
        return rgba(R["steel"][4] if phase == 4 else (R["kuro"][2] if phase == 3 else R["steel"][3]))
    if y == 28:
        return rgba(R["kuro"][1])

    # y=29..31: Magnetic deck clamp kickplate + grounded contact shadow
    if y == 29:
        return rgba(R["ibushi"][2] if phase != 3 else R["kuro"][2])
    if y == 30:
        return rgba(R["asphalt"][0])
    return rgba(R["kuro"][0])


def build_bay_l(pal: LoadedPalette) -> np.ndarray:
    """16x32 Left orbital kiosk bay (x=0 transparent, x=1..3 bulkhead strut, col[15]==bay-m[0])."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(0, 32):
        for x in range(1, 16):
            rgba = bay_core_pixel(pal, x, y)
            px(c, x, y, rgba[:3])

    # Outer vertical dark outline at x=1
    vline(c, 1, 0, 30, R["kuro"][0])
    px(c, 1, 31, R["asphalt"][0])

    # Left white/titanium bulkhead pillar & glowing cryo-optic conduit (x=2..4, y=0..12)
    px(c, 2, 0, R["kuro"][0])
    px(c, 3, 0, R["kuro"][0])
    px(c, 2, 1, R["steel"][2])
    px(c, 3, 1, R["kuro"][2])
    for y in range(2, 13):
        px(c, 2, y, R["coolwhite"][4] if y < 8 else R["coolwhite"][3])
        px(c, 3, y, R["steel"][3])
        px(c, 4, y, R["kuro"][1])  # crisp pillar cast shadow onto recessed interior
    px(c, 2, 4, R["steel"][3])
    px(c, 2, 9, R["steel"][3])
    vline(c, 3, 3, 11, R["glass"][4])  # vertical cyan optic conduit
    px(c, 3, 5, R["teal"][5])
    px(c, 3, 6, R["coolwhite"][4])     # conduit clamp
    px(c, 3, 9, R["blue"][5])
    px(c, 3, 10, R["coolwhite"][4])    # conduit clamp

    # Counter left end-cheek & NW brushed titanium specular streaks (x=2..13, y=13..18)
    px(c, 2, 13, R["steel"][3])
    px(c, 3, 13, R["kuro"][2])
    vline(c, 2, 14, 17, R["white"][5])
    px(c, 3, 14, R["coolwhite"][4])
    hline(c, 5, 9, 15, R["coolwhite"][4])
    hline(c, 11, 13, 16, R["coolwhite"][4])
    px(c, 2, 18, R["white"][6])
    px(c, 3, 18, R["white"][5])
    hline(c, 4, 9, 18, R["white"][5])

    # Lower left bulkhead strut + sapphire terminal node + amber clearance beacon (x=2..8, y=19..30)
    px(c, 2, 19, R["coolwhite"][3])
    px(c, 3, 19, R["kuro"][2])
    px(c, 4, 20, R["blue"][5])
    px(c, 5, 20, R["white"][6])
    px(c, 6, 20, R["blue"][4])
    px(c, 7, 20, R["kuro"][2])
    hline(c, 4, 6, 21, R["blue"][2])

    vline(c, 2, 20, 27, R["coolwhite"][3])
    vline(c, 3, 20, 27, R["steel"][3])
    px(c, 2, 22, R["white"][5])
    px(c, 2, 25, R["orange"][5])  # orbital amber corner marker LED
    px(c, 3, 25, R["orange"][3])
    px(c, 2, 28, R["kuro"][2])
    px(c, 3, 28, R["kuro"][1])

    # Left magnetic deck anchor foot (x=2..3, y=29..30)
    px(c, 2, 29, R["coolwhite"][3])
    px(c, 3, 29, R["steel"][3])
    px(c, 2, 30, R["kuro"][1])
    px(c, 3, 30, R["kuro"][1])
    return c


def build_bay_m(pal: LoadedPalette) -> np.ndarray:
    """16x32 Seamless middle orbital kiosk bay (x=0..15, col[15]==col[0])."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(0, 32):
        for x in range(0, 16):
            rgba = bay_core_pixel(pal, x, y)
            px(c, x, y, rgba[:3])

    # Subtle recessed rear bulkhead panel details (kept low-contrast so upper overlays POP)
    vline(c, 8, 2, 6, R["kuro"][1])
    vline(c, 8, 9, 12, R["kuro"][1])
    px(c, 6, 7, R["steel"][3])
    px(c, 10, 7, R["steel"][3])
    px(c, 5, 4, R["teal"][2])  # dim recessed standby indicator

    # Brushed titanium counter sheen streaks + micro-join at x=8 (away from x=0, 15 seams)
    hline(c, 2, 6, 15, R["coolwhite"][4])
    vline(c, 8, 14, 17, R["steel"][4])
    hline(c, 10, 13, 16, R["coolwhite"][4])
    hline(c, 3, 6, 18, R["white"][5])

    # Terminal band divider & lower dark-alloy telemetry access hatch (x=5..10, y=23..26)
    px(c, 7, 20, R["teal"][5])
    px(c, 8, 20, R["kuro"][2])
    rect(c, 5, 23, 10, 26, R["kuro"][2])
    hline(c, 5, 10, 23, R["steel"][3])
    px(c, 6, 24, R["glass"][5])   # cyan system healthy LED
    px(c, 7, 24, R["teal"][4])
    px(c, 9, 24, R["orange"][4])  # amber power bus LED
    hline(c, 5, 10, 26, R["kuro"][1])
    return c


def build_bay_r(pal: LoadedPalette) -> np.ndarray:
    """16x32 Right orbital kiosk bay (x=0..14 solid, x=15 transparent, col[0]==bay-m[15])."""
    R = pal.ramps
    c = new_canvas(16, 32)
    for y in range(0, 32):
        for x in range(0, 15):
            rgba = bay_core_pixel(pal, x, y)
            px(c, x, y, rgba[:3])

    # Outer vertical dark outline at x=14
    vline(c, 14, 0, 30, R["kuro"][0])
    px(c, 14, 31, R["asphalt"][0])

    # Shaded right white/titanium bulkhead pillar & conduit (x=11..13, y=0..12)
    px(c, 12, 0, R["kuro"][0])
    px(c, 13, 0, R["kuro"][0])
    px(c, 12, 1, R["kuro"][1])
    px(c, 13, 1, R["kuro"][2])
    for y in range(2, 13):
        px(c, 11, y, R["kuro"][1])
        px(c, 12, y, R["steel"][3])
        px(c, 13, y, R["coolwhite"][2] if y < 8 else R["steel"][3])
    vline(c, 12, 3, 11, R["glass"][3])
    px(c, 12, 5, R["teal"][3])
    px(c, 12, 6, R["steel"][4])
    px(c, 12, 9, R["blue"][4])
    px(c, 12, 10, R["steel"][4])
    px(c, 13, 4, R["steel"][2])
    px(c, 13, 9, R["steel"][2])

    # Shaded right counter end-cheek (x=12..13, y=13..18)
    hline(c, 3, 7, 15, R["coolwhite"][4])
    px(c, 12, 13, R["kuro"][2])
    px(c, 13, 13, R["kuro"][1])
    vline(c, 12, 14, 17, R["coolwhite"][3])
    vline(c, 13, 14, 17, R["steel"][4])
    px(c, 12, 18, R["coolwhite"][4])
    px(c, 13, 18, R["steel"][5])

    # Right terminal node + shaded right lower bulkhead strut (x=8..13, y=19..30)
    px(c, 8, 20, R["kuro"][2])
    px(c, 9, 20, R["blue"][4])
    px(c, 10, 20, R["blue"][5])
    px(c, 11, 20, R["blue"][3])
    hline(c, 9, 11, 21, R["blue"][1])
    px(c, 12, 19, R["kuro"][2])
    px(c, 13, 19, R["steel"][2])

    vline(c, 12, 20, 27, R["steel"][3])
    vline(c, 13, 20, 27, R["steel"][2])
    px(c, 12, 22, R["coolwhite"][2])
    px(c, 12, 25, R["orange"][3])
    px(c, 13, 25, R["orange"][4])
    px(c, 12, 28, R["kuro"][1])
    px(c, 13, 28, R["kuro"][1])

    # Shaded right magnetic deck anchor foot (x=12..13, y=29..30)
    px(c, 12, 29, R["steel"][3])
    px(c, 13, 29, R["steel"][2])
    px(c, 12, 30, R["kuro"][1])
    px(c, 13, 30, R["kuro"][0])
    return c


# ---------------------------------------------------------------------------
# 3. Four Transparent Upper Vendor Overlays (16x32)
#    Header aligned cleanly in y=0..8 (y=2..7)
#    Counter equipment aligned cleanly in y=11..18 (y=11..17, leaving y=18 lip crisp)
#    Transparency >= 45% (~70% transparent)
# ---------------------------------------------------------------------------


def build_ov_noodle(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay: zero-G space noodle thermal dispenser,
    glowing cyan menu strip, ration bowls.
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Header (y=2..7, x=2..13): Glowing cyan holographic menu strip w/ bowl icon & readout bars
    put_row(c, 2, {4: R["steel"][4], 11: R["steel"][3]})
    put_row(
        c,
        3,
        {
            2: R["teal"][3],
            3: R["glass"][6],
            4: R["glass"][6],
            5: R["teal"][5],
            6: R["glass"][6],
            7: R["glass"][5],
            8: R["glass"][6],
            9: R["teal"][5],
            10: R["glass"][6],
            11: R["glass"][5],
            12: R["glass"][5],
            13: R["teal"][3],
        },
    )
    put_row(
        c,
        4,
        {
            2: R["glass"][5],
            3: R["glass"][1],
            4: R["white"][6],   # steam/noodle wave above mini bowl icon
            5: R["orange"][5],  # noodle strand highlight
            6: R["white"][6],
            7: R["glass"][1],
            8: R["glass"][6],   # glowing cyan menu bar #1
            9: R["white"][6],
            10: R["teal"][5],
            11: R["glass"][6],
            12: R["glass"][1],
            13: R["teal"][4],
        },
    )
    put_row(
        c,
        5,
        {
            2: R["glass"][6],
            3: R["glass"][1],
            4: R["orange"][5],  # warm glowing noodle bowl icon rim
            5: R["orange"][4],
            6: R["orange"][4],
            7: R["glass"][1],
            8: R["glass"][1],
            9: R["teal"][4],   # cyan menu bar #2
            10: R["glass"][6],
            11: R["teal"][5],
            12: R["glass"][1],
            13: R["teal"][4],
        },
    )
    put_row(
        c,
        6,
        {
            2: R["teal"][4],
            3: R["glass"][1],
            4: R["glass"][1],
            5: R["orange"][3],  # mini bowl base
            6: R["glass"][1],
            7: R["glass"][1],
            8: R["white"][6],   # menu price dot + cyan bar #3
            9: R["glass"][1],
            10: R["glass"][5],
            11: R["teal"][4],
            12: R["glass"][1],
            13: R["teal"][3],
        },
    )
    put_row(
        c,
        7,
        {
            2: R["teal"][2],
            3: R["teal"][4],
            4: R["glass"][5],
            5: R["teal"][4],
            6: R["teal"][4],
            7: R["glass"][5],
            8: R["teal"][4],
            9: R["teal"][4],
            10: R["glass"][5],
            11: R["teal"][4],
            12: R["teal"][3],
            13: R["teal"][2],
        },
    )

    # Counter (y=11..17): Zero-G space noodle thermal dispenser (x=2..7) + ration bowls (x=8..13)
    put_row(
        c,
        11,
        {
            3: R["white"][6],
            4: R["white"][5],
            5: R["coolwhite"][4],
            6: R["steel"][4],
            10: R["white"][6],  # subtle thermal wisp over open ration bowl
        },
    )
    put_row(
        c,
        12,
        {
            2: R["white"][5],
            3: R["white"][6],
            4: R["teal"][5],    # zero-G pressure lock LED
            5: R["coolwhite"][4],
            6: R["steel"][4],
            7: R["steel"][3],
            12: R["coolwhite"][5],  # zero-G ration tongs/sipper tip
            13: R["steel"][4],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["coolwhite"][5],
            3: R["orange"][5],  # glowing thermal broth heating chamber
            4: R["orange"][4],
            5: R["orange"][3],
            6: R["coolwhite"][3],
            7: R["steel"][3],
            9: R["white"][6],   # open heated ration bowl back rim
            10: R["orange"][5],
            11: R["white"][6],
            12: R["teal"][5],   # sealed stacked ration pod lid
            13: R["teal"][4],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["coolwhite"][4],
            3: R["orange"][4],
            4: R["red"][4],     # thermal core coil glow
            5: R["orange"][4],
            6: R["steel"][4],
            7: R["steel"][2],
            8: R["white"][6],   # open ration bowl left rim
            9: R["green"][5],   # synth-scallion garnish
            10: R["orange"][5], # golden noodle broth
            11: R["orange"][4],
            12: R["white"][5],  # bowl right rim
            13: R["coolwhite"][3],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["coolwhite"][4],
            3: R["steel"][3],
            4: R["white"][6],   # docked zero-G sipper pouch/cup under nozzle
            5: R["orange"][4],
            6: R["steel"][3],
            7: R["kuro"][2],
            8: R["coolwhite"][4],
            9: R["teal"][4],    # orbital cyan stripe on ration bowl exterior
            10: R["teal"][5],
            11: R["teal"][3],
            12: R["white"][5],  # sealed ration pod lower body
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][4],
            3: R["coolwhite"][4],
            4: R["coolwhite"][3],
            5: R["steel"][4],
            6: R["steel"][3],
            7: R["kuro"][2],
            9: R["coolwhite"][3],
            10: R["steel"][4],
            11: R["steel"][3],
            12: R["steel"][3],
            13: R["kuro"][2],
        },
    )
    # 1px grounded contact shadow on brushed titanium counter at y=17
    put_row(
        c,
        17,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["steel"][2],
            7: R["steel"][3],
            9: R["steel"][2],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


def build_ov_tech(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay: holographic data pad rack,
    plasma tool cells, glowing blue status screen.
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Header (y=2..7, x=2..13): Glowing sapphire-blue status screen w/ schematic waveform
    put_row(c, 2, {4: R["steel"][4], 11: R["steel"][3]})
    put_row(
        c,
        3,
        {
            2: R["steel"][4],
            3: R["coolwhite"][4],
            4: R["blue"][4],
            5: R["blue"][5],
            6: R["blue"][4],
            7: R["blue"][4],
            8: R["blue"][5],
            9: R["blue"][4],
            10: R["blue"][4],
            11: R["blue"][5],
            12: R["steel"][4],
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        4,
        {
            2: R["coolwhite"][3],
            3: R["blue"][1],
            4: R["white"][6],   # active telemetry cursor
            5: R["blue"][5],
            6: R["blue"][1],
            7: R["blue"][4],
            8: R["blue"][1],
            9: R["glass"][6],   # high telemetry bar peak
            10: R["blue"][1],
            11: R["blue"][5],
            12: R["blue"][1],
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        5,
        {
            2: R["steel"][4],
            3: R["blue"][1],
            4: R["blue"][4],
            5: R["blue"][1],
            6: R["blue"][5],
            7: R["white"][6],   # central orbital schematic node
            8: R["blue"][5],
            9: R["blue"][4],
            10: R["blue"][1],
            11: R["blue"][4],
            12: R["blue"][1],
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        6,
        {
            2: R["steel"][3],
            3: R["blue"][1],
            4: R["blue"][3],
            5: R["blue"][4],
            6: R["blue"][1],
            7: R["blue"][4],
            8: R["blue"][1],
            9: R["blue"][4],
            10: R["blue"][5],
            11: R["blue"][4],
            12: R["teal"][5],   # green-cyan sync indicator dot
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        7,
        {
            2: R["kuro"][2],
            3: R["steel"][3],
            4: R["blue"][3],
            5: R["blue"][3],
            6: R["steel"][3],
            7: R["blue"][3],
            8: R["blue"][3],
            9: R["steel"][3],
            10: R["blue"][3],
            11: R["blue"][3],
            12: R["steel"][2],
            13: R["kuro"][1],
        },
    )

    # Counter (y=11..17): Holographic data pad rack (x=2..8) + twin plasma tool cells (x=9..13)
    put_row(
        c,
        11,
        {
            3: R["white"][6],   # data pad #1 top edge
            4: R["glass"][6],
            5: R["white"][6],   # data pad #2 top edge
            6: R["blue"][5],
            7: R["glass"][6],   # data pad #3 top edge
            10: R["white"][6],  # plasma cell #1 cap
            12: R["coolwhite"][5],  # plasma cell #2 cap
        },
    )
    put_row(
        c,
        12,
        {
            3: R["glass"][6],
            4: R["blue"][4],
            5: R["glass"][6],
            6: R["blue"][4],
            7: R["blue"][5],
            8: R["blue"][3],
            9: R["steel"][4],
            10: R["glass"][6],  # cyan plasma cell core
            11: R["steel"][3],
            12: R["orange"][5], # high-output amber plasma tool cell
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["steel"][4],
            3: R["blue"][5],
            4: R["glass"][5],
            5: R["white"][6],
            6: R["blue"][4],
            7: R["glass"][6],
            8: R["blue"][3],
            9: R["steel"][3],
            10: R["teal"][5],
            11: R["kuro"][2],
            12: R["orange"][4],
            13: R["steel"][2],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["coolwhite"][4],
            3: R["blue"][4],
            4: R["kuro"][2],
            5: R["blue"][4],
            6: R["kuro"][2],
            7: R["blue"][4],
            8: R["steel"][3],
            9: R["steel"][4],
            10: R["teal"][4],
            11: R["kuro"][2],
            12: R["orange"][4],
            13: R["steel"][2],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["coolwhite"][4],
            3: R["steel"][5],
            4: R["blue"][5],    # dock slot LED #1
            5: R["steel"][4],
            6: R["blue"][5],    # dock slot LED #2
            7: R["steel"][4],
            8: R["blue"][4],    # dock slot LED #3
            9: R["coolwhite"][3],
            10: R["steel"][5],
            11: R["steel"][3],
            12: R["steel"][4],
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][4],
            3: R["steel"][4],
            4: R["steel"][3],
            5: R["steel"][3],
            6: R["steel"][3],
            7: R["steel"][2],
            8: R["kuro"][2],
            9: R["steel"][3],
            10: R["steel"][4],
            11: R["steel"][3],
            12: R["steel"][3],
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["kuro"][2],
            8: R["steel"][2],
            9: R["steel"][2],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


def build_ov_med(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay: cryo-stim canister rack,
    sterile white/teal med-scanner console, cross icon LED.
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Header (y=1..7, x=3..13): Sterile white/teal clinical lightbox w/ crisp 3x3 cross icon LED
    put_row(c, 1, {5: R["coolwhite"][4], 11: R["coolwhite"][3]})
    put_row(
        c,
        2,
        {
            3: R["white"][5],
            4: R["white"][6],
            5: R["white"][6],
            6: R["white"][6],
            7: R["white"][6],
            8: R["white"][5],
            9: R["white"][5],
            10: R["white"][5],
            11: R["coolwhite"][5],
            12: R["coolwhite"][4],
            13: R["coolwhite"][3],
        },
    )
    put_row(
        c,
        3,
        {
            3: R["white"][6],
            4: R["teal"][0],
            5: R["teal"][0],
            6: R["teal"][5],    # vertical top arm of glowing medical cross LED
            7: R["teal"][0],
            8: R["teal"][0],
            9: R["teal"][1],
            10: R["white"][6],  # crisp bio-pulse ECG peak
            11: R["teal"][1],
            12: R["teal"][0],
            13: R["coolwhite"][4],
        },
    )
    put_row(
        c,
        4,
        {
            3: R["white"][6],
            4: R["teal"][0],
            5: R["teal"][5],    # left horizontal arm of cross LED
            6: R["white"][6],   # bright sterile white cross core
            7: R["teal"][5],    # right horizontal arm of cross LED
            8: R["teal"][0],
            9: R["teal"][4],    # ECG line
            10: R["teal"][5],
            11: R["teal"][4],
            12: R["teal"][4],
            13: R["coolwhite"][4],
        },
    )
    put_row(
        c,
        5,
        {
            3: R["white"][5],
            4: R["teal"][0],
            5: R["teal"][0],
            6: R["teal"][5],    # vertical bottom arm of glowing medical cross LED
            7: R["teal"][0],
            8: R["teal"][0],
            9: R["teal"][1],
            10: R["teal"][1],
            11: R["green"][5],  # med-bay sterile ready dot
            12: R["teal"][0],
            13: R["coolwhite"][3],
        },
    )
    put_row(
        c,
        6,
        {
            3: R["coolwhite"][4],
            4: R["coolwhite"][5],
            5: R["teal"][4],
            6: R["teal"][5],
            7: R["teal"][4],
            8: R["coolwhite"][4],
            9: R["coolwhite"][4],
            10: R["teal"][4],
            11: R["teal"][4],
            12: R["coolwhite"][3],
            13: R["steel"][4],
        },
    )
    put_row(
        c,
        7,
        {
            4: R["steel"][3],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["kuro"][2],
            8: R["steel"][3],
            9: R["kuro"][2],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["steel"][2],
        },
    )

    # Counter (y=11..17): Cryo-stim canister rack (x=2..6) + 1px separation + sterile white/teal med-scanner console (x=8..13)
    put_row(
        c,
        11,
        {
            3: R["white"][6],   # cryo-stim vial #1 injector cap
            5: R["white"][6],   # cryo-stim vial #2 injector cap
            9: R["white"][6],   # sterile med-scanner upper hood
            10: R["white"][6],
            11: R["white"][5],
            12: R["coolwhite"][4],
        },
    )
    put_row(
        c,
        12,
        {
            2: R["coolwhite"][4],
            3: R["glass"][6],   # glowing ice-cyan cryo-stim canister #1
            4: R["kuro"][2],
            5: R["teal"][5],    # glowing cryo-teal stim canister #2
            6: R["steel"][3],
            8: R["white"][6],
            9: R["teal"][0],    # angled bio-scanner display screen
            10: R["teal"][5],
            11: R["white"][6],  # glowing diagnostic scan reticle
            12: R["teal"][4],
            13: R["coolwhite"][4],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["white"][5],
            3: R["teal"][5],
            4: R["kuro"][2],
            5: R["glass"][6],
            6: R["steel"][3],
            8: R["white"][6],
            9: R["teal"][4],
            10: R["green"][5],
            11: R["teal"][4],
            12: R["teal"][0],
            13: R["coolwhite"][3],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["coolwhite"][4],
            3: R["teal"][4],
            4: R["steel"][4],
            5: R["teal"][4],
            6: R["steel"][2],
            8: R["white"][5],
            9: R["white"][6],
            10: R["white"][5],
            11: R["coolwhite"][5],
            12: R["teal"][5],   # teal med-console stripe
            13: R["coolwhite"][3],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["white"][5],
            3: R["coolwhite"][5],
            4: R["coolwhite"][4],
            5: R["coolwhite"][4],
            6: R["steel"][3],
            8: R["coolwhite"][5],
            9: R["teal"][4],    # sterile teal trim band
            10: R["teal"][5],
            11: R["teal"][4],
            12: R["white"][5],
            13: R["steel"][4],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["coolwhite"][4],
            3: R["coolwhite"][3],
            4: R["steel"][4],
            5: R["steel"][3],
            6: R["kuro"][2],
            8: R["coolwhite"][4],
            9: R["coolwhite"][4],
            10: R["coolwhite"][3],
            11: R["steel"][4],
            12: R["steel"][3],
            13: R["kuro"][2],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["steel"][2],
            8: R["steel"][2],
            9: R["kuro"][2],
            10: R["kuro"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


def build_ov_synth(pal: LoadedPalette) -> np.ndarray:
    """16x32 transparent upper overlay: glowing amber/cyan nutrient drink tubes,
    espresso synthesizer, cup dispenser.
    """
    R = pal.ramps
    c = new_canvas(16, 32)

    # Header (y=2..7, x=2..13): Dual amber/cyan orbital beverage board w/ synth-cup icon
    put_row(c, 2, {4: R["steel"][4], 11: R["steel"][3]})
    put_row(
        c,
        3,
        {
            2: R["steel"][4],
            3: R["orange"][5],
            4: R["orange"][5],
            5: R["orange"][4],
            6: R["orange"][4],
            7: R["coolwhite"][4],
            8: R["coolwhite"][4],
            9: R["glass"][6],
            10: R["teal"][5],
            11: R["glass"][6],
            12: R["teal"][4],
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        4,
        {
            2: R["orange"][4],
            3: R["kuro"][1],
            4: R["orange"][5],  # amber level pip
            5: R["orange"][4],
            6: R["kuro"][1],
            7: R["white"][6],   # synth-espresso cup rim left
            8: R["orange"][5],  # glowing crema
            9: R["white"][5],   # cup rim right
            10: R["kuro"][1],
            11: R["glass"][6],  # cyan level pip
            12: R["kuro"][1],
            13: R["teal"][4],
        },
    )
    put_row(
        c,
        5,
        {
            2: R["orange"][5],
            3: R["kuro"][1],
            4: R["kuro"][1],
            5: R["kuro"][1],
            6: R["kuro"][1],
            7: R["white"][6],   # cup body
            8: R["white"][5],
            9: R["teal"][4],    # cup handle/accent
            10: R["kuro"][1],
            11: R["teal"][5],
            12: R["kuro"][1],
            13: R["glass"][6],
        },
    )
    put_row(
        c,
        6,
        {
            2: R["orange"][3],
            3: R["kuro"][1],
            4: R["orange"][4],
            5: R["orange"][4],
            6: R["kuro"][1],
            7: R["coolwhite"][4],  # saucer
            8: R["coolwhite"][4],
            9: R["coolwhite"][3],
            10: R["kuro"][1],
            11: R["teal"][4],
            12: R["kuro"][1],
            13: R["teal"][3],
        },
    )
    put_row(
        c,
        7,
        {
            2: R["kuro"][2],
            3: R["orange"][4],
            4: R["orange"][3],
            5: R["orange"][3],
            6: R["steel"][3],
            7: R["steel"][4],
            8: R["steel"][4],
            9: R["steel"][3],
            10: R["teal"][4],
            11: R["teal"][4],
            12: R["teal"][3],
            13: R["kuro"][2],
        },
    )

    # Counter (y=11..17):
    #   x=2..5: Twin glowing amber (x=2..3) & cyan (x=4..5) cylindrical nutrient drink tubes
    #   x=7..10: Brushed titanium/dark-alloy espresso synthesizer + gleaming white cup
    #   x=12..13: Vertical zero-G cup stack dispenser
    put_row(
        c,
        11,
        {
            2: R["coolwhite"][5],  # amber tube top cap
            3: R["steel"][4],
            4: R["coolwhite"][5],  # cyan tube top cap
            5: R["steel"][4],
            7: R["white"][5],      # espresso synthesizer top hopper
            8: R["coolwhite"][4],
            9: R["coolwhite"][3],
            10: R["steel"][4],
            12: R["white"][6],     # cup dispenser top dome
            13: R["coolwhite"][4],
        },
    )
    put_row(
        c,
        12,
        {
            2: R["orange"][5],     # glowing golden-amber nutrient fluid
            3: R["orange"][4],
            4: R["white"][6],      # glowing ice-cyan nutrient fluid specular
            5: R["glass"][6],
            7: R["coolwhite"][4],
            8: R["steel"][4],
            9: R["orange"][5],     # amber pressure gauge LED
            10: R["steel"][3],
            12: R["white"][6],     # stacked cup sleeve #1
            13: R["steel"][4],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["orange"][5],
            3: R["orange"][3],
            4: R["glass"][6],
            5: R["teal"][5],
            7: R["steel"][4],
            8: R["kuro"][1],       # recessed dark brew chamber
            9: R["steel"][4],      # dual brew spout
            10: R["kuro"][2],
            12: R["teal"][4],      # dispenser collar ring
            13: R["teal"][3],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["orange"][4],
            3: R["orange"][3],
            4: R["teal"][5],
            5: R["teal"][4],
            7: R["steel"][4],
            8: R["white"][6],      # gleaming white synth-cup inside dark brew alcove
            9: R["orange"][4],     # fresh synth-espresso crema
            10: R["kuro"][1],
            12: R["white"][6],     # stacked cup #2
            13: R["coolwhite"][3],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["orange"][4],
            3: R["orange"][2],
            4: R["teal"][4],
            5: R["teal"][3],
            7: R["steel"][4],
            8: R["white"][5],
            9: R["coolwhite"][3],
            10: R["kuro"][2],
            12: R["white"][5],     # bottom dispense cup ready to pull
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][5],
            3: R["steel"][4],
            4: R["steel"][4],
            5: R["steel"][3],
            7: R["steel"][5],
            8: R["steel"][4],
            9: R["steel"][3],
            10: R["kuro"][2],
            12: R["coolwhite"][4],
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        17,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["steel"][2],
            7: R["steel"][2],
            8: R["kuro"][2],
            9: R["kuro"][2],
            10: R["steel"][2],
            12: R["kuro"][2],
            13: R["steel"][2],
        },
    )
    return c


# ---------------------------------------------------------------------------
# 4. Lower Courtyard Snap (32x32): sf-stall2-seat-pod.png
#    Sleek alloy space-concourse bench(es) + compact circular holo-table
#    with ration tray + grounded contact shadow
# ---------------------------------------------------------------------------


def _draw_concourse_pod_bench(
    c: np.ndarray,
    pal: LoadedPalette,
    x0: int,
    side: str,
) -> None:
    """Draw a 7px-wide (x0..x0+6), 17px-tall (y=9..25) 3/4 sleek alloy space-concourse
    2-seat booth bench facing inward ('left' faces East; 'right' faces West).
    """
    R = pal.ramps

    # Grounded contact shadow beneath cantilevered alloy skids (y=24..26)
    for sy in (24, 25):
        for sx in range(x0 + 1, x0 + 6):
            px(c, sx, sy, R["ink"][0])
    for sx in range(x0 + 1, x0 + 6):
        px(c, sx, 26, R["ink"][0])

    # Lower cantilevered dark-titanium leg skids (y=22..25)
    for sx in range(x0 + 1, x0 + 6):
        px(c, sx, 23, R["steel"][3] if sx <= x0 + 3 else R["kuro"][2])
        px(c, sx, 24, R["coolwhite"][3] if sx == x0 + 2 else R["steel"][2])
    px(c, x0 + 1, 25, R["kuro"][1])
    px(c, x0 + 2, 25, R["steel"][3])
    px(c, x0 + 3, 25, R["steel"][2])
    px(c, x0 + 4, 25, R["kuro"][1])

    if side == "left":
        # Outer white/cool-steel chamfered backrest shell on West (x0..x0+2), padded cushion on East (x0+2..x0+6)
        # Top chamfered cap of backrest + upper armrest (y=9..10)
        put_row(c, 9, {x0 + 1: R["white"][6], x0 + 2: R["white"][6], x0 + 3: R["coolwhite"][5], x0 + 4: R["coolwhite"][4]})
        put_row(
            c,
            10,
            {
                x0: R["white"][5],
                x0 + 1: R["white"][6],
                x0 + 2: R["coolwhite"][4],
                x0 + 3: R["tile"][4],
                x0 + 4: R["tile"][4],
                x0 + 5: R["steel"][4],
            },
        )
        # Main 2-person bench body (y=11..20)
        for by in range(11, 21):
            is_seam = by == 15  # ergonomic two-seat cushion divider
            px(c, x0, by, R["white"][5] if by <= 16 else R["coolwhite"][4])
            px(c, x0 + 1, by, R["white"][6] if by <= 14 else R["coolwhite"][5])
            px(c, x0 + 2, by, R["steel"][4] if not is_seam else R["kuro"][2])
            # Padded orbital slate-blue seat cushion (x0+3..x0+5) + inner seat lip (x0+6)
            if is_seam:
                px(c, x0 + 3, by, R["tile"][1])
                px(c, x0 + 4, by, R["tile"][1])
                px(c, x0 + 5, by, R["tile"][1])
                px(c, x0 + 6, by, R["kuro"][2])
            else:
                px(c, x0 + 3, by, R["tile"][4] if by <= 14 else R["tile"][3])
                px(c, x0 + 4, by, R["tile"][3])
                px(c, x0 + 5, by, R["tile"][2])
                px(c, x0 + 6, by, R["teal"][4] if by in (12, 13, 17, 18) else R["steel"][3])

        # Front chamfered alloy armrest & cyan under-seat trim (y=21..22)
        put_row(
            c,
            21,
            {
                x0: R["coolwhite"][3],
                x0 + 1: R["white"][5],
                x0 + 2: R["coolwhite"][4],
                x0 + 3: R["coolwhite"][4],
                x0 + 4: R["steel"][5],
                x0 + 5: R["steel"][4],
                x0 + 6: R["steel"][2],
            },
        )
        put_row(
            c,
            22,
            {
                x0 + 1: R["steel"][3],
                x0 + 2: R["glass"][6],  # sleek cyan pod LED strip on bench front
                x0 + 3: R["teal"][4],
                x0 + 4: R["teal"][4],
                x0 + 5: R["steel"][2],
            },
        )
    else:
        # Right bench facing West: padded seat on West (x0..x0+3), chamfered white/titanium backrest shell on East (x0+4..x0+6)
        put_row(c, 9, {x0 + 2: R["coolwhite"][4], x0 + 3: R["white"][5], x0 + 4: R["white"][6], x0 + 5: R["coolwhite"][4]})
        put_row(
            c,
            10,
            {
                x0 + 1: R["steel"][4],
                x0 + 2: R["tile"][4],
                x0 + 3: R["tile"][3],
                x0 + 4: R["coolwhite"][4],
                x0 + 5: R["white"][5],
                x0 + 6: R["coolwhite"][2],
            },
        )
        for by in range(11, 21):
            is_seam = by == 15
            if is_seam:
                px(c, x0, by, R["kuro"][2])
                px(c, x0 + 1, by, R["tile"][1])
                px(c, x0 + 2, by, R["tile"][1])
                px(c, x0 + 3, by, R["tile"][1])
            else:
                px(c, x0, by, R["teal"][4] if by in (12, 13, 17, 18) else R["steel"][4])
                px(c, x0 + 1, by, R["tile"][4] if by <= 14 else R["tile"][3])
                px(c, x0 + 2, by, R["tile"][3])
                px(c, x0 + 3, by, R["tile"][2])
            px(c, x0 + 4, by, R["kuro"][2] if is_seam else R["steel"][3])
            px(c, x0 + 5, by, R["white"][5] if by <= 15 else R["coolwhite"][4])
            px(c, x0 + 6, by, R["coolwhite"][2] if by <= 15 else R["steel"][3])

        put_row(
            c,
            21,
            {
                x0: R["steel"][4],
                x0 + 1: R["coolwhite"][4],
                x0 + 2: R["coolwhite"][4],
                x0 + 3: R["steel"][5],
                x0 + 4: R["coolwhite"][3],
                x0 + 5: R["coolwhite"][3],
                x0 + 6: R["steel"][2],
            },
        )
        put_row(
            c,
            22,
            {
                x0 + 1: R["steel"][3],
                x0 + 2: R["teal"][4],
                x0 + 3: R["teal"][4],
                x0 + 4: R["teal"][3],
                x0 + 5: R["steel"][2],
            },
        )


def build_seat_pod(pal: LoadedPalette) -> np.ndarray:
    """32x32 lower courtyard snap: sleek alloy space-concourse twin booth benches +
    compact circular holo-table with compartmentalized ration tray + grounded contact shadow.
    """
    R = pal.ramps
    c = new_canvas(32, 32)

    # 1. Sleek alloy space-concourse pod benches flanking the central holo-table
    _draw_concourse_pod_bench(c, pal, x0=2, side="left")
    _draw_concourse_pod_bench(c, pal, x0=23, side="right")

    # 2. Central Compact Circular Holo-Table Grounded Contact Shadow (y=24..27, crisp ink[0])
    shadow_rows = {
        24: (11, 20),
        25: (11, 21),
        26: (12, 20),
        27: (13, 19),
    }
    for sy, (sx0, sx1) in shadow_rows.items():
        hline(c, sx0, sx1, sy, R["ink"][0])

    # 3. Flared Circular Titanium Pedestal Base & Column (x=12..19, y=17..25)
    put_row(
        c,
        25,
        {
            13: R["steel"][3],
            14: R["coolwhite"][3],
            15: R["steel"][4],
            16: R["steel"][3],
            17: R["steel"][2],
            18: R["kuro"][2],
        },
    )
    put_row(
        c,
        24,
        {
            12: R["steel"][3],
            13: R["white"][5],
            14: R["coolwhite"][4],
            15: R["steel"][5],
            16: R["steel"][4],
            17: R["steel"][3],
            18: R["steel"][2],
            19: R["kuro"][2],
        },
    )
    put_row(
        c,
        23,
        {
            13: R["coolwhite"][4],
            14: R["teal"][4],   # glowing cyan base ring accent
            15: R["glass"][6],
            16: R["teal"][4],
            17: R["teal"][3],
            18: R["steel"][2],
        },
    )
    for py in range(19, 23):
        px(c, 14, py, R["white"][5] if py <= 20 else R["coolwhite"][4])
        px(c, 15, py, R["coolwhite"][4])
        px(c, 16, py, R["steel"][4])
        px(c, 17, py, R["steel"][2])

    # 4. 3/4 Elliptical Circular Holo-Table Top (x=10..21, y=10..18, dining height between benches)
    #    Brushed white/titanium outer bezel + glowing translucent cyan/blue holo-emitter disc
    table_spans = {
        10: (13, 18),
        11: (11, 20),
        12: (10, 21),
        13: (10, 21),
        14: (10, 21),
        15: (10, 21),
        16: (11, 20),
        17: (13, 18),
    }
    for ty, (tx0, tx1) in table_spans.items():
        for tx in range(tx0, tx1 + 1):
            is_outer = ty in (10, 17) or tx in (tx0, tx1)
            is_ring = (
                (ty in (11, 16) and tx in (tx0 + 1, tx1 - 1))
                or (ty in (11, 16) and tx0 + 2 <= tx <= tx1 - 2)
                or (12 <= ty <= 15 and tx in (tx0 + 1, tx1 - 1))
            )
            if is_outer:
                # Chamfered white/titanium circular rim
                if ty <= 13 and tx <= 16:
                    col = R["white"][6]
                elif ty <= 15 and tx <= 18:
                    col = R["coolwhite"][4]
                else:
                    col = R["steel"][4]
                px(c, tx, ty, col)
            elif is_ring:
                # Bright glowing cyan holographic emitter ring
                col = R["glass"][6] if (ty <= 13 and tx <= 16) else R["teal"][4]
                px(c, tx, ty, col)
            else:
                # Deep sapphire-cyan holo-display core
                col = R["blue"][3] if (tx + ty) % 2 == 0 else R["glass"][3]
                px(c, tx, ty, col)

    # Under-table 3/4 front bevel & glowing cyan holo-collar (y=17..18)
    for tx in (11, 12):
        px(c, tx, 17, R["teal"][4])
    for tx in range(13, 19):
        px(c, tx, 18, R["teal"][4] if tx <= 15 else R["teal"][3])
    for tx in (19, 20):
        px(c, tx, 17, R["steel"][3])

    # 5. Compartmentalized Alloy Ration Tray + Synth Cup on Holo-Table (x=12..19, y=11..14)
    #    Tray rim & compartments (x=12..16, y=12..14) + glowing synth-cup (x=18..19, y=11..13)
    put_row(c, 11, {18: R["white"][6], 19: R["coolwhite"][4]})      # synth-cup rim
    put_row(
        c,
        12,
        {
            12: R["white"][5],
            13: R["orange"][5],  # warm golden ration compartment
            14: R["orange"][4],
            15: R["white"][5],
            16: R["green"][5],   # emerald nutrient gel cube
            18: R["glass"][6],   # glowing cyan drink fill
            19: R["teal"][4],
        },
    )
    put_row(
        c,
        13,
        {
            12: R["coolwhite"][4],
            13: R["orange"][4],
            14: R["white"][6],   # mini ration bowl highlight
            15: R["coolwhite"][4],
            16: R["coolwhite"][3],
            18: R["coolwhite"][4],
            19: R["steel"][3],
        },
    )
    put_row(
        c,
        14,
        {
            12: R["steel"][4],
            13: R["steel"][4],
            14: R["steel"][3],
            15: R["steel"][3],
            16: R["kuro"][2],
        },
    )
    return c


# ---------------------------------------------------------------------------
# 5. Mechanical Seam, Overlay Transparency/Alignment & Preview Verification
# ---------------------------------------------------------------------------


def check_seam(arr_left: np.ndarray, x_left: int, arr_right: np.ndarray, x_right: int, label: str) -> None:
    a = arr_left[:, x_left, :]
    b = arr_right[:, x_right, :]
    alpha_mismatch = int(((a[:, 3] == 255) != (b[:, 3] == 255)).sum())
    exact_pixel_mismatch = int((a != b).any(axis=1).sum())
    max_rgb_diff = int(np.abs(a[:, :3].astype(int) - b[:, :3].astype(int)).max())
    print(
        f"[SEAM] {label:24s} | rows={a.shape[0]:2d} | alpha_mismatch={alpha_mismatch} | "
        f"pixel_mismatch_rows={exact_pixel_mismatch} | max_rgb_diff={max_rgb_diff}"
    )
    if alpha_mismatch != 0 or exact_pixel_mismatch != 0:
        raise ValueError(f"Seam continuity check failed for {label}")


def check_overlay_gate(name: str, arr: np.ndarray) -> float:
    if arr.shape != (32, 16, 4):
        raise ValueError(f"{name}: expected shape (32, 16, 4), got {arr.shape}")
    alpha = arr[:, :, 3]
    total_px = 32 * 16
    opaque_px = int((alpha == 255).sum())
    trans_ratio = (total_px - opaque_px) / total_px
    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45")
    if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
        raise ValueError(f"{name}: overlay pixels must not touch x=0 or x=15 side seams")
    if int(alpha[0:9, :].sum()) == 0:
        raise ValueError(f"{name}: missing header pixels in y=0..8")
    if int(alpha[9:11, :].sum()) != 0:
        raise ValueError(f"{name}: y=9..10 gap between header (y=0..8) and counter (y=11..18) must stay clear")
    if int(alpha[11:19, :].sum()) == 0:
        raise ValueError(f"{name}: missing counter pixels in y=11..18")
    if int(alpha[18:, :].sum()) != 0:
        raise ValueError(f"{name}: y=18..31 counter lip & lower hull must stay uncovered")
    return trans_ratio


def alpha_over(dst: np.ndarray, src: np.ndarray, ox: int, oy: int) -> None:
    sh, sw, _ = src.shape
    for y in range(sh):
        for x in range(sw):
            if src[y, x, 3] == 255:
                dst[oy + y, ox + x] = src[y, x]


def build_station_deck_ground(w: int, h: int, pal: LoadedPalette) -> np.ndarray:
    """Dark neutral space-station concourse deck using non-dark0 locked palette grays."""
    R = pal.ramps
    g = new_canvas(w, h)
    for y in range(h):
        for x in range(w):
            if x % 16 == 0 or y % 16 == 0:
                col = R["pavement"][0]
            elif (x % 16 in (2, 14)) and (y % 16 in (2, 14)):
                col = R["tarmac"][1]
            else:
                col = R["asphalt"][1]
            px(g, x, y, col)
    return g


def render_preview_4x(parts: dict[str, np.ndarray], pal: LoadedPalette, out_path: Path) -> None:
    """Render 768x384 (4x of 192x96) composite preview on dark neutral station deck:
      - Top-Left  (x=4..67,  y=4..51):  4x3 Assembled Kiosk A w/ ov-noodle & ov-synth
      - Top-Mid   (x=72..135, y=4..51): 4x3 Assembled Kiosk B w/ ov-tech & ov-med
      - Top-Right (x=148..179, y=12..43): 32x32 sf-stall2-seat-pod on station deck
      - Bot-Left  (x=20..51, y=58..89): 32x32 sf-stall2-seat-pod snapped in front of Kiosk A
      - Bot-Mid   (x=72..141, y=58..89): 4 raw overlays (16x32 each) on two-tone dark checker
      - Bot-Right (x=148..179, y=58..89): Raw 32x32 sf-stall2-seat-pod on two-tone dark checker
    """
    R = pal.ramps
    stage_w, stage_h = 192, 96
    stage = build_station_deck_ground(stage_w, stage_h, pal)

    def fill_checker(ox: int, oy: int, w: int, h: int) -> None:
        for y in range(h):
            for x in range(w):
                chk = R["asphalt"][2] if ((x // 2) + (y // 2)) % 2 == 0 else R["tarmac"][0]
                px(stage, ox + x, oy + y, chk)

    def draw_kiosk_4x3(ox: int, oy: int, ov_col1: str, ov_col2: str) -> None:
        roofs = [
            parts["sf-stall2-roof-l.png"],
            parts["sf-stall2-roof-m.png"],
            parts["sf-stall2-roof-m.png"],
            parts["sf-stall2-roof-r.png"],
        ]
        bays = [
            parts["sf-stall2-bay-l.png"],
            parts["sf-stall2-bay-m.png"],
            parts["sf-stall2-bay-m.png"],
            parts["sf-stall2-bay-r.png"],
        ]
        for idx, r_arr in enumerate(roofs):
            alpha_over(stage, r_arr, ox + idx * 16, oy)
        for idx, b_arr in enumerate(bays):
            alpha_over(stage, b_arr, ox + idx * 16, oy + 16)
        alpha_over(stage, parts[ov_col1], ox + 16, oy + 16)
        alpha_over(stage, parts[ov_col2], ox + 32, oy + 16)

    # 1. Two 4x3 assembled kiosks showing all 4 overlays mounted cleanly
    draw_kiosk_4x3(4, 4, "sf-stall2-ov-noodle.png", "sf-stall2-ov-synth.png")
    draw_kiosk_4x3(72, 4, "sf-stall2-ov-tech.png", "sf-stall2-ov-med.png")

    # 2. Pod seating on dark neutral deck (in front of Kiosk A + standalone top-right)
    alpha_over(stage, parts["sf-stall2-seat-pod.png"], 20, 58)
    alpha_over(stage, parts["sf-stall2-seat-pod.png"], 148, 12)

    # 3. Raw overlays + raw pod seating over dark two-tone alpha checkerboard
    raw_overlays = [
        "sf-stall2-ov-noodle.png",
        "sf-stall2-ov-tech.png",
        "sf-stall2-ov-med.png",
        "sf-stall2-ov-synth.png",
    ]
    rx = 72
    for ov_name in raw_overlays:
        fill_checker(rx, 58, 16, 32)
        alpha_over(stage, parts[ov_name], rx, 58)
        rx += 18

    fill_checker(148, 58, 32, 32)
    alpha_over(stage, parts["sf-stall2-seat-pod.png"], 148, 58)

    im_1x = Image.fromarray(stage, mode="RGBA")
    im_4x = im_1x.resize((stage_w * 4, stage_h * 4), resample=Image.Resampling.NEAREST)
    im_4x.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    print(f"Loaded locked palette '{pal.name}' ({len(pal.allowed_rgb)} allowed RGB colors)")
    print("-" * 108)

    parts: dict[str, np.ndarray] = {
        "sf-stall2-roof-l.png": build_roof_l(pal),
        "sf-stall2-roof-m.png": build_roof_m(pal),
        "sf-stall2-roof-r.png": build_roof_r(pal),
        "sf-stall2-bay-l.png": build_bay_l(pal),
        "sf-stall2-bay-m.png": build_bay_m(pal),
        "sf-stall2-bay-r.png": build_bay_r(pal),
        "sf-stall2-ov-noodle.png": build_ov_noodle(pal),
        "sf-stall2-ov-tech.png": build_ov_tech(pal),
        "sf-stall2-ov-med.png": build_ov_med(pal),
        "sf-stall2-ov-synth.png": build_ov_synth(pal),
        "sf-stall2-seat-pod.png": build_seat_pod(pal),
    }

    if len(parts) != 11:
        raise ValueError(f"Expected 11 parts, got {len(parts)}")

    # Verify overlay transparency (>=45%) and header/counter alignment
    overlay_names = [
        "sf-stall2-ov-noodle.png",
        "sf-stall2-ov-tech.png",
        "sf-stall2-ov-med.png",
        "sf-stall2-ov-synth.png",
    ]
    trans_ratios: dict[str, float] = {}
    for ov_name in overlay_names:
        trans_ratios[ov_name] = check_overlay_gate(ov_name, parts[ov_name])

    # Save & verify every part PNG with verify_part_image(path, pal)
    for fname, arr in parts.items():
        out_path = PARTS_DIR / fname
        im = Image.fromarray(arr, mode="RGBA")
        im.save(out_path)
        rep = verify_part_image(out_path, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"[PART] {fname:25s} | ok={str(rep.ok):5s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:4.1f}%) | "
            f"cols={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"blk={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"Mechanical verification failed for {out_path}: {rep.errors}")

    print("-" * 108)
    # Verify exact horizontal seam continuity
    check_seam(parts["sf-stall2-roof-l.png"], 15, parts["sf-stall2-roof-m.png"], 0, "roof-l[15] == roof-m[0]")
    check_seam(parts["sf-stall2-roof-m.png"], 15, parts["sf-stall2-roof-m.png"], 0, "roof-m[15] == roof-m[0]")
    check_seam(parts["sf-stall2-roof-m.png"], 15, parts["sf-stall2-roof-r.png"], 0, "roof-m[15] == roof-r[0]")
    check_seam(parts["sf-stall2-bay-l.png"], 15, parts["sf-stall2-bay-m.png"], 0, "bay-l[15]  == bay-m[0]")
    check_seam(parts["sf-stall2-bay-m.png"], 15, parts["sf-stall2-bay-m.png"], 0, "bay-m[15]  == bay-m[0]")
    check_seam(parts["sf-stall2-bay-m.png"], 15, parts["sf-stall2-bay-r.png"], 0, "bay-m[15]  == bay-r[0]")

    print("-" * 108)
    # Render & mechanically verify preview_4x.png as well
    preview_path = OUT_ROOT / "preview_4x.png"
    render_preview_4x(parts, pal, preview_path)
    prev_rep = verify_part_image(preview_path, pal)
    print(
        f"[PREV] {preview_path.name:25s} | ok={str(prev_rep.ok):5s} | {prev_rep.width}x{prev_rep.height} | "
        f"cols={prev_rep.unique_colors:2d} | pv={prev_rep.palette_violations} av={prev_rep.alpha_violations} "
        f"blk={prev_rep.pure_black_pixels} dark0={prev_rep.interior_dark0_ratio:.3f}"
    )
    if not prev_rep.ok or prev_rep.palette_violations != 0 or prev_rep.alpha_violations != 0 or prev_rep.pure_black_pixels != 0:
        raise ValueError(f"Preview verification failed for {preview_path}: {prev_rep.errors}")


if __name__ == "__main__":
    main()
