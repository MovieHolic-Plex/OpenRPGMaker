#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W02 batch w02_b09.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b09
Title: 마법 약재·신비동물 상점 새장·수조 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def ellipse_outline(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if 0.68 <= d2 <= 1.08:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w02-pt-owl-perch (3x3 = 48x48, Class A)
# Multi-branch indoor timber aviary perch with three colorful owls and water dishes.
# ---------------------------------------------------------------------------
def make_owl_perch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    cha = R["cha"]
    kaw = R["kawara"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    til = R["tile"]
    asp = R["asphalt"]

    # Soft bottom-right floor shadow
    c.ellipse(25.5, 43.0, 17.5, 4.0, asp[0])
    c.ellipse(26.5, 43.5, 16.0, 3.2, asp[1])

    # 3/4 Octagonal timber catching tray base (x=7..40, y=35..45)
    # Front vertical apron (y=39..45)
    c.ellipse(23.5, 41.5, 16.5, 4.2, dkw[1])
    c.ellipse(23.5, 41.0, 15.8, 3.6, wod[2])
    c.hline(11, 35, 43, wod[3])
    c.hline(14, 32, 44, wod[1])
    # Brass rivets along tray front skirt
    for rx in (13, 19, 27, 33):
        c.px(rx, 43, yel[4])
        c.px(rx, 44, yel[2])

    # Tray top 3/4 rim & straw/sawdust bed (y=35..41)
    c.ellipse(23.5, 38.5, 16.5, 3.8, dkw[2])
    c.ellipse(23.5, 38.5, 15.5, 3.2, wod[5])
    c.ellipse(23.5, 38.7, 14.2, 2.5, strw[3])
    c.ellipse(23.0, 38.5, 12.5, 2.0, strw[4])
    # Straw wisps & fallen down feathers on tray
    for sx, sy, sc in [
        (13, 38, strw[5]), (15, 39, strw[2]), (18, 37, strw[5]), (21, 40, wht[6]),
        (22, 40, wht[4]), (26, 37, strw[5]), (28, 40, strw[2]), (34, 38, wht[5]),
    ]:
        c.px(sx, sy, sc)
    # Front tray wooden lip highlight
    c.hline(13, 33, 41, ced[5])
    c.hline(16, 30, 42, wod[4])

    # Left glazed ceramic water dish on tray (x=10..17, y=37..40)
    c.ellipse(13.5, 39.2, 3.6, 1.8, til[1])
    c.ellipse(13.5, 38.6, 3.2, 1.4, til[4])
    c.ellipse(13.5, 38.5, 2.3, 0.9, gls[4])
    c.px(12, 38, gls[6])
    c.px(13, 38, gls[5])

    # Right brass grain/seed bowl on tray (x=29..36, y=37..40)
    c.ellipse(32.5, 39.2, 3.6, 1.8, yel[1])
    c.ellipse(32.5, 38.6, 3.2, 1.4, yel[4])
    c.ellipse(32.5, 38.5, 2.2, 0.9, strw[4])
    c.px(32, 38, yel[5])
    c.px(33, 38, org[4])

    # Central gnarled oak aviary trunk (x=21..26, y=7..39)
    c.rect(21, 8, 26, 39, dkw[1])
    c.rect(22, 9, 25, 38, wod[3])
    c.vline(22, 9, 38, wod[5])   # top-left sunlit bark side
    c.vline(23, 10, 37, ced[4])
    c.vline(25, 9, 38, wod[2])   # shaded right side
    # Bark knots & vertical grain fissures
    for ky in (13, 19, 25, 32, 36):
        c.px(23, ky, wod[1])
        c.px(24, ky + 1, dkw[2])
        c.px(22, ky + 2, ced[5])
    # Trunk top 3/4 cut cross-section (heartwood rings at y=6..8)
    c.ellipse(23.5, 7.5, 3.2, 1.6, dkw[2])
    c.ellipse(23.5, 7.5, 2.4, 1.1, ced[5])
    c.px(23, 7, ced[6])
    c.px(24, 7, wod[4])

    # Hemp rope lashing collars on trunk
    for ry in (15, 16, 20, 21, 28, 29):
        c.hline(21, 26, ry, strw[3] if ry % 2 == 1 else strw[4])
        c.px(21, ry, strw[1])
        c.px(26, ry, strw[2])

    # --- Branch 1: Upper-left natural perch branch (x=5..21, y=14..17) ---
    c.hline(6, 21, 14, dkw[2])
    c.hline(5, 21, 15, ced[5])
    c.hline(5, 21, 16, wod[3])
    c.hline(6, 21, 17, dkw[1])
    # Forked twig tip on left
    c.px(4, 14, dkw[2])
    c.px(4, 15, ced[5])
    c.px(5, 13, ced[4])
    c.px(6, 13, dkw[2])

    # --- Owl 1: Snowy White Owl perched on upper-left branch (x=9..17, y=3..15) ---
    # Tail tip hanging below branch
    c.rect(12, 16, 14, 18, cwh[2])
    c.px(13, 18, wht[5])
    # Outline & plump body silhouette
    c.ellipse(13.0, 10.5, 4.4, 4.8, cwh[0])
    c.ellipse(13.0, 10.5, 3.6, 4.1, wht[5])
    c.ellipse(12.3, 10.2, 2.6, 3.3, wht[6])  # bright sunlit breast
    # Folded wing feather barring speckles
    for wx, wy in [(10, 9), (11, 11), (15, 9), (16, 11), (14, 12), (11, 13)]:
        c.px(wx, wy, cwh[2])
    # Round snowy head (y=3..8)
    c.ellipse(13.0, 5.8, 3.8, 3.0, cwh[0])
    c.ellipse(13.0, 5.8, 3.0, 2.3, wht[6])
    c.hline(11, 15, 4, wht[6])
    # Golden-amber owl eyes + dark pupils + hooked beak
    c.px(11, 6, yel[4])
    c.px(12, 6, dkw[0])
    c.px(14, 6, yel[4])
    c.px(15, 6, dkw[0])
    c.px(13, 7, org[2])  # beak
    # Talons gripping branch
    c.px(11, 15, yel[3])
    c.px(12, 15, org[3])
    c.px(14, 15, yel[3])
    c.px(15, 15, org[3])

    # --- Branch 2: Upper-right perch branch (x=26..43, y=19..22) ---
    c.hline(26, 42, 19, dkw[2])
    c.hline(26, 43, 20, ced[5])
    c.hline(26, 43, 21, wod[3])
    c.hline(26, 42, 22, dkw[1])
    c.px(43, 19, ced[4])
    c.px(44, 19, dkw[2])
    # Dangling brass ring & bell enrichment toy under right branch tip (x=39..42, y=22..29)
    c.vline(40, 22, 24, yel[3])
    c.frame(39, 25, 42, 28, yel[4])
    c.px(39, 25, yel[5])
    c.px(42, 28, yel[2])
    c.px(40, 29, org[4])

    # --- Owl 2: Tawny Great Horned Owl on upper-right branch (x=29..38, y=7..20) ---
    # Tail feathers behind branch
    c.rect(33, 21, 36, 24, cha[2])
    c.vline(34, 21, 23, cha[4])
    # Body
    c.ellipse(33.5, 15.2, 4.6, 5.0, cha[1])
    c.ellipse(33.5, 15.2, 3.8, 4.2, cha[4])
    # Cream streaked breast & dark brown folded wings
    c.ellipse(33.2, 15.5, 2.3, 3.2, cre[4])
    for bx, by in [(32, 14), (34, 15), (33, 17), (32, 18)]:
        c.px(bx, by, cha[3])
    c.vline(30, 13, 18, cha[3])
    c.vline(37, 13, 18, cha[2])
    # Horned head with iconic ear tufts (y=7..12)
    c.ellipse(33.5, 10.2, 3.9, 2.9, cha[1])
    c.ellipse(33.5, 10.3, 3.1, 2.2, cha[5])
    # Ear tufts
    c.px(30, 7, cha[1])
    c.px(30, 8, cha[4])
    c.px(31, 8, cha[5])
    c.px(37, 7, cha[1])
    c.px(37, 8, cha[3])
    c.px(36, 8, cha[4])
    # Heart-shaped cream facial disc + glowing orange eyes
    c.rect(31, 9, 32, 11, cre[5])
    c.rect(35, 9, 36, 11, cre[5])
    c.px(31, 10, org[4])
    c.px(32, 10, dkw[0])
    c.px(35, 10, org[4])
    c.px(36, 10, dkw[0])
    c.px(33, 11, yel[2])
    c.px(34, 11, yel[3])
    # Talons gripping branch
    for tx in (31, 32, 35, 36):
        c.px(tx, 20, yel[4])

    # --- Branch 3: Lower-left front perch branch (x=7..21, y=28..31) ---
    c.hline(8, 21, 28, dkw[2])
    c.hline(7, 21, 29, ced[5])
    c.hline(7, 21, 30, wod[3])
    c.hline(8, 21, 31, dkw[1])

    # --- Owl 3: Compact Slate-Blue Pigmy Scops Owl (x=11..18, y=20..29) ---
    c.rect(13, 30, 15, 32, kaw[2])
    c.ellipse(14.5, 25.5, 3.6, 3.6, kaw[1])
    c.ellipse(14.5, 25.5, 2.8, 2.9, kaw[4])
    c.ellipse(14.5, 26.0, 1.8, 2.0, cre[4])
    c.px(14, 26, kaw[3])
    c.px(15, 27, kaw[3])
    # Cute oversized head
    c.ellipse(14.5, 22.0, 3.4, 2.5, kaw[1])
    c.ellipse(14.5, 22.0, 2.6, 1.9, kaw[5])
    c.px(13, 22, yel[5])
    c.px(16, 22, yel[5])
    c.px(14, 23, org[3])
    c.px(13, 29, yel[4])
    c.px(16, 29, yel[4])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-pt-cat-tower (2x3 = 32x48, Class A)
# Cozy wooden tiered cat perch with woven wicker bed and dangling yarn ball.
# ---------------------------------------------------------------------------
def make_cat_tower() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    cre = R["cream"]
    cha = R["cha"]
    pnk = R["pink"]
    mapl = R["maple"]
    red = R["red"]
    tel = R["teal"]
    mid = R["midori"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.rect(4, 44, 29, 46, asp[0])
    c.hline(5, 28, 46, asp[1])

    # --- Base plush burgundy platform & oak plinth (x=3..28, y=35..45) ---
    c.rect(3, 35, 28, 44, dkw[1])
    # 3/4 quilted velvet base top (y=36..40)
    c.rect(4, 36, 27, 40, mapl[3])
    c.hline(4, 27, 36, mapl[4])
    c.hline(4, 27, 40, pnk[3])  # front plush piping
    for qx in range(6, 26, 4):
        c.px(qx, 38, mapl[2])
        c.px(qx + 1, 37, mapl[5])
    # Carved oak base skirt (y=41..43)
    c.rect(4, 41, 27, 43, wod[3])
    c.hline(4, 27, 41, ced[5])
    c.hline(4, 27, 43, wod[1])
    # Corner bun feet
    c.rect(4, 44, 7, 45, dkw[2])
    c.px(5, 44, wod[4])
    c.rect(24, 44, 27, 45, dkw[2])
    c.px(25, 44, wod[4])

    # --- Right-side cozy wooden cat cubby house (x=14..27, y=24..40) ---
    c.rect(14, 24, 27, 40, dkw[1])
    # 3/4 teal velvet padded roof deck on cubby (y=24..28)
    c.rect(15, 25, 26, 28, tel[3])
    c.hline(15, 26, 25, tel[4])
    c.hline(15, 26, 28, tel[5])  # sunlit front cushion lip
    c.hline(15, 26, 29, dkw[1])
    # Warm cedar cubby front wall (y=30..39)
    c.rect(15, 30, 26, 39, ced[3])
    c.vline(15, 30, 39, ced[4])
    c.vline(26, 30, 39, wod[2])
    # Arched cat doorway revealing shadowed interior & cream cushion
    c.rect(18, 33, 23, 39, dkw[0])
    c.hline(19, 22, 32, dkw[0])
    c.hline(18, 23, 31, wod[2])  # arch trim
    # Plush cream pillow glimpsed inside cubby floor
    c.hline(18, 23, 38, cre[4])
    c.hline(19, 22, 37, cre[5])
    c.hline(18, 23, 39, cre[2])

    # --- Left tall sisal-wrapped scratching post (x=7..11, y=13..39) ---
    c.rect(7, 13, 11, 39, strw[0])
    for sy in range(14, 39):
        if sy % 2 == 0:
            c.px(8, sy, strw[5])
            c.px(9, sy, strw[4])
            c.px(10, sy, strw[2])
        else:
            c.px(8, sy, strw[3])
            c.px(9, sy, strw[2])
            c.px(10, sy, strw[1])
    # Wooden collar rings at base & top of post
    c.hline(6, 12, 38, wod[4])
    c.hline(6, 12, 39, dkw[2])

    # --- Mid-left cantilevered velvet stepping perch (x=2..13, y=21..25) ---
    c.rect(2, 21, 13, 25, dkw[1])
    c.rect(3, 22, 12, 23, mid[4])
    c.hline(3, 12, 22, mid[5])
    c.hline(3, 12, 24, ced[5])
    # Angled wooden brace under mid perch
    c.line(5, 26, 7, 29, wod[3])
    c.line(6, 26, 7, 28, ced[4])

    # --- Right shorter wooden support pillar to top basket (x=18..21, y=14..25) ---
    c.rect(18, 14, 21, 25, dkw[1])
    for sy in range(15, 25):
        c.px(19, sy, strw[4] if sy % 2 == 0 else strw[3])
        c.px(20, sy, strw[2] if sy % 2 == 0 else strw[1])

    # --- Dangling enchanted magenta yarn ball toy (x=22..27, y=14..22) ---
    c.vline(24, 14, 18, cre[4])
    c.ellipse(24.0, 20.2, 2.5, 2.4, mapl[1])
    c.ellipse(24.0, 20.2, 1.9, 1.8, pnk[3])
    c.px(23, 19, pnk[5])
    c.px(24, 19, pnk[4])
    c.px(25, 20, red[3])
    c.px(23, 21, red[4])
    # Loose trailing thread curl
    c.px(26, 22, pnk[3])
    c.px(27, 23, pnk[4])

    # --- Crowning woven wicker basket bed at top (x=4..25, y=3..14) ---
    # Basket front woven wall (y=7..14)
    c.ellipse(14.5, 10.5, 10.5, 4.2, cha[1])
    c.rect(5, 8, 24, 13, cha[3])
    c.hline(7, 22, 14, cha[1])
    # Basketweave crisscross lattice texture across front wall
    for wy in range(8, 14):
        for wx in range(5, 25):
            if c.get_a(wx, wy) == 255:
                if (wx + wy) % 2 == 0:
                    col = ced[5] if wx < 16 else ced[4]
                else:
                    col = strw[2] if wx < 16 else cha[2]
                if wx in (5, 24) or wy == 13:
                    col = cha[1]
                c.px(wx, wy, col)

    # 3/4 Top braided wicker rim & cozy quilted cushion interior (y=3..9)
    c.ellipse(14.5, 6.2, 10.5, 3.4, cha[1])
    c.ellipse(14.5, 6.2, 9.6, 2.8, ced[5])
    # Braided rim notches
    for rx in range(6, 24, 2):
        c.px(rx, 4, strw[4])
        c.px(rx + 1, 8, ced[6])
    # Soft quilted cream-and-rose fleece cushion nestled inside basket
    c.ellipse(14.5, 6.3, 8.0, 2.0, cre[4])
    c.ellipse(14.0, 6.1, 6.8, 1.5, cre[6])
    c.px(11, 6, pnk[4])
    c.px(14, 6, pnk[3])
    c.px(17, 6, pnk[4])
    # Brass star charm pinned to front of basket
    c.px(14, 10, yel[5])
    c.px(15, 10, yel[4])
    c.px(14, 11, yel[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-pt-toad-tank (3x2 = 48x32, Class A)
# Timber stand supporting mossy glass terrariums with lily pads and glowing salamanders.
# ---------------------------------------------------------------------------
def make_toad_tank() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    gls = R["glass"]
    wht = R["white"]
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    tel = R["teal"]
    pnk = R["pink"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    roo = R["rooftile"]
    brk = R["brick"]
    stn = R["stone"]
    kur = R["kuro"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 45, 30, asp[0])
    c.hline(5, 44, 31, asp[1])

    # --- Sturdy dark-oak timber stand (x=2..45, y=15..29) ---
    # Back shadow & lower shelf space (y=19..27)
    c.rect(4, 19, 43, 26, dkw[0])
    # Lower slatted wooden storage shelf (y=25..27)
    c.hline(4, 43, 25, wod[4])
    c.hline(4, 43, 26, wod[2])
    c.hline(4, 43, 27, dkw[1])

    # Props stored on lower shelf:
    # 1) Brass plant mister bottle (x=8..12, y=20..25)
    c.rect(9, 22, 11, 25, yel[3])
    c.vline(9, 22, 25, yel[5])
    c.px(10, 21, yel[4])
    c.px(11, 21, yel[5])  # nozzle
    c.px(8, 22, yel[3])   # handle
    # 2) Glass jar of damp sphagnum moss (x=15..20, y=20..25)
    c.rect(15, 21, 20, 25, gls[2])
    c.rect(16, 22, 19, 24, mos[3])
    c.px(16, 22, mos[5])
    c.px(16, 21, gls[6])
    c.hline(16, 19, 20, ced[4])  # cork lid
    # 3) Terracotta cricket/worm feeder box (x=29..38, y=21..25)
    c.rect(29, 21, 38, 25, brk[2])
    c.rect(30, 22, 37, 24, brk[4])
    c.hline(30, 37, 21, brk[5])
    c.px(33, 23, dkw[1])
    c.px(34, 23, dkw[1])

    # Four heavy timber legs & front apron rail
    for lx in (3, 42):
        c.rect(lx, 17, lx + 2, 29, dkw[1])
        c.vline(lx + 1, 18, 28, wod[4])
    c.rect(22, 18, 25, 28, dkw[1])
    c.vline(23, 18, 27, wod[3])
    # Tabletop 3/4 oak slab (x=2..45, y=15..18)
    c.rect(2, 15, 45, 18, dkw[1])
    c.hline(3, 44, 15, ced[4])
    c.hline(3, 44, 16, ced[5])  # sunlit front tabletop bevel
    c.hline(3, 44, 17, wod[3])

    # ===================================================================
    # LEFT TERRARIUM: Mossy Magical Toad & Lily-Pad Vivarium (x=3..23, y=2..16)
    # ===================================================================
    c.rect(3, 2, 23, 16, kur[1])
    # 3/4 Brass & screen mesh ventilated top lid (y=2..6)
    c.rect(4, 3, 22, 5, gls[2])
    for mx in range(5, 22, 2):
        c.px(mx, 3, gls[4])
        c.px(mx + 1, 4, gls[3])
    c.frame(3, 2, 23, 6, yel[3])
    c.hline(4, 22, 2, yel[4])
    c.hline(4, 22, 6, yel[5])  # bright brass front upper rim
    c.px(13, 2, yel[5])        # top lid handle knob

    # Interior backdrop & pond/moss habitat (x=4..22, y=7..15)
    c.rect(4, 7, 22, 15, gls[1])
    # Lush mossy rock bank on left (x=4..13, y=10..15)
    c.rect(4, 11, 13, 15, mos[2])
    c.hline(5, 12, 11, mos[4])
    c.px(6, 10, fol[4])
    c.px(7, 10, mos[5])
    c.px(5, 12, fol[3])
    c.rect(7, 12, 12, 14, stn[3])  # flat basking stone
    c.hline(8, 11, 12, stn[5])

    # Plump Magical Toad perched on stone (x=7..12, y=8..12)
    c.rect(8, 9, 11, 11, mid[3])
    c.px(7, 10, mid[2])
    c.px(12, 10, mid[2])
    c.px(9, 8, mid[5])
    c.px(10, 8, mos[5])
    c.px(11, 8, yel[5])   # golden toad eye
    c.px(10, 10, cre[5])  # puffed vocal throat
    c.px(11, 10, cre[4])
    c.px(8, 10, pnk[4])   # magical purple/pink wart spot

    # Shallow teal pond on right with floating lily pads (x=13..22, y=11..15)
    c.rect(13, 11, 22, 15, tel[2])
    c.hline(14, 21, 11, tel[4])
    c.hline(14, 21, 12, tel[3])
    # Lily pad 1 + pink lotus bud
    c.hline(15, 17, 12, fol[5])
    c.hline(15, 17, 13, fol[4])
    c.px(16, 11, pnk[5])
    # Lily pad 2
    c.hline(19, 21, 13, fol[5])
    c.px(20, 14, fol[3])

    # Brass corner posts, base trim & diagonal white glass shine
    c.vline(3, 6, 16, yel[4])
    c.vline(23, 6, 16, yel[2])
    c.hline(3, 23, 15, yel[4])
    c.hline(3, 23, 16, kur[1])
    c.line(5, 8, 7, 10, gls[6])
    c.px(6, 8, wht[6])
    c.line(20, 8, 21, 9, gls[5])

    # ===================================================================
    # RIGHT TERRARIUM: Volcanic Glowing Fire-Salamander Tank (x=25..44, y=3..16)
    # ===================================================================
    c.rect(25, 3, 44, 16, kur[1])
    # 3/4 Burnished copper hood & vent mesh (y=3..6)
    c.rect(26, 4, 43, 5, asp[1])
    for mx in range(27, 43, 2):
        c.px(mx, 4, org[3])  # warm ember glow seen through top mesh
    c.frame(25, 3, 44, 6, roo[3])
    c.hline(26, 43, 3, roo[5])
    c.hline(26, 43, 6, roo[6])  # copper front rim glint
    c.px(34, 2, roo[4])
    c.px(35, 2, roo[5])

    # Dark basalt interior with glowing ember bed (x=26..43, y=7..15)
    c.rect(26, 7, 43, 15, asp[0])
    c.rect(26, 12, 43, 14, kur[1])
    # Charred driftwood log & glowing coals
    c.line(27, 13, 34, 10, dkw[3])
    c.line(28, 13, 35, 10, dkw[2])
    for ex, ey, ec in [
        (28, 14, red[3]), (29, 14, org[4]), (33, 14, red[4]), (34, 13, yel[4]),
        (38, 14, org[3]), (40, 14, red[3]), (41, 13, org[4]),
    ]:
        c.px(ex, ey, ec)

    # Glowing Fire Salamander 1 basking on driftwood (x=29..35, y=9..12)
    c.px(29, 12, red[4])   # curled glowing tail
    c.px(30, 11, org[4])
    c.px(31, 10, org[5])
    c.px(32, 10, yel[5])   # bright flame spine
    c.px(33, 9, org[5])
    c.px(34, 9, yel[5])    # head
    c.px(31, 11, org[3])   # tiny front/back legs
    c.px(33, 10, org[3])

    # Glowing Fire Salamander 2 on right rock (x=37..42, y=10..13)
    c.rect(37, 12, 42, 13, kur[2])
    c.px(38, 11, yel[5])
    c.px(39, 11, org[5])
    c.px(40, 11, org[4])
    c.px(41, 12, red[4])

    # Copper corner mullions & crisp glass reflection
    c.vline(25, 6, 16, roo[5])
    c.vline(44, 6, 16, roo[2])
    c.hline(25, 44, 15, roo[4])
    c.hline(25, 44, 16, kur[1])
    c.line(27, 8, 29, 10, gls[6])
    c.px(27, 8, wht[6])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-pt-feed-sacks (2x2 = 32x32, Class A)
# Tied burlap sacks labeled with owl feed, dried beetles, and botanical seeds.
# ---------------------------------------------------------------------------
def make_feed_sacks() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    strw = R["straw"]
    ear = R["earth"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    yel = R["yellow"]
    fol = R["foliage"]
    tel = R["teal"]
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.5, 27.5, 13.5, 3.2, asp[0])
    c.ellipse(17.5, 28.0, 12.0, 2.5, asp[1])

    # ===================================================================
    # 1) Rear-Left Tall Tied Burlap Sack — Owl Pellet Feed (x=2..17, y=2..26)
    # ===================================================================
    # Plump organic sack body (y=8..26)
    c.ellipse(9.5, 17.5, 7.5, 8.8, wod[1])
    c.ellipse(9.5, 17.5, 6.7, 8.0, ear[2])
    c.ellipse(8.8, 16.8, 5.4, 6.8, strw[3])
    c.ellipse(7.8, 15.5, 3.8, 5.2, strw[4])
    # Coarse burlap cross-weave & wrinkle folds
    for by in range(10, 25, 2):
        for bx in range(4, 15, 2):
            if c.get_a(bx, by) == 255 and bx < 14:
                c.px(bx, by, strw[2] if (bx + by) % 4 == 0 else ear[3])
    c.line(5, 9, 7, 12, wod[2])
    c.line(13, 9, 11, 12, wod[2])

    # Flared pleated top ruffle above rope tie (x=5..14, y=2..6)
    c.ellipse(9.5, 4.5, 4.6, 2.3, wod[1])
    c.ellipse(9.5, 4.5, 3.8, 1.7, strw[4])
    c.px(7, 3, strw[5])
    c.px(9, 4, yel[4])   # glimpse of golden owl pellets inside neck
    c.px(10, 4, yel[5])
    c.px(12, 3, strw[3])
    # Crimson twine neck cinch (y=7..8)
    c.hline(6, 13, 7, red[3])
    c.hline(7, 12, 8, red[2])
    c.px(7, 7, red[5])
    c.px(13, 8, red[4])  # dangling knot tail
    c.px(14, 9, red[3])

    # Stitched parchment label patch with mini owl icon (x=6..12, y=13..18)
    c.rect(6, 13, 12, 18, cre[5])
    c.frame(6, 13, 12, 18, ear[1])
    c.px(6, 13, strw[3])
    c.px(12, 13, strw[3])
    # Tiny dark-ink owl glyph on label
    c.px(8, 15, ink[1])
    c.px(10, 15, ink[1])
    c.hline(8, 10, 16, ink[2])
    c.px(9, 17, ink[1])

    # ===================================================================
    # 2) Rear-Right Rolled-Cuff Open Sack — Dried Beetles & Berries (x=15..29, y=7..25)
    # ===================================================================
    c.ellipse(22.0, 17.5, 7.2, 7.6, dkw[1])
    c.ellipse(22.0, 17.5, 6.4, 6.8, ear[1])
    c.ellipse(21.4, 17.0, 5.2, 5.6, ear[3])
    c.ellipse(20.5, 16.2, 3.6, 4.2, ear[4])
    # Stitched side seam
    for sy in range(14, 23, 2):
        c.px(26, sy, wod[1])
        c.px(25, sy + 1, strw[4])

    # 3/4 Rolled burlap cuff collar at top (x=16..28, y=7..13)
    c.ellipse(22.0, 10.2, 6.4, 3.2, wod[1])
    c.ellipse(22.0, 10.2, 5.6, 2.5, kin[3])
    c.hline(17, 27, 12, kin[4])
    # Mound of glossy iridescent dried beetles & crimson berries inside open cuff
    c.ellipse(22.0, 9.8, 4.3, 1.7, kur[1])
    for bx, by, bc in [
        (19, 9, kur[3]), (20, 9, tel[4]), (21, 10, red[4]), (22, 9, tel[5]),
        (23, 10, kur[2]), (24, 9, red[5]), (25, 10, tel[3]), (21, 8, kur[4]),
    ]:
        c.px(bx, by, bc)

    # ===================================================================
    # 3) Front-Center Botanical Seed Pouches & Wooden Scoop (x=8..27, y=15..29)
    # ===================================================================
    c.ellipse(15.5, 23.0, 6.2, 5.8, wod[1])
    c.ellipse(15.5, 23.0, 5.4, 5.0, strw[3])
    c.ellipse(14.8, 22.4, 4.1, 3.8, strw[4])
    c.ellipse(14.0, 21.6, 2.5, 2.4, strw[5])
    # Tied top tuft & green herbal twine
    c.rect(13, 15, 17, 17, strw[4])
    c.px(14, 14, strw[5])
    c.px(16, 14, strw[3])
    c.hline(13, 17, 17, fol[3])
    c.px(14, 17, fol[5])
    # Green botanical sprout stencil on front pouch
    c.rect(13, 20, 17, 24, cre[5])
    c.px(15, 21, fol[4])
    c.px(14, 22, fol[5])
    c.px(15, 22, fol[3])
    c.px(16, 22, fol[4])
    c.px(15, 23, fol[2])

    # Carved cedar grain scoop resting at bottom-right (x=21..28, y=24..28)
    c.ellipse(24.0, 26.2, 3.2, 2.0, wod[1])
    c.ellipse(24.0, 26.0, 2.4, 1.4, ced[5])
    c.px(23, 26, yel[4])  # seeds in scoop
    c.px(24, 26, yel[5])
    c.line(26, 26, 28, 27, wod[4])  # wooden handle
    c.px(28, 28, dkw[2])

    # Spilled golden seeds on floor at bottom-left (x=5..9, y=26..28)
    for sx, sy, sc in [(5, 27, yel[4]), (7, 28, yel[5]), (8, 27, strw[5]), (6, 28, strw[3])]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-pt-cage-wall (3x3 = 48x48, Class A)
# Wooden pet-shop rack stocked with domed brass cages, wicker carriers, and leather harnesses.
# ---------------------------------------------------------------------------
def make_cage_wall() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    yel = R["yellow"]
    org = R["orange"]
    roo = R["rooftile"]
    stl = R["steel"]
    cha = R["cha"]
    brk = R["brick"]
    red = R["red"]
    tel = R["teal"]
    blu = R["blue"]
    kur = R["kuro"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 45, 46, asp[0])
    c.hline(5, 44, 47, asp[1])

    # ===================================================================
    # Timber Shop Shelving Rack (x=3..44, y=10..45)
    # ===================================================================
    c.rect(3, 10, 44, 44, dkw[1])
    # 3/4 Top cornice deck (x=3..44, y=10..14) where three domed cages sit!
    c.rect(4, 11, 43, 13, ced[4])
    c.hline(4, 43, 11, ced[3])
    c.hline(4, 43, 13, ced[6])  # crisp front cornice edge
    c.hline(4, 43, 14, dkw[0])

    # Dark vertical tongue-and-groove back paneling (x=6..41, y=15..41)
    c.rect(6, 15, 41, 41, dkw[2])
    for px in range(9, 41, 4):
        c.vline(px, 15, 41, dkw[1])
        c.vline(px + 1, 15, 41, dkw[3])

    # Left & right heavy oak uprights + decorative carved brackets
    for ux in (3, 42):
        c.rect(ux, 11, ux + 2, 45, dkw[1])
        c.vline(ux + 1, 12, 44, wod[4])
    c.px(6, 15, wod[4])
    c.px(41, 15, wod[3])

    # ===================================================================
    # TOP TIER: Three Ornate Domed Birdcages atop the 3/4 Cornice (y=1..12)
    # ===================================================================
    # 1) Left Tall Domed Brass Owl/Bird Cage (x=6..16, y=1..12)
    c.px(11, 1, yel[5])  # top hanging ring finial
    c.hline(10, 12, 2, yel[4])
    c.ellipse(11.0, 6.5, 4.8, 4.2, yel[1])
    c.rect(7, 6, 15, 11, dkw[1])
    # Vertical gleaming brass wire bars
    for bx in (7, 9, 11, 13, 15):
        col = yel[5] if bx <= 11 else yel[3]
        c.vline(bx, 5 if bx in (7, 15) else 3, 10, col)
    c.hline(7, 15, 7, yel[4])   # horizontal brass ring band
    c.px(11, 7, cre[5])         # tiny wooden perch swing inside
    # 3/4 Circular brass tray base
    c.hline(6, 16, 11, roo[5])
    c.hline(7, 15, 12, roo[3])

    # 2) Center Bell-Domed Copper Aviary Cage with Blue Songbird (x=19..29, y=2..12)
    c.px(24, 2, org[5])
    c.hline(22, 26, 3, roo[5])
    c.rect(20, 5, 28, 11, dkw[1])
    c.hline(21, 27, 4, roo[4])
    for bx in (20, 22, 24, 26, 28):
        c.vline(bx, 5, 10, org[5] if bx <= 24 else roo[4])
    # Tiny magical blue bird perched inside
    c.px(23, 8, blu[5])
    c.px(24, 8, blu[4])
    c.px(25, 9, blu[3])
    c.hline(19, 29, 11, roo[6])
    c.hline(20, 28, 12, roo[3])

    # 3) Right Compact Silver-Wire Dome Cage (x=32..41, y=3..12)
    c.px(36, 3, stl[6])
    c.px(37, 3, stl[5])
    c.rect(33, 5, 40, 11, kur[1])
    c.hline(34, 39, 4, stl[5])
    for bx in (33, 35, 37, 39, 40):
        c.vline(bx, 5, 10, stl[6] if bx <= 36 else stl[4])
    c.hline(32, 41, 11, tel[4])
    c.hline(33, 40, 12, tel[2])

    # ===================================================================
    # MIDDLE SHELF: Wicker Pet Carriers & Hanging Leather Harnesses (y=15..28)
    # ===================================================================
    # Middle shelf plank (y=26..28)
    c.hline(6, 41, 26, ced[5])
    c.hline(6, 41, 27, wod[3])
    c.hline(6, 41, 28, dkw[0])

    # Wicker Carrier 1 (x=7..18, y=16..25): arched willow carrier with iron grate door
    c.rect(7, 17, 18, 25, cha[1])
    c.hline(8, 17, 16, strw[4])
    c.rect(8, 17, 17, 24, ced[4])
    # Woven wicker texture
    for wy in range(17, 25):
        for wx in range(8, 18):
            c.px(wx, wy, strw[4] if (wx + wy) % 2 == 0 else ced[3])
    # Iron lattice front door & top leather handle
    c.rect(10, 19, 15, 24, kur[1])
    for gx in (11, 13, 14):
        c.vline(gx, 19, 24, stl[4])
    c.hline(10, 15, 21, stl[5])
    c.hline(11, 14, 15, cha[4])  # handle
    c.vline(9, 17, 24, cha[2])   # leather buckle strap
    c.px(9, 21, yel[5])

    # Wicker Carrier 2 (x=20..30, y=17..25): compact oval Kneazle basket carrier
    c.rect(20, 18, 30, 25, cha[1])
    c.hline(21, 29, 17, ced[5])
    for wy in range(18, 25):
        for wx in range(21, 30):
            c.px(wx, wy, ced[5] if (wx + wy) % 2 == 0 else cha[3])
    c.rect(23, 20, 27, 24, kur[1])
    c.vline(24, 20, 24, yel[4])
    c.vline(26, 20, 24, yel[3])
    c.hline(23, 27, 22, yel[4])

    # Hanging Leather Owl/Cat Harnesses & Brass Bells on right pegs (x=32..40, y=16..25)
    for hx, col_hi, col_lo in [(33, brk[5], brk[3]), (38, cha[5], cha[3])]:
        c.px(hx + 1, 16, yel[5])  # brass wall peg
        c.vline(hx, 17, 23, col_hi)
        c.vline(hx + 2, 17, 23, col_lo)
        c.hline(hx, hx + 2, 19, col_hi)
        c.hline(hx, hx + 2, 22, col_lo)
        c.px(hx + 1, 19, yel[5])  # brass buckle
        c.px(hx + 1, 24, yel[4])  # dangling bell

    # ===================================================================
    # LOWER SHELF: Floor Brass Cage, Rolled Mats & Slatted Travel Crate (y=29..44)
    # ===================================================================
    # Base plinth (y=41..44)
    c.hline(6, 41, 41, ced[5])
    c.rect(6, 42, 41, 43, wod[2])
    c.hline(6, 41, 44, dkw[1])

    # 1) Arched brass cage on lower left (x=7..16, y=30..40)
    c.hline(9, 14, 30, yel[4])
    c.rect(8, 31, 15, 40, dkw[0])
    for bx in (8, 10, 12, 14, 15):
        c.vline(bx, 31, 39, yel[5] if bx <= 12 else yel[3])
    c.hline(7, 16, 40, roo[4])

    # 2) Rolled crimson & teal felt pet mats + coiled leather leash (x=18..28, y=33..40)
    c.rect(18, 35, 22, 40, red[3])
    c.hline(18, 22, 35, red[5])
    c.px(20, 36, cre[5])
    c.rect(23, 34, 27, 40, tel[3])
    c.hline(23, 27, 34, tel[5])
    c.hline(19, 26, 33, cha[4])  # coiled leather lead on top
    c.px(22, 33, yel[5])

    # 3) Slatted wooden creature shipping crate on lower right (x=30..40, y=31..40)
    c.rect(30, 31, 40, 40, dkw[1])
    c.hline(31, 39, 31, ced[5])
    c.rect(31, 32, 39, 39, wod[4])
    for sy in (34, 36, 38):
        c.hline(32, 38, sy, dkw[0])  # air slats
    c.px(34, 35, yel[5])             # glowing eyes peeking inside crate!
    c.px(36, 35, yel[5])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-pt-apoth-bin (3x2 = 48x32, Class A)
# Slanted wooden apothecary bin filled with dried star anise, roots, crystals, and beetle eyes.
# ---------------------------------------------------------------------------
def make_apoth_bin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    soi = R["soil"]
    cre = R["cream"]
    cha = R["cha"]
    aka = R["aka"]
    pnk = R["pink"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    nav = R["navy"]
    fol = R["foliage"]
    stn = R["stone"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 45, 30, asp[0])
    c.hline(5, 44, 31, asp[1])

    # Main mahogany/oak cabinet silhouette (x=2..45, y=4..29)
    c.rect(2, 4, 45, 28, dkw[1])

    # --- Upper flat 3/4 sorting ledge (x=2..45, y=4..7) ---
    c.rect(3, 5, 44, 6, wod[4])
    c.hline(3, 44, 4, wod[3])
    c.hline(3, 44, 7, ced[5])  # front lip of top ledge

    # Small apothecary tools resting on top ledge (y=1..6):
    # Stone mini-mortar on left (x=7..12, y=2..5)
    c.rect(7, 3, 12, 5, stn[2])
    c.hline(8, 11, 3, stn[5])
    c.px(11, 1, stn[5])  # pestle tip
    c.px(10, 2, stn[4])
    # Corked pink potion sample vial in middle (x=22..25, y=1..5)
    c.px(23, 1, ced[5])
    c.px(24, 1, ced[4])
    c.rect(22, 2, 25, 5, gls[4])
    c.rect(23, 3, 24, 5, pnk[4])
    c.px(22, 3, wht[6])
    # Brass measuring scoop on right (x=36..41, y=3..5)
    c.rect(36, 3, 39, 5, yel[4])
    c.px(36, 3, yel[5])
    c.hline(40, 41, 4, wod[5])

    # --- Slanted 3/4 4-Compartment Open Ingredient Troughs (x=3..44, y=8..18) ---
    c.rect(3, 8, 44, 18, dkw[0])
    # Side & interior slanted wooden dividers at x=3, 13, 24, 34, 44
    for dx in (3, 13, 24, 34, 44):
        c.vline(dx, 8, 18, ced[4] if dx < 44 else wod[2])
        if dx not in (3, 44):
            c.vline(dx + 1, 8, 18, dkw[2])

    # Compartment 1 (x=4..12, y=8..17): Dried Star Anise & Cinnamon Pods
    c.rect(4, 9, 12, 17, cha[2])
    for ax, ay, ac in [
        (5, 10, aka[4]), (6, 9, cha[5]), (6, 10, cre[4]), (7, 10, aka[3]),
        (9, 10, cha[4]), (10, 11, aka[5]), (10, 10, cha[6]), (11, 12, cha[3]),
        (5, 13, cha[5]), (6, 14, aka[4]), (7, 13, cre[5]), (8, 14, cha[4]),
        (10, 14, aka[4]), (11, 15, cha[5]), (6, 16, cha[6]), (9, 16, aka[5]),
    ]:
        c.px(ax, ay, ac)

    # Compartment 2 (x=15..23, y=8..17): Gnarled Mandrake & Ginseng Roots
    c.rect(15, 9, 23, 17, soi[1])
    # Twisted pale root tubers + tiny green mandrake leaf tuft
    c.line(16, 11, 19, 16, strw[4])
    c.line(17, 10, 20, 15, cre[4])
    c.line(20, 10, 22, 16, strw[5])
    c.line(16, 15, 21, 12, cre[3])
    c.px(17, 9, fol[4])
    c.px(18, 9, fol[5])
    c.px(21, 9, fol[4])
    c.px(18, 13, soi[3])
    c.px(22, 14, strw[3])

    # Compartment 3 (x=26..33, y=8..17): Faceted Amethyst & Moon-Quartz Crystals
    c.rect(26, 9, 33, 17, pnk[0])
    # Crystal clusters jutting upward
    c.line(27, 15, 28, 9, pnk[4])
    c.vline(29, 10, 16, pnk[5])
    c.line(30, 16, 32, 10, gls[5])
    c.vline(31, 11, 16, pnk[3])
    for cx, cy, cc in [
        (28, 9, wht[6]), (29, 10, pnk[5]), (32, 10, wht[6]), (27, 12, gls[6]),
        (30, 13, pnk[5]), (32, 14, gls[4]), (28, 16, pnk[4]), (31, 16, gls[5]),
    ]:
        c.px(cx, cy, cc)

    # Compartment 4 (x=36..43, y=8..17): Glossy Black Beetle Eyes & Night-Berries
    c.rect(36, 9, 43, 17, kur[0])
    for bx in range(36, 43, 2):
        for by in range(10, 17, 2):
            c.px(bx, by, nav[2])
            c.px(bx + 1, by, kur[2])
            c.px(bx, by + 1, kur[1])
            if (bx + by) % 4 == 0:
                c.px(bx, by, cwh[5])  # sharp specular glint on glossy beetle eyes!
            else:
                c.px(bx + 1, by + 1, nav[4])

    # Front bin lip rail & 4 parchment label plates (y=18..19)
    c.hline(3, 44, 18, ced[5])
    c.hline(3, 44, 19, wod[2])
    for lx in (6, 17, 28, 38):
        c.hline(lx, lx + 3, 18, cre[5])
        c.px(lx + 1, 18, dkw[2])

    # --- Lower 2x3 Apothecary Pull-Drawers (x=3..44, y=20..27) ---
    drawer_xs = [(4, 16), (18, 29), (31, 43)]
    drawer_ys = [(20, 23), (24, 27)]
    for x0, x1 in drawer_xs:
        for y0, y1 in drawer_ys:
            c.rect(x0, y0, x1, y1, wod[3])
            c.hline(x0, x1, y0, ced[4])
            c.hline(x0, x1, y1, dkw[2])
            mx = (x0 + x1) // 2
            c.px(mx - 2, y0 + 1, cre[5])  # tiny index card frame
            c.px(mx - 1, y0 + 1, cre[4])
            c.px(mx + 1, y0 + 1, yel[5])  # brass drawer pull
            c.px(mx + 2, y0 + 1, yel[3])

    # Carved bracket feet at y=28..29
    c.rect(3, 28, 7, 29, dkw[1])
    c.px(4, 28, wod[3])
    c.rect(40, 28, 44, 29, dkw[1])
    c.px(41, 28, wod[3])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-pt-scale-cnt (3x2 = 48x32, Class A)
# Dark oak apothecary shop counter with hanging balance scale, glass jars, and mortar.
# ---------------------------------------------------------------------------
def make_scale_cnt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    strw = R["straw"]
    gls = R["glass"]
    wht = R["white"]
    fol = R["foliage"]
    blu = R["blue"]
    stn = R["stone"]
    pnk = R["pink"]
    cre = R["cream"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 45, 30, asp[0])
    c.hline(4, 44, 31, asp[1])

    # --- Dark Oak Apothecary Counter Body (x=2..45, y=8..29) ---
    c.rect(2, 8, 45, 28, dkw[0])

    # 3/4 Wide Planked Oak Tabletop (x=2..45, y=8..15 -> 8px deep 3/4 top!)
    c.rect(3, 9, 44, 14, dkw[4])
    c.hline(3, 44, 8, dkw[2])
    c.hline(3, 44, 11, dkw[3])  # horizontal plank seam
    c.hline(3, 44, 12, wod[4])
    c.hline(3, 44, 15, ced[5])  # sunlit front bullnose edge
    c.hline(3, 44, 16, dkw[0])  # overhang shadow

    # Front Elevation: Three Recessed Gothic-Arched Dark Oak Panels (y=17..28)
    c.rect(3, 17, 44, 27, dkw[2])
    for px0, px1 in [(5, 15), (18, 29), (32, 42)]:
        c.rect(px0, 18, px1, 26, dkw[1])
        c.hline(px0 + 1, px1 - 1, 18, dkw[0])
        c.rect(px0 + 1, 19, px1 - 1, 25, dkw[3])
        c.hline(px0 + 2, px1 - 2, 19, wod[3])  # top inner arch highlight
        c.vline(px0 + 1, 19, 25, dkw[4])
    # Brass corner reinforcement brackets & base plinth
    for bx in (4, 43):
        c.px(bx, 17, yel[4])
        c.px(bx, 26, yel[3])
    c.hline(3, 44, 27, dkw[4])
    c.hline(3, 44, 28, dkw[1])

    # ===================================================================
    # COUNTERTOP PROPS (y=1..14)
    # ===================================================================
    # 1) Left Trio of Corked Glass Specimen Jars (x=5..16, y=3..13)
    # Tall Jar A (pickled emerald herbs, x=5..9, y=3..12)
    c.hline(6, 8, 3, ced[5])  # cork stopper
    c.rect(5, 4, 9, 12, gls[2])
    c.rect(6, 6, 8, 11, fol[3])
    c.px(6, 7, fol[5])
    c.px(7, 9, fol[4])
    c.vline(5, 5, 11, gls[5])
    c.px(6, 5, wht[6])

    # Medium Jar B (glowing amber resin, x=10..13, y=5..13)
    c.hline(11, 12, 5, ced[4])
    c.rect(10, 6, 13, 13, gls[2])
    c.rect(11, 8, 12, 12, org[4])
    c.px(11, 8, yel[5])
    c.px(10, 7, gls[6])

    # Small Jar C (luminous cobalt powder, x=14..16, y=7..13)
    c.px(15, 7, ced[5])
    c.rect(14, 8, 16, 13, gls[3])
    c.rect(14, 10, 16, 12, blu[4])
    c.px(14, 9, wht[6])
    c.px(15, 10, blu[5])

    # 2) Center Ornate Brass Hanging Balance Scale (x=18..31, y=1..14)
    # Stepped brass pedestal base on counter
    c.rect(22, 13, 27, 14, yel[2])
    c.hline(23, 26, 12, yel[4])
    c.px(23, 13, yel[5])
    # Central vertical brass column & finial (x=24..25, y=1..12)
    c.vline(24, 2, 11, yel[5])
    c.vline(25, 2, 11, yel[3])
    c.px(24, 1, yel[5])
    # Sculpted balance beam (slightly tilted under weight! x=19..30, y=3..4)
    c.hline(19, 24, 4, yel[5])
    c.hline(25, 30, 3, yel[4])
    c.px(19, 3, yel[4])
    c.px(30, 2, yel[5])

    # Left suspended weighing pan (slightly lower: y=5..11, x=17..21) with green herbs
    c.line(19, 5, 17, 9, strw[3])
    c.line(19, 5, 21, 9, strw[4])
    c.hline(17, 21, 10, yel[5])
    c.hline(18, 20, 11, yel[3])
    c.px(19, 9, fol[5])
    c.px(20, 9, fol[4])

    # Right suspended weighing pan (slightly higher: y=4..10, x=28..32) with brass weights
    c.line(30, 4, 28, 8, strw[3])
    c.line(30, 4, 32, 8, strw[4])
    c.hline(28, 32, 9, yel[5])
    c.hline(29, 31, 10, yel[3])
    c.px(30, 8, yel[5])  # tiny brass weight

    # 3) Right Granite Mortar & Pestle + Tied Kraft Paper Potion Packets (x=33..43, y=7..14)
    # Mortar & pestle (x=33..37, y=7..12)
    c.line(36, 7, 35, 9, stn[6])  # angled stone pestle
    c.ellipse(35.0, 10.5, 2.4, 1.8, stn[2])
    c.hline(34, 36, 9, stn[5])
    c.px(35, 9, pnk[4])           # crushed violet root inside mortar
    c.hline(34, 36, 12, stn[1])

    # Neat stack of folded apothecary paper dose packets tied with red string (x=38..43, y=9..14)
    c.rect(38, 10, 43, 13, cre[3])
    c.rect(38, 9, 42, 12, cre[5])
    c.hline(38, 42, 9, cre[6])
    # Red apothecary twine cross-tie
    c.hline(38, 42, 11, red[4])
    c.vline(40, 9, 13, red[4])
    c.px(40, 10, red[5])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-pt-dragon-egg (2x2 = 32x32, Class A)
# Stone hearth bowl lined with warm glowing embers cradling a speckled scaly egg.
# ---------------------------------------------------------------------------
def make_dragon_egg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    pav = R["pavement"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    dkw = R["darkwood"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    mid = R["midori"]
    mos = R["moss"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.0, 28.0, 12.5, 2.8, asp[0])
    c.ellipse(16.5, 28.5, 11.0, 2.2, asp[1])

    # --- Heavy Carved Basalt Hearth Brazier Bowl (x=3..28, y=12..29) ---
    # Three iron-shod clawed stone feet (left, center-front, right)
    for fx in (5, 14, 24):
        c.rect(fx, 25, fx + 2, 28, kur[1])
        c.px(fx, 28, kur[2])
        c.px(fx + 1, 26, ibu[4])
    c.px(15, 29, kur[1])

    # Rounded carved stone cauldron belly (y=15..26)
    c.ellipse(15.5, 20.5, 12.2, 6.2, stn[0])
    c.ellipse(15.5, 20.2, 11.3, 5.4, pav[2])
    c.ellipse(14.8, 19.8, 9.8, 4.4, pav[3])
    # Forged iron band & rivets around bowl equator (y=21..22)
    c.hline(5, 26, 21, kur[2])
    c.hline(6, 25, 22, kur[1])
    for rx in (7, 11, 15, 19, 23):
        c.px(rx, 21, ibu[5])

    # 3/4 Open Stone Hearth Rim (x=3..28, y=12..19)
    c.ellipse(15.5, 15.5, 12.5, 3.8, stn[0])
    c.ellipse(15.5, 15.5, 11.6, 3.1, stn[3])
    c.ellipse(15.5, 15.3, 10.8, 2.6, stn[4])
    # Warm upward fire reflection on inner front stone lip
    c.hline(9, 22, 18, stn[5])
    c.hline(11, 20, 17, org[3])

    # --- Cracked Charcoal & Fiery Glowing Ember Bed (x=6..25, y=13..17) ---
    c.ellipse(15.5, 15.5, 9.6, 2.2, kur[1])
    ember_pixels = [
        (7, 15, red[3]), (8, 15, org[4]), (9, 16, yel[4]), (10, 16, org[5]),
        (8, 16, dkw[1]), (11, 17, red[4]), (12, 17, yel[5]), (13, 17, org[5]),
        (15, 17, yel[5]), (17, 17, org[5]), (18, 17, yel[4]), (20, 16, org[5]),
        (21, 16, red[4]), (22, 15, yel[4]), (23, 15, org[4]), (24, 15, red[3]),
        (7, 14, org[3]), (23, 14, org[3]), (19, 17, red[4]),
    ]
    for ex, ey, ec in ember_pixels:
        c.px(ex, ey, ec)

    # --- Large Speckled Scaly Dragon Egg (x=9..22, y=2..16) ---
    # Egg ovoid silhouette (narrower crown at y=2..5, broad belly nestled into embers at y=10..16)
    for y in range(2, 17):
        t = (y - 2) / 14.0  # 0 at top crown, 1 at base
        # Tapered egg profile
        half_w = 1.6 + 5.2 * (t ** 0.58) * ((1.18 - 0.35 * t))
        cx = 15.5
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 2:
                # Material-colored dark emerald/bronze outline (warmed near bottom coals)
                col = red[1] if y >= 14 else mid[0]
            else:
                # 3D spherical lighting: top-left cool daylight + bottom fiery ember bounce light!
                nx = (x - cx) / max(half_w, 1.0)
                if y >= 14:
                    col = org[4] if abs(nx) < 0.55 else red[3]
                elif y == 13 and abs(nx) > 0.35:
                    col = org[3]
                else:
                    light = -0.55 * nx - 0.45 * (t - 0.45)
                    if light > 0.28:
                        col = mid[5]
                    elif light > 0.05:
                        col = mid[4]
                    elif light > -0.18:
                        col = mid[3]
                    else:
                        col = mid[2]
                    # Overlapping diamond dragon-scale ridge lattice!
                    if (x + y) % 3 == 0 and x0 + 1 < x < x1 - 1 and 4 <= y <= 13:
                        col = mid[1] if light <= 0.05 else mos[3]
            c.px(x, y, col)

    # Metallic golden-amber speckles & top-left crown specular gleam on dragon scales
    for sx, sy, sc in [
        (13, 4, cre[6]), (14, 4, mid[6]), (12, 6, yel[5]), (13, 6, cre[5]),
        (16, 5, mos[5]), (11, 9, yel[4]), (14, 8, yel[5]), (17, 8, org[4]),
        (13, 11, yel[5]), (16, 11, yel[4]), (19, 10, org[3]), (11, 12, org[4]),
        (15, 13, yel[4]), (18, 13, org[4]),
    ]:
        c.px(sx, sy, sc)

    # Tiny rising ember sparks in air around egg
    c.px(6, 10, org[4])
    c.px(7, 8, yel[5])
    c.px(24, 9, org[5])
    c.px(25, 7, yel[4])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-pt-herb-cart (3x2 = 48x32, Class A)
# Rustic wooden flower-and-herb cart overflowing with glowing bluebell and silver-leaf bunches.
# ---------------------------------------------------------------------------
def make_herb_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    fol = R["foliage"]
    mid = R["midori"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    pnk = R["pink"]
    brk = R["brick"]
    yel = R["yellow"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow under support leg & spoked wagon wheel
    c.rect(8, 28, 43, 30, asp[0])
    c.hline(10, 41, 31, asp[1])

    # --- Left Push Handles (x=1..7, y=13..17) ---
    # Rear handle (slightly higher in 3/4)
    c.hline(2, 7, 13, wod[4])
    c.hline(2, 7, 14, dkw[2])
    c.px(1, 13, stl[4])
    # Front handle
    c.hline(1, 7, 16, ced[5])
    c.hline(1, 7, 17, wod[2])
    c.px(1, 16, yel[4])  # brass handle cap

    # --- Rustic Slatted Cedar Cart Bed Box (x=6..44, y=10..22) ---
    c.rect(6, 10, 44, 22, dkw[1])
    # Upper 3/4 wooden rim surrounding flower bed
    c.hline(7, 43, 10, ced[4])
    c.hline(7, 43, 14, ced[6])  # sunlit front side-board rail
    # Horizontal tongue-and-groove cart side planks (y=15..21)
    c.rect(7, 15, 43, 21, wod[4])
    c.hline(7, 43, 17, dkw[2])
    c.hline(7, 43, 18, ced[4])
    c.hline(7, 43, 21, wod[2])
    # Wrought-iron corner straps & rivets
    for ix in (7, 24, 42):
        c.vline(ix, 14, 21, kur[2])
        c.px(ix, 15, stl[4])
        c.px(ix, 20, stl[3])

    # Front left timber prop leg & iron shoe (x=10..12, y=22..29)
    c.rect(10, 22, 12, 28, dkw[1])
    c.vline(11, 22, 27, wod[4])
    c.hline(10, 12, 28, kur[2])

    # --- Overflowing Botanical Canopy (Stepped 3/4 Crates & Pots, x=7..43, y=2..14) ---
    # Terracotta flowerpots & cedar crate rims peeking amid foliage
    c.rect(8, 7, 14, 13, brk[3])
    c.hline(8, 14, 7, brk[5])
    c.rect(35, 8, 42, 13, ced[3])
    c.hline(35, 42, 8, ced[5])

    # Rich dark leaf cushion base across cart top
    c.ellipse(15.0, 8.5, 7.5, 4.8, fol[1])
    c.ellipse(25.0, 7.5, 7.0, 5.0, mid[1])
    c.ellipse(36.0, 8.8, 6.8, 4.5, fol[1])
    for lx in range(8, 43):
        for ly in range(5, 14):
            if c.get_a(lx, ly) == 255 and ly < 14:
                if (lx * 3 + ly * 5) % 4 == 0:
                    c.px(lx, ly, fol[3])
                elif (lx + ly) % 3 == 0:
                    c.px(lx, ly, fol[2])

    # 1) Cluster A (Left, x=8..19, y=3..13): Luminous Glowing Bluebell Blossoms!
    bluebell_bells = [
        (9, 6), (11, 4), (13, 3), (15, 4), (17, 6),
        (10, 9), (12, 7), (14, 6), (16, 8), (18, 9),
        (9, 11), (13, 10), (15, 11), (17, 12),
    ]
    for bx, by in bluebell_bells:
        c.px(bx, by, blu[4])
        c.px(bx + 1, by, blu[3])
        c.px(bx, by + 1, gls[5])
        c.px(bx, by, wht[6] if (bx + by) % 2 == 0 else gls[6])  # magical inner glow!

    # 2) Cluster B (Center-Back, x=19..30, y=2..11): Shimmering Silver-Leaf & Frost-Mint Fronds!
    silver_sprigs = [
        (20, 5), (22, 3), (24, 2), (26, 3), (28, 5),
        (21, 8), (23, 6), (25, 5), (27, 7), (29, 8),
        (20, 10), (24, 9), (26, 10), (28, 11),
    ]
    for sx, sy in silver_sprigs:
        c.px(sx, sy, wht[6])
        c.px(sx + 1, sy, cwh[4])
        c.px(sx, sy + 1, mid[6])
        c.px(sx - 1, sy + 1, cwh[3])

    # 3) Cluster C (Right-Front, x=30..42, y=4..13): Mixed Glowing Bluebells & Silver-Leaf Bunches
    for bx, by in [(31, 7), (33, 5), (35, 6), (32, 10), (34, 9), (36, 11)]:
        c.px(bx, by, gls[6])
        c.px(bx + 1, by, blu[4])
        c.px(bx, by + 1, blu[5])
    for sx, sy in [(37, 5), (39, 4), (41, 6), (38, 8), (40, 9), (39, 11), (41, 11)]:
        c.px(sx, sy, wht[6])
        c.px(sx + 1, sy, mid[5])
        c.px(sx, sy + 1, cwh[4])

    # --- Bundled Dried Lavender/Rose-Herb Sheaves Hanging off Cart Rail (x=14..21, y=15..22) ---
    for hx, col1, col2 in [(15, pnk[4], pnk[2]), (19, strw[5], fol[4])]:
        c.px(hx, 15, strw[4])  # twine knot on rail
        c.vline(hx, 16, 20, col1)
        c.vline(hx + 1, 16, 21, col2)
        c.px(hx - 1, 19, col1)
        c.px(hx, 21, pnk[5] if hx == 15 else strw[4])

    # --- Spoked Iron-Rimmed Wooden Wagon Wheel (front-right, cx=31, cy=23, r=6) ---
    cx, cy = 31, 23
    # Outer forged iron tire & wooden felloe ring
    for y in range(cy - 6, cy + 7):
        for x in range(cx - 6, cx + 7):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if 25 <= d2 <= 39:
                c.px(x, y, kur[1] if d2 >= 32 else wod[4])
                if d2 < 32 and x <= cx and y <= cy:
                    c.px(x, y, ced[5])
    # 8 wooden spokes radiating from hub
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)]:
        c.line(cx, cy, cx + dx, cy + dy, ced[4] if dx <= 0 else wod[3])
    # Brass axle hub
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, yel[3])
    c.px(cx, cy, yel[5])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-pt-feather-dc (2x1 = 32x16, Class C, decal=true)
# Walkable shop floor decal of scattered white owl feathers and straw bits.
# ---------------------------------------------------------------------------
def make_feather_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    strw = R["straw"]
    ced = R["cedar"]
    wod = R["wood"]
    soi = R["soil"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]

    # Flat walkable ground scatter — NO boxy background, organic loose pieces only!
    # 1) Crisscrossing golden straw stalks & hay bits lying flat
    straw_lines = [
        (4, 10, 11, 12, strw[3]),
        (7, 4, 13, 6, strw[4]),
        (14, 11, 22, 8, strw[3]),
        (19, 12, 26, 13, strw[4]),
        (22, 4, 28, 7, strw[3]),
        (11, 13, 16, 11, ced[5]),
    ]
    for x0, y0, x1, y1, col in straw_lines:
        c.line(x0, y0 + 1, x1, y1 + 1, soi[1])  # soft 1px wood-earth contact shadow
        c.line(x0, y0, x1, y1, col)
    # Bright straw highlights & scattered grain husks
    for sx, sy, sc in [
        (8, 4, strw[5]), (10, 5, strw[5]), (17, 10, strw[5]), (24, 5, strw[5]),
        (5, 7, yel[4]), (13, 9, yel[4]), (25, 10, strw[4]), (28, 11, yel[3]),
    ]:
        c.px(sx, sy, sc)

    # 2) Primary Snowy White Owl Feather lying diagonally on left (x=5..16, y=4..10)
    # Subtle 1px underside contact shadow
    for fx, fy in [(6, 10), (7, 10), (8, 9), (9, 9), (10, 9), (11, 8), (12, 8), (13, 7), (14, 7)]:
        c.px(fx, fy, soi[1])
    # Soft white feather vane (barbs with natural notch)
    for fx, fy, fc in [
        (7, 8, wht[4]), (8, 7, wht[5]), (8, 8, cwh[3]), (9, 6, wht[6]), (9, 8, wht[4]),
        (10, 6, wht[6]), (10, 8, cwh[4]), (11, 5, wht[6]), (11, 7, wht[5]),
        (12, 5, wht[5]), (13, 5, wht[6]), (13, 6, cwh[4]), (14, 5, wht[6]), (15, 5, wht[4]),
    ]:
        c.px(fx, fy, fc)
    # Crisp central quill shaft (calamus to rachis tip)
    for qx, qy, qc in [
        (5, 9, cre[4]), (6, 9, wht[6]), (7, 9, wht[6]), (8, 8, wht[6]),
        (9, 7, wht[6]), (10, 7, cre[6]), (11, 6, wht[6]), (12, 6, wht[6]), (14, 6, wht[5]),
    ]:
        c.px(qx, qy, qc)

    # 3) Barred Tawny Owl Feather on upper-right (x=17..25, y=2..7)
    for tx, ty in [(18, 6), (19, 6), (20, 6), (21, 5), (22, 5), (23, 5)]:
        c.px(tx, ty, wod[1])
    for tx, ty, tc in [
        (17, 5, cre[5]), (18, 4, ced[5]), (18, 5, ced[4]), (19, 3, cre[5]), (19, 5, wod[4]),
        (20, 3, ced[5]), (20, 4, cre[6]), (21, 3, wod[4]), (21, 4, ced[5]),
        (22, 3, cre[5]), (22, 4, ced[4]), (23, 3, ced[5]), (24, 3, cre[4]),
    ]:
        c.px(tx, ty, tc)

    # 4) Fluffy White Owl Down Plume in lower-center (x=15..21, y=9..13)
    for dx, dy, dc in [
        (16, 13, soi[1]), (17, 13, soi[1]), (18, 13, soi[1]), (19, 13, soi[1]),
        (15, 11, cwh[4]), (16, 10, wht[6]), (16, 12, kin[4]), (17, 10, wht[6]),
        (17, 11, wht[5]), (17, 12, cwh[3]), (18, 10, wht[5]), (18, 11, wht[6]),
        (18, 12, wht[4]), (19, 11, wht[6]), (19, 12, cwh[4]), (20, 11, cre[5]),
    ]:
        c.px(dx, dy, dc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-pt-owl-perch", 3, 3, "Class A", make_owl_perch),
    ("wz-w02-pt-cat-tower", 2, 3, "Class A", make_cat_tower),
    ("wz-w02-pt-toad-tank", 3, 2, "Class A", make_toad_tank),
    ("wz-w02-pt-feed-sacks", 2, 2, "Class A", make_feed_sacks),
    ("wz-w02-pt-cage-wall", 3, 3, "Class A", make_cage_wall),
    ("wz-w02-pt-apoth-bin", 3, 2, "Class A", make_apoth_bin),
    ("wz-w02-pt-scale-cnt", 3, 2, "Class A", make_scale_cnt),
    ("wz-w02-pt-dragon-egg", 2, 2, "Class A", make_dragon_egg),
    ("wz-w02-pt-herb-cart", 3, 2, "Class A", make_herb_cart),
    ("wz-w02-pt-feather-dc", 2, 1, "Class C", make_feather_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W02 Diagon & Hogsmeade Shops - Batch w02_b09 Apothecary & Magical Menagerie (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
