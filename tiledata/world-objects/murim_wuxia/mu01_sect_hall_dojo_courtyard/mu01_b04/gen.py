#!/usr/bin/env python3
"""1-Pass 3/4 top-down pixel-art generator for Murim Wuxia batch mu01_b04.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b04
Title: 문파 정원·연못·기암괴석·대나무숲 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit East Asian wuxia 3/4 orthographic RPG top-down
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        """Rasterize a crisp polygon for jagged boulders, slabs, and organic forms."""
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
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def thick_branch(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        r: int,
        outline: RGBA,
        dark: RGBA,
        mid: RGBA,
        hi: RGBA,
    ) -> None:
        """Draw a 3/4 lit woody branch segment with top-left highlight and dark underside."""
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    d2 = ox * ox + oy * oy
                    if d2 > r * r + 1:
                        continue
                    if d2 >= max(1, (r - 1) * (r - 1) + 1) and r >= 2:
                        self.px(cx + ox, cy + oy, outline if (ox + oy) >= 1 else dark)
                    elif ox + oy <= -1:
                        self.px(cx + ox, cy + oy, hi)
                    elif ox + oy <= 0:
                        self.px(cx + ox, cy + oy, mid)
                    else:
                        self.px(cx + ox, cy + oy, dark)

    def outline_silhouette(self, outline_col: RGBA, y_max: int | None = None) -> None:
        """Ensure opaque silhouette pixels bordering transparency get a dark non-black edge."""
        ym = self.h - 1 if y_max is None else min(self.h - 1, y_max)
        mask = self.buf[:, :, 3] == 255
        to_paint: list[tuple[int, int]] = []
        for y in range(0, ym + 1):
            for x in range(self.w):
                if not mask[y, x]:
                    continue
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= self.w or ny < 0 or ny >= self.h or not mask[ny, nx]:
                        to_paint.append((x, y))
                        break
        for x, y in to_paint:
            self.buf[y, x] = outline_col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w01-grd-rock (3x3 = 48x48, Class A)
# 구멍 뚫린 태호석 정원 기암괴석 — Sculptural weathered Taihu scholar's garden
# limestone rock full of natural hollows.
# ---------------------------------------------------------------------------
def make_grd_rock() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    crm = R["cream"]
    mos = R["moss"]
    flg = R["flagstone"]

    # Grounded contact shadow & low mossy stone garden bed (y=39..45)
    c.poly([(7, 42), (16, 40), (34, 40), (42, 43), (36, 45), (12, 45)], kur[0])
    c.hline(10, 38, 46, stn[0])

    # Sculptural craggy Taihu silhouette (asymmetric overhanging top + narrow perforated waist)
    main_poly = [
        (17, 3), (23, 2), (27, 6), (31, 9), (37, 7), (41, 11),
        (42, 18), (39, 24), (36, 26), (38, 31), (35, 37), (37, 41),
        (31, 43), (15, 43), (11, 39), (13, 33), (8, 28), (7, 21),
        (10, 15), (9, 9), (13, 5),
    ]
    c.poly(main_poly, stn[2])

    # Mid-light weathered limestone mass
    c.poly(
        [
            (17, 4), (23, 3), (26, 7), (31, 10), (37, 8), (40, 12),
            (40, 18), (36, 23), (33, 27), (35, 33), (32, 40),
            (16, 41), (13, 36), (14, 31), (9, 26), (8, 20), (11, 14), (10, 9),
        ],
        stn[3],
    )

    # Top-left 3/4 horizontal & sloped limestone crests (瘦·皺 fluted ridges)
    # Upper-left scholar peak crest
    c.poly([(13, 5), (22, 3), (25, 7), (21, 12), (14, 13), (10, 9)], stn[5])
    c.poly([(15, 4), (21, 3), (23, 6), (18, 9), (13, 8)], stn[6])
    c.hline(16, 20, 4, crm[5])

    # Right overhanging wing crest
    c.poly([(31, 10), (37, 8), (40, 11), (38, 15), (31, 15), (28, 12)], stn[5])
    c.hline(33, 37, 9, stn[6])
    c.px(35, 9, crm[5])

    # Left shoulder shelf
    c.poly([(8, 20), (13, 17), (18, 19), (15, 23), (9, 23)], stn[5])
    c.hline(10, 14, 18, stn[6])

    # Mid-central limestone bridge arch shelf
    c.poly([(18, 23), (28, 22), (32, 25), (27, 28), (19, 27)], stn[4])
    c.hline(20, 27, 23, stn[5])

    # Lower pedestal knee & flared root ridges
    c.poly([(14, 33), (22, 31), (25, 35), (21, 39), (15, 38)], stn[4])
    c.hline(16, 21, 32, stn[5])
    c.poly([(26, 34), (33, 32), (34, 37), (29, 40)], stn[3])

    # Deep vertical erosion flutes, wrinkles & underside overhangs
    for seg in (
        (24, 8, 27, 13),
        (17, 12, 15, 17),
        (28, 26, 31, 33),
        (22, 34, 24, 41),
        (35, 19, 38, 24),
        (11, 25, 14, 30),
    ):
        c.line(*seg, stn[1])
    # Shaded right & lower undersides
    c.poly([(36, 17), (41, 16), (39, 24), (35, 25)], stn[1])
    c.poly([(32, 35), (36, 34), (36, 41), (30, 42)], stn[1])
    c.hline(14, 33, 42, stn[1])

    # Crisp dark non-black outer silhouette
    c.outline_silhouette(kur[0], y_max=43)

    # --- Natural Through-Holes (透/漏 Perforations with 3/4 Inner Wall Thickness) ---
    # 1) Large central kidney hollow (x=20..26, y=13..20)
    hole1 = [(21, 13), (25, 13), (27, 16), (26, 20), (22, 21), (19, 18), (19, 15)]
    c.poly(hole1, kur[0])
    # Carve genuine transparent aperture
    c.poly([(21, 15), (25, 15), (25, 19), (22, 19), (20, 17)], None)
    # 3/4 inner thickness wall visible inside top & left of hole + lit bottom-right sill
    c.hline(21, 24, 14, stn[1])
    c.vline(20, 15, 17, stn[1])
    c.hline(22, 25, 20, stn[5])
    c.px(26, 19, stn[4])

    # 2) Left waist cavern hole (x=11..16, y=24..29)
    c.rect(11, 24, 16, 29, kur[0])
    c.rect(12, 26, 14, 28, None)
    c.hline(12, 15, 25, stn[1])
    c.vline(15, 26, 28, stn[4])
    c.hline(12, 15, 29, stn[5])

    # 3) Right overhanging wing eyelet (x=31..36, y=14..18)
    c.rect(31, 14, 36, 18, kur[0])
    c.rect(32, 16, 34, 17, None)
    c.hline(32, 35, 15, stn[1])
    c.hline(32, 35, 18, stn[4])

    # 4) Lower center eroded archway window (x=23..27, y=34..39)
    c.rect(23, 34, 27, 39, kur[0])
    c.rect(24, 36, 26, 38, None)
    c.hline(24, 26, 35, stn[1])
    c.hline(24, 26, 39, stn[4])

    # Concave blind dimples (pitted limestone pockets)
    for dx, dy in ((15, 9), (18, 7), (34, 11), (18, 29), (29, 29), (17, 36)):
        c.px(dx, dy, stn[0])
        c.px(dx + 1, dy, stn[1])
        c.px(dx + 1, dy + 1, stn[5])

    # Companion garden boulders & mossy cushions nestled around the base
    # Left companion boulder (x=5..14, y=36..44)
    c.poly([(6, 39), (10, 36), (14, 38), (14, 43), (7, 44), (5, 42)], kur[0])
    c.poly([(7, 39), (10, 37), (13, 39), (13, 42), (7, 43)], flg[2])
    c.hline(8, 11, 38, flg[4])
    c.px(9, 37, stn[5])

    # Right companion stone (x=34..43, y=37..44)
    c.poly([(35, 39), (39, 37), (43, 40), (42, 43), (35, 44)], kur[0])
    c.poly([(36, 39), (39, 38), (42, 40), (41, 42), (36, 43)], flg[2])
    c.hline(37, 40, 39, flg[4])

    # Lush emerald-sage moss cushions clinging to shaded shelves & base joints
    moss_patches = [
        (13, 5, 3), (14, 5, 4), (15, 6, 2),
        (27, 8, 2), (28, 9, 3), (29, 9, 4),
        (9, 19, 2), (10, 19, 4), (11, 20, 3),
        (12, 39, 2), (13, 40, 3), (14, 40, 4), (15, 41, 2),
        (31, 41, 2), (32, 41, 3), (33, 42, 4), (34, 42, 2),
        (20, 41, 1), (21, 42, 3), (22, 42, 2),
    ]
    for mx, my, mi in moss_patches:
        c.px(mx, my, mos[mi])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-grd-bamb (3x4 = 48x64, Class B)
# 청록색 왕대나무 군락(다발 잎) — Dense grove of jointed emerald bamboo stalks
# crowned with layered clustered leaf sprays (organic multi-lobed leaf tufts).
# ---------------------------------------------------------------------------
def _draw_bamboo_spray(c: Canvas, cx: int, cy: int, tier: str = "front") -> None:
    """Draw a radiating multi-blade lance-shaped bamboo leaf tuft (NEVER an oval)."""
    fol = R["foliage"]
    tea = R["teal"]
    grn = R["green"]

    if tier == "back":
        c_out, c_dark, c_mid, c_hi, c_tip = fol[0], fol[1], fol[2], fol[3], tea[3]
    elif tier == "mid":
        c_out, c_dark, c_mid, c_hi, c_tip = fol[0], fol[1], fol[3], fol[4], fol[5]
    else:
        c_out, c_dark, c_mid, c_hi, c_tip = fol[0], fol[2], fol[4], fol[5], fol[6]

    # Radiating pointed bamboo blades: (dx, dy) vectors for sharp drooping & angled lance leaves
    blades = [
        (-7, -2, c_hi),
        (-6, 2, c_hi),
        (-4, 6, c_mid),
        (-2, -5, c_tip),
        (0, 7, c_mid),
        (3, -4, c_hi),
        (6, -1, c_mid),
        (7, 3, c_dark),
        (4, 6, c_dark),
    ]
    # Dark interior stem knot
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, c_out)
    for dx, dy, blade_col in blades:
        steps = max(abs(dx), abs(dy))
        for s in range(1, steps + 1):
            t = s / steps
            # Slight downward bamboo blade droop at tip
            droop = 1 if s == steps and dy >= 0 else 0
            bx = int(round(cx + dx * t))
            by = int(round(cy + dy * t)) + droop
            if s == steps:
                # Sharp 1px lance tip
                c.px(bx, by, c_tip if dx <= 0 and dy <= 2 else blade_col)
            else:
                c.px(bx, by, blade_col)
                # 2px mid-rib fullness near base of blade + dark lower edge
                if s <= steps - 2:
                    c.px(bx, by + 1, c_dark if tier != "back" else c_out)
                    if s == 2 and dx < 0 and tier == "front":
                        c.px(bx, by - 1, grn[4])


def make_grd_bamb() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    fol = R["foliage"]
    tea = R["teal"]
    mos = R["moss"]
    cha = R["cha"]
    dwd = R["darkwood"]
    soi = R["soil"]
    kur = R["kuro"]

    # --- 1) Grounded Mossy Root Mound, Fallen Leaves & Bamboo Shoots (y=52..61) ---
    c.poly([(7, 58), (15, 55), (34, 55), (41, 58), (36, 61), (12, 61)], kur[0])
    c.poly([(9, 57), (17, 53), (31, 53), (39, 57), (34, 60), (13, 60)], mos[1])
    c.poly([(12, 56), (19, 53), (29, 53), (35, 56), (29, 58), (16, 58)], mos[2])
    for mx, my, mc in (
        (14, 54, mos[4]), (15, 55, mos[3]), (22, 54, mos[4]), (28, 55, mos[3]),
        (33, 56, mos[3]), (18, 58, soi[2]), (25, 58, soi[3]),
        # Fallen dry ochre bamboo leaves
        (10, 59, cha[5]), (11, 59, cha[6]), (35, 59, cha[5]), (36, 60, cha[4]),
    ):
        c.px(mx, my, mc)

    # Back-layer deep canopy sprays (behind culms, y=6..34)
    for bx, by in ((14, 14), (24, 10), (34, 15), (11, 25), (25, 22), (37, 26), (18, 33), (32, 34)):
        _draw_bamboo_spray(c, bx, by, "back")

    # --- 2) Seven Jointed Emerald King-Bamboo Culms (왕대나무 줄기) ---
    def draw_culm(x_base: int, y_top: int, y_bot: int, width: int, lean: float, is_back: bool) -> None:
        for y in range(y_top, y_bot + 1):
            t = (y_bot - y) / max(1, y_bot - y_top)
            x0 = int(round(x_base + lean * (t * t)))
            if is_back:
                c.px(x0, y, fol[0])
                for w_i in range(1, width):
                    c.px(x0 + w_i, y, tea[2] if w_i == 1 else fol[1])
            else:
                if width == 2:
                    c.px(x0, y, fol[4])
                    c.px(x0 + 1, y, fol[1])
                elif width == 3:
                    c.px(x0, y, fol[0])
                    c.px(x0 + 1, y, fol[5])
                    c.px(x0 + 2, y, tea[3])
                    c.px(x0 + 3, y, fol[0])
                else:  # 4px thick king culm
                    c.px(x0, y, fol[0])
                    c.px(x0 + 1, y, fol[5])
                    c.px(x0 + 2, y, fol[4])
                    c.px(x0 + 3, y, fol[2])
                    c.px(x0 + 4, y, fol[0])

            # Raised horizontal bamboo culm nodes (마디) every 7px
            if (y - y_bot) % 7 == 0 and y > y_top + 2:
                if is_back:
                    c.hline(x0, x0 + width - 1, y, tea[3])
                else:
                    c.hline(x0, x0 + width, y, fol[6])
                    if y + 1 <= y_bot:
                        c.hline(x0, x0 + width, y + 1, fol[1])

    # Back culms (depth row)
    draw_culm(16, 14, 56, 2, -1.5, True)
    draw_culm(26, 11, 56, 2, 0.5, True)
    draw_culm(32, 16, 56, 2, 2.0, True)

    # Front hero emerald culms
    draw_culm(11, 17, 57, 3, -2.5, False)
    draw_culm(20, 10, 58, 4, -0.5, False)  # central thick king bamboo
    draw_culm(28, 15, 58, 3, 1.0, False)
    draw_culm(35, 20, 57, 3, 3.0, False)

    # Diagonal fine bamboo side twigs branching off culm nodes
    for tx0, ty0, tx1, ty1 in (
        (11, 36, 6, 32), (20, 30, 15, 26), (24, 24, 29, 20),
        (31, 37, 36, 33), (38, 41, 43, 37), (12, 23, 7, 19),
    ):
        c.line(tx0, ty0, tx1, ty1, fol[2])

    # Two pointed brown-sheathed bamboo shoots (죽순) at base
    for sx, sy in ((15, 51), (33, 52)):
        c.poly([(sx, sy + 7), (sx + 2, sy), (sx + 4, sy + 7)], dwd[0])
        c.vline(sx + 1, sy + 2, sy + 6, cha[5])
        c.vline(sx + 2, sy + 1, sy + 6, cha[3])
        c.px(sx + 2, sy + 1, fol[5])  # green shoot tip
        c.px(sx + 1, sy + 4, dwd[2])  # diagonal husk band
        c.px(sx + 2, sy + 5, cha[6])

    # --- 3) Mid & Front Cascading Multi-Lobed Bamboo Leaf Sprays (y=2..43) ---
    # Mid-tier sprays
    for mx, my in ((9, 18), (18, 12), (29, 12), (39, 19), (8, 31), (39, 34), (23, 27)):
        _draw_bamboo_spray(c, mx, my, "mid")

    # Sunlit front-tier sprays (leaving clear windows where jointed culms show through!)
    for fx, fy in (
        (22, 7),
        (13, 10),
        (33, 10),
        (8, 23),
        (18, 19),
        (30, 20),
        (40, 25),
        (7, 36),
        (41, 38),
    ):
        _draw_bamboo_spray(c, fx, fy, "front")

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-grd-plum (4x4 = 64x64, Class B)
# 고목 홍매화 나무·꽃잎(클러스터 수관) — Gnarled dark-bark plum tree bursting with
# clustered pink-and-crimson blossom clouds (multi-lobed organic clusters + visible branches).
# ---------------------------------------------------------------------------
def _draw_plum_cluster(c: Canvas, cx: int, cy: int, scale: int, tier: str = "front") -> None:
    """Draw a multi-lobed ragged blossom puff with individual 5-petal florets (NEVER a smooth oval)."""
    mpl = R["maple"]
    red = R["red"]
    pnk = R["pink"]
    org = R["orange"]

    # Irregular 5-lobe sub-puff offsets around (cx, cy)
    lobes = [
        (0, 0, scale),
        (-scale + 1, 1, max(2, scale - 1)),
        (scale - 1, 1, max(2, scale - 1)),
        (-1, -scale + 1, max(2, scale - 1)),
        (2, scale - 2, max(2, scale - 2)),
    ]

    if tier == "back":
        c_edge, c_shd, c_mid, c_hi, c_bright = mpl[0], mpl[1], mpl[2], red[2], pnk[3]
    elif tier == "mid":
        c_edge, c_shd, c_mid, c_hi, c_bright = mpl[0], mpl[2], red[2], red[3], pnk[4]
    else:
        c_edge, c_shd, c_mid, c_hi, c_bright = mpl[0], red[1], red[3], pnk[4], pnk[5]

    for lx, ly, lr in lobes:
        px0, py0 = cx + lx, cy + ly
        for oy in range(-lr, lr + 1):
            for ox in range(-lr, lr + 1):
                # Craggy floral boundary modulation so edges have 1-2px petal notches
                notch = ((ox * 3 + oy * 5 + px0) & 1) * 0.45
                if ox * ox + oy * oy > (lr - notch) * (lr - notch) + 0.6:
                    continue
                x, y = px0 + ox, py0 + oy
                if oy >= lr - 1 or ox >= lr:
                    c.px(x, y, c_edge if oy == lr else c_shd)
                elif ox + oy <= -lr + 1:
                    c.px(x, y, c_bright)
                elif ox + oy <= 0:
                    c.px(x, y, c_hi if ((x + y) & 1) == 0 else c_mid)
                else:
                    c.px(x, y, c_mid if ((x ^ y) & 1) == 0 else c_shd)

    # Distinct 5-petal plum blossoms + golden stamen centers on front/mid clusters
    if tier in ("front", "mid"):
        florets = [(cx - 1, cy - 1)]
        if scale >= 4 and tier == "front":
            florets.append((cx + 2, cy + 1))
            florets.append((cx - 3, cy + 1))
        for fx, fy in florets:
            c.px(fx, fy, org[5] if tier == "front" else red[2])  # golden stamen heart
            for pdx, pdy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c.px(fx + pdx, fy + pdy, pnk[5] if (pdx + pdy) <= 0 else pnk[4])


def make_grd_plum() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dwd = R["darkwood"]
    wod = R["wood"]
    mpl = R["maple"]
    red = R["red"]
    pnk = R["pink"]
    mos = R["moss"]
    kur = R["kuro"]

    # --- 1) Ground Contact Shadow, Mossy Earth & Scattered Fallen Petals (y=52..61) ---
    c.poly([(14, 58), (24, 55), (44, 55), (51, 58), (43, 61), (19, 61)], kur[0])
    c.poly([(18, 57), (26, 54), (40, 54), (46, 57), (39, 59), (22, 59)], mos[1])
    for mx, my, mc in ((21, 56, mos[3]), (24, 55, mos[4]), (37, 56, mos[3]), (41, 57, mos[2])):
        c.px(mx, my, mc)

    # Scattered fallen crimson & soft-pink plum petals on the courtyard ground
    fallen_petals = [
        (10, 56, pnk[5]), (12, 59, red[3]), (15, 60, pnk[4]), (17, 54, pnk[5]),
        (25, 60, pnk[5]), (29, 61, red[4]), (35, 60, pnk[4]), (45, 59, pnk[5]),
        (48, 56, red[3]), (52, 58, pnk[4]), (55, 55, pnk[5]), (42, 53, red[4]),
    ]
    for fx, fy, fc in fallen_petals:
        c.px(fx, fy, fc)

    # --- 2) Back Blossom Cloud Layer (depth behind boughs) ---
    for bx, by, bs in (
        (19, 17, 5), (31, 13, 5), (43, 18, 5),
        (12, 27, 4), (27, 24, 5), (49, 28, 4),
    ):
        _draw_plum_cluster(c, bx, by, bs, "back")

    # --- 3) Gnarled Ancient Dark-Bark Trunk & Zig-Zag Ink-Painting Boughs ---
    # Flaring gnarled roots
    c.thick_branch(27, 53, 19, 58, 2, dwd[0], dwd[1], dwd[3], wod[4])
    c.thick_branch(32, 53, 30, 59, 2, dwd[0], dwd[1], dwd[2], dwd[4])
    c.thick_branch(35, 52, 43, 57, 2, dwd[0], dwd[1], dwd[2], dwd[3])

    # Twisted ancient main trunk (sweeps left then bends sharply right like classical ink plum)
    c.thick_branch(31, 55, 27, 44, 4, dwd[0], dwd[1], dwd[3], wod[4])
    c.thick_branch(27, 44, 33, 33, 4, dwd[0], dwd[1], dwd[3], wod[4])
    c.thick_branch(33, 33, 29, 23, 3, dwd[0], dwd[1], dwd[3], wod[4])

    # Hollow knot & rugged bark fissures on the old trunk
    c.rect(28, 45, 30, 47, dwd[0])
    c.px(29, 46, dwd[1])
    c.vline(26, 42, 49, wod[5])  # sunlit left bark ridge
    c.line(31, 37, 28, 42, dwd[0])

    # Four expressive crooked main boughs (exposed between blossom clouds!)
    # Lower-left sweeping bough
    c.thick_branch(28, 39, 17, 33, 2, dwd[0], dwd[1], dwd[3], wod[4])
    c.thick_branch(17, 33, 8, 36, 1, dwd[0], dwd[1], dwd[3], wod[4])
    # Upper-left ascending bough
    c.thick_branch(29, 26, 18, 18, 2, dwd[0], dwd[1], dwd[3], wod[4])
    c.thick_branch(18, 18, 12, 11, 1, dwd[0], dwd[1], dwd[3], wod[4])
    # Upper-right crown bough
    c.thick_branch(33, 30, 44, 20, 2, dwd[0], dwd[1], dwd[3], wod[4])
    c.thick_branch(44, 20, 52, 13, 1, dwd[0], dwd[1], dwd[3], wod[4])
    # Lower-right cascading whip branch
    c.thick_branch(34, 35, 47, 34, 2, dwd[0], dwd[1], dwd[2], dwd[4])
    c.thick_branch(47, 34, 57, 39, 1, dwd[0], dwd[1], dwd[2], dwd[4])

    # --- 4) Mid & Front Multi-Lobed Blossom Clouds + Shooting Bud Twigs ---
    for mx, my, ms in (
        (14, 15, 4), (24, 10, 5), (37, 11, 5), (48, 16, 4),
        (9, 31, 4), (21, 29, 4), (41, 28, 4), (53, 34, 4),
    ):
        _draw_plum_cluster(c, mx, my, ms, "mid")

    # Fine whip-like plum twigs shooting out from the canopy with crimson/pink buds
    bud_twigs = [
        (11, 11, 5, 7),
        (24, 7, 22, 2),
        (39, 8, 43, 3),
        (51, 14, 58, 10),
        (7, 34, 2, 37),
        (55, 37, 61, 41),
        (33, 18, 37, 14),
    ]
    for x0, y0, x1, y1 in bud_twigs:
        c.line(x0, y0, x1, y1, dwd[0])
        c.px(x1, y1, red[3])
        c.px(x1 + (1 if x1 >= x0 else -1), y1, pnk[5])
        c.px((x0 + x1) // 2, (y0 + y1) // 2 - 1, red[4])

    # Sunlit front blossom clusters (arranged asymmetrically so gnarled dark branches remain visible!)
    for fx, fy, fs in (
        (22, 8, 4),
        (34, 9, 4),
        (13, 19, 4),
        (26, 17, 4),
        (45, 19, 4),
        (52, 24, 3),
        (8, 34, 3),
        (18, 35, 3),
        (48, 37, 4),
    ):
        _draw_plum_cluster(c, fx, fy, fs, "front")

    # Redraw a foreground crooked branch elbow peeking cleanly across mid-canopy for depth
    c.thick_branch(31, 32, 24, 27, 1, dwd[0], dwd[1], dwd[3], wod[5])
    c.px(23, 26, mpl[2])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-grd-pine (4x4 = 64x64, Class B)
# 굽은 분재형 정원 적송 소나무 — Artistic crooked courtyard pine with layered
# flat needle pads and textured bark (tiered horizontal clustered pine pads).
# ---------------------------------------------------------------------------
def _draw_pine_pad(c: Canvas, cx: int, cy: int, rx: int, ry: int, tier: str = "front") -> None:
    """Draw a classical flat-bottomed horizontal bonsai pine needle cloud pad with spiky fan tufts."""
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]

    if tier == "back":
        c_out, c_under, c_body, c_hi, c_tip = fol[0], mid[0], mid[1], mid[2], mid[3]
    else:
        c_out, c_under, c_body, c_hi, c_tip = fol[0], grn[0], grn[1], grn[2], grn[4]

    # Build horizontal cloud pad from 4 overlapping domed sub-tufts along flat bottom shelf y = cy + 2
    sub_tufts = [
        (cx - rx + 4, cy + 1, max(4, rx // 2), max(3, ry - 1)),
        (cx - rx // 3, cy, max(5, (rx * 2) // 3), ry),
        (cx + rx // 3, cy, max(5, (rx * 2) // 3), ry),
        (cx + rx - 4, cy + 1, max(4, rx // 2), max(3, ry - 1)),
    ]
    y_shelf = cy + 2

    for tx, ty, trx, try_ in sub_tufts:
        for y in range(ty - try_ - 1, y_shelf + 2):
            for x in range(tx - trx - 1, tx + trx + 2):
                if y > y_shelf + 1:
                    continue
                # Domed upper half + flattened horizontal bonsai underside
                dx = (x - tx) / max(trx, 1)
                dy = (y - y_shelf) / max(try_ + 1, 1) if y <= y_shelf else (y - y_shelf) * 1.4
                # Serrated radiating needle teeth around upper perimeter
                tooth = (((x * 5 + y * 3) & 3) == 0) * 0.18
                if dx * dx + dy * dy <= 1.0 + tooth:
                    if y >= y_shelf:
                        c.px(x, y, c_out if y == y_shelf + 1 else c_under)
                    elif dx * dx + dy * dy >= 0.80:
                        c.px(x, y, c_out if (dx > 0.45 or y >= y_shelf - 1) else c_hi)
                    elif dx + dy <= -0.35:
                        c.px(x, y, c_tip if ((x + y) & 1) == 0 else c_hi)
                    elif dy <= -0.25:
                        c.px(x, y, c_hi if ((x ^ y) & 1) == 0 else c_body)
                    else:
                        c.px(x, y, c_body if ((x + y) & 1) == 0 else c_under)

    # Crisp 1-2px spiky pine-needle fan clusters bursting along upper ridges of the pad
    if tier == "front":
        for nx in range(cx - rx + 3, cx + rx - 2, 4):
            ny = y_shelf - ry + (abs(nx - cx) * 2) // max(rx, 1)
            c.px(nx, ny - 1, grn[4] if nx <= cx + 2 else grn[2])
            c.px(nx - 1, ny, grn[5] if nx <= cx else grn[3])
            c.px(nx + 1, ny, grn[1])


def make_grd_pine() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dwd = R["darkwood"]
    brk = R["brick"]
    aka = R["aka"]
    stn = R["stone"]
    mos = R["moss"]
    kur = R["kuro"]

    # --- 1) Ground Shadow, Mossy Garden Bed & Companion Rock (y=52..61) ---
    c.poly([(16, 58), (26, 55), (51, 55), (55, 59), (46, 61), (20, 61)], kur[0])
    c.poly([(19, 57), (28, 54), (48, 54), (51, 58), (42, 60), (22, 60)], mos[1])

    # Small weathered garden rock nestled beside the pine roots (x=42..52, y=51..58)
    c.poly([(42, 55), (46, 51), (51, 53), (52, 57), (43, 58)], kur[0])
    c.poly([(43, 55), (46, 52), (50, 53), (51, 56), (44, 57)], stn[2])
    c.hline(45, 48, 52, stn[5])
    c.hline(44, 49, 53, stn[4])
    c.px(45, 54, mos[3])

    # --- 2) Back Depth Needle Pad (behind upper trunk) ---
    _draw_pine_pad(c, 32, 29, 10, 6, "back")
    _draw_pine_pad(c, 22, 16, 9, 5, "back")

    # --- 3) Crooked Windswept Red-Pine Trunk (적송: warm terracotta-red scaly bark) ---
    # Gripping surface roots
    c.thick_branch(30, 53, 21, 58, 2, dwd[0], brk[1], brk[3], aka[4])
    c.thick_branch(35, 53, 34, 59, 2, dwd[0], brk[1], brk[2], brk[4])
    c.thick_branch(37, 52, 43, 56, 2, dwd[0], dwd[1], brk[2], brk[3])

    # Dramatic S-curved bonsai trunk: base (34,55) -> sweeps left (23,39) -> sweeps right (33,24) -> crown (28,12)
    c.thick_branch(34, 55, 23, 40, 4, dwd[0], brk[1], brk[3], aka[5])
    c.thick_branch(23, 40, 33, 25, 3, dwd[0], brk[1], brk[3], aka[5])
    c.thick_branch(33, 25, 28, 12, 2, dwd[0], brk[1], brk[3], aka[5])

    # Scaly red-pine bark plates (dark cross-fissures over warm terracotta-red bark)
    for bx, by in (
        (31, 50), (29, 47), (26, 44), (24, 41), (25, 37),
        (28, 33), (31, 29), (32, 25), (30, 19),
    ):
        c.px(bx, by, dwd[1])
        c.px(bx - 1, by - 1, aka[6])  # sunlit red-pine bark scale

    # Exposed horizontal lateral branches reaching out to each flat needle pad!
    # Lower-left branch
    c.thick_branch(23, 39, 13, 36, 2, dwd[0], brk[1], brk[3], aka[4])
    # Lower-right long cascading *sashi-eda* branch
    c.thick_branch(28, 35, 42, 38, 2, dwd[0], brk[1], brk[3], aka[4])
    c.thick_branch(42, 38, 51, 41, 1, dwd[0], brk[1], brk[3], aka[4])
    # Mid-left branch
    c.thick_branch(28, 29, 15, 24, 2, dwd[0], brk[1], brk[3], aka[5])
    # Mid-right branch
    c.thick_branch(33, 25, 46, 26, 2, dwd[0], brk[1], brk[3], aka[4])
    # Upper-right branch
    c.thick_branch(31, 18, 41, 15, 1, dwd[0], brk[1], brk[3], aka[5])

    # --- 4) Six Distinct Front Tiered Horizontal Pine Needle Pads (Separated by Open Air!) ---
    # 1. Lower-left welcoming pad
    _draw_pine_pad(c, 13, 36, 10, 6, "front")
    # 2. Lower-right sweeping cascade pad
    _draw_pine_pad(c, 49, 41, 11, 6, "front")
    # 3. Mid-left tier pad
    _draw_pine_pad(c, 15, 23, 10, 6, "front")
    # 4. Mid-right tier pad
    _draw_pine_pad(c, 46, 26, 10, 6, "front")
    # 5. Upper-right secondary crown pad
    _draw_pine_pad(c, 41, 15, 9, 5, "front")
    # 6. Top apex crown pad
    _draw_pine_pad(c, 27, 9, 12, 6, "front")

    # Moss highlights along base roots
    for mx, my, mi in ((23, 56, 3), (24, 57, 4), (36, 57, 3), (38, 58, 2)):
        c.px(mx, my, mos[mi])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-grd-lnt (2x3 = 32x48, Class A)
# 이끼 낀 정원 육각 석등롱 — Carved grey granite hexagonal garden lantern
# with warm glowing paper window.
# ---------------------------------------------------------------------------
def make_grd_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    dwd = R["darkwood"]
    mos = R["moss"]

    # --- 1) Ground Contact Shadow & Hexagonal Carved Base Plinth (하대석, y=37..45) ---
    c.ellipse(15.5, 44.0, 10.5, 2.2, kur[0])
    c.hline(8, 23, 45, stn[0])

    # Hexagonal stone base block (x=6..25, y=37..43)
    c.poly([(9, 36), (22, 36), (25, 38), (25, 42), (21, 44), (10, 44), (6, 42), (6, 38)], kur[0])
    # Top 3/4 hexagonal bevel
    c.poly([(10, 37), (21, 37), (24, 38), (21, 39), (10, 39), (7, 38)], stn[5])
    c.hline(10, 17, 37, stn[6])
    # 3 visible hexagonal base front facets (left lit, center mid, right shaded)
    c.rect(7, 39, 10, 42, stn[4])
    c.rect(11, 40, 20, 43, stn[3])
    c.rect(21, 39, 24, 42, stn[1])
    # Carved lotus-foot recesses along front plinth
    c.rect(9, 42, 10, 43, kur[1])
    c.rect(15, 42, 16, 43, kur[1])
    c.rect(21, 42, 22, 43, kur[1])

    # --- 2) Hexagonal Pillar Shaft (간주석, x=11..20, y=28..37) ---
    c.rect(11, 28, 20, 37, kur[0])
    c.rect(12, 29, 13, 36, stn[4])  # left facet
    c.rect(14, 29, 17, 36, stn[3])  # center facet
    c.rect(18, 29, 19, 36, stn[1])  # right facet
    c.hline(12, 19, 32, stn[2])     # carved ring collar
    c.hline(12, 17, 33, stn[5])

    # --- 3) Flared Hexagonal Middle Lotus Pedestal (중대석, x=6..25, y=23..28) ---
    c.poly([(8, 23), (23, 23), (25, 25), (22, 28), (9, 28), (6, 25)], kur[0])
    # Top shelf bathed in warm amber bounce light from the lantern firebox!
    c.hline(9, 22, 24, stn[5])
    c.hline(11, 20, 24, aka[6])     # warm lantern glow spill on granite shelf
    c.hline(8, 13, 24, stn[6])
    # Carved lotus-petal underside facets
    c.rect(7, 25, 10, 26, stn[4])
    c.rect(11, 25, 20, 27, stn[3])
    c.rect(21, 25, 24, 26, stn[1])
    for lx in (12, 15, 18):
        c.px(lx, 26, stn[4])
        c.px(lx + 1, 27, stn[1])

    # --- 4) Hexagonal Firebox with Glowing Warm Paper Lattice Windows (화사석, x=8..23, y=14..23) ---
    c.rect(8, 14, 23, 23, kur[0])
    # Stone corner mullions dividing the 3 visible hexagonal faces
    c.vline(8, 15, 22, kur[0])
    c.vline(11, 15, 22, stn[3])
    c.vline(20, 15, 22, stn[1])
    c.vline(23, 15, 22, kur[0])

    # Left angled glowing paper slit (x=9..10, y=15..22)
    c.rect(9, 15, 10, 22, org[3])
    c.vline(10, 16, 20, org[4])
    c.hline(9, 10, 18, dwd[2])

    # Center front glowing oiled-paper window (x=12..19, y=15..22)
    c.rect(12, 15, 19, 22, org[4])
    c.rect(13, 16, 18, 21, org[5])  # bright warm golden-amber glow (#f6cc7c)
    c.rect(14, 17, 17, 19, cha[7])  # hot candle core
    # Delicate wooden/stone lattice muntin crossbars
    c.vline(15, 15, 22, dwd[2])
    c.hline(12, 19, 18, dwd[2])
    c.hline(12, 19, 22, stn[2])     # lower window sill

    # Right angled glowing paper slit (x=21..22, y=15..22)
    c.rect(21, 15, 22, 22, org[2])
    c.vline(21, 16, 20, org[3])
    c.hline(21, 22, 18, dwd[1])

    # --- 5) Broad Hexagonal Flared Pagoda Roof Cap & Lotus Finial (옥개석·보주, x=3..28, y=2..15) ---
    roof_poly = [
        (13, 6), (18, 6), (24, 9), (28, 12),
        (23, 15), (8, 15), (3, 12), (7, 9),
    ]
    c.poly(roof_poly, kur[0])
    # 3/4 sloped hexagonal roof facets (left lit, center mid-light, right shaded)
    c.poly([(13, 7), (15, 7), (10, 14), (4, 12), (8, 9)], stn[5])       # left slope
    c.poly([(14, 7), (17, 7), (21, 14), (10, 14)], stn[4])               # center front slope
    c.poly([(16, 7), (18, 7), (23, 9), (27, 12), (21, 14)], stn[2])      # right shaded slope

    # Crisp raised hexagonal hip ribs & upturned eaves tips
    c.line(14, 7, 9, 14, stn[6])
    c.line(17, 7, 22, 14, ibu[5])
    c.line(13, 7, 5, 11, stn[6])
    c.px(3, 11, stn[5])   # upturned left eave horn
    c.px(28, 11, stn[3])  # upturned right eave horn
    c.hline(9, 22, 14, stn[5])

    # Carved lotus-bud finial (보주, x=13..18, y=2..6)
    c.rect(13, 5, 18, 6, kur[0])
    c.hline(14, 17, 5, stn[4])
    c.poly([(15, 1), (18, 4), (13, 4)], kur[0])
    c.px(15, 2, stn[6])
    c.px(15, 3, stn[5])
    c.px(16, 3, stn[3])
    c.px(14, 4, stn[5])
    c.px(16, 4, stn[2])

    # Weathered green moss cushions on north-left roof slope & granite plinth
    for mx, my, mi in (
        (7, 10, 3), (8, 10, 4), (9, 11, 5), (6, 11, 2), (10, 12, 3), (11, 9, 4),
        (7, 41, 2), (8, 42, 3), (9, 43, 4), (22, 42, 2), (23, 41, 1), (13, 35, 3),
    ):
        c.px(mx, my, mos[mi])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-grd-brdg (4x2 = 64x32, Class A)
# 연못 위 붉은 난간 아치형 목교 — Graceful curved timber garden footbridge
# with vermilion railings and carved posts.
# ---------------------------------------------------------------------------
def make_grd_brdg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stn = R["stone"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    cha = R["cha"]
    flw = R["floorwood"]
    wod = R["wood"]
    dwd = R["darkwood"]
    org = R["orange"]

    def arch_dy(x: int) -> int:
        u = (x - 31.5) / 26.5
        if abs(u) >= 1.0:
            return 0
        return int(round(5.0 * (1.0 - u * u)))

    # --- 1) Ground / Pond Contact Shadow Under Arch & Stone Bridgehead Steps ---
    c.rect(2, 26, 61, 29, kur[0])
    c.hline(9, 54, 25, stn[0])
    c.hline(14, 49, 30, stn[0])

    # Left & right granite bridgehead abutments (x=1..7 and x=56..62, y=15..28)
    for ax0, ax1, is_left in ((1, 7, True), (56, 62, False)):
        c.rect(ax0, 15, ax1, 28, kur[0])
        c.rect(ax0 + 1, 16, ax1 - 1, 22, stn[5] if is_left else stn[4])  # 3/4 top landing step
        c.hline(ax0 + 1, ax1 - 1, 16, stn[6] if is_left else stn[5])
        c.vline(ax0 + (2 if is_left else 3), 17, 22, stn[3])             # step tread seam
        c.rect(ax0 + 1, 23, ax1 - 1, 27, stn[3] if is_left else stn[2])  # front granite riser
        c.hline(ax0 + 1, ax1 - 1, 23, stn[4])

    post_xs = [6, 16, 26, 36, 46, 56]

    # --- 2) Back (North) Vermilion Lacquer Balustrade (주칠 난간) ---
    for x in range(6, 58):
        dy = arch_dy(x)
        yt = 8 - dy
        # Top handrail
        c.px(x, yt - 1, dwd[0])
        c.px(x, yt, aka[6])
        c.px(x, yt + 1, brk[4])
        # Lower back rail
        c.px(x, yt + 5, brk[3])
        # Traditional Chinese geometric open lattice balusters between posts
        if ((x + dy) % 3) == 0:
            c.vline(x, yt + 2, yt + 4, brk[3])
        elif (x % 3) == 1:
            c.px(x, yt + 3, brk[4])

    for px0 in post_xs:
        dy = arch_dy(px0)
        yt = 6 - dy
        c.rect(px0 - 1, yt, px0 + 2, yt + 9, dwd[0])
        c.rect(px0, yt + 1, px0 + 1, yt + 8, brk[4])
        c.vline(px0, yt + 2, yt + 8, aka[5])
        # Carved golden-cream lotus finial cap
        c.hline(px0, px0 + 1, yt + 1, cha[7])
        c.px(px0, yt, org[4])

    # --- 3) 3/4 Arched Timber Plank Walkable Deck (visible top plane between railings!) ---
    for x in range(6, 58):
        dy = arch_dy(x)
        yd0 = 14 - dy
        yd1 = 22 - dy
        is_seam = (x % 3) == 0
        for y in range(yd0, yd1 + 1):
            if y == yd0:
                c.px(x, y, wod[1])  # shadow cast by north railing
            elif is_seam:
                c.px(x, y, wod[2])  # transverse plank seam
            elif (x % 3) == 1:
                c.px(x, y, cha[6] if y <= yd0 + 4 else cha[5])  # sunlit plank edge
            else:
                c.px(x, y, cha[5] if y <= yd0 + 5 else flw[3])
        # Center runner plank grain accent
        if not is_seam:
            c.px(x, yd0 + 4, cha[6] if ((x // 3) & 1) == 0 else flw[4])

    # --- 4) Curved Timber Arch Stringer Beam Under Front Deck ---
    for x in range(6, 58):
        dy = arch_dy(x)
        yb = 23 - dy
        c.px(x, yb, dwd[0])
        c.px(x, yb + 1, brk[3])      # vermilion fascia trim
        c.px(x, yb + 2, wod[2])      # heavy dark-timber arch rib
        c.px(x, yb + 3, wod[1])
        c.px(x, yb + 4, kur[0])

    # --- 5) Front (South) Vermilion Lacquer Balustrade & Carved Posts ---
    for x in range(6, 58):
        dy = arch_dy(x)
        yf = 16 - dy
        # Front top handrail (3/4 top highlight + crimson front face + dark underside)
        c.px(x, yf - 1, dwd[0])
        c.px(x, yf, aka[6])
        c.px(x, yf + 1, red[3])
        c.px(x, yf + 2, dwd[0])
        # Open carved lattice struts between front handrail and deck edge (deck peeks through!)
        if (x % 4) == 1:
            c.vline(x, yf + 3, yf + 5, brk[4])
            c.px(x + 1, yf + 4, brk[3])
        elif (x % 4) == 3:
            c.vline(x, yf + 3, yf + 5, brk[3])
        # Lower front toe-rail
        c.px(x, yf + 6, brk[4])

    for px0 in post_xs:
        dy = arch_dy(px0)
        yf = 14 - dy
        c.rect(px0 - 1, yf, px0 + 2, yf + 10, dwd[0])
        c.rect(px0, yf + 1, px0 + 1, yf + 9, brk[4])
        c.vline(px0, yf + 2, yf + 9, aka[5])
        c.vline(px0 + 1, yf + 2, yf + 9, red[2])
        # Carved golden lotus post cap
        c.hline(px0, px0 + 1, yf + 1, cha[7])
        c.px(px0, yf, org[5])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-grd-lotus (3x2 = 48x32, Class B)
# 연꽃·연잎·비단잉어 원형 석재 수반 — Wide carved stone courtyard water basin
# blooming with pink lotus flowers and pads.
# ---------------------------------------------------------------------------
def make_grd_lotus() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    aka = R["aka"]
    whi = R["white"]
    mos = R["moss"]

    # --- 1) Ground Contact Shadow & Carved Stone Cloud Feet (y=25..30) ---
    c.ellipse(23.5, 27.5, 18.5, 3.0, kur[0])
    for fx in (10, 22, 34):
        c.rect(fx, 26, fx + 3, 29, kur[0])
        c.rect(fx + 1, 26, fx + 2, 28, stn[3] if fx < 30 else stn[2])
        c.px(fx + 1, 27, stn[5])

    # --- 2) Wide Carved Granite Basin Body & 3/4 Rim (x=3..44, y=5..27) ---
    # Lower carved basin belly (extruded downward from rim ellipse)
    for dy_off in range(7, 0, -1):
        rx = 20.5 - dy_off * 0.35
        c.ellipse(23.5, 14.5 + dy_off, rx, 9.2, kur[0] if dy_off >= 6 else stn[2])

    # Shaded front stone belly & fluted carved lotus-petal relief panels (y=17..26)
    for y in range(16, 27):
        for x in range(4, 44):
            if c.get_alpha(x, y) == 0:
                continue
            dx = (x - 23.5) / 20.5
            dy = (y - 14.5) / 9.2
            # Only shade front vertical wall outside top rim ellipse
            if dx * dx + dy * dy > 1.02 and y > 15:
                # Outer 1px silhouette stays kuro[0]
                if c.get_alpha(x - 1, y) == 0 or c.get_alpha(x + 1, y) == 0 or c.get_alpha(x, y + 1) == 0:
                    c.px(x, y, kur[0])
                else:
                    flute = ((x - 5) % 5) == 0
                    if flute:
                        c.px(x, y, stn[1])
                    elif x < 18:
                        c.px(x, y, stn[4] if y < 22 else stn[3])
                    elif x < 31:
                        c.px(x, y, stn[3] if y < 23 else stn[2])
                    else:
                        c.px(x, y, stn[2] if y < 22 else stn[1])

    # Top 3/4 thick carved granite rim ring (cx=23.5, cy=14.0, rx=20.5, ry=9.0)
    c.ellipse(23.5, 14.0, 20.5, 9.0, kur[0])
    for y in range(5, 24):
        for x in range(3, 45):
            dx = (x - 23.5) / 19.5
            dy = (y - 14.0) / 8.0
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.25:
                    c.px(x, y, stn[6] if dx + dy < -0.75 else stn[5])
                elif dx + dy < 0.45:
                    c.px(x, y, stn[4])
                else:
                    c.px(x, y, ibu[4])

    # Moss patches clinging to damp stone rim & front belly
    for mx, my, mi in (
        (6, 12, 3), (7, 13, 4), (5, 14, 2), (9, 22, 3), (10, 23, 4),
        (11, 23, 2), (37, 22, 2), (38, 21, 3), (35, 7, 3), (36, 8, 2),
    ):
        c.px(mx, my, mos[mi])

    # --- 3) Deep Jade-Blue Water Interior & Submerged Back Stone Wall ---
    c.ellipse(23.5, 14.2, 16.8, 6.6, kur[0])
    # Submerged 3/4 northern inner granite wall visible above water line
    c.ellipse(23.5, 14.4, 16.0, 5.8, stn[1])
    # Serene deep water surface
    for y in range(9, 21):
        for x in range(8, 40):
            dx = (x - 23.5) / 15.8
            dy = (y - 14.8) / 5.4
            if dx * dx + dy * dy <= 1.0:
                if dy < -0.35:
                    c.px(x, y, gls[1])
                elif dx + dy < 0.2:
                    c.px(x, y, tea[1] if ((x + y) & 1) == 0 else gls[2])
                else:
                    c.px(x, y, gls[3])

    # Subtle concentric water ripples
    for rx_px, ry_px in ((12, 14), (13, 13), (33, 17), (34, 17), (28, 13), (29, 13)):
        c.px(rx_px, ry_px, gls[5])

    # --- 4) Two Swimming Koi Carp (비단잉어) ---
    # Red-and-white Kohaku koi on center-right (x=25..33, y=15..18)
    for kx, ky, kc in (
        (26, 16, whi[6]), (27, 16, aka[5]), (28, 16, aka[4]), (29, 17, whi[5]),
        (30, 17, aka[5]), (31, 18, whi[6]), (32, 17, gls[5]), (25, 15, org[4]),
    ):
        c.px(kx, ky, kc)

    # Golden Yamabuki koi on lower-left (x=13..19, y=16..18)
    for kx, ky, kc in (
        (14, 17, org[5]), (15, 17, org[4]), (16, 16, org[5]), (17, 16, org[3]), (13, 18, gls[5]),
    ):
        c.px(kx, ky, kc)

    # --- 5) Notched Floating Lotus Pads (연잎) & Blooming Pink Lotuses (연꽃) ---
    def lotus_pad(cx: int, cy: int, rx: int, ry: int, notch_dx: int) -> None:
        for oy in range(-ry, ry + 1):
            for ox in range(-rx, rx + 1):
                if ox * ox * (ry * ry) + oy * oy * (rx * rx) <= rx * rx * ry * ry:
                    # Characteristic V-notch cutout in lotus leaf
                    if notch_dx < 0 and ox <= -1 and abs(oy) <= 1 and ox <= oy - 1:
                        continue
                    if notch_dx > 0 and ox >= 1 and abs(oy) <= 1 and ox >= 1 - oy:
                        continue
                    if oy == ry or ox == rx:
                        c.px(cx + ox, cy + oy, fol[1])
                    elif ox + oy <= -2:
                        c.px(cx + ox, cy + oy, fol[5])
                    elif ox == 0 or oy == 0:
                        c.px(cx + ox, cy + oy, grn[4])  # radial leaf veins
                    else:
                        c.px(cx + ox, cy + oy, fol[3])

    lotus_pad(13, 13, 4, 2, -1)
    lotus_pad(23, 12, 5, 3, 1)
    lotus_pad(34, 13, 4, 2, 1)
    lotus_pad(22, 18, 3, 2, -1)

    # Hero blooming pink lotus flower (left-center, rising in 3/4 above rim y=5..12)
    def lotus_bloom(cx: int, cy: int, big: bool) -> None:
        if big:
            c.poly([(cx - 4, cy + 1), (cx, cy - 4), (cx + 4, cy + 1), (cx + 3, cy + 3), (cx - 3, cy + 3)], mpl[0])
            # Outer crimson-pink petals
            for px_o, py_o in ((-3, 1), (3, 1), (-2, 2), (2, 2), (0, 2)):
                c.px(cx + px_o, cy + py_o, red[3] if px_o > 0 else pnk[3])
            # Upper pointed pink-white petals
            for px_o, py_o, pc in (
                (-2, -1, pnk[5]), (-1, -2, pnk[5]), (0, -3, pnk[5]),
                (1, -2, pnk[4]), (2, -1, pnk[4]),
                (-1, 0, pnk[5]), (1, 0, pnk[4]), (0, 1, pnk[3]),
            ):
                c.px(cx + px_o, cy + py_o, pc)
            # Golden lotus seedpod center
            c.px(cx, cy, org[5])
            c.px(cx, cy - 1, org[4])
        else:
            c.rect(cx - 2, cy - 1, cx + 2, cy + 2, mpl[0])
            c.px(cx - 2, cy - 1, None)
            c.px(cx + 2, cy - 1, None)
            c.px(cx - 1, cy, pnk[5])
            c.px(cx + 1, cy, pnk[4])
            c.px(cx, cy - 1, pnk[5])
            c.px(cx, cy + 1, red[3])
            c.px(cx, cy, org[5])

    lotus_bloom(18, 9, True)
    lotus_bloom(32, 11, False)

    # Upright pointed pink lotus bud on slender emerald stem (x=25..27, y=3..10)
    c.vline(26, 6, 10, fol[2])
    c.vline(25, 7, 10, fol[4])
    c.poly([(26, 2), (28, 5), (26, 7), (24, 5)], mpl[0])
    c.px(25, 4, pnk[5])
    c.px(26, 3, pnk[5])
    c.px(26, 4, pnk[4])
    c.px(27, 5, red[3])
    c.px(26, 5, pnk[3])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-grd-tbl (3x2 = 48x32, Class A)
# 정원 둥근 화강암 바둑 석탁·돌의자 — Round carved granite courtyard table
# inlaid with a Go board and stone stools.
# ---------------------------------------------------------------------------
def _draw_drum_stool(c: Canvas, cx: int, cy_top: int) -> None:
    """Draw a carved barrel-shaped Chinese granite garden drum stool (석고 돌의자)."""
    kur = R["kuro"]
    stn = R["stone"]
    mos = R["moss"]

    # Ground contact shadow
    c.ellipse(cx, cy_top + 10.5, 5.2, 2.0, kur[0])

    # Bulging barrel body (y = cy_top .. cy_top + 10)
    c.poly(
        [
            (cx - 3, cy_top - 1), (cx + 3, cy_top - 1),
            (cx + 5, cy_top + 4), (cx + 4, cy_top + 9),
            (cx + 3, cy_top + 10), (cx - 3, cy_top + 10),
            (cx - 4, cy_top + 9), (cx - 5, cy_top + 4),
        ],
        kur[0],
    )
    for y in range(cy_top + 1, cy_top + 10):
        hw = 4 if (cy_top + 3 <= y <= cy_top + 6) else 3
        for x in range(cx - hw, cx + hw + 1):
            if x < cx - 1:
                c.px(x, y, stn[4])
            elif x <= cx + 1:
                c.px(x, y, stn[3])
            else:
                c.px(x, y, stn[1])

    # Carved drum-nail relief studs & bands
    for sx in (cx - 2, cx, cx + 2):
        c.px(sx, cy_top + 3, stn[5] if sx <= cx else stn[3])
        c.px(sx, cy_top + 8, stn[4] if sx <= cx else stn[2])
    # Carved hollow lattice window relief on barrel waist
    c.rect(cx - 1, cy_top + 5, cx + 1, cy_top + 6, stn[1])
    c.px(cx - 2, cy_top + 9, mos[3])

    # 3/4 oval granite seat top
    c.ellipse(cx, cy_top + 0.5, 4.2, 2.2, kur[0])
    c.ellipse(cx, cy_top + 0.5, 3.3, 1.4, stn[5])
    c.hline(cx - 2, cx, cy_top, stn[6])


def make_grd_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    dwd = R["darkwood"]
    whi = R["white"]
    mos = R["moss"]

    # --- 1) Back-North Companion Stone Stool (peeking behind table, x=20..27, y=2..10) ---
    c.ellipse(23.5, 4.5, 4.2, 2.0, kur[0])
    c.rect(20, 5, 27, 9, kur[0])
    c.rect(21, 5, 26, 8, stn[2])
    c.ellipse(23.5, 4.2, 3.2, 1.2, stn[4])
    c.hline(21, 24, 4, stn[5])

    # --- 2) Central Table Contact Shadow & Carved Drum Pedestal (x=13..34, y=18..29) ---
    c.ellipse(23.5, 27.5, 10.5, 2.8, kur[0])
    # Stepped granite base plinth
    c.poly([(16, 25), (31, 25), (32, 28), (28, 29), (19, 29), (15, 28)], kur[0])
    c.hline(17, 29, 26, stn[4])
    c.hline(16, 23, 27, stn[3])
    c.hline(24, 31, 27, stn[2])
    c.hline(18, 29, 28, stn[1])

    # Fluted central stone pedestal column under tabletop shadow
    c.rect(18, 18, 29, 26, kur[0])
    for x in range(19, 29):
        col = stn[4] if x <= 21 else (stn[3] if x <= 25 else stn[1])
        c.vline(x, 20, 25, col)
    c.hline(19, 28, 19, kur[1])  # deep shadow under tabletop overhang
    c.vline(22, 21, 25, stn[2])  # vertical flute
    c.vline(25, 21, 25, stn[1])
    c.px(17, 27, mos[3])
    c.px(18, 28, mos[4])
    c.px(29, 27, mos[2])

    # --- 3) Left & Right Barrel-Shaped Granite Drum Stools (돌의자) ---
    _draw_drum_stool(c, 6, 15)
    _draw_drum_stool(c, 41, 15)

    # --- 4) Thick Round Carved Granite Tabletop (석탁 상판, cx=23.5, cy=12.5, rx=12.5, ry=6.5) ---
    # 3px vertical carved stone rim thickness
    for dy_lip in (3, 2, 1):
        c.ellipse(23.5, 12.5 + dy_lip, 12.5, 6.5, kur[0] if dy_lip == 3 else stn[2])
    # Shade front edge band (y=15..20)
    for y in range(14, 22):
        for x in range(11, 37):
            if c.get_alpha(x, y) == 0:
                continue
            dx = (x - 23.5) / 12.5
            dy = (y - 12.5) / 6.5
            if dx * dx + dy * dy > 1.0 and y >= 15:
                if c.get_alpha(x - 1, y) == 0 or c.get_alpha(x + 1, y) == 0 or c.get_alpha(x, y + 1) == 0:
                    c.px(x, y, kur[0])
                elif ((x - 12) % 4) == 0:
                    c.px(x, y, stn[1])  # carved edge relief notch
                elif x < 21:
                    c.px(x, y, stn[4])
                elif x < 28:
                    c.px(x, y, stn[3])
                else:
                    c.px(x, y, stn[1])

    # Flat sunlit granite tabletop top plane
    c.ellipse(23.5, 12.5, 12.5, 6.5, kur[0])
    for y in range(6, 19):
        for x in range(11, 36):
            dx = (x - 23.5) / 11.5
            dy = (y - 12.5) / 5.6
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.35:
                    c.px(x, y, stn[6])
                elif dx + dy < 0.35:
                    c.px(x, y, stn[5])
                else:
                    c.px(x, y, stn[4])

    # --- 5) Inlaid Go Board (바둑판), Black/White Go Stones & Go Bowls ---
    # Inlaid warm kaya-wood Go board (x=18..29, y=9..15)
    c.frame(18, 9, 29, 15, dwd[1])
    c.rect(19, 10, 28, 14, cha[6])
    # Fine Go grid lines
    for gx in (20, 22, 24, 26):
        c.vline(gx, 10, 14, cha[4])
    for gy in (11, 13):
        c.hline(19, 28, gy, cha[4])

    # Crisp mid-match black & white Go stones (흑백 바둑알)
    black_stones = [(20, 11), (22, 11), (21, 12), (25, 13), (26, 12), (24, 14)]
    white_stones = [(21, 11), (23, 12), (22, 13), (25, 12), (27, 13), (20, 13)]
    for bx, by in black_stones:
        c.px(bx, by, kur[0])
    for wx, wy in white_stones:
        c.px(wx, wy, whi[6])

    # Two tiny lidded Go stone bowls (바둑통) beside the board
    # Left dark rosewood bowl (x=14..16, y=12..14)
    c.rect(14, 12, 16, 14, dwd[0])
    c.px(14, 12, dwd[4])
    c.px(15, 12, dwd[3])
    c.px(15, 13, dwd[2])
    # Right warm jujube-wood bowl (x=31..33, y=11..13)
    c.rect(31, 11, 33, 13, dwd[0])
    c.px(31, 11, cha[7])
    c.px(32, 11, cha[5])
    c.px(32, 12, cha[4])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-grd-gate (4x3 = 64x48, Class A)
# 정원 원형 월문(달문) 백회 벽체 — Classic whitewashed courtyard garden wall
# pierced by a circular timber-trimmed moon gate.
# ---------------------------------------------------------------------------
def make_grd_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stn = R["stone"]
    whi = R["white"]
    crm = R["cream"]
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    mos = R["moss"]

    # --- 1) Ground Contact Shadow & Projecting Granite Threshold Step (y=41..46) ---
    c.rect(1, 43, 62, 45, kur[0])
    c.hline(3, 60, 46, stn[0])

    # --- 2) Whitewashed Plaster Wall Body & Carved Blue-Grey Granite Dado (y=9..43) ---
    # Stepped central wall bay (x=15..48 rises 3px higher than left/right wings!)
    c.rect(1, 11, 62, 43, kur[0])
    c.rect(15, 8, 48, 43, kur[0])

    # Whitewashed Jiangnan plaster fill (백회 벽체)
    for y in range(10, 37):
        for x in range(2, 62):
            if y < 13 and (x < 16 or x > 47):
                continue
            # Top-left subtle plaster daylight gradient
            base = whi[6] if (x + y < 46) else (whi[5] if x < 46 else whi[4])
            c.px(x, y, base)

    # Subtle aged plaster texture patches & eave cast shadow strips
    c.hline(2, 15, 13, whi[2])
    c.hline(2, 15, 14, whi[3])
    c.hline(16, 47, 10, whi[2])
    c.hline(16, 47, 11, whi[3])
    c.hline(48, 61, 13, whi[1])
    c.hline(48, 61, 14, whi[2])
    for px_t, py_t in ((6, 31), (7, 32), (12, 17), (53, 30), (54, 31), (57, 18)):
        c.px(px_t, py_t, crm[4])

    # Lower carved ashlar granite dado base (청회 화강석 기단, y=36..42)
    c.hline(2, 61, 36, stn[4])
    c.rect(2, 37, 61, 42, stn[3])
    c.hline(2, 61, 39, stn[1])  # horizontal stone course joint
    c.hline(2, 61, 42, stn[1])
    for sx in range(8, 60, 9):
        c.vline(sx, 37, 39, stn[1])
        c.vline(sx + 4, 40, 42, stn[1])
        c.px(sx + 1, 37, stn[5])

    # --- 3) Traditional Grey-Tile Lattice Courtyard Windows on Left & Right Wings ---
    for wx0 in (5, 50):
        c.rect(wx0, 19, wx0 + 8, 29, kur[0])
        c.frame(wx0 + 1, 20, wx0 + 7, 28, ibu[4])
        c.rect(wx0 + 2, 21, wx0 + 6, 27, ibu[2])
        # Carve open diamond/cross lattice apertures so background peeks through!
        for ox, oy in ((4, 2), (2, 4), (6, 4), (4, 6)):
            c.px(wx0 + ox, 19 + oy, None)
        # Carved grey-tile lattice bars
        c.px(wx0 + 4, 23, ibu[5])
        c.hline(wx0 + 1, wx0 + 7, 29, stn[5])  # stone window sill

    # --- 4) 3/4 Sloped Cheong-giwa Blue-Grey Tile Coping Roofs (청기와 담장 지붕) ---
    def draw_tile_coping(x0: int, x1: int, y_top: int) -> None:
        # Outer roof silhouette with upturned flying eaves corners
        c.rect(x0, y_top + 1, x1, y_top + 8, kur[0])
        c.px(x0 - 1, y_top + 5, kur[0])
        c.px(x0 - 1, y_top + 4, kaw[5])  # left upturned eave horn
        c.px(x1 + 1, y_top + 5, kur[0])
        c.px(x1 + 1, y_top + 4, kaw[4])  # right upturned eave horn

        # Horizontal top ridge beam (용마루)
        c.hline(x0 + 1, x1 - 1, y_top, kur[0])
        c.hline(x0 + 1, x1 - 1, y_top + 1, kaw[6])
        c.hline(x0 + 1, x1 - 1, y_top + 2, kaw[3])

        # 3/4 sloped barrel tiles (수키와·암키와 ribs every 3px)
        for x in range(x0 + 1, x1):
            phase = (x - x0) % 3
            if phase == 0:
                c.vline(x, y_top + 3, y_top + 6, kaw[1])  # concave pan-tile valley
                c.px(x, y_top + 7, kur[0])                # eave shadow notch
            elif phase == 1:
                c.vline(x, y_top + 3, y_top + 6, kaw[5])  # sunlit convex tile roll
                c.px(x, y_top + 7, kaw[6])                # round drip-tile end-cap (수막새)
            else:
                c.vline(x, y_top + 3, y_top + 6, kaw[3])
                c.px(x, y_top + 7, kaw[4])

    # Left & right lower wing coping roofs (y=5..13)
    draw_tile_coping(1, 15, 5)
    draw_tile_coping(48, 62, 5)
    # Central elevated moon-gate pavilion coping roof (y=2..10)
    draw_tile_coping(14, 49, 2)

    # --- 5) Circular Timber-Trimmed Moon Gate (원형 월문, cx=31.5, cy=27.5) ---
    cx, cy = 31.5, 27.5
    r_outer = 14.6
    r_inner = 11.4

    for y in range(12, 43):
        for x in range(16, 48):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= r_outer:
                if dist >= r_outer - 1.05:
                    # Crisp outer circular frame border against whitewashed plaster
                    c.px(x, y, dwd[0])
                elif dist >= r_inner:
                    # Carved vermilion-lacquered dark timber ring molding
                    if dist <= r_inner + 0.95:
                        c.px(x, y, dwd[0])
                    elif dx + dy < -4.0:
                        c.px(x, y, aka[5] if dist > r_inner + 1.8 else brk[4])
                    elif dx + dy < 6.0:
                        c.px(x, y, brk[3])
                    else:
                        c.px(x, y, brk[1])
                else:
                    # Inside the circular opening!
                    # Show 3/4 wall thickness reveal along the upper-left/top inner soffit
                    dist_reveal = math.hypot(dx - 1.8, dy - 1.6)
                    if dist_reveal >= r_inner - 0.3:
                        if dist_reveal <= r_inner + 0.65:
                            c.px(x, y, dwd[0])
                        else:
                            # Inner wall thickness soffit (plaster + dark timber jamb)
                            c.px(x, y, wod[2] if dy < 0 else whi[2])
                    else:
                        # Genuine transparent circular moon-gate walkthrough aperture!
                        c.px(x, y, None)

    # Carved granite saddle threshold & front stepping stone at base of moon gate (x=20..43, y=39..45)
    c.rect(20, 40, 43, 45, kur[0])
    # Raised round-horned moon-gate stone sill (문지방)
    c.rect(22, 39, 41, 41, stn[5])
    c.hline(23, 37, 39, stn[6])
    c.hline(22, 41, 41, stn[3])
    # Walkable front threshold step slab
    c.rect(21, 42, 42, 43, stn[4])
    c.hline(21, 35, 42, stn[5])
    c.hline(21, 42, 44, stn[2])

    # Moss & creeping ivy accents along damp lower wall dado & roof tile valleys
    for mx, my, mi in (
        (3, 41, 2), (4, 41, 3), (5, 42, 4), (17, 41, 3), (18, 42, 4),
        (45, 42, 3), (46, 41, 2), (58, 42, 4), (59, 41, 3), (60, 40, 2),
        (19, 5, 3), (20, 6, 4), (52, 8, 3), (53, 9, 2),
    ):
        c.px(mx, my, mos[mi])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-grd-step (3x2 = 48x32, Class C, decal)
# 이끼 낀 자갈길 화강암 디딤돌(바닥) — Walkable irregular flat courtyard
# stepping stones set in raked pale gravel.
# ---------------------------------------------------------------------------
def make_grd_step() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (Strictly flat walkable Class C decal, NO drop shadow!)
    stn = R["stone"]
    flg = R["flagstone"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    mos = R["moss"]
    aka = R["aka"]

    # --- 1) Organic Meandering Raked Pale Gravel Bed (자갈길, non-rectangular!) ---
    stones_centers = [
        (10.0, 16.5, 5.2, 4.2),
        (21.5, 11.5, 6.0, 4.5),
        (26.0, 21.5, 5.5, 4.0),
        (38.0, 15.0, 5.4, 4.5),
    ]

    # Build gravel footprint from overlapping soft organic lobes around the stepping path
    gravel_lobes = [
        (9.5, 16.5, 8.2, 7.0),
        (17.0, 14.0, 8.5, 7.8),
        (23.5, 16.0, 10.5, 10.2),
        (31.5, 17.5, 9.2, 8.5),
        (38.5, 15.0, 8.0, 7.0),
    ]

    for y in range(2, 30):
        for x in range(1, 47):
            # Evaluate smooth union of lobes + pebble boundary jitter (zero rectangular edge!)
            best = 9.0
            for lx, ly, lrx, lry in gravel_lobes:
                d = math.hypot((x - lx) / lrx, (y - ly) / lry)
                if d < best:
                    best = d
            jitter = (((x * 7 + y * 13) ^ (x * 3)) & 3) * 0.045
            if best <= 0.96 - jitter:
                # Concentric raked courtyard gravel wave grooves around nearest stepping stone
                min_sd = min(
                    math.hypot(x - sx, (y - sy) * 1.25) for sx, sy, _, _ in stones_centers
                )
                ring = int(round(min_sd)) % 3
                if best >= 0.84 - jitter:
                    # Soft mossy/pebble Transition Rim blending naturally into ground tiles
                    c.px(x, y, mos[2] if ((x + y) & 1) == 0 else crm[3])
                elif ring == 0:
                    c.px(x, y, crm[3] if ((x ^ y) & 1) == 0 else kin[2])  # raked groove trough
                elif ring == 1:
                    c.px(x, y, crm[5])                                    # sunlit gravel crest
                else:
                    c.px(x, y, kin[4] if ((x + y) & 1) == 0 else crm[4])

    # Fine individual pebble speckles & scattered edge stones outside main bed
    for px_s, py_s, pc_s in (
        (2, 13, crm[4]), (3, 21, mos[3]), (13, 6, mos[3]), (14, 5, crm[3]),
        (20, 4, crm[4]), (28, 5, mos[2]), (34, 7, crm[4]), (45, 12, crm[3]),
        (45, 18, mos[2]), (34, 26, mos[3]), (20, 27, crm[3]), (13, 24, mos[2]),
        (16, 18, whi[5]), (31, 13, whi[5]), (15, 10, aka[4]), (33, 21, stn[3]),
    ):
        c.px(px_s, py_s, pc_s)

    # --- 2) Four Flat Irregular Natural Granite Stepping Stones (화강암 디딤돌) ---
    def draw_flat_slab(pts: list[tuple[float, float]], cx: int, cy: int, tone: str = "stone") -> None:
        ramp = stn if tone == "stone" else flg
        # 1px recessed gravel-tucked seam (strictly flush with ground, no vertical wall!)
        c.poly(pts, ramp[1])
        # Shrink polygon 1px inward for flat walkable granite top
        inner = [
            (
                px_i + (0.75 if px_i < cx else (-0.75 if px_i > cx else 0.0)),
                py_i + (0.75 if py_i < cy else (-0.75 if py_i > cy else 0.0)),
            )
            for px_i, py_i in pts
        ]
        c.poly(inner, ramp[4])
        # Subtle flat top-left sheen & natural granite mineral speckles
        for sy in range(cy - 4, cy + 5):
            for sx in range(cx - 6, cx + 7):
                if 0 <= sx < c.w and 0 <= sy < c.h:
                    rgb = tuple(int(v) for v in c.buf[sy, sx, :3])
                    if rgb == ramp[4][:3]:
                        if (sx - cx) + (sy - cy) <= -3:
                            c.px(sx, sy, ramp[5])
                        elif ((sx * 5 + sy * 9) % 11) == 0:
                            c.px(sx, sy, ramp[3])
                        elif ((sx * 3 + sy * 7) % 13) == 0 and len(ramp) > 6:
                            c.px(sx, sy, ramp[6])

    # Stone 1: Left entry pentagonal granite slab (x=4..14, y=12..21)
    draw_flat_slab([(5, 14), (9, 12), (14, 13), (15, 18), (12, 21), (6, 20), (4, 17)], 10, 16, "flagstone")

    # Stone 2: Upper-mid broad scholar stepping stone (x=16..27, y=7..16)
    draw_flat_slab([(16, 10), (20, 7), (26, 8), (28, 12), (25, 16), (18, 15), (15, 13)], 21, 11, "stone")
    # Hairline weathered moss fissure across Stone 2
    c.px(21, 10, mos[2])
    c.px(22, 11, mos[3])
    c.px(23, 11, flg[2])

    # Stone 3: Lower-mid offset companion flagstone (x=20..31, y=18..26)
    draw_flat_slab([(21, 19), (26, 17), (31, 19), (32, 23), (28, 26), (22, 25), (20, 22)], 26, 21, "flagstone")

    # Stone 4: Right exit granite slab (x=33..44, y=10..20)
    draw_flat_slab([(33, 13), (37, 10), (43, 11), (44, 16), (41, 20), (35, 19), (33, 16)], 38, 15, "stone")

    # Lush flat moss cushions tucked along damp stone crevices & pebble joints
    moss_tufts = [
        (8, 12, 3), (9, 12, 4), (10, 13, 5),
        (17, 15, 2), (18, 15, 4), (19, 16, 3),
        (27, 8, 3), (28, 9, 4),
        (30, 18, 2), (31, 17, 4), (32, 18, 5), (33, 17, 3),
        (21, 25, 3), (22, 25, 4),
        (41, 19, 3), (42, 18, 4),
    ]
    for mx, my, mi in moss_tufts:
        c.px(mx, my, mos[mi])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-grd-rock", 3, 3, "Class A", make_grd_rock),
    ("mu-w01-grd-bamb", 3, 4, "Class B", make_grd_bamb),
    ("mu-w01-grd-plum", 4, 4, "Class B", make_grd_plum),
    ("mu-w01-grd-pine", 4, 4, "Class B", make_grd_pine),
    ("mu-w01-grd-lnt", 2, 3, "Class A", make_grd_lnt),
    ("mu-w01-grd-brdg", 4, 2, "Class A", make_grd_brdg),
    ("mu-w01-grd-lotus", 3, 2, "Class B", make_grd_lotus),
    ("mu-w01-grd-tbl", 3, 2, "Class A", make_grd_tbl),
    ("mu-w01-grd-gate", 4, 3, "Class A", make_grd_gate),
    ("mu-w01-grd-step", 3, 2, "Class C (decal)", make_grd_step),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b04 Sect Garden, Pond, Taihu Rock & Bamboo (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(66, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 78, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 78, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(92, 102, 126, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 46, 60, 255),
            outline=(92, 102, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(158, 170, 194, 255),
        )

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
