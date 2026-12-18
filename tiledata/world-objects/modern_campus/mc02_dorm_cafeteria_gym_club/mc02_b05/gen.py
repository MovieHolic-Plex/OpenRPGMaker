#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b05.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b05
Title: 실내 체육관 농구골대·점수판·매트·볼카트 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mc-w02-gym-hop (3x4 = 48x64, Class C)
# Wheeled indoor gymnasium basketball hoop stanchion with padded navy post, clear acrylic backboard, and orange rim.
# ---------------------------------------------------------------------------
def make_gym_hop() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Wheeled Heavy Ballast Base & Padded Navy Bumper (x=13..34, y=45..60)
    # 3/4 Sloped Padded Top Deck of Stanchion Base (y=45..50)
    c.poly([(16, 45), (31, 45), (34, 50), (13, 50)], nv[3])
    c.hline(16, 31, 45, nv[4])
    # Front Padded Base Box (y=51..59)
    c.rect(13, 51, 34, 59, nv[2])
    c.vline(13, 51, 59, nv[4])
    c.vline(34, 51, 59, nv[1])
    c.hline(15, 32, 55, wh[5])  # varsity white stripe across pad
    # Heavy rubber transport wheels at bottom corners (y=59..61)
    for wx in (14, 31):
        c.rect(wx, 59, wx + 2, 61, ku[2])
        c.px(wx + 1, 60, st[4])

    # Vertical Padded Navy Lower Mast & Steel Upper Boom Arm (x=21..26, y=18..48)
    c.rect(21, 29, 26, 48, nv[3])
    c.vline(21, 29, 48, nv[4])
    c.vline(22, 29, 48, bl[4])
    c.vline(26, 29, 48, nv[1])
    # Diagonal steel support struts at base of mast
    c.line(18, 47, 21, 38, st[3])
    c.line(29, 47, 26, 38, st[2])
    # Upper dark-steel gooseneck boom behind backboard (y=18..29)
    c.rect(22, 21, 25, 29, st[3])
    c.vline(22, 21, 29, st[5])

    # Wide Clear-Acrylic Backboard with Brushed-Aluminum Frame & Navy Bottom Pad (x=7..40, y=3..22)
    c.rect(7, 3, 40, 21, gl[4])
    # Diagonal acrylic specular sheen bands
    c.line(10, 18, 22, 6, gl[5])
    c.line(11, 18, 23, 6, gl[6])
    c.line(27, 19, 37, 9, gl[5])
    # Aluminum perimeter frame + white outer target line + navy bottom safety edge pad
    c.frame(7, 3, 40, 20, st[5])
    c.hline(7, 40, 3, wh[6])
    c.frame(9, 5, 38, 19, wh[6])
    c.rect(7, 20, 40, 22, nv[3])
    c.hline(8, 39, 20, bl[4])

    # White Shooter's Square Target Box in Center (x=19..28, y=11..17)
    c.frame(19, 11, 28, 17, wh[6])

    # Breakaway Orange Hoop Rim & Tapered White Cord Net (x=18..29, y=17..28)
    # Mounting bracket plate
    c.rect(22, 17, 25, 19, og[3])
    # Tapered diamond-mesh nylon net hanging below rim (y=20..28)
    for ny in range(20, 29):
        inset = (ny - 20) // 4
        nx0 = 19 + inset
        nx1 = 28 - inset
        for nx in range(nx0, nx1 + 1):
            if (nx + ny) % 2 == 0:
                c.px(nx, ny, wh[6] if nx <= 23 else cw[4])
    # 3/4 Elliptical Orange Steel Rim Ring on top of net (cx=23.5, cy=19.5)
    c.ellipse_ring(23.5, 19.5, 5.0, 2.0, og[4], steps=36)
    c.hline(20, 27, 18, og[5])
    c.hline(20, 27, 21, og[3])

    c.outline_silhouette(nv[0], 5, 1, 42, 62)
    c.shadow_under(14, 36, 61, 62, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-gym-scb (4x2 = 64x32, Class B, hang=True)
# Dark-framed electronic gymnasium scoreboard glowing red home/guest scores and game clock.
# ---------------------------------------------------------------------------
def _draw_digit_3x5(c: Canvas, x: int, y: int, digit: str, col: RGBA, hi: RGBA) -> None:
    glyphs: dict[str, list[str]] = {
        "0": ["111", "101", "101", "101", "111"],
        "1": ["010", "110", "010", "010", "111"],
        "2": ["111", "001", "111", "100", "111"],
        "4": ["101", "101", "111", "001", "001"],
        "7": ["111", "001", "001", "010", "010"],
        "8": ["111", "101", "111", "101", "111"],
    }
    rows = glyphs[digit]
    for dy, row_s in enumerate(rows):
        for dx, ch_b in enumerate(row_s):
            if ch_b == "1":
                c.px(x + dx, y + dy, hi if dy == 0 else col)


def make_gym_scb() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ku = R["kuro"]
    st = R["steel"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    gr = R["green"]
    wh = R["white"]

    # hang=True: Wall-mounted LED gymnasium scoreboard, ZERO ground shadow!
    # Top steel wall-hanger lugs
    c.rect(11, 2, 13, 4, st[3])
    c.rect(50, 2, 52, 4, st[3])

    # Matte-Charcoal Electronic Cabinet with 2px 3/4 Top Rim (x=2..61, y=4..27)
    c.rect(2, 4, 61, 5, ku[4])
    c.hline(2, 61, 4, st[5])
    c.rect(2, 6, 61, 27, ku[1])
    c.frame(2, 6, 61, 27, ku[3])

    # Varsity Navy & Crimson Top Header Strip (x=4..59, y=7..9)
    c.rect(4, 7, 59, 9, nv[2])
    c.hline(4, 59, 9, rd[3])

    # Three Recessed Dark LED Matrix Bays + White Section Borders
    # Left: HOME score bay (x=5..20, y=11..24)
    c.rect(5, 11, 20, 24, ku[0])
    c.frame(5, 11, 20, 24, ku[3])
    # Center: GAME CLOCK & PERIOD bay (x=22..41, y=11..24)
    c.rect(22, 11, 41, 24, ku[0])
    c.frame(22, 11, 41, 18, wh[5])
    # Right: GUEST score bay (x=43..58, y=11..24)
    c.rect(43, 11, 58, 24, ku[0])
    c.frame(43, 11, 58, 24, ku[3])

    c.outline_silhouette(ku[0], 0, 0, 63, 29)

    # Crisp Glowing 7-Segment LED Scores, Game Clock & Possession Indicators drawn AFTER outline
    # Header tiny "HOME" / "GUEST" white bars
    c.hline(9, 16, 8, wh[6])
    c.hline(28, 35, 8, yl[5])
    c.hline(47, 54, 8, wh[6])
    # HOME score "78" in bright red LEDs
    _draw_digit_3x5(c, 9, 15, "7", rd[4], rd[5])
    _draw_digit_3x5(c, 14, 15, "8", rd[4], rd[5])
    c.px(7, 22, gr[5])  # bonus green LED

    # Center Clock "04:12" in glowing amber-yellow LEDs
    _draw_digit_3x5(c, 24, 12, "0", og[4], yl[5])
    _draw_digit_3x5(c, 28, 12, "4", og[4], yl[5])
    c.px(32, 13, yl[5])
    c.px(32, 15, yl[5])
    _draw_digit_3x5(c, 34, 12, "1", og[4], yl[5])
    _draw_digit_3x5(c, 37, 12, "2", og[4], yl[5])
    # Period "4" & red possession arrow below clock (y=20..23)
    c.px(25, 21, rd[4])
    c.px(26, 21, rd[5])
    c.rect(31, 20, 32, 23, gr[5])
    c.px(37, 21, ku[2])

    # GUEST score "74" in bright red LEDs
    _draw_digit_3x5(c, 47, 15, "7", rd[4], rd[5])
    _draw_digit_3x5(c, 52, 15, "4", rd[4], rd[5])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-gym-crt (2x2 = 32x32, Class B)
# Rolling steel wire sports ball cage cart filled with orange basketballs and white volleyballs.
# ---------------------------------------------------------------------------
def make_gym_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    bl = R["blue"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    dw = R["darkwood"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Four Swivel Rubber Caster Wheels (y=26..29)
    for wx in (6, 24):
        c.rect(wx, 26, wx + 1, 29, ku[2])
        c.px(wx, 26, st[5])
    c.px(9, 26, ku[1])
    c.px(22, 26, ku[1])

    # Back Cage Rim & Interior Bottom Cavity (x=5..26, y=7..25)
    c.rect(5, 8, 26, 25, ku[1])
    c.hline(5, 26, 7, bl[4])

    # Packed Basketballs (orange) & Volleyballs (white/blue/yellow) filling the cage & top mound!
    balls = [
        # Lower layer visible behind wire mesh
        (8.5, 21.5, "bball"),
        (14.0, 22.0, "vball"),
        (19.5, 21.5, "bball"),
        (23.5, 21.5, "vball"),
        # Mid layer
        (8.0, 16.0, "vball"),
        (13.5, 16.5, "bball"),
        (19.0, 16.0, "vball"),
        (23.5, 16.5, "bball"),
        # Top mounded 3/4 opening layer (y=6..13)
        (8.5, 10.5, "bball"),
        (13.5, 9.5, "bball"),
        (18.5, 10.0, "vball"),
        (23.0, 10.5, "bball"),
    ]
    for bx, by, kind in balls:
        if kind == "bball":
            c.ellipse(bx, by, 2.7, 2.6, og[3])
            c.ellipse(bx - 0.5, by - 0.5, 1.6, 1.5, og[4])
            c.px(int(bx - 1), int(by - 1), og[5])
            c.hline(int(bx - 1), int(bx + 1), int(by), dw[1])  # basketball seam
        else:
            c.ellipse(bx, by, 2.6, 2.5, cw[4])
            c.ellipse(bx - 0.5, by - 0.5, 1.6, 1.5, wh[6])
            c.px(int(bx + 1), int(by), bl[4])
            c.px(int(bx), int(by + 1), yl[4])

    # Front & 3/4 Top Blue-Powdercoated Corner Posts + Chrome Wire Mesh Bars OVER the balls!
    # 3/4 Top Cage Rim (y=7..12)
    c.hline(4, 27, 12, bl[5])
    c.vline(4, 7, 26, bl[4])
    c.vline(5, 8, 25, bl[5])
    c.vline(26, 8, 25, bl[3])
    c.vline(27, 7, 26, bl[2])
    c.hline(4, 27, 25, bl[4])

    # Front Chrome Vertical & Horizontal Wire Cage Grid (x=6..25, y=13..24)
    for vx in range(8, 25, 3):
        c.vline(vx, 13, 24, st[5])
    for hy in (16, 20):
        c.hline(6, 25, hy, st[4])

    c.outline_silhouette(st[0], 2, 5, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-gym-vlt (2x2 = 32x32, Class B)
# Layered birch-wood gymnastics vaulting box with tan suede top cushion and springboard.
# ---------------------------------------------------------------------------
def make_gym_vlt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    ch = R["cha"]
    rd = R["red"]
    st = R["steel"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # 6-Tier Trapezoidal Birch Gymnastics Vaulting Box (x=3..24, y=5..26)
    # Flared wooden tiers widening from top (x=6..21) down to floor base (x=3..24)
    tiers = [
        (10, 12, 6, 21),
        (13, 15, 5, 22),
        (16, 18, 5, 22),
        (19, 21, 4, 23),
        (22, 25, 3, 24),
    ]
    for idx, (y0, y1, x0, x1) in enumerate(tiers):
        c_fill = cd[5] if idx % 2 == 0 else cd[4]
        c.rect(x0, y0, x1, y1, c_fill)
        c.hline(x0, x1, y0, cd[6])
        c.hline(x0, x1, y1, wd[3])
        c.vline(x0, y0, y1, cd[6])
        c.vline(x1, y0, y1, wd[3])
        # Hand-grip slot cutouts near left/right ends
        c.hline(x0 + 2, x0 + 3, y0 + 1, wd[1])
        c.hline(x1 - 3, x1 - 2, y0 + 1, wd[1])
    # Non-slip rubber floor pads under vaulting box corners
    c.rect(3, 26, 5, 26, ku[2])
    c.rect(22, 26, 24, 26, ku[2])

    # Plush Tan Suede Padded Saddle Cushion on 3/4 Top (x=6..21, y=5..10 -> 6px rounded top!)
    c.rect(6, 6, 21, 10, ch[5])
    c.rect(7, 5, 20, 8, ch[6])
    c.hline(8, 19, 5, ch[7])
    c.hline(6, 21, 10, ch[3])  # leather welt seam

    # Curved Red-Carpeted Gymnastics Springboard positioned in front-right (x=15..29, y=21..29)
    # Lower wooden base skid & steel coil spring
    c.hline(15, 28, 28, cd[3])
    c.vline(26, 25, 27, st[5])  # coiled steel spring at high end
    c.vline(27, 25, 27, st[3])
    # Angled springboard ramp with red non-slip carpet top
    c.poly([(15, 27), (28, 22), (29, 24), (16, 28)], rd[3])
    c.line(15, 26, 28, 21, rd[4])
    c.line(16, 28, 29, 24, cd[5])  # birch ramp side edge

    c.outline_silhouette(wd[0], 1, 3, 30, 30)
    c.shadow_under(4, 29, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-gym-mat (3x2 = 48x32, Class B)
# Thick folded royal-blue vinyl gymnastics landing safety mat on hardwood floor.
# ---------------------------------------------------------------------------
def make_gym_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    bl = R["blue"]
    nv = R["navy"]
    ku = R["kuro"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Thick Two-Layer Folded Royal-Blue Vinyl Safety Landing Mat (x=3..44, y=8..27)
    # 3/4 Broad Cushioned Top Plane divided into 3 stitched folding sections (x=4..43, y=8..19)
    c.rect(3, 9, 44, 20, bl[3])
    c.rect(4, 8, 43, 19, bl[4])
    c.hline(5, 42, 8, bl[5])  # top-left vinyl sheen
    c.vline(4, 9, 19, bl[5])

    # Stitched panel folding grooves across 3/4 top surface (x=17 and x=30)
    for fx in (17, 30):
        c.vline(fx, 8, 19, nv[2])
        c.vline(fx + 1, 8, 19, bl[5])
    # Crisp white corner athletic stencil mark ("GYM" / size tag)
    c.hline(7, 10, 17, wh[5])

    # Thick Accordion-Folded Front & Side Vinyl Edge (y=20..27 -> two 4px foam layers!)
    # Upper folded foam slab edge (y=20..23)
    c.rect(3, 20, 44, 23, bl[2])
    c.hline(4, 43, 20, bl[4])
    # Fold crease shadow between upper & lower mat slabs (y=23)
    c.hline(3, 44, 23, nv[1])
    # Lower foam slab edge (y=24..27)
    c.rect(3, 24, 44, 27, nv[3])
    c.hline(4, 43, 24, bl[3])

    # Reinforced dark-navy vinyl corner protectors & black nylon carry handles
    for cx0, cx1 in ((3, 5), (42, 44)):
        c.rect(cx0, 20, cx1, 27, nv[2])
    for hx in (10, 23, 36):
        c.hline(hx, hx + 2, 22, ku[1])
        c.hline(hx, hx + 2, 26, ku[1])

    c.outline_silhouette(nv[0], 1, 6, 46, 29)
    c.shadow_under(5, 45, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-gym-net (4x3 = 64x48, Class C)
# Pair of steel floor-socket volleyball poles stretching a taut white-banded court net across.
# ---------------------------------------------------------------------------
def make_gym_net() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Taut Stretched Volleyball Net Mesh between Poles (x=9..54, y=9..26)
    # Open diamond/grid dark cord mesh (transparent holes preserved so court floor shows through!)
    for ny in range(11, 25):
        for nx in range(9, 55):
            if nx % 3 == 0 or ny % 3 == 0:
                c.px(nx, ny, ku[2] if (nx + ny) % 2 == 0 else ku[3])

    # Crisp White Canvas Top Headband (y=9..10) & Bottom Tension Tape (y=25..26)
    c.rect(8, 9, 55, 10, wh[6])
    c.hline(8, 55, 10, cw[4])
    c.hline(8, 55, 25, wh[5])
    c.hline(8, 55, 26, cw[3])
    # Tension cables extending to left & right poles
    c.hline(7, 8, 9, st[5])
    c.hline(55, 56, 9, st[5])

    # Red-and-White Striped Fiberglass Sideline Antennas (x=11 and x=52, y=3..25)
    for ax in (11, 52):
        for ay in range(3, 26):
            acol = rd[4] if ((ay - 3) // 2) % 2 == 0 else wh[6]
            c.px(ax, ay, acol)

    # Left & Right Heavy Floor-Socket Steel Uprights with Royal-Blue Safety Pads (x=4..8, x=55..59)
    for px_c, is_right in ((6, False), (57, True)):
        # Brass/chrome floor socket cover plate (y=42..45)
        c.ellipse(px_c, 43.5, 3.2, 1.5, st[4])
        c.hline(px_c - 2, px_c + 1, 43, st[6])
        # Upper chrome steel pole (y=6..21)
        c.rect(px_c - 1, 6, px_c + 1, 21, st[4])
        c.vline(px_c - 1, 6, 21, st[6])
        c.hline(px_c - 1, px_c + 1, 6, wh[6])  # top pulley cap
        # Lower royal-blue padded safety wrap (y=22..42)
        c.rect(px_c - 2, 22, px_c + 2, 42, bl[3])
        c.vline(px_c - 2, 22, 42, bl[4])
        c.vline(px_c - 1, 22, 42, bl[5])
        c.vline(px_c + 2, 22, 42, nv[2])
        if is_right:
            # Net tension crank winch handle on outer right post (x=59..60, y=19..21)
            c.rect(59, 19, 60, 20, st[5])
            c.px(60, 21, ku[2])

    # Outline only the two poles + top/bottom white bands so interior net holes stay airy!
    c.outline_silhouette(nv[0], 1, 4, 10, 46)
    c.outline_silhouette(nv[0], 53, 4, 62, 46)
    c.hline(9, 54, 8, ku[1])
    c.hline(9, 54, 27, ku[1])

    c.shadow_ellipse(6.5, 44.8, 3.6, 1.5, sh)
    c.shadow_ellipse(57.5, 44.8, 3.6, 1.5, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-gym-blc (5x3 = 80x48, Class C)
# Three-tier retractable wooden gymnasium spectator bleachers with red safety side rails.
# ---------------------------------------------------------------------------
def make_gym_blc() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Rear Crimson Safety Backrest Guardrail along Top Tier (x=4..75, y=4..9)
    c.hline(4, 75, 4, rd[4])
    c.hline(4, 75, 5, rd[2])
    for px_r in range(6, 75, 11):
        c.vline(px_r, 5, 9, rd[3])

    # Three Stepped Retractable Wooden Bleacher Tiers receding in 3/4 view:
    # Tier 3 (Top/Back): y=9..17, x=5..74
    # Tier 2 (Middle):   y=20..28, x=4..75
    # Tier 1 (Front/Low): y=31..40, x=3..76
    tiers = [
        (5, 74, 9, 14, 15, 19),
        (4, 75, 20, 25, 26, 30),
        (3, 76, 31, 36, 37, 43),
    ]
    for t_idx, (x0, x1, sy0, sy1, fy0, fy1) in enumerate(tiers):
        # 3/4 Varnished Birch/Maple Bench Seat Plank Top Plane (6px deep!)
        c.rect(x0, sy0, x1, sy1, cd[5])
        c.hline(x0, x1, sy0, cd[6])
        # Plank board seam & warm maple grain accents
        c.hline(x0, x1, sy0 + 3, fw[4])
        for gx in range(x0 + 5, x1 - 4, 12):
            c.hline(gx, gx + 5, sy0 + 1, cd[6])
            c.hline(gx + 3, gx + 8, sy0 + 4, fw[5])
        # Front plank edge fascia (2px)
        c.rect(x0, sy1 + 1, x1, sy1 + 2, fw[3])
        c.hline(x0, x1, sy1 + 1, fw[4])

        # Dark Retractable Steel Riser & Footboard Cavity below plank
        c.rect(x0 + 1, fy0 + 2, x1 - 1, fy1, ku[1])
        for sx in range(x0 + 6, x1 - 4, 11):
            c.vline(sx, fy0 + 2, fy1, st[3])
        if t_idx == 2:
            # Front bottom retractable wheel carriages & rubber floor stops (y=42..44)
            for wx in range(8, 74, 13):
                c.rect(wx, 42, wx + 2, 44, ku[2])
                c.px(wx + 1, 43, st[4])

    # Central Anti-Slip Aisle Stairway with Yellow Safety Nosing (x=36..43, y=10..44)
    for sy_step in (11, 16, 22, 27, 33, 39):
        c.rect(36, sy_step, 43, sy_step + 3, ku[2])
        c.hline(36, 43, sy_step, yl[4])  # high-vis yellow step nosing
        c.vline(36, sy_step, sy_step + 3, st[4])
        c.vline(43, sy_step, sy_step + 3, st[3])

    # Left & Right Stepped Crimson Tubular Steel Safety Side Guardrails
    for side_x, is_left in ((3, True), (75, False)):
        col_hi = rd[4] if is_left else rd[3]
        col_lo = rd[2]
        # Stepped diagonal handrail descending from back top (y=5) to front bottom (y=35)
        c.line(side_x + (2 if is_left else -1), 5, side_x, 26, col_hi)
        c.line(side_x + (2 if is_left else -1), 6, side_x, 27, col_lo)
        c.vline(side_x, 26, 43, col_hi)
        c.vline(side_x + 1, 26, 43, col_lo)
        c.vline(side_x + (2 if is_left else -1), 5, 18, col_hi)

    c.outline_silhouette(wd[0], 1, 2, 78, 46)
    c.shadow_under(4, 77, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-gym-hrd (2x2 = 32x32, Class B)
# Lightweight white-and-crimson striped track training hurdle on steel L-feet.
# ---------------------------------------------------------------------------
def make_gym_hrd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    bl = R["blue"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Rear Staggered Second Training Hurdle (x=7..28, y=4..21) for rich 3/4 set depth
    c.hline(8, 12, 20, st[2])
    c.hline(23, 27, 20, st[2])
    c.vline(9, 8, 20, st[3])
    c.vline(26, 8, 20, st[3])
    c.rect(7, 4, 28, 7, cw[4])
    for sx in (8, 15, 22):
        c.rect(sx, 4, sx + 2, 7, rd[2])

    # Foreground Track Hurdle: Tubular Steel L-Feet Skids extending back in 3/4 view (y=23..29)
    # Left L-foot skid (x=4..9, y=24..29) + Right L-foot skid (x=22..27, y=24..29)
    c.line(9, 24, 5, 29, st[5])
    c.line(10, 24, 6, 29, st[3])
    c.line(25, 24, 21, 29, st[5])
    c.line(26, 24, 22, 29, st[3])
    # Blue sliding counterweight blocks & rubber end caps on L-feet
    c.rect(6, 27, 8, 28, bl[4])
    c.rect(22, 27, 24, 28, bl[4])
    c.px(5, 29, ku[2])
    c.px(21, 29, ku[2])
    # Horizontal bottom cross-brace tube joining uprights (x=9..25, y=24..25)
    c.hline(9, 25, 24, st[5])
    c.hline(9, 25, 25, st[3])

    # Telescoping Aluminum Vertical Uprights with Height-Adjustment Pin Holes (x=8..9, x=24..25, y=14..25)
    for ux in (8, 24):
        c.rect(ux, 18, ux + 1, 24, st[4])
        c.vline(ux, 18, 24, st[6])
        c.rect(ux, 14, ux + 1, 17, cw[5])
        c.px(ux + 1, 20, ku[1])  # spring button hole
        c.px(ux + 1, 22, ku[1])

    # Crisp White-and-Crimson Striped Top Hurdle Crossbar (x=3..26, y=10..14)
    c.rect(3, 10, 26, 14, wh[6])
    c.hline(3, 26, 10, wh[6])
    c.hline(3, 26, 14, cw[3])
    # Diagonal crimson warning stripes across top board
    for rx in (5, 11, 17, 23):
        c.poly([(rx, 10), (rx + 2, 10), (rx + 1, 14), (rx - 1, 14)], rd[3])
        c.px(rx, 10, rd[4])

    c.outline_silhouette(ku[0], 1, 2, 30, 30)
    c.shadow_under(5, 26, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-gym-bnc (3x2 = 48x32, Class B)
# Low wooden team bench lined with folded towels and a large orange Gatorade water cooler.
# ---------------------------------------------------------------------------
def make_gym_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    bl = R["blue"]
    tl = R["teal"]
    og = R["orange"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Left/Center: Low Varnished Hardwood Team Bench (x=3..33, y=14..28)
    # Powder-coated dark steel bench legs (y=20..28)
    for lx in (6, 18, 29):
        c.rect(lx, 20, lx + 1, 28, ku[2])
        c.vline(lx, 20, 28, ku[4])
    c.hline(7, 29, 25, ku[2])

    # 3/4 Slatted Hardwood Seat Plank (x=3..33, y=14..19 -> 6px deep plank + 1px front lip)
    c.rect(3, 14, 33, 19, cd[5])
    c.hline(3, 33, 14, cd[6])
    c.hline(3, 33, 16, fw[4])  # two-slat center gap line
    c.hline(3, 33, 19, fw[3])

    # Props resting on Team Bench:
    # 1) Folded white & varsity-blue sweat towels on left (x=5..12, y=11..16)
    c.rect(5, 13, 12, 16, bl[4])
    c.hline(5, 12, 13, bl[5])
    c.rect(6, 11, 11, 13, wh[6])
    c.hline(6, 11, 12, wh[5])
    # 2) Coach's tactical clipboard in center (x=15..20, y=14..18)
    c.rect(15, 14, 20, 18, wd[4])
    c.rect(16, 15, 19, 17, wh[6])
    c.px(17, 14, st[6])  # metal clip
    # 3) Squeeze sports water bottles (x=24..28, y=10..16)
    c.rect(24, 12, 25, 16, tl[4])
    c.hline(24, 25, 11, ku[2])
    c.px(24, 10, wh[6])
    c.rect(27, 13, 28, 16, bl[4])
    c.hline(27, 28, 12, wh[6])

    # Right: Large Orange Insulated Cylindrical Gatorade Team Cooler on Stand (x=35..45, y=4..28)
    # Compact dark-steel cooler stand legs (y=20..28)
    c.rect(36, 20, 44, 21, ku[3])
    c.vline(36, 21, 28, ku[3])
    c.vline(44, 21, 28, ku[2])
    c.hline(36, 44, 25, ku[2])

    # Bright-Orange Ribbed Cylindrical Cooler Barrel (x=36..44, y=7..20)
    c.rect(36, 7, 44, 20, og[3])
    c.rect(37, 7, 41, 20, og[4])
    c.vline(37, 8, 19, og[5])
    # Horizontal molded strength ribs & white athletic lightning/stripe band
    c.hline(36, 44, 13, wh[6])
    c.hline(36, 44, 14, og[2])
    # White side bail handles (x=35 and x=45, y=10..12)
    c.vline(35, 10, 12, wh[5])
    c.vline(45, 10, 12, wh[4])
    # Recessed push-button drink spigot near bottom front (x=39..41, y=18..20)
    c.rect(39, 18, 41, 19, ku[1])
    c.px(40, 18, rd[4])
    c.px(40, 19, wh[6])

    # Tight Screw-On White Cooler Lid in 3/4 Ellipse (x=36..44, y=4..7)
    c.ellipse(40.0, 6.2, 4.4, 1.8, wh[5])
    c.ellipse(40.0, 5.5, 4.2, 1.5, wh[6])

    c.outline_silhouette(wd[0], 1, 2, 46, 30)
    c.shadow_under(5, 45, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-gym-mrk (4x3 = 64x48, Class C, decal=True)
# Flat painted gymnasium center-court circle emblem in crimson and gold on varnished hardwood.
# ---------------------------------------------------------------------------
def make_gym_mrk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    fw = R["floorwood"]
    cd = R["cedar"]
    mp = R["maple"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]

    # decal=True: Flat painted center-court circle emblem on varnished maple hardwood, ZERO cast shadow!
    cx, cy = 31.5, 23.5
    rx_o, ry_o = 27.5, 19.0

    # Center division court line stubs extending slightly top & bottom (x=30..33, y=1..46)
    c.rect(31, 1, 32, 46, wh[5])

    # Outer White Court Line + Deep Crimson Ring Band
    c.ellipse(cx, cy, rx_o, ry_o, wh[5])
    c.ellipse(cx, cy, rx_o - 1.5, ry_o - 1.2, mp[2])
    c.ellipse(cx, cy, rx_o - 2.5, ry_o - 2.0, rd[2])
    c.ellipse(cx, cy, rx_o - 5.5, ry_o - 4.2, yl[4])

    # Inner Varnished Golden Maple Hardwood Parquet Circle (low-contrast walkable wood strips)
    rx_i, ry_i = rx_o - 7.0, ry_o - 5.3
    for y in range(4, 44):
        plank_band = (y // 3) % 3
        for x in range(6, 58):
            dx = (x - cx) / rx_i
            dy = (y - cy) / ry_i
            if dx * dx + dy * dy <= 1.0:
                if plank_band == 0:
                    col = cd[5] if ((x // 8) % 2 == 0) else cd[4]
                elif plank_band == 1:
                    col = fw[4] if (((x + 4) // 8) % 2 == 0) else cd[5]
                else:
                    col = cd[4] if (((x + 2) // 8) % 2 == 0) else fw[4]
                c.px(x, y, col)

    # Center division line subtle continuation behind crest
    c.vline(31, 6, 41, wh[4])
    c.vline(32, 6, 41, wh[4])

    # Flat Painted Varsity Crimson-and-Gold Crest Shield & Wings in Center (x=18..45, y=14..33)
    # Gold varsity wings flanking shield
    c.poly([(16, 21), (24, 21), (24, 25), (18, 25)], yl[4])
    c.hline(17, 23, 22, yl[5])
    c.poly([(39, 21), (47, 21), (45, 25), (39, 25)], yl[4])
    c.hline(40, 46, 22, yl[5])

    # Crimson & Gold Varsity Shield Crest (x=24..39, y=14..33)
    c.poly([(24, 15), (39, 15), (39, 25), (31.5, 33), (24, 25)], yl[4])
    c.poly([(25, 16), (38, 16), (38, 24.5), (31.5, 31.5), (25, 24.5)], mp[2])
    c.poly([(26, 17), (37, 17), (37, 24), (31.5, 30), (26, 24)], rd[2])

    # Bold Gold Varsity "M / Star" Monogram inside Shield
    c.vline(28, 19, 25, yl[5])
    c.vline(35, 19, 25, yl[5])
    c.line(28, 19, 31, 23, yl[5])
    c.line(35, 19, 32, 23, yl[5])
    c.hline(30, 33, 27, wh[5])

    # Clean flat court outer edge ring
    c.ellipse_ring(cx, cy, rx_o, ry_o, cd[3], steps=120)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-gym-hop", 3, 4, "Class C", make_gym_hop),
    ("mc-w02-gym-scb", 4, 2, "Class B (hang)", make_gym_scb),
    ("mc-w02-gym-crt", 2, 2, "Class B", make_gym_crt),
    ("mc-w02-gym-vlt", 2, 2, "Class B", make_gym_vlt),
    ("mc-w02-gym-mat", 3, 2, "Class B", make_gym_mat),
    ("mc-w02-gym-net", 4, 3, "Class C", make_gym_net),
    ("mc-w02-gym-blc", 5, 3, "Class C", make_gym_blc),
    ("mc-w02-gym-hrd", 2, 2, "Class B", make_gym_hrd),
    ("mc-w02-gym-bnc", 3, 2, "Class B", make_gym_bnc),
    ("mc-w02-gym-mrk", 4, 3, "Class C (decal)", make_gym_mrk),
]


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 368, 412
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b05 Indoor Gymnasium & Court Gear (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc02_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
