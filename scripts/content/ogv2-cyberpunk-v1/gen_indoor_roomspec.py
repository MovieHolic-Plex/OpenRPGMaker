#!/usr/bin/env python3
"""Generate Cyberpunk Neon City v1 indoor floors (8 x 64x64), interior wall strips (6 x 48x32),
and 38 rich 3/4 top-down RoomSpec interior objects across 5 venues.

Outputs:
  - tiledata/cyberpunk-ogv2-v1/indoor_floors/*.png (8 x 64x64, dL <= 20.0, adj <= 3.2)
  - tiledata/cyberpunk-ogv2-v1/indoor/*.png        (6 walls + 38 props = 44 PNGs)
  - tiledata/cyberpunk-ogv2-v1/indoor_manifest.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    ALLOWED_RGB,
    BUNDLE_DIR,
    INDOOR_DIR,
    R,
    RGBA,
    TRANSPARENT,
    Canvas,
    hash2d,
    save_png,
    verify_sprite,
)

INDOOR_FLOORS_DIR = BUNDLE_DIR / "indoor_floors"
MANIFEST_PATH = BUNDLE_DIR / "indoor_manifest.json"
TILE_SIZE = 16


# ===========================================================================
# Part 1: 8 Low-Contrast 64x64 Seamless Indoor Floors (dL <= 20.0, adj <= 3.2)
# ===========================================================================


def gen_flr_clinic_polymer() -> Image.Image:
    """cp-v1-flr-clinic-polymer: Sterile cool-white medical polymer sheet tiles + subtle cyan seam."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    seam = R("coolwhite", 2)      # L=74.4
    cyan_s = R("glass", 5)        # L=75.3
    lo = R("white", 2)            # L=76.5
    mid = R("coolwhite", 3)       # L=83.8
    b2 = R("white", 3)            # L=85.1
    hi = R("coolwhite", 4)        # L=91.1

    for y in range(h):
        for x in range(w):
            row = y // 16
            ry = y % 16
            sx = (x + (16 if row % 2 == 1 else 0)) % 32
            if ry == 15 or sx == 31:
                c = cyan_s if (ry == 15 and 6 <= sx <= 24 and row % 2 == 0) else seam
            elif ry == 0 and 1 <= sx <= 29:
                c = hi
            elif ry == 14 or sx == 30:
                c = lo
            else:
                c = b2 if ((row + (x // 32)) % 2 == 0) else mid
                if (sx in (3, 27)) and (ry in (3, 12)):
                    c = seam
            px[x, y] = c
    return im


def gen_flr_club_dark_slate() -> Image.Image:
    """cp-v1-flr-club-dark-slate: Dark charcoal club slate slabs with subtle indigo sheen."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    mrt = R("asphalt", 1)         # L=28.6
    lo = R("kawara", 1)           # L=30.6
    b1 = R("tarmac", 1)           # L=34.9
    b2 = R("tarmac", 2)           # L=38.4
    sheen = R("kawara", 2)        # L=38.8
    hi = R("navy", 3)             # L=42.2

    for y in range(h):
        for x in range(w):
            row = y // 8
            ry = y % 8
            sx = (x + (8 if row % 2 == 1 else 0)) % 16
            if ry == 7 or sx == 15:
                c = mrt
            elif (ry in (0, 6)) and (sx in (0, 14)):
                c = lo
            elif ry == 0 and 1 <= sx <= 10:
                c = hi if (row % 2 == 0) else sheen
            elif ry == 6 or sx == 14:
                c = lo
            else:
                n = hash2d(x, y, 19) % 6
                c = sheen if n == 0 else (b2 if n in (1, 2) else b1)
            px[x, y] = c
    return im


def gen_flr_hacker_cable_mat() -> Image.Image:
    """cp-v1-flr-hacker-cable-mat: Anti-static dark rubber bunker mats with recessed cable grooves."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    groove = R("tarmac", 0)       # L=28.6
    lo = R("steel", 1)            # L=31.6
    body1 = R("tarmac", 1)        # L=34.9
    body2 = R("tarmac", 2)        # L=38.4
    teal_ch = R("midori", 2)      # L=39.5
    rib = R("steel", 2)           # L=41.3
    amber_ch = R("straw", 1)      # L=44.3

    for y in range(h):
        for x in range(w):
            lx, ly = x % 16, y % 16
            # Horizontal recessed cable duct at y in 30..33 & vertical branch at x in 30..33
            if 30 <= y <= 33:
                if y in (30, 33):
                    c = groove
                elif y == 31:
                    c = teal_ch if (x % 8 != 0) else lo
                else:
                    c = amber_ch if (x % 8 != 4) else lo
            elif lx == 15 or ly == 15:
                c = groove
            elif ly == 0 and 1 <= lx <= 13:
                c = rib
            elif lx == 0 and 1 <= ly <= 13:
                c = body2
            else:
                c = body2 if (ly in (4, 8, 12) and 2 <= lx <= 12) else body1
                if lx in (2, 12) and ly in (2, 13):
                    c = lo
            px[x, y] = c
    return im


def gen_flr_corp_marble() -> Image.Image:
    """cp-v1-flr-corp-marble: Megacorp polished ash-white marble slabs with diagonal mineral veins."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    seam = R("white", 2)          # L=76.5
    vein_d = R("stone", 5)        # L=78.9
    vein_l = R("coolwhite", 3)    # L=83.8
    base_a = R("white", 3)        # L=85.1
    base_b = R("coolwhite", 4)    # L=91.1
    hi = R("white", 5)            # L=95.1

    for y in range(h):
        for x in range(w):
            row = y // 16
            ry = y % 16
            sx = (x + (16 if row % 2 == 1 else 0)) % 32
            if ry == 15 or sx == 31:
                c = seam
            elif ry == 0 and 1 <= sx <= 28:
                c = hi
            else:
                c = base_b if ((row + x // 32) % 2 == 0) else base_a
                v = (x + y * 2 + row * 7) % 23
                if v == 0:
                    c = vein_d
                elif v in (1, 22):
                    c = vein_l
            px[x, y] = c
    return im


def gen_flr_kowloon_tile() -> Image.Image:
    """cp-v1-flr-kowloon-tile: Weathered noodle-shop/tenement ceramic floor tiles (dL <= 17)."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    grout = R("flagstone", 2)     # L=48.2
    scuff = R("concrete", 2)      # L=53.8
    warm_lo = R("earth", 2)       # L=55.5
    ochre = R("straw", 2)         # L=56.8
    mid = R("flagstone", 3)       # L=58.2
    warm_mid = R("earth", 3)      # L=60.4
    hi = R("concrete", 3)         # L=64.2

    for y in range(h):
        for x in range(w):
            gx, gy = x // 8, y // 8
            lx, ly = x % 8, y % 8
            if lx == 7 or ly == 7:
                c = grout if (x + y) % 3 != 0 else scuff
            elif (lx in (0, 6)) and (ly in (0, 6)):
                c = scuff
            elif ly == 0 and 1 <= lx <= 5:
                c = hi if ((gx + gy) % 2 == 0) else warm_mid
            elif ly == 6 or lx == 6:
                c = warm_lo if ((gx + gy) % 3 == 0) else scuff
            else:
                alt = (gx + gy) % 2
                c = mid if alt == 0 else ochre
                if hash2d(x, y, 53) % 13 == 0:
                    c = scuff
            px[x, y] = c
    return im


def gen_flr_server_grate() -> Image.Image:
    """cp-v1-flr-server-grate: Perforated data-center raised steel floor panels with cool subfloor tint."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    seam = R("kuro", 2)           # L=31.1
    slot = R("tile", 1)           # L=34.6
    teal_sub = R("midori", 2)     # L=39.5
    body = R("ibushi", 2)         # L=39.9
    mid = R("steel", 2)           # L=41.3
    rim = R("kawara", 3)          # L=47.2

    for y in range(h):
        for x in range(w):
            lx, ly = x % 16, y % 16
            if lx == 15 or ly == 15:
                c = seam
            elif ly == 0 and 1 <= lx <= 13:
                c = rim
            elif lx == 0 and 1 <= ly <= 13:
                c = mid
            else:
                c = body
                # Calm spaced airflow vent slots inside panel center
                if ly in (4, 7, 10) and lx in (3, 4, 7, 8, 11, 12):
                    c = teal_sub if ((x // 16 + y // 16) % 2 == 0 and ly == 7) else slot
                elif lx in (2, 13) and ly in (2, 13):
                    c = mid
            px[x, y] = c
    return im


def gen_flr_vip_crimson_rug() -> Image.Image:
    """cp-v1-flr-vip-crimson-rug: Velvety cyberpunk VIP lounge crimson/plum woven carpet."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    deep = R("maple", 1)          # L=29.1
    lo = R("brick", 1)            # L=31.5
    b1 = R("red", 1)              # L=34.6
    b2 = R("maple", 2)            # L=36.9
    plum = R("pink", 1)           # L=39.8
    hi = R("red", 2)              # L=44.0

    for y in range(h):
        for x in range(w):
            # Smooth plush 4x4 velvety weave
            tw = ((x // 4) + (y // 4)) % 3
            c = b2 if tw == 0 else (b1 if tw == 1 else lo)
            # Tone-on-tone 32x32 Art-Deco diamond medallion
            lx, ly = x % 32, y % 32
            md = abs(lx - 16) + abs(ly - 16)
            if md in (9, 10):
                c = plum if md == 9 else b2
            elif md == 11:
                c = deep
            elif md in (1, 2) and (lx == 16 or ly == 16):
                c = hi
            px[x, y] = c
    return im


def gen_flr_garage_epoxy() -> Image.Image:
    """cp-v1-flr-garage-epoxy: Industrial cyber-garage sealed blue-grey epoxy concrete."""
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    assert px is not None
    seam = R("tile", 2)           # L=43.0
    oil = R("pavement", 2)        # L=46.1
    lo = R("kawara", 3)           # L=47.2
    mid1 = R("steel", 3)          # L=51.8
    mid2 = R("tile", 3)           # L=51.9
    hi1 = R("pavement", 3)        # L=55.8
    hi2 = R("kawara", 4)          # L=56.4

    for y in range(h):
        for x in range(w):
            lx, ly = x % 32, y % 32
            if lx == 31 or ly == 31:
                c = seam
            elif ly == 0 and 1 <= lx <= 29:
                c = hi2
            elif lx == 0 and 1 <= ly <= 29:
                c = hi1
            else:
                n = hash2d(x // 2, y // 2, 71) % 7
                c = mid2 if n in (0, 1, 2) else (mid1 if n in (3, 4) else lo)
                if ((x - 10) ** 2 + (y - 18) ** 2 <= 12) or ((x - 44) ** 2 + (y - 48) ** 2 <= 10):
                    c = oil
            px[x, y] = c
    return im


# ===========================================================================
# Shared 3/4 Pixel-Art Drawing Helpers for Walls & RoomSpec Furniture
# ===========================================================================

OUTLINE_DARK = R("kuro", 0)
OUTLINE_INK = R("ink", 0)
SHADOW_BASE = R("tarmac", 0)


def draw_box_3d(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str,
    *,
    top_idx: int = 4,
    hi_idx: int = 5,
    front_idx: int = 2,
    sh_idx: int = 1,
    out_col: RGBA = OUTLINE_DARK,
     chamfer: bool = True,
) -> None:
    """Draw a crisp 3/4 top-down rectangular volume with visible top plane + front elevation."""
    total_h = top_h + front_h
    x1 = x0 + w - 1
    y_split = y0 + top_h
    y1 = y0 + total_h - 1

    # Fill body
    cv.fill_rect(x0, y0, w, total_h, out_col)
    if chamfer and w >= 8:
        cv.set(x0, y0, TRANSPARENT)
        cv.set(x1, y0, TRANSPARENT)
        cv.set(x0 + 1, y0, out_col)
        cv.set(x1 - 1, y0, out_col)
        cv.set(x0, y0 + 1, out_col)
        cv.set(x1, y0 + 1, out_col)

    # Top plane
    cv.fill_rect(x0 + 1, y0 + 1, w - 2, max(1, top_h - 1), R(ramp, top_idx))
    cv.hline(x0 + 2 if chamfer else x0 + 1, x1 - (2 if chamfer else 1), y0 + 1, R(ramp, hi_idx))
    if top_h >= 4:
        cv.hline(x0 + 1, x1 - 1, y_split - 1, R(ramp, hi_idx))

    # Front elevation
    if front_h > 0:
        cv.hline(x0 + 1, x1 - 1, y_split, R(ramp, sh_idx))
        if front_h >= 2:
            cv.fill_rect(x0 + 1, y_split + 1, w - 2, max(1, front_h - 2), R(ramp, front_idx))
        if front_h >= 3:
            cv.hline(x0 + 1, x1 - 1, y1 - 1, R(ramp, sh_idx))
            cv.vline(x0 + 1, y_split + 1, y1 - 1, R(ramp, min(len(R_LEN(ramp)) - 1, front_idx + 1)))
            cv.vline(x1 - 1, y_split + 1, y1 - 1, R(ramp, sh_idx))


def R_LEN(ramp: str) -> list[int]:
    from common import RAMPS
    return list(range(len(RAMPS[ramp])))


def draw_panel_inset(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    fill_c: RGBA,
    top_shadow: RGBA,
    bot_hi: RGBA,
) -> None:
    cv.fill_rect(x0, y0, w, h, fill_c)
    cv.hline(x0, x0 + w - 1, y0, top_shadow)
    cv.vline(x0, y0, y0 + h - 1, top_shadow)
    if h >= 3:
        cv.hline(x0 + 1, x0 + w - 1, y0 + h - 1, bot_hi)


def draw_bottle(cv: Canvas, x: int, y_bot: int, ramp: str, h: int = 5) -> None:
    """Small 2px-wide synth-liquor / med vial standing in 3/4 view."""
    cv.set(x, y_bot - h + 1, R("white", 5))
    for dy in range(1, h):
        cv.set(x, y_bot - h + 1 + dy, R(ramp, 4 if dy == 2 else 3))
        cv.set(x + 1, y_bot - h + 1 + dy, R(ramp, 1))


# ===========================================================================
# Part 2: 6 x 48x32 (3x2 tile) 3/4 Interior Wall Strips
# ===========================================================================


def gen_iwall_clinic_sterile() -> Image.Image:
    """cp-v1-iwall-clinic-sterile: White/steel med-tech panels + cyan diagnostic strip."""
    cv = Canvas(48, 32)
    # 3/4 wall top cap (y=0..5)
    cv.fill_rect(0, 0, 48, 6, R("steel", 1))
    cv.hline(0, 47, 0, OUTLINE_DARK)
    cv.fill_rect(0, 1, 48, 3, R("steel", 3))
    cv.hline(0, 47, 1, R("steel", 4))
    cv.hline(0, 47, 4, R("coolwhite", 4))
    cv.hline(0, 47, 5, R("steel", 1))
    # Sterile modular bays (3 x 16px)
    cv.fill_rect(0, 6, 48, 21, R("coolwhite", 4))
    for bx in (0, 16, 32):
        cv.vline(bx, 6, 26, R("coolwhite", 2))
        cv.vline(bx + 15, 6, 26, R("coolwhite", 1))
        draw_panel_inset(cv, bx + 2, 8, 12, 6, R("white", 5), R("coolwhite", 2), R("white", 6))
        draw_panel_inset(cv, bx + 2, 19, 12, 6, R("coolwhite", 3), R("coolwhite", 1), R("coolwhite", 5))
        # Red/teal med cross badge on middle bay, vents on side bays
        if bx == 16:
            cv.hline(bx + 6, bx + 8, 11, R("red", 3))
            cv.vline(bx + 7, 10, 12, R("red", 3))
        else:
            cv.set(bx + 4, 10, R("teal", 3))
            cv.set(bx + 5, 10, R("glass", 4))
    # Continuous glowing cyan diagnostic strip
    cv.hline(0, 47, 15, R("glass", 2))
    cv.hline(0, 47, 16, R("glass", 6))
    cv.hline(0, 47, 17, R("teal", 3))
    for x in range(3, 48, 8):
        cv.set(x, 16, R("white", 6))
    # Stainless steel baseboard
    cv.fill_rect(0, 27, 48, 5, R("steel", 2))
    cv.hline(0, 47, 27, R("steel", 4))
    cv.hline(0, 47, 30, R("steel", 1))
    cv.hline(0, 47, 31, OUTLINE_DARK)
    return cv.im


def gen_iwall_neon_club() -> Image.Image:
    """cp-v1-iwall-neon-club: Dark acoustic rib wall + magenta/pink neon trim."""
    cv = Canvas(48, 32)
    # Dark architectural cornice (y=0..5)
    cv.fill_rect(0, 0, 48, 6, R("kuro", 1))
    cv.hline(0, 47, 0, OUTLINE_DARK)
    cv.fill_rect(0, 1, 48, 3, R("kuro", 2))
    cv.hline(0, 47, 1, R("kawara", 3))
    cv.hline(0, 47, 4, R("pink", 4))
    cv.hline(0, 47, 5, R("pink", 2))
    # Acoustic dark vertical ribs
    for x in range(48):
        col = R("kuro", 1) if x % 2 == 0 else R("navy", 1)
        cv.vline(x, 6, 26, col)
    for bx in (0, 16, 32):
        cv.vline(bx, 6, 26, OUTLINE_DARK)
        # Magenta/cyan neon geometric club frame
        cv.stroke_rect(bx + 2, 8, 12, 11, R("pink", 3))
        cv.hline(bx + 3, bx + 12, 9, R("pink", 5))
        cv.hline(bx + 4, bx + 11, 13, R("glass", 5) if bx == 16 else R("pink", 4))
    # Lower neon underglow rail
    cv.hline(0, 47, 22, R("pink", 1))
    cv.hline(0, 47, 23, R("pink", 5))
    cv.hline(0, 47, 24, R("pink", 2))
    # Dark chrome kickplate
    cv.fill_rect(0, 27, 48, 5, R("kuro", 2))
    cv.hline(0, 47, 27, R("kawara", 4))
    cv.hline(0, 47, 31, OUTLINE_DARK)
    return cv.im


def gen_iwall_hacker_bunker() -> Image.Image:
    """cp-v1-iwall-hacker-bunker: Reinforced concrete + heavy cable conduits & junction boxes."""
    cv = Canvas(48, 32)
    cv.fill_rect(0, 0, 48, 6, R("pavement", 1))
    cv.hline(0, 47, 0, OUTLINE_DARK)
    cv.fill_rect(0, 1, 48, 3, R("concrete", 2))
    cv.hline(0, 47, 1, R("concrete", 3))
    cv.hline(0, 47, 5, R("pavement", 0))
    # Concrete bays
    for y in range(6, 27):
        for x in range(48):
            n = hash2d(x, y, 91) % 6
            cv.set(x, y, R("concrete", 2) if n in (0, 1) else (R("pavement", 2) if n in (2, 3, 4) else R("pavement", 1)))
    for bx in (0, 16, 32):
        cv.vline(bx, 6, 26, R("pavement", 0))
        cv.vline(bx + 1, 6, 26, R("concrete", 3))
    # Horizontal cable conduits
    cv.hline(0, 47, 10, R("steel", 4))
    cv.hline(0, 47, 11, R("steel", 1))
    cv.hline(0, 47, 14, R("teal", 3))
    cv.hline(0, 47, 15, R("teal", 1))
    cv.hline(0, 47, 16, R("orange", 3))
    # Junction boxes on bays 0 and 2
    for jx in (5, 37):
        draw_box_3d(cv, jx, 11, 7, 2, 7, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
        cv.set(jx + 2, 15, R("green", 4))
        cv.set(jx + 4, 15, R("yellow", 4))
    # Hazard-striped steel baseboard
    cv.fill_rect(0, 27, 48, 5, R("steel", 1))
    for x in range(48):
        cv.set(x, 28, R("yellow", 3) if ((x + 0) % 6 < 3) else R("kuro", 1))
        cv.set(x, 29, R("yellow", 2) if ((x + 1) % 6 < 3) else R("kuro", 1))
    cv.hline(0, 47, 27, R("steel", 3))
    cv.hline(0, 47, 31, OUTLINE_DARK)
    return cv.im


def gen_iwall_megacorp_sleek() -> Image.Image:
    """cp-v1-iwall-megacorp-sleek: Dark obsidian slate + brushed brass/gold architectural trim."""
    cv = Canvas(48, 32)
    cv.fill_rect(0, 0, 48, 6, R("kuro", 1))
    cv.hline(0, 47, 0, OUTLINE_DARK)
    cv.fill_rect(0, 1, 48, 3, R("kuro", 3))
    cv.hline(0, 47, 1, R("kuro", 4))
    cv.hline(0, 47, 4, R("yellow", 4))
    cv.hline(0, 47, 5, R("yellow", 2))
    # Sleek obsidian panels with brass inlay pillars
    cv.fill_rect(0, 6, 48, 21, R("kuro", 2))
    for bx in (0, 16, 32):
        cv.vline(bx, 6, 26, R("yellow", 3))
        cv.vline(bx + 1, 6, 26, R("yellow", 1))
        draw_panel_inset(cv, bx + 3, 8, 11, 16, R("kawara", 1), R("kuro", 0), R("kuro", 3))
        # Subtle gold geometric chevron inside each panel
        cv.hline(bx + 5, bx + 11, 11, R("yellow", 4))
        cv.vline(bx + 8, 11, 21, R("yellow", 2))
    # Marble & brass plinth
    cv.fill_rect(0, 27, 48, 5, R("kuro", 1))
    cv.hline(0, 47, 27, R("yellow", 4))
    cv.hline(0, 47, 28, R("yellow", 2))
    cv.hline(0, 47, 31, OUTLINE_DARK)
    return cv.im


def gen_iwall_kowloon_grime() -> Image.Image:
    """cp-v1-iwall-kowloon-grime: Tiled/rusted tenement wall + copper/iron pipes."""
    cv = Canvas(48, 32)
    cv.fill_rect(0, 0, 48, 5, R("stone", 1))
    cv.hline(0, 47, 0, OUTLINE_DARK)
    cv.fill_rect(0, 1, 48, 3, R("flagstone", 3))
    cv.hline(0, 47, 1, R("flagstone", 4))
    # Upper stained concrete/plaster (y=5..15)
    for y in range(5, 16):
        for x in range(48):
            n = hash2d(x, y, 33) % 7
            cv.set(x, y, R("flagstone", 4) if n in (0, 1) else (R("flagstone", 3) if n in (2, 3, 4) else R("earth", 2)))
    # Lower grimy green-grey ceramic tile wainscoting (y=16..27)
    cv.hline(0, 47, 16, R("midori", 5))
    for y in range(17, 28):
        for x in range(48):
            if x % 4 == 0 or y % 4 == 1:
                cv.set(x, y, R("midori", 1))
            else:
                cv.set(x, y, R("midori", 3) if (x // 4 + y // 4) % 2 == 0 else R("midori", 2))
    # Rusted horizontal pipe + vertical riser + red shutoff valve
    cv.hline(0, 47, 9, R("rooftile", 5))
    cv.hline(0, 47, 10, R("brick", 3))
    cv.hline(0, 47, 11, R("brick", 1))
    for cx in (11, 27, 43):
        cv.vline(cx, 8, 12, R("steel", 3))
    cv.vline(22, 6, 27, R("steel", 3))
    cv.vline(23, 6, 27, R("brick", 2))
    # Red valve wheel
    cv.stroke_rect(21, 13, 4, 4, R("red", 3))
    cv.set(22, 14, R("red", 5))
    # Damp stained baseboard
    cv.fill_rect(0, 28, 48, 4, R("stone", 1))
    cv.hline(0, 47, 28, R("flagstone", 2))
    cv.hline(0, 47, 31, OUTLINE_DARK)
    return cv.im


def gen_iwall_server_vault() -> Image.Image:
    """cp-v1-iwall-server-vault: Armored bulkhead panels + glowing teal LEDs."""
    cv = Canvas(48, 32)
    cv.fill_rect(0, 0, 48, 6, R("steel", 1))
    cv.hline(0, 47, 0, OUTLINE_DARK)
    cv.fill_rect(0, 1, 48, 3, R("ibushi", 3))
    cv.hline(0, 47, 1, R("ibushi", 5))
    cv.hline(0, 47, 5, OUTLINE_DARK)
    # Armored bulkhead bays
    cv.fill_rect(0, 6, 48, 21, R("ibushi", 2))
    for bx in (0, 16, 32):
        cv.vline(bx, 6, 26, OUTLINE_DARK)
        cv.vline(bx + 1, 6, 26, R("ibushi", 4))
        draw_panel_inset(cv, bx + 3, 8, 11, 16, R("steel", 1), OUTLINE_DARK, R("ibushi", 3))
        # Glowing teal telemetry LED matrix & vent louvers
        for ly in (10, 12):
            cv.set(bx + 5, ly, R("teal", 5))
            cv.set(bx + 7, ly, R("teal", 3))
            cv.set(bx + 9, ly, R("glass", 5))
        for vy in range(15, 23, 2):
            cv.hline(bx + 5, bx + 11, vy, R("kuro", 0))
            cv.hline(bx + 5, bx + 11, vy + 1, R("steel", 3))
    # Heavy bolted floor flange
    cv.fill_rect(0, 27, 48, 5, R("steel", 2))
    cv.hline(0, 47, 27, R("steel", 4))
    for x in range(3, 48, 8):
        cv.set(x, 29, R("steel", 5))
    cv.hline(0, 47, 31, OUTLINE_DARK)
    return cv.im


# ===========================================================================
# Part 3A: Venue 1 — Ripperdoc Cyberware Clinic (8 Props)
# ===========================================================================


def gen_surgical_cyber_chair() -> Image.Image:
    """cp-v1-in-surgical-cyber-chair (2x3 = 32x48): Articulated med-arm & teal surgical tray."""
    cv = Canvas(32, 48)
    # Floor pedestal base shadow & steel baseplate
    cv.fill_rect(7, 38, 16, 8, OUTLINE_DARK)
    cv.fill_rect(8, 39, 14, 6, R("steel", 2))
    cv.hline(9, 20, 39, R("steel", 4))
    # Reclined 3/4 surgical chair backrest + headrest (top plane visible)
    draw_box_3d(cv, 8, 6, 13, 8, 10, "coolwhite", top_idx=4, hi_idx=5, front_idx=3, sh_idx=1)
    # Teal sterile headrest pad
    cv.fill_rect(11, 8, 7, 4, R("teal", 3))
    cv.hline(11, 17, 8, R("teal", 5))
    # Reclined seat & leg rest extending south (strong 3/4 top cushion plane!)
    draw_box_3d(cv, 7, 18, 15, 13, 9, "teal", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0)
    # Chrome armrests left & right
    draw_box_3d(cv, 4, 17, 4, 10, 6, "steel", top_idx=5, hi_idx=6, front_idx=3, sh_idx=1, chamfer=False)
    draw_box_3d(cv, 21, 17, 4, 10, 6, "steel", top_idx=5, hi_idx=6, front_idx=3, sh_idx=1, chamfer=False)
    # Articulated robotic laser med-arm arcing from top-left
    draw_box_3d(cv, 2, 3, 6, 4, 7, "steel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=False)
    cv.hline(6, 13, 4, OUTLINE_DARK)
    cv.hline(6, 13, 5, R("steel", 5))
    cv.hline(6, 13, 6, R("steel", 2))
    cv.fill_rect(12, 5, 3, 4, R("steel", 4))
    cv.set(13, 9, R("red", 4))  # surgical laser emitter
    # Swing-out teal surgical instrument tray on right
    draw_box_3d(cv, 21, 26, 10, 6, 4, "coolwhite", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    cv.fill_rect(23, 28, 6, 3, R("teal", 2))
    cv.hline(24, 27, 29, R("steel", 6))  # scalpels
    return cv.im


def gen_cyberarm_display_case() -> Image.Image:
    """cp-v1-in-cyberarm-display-case (3x3 = 48x48): Illuminated glass cabinet with chrome arms/optics."""
    cv = Canvas(48, 48)
    # Top steel light-canopy (3/4 top plane y=2..14)
    draw_box_3d(cv, 3, 2, 42, 11, 5, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1)
    cv.hline(7, 40, 6, R("glass", 5))
    cv.hline(7, 40, 7, R("teal", 4))
    # Illuminated glass display chamber (y=17..35)
    cv.fill_rect(4, 17, 40, 19, OUTLINE_DARK)
    cv.fill_rect(5, 18, 38, 17, R("glass", 1))
    cv.hline(5, 42, 18, R("glass", 5))  # internal top LED wash
    cv.hline(6, 41, 26, R("glass", 4))  # middle glass shelf
    cv.vline(23, 18, 34, R("steel", 3))
    # Left bay: 2 gleaming chrome cyberarms on stands
    for ax in (9, 16):
        cv.vline(ax, 20, 25, R("steel", 6))
        cv.vline(ax + 1, 20, 25, R("steel", 3))
        cv.set(ax, 19, R("orange", 4))
        cv.hline(ax - 1, ax + 2, 25, R("steel", 4))
    # Right bay top: cyber-optics & neuralprocessors
    for ox in (27, 33, 38):
        cv.fill_rect(ox, 21, 3, 3, R("steel", 5))
        cv.set(ox + 1, 22, R("teal", 5) if ox != 33 else R("red", 4))
        cv.hline(ox, ox + 2, 25, R("steel", 2))
    # Bottom shelf: heavy chrome leg actuator + spine implant
    cv.hline(8, 19, 31, R("steel", 6))
    cv.hline(8, 19, 32, R("steel", 3))
    for sx in range(27, 40, 2):
        cv.vline(sx, 29, 32, R("steel", 5))
        cv.set(sx, 30, R("glass", 5))
    # Diagonal glass specular reflection streaks
    for i in range(6):
        cv.set(7 + i, 19 + i, R("glass", 6))
        cv.set(28 + i, 19 + i, R("glass", 6))
    # Lower storage cabinet plinth (y=35..46)
    draw_box_3d(cv, 3, 35, 42, 3, 9, "coolwhite", top_idx=4, hi_idx=5, front_idx=2, sh_idx=0)
    draw_panel_inset(cv, 6, 39, 16, 5, R("coolwhite", 1), R("coolwhite", 0), R("coolwhite", 3))
    draw_panel_inset(cv, 26, 39, 16, 5, R("coolwhite", 1), R("coolwhite", 0), R("coolwhite", 3))
    return cv.im


def gen_biomonitor_console() -> Image.Image:
    """cp-v1-in-biomonitor-console (2x2 = 32x32): Rolling med-vitals ECG & neural scan cart."""
    cv = Canvas(32, 32)
    # Monitor head with 3/4 top housing
    draw_box_3d(cv, 4, 2, 24, 6, 11, "coolwhite", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1)
    cv.fill_rect(6, 9, 20, 8, R("glass", 0))
    # ECG green/cyan waveform + heart icon
    ecg_y = [13, 13, 12, 15, 10, 14, 13, 13, 13, 11, 15, 12, 13, 13]
    for idx, ey in enumerate(ecg_y):
        cv.set(7 + idx, ey, R("teal", 5))
    cv.fill_rect(22, 10, 3, 2, R("pink", 4))
    cv.fill_rect(22, 14, 3, 2, R("yellow", 4))
    # Angled keyboard control deck (3/4 top plane) + lower cart body
    draw_box_3d(cv, 3, 18, 26, 6, 7, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1)
    for kx in range(6, 22, 3):
        cv.set(kx, 20, R("coolwhite", 5))
        cv.set(kx + 1, 21, R("teal", 4))
    cv.set(24, 20, R("red", 4))
    return cv.im


def gen_cryo_med_pod() -> Image.Image:
    """cp-v1-in-cryo-med-pod (2x3 = 32x48): Reclined cylindrical bio-stasis pod with cyan canopy."""
    cv = Canvas(32, 48)
    # Heavy 3/4 pod chassis
    draw_box_3d(cv, 4, 4, 24, 28, 13, "coolwhite", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1)
    # Glowing cyan curved stasis canopy window on top plane
    cv.fill_rect(7, 8, 18, 21, OUTLINE_DARK)
    cv.fill_rect(8, 9, 16, 19, R("teal", 2))
    cv.fill_rect(10, 11, 12, 15, R("teal", 3))
    cv.fill_rect(12, 13, 8, 6, R("glass", 5))  # head/chest silhouette glow
    # Specular canopy highlight ribs
    cv.vline(9, 10, 26, R("glass", 6))
    cv.hline(9, 22, 15, R("steel", 4))
    cv.hline(9, 22, 22, R("steel", 4))
    # Front control readout & cryo tubing
    draw_panel_inset(cv, 7, 35, 10, 6, R("glass", 1), OUTLINE_DARK, R("steel", 4))
    cv.hline(8, 15, 37, R("teal", 5))
    cv.hline(8, 13, 39, R("yellow", 4))
    cv.fill_rect(20, 35, 5, 6, R("steel", 2))
    cv.set(21, 37, R("green", 4))
    cv.set(23, 37, R("teal", 4))
    return cv.im


def gen_autodoc_sterilizer() -> Image.Image:
    """cp-v1-in-autodoc-sterilizer (2x2 = 32x32): UV-plasma autoclave unit."""
    cv = Canvas(32, 32)
    draw_box_3d(cv, 4, 3, 24, 9, 17, "coolwhite", top_idx=4, hi_idx=5, front_idx=3, sh_idx=1)
    # Top UV access lid seam & handle
    cv.stroke_rect(7, 5, 18, 5, R("coolwhite", 2))
    cv.hline(12, 19, 7, R("steel", 5))
    # Glowing violet/cyan UV plasma window on front
    cv.fill_rect(7, 15, 12, 8, OUTLINE_DARK)
    cv.fill_rect(8, 16, 10, 6, R("glass", 3))
    cv.hline(9, 16, 17, R("glass", 6))
    cv.hline(9, 16, 20, R("pink", 4))
    # Side keypad & gauge
    cv.fill_rect(21, 15, 4, 8, R("steel", 2))
    cv.set(22, 16, R("green", 4))
    cv.set(23, 18, R("yellow", 4))
    return cv.im


def gen_med_supply_rack() -> Image.Image:
    """cp-v1-in-med-supply-rack (3x3 = 48x48): Steel clinic shelving with medkits, bio-coolers & vials."""
    cv = Canvas(48, 48)
    draw_box_3d(cv, 3, 3, 42, 10, 32, "steel", top_idx=4, hi_idx=5, front_idx=1, sh_idx=0)
    # Top shelf surface boxes
    draw_box_3d(cv, 7, 4, 11, 5, 4, "coolwhite", top_idx=5, hi_idx=5, front_idx=3, sh_idx=1, chamfer=False)
    cv.hline(11, 13, 6, R("red", 3))
    draw_box_3d(cv, 22, 4, 10, 5, 4, "teal", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    # 3 open shelf bays on front
    for sy in (15, 25, 35):
        cv.fill_rect(5, sy, 38, 8, R("kuro", 1))
        cv.hline(5, 42, sy + 8, R("steel", 4))
    # Shelf 1: White/red trauma medkits + teal vials
    for mx in (7, 17):
        cv.fill_rect(mx, 17, 7, 6, R("white", 5))
        cv.hline(mx + 2, mx + 4, 20, R("red", 3))
        cv.vline(mx + 3, 19, 21, R("red", 3))
    for vx in (28, 32, 36, 39):
        draw_bottle(cv, vx, 22, "teal" if vx % 2 == 0 else "blue", 5)
    # Shelf 2: Cryo blood packs & amber chems
    for bx in (7, 14, 21):
        cv.fill_rect(bx, 27, 5, 6, R("red", 2))
        cv.hline(bx + 1, bx + 3, 28, R("red", 4))
    draw_box_3d(cv, 29, 27, 11, 2, 4, "glass", top_idx=5, hi_idx=6, front_idx=3, sh_idx=1, chamfer=False)
    # Shelf 3: Heavy sterile drum & crate
    draw_box_3d(cv, 7, 36, 14, 2, 5, "coolwhite", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    draw_box_3d(cv, 24, 36, 16, 2, 5, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    return cv.im


def gen_chrome_operating_cart() -> Image.Image:
    """cp-v1-in-chrome-operating-cart (2x2 = 32x32): Rolling stainless surgical tray cart."""
    cv = Canvas(32, 32)
    # Upper chrome tray (strong 3/4 top plane)
    draw_box_3d(cv, 4, 4, 24, 10, 4, "steel", top_idx=5, hi_idx=6, front_idx=3, sh_idx=1)
    cv.fill_rect(6, 6, 20, 6, R("teal", 1))  # sterile blue-green surgical cloth
    # Instruments & bio-jar on top
    cv.hline(8, 14, 8, R("white", 6))
    cv.hline(8, 13, 10, R("steel", 6))
    draw_bottle(cv, 18, 11, "red", 5)
    draw_bottle(cv, 22, 11, "teal", 4)
    # Corner legs & lower shelf + caster wheels
    cv.vline(6, 18, 28, R("steel", 4))
    cv.vline(25, 18, 28, R("steel", 4))
    draw_box_3d(cv, 6, 21, 20, 5, 3, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    cv.fill_rect(9, 22, 7, 3, R("white", 5))
    cv.fill_rect(5, 28, 3, 3, OUTLINE_DARK)
    cv.fill_rect(24, 28, 3, 3, OUTLINE_DARK)
    return cv.im


def gen_x_ray_lightboard_desk() -> Image.Image:
    """cp-v1-in-x-ray-lightboard-desk (3x2 = 48x32): Cyberware diagnostic lightboard & desk."""
    cv = Canvas(48, 32)
    # Upright illuminated X-ray cyber-skeleton lightbox at back
    draw_box_3d(cv, 5, 1, 38, 4, 11, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1)
    for lx in (8, 21, 33):
        cv.fill_rect(lx, 6, 9, 8, R("glass", 1))
        cv.hline(lx + 1, lx + 7, 7, R("glass", 5))
        # Ribcage / cyber-skull / arm bone scan lines
        cv.vline(lx + 4, 8, 12, R("glass", 6))
        cv.hline(lx + 2, lx + 6, 9, R("teal", 4))
        cv.hline(lx + 2, lx + 6, 11, R("teal", 4))
    # Wide 3/4 doctor desk surface in front
    draw_box_3d(cv, 3, 15, 42, 8, 8, "coolwhite", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1)
    # Tablet & cyber-calipers on desk top
    cv.fill_rect(9, 17, 9, 4, R("glass", 4))
    cv.hline(10, 16, 18, R("glass", 6))
    cv.fill_rect(26, 17, 10, 4, R("white", 5))
    cv.hline(28, 34, 19, R("steel", 3))
    return cv.im


# ===========================================================================
# Part 3B: Venue 2 — Neon Nightclub & Synth-Bar (10 Props)
# ===========================================================================


def gen_neon_synth_bar_counter() -> Image.Image:
    """cp-v1-in-neon-synth-bar-counter (4x2 = 64x32): Cyan/pink underglow bar top with bottles."""
    cv = Canvas(64, 32)
    # Sleek 3/4 bar counter top (y=4..15) + ribbed front (y=16..30)
    draw_box_3d(cv, 2, 5, 60, 10, 15, "kuro", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0)
    # Glowing cyan inner bar rail on top surface
    cv.stroke_rect(5, 7, 54, 6, R("glass", 5))
    cv.fill_rect(6, 8, 52, 4, R("kawara", 2))
    # Synth-cocktail glasses, shaker & neon bottles on counter top
    draw_bottle(cv, 10, 10, "pink", 6)
    draw_bottle(cv, 14, 10, "teal", 5)
    draw_bottle(cv, 46, 10, "yellow", 5)
    draw_bottle(cv, 50, 10, "blue", 6)
    # Glowing cocktail glasses + tap tower
    cv.fill_rect(28, 3, 8, 7, R("steel", 4))
    cv.hline(29, 34, 4, R("glass", 6))
    for gx in (21, 39):
        cv.fill_rect(gx, 9, 3, 3, R("pink", 4) if gx == 21 else R("teal", 4))
    # Pink & cyan neon underglow strips across front elevation
    cv.hline(4, 59, 17, R("pink", 5))
    cv.hline(4, 59, 18, R("pink", 3))
    for rx in range(6, 58, 4):
        cv.vline(rx, 20, 27, R("navy", 2))
    cv.hline(4, 59, 28, R("glass", 5))
    return cv.im


def gen_holo_liquor_backbar() -> Image.Image:
    """cp-v1-in-holo-liquor-backbar (4x3 = 64x48): Illuminated multi-tier synth-liquor backbar."""
    cv = Canvas(64, 48)
    draw_box_3d(cv, 2, 2, 60, 10, 34, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    # Neon crown sign panel on top front
    cv.hline(6, 57, 6, R("pink", 5))
    cv.hline(10, 53, 8, R("glass", 5))
    # 3 backlit neon bottle shelves (magenta, cyan, amber)
    shelf_Spec = [(14, "pink"), (23, "teal"), (32, "blue")]
    ramps_cycle = ("pink", "teal", "yellow", "blue", "green", "orange")
    for idx, (sy, glow_r) in enumerate(shelf_Spec):
        cv.fill_rect(5, sy, 54, 7, R(glow_r, 0))
        cv.hline(5, 58, sy + 6, R(glow_r, 4))
        cv.hline(5, 58, sy + 7, R("glass", 5))
        for bi, bx in enumerate(range(7, 55, 5)):
            draw_bottle(cv, bx, sy + 5, ramps_cycle[(bi + idx * 2) % len(ramps_cycle)], 5)
    # Center hologram diamond emblem
    cv.stroke_rect(27, 15, 10, 10, R("pink", 5))
    cv.fill_rect(29, 17, 6, 6, R("glass", 5))
    # Lower bar cabinet doors
    for dx in (6, 23, 40):
        draw_panel_inset(cv, dx, 40, 15, 5, R("kuro", 2), OUTLINE_DARK, R("kuro", 4))
    return cv.im


def gen_dj_turntable_booth() -> Image.Image:
    """cp-v1-in-dj-turntable-booth (4x2 = 64x32): Twin holo-platters, mixer & equalizer front."""
    cv = Canvas(64, 32)
    draw_box_3d(cv, 2, 4, 60, 12, 14, "kuro", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0)
    # Left & Right glowing holo-turntable platters on 3/4 deck
    for px0 in (7, 43):
        cv.fill_rect(px0, 6, 14, 8, OUTLINE_DARK)
        cv.stroke_rect(px0 + 1, 7, 12, 6, R("glass", 5))
        cv.fill_rect(px0 + 4, 9, 6, 2, R("pink", 4))
    # Center mixer faders + angled laptop holo-visor
    cv.fill_rect(24, 6, 16, 8, R("steel", 1))
    for fx in range(26, 39, 3):
        cv.vline(fx, 7, 12, R("steel", 4))
        cv.set(fx, 8 + (fx % 3), R("teal", 5))
    draw_box_3d(cv, 26, 1, 12, 3, 4, "glass", top_idx=5, hi_idx=6, front_idx=3, sh_idx=1, chamfer=False)
    # Front LED spectrum analyzer bars!
    bar_hs = [4, 7, 9, 6, 10, 8, 5, 9, 10, 7, 4, 8, 9, 6, 3]
    for i, bh in enumerate(bar_hs):
        bx = 6 + i * 3 + (i // 3)
        if bx + 1 >= 59:
            break
        for dy in range(bh):
            py = 28 - dy
            col = R("pink", 5) if dy >= 7 else (R("teal", 4) if dy >= 4 else R("blue", 3))
            cv.set(bx, py, col)
            cv.set(bx + 1, py, col)
    return cv.im


def gen_vip_curved_booth() -> Image.Image:
    """cp-v1-in-vip-curved-booth (3x2 = 48x32): Magenta/plum leather U-sofa."""
    cv = Canvas(48, 32)
    # Curved wrap-around backrest (top + left + right arms)
    draw_box_3d(cv, 3, 3, 42, 7, 8, "pink", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    # Plush tufted seat deck
    draw_box_3d(cv, 8, 11, 32, 10, 7, "maple", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    # Left & right wrap-around bolster wings coming forward
    draw_box_3d(cv, 3, 10, 7, 13, 7, "pink", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0, chamfer=False)
    draw_box_3d(cv, 38, 10, 7, 13, 7, "pink", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0, chamfer=False)
    # Tufting seams & neon base kickstrip
    for tx in (16, 24, 32):
        cv.vline(tx, 5, 19, R("maple", 1))
    cv.hline(5, 42, 29, R("pink", 5))
    cv.hline(4, 43, 30, OUTLINE_DARK)
    return cv.im


def gen_neon_cocktail_table() -> Image.Image:
    """cp-v1-in-neon-cocktail-table (2x2 = 32x32): Glowing cyan-rimmed club lounge table."""
    cv = Canvas(32, 32)
    # Base disc
    cv.fill_rect(10, 25, 12, 5, OUTLINE_DARK)
    cv.fill_rect(11, 26, 10, 3, R("steel", 3))
    cv.hline(12, 19, 27, R("pink", 4))
    # Pedestal column
    cv.fill_rect(14, 17, 4, 9, R("steel", 2))
    cv.vline(15, 17, 25, R("steel", 5))
    # Rounded 3/4 glowing tabletop (y=5..17)
    draw_box_3d(cv, 4, 5, 24, 10, 3, "kuro", top_idx=2, hi_idx=4, front_idx=1, sh_idx=0)
    cv.stroke_rect(6, 7, 20, 6, R("glass", 5))
    # Two neon drinks on top
    cv.fill_rect(10, 8, 3, 3, R("pink", 5))
    cv.fill_rect(19, 9, 3, 3, R("teal", 5))
    return cv.im


def gen_club_speaker_stack() -> Image.Image:
    """cp-v1-in-club-speaker-stack (2x3 = 32x48): Massive bass subwoofer & tweeter array."""
    cv = Canvas(32, 48)
    # Upper angled horn cabinet
    draw_box_3d(cv, 5, 3, 22, 8, 12, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    cv.stroke_rect(8, 12, 16, 7, R("pink", 4))
    cv.fill_rect(10, 14, 12, 3, R("kuro", 0))
    # Lower dual subwoofer cabinet
    draw_box_3d(cv, 3, 22, 26, 4, 20, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    for wy in (27, 36):
        cv.stroke_rect(8, wy, 16, 7, R("steel", 3))
        cv.stroke_rect(10, wy + 1, 12, 5, R("teal", 4))
        cv.fill_rect(13, wy + 2, 6, 3, R("steel", 5))
    return cv.im


def gen_holo_dancer_pedestal() -> Image.Image:
    """cp-v1-in-holo-dancer-pedestal (2x2 = 32x32): Octagonal holo-emitter stage pad."""
    cv = Canvas(32, 32)
    draw_box_3d(cv, 3, 12, 26, 11, 7, "kuro", top_idx=2, hi_idx=4, front_idx=1, sh_idx=0)
    # Concentric glowing holo emitter rings on top surface
    cv.stroke_rect(6, 14, 20, 7, R("pink", 4))
    cv.stroke_rect(9, 15, 14, 5, R("glass", 5))
    cv.fill_rect(12, 16, 8, 3, R("white", 6))
    # Upward translucent-look binary-alpha holo light rays (alternating crisp pixel beams, av=0!)
    for lx in (10, 13, 16, 19, 21):
        for ly in range(3, 15, 2):
            cv.set(lx, ly, R("glass", 6) if lx in (13, 19) else R("pink", 5))
    cv.hline(5, 26, 26, R("pink", 5))
    return cv.im


def gen_arcade_cabinet_pair() -> Image.Image:
    """cp-v1-in-arcade-cabinet-pair (2x3 = 32x48): Twin retro-cyber neon arcade machines."""
    cv = Canvas(32, 48)
    for idx, (ax, accent) in enumerate(((2, "pink"), (16, "teal"))):
        # Top marquee + 3/4 cabinet roof
        draw_box_3d(cv, ax, 4, 14, 7, 5, "kuro", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0, chamfer=False)
        cv.fill_rect(ax + 2, 12, 10, 3, R(accent, 4))
        cv.hline(ax + 3, ax + 10, 13, R("white", 6))
        # CRT screen bay
        cv.fill_rect(ax, 16, 14, 10, OUTLINE_DARK)
        cv.fill_rect(ax + 2, 17, 10, 8, R("navy", 1))
        cv.fill_rect(ax + 4, 19, 6, 4, R(accent, 5))
        cv.set(ax + 5, 20, R("yellow", 5))
        # Protruding 3/4 joystick deck + coin door base
        draw_box_3d(cv, ax, 26, 14, 6, 14, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0, chamfer=False)
        cv.set(ax + 4, 28, R("red", 4))
        cv.set(ax + 8, 28, R("yellow", 4))
        cv.set(ax + 10, 29, R("teal", 4))
        # Glowing coin slots
        cv.fill_rect(ax + 4, 36, 6, 6, R("steel", 1))
        cv.set(ax + 5, 38, R("orange", 4))
        cv.set(ax + 8, 38, R("orange", 4))
    return cv.im


def gen_dancefloor_neon_rug() -> Image.Image:
    """cp-v1-in-dancefloor-neon-rug (4x3 = 64x48, ground): Illuminated equalizer dancefloor grid."""
    cv = Canvas(64, 48)
    cv.fill_rect(0, 0, 64, 48, OUTLINE_DARK)
    cv.stroke_rect(1, 1, 62, 46, R("steel", 3))
    cols = [
        ("pink", 4), ("teal", 3), ("blue", 3), ("pink", 3),
        ("teal", 4), ("yellow", 3), ("pink", 4), ("blue", 4),
        ("blue", 3), ("pink", 3), ("teal", 4), ("pink", 4),
    ]
    idx = 0
    for gy in range(3):
        for gx in range(4):
            rx, ry = 3 + gx * 15, 3 + gy * 15
            ramp, lv = cols[idx % len(cols)]
            idx += 1
            cv.fill_rect(rx, ry, 13, 13, R("kuro", 1))
            cv.stroke_rect(rx + 1, ry + 1, 11, 11, R(ramp, lv))
            cv.fill_rect(rx + 3, ry + 3, 7, 7, R(ramp, max(1, lv - 2)))
            cv.fill_rect(rx + 5, ry + 5, 3, 3, R(ramp, min(5, lv + 1)))
    return cv.im


def gen_bouncer_velvet_barrier() -> Image.Image:
    """cp-v1-in-bouncer-velvet-barrier (3x1 = 48x16): Chrome VIP stanchions & neon crimson rope."""
    cv = Canvas(48, 16)
    posts = (4, 22, 40)
    # Glowing crimson-pink barrier ropes with sag between posts
    for p0, p1 in ((4, 22), (22, 40)):
        for x in range(p0 + 3, p1 + 1):
            mid_d = abs(x - (p0 + p1) // 2)
            sag = 2 if mid_d <= 3 else (1 if mid_d <= 6 else 0)
            ry = 6 + sag
            cv.set(x, ry, R("pink", 5))
            cv.set(x, ry + 1, R("red", 3))
            cv.set(x, ry + 2, OUTLINE_DARK)
    # 3 Chrome stanchion posts with 3/4 round base discs
    for px0 in posts:
        cv.fill_rect(px0 - 1, 11, 6, 4, OUTLINE_DARK)
        cv.fill_rect(px0, 12, 4, 2, R("steel", 4))
        cv.fill_rect(px0 + 1, 2, 2, 10, R("steel", 5))
        cv.fill_rect(px0, 1, 4, 2, R("yellow", 4))
    return cv.im


# ===========================================================================
# Part 3C: Venue 3 — Netrunner Hacker Bunker (8 Props)
# ===========================================================================


def gen_netrunner_ice_bath() -> Image.Image:
    """cp-v1-in-netrunner-ice-bath (2x3 = 32x48): Industrial cooling tub with ice & cable harness."""
    cv = Canvas(32, 48)
    # Heavy metallic tub with wide 3/4 water/ice top opening
    draw_box_3d(cv, 3, 4, 26, 28, 13, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=0)
    # Chilled cyan ice-water interior
    cv.fill_rect(6, 7, 20, 22, OUTLINE_DARK)
    cv.fill_rect(7, 8, 18, 20, R("glass", 3))
    cv.hline(7, 24, 8, R("glass", 1))  # inner north tub rim shadow
    # Floating ice cubes & neural headrest harness
    cv.fill_rect(10, 6, 12, 4, R("kuro", 2))
    for ix, iy in ((9, 13), (17, 12), (12, 19), (19, 21), (9, 23)):
        cv.fill_rect(ix, iy, 3, 2, R("white", 6))
        cv.hline(ix, ix + 2, iy + 2, R("glass", 5))
    # Heavy black/yellow/teal neural cables draping over south & right rim
    for cy in range(10, 42):
        cv.set(27, cy, R("yellow", 3) if cy % 3 == 0 else R("kuro", 1))
        cv.set(28, cy, R("teal", 3))
    # Front chiller gauge & drain valve
    draw_panel_inset(cv, 7, 35, 11, 6, R("kuro", 1), OUTLINE_DARK, R("steel", 4))
    cv.hline(8, 16, 37, R("teal", 5))
    cv.fill_rect(21, 36, 4, 4, R("red", 3))
    return cv.im


def gen_triple_monitor_rig() -> Image.Image:
    """cp-v1-in-triple-monitor-rig (3x2 = 48x32): Curved glowing cyan/amber screens & cyberdeck."""
    cv = Canvas(48, 32)
    # 3/4 desk surface first (y=14..30)
    draw_box_3d(cv, 2, 14, 44, 9, 8, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    # 3 Curved widescreen monitors across upper half
    specs = [(3, 3, 13, "teal"), (17, 2, 14, "glass"), (32, 3, 13, "orange")]
    for mx, my, mw, mramp in specs:
        draw_box_3d(cv, mx, my, mw, 3, 10, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0, chamfer=False)
        cv.fill_rect(mx + 1, my + 4, mw - 2, 7, R(mramp, 1))
        cv.hline(mx + 2, mx + mw - 3, my + 5, R(mramp, 5))
        cv.hline(mx + 2, mx + mw - 4, my + 7, R(mramp, 4))
        cv.hline(mx + 2, mx + mw - 5, my + 9, R("white", 5))
    # Glowing custom red/cyan cyberdeck & mechanical keyboard on desk top
    cv.fill_rect(16, 17, 14, 4, R("steel", 2))
    cv.hline(17, 28, 18, R("teal", 5))
    cv.fill_rect(6, 17, 7, 4, R("red", 3))
    cv.hline(7, 11, 18, R("yellow", 5))
    cv.fill_rect(35, 18, 6, 3, R("kuro", 1))
    cv.set(37, 19, R("pink", 4))
    return cv.im


def gen_netrunner_recliner() -> Image.Image:
    """cp-v1-in-netrunner-recliner (2x2 = 32x32): Neural-jack hacker chair with head halo."""
    cv = Canvas(32, 32)
    # 5-star caster base
    cv.fill_rect(7, 26, 18, 4, OUTLINE_DARK)
    cv.hline(9, 22, 27, R("steel", 3))
    # Neural crown halo & high backrest
    draw_box_3d(cv, 7, 3, 18, 6, 9, "kuro", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0)
    cv.hline(10, 21, 5, R("teal", 5))
    # Cushioned seat & side cyber-armrests (3/4 top plane)
    draw_box_3d(cv, 6, 15, 20, 8, 5, "navy", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0)
    draw_box_3d(cv, 4, 14, 4, 8, 4, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    draw_box_3d(cv, 24, 14, 4, 8, 4, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    cv.set(25, 16, R("orange", 4))
    return cv.im


def gen_blade_server_rack() -> Image.Image:
    """cp-v1-in-blade-server-rack (2x3 = 32x48): High-density netrunner server tower."""
    cv = Canvas(32, 48)
    draw_box_3d(cv, 3, 3, 26, 10, 32, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    # Top exhaust fan grille on 3/4 roof
    cv.stroke_rect(8, 5, 16, 6, R("steel", 2))
    cv.fill_rect(10, 6, 12, 4, R("kuro", 0))
    # 6 Horizontal blade server sleds with blinking teal/amber LEDs
    for idx, sy in enumerate(range(15, 42, 4)):
        cv.fill_rect(6, sy, 20, 3, R("steel", 1))
        cv.hline(6, 25, sy, R("steel", 3))
        cv.set(8, sy + 1, R("teal", 5))
        cv.set(10, sy + 1, R("green", 4) if idx % 2 == 0 else R("orange", 4))
        cv.set(12, sy + 1, R("teal", 4))
        cv.hline(16, 23, sy + 1, R("kuro", 0))
    return cv.im


def gen_cooling_cryo_tower() -> Image.Image:
    """cp-v1-in-cooling-cryo-tower (2x3 = 32x48): Liquid-nitrogen server cooling cylinder."""
    cv = Canvas(32, 48)
    # Topmanifold cap (3/4 octagonal top)
    draw_box_3d(cv, 5, 3, 22, 9, 6, "steel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1)
    cv.stroke_rect(10, 5, 12, 5, R("teal", 4))
    # Glowing vertical coolant glass core flanked by steel struts
    cv.fill_rect(6, 18, 20, 17, OUTLINE_DARK)
    cv.fill_rect(7, 19, 4, 15, R("steel", 3))
    cv.fill_rect(21, 19, 4, 15, R("steel", 2))
    cv.fill_rect(11, 19, 10, 15, R("teal", 2))
    cv.fill_rect(13, 19, 5, 15, R("teal", 4))
    cv.vline(14, 20, 33, R("glass", 6))  # bubbles & specular
    cv.set(16, 23, R("white", 6))
    cv.set(15, 29, R("white", 6))
    # Heavy lower pump base
    draw_box_3d(cv, 4, 35, 24, 3, 8, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=0)
    cv.hline(9, 22, 40, R("yellow", 3))
    return cv.im


def gen_tangled_cable_junction() -> Image.Image:
    """cp-v1-in-tangled-cable-junction (2x2 = 32x32, ground): Floor power splitter & cable snakes."""
    cv = Canvas(32, 32)
    # Multi-color thick cable bundles snaking from N/S/E/W into central junction box
    for x in range(2, 30):
        cv.fill_rect(x, 14 + (x % 2), 2, 3, OUTLINE_DARK)
        cv.set(x, 15 + (x % 2), R("yellow", 3) if x < 16 else R("teal", 4))
    for y in range(2, 30):
        cv.fill_rect(14 + (y % 2), y, 4, 2, OUTLINE_DARK)
        cv.set(15 + (y % 2), y, R("orange", 3) if y < 16 else R("blue", 4))
    # Diagonal auxiliary black/pink fiber loop
    for i in range(6, 25):
        cv.fill_rect(i, 30 - i, 3, 2, OUTLINE_DARK)
        cv.set(i + 1, 30 - i, R("pink", 4))
    # Central armored floor junction box
    draw_box_3d(cv, 9, 9, 14, 8, 5, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    cv.set(12, 12, R("green", 4))
    cv.set(15, 12, R("teal", 5))
    cv.set(18, 12, R("yellow", 4))
    return cv.im


def gen_emp_weapon_locker() -> Image.Image:
    """cp-v1-in-emp-weapon-locker (2x3 = 32x48): Armored tactical cage locker with smart-rifles."""
    cv = Canvas(32, 48)
    draw_box_3d(cv, 3, 3, 26, 9, 33, "ibushi", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0)
    # Recessed weapon bay behind amber/steel security bars
    cv.fill_rect(6, 14, 20, 22, R("kuro", 0))
    # Vertical smart-rifles & orange EMP canisters inside
    for rx in (9, 14, 19):
        cv.vline(rx, 17, 34, R("steel", 4))
        cv.vline(rx + 1, 20, 34, R("kuro", 3))
        cv.set(rx, 19, R("teal", 4))
    cv.fill_rect(22, 27, 3, 7, R("orange", 3))
    # Mesh cage horizontal bars + biometric keypad
    for by in (19, 25, 31):
        cv.hline(6, 25, by, R("ibushi", 3))
    cv.fill_rect(23, 21, 3, 4, R("steel", 3))
    cv.set(24, 22, R("red", 4))
    # Bottom ammo drawer
    draw_panel_inset(cv, 6, 38, 20, 5, R("ibushi", 2), OUTLINE_DARK, R("ibushi", 4))
    cv.hline(10, 21, 40, R("yellow", 3))
    return cv.im


def gen_pizza_energy_crate_table() -> Image.Image:
    """cp-v1-in-pizza-energy-crate-table (2x2 = 32x32): Makeshift polymer crate table with pizza & cans."""
    cv = Canvas(32, 32)
    # Ribbed industrial polymer crate body
    draw_box_3d(cv, 4, 6, 24, 11, 12, "orange", top_idx=2, hi_idx=3, front_idx=1, sh_idx=0)
    cv.fill_rect(6, 8, 20, 8, R("kuro", 2))  # dark crate lid top
    # Open cardboard synth-pizza box on left
    cv.fill_rect(7, 8, 9, 6, R("cream", 4))
    cv.fill_rect(8, 9, 7, 4, R("orange", 4))
    cv.set(10, 10, R("red", 3))
    cv.set(13, 11, R("red", 3))
    # Neon cyan & lime energy cans on right
    draw_bottle(cv, 19, 13, "teal", 4)
    draw_bottle(cv, 22, 14, "green", 4)
    # Crate vertical ribs
    for rx in range(8, 25, 4):
        cv.vline(rx, 19, 26, R("orange", 0))
    return cv.im


# ===========================================================================
# Part 3D: Venue 4 — Megacorp Executive Lobby & Lab (6 Props)
# ===========================================================================


def gen_corp_reception_desk() -> Image.Image:
    """cp-v1-in-corp-reception-desk (4x2 = 64x32): Sleek dark stone & gold/cyan trim."""
    cv = Canvas(64, 32)
    # Sweeping monolithic obsidian reception desk
    draw_box_3d(cv, 2, 4, 60, 11, 15, "kuro", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0)
    # Polished white marble inlay on top plane + twin receptionist holo-screens
    cv.fill_rect(8, 6, 48, 7, R("white", 4))
    cv.hline(8, 55, 6, R("white", 6))
    for sx in (15, 39):
        cv.fill_rect(sx, 2, 10, 6, OUTLINE_DARK)
        cv.fill_rect(sx + 1, 3, 8, 4, R("glass", 4))
        cv.hline(sx + 2, sx + 7, 4, R("glass", 6))
    # Brushed gold corporate trim & glowing cyan emblem on front facade
    cv.hline(4, 59, 16, R("yellow", 4))
    cv.hline(4, 59, 27, R("yellow", 3))
    cv.stroke_rect(26, 18, 12, 8, R("yellow", 4))
    cv.fill_rect(29, 20, 6, 4, R("glass", 5))
    return cv.im


def gen_security_laser_gate() -> Image.Image:
    """cp-v1-in-security-laser-gate (3x2 = 48x32): Twin armored checkpoint pylons + red laser beams."""
    cv = Canvas(48, 32)
    # Horizontal red security laser beams spanning between pylons (y=11, 16, 21)
    for ly in (11, 16, 21):
        cv.hline(12, 35, ly, R("red", 5))
        cv.hline(12, 35, ly + 1, R("red", 2))
    # Floor threshold warning strip
    cv.fill_rect(11, 26, 26, 4, OUTLINE_DARK)
    for x in range(12, 36):
        cv.set(x, 27, R("yellow", 3) if x % 4 < 2 else R("kuro", 2))
        cv.set(x, 28, R("kuro", 2))
    # Left & Right 3/4 checkpoint scanner pylons
    for px0 in (3, 35):
        draw_box_3d(cv, px0, 3, 10, 7, 20, "kuro", top_idx=4, hi_idx=5, front_idx=2, sh_idx=0, chamfer=False)
        cv.fill_rect(px0 + 3, 5, 4, 3, R("teal", 4))
        for ly in (11, 16, 21):
            cv.set(px0 + (8 if px0 == 3 else 1), ly, R("white", 6))
        cv.hline(px0 + 2, px0 + 7, 26, R("yellow", 4))
    return cv.im


def gen_holo_city_projection_table() -> Image.Image:
    """cp-v1-in-holo-city-projection-table (3x3 = 48x48): Architectural holo-skyline strategy table."""
    cv = Canvas(48, 48)
    # Wide octagonal obsidian & gold strategy table base + top plane
    draw_box_3d(cv, 3, 14, 42, 18, 13, "kuro", top_idx=2, hi_idx=4, front_idx=1, sh_idx=0)
    cv.stroke_rect(6, 16, 36, 14, R("yellow", 3))
    cv.fill_rect(8, 18, 32, 10, R("glass", 1))
    # Glowing cyan grid lines on projector surface
    for gx in range(11, 39, 5):
        cv.vline(gx, 18, 27, R("teal", 2))
    for gy in (20, 23, 26):
        cv.hline(8, 39, gy, R("teal", 2))
    # Rising 3D cyan/ice-blue holographic skyscrapers projecting upward!
    towers = [
        (11, 10, 5, 13, "teal"),
        (17, 5, 6, 19, "glass"),
        (24, 3, 7, 21, "glass"),
        (32, 8, 5, 16, "teal"),
    ]
    for tx, ty, tw, th, tr in towers:
        cv.fill_rect(tx, ty, tw, th, R(tr, 3))
        cv.hline(tx, tx + tw - 1, ty, R("white", 6))
        cv.vline(tx, ty, ty + th - 1, R(tr, 5))
        cv.vline(tx + tw - 1, ty, ty + th - 1, R(tr, 2))
    # Front status strip
    cv.hline(10, 37, 36, R("glass", 5))
    cv.hline(14, 33, 41, R("yellow", 4))
    return cv.im


def gen_exec_leather_desk() -> Image.Image:
    """cp-v1-in-exec-leather-desk (3x2 = 48x32): Dark walnut, black leather & gold executive desk."""
    cv = Canvas(48, 32)
    draw_box_3d(cv, 3, 5, 42, 12, 12, "darkwood", top_idx=4, hi_idx=5, front_idx=2, sh_idx=0)
    # Black leather writing blotter + brass trim
    cv.stroke_rect(12, 8, 24, 7, R("yellow", 3))
    cv.fill_rect(13, 9, 22, 5, R("kuro", 2))
    # Sleek gold desk lamp & crystal decanter + holo-slate
    cv.fill_rect(7, 4, 4, 6, R("yellow", 4))
    cv.hline(6, 11, 4, R("yellow", 5))
    draw_bottle(cv, 38, 12, "orange", 5)
    cv.fill_rect(18, 10, 8, 3, R("glass", 5))
    # Front modesty panel with gold inlay
    cv.stroke_rect(9, 19, 30, 7, R("yellow", 3))
    return cv.im


def gen_prototype_cyber_stasis_vat() -> Image.Image:
    """cp-v1-in-prototype-cyber-stasis-vat (2x3 = 32x48): Megacorp bio-cybernetic specimen tank."""
    cv = Canvas(32, 48)
    # Top cap with brass clamps
    draw_box_3d(cv, 4, 2, 24, 8, 5, "kuro", top_idx=3, hi_idx=5, front_idx=2, sh_idx=0)
    cv.hline(8, 23, 5, R("yellow", 4))
    # Glowing emerald-teal bioluminescent specimen chamber
    cv.fill_rect(5, 15, 22, 20, OUTLINE_DARK)
    cv.fill_rect(6, 16, 20, 18, R("teal", 1))
    cv.fill_rect(8, 16, 16, 18, R("green", 2))
    cv.fill_rect(10, 16, 11, 18, R("teal", 3))
    # Suspended chrome cyber-spine / endoskeleton core inside tank
    cv.fill_rect(13, 19, 6, 5, R("steel", 5))
    cv.set(14, 21, R("red", 5))
    cv.set(17, 21, R("red", 5))
    for sy in range(24, 31, 2):
        cv.hline(14, 17, sy, R("steel", 4))
    cv.vline(8, 17, 33, R("glass", 6))
    # Heavy lab pedestal base
    draw_box_3d(cv, 3, 35, 26, 3, 8, "kuro", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    cv.hline(8, 23, 40, R("teal", 5))
    return cv.im


def gen_smart_glass_partition() -> Image.Image:
    """cp-v1-in-smart-glass-partition (3x2 = 48x32): Frosted electrochromic corp divider screen."""
    cv = Canvas(48, 32)
    # Brushed steel top & bottom rails + side frames
    draw_box_3d(cv, 2, 3, 44, 4, 21, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=0, chamfer=False)
    # 3 Electrochromic frosted cyan glass panes
    for gx in (5, 18, 31):
        cv.fill_rect(gx, 8, 12, 14, R("glass", 3))
        cv.hline(gx, gx + 11, 8, R("glass", 6))
        # Frosted privacy band across middle
        cv.fill_rect(gx, 13, 12, 4, R("glass", 5))
        cv.hline(gx + 1, gx + 10, 14, R("white", 6))
        for d in range(5):
            cv.set(gx + 2 + d, 9 + d, R("white", 5))
    # Support feet extending front/back
    for fx in (4, 22, 40):
        cv.fill_rect(fx, 27, 4, 4, OUTLINE_DARK)
        cv.fill_rect(fx + 1, 27, 2, 3, R("steel", 4))
    return cv.im


# ===========================================================================
# Part 3E: Venue 5 — Kowloon Capsule Hab & Noodle Shop (6 Props)
# ===========================================================================


def gen_capsule_sleep_pod_stack() -> Image.Image:
    """cp-v1-in-capsule-sleep-pod-stack (3x3 = 48x48): Stacked Kowloon coffin-hotel sleep pods."""
    cv = Canvas(48, 48)
    draw_box_3d(cv, 2, 2, 44, 10, 34, "concrete", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0)
    # Rooftop ventilation unit & conduits on 3/4 top
    draw_box_3d(cv, 7, 3, 14, 5, 3, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    cv.hline(23, 40, 6, R("orange", 3))
    # Upper & Lower Capsule Bunks (warm amber top pod, cool cyan bottom pod)
    for idx, (py, glow) in enumerate(((14, "orange"), (29, "teal"))):
        cv.fill_rect(6, py, 30, 12, OUTLINE_DARK)
        cv.stroke_rect(7, py + 1, 28, 10, R("steel", 3))
        cv.fill_rect(8, py + 2, 26, 8, R(glow, 1))
        # Mattress, pillow & warm interior reading strip
        cv.hline(9, 32, py + 3, R(glow, 4))
        cv.fill_rect(9, py + 7, 24, 3, R("coolwhite", 2))
        cv.fill_rect(10, py + 5, 6, 3, R("white", 5))
        # Pod number plaque & keypad on right column
        cv.fill_rect(38, py + 2, 5, 8, R("kuro", 1))
        cv.set(40, py + 4, R("green", 4) if idx == 0 else R("red", 4))
        cv.hline(39, 41, py + 7, R("yellow", 4))
    # Vertical steel access ladder between bunks
    cv.vline(35, 14, 44, R("steel", 5))
    cv.vline(38, 14, 44, R("steel", 4))
    for ry in range(17, 43, 4):
        cv.hline(35, 38, ry, R("steel", 5))
    return cv.im


def gen_alley_ramen_counter() -> Image.Image:
    """cp-v1-in-alley-ramen-counter (4x2 = 64x32): Warm wood noodle counter, bowls & noren valance."""
    cv = Canvas(64, 32)
    # Warm cedar/wood 3/4 counter + tiled lower front
    draw_box_3d(cv, 2, 6, 60, 10, 14, "cedar", top_idx=4, hi_idx=5, front_idx=2, sh_idx=0)
    # Red paper lantern on left corner + condiment tray & steaming ramen bowls on top!
    cv.fill_rect(5, 2, 6, 7, R("red", 3))
    cv.fill_rect(6, 3, 4, 5, R("orange", 4))
    cv.hline(5, 10, 2, OUTLINE_DARK)
    cv.hline(5, 10, 8, OUTLINE_DARK)
    for bx in (18, 34, 48):
        cv.fill_rect(bx, 9, 6, 4, R("red", 3))
        cv.hline(bx + 1, bx + 4, 9, R("cream", 5))  # noodles & broth
        cv.set(bx + 2, 10, R("pink", 4))  # narutomaki
    # Disposable chopstick holder & soy sauce cruet
    cv.fill_rect(27, 8, 4, 5, R("wood", 2))
    cv.hline(28, 29, 7, R("cream", 5))
    draw_bottle(cv, 43, 12, "red", 4)
    # Front Kowloon tile apron & warm under-counter strip
    cv.hline(4, 59, 17, R("orange", 4))
    for x in range(4, 60):
        for y in range(19, 28):
            cv.set(x, y, R("midori", 2) if (x % 4 == 0 or y % 3 == 0) else R("midori", 3))
    return cv.im


def gen_noodle_broth_boiler() -> Image.Image:
    """cp-v1-in-noodle-broth-boiler (2x2 = 32x32): Stainless gas noodle cooker with strainer baskets."""
    cv = Canvas(32, 32)
    draw_box_3d(cv, 4, 5, 24, 11, 13, "steel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1)
    # Two simmering broth wells on 3/4 top surface
    for wx in (7, 17):
        cv.stroke_rect(wx, 7, 8, 6, OUTLINE_DARK)
        cv.fill_rect(wx + 1, 8, 6, 4, R("straw", 4))
        cv.set(wx + 3, 9, R("white", 6))
        # Wooden noodle basket handle sticking south-east
        cv.hline(wx + 3, wx + 4, 5, R("cedar", 4))
    # Gas burner knobs & blue pilot flame window on front
    for kx in (8, 13, 18, 23):
        cv.fill_rect(kx, 19, 2, 2, R("red", 3))
    cv.fill_rect(8, 23, 16, 3, R("kuro", 0))
    for fx in range(10, 23, 3):
        cv.set(fx, 24, R("glass", 5))
    return cv.im


def gen_plastic_stool_table() -> Image.Image:
    """cp-v1-in-plastic-stool-table (2x2 = 32x32): Folding alley steel table + red/blue plastic stools."""
    cv = Canvas(32, 32)
    # Left red & right blue stackable plastic stools tucked beside table
    draw_box_3d(cv, 1, 14, 7, 5, 8, "red", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0, chamfer=False)
    draw_box_3d(cv, 24, 14, 7, 5, 8, "blue", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0, chamfer=False)
    # Center folding stainless street table
    draw_box_3d(cv, 7, 6, 18, 10, 4, "steel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1)
    cv.vline(9, 20, 28, R("steel", 3))
    cv.vline(22, 20, 28, R("steel", 3))
    # Chili jar & tissue box on table
    cv.fill_rect(11, 9, 4, 3, R("pink", 4))
    cv.set(12, 9, R("white", 6))
    draw_bottle(cv, 18, 12, "red", 4)
    return cv.im


def gen_rusted_locker_pair() -> Image.Image:
    """cp-v1-in-rusted-locker-pair (2x3 = 32x48): Weathered Kowloon hab twin metal lockers."""
    cv = Canvas(32, 48)
    draw_box_3d(cv, 3, 3, 26, 9, 34, "flagstone", top_idx=3, hi_idx=4, front_idx=2, sh_idx=0)
    # Cardboard box & decal on top
    draw_box_3d(cv, 6, 2, 10, 4, 4, "earth", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0, chamfer=False)
    # Twin vertical locker doors
    for lx in (5, 16):
        draw_panel_inset(cv, lx, 14, 11, 30, R("midori", 2), OUTLINE_DARK, R("midori", 4))
        # Louver vents
        for vy in (17, 19, 21):
            cv.hline(lx + 2, lx + 8, vy, R("midori", 0))
        # Handle + rust streaks + neon sticker
        cv.vline(lx + 8, 27, 30, R("steel", 5))
        cv.fill_rect(lx + 2, 38, 5, 4, R("brick", 3))
        if lx == 5:
            cv.fill_rect(lx + 3, 25, 4, 3, R("pink", 4))
        else:
            cv.fill_rect(lx + 2, 26, 4, 3, R("yellow", 4))
    return cv.im


def gen_neon_window_shrine() -> Image.Image:
    """cp-v1-in-neon-window-shrine (2x2 = 32x32): Cyber-folk red lacquer altar with LED incense."""
    cv = Canvas(32, 32)
    # Pagoda-eave top hood
    draw_box_3d(cv, 3, 2, 26, 6, 4, "red", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0)
    cv.hline(5, 26, 8, R("yellow", 4))
    # Illuminated niche with golden cyber-deity & neon halo
    cv.fill_rect(5, 12, 22, 10, R("maple", 0))
    cv.stroke_rect(11, 13, 10, 7, R("pink", 4))
    cv.fill_rect(14, 14, 4, 6, R("yellow", 4))
    cv.set(15, 15, R("yellow", 5))
    # Brass LED incense burner & offering cups on 3/4 altar shelf
    draw_box_3d(cv, 4, 21, 24, 5, 5, "red", top_idx=2, hi_idx=3, front_idx=1, sh_idx=0)
    cv.fill_rect(14, 21, 4, 3, R("yellow", 4))
    cv.vline(15, 18, 20, R("teal", 5))
    cv.vline(16, 19, 20, R("pink", 5))
    cv.fill_rect(8, 22, 3, 2, R("orange", 4))
    cv.fill_rect(21, 22, 3, 2, R("orange", 4))
    return cv.im


# ===========================================================================
# Main Pipeline & Manifest Builder
# ===========================================================================


def main() -> None:
    INDOOR_FLOORS_DIR.mkdir(parents=True, exist_ok=True)
    INDOOR_DIR.mkdir(parents=True, exist_ok=True)

    floor_specs: list[tuple[str, str, str, list[str], Image.Image]] = [
        ("cp-v1-flr-clinic-polymer", "리퍼닥 클리닉 멸균 폴리머 바닥", "ripperdoc-clinic", ["indoor", "floor", "clinic", "polymer"], gen_flr_clinic_polymer()),
        ("cp-v1-flr-club-dark-slate", "네온 나이트클럽 다크 슬레이트 바닥", "neon-club", ["indoor", "floor", "club", "slate"], gen_flr_club_dark_slate()),
        ("cp-v1-flr-hacker-cable-mat", "넷러너 벙커 정전기방지 케이블 매트 바닥", "netrunner-den", ["indoor", "floor", "hacker", "mat"], gen_flr_hacker_cable_mat()),
        ("cp-v1-flr-corp-marble", "메가코프 로비 연마 백색 대리석 바닥", "megacorp-lobby", ["indoor", "floor", "corp", "marble"], gen_flr_corp_marble()),
        ("cp-v1-flr-kowloon-tile", "구룡 캡슐합·국수집 노후 세라믹 타일 바닥", "capsule-hab", ["indoor", "floor", "kowloon", "tile"], gen_flr_kowloon_tile()),
        ("cp-v1-flr-server-grate", "서버 볼트 타공 냉각 그레이팅 바닥", "netrunner-den", ["indoor", "floor", "server", "grate"], gen_flr_server_grate()),
        ("cp-v1-flr-vip-crimson-rug", "VIP 라운지 크림슨 벨벳 능직 카펫", "neon-club", ["indoor", "floor", "vip", "rug"], gen_flr_vip_crimson_rug()),
        ("cp-v1-flr-garage-epoxy", "사이버 정비고 청회색 에폭시 바닥", "capsule-hab", ["indoor", "floor", "garage", "epoxy"], gen_flr_garage_epoxy()),
    ]

    floors_manifest: list[dict[str, Any]] = []
    for fid, ko_name, venue, tags, im in floor_specs:
        out_path = save_png(im, f"{fid}.png", out_dir=INDOOR_FLOORS_DIR)
        rep = verify_sprite(
            out_path,
            ALLOWED_RGB,
            forbid_pure_black=True,
            max_oklab_dl=20.0,
            max_adj_dl=3.2,
        )
        if not rep.ok:
            raise RuntimeError(f"Indoor floor check failed for {fid}: {rep.errors}")
        floors_manifest.append(
            {
                "id": fid,
                "file": f"indoor_floors/{fid}.png",
                "name": ko_name,
                "venue": venue,
                "w": 4,
                "h": 4,
                "pixelSize": [64, 64],
                "place": "ground",
                "layer": "lower",
                "passage": "walkable",
                "oklabDlSpan": round(rep.oklab_dl_span, 2),
                "adjOklabDl": round(rep.adj_oklab_dl, 2),
                "pixelSha256": rep.pixel_sha256,
                "tags": tags,
            }
        )
        print(f"[indoor_floor] {fid:28s} PASS dL={rep.oklab_dl_span:5.2f} adj={rep.adj_oklab_dl:4.2f}")

    wall_specs: list[tuple[str, str, str, list[str], Image.Image]] = [
        ("cp-v1-iwall-clinic-sterile", "리퍼닥 클리닉 멸균 메드테크 내벽", "ripperdoc-clinic", ["indoor", "wall", "clinic"], gen_iwall_clinic_sterile()),
        ("cp-v1-iwall-neon-club", "네온 클럽 어쿠스틱 핑크네온 내벽", "neon-club", ["indoor", "wall", "club"], gen_iwall_neon_club()),
        ("cp-v1-iwall-hacker-bunker", "넷러너 벙커 콘크리트 배선 내벽", "netrunner-den", ["indoor", "wall", "hacker"], gen_iwall_hacker_bunker()),
        ("cp-v1-iwall-megacorp-sleek", "메가코프 흑요석 브라스 인레이 내벽", "megacorp-lobby", ["indoor", "wall", "corp"], gen_iwall_megacorp_sleek()),
        ("cp-v1-iwall-kowloon-grime", "구룡 노후 타일 배관 내벽", "capsule-hab", ["indoor", "wall", "kowloon"], gen_iwall_kowloon_grime()),
        ("cp-v1-iwall-server-vault", "서버 볼트 장갑 격벽 텔레메트리 내벽", "netrunner-den", ["indoor", "wall", "server"], gen_iwall_server_vault()),
    ]

    walls_manifest: list[dict[str, Any]] = []
    for wid, ko_name, venue, tags, im in wall_specs:
        if im.size != (48, 32):
            raise RuntimeError(f"{wid}: expected 48x32, got {im.size}")
        out_path = save_png(im, f"{wid}.png", out_dir=INDOOR_DIR)
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        walls_manifest.append(
            {
                "id": wid,
                "file": f"indoor/{wid}.png",
                "name": ko_name,
                "venue": venue,
                "type": "wall",
                "w": 3,
                "h": 2,
                "pixelSize": [48, 32],
                "passage": "blocked",
                "pixelSha256": rep.pixel_sha256,
                "tags": tags,
            }
        )
        print(f"[indoor_wall]  {wid:28s} PASS 48x32")

    object_specs: list[tuple[str, str, str, int, int, str, Image.Image]] = [
        # 1. Ripperdoc Cyberware Clinic (8)
        ("cp-v1-in-surgical-cyber-chair", "사이버웨어 시술 로봇 체어", "ripperdoc-clinic", 2, 3, "object", gen_surgical_cyber_chair()),
        ("cp-v1-in-cyberarm-display-case", "크롬 사이버암 조명 진열장", "ripperdoc-clinic", 3, 3, "object", gen_cyberarm_display_case()),
        ("cp-v1-in-biomonitor-console", "생체신호 바이탈 모니터 콘솔", "ripperdoc-clinic", 2, 2, "object", gen_biomonitor_console()),
        ("cp-v1-in-cryo-med-pod", "크라이오 메드 스테이시스 포드", "ripperdoc-clinic", 2, 3, "object", gen_cryo_med_pod()),
        ("cp-v1-in-autodoc-sterilizer", "오토닥 UV 플라즈마 멸균기", "ripperdoc-clinic", 2, 2, "object", gen_autodoc_sterilizer()),
        ("cp-v1-in-med-supply-rack", "리퍼닥 의료키트·바이알 선반", "ripperdoc-clinic", 3, 3, "object", gen_med_supply_rack()),
        ("cp-v1-in-chrome-operating-cart", "크롬 수술 기구 트롤리", "ripperdoc-clinic", 2, 2, "object", gen_chrome_operating_cart()),
        ("cp-v1-in-x-ray-lightboard-desk", "사이버골격 엑스레이 판독 데스크", "ripperdoc-clinic", 3, 2, "object", gen_x_ray_lightboard_desk()),
        # 2. Neon Nightclub & Synth-Bar (10)
        ("cp-v1-in-neon-synth-bar-counter", "네온 언더글로우 신스바 카운터", "neon-club", 4, 2, "object", gen_neon_synth_bar_counter()),
        ("cp-v1-in-holo-liquor-backbar", "홀로그램 보틀 백바 진열장", "neon-club", 4, 3, "object", gen_holo_liquor_backbar()),
        ("cp-v1-in-dj-turntable-booth", "네온 스펙트럼 DJ 턴테이블 부스", "neon-club", 4, 2, "object", gen_dj_turntable_booth()),
        ("cp-v1-in-vip-curved-booth", "마젠타 가죽 VIP 라운지 소파", "neon-club", 3, 2, "object", gen_vip_curved_booth()),
        ("cp-v1-in-neon-cocktail-table", "시안 림 네온 칵테일 테이블", "neon-club", 2, 2, "object", gen_neon_cocktail_table()),
        ("cp-v1-in-club-speaker-stack", "대형 클럽 서브우퍼 스피커 스택", "neon-club", 2, 3, "object", gen_club_speaker_stack()),
        ("cp-v1-in-holo-dancer-pedestal", "홀로그램 댄서 프로젝션 포디움", "neon-club", 2, 2, "object", gen_holo_dancer_pedestal()),
        ("cp-v1-in-arcade-cabinet-pair", "네온 레트로 아케이드 캐비닛 페어", "neon-club", 2, 3, "object", gen_arcade_cabinet_pair()),
        ("cp-v1-in-dancefloor-neon-rug", "네온 매트릭스 댄스플로어 패드", "neon-club", 4, 3, "ground", gen_dancefloor_neon_rug()),
        ("cp-v1-in-bouncer-velvet-barrier", "크롬 VIP 바운서 벨벳 차단봉", "neon-club", 3, 1, "object", gen_bouncer_velvet_barrier()),
        # 3. Netrunner Hacker Bunker (8)
        ("cp-v1-in-netrunner-ice-bath", "넷러너 냉각 아이스배스 욕조", "netrunner-den", 2, 3, "object", gen_netrunner_ice_bath()),
        ("cp-v1-in-triple-monitor-rig", "커브드 트리플 모니터 사이버덱 리그", "netrunner-den", 3, 2, "object", gen_triple_monitor_rig()),
        ("cp-v1-in-netrunner-recliner", "뉴럴잭 해커 리클라이너 체어", "netrunner-den", 2, 2, "object", gen_netrunner_recliner()),
        ("cp-v1-in-blade-server-rack", "고밀도 블레이드 서버 랙 타워", "netrunner-den", 2, 3, "object", gen_blade_server_rack()),
        ("cp-v1-in-cooling-cryo-tower", "액체질소 서버 냉각 타워", "netrunner-den", 2, 3, "object", gen_cooling_cryo_tower()),
        ("cp-v1-in-tangled-cable-junction", "바닥 고압 케이블 분기 정션박스", "netrunner-den", 2, 2, "ground", gen_tangled_cable_junction()),
        ("cp-v1-in-emp-weapon-locker", "전술 스마트건·EMP 무기 보관함", "netrunner-den", 2, 3, "object", gen_emp_weapon_locker()),
        ("cp-v1-in-pizza-energy-crate-table", "피자·에너지캔 폴리머 크레이트 테이블", "netrunner-den", 2, 2, "object", gen_pizza_energy_crate_table()),
        # 4. Megacorp Executive Lobby & Lab (6)
        ("cp-v1-in-corp-reception-desk", "메가코프 흑요석·골드 리셉션 데스크", "megacorp-lobby", 4, 2, "object", gen_corp_reception_desk()),
        ("cp-v1-in-security-laser-gate", "보안 레이저 체크포인트 게이트", "megacorp-lobby", 3, 2, "object", gen_security_laser_gate()),
        ("cp-v1-in-holo-city-projection-table", "홀로그램 도심 스카이라인 작전 테이블", "megacorp-lobby", 3, 3, "object", gen_holo_city_projection_table()),
        ("cp-v1-in-exec-leather-desk", "중역실 다크월넛·블랙레더 데스크", "megacorp-lobby", 3, 2, "object", gen_exec_leather_desk()),
        ("cp-v1-in-prototype-cyber-stasis-vat", "프로토타입 사이버체 배양 배트", "megacorp-lobby", 2, 3, "object", gen_prototype_cyber_stasis_vat()),
        ("cp-v1-in-smart-glass-partition", "스마트 프로스트 글래스 파티션", "megacorp-lobby", 3, 2, "object", gen_smart_glass_partition()),
        # 5. Kowloon Capsule Hab & Noodle Shop (6)
        ("cp-v1-in-capsule-sleep-pod-stack", "구룡 2층 캡슐 수면 포드 스택", "capsule-hab", 3, 3, "object", gen_capsule_sleep_pod_stack()),
        ("cp-v1-in-alley-ramen-counter", "뒷골목 라멘 카운터·홍등 매대", "capsule-hab", 4, 2, "object", gen_alley_ramen_counter()),
        ("cp-v1-in-noodle-broth-boiler", "스테인리스 육수 면수 보일러", "capsule-hab", 2, 2, "object", gen_noodle_broth_boiler()),
        ("cp-v1-in-plastic-stool-table", "접이식 철제 테이블·플라스틱 스툴", "capsule-hab", 2, 2, "object", gen_plastic_stool_table()),
        ("cp-v1-in-rusted-locker-pair", "녹슨 구룡 철제 트윈 사물함", "capsule-hab", 2, 3, "object", gen_rusted_locker_pair()),
        ("cp-v1-in-neon-window-shrine", "네온 향로 사이버 벽감 신단", "capsule-hab", 2, 2, "object", gen_neon_window_shrine()),
    ]

    if len(object_specs) != 38:
        raise RuntimeError(f"Expected 38 RoomSpec objects, got {len(object_specs)}")

    objects_manifest: list[dict[str, Any]] = []
    for oid, ko_name, venue, tw, th, place, im in object_specs:
        exp_px = (tw * TILE_SIZE, th * TILE_SIZE)
        if im.size != exp_px:
            raise RuntimeError(f"{oid}: expected {exp_px}, got {im.size}")
        out_path = save_png(im, f"{oid}.png", out_dir=INDOOR_DIR)
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        objects_manifest.append(
            {
                "id": oid,
                "file": f"indoor/{oid}.png",
                "name": ko_name,
                "venue": venue,
                "type": "prop",
                "place": place,
                "layer": "lower" if place == "ground" else "upper",
                "w": tw,
                "h": th,
                "pixelSize": [exp_px[0], exp_px[1]],
                "opaquePixels": rep.opaque_pixels,
                "uniqueColors": rep.unique_colors,
                "pixelSha256": rep.pixel_sha256,
                "tags": ["cyberpunk", "indoor", venue, place],
            }
        )
        print(f"[indoor_obj]   {oid:34s} PASS {exp_px[0]:2d}x{exp_px[1]:<2d} colors={rep.unique_colors:2d}")

    room_specs = [
        {
            "venue": "ripperdoc-clinic",
            "name": "리퍼닥 사이버웨어 클리닉",
            "floor": "cp-v1-flr-clinic-polymer",
            "wall": "cp-v1-iwall-clinic-sterile",
            "objects": [o["id"] for o in objects_manifest if o["venue"] == "ripperdoc-clinic"],
        },
        {
            "venue": "neon-club",
            "name": "네온 나이트클럽 & 신스바",
            "floor": "cp-v1-flr-club-dark-slate",
            "accentFloor": "cp-v1-flr-vip-crimson-rug",
            "wall": "cp-v1-iwall-neon-club",
            "objects": [o["id"] for o in objects_manifest if o["venue"] == "neon-club"],
        },
        {
            "venue": "netrunner-den",
            "name": "넷러너 해커 벙커 & 서버실",
            "floor": "cp-v1-flr-hacker-cable-mat",
            "accentFloor": "cp-v1-flr-server-grate",
            "wall": "cp-v1-iwall-hacker-bunker",
            "secondaryWall": "cp-v1-iwall-server-vault",
            "objects": [o["id"] for o in objects_manifest if o["venue"] == "netrunner-den"],
        },
        {
            "venue": "megacorp-lobby",
            "name": "메가코프 중역 로비 & 연구실",
            "floor": "cp-v1-flr-corp-marble",
            "wall": "cp-v1-iwall-megacorp-sleek",
            "objects": [o["id"] for o in objects_manifest if o["venue"] == "megacorp-lobby"],
        },
        {
            "venue": "capsule-hab",
            "name": "구룡 캡슐합 & 뒷골목 국수집",
            "floor": "cp-v1-flr-kowloon-tile",
            "accentFloor": "cp-v1-flr-garage-epoxy",
            "wall": "cp-v1-iwall-kowloon-grime",
            "objects": [o["id"] for o in objects_manifest if o["venue"] == "capsule-hab"],
        },
    ]

    manifest_doc = {
        "schema": "cyberpunk-ogv2-indoor/1",
        "packId": "cyberpunk-ogv2-v1",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "tileSize": TILE_SIZE,
        "counts": {
            "indoorFloors": len(floors_manifest),
            "interiorWalls": len(walls_manifest),
            "interiorObjects": len(objects_manifest),
            "totalIndoorDirPngs": len(walls_manifest) + len(objects_manifest),
        },
        "venues": room_specs,
        "indoorFloors": floors_manifest,
        "interiorWalls": walls_manifest,
        "interiorObjects": objects_manifest,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {MANIFEST_PATH.relative_to(BUNDLE_DIR.parent.parent)}")
    render_preview_sheet(Path("/tmp/cp_v1_terrains_indoor_preview.png"))


def render_preview_sheet(out_path: Path, scale: int = 2) -> None:
    """Render a 2x nearest-neighbor visual QA contact sheet of all Shard 4 outputs."""
    from PIL import ImageDraw

    terrains = sorted((BUNDLE_DIR / "terrains").glob("*.png"))
    autotiles = sorted((BUNDLE_DIR / "autotiles").glob("*.png"))
    in_floors = sorted(INDOOR_FLOORS_DIR.glob("*.png"))
    in_walls = sorted(INDOOR_DIR.glob("cp-v1-iwall-*.png"))
    in_objs = sorted(INDOOR_DIR.glob("cp-v1-in-*.png"))

    pad = 12
    sheet_w = 1040
    # Compute dynamic height
    y = pad + 20
    # Row 1: 6 terrains (64*2 = 128px)
    y_ter = y
    y += 156
    # Row 2..3: 6 autotiles (192*2 = 384px, 2 per row -> 3 rows of 64*2 = 128px)
    y_at = y + 18
    y = y_at + 3 * 150 + 10
    # Row 4..5: 8 indoor floors (4 per row)
    y_flr = y + 18
    y = y_flr + 2 * 152 + 10
    # Row 6: 6 interior walls (48*2=96 x 32*2=64, 6 per row)
    y_wal = y + 18
    y = y_wal + 96 + 10
    # Rows 7+: 38 indoor objects (8 per row, cell 124x120)
    y_obj = y + 18
    obj_rows = (len(in_objs) + 7) // 8
    total_h = y_obj + obj_rows * 124 + pad

    canvas = Image.new("RGBA", (sheet_w, total_h), (24, 22, 34, 255))
    dr = ImageDraw.Draw(canvas)

    def paste_scaled(p: Path, x0: int, y0: int, label: str, bg_checker: bool = False) -> None:
        im = Image.open(p).convert("RGBA")
        sw, sh = im.width * scale, im.height * scale
        if bg_checker:
            chk = Image.new("RGBA", (sw, sh), (40, 38, 54, 255))
            cpx = chk.load()
            assert cpx is not None
            for cy in range(sh):
                for cx in range(sw):
                    if ((cx // 8) + (cy // 8)) % 2 == 1:
                        cpx[cx, cy] = (52, 50, 68, 255)
            chk.alpha_composite(im.resize((sw, sh), Image.Resampling.NEAREST))
            canvas.paste(chk, (x0, y0))
        else:
            canvas.paste(im.resize((sw, sh), Image.Resampling.NEAREST), (x0, y0))
        dr.text((x0, y0 + sh + 3), label, fill=(210, 216, 228, 255))

    dr.text((pad, pad), f"Shard 4 Cyberpunk v1 - 6 Terrains | 6x 47-Blob Autotiles | 8 Indoor Floors | 6 Walls | 38 RoomSpec Objects ({scale}x)", fill=(134, 216, 232, 255))

    for i, p in enumerate(terrains):
        paste_scaled(p, pad + i * 168, y_ter, p.stem.replace("cp-v1-ter-", ""))

    dr.text((pad, y_at - 16), "6 Halo-Free 47-Blob Autotiles (192x64 = 12x4 cells + slot 47 out_cell)", fill=(236, 160, 200, 255))
    for i, p in enumerate(autotiles):
        col, row = i % 2, i // 2
        paste_scaled(p, pad + col * 500, y_at + row * 150, p.stem.replace("cp-v1-at-", ""))

    dr.text((pad, y_flr - 16), "8 Low-Contrast Indoor Floors (64x64, dL <= 20, adj <= 3.2)", fill=(134, 216, 232, 255))
    for i, p in enumerate(in_floors):
        col, row = i % 4, i // 4
        paste_scaled(p, pad + col * 240, y_flr + row * 152, p.stem.replace("cp-v1-flr-", ""))

    dr.text((pad, y_wal - 16), "6 Interior Wall Strips (48x32 = 3x2 tiles)", fill=(236, 208, 120, 255))
    for i, p in enumerate(in_walls):
        paste_scaled(p, pad + i * 168, y_wal, p.stem.replace("cp-v1-iwall-", ""))

    dr.text((pad, y_obj - 16), "38 Cyberpunk 3/4 RoomSpec Interior Objects", fill=(164, 220, 192, 255))
    for i, p in enumerate(in_objs):
        col, row = i % 8, i // 8
        paste_scaled(p, pad + col * 127, y_obj + row * 124, p.stem.replace("cp-v1-in-", "")[:16], bg_checker=True)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG")
    print(f"Wrote 2x preview contact sheet -> {out_path} ({canvas.width}x{canvas.height})")


if __name__ == "__main__":
    main()
