#!/usr/bin/env python3
"""1-Pass pixel-art sprite generator for farm_valley / fm03_b10 (10 country life props).

 Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, pv=0, av=0, pure_black=0).
 Outputs:
   - pieces/*.png (10 sprites at exact 16px-grid dimensions)
   - preview_4x.png (5x2 contact sheet with 4x NEAREST + 1x inset)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _hex_to_rgba(h: str) -> RGBA:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


class Palette:
    """Locked ramp accessor for farm-valley.json."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {
            name: [_hex_to_rgba(c) for c in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb = {
            (r, g, b)
            for cols in self.ramps.values()
            for (r, g, b, _) in cols
        }
        assert (0, 0, 0) not in self.allowed_rgb, "Pure black must never exist in palette"

    def c(self, ramp: str, idx: int) -> RGBA:
        cols = self.ramps[ramp]
        if idx < 0:
            idx = 0
        elif idx >= len(cols):
            idx = len(cols) - 1
        return cols[idx]


class Canvas:
    """Strict binary-alpha, palette-locked integer pixel canvas."""

    def __init__(self, w: int, h: int, pal: Palette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.buf[y][x] = CLEAR
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb in self.pal.allowed_rgb, f"Illegal RGB {rgb}"
                self.buf[y][x] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def px_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y][x][3] == 0:
            self.px(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: RGBA | Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            ny = (y - cy) / max(ry, 0.001)
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    if only_empty and self.buf[y][x][3] != 0:
                        continue
                    c = shader(x, y, nx, ny) if callable(shader) else shader
                    if c is not None:
                        self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ---------------------------------------------------------------------------
# 1. fm-w03-lif-pumpk.png — 32x32 (2x2, Class A)
# Welcoming porch cluster of golden chrysanthemums, small pumpkins, and terracotta pots.
# ---------------------------------------------------------------------------
def gen_pumpk(pal: Palette) -> Canvas:
    cv = Canvas(32, 32, pal)
    shadow = pal.c("darkwood", 1)

    # Grounded bottom-right cast shadows
    cv.ellipse(12.5, 25.5, 7.5, 2.5, shadow)
    cv.ellipse(24.0, 22.8, 5.8, 2.2, shadow)
    cv.ellipse(21.5, 28.5, 7.2, 2.3, shadow)
    cv.ellipse(9.5, 28.2, 5.2, 1.9, shadow)

    # Back-right medium clay pot (x=19..28, y=13..22)
    for y in range(15, 23):
        inset = 1 if y >= 20 else 0
        x0, x1 = 20 + inset, 27 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 22:
                cv.px(x, y, pal.c("wood", 1))
            else:
                t = (x - x0) / max(1, x1 - x0)
                if y == 18:
                    col = pal.c("aka", 5 if t < 0.4 else (3 if t < 0.75 else 2))
                elif y == 16:
                    col = pal.c("cedar", 2)
                else:
                    col = pal.c("cedar", 5 if t < 0.35 else (4 if t < 0.7 else 2))
                cv.px(x, y, col)
    # Back-right pot 3/4 rim collar (y=13..15)
    cv.hline(20, 27, 13, pal.c("soil", 1))
    for x in range(19, 29):
        if x in (19, 28):
            cv.px(x, 14, pal.c("wood", 1))
            cv.px(x, 15, pal.c("wood", 1))
        else:
            t = (x - 19) / 9.0
            cv.px(x, 14, pal.c("cedar", 6 if t < 0.45 else (4 if t < 0.8 else 3)))
            cv.px(x, 15, pal.c("cedar", 4 if t < 0.45 else (3 if t < 0.8 else 1)))

    # Back-right bronze/coral chrysanthemum crown (x=17..30, y=6..14)
    cv.ellipse(
        23.5,
        10.5,
        6.2,
        4.3,
        lambda x, y, nx, ny: pal.c(
            "midori",
            1 if (nx * nx + ny * ny > 0.82 and ny > 0) else (4 if nx + ny < -0.2 else (3 if nx + ny < 0.4 else 2)),
        ),
    )
    coral_blooms = [
        (20, 8, "aka", 6, 4),
        (23, 7, "red", 5, 3),
        (26, 8, "aka", 5, 3),
        (19, 11, "red", 4, 2),
        (22, 10, "aka", 7, 5),
        (25, 11, "red", 4, 3),
        (28, 11, "aka", 5, 3),
        (24, 13, "red", 4, 2),
    ]
    for bx, by, rmp, hi, lo in coral_blooms:
        cv.px(bx, by, pal.c(rmp, hi))
        cv.px(bx + 1, by, pal.c(rmp, hi - 1))
        cv.px(bx, by + 1, pal.c(rmp, lo + 1))
        cv.px(bx + 1, by + 1, pal.c(rmp, lo))
    # Bright leaf tips
    for lx, ly in ((18, 10), (21, 13), (27, 13), (25, 6)):
        cv.px(lx, ly, pal.c("green", 3))

    # Main back-left terracotta pot (x=4..17, y=13..25)
    for y in range(16, 26):
        inset = 0 if y < 20 else (1 if y < 24 else 2)
        x0, x1 = 5 + inset, 16 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 25:
                cv.px(x, y, pal.c("aka", 0))
            else:
                t = (x - x0) / max(1, x1 - x0)
                if y == 16:
                    col = pal.c("aka", 1 if t > 0.35 else 2)
                elif y == 20:
                    col = pal.c("aka", 3 if t < 0.45 else 1)
                else:
                    col = pal.c("aka", 5 if t < 0.3 else (4 if t < 0.6 else (3 if t < 0.85 else 2)))
                cv.px(x, y, col)
    # Flared 3/4 terracotta collar (x=4..17, y=13..15)
    cv.hline(5, 16, 13, pal.c("soil", 1))
    cv.hline(6, 15, 14, pal.c("soil", 2))
    for x in range(4, 18):
        if x in (4, 17):
            cv.px(x, 14, pal.c("aka", 0))
            cv.px(x, 15, pal.c("aka", 0))
        else:
            t = (x - 4) / 13.0
            cv.px(x, 14, pal.c("aka", 6 if t < 0.38 else (5 if t < 0.72 else 3)))
            cv.px(x, 15, pal.c("aka", 4 if t < 0.42 else (3 if t < 0.75 else 1)))

    # Lush golden chrysanthemum dome (x=2..19, y=2..14)
    def foliage_dome(x: int, y: int, nx: float, ny: float) -> RGBA:
        d2 = nx * nx + ny * ny
        if d2 > 0.84:
            return pal.c("foliage", 0 if ny > 0 else 1)
        s = nx * 0.6 + ny * 0.8
        if s < -0.35:
            return pal.c("green", 3)
        if s < 0.15:
            return pal.c("foliage", 4)
        if s < 0.55:
            return pal.c("foliage", 2)
        return pal.c("foliage", 1)

    cv.ellipse(10.5, 8.5, 8.6, 6.2, foliage_dome)
    # Sculpted golden chrysanthemum pom-poms (sunlit top-left -> rich amber lower-right)
    gold_mums = [
        (7, 3, True),
        (11, 2, True),
        (14, 4, False),
        (4, 6, True),
        (8, 6, True),
        (12, 6, True),
        (16, 7, False),
        (3, 10, True),
        (7, 10, True),
        (11, 9, True),
        (15, 10, False),
        (5, 12, False),
        (9, 12, True),
        (13, 12, False),
        (17, 11, False),
    ]
    for mx, my, bright in gold_mums:
        c_tl = pal.c("yellow", 5) if bright else pal.c("cha", 7)
        c_tr = pal.c("cha", 7) if bright else pal.c("cha", 6)
        c_bl = pal.c("cha", 6) if bright else pal.c("cha", 5)
        c_br = pal.c("cha", 4) if bright else pal.c("aka", 4)
        cv.px(mx, my, c_tl)
        cv.px(mx + 1, my, c_tr)
        cv.px(mx, my + 1, c_bl)
        cv.px(mx + 1, my + 1, c_br)
        if bright:
            cv.px(mx - 1, my + 1, pal.c("yellow", 4))
    # Emergent emerald leaf accents between blooms
    for lx, ly in ((6, 5), (10, 5), (14, 8), (6, 9), (12, 11), (8, 14), (14, 13)):
        cv.px(lx, ly, pal.c("green", 4 if lx + ly < 19 else 2))

    # Foreground-right plump ribbed harvest pumpkin (x=14..27, y=18..29)
    def big_pumpkin(x: int, y: int, nx: float, ny: float) -> RGBA:
        d2 = nx * nx + ny * ny
        if d2 > 0.83:
            return pal.c("aka", 0) if ny > -0.2 else pal.c("maple", 1)
        # 5 curved 3/4 vertical lobes converging slightly toward top navel
        curve_x = nx / (0.82 + 0.25 * (1.0 - abs(ny)))
        rib_dist = min(abs(curve_x - r) for r in (-0.52, -0.18, 0.18, 0.52))
        is_groove = rib_dist < 0.075 and ny > -0.65
        # Top sunken navel around stem
        if abs(nx) < 0.24 and -0.78 < ny < -0.35:
            return pal.c("maple", 2)
        light = -nx * 0.65 - ny * 0.55
        if is_groove:
            return pal.c("aka", 3) if light > 0.1 else pal.c("maple", 2)
        if light > 0.42:
            return pal.c("aka", 7)
        if light > 0.16:
            return pal.c("aka", 6)
        if light > -0.12:
            return pal.c("aka", 5)
        if light > -0.38:
            return pal.c("aka", 4)
        return pal.c("maple", 3)

    cv.ellipse(20.5, 24.0, 6.8, 5.4, big_pumpkin)
    # Curly woody-green pumpkin stem emerging from 3/4 top dimple
    cv.px(20, 19, pal.c("midori", 2))
    cv.px(21, 19, pal.c("midori", 1))
    cv.px(20, 18, pal.c("midori", 4))
    cv.px(21, 18, pal.c("midori", 3))
    cv.px(21, 17, pal.c("midori", 5))
    cv.px(22, 17, pal.c("midori", 3))
    cv.px(22, 16, pal.c("cha", 5))

    # Foreground-left mini cream-gold sugar pumpkin (x=4..13, y=21..29)
    def mini_pumpkin(x: int, y: int, nx: float, ny: float) -> RGBA:
        d2 = nx * nx + ny * ny
        if d2 > 0.80:
            return pal.c("cha", 1)
        rib_dist = min(abs(nx - r) for r in (-0.36, 0.0, 0.36))
        is_groove = rib_dist < 0.08 and ny > -0.55
        light = -nx * 0.6 - ny * 0.55
        if is_groove:
            return pal.c("cha", 4 if light > 0 else 3)
        if light > 0.35:
            return pal.c("yellow", 5)
        if light > 0.05:
            return pal.c("cha", 7)
        if light > -0.25:
            return pal.c("cha", 6)
        return pal.c("cha", 4)

    cv.ellipse(8.5, 25.3, 4.7, 3.8, mini_pumpkin)
    cv.px(8, 21, pal.c("green", 4))
    cv.px(9, 21, pal.c("green", 2))
    cv.px(9, 20, pal.c("green", 3))

    # Two fallen autumn maple leaves on right step
    cv.px(28, 26, pal.c("aka", 5))
    cv.px(29, 26, pal.c("maple", 4))
    cv.px(29, 27, pal.c("maple", 3))
    return cv


# ---------------------------------------------------------------------------
# 2. fm-w03-lif-milk.png — 32x16 (2x1, Class A)
# Small cream wooden doorstep milk crate holding four fresh white glass milk bottles.
# ---------------------------------------------------------------------------
def gen_milk(pal: Palette) -> Canvas:
    cv = Canvas(32, 16, pal)
    out = pal.c("wood", 1)
    shadow = pal.c("darkwood", 1)

    # Bottom-right cast shadow
    cv.rect(6, 13, 28, 14, shadow)
    cv.hline(7, 27, 15, shadow)
    cv.px(29, 13, shadow)

    # Side iron carry handle ears
    for y in (7, 8, 9):
        cv.px(3, y, pal.c("steel", 4 if y == 7 else 2))
        cv.px(27, y, pal.c("steel", 3 if y == 7 else 1))
    cv.px(2, 8, pal.c("steel", 2))
    cv.px(28, 8, pal.c("steel", 1))

    # 3/4 Open Top of Cream Wooden Crate (x=4..26, y=4..9 — 6px deep top plane)
    cv.hline(4, 26, 4, out)
    cv.hline(5, 25, 5, pal.c("straw", 4))
    # Dark interior box well (x=6..24, y=6..8) + 3 inner wooden cross-dividers
    cv.rect(6, 6, 24, 8, pal.c("wood", 1))
    for dx in (10, 15, 20):
        cv.vline(dx, 5, 8, pal.c("cedar", 3))
        cv.px(dx, 5, pal.c("straw", 4))
    # Left & right 3/4 top rim side walls
    for y in range(5, 10):
        cv.px(4, y, out)
        cv.px(5, y, pal.c("straw", 5 if y < 8 else 4))
        cv.px(25, y, pal.c("cedar", 4 if y < 8 else 3))
        cv.px(26, y, out)

    # Four fresh white glass milk bottles standing in slots:
    # Slot X starts: 6..9, 11..14, 16..19, 21..24 (4px wide each, y=1..8)
    bottle_xs = [6, 11, 16, 21]
    for idx, bx in enumerate(bottle_xs):
        # Foil cap (3 classic crimson whole-milk caps + 1 blue cream-top cap)
        if idx < 3:
            c_hi, c_mid, c_lo = pal.c("red", 5), pal.c("red", 4), pal.c("red", 2)
        else:
            c_hi, c_mid, c_lo = pal.c("blue", 5), pal.c("blue", 4), pal.c("blue", 2)
        cv.px(bx + 1, 0, c_hi)
        cv.px(bx + 2, 0, c_mid)
        cv.px(bx, 1, c_mid)
        cv.px(bx + 1, 1, c_hi)
        cv.px(bx + 2, 1, c_mid)
        cv.px(bx + 3, 1, c_lo)
        # Clear glass neck ring (y=2..3)
        cv.px(bx, 2, pal.c("tile", 2))
        cv.px(bx + 1, 2, pal.c("white", 6))
        cv.px(bx + 2, 2, pal.c("glass", 5))
        cv.px(bx + 3, 2, pal.c("tile", 1))

        cv.px(bx, 3, pal.c("tile", 2))
        cv.px(bx + 1, 3, pal.c("white", 6))
        cv.px(bx + 2, 3, pal.c("white", 4))
        cv.px(bx + 3, 3, pal.c("tile", 1))
        # Plump fresh white milk shoulder & cylinder (y=4..8)
        for y in range(4, 9):
            cv.px(bx, y, pal.c("coolwhite", 2 if y < 7 else 1))
            cv.px(bx + 1, y, pal.c("white", 6))
            cv.px(bx + 2, y, pal.c("white", 5 if y < 7 else 4))
            cv.px(bx + 3, y, pal.c("tile", 2 if y < 7 else 1))

    # Front upper top rail of crate (y=9 — drawn in front of bottle bases!)
    cv.px(4, 9, out)
    for x in range(5, 26):
        cv.px(x, 9, pal.c("straw", 5 if x < 18 else 4))
    cv.px(26, 9, out)

    # Front wooden crate elevation (y=10..14 — 5px tall slatted face)
    for y in (10, 11):
        cv.px(4, y, out)
        for x in range(5, 26):
            t = (x - 5) / 20.0
            col = pal.c("cedar", 6 if (y == 10 and t < 0.5) else (5 if t < 0.65 else 4))
            cv.px(x, y, col)
        cv.px(26, y, out)
    # Corner steel reinforcement rivets
    for rx in (5, 25):
        cv.px(rx, 10, pal.c("steel", 4))
        cv.px(rx, 13, pal.c("steel", 3))
    # Cute painted dairy farm badge in center of top slat (x=13..17, y=10..11)
    cv.hline(13, 17, 10, pal.c("red", 3))
    cv.px(13, 10, pal.c("red", 4))
    cv.hline(13, 17, 11, pal.c("blue", 3))
    cv.px(15, 10, pal.c("white", 6))
    cv.px(15, 11, pal.c("white", 5))

    # Slat gap at y=12 showing dark interior + white glass bottle bottoms peeking through!
    cv.px(4, 12, out)
    cv.px(5, 12, pal.c("cedar", 3))
    for x in range(6, 25):
        cv.px(x, 12, out)
    for bx in bottle_xs:
        cv.px(bx + 1, 12, pal.c("white", 5))
        cv.px(bx + 2, 12, pal.c("coolwhite", 3))
    for dx in (10, 15, 20):
        cv.px(dx, 12, pal.c("cedar", 2))
    cv.px(25, 12, pal.c("cedar", 2))
    cv.px(26, 12, out)

    # Lower wooden slat (y=13) & bottom contour (y=14)
    cv.px(4, 13, out)
    for x in range(5, 26):
        cv.px(x, 13, pal.c("cedar", 5 if x < 16 else (4 if x < 22 else 3)))
    cv.px(5, 13, pal.c("steel", 3))
    cv.px(25, 13, pal.c("steel", 2))
    cv.px(26, 13, out)
    cv.hline(4, 26, 14, out)
    return cv


# ---------------------------------------------------------------------------
# 3. fm-w03-lif-trash.png — 32x32 (2x2, Class A)
# Classic ribbed galvanized metal yard bins with fitted lids and wooden crate.
# ---------------------------------------------------------------------------
def gen_trash(pal: Palette) -> Canvas:
    cv = Canvas(32, 32, pal)
    shadow = pal.c("darkwood", 1)
    m_out = pal.c("ibushi", 0)

    # Grounded cast shadow
    cv.ellipse(11.0, 27.5, 8.2, 2.5, shadow)
    cv.ellipse(23.5, 28.0, 7.5, 2.3, shadow)

    # --- Back-right medium galvanized bin (x=16..28, y=4..23) ---
    for y in range(11, 23):
        for x in range(17, 28):
            if x in (17, 27) or y == 22:
                cv.px(x, y, m_out)
            elif y == 11:
                cv.px(x, y, pal.c("ibushi", 2 if x < 21 else 1))
            elif y == 14:
                cv.px(x, y, pal.c("ibushi", 6 if x < 22 else 3))
            else:
                rib = (x - 18) % 2 == 0
                base = 5 if x < 20 else (4 if x < 23 else (3 if x < 25 else 2))
                cv.px(x, y, pal.c("ibushi", min(7, base + (1 if rib else 0))))
    # Green recycling sticker badge on back bin
    cv.rect(20, 15, 23, 17, pal.c("green", 3))
    cv.px(20, 15, pal.c("green", 4))
    cv.px(21, 16, pal.c("white", 5))
    cv.px(22, 16, pal.c("green", 5))
    # Back bin 3/4 fitted conical lid (x=16..28, y=6..10)
    def lid_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d2 = nx * nx + ny * ny
        if d2 > 0.83:
            return m_out
        if ny > 0.52:
            return pal.c("ibushi", 6 if nx < 0.2 else 4)
        lgt = -nx * 0.65 - ny * 0.55
        if lgt > 0.35:
            return pal.c("ibushi", 7)
        if lgt > 0.05:
            return pal.c("ibushi", 6)
        if lgt > -0.25:
            return pal.c("ibushi", 4)
        return pal.c("ibushi", 3)

    cv.ellipse(22.0, 8.2, 6.2, 2.7, lid_shader)
    # Top lid handle on back bin
    cv.hline(21, 23, 4, m_out)
    cv.px(20, 5, m_out)
    cv.hline(21, 23, 5, pal.c("ibushi", 6))
    cv.px(24, 5, m_out)

    # --- Main tall ribbed galvanized yard bin (front-left, x=1..17, y=2..28) ---
    # Side wire carry handles
    for hy in range(13, 17):
        cv.px(1, hy, pal.c("ibushi", 5 if hy == 13 else 2))
        cv.px(2, hy, m_out)
        cv.px(17, hy, pal.c("ibushi", 4 if hy == 13 else 1))
    # Cylindrical corrugated zinc body (x=3..16, y=10..28)
    for y in range(10, 29):
        x0, x1 = (4, 15) if y == 28 else (3, 16)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 28 or (y == 27 and x in (4, 15)):
                cv.px(x, y, m_out)
            elif y == 11:
                # Crisp 1px under-lid cast shadow
                cv.px(x, y, pal.c("ibushi", 2 if x < 8 else 1))
            elif y in (14, 23):
                # Rolled horizontal reinforcing hoops
                t = (x - 3) / 13.0
                cv.px(x, y, pal.c("ibushi", 7 if t < 0.35 else (5 if t < 0.68 else 3)))
            else:
                # Cylindrical base shading + vertical corrugation flutes
                if x in (5, 6):
                    base = 6
                elif x in (4, 7, 8):
                    base = 5
                elif x in (9, 10, 11):
                    base = 4
                elif x in (12, 13):
                    base = 3
                else:
                    base = 2
                flute = 1 if x in (5, 8, 11, 14) else (-1 if x in (7, 10, 13) else 0)
                cv.px(x, y, pal.c("ibushi", max(1, min(7, base + flute))))
    # Main bin 3/4 fitted domed zinc lid (x=2..17, y=4..10 — 7px deep 3/4 top!)
    cv.ellipse(9.5, 7.2, 7.6, 3.4, lid_shader)
    cv.hline(4, 15, 9, pal.c("ibushi", 6))
    cv.hline(11, 15, 9, pal.c("ibushi", 4))
    cv.hline(4, 15, 10, m_out)
    # Central top loop handle on main lid (x=8..11, y=2..5)
    cv.hline(8, 11, 2, m_out)
    cv.px(7, 3, m_out)
    cv.px(8, 3, pal.c("ibushi", 7))
    cv.px(9, 3, pal.c("ibushi", 7))
    cv.px(10, 3, pal.c("ibushi", 5))
    cv.px(11, 3, pal.c("ibushi", 3))
    cv.px(12, 3, m_out)
    cv.px(8, 4, m_out)
    cv.px(11, 4, m_out)
    cv.px(8, 5, pal.c("ibushi", 3))
    cv.px(11, 5, pal.c("ibushi", 2))

    # --- Foreground-right slatted wooden recycling crate (x=15..30, y=16..29) ---
    w_out = pal.c("wood", 0)
    # Open 3/4 crate top rim & dark interior (y=17..22 — 6px deep top)
    cv.rect(15, 17, 30, 22, w_out)
    cv.hline(16, 29, 18, pal.c("floorwood", 4))
    cv.rect(17, 19, 28, 21, pal.c("wood", 1))
    for y in range(18, 23):
        cv.px(16, y, pal.c("cedar", 5))
        cv.px(29, y, pal.c("floorwood", 3))
    # Bundled newspapers on left side of crate (x=17..22, y=16..21)
    cv.rect(17, 17, 22, 21, pal.c("kinari", 4))
    cv.hline(17, 22, 17, pal.c("kinari", 5))
    cv.hline(18, 22, 16, pal.c("kinari", 5))
    cv.hline(17, 22, 19, pal.c("kinari", 2))
    # Twine cross tying newspapers
    cv.vline(19, 16, 21, pal.c("cha", 4))
    cv.hline(17, 22, 18, pal.c("cha", 5))
    # Two empty glass bottles sticking out on right side of crate (x=24..28, y=15..21)
    # Green glass bottle (x=24..25)
    cv.px(24, 15, pal.c("green", 5))
    cv.px(25, 15, pal.c("green", 3))
    for y in range(16, 22):
        cv.px(23 if y >= 18 else 24, y, pal.c("green", 4))
        cv.px(24, y, pal.c("green", 5 if y < 20 else 4))
        cv.px(25, y, pal.c("green", 2))
    # Clear aqua bottle (x=27..28)
    cv.px(27, 16, pal.c("white", 6))
    cv.px(28, 16, pal.c("glass", 4))
    for y in range(17, 22):
        cv.px(27, y, pal.c("glass", 6))
        cv.px(28, y, pal.c("glass", 4))

    # Crate front top rail (y=22)
    cv.px(15, 22, w_out)
    for x in range(16, 30):
        cv.px(x, 22, pal.c("cedar", 6 if x < 24 else 4))
    cv.px(30, 22, w_out)
    # Crate slatted front face (y=23..29)
    for y in range(23, 29):
        cv.px(15, y, w_out)
        cv.px(30, y, w_out)
        if y == 26:
            # Slat gap
            cv.px(16, y, pal.c("floorwood", 3))
            for x in range(17, 29):
                cv.px(x, y, pal.c("wood", 1))
            cv.px(24, y, pal.c("green", 2))
            cv.px(27, y, pal.c("glass", 3))
            cv.px(29, y, pal.c("floorwood", 2))
        else:
            for x in range(16, 30):
                t = (x - 16) / 13.0
                cv.px(x, y, pal.c("floorwood", 5 if (y in (23, 27) and t < 0.5) else (4 if t < 0.65 else 2)))
    cv.hline(15, 30, 29, w_out)
    return cv


# ---------------------------------------------------------------------------
# 4. fm-w03-lif-wood.png — 48x32 (3x2, Class A)
# Iron-framed covered outdoor firewood rack stacked neatly with split birch logs.
# ---------------------------------------------------------------------------
def gen_wood(pal: Palette) -> Canvas:
    cv = Canvas(48, 32, pal)
    shadow = pal.c("darkwood", 1)
    fe_out = pal.c("kuro", 0)

    # Grounded cast shadow under & to bottom-right of raised iron rack
    cv.rect(5, 28, 45, 30, shadow)
    cv.hline(6, 46, 29, shadow)
    cv.hline(43, 46, 27, shadow)

    # 3/4 Top layer of stacked split birch logs receding back under hood (x=6..41, y=9..13)
    log_cols = [6, 10, 14, 19, 23, 28, 32, 37]
    widths = [4, 4, 5, 4, 5, 4, 5, 5]
    for idx, (lx, lw) in enumerate(zip(log_cols, widths)):
        is_birch = idx % 3 != 1
        for y in range(9, 14):
            shade = 0 if y <= 10 else 1
            for dx in range(lw):
                x = lx + dx
                if dx == lw - 1:
                    cv.px(x, y, pal.c("darkwood", 1))
                elif is_birch:
                    if dx == 0:
                        c = pal.c("coolwhite", 3 + shade)
                    elif dx == 1:
                        c = pal.c("white", 4 + shade)
                    else:
                        c = pal.c("coolwhite", 2 + shade)
                    if (x + y * 3) % 7 == 0 and y >= 11:
                        c = pal.c("kuro", 2)  # birch bark lenticel dash
                    cv.px(x, y, c)
                else:
                    # Split inner wood / oak bark top
                    c = pal.c("cedar", (4 + shade) if dx < 2 else (2 + shade))
                    cv.px(x, y, c)

    # Front elevation mosaic of neatly stacked split birch & oak log ends (x=6..41, y=13..25)
    cv.rect(6, 13, 41, 25, pal.c("darkwood", 0))
    courses = [
        # (y0, y1, list of (x0, x1, bark_kind: 'birch_top'|'birch_bot'|'oak'|'round'))
        (22, 25, [(6, 10, "birch_bot"), (11, 15, "oak"), (16, 20, "birch_top"), (21, 24, "round"),
                  (25, 29, "birch_bot"), (30, 35, "birch_top"), (36, 41, "oak")]),
        (19, 21, [(6, 9, "oak"), (10, 14, "birch_top"), (15, 18, "round"), (19, 23, "birch_bot"),
                  (24, 28, "oak"), (29, 33, "birch_top"), (34, 37, "round"), (38, 41, "birch_bot")]),
        (16, 18, [(6, 10, "birch_top"), (11, 14, "round"), (15, 19, "birch_bot"), (20, 24, "birch_top"),
                  (25, 28, "oak"), (29, 34, "birch_bot"), (35, 41, "birch_top")]),
        (13, 15, [(6, 9, "round"), (10, 14, "birch_bot"), (15, 19, "oak"), (20, 23, "birch_top"),
                  (24, 28, "birch_bot"), (29, 32, "round"), (33, 37, "birch_top"), (38, 41, "oak")]),
    ]
    for y0, y1, billets in courses:
        for x0, x1, kind in billets:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    # Leave 1px dark crevice corner so billets look cylindrical/split, not brick-flat
                    if (x == x1 and y == y1) or (kind == "round" and x == x0 and y == y1):
                        cv.px(x, y, pal.c("darkwood", 1))
                        continue
                    if kind == "birch_top" and y == y0:
                        cv.px(x, y, pal.c("white", 6 if x < (x0 + x1) // 2 + 1 else 4))
                    elif kind == "birch_bot" and y == y1:
                        cv.px(x, y, pal.c("white", 5 if x < (x0 + x1) // 2 + 1 else 3))
                    elif kind == "oak" and (y == y0 or x == x0):
                        cv.px(x, y, pal.c("wood", 3 if y == y0 else 2))
                    elif kind == "round" and (x == x0 or y == y0):
                        cv.px(x, y, pal.c("white", 5) if (x0 + y0) % 2 == 0 else pal.c("wood", 3))
                    else:
                        # Golden-cream split birch heartwood face
                        lit = (x - x0) <= (x1 - x0) // 2 and y < y1
                        if lit and y0 >= 16:
                            col = pal.c("straw", 5) if (x + y) % 3 != 0 else pal.c("cha", 7)
                        elif x < x1:
                            col = pal.c("cedar", 6 if y < y1 else 5)
                        else:
                            col = pal.c("cedar", 4)
                        # Growth-ring pith dot in center of thicker logs
                        if x == (x0 + x1) // 2 and y == (y0 + y1) // 2 and (x1 - x0) >= 4:
                            col = pal.c("cha", 4)
                        cv.px(x, y, col)

    # Wrought-iron raised bottom cradle rail (y=26..27) + 3 iron feet (y=26..29)
    cv.hline(4, 43, 26, pal.c("kuro", 4))
    cv.hline(4, 43, 27, fe_out)
    for fx in (4, 23, 41):
        fw = 3 if fx != 23 else 2
        for dx in range(fw):
            cv.px(fx + dx, 27, pal.c("kuro", 3 if dx == 0 else 1))
            cv.px(fx + dx, 28, pal.c("kuro", 3 if dx == 0 else 1))
            cv.px(fx + dx, 29, fe_out)
        cv.px(fx - 1 if fx > 4 else fx + fw, 28, fe_out)

    # Wrought-iron vertical side uprights (x=4..5 and x=42..43, y=9..29) + side scrolls
    for y in range(9, 29):
        cv.px(3, y, fe_out if y in (11, 12, 24, 25) else cv.get(3, y))
        cv.px(4, y, pal.c("kuro", 5 if y > 10 else 2))
        cv.px(5, y, fe_out)
        cv.px(42, y, pal.c("kuro", 4 if y > 10 else 2))
        cv.px(43, y, fe_out)
    # Iron corner gusset brackets & rivets
    for by in (11, 25):
        cv.px(6, by, pal.c("kuro", 4))
        cv.px(41, by, pal.c("kuro", 3))
    cv.px(4, 11, pal.c("steel", 6))
    cv.px(42, 11, pal.c("steel", 5))
    cv.px(4, 26, pal.c("steel", 5))
    cv.px(42, 26, pal.c("steel", 4))

    # 3/4 Pitched Corrugated Iron Weather-Cover Roof Hood (x=2..45, y=2..10 — 8px deep 3/4 roof!)
    cv.hline(3, 44, 2, fe_out)
    for y in range(3, 8):
        x0 = 3 if y < 5 else 2
        x1 = 44 if y < 5 else 45
        cv.px(x0, y, fe_out)
        cv.px(x1, y, fe_out)
        for x in range(x0 + 1, x1):
            t = (x - 3) / 41.0
            mod = (x - 3) % 4
            # Standing-seam / corrugated metal roof profile
            if mod == 0:
                idx = 6 if t < 0.55 else 5
            elif mod == 1:
                idx = 5 if t < 0.45 else 4
            elif mod == 2:
                idx = 4 if t < 0.5 else 3
            else:
                idx = 2
            if y == 3:
                idx = min(7, idx + 1)
            cv.px(x, y, pal.c("ibushi", idx))
    # Front roof overhang eaves lip (y=8..9) + 1px dark eaves cast shadow (y=10)
    cv.px(2, 8, fe_out)
    for x in range(3, 45):
        mod = (x - 3) % 4
        cv.px(x, 8, pal.c("ibushi", 7 if (x < 24 and mod == 0) else (6 if x < 34 else 4)))
    cv.px(45, 8, fe_out)
    cv.hline(2, 45, 9, pal.c("kuro", 1))
    cv.px(2, 9, fe_out)
    cv.px(45, 9, fe_out)
    for x in range(5, 43):
        if x not in (5, 42):
            cv.px(x, 10, pal.c("darkwood", 0))
    return cv


# ---------------------------------------------------------------------------
# 5. fm-w03-lif-wheel.png — 32x32 (2x2, Class A)
# Leaning vintage wooden wagon wheel framed by blooming red poppies and lavender.
# ---------------------------------------------------------------------------
def gen_wheel(pal: Palette) -> Canvas:
    cv = Canvas(32, 32, pal)
    shadow = pal.c("darkwood", 1)

    # Grounded shadow behind/under raised stone flowerbed
    cv.rect(4, 28, 29, 30, shadow)
    cv.hline(5, 28, 30, shadow)

    # Back & side raised garden bed soil + mossy back curb (x=3..28, y=18..25)
    cv.ellipse(15.5, 22.0, 12.5, 4.5, pal.c("soil", 1))
    cv.ellipse(15.5, 22.5, 11.2, 3.4, pal.c("soil", 2))
    # Back lavender wands rising on left (x=2..8, y=11..20) and right (x=22..29, y=10..21)
    lavender_stems = [
        (3, 13, 19), (5, 11, 18), (7, 14, 19),
        (23, 12, 19), (25, 10, 19), (27, 12, 20), (29, 14, 21),
    ]
    for sx, y_top, y_bot in lavender_stems:
        for y in range(y_top, y_bot + 1):
            if y < y_top + 5:
                # Fragrant purple-blue lavender florets
                c = pal.c("navy", 5 if (y - y_top) % 2 == 0 else 4)
                if (sx + y) % 3 == 0:
                    c = pal.c("pink", 3)
                cv.px(sx, y, c)
                if (y - y_top) in (1, 3):
                    cv.px(sx - 1 if sx > 15 else sx + 1, y, pal.c("navy", 3))
            else:
                cv.px(sx, y, pal.c("moss", 3 if y < y_bot - 1 else 2))

    # --- Leaning Vintage Wooden Wagon Wheel (cx=15.0, cy=13.5, rx=10.2, ry=9.8) ---
    cx, cy = 15.0, 13.5
    rx, ry = 10.2, 9.8

    # 1) 3/4 Back/right iron-tire & oak rim depth offset (+1px right, +0.5px down)
    for y in range(2, 25):
        for x in range(4, 28):
            nx = (x - (cx + 1.1)) / rx
            ny = (y - (cy + 0.5)) / ry
            r = math.hypot(nx, ny)
            if 0.77 <= r <= 1.03:
                cv.px(x, y, pal.c("ibushi", 1 if nx + ny > 0 else 3))

    # 2) 8 Wooden spokes radiating from central hub to felloe ring
    spoke_targets = [
        (15, 4), (22, 7), (24, 13), (22, 20),
        (15, 22), (8, 20), (6, 13), (8, 7),
    ]
    for tx, ty in spoke_targets:
        # Shadow side offset by 1px, then lit oak spoke
        if tx == 15:
            cv.line(16, 13, tx + 1, ty, pal.c("wood", 1))
        else:
            cv.line(15, 14, tx, ty + 1, pal.c("wood", 1))
        cv.line(15, 13, tx, ty, pal.c("cedar", 5) if tx + ty < 29 else pal.c("floorwood", 4))

    # 3) Wooden felloe ring + outer iron tire band
    for y in range(2, 25):
        for x in range(3, 27):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if 0.74 <= r <= 1.03:
                lgt = -nx * 0.65 - ny * 0.55
                if r >= 0.92:
                    # Outer forged iron tire band
                    c = pal.c("ibushi", 5 if lgt > 0.35 else (3 if lgt > -0.1 else 0))
                elif r <= 0.79:
                    # Inner rim contour
                    c = pal.c("wood", 1 if lgt < 0.1 else 2)
                else:
                    # Weathered oak wooden felloe
                    c = pal.c("cedar", 5) if lgt > 0.32 else (
                        pal.c("floorwood", 4) if lgt > 0.0 else (
                            pal.c("wood", 3) if lgt > -0.3 else pal.c("wood", 2)
                        )
                    )
                cv.px(x, y, c)

    # 4) Protruding 3/4 central wooden & iron-banded hub (x=12..18, y=11..16)
    cv.rect(13, 11, 17, 15, pal.c("wood", 1))
    cv.rect(13, 12, 16, 14, pal.c("floorwood", 4))
    cv.px(13, 11, pal.c("ibushi", 5))
    cv.px(14, 11, pal.c("cedar", 6))
    cv.px(15, 11, pal.c("ibushi", 4))
    cv.px(13, 12, pal.c("cedar", 5))
    cv.px(17, 12, pal.c("ibushi", 2))
    cv.px(17, 13, pal.c("ibushi", 1))
    cv.px(17, 14, pal.c("ibushi", 1))
    # Dark axle bore shifted slightly forward-left in 3/4 view
    cv.px(14, 13, pal.c("darkwood", 0))
    cv.px(15, 13, pal.c("darkwood", 0))
    cv.px(15, 14, pal.c("ibushi", 3))

    # --- Lush Poppy Foliage & Blooming Red Poppies framing wheel base (y=18..26) ---
    leaf_clusters = [
        (4, 21), (6, 20), (8, 22), (10, 21), (12, 23), (14, 22),
        (17, 23), (19, 21), (21, 22), (24, 21), (26, 22),
    ]
    for lx, ly in leaf_clusters:
        cv.px(lx, ly, pal.c("green", 3))
        cv.px(lx + 1, ly, pal.c("foliage", 3))
        cv.px(lx, ly + 1, pal.c("foliage", 2))
        cv.px(lx + 1, ly + 1, pal.c("foliage", 1))

    poppies = [
        (5, 19), (9, 21), (13, 22), (20, 20), (24, 21),
    ]
    for px0, py0 in poppies:
        # 3x3 ruffled scarlet poppy blossom with dark indigo-plum center
        cv.px(px0, py0, pal.c("red", 5))
        cv.px(px0 + 1, py0, pal.c("red", 4))
        cv.px(px0 + 2, py0, pal.c("red", 3))
        cv.px(px0, py0 + 1, pal.c("red", 4))
        cv.px(px0 + 1, py0 + 1, pal.c("ink", 0))  # classic dark poppy center!
        cv.px(px0 + 2, py0 + 1, pal.c("maple", 4))
        cv.px(px0, py0 + 2, pal.c("red", 3))
        cv.px(px0 + 1, py0 + 2, pal.c("maple", 4))
        cv.px(px0 + 2, py0 + 2, pal.c("maple", 2))

    # --- 3/4 Mossy Fieldstone Front Flowerbed Curb (x=3..28, y=24..29) ---
    stones = [(3, 7), (8, 12), (13, 17), (18, 22), (23, 28)]
    for idx, (sx0, sx1) in enumerate(stones):
        for y in range(25, 30):
            for x in range(sx0, sx1 + 1):
                if y == 29 or x == sx0 and idx == 0 or x == sx1 and idx == len(stones) - 1:
                    cv.px(x, y, pal.c("stone", 0))
                elif x == sx1:
                    cv.px(x, y, pal.c("stone", 1))
                elif y == 25:
                    # 3/4 top bevel of curb stone (with occasional moss patch)
                    if (idx + x) % 5 == 0:
                        cv.px(x, y, pal.c("moss", 4))
                    else:
                        cv.px(x, y, pal.c("stone", 5 if x < 20 else 4))
                elif y == 26:
                    cv.px(x, y, pal.c("stone", 4 if x < sx1 - 1 else 3))
                else:
                    if y == 28 and (x + idx) % 4 == 0:
                        cv.px(x, y, pal.c("moss", 2))
                    else:
                        cv.px(x, y, pal.c("stone", 3 if x < 18 else 2))
    return cv


# ---------------------------------------------------------------------------
# 6. fm-w03-lif-faucet.png — 32x32 (2x2, Class A)
# Red-brick garden standpipe tap with stone catch-basin and green watering pail.
# ---------------------------------------------------------------------------
def gen_faucet(pal: Palette) -> Canvas:
    cv = Canvas(32, 32, pal)
    shadow = pal.c("darkwood", 1)
    s_out = pal.c("stone", 0)
    b_out = pal.c("brick", 0)

    # Grounded cast shadow
    cv.rect(5, 28, 29, 30, shadow)
    cv.ellipse(25.5, 28.5, 5.5, 2.0, shadow)

    # --- Stone Catch-Basin (x=4..24, y=17..29) ---
    # 3/4 rectangular stone rim plane (y=17..24 — 8px deep Class A top!)
    cv.rect(4, 17, 24, 24, s_out)
    for y in range(18, 24):
        for x in range(5, 24):
            c = pal.c("stone", 6 if (y == 18 or x <= 6 or y == 24 and x < 17) else (5 if x < 18 else 4))
            if x in (11, 18) and y in (18, 24):
                c = pal.c("stone", 3)  # chiselled stone block joint
            cv.px(x, y, c)
    # Recessed water pool inside catch-basin (x=7..21, y=19..23)
    cv.hline(7, 21, 19, pal.c("stone", 1))  # 3/4 inner north stone drop wall
    cv.hline(7, 21, 20, pal.c("glass", 3))
    for y in range(21, 24):
        for x in range(7, 22):
            cv.px(x, y, pal.c("glass", 4 if (x + y) % 2 == 0 else 5))
    # Concentric water ripple ring beneath faucet drip around (17, 21)
    for rx, ry in ((16, 21), (18, 21), (17, 20), (17, 22), (15, 22)):
        cv.px(rx, ry, pal.c("glass", 6))
    cv.px(17, 21, pal.c("white", 6))
    # Front stone trough wall (x=4..24, y=25..29 — 5px tall elevation)
    for y in range(25, 30):
        for x in range(4, 25):
            if x in (4, 24) or y == 29:
                cv.px(x, y, s_out)
            elif x in (11, 18):
                cv.px(x, y, pal.c("stone", 1))
            elif y == 25:
                cv.px(x, y, pal.c("stone", 4 if x < 18 else 3))
            else:
                if y >= 27 and x in (6, 7, 19):
                    cv.px(x, y, pal.c("moss", 2))
                else:
                    cv.px(x, y, pal.c("stone", 3 if x < 15 else 2))

    # --- Red-Brick Standpipe Column (x=3..14, y=2..24) ---
    # Overhanging Class A 3/4 Stone Cap Slab (x=3..14, y=2..7 — 6px deep top!)
    cv.rect(3, 2, 14, 7, s_out)
    for y in range(3, 6):
        for x in range(4, 14):
            cv.px(x, y, pal.c("stone", 6 if x + y < 13 else 5))
    for x in range(4, 14):
        cv.px(x, 6, pal.c("white", 5) if x < 10 else pal.c("stone", 5))  # bright front bevel
        cv.px(x, 7, pal.c("stone", 3 if x < 10 else 2))  # front slab thickness
    cv.hline(3, 14, 7, pal.c("stone", 2))
    cv.px(3, 7, s_out)
    cv.px(14, 7, s_out)

    # Running-bond Red-Brick Shaft (x=4..13, y=8..24)
    for y in range(8, 25):
        cv.px(4, y, b_out)
        cv.px(13, y, b_out)
        if y == 8:
            # 1px under-cap shadow
            for x in range(5, 13):
                cv.px(x, y, pal.c("brick", 1))
            continue
        course = (y - 9) // 3
        is_mortar_h = (y - 9) % 3 == 2
        v_joint = 9 if course % 2 == 0 else 7
        for x in range(5, 13):
            if y == 24:
                cv.px(x, y, pal.c("brick", 1))
            elif is_mortar_h or x == v_joint:
                cv.px(x, y, pal.c("cedar", 4 if x < 10 else 3))
            else:
                if x <= 7:
                    c = pal.c("brick", 5) if (course + x) % 3 != 0 else pal.c("aka", 5)
                elif x <= 10:
                    c = pal.c("brick", 4)
                else:
                    c = pal.c("brick", 2)
                cv.px(x, y, c)

    # --- Ornate Brass Garden Tap / Spout (x=11..19, y=10..17) ---
    # Wall escutcheon plate
    cv.rect(11, 12, 13, 15, pal.c("cha", 2))
    cv.px(11, 12, pal.c("yellow", 5))
    cv.px(12, 13, pal.c("cha", 6))
    cv.px(12, 14, pal.c("cha", 4))
    # Brass T-bar turn handle (x=13..17, y=10..12)
    cv.hline(13, 17, 10, pal.c("yellow", 5))
    cv.px(17, 10, pal.c("cha", 6))
    cv.hline(13, 17, 11, pal.c("cha", 3))
    cv.px(15, 11, pal.c("cha", 6))
    cv.px(15, 12, pal.c("cha", 5))
    # Curved brass spout + sparkling water droplet
    cv.hline(13, 17, 13, pal.c("yellow", 5))
    cv.px(17, 13, pal.c("cha", 6))
    cv.hline(13, 18, 14, pal.c("cha", 5))
    cv.px(18, 14, pal.c("cha", 6))
    cv.hline(14, 16, 15, pal.c("cha", 2))
    cv.px(17, 15, pal.c("cha", 5))
    cv.px(18, 15, pal.c("cha", 2))
    # Falling water droplet
    cv.px(17, 17, pal.c("white", 6))
    cv.px(17, 18, pal.c("glass", 5))

    # --- Green Watering Pail (foreground right, x=19..30, y=13..29) ---
    p_out = pal.c("midori", 0)
    # Tapered cylindrical green pail body (y=19..29)
    for y in range(19, 30):
        inset = 1 if y >= 25 else 0
        x0, x1 = 20 + inset, 29 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 29 or (y == 28 and x in (x0 + 1, x1 - 1)):
                cv.px(x, y, p_out)
            elif y == 24:
                # Rolled bead band
                cv.px(x, y, pal.c("green", 5 if x < 25 else 2))
            else:
                if x <= x0 + 2:
                    c = pal.c("green", 4)
                elif x <= x0 + 4:
                    c = pal.c("midori", 4)
                elif x <= x1 - 2:
                    c = pal.c("green", 2)
                else:
                    c = pal.c("midori", 2)
                cv.px(x, y, c)
    # 3/4 Elliptical open top of pail filled with water (x=20..29, y=16..20 — 5px deep!)
    def pail_top(x: int, y: int, nx: float, ny: float) -> RGBA:
        d2 = nx * nx + ny * ny
        if d2 > 0.78:
            return pal.c("steel", 6) if nx + ny < 0.1 else p_out
        if ny < -0.25:
            return pal.c("midori", 2)
        if nx < -0.15 and ny < 0.25:
            return pal.c("white", 6)
        return pal.c("glass", 5 if nx < 0.25 else 4)

    cv.ellipse(24.5, 18.0, 5.0, 2.4, pail_top)
    # Arched wire bail handle + wooden grip (y=13..18)
    cv.px(19, 17, pal.c("steel", 4))
    cv.px(19, 16, pal.c("steel", 5))
    cv.px(20, 15, pal.c("steel", 5))
    cv.px(21, 14, pal.c("steel", 5))
    cv.px(22, 14, pal.c("steel", 4))
    # Wooden grip at top center of wire handle
    cv.hline(23, 26, 13, pal.c("cha", 7))
    cv.hline(23, 26, 14, pal.c("cha", 4))
    cv.px(27, 14, pal.c("steel", 4))
    cv.px(28, 15, pal.c("steel", 4))
    cv.px(29, 16, pal.c("steel", 3))
    cv.px(30, 17, pal.c("steel", 2))
    return cv


# ---------------------------------------------------------------------------
# 7. fm-w03-lif-bench.png — 48x16 (3x1, Class A)
# Simple sturdy half-log country porch seat with pair of muddy garden clogs.
# ---------------------------------------------------------------------------
def gen_bench(pal: Palette) -> Canvas:
    cv = Canvas(48, 16, pal)
    shadow = pal.c("darkwood", 1)
    w_out = pal.c("darkwood", 0)

    # Grounded cast shadow underneath the half-log arch & beside legs/clogs
    cv.rect(5, 11, 45, 14, shadow)
    cv.hline(14, 34, 10, shadow)
    cv.hline(17, 31, 15, shadow)

    # Two sturdy short notched cylindrical log support legs (left x=6..12, right x=35..41, y=8..14)
    for lx0 in (6, 35):
        # Back bark depth extending right-upward
        cv.rect(lx0 + 1, 8, lx0 + 6, 13, pal.c("wood", 2))
        cv.vline(lx0 + 6, 9, 13, w_out)
        # Round front end-grain cross-section (5x5 disc at lx0..lx0+5, y=9..13)
        for y in range(9, 14):
            for x in range(lx0, lx0 + 6):
                edge = x in (lx0, lx0 + 5) or y in (9, 13)
                corner = x in (lx0, lx0 + 5) and y in (9, 13)
                if corner:
                    if x == lx0 + 5 and y == 9:
                        cv.px(x, y, pal.c("wood", 1))
                    continue
                if edge:
                    cv.px(x, y, w_out if (y == 13 or x == lx0 + 5) else pal.c("wood", 2))
                else:
                    is_pith = x == lx0 + 2 and y == 11
                    cv.px(x, y, pal.c("cha", 4) if is_pith else pal.c("cedar", 5 if x < lx0 + 3 else 4))

    # --- Split Half-Log Porch Seat Slab (x=2..44, y=1..9) ---
    # Back live-edge bark rim (y=1)
    cv.hline(4, 42, 1, pal.c("wood", 2))
    cv.px(3, 2, w_out)
    cv.px(43, 2, w_out)

    # Broad planed 3/4 rectangular top seat face (x=3..43, y=2..6 — 5-6px deep!)
    for y in range(2, 7):
        for x in range(4, 43):
            t = (x - 4) / 38.0
            if y == 6:
                # Crisp sunlit front planed lip
                c = pal.c("straw", 5) if t < 0.55 else pal.c("cedar", 6)
            elif y == 2 and t < 0.65:
                c = pal.c("cedar", 6)
            else:
                c = pal.c("cedar", 5) if t < 0.72 else pal.c("floorwood", 4)
            # Natural lengthwise timber grain streaks & tiny knots
            if y == 3 and (10 <= x <= 17 or 29 <= x <= 36):
                c = pal.c("floorwood", 4)
            elif y == 4 and (6 <= x <= 13 or 21 <= x <= 28 or 38 <= x <= 41):
                c = pal.c("floorwood", 4)
            elif y == 5 and (15 <= x <= 23 or 32 <= x <= 39):
                c = pal.c("cedar", 4)
            if (x, y) in ((14, 4), (31, 3)):
                c = pal.c("floorwood", 3)  # small wood knot
            cv.px(x, y, c)

    # Semicircular split-log left end (x=2..4, y=2..8) & right end (x=42..44, y=2..8)
    for y in range(3, 8):
        cv.px(2, y, w_out if y < 7 else CLEAR)
        cv.px(3, y, pal.c("cedar", 5 if y < 6 else 3))
        cv.px(4, y, pal.c("cha", 6) if y in (4, 5) else pal.c("cedar", 5))
        cv.px(43, y, pal.c("wood", 3 if y < 6 else 1))
        cv.px(44, y, w_out if y < 7 else CLEAR)
    cv.px(3, 8, w_out)
    cv.px(43, 8, w_out)

    # Rounded bark-covered front underside belly of the half-log (x=4..42, y=7..9)
    for x in range(4, 43):
        bark_hi = (x * 5) % 7 < 3
        cv.px(x, 7, pal.c("wood", 4 if (x < 30 and bark_hi) else 3))
        cv.px(x, 8, pal.c("wood", 3 if (x < 26 and not bark_hi) else 2))
        cv.px(x, 9, w_out)

    # --- Pair of Muddy Garden Clogs parked in front of center (x=16..30, y=8..15) ---
    # Left clog (x=16..22, y=8..14), Right clog (x=23..29, y=9..15 — 1px staggered!)
    for idx, (cx0, cy0) in enumerate(((16, 8), (23, 9))):
        # Back heel cuff & dark open foot hole (3/4 view pointing forward-left)
        cv.hline(cx0 + 3, cx0 + 5, cy0, pal.c("midori", 2))
        cv.px(cx0 + 2, cy0 + 1, pal.c("midori", 4))
        cv.px(cx0 + 3, cy0 + 1, w_out)  # dark inside opening
        cv.px(cx0 + 4, cy0 + 1, w_out)
        cv.px(cx0 + 5, cy0 + 1, pal.c("midori", 3))
        cv.px(cx0 + 6, cy0 + 1, pal.c("soil", 1))
        # Rounded olive-sage garden clog upper vamp (cy0+2..cy0+3)
        cv.px(cx0 + 1, cy0 + 2, pal.c("midori", 6))  # sunlit rounded toe
        cv.px(cx0 + 2, cy0 + 2, pal.c("midori", 5))
        cv.px(cx0 + 3, cy0 + 2, pal.c("midori", 4))
        cv.px(cx0 + 4, cy0 + 2, pal.c("midori", 3))
        cv.px(cx0 + 5, cy0 + 2, pal.c("soil", 2))  # mud splash up heel
        cv.px(cx0 + 6, cy0 + 2, pal.c("soil", 1))

        cv.px(cx0, cy0 + 3, pal.c("soil", 2))  # muddy toe bumper
        cv.px(cx0 + 1, cy0 + 3, pal.c("midori", 5))
        cv.px(cx0 + 2, cy0 + 3, pal.c("midori", 4))
        cv.px(cx0 + 3, cy0 + 3, pal.c("soil", 3))  # mud fleck on side
        cv.px(cx0 + 4, cy0 + 3, pal.c("midori", 2))
        cv.px(cx0 + 5, cy0 + 3, pal.c("soil", 1))
        # Thick mud-caked rubber sole (cy0+4..cy0+5)
        cv.hline(cx0, cx0 + 5, cy0 + 4, pal.c("soil", 2))
        cv.px(cx0 + 1, cy0 + 4, pal.c("earth", 2))
        cv.px(cx0 + 5, cy0 + 4, pal.c("soil", 1))
        cv.hline(cx0 + 1, cx0 + 4, cy0 + 5, pal.c("soil", 0))
        if idx == 1:
            cv.px(cx0 + 6, cy0 + 5, pal.c("soil", 2))  # tiny dried mud crumb
    cv.px(15, 13, pal.c("soil", 2))
    return cv


# ---------------------------------------------------------------------------
# 8. fm-w03-lif-bell.png — 16x32 (1x2, Class A)
# Mounted ornate brass farmhouse door-bell hanging on a carved wooden bracket.
# ---------------------------------------------------------------------------
def gen_bell(pal: Palette) -> Canvas:
    cv = Canvas(16, 32, pal)
    w_out = pal.c("wood", 0)
    shadow = pal.c("darkwood", 1)

    # Grounded shadow at post foot
    cv.rect(2, 29, 9, 30, shadow)
    cv.hline(3, 8, 31, shadow)

    # --- Sturdy Carved Oak Mounting Gatepost (x=1..6, y=2..29) ---
    # 3/4 Class A Chamfered Wooden Post Cap (x=1..6, y=2..6 — 5px deep top!)
    cv.hline(2, 5, 2, w_out)
    cv.px(1, 3, w_out)
    cv.hline(2, 5, 3, pal.c("cedar", 6))
    cv.px(6, 3, w_out)
    cv.px(1, 4, w_out)
    cv.hline(2, 4, 4, pal.c("floorwood", 5))
    cv.px(5, 4, pal.c("floorwood", 4))
    cv.px(6, 4, w_out)
    # Front bevel lip (y=5) & cap fascia (y=6)
    cv.px(1, 5, w_out)
    cv.hline(2, 5, 5, pal.c("straw", 5))
    cv.px(5, 5, pal.c("cedar", 5))
    cv.px(6, 5, w_out)
    cv.px(1, 6, w_out)
    cv.hline(2, 5, 6, pal.c("floorwood", 3))
    cv.px(6, 6, w_out)

    # Carved Oak Post Shaft (x=1..6, y=7..25)
    for y in range(7, 26):
        cv.px(1, y, w_out)
        cv.px(6, y, w_out)
        if y == 7:
            cv.hline(2, 5, y, pal.c("wood", 1))
        else:
            cv.px(2, y, pal.c("floorwood", 5))
            cv.px(3, y, pal.c("floorwood", 3 if 10 <= y <= 23 else 4))
            cv.px(4, y, pal.c("floorwood", 4))
            cv.px(5, y, pal.c("wood", 2))

    # Stone Plinth Foot (x=1..7, y=26..29)
    cv.hline(1, 7, 26, pal.c("stone", 5))
    cv.px(1, 26, pal.c("stone", 0))
    cv.px(7, 26, pal.c("stone", 0))
    for y in (27, 28):
        cv.px(1, y, pal.c("stone", 0))
        cv.px(2, y, pal.c("stone", 4))
        cv.px(3, y, pal.c("stone", 3))
        cv.px(4, y, pal.c("stone", 3))
        cv.px(5, y, pal.c("stone", 2))
        cv.px(6, y, pal.c("stone", 2))
        cv.px(7, y, pal.c("stone", 0))
    cv.hline(1, 7, 29, pal.c("stone", 0))

    # --- Carved Wooden & Iron Cantilever Bracket (x=5..14, y=6..14) ---
    # 3/4 Top horizontal wooden cross-arm (y=6..8) with carved scroll finial at x=13..14
    cv.hline(6, 13, 5, w_out)
    cv.hline(5, 13, 6, pal.c("cedar", 6))
    cv.px(13, 6, pal.c("floorwood", 5))
    cv.px(14, 6, w_out)
    cv.hline(5, 13, 7, pal.c("floorwood", 4))
    cv.px(14, 7, pal.c("floorwood", 3))
    cv.px(15, 7, w_out)
    cv.hline(6, 14, 8, w_out)
    # Decorative top iron scroll crest on bracket (x=8..12, y=4..5)
    cv.px(8, 4, pal.c("kuro", 4))
    cv.px(9, 4, pal.c("kuro", 5))
    cv.px(11, 4, pal.c("kuro", 4))
    # Carved diagonal S-scroll brace underneath arm (x=6..10, y=9..14)
    brace_pts = [
        (9, 9, "floorwood", 3), (8, 9, "floorwood", 4),
        (8, 10, "floorwood", 3), (7, 10, "floorwood", 4),
        (7, 11, "floorwood", 3), (6, 11, "floorwood", 4),
        (6, 12, "yellow", 5),  # brass bolt stud
        (6, 13, "wood", 2), (7, 12, "wood", 1), (9, 10, "wood", 1),
    ]
    for bx, by, rmp, idx in brace_pts:
        cv.px(bx, by, pal.c(rmp, idx))

    # --- Ornate Gleaming Brass Farmhouse Bell (x=7..14, y=9..21) ---
    b_out = pal.c("cha", 1)
    # Suspension iron/brass clevis ring (x=10..11, y=9..10)
    cv.px(10, 9, pal.c("kuro", 4))
    cv.px(11, 9, pal.c("kuro", 2))
    cv.px(10, 10, pal.c("yellow", 5))
    cv.px(11, 10, pal.c("cha", 5))

    # Bell crown (x=9..12, y=11..12)
    for y in (11, 12):
        cv.px(8, y, b_out if y == 12 else CLEAR)
        cv.px(9, y, pal.c("yellow", 5))
        cv.px(10, y, pal.c("cha", 7))
        cv.px(11, y, pal.c("cha", 5))
        cv.px(12, y, b_out)

    # Bell waist with ornate engraved rib band at y=15 (x=8..13, y=13..16)
    for y in range(13, 17):
        cv.px(8, y, b_out)
        cv.px(9, y, pal.c("yellow", 5))
        cv.px(10, y, pal.c("yellow", 5) if y == 15 else pal.c("cha", 7))
        cv.px(11, y, pal.c("cha", 7) if y == 15 else pal.c("cha", 6))
        cv.px(12, y, pal.c("cha", 5) if y == 15 else pal.c("cha", 4))
        cv.px(13, y, b_out)

    # Flaring sound-bow lip (x=7..14, y=17..19)
    for y in (17, 18):
        cv.px(7, y, b_out)
        cv.px(8, y, pal.c("yellow", 5))
        cv.px(9, y, pal.c("yellow", 5 if y == 18 else 4))
        cv.px(10, y, pal.c("cha", 7))
        cv.px(11, y, pal.c("cha", 6))
        cv.px(12, y, pal.c("cha", 5))
        cv.px(13, y, pal.c("cha", 3))
        cv.px(14, y, b_out)

    # 3/4 Elliptical underside mouth (y=19..20) + round brass clapper ball (y=19..21)
    cv.px(7, 19, b_out)
    cv.px(8, 19, pal.c("cha", 6))
    cv.hline(9, 12, 19, pal.c("darkwood", 0))  # dark hollow bell mouth
    cv.px(13, 19, pal.c("cha", 3))
    cv.px(14, 19, b_out)
    cv.px(8, 20, b_out)
    cv.px(9, 20, pal.c("darkwood", 0))
    cv.px(12, 20, pal.c("darkwood", 0))
    cv.px(13, 20, b_out)
    # Gleaming round brass clapper
    cv.px(10, 19, pal.c("yellow", 5))
    cv.px(11, 19, pal.c("cha", 6))
    cv.px(10, 20, pal.c("cha", 7))
    cv.px(11, 20, pal.c("cha", 4))
    cv.px(10, 21, b_out)
    cv.px(11, 21, b_out)

    # Braided hemp pull-cord & brass acorn pull-handle (x=10..11, y=22..28)
    cv.px(10, 22, pal.c("straw", 5))
    cv.px(10, 23, pal.c("straw", 3))
    cv.px(11, 24, pal.c("straw", 5))
    cv.px(11, 25, pal.c("straw", 3))
    # Brass acorn tassel knob
    cv.px(10, 26, pal.c("yellow", 5))
    cv.px(11, 26, pal.c("cha", 6))
    cv.px(10, 27, pal.c("cha", 6))
    cv.px(11, 27, pal.c("cha", 4))
    cv.px(10, 28, b_out)
    cv.px(11, 28, b_out)
    return cv


# ---------------------------------------------------------------------------
# 9. fm-w03-lif-sign.png — 32x48 (2x3, Class A)
# Timber garden pole topped with a gleaming copper rooster weathervane.
# ---------------------------------------------------------------------------
def gen_sign(pal: Palette) -> Canvas:
    cv = Canvas(32, 48, pal)
    shadow = pal.c("darkwood", 1)
    w_out = pal.c("wood", 0)
    s_out = pal.c("stone", 0)

    # Grounded cast shadow to bottom-right
    cv.ellipse(17.5, 44.5, 9.5, 2.3, shadow)

    # --- Class A Stone & Timber Plinth Base (x=7..21, y=36..45) ---
    # 3/4 Top stone cap surface (x=8..20, y=36..40 — 5px deep Class A top!)
    cv.rect(8, 36, 20, 40, s_out)
    for y in range(37, 40):
        for x in range(9, 20):
            cv.px(x, y, pal.c("stone", 6 if x + y < 52 else 5))
    for x in range(9, 20):
        cv.px(x, 40, pal.c("white", 4) if x < 15 else pal.c("stone", 4))
    # Front stone block elevation (x=7..21, y=41..45)
    for y in range(41, 46):
        for x in range(7, 22):
            if x in (7, 21) or y == 45:
                cv.px(x, y, s_out)
            elif x in (12, 17):
                cv.px(x, y, pal.c("stone", 1))
            elif y == 41:
                cv.px(x, y, pal.c("stone", 4 if x < 16 else 3))
            else:
                cv.px(x, y, pal.c("stone", 3 if x < 15 else 2))
    # Small grass & dandelion tufts hugging base corners
    for gx, gy, gc in ((6, 44, 3), (7, 43, 4), (7, 44, 2), (21, 44, 3), (22, 44, 2)):
        cv.px(gx, gy, pal.c("green", gc))
    cv.px(6, 43, pal.c("yellow", 5))

    # --- Sturdy Squared Timber Pole (x=12..16, y=13..38) ---
    # Timber base collar
    cv.rect(11, 36, 17, 38, w_out)
    cv.hline(12, 16, 37, pal.c("floorwood", 4))
    cv.px(12, 37, pal.c("cedar", 5))
    for y in range(14, 37):
        if y in (15, 31):
            # Forged iron pole bands
            cv.px(12, y, pal.c("kuro", 0))
            cv.px(13, y, pal.c("kuro", 5))
            cv.px(14, y, pal.c("kuro", 4))
            cv.px(15, y, pal.c("kuro", 2))
            cv.px(16, y, pal.c("kuro", 0))
        else:
            cv.px(12, y, w_out)
            cv.px(13, y, pal.c("cedar", 6 if y < 26 else 5))
            cv.px(14, y, pal.c("floorwood", 3 if y % 6 == 0 else 4))
            cv.px(15, y, pal.c("wood", 3))
            cv.px(16, y, w_out)
    # Turned wooden finial cap at top of timber pole (x=11..17, y=13..14)
    cv.hline(12, 16, 12, w_out)
    cv.px(11, 13, w_out)
    cv.hline(12, 15, 13, pal.c("cedar", 6))
    cv.px(16, 13, pal.c("floorwood", 4))
    cv.px(17, 13, w_out)
    cv.hline(11, 17, 14, w_out)
    cv.hline(12, 16, 14, pal.c("floorwood", 3))

    # --- Left Small Pointed Wooden Trail Arrow Tab (x=5..12, y=21..24) ---
    cv.hline(7, 12, 21, w_out)
    cv.px(6, 22, w_out)
    cv.hline(7, 11, 22, pal.c("cedar", 6))
    cv.px(5, 23, w_out)
    cv.hline(6, 11, 23, pal.c("floorwood", 4))
    cv.px(6, 24, w_out)
    cv.hline(7, 12, 24, w_out)

    # --- Right Projecting Arm + Hanging Farm Nameplate Signboard (x=16..30, y=15..29) ---
    # Decorative wrought-iron scroll flourish atop sign arm
    for sx, sy, si in ((19, 15, 4), (20, 15, 5), (21, 16, 3), (24, 16, 3), (25, 15, 5), (26, 15, 4)):
        cv.px(sx, sy, pal.c("kuro", si))
    # Horizontal 3/4 timber sign arm (x=16..30, y=17..18)
    cv.hline(17, 29, 16, w_out)
    cv.hline(16, 29, 17, pal.c("cedar", 6))
    cv.px(29, 17, pal.c("floorwood", 4))
    cv.px(30, 17, w_out)
    cv.hline(16, 30, 18, w_out)
    # Two iron hanging rings (x=19, x=27 at y=19)
    cv.px(19, 19, pal.c("kuro", 4))
    cv.px(27, 19, pal.c("kuro", 4))

    # Framed wooden farm nameplate plaque (x=17..29, y=20..28)
    cv.rect(17, 20, 29, 28, w_out)
    cv.hline(18, 28, 21, pal.c("cedar", 5))
    cv.hline(18, 28, 27, pal.c("wood", 3))
    for y in range(21, 28):
        cv.px(18, y, pal.c("cedar", 5))
        cv.px(28, y, pal.c("wood", 3))
    # Cream painted inner sign board (x=19..27, y=22..26)
    cv.rect(19, 22, 27, 26, pal.c("straw", 5))
    cv.hline(19, 27, 26, pal.c("straw", 4))
    # Mini red-barn / golden-wheat emblem on left (x=19..21, y=23..25)
    cv.px(20, 23, pal.c("aka", 4))
    cv.px(19, 24, pal.c("aka", 5))
    cv.px(20, 24, pal.c("cha", 6))
    cv.px(21, 24, pal.c("aka", 3))
    cv.px(19, 25, pal.c("green", 3))
    cv.px(20, 25, pal.c("cha", 5))
    cv.px(21, 25, pal.c("green", 2))
    # Crisp 2-line pixel farm-name lettering on right (x=23..26, y=23 & y=25)
    for lx in (23, 24, 26):
        cv.px(lx, 23, pal.c("wood", 1))
    for lx in (23, 25, 26):
        cv.px(lx, 25, pal.c("wood", 2))

    # --- Gleaming Copper Rooster Weathervane (x=6..23, y=1..12) ---
    # Vertical iron spindle rod + polished copper ball
    for y in range(8, 13):
        cv.px(14, y, pal.c("kuro", 4))
    # 3/4 Crossed cardinal direction arms (y=10..12)
    cv.line(8, 10, 20, 12, pal.c("kuro", 4))
    cv.line(9, 12, 19, 10, pal.c("kuro", 3))
    for cx0, cy0 in ((8, 10), (20, 12), (9, 12), (19, 10)):
        cv.px(cx0, cy0, pal.c("aka", 6))
    # Copper globe at intersection (x=13..15, y=10..11)
    cv.px(13, 10, pal.c("aka", 7))
    cv.px(14, 10, pal.c("aka", 6))
    cv.px(15, 10, pal.c("aka", 3))
    cv.px(13, 11, pal.c("aka", 5))
    cv.px(14, 11, pal.c("aka", 4))
    cv.px(15, 11, pal.c("aka", 2))

    # Horizontal copper wind arrow at y=9 (pointing left)
    cv.hline(7, 21, 9, pal.c("aka", 5))
    cv.px(6, 9, pal.c("aka", 7))
    cv.px(7, 8, pal.c("aka", 7))
    cv.px(7, 10, pal.c("aka", 4))
    cv.px(8, 9, pal.c("aka", 6))
    # Arrow tail fletching
    cv.px(20, 8, pal.c("aka", 6))
    cv.px(21, 8, pal.c("aka", 5))
    cv.px(20, 10, pal.c("aka", 4))
    cv.px(21, 10, pal.c("aka", 3))

    # Proud Gleaming Copper Rooster Silhouette facing left (x=8..22, y=1..8)
    c_out = pal.c("aka", 1)
    # Rooster body pixels (x, y, ramp, idx)
    rooster_px = [
        # Serrated comb
        (10, 1, "maple", 4), (11, 1, "aka", 6), (12, 1, "maple", 4),
        (10, 2, "aka", 6), (11, 2, "aka", 7), (12, 2, "aka", 5),
        # Beak, head, eye, wattle
        (8, 3, "yellow", 5), (9, 3, "yellow", 4),
        (10, 3, "aka", 7), (11, 3, "aka", 1), (12, 3, "aka", 5),
        (9, 4, "maple", 4),
        # Sunlit puffed copper neck & breast
        (10, 4, "aka", 7), (11, 4, "aka", 6), (12, 4, "aka", 5), (13, 4, "aka", 2),
        (9, 5, "aka", 7), (10, 5, "aka", 7), (11, 5, "aka", 6), (12, 5, "cha", 7),
        (13, 5, "aka", 5), (14, 5, "aka", 4), (15, 5, "aka", 5),
        (9, 6, "aka", 6), (10, 6, "aka", 6), (11, 6, "aka", 5), (12, 6, "cha", 6),
        (13, 6, "aka", 5), (14, 6, "aka", 4), (15, 6, "aka", 3),
        (10, 7, "aka", 2), (11, 7, "aka", 5), (12, 7, "aka", 4), (13, 7, "aka", 4), (14, 7, "aka", 2),
        # Legs onto arrow
        (12, 8, "aka", 3), (14, 8, "aka", 2),
        # Sweeping arched copper tail plumes (x=16..22, y=2..7)
        (17, 2, "aka", 7), (18, 2, "aka", 7), (19, 2, "aka", 6),
        (16, 3, "aka", 7), (17, 3, "aka", 6), (18, 3, "aka", 5), (19, 3, "aka", 6), (20, 3, "aka", 5), (21, 3, "aka", 4),
        (15, 4, "aka", 6), (16, 4, "aka", 5), (17, 4, "aka", 3), (19, 4, "aka", 5), (20, 4, "aka", 6), (21, 4, "aka", 4), (22, 4, "aka", 3),
        (16, 5, "aka", 5), (17, 5, "aka", 4), (18, 5, "aka", 3), (20, 5, "aka", 4), (21, 5, "aka", 3), (22, 5, "maple", 3),
        (16, 6, "aka", 3), (18, 6, "aka", 2), (21, 6, "aka", 2), (22, 6, "aka", 1),
    ]
    for rx, ry, rmp, idx in rooster_px:
        cv.px(rx, ry, pal.c(rmp, idx))
    # Subtle warm dark contour touches under throat/belly so silhouette is razor-crisp
    for ox, oy in ((9, 7), (15, 7)):
        cv.px_empty(ox, oy, c_out)
    return cv


# ---------------------------------------------------------------------------
# 10. fm-w03-lif-puddle.png — 32x32 (2x2, Class C, decal=true)
# Walkable country dirt-path decal of clear sky-reflecting rain puddle.
# ---------------------------------------------------------------------------
def gen_puddle(pal: Palette) -> Canvas:
    cv = Canvas(32, 32, pal)

    # Organic multi-lobe country dirt-road rain puddle field + small secondary splash
    main_lobes = [
        (12.5, 15.0, 9.5, 7.2, 1.0),
        (20.5, 14.5, 7.8, 6.2, 0.92),
        (16.0, 19.0, 8.2, 5.5, 0.85),
        (8.0, 17.5, 5.2, 4.2, 0.72),
    ]
    sub_lobe = (25.5, 25.0, 3.6, 2.5)

    def field_val(x: int, y: int) -> float:
        # Smooth metaball-free max of overlapping elliptical lobes for crisp hand-drawn curve
        best = 0.0
        for lx, ly, rx, ry, w in main_lobes:
            d = math.hypot((x - lx) / rx, (y - ly) / ry)
            v = w * (1.22 - d)
            if v > best:
                best = v
        sd = math.hypot((x - sub_lobe[0]) / sub_lobe[2], (y - sub_lobe[1]) / sub_lobe[3])
        sv = 0.78 * (1.15 - sd)
        if sv > best:
            best = sv
        return best

    fgrid = [[field_val(x, y) for x in range(32)] for y in range(32)]

    for y in range(32):
        for x in range(32):
            v = fgrid[y][x]
            if v < 0.16:
                continue  # transparent outside dirt apron
            # North-vs-south gradient to detect 3/4 north recessed mud lip!
            v_up = fgrid[y - 1][x] if y > 0 else 0.0
            v_dn = fgrid[y + 1][x] if y < 31 else 0.0
            is_north_bank = v_up < v - 0.05
            is_south_bank = v_dn < v - 0.05

            if v < 0.24:
                # Outer soft damp dirt-path apron
                cv.px(x, y, pal.c("earth", 3 if (x + y) % 3 != 0 else 2))
            elif v < 0.33:
                # Wet dark mud rim
                cv.px(x, y, pal.c("soil", 1 if is_north_bank else 2))
            elif v < 0.43:
                # 3/4 Shallow submerged north bank shelf vs glistening south water edge
                if is_north_bank:
                    cv.px(x, y, pal.c("tile", 2))
                elif is_south_bank:
                    cv.px(x, y, pal.c("tile", 5))
                else:
                    cv.px(x, y, pal.c("tile", 3))
            else:
                # Clear sky-reflecting rainwater interior
                # Fluffy diagonal spring cloud reflection drifting across upper-left/center
                cloud_d1 = math.hypot((x - 12.0) / 4.6, (y - 13.2) / 2.3)
                cloud_d2 = math.hypot((x - 16.5) / 3.8, (y - 14.5) / 2.1)
                cloud = min(cloud_d1, cloud_d2)
                if cloud < 0.62:
                    cv.px(x, y, pal.c("coolwhite", 5))
                elif cloud < 0.95:
                    cv.px(x, y, pal.c("glass", 6))
                elif y < 14:
                    cv.px(x, y, pal.c("blue", 4))
                elif y < 18:
                    cv.px(x, y, pal.c("blue", 5) if (x + y) % 5 != 0 else pal.c("glass", 5))
                else:
                    cv.px(x, y, pal.c("glass", 5) if x < 18 else pal.c("tile", 5))

    # Crisp horizontal water-surface shimmer lines
    cv.hline(9, 13, 17, pal.c("glass", 6))
    cv.px(11, 17, pal.c("white", 5))
    cv.hline(18, 21, 12, pal.c("glass", 6))
    cv.px(25, 25, pal.c("glass", 6))

    # Two smooth river pebbles on left mud bank + tiny floating green leaf on right
    cv.px(5, 19, pal.c("stone", 5))
    cv.px(6, 19, pal.c("stone", 3))
    cv.px(7, 21, pal.c("stone", 4))
    cv.px(22, 16, pal.c("midori", 5))
    cv.px(23, 16, pal.c("midori", 3))
    return cv


# ---------------------------------------------------------------------------
# Preview Contact Sheet Builder (5x2 grid, 4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, Callable[[Palette], Canvas]]] = [
    ("fm-w03-lif-pumpk.png", 32, 32, gen_pumpk),
    ("fm-w03-lif-milk.png", 32, 16, gen_milk),
    ("fm-w03-lif-trash.png", 32, 32, gen_trash),
    ("fm-w03-lif-wood.png", 48, 32, gen_wood),
    ("fm-w03-lif-wheel.png", 32, 32, gen_wheel),
    ("fm-w03-lif-faucet.png", 32, 32, gen_faucet),
    ("fm-w03-lif-bench.png", 48, 16, gen_bench),
    ("fm-w03-lif-bell.png", 16, 32, gen_bell),
    ("fm-w03-lif-sign.png", 32, 48, gen_sign),
    ("fm-w03-lif-puddle.png", 32, 32, gen_puddle),
]


def build_preview_4x(written: list[Path], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 236, 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 30, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(written):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Stage card with warm subtle checkerboard
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(44, 50, 62, 255), outline=(74, 84, 102, 255))
        for cy in range(sy0 + 2, sy1 - 1, 16):
            for cx in range(sx0 + 2, sx1 - 1, 16):
                if ((cx - sx0) // 16 + (cy - sy0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 2), min(cy + 15, sy1 - 2)],
                        fill=(50, 57, 70, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(235, 240, 248, 255))

        # 4x NEAREST main render
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right corner of stage
        ix1, iy0 = sx1 - 4, sy0 + 4
        iw, ih = w + 8, h + 8
        ix0, iy1 = ix1 - iw, iy0 + ih
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(32, 37, 46, 255), outline=(96, 108, 128, 255))
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    pal = Palette(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, exp_w, exp_h, builder in ITEMS:
        cv = builder(pal)
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{filename}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / filename
        cv.save(out_p)
        written.append(out_p)
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    build_preview_4x(written, PREVIEW_PATH)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
