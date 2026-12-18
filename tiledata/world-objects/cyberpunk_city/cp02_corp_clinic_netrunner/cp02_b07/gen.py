#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Cyberpunk City batch cp02_b07.

World: cyberpunk_city / Wave: cp02_corp_clinic_netrunner / Batch: cp02_b07
Title: 사이버 도장·파이트 클럽·훈련장 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + neon accents)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, inner_ratio: float = 0.72) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        ir2 = inner_ratio * inner_ratio
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                d2 = nx * nx + ny * ny
                if ir2 <= d2 <= 1.0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. cp-w02-gym-ring.png — 64x48 (4x3, Class A)
#    네온 로프 지하 파이트 클럽 링 코너
# ---------------------------------------------------------------------------
def make_gym_ring() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kuro, steel, kawara = R["kuro"], R["steel"], R["kawara"]
    pink, red, glass, yellow, asphalt = R["pink"], R["red"], R["glass"], R["yellow"], R["asphalt"]

    # Bottom-right opaque ground contact shadow
    c.rect(5, 43, 62, 46, kuro[0])
    c.rect(45, 45, 61, 47, kuro[0])
    c.px(5, 46, None)
    c.px(62, 43, None)

    # Raised fight-ring platform chassis (x=3..60, y=13..43)
    # 1) Broad 3/4 Top Canvas Mat Plane (y=13..32, 20px deep flat rectangular deck)
    c.rect(3, 13, 60, 32, kuro[0])
    c.rect(4, 14, 59, 31, kawara[1])
    # Padded outer ring apron border on top plane
    c.rect(4, 14, 59, 16, kuro[3])
    c.hline(4, 59, 14, steel[4])
    c.rect(4, 14, 7, 31, kuro[3])
    c.vline(4, 14, 31, steel[4])
    c.rect(4, 29, 59, 31, kuro[2])

    # Inner canvas mat fight surface (x=8..58, y=17..28)
    c.rect(8, 17, 58, 28, kawara[2])
    # Subtle woven canvas texture clusters (directional, no noise)
    for y in range(18, 28, 2):
        for x in range(10, 57, 4):
            c.px(x, y, kawara[3])
            c.px(x + 1, y, kawara[3])
    # Tactical cyber corner boundary lines & octagonal strike markings on mat
    c.hline(12, 57, 19, glass[3])
    c.vline(12, 19, 28, glass[3])
    c.line(12, 19, 24, 28, pink[2])
    # Glowing corner sponsor / cyber-octagon emblem patch on canvas
    c.rect(28, 21, 42, 26, kawara[1])
    c.frame(28, 21, 42, 26, glass[4])
    c.hline(30, 34, 23, pink[4])
    c.hline(30, 33, 24, pink[3])
    c.hline(36, 40, 23, glass[5])
    c.hline(37, 40, 24, glass[4])

    # Rope drop-shadows cast onto the 3/4 mat top plane
    c.hline(15, 58, 22, kawara[0])
    c.hline(15, 58, 26, kawara[0])

    # 2) Front lip bevel + eave shadow + vertical armored ring skirt (y=32..43)
    c.hline(4, 59, 32, steel[4])  # 1px crisp front apron edge
    c.hline(4, 59, 33, kuro[0])   # 1px overhang shadow
    c.rect(4, 34, 59, 43, kuro[1])
    c.vline(3, 14, 43, kuro[0])
    c.vline(60, 14, 43, kuro[0])
    c.hline(4, 59, 43, kuro[0])

    # Ribbed industrial steel panels on front skirt
    for bx in (5, 19, 33):
        c.rect(bx, 35, bx + 11, 41, kuro[2])
        c.hline(bx, bx + 11, 35, steel[3])
        c.vline(bx, 35, 41, steel[2])
        # Hazard caution diagonal ticks along middle strip
        for hx in range(bx + 1, bx + 10, 3):
            c.px(hx, 37, yellow[3])
            c.px(hx + 1, 38, yellow[4])
    # Glowing neon-magenta under-apron LED accent strip
    c.hline(6, 44, 41, pink[3])
    c.hline(10, 26, 41, pink[5])
    c.hline(30, 42, 41, glass[5])

    # Right-front 2-step steel ring access stairs (x=46..58, y=34..45)
    # Upper step (3px 3/4 tread + front riser)
    c.rect(46, 34, 58, 45, kuro[0])
    c.rect(47, 34, 57, 36, steel[3])
    c.hline(47, 57, 36, steel[5])
    c.rect(47, 37, 57, 39, kuro[2])
    # Lower step (4px 3/4 tread + front riser)
    c.rect(47, 39, 58, 41, steel[3])
    for gx in range(48, 58, 2):
        c.px(gx, 40, kuro[2])
    c.hline(47, 58, 41, steel[5])
    c.rect(47, 42, 58, 44, kuro[1])
    c.px(48, 43, yellow[4])
    c.px(57, 43, yellow[4])

    # 3) Back-Right Rope Anchor Clamp at right edge (x=57..61, y=4..23)
    c.rect(58, 5, 61, 22, kuro[0])
    c.rect(59, 6, 60, 21, steel[2])
    c.rect(58, 4, 61, 6, steel[4])  # 3/4 cap

    # 4) Back-Left Heavy Cyber Corner Stanchion & Turnbuckle Post (x=5..15, y=2..27)
    # Cylindrical armored corner post with 5px 3/4 elliptical top cap (y=2..6)
    c.rect(6, 5, 14, 26, kuro[0])
    c.vline(7, 6, 25, steel[4])
    c.vline(8, 6, 25, steel[5])
    c.rect(9, 6, 11, 25, steel[3])
    c.vline(12, 6, 25, steel[2])
    c.vline(13, 6, 25, kuro[2])
    # 5px 3/4 elliptical top dome cap + glowing magenta beacon
    c.ellipse_fill(10.0, 4.0, 4.6, 2.4, kuro[0])
    c.ellipse_fill(10.0, 4.0, 3.8, 1.8, steel[4])
    c.hline(8, 11, 3, steel[6])
    c.rect(9, 3, 11, 4, pink[5])
    c.px(10, 4, pink[4])

    # Diagonal padded red-magenta corner turnbuckle cushion (x=9..15, y=7..23)
    c.rect(9, 7, 15, 23, red[0])
    c.rect(10, 8, 14, 22, red[2])
    c.vline(10, 8, 22, red[4])
    c.vline(11, 8, 22, pink[4])
    c.hline(10, 14, 8, pink[5])  # top 3/4 cushion bevel
    c.hline(11, 13, 12, kuro[1])
    c.hline(11, 13, 17, kuro[1])

    # 5) Three Tiered Glowing Neon-Magenta Elastic Ropes (Back Span: x=15..58)
    for ry in (7, 12, 17):
        # Chrome turnbuckle tensioner cylinder
        c.rect(15, ry - 1, 18, ry + 1, kuro[0])
        c.hline(15, 18, ry, steel[5])
        c.px(16, ry - 1, steel[3])
        # Glowing plasma-magenta elastic rope core + dark outline for crisp contrast
        c.hline(19, 58, ry - 1, pink[1])
        c.hline(19, 58, ry, pink[5])
        for sx in range(21, 58, 6):
            c.px(sx, ry, R["white"][6])  # intense energy pulse nodes
        c.hline(19, 58, ry + 1, red[1])
        # Right clamp buckle
        c.rect(56, ry - 1, 58, ry + 1, steel[4])

    # 6) Left-Side 3/4 Perspective Ropes & Front-Left Stanchion Post (x=2..10, y=15..35)
    # Ropes angling slightly down-left from main corner post (x=7..9) to front-left post (x=5..7)
    for idx, (sy0, sy1) in enumerate(((8, 18), (13, 23), (18, 28))):
        c.line(8, sy0, 5, sy1, pink[5])
        c.line(9, sy0, 6, sy1, pink[3])
        c.line(7, sy0, 4, sy1, red[1])

    # Front-left foreground stanchion post (anchors the 3/4 L-corner silhouette!)
    c.rect(2, 17, 9, 34, kuro[0])
    c.vline(3, 18, 33, steel[4])
    c.vline(4, 18, 33, steel[5])
    c.rect(5, 18, 6, 33, steel[3])
    c.vline(7, 18, 33, steel[1])
    # 4px 3/4 elliptical cap on front-left post (y=15..18)
    c.ellipse_fill(5.5, 16.5, 3.8, 2.0, kuro[0])
    c.ellipse_fill(5.5, 16.5, 3.0, 1.4, steel[5])
    c.px(5, 16, glass[5])
    c.px(6, 16, glass[6])
    # Bolted base flange on mat corner
    c.rect(3, 31, 8, 33, steel[2])
    c.hline(3, 8, 31, steel[4])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w02-gym-bag.png — 32x48 (2x3, Class A)
#    센서 부착 강화 카본 샌드백 스탠드
# ---------------------------------------------------------------------------
def make_gym_bag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kuro, steel, asphalt = R["kuro"], R["steel"], R["asphalt"]
    glass, pink, yellow, orange = R["glass"], R["pink"], R["yellow"], R["orange"]

    # Ground contact shadow
    c.rect(4, 43, 29, 46, kuro[0])
    c.px(4, 46, None)
    c.px(29, 43, None)

    # 1) Weighted Steel Floor Base Platform (Class A: 5px 3/4 top deck y=36..40 + front edge y=41..43)
    c.rect(3, 35, 28, 44, kuro[0])
    c.rect(4, 36, 27, 40, steel[2])
    c.hline(4, 27, 36, steel[4])
    c.vline(4, 36, 40, steel[4])
    # Stabilizer weight plates & yellow caution corner bumpers on base top plane
    c.rect(11, 37, 25, 39, asphalt[1])
    c.rect(4, 36, 6, 37, yellow[4])
    c.rect(25, 36, 27, 37, yellow[3])
    c.rect(4, 39, 6, 40, yellow[4])
    c.rect(25, 39, 27, 40, yellow[3])
    # Front bevel & vertical steel slab face
    c.hline(4, 27, 41, steel[5])
    c.rect(4, 42, 27, 43, kuro[2])
    c.hline(12, 22, 42, glass[4])  # glowing base power indicator

    # 2) Heavy C-Frame Vertical Steel Gantry Column (left side x=4..9, y=3..38)
    c.rect(4, 3, 9, 38, kuro[0])
    c.vline(5, 4, 37, steel[4])
    c.vline(6, 4, 37, steel[5])
    c.vline(7, 4, 37, steel[3])
    c.vline(8, 4, 37, kuro[2])
    # Lower diagonal gusset brace (x=9..14, y=30..37)
    for i in range(7):
        c.hline(9, 10 + i // 2, 31 + i, steel[2])
        c.px(11 + i // 2, 31 + i, kuro[0])
    # Force readout mini-module mounted on column (y=19..25)
    c.rect(4, 19, 9, 25, kuro[0])
    c.rect(5, 20, 8, 24, R["navy"][0])
    c.hline(5, 7, 21, glass[5])
    c.hline(5, 8, 23, pink[4])

    # 3) Overhead Cantilever Steel Boom (x=4..23, y=2..7) with 3px 3/4 top face + front face
    c.rect(4, 2, 23, 7, kuro[0])
    c.rect(5, 3, 22, 4, steel[4])
    c.hline(5, 22, 3, steel[5])
    c.hline(5, 22, 5, steel[2])
    c.hline(5, 22, 6, kuro[2])
    # Diagonal upper truss brace
    c.line(9, 7, 13, 11, kuro[0])
    c.line(9, 6, 13, 10, steel[3])

    # Swivel mount & heavy steel suspension chains (x=15..22, y=7..12)
    c.rect(17, 7, 20, 8, steel[5])
    c.line(18, 8, 14, 12, steel[4])
    c.line(19, 8, 23, 12, steel[3])
    c.px(18, 9, kuro[0])

    # 4) Heavy Carbon-Kevlar Tactical Punching Bag (x=11..26, y=11..37)
    # Cylindrical body outline
    c.rect(11, 13, 26, 35, kuro[0])
    c.rect(12, 35, 25, 37, kuro[0])

    # Shaded carbon-weave cylindrical torso (left-lit directional shading, NO pillow shading)
    for y in range(14, 36):
        c.px(12, y, asphalt[2])
        c.px(13, y, asphalt[3])
        c.px(14, y, asphalt[4])  # specular carbon highlight column
        c.px(15, y, asphalt[3])
        for x in range(16, 21):
            c.px(x, y, asphalt[2] if (x + y) % 2 == 0 else kuro[2])
        for x in range(21, 24):
            c.px(x, y, kuro[1])
        c.px(24, y, asphalt[0])
        c.px(25, y, kuro[0])

    # Rounded bottom elliptical end-cap (y=35..36)
    c.hline(13, 24, 35, kuro[1])
    c.hline(14, 22, 36, kuro[0])

    # 5px 3/4 Elliptical Top Cap of Cylinder (y=10..14) — strict barrel/column ellipse rule!
    c.ellipse_fill(18.5, 12.2, 7.6, 2.6, kuro[0])
    c.ellipse_fill(18.5, 12.2, 6.6, 1.9, asphalt[3])
    c.hline(14, 21, 11, asphalt[4])
    # Nylon cross-webbing & steel D-rings on top cap
    c.hline(13, 24, 12, kuro[1])
    c.px(13, 12, steel[5])
    c.px(24, 12, steel[4])
    c.px(18, 11, steel[5])

    # Upper & Lower Cyan Target Crosshair Strike Rings
    for ty in (17, 31):
        c.hline(13, 24, ty, glass[2])
        c.hline(15, 21, ty, glass[5])
        c.px(18, ty - 1, glass[5])
        c.px(18, ty + 1, glass[5])

    # Central Glowing Impact-Force Meter Collar Band (y=21..27)
    c.rect(11, 21, 26, 27, kuro[0])
    c.rect(12, 22, 25, 26, R["navy"][0])
    c.hline(12, 24, 22, steel[3])
    c.hline(12, 24, 26, steel[2])
    # Segmented glowing piezo force meter bars (Cyan -> Yellow -> Orange -> Neon Magenta Peak)
    c.rect(13, 23, 14, 25, glass[5])
    c.rect(16, 23, 17, 25, yellow[4])
    c.rect(19, 23, 20, 25, orange[4])
    c.rect(22, 23, 24, 25, pink[5])
    c.px(23, 24, R["white"][6])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w02-gym-bot.png — 32x48 (2x3, Class A)
#    스파링용 강화 스틸 무술 훈련 더미
# ---------------------------------------------------------------------------
def make_gym_bot() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kuro, steel, ibushi = R["kuro"], R["steel"], R["ibushi"]
    glass, teal, pink, red, orange, yellow = R["glass"], R["teal"], R["pink"], R["red"], R["orange"], R["yellow"]

    # Ground contact shadow
    c.ellipse_fill(16.5, 44.0, 12.5, 3.0, kuro[0])

    # 1) Weighted Hydraulic Shock-Absorber Pedestal (x=4..27, y=35..44)
    # 6px visible 3/4 octagonal/elliptical top plane (y=35..40) + front vertical skirt (y=41..44)
    c.rect(4, 38, 27, 43, kuro[0])
    c.rect(6, 43, 25, 44, kuro[0])
    # Vertical front pedestal skirt
    for x in range(5, 27):
        col = steel[3] if x < 12 else (steel[2] if x < 20 else kuro[2])
        c.vline(x, 40, 42, col)
    c.hline(7, 24, 43, kuro[1])
    # Hazard ticks on pedestal skirt
    for hx in (7, 11, 20, 24):
        c.px(hx, 42, yellow[4])

    # 6px 3/4 Pedestal Top Deck (y=34..39)
    c.ellipse_fill(15.5, 37.0, 11.6, 3.2, kuro[0])
    c.ellipse_fill(15.5, 37.0, 10.6, 2.5, steel[3])
    c.hline(8, 22, 35, steel[4])
    # Glowing cyan ring around shock column collar
    c.ellipse_fill(15.5, 37.0, 6.2, 1.6, glass[4])
    c.hline(11, 20, 36, glass[5])
    c.ellipse_fill(15.5, 37.0, 4.2, 1.1, kuro[1])

    # 2) Heavy Coil-Spring & Hydraulic Spine Column (x=12..19, y=28..37)
    c.rect(12, 28, 19, 36, kuro[0])
    for sy in range(29, 36):
        if sy % 2 == 1:
            c.hline(13, 18, sy, steel[4])
            c.px(14, sy, steel[6])
            c.px(18, sy, steel[2])
        else:
            c.hline(13, 18, sy, kuro[1])
            c.px(15, sy, orange[4])  # inner hydraulic damper rod

    # 3) Articulated Left & Right Cyber-Wing-Chun Sparring Arms / Strike Pads
    # Left high-guard forearm strike pad (x=2..8, y=14..23)
    c.rect(7, 16, 9, 19, steel[3])  # shoulder ball joint
    c.rect(2, 14, 7, 23, kuro[0])
    c.rect(3, 15, 6, 16, steel[4])  # 3/4 top bevel of pad
    c.rect(3, 17, 6, 22, kuro[2])
    c.rect(4, 18, 5, 21, glass[5])  # glowing cyan target strip
    c.px(4, 18, glass[6])

    # Right extended spring-arm circular strike target (x=23..29, y=17..25)
    c.rect(22, 18, 25, 21, steel[2])  # hydraulic elbow joint
    c.hline(22, 24, 18, steel[4])
    c.rect(24, 17, 29, 25, kuro[0])
    c.rect(25, 18, 28, 19, steel[4])  # 3/4 top edge of pad
    c.rect(25, 20, 28, 24, kuro[2])
    c.rect(26, 20, 27, 23, pink[4])  # glowing magenta strike disc
    c.px(26, 21, pink[5])

    # 4) Armored Sparring Torso Chassis (x=8..23, y=12..29)
    c.rect(8, 13, 23, 28, kuro[0])
    c.rect(10, 28, 21, 29, kuro[0])
    # 4px 3/4 Upper Shoulder / Clavicle Top Plane (y=12..15)
    c.rect(9, 12, 22, 15, kuro[0])
    c.rect(10, 13, 21, 15, steel[4])
    c.hline(10, 19, 13, steel[5])
    c.hline(9, 22, 16, steel[5])  # crisp pectoral brow highlight

    # Armored Chest & Abdomen Front Elevation (y=17..28)
    for y in range(17, 28):
        for x in range(9, 23):
            col = ibushi[3] if x < 14 else (ibushi[2] if x < 19 else kuro[2])
            c.px(x, y, col)
    # Center sternum seam & segmented rib armor lines
    c.vline(15, 17, 27, kuro[1])
    c.vline(16, 17, 27, kuro[0])
    c.hline(9, 22, 22, kuro[0])

    # Illuminated Glowing Target Zones on Torso
    # Left & Right Pec Cyan Sensor Pads
    c.rect(10, 18, 13, 20, glass[2])
    c.rect(11, 18, 13, 19, glass[5])
    c.px(11, 18, glass[6])
    c.rect(18, 18, 21, 20, glass[2])
    c.rect(18, 18, 20, 19, glass[5])
    # Solar-Plexus Glowing Magenta Critical Bullseye
    c.rect(14, 20, 17, 23, red[1])
    c.rect(15, 21, 16, 22, pink[5])
    # Lower Abdominal Amber/Orange Pressure Strips
    c.rect(10, 24, 13, 26, orange[3])
    c.hline(11, 13, 24, yellow[4])
    c.rect(18, 24, 21, 26, orange[3])
    c.hline(18, 20, 24, yellow[4])

    # 5) Articulated Armored Head & Sensor Visor (x=11..20, y=3..12)
    c.rect(13, 11, 18, 13, kuro[1])  # armored neck actuator
    c.rect(11, 4, 20, 11, kuro[0])
    c.hline(12, 19, 3, kuro[0])
    # 3/4 Cranial Top Dome (y=4..6)
    c.hline(12, 19, 4, steel[5])
    c.hline(12, 19, 5, steel[4])
    c.px(13, 4, steel[6])
    c.px(14, 4, steel[6])
    # Armored Faceplate & Glowing Crimson-Magenta Strike Visor (y=6..10)
    c.rect(12, 6, 19, 10, ibushi[2])
    c.rect(12, 7, 19, 8, red[2])
    c.hline(13, 18, 7, pink[5])
    c.px(14, 7, R["white"][6])
    # Chin shock pad
    c.hline(13, 18, 10, kuro[2])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w02-gym-kat.png — 48x32 (3x2, Class A)
#    네온 열선 카타나·근접무기 진열 거치대
# ---------------------------------------------------------------------------
def make_gym_kat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kuro, steel, coolwhite = R["kuro"], R["steel"], R["coolwhite"]
    glass, teal, pink, red, orange, yellow = R["glass"], R["teal"], R["pink"], R["red"], R["orange"], R["yellow"]

    # Ground contact shadow
    c.rect(4, 28, 45, 30, kuro[0])
    c.px(4, 30, None)
    c.px(45, 28, None)

    # 1) Low Armored Display Cabinet Pedestal (Class A: x=3..44, y=14..29)
    c.rect(3, 14, 44, 29, kuro[0])
    # 6px Broad 3/4 Top Display Deck (y=15..20)
    c.rect(4, 15, 43, 20, kuro[3])
    c.hline(4, 43, 15, steel[4])
    c.vline(4, 15, 20, steel[3])
    # Recessed inductive weapon tray mat on top plane
    c.rect(7, 16, 40, 19, kuro[1])
    c.hline(7, 40, 19, steel[2])

    # Two Stun Batons / Shock Tonfas resting flat on the 3/4 top deck (y=17..18)
    # Left stun baton
    c.hline(14, 21, 17, steel[3])
    c.hline(14, 16, 17, kuro[4])
    c.px(21, 17, glass[6])  # glowing cyan arc tip
    c.px(22, 17, glass[5])
    c.px(18, 17, yellow[4])
    # Right stun baton
    c.hline(26, 33, 18, steel[3])
    c.hline(31, 33, 18, kuro[4])
    c.px(25, 18, pink[5])   # glowing magenta shock tip
    c.px(26, 18, pink[4])
    c.px(29, 18, glass[5])

    # 1px crisp front edge highlight (y=21) + 1px eave shadow (y=22)
    c.hline(4, 43, 21, steel[5])
    c.hline(4, 43, 22, kuro[0])

    # 6px Front Vertical Cabinet Elevation (y=23..28)
    c.rect(4, 23, 43, 28, kuro[2])
    # Twin armored storage drawers with glowing status accents
    for dx0, dx1, accent in ((6, 22, glass[5]), (25, 41, pink[4])):
        c.rect(dx0, 23, dx1, 27, kuro[1])
        c.frame(dx0, 23, dx1, 27, steel[1])
        c.hline(dx0 + 1, dx1 - 1, 24, steel[2])
        c.hline(dx0 + 5, dx1 - 5, 25, accent)
    c.px(23, 25, yellow[4])  # center biometric lock LED
    c.px(24, 25, orange[4])

    # 2) Twin Notched Sword Rack Uprights rising from 3/4 top deck (x=10..13 and x=34..37, y=2..17)
    for ux in (10, 34):
        c.rect(ux, 2, ux + 3, 17, kuro[0])
        c.rect(ux + 1, 3, ux + 2, 16, steel[2])
        c.vline(ux + 1, 3, 16, steel[4])
        # 2px 3/4 top cap on upright post
        c.hline(ux + 1, ux + 2, 2, steel[5])
        # Base collar on deck
        c.hline(ux - 1, ux + 4, 16, steel[3])
        c.hline(ux - 1, ux + 4, 17, kuro[0])

    # 3) Upper Cyber-Katana (Thermal Neon-Magenta / Orange Mono-Edge, y=4..7, x=5..43)
    # Hilt / Tsuka (x=5..13)
    c.rect(5, 5, 13, 7, kuro[0])
    for hx in range(6, 13):
        c.px(hx, 6, red[3] if hx % 2 == 0 else kuro[2])
    c.px(5, 6, yellow[4])  # kashira pommel
    # Tsuba handguard (x=14..15, y=4..8)
    c.rect(14, 4, 15, 8, yellow[2])
    c.vline(14, 4, 7, yellow[5])
    # Dark-titanium curved katana spine + glowing neon-magenta/amber thermal edge (x=16..42)
    for bx in range(16, 43):
        curve = -1 if bx > 35 else 0
        by = 6 + curve
        c.px(bx, by - 1, kuro[0])
        c.px(bx, by, steel[3] if bx < 38 else steel[5])  # metallic spine
        # Glowing thermal edge along bottom/cutting curve
        edge_col = pink[5] if bx % 4 != 0 else orange[5]
        c.px(bx, by + 1, edge_col)
    c.px(43, 5, pink[5])  # kissaki glowing tip

    # 4) Lower Cyber-Wakizashi / Katana (Electric Neon-Cyan Plasma Edge, y=10..13, x=7..41)
    # White-tech tactical hilt (x=7..14)
    c.rect(7, 10, 14, 12, kuro[0])
    for hx in range(8, 14):
        c.px(hx, 11, coolwhite[4] if hx % 2 == 0 else steel[2])
    # Tsuba guard (x=15)
    c.vline(15, 9, 13, steel[5])
    # Blade with brilliant neon-cyan plasma edge (x=16..40)
    for bx in range(16, 41):
        curve = -1 if bx > 34 else 0
        by = 11 + curve
        c.px(bx, by - 1, kuro[0])
        c.px(bx, by, steel[4])
        c.px(bx, by + 1, glass[6] if bx % 3 != 0 else teal[4])
    c.px(41, 10, glass[6])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w02-gym-tread.png — 48x32 (3x2, Class A)
#    고속 사이버 러닝머신·생체 측정기
# ---------------------------------------------------------------------------
def make_gym_tread() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kuro, steel, asphalt = R["kuro"], R["steel"], R["asphalt"]
    glass, teal, pink, red, yellow, orange, navy = (
        R["glass"],
        R["teal"],
        R["pink"],
        R["red"],
        R["yellow"],
        R["orange"],
        R["navy"],
    )

    # Ground contact shadow
    c.rect(6, 28, 45, 30, kuro[0])
    c.px(6, 30, None)
    c.px(45, 28, None)

    # 1) Running Deck Base Chassis (Class A: x=10..44, y=13..28)
    # Strictly rectangular horizontal 3/4 deck: 10px visible 3/4 top surface (y=13..22) + front side elevation (y=23..28)
    c.rect(10, 13, 44, 28, kuro[0])

    # Back steel foot-rail on 3/4 top plane (y=14..15)
    c.rect(11, 14, 43, 15, steel[3])
    c.hline(11, 43, 14, steel[5])
    # Glowing cyan rear laser-pace line
    c.hline(14, 41, 15, glass[4])

    # High-speed Slat Running Belt Top Surface (x=13..42, y=16..20)
    c.rect(13, 16, 42, 20, kuro[1])
    for tx in range(14, 42, 2):
        c.vline(tx, 16, 20, asphalt[2])
    # Glowing neon-cyan speed pace chevrons across belt center
    for cx in (19, 27, 35):
        c.px(cx + 1, 17, glass[5])
        c.px(cx, 18, glass[6])
        c.px(cx + 1, 19, glass[5])
        c.px(cx + 2, 18, teal[4])
    # Rear roller cylinder end-cap at right (x=42..43)
    c.vline(42, 16, 20, steel[4])
    c.vline(43, 16, 20, steel[2])

    # Front steel foot-rail on 3/4 top plane (y=21..22)
    c.rect(11, 21, 43, 22, steel[3])
    for gx in range(16, 41, 4):
        c.px(gx, 21, yellow[4])  # safety tread markers
    # 1px crisp front edge highlight (y=23)
    c.hline(11, 43, 23, steel[5])

    # 5px Front Vertical Chassis Skirt & Shock Absorbers (y=24..28)
    c.rect(11, 24, 43, 27, kuro[2])
    c.hline(11, 43, 24, kuro[0])  # overhang shadow line
    # Front motor shroud (left x=11..19)
    c.rect(11, 24, 19, 27, steel[2])
    c.hline(12, 18, 25, glass[5])
    # Visible elastomers / orange shock-absorber cushions + glowing cyan under-strip
    for sx in (23, 31, 39):
        c.rect(sx, 25, sx + 2, 27, orange[4])
    c.hline(20, 38, 26, glass[4])

    # 2) Front Biometric Uprights, Handrails & Curved Holo-HUD Console (x=3..21, y=2..27)
    # Back upright column (x=7..10, y=6..15) + back handrail (x=10..20, y=8..9)
    c.rect(7, 6, 10, 15, kuro[0])
    c.vline(8, 7, 14, steel[3])
    c.vline(9, 7, 14, steel[2])
    c.rect(10, 8, 20, 10, kuro[0])
    c.hline(10, 19, 9, steel[3])
    c.hline(15, 17, 9, steel[5])  # silver pulse-grip pad

    # Curved 3/4 HUD Biometric Console Head (x=3..16, y=2..11)
    c.rect(3, 2, 16, 11, kuro[0])
    # 3px 3/4 Top Bezel Hood (y=3..5)
    c.rect(4, 3, 15, 5, steel[4])
    c.hline(4, 15, 3, steel[5])
    # Glowing Holo-Biometric Display Screen (x=5..15, y=5..10)
    c.rect(5, 5, 15, 10, navy[0])
    # Cyan ECG waveform + magenta heart-rate zone + amber speed digits
    c.px(6, 8, glass[5])
    c.px(7, 8, glass[5])
    c.px(8, 6, glass[6])
    c.px(9, 9, glass[5])
    c.px(10, 7, glass[6])
    c.px(11, 8, teal[4])
    c.rect(13, 6, 14, 7, pink[5])   # heart icon / redline alert
    c.hline(12, 14, 9, yellow[4])   # speed digits

    # Front upright column (x=5..8, y=10..27) + front handrail (x=8..20, y=13..15)
    c.rect(5, 10, 8, 27, kuro[0])
    c.vline(6, 11, 26, steel[5])
    c.vline(7, 11, 26, steel[3])
    c.rect(8, 13, 20, 15, kuro[0])
    c.hline(8, 19, 14, steel[5])
    c.hline(14, 17, 14, glass[6])  # glowing biometric palm sensor
    c.px(10, 14, red[4])           # emergency stop clip

    return c


# ---------------------------------------------------------------------------
# 6. cp-w02-gym-wt.png — 48x32 (3x2, Class A)
#    유압식 전자 가변 웨이트 벤치
# ---------------------------------------------------------------------------
def make_gym_wt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kuro, steel, kawara = R["kuro"], R["steel"], R["kawara"]
    glass, pink, red, orange, yellow = R["glass"], R["pink"], R["red"], R["orange"], R["yellow"]

    # Ground contact shadow
    c.rect(5, 27, 44, 29, kuro[0])
    c.rect(4, 21, 16, 28, kuro[0])
    c.px(5, 29, None)

    # 1) Back Magnetic-Resistance Barbell Plate Stack & Back Rack Post (3/4 background layer)
    # Back disc stack (x=6..14, y=2..10): thick dark-steel cylinder with glowing cyan mag-ring
    c.rect(6, 2, 14, 10, kuro[0])
    c.rect(7, 3, 13, 4, steel[4])   # 3/4 top edge of disc stack
    c.rect(7, 5, 13, 9, kuro[2])
    c.frame(8, 5, 12, 8, glass[5])  # glowing cyan electromagnetic load ring
    c.px(10, 6, glass[6])
    # Back rack upright post (x=11..14, y=4..18)
    c.rect(11, 4, 14, 18, kuro[0])
    c.vline(12, 5, 17, steel[4])
    c.vline(13, 5, 17, steel[2])

    # Chrome Olympic Barbell Shaft spanning in 3/4 depth (x=9..11, y=7..20)
    c.rect(9, 7, 11, 20, kuro[0])
    c.vline(10, 7, 20, steel[6])

    # 2) Under-Bench Hydraulic Spine & Wide T-Stabilizer Feet (x=13..43, y=20..28)
    # Rear/Right T-foot (x=36..43, y=23..28) with 3px 3/4 top plate
    c.rect(36, 23, 43, 28, kuro[0])
    c.rect(37, 24, 42, 25, steel[4])
    c.hline(37, 42, 26, steel[5])
    c.hline(37, 42, 27, kuro[2])
    # Left H-frame rack base foot (x=4..18, y=23..28)
    c.rect(4, 23, 18, 28, kuro[0])
    c.rect(5, 24, 17, 25, steel[3])
    c.hline(5, 17, 26, steel[5])
    c.hline(5, 17, 27, kuro[2])

    # Horizontal steel spine + glowing hydraulic variable-load piston under bench (x=15..39, y=21..25)
    c.rect(15, 21, 39, 25, kuro[0])
    c.hline(16, 38, 22, steel[3])
    c.hline(16, 38, 23, kuro[2])
    # Hydraulic actuator cylinder + amber/cyan energy coil
    c.rect(22, 22, 31, 24, orange[4])
    c.hline(23, 30, 22, yellow[5])
    c.rect(31, 22, 34, 23, glass[5])

    # 3) Padded Cyber Weight Bench Top Cushion (Class A: 7px broad 3/4 top plane y=13..19 + front lip y=20..21)
    # Backrest pad (x=15..30, y=13..21) & Seat pad (x=32..42, y=13..21)
    for px0, px1 in ((15, 30), (32, 42)):
        c.rect(px0, 12, px1, 21, kuro[0])
        # 7px 3/4 Upholstered Top Face (y=13..19)
        c.rect(px0 + 1, 13, px1 - 1, 19, kawara[2])
        c.hline(px0 + 1, px1 - 1, 13, kawara[4])  # top-left lit leather edge
        # Crimson-magenta ergonomic side bolsters along top edges
        c.hline(px0 + 2, px1 - 2, 14, red[3])
        c.hline(px0 + 2, px1 - 2, 18, red[2])
        # Central recessed ergonomic spine groove
        c.hline(px0 + 2, px1 - 2, 16, kuro[2])
        # 1px front bevel + 1px side cushion thickness
        c.hline(px0 + 1, px1 - 1, 20, pink[3])
    # Hinge gap between backrest and seat
    c.rect(30, 14, 32, 20, steel[3])

    # 4) Front Rack Upright, Digital Load Controller & Foreground Mag-Plate Stack
    # Digital resistance control module on left (x=3..7, y=13..19)
    c.rect(3, 13, 7, 19, kuro[0])
    c.rect(4, 14, 6, 15, steel[4])  # 3/4 top
    c.rect(4, 16, 6, 18, R["navy"][0])
    c.px(4, 17, yellow[4])
    c.px(5, 17, glass[5])

    # Front rack upright post (x=11..14, y=9..26)
    c.rect(11, 9, 14, 26, kuro[0])
    c.vline(12, 10, 25, steel[5])
    c.vline(13, 10, 25, steel[3])
    c.hline(12, 13, 9, steel[6])

    # Foreground Magnetic Resistance Disc Stack (x=5..14, y=15..24)
    c.rect(5, 15, 14, 24, kuro[0])
    c.rect(6, 16, 13, 17, steel[4])  # 3/4 top rim of plate stack
    c.hline(7, 12, 16, steel[5])
    c.rect(6, 18, 13, 23, kuro[2])
    # Glowing neon-magenta & cyan concentric mag-resistance rings on front face
    c.frame(7, 18, 12, 22, pink[4])
    c.px(7, 18, pink[5])
    c.rect(9, 19, 10, 21, steel[5])  # chrome barbell collar hub
    c.px(9, 20, glass[6])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w02-gym-lock.png — 48x48 (3x3, Class A)
#    체육관 전자 번호키 강철 탈의실 사물함
# ---------------------------------------------------------------------------
def make_gym_lock() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kuro, steel, ibushi = R["kuro"], R["steel"], R["ibushi"]
    glass, teal, pink, red, yellow = R["glass"], R["teal"], R["pink"], R["red"], R["yellow"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 44, 46, 46, kuro[0])
    c.vline(45, 6, 45, kuro[0])

    # Main 3-Bay Steel Locker Bank Chassis (x=3..44, y=3..44) — strictly vertical left/right walls!
    c.rect(3, 3, 44, 44, kuro[0])

    # 1) 8px Deep 3/4 Flat Roof Top Plane (y=4..11) — textbook Class A cabinet top!
    c.rect(4, 4, 43, 11, steel[3])
    c.hline(4, 43, 4, steel[5])   # back-top specular edge
    c.vline(4, 4, 11, steel[4])   # left-top specular edge
    c.hline(4, 43, 11, steel[4])
    # Bay seam grooves across the 3/4 roof slab
    c.vline(17, 4, 11, steel[2])
    c.vline(30, 4, 11, steel[2])

    # Props resting on top of the locker roof for unmistakable 3/4 spatial depth:
    # Left roof prop: compact crimson-and-black cyber gym duffel bag (x=6..15, y=5..9)
    c.rect(6, 5, 15, 9, kuro[0])
    c.rect(7, 6, 14, 7, red[4])
    c.rect(7, 8, 14, 8, red[2])
    c.vline(9, 6, 8, kuro[2])   # nylon strap
    c.vline(12, 6, 8, kuro[2])  # nylon strap
    c.hline(10, 11, 5, kuro[3]) # handle
    # Right roof prop: folded cyber towel & hydration bottle (x=33..41, y=6..9)
    c.rect(33, 6, 40, 9, kuro[0])
    c.rect(34, 7, 39, 7, teal[4])
    c.rect(34, 8, 39, 8, teal[2])

    # 2) 1px Crisp Front Roof Overhang Lip (y=12) + 2px Eave Shadow (y=13..14)
    c.hline(4, 43, 12, steel[6])
    c.hline(4, 43, 13, kuro[0])
    c.hline(4, 43, 14, kuro[1])

    # 3) Front Vertical 3-Bay Steel Locker Doors (y=15..41)
    c.rect(4, 15, 43, 41, steel[1])
    bays = [
        (5, 16, glass[5], teal[5], yellow[4]),   # Bay 01: active unlocked cyan/teal
        (18, 29, glass[5], glass[6], yellow[4]), # Bay 02: standby cyan
        (31, 42, glass[4], pink[5], yellow[4]),  # Bay 03: occupied locked magenta
    ]
    for idx, (bx0, bx1, pad_col, led_col, tag_col) in enumerate(bays):
        # Recessed door frame
        c.rect(bx0, 15, bx1, 40, kuro[1])
        # Matte-grey brushed steel door face
        for y in range(16, 40):
            for x in range(bx0 + 1, bx1):
                col = ibushi[4] if x < bx0 + 5 else (ibushi[3] if x < bx0 + 9 else steel[2])
                c.px(x, y, col)
        # Left door bevel highlight
        c.vline(bx0 + 1, 16, 39, steel[5])

        # Number plate at top-left of door + status LED bar at top-right
        c.rect(bx0 + 2, 17, bx0 + 4, 18, kuro[1])
        c.px(bx0 + 2 + (idx % 2), 17, tag_col)
        c.px(bx0 + 4, 18, tag_col)
        c.hline(bx1 - 4, bx1 - 2, 17, led_col)

        # Upper stamped ventilation louvers (y=20..23)
        for ly in (20, 22):
            c.hline(bx0 + 3, bx1 - 3, ly, kuro[1])
            c.hline(bx0 + 3, bx1 - 3, ly + 1, steel[4])

        # Electronic Numeric Keypad Module (y=25..31)
        kx0 = bx1 - 5
        kx1 = bx1 - 2
        c.rect(kx0, 25, kx1, 31, kuro[0])
        c.px(kx0 + 1, 26, led_col)  # status indicator LED
        c.px(kx0 + 2, 26, led_col)
        # Glowing cyan 2x2 numeric key matrix
        for ky in (28, 30):
            c.px(kx0 + 1, ky, pad_col)
            c.px(kx0 + 2, ky, glass[6] if ky == 28 else pad_col)
        # Recessed pull handle beside keypad
        c.vline(kx0 - 1, 27, 30, kuro[2])

        # Lower stamped ventilation louvers (y=35..38)
        for ly in (35, 37):
            c.hline(bx0 + 3, bx1 - 3, ly, kuro[1])
            c.hline(bx0 + 3, bx1 - 3, ly + 1, steel[4])

    # 4) Heavy Recessed Kick-Plinth Base + Under-Glow Strip (y=41..43)
    c.rect(4, 41, 43, 43, kuro[1])
    c.hline(4, 43, 41, kuro[0])
    for vx in (8, 13, 21, 26, 34, 39):
        c.hline(vx, vx + 1, 42, glass[3])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w02-gym-score.png — 48x32 (3x2, Class A)
#    파이트 클럽 전광판·배당률 홀로보드
# ---------------------------------------------------------------------------
def make_gym_score() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kuro, steel, navy = R["kuro"], R["steel"], R["navy"]
    glass, teal, pink, red, yellow, orange = R["glass"], R["teal"], R["pink"], R["red"], R["yellow"], R["orange"]

    # Ground / Floor-stand contact shadow
    c.rect(4, 28, 45, 30, kuro[0])
    c.px(4, 30, None)
    c.px(45, 28, None)

    # 1) Armored Scoreboard Main Housing (Class A: x=2..45, y=3..26)
    c.rect(2, 3, 45, 26, kuro[0])

    # 6px Broad 3/4 Top Armored Casing Deck (y=4..9)
    c.rect(3, 4, 44, 9, steel[2])
    c.hline(3, 44, 4, steel[5])
    c.vline(3, 4, 9, steel[4])
    # Top exhaust cooling grilles & rigging shackles on top plane
    for gx in (14, 17, 29, 32):
        c.rect(gx, 6, gx + 1, 8, kuro[1])
    # Twin top corner arena round-strobe beacons (Left Red/Magenta, Right Cyan)
    c.rect(6, 2, 10, 5, kuro[0])
    c.rect(7, 3, 9, 4, pink[5])
    c.px(8, 3, R["white"][6])
    c.rect(37, 2, 41, 5, kuro[0])
    c.rect(38, 3, 40, 4, glass[6])
    c.px(39, 3, R["white"][6])

    # 1px Crisp Front Visor Brow (y=10) + 1px Overhang Shadow (y=11)
    c.hline(3, 44, 10, steel[5])
    c.hline(3, 44, 11, kuro[0])

    # 2) Front Digital OLED Fight Matrix & Holo-Odds Screen (x=3..44, y=12..25)
    c.rect(3, 12, 44, 25, steel[1])
    c.rect(5, 12, 42, 24, navy[0])  # deep dark high-contrast screen interior

    # Left Fighter Red/Magenta Zone (x=6..20, y=13..20)
    # Fighter badge icon (x=6..9, y=13..16)
    c.rect(6, 13, 9, 16, red[2])
    c.rect(7, 14, 8, 15, pink[5])
    # Red/Magenta Segmented Energy / HP Bar (x=11..20, y=13..15)
    c.rect(11, 13, 20, 15, kuro[1])
    c.rect(11, 13, 18, 15, red[4])
    c.hline(11, 18, 13, pink[5])
    c.vline(14, 13, 15, navy[0])
    c.vline(17, 13, 15, navy[0])
    # Left Betting Odds Readout ("2.4x" pixel glyphs, y=17..19)
    c.hline(7, 8, 17, yellow[5])
    c.px(8, 18, yellow[4])
    c.hline(7, 8, 19, yellow[5])
    c.px(10, 19, orange[4])
    c.vline(12, 17, 19, yellow[5])
    c.px(13, 18, yellow[4])
    c.vline(14, 17, 19, yellow[5])
    # Sub-meter stamina bar
    c.hline(16, 20, 18, pink[4])

    # Center Round Clock & "VS" Divider (x=21..26, y=13..20)
    c.vline(21, 12, 21, steel[2])
    c.vline(26, 12, 21, steel[2])
    c.rect(22, 13, 25, 16, kuro[1])
    c.px(23, 14, yellow[5])
    c.px(24, 14, R["white"][6])
    c.px(23, 15, orange[4])
    c.px(24, 15, yellow[5])
    # Crossed clash spark below clock
    c.px(22, 18, pink[5])
    c.px(23, 19, R["white"][6])
    c.px(24, 18, glass[6])
    c.px(25, 19, glass[5])

    # Right Fighter Electric-Cyan Zone (x=27..41, y=13..20)
    # Fighter badge icon (x=38..41, y=13..16)
    c.rect(38, 13, 41, 16, teal[2])
    c.rect(39, 14, 40, 15, glass[6])
    # Cyan Segmented Energy / HP Bar (x=27..36, y=13..15)
    c.rect(27, 13, 36, 15, kuro[1])
    c.rect(28, 13, 36, 15, teal[4])
    c.hline(28, 36, 13, glass[6])
    c.vline(30, 13, 15, navy[0])
    c.vline(33, 13, 15, navy[0])
    # Right Betting Odds Readout ("1.6x" pixel glyphs, y=17..19)
    c.vline(33, 17, 19, glass[6])
    c.px(35, 19, teal[4])
    c.rect(37, 17, 39, 19, glass[5])
    c.px(38, 18, navy[0])
    # Sub-meter stamina bar
    c.hline(27, 31, 18, glass[5])

    # Bottom Scrolling Holo-Betting Ticker Strip (x=6..41, y=22..23)
    c.hline(6, 41, 21, kuro[2])
    for tx in range(7, 41, 3):
        tcol = yellow[4] if (tx // 3) % 3 == 0 else (glass[5] if (tx // 3) % 3 == 1 else pink[4])
        c.hline(tx, min(40, tx + 1), 22, tcol)
        c.px(tx, 23, kuro[3])

    # 3) Heavy Floor/Counter Pedestal Feet (x=7..14 and x=33..40, y=26..29)
    for fx0, fx1 in ((7, 14), (33, 40)):
        c.rect(fx0, 26, fx1, 29, kuro[0])
        c.hline(fx0 + 1, fx1 - 1, 26, steel[4])  # 3/4 foot top
        c.hline(fx0 + 1, fx1 - 1, 27, steel[5])
        c.hline(fx0 + 1, fx1 - 1, 28, kuro[2])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w02-gym-water.png — 32x32 (2x2, Class A)
#    전해질 보충 스포츠 드링크 디스펜서
# ---------------------------------------------------------------------------
def make_gym_water() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kuro, steel, coolwhite = R["kuro"], R["steel"], R["coolwhite"]
    foliage, green, glass, yellow, pink = R["foliage"], R["green"], R["glass"], R["yellow"], R["pink"]

    # Ground contact shadow
    c.rect(6, 28, 27, 30, kuro[0])
    c.px(6, 30, None)
    c.px(27, 28, None)

    # 1) Upper Chilled Armored Lid & Glowing Neon-Lime Electrolyte Reservoir (x=6..25, y=2..15)
    # 5px 3/4 Top Chiller Lid (y=2..6) — distinct elliptical/octagonal top plane
    c.rect(6, 3, 25, 7, kuro[0])
    c.hline(8, 23, 2, kuro[0])
    c.rect(8, 3, 23, 5, steel[4])
    c.hline(8, 22, 3, steel[5])
    # Center pressure valve cap + cyan chill status LED on 3/4 lid top
    c.rect(14, 3, 17, 4, kuro[2])
    c.px(15, 3, steel[6])
    c.px(21, 4, glass[6])
    c.hline(7, 24, 6, steel[5])  # front lid rim

    # Transparent Pressurized Glass Tank filled with Neon-Lime Electrolyte Fluid (x=7..24, y=7..15)
    c.rect(7, 7, 24, 15, kuro[0])
    # Upper chilled headspace & glowing lime liquid meniscus (y=8..9)
    c.hline(8, 23, 7, glass[2])
    c.hline(8, 23, 8, foliage[6])  # bright 3/4 liquid top meniscus ellipse line!
    # Glowing neon-lime fluid body (y=9..14) with cylindrical shading
    for y in range(9, 15):
        c.px(8, y, foliage[5])
        c.px(9, y, coolwhite[5])   # crisp vertical glass specular reflection
        c.px(10, y, foliage[6])
        for x in range(11, 18):
            c.px(x, y, foliage[5])
        for x in range(18, 22):
            c.px(x, y, foliage[4])
        c.px(22, y, foliage[3])
        c.px(23, y, foliage[2])
    # Rising carbonation / electrolyte micro-bubbles inside fluid
    for bx, by in ((13, 13), (15, 11), (14, 9), (19, 12), (17, 10)):
        c.px(bx, by, green[5])
    # Measurement graduations on right glass wall
    for gy in (9, 11, 13):
        c.px(21, gy, coolwhite[4])

    # 2) Lower Dark-Steel Chiller Base & Dispensing Alcove (Class A: x=5..26, y=15..28)
    c.rect(5, 15, 26, 28, kuro[0])
    # 2px 3/4 Mid-Collar Shelf (y=15..16) + 1px front highlight (y=17)
    c.rect(6, 15, 25, 16, steel[3])
    c.hline(6, 25, 17, steel[5])

    # Front vertical gunmetal housing (y=18..27)
    for y in range(18, 28):
        for x in range(6, 26):
            c.px(x, y, steel[2] if x < 11 else (kuro[2] if x < 21 else kuro[1]))
    c.vline(6, 18, 27, steel[3])

    # Digital Temp & Electrolyte Mix Mini-Panel on front upper fascia (y=18..19)
    c.rect(19, 18, 24, 19, R["navy"][0])
    c.px(20, 18, glass[6])
    c.px(21, 18, glass[5])
    c.px(23, 18, foliage[6])

    # Recessed Dark Dispensing Niche (x=9..22, y=20..26)
    c.rect(9, 20, 22, 26, kuro[0])
    c.hline(9, 22, 20, kuro[1])
    # Twin dispensing taps (Left: Neon-Lime Electrolyte, Right: Chilled Ion Water)
    c.rect(12, 20, 13, 21, steel[4])
    c.px(12, 21, foliage[6])
    c.rect(18, 20, 19, 21, steel[4])
    c.px(18, 21, glass[6])

    # Cyber shaker / sports bottle sitting under left tap (x=11..14, y=22..25)
    c.rect(11, 22, 14, 25, kuro[2])
    c.hline(11, 14, 22, pink[4])     # flip-cap lid
    c.rect(12, 23, 13, 24, foliage[5])  # glowing lime fill window

    # Stainless steel drip tray grate at bottom of niche (y=26..27)
    c.hline(9, 22, 26, steel[4])
    for dx in range(10, 22, 2):
        c.px(dx, 26, kuro[1])
    c.hline(6, 25, 27, kuro[1])
    c.px(7, 27, yellow[4])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w02-gym-mat.png — 48x32 (3x2, Class C, decal=true)
#     충격흡수 육각 패턴 격투 매트(바닥)
# ---------------------------------------------------------------------------
def make_gym_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tarmac, asphalt, teal, kawara = R["tarmac"], R["asphalt"], R["teal"], R["kawara"]

    # Walkable low-contrast interlocking hexagonal MMA / cyber-dojo shock floor mat.
    # Chamfered 45-degree safety bevel perimeter (x=1..46, y=2..29) so characters pop cleanly above it.
    for y in range(2, 30):
        # Corner chamfer inset (3px chamfer at all 4 corners)
        inset = 0
        if y == 2 or y == 29:
            inset = 3
        elif y == 3 or y == 28:
            inset = 2
        elif y == 4 or y == 27:
            inset = 1
        x0 = 1 + inset
        x1 = 46 - inset
        for x in range(x0, x1 + 1):
            # Outer 1px low-profile rubber bevel edge
            if x == x0 or x == x1 or y == 2 or y == 29:
                col = asphalt[0] if (y == 29 or x == x1) else tarmac[0]
            elif x == x0 + 1 or x == x1 - 1 or y == 3 or y == 28:
                # Top-left slightly lighter rubber transition ramp, bottom-right darker ramp
                col = tarmac[3] if (y == 3 or x == x0 + 1) else tarmac[1]
            else:
                col = tarmac[2]
            c.px(x, y, col)

    # Interior Hexagonal Honeycomb Interlocking Shock-Pad Pattern (x=4..43, y=5..26)
    # Exact tiled pixel-art hex grid: period dx=8, dy=6 (staggered rows offset by 4px)
    # Local hex cell (8x6): crisp mortar joints in tarmac[0] + subtle top-left cell highlight tarmac[3]
    for y in range(5, 27):
        for x in range(4, 44):
            ry = y - 5
            band = ry // 3
            ly = ry % 3
            lx = (x - 4 + (4 if band % 2 == 1 else 0)) % 8

            is_seam = False
            if ly == 0 and lx in (1, 2, 3):
                is_seam = True
            elif ly == 1 and lx in (0, 4):
                is_seam = True
            elif ly == 2 and lx in (0, 4):
                is_seam = True

            if is_seam:
                c.px(x, y, tarmac[0])
            else:
                # Calm interior cell shading (low delta-L for walkable decal readability)
                cell_id = ((x - 4 + (4 if band % 2 == 1 else 0)) // 8 + band) % 3
                base = tarmac[2] if cell_id != 0 else tarmac[3]
                if ly == 1 and lx in (1, 2):
                    col = tarmac[3] if base == tarmac[2] else tarmac[4]
                elif ly == 2 and lx == 7:
                    col = tarmac[1]
                else:
                    col = base
                c.px(x, y, col)

    # Inlaid Muted Cyber-Dojo Octagonal Sparring Boundary Line (calm kawara[3] / teal[1])
    c.hline(10, 37, 6, teal[1])
    c.hline(10, 37, 25, teal[1])
    c.vline(6, 9, 22, teal[1])
    c.vline(41, 9, 22, teal[1])
    c.line(6, 9, 10, 6, teal[1])
    c.line(37, 6, 41, 9, teal[1])
    c.line(6, 22, 10, 25, teal[1])
    c.line(37, 25, 41, 22, teal[1])

    # Center subtle dojo spar-start mark
    c.hline(22, 25, 15, kawara[3])
    c.hline(22, 25, 16, kawara[2])
    c.vline(23, 14, 17, kawara[3])
    c.vline(24, 14, 17, kawara[2])

    # Muted corner alignment ticks on rubber bevel border
    for cx, cy in ((5, 3), (42, 3), (5, 28), (42, 28)):
        c.px(cx, cy, teal[2])
        c.px(cx + (1 if cx < 24 else -1), cy, kawara[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w02-gym-ring", 4, 3, "Class A", make_gym_ring),
    ("cp-w02-gym-bag", 2, 3, "Class A", make_gym_bag),
    ("cp-w02-gym-bot", 2, 3, "Class A", make_gym_bot),
    ("cp-w02-gym-kat", 3, 2, "Class A", make_gym_kat),
    ("cp-w02-gym-tread", 3, 2, "Class A", make_gym_tread),
    ("cp-w02-gym-wt", 3, 2, "Class A", make_gym_wt),
    ("cp-w02-gym-lock", 3, 3, "Class A", make_gym_lock),
    ("cp-w02-gym-score", 3, 2, "Class A", make_gym_score),
    ("cp-w02-gym-water", 2, 2, "Class A", make_gym_water),
    ("cp-w02-gym-mat", 3, 2, "Class C (decal)", make_gym_mat),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp02_corp_clinic_netrunner - Batch cp02_b07 Cyber Dojo & Fight Club (4x QA + 1x | fable-city.json)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
