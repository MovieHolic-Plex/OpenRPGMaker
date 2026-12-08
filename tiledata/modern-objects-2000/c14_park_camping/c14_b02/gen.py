#!/usr/bin/env python3
"""1-Pass blank-slate pixel-art generator for Modern Objects 2000 — Batch c14_b02.

 Playground equipment (10 sprites):
  1. mo2k-c14-play-swing-2seat  (4x3 = 64x48, Class C)
  2. mo2k-c14-play-slide-tower  (4x3 = 64x48, Class C)
  3. mo2k-c14-play-seesaw-2p    (3x2 = 48x32, Class C)
  4. mo2k-c14-play-spring-ridr  (2x2 = 32x32, Class C)
  5. mo2k-c14-play-sandbox-toy  (3x2 = 48x32, Class A)
  6. mo2k-c14-play-jungle-gym   (3x3 = 48x48, Class C)
  7. mo2k-c14-play-merry-go-r   (3x2 = 48x32, Class C)
  8. mo2k-c14-play-monkey-bars  (4x3 = 64x48, Class C)
  9. mo2k-c14-play-zipline-st   (2x3 = 32x48, Class C)
 10. mo2k-c14-play-rules-sign   (2x2 = 32x32, Class B)

Strictly locked 100% to fable-city.json (pv=0), binary alpha (av=0), zero #000000.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, cols in data["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in cols]
        for c in ramps[name]:
            allowed.add(c[:3])
    return ramps, allowed


R, ALLOWED = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: float, y0: float, x1: float, y1: float, col: tuple[int, int, int, int]) -> None:
        ix0, iy0, ix1, iy1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(ix1 - ix0)
        dy = -abs(iy1 - iy0)
        sx = 1 if ix0 < ix1 else -1
        sy = 1 if iy0 < iy1 else -1
        err = dx + dy
        while True:
            self.set(ix0, iy0, col)
            if ix0 == ix1 and iy0 == iy1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                ix0 += sx
            if e2 <= dx:
                err += dx
                iy0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int], empty_only: bool = False) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    if empty_only:
                        self.set_if_empty(x, y, col)
                    else:
                        self.set(x, y, col)

    def pipe(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        ramp: list[tuple[int, int, int, int]],
        radius: float = 1.45,
        bright: bool = True,
    ) -> None:
        """Draw a shaded 3/4 cylindrical steel/wood tube from (x0,y0) to (x1,y1)."""
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3), 1)
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        if length < 1e-5:
            self.set(int(round(x0)), int(round(y0)), ramp[min(3, len(ramp) - 1)])
            return
        # Normal pointing toward top-left light (-0.7, -0.7)
        nx, ny = -dy / length, dx / length
        if nx * (-0.707) + ny * (-0.707) < 0:
            nx, ny = -nx, -ny

        c_out = ramp[0]
        c_shd = ramp[1] if bright else ramp[0]
        c_mid = ramp[min(3, len(ramp) - 1)] if bright else ramp[min(2, len(ramp) - 1)]
        c_hi = ramp[min(4, len(ramp) - 1)] if bright else ramp[min(3, len(ramp) - 1)]
        c_spec = ramp[min(5, len(ramp) - 1)] if bright else c_hi

        ir = int(math.ceil(radius + 1))
        pts: dict[tuple[int, int], float] = {}
        signed_d: dict[tuple[int, int], float] = {}
        for i in range(steps + 1):
            t = i / steps
            px = x0 + dx * t
            py = y0 + dy * t
            for oy in range(-ir, ir + 1):
                for ox in range(-ir, ir + 1):
                    qx = int(round(px)) + ox
                    qy = int(round(py)) + oy
                    dist = math.hypot(qx - px, qy - py)
                    if dist <= radius:
                        key = (qx, qy)
                        if key not in pts or dist < pts[key]:
                            pts[key] = dist
                            signed_d[key] = (qx - px) * nx + (qy - py) * ny

        for (qx, qy), dist in pts.items():
            sd = signed_d[(qx, qy)]
            if dist > radius - 0.55:
                col = c_shd if sd > 0.15 else c_out
            else:
                if sd > 0.32:
                    col = c_spec if bright and sd > 0.65 else c_hi
                elif sd >= -0.22:
                    col = c_mid
                else:
                    col = c_shd
            self.set(qx, qy, col)

    def shadow_line(self, x0: float, y0: float, x1: float, y1: float, radius: float = 1.3, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or R["asphalt"][0]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
        ir = int(math.ceil(radius))
        for i in range(steps + 1):
            t = i / steps
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            for oy in range(-ir, ir + 1):
                for ox in range(-ir, ir + 1):
                    if math.hypot(ox, oy) <= radius:
                        self.set_if_empty(int(round(px)) + ox, int(round(py)) + oy, sc)


# ==============================================================================
# 1. mo2k-c14-play-swing-2seat (64x48, Class C)
# ==============================================================================
def gen_swing_2seat() -> Image.Image:
    c = Canvas(64, 48)
    blue = R["blue"]
    yel = R["yellow"]
    red = R["red"]
    stl = R["steel"]
    kuro = R["kuro"]
    shd0, shd1 = R["asphalt"][0], R["asphalt"][1]

    # Ground shadows under A-frames, crossbar projection, and twin swing seats
    c.shadow_line(5, 44, 17, 36, 1.4, shd0)
    c.shadow_line(47, 44, 59, 36, 1.4, shd0)
    c.shadow_line(9, 41, 55, 41, 0.9, shd1)
    c.ellipse_fill(23.5, 42.5, 5.8, 2.1, shd0)
    c.ellipse_fill(40.5, 43.0, 5.8, 2.1, shd0)

    # Back legs of Left & Right A-frames (darker 3/4 receding tubes)
    c.pipe(12, 7, 17, 35, blue, radius=1.45, bright=False)
    c.pipe(52, 7, 58, 35, blue, radius=1.45, bright=False)
    # Rubber anchor boots on back legs
    c.rect(16, 35, 18, 36, kuro[1])
    c.set(16, 35, kuro[3])
    c.rect(57, 35, 59, 36, kuro[1])
    c.set(57, 35, kuro[3])

    # Yellow A-frame mid-braces connecting front & back legs in 3/4 depth
    c.pipe(7, 27, 15, 22, yel, radius=1.25, bright=True)
    c.pipe(48, 27, 55, 22, yel, radius=1.25, bright=True)

    # Front legs of Left & Right A-frames (bright sunlit sky-blue tubes)
    c.pipe(11, 7, 4, 43, blue, radius=1.55, bright=True)
    c.pipe(51, 7, 46, 43, blue, radius=1.55, bright=True)
    # Rubber anchor boots on front legs
    for bx in (3, 45):
        c.rect(bx, 42, bx + 3, 44, kuro[0])
        c.hline(bx + 1, bx + 2, 42, kuro[3])
        c.hline(bx + 1, bx + 2, 43, kuro[2])

    # Overhead yellow steel crossbar (x=10..53, y=5..8)
    c.hline(10, 53, 4, yel[0])
    c.hline(10, 53, 5, yel[5])
    c.hline(10, 53, 6, yel[4])
    c.hline(10, 53, 7, yel[2])
    c.hline(10, 53, 8, yel[0])

    # Sky-blue cast corner collar joints & yellow end-caps
    for jx in (9, 50):
        c.rect(jx, 4, jx + 4, 9, blue[0])
        c.rect(jx + 1, 5, jx + 3, 8, blue[3])
        c.hline(jx + 1, jx + 3, 5, blue[5])
        c.set(jx + 2, 7, yel[4])

    # 4 steel chain hanger shackles on crossbar
    chain_xs = [18, 27, 35, 44]
    for cx in chain_xs:
        c.rect(cx - 1, 5, cx + 1, 9, stl[1])
        c.set(cx, 5, stl[6])
        c.set(cx, 6, stl[4])
        c.set(cx, 8, stl[3])

    # Hanging galvanized link chains + 3/4 molded seats
    # Left swing (gently higher at y=28..32, crimson rubber seat)
    for cx in (18, 27):
        for y in range(10, 29):
            if y % 2 == 0:
                c.set(cx, y, stl[5])
                c.set(cx + 1, y, stl[1])
            else:
                c.set(cx, y, stl[2])
    # Left swing 3/4 seat (3px top surface + 1px front lip + dark underside)
    c.rect(17, 28, 28, 32, red[0])
    c.hline(18, 27, 28, red[3])
    c.hline(18, 27, 29, red[4])
    c.hline(19, 26, 29, red[5])
    c.hline(18, 27, 30, red[3])
    c.hline(18, 27, 31, red[1])
    # Side chain brackets on left seat
    c.vline(18, 27, 29, stl[4])
    c.vline(27, 27, 29, stl[3])

    # Right swing (slightly lower/forward at y=31..35, yellow & dark rubber seat)
    for cx in (35, 44):
        for y in range(10, 32):
            if y % 2 == 0:
                c.set(cx, y, stl[5])
                c.set(cx + 1, y, stl[1])
            else:
                c.set(cx, y, stl[2])
    c.rect(34, 31, 45, 35, kuro[0])
    c.hline(35, 44, 31, yel[3])
    c.hline(35, 44, 32, yel[5])
    c.hline(35, 44, 33, yel[4])
    c.hline(35, 44, 34, kuro[2])
    c.vline(35, 30, 32, stl[4])
    c.vline(44, 30, 32, stl[3])

    return c.img


# ==============================================================================
# 2. mo2k-c14-play-slide-tower (64x48, Class C)
# ==============================================================================
def gen_slide_tower() -> Image.Image:
    c = Canvas(64, 48)
    blue = R["blue"]
    yel = R["yellow"]
    red = R["red"]
    teal = R["teal"]
    cedar = R["cedar"]
    wood = R["wood"]
    glass = R["glass"]
    stl = R["steel"]
    shd0, shd1 = R["asphalt"][0], R["asphalt"][1]

    # Ground shadows under ladder, tower, and curved yellow slide chute
    c.rect(12, 37, 34, 43, shd0)
    c.rect(3, 41, 13, 44, shd0)
    c.shadow_line(33, 39, 59, 45, 2.4, shd0)
    c.ellipse_fill(55, 44.5, 6.5, 2.0, shd0)

    # Back tower posts (x=14..16, x=31..33, y=13..37)
    for px in (14, 31):
        c.rect(px, 13, px + 2, 37, blue[0])
        c.vline(px + 1, 13, 36, blue[2])
        c.vline(px + 2, 13, 36, blue[1])

    # Play crawl/bench bar underneath the tower between back & front posts
    c.hline(15, 31, 32, red[0])
    c.hline(15, 31, 33, red[3])
    c.hline(15, 31, 34, red[1])

    # Back guardrail wall above deck (x=14..32, y=15..21)
    c.hline(14, 32, 15, teal[0])
    c.hline(14, 32, 16, teal[3])
    for gx in range(16, 31, 3):
        c.vline(gx, 16, 21, teal[1])
        c.vline(gx + 1, 16, 21, teal[2])

    # 3/4 Lookout Deck Platform (x=10..33, y=21..27 -> 5px top deck + 2px front beam)
    c.rect(11, 21, 32, 25, cedar[3])
    for py in (21, 23, 25):
        c.hline(11, 32, py, cedar[4])
    c.hline(11, 32, 22, cedar[2])
    c.hline(11, 32, 24, cedar[5])
    # Front steel deck fascia rim
    c.hline(10, 32, 26, blue[4])
    c.hline(10, 32, 27, blue[1])
    c.hline(10, 32, 28, blue[0])

    # Left angled climbing ladder (from ground x=2..8,y=43..44 up to deck x=9..12,y=22..25)
    c.pipe(3, 42, 10, 22, teal, radius=1.2, bright=False)
    # 5 bright yellow non-slip ladder steps (showing 2px 3/4 tread tops)
    for i in range(5):
        t = (i + 0.6) / 5.4
        lx = int(round(3 + 7 * t))
        ly = int(round(41 - 18 * t))
        c.rect(lx, ly, lx + 5, ly + 2, yel[0])
        c.hline(lx + 1, lx + 4, ly, yel[5])
        c.hline(lx + 1, lx + 4, ly + 1, yel[3])
    c.pipe(7, 44, 12, 24, teal, radius=1.25, bright=True)

    # Front tower posts (x=10..12, x=28..30, y=13..43)
    for px in (10, 28):
        c.rect(px, 13, px + 2, 43, blue[0])
        c.vline(px + 1, 13, 42, blue[4])
        c.vline(px + 2, 13, 42, blue[2])
        c.hline(px, px + 2, 42, stl[2])
        c.hline(px, px + 2, 43, stl[0])

    # Front safety lookout barrier panel + bubble window / ship wheel (x=13..27, y=17..25)
    c.rect(13, 17, 27, 25, teal[0])
    c.rect(14, 18, 26, 24, teal[3])
    c.hline(14, 26, 18, teal[5])
    # Porthole lookout dome with yellow ring
    c.ellipse_fill(20, 21, 3.6, 2.8, yel[1])
    c.ellipse_fill(20, 21, 2.8, 2.1, yel[4])
    c.ellipse_fill(20, 21, 1.9, 1.4, glass[2])
    c.set(19, 20, glass[6])
    c.set(20, 20, glass[5])

    # Right Curved Yellow Slide Chute (x=30..60, y=19..44) — smooth S-curve with horizontal run-out!
    # Support leg under slide run-out
    c.rect(52, 39, 54, 44, blue[0])
    c.vline(53, 39, 43, blue[3])

    def slide_center(t: float) -> tuple[float, float]:
        # Smooth cubic Hermite S-curve: flat entry at (31, 22.5), steep mid-slope, flat run-out at (58, 39.5)
        sx = 31.0 + 27.0 * t
        s = t * t * (3.0 - 2.0 * t)
        sy = 22.5 + 17.0 * s
        return sx, sy

    steps = 90
    for i in range(steps + 1):
        t = i / steps
        sx, sy = slide_center(t)
        for dy in range(-3, 5):
            for dx in range(-1, 2):
                px = int(round(sx)) + dx
                py = int(round(sy)) + dy
                if dy == -3 or dy == 4:
                    c.set(px, py, yel[0])
                elif dy == -2:
                    c.set(px, py, yel[5])  # sunlit top rim of far sidewall
                elif dy == -1:
                    c.set(px, py, yel[3])  # inner far sidewall / upper bed
                elif dy == 0:
                    c.set(px, py, yel[4])  # smooth concave slide bed
                elif dy == 1:
                    c.set(px, py, yel[5])  # glossy specular highlight ribbon along chute
                elif dy == 2:
                    c.set(px, py, yel[1])  # inner shadow behind front sidewall
                elif dy == 3:
                    c.set(px, py, yel[4] if t > 0.7 else yel[3])  # rounded front sidewall lip

    # Clean rounded run-out front nose at (58..60, 37..43)
    c.vline(60, 38, 42, yel[0])
    c.vline(59, 38, 42, yel[3])
    c.set(59, 38, yel[5])
    c.set(59, 43, yel[0])

    # Red safety grab bar arch over slide entrance (x=30..34, y=16..24)
    c.pipe(32, 16, 33, 21, red, radius=1.1, bright=False)
    c.pipe(30, 17, 32, 16, red, radius=1.15, bright=True)
    c.pipe(30, 17, 30, 24, red, radius=1.15, bright=True)

    # Cheerful Red 4-Sided Pyramid Canopy Roof (x=7..35, y=2..14)
    apex_x, apex_y = 21, 3
    for y in range(3, 14):
        span = int(round(2 + (y - 3) * 1.25))
        lx = apex_x - span
        rx = apex_x + span
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 3:
                col = red[0]
            else:
                # 3/4 roof facets: sunlit left slope, warm center front slope, shaded right slope
                rel = (x - apex_x) / max(span, 1)
                if rel < -0.35:
                    col = red[5] if y < 10 else red[4]
                elif rel < 0.35:
                    col = red[4] if (x + y) % 5 != 0 else red[3]
                else:
                    col = red[2] if rel < 0.75 else red[1]
            c.set(x, y, col)
    # Crisp yellow & red scalloped roof eave trim (y=13..14)
    c.hline(7, 35, 13, yel[4])
    for x in range(7, 36):
        c.set(x, 14, yel[2] if (x // 2) % 2 == 0 else red[1])
        c.set(x, 15, red[0] if 9 <= x <= 33 else TRANSPARENT)
    c.set(7, 13, yel[0])
    c.set(35, 13, yel[0])

    # Golden finial ball atop canopy roof
    c.rect(20, 1, 22, 3, yel[0])
    c.set(20, 1, yel[5])
    c.set(21, 1, yel[4])
    c.set(21, 2, yel[3])

    return c.img


# ==============================================================================
# 3. mo2k-c14-play-seesaw-2p (48x32, Class C)
# ==============================================================================
def gen_seesaw_2p() -> Image.Image:
    c = Canvas(48, 32)
    red = R["red"]
    yel = R["yellow"]
    blue = R["blue"]
    stl = R["steel"]
    kuro = R["kuro"]
    shd0, shd1 = R["asphalt"][0], R["asphalt"][1]

    # Ground contact shadow band linking left tire bumper, center stand, right tire bumper
    c.shadow_line(7, 26, 41, 27, 1.8, shd0)
    c.ellipse_fill(9.5, 26.5, 4.5, 1.8, shd0)
    c.ellipse_fill(24.0, 26.5, 5.0, 2.2, shd0)
    c.ellipse_fill(38.5, 27.0, 4.8, 1.8, shd0)

    # Half-buried black rubber shock-absorber tires under both ends (arched round tire silhouette)
    for tx, ty_top in ((6, 20), (35, 22)):
        c.hline(tx + 2, tx + 5, ty_top, kuro[0])
        c.hline(tx + 1, tx + 6, ty_top + 1, kuro[4])
        c.set(tx + 1, ty_top + 1, kuro[0])
        c.set(tx + 6, ty_top + 1, kuro[0])
        c.rect(tx, ty_top + 2, tx + 7, 25, kuro[0])
        c.hline(tx + 1, tx + 6, ty_top + 2, kuro[3])
        c.rect(tx + 2, ty_top + 3, tx + 5, 25, shd1)  # hollow inner tire arch
        c.hline(tx, tx + 7, 26, kuro[0])

    # Central tubular pivot stand — Back A-legs (receding in 3/4 depth)
    c.rect(19, 24, 29, 26, stl[0])
    c.hline(20, 28, 24, stl[3])
    c.hline(20, 28, 25, stl[2])
    c.pipe(25, 13, 27, 23, blue, radius=1.2, bright=False)

    # Back uprights of the two rider handgrips
    def plank_y(x: float) -> float:
        return 7.5 + (x - 4.0) * (11.0 / 39.0)

    for hx in (15, 33):
        py = int(round(plank_y(hx)))
        c.vline(hx + 1, py - 4, py, stl[2])
        c.set(hx + 1, py - 5, kuro[1])

    # Tilted 3/4 Seesaw Beam (3px visible 3/4 top plane + 2px front edge + contour)
    for x in range(3, 45):
        yt = int(round(plank_y(x)))
        is_seat = (x <= 12) or (x >= 35)
        rmp = red if is_seat else yel
        if x in (3, 44):
            c.vline(x, yt, yt + 5, rmp[0])
            if x == 3:
                c.vline(x + 1, yt, yt + 4, rmp[4])
            continue
        c.set(x, yt - 1, rmp[0])
        c.set(x, yt, rmp[4] if not is_seat else rmp[3])
        c.set(x, yt + 1, rmp[5])
        c.set(x, yt + 2, rmp[4])
        c.set(x, yt + 3, rmp[2])
        c.set(x, yt + 4, rmp[1])
        c.set(x, yt + 5, rmp[0])

    # Seat divider bands
    for sx in (12, 35):
        yt = int(round(plank_y(sx)))
        c.vline(sx, yt, yt + 4, red[0])

    # Front uprights & curved top grip bars of the two steel handgrips
    for hx in (14, 32):
        py = int(round(plank_y(hx)))
        c.vline(hx - 1, py - 3, py + 2, stl[0])
        c.vline(hx, py - 3, py + 2, stl[5])
        c.line(hx - 1, py - 4, hx + 2, py - 6, kuro[0])
        c.line(hx, py - 4, hx + 2, py - 5, yel[4])
        c.set(hx, py - 5, stl[6])

    # Central pivot front A-legs & silver axle hub clamping front of beam
    c.pipe(22.5, 15, 20, 25, blue, radius=1.25, bright=True)
    c.pipe(23.5, 15, 26, 25, blue, radius=1.25, bright=True)
    c.rect(21, 14, 25, 17, stl[0])
    c.rect(22, 15, 24, 16, stl[5])
    c.set(22, 15, stl[6])

    return c.img


# ==============================================================================
# 4. mo2k-c14-play-spring-ridr (32x32, Class C)
# ==============================================================================
def gen_spring_rider() -> Image.Image:
    c = Canvas(32, 32)
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    blue = R["blue"]
    teal = R["teal"]
    stl = R["steel"]
    crm = R["cream"]
    wht = R["white"]
    ink = R["ink"]
    shd0 = R["asphalt"][0]

    def draw_coil_spring(cx: int, y_top: int, base_ramp: list[tuple[int, int, int, int]]) -> None:
        c.ellipse_fill(cx + 1.0, y_top + 9.0, 4.8, 1.9, shd0)
        c.ellipse_fill(cx, y_top + 8.2, 4.2, 1.7, base_ramp[0])
        c.ellipse_fill(cx, y_top + 7.8, 3.5, 1.2, base_ramp[3])
        c.set(cx - 1, y_top + 7, base_ramp[5])
        c.rect(cx - 2, y_top, cx + 2, y_top + 7, ink[0])
        for coil_y in (y_top + 1, y_top + 3, y_top + 5):
            c.hline(cx - 3, cx + 3, coil_y, stl[1])
            c.hline(cx - 2, cx + 2, coil_y, stl[4])
            c.set(cx - 1, coil_y, stl[6])
            c.set(cx - 3, coil_y + 1, stl[0])
            c.set(cx + 3, coil_y + 1, stl[0])
        c.hline(cx - 3, cx + 3, y_top, blue[1])
        c.hline(cx - 2, cx + 2, y_top - 1, blue[3])

    # --- LEFT RIDER: Bright Yellow Duck (cx=7, x=1..13, clean 3px gap before pony at x=17!) ---
    draw_coil_spring(7, 18, teal)

    # Duck sculpted 3/4 body & scooped saddle back (x=2..13, y=4..17)
    c.ellipse_fill(8.0, 13.5, 5.0, 3.5, yel[0])
    c.ellipse_fill(8.0, 13.2, 4.2, 2.7, yel[3])
    # Cute upturned duck tail feathers (x=11..13, y=9..13)
    c.rect(11, 9, 13, 13, yel[0])
    c.vline(11, 10, 12, yel[4])
    c.vline(12, 9, 11, yel[5])
    # 3/4 top saddle plane & folded wing relief
    c.hline(5, 11, 11, yel[5])
    c.hline(6, 11, 12, yel[4])
    c.hline(6, 10, 14, yel[4])
    c.hline(6, 10, 15, yel[2])
    # Round duck head (x=2..7, y=4..11)
    c.ellipse_fill(4.8, 7.5, 3.3, 3.4, yel[0])
    c.ellipse_fill(4.8, 7.5, 2.4, 2.5, yel[4])
    c.set(4, 5, yel[5])
    c.set(5, 5, yel[5])
    # Bright orange duck bill (x=0..2 -> keep x=1..2, y=7..9)
    c.rect(1, 7, 2, 9, org[1])
    c.hline(1, 2, 7, org[5])
    c.set(1, 8, org[3])
    # Crisp dark eye + white glint
    c.set(4, 7, ink[0])
    c.set(4, 6, wht[6])
    # Sky-blue handlebar & footrest peg
    c.hline(6, 7, 9, blue[5])
    c.set(8, 9, blue[2])
    c.hline(5, 6, 16, blue[4])

    # --- RIGHT RIDER: Cheerful Red Pony (cx=24, x=17..30, spring y=20..28) ---
    draw_coil_spring(24, 20, blue)

    # Pony body (x=19..29, y=12..19)
    c.ellipse_fill(24.2, 15.5, 5.2, 3.4, red[0])
    c.ellipse_fill(24.2, 15.3, 4.3, 2.6, red[3])
    c.hline(21, 27, 13, red[4])
    # Sky-blue 3/4 toddler saddle seat on pony back (3px visible top + lip)
    c.rect(23, 12, 27, 15, blue[1])
    c.hline(23, 27, 12, blue[5])
    c.hline(23, 27, 13, blue[4])
    # Fluffy golden pony tail (x=29..30, y=12..17)
    c.rect(29, 12, 30, 17, yel[0])
    c.vline(29, 12, 16, yel[4])
    c.set(29, 12, yel[5])
    c.set(30, 14, yel[3])
    # Pony neck & head (x=17..23, y=6..14)
    c.rect(19, 8, 23, 14, red[0])
    c.rect(20, 9, 22, 13, red[4])
    # Perky pony ears
    c.set(20, 5, red[0])
    c.set(21, 5, red[0])
    c.set(20, 6, red[5])
    c.set(21, 6, red[3])
    # Golden flowing mane along back of neck
    c.vline(23, 6, 11, yel[4])
    c.vline(24, 7, 11, yel[1])
    c.set(23, 6, yel[5])
    # Snout & white muzzle blaze (starts cleanly at x=17!)
    c.rect(17, 8, 21, 11, red[0])
    c.rect(18, 8, 21, 10, red[4])
    c.set(19, 7, red[5])
    c.vline(17, 9, 10, crm[6])
    c.set(18, 9, wht[6])
    # Eye + yellow handlebar & footrest peg
    c.set(20, 8, ink[0])
    c.hline(21, 23, 11, yel[5])
    c.hline(21, 22, 18, yel[4])

    return c.img


# ==============================================================================
# 5. mo2k-c14-play-sandbox-toy (48x32, Class A)
# ==============================================================================
def gen_sandbox_toy() -> Image.Image:
    c = Canvas(48, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    fwood = R["floorwood"]
    crm = R["cream"]
    straw = R["straw"]
    soil = R["soil"]
    yel = R["yellow"]
    red = R["red"]
    blue = R["blue"]
    teal = R["teal"]
    wht = R["white"]
    stl = R["steel"]
    shd0 = R["asphalt"][0]

    # Strict Class A orthographic rectangular timber sandpit:
    # Outer timber box: x=3..44, top rim plane y=5..22 (18px 3/4 top),
    # 1px bright front edge y=22, 1px eave/joint shadow y=23,
    # front vertical timber wall y=24..28 (5px front face), bottom contour y=29.

    # Bottom-right crisp opaque contact shadow
    c.rect(5, 29, 46, 30, shd0)
    c.rect(45, 7, 46, 30, shd0)

    # Outer dark wood contour of rectangular frame (strictly vertical left/right walls!)
    c.rect(3, 5, 44, 29, wood[0])

    # 3/4 Top Timber Rim (4px wide flat plank border all around: back y=6..8, front y=19..22, sides x=4..6 & 41..43)
    c.rect(4, 6, 43, 22, cedar[4])
    # Subtle wood grain streaks on top rim planks
    for x in range(5, 43):
        c.set(x, 6, cedar[5] if x % 7 != 0 else cedar[3])
        c.set(x, 7, cedar[4])
        c.set(x, 8, cedar[3])
        c.set(x, 19, cedar[3])
        c.set(x, 20, cedar[5])
        c.set(x, 21, cedar[4])
        c.set(x, 22, cedar[6])  # crisp 1px bright front bevel lip!
    for y in range(6, 22):
        c.set(4, y, cedar[5])
        c.set(5, y, cedar[4])
        c.set(6, y, cedar[3])
        c.set(41, y, cedar[3])
        c.set(42, y, cedar[4])
        c.set(43, y, cedar[3])

    # 4 Corner Timber Sitting Seats (7x5 warm oak corner bench pads with silver bolt dots)
    corners = [(4, 6), (37, 6), (4, 18), (37, 18)]
    for cx0, cy0 in corners:
        c.rect(cx0, cy0, cx0 + 6, cy0 + 4, wood[1])
        c.rect(cx0, cy0, cx0 + 6, cy0 + 3, fwood[4])
        c.hline(cx0, cx0 + 6, cy0, fwood[5])
        c.set(cx0 + 1, cy0 + 1, stl[5])
        c.set(cx0 + 5, cy0 + 1, stl[4])

    # Front Vertical Timber Log Face (y=23..28)
    c.hline(4, 43, 23, wood[1])  # 1px overhang shadow under top rim lip
    # Upper log course (y=24..25)
    c.hline(4, 43, 24, cedar[3])
    c.hline(4, 43, 25, cedar[2])
    # Log course seam (y=26)
    c.hline(4, 43, 26, wood[1])
    # Lower log course (y=27..28)
    c.hline(4, 43, 27, cedar[2])
    c.hline(4, 43, 28, cedar[1])
    # Half-lap timber end-grain joints on left (x=4..6) and right (x=41..43) front corners
    for jx in (4, 41):
        c.rect(jx, 24, jx + 2, 25, fwood[3])
        c.rect(jx, 27, jx + 2, 28, fwood[2])
        c.vline(jx + 3, 23, 28, wood[0])
    c.vline(40, 23, 28, wood[0])

    # Sunken Interior Sand Basin (x=7..40, y=9..18)
    c.hline(7, 40, 8, wood[0])  # inner back rim edge
    # Visible 2px North Inner Retaining Timber Wall + 1px sand shadow
    c.hline(7, 40, 9, wood[2])
    c.hline(7, 40, 10, wood[1])
    c.vline(7, 9, 18, wood[1])
    c.vline(40, 9, 18, wood[2])

    # Warm golden playground sand bed (x=8..39, y=11..18)
    c.rect(8, 11, 39, 18, crm[4])
    c.hline(8, 39, 11, crm[2])  # shadow cast by north inner wall
    # Soft sculpted sand dunes (2-5px clusters, zero noisy 1px pepper)
    c.ellipse_fill(18, 15, 7.5, 2.8, crm[5])
    c.ellipse_fill(28, 14, 5.5, 2.2, crm[5])
    c.ellipse_fill(34, 16, 4.5, 2.0, crm[3])
    c.hline(14, 21, 16, crm[6])
    c.hline(25, 29, 15, yel[5])
    c.hline(8, 39, 18, crm[3])

    # --- Prop 1: Tiny Sculpted Sandcastle (x=11..23, y=4..16) ---
    # Castle base mound
    c.rect(11, 12, 23, 16, crm[2])
    c.rect(12, 11, 22, 15, crm[4])
    # Left turret (x=11..14, y=9..15) & Right turret (x=20..23, y=9..15)
    for tx in (11, 20):
        c.rect(tx, 9, tx + 3, 15, straw[2])
        c.rect(tx, 9, tx + 2, 15, crm[4])
        c.vline(tx, 9, 14, crm[6])
        # Crenelations
        c.set(tx, 8, crm[5])
        c.set(tx + 2, 8, crm[3])
    # Central taller sand keep (x=15..19, y=7..15)
    c.rect(15, 7, 19, 15, straw[2])
    c.rect(15, 7, 18, 15, crm[5])
    c.vline(15, 7, 14, crm[6])
    c.set(15, 6, crm[6])
    c.set(17, 6, crm[4])
    c.set(19, 6, straw[3])
    # Tiny dark arched sandcastle doorway
    c.rect(16, 13, 18, 15, soil[1])
    c.set(17, 12, soil[1])
    # Tiny cheerful sky-blue pennant flag atop castle keep (x=17..20, y=3..6)
    c.vline(17, 3, 6, wood[2])
    c.hline(18, 20, 3, blue[4])
    c.hline(18, 19, 4, blue[3])
    c.set(18, 3, blue[5])

    # --- Prop 2: Teal Star Sand Mold (x=8..10, y=15..17) ---
    c.rect(8, 16, 10, 17, teal[2])
    c.hline(8, 10, 15, teal[4])
    c.set(9, 15, teal[5])

    # --- Prop 3: Bright Red Plastic Bucket filled with sand (x=32..38, y=10..17) ---
    c.ellipse_fill(35.5, 16.8, 3.2, 1.2, crm[2])  # shadow on sand
    # Tapered red bucket body
    c.rect(32, 11, 38, 16, red[0])
    c.rect(33, 12, 37, 16, red[3])
    c.vline(33, 12, 16, red[4])
    c.vline(34, 12, 16, red[5])
    c.vline(37, 12, 16, red[1])
    # 3/4 elliptical bucket rim + sand inside
    c.rect(32, 10, 38, 12, red[1])
    c.hline(32, 38, 10, red[4])
    c.hline(33, 37, 11, yel[5])
    c.hline(34, 36, 11, crm[6])
    # White curved plastic bucket handle resting across rim
    c.hline(33, 37, 13, wht[5])
    c.set(32, 12, wht[4])
    c.set(38, 12, wht[3])

    # --- Prop 4: Bright Yellow Toy Shovel resting diagonally (x=24..30, y=13..18) ---
    # Scoop blade dug into sand at (24..26, 16..18)
    c.rect(24, 16, 26, 18, yel[1])
    c.rect(24, 16, 25, 17, yel[5])
    # Shaft & D-handle leaning up-right to (29..30, 13..14)
    c.line(26, 16, 29, 14, yel[4])
    c.rect(29, 13, 30, 14, yel[2])
    c.set(29, 13, yel[5])

    return c.img


# ==============================================================================
# 6. mo2k-c14-play-jungle-gym (48x48, Class C)
# ==============================================================================
def gen_jungle_gym() -> Image.Image:
    c = Canvas(48, 48)
    red = R["red"]
    yel = R["yellow"]
    teal = R["teal"]
    stl = R["steel"]
    kuro = R["kuro"]
    shd0, shd1 = R["asphalt"][0], R["asphalt"][1]

    # True 3D 2V Pentagonal Geodesic Dome projected in 3/4 orthographic view!
    # Center on ground: cx=23.5, cy_ground=31.5, Radius Rx=19.5, Rz=20.0
    # Elevation tilt = 34 deg -> sin=0.56, cos=0.83:
    #   Apex (0,0,Rz) sits at y=15, upper rear arch rises to y=9, front base reaches y=42.5!
    cx, cy_base = 23.5, 31.5
    rx, ry_world, rz = 19.5, 19.5, 20.5
    sin_a, cos_a = 0.56, 0.83

    def proj(theta_deg: float, phi_deg: float) -> tuple[float, float, float]:
        th = math.radians(theta_deg)
        ph = math.radians(phi_deg)
        x3 = rx * math.sin(th) * math.cos(ph)
        y3 = ry_world * math.sin(th) * math.sin(ph)  # +y3 is front (towards viewer)
        z3 = rz * math.cos(th)
        xs = cx + x3
        ys = cy_base + y3 * sin_a - z3 * cos_a
        return xs, ys, y3

    # Build geodesic vertices:
    # 0: Apex (theta=0)
    # 1..5: Upper pentagon ring (theta=34 deg, phi = 90 + k*72)
    # 6..15: Mid-lower 10-gon ring (theta=64 deg, phi = 90 + k*36)
    # 16..25: Ground base 10-gon ring (theta=90 deg, phi = 90 + k*36)
    verts: list[tuple[float, float, float]] = [proj(0, 0)]
    for k in range(5):
        verts.append(proj(34, 90 + k * 72))
    for k in range(10):
        verts.append(proj(64, 90 + k * 36))
    for k in range(10):
        verts.append(proj(90, 90 + k * 36))

    # Build edges with cheerful primary color assignment: (u, v, ramp)
    edges: list[tuple[int, int, list[tuple[int, int, int, int]]]] = []
    # Crown spokes (Apex to Upper 5) -> Yellow & Red alternating
    for k in range(5):
        edges.append((0, 1 + k, yel if k % 2 == 0 else red))
    # Upper pentagon ring -> Teal
    for k in range(5):
        edges.append((1 + k, 1 + ((k + 1) % 5), teal))
    # Upper 5 to Mid 10 triangles -> Red & Yellow
    for k in range(5):
        u = 1 + k
        m_center = 6 + (2 * k) % 10
        m_prev = 6 + (2 * k - 1) % 10
        m_next = 6 + (2 * k + 1) % 10
        edges.append((u, m_center, red))
        edges.append((u, m_prev, yel))
        edges.append((u, m_next, yel))
    # Mid 10 horizontal ring -> Red & Teal alternating
    for k in range(10):
        edges.append((6 + k, 6 + ((k + 1) % 10), teal if k % 2 == 0 else red))
    # Mid 10 to Ground Base 10 verticals & diagonals -> Teal, Yellow, Red
    for k in range(10):
        m = 6 + k
        b = 16 + k
        b_next = 16 + ((k + 1) % 10)
        edges.append((m, b, red if k % 3 == 0 else (yel if k % 3 == 1 else teal)))
        if k % 2 == 0:
            edges.append((m, b_next, teal))
        else:
            edges.append((6 + ((k + 1) % 10), b, yel))

    # Deduplicate edges
    seen_e: set[tuple[int, int]] = set()
    unique_edges: list[tuple[int, int, list[tuple[int, int, int, int]]]] = []
    for u, v, rmp in edges:
        key = (min(u, v), max(u, v))
        if key not in seen_e:
            seen_e.add(key)
            unique_edges.append((u, v, rmp))

    # 1) Ground shadow ring & faint cast lattice shadow on ground plane
    for k in range(10):
        x0, y0, _ = verts[16 + k]
        x1, y1, _ = verts[16 + ((k + 1) % 10)]
        c.shadow_line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, 1.2, shd0)
    # Cross shadow lines on ground from apex/upper dome
    for k in range(5):
        xb, yb, _ = verts[16 + 2 * k]
        c.shadow_line(cx + 2, cy_base + 2, xb + 1, yb + 1, 0.8, shd1)

    # 2) Depth-sort all struts by average y3 (back hemisphere first, front hemisphere last)
    sorted_edges = sorted(unique_edges, key=lambda e: (verts[e[0]][2] + verts[e[1]][2]) * 0.5)

    for u, v, rmp in sorted_edges:
        x0, y0, d0 = verts[u]
        x1, y1, d1 = verts[v]
        avg_d = 0.5 * (d0 + d1)
        if avg_d < -1.5:
            # Rear hemisphere struts: clean 1px shaded line so front 3D lattice & crown pop crystal-clear!
            c.line(x0, y0, x1, y1, rmp[1])
        else:
            c.pipe(x0, y0, x1, y1, rmp, radius=1.22, bright=True)

    # 3) Draw silver steel bolt connector hubs & rubber ground anchor pads (depth-sorted)
    for idx in sorted(range(len(verts)), key=lambda i: verts[i][2]):
        vx, vy, vd = verts[idx]
        ix, iy = int(round(vx)), int(round(vy))
        if idx >= 16:
            # Ground anchor foot pad
            if vd < -2.0:
                c.rect(ix - 1, iy, ix + 1, iy + 1, kuro[1])
            else:
                c.rect(ix - 1, iy, ix + 2, iy + 2, kuro[0])
                c.hline(ix, ix + 1, iy, stl[4])
                c.hline(ix, ix + 1, iy + 1, kuro[2])
        else:
            # Geodesic steel hub disc
            if vd < -2.0:
                c.rect(ix - 1, iy - 1, ix, iy, stl[1])
                c.set(ix - 1, iy - 1, stl[3])
            else:
                c.rect(ix - 1, iy - 1, ix + 1, iy + 1, stl[1])
                c.set(ix, iy, stl[5])
                c.set(ix - 1, iy - 1, stl[6])

    return c.img


# ==============================================================================
# 7. mo2k-c14-play-merry-go-r (48x32, Class C)
# ==============================================================================
def gen_merry_go_round() -> Image.Image:
    c = Canvas(48, 32)
    red = R["red"]
    yel = R["yellow"]
    blue = R["blue"]
    teal = R["teal"]
    stl = R["steel"]
    shd0 = R["asphalt"][0]

    cx, cy = 23.5, 19.0
    rx, ry = 19.5, 8.2

    # Ground contact shadow shifted +1.5, +3.5 below platform
    c.ellipse_fill(cx + 1.5, cy + 4.2, rx + 0.5, ry + 0.5, shd0)

    # Back 2 curved chrome steel grab rails (behind central hub, subtle/clean)
    def draw_grab_arch(ax0: float, ay0: float, ax1: float, ay1: float, lift: float, bright: bool) -> None:
        steps = 28
        prev = (ax0, ay0)
        for i in range(1, steps + 1):
            t = i / steps
            px = ax0 + (ax1 - ax0) * t
            # Smooth arch rising vertically from deck up to hub height
            arch = math.sin(t * math.pi) * lift
            py = ay0 + (ay1 - ay0) * t - arch
            c.pipe(prev[0], prev[1], px, py, stl, radius=1.05 if not bright else 1.15, bright=bright)
            prev = (px, py)

    # Draw 3/4 Rotating Segmented Platform Disc:
    # First: 3px vertical front steel rim skirt (cy to cy+3)
    for dy_skirt in (3, 2, 1):
        for y in range(int(cy - ry - 1), int(cy + ry + 5)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                nx = (x - cx) / rx
                ny = (y - (cy + dy_skirt)) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if dy_skirt == 3:
                        c.set(x, y, stl[0])
                    else:
                        # Shade skirt left-bright to right-dark
                        if nx < -0.35:
                            col = stl[4]
                        elif nx < 0.3:
                            col = stl[3] if dy_skirt == 1 else stl[2]
                        else:
                            col = stl[1]
                        c.set(x, y, col)

    # Top elliptical deck divided into 8 colorful pie wedges!
    wedge_ramps = [red, yel, blue, teal, red, yel, blue, teal]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.87:
                    # Outer steel bumper ring
                    c.set(x, y, stl[5] if (nx + ny) < 0 else (stl[3] if nx < 0.5 else stl[1]))
                else:
                    ang = (math.degrees(math.atan2(ny, nx)) + 360.0) % 360.0
                    seg = int(ang // 45.0) % 8
                    dist_to_seam = min(ang % 45.0, 45.0 - (ang % 45.0))
                    if dist_to_seam < 3.2 and r2 > 0.08:
                        c.set(x, y, stl[1])
                    else:
                        wrmp = wedge_ramps[seg]
                        # Lit slightly brighter toward top-left + subtle diamond tread stipple
                        lit = (-nx * 0.5 - ny * 0.5)
                        if lit > 0.25:
                            col = wrmp[5] if (x + y) % 3 == 0 else wrmp[4]
                        elif lit > -0.25:
                            col = wrmp[4] if (x + y) % 4 == 0 else wrmp[3]
                        else:
                            col = wrmp[2]
                        c.set(x, y, col)

    # Back 2 safety grab loops (back-left & back-right, anchored on deck and meeting center column)
    draw_grab_arch(11, 14, 23, 11, 4.5, bright=False)
    draw_grab_arch(36, 14, 24, 11, 4.5, bright=False)

    # Central steel hub pedestal & column (x=22..25, y=10..20)
    c.ellipse_fill(cx, cy, 3.2, 1.6, stl[1])
    c.rect(22, 10, 25, 19, stl[0])
    c.vline(23, 10, 19, stl[5])
    c.vline(24, 10, 19, stl[3])

    # Front 2 safety grab loops (front-left & front-right, crisp chrome arches)
    draw_grab_arch(9, 22, 22, 11, 5.0, bright=True)
    draw_grab_arch(38, 22, 25, 11, 5.0, bright=True)
    # Anchor flanges where front rails bolt into the deck
    for fx, fy in ((9, 22), (38, 22), (11, 14), (36, 14)):
        c.rect(fx - 1, fy, fx + 1, fy + 1, stl[2])
        c.set(fx, fy, stl[5])

    # Horizontal yellow central spinner hand-wheel atop center column (cx=23.5, cy=9.5)
    c.ellipse_fill(cx, 9.8, 5.4, 2.5, yel[0])
    c.ellipse_fill(cx, 9.5, 4.5, 1.9, yel[4])
    c.ellipse_fill(cx, 9.5, 2.2, 0.9, stl[2])
    c.hline(21, 26, 8, yel[5])
    c.set(23, 9, stl[6])

    return c.img


# ==============================================================================
# 8. mo2k-c14-play-monkey-bars (64x48, Class C)
# ==============================================================================
def gen_monkey_bars() -> Image.Image:
    c = Canvas(64, 48)
    grn = R["green"]
    yel = R["yellow"]
    stl = R["steel"]
    kuro = R["kuro"]
    shd0, shd1 = R["asphalt"][0], R["asphalt"][1]

    # 3/4 depth offset from Back Ladder Frame to Front Ladder Frame: dx = -7, dy = +7
    # Back arch spans x = 14..57, ground feet at y = 36
    # Front arch spans x = 7..50, ground feet at y = 43
    dx34, dy34 = -7, 7

    def back_arch_y(x: float) -> float:
        # Smooth playground arch: y=15 at ends (14 & 57), rising to y=6 across center crown
        u = (x - 35.5) / 21.5  # -1..+1
        return 6.0 + 9.0 * (u * u)

    # 1) Ground shadows linking post bases and subtle overhead ladder shadow
    c.shadow_line(7, 44, 14, 37, 1.5, shd0)
    c.shadow_line(50, 44, 57, 37, 1.5, shd0)
    c.shadow_line(9, 43, 52, 43, 1.0, shd1)
    c.shadow_line(15, 37, 58, 37, 1.0, shd1)
    for rx_b in range(19, 54, 5):
        c.shadow_line(rx_b - 5, 43, rx_b, 37, 0.6, shd1)

    # 2) Back Uprights & Back Arched Overhead Rail (darker shaded park-green tube)
    c.pipe(14, 15, 14, 36, grn, radius=1.45, bright=False)
    c.pipe(57, 15, 57, 36, grn, radius=1.45, bright=False)
    for bx in (13, 56):
        c.rect(bx, 35, bx + 3, 37, kuro[1])
        c.hline(bx + 1, bx + 2, 35, stl[3])

    prev = (14.0, back_arch_y(14.0))
    for x in range(15, 58):
        cur = (float(x), back_arch_y(float(x)))
        c.pipe(prev[0], prev[1], cur[0], cur[1], grn, radius=1.4, bright=False)
        prev = cur

    # 3) Side Climbing Rungs on Left End & Right End (4 bright yellow 3/4 rungs each)
    for ry_b in (19, 24, 29, 33):
        c.pipe(14, ry_b, 14 + dx34, ry_b + dy34, yel, radius=1.15, bright=True)
        c.pipe(57, ry_b, 57 + dx34, ry_b + dy34, yel, radius=1.15, bright=True)

    # 4) Overhead Monkey-Bar Rungs (8 bright yellow 3/4 rungs spanning across the arch!)
    for rx_b in (18, 23, 28, 33, 38, 43, 48, 53):
        yb = back_arch_y(float(rx_b))
        c.pipe(rx_b, yb, rx_b + dx34, yb + dy34, yel, radius=1.15, bright=True)

    # 5) Front Uprights & Front Arched Overhead Rail (bright sunlit green steel tube)
    c.pipe(7, 22, 7, 43, grn, radius=1.55, bright=True)
    c.pipe(50, 22, 50, 43, grn, radius=1.55, bright=True)
    for fx in (5, 48):
        c.rect(fx, 42, fx + 4, 44, kuro[0])
        c.hline(fx + 1, fx + 3, 42, stl[4])
        c.hline(fx + 1, fx + 3, 43, kuro[2])

    prev_f = (7.0, back_arch_y(14.0) + dy34)
    for x_b in range(15, 58):
        cur_f = (float(x_b + dx34), back_arch_y(float(x_b)) + dy34)
        c.pipe(prev_f[0], prev_f[1], cur_f[0], cur_f[1], grn, radius=1.5, bright=True)
        prev_f = cur_f

    # Yellow cast joint collars where arched rails meet uprights
    for jx, jy, br in ((14, 15, False), (57, 15, False), (7, 22, True), (50, 22, True)):
        c.rect(jx - 2, jy - 1, jx + 2, jy + 2, yel[0])
        c.rect(jx - 1, jy, jx + 1, jy + 1, yel[4] if br else yel[2])
        if br:
            c.set(jx - 1, jy, yel[5])

    return c.img


# ==============================================================================
# 9. mo2k-c14-play-zipline-st (32x48, Class C)
# ==============================================================================
def gen_zipline_station() -> Image.Image:
    c = Canvas(32, 48)
    cedar = R["cedar"]
    wood = R["wood"]
    fwood = R["floorwood"]
    teal = R["teal"]
    red = R["red"]
    yel = R["yellow"]
    blue = R["blue"]
    stl = R["steel"]
    straw = R["straw"]
    kuro = R["kuro"]
    shd0 = R["asphalt"][0]

    # Ground shadows under wooden launch deck & hanging red disc seat
    c.rect(3, 39, 20, 44, shd0)
    c.ellipse_fill(23.5, 43.0, 5.2, 2.0, shd0)

    # Back gantry heavy timber post (x=14..17, y=4..37)
    c.rect(14, 4, 17, 37, wood[0])
    c.vline(15, 5, 36, wood[3])
    c.vline(16, 5, 36, wood[2])

    # Back safety handrail on launch deck (x=5..17, y=19..26)
    c.pipe(5, 20, 16, 20, teal, radius=1.1, bright=False)
    c.pipe(5, 20, 5, 27, teal, radius=1.1, bright=False)

    # Elevated Timber Launch Step-Up Deck (x=2..19, y=26..42)
    # Corner support legs
    c.rect(3, 30, 5, 42, wood[0])
    c.vline(4, 30, 41, wood[3])
    c.rect(16, 30, 18, 41, wood[0])
    c.vline(17, 30, 40, wood[2])

    # 5px 3/4 Slatted Cedar Top Deck (x=3..18, y=25..29) + 2px front fascia (y=30..31)
    c.rect(3, 25, 19, 31, wood[0])
    for py in range(25, 30):
        c.hline(4, 18, py, cedar[5] if py % 2 == 1 else cedar[3])
    c.hline(4, 18, 29, cedar[6])  # bright front deck lip
    c.hline(4, 18, 30, fwood[2])
    c.hline(4, 18, 31, wood[1])

    # Two front/left wooden step treads leading up to launch deck (y=34..42)
    # Upper step (x=2..14, y=33..36)
    c.rect(2, 33, 14, 36, wood[0])
    c.hline(3, 13, 33, cedar[4])
    c.hline(3, 13, 34, cedar[5])
    c.hline(3, 13, 35, fwood[2])
    # Lower step (x=1..13, y=38..41)
    c.rect(1, 38, 13, 41, wood[0])
    c.hline(2, 12, 38, cedar[4])
    c.hline(2, 12, 39, cedar[5])
    c.hline(2, 12, 40, fwood[2])

    # Front heavy timber gantry post rising through deck (x=8..11, y=5..43)
    c.rect(8, 5, 11, 43, wood[0])
    c.vline(9, 6, 42, cedar[4])
    c.vline(10, 6, 42, cedar[2])
    c.hline(9, 10, 5, cedar[5])  # post top cap
    # Steel base anchor shoe
    c.rect(8, 41, 11, 43, stl[0])
    c.hline(9, 10, 41, stl[4])
    c.hline(9, 10, 42, stl[2])

    # Front safety launch U-rail (x=11..18, y=21..28)
    c.pipe(11, 22, 17, 22, teal, radius=1.15, bright=True)
    c.pipe(17, 22, 17, 28, teal, radius=1.15, bright=True)

    # Overhead Timber-and-Steel Cantilever Zipline Gantry Arm & Pulley (x=8..30, y=3..10)
    # Warm cedar horizontal top cap timber beam connecting back & front gantry posts (x=8..18, y=4..7)
    c.rect(8, 4, 18, 7, wood[0])
    c.hline(9, 17, 4, cedar[5])
    c.hline(9, 17, 5, cedar[4])
    c.hline(9, 17, 6, fwood[2])
    # Diagonal knee brace (11,13) -> (17,7)
    c.pipe(11, 13, 17, 7, fwood, radius=1.05, bright=True)
    # Compact steel bolt bracket on front post top
    c.rect(9, 5, 11, 7, stl[2])
    c.set(10, 6, stl[6])
    # Galvanized steel cantilever track arm extending right (x=17..29, y=5..7)
    c.rect(17, 5, 29, 7, stl[0])
    c.hline(17, 28, 5, stl[5])
    c.hline(17, 28, 6, stl[3])

    # Taut steel zipline cable extending right (x=14..31, y=8..9)
    c.hline(14, 31, 8, stl[4])
    c.hline(14, 31, 9, stl[1])
    # Yellow coil-spring brake bumper on cable (x=16..19, y=7..9)
    for sx in (16, 18):
        c.vline(sx, 7, 9, yel[4])
        c.set(sx, 7, yel[5])
        c.vline(sx + 1, 7, 9, yel[1])

    # Blue & steel rolling zipline trolley pulley (x=21..25, y=5..10)
    c.rect(21, 5, 25, 10, blue[0])
    c.rect(22, 6, 24, 9, blue[4])
    c.hline(22, 24, 6, blue[5])
    c.set(23, 8, stl[6])

    # Hanging Braided Rope + Yellow Handgrip + Plump Red Disc Seat ("밧줄그네")
    for y in range(10, 32):
        c.set(23, y, straw[4] if y % 2 == 0 else straw[3])
        c.set(24, y, straw[1])
    # Yellow rubber handgrip sleeve (y=17..22)
    c.rect(22, 17, 25, 22, yel[0])
    c.vline(23, 17, 21, yel[5])
    c.vline(24, 17, 21, yel[3])

    # Plump 3/4 Red Molded Disc Pendulum Seat (cx=23.5, cy=33, rx=5.5, ry=3.3)
    c.ellipse_fill(23.5, 34.0, 5.5, 3.2, red[0])
    c.ellipse_fill(23.5, 33.4, 4.8, 2.6, red[2])  # rounded front rim thickness
    c.ellipse_fill(23.5, 32.5, 4.7, 2.4, red[4])  # 3/4 top surface of disc seat!
    c.hline(21, 25, 31, red[5])  # top-left glossy highlight
    c.hline(20, 24, 32, red[5])
    # Center rope grommet socket on disc top
    c.rect(23, 31, 24, 32, kuro[1])
    c.set(23, 30, straw[4])

    return c.img


# ==============================================================================
# 10. mo2k-c14-play-rules-sign (32x32, Class B)
# ==============================================================================
def gen_rules_sign() -> Image.Image:
    c = Canvas(32, 32)
    blue = R["blue"]
    yel = R["yellow"]
    red = R["red"]
    teal = R["teal"]
    grn = R["green"]
    pink = R["pink"]
    crm = R["cream"]
    wht = R["white"]
    navy = R["navy"]
    stl = R["steel"]
    shd0 = R["asphalt"][0]

    # Ground contact shadows for signboard posts (left) and pastel parent bench (right)
    c.rect(2, 27, 13, 28, shd0)
    c.rect(14, 28, 31, 30, shd0)

    # --- LEFT (x=1..12, y=2..28): Class B Playground Safety-Rules Notice Post ---
    # Twin painted sky-blue posts (x=2..3 and x=10..11, y=5..27)
    for px in (2, 10):
        c.rect(px, 5, px + 1, 27, blue[0])
        c.vline(px, 5, 26, blue[4])
        c.vline(px + 1, 5, 26, blue[2])
        c.hline(px, px + 1, 26, stl[3])
        c.hline(px, px + 1, 27, stl[0])

    # Slim playful red-and-yellow arched header cap (y=2..5, strictly Class B 2px slim cap!)
    c.hline(3, 10, 2, red[0])
    c.hline(2, 11, 3, red[4])
    c.hline(3, 10, 3, red[5])
    c.hline(1, 12, 4, yel[4])
    c.set(1, 4, yel[0])
    c.set(12, 4, yel[0])
    c.hline(2, 11, 5, yel[1])

    # Notice board frame & crisp white plaque (x=2..11, y=6..19)
    c.rect(2, 6, 11, 19, blue[1])
    c.rect(3, 6, 10, 18, wht[6])
    c.hline(3, 10, 6, teal[4])
    c.hline(3, 10, 7, teal[3])
    c.set(4, 6, wht[6])
    c.set(6, 6, yel[5])
    c.set(8, 6, wht[6])
    # Miniature readable safety icons + neat rule lines on board
    # Rule 1 (red alert badge + dark text ticks)
    c.rect(4, 9, 5, 10, red[3])
    c.set(4, 9, red[5])
    c.hline(7, 9, 9, navy[2])
    c.hline(7, 8, 10, wht[3])
    # Rule 2 (green safe badge + text ticks)
    c.rect(4, 12, 5, 13, grn[3])
    c.set(4, 12, grn[5])
    c.hline(7, 9, 12, navy[2])
    c.hline(7, 9, 13, wht[3])
    # Rule 3 (blue parent-watch badge + text ticks)
    c.rect(4, 15, 5, 16, blue[3])
    c.set(4, 15, blue[5])
    c.hline(7, 9, 15, navy[2])
    c.hline(7, 8, 16, wht[3])
    # Bottom slim yellow sill bar
    c.hline(3, 10, 18, yel[3])

    # --- RIGHT (x=13..30, y=12..29): Cheerful Pastel Parent Bench (3/4 deep L-profile!) ---
    # Backrest sits slightly recessed (x=15..29, y=12..18), while 3/4 seat projects forward-left (x=14..28, y=19..24)!
    for fx in (16, 22, 28):
        c.vline(fx, 12, 26, teal[0])
        if fx != 22:
            c.vline(fx + 1, 24, 26, teal[2])

    # Slatted Pastel Backrest (x=15..29, y=12..18)
    c.rect(15, 12, 29, 14, pink[0])
    c.hline(16, 28, 12, pink[5])
    c.hline(16, 28, 13, pink[3])
    c.hline(16, 28, 14, pink[1])
    # 1px open gap at y=15 showing teal backrest struts
    c.rect(15, 16, 29, 18, crm[0])
    c.hline(16, 28, 16, crm[5])
    c.hline(16, 28, 17, crm[3])
    c.hline(15, 29, 18, teal[0])  # crisp recessed L-crease shadow between backrest & seat!

    # Deep 3/4 Horizontal Bench Seat Plane projecting forward (x=14..28, y=19..23 = 5px top seat + y=24 front lip)
    c.rect(14, 19, 28, 24, pink[0])
    c.hline(15, 27, 19, crm[4])   # inner seat slat
    c.hline(15, 27, 20, pink[4])  # middle coral-pink seat slat
    c.hline(15, 27, 21, pink[5])
    c.hline(15, 27, 22, crm[6])   # sunlit front cream seat slat
    c.hline(15, 27, 23, crm[5])
    c.hline(14, 28, 24, pink[2])  # 1px front bullnose seat apron
    c.hline(14, 28, 25, teal[0])  # under-seat shadow bar

    # Pastel mint-teal curved side armrests stepping down-forward in 3/4 + front legs (ending at y=29)
    for ax_front, ax_back in ((13, 14), (28, 29)):
        # Back armrest post connecting up to backrest
        c.vline(ax_back, 16, 26, teal[1])
        c.set(ax_back, 16, teal[4])
        # Horizontal 3/4 armrest top bar stepping forward to front leg
        c.hline(ax_front, ax_back, 17, teal[5])
        c.hline(ax_front, ax_back, 18, teal[3])
        # Front armrest post & leg reaching ground at y=29
        c.vline(ax_front, 18, 29, teal[4])
        c.vline(ax_front + 1, 24, 29, teal[1])
        c.set(ax_front, 29, teal[0])
        c.set(ax_front + 1, 29, teal[0])
    # Center front support leg
    c.vline(21, 25, 28, teal[2])
    c.vline(22, 25, 28, teal[0])

    return c.img


GENERATORS = [
    ("mo2k-c14-play-swing-2seat", 4, 3, "C", gen_swing_2seat),
    ("mo2k-c14-play-slide-tower", 4, 3, "C", gen_slide_tower),
    ("mo2k-c14-play-seesaw-2p", 3, 2, "C", gen_seesaw_2p),
    ("mo2k-c14-play-spring-ridr", 2, 2, "C", gen_spring_rider),
    ("mo2k-c14-play-sandbox-toy", 3, 2, "A", gen_sandbox_toy),
    ("mo2k-c14-play-jungle-gym", 3, 3, "C", gen_jungle_gym),
    ("mo2k-c14-play-merry-go-r", 3, 2, "C", gen_merry_go_round),
    ("mo2k-c14-play-monkey-bars", 4, 3, "C", gen_monkey_bars),
    ("mo2k-c14-play-zipline-st", 2, 3, "C", gen_zipline_station),
    ("mo2k-c14-play-rules-sign", 2, 2, "B", gen_rules_sign),
]


def validate_image(name: str, img: Image.Image, exp_w: int, exp_h: int) -> None:
    assert img.size == (exp_w, exp_h), f"{name}: size {img.size} != {(exp_w, exp_h)}"
    px = img.load()
    for y in range(exp_h):
        for x in range(exp_w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 at ({x},{y})"
                assert (r, g, b) in ALLOWED, f"{name}: off-palette {(r,g,b)} at ({x},{y})"


def build_preview_sheet(saved: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 4
    rows = math.ceil(len(saved) / cols)
    cell_w = 300
    cell_h = 260
    pad = 20
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c14_b02 Playground (10 items | 4x Nearest QA Sheet | fable-city.json locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, tw, th, fcls, img) in enumerate(saved):
        col_i = idx % cols
        row_i = idx // cols
        x0 = pad + col_i * cell_w
        y0 = header_h + row_i * cell_h

        # Dual checker card (park grass tone on top-left / neutral slate checker so silhouettes & shadows pop)
        card_w = cell_w - 14
        card_h = cell_h - 14
        draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(46, 50, 64, 255), outline=(84, 88, 106, 255))

        # Checkerboard stage area
        stage_x = x0 + 10
        stage_y = y0 + 34
        stage_w = card_w - 20
        stage_h = card_h - 46
        chk = 8
        for cy_i in range(0, stage_h, chk):
            for cx_i in range(0, stage_w, chk):
                even = ((cx_i // chk) + (cy_i // chk)) % 2 == 0
                bg = (68, 92, 66, 255) if even else (60, 82, 58, 255)
                draw.rectangle(
                    [stage_x + cx_i, stage_y + cy_i, min(stage_x + cx_i + chk - 1, stage_x + stage_w), min(stage_y + cy_i + chk - 1, stage_y + stage_h)],
                    fill=bg,
                )

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        px = stage_x + (stage_w - up.width) // 2
        py = stage_y + (stage_h - up.height) // 2
        # 16px*4 tile grid lines behind sprite
        for gx in range(0, up.width + 1, 16 * scale):
            draw.line([(px + gx, py), (px + gx, py + up.height)], fill=(86, 112, 84, 255))
        for gy in range(0, up.height + 1, 16 * scale):
            draw.line([(px, py + gy), (px + up.width, py + gy)], fill=(86, 112, 84, 255))

        sheet.alpha_composite(up, (px, py))

        label = f"{sid} [{tw}x{th} | {img.width}x{img.height} | Class {fcls}]"
        draw.text((x0 + 8, y0 + 10), label, fill=(240, 236, 224, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    # Verify catalog synchronization
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = {it["id"]: it for it in cat["batches"]["c14_b02"]["items"]}
    assert len(batch_items) == len(GENERATORS) == 10

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, int, int, str, Image.Image]] = []

    for sid, tw, th, fcls, fn in GENERATORS:
        meta = batch_items[sid]
        assert (meta["w"], meta["h"], meta["formClass"]) == (tw, th, fcls), f"Catalog mismatch for {sid}"
        img = fn()
        validate_image(sid, img, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        saved.append((sid, tw, th, fcls, img))
        print(f"Generated {out_path.name} ({img.width}x{img.height}, Class {fcls})")

    build_preview_sheet(saved)
    print(f"Wrote 4x preview sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
