#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu03_b07.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b07
Title: 설산 북해빙궁·빙정·얼음 제단 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-ice-thrn — 48x64px (3x4, Class A)
# 북해빙궁 투명 만년설 빙정 옥좌 — Faceted crystalline pale-blue ice palace throne
# sculpted with jagged frosty spires.
# ---------------------------------------------------------------------------
def make_ice_thrn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    gls = R["glass"]
    blu = R["blue"]
    til = R["tile"]
    cwh = R["coolwhite"]
    whi = R["white"]
    tea = R["teal"]
    nav = R["navy"]
    kaw = R["kawara"]

    # Ground contact shadow & frost spread at base
    c.ellipse(23.5, 58.0, 21.5, 4.2, kaw[0])
    c.hline(6, 41, 61, gls[0])

    # --- Two-Tiered Faceted Hexagonal Ice Dais (y=46..60) ---
    # Tier 1: Wide outer hexagonal ice dais (x=3..44, y=51..60)
    t1_top = [(9, 51), (38, 51), (44, 54), (39, 56), (8, 56), (3, 54)]
    c.polygon([(x, y + 4) for x, y in t1_top], gls[0])
    c.polygon(t1_top, cwh[4])
    # Top-left bright frost bevel on outer dais
    c.hline(9, 37, 51, gls[0])
    c.hline(10, 36, 52, whi[6])
    c.line(4, 54, 9, 52, whi[6])
    c.hline(9, 38, 53, cwh[5])
    c.hline(9, 38, 54, gls[6])
    # Front faceted crystal risers of Tier 1 (y=55..59)
    # Left angled riser (x=3..8)
    c.polygon([(3, 54), (8, 56), (8, 59), (3, 57)], gls[5])
    c.line(3, 54, 3, 57, gls[0])
    c.line(3, 57, 8, 60, gls[0])
    # Center front riser (x=8..39, y=56..59)
    c.rect(8, 56, 39, 59, gls[4])
    c.hline(9, 38, 56, gls[6])
    c.hline(9, 24, 57, gls[5])
    c.hline(8, 39, 60, gls[0])
    # Right angled riser (x=39..44)
    c.polygon([(39, 56), (44, 54), (44, 57), (39, 59)], gls[2])
    c.line(44, 54, 44, 57, gls[0])
    c.line(39, 60, 44, 57, gls[0])
    # Vertical facet seams on Tier 1 riser
    for sx in (8, 18, 29, 39):
        c.vline(sx, 56, 59, gls[1] if sx >= 29 else gls[3])
        if sx in (8, 18):
            c.vline(sx + 1, 56, 58, whi[5])

    # Tier 2: Inner crystalline step (x=7..40, y=46..54)
    t2_top = [(11, 46), (36, 46), (40, 49), (36, 51), (11, 51), (7, 49)]
    c.polygon([(x, y + 3) for x, y in t2_top], gls[0])
    c.polygon(t2_top, gls[6])
    c.hline(11, 36, 46, gls[0])
    c.hline(12, 34, 47, whi[6])
    c.hline(11, 35, 48, cwh[5])
    # Front riser of Tier 2 (y=51..53)
    c.rect(11, 51, 36, 53, gls[3])
    c.hline(11, 36, 51, cwh[5])
    c.hline(11, 25, 52, gls[5])
    c.hline(11, 36, 54, gls[1])
    c.polygon([(7, 49), (11, 51), (11, 53), (7, 51)], gls[5])
    c.polygon([(36, 51), (40, 49), (40, 51), (36, 53)], gls[2])
    c.line(7, 49, 7, 52, gls[0])
    c.line(40, 49, 40, 52, gls[0])

    # Helper to draw a jagged, faceted crystal spire for the backrest fan
    def draw_spire(x_tip: int, y_tip: int, x_l: int, x_r: int, y_bot: int, lean: int = 0) -> None:
        xm = x_tip + lean
        # Full dark glacial outline polygon
        c.polygon(
            [(x_tip, y_tip), (x_r + 1, y_bot), (x_l - 1, y_bot)],
            gls[0],
        )
        # Left bright sunlit crystal facet
        c.polygon(
            [(x_tip, y_tip + 1), (xm, y_bot), (x_l, y_bot)],
            gls[6],
        )
        # Right translucent cyan-blue shaded facet
        c.polygon(
            [(x_tip, y_tip + 1), (x_r, y_bot), (xm, y_bot)],
            gls[3],
        )
        # Crisp central diamond ridge & top-left specular edge
        c.line(x_tip, y_tip + 1, x_l, y_bot - 1, cwh[5])
        c.line(x_tip, y_tip + 1, xm, y_bot - 1, whi[6])
        # Diagonal internal crystal refraction gleams
        mid_y = (y_tip + y_bot) // 2
        c.line(max(x_l, xm - 2), mid_y - 2, min(x_r, xm + 2), mid_y + 2, cwh[5])
        c.line(max(x_l, xm - 2), mid_y + 4, min(x_r, xm + 1), mid_y + 7, tea[5])
        # Crisp dark outline edges
        c.line(x_tip, y_tip, x_l - 1, y_bot, gls[0])
        c.line(x_tip, y_tip, x_r + 1, y_bot, gls[0])

    # --- Jagged Frost-Spire Fan Backrest (painter's order: outer -> inner -> center) ---
    # Outer wing crystal shards
    draw_spire(x_tip=5, y_tip=20, x_l=6, x_r=12, y_bot=36, lean=3)
    draw_spire(x_tip=42, y_tip=20, x_l=35, x_r=41, y_bot=36, lean=-3)
    # Mid-outer angled jagged spires
    draw_spire(x_tip=10, y_tip=12, x_l=9, x_r=16, y_bot=37, lean=2)
    draw_spire(x_tip=37, y_tip=12, x_l=31, x_r=38, y_bot=37, lean=-2)
    # Inner tall flanking spires
    draw_spire(x_tip=16, y_tip=6, x_l=13, x_r=21, y_bot=37, lean=1)
    draw_spire(x_tip=31, y_tip=6, x_l=26, x_r=34, y_bot=37, lean=-1)
    # Towering Sovereign Center Spire (apex at y=2!)
    draw_spire(x_tip=23, y_tip=2, x_l=18, x_r=29, y_bot=37, lean=0)
    draw_spire(x_tip=24, y_tip=2, x_l=19, x_r=29, y_bot=37, lean=0)

    # Solid Sculpted Ice Backrest Core Wall uniting the spires (x=12..35, y=17..37)
    c.rect(12, 19, 35, 37, gls[1])
    c.rect(13, 19, 23, 36, gls[5])
    c.rect(24, 19, 34, 36, gls[4])
    # Top-left bright bevels along backrest panels
    c.vline(13, 19, 35, cwh[5])
    c.vline(18, 16, 35, gls[6])
    c.vline(29, 16, 35, gls[2])
    c.vline(34, 19, 35, blu[2])

    # Carved North-Sea Ice Lotus / Diamond Crest Medallion on Upper Backrest (cx=23.5, cy=23)
    c.polygon([(23, 17), (28, 23), (23, 29), (18, 23)], gls[1])
    c.polygon([(23, 18), (27, 23), (23, 28), (19, 23)], tea[4])
    c.polygon([(23, 19), (26, 23), (23, 27), (20, 23)], gls[6])
    c.line(20, 23, 23, 19, whi[6])
    c.rect(22, 22, 24, 24, whi[6])
    c.px(23, 23, tea[5])

    # --- 3/4 Throne Seat Deck & Royal Snow-Wolf Fur Cushion (x=13..34, y=34..48) ---
    # Visible 3/4 horizontal seat cushion plane (y=34..40)
    c.rect(13, 34, 34, 41, gls[0])
    # Indigo wuxia silk brocade trim under white snow-fur pelt
    c.rect(14, 35, 33, 40, nav[3])
    c.hline(14, 33, 35, nav[4])
    # Fluffy white snow-wolf fur seat pad (x=15..32, y=35..39)
    c.rect(15, 35, 32, 39, cwh[4])
    c.rect(15, 35, 29, 38, cwh[5])
    c.hline(16, 28, 35, whi[6])
    c.hline(15, 26, 36, whi[6])
    # Jagged fur overhang tufts draping over front seat lip (y=40..42)
    for fx in (16, 19, 22, 25, 28, 31):
        c.px(fx, 40, whi[6] if fx < 26 else cwh[4])
        c.px(fx + 1, 40, cwh[3])
        if fx in (19, 22, 25):
            c.px(fx, 41, cwh[4])

    # Carved Crystalline Front Seat Apron & Mini Hanging Icicles (x=14..33, y=41..48)
    c.rect(14, 41, 33, 48, gls[0])
    c.rect(15, 42, 32, 47, gls[3])
    c.hline(15, 32, 42, gls[5])
    # Fluted vertical ice columns under seat front
    for vx in (17, 21, 26, 30):
        c.vline(vx, 42, 47, gls[6] if vx < 25 else gls[4])
        c.vline(vx + 1, 42, 47, gls[2])
    # Crisp tiny icicles hanging under seat apron lip
    for ix, ilen in ((16, 2), (20, 3), (24, 4), (27, 3), (31, 2)):
        c.vline(ix, 43, 43 + ilen, whi[6] if ix <= 24 else gls[6])

    # --- Sculpted Faceted Ice-Crystal Armrests (Left x=7..14, Right x=33..40, y=28..49) ---
    for ax0, is_left in ((7, True), (33, False)):
        # Back vertical crystal post joining armrest to backrest (y=26..33)
        bx = ax0 + (2 if is_left else 1)
        c.rect(bx, 26, bx + 4, 33, gls[0])
        c.rect(bx + 1, 25, bx + 3, 26, gls[0])
        c.px(bx + 2, 24, gls[0])
        c.px(bx + 2, 25, whi[6])
        c.rect(bx + 1, 26, bx + 3, 32, gls[6] if is_left else gls[4])
        c.vline(bx + 1, 26, 32, whi[6] if is_left else gls[5])

        # 3/4 Horizontal Armrest Top Plane running back-to-front (y=30..36)
        c.rect(ax0, 30, ax0 + 7, 36, gls[0])
        c.rect(ax0 + 1, 31, ax0 + 6, 35, cwh[5] if is_left else gls[5])
        c.hline(ax0 + 1, ax0 + 5, 31, whi[6])
        c.hline(ax0 + 1, ax0 + 6, 32, whi[6] if is_left else cwh[5])

        # Jutting Faceted Frost-Gem Pommel & Front Vertical Support Pillar (y=35..49)
        c.rect(ax0, 35, ax0 + 7, 49, gls[0])
        # Front faceted crystal head (y=35..40)
        c.rect(ax0 + 1, 35, ax0 + 6, 39, gls[6] if is_left else gls[4])
        c.rect(ax0 + 2, 36, ax0 + 5, 38, tea[5] if is_left else tea[4])
        c.px(ax0 + 2, 36, whi[6])
        # Lower fluted armrest pillar descending to Tier 2 dais (y=40..48)
        c.rect(ax0 + 1, 40, ax0 + 6, 48, gls[4] if is_left else gls[3])
        c.vline(ax0 + 1, 40, 48, whi[6] if is_left else gls[5])
        c.vline(ax0 + 2, 40, 48, gls[6] if is_left else gls[4])
        c.vline(ax0 + 5, 40, 48, gls[2])
        c.vline(ax0 + 6, 40, 48, gls[1])

    # Crisp rime-snow pockets banked at dais corners
    for sx, sy in ((5, 53), (6, 53), (9, 55), (38, 55), (12, 48), (13, 48)):
        c.px(sx, sy, whi[6])
        c.px(sx, sy + 1, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-ice-crys — 48x48px (3x3, Class B)
# 천년 한빙 거대 얼음 수정 군락 — Cluster of translucent sky-blue hexagonal
# ice crystals gleaming with white highlights.
# ---------------------------------------------------------------------------
def make_ice_crys() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    gls = R["glass"]
    blu = R["blue"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kaw = R["kawara"]
    til = R["tile"]

    # Ground contact shadow & frozen dark-slate / snow outcrop bed (y=33..45)
    c.ellipse(23.5, 39.5, 20.5, 6.2, kaw[0])
    c.ellipse(23.5, 38.5, 19.2, 5.2, gls[1])
    c.ellipse(23.0, 37.8, 17.5, 4.4, til[3])

    def draw_hex_prism(
        bx: float,
        by: float,
        tx: float,
        ty: float,
        hw: float,
        cap_h: float,
        bright: bool = True,
    ) -> None:
        """Draw a tilted 3/4 hexagonal translucent ice crystal prism with 3 visible vertical facets and a 3-facet pyramidal apex."""
        # Normalized perpendicular vector (horizontal-ish width across prism)
        dx_a = tx - bx
        dy_a = ty - by
        length = max(1.0, math.hypot(dx_a, dy_a))
        px_v = -dy_a / length
        py_v = dx_a / length
        if px_v < 0:
            px_v, py_v = -px_v, -py_v

        # Shoulder center where shaft meets pyramidal cap
        ux = dx_a / length
        uy = dy_a / length
        sx = tx - ux * cap_h
        sy = ty - uy * cap_h

        # 4 horizontal-ish vertices across hexagonal front (L, ML, MR, R) with slight 3/4 forward drop on center vertices
        def ring_pts(cx_r: float, cy_r: float, scale: float = 1.0, drop: float = 1.6) -> list[tuple[float, float]]:
            w = hw * scale
            p_l = (cx_r - px_v * w, cy_r - py_v * w)
            p_ml = (cx_r - px_v * (w * 0.36), cy_r - py_v * (w * 0.36) + drop)
            p_mr = (cx_r + px_v * (w * 0.38), cy_r + py_v * (w * 0.38) + drop)
            p_r = (cx_r + px_v * w, cy_r + py_v * w)
            return [p_l, p_ml, p_mr, p_r]

        b_pts = ring_pts(bx, by, scale=1.0, drop=1.5)
        s_pts = ring_pts(sx, sy, scale=0.94, drop=1.4)
        apex = (tx, ty)

        # Outer 1px dark glacial outline hull
        o_b = ring_pts(bx, by + 0.6, scale=1.0 + 1.1 / max(hw, 1.0), drop=1.7)
        o_s = ring_pts(sx, sy, scale=0.94 + 1.1 / max(hw, 1.0), drop=1.5)
        o_apex = (tx + ux * 1.1, ty + uy * 1.1)
        c.polygon([o_apex, o_s[3], o_b[3], o_b[2], o_b[1], o_b[0], o_s[0]], gls[0])

        # 3 Vertical Hexagonal Shaft Facets:
        # Left lit facet
        c.polygon([s_pts[0], s_pts[1], b_pts[1], b_pts[0]], cwh[5] if bright else gls[6])
        # Center translucent sky-blue facet
        c.polygon([s_pts[1], s_pts[2], b_pts[2], b_pts[1]], gls[5] if bright else gls[4])
        # Right deep glacial-blue shaded facet
        c.polygon([s_pts[2], s_pts[3], b_pts[3], b_pts[2]], gls[3] if bright else gls[2])

        # Internal translucent depth gradient (darker icy blue near base, luminous near top)
        mid_bx = (bx * 0.62 + sx * 0.38)
        mid_by = (by * 0.62 + sy * 0.38)
        m_pts = ring_pts(mid_bx, mid_by, scale=0.97, drop=1.45)
        c.polygon([m_pts[1], m_pts[2], b_pts[2], b_pts[1]], gls[4] if bright else blu[3])
        c.polygon([m_pts[2], m_pts[3], b_pts[3], b_pts[2]], blu[2] if bright else gls[1])

        # 3 Pyramidal Apex Cap Facets (3/4 visible top facets catching alpine sunlight!)
        c.polygon([apex, s_pts[1], s_pts[0]], whi[6] if bright else cwh[5])
        c.polygon([apex, s_pts[2], s_pts[1]], gls[6] if bright else gls[5])
        c.polygon([apex, s_pts[3], s_pts[2]], gls[4] if bright else blu[3])

        # Crisp specular white facet ridges & diagonal crystal reflection streaks
        c.line(int(round(apex[0])), int(round(apex[1])), int(round(s_pts[1][0])), int(round(s_pts[1][1])), whi[6])
        c.line(int(round(s_pts[1][0])), int(round(s_pts[1][1])), int(round(b_pts[1][0])), int(round(b_pts[1][1])), whi[6] if bright else gls[6])
        c.line(int(round(s_pts[0][0])), int(round(s_pts[0][1])), int(round(s_pts[1][0])), int(round(s_pts[1][1])), whi[6])
        c.line(int(round(s_pts[1][0])), int(round(s_pts[1][1])), int(round(s_pts[2][0])), int(round(s_pts[2][1])), cwh[5])
        c.line(int(round(s_pts[2][0])), int(round(s_pts[2][1])), int(round(b_pts[2][0])), int(round(b_pts[2][1])), gls[2])

        # Diagonal internal glint band across center facet
        gx0 = int(round((s_pts[1][0] * 0.65 + b_pts[1][0] * 0.35)))
        gy0 = int(round((s_pts[1][1] * 0.65 + b_pts[1][1] * 0.35)))
        gx1 = int(round((s_pts[2][0] * 0.45 + b_pts[2][0] * 0.55)))
        gy1 = int(round((s_pts[2][1] * 0.45 + b_pts[2][1] * 0.55)))
        c.line(gx0, gy0, gx1, gy1, whi[6] if bright else tea[5])

        # Re-enforce crisp outer dark non-black silhouette lines
        c.line(int(round(o_apex[0])), int(round(o_apex[1])), int(round(o_s[0][0])), int(round(o_s[0][1])), gls[0])
        c.line(int(round(o_apex[0])), int(round(o_apex[1])), int(round(o_s[3][0])), int(round(o_s[3][1])), gls[0])
        c.line(int(round(o_s[0][0])), int(round(o_s[0][1])), int(round(o_b[0][0])), int(round(o_b[0][1])), gls[0])
        c.line(int(round(o_s[3][0])), int(round(o_s[3][1])), int(round(o_b[3][0])), int(round(o_b[3][1])), gls[0])

    # --- Back-to-Front Cluster of 7 Hexagonal Millennial Ice Crystals ---
    # 1. Back-left angled crystal
    draw_hex_prism(bx=16.0, by=35.0, tx=10.0, ty=10.0, hw=4.2, cap_h=5.5, bright=False)
    # 2. Back-right angled crystal
    draw_hex_prism(bx=30.0, by=35.0, tx=36.0, ty=11.0, hw=4.3, cap_h=5.5, bright=False)
    # 3. Towering Sovereign Central Hexagonal Crystal (hero prism!)
    draw_hex_prism(bx=23.0, by=39.0, tx=22.0, ty=3.0, hw=5.8, cap_h=7.0, bright=True)
    # 4. Mid-left outward-jutting crystal
    draw_hex_prism(bx=14.0, by=39.0, tx=5.0, ty=19.0, hw=4.0, cap_h=5.0, bright=True)
    # 5. Mid-right tall leaning crystal
    draw_hex_prism(bx=32.0, by=40.0, tx=41.0, ty=17.0, hw=4.4, cap_h=5.5, bright=True)
    # 6. Front-left sharp crystal shard
    draw_hex_prism(bx=18.0, by=42.0, tx=13.0, ty=26.0, hw=3.4, cap_h=4.2, bright=True)
    # 7. Front-right sharp crystal shard
    draw_hex_prism(bx=28.0, by=42.0, tx=33.0, ty=27.0, hw=3.5, cap_h=4.2, bright=True)

    # --- Crusty Snowdrifts & Frost Pockets Banking the Crystal Roots (y=36..44) ---
    snow_clumps = [
        (9, 39, 4), (14, 41, 5), (22, 42, 6), (30, 42, 5), (36, 40, 4),
    ]
    for sx, sy, sw in snow_clumps:
        c.hline(sx, sx + sw, sy + 2, kaw[0])
        c.hline(sx, sx + sw, sy + 1, cwh[3])
        c.hline(sx, sx + sw - 1, sy, cwh[5])
        c.hline(sx + 1, sx + sw - 2, sy - 1, whi[6])

    # Crisp pure-white star-glint highlights on crystal apexes
    for gx, gy in ((22, 5), (21, 6), (10, 12), (36, 13), (6, 20), (40, 18)):
        c.px(gx, gy, whi[6])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-ice-pine — 64x64px (4x4, Class B)
# 눈 소복이 쌓인 설산 전나무(클러스터) — Evergreen alpine spruce laden with
# layered snowy-white bough clusters (CRITICAL: tiered jagged pine boughs
# dusted with layered snow clusters, NEVER a smooth cone or oval).
# ---------------------------------------------------------------------------
def make_ice_pine() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    fol = R["foliage"]
    mid = R["midori"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    whi = R["white"]
    til = R["tile"]
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    kaw = R["kawara"]

    # Irregular grounded shadow & snowy forest-floor drift around roots (y=52..61)
    c.ellipse(31.5, 56.5, 24.5, 5.0, kaw[0])
    # Jagged snow mounds around base roots (not a smooth oval)
    for bx, bw, by in ((10, 11, 56), (19, 14, 58), (32, 15, 58), (44, 10, 56)):
        c.rect(bx, by, bx + bw, by + 2, kaw[0])
        c.hline(bx + 1, bx + bw - 1, by, cwh[3])
        c.hline(bx + 1, bx + bw - 2, by - 1, cwh[5])
        c.hline(bx + 2, bx + bw - 3, by - 2, whi[6])

    # Gnarled Dark Alpine Spruce Trunk & Flared Roots visible beneath lower boughs (x=27..36, y=44..59)
    c.rect(28, 44, 35, 57, dwd[0])
    # Flared left & right roots gripping snow bank
    c.line(28, 53, 24, 57, dwd[0])
    c.line(29, 53, 25, 57, wod[2])
    c.line(35, 53, 39, 57, dwd[0])
    c.line(34, 53, 38, 57, dwd[2])
    for ty in range(45, 57):
        c.px(29, ty, wod[3])
        c.px(30, ty, wod[4] if ty % 3 != 0 else wod[2])
        c.px(31, ty, wod[2])
        c.px(32, ty, dwd[3])
        c.px(33, ty, dwd[2])
        c.px(34, ty, dwd[1])

    # Shadowed central interior spine so deep evergreen gaps peek between bough tiers
    for y in range(10, 49):
        half_core = max(2, (y - 8) // 4)
        c.hline(32 - half_core, 32 + half_core, y, fol[0])
        if half_core >= 3:
            c.hline(32 - half_core + 1, 32 + half_core - 1, y, fol[1])

    def draw_jagged_snow_bough(
        cx: int,
        cy: int,
        half_w: int,
        droop_dir: int,
        lit_bias: int = 0,
    ) -> None:
        """Draw one ragged, drooping alpine spruce bough cluster:
        - Serrated hanging pine-needle skirt underneath (fol[0..4], mid[2..4])
        - Irregular pillowy snow-cap mound on top (whi[6], cwh[5], cwh[3], til[5])
        droop_dir: -1 sweeps down-left, 0 hangs front-center, +1 sweeps down-right.
        """
        # Deterministic ragged tooth profile across dx in [-half_w .. +half_w]
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            adx = abs(dx)
            t = adx / max(1.0, float(half_w))
            # Swept bough arch: droops toward outer tip!
            arch_y = cy + int(round((t * t) * 3.2)) + (1 if dx * droop_dir > 2 else 0)

            # Jagged serrated pine-needle tufts hanging below the bough
            # Alternating long & short needle spikes (never a smooth curve!)
            h_seed = (dx * 7 + cx * 13 + cy * 5) % 5
            needle_drop = 3 + (2 if h_seed in (0, 3) else (1 if h_seed == 2 else 0))
            if adx == half_w:
                needle_drop = 2
            y_needle_bot = arch_y + needle_drop

            # Snow thickness on top of this column (thicker near center-left, notched by protruding needles)
            snow_h = max(1, int(round((1.0 - t * 0.72) * 4.2)))
            if h_seed == 4 and adx > 2:
                snow_h = max(1, snow_h - 1)  # jagged notch in snow pillow
            y_snow_top = arch_y - snow_h

            # 1) Top outline over snow pillow (cool dark slate-blue, never black)
            c.px(x, y_snow_top - 1, til[1] if dx <= 0 else kaw[1])

            # 2) Layered snow pillow on upper surface of bough
            is_bright_side = (dx + lit_bias) <= 1
            for sy in range(y_snow_top, arch_y + 1):
                if sy == y_snow_top:
                    scol = whi[6] if is_bright_side else cwh[5]
                elif sy == y_snow_top + 1:
                    scol = whi[6] if (dx + lit_bias) < -1 else (cwh[5] if is_bright_side else cwh[4])
                elif sy < arch_y:
                    scol = cwh[4] if is_bright_side else cwh[3]
                else:
                    # Scalloped snow-to-needle transition shadow
                    scol = cwh[3] if (dx + sy) % 2 == 0 else til[4]
                c.px(x, sy, scol)

            # 3) Ragged drooping evergreen spruce needles below snow cap
            for ny in range(arch_y + 1, y_needle_bot + 1):
                if ny == y_needle_bot:
                    ncol = fol[0]  # crisp dark pine-needle tip outline
                elif ny == arch_y + 1:
                    # Deep cast shadow directly under heavy snow overhang + emerald needle flecks
                    if h_seed in (1, 3) and is_bright_side:
                        ncol = fol[3]
                    else:
                        ncol = fol[1] if is_bright_side else fol[0]
                else:
                    if is_bright_side:
                        ncol = fol[4] if (dx + ny) % 3 == 0 else (mid[3] if h_seed == 2 else fol[2])
                    else:
                        ncol = mid[2] if (dx + ny) % 3 == 0 else fol[1]
                c.px(x, ny, ncol)

        # Crisp lateral pine-needle twigs shooting 2px outward past left/right bough tips!
        if droop_dir <= 0:
            c.px(cx - half_w - 1, cy + 3, fol[2])
            c.px(cx - half_w - 2, cy + 4, fol[0])
            c.px(cx - half_w - 1, cy + 2, cwh[5])
        if droop_dir >= 0:
            c.px(cx + half_w + 1, cy + 3, fol[1])
            c.px(cx + half_w + 2, cy + 4, fol[0])
            c.px(cx + half_w + 1, cy + 2, cwh[3])

        # Poke 2-3 small dark/emerald pine needle tufts UP through the snow crust for authentic texture
        for px_off in (-half_w // 2, 1, half_w // 2 + 1):
            if abs(px_off) < half_w:
                c.px(cx + px_off, cy, fol[3] if px_off <= 0 else mid[2])

    # --- 5 Distinct Jagged Horizontal Alpine Bough Tiers (Bottom -> Top) ---
    # Deep horizontal recesses & asymmetric protruding lateral arms guarantee a tiered conifer silhouette!

    # TIER 5 (Lowest wide heavy skirt, y ~ 43..54, span x=5..58, 5 overlapping bough arms)
    draw_jagged_snow_bough(cx=13, cy=46, half_w=7, droop_dir=-1, lit_bias=2)
    draw_jagged_snow_bough(cx=50, cy=46, half_w=7, droop_dir=1, lit_bias=-2)
    draw_jagged_snow_bough(cx=22, cy=48, half_w=7, droop_dir=-1, lit_bias=1)
    draw_jagged_snow_bough(cx=41, cy=48, half_w=7, droop_dir=1, lit_bias=-1)
    draw_jagged_snow_bough(cx=31, cy=49, half_w=7, droop_dir=0, lit_bias=0)

    # Dark evergreen gap shadow separating Tier 5 and Tier 4 so tiers never merge into a cone
    for gx in range(14, 50):
        if c.get_alpha(gx, 43) > 0 and (gx % 4 != 0):
            c.px(gx, 43, fol[0])

    # TIER 4 (Lower-mid spreading boughs, y ~ 34..44, span x=8..55)
    draw_jagged_snow_bough(cx=16, cy=36, half_w=7, droop_dir=-1, lit_bias=2)
    draw_jagged_snow_bough(cx=47, cy=37, half_w=7, droop_dir=1, lit_bias=-2)
    draw_jagged_snow_bough(cx=25, cy=38, half_w=6, droop_dir=-1, lit_bias=1)
    draw_jagged_snow_bough(cx=38, cy=38, half_w=6, droop_dir=1, lit_bias=-1)
    draw_jagged_snow_bough(cx=32, cy=39, half_w=6, droop_dir=0, lit_bias=0)

    # TIER 3 (Middle jagged alpine boughs, y ~ 25..35, span x=12..51)
    draw_jagged_snow_bough(cx=19, cy=27, half_w=6, droop_dir=-1, lit_bias=2)
    draw_jagged_snow_bough(cx=44, cy=27, half_w=6, droop_dir=1, lit_bias=-2)
    draw_jagged_snow_bough(cx=27, cy=29, half_w=6, droop_dir=-1, lit_bias=1)
    draw_jagged_snow_bough(cx=36, cy=29, half_w=6, droop_dir=1, lit_bias=-1)

    # TIER 2 (Upper shoulder boughs, y ~ 16..26, span x=17..46)
    draw_jagged_snow_bough(cx=23, cy=18, half_w=5, droop_dir=-1, lit_bias=2)
    draw_jagged_snow_bough(cx=40, cy=19, half_w=5, droop_dir=1, lit_bias=-2)
    draw_jagged_snow_bough(cx=31, cy=20, half_w=6, droop_dir=0, lit_bias=1)

    # TIER 1 (Crown cluster + ragged spire leader, y ~ 3..17)
    draw_jagged_snow_bough(cx=27, cy=11, half_w=4, droop_dir=-1, lit_bias=2)
    draw_jagged_snow_bough(cx=36, cy=12, half_w=4, droop_dir=1, lit_bias=-1)
    draw_jagged_snow_bough(cx=31, cy=12, half_w=4, droop_dir=0, lit_bias=1)

    # Jagged vertical alpine spruce leader shoot at very top (x=29..34, y=2..9)
    c.vline(31, 2, 8, fol[0])
    c.vline(32, 3, 8, fol[1])
    # Little snow-dusted leader twigs jutting left & right near apex
    c.px(31, 3, whi[6])
    c.px(30, 4, whi[6])
    c.px(31, 4, cwh[5])
    c.px(32, 5, fol[3])
    c.hline(29, 31, 6, whi[6])
    c.hline(32, 33, 6, cwh[4])
    c.px(28, 7, fol[2])
    c.px(34, 7, fol[1])
    c.px(29, 7, fol[3])
    c.px(33, 7, fol[0])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-ice-lot — 32x32px (2x2, Class B)
# 설산 영약 만년설련(얼음 연꽃) 바위 — Luminous translucent white-and-cyan
# snow lotus blooming atop a frosty boulder.
# ---------------------------------------------------------------------------
def make_ice_lot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    gls = R["glass"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kaw = R["kawara"]
    stn = R["stone"]
    org = R["orange"]

    # Ground contact shadow beneath frosty cliff boulder
    c.ellipse(15.5, 27.5, 13.0, 3.0, kaw[0])

    # --- Angular Frost-Crusted Cliff Boulder (x=3..28, y=15..29) ---
    rock_hull = [(7, 16), (24, 16), (28, 21), (27, 27), (19, 29), (10, 29), (4, 26), (3, 20)]
    c.polygon(rock_hull, kaw[0])
    # Left lit granite/slate facet
    c.polygon([(7, 17), (16, 17), (15, 28), (10, 28), (5, 25), (4, 20)], kaw[4])
    # Center angular rock facet
    c.polygon([(16, 17), (23, 17), (21, 28), (15, 28)], kaw[3])
    # Right shaded rock facet
    c.polygon([(23, 17), (27, 21), (26, 26), (21, 28)], kaw[1])
    # Chiseled rock crags & highlights
    c.line(6, 19, 13, 21, kaw[6])
    c.line(14, 21, 16, 27, kaw[1])
    c.line(16, 21, 22, 20, kaw[5])
    c.line(21, 21, 20, 27, kaw[0])

    # Rime snow ledges & tiny icicles clinging to boulder shoulders (y=15..24)
    c.hline(6, 14, 16, whi[6])
    c.hline(5, 15, 17, cwh[5])
    c.hline(6, 12, 18, cwh[3])
    c.hline(19, 25, 17, cwh[5])
    c.hline(20, 26, 18, cwh[3])
    # Micro-icicles hanging off rock lip
    c.vline(8, 19, 22, gls[6])
    c.px(8, 23, gls[4])
    c.vline(11, 19, 21, cwh[5])
    c.vline(24, 19, 22, gls[5])

    # --- Frosted Jade-Teal Calyx Sepals Spreading Over Rock Crown (y=13..18, x=6..25) ---
    # Left & right outer frost-jade leaves
    c.polygon([(15, 15), (6, 14), (8, 18), (15, 17)], tea[1])
    c.line(7, 15, 13, 16, tea[4])
    c.px(7, 14, tea[5])
    c.polygon([(16, 15), (25, 14), (23, 18), (16, 17)], tea[0])
    c.line(18, 16, 24, 15, tea[3])
    # Front center sepal tips
    c.polygon([(12, 16), (15, 20), (19, 16)], tea[1])
    c.line(13, 17, 15, 19, tea[4])
    c.px(15, 18, tea[5])

    # --- Luminous Translucent White-and-Cyan Millennial Snow Lotus (x=6..25, y=3..17) ---
    # Back outer translucent cyan petals (left, center-back, right)
    # Back-left petal
    c.polygon([(10, 5), (14, 10), (13, 15), (8, 12)], gls[2])
    c.polygon([(10, 6), (13, 10), (12, 14), (9, 12)], gls[5])
    c.px(10, 6, whi[6])
    c.px(10, 7, cwh[5])
    # Back-right petal
    c.polygon([(21, 5), (23, 12), (18, 15), (17, 10)], gls[2])
    c.polygon([(21, 6), (22, 12), (18, 14), (18, 10)], gls[4])
    c.px(21, 6, cwh[5])
    # Center-tall apex back petal
    c.polygon([(15, 2), (19, 8), (16, 14), (12, 8)], gls[2])
    c.polygon([(15, 3), (18, 8), (15, 13), (13, 8)], gls[6])
    c.vline(15, 3, 9, whi[6])
    c.px(16, 4, whi[6])

    # Lateral spreading outer lotus petals (wide left x=5..13, wide right x=18..26)
    c.polygon([(5, 10), (12, 10), (14, 15), (8, 15)], gls[2])
    c.polygon([(6, 11), (12, 11), (13, 14), (8, 14)], cwh[5])
    c.hline(6, 10, 11, whi[6])

    c.polygon([(26, 10), (23, 15), (17, 15), (19, 10)], gls[2])
    c.polygon([(25, 11), (22, 14), (18, 14), (19, 11)], gls[5])
    c.hline(21, 25, 11, cwh[5])

    # Glowing Golden-Cyan Elixir Stamen Heart nestled inside the lotus cup (x=13..18, y=9..13)
    c.rect(13, 9, 18, 13, tea[5])
    c.rect(14, 10, 17, 12, org[5])
    c.px(15, 10, whi[6])
    c.px(16, 11, org[4])

    # Inner upright translucent white-cyan foreground petals cupping the glowing core
    # Front-left inner petal
    c.polygon([(11, 7), (15, 12), (14, 16), (9, 13)], gls[2])
    c.polygon([(11, 8), (14, 12), (13, 15), (10, 13)], whi[6])
    c.px(12, 14, gls[6])
    # Front-right inner petal
    c.polygon([(20, 7), (22, 13), (17, 16), (16, 12)], gls[2])
    c.polygon([(20, 8), (21, 13), (17, 15), (17, 12)], cwh[5])
    c.px(20, 8, whi[6])
    c.px(18, 14, gls[5])
    # Front-center jewel petal
    c.polygon([(15, 9), (18, 13), (15, 17), (13, 13)], gls[2])
    c.polygon([(15, 10), (17, 13), (15, 16), (14, 13)], whi[6])
    c.px(15, 15, gls[6])
    c.px(16, 14, gls[6])

    # Subtle floating ice-qi motes shimmering around the millennial elixir
    for mx, my, mcol in ((5, 5, whi[6]), (25, 4, gls[6]), (3, 14, tea[5]), (28, 13, gls[6])):
        c.px(mx, my, mcol)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-ice-alt — 48x32px (3x2, Class A)
# 빙궁 한기 응축 원형 얼음 제단 — Carved frost-blue stone altar cradling a
# hovering glowing ice-qi orb.
# ---------------------------------------------------------------------------
def make_ice_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gls = R["glass"]
    blu = R["blue"]
    til = R["tile"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kaw = R["kawara"]

    # Ground contact shadow under circular frost-stone altar
    c.ellipse(23.5, 26.5, 20.8, 4.5, kaw[0])

    # --- Lower Circular Carved Frost-Stone Plinth (cx=23.5, top ellipse cy=21.5, bottom cy=25.5) ---
    # Front vertical cylinder wall (y=21..29)
    for dy_step in range(5):
        c.ellipse(23.5, 21.5 + dy_step, 19.5, 5.2, kaw[0])
    for y in range(20, 29):
        for x in range(4, 44):
            dx = (x - 23.5) / 18.5
            dy = (y - 25.0) / 4.4
            in_bot = (dx * dx + dy * dy <= 1.0) and (y >= 21)
            dy_t = (y - 21.5) / 4.4
            in_mid = (abs(x - 23.5) <= 18.5) and (21 <= y <= 25)
            if in_bot or (in_mid and dy_t >= -0.2):
                # Cylindrical frost-stone shading + vertical carved rune niches
                niche = (int(abs(x - 23.5)) in (4, 5, 11, 12)) and (23 <= y <= 26)
                if dx < -0.45:
                    col = til[5] if not niche else gls[4]
                elif dx < 0.15:
                    col = til[4] if not niche else tea[4]
                elif dx < 0.60:
                    col = til[2] if not niche else gls[3]
                else:
                    col = til[1]
                c.px(x, y, col)

    # Lower plinth 3/4 flat top step ring (cy=21.0, rx=19.2, ry=4.8)
    c.ellipse(23.5, 21.0, 19.5, 5.0, kaw[0])
    c.ellipse(23.5, 21.0, 18.6, 4.3, til[5])
    c.ellipse(22.5, 20.6, 16.5, 3.6, cwh[4])

    # --- Upper Circular Ritual Altar Drum & Qi Basin (cy_top=16.5, rx=14.8, ry=4.0) ---
    for dy_step in range(5):
        c.ellipse(23.5, 16.5 + dy_step, 14.8, 4.0, gls[0])
    for y in range(16, 23):
        for x in range(9, 39):
            dx = (x - 23.5) / 13.8
            dy = (y - 20.0) / 3.3
            if (dx * dx + dy * dy <= 1.0 and y >= 17) or (abs(x - 23.5) <= 13.8 and 17 <= y <= 20):
                if dx < -0.4:
                    col = gls[5]
                elif dx < 0.2:
                    col = til[4]
                else:
                    col = til[2]
                c.px(x, y, col)

    # Upper 3/4 Altar Top Ring (visible horizontal ritual table with 8-direction frost compass)
    c.ellipse(23.5, 16.5, 14.8, 4.2, gls[0])
    c.ellipse(23.5, 16.5, 13.8, 3.5, cwh[5])
    # Top-left bright frost rim highlight
    for x in range(12, 26):
        c.px(x, 13 if 17 <= x <= 24 else 14, whi[6])
    # Recessed glowing Ice-Qi Basin in center of altar top
    c.ellipse(23.5, 16.5, 8.8, 2.3, gls[1])
    c.ellipse(23.5, 16.6, 7.6, 1.8, gls[4])
    c.ellipse(23.5, 16.6, 5.2, 1.2, tea[5])
    c.hline(21, 26, 16, whi[6])  # qi reflection directly beneath hovering orb!

    # Etched 8-direction compass notches on upper stone ring
    for rx_p, ry_p in ((11, 16), (36, 16), (16, 14), (31, 14), (16, 19), (31, 19), (23, 20)):
        c.px(rx_p, ry_p, gls[2])

    # --- 4 Curved Crystalline Ice-Claw Prongs Cradling the Orb from the Altar Rim ---
    # Back-left & back-right inner prongs (behind/flanking orb)
    c.polygon([(15, 15), (14, 9), (16, 8), (17, 14)], gls[0])
    c.vline(15, 9, 14, whi[6])
    c.vline(16, 9, 14, gls[5])

    c.polygon([(32, 15), (33, 9), (31, 8), (30, 14)], gls[0])
    c.vline(31, 9, 14, gls[5])
    c.vline(32, 9, 14, gls[3])

    # Front-left & front-right outer crystal prongs curving inward
    c.polygon([(10, 17), (9, 11), (11, 9), (12, 16)], gls[0])
    c.line(10, 11, 11, 16, whi[6])
    c.px(11, 10, whi[6])

    c.polygon([(37, 17), (38, 11), (36, 9), (35, 16)], gls[0])
    c.line(36, 10, 36, 16, gls[6])
    c.line(37, 11, 37, 16, gls[3])

    # --- Hovering Condensed Ice-Qi Orb (cx=23.5, cy=7.5, r=5.4, cleanly hovering above y=16 basin!) ---
    for y in range(1, 14):
        for x in range(17, 31):
            dx = (x - 23.5) / 5.4
            dy = (y - 7.5) / 5.4
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.74:
                    col = gls[1] if (dx + dy > 0.2) else blu[3]
                elif r2 >= 0.44:
                    col = gls[5] if (dx + dy < 0.0) else gls[4]
                elif r2 >= 0.16:
                    col = tea[5] if (dx - dy > 0.1) else gls[6]
                else:
                    col = whi[6]
                c.px(x, y, col)
    # Specular top-left core gleam inside orb
    c.rect(21, 5, 23, 6, whi[6])
    c.px(24, 5, whi[6])

    # Spiraling frost-qi ribbons & motes around the hovering orb
    for qx, qy, qcol in (
        (16, 6, gls[6]), (17, 4, tea[5]), (30, 5, gls[5]), (31, 7, tea[5]),
        (19, 13, gls[6]), (28, 13, gls[5]), (13, 6, whi[6]), (34, 5, gls[6]),
    ):
        c.px(qx, qy, qcol)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-ice-braz — 32x32px (2x2, Class A)
# 따뜻한 모피 깔린 빙궁 놋쇠 화로 — Ornate silver-trimmed bronze brazier
# blazing warmly against icy floors.
# ---------------------------------------------------------------------------
def make_ice_braz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kur = R["kuro"]

    # --- Thick Snow-Wolf / Bear Fur Pelt Rug Spread Beneath Brazier (x=2..29, y=18..30) ---
    # Pelt body ellipse + 4 splayed paw/corner fur lobes
    c.ellipse(15.5, 24.5, 12.5, 5.2, dwd[0])
    for lx, ly in ((5.5, 20.5), (25.5, 20.5), (4.5, 27.0), (26.5, 27.0)):
        c.ellipse(lx, ly, 3.2, 2.0, dwd[0])
        c.ellipse(lx, ly, 2.2, 1.2, ced[4])
    c.ellipse(15.5, 24.3, 11.4, 4.3, ced[3])
    c.ellipse(15.2, 24.0, 9.8, 3.5, ced[5])
    c.ellipse(15.5, 24.0, 7.2, 2.6, cha[6])  # warm firelight bounce in center of fur rug!
    # Mottled fur tuft texture & jagged fur edge pixels
    for fx, fy, fcol in (
        (6, 23, crm[5]), (8, 21, crm[6]), (11, 20, crm[5]), (20, 20, ced[5]),
        (7, 26, ced[4]), (10, 27, ced[6]), (15, 28, ced[5]), (21, 27, wod[4]),
        (24, 25, wod[3]), (3, 24, dwd[1]), (28, 24, dwd[1]),
    ):
        c.px(fx, fy, fcol)

    # Warm cast shadow immediately beneath tripod cauldron belly on the fur rug
    c.ellipse(15.5, 24.8, 6.8, 2.0, dwd[1])

    # --- Three Beast-Paw Bronze Tripod Legs with Silver Knee-Scrolls (y=21..27) ---
    # Left leg (x=7..10, y=21..26)
    c.rect(7, 21, 10, 26, dwd[0])
    c.vline(8, 21, 25, cha[6])
    c.vline(9, 21, 25, cha[4])
    c.px(8, 22, cwh[5])  # silver knee scroll
    c.px(7, 26, org[4])  # bronze claw foot
    # Right leg (x=21..24, y=21..26)
    c.rect(21, 21, 24, 26, dwd[0])
    c.vline(22, 21, 25, cha[4])
    c.vline(23, 21, 25, cha[2])
    c.px(22, 22, stl[5])
    c.px(23, 26, cha[4])
    # Front-center leg (x=14..17, y=22..27)
    c.rect(14, 22, 17, 27, dwd[0])
    c.vline(15, 22, 26, org[4])
    c.vline(16, 22, 26, cha[4])
    c.px(15, 23, whi[6])  # gleaming silver scroll on front knee

    # --- Ornate Silver-Trimmed Bronze Cauldron Body (x=6..25, y=12..23) ---
    # Silver drop-ring handles on left (x=4..6) and right (x=25..27)
    c.frame(4, 15, 6, 19, kur[0])
    c.vline(4, 16, 18, cwh[5])
    c.px(5, 18, stl[5])
    c.frame(25, 15, 27, 19, kur[0])
    c.vline(27, 16, 18, stl[4])
    c.px(26, 18, stl[3])

    # Rounded bronze belly (x=6..25, y=13..22)
    c.ellipse(15.5, 17.5, 9.8, 5.2, dwd[0])
    for y in range(14, 23):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.0
            dy = (y - 17.5) / 4.4
            if dx * dx + dy * dy <= 1.0:
                if dx < -0.45:
                    col = cha[6]
                elif dx < 0.05:
                    col = org[4] if y < 19 else cha[5]
                elif dx < 0.55:
                    col = cha[4]
                else:
                    col = cha[2]
                c.px(x, y, col)

    # Ornate Silver Fretwork Waist Band across bronze belly (y=17..18)
    c.hline(7, 24, 17, kur[1])
    for sx in range(8, 24):
        if sx % 2 == 0:
            c.px(sx, 17, whi[6] if sx < 16 else stl[5])
            c.px(sx, 18, stl[4])
        else:
            c.px(sx, 18, cha[3])

    # Gleaming Silver-Trimmed Upper Rim & 3/4 Fire Bowl Aperture (cx=15.5, cy=13.0, rx=9.5, ry=3.0)
    c.ellipse(15.5, 13.0, 9.8, 3.2, kur[0])
    c.ellipse(15.5, 13.0, 8.9, 2.4, stl[5])
    c.hline(9, 19, 11, whi[6])  # bright silver rim edge
    c.hline(8, 22, 15, whi[6])  # front silver lip highlight
    c.hline(17, 23, 15, stl[5])

    # Bed of Glowing Red-Hot Charcoal Coals inside bowl (cx=15.5, cy=13.2, rx=7.4, ry=1.7)
    c.ellipse(15.5, 13.2, 7.4, 1.7, red[1])
    for cx_p, cy_p, ccol in (
        (10, 13, aka[5]), (12, 13, org[4]), (14, 14, org[5]), (17, 14, aka[6]),
        (19, 13, org[4]), (21, 13, red[3]), (15, 12, org[5]),
    ):
        c.px(cx_p, cy_p, ccol)

    # --- Blazing Multi-Tongued Warm Fire (x=9..22, y=2..13, warm dark-crimson outline, zero black!) ---
    # Left flame tongue (peaking at x=11, y=5)
    c.polygon([(11, 5), (14, 10), (13, 13), (9, 12), (9, 8)], red[0])
    c.polygon([(11, 6), (13, 10), (12, 13), (10, 12), (10, 8)], org[3])
    c.vline(11, 8, 12, org[5])

    # Right flame tongue (peaking at x=20, y=6)
    c.polygon([(20, 6), (22, 9), (21, 13), (17, 13), (17, 9)], red[0])
    c.polygon([(20, 7), (21, 9), (20, 12), (18, 12), (18, 9)], org[3])
    c.vline(19, 9, 12, org[4])

    # Tall Dancing Central Flame Tongue (peaking at x=15, y=2)
    c.polygon([(15, 2), (18, 6), (19, 11), (17, 13), (12, 13), (12, 8), (14, 5)], red[0])
    c.polygon([(15, 3), (17, 6), (18, 11), (17, 13), (13, 13), (13, 8)], org[3])
    c.polygon([(15, 5), (17, 8), (17, 13), (14, 13), (14, 8)], org[4])
    c.polygon([(15, 7), (16, 9), (16, 13), (14, 13), (14, 10)], org[5])
    # White-hot inner flame core
    c.vline(15, 9, 12, whi[6])
    c.px(16, 11, aka[7])

    # Rising warm ember sparks
    c.px(12, 3, org[4])
    c.px(19, 3, org[5])
    c.px(17, 1, org[3])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-ice-pill — 32x64px (2x4, Class A)
# 고드름 매달린 조각 빙옥 기둥 — Tall fluted translucent pale-cyan ice column
# fringed with crisp icicles.
# ---------------------------------------------------------------------------
def make_ice_pill() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    gls = R["glass"]
    blu = R["blue"]
    til = R["tile"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kaw = R["kawara"]

    # Ground contact shadow
    c.ellipse(15.5, 58.5, 13.0, 3.2, kaw[0])

    # --- Stepped Octagonal Ice-Lotus Plinth Base (x=4..27, y=48..60) ---
    # Bottom wide plinth (x=4..27, y=53..60)
    c.rect(4, 53, 27, 60, gls[0])
    c.px(4, 53, None)
    c.px(27, 53, None)
    # 3/4 top bevel of lower plinth (y=54..55)
    c.hline(5, 26, 54, whi[6])
    c.hline(5, 26, 55, cwh[5])
    # Front carved facets of lower plinth (y=56..59)
    c.rect(5, 56, 11, 59, gls[5])
    c.rect(12, 56, 20, 59, gls[4])
    c.rect(21, 56, 26, 59, gls[2])
    c.vline(11, 56, 59, whi[6])
    c.vline(20, 56, 59, gls[1])

    # Upper carved ice-lotus torus collar on base (x=6..25, y=48..53)
    c.rect(6, 48, 25, 53, gls[0])
    c.hline(7, 24, 49, whi[6])
    c.hline(7, 24, 50, gls[6])
    c.rect(7, 51, 24, 52, gls[4])
    # Carved lotus-petal grooves along base torus
    for lx in (9, 13, 18, 22):
        c.vline(lx, 50, 52, gls[2])
        c.px(lx - 1, 50, whi[6] if lx <= 18 else gls[5])

    # --- Tall Fluted Translucent Pale-Cyan Ice Column Shaft (x=7..24, y=13..48) ---
    c.rect(7, 13, 24, 48, gls[0])
    for y in range(14, 48):
        # 4 sculpted vertical architectural flutes across x=8..23
        # Flute 1 (far left lit, x=8..10)
        c.px(8, y, cwh[5])
        c.px(9, y, whi[6])   # crisp top-left vertical specular ridge
        c.px(10, y, gls[5])
        # Flute seam
        c.px(11, y, gls[3])
        # Flute 2 (left-center luminous pale-cyan, x=12..15)
        c.px(12, y, whi[6] if (y % 9 in (0, 1)) else gls[6])
        c.px(13, y, gls[6])
        c.px(14, y, gls[5])
        c.px(15, y, gls[3])  # flute groove
        # Flute 3 (right-center translucent sky-blue, x=16..19)
        c.px(16, y, gls[5])
        c.px(17, y, gls[4])
        c.px(18, y, gls[3])
        c.px(19, y, gls[2])  # flute groove
        # Flute 4 (right shaded glacial blue + subtle icy rim bounce at x=23)
        c.px(20, y, gls[3])
        c.px(21, y, gls[2])
        c.px(22, y, blu[1])
        c.px(23, y, gls[4])  # translucent back-scatter bounce light!

        # Diagonal crystalline refraction shimmer bands inside ice shaft
        diag = (y + 3) % 14
        if diag == 0:
            c.px(12, y, whi[6])
            c.px(13, y, whi[6])
            c.px(16, y, tea[5])
        elif diag == 1:
            c.px(13, y, whi[6])
            c.px(17, y, gls[6])

    # Cast dark-cyan shadow band immediately below upper capital overhang (y=14..16)
    c.hline(8, 23, 14, gls[1])
    c.hline(8, 23, 15, gls[2])

    # --- Mid-Shaft Sculpted Frost-Ring Band & Hanging Mini-Icicles (x=6..25, y=29..33) ---
    c.rect(6, 29, 25, 33, gls[0])
    c.hline(7, 24, 30, whi[6])
    c.hline(7, 19, 31, gls[6])
    c.hline(20, 24, 31, gls[4])
    c.hline(7, 24, 32, gls[3])
    c.px(15, 31, tea[5])  # central frost-jade gem inlay
    c.px(16, 31, whi[6])
    # Mini icicles dripping from mid-collar
    for mx, mlen in ((7, 4), (11, 3), (20, 5), (24, 3)):
        for dy in range(1, mlen + 1):
            c.px(mx - 1, 32 + dy, gls[0])
            c.px(mx + 1, 32 + dy, gls[0])
            c.px(mx, 32 + dy, whi[6] if dy < mlen else gls[5])
        c.px(mx, 33 + mlen, gls[0])

    # --- Ornate Carved 3/4 Ice Capital & Flat Abacus Top Slab (x=3..28, y=2..14) ---
    # Stepped lower capital bracket molding (x=5..26, y=10..13)
    c.rect(5, 10, 26, 13, gls[0])
    c.hline(6, 25, 11, gls[5])
    c.hline(6, 17, 11, cwh[5])
    c.hline(6, 25, 12, gls[3])

    # Upper wide abacus block (x=3..28, y=2..10):
    # Distinct 3/4 flat top plane (y=3..6) + front carved vertical fascia (y=7..9)
    c.rect(3, 2, 28, 10, gls[0])
    c.px(3, 2, None)
    c.px(28, 2, None)
    # 3/4 Flat Top Surface of Column (y=3..6)
    c.rect(4, 3, 27, 6, cwh[5])
    c.hline(5, 25, 3, whi[6])
    c.vline(4, 3, 6, whi[6])
    # Etched concentric square socket on top face
    c.frame(7, 4, 24, 5, gls[5])
    c.hline(9, 21, 4, gls[4])
    # Front vertical carved fascia of abacus (y=7..9)
    c.hline(4, 27, 7, whi[6])
    c.rect(4, 8, 18, 9, gls[5])
    c.rect(19, 8, 27, 9, gls[3])

    # --- Fringe of Crisp Pointed Icicles Hanging from Capital Eaves (y=10..23) ---
    icicle_specs = [
        (4, 9),   # far-left long outer icicle!
        (7, 5),
        (10, 8),
        (14, 4),
        (18, 7),
        (22, 5),
        (25, 9),
        (27, 11), # far-right long outer icicle!
    ]
    for ix, ilen in icicle_specs:
        y_start = 10 if ix in (4, 27) else 13
        for dy in range(ilen):
            yy = y_start + dy
            if dy < 2 and ix not in (4, 27):
                c.px(ix - 1, yy, whi[6])
                c.px(ix, yy, gls[5])
                c.px(ix + 1, yy, gls[0])
            else:
                if ix in (4, 27):
                    c.px(ix - 1 if ix == 4 else ix + 1, yy, gls[0])
                c.px(ix, yy, whi[6] if dy < ilen - 2 else gls[5])
                if ix not in (4, 27):
                    c.px(ix - 1, yy, gls[1] if c.get_alpha(ix - 1, yy) == 0 else gls[3])
        c.px(ix, y_start + ilen, gls[0])

    # Small snow cushion resting on top-left corner of column capital & plinth
    c.hline(5, 11, 3, whi[6])
    c.hline(6, 9, 4, whi[6])
    c.hline(5, 9, 54, whi[6])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-ice-sled — 48x32px (3x2, Class A)
# 설산 물자 운반 나무 개썰매·모피짐 — Curved-runner wooden mountain sled loaded
# with fur-wrapped supply bundles.
# ---------------------------------------------------------------------------
def make_ice_sled() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    aka = R["aka"]
    stl = R["steel"]
    kur = R["kuro"]
    kaw = R["kawara"]

    # Ground contact shadow & twin runner tracks pressed in snow (y=24..29)
    c.hline(8, 43, 25, kaw[0])
    c.rect(6, 27, 42, 29, kaw[0])
    c.hline(8, 43, 29, cwh[3])

    # --- Back Curved Wooden Runner (3/4 depth offset: x=6..43, y=13..24) ---
    c.hline(11, 43, 23, dwd[0])
    c.hline(11, 42, 24, cha[3])
    # Back runner upturned bow scroll (x=6..11, y=13..23)
    c.line(11, 23, 8, 19, dwd[0])
    c.line(8, 19, 7, 14, dwd[0])
    c.line(11, 22, 8, 18, cha[4])
    c.px(7, 13, dwd[0])
    c.px(8, 14, cha[5])
    # Back vertical runner struts
    for bx in (15, 25, 35):
        c.vline(bx, 19, 23, dwd[1])

    # --- 3/4 Slatted Hardwood Cargo Deck (parallelogram top plane! x=9..43, y=16..23) ---
    deck_poly = [(12, 16), (43, 16), (40, 22), (9, 22)]
    c.polygon([(x, y + 1) for x, y in deck_poly], dwd[0])
    c.polygon(deck_poly, flw[3])
    # Top-left bright rail & longitudinal plank slats
    c.hline(12, 42, 16, dwd[0])
    c.hline(12, 42, 17, cha[6])
    c.hline(11, 41, 19, wod[2])  # plank gap
    c.hline(10, 41, 20, flw[4])
    c.hline(9, 40, 22, cha[5])
    c.hline(9, 40, 23, dwd[0])

    # Front bow cross-bar uniting the twin upturned gooseneck runner tips (x=4..8, y=13..16)
    c.line(4, 16, 8, 13, dwd[0])
    c.line(5, 16, 8, 14, cha[6])
    # Coiled hemp tow-rope hanging at bow (x=2..6, y=17..21)
    c.px(3, 17, ced[5])
    c.px(2, 18, cha[6])
    c.px(2, 19, ced[4])
    c.px(3, 20, cha[5])
    c.px(4, 19, dwd[1])

    # --- Loaded Fur-Wrapped Supply Bundles on Sled Deck (x=11..39, y=4..20) ---
    # 1) Back-right Wooden Medicine/Provision Chest peeking behind fur roll (x=27..38, y=6..17)
    c.rect(27, 6, 38, 17, dwd[0])
    # 3/4 chest lid top (y=7..9)
    c.rect(28, 7, 37, 9, cha[6])
    c.hline(28, 36, 7, cha[7])
    # Chest front wall + brass corner clasps & crimson wuxia sect seal strip
    c.rect(28, 10, 37, 16, cha[4])
    c.hline(28, 37, 10, dwd[1])
    c.rect(32, 9, 33, 14, aka[4])  # red paper talisman/seal strip!
    c.px(32, 10, whi[6])
    c.px(28, 11, stl[5])
    c.px(37, 11, stl[4])

    # 2) Front-left Bulky Rolled Bear/Wolf Fur Pelt Bundle (x=11..27, y=6..20)
    c.ellipse(19.0, 13.0, 8.2, 6.8, dwd[0])
    for y in range(7, 20):
        for x in range(11, 28):
            dx = (x - 19.0) / 7.4
            dy = (y - 13.0) / 5.8
            if dx * dx + dy * dy <= 1.0:
                # Shaggy layered brown & cream mountain fur texture
                tuft = (x * 3 + y * 5) % 7
                if dy < -0.35:
                    col = ced[6] if tuft < 3 else cha[6]
                elif dy < 0.25:
                    col = cha[5] if tuft < 4 else (ced[4] if tuft == 5 else wod[4])
                else:
                    col = wod[3] if tuft < 4 else wod[2]
                c.px(x, y, col)
    # Rolled spiral end of fur bundle visible on left face (cx=13.5, cy=13.5)
    c.ellipse(13.5, 13.5, 2.4, 3.8, dwd[1])
    c.ellipse(13.5, 13.5, 1.5, 2.6, crm[5])
    c.px(13, 13, wod[2])

    # 3) Front-right Quilted White-Felt Grain/Herb Sack resting beside fur bundle (x=24..36, y=10..20)
    c.ellipse(30.0, 15.2, 6.2, 4.8, dwd[0])
    c.ellipse(30.0, 15.0, 5.3, 3.9, crm[4])
    c.ellipse(29.3, 14.2, 4.2, 2.8, crm[6])
    c.hline(27, 32, 12, whi[6])

    # Criss-crossing Crimson Hemp Lashing Ropes cinching cargo tightly to sled (x=14..36)
    for rx_top, rx_bot in ((16, 18), (22, 24), (29, 31)):
        c.line(rx_top, 7 if rx_top < 25 else 11, rx_bot, 20, red[1])
        c.line(rx_top + 1, 7 if rx_top < 25 else 11, rx_bot + 1, 20, red[4])
    # Horizontal cross-cinch cord
    c.line(13, 14, 35, 16, red[3])

    # Fresh mountain snow dusting top-left crests of fur bundle & crate
    c.hline(15, 21, 7, whi[6])
    c.hline(17, 20, 8, cwh[5])
    c.hline(29, 34, 7, whi[6])

    # --- Rear Curved Musher Push-Handlebar & Side Rail Stanchions (x=38..45, y=7..23) ---
    # Back upright post (x=42..43, y=7..17)
    c.vline(42, 7, 17, dwd[0])
    c.vline(43, 8, 17, cha[4])
    # Front upright post (x=39..40, y=9..22)
    c.vline(39, 9, 22, dwd[0])
    c.vline(40, 10, 22, cha[6])
    # Top 3/4 crossbar handle uniting the two rear posts (x=39..44, y=7..10)
    c.line(39, 9, 43, 7, dwd[0])
    c.line(40, 9, 43, 8, cha[7])
    c.line(40, 10, 44, 8, dwd[0])
    # Side cargo retaining rail running forward along front edge (x=13..39, y=18..19)
    c.hline(13, 39, 18, dwd[0])
    c.hline(13, 39, 19, cha[6])
    for sx in (15, 22, 30, 39):
        c.vline(sx, 19, 22, dwd[0])
        c.vline(sx + 1, 19, 22, cha[5])

    # --- Foreground Curved Hardwood Runner + Iron Runner Shoe (x=3..41, y=15..28) ---
    # Vertical support blocks from front runner up to cargo deck (y=22..26)
    for vx in (12, 21, 30, 38):
        c.rect(vx, 22, vx + 2, 26, dwd[0])
        c.vline(vx + 1, 23, 25, cha[5])

    # Horizontal main runner ski (x=8..41, y=26..28)
    c.rect(8, 26, 41, 28, dwd[0])
    c.hline(8, 40, 26, cha[6])   # lit top edge of hardwood ski
    c.hline(9, 40, 27, stl[5])   # gleaming forged-steel bottom shoe!

    # Graceful Upturned Gooseneck Bow Curve at Front-Left (x=3..9, y=15..27)
    bow_pixels = [
        (8, 25), (7, 25), (6, 24), (5, 23), (4, 21), (4, 20), (3, 18), (3, 17), (4, 16), (5, 16),
    ]
    for bx, by in bow_pixels:
        c.rect(bx, by, bx + 1, by + 1, dwd[0])
    for bx, by in ((7, 25), (6, 24), (5, 22), (4, 20), (4, 18), (4, 17), (5, 16)):
        c.px(bx, by, cha[6])
    # Diagonal wooden brace strut behind bow scroll
    c.line(5, 19, 10, 22, dwd[0])
    c.line(6, 19, 10, 21, cha[5])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-ice-tent — 64x48px (4x3, Class A)
# 설원 유목민 모피·펠트 원형 겔 텐트 — Cozy white-and-indigo circular felt
# mountain yurt with timber frame and smoke vent.
# ---------------------------------------------------------------------------
def make_ice_tent() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    blu = R["blue"]
    til = R["tile"]
    aka = R["aka"]
    red = R["red"]
    org = R["orange"]
    kaw = R["kawara"]

    # Ground contact shadow & banked snow skirt insulating yurt base (cx=31.5, cy=36.5)
    c.ellipse(31.5, 37.2, 28.5, 9.0, kaw[0])
    c.ellipse(31.5, 36.5, 27.5, 8.2, cwh[3])
    c.ellipse(30.5, 36.0, 26.5, 7.6, cwh[5])

    # --- Cylindrical Circular Felt Yurt Wall (x=6..57, eaves cy=22.5, base cy=35.0) ---
    # Fill cylinder between y_eave(x) and y_base(x)
    rx_w = 25.0
    for x in range(6, 58):
        nx = (x - 31.5) / rx_w
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top = int(round(22.0 + arc * 4.8))
            y_bot = int(round(34.5 + arc * 8.0))
            is_edge = abs(nx) > 0.94

            for y in range(20, y_bot + 1):
                if is_edge or y == y_bot:
                    c.px(x, y, kaw[0] if nx > 0 else dwd[1])
                    continue

                dy_from_eave = y - y_top
                dy_to_base = y_bot - y

                # Cylindrical directional shading (bright cream-white on left, cool shadow on right)
                if nx < -0.40:
                    felt_col = whi[6] if (x + y) % 5 != 0 else crm[6]
                elif nx < 0.15:
                    felt_col = crm[6] if nx < -0.1 else crm[5]
                elif nx < 0.60:
                    felt_col = crm[4] if (x + y) % 4 != 0 else kin[3]
                else:
                    felt_col = cwh[2] if nx < 0.82 else cwh[1]

                col = felt_col

                # 1) Upper Indigo Embroidered Endless-Knot Border Band just below eaves (dy_from_eave in 1..3)
                if 1 <= dy_from_eave <= 3:
                    knot_pat = ((x + 2) % 4 in (0, 1)) ^ (dy_from_eave == 2)
                    if dy_from_eave in (1, 3):
                        col = nav[3] if nx < 0.25 else nav[2]
                        if knot_pat:
                            col = blu[4] if nx < 0.2 else nav[4]
                    else:
                        col = whi[5] if (knot_pat and nx < 0.3) else (nav[2] if nx < 0.3 else nav[1])

                # 2) Braided Horsehair / Timber Girdle Rope mid-wall (dy_from_eave == 6)
                elif dy_from_eave == 6:
                    col = cha[5] if (x % 2 == 0 and nx < 0.35) else (wod[3] if nx < 0.4 else dwd[2])

                # 3) Bottom shaggy fur/pelt weather-skirt & exposed lattice accent (dy_to_base in 1..3)
                elif 1 <= dy_to_base <= 3:
                    fur_t = (x * 3 + y) % 4
                    if dy_to_base == 3 and fur_t == 0:
                        col = felt_col  # jagged upper edge of fur skirt
                    else:
                        if nx < 0.1:
                            col = ced[5] if fur_t < 2 else cha[5]
                        elif nx < 0.55:
                            col = cha[4] if fur_t < 2 else wod[3]
                        else:
                            col = wod[2]

                # Subtle vertical stitched felt panel seams every 9px
                elif x in (14, 22, 41, 49) and dy_from_eave > 3:
                    col = kin[2] if nx < 0.3 else cwh[1]

                c.px(x, y, col)

    # --- Conical Domed 3/4 Felt Roof (eaves ellipse cy=21.5, rx=26.2, ry=6.5 -> crown cy=8.5, rx=8.5, ry=3.5) ---
    for y in range(5, 29):
        for x in range(5, 59):
            # Evaluate normalized dome height parameter t in [0 (eaves) .. 1 (crown)]
            # Interpolate ellipse center & radii from eaves (y=21.5, rx=26.0, ry=6.5) to crown (y=8.5, rx=8.2, ry=3.3)
            best_in = False
            best_t = 0.0
            best_r = 2.0
            # Sample smooth dome profile
            for step in range(22):
                t = step / 21.0
                # Slightly convex ger dome profile: width bows out gently!
                bow = math.sin(t * math.pi) * 2.2
                cy_t = 21.5 * (1.0 - t) + 8.5 * t
                rx_t = 26.0 * (1.0 - t) + 8.2 * t + bow
                ry_t = 6.5 * (1.0 - t) + 3.3 * t + bow * 0.25
                dx = (x - 31.5) / rx_t
                dy = (y - cy_t) / ry_t
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    best_in = True
                    if t >= best_t:
                        best_t = t
                        best_r = r2
            if not best_in:
                continue

            nx = (x - 31.5) / 26.0
            ny = (y - 15.0) / 14.0
            # Check outer dome silhouette border
            # Quick test: is pixel right on outer edge of eaves/slope?
            dx_e = (x - 31.5) / 26.0
            dy_e = (y - 21.5) / 6.6
            on_eaves_lip = (y >= 20) and (0.86 <= dx_e * dx_e + dy_e * dy_e <= 1.05) and (dy_e > -0.15)

            if on_eaves_lip:
                # Indigo scalloped valance trim along roof overhang!
                scallop = (x % 4 in (0, 1))
                c.px(x, y, nav[1] if dy_e > 0.78 else (blu[3] if (scallop and nx < 0.3) else nav[2]))
                continue

            # Radial angle around crown center (31.5, 8.5) for stitched radial indigo straps!
            ang = math.atan2((y - 8.5) * 2.1, x - 31.5)
            deg = (math.degrees(ang) + 360.0) % 360.0
            # 8 radial indigo felt tie-ribbons at 25, 65, 115, 155, 205, 245, 295, 335 deg
            on_strap = any(abs(deg - a) < 5.2 for a in (22, 62, 118, 158, 205, 335))

            # Directional top-left alpine sunlight + snow accumulation on upper-left roof slope
            light = -nx * 0.75 - ny * 0.45
            if on_strap and best_t < 0.90:
                col = blu[4] if light > 0.15 else (nav[3] if light > -0.2 else nav[2])
            else:
                if light > 0.30:
                    col = whi[6]
                elif light > 0.02:
                    col = crm[6] if (x + y * 2) % 7 != 0 else whi[6]
                elif light > -0.28:
                    col = crm[5]
                elif light > -0.52:
                    col = crm[4]
                else:
                    col = cwh[2]
            c.px(x, y, col)

    # Crisp non-black outline along upper-left & upper-right roof dome silhouette
    for y in range(5, 24):
        row_xs = [x for x in range(4, 60) if c.get_alpha(x, y) > 0]
        if row_xs:
            xl, xr = min(row_xs), max(row_xs)
            c.px(xl, y, til[1])
            c.px(xr, y, kaw[0])
            if y <= 14:
                c.px(xl + 1, y, whi[6])

    # Decorative Indigo Four-Cloud Collar Appliqué surrounding the Crown Ring (`toono`)
    c.ellipse(31.5, 9.2, 11.4, 4.6, nav[2])
    c.ellipse(31.0, 9.0, 10.6, 4.1, blu[3])

    # --- Central Timber Smoke-Vent Crown Wheel (`toono`: cx=31.5, cy=8.5, rx=8.5, ry=3.4) ---
    c.ellipse(31.5, 8.5, 8.8, 3.6, dwd[0])
    c.ellipse(31.5, 8.5, 7.8, 2.9, aka[4])   # red-lacquered hardwood rim
    c.hline(26, 35, 6, cha[6])               # sunlit upper rim highlight
    # Open dark hearth smoke vent inside wheel + warm glowing inner hearth bounce!
    c.ellipse(31.5, 8.7, 6.0, 2.0, dwd[0])
    c.ellipse(31.5, 9.1, 4.4, 1.3, aka[2])
    c.hline(30, 33, 9, org[4])               # warm firelight glowing up from inside yurt!
    c.px(31, 9, org[5])
    # Crossed timber wheel rafters (`+` and `x` spokes across smoke vent)
    c.hline(25, 38, 8, cha[5])
    c.vline(31, 6, 11, cha[6])
    c.vline(32, 6, 11, aka[3])
    c.line(27, 7, 36, 10, cha[4])
    c.line(27, 10, 36, 7, cha[4])

    # Wispy pale hearth smoke curling gently out of smoke vent (y=1..6, x=30..35)
    for sx, sy, scol in (
        (31, 5, cwh[5]), (32, 4, whi[6]), (33, 4, cwh[4]),
        (33, 3, cwh[5]), (32, 2, whi[6]), (34, 1, cwh[4]),
    ):
        c.px(sx, sy, scol)

    # --- Protruding Carved Timber Yurt Doorway Frame & Fur-Trimmed Felt Curtain (x=24..39, y=25..44) ---
    # 3/4 jutting wooden lintel hood (x=24..39, y=25..28)
    c.rect(24, 25, 39, 28, dwd[0])
    c.hline(25, 38, 25, cha[7])  # snow/light on top plane of doorway lintel
    c.hline(25, 38, 26, aka[5])
    c.hline(25, 38, 27, aka[3])
    # Snow cap on doorway lintel
    c.hline(25, 33, 24, whi[6])
    c.hline(34, 37, 24, cwh[4])

    # Left & right carved red-lacquered doorposts + wooden threshold step (x=25..38, y=28..44)
    c.rect(25, 28, 38, 44, dwd[0])
    # Timber jambs
    c.vline(26, 28, 42, aka[4])
    c.vline(27, 28, 42, cha[5])
    c.vline(36, 28, 42, cha[4])
    c.vline(37, 28, 42, aka[2])
    # Bottom timber threshold step (y=42..43)
    c.hline(26, 37, 42, cha[6])
    c.hline(26, 37, 43, cha[3])

    # Heavy Quilted Indigo-and-Crimson Felt Door Flap trimmed with fluffy wolf fur (x=28..35, y=28..41)
    c.rect(28, 28, 35, 41, ced[5])  # pale fur border around door curtain
    c.vline(35, 28, 41, ced[3])
    c.rect(29, 29, 34, 40, nav[2])
    # Quilted diamond motif + crimson felt center medallion on door curtain
    c.frame(30, 31, 33, 38, nav[4])
    c.rect(31, 33, 32, 36, aka[4])
    c.px(31, 33, org[5])  # brass/gold auspicious knot boss
    c.px(32, 34, aka[6])
    # Cozy warm amber hearth glow peeking along bottom-right threshold gap!
    c.hline(29, 33, 41, org[4])
    c.px(31, 41, org[5])

    # Banked snow cushions hugging left & right base corners of doorway
    for sx, sy in ((10, 39), (11, 40), (16, 42), (17, 42), (46, 42), (52, 39)):
        c.px(sx, sy, whi[6] if sx < 30 else cwh[4])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-ice-flr — 48x32px (3x2, Class C, decal)
# 빙궁 바닥 육각 눈결정 얼음 문양(바닥) — Walkable crystalline pale-blue ice
# floor etched with a crisp snowflake medallion.
# ---------------------------------------------------------------------------
def make_ice_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gls = R["glass"]
    blu = R["blue"]
    til = R["tile"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # Class C walkable decal: completely flush flat 3/4 foreshortened hexagonal ice medallion!
    # Zero vertical wall thickness, zero drop shadow.
    cx, cy = 23.5, 15.5
    rx, ry = 21.5, 13.8  # ~1.56:1 foreshortened 3/4 floor aspect ratio

    def hex_metric(px_x: float, px_y: float) -> float:
        """6-sided regular hexagon distance in foreshortened 3/4 floor space (1.0 = outer boundary)."""
        ux = (px_x - cx) / rx
        uy = (px_y - cy) / ry
        # Point-top / flat-side or flat-top hexagon: flat-top looks super architectural in 3/4 tiles!
        return max(abs(uy), abs(ux) * 0.866025 + abs(uy) * 0.5)

    # --- 1) Base Foreshortened Hexagonal Polished Ice Floor Slab ---
    for y in range(1, 31):
        for x in range(1, 47):
            hm = hex_metric(x, y)
            if hm > 1.0:
                continue

            ux = (x - cx) / rx
            uy = (y - cy) / ry
            # Diagonal glacial mirror sheen bands across the flat ice slab
            sheen = ux * 0.8 + uy * 1.1

            if hm >= 0.93:
                # Flush outer chiselled frost-groove border (non-black glacial blue)
                col = gls[2] if (ux + uy < 0) else gls[1]
            elif hm >= 0.78:
                # Segmented frost-jade / pale ice border ring with 6 radial masonry joints
                ang = abs(math.degrees(math.atan2(uy, ux)))
                on_joint = any(abs(ang - a) < 3.5 for a in (30.0, 90.0, 150.0))
                if on_joint:
                    col = gls[2]
                elif ux + uy < -0.25:
                    col = cwh[5]
                elif ux + uy < 0.35:
                    col = til[6]
                else:
                    col = til[4]
            elif hm >= 0.73:
                # Inner etched octagonal/hexagonal channel groove
                col = gls[2]
            else:
                # Polished translucent pale-blue North-Sea palace ice mirror field
                if -0.34 <= sheen <= -0.14 or 0.22 <= sheen <= 0.34:
                    col = gls[6]  # crisp diagonal glacial ice reflection band
                elif sheen < -0.34:
                    col = gls[5]
                elif sheen < 0.22:
                    col = gls[4] if (x + y) % 7 != 0 else blu[4]
                else:
                    col = gls[3] if sheen > 0.55 else gls[4]

            c.px(x, y, col)

    # --- 2) Crisp Etched 6-Pointed Crystalline Snowflake Medallion Inlay ---
    # Helper to draw a flush etched ice-line with subtle dark-blue bevel next to frost-white inlay
    def etch_line(x0: int, y0: int, x1: int, y1: int, main_col: RGBA, bev_col: RGBA) -> None:
        # Draw 1px bevel offset down-right inside medallion first
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        pts: list[tuple[int, int]] = []
        while True:
            pts.append((x, y))
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy
        for px_i, py_i in pts:
            if hex_metric(px_i, py_i + 1) < 0.72:
                c.px(px_i, py_i + 1, bev_col)
        for px_i, py_i in pts:
            if hex_metric(px_i, py_i) < 0.74:
                c.px(px_i, py_i, main_col)

    # Inner etched hexagonal lotus ring at hm ~ 0.36
    ring_verts: list[tuple[int, int]] = []
    for k in range(6):
        rad = math.radians(k * 60.0)
        vx = int(round(cx + math.cos(rad) * rx * 0.38))
        vy = int(round(cy + math.sin(rad) * ry * 0.38))
        ring_verts.append((vx, vy))
    for k in range(6):
        x0, y0 = ring_verts[k]
        x1, y1 = ring_verts[(k + 1) % 6]
        etch_line(x0, y0, x1, y1, cwh[5], gls[2])

    # 6 Foreshortened Radial Snowflake Main Arms + V-shaped Crystalline Dendrite Branches
    for k in range(6):
        ang_deg = k * 60.0
        rad = math.radians(ang_deg)
        # Main arm tip at 0.67 radius
        tx = int(round(cx + math.cos(rad) * rx * 0.67))
        ty = int(round(cy + math.sin(rad) * ry * 0.67))
        etch_line(int(round(cx)), int(round(cy)), tx, ty, whi[6], gls[2])

        # Outer V-chevron dendrite branches at r = 0.46 flaring out toward r = 0.58 at +/- 26 deg
        bx = int(round(cx + math.cos(rad) * rx * 0.44))
        by = int(round(cy + math.sin(rad) * ry * 0.44))
        for side in (-1, 1):
            b_rad = math.radians(ang_deg + side * 26.0)
            fx = int(round(cx + math.cos(b_rad) * rx * 0.58))
            fy = int(round(cy + math.sin(b_rad) * ry * 0.58))
            etch_line(bx, by, fx, fy, whi[6] if side < 0 else cwh[5], gls[2])

        # Secondary smaller frost spurs between arms at (ang_deg + 30) from r=0.38 to r=0.50
        m_rad = math.radians(ang_deg + 30.0)
        mx0 = int(round(cx + math.cos(m_rad) * rx * 0.35))
        my0 = int(round(cy + math.sin(m_rad) * ry * 0.35))
        mx1 = int(round(cx + math.cos(m_rad) * rx * 0.50))
        my1 = int(round(cy + math.sin(m_rad) * ry * 0.50))
        etch_line(mx0, my0, mx1, my1, tea[5], gls[2])

        # Crisp frost-diamond pip at each arm tip
        c.px(tx, ty, whi[6])

    # Central Carved Ice-Jade Star Rosette Core (x=21..26, y=13..18)
    c.polygon([(23, 13), (26, 15), (23, 18), (21, 15)], tea[4])
    c.polygon([(23, 14), (25, 15), (23, 17), (22, 15)], whi[6])
    c.px(23, 15, tea[5])
    c.px(24, 15, whi[6])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-ice-thrn", 3, 4, "Class A", make_ice_thrn),
    ("mu-w03-ice-crys", 3, 3, "Class B", make_ice_crys),
    ("mu-w03-ice-pine", 4, 4, "Class B", make_ice_pine),
    ("mu-w03-ice-lot", 2, 2, "Class B", make_ice_lot),
    ("mu-w03-ice-alt", 3, 2, "Class A", make_ice_alt),
    ("mu-w03-ice-braz", 2, 2, "Class A", make_ice_braz),
    ("mu-w03-ice-pill", 2, 4, "Class A", make_ice_pill),
    ("mu-w03-ice-sled", 3, 2, "Class A", make_ice_sled),
    ("mu-w03-ice-tent", 4, 3, "Class A", make_ice_tent),
    ("mu-w03-ice-flr", 3, 2, "Class C (decal)", make_ice_flr),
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
    cell_w, cell_h = 332, 344
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b07 North Sea Ice Palace & Snow Peaks (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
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
