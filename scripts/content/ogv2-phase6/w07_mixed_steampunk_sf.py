#!/usr/bin/env python3
"""OGv2 Phase 6 Worker 07: 4 Victorian-Steampunk Props + 2 Sci-Fi Colony Storefronts.

Pure 1-pass procedural pixel-art generator locked strictly to fable-city.json
with binary alpha (0/255), zero pure black (#000000), zero English letters,
and clear 3/4 top planes.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


class Canvas:
    """Strict integer-coordinate RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.buf[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.buf[y][x] = c

    def chamfer_rect(
        self, x0: int, y0: int, x1: int, y1: int, cut: int, fill: RGBA, border: RGBA | None = None
    ) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            lx = x0 + inset
            rx = x1 - inset
            if lx <= rx:
                self.hline(lx, rx, y, fill)
                if border is not None:
                    if y == y0 or y == y1:
                        self.hline(lx, rx, y, border)
                    else:
                        self.px(lx, y, border)
                        self.px(rx, y, border)
                        if dy < cut:
                            self.px(lx + 1, y, border) if lx + 1 <= rx else None

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. sp-ogv2-brass-horn-gramophone.png (32x32, 2x2 tiles)
# ---------------------------------------------------------------------------
def build_gramophone() -> Canvas:
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    wh = R["white"]

    # Ground contact shadow (bottom-right weighted)
    cv.ellipse_fill(16.5, 29.5, 11.0, 1.8, kr[0])
    cv.hline(7, 25, 30, kr[0])

    # Carved mahogany bracket feet
    for fx in (6, 21):
        cv.rect(fx, 28, fx + 2, 30, dw[1])
        cv.px(fx + 1, 28, fw[1])
        cv.px(fx, 30, dw[0])
        cv.px(fx + 2, 30, dw[0])

    # Mahogany cabinet vertical front face (y=21..28, x=6..23)
    cv.rect(6, 21, 23, 28, dw[2])
    cv.box_outline(6, 21, 23, 28, dw[0])
    # Top molding under deck & bottom plinth rail
    cv.hline(6, 23, 21, dw[1])
    cv.hline(7, 22, 27, fw[1])
    cv.hline(7, 22, 28, dw[1])
    # Corner pilasters with warm mahogany highlights
    cv.vline(7, 22, 27, fw[2])
    cv.vline(8, 22, 27, fw[0])
    cv.vline(21, 22, 27, fw[0])
    cv.vline(22, 22, 27, dw[1])
    # Recessed brass-filigree speaker louver box (x=9..20, y=22..26)
    cv.rect(9, 22, 20, 26, dw[0])
    cv.box_outline(9, 22, 20, 26, dw[3])
    for lx in (11, 13, 15, 17, 19):
        cv.vline(lx, 23, 25, yl[2])
        cv.px(lx, 23, yl[3])
    cv.hline(10, 19, 24, yl[1])
    cv.px(14, 24, yl[4])
    cv.px(15, 24, yl[4])

    # 3/4 Top Turntable Cabinet Plane (x=5..24, y=15..20)
    cv.chamfer_rect(5, 15, 24, 20, 1, fw[2], dw[1])
    cv.hline(6, 23, 15, fw[4])
    cv.hline(6, 23, 16, fw[3])
    cv.hline(6, 23, 20, dw[1])
    cv.vline(6, 16, 19, fw[4])
    cv.vline(23, 16, 19, fw[1])
    # Brass corner brackets on top deck
    for bx, by in ((6, 15), (23, 15), (6, 19), (23, 19)):
        cv.px(bx, by, yl[4])
    # Green baize felt & spinning shellac record (3/4 ellipse on top deck)
    cv.ellipse_fill(13.5, 17.5, 5.5, 2.2, R["green"][2])
    cv.ellipse_fill(13.5, 17.3, 5.2, 1.9, kr[1])
    cv.ellipse_fill(13.5, 17.3, 4.4, 1.5, kr[0])
    # Specular diagonal vinyl sheen on spinning record
    cv.px(10, 16, st[4])
    cv.px(11, 16, st[5])
    cv.px(16, 18, st[4])
    cv.px(17, 18, st[3])
    # Crimson & gold record center label + silver spindle
    cv.hline(12, 15, 17, rd[3])
    cv.px(13, 17, yl[4])
    cv.px(14, 17, wh[5])

    # Hand crank on right side (x=24..29, y=20..25)
    cv.hline(24, 26, 24, yl[2])
    cv.px(24, 23, yl[1])
    cv.vline(26, 21, 24, yl[3])
    cv.px(26, 21, yl[4])
    cv.hline(27, 29, 21, wd[4])
    cv.hline(27, 29, 22, wd[2])
    cv.px(28, 21, wd[6])

    # Rear brass gooseneck bracket & tonearm (x=16..23, y=10..17)
    cv.rect(20, 11, 22, 15, yl[2])
    cv.vline(20, 11, 14, yl[4])
    cv.vline(22, 11, 15, yl[0])
    # Tonearm reaching onto record groove
    cv.line(20, 15, 17, 16, yl[3])
    cv.px(16, 16, yl[4])
    cv.px(16, 17, st[5])  # soundbox & needle

    # Oversized Golden-Brass Morning-Glory Horn (x=5..22, y=2..14)
    # Curved brass neck from elbow (x=21, y=11) sweeping up-right then flaring left-front
    for nx, ny, r_neck in ((21, 10, 1.4), (20, 8, 1.7), (18, 7, 2.2), (16, 7, 3.0)):
        cv.ellipse_fill(nx, ny, r_neck, r_neck, yl[2])
    # Main morning-glory bell body (tilted 3/4 left-front, mouth at x=5..17, y=2..14)
    cv.ellipse_fill(12.5, 8.0, 6.8, 6.2, yl[3])
    # Scalloped morning-glory petal lobes around rim
    petals = [
        (8.0, 4.0, 2.5, yl[4]),
        (11.5, 2.8, 2.6, yl[4]),
        (15.2, 3.8, 2.4, yl[3]),
        (6.8, 7.5, 2.6, yl[4]),
        (7.8, 11.2, 2.5, yl[3]),
        (11.5, 12.6, 2.5, og[3]),
        (15.2, 11.4, 2.3, og[2]),
    ]
    for px_c, py_c, pr, pc in petals:
        cv.ellipse_fill(px_c, py_c, pr, pr, pc)

    # Horn dark outer contour (brass darkest ramp, zero #000000)
    for y in range(1, 15):
        for x in range(4, 23):
            if cv.buf[y][x] == TRANSPARENT:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 32 and 0 <= ny < 32 and cv.buf[ny][nx] in (
                        yl[2], yl[3], yl[4], og[2], og[3]
                    ):
                        cv.buf[y][x] = yl[0]
                        break
    # Clean up temporary contour scan by re-stamping crisp interior shading & fluted ribs
    cv.ellipse_fill(11.5, 8.0, 5.2, 4.8, yl[3])
    cv.ellipse_fill(11.0, 7.5, 4.2, 3.8, yl[4])
    # Lower warm copper-brass bounce shadow inside bell
    cv.ellipse_fill(12.2, 10.2, 4.0, 2.4, og[3])
    cv.ellipse_fill(13.2, 9.2, 2.8, 2.2, og[2])
    # Deep acoustic throat shadow inside horn
    cv.ellipse_fill(13.8, 8.2, 2.0, 1.8, yl[1])
    cv.ellipse_fill(14.2, 8.3, 1.2, 1.1, dw[1])

    # Morning-glory radiating petal highlight ribs & gleaming top-left rim
    cv.line(13, 7, 8, 3, yl[5])
    cv.line(13, 7, 12, 2, yl[5])
    cv.line(12, 8, 6, 7, yl[5])
    cv.line(13, 9, 8, 12, yl[4])
    cv.line(14, 9, 12, 13, yl[3])
    cv.px(9, 3, wh[6])
    cv.px(10, 2, wh[6])
    cv.px(7, 5, yl[5])
    cv.px(6, 6, yl[5])
    # Neck specular & brass collar ring
    cv.line(18, 6, 21, 9, yl[4])
    cv.px(19, 7, yl[5])
    cv.hline(20, 22, 11, og[3])
    cv.px(20, 11, yl[5])

    return cv


# ---------------------------------------------------------------------------
# 2. sp-ogv2-copper-tap-bar.png (64x32, 4x2 tiles)
# ---------------------------------------------------------------------------
def build_copper_tap_bar() -> Canvas:
    cv = Canvas(64, 32)
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    kr = R["kuro"]
    st = R["steel"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    gn = R["green"]

    # Ground contact shadow
    cv.rect(3, 29, 61, 31, kr[0])
    cv.px(3, 31, TRANSPARENT)
    cv.px(61, 31, TRANSPARENT)

    # Dark mahogany base plinth (y=26..29)
    cv.rect(3, 26, 60, 29, dw[1])
    cv.hline(3, 60, 26, dw[2])
    cv.hline(3, 60, 29, dw[0])

    # Carved Mahogany & Riveted Copper Front Face (x=3..60, y=17..26)
    cv.rect(3, 17, 60, 26, dw[2])
    cv.box_outline(3, 17, 60, 26, dw[0])
    # Shadow directly beneath overhanging bullnose counter edge
    cv.hline(4, 59, 17, dw[0])
    cv.hline(4, 59, 18, fw[0])

    # 4 recessed bays alternating riveted copper boilerplates & carved mahogany panels
    bays = [(5, 16, "copper"), (19, 30, "wood"), (33, 44, "wood"), (47, 58, "copper")]
    for bx0, bx1, kind in bays:
        cv.box_outline(bx0, 19, bx1, 25, dw[0])
        if kind == "copper":
            cv.rect(bx0 + 1, 20, bx1 - 1, 24, og[2])
            cv.hline(bx0 + 1, bx1 - 1, 20, og[3])
            cv.hline(bx0 + 1, bx1 - 1, 24, og[1])
            # Gleaming brass corner rivets
            for rx in (bx0 + 1, bx1 - 1):
                for ry in (20, 24):
                    cv.px(rx, ry, yl[4])
            # Diagonal copper sheen
            cv.line(bx0 + 3, 23, bx0 + 6, 20, og[4])
        else:
            cv.rect(bx0 + 1, 20, bx1 - 1, 24, fw[1])
            cv.rect(bx0 + 2, 21, bx1 - 2, 23, fw[2])
            cv.hline(bx0 + 2, bx1 - 2, 21, fw[3])
            cv.px((bx0 + bx1) // 2, 22, yl[3])  # brass rosette boss

    # Fluted pilasters with brass capitals between bays
    for px0 in (3, 17, 31, 45, 59):
        cv.vline(px0, 18, 26, fw[2])
        if px0 + 1 <= 60:
            cv.vline(px0 + 1, 18, 26, dw[2])
        cv.px(px0, 19, yl[3])

    # Full-length gleaming brass footrail + iron brackets (y=28..29)
    cv.hline(4, 59, 28, yl[4])
    cv.hline(4, 59, 29, yl[2])
    for brx in (7, 22, 41, 56):
        cv.rect(brx, 27, brx + 1, 30, kr[2])
        cv.px(brx, 28, yl[5])

    # Wide 3/4 Mahogany & Copper Bar Top Plane (x=2..61, y=9..16 — 8px deep!)
    cv.chamfer_rect(2, 9, 61, 16, 1, fw[3], dw[1])
    # Top-left lit mahogany rail & front bullnose highlight
    cv.hline(3, 60, 9, dw[1])
    cv.hline(3, 60, 10, fw[4])
    cv.hline(3, 60, 15, fw[5])
    cv.hline(3, 60, 16, fw[2])
    cv.vline(3, 10, 15, fw[4])
    cv.vline(60, 10, 15, fw[1])
    # Wood plank subtle grain lines on top plane
    cv.hline(4, 17, 12, fw[2])
    cv.hline(46, 59, 13, fw[2])

    # Recessed perforated copper drip-tray mat in center of bar top (x=19..44, y=11..14)
    cv.rect(19, 11, 44, 14, og[1])
    cv.hline(19, 44, 11, dw[1])
    cv.hline(20, 43, 12, og[3])
    cv.hline(20, 43, 13, og[2])
    for gx in range(21, 43, 2):
        cv.px(gx, 13, dw[0])

    # Left Side: Steampunk Copper Condenser & Helical Steam Coils (x=5..16, y=2..13)
    # Copper base plate on counter
    cv.rect(5, 11, 16, 13, kr[2])
    cv.hline(6, 15, 11, kr[4])
    # Main copper boiler cylinder (x=6..11, y=4..12)
    cv.rect(6, 4, 11, 12, og[2])
    cv.vline(6, 5, 11, og[1])
    cv.vline(7, 4, 11, og[4])
    cv.vline(8, 4, 11, og[5])
    cv.vline(11, 5, 11, og[0])
    cv.hline(7, 10, 3, og[4])
    cv.hline(6, 11, 7, yl[3])  # brass band
    # Helical copper steam coil beside cylinder (x=12..16, y=5..12)
    for cy in (5, 7, 9, 11):
        cv.hline(12, 15, cy, og[4])
        cv.px(13, cy, og[5])
        cv.hline(12, 15, cy + 1, og[1])
    cv.vline(16, 5, 11, og[2])
    # Red valve handwheel (x=7..9, y=8..10)
    cv.rect(7, 8, 9, 10, rd[3])
    cv.px(8, 8, rd[4])
    cv.px(8, 9, yl[4])
    # Crisp opaque steam puffs above relief whistle (x=9..13, y=1..2)
    cv.px(9, 2, yl[4])
    cv.px(10, 1, wh[5])
    cv.px(11, 1, wh[6])
    cv.px(12, 2, wh[4])

    # Center: 3-Tap Copper & Brass Pressure-Gauge Draught Bridge (x=20..43, y=1..12)
    # Twin vertical copper pillars
    for px_col in (21, 41):
        cv.rect(px_col, 5, px_col + 1, 12, og[2])
        cv.vline(px_col, 5, 11, og[4])
        cv.hline(px_col - 1, px_col + 2, 12, kr[2])
    # Horizontal riveted copper header manifold (x=21..42, y=5..7)
    cv.rect(21, 5, 42, 7, og[3])
    cv.hline(21, 42, 5, og[5])
    cv.hline(21, 42, 7, og[1])

    # 3 Pressure Gauges + 3 Brass/Ivory Beer Taps (centers at x=25, 31, 38)
    for idx, tx in enumerate((25, 31, 37)):
        # Round brass gauge (4x4 at y=1..4)
        cv.rect(tx - 1, 1, tx + 2, 4, yl[3])
        cv.px(tx - 1, 1, TRANSPARENT)
        cv.px(tx + 2, 1, TRANSPARENT)
        cv.hline(tx, tx + 1, 1, yl[5])
        # White dial face + needle
        cv.rect(tx, 2, tx + 1, 3, wh[6])
        cv.px(tx + (idx % 2), 2, rd[3] if idx == 1 else gn[3])
        # Ivory pull handle & curved brass draught spout
        cv.vline(tx, 4, 6, cr[5])
        cv.px(tx, 4, rd[3])
        cv.vline(tx, 7, 10, yl[4])
        cv.px(tx + 1, 8, yl[2])
        cv.px(tx, 10, yl[5])

    # Right Side: Two Foaming Brass Beer Tankards on Counter (x=47..58, y=7..14)
    for mx, my in ((48, 8), (54, 9)):
        # Tankard body
        cv.rect(mx, my + 1, mx + 3, my + 4, yl[3])
        cv.vline(mx, my + 1, my + 4, yl[5])
        cv.vline(mx + 3, my + 1, my + 4, yl[1])
        cv.hline(mx, mx + 3, my + 4, yl[1])
        # Handle on right
        cv.px(mx + 4, my + 2, yl[3])
        cv.px(mx + 4, my + 3, yl[2])
        # Fluffy creamy beer foam head + drip
        cv.hline(mx, mx + 3, my, wh[6])
        cv.hline(mx + 1, mx + 2, my - 1, wh[6])
        cv.px(mx + 3, my, cr[5])
        cv.px(mx + 2, my + 1, wh[5])

    return cv


# ---------------------------------------------------------------------------
# 3. sp-ogv2-velvet-tufted-settee.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------
def build_velvet_settee() -> Canvas:
    cv = Canvas(48, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    mp = R["maple"]
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]
    kr = R["kuro"]

    # Ground contact shadow under settee
    cv.rect(5, 28, 43, 30, kr[0])
    cv.hline(7, 41, 27, kr[0])

    # 4 Carved Walnut Cabriole Legs with brass casters (y=24..29)
    for lx in (5, 17, 28, 40):
        cv.rect(lx, 24, lx + 2, 28, wd[2])
        cv.vline(lx, 24, 27, wd[4])
        cv.vline(lx + 2, 24, 28, dw[1])
        cv.px(lx + 1, 29, yl[4])  # brass caster wheel
        cv.px(lx, 29, dw[0])

    # Carved Walnut Double-Camelback Crest Rail & Frame (x=5..42, y=2..15)
    # Twin camelback humps + central carved medallion
    for x in range(6, 42):
        dist_center = abs(x - 23.5)
        if dist_center < 3.0:
            top_y = 2
        elif dist_center < 7.0:
            top_y = 4
        elif dist_center < 14.0:
            top_y = 3
        else:
            top_y = 5
        cv.vline(x, top_y, 15, dw[2])
        # 3/4 Top thickness of carved walnut crest rail!
        cv.px(x, top_y, dw[1])
        cv.px(x, top_y + 1, wd[5])
        cv.px(x, top_y + 2, wd[3])

    # Central gilt/carved walnut cameo crest (x=22..25, y=2..5)
    cv.rect(22, 3, 25, 5, wd[4])
    cv.hline(23, 24, 3, yl[4])
    cv.hline(23, 24, 4, wd[6])

    # Diamond-Tufted Burgundy Velvet Backrest (x=7..40, y=6..15)
    for y in range(6, 16):
        for x in range(7, 41):
            dist_c = abs(x - 23.5)
            min_y = 5 if dist_c < 3.0 else (6 if dist_c < 14.0 else 7)
            if y >= min_y:
                # Quilted velvet shading gradient
                shade = mp[3] if y < 10 else (mp[2] if y < 14 else mp[1])
                if (x + y) % 6 == 0 and y < 12:
                    shade = rd[3]
                cv.px(x, y, shade)

    # Brass upholstery stud border along inner crest frame
    for x in range(8, 40, 2):
        dist_c = abs(x - 23.5)
        sy = 5 if dist_c < 3.0 else (6 if dist_c < 14.0 else 7)
        cv.px(x, sy, yl[4])

    # Deep diamond tuft buttons & diagonal fold shadows
    for ty, offset in ((8, 0), (11, 2), (13, 0)):
        for tx in range(10 + offset, 38, 4):
            cv.px(tx, ty, mp[0])        # deep button pit
            cv.px(tx - 1, ty - 1, pk[3])  # upper-left plush velvet puff highlight
            cv.px(tx + 1, ty, mp[4])
            cv.px(tx, ty + 1, mp[1])

    # Deep 3/4 Plush Seat Cushion Top Plane (x=7..40, y=15..22 — 8px tall!)
    # Crease where backrest meets seat
    cv.hline(7, 40, 15, mp[0])
    # 3 plush seat cushions: (8..18), (19..28), (29..39)
    cushions = [(8, 18), (19, 28), (29, 39)]
    for cx0, cx1 in cushions:
        # 3/4 Horizontal Top Seat Plane (y=16..19)
        cv.rect(cx0, 16, cx1, 19, rd[2])
        cv.hline(cx0 + 1, cx1 - 1, 16, rd[3])
        cv.hline(cx0 + 1, cx1 - 2, 17, pk[2])  # velvet sheen on top plane
        cv.hline(cx0 + 2, cx1 - 3, 18, rd[3])
        # Front bullnose roll of cushion (y=20..22)
        cv.hline(cx0, cx1, 20, mp[3])
        cv.hline(cx0, cx1, 21, mp[2])
        cv.hline(cx0, cx1, 22, mp[0])
        # Cushion seam dividers
        cv.vline(cx0, 16, 21, mp[1])
        cv.vline(cx1, 16, 21, mp[0])

    # Carved Walnut Front Apron & Brass Upholstery Stud Row (x=6..41, y=23..25)
    cv.rect(6, 23, 41, 25, dw[2])
    cv.hline(6, 41, 23, wd[3])
    cv.hline(6, 41, 25, dw[0])
    for sx in range(7, 41, 2):
        cv.px(sx, 23, yl[4])
    # Central carved walnut rosette on front rail
    cv.rect(22, 23, 25, 25, wd[4])
    cv.hline(23, 24, 24, yl[3])

    # Outward-Rolled Scroll Arms (Left x=2..8, Right x=39..45, y=11..22)
    # Left arm: 3/4 top cylinder + front walnut scroll face
    cv.rect(3, 11, 8, 22, mp[2])
    cv.rect(2, 12, 7, 16, mp[3])
    cv.hline(3, 7, 11, mp[0])
    cv.hline(3, 7, 12, pk[3])  # top highlight of rolled arm
    cv.hline(3, 7, 13, rd[3])
    cv.px(2, 13, mp[1])
    cv.px(2, 14, mp[0])
    # Front carved walnut scroll face on left arm (x=4..7, y=16..22)
    cv.rect(4, 16, 7, 22, dw[2])
    cv.box_outline(4, 16, 7, 22, dw[0])
    cv.rect(5, 17, 6, 21, wd[4])
    cv.px(5, 17, yl[4])
    cv.px(6, 20, yl[3])

    # Right arm: 3/4 top cylinder + front walnut scroll face
    cv.rect(39, 11, 44, 22, mp[2])
    cv.rect(40, 12, 45, 16, mp[2])
    cv.hline(40, 44, 11, mp[0])
    cv.hline(40, 44, 12, rd[3])
    cv.hline(40, 44, 13, mp[3])
    cv.px(45, 13, mp[1])
    cv.px(45, 14, mp[0])
    # Front carved walnut scroll face on right arm (x=40..43, y=16..22)
    cv.rect(40, 16, 43, 22, dw[2])
    cv.box_outline(40, 16, 43, 22, dw[0])
    cv.rect(41, 17, 42, 21, wd[3])
    cv.px(41, 17, yl[4])
    cv.px(42, 20, yl[3])

    return cv


# ---------------------------------------------------------------------------
# 4. sp-ogv2-telescope-brass-dome.png (48x48, 3x3 tiles)
# ---------------------------------------------------------------------------
def build_telescope() -> Canvas:
    cv = Canvas(48, 48)
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]
    st = R["steel"]
    kw = R["kawara"]
    wd = R["wood"]
    dw = R["darkwood"]
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]

    # Ground contact shadow under octagonal observatory platform
    cv.ellipse_fill(24.5, 40.5, 20.5, 6.2, kr[0])

    # Stepped Octagonal Brass & Slate Observatory Dais (Clear 3/4 Top Plane! y=31..45)
    # Lower platform riser (vertical edge y=39..44)
    cv.ellipse_fill(23.5, 39.5, 19.0, 5.5, kr[1])
    cv.ellipse_fill(23.5, 38.8, 19.0, 5.2, yl[2])  # brass lower trim band
    # Lower platform 3/4 horizontal top plane (slate & brass segments)
    cv.ellipse_fill(23.5, 37.2, 18.8, 5.0, kw[2])
    cv.ellipse_fill(23.5, 37.0, 17.8, 4.5, kw[3])
    # Brass rim & rivets on lower platform top plane
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        rx = int(round(23.5 + 17.2 * math.cos(rad)))
        ry = int(round(37.0 + 4.2 * math.sin(rad)))
        cv.px(rx, ry, yl[4])

    # Upper geared azimuth turntable ring (3/4 top plane y=31..39)
    cv.ellipse_fill(23.5, 36.2, 13.5, 3.9, yl[1])  # vertical geared rim
    for gx in range(11, 37, 2):
        cv.px(gx, 38 if abs(gx - 23.5) > 7 else 39, yl[4])  # gear teeth
    cv.ellipse_fill(23.5, 35.0, 13.2, 3.6, wd[3])
    cv.ellipse_fill(23.5, 34.8, 11.8, 3.1, wd[4])
    # Concentric brass azimuth degree ring on deck
    cv.ellipse_fill(23.5, 34.8, 10.2, 2.6, yl[3])
    cv.ellipse_fill(23.5, 34.8, 8.8, 2.1, kw[2])

    # Front stepped brass mounting stairs (x=19..28, y=40..45)
    cv.rect(19, 40, 28, 45, kr[2])
    cv.box_outline(19, 40, 28, 45, kr[0])
    cv.hline(20, 27, 40, yl[4])
    cv.hline(20, 27, 41, kw[3])
    cv.hline(20, 27, 43, yl[4])
    cv.hline(20, 27, 44, kw[2])

    # Cast-Iron Equatorial Pier & Base Flange (x=17..30, y=18..36)
    cv.ellipse_fill(23.5, 34.8, 6.2, 1.7, kr[1])
    cv.ellipse_fill(23.5, 34.3, 5.8, 1.5, kr[3])
    for bx in (19, 22, 25, 28):
        cv.px(bx, 34, yl[4])  # brass anchor bolts
    # Tapered fluted cast-iron column (y=19..34)
    for y in range(19, 35):
        half_w = 2 + (y - 19) // 5
        cx = 23
        cv.hline(cx - half_w, cx + half_w + 1, y, kr[2])
        cv.px(cx - half_w, y, kr[4])      # left highlight
        cv.px(cx - half_w + 1, y, st[4])  # fluted rib
        cv.px(cx + half_w + 1, y, kr[0])  # right shadow
    # Brass collar bands around pier
    cv.hline(20, 27, 25, yl[3])
    cv.px(21, 25, yl[5])
    cv.hline(19, 28, 31, yl[2])
    cv.px(20, 31, yl[4])

    # Counterweight shaft & heavy brass/iron weights extending down-right (x=25..36, y=19..29)
    cv.line(24, 18, 35, 28, st[4])
    cv.line(24, 19, 35, 29, kr[1])
    # Two cylindrical counterweights on shaft
    for wx, wy in ((30, 23), (33, 26)):
        cv.rect(wx - 1, wy - 1, wx + 2, wy + 2, yl[3])
        cv.hline(wx - 1, wx + 2, wy - 1, yl[5])
        cv.hline(wx - 1, wx + 2, wy + 2, yl[1])
        cv.px(wx + 2, wy + 1, og[2])

    # Exposed Golden-Brass Setting Circle & Worm Gear on Equatorial Head (x=16..28, y=15..23)
    cv.ellipse_fill(20.5, 20.5, 3.6, 3.6, yl[2])
    cv.ellipse_fill(20.5, 20.5, 2.6, 2.6, yl[4])
    cv.ellipse_fill(20.5, 20.5, 1.3, 1.3, kr[1])
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        cv.px(int(round(20.5 + 3.8 * math.cos(rad))), int(round(20.5 + 3.8 * math.sin(rad))), yl[4])
    # Equatorial cast-iron fork/cradle
    cv.rect(21, 14, 26, 19, kr[2])
    cv.vline(21, 14, 18, st[4])

    # Grand Refracting Brass Optical Tube!
    # Axis from objective (x0=10, y0=6) to tailpiece (x1=36, y1=21)
    ax0, ay0 = 10.0, 6.0
    ax1, ay1 = 36.0, 21.0
    dx_a = ax1 - ax0
    dy_a = ay1 - ay0
    length_sq = dx_a * dx_a + dy_a * dy_a
    length = math.sqrt(length_sq)
    # Unit normal pointing up-right (toward top-left / skyward light!)
    nx_u = dy_a / length     # positive (~0.5)
    ny_u = -dx_a / length    # negative (~-0.866)

    for y in range(1, 28):
        for x in range(4, 44):
            # Project (x, y) onto telescope axis
            t = ((x - ax0) * dx_a + (y - ay0) * dy_a) / length_sq
            if -0.10 <= t <= 1.06:
                px_proj = ax0 + t * dx_a
                py_proj = ay0 + t * dy_a
                # Signed perpendicular distance (+ is upper-right ridge, - is lower-left underside)
                d_perp = (x - px_proj) * nx_u + (y - py_proj) * ny_u
                # Flared dew shield at front (t < 0.16), tapered main tube, narrower focuser at t > 0.92
                if t < 0.16:
                    radius = 4.6 - t * 3.5
                elif t <= 0.92:
                    radius = 3.9 - (t - 0.16) * 1.1
                else:
                    radius = 2.1

                if abs(d_perp) <= radius:
                    norm_d = d_perp / radius
                    # Check if on copper mounting rings
                    is_ring = any(abs(t - rt_pos) < 0.038 for rt_pos in (0.16, 0.44, 0.64, 0.90))
                    if abs(norm_d) > 0.84:
                        c = dw[1] if norm_d < 0 else yl[1]
                    elif is_ring:
                        c = yl[5] if 0.25 < norm_d <= 0.65 else (og[4] if norm_d > -0.2 else og[2])
                    else:
                        if norm_d > 0.55:
                            c = yl[4]
                        elif norm_d > 0.20:
                            c = yl[5]  # gleaming brass cylindrical ridge!
                        elif norm_d > -0.25:
                            c = yl[3]
                        elif norm_d > -0.60:
                            c = og[3]
                        else:
                            c = yl[1]
                    cv.px(x, y, c)

    # Specular white-gold glint spots along main brass barrel
    for gx, gy in ((15, 7), (16, 7), (22, 11), (29, 15)):
        cv.px(gx, gy, wh[6])

    # Deep-Azure & Cyan Coated Glass Objective Lens at upper-left hood (around x=9, y=6)
    cv.ellipse_fill(8.8, 5.8, 2.3, 3.6, dw[1])
    cv.ellipse_fill(9.1, 5.9, 1.8, 3.0, bl[2])
    cv.ellipse_fill(9.3, 5.7, 1.3, 2.2, gl[4])
    cv.px(9, 4, gl[6])
    cv.px(9, 5, wh[6])  # starlight lens flare
    cv.px(10, 7, gl[5])

    # Parallel Brass Finder Scope mounted atop main barrel (from (18,5) to (29,11))
    cv.line(18, 5, 29, 11, yl[4])
    cv.line(18, 6, 29, 12, yl[2])
    cv.px(17, 5, gl[5])  # tiny finder lens
    # Twin finder scope mounting struts
    cv.line(20, 7, 19, 9, og[3])
    cv.line(26, 10, 25, 12, og[3])

    # Eyepiece, Star Diagonal & Brass Focusing Knobs at tail (x=36..42, y=18..25)
    cv.line(36, 21, 39, 23, yl[3])
    cv.line(36, 22, 39, 24, yl[1])
    # Knurled copper focusing wheels
    cv.rect(35, 23, 36, 24, og[4])
    cv.px(38, 19, og[4])
    # Upturned brass eyepiece tube + glass ocular
    cv.rect(39, 19, 41, 23, yl[4])
    cv.vline(41, 19, 23, yl[2])
    cv.hline(39, 41, 18, dw[1])
    cv.px(40, 18, gl[5])
    cv.px(39, 19, wh[6])

    return cv


# ---------------------------------------------------------------------------
# 5. sf-ogv2-bld-cyber-noodle-bar.png (80x96, 5x6 tiles, door dx=2 -> x=32..47)
# ---------------------------------------------------------------------------
def build_cyber_noodle_bar() -> Canvas:
    cv = Canvas(80, 96)
    kr = R["kuro"]
    st = R["steel"]
    kw = R["kawara"]
    gl = R["glass"]
    tl = R["teal"]
    pk = R["pink"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    asp = R["asphalt"]
    ink = R["ink"]

    # 1. Ground Contact Shadow & Base Curb (y=90..95)
    cv.rect(3, 93, 77, 95, kr[0])
    cv.hline(4, 76, 95, asp[0])
    cv.rect(2, 90, 77, 93, kr[2])
    cv.hline(2, 77, 90, st[3])
    cv.hline(2, 77, 93, kr[0])
    # Corner hazard caution stripes (no letters, pure diagonal yellow/dark chevrons)
    for cx0 in (3, 70):
        for i in range(6):
            cv.vline(cx0 + i, 91, 92, yl[3] if i % 2 == 0 else kr[0])

    # 2. Storefront Main Body Shell (x=3..76, y=46..90)
    cv.rect(3, 46, 76, 90, kr[2])
    cv.box_outline(3, 46, 76, 90, kr[0])
    # Armored vertical pilasters framing Left Bay (4..30), Door dx=2 (31..48), Right Bay (49..75)
    for px0 in (3, 31, 48, 75):
        cv.vline(px0, 54, 90, st[2])
        if px0 + 1 < 77:
            cv.vline(px0 + 1, 54, 90, kr[1])
    # Vertical neon accent conduits on outer corners
    cv.vline(4, 56, 88, pk[4])
    cv.vline(5, 56, 88, pk[2])
    cv.vline(74, 56, 88, gl[5])
    cv.vline(73, 56, 88, gl[3])

    # 3. Clear 3/4 Dark Metallic Colony Roof Plane (x=2..77, y=14..46 — 33px tall!)
    cv.chamfer_rect(2, 14, 77, 46, 4, kr[3], kr[0])
    # Raised outer armored parapet rim around 3/4 roof
    cv.chamfer_rect(4, 16, 75, 44, 3, kw[2], st[4])
    cv.chamfer_rect(6, 18, 73, 42, 2, kr[2], kr[1])
    # Top-left directional highlight along roof parapet
    cv.hline(6, 72, 15, st[5])
    cv.vline(3, 18, 42, st[4])
    # Modular roof armor seam grid + corner rivets
    for rx in (22, 42, 60):
        cv.vline(rx, 18, 42, kr[1])
        cv.vline(rx + 1, 18, 42, kw[3])
    cv.hline(6, 73, 30, kr[1])
    cv.hline(6, 73, 31, kw[3])

    # Rooftop Coolant Ducts & Chiller Unit (Right half of roof: x=45..71, y=17..40)
    # Chiller box (3/4 top + front face)
    cv.rect(50, 17, 70, 29, kr[1])
    cv.rect(51, 18, 69, 25, st[3])  # 3/4 top of chiller
    cv.hline(51, 69, 18, st[5])
    cv.rect(51, 26, 69, 28, kr[2])  # front face of chiller
    # Twin dark turbine exhaust fans on chiller top
    for fcx in (55.5, 64.5):
        cv.ellipse_fill(fcx, 21.5, 3.2, 2.4, kr[0])
        cv.px(int(fcx), 21, st[4])
        cv.px(int(fcx) - 1, 21, st[2])
        cv.px(int(fcx) + 1, 22, st[2])
    # Ribbed silver coolant ducts running forward & glowing cyan coolant tube
    for dx_pipe in (46, 54):
        cv.rect(dx_pipe, 25, dx_pipe + 3, 40, st[3])
        cv.vline(dx_pipe, 25, 40, st[5])
        cv.vline(dx_pipe + 3, 25, 40, kr[1])
        for ry in range(27, 40, 3):
            cv.hline(dx_pipe, dx_pipe + 3, ry, kr[2])
    # Glowing cyan coolant pressure cylinder on roof right (x=62..69, y=32..40)
    cv.rect(62, 32, 69, 39, st[2])
    cv.hline(62, 69, 32, st[5])
    cv.rect(64, 34, 67, 37, gl[5])
    cv.hline(64, 67, 35, wh[6])

    # Rooftop Hologram Emitter Pad & Glowing Cyan Steaming-Noodle-Bowl Projection (x=10..38, y=2..38)
    # Heavy circular projector ring on 3/4 roof (x=13..35, y=31..39)
    cv.ellipse_fill(24.0, 35.5, 11.0, 3.8, kr[1])
    cv.ellipse_fill(24.0, 35.0, 9.5, 3.0, st[3])
    cv.ellipse_fill(24.0, 35.0, 6.8, 2.0, gl[5])
    cv.ellipse_fill(24.0, 35.0, 4.2, 1.2, wh[6])

    # Holographic Noodle Bowl (floating y=16..29, x=12..36 — zero text, pure iconic pixel art!)
    # Bowl hemisphere
    for y in range(17, 29):
        t = (y - 17) / 11.0
        half_w = int(round(11.5 * math.sqrt(max(0.12, 1.0 - t * t * 0.78))))
        lx, rx = 24 - half_w, 24 + half_w
        if y == 17:
            cv.hline(lx, rx, y, wh[6])  # glowing bowl rim
        elif y in (20, 21):
            # Vivid magenta decorative neon wave band on bowl
            cv.hline(lx, rx, y, pk[4])
            for wx in range(lx + 1, rx, 3):
                cv.px(wx, y, wh[6])
        else:
            row_col = gl[5] if y % 2 == 0 else tl[4]  # holographic scanline ribbing
            cv.hline(lx, rx, y, row_col)
            cv.px(lx, y, gl[6])
            cv.px(rx, y, gl[3])
    # Bowl foot ring (y=29..30)
    cv.hline(19, 29, 29, gl[6])
    cv.hline(20, 28, 30, tl[4])
    # Projection light rays connecting emitter to bowl base
    cv.line(18, 34, 15, 24, gl[3])
    cv.line(30, 34, 33, 24, gl[3])

    # Mounded glowing noodles over bowl rim (x=15..33, y=14..16)
    cv.ellipse_fill(24.0, 16.0, 8.5, 2.2, tl[4])
    for nx in range(17, 32, 2):
        cv.px(nx, 15, wh[6])
        cv.px(nx + 1, 16, gl[6])

    # Slanted Magenta Neon Chopsticks lifting glowing cyan noodle strands!
    cv.line(25, 8, 38, 4, pk[4])
    cv.line(25, 9, 38, 6, pk[5])
    cv.px(26, 8, wh[6])
    cv.px(28, 7, wh[6])
    # Hanging vertical synth-noodle strands lifted by chopsticks (x=25..29, y=9..15)
    for sx in (25, 27, 29):
        cv.vline(sx, 9, 15, gl[6] if sx != 27 else wh[6])

    # Three curly rising holographic cyan steam wisps (x=16, 20, 22, y=2..12)
    for stx, sty_top in ((15, 4), (19, 2), (22, 5)):
        for sy in range(sty_top, 13):
            wx = stx + (1 if ((sy - sty_top) // 2) % 2 == 0 else 0)
            cv.px(wx, sy, wh[6] if sy == sty_top + 1 else gl[5])

    # 4.Storefront Overhang Fascia & Dual Cyan/Magenta Neon Tubes (y=46..55)
    cv.rect(2, 46, 77, 54, kr[1])
    cv.hline(2, 77, 46, st[4])
    cv.hline(2, 77, 54, kr[0])
    # Upper electric-cyan neon tube (y=48..49)
    cv.hline(4, 75, 48, wh[6])
    cv.hline(4, 75, 49, gl[5])
    # Lower vivid-magenta neon tube (y=51..52)
    cv.hline(4, 75, 51, pk[5])
    cv.hline(4, 75, 52, pk[3])

    # 5. Left Bay (x=6..30, y=55..90): Open Synth-Noodle Counter & 3 Chrome Bar Stools
    # Striped awning valence (y=55..59)
    for ax in range(6, 31):
        stripe = pk[3] if ((ax - 6) // 3) % 2 == 0 else kr[3]
        cv.vline(ax, 55, 58, stripe)
        cv.px(ax, 59, pk[4] if ((ax - 6) // 3) % 2 == 0 else kr[1])
    # Warmly lit open kitchen interior (x=7..29, y=60..75)
    cv.rect(7, 60, 29, 75, ink[0])
    cv.hline(7, 29, 60, ink[1])
    # Hanging glowing orange paper-cyber lanterns (x=10..13, x=22..25, y=61..66)
    for lx in (10, 22):
        cv.rect(lx, 62, lx + 3, 66, og[4])
        cv.rect(lx + 1, 63, lx + 2, 65, yl[5])
        cv.hline(lx + 1, lx + 2, 61, kr[3])
    # Stainless noodle broth vat + steam + stacked bowls inside kitchen
    cv.rect(8, 69, 15, 75, st[3])
    cv.hline(8, 15, 69, st[5])
    cv.px(10, 67, wh[5])
    cv.px(13, 68, wh[4])
    # Stacked red noodle bowls on back shelf (x=18..28, y=70..74)
    for bx in (18, 23):
        cv.rect(bx, 71, bx + 3, 74, rd[3])
        cv.hline(bx, bx + 3, 71, wh[5])

    # 3/4 Serving Counter Top Ledge (x=5..30, y=75..79) + under-counter neon strip
    cv.rect(5, 75, 30, 78, st[5])
    cv.hline(5, 30, 75, wh[6])
    cv.hline(5, 30, 78, st[3])
    cv.hline(6, 29, 79, gl[5])  # cyan LED under-counter glow
    cv.rect(6, 80, 29, 89, kr[1])
    for vx in range(8, 29, 4):
        cv.vline(vx, 81, 88, kr[2])

    # Two steaming noodle bowls served on the counter top!
    for sbx in (10, 21):
        cv.rect(sbx, 73, sbx + 3, 75, rd[4])
        cv.hline(sbx, sbx + 3, 73, wh[6])

    # 3 Chrome & Magenta Vinyl Bar Stools in front of counter (x=8..12, 16..20, 24..28, y=81..92)
    for st_cx in (10, 18, 26):
        # Stool shadow & chrome disc base
        cv.hline(st_cx - 2, st_cx + 2, 92, kr[0])
        cv.hline(st_cx - 2, st_cx + 2, 91, st[3])
        # Chrome central column + footrest ring
        cv.vline(st_cx, 84, 91, st[5])
        cv.px(st_cx + 1, 86, st[2])
        cv.hline(st_cx - 1, st_cx + 1, 88, st[4])
        # 3/4 Round padded magenta seat cushion (y=81..84)
        cv.hline(st_cx - 2, st_cx + 2, 81, pk[4])
        cv.hline(st_cx - 2, st_cx + 2, 82, pk[3])
        cv.px(st_cx - 1, 81, pk[5])
        cv.hline(st_cx - 2, st_cx + 2, 83, rd[2])

    # 6. Center Bay (x=32..47, y=56..94): Sliding Cyber Door squarely at dx=2!
    cv.rect(32, 57, 47, 91, kr[1])
    cv.box_outline(32, 57, 47, 91, st[3])
    # Overhead cyan door status strip
    cv.hline(34, 45, 56, gl[5])
    cv.hline(36, 43, 56, wh[6])
    # Twin sliding door panels (left x=33..39, right x=40..46, y=59..90)
    cv.rect(33, 59, 39, 90, kw[2])
    cv.rect(40, 59, 46, 90, kw[2])
    cv.vline(39, 59, 90, kr[0])  # center parting seam
    cv.vline(40, 59, 90, st[3])
    # Vertical tinted cyan vision windows in sliding doors
    for wx0 in (35, 42):
        cv.rect(wx0, 63, wx0 + 2, 79, gl[2])
        cv.vline(wx0, 64, 78, gl[5])
        cv.px(wx0, 65, wh[6])
        cv.box_outline(wx0 - 1, 62, wx0 + 3, 80, kr[1])
    # Cyber access pad beside door (x=49..50, y=73..76)
    cv.rect(49, 73, 50, 76, kr[0])
    cv.px(49, 74, tl[5])
    cv.px(50, 75, pk[4])
    # Ribbed steel entry threshold mat squarely at dx=2 (x=32..47, y=91..94)
    cv.rect(32, 91, 47, 94, st[3])
    cv.hline(32, 47, 91, st[5])
    for tx in range(34, 46, 3):
        cv.vline(tx, 92, 93, kr[1])

    # 7. Right Bay (x=51..72, y=57..90): Iconic Pictorial Menu Screen & Pressurized Gas Tank
    # Illuminated dark-glass pictorial menu screen (zero text — 3 mini noodle bowl icons + color dots!)
    cv.rect(52, 59, 64, 77, gl[0])
    cv.box_outline(52, 59, 64, 77, gl[4])
    cv.px(52, 59, wh[6])
    for idx, my in enumerate((62, 67, 72)):
        bowl_c = (pk[4], gl[5], yl[4])[idx]
        cv.hline(54, 57, my, wh[5])
        cv.hline(54, 57, my + 1, bowl_c)
        cv.hline(55, 56, my + 2, bowl_c)
        # Price/tier indicator bar (graphical blocks, zero text)
        cv.hline(59, 62, my + 1, tl[4])
        cv.px(62, my + 1, wh[6])

    # Lower exhaust louver grille (x=52..64, y=80..88)
    cv.rect(52, 80, 64, 88, kr[1])
    for ly in range(81, 88, 2):
        cv.hline(53, 63, ly, kr[3])
        cv.hline(53, 63, ly + 1, kr[0])

    # External teal synth-gas canister + pipe (x=66..71, y=71..89)
    cv.vline(68, 56, 71, st[3])
    cv.rect(66, 72, 71, 89, tl[3])
    cv.vline(66, 73, 88, tl[5])
    cv.vline(71, 73, 88, tl[1])
    cv.hline(67, 70, 71, st[5])
    cv.hline(66, 71, 79, yl[4])  # hazard ring

    return cv


# ---------------------------------------------------------------------------
# 6. sf-ogv2-bld-ripperdoc-clinic.png (80x96, 5x6 tiles, door dx=2 -> x=32..47)
# ---------------------------------------------------------------------------
def build_ripperdoc_clinic() -> Canvas:
    cv = Canvas(80, 96)
    cw = R["coolwhite"]
    wh = R["white"]
    kw = R["kawara"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    tl = R["teal"]
    rd = R["red"]
    pk = R["pink"]
    gn = R["green"]
    yl = R["yellow"]
    asp = R["asphalt"]

    # 1. Ground Contact Shadow & Armored Sterile Base Curb (y=90..95)
    cv.rect(3, 93, 77, 95, kr[0])
    cv.hline(4, 76, 95, asp[0])
    cv.rect(2, 90, 77, 93, kw[2])
    cv.hline(2, 77, 90, cw[3])
    cv.hline(2, 77, 93, kr[0])
    # Cyan perimeter floor guide lights
    for lx in (8, 24, 55, 71):
        cv.hline(lx, lx + 2, 91, tl[5])

    # 2. Clinic Main White-and-Slate Armored Shell (x=3..76, y=46..90)
    cv.rect(3, 46, 76, 90, cw[3])
    cv.box_outline(3, 46, 76, 90, kw[1])
    # Slate-blue structural armor ribs separating Left Bay, Airlock Door (dx=2), Right Bay
    for px0 in (3, 30, 49, 75):
        cv.rect(px0, 54, min(76, px0 + 1), 90, kw[2])
        cv.vline(px0, 54, 90, kw[4])
    # Horizontal clean panel seam on white walls
    cv.hline(5, 29, 81, cw[1])
    cv.hline(5, 29, 82, cw[5])
    cv.hline(51, 74, 81, cw[1])
    cv.hline(51, 74, 82, cw[5])

    # 3. Clear 3/4 White-and-Slate Armored Roof Plane (x=2..77, y=13..46 — 34px tall!)
    cv.chamfer_rect(2, 13, 77, 46, 4, kw[3], kw[0])
    cv.chamfer_rect(4, 15, 75, 44, 3, cw[4], cw[5])
    # Slate structural cross-ribs dividing white armored roof plates
    cv.rect(42, 15, 45, 44, kw[2])
    cv.vline(42, 15, 44, kw[4])
    cv.hline(4, 42, 29, kw[2])
    cv.hline(4, 42, 30, cw[5])
    # Top-left bright sterile highlight along roof edge
    cv.hline(6, 73, 14, wh[6])
    cv.vline(3, 17, 42, cw[5])

    # Painted 3/4 Foreshortened Med-Evac Cross on Left-Rear White Roof Panel (x=9..21, y=18..26)
    cv.rect(13, 18, 17, 26, tl[3])
    cv.rect(9, 20, 21, 24, tl[3])
    cv.rect(14, 19, 16, 25, tl[5])
    cv.rect(10, 21, 20, 23, tl[5])

    # Twin Pressurized Cryo Tanks on Right Half of Roof (x=48..72, y=14..41)
    for tx0 in (49, 62):
        # Shadow under tank on white roof
        cv.rect(tx0 + 1, 39, tx0 + 9, 41, kw[1])
        # Armored cylindrical cryo tank (width 9px, y=15..39)
        cv.chamfer_rect(tx0, 15, tx0 + 8, 39, 2, cw[3], kw[1])
        cv.vline(tx0 + 1, 17, 37, wh[6])  # strong cylindrical left highlight
        cv.vline(tx0 + 2, 16, 38, cw[5])
        cv.vline(tx0 + 7, 17, 37, cw[1])
        # Slate clamping bands
        cv.hline(tx0, tx0 + 8, 21, kw[2])
        cv.hline(tx0, tx0 + 8, 33, kw[2])
        # Glowing cyan liquid-nitrogen cryo sight window in center of tank!
        cv.rect(tx0 + 2, 23, tx0 + 6, 31, gl[3])
        cv.rect(tx0 + 3, 24, tx0 + 5, 30, gl[5])
        cv.vline(tx0 + 3, 24, 28, wh[6])
        # Top pressure valve cap
        cv.rect(tx0 + 3, 13, tx0 + 5, 15, st[4])
        cv.px(tx0 + 3, 13, wh[6])
    # Interconnecting insulated cryo manifold pipe between tanks & roof deck
    cv.hline(45, 62, 27, st[4])
    cv.hline(45, 62, 28, kw[2])
    cv.rect(45, 25, 47, 35, kw[3])
    cv.px(46, 26, tl[5])

    # Rooftop Hologram Projector & Glowing Cyan Medical Cross + Bionic-Arm Emblem (x=14..42, y=2..39)
    # Circular holo-projector base on left-front roof (x=18..40, y=32..40)
    cv.ellipse_fill(29.0, 36.0, 10.5, 3.5, kw[1])
    cv.ellipse_fill(29.0, 35.5, 8.8, 2.7, cw[3])
    cv.ellipse_fill(29.0, 35.5, 6.2, 1.8, gl[5])
    cv.ellipse_fill(29.0, 35.5, 3.8, 1.0, wh[6])

    # Floating Glowing Cyan Medical Cross (x=15..26, y=10..21 — zero text!)
    cv.rect(19, 10, 22, 21, gl[4])
    cv.rect(15, 14, 26, 17, gl[4])
    cv.rect(20, 11, 21, 20, wh[6])
    cv.rect(16, 15, 25, 16, wh[6])
    # Outer cyan glow contour pixels around cross
    cv.hline(19, 22, 9, tl[4])
    cv.hline(19, 22, 22, tl[4])

    # Articulated Cybernetic Bionic Forearm & Open Hand Hologram (x=28..41, y=2..31)
    # Elbow servo hub at bottom (x=29..36, y=25..30)
    cv.ellipse_fill(32.5, 27.5, 3.5, 2.8, gl[4])
    cv.ellipse_fill(32.5, 27.5, 1.8, 1.5, wh[6])
    # Dual hydraulic forearm struts & cyber-armor plating (y=13..25)
    cv.rect(30, 13, 36, 25, gl[4])
    cv.vline(30, 14, 24, gl[6])
    cv.vline(31, 14, 24, wh[6])  # bright core forearm bone
    cv.vline(33, 14, 24, tl[3])  # inner servo channel
    cv.vline(34, 15, 23, pk[4])  # neural magenta pulse conduit!
    cv.vline(36, 14, 24, gl[3])
    # Wrist joint ring (y=11..12)
    cv.hline(29, 37, 12, wh[6])
    cv.hline(29, 37, 11, tl[5])
    # Palm & 4 articulated cyber-fingers + thumb splayed open (y=2..10)
    cv.rect(30, 8, 36, 10, gl[5])
    cv.px(33, 9, wh[6])
    # Thumb extending left (x=27..29, y=6..9)
    cv.line(29, 9, 27, 6, wh[6])
    cv.px(28, 8, gl[5])
    # 4 cyber fingers rising upright (x=30, 32, 34, 36, y=2..7)
    for fx, top_fy in ((30, 4), (32, 2), (34, 2), (36, 4)):
        cv.vline(fx, top_fy, 7, gl[6])
        cv.px(fx, top_fy, wh[6])
        cv.px(fx, top_fy + 2, wh[6])  # knuckle servo node

    # 4. Armored Fascia & Continuous Cyan Bio-Light Strip (y=46..54)
    cv.rect(2, 46, 77, 54, kw[2])
    cv.hline(2, 77, 46, cw[5])
    cv.hline(2, 77, 47, cw[3])
    cv.hline(2, 77, 54, kr[0])
    # Continuous sterile cyan surgical light bar (y=49..51)
    cv.hline(11, 68, 49, gl[5])
    cv.hline(11, 68, 50, wh[6])
    cv.hline(11, 68, 51, tl[4])
    # Twin emergency red/orange beacon pods at fascia ends
    for bx0 in (5, 70):
        cv.rect(bx0, 49, bx0 + 4, 52, rd[3])
        cv.hline(bx0 + 1, bx0 + 3, 50, rd[5])

    # 5. Left Bay (x=6..29, y=57..89): Cyber-Limb Stasis Pod & ECG Bio-Monitor Window
    # Armored viewport frame (x=6..28, y=58..80)
    cv.chamfer_rect(6, 58, 28, 80, 2, kw[1], kw[4])
    cv.rect(8, 60, 26, 78, gl[0])
    # Left inside window: Glowing Cyan Stasis Cylinder holding Chrome Prosthetic Arm (x=9..17, y=61..77)
    cv.rect(9, 61, 17, 77, tl[2])
    cv.vline(10, 62, 76, gl[5])
    cv.vline(11, 62, 76, tl[4])
    cv.hline(9, 17, 61, st[4])
    cv.hline(9, 17, 77, st[4])
    # Suspended chrome cyber-arm inside stasis tube
    cv.vline(13, 64, 73, wh[6])
    cv.vline(14, 65, 74, st[4])
    cv.px(12, 69, st[5])
    cv.px(14, 64, pk[4])  # bionic shoulder node
    # Right inside window: Diagnostic ECG Heartbeat Waveform Monitor (x=19..25, y=63..71 — zero text!)
    cv.rect(19, 63, 25, 71, kr[0])
    cv.box_outline(19, 63, 25, 71, st[3])
    # Green ECG heartbeat line
    cv.px(20, 68, gn[4])
    cv.px(21, 68, gn[4])
    cv.vline(22, 65, 69, gn[5])
    cv.px(23, 67, gn[4])
    cv.px(24, 67, gn[5])
    # Sterile surgical tray below monitor inside window
    cv.hline(19, 25, 75, cw[4])
    cv.hline(19, 25, 76, kw[3])

    # Lower sterile louver vents below viewport (x=8..26, y=84..88)
    for vx in (9, 19):
        cv.rect(vx, 84, vx + 6, 88, kw[2])
        cv.hline(vx + 1, vx + 5, 85, kr[1])
        cv.hline(vx + 1, vx + 5, 87, kr[1])

    # 6. Center Bay (x=32..47, y=56..94): Pressurized Medical Airlock Door at dx=2!
    cv.chamfer_rect(31, 56, 48, 91, 2, kw[1], kw[4])
    # Overhead airlock sterilization status bar
    cv.hline(35, 44, 57, tl[5])
    cv.hline(37, 42, 57, wh[6])
    # Interlocking white-and-steel blast door leaves (x=33..46, y=59..90)
    cv.rect(33, 59, 46, 90, cw[3])
    cv.vline(33, 59, 90, cw[5])
    cv.vline(46, 59, 90, cw[1])
    # Stepped interlocking airlock center seam (x=39..40)
    cv.vline(39, 59, 72, kr[0])
    cv.hline(39, 41, 72, kr[0])
    cv.vline(41, 72, 80, kr[0])
    cv.hline(39, 41, 80, kr[0])
    cv.vline(39, 80, 90, kr[0])
    # Reinforced circular airlock porthole window (x=36..43, y=63..70)
    cv.ellipse_fill(39.5, 66.5, 3.8, 3.8, kw[2])
    cv.ellipse_fill(39.5, 66.5, 2.4, 2.4, gl[4])
    cv.px(38, 65, wh[6])
    cv.px(39, 65, gl[6])
    # Brass rotary locking wheel dog + cyan palm scanner beside door
    cv.rect(35, 75, 37, 77, yl[4])
    cv.px(36, 76, kr[1])
    cv.rect(50, 72, 52, 77, kw[1])
    cv.rect(51, 73, 51, 75, tl[5])
    # Decontamination grate threshold step aligned squarely at dx=2 (x=32..47, y=91..94)
    cv.rect(32, 91, 47, 94, st[4])
    cv.hline(32, 47, 91, cw[5])
    for gx in range(33, 47, 2):
        cv.vline(gx, 92, 93, kr[1])

    # 7. Right Bay (x=52..74, y=57..89): Red-Cross Med Plaque & Twin Cryo/O2 Cylinders
    # Vertical glowing cyan bio-stripe on white armor wall (x=54..55, y=58..88)
    cv.vline(54, 58, 88, tl[4])
    cv.vline(55, 58, 88, gl[6])

    # Crisp red medical cross on white ceramic plaque (x=58..64, y=60..66 — iconic, zero text!)
    cv.rect(58, 60, 64, 66, wh[6])
    cv.box_outline(57, 59, 65, 67, cw[2])
    cv.rect(60, 61, 62, 65, rd[3])
    cv.rect(59, 62, 63, 64, rd[3])
    cv.px(61, 63, rd[4])

    # Twin External Medical Oxygen / Cryo Cylinders strapped to right wall (x=65..73, y=69..89)
    for cx0 in (65, 70):
        cv.vline(cx0 + 1, 56, 69, st[3])  # overhead supply pipe
        cv.rect(cx0, 70, cx0 + 3, 89, cw[4])
        cv.vline(cx0, 71, 88, wh[6])
        cv.vline(cx0 + 3, 71, 88, cw[1])
        # Teal shoulder dome + brass valve
        cv.rect(cx0, 70, cx0 + 3, 73, tl[4])
        cv.px(cx0, 71, tl[5])
        cv.hline(cx0 + 1, cx0 + 2, 69, yl[4])
    # Steel mounting strap clamping both cylinders
    cv.hline(64, 74, 78, kw[2])
    cv.hline(64, 74, 84, kw[2])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("sp-ogv2-brass-horn-gramophone.png", build_gramophone),
        ("sp-ogv2-copper-tap-bar.png", build_copper_tap_bar),
        ("sp-ogv2-velvet-tufted-settee.png", build_velvet_settee),
        ("sp-ogv2-telescope-brass-dome.png", build_telescope),
        ("sf-ogv2-bld-cyber-noodle-bar.png", build_cyber_noodle_bar),
        ("sf-ogv2-bld-ripperdoc-clinic.png", build_ripperdoc_clinic),
    ]

    all_ok = True
    for filename, builder in specs:
        out_path = OUT_DIR / filename
        canvas = builder()
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
