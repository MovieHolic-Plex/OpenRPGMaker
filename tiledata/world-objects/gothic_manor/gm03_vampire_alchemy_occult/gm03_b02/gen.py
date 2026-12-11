#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b02.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b02
Title: 흑마법·강령술 제단·촛불 원반·수정구·금서 독서대 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def cylinder(
        self,
        cx: float,
        y_top: int,
        y_bot: int,
        rx: float,
        ry: float,
        cols_body: list[RGBA],
        col_top: RGBA,
        col_rim: RGBA | None = None,
    ) -> None:
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        width = max(1, x1 - x0)
        n = len(cols_body)
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            idx = n - 1 if 0.15 <= t < 0.45 else (max(0, n - 2) if t < 0.72 else 0)
            self.vline(x, y_top, y_bot, cols_body[idx])
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        for y in range(y_bot, int(y_bot + ry + 2)):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - y_bot) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    t = (x - x0) / width
                    idx = max(0, n - 2) if 0.15 <= t < 0.55 else (max(0, n - 3) if t < 0.78 else 0)
                    self.px(x, y, cols_body[idx])
        if col_rim is not None:
            self.ellipse(cx, y_top, rx, ry, col_rim)
            self.ellipse(cx, y_top, max(1.0, rx - 1.0), max(0.8, ry - 0.8), col_top)
        else:
            self.ellipse(cx, y_top, rx, ry, col_top)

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
        self,
        col: RGBA,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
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
# 1. gm-w03-occ-alt (4x3 = 64x48, Class A)
# Dark basalt occult altar draped in crimson cloth with horned skull, dagger, and red candles.
# ---------------------------------------------------------------------------
def make_occ_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    st = R["stone"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    ib = R["ibushi"]
    wh = R["white"]

    # Stepped basalt plinth base (x=3..60, y=38..44) with 3/4 top ledge
    c.rect(3, 38, 60, 41, kr[3])
    c.hline(3, 60, 38, kr[4])
    c.rect(3, 42, 60, 44, kr[1])
    c.hline(3, 60, 42, kr[2])

    # Carved basalt front body (x=5..58, y=24..39)
    c.rect(5, 24, 58, 39, kr[2])
    c.hline(5, 58, 24, kr[0])  # deep eave shadow under altar slab
    c.hline(5, 58, 25, kr[1])
    # Gothic recessed blind arches on left & right wings
    for ax0, ax1 in ((8, 17), (46, 55)):
        c.rect(ax0, 27, ax1, 37, kr[1])
        c.hline(ax0 + 1, ax1 - 1, 27, kr[0])
        c.vline(ax0, 28, 37, kr[0])
        c.vline(ax1, 28, 37, kr[3])
        # Carved skull/rose relief inside stone arch
        mx = (ax0 + ax1) // 2
        c.rect(mx - 1, 30, mx + 1, 33, kr[3])

    # Parallel 3/4 rectangular basalt altar mensa top (x=4..59, y=14..23 -> 9px top + 1px lip)
    c.rect(4, 14, 59, 22, kr[3])
    c.hline(4, 59, 14, kr[5])
    c.vline(4, 14, 22, kr[4])
    c.vline(59, 14, 22, kr[2])
    # Carved stone blood-channel groove inset on top plane
    c.hline(7, 56, 16, kr[2])
    c.hline(7, 56, 20, kr[2])
    # Front 1px stone edge highlight
    c.hline(4, 59, 22, st[3])
    c.hline(4, 59, 23, kr[1])

    # Draped blood-crimson ritual cloth runner across 3/4 top & down front face (x=21..42)
    c.rect(21, 14, 42, 22, rd[2])
    c.vline(21, 14, 22, ch[6])
    c.vline(42, 14, 22, ch[5])
    c.hline(21, 42, 22, rd[3])
    # Front hanging banner apron (y=23..40) with pointed Gothic tail
    for y in range(23, 38):
        c.hline(21, 42, y, mp[2] if y > 25 else rd[1])
    for dy in range(0, 5):
        c.hline(23 + dy * 2, 40 - dy * 2, 38 + dy, mp[2])
    # Gold trim & occult inverted pentagram/sigil on front cloth
    c.vline(22, 23, 37, ch[6])
    c.vline(41, 23, 37, ch[5])
    c.hline(22, 41, 37, og[4])
    c.ellipse(31.5, 31, 4.5, 4.5, ch[6])
    c.ellipse(31.5, 31, 3.2, 3.2, mp[1])
    c.line(29, 29, 34, 29, og[4])
    c.line(29, 29, 31, 34, og[4])
    c.line(34, 29, 32, 34, og[4])
    c.px(31, 31, rd[4])

    # --- Ritual Objects on Altar Top ---
    # 1) Center: Horned Demon/Ram Ivory Skull (cx=31, y=6..18)
    # Sweeping dark curved horns
    c.line(27, 10, 22, 7, kn[2])
    c.line(27, 11, 21, 8, kn[3])
    c.line(21, 8, 20, 11, kn[1])
    c.line(36, 10, 41, 7, kn[2])
    c.line(36, 11, 42, 8, kn[1])
    c.line(42, 8, 43, 11, kn[0])
    # Skull cranium & snout
    c.ellipse(31.5, 11, 4.2, 3.5, cr[5])
    c.rect(29, 13, 34, 17, cr[4])
    c.vline(30, 15, 17, cr[2])
    c.vline(32, 15, 17, cr[2])
    # Dark eye sockets
    c.rect(28, 12, 30, 13, kr[0])
    c.rect(33, 12, 35, 13, kr[0])

    # 2) Silver sacrificial dagger lying diagonally on right-center top (x=37..47, y=17..20)
    c.line(38, 19, 44, 17, ib[7])
    c.line(39, 20, 44, 18, ib[4])
    c.line(37, 18, 38, 20, og[4])  # crossguard
    c.px(36, 20, rd[3])  # ruby pommel

    # 3) Clusters of crimson & bone wax candles on left (x=8..16) and right (x=48..55)
    candles = [
        (9, 9, 17, rd[2], rd[3]),
        (13, 11, 18, cr[4], rd[3]),
        (16, 13, 19, rd[2], rd[4]),
        (48, 12, 19, rd[2], rd[3]),
        (51, 8, 17, rd[2], rd[3]),
        (54, 11, 18, cr[4], rd[3]),
    ]
    for cx, y0, y1, body_c, drip_c in candles:
        c.rect(cx - 1, y0, cx + 1, y1, body_c)
        c.vline(cx - 1, y0, y1, drip_c)
        c.hline(cx - 2, cx + 2, y1, ch[5])  # brass saucer

    c.outline_silhouette(kr[0], 2, 3, 61, 45)
    c.shadow_under(5, 60, 45, 46, kr[0])

    # Post-outline glowing skull eyes, candle flames & blood-ruby glints
    c.px(29, 12, rd[5])
    c.px(34, 12, rd[5])
    c.px(42, 18, rd[4])  # blood glint on blade
    for cx, y0, *_ in candles:
        c.px(cx, y0 - 1, og[4])
        c.px(cx, y0 - 2, og[5])
        c.px(cx, y0 - 1, wh[6])
        c.px(cx, y0 - 3, rd[4])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-occ-orb (2x3 = 32x48, Class A)
# Tall gothic wrought-iron stand cradling a swirling luminous cyan-violet fortune orb.
# ---------------------------------------------------------------------------
def make_occ_orb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]

    # Tri-clawed Gothic wrought-iron tripod pedestal base (y=36..44)
    c.cylinder(15.5, 38, 43, 8.5, 2.8, [kr[1], kr[2], kr[3], kr[4]], kr[3], kr[4])
    # Splayed claw feet
    c.line(8, 41, 5, 44, kr[3])
    c.line(23, 41, 26, 44, kr[2])
    c.rect(14, 42, 17, 45, kr[3])

    # Fluted wrought-iron pillar shaft with brass rings (y=22..38)
    c.cylinder(15.5, 22, 38, 3.2, 1.2, [kr[1], kr[2], kr[4], ib[4]], kr[3])
    for ry in (25, 31, 36):
        c.hline(12, 19, ry, ch[5])
        c.px(14, ry, og[4])
    # Small crimson gem set into front pillar collar
    c.rect(15, 30, 16, 31, rd[3])

    # Bat-wing / dragon-claw iron cradle arms embracing the orb (y=14..24)
    # Left bat-claw arm
    c.line(12, 23, 7, 19, kr[3])
    c.line(7, 19, 7, 13, kr[4])
    c.line(8, 19, 5, 16, kr[2])  # wing spike
    # Right bat-claw arm
    c.line(19, 23, 24, 19, kr[2])
    c.line(24, 19, 24, 13, kr[3])
    c.line(23, 19, 26, 16, kr[1])
    # Brass cradle ring under orb
    c.ellipse(15.5, 21, 6.2, 2.0, ch[5])

    # Large luminous cyan-violet crystal fortune orb (cx=15.5, cy=13.5, rx=7.5, ry=7.5)
    c.ellipse(15.5, 13.5, 7.5, 7.5, nv[1])
    c.ellipse(15.2, 13.2, 6.5, 6.5, nv[2])
    c.ellipse(15.0, 13.0, 5.4, 5.4, bl[2])
    c.ellipse(14.8, 12.8, 4.2, 4.2, bl[3])
    c.ellipse(14.5, 12.5, 2.8, 2.8, gl[4])

    # Front central talon gripping lower face of orb
    c.vline(15, 19, 23, ib[4])
    c.vline(16, 19, 23, kr[2])

    c.outline_silhouette(kr[0], 3, 4, 28, 46)
    c.shadow_ellipse(16, 44, 10.0, 2.5, kr[0])

    # Post-outline swirling cyan-violet arcane vortex & crisp crystal specular
    swirl = [(13, 16), (16, 16), (18, 14), (17, 11), (14, 10), (12, 12), (14, 14), (16, 13)]
    for (sx0, sy0), (sx1, sy1) in zip(swirl, swirl[1:]):
        c.line(sx0, sy0, sx1, sy1, gl[5])
    c.px(15, 13, gl[6])
    c.px(14, 13, wh[6])
    # Top-left curved glass reflection
    c.px(11, 9, gl[6])
    c.px(12, 8, wh[6])
    c.px(11, 10, wh[6])
    c.px(15, 30, rd[5])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-occ-bks (2x3 = 32x48, Class A)
# Black-iron lectern chaining shut a thick iron-clasped grimoire pulsing softly crimson.
# ---------------------------------------------------------------------------
def make_occ_bks() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    ib = R["ibushi"]
    dw = R["darkwood"]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Heavy Gothic wrought-iron cross-legged lectern base (y=37..44)
    c.chamfer_rect(6, 38, 25, 42, 2, kr[3])
    c.hline(8, 23, 38, kr[4])
    c.chamfer_rect(5, 42, 26, 44, 2, kr[1])
    # Front iron spur foot
    c.rect(14, 41, 17, 45, kr[3])

    # Central octagonal iron pillar (x=13..18, y=22..38) + crimson ritual bannerette
    c.rect(13, 22, 18, 38, kr[2])
    c.vline(14, 22, 38, kr[4])
    # Hanging crimson velvet lectern cloth (x=11..20, y=23..36)
    c.rect(11, 23, 20, 34, rd[1])
    c.hline(12, 19, 35, rd[1])
    c.hline(14, 17, 36, rd[2])
    c.vline(11, 23, 34, ch[5])
    c.vline(20, 23, 34, ch[5])
    c.vline(15, 25, 32, og[4])  # golden cross/rune stitch
    c.hline(13, 17, 28, og[4])

    # Slanted 3/4 iron & darkwood lectern desk plate (x=4..27, y=9..23)
    c.rect(4, 9, 27, 21, dw[2])
    c.hline(4, 27, 9, kr[4])
    c.vline(4, 9, 21, kr[4])
    c.vline(27, 9, 21, kr[2])
    # Front book-stop ledge lip (y=21..23) with iron spikes
    c.rect(3, 21, 28, 23, kr[3])
    c.hline(3, 28, 21, kr[5])

    # Thick forbidden Grimoire resting on slanted cradle (x=6..25, y=6..20)
    # Visible thick cream parchment page-block along bottom & right edges (3/4 thickness!)
    c.rect(7, 18, 24, 20, cr[4])
    c.hline(7, 24, 19, cr[3])
    c.vline(24, 8, 19, cr[3])
    # Heavy blood-burgundy leather upper cover (x=6..23, y=6..17)
    c.rect(6, 6, 23, 17, mp[2])
    c.hline(6, 23, 6, mp[4])
    c.vline(6, 6, 17, mp[3])
    # Brass/iron corner bosses on grimoire
    for bx, by in ((6, 6), (22, 6), (6, 16), (22, 16)):
        c.rect(bx, by, bx + 1, by + 1, ch[6])

    # Heavy silver-iron chains crossed in X over the closed book!
    c.line(6, 7, 23, 17, ib[5])
    c.line(7, 7, 23, 16, ib[3])
    c.line(23, 7, 6, 17, ib[5])
    c.line(22, 7, 6, 16, ib[3])
    # Dangling chain tail over front lip
    c.vline(9, 21, 25, ib[4])
    c.vline(22, 21, 26, ib[3])

    # Central skull/rune iron seal padlock (x=13..17, y=10..14)
    c.rect(13, 10, 17, 14, ib[5])
    c.rect(14, 11, 16, 13, rd[3])

    c.outline_silhouette(kr[0], 2, 4, 29, 46)
    c.shadow_under(6, 27, 45, 46, kr[0])

    # Post-outline pulsing crimson seal core & seeping red aura along pages
    c.px(15, 12, rd[5])
    c.px(14, 11, wh[6])
    c.px(12, 18, rd[4])
    c.px(18, 18, rd[4])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-occ-brz (2x3 = 32x48, Class A)
# Ornate clawed gothic cauldron brazier burning pale ghostly cyan-blue necro flames.
# ---------------------------------------------------------------------------
def make_occ_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["stone"]
    ib = R["ibushi"]
    ch = R["cha"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]

    # Octagonal dark-stone ritual hearth pad (y=38..44)
    c.cylinder(15.5, 39, 43, 10.5, 3.0, [st[0], st[1], st[2], st[3]], st[2], st[3])

    # Three clawed wrought-iron cauldron legs (y=30..41)
    for lx0, lx1, col_hi in ((6, 8, kr[4]), (14, 17, kr[5]), (23, 25, kr[3])):
        c.rect(lx0, 31, lx1, 40, kr[2])
        c.vline(lx0, 31, 40, col_hi)
        c.hline(lx0 - 1, lx1 + 1, 40, ch[5])  # bronze claw paw

    # Ornate ribbed Gothic iron cauldron body (cx=15.5, y=20..34)
    for dy, rx in ((34, 6.5), (33, 8.0), (32, 9.0), (31, 9.8), (30, 10.2), (29, 10.5), (28, 10.6), (27, 10.6), (26, 10.5), (25, 10.4), (24, 10.3), (23, 10.2)):
        x0 = int(round(15.5 - rx))
        x1 = int(round(15.5 + rx))
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            col = kr[4] if 0.14 <= t < 0.42 else (kr[3] if t < 0.68 else (kr[2] if t < 0.86 else kr[1]))
            c.px(x, dy, col)
    # Brass rivet band & side iron drop-rings
    for rx in (8, 12, 16, 20, 23):
        c.px(rx, 27, ch[6])
    c.rect(3, 25, 5, 29, ch[5])
    c.rect(26, 25, 28, 29, ch[4])

    # Wide 3/4 elliptical cauldron rim (cy=22, rx=10.5, ry=3.8)
    c.ellipse(15.5, 22, 10.5, 3.8, kr[4])
    c.ellipse(15.5, 22, 9.5, 3.2, ib[4])
    # Spectral soul-ash & glowing blue-teal embers inside basin
    c.ellipse(15.5, 22.3, 8.2, 2.5, nv[1])
    c.ellipse(15.5, 22.5, 6.8, 2.0, bl[2])

    # Base flame silhouette mass so outline hugs lower cauldron cleanly, then spectral fire painted crisp!
    c.ellipse(15.5, 16, 6.5, 6.0, nv[2])
    c.ellipse(15.5, 11, 4.5, 5.0, bl[2])
    c.vline(15, 4, 9, bl[3])

    c.outline_silhouette(kr[0], 2, 2, 29, 45)
    c.shadow_ellipse(16, 44, 11.5, 2.8, kr[0])

    # Post-outline swirling ghostly cyan-blue necromantic soul flames & floating wisps!
    c.ellipse(15.5, 18, 6.2, 4.2, bl[3])
    c.ellipse(15.5, 15, 5.0, 5.0, bl[4])
    c.ellipse(15.5, 16, 3.8, 4.2, gl[5])
    c.ellipse(15.5, 18, 2.6, 2.8, gl[6])
    c.ellipse(15.5, 19, 1.8, 1.8, wh[6])
    # Sinuous spectral flame tongues licking skyward
    c.line(12, 18, 10, 10, bl[4])
    c.line(13, 17, 11, 11, gl[5])
    c.line(15, 17, 16, 5, gl[5])
    c.line(15, 16, 15, 7, gl[6])
    c.vline(15, 11, 18, wh[6])
    c.line(19, 18, 21, 11, bl[4])
    c.line(18, 17, 20, 12, gl[5])
    # Floating ghostly soul wisps around upper flame
    for wx, wy, wc in ((8, 8, gl[5]), (9, 7, wh[6]), (22, 8, gl[5]), (16, 3, gl[6]), (13, 5, bl[4])):
        c.px(wx, wy, wc)
    # Cyan glow reflected on stone plinth
    c.hline(12, 19, 39, tl[2])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-occ-mir (2x4 = 32x64, Class A)
# Tall twisted-silver Victorian cheval mirror swirling with eerie misty blue reflections.
# ---------------------------------------------------------------------------
def make_occ_mir() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    ib = R["ibushi"]
    dw = R["darkwood"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]

    # 3/4 Victorian cheval trestle sleigh-feet & bottom stretcher (y=50..60)
    # Rear trestle spurs (higher & darker for 3/4 depth)
    c.rect(5, 51, 8, 54, kr[2])
    c.rect(23, 51, 26, 54, kr[1])
    # Horizontal 3/4 stretcher bar between posts (y=52..55)
    c.rect(6, 52, 25, 55, dw[3])
    c.hline(6, 25, 52, ib[4])
    # Forward projecting curved silver-tipped sleigh feet (y=54..60)
    c.rect(4, 55, 8, 59, dw[2])
    c.rect(3, 58, 7, 60, ib[5])
    c.rect(23, 55, 27, 59, dw[1])
    c.rect(24, 58, 28, 60, ib[4])

    # Twin vertical twisted-silver side posts (x=5..7, x=24..26, y=15..55)
    for px0, hi, lo in ((5, ib[6], ib[2]), (24, ib[5], ib[1])):
        c.rect(px0, 15, px0 + 1, 55, ib[3])
        for ty in range(16, 55, 3):
            c.px(px0, ty, hi)
            c.px(px0 + 1, ty + 1, lo)
        # Top spire finial on post
        c.rect(px0, 12, px0 + 1, 14, ib[6])
        c.px(px0, 11, wh[5])

    # Tall Gothic arched antique-silver mirror frame (x=8..23, y=5..49)
    c.rect(8, 13, 23, 49, ib[4])
    c.ellipse(15.5, 13, 7.5, 6.5, ib[5])
    # Ornate silver bat-wing & skull crest at crown (y=3..8)
    c.line(12, 7, 9, 4, ib[5])
    c.line(19, 7, 22, 4, ib[4])
    c.rect(14, 4, 17, 7, ib[6])
    c.px(15, 6, rd[4])  # cursed ruby eye in crown
    # Inner bevel trim
    c.rect(9, 14, 22, 48, ib[2])
    c.vline(8, 14, 48, ib[6])
    c.hline(8, 23, 49, ib[2])

    # Mirror glass portal interior (x=10..21, y=14..47)
    c.rect(10, 14, 21, 47, nv[1])
    c.ellipse(15.5, 14, 5.5, 4.5, nv[1])

    # Swirling otherworldly misty blue portal & eerie phantom silhouette inside glass
    c.ellipse(15.5, 28, 5.0, 11.0, nv[2])
    c.ellipse(15.5, 27, 4.0, 8.5, bl[2])
    c.ellipse(15.5, 26, 3.0, 6.0, gl[3])
    # Faint pale phantom head & shoulders apparition inside mist (y=21..34)
    c.ellipse(15.5, 23, 2.2, 2.5, gl[4])
    c.rect(13, 27, 18, 34, bl[3])

    c.outline_silhouette(kr[0], 2, 2, 29, 61)
    c.shadow_under(5, 28, 60, 62, kr[0])

    # Post-outline eerie glowing phantom eyes, swirling mist ribbons & diagonal glass sheen
    c.px(14, 23, gl[6])
    c.px(17, 23, gl[6])
    # Swirling cyan mist arcs
    c.line(11, 38, 18, 31, gl[4])
    c.line(13, 19, 20, 15, gl[5])
    c.line(11, 18, 14, 15, wh[6])
    c.line(11, 44, 16, 39, bl[4])
    c.px(15, 6, rd[5])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-occ-tbl (3x2 = 48x32, Class B)
# Velvet-draped parlor seance table laid with tarot spread, crystal pendulum, and tapers.
# ---------------------------------------------------------------------------
def make_occ_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    nv = R["navy"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    bl = R["blue"]
    gl = R["glass"]
    wh = R["white"]
    kr = R["kuro"]

    # Turned mahogany central pedestal & three splayed cabriole legs (y=21..29)
    c.rect(21, 21, 26, 27, dw[2])
    c.vline(22, 21, 27, wd[3])
    c.line(21, 25, 12, 28, dw[2])
    c.line(21, 26, 12, 29, wd[2])
    c.line(26, 25, 35, 28, dw[1])
    c.line(26, 26, 35, 29, dw[2])
    c.rect(22, 27, 25, 30, wd[2])

    # Scalloped burgundy & deep-navy velvet tablecloth front drape (y=14..24)
    for y in range(14, 23):
        hw = 19 - max(0, (y - 19))
        c.hline(24 - hw, 23 + hw, y, nv[1] if y > 17 else nv[2])
    # Scalloped golden fringe & crimson border along front skirt
    for sx in range(7, 40, 5):
        c.rect(sx, 21, sx + 2, 23, mp[2])
        c.hline(sx, sx + 2, 23, og[4])
        c.px(sx + 1, 24, ch[6])

    # Wide 3/4 elliptical velvet-draped tabletop (cx=23.5, cy=14, rx=19.5, ry=6.5)
    c.ellipse(23.5, 14.5, 19.5, 6.5, ch[5])  # gold piped rim
    c.ellipse(23.5, 14.0, 18.8, 6.0, nv[2])
    c.ellipse(23.5, 13.8, 16.5, 5.0, nv[3])
    # Subtle golden occult circle woven into velvet top
    for i in range(48):
        ang = 2.0 * math.pi * i / 48
        px = int(round(23.5 + 14.0 * math.cos(ang)))
        py = int(round(13.8 + 4.0 * math.sin(ang)))
        c.px(px, py, ch[5])

    # --- Seance Items on Tabletop ---
    # 1) Left-center: Ivory & Walnut Ouija Spirit Board (x=11..21, y=11..16)
    c.rect(11, 11, 21, 16, cr[4])
    c.hline(11, 21, 11, wd[3])
    c.hline(13, 19, 13, dw[2])  # arc of letters
    c.hline(14, 18, 14, dw[2])
    c.rect(15, 14, 17, 15, og[4])  # brass planchette

    # 2) Right-center: 3-Card Tarot Spread (x=24..35, y=11..16)
    for tx, card_col in ((24, rd[3]), (28, bl[4]), (32, mp[4])):
        c.rect(tx, 11, tx + 2, 15, kn[5])
        c.px(tx + 1, 13, card_col)
    # Extra deck stack near front
    c.rect(23, 16, 26, 18, rd[2])
    c.hline(23, 26, 16, og[4])

    # 3) Crystal pendulum on fine gold chain (x=36..39, y=14..17)
    c.line(35, 14, 38, 15, ch[6])
    c.rect(38, 15, 39, 16, gl[5])

    # 4) Twin brass seance taper candlesticks at back-left (x=9) and back-right (x=38)
    for cx in (9, 38):
        c.hline(cx - 1, cx + 1, 12, ch[6])
        c.vline(cx, 7, 11, cr[5])

    c.outline_silhouette(dw[0], 3, 3, 44, 30)
    c.shadow_ellipse(24, 29, 15.0, 2.2, kr[0])

    # Post-outline taper candle flames & crystal pendulum glint
    for cx in (9, 38):
        c.px(cx, 6, og[4])
        c.px(cx, 5, og[5])
        c.px(cx, 6, wh[6])
    c.px(38, 15, gl[6])
    c.px(39, 15, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-occ-cnd (2x3 = 32x48, Class A)
# Twisted wrought-iron ritual candelabrum dripping crimson wax over bone pedestal.
# ---------------------------------------------------------------------------
def make_occ_cnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    ib = R["ibushi"]
    st = R["stone"]
    cr = R["cream"]
    kn = R["kinari"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    wh = R["white"]

    # Dark basalt plinth + ossuary bone-and-skull pedestal (y=35..44)
    c.cylinder(15.5, 40, 44, 9.5, 2.6, [st[0], st[1], st[2], st[3]], st[2], kr[3])
    # Ring of three carved ivory skulls forming the bone pedestal (y=35..40)
    for sx in (10, 15, 21):
        c.rect(sx - 2, 36, sx + 1, 39, cr[4])
        c.hline(sx - 1, sx, 35, cr[5])
        c.px(sx - 1, 38, kr[0])
        c.px(sx + 1, 38, kr[0])
    # Crimson melted wax pooled across the bone pedestal!
    c.hline(11, 20, 35, rd[2])
    c.vline(13, 35, 39, rd[3])
    c.vline(18, 35, 40, rd[2])

    # Twisted wrought-iron thorny ritual spine shaft (x=14..17, y=12..35)
    for y in range(12, 35):
        c.px(15, y, kr[3] if y % 2 == 0 else ib[4])
        c.px(16, y, kr[1] if y % 2 == 0 else kr[3])
        if y % 5 == 0:
            c.px(14, y, kr[4])
            c.px(17, y + 1, kr[2])

    # Sweeping wrought-iron arms: wide upper branch (y=13..18) + inverted lower hooks (y=22..27)
    # Upper S-arms reaching x=7 and x=24
    c.line(15, 18, 7, 13, kr[4])
    c.line(15, 19, 7, 14, kr[2])
    c.line(16, 18, 24, 13, kr[3])
    c.line(16, 19, 24, 14, kr[2])
    # Inverted lower ritual hooks with hanging bone/wax pendants (x=9, x=22)
    c.line(14, 23, 9, 25, kr[3])
    c.line(17, 23, 22, 25, kr[2])
    for hx in (9, 22):
        c.rect(hx - 1, 25, hx + 1, 28, rd[2])  # inverted dripping red taper
        c.vline(hx, 29, 31, rd[3])  # wax icicle drip

    # Three upright crimson ritual candles (x=7, x=15, x=24) with long wax drips
    upright = [(7, 8, 13), (15, 5, 12), (24, 8, 13)]
    for cx, y0, y1 in upright:
        c.hline(cx - 2, cx + 2, y1, ib[4])  # spiked iron saucer
        c.rect(cx - 1, y0, cx + 1, y1 - 1, rd[2])
        c.vline(cx - 1, y0, y1 - 1, rd[3])
        c.vline(cx + 1, y1 + 1, y1 + 3, mp[3])  # wax drip hanging below saucer

    c.outline_silhouette(kr[0], 3, 1, 28, 46)
    c.shadow_ellipse(16, 44, 10.5, 2.5, kr[0])

    # Post-outline vivid ritual candle flames (3 upright + 2 eerie embers on lower inverted tapers!)
    for cx, y0, _ in upright:
        c.px(cx, y0 - 1, og[4])
        c.px(cx, y0 - 2, og[5])
        c.px(cx, y0 - 3, rd[4])
        c.px(cx, y0 - 1, wh[6])
    for hx in (9, 22):
        c.px(hx, 30, og[4])
        c.px(hx, 31, rd[4])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-occ-bwl (2x2 = 32x32, Class B)
# Pedestal sculpted silver ritual scrying basin filled with shimmering dark ruby liquid.
# ---------------------------------------------------------------------------
def make_occ_bwl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    ib = R["ibushi"]
    st = R["stone"]
    mp = R["maple"]
    rd = R["red"]
    wh = R["white"]

    # Stepped dark-stone & sculpted silver pedestal foot (y=20..29)
    c.cylinder(15.5, 25, 28, 8.5, 2.5, [st[1], st[2], st[3], st[4]], ib[3], st[4])
    c.cylinder(15.5, 18, 25, 3.5, 1.3, [ib[1], ib[3], ib[5], ib[6]], ib[4])
    c.hline(11, 20, 21, ib[5])  # silver knop ring

    # Wide gadrooned antique-silver scrying basin exterior (cx=15.5, y=9..19)
    for dy, rx in ((19, 5.5), (18, 7.5), (17, 9.0), (16, 10.0), (15, 10.6), (14, 11.0), (13, 11.2), (12, 11.2)):
        x0 = int(round(15.5 - rx))
        x1 = int(round(15.5 + rx))
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            # Fluted silver ribs
            rib = (x % 3 == 0)
            if 0.12 <= t < 0.42:
                col = ib[7] if not rib else ib[5]
            elif t < 0.70:
                col = ib[5] if not rib else ib[3]
            else:
                col = ib[2] if not rib else ib[1]
            c.px(x, dy, col)

    # Sculpted winged-serpent silver handles on left & right (x=3..5, x=26..28)
    c.line(4, 10, 3, 14, ib[6])
    c.line(3, 14, 6, 16, ib[4])
    c.line(27, 10, 28, 14, ib[5])
    c.line(28, 14, 25, 16, ib[2])

    # Wide 3/4 elliptical sculpted silver rim (cy=11, rx=11.2, ry=4.5)
    c.ellipse(15.5, 11, 11.2, 4.5, ib[6])
    c.ellipse(15.5, 11, 10.2, 3.8, ib[3])
    # Shimmering dark blood-ruby scrying pool inside basin
    c.ellipse(15.5, 11.3, 9.4, 3.3, mp[1])
    c.ellipse(15.5, 11.5, 7.8, 2.6, rd[1])
    c.ellipse(15.5, 11.5, 5.5, 1.8, rd[2])

    c.outline_silhouette(kr[0], 1, 5, 30, 30)
    c.shadow_ellipse(16, 29, 9.5, 2.2, kr[0])

    # Post-outline concentric ruby scrying ripples & bright starlight reflection
    c.hline(11, 20, 11, rd[3])
    c.hline(13, 18, 12, rd[4])
    c.px(14, 11, rd[5])
    c.px(13, 10, wh[6])
    c.px(8, 13, wh[6])  # silver rim glint
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-occ-shf (3x3 = 48x48, Class A)
# Dark carved gothic bookcase stuffed with chained grimoires, wax seals, and skulls.
# ---------------------------------------------------------------------------
def make_occ_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    cr = R["cream"]
    kn = R["kinari"]
    wh = R["white"]

    # Main carved ebony bookcase carcass (x=5..42, y=4..44)
    c.rect(5, 4, 42, 44, dw[2])

    # Class A parallel rectangular 3/4 top deck (y=4..10 -> 7px deep)
    c.rect(4, 4, 43, 10, wd[2])
    c.hline(4, 43, 4, wd[4])
    c.vline(4, 4, 10, wd[3])
    c.vline(43, 4, 10, dw[1])
    c.hline(6, 41, 7, dw[3])
    # Front crown lip + Gothic carved pointed-arch cornice (y=10..13)
    c.hline(4, 43, 10, fw[2])
    c.rect(4, 11, 43, 13, dw[1])
    for ax in range(8, 41, 6):
        c.px(ax, 12, wd[2])
    # Central brass occult oculus medallion on frieze
    c.rect(22, 11, 25, 12, ch[6])
    c.px(23, 11, rd[4])

    # Fluted Gothic side pilasters & sturdy base plinth
    c.rect(5, 13, 7, 41, wd[2])
    c.vline(6, 13, 41, wd[3])
    c.rect(40, 13, 42, 41, dw[3])
    c.rect(4, 41, 43, 43, wd[2])
    c.hline(4, 43, 41, fw[2])
    c.rect(5, 44, 9, 45, dw[1])
    c.rect(38, 44, 42, 45, dw[1])

    # Three deep occult shelf bays: y=14..21, y=24..31, y=34..40
    for sy0, sy1 in ((14, 21), (24, 31), (34, 40)):
        c.rect(8, sy0, 39, sy1, dw[0])
        if sy1 < 40:
            c.hline(7, 40, sy1 + 1, wd[3])
            c.hline(7, 40, sy1 + 2, dw[1])

    # --- Shelf 1 (y=14..21): Stacked scrolls with wax seals, human skull, grimoires ---
    # Stacked scroll ends in cubby (x=9..17)
    for sx, sy in ((10, 16), (13, 16), (16, 16), (11, 19), (15, 19)):
        c.rect(sx, sy, sx + 1, sy + 1, cr[4])
    c.vline(12, 20, 23, rd[3])  # dangling red ribbon + wax seal over shelf lip!
    # Bleached skull with candle stub on crown (x=20..25)
    c.rect(20, 17, 24, 20, cr[5])
    c.hline(21, 23, 16, cr[6])
    c.hline(21, 23, 21, cr[3])
    c.px(21, 19, dw[0])
    c.px(23, 19, dw[0])
    c.vline(22, 14, 15, rd[3])
    # Heavy tomes on right (x=27..38)
    for bx, bcol, trim in ((28, mp[2], og[4]), (31, nv[2], ib[5]), (34, wd[3], ch[5]), (37, rd[1], og[4])):
        c.rect(bx, 15, bx + 2, 21, bcol)
        c.hline(bx, bx + 2, 17, trim)

    # --- Shelf 2 (y=24..31): Chained black grimoires, talismans, brass astrolabe ---
    books2 = [(9, nv[1]), (12, mp[1]), (15, dw[3]), (18, rd[1]), (21, kr[2]), (24, mp[2])]
    for bx, bcol in books2:
        c.rect(bx, 25, bx + 2, 31, bcol)
        c.px(bx + 1, 27, ch[6])
    # Silver chain padlocked horizontally across the forbidden book row!
    c.hline(9, 26, 29, ib[5])
    c.rect(17, 28, 18, 30, og[4])
    # Hanging paper talisman seal over shelf 2 edge
    c.rect(28, 30, 29, 34, kn[5])
    c.px(28, 32, rd[3])
    # Brass occult astrolabe ring on right (x=31..38)
    c.ellipse(34.5, 28, 3.2, 3.2, ch[6])
    c.ellipse(34.5, 28, 1.8, 1.8, dw[0])
    c.px(34, 28, og[5])

    # --- Shelf 3 (y=34..40): Oversized folio codices & iron reliquary coffer ---
    for bx, bcol in ((9, mp[2]), (13, nv[2]), (17, wd[2]), (21, rd[2])):
        c.rect(bx, 34, bx + 3, 40, bcol)
        c.hline(bx, bx + 3, 36, ch[6])
        c.hline(bx, bx + 3, 39, ch[5])
    # Riveted iron reliquary lockbox with glowing crimson seal (x=27..38, y=36..40)
    c.rect(27, 36, 38, 40, kr[3])
    c.hline(27, 38, 36, ib[4])
    c.rect(32, 37, 33, 39, rd[3])

    c.outline_silhouette(dw[0], 3, 3, 44, 46)
    c.shadow_under(5, 44, 45, 46, kr[0])

    # Post-outline glowing crimson seals, skull candle flame, silver chain glints
    c.px(22, 14, og[5])
    c.px(22, 13, wh[6])
    c.px(12, 23, rd[5])
    c.px(32, 38, rd[5])
    c.px(23, 11, rd[5])
    c.px(13, 29, wh[6])
    c.px(22, 29, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-occ-stf (2x3 = 32x48, Class A)
# Ebony ritual stand holding twin ornate dark-wood staffs crowned with glowing red gems.
# ---------------------------------------------------------------------------
def make_occ_stf() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    wh = R["white"]

    # Heavy carved ebony 3/4 stand base (x=4..27, y=35..44) -> 6px 3/4 top deck (y=35..40)
    c.rect(4, 35, 27, 40, wd[2])
    c.hline(4, 27, 35, wd[4])
    c.rect(6, 36, 25, 39, mp[1])  # plush burgundy velvet base tray
    c.hline(4, 27, 40, fw[2])
    c.rect(4, 41, 27, 44, dw[2])
    c.hline(4, 27, 41, dw[1])
    # Brass corner feet & central gothic plaque
    c.rect(4, 43, 7, 45, ch[5])
    c.rect(24, 43, 27, 45, ch[4])
    c.rect(14, 42, 17, 43, ch[6])

    # Rear vertical rack posts (x=6..7, x=24..25, y=20..38) + notched horizontal keeper bar (y=23..26)
    c.rect(6, 20, 7, 37, dw[3])
    c.rect(24, 20, 25, 37, dw[2])
    c.px(6, 19, ch[6])
    c.px(24, 19, ch[5])
    c.rect(5, 23, 26, 26, wd[2])
    c.hline(5, 26, 23, wd[4])
    c.hline(5, 26, 26, dw[1])

    # --- Staff 1 (Left, x=11): Gnarled Dark-Wood Necromancer Staff with Skull & Ruby Crown ---
    c.vline(11, 13, 39, wd[3])
    c.vline(12, 13, 39, dw[2])
    for fy in (17, 29, 38):
        c.hline(11, 12, fy, ib[5])
    # Ivory skull headpiece (x=9..13, y=8..12) + crimson gem crown (y=4..7)
    c.rect(9, 9, 13, 12, cr[5])
    c.px(10, 11, dw[0])
    c.px(12, 11, dw[0])
    c.line(8, 9, 7, 6, ib[5])   # claw horn left
    c.line(14, 9, 15, 6, ib[4])  # claw horn right
    c.ellipse(11, 6, 2.2, 2.2, rd[3])

    # --- Staff 2 (Right, x=20): Wrought-Iron & Brass Bat-Wing Warlock Staff with Blood Ruby ---
    c.vline(19, 13, 39, kr[4])
    c.vline(20, 13, 39, kr[2])
    for fy in (16, 22, 31, 38):
        c.hline(19, 20, fy, ch[6])
    # Spread silver bat-wing prongs (x=16..24, y=6..12) cradling tall blood-ruby crystal
    c.line(18, 11, 16, 7, ib[6])
    c.line(16, 7, 17, 5, ib[7])
    c.line(21, 11, 24, 7, ib[5])
    c.line(24, 7, 23, 5, ib[6])
    c.hline(18, 21, 12, og[4])
    # Faceted blood-ruby crystal spire
    c.rect(19, 5, 20, 10, rd[3])
    c.vline(18, 7, 9, rd[2])
    c.vline(21, 7, 9, rd[2])

    c.outline_silhouette(dw[0], 3, 2, 28, 46)
    c.shadow_under(5, 28, 45, 46, kr[0])

    # Post-outline blazing ruby staff gems & specular glints
    c.rect(10, 5, 12, 7, rd[4])
    c.px(11, 5, rd[5])
    c.px(10, 5, wh[6])

    c.vline(19, 6, 9, rd[4])
    c.px(19, 6, rd[5])
    c.px(19, 5, wh[6])
    c.px(20, 7, og[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-occ-alt", 4, 3, "Class A", make_occ_alt),
    ("gm-w03-occ-orb", 2, 3, "Class A", make_occ_orb),
    ("gm-w03-occ-bks", 2, 3, "Class A", make_occ_bks),
    ("gm-w03-occ-brz", 2, 3, "Class A", make_occ_brz),
    ("gm-w03-occ-mir", 2, 4, "Class A", make_occ_mir),
    ("gm-w03-occ-tbl", 3, 2, "Class B", make_occ_tbl),
    ("gm-w03-occ-cnd", 2, 3, "Class A", make_occ_cnd),
    ("gm-w03-occ-bwl", 2, 2, "Class B", make_occ_bwl),
    ("gm-w03-occ-shf", 3, 3, "Class A", make_occ_shf),
    ("gm-w03-occ-stf", 2, 3, "Class A", make_occ_stf),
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
    cell_w, cell_h = 336, 416
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b02 Dark Magic & Necromancy Rituals (4x QA | gothic-manor.json)",
        fill=(228, 234, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 30, 44, 255),
            outline=(62, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 45, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 56, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 40, 56, 255), outline=(108, 122, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(232, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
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

    verify_against_catalog("gm03_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
