#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker G39 — Gothic-Manor Detective & Vampire Manor Interiors A
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites (all 64x48 px = 4x3 tiles)
locked 100% to harness/object-gen-v2/palettes/gothic-manor.json:

  1. gm-w12-in-wall-wainscot.png        (64x48, 4x3) — 고딕 다마스크 벽지·웨인스코팅 벽체 (mod-64 seamless)
  2. gm-w12-in-crime-scene-rug.png      (64x48, 4x3) — 페르시아 융단 사건 현장
  3. gm-w12-in-detective-clue-board.png (64x48, 4x3) — 추리 사건 칠판과 책상
  4. gm-w12-in-secret-bookcase.png      (64x48, 4x3) — 회전 비밀 통로 고서적 책장
  5. gm-w12-in-gothic-fireplace.png     (64x48, 4x3) — 사슴 박제 고딕 대리석 벽난로
  6. gm-w12-in-vampire-sarcophagus.png  (64x48, 4x3) — 벨벳 단상 뱀파이어 대리석 석관

Anchored to references/mc-c-campus-aid-counter.png & references/mc-c-campus-scoreboard.png:
  - Unmistakable 3/4 top-down geometry (30-42% visible horizontal top planes)
  - Material-colored [0] soft contours (wood[0], red[0], stone[0], brass[0], kuro[0] — ZERO #000000)
  - Strict binary alpha (0 or 255, av=0) and zero palette violations (pv=0)
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from PIL import Image


RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden!")
    return (r, g, b, 255)


def load_fable_ramps(palette_path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, colors in raw["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))

    # Semantic aliases mapped strictly to exact locked gothic-manor.json ramp colors:
    ramps["brass"] = list(ramps["yellow"])
    ramps["slate"] = list(ramps["ibushi"])
    ramps["purple"] = [
        ramps["ink"][0],
        ramps["ink"][1],
        ramps["ink"][2],
        ramps["pink"][0],
        ramps["pink"][1],
        ramps["pink"][2],
        ramps["pink"][3],
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to gothic-manor.json tuples."""

    def __init__(
        self,
        width: int,
        height: int,
        ramps: dict[str, list[RGBA]],
        allowed_rgb: set[tuple[int, int, int]],
    ) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.allowed_rgb = allowed_rgb
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pget(self, x: int, y: int) -> RGBA:
        if self.in_bounds(x, y):
            return self.buf[y][x]
        return TRANSPARENT

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_w(self, x: int, y: int, col: RGBA) -> None:
        """Horizontal mod-W wrap-around pixel setter for seamless wall tiles."""
        if 0 <= y < self.h:
            self.buf[y][x % self.w] = col

    def pset_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y][x][3] == 0:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_w(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(xa, xb + 1):
            self.buf[y][x % self.w] = col

    def hline_dashed(
        self, x0: int, x1: int, y: int, col: RGBA, period: int = 2, duty: int = 1, phase: int = 0
    ) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            if ((x + phase) % period) < duty:
                self.buf[y][x] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def vline_w(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        xw = x % self.w
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][xw] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.pset(cx, cy, col)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                row[x] = col

    def rect_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill_col: RGBA,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bot_col: RGBA,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill_col)
        self.hline(x0, x1 - 1, y0, top_col)
        self.vline(x0, y0, y1 - 1, left_col)
        self.vline(x1, y0 + 1, y1, right_col)
        self.hline(x0 + 1, x1, y1, bot_col)

    def poly_fill(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin = max(0, min(ys))
        ymax = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.buf[y][x] = col

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.buf[y][x] = col

    def draw_glyph_map(
        self, ox: int, oy: int, rows: list[str], legend: dict[str, RGBA], wrap_x: bool = False
    ) -> None:
        """Blit an ASCII art sprite stamp using exact palette colors."""
        for dy, line_str in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(line_str):
                if ch == "." or ch == " ":
                    continue
                col = legend.get(ch)
                if col is not None:
                    if wrap_x:
                        self.pset_w(ox + dx, y, col)
                    else:
                        self.pset(ox + dx, y, col)

    def assert_locked_invariants(self) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    continue
                if a != 255:
                    raise AssertionError(f"Alpha violation at ({x},{y}): a={a}")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"Pure black violation at ({x},{y})")
                if (r, g, b) not in self.allowed_rgb:
                    raise AssertionError(f"Palette violation at ({x},{y}): {(r, g, b)}")

    def to_image(self) -> Image.Image:
        self.assert_locked_invariants()
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def save(self, out_path: Path, also_x4: bool = False) -> None:
        img = self.to_image()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4_path = out_path.with_name(out_path.stem + "-x4.png")
            x4.save(x4_path, format="PNG")


# =============================================================================
# 1. gm-w12-in-wall-wainscot.png (64x48, 4x3 — 고딕 다마스크 벽지·웨인스코팅 벽체)
#    Horizontally mod-64 seamless (x=0 wraps cleanly to x=63!) aristocratic
#    Gothic manor interior wall: dark walnut 3/4 top wall-thickness cornice,
#    deep crimson-and-burgundy Victorian damask wallpaper, gilt-framed oil
#    portrait & twin brass twin-candle wall sconces, 16px-periodic carved
#    dark-oak fielded wainscot paneling, and molded baseboard (y=44..47).
# =============================================================================
def build_wall_wainscot(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Top Wall-Thickness Cornice & Crown Molding (y=0..7, mod-64 seamless) ---
    # Rear ceiling cut contour
    cv.hline_w(0, 63, 0, c("darkwood", 0))
    # 3/4 horizontal walnut wall-thickness top plane (y=1..4)
    cv.hline_w(0, 63, 1, c("wood", 2))
    cv.hline_w(0, 63, 2, c("wood", 3))
    cv.hline_w(0, 63, 3, c("wood", 3))
    cv.hline_w(0, 63, 4, c("wood", 4))

    # Subtle 16px-periodic walnut plank grain & miter joints on 3/4 top plane
    for k in range(4):
        bx = k * 16
        cv.pset_w(bx + 3, 2, c("wood", 4))
        cv.pset_w(bx + 4, 2, c("wood", 4))
        cv.pset_w(bx + 9, 3, c("wood", 2))
        cv.pset_w(bx + 10, 3, c("wood", 2))
        cv.pset_w(bx + 11, 3, c("wood", 2))
        cv.pset_w(bx + 14, 2, c("cedar", 3))
        # Subtle pilaster cap projection at x=63..1 (mod-64 seam) when k==0
    for sx in (63, 0, 1):
        cv.pset_w(sx, 1, c("wood", 3))
        cv.pset_w(sx, 2, c("wood", 4))
        cv.pset_w(sx, 3, c("cedar", 3))
        cv.pset_w(sx, 4, c("cedar", 4))

    # Sunlit front cornice nose (y=5), ogee throat (y=6), carved dentil shadow band (y=7)
    cv.hline_w(0, 63, 5, c("cedar", 4))
    for x in range(64):
        if (x % 16) in (0, 1, 63 % 16):
            cv.pset_w(x, 5, c("cedar", 5))
    cv.hline_w(0, 63, 6, c("wood", 2))
    cv.hline_w(0, 63, 7, c("darkwood", 1))
    # Dentil teeth every 4px (16 dentils across 64px -> mod-64 exact!)
    for x in range(0, 64, 4):
        cv.pset_w(x, 6, c("wood", 4))
        cv.pset_w(x + 1, 6, c("wood", 3))
        cv.pset_w(x, 7, c("wood", 2))

    # --- 1B. Deep Crimson & Burgundy Victorian Damask Wallpaper (y=8..28, 16px-periodic) ---
    # 16x10 damask brocade tile matrix:
    #   '0' deep velvet ground (maple[1]), '1' burgundy shadow filigree (red[0]),
    #   '2' rich crimson trellis (maple[2]), '3' damask acanthus petal (red[1]),
    #   '4' damask highlight (red[2]), '5' royal plum shadow accent (purple[1]),
    #   '6' subtle gilt brocade stitch (brass[1])
    damask_16x10 = [
        "1232105005012321",
        "2343210550123432",
        "3464321001234643",
        "2343210220123432",
        "1232102332012321",
        "0501213443121050",
        "5001234664321005",
        "0501213443121050",
        "1232102332012321",
        "2343210220123432",
    ]
    d_map = {
        "0": c("maple", 1),
        "1": c("red", 0),
        "2": c("maple", 2),
        "3": c("red", 1),
        "4": c("red", 2),
        "5": c("purple", 1),
        "6": c("brass", 1),
    }
    for y in range(8, 29):
        prow = damask_16x10[(y - 8) % 10]
        for x in range(64):
            cv.pset_w(x, y, d_map[prow[x % 16]])
    # Soft shadow under crown cornice at y=8 and above dado rail at y=28
    for x in range(64):
        cv.pset_w(x, 8, c("maple", 0))
        if (x % 4) == 0:
            cv.pset_w(x, 9, c("red", 0))
        cv.pset_w(x, 28, c("maple", 0))

    # Seamless Carved Dark-Walnut Pilaster Stiles straddling x=63..1 (x=63, 0, 1 wraps mod-64!)
    for y in range(7, 29):
        cv.pset_w(63, y, c("darkwood", 1))
        cv.pset_w(0, y, c("wood", 3))
        cv.pset_w(1, y, c("darkwood", 2))
        if y in (8, 9, 26, 27):
            cv.pset_w(63, y, c("wood", 2))
            cv.pset_w(0, y, c("cedar", 3))
            cv.pset_w(1, y, c("wood", 2))
        cv.pset_w(2, y, c("maple", 0))     # soft shadow to right of pilaster
        cv.pset_w(62, y, c("maple", 0))    # soft shadow to left of pilaster

    # --- 1C. Warm Radial Candlelight Glow + Twin Brass Twin-Candle Wall Sconces ---
    # Placed symmetrically at left bay cx=11 and right bay cx=52
    for scx in (11, 52):
        # Soft warm candlelight aura lifting wallpaper tones (preserves damask motif!)
        for gy in range(9, 24):
            for gx in range(scx - 7, scx + 8):
                dist = math.hypot((gx - scx) * 0.95, (gy - 14) * 1.05)
                if dist <= 3.3:
                    cv.pset_w(gx, gy, c("red", 3) if ((gx + gy) % 2 == 0) else c("orange", 2))
                elif dist <= 5.4:
                    cv.pset_w(gx, gy, c("red", 2) if ((gx + gy) % 2 == 0) else c("maple", 3))
                elif dist <= 7.2 and gy >= 9 and gy <= 23:
                    if ((gx + gy) % 2) == 0:
                        cv.pset_w(gx, gy, c("maple", 2))

        # Sculpted Brass Wall Escutcheon Backplate (scx-1..scx+1, y=15..23)
        cv.pset_w(scx, 14, c("brass", 4))
        cv.rect(scx - 1, 15, scx + 1, 22, c("brass", 2))
        cv.vline_w(scx - 1, 15, 21, c("brass", 3))
        cv.pset_w(scx, 16, c("brass", 5))
        cv.pset_w(scx, 18, c("brass", 1))
        cv.pset_w(scx, 22, c("brass", 1))
        cv.pset_w(scx, 23, c("brass", 0))   # material-colored brass[0] tip contour

        # Twin Curved Brass Scroll Arms (left arm scx-4..scx-2, right arm scx+2..scx+4)
        cv.hline_w(scx - 3, scx + 3, 19, c("brass", 3))
        cv.hline_w(scx - 2, scx + 2, 20, c("brass", 1))
        cv.pset_w(scx - 4, 18, c("brass", 3))
        cv.pset_w(scx + 4, 18, c("brass", 2))
        # Drip bobeche saucers at scx-4 and scx+4 (y=17)
        for arm_x in (scx - 4, scx + 4):
            cv.hline_w(arm_x - 1, arm_x + 1, 17, c("brass", 4))
            cv.pset_w(arm_x + 1, 17, c("brass", 2))
            # Ivory beeswax candle tapers (y=13..16)
            cv.pset_w(arm_x, 16, c("cream", 4))
            cv.pset_w(arm_x, 15, c("cream", 5))
            cv.pset_w(arm_x, 14, c("cream", 6))
            # Warm flickering candle flame (y=10..13)
            cv.pset_w(arm_x, 13, c("yellow", 5))
            cv.pset_w(arm_x, 12, c("white", 6))
            cv.pset_w(arm_x, 11, c("orange", 4))
            cv.pset_w(arm_x, 10, c("red", 3))

    # --- 1D. Central Gilt-Framed Victorian Ancestor Oil Portrait (x=22..41, y=9..26) ---
    # Brass picture-hanging wires up to picture rail at y=8
    cv.pset_w(26, 8, c("brass", 2))
    cv.pset_w(27, 9, c("brass", 3))
    cv.pset_w(37, 8, c("brass", 2))
    cv.pset_w(36, 9, c("brass", 3))

    # Soft wall drop shadow around/beneath heavy baroque frame
    cv.hline_w(23, 42, 27, c("maple", 0))
    cv.vline_w(42, 11, 26, c("maple", 0))

    # Ornate Baroque Gilt Frame (x=22..41, y=10..26)
    cv.rect(22, 10, 41, 26, c("brass", 2))
    cv.hline_w(23, 40, 10, c("brass", 4))
    cv.vline_w(22, 11, 25, c("brass", 4))
    cv.vline_w(41, 11, 25, c("brass", 1))
    cv.hline_w(23, 40, 26, c("brass", 0))
    # Carved acanthus corner bosses & center crest rosette
    for cx_b, cy_b in ((22, 10), (41, 10), (22, 26), (41, 26)):
        cv.pset_w(cx_b, cy_b, c("brass", 5) if cx_b == 22 and cy_b == 10 else c("brass", 3))
    cv.hline_w(30, 33, 9, c("brass", 3))
    cv.hline_w(31, 32, 9, c("brass", 5))
    # Inner recessed dark liner bevel (x=24..39, y=12..24)
    cv.rect_outline(23, 11, 40, 25, c("brass", 1))
    cv.hline_w(24, 39, 25, c("brass", 3))

    # Moody Aristocratic Oil Canvas (x=24..39, y=12..24 = 16x13 px, centered symmetrically)
    portrait_rows = [
        "bbbdddeeeedddbbb",
        "bbddeehhhheeddbb",
        "bbdeehhhhhheedbb",
        "bbdeeikkkkieddbb",
        "bbdeekppppkeddbb",
        "bbdeek6pp6keddbb",
        "bbddeknppnkeddbb",
        "bbdddewwwweeddbb",
        "bbddrrwWWwrrddbb",
        "bbdrrrRwwRrrrdbb",
        "bbrrrrRRRRrrrrbb",
        "bbrrRRRRgRRRrrbb",
        "bbbrrrRRRRrrrbbb",
    ]
    p_legend = {
        "b": c("ink", 0),
        "d": c("ink", 1),
        "e": c("slate", 1),
        "h": c("darkwood", 1),   # swept dark Victorian hair
        "i": c("darkwood", 2),
        "k": c("kinari", 2),     # shaded cheek
        "n": c("kinari", 3),
        "p": c("kinari", 4),     # pale aristocrat skin
        "6": c("ink", 0),        # stern dark gaze
        "w": c("coolwhite", 3),  # lace cravat shadow
        "W": c("white", 5),      # crisp white cravat
        "r": c("maple", 1),      # velvet cloak shadow
        "R": c("red", 2),        # crimson velvet cloak
        "g": c("brass", 4),      # gold brooch clasp
    }
    cv.draw_glyph_map(24, 12, portrait_rows, p_legend, wrap_x=True)
    # Subtle oil-varnish canvas highlight in upper-left corner
    cv.pset_w(25, 13, c("slate", 2))
    cv.pset_w(26, 12, c("slate", 2))

    # --- 1E. Projecting 3/4 Walnut Dado Chair Rail (y=29..31, mod-64 seamless) ---
    cv.hline_w(0, 63, 29, c("cedar", 4))     # sunlit 3/4 horizontal top ledge
    cv.hline_w(0, 63, 30, c("wood", 3))      # front bullnose rail
    cv.hline_w(0, 63, 31, c("darkwood", 0))  # crisp under-rail shadow
    for k in range(4):
        bx = k * 16
        cv.pset_w(bx, 29, c("cedar", 5))
        cv.pset_w(bx + 15, 29, c("wood", 4))

    # --- 1F. 16px-Periodic Carved Dark-Oak Fielded Wainscot Paneling (y=32..43) ---
    cv.rect(0, 32, 63, 43, c("wood", 2))
    for k in range(4):
        bx = k * 16
        # Vertical stile seam at bx (mod-64 seamless!)
        cv.vline_w(bx, 32, 43, c("wood", 3))
        cv.vline_w(bx + 1, 32, 43, c("wood", 2))
        cv.vline_w(bx + 15, 32, 43, c("darkwood", 2))
        # Subtle vertical oak grain ticks on stiles
        cv.pset_w(bx, 35, c("wood", 4))
        cv.pset_w(bx, 39, c("wood", 4))
        cv.pset_w(bx + 15, 36, c("darkwood", 1))

        # Recessed outer molding trench (bx+2..bx+13, y=33..42)
        cv.hline_w(bx + 2, bx + 13, 33, c("darkwood", 0))
        cv.vline_w(bx + 2, 33, 42, c("darkwood", 0))
        cv.hline_w(bx + 3, bx + 13, 42, c("wood", 3))
        cv.vline_w(bx + 13, 34, 42, c("wood", 3))

        # Inner ogee frame (bx+3..bx+12, y=34..41)
        cv.rect(bx + 3, 34, bx + 12, 41, c("darkwood", 2))
        cv.hline_w(bx + 3, bx + 11, 34, c("darkwood", 1))
        cv.vline_w(bx + 3, 34, 40, c("darkwood", 1))

        # Raised Beveled Fielded Oak Panel (bx+4..bx+11, y=35..40)
        cv.bevel_box(
            bx + 4, 35, bx + 11, 40, c("wood", 2), c("cedar", 3), c("wood", 4), c("darkwood", 1), c("darkwood", 1)
        )
        # Subtle burled oak grain inside fielded center (bx+5..bx+10, y=36..39)
        cv.pset_w(bx + 5, 36, c("wood", 3))
        cv.pset_w(bx + 6, 36, c("wood", 3))
        cv.pset_w(bx + 8, 37, c("darkwood", 3))
        cv.pset_w(bx + 9, 38, c("darkwood", 2))
        cv.pset_w(bx + 6, 39, c("darkwood", 3))

    # --- 1G. Molded Baseboard & Plinth (y=44..47, mod-64 seamless) ---
    cv.hline_w(0, 63, 44, c("cedar", 3))     # 3/4 baseboard top ogee lip
    cv.hline_w(0, 63, 45, c("wood", 2))      # molded walnut skirting face
    cv.hline_w(0, 63, 46, c("darkwood", 1))  # lower plinth shadow
    cv.hline_w(0, 63, 47, c("darkwood", 0))  # floor-wall junction contour
    for k in range(4):
        bx = k * 16
        cv.pset_w(bx, 44, c("cedar", 4))
        cv.pset_w(bx + 1, 44, c("wood", 4))
        cv.pset_w(bx + 15, 45, c("darkwood", 2))

    return cv


# =============================================================================
# 2. gm-w12-in-crime-scene-rug.png (64x48, 4x3 — 페르시아 융단 사건 현장)
#    Ornate fringed crimson-navy-gold Victorian Persian carpet (red/navy/brass/
#    cream medallion & border weave) staged as a murder-mystery crime scene:
#    dark crimson stain pool, toppled silver three-arm candelabrum with spilled
#    wax, gleaming brass skeleton key, wax-sealed ivory clue envelope, and
#    shattered crystal wine goblet!
# =============================================================================
def build_crime_scene_rug(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. Grounded 3/4 Contact Shadow & Knotted Silk Fringes (x=1..62, y=4..45) ---
    # Soft bottom-right drop shadow under carpet pile & right fringe
    cv.hline(6, 59, 44, c("darkwood", 0))
    cv.hline(7, 58, 45, c("wood", 0))
    cv.vline(59, 6, 43, c("darkwood", 0))

    # Left & Right Knotted Ivory-Gold Carpet Fringes (x=1..4 and x=59..62, y=5..42)
    for y in range(5, 43):
        if (y % 2) == 0:
            # Knotted cotton/silk tassel row
            cv.pset(1, y, c("cream", 3))
            cv.pset(2, y, c("cream", 5))
            cv.pset(3, y, c("straw", 4))
            cv.pset(4, y, c("brass", 2))

            cv.pset(59, y, c("brass", 2))
            cv.pset(60, y, c("straw", 4))
            cv.pset(61, y, c("cream", 5))
            cv.pset(62, y, c("cream", 2))
        else:
            # Subtle floor gap / knot shadow between fringe tassels
            cv.pset(3, y, c("cream", 1))
            cv.pset(4, y, c("wood", 0))
            cv.pset(59, y, c("wood", 0))
            cv.pset(60, y, c("cream", 1))
            if (y % 4) == 1:
                cv.pset(2, y, c("straw", 2))
                cv.pset(61, y, c("straw", 2))

    # --- 2B. 3/4 Victorian Persian Carpet Pile, Guard Stripes & Herati Border ---
    # Main carpet horizontal top plane: x=5..58, y=4..42, plus 1px plush pile edge at y=43
    cv.rect(5, 4, 58, 42, c("maple", 2))
    # Material-colored [0] soft outer pile contour (red[0] / maple[0], ZERO pure black)
    cv.hline(5, 58, 4, c("red", 0))
    cv.vline(5, 4, 42, c("red", 0))
    cv.vline(58, 4, 42, c("maple", 0))
    # Plush 3/4 front wool pile thickness at y=42..43
    cv.hline(5, 58, 42, c("red", 1))
    cv.hline(5, 58, 43, c("maple", 0))
    # Slight crumpled/lifted struggle fold at bottom-right corner (x=51..58, y=39..43)
    cv.pset(58, 42, TRANSPARENT)
    cv.pset(58, 43, TRANSPARENT)
    cv.pset(57, 43, TRANSPARENT)
    cv.line(52, 43, 57, 40, c("maple", 0))
    cv.line(52, 42, 57, 39, c("red", 3))
    cv.line(53, 41, 56, 39, c("brass", 3))
    cv.hline(53, 58, 43, c("darkwood", 0))  # deeper shadow under lifted corner!

    # Outer crimson-and-gold pearl guard stripe (x=6..57, y=5..41)
    cv.rect_outline(6, 5, 57, 41, c("brass", 3))
    for x in range(7, 57, 2):
        cv.pset(x, 5, c("red", 2))
        cv.pset(x, 41, c("red", 1))
    for y in range(6, 41, 2):
        cv.pset(6, y, c("red", 2))
        cv.pset(57, y, c("red", 1))

    # Wide Navy-Blue & Gold Herati Vine Border (x=7..56, y=6..40, thickness 4px)
    cv.rect(7, 6, 56, 9, c("navy", 1))
    cv.rect(7, 37, 56, 40, c("navy", 1))
    cv.rect(7, 6, 10, 40, c("navy", 1))
    cv.rect(53, 6, 56, 40, c("navy", 1))
    # Repeating floral palmette & diamond vine along top/bottom Herati border
    for x in range(11, 53):
        m = (x - 11) % 6
        if m in (0, 3):
            cv.pset(x, 7, c("brass", 3))
            cv.pset(x, 8, c("red", 2))
            cv.pset(x, 38, c("red", 2))
            cv.pset(x, 39, c("brass", 3))
        elif m == 1:
            cv.pset(x, 6, c("navy", 2))
            cv.pset(x, 7, c("cream", 4))
            cv.pset(x, 8, c("brass", 2))
            cv.pset(x, 38, c("brass", 2))
            cv.pset(x, 39, c("cream", 4))
        elif m == 4:
            cv.pset(x, 7, c("red", 3))
            cv.pset(x, 8, c("brass", 4))
            cv.pset(x, 38, c("brass", 4))
            cv.pset(x, 39, c("red", 3))
        else:
            cv.pset(x, 7, c("navy", 2))
            cv.pset(x, 39, c("navy", 0))

    # Repeating vine along left/right Herati border
    for y in range(10, 37):
        m = (y - 10) % 5
        if m == 0:
            cv.pset(8, y, c("cream", 4))
            cv.pset(9, y, c("brass", 3))
            cv.pset(54, y, c("brass", 3))
            cv.pset(55, y, c("cream", 4))
        elif m == 2:
            cv.pset(8, y, c("red", 3))
            cv.pset(9, y, c("brass", 2))
            cv.pset(54, y, c("brass", 2))
            cv.pset(55, y, c("red", 3))
        elif m == 3:
            cv.pset(8, y, c("brass", 3))
            cv.pset(55, y, c("brass", 3))

    # Corner rosette medallions in the 4 border corners
    for bx, by in ((7, 6), (53, 6), (7, 37), (53, 37)):
        cv.rect(bx, by, bx + 3, by + 3, c("navy", 0))
        cv.pset(bx + 1, by + 1, c("brass", 4))
        cv.pset(bx + 2, by + 1, c("red", 3))
        cv.pset(bx + 1, by + 2, c("red", 3))
        cv.pset(bx + 2, by + 2, c("cream", 5))

    # Inner Gold & Ivory Guard Frame (x=11..52, y=10..36)
    cv.rect_outline(11, 10, 52, 36, c("brass", 3))
    cv.rect_outline(12, 11, 51, 35, c("navy", 0))

    # --- 2C. Deep Crimson Woven Field, Corner Spandrels & Central Persian Medallion ---
    # Subtle low-contrast woven pile texture across inner field (x=13..50, y=12..34)
    for y in range(12, 35):
        for x in range(13, 51):
            if ((x * 3 + y * 5) % 7) == 0:
                cv.pset(x, y, c("red", 1))
            elif ((x + y) % 9) == 0:
                cv.pset(x, y, c("maple", 1))
            else:
                cv.pset(x, y, c("maple", 2))

    # Four Quarter-Medallion Spandrels in inner field corners
    for sx, sy, dx, dy in ((13, 12, 1, 1), (50, 12, -1, 1), (13, 34, 1, -1), (50, 34, -1, -1)):
        for u in range(6):
            for v in range(6 - u):
                px, py = sx + u * dx, sy + v * dy
                if u + v == 5:
                    cv.pset(px, py, c("brass", 3))
                elif u + v == 4:
                    cv.pset(px, py, c("navy", 2))
                elif (u + v) == 2:
                    cv.pset(px, py, c("cream", 4))
                else:
                    cv.pset(px, py, c("navy", 1))

    # Central Stepped Diamond & Quatrefoil Persian Medallion (cx=31.5, cy=23)
    for y in range(14, 33):
        for x in range(20, 44):
            md = abs(x - 31.5) * 0.82 + abs(y - 23.0) * 1.15
            if md <= 9.6:
                if md >= 8.5:
                    cv.pset(x, y, c("cream", 4) if ((x + y) % 2 == 0) else c("brass", 3))
                elif md >= 6.8:
                    cv.pset(x, y, c("navy", 1))
                elif md >= 5.5:
                    cv.pset(x, y, c("brass", 4))
                elif md >= 3.6:
                    cv.pset(x, y, c("red", 2) if ((x + y) % 2 == 0) else c("brass", 2))
                elif md >= 2.0:
                    cv.pset(x, y, c("navy", 2))
                else:
                    cv.pset(x, y, c("cream", 5))
    # Medallion finial pendants extending left & right along y=23
    for px in (18, 19, 44, 45):
        cv.pset(px, 23, c("brass", 4))
        cv.pset(px, 22, c("navy", 1))
        cv.pset(px, 24, c("navy", 1))

    # --- 2D. Crime Scene Prop 1: Coagulated Dark Crimson Stain Pool (x=27..44, y=22..34) ---
    # Multi-lobed organic stain soaking into the medallion & crimson wool
    cv.ellipse_fill(35.0, 28.5, 7.2, 4.4, c("maple", 0))
    cv.ellipse_fill(31.5, 26.5, 4.5, 3.0, c("maple", 0))
    cv.ellipse_fill(39.5, 30.5, 4.2, 2.6, c("maple", 0))
    # Slightly lighter soaked burgundy inner sheen + wet specular glints
    cv.ellipse_fill(34.5, 28.0, 5.2, 2.8, c("red", 0))
    cv.ellipse_fill(33.5, 27.2, 3.0, 1.6, c("maple", 1))
    cv.hline(32, 35, 26, c("red", 2))     # wet crimson highlight
    cv.pset(33, 26, c("pink", 3))         # fresh liquid glint!
    cv.pset(38, 29, c("red", 1))
    # Trailing blood/wine droplets toward the shattered goblet & key
    droplets = ((26, 29, "maple", 0), (25, 30, "red", 0), (43, 32, "maple", 0), (44, 33, "maple", 0), (45, 31, "red", 0))
    for dx, dy, dramp, didx in droplets:
        cv.pset(dx, dy, c(dramp, didx))

    # --- 2E. Crime Scene Prop 2: Toppled Silver 3-Arm Candelabrum & Spilled Wax (x=8..28, y=10..24) ---
    # Solidified pools of spilled ivory candle wax puddled on rug around candle tips!
    cv.ellipse_fill(25.0, 12.5, 2.6, 1.4, c("cream", 4))
    cv.pset(25, 12, c("cream", 6))
    cv.ellipse_fill(26.5, 16.5, 2.4, 1.3, c("cream", 4))
    cv.pset(26, 16, c("cream", 5))
    cv.ellipse_fill(24.0, 20.5, 2.2, 1.3, c("cream", 3))
    cv.pset(24, 20, c("cream", 5))

    # Rug shadow beneath toppled silver base & arms
    cv.ellipse_fill(11.5, 19.0, 3.0, 4.0, c("maple", 0))
    cv.line(13, 18, 21, 17, c("maple", 0))

    # Toppled Octagonal Sterling-Silver Foot seen in 3/4 oblique ellipse (x=8..13, y=14..21)
    cv.ellipse_fill(10.5, 17.5, 2.4, 3.6, c("coolwhite", 2))
    cv.ellipse_fill(10.2, 17.2, 1.7, 2.7, c("coolwhite", 4))
    cv.vline(9, 15, 19, c("white", 6))    # gleaming sterling rim highlight
    cv.vline(8, 15, 20, c("steel", 0))    # steel[0] soft material contour
    cv.pset(10, 14, c("steel", 1))
    cv.pset(10, 21, c("steel", 0))

    # Turned Silver Baluster Stem lying diagonally right (x=11..19, y=16..18)
    cv.line(11, 17, 19, 16, c("coolwhite", 4))
    cv.line(11, 18, 19, 17, c("steel", 2))
    cv.pset(14, 16, c("white", 6))        # silver knop highlight
    cv.pset(17, 16, c("white", 6))

    # Three Curved Silver Scroll Arms + Silver Drip Cups:
    #   Upper arm -> (21, 12..13)
    cv.line(16, 16, 20, 13, c("coolwhite", 4))
    cv.line(17, 16, 20, 14, c("steel", 2))
    cv.vline(21, 12, 14, c("coolwhite", 5))
    #   Center straight arm -> (22, 15..17)
    cv.hline(19, 21, 16, c("coolwhite", 5))
    cv.vline(22, 15, 17, c("coolwhite", 4))
    #   Lower scroll arm -> (20, 19..21)
    cv.line(16, 18, 19, 20, c("coolwhite", 3))
    cv.vline(20, 19, 21, c("coolwhite", 4))

    # Three Dislodged / Snapped White Beeswax Candles + Charred Wicks:
    #   Top candle (x=22..25, y=12..13)
    cv.hline(22, 25, 13, c("cream", 5))
    cv.hline(22, 24, 12, c("white", 6))
    cv.pset(26, 13, c("kuro", 0))         # burnt wick
    #   Middle candle with tiny dying orange ember! (x=23..26, y=16)
    cv.hline(23, 26, 16, c("cream", 6))
    cv.hline(23, 25, 17, c("cream", 3))
    cv.pset(27, 16, c("kuro", 0))
    cv.pset(28, 16, c("orange", 4))       # dying ember spark!
    cv.pset(28, 15, c("stone", 4))        # wisp of smoke
    #   Bottom snapped candle (x=21..24, y=20)
    cv.hline(21, 23, 20, c("cream", 5))
    cv.pset(25, 21, c("cream", 5))        # broken tip piece
    cv.pset(26, 21, c("kuro", 1))

    # --- 2F. Crime Scene Prop 3: Gleaming Brass Skeleton Key (x=11..23, y=31..37) ---
    # Drop shadow onto crimson wool
    cv.hline(12, 16, 37, c("maple", 0))
    cv.hline(16, 23, 35, c("maple", 0))
    cv.vline(21, 35, 38, c("maple", 0))
    cv.vline(23, 35, 38, c("maple", 0))

    # Ornate Gothic Trefoil Key Bow (x=11..16, y=31..36)
    key_rows = [
        ".bBBb........",
        "b5..4b.......",
        "B.rr.5BBBBBB4",
        "B.rr.3bbbbbb1",
        "b4..2b...B.B.",
        ".b11b....3.3.",
    ]
    k_legend = {
        "b": c("brass", 1),
        "1": c("brass", 0),
        "2": c("brass", 2),
        "3": c("brass", 3),
        "4": c("brass", 4),
        "5": c("white", 6),
        "B": c("brass", 4),
        "r": c("maple", 1),  # carpet visible inside bow ring!
    }
    cv.draw_glyph_map(11, 31, key_rows, k_legend)

    # --- 2G. Crime Scene Prop 4: Wax-Sealed Ivory Clue Envelope (x=40..52, y=12..19) ---
    # Drop shadow on carpet
    cv.hline(41, 53, 20, c("maple", 0))
    cv.vline(53, 13, 20, c("maple", 0))

    # Ivory vellum envelope body (x=40..52, y=12..19)
    cv.bevel_box(40, 12, 52, 19, c("cream", 5), c("white", 6), c("cream", 6), c("cream", 3), c("cream", 2))
    # Corner of cipher note peeking from slit top-right
    cv.hline(49, 52, 11, c("white", 5))
    cv.pset(51, 11, c("red", 3))
    # Triangular envelope flap creases converging to center (46, 16)
    cv.line(41, 13, 45, 16, c("cream", 3))
    cv.line(51, 13, 47, 16, c("cream", 3))
    cv.line(41, 18, 44, 16, c("cream", 4))
    cv.line(51, 18, 48, 16, c("cream", 4))
    # Plump Crimson Wax Seal + Ribbon Tail (x=45..47, y=15..17)
    cv.rect(45, 15, 47, 17, c("red", 2))
    cv.pset(45, 15, c("red", 4))
    cv.pset(46, 16, c("pink", 4))         # embossed crest glint
    cv.pset(47, 17, c("red", 0))
    cv.pset(46, 18, c("red", 3))          # wax drip / ribbon tail

    # --- 2H. Crime Scene Prop 5: Shattered Crystal Wine Goblet (x=44..56, y=28..36) ---
    # Spilled vintage crimson wine ribbon pouring out of broken crystal bowl
    cv.ellipse_fill(46.5, 33.5, 2.8, 1.5, c("maple", 0))
    cv.hline(45, 48, 33, c("red", 1))
    cv.pset(46, 33, c("red", 3))

    # Silver-rimmed goblet foot & stem lying on side (x=50..54, y=31..35)
    cv.vline(54, 31, 35, c("coolwhite", 4))
    cv.vline(55, 32, 34, c("steel", 2))
    cv.pset(54, 32, c("white", 6))
    cv.line(51, 33, 53, 33, c("glass", 5))
    cv.pset(52, 34, c("glass", 2))

    # Jagged Fractured Crystal Bowl (x=47..51, y=30..35)
    goblet_rows = [
        ".gWGg",
        "gW..G",
        ".rR.g",
        "g.Wg.",
        ".gg..",
    ]
    g_legend = {
        "g": c("glass", 3),
        "G": c("glass", 5),
        "W": c("white", 6),
        "r": c("maple", 0),
        "R": c("red", 2),
    }
    cv.draw_glyph_map(47, 30, goblet_rows, g_legend)

    # Glittering Scattered Crystal Shards around (x=44..55, y=28..36)
    shards = [
        (45, 29, c("white", 6), c("glass", 4)),
        (48, 28, c("glass", 6), c("glass", 2)),
        (51, 29, c("white", 6), c("glass", 3)),
        (49, 36, c("glass", 6), c("glass", 2)),
        (53, 36, c("white", 6), c("glass", 4)),
    ]
    for sx, sy, c_hi, c_lo in shards:
        cv.pset(sx, sy, c_hi)
        cv.pset(sx + 1, sy, c_lo)

    return cv


# =============================================================================
# 3. gm-w12-in-detective-clue-board.png (64x48, 4x3 — 추리 사건 칠판과 책상)
#    Classic Gothic mystery investigator's station: upper mahogany-framed
#    cork/slate conspiracy board covered with pinned sepia suspect portraits,
#    manor floorplan sketch, newspaper clippings & taut criss-crossing red yarn
#    strings linking clues; lower 3/4 walnut detective desk holding a
#    green-shaded brass banker's lamp, magnifying glass, leather casebook,
#    and teacup.
# =============================================================================
def build_detective_clue_board(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Upper Mahogany-Framed Cork & Slate Conspiracy Board (x=5..58, y=1..24) ---
    # 3/4 Mahogany Crown Cornice Top of the Clue Board (y=1..4)
    cv.hline(6, 57, 1, c("darkwood", 0))  # soft wood[0] top contour
    cv.hline(5, 58, 2, c("cedar", 4))     # sunlit 3/4 cornice top plane
    cv.hline(5, 58, 3, c("wood", 3))      # front cornice molding
    cv.hline(6, 57, 4, c("darkwood", 1))  # deep under-cornice shadow
    cv.pset(5, 2, c("darkwood", 0))
    cv.pset(58, 2, c("darkwood", 0))
    cv.pset(5, 3, c("darkwood", 0))
    cv.pset(58, 3, c("darkwood", 0))

    # Mahogany Left & Right Uprights + Bottom Rail (x=6..57, y=4..24)
    cv.rect(6, 4, 8, 24, c("wood", 2))
    cv.vline(6, 4, 24, c("darkwood", 0))
    cv.vline(7, 4, 23, c("wood", 4))
    cv.rect(55, 4, 57, 24, c("wood", 2))
    cv.vline(55, 4, 23, c("wood", 3))
    cv.vline(57, 4, 24, c("darkwood", 0))
    cv.hline(7, 56, 23, c("wood", 3))
    cv.hline(6, 57, 24, c("darkwood", 0))

    # Split Corkboard (x=9..23 & x=40..54) + Central Dark Slate Chalkboard (x=24..39)
    for y in range(5, 23):
        for x in range(9, 55):
            if 24 <= x <= 39:
                # Dark slate chalkboard with subtle slate grain
                col = c("slate", 1) if ((x * 5 + y * 3) % 7 != 0) else c("slate", 2)
                if y == 5 or x == 24:
                    col = c("kuro", 0)
                cv.pset(x, y, col)
            else:
                # Warm textured corkboard
                h = (x * 7 + y * 11) % 6
                if h == 0:
                    col = c("soil", 2)
                elif h == 3:
                    col = c("cedar", 3)
                else:
                    col = c("cedar", 2)
                if y == 5 or x == 9:
                    col = c("darkwood", 2)
                cv.pset(x, y, col)
    # Thin mahogany divider stiles framing the slate center at x=23 and x=40
    cv.vline(23, 5, 22, c("darkwood", 2))
    cv.vline(40, 5, 22, c("darkwood", 2))

    # Chalk question mark & timeline ticks on lower central slate (x=25..38, y=15..22)
    cv.pset(26, 16, c("coolwhite", 4))
    cv.pset(27, 15, c("coolwhite", 5))
    cv.pset(28, 16, c("coolwhite", 4))
    cv.pset(27, 17, c("coolwhite", 4))
    cv.pset(27, 19, c("white", 5))

    # --- 3B. Pinned Suspect Portraits, Manor Floorplan & Newspaper Clippings ---
    # 1) Left Sepia Suspect Mugshot / Victorian Portrait (x=10..18, y=6..14)
    cv.rect(11, 7, 19, 15, c("darkwood", 1))  # paper shadow
    cv.rect(10, 6, 18, 14, c("cream", 5))     # ivory photo border
    cv.rect(11, 7, 17, 12, c("soil", 1))      # dark sepia backdrop
    # Sepia suspect bust (top hat / cape silhouette)
    cv.hline(13, 15, 8, c("darkwood", 0))
    cv.hline(12, 16, 9, c("darkwood", 0))
    cv.rect(13, 10, 15, 11, c("cream", 3))
    cv.hline(12, 16, 12, c("soil", 2))
    cv.hline(11, 17, 13, c("cream", 3))       # handwritten name strip

    # 2) Central Manor Floorplan Blueprint/Sketch on Slate (x=25..38, y=6..14)
    cv.rect(26, 7, 39, 15, c("kuro", 0))      # shadow
    cv.bevel_box(
        25, 6, 38, 14, c("tile", 2), c("coolwhite", 4), c("coolwhite", 3), c("tile", 1), c("tile", 1)
    )
    # Crisp architectural room partitions & doorways in white/cyan ink
    cv.rect_outline(26, 7, 37, 13, c("coolwhite", 4))
    cv.vline(31, 7, 13, c("coolwhite", 4))
    cv.hline(26, 37, 10, c("coolwhite", 4))
    cv.pset(31, 9, c("tile", 2))              # doorway gap
    cv.pset(29, 10, c("tile", 2))             # doorway gap
    # Red 'X' crime-scene mark in upper-right chamber!
    cv.pset(34, 8, c("red", 4))
    cv.pset(35, 9, c("red", 4))
    cv.pset(35, 8, c("red", 3))
    cv.pset(34, 9, c("red", 3))

    # 3) Right Aristocrat / Vampire Suspect Portrait (x=43..52, y=6..14)
    cv.rect(44, 7, 53, 15, c("darkwood", 1))
    cv.rect(43, 6, 52, 14, c("cream", 5))
    cv.rect(44, 7, 51, 12, c("ink", 1))
    # Pale suspect face + crimson high-collared cape
    cv.hline(46, 49, 8, c("kuro", 1))
    cv.rect(46, 9, 49, 10, c("kinari", 4))
    cv.pset(47, 9, c("red", 3))               # eerie red glint
    cv.pset(49, 9, c("red", 3))
    cv.hline(45, 50, 11, c("red", 2))
    cv.hline(45, 50, 12, c("maple", 1))

    # 4) Lower-Left Newspaper Clipping (x=14..22, y=16..21)
    cv.rect(14, 16, 22, 21, c("cream", 4))
    cv.hline(15, 21, 17, c("kuro", 1))        # bold headline
    cv.hline(15, 17, 19, c("slate", 2))
    cv.hline(19, 21, 19, c("slate", 2))
    cv.hline(15, 17, 20, c("slate", 2))
    cv.hline(19, 21, 20, c("slate", 2))

    # 5) Lower-Center Amber Cipher / Telegram Note (x=30..37, y=16..21)
    cv.rect(31, 17, 38, 22, c("kuro", 0))
    cv.rect(30, 16, 37, 21, c("brass", 4))
    cv.hline(30, 37, 16, c("yellow", 5))
    cv.hline(31, 35, 18, c("wood", 1))
    cv.hline(31, 36, 20, c("red", 2))

    # 6) Lower-Right Forensic Evidence Card (x=42..51, y=16..21)
    cv.rect(43, 17, 52, 22, c("darkwood", 1))
    cv.rect(42, 16, 51, 21, c("white", 5))
    cv.hline(43, 49, 18, c("slate", 2))
    cv.hline(43, 47, 20, c("red", 3))
    cv.rect(49, 19, 50, 20, c("red", 2))      # red wax/ink stamp

    # --- 3C. Taut Criss-Crossing Red Conspiracy Yarn Strings & Brass Pins ---
    pins = [(14, 6), (31, 6), (47, 6), (18, 16), (33, 16), (46, 16)]
    yarn_edges = [
        (14, 6, 31, 6),
        (31, 6, 47, 6),
        (14, 6, 33, 16),
        (47, 6, 18, 16),
        (31, 6, 46, 16),
        (18, 16, 33, 16),
        (33, 16, 46, 16),
    ]
    for x0, y0, x1, y1 in yarn_edges:
        cv.line(x0, y0 + 1, x1, y1 + 1, c("maple", 1))  # subtle string shadow
    for x0, y0, x1, y1 in yarn_edges:
        cv.line(x0, y0, x1, y1, c("red", 3))
    for px, py in pins:
        cv.pset(px, py, c("yellow", 5))                 # gleaming brass pinhead
        cv.pset(px, py + 1, c("red", 4))

    # --- 3D. Lower 3/4 Walnut Detective Desk (x=2..61, y=24..46) ---
    # Ground contact shadow under desk pedestals (y=46..47)
    cv.hline(3, 60, 46, c("darkwood", 0))
    cv.hline(4, 19, 47, c("ink", 0))
    cv.hline(44, 59, 47, c("ink", 0))

    # Deep 3/4 Horizontal Walnut Desktop Surface (x=2..61, y=24..34 — 11px deep 3/4 top!)
    cv.bevel_box(
        2,
        24,
        61,
        34,
        fill_col=c("wood", 3),
        top_col=c("cedar", 4),
        left_col=c("cedar", 3),
        right_col=c("wood", 1),
        bot_col=c("cedar", 4),
    )
    # Material-colored wood[0]/darkwood[0] outer side contours + overhanging bullnose lip (y=35)
    cv.vline(2, 24, 35, c("darkwood", 0))
    cv.vline(61, 24, 35, c("darkwood", 0))
    cv.hline(3, 60, 34, c("cedar", 4))        # sunlit front walnut bullnose
    cv.hline(2, 61, 35, c("darkwood", 1))     # 3/4 desktop thickness lip
    cv.hline(3, 60, 36, c("darkwood", 0))     # deep overhang shadow onto pedestals

    # Subtle walnut plank grain streaks across desktop
    for gx, gy in ((6, 26), (7, 26), (15, 28), (46, 26), (55, 29), (56, 29), (53, 32)):
        cv.pset(gx, gy, c("wood", 2))

    # Inset Forest-Green Baize / Leather Desk Blotter Pad with Brass Corners (x=18..45, y=26..33)
    cv.bevel_box(18, 26, 45, 33, c("foliage", 1), c("foliage", 0), c("foliage", 0), c("foliage", 2), c("foliage", 2))
    # Brass corner triangles on blotter
    for bx, by in ((18, 26), (44, 26), (18, 32), (44, 32)):
        cv.rect(bx, by, bx + 1, by + 1, c("brass", 3))
    cv.pset(18, 26, c("brass", 5))
    cv.pset(45, 26, c("brass", 4))

    # --- 3E. Desktop Props: Banker's Lamp, Casebook, Magnifying Glass & Teacup ---
    # 1) Emerald-Green Shaded Brass Banker's Lamp (x=5..15, y=18..32) + Warm Pool of Light!
    # Warm golden pool of light cast onto left walnut desktop (x=5..17, y=25..33)
    cv.ellipse_fill(10.5, 29.5, 5.5, 3.2, c("cedar", 4))
    cv.ellipse_fill(10.5, 28.5, 3.6, 2.0, c("cedar", 5))
    # Weighted stepped brass lamp base (x=8..13, y=30..32)
    cv.rect(8, 31, 13, 32, c("brass", 3))
    cv.hline(8, 12, 30, c("brass", 4))
    cv.pset(9, 30, c("brass", 5))
    cv.hline(8, 13, 32, c("brass", 1))
    # Brass stem rising to shade (x=10..11, y=24..29)
    cv.vline(10, 24, 29, c("brass", 4))
    cv.vline(11, 24, 29, c("brass", 2))
    # Luminous bulb glow peeking under hood (y=24)
    cv.hline(7, 13, 24, c("yellow", 5))
    cv.hline(8, 12, 24, c("white", 6))
    # Iconic Cased-Emerald Glass Hood (x=5..15, y=19..23)
    cv.poly_fill([(7, 19), (13, 19), (15, 23), (5, 23)], c("green", 3))
    cv.hline(7, 13, 19, c("foliage", 0))      # top brass/glass contour
    cv.hline(7, 12, 20, c("green", 5))        # glossy glass highlight band!
    cv.pset(8, 20, c("white", 6))
    cv.hline(6, 14, 22, c("green", 2))
    cv.hline(5, 15, 23, c("brass", 3))        # brass bottom bezel rim

    # 2) Open Leather-Bound Detective Casebook on Blotter (x=20..33, y=27..32)
    cv.rect(20, 27, 33, 32, c("maple", 1))    # cordovan leather cover overhang
    cv.rect(21, 27, 26, 31, c("cream", 5))    # left page
    cv.rect(27, 27, 32, 31, c("cream", 6))    # sunlit right page
    cv.vline(26, 27, 31, c("cream", 2))       # center spine gutter
    cv.hline(22, 25, 28, c("slate", 2))       # ink case notes
    cv.hline(22, 25, 30, c("slate", 2))
    cv.hline(28, 31, 28, c("slate", 2))
    cv.hline(28, 30, 30, c("red", 3))         # underlined clue!
    # Crimson silk bookmark ribbon hanging over front blotter & lip (x=27, y=32..35)
    cv.vline(27, 32, 34, c("red", 3))
    cv.pset(27, 35, c("red", 2))

    # 3) Brass-Rimmed Magnifying Glass (x=35..44, y=27..33)
    # Circular brass bezel + cyan-white glinting convex lens (x=35..40, y=27..31)
    mag_rows = [
        ".bBBb....",
        "bGWWGb...",
        "BWggWB...",
        "bGggGb...",
        ".bbbbB...",
        ".....bwb.",
        "......bwb",
    ]
    m_legend = {
        "b": c("brass", 2),
        "B": c("brass", 4),
        "G": c("glass", 4),
        "g": c("glass", 5),
        "W": c("white", 6),
        "w": c("darkwood", 0),
    }
    cv.draw_glyph_map(35, 27, mag_rows, m_legend)

    # 4) Fine Bone-China Teacup & Saucer with Rising Steam (x=48..55, y=24..32)
    cv.ellipse_fill(51.5, 31.0, 3.2, 1.4, c("coolwhite", 3))  # saucer
    cv.hline(49, 53, 31, c("white", 5))
    cv.rect(50, 28, 53, 30, c("white", 6))                    # porcelain cup
    cv.vline(53, 28, 30, c("coolwhite", 3))
    cv.pset(54, 29, c("white", 5))                            # dainty handle
    cv.hline(50, 53, 28, c("blue", 3))                        # cobalt porcelain rim
    cv.hline(51, 52, 28, c("cha", 2))                         # hot Earl Grey tea
    # Delicate steam wisp
    cv.pset(51, 26, c("coolwhite", 4))
    cv.pset(52, 25, c("coolwhite", 3))
    cv.pset(51, 24, c("coolwhite", 2))

    # --- 3F. Carved Walnut Drawer Pedestals & Tucked Tufted-Leather Armchair (y=37..46) ---
    # Left Pedestal (x=4..19, y=37..45) & Right Pedestal (x=44..59, y=37..45)
    for px0, px1 in ((4, 19), (44, 59)):
        cv.rect(px0, 37, px1, 45, c("wood", 2))
        cv.vline(px0, 37, 45, c("darkwood", 0))
        cv.vline(px1, 37, 45, c("darkwood", 0))
        cv.vline(px0 + 1, 37, 44, c("wood", 3))
        # Upper & lower carved drawers
        for dy0, dy1 in ((37, 40), (41, 44)):
            cv.bevel_box(
                px0 + 2, dy0, px1 - 2, dy1, c("darkwood", 3), c("wood", 3), c("wood", 3), c("darkwood", 1), c("darkwood", 0)
            )
            # Gleaming brass bail drawer pull
            mx = (px0 + px1) // 2
            cv.hline(mx - 1, mx + 1, dy0 + 2, c("brass", 4))
            cv.pset(mx, dy0 + 2, c("brass", 5))
        # Carved bracket feet at y=45 with central cutout arch
        cv.hline(px0 + 4, px1 - 4, 45, c("darkwood", 0))

    # Deep Kneehole Modesty Recess (x=20..43, y=37..45)
    cv.rect(20, 37, 43, 44, c("ink", 0))
    cv.hline(20, 43, 45, c("darkwood", 0))

    # Tucked Burgundy-Leather Tufted Detective Chair Backrest (x=24..39, y=33..45)
    cv.hline(25, 38, 33, c("darkwood", 0))
    cv.hline(24, 39, 34, c("cedar", 4))
    cv.hline(24, 39, 35, c("wood", 3))
    cv.bevel_box(25, 36, 38, 42, c("red", 1), c("red", 3), c("red", 2), c("maple", 1), c("maple", 0))
    cv.vline(24, 35, 42, c("darkwood", 1))
    cv.vline(39, 35, 42, c("darkwood", 0))
    # Tufted leather buttons & brass studs
    for bx in (28, 31, 35):
        cv.pset(bx, 38, c("maple", 0))
        cv.pset(bx, 37, c("red", 2))
        cv.pset(bx, 40, c("maple", 0))
    for sy in (36, 38, 40, 42):
        cv.pset(25, sy, c("brass", 3))
        cv.pset(38, sy, c("brass", 2))
    # Chair wooden pedestal column & 4-prong brass-caster legs (y=43..45)
    cv.rect(31, 43, 32, 45, c("wood", 2))
    cv.hline(27, 36, 45, c("wood", 3))
    cv.pset(27, 45, c("brass", 4))
    cv.pset(36, 45, c("brass", 4))

    return cv


# =============================================================================
# 4. gm-w12-in-secret-bookcase.png (64x48, 4x3 — 회전 비밀 통로 고서적 책장)
#    Grand carved mahogany manor library bookcase (wood/cedar, clear 3/4 crown
#    cornice top): left bay packed with colorful gilt-spined leather grimoires
#    + brass globe; right bay pivoted half-open at a 3/4 angle into the dark
#    wall cavity, revealing descending stone secret-passage stairs lit by an
#    eerie amber wall torch!
# =============================================================================
def build_secret_bookcase(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Floor Contact Shadow & Brass Swing-Track Threshold Sill (y=45..47) ---
    cv.hline(3, 28, 46, c("darkwood", 0))
    cv.hline(4, 27, 47, c("ink", 0))
    # Solid stone threshold sill + gleaming brass floor guide rail arc (x=28..44, y=45..46)
    cv.hline(28, 44, 45, c("slate", 1))
    cv.hline(30, 42, 46, c("slate", 0))
    cv.hline(31, 41, 45, c("brass", 2))

    # --- 4B. Recessed Stone Secret-Passage Wall Cavity, Descending Stairs & Torch (x=27..45, y=3..45) ---
    # 3/4 Exposed Ancient Stone Wall Thickness Header at Top of Cavity (x=27..45, y=3..8)
    cv.hline(27, 45, 3, c("slate", 0))
    cv.rect(27, 4, 44, 7, c("slate", 3))
    cv.hline(28, 43, 4, c("stone", 5))        # sunlit 3/4 top edge of stone wall
    cv.hline(28, 43, 7, c("slate", 2))
    # Ashlar mortar joints on 3/4 stone header
    cv.vline(33, 4, 7, c("slate", 1))
    cv.vline(39, 4, 7, c("slate", 1))
    cv.hline(27, 44, 8, c("kuro", 1))         # stone lintel front arch soffit
    cv.hline(28, 43, 9, c("kuro", 0))

    # Pitch-Dark Subterranean Passageway Void (x=28..44, y=9..44)
    cv.rect(28, 9, 44, 44, c("kuro", 0))

    # Dressed Castle-Stone Left Jamb inside Passageway (x=28..30, y=9..44)
    for y in range(9, 45):
        course = (y - 9) // 5
        tone = c("slate", 2) if (course % 2 == 0) else c("slate", 3)
        cv.pset(28, y, c("slate", 1))
        cv.pset(29, y, tone)
        cv.pset(30, y, c("kuro", 1))
        if ((y - 9) % 5) == 0:
            cv.hline(28, 30, y, c("kuro", 0))

    # Eerie Flickering Amber Wall Torch & Radial Torchlight Halo (cx=33, cy=15)
    for gy in range(10, 25):
        for gx in range(29, 42):
            d = math.hypot((gx - 33.5) * 0.95, (gy - 15.0) * 1.0)
            if d <= 2.6:
                cv.pset(gx, gy, c("rooftile", 2))
            elif d <= 4.4:
                cv.pset(gx, gy, c("rooftile", 1))
            elif d <= 6.2 and gx >= 30:
                cv.pset(gx, gy, c("ink", 1))

    # Warm torchlight grazing the stone jamb stones near y=12..21
    for wy in (12, 13, 15, 16, 17, 18, 20):
        cv.pset(29, wy, c("stone", 4))
        cv.pset(30, wy, c("rooftile", 2))

    # Wrought-iron wall torch sconce + diagonal wooden brand + flickering flame
    cv.pset(31, 19, c("kuro", 3))             # iron wall ring
    cv.pset(32, 19, c("steel", 3))
    cv.pset(32, 20, c("kuro", 2))
    cv.pset(32, 18, c("wood", 3))             # wooden torch shaft
    cv.pset(33, 17, c("wood", 4))
    # Bright multi-tone amber-gold torch flame (x=32..35, y=12..16)
    cv.pset(33, 16, c("orange", 4))
    cv.hline(33, 34, 15, c("yellow", 5))
    cv.pset(33, 15, c("white", 6))            # white-hot core
    cv.hline(33, 34, 14, c("orange", 4))
    cv.pset(34, 13, c("red", 3))
    cv.pset(33, 12, c("orange", 3))           # flickering spark!

    # 4 Descending 3/4 Stone Steps Leading Down into the Crypts (y=26..44)
    # Deeper steps are narrower, darker, and recessed right; foreground threshold is widest & warmest!
    steps_spec = [
        # (x0, x1, tread_y0, tread_y1, riser_y, tread_col, nose_col, riser_col)
        (33, 42, 26, 27, 28, c("slate", 1), c("slate", 2), c("kuro", 0)),
        (32, 42, 29, 31, 32, c("slate", 2), c("stone", 3), c("kuro", 1)),
        (31, 43, 33, 36, 37, c("slate", 3), c("stone", 4), c("slate", 1)),
        (30, 43, 38, 41, 43, c("stone", 3), c("stone", 5), c("slate", 1)),
    ]
    for sx0, sx1, ty0, ty1, ry, tcol, ncol, rcol in steps_spec:
        cv.rect(sx0, ty0, sx1, ty1, tcol)
        cv.hline(sx0, sx1, ty0, ncol)         # sunlit / torchlit 3/4 step nose!
        cv.rect(sx0, ty1 + 1, sx1, ry, rcol)  # vertical stone riser
        # Stone slab joint lines
        mid_s = (sx0 + sx1) // 2
        cv.vline(mid_s, ty0, ty1, c("slate", 1))
    # Warm amber torchlight reflection kissing the middle of step noses!
    cv.hline(33, 36, 29, c("cedar", 4))
    cv.hline(32, 37, 33, c("cedar", 4))
    cv.hline(32, 37, 38, c("cream", 4))
    cv.hline(29, 43, 44, c("slate", 2))       # stone threshold sill

    # --- 4C. Left Stationary Grand Carved Mahogany Bookcase Bay (x=2..28, y=1..45) ---
    # Clear 3/4 Horizontal Mahogany Crown Cornice Top (x=2..28, y=1..8 — deep 3/4 top!)
    cv.hline(2, 28, 1, c("darkwood", 0))      # soft wood[0] rear contour
    cv.bevel_box(
        2,
        2,
        28,
        6,
        fill_col=c("wood", 3),
        top_col=c("cedar", 3),
        left_col=c("cedar", 4),
        right_col=c("wood", 2),
        bot_col=c("cedar", 4),
    )
    cv.vline(2, 1, 8, c("darkwood", 0))
    cv.vline(28, 1, 8, c("darkwood", 0))
    # Woodgrain streaks on 3/4 crown top
    cv.hline(6, 12, 4, c("wood", 4))
    cv.hline(17, 23, 3, c("wood", 2))
    # Stepped dentil & ogee crown molding (y=7..9) + carved brass escutcheon
    cv.hline(3, 27, 7, c("wood", 2))
    for dx in range(4, 27, 3):
        cv.pset(dx, 7, c("cedar", 3))
    cv.hline(3, 27, 8, c("darkwood", 1))
    cv.hline(4, 26, 9, c("darkwood", 0))
    # Brass crest boss centered on cornice frieze (x=14..16, y=6..8)
    cv.rect(14, 6, 16, 7, c("brass", 3))
    cv.pset(15, 6, c("brass", 5))

    # Bookcase Outer Frame & Fluted Mahogany Pilasters (x=3..5 and x=25..27, y=9..45)
    cv.rect(3, 9, 27, 45, c("darkwood", 1))
    cv.vline(3, 9, 45, c("darkwood", 0))
    cv.vline(27, 9, 45, c("darkwood", 0))
    for px in (4, 25):
        cv.vline(px, 9, 44, c("wood", 3))
        cv.vline(px + 1, 9, 44, c("wood", 2))
        for cap_y in (9, 18, 27, 36, 44):
            cv.hline(px, px + 1, cap_y, c("cedar", 3))

    # Dark Recessed Shelf Cavities (x=6..24):
    #   Shelf 1: y=10..17, plank y=18
    #   Shelf 2: y=19..26, plank y=27
    #   Shelf 3: y=28..35, plank y=36
    for sy0, sy1, py in ((10, 17, 18), (19, 26, 27), (28, 35, 36)):
        cv.rect(6, sy0, 24, sy1, c("darkwood", 0))
        cv.hline(6, 24, sy0, c("ink", 0))
        cv.hline(5, 25, py, c("cedar", 3))    # sunlit shelf edge

    # Shelf 1 (y=11..17): Packed Colorful Gilt-Spined Leather Grimoires!
    # Each tuple: (x0, width, top_y, ramp_name, shade_hi, shade_lo, gilt_y1, gilt_y2)
    shelf1_books = [
        (6, 2, 11, "red", 3, 1, 12, 16),
        (8, 2, 12, "navy", 3, 1, 13, 16),
        (10, 3, 11, "foliage", 3, 2, 12, 15),
        (13, 2, 12, "cha", 4, 2, 13, 16),
        (15, 2, 11, "purple", 5, 3, 12, 16),
        (17, 3, 11, "maple", 3, 1, 13, 15),
        (20, 2, 12, "blue", 3, 1, 13, 16),
        (22, 2, 11, "wood", 4, 2, 12, 16),
    ]
    for bx, bw, by, bramp, bhi, blo, gy1, gy2 in shelf1_books:
        cv.rect(bx, by, bx + bw - 1, 17, c(bramp, blo))
        cv.vline(bx, by, 17, c(bramp, bhi))
        cv.pset(bx, by, c("cream", 4))        # 3/4 page-block top sliver!
        cv.hline(bx, bx + bw - 1, gy1, c("brass", 4))
        cv.hline(bx, bx + bw - 1, gy2, c("brass", 3))

    # Shelf 2 (y=20..26): Left Cluster of Grimoires (x=6..15) + Gleaming Brass Celestial Globe (x=17..23)!
    shelf2_books = [
        (6, 2, 20, "navy", 3, 1, 21, 25),
        (8, 3, 20, "red", 3, 2, 22, 25),
        (11, 2, 21, "midori", 4, 2, 22, 25),
        (13, 2, 20, "cha", 5, 3, 21, 25),
    ]
    for bx, bw, by, bramp, bhi, blo, gy1, gy2 in shelf2_books:
        cv.rect(bx, by, bx + bw - 1, 26, c(bramp, blo))
        cv.vline(bx, by, 26, c(bramp, bhi))
        cv.pset(bx, by, c("cream", 4))
        cv.hline(bx, bx + bw - 1, gy1, c("brass", 4))
        cv.hline(bx, bx + bw - 1, gy2, c("brass", 3))
    # Tilted tome leaning at x=15..16
    cv.line(15, 21, 16, 26, c("maple", 3))
    cv.pset(15, 22, c("brass", 4))

    # Antique Brass Celestial/World Globe in Right Niche of Shelf 2 (x=18..23, y=20..26)
    globe_rows = [
        "..bBb.",
        ".tTCbB",
        "tWTTCb",
        ".ttTbb",
        "..bB..",
        ".bBBb.",
    ]
    gl_legend = {
        "b": c("brass", 2),
        "B": c("brass", 4),
        "t": c("teal", 2),
        "T": c("teal", 4),
        "C": c("cream", 4),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(18, 21, globe_rows, gl_legend)

    # Shelf 3 (y=29..35): Heavy Arcane Folios + Pulled-Out Secret Trigger Tome!
    shelf3_books = [
        (6, 3, 29, "foliage", 3, 1, 30, 34),
        (9, 2, 30, "red", 3, 1, 31, 34),
        (11, 3, 29, "navy", 3, 2, 30, 34),
        (14, 2, 29, "wood", 4, 2, 31, 34),
        (16, 3, 30, "purple", 5, 3, 31, 34),
        (19, 2, 29, "maple", 3, 1, 30, 34),
    ]
    for bx, bw, by, bramp, bhi, blo, gy1, gy2 in shelf3_books:
        cv.rect(bx, by, bx + bw - 1, 35, c(bramp, blo))
        cv.vline(bx, by, 35, c(bramp, bhi))
        cv.pset(bx, by, c("cream", 4))
        cv.hline(bx, bx + bw - 1, gy1, c("brass", 4))
        cv.hline(bx, bx + bw - 1, gy2, c("brass", 3))
    # Pulled-forward crimson-and-gold secret latch lever tome at x=22..24!
    cv.line(23, 29, 21, 35, c("red", 4))
    cv.line(24, 29, 22, 35, c("red", 2))
    cv.pset(23, 30, c("yellow", 5))
    cv.pset(22, 33, c("brass", 4))

    # Lower Carved Walnut Fielded Base Cabinet & Plinth (x=4..26, y=37..45)
    cv.bevel_box(6, 38, 24, 43, c("wood", 2), c("cedar", 3), c("wood", 3), c("darkwood", 1), c("darkwood", 0))
    cv.rect_outline(8, 39, 22, 42, c("wood", 3))
    cv.pset(15, 40, c("brass", 4))            # brass keyhole escutcheon
    cv.hline(3, 27, 44, c("cedar", 3))
    cv.hline(3, 27, 45, c("darkwood", 0))

    # --- 4D. Right Bookcase Wing Pivoted Half-Open at 3/4 Oblique Angle (x=42..61, y=4..47) ---
    # Helper: oblique slope dy = (x - 45) // 4 so x=45..60 steps cleanly +0..+3px downward!
    # 1) Thick Exposed Mahogany Door-Edge Stile + Heavy Wrought-Iron Pivot Hinges (x=42..45, y=4..45)
    cv.vline(42, 5, 44, c("darkwood", 0))
    cv.vline(43, 4, 45, c("cedar", 4))        # sunlit thick oak door edge!
    cv.vline(44, 4, 45, c("wood", 3))
    cv.vline(45, 5, 45, c("darkwood", 1))
    # Upper & Lower Wrought-Iron & Brass Pivot Strap Hinges (y=14..16 and y=35..37)
    for hy in (14, 35):
        cv.rect(41, hy, 45, hy + 2, c("steel", 2))
        cv.hline(41, 45, hy, c("coolwhite", 3))
        cv.hline(41, 45, hy + 2, c("kuro", 0))
        cv.pset(43, hy + 1, c("brass", 5))    # gleaming brass pivot pin

    # 2) Stepped 3/4 Oblique Parallelogram Crown Cornice Top (x=44..61, y=4..12)
    for x in range(44, 61):
        sl = (x - 44) // 4
        cv.pset(x, 4 + sl, c("darkwood", 0))  # rear angled contour
        cv.pset(x, 5 + sl, c("cedar", 3))     # 3/4 oblique top plane
        cv.pset(x, 6 + sl, c("wood", 3))
        cv.pset(x, 7 + sl, c("wood", 3))
        cv.pset(x, 8 + sl, c("cedar", 4))     # sunlit front angled cornice lip!
        cv.pset(x, 9 + sl, c("wood", 2))      # angled molding
        cv.pset(x, 10 + sl, c("darkwood", 1))
    cv.vline(61, 8, 46, c("darkwood", 0))     # outer right stile contour
    cv.vline(60, 8, 46, c("wood", 2))

    # 3) Angled Foreshortened Bookcase Interior & 3 Sloping Shelves of Grimoires (x=46..59)
    for x in range(46, 60):
        sl = (x - 46) // 4
        cv.vline(x, 11 + sl, 44 + sl, c("darkwood", 0))
        # Three sloping shelf planks
        for base_sy in (18, 27, 36):
            cv.pset(x, base_sy + sl, c("cedar", 3))
            cv.pset(x, base_sy + sl + 1, c("darkwood", 1))

    # Foreshortened Gilt-Spined Grimoires along the 3 Angled Shelves (x=46..59)
    angled_palette = [
        ("red", 3, 1),
        ("navy", 3, 1),
        ("foliage", 3, 1),
        ("cha", 4, 2),
        ("maple", 3, 1),
        ("blue", 3, 1),
        ("purple", 5, 3),
    ]
    for shelf_idx, base_bot in enumerate((17, 26, 35)):
        for i, bx in enumerate(range(46, 60, 2)):
            sl = (bx - 46) // 4
            ramp_n, hi_i, lo_i = angled_palette[(i + shelf_idx * 2) % len(angled_palette)]
            top_b = base_bot - 5 + (i % 2) + sl
            bot_b = base_bot + sl
            cv.vline(bx, top_b, bot_b, c(ramp_n, hi_i))
            if bx + 1 <= 59:
                cv.vline(bx + 1, top_b, bot_b, c(ramp_n, lo_i))
            cv.pset(bx, top_b, c("cream", 4))
            cv.pset(bx, top_b + 1, c("brass", 4))
            cv.pset(bx, bot_b - 1, c("brass", 3))

    # 4) Angled Lower Wainscot Base Panel & Stepped Floor Shadow (x=46..60, y=38..47)
    for x in range(46, 60):
        sl = (x - 46) // 4
        cv.vline(x, 38 + sl, 43 + sl, c("wood", 2))
        cv.pset(x, 38 + sl, c("cedar", 3))
        cv.pset(x, 43 + sl, c("cedar", 3))
        cv.pset(x, 44 + sl, c("darkwood", 1))
        cv.pset(x, 45 + sl, c("darkwood", 0))
        if 46 + sl < 48:
            cv.pset(x, 46 + sl, c("ink", 0))

    return cv


# =============================================================================
# 5. gm-w12-in-gothic-fireplace.png (64x48, 4x3 — 사슴 박제 고딕 대리석 벽난로)
#    Imposing dark-veined marble & carved-walnut Gothic chimneypiece: mounted
#    10-point stag trophy head on a heraldic shield above a deep 3/4 mantel
#    shelf holding twin brass candlesticks & an antique mantel clock; arched
#    brick-lined firebox roaring with bright orange-gold hearth flames, brass
#    andirons, and wrought-iron fire tools!
# =============================================================================
def build_gothic_fireplace(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Upper Carved-Walnut Overmantel Chimney Breast (x=11..52, y=1..19) ---
    # 3/4 Walnut Overmantel Cornice Cap (y=1..3)
    cv.hline(11, 52, 1, c("darkwood", 0))
    cv.hline(11, 52, 2, c("cedar", 4))        # sunlit 3/4 top ledge
    cv.hline(11, 52, 3, c("wood", 3))
    cv.pset(11, 2, c("darkwood", 0))
    cv.pset(52, 2, c("darkwood", 0))

    # Flanking recessed pale-marble chimney side returns (x=9..11 and x=52..54, y=6..19)
    cv.rect(9, 6, 11, 19, c("stone", 3))
    cv.vline(9, 6, 19, c("stone", 0))
    cv.pset(10, 6, c("stone", 5))
    cv.rect(52, 6, 54, 19, c("stone", 2))
    cv.vline(54, 6, 19, c("stone", 0))

    # Rich Fielded Dark-Walnut Overmantel Paneling (x=11..52, y=4..19)
    cv.rect(11, 4, 52, 19, c("wood", 2))
    cv.vline(11, 3, 19, c("darkwood", 0))
    cv.vline(52, 3, 19, c("darkwood", 0))
    cv.vline(12, 4, 19, c("wood", 3))
    cv.vline(51, 4, 19, c("darkwood", 1))
    # Recessed burgundy-and-walnut gothic panel framing behind trophy (x=14..49, y=5..18)
    cv.bevel_box(14, 5, 49, 18, c("darkwood", 2), c("darkwood", 0), c("darkwood", 0), c("wood", 3), c("wood", 3))

    # --- 5B. Heraldic Shield & Mounted 10-Point Stag Trophy Head (x=14..49, y=2..16) ---
    # Carved Crimson-and-Gold Heraldic Escutcheon Shield (cx=31.5, x=25..38, y=4..16)
    shield_rows = [
        ".bBBBBBBBBBBb.",
        "bBrrrrBBMMMMBb",
        "BrrrrrBBMMMMMB",
        "BrrrrrBBMMMMMB",
        "BrrBBBBBBBBrrB",
        "BrBBMMMMMMBBrB",
        ".bBMMMMMMMMBb.",
        "..bBMMMMMMBb..",
        "...bBMMMMBb...",
        "....bbBBbb....",
    ]
    sh_legend = {
        "b": c("darkwood", 0),
        "B": c("brass", 3),
        "r": c("red", 2),
        "M": c("maple", 1),
    }
    cv.draw_glyph_map(25, 5, shield_rows, sh_legend)

    # Majestic Sweeping 10-Point Ivory Antlers (5 tines left x=15..28, 5 tines right x=35..48, y=2..11)
    # Left rack main beam curving from skull (29, 9) out-up to (16, 4)
    cv.line(29, 9, 24, 8, c("cream", 5))
    cv.line(24, 8, 19, 6, c("cream", 5))
    cv.line(19, 6, 16, 4, c("white", 6))
    cv.line(28, 10, 20, 7, c("cream", 2))     # underside beam shadow
    # 5 Distinct Left Antler Tines (Tines 1..5):
    cv.line(27, 8, 26, 5, c("cream", 6))      # L1 brow tine
    cv.pset(26, 4, c("white", 6))
    cv.line(24, 8, 23, 4, c("cream", 5))      # L2 bez tine
    cv.pset(23, 3, c("white", 6))
    cv.line(21, 7, 20, 3, c("cream", 6))      # L3 trez tine
    cv.pset(20, 2, c("white", 6))
    cv.line(18, 6, 17, 2, c("cream", 6))      # L4 royal tine
    cv.line(19, 7, 15, 7, c("cream", 4))      # L5 outer fork tine

    # Right rack main beam curving symmetrically from (34, 9) out-up to (47, 4)
    cv.line(34, 9, 39, 8, c("cream", 5))
    cv.line(39, 8, 44, 6, c("cream", 5))
    cv.line(44, 6, 47, 4, c("white", 6))
    cv.line(35, 10, 43, 7, c("cream", 2))
    # 5 Distinct Right Antler Tines (Tines 6..10 -> 10-Point Royal Stag!):
    cv.line(36, 8, 37, 5, c("cream", 6))      # R1 brow tine
    cv.pset(37, 4, c("white", 6))
    cv.line(39, 8, 40, 4, c("cream", 5))      # R2 bez tine
    cv.pset(40, 3, c("white", 6))
    cv.line(42, 7, 43, 3, c("cream", 6))      # R3 trez tine
    cv.pset(43, 2, c("white", 6))
    cv.line(45, 6, 46, 2, c("cream", 6))      # R4 royal tine
    cv.line(44, 7, 48, 7, c("cream", 4))      # R5 outer fork tine

    # Sculpted 3/4 Taxidermy Stag Head, Perked Ears & Furred Neck (x=26..37, y=8..16)
    stag_rows = [
        "eE..wCCw..Ee",
        ".ewCCCCCCwe.",
        "..wCYccYCw..",
        "..wcCCCCcw..",
        "...wcnncw...",
        "...wwkkww...",
        "....wwww....",
    ]
    st_legend = {
        "e": c("wood", 1),
        "E": c("kinari", 3),                  # inner ear
        "w": c("darkwood", 1),                # soft fur contour
        "c": c("wood", 3),                    # rich chestnut coat
        "C": c("cedar", 4),                   # sunlit muzzle & brow bridge
        "n": c("cedar", 3),
        "Y": c("yellow", 4),                  # glinting amber taxidermy eyes!
        "k": c("darkwood", 0),                # dark stag nose
    }
    cv.draw_glyph_map(26, 9, stag_rows, st_legend)

    # --- 5C. Deep 3/4 Dark-Veined Pale Marble Mantel Shelf & Mantel Props (x=5..58, y=12..26) ---
    # Projecting 3/4 Horizontal Marble Mantel Top Plane (x=5..58, y=20..23 — clear 3/4 shelf!)
    cv.hline(5, 58, 19, c("stone", 0))        # rear shelf contour
    cv.rect(5, 20, 58, 23, c("stone", 5))
    cv.hline(6, 57, 20, c("coolwhite", 5))    # bright rear-left top bevel
    cv.hline(6, 57, 23, c("white", 6))        # crisp sunlit front marble bullnose!
    cv.vline(5, 20, 25, c("stone", 0))
    cv.vline(58, 20, 25, c("stone", 0))
    # Delicate diagonal grey-violet marble veins across 3/4 shelf top
    for vx in (14, 23, 39, 46):
        cv.line(vx, 20, vx + 2, 22, c("stone", 3))
        cv.pset(vx + 1, 21, c("slate", 3))
    # Molded marble mantel frieze (y=24..25) + deep under-mantel shadow (y=26)
    cv.hline(6, 57, 24, c("stone", 4))
    cv.hline(6, 57, 25, c("stone", 2))
    cv.hline(7, 56, 26, c("stone", 0))

    # Twin Brass Candlesticks on Left (cx=10) & Right (cx=53) Ends of Mantel Shelf (y=12..22)
    for mcx in (10, 53):
        cv.hline(mcx - 2, mcx + 2, 22, c("brass", 2))   # resting on 3/4 marble top!
        cv.hline(mcx - 1, mcx + 1, 21, c("brass", 4))
        cv.pset(mcx, 20, c("brass", 3))
        cv.hline(mcx - 1, mcx + 1, 19, c("brass", 4))   # drip bobeche
        cv.vline(mcx, 15, 18, c("cream", 5))            # ivory taper
        cv.pset(mcx, 16, c("white", 6))
        cv.pset(mcx, 14, c("yellow", 5))                # candle flame
        cv.pset(mcx, 13, c("white", 6))
        cv.pset(mcx, 12, c("orange", 4))

    # Antique Mahogany & Brass Tambour Mantel Clock in Center of Shelf (x=27..36, y=16..22)
    cv.poly_fill([(29, 16), (34, 16), (36, 19), (36, 22), (27, 22), (27, 19)], c("wood", 2))
    cv.hline(29, 34, 16, c("cedar", 4))       # sunlit domed clock top
    cv.pset(31, 15, c("brass", 4))            # brass finial atop clock
    cv.pset(32, 15, c("brass", 4))
    cv.hline(27, 36, 22, c("brass", 3))       # brass bracket feet on marble shelf
    # Crisp circular white enamel dial + brass bezel + clock hands (x=30..33, y=17..20)
    cv.rect(30, 17, 33, 20, c("white", 6))
    cv.pset(30, 17, c("brass", 4))
    cv.pset(33, 17, c("brass", 3))
    cv.pset(30, 20, c("brass", 3))
    cv.pset(33, 20, c("brass", 2))
    cv.pset(31, 18, c("kuro", 0))             # minute hand (12 o'clock midnight!)
    cv.pset(31, 19, c("kuro", 0))
    cv.pset(32, 19, c("kuro", 1))             # hour hand

    # Small emerald elixir bottle & gilt goblet garnish flanking the clock on shelf
    cv.rect(19, 19, 20, 21, c("teal", 3))
    cv.pset(19, 18, c("brass", 4))
    cv.pset(19, 20, c("teal", 5))
    cv.rect(43, 19, 44, 21, c("brass", 3))
    cv.pset(43, 19, c("brass", 5))

    # --- 5D. Fluted Marble Chimneypiece Jambs & Arched Brick Firebox (x=7..56, y=27..42) ---
    # Left Fluted Marble Pilaster (x=7..16, y=27..42) & Right Pilaster (x=47..56, y=27..42)
    for px0, px1 in ((7, 16), (47, 56)):
        cv.rect(px0, 27, px1, 42, c("stone", 4))
        cv.vline(px0, 27, 42, c("stone", 0))
        cv.vline(px1, 27, 42, c("stone", 0))
        # Carved marble corbel capital (y=27..29)
        cv.hline(px0 + 1, px1 - 1, 27, c("white", 6))
        cv.hline(px0 + 1, px1 - 1, 29, c("stone", 2))
        # Vertical fluted marble channels
        for fx in (px0 + 2, px0 + 4, px0 + 6):
            cv.vline(fx, 30, 40, c("slate", 3))
            cv.vline(fx + 1, 30, 40, c("stone", 5))
        # Subtle marble vein
        cv.line(px0 + 1, 33, px0 + 3, 36, c("stone", 3))
        cv.hline(px0 + 1, px1 - 1, 41, c("stone", 5))

    # Carved Gothic Tudor-Arch Marble Spandrel & Keystone (x=17..46, y=27..32)
    cv.rect(17, 27, 46, 31, c("slate", 2))
    cv.hline(17, 46, 27, c("stone", 4))
    # Central carved marble keystone (x=30..33, y=27..30)
    cv.bevel_box(30, 27, 33, 30, c("stone", 4), c("white", 5), c("stone", 5), c("stone", 2), c("stone", 1))

    # Arched Soot-Darkened Firebrick Hearth Cavity (x=17..46, y=29..42)
    for y in range(29, 43):
        for x in range(17, 47):
            # Arch curve cut in upper corners (y=29..32)
            dx_edge = min(x - 17, 46 - x)
            if (y - 29) + dx_edge < 4:
                continue
            # Coursed firebrick pattern illuminated toward center hearth fire!
            dist_fire = math.hypot((x - 31.5) * 0.85, (y - 38.0) * 1.1)
            is_mortar = ((y % 2) == 0) or (((x + (y // 2) * 3) % 5) == 0)
            if dist_fire <= 8.5:
                col = c("brick", 1) if is_mortar else c("brick", 3)
            elif dist_fire <= 12.0:
                col = c("brick", 0) if is_mortar else c("brick", 2)
            else:
                col = c("kuro", 0) if is_mortar else c("kuro", 1)
            cv.pset(x, y, col)
    # Crisp dark-slate arch ring framing the firebox opening
    cv.line(17, 33, 21, 29, c("stone", 3))
    cv.line(46, 33, 42, 29, c("stone", 2))
    cv.hline(21, 29, 29, c("stone", 3))
    cv.hline(34, 42, 29, c("stone", 3))

    # --- 5E. Charred Oak Logs, Roaring Hearth Flames, Brass Andirons & Iron Fire Tools ---
    # Split charred oak logs & glowing crimson embers on grate (x=22..41, y=39..42)
    cv.rect(23, 40, 40, 42, c("darkwood", 0))
    cv.line(23, 39, 33, 41, c("darkwood", 2))
    cv.line(40, 39, 30, 41, c("darkwood", 1))
    for ex in (25, 28, 31, 34, 37):
        cv.pset(ex, 41, c("red", 4))
        cv.pset(ex + 1, 42, c("orange", 4))

    # Multi-Tongued Roaring Orange-Gold Hearth Flames (x=23..40, y=30..40)
    flame_rows = [
        ".......r..o.......",
        ".....r.o..Yo.r....",
        "....ro.Yo.YY.or...",
        "...roY.YYoYY.Yor..",
        "..roYYoYYYYYoYYor.",
        "..oYYYWWYYYYWWYYo.",
        "..oYYWWWWWWWWYYYo.",
        "...oYWWWWWWWWYYo..",
        "....rrYYYYYYoor...",
    ]
    fl_legend = {
        "r": c("red", 3),
        "o": c("orange", 4),
        "Y": c("yellow", 5),
        "W": c("white", 6),
    }
    cv.draw_glyph_map(23, 31, flame_rows, fl_legend)

    # Twin Brass Ball-Top Andirons / Firedogs (left x=19..21, right x=42..44, y=35..42)
    for ax in (20, 43):
        cv.rect(ax, 35, ax, 36, c("brass", 5))     # gleaming brass ball finial
        cv.pset(ax + 1, 36, c("brass", 3))
        cv.vline(ax, 37, 41, c("brass", 3))        # turned brass upright
        cv.hline(ax - 1, ax + 1, 41, c("brass", 2))
        cv.pset(ax - 1, 42, c("kuro", 1))          # wrought-iron splayed legs
        cv.pset(ax + 1, 42, c("kuro", 1))

    # Wrought-Iron Companion Stand & Fire Tools beside Right Jamb (x=55..60, y=29..44)
    cv.pset(57, 29, c("brass", 5))                 # brass top finial knob
    cv.hline(55, 59, 30, c("kuro", 2))             # tool hanger crossbar
    cv.vline(57, 30, 43, c("steel", 3))            # central iron rod
    cv.vline(55, 31, 41, c("kuro", 2))             # hanging poker
    cv.pset(55, 41, c("steel", 4))                 # poker hook tip
    cv.vline(59, 31, 40, c("kuro", 2))             # hanging ash shovel
    cv.rect(58, 40, 60, 42, c("steel", 2))         # shovel blade
    cv.hline(55, 60, 43, c("kuro", 1))             # heavy cast-iron base on hearth
    cv.hline(55, 60, 44, c("kuro", 0))

    # --- 5F. Raised 3/4 Veined-Marble Hearth Slab & Warm Firelight Glow (x=3..60, y=42..47) ---
    # 3/4 Horizontal Hearth Top Plane (y=42..44)
    cv.rect(4, 43, 59, 44, c("stone", 5))
    cv.hline(4, 59, 42, c("stone", 4))
    cv.vline(3, 42, 46, c("stone", 0))
    cv.vline(60, 42, 46, c("stone", 0))
    # Warm golden-amber firelight reflection dancing across central marble hearth (x=19..44)!
    cv.hline(20, 43, 43, c("cream", 5))
    cv.hline(24, 39, 43, c("yellow", 5))
    cv.hline(28, 35, 43, c("white", 6))
    cv.hline(22, 41, 44, c("cream", 4))
    # Chiseled Marble Hearth Front Riser & Ashlar Joints (y=45..46) + Floor Contact Shadow (y=47)
    cv.hline(4, 59, 45, c("stone", 3))
    cv.hline(4, 59, 46, c("stone", 1))
    for jx in (14, 25, 38, 49):
        cv.vline(jx, 43, 46, c("stone", 2))
    cv.hline(3, 60, 47, c("stone", 0))

    return cv


# =============================================================================
# 6. gm-w12-in-vampire-sarcophagus.png (64x48, 4x3 — 벨벳 단상 뱀파이어 대리석 석관)
#    Raised 3/4 stone crypt dais draped in gold-fringed blood-red velvet
#    supporting an ornate carved pale-marble & obsidian vampire sarcophagus:
#    heavy 3/4 sculpted lid shifted slightly ajar (crimson silk peek inside!)
#    carved with a bat-winged nobleman effigy/crest, flanked at all 4 corners
#    by tall wrought-iron floor candelabra.
# =============================================================================
def build_vampire_sarcophagus(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # Helper to draw one Tall Gothic Wrought-Iron 3-Candle Floor Candelabrum
    def draw_iron_candelabrum(cx: int, top_y: int, base_y: int) -> None:
        # Floor / dais contact shadow beneath scrolled iron tripod
        cv.hline(cx - 3, cx + 3, base_y + 1, c("maple", 0))
        # Scrolled wrought-iron tripod feet (base_y-2 .. base_y)
        cv.hline(cx - 3, cx + 3, base_y, c("kuro", 0))
        cv.hline(cx - 2, cx + 2, base_y - 1, c("kuro", 2))
        cv.pset(cx - 3, base_y - 1, c("steel", 2))
        cv.pset(cx + 3, base_y - 1, c("kuro", 1))
        cv.pset(cx, base_y - 2, c("brass", 3))        # brass base collar

        # Twisted black wrought-iron vertical shaft
        cv.vline(cx, top_y + 7, base_y - 3, c("kuro", 1))
        for sy in range(top_y + 8, base_y - 3, 2):
            cv.pset(cx, sy, c("steel", 3))            # spiral iron highlight
        # Central ornate brass knop ring mid-shaft
        mid_y = (top_y + 7 + base_y - 3) // 2
        cv.hline(cx - 1, cx + 1, mid_y, c("brass", 3))
        cv.pset(cx, mid_y, c("brass", 5))

        # Wrought-iron gothic scroll crossbar & 3 brass candle bobeches
        arm_y = top_y + 7
        cv.hline(cx - 3, cx + 3, arm_y, c("kuro", 2))
        cv.pset(cx - 2, arm_y + 1, c("kuro", 1))      # gothic iron scroll curls
        cv.pset(cx + 2, arm_y + 1, c("kuro", 1))
        for dx, lift in ((-3, 1), (0, 0), (3, 1)):
            bx = cx + dx
            by = arm_y - 1 + lift
            cv.pset(bx, by, c("brass", 4))            # brass drip cup
            # Ivory wax candle taper (3px tall)
            cv.vline(bx, by - 3, by - 1, c("cream", 5))
            cv.pset(bx, by - 2, c("white", 6))
            # Flickering golden-amber flame (3px tall)
            cv.pset(bx, by - 4, c("yellow", 5))
            cv.pset(bx, by - 5, c("white", 6))
            cv.pset(bx, by - 6, c("orange", 4))
            if dx == 0:
                cv.pset(bx, by - 7, c("red", 3))

    # --- 6A. Raised Two-Tier 3/4 Stone Crypt Dais & Gold-Fringed Velvet Drape (x=2..61, y=16..47) ---
    # Ground contact shadow beneath lower crypt step (y=47)
    cv.hline(3, 60, 47, c("kuro", 0))

    # Upper 3/4 Horizontal Stone Dais Platform (x=4..59, y=16..40)
    cv.bevel_box(4, 16, 59, 40, c("slate", 3), c("stone", 4), c("stone", 4), c("slate", 1), c("stone", 5))
    cv.hline(4, 59, 16, c("slate", 0))                # soft slate[0] rear contour
    cv.vline(3, 17, 43, c("slate", 0))
    cv.vline(60, 17, 43, c("slate", 0))
    # Ashlar flagstone joints visible on outer stone dais wings
    for sy in (22, 28, 34):
        cv.hline(4, 9, sy, c("slate", 2))
        cv.hline(54, 59, sy, c("slate", 2))

    # Stepped Two-Tier Stone Crypt Risers at Front (y=41..46)
    # Tier 1 Riser (y=41..42)
    cv.hline(4, 59, 41, c("slate", 2))
    cv.hline(4, 59, 42, c("slate", 1))
    # Tier 2 Projecting Lower Step Tread (y=43..44) & Front Riser (y=45..46)
    cv.vline(2, 43, 46, c("slate", 0))
    cv.vline(61, 43, 46, c("slate", 0))
    cv.hline(3, 60, 43, c("stone", 4))                # sunlit 3/4 lower step nose!
    cv.hline(3, 60, 44, c("slate", 3))
    cv.hline(3, 60, 45, c("slate", 2))
    cv.hline(3, 60, 46, c("slate", 0))
    for jx in (10, 53):
        cv.vline(jx, 41, 46, c("slate", 1))

    # Sumptuous Gold-Fringed Blood-Red Velvet Dais Drape (x=7..56, y=18..40 + front runner x=15..48, y=40..46)
    cv.rect(7, 18, 56, 40, c("maple", 2))
    # Subtle plush velvet pile sheen on 3/4 top surface
    for y in range(19, 40):
        for x in range(8, 56):
            if ((x * 3 + y * 5) % 8) == 0:
                cv.pset(x, y, c("red", 2))
            elif ((x + y) % 11) == 0:
                cv.pset(x, y, c("maple", 1))
    # Burnished Gold Braid Border framing the velvet dais top
    cv.rect_outline(7, 18, 56, 40, c("brass", 3))
    for gx in range(8, 56, 2):
        cv.pset(gx, 18, c("brass", 4))
        cv.pset(gx, 40, c("brass", 4))

    # Velvet Runner Cascading Down Both Front Crypt Steps (x=16..47, y=40..46)
    cv.rect(16, 40, 47, 45, c("maple", 2))
    cv.hline(16, 47, 40, c("red", 3))                 # sunlit upper step fold!
    cv.hline(16, 47, 41, c("maple", 1))               # vertical riser shade
    cv.hline(16, 47, 42, c("maple", 0))
    cv.hline(16, 47, 43, c("red", 3))                 # sunlit lower step fold!
    cv.hline(16, 47, 44, c("red", 1))
    # Gold braid side trims + hanging gold bullion fringe tassels along y=45..46!
    cv.vline(16, 40, 45, c("brass", 4))
    cv.vline(47, 40, 45, c("brass", 3))
    for tx in range(16, 48):
        cv.pset(tx, 45, c("brass", 4) if (tx % 2 == 0) else c("brass", 2))
        if (tx % 2) == 0:
            cv.pset(tx, 46, c("brass", 3))

    # --- 6B. Back Pair of Tall Wrought-Iron Floor Candelabra (Back-Left cx=8, Back-Right cx=55) ---
    draw_iron_candelabrum(8, 2, 25)
    draw_iron_candelabrum(55, 2, 25)

    # --- 6C. Ornate Carved Pale-Marble & Obsidian Sarcophagus Chest (x=13..50, y=24..39) ---
    # Deep velvet shadow around sarcophagus plinth
    cv.hline(13, 51, 39, c("maple", 0))
    cv.vline(50, 26, 39, c("maple", 0))

    # Molded Black-Obsidian & Pale-Marble Plinth Base (x=13..49, y=36..38)
    cv.hline(13, 49, 36, c("white", 5))               # sunlit marble torus molding
    cv.hline(13, 49, 37, c("stone", 4))
    cv.hline(13, 49, 38, c("kuro", 1))                # polished black obsidian base
    cv.pset(13, 36, c("kuro", 0))
    cv.pset(49, 36, c("kuro", 0))

    # Front Sculpted Sarcophagus Chest Facade (x=14..48, y=25..35)
    cv.rect(14, 25, 48, 35, c("coolwhite", 4))
    cv.vline(14, 25, 35, c("kuro", 0))
    cv.vline(48, 25, 35, c("kuro", 0))
    # Polished Black Obsidian Corner & Divider Pilasters (x=15..16, 26, 36, 46..47)
    for ox in (15, 26, 36, 46):
        cv.vline(ox, 25, 35, c("kuro", 2))
        cv.pset(ox, 26, c("steel", 4))                # glossy obsidian highlight!
        cv.pset(ox, 34, c("kuro", 0))
    cv.vline(16, 25, 35, c("kuro", 1))
    cv.vline(47, 25, 35, c("kuro", 0))

    # Three Recessed Gothic Trefoil Arcaded Relief Panels on Chest Front:
    #   Left Bay (x=18..24, y=27..34), Center Bay (x=28..34, y=27..34), Right Bay (x=38..44, y=27..34)
    for bx0 in (18, 28, 38):
        cv.bevel_box(bx0, 27, bx0 + 6, 34, c("slate", 2), c("slate", 1), c("slate", 1), c("white", 5), c("white", 5))
        # Gothic pointed trefoil arch shadow at top of niche
        cv.hline(bx0 + 1, bx0 + 5, 28, c("kuro", 1))
        cv.pset(bx0 + 3, 27, c("kuro", 1))

    # Left Niche Relief: Carved Marble Memento-Mori Skull (x=20..22, y=29..32)
    cv.rect(20, 29, 22, 31, c("coolwhite", 5))
    cv.pset(20, 30, c("kuro", 1))
    cv.pset(22, 30, c("kuro", 1))
    cv.pset(21, 32, c("coolwhite", 4))

    # Center Niche Relief: Gilded Blood Chalice & Ruby Drop (x=30..32, y=29..33)
    cv.hline(30, 32, 29, c("brass", 4))
    cv.pset(31, 29, c("red", 3))                      # blood wine in chalice!
    cv.pset(31, 30, c("brass", 5))
    cv.pset(31, 31, c("brass", 3))
    cv.hline(30, 32, 32, c("brass", 4))

    # Right Niche Relief: Carved Marble Skull / Bat Emblem (x=40..42, y=29..32)
    cv.rect(40, 29, 42, 31, c("coolwhite", 5))
    cv.pset(40, 30, c("kuro", 1))
    cv.pset(42, 30, c("kuro", 1))
    cv.pset(41, 32, c("coolwhite", 4))

    # --- 6D. Open Left Sarcophagus Interior Gap (Crimson Silk Lining!) & Shifted 3/4 Lid ---
    # Because the heavy 3/4 lid is slid 4px right (x=18..51, y=11..24),
    # x=14..18, y=11..24 reveals the sarcophagus lip & plush blood-red silk interior!
    cv.bevel_box(14, 11, 18, 24, c("kuro", 0), c("white", 5), c("coolwhite", 4), c("kuro", 0), c("stone", 3))
    cv.vline(13, 11, 24, c("kuro", 0))
    # Plush Tufted Crimson Silk Coffin Lining peeking out inside x=15..17, y=12..23!
    cv.vline(15, 12, 23, c("red", 2))
    cv.vline(16, 12, 23, c("maple", 1))
    cv.pset(15, 14, c("red", 3))
    cv.pset(15, 19, c("red", 3))
    cv.pset(15, 22, c("red", 4))                      # crimson silk fold spilling slightly over lip!
    cv.pset(14, 23, c("red", 3))
    # Pale vampiric fingers gripping the inner marble rim at y=16..17!
    cv.pset(16, 16, c("white", 6))
    cv.pset(16, 17, c("kinari", 4))
    cv.pset(17, 15, c("red", 4))                      # eerie crimson eye glint in the dark!

    # Heavy 3/4 Sculpted Pale-Marble & Obsidian Sarcophagus Lid (x=18..51, y=10..24 — 13px 3/4 top!)
    cv.hline(18, 50, 10, c("kuro", 0))                # rear lid contour
    cv.vline(18, 11, 24, c("kuro", 0))                # crisp shadow edge where lid overlaps opening
    cv.vline(51, 11, 24, c("kuro", 0))

    # Outer Beveled Pale Carrara Marble Lid Frame (x=19..50, y=11..22)
    cv.bevel_box(19, 11, 50, 22, c("coolwhite", 4), c("white", 6), c("white", 6), c("stone", 3), c("white", 6))
    # Subtle marble veining on lid border
    cv.pset(25, 11, c("coolwhite", 3))
    cv.pset(39, 11, c("coolwhite", 3))
    cv.pset(33, 22, c("coolwhite", 3))

    # Lid Front Vertical Thickness Lip (y=23..24) + Heavy Overhang Shadow on Chest (y=25)
    cv.hline(19, 50, 23, c("coolwhite", 3))
    cv.hline(19, 50, 24, c("stone", 2))
    cv.hline(15, 49, 25, c("kuro", 0))                # deep overhang shadow cast onto chest!

    # Polished Black Obsidian Inlaid Coffin Slab on 3/4 Lid Top (x=21..48, y=12..21)
    cv.bevel_box(21, 12, 48, 21, c("kuro", 1), c("kuro", 0), c("kuro", 0), c("kuro", 2), c("kuro", 2))

    # High-Relief Carved Bat-Winged Vampire Nobleman Effigy & Gilded Blood-Ruby Sword (x=22..47, y=12..21)
    effigy_rows = [
        "....ssSSSSss..............",
        "..ssSSs..sSSss............",
        ".sWWWs.ww.sSSSss..........",
        "sWWWWwW66WwccBrrBBBBBBBBBb",
        "sWWWWwWWWWwccBRRWWWWWWWWWB",
        ".sWWWs.ww.sSSssbsssssssss.",
        "..ssSSs..sSSss............",
        "....ssSSSSss..............",
    ]
    ef_legend = {
        "s": c("slate", 3),                           # carved stone bat-wing shadow
        "S": c("coolwhite", 3),                       # sculpted bat-wing membrane
        "w": c("coolwhite", 4),                       # vampire lord high collar
        "W": c("white", 6),                           # sunlit marble effigy face & sword blade!
        "6": c("kuro", 0),                            # closed sculpted eyes
        "c": c("coolwhite", 5),                       # crossed hands on chest
        "B": c("brass", 4),                           # gilded gothic cross-hilt
        "b": c("brass", 2),
        "r": c("red", 2),
        "R": c("red", 4),                             # faceted blood-ruby heart gem!
    }
    cv.draw_glyph_map(22, 13, effigy_rows, ef_legend)

    # --- 6E. Foreground Pair of Tall Wrought-Iron Floor Candelabra (Front-Left cx=7, Front-Right cx=56) ---
    draw_iron_candelabrum(7, 18, 42)
    draw_iron_candelabrum(56, 18, 42)

    return cv


# =============================================================================
# CLI Entry Point — Generates all 6 Gold Standard G39 Gothic Interiors A PNGs
# =============================================================================
BUILDERS = [
    ("gm-w12-in-wall-wainscot.png", build_wall_wainscot),
    ("gm-w12-in-crime-scene-rug.png", build_crime_scene_rug),
    ("gm-w12-in-detective-clue-board.png", build_detective_clue_board),
    ("gm-w12-in-secret-bookcase.png", build_secret_bookcase),
    ("gm-w12-in-gothic-fireplace.png", build_gothic_fireplace),
    ("gm-w12-in-vampire-sarcophagus.png", build_vampire_sarcophagus),
]


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
    default_out = repo_root / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g39"
    ap = argparse.ArgumentParser(
        description="Generate G39 Gothic-Manor Detective & Vampire Manor Interiors A (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to gothic-manor.json")
    ap.add_argument("--out-dir", type=Path, default=default_out, help="Staging output directory")
    ap.add_argument("--also-x4", action="store_true", help="Also emit *-x4.png previews")
    args = ap.parse_args()
    ramps, allowed_rgb = load_fable_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for filename, builder_fn in BUILDERS:
        canvas = builder_fn(ramps, allowed_rgb)
        out_path = args.out_dir / filename
        canvas.save(out_path, also_x4=args.also_x4)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
