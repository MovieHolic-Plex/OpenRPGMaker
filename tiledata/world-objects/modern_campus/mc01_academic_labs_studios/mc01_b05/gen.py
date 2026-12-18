#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b05.

Slug: mc01_academic_labs_studios / Batch: mc01_b05
Title: 음악·밴드 합주실 그랜드피아노·드럼·앰프·악보대 (10)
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

from objectgen_v2.palette import load_palette  # noqa: E402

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
# 1. mc-w01-mus-pno (4x3 = 64x48, Class C)
# Glossy charcoal-ebony baby grand piano with propped lid, brass pedals, and
# ivory keys.
# ---------------------------------------------------------------------------
def make_mus_pno() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ku = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cr = R["cream"]
    fw = R["floorwood"]
    yl = R["yellow"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Rear Third Tail Leg (3/4 depth offset, x=23..25, y=28..38)
    c.rect(23, 28, 25, 37, ku[1])
    c.vline(23, 28, 37, ku[3])
    c.px(24, 38, yl[4])  # brass caster

    # Central Ebony Pedal Lyre & 3 Gleaming Brass Pedals (x=28..34, y=32..44)
    c.vline(29, 32, 42, ku[2])
    c.vline(33, 32, 42, ku[1])
    c.rect(28, 42, 34, 43, ku[2])
    # Brass pedal rods & 3 brass pedals (una corda, sostenuto, damper)
    c.vline(31, 33, 41, yl[3])
    c.px(29, 44, yl[4])
    c.px(31, 44, yl[5])
    c.px(33, 44, yl[4])

    # Curved Baby-Grand S-Rim Body & Soundboard Cavity (y=12..30)
    # Rounded tail at back-left (cx=22, cy=17, rx=14, ry=5) sweeping into S-curve right waist & wider front keyboard bed!
    c.ellipse(23.0, 17.0, 15.0, 5.2, ku[2])
    c.poly([(8, 17), (38, 16), (43, 21), (54, 24), (54, 29), (8, 29)], ku[1])
    # Glossy vertical outer rim walls (y=18..28) with high-contrast lacquer specular sheen!
    c.rect(8, 18, 12, 28, ku[3])
    c.vline(9, 18, 28, ku[5])
    c.vline(40, 19, 25, ku[4])  # S-curve waist reflection!

    # Open Golden Spruce Soundboard & Cast-Bronze Harp Frame Inside Rim (x=11..49, y=14..24)
    c.ellipse(23.5, 17.2, 12.8, 3.8, fw[4])
    c.poly([(11, 17), (36, 16), (41, 21), (50, 24), (11, 24)], yl[3])
    # Crimson felt hitch-pin rail & diagonal silver steel piano strings!
    c.line(12, 16, 35, 16, rd[3])
    for sx in range(14, 44, 3):
        c.line(sx, 23, max(12, sx - 6), 16, st[5])
    # Golden cast-iron harp struts
    c.line(18, 24, 22, 15, yl[4])
    c.line(31, 24, 29, 16, yl[5])

    # Propped Open Glossy Charcoal-Ebony Grand Lid Wing (angled up from left spine! y=2..18)
    c.poly([(8, 17), (8, 5), (22, 2), (37, 4), (41, 9), (49, 13), (37, 16)], ku[1])
    c.poly([(9, 16), (9, 6), (22, 3), (36, 5), (40, 9), (47, 13), (36, 15)], ku[2])
    # Razor-sharp glossy lacquer diagonal mirror reflection bands across open lid!
    c.line(13, 14, 23, 4, ku[5])
    c.line(14, 14, 24, 4, cw[4])
    c.line(27, 14, 35, 6, ku[4])
    # Edge highlight of open lid & diagonal Brass Prop Stick supporting lid on right (x=42..47, y=12..23)
    c.line(22, 2, 37, 4, ku[5])
    c.line(37, 4, 49, 13, ku[6])
    c.line(46, 13, 42, 23, yl[4])
    c.line(47, 13, 43, 23, yl[5])

    # Upright Ebony Music Desk & Open 2-Page Orchestral Score Above Keyboard (x=22..40, y=18..24)
    c.rect(22, 19, 40, 24, ku[2])
    c.hline(22, 40, 19, ku[4])
    c.rect(25, 18, 30, 23, wh[6])  # left score page
    c.rect(31, 18, 36, 23, cr[6])  # right score page
    c.hline(26, 29, 20, ku[3])
    c.hline(32, 35, 20, ku[3])
    c.hline(26, 29, 22, ku[3])
    c.hline(32, 35, 22, ku[3])

    # Front 88-Key Ivory & Ebony Keyboard Bed + Cheek Blocks (x=7..55, y=25..32)
    c.rect(7, 25, 55, 32, ku[1])
    c.rect(7, 25, 10, 31, ku[3])   # left glossy cheek block
    c.vline(8, 25, 31, ku[5])
    c.rect(52, 25, 55, 31, ku[2])  # right cheek block
    # Gleaming 88 white ivory keys (x=11..51, y=26..29) + keybed front rail (y=30..32)
    c.rect(11, 26, 51, 29, wh[6])
    c.hline(11, 51, 29, cr[5])
    # Grouped 2-and-3 black ebony sharp/flat keys along y=26..27
    for kx in range(12, 50):
        mod = (kx - 12) % 7
        if mod in (0, 2, 4, 5):
            c.vline(kx, 26, 27, ku[0])
    # Glossy front keyslip rail with golden piano maker script logo in center!
    c.hline(7, 55, 30, ku[4])
    c.hline(29, 33, 31, yl[4])

    # Front Turned Ebony Legs & Brass Wheel Casters (x=9..12 and x=50..53, y=33..44)
    for lx in (9, 50):
        c.rect(lx, 33, lx + 2, 43, ku[2])
        c.vline(lx, 33, 42, ku[4])
        c.hline(lx, lx + 2, 35, ku[5])
        c.rect(lx, 43, lx + 1, 44, yl[4])

    c.outline_silhouette(ku[0], 5, 1, 57, 46)
    c.shadow_under(9, 55, 44, 46, sh)
    c.shadow_ellipse(26.0, 39.5, 14.0, 3.0, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-mus-drm (3x2 = 48x32, Class B)
# Five-piece rock drum kit with crimson bass drum, snare, toms, and gleaming
# brass cymbals.
# ---------------------------------------------------------------------------
def make_mus_drm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Chrome Tripod Hardware Stands for Hi-Hat (left), Snare, Floor Tom & Boom Cymbals (y=12..28)
    for sx, lx0, lx1 in ((7, 4, 10), (13, 10, 16), (39, 36, 43)):
        c.vline(sx, 8, 27, st[4])
        c.line(sx, 24, lx0, 28, st[5])
        c.line(sx, 24, lx1, 28, st[3])

    # 1. Left Steel Snare Drum on Stand (x=9..16, y=15..20)
    c.rect(9, 16, 16, 19, st[4])
    c.vline(10, 16, 19, wh[6])
    c.ellipse(12.5, 15.8, 3.8, 1.4, wh[6])  # batter drumhead
    c.hline(9, 16, 19, st[2])

    # 2. Right Crimson Floor Tom on 3 Chrome Legs (x=31..39, y=16..26)
    c.vline(31, 22, 28, st[4])
    c.vline(39, 22, 28, st[3])
    c.rect(31, 17, 39, 25, rd[2])
    c.rect(32, 17, 34, 25, rd[4])  # glossy crimson shell highlight
    c.vline(35, 18, 24, st[5])     # chrome tension lug
    c.ellipse(35.0, 16.8, 4.2, 1.5, wh[6])
    c.hline(31, 39, 25, st[4])

    # 3. Centerpiece 22-inch Crimson Bass Kick Drum (cx=23.5, cy=21.5, rx=6.5, ry=6.2)
    # Kick spurs
    c.line(17, 25, 15, 28, st[4])
    c.line(30, 25, 32, 28, st[3])
    # 3/4 Top crimson bass drum shell depth peeking behind front hoop (y=13..18)
    c.ellipse(23.5, 16.5, 6.2, 3.5, mp[2])
    c.rect(18, 14, 28, 17, rd[3])
    c.hline(20, 26, 14, rd[4])
    # Front circular bass drum hoop & cream-white resonant head!
    c.ellipse(23.5, 21.8, 6.4, 6.0, ku[2])
    c.ellipse(23.5, 21.8, 5.4, 5.0, cr[5])
    c.ellipse(23.0, 21.2, 4.0, 3.6, wh[6])
    # Classic black port-hole & band logo bar on kick head
    c.rect(25, 23, 26, 24, ku[0])
    c.hline(21, 26, 20, ku[1])

    # 4 & 5. Twin Mounted Crimson Rack Toms above Bass Drum (High Tom x=15..22, Mid Tom x=24..31, y=9..15)
    c.vline(23, 11, 15, st[5])  # dual tom mount post
    for tx0, tx1 in ((15, 22), (24, 31)):
        c.rect(tx0, 10, tx1, 14, rd[2])
        c.rect(tx0 + 1, 10, tx0 + 2, 14, rd[4])
        c.hline(tx0, tx1, 14, st[4])
        tcx = (tx0 + tx1) / 2.0
        c.ellipse(tcx, 9.8, 3.6, 1.3, wh[6])
        c.ellipse_ring(tcx, 9.8, 3.7, 1.4, st[5], steps=20)

    # Gleaming Brass Cymbals!
    # Left Hi-Hat Twin Brass Discs (cx=7.0, cy=12.5, rx=3.8, ry=1.2)
    c.ellipse(7.0, 12.8, 3.8, 1.1, og[3])
    c.ellipse(7.0, 12.0, 3.8, 1.1, yl[4])
    c.hline(5, 8, 12, yl[5])

    # Upper-Left Crash Cymbal on Boom Arm (cx=12.0, cy=5.5, rx=5.2, ry=1.7)
    c.line(7, 9, 12, 5, st[5])
    c.ellipse(12.0, 5.5, 5.2, 1.7, yl[3])
    c.ellipse(11.5, 5.3, 3.8, 1.1, yl[5])
    c.px(12, 5, wh[6])  # cymbal bell glint

    # Upper-Right 20" Ride Cymbal on Boom Arm (cx=37.5, cy=7.2, rx=5.8, ry=2.0)
    c.line(39, 11, 37, 7, st[5])
    c.ellipse(37.5, 7.2, 5.8, 2.0, yl[3])
    c.ellipse(36.8, 7.0, 4.2, 1.3, yl[5])
    c.px(37, 6, wh[6])

    c.outline_silhouette(ku[0], 2, 2, 45, 29)
    c.shadow_under(4, 44, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-mus-amp (2x2 = 32x32, Class B)
# Stacked black guitar tube amplifier head and twin-speaker cabinet with gold
# control panel.
# ---------------------------------------------------------------------------
def make_mus_amp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    wh = R["white"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Lower 2x12 Twin-Speaker Guitar Cabinet (x=4..27, y=13..28)
    c.rect(4, 13, 27, 28, ku[2])
    c.vline(4, 13, 28, ku[4])
    # Metal protective corner caps
    for cx_p, cy_p in ((4, 13), (27, 13), (4, 28), (27, 28)):
        c.px(cx_p, cy_p, st[4])

    # Recessed Woven Charcoal Grille Cloth Frame (x=6..25, y=15..26)
    c.rect(6, 15, 25, 26, ku[1])
    c.frame(5, 14, 26, 27, yl[3])  # classic gold piping around speaker grille!
    # Twin 12-inch round speaker cones & dustcaps subtly visible through grille mesh
    for scx in (11.0, 20.0):
        c.ellipse(scx, 20.8, 4.0, 4.2, ku[2])
        c.ellipse_ring(scx, 20.8, 3.8, 4.0, ku[3], steps=24)
        c.ellipse(scx, 20.8, 1.3, 1.3, ku[3])
    # Grille weave texture & iconic white script amplifier badge in center
    for gy in range(16, 26, 2):
        for gx in range(7, 25, 2):
            c.px(gx, gy, ku[2])
    c.hline(13, 18, 17, wh[6])

    # Upper Tube Amplifier Head Stacked on Cabinet (x=6..25, y=4..12)
    # Rubber top carry strap handle (x=13..18, y=3)
    c.hline(13, 18, 3, ku[3])
    c.px(12, 4, st[5])
    c.px(19, 4, st[5])
    # 3/4 Black Tolex Amp Head Top Plane (x=6..25, y=4..7)
    c.rect(6, 4, 25, 7, ku[3])
    c.hline(6, 25, 4, ku[5])
    c.hline(10, 21, 6, ku[1])  # top tube heat vent grille!

    # Amp Head Front Chassis & Brushed-Gold Brass Control Panel (x=6..25, y=8..12)
    c.rect(6, 8, 25, 12, ku[1])
    c.rect(8, 9, 23, 11, yl[4])
    c.hline(8, 23, 9, yl[5])
    # Miniature black EQ / Gain / Master rotary knobs & input jack
    for kx in (10, 12, 14, 16, 18, 20):
        c.px(kx, 10, ku[0])

    c.outline_silhouette(ku[0], 3, 2, 28, 29)
    c.shadow_under(5, 28, 29, 30, sh)

    # Glowing ruby tube-amp pilot jewel LED AFTER outline
    c.px(22, 10, rd[4])
    c.px(22, 9, rd[5])
    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-mus-syn (3x2 = 48x32, Class B)
# Electronic 88-key music synthesizer keyboard mounted on black steel X-stand
# with sheet music.
# ---------------------------------------------------------------------------
def make_mus_syn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    tl = R["teal"]
    og = R["orange"]
    pk = R["pink"]
    gn = R["green"]
    sh = R["asphalt"][0]

    # Double-Braced Black Steel X-Stand & Sustain Pedal (x=10..37, y=16..28)
    c.line(13, 16, 34, 28, ku[3])
    c.line(14, 16, 35, 28, ku[2])
    c.line(34, 16, 13, 28, ku[3])
    c.line(33, 16, 12, 28, ku[4])
    # Center circular locking clutch disc at (23.5, 22)
    c.rect(22, 21, 25, 23, st[4])
    c.px(23, 22, ku[1])
    # Horizontal rubber-capped stabilizer floor bars + chrome sustain pedal
    c.rect(9, 27, 16, 28, ku[2])
    c.rect(31, 27, 38, 28, ku[2])
    c.rect(22, 27, 25, 28, ku[1])
    c.px(23, 27, st[5])  # chrome damper pedal tongue

    # Detachable Music Rest & Open 2-Page Sheet Music at Top Center (x=18..29, y=3..9)
    c.rect(18, 4, 29, 9, ku[2])
    c.rect(19, 3, 23, 8, wh[6])
    c.rect(24, 3, 28, 8, cr[6])
    for sy in (5, 7):
        c.hline(20, 22, sy, ku[3])
        c.hline(25, 27, sy, ku[3])

    # Sleek 88-Key Synthesizer Workstation Chassis (x=3..44, y=9..16)
    c.rect(3, 9, 44, 16, ku[2])
    c.hline(3, 44, 9, ku[4])
    c.vline(3, 9, 16, ku[4])
    c.hline(3, 44, 16, ku[1])

    # Left pitch-bend & modulation wheels (x=5..6, y=12..14)
    c.vline(5, 12, 14, ku[4])
    c.vline(6, 12, 14, ku[4])
    # Top synth control panel: rotary encoders (left), central OLED screen (x=21..26), drum pads (right)
    for kx in (9, 11, 13, 15, 17):
        c.px(kx, 10, st[5])
    c.rect(21, 10, 26, 11, ku[0])

    # Crisp 88-Key Ivory & Ebony Synth Keybed (x=8..42, y=12..15)
    c.rect(8, 12, 42, 14, wh[6])
    c.hline(8, 42, 15, cr[4])  # key front tips
    for kx in range(9, 41):
        mod = (kx - 9) % 7
        if mod in (0, 2, 4, 5):
            c.vline(kx, 12, 13, ku[0])

    c.outline_silhouette(ku[0], 2, 2, 45, 29)
    c.shadow_under(9, 39, 29, 30, sh)

    # Glowing cyan OLED waveform screen & backlit RGB beat pads AFTER outline
    c.hline(22, 25, 10, tl[5])
    c.px(23, 11, gn[5])
    c.px(31, 10, og[4])
    c.px(33, 10, pk[4])
    c.px(35, 10, tl[5])
    c.px(5, 13, og[4])  # backlit mod wheel accent
    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-mus-gtr (2x2 = 32x32, Class B)
# Multi-guitar wooden floor rack holding a sunburst acoustic, red electric,
# and blue bass guitar.
# ---------------------------------------------------------------------------
def make_mus_gtr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    bl = R["blue"]
    sh = R["asphalt"][0]

    # Wooden Multi-Guitar Floor Rack Frame (x=3..28, y=10..28)
    # Padded upper neck yoke bar (y=10..11)
    c.hline(4, 27, 10, cd[4])
    c.hline(4, 27, 11, ku[2])
    # Side wooden A-posts & lower padded cradle rails (y=24..28)
    c.rect(3, 10, 4, 28, wd[3])
    c.vline(3, 10, 28, cd[5])
    c.rect(27, 10, 28, 28, wd[2])
    c.rect(4, 25, 27, 27, ku[2])  # foam body cradle
    c.hline(3, 28, 27, cd[4])

    # Guitar 1 (Left, x=5..11): Sunburst Dreadnought Acoustic Guitar!
    # Headstock & rosewood neck (x=7..8, y=3..14)
    c.rect(7, 3, 8, 5, dw[3])
    c.px(6, 4, st[5])
    c.vline(7, 6, 15, dw[2])
    c.vline(8, 6, 15, st[5])
    # Hourglass dreadnought body (x=5..11, y=14..25)
    c.ellipse(8.0, 17.0, 2.6, 2.5, dw[2])
    c.ellipse(8.0, 22.0, 3.2, 3.4, dw[2])
    c.ellipse(8.0, 17.0, 1.8, 1.8, og[4])
    c.ellipse(8.0, 22.0, 2.3, 2.5, yl[4])
    c.rect(7, 18, 9, 19, ku[0])  # acoustic soundhole
    c.hline(7, 9, 23, dw[1])     # acoustic bridge

    # Guitar 2 (Center, x=13..19): Glossy Crimson Double-Cutaway Strat Electric Guitar!
    c.rect(15, 3, 16, 5, cr[5])
    c.vline(15, 6, 16, cr[4])
    c.vline(16, 6, 16, dw[3])
    # Sculpted crimson double-horn Strat body (x=13..19, y=15..25)
    c.ellipse(16.0, 21.8, 3.1, 3.5, rd[2])
    c.ellipse(15.6, 21.5, 2.2, 2.6, rd[3])
    c.vline(14, 15, 18, rd[4])  # left cutaway horn!
    c.vline(18, 16, 18, rd[3])  # right cutaway horn!
    # Crisp white Strat pickguard & chrome tremolo bridge
    c.rect(15, 18, 17, 22, wh[6])
    c.hline(15, 17, 23, st[5])

    # Guitar 3 (Right, x=21..26): Long-Scale Cobalt-Blue 4-String Electric Bass Guitar!
    c.rect(23, 2, 24, 4, bl[3])   # taller 34"-scale bass headstock!
    c.px(25, 2, st[5])
    c.px(25, 4, st[5])
    c.vline(23, 5, 16, cr[5])
    c.vline(24, 5, 16, dw[2])
    # Contoured cobalt-blue bass body (x=21..26, y=15..25)
    c.ellipse(23.6, 21.8, 2.9, 3.5, bl[2])
    c.ellipse(23.2, 21.5, 2.0, 2.6, bl[4])
    c.vline(21, 14, 18, bl[4])    # long upper bass horn!
    c.hline(22, 25, 20, ku[1])    # split-coil bass pickup
    c.hline(23, 24, 23, st[5])    # chrome bass bridge

    c.outline_silhouette(dw[0], 2, 1, 29, 29)
    c.shadow_under(4, 29, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-mus-std (1x2 = 16x32, Class A)
# Black steel tripod music stand holding open orchestral sheet music pages.
# ---------------------------------------------------------------------------
def make_mus_std() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Folding Black Steel Tripod Base (x=3..12, y=24..29)
    c.vline(7, 14, 28, ku[2])
    c.vline(7, 14, 19, st[5])  # telescoping chrome upper shaft
    c.hline(6, 8, 20, ku[3])   # height lock clutch
    c.line(7, 25, 3, 29, ku[3])
    c.line(8, 25, 12, 29, ku[2])
    c.vline(7, 26, 29, ku[4])

    # Angled Perforated Black Steel Music Desk Tray (x=2..13, y=5..14)
    c.rect(2, 5, 13, 13, ku[2])
    c.hline(2, 13, 5, ku[4])
    # Projecting 3/4 front page-lip shelf (y=14)
    c.hline(1, 14, 14, ku[4])
    c.hline(2, 13, 15, ku[1])

    # Open 2-Page Orchestral Sheet Music Resting on Stand (x=3..12, y=6..13)
    c.rect(3, 6, 7, 13, wh[6])   # sunlit left page
    c.rect(8, 6, 12, 13, cr[6])  # right page
    c.vline(7, 6, 13, cr[3])     # center binding crease
    # Crisp musical staves & note heads across both pages
    for sy in (8, 10, 12):
        c.hline(4, 6, sy, ku[3])
        c.hline(9, 11, sy, ku[3])
    c.px(5, 7, ku[1])
    c.px(10, 9, ku[1])

    c.outline_silhouette(ku[0], 0, 4, 15, 30)
    c.shadow_ellipse(8.0, 29.2, 5.0, 1.4, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-mus-mic (1x2 = 16x32, Class A)
# Tall boom microphone stand with condenser studio mic and round mesh pop
# filter.
# ---------------------------------------------------------------------------
def make_mus_mic() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ku = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy Round Cast-Iron Studio Mic Base (cx=6.5, cy=27.8, rx=4.2, ry=1.8)
    c.ellipse(6.5, 28.0, 4.2, 1.8, ku[2])
    c.ellipse(6.2, 27.5, 3.2, 1.2, ku[4])

    # Vertical Mic Stand Pole + Spiraling XLR Cable (x=6, y=9..27)
    c.vline(6, 9, 27, st[4])
    c.vline(7, 16, 27, ku[2])
    for cy_c in (13, 18, 23):
        c.px(5, cy_c, ku[1])  # wrapped XLR cable loop

    # Diagonal Telescoping Boom Arm & Counterweight (x=3..11, y=3..11)
    c.line(3, 11, 11, 3, st[5])
    c.rect(2, 10, 3, 11, ku[2])  # boom counterweight knob
    c.rect(5, 8, 7, 9, ku[3])    # boom T-bar clutch

    # Suspended Large-Diaphragm Studio Condenser Microphone in Shockmount (x=9..11, y=5..10)
    c.rect(9, 6, 11, 10, st[5])
    c.vline(9, 6, 10, wh[6])
    c.rect(9, 6, 11, 7, yl[4])   # golden condenser capsule mesh grille!
    c.hline(8, 12, 8, ku[2])     # spider shockmount ring

    # Round Dark-Mesh Vocal Pop Filter on Gooseneck Arm in Front-Right (x=11..14, y=7..12)
    c.line(7, 12, 12, 11, ku[3])
    c.ellipse(12.5, 9.0, 1.8, 2.0, ku[1])
    c.ellipse_ring(12.5, 9.0, 1.8, 2.0, ku[3], steps=16)

    c.outline_silhouette(ku[0], 0, 2, 15, 30)
    c.shadow_ellipse(7.0, 28.8, 4.6, 1.5, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-mus-clo (1x3 = 16x48, Class A)
# Polished amber wooden cello resting upright in a padded floor stand with bow.
# ---------------------------------------------------------------------------
def make_mus_clo() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    fw = R["floorwood"]
    og = R["orange"]
    cd = R["cedar"]
    dw = R["darkwood"]
    ku = R["kuro"]
    st = R["steel"]
    cr = R["cream"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Padded Studio Floor Stand Cradle & Chrome Endpin Spike (x=2..13, y=35..45)
    c.line(4, 37, 2, 44, ku[3])
    c.line(10, 37, 12, 44, ku[2])
    c.hline(3, 11, 42, ku[2])
    c.vline(7, 38, 45, st[5])  # cello chrome endpin resting on floor rubber tip!
    c.px(7, 45, ku[1])

    # Carved Figure-8 Polished Amber Wooden Cello Body (x=3..11, y=17..38)
    # Lower bout (cx=7.0, cy=32.5, rx=4.4, ry=5.2)
    c.ellipse(7.0, 32.5, 4.4, 5.2, fw[3])
    c.ellipse(6.3, 32.0, 3.2, 4.0, og[3])
    # Upper bout (cx=7.0, cy=21.5, rx=3.6, ry=4.2)
    c.ellipse(7.0, 21.5, 3.6, 4.2, fw[3])
    c.ellipse(6.4, 21.0, 2.5, 3.2, og[4])
    # Narrow C-bout waist connecting upper & lower bouts (x=5..9, y=25..28)
    c.rect(5, 25, 9, 28, fw[3])
    c.vline(5, 19, 35, cd[5])  # glossy amber varnish highlight along left rib!
    c.px(5, 20, og[5])

    # Twin Classic Dark f-Holes, Pale Maple Bridge & Ebony Tailpiece!
    c.vline(5, 26, 29, dw[0])   # left f-hole
    c.vline(9, 26, 29, dw[0])   # right f-hole
    c.hline(6, 8, 28, cr[5])    # carved maple cello bridge
    c.vline(7, 31, 36, ku[0])   # ebony tailpiece

    # Long Ebony Fingerboard, 4 Silver Strings & Carved Scroll Pegbox at Top (y=3..24)
    c.vline(7, 8, 24, ku[0])    # ebony fingerboard
    c.vline(7, 9, 27, st[5])    # gleaming cello strings over board & bridge
    # Carved amber scroll & tuning pegs (x=5..9, y=3..7)
    c.rect(6, 4, 8, 7, fw[4])
    c.px(7, 3, og[4])
    c.px(5, 5, dw[2])           # left tuning pegs
    c.px(5, 7, dw[2])
    c.px(9, 5, dw[2])           # right tuning pegs
    c.px(9, 7, dw[2])

    # Upright Pernambuco Cello Bow with White Horsehair in Side Holder (x=12..13, y=10..41)
    c.vline(13, 10, 41, fw[3])  # bow stick
    c.vline(12, 11, 39, wh[5])  # taut white bow hair
    c.rect(12, 39, 13, 40, ku[1])  # ebony frog

    c.outline_silhouette(dw[0], 0, 2, 15, 46)
    c.shadow_ellipse(8.0, 44.8, 5.8, 1.6, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-mus-mix (3x2 = 48x32, Class B)
# Audio mixing desk console packed with slider faders, glowing level meters,
# and coiled headphones.
# ---------------------------------------------------------------------------
def make_mus_mix() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    wh = R["white"]
    rd = R["red"]
    yl = R["yellow"]
    gn = R["green"]
    tl = R["teal"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Heavy Steel Console Stand Legs & Under-Desk Patchbay Crossbar (x=5..42, y=19..28)
    c.rect(8, 22, 39, 24, ku[2])
    for lx in (5, 39):
        c.rect(lx, 18, lx + 3, 28, ku[2])
        c.vline(lx, 18, 28, st[4])
        c.rect(lx - 1, 27, lx + 4, 28, ku[3])

    # Studio Mixing Desk Chassis with Warm Walnut Side Cheeks (x=4..43, y=6..18)
    c.rect(4, 7, 5, 18, wd[4])   # left walnut wood cheek
    c.vline(4, 7, 18, cd[5])
    c.rect(42, 7, 43, 18, wd[3])  # right walnut wood cheek
    # Padded black leather front armrest bolster (x=6..41, y=17..18)
    c.rect(6, 17, 41, 18, ku[3])
    c.hline(6, 41, 18, ku[1])

    # Raised Meter-Bridge Hood along Rear of Console (x=6..35, y=6..8)
    c.rect(6, 6, 35, 8, ku[1])
    c.hline(6, 35, 6, ku[4])

    # Slanted 3/4 Dark-Slate Mixing Control Surface (x=6..35, y=9..16)
    c.rect(6, 9, 35, 16, ku[2])
    # Upper EQ / Aux Rotary Potentiometer Matrix (y=9..11)
    for ch_x in range(8, 34, 3):
        c.px(ch_x, 9, tl[3])
        c.px(ch_x, 10, og[3])
        c.px(ch_x, 11, st[5])

    # Lower 9-Channel Motorized Fader Bank + Red Master Stereo Fader (y=12..16)
    fader_pos = [14, 13, 13, 15, 12, 13, 14, 15, 13]
    for idx_f, ch_x in enumerate(range(8, 33, 3)):
        c.vline(ch_x, 12, 16, ku[0])  # fader slot track
        c.px(ch_x, fader_pos[idx_f], wh[6])  # white channel fader cap
    # Red stereo master fader at x=33
    c.vline(33, 12, 16, ku[0])
    c.hline(33, 34, 13, rd[4])

    # Right Producer Side-Pad holding Coiled Studio Monitor Headphones (x=36..41, y=8..16)
    c.rect(36, 8, 41, 16, ku[3])
    # Studio headphones resting flat in 3/4 view
    c.hline(37, 40, 10, ku[1])   # padded headband arch
    c.rect(36, 11, 37, 13, ku[1])  # left earcup
    c.px(37, 12, st[5])
    c.rect(40, 11, 41, 13, ku[1])  # right earcup
    c.px(40, 12, st[5])
    c.px(38, 15, ku[1])            # coiled headphone cord

    c.outline_silhouette(ku[0], 3, 5, 44, 29)
    c.shadow_under(4, 44, 29, 30, sh)

    # Glowing Green / Yellow / Red Peak LED VU Level Meters across Meter Bridge AFTER outline!
    meter_heights = [2, 3, 2, 1, 3, 2, 2, 1, 3]
    for idx_m, mx in enumerate(range(8, 35, 3)):
        mh = meter_heights[idx_m]
        c.px(mx, 8, gn[5])
        if mh >= 2:
            c.px(mx, 7, yl[5])
        if mh >= 3:
            c.px(mx + 1, 7, rd[4])  # peak clip LED!
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-mus-pan (2x2 = 32x32, Class B, hang=True)
# Wall-mounted acoustic sound-dampening foam panel grid in charcoal and
# burgundy squares.
# ---------------------------------------------------------------------------
def make_mus_pan() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    ap = R["asphalt"]
    mp = R["maple"]
    rd = R["red"]

    # Shallow 3/4 Wall-Mounted Acoustic Frame Backing (x=3..28, y=3..28, hang=True)
    c.rect(3, 3, 28, 28, ku[1])
    c.hline(3, 28, 3, ku[4])  # top 3/4 bevel thickness
    c.vline(3, 3, 28, ku[3])

    # 4x4 Checkerboard Grid of Sculpted Acoustic Wedge/Pyramid Foam Tiles (each 6x6 px, x=4..27, y=4..27)
    for row in range(4):
        for col in range(4):
            tx0 = 4 + col * 6
            ty0 = 4 + row * 6
            is_burgundy = (row + col) % 2 == 1

            if is_burgundy:
                # Burgundy / Crimson Acoustic Pyramid Foam Tile (horizontal acoustic wedges)
                for wy in range(6):
                    tone = rd[3] if (wy % 2 == 0) else mp[1]
                    c.hline(tx0, tx0 + 5, ty0 + wy, tone)
                # Top-left pyramid bevel accent
                c.hline(tx0, tx0 + 4, ty0, rd[4])
                c.vline(tx0, ty0, ty0 + 4, mp[3])
                c.vline(tx0 + 5, ty0, ty0 + 5, mp[0])
            else:
                # Charcoal-Slate Acoustic Wedge Foam Tile (vertical acoustic wedges)
                for wx in range(6):
                    tone = ap[4] if (wx % 2 == 0) else ku[1]
                    c.vline(tx0 + wx, ty0, ty0 + 5, tone)
                c.hline(tx0, tx0 + 4, ty0, ku[5])
                c.hline(tx0, tx0 + 5, ty0 + 5, ku[0])

    # Wall-mounted panel (hang=True): zero ground cast shadow
    c.outline_silhouette(ku[0], 2, 2, 29, 29)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-mus-pno", 4, 3, "Class C", make_mus_pno),
    ("mc-w01-mus-drm", 3, 2, "Class B", make_mus_drm),
    ("mc-w01-mus-amp", 2, 2, "Class B", make_mus_amp),
    ("mc-w01-mus-syn", 3, 2, "Class B", make_mus_syn),
    ("mc-w01-mus-gtr", 2, 2, "Class B", make_mus_gtr),
    ("mc-w01-mus-std", 1, 2, "Class A", make_mus_std),
    ("mc-w01-mus-mic", 1, 2, "Class A", make_mus_mic),
    ("mc-w01-mus-clo", 1, 3, "Class A", make_mus_clo),
    ("mc-w01-mus-mix", 3, 2, "Class B", make_mus_mix),
    ("mc-w01-mus-pan", 2, 2, "Class B (hang)", make_mus_pan),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b05 Music & Band Rehearsal Studio (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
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
        stage_zone_h = 268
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

        short_id = item_id.replace("mc-w01-", "")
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
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("mc01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
