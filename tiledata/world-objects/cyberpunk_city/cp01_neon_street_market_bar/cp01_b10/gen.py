#!/usr/bin/env python3
"""1-pass generator for cyberpunk_city / cp01_neon_street_market_bar / cp01_b10.

Produces 10 3/4 top-down pixel-art rooftop objects locked 100% to fable-city.json
(pv=0, av=0, pure_black=0) plus a 5x2 4x+1x preview sheet (`preview_4x.png`).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in raw["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette: {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


PAL = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    seq = PAL[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(seq):
        idx = len(seq) - 1
    return seq[idx]


class Canvas:
    """Strict integer-coordinate binary-alpha pixel canvas locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return CLEAR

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def poly_fill(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min, y_max = min(ys), max(ys)
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            yc = y + 0.5
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(round(xs[i]))
                xb = int(round(xs[i + 1])) - 1
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def hazard_bar(self, x0: int, y0: int, x1: int, y1: int, c_hi: RGBA, c_lo: RGBA, period: int = 4) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                sel = ((x + y) % period) < (period // 2)
                self.px(x, y, c_hi if sel else c_lo)

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")
        return path


# ---------------------------------------------------------------------------
# 1. cp-w01-rf-dish.png — 48x48 (3x3, Class A)
#    Steerable armored rooftop microwave dish with glowing cyan telemetry beacon
# ---------------------------------------------------------------------------
def gen_dish() -> Canvas:
    cv = Canvas(48, 48)
    OUT = c("kuro", 0)

    # Bottom-right opaque ground contact shadow
    cv.ellipse_fill(26.0, 44.0, 16.0, 2.6, OUT)
    cv.rect(8, 43, 39, 45, OUT)

    # Heavy armored pedestal base (Class A: 7px flat 3/4 top deck + lip + vertical front)
    cv.rect(10, 30, 38, 44, OUT)
    # Top 3/4 deck (y=31..36)
    cv.rect(11, 31, 37, 36, c("kuro", 4))
    cv.hline(11, 37, 31, c("steel", 4))
    cv.vline(11, 31, 36, c("steel", 4))
    cv.rect(14, 32, 34, 35, c("kuro", 3))
    # Corner anchor bolts
    for bx, by in ((12, 32), (36, 32), (12, 35), (36, 35)):
        cv.px(bx, by, c("steel", 6))
    # Hazard ticks on front corners of deck
    cv.hazard_bar(12, 35, 16, 36, c("yellow", 4), c("kuro", 1), 2)
    cv.hazard_bar(32, 35, 36, 36, c("yellow", 4), c("kuro", 1), 2)

    # Front lip + under-lip shadow + vertical armored front skirt
    cv.hline(11, 37, 37, c("steel", 5))
    cv.hline(11, 24, 37, c("steel", 6))
    cv.hline(11, 37, 38, c("kuro", 1))
    cv.rect(11, 39, 37, 43, c("kuro", 2))
    cv.rect(11, 39, 18, 43, c("kuro", 3))
    # Recessed front access hatch & telemetry LEDs
    cv.rect(19, 39, 30, 43, c("kuro", 1))
    cv.frame(19, 39, 30, 43, c("kuro", 3))
    for vx in (21, 23, 25):
        cv.vline(vx, 40, 42, OUT)
    cv.px(28, 40, c("orange", 5))
    cv.px(28, 41, c("orange", 4))
    cv.px(27, 40, c("teal", 4))
    cv.hline(10, 38, 44, c("steel", 2))

    # Left side armored telemetry junction pod (x=5..12, y=32..43)
    cv.rect(5, 32, 12, 43, OUT)
    cv.rect(6, 33, 11, 36, c("kawara", 4))  # 4px 3/4 top cap
    cv.hline(6, 11, 33, c("steel", 5))
    cv.hline(6, 11, 37, c("kuro", 1))
    cv.rect(6, 38, 11, 42, c("kawara", 2))
    # Glowing cyan telemetry readout screen
    cv.rect(7, 38, 10, 40, c("teal", 2))
    cv.px(7, 39, c("teal", 4))
    cv.px(8, 38, c("glass", 6))
    cv.px(9, 39, c("teal", 5))
    cv.px(10, 38, c("teal", 4))

    # Azimuth turntable ring & heavy elevation yoke arms
    cv.ellipse_fill(24.0, 32.0, 7.2, 3.0, OUT)
    cv.ellipse_fill(24.0, 31.5, 6.2, 2.3, c("steel", 3))
    cv.hline(19, 27, 30, c("steel", 5))
    cv.rect(18, 25, 21, 31, c("kuro", 3))
    cv.rect(27, 25, 30, 31, c("kuro", 2))
    cv.vline(18, 25, 31, c("steel", 4))

    # Armored rear/upper microwave dish shell (visible upper-left thickness in 3/4)
    cv.ellipse_fill(22.0, 15.0, 15.2, 12.2, OUT)
    for y in range(2, 28):
        for x in range(6, 38):
            nx = (x - 22.0) / 14.2
            ny = (y - 15.0) / 11.2
            if nx * nx + ny * ny <= 1.0:
                shade = nx * 0.6 + ny * 0.7
                if shade < -0.35:
                    cv.px(x, y, c("steel", 5))
                elif shade < 0.1:
                    cv.px(x, y, c("kawara", 4))
                else:
                    cv.px(x, y, c("kawara", 2))

    # Main parabolic reflector bowl (tilted up-right: cx=24.5, cy=17.0, rx=14.8, ry=11.8)
    cx, cy, rx, ry = 24.5, 17.0, 14.5, 11.5
    for y in range(4, 31):
        for x in range(8, 41):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 <= 1.06:
                if r2 > 0.90:
                    # Outer armored rim bevel
                    if nx + ny < -0.2:
                        cv.px(x, y, c("steel", 6))
                    elif nx + ny < 0.4:
                        cv.px(x, y, c("steel", 4))
                    else:
                        cv.px(x, y, c("kawara", 2))
                else:
                    # Concave parabolic interior: upper-left tucked in shadow, lower-right sunlit
                    val = nx * 0.55 + ny * 0.65
                    if val < -0.42:
                        col = c("kawara", 1)
                    elif val < -0.12:
                        col = c("kawara", 2)
                    elif val < 0.16:
                        col = c("kawara", 4)
                    elif val < 0.44:
                        col = c("steel", 4)
                    elif val < 0.70:
                        col = c("steel", 5)
                    else:
                        col = c("steel", 6)
                    # Concentric ring seam
                    if 0.34 <= r2 <= 0.40:
                        col = c("kawara", 2) if val < 0.2 else c("steel", 3)
                    cv.px(x, y, col)

    # Crisp dark outer dish silhouette outline (no #000000)
    for y in range(4, 31):
        for x in range(8, 41):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if 0.98 < r2 <= 1.13:
                cv.px(x, y, OUT)

    # Radial structural ribs inside parabolic bowl
    cv.line(12, 17, 37, 17, c("kawara", 3))
    cv.line(24, 7, 25, 27, c("kawara", 3))
    cv.line(15, 10, 34, 24, c("kawara", 2))
    cv.line(15, 24, 34, 10, c("steel", 3))

    # Central waveguide hub inside bowl
    cv.ellipse_fill(24.0, 17.0, 3.2, 2.6, OUT)
    cv.ellipse_fill(24.0, 17.0, 2.2, 1.7, c("kuro", 2))
    cv.px(24, 17, c("teal", 4))

    # Tri-strut feed boom converging to focal LNB capsule + glowing cyan telemetry beacon
    cv.line(13, 11, 29, 12, c("steel", 5))
    cv.line(17, 26, 29, 14, c("steel", 4))
    cv.line(37, 22, 31, 14, c("steel", 5))

    # Focal LNB pod & luminous cyan telemetry beacon (x=28..35, y=8..15)
    cv.rect(28, 10, 34, 15, OUT)
    cv.rect(29, 11, 33, 14, c("kuro", 3))
    cv.hline(29, 33, 11, c("steel", 5))
    # Glowing cyan telemetry beacon dome
    cv.ellipse_fill(32.0, 10.5, 3.2, 2.8, c("teal", 1))
    cv.ellipse_fill(32.0, 10.5, 2.3, 2.0, c("teal", 4))
    cv.rect(31, 9, 33, 11, c("glass", 5))
    cv.px(32, 10, c("glass", 6))
    cv.px(31, 10, c("white", 6))
    # Cyan bounce light on nearby rim & boom
    cv.px(27, 11, c("teal", 4))
    cv.px(35, 11, c("teal", 3))
    # Secondary rim sync LED
    cv.rect(19, 5, 21, 6, c("teal", 3))
    cv.px(20, 5, c("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 2. cp-w01-rf-tower.png — 32x64 (2x4, Class A)
#    Lattice steel rooftop radio mast topped with blinking crimson aviation warning light
# ---------------------------------------------------------------------------
def gen_tower() -> Canvas:
    cv = Canvas(32, 64)
    OUT = c("kuro", 0)

    # Ground contact shadow
    cv.rect(4, 60, 29, 62, OUT)
    cv.px(3, 61, OUT)
    cv.px(30, 61, OUT)

    # Class A Heavy Concrete & Steel Anchor Plinth (x=3..27, y=46..60)
    cv.rect(3, 46, 27, 60, OUT)
    # 7px deep flat 3/4 top deck (y=47..53)
    cv.rect(4, 47, 26, 53, c("concrete", 2))
    cv.hline(4, 26, 47, c("concrete", 4))
    cv.vline(4, 47, 53, c("concrete", 3))
    cv.rect(6, 48, 21, 52, c("kuro", 3))
    # Front lip + shadow + vertical front face
    cv.hline(4, 26, 54, c("concrete", 4))
    cv.hline(4, 17, 54, c("steel", 5))
    cv.hline(4, 26, 55, c("kuro", 1))
    cv.rect(4, 56, 26, 59, c("concrete", 1))
    cv.rect(4, 56, 12, 59, c("concrete", 2))
    cv.hazard_bar(5, 58, 17, 59, c("yellow", 4), c("kuro", 1), 4)

    # Right-mounted RF Transceiver Cabinet (x=19..28, y=41..59) — Class A sub-box
    cv.rect(19, 41, 28, 59, OUT)
    cv.rect(20, 42, 27, 46, c("kawara", 4))  # 5px 3/4 top face
    cv.hline(20, 27, 42, c("steel", 5))
    cv.hline(20, 27, 47, c("steel", 6))
    cv.hline(20, 27, 48, c("kuro", 1))
    cv.rect(20, 49, 27, 58, c("kawara", 2))
    cv.vline(20, 49, 58, c("kawara", 3))
    # Cabinet louvers & cyan link LEDs
    for ly in (50, 52, 54):
        cv.hline(22, 26, ly, OUT)
    cv.px(22, 56, c("teal", 5))
    cv.px(23, 56, c("glass", 6))
    cv.px(25, 56, c("orange", 4))

    # 3/4 Steel Lattice Mast (y=11..51)
    # Back plane legs & back cross-bars (darker & shifted 2px higher for true 3/4 depth)
    bays = [(11, 19), (19, 27), (27, 35), (35, 43), (43, 50)]
    for idx, (y0, y1) in enumerate(bays):
        spread = idx // 2
        xl = 10 - spread
        xr = 19 + spread
        # Back legs (offset +1 inward, darker)
        cv.vline(xl + 2, y0 - 1, y1 - 1, c("kuro", 2))
        cv.vline(xr - 2, y0 - 1, y1 - 1, c("kuro", 2))
        cv.hline(xl + 1, xr - 1, y0 - 1, c("kawara", 2))
        cv.line(xl + 2, y0, xr - 2, y1 - 2, c("kuro", 2))
        cv.line(xr - 2, y0, xl + 2, y1 - 2, c("kuro", 2))

    # Front lattice X-bracing, collar rings, and lit steel angle-iron legs
    for idx, (y0, y1) in enumerate(bays):
        spread = idx // 2
        xl = 10 - spread
        xr = 19 + spread
        # Front X diagonals
        cv.line(xl + 1, y0 + 1, xr - 1, y1 - 1, c("steel", 3))
        cv.line(xr - 1, y0 + 1, xl + 1, y1 - 1, c("steel", 4))
        # Left leg (lit) & right leg (shaded)
        cv.vline(xl - 1, y0, y1, OUT)
        cv.vline(xl, y0, y1, c("steel", 5))
        cv.vline(xl + 1, y0, y1, c("steel", 3))
        cv.vline(xr - 1, y0, y1, c("steel", 2))
        cv.vline(xr, y0, y1, c("steel", 4))
        cv.vline(xr + 1, y0, y1, OUT)
        # Horizontal 3/4 collar girder
        cv.hline(xl, xr, y0, c("steel", 5))
        cv.hline(xl, xr, y0 + 1, c("kuro", 2))

    # Gusset foot plates at y=49..51
    cv.rect(7, 49, 10, 51, c("steel", 4))
    cv.rect(18, 49, 20, 51, c("steel", 3))
    cv.px(8, 50, c("steel", 6))
    cv.px(19, 50, c("steel", 5))

    # Side-mounted microwave drum dish on left (x=3..9, y=19..27)
    cv.rect(3, 19, 9, 27, OUT)
    cv.rect(4, 20, 8, 22, c("coolwhite", 4))  # 3/4 top rim
    cv.rect(4, 23, 8, 26, c("coolwhite", 2))
    cv.vline(4, 20, 26, c("coolwhite", 5))
    cv.hline(4, 8, 23, c("teal", 3))
    cv.px(6, 24, c("teal", 4))

    # Right cellular 5G sector antenna bar (x=21..26, y=24..35)
    cv.rect(21, 24, 26, 35, OUT)
    cv.rect(22, 25, 25, 27, c("steel", 6))  # 3px 3/4 top cap
    cv.rect(22, 28, 25, 34, c("steel", 4))
    cv.vline(22, 28, 34, c("coolwhite", 4))
    cv.px(23, 33, c("teal", 4))

    # Top maintenance crown platform (x=8..21, y=8..12)
    cv.rect(8, 8, 21, 12, OUT)
    cv.rect(9, 9, 20, 10, c("steel", 5))
    cv.hline(9, 16, 9, c("steel", 6))
    cv.hline(9, 20, 11, c("kuro", 2))

    # Left lightning rod spire (x=10, y=1..8)
    cv.vline(10, 1, 8, c("steel", 5))
    cv.vline(11, 3, 8, OUT)
    cv.px(10, 1, c("white", 6))

    # Blinking Crimson Aviation Warning Beacon (x=13..19, y=2..9)
    cv.rect(13, 6, 19, 9, OUT)
    cv.rect(14, 7, 18, 8, c("kuro", 3))
    # Glowing ruby Fresnel beacon dome
    cv.ellipse_fill(16.0, 4.5, 3.4, 2.9, c("maple", 1))
    cv.ellipse_fill(16.0, 4.5, 2.6, 2.2, c("red", 3))
    cv.rect(15, 3, 17, 6, c("red", 4))
    cv.rect(15, 4, 17, 5, c("red", 5))
    cv.px(15, 3, c("orange", 5))
    cv.px(15, 4, c("white", 6))  # hot blinking core
    cv.px(16, 4, c("yellow", 5))
    # Crimson glow bounce onto crown & rod
    cv.px(10, 4, c("red", 4))
    cv.hline(13, 19, 9, c("red", 3))
    cv.px(16, 9, c("red", 5))

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w01-rf-pad.png — 48x48 (3x3, Class C, decal=true)
#    Walkable hexagonal rooftop drone landing pad marked with glowing amber H-chevrons
# ---------------------------------------------------------------------------
def gen_pad() -> Canvas:
    cv = Canvas(48, 48)
    OUT = c("kuro", 0)

    # Low-profile 3/4 hexagonal deck coordinates (wide walkable footprint)
    shadow_hex = [(13, 7), (34, 7), (45, 25), (34, 44), (13, 44), (2, 25)]
    skirt_hex = [(13, 6), (34, 6), (45, 24), (34, 43), (13, 43), (2, 24)]
    rim_hex = [(13, 4), (34, 4), (45, 22), (34, 40), (13, 40), (2, 22)]
    deck_hex = [(14, 5), (33, 5), (43, 22), (33, 39), (14, 39), (4, 22)]
    inner_hex = [(16, 8), (31, 8), (40, 22), (31, 36), (16, 36), (7, 22)]

    # 1px flush contact shadow + 2px beveled steel curb skirt
    cv.poly_fill(shadow_hex, OUT)
    cv.poly_fill(skirt_hex, c("kuro", 1))
    cv.hline(13, 34, 41, c("kuro", 2))
    cv.hline(13, 34, 42, c("kuro", 1))

    # Top hexagonal armor rim + calm low-contrast tarmac deck
    cv.poly_fill(rim_hex, c("kuro", 3))
    cv.hline(14, 33, 4, c("steel", 4))
    cv.line(2, 22, 13, 4, c("steel", 4))
    cv.poly_fill(deck_hex, c("tarmac", 1))

    # Recessed perimeter guidance ring + calm inner deck plate
    cv.poly_fill(inner_hex, c("kuro", 1))
    core_hex = [(17, 9), (30, 9), (38, 22), (30, 35), (17, 35), (9, 22)]
    cv.poly_fill(core_hex, c("tarmac", 2))

    # Subtle deck expansion seams (low contrast so walkable figure-ground stays calm)
    cv.hline(9, 38, 22, c("tarmac", 1))
    cv.vline(23, 9, 35, c("tarmac", 1))
    cv.vline(24, 9, 35, c("tarmac", 1))

    # North & South threshold hazard ticks
    cv.hazard_bar(19, 6, 28, 7, c("yellow", 3), c("kuro", 1), 4)
    cv.hazard_bar(19, 37, 28, 38, c("yellow", 3), c("kuro", 1), 4)

    # 6 vertex micro-strobe alignment lights (cyan side strobes, amber approach beacons)
    for vx, vy in ((14, 6), (33, 6), (14, 38), (33, 38)):
        cv.rect(vx, vy, vx + 1, vy + 1, c("orange", 4))
        cv.px(vx, vy, c("yellow", 5))
    for vx, vy in ((5, 22), (41, 22)):
        cv.rect(vx, vy - 1, vx + 1, vy, c("teal", 4))
        cv.px(vx, vy - 1, c("glass", 6))

    # Inductive charging ring & copper contact bars at south slot
    for y in range(11, 34):
        for x in range(12, 36):
            nx = (x - 23.5) / 10.5
            ny = (y - 22.0) / 9.5
            r2 = nx * nx + ny * ny
            if 0.84 <= r2 <= 1.06:
                cv.px(x, y, c("kawara", 2))
    for cx_bar in (20, 23, 26):
        cv.rect(cx_bar, 32, cx_bar + 1, 34, c("orange", 3))
        cv.px(cx_bar, 32, c("yellow", 4))

    # Glowing Amber Central 'H' (x=19..28, y=15..29)
    cv.rect(18, 14, 21, 30, c("orange", 1))
    cv.rect(26, 14, 29, 30, c("orange", 1))
    cv.rect(21, 20, 26, 24, c("orange", 1))

    cv.rect(19, 15, 20, 29, c("orange", 4))
    cv.rect(27, 15, 28, 29, c("orange", 4))
    cv.rect(21, 21, 26, 23, c("orange", 4))
    # Luminous core pixels inside H
    cv.vline(19, 16, 28, c("yellow", 4))
    cv.vline(27, 16, 28, c("yellow", 4))
    cv.hline(20, 27, 22, c("yellow", 5))

    # Flanking Glowing Amber Approach Chevrons (> H <)
    for dy in range(-4, 5):
        ad = abs(dy)
        # Left '>' pointing inward (x moves right as dy approaches 0)
        lx = 10 + (4 - ad)
        cv.px(lx - 1, 22 + dy, c("orange", 2))
        cv.px(lx, 22 + dy, c("orange", 5))
        cv.px(lx + 1, 22 + dy, c("yellow", 4))
        # Right '<' pointing inward
        rx = 37 - (4 - ad)
        cv.px(rx + 1, 22 + dy, c("orange", 2))
        cv.px(rx, 22 + dy, c("orange", 5))
        cv.px(rx - 1, 22 + dy, c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w01-rf-vent.png — 48x32 (3x2, Class A)
#    Heavy box-shaped metallic rooftop exhaust blower with louvered grille
# ---------------------------------------------------------------------------
def gen_vent() -> Canvas:
    cv = Canvas(48, 32)
    OUT = c("kuro", 0)

    # Bottom-right opaque ground shadow
    cv.rect(5, 29, 45, 30, OUT)
    cv.vline(45, 18, 29, OUT)

    # Strict Class A rectangular metallic blower housing (x=3..43, y=3..28)
    cv.rect(3, 3, 44, 28, OUT)

    # 10px deep 3/4 Top Plane (y=4..13) — brushed stainless steel
    cv.rect(4, 4, 43, 13, c("steel", 4))
    cv.hline(4, 43, 4, c("steel", 6))
    cv.vline(4, 4, 13, c("steel", 5))
    cv.rect(5, 5, 26, 12, c("steel", 5))
    cv.vline(28, 4, 13, c("steel", 2))
    cv.vline(29, 4, 13, c("steel", 5))

    # Top blower motor access hatch (x=7..24, y=6..11)
    cv.frame(7, 6, 24, 11, c("steel", 2))
    cv.rect(8, 7, 23, 10, c("steel", 5))
    cv.hline(8, 23, 7, c("coolwhite", 4))
    for bx in (9, 15, 22):
        cv.px(bx, 8, c("steel", 3))
        cv.px(bx, 9, c("coolwhite", 5))
    # Yellow caution sticker on hatch
    cv.rect(18, 8, 21, 9, c("yellow", 4))
    cv.px(19, 8, c("orange", 3))

    # Top right duct collar & cyan airflow pressure sensor (x=31..41, y=6..11)
    cv.rect(31, 6, 41, 11, c("kuro", 2))
    cv.frame(31, 6, 41, 11, c("steel", 3))
    cv.hline(32, 40, 7, c("steel", 5))
    cv.rect(33, 8, 39, 10, c("kuro", 1))
    cv.hline(34, 37, 9, c("teal", 4))
    cv.px(35, 9, c("glass", 6))

    # Crisp 1px overhanging stainless front lip (y=14) + 1px under-shadow (y=15)
    cv.hline(4, 43, 14, c("steel", 6))
    cv.hline(4, 24, 14, c("coolwhite", 4))
    cv.hline(4, 43, 15, OUT)

    # Vertical Front Elevation (y=16..27)
    cv.rect(4, 16, 43, 27, c("steel", 3))
    cv.rect(4, 16, 19, 27, c("steel", 4))
    cv.vline(20, 16, 27, c("steel", 2))
    cv.vline(35, 16, 27, c("steel", 1))

    # Twin Recessed Louvered Exhaust Grilles (x=6..18 and x=22..33, y=17..25)
    for gx0, gx1 in ((6, 18), (22, 33)):
        cv.rect(gx0, 17, gx1, 26, OUT)
        cv.frame(gx0, 17, gx1, 26, c("steel", 2))
        for ly in (18, 20, 22, 24):
            cv.hline(gx0 + 1, gx1 - 1, ly, c("steel", 5))
            cv.hline(gx0 + 1, gx1 - 1, ly + 1, OUT)
        # Subtle dark fan hub hint behind louvers
        midx = (gx0 + gx1) // 2
        cv.px(midx, 21, c("kuro", 2))
        cv.px(midx, 23, c("kuro", 2))

    # Right Electrical Disconnect & Telemetry Box (x=36..42, y=17..26)
    cv.rect(36, 17, 42, 26, c("kuro", 2))
    cv.frame(36, 17, 42, 26, c("kuro", 4))
    cv.rect(38, 18, 40, 20, c("teal", 3))
    cv.px(38, 19, c("glass", 6))
    cv.px(39, 19, c("teal", 5))
    cv.px(38, 22, c("red", 4))
    cv.px(39, 22, c("red", 5))
    cv.rect(38, 24, 40, 25, c("yellow", 4))

    # Heavy rubber-isolated steel skid feet (y=28..30)
    for fx0, fx1 in ((5, 10), (21, 26), (37, 42)):
        cv.rect(fx0, 28, fx1, 29, c("kuro", 2))
        cv.hline(fx0 + 1, fx1 - 1, 28, c("steel", 4))
        cv.hline(fx0, fx1, 30, OUT)

    return cv


# ---------------------------------------------------------------------------
# 5. cp-w01-rf-solar.png — 48x32 (3x2, Class A)
#    Tilted dark-blue photovoltaic solar panel bank mounted on aluminum struts
# ---------------------------------------------------------------------------
def gen_solar() -> Canvas:
    cv = Canvas(48, 32)
    OUT = c("kuro", 0)

    # Ground shadow & mounting ballast rails
    cv.rect(4, 29, 45, 30, OUT)
    cv.rect(4, 27, 43, 28, c("kuro", 3))
    cv.hline(5, 42, 27, c("steel", 4))

    # Under-array cavity + 4 aluminum support struts + central micro-inverter
    cv.rect(5, 23, 42, 26, c("kuro", 1))
    for sx in (6, 17, 29, 40):
        cv.rect(sx, 23, sx + 2, 28, OUT)
        cv.vline(sx + 1, 23, 28, c("steel", 5))
        cv.px(sx + 1, 27, c("steel", 6))

    # Cyber MPPT micro-inverter & HV conduit under center panel (x=20..27, y=23..27)
    cv.rect(20, 23, 27, 27, OUT)
    cv.rect(21, 24, 26, 26, c("kuro", 3))
    cv.px(22, 25, c("teal", 5))
    cv.px(23, 25, c("glass", 6))
    cv.hline(24, 26, 25, c("orange", 4))

    # Strict orthographic 3-panel aluminum frame (x=3..44, y=3..22 — vertical sides!)
    cv.rect(3, 3, 44, 22, OUT)

    # 3px 3/4 Top edge of tilted aluminum header rail (y=4..5)
    cv.hline(4, 43, 4, c("steel", 6))
    cv.hline(4, 26, 4, c("coolwhite", 4))
    cv.hline(4, 43, 5, c("steel", 4))
    for bx in (7, 17, 30, 40):
        cv.rect(bx, 3, bx + 1, 4, c("steel", 5))

    # Left/right outer aluminum bezel rails + inter-panel mullions
    cv.vline(4, 5, 21, c("steel", 5))
    cv.vline(43, 5, 21, c("steel", 3))

    # 3 Tilted Dark-Blue Photovoltaic Modules: (5..16), (18..29), (31..42), y=6..20
    modules = [(5, 16), (18, 29), (31, 42)]
    for mx0, mx1 in modules:
        for y in range(6, 21):
            for x in range(mx0, mx1 + 1):
                # Base dark-blue silicon gradient (top deeper navy, lower richer blue)
                if y < 9:
                    col = c("navy", 1)
                elif y < 15:
                    col = c("blue", 1)
                else:
                    col = c("blue", 2)
                # Diagonal sky specular band across glossy tempered glass
                diag = (x - mx0) + (y - 6)
                if diag in (9, 10, 11):
                    col = c("blue", 4)
                elif diag == 12:
                    col = c("glass", 5)
                elif diag in (5, 6):
                    col = c("blue", 3)
                cv.px(x, y, col)

        # Monocrystalline cell grid seams & silver busbars
        for gy in (9, 13, 17):
            cv.hline(mx0, mx1, gy, c("navy", 0))
        for gx in (mx0 + 3, mx0 + 7):
            cv.vline(gx, 6, 20, c("blue", 3))
            for gy in (9, 13, 17):
                cv.px(gx, gy, c("glass", 5))  # silver cell interconnect diamond

    # Aluminum mullions between modules (x=17 and x=30)
    for mux in (17, 30):
        cv.vline(mux, 5, 21, c("steel", 5))
        cv.px(mux, 8, c("coolwhite", 5))
        cv.px(mux, 18, c("coolwhite", 5))

    # Front lower aluminum frame lip (y=21) + crisp 1px dark under-edge (y=22)
    cv.hline(4, 43, 21, c("steel", 6))
    cv.hline(4, 24, 21, c("coolwhite", 4))
    cv.hline(3, 44, 22, OUT)

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w01-rf-tank.png — 48x48 (3x3, Class A)
#    Elevated cylindrical steel rooftop water tank on sturdy cross-braced legs
# ---------------------------------------------------------------------------
def gen_tank() -> Canvas:
    cv = Canvas(48, 48)
    OUT = c("kuro", 0)

    # Ground contact shadow
    cv.ellipse_fill(25.0, 44.5, 16.5, 2.5, OUT)

    # Rear legs (higher & darker in 3/4 depth) + rear cross-bracing
    for lx in (13, 32):
        cv.rect(lx, 29, lx + 2, 41, OUT)
        cv.vline(lx + 1, 29, 40, c("kuro", 2))
        cv.rect(lx - 1, 41, lx + 3, 42, c("kuro", 2))
    cv.line(14, 31, 33, 40, c("kuro", 2))
    cv.line(33, 31, 14, 40, c("kuro", 2))

    # Central bottom discharge riser pipe + red shutoff valve handwheel
    cv.rect(22, 31, 25, 43, OUT)
    cv.vline(23, 31, 42, c("steel", 4))
    cv.vline(24, 31, 42, c("kawara", 2))
    cv.rect(25, 36, 28, 39, c("red", 2))
    cv.rect(26, 36, 28, 38, c("red", 4))
    cv.px(27, 36, c("red", 5))

    # Front cross-braced steel legs (x=8..11 and x=36..39, y=28..44)
    cv.line(11, 32, 36, 42, c("steel", 3))
    cv.line(11, 33, 36, 43, OUT)
    cv.line(36, 32, 11, 42, c("steel", 4))
    cv.line(36, 33, 11, 43, OUT)
    cv.hline(11, 36, 37, c("kuro", 3))

    for lx, lit in ((8, True), (36, False)):
        cv.rect(lx, 28, lx + 3, 44, OUT)
        cv.vline(lx + 1, 28, 43, c("steel", 5) if lit else c("steel", 4))
        cv.vline(lx + 2, 28, 43, c("steel", 3) if lit else c("kuro", 3))
        cv.rect(lx - 1, 43, lx + 4, 45, OUT)
        cv.hline(lx, lx + 3, 44, c("steel", 4))

    # Cylindrical Tank Body (x=7..40, y=8..31)
    def cyl_col(x: int) -> RGBA:
        if x <= 9:
            return c("kawara", 2)
        if x <= 12:
            return c("steel", 4)
        if x <= 17:
            return c("steel", 6)
        if x <= 21:
            return c("steel", 5)
        if x <= 27:
            return c("steel", 4)
        if x <= 32:
            return c("kawara", 3)
        if x <= 36:
            return c("kawara", 2)
        return c("kuro", 2)

    # Elliptical bottom tank chime (cx=23.5, cy=28.0, rx=16.5, ry=4.2)
    for y in range(25, 34):
        for x in range(7, 41):
            nx = (x - 23.5) / 16.5
            ny = (y - 28.0) / 4.2
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                cv.px(x, y, c("kuro", 2) if ny > 0.55 else cyl_col(x))
            elif r2 <= 1.16 and y >= 28:
                cv.px(x, y, OUT)

    # Vertical cylinder drum walls (y=8..28)
    for y in range(8, 29):
        cv.px(7, y, OUT)
        cv.px(40, y, OUT)
        for x in range(8, 40):
            cv.px(x, y, cyl_col(x))

    # Two curved 3/4 horizontal steel reinforcement hoops across front
    for hcy in (16.5, 22.5):
        for x in range(8, 40):
            nx = (x - 23.5) / 16.5
            yy = int(round(hcy + 2.6 * (1.0 - nx * nx) ** 0.5))
            cv.px(x, yy - 1, c("steel", 5) if x < 26 else c("steel", 3))
            cv.px(x, yy, c("kuro", 2))
            if x % 4 == 0:
                cv.px(x, yy - 1, c("coolwhite", 5))

    # 3/4 Elliptical Domed Top Cap (cx=23.5, cy=8.0, rx=16.5, ry=5.8 -> 11px tall!)
    for y in range(2, 15):
        for x in range(7, 41):
            nx = (x - 23.5) / 16.5
            ny = (y - 8.0) / 5.8
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                val = nx * 0.55 + ny * 0.55
                if val < -0.35:
                    col = c("coolwhite", 4)
                elif val < 0.05:
                    col = c("steel", 6)
                elif val < 0.42:
                    col = c("steel", 5)
                else:
                    col = c("steel", 4)
                cv.px(x, y, col)
            elif r2 <= 1.17 and y <= 9:
                cv.px(x, y, OUT)

    # Front bolted chime seam along bottom of top dome
    for x in range(8, 40):
        nx = (x - 23.5) / 16.5
        yy = int(round(8.0 + 5.6 * (max(0.0, 1.0 - nx * nx)) ** 0.5))
        cv.px(x, yy, c("steel", 6) if x < 26 else c("steel", 4))
        cv.px(x, yy + 1, c("kuro", 2))

    # Top inspection manhole hatch + cyan telemetry sensor pod
    cv.ellipse_fill(20.0, 6.5, 4.2, 2.1, c("kuro", 2))
    cv.ellipse_fill(20.0, 6.0, 3.6, 1.7, c("steel", 6))
    cv.px(20, 6, c("kuro", 3))

    cv.rect(29, 4, 33, 8, OUT)
    cv.rect(30, 5, 32, 7, c("teal", 4))
    cv.px(30, 5, c("glass", 6))

    # Glowing Cyan Sight-Glass Water Level Gauge (x=13..15, y=15..27)
    cv.rect(13, 15, 15, 27, OUT)
    cv.px(14, 16, c("glass", 1))
    cv.vline(14, 17, 26, c("teal", 4))
    cv.px(14, 17, c("glass", 6))
    cv.px(14, 18, c("teal", 5))

    # Industrial Amber Hazard / Pressure Placard (x=19..26, y=19..21)
    cv.rect(19, 19, 26, 21, OUT)
    cv.hazard_bar(20, 20, 25, 20, c("orange", 4), c("yellow", 4), 2)

    # Right-front steel maintenance ladder (x=30..34, y=11..44)
    cv.vline(30, 11, 44, c("steel", 5))
    cv.vline(31, 11, 44, OUT)
    cv.vline(34, 11, 44, c("steel", 4))
    cv.vline(35, 11, 44, OUT)
    for ry in range(13, 44, 3):
        cv.hline(31, 33, ry, c("steel", 5))
        cv.hline(31, 33, ry + 1, OUT)

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w01-rf-hydro.png — 48x32 (3x2, Class A)
#    Sleek urban rooftop planter box under purple-white grow-light bar with lush herbs
# ---------------------------------------------------------------------------
def gen_hydro() -> Canvas:
    cv = Canvas(48, 32)
    OUT = c("kuro", 0)

    # Ground shadow
    cv.rect(5, 29, 45, 30, OUT)

    # Lower Planter Trough & Hydroponic Reservoir Box (x=4..43, y=11..29)
    cv.rect(4, 11, 43, 29, OUT)
    # 8px deep 3/4 planter bed opening (y=12..18)
    cv.rect(5, 12, 42, 18, c("kuro", 3))
    cv.hline(5, 42, 12, c("steel", 5))
    cv.rect(7, 13, 40, 18, c("soil", 0))

    # Lush clustered culinary herbs rising in 3 rows inside trough (x=7..40, y=8..18)
    tufts = [
        (10, 13, "foliage"),
        (16, 12, "green"),
        (22, 13, "foliage"),
        (28, 12, "green"),
        (34, 13, "foliage"),
        (38, 14, "green"),
        (13, 15, "green"),
        (19, 15, "foliage"),
        (25, 15, "green"),
        (31, 15, "foliage"),
        (36, 16, "foliage"),
    ]
    for tx, ty, ramp in tufts:
        cv.ellipse_fill(tx, ty + 1, 3.3, 2.5, c(ramp, 1))
        cv.ellipse_fill(tx, ty, 2.7, 2.1, c(ramp, 3))
        cv.rect(tx - 1, ty - 1, tx + 1, ty, c(ramp, 4))
        cv.px(tx - 1, ty - 1, c(ramp, 5))
        cv.px(tx, ty - 2, c("pink", 4))  # purple-pink grow-light kiss on top leaf tips!
        cv.px(tx + 1, ty, c(ramp, 2))

    # Smoked-glass front wind guard lip (y=16..18, x=7..40)
    cv.hline(7, 40, 17, c("glass", 4))
    cv.hline(7, 40, 18, c("glass", 2))
    for gx in (11, 12, 23, 24, 35, 36):
        cv.px(gx, 17, c("glass", 6))
    # Stainless corner glass clips
    cv.rect(7, 16, 8, 18, c("steel", 5))
    cv.rect(39, 16, 40, 18, c("steel", 5))

    # Stainless collar lip (y=19) + 1px shadow (y=20) + Reservoir Front (y=21..28)
    cv.hline(5, 42, 19, c("steel", 5))
    cv.hline(5, 24, 19, c("steel", 6))
    cv.hline(5, 42, 20, OUT)
    cv.rect(5, 21, 42, 28, c("kuro", 2))
    cv.rect(5, 21, 14, 28, c("kuro", 3))

    # Glowing Cyan Nutrient Solution Sight Window (x=8..24, y=23..26)
    cv.rect(8, 22, 25, 27, OUT)
    cv.rect(9, 23, 24, 26, c("teal", 3))
    cv.hline(9, 24, 23, c("glass", 5))
    for bx in (11, 15, 20, 22):
        cv.px(bx, 24, c("glass", 6))
        cv.px(bx + 1, 25, c("teal", 5))

    # Right Hydroponic pH/EC Controller Module (x=28..39, y=22..27)
    cv.rect(28, 22, 39, 27, OUT)
    cv.rect(29, 23, 38, 26, c("kawara", 2))
    cv.px(30, 24, c("pink", 5))
    cv.px(31, 24, c("pink", 4))
    cv.px(33, 24, c("teal", 5))
    cv.rect(36, 24, 37, 25, c("steel", 5))

    # Leveling feet
    cv.rect(6, 28, 10, 29, c("steel", 3))
    cv.rect(37, 28, 41, 29, c("steel", 3))

    # Overhead Gantry Posts + Purple-White LED Grow-Light Bar (x=5..42, y=2..19)
    for px0 in (5, 41):
        cv.rect(px0, 3, px0 + 1, 18, OUT)
        cv.vline(px0, 3, 18, c("steel", 4))

    cv.rect(5, 2, 42, 6, OUT)
    # 3px 3/4 top heatsink canopy (y=2..4)
    cv.hline(6, 41, 2, c("steel", 6))
    cv.hline(6, 41, 3, c("kuro", 4))
    for fx in range(8, 40, 3):
        cv.px(fx, 3, c("steel", 5))
    # Glowing Purple-White LED Emitter Strip (y=5)
    for lx in range(7, 41):
        if lx % 3 == 0:
            cv.px(lx, 5, c("white", 6))
        elif lx % 3 == 1:
            cv.px(lx, 5, c("pink", 5))
        else:
            cv.px(lx, 5, c("pink", 4))
    cv.hline(7, 40, 4, c("pink", 3))

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w01-rf-rail.png — 48x16 (3x1, Class A)
#    Modern smoked-glass rooftop balustrade with stainless posts and cyan strip
# ---------------------------------------------------------------------------
def gen_rail() -> Canvas:
    cv = Canvas(48, 16)
    OUT = c("kuro", 0)

    # Rooftop contact shadow along bottom (y=14..15)
    cv.hline(0, 47, 14, OUT)
    cv.hline(2, 47, 15, OUT)

    # Top Stainless Handrail (3/4 top surface y=1..3) + Continuous Neon Cyan Strip (y=4)
    cv.hline(0, 47, 1, OUT)
    cv.hline(0, 47, 2, c("steel", 6))
    for hx in range(2, 46, 8):
        cv.hline(hx, hx + 3, 2, c("coolwhite", 4))
    cv.hline(0, 47, 3, c("steel", 4))
    cv.hline(0, 47, 4, c("teal", 4))
    for cx_led in range(1, 47, 4):
        cv.px(cx_led, 4, c("glass", 6))
        cv.px(cx_led + 1, 4, c("teal", 5))

    # Bottom stainless curb shoe rail (y=12..13)
    cv.hline(0, 47, 12, c("steel", 4))
    cv.hline(0, 47, 13, c("kuro", 2))

    # 3 Smoked-Glass Balustrade Bays: (4..14), (18..29), (33..43), y=5..11
    bays = [(4, 14), (18, 29), (33, 43)]
    for bx0, bx1 in bays:
        cv.rect(bx0, 5, bx1, 11, c("glass", 1))
        # Cyan top bounce into glass
        cv.hline(bx0, bx1, 5, c("glass", 3))
        cv.hline(bx0, bx1, 11, c("glass", 0))
        # Crisp diagonal glass specular streaks
        cv.line(bx0 + 2, 10, bx0 + 6, 6, c("glass", 4))
        cv.line(bx0 + 3, 10, bx0 + 7, 6, c("glass", 5))
        cv.px(bx0 + 6, 6, c("glass", 6))
        cv.line(bx0 + 7, 10, bx0 + 9, 8, c("glass", 3))
        # Chrome glass clamps on left/right
        for cy_cl in (6, 10):
            cv.px(bx0, cy_cl, c("steel", 5))
            cv.px(bx1, cy_cl, c("steel", 4))

    # Side edge glass continuations (x=0 and x=47) so horizontal tiling connects seamlessly
    cv.vline(0, 5, 11, c("glass", 1))
    cv.vline(47, 5, 11, c("glass", 1))

    # 4 Sturdy Brushed-Stainless Stanchion Posts: x=(1..3), (15..17), (30..32), (44..46)
    for px0 in (1, 15, 30, 44):
        cv.rect(px0, 1, px0 + 2, 14, OUT)
        # 3/4 post top cap
        cv.hline(px0, px0 + 2, 1, OUT)
        cv.hline(px0, px0 + 2, 2, c("coolwhite", 4))
        cv.hline(px0, px0 + 2, 3, c("steel", 5))
        # Neon cyan wrap collar
        cv.px(px0, 4, c("glass", 6))
        cv.px(px0 + 1, 4, c("teal", 5))
        cv.px(px0 + 2, 4, c("teal", 3))
        # Vertical stainless shaft
        cv.vline(px0, 5, 12, c("steel", 5))
        cv.vline(px0 + 1, 5, 12, c("steel", 4))
        cv.vline(px0 + 2, 5, 12, c("kuro", 3))
        # Bolted 3/4 base shoe flange
        cv.rect(px0 - 1 if px0 > 1 else px0, 12, min(46, px0 + 3), 13, c("steel", 4))
        cv.px(px0, 12, c("steel", 6))

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w01-rf-chill.png — 48x32 (3x2, Class A)
#    Weatherproof charcoal rooftop lounge bench beside a glowing ethanol fire table
# ---------------------------------------------------------------------------
def gen_chill() -> Canvas:
    cv = Canvas(48, 32)
    OUT = c("kuro", 0)

    # --- LEFT: Weatherproof Charcoal Rooftop Lounge Sofa Bench (x=2..27, y=4..29) ---
    cv.rect(3, 28, 28, 30, OUT)
    cv.rect(2, 4, 27, 27, OUT)

    # Backrest 3/4 Top Plane (y=5..8, 4px deep) + front crease + backrest face (y=9..12)
    cv.rect(3, 5, 26, 8, c("asphalt", 4))
    cv.hline(3, 26, 5, c("pavement", 4))
    cv.vline(14, 5, 12, c("asphalt", 2))
    cv.vline(15, 5, 12, c("asphalt", 5))
    cv.hline(3, 26, 9, c("asphalt", 3))
    cv.rect(6, 10, 23, 13, c("asphalt", 2))

    # Left & Right Anodized Gunmetal Armrests (x=2..5 and x=24..27, y=9..26)
    for ax0, lit in ((2, True), (24, False)):
        cv.rect(ax0, 9, ax0 + 3, 26, OUT)
        # 5px 3/4 armrest top plane (y=10..14)
        cv.rect(ax0 + 1, 10, ax0 + 2, 14, c("kuro", 5) if lit else c("kuro", 4))
        cv.px(ax0 + 1, 10, c("steel", 5))
        # Tiny cyan accent pip on front lip of armrest
        cv.px(ax0 + 1, 15, c("teal", 5))
        cv.px(ax0 + 2, 15, c("teal", 4))
        # Vertical armrest front
        cv.rect(ax0 + 1, 16, ax0 + 2, 25, c("kuro", 3) if lit else c("kuro", 2))

    # Deep 3/4 Lounge Seat Cushions (x=6..23, y=13..20 — 8px deep!)
    cv.rect(6, 13, 23, 19, c("asphalt", 3))
    cv.hline(6, 23, 13, c("asphalt", 2))
    cv.rect(6, 14, 13, 18, c("asphalt", 4))
    cv.rect(16, 14, 23, 18, c("asphalt", 3))
    cv.vline(14, 13, 22, c("asphalt", 1))
    cv.vline(15, 13, 22, c("asphalt", 4))
    # Front cushion bullnose (y=19..22)
    cv.hline(6, 23, 19, c("pavement", 3))
    cv.rect(6, 20, 23, 22, c("asphalt", 2))

    # Cyber-magenta weatherproof accent pillow nestled in left corner (x=6..11, y=10..15)
    cv.rect(6, 10, 11, 15, c("pink", 1))
    cv.rect(7, 11, 10, 14, c("pink", 3))
    cv.hline(7, 9, 11, c("pink", 5))
    cv.px(7, 12, c("pink", 4))

    # Recessed steel base frame + warm amber underglow + legs (y=23..28)
    cv.rect(3, 23, 26, 25, c("kuro", 2))
    cv.hline(4, 25, 23, c("steel", 3))
    cv.hline(6, 23, 26, c("orange", 4))
    for ux in range(8, 22, 3):
        cv.px(ux, 26, c("yellow", 4))
    cv.rect(3, 26, 5, 28, c("steel", 4))
    cv.rect(24, 26, 26, 28, c("steel", 3))

    # --- RIGHT: Glowing Ethanol Fire Table (x=29..45, y=7..29) ---
    cv.rect(30, 28, 46, 30, OUT)
    cv.rect(29, 12, 45, 28, OUT)

    # 7px deep 3/4 Table Top Plane (y=13..19, x=30..44)
    cv.rect(30, 13, 44, 19, c("kuro", 4))
    cv.hline(30, 44, 13, c("steel", 4))
    cv.vline(30, 13, 19, c("steel", 4))
    # Warm firelight bounce on table top around burner trough
    cv.rect(32, 14, 42, 18, c("cha", 4))
    cv.rect(33, 15, 41, 17, c("kuro", 1))
    cv.hline(34, 40, 16, c("orange", 3))

    # Smoked-glass wind-collar corner posts around burner
    cv.vline(32, 12, 18, c("glass", 5))
    cv.vline(42, 12, 18, c("glass", 4))
    cv.hline(32, 42, 18, c("glass", 5))

    # Dancing Ethanol Flames rising above burner (x=34..40, y=6..16)
    flame_cols = [
        (34, 12, 15),
        (35, 9, 16),
        (36, 7, 16),
        (37, 10, 16),
        (38, 8, 16),
        (39, 10, 16),
        (40, 12, 15),
    ]
    for fx, fy0, fy1 in flame_cols:
        for fy in range(fy0, fy1 + 1):
            t = (fy - fy0) / max(1, (fy1 - fy0))
            if t < 0.22:
                cv.px(fx, fy, c("red", 4))
            elif t < 0.50:
                cv.px(fx, fy, c("orange", 4))
            elif t < 0.78:
                cv.px(fx, fy, c("orange", 5))
            else:
                cv.px(fx, fy, c("yellow", 5))
    cv.px(36, 15, c("white", 6))
    cv.px(38, 15, c("white", 6))
    cv.px(37, 16, c("white", 6))
    cv.px(36, 6, c("orange", 3))
    cv.px(38, 7, c("red", 4))

    # Fire Table Front Lip (y=20) + Shadow (y=21) + Vertical Pedestal (y=22..27)
    cv.hline(30, 44, 20, c("steel", 4))
    cv.hline(34, 40, 20, c("orange", 4))
    cv.hline(30, 44, 21, OUT)
    cv.rect(30, 22, 44, 27, c("kuro", 2))
    cv.vline(30, 22, 27, c("kuro", 3))
    cv.frame(32, 23, 42, 26, c("kuro", 1))
    cv.px(40, 24, c("orange", 5))
    cv.px(40, 25, c("orange", 3))

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w01-rf-hatch.png — 32x32 (2x2, Class A)
#     Heavy sloped steel rooftop access bulkhead door with yellow safety handle
# ---------------------------------------------------------------------------
def gen_hatch() -> Canvas:
    cv = Canvas(32, 32)
    OUT = c("kuro", 0)

    # Ground contact shadow
    cv.rect(4, 29, 29, 30, OUT)
    cv.vline(29, 10, 29, OUT)

    # Strict Class A rectangular rooftop bulkhead curb & sloped door (x=3..28, y=3..28)
    cv.rect(3, 3, 28, 28, OUT)

    # 4px flat 3/4 Upper Rear Curb Header Cap (y=4..7)
    cv.rect(4, 4, 27, 7, c("steel", 4))
    cv.hline(4, 27, 4, c("steel", 6))
    cv.vline(4, 4, 7, c("steel", 5))
    cv.hline(4, 27, 7, c("kuro", 2))

    # Twin heavy spring-assist armored hinges (x=7..10 and x=21..24, y=4..9)
    for hx0 in (7, 21):
        cv.rect(hx0, 4, hx0 + 3, 9, OUT)
        cv.rect(hx0 + 1, 5, hx0 + 2, 8, c("steel", 5))
        cv.px(hx0 + 1, 5, c("coolwhite", 5))
        cv.px(hx0 + 2, 7, c("steel", 3))

    # Cyan electronic access lock indicator on header
    cv.rect(14, 5, 17, 6, c("teal", 4))
    cv.px(15, 5, c("glass", 6))

    # Heavy Sloped Steel Access Door Leaf (x=4..27, y=8..20 — 13px deep 3/4 leaf)
    cv.rect(4, 8, 27, 20, c("kuro", 1))  # weatherstrip perimeter gasket
    cv.rect(5, 9, 26, 19, c("kawara", 3))
    cv.hline(5, 26, 9, c("steel", 5))
    cv.vline(5, 9, 19, c("steel", 5))
    cv.rect(6, 10, 16, 14, c("kawara", 4))
    cv.vline(26, 9, 19, c("kawara", 2))

    # Pressed structural stiffening ribs across steel door
    for ry in (11, 13):
        cv.hline(8, 23, ry, c("steel", 5))
        cv.hline(8, 23, ry + 1, c("kawara", 2))

    # Left hazard chevron warning plate (x=7..13, y=16..18)
    cv.frame(6, 15, 14, 19, c("kuro", 2))
    cv.hazard_bar(7, 16, 13, 18, c("yellow", 4), c("kuro", 1), 4)

    # Prominent Yellow Safety Handle & Rotary Latch (x=18..24, y=15..19)
    cv.rect(18, 15, 24, 19, OUT)
    cv.rect(18, 15, 23, 18, c("yellow", 4))
    cv.hline(18, 22, 15, c("yellow", 5))
    cv.px(18, 16, c("yellow", 5))
    cv.rect(20, 16, 21, 17, OUT)  # D-ring grip opening
    cv.px(23, 16, c("orange", 4))

    # Overhanging Door Front Flange (y=21) + Drip Shadow (y=22)
    cv.hline(4, 27, 21, c("steel", 6))
    cv.hline(4, 16, 21, c("coolwhite", 4))
    cv.hline(4, 27, 22, OUT)

    # Raised Rooftop Steel/Concrete Coaming Front Wall (y=23..28)
    cv.rect(4, 23, 27, 27, c("kuro", 2))
    cv.rect(4, 23, 12, 27, c("kuro", 3))
    # Corner bolted anchor gussets + safety base flange
    cv.rect(4, 26, 7, 28, c("steel", 4))
    cv.rect(24, 26, 27, 28, c("steel", 3))
    cv.px(5, 27, c("steel", 6))
    cv.px(26, 27, c("steel", 5))
    cv.hazard_bar(9, 27, 22, 28, c("yellow", 3), c("kuro", 1), 4)

    return cv


ITEMS: list[tuple[str, int, int, Callable[[], Canvas]]] = [
    ("cp-w01-rf-dish.png", 48, 48, gen_dish),
    ("cp-w01-rf-tower.png", 32, 64, gen_tower),
    ("cp-w01-rf-pad.png", 48, 48, gen_pad),
    ("cp-w01-rf-vent.png", 48, 32, gen_vent),
    ("cp-w01-rf-solar.png", 48, 32, gen_solar),
    ("cp-w01-rf-tank.png", 48, 48, gen_tank),
    ("cp-w01-rf-hydro.png", 48, 32, gen_hydro),
    ("cp-w01-rf-rail.png", 48, 16, gen_rail),
    ("cp-w01-rf-chill.png", 48, 32, gen_chill),
    ("cp-w01-rf-hatch.png", 32, 32, gen_hatch),
]


def build_preview_4x(paths: list[Path], out_path: Path) -> Path:
    """Build 5x2 grid contact sheet with 4x NEAREST main sprite + 1x native inset."""
    cols, rows = 5, 2
    cell_w, cell_h = 244, 304
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(paths):
        col_i, row_i = idx % cols, idx // cols
        x0, y0 = col_i * cell_w, row_i * cell_h
        # Stage box with subtle checker pattern
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(36, 34, 52, 255), outline=(74, 72, 102, 255))
        for cy in range(sy0 + 2, sy1 - 1, 12):
            for cx in range(sx0 + 2, sx1 - 1, 12):
                if ((cx // 12) + (cy // 12)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(sx1 - 2, cx + 11), min(sy1 - 2, cy + 11)],
                        fill=(42, 40, 60, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(228, 232, 244, 255))

        # 4x NEAREST main render
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x native inset box in top-right corner of cell
        ix1, iy0 = sx1 - 6, sy0 + 6
        ix0, iy1 = ix1 - (w + 8), iy0 + (h + 8)
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(26, 24, 38, 255), outline=(98, 104, 136, 255))
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    return out_path


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for fname, exp_w, exp_h, fn in ITEMS:
        cv = fn()
        if (cv.w, cv.h) != (exp_w, exp_h):
            raise RuntimeError(f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}")
        out = cv.save(PIECES_DIR / fname)
        written.append(out)
        print(f"Wrote {out.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    preview = build_preview_4x(written, BATCH_DIR / "preview_4x.png")
    print(f"Wrote {preview.relative_to(REPO_ROOT)} ({len(written)} items, 5x2 4x+1x)")


if __name__ == "__main__":
    main()
