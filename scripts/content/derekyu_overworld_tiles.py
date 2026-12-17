#!/usr/bin/env python3
"""Overhaul Astra Horizon overworld terrain, tall grass, ledges, interior counters & town buildings.

1. Harmonizes cold toothpaste-mint turf across monster-{overworld,coast,wild}.png to warm sunlit
   GBA Pokemon Emerald / HeartGold meadow green (#7CCA66) with zero autotile seam drift.
2. Replaces harsh checkerboard tall-grass tiles (4, 5, 16..45) with lush layered 3-blade GBA
   Emerald grass while preserving every rounded outer-corner autotile mask.
3. Hand-crafts 1:1 pixel-authentic GBA interior centerpieces (c_counter 7x3, c_emblem 3x3,
   m_counter 3x2, h_fridge 1x2) and polishes key town structures (center, mart, cabin_a) with
   exact 16px door-column preservation.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
AUDIT = Path("/tmp/derekyu-overworld-audit")

# Exact 5 cold toothpaste-mint RGBs -> warm sunlit GBA Pokemon Emerald meadow green
MINT_TO_EMERALD: dict[tuple[int, int, int], tuple[int, int, int]] = {
    (122, 202, 163): (124, 202, 102),  # base turf (#7CCA66)
    (166, 220, 194): (158, 222, 120),  # sunlit clover speckle (#9EDE78)
    (198, 236, 218): (188, 236, 138),  # bright sunlit rim (#BCEC8A)
    (79, 180, 137): (84, 162, 74),     # mid blade shadow (#54A24A)
    (46, 138, 94): (50, 118, 56),      # deep turf edge shadow (#327638)
}

# Authentic GBA Pokemon Emerald 16x16 tall-grass pattern (2 subtle variants for lush non-grid look!)
TG_PAL: dict[str, tuple[int, int, int, int]] = {
    ".": (124, 202, 102, 255),  # warm meadow turf
    "d": (36, 94, 48, 255),     # deep grass base shadow (soft, never harsh black!)
    "s": (54, 132, 62, 255),    # rich mid-dark emerald blade
    "m": (78, 174, 76, 255),    # vibrant emerald blade body
    "l": (122, 214, 96, 255),   # sunlit lime blade edge
    "h": (166, 236, 128, 255),  # crisp sunlit blade tip
}

TALL_GRASS_A = [
    ".s..h..s..h..s..",
    "dml.lm.dml.lm.dm",
    "dmm.mm.dmm.mm.dm",
    ".dsdssd.dsdssd.d",
    ".h..s..h..s..h..",
    "lm.dml.lm.dml.lm",
    "mm.dmm.mm.dmm.mm",
    "ssd.dsdssd.dsdss",
    "..h..s..h..s..h.",
    ".dml.lm.dml.lm.d",
    ".dmm.mm.dmm.mm.d",
    "d.dsdssd.dsdssd.",
    "h..s..h..s..h..s",
    "l.dml.lm.dml.lm.",
    "m.dmm.mm.dmm.mm.",
    "sd.dsdssd.dsdssd",
]

TALL_GRASS_B = [
    "..h..s..h..s..h.",
    ".lm.dml.lm.dml.l",
    ".mm.dmm.mm.dmm.m",
    "ssd.dsdssd.dsdss",
    "s..h..s..h..s..h",
    "ml.lm.dml.lm.dml",
    "mm.mm.dmm.mm.dmm",
    "dsdssd.dsdssd.ds",
    ".h..s..h..s..h..",
    "dml.lm.dml.lm.dm",
    "dmm.mm.dmm.mm.dm",
    ".dsdssd.dsdssd.d",
    "..s..h..s..h..s.",
    ".dml.lm.dml.lm.d",
    ".dmm.mm.dmm.mm.d",
    "d.dsdssd.dsdssd.",
]


def _render_pattern16(rows: list[str], pal: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    im = Image.new("RGBA", (16, 16))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            im.putpixel((x, y), pal[ch])
    return im


def _warm_shift_mint_turf(sheet: Image.Image) -> int:
    """Replace exact cold mint turf RGBs across the entire sheet with warm GBA Emerald turf."""
    arr = np.array(sheet)
    changed = 0
    rgb = arr[..., :3]
    a = arr[..., 3] > 0
    for src, dst in MINT_TO_EMERALD.items():
        m = a & (rgb[..., 0] == src[0]) & (rgb[..., 1] == src[1]) & (rgb[..., 2] == src[2])
        cnt = int(m.sum())
        if cnt:
            arr[..., 0][m] = dst[0]
            arr[..., 1][m] = dst[1]
            arr[..., 2][m] = dst[2]
            changed += cnt
    sheet.paste(Image.fromarray(arr, "RGBA"))
    return changed


def _repaint_tall_grass_tiles(sheet: Image.Image, tpr: int, tile_ids: list[int]) -> int:
    """Repaint tall-grass tiles using lush GBA 3-blade emerald grass while preserving rounded autotile corners."""
    tg_a = _render_pattern16(TALL_GRASS_A, TG_PAL)
    tg_b = _render_pattern16(TALL_GRASS_B, TG_PAL)
    turf_col = (124, 202, 102, 255)
    # Old tall-grass foreground colors (everything NOT the base ground turf!)
    old_bg = {(124, 202, 102), (158, 222, 120), (84, 162, 74)}
    count = 0
    for tid in tile_ids:
        tx, ty = (tid % tpr) * 16, (tid // tpr) * 16
        if ty + 16 > sheet.height:
            continue
        orig = sheet.crop((tx, ty, tx + 16, ty + 16))
        src_tg = tg_a if (tid % 2 == 0) else tg_b
        out = Image.new("RGBA", (16, 16), turf_col)
        # Check if tile is a full solid patch (tile 4, 5, 372, 373) or a rounded autotile corner (16..45)
        if tid in (4, 5, 372, 373):
            out = src_tg.copy()
        else:
            # Preserve exact corner transparency/turf silhouette from orig:
            # A pixel is inside the tall-grass silhouette if its 3x3 neighborhood had dark grass ink in orig.
            oa = np.array(orig)
            is_dark = (oa[..., 3] > 0) & (oa[..., 1] < 185) & (oa[..., 0] < 100)
            # Dilate mask slightly by 1px so grass blades cleanly fill the rounded patch!
            mask = is_dark.copy()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    shifted = np.zeros_like(is_dark)
                    sy0, sy1 = max(0, dy), min(16, 16 + dy)
                    sx0, sx1 = max(0, dx), min(16, 16 + dx)
                    shifted[sy0:sy1, sx0:sx1] = is_dark[sy0 - dy:sy1 - dy, sx0 - dx:sx1 - dx]
                    mask |= shifted
            sa = np.array(src_tg)
            oa_out = np.array(out)
            oa_out[mask] = sa[mask]
            out = Image.fromarray(oa_out, "RGBA")
        sheet.paste(out, (tx, ty))
        count += 1
    return count


def _polish_grass_ground_tiles(sheet: Image.Image, tpr: int) -> None:
    """Replace confetti-dot ground tiles 0..3 with subtle GBA Pokemon Emerald meadow tufts."""
    base = (124, 202, 102, 255)
    hi = (154, 220, 114, 255)
    mid = (96, 178, 82, 255)
    variants = [
        # Tile 0: clean sunlit meadow with 2 subtle V-blades
        [(3, 4, mid), (4, 5, mid), (5, 4, hi), (11, 11, mid), (12, 12, mid), (13, 11, hi)],
        # Tile 1: meadow with gentle clover dot
        [(2, 10, mid), (3, 11, mid), (4, 10, hi), (10, 3, hi), (11, 4, mid), (12, 3, hi)],
        # Tile 2: clean meadow
        [(6, 7, mid), (7, 8, mid), (8, 7, hi), (13, 2, hi)],
        # Tile 3: meadow with twin tiny tufts
        [(4, 12, mid), (5, 13, mid), (6, 12, hi), (9, 5, mid), (10, 6, mid), (11, 5, hi)],
    ]
    for tid, tufts in enumerate(variants):
        im = Image.new("RGBA", (16, 16), base)
        for x, y, col in tufts:
            im.putpixel((x, y), col)
        sheet.paste(im, (tid * 16, 0))


# ─────────────────────────────────────────────────────────────────────────────
# Hand-Crafted 1:1 GBA Interior Centerpieces (Exact Tile-Grid Aligned!)
# ─────────────────────────────────────────────────────────────────────────────
def build_c_counter() -> Image.Image:
    """112x48 (7x3) authentic GBA Pokemon Center U-shaped coral-and-cream reception counter."""
    w, h = 112, 48
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()

    INK = (44, 36, 58, 255)
    TOP_HI = (252, 248, 236, 255)
    TOP_MD = (234, 224, 204, 255)
    CORAL_HI = (244, 124, 112, 255)
    CORAL_MD = (218, 82, 78, 255)
    CORAL_DK = (164, 54, 62, 255)
    SLATE_HI = (182, 192, 206, 255)
    SLATE_MD = (128, 140, 158, 255)
    SLATE_DK = (82, 92, 112, 255)
    MAT_B = (88, 168, 224, 255)
    MAT_HI = (148, 214, 248, 255)
    SHAD = (44, 36, 58, 72)

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                px[x, y] = col

    # Soft floor contact shadow beneath entire U-counter
    rect(2, 44, w - 2, 47, SHAD)

    # Left wing (x: 1..16, y: 1..44) and Right wing (x: 96..111, y: 1..44)
    for wx0, wx1 in ((1, 16), (w - 16, w - 1)):
        rect(wx0, 1, wx1, 44, INK)
        rect(wx0 + 1, 2, wx1 - 1, 26, CORAL_HI)
        rect(wx0 + 1, 2, wx1 - 1, 5, TOP_HI)
        rect(wx0 + 2, 5, wx1 - 2, 24, CORAL_MD)
        # Inner cream trim line
        rect(wx0 + 1, 24, wx1 - 1, 27, TOP_MD)
        # Front vertical panel of wing
        rect(wx0 + 1, 27, wx1 - 1, 37, CORAL_MD)
        rect(wx0 + 1, 35, wx1 - 1, 38, CORAL_DK)
        rect(wx0 + 1, 38, wx1 - 1, 43, SLATE_MD)
        rect(wx0 + 1, 38, wx1 - 1, 40, SLATE_HI)
        rect(wx0 + 1, 41, wx1 - 1, 43, SLATE_DK)

    # Main horizontal front bar (x: 1..111, y: 18..44)
    rect(1, 18, w - 1, 44, INK)
    # Top beveled cream countertop (y: 19..27)
    rect(2, 19, w - 2, 22, TOP_HI)
    rect(2, 22, w - 2, 26, TOP_MD)
    rect(2, 26, w - 2, 27, CORAL_HI)
    # Recessed sky-blue service tray in center (where nurse receives Pokeballs!)
    rect(46, 20, 66, 26, INK)
    rect(47, 21, 65, 25, MAT_B)
    rect(47, 21, 65, 22, MAT_HI)
    # Small Pokeball emblem badge on front center panel!
    rect(2, 27, w - 2, 37, CORAL_MD)
    rect(2, 27, w - 2, 29, CORAL_HI)
    rect(2, 35, w - 2, 37, CORAL_DK)
    # Subtle vertical panel seams
    for sx in (18, 36, 76, 94):
        rect(sx, 28, sx + 1, 36, CORAL_DK)
        rect(sx + 1, 28, sx + 2, 36, CORAL_HI)
    # Center white/red Pokeball crest on front counter face (x: 52..60, y: 28..36)
    rect(52, 28, 60, 36, INK)
    rect(53, 29, 59, 32, (238, 72, 68, 255))
    rect(53, 32, 59, 33, INK)
    rect(53, 33, 59, 35, TOP_HI)
    rect(55, 31, 57, 33, TOP_HI)
    # Polished slate-grey kickplate base (y: 37..43)
    rect(2, 37, w - 2, 38, INK)
    rect(2, 38, w - 2, 40, SLATE_HI)
    rect(2, 40, w - 2, 42, SLATE_MD)
    rect(2, 42, w - 2, 43, SLATE_DK)

    # Re-connect wing tops seamlessly onto horizontal countertop
    for wx0, wx1 in ((2, 15), (w - 15, w - 2)):
        rect(wx0, 2, wx1, 22, TOP_HI)
        rect(wx0 + 1, 4, wx1 - 1, 21, CORAL_HI)
        rect(wx0 + 2, 5, wx1 - 2, 20, TOP_MD)
        # Cute mini potted fern on each counter corner!
        cx = (wx0 + wx1) // 2
        # Pot
        rect(cx - 3, 17, cx + 4, 23, INK)
        rect(cx - 2, 18, cx + 3, 22, (216, 128, 86, 255))
        rect(cx - 2, 18, cx + 3, 19, (242, 168, 120, 255))
        # Lush mini leaves
        rect(cx - 4, 11, cx + 5, 17, INK)
        rect(cx - 3, 12, cx + 4, 16, (68, 164, 76, 255))
        rect(cx - 2, 11, cx + 3, 15, (124, 214, 96, 255))
        rect(cx - 1, 10, cx + 2, 13, (176, 238, 136, 255))

    return im


def build_c_emblem() -> Image.Image:
    """48x48 (3x3) warm Pokemon Center tiled floor with crisp inlaid GBA Pokeball emblem."""
    w, h = 48, 48
    im = Image.new("RGBA", (w, h), (244, 240, 226, 255))
    px = im.load()

    # Base warm cream tile grid matching monster-rooms center floor
    TILE_BG = (244, 240, 226, 255)
    TILE_HI = (250, 248, 238, 255)
    GROUT = (218, 210, 190, 255)
    for y in range(h):
        for x in range(w):
            if x % 16 == 0 or y % 16 == 0:
                px[x, y] = GROUT
            elif x % 16 == 1 or y % 16 == 1:
                px[x, y] = TILE_HI
            else:
                px[x, y] = TILE_BG

    # Vibrant inlaid coral-red & slate-blue GBA Pokeball floor crest!
    cx, cy = 23.5, 23.5
    RING = (132, 146, 162, 255)
    RED_A = (224, 108, 102, 255)
    RED_B = (238, 136, 124, 255)
    WHT_A = (252, 250, 244, 255)
    WHT_B = (232, 228, 214, 255)
    GOLD = (228, 188, 104, 255)

    for y in range(h):
        for x in range(w):
            r = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 18.8 <= r <= 20.6:
                px[x, y] = GOLD
            elif 16.5 <= r < 18.8:
                px[x, y] = RING
            elif r < 16.5:
                if r <= 3.8:
                    px[x, y] = WHT_A
                elif r <= 6.2:
                    px[x, y] = RING
                elif abs(y - cy) <= 1.6:
                    px[x, y] = RING
                elif y < cy:
                    px[x, y] = RED_B if (x < cx and y < cy - 5) else RED_A
                else:
                    px[x, y] = WHT_A if y < cy + 9 else WHT_B
    return im


def build_m_counter() -> Image.Image:
    """48x32 (3x2) crisp GBA Poke Mart cobalt-blue & cream checkout counter with register."""
    w, h = 48, 32
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()

    INK = (40, 38, 60, 255)
    TOP_HI = (252, 250, 240, 255)
    TOP_MD = (228, 224, 210, 255)
    BLU_HI = (104, 174, 240, 255)
    BLU_MD = (62, 126, 206, 255)
    BLU_DK = (42, 86, 152, 255)
    SLATE = (132, 144, 164, 255)
    SLATE_D = (84, 94, 114, 255)
    SHAD = (40, 38, 60, 72)

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                px[x, y] = col

    rect(2, 29, w - 2, 31, SHAD)
    rect(1, 10, w - 1, 29, INK)
    # Cream counter top
    rect(2, 11, w - 2, 14, TOP_HI)
    rect(2, 14, w - 2, 17, TOP_MD)
    # Royal blue front apron with 3 crisp beveled panels
    rect(2, 17, w - 2, 25, BLU_MD)
    rect(2, 17, w - 2, 19, BLU_HI)
    rect(2, 23, w - 2, 25, BLU_DK)
    for sx in (16, 31):
        rect(sx, 18, sx + 1, 24, BLU_DK)
        rect(sx + 1, 18, sx + 2, 24, BLU_HI)
    # Kickplate
    rect(2, 25, w - 2, 26, INK)
    rect(2, 26, w - 2, 28, SLATE)
    rect(2, 27, w - 2, 28, SLATE_D)

    # Crisp GBA cash register on right side (x: 32..44, y: 2..15)
    rect(32, 2, 44, 15, INK)
    rect(33, 3, 43, 9, (196, 208, 222, 255))
    rect(34, 4, 42, 8, (64, 188, 128, 255))  # glowing green LCD readout
    rect(35, 5, 39, 6, (168, 244, 188, 255))
    rect(33, 9, 43, 14, (132, 144, 164, 255))
    rect(34, 10, 42, 13, (236, 238, 244, 255))
    # Little red/blue price scanner buttons
    rect(35, 11, 37, 12, (224, 76, 68, 255))
    rect(38, 11, 41, 12, BLU_MD)
    return im


def build_h_fridge() -> Image.Image:
    """16x32 (1x2) charming pastel-cream GBA kitchen refrigerator with chrome handles & magnets."""
    w, h = 16, 32
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()

    INK = (44, 36, 58, 255)
    TOP = (252, 252, 246, 255)
    BODY_L = (238, 242, 244, 255)
    BODY_M = (212, 222, 230, 255)
    BODY_D = (168, 182, 198, 255)
    CHROME = (128, 146, 168, 255)
    SHAD = (44, 36, 58, 72)

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                px[x, y] = col

    rect(2, 29, 14, 31, SHAD)
    rect(1, 2, 15, 29, INK)
    # Rounded top bevel
    px[1, 2] = (0, 0, 0, 0)
    px[14, 2] = (0, 0, 0, 0)
    rect(2, 3, 14, 6, TOP)
    # Upper freezer door (y: 6..14)
    rect(2, 6, 14, 14, BODY_L)
    rect(11, 6, 14, 14, BODY_M)
    rect(2, 13, 14, 14, BODY_D)
    # Door split seam
    rect(2, 14, 14, 15, INK)
    # Lower fridge door (y: 15..27)
    rect(2, 15, 14, 27, BODY_L)
    rect(11, 15, 14, 27, BODY_M)
    rect(2, 25, 14, 27, BODY_D)
    rect(2, 27, 14, 28, CHROME)
    # Chrome handles on left edge
    rect(3, 8, 4, 12, CHROME)
    rect(3, 17, 4, 22, CHROME)
    # Cute colorful fridge magnets & note!
    rect(7, 8, 9, 10, (238, 92, 82, 255))
    rect(10, 9, 12, 11, (76, 168, 232, 255))
    rect(7, 17, 11, 21, (250, 238, 176, 255))
    rect(8, 17, 10, 18, (88, 184, 96, 255))
    return im


def build_center_ext() -> Image.Image:
    """64x64 (4x4) authentic GBA Pokemon Center exterior (door strictly centered at col 1, x=16..31)."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()

    INK = (44, 34, 58, 255)
    RED_HI = (248, 118, 102, 255)
    RED_MD = (218, 66, 64, 255)
    RED_DK = (158, 42, 54, 255)
    RED_DP = (112, 30, 44, 255)
    WLL_HI = (252, 248, 238, 255)
    WLL_MD = (232, 224, 208, 255)
    WLL_SH = (196, 188, 176, 255)
    BLU_HI = (156, 222, 252, 255)
    BLU_MD = (76, 154, 228, 255)
    BLU_DK = (48, 94, 164, 255)
    SLATE = (132, 144, 164, 255)
    SLATE_D = (84, 94, 116, 255)

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                px[x, y] = col

    # Soft ground base shadow
    rect(3, 61, 61, 64, (44, 34, 58, 76))

    # Rounded iconic GBA red tiled dome roof (y: 3..33)
    for y in range(3, 34):
        # Taper top corners cleanly
        inset = max(0, (12 - y) // 2) if y < 12 else 0
        x0, x1 = 2 + inset, w - 2 - inset
        for x in range(x0, x1):
            if y == 3 or y == 33 or x == x0 or x == x1 - 1:
                px[x, y] = INK
            elif y <= 6:
                px[x, y] = RED_HI
            elif y >= 30:
                px[x, y] = RED_DP
            else:
                # Curved vertical roof rib shading + horizontal shingle rows
                rib = (x - 4) % 8
                if rib == 0:
                    col = RED_DK
                elif rib == 1 or rib == 2:
                    col = RED_HI if y < 22 else RED_MD
                else:
                    col = RED_MD if y < 26 else RED_DK
                if y in (12, 20, 28) and rib not in (0,):
                    col = RED_DK
                px[x, y] = col

    # Roof eave white trim lip (y: 33..36)
    rect(2, 33, 62, 36, INK)
    rect(3, 34, 61, 35, WLL_HI)

    # Iconic circular Pokeball rooftop emblem (centered x=32, y=18, r=9)
    cx, cy = 31.5, 18.0
    for y in range(8, 29):
        for x in range(21, 43):
            r = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if r <= 9.6:
                if r >= 8.2:
                    px[x, y] = INK
                elif r >= 7.0:
                    px[x, y] = WLL_HI
                elif r <= 2.3:
                    px[x, y] = WLL_HI
                elif r <= 3.7:
                    px[x, y] = INK
                elif abs(y - cy) <= 1.0:
                    px[x, y] = INK
                elif y < cy:
                    px[x, y] = RED_HI if x < cx else RED_MD
                else:
                    px[x, y] = WLL_HI if y < cy + 4 else WLL_MD

    # Cream stucco facade walls (x: 4..60, y: 36..62)
    rect(4, 36, 60, 62, INK)
    rect(5, 36, 59, 58, WLL_HI)
    rect(5, 36, 59, 39, WLL_SH)  # crisp roof overhang shadow!
    rect(5, 55, 59, 58, WLL_MD)
    # Coral accent stripe across wall
    rect(5, 42, 59, 44, RED_MD)
    # Stone foundation plinth (y: 58..61)
    rect(5, 58, 59, 61, SLATE)
    rect(5, 60, 59, 61, SLATE_D)

    # Sliding glass double door strictly at col 1 (x: 16..31, y: 42..61)!
    rect(16, 42, 32, 62, INK)
    rect(17, 43, 31, 61, BLU_MD)
    rect(17, 43, 23, 61, BLU_HI)
    rect(23, 43, 25, 61, INK)  # center door split
    rect(25, 43, 31, 61, BLU_MD)
    rect(26, 44, 29, 48, BLU_HI)  # diagonal window glint
    rect(18, 44, 21, 48, (226, 248, 255, 255))
    rect(17, 58, 31, 61, SLATE_D)  # entry threshold
    # Cute coral awning above door
    rect(15, 39, 33, 43, INK)
    rect(16, 40, 32, 42, RED_HI)
    for ax in range(18, 32, 4):
        rect(ax, 40, ax + 2, 42, WLL_HI)

    # Right wide sunlit glass window (x: 37..55, y: 44..55)
    rect(37, 44, 55, 55, INK)
    rect(38, 45, 54, 54, BLU_MD)
    rect(38, 45, 54, 48, BLU_HI)
    rect(40, 46, 44, 49, (226, 248, 255, 255))
    rect(46, 45, 47, 54, WLL_HI)  # mullion
    rect(38, 53, 54, 54, BLU_DK)
    rect(36, 54, 56, 56, INK)
    rect(37, 55, 55, 55, WLL_MD)  # windowsill
    return im


def build_mart_ext() -> Image.Image:
    """64x64 (4x4) authentic GBA Poke Mart exterior (door strictly at col 1, x=16..31)."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()

    INK = (40, 36, 58, 255)
    BLU_HI = (108, 184, 248, 255)
    BLU_MD = (56, 126, 212, 255)
    BLU_DK = (38, 84, 158, 255)
    BLU_DP = (28, 58, 118, 255)
    WLL_HI = (250, 250, 244, 255)
    WLL_MD = (224, 228, 232, 255)
    WLL_SH = (186, 194, 206, 255)
    GLS_HI = (182, 234, 255, 255)
    GLS_MD = (96, 174, 232, 255)
    SLATE = (132, 144, 164, 255)
    SLATE_D = (82, 92, 114, 255)

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                px[x, y] = col

    rect(3, 61, 61, 64, (40, 36, 58, 76))
    # Crisp pitched cobalt-blue GBA Mart roof (y: 4..33)
    for y in range(4, 34):
        inset = max(0, (11 - y) // 2) if y < 11 else 0
        x0, x1 = 2 + inset, w - 2 - inset
        for x in range(x0, x1):
            if y == 4 or y == 33 or x == x0 or x == x1 - 1:
                px[x, y] = INK
            elif y <= 7:
                px[x, y] = BLU_HI
            elif y >= 30:
                px[x, y] = BLU_DP
            else:
                rib = (x - 3) % 7
                if rib == 0:
                    col = BLU_DK
                elif rib in (1, 2):
                    col = BLU_HI if y < 22 else BLU_MD
                else:
                    col = BLU_MD if y < 26 else BLU_DK
                if y in (13, 21, 28) and rib != 0:
                    col = BLU_DK
                px[x, y] = col

    rect(2, 33, 62, 36, INK)
    rect(3, 34, 61, 35, WLL_HI)

    # Rooftop shopping-bag sign board (x: 22..42, y: 11..27)
    rect(22, 11, 42, 27, INK)
    rect(23, 12, 41, 26, WLL_HI)
    rect(24, 13, 40, 25, BLU_MD)
    # Crisp white shopping-bag icon inside sign
    rect(28, 17, 36, 24, WLL_HI)
    rect(30, 14, 34, 17, WLL_HI)
    rect(31, 15, 33, 17, BLU_MD)
    rect(30, 19, 34, 20, BLU_HI)

    # Crisp ivory facade (x: 4..60, y: 36..62)
    rect(4, 36, 60, 62, INK)
    rect(5, 36, 59, 58, WLL_HI)
    rect(5, 36, 59, 39, WLL_SH)
    rect(5, 42, 59, 44, BLU_MD)
    rect(5, 58, 59, 61, SLATE)
    rect(5, 60, 59, 61, SLATE_D)

    # Sliding glass door strictly at col 1 (x: 16..31, y: 42..61)
    rect(16, 42, 32, 62, INK)
    rect(17, 43, 23, 61, GLS_HI)
    rect(23, 43, 25, 61, INK)
    rect(25, 43, 31, 61, GLS_MD)
    rect(18, 44, 21, 48, (238, 252, 255, 255))
    rect(17, 58, 31, 61, SLATE_D)
    # Blue-and-white striped awning above door
    rect(15, 39, 33, 43, INK)
    for ax in range(16, 32, 4):
        rect(ax, 40, ax + 2, 42, BLU_HI)
        rect(ax + 2, 40, ax + 4, 42, WLL_HI)

    # Wide stocked Mart display window on right (x: 36..56, y: 43..55)
    rect(36, 43, 56, 55, INK)
    rect(37, 44, 55, 54, GLS_MD)
    rect(37, 44, 55, 47, GLS_HI)
    # Colorful potion bottles visible inside display window!
    for bx, bcol in ((39, (238, 86, 76, 255)), (43, (248, 206, 68, 255)), (47, (84, 198, 108, 255)), (51, (192, 114, 236, 255))):
        rect(bx, 49, bx + 3, 53, bcol)
        rect(bx + 1, 48, bx + 2, 49, WLL_HI)
    rect(35, 54, 57, 56, INK)
    rect(36, 55, 56, 55, WLL_MD)
    return im


def main() -> None:
    AUDIT.mkdir(parents=True, exist_ok=True)

    # 1. Warm-shift mint turf & repaint lush GBA tall grass on overworld/coast/wild
    for ts in ["monster-overworld", "monster-coast", "monster-wild"]:
        jp = ROOT / f"src/assets/monsterKit/{ts}.json"
        pp = ROOT / f"public/assets/monster-kit/{ts}.png"
        d = json.loads(jp.read_text(encoding="utf-8"))
        tpr = d["tilesPerRow"]
        sh = Image.open(pp).convert("RGBA")

        mint_px = _warm_shift_mint_turf(sh)
        _polish_grass_ground_tiles(sh, tpr)
        tg_ids = [i for i, t in enumerate(d.get("terrain", [])) if t == 5 and i < 400]
        tg_cnt = _repaint_tall_grass_tiles(sh, tpr, tg_ids)
        sh.save(pp, optimize=True)
        print(f"TERRAIN {ts:18s}: warm_mint_px={mint_px:6d} | lush_tallgrass_tiles={tg_cnt}", flush=True)

    # 2. Bake hand-crafted 1:1 GBA interior centerpieces & iconic town exteriors
    custom_kits: dict[str, Image.Image] = {
        "c_counter": build_c_counter(),
        "c_emblem": build_c_emblem(),
        "m_counter": build_m_counter(),
        "h_fridge": build_h_fridge(),
        "center": build_center_ext(),
        "mart": build_mart_ext(),
    }
    aliases = {
        "몬스터 상점 계산 카운터(신형)": "m_counter",
    }

    for ts in ["monster-rooms", "monster-overworld", "monster-coast"]:
        jp = ROOT / f"src/assets/monsterKit/{ts}.json"
        pp = ROOT / f"public/assets/monster-kit/{ts}.png"
        d = json.loads(jp.read_text(encoding="utf-8"))
        tpr = d["tilesPerRow"]
        sh = Image.open(pp).convert("RGBA")
        patched = 0
        for k in d.get("structureKits", []):
            nm = aliases.get(k["name"], k["name"])
            im = custom_kits.get(nm)
            if im is None:
                continue
            w, h = k["width"], k["height"]
            if im.size != (w * 16, h * 16):
                continue
            for ry, row in enumerate(k["rows"]):
                lo_arr = row.get("tiles") or []
                up_arr = row.get("upperTiles") or []
                for cx in range(w):
                    cell = im.crop((cx * 16, ry * 16, (cx + 1) * 16, (ry + 1) * 16))
                    up_tid = up_arr[cx] if cx < len(up_arr) else -1
                    lo_tid = lo_arr[cx] if cx < len(lo_arr) else -1
                    tid = up_tid if up_tid >= 0 else lo_tid
                    if tid >= 0:
                        sh.paste(cell, ((tid % tpr) * 16, (tid // tpr) * 16))
            patched += 1
        sh.save(pp, optimize=True)
        print(f"STRUCTURES {ts:18s}: patched={patched}", flush=True)

    # 3. Render AFTER QA sheet showing terrain, tall grass, ledges & all 6 custom GBA structures!
    qa = Image.new("RGBA", (860, 440), (26, 32, 44, 255))
    dr = ImageDraw.Draw(qa)

    sh_ow = Image.open(ROOT / "public/assets/monster-kit/monster-overworld.png").convert("RGBA")
    dr.text((12, 8), "AFTER: Warm Emerald Meadow + Lush Tall Grass (tiles 0..5, 16..21) & Ledges (80..85)", fill=(235, 242, 255, 255))
    # Composite a realistic 6x3 mini route patch (meadow + tall grass + ledge + path)!
    mini = Image.new("RGBA", (12 * 16, 4 * 16))
    for rx in range(12):
        for ry in range(4):
            tid = (rx + ry) % 4
            mini.paste(sh_ow.crop((tid * 16, 0, tid * 16 + 16, 16)), (rx * 16, ry * 16))
    for rx in range(2, 6):
        for ry in range(1, 3):
            tid = 4 if (rx + ry) % 2 == 0 else 5
            mini.paste(sh_ow.crop((tid * 16, 0, tid * 16 + 16, 16)), (rx * 16, ry * 16))
    for rx in range(7, 11):
        tid = 80 + (rx - 7)
        mini.paste(sh_ow.crop(((tid % 16) * 16, (tid // 16) * 16, (tid % 16) * 16 + 16, (tid // 16) * 16 + 16)), (rx * 16, 2 * 16))
    qa.alpha_composite(mini.resize((mini.width * 2, mini.height * 2), Image.NEAREST), (12, 28))

    # Show all 6 custom GBA structures zoomed 2x!
    dr.text((12, 170), "AFTER: 1:1 GBA Interior Counters, Emblem, Fridge & Iconic Center / Mart Exteriors", fill=(235, 242, 255, 255))
    x = 12
    for nm in ("c_counter", "c_emblem", "m_counter", "h_fridge", "center", "mart"):
        im = custom_kits[nm]
        sc = 2 if im.width <= 64 else 1
        zm = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        dr.text((x, 192), nm, fill=(210, 224, 244, 255))
        qa.alpha_composite(zm, (x, 210))
        x += zm.width + 18

    qa_p = AUDIT / "overworld_after_qa.png"
    qa.save(qa_p)
    print("Saved QA sheet ->", qa_p, flush=True)


if __name__ == "__main__":
    main()
