#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c14_b03 (공원 야외 운동기구·산책로·반려견 10종)
1-Pass Pixel Art Generator (object-gen-v2, locked to fable-city.json).

Form-Class 3/4 Orthographic Physical Depth Contract:
- Class A (foot-acupressure, park-chess-table): Deep parallel 3/4 top planes (>=5-12px),
  1px front lip/edge highlight, 1-2px overhang shadow, structured front vertical faces,
  and >=6px elliptical tops on cylindrical granite stools.
- Class C (airwalk, twister, situp, pullup, dogpark-agility, dogpark-waste-st,
  air-duster-trail, trail-signpost): Crisp 3-5px cylindrical steel tube shading,
  front/rear leg & disc Y-depth offsets, 3-5px 3/4 top planes on hoods/ramps/planks,
  material-colored dark contours (zero #000000), and grounded bottom-right shadows.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError("Pure black found in palette")
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)


class Canvas:
    """Exact-palette RGBA pixel canvas with zero anti-aliasing."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def set_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int], *, only_empty: bool = False) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    if only_empty:
                        self.set_if_empty(x, y, c)
                    else:
                        self.set(x, y, c)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x_min = int(math.floor(cx - rx_out - 1))
        x_max = int(math.ceil(cx + rx_out + 1))
        y_min = int(math.floor(cy - ry_out - 1))
        y_max = int(math.ceil(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                ox = (x - cx) / max(0.001, rx_out)
                oy = (y - cy) / max(0.001, ry_out)
                ix = (x - cx) / max(0.001, rx_in)
                iy = (y - cy) / max(0.001, ry_in)
                if ox * ox + oy * oy <= 1.0 and ix * ix + iy * iy > 1.0:
                    self.set(x, y, c)

    def vtube(self, x0: int, y0: int, y1: int, ramp: list[tuple[int, int, int, int]], width: int = 4) -> None:
        """Draw a cylindrical 3/4 vertical steel/wood post with top-left specular lighting."""
        if width == 3:
            cols = [ramp[1], ramp[4], ramp[0]]
        elif width == 4:
            cols = [ramp[1], ramp[4], ramp[2], ramp[0]]
        else:
            cols = [ramp[1], ramp[3], ramp[5], ramp[2], ramp[0]]
        for dx, col in enumerate(cols):
            self.vline(x0 + dx, y0, y1, col)

    def htube(self, x0: int, x1: int, y0: int, ramp: list[tuple[int, int, int, int]], height: int = 3) -> None:
        """Draw a cylindrical horizontal bar with sunlit top & dark underside contour."""
        if height == 2:
            cols = [ramp[4], ramp[1]]
        elif height == 3:
            cols = [ramp[4], ramp[2], ramp[0]]
        else:
            cols = [ramp[1], ramp[5], ramp[3], ramp[0]]
        for dy, col in enumerate(cols):
            self.hline(x0, x1, y0 + dy, col)

    def shadow_disc(self, cx: float, cy: float, rx: float, ry: float) -> None:
        self.ellipse_fill(cx, cy, rx, ry, R["asphalt"][1], only_empty=True)
        self.ellipse_fill(cx - 0.5, cy - 0.3, max(1.0, rx - 1.2), max(1.0, ry - 0.8), R["asphalt"][0], only_empty=False)


# ---------------------------------------------------------------------------
# 1. mo2k-c14-outdoor-airwalk (2x3 = 32x48, Form-Class C)
#    공원 야외운동기구 하늘걷기(워킹)
# ---------------------------------------------------------------------------
def gen_outdoor_airwalk() -> Image.Image:
    cv = Canvas(32, 48)
    bl = R["blue"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]

    # Ground contact shadows (central flange + suspended rear-left & front-right pedals)
    cv.shadow_disc(16.5, 44.0, 7.5, 2.5)
    cv.ellipse_fill(8.5, 43.0, 4.8, 1.8, R["asphalt"][1], only_empty=True)
    cv.ellipse_fill(23.5, 45.5, 5.2, 1.9, R["asphalt"][1], only_empty=True)

    # Central circular steel base flange (3/4 ellipse with bolted rim)
    cv.ellipse_fill(15.5, 43.0, 6.2, 2.6, bl[0])
    cv.ellipse_fill(15.5, 42.3, 5.8, 2.2, bl[2])
    cv.ellipse_fill(15.2, 42.0, 4.8, 1.7, bl[3])
    for bx, by in [(11, 42), (19, 42), (15, 44), (15, 41)]:
        cv.set(bx, by, st[5])

    # Main central cobalt-blue tubular column (5px wide cylinder)
    cv.vtube(13, 8, 42, bl, width=5)
    # Instruction plaque on column front
    cv.rect(14, 21, 17, 25, wh[5])
    cv.hline(14, 17, 21, bl[4])
    cv.set(15, 23, bl[2])
    cv.set(16, 24, R["red"][3])

    # Rear-left pendulum leg J-strut wrapping down outer left side of pedal
    for t in range(25):
        x = int(round(10 - t * 0.24))
        y = 11 + t
        cv.set(x - 1, y, bl[1])
        cv.set(x, y, bl[3])
        cv.set(x + 1, y, bl[0])

    # Rear-left foot pedal platform (y=34..39, higher Y for rear depth!)
    cv.rect(3, 35, 11, 39, kr[0])
    cv.rect(4, 34, 10, 37, kr[3])  # 3/4 pedal top plane
    cv.hline(4, 10, 34, yl[3])     # yellow safety toe guard
    for rx in range(5, 10, 2):
        cv.vline(rx, 35, 36, kr[1])  # non-slip tread ribs
    cv.hline(4, 10, 38, yl[3])       # yellow metal pedal frame front edge
    cv.hline(3, 11, 39, bl[0])
    cv.vline(3, 35, 38, bl[3])       # J-strut cradle arm embracing outer edge

    # Top horizontal pivot yoke & yellow bearing caps
    cv.htube(8, 23, 8, bl, height=4)
    cv.hline(9, 22, 8, bl[4])
    cv.hline(10, 21, 7, bl[3])
    # Central top yellow dome cap (3/4 oval cap)
    cv.ellipse_fill(15.5, 6.5, 3.6, 2.0, yl[1])
    cv.ellipse_fill(15.3, 6.0, 3.0, 1.5, yl[4])
    cv.set(14, 5, yl[5])

    # Left & Right pivot bearing hubs (yellow caps)
    for hx in (8, 23):
        cv.rect(hx - 1, 7, hx + 1, 11, yl[1])
        cv.rect(hx - 1, 8, hx, 10, yl[4])
        cv.set(hx, 8, yl[5])

    # Curved yellow stationary U-handlebar sweeping forward with smooth rounded elbows
    cv.htube(8, 23, 16, yl, height=3)
    for gx, elbow_dx in [(7, 1), (24, -1)]:
        cv.vline(gx - 1, 11, 16, yl[1])
        cv.vline(gx, 11, 16, yl[4])
        cv.vline(gx + 1, 12, 16, yl[0])
        # Smooth rounded bend pixel at bottom corner
        cv.set(gx + elbow_dx, 15, yl[4])
        cv.set(gx, 17, yl[2])
        # Dark rubberized ergonomic handgrips at top (y=9..13)
        cv.rect(gx - 1, 9, gx + 1, 13, kr[1])
        cv.vline(gx, 9, 12, kr[3])
        cv.set(gx, 9, yl[4])

    # Front-right pendulum leg J-strut wrapping down outer right side of front pedal
    for t in range(28):
        x = int(round(21 + t * 0.22))
        y = 11 + t
        cv.set(x - 1, y, bl[1])
        cv.set(x, y, bl[4])
        cv.set(x + 1, y, bl[2])
        cv.set(x + 2, y, bl[0])

    # Front-right foot pedal platform (y=37..43, lower Y = closer to viewer!)
    cv.rect(19, 38, 28, 43, kr[0])
    cv.rect(20, 37, 27, 40, kr[3])  # 4px 3/4 top footbed plane
    cv.hline(20, 27, 37, kr[4])     # rear inner rim highlight
    cv.vline(19, 37, 41, yl[3])     # raised inner safety lip
    cv.vline(28, 37, 41, bl[4])     # outer J-strut cradle wrap
    for rx in range(21, 27, 2):
        cv.vline(rx, 38, 39, kr[1])
    cv.hline(20, 27, 41, yl[4])     # crisp 1px front pedal lip highlight
    cv.hline(19, 28, 42, yl[2])     # front pedal frame face
    cv.hline(20, 27, 43, bl[0])

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c14-outdoor-twister (2x2 = 32x32, Form-Class C)
#    공원 야외 허리돌리기 & 역기 기구 (3인용 회전 원판 허리돌리기)
# ---------------------------------------------------------------------------
def gen_outdoor_twister() -> Image.Image:
    cv = Canvas(32, 32)
    gr = R["green"]
    yl = R["yellow"]
    kr = R["kuro"]
    wh = R["white"]

    # Ground contact shadows under all 3 radial base arms & discs
    cv.shadow_disc(16.5, 23.5, 5.0, 2.2)
    cv.shadow_disc(7.5, 22.8, 5.2, 2.5)
    cv.shadow_disc(25.5, 22.8, 5.2, 2.5)
    cv.shadow_disc(16.5, 28.5, 5.6, 2.6)

    # Radial steel ground support arms radiating from center (16, 22) to 3 discs
    cv.htube(7, 25, 20, gr, height=3)
    cv.vtube(14, 21, 26, gr, width=4)

    def draw_twister_disc(cx: float, cy: float, bright: bool = True) -> None:
        cv.rect(int(cx) - 2, int(cy) + 1, int(cx) + 2, int(cy) + 3, gr[0])
        cv.rect(int(cx) - 1, int(cy) + 1, int(cx) + 1, int(cy) + 3, gr[2])
        # Lower rim thickness (3/4 cylinder rim)
        cv.ellipse_fill(cx, cy + 1.3, 4.8, 2.6, yl[0])
        cv.ellipse_fill(cx, cy + 0.8, 4.8, 2.5, yl[2])
        # Top yellow circular turntable plane (5px tall 3/4 ellipse!)
        cv.ellipse_fill(cx, cy - 0.3, 4.6, 2.4, yl[4 if bright else 3])
        cv.ellipse_fill(cx - 0.4, cy - 0.6, 3.6, 1.7, yl[5 if bright else 4])
        # Twin textured rubber foot-pad impressions on each rotary disc!
        ix = int(round(cx))
        iy = int(round(cy))
        for dx in (-2, 1):
            cv.rect(ix + dx, iy - 1, ix + dx + 1, iy, kr[2])
            cv.set(ix + dx, iy - 1, kr[4])

    # Rear-left and Rear-right rotary discs (higher Y = further back!)
    draw_twister_disc(7.0, 20.0, bright=False)
    draw_twister_disc(25.0, 20.0, bright=False)

    # Central forest-green main column rising from hub (x=14..17, y=4..23)
    cv.ellipse_fill(16.0, 22.5, 3.6, 1.8, gr[0])
    cv.ellipse_fill(16.0, 22.0, 3.0, 1.4, gr[2])
    cv.vtube(14, 5, 22, gr, width=4)

    # Small white/yellow instruction plate on central post
    cv.rect(15, 15, 17, 18, wh[5])
    cv.hline(15, 17, 15, yl[3])
    cv.set(16, 17, gr[2])

    # Front-center rotary disc (lower Y = closer to viewer, overlapping base of post!)
    draw_twister_disc(16.0, 26.5, bright=True)

    # Clean, airy 3/4 circular yellow handgrip ring at waist height (y=7..13)
    cv.ellipse_ring(16.0, 10.0, 7.2, 3.4, 4.9, 1.8, yl[1])
    cv.ellipse_ring(16.0, 9.6, 6.9, 3.1, 5.1, 1.9, yl[4])
    # Neat yellow/green spoke tabs joining ring to central post
    cv.hline(11, 13, 10, yl[3])
    cv.hline(18, 20, 10, yl[3])

    # Re-draw central upper post peak & yellow mushroom finial dome above ring
    cv.vtube(14, 4, 10, gr, width=4)
    cv.ellipse_fill(16.0, 4.5, 3.2, 1.7, yl[1])
    cv.ellipse_fill(15.8, 4.0, 2.6, 1.3, yl[4])
    cv.set(15, 3, yl[5])

    # Front arc of handgrip ring (brightest highlight + dark underside contour)
    for x in range(10, 23):
        dx = (x - 16.0) / 6.8
        if abs(dx) <= 1.0:
            y_front = int(round(9.8 + 2.9 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            cv.set(x, y_front - 1, yl[5])
            cv.set(x, y_front, yl[3])
            cv.set(x, y_front + 1, yl[0])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c14-outdoor-situp (3x2 = 48x32, Form-Class C)
#    공원 야외 윗몸일으키기 & 평행봉
# ---------------------------------------------------------------------------
def gen_outdoor_situp() -> Image.Image:
    cv = Canvas(48, 32)
    gr = R["green"]
    yl = R["yellow"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    kr = R["kuro"]

    # Contact shadows under left sit-up bench and right parallel dip bars
    cv.rect(4, 26, 25, 28, R["asphalt"][1])
    cv.rect(5, 27, 24, 28, R["asphalt"][0])
    cv.rect(29, 25, 45, 28, R["asphalt"][1])
    cv.rect(30, 26, 44, 27, R["asphalt"][0])

    # --- LEFT UNIT (x=3..25): Sloped Ergonomic Curved Sit-Up Bench (윗몸일으키기) ---
    # Rear support legs (higher Y) & Front support legs (lower Y = 3/4 depth offset!)
    cv.vtube(5, 11, 24, gr, width=3)
    cv.vtube(21, 17, 24, gr, width=3)
    cv.vtube(6, 14, 27, gr, width=3)
    cv.vtube(22, 19, 27, gr, width=3)
    for fx, fy in [(5, 24), (21, 24), (6, 27), (22, 27)]:
        cv.hline(fx - 1, fx + 3, fy, st[2])
        cv.hline(fx, fx + 2, fy - 1, st[4])

    # Sloped curved longitudinal 3-slat backboard (x=6..24):
    # Smooth ergonomic lumbar arch + 3 continuous longitudinal slats running left-to-right!
    for dx in range(19):
        x = 6 + dx
        # Gentle lumbar convex curve sloping from y=11 down to y=17
        arch = -1.1 * math.sin(math.pi * dx / 18.0)
        y_top = int(round(11.2 + dx * 0.32 + arch))
        cv.set(x, y_top - 1, gr[1])  # rear steel border
        # 3 longitudinal yellow/warm-amber composite slats (2px per slat + 1px groove between slats = 7px 3/4 plane!)
        cv.set(x, y_top + 0, yl[5])
        cv.set(x, y_top + 1, yl[4])
        cv.set(x, y_top + 2, cd[2])  # longitudinal slat groove 1
        cv.set(x, y_top + 3, yl[5])
        cv.set(x, y_top + 4, yl[3])
        cv.set(x, y_top + 5, cd[2])  # longitudinal slat groove 2
        cv.set(x, y_top + 6, yl[5])  # front slat & crisp 1px front arris highlight
        # Green tubular steel side rail along front edge
        cv.set(x, y_top + 7, gr[3])
        cv.set(x, y_top + 8, gr[0])

    cv.vline(5, 11, 18, gr[2])
    cv.vline(25, 17, 24, gr[1])

    # Twin cushioned ankle/knee hook rollers at high left end (x=3..8, y=7..15)
    cv.vtube(4, 7, 15, yl, width=2)
    for rx, ry in [(3, 7), (5, 10), (4, 12), (6, 15)]:
        cv.rect(rx, ry, rx + 3, ry + 2, kr[1])
        cv.hline(rx, rx + 2, ry, kr[3])
        cv.set(rx + 3, ry + 1, yl[4])

    # --- RIGHT UNIT (x=28..45): Parallel Dip / Chest-Press Bars (평행봉) ---
    # Rear pair of green steel posts (y=7..24, x=29 and x=41)
    cv.vtube(29, 7, 24, gr, width=3)
    cv.vtube(41, 7, 24, gr, width=3)
    for fx in (29, 41):
        cv.hline(fx - 1, fx + 3, 24, st[2])
        cv.hline(fx, fx + 2, 23, st[4])

    # Rear horizontal yellow parallel bar (y=6..8, x=28..43)
    cv.htube(28, 43, 6, yl, height=3)
    cv.rect(33, 6, 38, 8, kr[1])
    cv.hline(33, 38, 6, kr[3])
    cv.vline(28, 6, 8, yl[4])
    cv.vline(43, 6, 8, yl[1])

    # Ground/lower steel tie-bars connecting rear & front posts
    cv.line(30, 22, 32, 25, gr[2])
    cv.line(42, 22, 44, 25, gr[2])

    # Front pair of green steel posts (y=11..27, x=31 and x=43 — clear 3/4 depth offset!)
    cv.vtube(31, 11, 27, gr, width=3)
    cv.vtube(43, 11, 27, gr, width=3)
    for fx in (31, 43):
        cv.hline(fx - 1, fx + 3, 27, st[2])
        cv.hline(fx, fx + 2, 26, st[5])

    # Front horizontal yellow parallel bar (y=10..12, x=30..45 — brighter & closer!)
    cv.htube(30, 45, 10, yl, height=3)
    cv.hline(30, 45, 10, yl[5])
    cv.rect(35, 10, 40, 12, kr[1])
    cv.hline(35, 40, 10, kr[4])
    cv.vline(30, 10, 12, yl[5])
    cv.vline(45, 10, 12, yl[1])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c14-outdoor-pullup (3x3 = 48x48, Form-Class C)
#    공원 철봉·등지압기 세트
# ---------------------------------------------------------------------------
def gen_outdoor_pullup() -> Image.Image:
    cv = Canvas(48, 48)
    bl = R["blue"]
    yl = R["yellow"]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    wh = R["white"]

    # Ground contact shadows along the 3-post line + front footrests
    cv.shadow_disc(7.5, 43.0, 4.5, 2.0)
    cv.shadow_disc(26.5, 44.0, 4.8, 2.1)
    cv.shadow_disc(42.5, 43.0, 4.8, 2.1)
    cv.rect(8, 43, 42, 44, R["asphalt"][1])
    cv.rect(30, 44, 39, 45, R["asphalt"][0])

    # --- Left Bay: High Pull-Up Bar (철봉) with 3/4 neutral-grip handles & gusseted step ---
    cv.htube(7, 25, 6, st, height=3)
    cv.hline(8, 24, 6, st[6])  # gleaming brushed stainless top highlight
    # Twin parallel neutral-grip chin-up handles jutting forward in 3/4 from high bar
    for gx in (13, 18):
        cv.rect(gx, 7, gx + 1, 10, st[2])
        cv.vline(gx, 7, 9, st[5])
        cv.rect(gx, 9, gx + 1, 10, kr[2])  # dark rubber handgrip tips

    # Step-up footrest bar on left post with sturdy diagonal steel gusset brace (y=34..38)
    cv.htube(8, 13, 34, yl, height=2)
    cv.line(9, 36, 12, 35, bl[2])
    cv.set(13, 34, kr[2])

    # --- Right Bay (x=27..41): Wooden-Roller Back & Waist Acupressure Station (등·허리지압기) ---
    cv.htube(27, 41, 13, bl, height=3)
    cv.htube(27, 41, 34, bl, height=3)

    # Curved yellow side grab handles
    for hx in (29, 39):
        cv.vline(hx, 20, 29, yl[4])
        cv.vline(hx + 1, 20, 29, yl[1])
    cv.hline(27, 29, 20, yl[4])
    cv.hline(27, 29, 29, yl[2])
    cv.hline(39, 41, 20, yl[4])
    cv.hline(39, 41, 29, yl[2])

    # Vertical stack of 4 turned wooden acupressure massage rollers (x=30..38, y=16..31)
    for r_idx, ry in enumerate([16, 20, 24, 28]):
        cv.hline(28, 40, ry + 1, st[3])
        for rx in range(30, 39):
            is_groove = rx in (32, 36)
            if is_groove:
                cv.set(rx, ry, wd[2])
                cv.set(rx, ry + 1, wd[1])
                cv.set(rx, ry + 2, wd[0])
            else:
                cv.set(rx, ry, cd[5] if (rx + r_idx) % 2 == 0 else cd[6])
                cv.set(rx, ry + 1, cd[3])
                cv.set(rx, ry + 2, wd[1])

    # Grounded low footrest platform in front of back-massager (y=39..44, with twin steel legs!)
    cv.vline(31, 41, 44, st[2])
    cv.vline(32, 41, 44, st[4])
    cv.vline(37, 41, 44, st[2])
    cv.vline(38, 41, 44, st[4])
    cv.rect(30, 39, 39, 42, kr[0])
    cv.rect(31, 39, 38, 40, kr[3])  # 3/4 rubber step top plane
    cv.hline(31, 38, 39, yl[4])     # yellow rear/top safety trim
    cv.hline(31, 38, 41, yl[3])     # crisp 1px front pedal lip

    # Three sturdy cobalt-blue vertical main columns:
    posts = [
        (5, 4, 42),
        (24, 4, 43),
        (40, 10, 42),
    ]
    for px, py0, py1 in posts:
        cv.ellipse_fill(px + 1.5, py1 + 0.5, 3.8, 1.7, bl[0])
        cv.ellipse_fill(px + 1.5, py1, 3.2, 1.3, st[3])
        cv.set(px, py1, st[5])
        cv.set(px + 3, py1, st[5])
        cv.vtube(px, py0, py1, bl, width=4)
        cv.rect(px - 1, py0, px + 4, py0 + 1, yl[1])
        cv.hline(px, px + 3, py0 - 1, yl[4])
        cv.hline(px, px + 2, py0, yl[5])

    # Yellow collar joints where bars meet posts
    for cx, cy in [(8, 6), (23, 6), (27, 13), (40, 13), (27, 34), (40, 34)]:
        cv.rect(cx, cy - 1, cx + 1, cy + 3, yl[2])
        cv.vline(cx, cy, cy + 2, yl[4])

    # Civic fitness instruction plaque on center post
    cv.rect(25, 19, 27, 23, wh[5])
    cv.hline(25, 27, 19, yl[4])
    cv.set(26, 21, bl[3])

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c14-foot-acupressure (3x2 = 48x32, Form-Class A)
#    공원 지압 보행로 발마사지 돌길
# ---------------------------------------------------------------------------
def gen_foot_acupressure() -> Image.Image:
    cv = Canvas(48, 32)
    cn = R["concrete"]
    st = R["stone"]
    ib = R["ibushi"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    rt = R["rooftile"]
    cd = R["cedar"]
    wd = R["wood"]
    bl = R["blue"]
    md = R["midori"]

    # Bottom-right ground contact shadow for Class A raised granite curb bed
    cv.rect(4, 28, 46, 30, R["asphalt"][1])
    cv.rect(5, 28, 45, 29, R["asphalt"][0])
    cv.vline(46, 15, 29, R["asphalt"][1])

    # --- Rear Wooden Safety Handrail (x=3..44, y=2..14) ---
    for px in (5, 23, 41):
        cv.rect(px, 4, px + 3, 13, wd[0])
        cv.rect(px + 1, 5, px + 2, 12, cd[3])
        cv.vline(px + 1, 5, 12, cd[4])

    cv.rect(3, 3, 44, 8, wd[0])
    cv.rect(4, 3, 43, 4, cd[5])       # 2px sunlit 3/4 top plane of rail
    cv.hline(4, 43, 3, cd[6])         # top-left highlight edge
    cv.hline(4, 43, 5, cd[4])         # 1px crisp front arris edge
    cv.rect(4, 6, 43, 7, wd[3])       # 2px vertical front timber face
    cv.hline(4, 43, 8, wd[0])
    for px in (5, 23, 41):
        cv.rect(px, 2, px + 3, 4, cd[5])
        cv.hline(px, px + 3, 2, cd[6])
        cv.hline(px, px + 3, 4, wd[2])

    # --- Form-Class A Raised Granite Reflexology Bed (x=2..45, y=11..28) ---
    cv.rect(2, 11, 45, 28, cn[0])
    cv.rect(3, 11, 44, 12, cn[5])     # rear curb top plane
    cv.hline(3, 44, 13, cn[2])        # inner recessed mortar drop
    cv.rect(3, 11, 4, 22, cn[5])      # left end curb top
    cv.rect(43, 11, 44, 22, cn[4])    # right end curb top

    # Mortar bed inside walkway (x=5..42, y=13..21)
    cv.rect(5, 13, 42, 21, st[3])
    cv.hline(5, 42, 13, st[1])

    # Divider granite strips separating 3 distinct reflexology acupressure zones
    for dx in (17, 30):
        cv.rect(dx, 13, dx + 1, 21, cn[5])
        cv.vline(dx + 1, 13, 21, cn[3])

    # Zone 1 (x=6..16, y=14..21): Upright Rounded River-Cobble Reflexology Stones
    cobble_coords = [
        (6, 14), (9, 14), (12, 14), (15, 14),
        (7, 16), (10, 16), (13, 16), (15, 17),
        (6, 18), (9, 18), (12, 18),
        (7, 20), (10, 20), (14, 20),
    ]
    for cx, cy in cobble_coords:
        cv.rect(cx, cy, cx + 1, cy + 1, ib[2])
        cv.set(cx, cy, ib[6])
        cv.set(cx + 1, cy, ib[4])
        cv.set(cx + 1, cy + 1, ib[1])

    # Zone 2 (x=19..29, y=14..21): Terracotta Red-Clay Foot-Outline Acupressure Mosaic
    cv.rect(19, 14, 29, 21, st[4])
    foot_domes = [
        (20, 15, rt[4]), (21, 15, rt[5]), (20, 17, rt[3]), (21, 17, rt[4]), (21, 19, rt[5]),
        (26, 14, rt[5]), (27, 14, rt[4]), (26, 16, rt[4]), (27, 16, rt[5]), (26, 18, rt[3]),
        (23, 15, cd[5]), (24, 17, cd[6]), (23, 19, cd[4]), (28, 19, cd[5]), (20, 20, cd[5]),
    ]
    for fx, fy, fcol in foot_domes:
        cv.set(fx, fy, fcol)
        cv.set(fx + 1, fy, rt[2])
        cv.set(fx, fy + 1, st[2])

    # Zone 3 (x=32..42, y=14..21): Organic Swirl / River-Wave Mosaic of Jade, Quartz & Basalt Pebbles
    # (Replaces regular grid with authentic curved S-wave reflexology stone inlay!)
    wave_pebbles = [
        # Upper white quartz wave arc
        (32, 15, cw[5], cw[3]), (34, 14, cw[5], cw[3]), (36, 14, cw[5], cw[2]),
        (38, 15, cw[5], cw[3]), (40, 16, cw[5], cw[3]),
        # Middle jade-green healing stones
        (33, 17, md[6], md[4]), (35, 17, md[5], md[3]), (37, 18, md[6], md[4]),
        (39, 18, md[5], md[3]), (41, 14, md[5], md[3]),
        # Lower dark basalt acupressure nodules
        (32, 19, kr[4], kr[1]), (34, 20, kr[4], kr[1]), (36, 20, kr[5], kr[2]),
        (39, 20, kr[4], kr[1]), (41, 19, cw[5], cw[3]),
    ]
    for px, py, hi, lo in wave_pebbles:
        cv.set(px, py, hi)
        cv.set(px + 1, py, lo)
        cv.set(px, py + 1, st[2])

    # Front Granite Curb Top Coping (y=21..22) + 1px Front Lip Highlight (y=23)
    cv.rect(3, 21, 44, 22, cn[5])
    cv.hline(3, 44, 23, cn[6])
    cv.hline(3, 44, 24, cn[2])
    cv.rect(3, 25, 44, 27, cn[3])
    cv.hline(3, 44, 27, cn[1])
    cv.hline(2, 45, 28, cn[0])
    for jx in (11, 20, 29, 38):
        cv.vline(jx, 21, 22, cn[3])
        cv.vline(jx, 24, 27, cn[1])
        cv.vline(jx + 1, 25, 26, cn[4])

    # Storytelling detail: Neatly parked pair of blue park sandals at bottom-left curb
    for sx in (6, 9):
        cv.rect(sx, 28, sx + 1, 30, kr[0])
        cv.rect(sx, 28, sx + 1, 29, bl[3])
        cv.hline(sx, sx + 1, 29, cw[5])  # white sandal strap
        cv.set(sx, 28, bl[5])

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c14-dogpark-agility (3x2 = 48x32, Form-Class C)
#    반려견 놀이터 어질리티 A프레임·허들
# ---------------------------------------------------------------------------
def gen_dogpark_agility() -> Image.Image:
    cv = Canvas(48, 32)
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    st = R["steel"]
    wd = R["wood"]

    # Ground contact shadows under A-frame legs (open airy middle!) & jump hoop frame
    cv.rect(3, 25, 11, 28, R["asphalt"][1])
    cv.rect(20, 25, 28, 28, R["asphalt"][1])
    cv.rect(9, 26, 22, 27, R["asphalt"][1])
    cv.rect(32, 26, 46, 28, R["asphalt"][1])
    cv.rect(33, 27, 45, 28, R["asphalt"][0])

    # --- LEFT-CENTER (x=2..28): Open-Structure Dog-Park Agility A-Frame Ramp ---
    # Rear support brace legs & steel A-crossbar (open daylight underneath!)
    cv.line(7, 15, 14, 8, wd[2])
    cv.line(23, 15, 16, 8, wd[1])
    cv.hline(9, 21, 19, st[2])        # rear horizontal A-brace bar
    cv.hline(8, 22, 21, st[4])        # front horizontal steel A-tie rod
    cv.hline(8, 22, 22, st[1])

    # 3/4 Sloped A-Frame Deck with 3px Flat Apex Ridge Cap (x=14..16) & Open Underside!
    # Depth of ramp board = 8px front-to-back (dy = 0..7) + 2px front timber stringer face!
    for x in range(3, 28):
        if x < 14:
            dist = 14 - x
        elif x <= 16:
            dist = 0
        else:
            dist = x - 16
        y_top = 5 + int(round(dist * 11.0 / 11.0))

        # Competition agility color zones: yellow contact zones near bottom (dist >= 7), bright blue above!
        is_yellow_zone = dist >= 7
        is_cleat = dist in (3, 6, 9)
        ramp = yl if is_yellow_zone else bl
        shade = 1 if x < 14 else (2 if x <= 16 else 0)

        cv.set(x, y_top - 1, ramp[1])  # rear edge contour
        for dy in range(8):
            if is_cleat and dy in (1, 2, 4, 5, 6):
                # Segmented traction cleat slat with subtle 3/4 break
                col = wh[5] if not is_yellow_zone else wd[4]
            else:
                idx = min(5, max(2, 3 + shade - (1 if dy >= 6 else 0)))
                if dist == 0 and dy in (0, 7):
                    idx = 5  # bright flat apex cap edges
                col = ramp[idx]
            cv.set(x, y_top + dy, col)

        # Front ramp edge highlight + 2px wooden side stringer beam + dark bottom contour
        cv.set(x, y_top + 8, yl[5] if is_yellow_zone else bl[5])
        cv.set(x, y_top + 9, wd[4] if x <= 16 else wd[3])
        cv.set(x, y_top + 10, wd[0])

    # Ground contact rubber end-lips at left & right ramp toes
    cv.vline(2, 17, 25, yl[2])
    cv.vline(28, 17, 25, yl[1])

    # Cute white paw icon painted on sunlit left blue ramp face (x=8..11, y=12..15)
    cv.rect(9, 14, 10, 15, wh[6])
    for px, py in [(8, 13), (10, 12), (11, 13)]:
        cv.set(px, py, wh[5])

    # --- RIGHT (x=31..46): Frontal-3/4 Striped Agility Tire / Hoop Jump ---
    # Stabilizer base feet extending back-to-front in 3/4 perspective
    for px in (33, 44):
        cv.rect(px - 1, 23, px + 1, 27, bl[0])
        cv.vline(px, 23, 26, bl[4])
        # Upright white & blue tubular frame posts (y=6..26)
        cv.vtube(px - 1, 6, 25, wh, width=3)
        cv.rect(px - 1, 5, px + 1, 6, bl[4])  # blue post top caps
        cv.set(px, 5, bl[5])

    # Top horizontal blue frame crossbar (x=32..45, y=6..8) + bottom safety bar (y=24..25)
    cv.htube(33, 44, 6, bl, height=3)
    cv.hline(33, 44, 6, bl[5])
    cv.htube(34, 43, 24, bl, height=2)

    # Diagonal suspension chains holding the striped tire hoop inside frame
    cv.line(34, 9, 36, 11, st[5])
    cv.line(43, 9, 41, 11, st[5])
    cv.line(34, 22, 36, 20, st[3])
    cv.line(43, 22, 41, 20, st[3])

    # Crisp Frontal-3/4 Red & White Striped Tire Jump Hoop (center = 38.5, 16.0)
    # With 1px dark 3/4 inner depth rim so the circular donut tire pops unmistakably!
    cx, cy = 38.5, 16.0
    for y in range(10, 23):
        for x in range(34, 44):
            ox = (x - cx) / 4.6
            oy = (y - cy) / 5.4
            ix = (x - cx) / 2.2
            iy = (y - cy) / 2.6
            d_out = ox * ox + oy * oy
            d_in = ix * ix + iy * iy
            if d_out <= 1.0 and d_in > 1.0:
                ang = math.atan2(y - cy, x - cx)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4))) % 2
                if d_out > 0.82 or d_in < 1.32:
                    col = rd[1] if sector == 0 else wh[2]
                else:
                    light = (x - cx) + (y - cy) < 0.5
                    if sector == 0:
                        col = rd[4] if light else rd[3]
                    else:
                        col = wh[6] if light else wh[4]
                cv.set(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c14-dogpark-waste-st (1x3 = 16x48, Form-Class C)
#    공원 반려견 배변봉투함 & 목줄걸이
# ---------------------------------------------------------------------------
def gen_dogpark_waste_st() -> Image.Image:
    cv = Canvas(16, 48)
    gr = R["green"]
    st = R["steel"]
    wh = R["white"]
    yl = R["yellow"]

    # Ground contact shadow
    cv.shadow_disc(8.5, 44.5, 5.2, 2.0)

    # Central steel mounting post & bolted base plate (y=6..44)
    cv.ellipse_fill(7.5, 44.0, 4.0, 1.6, st[0])
    cv.ellipse_fill(7.5, 43.5, 3.3, 1.2, st[3])
    cv.vtube(6, 5, 43, st, width=4)

    # Top arched park pet-etiquette mini sign header (x=3..12, y=3..8)
    cv.rect(3, 4, 12, 8, gr[0])
    cv.rect(4, 3, 11, 4, gr[4])
    cv.rect(4, 5, 11, 7, gr[2])
    cv.hline(5, 10, 6, yl[4])

    # --- Upper Dispenser Box (x=2..12, y=10..24) ---
    cv.rect(2, 10, 12, 24, gr[0])
    cv.rect(3, 10, 11, 13, gr[4])  # 4px 3/4 top hood plane
    cv.hline(3, 11, 10, gr[5])
    cv.hline(3, 11, 14, yl[4])     # crisp 1px front hood lip
    cv.hline(3, 11, 15, gr[1])
    cv.rect(3, 16, 11, 23, gr[2])
    cv.vline(3, 16, 23, gr[3])

    # Crisp White Dog Paw-Print Icon stamped on dispenser front (x=5..9, y=16..20)
    cv.rect(6, 19, 8, 20, wh[6])
    cv.set(5, 17, wh[6])
    cv.set(7, 16, wh[6])
    cv.set(9, 17, wh[6])

    # Bag pull-slot at bottom with pale yellow waste-bag tip peeking out
    cv.hline(5, 9, 22, gr[0])
    cv.rect(6, 23, 8, 24, yl[5])
    cv.set(7, 25, wh[5])

    # Sturdy Brushed-Steel Leash Hook (목줄걸이) jutting out on right side (x=12..15, y=19..24)
    cv.hline(12, 14, 20, st[5])
    cv.hline(12, 14, 21, st[2])
    cv.vline(14, 20, 23, st[5])
    cv.vline(15, 21, 23, st[1])
    cv.set(13, 23, st[4])

    # --- Lower Disposal Bin mounted on post (x=3..12, y=27..40) ---
    cv.rect(3, 27, 12, 40, gr[0])
    cv.rect(4, 27, 11, 30, st[4])  # 4px 3/4 stainless hinged lid top plane
    cv.hline(4, 11, 27, st[6])
    cv.rect(6, 28, 9, 29, st[2])
    cv.hline(4, 11, 31, st[5])
    cv.hline(4, 11, 32, gr[1])
    cv.rect(4, 33, 11, 39, gr[2])
    cv.vline(4, 33, 39, gr[3])
    cv.vline(11, 33, 39, gr[1])
    cv.rect(5, 34, 10, 35, gr[0])
    cv.hline(6, 9, 34, st[3])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c14-park-chess-table (3x2 = 48x32, Form-Class A)
#    공원 석재 장기·체스 테이블 세트
# ---------------------------------------------------------------------------
def gen_park_chess_table() -> Image.Image:
    cv = Canvas(48, 32)
    cn = R["concrete"]
    st = R["stone"]
    ib = R["ibushi"]
    cr = R["cream"]
    rd = R["red"]
    gr = R["green"]
    bl = R["blue"]

    # Ground contact shadows for central pedestal table & twin granite drum stools
    cv.shadow_disc(8.0, 27.5, 5.4, 2.3)
    cv.shadow_disc(40.5, 27.5, 5.4, 2.3)
    cv.rect(16, 26, 33, 29, R["asphalt"][1])
    cv.rect(18, 27, 31, 28, R["asphalt"][0])

    # Form-Class A cylindrical granite drum stool (ellipse cap = 6px tall!)
    def draw_granite_stool(cx: int, y_top: int) -> None:
        for y in range(y_top + 3, y_top + 13):
            for dx in range(-5, 5):
                x = cx + dx
                if y == y_top + 12 and (dx <= -4 or dx >= 3):
                    continue
                if dx == -5 or dx == 4 or y == y_top + 12:
                    col = cn[0]
                elif dx <= -3:
                    col = cn[4]
                elif dx <= 0:
                    col = cn[3]
                elif dx <= 2:
                    col = cn[2]
                else:
                    col = cn[1]
                if y == y_top + 8 and -4 <= dx <= 3:
                    col = cn[1] if dx < 1 else cn[0]
                cv.set(x, y, col)

        for dy in range(6):
            inset = 2 if dy in (0, 5) else (1 if dy in (1, 4) else 0)
            for dx in range(-5 + inset, 5 - inset):
                x = cx + dx
                y = y_top + dy
                if dy == 0:
                    col = cn[1]
                elif dy == 5:
                    col = cn[6]
                else:
                    col = st[6] if (dx + dy) < 1 else cn[5]
                cv.set(x, y, col)
        cv.set(cx - 2, y_top + 2, cn[4])
        cv.set(cx + 1, y_top + 3, st[4])
        for dx in range(-4, 4):
            cv.set(cx + dx, y_top + 6, cn[1] if dx < 1 else cn[0])

    draw_granite_stool(8, 14)
    draw_granite_stool(40, 14)

    # --- Central Dressed-Granite Park Game Table (x=14..33, y=5..28) ---
    cv.rect(18, 25, 29, 27, cn[0])
    cv.rect(19, 25, 28, 26, cn[3])
    cv.hline(19, 24, 25, cn[4])
    for y in range(20, 25):
        cv.set(20, y, cn[0])
        cv.set(21, y, cn[4])
        cv.set(22, y, cn[3])
        cv.set(23, y, cn[3])
        cv.set(24, y, cn[2])
        cv.set(25, y, cn[2])
        cv.set(26, y, cn[1])
        cv.set(27, y, cn[0])

    # 12px deep 3/4 parallel granite tabletop slab (y=5..16) + 1px front lip + 2px front apron
    cv.rect(14, 6, 33, 19, cn[0])
    cv.hline(15, 32, 5, cn[1])
    cv.rect(15, 6, 32, 16, st[5])
    for gx, gy in [(15, 7), (16, 13), (31, 8), (32, 14), (16, 15), (31, 15)]:
        cv.set(gx, gy, cn[4])
    for gx, gy in [(15, 9), (32, 10), (17, 6), (30, 16)]:
        cv.set(gx, gy, st[6])

    # Inlaid Checkered Chess / Janggi Slate Board (x=18..29, y=7..14 -> crisp 2x2 squares)
    cv.rect(17, 6, 30, 15, cn[3])
    for r in range(4):
        for c in range(6):
            sx = 18 + c * 2
            sy = 7 + r * 2
            sq_col = ib[1] if (r + c) % 2 == 0 else cr[5]
            cv.rect(sx, sy, sx + 1, sy + 1, sq_col)

    # Neat 1px Korean Janggi / Chess tokens positioned cleanly on squares so checker grid stays razor-sharp!
    for px, py, pcol in [
        (18, 7, rd[4]), (22, 9, rd[5]), (26, 7, rd[4]),
        (20, 13, gr[4]), (24, 11, gr[5]), (28, 13, gr[4]),
    ]:
        cv.set(px, py, pcol)
        cv.set(px + 1, py + 1, ib[0])

    # Mini stainless thermos cup resting on right granite rim
    cv.rect(31, 11, 32, 13, R["steel"][5])
    cv.set(31, 10, bl[4])

    cv.hline(15, 32, 17, st[6])      # 1px front tabletop edge highlight
    cv.rect(15, 18, 32, 19, cn[3])   # 2px vertical granite slab thickness
    cv.hline(25, 32, 19, cn[2])
    cv.hline(15, 32, 20, cn[0])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c14-air-duster-trail (2x2 = 32x32, Form-Class C)
#    등산로 입구 흙먼지털이기 에어건
# ---------------------------------------------------------------------------
def gen_air_duster_trail() -> Image.Image:
    cv = Canvas(32, 32)
    gr = R["green"]
    yl = R["yellow"]
    or_ = R["orange"]
    st = R["steel"]
    wh = R["white"]
    rd = R["red"]
    kr = R["kuro"]

    # Ground contact shadow
    cv.rect(4, 27, 29, 30, R["asphalt"][1])
    cv.rect(5, 28, 28, 29, R["asphalt"][0])

    # --- Base Boot-Cleaning Steel Grate Platform (x=4..27, y=22..28) ---
    cv.rect(4, 22, 27, 28, st[0])
    cv.rect(5, 22, 26, 25, st[3])     # 4px 3/4 top mesh deck plane
    for gx in range(6, 26, 2):
        cv.vline(gx, 23, 24, st[1])   # open steel grate slots
    cv.hline(5, 26, 22, st[4])
    cv.hline(5, 26, 26, yl[4])        # crisp 1px yellow safety front step nosing
    cv.hline(5, 26, 27, st[2])

    # Center-front raised boot-rest stirrup bar on grate (x=13..18, y=21..24)
    cv.rect(13, 21, 18, 22, kr[2])
    cv.hline(13, 18, 21, yl[4])
    cv.vline(13, 22, 24, st[4])
    cv.vline(18, 22, 24, st[2])

    # --- Main Forest-Green Trailhead Air-Compressor Kiosk Stand (x=9..22, y=2..23) ---
    cv.rect(9, 3, 22, 22, gr[0])
    cv.rect(10, 2, 21, 5, gr[4])      # 4px 3/4 pitched weatherproof hood top plane
    cv.hline(10, 21, 2, gr[5])
    cv.hline(9, 22, 6, yl[4])         # 1px bright yellow overhang lip
    cv.hline(10, 21, 7, gr[1])

    cv.rect(10, 8, 21, 21, gr[2])
    cv.vline(10, 8, 21, gr[3])
    cv.vline(21, 8, 21, gr[1])

    # Korean trailhead signboard strip ("에어건" white/green graphic banner y=8..10)
    cv.rect(11, 8, 20, 10, wh[6])
    cv.hline(12, 19, 9, gr[3])
    cv.set(12, 9, rd[4])

    # Twin Circular Air-Pressure Gauges & Push Buttons (y=12..17)
    for gx in (12, 17):
        cv.rect(gx, 12, gx + 2, 14, st[1])
        cv.rect(gx, 12, gx + 1, 13, wh[6])
        cv.set(gx + 1, 13, rd[4])
    cv.set(13, 16, gr[5])
    cv.set(15, 16, rd[4])
    cv.rect(17, 16, 19, 17, yl[4])

    # Louvered compressor air-intake vents (y=19..20)
    cv.hline(12, 19, 19, gr[0])
    cv.hline(12, 19, 20, gr[3])

    # --- Side Holsters + Iconic Twin Coiled Orange Polyurethane Air Hoses ---
    cv.rect(6, 10, 8, 12, st[3])
    cv.hline(6, 8, 10, st[5])
    cv.rect(23, 10, 25, 12, st[3])
    cv.hline(23, 25, 10, st[5])

    # Chrome pistol-grip air-gun nozzles racked in holsters
    cv.rect(5, 8, 7, 10, st[5])
    cv.vline(4, 9, 12, st[6])
    cv.set(6, 11, rd[4])
    cv.rect(24, 8, 26, 10, st[5])
    cv.vline(27, 9, 12, st[6])
    cv.set(25, 11, rd[4])

    for side_x in (5, 24):
        for loop_idx, ly in enumerate(range(13, 22, 2)):
            dx = 0 if loop_idx % 2 == 0 else 1
            cv.set(side_x + dx - 1, ly, or_[1])
            cv.set(side_x + dx, ly, yl[4])
            cv.set(side_x + dx + 1, ly, or_[4])
            cv.set(side_x + dx + 2, ly, or_[2])
            cv.hline(side_x - 1, side_x + 2, ly + 1, or_[0])
        if side_x < 15:
            cv.hline(7, 9, 14, or_[3])
        else:
            cv.hline(22, 24, 14, or_[3])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c14-trail-signpost (2x3 = 32x48, Form-Class C)
#     등산로 정상·약수터 목재 이정표
# ---------------------------------------------------------------------------
def gen_trail_signpost() -> Image.Image:
    cv = Canvas(32, 48)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    fg = R["flagstone"]
    fl = R["foliage"]
    yl = R["yellow"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]

    # Ground contact shadow under rock cairn & signpost base
    cv.shadow_disc(17.0, 44.0, 9.5, 2.8)

    # Rear mountain fern/shrub tufts behind rock base (y=36..42)
    for fx, fy, fc in [
        (7, 39, fl[2]), (8, 38, fl[4]), (9, 37, fl[5]), (10, 39, fl[3]),
        (22, 38, fl[3]), (23, 37, fl[5]), (24, 39, fl[2]),
    ]:
        cv.rect(fx, fy, fx + 1, fy + 2, fc)

    # Central Heavy Square Timber Post (x=13..18, y=6..43)
    for y in range(7, 44):
        cv.set(13, y, dw[0])
        cv.set(14, y, cd[4] if y % 7 != 0 else cd[3])
        cv.set(15, y, wd[4])
        cv.set(16, y, wd[3])
        cv.set(17, y, wd[2] if y % 5 != 0 else wd[1])
        cv.set(18, y, dw[0])

    # 3/4 Pyramidal Timber Rain-Cap Roof atop Post (x=11..20, y=3..8 -> 5px deep 3/4 cap)
    cv.rect(11, 5, 20, 8, dw[0])
    cv.rect(12, 4, 19, 6, cd[4])
    cv.hline(13, 18, 3, cd[6])
    cv.rect(13, 4, 16, 5, cd[5])
    cv.hline(12, 19, 7, cd[6])
    cv.hline(12, 19, 8, dw[1])

    # Korean National Trail Location Badge (국가지점번호 yellow/blue plaque y=9..12)
    cv.rect(14, 9, 17, 12, yl[4])
    cv.hline(14, 17, 9, bl[3])
    cv.set(15, 11, dw[1])
    cv.set(16, 11, rd[4])

    def draw_arrow_plank(x0: int, x1: int, y0: int, direction: str, plank_ramp: list, badge_col: tuple, text_cols: list) -> None:
        for y in range(y0, y0 + 7):
            cv.hline(x0, x1, y, dw[0])
        cv.hline(x0 + 1, x1 - 1, y0, cd[6])
        cv.hline(x0 + 1, x1 - 1, y0 + 1, plank_ramp[5])
        cv.rect(x0 + 1, y0 + 2, x1 - 1, y0 + 5, plank_ramp[3])
        cv.hline(x0 + 1, x1 - 1, y0 + 5, plank_ramp[2])

        if direction == "right":
            for step in range(1, 4):
                tx = x1 - 1 + step
                ty0 = y0 + step
                ty1 = y0 + 6 - step
                if ty0 <= ty1:
                    cv.vline(tx, ty0 - 1, ty1 + 1, dw[0])
                    cv.vline(tx, ty0, ty1, plank_ramp[4] if step < 3 else cd[6])
                    cv.set(tx, ty0, cd[6])
        else:
            for step in range(1, 4):
                tx = x0 + 1 - step
                ty0 = y0 + step
                ty1 = y0 + 6 - step
                if ty0 <= ty1:
                    cv.vline(tx, ty0 - 1, ty1 + 1, dw[0])
                    cv.vline(tx, ty0, ty1, plank_ramp[4] if step < 3 else cd[6])
                    cv.set(tx, ty0, cd[6])

        if direction == "right":
            cv.rect(x0 + 2, y0 + 2, x0 + 4, y0 + 4, badge_col)
            cv.set(x0 + 3, y0 + 2, wh[6])
            for idx, tx in enumerate(range(x0 + 6, x1 - 1, 2)):
                c = text_cols[idx % len(text_cols)]
                cv.set(tx, y0 + 3, c)
                if idx < 2:
                    cv.set(tx, y0 + 4, wh[5])
        else:
            cv.rect(x1 - 4, y0 + 2, x1 - 2, y0 + 4, badge_col)
            cv.set(x1 - 3, y0 + 2, wh[6])
            for idx, tx in enumerate(range(x0 + 2, x1 - 5, 2)):
                c = text_cols[idx % len(text_cols)]
                cv.set(tx, y0 + 3, c)
                if idx < 2:
                    cv.set(tx, y0 + 4, wh[5])

        if x0 <= 15 and x1 >= 16:
            cv.set(15, y0 + 3, R["steel"][5])
            cv.set(16, y0 + 3, R["steel"][2])

    draw_arrow_plank(11, 26, 13, "right", wd, rd[4], [wh[6], yl[4], wh[5]])
    draw_arrow_plank(5, 20, 21, "left", cd, bl[4], [wh[6], wh[5], yl[5]])
    draw_arrow_plank(12, 25, 29, "right", wd, gr[3], [yl[5], wh[6], wh[5]])

    # Natural Trailhead Granite Boulder & Stone Cairn Base (x=8..24, y=38..45)
    boulders = [
        (11.5, 42.5, 3.8, 2.4, fg),
        (20.5, 42.5, 3.8, 2.4, st),
        (16.0, 43.2, 4.2, 2.3, st),
        (21.0, 40.2, 2.3, 1.5, fg),
        (21.0, 38.5, 1.6, 1.1, st),
    ]
    for bx, by, rx, ry, br in boulders:
        cv.ellipse_fill(bx, by, rx, ry, br[0])
        cv.ellipse_fill(bx - 0.3, by - 0.3, max(1.0, rx - 0.7), max(0.8, ry - 0.6), br[3])
        cv.ellipse_fill(bx - 0.7, by - 0.7, max(0.8, rx - 1.5), max(0.6, ry - 1.1), br[5])

    return cv.im


SPRITES = [
    ("mo2k-c14-outdoor-airwalk", "하늘걷기(워킹)", "C", 2, 3, gen_outdoor_airwalk),
    ("mo2k-c14-outdoor-twister", "허리돌리기 3인", "C", 2, 2, gen_outdoor_twister),
    ("mo2k-c14-outdoor-situp", "윗몸일으키기·평행봉", "C", 3, 2, gen_outdoor_situp),
    ("mo2k-c14-outdoor-pullup", "철봉·등지압기", "C", 3, 3, gen_outdoor_pullup),
    ("mo2k-c14-foot-acupressure", "지압 보행로 돌길", "A", 3, 2, gen_foot_acupressure),
    ("mo2k-c14-dogpark-agility", "반려견 어질리티", "C", 3, 2, gen_dogpark_agility),
    ("mo2k-c14-dogpark-waste-st", "배변봉투함·목줄걸이", "C", 1, 3, gen_dogpark_waste_st),
    ("mo2k-c14-park-chess-table", "석재 장기·체스 탁자", "A", 3, 2, gen_park_chess_table),
    ("mo2k-c14-air-duster-trail", "등산로 흙먼지털이기", "C", 2, 2, gen_air_duster_trail),
    ("mo2k-c14-trail-signpost", "등산로 목재 이정표", "C", 2, 3, gen_trail_signpost),
]


def assert_strict_qa(name: str, im: Image.Image, expected_w: int, expected_h: int) -> None:
    assert im.size == (expected_w, expected_h), f"{name}: expected {expected_w}x{expected_h}, got {im.size}"
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    opaque = 0
    for r, g, b, a in pixels:
        assert a in (0, 255), f"{name}: non-binary alpha {a}"
        if a == 255:
            opaque += 1
            assert (r, g, b) != (0, 0, 0), f"{name}: pure black pixel detected"
            assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r, g, b)}"
    assert opaque > 0, f"{name}: empty image"


def build_preview_4x(records: list[tuple[str, str, str, int, int, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 248
    header_h = 38
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "Modern Objects 2000 - c14_b03 (Korean Park Fitness, Acupressure Path, Dog Park & Trailhead) [4x Nearest QA]",
        fill=(235, 240, 248, 255),
    )

    for idx, (sid, _ko, fcls, tw, th, im) in enumerate(records):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 44, 58, 255),
            outline=(76, 86, 108, 255),
        )
        short_id = sid.replace("mo2k-c14-", "")
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {short_id}", fill=(240, 244, 252, 255))
        draw.text(
            (x0 + 12, y0 + 25),
            f"Class {fcls} | {tw}x{th} ({im.width}x{im.height}px)",
            fill=(156, 176, 208, 255),
        )

        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = y0 + 44 + ((cell_h - 56) - up.height) // 2

        for gy in range(0, up.height, 8):
            for gx in range(0, up.width, 8):
                chk = (50, 57, 72, 255) if ((gx // 8 + gy // 8) % 2 == 0) else (44, 50, 64, 255)
                draw.rectangle([px + gx, py + gy, px + gx + 7, py + gy + 7], fill=chk)
        for tx in range(0, up.width + 1, 64):
            draw.line([(px + tx, py), (px + tx, py + up.height)], fill=(72, 82, 104, 255))
        for ty in range(0, up.height + 1, 64):
            draw.line([(px, py + ty), (px + up.width, py + ty)], fill=(72, 82, 104, 255))

        sheet.alpha_composite(up, (px, py))

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, int, int, Image.Image]] = []
    for sid, ko, fcls, tw, th, fn in SPRITES:
        im = fn()
        assert_strict_qa(sid, im, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        rendered.append((sid, ko, fcls, tw, th, im))
        print(f"Wrote {out_path.name} ({im.width}x{im.height}, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
