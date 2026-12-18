#!/usr/bin/env python3
"""1-Pass pixel-art generator for Murim Wuxia batch mu03_b06.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b06
Title: 만독곡·독초 정원·고독 항아리·해골숲 (10)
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

    def outline_opaque(self, outline_col: RGBA) -> None:
        """Add 4-connected dark non-black outline around currently opaque pixels."""
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = outline_col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-psn-flw — 48x48px (3x3, Class B)
# 거대 발광 자줏빛 식인 독화(만다라화) — Sinister oversized purple-and-crimson
# spotted poison flower oozing pale green nectar.
# ---------------------------------------------------------------------------
def make_psn_flw() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    mpl = R["maple"]
    red = R["red"]
    pnk = R["pink"]
    nvy = R["navy"]
    brk = R["brick"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    ced = R["cedar"]
    soi = R["soil"]
    kur = R["kuro"]

    # Ground contact shadow & dark mossy swamp mound (y=30..45)
    c.ellipse(24.0, 38.5, 19.5, 6.5, kur[0])
    c.ellipse(24.0, 37.0, 17.5, 5.5, soi[0])
    c.ellipse(23.5, 36.0, 15.0, 4.5, fol[0])

    # Jagged basal serrated poison leaves & thorny root tendrils splaying outward
    basal_leaves = [
        # (tip_x, tip_y, base_x, base_y, lit)
        (4, 34, 16, 32, True),
        (6, 22, 16, 25, True),
        (43, 34, 31, 32, False),
        (42, 22, 31, 25, False),
        (11, 42, 19, 36, True),
        (36, 42, 28, 36, False),
        (14, 12, 20, 18, True),
        (34, 12, 28, 18, False),
    ]
    for tx, ty, bx, by, is_lit in basal_leaves:
        for t in range(11):
            u = t / 10.0
            lx = int(round(bx + (tx - bx) * u))
            ly = int(round(by + (ty - by) * u))
            rad = 2 if 0.2 <= u <= 0.75 else 1
            c.ellipse(lx, ly, rad + 0.6, rad + 0.3, fol[0])
            c.ellipse(lx, ly, rad - 0.1, max(0.7, rad - 0.3), fol[2] if is_lit else fol[1])
            if is_lit and t % 3 == 1:
                c.px(lx - 1, ly - 1, fol[3])
        # Leaf vein & hooked thorn tip
        c.line(bx, by, tx, ty, fol[3] if is_lit else fol[2])
        c.px(tx, ty, fol[0])

    # --- 5 Fleshy Carnivorous Petals in 3/4 Top-Down Foreshortening ---
    # Helper to render a plump spotted purple-crimson petal lobe
    def draw_petal(cx: float, cy: float, rx: float, ry: float, ang_deg: float, front_droop: bool = False) -> None:
        rad_a = math.radians(ang_deg)
        ca, sa = math.cos(rad_a), math.sin(rad_a)
        for y in range(max(1, int(cy - max(rx, ry) - 2)), min(46, int(cy + max(rx, ry) + 3))):
            for x in range(max(1, int(cx - max(rx, ry) - 2)), min(46, int(cx + max(rx, ry) + 3))):
                dx = x - cx
                dy = y - cy
                ux = (dx * ca + dy * sa) / rx
                uy = (-dx * sa + dy * ca) / ry
                # Slightly pointed/scalloped petal tip
                d2 = ux * ux + uy * uy * (1.0 + 0.18 * ux)
                if d2 <= 1.05:
                    if d2 >= 0.80:
                        col = mpl[0] if (x + y) % 2 == 0 else nvy[0]
                    else:
                        # Top-left directional light + crimson inner warmth + violet outer curve
                        light = -(dx / rx) * 0.55 - (dy / ry) * 0.65
                        if front_droop and dy > 1.5:
                            # Front overhanging vertical thickness of thick fleshy petal
                            col = mpl[1] if dx > 2 else red[1]
                        elif light > 0.38:
                            col = pnk[4] if d2 > 0.35 else red[4]
                        elif light > 0.05:
                            col = red[3] if d2 < 0.45 else pnk[3]
                        elif light > -0.30:
                            col = mpl[3] if (x + y) % 3 != 0 else nvy[3]
                        else:
                            col = mpl[1] if d2 < 0.55 else nvy[1]
                    c.px(x, y, col)

    # Back-left & back-right petals
    draw_petal(16.0, 13.5, 9.2, 6.8, -28.0)
    draw_petal(31.5, 13.8, 9.2, 6.8, 28.0)
    # Wide left & right lateral petals
    draw_petal(11.5, 24.5, 10.2, 7.4, 12.0)
    draw_petal(36.0, 24.8, 10.2, 7.4, -12.0)
    # Heavy drooping front-center petal (with thick 3/4 front lip)
    draw_petal(24.0, 33.5, 10.8, 7.8, 90.0, front_droop=True)

    # --- Raised Luminescent Wart-Spots across all 5 petals ---
    spots = [
        # (x, y, big)
        (13, 11, True), (17, 9, False), (11, 14, False),
        (31, 10, True), (35, 13, False), (29, 14, False),
        (6, 23, True), (10, 21, False), (8, 27, True), (13, 28, False),
        (38, 22, True), (41, 25, False), (35, 28, True), (39, 28, False),
        (19, 34, True), (28, 35, True), (23, 38, False), (17, 37, False), (30, 38, False),
    ]
    for sx, sy, is_big in spots:
        if is_big:
            c.rect(sx - 1, sy, sx + 1, sy + 1, mpl[1])
            c.px(sx - 1, sy, pnk[5])
            c.px(sx, sy, red[5])
            c.px(sx, sy + 1, pnk[3])
        else:
            c.px(sx, sy, pnk[5])
            c.px(sx + 1, sy, mpl[2])

    # --- Central 3/4 Fleshy Calyx Ring & Gaping Nectar Maw (cx=24, cy=22.5) ---
    # Raised fleshy purple-crimson lip ring
    c.ellipse(24.0, 22.8, 10.8, 7.6, mpl[0])
    c.ellipse(24.0, 22.4, 9.8, 6.7, red[2])
    c.ellipse(23.5, 21.8, 9.0, 6.0, red[3])
    # Top-left bright rim highlight on the raised calyx collar
    for rx_i in range(16, 26):
        c.px(rx_i, 16 if rx_i > 19 else 17, pnk[4])

    # Deep dark digestive cavity
    c.ellipse(24.0, 22.8, 7.8, 5.0, fol[0])
    # Glowing bubbling pale-green venom nectar pool inside maw
    c.ellipse(24.0, 23.2, 6.8, 4.2, fol[3])
    c.ellipse(23.6, 23.0, 5.4, 3.2, grn[4])
    c.ellipse(23.0, 22.6, 3.5, 2.0, grn[5])
    # Specular luminescent nectar bubbles inside maw
    c.rect(21, 21, 22, 22, mid[7])
    c.px(26, 23, grn[5])
    c.px(27, 22, mid[6])

    # Sinister inward-pointing pale fang/barb spines ringing the maw edge
    teeth = [
        (17, 21, 18, 22), (20, 18, 20, 19), (24, 17, 24, 19), (28, 18, 27, 19),
        (31, 21, 30, 22), (18, 25, 19, 24), (29, 25, 28, 24),
    ]
    for tx0, ty0, tx1, ty1 in teeth:
        c.px(tx0, ty0, ced[6])
        c.px(tx1, ty1, ced[4])

    # --- Viscous Pale-Green Nectar Oozing over Front Calyx Lip & Dripping Down ---
    # Overflow stream 1 (left-front drip)
    c.rect(21, 26, 23, 30, fol[3])
    c.vline(22, 25, 33, grn[4])
    c.vline(21, 26, 31, grn[5])
    c.px(21, 27, mid[7])
    c.rect(21, 33, 22, 35, grn[5])  # plump hanging droplet
    c.px(21, 34, mid[7])
    # Overflow stream 2 (right-front drip + puddled drop on ground below!)
    c.vline(26, 26, 30, fol[4])
    c.vline(25, 26, 31, grn[5])
    c.px(25, 31, mid[7])
    # Glowing nectar puddle splash at base (y=41..43)
    c.ellipse(23.5, 42.0, 3.5, 1.3, fol[3])
    c.hline(22, 25, 42, grn[5])
    c.px(22, 42, mid[7])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-psn-mush — 48x32px (3x2, Class B)
# 형광 연두빛 대형 독버섯 군락 — Cluster of plump spotted emerald-and-violet
# glowing cave toadstools on mossy soil.
# ---------------------------------------------------------------------------
def make_psn_mush() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    nvy = R["navy"]
    pnk = R["pink"]
    mpl = R["maple"]
    lan = R["lane"]
    mos = R["moss"]
    soi = R["soil"]
    asp = R["asphalt"]
    kur = R["kuro"]

    # --- Damp Mossy Cave-Soil Mound (3/4 footprint y=20..30) ---
    c.ellipse(24.0, 26.5, 21.0, 4.5, kur[0])
    c.ellipse(24.0, 25.5, 19.5, 4.2, soi[0])
    c.ellipse(23.5, 25.0, 17.5, 3.5, asp[1])
    # Patchy dark emerald & violet cave moss tufts on soil
    moss_patches = [
        (9, 25, 3.2, 1.5, mos[1], fol[3]),
        (16, 27, 4.0, 1.6, fol[1], grn[3]),
        (26, 27, 4.5, 1.6, mos[1], mos[3]),
        (36, 26, 3.8, 1.5, asp[2], nvy[3]),
        (21, 24, 5.0, 1.8, fol[0], fol[2]),
    ]
    for mx, my, mrx, mry, mc0, mc1 in moss_patches:
        c.ellipse(mx, my, mrx, mry, mc0)
        c.hline(int(mx - mrx + 1), int(mx + 1), int(my), mc1)

    def draw_toadstool(
        cx: int,
        cap_cy: int,
        cap_rx: int,
        cap_ry: int,
        stalk_w: int,
        stalk_bot: int,
        emerald_primary: bool = True,
    ) -> None:
        """Draw one plump 3/4 glowing cave toadstool with visible stalk, gill shadow, and spotted dome."""
        # 1) Plump curved stalk emerging from mossy soil
        sx0 = cx - stalk_w // 2
        sx1 = sx0 + stalk_w - 1
        gill_y = cap_cy + cap_ry - 1
        for sy in range(gill_y, stalk_bot + 1):
            # Subtle organic flare at base of stalk
            flare = 1 if sy >= stalk_bot - 1 and stalk_w >= 4 else 0
            c.px(sx0 - flare - 1, sy, asp[0])
            c.px(sx1 + flare + 1, sy, asp[0])
            for xx in range(sx0 - flare, sx1 + flare + 1):
                rel = xx - (sx0 - flare)
                if sy <= gill_y + 1:
                    col = asp[2]  # cast shadow directly under cap gills
                elif rel == 0:
                    col = mos[5] if emerald_primary else lan[5]
                elif rel == 1:
                    col = mos[4] if emerald_primary else lan[4]
                elif rel <= stalk_w - 2 + flare:
                    col = lan[3]
                else:
                    col = asp[2]
                c.px(xx, sy, col)
        # Ground root shadow
        c.hline(sx0 - 1, sx1 + 2, stalk_bot + 1, soi[0])

        # 2) Dark 3/4 gill rim under cap skirt
        c.ellipse(cx, cap_cy + cap_ry - 1, cap_rx - 0.5, max(1.5, cap_ry * 0.42), nvy[0])
        c.hline(cx - cap_rx + 2, cx + cap_rx - 2, cap_cy + cap_ry - 1, asp[2])

        # 3) Plump 3/4 Dome Cap (top-left lit bioluminescent emerald & violet)
        for y in range(cap_cy - cap_ry - 1, cap_cy + cap_ry + 1):
            for x in range(cx - cap_rx - 1, cx + cap_rx + 2):
                dx = (x - cx) / max(cap_rx, 1.0)
                # Asymmetric dome: rounder tall top, flatter skirt bottom!
                ry_eff = cap_ry * (1.12 if y < cap_cy else 0.78)
                dy = (y - cap_cy) / max(ry_eff, 1.0)
                r2 = dx * dx + dy * dy
                if r2 <= 1.04:
                    if r2 >= 0.80:
                        col = fol[0] if emerald_primary else nvy[0]
                    else:
                        light = -dx * 0.55 - dy * 0.68
                        if emerald_primary:
                            # Glowing fluorescent emerald-chartreuse cap with violet lower-rim blush
                            if dy > 0.42 and dx > -0.1:
                                col = nvy[2] if dx > 0.35 else fol[2]
                            elif light > 0.48:
                                col = mid[7]
                            elif light > 0.20:
                                col = grn[5]
                            elif light > -0.08:
                                col = lwn[5] if (x + y) % 2 == 0 else fol[5]
                            elif light > -0.35:
                                col = fol[4]
                            else:
                                col = fol[2]
                        else:
                            # Deep violet-purple cap with glowing emerald spots & rim sheen
                            if light > 0.42:
                                col = pnk[4]
                            elif light > 0.12:
                                col = nvy[4] if (x + y) % 2 == 0 else pnk[3]
                            elif light > -0.22:
                                col = nvy[3]
                            else:
                                col = mpl[1] if dy > 0.2 else nvy[1]
                    c.px(x, y, col)

        # 4) Contrasting Bioluminescent Wart-Spots on Dome
        if emerald_primary:
            # Rich violet-magenta wart spots on glowing emerald cap
            spot_c_hi, spot_c_mid, spot_c_dk = pnk[4], pnk[2], nvy[1]
        else:
            # Glowing neon-green wart spots on violet cap
            spot_c_hi, spot_c_mid, spot_c_dk = mid[7], grn[5], fol[3]

        if cap_rx >= 8:
            pts = [(-4, -3, 2), (2, -4, 2), (-6, 1, 1), (-1, 1, 2), (5, 0, 2), (3, 3, 1)]
        elif cap_rx >= 6:
            pts = [(-3, -2, 2), (2, -2, 1), (0, 1, 2), (4, 1, 1)]
        else:
            pts = [(-1, -1, 1), (2, 0, 1)]

        for ox, oy, sz in pts:
            wx, wy = cx + ox, cap_cy + oy
            if sz == 2:
                c.rect(wx, wy, wx + 1, wy + 1, spot_c_mid)
                c.px(wx, wy, spot_c_hi)
                c.px(wx + 1, wy + 1, spot_c_dk)
            else:
                c.px(wx, wy, spot_c_hi)
                c.px(wx + 1, wy, spot_c_mid)

    # Render cluster back-to-front for crisp 3/4 overlapping depth:
    # 1. Back-right violet-capped medium toadstool
    draw_toadstool(cx=32, cap_cy=12, cap_rx=7, cap_ry=5, stalk_w=4, stalk_bot=24, emerald_primary=False)
    # 2. Hero back-left-center giant glowing emerald toadstool
    draw_toadstool(cx=20, cap_cy=9, cap_rx=10, cap_ry=7, stalk_w=5, stalk_bot=25, emerald_primary=True)
    # 3. Mid-left plump violet-spotted emerald toadstool
    draw_toadstool(cx=10, cap_cy=16, cap_rx=6, cap_ry=4, stalk_w=3, stalk_bot=26, emerald_primary=True)
    # 4. Mid-right plump emerald toadstool
    draw_toadstool(cx=38, cap_cy=18, cap_rx=6, cap_ry=4, stalk_w=3, stalk_bot=27, emerald_primary=True)
    # 5. Front-center baby violet-emerald sprout mushroom
    draw_toadstool(cx=26, cap_cy=20, cap_rx=4, cap_ry=3, stalk_w=2, stalk_bot=27, emerald_primary=False)

    # Floating glowing spore motes around caps (1px crisp pixels, binary alpha)
    spores = [(6, 10, grn[5]), (13, 3, mid[7]), (29, 4, grn[5]), (42, 11, pnk[4]), (25, 16, mid[7])]
    for spx, spy, scol in spores:
        c.px(spx, spy, scol)

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-psn-vat — 32x48px (2x3, Class A)
# 독충·고독 배양하는 봉인 옹기 독단지 — Talisman-sealed dark ceramic venom urn
# venting eerie pale-green wisps.
# ---------------------------------------------------------------------------
def make_psn_vat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    asp = R["asphalt"]
    kaw = R["kawara"]
    brk = R["brick"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    tel = R["teal"]
    dwd = R["darkwood"]
    soi = R["soil"]

    # Ground contact shadow (y=42..45)
    c.ellipse(15.5, 43.0, 12.0, 3.0, kur[0])
    c.hline(6, 25, 45, kur[1])

    # --- Braided Straw Cushion Ring Base (짚단 받침, y=38..44) ---
    c.ellipse(15.5, 41.2, 10.5, 3.2, dwd[0])
    for y in range(39, 44):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.8
            dy = (y - 41.2) / 2.5
            if dx * dx + dy * dy <= 1.0:
                if (x + y) % 3 == 0:
                    c.px(x, y, cha[6] if x < 16 else cha[4])
                elif (x + y) % 3 == 1:
                    c.px(x, y, cha[4] if x < 17 else cha[3])
                else:
                    c.px(x, y, soi[2])

    # --- Plump Dark-Glazed Ceramic Gu-Urn Belly (x=5..26, y=17..41) ---
    for y in range(17, 42):
        # Classic Korean/Chinese Onggi profile: narrow neck at y=17, wide shoulder at y=25..28, tapered foot at y=41
        t = (y - 17) / 24.0
        if t < 0.38:
            u = t / 0.38
            half_w = 6.8 + 4.2 * math.sin(u * math.pi * 0.5)
        else:
            u = (t - 0.38) / 0.62
            half_w = 11.0 - 3.4 * (u ** 1.35)

        x0 = int(round(15.5 - half_w))
        x1 = int(round(15.5 + half_w))
        c.px(x0, y, kur[0])
        c.px(x1, y, kur[0])
        for x in range(x0 + 1, x1):
            nx = (x - 15.5) / max(half_w, 1.0)
            ny = (y - 27.0) / 13.0
            # Glossy dark iron-purple-black stoneware glaze with curved top-left specular gleam
            if -0.68 <= nx <= -0.34 and -0.58 <= ny <= 0.22:
                col = kaw[5] if (-0.56 <= nx <= -0.44 and ny < -0.1) else kaw[3]
            elif nx < -0.25:
                col = asp[3] if ny < 0.3 else asp[2]
            elif nx < 0.20:
                col = asp[2] if ny < 0.2 else asp[1]
            elif nx < 0.62:
                col = kur[1] if ny > -0.2 else asp[1]
            else:
                col = kur[2]  # subtle rim bounce light on far right ceramic curve
            c.px(x, y, col)

    # Bottom curve outline of urn sitting inside straw ring
    c.hline(9, 22, 41, kur[0])

    # Embossed dark ceramic shoulder band + centipede-wave relief around y=22..23
    for x in range(7, 25):
        if c.get_alpha(x, 22) == 255 and x not in (7, 24):
            c.px(x, 22, brk[1] if x % 2 == 0 else asp[3])
            c.px(x, 23, kur[0] if x % 2 == 1 else asp[1])

    # --- Stretched Crimson Oil-Cloth Cover & Hemp Rope Neck Binding (y=12..19) ---
    # 3/4 Cloth skirt draped over flared ceramic rim (y=14..19, x=7..24)
    c.ellipse(15.5, 15.0, 8.5, 3.4, dwd[0])
    c.ellipse(15.5, 14.5, 7.6, 2.7, red[2])
    c.ellipse(14.8, 14.0, 5.8, 1.9, red[3])
    c.hline(11, 16, 13, red[4])  # top-left lit cloth crown

    # Scalloped cloth folds hanging below neck rope (y=17..20)
    for fx in (8, 10, 12, 15, 18, 20, 22):
        c.px(fx, 18, red[1] if fx < 17 else red[0])
        c.px(fx + 1, 18, red[2] if fx < 16 else red[1])
        c.px(fx, 19, dwd[0])

    # Tight double-wrapped hemp rope binding around neck (y=16..17)
    c.hline(8, 23, 16, cha[6])
    c.hline(8, 23, 17, cha[4])
    c.px(8, 16, dwd[0])
    c.px(23, 16, dwd[0])
    c.px(22, 16, cha[3])

    # Cracked/punctured dark vent gap on upper-right of cloth seal (x=17..20, y=13..15)
    # oozing green venom crust down the urn shoulder!
    c.rect(17, 13, 20, 15, fol[0])
    c.px(18, 14, grn[4])
    c.px(19, 14, mid[7])
    # Dried/oozing toxic green drip down right-front shoulder (x=20..21, y=17..25)
    c.vline(20, 17, 23, fol[3])
    c.vline(19, 18, 21, grn[4])
    c.px(20, 24, grn[5])

    # --- Yellow Taoist Sealing Talisman (봉인 부적) Pasted on Front Belly (x=11..18, y=18..34) ---
    c.rect(11, 18, 18, 34, dwd[0])
    c.rect(12, 18, 17, 33, org[4])
    # Top-left bright paper sheen & lower curl shadow
    c.vline(12, 18, 31, org[5])
    c.hline(12, 16, 18, cha[7])
    c.vline(17, 20, 33, org[3])
    c.hline(12, 17, 33, cha[5])
    # Crisp Cinnabar-Red "蠱/封" Seal Runes down the paper talisman
    rune_pts = [
        (14, 20), (15, 20), (13, 21), (16, 21),
        (14, 22), (15, 22),
        (13, 24), (14, 24), (15, 24), (16, 24),
        (14, 25), (15, 26), (13, 27), (16, 27),
        (14, 29), (15, 29), (13, 30), (15, 30), (14, 31),
    ]
    for rx, ry in rune_pts:
        c.px(rx, ry, red[2] if ry % 2 == 0 else red[1])

    # --- Eerie Pale-Green Gu-Venom Wisps Venting Upward (y=1..14) ---
    # S-curving toxic vapor plume rising from the breached seal at (18, 13) + secondary wisp left
    wisp_main = [
        (18, 13, mid[7]), (19, 12, grn[5]), (20, 11, fol[5]), (20, 10, grn[5]),
        (19, 9, mid[7]), (18, 8, grn[5]), (17, 7, tel[5]), (16, 6, grn[4]),
        (16, 5, fol[5]), (17, 4, grn[5]), (18, 3, tel[5]), (19, 2, fol[4]),
    ]
    for wx, wy, wcol in wisp_main:
        c.px(wx, wy, wcol)
        c.px(wx - 1, wy, grn[4] if wcol == mid[7] else fol[3])
        if wy in (7, 8, 9, 11):
            c.px(wx + 1, wy, fol[3])

    # Secondary smaller ghostly curl on upper-left (x=11..13, y=5..11)
    for wx, wy, wcol in ((13, 11, fol[4]), (12, 10, grn[4]), (11, 9, grn[5]), (11, 8, tel[5]), (12, 7, fol[4]), (13, 5, grn[5])):
        c.px(wx, wy, wcol)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-psn-tree — 48x64px (3x4, Class B)
# 보랏빛 독이끼 뒤덮인 고사목(클러스터) — Twisted dead grey swamp tree draped
# with creeping violet poison-moss clusters (CRITICAL: gnarled twisted branches
# + organic multi-lobed moss tufts, NEVER a smooth oval).
# ---------------------------------------------------------------------------
def make_psn_tree() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    pav = R["pavement"]
    ibu = R["ibushi"]
    stn = R["stone"]
    asp = R["asphalt"]
    nvy = R["navy"]
    pnk = R["pink"]
    mpl = R["maple"]
    lan = R["lane"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    soi = R["soil"]
    kur = R["kuro"]

    # Ground contact shadow beneath splayed swamp roots (y=53..61)
    c.ellipse(24.0, 57.0, 18.5, 4.2, kur[0])
    c.ellipse(9.5, 58.0, 6.5, 2.2, kur[0])
    c.ellipse(38.0, 58.0, 6.5, 2.2, kur[0])
    # Muddy swamp pockets around roots
    c.ellipse(23.5, 56.5, 15.0, 3.2, soi[0])

    # Helper to draw tapered gnarled deadwood limb segments with weathered grey bark fissures
    def draw_limb(pts: list[tuple[float, float, float]]) -> None:
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 2.0))
            for s in range(steps + 1):
                u = s / steps
                cx = x0 + (x1 - x0) * u
                cy = y0 + (y1 - y0) * u
                rr = r0 + (r1 - r0) * u
                ir = int(math.ceil(rr)) + 1
                for yy in range(int(cy) - ir, int(cy) + ir + 1):
                    for xx in range(int(cx) - ir, int(cx) + ir + 1):
                        dist = math.hypot(xx - cx, yy - cy)
                        if dist <= rr:
                            # Cylindrical top-left bark shading + vertical gnarled fissures
                            nx = (xx - cx) / max(rr, 0.6)
                            fissure = ((xx * 3 + yy) % 7 == 0) and rr >= 2.2
                            if dist >= rr - 0.85:
                                col = asp[0] if nx > 0 else pav[0]
                            elif fissure:
                                col = pav[1]
                            elif nx < -0.38:
                                col = ibu[5]
                            elif nx < 0.08:
                                col = pav[4]
                            elif nx < 0.48:
                                col = pav[2]
                            else:
                                col = asp[1]
                            c.px(xx, yy, col)

    # --- 1) Splayed Claw-like Swamp Roots (y=48..60) ---
    draw_limb([(21, 50, 3.6), (14, 54, 2.5), (8, 57, 1.6), (4, 59, 0.9)])
    draw_limb([(19, 52, 2.6), (15, 57, 1.8), (12, 60, 1.0)])
    draw_limb([(25, 51, 3.8), (24, 56, 2.4), (22, 60, 1.1)])
    draw_limb([(28, 50, 3.5), (34, 54, 2.5), (40, 57, 1.6), (44, 58, 0.9)])
    draw_limb([(27, 52, 2.4), (31, 58, 1.6), (34, 60, 1.0)])

    # --- 2) S-Curved Gnarled Dead Trunk & Crooked Skeletal Boughs ---
    # Main twisted trunk (swaying left at waist, leaning right at shoulder, forking into jagged limbs)
    draw_limb([
        (24, 52, 5.8),
        (21, 45, 5.2),
        (19, 38, 4.6),
        (22, 31, 4.2),
        (25, 25, 3.6),
    ])
    # Hollow dark rot knot in lower trunk (x=20..24, y=43..48) with eerie green spore-eyes inside!
    c.ellipse(22.0, 45.5, 2.4, 3.0, asp[0])
    c.ellipse(22.0, 45.5, 1.5, 2.1, kur[0])
    c.px(21, 45, grn[5])
    c.px(23, 45, grn[4])

    # Lower-left dead broken snag branch (bare skeletal fork poking out!)
    draw_limb([(19, 37, 2.6), (12, 34, 1.9), (6, 31, 1.3), (2, 28, 0.8)])
    draw_limb([(10, 33, 1.3), (7, 36, 0.8)])  # downward dead twig hook

    # Upper-left sweeping gnarled limb + forked dead tips
    draw_limb([(22, 29, 3.2), (15, 22, 2.5), (9, 16, 1.8), (4, 11, 1.1), (2, 8, 0.8)])
    draw_limb([(13, 20, 1.6), (11, 11, 1.1), (9, 6, 0.8)])
    draw_limb([(8, 16, 1.3), (3, 18, 0.8)])

    # Center-top crooked lightning-struck crown fork
    draw_limb([(24, 26, 3.0), (22, 17, 2.3), (19, 10, 1.6), (17, 4, 1.0), (15, 2, 0.7)])
    draw_limb([(22, 15, 1.8), (26, 9, 1.3), (29, 4, 0.9)])

    # Upper-right & lower-right reaching twisted limbs + skeletal twigs
    draw_limb([(25, 26, 3.1), (32, 21, 2.4), (38, 16, 1.7), (43, 12, 1.1), (45, 9, 0.8)])
    draw_limb([(34, 20, 1.6), (37, 11, 1.1), (39, 7, 0.8)])
    draw_limb([(25, 33, 2.5), (33, 31, 1.9), (40, 33, 1.3), (45, 31, 0.8)])
    draw_limb([(37, 32, 1.2), (41, 37, 0.8)])

    # --- 3) Organic Multi-Lobed Creeping Violet Poison-Moss Clusters & Hanging Beard Strands ---
    # Built from ragged overlapping micro-tufts + jagged hanging drapes (NEVER a smooth oval!)
    def draw_moss_cluster(tufts: list[tuple[int, int, int]], drapes: list[tuple[int, int, int]]) -> None:
        # First pass: dark indigo-plum outline & deep base pockets
        for tx, ty, tr in tufts:
            for yy in range(ty - tr - 1, ty + tr + 2):
                for xx in range(tx - tr - 1, tx + tr + 2):
                    # Irregular organic jaggedness via deterministic hash jitter
                    jit = ((xx * 7 + yy * 13) % 5) * 0.14
                    d = math.hypot(xx - tx, yy - ty)
                    if d <= tr + 0.6 - jit:
                        c.px(xx, yy, nvy[0] if (xx + yy) % 2 == 0 else mpl[0])

        # Hanging ragged moss beard tendrils (uneven icicle-like creeping strands!)
        for dx_x, dy_top, length in drapes:
            for k in range(length):
                yy = dy_top + k
                sway = 1 if (k >= 4 and (dx_x + k) % 4 == 0) else 0
                xx = dx_x + sway
                if k == length - 1:
                    c.px(xx, yy, nvy[1])
                elif k >= length - 2:
                    c.px(xx, yy, pnk[2] if dx_x % 2 == 0 else nvy[3])
                    c.px(xx + 1, yy, nvy[0])
                else:
                    c.px(xx - 1, yy, nvy[0])
                    c.px(xx, yy, pnk[3] if k < 2 else nvy[3])
                    c.px(xx + 1, yy, mpl[1] if k % 2 == 0 else nvy[1])

        # Second pass: sculpted multi-lobed top-left violet-magenta tuft highlights & leaf-scale texture
        for idx_t, (tx, ty, tr) in enumerate(tufts):
            for yy in range(ty - tr, ty + tr + 1):
                for xx in range(tx - tr, tx + tr + 1):
                    jit = ((xx * 11 + yy * 5) % 4) * 0.15
                    d = math.hypot(xx - tx, yy - ty)
                    if d <= tr - 0.25 - jit:
                        light = -(xx - tx) * 0.55 - (yy - ty) * 0.65
                        if light > tr * 0.35:
                            col = pnk[4] if (xx + yy) % 2 == 0 else nvy[5]
                        elif light > -tr * 0.05:
                            col = pnk[3] if idx_t % 2 == 0 else nvy[4]
                        elif light > -tr * 0.42:
                            col = mpl[2] if (xx + yy) % 3 == 0 else nvy[2]
                        else:
                            col = mpl[1] if yy > ty else nvy[1]
                        c.px(xx, yy, col)

    # Cluster A: Upper-left bough creeping moss saddle (leaving bare twigs at (2,8) and (9,6) exposed!)
    draw_moss_cluster(
        tufts=[(8, 14, 3), (12, 13, 4), (15, 16, 3), (11, 17, 3), (6, 16, 2)],
        drapes=[(7, 17, 6), (10, 19, 8), (13, 19, 5), (16, 18, 6)],
    )

    # Cluster B: Upper-center crooked fork moss crown (irregular 5-lobed saddle, tips (15,2) & (29,4) bare!)
    draw_moss_cluster(
        tufts=[(19, 9, 3), (23, 10, 4), (26, 12, 3), (21, 13, 3), (17, 12, 2)],
        drapes=[(18, 14, 6), (21, 16, 7), (25, 15, 5)],
    )

    # Cluster C: Upper-right reaching bough moss cluster (tips (45,9) & (39,7) poking through bare!)
    draw_moss_cluster(
        tufts=[(33, 16, 3), (37, 14, 4), (41, 15, 3), (35, 19, 3), (30, 19, 2)],
        drapes=[(31, 21, 5), (35, 22, 8), (38, 18, 6), (41, 17, 5)],
    )

    # Cluster D: Lower-right branch tuft & mid-trunk creeping moss wrap
    draw_moss_cluster(
        tufts=[(32, 29, 3), (36, 30, 3), (39, 32, 2)],
        drapes=[(32, 32, 6), (36, 33, 7), (39, 34, 4)],
    )
    draw_moss_cluster(
        tufts=[(14, 32, 3), (18, 33, 3), (22, 27, 3), (25, 36, 2)],
        drapes=[(13, 35, 6), (16, 36, 5), (25, 38, 5)],
    )

    # Creeping violet moss patches & glowing emerald poison-spores on roots & moss cushions
    root_moss = [(14, 53), (15, 53), (13, 54), (27, 51), (28, 52), (33, 53), (34, 54)]
    for rmx, rmy in root_moss:
        c.px(rmx, rmy, pnk[3] if (rmx + rmy) % 2 == 0 else nvy[3])
        c.px(rmx, rmy + 1, mpl[1])

    glow_spores = [
        (11, 12, grn[5]), (22, 9, mid[7]), (36, 13, grn[5]),
        (15, 32, grn[5]), (35, 29, mid[7]), (14, 52, grn[4]), (33, 52, grn[5]),
    ]
    for gx, gy, gcol in glow_spores:
        c.px(gx, gy, gcol)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-psn-tabl — 48x32px (3x2, Class A)
# 독약 추출 유리 증류기·뱀병 작업대 — Dark wooden poison-maker bench crowded
# with coils, green vials, and specimen jars.
# ---------------------------------------------------------------------------
def make_psn_tabl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    pnk = R["pink"]
    mpl = R["maple"]
    red = R["red"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    kur = R["kuro"]

    # Ground contact shadow under bench legs (y=28..30)
    c.rect(3, 28, 44, 30, kur[0])
    c.hline(5, 42, 30, kur[1])

    # --- Lower Stretcher Shelf & Stored Venom Jars Underneath (y=21..29) ---
    # Back legs hints
    c.rect(5, 20, 7, 27, dwd[0])
    c.rect(40, 20, 42, 27, dwd[0])
    # Lower wooden shelf plank (x=6..41, y=24..27)
    c.rect(6, 24, 41, 27, dwd[0])
    c.hline(7, 40, 25, wod[3])
    c.hline(7, 40, 26, dwd[3])

    # Small stoneware poison crocks & dried purple herb bundle on lower shelf (y=20..25)
    # Crock 1 (x=11..15)
    c.rect(11, 21, 15, 25, kur[0])
    c.rect(12, 22, 14, 24, kur[2])
    c.px(12, 22, kur[4])
    c.hline(12, 14, 21, red[2])  # red cloth stopper
    # Crock 2 (x=17..21)
    c.rect(17, 21, 21, 25, kur[0])
    c.rect(18, 22, 20, 24, asp_c := R["asphalt"][2])
    c.px(18, 22, R["asphalt"][4])
    c.hline(18, 20, 21, org[4])  # yellow talisman cap
    # Dried purple poison-herb bundle on right of shelf (x=28..36, y=22..25)
    c.rect(28, 23, 36, 25, mpl[0])
    c.hline(29, 35, 23, pnk[3])
    c.hline(30, 34, 24, mpl[2])
    c.px(32, 23, cha[6])  # hemp tie

    # --- Heavy 3/4 Dark Hardwood Poison-Maker Bench (x=2..45, y=13..29) ---
    # Front stout bench legs (left x=3..6, right x=41..44, y=20..29)
    for lx in (3, 41):
        c.rect(lx, 20, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 21, 28, wod[3])
        c.vline(lx + 2, 21, 28, dwd[3])

    # Tabletop 3/4 slab (top plane y=13..18, front apron face y=19..21)
    c.rect(2, 13, 45, 21, dwd[0])
    c.px(2, 13, None)
    c.px(45, 13, None)
    # Visible 3/4 top plank surface (y=14..18)
    c.rect(3, 14, 44, 18, wod[3])
    c.hline(4, 43, 14, wod[5])  # top-left lit plank bevel
    c.vline(3, 14, 18, wod[4])
    c.hline(3, 44, 16, dwd[3])  # plank join seam
    c.hline(3, 44, 17, wod[3])
    # Front vertical apron thickness (y=19..20)
    c.hline(3, 44, 19, dwd[4])
    c.hline(3, 44, 20, dwd[2])
    # Glowing spilled green venom stain on front-center tabletop & dripping over edge!
    c.hline(25, 29, 17, fol[3])
    c.hline(26, 28, 18, grn[4])
    c.px(27, 18, grn[5])
    c.px(27, 19, grn[5])
    c.px(27, 20, fol[4])

    # --- Apparatus 1 (Left, x=5..14, y=3..16): Coiled Viper Specimen Jar ---
    # Cast shadow on tabletop
    c.hline(6, 15, 16, dwd[1])
    # Cylindrical glass jar body (x=5..13, y=5..15)
    c.rect(5, 5, 13, 15, gls[1])
    c.rect(6, 6, 12, 14, tel[2])  # eerie green-teal preservative fluid
    c.vline(6, 6, 14, tel[4])
    c.vline(7, 6, 14, tel[3])
    # Coiled venomous spotted pit-viper suspended inside jar (y=8..14)
    c.hline(7, 11, 13, cha[4])
    c.hline(8, 11, 12, cha[6])
    c.hline(7, 10, 10, cha[5])
    c.px(9, 10, mpl[2])  # crimson viper pattern spot
    c.px(10, 12, mpl[2])
    # Viper head reared at (8..9, 8..9) with tiny glowing green eye
    c.rect(8, 8, 10, 9, cha[6])
    c.px(10, 8, mid[7])  # viper eye
    c.px(11, 9, red[3])  # forked red tongue!
    # Glass specular highlight strip on left of jar
    c.vline(6, 6, 13, cwh[5])
    c.px(12, 7, tel[4])
    # Wax-sealed bronze jar lid (x=6..12, y=3..5)
    c.rect(6, 3, 12, 5, dwd[0])
    c.hline(7, 11, 3, red[4])
    c.hline(7, 11, 4, red[2])

    # --- Apparatus 2 (Center, x=16..33, y=2..17): Alembic Boiling Flask + Spiral Condenser Coil ---
    # Bronze tripod burner stand (x=16..23, y=11..16)
    c.vline(17, 12, 16, dwd[0])
    c.vline(22, 12, 16, dwd[0])
    c.hline(16, 23, 12, cha[5])
    # Tiny eerie blue-green alchemical spirit flame under flask (x=19..20, y=13..15)
    c.rect(18, 15, 21, 16, cha[4])
    c.px(19, 14, tel[5])
    c.px(20, 14, grn[5])
    c.px(19, 13, mid[7])

    # Round glass boiling retort flask (cx=19.5, cy=8.5, rx=4.0, ry=3.8)
    c.ellipse(19.5, 8.5, 4.2, 3.8, gls[1])
    c.ellipse(19.5, 8.5, 3.2, 2.8, gls[4])
    # Bubbling glowing green venom inside lower half of boiling flask (y=8..11)
    for fx in range(17, 23):
        c.px(fx, 10, fol[4])
        c.px(fx, 9, grn[5] if fx < 21 else grn[4])
    c.px(18, 9, mid[7])
    c.px(20, 8, grn[5])  # rising bubble
    c.px(17, 7, cwh[5])  # glass specular gleam
    c.px(18, 6, cwh[5])
    # Flask neck & cork adapter at top (x=18..21, y=3..5)
    c.rect(18, 3, 21, 5, gls[2])
    c.hline(19, 20, 3, cha[6])
    c.hline(19, 20, 4, gls[5])

    # Arching glass vapor bridge + vertical spiral distillation coil supported by dark stand (x=21..30, y=2..16)
    # Wooden coil support post at x=27
    c.vline(27, 5, 16, dwd[1])
    c.hline(25, 29, 16, dwd[0])
    # Glass vapor tube arching from (21,3) -> (26,3) -> spiraling down y=4..12 -> spout at (30,13)
    c.hline(21, 26, 2, gls[1])
    c.hline(21, 26, 3, cwh[5])
    c.px(25, 3, grn[5])  # green vapor condensing in bridge!
    # 3 crisp glass spiral loops (x=25..29, y=4..12)
    for sy_loop in (5, 8, 11):
        c.rect(24, sy_loop - 1, 29, sy_loop + 1, gls[1])
        c.hline(25, 28, sy_loop - 1, cwh[5])
        c.hline(25, 28, sy_loop, grn[5] if sy_loop >= 8 else gls[5])
        c.px(25, sy_loop, mid[7])
    # Drip tip leading into receiving phial at x=30..33, y=10..16
    c.px(29, 12, gls[5])
    c.px(30, 13, mid[7])  # falling glowing venom droplet!
    # Receiving flask (x=29..33, y=12..16)
    c.rect(29, 13, 33, 16, gls[1])
    c.rect(30, 14, 32, 15, grn[5])
    c.px(30, 14, mid[7])

    # --- Apparatus 3 (Right, x=35..44, y=6..17): Vial Rack & Poison Mortar ---
    # Timber test-tube rack (x=35..43, y=8..15)
    c.rect(35, 9, 43, 15, dwd[0])
    c.hline(36, 42, 10, flw[4])
    c.hline(36, 42, 14, flw[3])
    c.rect(36, 11, 42, 13, wod[1])
    # 3 Corked glowing poison phials standing in rack (x=36, 39, 41)
    vials = [
        (36, grn[5], fol[4]),   # emerald venom
        (39, pnk[4], mpl[3]),   # magenta-violet mandrake toxin
        (41, mid[7], grn[4]),   # pale acid gu-extract
    ]
    for vx, v_hi, v_lo in vials:
        c.px(vx, 6, cha[6])      # cork stopper
        c.px(vx, 7, cwh[5])      # glass neck
        c.vline(vx, 8, 12, v_hi)
        c.px(vx, 13, v_lo)

    # Small dark stone mortar & pestle front-right on table (x=38..43, y=13..17)
    c.line(42, 11, 40, 14, stn[5])  # stone pestle sticking out
    c.rect(38, 14, 43, 17, stn[0])
    c.hline(39, 42, 14, pnk[3])     # crushed purple herb paste inside bowl
    c.hline(39, 42, 15, stn[4])
    c.hline(39, 42, 16, stn[2])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-psn-cage — 32x32px (2x2, Class A)
# 독사·전갈 가둔 대나무 밀폐 우리 — Tightly woven bamboo reptile basket with
# red warning strip and glowing green eyes.
# ---------------------------------------------------------------------------
def make_psn_cage() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    dwd = R["darkwood"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow beneath woven bamboo basket (y=26..29)
    c.ellipse(15.5, 27.5, 12.5, 3.0, kur[0])
    c.hline(6, 25, 29, kur[1])

    # --- Cylindrical/Octagonal Woven Bamboo Reptile Trap Body (x=4..27, y=9..27) ---
    # Fill interior abyss first so narrow slits between tightly woven bamboo bars show menacing dark depth!
    c.rect(5, 10, 26, 26, ink[0])
    c.ellipse(15.5, 26.0, 10.5, 2.5, dwd[0])

    # Horizontal tightly-lashed split-bamboo hoops (y=12, 16, 20, 24, 26) + bottom rim
    for hy in (13, 16, 19, 22, 25):
        for x in range(5, 27):
            # Curved 3/4 cylindrical sag (+1px in center)
            yy = hy + (1 if 10 <= x <= 21 else 0)
            nx = (x - 15.5) / 11.0
            if x in (5, 26):
                col = dwd[0]
            elif nx < -0.35:
                col = mid[6] if hy % 2 == 1 else cha[6]
            elif nx < 0.15:
                col = mid[5] if hy % 2 == 1 else cha[5]
            elif nx < 0.55:
                col = mos[2] if hy % 2 == 1 else cha[3]
            else:
                col = mid[1]
            c.px(x, yy, col)

    # Vertical sturdy bamboo cage ribs weaving through hoops (x=5, 8, 11, 14, 17, 20, 23, 26)
    ribs = [5, 8, 11, 14, 17, 20, 23, 26]
    for rx in ribs:
        is_edge = rx in (5, 26)
        y_bot = 25 if is_edge else (26 if rx in (8, 23) else 27)
        for y in range(11, y_bot + 1):
            if is_edge:
                c.px(rx, y, dwd[0])
            else:
                nx = (rx - 15.5) / 11.0
                node = (y % 5 == 0)
                if node:
                    col = cha[3] if nx > 0 else cha[5]
                elif nx < -0.25:
                    col = cha[7] if y % 2 == 0 else mid[6]
                elif nx < 0.25:
                    col = mid[5]
                else:
                    col = mos[2]
                c.px(rx, y, col)
                # Dark rattan lashing knot at hoop intersections
                if y in (14, 20, 26):
                    c.px(rx, y, dwd[2])

    # Bottom woven bamboo foot ring (y=26..28)
    c.hline(7, 24, 27, dwd[0])
    c.hline(8, 23, 26, cha[4])
    c.hline(10, 21, 28, dwd[0])

    # --- Glowing Green Reptile & Scorpion Eyes Peering Through Dark Slits ---
    # Pair 1 (left-center slit x=9..10 & 12..13, y=18): coiled pit viper's glowing green eyes!
    c.px(9, 18, mid[7])
    c.px(10, 18, grn[5])
    c.px(12, 18, grn[5])
    c.px(13, 18, fol[4])
    # Pair 2 (lower-right slit x=18..19 & 21..22, y=22): giant scorpion eyes + crimson pincer glint!
    c.px(18, 22, grn[5])
    c.px(19, 22, mid[7])
    c.px(21, 22, grn[5])
    c.px(15, 22, red[3])  # scorpion claw / coral-viper scale flash inside slit
    c.px(16, 22, red[2])

    # --- Tightly Sealed 3/4 Woven Bamboo Lid & Heavy Locking Toggle Bar (y=4..13) ---
    c.ellipse(15.5, 9.5, 11.5, 4.2, dwd[0])
    for y in range(6, 14):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            dy = (y - 9.5) / 3.4
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Radial / concentric woven split-bamboo lid texture with top-left light
                ring = int(math.sqrt(r2) * 5)
                light = -dx * 0.55 - dy * 0.65
                if ring == 4:
                    col = cha[5] if light > 0 else cha[3]
                elif (x + y) % 2 == 0:
                    col = cha[7] if light > 0.2 else (mid[5] if light > -0.2 else mos[2])
                else:
                    col = mid[6] if light > 0.1 else (cha[4] if light > -0.25 else mid[2])
                c.px(x, y, col)

    # Heavy darkwood locking cross-bar & knotted hemp cord sealing lid shut (x=7..24, y=7..9)
    c.rect(7, 7, 24, 9, dwd[0])
    c.hline(8, 23, 8, cha[5])
    # Cross-lashed dark hemp cord binding lid center (x=14..17, y=5..11)
    c.rect(14, 5, 17, 10, dwd[0])
    c.rect(15, 6, 16, 9, cha[4])
    c.px(15, 6, cha[6])

    # --- Red Cloth Warning Strip Tied Across Front-Right Rim & Lattice (x=18..25, y=9..23) ---
    # Knot on upper-right lid rim (x=20..23, y=9..11)
    c.rect(20, 9, 23, 11, red[0])
    c.rect(21, 9, 22, 10, red[4])
    # Hanging fluttering crimson warning banner strip (x=19..23, y=11..22)
    c.rect(19, 11, 23, 21, red[0])
    c.rect(20, 11, 22, 20, red[3])
    c.vline(20, 11, 19, red[4])
    # Forked swallowtail bottom hem of red warning rag
    c.px(20, 21, red[3])
    c.px(21, 21, None)
    c.px(21, 21, ink[0])
    c.px(22, 21, red[2])
    c.px(20, 22, red[1])
    c.px(22, 22, red[1])
    # Bold pale-gold/dark '毒' warning mark strokes on the red strip
    c.px(21, 13, org[5])
    c.hline(20, 22, 14, dwd[0])
    c.px(21, 16, org[5])
    c.px(21, 17, dwd[0])
    c.px(20, 18, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-psn-tot — 32x48px (2x3, Class A)
# 만독곡 경계 해골·부적 경고 토템 — Ominous bamboo warning pole draped with
# weathered skulls and fluttering red rags.
# ---------------------------------------------------------------------------
def make_psn_tot() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    ced = R["cedar"]
    crm = R["cream"]
    dwd = R["darkwood"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    stn = R["stone"]
    pnk = R["pink"]
    grn = R["green"]
    soi = R["soil"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow & cairn of dark boundary stones + poison moss (y=37..45)
    c.ellipse(15.5, 43.0, 12.5, 3.0, kur[0])
    c.ellipse(15.5, 42.0, 10.5, 2.5, soi[0])

    cairn_stones = [
        (11, 40, 4.2, 2.5, stn[3], stn[5]),
        (20, 40, 4.5, 2.6, stn[2], stn[4]),
        (15, 38, 4.0, 2.4, stn[3], stn[4]),
        (13, 42, 3.8, 2.0, stn[2], stn[4]),
        (19, 42, 3.6, 2.0, stn[1], stn[3]),
    ]
    for sx, sy, srx, sry, sc_mid, sc_hi in cairn_stones:
        c.ellipse(sx, sy, srx, sry, stn[0])
        c.ellipse(sx, sy, srx - 0.9, sry - 0.7, sc_mid)
        c.hline(int(sx - srx + 2), int(sx), int(sy - 1), sc_hi)
    # Creeping purple poison-moss & glowing green spore speck on boundary cairn
    c.px(10, 41, pnk[3])
    c.px(11, 41, mpl[2])
    c.px(21, 41, pnk[2])
    c.px(12, 42, grn[5])

    # --- Main Vertical Segmented Bamboo Warning Pole (x=14..17, y=8..41) ---
    for y in range(8, 41):
        c.px(13, y, dwd[0])
        c.px(18, y, dwd[0])
        if y % 7 == 0:
            # Raised bamboo culm node ring
            c.px(13, y, dwd[0])
            c.px(14, y, cha[6])
            c.px(15, y, cha[5])
            c.px(16, y, cha[3])
            c.px(17, y, mid[2])
        else:
            c.px(14, y, cha[6] if y < 22 else mid[6])
            c.px(15, y, mid[5])
            c.px(16, y, mid[4])
            c.px(17, y, mos[1])

    # --- Slanted Lashed Bamboo Crossbar (x=3..28, y=13..17) ---
    for x in range(3, 29):
        yc = 14 + ((x - 3) // 10)  # slight ominous tilt left-high (14) to right-low (16)
        c.px(x, yc - 1, dwd[0])
        c.px(x, yc + 2, dwd[0])
        if x in (3, 28):
            c.px(x, yc, cha[4])
            c.px(x, yc + 1, dwd[0])
        elif x % 6 == 0:
            c.px(x, yc, cha[6])
            c.px(x, yc + 1, cha[3])
        else:
            c.px(x, yc, mid[6])
            c.px(x, yc + 1, mid[3])

    # Diagonal dark rattan cross-lashing at pole junction (x=13..18, y=13..17)
    c.rect(13, 13, 18, 17, dwd[0])
    c.line(14, 13, 17, 16, cha[5])
    c.line(17, 13, 14, 16, cha[4])

    # --- Fluttering Tattered Red Warning Rags & Yellow Talisman ---
    # Left tattered crimson rag hanging below crossbar (x=8..12, y=16..32)
    for ry in range(16, 32):
        sway = -1 if ry >= 25 else 0
        lx0 = 9 + sway
        lx1 = 12 + sway if ry < 28 else 11 + sway
        if ry == 30 and lx0 == 8:
            c.px(8, 30, red[1])
            continue
        if ry == 31:
            c.px(8, 31, red[0])
            c.px(10, 31, red[1])
            continue
        c.px(lx0 - 1, ry, mpl[0])
        c.px(lx1 + 1, ry, mpl[0])
        for xx in range(lx0, lx1 + 1):
            c.px(xx, ry, red[4] if xx == lx0 and ry < 24 else (red[3] if xx == lx0 else red[2]))

    # Right tattered crimson rag hanging below crossbar (x=19..23, y=17..34)
    for ry in range(17, 34):
        sway = 1 if ry >= 26 else 0
        rx0 = 19 + sway
        rx1 = 22 + sway if ry < 30 else 21 + sway
        if ry >= 32:
            c.px(rx0, ry, red[1] if ry == 32 else mpl[0])
            c.px(rx1, ry, red[2] if ry == 32 else red[0])
            continue
        c.px(rx0 - 1, ry, mpl[0])
        c.px(rx1 + 1, ry, mpl[0])
        for xx in range(rx0, rx1 + 1):
            c.px(xx, ry, red[3] if xx == rx0 else (red[1] if xx == rx1 else red[2]))

    # Yellow paper talisman nailed to center bamboo pole (x=13..18, y=22..33)
    c.rect(13, 22, 18, 33, dwd[0])
    c.rect(14, 23, 17, 32, org[4])
    c.vline(14, 23, 30, org[5])
    c.px(15, 23, cha[7])
    # Cinnabar rune strokes on pole talisman
    for ty_r in (24, 26, 28, 30):
        c.px(15, ty_r, red[2])
        c.px(16, ty_r + 1, red[1])

    # --- Helper for Crisp Weathered Skulls ---
    def draw_skull(cx: int, cy: int, large: bool = False) -> None:
        if large:
            # Large weathered apex skull impaled on pole top (x=10..21, y=2..12)
            c.ellipse(cx, cy, 5.6, 4.6, dwd[0])
            c.ellipse(cx, cy - 0.3, 4.6, 3.6, ced[5])
            # Top-left bleached bone highlight on cranium
            c.hline(cx - 3, cx + 1, cy - 3, crm[6])
            c.hline(cx - 4, cx, cy - 2, ced[6])
            c.px(cx + 3, cy, ced[3])
            # Cheekbones & narrower jaw/teeth row (y = cy+3 .. cy+5)
            c.rect(cx - 3, cy + 2, cx + 3, cy + 5, dwd[0])
            c.rect(cx - 2, cy + 2, cx + 2, cy + 4, ced[4])
            # Individual tooth ridges
            c.px(cx - 2, cy + 4, crm[5])
            c.px(cx - 1, cy + 4, dwd[1])
            c.px(cx, cy + 4, crm[5])
            c.px(cx + 1, cy + 4, dwd[1])
            c.px(cx + 2, cy + 4, ced[4])
            # Deep dark eye sockets + eerie green poison wisp glint!
            c.rect(cx - 3, cy, cx - 2, cy + 1, ink[0])
            c.rect(cx + 2, cy, cx + 3, cy + 1, ink[0])
            c.px(cx - 2, cy + 1, grn[5])
            c.px(cx + 2, cy + 1, grn[4])
            # Dark nasal cavity triangle
            c.px(cx, cy + 2, ink[0])
            # Bamboo tip protruding slightly / crimson cord headband around forehead
            c.hline(cx - 4, cx + 4, cy - 1, red[2])
            c.px(cx - 3, cy - 1, red[4])
        else:
            # Smaller hanging weathered skull dangling on hemp cord (7x7)
            c.vline(cx, cy - 5, cy - 3, cha[4])  # suspension cord from crossbar
            c.rect(cx - 3, cy - 2, cx + 3, cy + 3, dwd[0])
            c.px(cx - 3, cy - 2, None)
            c.px(cx + 3, cy - 2, None)
            c.rect(cx - 2, cy - 2, cx + 2, cy + 1, ced[5])
            c.hline(cx - 2, cx, cy - 2, crm[6])
            # Jaw
            c.rect(cx - 2, cy + 2, cx + 2, cy + 4, dwd[0])
            c.hline(cx - 1, cx + 1, cy + 2, ced[4])
            c.px(cx - 1, cy + 3, crm[5])
            c.px(cx + 1, cy + 3, ced[4])
            # Dark eye sockets
            c.px(cx - 1, cy, ink[0])
            c.px(cx + 1, cy, ink[0])

    # Top main skull at pole apex (cx=15, cy=7)
    draw_skull(15, 7, large=True)
    # Hanging skulls at left (cx=6, cy=20) and right (cx=25, cy=22) crossbar tips
    draw_skull(6, 20, large=False)
    draw_skull(25, 22, large=False)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-psn-pool — 48x32px (3x2, Class C, decal)
# 보글거리는 에메랄드 독늪 웅덩이(바닥) — Walkable shallow glowing toxic green
# swamp puddle rimmed with dark mud.
# ---------------------------------------------------------------------------
def make_psn_pool() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soi = R["soil"]
    asp = R["asphalt"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    tel = R["teal"]
    ced = R["cedar"]
    crm = R["cream"]

    # Multi-lobed organic puddle field function (asymmetric main basin + 4 organic coves, flat 3/4 decal!)
    lobes = [
        (23.0, 16.5, 16.5, 9.8, 1.00),
        (11.0, 14.0, 8.5, 5.8, 0.85),
        (35.5, 17.5, 9.5, 6.2, 0.90),
        (17.5, 22.0, 9.0, 5.0, 0.80),
        (30.0, 10.5, 8.0, 4.8, 0.78),
    ]

    for y in range(2, 30):
        for x in range(2, 46):
            # Sum smooth metaball potential across organic lobes + subtle shoreline pixel grit
            field = 0.0
            for lx, ly, lrx, lry, wgt in lobes:
                dx = (x - lx) / lrx
                dy = (y - ly) / lry
                r2 = dx * dx + dy * dy
                if r2 < 2.2:
                    field += wgt * max(0.0, 1.0 - r2 * 0.62) ** 2

            jit = (((x * 17 + y * 31) % 7) - 3) * 0.015
            v = field + jit

            if v < 0.22:
                continue
            elif v < 0.30:
                # Outer ragged dark damp swamp mud & purplish peat edge (Class C flush ground rim)
                col = soi[0] if (x + y) % 2 == 0 else asp[1]
            elif v < 0.39:
                # Wet slick mud inner bank (3/4 recessed top bank darker than lit front bank)
                col = mos[0] if y < 15 else soi[1]
            elif v < 0.50:
                # Shallow dark toxic emerald margin
                col = fol[1] if y < 14 else fol[2]
            elif v < 0.68:
                # Rich emerald venom water
                col = fol[3] if (x + y) % 4 == 0 else grn[2]
            elif v < 0.92:
                # Glowing toxic jade-chartreuse middle
                col = grn[3] if (x * 3 + y) % 3 != 0 else fol[4]
            elif v < 1.18:
                # Bright fluorescent toxic green core
                col = grn[4] if (x + y) % 2 == 0 else lwn[5]
            else:
                # Hottest bioluminescent acid-emerald heart
                col = grn[5]
            c.px(x, y, col)

    # --- Bubbling Toxic Blisters & Concentric Ripples on Flat Puddle Surface ---
    # 1) Large intact gas bubble dome at (19, 15)
    c.ellipse(19.0, 15.0, 3.2, 2.2, fol[2])
    c.ellipse(19.0, 15.0, 2.3, 1.5, grn[5])
    c.px(18, 14, mid[7])
    c.px(19, 14, tel[5])

    # 2) Medium intact bubble at (32, 18)
    c.ellipse(32.0, 18.0, 2.4, 1.7, fol[2])
    c.ellipse(32.0, 18.0, 1.5, 1.0, grn[5])
    c.px(31, 17, mid[7])

    # 3) Popped concentric ripple ring at (26, 12)
    for rx_p in range(23, 30):
        c.px(rx_p, 11 if 24 <= rx_p <= 28 else 12, grn[5])
        c.px(rx_p, 14 if 24 <= rx_p <= 28 else 13, fol[5])
    c.px(23, 12, grn[4])
    c.px(29, 12, grn[4])
    c.px(26, 12, mid[7])  # popped droplet pip in center

    # 4) Small secondary bubbles
    for bx, by in ((12, 14), (16, 21), (37, 16), (24, 20)):
        c.px(bx, by, mid[7])
        c.px(bx + 1, by, grn[5])
        c.px(bx, by + 1, fol[3])

    # Partially dissolved bleached bone fragment resting flat in shallow mud at left edge (x=8..11, y=17..19)
    c.hline(8, 11, 18, ced[5])
    c.px(8, 17, crm[5])
    c.px(11, 19, fol[2])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-psn-vine — 48x32px (3x2, Class B)
# 가시 돋친 덩굴 얽힌 독가시 울타리 — Tangled barrier of dark thorny brambles
# dotted with tiny magenta poison berries.
# ---------------------------------------------------------------------------
def make_psn_vine() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    asp = R["asphalt"]
    fol = R["foliage"]
    mos = R["moss"]
    mid = R["midori"]
    ced = R["cedar"]
    red = R["red"]
    pnk = R["pink"]
    mpl = R["maple"]
    soi = R["soil"]
    kur = R["kuro"]

    # Ground contact shadow & knotted bramble root mounds along base (y=25..29)
    c.ellipse(24.0, 27.0, 20.5, 3.0, kur[0])
    for rcx in (9, 18, 29, 39):
        c.ellipse(rcx, 26.5, 5.0, 2.2, soi[0])

    # Helper to draw a thick writhing thorny bramble vine arch/coil
    def draw_bramble_coil(pts: list[tuple[float, float]], thick: float, front_layer: bool) -> None:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
            for s in range(steps + 1):
                u = s / steps
                cx = x0 + (x1 - x0) * u
                cy = y0 + (y1 - y0) * u
                ir = int(math.ceil(thick)) + 1
                for yy in range(int(cy) - ir, int(cy) + ir + 1):
                    for xx in range(int(cx) - ir, int(cx) + ir + 1):
                        d = math.hypot(xx - cx, yy - cy)
                        if d <= thick:
                            if d >= thick - 0.85:
                                col = dwd[0] if front_layer else asp[0]
                            else:
                                light = -(xx - cx) * 0.45 - (yy - cy) * 0.70
                                if front_layer:
                                    if light > 0.35:
                                        col = mos[3] if (xx + yy) % 2 == 0 else asp[4]
                                    elif light > -0.15:
                                        col = fol[2] if (xx + yy) % 3 != 0 else dwd[3]
                                    else:
                                        col = dwd[1]
                                else:
                                    col = asp[2] if light > 0 else fol[0]
                            c.px(xx, yy, col)

    # --- Layer 1: Back Interlocking Bramble Loops (leaving small dark hollows between coils!) ---
    draw_bramble_coil([(4, 25), (8, 12), (16, 7), (24, 15), (31, 7), (39, 12), (44, 25)], 2.1, False)
    draw_bramble_coil([(6, 26), (14, 18), (22, 8), (30, 19), (38, 9), (43, 24)], 1.9, False)

    # Dark jagged poison-ivy leaf clusters tucked into the bramble barrier
    leaf_clusters = [
        (8, 17), (13, 11), (19, 14), (24, 10), (28, 16), (34, 11), (40, 17),
        (11, 22), (22, 21), (33, 22), (38, 23),
    ]
    for lx, ly in leaf_clusters:
        c.ellipse(lx, ly, 2.8, 2.0, fol[0])
        c.px(lx - 1, ly - 1, fol[3])
        c.px(lx, ly - 1, fol[4])
        c.px(lx + 1, ly, fol[2])
        c.px(lx - 1, ly, mpl[2])  # dark purple-veined toxic leaf tint

    # --- Layer 2: Front Writhing Knotted Bramble Arches & Whipping Tendrils ---
    draw_bramble_coil([(3, 22), (10, 8), (19, 20), (27, 6), (36, 20), (43, 10), (45, 21)], 2.2, True)
    draw_bramble_coil([(5, 26), (13, 24), (20, 12), (28, 24), (36, 13), (42, 26)], 2.1, True)
    # Horizontal thorny binding runner across mid-front (y=18..22)
    draw_bramble_coil([(2, 18), (12, 21), (24, 17), (35, 21), (45, 17)], 1.8, True)

    # Whipping spiky vine tips jutting aggressively along top & sides
    whips = [
        (10, 8, 8, 4), (16, 7, 18, 3), (27, 6, 26, 3), (31, 7, 34, 4),
        (43, 10, 45, 6), (4, 17, 2, 14), (44, 17, 46, 14),
    ]
    for wx0, wy0, wx1, wy1 in whips:
        c.line(wx0, wy0, wx1, wy1, dwd[0])
        c.px((wx0 + wx1) // 2, (wy0 + wy1) // 2, mos[3])

    # --- Razor-Sharp Hooked Thorns Jutting from Vine Ridges ---
    thorns = [
        (7, 12, -1, -1), (11, 7, 0, -1), (14, 14, 1, -1), (18, 18, -1, -1),
        (21, 10, -1, -1), (25, 16, 1, -1), (28, 5, 1, -1), (32, 13, -1, -1),
        (36, 11, 0, -1), (40, 14, 1, -1), (9, 22, -1, 1), (16, 23, 1, -1),
        (23, 21, -1, 1), (30, 23, 1, 1), (38, 21, 1, -1), (42, 22, 1, 1),
    ]
    for tx, ty, dx_t, dy_t in thorns:
        c.px(tx, ty, mid[6])
        c.px(tx + dx_t, ty + dy_t, ced[6])

    # --- Glowing Magenta-Crimson Poison Berry Clusters ---
    berries = [
        (10, 14, True), (15, 9, False), (20, 17, True), (25, 11, True),
        (31, 17, True), (36, 9, False), (41, 16, True), (13, 22, False),
        (27, 21, False), (38, 23, False),
    ]
    for bx, by, cluster in berries:
        # Main berry
        c.rect(bx, by, bx + 1, by + 1, mpl[1])
        c.px(bx, by, pnk[5])
        c.px(bx + 1, by, red[3])
        c.px(bx, by + 1, red[4])
        if cluster:
            # Adjacent twin berry in cluster
            c.px(bx + 2, by + 1, pnk[4])
            c.px(bx + 2, by + 2, mpl[2])
            c.px(bx - 1, by + 1, red[3])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-psn-braz — 32x32px (2x2, Class A)
# 해독향 피우는 청동 구멍 뚫린 향구 — Pierced spherical bronze antidote-incense
# brazier releasing soothing pale-blue smoke.
# ---------------------------------------------------------------------------
def make_psn_braz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cha = R["cha"]
    org = R["orange"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    whi = R["white"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow beneath tripod legs (y=26..29)
    c.ellipse(15.5, 27.5, 10.5, 2.8, kur[0])
    c.hline(8, 23, 29, kur[1])

    # --- Ornate 3-Legged Bronze Tripod Stand & Lotus Base Dish (y=21..28) ---
    # Left curved beast-paw bronze leg (x=7..10, y=22..28)
    c.rect(7, 23, 10, 28, dwd[0])
    c.px(10, 27, None)
    c.vline(8, 23, 27, org[4])
    c.vline(9, 23, 26, cha[5])
    c.px(7, 27, cha[6])  # outward paw scroll

    # Right curved beast-paw bronze leg (x=21..24, y=22..28)
    c.rect(21, 23, 24, 28, dwd[0])
    c.px(21, 27, None)
    c.vline(22, 23, 26, cha[4])
    c.vline(23, 23, 27, mos[2])  # aged verdigris shadow
    c.px(24, 27, cha[5])

    # Front-center tripod leg (x=14..17, y=23..29)
    c.rect(14, 23, 17, 29, dwd[0])
    c.vline(15, 24, 28, org[4])
    c.vline(16, 24, 28, cha[4])

    # Bronze lotus cradle ring supporting the sphere (y=21..24)
    c.ellipse(15.5, 22.8, 7.8, 2.4, dwd[0])
    c.ellipse(15.5, 22.4, 6.8, 1.8, cha[4])
    for lx_p in (10, 13, 16, 19, 21):
        c.px(lx_p, 22, org[4] if lx_p < 17 else mos[3])

    # --- Pierced Spherical Bronze Antidote-Incense Orb (cx=15.5, cy=16.0, rx=8.6, ry=7.6) ---
    for y in range(8, 24):
        for x in range(6, 26):
            dx = (x - 15.5) / 8.6
            dy = (y - 16.0) / 7.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.04:
                if r2 >= 0.81:
                    col = dwd[0]
                else:
                    light = -dx * 0.58 - dy * 0.65
                    # Patinated antique bronze + subtle teal-green verdigris in recesses
                    verdigris = ((x * 5 + y * 3) % 11 == 0) and light < 0.25
                    if light > 0.52:
                        col = org[5]
                    elif light > 0.25:
                        col = org[4] if (x + y) % 2 == 0 else cha[6]
                    elif verdigris:
                        col = tel[3] if light > -0.15 else mos[2]
                    elif light > -0.08:
                        col = cha[5]
                    elif light > -0.38:
                        col = cha[3] if dy < 0.3 else mos[2]
                    else:
                        col = cha[1]
                c.px(x, y, col)

    # Raised Bronze Equatorial Gimbal Ring Band with Cloud/Rivet Relief (y=15..17)
    for x in range(7, 25):
        yc = 16 + (1 if 11 <= x <= 20 else 0)
        if x in (7, 24):
            c.px(x, yc, dwd[0])
        else:
            nx = (x - 15.5) / 8.5
            c.px(x, yc - 1, org[5] if nx < -0.1 else (cha[6] if nx < 0.35 else mos[3]))
            c.px(x, yc, cha[4] if nx < 0.2 else cha[2])
            if x in (9, 13, 18, 22):
                c.px(x, yc - 1, cha[7])  # decorative bronze stud
    # Side gimbal trunnion ears at x=6 and x=25, y=15..16
    c.rect(5, 15, 6, 17, dwd[0])
    c.px(6, 16, org[4])
    c.rect(25, 15, 26, 17, dwd[0])
    c.px(25, 16, cha[4])

    # --- Openwork Pierced Incense Vents on Upper & Lower Hemisphere ---
    # Upper pierced diamond/quatrefoil apertures venting herbal glow & blue smoke
    upper_holes = [
        (11, 12, True), (14, 11, True), (17, 11, True), (20, 12, False),
        (12, 14, False), (16, 13, True), (19, 14, False),
    ]
    for hx, hy, glowing in upper_holes:
        c.px(hx, hy, ink[0])
        if glowing:
            c.px(hx, hy + 1, tel[4] if hx >= 16 else org[4])  # soothing herbal coal/jade ember glow inside!
        else:
            c.px(hx + 1, hy, cha[1])

    # Lower air-intake perforations (y=19..20)
    for hx, hy in ((11, 19), (15, 20), (19, 19)):
        c.px(hx, hy, ink[0])
        c.px(hx, hy - 1, org[3])

    # Ornate Pierced Bronze Finial Knob at Crown of Sphere (x=13..18, y=6..9)
    c.rect(13, 7, 18, 9, dwd[0])
    c.hline(14, 17, 8, org[4])
    c.px(14, 8, org[5])
    c.rect(14, 6, 17, 7, dwd[0])
    c.px(15, 6, org[5])
    c.px(16, 6, tel[3])

    # --- Soothing Pale-Blue Antidote Incense Smoke Wisps (y=1..10) ---
    # Gentle calming double-ribbon of pale azure/celadon smoke curling smoothly upward
    smoke_pts = [
        # Main ribbon rising from crown & top-left vent
        (15, 6, cwh[5]), (14, 5, gls[6]), (13, 5, blu[5]),
        (14, 4, whi[6]), (15, 4, gls[6]), (16, 3, cwh[5]), (17, 3, blu[5]),
        (16, 2, gls[6]), (15, 2, blu[5]), (14, 1, gls[5]), (15, 1, cwh[4]),
        # Side gentle wisps emerging from pierced upper vents (11,11) and (19,10)
        (11, 10, gls[5]), (10, 9, blu[5]), (10, 8, gls[6]), (11, 7, cwh[4]),
        (19, 10, gls[4]), (20, 9, blu[5]), (20, 8, gls[5]), (19, 6, blu[4]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-psn-flw", 3, 3, "Class B", make_psn_flw),
    ("mu-w03-psn-mush", 3, 2, "Class B", make_psn_mush),
    ("mu-w03-psn-vat", 2, 3, "Class A", make_psn_vat),
    ("mu-w03-psn-tree", 3, 4, "Class B", make_psn_tree),
    ("mu-w03-psn-tabl", 3, 2, "Class A", make_psn_tabl),
    ("mu-w03-psn-cage", 2, 2, "Class A", make_psn_cage),
    ("mu-w03-psn-tot", 2, 3, "Class A", make_psn_tot),
    ("mu-w03-psn-pool", 3, 2, "Class C (decal)", make_psn_pool),
    ("mu-w03-psn-vine", 3, 2, "Class B", make_psn_vine),
    ("mu-w03-psn-braz", 2, 2, "Class A", make_psn_braz),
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
    cell_w, cell_h = 300, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b06 Poison Valley & Gu Garden (4x QA + 1x | murim-wuxia.json)",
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
        stage_y = y0 + 12 + (260 - sp4.height) // 2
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
