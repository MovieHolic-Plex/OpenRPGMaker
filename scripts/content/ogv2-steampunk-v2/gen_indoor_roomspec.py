#!/usr/bin/env python3
"""Part B: Generate 8 low-contrast 64x64 indoor floors, 6 48x32 3/4 wall strips,
and 38 rich 3/4 Steampunk RoomSpec interior objects (36 room furniture/machines + 2 RoomSpec doors).

Outputs:
  - tiledata/steampunk-ogv2-v2/indoor_floors/sp-v2-flr-*.png (8 x 64x64, oklab_dl <= 20.0, adj_dl <= 3.2)
  - tiledata/steampunk-ogv2-v2/indoor/sp-v2-iwall-*.png      (6 x 48x32 = 3x2 wall strips)
  - tiledata/steampunk-ogv2-v2/indoor/sp-v2-in-*.png         (38 x 3/4 RoomSpec objects)
  - tiledata/steampunk-ogv2-v2/indoor_manifest.json
"""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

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


# ==============================================================================
# Shared 3/4 Pixel-Art Primitives (Material Outlines, Zero #000000, Binary Alpha)
# ==============================================================================

def draw_shadow_base(cv: Canvas, x0: int, y0: int, w: int, h: int, c: RGBA | None = None) -> None:
    """Opaque grounded floor contact shadow with rounded corners."""
    sc = c or R("asphalt", 1)
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1)) and (dy in (0, h - 1)) and w >= 4 and h >= 3:
                continue
            cv.set(x0 + dx, y0 + dy, sc)


def draw_box_34(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str,
    *,
    out_c: RGBA | None = None,
    top_idx: int = 5,
    front_idx: int = 3,
    recess_front: bool = False,
) -> None:
    """3/4 orthographic box with distinct top plane (top_h) and front face (front_h)."""
    oc = out_c or R(ramp, 0)
    c_top_hi = R(ramp, top_idx + 1)
    c_top = R(ramp, top_idx)
    c_top_lo = R(ramp, max(1, top_idx - 1))
    c_lip = R(ramp, top_idx + 1)
    c_fr_hi = R(ramp, front_idx + 1)
    c_fr = R(ramp, front_idx)
    c_fr_lo = R(ramp, max(1, front_idx - 1))

    total_h = top_h + front_h
    # Outer silhouette
    cv.stroke_rect(x0, y0, w, total_h, oc)
    # Top plane (y0+1 .. y0+top_h-1)
    for dy in range(1, top_h):
        yp = y0 + dy
        for dx in range(1, w - 1):
            xp = x0 + dx
            if dy == 1:
                c = c_top_hi if dx < (w * 3) // 4 else c_top
            elif dy == top_h - 1:
                c = c_lip
            elif dx == 1:
                c = c_top_hi
            elif dx == w - 2:
                c = c_top_lo
            else:
                c = c_top if ((dx + dy) % 5 != 0) else c_top_lo
            cv.set(xp, yp, c)

    # Ridge / edge divider between top plane and front face
    ridge_y = y0 + top_h
    if top_h >= 2:
        cv.hline(x0 + 1, x0 + w - 2, ridge_y - 1, c_lip)
    cv.hline(x0, x0 + w - 1, ridge_y, oc)

    # Front face (ridge_y+1 .. y0+total_h-2)
    for dy in range(1, front_h - 1):
        yp = ridge_y + dy
        for dx in range(1, w - 1):
            xp = x0 + dx
            if dy == 1:
                c = c_fr_hi
            elif dy == front_h - 2:
                c = c_fr_lo
            elif dx == 1:
                c = c_fr_hi
            elif dx == w - 2:
                c = c_fr_lo
            else:
                c = c_fr if ((dx * 3 + dy) % 7 != 0) else c_fr_lo
            cv.set(xp, yp, c)

    if recess_front and w >= 10 and front_h >= 7:
        cv.stroke_rect(x0 + 3, ridge_y + 2, w - 6, front_h - 4, c_fr_lo)
        cv.hline(x0 + 4, x0 + w - 4, ridge_y + front_h - 3, c_fr_hi)


def draw_cylinder_v(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    ramp: str,
    *,
    out_c: RGBA | None = None,
    cap_h: int = 5,
) -> None:
    """3/4 vertical cylindrical tank/boiler/vat with elliptical top cap & specular vertical highlight."""
    oc = out_c or R(ramp, 0)
    rx = w / 2.0
    ry = max(2.0, cap_h / 2.0)
    cx = x0 + rx

    # Cylinder body
    top_cy = y0 + ry
    bot_cy = y0 + h - ry - 0.5
    for y in range(y0, y0 + h):
        py = y + 0.5
        for x in range(x0, x0 + w):
            px = x + 0.5
            nx = (px - cx) / rx
            if py < top_cy:
                ny = (py - top_cy) / ry
                dist = math.hypot(nx, ny)
                if dist > 1.02:
                    continue
                if dist > 0.80 or y == y0:
                    cv.set(x, y, oc)
                else:
                    # Lit 3/4 elliptical top plane
                    cv.set(x, y, R(ramp, 5) if (nx + ny < -0.15) else (R(ramp, 4) if nx < 0.35 else R(ramp, 3)))
            elif py > bot_cy:
                ny = (py - bot_cy) / ry
                dist = math.hypot(nx, ny)
                if dist > 1.02:
                    continue
                if dist > 0.80 or y == y0 + h - 1:
                    cv.set(x, y, oc)
                else:
                    cv.set(x, y, R(ramp, 2) if nx < 0 else R(ramp, 1))
            else:
                if abs(nx) > 0.98 or x in (x0, x0 + w - 1):
                    cv.set(x, y, oc)
                else:
                    # Cylindrical shading band
                    front_rim = abs(py - (top_cy + ry * 0.85 * math.sqrt(max(0.0, 1.0 - nx * nx)))) < 0.75
                    if front_rim:
                        cv.set(x, y, oc if nx > 0.4 else R(ramp, 5))
                    elif -0.58 <= nx <= -0.22:
                        cv.set(x, y, R(ramp, 5))
                    elif -0.78 <= nx < -0.58 or -0.22 < nx <= 0.15:
                        cv.set(x, y, R(ramp, 4))
                    elif 0.15 < nx <= 0.55:
                        cv.set(x, y, R(ramp, 3))
                    else:
                        cv.set(x, y, R(ramp, 2))


def draw_pipe_h(cv: Canvas, x0: int, x1: int, y0: int, thickness: int = 3, ramp: str = "orange") -> None:
    """Horizontal pipe with cylindrical top highlight & bolted flange rings."""
    lo, hi = min(x0, x1), max(x0, x1)
    for x in range(lo, hi + 1):
        flange = (x - lo) > 2 and (hi - x) > 2 and ((x - lo) % 9 == 0)
        if thickness == 3:
            cv.set(x, y0, R(ramp, 5) if flange else R(ramp, 4))
            cv.set(x, y0 + 1, R(ramp, 3) if flange else R(ramp, 2))
            cv.set(x, y0 + 2, R(ramp, 0))
        else:
            cv.set(x, y0, R(ramp, 0))
            cv.set(x, y0 + 1, R(ramp, 5))
            cv.set(x, y0 + 2, R(ramp, 3))
            cv.set(x, y0 + 3, R(ramp, 1))
            cv.set(x, y0 + 4, R(ramp, 0))
            if flange:
                cv.set(x, y0 - 1, R(ramp, 4))
                cv.set(x, y0 + 4, R(ramp, 1))


def draw_pipe_v(cv: Canvas, x0: int, y0: int, y1: int, thickness: int = 3, ramp: str = "orange") -> None:
    """Vertical pipe with left highlight & bolted flange rings."""
    lo, hi = min(y0, y1), max(y0, y1)
    for y in range(lo, hi + 1):
        flange = (y - lo) > 2 and (hi - y) > 2 and ((y - lo) % 8 == 0)
        if thickness == 3:
            cv.set(x0, y, R(ramp, 4) if not flange else R(ramp, 5))
            cv.set(x0 + 1, y, R(ramp, 2) if not flange else R(ramp, 3))
            cv.set(x0 + 2, y, R(ramp, 0))
        else:
            cv.set(x0, y, R(ramp, 0))
            cv.set(x0 + 1, y, R(ramp, 5))
            cv.set(x0 + 2, y, R(ramp, 3))
            cv.set(x0 + 3, y, R(ramp, 0))


def draw_gauge(cv: Canvas, cx: int, cy: int, r: int = 2) -> None:
    """Crisp Victorian brass pressure gauge with cream face & red needle."""
    if r <= 2:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                if abs(dx) == 2 or abs(dy) == 2:
                    cv.set(cx + dx, cy + dy, R("yellow", 3) if (dx + dy) <= 0 else R("yellow", 1))
                else:
                    cv.set(cx + dx, cy + dy, R("cream", 6))
        cv.set(cx, cy, R("red", 3))
        cv.set(cx + 1, cy - 1, R("red", 2))
    else:
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = math.hypot(dx, dy)
                if d > 3.3:
                    continue
                if d > 2.2:
                    cv.set(cx + dx, cy + dy, R("yellow", 4) if (dx + dy) < 0 else R("yellow", 1))
                else:
                    cv.set(cx + dx, cy + dy, R("cream", 6) if dy <= 0 else R("cream", 4))
        cv.set(cx, cy, R("ink", 1))
        cv.set(cx + 1, cy - 1, R("red", 3))
        cv.set(cx + 2, cy - 1, R("red", 2))


def draw_gear(cv: Canvas, cx: int, cy: int, r: int = 4, ramp: str = "yellow") -> None:
    """Toothed Steampunk brass/iron cogwheel."""
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            d = math.hypot(dx, dy)
            ang_tooth = (dx == 0 or dy == 0 or abs(dx) == abs(dy))
            if r - 0.3 <= d <= r + (1.1 if ang_tooth else 0.2):
                cv.set(cx + dx, cy + dy, R(ramp, 4) if (dx + dy < 0) else R(ramp, 1))
            elif r - 1.6 <= d < r - 0.3:
                cv.set(cx + dx, cy + dy, R(ramp, 3) if (dx + dy <= 0) else R(ramp, 2))
            elif d <= 1.2:
                cv.set(cx + dx, cy + dy, R("steel", 1) if (dx == 0 and dy == 0) else R(ramp, 4))
            elif d < r - 1.6 and (dx == 0 or dy == 0):
                cv.set(cx + dx, cy + dy, R(ramp, 2))


def draw_valve_wheel(cv: Canvas, cx: int, cy: int, r: int = 2, ramp: str = "red") -> None:
    """Painted cast-iron steam handwheel."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if abs(dx) == r and abs(dy) == r:
                continue
            if abs(dx) == r or abs(dy) == r:
                cv.set(cx + dx, cy + dy, R(ramp, 4) if (dx + dy) <= 0 else R(ramp, 2))
            elif dx == 0 and dy == 0:
                cv.set(cx, cy, R("yellow", 4))
            elif dx == 0 or dy == 0:
                cv.set(cx + dx, cy + dy, R(ramp, 2))


# ==============================================================================
# 1. 8 Low-Contrast 64x64 Indoor Floors (oklab_dl_span <= 20.0, adj_oklab_dl <= 3.2)
# ==============================================================================

def gen_flr_oak_herringbone() -> Image.Image:
    """sp-v2-flr-oak-herringbone (64x64): Warm Victorian oak herringbone parquet."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    seam = R("wood", 3)       # #633f2e (L=40.5)
    sh = R("cedar", 2)        # #7a543e (L=48.1)
    md0 = R("wood", 4)        # #7e5536 (L=48.7)
    md1 = R("cha", 4)         # #95593f (L=52.6)
    hi0 = R("wood", 5)        # #9b6f44 (L=57.7)
    hi1 = R("cedar", 3)       # #9a7048 (L=57.9)
    for y in range(64):
        for x in range(64):
            bx, by = (x // 8), (y // 8)
            rx, ry = x % 8, y % 8
            horiz = ((bx + by) % 2 == 0)
            alt = ((bx * 3 + by * 5) % 3 == 0)
            if rx == 7 or ry == 7:
                px[x, y] = seam if (rx == 7 and ry == 7) else sh
            elif horiz:
                if ry == 3:
                    px[x, y] = sh
                elif ry in (0, 4) and rx < 5:
                    px[x, y] = hi1 if (ry == 0 and not alt) else hi0
                else:
                    px[x, y] = md1 if (ry in (1, 5)) else md0
            else:
                if rx == 3:
                    px[x, y] = sh
                elif rx in (0, 4) and ry < 5:
                    px[x, y] = hi0
                else:
                    px[x, y] = md1 if (rx in (1, 5)) else md0
    return im


def gen_flr_boiler_ironplate() -> Image.Image:
    """sp-v2-flr-boiler-ironplate (64x64): Heavy riveted cast-iron diamond-tread plates."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    seam = R("tarmac", 1)     # #3a3848 (L=34.9)
    sh = R("tarmac", 2)       # #434151 (L=38.4)
    base = R("steel", 2)      # #484a58 (L=41.3)
    mid = R("tarmac", 4)      # #565464 (L=45.4)
    bev = R("tarmac", 5)      # #615f6e (L=49.3)
    riv = R("steel", 3)       # #646874 (L=51.8)
    for y in range(64):
        row = y // 16
        ly = y % 16
        x_shift = (row % 2) * 8
        for x in range(64):
            sx = (x + x_shift) % 64
            lx = sx % 16
            if lx == 15 or ly == 15:
                c = seam
            elif lx == 0 or ly == 0:
                c = bev if (lx < 13 and ly < 13) else mid
            elif lx == 14 or ly == 14:
                c = sh
            elif (lx, ly) in ((2, 2), (12, 2), (2, 12), (12, 12)):
                c = riv
            elif ((lx + ly) % 8 == 0) and 4 <= lx <= 11 and 4 <= ly <= 11:
                c = bev
            elif ((lx - ly) % 8 == 0) and 4 <= lx <= 11 and 4 <= ly <= 11:
                c = mid
            else:
                c = base if ((lx // 4 + ly // 4) % 2 == 0) else sh
            px[x, y] = c
    return im


def gen_flr_brass_inlay_stone() -> Image.Image:
    """sp-v2-flr-brass-inlay-stone (64x64): Dressed limestone slabs with tarnished brass inlay."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    joint = R("pavement", 2)  # #5a546c (L=46.1)
    olive = R("flagstone", 2) # #605f52 (L=48.2)
    base = R("pavement", 3)   # #767084 (L=55.8)
    brass0 = R("straw", 2)    # #857644 (L=56.8)
    warm = R("flagstone", 3)  # #7e7c68 (L=58.2)
    bev = R("lane", 2)        # #85808d (L=60.9)
    brass1 = R("yellow", 2)   # #aa8024 (L=62.5)
    for y in range(64):
        ly = y % 16
        for x in range(64):
            lx = x % 16
            if lx == 15 or ly == 15:
                c = joint
            elif (lx in (0, 14) and ly in (0, 14)) or (lx in (1, 13) and ly in (0, 14)) or (ly in (1, 13) and lx in (0, 14)):
                # Corner tarnished brass medallion at slab intersections
                c = brass1 if (lx == 0 and ly == 0) else brass0
            elif lx == 7 or ly == 7:
                # Thin geometric brass inlay cross-hair
                c = brass1 if (lx == 7 and ly == 7) else (brass0 if ((x + y) % 2 == 0) else olive)
            elif lx == 0 or ly == 0:
                c = bev
            else:
                c = warm if (((x // 16) + (y // 16)) % 2 == 0 and (lx + ly) % 5 == 0) else base
            px[x, y] = c
    return im


def gen_flr_workshop_plank() -> Image.Image:
    """sp-v2-flr-workshop-plank (64x64): Oil-rubbed wide workshop timber boards + iron nails."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    nail = R("darkwood", 3)   # #462a28 (L=31.9)
    seam = R("wood", 2)       # #4a2e2c (L=33.5)
    sh = R("darkwood", 4)     # #5c3a30 (L=38.6)
    md2 = R("wood", 3)        # #633f2e (L=40.5)
    md1 = R("darkwood", 5)    # #744e3c (L=46.1)
    hi = R("wood", 4)         # #7e5536 (L=48.7)
    joints = [[6, 38], [22, 54], [12, 46], [30, 60], [4, 35], [19, 51], [10, 42], [27, 58]]
    dark_b = {(0, 1), (2, 0), (3, 1), (5, 0), (6, 1)}
    for r in range(8):
        y0 = r * 8
        js = joints[r]
        segs = [(js[0], js[1]), (js[1], js[0] + 64)]
        for bi, (bx0, bx1) in enumerate(segs):
            bw = bx1 - bx0
            dk = (r, bi) in dark_b
            ba = md2 if dk else md1
            bb = sh if dk else md2
            tc = md1 if dk else hi
            for dy in range(8):
                yp = y0 + dy
                for dx in range(bw):
                    xp = (bx0 + dx) % 64
                    if dy == 7 or dx == bw - 1:
                        c = seam
                    elif dy == 0 and 1 <= dx <= bw - 3:
                        c = tc
                    elif dy == 6:
                        c = bb
                    else:
                        c = tc if (dy == 3 and 7 <= dx <= 15) else ba
                    if dx in (2, bw - 3) and dy in (2, 5):
                        c = nail
                    px[xp, yp] = c
    return im


def gen_flr_victorian_checker() -> Image.Image:
    """sp-v2-flr-victorian-checker (64x64): Calm Victorian buff & slate-stone checkerboard tile."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    grout = R("flagstone", 3) # #7e7c68 (L=58.2)
    dk_lo = R("stone", 3)     # #928484 (L=62.6)
    dk_md = R("concrete", 3)  # #908a94 (L=64.2)
    dk_hi = R("flagstone", 4) # #9c9a82 (L=68.1)
    lt_lo = R("cream", 2)     # #ab9a78 (L=69.2)
    lt_md = R("kinari", 2)    # #b8a49e (L=73.4)
    lt_hi = R("cedar", 5)     # #d2ac78 (L=76.6)
    for by in range(8):
        for bx in range(8):
            light = ((bx + by) % 2 == 0)
            for dy in range(8):
                for dx in range(8):
                    xp, yp = bx * 8 + dx, by * 8 + dy
                    if dx == 7 or dy == 7:
                        px[xp, yp] = grout
                    elif light:
                        if (dx == 0 or dy == 0) and dx < 5 and dy < 5:
                            px[xp, yp] = lt_hi
                        elif dx == 6 or dy == 6:
                            px[xp, yp] = lt_lo
                        else:
                            px[xp, yp] = lt_md
                    else:
                        if (dx == 0 or dy == 0) and dx < 5 and dy < 5:
                            px[xp, yp] = dk_hi
                        elif dx == 6 or dy == 6:
                            px[xp, yp] = dk_lo
                        else:
                            px[xp, yp] = dk_md
    return im


def gen_flr_velvet_pub_carpet() -> Image.Image:
    """sp-v2-flr-velvet-pub-carpet (64x64): Plush burgundy-crimson & antique-bronze woven carpet."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    c_dp = R("brick", 2)      # #6b2c2b (L=38.2)
    c_md = R("red", 2)        # #8e2a30 (L=44.0)
    c_rb = R("maple", 3)      # #942c30 (L=45.3)
    c_br0 = R("earth", 1)     # #7e5c44 (L=50.4)
    c_br1 = R("cha", 4)       # #95593f (L=52.6)
    for y in range(64):
        ly = y % 16
        dy = abs(2 * ly - 15)
        for x in range(64):
            lx = x % 16
            dx = abs(2 * lx - 15)
            manh = (dx + dy) // 2
            cdx = min(lx, 15 - lx)
            cdy = min(ly, 15 - ly)
            if cdx + cdy == 0:
                c = c_br1
            elif cdx + cdy == 1:
                c = c_br0
            elif manh == 8:
                c = c_br0
            elif 6 <= lx <= 9 and 6 <= ly <= 9 and (abs(lx - 7.5) + abs(ly - 7.5) <= 2.2):
                c = c_br1 if (lx in (7, 8) and ly in (7, 8)) else c_br0
            elif (lx in (7, 8) and ly in (4, 11)) or (ly in (7, 8) and lx in (4, 11)):
                c = c_dp
            else:
                c = c_md if (((x // 4) + (y // 4)) % 2 == 0) else c_rb
            px[x, y] = c
    return im


def gen_flr_airship_teak() -> Image.Image:
    """sp-v2-flr-airship-teak (64x64): Narrow-strip caulked airship cabin teak decking."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    pin = R("wood", 3)        # #633f2e (L=40.5)
    caulk = R("floorwood", 2) # #804818 (L=46.0)
    tk_md = R("cedar", 2)     # #7a543e (L=48.1)
    tk_gd = R("wood", 4)      # #7e5536 (L=48.7)
    tk_wm = R("cha", 4)       # #95593f (L=52.6)
    tk_hi = R("floorwood", 3) # #a4662c (L=56.8)
    for y in range(64):
        strip = y // 4
        ry = y % 4
        j0 = (strip * 19 + 7) % 64
        j1 = (j0 + 32) % 64
        warm = (strip % 2 == 0)
        for x in range(64):
            if ry == 3 or x in (j0, j1):
                c = caulk
            elif ((x - j0) % 32) in (2, 29) and ry == 1:
                c = pin
            elif ry == 0:
                c = tk_hi if warm else tk_wm
            elif ry == 1:
                c = tk_wm if warm else tk_gd
            else:
                c = tk_gd if warm else tk_md
            px[x, y] = c
    return im


def gen_flr_station_terrazzo() -> Image.Image:
    """sp-v2-flr-station-terrazzo (64x64): Polished grand concourse warm terrazzo ashlar."""
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    mortar = R("stone", 3)    # #928484 (L=62.6)
    sh = R("flagstone", 4)    # #9c9a82 (L=68.1)
    flk_w = R("cream", 2)     # #ab9a78 (L=69.2)
    md1 = R("concrete", 4)    # #b0aaa6 (L=74.2)
    md2 = R("pavement", 5)    # #b2aca8 (L=74.8)
    hi0 = R("stone", 5)       # #c4b8ac (L=78.9)
    hi1 = R("cream", 3)       # #cdbd92 (L=80.1)
    for r in range(8):
        y0 = r * 8
        off = (r % 2) * 8
        for ci in range(4):
            x0 = (off + ci * 16) % 64
            alt = ((r + ci) % 2 == 0)
            for dy in range(8):
                for dx in range(16):
                    xp, yp = (x0 + dx) % 64, (y0 + dy) % 64
                    if dy == 7 or dx == 15:
                        c = mortar
                    elif dy == 0 and 1 <= dx <= 10:
                        c = hi1 if (alt and dx <= 5) else hi0
                    elif dy == 6 or dx == 14:
                        c = sh
                    elif (dx, dy) in ((4, 3), (11, 4)):
                        c = flk_w if alt else hi0
                    else:
                        c = md1 if alt else md2
                    px[xp, yp] = c
    return im


# ==============================================================================
# 2. 6 x 48x32 (3x2 Tile = Upper Cornice + Lower Wainscot) 3/4 Interior Wall Strips
# ==============================================================================

def gen_iwall_brick_pipe() -> Image.Image:
    """sp-v2-iwall-brick-pipe (48x32): Soot brick factory wall + horizontal copper steam pipes & iron dado."""
    cv = Canvas(48, 32, R("brick", 2))
    # Top iron girder cornice (y=0..3)
    cv.hline(0, 47, 0, R("asphalt", 1))
    cv.hline(0, 47, 1, R("steel", 3))
    for x in range(2, 48, 6):
        cv.set(x, 1, R("steel", 5))
    cv.hline(0, 47, 2, R("tarmac", 2))
    cv.hline(0, 47, 3, R("asphalt", 1))

    # Running-bond Victorian industrial brickwork (y=4..18, seamless mod 48)
    for r_i, ry in enumerate(range(4, 19, 4)):
        off = (r_i % 2) * 4
        for bi in range(6):
            bx0 = off + bi * 8
            warm = ((r_i + bi) % 3 == 0)
            for dy in range(4):
                yp = ry + dy
                if yp > 18:
                    break
                for dx in range(8):
                    xp = (bx0 + dx) % 48
                    if dy == 3 or dx == 7:
                        c = R("brick", 1)
                    elif dy == 0:
                        c = R("aka", 4) if warm else R("brick", 4)
                    else:
                        c = R("brick", 3) if warm else R("aka", 2)
                    cv.set(xp, yp, c)

    # Horizontal copper & brass steam pipes across upper wall (seamless 0..47)
    draw_pipe_h(cv, 0, 47, 7, thickness=3, ramp="orange")
    draw_pipe_h(cv, 0, 47, 13, thickness=3, ramp="yellow")
    # Small pressure gauge on center bay (x=23, y=9)
    draw_gauge(cv, 24, 10, r=2)

    # Heavy cast-iron dado rail & riveted lower wainscot (y=19..31)
    cv.hline(0, 47, 19, R("steel", 4))
    cv.hline(0, 47, 20, R("tarmac", 3))
    cv.hline(0, 47, 21, R("asphalt", 1))
    for bay in range(6):
        ox = bay * 8
        cv.fill_rect(ox, 22, 8, 8, R("tarmac", 2))
        cv.vline(ox, 22, 29, R("steel", 3))
        cv.stroke_rect(ox + 2, 23, 5, 6, R("asphalt", 1))
        cv.set(ox + 3, 24, R("yellow", 3))
        cv.set(ox + 5, 24, R("yellow", 3))
    cv.hline(0, 47, 30, R("tarmac", 3))
    cv.hline(0, 47, 31, R("asphalt", 0))
    return cv.im


def gen_iwall_riveted_boiler() -> Image.Image:
    """sp-v2-iwall-riveted-boiler (48x32): Heavy riveted steel bulkhead + furnace grille dado."""
    cv = Canvas(48, 32, R("tarmac", 2))
    cv.hline(0, 47, 0, R("asphalt", 0))
    cv.hline(0, 47, 1, R("steel", 4))
    cv.hline(0, 47, 2, R("steel", 2))
    cv.hline(0, 47, 3, R("asphalt", 1))

    # 3 riveted steel bulkhead plates (16px wide each, y=4..17)
    for p_i in range(3):
        ox = p_i * 16
        cv.fill_rect(ox, 4, 16, 14, R("steel", 2))
        cv.vline(ox, 4, 17, R("steel", 4))
        cv.vline(ox + 15, 4, 17, R("asphalt", 1))
        cv.hline(ox + 1, ox + 14, 4, R("steel", 3))
        cv.hline(ox + 1, ox + 14, 17, R("asphalt", 1))
        for rx in (2, 6, 10, 13):
            cv.set(ox + rx, 5, R("yellow", 3))
            cv.set(ox + rx, 16, R("yellow", 2))
        # Diagonal reinforcement rib
        cv.hline(ox + 3, ox + 12, 10, R("steel", 3))
        cv.hline(ox + 3, ox + 12, 11, R("asphalt", 1))

    # Brass manifold trim bar (y=18..20)
    cv.hline(0, 47, 18, R("yellow", 4))
    cv.hline(0, 47, 19, R("orange", 2))
    cv.hline(0, 47, 20, R("asphalt", 0))

    # Lower boiler room slotted warm vent wainscot (y=21..31)
    cv.fill_rect(0, 21, 48, 9, R("asphalt", 2))
    for bay in range(6):
        ox = bay * 8
        cv.vline(ox, 21, 29, R("steel", 3))
        cv.vline(ox + 7, 21, 29, R("asphalt", 0))
        for gx in (2, 4, 5):
            for gy in range(23, 28):
                cv.set(ox + gx, gy, R("orange", 3) if (gy >= 26 and bay % 2 == 1) else R("asphalt", 0))
    cv.hline(0, 47, 30, R("steel", 3))
    cv.hline(0, 47, 31, R("asphalt", 0))
    return cv.im


def gen_iwall_mahogany_pub() -> Image.Image:
    """sp-v2-iwall-mahogany-pub (48x32): Olive-gold Victorian damask upper + carved mahogany wainscot."""
    cv = Canvas(48, 32, R("midori", 2))
    # Carved mahogany & gilt crown cornice (y=0..3)
    cv.hline(0, 47, 0, R("darkwood", 1))
    cv.hline(0, 47, 1, R("cha", 5))
    for x in range(1, 48, 4):
        cv.set(x, 1, R("yellow", 4))
    cv.hline(0, 47, 2, R("wood", 2))
    cv.hline(0, 47, 3, R("darkwood", 2))

    # Victorian olive-emerald damask wallpaper (y=4..15, 8px repeat)
    for y in range(4, 16):
        for x in range(48):
            lx = x % 8
            ly = y - 4
            diamond = abs(lx - 3.5) + abs((ly % 6) - 2.5)
            if 1.6 <= diamond <= 2.6:
                c = R("moss", 3) if ((x + y) % 2 == 0) else R("midori", 3)
            elif diamond < 1.0:
                c = R("straw", 2)
            else:
                c = R("midori", 2) if ((x + y) % 3 != 0) else R("midori", 1)
            cv.set(x, y, c)

    # Polished brass & mahogany chair rail (y=16..18)
    cv.hline(0, 47, 16, R("yellow", 4))
    cv.hline(0, 47, 17, R("cha", 4))
    cv.hline(0, 47, 18, R("darkwood", 1))

    # 6 rich mahogany recessed wainscot panels (y=19..29)
    cv.fill_rect(0, 19, 48, 11, R("cha", 2))
    for p_i in range(6):
        ox = p_i * 8
        cv.vline(ox, 19, 29, R("cha", 4))
        cv.vline(ox + 7, 19, 29, R("darkwood", 2))
        cv.hline(ox + 2, ox + 5, 20, R("darkwood", 1))
        cv.vline(ox + 2, 20, 28, R("darkwood", 1))
        cv.hline(ox + 2, ox + 5, 28, R("cha", 4))
        cv.vline(ox + 5, 21, 28, R("cha", 4))
        for py in range(21, 28):
            for px in range(ox + 3, ox + 5):
                cv.set(px, py, R("brick", 2) if ((px + py) % 2 == 0) else R("cha", 3))
    cv.hline(0, 47, 30, R("cha", 3))
    cv.hline(0, 47, 31, R("darkwood", 0))
    return cv.im


def gen_iwall_brass_wainscot() -> Image.Image:
    """sp-v2-iwall-brass-wainscot (48x32): Cream parchment lab/workshop plaster + walnut & brass filigree dado."""
    cv = Canvas(48, 32, R("cream", 3))
    cv.hline(0, 47, 0, R("darkwood", 2))
    cv.hline(0, 47, 1, R("yellow", 3))
    cv.hline(0, 47, 2, R("wood", 3))
    cv.hline(0, 47, 3, R("cream", 1))

    # Calm warm parchment plaster with thin brass conduit pipe at y=6..7 (y=4..15)
    cv.fill_rect(0, 4, 48, 12, R("cream", 3))
    for sx, sy, ln, sc in (
        (3, 9, 5, R("cream", 4)), (18, 11, 4, R("cream", 2)),
        (31, 9, 6, R("cream", 4)), (41, 12, 5, R("cream", 2)),
    ):
        for dx in range(ln):
            cv.set((sx + dx) % 48, sy, sc)
    cv.hline(0, 47, 6, R("yellow", 4))
    cv.hline(0, 47, 7, R("straw", 2))
    for x in range(6, 48, 12):
        cv.set(x, 5, R("yellow", 3))
        cv.set(x, 8, R("cream", 1))

    # Walnut & brass dado rail (y=16..18)
    cv.hline(0, 47, 16, R("yellow", 4))
    cv.hline(0, 47, 17, R("wood", 4))
    cv.hline(0, 47, 18, R("darkwood", 2))

    # Walnut panels with inset brass corner filigree (y=19..29)
    cv.fill_rect(0, 19, 48, 11, R("wood", 3))
    for p_i in range(4):
        ox = p_i * 12
        cv.vline(ox, 19, 29, R("wood", 5))
        cv.vline(ox + 11, 19, 29, R("darkwood", 2))
        cv.stroke_rect(ox + 2, 20, 8, 9, R("straw", 3))
        cv.fill_rect(ox + 3, 21, 6, 7, R("wood", 2))
        cv.set(ox + 5, 24, R("yellow", 3))
        cv.set(ox + 6, 24, R("yellow", 2))
    cv.hline(0, 47, 30, R("wood", 4))
    cv.hline(0, 47, 31, R("darkwood", 1))
    return cv.im


def gen_iwall_airship_cabin() -> Image.Image:
    """sp-v2-iwall-airship-cabin (48x32): Teak bulkhead with 3 brass portholes + ribbed cabin wainscot."""
    cv = Canvas(48, 32, R("cedar", 2))
    cv.hline(0, 47, 0, R("darkwood", 1))
    cv.hline(0, 47, 1, R("yellow", 4))
    cv.hline(0, 47, 2, R("floorwood", 3))
    cv.hline(0, 47, 3, R("darkwood", 2))

    # Varnished teak upper cabin panels + 3 round brass sky portholes (y=4..16)
    for bay in range(3):
        ox = bay * 16
        cv.fill_rect(ox, 4, 16, 13, R("cedar", 3))
        cv.vline(ox, 4, 16, R("cedar", 4))
        cv.vline(ox + 15, 4, 16, R("wood", 2))
        for y in range(5, 16, 3):
            cv.hline(ox + 1, ox + 14, y, R("cedar", 2))
        # Round brass porthole centered at (ox+8, 10)
        cx, cy = ox + 8, 10
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d = math.hypot(dx, dy)
                if d > 4.3:
                    continue
                if d > 2.9:
                    cv.set(cx + dx, cy + dy, R("yellow", 4) if (dx + dy) <= 0 else R("orange", 2))
                else:
                    # Bright cloud/sky glass reflection
                    sky = R("glass", 6) if (dx + dy in (-1, 0)) else (R("glass", 5) if dy < 1 else R("glass", 3))
                    cv.set(cx + dx, cy + dy, sky)

    # Brass handrail (y=17..19)
    cv.hline(0, 47, 17, R("yellow", 5))
    cv.hline(0, 47, 18, R("yellow", 2))
    cv.hline(0, 47, 19, R("darkwood", 2))

    # Ribbed vertical teak cabin slatting lower (y=20..29)
    for x in range(48):
        m = x % 4
        col = R("floorwood", 3) if m == 0 else (R("cedar", 2) if m in (1, 2) else R("wood", 2))
        cv.vline(x, 20, 29, col)
    cv.hline(0, 47, 30, R("yellow", 3))
    cv.hline(0, 47, 31, R("darkwood", 1))
    return cv.im


def gen_iwall_clockwork_arch() -> Image.Image:
    """sp-v2-iwall-clockwork-arch (48x32): Dressed limestone & cast-iron arches w/ inset brass clockwork."""
    cv = Canvas(48, 32, R("stone", 3))
    cv.hline(0, 47, 0, R("tarmac", 1))
    cv.hline(0, 47, 1, R("stone", 5))
    cv.hline(0, 47, 2, R("stone", 3))
    cv.hline(0, 47, 3, R("tarmac", 2))

    # 3 cast-iron & brass clockwork blind arches across 48px (16px each, y=4..19)
    for bay in range(3):
        ox = bay * 16
        cv.fill_rect(ox, 4, 16, 16, R("stone", 4))
        # Stone pilasters at bay edges
        cv.vline(ox, 4, 19, R("stone", 5))
        cv.vline(ox + 1, 4, 19, R("stone", 3))
        cv.vline(ox + 14, 4, 19, R("stone", 3))
        cv.vline(ox + 15, 4, 19, R("pavement", 2))
        # Recessed dark iron arch niche (x=ox+3..ox+12, y=6..18)
        for py in range(6, 19):
            for px in range(ox + 3, ox + 13):
                dx = px - (ox + 7.5)
                dy = py - 10.0
                if py < 10 and math.hypot(dx, dy) > 5.0:
                    continue
                border = (py >= 10 and px in (ox + 3, ox + 12)) or (py < 10 and math.hypot(dx, dy) > 3.8)
                cv.set(px, py, R("steel", 2) if border else R("tarmac", 2))
        draw_gear(cv, ox + 8, 12, r=3, ramp="yellow")

    # Limestone & brass string course + ashlar plinth dado (y=20..31)
    cv.hline(0, 47, 20, R("yellow", 3))
    cv.hline(0, 47, 21, R("stone", 5))
    cv.hline(0, 47, 22, R("pavement", 2))
    for r_y, off in ((23, 0), (27, 6)):
        for bi in range(4):
            bx0 = off + bi * 12
            for dy in range(4):
                yp = r_y + dy
                if yp > 30:
                    break
                for dx in range(12):
                    xp = (bx0 + dx) % 48
                    if dy == 3 or dx == 11:
                        c = R("pavement", 2)
                    elif dy == 0:
                        c = R("stone", 5)
                    else:
                        c = R("stone", 3) if (bi % 2 == 0) else R("lane", 2)
                    cv.set(xp, yp, c)
    cv.hline(0, 47, 31, R("tarmac", 1))
    return cv.im


# ==============================================================================
# 3A. Boiler & Engine Room Objects (8)
# ==============================================================================

def gen_boiler_furnace_core() -> Image.Image:
    """sp-v2-in-boiler-furnace-core (3x3 = 48x48): Riveted cylindrical steam boiler + glowing firebox."""
    cv = Canvas(48, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 40, 42, 7)
    # Heavy brick & cast-iron plinth base (y=28..44)
    draw_box_34(cv, 4, 27, 40, 5, 13, "brick", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    # Riveted vertical steel boiler drum on top (x=8..39, y=4..32)
    draw_cylinder_v(cv, 8, 5, 32, 27, "steel", out_c=R("asphalt", 0), cap_h=8)
    # Brass boiler bands + rivets across drum
    for by in (13, 22):
        cv.hline(9, 38, by, R("yellow", 4))
        cv.hline(9, 38, by + 1, R("orange", 2))
        for rx in range(11, 38, 5):
            cv.set(rx, by, R("yellow", 5))
    # Twin copper steam risers emerging from top dome
    draw_pipe_v(cv, 15, 1, 7, thickness=3, ramp="orange")
    draw_pipe_v(cv, 29, 1, 7, thickness=3, ramp="orange")
    cv.hline(14, 32, 1, R("yellow", 4))
    # Pressure gauge cluster
    draw_gauge(cv, 24, 17, r=3)
    draw_valve_wheel(cv, 14, 18, r=2, ramp="red")
    draw_valve_wheel(cv, 34, 18, r=2, ramp="red")
    # Arched cast-iron firebox grate with glowing coal embers at front (x=15..32, y=31..43)
    cv.fill_rect(15, 31, 18, 12, R("asphalt", 0))
    cv.fill_rect(17, 33, 14, 9, R("orange", 3))
    cv.fill_rect(19, 35, 10, 6, R("yellow", 4))
    cv.fill_rect(21, 37, 6, 3, R("yellow", 5))
    # Vertical iron grate bars over fire
    for gx in range(18, 31, 3):
        cv.vline(gx, 33, 41, R("asphalt", 0))
    return cv.im


def gen_steam_turbine_dynamo() -> Image.Image:
    """sp-v2-in-steam-turbine-dynamo (4x3 = 64x48): Horizontal copper-wound dynamo & flywheel turbine."""
    cv = Canvas(64, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 39, 58, 8)
    # Heavy bolted steel bedplate (x=4..59, y=28..44)
    draw_box_34(cv, 4, 27, 56, 7, 11, "tarmac", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    for bx in range(8, 58, 8):
        cv.set(bx, 30, R("yellow", 4))
        cv.set(bx, 41, R("steel", 4))
    # Left: ribbed steel steam turbine casing (x=7..27, y=9..31)
    draw_box_34(cv, 7, 10, 20, 8, 13, "steel", out_c=R("asphalt", 0), top_idx=5, front_idx=3)
    for rx in range(10, 25, 3):
        cv.vline(rx, 12, 29, R("steel", 1))
        cv.vline(rx + 1, 12, 29, R("steel", 4))
    # Center: massive spoked brass flywheel (cx=33, cy=19, r=11)
    for dy in range(-11, 12):
        for dx in range(-5, 6):
            d = math.hypot(dx * 1.8, dy)
            if 8.5 <= d <= 11.2:
                cv.set(33 + dx, 20 + dy, R("yellow", 4) if (dx + dy) < 0 else R("orange", 2))
            elif d < 3.0:
                cv.set(33 + dx, 20 + dy, R("steel", 5) if dx <= 0 else R("steel", 2))
            elif dy in (-1, 0, 1) or dx == 0:
                cv.set(33 + dx, 20 + dy, R("yellow", 2))
    # Right: copper-coil dynamo stator & glowing electric commutator (x=40..57, y=10..31)
    draw_box_34(cv, 40, 11, 17, 7, 13, "orange", out_c=R("rooftile", 0), top_idx=4, front_idx=3)
    for cx_w in range(43, 55, 2):
        cv.vline(cx_w, 13, 28, R("yellow", 3))
    # Cyan voltaic indicator lamp on dynamo top
    cv.fill_rect(47, 7, 4, 4, R("glass", 5))
    cv.set(48, 8, R("white", 6))
    draw_pipe_h(cv, 10, 44, 6, thickness=3, ramp="orange")
    draw_gauge(cv, 17, 22, r=2)
    return cv.im


def gen_brass_pressure_manifold() -> Image.Image:
    """sp-v2-in-brass-pressure-manifold (3x2 = 48x32): Multi-pipe brass valve & gauge header rack."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Iron frame stand + top manifold header box (25%+ visible top plane)
    draw_box_34(cv, 4, 5, 40, 8, 17, "steel", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    # 4 vertical copper/brass distribution pipes across front
    for px_x, rmp in ((9, "orange"), (18, "yellow"), (27, "orange"), (36, "yellow")):
        draw_pipe_v(cv, px_x, 2, 29, thickness=3, ramp=rmp)
    draw_pipe_h(cv, 5, 42, 8, thickness=3, ramp="yellow")
    draw_pipe_h(cv, 5, 42, 19, thickness=3, ramp="orange")
    # 3 pressure gauges + 3 red/green valve wheels
    for gx in (13, 24, 34):
        draw_gauge(cv, gx, 13, r=2)
    draw_valve_wheel(cv, 10, 22, r=2, ramp="red")
    draw_valve_wheel(cv, 24, 22, r=2, ramp="green")
    draw_valve_wheel(cv, 37, 22, r=2, ramp="red")
    return cv.im


def gen_coal_hopper_bin() -> Image.Image:
    """sp-v2-in-coal-hopper-bin (2x2 = 32x32): Riveted iron coal bunker brimming with anthracite lumps + shovel."""
    cv = Canvas(32, 32, TRANSPARENT)
    draw_shadow_base(cv, 2, 26, 28, 5)
    draw_box_34(cv, 3, 6, 24, 10, 14, "tarmac", out_c=R("asphalt", 0), top_idx=3, front_idx=2, recess_front=True)
    # Heaped anthracite coal mound on open top plane (x=5..24, y=4..14)
    for y in range(4, 15):
        for x in range(5, 25):
            if y == 4 and (x < 9 or x > 20):
                continue
            if y == 5 and (x < 7 or x > 22):
                continue
            h = hash2d(x, y, 71) % 6
            col = R("steel", 3) if h == 0 else (R("asphalt", 2) if h in (1, 2) else R("asphalt", 0))
            if (x, y) in ((12, 8), (18, 9)):
                col = R("orange", 3)  # warm ember fleck
            cv.set(x, y, col)
    # Brass corner rivets + coal chute door at lower front
    for rx in (5, 24):
        for ry in (17, 26):
            cv.set(rx, ry, R("yellow", 3))
    # Iron coal shovel leaning on right side (x=27..29, y=5..29)
    cv.vline(28, 5, 22, R("wood", 5))
    cv.hline(27, 29, 5, R("wood", 3))
    cv.fill_rect(26, 22, 4, 6, R("steel", 3))
    cv.stroke_rect(26, 22, 4, 6, R("asphalt", 0))
    return cv.im


def gen_vertical_piston_press() -> Image.Image:
    """sp-v2-in-vertical-piston-press (2x3 = 32x48): Twin-column hydraulic steam stamping press."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 2, 41, 28, 6)
    # Anvil base table (x=3..28, y=30..45)
    draw_box_34(cv, 3, 29, 26, 7, 9, "steel", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    # Hot brass workpiece on anvil top
    cv.fill_rect(11, 31, 10, 3, R("yellow", 4))
    cv.hline(12, 19, 31, R("yellow", 5))
    # Left & right cast-iron guide columns (x=5..8 and x=23..26, y=10..30)
    draw_pipe_v(cv, 5, 10, 31, thickness=4, ramp="steel")
    draw_pipe_v(cv, 23, 10, 31, thickness=4, ramp="steel")
    # Upper steam cylinder crown head (x=4..27, y=2..14)
    draw_box_34(cv, 4, 3, 24, 6, 7, "tarmac", out_c=R("asphalt", 0), top_idx=4, front_idx=3)
    # Polished steel central piston rod + heavy stamping ram (y=15..28)
    cv.fill_rect(14, 15, 4, 8, R("steel", 5))
    cv.vline(14, 15, 22, R("white", 5))
    cv.vline(17, 15, 22, R("steel", 2))
    draw_box_34(cv, 9, 22, 14, 3, 5, "orange", out_c=R("rooftile", 0), top_idx=4, front_idx=2)
    draw_gauge(cv, 16, 10, r=2)
    return cv.im


def gen_copper_condenser_vat() -> Image.Image:
    """sp-v2-in-copper-condenser-vat (2x3 = 32x48): Copper cooling coil condenser & sight-glass tank."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 41, 26, 6)
    # Iron tripod/pedestal base
    draw_box_34(cv, 4, 34, 24, 4, 7, "tarmac", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    # Tall polished copper cylindrical tank (x=5..26, y=5..36)
    draw_cylinder_v(cv, 5, 5, 22, 31, "orange", out_c=R("rooftile", 0), cap_h=8)
    # Helical brass cooling coils wrapping exterior
    for cy_band in (15, 21, 27):
        cv.hline(6, 25, cy_band, R("yellow", 4))
        cv.hline(6, 25, cy_band + 1, R("yellow", 1))
    # Glowing teal-cyan vertical sight glass window in front (x=14..17, y=13..31)
    cv.stroke_rect(13, 12, 6, 20, R("yellow", 3))
    cv.fill_rect(14, 13, 4, 18, R("teal", 3))
    cv.vline(15, 14, 30, R("teal", 5))
    cv.fill_rect(14, 13, 4, 4, R("glass", 2))
    draw_gauge(cv, 16, 8, r=2)
    return cv.im


def gen_valve_control_desk() -> Image.Image:
    """sp-v2-in-valve-control-desk (3x2 = 48x32): Sloped brass/steel engine-room telemetry & lever console."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Sloped top console cabinet (top_h=11 -> ~42% visible control deck!)
    draw_box_34(cv, 4, 4, 40, 11, 14, "steel", out_c=R("asphalt", 0), top_idx=4, front_idx=2, recess_front=True)
    # Brass instrument bezel plate on top plane (x=7..40, y=6..13)
    cv.fill_rect(7, 6, 34, 7, R("darkwood", 2))
    cv.stroke_rect(7, 6, 34, 7, R("yellow", 3))
    for gx in (12, 20, 28):
        draw_gauge(cv, gx, 9, r=2)
    # Brass throttle levers on right of deck (x=33..38)
    for lx, c_knob in ((34, R("red", 4)), (37, R("green", 4))):
        cv.vline(lx, 4, 11, R("yellow", 4))
        cv.fill_rect(lx - 1, 3, 2, 2, c_knob)
    # Front cabinet indicator lamps & brass ventilation louvers
    for lx, lc in ((11, R("green", 4)), (16, R("yellow", 4)), (21, R("red", 4))):
        cv.fill_rect(lx, 18, 3, 3, lc)
    for ly in (20, 22, 24):
        cv.hline(27, 38, ly, R("asphalt", 0))
    return cv.im


def gen_iron_catwalk_stairs() -> Image.Image:
    """sp-v2-in-iron-catwalk-stairs (2x3 = 32x48): Riveted iron & brass-handrail industrial stairs (up)."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 42, 26, 5)
    # Upper grated landing platform at north (y=2..14)
    draw_box_34(cv, 3, 3, 26, 9, 5, "tarmac", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    for gx in range(6, 26, 3):
        for gy in range(5, 10, 2):
            cv.set(gx, gy, R("asphalt", 1))
    # 7 stepped cast-iron diamond-tread stairs descending y=15..44
    for s_i in range(7):
        sy = 15 + s_i * 4
        cv.fill_rect(5, sy, 22, 3, R("steel", 3) if s_i % 2 == 0 else R("tarmac", 4))
        cv.hline(5, 26, sy, R("steel", 5))
        cv.hline(5, 26, sy + 3, R("asphalt", 0))
        cv.set(7, sy + 1, R("yellow", 3))
        cv.set(24, sy + 1, R("yellow", 3))
    # Left & right brass tubular handrails + iron stanchions (x=3..4 and x=27..28)
    for rx in (3, 27):
        cv.vline(rx, 2, 45, R("asphalt", 0))
        cv.vline(rx + 1, 2, 45, R("yellow", 4))
        cv.fill_rect(rx, 1, 3, 3, R("yellow", 5))
        cv.fill_rect(rx, 42, 3, 4, R("yellow", 4))
    return cv.im


# ==============================================================================
# 3B. Clockwork Workshop & Lab Objects (10)
# ==============================================================================

def gen_clockmaker_workbench() -> Image.Image:
    """sp-v2-in-clockmaker-workbench (3x2 = 48x32): Oak watchmaker bench w/ gears, loupe lamp & stool."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Heavy oak workbench (top_h=10, front_h=14)
    draw_box_34(cv, 3, 5, 42, 10, 14, "wood", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    # Green baize precision mat on benchtop (x=14..33, y=7..13)
    cv.fill_rect(14, 7, 20, 6, R("green", 2))
    cv.stroke_rect(14, 7, 20, 6, R("green", 1))
    # Scattered brass watch gears & pocketwatch case on mat
    draw_gear(cv, 19, 10, r=2, ramp="yellow")
    cv.fill_rect(25, 8, 5, 4, R("yellow", 4))
    cv.fill_rect(26, 9, 3, 2, R("cream", 6))
    # Brass gooseneck magnifying lamp on left (x=6..12, y=2..10)
    cv.fill_rect(6, 9, 4, 3, R("yellow", 3))
    cv.vline(7, 3, 9, R("yellow", 4))
    cv.hline(7, 11, 3, R("yellow", 4))
    cv.fill_rect(10, 4, 4, 3, R("yellow", 5))
    cv.hline(10, 13, 7, R("cream", 6))
    # Bench vise on right + drawer knobs + tucked round leather stool in front
    cv.fill_rect(37, 8, 5, 5, R("steel", 3))
    cv.hline(36, 43, 10, R("steel", 5))
    for dx in (10, 38):
        cv.stroke_rect(dx - 4, 18, 9, 5, R("darkwood", 1))
        cv.set(dx, 20, R("yellow", 4))
    # Tucked swivel stool at center front (x=20..27, y=20..30)
    cv.fill_rect(20, 20, 8, 4, R("brick", 4))
    cv.hline(21, 26, 20, R("brick", 5))
    cv.stroke_rect(19, 19, 10, 5, R("darkwood", 0))
    cv.vline(23, 24, 29, R("steel", 2))
    cv.vline(24, 24, 29, R("steel", 4))
    cv.hline(20, 27, 29, R("steel", 2))
    return cv.im


def gen_gear_lathe_machine() -> Image.Image:
    """sp-v2-in-gear-lathe-machine (3x2 = 48x32): Precision cast-iron & brass belt-driven gear lathe."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Cast-iron lathe bed & cabinet legs (x=4..43, y=13..29)
    draw_box_34(cv, 4, 13, 40, 6, 10, "tarmac", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    # Clear center under-arch between two cabinet pedestals
    cv.fill_rect(15, 22, 18, 7, TRANSPARENT)
    draw_shadow_base(cv, 15, 27, 18, 3)
    cv.hline(15, 32, 22, R("asphalt", 0))
    # Precision ground steel ways across bed top
    cv.hline(6, 41, 14, R("steel", 5))
    cv.hline(6, 41, 16, R("steel", 4))
    # Left headstock gearbox + brass chuck + spinning brass blank (x=6..26, y=5..15)
    draw_box_34(cv, 6, 5, 11, 4, 6, "midori", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    draw_gear(cv, 8, 10, r=3, ramp="yellow")
    cv.fill_rect(17, 8, 3, 6, R("steel", 4))
    # Brass cylinder workpiece & toolpost carriage + tailstock
    cv.fill_rect(20, 9, 12, 4, R("yellow", 4))
    cv.hline(20, 31, 9, R("yellow", 5))
    draw_box_34(cv, 23, 12, 7, 3, 4, "steel", out_c=R("asphalt", 0), top_idx=5, front_idx=3)
    draw_valve_wheel(cv, 26, 16, r=2, ramp="yellow")
    draw_box_34(cv, 34, 7, 8, 4, 5, "midori", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    draw_valve_wheel(cv, 42, 10, r=2, ramp="red")
    return cv.im


def gen_automaton_assembly_frame() -> Image.Image:
    """sp-v2-in-automaton-assembly-frame (2x3 = 32x48): Brass clockwork automaton torso on iron gantry."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 41, 26, 6)
    # Circular riveted steel gantry platform (x=4..27, y=33..45)
    draw_box_34(cv, 4, 33, 24, 6, 6, "steel", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    # Overhead steel gantry arch (x=4..27, y=3..34)
    cv.vline(5, 4, 34, R("asphalt", 0))
    cv.vline(6, 4, 34, R("steel", 4))
    cv.vline(25, 4, 34, R("steel", 4))
    cv.vline(26, 4, 34, R("asphalt", 0))
    cv.hline(5, 26, 3, R("asphalt", 0))
    cv.hline(6, 25, 4, R("steel", 5))
    cv.hline(6, 25, 5, R("yellow", 3))
    # Suspended brass clockwork automaton head & torso (x=10..21, y=9..33)
    # Chains from top beam
    cv.vline(12, 6, 12, R("steel", 3))
    cv.vline(19, 6, 12, R("steel", 3))
    # Automaton head (x=12..19, y=9..15) with glowing cyan optics
    draw_box_34(cv, 12, 9, 8, 3, 5, "yellow", out_c=R("yellow", 0), top_idx=4, front_idx=3)
    cv.set(14, 13, R("teal", 5))
    cv.set(17, 13, R("teal", 5))
    # Broad brass shoulder/chest chassis w/ visible heart gear + articulated arms
    draw_box_34(cv, 9, 17, 14, 4, 9, "yellow", out_c=R("yellow", 0), top_idx=4, front_idx=3)
    cv.fill_rect(13, 21, 6, 4, R("asphalt", 1))
    cv.set(15, 22, R("orange", 4))
    cv.set(16, 23, R("yellow", 5))
    # Articulated arms & pedestal waist column
    cv.fill_rect(7, 19, 2, 9, R("orange", 3))
    cv.fill_rect(23, 19, 2, 9, R("orange", 3))
    cv.fill_rect(13, 26, 6, 9, R("steel", 3))
    return cv.im


def gen_blueprint_drafting_table() -> Image.Image:
    """sp-v2-in-blueprint-drafting-table (3x2 = 48x32): Tilted oak drafting board w/ cyan airship blueprint."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Trestle oak drafting desk (large angled top plane y=4..17 -> 45% visible top!)
    draw_box_34(cv, 4, 4, 40, 13, 12, "cedar", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    # Large Prussian-blue cyanotype blueprint sheet pinned on top (x=8..35, y=6..15)
    cv.fill_rect(8, 6, 28, 9, R("blue", 2))
    cv.stroke_rect(8, 6, 28, 9, R("white", 5))
    # White schematic lines of an airship hull & gear diagram on blueprint
    cv.hline(12, 26, 10, R("white", 6))
    cv.hline(14, 24, 9, R("blue", 5))
    cv.hline(14, 24, 11, R("blue", 5))
    cv.stroke_rect(28, 8, 5, 5, R("white", 5))
    # Brass T-square & compass on right of board
    cv.vline(37, 6, 15, R("yellow", 4))
    cv.hline(35, 40, 7, R("yellow", 5))
    # Rolled blueprint tubes sticking out of side cubby at left front
    cv.fill_rect(7, 20, 8, 6, R("darkwood", 1))
    cv.fill_rect(8, 21, 3, 4, R("blue", 4))
    cv.fill_rect(12, 21, 2, 4, R("cream", 5))
    return cv.im


def gen_brass_orrery_globe() -> Image.Image:
    """sp-v2-in-brass-orrery-globe (2x2 = 32x32): Mechanical brass armillary & celestial planetarium."""
    cv = Canvas(32, 32, TRANSPARENT)
    draw_shadow_base(cv, 4, 26, 24, 5)
    # Octagonal mahogany & brass gear pedestal (x=6..25, y=19..29)
    draw_box_34(cv, 6, 19, 20, 4, 7, "cha", out_c=R("darkwood", 0), top_idx=4, front_idx=2)
    draw_gear(cv, 16, 21, r=3, ramp="yellow")
    # Outer brass meridian rings (cx=16, cy=11, r=9)
    for dy in range(-9, 10):
        for dx in range(-10, 11):
            d1 = math.hypot(dx, dy)
            d2 = math.hypot(dx * 0.9, dy * 1.7)
            if 7.8 <= d1 <= 9.2 or 7.6 <= d2 <= 8.8:
                cv.set(16 + dx, 11 + dy, R("yellow", 4) if (dx + dy) <= 0 else R("orange", 2))
    # Radiant golden sun core + orbiting azure/emerald planet spheres
    cv.fill_rect(14, 9, 4, 4, R("yellow", 5))
    cv.set(15, 10, R("white", 6))
    cv.fill_rect(9, 10, 3, 3, R("blue", 4))
    cv.set(9, 10, R("glass", 6))
    cv.fill_rect(20, 7, 3, 3, R("teal", 4))
    return cv.im


def gen_voltaic_coil_rack() -> Image.Image:
    """sp-v2-in-voltaic-coil_rack (2x3 = 32x48): Twin copper Tesla-voltaic coils & glowing arc spheres."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 2, 41, 28, 6)
    # Heavy slate & iron transformer cabinet base (x=3..28, y=27..45)
    draw_box_34(cv, 3, 27, 26, 6, 12, "tarmac", out_c=R("asphalt", 0), top_idx=4, front_idx=2, recess_front=True)
    draw_gauge(cv, 11, 37, r=2)
    draw_gauge(cv, 21, 37, r=2)
    # Twin copper-wound ceramic insulator columns (x=6..12 and x=19..25, y=10..29)
    for cx0 in (6, 19):
        for y in range(11, 29):
            rib = (y % 3 == 0)
            cv.hline(cx0, cx0 + 6, y, R("orange", 4) if rib else R("orange", 2))
            cv.set(cx0, y, R("rooftile", 0))
            cv.set(cx0 + 6, y, R("rooftile", 0))
            cv.set(cx0 + 2, y, R("yellow", 4) if rib else R("orange", 3))
        # Polished brass discharge terminal sphere at top (cy=7)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if math.hypot(dx, dy) <= 3.3:
                    cv.set(cx0 + 3 + dx, 7 + dy, R("yellow", 5) if (dx + dy) < 0 else R("yellow", 3))
    # Electric cyan plasma arc jumping between top spheres (x=12..19, y=6..8)
    for ax, ay in ((13, 7), (14, 6), (15, 7), (16, 8), (17, 6), (18, 7)):
        cv.set(ax, ay, R("white", 6))
        cv.set(ax, ay + 1, R("glass", 5))
    return cv.im


def gen_alchemical_glass_distiller() -> Image.Image:
    """sp-v2-in-alchemical-glass-distiller (3x2 = 48x32): Brass burner bench w/ glowing retorts & serpentine condenser."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Slate-topped walnut laboratory bench (x=3..44, y=12..29)
    draw_box_34(cv, 3, 12, 42, 7, 10, "wood", out_c=R("darkwood", 0), top_idx=4, front_idx=3)
    cv.fill_rect(5, 13, 38, 5, R("tarmac", 3))
    # Left: round boiling alembic flask over brass Bunsen burner (amber-gold reagent)
    cv.fill_rect(9, 14, 6, 3, R("yellow", 3))
    cv.set(11, 13, R("orange", 5))
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d = math.hypot(dx, dy)
            if d <= 4.2:
                if d > 3.1:
                    cv.set(12 + dx, 9 + dy, R("glass", 4))
                else:
                    cv.set(12 + dx, 9 + dy, R("orange", 4) if dy >= 0 else R("glass", 6))
    # Serpentine glass & copper distillation bridge across center (x=15..33, y=3..9)
    cv.hline(13, 34, 4, R("glass", 5))
    cv.hline(13, 34, 5, R("yellow", 3))
    for sx in (19, 23, 27):
        cv.vline(sx, 5, 13, R("glass", 5))
        cv.vline(sx + 1, 5, 13, R("teal", 4))
    # Right: tall graduated emerald-green receiving cylinder + vial rack
    cv.stroke_rect(32, 4, 7, 12, R("glass", 3))
    cv.fill_rect(33, 8, 5, 7, R("teal", 4))
    cv.vline(34, 5, 14, R("glass", 6))
    return cv.im


def gen_parts_pigeonhole_shelf() -> Image.Image:
    """sp-v2-in-parts-pigeonhole-shelf (3x3 = 48x48): Tall workshop oak cubby rack of brass gears & bins."""
    cv = Canvas(48, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 42, 42, 5)
    # Tall 3/4 workshop cabinet (visible top plane y=3..9 + 4 rows of 4 pigeonholes y=10..44)
    draw_box_34(cv, 4, 3, 40, 7, 35, "wood", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    # Crates & brass cylinders stored on top shelf plane
    draw_box_34(cv, 8, 1, 11, 3, 4, "cedar", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    cv.fill_rect(26, 2, 12, 4, R("yellow", 3))
    # 4 cols x 4 rows of pigeonhole cubbies filled with color-coded bins, copper coils & brass parts
    contents = [
        R("yellow", 4), R("orange", 4), R("teal", 4), R("steel", 5),
        R("orange", 3), R("yellow", 5), R("steel", 4), R("red", 3),
        R("steel", 4), R("teal", 3), R("yellow", 4), R("orange", 4),
        R("cedar", 4), R("cedar", 4), R("cedar", 4), R("cedar", 4),
    ]
    for r_i in range(4):
        cy0 = 12 + r_i * 8
        for c_i in range(4):
            cx0 = 7 + c_i * 9
            cv.fill_rect(cx0, cy0, 7, 6, R("darkwood", 1))
            cc = contents[r_i * 4 + c_i]
            cv.fill_rect(cx0 + 1, cy0 + 2, 5, 4, cc)
            cv.hline(cx0 + 1, cx0 + 5, cy0 + 2, R("white", 5) if r_i == 3 else cc)
            if r_i == 3:
                # Brass label pull on bottom row drawers
                cv.fill_rect(cx0 + 2, cy0 + 3, 3, 2, R("yellow", 4))
    return cv.im


def gen_tool_pegboard_cabinet() -> Image.Image:
    """sp-v2-in-tool-pegboard-cabinet (2x3 = 32x48): Iron & brass tool chest w/ wrenches & saws on pegboard."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 2, 42, 28, 5)
    # Upper pegboard frame (x=3..28, y=3..25)
    draw_box_34(cv, 3, 3, 26, 4, 19, "tarmac", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    cv.fill_rect(5, 8, 22, 16, R("asphalt", 2))
    # Hanging silhouettes: brass caliper, steel spanners, copper oilcan, handsaw
    cv.vline(8, 10, 21, R("steel", 5))
    cv.hline(7, 9, 10, R("steel", 5))
    cv.hline(7, 9, 21, R("steel", 4))
    cv.vline(13, 10, 19, R("steel", 4))
    cv.hline(12, 14, 10, R("steel", 5))
    # Brass gear square & caliper
    cv.stroke_rect(17, 10, 5, 6, R("yellow", 4))
    # Handsaw blade on right
    cv.fill_rect(23, 10, 3, 11, R("steel", 5))
    cv.fill_rect(22, 9, 4, 3, R("wood", 4))
    # Lower heavy red-enameled mechanics drawer chest (x=2..29, y=25..44)
    draw_box_34(cv, 2, 25, 28, 5, 15, "red", out_c=R("rooftile", 0), top_idx=4, front_idx=2)
    for dy_d in (31, 35, 39):
        cv.hline(5, 26, dy_d, R("rooftile", 0))
        cv.hline(8, 23, dy_d + 1, R("yellow", 4))
    return cv.im


def gen_battery_jar_bank() -> Image.Image:
    """sp-v2-in-battery-jar-bank (2x2 = 32x32): Crate of 4 glowing Leyden/voltaic glass acid jars w/ copper busbars."""
    cv = Canvas(32, 32, TRANSPARENT)
    draw_shadow_base(cv, 2, 26, 28, 5)
    # Wooden battery crate lower tray (x=3..28, y=14..29)
    draw_box_34(cv, 3, 14, 26, 6, 9, "wood", out_c=R("darkwood", 0), top_idx=4, front_idx=3)
    # 4 glass Leyden jars in 2x2 perspective grid (back pair y=4..15, front pair y=8..19)
    for row_y, jars_x in ((4, (6, 17)), (8, (8, 19))):
        for jx in jars_x:
            cv.stroke_rect(jx, row_y, 7, 11, R("glass", 2))
            cv.fill_rect(jx + 1, row_y + 1, 5, 3, R("yellow", 3))  # brass cap
            cv.fill_rect(jx + 1, row_y + 4, 5, 6, R("teal", 4))    # glowing electrolyte
            cv.vline(jx + 2, row_y + 4, row_y + 9, R("teal", 5))
            cv.set(jx + 3, row_y - 1, R("orange", 4))              # copper electrode post
    # Copper busbar linking the 4 terminals
    cv.hline(9, 22, 3, R("orange", 4))
    cv.hline(11, 22, 7, R("yellow", 4))
    return cv.im


# ==============================================================================
# 3C. Victorian Tavern & Inn Objects (12)
# ==============================================================================

def gen_mahogany_brass_bar() -> Image.Image:
    """sp-v2-in-mahogany-brass-bar (4x2 = 64x32): Polished mahogany pub counter w/ brass footrail & steins."""
    cv = Canvas(64, 32, TRANSPARENT)
    draw_shadow_base(cv, 2, 26, 60, 5)
    # Wide polished mahogany bar counter (top_h=10 -> 38% visible top plane, front_h=15)
    draw_box_34(cv, 3, 4, 58, 10, 15, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    # Brass gallery rim around top edge + beer drip mat + frothy mugs + brass beer engine pump
    cv.hline(5, 58, 5, R("yellow", 4))
    cv.fill_rect(14, 7, 16, 4, R("darkwood", 2))
    # 3 brass beer tap pulls at center-left
    for tx in (17, 21, 25):
        cv.vline(tx, 2, 8, R("yellow", 4))
        cv.fill_rect(tx - 1, 1, 2, 3, R("cream", 6))
    # Frothy glass beer steins on counter right
    for mx in (38, 44, 51):
        cv.fill_rect(mx, 6, 4, 5, R("orange", 4))
        cv.hline(mx, mx + 3, 5, R("white", 6))
        cv.hline(mx, mx + 3, 6, R("cream", 6))
    # Recessed front mahogany panels (5 bays) + gleaming brass footrail along bottom!
    for bi in range(5):
        bx = 6 + bi * 11
        cv.stroke_rect(bx, 16, 9, 9, R("darkwood", 1))
        cv.fill_rect(bx + 1, 17, 7, 7, R("brick", 2))
        cv.set(bx + 4, 20, R("yellow", 3))
    cv.hline(2, 61, 27, R("yellow", 5))
    cv.hline(2, 61, 28, R("orange", 2))
    return cv.im


def gen_brass_beer_tap_backbar() -> Image.Image:
    """sp-v2-in-brass-beer-tap-backbar (4x3 = 64x48): Ornate mirrored mahogany backbar, bottles & copper kegs."""
    cv = Canvas(64, 48, TRANSPARENT)
    draw_shadow_base(cv, 2, 42, 60, 5)
    # Upper cornice + 3 arched mirror & bottle bays (y=3..29)
    draw_box_34(cv, 3, 3, 58, 6, 25, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    # Brass steam pipes & pediment clock/crest at top
    draw_pipe_h(cv, 5, 58, 1, thickness=3, ramp="yellow")
    draw_gauge(cv, 32, 6, r=3)
    for bay in range(3):
        ox = 6 + bay * 18
        # Mirror / bottle shelf niche (w=15, h=16)
        cv.fill_rect(ox, 11, 15, 16, R("glass", 2) if bay == 1 else R("darkwood", 1))
        cv.stroke_rect(ox, 11, 15, 16, R("yellow", 3))
        if bay == 1:
            # Beveled pub mirror reflection + crystal decanter
            cv.vline(ox + 3, 13, 24, R("glass", 5))
            cv.vline(ox + 4, 13, 22, R("white", 5))
            cv.fill_rect(ox + 7, 20, 4, 6, R("orange", 4))
            cv.set(ox + 8, 19, R("white", 6))
        else:
            # 2 tiers of colorful apothecary/spirits bottles
            cv.hline(ox + 1, ox + 13, 19, R("cha", 4))
            cols = [R("green", 4), R("orange", 4), R("red", 3), R("teal", 4)]
            for r_y in (14, 21):
                for bi_b, bc in enumerate(cols):
                    cv.fill_rect(ox + 2 + bi_b * 3, r_y, 2, 5, bc)
                    cv.set(ox + 2 + bi_b * 3, r_y - 1, R("cream", 5))
    # Lower Credenza w/ 2 horizontal brass-hooped oak/copper ale casks (y=28..44)
    draw_box_34(cv, 2, 28, 60, 5, 12, "wood", out_c=R("darkwood", 0), top_idx=5, front_idx=2)
    for kx in (9, 41):
        cv.fill_rect(kx, 34, 14, 8, R("cedar", 3))
        cv.stroke_rect(kx, 34, 14, 8, R("darkwood", 0))
        cv.vline(kx + 3, 34, 41, R("yellow", 4))
        cv.vline(kx + 10, 34, 41, R("yellow", 4))
        cv.set(kx + 7, 38, R("yellow", 5))
    return cv.im


def gen_pub_round_table_set() -> Image.Image:
    """sp-v2-in-pub-round-table-set (3x3 = 48x48): Round oak tavern table w/ gas lantern, mugs & 4 stools."""
    cv = Canvas(48, 48, TRANSPARENT)
    draw_shadow_base(cv, 6, 36, 36, 8)
    # 4 round cushioned stools (N, W, E, S) around central table
    stools = [(20, 5), (4, 21), (36, 21), (20, 36)]
    for sx, sy in stools:
        draw_shadow_base(cv, sx, sy + 7, 8, 3)
        cv.fill_rect(sx + 1, sy + 4, 6, 5, R("wood", 2))
        for dy in range(5):
            for dx in range(8):
                if (dx in (0, 7)) and (dy in (0, 4)):
                    continue
                cv.set(sx + dx, sy + dy, R("red", 3) if 0 < dy < 4 else R("darkwood", 0))
        cv.hline(sx + 2, sx + 5, sy + 1, R("red", 4))

    # Central round 3/4 oak tabletop (cx=24, cy=22, rx=13, ry=10) + pedestal leg
    cv.fill_rect(21, 29, 6, 9, R("darkwood", 2))
    cv.hline(17, 30, 37, R("wood", 3))
    for dy in range(-10, 12):
        for dx in range(-13, 14):
            d = math.hypot(dx / 13.0, dy / 10.0)
            if d > 1.05:
                continue
            if d > 0.90:
                cv.set(24 + dx, 21 + dy, R("darkwood", 0) if dy >= 0 else R("wood", 2))
            elif dy >= 8:
                cv.set(24 + dx, 21 + dy, R("wood", 3))  # front apron rim
            else:
                cv.set(24 + dx, 21 + dy, R("cedar", 4) if (dx + dy) < -2 else R("wood", 5))
    # Warm brass gas table lamp at center + 2 frothy mugs + playing cards
    cv.fill_rect(22, 16, 4, 5, R("yellow", 4))
    cv.fill_rect(23, 14, 2, 3, R("yellow", 5))
    cv.set(23, 13, R("white", 6))
    cv.fill_rect(16, 20, 3, 4, R("orange", 4))
    cv.hline(16, 18, 19, R("white", 6))
    cv.fill_rect(29, 22, 3, 4, R("orange", 4))
    cv.hline(29, 31, 21, R("white", 6))
    return cv.im


def gen_leather_chesterfield_sofa() -> Image.Image:
    """sp-v2-in-leather-chesterfield-sofa (3x2 = 48x32): Button-tufted oxblood/cognac leather Chesterfield sofa."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Rolled leather backrest (x=4..43, y=5..15)
    draw_box_34(cv, 4, 5, 40, 5, 9, "cha", out_c=R("darkwood", 0), top_idx=6, front_idx=4)
    # Diamond button tufting across backrest
    for tx in range(9, 40, 6):
        cv.set(tx, 10, R("darkwood", 1))
        cv.set(tx + 3, 12, R("darkwood", 1))
        cv.set(tx, 9, R("cha", 6))
    # Rolled scroll armrests on left (x=3..9) & right (x=38..44), y=11..26
    for ax in (3, 38):
        draw_box_34(cv, ax, 11, 7, 5, 11, "cha", out_c=R("darkwood", 0), top_idx=6, front_idx=3)
        # Brass nailhead stud trim on front of scroll arm
        for ny in range(13, 24, 2):
            cv.set(ax + 3, ny, R("yellow", 4))
    # 3 plump seat cushions (x=10..37, y=14..23) + carved mahogany bun feet
    for ci in range(3):
        cx0 = 10 + ci * 9
        draw_box_34(cv, cx0, 14, 9, 5, 6, "brick", out_c=R("darkwood", 1), top_idx=4, front_idx=3)
    cv.fill_rect(5, 25, 38, 3, R("darkwood", 2))
    for fx in (6, 40):
        cv.fill_rect(fx, 27, 3, 3, R("wood", 3))
    return cv.im


def gen_victorian_canopy_bed() -> Image.Image:
    """sp-v2-in-victorian-canopy-bed (2x3 = 32x48): Brass & mahogany four-poster inn bed w/ emerald quilt."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 41, 26, 6)
    # Tall carved mahogany & brass headboard (x=4..27, y=3..17)
    draw_box_34(cv, 4, 3, 24, 4, 12, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    draw_gear(cv, 16, 10, r=3, ramp="yellow")
    # Mattress & emerald-velvet diamond quilt + gold trim (x=4..27, y=15..41)
    draw_box_34(cv, 4, 15, 24, 18, 9, "midori", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    # Crisp white pillows at north of mattress (y=15..20)
    cv.fill_rect(6, 15, 9, 5, R("cream", 6))
    cv.stroke_rect(6, 15, 9, 5, R("cream", 2))
    cv.fill_rect(17, 15, 9, 5, R("cream", 6))
    cv.stroke_rect(17, 15, 9, 5, R("cream", 2))
    # Folded burgundy throw blanket & brass footboard posts (y=34..45)
    cv.fill_rect(5, 29, 22, 4, R("red", 3))
    cv.hline(5, 26, 29, R("yellow", 4))
    for px_x in (4, 26):
        cv.vline(px_x, 2, 44, R("darkwood", 0))
        cv.vline(px_x + 1, 2, 44, R("yellow", 4))
        cv.fill_rect(px_x, 1, 3, 3, R("yellow", 5))
        cv.fill_rect(px_x, 32, 3, 13, R("yellow", 3))
    return cv.im


def gen_iron_frame_bunk_bed() -> Image.Image:
    """sp-v2-in-iron-frame-bunk-bed (2x3 = 32x48): Crew riveted iron & brass-knob double bunk bed + ladder."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 42, 26, 5)
    # Lower bunk mattress (y=27..41) + Upper bunk mattress (y=8..22)
    for by in (27, 8):
        draw_box_34(cv, 4, by, 24, 9, 6, "blue", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
        cv.fill_rect(6, by + 1, 8, 4, R("white", 5))
        cv.fill_rect(17, by + 1, 8, 4, R("white", 5))
        cv.hline(5, 26, by + 6, R("straw", 3))
    # 4 corner tubular cast-iron posts with brass ball finials
    for px_x in (3, 27):
        cv.vline(px_x, 3, 45, R("asphalt", 0))
        cv.vline(px_x + 1, 3, 45, R("steel", 4))
        cv.fill_rect(px_x, 2, 3, 3, R("yellow", 4))
    # Brass access ladder on right front (x=21..25, y=14..43)
    cv.vline(21, 14, 43, R("yellow", 4))
    cv.vline(25, 14, 43, R("yellow", 3))
    for ry in range(18, 42, 5):
        cv.hline(21, 25, ry, R("yellow", 5))
    return cv.im


def gen_cast_iron_potbelly_stove() -> Image.Image:
    """sp-v2-in-cast-iron-potbelly-stove (2x3 = 32x48): Ornate cast-iron parlor stove w/ stovepipe & warm grate."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 4, 40, 24, 6)
    # Slate hearth pad on floor (x=4..27, y=36..45)
    draw_box_34(cv, 4, 36, 24, 6, 4, "pavement", out_c=R("asphalt", 0), top_idx=3, front_idx=1)
    # Potbelly cast-iron body (x=8..23, y=16..39)
    draw_cylinder_v(cv, 8, 16, 16, 23, "asphalt", out_c=R("kuro", 0), cap_h=6)
    # Brass warming crown ring & copper kettle on stove top
    cv.hline(9, 22, 18, R("yellow", 4))
    cv.fill_rect(13, 13, 6, 4, R("orange", 4))
    cv.set(14, 12, R("yellow", 5))
    # Vertical stovepipe rising from rear to ceiling (x=14..18, y=1..14)
    draw_pipe_v(cv, 14, 1, 14, thickness=4, ramp="steel")
    # Glowing coal grate window in belly (x=12..19, y=25..32)
    cv.stroke_rect(11, 24, 10, 9, R("yellow", 3))
    cv.fill_rect(12, 25, 8, 7, R("orange", 4))
    cv.fill_rect(14, 27, 4, 4, R("yellow", 5))
    cv.vline(15, 25, 31, R("asphalt", 0))
    cv.vline(17, 25, 31, R("asphalt", 0))
    return cv.im


def gen_gramophone_horn_stand() -> Image.Image:
    """sp-v2-in-gramophone-horn-stand (1x2 = 16x32): Mahogany pedestal cabinet & Morning-Glory brass horn."""
    cv = Canvas(16, 32, TRANSPARENT)
    draw_shadow_base(cv, 2, 27, 12, 4)
    # Mahogany pedestal cabinet & turntable (x=3..12, y=16..29)
    draw_box_34(cv, 3, 16, 10, 4, 10, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    cv.hline(5, 10, 17, R("asphalt", 1))  # vinyl record disc
    cv.set(7, 17, R("red", 3))            # record center label
    cv.set(13, 20, R("yellow", 4))        # hand crank
    # Flared golden brass Morning-Glory horn (x=3..13, y=2..15)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = math.hypot(dx, dy)
            if d <= 5.2:
                if d > 3.8:
                    cv.set(8 + dx, 7 + dy, R("yellow", 5) if (dx + dy) <= 0 else R("orange", 3))
                elif d > 1.6:
                    cv.set(8 + dx, 7 + dy, R("yellow", 3) if dx < 0 else R("orange", 2))
                else:
                    cv.set(8 + dx, 7 + dy, R("yellow", 1))
    # Curved tonearm neck connecting horn to cabinet
    cv.vline(11, 11, 16, R("yellow", 4))
    return cv.im


def gen_grandfather_gear_clock() -> Image.Image:
    """sp-v2-in-grandfather-gear-clock (1x3 = 16x48): Tall Victorian mahogany clock w/ exposed brass gears & pendulum."""
    cv = Canvas(16, 48, TRANSPARENT)
    draw_shadow_base(cv, 2, 43, 12, 4)
    # Hood crown + waist case + plinth base
    draw_box_34(cv, 2, 3, 12, 4, 13, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    draw_box_34(cv, 3, 19, 10, 2, 17, "cha", out_c=R("darkwood", 0), top_idx=4, front_idx=3)
    draw_box_34(cv, 2, 36, 12, 2, 8, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=2)
    # Brass finials at top
    cv.set(3, 1, R("yellow", 5))
    cv.set(8, 0, R("yellow", 5))
    cv.set(12, 1, R("yellow", 5))
    # Illuminated cream & gold clock dial (cx=8, cy=11, r=4)
    draw_gauge(cv, 8, 11, r=3)
    # Glass pendulum window exposing brass pendulum bob & weights (x=5..10, y=22..34)
    cv.fill_rect(5, 22, 6, 12, R("darkwood", 1))
    cv.vline(8, 22, 31, R("yellow", 4))
    cv.fill_rect(7, 30, 3, 3, R("yellow", 5))
    cv.vline(6, 23, 28, R("orange", 3))
    return cv.im


def gen_oak_wardrobe_trunk() -> Image.Image:
    """sp-v2-in-oak-wardrobe-trunk (2x3 = 32x48): Upright brass-bound Victorian gentleman's wardrobe armoire."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 42, 26, 5)
    # Tall 3/4 oak & leather-bound wardrobe trunk (top_h=8, front_h=35)
    draw_box_34(cv, 4, 4, 24, 8, 34, "wood", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    # Brass corner brackets & horizontal steamer straps
    for sy in (5, 11, 22, 34, 40):
        for sx in (5, 6, 25, 26):
            cv.set(sx, sy, R("yellow", 4))
    # Double doors: left beveled mirror panel (x=7..14), right brass-latched drawer stack (x=17..24)
    cv.vline(15, 12, 40, R("darkwood", 0))
    cv.vline(16, 12, 40, R("wood", 5))
    cv.stroke_rect(7, 15, 7, 22, R("yellow", 3))
    cv.fill_rect(8, 16, 5, 20, R("glass", 4))
    cv.vline(9, 17, 33, R("glass", 6))
    for dy_d in (16, 23, 30):
        cv.stroke_rect(18, dy_d, 7, 6, R("darkwood", 1))
        cv.set(21, dy_d + 3, R("yellow", 4))
    return cv.im


def gen_luggage_steamer_stack() -> Image.Image:
    """sp-v2-in-luggage-steamer-stack (2x2 = 32x32): Brass-cornered leather steamer trunk + valise & hatbox."""
    cv = Canvas(32, 32, TRANSPARENT)
    draw_shadow_base(cv, 2, 26, 28, 5)
    # Bottom large leather & brass steamer trunk (x=3..28, y=14..29)
    draw_box_34(cv, 3, 14, 26, 6, 9, "cedar", out_c=R("darkwood", 0), top_idx=4, front_idx=2)
    # Leather straps & brass buckles
    for sx in (9, 21):
        cv.vline(sx, 14, 28, R("darkwood", 2))
        cv.vline(sx + 1, 14, 28, R("wood", 4))
        cv.fill_rect(sx, 21, 2, 3, R("yellow", 4))
    cv.fill_rect(14, 20, 4, 3, R("yellow", 5))  # center brass lockplate
    # Upper angled burgundy valise + round cream/brass hatbox (y=5..16)
    draw_box_34(cv, 5, 6, 13, 5, 6, "red", out_c=R("darkwood", 0), top_idx=3, front_idx=2)
    cv.fill_rect(9, 4, 5, 2, R("yellow", 4))
    draw_cylinder_v(cv, 19, 7, 9, 9, "cream", out_c=R("darkwood", 1), cap_h=4)
    cv.hline(20, 26, 11, R("red", 3))
    return cv.im


def gen_gas_chandelier_rug() -> Image.Image:
    """sp-v2-in-gas-chandelier-rug (3x3 = 48x48): Ornate Victorian crimson-teal-gold gear-medallion parlor rug."""
    cv = Canvas(48, 48, TRANSPARENT)
    # Tassel fringe along top & bottom edges (x=4..43, y=2 and y=45)
    for x in range(5, 43, 2):
        cv.set(x, 2, R("cream", 4))
        cv.set(x, 45, R("cream", 3))
    # Main woven rug body (x=3..44, y=3..44) — calm rich Victorian palette
    cv.fill_rect(3, 3, 42, 42, R("maple", 2))
    cv.stroke_rect(3, 3, 42, 42, R("darkwood", 2))
    cv.stroke_rect(5, 5, 38, 38, R("yellow", 3))
    cv.stroke_rect(7, 7, 34, 34, R("midori", 2))
    cv.fill_rect(8, 8, 32, 32, R("red", 2))
    # Corner brass scroll rosettes
    for cx, cy in ((11, 11), (36, 11), (11, 36), (36, 36)):
        cv.fill_rect(cx - 2, cy - 2, 4, 4, R("yellow", 3))
        cv.fill_rect(cx - 1, cy - 1, 2, 2, R("midori", 3))
    # Central warm gaslight glow + woven brass clockwork compass medallion (cx=24, cy=24)
    for dy in range(-10, 11):
        for dx in range(-10, 11):
            d = math.hypot(dx, dy)
            if d <= 9.5:
                if 7.2 <= d <= 9.0:
                    cv.set(24 + dx, 24 + dy, R("yellow", 3) if (dx + dy) % 2 == 0 else R("orange", 3))
                elif d < 7.2:
                    cv.set(24 + dx, 24 + dy, R("midori", 2) if d > 4.0 else R("yellow", 4))
    draw_gear(cv, 24, 24, r=4, ramp="yellow")
    return cv.im


# ==============================================================================
# 3D. Airship Cabin & Station Concourse Objects (6)
# ==============================================================================

def gen_airship_helm_wheel() -> Image.Image:
    """sp-v2-in-airship-helm-wheel (3x2 = 48x32): Brass binnacle compass, engine Chadburn telegraph & teak wheel."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 4, 26, 40, 5)
    # Raised teak & brass helm grating dais (x=5..42, y=19..29)
    draw_box_34(cv, 5, 19, 38, 6, 5, "cedar", out_c=R("darkwood", 0), top_idx=4, front_idx=2)
    # Center pedestal + spoked teak & brass ship's helm wheel (cx=24, cy=12, r=8)
    draw_box_34(cv, 20, 13, 8, 4, 9, "yellow", out_c=R("yellow", 0), top_idx=4, front_idx=3)
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            d = math.hypot(dx, dy)
            spoke = (dx == 0 or dy == 0 or abs(dx) == abs(dy))
            if 6.2 <= d <= 7.8:
                cv.set(24 + dx, 11 + dy, R("wood", 5) if (dx + dy) <= 0 else R("wood", 2))
            elif 7.8 < d <= 9.1 and spoke:
                cv.set(24 + dx, 11 + dy, R("yellow", 5))
            elif d < 6.2 and spoke:
                cv.set(24 + dx, 11 + dy, R("yellow", 4))
    cv.fill_rect(23, 10, 3, 3, R("yellow", 5))
    # Left: Chadburn brass engine-order telegraph (x=9..14, y=6..21)
    cv.vline(11, 12, 21, R("yellow", 4))
    cv.vline(12, 12, 21, R("orange", 2))
    draw_gauge(cv, 11, 9, r=3)
    # Right: Brass binnacle magnetic compass hood (x=33..39, y=8..21)
    draw_cylinder_v(cv, 33, 8, 7, 13, "yellow", out_c=R("yellow", 0), cap_h=4)
    cv.fill_rect(35, 10, 3, 3, R("teal", 5))
    return cv.im


def gen_navigation_chart_table() -> Image.Image:
    """sp-v2-in-navigation-chart-table (3x2 = 48x32): Airship captain's map table w/ parchment sky chart & sextant."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Wide teak & brass-cornered map chest table (top_h=12 -> 46% visible top!)
    draw_box_34(cv, 3, 4, 42, 12, 13, "wood", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    for bx in (4, 43):
        cv.set(bx, 5, R("yellow", 4))
        cv.set(bx, 15, R("yellow", 4))
    # Unrolled parchment sky-route chart weighted at corners (x=8..35, y=6..14)
    cv.fill_rect(8, 6, 28, 8, R("cream", 5))
    cv.stroke_rect(8, 6, 28, 8, R("cream", 2))
    # Continents, red airship route line & compass rose on map
    cv.fill_rect(11, 8, 6, 4, R("straw", 3))
    cv.fill_rect(24, 7, 7, 5, R("straw", 3))
    for rx, ry in ((14, 10), (17, 9), (20, 9), (23, 10), (26, 10)):
        cv.set(rx, ry, R("red", 3))
    # Golden sextant & brass spyglass on right side of table
    cv.fill_rect(37, 7, 5, 3, R("yellow", 4))
    cv.hline(36, 41, 12, R("yellow", 5))
    # Map drawer pulls along front
    for dy_d in (19, 23):
        cv.stroke_rect(8, dy_d, 14, 3, R("darkwood", 1))
        cv.stroke_rect(26, dy_d, 14, 3, R("darkwood", 1))
        cv.set(15, dy_d + 1, R("yellow", 4))
        cv.set(33, dy_d + 1, R("yellow", 4))
    return cv.im


def gen_brass_ticket_booth() -> Image.Image:
    """sp-v2-in-brass-ticket-booth (3x3 = 48x48): Ornate Victorian station mahogany & brass-grille ticket kiosk."""
    cv = Canvas(48, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 42, 42, 5)
    # Domed copper & brass roof canopy w/ station clock (x=4..43, y=2..14)
    draw_box_34(cv, 4, 4, 40, 7, 5, "midori", out_c=R("asphalt", 0), top_idx=4, front_idx=2)
    cv.hline(5, 42, 10, R("yellow", 4))
    draw_gauge(cv, 24, 6, r=3)
    # Glazed middle booth w/ brass teller bars & warm interior lamp glow (x=6..41, y=14..30)
    cv.fill_rect(6, 14, 36, 16, R("darkwood", 2))
    cv.stroke_rect(6, 14, 36, 16, R("darkwood", 0))
    # 3 arched teller windows
    for wi, wx in enumerate((9, 19, 31)):
        ww = 10 if wi == 1 else 8
        cv.fill_rect(wx, 16, ww, 13, R("orange", 4) if wi == 1 else R("yellow", 3))
        cv.stroke_rect(wx, 16, ww, 13, R("yellow", 4))
        for gx in range(wx + 2, wx + ww - 1, 2):
            cv.vline(gx, 17, 28, R("yellow", 2))
        if wi == 1:
            # Arched pass-through slot at bottom of center grille
            cv.fill_rect(wx + 3, 25, 4, 4, R("darkwood", 1))
    # Projecting marble & mahogany counter ledge + lower wainscot (x=4..43, y=29..44)
    draw_box_34(cv, 4, 29, 40, 4, 11, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    cv.hline(5, 42, 30, R("cream", 6))
    for bi in range(4):
        cv.stroke_rect(7 + bi * 9, 35, 7, 7, R("darkwood", 1))
    return cv.im


def gen_departure_flap_board() -> Image.Image:
    """sp-v2-in-departure-flap-board (3x2 = 48x32): Mechanical brass split-flap railway/airship timetable board."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 4, 27, 40, 4)
    # Cast-iron stanchion legs + top brass cornice (x=3..44, y=2..29)
    cv.fill_rect(6, 23, 3, 7, R("steel", 2))
    cv.fill_rect(39, 23, 3, 7, R("steel", 2))
    draw_box_34(cv, 3, 3, 42, 5, 19, "yellow", out_c=R("yellow", 0), top_idx=4, front_idx=2)
    draw_gauge(cv, 24, 5, r=2)
    # Dark slate split-flap matrix panel (x=6..41, y=9..23)
    cv.fill_rect(6, 9, 36, 14, R("asphalt", 0))
    for r_y in (11, 14, 17, 20):
        # Destination flap tiles + departure time + green/amber status indicator
        for cx in range(8, 28, 3):
            cv.hline(cx, cx + 1, r_y, R("cream", 5))
        for tx in (30, 33):
            cv.hline(tx, tx + 1, r_y, R("yellow", 5))
        status_c = R("green", 4) if r_y in (11, 14) else (R("orange", 4) if r_y == 17 else R("red", 4))
        cv.fill_rect(37, r_y, 3, 2, status_c)
    return cv.im


def gen_station_oak_bench() -> Image.Image:
    """sp-v2-in-station-oak-bench (3x2 = 48x32): Double-slatted Victorian railway concourse bench w/ iron arms."""
    cv = Canvas(48, 32, TRANSPARENT)
    draw_shadow_base(cv, 3, 26, 42, 5)
    # Slatted warm oak backrest (x=4..43, y=6..16) + brass station crest at center top
    draw_box_34(cv, 4, 6, 40, 4, 8, "wood", out_c=R("darkwood", 0), top_idx=5, front_idx=4)
    cv.hline(6, 41, 11, R("darkwood", 1))
    cv.hline(6, 41, 14, R("darkwood", 1))
    cv.fill_rect(22, 5, 4, 3, R("yellow", 4))
    # Deep 3/4 slatted oak seat (x=4..43, y=16..24)
    draw_box_34(cv, 4, 16, 40, 6, 4, "cedar", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    cv.hline(6, 41, 18, R("wood", 3))
    cv.hline(6, 41, 20, R("wood", 3))
    # Ornate wrought-iron & brass scroll armrests/legs at ends and center (x=4, 23, 42)
    for lx in (4, 23, 42):
        cv.fill_rect(lx, 13, 2, 16, R("asphalt", 1))
        cv.set(lx, 13, R("yellow", 4))
        cv.set(lx + 1, 28, R("steel", 3))
    return cv.im


def gen_pneumatic_tube_terminal() -> Image.Image:
    """sp-v2-in-pneumatic-tube-terminal (2x3 = 32x48): Brass pneumatic dispatch tubes, glass chute & basket."""
    cv = Canvas(32, 48, TRANSPARENT)
    draw_shadow_base(cv, 3, 42, 26, 5)
    # Twin overhead brass pneumatic pipes descending from ceiling (x=8..11 and x=20..23, y=0..25)
    draw_pipe_v(cv, 8, 0, 26, thickness=4, ramp="yellow")
    draw_pipe_v(cv, 20, 0, 26, thickness=4, ramp="orange")
    # Glass airlock inspection chambers mid-tube (y=11..19) showing brass message canister inside!
    for gx in (8, 20):
        cv.stroke_rect(gx, 11, 4, 9, R("yellow", 4))
        cv.fill_rect(gx + 1, 12, 2, 7, R("glass", 5))
    cv.fill_rect(9, 14, 2, 4, R("orange", 4))  # canister in left tube
    # Mahogany & brass dispatch desk + wire receiving basket at bottom (x=3..28, y=25..44)
    draw_box_34(cv, 3, 25, 26, 7, 13, "cha", out_c=R("darkwood", 0), top_idx=5, front_idx=3)
    draw_gauge(cv, 16, 22, r=2)
    # Brass wire receiving basket w/ canisters on desk top
    cv.stroke_rect(11, 26, 10, 5, R("yellow", 4))
    cv.fill_rect(13, 27, 3, 3, R("orange", 4))
    cv.fill_rect(17, 27, 2, 3, R("cream", 6))
    return cv.im


# ==============================================================================
# 3E. RoomSpec Partition Doors (2 -> Total 38 RoomSpec Objects!)
# ==============================================================================

def gen_door_brass_arch() -> Image.Image:
    """sp-v2-in-door-brass-arch (1x3 = 16x48): North-south riveted iron & brass arch indoor doorway."""
    cv = Canvas(16, 48, TRANSPARENT)
    c_rim = R("asphalt", 0)
    c_dk = R("tarmac", 1)
    c_st = R("steel", 3)
    c_br_hi = R("yellow", 4)
    c_br_md = R("yellow", 2)

    # y=0..10: Wall-top cap jamb extensions on left (0..2) & right (13..15)
    for y in range(0, 11):
        for x in (0, 1, 2):
            cv.set(x, y, c_rim if x == 0 else (c_br_hi if x == 1 else c_st))
        for x in (13, 14, 15):
            cv.set(x, y, c_rim if x == 15 else (c_br_hi if x == 13 else c_st))
    # y=11..15: Riveted brass & iron lintel cap
    cv.hline(0, 15, 11, c_rim)
    cv.hline(0, 15, 12, c_br_hi)
    cv.hline(0, 15, 13, c_st)
    for rx in (3, 7, 8, 12):
        cv.set(rx, 13, R("yellow", 5))
    cv.hline(0, 15, 14, c_dk)
    cv.hline(0, 15, 15, c_rim)

    # y=16..31: Rounded Steampunk brass arch & iron jambs
    arch_open = {19: (6, 9), 20: (5, 10), 21: (4, 11), 22: (3, 12)}
    for y in range(16, 32):
        if y <= 18:
            for x in range(16):
                cv.set(x, y, c_rim if x in (0, 15) else (c_br_hi if (y == 16 and 5 <= x <= 10) else c_st))
        elif y in arch_open:
            lo_x, hi_x = arch_open[y]
            for x in range(16):
                if lo_x < x < hi_x:
                    continue
                elif x in (lo_x, hi_x):
                    cv.set(x, y, c_rim)
                elif x in (lo_x - 1, hi_x + 1):
                    cv.set(x, y, c_br_hi)
                else:
                    cv.set(x, y, c_st if x not in (0, 15) else c_dk)
        else:
            for x in (0, 1, 2):
                cv.set(x, y, c_dk if x == 0 else (c_br_hi if x == 1 else c_rim))
            for x in (13, 14, 15):
                cv.set(x, y, c_rim if x == 13 else (c_br_md if x == 14 else c_dk))

    # y=32..47: Jamb plinth bases + walkable diamond-plate brass threshold sill
    for y in range(32, 48):
        for x in (0, 1, 2):
            cv.set(x, y, c_rim if y == 47 else (c_br_hi if x == 1 else c_st))
        for x in (13, 14, 15):
            cv.set(x, y, c_rim if y == 47 else (c_br_md if x == 14 else c_dk))
    cv.hline(3, 12, 43, c_dk)
    for x in range(3, 13):
        cv.set(x, 44, c_br_hi if x % 2 == 0 else c_st)
        cv.set(x, 45, c_st)
        cv.set(x, 46, c_dk)
        cv.set(x, 47, c_rim)
    return cv.im


def gen_sidedoor_brass() -> Image.Image:
    """sp-v2-in-sidedoor-brass (1x3 = 16x48): East-west partition wall open brass-capped jamb & threshold."""
    cv = Canvas(16, 48, TRANSPARENT)
    c_rim = R("asphalt", 0)
    c_st = R("steel", 3)
    c_br = R("yellow", 4)
    # Upper wall-end post cap (x=4..11, y=2..14)
    draw_box_34(cv, 4, 2, 8, 5, 8, "steel", out_c=c_rim, top_idx=4, front_idx=2)
    cv.hline(5, 10, 4, c_br)
    # Walkable vertical brass-inlaid stone threshold strip (x=5..10, y=15..44)
    for y in range(15, 45):
        cv.set(5, y, R("tarmac", 2))
        cv.set(6, y, c_br if y % 4 != 0 else R("yellow", 2))
        cv.set(7, y, c_st)
        cv.set(8, y, c_st)
        cv.set(9, y, R("yellow", 2))
        cv.set(10, y, R("tarmac", 1))
    # Lower partition wall stub cap at south end (x=4..11, y=41..47)
    draw_box_34(cv, 4, 41, 8, 3, 4, "steel", out_c=c_rim, top_idx=4, front_idx=2)
    return cv.im


def _write_json_atomic(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=str(path.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        tmp_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_path, path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def main() -> None:
    INDOOR_FLOORS_DIR.mkdir(parents=True, exist_ok=True)
    INDOOR_DIR.mkdir(parents=True, exist_ok=True)

    # 1) 8 Low-Contrast 64x64 Indoor Floors -> tiledata/steampunk-ogv2-v2/indoor_floors/
    floor_specs = [
        ("sp-v2-flr-oak-herringbone", "빅토리아 참나무 헤링본 마루", ["inn", "tavern", "workshop"], gen_flr_oak_herringbone),
        ("sp-v2-flr-boiler-ironplate", "보일러실 리벳 무쇠 다이아몬드 철판 바닥", ["boiler-room", "engine-room"], gen_flr_boiler_ironplate),
        ("sp-v2-flr-brass-inlay-stone", "황동 상감 정밀 석회암 바닥", ["lab", "engine-room"], gen_flr_brass_inlay_stone),
        ("sp-v2-flr-workshop-plank", "기름 먹인 태엽 공방 넓은 널마루", ["workshop", "tavern"], gen_flr_workshop_plank),
        ("sp-v2-flr-victorian-checker", "빅토리아 버프·점판암 체크 타일 바닥", ["lab", "inn"], gen_flr_victorian_checker),
        ("sp-v2-flr-velvet-pub-carpet", "빅토리아 선술집 버건디·청동 능직 카펫", ["tavern", "inn"], gen_flr_velvet_pub_carpet),
        ("sp-v2-flr-airship-teak", "비행정 선실 코킹 티크 갑판 마루", ["inn", "workshop"], gen_flr_airship_teak),
        ("sp-v2-flr-station-terrazzo", "중앙역 대합실 연마 테라조 슬래브 바닥", ["engine-room", "lab"], gen_flr_station_terrazzo),
    ]

    floor_entries = []
    for fid, ko_name, rooms, fn in floor_specs:
        im = fn()
        out_path = save_png(im, f"{fid}.png", out_dir=INDOOR_FLOORS_DIR)
        rep = verify_sprite(
            out_path,
            ALLOWED_RGB,
            forbid_pure_black=True,
            max_oklab_dl=20.0,
            max_adj_dl=3.2,
        )
        if not rep.ok:
            raise RuntimeError(f"Indoor floor {fid} failed low-contrast check: {rep.errors}")
        print(
            f"[floor]  {fid:32s} 64x64 PASS dL={rep.oklab_dl_span:5.2f} "
            f"adj={rep.adj_oklab_dl:4.2f} colors={rep.unique_colors}"
        )
        floor_entries.append({
            "id": fid,
            "file": f"{fid}.png",
            "path": f"tiledata/steampunk-ogv2-v2/indoor_floors/{fid}.png",
            "ko": ko_name,
            "width": 64,
            "height": 64,
            "cols": 4,
            "rows": 4,
            "rooms": rooms,
            "oklabDlSpan": round(rep.oklab_dl_span, 2),
            "adjOklabDl": round(rep.adj_oklab_dl, 2),
            "pixelSha256": rep.pixel_sha256,
        })

    # 2) 6 x 48x32 3/4 Interior Wall Strips -> tiledata/steampunk-ogv2-v2/indoor/
    wall_specs = [
        ("sp-v2-iwall-brick-pipe", "구리 증기 배관 적벽돌 공장 내벽", ["workshop", "boiler-room"], gen_iwall_brick_pipe),
        ("sp-v2-iwall-riveted-boiler", "리벳 강철 격벽·화구 환기구 보일러 내벽", ["boiler-room", "engine-room"], gen_iwall_riveted_boiler),
        ("sp-v2-iwall-mahogany-pub", "올리브 다마스크 벽지·마호가니 선술집 내벽", ["tavern", "inn"], gen_iwall_mahogany_pub),
        ("sp-v2-iwall-brass-wainscot", "양피지 회벽·황동 상감 호두나무 연구실 내벽", ["lab", "workshop"], gen_iwall_brass_wainscot),
        ("sp-v2-iwall-airship-cabin", "황동 현창 티크 비행정 선실 내벽", ["inn", "workshop"], gen_iwall_airship_cabin),
        ("sp-v2-iwall-clockwork-arch", "석회암·무쇠 아치 태엽 부조 기관실 내벽", ["engine-room", "lab"], gen_iwall_clockwork_arch),
    ]

    wall_entries = []
    for wid, ko_name, rooms, fn in wall_specs:
        im = fn()
        out_path = save_png(im, f"{wid}.png", out_dir=INDOOR_DIR)
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok or (rep.width, rep.height) != (48, 32) or rep.opaque_pixels != 48 * 32:
            raise RuntimeError(f"Wall {wid} failed verification: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} errors={rep.errors}")
        print(f"[wall]   {wid:32s} 48x32 PASS colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:5.2f}")
        wall_entries.append({
            "id": wid,
            "file": f"{wid}.png",
            "path": f"tiledata/steampunk-ogv2-v2/indoor/{wid}.png",
            "ko": ko_name,
            "width": 48,
            "height": 32,
            "cols": 3,
            "rows": 2,
            "passage": "blocked",
            "rooms": rooms,
            "pixelSha256": rep.pixel_sha256,
        })

    # 3) 38 Rich 3/4 Steampunk RoomSpec Interior Objects (36 room furniture/machines + 2 RoomSpec doors)
    # Tuple: (id, ko, tw, th, kind, rspec_h, rspec_up, category, rooms, use, fn)
    object_specs = [
        # Boiler & Engine Room (8)
        ("sp-v2-in-boiler-furnace-core", "리벳 증기 보일러 화로 코어", 3, 3, "wall", 2, 16, "sp-boiler", ["boiler-room", "engine-room"], ["light"], gen_boiler_furnace_core),
        ("sp-v2-in-steam-turbine-dynamo", "구리 코일 증기 터빈 발전기", 4, 3, "floor", 2, 16, "sp-boiler", ["engine-room", "boiler-room"], ["search"], gen_steam_turbine_dynamo),
        ("sp-v2-in-brass-pressure-manifold", "황동 다중 압력 밸브 매니폴드", 3, 2, "wall", 1, 16, "sp-boiler", ["boiler-room", "engine-room"], ["search"], gen_brass_pressure_manifold),
        ("sp-v2-in-coal-hopper-bin", "무연탄 리벳 석탄 호퍼함과 삽", 2, 2, "floor", 1, 16, "sp-boiler", ["boiler-room"], ["search"], gen_coal_hopper_bin),
        ("sp-v2-in-vertical-piston-press", "수직 증기 유압 단조 프레스", 2, 3, "floor", 1, 32, "sp-boiler", ["engine-room", "workshop"], ["search"], gen_vertical_piston_press),
        ("sp-v2-in-copper-condenser-vat", "구리 냉각 코일 응축 수조", 2, 3, "wall", 1, 32, "sp-boiler", ["boiler-room", "lab"], ["search"], gen_copper_condenser_vat),
        ("sp-v2-in-valve-control-desk", "황동 계기판·레버 기관 제어 콘솔", 3, 2, "floor", 1, 16, "sp-boiler", ["engine-room", "boiler-room"], ["read"], gen_valve_control_desk),
        ("sp-v2-in-iron-catwalk-stairs", "리벳 철제 캣워크 오르막 계단", 2, 3, "flat", 3, 0, "sp-boiler", ["boiler-room", "engine-room"], ["walk"], gen_iron_catwalk_stairs),
        # Clockwork Workshop & Lab (10)
        ("sp-v2-in-clockmaker-workbench", "확대경 램프 시계공 정밀 작업대", 3, 2, "floor", 1, 16, "sp-workshop", ["workshop"], ["sit", "open"], gen_clockmaker_workbench),
        ("sp-v2-in-gear-lathe-machine", "주철·황동 벨트 구동 기어 선반", 3, 2, "floor", 1, 16, "sp-workshop", ["workshop", "engine-room"], ["search"], gen_gear_lathe_machine),
        ("sp-v2-in-automaton-assembly-frame", "태엽 오토마톤 조립 갠트리 프레임", 2, 3, "floor", 1, 32, "sp-workshop", ["workshop", "lab"], ["search"], gen_automaton_assembly_frame),
        ("sp-v2-in-blueprint-drafting-table", "비행정 청사진 경사 제도대", 3, 2, "floor", 1, 16, "sp-workshop", ["workshop", "lab"], ["read"], gen_blueprint_drafting_table),
        ("sp-v2-in-brass-orrery-globe", "황동 태엽 천문 혼천의 지구본", 2, 2, "floor", 1, 16, "sp-workshop", ["lab", "workshop"], ["read"], gen_brass_orrery_globe),
        ("sp-v2-in-voltaic-coil-rack", "쌍둥이 구리 볼타 아크 방전 코일", 2, 3, "wall", 1, 32, "sp-workshop", ["lab", "engine-room"], ["search"], gen_voltaic_coil_rack),
        ("sp-v2-in-alchemical-glass-distiller", "연금 유리 레토르트·구리 냉각 증류대", 3, 2, "floor", 1, 16, "sp-workshop", ["lab"], ["open", "search"], gen_alchemical_glass_distiller),
        ("sp-v2-in-parts-pigeonhole-shelf", "태엽 부품 다칸 분류 목제 선반장", 3, 3, "wall", 1, 32, "sp-workshop", ["workshop", "lab"], ["search"], gen_parts_pigeonhole_shelf),
        ("sp-v2-in-tool-pegboard-cabinet", "공구 걸이 타공판·적색 서랍 공구함", 2, 3, "wall", 1, 32, "sp-workshop", ["workshop", "boiler-room"], ["open", "search"], gen_tool_pegboard_cabinet),
        ("sp-v2-in-battery-jar-bank", "라이덴 유리 산성 전지 병 뱅크", 2, 2, "floor", 1, 16, "sp-workshop", ["lab", "engine-room"], ["search"], gen_battery_jar_bank),
        # Victorian Tavern & Inn (12)
        ("sp-v2-in-mahogany-brass-bar", "황동 발걸이 마호가니 선술집 바 카운터", 4, 2, "floor", 1, 16, "sp-tavern", ["tavern", "inn"], ["counter"], gen_mahogany_brass_bar),
        ("sp-v2-in-brass-beer-tap-backbar", "거울·양주병·구리 술통 백바 진열장", 4, 3, "wall", 1, 32, "sp-tavern", ["tavern"], ["search", "counter"], gen_brass_beer_tap_backbar),
        ("sp-v2-in-pub-round-table-set", "가스 등불과 맥주잔 원탁·스툴 세트", 3, 3, "floor", 2, 16, "sp-tavern", ["tavern", "inn"], ["sit"], gen_pub_round_table_set),
        ("sp-v2-in-leather-chesterfield-sofa", "단추 누빔 가죽 체스터필드 소파", 3, 2, "floor", 1, 16, "sp-tavern", ["inn", "tavern"], ["sit"], gen_leather_chesterfield_sofa),
        ("sp-v2-in-victorian-canopy-bed", "황동 기둥 에메랄드 누빔 사주 침대", 2, 3, "floor", 2, 16, "sp-tavern", ["inn"], ["sleep"], gen_victorian_canopy_bed),
        ("sp-v2-in-iron-frame-bunk-bed", "황동 사다리 철제 2층 선원 침대", 2, 3, "floor", 2, 16, "sp-tavern", ["inn"], ["sleep"], gen_iron_frame_bunk_bed),
        ("sp-v2-in-cast-iron-potbelly-stove", "주전자 얹은 주철 단지 난로", 2, 3, "wall", 1, 32, "sp-tavern", ["inn", "tavern", "workshop"], ["light"], gen_cast_iron_potbelly_stove),
        ("sp-v2-in-gramophone-horn-stand", "나팔꽃 황동 혼 축음기 스탠드", 1, 2, "floor", 1, 16, "sp-tavern", ["tavern", "inn"], ["light"], gen_gramophone_horn_stand),
        ("sp-v2-in-grandfather-gear-clock", "노출 태엽 진자 마호가니 괘종시계", 1, 3, "wall", 1, 32, "sp-tavern", ["inn", "workshop"], ["read"], gen_grandfather_gear_clock),
        ("sp-v2-in-oak-wardrobe-trunk", "거울 문짝 황동 장식 입식 옷장 트렁크", 2, 3, "wall", 1, 32, "sp-tavern", ["inn"], ["open", "search"], gen_oak_wardrobe_trunk),
        ("sp-v2-in-luggage-steamer-stack", "가죽 증기선 여행 트렁크·모자상자 더미", 2, 2, "floor", 1, 16, "sp-tavern", ["inn"], ["open", "search"], gen_luggage_steamer_stack),
        ("sp-v2-in-gas-chandelier-rug", "태엽 문장 진홍·청록 빅토리아 양탄자", 3, 3, "flat", 3, 0, "sp-tavern", ["inn", "tavern"], [], gen_gas_chandelier_rug),
        # Airship Cabin & Station Concourse (6)
        ("sp-v2-in-airship-helm-wheel", "황동 나침의·기관 전신기 비행정 조타륜", 3, 2, "floor", 1, 16, "sp-airship", ["engine-room", "workshop"], ["read"], gen_airship_helm_wheel),
        ("sp-v2-in-navigation-chart-table", "항로 양피지 해도·육분의 작전 탁자", 3, 2, "floor", 1, 16, "sp-airship", ["lab", "workshop"], ["read"], gen_navigation_chart_table),
        ("sp-v2-in-brass-ticket-booth", "구리 돔 시계 황동 창살 매표소 부스", 3, 3, "wall", 2, 16, "sp-airship", ["inn", "tavern"], ["counter"], gen_brass_ticket_booth),
        ("sp-v2-in-departure-flap-board", "황동 기계식 플랩 출발 시각 안내판", 3, 2, "wall", 1, 16, "sp-airship", ["engine-room", "inn"], ["read"], gen_departure_flap_board),
        ("sp-v2-in-station-oak-bench", "주철 팔걸이 대합실 참나무 긴 벤치", 3, 2, "floor", 1, 16, "sp-airship", ["inn", "tavern"], ["sit"], gen_station_oak_bench),
        ("sp-v2-in-pneumatic-tube-terminal", "황동 기송관 캡슐 우편 수신 단말대", 2, 3, "wall", 1, 32, "sp-airship", ["lab", "workshop"], ["search"], gen_pneumatic_tube_terminal),
        # RoomSpec Partition Doors (2 -> brings RoomSpec objects to 38)
        ("sp-v2-in-door-brass-arch", "리벳 강철·황동 아치 실내 통로문", 1, 3, "door", 0, 0, "sp-door", ["workshop", "boiler-room", "engine-room", "lab", "inn", "tavern"], ["walk"], gen_door_brass_arch),
        ("sp-v2-in-sidedoor-brass", "황동 문목 옆 칸막이 트인 통로", 1, 3, "sidedoor", 0, 0, "sp-door", ["workshop", "boiler-room", "engine-room", "lab", "inn", "tavern"], ["walk"], gen_sidedoor_brass),
    ]

    object_entries = []
    for oid, ko_name, tw, th, kind, rh, rup, cat, rooms, use_list, fn in object_specs:
        im = fn()
        exp_w, exp_h = tw * 16, th * 16
        out_path = save_png(im, f"{oid}.png", out_dir=INDOOR_DIR)
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok or (rep.width, rep.height) != (exp_w, exp_h):
            raise RuntimeError(f"Object {oid} failed verification: size={rep.width}x{rep.height} expected={exp_w}x{exp_h} errors={rep.errors}")
        is_walkable = kind in ("flat", "door", "sidedoor")
        block = [] if is_walkable else [[x, y] for y in range(max(0, th - rh), th) for x in range(tw)]
        stairs = "up" if oid == "sp-v2-in-iron-catwalk-stairs" else None
        print(f"[object] {oid:36s} {exp_w:2d}x{exp_h:<2d} ({tw}x{th}) PASS colors={rep.unique_colors:2d}")
        entry: dict[str, object] = {
            "id": oid,
            "file": f"{oid}.png",
            "path": f"tiledata/steampunk-ogv2-v2/indoor/{oid}.png",
            "ko": ko_name,
            "category": cat,
            "rooms": rooms,
            "tileW": tw,
            "tileH": th,
            "width": exp_w,
            "height": exp_h,
            "kind": kind,
            "w": tw,
            "h": rh,
            "up": rup,
            "surface": False,
            "use": use_list,
            "passage": "passable" if is_walkable else "solid",
            "block": block,
            "pixelSha256": rep.pixel_sha256,
        }
        if stairs:
            entry["stairs"] = stairs
        object_entries.append(entry)

    room_profiles = {
        "workshop": {
            "ko": "공방",
            "defaultFloor": "sp-v2-flr-workshop-plank",
            "altFloor": "sp-v2-flr-oak-herringbone",
            "defaultWall": "sp-v2-iwall-brick-pipe",
            "altWall": "sp-v2-iwall-brass-wainscot",
            "door": "sp-v2-in-door-brass-arch",
            "sidedoor": "sp-v2-in-sidedoor-brass",
        },
        "boiler-room": {
            "ko": "보일러실",
            "defaultFloor": "sp-v2-flr-boiler-ironplate",
            "altFloor": "sp-v2-flr-brass-inlay-stone",
            "defaultWall": "sp-v2-iwall-riveted-boiler",
            "altWall": "sp-v2-iwall-brick-pipe",
            "door": "sp-v2-in-door-brass-arch",
            "sidedoor": "sp-v2-in-sidedoor-brass",
        },
        "engine-room": {
            "ko": "기관실",
            "defaultFloor": "sp-v2-flr-boiler-ironplate",
            "altFloor": "sp-v2-flr-station-terrazzo",
            "defaultWall": "sp-v2-iwall-clockwork-arch",
            "altWall": "sp-v2-iwall-riveted-boiler",
            "door": "sp-v2-in-door-brass-arch",
            "sidedoor": "sp-v2-in-sidedoor-brass",
        },
        "lab": {
            "ko": "연구실",
            "defaultFloor": "sp-v2-flr-brass-inlay-stone",
            "altFloor": "sp-v2-flr-victorian-checker",
            "defaultWall": "sp-v2-iwall-brass-wainscot",
            "altWall": "sp-v2-iwall-clockwork-arch",
            "door": "sp-v2-in-door-brass-arch",
            "sidedoor": "sp-v2-in-sidedoor-brass",
        },
        "inn": {
            "ko": "여관",
            "defaultFloor": "sp-v2-flr-oak-herringbone",
            "altFloor": "sp-v2-flr-airship-teak",
            "defaultWall": "sp-v2-iwall-mahogany-pub",
            "altWall": "sp-v2-iwall-airship-cabin",
            "door": "sp-v2-in-door-brass-arch",
            "sidedoor": "sp-v2-in-sidedoor-brass",
        },
        "tavern": {
            "ko": "선술집",
            "defaultFloor": "sp-v2-flr-velvet-pub-carpet",
            "altFloor": "sp-v2-flr-oak-herringbone",
            "defaultWall": "sp-v2-iwall-mahogany-pub",
            "altWall": "sp-v2-iwall-brick-pipe",
            "door": "sp-v2-in-door-brass-arch",
            "sidedoor": "sp-v2-in-sidedoor-brass",
        },
    }

    manifest = {
        "schema": "steampunk-ogv2-v2-indoor/1",
        "palette": "harness/object-gen-v2/palettes/fable-city.json",
        "tileSize": 16,
        "counts": {
            "floors": len(floor_entries),
            "walls": len(wall_entries),
            "objects": len(object_entries),
            "furnitureAndProps": sum(1 for o in object_entries if o["kind"] not in ("door", "sidedoor")),
            "doors": sum(1 for o in object_entries if o["kind"] in ("door", "sidedoor")),
        },
        "rooms": room_profiles,
        "floors": floor_entries,
        "walls": wall_entries,
        "objects": object_entries,
    }
    _write_json_atomic(MANIFEST_PATH, manifest)
    print(
        f"Wrote {MANIFEST_PATH} ({len(floor_entries)} floors, {len(wall_entries)} walls, "
        f"{len(object_entries)} RoomSpec objects)"
    )


if __name__ == "__main__":
    main()
