#!/usr/bin/env python3
"""OGv2 Sky Island Airship Dock & Ancient Wind Shrine Batch 3 (Round 12->13 Batch C).

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/sky-island.json with:
- Strict 3/4 top-down perspective (25-45% visible top planes, NW light source, SE opaque AO)
- Material-tinted outlines with ZERO #000000 pure black (pb=0)
- 100% locked palette (pv=0) and strict binary alpha 0 or 255 (av=0)
- 16px tile grid alignment, horizontal seamless continuity on pier railing, and ZERO text/numerals.

Outputs:
  tiledata/sky-island/dock-ogv2/pieces/
    1. si-dock-gangplank-ns.png  (32x48 px = 2x3 tiles)
    2. si-dock-weather-vane.png  (16x32 px = 1x2 tiles)
    3. si-dock-cargo-parcel.png  (32x32 px = 2x2 tiles)
    4. si-dock-pier-railing.png  (32x16 px = 2x1 tiles, horizontally seamless x=0 <-> x=31)
    5. si-ruin-winged-statue.png (32x48 px = 2x3 tiles)
  tiledata/sky-island/dock-ogv2/sheet_b3_4x.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2" / "src"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
OUT_DIR = ROOT / "tiledata" / "sky-island" / "dock-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "sky-island" / "dock-ogv2" / "sheet_b3_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.p(x0, y0, c)
            else:
                r = thick // 2
                self.rect(x0 - r, y0 - r, x0 + (thick - 1 - r), y0 + (thick - 1 - r), c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts: list[tuple[float, float]], c: RGBA) -> None:
        if len(pts) < 3:
            return
        ymin = max(0, int(math.floor(min(y for _, y in pts))))
        ymax = min(self.h - 1, int(math.ceil(max(y for _, y in pts))))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.px[y][x] = c

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px[y][x] = c

    def chamfer_box(self, x0: int, y0: int, x1: int, y1: int, ch: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ==============================================================================
# Shared Sky-Dock Material Helpers (sky-island.json locked)
# ==============================================================================
def draw_rope_coil(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """3/4 braided hemp mooring coil on wooden dock deck."""
    sw = R["straw"]
    dw = R["darkwood"]
    ink = R["ink"]
    cv.ellipse(cx + 1, cy + 1, rx, ry, ink[0])
    cv.ellipse(cx, cy, rx, ry, sw[0])
    cv.ellipse(cx, cy - 0.3, rx * 0.86, ry * 0.84, sw[2])
    cv.ellipse(cx - 0.2, cy - 0.4, rx * 0.70, ry * 0.68, sw[4])
    cv.ellipse(cx, cy - 0.3, rx * 0.48, ry * 0.46, sw[1])
    cv.ellipse(cx - 0.2, cy - 0.4, rx * 0.34, ry * 0.32, sw[5])
    cv.ellipse(cx, cy - 0.3, max(0.9, rx * 0.16), max(0.8, ry * 0.16), dw[0])
    for dx in range(-rx + 2, rx - 1, 2):
        cv.p(cx + dx, cy - 1, sw[5] if dx <= 0 else sw[4])
        if cy + 1 < cv.h:
            cv.p(cx + dx, cy + 1, sw[2] if dx <= 0 else sw[1])


def draw_iron_cleat(cv: Canvas, cx: int, cy: int, lit_left: bool = True) -> None:
    """Crisp 3/4 forged T-horn iron mooring cleat bolted to deck plate."""
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    # Dark base plate & shadow
    cv.rect(cx - 2, cy, cx + 2, cy + 1, kr[0])
    cv.hline(cx - 4, cx + 4, cy - 1, kr[0])
    cv.hline(cx - 4, cx + 4, cy, kr[0])
    # Central pedestal neck
    cv.p(cx - 1, cy, st[3])
    cv.p(cx, cy, st[2])
    cv.p(cx + 1, cy, st[1])
    # Projecting twin T-horns across top (7px span: cx-3..cx+3)
    cv.p(cx - 3, cy - 1, wh[5] if lit_left else st[6])
    cv.p(cx - 2, cy - 1, st[6])
    cv.p(cx - 1, cy - 1, st[5])
    cv.p(cx, cy - 1, st[5])
    cv.p(cx + 1, cy - 1, st[4])
    cv.p(cx + 2, cy - 1, st[4])
    cv.p(cx + 3, cy - 1, st[3])


# ==============================================================================
# 1. si-dock-gangplank-ns.png (32x48 px = 2x3 tiles)
#    Authentic 3/4 North-South vertical airship boarding gangplank staircase:
#    - Connects south wooden sky-dock pier (y=40..47) up to north airship (y=0..8)
#    - Wide weathered oak plank treads ascending northward
#    - Polished brass side handrails & distinct vertical stanchions w/ coiled ropes
#    - Heavy forged iron cleat plates & airship grappling hooks at top & bottom
# ==============================================================================
def build_dock_gangplank_ns() -> Path:
    cv = Canvas(32, 48)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    sl = R["soil"]
    ea = R["earth"]
    cha = R["cha"]
    cd = R["cedar"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    sw = R["straw"]
    tl = R["teal"]
    fl = R["foliage"]

    # 1) SE Ground & Airship Gap Contact Shadow (opaque ink[0])
    cv.chamfer_box(3, 42, 29, 47, 2, ink[0])
    cv.rect(27, 8, 29, 45, ink[0])
    cv.chamfer_box(5, 2, 28, 9, 2, ink[0])

    # 2) North Upper Airship Hook & Iron Cleat Plate (y=0..8, x=6..25)
    cv.chamfer_box(6, 2, 25, 8, 1, kr[0])
    cv.rect(7, 3, 24, 7, st[2])
    cv.hline(7, 24, 3, st[5])
    cv.hline(7, 19, 4, st[4])
    cv.hline(7, 24, 7, st[1])
    for rx in (8, 11, 20, 23):
        cv.p(rx, 4, st[6] if rx < 16 else st[5])
        cv.p(rx, 6, st[1])
    # Twin forged iron grappling hooks curving over north airship gunwale (y=0..3)
    for hx in (9, 22):
        cv.rect(hx - 1, 0, hx + 1, 3, kr[0])
        cv.p(hx, 0, wh[5] if hx < 16 else st[6])
        cv.p(hx - 1, 1, st[5])
        cv.p(hx, 1, st[4])
        cv.p(hx, 2, st[3])
        cv.p(hx, 3, st[2])
    # Crisp forged iron T-horn cleat on north plate (cx=15, cy=6)
    draw_iron_cleat(cv, 15, 6, lit_left=True)

    # 3) Ascending Weathered Oak Plank Treads (6 steps, y=8..38, x=7..24)
    #    Narrowed stringer outer edge to x=6 & x=25 so flared handrails & vertical
    #    brass stanchions show clear architectural side bays!
    cv.rect(6, 8, 25, 39, dw[0])
    steps = [
        (8, 10, 11, 12),   # Step 6 (North upper tread)
        (13, 15, 16, 17),  # Step 5
        (18, 20, 21, 22),  # Step 4
        (23, 25, 26, 27),  # Step 3
        (28, 30, 31, 32),  # Step 2
        (33, 36, 37, 38),  # Step 1 (South entry tread)
    ]

    for idx, (ty0, ty1, ny, ry) in enumerate(steps):
        for y in range(ty0, ty1 + 1):
            for x in range(8, 24):
                if x == 8:
                    col = sl[2] if y > ty0 else dw[2]
                elif y == ty0:
                    col = ea[1] if x < 18 else sl[2]
                else:
                    joint_x = 12 + ((idx * 5) % 8)
                    if x == joint_x:
                        col = ea[1]
                    elif (x + idx * 3) % 6 == 0 and y == ty0 + 1:
                        col = ea[2]
                    elif x < 16:
                        col = cd[5] if y == ty1 else ea[4]
                    elif x < 21:
                        col = ea[4] if y == ty1 else ea[3]
                    else:
                        col = ea[3] if y == ty1 else sl[3]
                if x in (9, 22) and y == ty0 + 1:
                    col = dw[2]
                cv.p(x, y, col)

        # Gleaming Polished Brass Anti-Slip Stair Nosing (y=ny, x=8..23)
        for x in range(8, 24):
            if x == 8:
                col = og[2]
            elif x in (10, 11):
                col = yl[5]
            elif x < 17:
                col = og[5] if x % 2 == 0 else yl[4]
            elif x < 21:
                col = og[4] if x % 2 == 0 else yl[3]
            else:
                col = og[3]
            cv.p(x, ny, col)

        # Dark Recessed Oak Riser Shadow under brass nosing (y=ry, x=8..23)
        for x in range(8, 24):
            cv.p(x, ry, dw[1] if (10 <= x <= 20) else dw[0])

    # 4) South Pier Threshold Iron Cleat Plate & Beveled Ramp Apron (y=39..45, x=5..26)
    cv.chamfer_box(5, 39, 26, 45, 1, kr[0])
    for y in range(40, 44):
        for x in range(6, 26):
            if y == 40:
                col = st[5] if x < 18 else st[4]
            elif y == 43:
                col = st[3] if x < 16 else st[2]
            else:
                col = (st[4] if x < 18 else st[3]) if (x + y) % 4 == 0 else (st[3] if x < 18 else st[2])
            cv.p(x, y, col)
    cv.hline(6, 17, 44, st[4])
    cv.hline(18, 25, 44, st[2])
    for rx in (7, 11, 24):
        cv.p(rx, 41, st[6] if rx < 17 else st[4])
    # Crisp forged iron T-horn cleat on south-right dock plate (cx=20, cy=43)
    draw_iron_cleat(cv, 20, 43, lit_left=True)

    # 5) Timber Stringer Curbs (x=6..7 & x=24..25) + Distinct Vertical Brass Stanchions
    #    In 3/4 view, handrail flares from x=5..26 at North (y=3) out to x=2..29 at South (y=32),
    #    creating a clean side balustrade bay with dark depth, vertical brass stanchions,
    #    and slack braided hemp safety ropes!
    for y in range(8, 40):
        cv.p(6, y, dw[0])
        cv.p(7, y, cha[4] if y % 4 != 0 else sl[3])
        cv.p(24, y, cha[3] if y % 4 != 0 else sl[2])
        cv.p(25, y, dw[0])

    # Dark balustrade interior recess between flared rail and stair stringer
    for y in range(8, 35):
        t = (y - 3) / 29.0
        lx = int(round(5.0 - 3.0 * t))
        rx = int(round(26.0 + 3.0 * t))
        if lx + 2 <= 6:
            cv.hline(lx + 1, 6, y, ink[0])
        if rx - 2 >= 25:
            cv.hline(25, rx - 1, y, ink[0])

    # Braided Hemp Safety Ropes slung in scalloped curves between vertical stanchions
    for seg_y0, seg_y1, lx_a, lx_b, rx_a, rx_b in (
        (6, 14, 5, 4, 26, 27),
        (15, 24, 4, 3, 27, 28),
        (25, 34, 3, 3, 28, 28),
    ):
        for y in range(seg_y0, seg_y1 + 1):
            u = (y - seg_y0) / max(1.0, (seg_y1 - seg_y0))
            sag = 1 if 0.25 <= u <= 0.75 else 0
            lx_r = int(round(lx_a + (lx_b - lx_a) * u)) + sag
            rx_r = int(round(rx_a + (rx_b - rx_a) * u)) - sag
            cv.p(lx_r + 1, y, sw[5] if y % 2 == 0 else sw[3])
            cv.p(rx_r - 1, y, sw[4] if y % 2 == 0 else sw[2])

    # Two Distinct Intermediate Vertical Brass Stanchions per side!
    #   Upper-mid stanchion pair: x=4 & x=27, standing from step stringer (y=19) up to rail (y=11)
    #   Lower-mid stanchion pair: x=3 & x=28, standing from step stringer (y=30) up to rail (y=20)
    for lx_p, rx_p, py0, py1, step_tie_y in (
        (4, 27, 11, 19, 18),
        (3, 28, 20, 30, 29),
    ):
        # Horizontal iron foot bracket tying vertical stanchion into timber stringer
        cv.hline(lx_p, 7, step_tie_y, kr[0])
        cv.hline(lx_p, 6, step_tie_y - 1, st[4])
        cv.hline(24, rx_p, step_tie_y, kr[0])
        cv.hline(25, rx_p, step_tie_y - 1, st[3])

        # Left vertical brass stanchion post
        cv.rect(lx_p - 1, py0, lx_p + 1, py1, og[0])
        for py in range(py0 + 1, py1):
            cv.p(lx_p, py, og[3] if py == (py0 + py1) // 2 else og[5])
        cv.p(lx_p, py0 + 2, yl[5])

        # Right vertical brass stanchion post
        cv.rect(rx_p - 1, py0, rx_p + 1, py1, og[0])
        for py in range(py0 + 1, py1):
            cv.p(rx_p, py, og[2] if py == (py0 + py1) // 2 else og[4])
        cv.p(rx_p, py0 + 2, og[5])

    # North Upper Brass Stanchion Newels (x=4..6 & x=25..27, y=1..9)
    for px0, lit in ((4, True), (25, False)):
        cv.rect(px0, 2, px0 + 2, 9, og[0])
        for py in range(4, 9):
            cv.p(px0 + 1, py, og[5] if lit else og[4])
        cv.p(px0 + 1, 6, og[2])
        cv.rect(px0, 1, px0 + 2, 3, og[0])
        cv.p(px0 + 1, 2, wh[6] if lit else yl[5])
        cv.p(px0 + 1, 3, og[4])

    # Sloped Gleaming Polished Brass Handrails (North y=3 -> South y=32)
    for ry in range(3, 33):
        t = (ry - 3) / 29.0
        lx = int(round(5.0 - 3.0 * t))
        rx = int(round(26.0 + 3.0 * t))
        # Left polished brass top rail
        cv.p(lx - 1, ry, og[0])
        cv.p(lx, ry, yl[5] if ry % 5 == 1 else og[5])
        cv.p(lx + 1, ry, og[3])
        cv.p(lx + 2, ry, og[0])
        # Right polished brass top rail
        cv.p(rx - 2, ry, og[0])
        cv.p(rx - 1, ry, og[5] if ry % 5 == 1 else og[4])
        cv.p(rx, ry, og[2])
        cv.p(rx + 1, ry, og[0])

    # Chunky South Foreground Brass Newel Stanchions (y=30..43)
    # Left foreground stanchion: x=1..4 | Right foreground stanchion: x=27..30
    for px0, lit in ((1, True), (27, False)):
        cv.rect(px0, 32, px0 + 3, 43, og[0])
        for py in range(35, 42):
            if py == 38:
                cv.hline(px0 + 1, px0 + 2, py, og[2])
            else:
                cv.p(px0 + 1, py, og[5] if lit else og[4])
                cv.p(px0 + 2, py, og[3] if lit else og[2])
        # Ornate brass ball finial with glowing cyan sky-dock collar (y=30..34)
        cv.rect(px0, 30, px0 + 3, 34, og[0])
        cv.rect(px0 + 1, 31, px0 + 2, 32, yl[5] if lit else og[5])
        cv.p(px0 + 1, 31, wh[6] if lit else yl[5])
        cv.p(px0 + 1, 33, fl[6] if lit else tl[4])
        cv.p(px0 + 2, 33, tl[3])
        cv.hline(px0 + 1, px0 + 2, 42, yl[4] if lit else og[4])

    # 6) Coiled Hemp Mooring Ropes (North-right stanchion coil + South-left foreground coil)
    draw_rope_coil(cv, 26, 9, 3, 2)
    draw_rope_coil(cv, 6, 43, 4, 3)
    cv.line(6, 40, 4, 37, sw[4])
    cv.p(5, 39, sw[5])

    out = OUT_DIR / "si-dock-gangplank-ns.png"
    cv.save(out)
    return out


# ==============================================================================
# 2. si-dock-weather-vane.png (16x32 px = 1x2 tiles)
#    Ornate sky-route brass wind-compass weather vane on octagonal stone-and-timber post:
#    - Gleaming golden directional arrow & stylized feathered wind-tail
#    - Small cyan aether wind-crystal orb at the pivot
#    - Connected 4-way cross-compass arms (ZERO letters N/E/S/W!)
#    - Octagonal Celeste stone & brass-banded timber dock post
# ==============================================================================
def build_dock_weather_vane() -> Path:
    cv = Canvas(16, 32)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    sn = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    dw = R["darkwood"]
    sl = R["soil"]
    cha = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    fl = R["foliage"]

    # 1) Ground SE Contact Shadow (opaque ink[0], y=27..31)
    cv.chamfer_box(2, 27, 14, 31, 2, ink[0])
    cv.p(15, 29, ink[0])
    cv.p(15, 30, ink[0])

    # 2) Octagonal Celeste Stone Plinth Base (y=21..29, x=2..13)
    cv.chamfer_box(2, 21, 13, 29, 2, sn[0])
    # Top 3/4 octagonal stone bevel (y=22..23)
    cv.hline(4, 11, 22, wh[5])
    cv.p(4, 22, wh[6])
    cv.p(5, 22, wh[6])
    cv.hline(3, 12, 23, cw[4])
    cv.hline(9, 12, 23, sn[5])
    # Three visible vertical octagonal stone facets (y=24..28)
    for y in range(24, 29):
        if y == 28:
            cv.hline(3, 5, y, sn[4])
            cv.hline(6, 9, y, sn[3])
            cv.hline(10, 12, y, sn[1])
        else:
            cv.hline(3, 4, y, cw[4] if y < 27 else sn[5])
            cv.hline(5, 9, y, sn[4] if y < 26 else sn[3])
            cv.hline(10, 12, y, sn[2] if y < 26 else sn[1])
    # Small carved cyan diamond stud on center stone facet (zero letters!)
    cv.p(7, 25, fl[6])
    cv.p(7, 26, tl[3])

    # 3) Brass Socket Collar & Octagonal Timber Dock Post (y=12..22, x=5..10)
    cv.rect(5, 20, 10, 22, og[0])
    cv.hline(6, 9, 21, og[5])
    cv.p(6, 21, yl[5])
    cv.p(9, 21, og[3])

    cv.rect(5, 12, 10, 20, dw[0])
    for y in range(12, 20):
        cv.p(6, y, cha[6])
        cv.p(7, y, cha[5])
        cv.p(8, y, sl[3])
        cv.p(9, y, sl[2])
    # Decorative brass mid-band (y=17..18)
    cv.rect(5, 17, 10, 18, og[0])
    cv.p(6, 17, yl[5])
    cv.p(7, 17, og[5])
    cv.p(8, 17, og[4])
    cv.p(9, 17, og[3])

    # 4) Connected 4-Way Cross-Compass Arms in 3/4 Perspective (y=11..16, x=0..15)
    #    ZERO letters N/E/S/W — wrought-steel & brass diamond spear-tips radiating from hub!
    #    Back NE diagonal arm (hub (8,13) -> tip (12,11))
    cv.line(8, 13, 12, 11, kr[0], thick=2)
    cv.p(9, 12, st[4])
    cv.p(10, 12, st[5])
    cv.p(11, 11, og[5])
    cv.p(12, 11, yl[5])

    #    Main East-West crossbar (y=13..15, x=0..15)
    cv.hline(1, 14, 13, kr[0])
    cv.hline(1, 14, 14, st[4])
    cv.hline(2, 6, 14, st[5])
    cv.hline(9, 13, 14, st[3])
    cv.hline(1, 14, 15, kr[0])
    #    Central brass compass collar hub (x=6..9, y=13..15)
    cv.rect(6, 13, 9, 15, og[0])
    cv.p(6, 14, yl[5])
    cv.p(7, 14, og[5])
    cv.p(8, 14, og[4])
    cv.p(9, 14, og[3])
    #    West brass diamond tip (x=0..2, y=13..15)
    cv.p(0, 14, og[0])
    cv.p(1, 13, wh[6])
    cv.p(1, 14, yl[5])
    cv.p(2, 14, og[5])
    cv.p(1, 15, og[1])
    #    East brass diamond tip (x=13..15, y=13..15)
    cv.p(15, 14, og[0])
    cv.p(14, 13, yl[5])
    cv.p(14, 14, og[5])
    cv.p(13, 14, og[4])
    cv.p(14, 15, og[1])

    #    Front SW diagonal arm (hub (7,14) -> tip (3,16))
    cv.rect(3, 15, 6, 17, kr[0])
    cv.p(6, 15, st[5])
    cv.p(5, 15, st[5])
    cv.p(4, 16, yl[5])
    cv.p(3, 16, og[5])
    cv.p(5, 16, og[3])

    # 5) Glowing Cyan Aether Wind-Crystal Pivot Orb (y=7..12, x=5..10)
    cv.chamfer_box(5, 7, 10, 12, 1, tl[0])
    cv.p(5, 9, og[4])
    cv.p(5, 10, og[2])
    cv.p(10, 9, og[4])
    cv.p(10, 10, og[1])
    cv.rect(6, 8, 9, 11, tl[3])
    cv.rect(6, 8, 8, 10, tl[4])
    cv.p(6, 8, fl[6])
    cv.p(7, 8, wh[6])  # Bright aether orb core glint
    cv.p(8, 8, fl[6])
    cv.p(6, 9, fl[6])
    cv.p(7, 9, tl[5])
    cv.p(8, 9, gl[5])
    cv.p(9, 10, tl[2])
    cv.p(7, 11, gl[4])
    cv.p(8, 11, tl[2])

    # 6) Gleaming Golden Directional Arrow & Stylized Feathered Wind-Tail (y=0..7, x=0..15)
    #    Central brass finial spire (x=7..8, y=0..7)
    cv.rect(7, 1, 8, 7, og[0])
    cv.p(7, 0, og[3])
    cv.p(7, 1, wh[6])
    cv.p(8, 1, yl[4])
    cv.p(7, 2, yl[5])
    cv.p(8, 2, og[4])
    for y in range(3, 7):
        cv.p(7, y, og[5])
        cv.p(8, y, og[3])

    #    Sleek horizontal golden arrow shaft (y=4..5)
    cv.hline(3, 13, 3, og[0])
    cv.hline(3, 13, 4, yl[5])
    cv.hline(4, 12, 5, og[4])
    cv.hline(3, 12, 6, og[0])

    #    Crisp Barbed Golden Arrowhead pointing East (x=10..15, y=2..7)
    for ax, ay in (
        (10, 2), (11, 2), (12, 3), (13, 3), (14, 4), (15, 4), (15, 5),
        (14, 5), (13, 6), (12, 6), (11, 7), (10, 7),
    ):
        cv.p(ax, ay, og[0])
    cv.p(11, 3, wh[6])
    cv.p(12, 4, wh[6])
    cv.p(13, 4, yl[5])
    cv.p(14, 4, yl[5])
    cv.p(11, 4, yl[5])
    cv.p(11, 5, og[5])
    cv.p(12, 5, og[5])
    cv.p(13, 5, og[4])
    cv.p(11, 6, og[4])

    #    Stylized 3-Plume Swept Feathered Wind-Tail (West, x=0..6, y=1..7)
    for tx, ty in (
        (0, 1), (1, 1), (2, 1), (3, 1), (4, 2), (5, 2), (6, 3),
        (0, 2), (1, 3), (0, 4), (1, 5), (0, 6), (1, 7), (2, 7), (3, 7), (4, 6), (5, 6),
    ):
        cv.p(tx, ty, og[0])
    # Top swept golden feather plume
    cv.p(1, 2, wh[6])
    cv.p(2, 2, yl[5])
    cv.p(3, 2, yl[5])
    cv.p(4, 3, og[5])
    cv.p(5, 3, og[4])
    # Feather separation notch
    cv.p(2, 3, og[2])
    cv.p(3, 3, og[2])
    # Middle golden feather plume
    cv.p(1, 4, wh[6])
    cv.p(2, 4, yl[5])
    cv.p(3, 4, og[5])
    cv.p(4, 4, og[4])
    cv.p(5, 4, og[3])
    # Lower swept tail plume
    cv.p(2, 5, og[2])
    cv.p(1, 6, yl[5])
    cv.p(2, 6, og[5])
    cv.p(3, 6, og[4])
    cv.p(4, 5, og[3])

    out = OUT_DIR / "si-dock-weather-vane.png"
    cv.save(out)
    return out


# ==============================================================================
# 3. si-dock-cargo-parcel.png (32x32 px = 2x2 tiles)
#    Sky-dock freight crates & blue-rope-bound express parcel:
#    - Strapped weathered oak shipping crate (back-left, 3/4 planked lid + braced front)
#    - Vibrant royal-blue canvas express parcel bound in hemp cord with brass luggage tag
#    - Coiled hemp tether & brass mooring snap-ring beside it
# ==============================================================================
def build_dock_cargo_parcel() -> Path:
    cv = Canvas(32, 32)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    sl = R["soil"]
    ea = R["earth"]
    cha = R["cha"]
    cd = R["cedar"]
    bl = R["blue"]
    nv = R["navy"]
    sw = R["straw"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    tl = R["teal"]
    fl = R["foliage"]

    # 1) Ground Contact AO Shadow (opaque ink[0], SE biased)
    cv.chamfer_box(2, 22, 21, 28, 2, ink[0])
    cv.chamfer_box(12, 24, 31, 30, 2, ink[0])
    cv.chamfer_box(2, 25, 14, 31, 2, ink[0])

    # 2) Large Strapped Oak Sky-Freight Shipping Crate (x=2..20, y=2..25)
    cv.rect(2, 2, 20, 25, dw[0])

    # 3/4 Top Planked Lid (x=3..19, y=3..9)
    for y in range(3, 10):
        for x in range(3, 20):
            if y == 3:
                col = cd[5] if x < 15 else ea[5]
            elif y == 9:
                col = cha[6] if x < 14 else ea[4]
            elif y in (5, 7):
                col = sl[2] if (x not in (3, 19)) else ea[3]  # Crisp horizontal lid plank seams
            else:
                if x in (3, 19):
                    col = ea[4] if x == 3 else ea[3]
                else:
                    col = ea[5] if (x + y) % 5 != 0 else ea[4]
            cv.p(x, y, col)

    # Crate Front Vertical Wall (x=3..19, y=10..24)
    cv.hline(3, 19, 10, dw[0])  # Crisp lid overhang shadow
    for y in range(11, 25):
        for x in range(3, 20):
            if x in (3, 4, 18, 19) or y in (11, 23, 24):
                if x == 3 or y == 11:
                    col = cha[5] if x < 14 else ea[3]
                elif x == 19 or y == 24:
                    col = sl[1]
                else:
                    col = ea[3] if x < 15 else sl[2]
            else:
                if y in (12, 15, 19):
                    col = dw[2]
                elif x == 5:
                    col = sl[1]
                else:
                    col = sl[3] if y < 19 else sl[2]
            cv.p(x, y, col)

    # Diagonal wooden brace across front panel ((5, 22) -> (17, 12))
    for step in range(13):
        bx = 5 + step
        by = 22 - int(round(step * 10 / 12.0))
        cv.p(bx, by, cha[6] if step < 8 else cha[5])
        if by + 1 <= 22:
            cv.p(bx, by + 1, sl[2])

    # Forged Iron Strapping Bands & Corner Plates on Oak Crate (x=6..7 & x=15..16)
    for sx in (6, 15):
        cv.rect(sx, 2, sx + 1, 9, kr[0])
        for y in range(3, 9):
            cv.p(sx, y, st[5] if y < 6 else st[4])
            cv.p(sx + 1, y, st[3])
        cv.p(sx, 4, st[6])
        cv.rect(sx, 10, sx + 1, 25, kr[0])
        for y in range(11, 24):
            cv.p(sx, y, st[4] if y < 18 else st[3])
            cv.p(sx + 1, y, st[2])
        for ry in (12, 17, 22):
            cv.p(sx, ry, st[5])

    for cx0, cy0 in ((2, 2), (18, 2), (2, 9), (18, 9), (2, 23)):
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 2, kr[0])
        cv.p(cx0 + 1, cy0 + 1, st[5] if cx0 < 10 else st[4])

    # Glowing cyan sky-guild diamond seal on front crate (x=10..12, y=15..17)
    cv.p(11, 15, fl[6])
    cv.hline(10, 12, 16, tl[4])
    cv.p(11, 16, wh[6])
    cv.p(11, 17, tl[2])

    # 3) Vibrant Blue-Canvas & Hemp-Cord Bound Express Parcel (x=13..29, y=11..28)
    cv.vline(12, 13, 24, dw[0])
    cv.chamfer_box(13, 11, 29, 28, 1, nv[0])

    # 3/4 Top Canvas Plane (x=14..28, y=12..17) with envelope fold creases
    for y in range(12, 18):
        for x in range(14, 29):
            if y == 12:
                col = bl[5] if x < 24 else bl[4]
            elif y == 17:
                col = bl[5] if x < 23 else bl[4]
            elif (x - 14) == (y - 12) or (28 - x) == (y - 12):
                col = bl[2]  # Crisp folded blue canvas envelope tuck
            elif (x - 15) == (y - 12) and y < 16:
                col = bl[5]
            elif x < 22 and y < 16:
                col = bl[4]
            else:
                col = bl[3]
            cv.p(x, y, col)

    # 3/4 Front Canvas Wall (x=14..28, y=18..27)
    for y in range(18, 28):
        for x in range(14, 29):
            if y == 18:
                col = bl[2]  # Subtle seam under rolled top edge
            elif y == 27 or x >= 27:
                col = bl[1]
            elif x <= 15:
                col = bl[4] if y < 23 else bl[3]
            elif x + y in (38, 39):
                col = bl[4] if x < 20 else bl[3]
            elif y < 23:
                col = bl[3] if x < 23 else bl[2]
            else:
                col = bl[2] if x < 21 else bl[1]
            cv.p(x, y, col)

    # Crisp Braided Hemp Cord Cross-Binding
    for x in range(14, 29):
        cv.p(x, 14, sw[5] if x % 2 == 0 else sw[4])
        cv.p(x, 15, sw[2])
    cv.p(13, 14, sw[3])
    cv.p(29, 14, sw[1])

    for x in range(14, 29):
        cv.p(x, 22, sw[4] if x % 2 == 0 else sw[3])
        cv.p(x, 23, sw[1])
    cv.p(13, 22, sw[2])
    cv.p(29, 22, sw[0])

    cv.p(20, 11, sw[4])
    cv.p(21, 11, sw[2])
    for y in range(12, 28):
        if y <= 17:
            cv.p(20, y, sw[5] if y % 2 == 0 else sw[4])
            cv.p(21, y, sw[3] if y % 2 == 0 else sw[2])
        else:
            cv.p(20, y, sw[4] if y % 2 == 1 else sw[3])
            cv.p(21, y, sw[2] if y % 2 == 1 else sw[1])
    cv.p(20, 28, sw[1])
    cv.p(21, 28, sw[0])

    # Hemp Knot & Gleaming Brass Express Luggage Tag (x=19..26, y=16..22)
    cv.rect(19, 16, 22, 19, sw[0])
    cv.p(19, 16, sw[5])
    cv.p(22, 16, sw[4])
    cv.p(20, 17, sw[5])
    cv.p(21, 17, sw[4])
    cv.p(19, 18, sw[4])
    cv.p(22, 18, og[4])  # Brass ring link

    cv.rect(23, 18, 26, 22, og[0])
    cv.p(24, 19, wh[6])
    cv.p(25, 19, yl[5])
    cv.p(24, 20, og[5])
    cv.p(25, 20, og[3])  # Tiny stamped brass emboss dot (ZERO letters!)
    cv.p(24, 21, yl[4])
    cv.p(25, 21, og[4])

    # 4) Coiled Hemp Mooring Tether & Brass Carabiner Ring (x=2..12, y=22..30)
    draw_rope_coil(cv, 7, 26, 4, 3)
    cv.rect(10, 27, 12, 29, og[0])
    cv.p(10, 27, yl[5])
    cv.p(11, 27, og[5])
    cv.p(12, 28, og[4])
    cv.p(11, 29, og[3])
    cv.p(11, 28, ink[0])

    out = OUT_DIR / "si-dock-cargo-parcel.png"
    cv.save(out)
    return out


# ==============================================================================
# 4. si-dock-pier-railing.png (32x16 px = 2x1 tiles, HORIZONTALLY SEAMLESS!)
#    Sky-dock timber pier bollards with UNOBSTRUCTED draped hemp mooring ropes &
#    small glowing cyan/brass dock lanterns — x=0 connects seamlessly to x=31!
# ==============================================================================
def build_dock_pier_railing() -> Path:
    cv = Canvas(32, 16)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    sl = R["soil"]
    ea = R["earth"]
    cha = R["cha"]
    cd = R["cedar"]
    sw = R["straw"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    fl = R["foliage"]

    # Vertical separation so BOTH lanterns AND draped ropes read 100% unobstructed:
    #   - Continuous 3/4 weathered oak pier sill curb: x=0..31, y=11..15
    #   - Bollards at x=2..7 and x=18..23 (y=2..14): brass-crowned heavy oak bollards
    #   - Small glowing cyan/brass dock lanterns at x=11..14 and x=27..30 (y=0..6),
    #     mounted on slender wrought-iron pier stems behind the draped rope!
    #   - Thick braided hemp mooring ropes drape IN FRONT across y=6..10 in a full,
    #     unbroken 10px catenary curve (x=8..17 and x=24..31 -> x=0..1)!

    # 1) Continuous 3/4 Weathered Timber Pier Sill Curb Beam (x=0..31, y=11..15)
    for x in range(32):
        if x in (15, 16):
            cv.p(x, 11, ea[3] if x == 15 else cd[5])
            cv.p(x, 12, sl[2] if x == 15 else ea[4])
        else:
            cv.p(x, 11, cd[5] if (x % 8) not in (3, 4) else ea[5])
            cv.p(x, 12, ea[4] if (x % 4) != 2 else ea[3])
        cv.p(x, 13, sl[3] if (x % 8) != 5 else sl[2])
        cv.p(x, 14, sl[1])
        cv.p(x, 15, ink[0])

    for bx in (0, 9, 16, 25):
        cv.p(bx, 13, st[4])

    # 2) Two Small Glowing Cyan/Brass Sky-Dock Lanterns on Slender Iron Stems (y=0..11)
    #    Drawn BEFORE the foreground catenary hemp rope so the rope sweeps cleanly in front!
    for lx0 in (11, 27):
        # Slender wrought-iron stem rising from back of oak sill (x=lx0+1..lx0+2, y=6..11)
        cv.rect(lx0 + 1, 6, lx0 + 2, 11, kr[0])
        cv.p(lx0 + 1, 10, st[4])
        # Subtle cyan glow pool cast onto top of oak sill (y=11)
        cv.p(lx0, 11, gl[5])
        cv.p(lx0 + 1, 11, fl[6])
        cv.p(lx0 + 2, 11, gl[5])
        cv.p(lx0 + 3, 11, gl[4])

        # Compact 4x5 Glowing Cyan/Brass Dock Lantern (x=lx0..lx0+3, y=1..6)
        # Pointed brass roof & finial ring (y=0..2)
        cv.rect(lx0 + 1, 0, lx0 + 2, 1, og[0])
        cv.p(lx0 + 1, 0, yl[5])
        cv.hline(lx0, lx0 + 3, 1, og[0])
        cv.p(lx0 + 1, 1, wh[6])
        cv.p(lx0 + 2, 1, og[5])
        cv.hline(lx0, lx0 + 3, 2, og[4])
        cv.p(lx0, 2, og[0])
        cv.p(lx0 + 1, 2, yl[5])
        cv.p(lx0 + 3, 2, og[0])

        # Faceted luminous cyan aether lantern glass (y=3..5)
        cv.rect(lx0, 3, lx0 + 3, 5, tl[0])
        cv.p(lx0 + 1, 3, wh[6])  # Brilliant white-cyan flame core!
        cv.p(lx0 + 2, 3, fl[6])
        cv.p(lx0 + 1, 4, fl[6])
        cv.p(lx0 + 2, 4, wh[6])
        cv.p(lx0 + 1, 5, tl[5])
        cv.p(lx0 + 2, 5, gl[5])

        # Brass lantern bottom tray (y=6)
        cv.hline(lx0, lx0 + 3, 6, og[0])
        cv.p(lx0 + 1, 6, og[5])
        cv.p(lx0 + 2, 6, og[3])

    # 3) Two Chunky 3/4 Timber & Brass-Capped Pier Bollards (x=2..7 and x=18..23, y=2..14)
    for idx, bx0 in enumerate((2, 18)):
        if bx0 + 6 < 32:
            cv.p(bx0 + 6, 11, ea[2])
            cv.p(bx0 + 6, 12, sl[2])
            cv.p(bx0 + 6, 13, dw[1])

        # Forged iron base flange bolted onto pier sill (x=bx0..bx0+5, y=11..13)
        cv.rect(bx0, 11, bx0 + 5, 13, kr[0])
        cv.hline(bx0 + 1, bx0 + 4, 12, st[4])
        cv.p(bx0 + 1, 12, st[5])
        cv.p(bx0 + 4, 12, st[2])

        # Sturdy vertical oak bollard shaft (x=bx0..bx0+5, y=4..11)
        cv.rect(bx0, 4, bx0 + 5, 11, dw[0])
        for y in range(5, 11):
            cv.p(bx0 + 1, y, cha[6] if idx == 0 or y != 9 else ea[5])
            cv.p(bx0 + 2, y, cha[5])
            cv.p(bx0 + 3, y, ea[3] if idx == 0 else cha[4])
            cv.p(bx0 + 4, y, sl[2])

        # Side iron mooring horns at y=6..7 + double coiled hemp wrap at waist (y=7..9)
        cv.p(bx0 - 1, 6, st[5])
        cv.p(bx0 - 1, 7, kr[0])
        cv.p(bx0 + 6, 6, st[3])
        cv.p(bx0 + 6, 7, kr[0])
        cv.rect(bx0, 7, bx0 + 5, 9, sw[0])
        for rx in range(bx0 + 1, bx0 + 5):
            cv.p(rx, 7, sw[5] if rx % 2 == 0 else sw[4])
            cv.p(rx, 8, sw[4] if rx % 2 == 1 else sw[2])
        cv.p(bx0 + 4, 8, sw[1])

        # Gleaming Beveled 3/4 Brass Bollard Crown Cap (x=bx0..bx0+5, y=2..5)
        cv.chamfer_box(bx0, 2, bx0 + 5, 5, 1, og[0])
        cv.p(bx0 + 1, 3, wh[6])
        cv.p(bx0 + 2, 3, yl[5])
        cv.p(bx0 + 3, 3, og[5])
        cv.p(bx0 + 4, 3, og[4])
        cv.p(bx0 + 1, 4, yl[4])
        cv.p(bx0 + 2, 4, og[5])
        cv.p(bx0 + 3, 4, og[4])
        cv.p(bx0 + 4, 4, og[2])

    # 4) Unobstructed Foreground Draped Hemp Mooring Rope (HORIZONTALLY SEAMLESS!)
    #    Spans u=0..9 for u = (x - 8) % 16:
    #      x=31 (u=7) -> ry=8 | x=0 (u=8) -> ry=8 (exact horizontal level match across seam!)
    rope_catenary_y = {
        0: 7,  # x=8,  x=24 (exits bollard right waist)
        1: 8,  # x=9,  x=25
        2: 9,  # x=10, x=26
        3: 9,  # x=11, x=27
        4: 10, # x=12, x=28 (graceful low nadir right below lantern!)
        5: 10, # x=13, x=29 (nadir)
        6: 9,  # x=14, x=30
        7: 8,  # x=15, x=31 <-- SEAM LEFT (ry=8)
        8: 8,  # x=16, x=0  <-- SEAM RIGHT (ry=8)
        9: 7,  # x=17, x=1  (enters next bollard left waist)
    }
    for x in range(32):
        u = (x - 8) % 16
        if u in rope_catenary_y:
            ry = rope_catenary_y[u]
            cv.p(x, ry - 1, sw[0])
            # Rope catches bright warm-cyan lantern light directly beneath lantern (u in 3..5)!
            if u in (4, 5):
                top_c = wh[5] if x % 2 == 0 else sw[5]
            else:
                top_c = sw[5] if x % 2 == 0 else sw[4]
            cv.p(x, ry, top_c)
            cv.p(x, ry + 1, sw[3] if x % 2 == 0 else sw[2])
            if ry + 2 <= 10:
                cv.p(x, ry + 2, sw[0])
            else:
                cv.p(x, ry + 2, dw[1])  # Crisp rope contact shadow on top of oak curb

    out = OUT_DIR / "si-dock-pier-railing.png"
    cv.save(out)
    return out


# ==============================================================================
# 5. si-ruin-winged-statue.png (32x48 px = 2x3 tiles)
#    Weathered mossy white-marble winged sky-guardian ruin statue:
#    - Sculpted tiered angel/griffin feather vanes (left grand & sunlit, right
#      gracefully chipped/fractured with creeping green moss & hanging vines)
#    - Tapered classical robed sky-guardian cradling a glowing cyan wind-orb
#    - Stepped Celeste-marble pedestal with glowing cyan aether rune inlay
# ==============================================================================
def build_ruin_winged_statue() -> Path:
    cv = Canvas(32, 48)
    ink = R["ink"]
    sn = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]

    # 1) Ground Contact AO Shadow (opaque ink[0], SE biased)
    cv.chamfer_box(4, 42, 30, 47, 2, ink[0])
    cv.p(30, 45, ink[0])

    # 2) Classical Stepped Celeste-Marble Pedestal (y=28..45, x=4..27)
    cv.chamfer_box(4, 40, 27, 45, 1, sn[0])
    cv.hline(5, 20, 41, wh[6])
    cv.hline(21, 26, 41, cw[4])
    for y in range(42, 45):
        for x in range(5, 27):
            if x <= 8:
                col = wh[5] if y < 44 else cw[4]
            elif x <= 21:
                col = cw[3] if y < 44 else sn[4]
            else:
                col = sn[2] if y < 44 else sn[1]
            cv.p(x, y, col)
    cv.p(18, 42, sn[2])
    cv.p(19, 43, sn[1])
    cv.p(19, 44, sn[0])

    # Fallen chipped marble wing fragment at SE base corner (x=25..29, y=42..45)
    cv.rect(25, 42, 29, 45, sn[0])
    cv.hline(26, 28, 42, wh[5])
    cv.hline(26, 28, 43, cw[3])
    cv.hline(26, 28, 44, sn[2])
    cv.p(25, 42, gr[3])
    cv.p(26, 42, gr[4])

    # Pedestal Dado Block (y=32..40, x=6..25)
    cv.rect(6, 32, 25, 40, sn[0])
    for y in range(32, 40):
        for x in range(7, 25):
            if y == 32:
                col = sn[2]
            elif x <= 9:
                col = wh[5] if y < 38 else cw[4]
            elif x >= 22:
                col = sn[2] if y < 37 else sn[1]
            else:
                col = cw[4] if y < 36 else cw[3]
            cv.p(x, y, col)

    # Recessed Glowing Cyan Aether Rune Panel (x=10..21, y=33..39, ZERO letters!)
    cv.rect(10, 33, 21, 39, sn[2])
    cv.hline(10, 21, 33, sn[1])
    cv.vline(10, 33, 39, sn[1])
    cv.hline(11, 21, 39, wh[5])
    cv.vline(21, 34, 39, cw[4])
    cv.rect(11, 34, 20, 38, gl[2])
    cv.rect(12, 35, 19, 37, gl[4])
    # Symmetric winged diamond aether rune inlay
    cv.p(15, 34, tl[5])
    cv.p(16, 34, tl[5])
    cv.p(15, 38, tl[4])
    cv.p(16, 38, tl[4])
    cv.rect(15, 35, 16, 37, fl[6])
    cv.p(15, 36, wh[6])
    cv.p(16, 36, wh[6])
    for sx, sdir in ((12, 1), (19, -1)):
        cv.p(sx, 35, fl[6])
        cv.p(sx + sdir, 36, wh[6])
        cv.p(sx + 2 * sdir, 36, fl[6])
        cv.p(sx, 37, tl[4])

    # 3/4 Classical Cornice Top Slab (y=28..31, x=5..26)
    cv.chamfer_box(5, 28, 26, 31, 1, sn[0])
    cv.hline(6, 21, 29, wh[6])
    cv.hline(22, 25, 29, cw[5])
    cv.hline(6, 19, 30, wh[5])
    cv.hline(20, 25, 30, cw[3])
    cv.hline(6, 20, 31, cw[4])
    cv.hline(21, 25, 31, sn[3])

    # 3) Carved Feathered Angel/Griffin Wings (Continuous Diagonal Feather Plumes!)
    # LEFT WING (NW Sunlit, Grand Sweeping Arch: x=1..13, y=2..25)
    left_wing_pts = [
        (12, 12), (9, 5), (6, 2), (3, 3), (1, 6),
        (1, 11), (2, 15), (4, 19), (7, 22), (10, 25), (12, 22),
    ]
    cv.poly(left_wing_pts, sn[1])
    left_inner_pts = [
        (12, 13), (9, 6), (6, 3), (3, 4), (2, 7),
        (2, 11), (3, 15), (5, 18), (8, 21), (10, 23), (12, 21),
    ]
    cv.poly(left_inner_pts, cw[4])

    # Thick sunlit upper wing covert arch (white[6] & white[5])
    for wx, wy in ((6, 3), (5, 3), (4, 4), (3, 5), (2, 6), (2, 7), (7, 4), (8, 5), (9, 6), (10, 8)):
        cv.p(wx, wy, wh[6])
    for wx, wy in ((5, 4), (6, 4), (4, 5), (3, 6), (7, 5), (8, 6), (9, 7), (10, 9)):
        cv.p(wx, wy, wh[5])

    # Four continuous diagonal sculpted feather-plume separations radiating from wing root!
    for (x0, y0, x1, y1) in (
        (2, 8, 10, 12),
        (2, 12, 11, 15),
        (4, 16, 11, 18),
        (7, 20, 11, 21),
    ):
        cv.line(x0, y0, x1, y1, cw[2])
        cv.line(x0, y0 + 1, x1, y1 + 1, wh[6])
    # Scalloped primary feather tips along outer left margin
    for nx, ny in ((1, 9), (2, 13), (3, 17), (6, 21)):
        cv.p(nx, ny, sn[1])

    # RIGHT WING (Gracefully Chipped/Broken Upper Arch w/ Carved Lower Plumes: x=18..30, y=7..25)
    right_wing_pts = [
        (19, 12), (21, 9), (24, 7), (27, 8), (30, 11),
        (30, 14), (28, 18), (25, 22), (21, 25), (19, 22),
    ]
    cv.poly(right_wing_pts, sn[0])
    right_inner_pts = [
        (19, 13), (21, 10), (24, 8), (27, 9), (29, 11),
        (29, 14), (27, 17), (24, 21), (21, 23), (19, 21),
    ]
    cv.poly(right_inner_pts, cw[3])

    # Jagged fractured limestone break along upper right wing
    for fx, fy, fc in (
        (21, 10, cn[4]), (22, 9, wh[5]), (23, 8, cn[4]), (24, 8, wh[5]),
        (25, 8, sn[4]), (26, 9, cn[3]), (27, 9, sn[3]), (28, 10, sn[4]),
    ):
        cv.p(fx, fy, fc)

    # Continuous diagonal sculpted feather lines on remaining lower right wing
    for (x0, y0, x1, y1) in (
        (20, 15, 28, 12),
        (20, 18, 27, 16),
        (20, 21, 24, 20),
    ):
        cv.line(x0, y0, x1, y1, sn[2])
        cv.line(x0, y0 + 1, x1, y1 + 1, cw[4])

    # 4) Tapered Sculpted Marble Sky-Guardian Figure (y=6..29, x=11..20)
    # Fluted Classical Marble Robes (y=18..29, x=11..20)
    cv.rect(11, 18, 20, 29, sn[1])
    cv.rect(10, 26, 21, 29, sn[1])
    for y in range(18, 29):
        cv.p(12, y, wh[6])
        cv.p(13, y, wh[5])
        cv.p(14, y, cw[3])
        cv.p(15, y, wh[6] if y < 26 else wh[5])
        cv.p(16, y, cw[4])
        cv.p(17, y, sn[3])
        cv.p(18, y, cw[3])
        cv.p(19, y, sn[2])
    cv.hline(11, 15, 28, wh[6])
    cv.hline(16, 20, 28, cw[4])
    cv.hline(11, 14, 29, wh[5])
    cv.hline(17, 20, 29, sn[3])

    # Gracefully Tapered Classical Shoulders & Folded Arms Cradling Cyan Wind-Orb (y=13..18)
    cv.chamfer_box(11, 13, 20, 18, 1, sn[1])
    for y in range(14, 18):
        for x in range(12, 20):
            if x <= 14:
                col = wh[6] if y <= 15 else wh[5]
            elif x <= 17:
                col = cw[4]
            else:
                col = cw[3] if x == 18 else sn[3]
            cv.p(x, y, col)
    # Sculpted forearms converging to cradle the glowing cyan aether orb at chest (15..16, 15..16)
    cv.p(12, 15, wh[6])
    cv.p(13, 16, wh[6])
    cv.p(14, 16, wh[5])
    cv.p(17, 16, cw[4])
    cv.p(18, 16, cw[3])
    cv.rect(15, 15, 16, 16, fl[6])
    cv.p(15, 15, wh[6])
    cv.p(16, 16, tl[4])
    # Carved high-waist sash at y=18
    cv.hline(12, 16, 18, cw[3])
    cv.hline(17, 19, 18, sn[3])

    # Serene Hooded/Crowned Sky-Guardian Marble Head (y=6..13, x=12..19)
    cv.chamfer_box(12, 6, 19, 13, 2, sn[1])
    cv.hline(14, 17, 7, wh[6])
    cv.hline(13, 16, 8, wh[6])
    cv.hline(17, 18, 8, cw[4])
    # Winged marble circlet brow (y=9)
    cv.p(13, 9, wh[6])
    cv.p(14, 9, wh[5])
    cv.p(15, 9, fl[6])  # Subtle cyan brow stone
    cv.p(16, 9, cw[4])
    cv.p(17, 9, cw[3])
    # Softly chiseled classical stone face (soft coolwhite[2] eyes, no harsh dark holes!)
    cv.hline(13, 16, 10, wh[5])
    cv.p(17, 10, cw[3])
    cv.p(13, 11, wh[6])
    cv.p(14, 11, cw[2])
    cv.p(15, 11, wh[5])
    cv.p(16, 11, cw[1])
    cv.p(17, 11, cw[3])
    cv.hline(14, 16, 12, wh[5])
    cv.p(17, 12, cw[3])
    cv.hline(14, 17, 13, cw[2])

    # 5) Creeping Green Ruin Moss & Trailing Vines
    moss_wing = [
        (22, 8, gr[4]), (23, 7, gr[5]), (24, 7, gr[4]), (25, 7, gr[3]),
        (21, 9, gr[4]), (22, 9, gr[3]), (23, 8, gr[4]), (25, 8, fl[4]), (26, 8, gr[3]),
        (22, 10, fl[3]), (25, 9, fl[3]), (26, 9, gr[2]), (27, 10, md[4]),
    ]
    for mx, my, mc in moss_wing:
        cv.p(mx, my, mc)

    # Delicate hanging vine tendril from fractured wing
    for vy, vc in ((10, gr[3]), (11, gr[4]), (12, fl[3]), (13, gr[3]), (14, gr[2]), (15, gr[4]), (16, fl[3])):
        cv.p(25 if vy % 3 != 0 else 26, vy, vc)

    # Creeping shoulder & pedestal cornice moss blanket
    shoulder_vine = [
        (18, 13, gr[4]), (19, 13, gr[3]), (19, 14, fl[4]),
        (19, 25, md[4]), (20, 26, gr[3]), (20, 27, gr[4]),
        (21, 28, gr[4]), (22, 28, gr[5]), (23, 28, gr[4]), (24, 29, gr[3]),
        (22, 29, gr[3]), (23, 29, fl[4]), (25, 29, fl[3]),
        (23, 30, gr[4]), (24, 30, gr[2]), (24, 31, fl[3]),
        (23, 32, gr[3]), (24, 32, gr[2]), (23, 33, gr[4]),
        (24, 34, fl[3]), (24, 35, md[3]),
    ]
    for mx, my, mc in shoulder_vine:
        cv.p(mx, my, mc)

    # Lower-left plinth moss tuft
    plinth_moss = [
        (5, 40, gr[4]), (6, 40, gr[5]), (7, 41, gr[4]),
        (4, 41, gr[3]), (5, 41, gr[4]), (6, 41, fl[4]), (8, 42, ms[3]),
        (5, 42, fl[3]), (6, 42, gr[3]), (7, 42, gr[2]),
        (5, 43, gr[2]), (6, 43, fl[2]),
    ]
    for mx, my, mc in plinth_moss:
        cv.p(mx, my, mc)

    out = OUT_DIR / "si-ruin-winged-statue.png"
    cv.save(out)
    return out


# ==============================================================================
# 4x Visual QA Preview Sheet Generator (sheet_b3_4x.png)
# ==============================================================================
def build_preview_sheet_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor visual QA sheet showing all 5 pieces,
    plus a 3x-tiled horizontal strip of si-dock-pier-railing.png to prove x=0 <-> x=31
    seamless continuity!
    """
    scale = 4
    pad = 24
    imgs = {p.name: Image.open(p).convert("RGBA") for p in paths}

    row1_y = pad
    row2_y = pad * 2 + 48 * scale + 16

    sheet_w = pad * 5 + (32 + 16 + 32 + 32) * scale + 64
    sheet_h = row2_y + 16 * scale + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (19, 29, 43, 255))
    px_access = sheet.load()

    def draw_card(im: Image.Image, ox: int, oy: int, bg_kind: str) -> None:
        sw_px, sh_px = im.width * scale, im.height * scale
        for fy in range(oy - 4, oy + sh_px + 4):
            for fx in range(ox - 4, ox + sw_px + 4):
                if 0 <= fx < sheet_w and 0 <= fy < sheet_h:
                    px_access[fx, fy] = (64, 76, 90, 255)
        for fy in range(sh_px):
            for fx in range(sw_px):
                tx = (fx // (8 * scale)) % 2
                ty = (fy // (8 * scale)) % 2
                if bg_kind == "marble":
                    c_a = (92, 106, 122, 255)
                    c_b = (108, 122, 138, 255)
                else:
                    c_a = (96, 68, 56, 255)
                    c_b = (112, 82, 66, 255)
                c = c_a if (tx + ty) % 2 == 0 else c_b
                if fx % (16 * scale) == 0 or fy % (16 * scale) == 0:
                    c = (max(0, c[0] - 10), max(0, c[1] - 10), max(0, c[2] - 10), 255)
                px_access[ox + fx, oy + fy] = c
        up = im.resize((sw_px, sh_px), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (ox, oy))

    x_cursor = pad
    for name, bg in (
        ("si-dock-gangplank-ns.png", "dock"),
        ("si-dock-weather-vane.png", "dock"),
        ("si-dock-cargo-parcel.png", "dock"),
        ("si-ruin-winged-statue.png", "marble"),
    ):
        im = imgs[name]
        oy = row1_y + (48 - im.height) * scale // 2
        draw_card(im, x_cursor, oy, bg)
        x_cursor += im.width * scale + pad + 12

    rail = imgs["si-dock-pier-railing.png"]
    draw_card(rail, pad, row2_y, "dock")

    rail_3x = Image.new("RGBA", (rail.width * 3, rail.height))
    for i in range(3):
        rail_3x.paste(rail, (i * rail.width, 0))
    draw_card(rail_3x, pad * 2 + rail.width * scale + 20, row2_y, "dock")

    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET_PATH)
    return SHEET_PATH


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_dock_gangplank_ns,
        build_dock_weather_vane,
        build_dock_cargo_parcel,
        build_dock_pier_railing,
        build_ruin_winged_statue,
    ]
    paths: list[Path] = []
    all_ok = True
    for fn in builders:
        path = fn()
        paths.append(path)
        rep = verify_sprite(path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {path.name} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels} | colors={rep.unique_colors} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:16]}"
        )
        if not rep.ok:
            all_ok = False

    sheet_out = build_preview_sheet_4x(paths)
    print(f"SHEET | {sheet_out} | 4x nearest-neighbor visual QA sheet generated")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
