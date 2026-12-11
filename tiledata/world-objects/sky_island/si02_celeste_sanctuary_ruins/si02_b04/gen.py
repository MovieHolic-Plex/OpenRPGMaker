#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b04.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b04
Title: 부유 에테르 수정·프리즘 첨탑·광선 중계기·부유 제단 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

INK_DARK = R["ink"][0]
INK_MID = R["ink"][1]
SHADOW_COL = R["stone"][1]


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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def thick_line(self, x0: float, y0: float, x1: float, y1: float, r: float, col: RGBA) -> None:
        steps = max(int(abs(x1 - x0)), int(abs(y1 - y0)), 1) * 2
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        tilt_deg: float = 0.0,
        arc_start: float = 0.0,
        arc_end: float = 360.0,
    ) -> None:
        rad = math.radians(tilt_deg)
        ct, st = math.cos(rad), math.sin(rad)
        steps = 140
        for i in range(steps + 1):
            deg = arc_start + (arc_end - arc_start) * i / steps
            a = math.radians(deg)
            ex = rx * math.cos(a)
            ey = ry * math.sin(a)
            x = int(round(cx + ex * ct - ey * st))
            y = int(round(cy + ex * st + ey * ct))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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

    def sparkle(self, cx: int, cy: int, core: RGBA, ray: RGBA) -> None:
        self.px(cx, cy, core)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.px(cx + dx, cy + dy, ray)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_marble_base_34(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 4) -> None:
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]
    c.chamfer_rect(x0 - 2, y1 - 3, x1 + 2, y1, 1, CW[2])
    c.chamfer_rect(x0 - 2, y1 - 3, x1 + 2, y1 - 2, 1, W[5])
    ys = min(y1 - 3, y0 + top_h)
    c.chamfer_rect(x0, y0, x1, ys, 2, W[6])
    width = max(1, x1 - x0)
    for y in range(ys + 1, y1 - 2):
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            c.px(x, y, W[5] if t < 0.24 else (W[4] if t < 0.65 else (CW[3] if t < 0.85 else CW[2])))
    c.hline(x0 + 1, x1 - 1, ys + 1, G[4])
    c.px(x0 + 2, ys + 1, Y[5])


# ---------------------------------------------------------------------------
# 10 Levitating Aether Crystal & Sanctuary Relics for Batch si02_b04
# ---------------------------------------------------------------------------

def make_aet_spr() -> Canvas:
    """si-w02-aet-spr (3x5 = 48x80): Monumental double-pointed luminous cyan crystal obelisk levitating above marble base."""
    c = Canvas(3, 5)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Carved 3/4 white-marble receptor base (y=61..77) with glowing cyan energy basin
    draw_marble_base_34(c, 9, 61, 38, 77, top_h=4)
    c.ellipse(23.5, 63.0, 9.5, 2.0, TL[4])
    c.hline(18, 29, 63, GL[6])
    # Upward golden resonance claws flanking basin edges
    c.poly([(9, 62), (12, 57), (14, 62)], Y[5])
    c.poly([(38, 62), (35, 57), (33, 62)], G[4])

    # Crisp 6px transparent air gap (y=51..56) so the crystal obelisk genuinely levitates!
    # Monumental double-pointed 3-facet hexagonal cyan crystal obelisk (y=3..50, x=15..32)
    # Upper pyramid (y=3..14), hexagonal body (y=14..39), lower inverted pyramid point (y=39..50)
    # Left bright facet, center luminous teal-cyan facet, right deep facet
    # Upper tip facets:
    c.poly([(23.5, 3.0), (19.0, 14.0), (15.0, 14.0)], GL[6])
    c.poly([(23.5, 3.0), (28.0, 14.0), (19.0, 14.0)], TL[4])
    c.poly([(23.5, 3.0), (32.0, 14.0), (28.0, 14.0)], GL[3])
    # Main vertical crystal facets:
    c.rect(15, 14, 19, 39, GL[6])
    c.vline(16, 14, 39, W[6])
    c.rect(20, 14, 27, 39, TL[4])
    c.rect(21, 16, 25, 36, TL[5])
    c.vline(23, 18, 34, GL[6])
    c.rect(28, 14, 32, 39, GL[3])
    c.vline(31, 14, 39, TL[2])
    # Lower inverted crystal point (y=39..50):
    c.poly([(15.0, 39.0), (19.5, 39.0), (23.5, 50.0)], GL[5])
    c.poly([(19.5, 39.0), (27.5, 39.0), (23.5, 50.0)], TL[3])
    c.poly([(27.5, 39.0), (32.0, 39.0), (23.5, 50.0)], TL[2])
    c.line(15, 39, 23, 49, W[6])
    c.line(23, 3, 19, 14, W[6])

    # Floating golden rune collar encircling crystal waist (y=25..29)
    c.rect(13, 26, 34, 28, G[4])
    c.hline(14, 33, 26, Y[5])
    for rx in (16, 21, 26, 31):
        c.px(rx, 27, W[6] if rx < 27 else GL[6])

    # Two tiny orbiting crystal satellite shards left & right (x=8..10, y=20..24 and x=37..39, y=32..36)
    c.poly([(9, 19), (11, 22), (9, 25), (7, 22)], GL[6])
    c.px(9, 21, W[6])
    c.poly([(38, 31), (40, 34), (38, 37), (36, 34)], TL[4])
    c.px(38, 33, GL[6])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 78)
    c.shadow_ellipse(23.5, 78.2, 17.5, 1.4, SHADOW_COL)
    c.sparkle(23, 54, W[6], TL[5])
    c.sparkle(17, 10, W[6], GL[6])
    return c


def make_aet_alt() -> Canvas:
    """si-w02-aet-alt (4x3 = 64x48): White-marble sanctuary altar crowned by hovering golden rings & bright teal gem."""
    c = Canvas(4, 3)
    W, CW, G, Y, B, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]

    # Broad 3/4 white-marble sanctuary altar (x=5..58, y=24..45)
    draw_marble_base_34(c, 6, 24, 57, 45, top_h=5)
    # Fluted front colonnettes on left & right altar bays
    for fx in (10, 14, 18, 45, 49, 53):
        c.vline(fx, 31, 41, CW[3] if fx < 32 else CW[2])

    # Draped azure-and-gold liturgical altar cloth runner over center front (x=25..38, y=25..43)
    c.rect(25, 25, 38, 42, B[3])
    c.rect(26, 25, 36, 29, B[4])
    c.frame(25, 29, 38, 42, G[4])
    c.hline(26, 37, 25, B[5])
    # Golden star crest embroidered on altar cloth
    c.hline(29, 34, 35, Y[5])
    c.vline(31, 33, 38, Y[5])
    c.vline(32, 33, 38, G[4])
    c.rect(31, 35, 32, 36, GL[6])

    # Glowing teal energy channels inlaid into the sunlit marble mensa top plane (y=26..27)
    c.hline(11, 23, 26, TL[4])
    c.hline(40, 52, 26, TL[4])
    c.px(22, 26, GL[6])
    c.px(41, 26, GL[6])

    # Clean transparent levitation gap at y=19..23!
    # Hovering golden crossing halo rings + bright teal diamond gem at (cx=31.5, cy=11.0)
    c.ellipse_ring(31.5, 11.5, 13.5, 4.2, G[4], tilt_deg=-10.0)
    c.ellipse_ring(31.5, 11.0, 13.5, 4.2, Y[5], tilt_deg=-10.0, arc_start=170.0, arc_end=350.0)
    c.ellipse_ring(31.5, 11.5, 9.5, 3.2, Y[4], tilt_deg=14.0)

    # Radiant faceted teal gem suspended inside rings
    c.poly([(31.5, 4.0), (36.0, 11.0), (31.5, 18.0), (27.0, 11.0)], TL[4])
    c.poly([(31.5, 4.0), (31.5, 18.0), (27.0, 11.0)], GL[6])
    c.rect(30, 9, 32, 12, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 62, 46)
    c.shadow_ellipse(31.5, 46.2, 27.0, 1.4, SHADOW_COL)
    c.sparkle(22, 15, W[6], Y[5])
    c.sparkle(41, 8, W[6], TL[5])
    c.px(31, 21, GL[6])
    return c


def make_aet_rel() -> Canvas:
    """si-w02-aet-rel (2x4 = 32x64): Slender marble-and-gold pylon cradling a floating diamond prism beaming pale light."""
    c = Canvas(2, 4)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # 3/4 stepped marble pylon base (y=50..61)
    draw_marble_base_34(c, 6, 50, 25, 61, top_h=3)

    # Fluted marble & gold central lower column (x=10..21, y=35..50)
    for y in range(35, 51):
        for x in range(10, 22):
            t = (x - 10) / 11.0
            c.px(x, y, W[6] if x in (11, 14) else (W[5] if t < 0.55 else (CW[3] if t < 0.8 else CW[2])))
    c.rect(9, 34, 22, 36, G[4])
    c.hline(9, 22, 34, Y[5])

    # Twin slender tuning-fork marble & gold prongs rising left (x=6..9) and right (x=22..25), y=12..34
    c.poly([(9, 34), (6, 28), (6, 12), (9, 12), (9, 27), (12, 34)], W[6])
    c.vline(9, 13, 27, Y[4])
    c.poly([(22, 34), (25, 28), (25, 12), (22, 12), (22, 27), (19, 34)], W[4])
    c.vline(22, 13, 27, G[4])
    # Golden emitter caps at prong tips (y=9..12)
    c.rect(6, 9, 9, 12, Y[5])
    c.rect(22, 9, 25, 12, G[4])

    # Floating diamond crystal prism suspended cleanly between prongs (cx=15.5, cy=20.5)
    c.poly([(15.5, 12.0), (19.5, 20.5), (15.5, 29.0), (11.5, 20.5)], TL[4])
    c.poly([(15.5, 12.0), (15.5, 29.0), (11.5, 20.5)], GL[6])
    c.rect(14, 19, 16, 22, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 62)
    c.shadow_ellipse(15.5, 62.0, 11.5, 1.3, SHADOW_COL)

    # Pale cyan-white relay light beams drawn AFTER outline!
    c.hline(10, 12, 20, GL[6])
    c.hline(19, 21, 20, GL[6])
    c.line(9, 10, 15, 5, GL[6])
    c.line(22, 10, 16, 5, TL[5])
    c.vline(15, 2, 11, W[6])
    c.vline(16, 3, 11, GL[6])
    c.sparkle(15, 4, W[6], Y[5])
    return c


def make_aet_clt() -> Canvas:
    """si-w02-aet-clt (3x3 = 48x48): Radiant cluster of sky-cyan and white prismatic crystals erupting from mossy white stone."""
    c = Canvas(3, 3)
    W, CW, ST, MS, FL, TL, GL = (
        R["white"], R["coolwhite"], R["stone"], R["moss"], R["foliage"], R["teal"], R["glass"]
    )

    # Mossy white sanctuary stone bed (x=5..42, y=31..44) in 3/4 perspective
    c.ellipse(23.5, 38.5, 18.5, 6.2, CW[2])
    c.ellipse(22.5, 37.0, 17.5, 5.5, W[4])
    c.ellipse(19.5, 36.0, 13.0, 4.2, W[5])
    # Sculpted limestone boulders at front-left & front-right
    c.ellipse(12.5, 39.5, 6.0, 3.8, W[5])
    c.ellipse(34.0, 39.5, 6.5, 3.8, CW[3])
    # Lush emerald-celestial moss cushions blanketing stone crevices
    for mx, my, rx, ry in ((14.0, 36.5, 5.0, 2.2), (31.5, 37.0, 5.5, 2.4), (23.0, 41.0, 6.5, 2.0)):
        c.ellipse(mx, my, rx, ry, MS[3])
        c.ellipse(mx - 0.8, my - 0.5, rx * 0.65, ry * 0.65, FL[5])

    # Helper for angled 3-plane prismatic crystal spire
    def crystal_spire(bx: float, by: float, tx: float, ty: float, hw: float, is_white: bool) -> None:
        dx, dy = tx - bx, ty - by
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length, dx / length
        # Neck point 28% down from tip
        kx, ky = tx - dx * 0.28, ty - dy * 0.28
        p_tip = (tx, ty)
        p_kl = (kx - nx * hw * 0.85, ky - ny * hw * 0.85)
        p_kc = (kx, ky)
        p_kr = (kx + nx * hw * 0.85, ky + ny * hw * 0.85)
        p_bl = (bx - nx * hw, by - ny * hw)
        p_bc = (bx, by)
        p_br = (bx + nx * hw, by + ny * hw)
        if is_white:
            c_left, c_mid, c_right, c_top = W[6], GL[6], CW[3], W[6]
        else:
            c_left, c_mid, c_right, c_top = GL[6], TL[4], GL[3], W[6]
        c.poly([p_kl, p_kc, p_bc, p_bl], c_left)
        c.poly([p_kc, p_kr, p_br, p_bc], c_right)
        c.poly([p_tip, p_kc, p_kl], c_top)
        c.poly([p_tip, p_kr, p_kc], c_mid)
        c.line(int(round(p_bl[0])), int(round(p_bl[1])), int(round(p_kl[0])), int(round(p_kl[1])), W[6])

    # Back-left pure-white quartz spire & back-right sky-cyan spire
    crystal_spire(16.0, 35.0, 8.0, 12.0, 3.8, is_white=True)
    crystal_spire(31.0, 35.0, 39.5, 11.0, 4.0, is_white=False)
    # Tall monumental central sky-cyan spire
    crystal_spire(23.5, 36.5, 23.0, 3.5, 5.2, is_white=False)
    # Two foreground smaller white & cyan crystal points overlapping base
    crystal_spire(18.0, 39.0, 13.5, 23.0, 3.0, is_white=False)
    crystal_spire(29.0, 39.5, 34.5, 24.0, 2.8, is_white=True)

    # Re-touch foreground moss tufts around crystal roots
    c.hline(17, 21, 39, FL[5])
    c.hline(26, 30, 40, MS[4])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 45.5, 19.5, 1.4, SHADOW_COL)
    c.sparkle(23, 5, W[6], GL[6])
    c.sparkle(9, 13, W[6], TL[5])
    c.sparkle(39, 12, W[6], GL[6])
    return c


def make_aet_gtw() -> Canvas:
    """si-w02-aet-gtw (4x4 = 64x64): Circular white-marble and gold portal ring filled with swirling sky-blue veil."""
    c = Canvas(4, 4)
    W, CW, G, Y, B, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]

    cx, cy = 31.5, 26.5
    r_out, r_in = 22.5, 15.8

    # 1. Swirling sky-blue portal veil filling the circular aperture (r <= 16.0)
    for y in range(10, 44):
        for x in range(15, 49):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= r_in + 0.4:
                u = dist / r_in
                ang = math.atan2(dy, dx)
                # Spiral wave pattern
                swirl = math.sin(ang * 3.0 - u * 7.5)
                if u < 0.16:
                    col = W[6]
                elif u < 0.34:
                    col = GL[6] if swirl > -0.2 else TL[5]
                elif swirl > 0.35:
                    col = GL[6] if u < 0.72 else GL[5]
                elif swirl > -0.25:
                    col = B[4] if u < 0.75 else GL[4]
                else:
                    col = GL[3] if u > 0.6 else B[3]
                c.px(x, y, col)

    # 2. Monumental sculpted white-marble & gold circular portal ring (r_in..r_out)
    for y in range(3, 51):
        for x in range(8, 56):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if r_in < dist <= r_out:
                # Inner & outer golden bezels
                if dist < r_in + 1.3 or dist > r_out - 1.2:
                    col = Y[5] if (dx + dy) < 0 else G[4]
                else:
                    # Top-left lit white marble ring body
                    col = W[6] if (dx + dy) < -8 else (W[5] if dx < 8 else (CW[3] if dx < 16 else CW[2]))
                c.px(x, y, col)

    # 8 glowing cyan rune keystones inlaid around the marble ring
    for deg in range(0, 360, 45):
        a = math.radians(deg)
        kx = int(round(cx + 19.2 * math.cos(a)))
        ky = int(round(cy + 19.2 * math.sin(a)))
        c.rect(kx - 1, ky - 1, kx + 1, ky + 1, G[4])
        c.px(kx, ky, GL[6] if deg != 270 else W[6])
    # Top sunburst crown keystone
    c.poly([(29, 2), (34, 2), (33, 7), (30, 7)], Y[5])
    c.rect(31, 3, 32, 5, GL[6])

    # 3. Heavy 3/4 stepped white-marble & gold sanctuary threshold dais at bottom (x=6..57, y=46..61)
    # Winged golden buttress cradles gripping the ring flanks (y=40..49)
    c.poly([(11, 39), (19, 44), (19, 49), (9, 49)], Y[4])
    c.poly([(52, 39), (44, 44), (44, 49), (54, 49)], G[4])
    draw_marble_base_34(c, 8, 47, 55, 61, top_h=4)
    # Front central sanctuary steps ascending to portal threshold
    c.rect(21, 51, 42, 61, W[5])
    c.hline(21, 42, 51, W[6])
    c.hline(22, 41, 53, G[4])
    c.rect(21, 54, 42, 55, CW[3])
    c.hline(21, 42, 56, W[6])
    c.hline(22, 41, 58, G[4])
    c.rect(21, 59, 42, 60, CW[2])
    # Glowing cyan reflection strip on top landing directly below portal veil
    c.hline(23, 40, 48, TL[4])
    c.hline(26, 37, 49, GL[6])

    c.outline_silhouette(INK_DARK, 1, 0, 62, 62)
    c.shadow_ellipse(31.5, 62.0, 26.5, 1.4, SHADOW_COL)
    c.sparkle(31, 26, W[6], GL[6])
    return c


def make_aet_orb() -> Canvas:
    """si-w02-aet-orb (2x3 = 32x48): Four-clawed gilded marble pedestal suspending a bright swirling azure energy sphere."""
    c = Canvas(2, 3)
    W, CW, G, Y, B, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]

    # Stepped 3/4 fluted white-marble pedestal (y=28..45)
    draw_marble_base_34(c, 6, 28, 25, 45, top_h=3)
    for fx in (10, 14, 17, 21):
        c.vline(fx, 33, 41, CW[3] if fx < 16 else CW[2])

    # Four curving gilded-brass claws rising from pedestal corners (y=16..29)
    # Back claws
    c.line(11, 28, 10, 18, Y[4])
    c.line(20, 28, 21, 18, G[3])
    # Foreground outer claws curving inward around open air cradle
    c.poly([(7, 29), (5, 21), (7, 15), (9, 17), (8, 22), (10, 29)], Y[5])
    c.poly([(24, 29), (26, 21), (24, 15), (22, 17), (23, 22), (21, 29)], G[4])

    # Swirling azure energy sphere suspended cleanly in air at (cx=15.5, cy=14.0, r=7.0)
    cx, cy, rad = 15.5, 14.0, 6.8
    for y in range(6, 23):
        for x in range(8, 24):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d <= rad:
                u = d / rad
                swirl = math.sin(math.atan2(dy, dx) * 2.0 - u * 5.0)
                if u < 0.25:
                    col = W[6]
                elif swirl > 0.25:
                    col = GL[6] if u < 0.7 else TL[5]
                elif u < 0.65:
                    col = B[4]
                else:
                    col = B[3] if dx < 0 else B[2]
                c.px(x, y, col)

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 46.0, 11.5, 1.3, SHADOW_COL)
    c.sparkle(13, 11, W[6], GL[6])
    c.px(15, 24, GL[6])  # levitation mote in air gap below orb
    return c


def make_aet_anc() -> Canvas:
    """si-w02-aet-anc (3x4 = 48x64): Massive rune-banded marble anchor monolith pulsing with teal levitation veins."""
    c = Canvas(3, 4)
    W, CW, G, Y, CH, TL, GL = (
        R["white"], R["coolwhite"], R["orange"], R["yellow"], R["cha"], R["teal"], R["glass"]
    )

    # Heavy 3/4 stepped anchor foundation plinth (x=6..41, y=48..61)
    draw_marble_base_34(c, 7, 48, 40, 61, top_h=4)
    # 4 gilded anchor clamps bolting monolith into base corners
    for bx0, bx1, col_b in ((9, 12, Y[5]), (35, 38, G[4])):
        c.rect(bx0, 46, bx1, 52, col_b)

    # Massive tapered octagonal white-marble anchor monolith (y=5..50)
    # Top 3/4 beveled crown slab (y=5..11, x=13..34)
    c.chamfer_rect(13, 5, 34, 11, 3, W[6])
    c.chamfer_rect(16, 6, 31, 9, 2, TL[4])
    c.hline(19, 28, 7, GL[6])

    # Faceted monolith shaft widening slightly from top (x=13..34) to base (x=11..36), y=11..50
    for y in range(11, 50):
        t = (y - 11) / 39.0
        half = int(round(10.5 + t * 2.0))
        x0, x1 = int(round(23.5 - half)), int(round(23.5 + half))
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            col = W[6] if u < 0.22 else (W[5] if u < 0.62 else (CW[3] if u < 0.84 else CW[2]))
            c.px(x, y, col)

    # Pulsing branching teal levitation rune veins carved into the monolith face!
    c.vline(23, 11, 49, TL[4])
    c.vline(24, 11, 49, GL[6])
    # Branching circuit veins
    for vy, dir_x in ((15, -5), (17, 5), (27, -6), (29, 6), (43, -5), (44, 5)):
        c.hline(23, 23 + dir_x, vy, TL[4])
        c.vline(23 + dir_x, vy - 2, vy + 2, GL[6])
    # Central diamond rune seal at y=28..33
    c.poly([(23.5, 25.0), (27.5, 29.0), (23.5, 33.0), (19.5, 29.0)], TL[4])
    c.rect(23, 28, 24, 30, W[6])

    # Two massive riveted gilded-bronze containment bands wrapping the monolith (y=19..22 and y=37..40)
    for by0 in (19, 37):
        c.rect(11, by0, 36, by0 + 3, G[3])
        c.hline(11, 36, by0, Y[5])
        c.hline(11, 36, by0 + 3, CH[3])
        for rx in (14, 19, 28, 33):
            c.px(rx, by0 + 1, Y[5])
        # Center glowing teal rune buckle on each band
        c.rect(22, by0, 25, by0 + 3, TL[4])
        c.rect(23, by0 + 1, 24, by0 + 2, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 46, 62)
    c.shadow_ellipse(23.5, 62.2, 19.5, 1.4, SHADOW_COL)
    c.sparkle(23, 7, W[6], TL[5])
    return c


def make_aet_bwl() -> Canvas:
    """si-w02-aet-bwl (2x2 = 32x32): Fluted white-marble chalice overflowing with luminous sparkling sky-blue mist."""
    c = Canvas(2, 2)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Octagonal 3/4 marble chalice foot & golden stem collar (y=21..29)
    c.chamfer_rect(8, 25, 23, 29, 2, CW[2])
    c.chamfer_rect(8, 25, 23, 27, 2, W[6])
    c.rect(13, 21, 18, 25, W[5])
    c.hline(12, 19, 22, G[4])
    c.px(13, 22, Y[5])

    # Wide fluted white-marble chalice bowl (x=5..26, y=12..21)
    c.ellipse(15.5, 15.5, 10.5, 6.2, W[5])
    # Fluted ribs along bowl underside
    for fx in (8, 11, 14, 17, 20, 23):
        c.vline(fx, 15, 19, W[6] if fx < 15 else CW[3])
    # Gilded chalice lip & brimming 3/4 elliptical sky-blue aether pool (cy=12.5)
    c.ellipse(15.5, 12.5, 10.8, 3.6, G[4])
    c.ellipse(15.5, 12.2, 10.2, 3.2, Y[5])
    c.ellipse(15.5, 12.4, 9.0, 2.5, TL[4])
    c.ellipse(15.2, 12.2, 6.8, 1.8, GL[5])
    c.ellipse(14.8, 12.0, 4.0, 1.1, GL[6])

    # Billowing luminous sky-blue mist plumes rising above bowl & spilling gently over front-left lip!
    for mx, my, rx, ry, col in (
        (15.5, 9.0, 6.5, 3.0, GL[5]),
        (12.5, 7.5, 4.2, 2.8, GL[6]),
        (18.5, 8.0, 4.0, 2.5, TL[5]),
        (15.5, 5.5, 3.2, 2.4, W[6]),
        (9.0, 15.5, 2.0, 2.8, GL[6]),   # mist wisp spilling over front-left rim
    ):
        c.ellipse(mx, my, rx, ry, col)

    c.outline_silhouette(INK_DARK, 1, 1, 30, 30)
    c.shadow_ellipse(15.5, 29.8, 10.0, 1.2, SHADOW_COL)
    c.sparkle(12, 4, W[6], GL[6])
    c.sparkle(20, 5, GL[6], TL[5])
    c.px(8, 19, GL[6])
    return c


def make_aet_stf() -> Canvas:
    """si-w02-aet-stf (2x3 = 32x48): Ornate sanctuary stand holding a radiant gilded staff topped with a cyan crystal."""
    c = Canvas(2, 3)
    W, CW, G, Y, B, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]

    # Ornate 3/4 white-marble & azure-velvet reliquary stand (x=6..25, y=32..45)
    draw_marble_base_34(c, 6, 33, 25, 45, top_h=4)
    c.chamfer_rect(10, 34, 21, 36, 1, B[3])  # azure velvet socket pad
    # Twin golden winged cradle brackets rising from stand top (x=9..11 and x=20..22, y=24..34)
    c.poly([(9, 34), (7, 25), (10, 27), (11, 34)], Y[5])
    c.poly([(22, 34), (24, 25), (21, 27), (20, 34)], G[4])
    c.hline(10, 21, 27, G[4])  # golden retaining clasp bar

    # Radiant gilded staff shaft standing upright (x=15..16, y=14..41)
    c.vline(15, 14, 41, Y[5])
    c.vline(16, 14, 41, G[4])
    # Golden ferrules & butt spike
    c.hline(14, 17, 22, Y[5])
    c.hline(14, 17, 35, Y[5])

    # Swept golden crescent wings & glowing cyan crystal finial at top of staff (y=3..15)
    # Left & right golden wing-crescents cradling crystal
    c.poly([(14, 14), (8, 10), (9, 5), (12, 8), (14, 12)], Y[5])
    c.poly([(17, 14), (23, 10), (22, 5), (19, 8), (17, 12)], G[4])
    # Faceted cyan sunstone-aether crystal floating at (15.5, 8.0)
    c.poly([(15.5, 3.0), (18.5, 8.0), (15.5, 13.0), (12.5, 8.0)], TL[4])
    c.poly([(15.5, 3.0), (15.5, 13.0), (12.5, 8.0)], GL[6])
    c.rect(15, 7, 16, 9, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 46.0, 11.5, 1.3, SHADOW_COL)
    c.sparkle(15, 2, W[6], GL[6])
    c.px(7, 7, Y[5])
    c.px(24, 7, Y[5])
    return c


def make_aet_chm() -> Canvas:
    """si-w02-aet-chm (3x3 = 48x48): Three small carved white-marble rune stones hovering in staggered vertical harmony."""
    c = Canvas(3, 3)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Low 3/4 white-marble sanctuary resonance pad at bottom (x=6..41, y=36..45)
    draw_marble_base_34(c, 7, 36, 40, 45, top_h=4)
    # Three small glowing cyan projection nodes on pad top plane directly under the 3 hovering stones
    for nx in (12, 23, 34):
        c.rect(nx - 1, 38, nx + 2, 39, TL[4])
        c.px(nx, 38, GL[6])

    # Helper for a carved 3/4 hovering white-marble rune ring-stone
    def draw_rune_ring_stone(cx_s: int, cy_s: int, r_s: float) -> None:
        # 3D marble ring thickness on right/bottom
        c.ellipse(cx_s + 0.8, cy_s + 0.8, r_s, r_s * 1.15, CW[2])
        c.ellipse(cx_s, cy_s, r_s, r_s * 1.15, W[5])
        c.ellipse(cx_s - 0.5, cy_s - 0.5, r_s * 0.85, r_s * 1.0, W[6])
        # Golden crown cap on top of hovering rune stone
        c.hline(cx_s - 2, cx_s + 2, int(round(cy_s - r_s * 1.15)), Y[5])
        c.hline(cx_s - 2, cx_s + 2, int(round(cy_s + r_s * 1.1)), G[4])
        # Pierced glowing cyan rune core inside stone ring!
        c.ellipse(cx_s, cy_s, r_s * 0.42, r_s * 0.5, TL[4])
        c.px(cx_s, cy_s, W[6])
        c.px(cx_s - 1, cy_s, GL[6])

    # Three hovering rune stones in staggered vertical harmony (all cleanly separated from pad & each other!)
    draw_rune_ring_stone(12, 25, 4.4)   # Left (lower-mid hover)
    draw_rune_ring_stone(23, 12, 5.2)   # Center (highest hover)
    draw_rune_ring_stone(35, 20, 4.6)   # Right (upper-mid hover)

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 46.0, 18.5, 1.3, SHADOW_COL)
    # Delicate levitation sparkles in the air gaps AFTER outline
    c.sparkle(23, 27, W[6], TL[5])
    c.px(12, 33, GL[6])
    c.px(35, 30, GL[6])
    c.px(18, 17, Y[5])
    c.px(29, 15, Y[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-aet-spr", 3, 5, "A", make_aet_spr),
    ("si-w02-aet-alt", 4, 3, "A", make_aet_alt),
    ("si-w02-aet-rel", 2, 4, "A", make_aet_rel),
    ("si-w02-aet-clt", 3, 3, "A", make_aet_clt),
    ("si-w02-aet-gtw", 4, 4, "A", make_aet_gtw),
    ("si-w02-aet-orb", 2, 3, "A", make_aet_orb),
    ("si-w02-aet-anc", 3, 4, "A", make_aet_anc),
    ("si-w02-aet-bwl", 2, 2, "B", make_aet_bwl),
    ("si-w02-aet-stf", 2, 3, "A", make_aet_stf),
    ("si-w02-aet-chm", 3, 3, "A", make_aet_chm),
]


# ---------------------------------------------------------------------------
# Strict Validation & 4x QA Preview Sheet
# ---------------------------------------------------------------------------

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


def build_preview_4x(batch_title: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 340, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 10), batch_title, fill=(235, 244, 255, 255))

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(62, 82, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 122, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(104, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 216, 255))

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

    verify_against_catalog("si02_b04", generated)
    build_preview_4x(
        "SI02 Celeste Sanctuary Ruins - Batch si02_b04 Levitating Aether Spires, Prisms, Portal & Relics (4x QA)",
        generated,
    )
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
