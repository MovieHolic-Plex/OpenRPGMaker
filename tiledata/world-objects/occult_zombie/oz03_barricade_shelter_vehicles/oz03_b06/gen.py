#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b06.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b06
Title: 동네 놀이터·공원·한강 둔치 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (distinct top plane + front face, moody dusk top-left light)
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        x_min = max(0, int(math.floor(min(xs))))
        x_max = min(self.w - 1, int(math.ceil(max(xs))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            nodes: list[float] = []
            j = n - 1
            for i in range(n):
                yi, yj = pts[i][1], pts[j][1]
                xi, xj = pts[i][0], pts[j][0]
                if (yi < py <= yj) or (yj < py <= yi):
                    nodes.append(xi + (py - yi) / (yj - yi) * (xj - xi))
                j = i
            nodes.sort()
            for k in range(0, len(nodes) - 1, 2):
                xa = max(x_min, int(math.ceil(nodes[k] - 0.5)))
                xb = min(x_max, int(math.floor(nodes[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def add_outline(self, dark_col: RGBA) -> None:
        """Add 4-connected dark non-black outline around opaque pixels inside canvas."""
        orig = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x]:
                    continue
                if (
                    (x > 0 and orig[y, x - 1])
                    or (x + 1 < self.w and orig[y, x + 1])
                    or (y > 0 and orig[y - 1, x])
                    or (y + 1 < self.h and orig[y + 1, x])
                ):
                    self.buf[y, x] = dark_col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w03-prk-slid — 48x48px (3x3, Class A)
# 녹슬고 낡은 동네 놀이터 철제 미끄럼틀 — Weathered yellow-and-blue neighborhood
# playground slide stained with rain.
# ---------------------------------------------------------------------------
def make_prk_slid() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    con = R["concrete"]
    mos = R["moss"]
    gls = R["glass"]
    aka = R["aka"]

    # Grounded contact shadows under tower, mid support, and slide runout
    c.ellipse(13.0, 39.5, 10.5, 3.8, ink[0])
    c.ellipse(13.0, 39.5, 8.0, 2.5, kur[0])
    c.ellipse(29.0, 41.0, 5.5, 2.2, ink[0])
    c.ellipse(38.0, 43.5, 7.5, 2.8, ink[0])
    c.ellipse(38.0, 43.5, 5.5, 1.8, kur[0])

    # Back-left & back-right tower posts (x=8..9, x=18..19, y=13..37)
    for px0 in (8, 18):
        c.rect(px0, 13, px0 + 2, 37, ink[0])
        c.vline(px0 + 1, 14, 36, blu[2])
        c.px(px0 + 1, 24, cha[3])
        c.px(px0 + 1, 35, mos[2])

    # Rear steel access ladder on left side (x=2..7, y=15..40)
    c.line(3, 39, 7, 15, ink[0])
    c.line(4, 39, 8, 15, stl[4])
    c.line(6, 40, 10, 16, ink[0])
    c.line(7, 40, 11, 16, stl[3])
    for ry in (19, 23, 27, 31, 35, 38):
        shift = (40 - ry) // 6
        rx0 = 3 + shift
        c.hline(rx0, rx0 + 4, ry, stl[4])
        c.hline(rx0, rx0 + 4, ry + 1, ink[0])
        if ry in (27, 35):
            c.px(rx0 + 2, ry, cha[4])  # rusted rung spot

    # Mid-chute underside steel support A-brace (x=27..31, y=28..41)
    c.rect(28, 28, 30, 41, ink[0])
    c.vline(29, 29, 40, blu[2])
    c.px(29, 34, cha[3])
    c.px(29, 39, cha[4])
    c.rect(27, 40, 31, 41, con[2])  # concrete footing pad

    # Elevated Tower Platform (3/4 top deck y=12..17, x=7..21 + front apron y=18..19)
    c.rect(6, 12, 22, 19, ink[0])
    c.rect(7, 13, 21, 17, blu[3])
    c.hline(7, 21, 13, blu[4])
    # Perforated steel deck grid & rust stain on platform top
    for gx in range(8, 21, 2):
        for gy in (14, 16):
            c.px(gx, gy, nav[1])
    c.rect(12, 15, 15, 16, cha[4])
    c.px(13, 15, cha[3])
    # Platform front vertical fascia
    c.hline(7, 21, 18, blu[1])
    c.hline(8, 15, 18, blu[2])
    c.px(16, 18, cha[3])

    # Front-left & front-right blue steel tower posts (y=15..41)
    for px0 in (6, 19):
        c.rect(px0, 15, px0 + 2, 41, ink[0])
        c.vline(px0 + 1, 16, 40, blu[3])
        c.vline(px0, 16, 40, ink[0])
        c.px(px0 + 1, 17, blu[4])
        # Rust streaks & concrete base shoes
        c.px(px0 + 1, 28, cha[4])
        c.px(px0 + 1, 29, cha[3])
        c.rect(px0 - 1, 39, px0 + 2, 41, ink[0])
        c.hline(px0, px0 + 1, 40, con[3])
        c.px(px0 + 1, 39, mos[2])

    # Upper safety guardrail & arched safety crossbar on platform (y=4..14)
    # Back rail
    c.hline(8, 20, 6, ink[0])
    c.hline(8, 20, 7, blu[4])
    for bx in (10, 13, 16):
        c.vline(bx, 8, 12, cha[6])
        c.vline(bx + 1, 8, 12, ink[0])
    # Front-left guardrail
    c.hline(6, 19, 9, ink[0])
    c.hline(7, 19, 10, blu[4])
    c.hline(7, 11, 9, blu[5])
    for bx in (9, 12, 15):
        c.vline(bx, 11, 16, cha[5])
    # Arched safety pipe over slide entrance (x=18..22, y=4..12)
    c.hline(18, 21, 4, ink[0])
    c.hline(18, 21, 5, cha[7])
    c.vline(21, 5, 12, cha[5])
    c.vline(22, 5, 12, ink[0])

    # --- Inclined Yellow Slide Chute with Blue Side Rails (x=18..45, y=14..44) ---
    # Chute path function from x=18 (top entry) to x=43 (level bottom run-out)
    def chute_y(x: int) -> int:
        if x <= 21:
            return 14 + (x - 18) // 2
        if x <= 35:
            return 16 + int((x - 21) * 1.55)
        # Leveling curve run-out x=36..43
        return min(40, 38 + (x - 36) // 3)

    # Far/right blue side guardrail rim (higher in 3/4 view)
    for x in range(19, 44):
        cy = chute_y(x)
        c.px(x, cy - 3, ink[0])
        c.px(x, cy - 2, blu[4] if x < 36 else blu[5])
        c.px(x, cy - 1, blu[2])

    # Concave yellow chute bed (width ~6px vertically in screen projection)
    for x in range(18, 44):
        cy = chute_y(x)
        for dy in range(0, 5):
            y = cy + dy
            if dy == 0:
                col = cha[5]  # recessed rail shadow
            elif dy in (1, 2):
                col = cha[7] if (x + dy) % 5 != 0 else yel[4]  # lit yellow bed
            elif dy == 3:
                col = cha[6]
            else:
                col = cha[4]
            c.px(x, y, col)

    # Rainwater grime streaks & rust stains sliding lengthwise down chute
    for x in range(21, 38):
        cy = chute_y(x)
        if x % 2 == 0:
            c.px(x, cy + 2, yel[2])
        if 24 <= x <= 33:
            c.px(x, cy + 1, cha[4])
    # Standing rainwater puddle + dead leaf trapped in bottom run-out curve (x=36..42)
    for px_x in range(36, 42):
        py = chute_y(px_x) + 2
        c.px(px_x, py, gls[2])
        c.px(px_x, py + 1, gls[1])
    c.px(38, chute_y(38) + 2, gls[4])  # wet overcast glint
    c.px(40, chute_y(40) + 2, aka[3])  # fallen wet autumn leaf

    # Near/front-left blue rolled guardrail + front vertical skirt of chute
    for x in range(18, 44):
        cy = chute_y(x)
        c.px(x, cy + 4, blu[4])
        c.px(x, cy + 5, blu[2] if x % 6 != 0 else cha[3])  # rust chips along outer rail
        c.px(x, cy + 6, ink[0])

    # Rounded run-out nose lip & short front foot support (x=39..45, y=39..45)
    c.vline(44, 39, 44, ink[0])
    c.vline(43, 40, 43, blu[3])
    c.rect(39, 43, 42, 45, ink[0])
    c.hline(40, 41, 44, con[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-prk-swng — 48x48px (3x3, Class A)
# 한쪽 줄 끊어진 놀이터 2인 그네 틀 — Rusted A-frame playground swing set
# with one rubber seat hanging crookedly.
# ---------------------------------------------------------------------------
def make_prk_swng() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    blu = R["blue"]
    stl = R["steel"]
    cha = R["cha"]
    con = R["concrete"]
    mos = R["moss"]
    sol = R["soil"]

    # Grounded shadows under 4 A-frame feet & scuffed dirt pits under swing lanes
    for sx, sy in ((5.5, 42.5), (12.5, 37.5), (35.0, 37.5), (42.0, 42.5)):
        c.ellipse(sx, sy, 4.2, 1.8, ink[0])
    # Worn dirt/puddle troughs under the two swings
    c.ellipse(18.0, 41.5, 5.2, 2.2, sol[1])
    c.ellipse(18.0, 41.5, 3.5, 1.3, sol[0])
    c.ellipse(30.0, 41.5, 5.5, 2.3, sol[1])
    c.ellipse(30.0, 41.5, 3.6, 1.4, ink[0])

    # Helper for 3px thick shaded pipe line
    def draw_pipe(x0: int, y0: int, x1: int, y1: int, hi: RGBA, mid: RGBA, rust_mod: int = 7) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            c.px(x - 1, y, ink[0])
            c.px(x + 2, y, ink[0])
            is_rust = (s % rust_mod == 0)
            c.px(x, y, cha[4] if is_rust else hi)
            c.px(x + 1, y, cha[3] if is_rust else mid)

    # Rear legs of left and right A-frames (drawn first for depth)
    draw_pipe(10, 7, 13, 37, blu[2], blu[1], rust_mod=6)
    draw_pipe(37, 7, 34, 37, blu[2], blu[1], rust_mod=6)
    # Concrete footings on rear legs
    for fx in (12, 33):
        c.rect(fx, 36, fx + 3, 38, ink[0])
        c.hline(fx + 1, fx + 2, 37, con[2])

    # A-frame horizontal cross-braces (3/4 depth slant from rear leg to front leg)
    c.line(7, 25, 12, 22, ink[0])
    c.line(7, 24, 12, 21, blu[3])
    c.line(35, 21, 40, 24, blu[3])
    c.line(35, 22, 40, 25, ink[0])

    # Front legs of left and right A-frames (splayed forward to y=42)
    draw_pipe(10, 7, 5, 42, blu[4], blu[2], rust_mod=5)
    draw_pipe(37, 7, 42, 42, blu[4], blu[2], rust_mod=5)
    for fx in (4, 41):
        c.rect(fx, 41, fx + 3, 43, ink[0])
        c.hline(fx + 1, fx + 2, 42, con[4])
        c.px(fx + 2, 41, mos[2])

    # Heavy horizontal top crossbar steel beam (x=8..39, y=5..8)
    c.rect(7, 5, 40, 8, ink[0])
    c.hline(8, 39, 6, blu[4])
    c.hline(8, 22, 6, blu[5])  # top-left overcast highlight
    c.hline(8, 39, 7, blu[2])
    # Rust patches & bolted end-caps on top beam
    for rx in (11, 19, 28, 35):
        c.px(rx, 6, cha[4])
        c.px(rx + 1, 7, cha[3])
    c.rect(8, 5, 10, 8, cha[3])
    c.px(9, 6, cha[5])
    c.rect(37, 5, 39, 8, cha[3])
    c.px(38, 6, cha[5])

    # 4 Steel Chain Hanger Collars clamped to top beam (x=15, 21, 27, 33)
    for hx in (15, 21, 27, 33):
        c.rect(hx - 1, 5, hx + 1, 9, ink[0])
        c.vline(hx, 5, 8, stl[4])
        c.px(hx, 8, cha[4])

    # --- Swing 1 (Left, x=15..21): Intact weathered chains & dark rubber seat ---
    for cx_ch in (15, 21):
        for y in range(9, 34):
            c.px(cx_ch - 1, y, ink[0] if y % 2 == 0 else None)
            col = stl[5] if y % 3 == 0 else (cha[4] if y % 5 == 0 else stl[2])
            c.px(cx_ch, y, col)
            if y % 2 == 1:
                c.px(cx_ch + 1, y, ink[0])
    # Intact rubber seat (3/4 top plane y=33..34 + front thickness y=35..36)
    c.rect(14, 33, 22, 36, ink[0])
    c.hline(15, 21, 33, kur[4])
    c.hline(15, 21, 34, kur[3])
    c.hline(15, 21, 35, kur[1])
    c.px(15, 33, stl[4])  # left shackle bolt
    c.px(21, 33, stl[4])  # right shackle bolt

    # --- Swing 2 (Right, x=27..33): Broken left chain + crookedly dangling seat! ---
    # Snapped upper-left chain dangling loose (x=27, y=9..21, swaying slightly at tip)
    for y in range(9, 22):
        cx_ch = 27 if y < 19 else 26
        col = cha[4] if y >= 18 else (stl[4] if y % 2 == 0 else stl[2])
        c.px(cx_ch, y, col)
        c.px(cx_ch + 1, y, ink[0])
    # Snapped lower chain remnant coiled on damp ground (x=25..28, y=40..42)
    c.rect(25, 40, 28, 42, ink[0])
    c.px(26, 41, stl[3])
    c.px(27, 41, cha[4])

    # Intact right chain pulled taut under weight (x=33, y=9..34)
    for y in range(9, 35):
        col = stl[5] if y % 3 == 0 else (cha[4] if y % 4 == 0 else stl[2])
        c.px(33, y, col)
        c.px(34, y, ink[0])

    # Rubber seat hanging crookedly/diagonally downward from (33, 34) to (28, 40)
    seat_pts = [(33, 34), (34, 35), (29, 41), (27, 39)]
    c.polygon(seat_pts, ink[0])
    for step in range(7):
        sx = 33 - step
        sy = 34 + step
        c.px(sx, sy, kur[4] if step < 4 else kur[3])
        c.px(sx + 1, sy, kur[2])
        c.px(sx, sy + 1, kur[1])
        c.px(sx + 1, sy + 1, ink[0])
        c.px(sx - 1, sy, ink[0])
    c.px(33, 34, stl[5])  # top shackle
    c.px(28, 40, cha[4])  # rusted broken eye-bolt at lower hanging tip

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-prk-bnch — 48x16px (3x1, Class A)
# 공원 낡은 원목 벤치·버려진 신문 — Peeling-paint wooden park bench strewn
# with damp newspaper pages.
# ---------------------------------------------------------------------------
def make_prk_bnch() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    mid = R["midori"]
    stl = R["steel"]
    kin = R["kinari"]
    crm = R["cream"]
    red = R["red"]
    blu = R["blue"]
    mos = R["moss"]

    # Grounded elongated contact shadow along bottom (y=13..15)
    c.rect(4, 14, 43, 15, ink[0])
    c.hline(6, 41, 13, kur[0])

    # Rear cast-iron leg tips (x=6, 23, 41 at y=12..13)
    for lx in (6, 23, 41):
        c.rect(lx, 11, lx + 1, 13, ink[0])
        c.px(lx, 12, kur[2])

    # Backrest wooden slats (2 horizontal slats at y=1..3 and y=4..6, x=5..42)
    c.rect(4, 0, 43, 7, ink[0])
    # Top backrest slat (y=1..2)
    for x in range(5, 43):
        col = ced[4] if x < 24 else ced[3]
        if x in (10, 11, 12, 29, 30):
            col = mid[3]  # peeling faded park-green paint chip
        elif x in (18, 36):
            col = wod[2]  # dark weather grain knot
        c.px(x, 1, col)
        c.px(x, 2, wod[3] if x % 5 != 0 else mid[2])
    # Gap between backrest slats (y=3)
    c.hline(5, 42, 3, ink[0])
    # Lower backrest slat (y=4..5)
    for x in range(5, 43):
        col = ced[3] if x % 6 != 0 else mid[2]
        if 20 <= x <= 23:
            col = wod[2]  # rain stain
        c.px(x, 4, col)
        c.px(x, 5, wod[2])

    # Vertical iron backrest spine straps (x=7, 23, 40)
    for sx in (7, 23, 40):
        c.vline(sx, 1, 6, kur[2])
        c.px(sx, 1, stl[4])  # bolt rivet
        c.px(sx, 4, stl[3])

    # 3/4 Seat Top Plane (y=7..10, x=3..44) + Front Edge Apron (y=11)
    c.rect(3, 7, 44, 11, ink[0])
    for x in range(4, 44):
        # 3 seat slats visible in 3/4 perspective (y=7, y=8..9, y=10)
        s0 = ced[4] if x < 26 else ced[3]
        if x in (8, 9, 15, 38, 39):
            s0 = mid[3]
        c.px(x, 7, s0)
        c.px(x, 8, wod[2] if x % 2 == 0 else wod[3])  # slat seam texture
        s1 = ced[5] if x < 20 else ced[4]
        if x in (13, 14, 34):
            s1 = mid[4]  # peeling paint flake
        elif x in (19, 20, 21):
            s1 = wod[2]  # damp dark patch
        c.px(x, 9, s1)
        c.px(x, 10, wod[3] if x % 4 != 0 else mos[2])
        # Front vertical seat thickness (y=11)
        c.px(x, 11, wod[1])

    # Ornate dark cast-iron armrests & front legs (left x=3..5, center x=23..24, right x=42..44)
    for ax in (4, 42):
        # Curved armrest scroll (y=4..10) + front leg down to y=14
        c.rect(ax - 1, 4, ax + 1, 14, ink[0])
        c.hline(ax - 1, ax + 1, 5, kur[4])
        c.vline(ax, 6, 13, kur[3])
        c.px(ax, 14, stl[2])
    # Center cast-iron front support leg
    c.rect(23, 11, 24, 14, ink[0])
    c.vline(23, 11, 13, kur[3])

    # --- Strewn Damp Newspaper Pages on Bench & Ground ---
    # Splayed folded newspaper across right-center of seat (x=26..36, y=6..12)
    c.rect(25, 6, 37, 11, ink[0])
    c.rect(26, 7, 36, 10, kin[4])
    c.hline(27, 32, 7, crm[5])  # top-lit page crease
    c.hline(27, 30, 8, red[2])  # eerie red tabloid headline banner
    c.rect(32, 8, 35, 9, blu[2])  # blurred news photo block
    c.hline(27, 31, 9, kur[3])  # tiny text line
    c.hline(28, 35, 10, kin[2])  # damp soaked lower margin
    # Drooping wet corner hanging over front edge of bench (x=28..32, y=11..12)
    c.rect(28, 11, 32, 12, kin[2])
    c.px(29, 11, kin[3])
    c.px(27, 11, ink[0])
    c.px(33, 11, ink[0])
    c.hline(28, 32, 13, ink[0])

    # Second wind-blown damp newspaper sheet on ground at front-left (x=10..16, y=12..14)
    c.rect(9, 12, 17, 15, ink[0])
    c.rect(10, 13, 16, 14, kin[3])
    c.px(11, 13, crm[4])
    c.hline(12, 14, 13, kur[2])
    c.px(15, 14, kin[1])  # mud-soaked corner

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-prk-fit — 48x48px (3x3, Class A)
# 한국 공원 야외 허리돌리기·철봉 운동기구 — Iconic green-and-yellow Korean
# outdoor park fitness equipment frame.
# ---------------------------------------------------------------------------
def make_prk_fit() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    grn = R["green"]
    fol = R["foliage"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    stl = R["steel"]
    con = R["concrete"]
    wht = R["white"]
    mos = R["moss"]

    # Grounded shadows beneath 2 main posts and 2 waist-twister discs
    c.ellipse(9.0, 40.5, 5.2, 2.2, ink[0])
    c.ellipse(24.5, 41.5, 6.0, 2.5, ink[0])
    c.ellipse(31.5, 41.0, 5.5, 2.4, ink[0])
    c.ellipse(39.5, 43.0, 5.8, 2.5, ink[0])
    c.ellipse(24.5, 41.5, 4.2, 1.5, kur[0])
    c.ellipse(39.5, 43.0, 4.0, 1.6, kur[0])

    # Concrete bolt-down anchor flanges for main posts (x=6..12, x=21..27)
    for bx, by in ((6, 39), (21, 40)):
        c.ellipse(bx + 3.0, by + 1.0, 4.2, 1.8, ink[0])
        c.ellipse(bx + 3.0, by + 1.0, 3.2, 1.1, con[3])
        c.px(bx + 2, by + 1, con[5])
        c.px(bx + 4, by + 1, mos[2])

    # --- Pull-up Horizontal Stainless Steel Bars (left span x=10..23) ---
    # High pull-up bar (y=8..10) & mid pull-up bar (y=14..16)
    for by in (8, 14):
        c.rect(10, by, 23, by + 2, ink[0])
        c.hline(10, 23, by + 1, stl[5])
        c.hline(16, 22, by + 1, stl[4])
        c.px(14, by + 1, cha[4])  # rust speck on bar

    # Left vertical municipal green steel column (x=7..11, y=10..40)
    c.rect(7, 10, 11, 40, ink[0])
    for y in range(11, 40):
        c.px(8, y, grn[3])
        c.px(9, y, grn[4] if y < 28 else grn[3])  # cylinder highlight
        c.px(10, y, fol[2])
        if y in (22, 33):
            c.px(9, y, cha[4])  # chipped paint rust
    # Yellow domed top cap & joint collar on left post
    c.rect(7, 8, 11, 11, ink[0])
    c.hline(8, 10, 9, cha[7])
    c.hline(8, 10, 10, cha[5])
    c.rect(7, 13, 11, 16, ink[0])
    c.hline(8, 10, 14, cha[6])
    c.hline(8, 10, 15, cha[5])

    # Curved lower green frame arm branching right to the 2 waist-twister discs
    c.rect(25, 36, 40, 39, ink[0])
    c.hline(26, 39, 37, grn[3])
    c.hline(26, 39, 38, fol[2])
    # Angled diagonal brace from center post (y=24) down to twister hub (x=36, y=37)
    for s in range(13):
        bx = 25 + s
        by = 24 + s
        c.rect(bx, by - 1, bx + 2, by + 2, ink[0])
    for s in range(13):
        bx = 25 + s
        by = 24 + s
        c.px(bx + 1, by, grn[4] if s < 7 else grn[3])
        c.px(bx + 1, by + 1, fol[2])

    # Central tall municipal green steel column (x=22..26, y=5..41)
    c.rect(22, 5, 26, 41, ink[0])
    for y in range(6, 41):
        c.px(23, y, grn[3])
        c.px(24, y, grn[4])
        c.px(25, y, fol[2])
        if y in (29, 30, 36):
            c.px(24, y, cha[3])
    # Yellow domed cap & yellow pipe joint collars on center post
    c.ellipse(24.0, 5.5, 3.0, 1.8, ink[0])
    c.hline(23, 25, 5, cha[7])
    c.hline(23, 25, 6, cha[5])
    for cy_col in (8, 14, 23):
        c.rect(22, cy_col, 26, cy_col + 2, ink[0])
        c.hline(23, 25, cy_col + 1, cha[6])

    # Weathered Korean Fitness Instruction Placard on center post (x=21..27, y=17..22)
    c.rect(20, 17, 27, 23, ink[0])
    c.rect(21, 18, 26, 22, wht[4])
    c.hline(21, 26, 18, blu[3])  # blue header band
    c.px(22, 20, blu[2])         # tiny stick-figure diagram
    c.hline(24, 25, 20, kur[3])
    c.hline(22, 25, 21, kur[2])

    # --- Double Waist-Twister Unit (2인용 허리돌리기) on Right (x=27..44) ---
    # Rear/Left rotating foot disc (cx=31.5, cy=39.5)
    c.ellipse(31.5, 39.5, 4.5, 2.2, ink[0])
    c.ellipse(31.5, 39.2, 3.5, 1.4, blu[3])
    c.hline(29, 31, 39, cha[6])  # yellow shoe-tread pad left
    c.hline(32, 34, 39, cha[5])  # yellow shoe-tread pad right
    c.px(31, 39, blu[2])

    # Front/Right rotating foot disc (cx=39.5, cy=41.5)
    c.ellipse(39.5, 41.5, 4.8, 2.4, ink[0])
    c.ellipse(39.5, 41.0, 3.8, 1.5, blu[4])
    c.hline(37, 39, 41, cha[7])  # left shoe-tread imprint
    c.hline(40, 42, 41, cha[6])  # right shoe-tread imprint
    c.px(39, 41, blu[2])         # center pivot bolt

    # Vertical green handlebar stem rising between the two discs (x=34..37, y=20..38)
    c.rect(34, 20, 37, 38, ink[0])
    for y in range(21, 38):
        c.px(35, y, grn[4])
        c.px(36, y, fol[2])
    c.px(35, 31, cha[4])  # rust spot

    # Twin U-shaped yellow grip handlebars in 3/4 view (y=16..23, x=28..43)
    # Left/rear ring grip (cx=32, cy=19.5) & Right/front ring grip (cx=39, cy=20.5)
    for hcx, hcy in ((32.0, 19.0), (39.0, 20.5)):
        c.ellipse_ring(hcx, hcy, 4.2, 2.6, 1.6, 0.8, ink[0])
        c.ellipse_ring(hcx, hcy, 3.3, 1.8, 2.1, 1.0, cha[6])
        c.px(int(hcx - 2), int(hcy - 1), cha[7])
        c.px(int(hcx - 1), int(hcy - 1), yel[5])
        # Black rubber grip sleeves on outer sides
        c.vline(int(hcx - 3), int(hcy - 1), int(hcy), kur[2])
        c.vline(int(hcx + 3), int(hcy), int(hcy + 1), kur[1])

    # Yellow hub cap joining both handlebars at top of green stem (x=34..37, y=19..21)
    c.rect(34, 19, 37, 22, ink[0])
    c.rect(35, 20, 36, 21, cha[7])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-prk-tree — 64x64px (4x4, Class B)
# 밤안개 낀 공원 벚나무·느티나무(클러스터) — Moody dusk park tree with rich
# multi-lobed dark-green canopy and textured trunk (CRITICAL: organic
# overlapping multi-lobed leaf clusters with dappled highlights/shadows
# and gnarled bark, NEVER a smooth oval).
# ---------------------------------------------------------------------------
def make_prk_tree() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    drk = R["darkwood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    aka = R["aka"]

    # Broad grounded canopy + root shadow on damp dusk park ground (y=52..62)
    c.ellipse(31.5, 57.5, 21.0, 4.5, ink[0])
    c.ellipse(31.5, 57.5, 16.0, 3.2, kur[0])
    # Scattered fallen leaves on ground around roots
    for lx, ly, lcol in ((14, 58, aka[3]), (17, 60, mid[3]), (44, 59, aka[2]), (48, 57, mos[3])):
        c.px(lx, ly, lcol)
        c.px(lx + 1, ly, ink[0])

    # --- Gnarled Textured Trunk, Flaring Buttress Roots & Forked Limbs (y=32..60) ---
    # Root flares spreading left (x=19..27), center-front (x=29..34), and right (x=36..44)
    trunk_poly = [
        (23, 35), (28, 39), (34, 39), (40, 34),
        (42, 36), (37, 43), (38, 52), (44, 57),
        (42, 59), (35, 57), (33, 60), (29, 60),
        (27, 57), (19, 59), (18, 57), (25, 52),
        (26, 43), (21, 36),
    ]
    c.polygon(trunk_poly, drk[1])

    # Sculpt vertical bark ridges, top-left dusk lighting, damp moss & dark hollow knot
    for y in range(35, 60):
        for x in range(18, 45):
            if c.get_alpha(x, y) == 0:
                continue
            # Distance from left bark edge at this row
            if c.get_alpha(x - 1, y) == 0 or c.get_alpha(x + 1, y) == 0 or c.get_alpha(x, y + 1) == 0:
                c.px(x, y, drk[0])
                continue
            ridge = (x + (y // 3)) % 4
            if x < 28:
                col = wod[4] if ridge == 0 else (wod[3] if ridge in (1, 2) else drk[2])
            elif x < 35:
                col = wod[3] if ridge == 0 else (wod[2] if ridge == 1 else drk[2])
            else:
                col = wod[2] if ridge == 0 else drk[1]
            # Creeping damp park moss on left root & lower trunk
            if y >= 50 and x <= 29 and (x + y) % 2 == 0:
                col = mos[2] if x < 26 else mos[1]
            c.px(x, y, col)

    # Gnarled dark bark hollow / knot on center-left trunk (x=29..32, y=46..50)
    c.ellipse(30.5, 48.0, 2.0, 2.4, ced[2])
    c.rect(30, 47, 31, 49, drk[0])
    c.px(29, 47, wod[4])
    # Moss highlight flecks on root flare
    c.px(21, 56, mos[3])
    c.px(23, 55, mos[3])
    c.px(26, 53, mos[2])

    # Helper to stamp an organic, scalloped leaf-cluster lobe (NEVER a smooth oval!)
    # Uses angular multi-frequency petal modulation + pixel leaf-tuft dithering.
    def stamp_leaf_cluster(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        seed: int,
        tier: str,  # "back" | "mid" | "front" | "crown"
    ) -> None:
        if tier == "back":
            c_deep, c_shd, c_mid, c_lit, c_tip = fol[0], fol[1], fol[2], mid[2], fol[3]
        elif tier == "mid":
            c_deep, c_shd, c_mid, c_lit, c_tip = fol[0], fol[1], fol[2], fol[3], mid[4]
        elif tier == "front":
            c_deep, c_shd, c_mid, c_lit, c_tip = fol[0], fol[1], fol[3], fol[4], mid[4]
        else:  # crown (upper-left mist-lit clusters)
            c_deep, c_shd, c_mid, c_lit, c_tip = fol[0], fol[2], fol[3], fol[4], fol[5]

        x0 = max(1, int(cx - rx - 3))
        x1 = min(c.w - 2, int(cx + rx + 3))
        y0 = max(1, int(cy - ry - 3))
        y1 = min(c.h - 2, int(cy + ry + 3))

        mask: set[tuple[int, int]] = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                # Multi-frequency scalloped leaf-tuft boundary (irregular 5+7+11 petals)
                wobble = (
                    0.14 * math.sin(5.0 * ang + seed * 1.3)
                    + 0.10 * math.cos(8.0 * ang - seed * 0.7)
                    + 0.06 * math.sin(13.0 * ang + seed * 2.1)
                )
                dist = math.hypot(dx, dy)
                if dist <= 1.0 + wobble:
                    mask.add((x, y))

        # Shade interior with directional top-left dusk light + dappled leaf-clump texture
        for (x, y) in mask:
            is_edge = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            )
            if is_edge:
                # Bottom/right lobe underside gets deep crevice outline; top-left stays crisp dark foliage
                if (y - cy) > 0.25 * ry or (x - cx) > 0.45 * rx:
                    c.px(x, y, ink[0] if tier == "back" else c_deep)
                else:
                    c.px(x, y, c_deep)
                continue

            # Normalized light coordinate (-1 = brightly lit upper-left, +1 = shadowed lower-right)
            lx = (x - cx) / rx
            ly = (y - cy) / ry
            light = -0.58 * lx - 0.72 * ly
            # 2px micro-tuft leaf cluster modulation for authentic 16-bit leaf texture
            tuft = (((x // 2) * 7 + (y // 2) * 13 + seed * 5) % 7) - 3
            score = light + tuft * 0.09

            if score > 0.58:
                col = c_tip if (x + y + seed) % 3 != 0 else c_lit
            elif score > 0.22:
                col = c_lit
            elif score > -0.18:
                col = c_mid
            elif score > -0.50:
                col = c_shd
            else:
                col = c_deep
            c.px(x, y, col)

    # --- Layer 1: Deep Rear & Lower Under-Bough Clusters (framing asymmetric notches) ---
    back_lobes = [
        (14.5, 31.5, 9.5, 7.5, 1),   # far-left low drooping bough
        (50.0, 30.5, 9.5, 7.5, 2),   # far-right low bough
        (21.0, 14.0, 9.5, 7.5, 3),   # upper-left rear shoulder
        (43.5, 14.5, 10.0, 7.5, 4),  # upper-right rear shoulder
        (38.0, 36.5, 9.0, 6.5, 5),   # lower-right under-canopy mass
        (23.0, 36.0, 8.5, 6.0, 6),   # lower-left under-canopy mass
    ]
    for cx, cy, rx, ry, sd in back_lobes:
        stamp_leaf_cluster(cx, cy, rx, ry, sd, "back")

    # Exposed upper wooden branch forks peeking through lower canopy gap (y=29..38)!
    c.line(26, 37, 20, 30, drk[0])
    c.line(27, 37, 21, 30, wod[3])
    c.line(28, 37, 22, 31, drk[1])
    c.line(36, 37, 42, 30, drk[0])
    c.line(35, 37, 41, 30, wod[2])

    # --- Layer 2: Mid-Tier Overlapping Foliage Clusters ---
    mid_lobes = [
        (12.5, 23.0, 8.8, 7.2, 7),   # mid-left jutting bough
        (51.0, 22.5, 8.5, 7.0, 8),   # mid-right bough
        (32.0, 34.0, 9.0, 6.2, 9),   # central lower skirt cluster (above fork!)
        (42.5, 27.5, 9.2, 7.2, 10),  # right-center bough
        (20.5, 27.0, 9.2, 7.0, 11),  # left-center bough
    ]
    for cx, cy, rx, ry, sd in mid_lobes:
        stamp_leaf_cluster(cx, cy, rx, ry, sd, "mid")

    # Carve a subtle natural dark sky/bough pocket inside mid-right canopy so silhouette & volume breathe
    c.rect(35, 31, 37, 32, fol[0])
    c.px(36, 32, wod[2])  # glimpse of inner branch bark

    # --- Layer 3: Upper-Front & Mist-Lit Crown Clusters ---
    front_lobes = [
        (29.5, 10.5, 10.5, 7.2, 12, "crown"),  # tall asymmetric crown peak (slightly left of center)
        (40.0, 18.0, 9.0, 6.8, 13, "front"),   # upper-right overlapping cluster
        (20.5, 18.0, 9.2, 6.8, 14, "crown"),   # upper-left brightly lit cluster
        (31.0, 22.5, 9.8, 7.2, 15, "front"),   # central heart cluster
    ]
    for cx, cy, rx, ry, sd, tr in front_lobes:
        stamp_leaf_cluster(cx, cy, rx, ry, sd, tr)

    # Crisp hand-placed dusk mist & leaf-tip accents on upper-left crown & bough ridges
    mist_tips = [
        (25, 6), (26, 6), (29, 5), (30, 6),
        (15, 14), (16, 13), (18, 13),
        (9, 20), (10, 19),
        (26, 18), (27, 17), (36, 14), (37, 14),
    ]
    for mx, my in mist_tips:
        if c.get_alpha(mx, my) == 255:
            c.px(mx, my, mos[4] if (mx + my) % 2 == 0 else fol[5])

    # Ensure outer perimeter has crisp dark non-black colored outline
    c.add_outline(ink[0])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-prk-fnt — 32x32px (2x2, Class A)
# 물 말라붙은 공원 원형 시멘트 음수대 — Weathered grey stone park drinking
# fountain with dry moss around the tap.
# ---------------------------------------------------------------------------
def make_prk_fnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    stn = R["stone"]
    pav = R["pavement"]
    stl = R["steel"]
    cha = R["cha"]
    mos = R["moss"]

    # Grounded shadow + stepped circular concrete drain apron at base (y=21..29)
    c.ellipse(15.5, 26.5, 12.5, 3.8, ink[0])
    c.ellipse(15.5, 25.5, 11.2, 3.3, stn[1])
    c.ellipse(15.5, 24.8, 10.2, 2.8, con[2])
    c.ellipse(14.5, 24.3, 8.5, 2.1, con[3])

    # Recessed dry iron floor drain grate on left apron (x=6..10, y=24..26)
    c.rect(6, 24, 10, 26, ink[0])
    c.px(7, 25, stl[2])
    c.px(9, 25, stl[2])
    c.px(10, 24, mos[2])
    c.px(6, 26, mos[1])

    # --- Cylindrical Concrete Pedestal Column (x=10..21, y=10..25) ---
    c.ellipse(15.5, 24.0, 6.0, 2.2, ink[0])
    for y in range(11, 25):
        c.px(10, y, ink[0])
        c.px(11, y, con[3])
        c.px(12, y, con[5])  # top-left overcast cylinder highlight
        c.px(13, y, con[4])
        c.px(14, y, con[3])
        c.px(15, y, con[3])
        c.px(16, y, con[2])
        c.px(17, y, stn[2])
        c.px(18, y, con[1])  # core shadow
        c.px(19, y, stn[2])  # subtle bounce light
        c.px(20, y, ink[0])
        # Terrazzo stone speckles
        if (y * 3) % 5 == 0:
            c.px(13 + (y % 4), y, stn[4])

    # Rounded column base lip (y=24)
    c.hline(12, 18, 24, con[2])
    c.hline(12, 19, 25, ink[0])

    # Hairline concrete crack & dry moss creeping up pedestal base & around lower tap
    c.px(13, 19, stn[1])
    c.px(14, 20, stn[1])
    for mx, my, mc in (
        (11, 23, mos[2]), (12, 24, mos[3]), (13, 24, mos[2]),
        (17, 24, mos[1]), (18, 23, mos[2]), (19, 24, mos[1]),
    ):
        c.px(mx, my, mc)

    # Front-mounted lower hand-wash faucet tap (dry, rusted, encrusted with moss, x=14..17, y=15..22)
    c.rect(14, 15, 17, 18, ink[0])
    c.px(15, 15, mos[3])  # dry moss ring around tap collar
    c.px(16, 15, mos[2])
    c.px(15, 16, stl[4])  # chrome tap body
    c.px(16, 16, stl[2])
    c.px(15, 17, cha[4])  # rusted dry spout tip
    # Rust & dry algae streak down concrete under tap (y=18..23)
    c.px(15, 18, cha[3])
    c.px(15, 19, mos[2])
    c.px(16, 20, mos[1])
    c.px(15, 21, cha[2])
    c.px(15, 22, mos[2])

    # --- Flared Upper Circular Concrete Drinking Basin (cx=15.5, cy=9.0, y=5..13) ---
    # Underside bevel flare connecting column to basin (y=11..13)
    c.ellipse(15.5, 11.2, 7.8, 2.8, ink[0])
    c.ellipse(15.5, 10.8, 6.8, 2.2, con[1])
    c.hline(10, 15, 11, con[3])

    # Main 3/4 circular basin rim
    c.ellipse(15.5, 8.8, 9.5, 4.2, ink[0])
    c.ellipse(15.5, 8.8, 8.5, 3.4, con[3])
    c.ellipse(15.0, 8.4, 8.0, 3.0, con[5])  # lit top-left rim

    # Recessed dry interior bowl (completely dry, rust-stained drain + dry moss crust)
    c.ellipse(15.5, 8.8, 6.4, 2.2, pav[1])
    c.ellipse(15.8, 9.0, 4.8, 1.5, pav[0])
    c.px(15, 9, ink[0])   # dry central drain hole
    c.px(14, 9, cha[3])   # rust ring around dry drain
    c.px(16, 9, mos[2])   # dry moss/algae crust inside bowl
    c.px(17, 8, mos[3])
    c.px(13, 8, mos[2])

    # Curved chrome drinking bubbler spout & push-button on upper-right rim (x=18..21, y=4..9)
    c.rect(18, 4, 21, 8, ink[0])
    c.px(19, 5, stl[6])   # curved chrome arch highlight
    c.px(20, 5, stl[4])
    c.vline(20, 6, 8, stl[3])
    c.px(18, 6, cha[4])   # rusted bubbler nozzle tip
    c.px(20, 8, mos[3])   # dry moss around spout base

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-prk-pav — 64x48px (4x3, Class A)
# 공원 팔각정 지붕 아래 나무 쉼터 벤치 — Weathered Korean park wooden gazebo
# shelter with damp timber floor.
# ---------------------------------------------------------------------------
def make_prk_pav() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    kaw = R["kawara"]
    roo = R["rooftile"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    drk = R["darkwood"]
    stn = R["stone"]
    aka = R["aka"]
    cha = R["cha"]
    mos = R["moss"]

    # Grounded octagonal shadow beneath pavilion deck & front steps (y=38..46)
    c.ellipse(31.5, 41.5, 28.5, 4.8, ink[0])
    c.ellipse(31.5, 41.5, 24.0, 3.4, kur[0])

    # --- Raised Octagonal Damp Timber Deck Floor (y=29..42, x=6..57) ---
    deck_pts = [
        (16, 29), (47, 29),
        (57, 34), (57, 37),
        (48, 41), (15, 41),
        (6, 37), (6, 34),
    ]
    c.polygon(deck_pts, flr[2])

    # Horizontal timber deck planks, damp rainwater stains & moss at edges
    for y in range(29, 42):
        for x in range(6, 58):
            if c.get_alpha(x, y) == 0:
                continue
            if y % 2 == 0:
                col = flr[3] if x < 34 else flr[2]
            else:
                col = flr[1] if (x + y) % 7 == 0 else flr[2]
            # Damp dark rainwater patches on exposed front/side planks
            if (18 <= x <= 25 and 35 <= y <= 39) or (38 <= x <= 46 and 36 <= y <= 40):
                col = wod[2] if y % 2 == 0 else wod[1]
            # Deep interior shadow under gazebo roof center
            if 29 <= y <= 34 and 14 <= x <= 49:
                col = wod[2] if y % 2 == 0 else drk[2]
            c.px(x, y, col)

    # Front octagonal deck skirt fascia & stone foundation blocks (y=38..43)
    for x in range(6, 16):
        fy = 37 + (x - 6) * 4 // 10
        c.px(x, fy, wod[1])
        c.px(x, fy + 1, drk[1])
        c.px(x, fy + 2, ink[0])
    for x in range(48, 58):
        fy = 41 - (x - 48) * 4 // 10
        c.px(x, fy, drk[2])
        c.px(x, fy + 1, drk[0])
        c.px(x, fy + 2, ink[0])
    c.hline(15, 48, 41, wod[1])
    c.hline(15, 48, 42, drk[1])
    c.hline(15, 48, 43, ink[0])

    # Stone foundation plinth blocks at corners with damp green moss
    for sx, sy in ((7, 38), (15, 42), (46, 42), (54, 38)):
        c.rect(sx, sy, sx + 3, sy + 2, ink[0])
        c.hline(sx + 1, sx + 2, sy + 1, stn[3])
        c.px(sx + 1, sy, mos[2])

    # Front center wooden entry steps (x=25..38, y=40..45)
    c.rect(24, 40, 39, 45, ink[0])
    c.hline(25, 38, 40, flr[4])  # top step tread
    c.hline(25, 38, 41, wod[2])  # top step riser
    c.hline(25, 38, 42, flr[3])  # lower step tread
    c.hline(25, 38, 43, wod[1])  # lower step riser
    c.px(26, 42, mos[2])
    c.px(37, 43, mos[1])

    # --- Interior Rear Built-in Bench, Rear Columns & Shelter Table ---
    # Rear pillars (x=18..19, x=44..45, y=19..31)
    for rpx in (18, 44):
        c.rect(rpx, 19, rpx + 2, 31, drk[1])
        c.vline(rpx + 1, 20, 30, wod[2])
    # Rear wooden railing & built-in bench along back facet (x=17..46, y=25..31)
    c.rect(17, 25, 46, 27, drk[1])
    c.hline(18, 45, 25, ced[3])
    c.rect(17, 29, 46, 31, wod[2])
    c.hline(18, 45, 29, flr[3])  # rear bench seat top

    # Small weathered wooden park rest table in center of shelter (x=27..36, y=31..36)
    c.rect(26, 31, 37, 34, ink[0])
    c.rect(27, 31, 36, 32, ced[4])
    c.hline(27, 36, 33, wod[2])
    c.vline(28, 34, 36, drk[1])
    c.vline(35, 34, 36, drk[1])

    # --- Side & Front Built-in Perimeter Benches + Balustrades (leaving x=25..38 open!) ---
    # Outer side pillars (left x=7..9, right x=54..56, y=18..36)
    for spx, lit in ((7, True), (54, False)):
        c.rect(spx, 18, spx + 2, 36, ink[0])
        c.vline(spx + 1, 19, 35, ced[3] if lit else wod[2])
        c.vline(spx + 2 if lit else spx, 19, 35, wod[1])

    # Left & Right front built-in shelter benches + railings (left x=15..24, right x=39..48, y=32..40)
    for bx0, bx1 in ((15, 24), (39, 48)):
        # Built-in inward/outward bench seat (y=35..37)
        c.rect(bx0, 34, bx1, 37, ink[0])
        c.hline(bx0 + 1, bx1 - 1, 35, flr[4] if bx0 < 30 else flr[3])
        c.hline(bx0 + 1, bx1 - 1, 36, wod[2])
        # Front wooden balustrade top rail (y=32..33) + vertical balusters (y=34..39)
        c.rect(bx0, 32, bx1, 33, ink[0])
        c.hline(bx0 + 1, bx1 - 1, 32, ced[4] if bx0 < 30 else ced[3])
        for vx in range(bx0 + 2, bx1 - 1, 2):
            c.vline(vx, 34, 39, ced[2])
            c.vline(vx + 1, 34, 39, ink[0])

    # Side angled railings connecting outer pillars to front pillars
    c.line(8, 29, 14, 32, ced[4])
    c.line(8, 30, 14, 33, ink[0])
    c.line(55, 29, 49, 32, ced[2])
    c.line(55, 30, 49, 33, ink[0])

    # Sturdy Front-Left (x=13..15) & Front-Right (x=48..50) Timber Columns (y=19..41)
    for fpx, lit in ((13, True), (48, False)):
        c.rect(fpx, 19, fpx + 3, 41, ink[0])
        c.vline(fpx + 1, 20, 40, aka[4] if lit else aka[3])  # faded traditional reddish-cedar pillar stain
        c.vline(fpx + 2, 20, 40, wod[2] if lit else drk[2])
        # Faded dancheong beam bracket capital at top (y=19..21)
        c.hline(fpx + 1, fpx + 2, 20, mos[3])
        c.hline(fpx + 1, fpx + 2, 40, stn[3])  # stone column shoe

    # Under-eaves tie beam & traditional rafter tips (`서까래`, y=18..20, x=6..57)
    c.rect(7, 18, 56, 20, drk[0])
    c.hline(8, 55, 19, aka[2])
    for rx in range(9, 55, 3):
        c.px(rx, 19, ced[4])  # exposed round rafter tail tip

    # --- Korean Octagonal Hipped Tile Roof (`팔각정 기와 지붕`, x=2..61, y=2..19) ---
    apex_x, apex_y = 31.5, 4.0
    # 5 front/side eaves vertices of the octagon in 3/4 perspective:
    e_far_l = (2.0, 15.0)
    e_mid_l = (13.0, 18.0)
    e_mid_r = (50.0, 18.0)
    e_far_r = (61.0, 15.0)
    e_top_l = (11.0, 10.0)
    e_top_r = (52.0, 10.0)

    # Fill 5 visible octagonal roof facets from sunlit upper-left to shadowed right
    c.polygon([(apex_x, apex_y), e_top_l, e_far_l], kaw[4])       # upper-left facet (brightest)
    c.polygon([(apex_x, apex_y), e_far_l, e_mid_l], kaw[3])       # front-left facet
    c.polygon([(apex_x, apex_y), e_mid_l, e_mid_r], kaw[2])       # wide front-center facet
    c.polygon([(apex_x, apex_y), e_mid_r, e_far_r], kaw[1])       # front-right facet
    c.polygon([(apex_x, apex_y), e_far_r, e_top_r], kaw[0])       # upper-right shadowed facet

    # Carve radial roof-tile furrows (`기와골`) & weathered moss patches across facets
    for y in range(5, 19):
        span = max(1, y - 4)
        for x in range(2, 62):
            if c.get_alpha(x, y) == 0 or y >= 19:
                continue
            # Radial angle from apex determines tile furrow rhythm
            rel = (x - 31.5) / (span * 0.45 + 2.0)
            furrow = int(round(rel * 3.2))
            if (x + y) % 3 == 0 and abs(rel * 3.2 - furrow) < 0.28:
                if x < 16:
                    c.px(x, y, kaw[5])
                elif x < 48:
                    c.px(x, y, kaw[3] if y % 2 == 0 else kaw[1])
                else:
                    c.px(x, y, kaw[2])
            # Damp green moss patches clinging to north/right roof tiles
            if (41 <= x <= 48 and 12 <= y <= 16 and (x + y) % 2 == 0) or (17 <= x <= 21 and 14 <= y <= 16 and x % 2 == 0):
                c.px(x, y, mos[2] if y < 15 else mos[1])

    # Crisp raised hip ridges (`내림마루`) radiating from finial to upturned eaves corners
    for ex, ey, rcol in (
        (2, 15, roo[5]),
        (11, 10, roo[5]),
        (13, 18, roo[4]),
        (50, 18, roo[3]),
        (52, 10, roo[2]),
        (61, 15, roo[2]),
    ):
        c.line(31, 4, ex, ey, rcol)
        c.px(ex, ey - 1, roo[5] if ex < 32 else roo[3])  # upturned Korean eaves corner tip!

    # Eaves drip-tile front lip (`막새기와`) along bottom edge of roof
    c.line(2, 15, 13, 18, kaw[5])
    c.line(2, 16, 13, 19, ink[0])
    c.hline(13, 50, 18, roo[4])
    c.hline(13, 50, 19, ink[0])
    for tx in range(15, 50, 2):
        c.px(tx, 18, kaw[1])  # round end-tile rhythm
    c.line(50, 18, 61, 15, roo[3])
    c.line(50, 19, 61, 16, ink[0])

    # Top roof outline & traditional stone/bronze octagonal finial (`절병통`, x=29..34, y=1..5)
    c.line(11, 10, 30, 3, ink[0])
    c.line(52, 10, 33, 3, ink[0])
    c.line(2, 15, 11, 10, ink[0])
    c.line(61, 15, 52, 10, ink[0])
    c.rect(29, 2, 34, 5, ink[0])
    c.hline(30, 33, 4, roo[4])
    c.hline(30, 33, 3, cha[5])
    c.rect(31, 1, 32, 2, cha[6])
    c.px(30, 1, ink[0])
    c.px(33, 1, ink[0])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-prk-bike — 48x32px (3x2, Class A)
# 공원 자전거 거치대·녹슨 자전거 2대 — Row of steel bike racks holding two
# abandoned weathered bicycles.
# ---------------------------------------------------------------------------
def make_prk_bike() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    tel = R["teal"]
    red = R["red"]
    blu = R["blue"]
    mos = R["moss"]

    # Grounded shadows beneath steel rack rail and both angled bicycles (y=22..30)
    c.rect(4, 23, 43, 25, kur[0])
    c.ellipse(13.0, 26.5, 8.5, 2.8, ink[0])
    c.ellipse(36.0, 27.0, 9.0, 2.8, ink[0])

    # --- Long Galvanized Steel Multi-Slot Bike Rack (x=4..43, y=15..24) ---
    # Rear lower base rail (y=20..21) & Front lower base rail (y=23..24)
    c.rect(3, 20, 44, 24, ink[0])
    c.hline(4, 43, 20, stl[3])
    c.hline(4, 43, 21, kur[1])
    c.hline(4, 43, 22, kur[0])
    c.hline(4, 43, 23, stl[4])
    # End anchor plates bolted to pavement
    for ex in (4, 42):
        c.rect(ex, 20, ex + 1, 24, stl[2])
        c.px(ex, 23, mos[2])

    # 5 Arched vertical steel wheel-holder loops along rack (slots at x=8, 16, 23, 31, 39)
    for sx in (8, 16, 23, 31, 39):
        c.rect(sx - 1, 15, sx + 2, 23, ink[0])
        c.vline(sx - 1, 16, 22, stl[4])
        c.vline(sx + 2, 16, 22, stl[3])
        c.hline(sx, sx + 1, 15, stl[5])
        c.rect(sx, 16, sx + 1, 22, None)  # open gap inside wheel arch
        c.hline(sx, sx + 1, 20, stl[2])
        c.hline(sx, sx + 1, 23, stl[4])
        if sx in (16, 39):
            c.px(sx - 1, 18, cha[4])  # rust patch on empty rack loops

    # Helper to draw a crisp 3/4 bicycle wheel (dark rubber tire + steel rim + hub)
    def draw_wheel(cx: float, cy: float, rx: float, ry: float, flat: bool = False) -> None:
        c.ellipse(cx, cy, rx + 0.8, ry + 0.8, ink[0])
        c.ellipse_ring(cx, cy, rx, ry, max(1.0, rx - 1.3), max(1.0, ry - 1.3), kur[2])
        # Metallic inner rim & spokes glint
        c.px(int(cx - rx + 1), int(cy), stl[4])
        c.px(int(cx + rx - 1), int(cy), stl[3])
        c.px(int(cx), int(cy - ry + 1), stl[4])
        c.px(int(cx), int(cy), cha[4] if flat else stl[5])  # rusted hub
        if flat:
            # Sagged flat rubber tire bulge on pavement
            c.hline(int(cx - 2), int(cx + 2), int(cy + ry), kur[1])

    # --- Bicycle 1 (Slot 1, Left: x=5..20, y=5..28): Weathered Teal Commuter Bike ---
    # Front wheel tucked in slot 1 (cx=9.5, cy=20.0)
    draw_wheel(9.5, 20.0, 3.2, 4.2)
    # Rear wheel angled forward-right in 3/4 depth (cx=15.5, cy=23.5)
    draw_wheel(15.5, 23.5, 3.8, 4.5)

    # Teal/rusted diamond frame + front fork
    c.line(9, 10, 9, 20, stl[3])     # front fork
    c.line(9, 12, 14, 15, tel[3])    # top tube
    c.line(9, 13, 13, 21, tel[2])    # down tube
    c.line(14, 13, 13, 21, cha[4])   # rusted seat tube
    c.line(13, 21, 16, 23, tel[2])   # chainstay
    c.line(14, 15, 16, 23, tel[3])   # seatstay
    c.px(13, 21, stl[4])             # crankset sprocket

    # Dark saddle (x=13..16, y=12..13)
    c.rect(12, 12, 16, 13, ink[0])
    c.hline(13, 15, 12, kur[3])

    # Rusted wire front basket (x=5..9, y=9..13) & chrome handlebars (x=7..12, y=5..8)
    c.rect(5, 9, 9, 13, ink[0])
    c.frame(5, 9, 8, 12, cha[4])
    c.px(6, 10, stl[3])
    c.px(7, 11, cha[5])
    # Handlebars
    c.line(7, 6, 10, 6, stl[5])
    c.line(10, 6, 12, 7, stl[4])
    c.px(7, 6, kur[2])
    c.px(12, 7, kur[2])
    c.px(9, 7, stl[4])

    # --- Bicycle 2 (Slot 4, Right: x=28..44, y=8..29): Crooked Rusted Red Bike w/ Flat Tire ---
    # Front wheel locked in slot 4 (cx=31.5, cy=20.0)
    draw_wheel(31.5, 20.0, 3.2, 4.2)
    # Coiled blue cable lock wrapping front wheel to steel rack loop 4
    c.px(30, 18, blu[4])
    c.px(31, 18, blu[3])
    c.px(31, 19, blu[4])

    # Rear wheel leaning crookedly right with flat sagging tire (cx=39.5, cy=24.0)
    draw_wheel(39.5, 24.0, 4.0, 4.2, flat=True)

    # Heavily rusted dark-red frame leaning right
    c.line(31, 11, 31, 20, cha[4])   # rusted fork
    c.line(31, 13, 37, 16, red[3])   # top tube
    c.line(31, 14, 36, 22, red[2])   # down tube
    c.line(37, 14, 36, 22, cha[4])   # rusted seat tube
    c.line(36, 22, 40, 24, cha[3])   # rusted chainstay
    c.line(37, 16, 40, 24, red[2])   # seatstay
    # Rear metal cargo carrier rack over back wheel (x=38..43, y=18..19)
    c.hline(38, 43, 18, stl[3])
    c.hline(38, 43, 19, ink[0])
    c.line(42, 19, 40, 23, stl[2])

    # Tilted saddle (x=36..39, y=13..14) & crooked handlebars (x=28..34, y=8..11)
    c.rect(36, 13, 39, 14, ink[0])
    c.hline(36, 38, 13, kur[2])
    c.line(29, 9, 32, 8, stl[4])
    c.line(32, 8, 34, 10, cha[5])
    c.px(28, 9, kur[2])
    c.px(34, 10, kur[2])

    # Ensure crisp dark non-black outline around bicycle frames & handlebars
    c.add_outline(ink[0])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-prk-lamp — 16x32px (1x2, Class A)
# 유리 깨진 공원 볼라드 정원등 — Short cylindrical park pathway bollard light
# flickering dimly.
# ---------------------------------------------------------------------------
def make_prk_lamp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    gls = R["glass"]
    cha = R["cha"]
    yel = R["yellow"]
    mos = R["moss"]
    kin = R["kinari"]

    # Grounded contact shadow + scattered broken glass shards on ground (y=27..30)
    c.ellipse(7.5, 28.5, 5.8, 2.2, ink[0])
    c.ellipse(7.5, 28.5, 4.2, 1.4, kur[0])
    # Tiny broken glass glints around base
    c.px(2, 28, gls[5])
    c.px(3, 29, ink[0])
    c.px(12, 29, gls[4])
    c.px(13, 28, gls[6])

    # Bolted circular concrete/steel base flange (x=3..12, y=26..29)
    c.ellipse(7.5, 27.5, 4.6, 1.8, ink[0])
    c.ellipse(7.5, 27.2, 3.6, 1.2, con[3])
    c.px(5, 27, con[5])
    c.px(10, 27, mos[2])
    c.px(9, 28, mos[1])

    # --- Lower Cylindrical Charcoal-Iron Bollard Body (x=4..11, y=15..27) ---
    for y in range(15, 27):
        c.px(4, y, ink[0])
        c.px(5, y, kur[3])
        c.px(6, y, kur[5])  # top-left cylinder highlight
        c.px(7, y, kur[3])
        c.px(8, y, kur[2])
        c.px(9, y, kur[1])  # core shadow
        c.px(10, y, kur[2])
        c.px(11, y, ink[0])

    # Recessed wiring access panel & rust streak on lower cylinder (y=19..25)
    c.frame(6, 19, 9, 24, kur[1])
    c.px(8, 21, stl[4])  # hex screw
    c.px(7, 16, cha[4])  # rust drip from broken lantern rim
    c.px(7, 17, cha[3])
    c.px(9, 25, mos[2])
    c.px(10, 26, mos[1])

    # Collar ring below lantern chamber (y=15)
    c.hline(5, 10, 15, kur[4])
    c.px(6, 15, stl[5])

    # --- Shattered Glass Lantern Chamber w/ Dimly Flickering Filament (y=8..14) ---
    for y in range(8, 15):
        c.px(4, y, ink[0])
        c.px(11, y, ink[0])
        # Interior dark smashed cavity
        for x in range(5, 11):
            c.px(x, y, gls[0])

    # Jagged surviving glass shards clinging to top-left & lower-right of housing
    jagged_shards = [
        (5, 8, gls[5]), (6, 8, gls[6]), (5, 9, gls[4]), (5, 10, gls[5]),
        (10, 8, gls[3]), (10, 12, gls[4]), (9, 13, gls[5]), (10, 13, gls[3]),
        (5, 14, gls[4]), (6, 14, gls[5]), (9, 14, gls[4]),
    ]
    for gx, gy, gcol in jagged_shards:
        c.px(gx, gy, gcol)

    # Dimly flickering dying amber filament core inside broken void (x=7..8, y=10..12)
    c.rect(6, 10, 9, 12, cha[4])   # dim warm amber halo on inner reflector
    c.px(7, 11, yel[5])            # flickering filament spark
    c.px(8, 11, cha[7])
    c.px(7, 12, cha[6])
    # Thin vertical protective cage strut on right-front (`x=9` broken/bent)
    c.vline(5, 8, 14, kur[3])

    # --- 3/4 Domed Circular Metal Top Cap (x=3..12, y=4..8) ---
    c.ellipse(7.5, 6.5, 4.8, 2.2, ink[0])
    c.ellipse(7.5, 6.2, 3.8, 1.5, kur[3])
    c.hline(5, 8, 5, kur[5])
    c.px(6, 5, stl[5])   # overcast specular glint on cap
    c.px(9, 6, kin[3])   # small pale weathering stain on cap
    c.hline(5, 10, 7, kur[2])
    c.hline(4, 11, 8, ink[0])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-prk-sand — 48x32px (3x2, C, decal)
# 놀이터 모래밭 버려진 장난감·삽(바닥) — Walkable damp playground sand patch
# with a faded red plastic bucket and shovel.
# ---------------------------------------------------------------------------
def make_prk_sand() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    sol = R["soil"]
    ear = R["earth"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    mos = R["moss"]
    wht = R["white"]

    # --- Walkable Organic Damp Playground Sand Patch (Class C flat decal, NO drop shadow) ---
    # Multi-lobed organic sand patch footprint flush with park ground
    sand_lobes = [
        (23.5, 16.0, 19.5, 11.2),
        (13.0, 15.0, 11.0, 9.5),
        (34.0, 17.0, 11.5, 9.2),
        (22.0, 11.5, 12.0, 7.5),
        (26.0, 20.5, 12.5, 7.5),
    ]
    mask: set[tuple[int, int]] = set()
    for y in range(2, 30):
        for x in range(2, 46):
            val = 0.0
            for lcx, lcy, lrx, lry in sand_lobes:
                d = ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2
                if d < 1.0:
                    val = max(val, 1.0 - d)
            # Subtle irregular grain edge wobble
            grain = (((x * 11 + y * 17) % 7) - 3) * 0.025
            if val + grain > 0.08:
                mask.add((x, y))

    # Color damp sand bed: wet dark soil border -> mid damp sand -> slightly drier golden-beige ridges
    for (x, y) in mask:
        edge_dist = 0
        if (x - 1, y) not in mask or (x + 1, y) not in mask or (x, y - 1) not in mask or (x, y + 1) not in mask:
            edge_dist = 1
        elif (x - 2, y) not in mask or (x + 2, y) not in mask or (x, y - 2) not in mask or (x, y + 2) not in mask:
            edge_dist = 2

        if edge_dist == 1:
            col = sol[1] if (x + y) % 3 != 0 else sol[2]
        elif edge_dist == 2:
            col = ear[1] if (x + y) % 2 == 0 else yel[1]
        else:
            # Sculpted child-play sand ripples & grainy texture
            ripple = math.sin(x * 0.45 + y * 0.7) + 0.4 * math.cos(x * 0.8 - y * 0.5)
            speck = (x * 13 + y * 29) % 11
            if speck == 0:
                col = ear[1]
            elif ripple > 0.55:
                col = yel[3]
            elif ripple > -0.15:
                col = yel[2]
            else:
                col = ear[3]
        c.px(x, y, col)

    # Scattered stray sand grains & tiny moss weeds along perimeter
    for gx, gy, gc in (
        (4, 11, sol[2]), (6, 23, ear[2]), (43, 12, sol[2]), (41, 25, ear[1]),
        (8, 9, mos[2]), (9, 9, mos[3]), (38, 10, mos[2]), (39, 24, mos[1]),
    ):
        c.px(gx, gy, gc)

    # Shallow rainwater-soaked depression hollow on left side of sandpit (x=8..17, y=14..20)
    c.ellipse(12.5, 17.0, 4.8, 2.8, sol[2])
    c.ellipse(12.5, 17.0, 3.4, 1.8, sol[1])
    c.hline(11, 13, 17, gls[2])  # thin rainwater film glint
    c.px(12, 16, gls[4])

    # Small scuffed shoe/footprint hollows in damp sand
    for fx, fy in ((24, 22), (26, 23), (31, 12), (33, 13)):
        c.px(fx, fy, sol[2])
        c.px(fx + 1, fy, ear[1])

    # Tiny green star/turtle plastic sand-mold half-buried at bottom-left (x=11..14, y=21..23)
    c.rect(11, 21, 14, 23, sol[1])
    c.hline(12, 13, 21, tel[4])
    c.hline(11, 14, 22, tel[3])
    c.px(12, 23, tel[2])

    # --- Faded Red Plastic Toy Bucket Tipped on its Side in Sand (x=16..25, y=8..16) ---
    # Tipped cylinder opening facing down-left (filled with spilled damp sand)
    bucket_pts = [(19, 8), (24, 10), (23, 15), (17, 14)]
    c.polygon(bucket_pts, red[3])
    c.line(19, 8, 24, 10, pnk[4])     # sun-bleached faded plastic top highlight
    c.line(19, 9, 23, 11, red[4])
    c.line(18, 13, 23, 15, red[1])    # damp underside shadow in sand
    c.line(24, 10, 23, 15, red[2])    # bucket bottom base
    # Tilted elliptical bucket mouth rim & spilled sand mound at mouth (x=16..19, y=9..15)
    c.ellipse(17.8, 11.5, 1.6, 2.8, pnk[4])
    c.ellipse(17.8, 11.5, 1.0, 2.0, sol[1])  # dark hollow inside bucket
    c.px(17, 12, yel[2])                     # sand spilling out of mouth
    c.px(16, 13, yel[3])
    c.px(15, 13, ear[3])
    # Curved white plastic carry handle lying on sand beside bucket mouth (x=14..18, y=10..15)
    c.px(16, 10, wht[4])
    c.px(15, 11, wht[4])
    c.px(14, 12, wht[3])
    c.px(15, 14, wht[3])
    c.px(16, 14, sol[1])

    # --- Abandoned Blue-and-Yellow Plastic Toy Shovel Lying Flat (x=27..38, y=15..22) ---
    # Blue plastic scoop blade half-dusted with sand (x=27..31, y=15..19)
    c.rect(27, 15, 31, 19, sol[1])
    c.rect(28, 15, 31, 18, blu[3])
    c.hline(28, 30, 15, blu[5])
    c.px(29, 17, yel[2])  # clump of sand sitting inside scoop
    c.px(28, 17, blu[2])
    # Yellow plastic shaft & D-ring grip handle angled to lower-right (x=31..38, y=17..22)
    c.line(31, 17, 35, 19, cha[7])
    c.line(31, 18, 35, 20, cha[5])
    # D-grip ring at end (x=35..38, y=18..22)
    c.frame(35, 19, 38, 21, cha[6])
    c.px(36, 19, yel[5])
    c.px(36, 20, ear[2])  # sand visible through D-handle hole
    c.px(37, 22, sol[1])  # subtle contact line in sand

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-prk-slid", 3, 3, "Class A", make_prk_slid),
    ("oz-w03-prk-swng", 3, 3, "Class A", make_prk_swng),
    ("oz-w03-prk-bnch", 3, 1, "Class A", make_prk_bnch),
    ("oz-w03-prk-fit", 3, 3, "Class A", make_prk_fit),
    ("oz-w03-prk-tree", 4, 4, "Class B", make_prk_tree),
    ("oz-w03-prk-fnt", 2, 2, "Class A", make_prk_fnt),
    ("oz-w03-prk-pav", 4, 3, "Class A", make_prk_pav),
    ("oz-w03-prk-bike", 3, 2, "Class A", make_prk_bike),
    ("oz-w03-prk-lamp", 1, 2, "Class A", make_prk_lamp),
    ("oz-w03-prk-sand", 3, 2, "Class C (decal)", make_prk_sand),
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
    cell_w, cell_h = 308, 352
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b06 Neighborhood Park & Playground (4x QA + 1x | occult-zombie.json)",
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
        stage_y = y0 + 12 + (272 - sp4.height) // 2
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

        ix = x0 + cell_w - sw - 12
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
