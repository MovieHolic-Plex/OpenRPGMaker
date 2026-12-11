#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b09.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b09
Title: 항구 부두·어촌 방파제·폐선박 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult foggy coastal port RPG top-down
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w03-prt-boat — 80x48px (5x3, Class A)
# 방파제에 정박된 낡은 한국 소형 어선 — Weathered white-and-blue coastal fishing boat
# with wheelhouse and coiled deck nets.
# ---------------------------------------------------------------------------
def make_prt_boat() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"]
    kur = R["kuro"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    stl = R["steel"]
    brk = R["brick"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    flw = R["floorwood"]
    yel = R["yellow"]
    strw = R["straw"]

    # Grounded dark harbor contact shadow / waterline shadow under hull (y=39..46)
    c.ellipse(42.0, 42.5, 35.5, 4.2, ink[0])
    c.ellipse(43.0, 42.5, 31.0, 3.0, gls[0])

    # Precompute hull top gunwale (far/back rail), front gunwale (near rail), and keel bottom per x=3..76
    def hull_bounds(x: int) -> tuple[int, int, int]:
        # Bow tapers cleanly on left x=3..24, midships x=25..66, transom stern x=67..76
        if x < 24:
            t = (24 - x) / 21.0  # 1.0 at x=3 -> 0.0 at x=24
            far_y = int(round(17 + 3.0 * (t ** 1.4))) - int(round(4.0 * t))  # rises slightly toward raised bow!
            near_y = int(round(29 - 9.0 * (t ** 1.35)))
            bot_y = int(round(42 - 11.0 * (t ** 1.45)))
        elif x <= 68:
            far_y = 17
            near_y = 29
            bot_y = 42
        else:
            s = (x - 68) / 8.0
            far_y = int(round(17 + 1.5 * s))
            near_y = int(round(29 - 1.5 * s))
            bot_y = int(round(42 - 2.0 * s))
        return far_y, near_y, bot_y

    # --- 1) Draw 3/4 Top Deck Plane & Far Gunwale ---
    for x in range(3, 77):
        fy, ny, by = hull_bounds(x)
        # Outer dark outline on far side
        c.px(x, fy, ink[0])
        # Far white/blue gunwale cap (1-2px visible rim)
        if fy + 1 < ny:
            c.px(x, fy + 1, blu[4] if x < 18 else wht[5])
        if fy + 2 < ny:
            c.px(x, fy + 2, cwh[2])
        # Recessed work deck planks (fy+3 .. ny-1)
        for y in range(fy + 3, ny):
            if (y - fy) % 3 == 0:
                col = flw[2] if (x + y) % 7 != 0 else flw[1]
            else:
                col = flw[3] if x < 55 else flw[2]
            # Wet deck sheen & salt grime
            if (x * 5 + y * 3) % 19 == 0:
                col = cwh[1]
            c.px(x, y, col)

    # Bow raised forecastle deck cap (x=3..15)
    for x in range(4, 16):
        fy, ny, _ = hull_bounds(x)
        for y in range(fy + 1, ny):
            c.px(x, y, wht[5] if y <= (fy + ny) // 2 else cwh[3])
        c.px(x, fy, ink[0])
    # Bow mooring bollard post / roller (x=6..8, y=15..18)
    c.rect(6, 15, 8, 17, stl[2])
    c.px(7, 15, stl[5])

    # Fish-hold FRP hatch cover on fore-mid deck (x=28..38, y=20..27)
    c.rect(28, 20, 38, 27, nav[0])
    c.rect(29, 20, 37, 25, blu[3])
    c.hline(29, 37, 20, blu[5])
    for rx in (31, 33, 35):
        c.vline(rx, 21, 24, blu[4])
    c.hline(29, 37, 26, blu[1])

    # Coiled dark-green coastal fishing nets & bright orange floats on foredeck (x=15..27, y=19..28)
    c.ellipse(21.0, 23.5, 6.2, 3.8, fol[0])
    c.ellipse(21.0, 23.2, 5.4, 3.1, fol[2])
    for ny_i in range(20, 27):
        for nx_i in range(16, 27):
            if c.get_alpha(nx_i, ny_i) and ((nx_i + ny_i) % 2 == 0):
                if (nx_i - 21) ** 2 / 28.0 + (ny_i - 23) ** 2 / 10.0 <= 0.85:
                    c.px(nx_i, ny_i, grn[2] if ny_i < 23 else fol[1])
    # Headline rope & small orange/yellow net floats on the net pile
    c.line(17, 22, 25, 24, strw[4])
    c.rect(18, 21, 19, 22, aka[6])
    c.rect(23, 23, 24, 24, aka[5])
    c.px(21, 21, yel[4])

    # Aft deck coiled mooring rope & rust-stained engine exhaust stack (x=61..73, y=19..28)
    c.ellipse(68.0, 24.0, 4.0, 2.5, ink[0])
    c.ellipse(68.0, 23.8, 3.2, 1.9, yel[3])
    c.px(67, 23, yel[4])
    c.px(69, 24, cha[5])
    # Rusted exhaust pipe behind wheelhouse (x=61..63, y=12..22)
    c.rect(61, 12, 63, 22, ink[0])
    c.vline(62, 13, 21, cha[3])
    c.px(61, 13, stl[3])
    c.px(62, 11, kur[2])

    # --- 2) Hull Front Vertical Face (Gunwale -> Sheer Stripe -> White Hull -> Antifouling Keel) ---
    for x in range(3, 77):
        fy, ny, by = hull_bounds(x)
        # Left bow stem outline & right transom stern outline
        if x == 3 or x == 76:
            c.vline(x, fy, by, ink[0])
            continue

        # Near gunwale rail lip (3/4 top edge of front hull wall)
        c.px(x, ny, blu[4] if x < 72 else blu[3])
        c.px(x, ny + 1, nav[1])

        # Vertical hull face y = ny+2 .. by-1
        span = max(1, by - (ny + 2))
        for y in range(ny + 2, by):
            rel = (y - (ny + 2)) / span
            if rel < 0.25:
                # Blue sheer band
                col = blu[3] if x < 58 else blu[2]
                if x < 18 and y == ny + 2:
                    col = blu[4]
            elif rel < 0.72:
                # Weathered white FRP hull side
                col = wht[4] if x < 45 else cwh[3]
                if rel > 0.55:
                    col = cwh[2] if x < 55 else cwh[1]
            else:
                # Red-brown antifouling waterline band + green algae fouling
                col = brk[3] if x < 50 else brk[2]
                if y >= by - 2 and (x * 3 + y) % 4 == 0:
                    col = mos[2] if x % 2 == 0 else mos[1]
            c.px(x, y, col)

        # Bottom hull outline at waterline
        c.px(x, by, ink[0])

    # Transom stern angled 3/4 bevel on right (x=72..76)
    for x in range(72, 76):
        fy, ny, by = hull_bounds(x)
        for y in range(fy + 1, by):
            if y < ny:
                c.px(x, y, cwh[1])
            elif y < by - 3:
                c.px(x, y, cwh[2] if y > ny + 2 else blu[1])
            else:
                c.px(x, y, brk[1])
        c.px(x, fy, ink[0])
        c.px(x, by, ink[0])

    # Rust streaks from deck scupper drain holes along white hull face
    for sx in (19, 34, 51, 65):
        _, ny, by = hull_bounds(sx)
        scup_y = ny + 4
        if scup_y + 3 < by:
            c.px(sx, scup_y, ink[0])
            c.px(sx, scup_y + 1, aka[3])
            c.px(sx, scup_y + 2, cha[3])
            c.px(sx, scup_y + 3, cha[4])

    # Bow Korean registration stencil pixels (x=13..20)
    _, ny_reg, _ = hull_bounds(15)
    c.hline(13, 15, ny_reg + 4, nav[0])
    c.hline(17, 19, ny_reg + 4, nav[0])
    c.px(14, ny_reg + 5, nav[0])
    c.px(18, ny_reg + 5, nav[0])

    # Three hanging black rubber tire fenders along hull side (x=26, 45, 62)
    for tx in (26, 45, 62):
        _, ny_t, _ = hull_bounds(tx)
        c.vline(tx, ny_t, ny_t + 3, strw[3])  # hanging rope
        c.ellipse(float(tx), float(ny_t + 6), 2.8, 3.2, ink[0])
        c.ellipse_ring(float(tx), float(ny_t + 6), 2.3, 2.7, 0.9, 1.1, kur[2])
        c.px(tx - 1, ny_t + 4, kur[4])  # rubber tire highlight

    # --- 3) Wheelhouse / Cabin (조타실, x=40..59, y=6..26) ---
    # Cabin base shadow on deck
    c.rect(40, 24, 60, 26, ink[0])
    # Cabin main box (x=40..59, y=12..25)
    c.rect(40, 12, 59, 25, ink[0])
    # Forward-left wall (x=41..47, angled/stepped front windshields) & starboard side wall (x=48..58)
    for y in range(13, 25):
        for x in range(41, 48):
            c.px(x, y, wht[4] if y < 21 else blu[3])
        for x in range(48, 59):
            c.px(x, y, cwh[3] if y < 21 else blu[2])
    c.vline(47, 13, 24, cwh[5])  # cabin corner highlight edge

    # Wheelhouse dark foggy glass windows (front x=42..46, side x=49..54, y=14..18)
    c.rect(42, 14, 46, 18, gls[0])
    c.rect(42, 15, 45, 17, gls[2])
    c.px(43, 15, gls[5])  # misty reflection
    c.px(44, 16, gls[4])

    c.rect(49, 14, 53, 18, gls[0])
    c.rect(49, 15, 52, 17, gls[1])
    c.px(50, 15, gls[4])

    # Cabin side sliding door (x=55..58, y=14..24)
    c.frame(55, 14, 58, 24, stl[1])
    c.rect(56, 15, 57, 18, gls[1])
    c.rect(56, 19, 57, 23, cwh[2])
    c.px(56, 20, stl[4])  # door handle

    # Orange miniature lifebuoy mounted on cabin wall (x=50..53, y=20..23)
    c.rect(50, 20, 53, 23, aka[5])
    c.px(51, 20, wht[5])
    c.px(52, 23, wht[5])
    c.rect(51, 21, 52, 22, blu[2])

    # 3/4 Cabin Roof Plane (x=39..60, y=7..13)
    c.rect(39, 7, 60, 13, ink[0])
    c.rect(40, 8, 59, 11, wht[5])
    c.hline(40, 59, 8, wht[6])
    c.hline(40, 59, 12, blu[4])  # blue roof fascia trim
    # Salt grime & non-skid patch on roof
    c.rect(44, 9, 55, 10, cwh[3])

    # Radar scanner bar, radio whip antenna & orange beacon on cabin roof (y=1..8)
    c.vline(49, 2, 8, stl[2])
    c.vline(49, 1, 3, stl[5])  # whip tip
    c.hline(46, 52, 5, wht[6])  # open-array radar bar
    c.hline(47, 51, 6, stl[3])
    # Orange rotating marine beacon (x=43..44, y=6..7) & red port nav light (x=41, y=11)
    c.rect(43, 6, 44, 7, aka[6])
    c.px(43, 6, aka[7])
    c.px(41, 11, red[4])

    # Subtle harbor water ripple highlights along bottom shadow
    for wx in (16, 17, 36, 37, 38, 57, 58):
        c.px(wx, 44, gls[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-prt-cnt — 64x48px (4x3, Class A)
# 녹슨 항만 붉은색 화물 컨테이너 — Weathered rust-streaked crimson steel shipping
# container with heavy door bars.
# ---------------------------------------------------------------------------
def make_prt_cnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    red = R["red"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    stl = R["steel"]
    wht = R["white"]
    gls = R["glass"]
    mos = R["moss"]

    # Grounded pier contact shadow (x=2..61, y=41..46)
    c.rect(4, 43, 60, 45, ink[0])
    c.hline(6, 58, 46, kur[0])
    c.px(3, 44, ink[0])
    c.px(61, 44, ink[0])

    # Outer container bounding silhouette (x=4..59, y=5..43)
    c.rect(4, 5, 59, 43, ink[0])

    # --- 1) 3/4 Top Roof Plane (y=6..16, x=5..58) ---
    c.rect(5, 6, 58, 16, brk[2])
    c.hline(5, 58, 6, red[4])  # top-back rim catchlight
    # Transverse corrugated steel roof ribs (x=9..54)
    for rx in range(9, 55, 3):
        c.vline(rx, 7, 15, red[3])
        c.vline(rx + 1, 7, 15, brk[1])
        c.px(rx, 7, red[4])

    # Pooled rainwater & rust corrosion patches on container roof
    c.ellipse(21.0, 11.5, 5.5, 2.3, cha[2])
    c.ellipse(21.0, 11.5, 3.8, 1.5, cha[3])
    c.ellipse(42.0, 10.5, 4.8, 2.0, gls[1])
    c.hline(40, 43, 10, gls[4])  # wet overcast reflection on roof puddle

    # Four ISO steel corner castings on roof corners
    for cx0, cy0 in ((5, 6), (56, 6), (5, 14), (56, 14)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, stl[2])
        c.px(cx0, cy0, stl[4])
        c.px(cx0 + 1, cy0 + 1, ink[0])  # twist-lock hole

    # Horizontal header structural beam between roof and front wall (y=17..18)
    c.hline(5, 58, 17, red[4])
    c.hline(5, 58, 18, red[0])

    # --- 2) Left Corrugated Crimson Steel Side Bay (x=5..37, y=19..41) ---
    for x in range(5, 38):
        phase = (x - 5) % 4
        if phase == 0:
            col = red[3]   # lit rib face
        elif phase == 1:
            col = red[2]   # flat crest
        elif phase == 2:
            col = brk[2]   # bevel shadow
        else:
            col = red[0]   # deep groove
        c.vline(x, 19, 40, col)
        if phase == 0:
            c.px(x, 19, red[4])

    # White shipping line stencil markings & ISO numbers on left corrugated bay
    for sx in (9, 10, 12, 13, 15, 17, 18):
        c.px(sx, 22, wht[4])
        c.px(sx, 23, wht[3])
    c.hline(9, 19, 25, wht[3])
    # Yellow/black hazard diamond placard (x=25..28, y=22..25)
    c.rect(25, 22, 28, 25, cha[6])
    c.px(26, 23, kur[0])
    c.px(27, 24, kur[0])

    # Heavy rust streaks & peeled paint patches down corrugated ribs
    for rx, ry0, rlen in ((11, 19, 8), (19, 28, 12), (29, 19, 10), (33, 25, 15)):
        for dy in range(rlen):
            c.px(rx, ry0 + dy, cha[2] if dy < 3 else (cha[3] if dy < 7 else aka[3]))
            if dy % 3 == 1 and rx + 1 <= 37:
                c.px(rx + 1, ry0 + dy, cha[2])

    # --- 3) Right Double Cargo Door Bay with Heavy Locking Bars (x=38..58, y=19..41) ---
    # Thick vertical steel dividing pillar (x=38..39)
    c.vline(38, 18, 42, stl[2])
    c.vline(39, 18, 42, ink[0])

    # Left & Right cargo door leaves (x=40..48 and x=49..57) wrapped in black rubber gaskets
    c.rect(40, 19, 57, 41, kur[0])  # rubber weather seal perimeter
    c.rect(41, 20, 48, 40, red[2])  # left door leaf
    c.rect(50, 20, 56, 40, brk[2])  # right door leaf
    c.vline(49, 19, 41, ink[0])     # center rubber door seam

    # Horizontal pressed ribs on door leaves
    for dy in (23, 29, 35):
        c.hline(41, 48, dy, red[3])
        c.hline(41, 48, dy + 1, red[0])
        c.hline(50, 56, dy, brk[3])
        c.hline(50, 56, dy + 1, red[0])

    # Stenciled weight/capacity lines on right door leaf
    c.hline(51, 55, 22, wht[3])
    c.hline(51, 54, 24, wht[2])

    # Four Heavy Galvanized Steel Vertical Locking Bars + Cam Keepers & Handles!
    for bx in (43, 46, 51, 54):
        c.vline(bx, 19, 41, stl[4])
        c.px(bx, 19, stl[2])  # top cam lock keeper
        c.px(bx, 41, stl[2])  # bottom cam lock keeper
        for ky in (24, 34):
            c.px(bx, ky, stl[5])  # guide bracket clamp
        # Hinged locking lever handles at y=32
        c.hline(bx, min(56, bx + 1), 32, stl[5])
        c.px(bx, 33, kur[1])

    # Door hinges along outer posts (x=40 and x=57)
    for hy in (22, 30, 38):
        c.px(40, hy, stl[3])
        c.px(57, hy, stl[3])

    # --- 4) Bottom Steel Sill Beam, Forklift Pockets & Salt-Algae Grime (y=41..42) ---
    c.hline(5, 58, 41, brk[1])
    c.hline(5, 58, 42, red[0])
    # Bottom corner castings
    c.rect(5, 40, 7, 42, stl[1])
    c.rect(56, 40, 58, 42, stl[1])
    # Two dark recessed forklift pockets in bottom sill (x=15..19 and x=26..30)
    c.rect(15, 41, 19, 42, ink[0])
    c.hline(15, 19, 40, stl[2])
    c.rect(26, 41, 30, 42, ink[0])
    c.hline(26, 30, 40, stl[2])

    # Damp green harbor moss along lower corners
    for mx in (6, 7, 8, 36, 37, 55, 56):
        c.px(mx, 40, mos[1] if mx % 2 == 0 else mos[2])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-prt-lamp — 32x64px (2x4, Class A)
# 안개 속 부두 높은 방파제 등대 기둥 — Red-and-white painted harbor pier navigation
# light mast glowing dimly in mist.
# ---------------------------------------------------------------------------
def make_prt_lamp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    red = R["red"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    pnk = R["pink"]
    mos = R["moss"]

    # --- 1) Grounded Shadow & Sea-Weathered Concrete Breakwater Pedestal (y=49..62) ---
    c.ellipse(15.5, 59.5, 12.0, 3.2, ink[0])
    c.ellipse(15.5, 59.5, 9.5, 2.3, kur[0])

    # Octagonal concrete plinth (x=7..24, y=50..59)
    c.rect(7, 51, 24, 58, ink[0])
    c.hline(9, 22, 59, ink[0])
    # 3/4 top surface of concrete plinth (y=49..52)
    c.ellipse(15.5, 50.5, 8.5, 2.3, ink[0])
    c.ellipse(15.5, 50.5, 7.5, 1.6, con[4])
    c.hline(10, 18, 50, con[5])

    # Plinth vertical faces with left highlight, front midtone, right shadow & mossy sea spray
    for y in range(52, 59):
        for x in range(8, 24):
            if x <= 11:
                col = con[4]
            elif x <= 18:
                col = con[3] if y < 56 else pav[2]
            else:
                col = con[1]
            if y >= 56 and (x * 3 + y) % 4 == 0:
                col = mos[2] if x < 16 else mos[1]
            c.px(x, y, col)

    # Bolted steel base flange (x=10..21, y=47..50)
    c.ellipse(15.5, 49.0, 5.8, 1.8, ink[0])
    c.ellipse(15.5, 48.8, 4.8, 1.3, stl[3])
    for bx in (11, 14, 17, 20):
        c.px(bx, 49, stl[5])

    # --- 2) Tapered Red-and-White Painted Cylindrical Steel Mast (y=16..48) ---
    # 4 alternating bands: Red (16..23), White (24..31), Red (32..39), White (40..48)
    for y in range(16, 49):
        half_w = 4 if y < 28 else 5
        x0 = 15 - half_w
        x1 = 16 + half_w
        is_red = ((y - 16) // 8) % 2 == 0

        c.px(x0, y, ink[0])
        c.px(x1, y, ink[0])
        for x in range(x0 + 1, x1):
            t = (x - (x0 + 1)) / max(1, (x1 - x0 - 2))
            if is_red:
                if t < 0.22:
                    col = red[3]
                elif t < 0.45:
                    col = red[4]  # cylindrical highlight
                elif t < 0.72:
                    col = red[2]
                else:
                    col = red[0]
            else:
                if t < 0.22:
                    col = cwh[3]
                elif t < 0.45:
                    col = wht[5]
                elif t < 0.72:
                    col = cwh[2]
                else:
                    col = cwh[0]
            c.px(x, y, col)

        # Band seam line & salt-rust drips
        if (y - 16) % 8 == 0 and y > 16:
            c.hline(x0 + 1, x1 - 1, y, brk[1] if is_red else cwh[1])

    # Rust streaks down white paint bands
    for rx, ry in ((14, 25), (14, 26), (18, 41), (18, 42), (18, 43), (13, 41)):
        c.px(rx, ry, cha[3] if ry % 2 == 0 else aka[3])

    # Small electrical junction door near lower mast (x=14..17, y=42..46)
    c.frame(14, 42, 17, 46, stl[1])
    c.rect(15, 43, 16, 45, stl[3])
    c.px(16, 44, cha[6])  # tiny warning sticker

    # Service ladder rungs running up left side of mast (x=9..11, y=17..47)
    c.vline(10, 17, 47, stl[2])
    for ly in range(19, 47, 4):
        c.hline(10, 12, ly, stl[4])
        c.px(10, ly + 1, ink[0])

    # --- 3) Upper Circular Gallery Platform & Red Guardrail (y=11..17) ---
    # Under-platform steel support brackets
    c.line(11, 18, 8, 15, ink[0])
    c.line(20, 18, 23, 15, ink[0])
    # 3/4 elliptical gallery deck (cx=15.5, cy=15.0, rx=8.2, ry=2.4)
    c.ellipse(15.5, 15.2, 8.4, 2.5, ink[0])
    c.ellipse(15.5, 14.8, 7.4, 1.8, stl[3])
    c.hline(10, 19, 14, stl[5])

    # Gallery guardrail posts & top ring (y=11..15, x=7..24)
    for gx in (8, 11, 15, 20, 23):
        c.vline(gx, 11, 14, red[2] if gx < 18 else red[0])
    c.hline(8, 23, 11, red[3])
    c.hline(9, 19, 11, red[4])
    c.px(7, 12, ink[0])
    c.px(24, 12, ink[0])

    # --- 4) Beacon Lantern Housing & Atmospheric Misty Halo Glow (y=1..13) ---
    # Discrete opaque pixel mist-glow halo around lantern (strictly binary alpha 255!)
    mist_pixels = [
        (6, 7, red[1]), (7, 6, red[2]), (7, 8, red[2]), (5, 7, brk[1]),
        (25, 7, red[1]), (24, 6, red[2]), (24, 8, red[2]), (26, 7, brk[1]),
        (9, 4, brk[2]), (22, 4, brk[2]), (8, 9, brk[2]), (23, 9, brk[2]),
        (9, 7, pnk[3]), (22, 7, pnk[3]), (10, 6, aka[5]), (21, 6, aka[5]),
        (10, 8, red[4]), (21, 8, red[4]),
    ]
    for mx, my, mcol in mist_pixels:
        c.px(mx, my, mcol)

    # Lantern drum base & Fresnel glass cylinder (x=11..20, y=5..13)
    c.rect(11, 5, 20, 13, ink[0])
    c.rect(12, 11, 19, 13, red[2])  # lantern base collar
    c.px(13, 12, red[4])

    # Glowing red-amber marine beacon lens (x=12..19, y=6..10)
    c.rect(12, 6, 19, 10, red[3])
    c.rect(13, 6, 18, 10, aka[5])
    c.rect(14, 7, 17, 9, aka[7])   # bright warm beacon core
    c.px(15, 7, wht[6])            # hot center filament glint
    c.px(16, 8, wht[5])
    # Vertical metal astragal bars across lantern glass
    c.vline(12, 6, 10, stl[2])
    c.vline(19, 6, 10, stl[1])

    # Conical red lantern roof cap & lightning rod (y=1..5)
    c.hline(10, 21, 5, ink[0])
    c.hline(11, 20, 4, red[3])
    c.hline(12, 15, 4, red[4])
    c.hline(13, 18, 3, red[2])
    c.px(14, 3, red[4])
    c.vline(15, 1, 2, stl[4])
    c.px(15, 1, wht[5])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-prt-net — 48x32px (3x2, Class A)
# 어망·주황색 스티로폼 부표 쌓인 부두 — Tangled dark-green fishing nets heaped
# beside bright orange round marine buoys.
# ---------------------------------------------------------------------------
def make_prt_net() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    strw = R["straw"]
    stl = R["steel"]
    nav = R["navy"]
    tel = R["teal"]

    # Grounded pier contact shadow (y=24..30, x=2..45)
    c.ellipse(18.5, 26.5, 16.0, 3.6, ink[0])
    c.ellipse(34.5, 26.8, 10.5, 3.2, ink[0])
    c.ellipse(24.0, 27.0, 18.0, 2.4, kur[0])

    # --- 1) Heaped Tangled Dark-Green Fishing Nets (x=3..31, y=7..28) ---
    # Three overlapping 3/4 mounds forming an organic folded net heap
    mounds = [
        (14.0, 20.5, 11.0, 7.0),
        (22.5, 21.5, 9.0, 6.0),
        (17.5, 14.5, 8.5, 6.2),
    ]
    for cx, cy, rx, ry in mounds:
        c.ellipse(cx, cy, rx + 1.0, ry + 1.0, ink[0])
    for cx, cy, rx, ry in mounds:
        c.ellipse(cx, cy, rx, ry, fol[1])

    # Sculpt 3/4 diamond mesh folds, top-left canopy highlights & deep fold crevices
    for y in range(7, 28):
        for x in range(3, 32):
            if c.get_alpha(x, y) == 0:
                continue
            # Keep 1px outer silhouette dark ink[0]/fol[0]
            if (
                c.get_alpha(x - 1, y) == 0
                or c.get_alpha(x + 1, y) == 0
                or c.get_alpha(x, y - 1) == 0
                or c.get_alpha(x, y + 1) == 0
            ):
                c.px(x, y, ink[0] if y >= 22 else fol[0])
                continue

            # Height shading (top plane brighter, lower front vertical folds darker)
            mesh = (x + y) % 2 == 0
            fold = ((x * 2 + y * 3) % 7 == 0)
            if fold:
                col = fol[0]
            elif y < 14:
                col = grn[3] if (mesh and x < 21) else (fol[3] if mesh else fol[2])
            elif y < 21:
                col = fol[3] if (mesh and x < 17) else (fol[2] if mesh else fol[1])
            else:
                col = fol[1] if mesh else fol[0]
            if (x * 5 + y * 7) % 23 == 0 and y < 19:
                col = mid[4]  # damp sea-salt highlight on nylon mesh
            c.px(x, y, col)

    # Braided headline rope snaking over the net pile with small oval yellow/white cork floats
    rope_pts = [(6, 22), (9, 19), (12, 16), (16, 13), (20, 14), (24, 17), (27, 21)]
    for i in range(len(rope_pts) - 1):
        x0, y0 = rope_pts[i]
        x1, y1 = rope_pts[i + 1]
        c.line(x0, y0, x1, y1, strw[3])
    # Small oval net floats threaded along headline rope
    for fx, fy, fcol in ((9, 19, yel[4]), (14, 14, wht[5]), (19, 13, yel[4]), (24, 17, wht[4])):
        c.rect(fx, fy, fx + 1, fy + 1, fcol)
        c.px(fx, fy, wht[6] if fcol == wht[5] else yel[5])

    # Lead sinker weights along lower skirt of net (y=25..27)
    for lx in (8, 12, 16, 20, 24):
        c.rect(lx, 25, lx + 1, 26, stl[3])
        c.px(lx, 25, stl[5])

    # Trailing wet net fringe & kelp bit on left pier floor
    c.hline(4, 7, 26, fol[0])
    c.px(5, 25, mos[2])

    # --- 2) Weathered White Cylindrical Styrofoam Buoy behind Orange Buoys (x=27..36, y=8..19) ---
    c.ellipse(31.5, 13.5, 4.8, 5.2, ink[0])
    c.ellipse(31.5, 13.5, 3.8, 4.2, cwh[3])
    c.ellipse(30.5, 12.2, 2.2, 2.4, wht[5])
    c.px(30, 11, wht[6])
    # Crossed dark-blue nylon binding ropes on styrofoam float
    c.vline(31, 9, 17, nav[2])
    c.hline(28, 35, 13, nav[2])
    c.px(31, 13, tel[3])

    # --- 3) Two Bright Orange Spherical Marine Buoys (Front-Right Cluster, x=26..45, y=12..28) ---
    # Back-right large orange buoy (cx=38.5, cy=18.5, r=6.0)
    def draw_orange_buoy(cx: float, cy: float, r: float, lug_dir: int = 0) -> None:
        c.ellipse(cx, cy, r + 1.0, r + 0.8, ink[0])
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                dx = (x - cx) / r
                dy = (y - cy) / (r * 0.96)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Top-left spherical lighting
                    ld = (dx + 0.42) ** 2 + (dy + 0.42) ** 2
                    if ld < 0.14:
                        col = aka[7]
                    elif ld < 0.45:
                        col = aka[6]
                    elif ld < 1.05:
                        col = aka[5]
                    elif ld < 1.75:
                        col = aka[4]
                    else:
                        col = aka[2]
                    # Mold seam equator line & salt crust speckles
                    if abs(dy - 0.12) < 0.13:
                        col = org[2] if dx > 0 else aka[4]
                    if (x * 7 + y * 11) % 29 == 0 and dy > 0.2:
                        col = cwh[4]  # dried sea salt spot
                    c.px(x, y, col)
        # Molded dark-blue/black vinyl rope-eye lug at top of buoy
        lx = int(round(cx)) + lug_dir
        ly = int(round(cy - r))
        c.rect(lx - 1, ly - 1, lx + 1, ly + 1, ink[0])
        c.px(lx, ly, stl[4])

    draw_orange_buoy(38.5, 18.5, 5.6, lug_dir=0)
    draw_orange_buoy(31.0, 21.5, 5.2, lug_dir=-1)

    # Coiled polypropylene teal/yellow mooring rope tying buoys to the net heap
    c.line(25, 22, 30, 16, tel[3])
    c.line(31, 16, 38, 13, tel[4])
    c.line(35, 25, 42, 26, cha[6])
    c.px(43, 26, cha[5])
    c.px(36, 26, ink[0])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-prt-boll — 32x32px (2x2, Class A)
# 두꺼운 밧줄 감긴 대형 주철 계선주 — Heavy rusted iron dockside bollard wrapped
# with thick frayed mooring hawser.
# ---------------------------------------------------------------------------
def make_prt_boll() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    strw = R["straw"]
    con = R["concrete"]
    mos = R["moss"]

    # Grounded elliptical pier shadow (y=24..30)
    c.ellipse(15.5, 26.5, 13.0, 3.6, ink[0])
    c.ellipse(15.5, 26.5, 10.5, 2.5, kur[0])

    # --- 1) Heavy Bolted Cast-Iron Base Flange Plate (x=5..26, y=20..27) ---
    c.rect(5, 21, 26, 26, ink[0])
    c.hline(7, 24, 27, ink[0])
    c.hline(7, 24, 20, ink[0])
    # 3/4 Top plane of base plate (y=21..24)
    for y in range(21, 25):
        for x in range(6, 26):
            col = stl[2] if x < 16 else kur[2]
            if y == 21 and x < 21:
                col = stl[3]
            if (x * 3 + y) % 9 == 0:
                col = cha[2]  # pitted rust on base flange
            c.px(x, y, col)
    # Front thickness bevel of iron base plate (y=25..26)
    c.hline(6, 25, 25, kur[1])
    c.hline(8, 23, 26, kur[0])
    c.px(9, 25, mos[2])
    c.px(10, 25, mos[1])
    c.px(22, 25, cha[2])

    # Four heavy hex anchor bolts at plate corners
    for bx, by in ((7, 22), (24, 22), (7, 24), (24, 24)):
        c.px(bx, by, stl[5])
        c.px(bx, by + 1, ink[0])

    # --- 2) Heavy Cast-Iron Horn Bollard Trunk & T-Head (x=7..24, y=5..23) ---
    # Cylindrical trunk (x=10..21, y=10..23)
    for y in range(10, 24):
        c.px(10, y, ink[0])
        c.px(21, y, ink[0])
        for x in range(11, 21):
            if x <= 12:
                col = stl[2]
            elif x <= 14:
                col = stl[4]  # cool overcast highlight on wet iron
            elif x <= 17:
                col = kur[2]
            elif x <= 19:
                col = kur[1]
            else:
                col = stl[1]  # subtle rim bounce
            if (x * 5 + y * 3) % 11 == 0:
                col = cha[2] if x > 15 else cha[3]  # rust pitting
            c.px(x, y, col)
    # Base fillet curve at y=23
    c.hline(11, 20, 23, kur[1])
    c.hline(12, 16, 23, cha[2])

    # Projecting side mooring horns (left x=6..10, right x=21..25, y=8..12)
    c.rect(6, 8, 10, 12, ink[0])
    c.rect(7, 9, 10, 11, cha[5])   # chipped safety-yellow paint on horn
    c.px(7, 9, cha[7])
    c.px(8, 11, cha[2])

    c.rect(21, 8, 25, 12, ink[0])
    c.rect(21, 9, 24, 11, cha[4])
    c.px(22, 9, cha[6])
    c.px(23, 11, kur[1])

    # Mushroom 3/4 Top Head of Bollard — weathered yellow safety paint peeling over dark iron (y=5..10)
    c.ellipse(15.5, 7.5, 6.6, 2.9, ink[0])
    c.ellipse(15.5, 7.5, 5.6, 2.1, cha[5])
    c.ellipse(14.5, 7.0, 3.6, 1.3, cha[7])
    # Chipped paint revealing rusted cast iron on top dome
    c.px(17, 7, kur[2])
    c.px(18, 7, cha[2])
    c.px(16, 8, cha[3])
    c.hline(11, 20, 10, ink[0])  # under-lip shadow of mushroom head

    # --- 3) Thick Braided Mooring Hawser Wrapped Around Trunk + Trailing Ends ---
    # Three thick diagonal rope coils wrapped tightly around x=9..22, y=12..21
    for coil_idx, y_base in enumerate((12, 15, 18)):
        for x in range(9, 23):
            ry = y_base + ((x - 9) // 5)
            # Outline edges of rope coil
            if x in (9, 22):
                c.vline(x, ry, ry + 2, ink[0])
                continue
            # Braided strand texture (diagonal twist every 2-3px)
            strand = (x + coil_idx * 2) % 3
            if strand == 0:
                top_c, bot_c = yel[4], yel[2]
            elif strand == 1:
                top_c, bot_c = cha[7], cha[5]
            else:
                top_c, bot_c = strw[4], cha[4]
            if x >= 18:
                top_c, bot_c = yel[2], cha[3]  # right side shadow
            c.px(x, ry, top_c)
            c.px(x, ry + 1, bot_c)
            if coil_idx == 2:
                c.px(x, ry + 2, ink[0])

    # Taut hawser line pulling off toward right dock edge (x=21..30, y=16..22)
    for dx in range(9):
        rx = 21 + dx
        ry = 17 + (dx // 2)
        c.px(rx, ry - 1, ink[0])
        c.px(rx, ry, cha[6] if dx % 2 == 0 else yel[3])
        c.px(rx, ry + 1, cha[4])
        c.px(rx, ry + 2, ink[0])

    # Frayed slack rope tail coiled on ground at bottom-left (x=2..11, y=23..28)
    tail_pts = [(10, 22), (8, 24), (6, 25), (4, 26), (3, 27)]
    for tx, ty in tail_pts:
        c.rect(tx, ty, tx + 2, ty + 1, ink[0])
        c.px(tx + 1, ty, yel[4] if tx % 2 == 0 else cha[6])
    # Frayed hemp fibers at rope tip (x=2..4, y=26..28)
    c.px(2, 26, strw[4])
    c.px(2, 28, yel[3])
    c.px(4, 28, cha[5])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-prt-box — 48x32px (3x2, Class A)
# 얼음 녹은 파란 수산물 플라스틱 상자 더미 — Stacked weathered blue-and-yellow
# fish auction crates streaked with saltwater.
# ---------------------------------------------------------------------------
def make_prt_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    stl = R["steel"]
    tel = R["teal"]

    # --- 1) Melting Ice Saltwater Puddle & Contact Shadow (y=23..30, x=2..45) ---
    c.ellipse(16.0, 27.0, 14.5, 3.2, gls[0])
    c.ellipse(33.0, 27.2, 12.5, 3.0, ink[0])
    c.ellipse(22.0, 28.0, 18.0, 2.2, gls[1])
    # Wet meltwater sheen highlights on pier floor
    c.hline(7, 11, 29, gls[4])
    c.hline(23, 26, 29, gls[5])
    c.px(41, 28, gls[3])

    def draw_crate_body(
        x0: int, y0: int, w: int, h_top: int, h_front: int, is_blue: bool, filled_ice: bool, empty_open: bool
    ) -> None:
        x1 = x0 + w - 1
        ym = y0 + h_top
        y1 = ym + h_front - 1

        if is_blue:
            c_rim, c_lit, c_mid, c_shd, c_cav = blu[4], blu[3], blu[2], blu[0], nav[0]
        else:
            c_rim, c_lit, c_mid, c_shd, c_cav = cha[7], cha[6], cha[5], cha[3], cha[1]

        # Outer dark frame
        c.rect(x0, y0, x1, y1, ink[0])

        # 3/4 Top Rim & Hollow Interior Cavity (y0+1 .. ym)
        c.rect(x0 + 1, y0 + 1, x1 - 1, ym, c_rim)
        c.rect(x0 + 2, y0 + 2, x1 - 2, ym - 1, c_cav)
        # Inner back wall visible in 3/4 view if empty_open
        if empty_open:
            c.rect(x0 + 2, y0 + 2, x1 - 2, y0 + 4, c_shd)
            for gx in range(x0 + 4, x1 - 2, 3):
                c.vline(gx, y0 + 2, ym - 1, c_mid if gx % 2 == 0 else ink[0])
            # Remnant slushy ice chunks in corner of empty crate
            c.rect(x0 + 3, ym - 3, x0 + 6, ym - 1, cwh[4])
            c.px(x0 + 4, ym - 2, wht[6])
            c.px(x0 + 7, ym - 2, gls[5])

        if filled_ice:
            # Crushed melting ice mound + silver-blue mackerel fish peeking out!
            for iy in range(y0 + 2, ym):
                for ix in range(x0 + 2, x1 - 1):
                    v = (ix * 3 + iy * 5) % 5
                    col = wht[6] if v == 0 else (wht[5] if v in (1, 2) else (gls[5] if v == 3 else cwh[3]))
                    c.px(ix, iy, col)
            # Extra heaped ice pixels rising 1px over top rim
            for ix in range(x0 + 5, x1 - 5, 2):
                c.px(ix, y0 + 1, wht[6] if ix % 4 == 1 else gls[6])
            # Two silver-blue coastal fish bodies nestled in crushed ice
            c.hline(x0 + 5, x0 + 10, y0 + 4, stl[4])
            c.hline(x0 + 6, x0 + 11, y0 + 5, tel[2])
            c.px(x0 + 7, y0 + 4, wht[6])
            c.hline(x0 + 11, x0 + 16, y0 + 3, blu[3])
            c.hline(x0 + 12, x0 + 16, y0 + 4, stl[5])

        # Front vertical wall + slight right-side 3/4 bevel (ym+1 .. y1-1)
        side_x = x1 - 3
        for y in range(ym + 1, y1):
            for x in range(x0 + 1, side_x):
                c.px(x, y, c_lit if y == ym + 1 else c_mid)
            # Right side face (shaded)
            for x in range(side_x, x1):
                c.px(x, y, c_shd)
        c.vline(side_x, y0 + 1, y1 - 1, c_rim if y0 >= 0 else c_lit)
        c.vline(side_x, ym + 1, y1 - 1, c_lit)  # corner highlight

        # Exterior vertical plastic stiffener ribs on front face
        for rx in range(x0 + 3, side_x - 1, 3):
            c.vline(rx, ym + 2, y1 - 1, c_lit)
            c.vline(rx + 1, ym + 2, y1 - 1, c_shd)

        # Recessed hand-grip slot in center of front upper wall
        hx0 = x0 + (side_x - x0) // 2 - 2
        if ym + 3 < y1 - 2:
            c.rect(hx0, ym + 2, hx0 + 4, ym + 3, ink[0])
            c.hline(hx0, hx0 + 4, ym + 4, c_rim)

    # --- 2) Left Stack: Bottom Blue Crate + Top Ice-Filled Blue Fish Crate ---
    # Bottom blue crate (x=4..24, y=14..27)
    draw_crate_body(4, 14, 21, h_top=5, h_front=9, is_blue=True, filled_ice=False, empty_open=False)
    # White Korean fish-coop stencil on bottom blue crate front
    c.hline(7, 9, 23, wht[4])
    c.hline(15, 17, 23, wht[4])

    # Top blue crate slightly offset 1px right (x=5..25, y=4..18), heaped with melting ice & fish!
    draw_crate_body(5, 4, 21, h_top=7, h_front=8, is_blue=True, filled_ice=True, empty_open=False)
    # White stencil + saltwater melt streaks dripping down both crates
    c.hline(8, 10, 14, wht[5])
    for dx, dy0, dlen in ((11, 11, 6), (17, 11, 14), (8, 19, 7)):
        for k in range(dlen):
            c.px(dx, dy0 + k, gls[5] if k % 2 == 0 else wht[4])

    # --- 3) Right Stack: Bottom Yellow Crate + Top Draining Empty Blue Crate ---
    # Bottom weathered yellow crate (x=24..43, y=16..28)
    draw_crate_body(24, 16, 20, h_top=5, h_front=8, is_blue=False, filled_ice=False, empty_open=False)
    c.hline(27, 29, 25, R["red"][2])

    # Top empty/draining blue crate offset 1px left (x=23..42, y=8..20)
    draw_crate_body(23, 8, 20, h_top=6, h_front=7, is_blue=True, filled_ice=False, empty_open=True)
    # Salt crust & water droplets on right stack
    c.px(29, 16, gls[5])
    c.px(30, 17, wht[4])
    c.px(35, 23, cwh[4])
    c.px(36, 24, gls[4])

    # Scattered melting ice cubes on wet concrete in front of crates (y=27..29)
    for ix, iy in ((12, 28), (14, 28), (21, 27), (22, 28)):
        c.px(ix, iy, wht[5])
        c.px(ix + 1, iy, gls[5])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-prt-ring — 32x48px (2x3, Class A)
# 방파제 비상 구명환·구명조끼 보관함 — Yellow seaside life-preserver cabinet
# holding an orange lifebuoy ring and rope.
# ---------------------------------------------------------------------------
def make_prt_ring() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    nav = R["navy"]
    con = R["concrete"]
    mos = R["moss"]

    # --- 1) Grounded Shadow, Concrete Anchor Pads & Galvanized Legs (y=36..46) ---
    c.ellipse(15.5, 43.5, 11.5, 2.8, ink[0])
    c.ellipse(15.5, 43.5, 8.8, 1.9, kur[0])

    for lx in (8, 21):
        # Concrete anchor pad
        c.rect(lx - 2, 41, lx + 3, 44, ink[0])
        c.rect(lx - 1, 41, lx + 2, 43, con[3])
        c.px(lx - 1, 41, con[5])
        c.px(lx + 2, 43, mos[1])
        # Steel leg post (y=35..41)
        c.rect(lx - 1, 35, lx + 2, 41, ink[0])
        c.vline(lx, 36, 40, stl[4])
        c.vline(lx + 1, 36, 40, stl[2])
        c.px(lx + 1, 39, cha[3])  # salt rust at leg weld

    # Horizontal steel cross-brace between legs
    c.hline(10, 20, 38, ink[0])
    c.hline(10, 20, 39, stl[2])

    # --- 2) Yellow Seaside Life-Preserver Cabinet Box (x=5..26, y=6..36) ---
    # Main cabinet silhouette (with 3px right-side 3/4 depth wall x=23..25)
    c.rect(5, 11, 26, 36, ink[0])

    # Front cabinet face (x=6..22, y=12..35) in weathered safety yellow
    for y in range(12, 36):
        for x in range(6, 23):
            col = cha[7] if (x < 12 and y < 22) else (cha[6] if y < 30 else cha[5])
            if (x * 5 + y * 3) % 19 == 0:
                col = yel[3]
            c.px(x, y, col)

    # Shaded right 3/4 side wall of cabinet (x=23..25, y=12..35)
    for y in range(12, 36):
        c.px(23, y, cha[7])  # front-right corner highlight bevel
        c.px(24, y, cha[4])
        c.px(25, y, cha[3])

    # 3/4 Overhanging Pitched Red-and-Yellow Rain Hood Roof (x=4..27, y=5..12)
    c.rect(4, 7, 27, 12, ink[0])
    c.hline(5, 26, 6, ink[0])
    # Sloped top roof plane (y=7..10)
    c.hline(6, 25, 7, red[4])
    c.hline(5, 25, 8, red[3])
    c.hline(5, 25, 9, red[2])
    c.hline(5, 23, 10, aka[5])  # front fascia lip highlight
    c.hline(24, 26, 10, red[1])
    c.hline(5, 26, 11, red[0])  # under-eave shadow
    # Salt bird-droppings / sea-spray grime on roof
    c.px(11, 8, cwh[4])
    c.px(12, 8, wht[5])

    # Red safety header banner across top of yellow door (x=7..21, y=13..16)
    c.rect(7, 13, 21, 16, red[2])
    # White safety cross + Korean rescue text pixels
    c.hline(8, 10, 14, wht[6])
    c.vline(9, 13, 15, wht[6])
    c.hline(12, 15, 14, wht[5])
    c.hline(17, 20, 14, wht[5])

    # --- 3) Cabinet Viewing Window Showing Orange Lifebuoy Ring & Rescue Gear (x=7..21, y=18..33) ---
    c.frame(7, 18, 21, 33, stl[1])
    c.rect(8, 19, 20, 32, nav[0])  # deep dark interior shadow
    c.hline(8, 20, 19, ink[0])

    # Bright orange-and-white lifebuoy ring hung inside cabinet (cx=14.0, cy=25.5)
    c.ellipse_ring(14.0, 25.5, 5.4, 5.4, 2.2, 2.2, aka[5])
    # Spherical shading on lifebuoy ring
    for ry in range(20, 32):
        for rx in range(9, 20):
            dx = rx - 14.0
            dy = ry - 25.5
            r2 = dx * dx + dy * dy
            if 5.2 <= r2 <= 29.5:
                # 4 white SOLAS reflective tape bands at top/bottom/left/right
                if abs(dx) <= 1.1 or abs(dy) <= 1.1:
                    c.px(rx, ry, wht[6] if (dx + dy) < 0 else cwh[3])
                else:
                    c.px(rx, ry, aka[6] if (dx + dy) < -1.0 else (aka[5] if dy < 2 else aka[3]))

    # Folded orange life-jacket / yellow rescue rope visible at bottom of window (y=30..32)
    c.hline(9, 12, 31, cha[6])
    c.hline(16, 19, 31, aka[4])

    # Foggy cracked glass specular diagonal reflections over window
    c.line(9, 21, 12, 24, gls[5])
    c.line(10, 21, 12, 23, wht[5])
    c.line(17, 28, 19, 30, gls[4])

    # Door handle latch (x=21..22, y=25..26) & rusted left hinges (x=6, y=19, 31)
    c.rect(21, 25, 22, 26, stl[4])
    for hy in (19, 31):
        c.px(6, hy, stl[2])
        c.px(6, hy + 1, cha[3])  # rust drip from hinge
        c.px(6, hy + 2, cha[4])

    # Coiled white/yellow rescue throw-rope hanging on external right side hook (x=25..29, y=19..29)
    c.px(26, 19, stl[3])
    c.ellipse(27.0, 24.0, 2.2, 4.2, ink[0])
    for ry in range(21, 28):
        c.px(27, ry, wht[5] if ry % 2 == 0 else cha[6])
        c.px(28, ry, cwh[2] if ry % 2 == 0 else cha[4])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-prt-winch — 32x32px (2x2, Class A)
# 녹슨 선박 인양 전동 윈치·쇠사슬 — Corroded dockside marine cable winch wound
# with heavy iron anchor chain.
# ---------------------------------------------------------------------------
def make_prt_winch() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    tel = R["teal"]
    til = R["tile"]
    con = R["concrete"]

    # --- 1) Grounded Grease-Stained Contact Shadow & Steel Skid Frame (y=21..30) ---
    c.ellipse(15.5, 26.8, 13.5, 3.4, ink[0])
    c.ellipse(15.5, 26.8, 11.0, 2.3, kur[0])

    # Heavy bolted steel I-beam skid base (x=3..28, y=21..26)
    c.rect(3, 21, 28, 26, ink[0])
    c.hline(4, 27, 22, stl[3])  # 3/4 top flange of skid base
    c.hline(4, 27, 23, stl[1])
    c.hline(4, 27, 24, kur[1])
    c.hline(4, 27, 25, cha[2])  # heavy rust along lower flange
    for bx in (5, 11, 21, 26):
        c.px(bx, 22, stl[5])    # anchor bolts

    # --- 2) Left Corroded Teal-Blue Electric Motor & Gearbox (x=3..11, y=9..22) ---
    c.rect(3, 9, 11, 22, ink[0])
    # 3/4 motor top curve (y=10..12)
    c.hline(4, 10, 10, tel[3])
    c.hline(4, 10, 11, tel[2])
    # Ribbed cylindrical motor body with cooling fins (y=12..20)
    for y in range(12, 21):
        col = tel[2] if y % 2 == 0 else tel[0]
        c.hline(4, 9, y, col)
        c.px(5, y, tel[3] if y % 2 == 0 else tel[1])
    # Rust patches on corroded motor casing
    c.rect(7, 13, 9, 15, cha[3])
    c.px(8, 16, aka[3])
    # Electrical terminal box on top-front of motor with tiny yellow high-voltage decal
    c.rect(5, 13, 8, 17, ink[0])
    c.rect(6, 14, 7, 16, til[3])
    c.px(6, 15, cha[7])

    # --- 3) Center Winch A-Frame Cheek Plates & Heavy Chain-Wound Drum (x=10..23, y=6..22) ---
    # Left & Right vertical steel cheek plates (x=10..12 and x=21..23)
    for px0 in (10, 21):
        c.rect(px0, 6, px0 + 2, 22, ink[0])
        c.vline(px0 + 1, 7, 21, stl[3])
        c.px(px0 + 1, 7, stl[5])
        c.px(px0 + 1, 14, stl[5])  # main drum axle bearing cap
        c.px(px0 + 1, 18, cha[3])

    # Top tie-rod bar spanning above the drum (x=12..21, y=7)
    c.hline(12, 21, 7, stl[4])
    c.hline(12, 21, 8, ink[0])

    # Cylindrical drum tightly wound with heavy rusted iron anchor chain (x=13..20, y=9..20)
    c.rect(13, 9, 20, 20, ink[0])
    for x in range(13, 21):
        # Each column is a vertical wrap of chain links
        is_even_col = (x % 2 == 0)
        for y in range(10, 20):
            # Cylindrical top-to-bottom lighting across drum + alternating oval link texture
            link_hit = ((y + (0 if is_even_col else 1)) % 3 != 0)
            if not link_hit:
                col = ink[0]
            elif y <= 11:
                col = stl[4] if is_even_col else cha[4]
            elif y <= 14:
                col = stl[5] if is_even_col else stl[3]
            elif y <= 17:
                col = cha[3] if is_even_col else stl[2]
            else:
                col = kur[1] if is_even_col else cha[2]
            c.px(x, y, col)

    # --- 4) Right Brake/Clutch Handwheel & Trailing Heavy Anchor Chain on Pier ---
    # Gearbox shaft & rusted crimson manual brake handwheel on right (x=23..28, y=9..19)
    c.rect(23, 12, 25, 16, stl[2])
    c.rect(25, 9, 28, 19, ink[0])
    c.vline(26, 10, 18, red[3])
    c.vline(27, 10, 18, red[1])
    c.px(26, 10, red[4])
    c.px(26, 14, stl[4])  # wheel hub nut

    # Heavy iron anchor chain paying out forward over front fairlead roller onto pier (y=20..29)
    c.rect(13, 20, 20, 22, stl[2])  # fairlead roller bar
    c.hline(14, 19, 20, stl[4])

    chain_links = [(15, 22), (16, 24), (18, 25), (20, 26), (22, 27), (24, 27)]
    for idx, (cx, cy) in enumerate(chain_links):
        c.rect(cx - 1, cy, cx + 2, cy + 2, ink[0])
        c.px(cx, cy, stl[4] if idx % 2 == 0 else cha[4])
        c.px(cx + 1, cy + 1, stl[2] if idx % 2 == 0 else cha[3])

    # Heavy U-shackle / tow hook resting at chain end (x=25..28, y=26..29)
    c.rect(25, 26, 28, 29, ink[0])
    c.px(26, 27, stl[5])
    c.px(27, 27, stl[3])
    c.px(27, 28, cha[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-prt-sign — 32x48px (2x3, Class A)
# 해무 경보·출입 통제 항만 철제 표지판 — Salt-corroded blue-and-yellow harbor
# restriction warning sign.
# ---------------------------------------------------------------------------
def make_prt_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    mos = R["moss"]

    # --- 1) Grounded Shadow, Weighted Concrete Pier Blocks & Steel Posts (y=32..46) ---
    c.ellipse(15.5, 43.5, 12.0, 2.8, ink[0])
    c.ellipse(15.5, 43.5, 9.2, 1.8, kur[0])

    # Twin weathered concrete footing blocks (x=5..11 and x=20..26, y=39..44)
    for bx0 in (5, 20):
        c.rect(bx0, 39, bx0 + 6, 44, ink[0])
        c.hline(bx0 + 1, bx0 + 5, 39, con[5])  # 3/4 block top plane
        c.hline(bx0 + 1, bx0 + 5, 40, con[4])
        c.rect(bx0 + 1, 41, bx0 + 5, 43, con[2])
        c.px(bx0 + 4, 43, mos[2])
        c.px(bx0 + 5, 43, mos[1])

    # Twin galvanized steel posts (x=7..9 and x=22..24, y=4..40)
    for px0 in (7, 22):
        c.rect(px0, 4, px0 + 2, 40, ink[0])
        c.vline(px0 + 1, 5, 39, stl[4])
        c.px(px0 + 1, 4, stl[6])  # 3/4 post cap catchlight
        c.px(px0 + 1, 35, cha[3])
        c.px(px0 + 1, 36, cha[2])

    # Lower horizontal steel crossbar & tattered red plastic barrier tape (y=34..38)
    c.hline(9, 22, 35, ink[0])
    c.hline(9, 22, 36, stl[3])
    # Torn red restriction tape fluttering from left post
    c.line(7, 34, 4, 37, red[3])
    c.line(7, 35, 5, 38, red[2])
    c.px(4, 38, ink[0])

    # --- 2) Salt-Corroded Harbor Steel Signboard (x=3..28, y=6..32) ---
    c.rect(3, 6, 28, 32, ink[0])

    # 3/4 Top Steel Flange Rim of Signboard (y=7..8)
    c.hline(4, 27, 7, stl[5])
    c.hline(4, 26, 8, blu[4])
    # Shaded right 3/4 thickness edge (x=27, y=7..31)
    c.vline(27, 8, 31, stl[1])

    # Upper Harbor-Blue Warning & Fog Advisory Panel (x=4..26, y=9..23)
    for y in range(9, 24):
        for x in range(4, 27):
            col = blu[3] if (x < 17 and y < 16) else (blu[2] if y < 20 else nav[2])
            c.px(x, y, col)
    # Inner thin white border line
    c.hline(5, 25, 9, cwh[4])

    # Top Korean Port Authority title blocks ("해무경보 / 출입통제", y=11..12)
    for tx in (6, 7, 9, 10, 13, 14, 16, 17, 19, 20, 22, 23):
        c.px(tx, 11, wht[6])
        c.px(tx, 12, cwh[4])

    # Left Yellow Warning Triangle Icon (x=6..12, y=15..21)
    c.px(9, 15, cha[7])
    c.hline(8, 10, 16, cha[7])
    c.hline(7, 11, 17, cha[7])
    c.hline(7, 11, 18, cha[6])
    c.hline(6, 12, 19, cha[6])
    c.hline(6, 12, 20, cha[5])
    c.vline(9, 17, 18, ink[0])  # exclamation mark inside triangle
    c.px(9, 20, ink[0])

    # Right Sea-Fog & High-Wave Pictogram Lines + Red Prohibition Accent (x=14..24, y=15..21)
    c.hline(15, 23, 15, gls[5])  # mist line 1
    c.hline(14, 21, 17, wht[5])  # mist line 2
    # Wave crests
    for wx in (14, 17, 20, 23):
        c.px(wx, 19, gls[6])
        c.px(wx + 1, 20, gls[4])
    c.rect(22, 16, 24, 18, red[3])
    c.px(23, 17, wht[5])

    # Divider bar (y=24)
    c.hline(4, 26, 24, ink[0])

    # Lower Yellow-and-Black Diagonal Hazard Caution Strip (x=4..26, y=25..31)
    for y in range(25, 32):
        for x in range(4, 27):
            stripe = ((x + y) // 3) % 2 == 0
            if stripe:
                col = cha[7] if x < 16 else cha[5]
            else:
                col = kur[1] if x < 16 else kur[0]
            c.px(x, y, col)

    # --- 3) Heavy Salt-Air Rust Corrosion & Peeling Paint Patches ---
    # Corroded top-right corner & bottom-right rust eat-through
    rust_pts = [
        (24, 9, cha[3]), (25, 9, cha[2]), (26, 9, aka[2]), (25, 10, cha[3]), (26, 10, cha[2]),
        (23, 29, cha[3]), (24, 29, cha[2]), (25, 28, cha[3]), (25, 30, aka[2]), (26, 30, cha[2]),
        (5, 22, cha[3]), (5, 23, cha[2]), (6, 23, aka[3]),
        (8, 9, cha[3]), (8, 10, cha[4]), (23, 9, cha[3]),
    ]
    for rx, ry, rcol in rust_pts:
        c.px(rx, ry, rcol)

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-prt-wet — 48x32px (3x2, Class C, decal)
# 따개비·해초 붙은 젖은 부두 콘크리트(바닥) — Walkable damp dark pier concrete
# strewn with wet seaweed and saltwater puddles.
# ---------------------------------------------------------------------------
def make_prt_wet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    pav = R["pavement"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    mos = R["moss"]
    mid = R["midori"]
    kin = R["kinari"]
    stn = R["stone"]
    stl = R["steel"]
    cha = R["cha"]
    cwh = R["coolwhite"]

    # Class C walkable flat ground decal: irregular organic damp concrete patch (zero elevated wall/drop shadow!)
    patches = [
        (23.5, 16.0, 20.5, 12.2),
        (13.0, 14.5, 11.0, 10.0),
        (35.0, 17.5, 10.8, 9.5),
        (25.0, 10.0, 12.0, 6.8),
        (21.0, 22.0, 13.0, 6.8),
    ]
    for cx, cy, rx, ry in patches:
        c.ellipse(cx, cy, rx, ry, asp[2])

    # Texture damp dark pier concrete slab with subtle mottled salt-dampness (strictly flat!)
    for y in range(2, 30):
        for x in range(2, 46):
            if c.get_alpha(x, y) == 0:
                continue
            on_edge = (
                c.get_alpha(x - 1, y) == 0
                or c.get_alpha(x + 1, y) == 0
                or c.get_alpha(x, y - 1) == 0
                or c.get_alpha(x, y + 1) == 0
            )
            if on_edge:
                c.px(x, y, tar[1] if (x + y) % 2 == 0 else pav[1])
                continue
            n = (x * 7 + y * 13) % 11
            if n in (0, 1):
                col = asp[1]
            elif n in (2, 3, 4):
                col = tar[1]
            elif n in (5, 6, 7):
                col = pav[1]
            else:
                col = tar[2]
            c.px(x, y, col)

    # Concrete pier expansion-joint seam & hairline crack running flat across patch
    c.hline(4, 43, 15, asp[0])
    c.hline(5, 42, 16, pav[2])
    c.line(24, 5, 22, 15, asp[0])
    c.line(22, 16, 25, 27, asp[0])

    # --- Two Glistening Flat Saltwater Puddles ---
    # Main left-center puddle (cx=15.5, cy=14.5)
    c.ellipse(15.5, 14.5, 8.8, 5.2, asp[0])   # dark wet concrete soak ring
    c.ellipse(15.5, 14.5, 7.4, 4.1, gls[0])   # deep briny water
    c.ellipse(15.0, 14.2, 5.2, 2.7, gls[1])
    c.ellipse(14.5, 13.8, 3.0, 1.5, tel[0])
    # Crisp misty sky specular glints on flat water surface
    c.hline(12, 15, 13, gls[5])
    c.px(13, 13, cwh[5])
    c.hline(16, 18, 15, gls[3])

    # Secondary right-lower puddle (cx=34.5, cy=20.0)
    c.ellipse(34.5, 20.0, 6.5, 3.8, asp[0])
    c.ellipse(34.5, 20.0, 5.2, 2.8, gls[0])
    c.ellipse(34.2, 19.8, 3.3, 1.7, gls[2])
    c.hline(32, 34, 19, gls[5])
    c.px(36, 20, gls[4])

    # Flush rusted iron pier drain ring embedded flat in concrete (x=28..32, y=8..11)
    c.rect(28, 8, 32, 11, asp[0])
    c.frame(28, 8, 32, 11, stl[2])
    c.px(29, 9, ink[0])
    c.px(31, 9, ink[0])
    c.px(30, 9, cha[3])
    c.px(28, 11, cha[2])

    # --- Strewn Wet Dark-Olive Seaweed / Kelp Strands (미역·해초) ---
    kelp_ribbons = [
        [(8, 20), (10, 19), (13, 18), (16, 19), (19, 21), (21, 22)],
        [(11, 21), (14, 20), (17, 21)],
        [(26, 13), (28, 14), (30, 16), (33, 16), (36, 15)],
        [(30, 17), (32, 18)],
    ]
    for ribbon in kelp_ribbons:
        for i in range(len(ribbon) - 1):
            x0, y0 = ribbon[i]
            x1, y1 = ribbon[i + 1]
            c.line(x0, y0, x1, y1, fol[1])
        for idx, (kx, ky) in enumerate(ribbon):
            c.px(kx, ky + 1, fol[0])
            if idx % 2 == 0:
                c.px(kx, ky, mos[2] if idx % 4 == 0 else mid[2])

    # --- Calcified Grey-White Barnacle Clusters (따개비 군락) ---
    # Tiny volcano-cone shells with dark center aperture clinging along wet seam & puddle rims
    barnacles = [
        (8, 10), (10, 9), (11, 10), (7, 15), (8, 16),
        (21, 14), (23, 13), (23, 15), (24, 16),
        (38, 16), (40, 17), (39, 18), (28, 23), (30, 24),
    ]
    for bx, by in barnacles:
        c.px(bx - 1, by, stn[3])
        c.px(bx + 1, by, stn[2])
        c.px(bx, by - 1, kin[4])
        c.px(bx, by + 1, stn[1])
        c.px(bx, by, ink[0])  # barnacle shell pore

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-prt-boat", 5, 3, "Class A", make_prt_boat),
    ("oz-w03-prt-cnt", 4, 3, "Class A", make_prt_cnt),
    ("oz-w03-prt-lamp", 2, 4, "Class A", make_prt_lamp),
    ("oz-w03-prt-net", 3, 2, "Class A", make_prt_net),
    ("oz-w03-prt-boll", 2, 2, "Class A", make_prt_boll),
    ("oz-w03-prt-box", 3, 2, "Class A", make_prt_box),
    ("oz-w03-prt-ring", 2, 3, "Class A", make_prt_ring),
    ("oz-w03-prt-winch", 2, 2, "Class A", make_prt_winch),
    ("oz-w03-prt-sign", 2, 3, "Class A", make_prt_sign),
    ("oz-w03-prt-wet", 3, 2, "Class C (decal)", make_prt_wet),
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
    cell_w, cell_h = 360, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b09 Harbor Pier & Breakwater (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
