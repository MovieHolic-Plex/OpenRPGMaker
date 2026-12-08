#!/usr/bin/env python3
"""
J05_B06 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Batch j05_b06: 바다 낚시·방파제 낚시꾼 소품·바다식당 10종
1-Pass pure pixel generator locked 100% to fable-city.json (pv=0, av=0, #000000=0px).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            ramp.append((rgb[0], rgb[1], rgb[2], 255))
        pal[name] = ramp
    return pal


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if c is None else c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def set_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int], only_empty: bool = False) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    if only_empty:
                        self.set_if_empty(x, y, c)
                    else:
                        self.set(x, y, c)


def save_piece(cv: Canvas, name: str) -> Path:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    out = PIECES_DIR / f"{name}.png"
    cv.img.save(out)
    return out


# ---------------------------------------------------------------------------
# 1. jp-j05-fishing-rod-tripod (32x48, 2x3, Class C)
# Classic Japanese breakwater fishing setup: two long carbon surf-casting rods
# leaning on a silver tripod beside a blue tackle box
# ---------------------------------------------------------------------------
def gen_fishing_rod_tripod() -> Canvas:
    cv = Canvas(32, 48)
    sh = P["asphalt"][0]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]

    # Ground contact shadows (tripod feet + rod butts + tackle box)
    cv.ellipse_fill(12, 43, 8.5, 2.5, sh)
    cv.rect(18, 43, 30, 46, sh)
    cv.ellipse_fill(5, 45, 3.5, 1.5, sh)

    # Back center tripod leg (higher & darker for 3/4 depth offset)
    cv.line(12, 22, 12, 39, st[2])
    cv.line(13, 22, 13, 39, st[1])
    cv.rect(12, 39, 13, 40, kr[1])

    # Hanging stabilizing weight bag (重り袋) under tripod center hook
    cv.vline(12, 22, 27, yl[3])
    cv.set(12, 25, yl[4])
    # Canvas sand-weight pouch (x=10..14, y=27..34)
    cv.rect(10, 28, 14, 33, nv[2])
    cv.vline(10, 28, 33, nv[0])
    cv.vline(14, 28, 33, nv[0])
    cv.hline(11, 13, 27, nv[1])
    cv.hline(10, 14, 34, nv[0])
    cv.rect(11, 29, 12, 31, nv[3])
    cv.set(11, 29, nv[4])

    # Tripod front-left & front-right folding aluminum legs
    # Left leg (from x=10,y=22 down to x=4,y=44)
    cv.line(10, 22, 4, 44, st[5])
    cv.line(11, 22, 5, 44, st[2])
    cv.rect(3, 44, 5, 45, kr[1])
    # Right leg (from x=14,y=22 down to x=19,y=44)
    cv.line(14, 22, 19, 44, st[4])
    cv.line(13, 23, 18, 44, st[2])
    cv.rect(18, 44, 20, 45, kr[1])
    # Center folding brace struts
    cv.hline(8, 16, 31, st[3])
    cv.set(12, 31, st[5])

    # Tripod top head & bright red/blue plastic Y-rest bar (x=5..19, y=18..21)
    cv.rect(10, 20, 14, 22, st[2])
    cv.rect(11, 20, 13, 21, st[5])
    cv.hline(5, 19, 20, rd[3])
    cv.hline(5, 19, 21, rd[1])
    # U-notches & end bumpers on rest bar
    for ux in (5, 8, 11, 15, 19):
        cv.set(ux, 19, rd[4])
        cv.set(ux, 20, rd[2])
    cv.set(5, 18, rd[4])
    cv.set(19, 18, rd[4])

    # --- Blue Tackle Box beside tripod (x=18..29, y=33..45) ---
    # 3/4 rectangular box: 4px top lid (y=33..36), 1px bright rim (y=37), front face (y=38..44)
    cv.rect(18, 33, 29, 44, bl[0])
    # Top lid (y=34..37)
    cv.rect(19, 34, 28, 36, bl[3])
    cv.hline(19, 28, 34, bl[4])
    cv.hline(19, 28, 37, bl[5])  # 1px front top edge highlight
    # Recessed black handle on lid
    cv.rect(22, 34, 25, 35, kr[1])
    cv.hline(22, 25, 35, st[4])
    # Eave seam under lid
    cv.hline(19, 28, 38, bl[1])
    # Front body with white tray drawer band & silver latches
    cv.rect(19, 39, 28, 43, bl[2])
    cv.rect(19, 40, 28, 42, cw[4])
    cv.hline(19, 28, 40, cw[5])
    cv.rect(20, 38, 21, 39, st[5])
    cv.rect(26, 38, 27, 39, st[5])
    cv.hline(22, 25, 41, rd[3])  # small tackle sticker

    # --- Two long carbon surf-casting rods (投げ竿) ---
    # Rod 1 (back/upper rod): butt at (2, 43) -> rests on notch at (10, 19) -> tip at (25, 2)
    cv.line(2, 43, 10, 19, kr[1])
    cv.line(3, 43, 11, 19, st[4])
    cv.line(10, 19, 21, 6, st[4])
    cv.line(10, 20, 21, 7, kr[1])
    cv.line(21, 6, 25, 2, wh[6])
    # Fluorescent orange bite-indicator tip & clip-on bell
    cv.set(23, 4, wh[5])
    cv.set(24, 3, or_[4])
    cv.set(25, 2, or_[5])
    cv.set(26, 2, yl[5])
    cv.set(26, 3, yl[3])
    # Rod 1 grip & red accent wrap
    cv.line(2, 43, 5, 34, kr[1])
    cv.line(3, 43, 5, 35, kr[2])
    cv.set(2, 44, kr[0])
    cv.set(5, 34, rd[4])
    cv.set(6, 31, rd[3])
    # Rod 1 spinning reel (hanging beneath shaft around x=6..9, y=32..36)
    cv.rect(6, 33, 9, 36, st[2])
    cv.rect(7, 33, 8, 35, st[5])
    cv.set(8, 34, yl[4])  # gold anodized spool
    cv.set(6, 36, kr[1])  # reel crank handle
    # Guide rings along Rod 1
    for gx, gy in ((14, 15), (18, 11), (21, 7)):
        cv.set(gx, gy, st[6])

    # Rod 2 (front/lower rod): butt at (6, 45) -> rests on notch at (15, 19) -> tip at (29, 4)
    cv.line(6, 45, 15, 19, kr[1])
    cv.line(7, 45, 16, 19, bl[4])  # sleek metallic blue-carbon blank
    cv.line(15, 19, 25, 8, bl[4])
    cv.line(15, 20, 25, 9, kr[1])
    cv.line(25, 8, 29, 4, wh[6])
    # Fluorescent yellow/orange tip
    cv.set(27, 6, wh[5])
    cv.set(28, 5, yl[5])
    cv.set(29, 4, or_[5])
    cv.set(30, 4, or_[4])
    # Rod 2 EVA grip + crimson band
    cv.line(6, 45, 9, 36, kr[1])
    cv.line(7, 45, 9, 37, kr[2])
    cv.set(9, 36, rd[4])
    cv.set(10, 33, st[5])
    # Rod 2 spinning reel (x=10..13, y=34..38)
    cv.rect(10, 35, 13, 38, st[1])
    cv.rect(11, 35, 12, 37, st[5])
    cv.set(12, 36, yl[4])
    cv.set(13, 38, st[4])
    # Guide rings along Rod 2
    for gx, gy in ((18, 17), (21, 13), (24, 10)):
        cv.set(gx, gy, st[6])

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j05-bait-bucket-chair (32x32, 2x2, Class C)
# Cozy harbor angler spot: compact folding camp stool, white-and-blue bait
# cooler, rope water bucket, and landing net
# ---------------------------------------------------------------------------
def gen_bait_bucket_chair() -> Canvas:
    cv = Canvas(32, 32)
    sh = P["asphalt"][0]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    tl = P["teal"]
    gl = P["glass"]
    cr = P["cream"]

    # Ground contact shadows
    cv.ellipse_fill(8, 26, 6.0, 2.2, sh)
    cv.rect(16, 16, 30, 19, sh)
    cv.ellipse_fill(23, 28, 5.8, 2.2, sh)

    # --- 1. Landing Net (タモ網) leaning behind stool at top-left (x=2..16, y=2..16) ---
    # Telescoping pole extending from hoop (11, 9) diagonally down behind cooler/stool to (17, 23)
    cv.line(11, 9, 17, 21, kr[1])
    cv.line(12, 9, 18, 21, st[4])
    cv.set(12, 10, rd[3])
    # Hanging teal mesh bag below hoop (x=3..13, y=5..12)
    for y in range(5, 13):
        for x in range(3, 14):
            dx = (x - 8.0) / 5.2
            dy = (y - 7.5) / 4.2
            if dx * dx + dy * dy <= 1.0 and y >= 5:
                if (x + y) % 2 == 0:
                    cv.set(x, y, tl[2] if y < 10 else tl[1])
                elif y >= 9:
                    cv.set(x, y, tl[0])
    # Oval aluminum net frame (x=2..14, y=2..8)
    for y in range(2, 9):
        for x in range(2, 15):
            dx = (x - 8.0) / 5.8
            dy = (y - 5.0) / 2.8
            d = dx * dx + dy * dy
            if 0.62 <= d <= 1.15:
                cv.set(x, y, st[5] if y <= 4 else st[3])
            elif 1.15 < d <= 1.45 and y >= 5:
                cv.set(x, y, st[1])

    # --- 2. White-and-Blue Bait Cooler (クーラーボックス, x=16..30, y=4..17) ---
    # Crisp 3/4 rectangular cooler: 5px top lid (y=4..8), 1px rim (y=9), front body (y=10..17)
    cv.rect(16, 4, 30, 17, bl[0])
    # Blue insulated top lid (y=5..8)
    cv.rect(17, 5, 29, 8, bl[3])
    cv.hline(17, 29, 5, bl[4])
    cv.hline(17, 29, 8, bl[5])  # front bevel of lid
    # Small bait-access hatch & white carry handle laid across top
    cv.rect(20, 6, 25, 7, bl[2])
    cv.hline(18, 28, 6, wh[5])
    cv.set(18, 7, st[4])
    cv.set(28, 7, st[4])
    # 1px shadow under lid lip
    cv.hline(17, 29, 9, cw[1])
    # Clean white cooler body (y=10..16)
    cv.rect(17, 10, 29, 16, cw[4])
    cv.hline(17, 29, 10, wh[6])
    cv.vline(29, 10, 16, cw[2])
    # Blue brand stripe + silver latch + tiny red fish emblem
    cv.hline(17, 29, 15, bl[3])
    cv.hline(17, 29, 16, bl[2])
    cv.rect(22, 9, 24, 10, st[5])
    cv.hline(20, 22, 12, rd[3])
    cv.set(23, 12, rd[4])

    # --- 3. Compact Folding Camp Stool (x=2..13, y=14..27) ---
    # Back legs (ending higher at y=24, darker steel)
    cv.line(4, 18, 9, 24, st[2])
    cv.line(11, 18, 5, 24, st[2])
    cv.set(4, 24, kr[1])
    cv.set(10, 24, kr[1])
    # Front crossed aluminum X-legs (ending at y=27, brighter steel)
    cv.line(3, 18, 11, 27, st[4])
    cv.line(4, 18, 12, 27, st[5])
    cv.line(11, 18, 3, 27, st[3])
    cv.line(12, 18, 4, 27, st[5])
    cv.rect(2, 26, 4, 27, kr[1])
    cv.rect(11, 26, 13, 27, kr[1])
    # Canvas seat (4px 3/4 top y=14..17 + 1px front hem y=18)
    cv.rect(2, 14, 13, 18, nv[0])
    cv.rect(3, 14, 12, 17, nv[3])
    cv.hline(3, 12, 14, st[5])   # rear silver frame tube
    cv.hline(3, 12, 15, nv[2])   # slight seat dip
    cv.hline(3, 12, 17, st[6])   # front silver frame tube
    cv.hline(4, 11, 16, nv[4])

    # --- 4. Rope Water Bucket (水汲みバケツ, x=18..28, y=19..29) + coiled rope ---
    # Bucket cylindrical body (orange EVA harbor bucket with black rim)
    cv.rect(19, 21, 27, 28, or_[1])
    cv.rect(20, 22, 26, 28, or_[3])
    cv.vline(20, 22, 27, or_[4])
    cv.vline(21, 22, 28, or_[4])
    cv.vline(26, 22, 27, or_[2])
    cv.hline(20, 26, 29, or_[1])
    # 4px elliptical top opening filled with seawater (y=19..22)
    cv.ellipse_fill(23, 20.5, 4.4, 2.0, kr[1])
    cv.ellipse_fill(23, 20.5, 3.5, 1.3, gl[3])
    cv.hline(21, 24, 20, gl[5])
    cv.set(22, 20, wh[6])  # water sparkle
    # Coiled white/cream nylon draw-rope attached to bucket handle & resting on ground (x=13..19, y=25..29)
    cv.line(19, 21, 16, 26, cr[4])
    cv.ellipse_fill(16, 27.5, 2.8, 1.6, cr[2])
    cv.hline(15, 17, 27, cr[5])
    cv.hline(14, 17, 28, cr[4])
    cv.set(16, 27, sh)

    return cv


# ---------------------------------------------------------------------------
# 3. jp-j05-bait-vending-jp (32x48, 2x3, Class A)
# Unmistakable Japanese fishing-port quirky blue-and-yellow 'つりえさ 24H'
# live fishing-bait vending machine glowing beside the pier
# ---------------------------------------------------------------------------
def gen_bait_vending_jp() -> Canvas:
    cv = Canvas(32, 48)
    sh = P["asphalt"][0]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]
    gr = P["green"]

    # Ground shadow (strictly bottom-right contact)
    cv.rect(5, 44, 29, 46, sh)
    cv.rect(27, 41, 30, 45, sh)

    # Strict Class A rectangular box: x=4..27 (vertical side walls, zero trapezoid!)
    # Outer cabinet silhouette (y=3..44)
    cv.rect(4, 3, 27, 44, nv[0])

    # 1) 7px deep parallel rectangular 3/4 top surface (y=3..9)
    cv.rect(5, 4, 26, 9, bl[3])
    cv.hline(5, 26, 4, bl[4])
    cv.rect(6, 5, 25, 8, bl[2])
    # Roof cooling vent unit on top slab
    cv.rect(8, 5, 14, 7, st[3])
    cv.hline(8, 14, 5, st[5])
    cv.hline(9, 13, 7, st[1])
    # Front top cornice edge (1px bright yellow-white awning lip at y=10) + 1px eave shadow (y=11)
    cv.hline(4, 27, 9, yl[4])
    cv.hline(4, 27, 10, yl[5])
    cv.hline(5, 26, 11, nv[0])

    # 2) Front vertical body (y=12..43)
    cv.rect(5, 12, 26, 43, bl[2])
    cv.vline(5, 12, 43, bl[3])   # left lit edge
    cv.vline(26, 12, 43, bl[1])  # right shaded edge

    # Glowing yellow top signboard: 'つりえさ 24H' (x=6..25, y=12..18)
    cv.box(6, 12, 25, 18, yl[5], or_[2])
    cv.hline(7, 24, 13, yl[5])
    cv.hline(7, 24, 17, yl[4])
    # Pixel kana-inspired 'つりえさ' strokes in bold dark navy (x=7..17, y=14..16)
    # 'つ'
    cv.hline(7, 8, 14, nv[0])
    cv.set(8, 15, nv[0])
    cv.set(7, 16, nv[0])
    # 'り'
    cv.vline(10, 14, 15, nv[0])
    cv.vline(11, 14, 16, nv[0])
    # 'え'
    cv.set(13, 14, nv[0])
    cv.hline(13, 14, 15, nv[0])
    cv.set(13, 16, nv[0])
    cv.set(14, 16, nv[0])
    # 'さ'
    cv.hline(16, 17, 14, nv[0])
    cv.set(17, 15, nv[0])
    cv.hline(16, 17, 16, nv[0])
    # Red '24H' badge on right of signboard (x=19..24, y=13..17)
    cv.rect(19, 13, 24, 17, rd[3])
    cv.set(20, 14, wh[6])
    cv.set(20, 16, wh[6])
    cv.set(21, 15, wh[6])
    cv.vline(23, 14, 16, wh[6])

    # 3) Main Refrigerated Display Showcase (left, x=6..19, y=20..35)
    cv.box(6, 20, 19, 35, gl[5], nv[1])
    cv.hline(7, 18, 21, wh[6])  # bright top LED tube inside showcase
    # Two shelves of colorful live-bait boxes (アオイソメ / ジャリメ / オキアミ)
    # Row 1 (y=22..27)
    bait_cols = [(gr[3], gr[5]), (rd[3], or_[4]), (bl[3], cw[5])]
    for idx, (c_dark, c_hi) in enumerate(bait_cols):
        bx = 7 + idx * 4
        cv.rect(bx, 22, bx + 2, 25, c_dark)
        cv.hline(bx, bx + 2, 22, c_hi)
        cv.set(bx + 1, 24, wh[6])
        # Yellow price tag & silver push button
        cv.hline(bx, bx + 2, 26, yl[4])
        cv.set(bx + 1, 27, rd[4])
    cv.hline(7, 18, 28, st[3])  # shelf divider
    # Row 2 (y=29..34)
    bait_cols2 = [(or_[3], yl[5]), (gr[2], gr[4]), (rd[2], rd[4])]
    for idx, (c_dark, c_hi) in enumerate(bait_cols2):
        bx = 7 + idx * 4
        cv.rect(bx, 29, bx + 2, 32, c_dark)
        cv.hline(bx, bx + 2, 29, c_hi)
        cv.set(bx + 1, 31, wh[5])
        cv.hline(bx, bx + 2, 33, yl[4])
        cv.set(bx + 1, 34, rd[4])

    # 4) Right Coin/Bill & Chiller Control Panel (x=21..25, y=20..35)
    cv.box(21, 20, 25, 35, st[4], st[1])
    cv.vline(22, 21, 34, st[5])
    # Digital chiller temp display ('5°C' red LED)
    cv.rect(22, 21, 24, 22, kr[0])
    cv.set(22, 21, rd[4])
    cv.set(24, 21, gr[5])
    # Bill acceptor & coin mechanism
    cv.rect(22, 24, 24, 25, kr[1])
    cv.hline(22, 24, 24, gr[4])  # glowing bill guide
    cv.set(23, 27, kr[0])        # coin slot
    cv.set(22, 27, yl[4])        # 100-yen sticker
    cv.rect(22, 30, 24, 32, kr[1])  # coin return cup

    # 5) Lower cabinet: yellow wave stripe + insulated bait pickup chute (y=36..43)
    cv.hline(5, 26, 36, yl[4])
    cv.hline(5, 26, 37, cw[5])
    # Recessed delivery door (x=7..18, y=38..42)
    cv.box(7, 38, 18, 42, kr[2], st[2])
    cv.hline(8, 17, 39, kr[1])
    cv.hline(8, 17, 41, st[4])
    # Blue fish silhouette icon on lower right corner
    cv.rect(21, 39, 24, 41, yl[4])
    cv.set(25, 40, yl[4])
    # Rubber leveling feet at y=44
    cv.rect(5, 44, 8, 45, kr[1])
    cv.rect(23, 44, 26, 45, kr[1])

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j05-seafood-grill-tbl (48x32, 3x2, Class A)
# Appetizing Japanese seaside hamayaki wooden table with glowing charcoal
# tabletop grill sizzling scallops, turban shells, and prawns
# ---------------------------------------------------------------------------
def gen_seafood_grill_tbl() -> Canvas:
    cv = Canvas(48, 32)
    sh = P["asphalt"][0]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]
    st = P["steel"]
    sn = P["stone"]
    kr = P["kuro"]
    gr = P["foliage"]

    # Ground shadows under table & crate stools
    cv.rect(8, 26, 41, 29, sh)
    cv.rect(2, 23, 8, 26, sh)
    cv.rect(40, 23, 46, 26, sh)

    # --- Side Beer-Crate Stools (浜焼きビールケース椅子, left x=1..7, right x=40..46, y=12..25) ---
    for sx in (1, 40):
        # Wooden seat pad on top of upturned plastic beer crate (4px 3/4 top y=12..15)
        cv.box(sx, 12, sx + 6, 24, bl[2], bl[0])
        cv.rect(sx + 1, 12, sx + 5, 15, cd[4])
        cv.hline(sx + 1, sx + 5, 12, cd[5])
        cv.hline(sx + 1, sx + 5, 15, wd[2])
        # Blue crate body with handle slot & lattice ribs (y=16..24)
        cv.rect(sx + 1, 16, sx + 5, 23, bl[3])
        cv.hline(sx + 2, sx + 4, 18, kr[0])  # crate handhold cutout
        for rx in (sx + 1, sx + 3, sx + 5):
            cv.vline(rx, 20, 23, bl[1])

    # --- Main Hamayaki Timber Table (x=7..40, y=6..28, Class A) ---
    # Back table legs (darker, ending at y=25)
    cv.rect(10, 20, 12, 25, dw[2])
    cv.rect(35, 20, 37, 25, dw[2])

    # Tabletop: thick 12px deep 3/4 rectangular wooden slab (x=7..40, y=6..17)
    cv.box(7, 6, 40, 19, cd[4], wd[0])
    cv.rect(8, 7, 39, 17, cd[4])
    # Warm cedar horizontal plank lines & woodgrain highlights
    cv.hline(8, 39, 7, cd[5])
    for py in (10, 14):
        cv.hline(8, 39, py, wd[3])
        cv.hline(8, 39, py + 1, cd[5])
    # 2px thick front plank bevel & apron shadow
    cv.hline(8, 39, 18, cd[6])
    cv.hline(8, 39, 19, wd[2])
    cv.rect(9, 20, 38, 21, dw[2])  # under-table apron shadow

    # Sturdy front timber legs (ending at y=28)
    for lx in (8, 37):
        cv.rect(lx, 20, lx + 2, 28, wd[1])
        cv.vline(lx + 1, 20, 27, cd[3])
        cv.vline(lx, 21, 27, cd[4])

    # --- Tabletop Condiments & Cold Draft Beer ---
    # Left: red-cap soy sauce dispenser (醤油差し, x=10..11, y=7..11) + small white tare dish (x=10..13, y=13..15)
    cv.rect(10, 9, 11, 11, dw[1])
    cv.set(10, 9, wh[5])
    cv.hline(10, 11, 7, rd[4])
    cv.hline(10, 11, 8, rd[3])
    # Small white dipping saucer + silver tongs
    cv.ellipse_fill(11.5, 14.5, 2.0, 1.2, wh[5])
    cv.set(11, 14, dw[3])  # soy sauce pool
    cv.line(13, 16, 15, 13, st[5])
    cv.line(14, 16, 15, 14, st[4])

    # Right: frosty mug of cold draft beer (生ビール, x=34..37, y=6..11) + white plate with lemon wedges (x=33..37, y=13..16)
    cv.rect(34, 7, 36, 11, yl[4])
    cv.vline(34, 7, 11, yl[5])
    cv.vline(36, 7, 11, or_[3])
    cv.hline(34, 36, 6, wh[6])  # frothy white foam head
    cv.hline(34, 36, 7, wh[5])
    cv.vline(37, 8, 10, wh[4])  # glass mug handle
    # Plate on bottom-right of tabletop
    cv.ellipse_fill(35, 14.5, 2.5, 1.4, wh[5])
    cv.set(34, 14, yl[5])
    cv.set(35, 14, yl[4])
    cv.set(36, 15, gr[5])

    # --- Center Glowing Charcoal Shichirin Tabletop Grill (七輪, x=16..31, y=4..16) ---
    # Table cast shadow directly to bottom-right of shichirin
    cv.rect(17, 15, 32, 16, wd[2])
    # Diatomite clay shichirin lower body (y=11..15) showing 3D height above table
    cv.rect(17, 11, 30, 15, cr[3])
    cv.hline(18, 29, 15, sn[2])
    cv.vline(17, 11, 14, sn[2])
    cv.vline(30, 11, 14, sn[2])
    cv.rect(18, 12, 29, 14, cr[4])
    cv.hline(18, 29, 12, cr[2])  # brass/dark band under mesh
    cv.rect(22, 13, 25, 14, kr[1])  # draft air vent door on front of shichirin
    cv.set(23, 13, or_[4])          # ember glow peeking from lower vent!

    # Wire grill grate overhanging shichirin top (x=16..31, y=4..11)
    cv.box(16, 4, 31, 11, kr[1], st[1])
    # Glowing binchotan charcoal bed underneath wire mesh (x=17..30, y=5..10)
    for y in range(5, 11):
        for x in range(17, 31):
            dist = abs(x - 23.5) / 6.5 + abs(y - 7.5) / 3.2
            if dist < 0.55:
                cv.set(x, y, yl[4] if (x + y) % 2 == 0 else or_[4])
            elif dist < 0.92:
                cv.set(x, y, rd[3] if (x + y) % 2 == 0 else or_[3])
            else:
                cv.set(x, y, rd[1])
    # Subtle fine wire-mesh bars over embers
    for gx in range(18, 30, 3):
        for gy in range(5, 11, 2):
            cv.set(gx, gy, st[3])
    cv.hline(16, 31, 4, st[3])
    cv.hline(16, 31, 11, st[4])

    # Sizzling Seafood on the Grill!
    # 1) Scallop shell #1 (ホタテ, rounded fan shell top-left x=18..20, y=5..7)
    cv.hline(18, 20, 5, wh[6])
    cv.hline(18, 20, 6, wh[5])
    cv.set(19, 7, wh[4])
    cv.set(19, 6, or_[4])  # bright orange scallop roe coral
    # 2) Scallop shell #2 (bottom-left x=19..21, y=8..10)
    cv.hline(19, 21, 8, wh[6])
    cv.hline(19, 21, 9, wh[5])
    cv.set(20, 10, wh[4])
    cv.set(20, 9, or_[5])
    # 3) Turban shell (サザエの壺焼き, spiral shell top-right x=25..28, y=4..7)
    cv.rect(25, 5, 28, 6, sn[2])
    cv.hline(26, 27, 4, dw[2])
    cv.hline(26, 27, 7, sn[1])
    cv.set(26, 5, gr[4])   # bubbling herb/soy opening
    cv.set(27, 5, wh[6])   # broth bubble
    # 4) Sizzling curved Prawn (エビ, bottom-right x=24..29, y=8..10)
    cv.hline(25, 28, 8, or_[5])
    cv.hline(24, 29, 9, rd[4])
    cv.set(24, 10, rd[3])  # tail fan
    cv.set(28, 9, yl[5])   # grill char highlight

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j05-shirasu-sign-flag (32x32, 2x2, Class B)
# Charming Kamakura seaside eatery indigo nobori flag & wooden A-frame
# chalkboard advertising fresh whitebait rice bowls (shirasudon)
# ---------------------------------------------------------------------------
def gen_shirasu_sign_flag() -> Canvas:
    cv = Canvas(32, 32)
    sh = P["asphalt"][0]
    nv = P["navy"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    md = P["midori"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["foliage"]
    cn = P["concrete"]
    st = P["steel"]

    # Ground shadows
    cv.rect(3, 28, 11, 30, sh)
    cv.rect(15, 27, 30, 30, sh)

    # --- Left: Indigo Nobori Flag ('生しらす' banner, x=3..14, y=1..30) ---
    # 3/4 Blue/Concrete Water-Weight Stand Base (x=3..9, y=24..29)
    cv.box(3, 24, 9, 29, bl[2], nv[0])
    cv.rect(4, 25, 8, 26, bl[4])  # 3/4 top face of weight stand
    cv.hline(4, 8, 27, bl[3])     # front face
    cv.set(6, 25, cn[5])          # pole collar

    # White fiberglass vertical pole (x=6, y=2..25) + top crossbar (x=6..14, y=2)
    cv.vline(6, 2, 25, cw[5])
    cv.vline(5, 3, 24, cw[2])
    cv.hline(6, 14, 2, cw[5])
    cv.set(6, 1, yl[4])  # pole finial cap

    # Indigo Nobori Banner Cloth (x=7..14, y=3..22)
    cv.rect(7, 3, 14, 21, nv[2])
    cv.vline(7, 3, 21, nv[3])
    cv.vline(14, 3, 20, nv[1])
    cv.hline(8, 13, 22, nv[1])  # fluttering bottom hem
    # White rod loops attaching cloth to pole & top arm
    for lx in (8, 11, 13):
        cv.set(lx, 3, wh[6])
    for ly in (6, 11, 16, 20):
        cv.set(7, ly, wh[6])
    # Top stylized blue-white Kamakura ocean wave crest on banner (y=4..6)
    cv.hline(8, 13, 4, bl[4])
    cv.set(9, 5, wh[6])
    cv.set(12, 5, wh[6])
    # Bold white vertical calligraphy strokes ('し・ら・す') along center (x=9..12, y=7..18)
    # 'し' (y=7..10)
    cv.vline(10, 7, 9, wh[6])
    cv.hline(10, 12, 10, wh[6])
    # 'ら' (y=12..15)
    cv.hline(10, 11, 12, wh[6])
    cv.set(9, 13, wh[6])
    cv.hline(10, 12, 14, wh[6])
    cv.set(11, 15, wh[5])
    # 'す' (y=17..19)
    cv.hline(9, 12, 17, wh[6])
    cv.vline(11, 16, 19, wh[6])
    cv.set(10, 18, wh[5])
    # Red hanko stamp at bottom-right of banner
    cv.rect(12, 19, 13, 20, rd[3])

    # --- Right: Wooden A-Frame Sidewalk Chalkboard (立て看板, x=15..29, y=10..29, Class B) ---
    # Rear A-frame support legs (offset right & ending higher at y=26 for clear 3/4 depth!)
    cv.vline(19, 24, 26, wd[1])
    cv.vline(28, 13, 26, wd[2])
    cv.vline(29, 15, 26, wd[0])
    cv.hline(26, 28, 22, st[4])  # folding brass/steel spreader hinge bar

    # Front wooden frame + 2px top ridge cap (x=15..27, y=10..29)
    cv.rect(15, 11, 27, 26, wd[1])
    # 2px top wooden cap (Class B slim signboard top depth)
    cv.hline(15, 27, 10, cd[5])
    cv.hline(15, 27, 11, cd[6])
    # Left & right cedar stiles extending down as front legs (y=12..29)
    cv.rect(15, 12, 16, 29, cd[4])
    cv.vline(15, 12, 29, wd[1])
    cv.rect(26, 12, 27, 29, cd[3])
    cv.vline(27, 12, 29, wd[0])
    cv.hline(16, 26, 25, cd[4])
    cv.hline(16, 26, 26, wd[1])

    # Dark green-slate chalkboard surface (x=17..25, y=12..24)
    cv.rect(17, 12, 25, 24, md[0])
    cv.hline(17, 25, 12, kr[0])
    # Top yellow chalk header dots
    cv.hline(18, 20, 13, yl[4])
    cv.hline(22, 24, 13, wh[5])

    # Appetizing Shirasudon Bowl illustration drawn on chalkboard (x=18..24, y=15..22)!
    # Fluffy white mound of shirasu + green shiso leaf + golden raw egg yolk in center
    cv.hline(19, 23, 16, wh[5])
    cv.hline(18, 24, 17, wh[6])
    cv.hline(18, 24, 18, wh[5])
    cv.set(18, 17, gr[5])   # green shiso leaf peeking out
    cv.set(19, 17, gr[4])
    cv.rect(20, 16, 21, 17, or_[4])  # glossy egg yolk!
    cv.set(20, 16, yl[5])
    # Red lacquer donburi bowl (y=19..21)
    cv.hline(18, 24, 19, rd[4])
    cv.hline(19, 23, 20, rd[3])
    cv.hline(20, 22, 21, rd[2])
    # Price chalk line at bottom ('¥980')
    cv.hline(19, 23, 23, yl[5])
    cv.set(18, 23, rd[4])

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j05-beach-cafe-deck (48x32, 3x2, Class A)
# Breezy Shonan coastal white-wood terrace table set with twin iced coffees,
# lemon soda, and rattan chairs overlooking the sea
# ---------------------------------------------------------------------------
def gen_beach_cafe_deck() -> Canvas:
    cv = Canvas(48, 32)
    sh = P["asphalt"][0]
    cw = P["coolwhite"]
    wh = P["white"]
    sw = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]

    # Ground shadows under chairs & white terrace table
    cv.ellipse_fill(9, 27, 6.0, 2.2, sh)
    cv.ellipse_fill(39, 27, 6.0, 2.2, sh)
    cv.rect(16, 26, 33, 29, sh)

    # --- Left Woven Rattan Chair (x=3..14, y=8..28) facing right toward table ---
    # Back legs (higher y=25) & front legs (lower y=28)
    cv.vline(5, 21, 25, wd[2])
    cv.vline(12, 21, 25, wd[2])
    cv.vline(4, 21, 28, wd[1])
    cv.vline(13, 21, 28, wd[1])
    # Woven rattan backrest + curved side arms (x=3..11, y=8..20)
    cv.box(3, 8, 9, 19, sw[3], wd[2])
    # Rattan checkerboard weave texture
    for ry in range(9, 19):
        for rx in range(4, 9):
            cv.set(rx, ry, sw[4] if (rx + ry) % 2 == 0 else cd[3])
    cv.hline(4, 8, 8, sw[5])  # top rim of rattan back
    # 5px deep 3/4 sky-blue seat cushion (x=5..13, y=15..19) + rattan seat apron (y=20..21)
    cv.rect(5, 15, 13, 19, bl[4])
    cv.hline(5, 13, 15, bl[5])
    cv.hline(5, 13, 19, bl[3])
    cv.hline(4, 13, 20, sw[3])
    cv.hline(4, 13, 21, wd[2])
    # Front rattan armrest post
    cv.rect(3, 13, 5, 20, sw[4])
    cv.vline(3, 13, 20, wd[2])
    cv.hline(4, 9, 13, sw[5])

    # --- Right Woven Rattan Chair (x=33..44, y=8..28) facing left toward table ---
    cv.vline(35, 21, 25, wd[2])
    cv.vline(42, 21, 25, wd[2])
    cv.vline(34, 21, 28, wd[1])
    cv.vline(43, 21, 28, wd[1])
    cv.box(38, 8, 44, 19, sw[3], wd[2])
    for ry in range(9, 19):
        for rx in range(39, 44):
            cv.set(rx, ry, sw[4] if (rx + ry) % 2 == 0 else cd[3])
    cv.hline(39, 43, 8, sw[5])
    # 5px deep 3/4 sky-blue seat cushion (x=34..42, y=15..19)
    cv.rect(34, 15, 42, 19, bl[4])
    cv.hline(34, 42, 15, bl[5])
    cv.hline(34, 42, 19, bl[3])
    cv.hline(34, 43, 20, sw[3])
    cv.hline(34, 43, 21, wd[2])
    # Front rattan armrest
    cv.rect(42, 13, 44, 20, sw[3])
    cv.vline(44, 13, 20, wd[1])
    cv.hline(38, 43, 13, sw[5])

    # --- Center White-Wood Shonan Terrace Table (x=15..32, y=7..28, Class A) ---
    # Back white-wood legs (ending at y=24)
    cv.rect(17, 19, 18, 24, cw[1])
    cv.rect(29, 19, 30, 24, cw[1])
    # Cross stretcher under table
    cv.hline(18, 29, 23, cw[2])

    # 10px deep 3/4 slatted white-wood tabletop (x=15..32, y=7..16)
    cv.box(15, 7, 32, 18, wh[5], cw[0])
    cv.rect(16, 8, 31, 16, wh[5])
    cv.hline(16, 31, 7, wh[6])
    # Sunlit white plank slats
    for sy in (10, 13):
        cv.hline(16, 31, sy, cw[3])
        cv.hline(16, 31, sy + 1, wh[6])
    # 2px front tabletop edge + 1px under-eave shadow
    cv.hline(16, 31, 17, wh[6])
    cv.hline(16, 31, 18, cw[2])
    cv.hline(16, 31, 19, cw[0])

    # Front white-wood legs (ending at y=28)
    for lx in (16, 30):
        cv.rect(lx, 19, lx + 1, 28, cw[1])
        cv.vline(lx, 20, 27, wh[5])
        cv.vline(lx + 1, 20, 27, cw[3])

    # --- Café Drinks on the White Tabletop ---
    # 1) Iced Coffee #1 (left, x=18..20, y=5..11)
    cv.set(17, 4, rd[4])  # red bendy straw
    cv.vline(18, 4, 6, rd[4])
    cv.rect(18, 6, 20, 11, dw[2])
    cv.hline(18, 20, 6, cw[5])   # glass rim
    cv.set(19, 7, wh[6])         # ice cube glint
    cv.set(18, 9, cd[5])         # milk swirl
    cv.hline(18, 20, 11, cw[3])  # coaster

    # 2) Iced Coffee #2 (center-left, x=22..24, y=7..13)
    cv.set(24, 5, gr[4])  # green straw
    cv.vline(23, 5, 7, gr[4])
    cv.rect(22, 8, 24, 13, dw[2])
    cv.hline(22, 24, 8, cw[5])
    cv.set(22, 9, wh[6])
    cv.set(23, 11, cd[5])
    cv.hline(22, 24, 13, cw[3])

    # 3) Sparkling Shonan Lemon Soda (right, x=27..29, y=5..12)
    cv.vline(29, 4, 6, yl[5])    # yellow straw
    cv.rect(27, 6, 29, 12, gl[4])
    cv.vline(27, 7, 11, gl[5])
    cv.hline(27, 29, 6, wh[6])
    cv.set(28, 9, wh[6])         # fizz bubble
    cv.rect(26, 6, 27, 7, yl[5]) # bright yellow lemon slice perched on glass rim!
    cv.set(26, 7, yl[3])
    cv.set(28, 6, gr[4])         # mint leaf garnish
    cv.hline(27, 29, 12, cw[3])

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j05-anchor-display (32x32, 2x2, Class C)
# Monumental salt-patinated iron ship anchor resting on a weathered granite
# harbor plaza plinth with thick anchor chain
# ---------------------------------------------------------------------------
def gen_anchor_display() -> Canvas:
    cv = Canvas(32, 32)
    sh = P["asphalt"][0]
    sn = P["stone"]
    cn = P["concrete"]
    kr = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]

    # Ground shadow around stepped granite base
    cv.rect(3, 28, 29, 30, sh)

    # --- Weathered Granite Harbor Plaza Plinth (x=3..28, y=17..29) ---
    # Lower granite curb step (x=3..28, y=28..29)
    cv.rect(3, 28, 28, 29, sn[1])
    cv.hline(4, 27, 28, sn[3])
    # Plinth body: 7px deep 3/4 flat top (y=17..23) + 4px front chiseled blocks (y=24..27)
    cv.box(4, 17, 27, 27, sn[3], sn[0])
    # Top granite surface (y=18..22)
    cv.rect(5, 18, 26, 22, sn[5])
    cv.hline(5, 26, 17, sn[4])
    # Salt weathering speckles on top slab
    for sx, sy in ((7, 19), (11, 21), (20, 19), (24, 21)):
        cv.set(sx, sy, cn[5])
    for sx, sy in ((9, 20), (22, 20)):
        cv.set(sx, sy, sn[3])
    # 1px bright front bevel edge of top slab (y=23)
    cv.hline(5, 26, 23, sn[6])
    # Front vertical ashlar stone blocks (y=24..27)
    cv.rect(5, 24, 26, 27, sn[2])
    cv.hline(5, 26, 24, sn[1])  # under-bevel shadow
    for jx in (10, 21):
        cv.vline(jx, 24, 27, sn[1])
    # Small bronze harbor memorial plaque centered on front face (x=13..18, y=25..26)
    cv.rect(13, 25, 18, 26, or_[2])
    cv.hline(14, 17, 25, yl[4])

    # Cast shadow of anchor across the top granite slab
    cv.ellipse_fill(16, 21, 7.0, 1.8, sn[2])

    # --- Monumental Salt-Patinated Cast-Iron Admiralty Anchor (x=6..25, y=2..22) ---
    # Top shackle ring (x=14..17, y=2..5) with genuine transparent hole
    cv.box(14, 2, 17, 5, kr[2], kr[0])
    cv.set(15, 3, None)
    cv.set(16, 3, None)
    cv.hline(14, 17, 2, st[4])

    # Horizontal cross-stock bar (x=9..22, y=6..8) with ball/collar ends
    cv.rect(9, 6, 22, 8, kr[1])
    cv.hline(10, 21, 6, st[4])
    cv.hline(10, 21, 7, kr[3])
    cv.rect(8, 6, 9, 8, st[3])
    cv.rect(22, 6, 23, 8, kr[2])
    cv.set(11, 7, tl[3])  # sea verdigris patina

    # Heavy central vertical/tilted iron shank (x=14..17, y=5..21)
    cv.rect(14, 5, 17, 21, kr[1])
    cv.vline(15, 5, 20, kr[3])
    cv.vline(14, 6, 19, st[4])   # sunlit left iron bevel
    cv.set(15, 11, tl[3])        # salt/verdigris crust
    cv.set(15, 12, cw[3])
    cv.set(16, 15, tl[2])

    # Wide sweeping curved twin anchor arms & triangular fluke palms (x=6..25, y=13..22)
    # Crown bottom U-curve (y=19..22)
    cv.rect(10, 20, 21, 22, kr[0])
    cv.rect(11, 19, 20, 21, kr[2])
    cv.hline(12, 19, 19, st[4])
    # Left arm & fluke palm (x=6..12, y=13..20)
    cv.rect(8, 17, 11, 20, kr[1])
    cv.line(12, 19, 8, 15, st[4])
    cv.line(11, 20, 7, 16, kr[2])
    cv.line(10, 21, 7, 18, kr[0])
    # Triangular fluke palm on left
    cv.rect(6, 14, 9, 17, kr[2])
    cv.set(6, 13, st[5])
    cv.hline(7, 9, 14, st[4])
    cv.set(8, 16, tl[3])
    # Right arm & fluke palm (x=19..25, y=13..20)
    cv.rect(20, 17, 23, 20, kr[1])
    cv.line(19, 19, 23, 15, kr[3])
    cv.line(20, 20, 24, 16, kr[1])
    cv.line(21, 21, 24, 18, kr[0])
    cv.rect(22, 14, 25, 17, kr[2])
    cv.set(25, 13, st[4])
    cv.hline(22, 24, 14, st[3])
    cv.set(23, 15, cw[3])

    # --- Thick Interlocking Iron Anchor Chain draping down plinth (x=17..28, y=18..29) ---
    chain_pts = [(17, 18), (19, 19), (21, 21), (22, 23), (23, 25), (25, 27), (27, 28)]
    for idx, (cx, cy) in enumerate(chain_pts):
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, kr[0])
        cv.set(cx, cy - 1, st[4] if idx % 2 == 0 else kr[3])
        cv.set(cx - 1, cy, kr[3])

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j05-telescope-coin (16x32, 1x2, Class C)
# Nostalgic silver-blue Japanese scenic-overlook coin-operated binocular
# telescope on pedestal with wooden child step-stool
# ---------------------------------------------------------------------------
def gen_telescope_coin() -> Canvas:
    cv = Canvas(16, 32)
    sh = P["asphalt"][0]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    gl = P["glass"]

    # Ground shadows under pedestal & wooden step-stool
    cv.ellipse_fill(6.5, 27.5, 4.5, 1.8, sh)
    cv.rect(8, 28, 15, 30, sh)

    # --- Cast-Iron & Blue Pedestal Post (x=2..10, y=11..28) ---
    # Circular bolted base flange (3/4 ellipse at y=25..28)
    cv.ellipse_fill(6.5, 26.5, 4.0, 1.6, nv[0])
    cv.ellipse_fill(6.5, 26.0, 3.3, 1.2, bl[3])
    cv.set(4, 26, st[5])  # anchor bolts
    cv.set(9, 26, st[5])
    # Cylindrical pedestal column (x=5..8, y=15..25)
    cv.vline(5, 15, 25, nv[0])
    cv.vline(6, 15, 25, bl[4])  # lit left cylinder highlight
    cv.vline(7, 15, 25, bl[3])
    cv.vline(8, 15, 25, bl[1])
    # 100-Yen Coin Mechanism Box & U-Swivel Yoke (x=4..9, y=10..15)
    cv.box(4, 11, 9, 15, st[4], st[1])
    cv.vline(5, 12, 14, st[5])
    cv.set(7, 12, kr[0])  # coin slot
    cv.set(7, 14, rd[4])  # red coin-return button
    # Swivel fork yoke (y=9..11)
    cv.vline(5, 9, 11, st[3])
    cv.vline(8, 9, 11, st[2])

    # --- Twin Silver-Blue Binocular Telescope Head (x=1..12, y=3..9) ---
    # Aimed toward upper-left ocean view so 3/4 rounded top & twin barrels read clearly!
    # Main binocular body housing (x=2..11, y=4..8)
    cv.rect(2, 4, 11, 8, st[2])
    # 3px rounded top plane of twin barrels (y=3..5)
    cv.hline(3, 9, 3, st[4])
    cv.hline(2, 10, 4, cw[5])
    cv.hline(2, 10, 5, st[5])
    # Classic Japanese tourist-telescope sky-blue accent band
    cv.hline(4, 9, 6, bl[4])
    cv.hline(4, 9, 7, bl[2])
    # Front-left twin objective lens hoods & glass glint (x=1..2, y=4..7)
    cv.vline(1, 4, 7, kr[1])
    cv.set(2, 5, gl[5])
    cv.set(2, 6, wh[6])
    # Rear-right dual black rubber eyepieces (x=11..12, y=5..7)
    cv.rect(11, 5, 12, 7, kr[1])
    cv.set(11, 4, kr[2])
    cv.set(12, 5, st[3])

    # --- Wooden Child Step-Stool (踏み台, x=8..14, y=22..29) tucked beside eyepieces ---
    # 3px deep 3/4 slatted cedar top (y=22..24) + 1px front edge (y=25) + legs (y=26..29)
    cv.rect(8, 22, 14, 25, wd[1])
    cv.rect(9, 22, 13, 24, cd[4])
    cv.hline(9, 13, 22, cd[5])
    cv.hline(9, 13, 23, wd[3])  # center slat gap
    cv.hline(9, 13, 25, cd[6])  # bright front edge
    # Stool legs (back legs shorter, front legs to y=29)
    cv.vline(9, 26, 29, wd[1])
    cv.vline(10, 26, 29, cd[3])
    cv.vline(13, 26, 29, cd[3])
    cv.vline(14, 26, 29, wd[0])
    cv.hline(10, 13, 27, wd[2])  # lower cross brace

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j05-coast-bench-view (48x16, 3x1, Class A)
# Sun-bleached pale-blue wooden Japanese seaside promenade bench with
# wrought-iron armrests facing the ocean breeze
# ---------------------------------------------------------------------------
def gen_coast_bench_view() -> Canvas:
    cv = Canvas(48, 16)
    sh = P["asphalt"][0]
    tl = P["tile"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    st = P["steel"]

    # Ground contact shadow underneath legs & bench span
    cv.rect(3, 14, 44, 15, sh)

    # Rear vertical wrought-iron backrest stanchions (x=7, 23..24, 40, y=1..13)
    for ix in (7, 23, 24, 40):
        cv.vline(ix, 1, 13, kr[1])

    # --- Backrest: Two Sun-Bleached Pale-Blue Wooden Slats (x=5..42, y=1..6) ---
    # Upper slat (y=1..3)
    cv.box(5, 1, 42, 3, tl[5], tl[1])
    cv.hline(6, 41, 1, cw[5])  # sun-bleached top bevel
    cv.hline(6, 41, 2, tl[6])
    # Sun-bleached woodgrain & bolt rivets
    for wx in (10, 11, 18, 29, 30, 36):
        cv.set(wx, 2, cw[5])
    for bx in (7, 23, 40):
        cv.set(bx, 2, st[3])

    # Lower backrest slat (y=4..6)
    cv.box(5, 4, 42, 6, tl[4], tl[1])
    cv.hline(6, 41, 5, tl[5])
    for wx in (13, 14, 21, 33, 34):
        cv.set(wx, 5, tl[6])
    for bx in (7, 23, 40):
        cv.set(bx, 5, st[2])

    # --- 5px Deep 3/4 Seat Plane (x=4..43, y=7..11) + 1px Front Apron (y=12) ---
    # Strict view34-guide rule: seat top >= 5px + legs (never a thin 2px strip!)
    cv.rect(4, 7, 43, 12, tl[1])
    # Rear seat slat (y=7..8)
    cv.hline(5, 42, 7, tl[4])
    cv.hline(5, 42, 8, tl[5])
    # Middle seam & front sun-bright seat slats (y=9..11)
    cv.hline(5, 42, 9, tl[2])
    cv.hline(5, 42, 10, tl[6])
    cv.hline(5, 42, 11, cw[5])  # crisp front seat edge highlight
    # Bleached coastal grain accents on seat
    for wx in (9, 10, 16, 27, 28, 37, 38):
        cv.set(wx, 8, cw[4])
        cv.set(wx + 1, 10, wh[6])
    # 1px front thickness & under-seat shadow bar
    cv.hline(5, 42, 12, bl[3])
    cv.hline(6, 41, 13, kr[0])

    # --- Center Wrought-Iron Support Leg (x=23..24, y=12..15) ---
    cv.rect(23, 12, 24, 15, kr[1])
    cv.set(23, 13, st[3])

    # --- Left & Right Scrolled Wrought-Iron Armrests & Legs (x=2..5 and x=42..45) ---
    # Left armrest & front/back legs
    cv.rect(3, 5, 5, 13, kr[1])   # rear post ending at y=13
    cv.hline(2, 5, 5, st[4])      # curved top iron armrest rail
    cv.hline(2, 4, 6, kr[2])
    cv.vline(2, 6, 15, kr[1])     # front scrolled leg down to y=15
    cv.vline(3, 6, 15, kr[2])
    cv.vline(2, 7, 11, st[3])     # iron highlight
    cv.set(4, 14, kr[1])          # scrolled iron foot curl

    # Right armrest & front/back legs
    cv.rect(42, 5, 44, 13, kr[1])
    cv.hline(42, 45, 5, st[4])
    cv.hline(43, 45, 6, kr[2])
    cv.vline(44, 6, 15, kr[2])
    cv.vline(45, 6, 15, kr[0])
    cv.vline(44, 7, 11, st[3])
    cv.set(43, 14, kr[1])

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j05-harbor-cat-barrel (32x32, 2x2, Class C)
# Beloved Japanese fishing-village sight: two plump calico & mackerel-tabby
# harbor cats lounging atop a warm wooden crate & net
# ---------------------------------------------------------------------------
def gen_harbor_cat_barrel() -> Canvas:
    cv = Canvas(32, 32)
    sh = P["asphalt"][0]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    tl = P["teal"]
    or_ = P["orange"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    pk = P["pink"]
    bl = P["blue"]

    # Ground shadows under wooden crate & draped fishing net mound
    cv.rect(3, 27, 30, 30, sh)

    # --- Warm Weathered Wooden Fish Crate (木箱, x=3..24, y=12..28) ---
    # 6px deep 3/4 slatted wooden crate top (y=12..17) + 1px bright rim (y=18) + slatted front (y=19..28)
    cv.box(3, 12, 24, 28, cd[3], wd[0])
    # Top wooden planks (y=13..17)
    cv.rect(4, 13, 23, 17, cd[4])
    cv.hline(4, 23, 12, cd[5])
    cv.hline(4, 23, 15, wd[2])  # plank seam on top
    cv.hline(4, 23, 18, cd[6])  # crisp 1px front top edge
    # Front horizontal crate slats & vertical corner battens (y=19..27)
    cv.rect(4, 19, 23, 27, cd[3])
    cv.hline(4, 23, 19, wd[2])  # eave shadow below top rim
    for py in (22, 25):
        cv.hline(4, 23, py, dw[2])
        cv.hline(4, 23, py + 1, cd[4])
    # Vertical corner wood battens with nail dots
    cv.rect(4, 19, 5, 27, cd[4])
    cv.rect(22, 19, 23, 27, cd[2])
    for ny in (20, 23, 26):
        cv.set(4, ny, wd[1])
        cv.set(22, ny, wd[1])
    # Faded blue harbor Cooperative stamp ('漁協') on front plank
    cv.rect(8, 20, 11, 21, bl[2])
    cv.set(13, 20, bl[2])

    # --- Bundled Teal Fishing Net & Orange Float draped over right corner (x=19..30, y=16..29) ---
    for y in range(17, 29):
        for x in range(19, 30):
            dx = (x - 24.5) / 5.5
            dy = (y - 23.5) / 5.8
            if dx * dx + dy * dy <= 1.0:
                if (x + y) % 2 == 0:
                    cv.set(x, y, tl[3] if y < 23 else tl[2])
                else:
                    cv.set(x, y, tl[1] if y < 25 else tl[0])
    # Net outline & folds
    cv.hline(21, 28, 28, tl[0])
    # Round orange-and-white harbor float (浮き玉) nestled in the net (x=25..28, y=24..27)
    cv.rect(25, 24, 28, 27, or_[3])
    cv.set(26, 24, or_[5])
    cv.set(25, 25, wh[6])
    cv.set(28, 27, or_[1])

    # Cast shadows of the two plump cats on the wooden crate lid
    cv.hline(5, 14, 15, wd[2])
    cv.hline(15, 23, 16, wd[2])

    # --- Cat 1: Plump Sleeping Calico Cat (三毛猫, loafing on left x=5..14, y=6..15) ---
    # Plump rounded loaf body (x=5..13, y=9..14)
    cv.rect(6, 9, 13, 14, wh[5])
    cv.rect(5, 10, 13, 13, wh[6])
    # Outline in warm dark umber/charcoal (zero pure black)
    cv.hline(7, 12, 8, wd[1])
    cv.hline(6, 13, 14, cr[2])
    cv.vline(5, 10, 13, wd[1])
    cv.vline(14, 10, 13, wd[1])
    # Calico patches: warm ginger-orange patch & dark umber patch on back!
    cv.rect(9, 9, 11, 11, or_[4])
    cv.set(10, 9, or_[5])
    cv.rect(12, 10, 13, 12, dw[2])
    # Calico head & pointed ears on left-front (x=6..10, y=6..12)
    cv.set(6, 6, wd[1])       # left ear tip (dark calico ear)
    cv.set(6, 7, dw[2])
    cv.set(7, 7, pk[3])       # pink inner ear
    cv.set(10, 6, or_[3])     # right ear tip (ginger ear)
    cv.set(10, 7, or_[4])
    cv.set(9, 7, pk[3])
    cv.rect(6, 8, 10, 11, wh[6])
    cv.set(6, 8, dw[2])       # dark patch over left forehead
    cv.set(10, 8, or_[4])     # orange patch over right forehead
    # Peaceful sleeping eyes & tiny pink nose
    cv.set(7, 10, wd[1])
    cv.set(9, 10, wd[1])
    cv.set(8, 11, pk[3])
    # Tucked white paws & curled tri-color tail along front (y=13..14)
    cv.set(7, 13, wh[6])
    cv.set(9, 13, wh[6])
    cv.hline(11, 13, 13, or_[4])
    cv.set(13, 14, dw[2])

    # --- Cat 2: Plump Mackerel-Tabby Cat (サバトラ, lounging on right x=15..23, y=6..21) ---
    # Sitting/lounging body on right side of crate lid (x=15..22, y=9..15)
    cv.rect(16, 10, 22, 15, ib[5])
    cv.vline(15, 11, 14, kr[2])
    cv.vline(23, 11, 14, kr[1])
    cv.hline(16, 22, 9, kr[2])
    # Mackerel tabby dark stripes across back & flank
    for sy in (11, 13):
        cv.hline(19, 22, sy, kr[2])
    cv.hline(16, 21, 12, ib[6])
    # Snowy white chest bib & front paws resting on crate rim (x=16..19, y=12..15)
    cv.rect(16, 12, 18, 15, wh[5])
    cv.set(16, 15, wh[6])
    cv.set(18, 15, wh[6])
    # Tabby head & perky ears (x=15..20, y=5..11)
    cv.set(15, 5, kr[2])
    cv.set(15, 6, ib[4])
    cv.set(16, 6, pk[3])
    cv.set(20, 5, kr[2])
    cv.set(20, 6, ib[4])
    cv.set(19, 6, pk[3])
    cv.rect(15, 7, 20, 10, ib[5])
    cv.hline(16, 19, 7, kr[2])  # tabby 'M' forehead stripe
    cv.set(17, 8, ib[6])
    cv.set(18, 8, ib[6])
    # Drowsy sunny eyes + white muzzle + pink nose
    cv.set(16, 9, kr[1])
    cv.set(19, 9, kr[1])
    cv.rect(17, 9, 18, 10, wh[6])
    cv.set(17, 10, pk[3])
    # Playful striped tabby tail dangling down over the front edge of the crate (x=20..22, y=15..21)!
    cv.vline(21, 15, 20, ib[5])
    cv.vline(22, 16, 20, kr[1])
    cv.set(21, 16, kr[2])
    cv.set(21, 18, kr[2])
    cv.set(21, 20, kr[2])
    cv.set(20, 21, ib[6])  # white/silver tail tip curl

    return cv


SPECS = [
    ("jp-j05-fishing-rod-tripod", "2x3 (32x48) C | surf-casting rods on tripod + tackle box", gen_fishing_rod_tripod),
    ("jp-j05-bait-bucket-chair", "2x2 (32x32) C | camp stool, bait cooler, rope bucket & net", gen_bait_bucket_chair),
    ("jp-j05-bait-vending-jp", "2x3 (32x48) A | quirky 24H live fishing-bait vending machine", gen_bait_vending_jp),
    ("jp-j05-seafood-grill-tbl", "3x2 (48x32) A | hamayaki table + sizzling charcoal seafood grill", gen_seafood_grill_tbl),
    ("jp-j05-shirasu-sign-flag", "2x2 (32x32) B | indigo shirasudon nobori flag + A-frame chalkboard", gen_shirasu_sign_flag),
    ("jp-j05-beach-cafe-deck", "3x2 (48x32) A | Shonan white terrace table, drinks & rattan chairs", gen_beach_cafe_deck),
    ("jp-j05-anchor-display", "2x2 (32x32) C | salt-patinated iron anchor & chain on granite plinth", gen_anchor_display),
    ("jp-j05-telescope-coin", "1x2 (16x32) C | scenic coin binocular telescope + wooden step-stool", gen_telescope_coin),
    ("jp-j05-coast-bench-view", "3x1 (48x16) A | sun-bleached pale-blue seaside promenade bench", gen_coast_bench_view),
    ("jp-j05-harbor-cat-barrel", "2x2 (32x32) C | plump calico & tabby harbor cats on crate & net", gen_harbor_cat_barrel),
]


def draw_checkerboard(img: Image.Image, x0: int, y0: int, w: int, h: int, cell: int = 8) -> None:
    dr = ImageDraw.Draw(img)
    c_a = (38, 43, 54, 255)
    c_b = (48, 54, 68, 255)
    for yy in range(0, h, cell):
        for xx in range(0, w, cell):
            col = c_a if ((xx // cell) + (yy // cell)) % 2 == 0 else c_b
            dr.rectangle([x0 + xx, y0 + yy, x0 + min(xx + cell, w) - 1, y0 + min(yy + cell, h) - 1], fill=col)
    dr.rectangle([x0 - 1, y0 - 1, x0 + w, y0 + h], outline=(78, 86, 104, 255))


def build_preview(rendered: list[tuple[str, str, Image.Image]]) -> None:
    cols = 2
    rows = 5
    card_w = 470
    card_h = 270
    pad = 12
    header_h = 34
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 27, 34, 255))
    dr = ImageDraw.Draw(sheet)
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = font_title

    dr.text(
        (pad, 10),
        "J05_B06 - Coastal Fishing, Breakwater Angler Props & Seaside Eatery 10-Pack | 4x QA + 1x Thumb | fable-city.json",
        fill=(232, 236, 244, 255),
        font=font_title,
    )

    for idx, (name, desc, sp) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        cx = pad + c * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)
        dr.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(30, 34, 43, 255), outline=(66, 72, 88, 255))

        dr.text((cx + 10, cy + 8), f"{idx + 1}. {name}", fill=(246, 204, 124, 255), font=font_title)
        dr.text((cx + 10, cy + 25), desc, fill=(176, 186, 202, 255), font=font_sub)

        # 1x corner thumbnail box
        tw, th = max(sp.width + 12, 44), max(sp.height + 12, 44)
        tx = cx + card_w - tw - 10
        ty = cy + 8
        draw_checkerboard(sheet, tx, ty, tw, th, cell=4)
        sheet.alpha_composite(sp, (tx + (tw - sp.width) // 2, ty + (th - sp.height) // 2))
        dr.text((tx, ty + th + 3), "1x", fill=(140, 150, 168, 255), font=font_sub)

        # 4x nearest-neighbor center preview
        sp4 = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)
        bw, bh = sp4.width + 24, sp4.height + 24
        bx = cx + (card_w - bw) // 2
        by = cy + 54 + (card_h - 64 - bh) // 2
        draw_checkerboard(sheet, bx, by, bw, bh, cell=8)
        sheet.alpha_composite(sp4, (bx + 12, by + 12))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    rendered: list[tuple[str, str, Image.Image]] = []
    for name, desc, fn in SPECS:
        cv = fn()
        out = save_piece(cv, name)
        rendered.append((name, desc, cv.img))
        print(f"Wrote {out.name} ({cv.w}x{cv.h})")
    build_preview(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
