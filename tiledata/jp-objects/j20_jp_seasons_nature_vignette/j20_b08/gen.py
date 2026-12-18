#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 batch j20_b08.

Batch j20_b08: Winter Snow Pine, Cedar, Glowing Kamakura Dome,
Yukidaruma Snowman, Yukiusagi Tray, Yukimi Lantern, Snow Red Bridge,
Icicle Eaves & Snow Footprint Decal (10 sprites).

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Rules: pv=0, av=0 (binary alpha 0 or 255), #000000=0px, 100% unmanned, true 3/4 top-down.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> RGBA:
    s = hx.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is forbidden"
    return (r, g, b, 255)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [_hex_to_rgba(c) for c in cols] for name, cols in raw["ramps"].items()}


R = load_ramps()


def _h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for crisp pixel-cluster texture."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return (int(r), int(g), int(b), int(a))
        return TRANSPARENT

    def is_opaque(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h and int(self.buf[y, x, 3]) == 255

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        if xa <= xb:
            self.buf[y, xa : xb + 1] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if ya <= yb:
            self.buf[ya : yb + 1, x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if thick <= 1:
                self.px(x, y, c)
            else:
                r = thick // 2
                for oy in range(-r, thick - r):
                    for ox in range(-r, thick - r):
                        self.px(x + ox, y + oy, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Winter Sculpting Helpers (Multi-cluster boughs, snow pillows, shadows)
# ---------------------------------------------------------------------------

def draw_ground_shadow(cv: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """2-tone crisp winter ground shadow shifted slightly bottom-right."""
    c_outer = R["pavement"][1]
    c_inner = R["pavement"][0]
    x0 = max(0, int(cx - rx - 2))
    x1 = min(cv.w - 1, int(cx + rx + 2))
    y0 = max(0, int(cy - ry - 2))
    y1 = min(cv.h - 1, int(cy + ry + 2))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            jag = ((_h2(x // 2, y, seed) % 10) - 5) * 0.03
            if d <= 0.72 + jag:
                cv.px(x, y, c_inner)
            elif d <= 1.0 + jag:
                cv.px(x, y, c_outer)


def draw_snow_mound(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int = 7,
    outline: bool = True,
) -> None:
    """3/4 winter snow drift mound with crisp top-left sun & cool blue-grey shadow."""
    cw = R["coolwhite"]
    wh = R["white"]
    x0 = max(0, int(cx - rx - 3))
    x1 = min(cv.w - 1, int(cx + rx + 3))
    y0 = max(0, int(cy - ry - 3))
    y1 = min(cv.h - 1, int(cy + ry + 3))
    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            lobe = 0.08 * math.sin((x - cx) * 0.55 + seed) + 0.05 * math.cos((y - cy) * 0.8)
            if nx * nx + ny * ny <= 1.0 + lobe:
                mask.add((x, y))
    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - cx) / max(1.0, rx)
        ny = (y - cy) / max(1.0, ry)
        if outline and is_edge:
            cv.px(x, y, cw[1] if (nx + ny < 0.1) else cw[0])
            continue
        lit = -0.55 * nx - 0.75 * ny + ((_h2(x // 2, y // 2, seed) % 7) - 3) * 0.035
        if lit > 0.30:
            cv.px(x, y, wh[6])
        elif lit > 0.08:
            cv.px(x, y, cw[5])
        elif lit > -0.18:
            cv.px(x, y, cw[4])
        elif lit > -0.42:
            cv.px(x, y, cw[3])
        else:
            cv.px(x, y, cw[2])


def draw_pine_pad_with_snow(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    snow_ratio: float = 0.62,
    dark_bias: int = 0,
    seed: int = 11,
    teal_tint: bool = False,
) -> None:
    """Sculpted multi-lobed evergreen bough pad crowned with a thick 3/4 white snow pillow."""
    fol = R["teal"] if teal_tint else R["foliage"]
    grn = R["green"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Sub-lobes prevent flat oval/lollipop geometry
    sub_lobes = [
        (cx - rx * 0.52, cy + ry * 0.14, rx * 0.54, ry * 0.78),
        (cx + rx * 0.50, cy + ry * 0.18, rx * 0.54, ry * 0.76),
        (cx - rx * 0.22, cy - ry * 0.16, rx * 0.58, ry * 0.80),
        (cx + rx * 0.22, cy - ry * 0.10, rx * 0.56, ry * 0.78),
        (cx, cy + ry * 0.24, rx * 0.64, ry * 0.72),
    ]

    x0 = max(0, int(cx - rx - 4))
    x1 = min(cv.w - 1, int(cx + rx + 4))
    y0 = max(0, int(cy - ry - 4))
    y1 = min(cv.h - 1, int(cy + ry + 5))

    needle_mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            inside = False
            for (lx, ly, lrx, lry) in sub_lobes:
                dx = (x - lx) / max(1.0, lrx)
                dy = (y - ly) / max(1.0, lry)
                tuft = ((_h2(x, y, seed) % 9) - 4) * 0.045
                if dx * dx + dy * dy <= 1.0 + tuft:
                    inside = True
                    break
            if inside:
                needle_mask.add((x, y))

    # Extra downward/outward 1-3px evergreen needle tufts on lower rim for lushness
    extra_tufts: set[tuple[int, int]] = set()
    for (x, y) in list(needle_mask):
        if y >= cy - 1 and (x, y + 1) not in needle_mask:
            h_t = _h2(x, y, seed + 3) % 5
            if h_t in (0, 1, 2):
                extra_tufts.add((x, y + 1))
                if h_t == 0:
                    extra_tufts.add((x, y + 2))
    needle_mask |= extra_tufts

    # Render rich evergreen needle cluster base
    for (x, y) in needle_mask:
        is_edge = any((x + dx, y + dy) not in needle_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - cx) / max(1.0, rx)
        ny = (y - cy) / max(1.0, ry)
        if is_edge:
            cv.px(x, y, fol[0])
            continue
        cl = ((_h2(x // 2, y // 2, seed + 5) % 5) - 2) * 0.16
        lit = -0.48 * nx - 0.42 * ny + cl - dark_bias * 0.20
        if teal_tint:
            if lit > 0.16:
                cv.px(x, y, grn[3])
            elif lit > -0.06:
                cv.px(x, y, fol[2])
            elif lit > -0.30:
                cv.px(x, y, grn[1])
            elif lit > -0.52:
                cv.px(x, y, fol[1])
            else:
                cv.px(x, y, fol[0])
        else:
            if lit > 0.16:
                cv.px(x, y, fol[4])
            elif lit > -0.04:
                cv.px(x, y, fol[3])
            elif lit > -0.26:
                cv.px(x, y, fol[2])
            elif lit > -0.48:
                cv.px(x, y, grn[1])
            else:
                cv.px(x, y, fol[1])

    # Sculpt plump 3/4 white snow pillow resting on upper portion of bough
    snow_lobes = [
        (cx - rx * 0.44, cy - ry * 0.18, rx * 0.47, ry * snow_ratio * 0.84),
        (cx + rx * 0.42, cy - ry * 0.12, rx * 0.46, ry * snow_ratio * 0.82),
        (cx - rx * 0.14, cy - ry * 0.36, rx * 0.54, ry * snow_ratio * 0.90),
        (cx + rx * 0.16, cy - ry * 0.30, rx * 0.51, ry * snow_ratio * 0.88),
    ]
    snow_mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            lip_wave = 0.85 * math.sin((x - cx) * 0.65 + seed) + 0.45 * math.cos((x + seed) * 1.1)
            max_snow_y = cy + ry * (snow_ratio - 0.44) + lip_wave
            if y > max_snow_y:
                continue
            for (lx, ly, lrx, lry) in snow_lobes:
                dx = (x - lx) / max(1.0, lrx)
                dy = (y - ly) / max(1.0, lry)
                if dx * dx + dy * dy <= 1.0:
                    snow_mask.add((x, y))
                    break

    for (x, y) in snow_mask:
        top_edge = (x, y - 1) not in snow_mask
        bot_edge = (x, y + 1) not in snow_mask
        left_edge = (x - 1, y) not in snow_mask
        right_edge = (x + 1, y) not in snow_mask
        nx = (x - cx) / max(1.0, rx)
        ny = (y - (cy - ry * 0.2)) / max(1.0, ry * snow_ratio)

        if top_edge or left_edge:
            # Crisp material-colored outer snow contour
            if (x, y - 1) not in needle_mask and top_edge:
                cv.px(x, y, cw[0] if nx > 0.25 else cw[1])
                continue
            if (x - 1, y) not in needle_mask and left_edge:
                cv.px(x, y, cw[1])
                continue
        if right_edge and (x + 1, y) not in needle_mask:
            cv.px(x, y, cw[0])
            continue
        if bot_edge:
            # Overhanging cool blue-grey snow lip casting shadow on needles below
            cv.px(x, y, cw[1] if nx > 0.15 or dark_bias > 0 else cw[2])
            if (x, y + 1) in needle_mask:
                cv.px(x, y + 1, fol[0])
            continue

        lit = -0.52 * nx - 0.72 * ny - dark_bias * 0.15 + ((_h2(x // 2, y // 2, seed + 17) % 5) - 2) * 0.04
        if lit > 0.26:
            cv.px(x, y, wh[6])
        elif lit > 0.06:
            cv.px(x, y, wh[5])
        elif lit > -0.14:
            cv.px(x, y, cw[5])
        elif lit > -0.34:
            cv.px(x, y, cw[4])
        else:
            cv.px(x, y, cw[3])


# ---------------------------------------------------------------------------
# 1. jp-j20-snow-pine-tree (48x64) — Winter Black Pine (Kuromatsu)
# ---------------------------------------------------------------------------

def gen_snow_pine_tree() -> Canvas:
    cv = Canvas(48, 64)
    dw = R["darkwood"]
    wd = R["wood"]

    # Ground shadow & root snow mounds
    draw_ground_shadow(cv, 25, 58, 15, 4.2, seed=10)
    draw_snow_mound(cv, 17, 57, 7.5, 3.0, seed=12)
    draw_snow_mound(cv, 31, 58, 8.0, 3.0, seed=13)

    # Back shaded evergreen pads first (for 3/4 depth & zero interior canopy pinholes)
    cv.ellipse(23, 25, 9.5, 7.5, R["foliage"][0])
    cv.ellipse(23, 24, 8.0, 6.0, R["foliage"][1])
    draw_pine_pad_with_snow(cv, 24, 21, 13.5, 7.0, snow_ratio=0.55, dark_bias=1, seed=21)
    draw_pine_pad_with_snow(cv, 12, 27, 9.5, 5.8, snow_ratio=0.58, dark_bias=1, seed=22)
    draw_pine_pad_with_snow(cv, 36, 28, 10.0, 5.8, snow_ratio=0.56, dark_bias=1, seed=23)

    # Sculpted S-curved gnarled Japanese black pine trunk & primary limbs
    trunk_pts = [
        (23, 58, 4.6),
        (22, 54, 3.8),
        (20, 49, 3.2),
        (20, 44, 3.0),
        (22, 39, 3.0),
        (24, 34, 2.8),
        (23, 28, 2.5),
        (22, 21, 2.2),
        (24, 15, 2.0),
    ]
    for i in range(len(trunk_pts) - 1):
        x0, y0, r0 = trunk_pts[i]
        x1, y1, r1 = trunk_pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rad = r0 + (r1 - r0) * t
            iy = int(round(cy))
            xa = int(round(cx - rad))
            xb = int(round(cx + rad))
            for x in range(xa, xb + 1):
                if x == xa:
                    cv.px(x, iy, dw[1])
                elif x == xb:
                    cv.px(x, iy, dw[0])
                else:
                    rel = (x - xa) / max(1, xb - xa)
                    plate = _h2(x, iy // 2, 31) % 4
                    if rel < 0.38:
                        cv.px(x, iy, wd[3] if plate > 0 else dw[3])
                    elif rel < 0.72:
                        cv.px(x, iy, dw[3] if plate > 1 else dw[2])
                    else:
                        cv.px(x, iy, dw[1])

    # Flared gnarled roots gripping the snow
    cv.line(20, 55, 15, 59, dw[1], thick=2)
    cv.line(19, 55, 16, 58, wd[3], thick=1)
    cv.line(25, 55, 30, 59, dw[0], thick=2)
    cv.line(24, 55, 28, 58, dw[2], thick=1)
    cv.line(22, 56, 22, 60, dw[1], thick=2)

    # Outstretched pine boughs (branches visible between snow pads!)
    cv.line(20, 43, 12, 39, dw[1], thick=2)
    cv.line(20, 42, 13, 38, wd[3], thick=1)
    cv.line(23, 41, 35, 41, dw[0], thick=2)
    cv.line(23, 40, 34, 40, dw[3], thick=1)
    cv.line(23, 31, 15, 22, dw[1], thick=2)
    cv.line(24, 30, 34, 24, dw[0], thick=2)

    # Little snow ridge settled along the upper crook of the lower-right branch
    cv.hline(26, 32, 39, R["coolwhite"][4])
    cv.hline(27, 31, 38, R["white"][6])

    # Mid & Front sculpted Niwaki pine cloud pads with crisp thick snow pillows
    draw_pine_pad_with_snow(cv, 12, 38, 9.5, 5.2, snow_ratio=0.64, dark_bias=0, seed=24)
    draw_pine_pad_with_snow(cv, 35, 40, 10.2, 5.2, snow_ratio=0.64, dark_bias=0, seed=25)
    draw_pine_pad_with_snow(cv, 24, 31, 10.8, 5.8, snow_ratio=0.62, dark_bias=0, seed=26)
    draw_pine_pad_with_snow(cv, 16, 16, 10.2, 5.8, snow_ratio=0.66, dark_bias=0, seed=27)
    draw_pine_pad_with_snow(cv, 31, 18, 9.8, 5.6, snow_ratio=0.64, dark_bias=0, seed=28)
    draw_pine_pad_with_snow(cv, 24, 10, 11.5, 6.2, snow_ratio=0.68, dark_bias=0, seed=29)

    # Small fresh fallen snow puffs around trunk base
    cv.hline(19, 21, 59, R["coolwhite"][4])
    cv.px(20, 58, R["white"][6])
    return cv


# ---------------------------------------------------------------------------
# 2. jp-j20-snow-cedar-tr (48x64) — Snow-Country Japanese Cedar (Sugi)
# ---------------------------------------------------------------------------

def gen_snow_cedar_tr() -> Canvas:
    cv = Canvas(48, 64)
    dw = R["darkwood"]
    br = R["brick"]
    wd = R["wood"]

    draw_ground_shadow(cv, 25, 58, 15.5, 4.2, seed=40)
    draw_snow_mound(cv, 17, 58, 7.5, 2.8, seed=41)
    draw_snow_mound(cv, 31, 58, 8.0, 2.8, seed=42)

    # Straight fibrous reddish-brown Sugi trunk + root buttresses
    for y in range(44, 60):
        flare = max(0.0, (y - 51) * 0.55)
        xa = int(round(20.5 - flare))
        xb = int(round(26.5 + flare))
        for x in range(xa, xb + 1):
            if x == xa:
                cv.px(x, y, dw[1])
            elif x == xb:
                cv.px(x, y, dw[0])
            else:
                rel = (x - xa) / max(1, xb - xa)
                stripe = (x + (y // 4)) % 3
                if rel < 0.35:
                    cv.px(x, y, wd[4] if stripe == 0 else br[2])
                elif rel < 0.68:
                    cv.px(x, y, br[2] if stripe != 1 else wd[2])
                else:
                    cv.px(x, y, br[1] if stripe == 0 else dw[2])

    # 5 ascending conical whorls of cedar boughs (bottom-to-top painter's order,
    # each tier built from multiple overlapping drooping bough clusters!)
    tiers = [
        # (cy, half_span, pad_rx, pad_ry, count, seed)
        (44, 14.0, 8.0, 6.2, 4, 51),
        (35, 11.5, 7.4, 5.8, 4, 58),
        (26, 9.0, 6.8, 5.5, 3, 65),
        (18, 6.2, 6.0, 5.0, 3, 72),
    ]
    for (cy, span, prx, pry, cnt, sd) in tiers:
        # Back-outer lobes first
        draw_pine_pad_with_snow(
            cv, 24 - span, cy - 1, prx, pry, snow_ratio=0.62, dark_bias=0, seed=sd, teal_tint=True
        )
        draw_pine_pad_with_snow(
            cv, 24 + span, cy - 1, prx, pry, snow_ratio=0.60, dark_bias=1, seed=sd + 1, teal_tint=True
        )
        if cnt == 4:
            draw_pine_pad_with_snow(
                cv, 24 - span * 0.42, cy + 1.5, prx * 1.02, pry, snow_ratio=0.65, dark_bias=0, seed=sd + 2, teal_tint=True
            )
            draw_pine_pad_with_snow(
                cv, 24 + span * 0.42, cy + 1.5, prx * 1.02, pry, snow_ratio=0.63, dark_bias=0, seed=sd + 3, teal_tint=True
            )
        else:
            draw_pine_pad_with_snow(
                cv, 24, cy + 1.5, prx * 1.12, pry, snow_ratio=0.66, dark_bias=0, seed=sd + 2, teal_tint=True
            )

    # Conical snowy crown peak at top (y=3..16)
    draw_pine_pad_with_snow(cv, 24, 11, 7.2, 5.2, snow_ratio=0.68, dark_bias=0, seed=80, teal_tint=True)
    draw_pine_pad_with_snow(cv, 24, 6.5, 4.6, 4.0, snow_ratio=0.72, dark_bias=0, seed=81, teal_tint=True)
    # Crisp pointed cedar tip dusted with bright white snow
    cv.vline(24, 3, 5, R["white"][6])
    cv.px(23, 4, R["white"][6])
    cv.px(25, 4, R["coolwhite"][3])
    cv.px(24, 2, R["coolwhite"][1])
    return cv


# ---------------------------------------------------------------------------
# 3. jp-j20-snow-sapling (32x48) — Snow-Dusted Park Pine Sapling
# ---------------------------------------------------------------------------

def gen_snow_sapling() -> Canvas:
    cv = Canvas(32, 48)
    pv = R["pavement"]
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["straw"]
    ms = R["moss"]

    # Ground shadow & neat square/round stone planter curb with snow mound
    draw_ground_shadow(cv, 17, 42, 10.5, 3.2, seed=90)
    # Stone curb ring (3/4 perspective planter base x=6..25, y=38..44)
    cv.rect(6, 39, 25, 43, pv[1])
    cv.rect(7, 38, 24, 41, pv[3])
    cv.hline(7, 24, 41, pv[5])
    cv.rect(7, 42, 24, 43, pv[2])
    cv.hline(7, 17, 38, pv[4])
    # Clean winter snow mound resting inside & over the curb
    draw_snow_mound(cv, 15.5, 39.2, 8.2, 2.8, seed=91)

    # Back tripod bamboo support pole
    cv.line(16, 27, 19, 39, ms[1], thick=1)

    # Slender young pine trunk
    for y in range(22, 40):
        cv.px(15, y, wd[3] if y % 3 != 0 else dw[3])
        cv.px(16, y, dw[2])
        if y > 35:
            cv.px(14, y, dw[2])
            cv.px(17, y, dw[1])

    # Traditional triangular bamboo winter brace (take-shichu) & straw binding
    cv.line(15, 27, 9, 39, ms[3], thick=1)
    cv.line(16, 27, 10, 39, ms[2], thick=1)
    cv.line(16, 27, 22, 39, ms[2], thick=1)
    cv.line(17, 27, 23, 39, ms[1], thick=1)
    # Horizontal bamboo crossbar
    cv.hline(11, 20, 33, st[3])
    cv.hline(11, 20, 34, ms[2])
    # Straw palm-rope knot at top junction
    cv.rect(14, 26, 17, 28, st[2])
    cv.px(15, 26, st[4])

    # Compact multi-clustered evergreen crown dusted with crisp snow pillows
    cv.ellipse(15.8, 17.5, 6.0, 5.0, R["foliage"][0])
    draw_pine_pad_with_snow(cv, 10.2, 21.5, 5.8, 4.4, snow_ratio=0.58, dark_bias=0, seed=92)
    draw_pine_pad_with_snow(cv, 21.2, 21.8, 5.8, 4.4, snow_ratio=0.56, dark_bias=1, seed=93)
    draw_pine_pad_with_snow(cv, 15.8, 22.8, 6.2, 4.3, snow_ratio=0.58, dark_bias=0, seed=94)
    draw_pine_pad_with_snow(cv, 12.2, 16.0, 5.8, 4.3, snow_ratio=0.60, dark_bias=0, seed=95)
    draw_pine_pad_with_snow(cv, 19.4, 16.4, 5.6, 4.3, snow_ratio=0.58, dark_bias=0, seed=96)
    draw_pine_pad_with_snow(cv, 15.8, 10.8, 6.0, 4.5, snow_ratio=0.64, dark_bias=0, seed=97)
    return cv


# ---------------------------------------------------------------------------
# 4. jp-j20-kamakura-dome (64x48) — Glowing Akita Kamakura Snow Hut
# ---------------------------------------------------------------------------

def gen_kamakura_dome() -> Canvas:
    cv = Canvas(64, 48)
    cw = R["coolwhite"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    st = R["straw"]
    tl = R["tile"]

    # Ground shadow & broad snow apron base
    draw_ground_shadow(cv, 33, 39, 27.5, 6.5, seed=101)
    draw_snow_mound(cv, 31.5, 38.0, 26.5, 6.0, seed=102)

    # Main 3/4 Domed Snow Igloo Body (x=7..56, y=4..39)
    cx, base_y = 31.5, 38.0
    rx, ry = 24.5, 33.0
    dome_mask: set[tuple[int, int]] = set()
    for y in range(3, 40):
        for x in range(6, 58):
            if y > base_y + 1.5 * math.sin((x - 6) * 0.12):
                continue
            nx = (x - cx) / rx
            # Slightly fuller upper shoulders (paraboloid/igloo dome) for strong 3/4 roof volume
            dy = (base_y - y) / ry
            if dy < 0:
                continue
            width_at_y = math.sqrt(max(0.0, 1.0 - (dy ** 1.75)))
            bump = 0.02 * math.sin(x * 0.45 + y * 0.3)
            if abs(nx) <= width_at_y + bump:
                dome_mask.add((x, y))

    for (x, y) in dome_mask:
        is_edge = any((x + dx, y + dy) not in dome_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - cx) / rx
        ny = (y - 18.0) / 20.0
        if is_edge and y < 37:
            cv.px(x, y, cw[1] if (nx < -0.15 and ny < 0.2) else cw[0])
            continue
        # Subtle packed-snow block/trowel patting texture
        pat = ((_h2(x // 3, y // 2, 108) % 7) - 3) * 0.032
        lit = -0.52 * nx - 0.58 * ny + pat
        if lit > 0.34:
            cv.px(x, y, wh[6])
        elif lit > 0.16:
            cv.px(x, y, wh[5])
        elif lit > -0.02:
            cv.px(x, y, cw[5])
        elif lit > -0.22:
            cv.px(x, y, cw[4])
        elif lit > -0.44:
            cv.px(x, y, cw[3])
        elif lit > -0.64:
            cv.px(x, y, cw[2])
        else:
            cv.px(x, y, cw[1])

    # Protruding 3/4 Arched Snow Portal Rim (shows thick 4px snow wall around doorway!)
    arch_cx, arch_by = 31.5, 38.0
    out_rx, out_ry = 12.5, 19.5
    in_rx, in_ry = 8.8, 15.5
    for y in range(17, 40):
        for x in range(18, 46):
            if y > arch_by + 1:
                continue
            dy = max(0.0, arch_by - y)
            onx = (x - arch_cx) / out_rx
            ony = dy / out_ry
            od = onx * onx + (ony ** 1.65)
            inx = (x - arch_cx) / in_rx
            iny = dy / in_ry
            idist = inx * inx + (iny ** 1.65)
            if idist <= 1.0:
                # Warm glowing interior cavern! (Unmanned candle altar inside)
                r_glow = math.hypot((x - 31.5) / 8.5, (y - 29.0) / 10.0)
                if r_glow < 0.38:
                    cv.px(x, y, yl[4])
                elif r_glow < 0.65:
                    cv.px(x, y, og[4])
                elif r_glow < 0.88:
                    cv.px(x, y, og[3])
                else:
                    cv.px(x, y, og[2] if y > 25 else og[1])
            elif od <= 1.0:
                # Thick sculpted snow archway lip (lit top-left, warm bounce light on inner arch wall!)
                if idist <= 1.24:
                    # Inner bevel of the snow tunnel catching warm candle glow
                    cv.px(x, y, cr[6] if x > arch_cx else cr[5])
                elif od >= 0.88:
                    cv.px(x, y, cw[1] if x < arch_cx else tl[2])
                else:
                    cv.px(x, y, wh[6] if (x - arch_cx + (y - 24) * 0.6) < 0 else cw[3])

    # Interior woven straw floor mat (mushiro) inside doorway (y=34..38, x=24..39)
    for y in range(34, 39):
        for x in range(24, 40):
            if abs(x - 31.5) <= 7.8:
                c = st[4] if (x + y) % 2 == 0 else og[4]
                if y == 34:
                    c = og[2]
                cv.px(x, y, c)

    # Interior Sculpted Snow Altar Shelf recessed at back of cavern (x=27..36, y=29..32) — 100% unmanned!
    cv.rect(27, 29, 36, 32, og[3])
    cv.hline(27, 36, 29, cr[6])
    cv.hline(27, 36, 30, cr[4])
    # Center miniature kagami-mochi rice cake offering on tiny wooden stand
    cv.hline(30, 33, 28, R["wood"][2])
    cv.hline(30, 33, 27, wh[6])
    cv.hline(31, 32, 26, wh[6])
    cv.px(31, 25, og[4])  # tiny mikan orange on top!
    # Two flickering altar candles flanking the mochi (left x=28, right x=35)
    for cx_c in (28, 35):
        cv.vline(cx_c, 26, 28, cr[6])
        cv.px(cx_c, 25, yl[5])
        cv.px(cx_c, 24, og[4])

    # Warm golden light pool spilling forward out of doorway onto the snow apron!
    for y in range(38, 44):
        spread = 7.5 + (y - 38) * 0.9
        for x in range(int(31.5 - spread), int(31.5 + spread) + 1):
            d = abs(x - 31.5) / spread + (y - 38) * 0.16
            if d < 0.48:
                cv.px(x, y, yl[5])
            elif d < 0.78:
                cv.px(x, y, cr[6])
            elif d < 1.02:
                cv.px(x, y, cr[5])

    # Pair of adorable miniature snow-lantern bollards (mini-kamakura) flanking entrance!
    for lx in (13, 50):
        # Little domed snow cone (7x7 px)
        draw_snow_mound(cv, lx, 39.5, 4.0, 3.6, seed=lx)
        draw_snow_mound(cv, lx, 37.5, 3.0, 2.6, seed=lx + 2)
        # Warm glowing candle hollow inside each mini-kamakura
        cv.rect(lx - 1, 38, lx + 1, 40, og[3])
        cv.px(lx, 39, yl[5])
        cv.px(lx, 38, og[4])
        cv.hline(lx - 1, lx + 1, 41, cr[5])

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j20-yukidaruma-sn (32x48) — Bucket-Hat & Red-Scarf Yukidaruma Snowman
# ---------------------------------------------------------------------------

def gen_yukidaruma_sn() -> Canvas:
    cv = Canvas(32, 48)
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    sl = R["steel"]
    cr = R["cream"]

    # Ground shadow & fresh snow pad base
    draw_ground_shadow(cv, 17, 42.5, 11.5, 3.5, seed=110)
    draw_snow_mound(cv, 15.8, 41.5, 10.5, 3.2, seed=111)

    # Rustic forked twig arms (drawn behind/into upper torso sides)
    # Left twig arm
    cv.line(7, 29, 2, 25, dw[2], thick=1)
    cv.line(7, 30, 3, 26, wd[3], thick=1)
    cv.line(4, 26, 4, 23, dw[2], thick=1)
    cv.line(3, 26, 1, 27, dw[2], thick=1)
    # Right twig arm
    cv.line(24, 29, 29, 25, dw[1], thick=1)
    cv.line(24, 28, 28, 25, wd[2], thick=1)
    cv.line(27, 26, 28, 23, dw[1], thick=1)
    cv.line(28, 26, 30, 27, dw[0], thick=1)

    # Lower Tier Snowball Body (cx=15.8, cy=33.0, rx=9.6, ry=8.6)
    def draw_snow_sphere(cx: float, cy: float, rx: float, ry: float, seed: int) -> None:
        mask: set[tuple[int, int]] = set()
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                bump = ((_h2(x // 2, y // 2, seed) % 5) - 2) * 0.025
                if nx * nx + ny * ny <= 1.0 + bump:
                    mask.add((x, y))
        for (x, y) in mask:
            edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if edge:
                cv.px(x, y, cw[1] if (nx + ny < -0.1) else cw[0])
                continue
            lit = -0.55 * nx - 0.62 * ny + ((_h2(x // 2, y // 2, seed + 3) % 5) - 2) * 0.03
            if lit > 0.32:
                cv.px(x, y, wh[6])
            elif lit > 0.12:
                cv.px(x, y, wh[5])
            elif lit > -0.10:
                cv.px(x, y, cw[5])
            elif lit > -0.32:
                cv.px(x, y, cw[4])
            elif lit > -0.54:
                cv.px(x, y, cw[3])
            else:
                cv.px(x, y, cw[2])

    draw_snow_sphere(15.8, 33.2, 9.5, 8.4, seed=112)

    # Upper Tier Snowball Head (cx=15.8, cy=19.2, rx=7.0, ry=6.3)
    draw_snow_sphere(15.8, 19.2, 7.0, 6.3, seed=115)

    # Charcoal pebble buttons on lower snow torso
    for by in (31, 36):
        cv.rect(14, by, 15, by + 1, kr[0])
        cv.px(14, by, kr[2])

    # Sculpted snow-sculpture charcoal chunk eyes & tiny carrot/persimmon twig nub
    cv.rect(12, 18, 13, 19, kr[0])
    cv.px(12, 18, kr[2])
    cv.rect(18, 18, 19, 19, kr[0])
    cv.px(18, 18, kr[2])
    # Tiny orange nose nub
    cv.px(15, 20, R["orange"][4])
    cv.px(16, 20, R["orange"][3])

    # Snug Red Knit Wool Scarf wrapped around neck (x=9..22, y=23..26) + hanging tail
    for y in range(23, 27):
        for x in range(9, 23):
            if (y == 23 and (x < 10 or x > 21)) or (y == 26 and (x < 10 or x > 21)):
                continue
            if x == 9 or x == 22 or y == 26:
                cv.px(x, y, rd[0])
            elif y == 23:
                cv.px(x, y, rd[4] if x < 16 else rd[3])
            else:
                # Knit rib texture
                rib = (x % 2 == 0)
                if x < 14:
                    cv.px(x, y, rd[4] if rib else rd[3])
                elif x < 19:
                    cv.px(x, y, rd[3] if rib else rd[2])
                else:
                    cv.px(x, y, rd[2] if rib else rd[1])

    # Scarf knot & hanging fringed tail on right-front chest (x=17..21, y=25..35)
    cv.rect(17, 24, 20, 27, rd[3])
    cv.px(18, 25, rd[4])
    for y in range(27, 34):
        ox = 1 if y >= 31 else 0
        cv.px(17 + ox, y, rd[1])
        cv.px(18 + ox, y, rd[3] if y % 2 == 0 else rd[4])
        cv.px(19 + ox, y, rd[2])
        cv.px(20 + ox, y, rd[0])
    # Cream wool fringe tassels at tip of scarf
    for fx in (18, 19, 20):
        cv.px(fx, 34, cr[5] if fx % 2 == 0 else rd[3])
        if fx != 19:
            cv.px(fx, 35, cr[4])

    # Jaunty Tilted Inverted Red Tin Bucket Hat (x=9..23, y=4..14)
    # Tapered red bucket body tilted slightly right (+1px shift top-to-bottom left)
    for y in range(6, 14):
        t = (y - 6) / 7.0
        cx_b = 16.5 - t * 0.7
        hw = 4.6 + t * 1.4
        xa = int(round(cx_b - hw))
        xb = int(round(cx_b + hw))
        for x in range(xa, xb + 1):
            if x == xa or x == xb:
                cv.px(x, y, rd[0])
            else:
                rel = (x - xa) / max(1, xb - xa)
                if rel < 0.25:
                    cv.px(x, y, rd[4])
                elif rel < 0.42:
                    cv.px(x, y, rd[5])  # glossy enamel vertical highlight
                elif rel < 0.74:
                    cv.px(x, y, rd[3])
                else:
                    cv.px(x, y, rd[1])
    # Rolled tin bucket rim resting on head (y=13..14) + soft contact shadow on snow forehead
    cv.hline(10, 21, 15, cw[2])
    cv.hline(9, 22, 13, rd[4])
    cv.hline(9, 14, 13, rd[5])
    cv.hline(9, 22, 14, rd[0])
    cv.px(8, 13, rd[0])
    cv.px(23, 13, rd[0])

    # 3/4 Elliptical Flat Bucket Bottom visible on TOP (y=4..7, x=12..21) — Class A cylinder cap!
    cv.ellipse(16.5, 5.6, 4.8, 2.0, rd[0])
    cv.ellipse(16.5, 5.6, 4.0, 1.4, rd[4])
    cv.hline(14, 19, 5, rd[2])  # recessed tin stamp ring
    cv.hline(14, 18, 6, rd[5])  # front rim catchlight

    # Silver wire bail handle draping across front of red bucket
    handle_pts = [(11, 10), (12, 11), (13, 12), (15, 12), (17, 12), (19, 11), (21, 10)]
    for hx, hy in handle_pts:
        cv.px(hx, hy, sl[5] if hx < 17 else sl[4])
    cv.px(11, 9, sl[3])
    cv.px(21, 9, sl[2])
    # Tiny puff of snow perched on top-left corner of the bucket bottom!
    cv.hline(13, 15, 4, wh[6])
    cv.px(14, 3, wh[6])
    cv.px(15, 3, cw[4])
    return cv


# ---------------------------------------------------------------------------
# 6. jp-j20-yukiusagi-try (48x32) — Pair of Snow-Rabbits on 3/4 Cedar Tray
# ---------------------------------------------------------------------------

def gen_yukiusagi_try() -> Canvas:
    cv = Canvas(48, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cw = R["coolwhite"]
    wh = R["white"]
    fol = R["foliage"]
    grn = R["green"]
    rd = R["red"]

    # Crisp opaque ground shadow beneath tray
    cv.rect(6, 26, 44, 29, R["pavement"][0])
    cv.hline(7, 43, 30, R["pavement"][1])
    cv.px(5, 27, R["pavement"][1])
    cv.px(45, 28, R["pavement"][1])

    # Two short wooden cedar runner feet underneath tray (left x=9..14, right x=33..38)
    for fx0 in (9, 33):
        cv.rect(fx0, 26, fx0 + 5, 28, dw[0])
        cv.rect(fx0 + 1, 26, fx0 + 3, 27, wd[2])
        cv.px(fx0 + 4, 26, wd[1])

    # 3/4 Rectangular Cedar Tray (x=4..43, top plane y=10..20 [11px deep!], front lip y=21, front face y=22..25)
    # Outer vertical contour
    cv.rect(4, 10, 43, 25, wd[0])
    # Broad 3/4 top woodgrain bed (x=5..42, y=11..20)
    for y in range(11, 21):
        for x in range(5, 43):
            grain = _h2(x // 4, y, 121) % 5
            if grain == 0:
                cv.px(x, y, cd[4])
            elif grain == 1:
                cv.px(x, y, cd[2])
            else:
                cv.px(x, y, cd[3])

    # Raised tray rim molding around top surface
    cv.hline(5, 42, 10, dw[1])
    cv.hline(5, 42, 11, cd[5])  # back top rim highlight
    cv.hline(6, 41, 12, wd[2])  # inner back rim shadow dropped onto tray bed!
    cv.vline(5, 11, 20, cd[5])  # left raised rim top
    cv.vline(6, 12, 20, wd[2])
    cv.vline(41, 12, 20, cd[4])
    cv.vline(42, 11, 20, cd[2])

    # Crisp 1px bright front rim edge (y=21) + 4px vertical front cedar apron (y=22..25)
    cv.hline(5, 42, 21, cd[6])
    cv.hline(34, 42, 21, cd[5])
    for y in range(22, 25):
        for x in range(5, 43):
            if y == 22:
                cv.px(x, y, wd[2])
            else:
                c = cd[2] if x < 30 else cd[1]
                if (x // 5 + y) % 4 == 0:
                    c = cd[3] if x < 30 else wd[2]
                cv.px(x, y, c)
    cv.hline(4, 43, 25, dw[0])

    # Decorative dark-green camellia/bamboo leaf bed & red nandina berry sprig on tray
    cv.ellipse(18, 17.5, 8.5, 2.5, fol[1])
    cv.ellipse(18, 17.2, 7.5, 1.8, fol[2])
    cv.ellipse(32, 18.0, 7.0, 2.2, fol[1])
    cv.ellipse(32, 17.8, 6.0, 1.6, fol[2])
    # Sprig of 3 glossy red nandina berries at front-left of tray
    for (bx, by) in ((8, 18), (10, 19), (9, 17)):
        cv.px(bx, by, rd[3])
        cv.px(bx + 1, by, rd[1])
    cv.px(8, 17, rd[5])
    cv.px(7, 19, grn[3])
    cv.px(7, 18, fol[3])

    def draw_yukiusagi(cx: float, cy: float, rx: float, ry: float, facing_right: bool, seed: int) -> None:
        # Contact shadow on cedar tray
        cv.ellipse(cx + 0.5, cy + ry - 0.5, rx * 0.92, 2.0, wd[1])

        # Tiny fluffy snow tail puff at rear
        tx = cx - rx + 0.5 if facing_right else cx + rx - 0.5
        cv.ellipse(tx, cy + 1.0, 2.0, 1.8, cw[0])
        cv.ellipse(tx, cy + 0.8, 1.3, 1.2, wh[6] if facing_right else cw[4])

        # Plump oval snow-rabbit body
        mask: set[tuple[int, int]] = set()
        for y in range(int(cy - ry - 2), int(cy + ry + 2)):
            for x in range(int(cx - rx - 2), int(cx + rx + 2)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Slightly flattened flat bottom resting on tray
                if ny > 0.78:
                    continue
                if nx * nx + ny * ny <= 1.0:
                    mask.add((x, y))

        for (x, y) in mask:
            edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if edge:
                cv.px(x, y, cw[1] if (nx + ny < -0.15) else cw[0])
                continue
            lit = -0.50 * nx - 0.68 * ny + ((_h2(x, y, seed) % 3) - 1) * 0.03
            if lit > 0.24:
                cv.px(x, y, wh[6])
            elif lit > 0.02:
                cv.px(x, y, wh[5])
            elif lit > -0.22:
                cv.px(x, y, cw[5])
            elif lit > -0.44:
                cv.px(x, y, cw[4])
            else:
                cv.px(x, y, cw[2])

        # V-splayed glossy green camellia-leaf ears pressed into top/back of snow rabbit!
        direction = -1 if facing_right else 1  # ears sweep backward from face
        ex0 = int(round(cx - direction * 1.0))
        ey0 = int(round(cy - ry + 2.0))
        # Back ear (slightly higher/farther)
        for step in range(1, 6):
            ex = ex0 + direction * step
            ey = ey0 - step + (1 if step >= 4 else 0)
            cv.px(ex, ey, fol[0])
            cv.px(ex, ey + 1, grn[3] if step < 4 else fol[3])
        # Front ear (swept slightly lower/wider for clear V pair)
        for step in range(1, 6):
            ex = ex0 + direction * (step + 1)
            ey = ey0 + 1 - (step // 2)
            cv.px(ex, ey - 1, fol[1])
            cv.px(ex, ey, grn[4] if step in (2, 3) else grn[2])
            cv.px(ex, ey + 1, fol[0])

        # Crimson nandina-berry eyes pressed into snow snout (2 berries cleanly separated in 3/4 view!)
        if facing_right:
            e1x, e1y = int(round(cx + rx * 0.35)), int(round(cy + 0.6))
            e2x, e2y = int(round(cx + rx * 0.72)), int(round(cy - 0.6))
        else:
            e1x, e1y = int(round(cx - rx * 0.32)), int(round(cy + 0.6))
            e2x, e2y = int(round(cx - rx * 0.74)), int(round(cy - 0.6))
        for (ex, ey) in ((e1x, e1y), (e2x, e2y)):
            cv.px(ex, ey, rd[3])
            cv.px(ex, ey + 1, rd[1])
        cv.px(e1x, e1y, rd[4])

    # Pair of adorable snow-rabbits facing slightly toward each other in 3/4 perspective
    draw_yukiusagi(17.5, 13.0, 6.8, 5.6, facing_right=True, seed=125)
    draw_yukiusagi(32.5, 14.0, 5.8, 4.9, facing_right=False, seed=128)
    return cv


# ---------------------------------------------------------------------------
# 7. jp-j20-yukimi-lantern (48x48) — Snow-Crowned Yukimi-Doro Stone Lantern
# ---------------------------------------------------------------------------

def gen_yukimi_lantern() -> Canvas:
    cv = Canvas(48, 48)
    pv = R["pavement"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    ms = R["moss"]

    # Ground shadow & snowy garden mossy stone pad (y=37..45)
    draw_ground_shadow(cv, 25, 42, 16.0, 4.0, seed=130)
    draw_snow_mound(cv, 23.5, 41.0, 14.5, 3.6, seed=131)
    # Hints of garden moss stone peeking at base edge + warm candle reflection on center snow
    for mx in (12, 13, 34, 35):
        cv.px(mx, 42, ms[2])
        cv.px(mx, 43, ms[1])
    cv.ellipse(23.5, 40.5, 4.5, 1.5, cr[5])
    cv.hline(22, 25, 40, cr[6])

    # Back-center 3rd curved granite leg (offset upward & darker for true 3/4 depth!)
    for y in range(32, 39):
        cv.px(22, y, pv[0])
        cv.px(23, y, pv[2])
        cv.px(24, y, pv[1])
        cv.px(25, y, pv[0])

    # Front-left & Front-right arched splayed Yukimi granite legs (y=31..42)
    for side in (-1, 1):
        for dy in range(0, 11):
            y = 32 + dy
            curve = int(round(side * (5.5 + (dy ** 1.25) * 0.48)))
            cx_l = 23.5 + curve
            xa, xb = int(round(cx_l - 2.0)), int(round(cx_l + 2.0))
            for x in range(xa, xb + 1):
                if x == xa or x == xb:
                    cv.px(x, y, pv[0])
                elif x == xa + 1:
                    cv.px(x, y, pv[4] if side == -1 else pv[3])
                else:
                    cv.px(x, y, pv[3] if side == -1 else pv[2])
        # Crisp snow puff settled on each leg's knee/foot
        fx = 13 if side == -1 else 34
        cv.hline(fx - 1, fx + 1, 41, wh[6] if side == -1 else cw[4])
        cv.hline(fx - 2, fx + 2, 42, cw[3])

    # Hexagonal Carved Middle Stone Platform (Chudai, x=13..34, y=27..32)
    cv.rect(13, 28, 34, 31, pv[0])
    cv.hline(14, 33, 28, pv[5])  # 3/4 stone platform top edge
    cv.hline(14, 24, 29, pv[4])
    cv.hline(25, 33, 29, pv[3])
    cv.hline(14, 33, 30, pv[2])
    cv.hline(15, 32, 31, pv[1])
    cv.hline(16, 31, 32, pv[0])
    # Snow puffs resting on left & right protruding ledges of chudai
    cv.hline(13, 16, 27, wh[6])
    cv.px(14, 26, wh[6])
    cv.hline(31, 34, 27, cw[4])
    cv.px(32, 26, cw[5])

    # Hexagonal Stone Firebox (Hibukuro, x=16..31, y=18..27) with Warm Candle Glow
    cv.rect(16, 18, 31, 27, pv[0])
    # Stone pillars
    for px0, c_lit, c_shd in ((17, pv[4], pv[3]), (29, pv[2], pv[1])):
        cv.vline(px0, 19, 27, c_lit)
        cv.vline(px0 + 1, 19, 27, c_shd)
    # Top & bottom firebox stone lintels
    cv.hline(17, 30, 19, pv[1])  # eaves shadow under wide umbrella roof
    cv.hline(17, 30, 27, pv[3])
    # Glowing front paper-screen / stone-lattice window (x=19..28, y=20..26)
    cv.rect(19, 20, 28, 26, og[2])
    cv.rect(20, 20, 27, 25, og[4])
    cv.rect(21, 21, 26, 25, yl[4])
    cv.rect(22, 22, 25, 24, yl[5])  # bright warm flame core
    # Crisp carved stone window mullion bars over the glow
    cv.vline(23, 20, 26, pv[2])
    cv.hline(20, 27, 23, pv[2])

    # Broad Wide-Umbrella Stone Roof (Kasa, x=5..42, y=6..19 — 38px wide!)
    # Lower carved stone eaves rim & warabi-te corner curls peeking beneath thick snow
    for x in range(6, 42):
        dx = abs(x - 23.5) / 18.0
        y_stone = int(round(17.5 + 1.2 * math.cos(dx * math.pi * 0.5)))
        cv.px(x, y_stone, pv[3] if x < 24 else pv[2])
        cv.px(x, y_stone + 1, pv[0])
    # Upturned carved stone corner curls (warabi-te) at left & right tips
    cv.rect(5, 16, 7, 18, pv[0])
    cv.px(6, 16, pv[4])
    cv.px(6, 17, pv[3])
    cv.rect(40, 16, 42, 18, pv[0])
    cv.px(41, 16, pv[3])
    cv.px(41, 17, pv[2])

    # Thick, Pillowy 3/4 White Snow Blanket crowning the wide umbrella roof (y=6..17)
    snow_umbrella: set[tuple[int, int]] = set()
    for y in range(6, 18):
        for x in range(6, 42):
            nx = (x - 23.5) / 18.0
            if abs(nx) > 1.0:
                continue
            # Umbrella dome profile: broad 3/4 top surface + scalloped snow overhang lip
            top_y = 6.2 + (nx * nx) * 7.8
            bot_y = 16.5 + 0.9 * math.cos(nx * math.pi * 0.5) + 0.55 * math.sin(x * 0.85)
            if top_y <= y <= bot_y:
                snow_umbrella.add((x, y))

    for (x, y) in snow_umbrella:
        top_e = (x, y - 1) not in snow_umbrella
        bot_e = (x, y + 1) not in snow_umbrella
        left_e = (x - 1, y) not in snow_umbrella
        right_e = (x + 1, y) not in snow_umbrella
        nx = (x - 23.5) / 18.0
        ny = (y - 11.5) / 6.0
        if top_e or left_e or right_e:
            cv.px(x, y, cw[1] if nx < 0.1 else cw[0])
            continue
        if bot_e:
            cv.px(x, y, cw[2] if nx < -0.1 else cw[1])
            continue
        # Subtle hexagonal roof-rib snow ridge shading
        rib = 0.08 if abs(abs(nx) - 0.45) < 0.06 else 0.0
        lit = -0.52 * nx - 0.60 * ny + rib + ((_h2(x // 2, y // 2, 137) % 5) - 2) * 0.03
        if lit > 0.26:
            cv.px(x, y, wh[6])
        elif lit > 0.06:
            cv.px(x, y, wh[5])
        elif lit > -0.14:
            cv.px(x, y, cw[5])
        elif lit > -0.34:
            cv.px(x, y, cw[4])
        else:
            cv.px(x, y, cw[3])

    # Top Lotus-Bud Stone Finial (Hoju, x=21..26, y=2..7) emerging through crown snow
    cv.rect(21, 5, 26, 7, pv[0])
    cv.hline(22, 25, 6, pv[3])
    cv.rect(22, 3, 25, 5, pv[0])
    cv.px(22, 4, pv[4])
    cv.px(23, 4, pv[5])
    cv.px(24, 4, pv[3])
    # Tiny snow cap on finial tip
    cv.hline(22, 24, 3, wh[6])
    cv.px(23, 2, wh[6])
    cv.px(24, 2, cw[3])
    return cv


# ---------------------------------------------------------------------------
# 8. jp-j20-snow-red-brg (64x32) — Snow-Capped Vermilion Footbridge Railing
# ---------------------------------------------------------------------------

def gen_snow_red_brg() -> Canvas:
    cv = Canvas(64, 32)
    rd = R["red"]
    ak = R["aka"]
    wd = R["wood"]
    dw = R["darkwood"]
    pv = R["pavement"]
    yl = R["yellow"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]

    def arch_y(x: int) -> int:
        """Gentle 2px Japanese garden footbridge arch camber across 64px span."""
        nx = (x - 31.5) / 30.0
        return int(round((nx * nx) * 2.2))

    # Opaque ground/waterbank shadow along bottom
    for x in range(3, 61):
        ay = arch_y(x)
        cv.px(x, 28 + (ay // 2), pv[0])
        cv.px(x, 29 + (ay // 2), pv[1])

    # Lower Bridge Timber/Stone Deck Sill & Curb (x=3..60, y=22..27 + arch)
    for x in range(3, 61):
        ay = arch_y(x)
        y0 = 22 + ay
        if x == 3 or x == 60:
            cv.vline(x, y0, y0 + 5, dw[0])
            continue
        cv.px(x, y0, dw[1])
        cv.px(x, y0 + 1, ak[4] if x < 44 else ak[3])  # 3/4 deck curb top plane
        cv.px(x, y0 + 2, rd[3])
        cv.px(x, y0 + 3, rd[2])
        cv.px(x, y0 + 4, dw[2])
        cv.px(x, y0 + 5, dw[0])

    # Middle Horizontal Vermilion Rail (Nakazan) & Vertical Balusters
    for x in range(5, 59):
        ay = arch_y(x)
        ym = 17 + ay
        cv.px(x, ym, rd[0])
        cv.px(x, ym + 1, rd[4])
        cv.px(x, ym + 2, rd[2])
        cv.px(x, ym + 3, rd[0])

    # Vertical vermilion balusters between the 3 main posts
    for bx in (14, 19, 24, 39, 44, 49):
        ay = arch_y(bx)
        y_top = 12 + ay
        y_bot = 22 + ay
        for y in range(y_top, y_bot + 1):
            cv.px(bx - 1, y, rd[0])
            cv.px(bx, y, rd[4] if y > y_top + 1 else rd[1])
            cv.px(bx + 1, y, rd[2] if y > y_top + 1 else rd[1])
            cv.px(bx + 2, y, rd[0])

    # Upper Thick Vermilion Handrail (Koko) + Crisp 4-5px 3/4 Snow Ridge Capping It!
    for x in range(3, 61):
        ay = arch_y(x)
        yr = 10 + ay
        # Vermilion rail body visible below the overhanging snow ridge
        if x == 3 or x == 60:
            cv.vline(x, yr, yr + 4, rd[0])
        else:
            cv.px(x, yr + 2, rd[1])  # shadow directly under snow lip
            cv.px(x, yr + 3, rd[4] if x < 48 else rd[3])
            cv.px(x, yr + 4, rd[0])

        # Thick 3/4 pillow of fresh winter snow crowning the entire upper rail (yr-3 .. yr+1)
        lip = 1 if (_h2(x // 2, 0, 141) % 3 == 0) else 0
        sy_top = yr - 3
        sy_bot = yr + 1 + lip
        if x == 3 or x == 60:
            cv.vline(x, sy_top + 1, sy_bot - 1, cw[0])
            continue
        cv.px(x, sy_top, cw[1] if x < 42 else cw[0])
        cv.px(x, sy_top + 1, wh[6])
        cv.px(x, sy_top + 2, wh[6] if (x + ay) % 5 != 0 else cw[5])
        for sy in range(sy_top + 3, sy_bot):
            cv.px(x, sy, cw[4] if x < 45 else cw[3])
        cv.px(x, sy_bot, cw[2] if x < 36 else cw[1])

    # Tiny glistening icicle drips beneath the snow-capped handrail
    for ix, ilen in ((12, 2), (22, 3), (36, 2), (46, 3), (52, 2)):
        ay = arch_y(ix)
        yb = 12 + ay
        for dy in range(ilen):
            cv.px(ix, yb + dy, wh[6] if dy == 0 else gl[6])

    # Three Stout Vermilion Main Posts (Oyabashira) with Brass Giboshi Finials & Snow Puffs!
    for px0 in (5, 29, 53):
        ay = arch_y(px0 + 2)
        y_top = 8 + ay
        y_bot = 25 + ay
        # Post shaft (6px wide: x=px0..px0+5)
        for y in range(y_top, y_bot + 1):
            cv.px(px0, y, rd[0])
            cv.px(px0 + 1, y, rd[4])
            cv.px(px0 + 2, y, rd[5] if y < y_bot - 2 else rd[4])
            cv.px(px0 + 3, y, rd[3])
            cv.px(px0 + 4, y, rd[2])
            cv.px(px0 + 5, y, rd[0])
        cv.hline(px0, px0 + 5, y_bot + 1, dw[0])
        # Black iron decorative collar band (kanagu) near post base & top
        for ky in (y_top + 2, y_bot - 3):
            cv.hline(px0 + 1, px0 + 4, ky, R["kuro"][1])
            cv.px(px0 + 1, ky, R["kuro"][3])

        # Golden-brass Giboshi onion-bud finial (y_top-5 .. y_top)
        gy = y_top - 1
        cv.hline(px0, px0 + 5, gy, yl[1])
        cv.hline(px0 + 1, px0 + 4, gy, yl[4])
        cv.px(px0 + 2, gy, yl[5])
        # Onion bulb
        cv.rect(px0 + 1, gy - 3, px0 + 4, gy - 1, yl[1])
        cv.px(px0 + 1, gy - 2, yl[4])
        cv.px(px0 + 2, gy - 2, yl[5])
        cv.px(px0 + 3, gy - 2, yl[3])
        cv.px(px0 + 2, gy - 3, yl[5])
        cv.px(px0 + 3, gy - 3, yl[4])

        # Cute plump white snow cap perched atop each brass giboshi finial!
        cv.hline(px0 + 1, px0 + 4, gy - 4, cw[3])
        cv.hline(px0 + 1, px0 + 3, gy - 4, wh[6])
        cv.hline(px0 + 2, px0 + 3, gy - 5, wh[6])
        cv.px(px0 + 1, gy - 5, cw[1])
        cv.px(px0 + 4, gy - 5, cw[0])

    # Soft snow drifts accumulated along the lower bridge deck sill
    for (sx, sr) in ((16, 4.2), (25, 3.5), (41, 4.5), (50, 3.2)):
        ay = arch_y(int(sx))
        draw_snow_mound(cv, sx, 23.0 + ay, sr, 1.8, seed=int(sx), outline=True)

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j20-icicle-eaves (64x48) — Heavy Snow-Country Timber Eaves & Icicles
# ---------------------------------------------------------------------------

def gen_icicle_eaves() -> Canvas:
    cv = Canvas(64, 48)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kw = R["kawara"]
    pv = R["pavement"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]

    # Ground shadows & snow-drifted stone plinths under left & right stout cedar pillars
    draw_ground_shadow(cv, 11, 43.5, 8.5, 3.0, seed=151)
    draw_ground_shadow(cv, 53, 43.5, 8.5, 3.0, seed=152)
    # Subtle drip-line ice/snow mounds under center icicles
    draw_ground_shadow(cv, 32, 43.8, 12.0, 2.0, seed=153)
    draw_snow_mound(cv, 27, 43.0, 5.0, 1.8, seed=154)
    draw_snow_mound(cv, 37, 43.2, 4.5, 1.7, seed=155)

    # Left & Right Stout Snow-Country Cedar Support Posts + Foundation Stones (x=7..13 & x=50..56)
    for px0 in (7, 50):
        # Granite foundation plinth (tsuka-ishi)
        cv.rect(px0 - 1, 39, px0 + 7, 43, pv[0])
        cv.hline(px0, px0 + 6, 39, pv[4])
        cv.rect(px0, 40, px0 + 6, 42, pv[2])
        cv.vline(px0 + 1, 40, 42, pv[3])
        # Heavy cedar pillar shaft (y=21..39)
        for y in range(21, 40):
            cv.px(px0, y, dw[0])
            cv.px(px0 + 1, y, cd[3] if y > 24 else dw[2])
            cv.px(px0 + 2, y, cd[4] if (y > 24 and y % 4 != 0) else wd[4])
            cv.px(px0 + 3, y, wd[4] if y > 24 else dw[2])
            cv.px(px0 + 4, y, wd[3] if y > 24 else dw[1])
            cv.px(px0 + 5, y, wd[2] if y > 24 else dw[1])
            cv.px(px0 + 6, y, dw[0])
        # Snow drift banked against outer base of post
        sx_m = px0 - 1 if px0 < 32 else px0 + 7
        draw_snow_mound(cv, sx_m, 42.2, 4.5, 2.2, seed=px0)

    # Diagonal Cedar Corbel Knee Braces (Hijiki) supporting main eaves tie-beam
    for step in range(6):
        # Left knee brace (x=14..19, y=28..23)
        cv.px(14 + step, 28 - step, dw[0])
        cv.px(14 + step, 27 - step, wd[4])
        cv.px(14 + step, 26 - step, wd[3])
        # Right knee brace (x=49..44, y=28..23)
        cv.px(49 - step, 28 - step, dw[0])
        cv.px(49 - step, 27 - step, wd[2])
        cv.px(49 - step, 26 - step, wd[3])

    # Main Horizontal Eaves Beam (Keta, x=4..59, y=19..23) & Rafter Tails (Taruki)
    cv.rect(4, 19, 59, 23, dw[0])
    cv.hline(5, 58, 20, dw[2])  # deep eaves shadow
    cv.hline(5, 58, 21, wd[4])  # lit timber beam face
    cv.hline(5, 58, 22, wd[2])
    # Exposed square cedar rafter ends (taruki) projecting out under roof tiles (y=17..19)
    for rx in range(6, 58, 5):
        cv.rect(rx, 17, rx + 2, 19, dw[0])
        cv.px(rx + 1, 18, cd[5])  # bright cut-end grain of rafter!
        cv.px(rx + 1, 17, wd[3])

    # Dark Kawara Roof Tile Edge peeking cleanly beneath the thick snowpack (x=3..60, y=15..17)
    cv.rect(3, 15, 60, 17, kw[0])
    for x in range(4, 60):
        # Scalloped round eaves tile ends (nokimaru-gawara)
        wave = (x % 4 in (1, 2))
        cv.px(x, 16, kw[3] if wave else kw[1])
        cv.px(x, 15, kw[2] if wave else kw[0])

    # Massive 3/4 Snow-Country Roof Snowpack Mattress (x=2..61, y=2..16 — 14px deep top + cornice!)
    snow_eaves: set[tuple[int, int]] = set()
    for y in range(2, 17):
        for x in range(2, 62):
            # Keep left & right vertical edges straight orthographic (x=2..61) with pillowy drift swells
            top_line = 2.6 + 0.85 * math.sin(x * 0.19 + 0.4) + 0.45 * math.cos(x * 0.37)
            bot_line = 15.2 + 0.85 * math.sin(x * 0.42 + 1.0)
            corner_cut = 0
            if x in (2, 61):
                corner_cut = 2
            elif x in (3, 60):
                corner_cut = 1
            if top_line + corner_cut <= y <= bot_line - (1 if x in (2, 61) else 0):
                snow_eaves.add((x, y))

    for (x, y) in snow_eaves:
        top_e = (x, y - 1) not in snow_eaves
        bot_e = (x, y + 1) not in snow_eaves
        left_e = (x - 1, y) not in snow_eaves
        right_e = (x + 1, y) not in snow_eaves
        nx = (x - 31.5) / 30.0
        if top_e or left_e or right_e:
            cv.px(x, y, cw[1] if (top_e and nx < 0.25) or left_e else cw[0])
            continue
        if bot_e:
            cv.px(x, y, cw[1] if nx > 0.1 else cw[2])
            continue

        # Divide into broad 3/4 upper snow slope (y=3..10) + wind-drift mid-ridge + overhanging cornice front (y=11..15)
        drift = 0.75 * math.sin(x * 0.23)
        mid_swell = int(round(6.5 + 0.8 * math.sin(x * 0.28 + 1.2)))
        if y == mid_swell:
            # Subtle layered snowfall ridge line across the 3/4 roof snowpack
            cv.px(x, y, cw[4] if nx > 0.1 else cw[5])
        elif y < 10 + drift:
            # Sunlit 3/4 top snowpack surface
            lit = -0.35 * nx + (9.5 - y) * 0.08 + ((_h2(x // 3, y // 2, 160) % 5) - 2) * 0.03
            if lit > 0.22:
                cv.px(x, y, wh[6])
            elif lit > 0.02:
                cv.px(x, y, wh[5])
            else:
                cv.px(x, y, cw[5])
        elif int(round(10 + drift)) == y:
            # Bright front crest of the snow cornice
            cv.px(x, y, wh[6] if nx < 0.35 else cw[5])
        else:
            # Thick vertical/rounded overhanging snow cornice face (4-5px thick snow mattress!)
            depth_t = y - (10 + drift)
            if depth_t < 1.8:
                cv.px(x, y, cw[4] if nx < 0.2 else cw[3])
            elif depth_t < 3.2:
                cv.px(x, y, cw[3] if nx < 0.1 else cw[2])
            else:
                cv.px(x, y, cw[2] if nx < -0.1 else cw[1])

    # Shimmering Translucent Blue-White Icicles (Tsurara) hanging along the eaves cornice!
    icicles = [
        # (x_center, length, base_width)
        (5, 7, 2),
        (8, 4, 1),
        (11, 11, 2),
        (15, 6, 2),
        (18, 14, 3),
        (22, 5, 1),
        (25, 10, 2),
        (29, 16, 3),
        (33, 7, 2),
        (36, 12, 2),
        (40, 5, 1),
        (43, 15, 3),
        (47, 8, 2),
        (51, 11, 2),
        (55, 6, 2),
        (58, 9, 2),
    ]
    for (ix, ilen, bw) in icicles:
        y_start = 15 + (1 if math.sin(ix * 0.45 + 1.0) > 0.2 else 0)
        for dy in range(ilen):
            y = y_start + dy
            t = dy / max(1, ilen - 1)
            if bw == 3 and t < 0.38:
                cv.px(ix - 1, y, wh[6] if dy % 3 != 2 else gl[6])
                cv.px(ix, y, gl[5] if dy % 2 == 0 else bl[5])
                cv.px(ix + 1, y, gl[3])
            elif (bw >= 2 and t < 0.72):
                cv.px(ix, y, wh[6] if dy < 3 or dy % 4 == 0 else gl[6])
                cv.px(ix + 1, y, gl[5] if t < 0.4 else gl[4])
            else:
                # Tapered crystalline icicle needle tip
                if dy == ilen - 1:
                    cv.px(ix, y, wh[6])  # bright water-drop sparkle at tip!
                else:
                    cv.px(ix, y, gl[6] if dy % 2 == 0 else bl[5])

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j20-snow-track-dc (64x32) — Fresh Snowdrifts & Boot Footprints Decal
# ---------------------------------------------------------------------------

def gen_snow_track_dc() -> Canvas:
    cv = Canvas(64, 32)
    cw = R["coolwhite"]
    wh = R["white"]

    # Flat walkable organic snowdrift carpet (no dark black/navy outlines; calm low-contrast top)
    drift_lobes = [
        (13.0, 17.0, 10.5, 7.8),
        (24.5, 15.5, 12.0, 8.8),
        (37.5, 16.5, 12.5, 8.8),
        (50.0, 15.5, 10.5, 7.6),
        (31.0, 19.5, 14.0, 7.2),
    ]
    snow_mask: set[tuple[int, int]] = set()
    for y in range(4, 29):
        for x in range(2, 62):
            for (lx, ly, lrx, lry) in drift_lobes:
                dx = (x - lx) / lrx
                dy = (y - ly) / lry
                wob = 0.07 * math.sin(x * 0.4 + y * 0.5)
                if dx * dx + dy * dy <= 1.0 + wob:
                    snow_mask.add((x, y))
                    break

    # Tiny cleanly separated powdery snow patches around perimeter for natural drift transition
    for (px_c, py_c, prx, pry) in ((6, 8, 2.3, 1.3), (58, 24, 2.4, 1.3), (17, 28, 2.3, 1.2), (46, 5, 2.3, 1.2)):
        for y in range(int(py_c - 2), int(py_c + 3)):
            for x in range(int(px_c - 3), int(px_c + 4)):
                if ((x - px_c) / prx) ** 2 + ((y - py_c) / pry) ** 2 <= 1.0:
                    snow_mask.add((x, y))

    for (x, y) in snow_mask:
        top_e = (x, y - 1) not in snow_mask
        bot_e = (x, y + 1) not in snow_mask
        left_e = (x - 1, y) not in snow_mask
        right_e = (x + 1, y) not in snow_mask
        if bot_e or right_e:
            cv.px(x, y, cw[2])
            continue
        if top_e or left_e:
            cv.px(x, y, cw[3])
            continue
        # Soft wind-drifted snow ridge waves across decal
        ridge = math.sin(x * 0.24 + y * 0.38) + ((_h2(x // 2, y // 2, 171) % 5) - 2) * 0.14
        if ridge > 0.48:
            cv.px(x, y, wh[6])
        elif ridge > 0.10:
            cv.px(x, y, wh[5])
        elif ridge > -0.35:
            cv.px(x, y, cw[5])
        else:
            cv.px(x, y, cw[4])

    # Winding trail of 7 alternating left/right 3/4 winter boot footprints!
    # Each boot print has heel + sole tread: recessed cool-shadow north wall, compressed sole, bright south snow rim.
    footprints = [
        (10, 19),  # left foot
        (17, 14),  # right foot
        (25, 19),  # left foot
        (33, 14),  # right foot
        (41, 19),  # left foot
        (48, 14),  # right foot
        (55, 18),  # left foot
    ]
    for (fx, fy) in footprints:
        # Heel (2x3 px at left) + Forefoot sole (4x3 px at right, separated by 1px arch bridge)
        heel_xs = (fx - 3, fx - 2)
        sole_xs = (fx, fx + 1, fx + 2)
        # Raised pushed-snow rim around bottom/south edge
        for rx_p in range(fx - 3, fx + 4):
            if (rx_p, fy + 2) in snow_mask:
                cv.px(rx_p, fy + 2, wh[6])
        # Indented boot print cavity
        for rx_p in heel_xs:
            cv.px(rx_p, fy - 1, cw[1])  # north recessed shadow wall
            cv.px(rx_p, fy, cw[2])
            cv.px(rx_p, fy + 1, cw[3])
        # Arch bridge
        cv.px(fx - 1, fy, cw[3])
        for rx_p in sole_xs:
            cv.px(rx_p, fy - 1, cw[1])  # north recessed shadow wall
            cv.px(rx_p, fy, cw[2] if rx_p == fx else cw[3])
            cv.px(rx_p, fy + 1, cw[3])
        cv.px(fx + 3, fy, cw[2])  # rounded boot toe tip
        cv.px(fx + 3, fy + 1, wh[6])

    return cv


# ---------------------------------------------------------------------------
# Batch Manifest & 4x + 1x Inset QA Sheet Builder
# ---------------------------------------------------------------------------

ITEMS = [
    ("jp-j20-snow-pine-tree", 3, 4, "Class B | tree-boulevard", gen_snow_pine_tree),
    ("jp-j20-snow-cedar-tr", 3, 4, "Class B | tree-boulevard", gen_snow_cedar_tr),
    ("jp-j20-snow-sapling", 2, 3, "Class B | tree-sidewalk", gen_snow_sapling),
    ("jp-j20-kamakura-dome", 4, 3, "Class A", gen_kamakura_dome),
    ("jp-j20-yukidaruma-sn", 2, 3, "Class A", gen_yukidaruma_sn),
    ("jp-j20-yukiusagi-try", 3, 2, "Class A", gen_yukiusagi_try),
    ("jp-j20-yukimi-lantern", 3, 3, "Class A", gen_yukimi_lantern),
    ("jp-j20-snow-red-brg", 4, 2, "Class A", gen_snow_red_brg),
    ("jp-j20-icicle-eaves", 4, 3, "Class A", gen_icicle_eaves),
    ("jp-j20-snow-track-dc", 4, 2, "Class C | ground decal", gen_snow_track_dc),
]


def build_preview_4x(written_paths: Sequence[tuple[str, int, int, str, Path]], out_path: Path) -> None:
    """Render 5x2 dark-checkerboard 4x nearest-neighbor + 1x inset QA sheet."""
    cols, rows = 5, 2
    card_w, card_h = 308, 336
    pad = 12
    header_h = 34
    W = pad * 2 + cols * card_w + (cols - 1) * 8
    H = header_h + pad + rows * card_h + (rows - 1) * 8

    sheet = Image.new("RGBA", (W, H), (19, 23, 32, 255))
    dr = ImageDraw.Draw(sheet)
    title = (
        "J20 Japanese Seasons & Nature Vignette - Batch j20_b08 "
        "Winter Snow Pine, Cedar, Kamakura & Yukidaruma (4x QA + 1x | fable-city.json)"
    )
    dr.text((pad, 10), title, fill=(224, 230, 242, 255))

    for idx, (item_id, tw, th, meta, png_path) in enumerate(written_paths):
        c, r = idx % cols, idx // cols
        x0 = pad + c * (card_w + 8)
        y0 = header_h + r * (card_h + 8)
        dr.rectangle([x0, y0, x0 + card_w - 1, y0 + card_h - 1], fill=(24, 29, 40, 255), outline=(52, 60, 78, 255))

        im = Image.open(png_path).convert("RGBA")
        pw, ph = im.size
        im4 = im.resize((pw * 4, ph * 4), Image.NEAREST)

        # Checkerboard stage sized around 4x sprite
        stg_w = im4.width + 24
        stg_h = im4.height + 24
        sx0 = x0 + (card_w - stg_w) // 2
        sy0 = y0 + 16 + (card_h - 72 - stg_h) // 2
        chk = Image.new("RGBA", (stg_w, stg_h), (31, 37, 50, 255))
        cdr = ImageDraw.Draw(chk)
        cell = 8
        for cy in range(0, stg_h, cell):
            for cx in range(0, stg_w, cell):
                if ((cx // cell) + (cy // cell)) % 2 == 1:
                    cdr.rectangle([cx, cy, min(stg_w - 1, cx + cell - 1), min(stg_h - 1, cy + cell - 1)], fill=(38, 45, 60, 255))
        cdr.rectangle([0, 0, stg_w - 1, stg_h - 1], outline=(58, 67, 88, 255))
        sheet.alpha_composite(chk, (sx0, sy0))
        sheet.alpha_composite(im4, (sx0 + 12, sy0 + 12))

        # 1x inset box at bottom-right of card
        in_w = max(56, pw + 16)
        in_h = max(44, ph + 12)
        ix0 = x0 + card_w - in_w - 10
        iy0 = y0 + card_h - in_h - 10
        dr.rectangle([ix0, iy0, ix0 + in_w - 1, iy0 + in_h - 1], fill=(28, 34, 46, 255), outline=(76, 86, 110, 255))
        sheet.alpha_composite(im, (ix0 + (in_w - pw) // 2, iy0 + (in_h - ph) // 2))

        # Bottom-left labels
        short_name = item_id.replace("jp-j20-", "")
        dr.text((x0 + 10, y0 + card_h - 38), f"{idx + 1}. {short_name}", fill=(235, 240, 248, 255))
        dr.text((x0 + 10, y0 + card_h - 22), f"{tw}x{th} ({pw}x{ph}px) | {meta}", fill=(148, 160, 184, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, int, int, str, Path]] = []
    for item_id, tw, th, meta, fn in ITEMS:
        cv = fn()
        assert (cv.w, cv.h) == (tw * 16, th * 16), f"Dimension mismatch on {item_id}: {(cv.w, cv.h)}"
        out_png = PIECES_DIR / f"{item_id}.png"
        cv.save(out_png)
        written.append((item_id, tw, th, meta, out_png))
        print(f"Generated {out_png.name} ({cv.w}x{cv.h})")

    build_preview_4x(written, PREVIEW_PATH)
    print(f"Wrote 4x+1x QA preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
