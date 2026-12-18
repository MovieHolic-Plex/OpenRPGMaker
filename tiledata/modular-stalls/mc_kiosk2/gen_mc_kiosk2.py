#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Kiosk Kit for modern_city (mc_kiosk2, prefix mc-kiosk2).

Strict 3/4 Orthographic RPG top-down pixel art using locked fable-city.json palette.
Outputs (inside scratch wave2c_draw/mc_kiosk2/ only):
  1. parts/mc-kiosk2-roof-l.png   (16x16)
  2. parts/mc-kiosk2-roof-m.png   (16x16)
  3. parts/mc-kiosk2-roof-r.png   (16x16)
  4. parts/mc-kiosk2-bay-l.png    (16x32)
  5. parts/mc-kiosk2-bay-m.png    (16x32)
  6. parts/mc-kiosk2-bay-r.png    (16x32)
  7. parts/mc-kiosk2-ov-news.png  (16x32)
  8. parts/mc-kiosk2-ov-coffee.png (16x32)
  9. parts/mc-kiosk2-ov-flowers.png (16x32)
 10. parts/mc-kiosk2-ov-snacks.png (16x32)
 11. parts/mc-kiosk2-seat-cafe.png (32x32)
 12. preview_4x.png               (4x nearest-neighbor composite showcase)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
OUT_ROOT = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2c_draw/mc_kiosk2"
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
# 1. Structural Canopy Roof Parts (16x16): roof-l, roof-m, roof-r
# ---------------------------------------------------------------------------

def roof_core_rgb(pal: LoadedPalette, x: int, y: int) -> RGB | None:
    """Periodic 4px standing-seam warm sunlit zinc/steel flat canopy roof + deep navy fascia strip.

    4px periodicity:
      phase = x % 4
      phase in (0, 3) -> flat warm-lit coated metal pan (ensures col[0] == col[15]!)
      phase == 1      -> standing-seam shadow groove
      phase == 2      -> NW-sunlit standing-seam rib crest
    """
    R = pal.ramps
    phase = x % 4

    if y < 2:
        return None
    if y == 2:
        # Crisp north coping contour
        return R["kuro"][0]
    if y == 3:
        # Rear sunlit architectural coping bar (warm cream-steel highlight)
        if phase == 1:
            return R["steel"][5]
        if phase == 2:
            return R["white"][6]
        return R["coolwhite"][5]
    if y == 4:
        # Coping under-seam shadow groove onto flat roof deck
        if phase == 2:
            return R["coolwhite"][4]
        return R["steel"][3]

    # y=5..9: Flat cantilevered standing-seam metal roof top deck (warm sunlit metal top)
    if y == 5:
        if phase == 1:
            return R["steel"][4]
        if phase == 2:
            return R["white"][5]
        return R["concrete"][6]
    if y == 6:
        if phase == 1:
            return R["steel"][4]
        if phase == 2:
            return R["coolwhite"][5]
        return R["concrete"][5]
    if y == 7:
        if phase == 1:
            return R["steel"][3]
        if phase == 2:
            return R["coolwhite"][4]
        return R["coolwhite"][3]
    if y == 8:
        if phase == 1:
            return R["steel"][3]
        if phase == 2:
            return R["steel"][6]
        return R["steel"][5]
    if y == 9:
        if phase == 1:
            return R["kawara"][3]
        if phase == 2:
            return R["steel"][5]
        return R["steel"][4]

    # y=10: Recessed front rainwater gutter channel behind cornice
    if y == 10:
        if phase == 1:
            return R["kawara"][2]
        if phase == 2:
            return R["steel"][4]
        return R["kawara"][3]

    # y=11: Crisp anodized steel front cornice molding
    if y == 11:
        if phase == 2:
            return R["white"][6]
        if phase == 1:
            return R["steel"][5]
        return R["coolwhite"][5]

    # y=12..14: Deep architectural Navy fascia sign strip
    if y == 12:
        return R["navy"][4] if phase == 2 else R["navy"][3]
    if y == 13:
        # Clean continuous navy fascia band with subtle warm cream architectural pinstripe on ribs
        if phase == 2:
            return R["cream"][4]
        return R["navy"][2]
    if y == 14:
        return R["navy"][1]

    # y=15: Cantilevered soffit bottom drip lip
    return R["kuro"][0]


def build_roof_l(pal: LoadedPalette) -> np.ndarray:
    """16x16 Left vertical-eave canopy roof (x=0 transparent, x=1..15 solid; col[15] == roof-m col[0])."""
    R = pal.ramps
    c = new_canvas(16, 16)

    for y in range(2, 16):
        for x in range(1, 16):
            col = roof_core_rgb(pal, x, y)
            if col is not None:
                px(c, x, y, col)

    # Strictly vertical left outer contour at x=1 (zero diagonal slant)
    vline(c, 1, 2, 15, R["kuro"][0])

    # NW-lit brushed steel & navy left edge coping trim (x=2..3, away from x=15 seam)
    px(c, 2, 2, R["kuro"][0])
    px(c, 3, 2, R["kuro"][0])
    px(c, 2, 3, R["white"][6])
    px(c, 3, 3, R["coolwhite"][5])
    vline(c, 2, 4, 9, R["coolwhite"][5])
    px(c, 2, 7, R["steel"][5])  # expansion joint tick
    px(c, 2, 10, R["steel"][5])
    vline(c, 3, 4, 10, R["steel"][3])
    px(c, 3, 6, R["kawara"][2])
    px(c, 2, 11, R["white"][6])
    px(c, 3, 11, R["coolwhite"][5])

    # Left corner navy fascia return + warm cream/brass architectural corner emblem (x=2..4, y=12..14)
    px(c, 2, 12, R["navy"][4])
    px(c, 3, 12, R["navy"][3])
    px(c, 4, 12, R["navy"][3])
    px(c, 2, 13, R["navy"][3])
    px(c, 3, 13, R["cream"][5])
    px(c, 4, 13, R["yellow"][4])
    px(c, 2, 14, R["navy"][2])
    px(c, 3, 14, R["navy"][1])
    px(c, 4, 14, R["navy"][1])
    hline(c, 2, 4, 15, R["kuro"][0])

    return c


def build_roof_m(pal: LoadedPalette) -> np.ndarray:
    """16x16 Seamless middle canopy roof (x=0..15 solid; col[0] == col[15])."""
    R = pal.ramps
    c = new_canvas(16, 16)

    for y in range(2, 16):
        for x in range(0, 16):
            col = roof_core_rgb(pal, x, y)
            if col is not None:
                px(c, x, y, col)

    # Central roof panel expansion batten at x=7..8 + subtle cream fascia accent plaque (x=6..9, y=13)
    px(c, 7, 3, R["steel"][4])
    px(c, 8, 3, R["white"][6])
    vline(c, 7, 4, 10, R["kawara"][3])
    vline(c, 8, 4, 7, R["coolwhite"][5])
    vline(c, 8, 8, 10, R["steel"][5])
    px(c, 7, 11, R["steel"][5])
    px(c, 8, 11, R["white"][6])

    # Neat centered cream/brass architectural fascia bar at x=6..9, y=13
    px(c, 5, 13, R["navy"][2])
    px(c, 6, 13, R["cream"][5])
    px(c, 7, 13, R["cream"][6])
    px(c, 8, 13, R["cream"][5])
    px(c, 9, 13, R["cream"][4])
    px(c, 10, 13, R["navy"][2])

    return c


def build_roof_r(pal: LoadedPalette) -> np.ndarray:
    """16x16 Right vertical-eave canopy roof (x=0..14 solid, x=15 transparent; col[0] == roof-m col[15])."""
    R = pal.ramps
    c = new_canvas(16, 16)

    for y in range(2, 16):
        for x in range(0, 15):
            col = roof_core_rgb(pal, x, y)
            if col is not None:
                px(c, x, y, col)

    # Subtle right-side falloff at x=11 approaching right coping
    for y in range(5, 10):
        px(c, 11, y, R["steel"][4] if y <= 7 else R["kawara"][4])

    # Shaded right coping trim (x=12..13) + strictly vertical right outer contour at x=14
    vline(c, 14, 2, 15, R["kuro"][0])
    px(c, 12, 2, R["kuro"][0])
    px(c, 13, 2, R["kuro"][0])
    px(c, 12, 3, R["steel"][5])
    px(c, 13, 3, R["steel"][4])
    vline(c, 12, 4, 10, R["kawara"][3])
    vline(c, 13, 4, 7, R["steel"][4])
    vline(c, 13, 8, 10, R["steel"][3])
    px(c, 13, 7, R["steel"][2])
    px(c, 12, 11, R["coolwhite"][4])
    px(c, 13, 11, R["steel"][4])

    # Right corner shaded navy fascia return + warm cream/brass emblem (x=11..13, y=12..14)
    px(c, 11, 12, R["navy"][3])
    px(c, 12, 12, R["navy"][2])
    px(c, 13, 12, R["navy"][2])
    px(c, 11, 13, R["yellow"][3])
    px(c, 12, 13, R["cream"][4])
    px(c, 13, 13, R["navy"][1])
    px(c, 11, 14, R["navy"][1])
    px(c, 12, 14, R["navy"][1])
    px(c, 13, 14, R["navy"][0])
    hline(c, 11, 13, 15, R["kuro"][0])

    return c


# ---------------------------------------------------------------------------
# 2. Structural Service Bay Parts (16x32): bay-l, bay-m, bay-r
# ---------------------------------------------------------------------------

def bay_core_rgb(pal: LoadedPalette, x: int, y: int) -> RGB:
    """Seamless 16x32 service bay core column pattern where col[0] == col[15] on EVERY row.

    Vertical structure:
      y=0..1   : Canopy soffit shadow + anodized aluminum upper window frame
      y=2..5   : Tinted glass transom window band
      y=6      : Horizontal aluminum window transom bar
      y=7..13  : Open recessed service window bay (cozy slate interior so upper props POP)
      y=14..18 : Brushed stainless steel counter ledge (y=18 bright front bullnose lip)
      y=19..28 : Clean cream/navy lower paneled base (x=0,15 form seamless 2px navy stiles!)
      y=29..31 : Recessed dark-steel kickplate + grounded contact shadow
    """
    R = pal.ramps
    phase = x % 4  # 0 and 3 match, so col[0] == col[15]!

    if y == 0:
        return R["kuro"][0]
    if y == 1:
        return R["coolwhite"][3] if phase == 2 else R["steel"][3]

    # y=2..5: Architectural blue-tinted upper transom glass
    if y == 2:
        return R["glass"][2] if phase == 2 else R["glass"][1]
    if y == 3:
        return R["glass"][3] if phase == 2 else R["glass"][2]
    if y == 4:
        return R["tile"][2] if phase == 2 else R["glass"][1]
    if y == 5:
        return R["tile"][1]

    # y=6: Anodized aluminum horizontal window transom bar
    if y == 6:
        return R["coolwhite"][4] if phase == 2 else R["steel"][4]

    # y=7..13: Recessed service bay interior (lum >= 27 to keep dark0_ratio tiny while reading deep)
    if y == 7:
        return R["tile"][0]
    if y in (8, 9):
        return R["kawara"][1]
    if y == 10:
        return R["kawara"][2]  # subtle interior back-bar shelf line
    if y == 11:
        return R["tile"][0]
    if y in (12, 13):
        return R["asphalt"][1]

    # y=14..18: Brushed stainless steel counter ledge
    if y == 14:
        return R["steel"][2]
    if y == 15:
        return R["coolwhite"][4] if phase == 2 else R["steel"][5]
    if y == 16:
        return R["steel"][5]
    if y == 17:
        return R["steel"][4]
    if y == 18:
        return R["white"][6] if phase == 2 else R["coolwhite"][5]

    # y=19..28: Clean cream / navy lower paneled base
    if y == 19:
        # Under-counter shadow on navy frieze
        return R["navy"][1]
    if y == 20:
        # Upper horizontal navy rail
        return R["navy"][3] if phase == 2 else R["navy"][2]

    if 21 <= y <= 26:
        # Vertical navy stiles at x=0 and x=15 frame each modular bay into a crisp cream wainscot panel!
        if x in (0, 15):
            return R["navy"][2] if y <= 24 else R["navy"][1]
        if y == 21:
            return R["cream"][6] if phase == 2 else R["cream"][5]
        if y in (22, 23, 24):
            return R["cream"][4]
        if y == 25:
            return R["cream"][3]
        return R["cream"][2]

    if y == 27:
        # Lower horizontal navy base rail
        return R["navy"][3] if phase == 2 else R["navy"][2]
    if y == 28:
        return R["navy"][1]

    # y=29..31: Recessed steel kickplate + grounded contact shadow
    if y == 29:
        return R["steel"][2] if phase == 2 else R["asphalt"][2]
    if y == 30:
        return R["asphalt"][0]
    return R["kuro"][0]


def build_bay_l(pal: LoadedPalette) -> np.ndarray:
    """16x32 Left glass-framed service bay (x=0 transparent, x=1..15 solid; col[15] == bay-m col[0])."""
    R = pal.ramps
    c = new_canvas(16, 32)

    for y in range(0, 32):
        for x in range(1, 16):
            px(c, x, y, bay_core_rgb(pal, x, y))

    # Strictly vertical left silhouette contour at x=1
    vline(c, 1, 0, 30, R["kuro"][0])
    px(c, 1, 31, R["asphalt"][0])

    # x=2..3: Left structural navy-coated steel corner pillar + x=4 aluminum glass sash mullion (y=0..13)
    px(c, 2, 0, R["kuro"][0])
    px(c, 3, 0, R["kuro"][0])
    px(c, 2, 1, R["navy"][3])
    px(c, 3, 1, R["navy"][2])
    px(c, 4, 1, R["coolwhite"][4])
    for y in range(2, 14):
        px(c, 2, y, R["navy"][4] if y <= 7 else R["navy"][3])
        px(c, 3, y, R["navy"][2])
        # Brushed aluminum vertical window frame sash at x=4
        px(c, 4, y, R["coolwhite"][4] if y <= 6 else R["steel"][4])
        # Subtle shadow cast into service opening at x=5
        if y >= 7:
            px(c, 5, y, R["tile"][0])
    px(c, 2, 6, R["steel"][5])  # mullion joint bracket
    px(c, 3, 6, R["steel"][4])
    px(c, 4, 6, R["white"][6])
    # Diagonal glass reflection glint in upper-left transom pane (x=5..7, y=2..4)
    px(c, 5, 2, R["glass"][5])
    px(c, 6, 2, R["glass"][4])
    px(c, 5, 3, R["glass"][4])
    px(c, 6, 4, R["glass"][3])

    # Stainless steel counter left corner return (x=2..4, y=14..18)
    px(c, 2, 14, R["steel"][3])
    px(c, 3, 14, R["steel"][2])
    vline(c, 2, 15, 17, R["white"][6])
    px(c, 3, 15, R["coolwhite"][5])
    hline(c, 5, 10, 15, R["coolwhite"][4])  # brushed steel sheen
    hline(c, 11, 13, 16, R["coolwhite"][4])
    px(c, 2, 18, R["white"][6])
    px(c, 3, 18, R["white"][6])
    hline(c, 4, 9, 18, R["white"][6])

    # Lower navy corner post (x=2..3, y=19..28) + recessed cream panel left bevel at x=4
    vline(c, 2, 19, 28, R["navy"][3])
    vline(c, 3, 19, 28, R["navy"][2])
    px(c, 2, 19, R["navy"][2])
    px(c, 3, 19, R["navy"][1])
    px(c, 2, 20, R["navy"][4])
    px(c, 2, 27, R["navy"][4])
    px(c, 2, 28, R["navy"][1])
    px(c, 3, 28, R["navy"][1])

    # Cream panel inner frame bevel (x=4..14, y=21..26) — keeps x=15 untouched!
    vline(c, 4, 21, 26, R["cream"][2])
    vline(c, 5, 21, 25, R["cream"][5])
    hline(c, 5, 13, 21, R["cream"][6])
    vline(c, 14, 22, 26, R["cream"][3])

    # Left leveling foot on kickplate (x=2..3, y=29..30)
    px(c, 2, 29, R["steel"][3])
    px(c, 3, 29, R["steel"][2])
    px(c, 2, 30, R["kuro"][1])
    px(c, 3, 30, R["kuro"][1])

    return c


def build_bay_m(pal: LoadedPalette) -> np.ndarray:
    """16x32 Seamless middle glass-framed service bay (x=0..15 solid; col[0] == col[15])."""
    R = pal.ramps
    c = new_canvas(16, 32)

    for y in range(0, 32):
        for x in range(0, 16):
            px(c, x, y, bay_core_rgb(pal, x, y))

    # Slim central upper-transom aluminum mullion (x=7..8, y=2..6) + subtle sky glass glints
    vline(c, 7, 2, 5, R["steel"][3])
    vline(c, 8, 2, 5, R["coolwhite"][4])
    px(c, 7, 6, R["steel"][5])
    px(c, 8, 6, R["white"][6])
    px(c, 3, 2, R["glass"][4])
    px(c, 4, 2, R["glass"][3])
    px(c, 3, 3, R["glass"][3])
    px(c, 11, 2, R["glass"][4])
    px(c, 11, 3, R["glass"][3])

    # Subtle recessed interior sliding-glass vertical guide & wall detail (low contrast for overlays)
    vline(c, 8, 7, 12, R["tile"][0])
    px(c, 4, 10, R["kawara"][3])
    px(c, 11, 10, R["kawara"][3])

    # Brushed stainless counter plate sheen streaks (x=2..13, y=15..18)
    hline(c, 2, 6, 15, R["coolwhite"][4])
    vline(c, 8, 15, 17, R["steel"][4])
    hline(c, 10, 13, 16, R["coolwhite"][4])
    hline(c, 3, 6, 18, R["white"][6])

    # Crisp recessed cream wainscot panel bevels inside x=1..14 (x=0 and x=15 remain navy[2]/navy[1] stiles!)
    vline(c, 1, 21, 26, R["cream"][2])
    vline(c, 2, 21, 25, R["cream"][5])
    hline(c, 2, 13, 21, R["cream"][6])
    vline(c, 14, 22, 26, R["cream"][3])
    # Subtle embossed inner molding rectangle (x=4..11, y=22..24)
    hline(c, 4, 11, 22, R["cream"][5])
    hline(c, 4, 11, 24, R["cream"][3])
    px(c, 4, 23, R["cream"][5])
    px(c, 11, 23, R["cream"][3])

    return c


def build_bay_r(pal: LoadedPalette) -> np.ndarray:
    """16x32 Right glass-framed service bay (x=0..14 solid, x=15 transparent; col[0] == bay-m col[15])."""
    R = pal.ramps
    c = new_canvas(16, 32)

    for y in range(0, 32):
        for x in range(0, 15):
            px(c, x, y, bay_core_rgb(pal, x, y))

    # Strictly vertical right silhouette contour at x=14
    vline(c, 14, 0, 30, R["kuro"][0])
    px(c, 14, 31, R["asphalt"][0])

    # x=11 right aluminum window sash + x=12..13 shaded navy-coated steel right pillar (y=0..13)
    px(c, 11, 1, R["steel"][4])
    px(c, 12, 0, R["kuro"][0])
    px(c, 13, 0, R["kuro"][0])
    px(c, 12, 1, R["navy"][2])
    px(c, 13, 1, R["navy"][1])
    for y in range(2, 14):
        px(c, 11, y, R["steel"][4] if y <= 6 else R["steel"][3])
        px(c, 12, y, R["navy"][2])
        px(c, 13, y, R["navy"][1])
    px(c, 11, 6, R["coolwhite"][4])
    px(c, 12, 6, R["steel"][4])
    px(c, 13, 6, R["steel"][3])
    px(c, 4, 2, R["glass"][4])
    px(c, 4, 3, R["glass"][3])

    # Shaded right stainless counter end-cap (x=11..13, y=14..18)
    hline(c, 3, 7, 15, R["coolwhite"][4])
    px(c, 12, 14, R["steel"][2])
    px(c, 13, 14, R["steel"][1])
    vline(c, 12, 15, 17, R["steel"][4])
    vline(c, 13, 15, 17, R["steel"][3])
    px(c, 12, 18, R["coolwhite"][4])
    px(c, 13, 18, R["steel"][5])

    # Cream panel inner frame bevel (x=1..11, y=21..26) — keeps x=0 untouched!
    vline(c, 1, 21, 26, R["cream"][2])
    vline(c, 2, 21, 25, R["cream"][5])
    hline(c, 2, 10, 21, R["cream"][6])
    vline(c, 11, 21, 26, R["cream"][3])

    # Shaded right navy corner post (x=12..13, y=19..28)
    vline(c, 12, 19, 28, R["navy"][2])
    vline(c, 13, 19, 28, R["navy"][1])
    px(c, 12, 19, R["navy"][1])
    px(c, 13, 19, R["navy"][0])
    px(c, 12, 20, R["navy"][3])
    px(c, 12, 27, R["navy"][3])

    # Shaded right leveling foot on kickplate (x=12..13, y=29..30)
    px(c, 12, 29, R["steel"][2])
    px(c, 13, 29, R["steel"][1])
    px(c, 12, 30, R["kuro"][0])
    px(c, 13, 30, R["kuro"][0])

    return c


# ---------------------------------------------------------------------------
# 3. Transparent Upper Vendor Overlays (16x32, >=45% transparent)
#    Aligned to fascia/window top (y=0..8) and counter surface (y=11..18)
# ---------------------------------------------------------------------------

def build_ov_news(pal: LoadedPalette) -> np.ndarray:
    """16x32 overlay: colorful magazine rack (y=1..8), stacked newspapers & transit card terminal (y=11..17)."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Upper Window (y=1..8, x=2..13): Sleek steel/navy hanging rack with 4 colorful magazine issues
    put_row(c, 1, {3: R["steel"][4], 12: R["steel"][4]})
    hline(c, 2, 13, 2, R["navy"][2])
    # 4 colorful magazines side-by-side: Red (x=3..4), Yellow (x=6..7), Blue (x=9..10), Pink/Green (x=12..13)
    for y in range(3, 8):
        px(c, 2, y, R["navy"][3] if y <= 5 else R["navy"][2])
        px(c, 5, y, R["kuro"][2])
        px(c, 8, y, R["kuro"][2])
        px(c, 11, y, R["kuro"][2])
    # Mastheads (y=3)
    put_row(
        c,
        3,
        {
            3: R["white"][6],
            4: R["red"][5],
            6: R["white"][6],
            7: R["yellow"][5],
            9: R["white"][6],
            10: R["blue"][5],
            12: R["white"][6],
            13: R["pink"][5],
        },
    )
    # Upper cover art (y=4)
    put_row(
        c,
        4,
        {
            3: R["red"][4],
            4: R["red"][3],
            6: R["yellow"][5],
            7: R["orange"][4],
            9: R["blue"][4],
            10: R["teal"][4],
            12: R["pink"][4],
            13: R["green"][4],
        },
    )
    # Chrome retaining wire bar across magazines (y=5)
    hline(c, 2, 13, 5, R["coolwhite"][4])
    px(c, 2, 5, R["steel"][5])
    px(c, 13, 5, R["steel"][4])
    # Lower pocket cover art (y=6..7)
    put_row(
        c,
        6,
        {
            3: R["red"][5],
            4: R["cream"][5],
            6: R["yellow"][4],
            7: R["navy"][3],
            9: R["teal"][5],
            10: R["blue"][3],
            12: R["green"][5],
            13: R["pink"][3],
        },
    )
    put_row(
        c,
        7,
        {
            3: R["red"][3],
            4: R["red"][2],
            6: R["orange"][4],
            7: R["yellow"][3],
            9: R["blue"][3],
            10: R["blue"][2],
            12: R["green"][3],
            13: R["green"][2],
        },
    )
    hline(c, 2, 13, 8, R["steel"][4])

    # Counter Left (x=2..8, y=11..17): Two neat 3/4 stacked daily newspaper bundles tied w/ red strap
    put_row(
        c,
        11,
        {
            3: R["white"][6],
            4: R["white"][6],
            5: R["red"][4],
            6: R["white"][6],
            7: R["coolwhite"][5],
        },
    )
    put_row(
        c,
        12,
        {
            2: R["white"][6],
            3: R["kuro"][3],  # headline print bar
            4: R["kuro"][3],
            5: R["red"][4],   # bundling strap
            6: R["blue"][4],  # front-page photo
            7: R["blue"][3],
            8: R["coolwhite"][4],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["coolwhite"][5],
            3: R["white"][5],
            4: R["coolwhite"][4],
            5: R["red"][4],
            6: R["white"][5],
            7: R["kuro"][4],
            8: R["coolwhite"][3],
        },
    )
    # Layered folded paper edges (y=14..16)
    put_row(
        c,
        14,
        {
            2: R["white"][5],
            3: R["coolwhite"][3],
            4: R["white"][5],
            5: R["red"][3],
            6: R["white"][5],
            7: R["coolwhite"][3],
            8: R["coolwhite"][2],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["coolwhite"][3],
            3: R["white"][5],
            4: R["coolwhite"][3],
            5: R["red"][4],
            6: R["coolwhite"][4],
            7: R["white"][4],
            8: R["steel"][3],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["coolwhite"][2],
            3: R["coolwhite"][4],
            4: R["white"][4],
            5: R["red"][2],
            6: R["coolwhite"][3],
            7: R["coolwhite"][2],
            8: R["kuro"][2],
        },
    )

    # Counter Right (x=10..14, y=11..17): Modern NFC Transit Card Terminal (T-money / metro tap reader)
    put_row(
        c,
        11,
        {
            10: R["navy"][3],
            11: R["glass"][6],
            12: R["teal"][5],
            13: R["green"][5],  # active tap status LED
        },
    )
    put_row(
        c,
        12,
        {
            10: R["navy"][3],
            11: R["glass"][5],
            12: R["glass"][6],
            13: R["navy"][2],
            14: R["steel"][3],
        },
    )
    put_row(
        c,
        13,
        {
            10: R["navy"][2],
            11: R["yellow"][5],  # contactless yellow NFC tap pad
            12: R["yellow"][5],
            13: R["orange"][4],
            14: R["steel"][3],
        },
    )
    put_row(
        c,
        14,
        {
            10: R["navy"][2],
            11: R["yellow"][4],
            12: R["white"][6],   # transit card symbol center
            13: R["yellow"][4],
            14: R["kuro"][2],
        },
    )
    put_row(
        c,
        15,
        {
            10: R["steel"][4],
            11: R["navy"][2],
            12: R["navy"][1],
            13: R["navy"][2],
            14: R["steel"][2],
        },
    )
    put_row(
        c,
        16,
        {
            10: R["steel"][3],
            11: R["steel"][4],
            12: R["steel"][3],
            13: R["kuro"][2],
            14: R["kuro"][2],
        },
    )

    # Crisp 1px counter contact shadow at y=17 (keeps y=18 bright counter lip untouched)
    put_row(
        c,
        17,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["kuro"][2],
            6: R["kuro"][2],
            7: R["steel"][2],
            8: R["steel"][3],
            10: R["steel"][3],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["kuro"][2],
            14: R["steel"][3],
        },
    )
    return c


def build_ov_coffee(pal: LoadedPalette) -> np.ndarray:
    """16x32 overlay: chalkboard menu header (y=1..7), compact espresso machine & stacked paper cups (y=10..17)."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Upper Window (y=1..7, x=2..13): Warm wood-framed Chalkboard Menu Header
    put_row(c, 1, {4: R["steel"][4], 11: R["steel"][4]})
    hline(c, 2, 13, 2, R["cedar"][5])
    px(c, 13, 2, R["cedar"][3])
    for y in range(3, 7):
        px(c, 2, y, R["cedar"][5] if y <= 4 else R["cedar"][4])
        px(c, 13, y, R["cedar"][2])
        for x in range(3, 13):
            px(c, x, y, R["kuro"][1] if (x + y) % 5 == 0 else R["asphalt"][1])
    hline(c, 2, 13, 7, R["cedar"][3])
    px(c, 2, 7, R["cedar"][4])

    # Chalk cup icon (x=4..5, y=3..6) + chalk menu lines & prices (x=7..11, y=3..6)
    px(c, 4, 3, R["cream"][4])   # tiny chalk steam wisp
    px(c, 4, 4, R["white"][6])   # chalk mug body
    px(c, 5, 4, R["cream"][5])
    px(c, 4, 5, R["cream"][5])
    px(c, 5, 5, R["yellow"][4])
    hline(c, 3, 5, 6, R["cream"][4])  # saucer underline
    # Menu text rows
    put_row(c, 3, {7: R["yellow"][5], 8: R["yellow"][4], 9: R["yellow"][5], 11: R["cream"][5]})
    put_row(c, 4, {7: R["white"][6], 8: R["cream"][5], 9: R["white"][6], 11: R["yellow"][4], 12: R["yellow"][4]})
    put_row(c, 5, {7: R["cream"][4], 8: R["white"][5], 10: R["cream"][4], 11: R["yellow"][4]})
    put_row(c, 6, {7: R["white"][5], 8: R["cream"][4], 9: R["cream"][4], 11: R["yellow"][4], 12: R["cream"][4]})

    # Counter Left (x=2..9, y=10..17): Compact Brushed-Steel & Red Commercial Espresso Machine
    # Cup-warmer top tray (y=10)
    put_row(
        c,
        10,
        {
            3: R["steel"][5],
            4: R["white"][6],  # demitasse cup 1
            5: R["coolwhite"][4],
            6: R["white"][6],  # demitasse cup 2
            7: R["steel"][5],
            8: R["steel"][4],
        },
    )
    # Brushed chrome & red side-cheek upper hood (y=11..12)
    put_row(
        c,
        11,
        {
            2: R["red"][4],
            3: R["white"][6],
            4: R["coolwhite"][5],
            5: R["coolwhite"][5],
            6: R["steel"][5],
            7: R["steel"][5],
            8: R["steel"][4],
            9: R["red"][3],
        },
    )
    put_row(
        c,
        12,
        {
            2: R["red"][4],
            3: R["steel"][5],
            4: R["yellow"][5],  # round brass pressure gauge
            5: R["steel"][4],
            6: R["red"][5],     # brew switch
            7: R["green"][5],   # ready indicator LED
            8: R["steel"][4],
            9: R["red"][2],
        },
    )
    # Grouphead, portafilter handle, steam wand & brewing espresso cup (y=13..15)
    put_row(
        c,
        13,
        {
            2: R["red"][3],
            3: R["kuro"][2],
            4: R["kuro"][1],    # portafilter grouphead
            5: R["cedar"][3],   # wooden portafilter handle tip
            6: R["kuro"][2],
            7: R["kuro"][1],
            8: R["white"][6],   # chrome steam wand
            9: R["red"][2],
        },
    )
    put_row(
        c,
        14,
        {
            2: R["red"][3],
            3: R["kuro"][2],
            4: R["white"][6],   # espresso cup left
            5: R["orange"][4],  # golden crema shot
            6: R["coolwhite"][4],
            7: R["kuro"][2],
            8: R["steel"][5],   # steam wand tip
            9: R["steel"][3],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["steel"][4],
            3: R["kuro"][2],
            4: R["white"][5],
            5: R["coolwhite"][4],
            6: R["kuro"][2],
            7: R["white"][6],   # stainless milk pitcher
            8: R["steel"][4],
            9: R["steel"][2],
        },
    )
    # Stainless steel drip tray (y=16)
    put_row(
        c,
        16,
        {
            2: R["steel"][5],
            3: R["coolwhite"][4],
            4: R["kuro"][2],
            5: R["steel"][4],
            6: R["kuro"][2],
            7: R["steel"][4],
            8: R["steel"][3],
            9: R["kuro"][2],
        },
    )

    # Counter Right (x=11..14, y=10..17): Two vertical stacks of paper takeaway cups w/ kraft sleeves & lids
    put_row(c, 10, {11: R["navy"][3], 12: R["navy"][2]})  # top black/navy sipper lid
    put_row(c, 11, {11: R["white"][6], 12: R["coolwhite"][4]})
    put_row(
        c,
        12,
        {
            11: R["cedar"][5],
            12: R["cedar"][4],
            13: R["navy"][3],  # second shorter cup/lid stack
            14: R["navy"][2],
        },
    )
    put_row(
        c,
        13,
        {
            11: R["white"][6],
            12: R["coolwhite"][4],
            13: R["white"][6],
            14: R["coolwhite"][4],
        },
    )
    put_row(
        c,
        14,
        {
            11: R["cedar"][5],
            12: R["cedar"][4],
            13: R["cedar"][5],
            14: R["cedar"][3],
        },
    )
    put_row(
        c,
        15,
        {
            11: R["white"][6],
            12: R["coolwhite"][4],
            13: R["white"][5],
            14: R["coolwhite"][3],
        },
    )
    put_row(
        c,
        16,
        {
            11: R["white"][5],
            12: R["steel"][3],
            13: R["coolwhite"][4],
            14: R["steel"][3],
        },
    )

    # 1px counter contact shadow at y=17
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
            9: R["steel"][3],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["kuro"][2],
            14: R["steel"][3],
        },
    )
    return c


def build_ov_flowers(pal: LoadedPalette) -> np.ndarray:
    """16x32 overlay: botanical florist header (y=1..7) + 2-tier galvanized buckets of red/yellow/pink blooms (y=9..17)."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Upper Window (y=1..7, x=2..13): Hanging Florist Sign Plaque w/ Trailing Ivy & Blossom Swag
    put_row(c, 1, {4: R["steel"][4], 11: R["steel"][4]})
    hline(c, 3, 12, 2, R["midori"][4])
    for y in range(3, 6):
        px(c, 3, y, R["midori"][4])
        px(c, 12, y, R["midori"][2])
        for x in range(4, 12):
            px(c, x, y, R["cream"][5] if y == 3 else R["cream"][4])
    hline(c, 3, 12, 6, R["midori"][2])
    # Tiny floral motif + lettering on cream sign face (y=4..5)
    put_row(c, 4, {4: R["red"][4], 5: R["foliage"][4], 7: R["midori"][2], 8: R["midori"][3], 9: R["midori"][2], 11: R["pink"][4]})
    put_row(c, 5, {5: R["yellow"][5], 7: R["midori"][3], 9: R["midori"][2], 10: R["foliage"][4]})
    # Hanging foliage & blossom garland corners (x=2..4 & x=11..13, y=2..7)
    put_row(c, 2, {2: R["foliage"][5], 13: R["foliage"][4]})
    put_row(c, 3, {2: R["pink"][5], 13: R["yellow"][5]})
    put_row(c, 4, {2: R["foliage"][4], 13: R["foliage"][3]})
    put_row(c, 5, {2: R["foliage"][3], 13: R["red"][4]})
    put_row(c, 6, {2: R["yellow"][5], 13: R["foliage"][3]})
    put_row(c, 7, {3: R["foliage"][3], 6: R["pink"][4], 9: R["yellow"][4], 12: R["foliage"][2]})

    # Counter 2-Tier Stepped Florist Display (y=9..17, x=2..14):
    # Cohesive color-blocked floral domes (Left: Crimson Red Roses, Center: Golden Yellow Blooms, Right: Pastel Pink Peonies)
    # seated in tiered galvanized steel buckets (back riser buckets peeking at y=11, front 3 buckets at y=14..16).
    put_row(
        c,
        9,
        {
            3: R["red"][4],
            4: R["red"][5],
            7: R["yellow"][5],
            8: R["yellow"][4],
            11: R["pink"][5],
            12: R["pink"][4],
        },
    )
    put_row(
        c,
        10,
        {
            2: R["foliage"][4],
            3: R["red"][5],
            4: R["red"][4],
            5: R["foliage"][5],
            6: R["foliage"][4],
            7: R["yellow"][5],
            8: R["orange"][4],
            9: R["yellow"][5],
            10: R["foliage"][5],
            11: R["pink"][5],
            12: R["white"][6],
            13: R["pink"][4],
        },
    )
    # Upper-tier galvanized zinc bucket rims visible at y=11 between lush foliage & front blooms
    put_row(
        c,
        11,
        {
            2: R["coolwhite"][5],  # back-left galvanized rim
            3: R["red"][4],
            4: R["foliage"][4],
            5: R["steel"][4],      # back-left galvanized rim corner
            6: R["yellow"][5],
            7: R["foliage"][5],
            8: R["yellow"][5],
            9: R["steel"][5],      # back-right galvanized rim
            10: R["coolwhite"][5],
            11: R["foliage"][4],
            12: R["pink"][5],
            13: R["pink"][3],
            14: R["foliage"][3],
        },
    )
    put_row(
        c,
        12,
        {
            2: R["red"][5],
            3: R["red"][4],
            4: R["red"][5],
            5: R["foliage"][3],
            6: R["foliage"][4],
            7: R["yellow"][5],
            8: R["orange"][4],
            9: R["foliage"][4],
            10: R["pink"][5],
            11: R["pink"][4],
            12: R["pink"][5],
            13: R["foliage"][4],
            14: R["pink"][3],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["foliage"][4],
            3: R["red"][3],
            4: R["foliage"][3],
            5: R["foliage"][2],
            6: R["yellow"][4],
            7: R["foliage"][4],
            8: R["yellow"][4],
            9: R["foliage"][3],
            10: R["foliage"][4],
            11: R["pink"][4],
            12: R["foliage"][3],
            13: R["pink"][3],
        },
    )

    # Three crisp tapered Galvanized Zinc Buckets sitting on the counter (y=14..16):
    #   Bucket 1: x=2..5 | Bucket 2: x=6..9 | Bucket 3: x=10..13 (with x=14 rim overhang)
    put_row(
        c,
        14,
        {
            2: R["white"][6],      # Bucket 1 flared galvanized rim
            3: R["coolwhite"][5],
            4: R["steel"][5],
            5: R["steel"][3],
            6: R["white"][6],      # Bucket 2 flared galvanized rim
            7: R["coolwhite"][5],
            8: R["steel"][5],
            9: R["steel"][3],
            10: R["white"][6],     # Bucket 3 flared galvanized rim
            11: R["coolwhite"][5],
            12: R["steel"][5],
            13: R["steel"][4],
            14: R["steel"][2],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["coolwhite"][4],
            3: R["steel"][5],
            4: R["steel"][4],
            5: R["kuro"][2],       # bucket shadow gap
            6: R["coolwhite"][4],
            7: R["steel"][5],
            8: R["steel"][4],
            9: R["kuro"][2],       # bucket shadow gap
            10: R["coolwhite"][4],
            11: R["steel"][5],
            12: R["steel"][4],
            13: R["steel"][3],
        },
    )
    put_row(
        c,
        16,
        {
            2: R["steel"][4],
            3: R["steel"][5],
            4: R["steel"][3],
            5: R["kuro"][2],
            6: R["steel"][4],
            7: R["steel"][5],
            8: R["steel"][3],
            9: R["kuro"][2],
            10: R["steel"][4],
            11: R["steel"][5],
            12: R["steel"][3],
            13: R["kuro"][2],
        },
    )

    # 1px counter contact shadow at y=17
    put_row(
        c,
        17,
        {
            2: R["steel"][3],
            3: R["kuro"][2],
            4: R["kuro"][2],
            5: R["steel"][2],
            6: R["steel"][2],
            7: R["kuro"][2],
            8: R["kuro"][2],
            9: R["steel"][2],
            10: R["steel"][2],
            11: R["kuro"][2],
            12: R["kuro"][2],
            13: R["steel"][3],
        },
    )
    return c


def build_ov_snacks(pal: LoadedPalette) -> np.ndarray:
    """16x32 overlay: kiosk sign (y=1..7), warm illuminated glass pastry/bun case + cold bottled drink shelf (y=9..17)."""
    R = pal.ramps
    c = new_canvas(16, 32)

    # Upper Window (y=1..7, x=2..13): Warm Backlit Modern Kiosk Signboard
    put_row(c, 1, {4: R["steel"][4], 11: R["steel"][4]})
    hline(c, 3, 12, 2, R["navy"][3])
    px(c, 2, 3, R["navy"][3])
    px(c, 13, 3, R["navy"][2])
    for y in range(3, 6):
        px(c, 2, y, R["navy"][3])
        px(c, 13, y, R["navy"][1])
        for x in range(3, 13):
            px(c, x, y, R["cream"][6] if y == 3 else R["cream"][5])
    hline(c, 3, 12, 6, R["navy"][2])
    # Crisp snack & bottle icon + navy pixel lettering inside backlit cream sign (y=3..5)
    put_row(
        c,
        3,
        {
            4: R["orange"][4],
            5: R["yellow"][5],
            7: R["navy"][3],
            9: R["navy"][3],
            11: R["teal"][4],
        },
    )
    put_row(
        c,
        4,
        {
            4: R["orange"][5],  # golden bun emblem
            5: R["orange"][4],
            7: R["navy"][2],
            8: R["navy"][3],
            9: R["navy"][2],
            11: R["blue"][4],   # chilled bottle emblem
        },
    )
    put_row(
        c,
        5,
        {
            4: R["red"][4],
            5: R["red"][4],
            7: R["red"][4],
            8: R["orange"][4],
            9: R["red"][4],
            11: R["blue"][3],
        },
    )

    # Counter Left (x=2..8, y=11..17): Warm Illuminated Glass Pastry / Bun Display Case
    put_row(
        c,
        11,
        {
            2: R["glass"][6],
            3: R["white"][6],
            4: R["glass"][5],
            5: R["yellow"][5],  # warm top LED bar glow
            6: R["glass"][5],
            7: R["glass"][5],
            8: R["steel"][4],
        },
    )
    # Upper pastry shelf: golden croissants & glazed buns (y=12..13)
    put_row(
        c,
        12,
        {
            2: R["glass"][5],
            3: R["yellow"][5],
            4: R["orange"][5],  # warm golden croissant
            5: R["cream"][6],   # steamed bun / icing
            6: R["white"][6],
            7: R["orange"][4],
            8: R["glass"][4],
        },
    )
    put_row(
        c,
        13,
        {
            2: R["glass"][5],
            3: R["orange"][4],
            4: R["cedar"][4],
            5: R["cream"][5],
            6: R["cream"][4],
            7: R["cedar"][4],
            8: R["glass"][4],
        },
    )
    # Middle glass tray + lower row of warm buns/tarts (y=14..15)
    put_row(
        c,
        14,
        {
            2: R["glass"][4],
            3: R["cream"][6],
            4: R["yellow"][5],
            5: R["orange"][5],
            6: R["yellow"][5],
            7: R["red"][4],     # berry tart accent
            8: R["glass"][3],
        },
    )
    put_row(
        c,
        15,
        {
            2: R["glass"][4],
            3: R["orange"][4],
            4: R["orange"][4],
            5: R["cedar"][4],
            6: R["orange"][4],
            7: R["orange"][3],
            8: R["steel"][3],
        },
    )
    # Warm stainless & navy case base (y=16)
    put_row(
        c,
        16,
        {
            2: R["steel"][4],
            3: R["navy"][3],
            4: R["orange"][4],  # warmer indicator light
            5: R["navy"][2],
            6: R["navy"][2],
            7: R["steel"][4],
            8: R["kuro"][2],
        },
    )

    # Service Bay & Counter Right (x=9..14, y=9..17): Cold Bottled Drink Chiller Shelf
    hline(c, 9, 14, 9, R["steel"][5])
    px(c, 14, 9, R["steel"][3])
    # Top cold shelf: Teal water bottle (x=10), Green tea bottle (x=11), Orange juice bottle (x=12..13)
    put_row(
        c,
        10,
        {
            9: R["steel"][5],
            10: R["white"][6],   # bottle cap 1
            11: R["white"][6],   # bottle cap 2
            12: R["orange"][5],  # bottle cap 3
            13: R["glass"][3],
            14: R["steel"][3],
        },
    )
    put_row(
        c,
        11,
        {
            9: R["steel"][5],
            10: R["glass"][6],
            11: R["green"][5],
            12: R["yellow"][5],
            13: R["orange"][4],
            14: R["steel"][3],
        },
    )
    put_row(
        c,
        12,
        {
            9: R["steel"][4],
            10: R["teal"][4],
            11: R["green"][4],
            12: R["orange"][5],
            13: R["orange"][3],
            14: R["steel"][3],
        },
    )
    # Chrome chiller rack divider (y=13)
    put_row(
        c,
        13,
        {
            9: R["steel"][4],
            10: R["coolwhite"][5],
            11: R["coolwhite"][4],
            12: R["coolwhite"][4],
            13: R["steel"][5],
            14: R["steel"][2],
        },
    )
    # Bottom cold shelf: Red cola (x=10), Blue sports drink (x=11..12), Lemon soda (x=13)
    put_row(
        c,
        14,
        {
            9: R["steel"][4],
            10: R["red"][5],
            11: R["blue"][5],
            12: R["white"][6],
            13: R["yellow"][5],
            14: R["steel"][2],
        },
    )
    put_row(
        c,
        15,
        {
            9: R["steel"][4],
            10: R["red"][4],
            11: R["blue"][4],
            12: R["blue"][3],
            13: R["yellow"][4],
            14: R["steel"][2],
        },
    )
    # Chiller compressor base w/ cyan cold LED (y=16)
    put_row(
        c,
        16,
        {
            9: R["steel"][3],
            10: R["navy"][2],
            11: R["teal"][5],   # cold indicator LED
            12: R["navy"][2],
            13: R["navy"][1],
            14: R["kuro"][2],
        },
    )

    # 1px counter contact shadow at y=17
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
            13: R["kuro"][2],
            14: R["steel"][3],
        },
    )
    return c


# ---------------------------------------------------------------------------
# 4. Courtyard Snap Part (32x32): mc-kiosk2-seat-cafe.png
#    2 compact metal sidewalk cafe chairs + round bistro table +
#    small boxwood planter + grounded contact shadow
# ---------------------------------------------------------------------------

def _draw_sidewalk_chair_left(c: np.ndarray, pal: LoadedPalette) -> None:
    """Compact powder-coated navy & brushed-steel sidewalk cafe chair at x=2..8, y=13..27 (facing right)."""
    R = pal.ramps

    # Grounded contact shadow (y=26..27, x=3..9)
    hline(c, 3, 8, 26, R["ink"][0])
    hline(c, 4, 9, 27, R["kuro"][0])

    # Slender metal legs (y=21..26): rear-left x=3, front-left x=4, rear-right x=7, front-right x=8
    vline(c, 3, 20, 25, R["navy"][2])
    vline(c, 4, 21, 26, R["steel"][4])
    vline(c, 7, 21, 25, R["navy"][1])
    vline(c, 8, 21, 26, R["steel"][3])
    # Metal leg cross-stretcher at y=23
    hline(c, 4, 7, 23, R["navy"][2])

    # Curved metal backrest on outer-left (x=2..4, y=13..19)
    put_row(c, 13, {2: R["steel"][5], 3: R["white"][6]})
    put_row(c, 14, {2: R["coolwhite"][5], 3: R["navy"][4], 4: R["steel"][4]})
    put_row(c, 15, {2: R["navy"][3], 3: R["cream"][5], 4: R["navy"][3]})  # upper curved bistro slat
    put_row(c, 16, {2: R["navy"][3], 4: R["navy"][2]})
    put_row(c, 17, {2: R["navy"][3], 3: R["cream"][4], 4: R["navy"][2]})  # lower curved bistro slat
    put_row(c, 18, {2: R["navy"][2], 3: R["navy"][3]})

    # 3/4 Slatted warm cream/wood bistro seat pan (x=3..8, y=18..20)
    put_row(
        c,
        18,
        {
            4: R["steel"][5],
            5: R["cream"][6],
            6: R["cream"][5],
            7: R["cream"][5],
        },
    )
    put_row(
        c,
        19,
        {
            3: R["steel"][5],
            4: R["cream"][5],
            5: R["cream"][4],
            6: R["cream"][5],
            7: R["cream"][4],
            8: R["steel"][4],
        },
    )
    put_row(
        c,
        20,
        {
            3: R["navy"][3],
            4: R["navy"][3],
            5: R["steel"][4],
            6: R["steel"][4],
            7: R["navy"][2],
            8: R["navy"][2],
        },
    )


def _draw_sidewalk_chair_right(c: np.ndarray, pal: LoadedPalette) -> None:
    """Compact powder-coated navy & brushed-steel sidewalk cafe chair at x=23..29, y=13..27 (facing left)."""
    R = pal.ramps

    # Grounded contact shadow (y=26..27, x=23..29)
    hline(c, 23, 28, 26, R["ink"][0])
    hline(c, 24, 29, 27, R["kuro"][0])

    # Slender metal legs (y=21..26): front-left x=23, rear-left x=24, front-right x=27, rear-right x=28
    vline(c, 23, 21, 26, R["steel"][4])
    vline(c, 24, 21, 25, R["navy"][2])
    vline(c, 27, 21, 26, R["steel"][3])
    vline(c, 28, 20, 25, R["navy"][1])
    hline(c, 24, 27, 23, R["navy"][2])

    # Curved metal backrest on outer-right (x=27..29, y=13..19)
    put_row(c, 13, {28: R["coolwhite"][5], 29: R["steel"][4]})
    put_row(c, 14, {27: R["steel"][5], 28: R["navy"][4], 29: R["navy"][2]})
    put_row(c, 15, {27: R["navy"][3], 28: R["cream"][5], 29: R["navy"][2]})
    put_row(c, 16, {27: R["navy"][2], 29: R["navy"][1]})
    put_row(c, 17, {27: R["navy"][3], 28: R["cream"][4], 29: R["navy"][1]})
    put_row(c, 18, {28: R["navy"][2], 29: R["navy"][1]})

    # 3/4 Slatted warm cream bistro seat pan (x=23..28, y=18..20)
    put_row(
        c,
        18,
        {
            24: R["cream"][6],
            25: R["cream"][5],
            26: R["cream"][4],
            27: R["steel"][4],
        },
    )
    put_row(
        c,
        19,
        {
            23: R["steel"][5],
            24: R["cream"][5],
            25: R["cream"][4],
            26: R["cream"][4],
            27: R["cream"][3],
            28: R["steel"][3],
        },
    )
    put_row(
        c,
        20,
        {
            23: R["navy"][3],
            24: R["steel"][4],
            25: R["steel"][4],
            26: R["navy"][2],
            27: R["navy"][2],
            28: R["navy"][1],
        },
    )


def _draw_boxwood_planter(c: np.ndarray, pal: LoadedPalette) -> None:
    """Small architectural cream/navy boxwood hedge planter at back-center (x=11..20, y=2..10)."""
    R = pal.ramps

    # Grounded contact shadow (y=10, x=12..20)
    hline(c, 12, 20, 10, R["ink"][0])
    px(c, 20, 9, R["kuro"][0])

    # Sculpted 3/4 trimmed green boxwood shrub (x=11..20, y=2..6)
    put_row(
        c,
        2,
        {
            13: R["foliage"][5],
            14: R["foliage"][6],
            15: R["foliage"][5],
            16: R["foliage"][5],
            17: R["foliage"][4],
            18: R["foliage"][3],
        },
    )
    put_row(
        c,
        3,
        {
            12: R["foliage"][5],
            13: R["foliage"][6],
            14: R["green"][5],
            15: R["foliage"][5],
            16: R["foliage"][4],
            17: R["foliage"][5],
            18: R["foliage"][3],
            19: R["foliage"][2],
        },
    )
    put_row(
        c,
        4,
        {
            11: R["foliage"][4],
            12: R["foliage"][6],
            13: R["foliage"][5],
            14: R["foliage"][4],
            15: R["foliage"][5],
            16: R["foliage"][4],
            17: R["foliage"][3],
            18: R["foliage"][4],
            19: R["foliage"][2],
            20: R["foliage"][1],
        },
    )
    put_row(
        c,
        5,
        {
            11: R["foliage"][3],
            12: R["foliage"][4],
            13: R["foliage"][5],
            14: R["foliage"][3],
            15: R["foliage"][4],
            16: R["foliage"][3],
            17: R["foliage"][2],
            18: R["foliage"][3],
            19: R["foliage"][2],
            20: R["foliage"][1],
        },
    )
    # Dark soil bed & lower leaf overhang at y=6
    put_row(
        c,
        6,
        {
            12: R["foliage"][2],
            13: R["soil"][2],
            14: R["foliage"][2],
            15: R["soil"][1],
            16: R["foliage"][2],
            17: R["soil"][1],
            18: R["foliage"][1],
            19: R["foliage"][1],
        },
    )

    # Architectural cream & navy planter box (x=12..19, y=7..9)
    put_row(
        c,
        7,
        {
            12: R["white"][6],
            13: R["coolwhite"][5],
            14: R["coolwhite"][5],
            15: R["coolwhite"][4],
            16: R["steel"][5],
            17: R["steel"][5],
            18: R["steel"][4],
            19: R["steel"][3],
        },
    )
    put_row(
        c,
        8,
        {
            12: R["cream"][5],
            13: R["cream"][5],
            14: R["cream"][4],
            15: R["cream"][4],
            16: R["cream"][4],
            17: R["cream"][3],
            18: R["cream"][3],
            19: R["cream"][2],
        },
    )
    put_row(
        c,
        9,
        {
            12: R["navy"][3],
            13: R["navy"][3],
            14: R["navy"][2],
            15: R["navy"][2],
            16: R["navy"][2],
            17: R["navy"][2],
            18: R["navy"][1],
            19: R["navy"][1],
        },
    )


def _draw_bistro_table(c: np.ndarray, pal: LoadedPalette) -> None:
    """3/4 Round Sidewalk Bistro Table w/ coffee cup & pastry plate at x=10..21, y=12..28."""
    R = pal.ramps

    # Weighted round pedestal base + grounded contact shadow (y=25..28, x=12..20)
    hline(c, 13, 19, 28, R["ink"][0])
    put_row(
        c,
        27,
        {
            12: R["ink"][0],
            13: R["navy"][2],
            14: R["steel"][4],
            15: R["steel"][3],
            16: R["navy"][2],
            17: R["navy"][1],
            18: R["kuro"][1],
            19: R["ink"][0],
            20: R["kuro"][0],
        },
    )
    put_row(
        c,
        26,
        {
            13: R["steel"][5],
            14: R["coolwhite"][4],
            15: R["steel"][4],
            16: R["steel"][3],
            17: R["navy"][2],
            18: R["kuro"][2],
        },
    )
    put_row(c, 25, {14: R["navy"][3], 15: R["steel"][5], 16: R["steel"][3], 17: R["navy"][2]})

    # Central cast-metal pedestal column (x=15..16, y=19..24)
    px(c, 15, 19, R["steel"][3])
    px(c, 16, 19, R["kuro"][1])
    for y in range(20, 25):
        px(c, 15, y, R["steel"][5] if y >= 21 else R["steel"][4])
        px(c, 16, y, R["navy"][2] if y <= 22 else R["kuro"][2])

    # 3/4 Round Enamel-Cream/White Bistro Tabletop w/ Brushed Steel Rim (x=10..21, y=12..18)
    table_spans = {
        12: (13, 18),
        13: (11, 20),
        14: (10, 21),
        15: (10, 21),
        16: (10, 21),
        17: (11, 20),
        18: (13, 18),
    }
    for ty, (x0, x1) in table_spans.items():
        for tx in range(x0, x1 + 1):
            is_rim = ty in (12, 18) or tx in (x0, x1)
            if is_rim:
                if ty == 18:
                    col = R["navy"][3] if tx <= 15 else R["navy"][2]
                elif ty == 12 or tx == x0:
                    col = R["white"][6] if tx <= 16 else R["coolwhite"][5]
                else:
                    col = R["steel"][4]
            else:
                d = (tx - 12) + (ty - 13)
                if d <= 2:
                    col = R["white"][6]
                elif d <= 5:
                    col = R["coolwhite"][5]
                else:
                    col = R["coolwhite"][4]
            px(c, tx, ty, col)

    # Under-rim navy bevel accent at y=17..18
    px(c, 11, 17, R["navy"][3])
    px(c, 12, 17, R["steel"][5])
    px(c, 19, 17, R["steel"][4])
    px(c, 20, 17, R["navy"][2])

    # Bistro Tabletop Props: Espresso cup on saucer (x=12..14, y=14..15) + golden croissant plate (x=16..18, y=14..16)
    put_row(c, 14, {13: R["white"][6], 14: R["orange"][4], 17: R["orange"][5], 18: R["yellow"][5]})
    put_row(c, 15, {12: R["coolwhite"][3], 13: R["white"][5], 14: R["coolwhite"][3], 16: R["cream"][5], 17: R["orange"][4], 18: R["cream"][4]})


def build_seat_cafe(pal: LoadedPalette) -> np.ndarray:
    """32x32 lower courtyard snap: 2 compact metal sidewalk cafe chairs + round bistro table + small boxwood planter."""
    c = new_canvas(32, 32)
    _draw_boxwood_planter(c, pal)
    _draw_sidewalk_chair_left(c, pal)
    _draw_sidewalk_chair_right(c, pal)
    _draw_bistro_table(c, pal)
    return c


# ---------------------------------------------------------------------------
# 5. Verification Gates & 4x Composite Preview
# ---------------------------------------------------------------------------

def check_seam(arr_left: np.ndarray, x_left: int, arr_right: np.ndarray, x_right: int, label: str) -> None:
    a = arr_left[:, x_left, :]
    b = arr_right[:, x_right, :]
    alpha_mismatch = int(((a[:, 3] == 255) != (b[:, 3] == 255)).sum())
    pixel_mismatch = int((a != b).any(axis=1).sum())
    max_rgb_diff = int(np.abs(a[:, :3].astype(int) - b[:, :3].astype(int)).max())
    print(
        f"[SEAM] {label:26s} | rows={a.shape[0]:2d} | "
        f"alpha_mismatch={alpha_mismatch} | pixel_mismatch={pixel_mismatch} | max_rgb_diff={max_rgb_diff}"
    )
    if alpha_mismatch != 0 or pixel_mismatch != 0:
        raise ValueError(f"Seam continuity check failed for {label}: alpha_mismatch={alpha_mismatch}, pixel_mismatch={pixel_mismatch}")


def check_overlay_rules(name: str, arr: np.ndarray) -> float:
    if arr.shape != (32, 16, 4):
        raise ValueError(f"{name}: unexpected shape {arr.shape}, expected (32, 16, 4)")
    alpha = arr[:, :, 3]
    total_px = 32 * 16
    opaque_px = int((alpha == 255).sum())
    trans_ratio = (total_px - opaque_px) / total_px
    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")
    if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
        raise ValueError(f"{name}: overlay pixels must not touch x=0 or x=15 side seams")
    if int(alpha[0, :].sum()) != 0:
        raise ValueError(f"{name}: row y=0 must remain transparent")
    if int(alpha[1:9, :].sum()) == 0:
        raise ValueError(f"{name}: missing fascia/window top elements in y=1..8")
    if int(alpha[11:18, :].sum()) == 0:
        raise ValueError(f"{name}: missing counter surface elements in y=11..18")
    if int(alpha[18:, :].sum()) != 0:
        raise ValueError(f"{name}: pixels spilled over counter front lip / lower base (y>=18)")
    return trans_ratio


def alpha_over(dst: np.ndarray, src: np.ndarray, ox: int, oy: int) -> None:
    sh, sw, _ = src.shape
    for y in range(sh):
        for x in range(sw):
            if src[y, x, 3] == 255:
                dst[oy + y, ox + x] = src[y, x]


def build_pavement_patch(w: int, h: int, pal: LoadedPalette) -> np.ndarray:
    """Subtle orthogonal 8x8 urban sidewalk slab ground using locked fable-city asphalt/tarmac colors."""
    R = pal.ramps
    g = new_canvas(w, h)
    for y in range(h):
        for x in range(w):
            if x % 8 == 0 or y % 8 == 0:
                col = R["asphalt"][1]
            elif x % 8 == 1 and y % 8 == 1:
                col = R["tarmac"][3]
            else:
                col = R["asphalt"][2]
            px(g, x, y, col)
    return g


def assemble_kiosk_4x3(
    parts: dict[str, np.ndarray],
    ov_col1: np.ndarray | None,
    ov_col2: np.ndarray | None,
) -> np.ndarray:
    """Assemble a 64x48 (4x3 tiles) 2-layer kiosk from roof-l/m/m/r + bay-l/m/m/r + optional upper overlays."""
    k = new_canvas(64, 48)
    roof_cols = [
        parts["mc-kiosk2-roof-l"],
        parts["mc-kiosk2-roof-m"],
        parts["mc-kiosk2-roof-m"],
        parts["mc-kiosk2-roof-r"],
    ]
    bay_cols = [
        parts["mc-kiosk2-bay-l"],
        parts["mc-kiosk2-bay-m"],
        parts["mc-kiosk2-bay-m"],
        parts["mc-kiosk2-bay-r"],
    ]
    for idx, r_arr in enumerate(roof_cols):
        alpha_over(k, r_arr, idx * 16, 0)
    for idx, b_arr in enumerate(bay_cols):
        alpha_over(k, b_arr, idx * 16, 16)
    if ov_col1 is not None:
        alpha_over(k, ov_col1, 1 * 16, 16)
    if ov_col2 is not None:
        alpha_over(k, ov_col2, 2 * 16, 16)
    return k


def render_preview_4x(parts: dict[str, np.ndarray], pal: LoadedPalette, out_path: Path) -> None:
    """Render crisp 4x nearest-neighbor composite showcase (736x448 -> 184x112 at 1x, exact multiple of 16):
      - Top band (y=4..51):
          * 4x3 Assembled Kiosk A (64x48) with ov-news + ov-coffee on urban paver ground
          * 4x3 Assembled Kiosk B (64x48) with ov-flowers + ov-snacks on urban paver ground
          * 32x32 Sidewalk Cafe Seating Set on urban paver patio ground
      - Bottom band (y=58..107):
          * 4 Raw Transparent Overlays (ov-news, ov-coffee, ov-flowers, ov-snacks) on 2px dark neutral checkerboard
          * Raw Structural Roofs (roof-l, roof-m, roof-r) above Raw Structural Bays (bay-l, bay-m, bay-r)
          * Raw 32x32 seat-cafe on 2px dark neutral checkerboard
    Uses 100% locked fable-city palette colors (lum >= 24 backdrop) so preview_4x.png passes verify_part_image too.
    """
    R = pal.ramps
    stage_w = 184  # 184 * 4 = 736 (multiple of 16)
    stage_h = 112  # 112 * 4 = 448 (multiple of 16)
    stage = new_canvas(stage_w, stage_h)

    # Dark neutral ground (asphalt[1] #2a2838, locked palette color, lum ~41.6)
    bg = R["asphalt"][1]
    stage[:, :, 0] = bg[0]
    stage[:, :, 1] = bg[1]
    stage[:, :, 2] = bg[2]
    stage[:, :, 3] = 255

    def fill_checker(ox: int, oy: int, w: int, h: int) -> None:
        for y in range(h):
            for x in range(w):
                c_chk = R["asphalt"][2] if ((x // 2) + (y // 2)) % 2 == 0 else R["tarmac"][2]
                px(stage, ox + x, oy + y, c_chk)

    # Top Showcase Band (y=4..51)
    paver_64x48 = build_pavement_patch(64, 48, pal)
    kiosk_a = assemble_kiosk_4x3(parts, parts["mc-kiosk2-ov-news"], parts["mc-kiosk2-ov-coffee"])
    kiosk_b = assemble_kiosk_4x3(parts, parts["mc-kiosk2-ov-flowers"], parts["mc-kiosk2-ov-snacks"])

    # Kiosk A at x=4, y=4
    alpha_over(stage, paver_64x48, 4, 4)
    alpha_over(stage, kiosk_a, 4, 4)

    # Kiosk B at x=76, y=4
    alpha_over(stage, paver_64x48, 76, 4)
    alpha_over(stage, kiosk_b, 76, 4)

    # 32x32 Cafe Set on 32x48 patio patch at x=148, y=4 (cafe centered at y=12..43)
    paver_32x48 = build_pavement_patch(32, 48, pal)
    alpha_over(stage, paver_32x48, 148, 4)
    alpha_over(stage, parts["mc-kiosk2-seat-cafe"], 148, 12)

    # Bottom Raw Parts Band (y=58..107 -> 50px span)
    ov_y = 67
    ov_names = [
        "mc-kiosk2-ov-news",
        "mc-kiosk2-ov-coffee",
        "mc-kiosk2-ov-flowers",
        "mc-kiosk2-ov-snacks",
    ]
    cx = 4
    for ov_name in ov_names:
        fill_checker(cx, ov_y, 16, 32)
        alpha_over(stage, parts[ov_name], cx, ov_y)
        cx += 16 + 4

    # Raw structural roof-l/m/r (y=58..73) + bay-l/m/r (y=76..107) at x=88, 106, 124
    bx = 88
    for r_name, b_name in (
        ("mc-kiosk2-roof-l", "mc-kiosk2-bay-l"),
        ("mc-kiosk2-roof-m", "mc-kiosk2-bay-m"),
        ("mc-kiosk2-roof-r", "mc-kiosk2-bay-r"),
    ):
        fill_checker(bx, 58, 16, 16)
        alpha_over(stage, parts[r_name], bx, 58)
        fill_checker(bx, 76, 16, 32)
        alpha_over(stage, parts[b_name], bx, 76)
        bx += 18

    # Raw 32x32 seat-cafe on checkerboard at x=148, y=67
    fill_checker(148, ov_y, 32, 32)
    alpha_over(stage, parts["mc-kiosk2-seat-cafe"], 148, ov_y)

    im_1x = Image.fromarray(stage, mode="RGBA")
    im_4x = im_1x.resize((stage_w * 4, stage_h * 4), resample=Image.Resampling.NEAREST)
    im_4x.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    parts: dict[str, np.ndarray] = {
        "mc-kiosk2-roof-l": build_roof_l(pal),
        "mc-kiosk2-roof-m": build_roof_m(pal),
        "mc-kiosk2-roof-r": build_roof_r(pal),
        "mc-kiosk2-bay-l": build_bay_l(pal),
        "mc-kiosk2-bay-m": build_bay_m(pal),
        "mc-kiosk2-bay-r": build_bay_r(pal),
        "mc-kiosk2-ov-news": build_ov_news(pal),
        "mc-kiosk2-ov-coffee": build_ov_coffee(pal),
        "mc-kiosk2-ov-flowers": build_ov_flowers(pal),
        "mc-kiosk2-ov-snacks": build_ov_snacks(pal),
        "mc-kiosk2-seat-cafe": build_seat_cafe(pal),
    }

    print(f"Loaded palette '{pal.name}' ({len(pal.allowed_rgb)} locked RGB colors)")
    print("-" * 108)

    # 1. Verify overlay transparency (>=45%) and counter/window alignment
    overlay_trans: dict[str, float] = {}
    for ov_key in (
        "mc-kiosk2-ov-news",
        "mc-kiosk2-ov-coffee",
        "mc-kiosk2-ov-flowers",
        "mc-kiosk2-ov-snacks",
    ):
        overlay_trans[ov_key] = check_overlay_rules(ov_key, parts[ov_key])

    # 2. Save all 11 PNGs and run mandatory verify_part_image mechanical gate
    for name, arr in parts.items():
        out_png = PARTS_DIR / f"{name}.png"
        im = Image.fromarray(arr, mode="RGBA")
        im.save(out_png)
        rep = verify_part_image(out_png, pal)
        sha = pixel_sha256(im)[:12]
        total_px = rep.width * rep.height
        trans_pct = 100.0 * (total_px - rep.opaque_pixels) / total_px
        print(
            f"[PART] {name + '.png':26s} | ok={str(rep.ok):5s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:3d}/{total_px:4d} (trans={trans_pct:4.1f}%) | "
            f"cols={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"Mechanical verification failed for {out_png}: {rep.errors}")

    print("-" * 108)
    # 3. Exact seam equality checks
    check_seam(parts["mc-kiosk2-roof-l"], 15, parts["mc-kiosk2-roof-m"], 0, "roof-l[15] == roof-m[0]")
    check_seam(parts["mc-kiosk2-roof-m"], 15, parts["mc-kiosk2-roof-m"], 0, "roof-m[15] == roof-m[0]")
    check_seam(parts["mc-kiosk2-roof-m"], 15, parts["mc-kiosk2-roof-r"], 0, "roof-m[15] == roof-r[0]")
    check_seam(parts["mc-kiosk2-bay-l"], 15, parts["mc-kiosk2-bay-m"], 0, "bay-l[15]  == bay-m[0]")
    check_seam(parts["mc-kiosk2-bay-m"], 15, parts["mc-kiosk2-bay-m"], 0, "bay-m[15]  == bay-m[0]")
    check_seam(parts["mc-kiosk2-bay-m"], 15, parts["mc-kiosk2-bay-r"], 0, "bay-m[15]  == bay-r[0]")

    print("-" * 108)
    # 4. Render & verify 4x preview composite
    preview_path = OUT_ROOT / "preview_4x.png"
    render_preview_4x(parts, pal, preview_path)
    prev_rep = verify_part_image(preview_path, pal)
    print(
        f"[PREVIEW] {preview_path.name:23s} | ok={str(prev_rep.ok):5s} | "
        f"{prev_rep.width}x{prev_rep.height} | cols={prev_rep.unique_colors:2d} | "
        f"pv={prev_rep.palette_violations} av={prev_rep.alpha_violations} "
        f"pure_black={prev_rep.pure_black_pixels} dark0={prev_rep.interior_dark0_ratio:.3f}"
    )
    if not prev_rep.ok or prev_rep.palette_violations != 0 or prev_rep.alpha_violations != 0 or prev_rep.pure_black_pixels != 0:
        raise ValueError(f"Preview mechanical verification failed for {preview_path}: {prev_rep.errors}")


if __name__ == "__main__":
    main()
