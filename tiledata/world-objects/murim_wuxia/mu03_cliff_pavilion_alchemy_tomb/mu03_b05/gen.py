#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu03_b05.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b05
Title: 소림·고찰 불당·석탑·목어·연등 (10)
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

    def get_rgb(self, x: int, y: int) -> tuple[int, int, int] | None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            return (int(self.buf[y, x, 0]), int(self.buf[y, x, 1]), int(self.buf[y, x, 2]))
        return None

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-tmp-pag — 48x64px (3x4, Class A)
# 5층 화강암 고찰 석탑(소형 조형) — Weathered five-tiered carved grey granite
# temple pagoda with graceful eaves.
# ---------------------------------------------------------------------------
def make_tmp_pag() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    stn = R["stone"]
    ibu = R["ibushi"]
    crm = R["cream"]
    kin = R["kinari"]
    mos = R["moss"]
    kur = R["kuro"]
    ink = R["ink"]
    org = R["orange"]
    cha = R["cha"]
    wht = R["white"]

    # Ground contact shadow beneath wide Sumeru base
    c.ellipse(23.5, 59.5, 19.8, 3.2, kur[0])
    c.ellipse(23.5, 59.0, 17.5, 2.2, kur[1])

    # --- Lower Foundation Slab (하대기단, x=6..41, y=52..59) ---
    c.rect(6, 52, 41, 59, stn[0])
    c.px(6, 52, None)
    c.px(41, 52, None)
    # 3/4 Top Ledge (y=53..55)
    for y in range(53, 56):
        for x in range(7, 41):
            col = stn[5] if x < 24 else stn[4]
            if y == 53 and x < 28:
                col = crm[5]
            elif y == 53:
                col = stn[5]
            elif x > 34:
                col = stn[3]
            c.px(x, y, col)
    # Ashlar mortar joints on top plane
    for jx in (14, 23, 33):
        c.vline(jx, 53, 55, stn[2])
    # Front Vertical Plinth Wall (y=56..58)
    for y in range(56, 59):
        for x in range(7, 41):
            c.px(x, y, stn[3] if x < 24 else stn[2])
    c.hline(7, 40, 56, stn[4])
    # Two carved Ansang (안상) recessed panels on lower base
    for px0, px1 in ((10, 21), (26, 37)):
        c.rect(px0, 57, px1, 58, ibu[1])
        c.hline(px0 + 1, px1 - 1, 57, stn[1])
        c.px(px0 + 2, 57, stn[4])
        c.px(px1 - 2, 57, stn[4])
    # Weathered green moss clinging to damp base corners
    for mx, my, mi in ((7, 57, 2), (8, 58, 3), (9, 58, 4), (7, 58, 1), (38, 58, 2), (39, 58, 3), (40, 57, 2)):
        c.px(mx, my, mos[mi])

    # --- Upper Pedestal Body & Lotus Cap (상대기단, x=10..37, y=44..53) ---
    c.rect(11, 46, 36, 53, stn[0])
    for y in range(47, 53):
        for x in range(12, 36):
            c.px(x, y, stn[4] if x < 24 else stn[3])
    # Corner pillars (우주) & center relief pillar (탱주)
    c.vline(12, 47, 52, stn[5])
    c.vline(13, 47, 52, stn[4])
    c.vline(23, 47, 52, stn[5])
    c.vline(24, 47, 52, stn[2])
    c.vline(34, 47, 52, stn[3])
    c.vline(35, 47, 52, stn[2])
    # Recessed carved guardian panels
    c.rect(15, 48, 21, 51, stn[2])
    c.rect(16, 49, 20, 50, stn[4])
    c.rect(26, 48, 32, 51, ibu[2])
    c.rect(27, 49, 31, 50, stn[3])
    c.px(12, 52, mos[3])
    c.px(35, 52, mos[2])

    # Overhanging Carved Lotus Pedestal Cap (갑석, x=10..37, y=44..46)
    c.rect(10, 44, 37, 46, stn[0])
    c.hline(11, 26, 44, crm[5])
    c.hline(27, 36, 44, stn[5])
    for x in range(11, 37):
        is_ridge = (x % 3 != 0)
        c.px(x, 45, (crm[4] if x < 24 else stn[4]) if is_ridge else stn[2])

    # Helper to draw one Pagoda Story Body + Graceful Upturned Eave Roof (옥개석)
    def draw_pagoda_tier(
        bx0: int, bx1: int, by0: int, by1: int,
        rx0: int, rx1: int, ry_top: int, ry_eave: int,
        corbel_y: int, has_shrine: bool = False, moss_side: int = 0
    ) -> None:
        # 1) Story Body (탑신)
        c.rect(bx0, by0, bx1, by1, stn[0])
        for y in range(by0, by1 + 1):
            for x in range(bx0 + 1, bx1):
                if x <= bx0 + 2:
                    col = crm[4] if x == bx0 + 1 else stn[5]
                elif x >= bx1 - 2:
                    col = stn[2] if x == bx1 - 1 else stn[3]
                else:
                    col = stn[4] if x < 24 else stn[3]
                c.px(x, y, col)
        # Under-eave cast shadow on top row of story body
        c.hline(bx0 + 1, bx1 - 1, by0, ibu[1])

        if has_shrine:
            # 1st-story arched shrine niche (감실) with tiny gilded Buddha inside
            c.rect(21, by0 + 1, 26, by1, stn[0])
            c.rect(22, by0 + 2, 25, by1, ink[0])
            c.px(23, by1 - 2, org[5])  # mini Buddha head
            c.px(24, by1 - 2, org[3])
            c.hline(22, 25, by1 - 1, org[4])  # mini Buddha shoulders/knees
            c.px(25, by1 - 1, cha[4])
            c.hline(22, 25, by1, cha[5])  # mini lotus seat
        elif (by1 - by0) >= 2:
            # Subtle carved stone door/panel seam on upper tiers
            c.vline(23, by0 + 1, by1, stn[2])
            c.vline(24, by0 + 1, by1, ibu[2])

        # 2) Stepped Under-Eave Corbels (옥개받침)
        cx0, cx1 = bx0 - 2, bx1 + 2
        c.hline(cx0, cx1, corbel_y, stn[0])
        c.hline(cx0 + 1, 23, corbel_y, stn[2])
        c.hline(24, cx1 - 1, corbel_y, ibu[1])

        # 3) 3/4 Sloped Granite Eave Roof (옥개석)
        steps = max(1, ry_eave - ry_top)
        top_x0 = bx0 - 1
        top_x1 = bx1 + 1
        for y in range(ry_top, ry_eave + 1):
            t = (y - ry_top) / steps
            lx = int(round(top_x0 + (rx0 - top_x0) * t))
            rx = int(round(top_x1 + (rx1 - top_x1) * t))
            c.px(lx, y, stn[0])
            c.px(rx, y, stn[0])
            for x in range(lx + 1, rx):
                if y == ry_eave:
                    # Crisp chiseled front eave fascia lip
                    col = crm[5] if x < 20 else (stn[5] if x < 28 else stn[3])
                else:
                    # 3/4 sloped upper stone roof surface
                    if x < 19:
                        col = crm[5] if y == ry_top + 1 else stn[6]
                    elif x < 24:
                        col = stn[5]
                    elif x < 30:
                        col = stn[4]
                    else:
                        col = stn[3]
                c.px(x, y, col)
            # Diagonal corner hip ridge accents
            if lx + 2 < 23:
                c.px(lx + 1, y, crm[6] if y < ry_eave else crm[5])
            if rx - 2 > 24:
                c.px(rx - 1, y, stn[2])
        c.hline(top_x0, top_x1, ry_top, stn[0])

        # 4) Graceful Upturned Eave Tips (전각 — flared upward 1px at left & right tips!)
        c.px(rx0 - 1, ry_eave - 1, stn[0])
        c.px(rx0 - 1, ry_eave, stn[0])
        c.px(rx0, ry_eave - 1, crm[6])
        c.px(rx1 + 1, ry_eave - 1, stn[0])
        c.px(rx1 + 1, ry_eave, stn[0])
        c.px(rx1, ry_eave - 1, stn[4])

        # Optional subtle moss accent on weathered stone slope
        if moss_side == 1:
            c.px(rx1 - 3, ry_eave - 1, mos[3])
            c.px(rx1 - 2, ry_eave - 1, mos[2])
        elif moss_side == -1:
            c.px(rx0 + 3, ry_eave - 1, mos[4])
            c.px(rx0 + 4, ry_eave - 1, mos[3])

    # Build all 5 tiers from 1st story (bottom) to 5th story (top)
    draw_pagoda_tier(15, 32, 39, 43, 9, 38, 34, 37, 38, has_shrine=True, moss_side=1)
    draw_pagoda_tier(16, 31, 30, 33, 11, 36, 26, 28, 29, moss_side=-1)
    draw_pagoda_tier(17, 30, 22, 25, 12, 35, 18, 20, 21, moss_side=1)
    draw_pagoda_tier(18, 29, 15, 17, 14, 33, 12, 13, 14, moss_side=0)
    draw_pagoda_tier(19, 28, 10, 11, 16, 31, 7, 8, 9, moss_side=-1)

    # --- Finial Spire (상륜부: 노반·복발·보륜·보주, y=1..6) ---
    # Dew basin (노반)
    c.rect(20, 5, 27, 6, stn[0])
    c.hline(21, 23, 5, crm[5])
    c.hline(24, 26, 5, stn[4])
    c.hline(21, 26, 6, stn[3])
    # Sacred bronze/stone rings (보륜)
    c.rect(21, 3, 26, 4, cha[0])
    c.px(22, 3, org[4])
    c.px(23, 3, cha[7])
    c.px(24, 3, cha[5])
    c.px(25, 3, cha[3])
    c.px(22, 4, cha[5])
    c.px(23, 4, org[4])
    c.px(24, 4, cha[4])
    c.px(25, 4, cha[2])
    # Sacred lotus jewel finial (보주)
    c.rect(22, 1, 25, 2, cha[0])
    c.px(22, 1, None)
    c.px(25, 1, None)
    c.px(23, 1, wht[6])
    c.px(24, 1, org[4])
    c.px(23, 2, org[5])
    c.px(24, 2, org[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-tmp-bud — 48x64px (3x4, Class A)
# 연화좌 위 금빛 불상·광배 좌대 — Serene gilded temple statue seated on a carved
# lotus pedestal with ornate halo.
# ---------------------------------------------------------------------------
def make_tmp_bud() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]
    pnk = R["pink"]
    dwd = R["darkwood"]
    stn = R["stone"]
    kaw = R["kawara"]
    gls = R["glass"]
    kur = R["kuro"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 59.5, 19.2, 3.2, kur[0])
    c.ellipse(23.5, 59.0, 17.0, 2.2, kur[1])

    # --- Octagonal Sumeru Altar Pedestal (수미단, y=49..59) ---
    # Lower stepped base (x=7..40, y=54..59)
    c.rect(7, 54, 40, 59, dwd[0])
    c.px(7, 54, None)
    c.px(40, 54, None)
    # 3/4 gilded & dark-lacquer top step rim (y=54..55)
    c.hline(8, 25, 54, cha[7])
    c.hline(26, 39, 54, cha[5])
    c.hline(8, 25, 55, org[4])
    c.hline(26, 39, 55, cha[4])
    # Front 3 octagonal facets (left x=8..14, center x=15..32, right x=33..39)
    for y in range(56, 59):
        for x in range(8, 15):
            c.px(x, y, red[2])
        for x in range(15, 33):
            c.px(x, y, red[1])
        for x in range(33, 40):
            c.px(x, y, dwd[2])
    # Golden vertical facet dividers & inlaid altar panels
    for vx in (15, 32):
        c.vline(vx, 55, 58, org[3] if vx == 15 else cha[4])
    c.rect(18, 56, 29, 57, brk[3])
    c.hline(19, 28, 57, org[4])

    # Recessed Sumeru waist (중대석, x=12..35, y=49..53)
    c.rect(12, 49, 35, 53, dwd[0])
    for y in range(50, 53):
        for x in range(13, 35):
            c.px(x, y, dwd[2] if x < 24 else dwd[1])
    for gx in (15, 20, 27, 32):
        c.vline(gx, 50, 52, org[3] if gx < 24 else cha[4])
    c.rect(22, 50, 25, 52, red[2])
    c.px(23, 51, org[5])

    # --- Ornate Flaming Mandorla Halo (거신광배, y=2..40, x=7..40) ---
    # Drawn behind the Lotus Throne & Seated Buddha for true 3/4 depth!
    for y in range(2, 41):
        if y < 6:
            hw = 1 + (y - 2) * 1.2
        elif y < 22:
            t = (y - 6) / 16.0
            hw = 5.5 + math.sin(t * math.pi * 0.65) * 11.5
        else:
            t = (y - 22) / 18.0
            hw = 15.8 - t * 4.5
        # Sculpted licking flame tongues along outer border
        flame_jag = 1.3 if ((y % 4 in (1, 2)) and 6 <= y <= 34) else 0.0
        lx = int(round(23.5 - hw - flame_jag))
        rx = int(round(23.5 + hw + flame_jag))
        for x in range(lx, rx + 1):
            dist_edge = min(x - lx, rx - x)
            if dist_edge == 0:
                col = cha[0]
            elif dist_edge == 1:
                col = org[5] if x < 24 else org[3]
            elif dist_edge == 2:
                col = brk[4] if (y + x) % 3 == 0 else (org[4] if x < 24 else org[2])
            elif dist_edge == 3:
                col = red[1]
            else:
                # Inner pierced bronze-gold field with subtle scroll pattern
                col = cha[3] if ((x + y) % 4 == 0) else cha[2]
                if x < 22 and ((x * 3 + y) % 5 == 0):
                    col = cha[5]
            c.px(x, y, col)

    # Head Nimbus (두광) centered behind Buddha's head at (23.5, 15.5)
    for y in range(6, 26):
        for x in range(13, 35):
            dist = math.hypot(x - 23.5, y - 15.5)
            if 7.6 <= dist <= 9.0:
                c.px(x, y, org[5] if x < 24 else org[3])
            elif 6.8 <= dist < 7.6:
                c.px(x, y, cha[1])
            elif dist < 6.8:
                ang = math.atan2(y - 15.5, x - 23.5)
                ray = int(round((ang + math.pi) / (math.pi / 6))) % 2 == 0
                c.px(x, y, cha[6] if ray else cha[3])

    # --- Carved Blooming Lotus Throne (연화좌, x=8..39, y=38..49) ---
    # Lower inverted lotus petals (복련, y=46..49)
    petal_xs_low = [11, 15, 19, 24, 28, 32, 36]
    for idx_p, px_c in enumerate(petal_xs_low):
        c.ellipse(px_c, 47.5, 2.6, 2.0, cha[0])
        c.ellipse(px_c, 47.3, 1.8, 1.3, org[4] if idx_p < 4 else org[2])
        c.px(px_c - 1, 47, cha[7] if idx_p < 4 else cha[5])

    # Flat 3/4 Golden Lotus Seed-Pod Seat Top (연방, cx=23.5, cy=40.5)
    c.ellipse(23.5, 40.8, 14.5, 3.8, cha[0])
    c.ellipse(23.5, 40.6, 13.5, 3.0, cha[6])
    c.hline(12, 26, 39, cha[7])

    # Upper upward-cupping blooming lotus petals (앙련, 2 overlapping rows)
    back_petals = [10, 15, 32, 37]
    for px_c in back_petals:
        c.ellipse(px_c, 42.0, 2.8, 3.0, cha[0])
        c.ellipse(px_c, 42.0, 2.0, 2.2, org[4] if px_c < 24 else org[2])
        c.px(px_c, 40, pnk[4] if px_c < 24 else pnk[3])

    front_petals = [12, 17, 23.5, 30, 35]
    for px_c in front_petals:
        icx = int(round(px_c))
        c.ellipse(px_c, 43.5, 3.4, 3.0, cha[0])
        c.ellipse(px_c, 43.5, 2.5, 2.2, org[4] if px_c <= 24 else org[3])
        c.px(icx - 1, 42, org[5] if px_c <= 24 else org[4])
        c.px(icx, 41, pnk[4] if px_c <= 24 else pnk[3])  # delicate rose-gold lotus tip
        c.px(icx + 1, 44, org[2])

    # --- Serene Seated Gilded Buddha Statue (금불상, y=8..42) ---
    # 1) Crossed Lotus Legs (결가부좌, x=12..35, y=34..42)
    c.ellipse(17.5, 38.0, 5.8, 3.4, cha[0])
    c.ellipse(29.5, 38.0, 5.8, 3.4, cha[0])
    c.rect(17, 35, 30, 41, cha[0])
    # Left knee (viewer's left, sunlit top-left)
    c.ellipse(17.5, 38.0, 4.8, 2.5, org[4])
    c.hline(14, 19, 36, org[5])
    c.hline(14, 20, 37, cha[7])
    c.hline(15, 21, 39, org[3])
    # Right knee (viewer's right, warm bronze shade)
    c.ellipse(29.5, 38.0, 4.8, 2.5, org[2])
    c.hline(27, 32, 36, org[3])
    c.hline(28, 33, 39, org[1])
    # Center draped robe apron & crossed ankles
    for y in range(35, 41):
        for x in range(20, 28):
            col = org[4] if x < 24 else org[3]
            if x in (21, 25):
                col = org[2]  # robe fold groove
            c.px(x, y, col)
    c.hline(21, 26, 41, cha[0])

    # 2) Torso & Draped Monastic Kasaya Robe (가사, x=14..33, y=21..35)
    for y in range(21, 36):
        t = (y - 21) / 14.0
        hw = int(round(7.5 + math.sin(t * math.pi * 0.7) * 2.0))
        lx = 23 - hw
        rx = 24 + hw
        c.px(lx, y, cha[0])
        c.px(rx, y, cha[0])
        for x in range(lx + 1, rx):
            # Base cylindrical gilded shading
            if x < 18:
                col = org[5]
            elif x < 22:
                col = cha[7] if y < 27 else org[4]
            elif x < 26:
                col = org[4] if y < 26 else org[3]
            elif x < 30:
                col = org[3]
            else:
                col = org[2]
            # Diagonal draped kasaya robe folds sweeping left-shoulder to right-hip
            if (x + y * 2) % 6 == 0 and x > 17:
                col = org[2] if x < 27 else org[1]
            elif (x + y * 2) % 6 == 1 and x < 26:
                col = org[5]
            c.px(x, y, col)
    # Specular gold glint on top-left shoulder
    c.px(16, 22, wht[6])
    c.px(17, 22, wht[6])
    c.px(16, 23, org[5])
    # Inner chest opening above kasaya sash
    c.rect(22, 22, 25, 25, org[4])
    c.px(22, 22, cha[7])

    # 3) Mudra Hands:
    # Viewer-left (Buddha's right hand) raised in Abhaya blessing mudra (시무외인)
    c.rect(16, 25, 20, 30, cha[0])
    c.rect(17, 26, 19, 29, org[5])
    c.px(17, 26, wht[6])
    c.px(19, 29, org[3])
    # Viewer-right / lap hand cradling a deep lapis-azure medicine/alms bowl (약합/발우)
    c.rect(22, 31, 27, 34, cha[0])
    c.hline(23, 26, 31, gls[5])
    c.hline(23, 26, 32, gls[3])
    c.px(23, 32, gls[6])  # jewel bowl highlight
    c.hline(22, 27, 34, org[4])  # upturned golden palm supporting bowl

    # 4) Gilded Neck, Serene Face, Elongated Ears & Indigo-Slate Spiral Hair (나발·육계)
    c.rect(21, 19, 26, 21, org[3])
    c.px(21, 20, org[4])
    c.px(22, 20, org[4])
    # Rounded serene golden head (x=19..28, y=11..19)
    c.rect(19, 12, 28, 19, cha[0])
    c.px(19, 19, None)
    c.px(28, 19, None)
    for y in range(13, 19):
        for x in range(20, 28):
            col = org[5] if (x < 23 and y < 16) else (cha[7] if x < 24 else (org[4] if x < 26 else org[3]))
            c.px(x, y, col)
    c.hline(21, 26, 19, org[3])
    # Auspicious elongated earlobes (귀)
    for ey in range(14, 19):
        c.px(18, ey, cha[0])
        c.px(19, ey, org[4] if ey < 17 else org[5])
        c.px(28, ey, org[3] if ey < 17 else org[2])
        c.px(29, ey, cha[0])
    # Peaceful closed meditation eyes, urna forehead jewel (백호), gentle smile
    c.px(23, 14, wht[6])
    c.px(21, 16, cha[1])
    c.px(22, 16, cha[1])
    c.px(25, 16, cha[1])
    c.px(26, 16, cha[1])
    c.px(23, 18, cha[2])
    c.px(24, 18, cha[2])

    # Traditional indigo-slate spiral Buddha hair curls (나발, y=10..12) + Ushnisha topknot (육계, y=8..9)
    c.rect(19, 10, 28, 12, kaw[0])
    for y in range(10, 13):
        for x in range(20, 28):
            c.px(x, y, kaw[3] if ((x + y) % 2 == 0 and x < 25) else kaw[1])
    c.hline(20, 27, 12, kaw[0])
    c.px(20, 12, kaw[2])
    c.px(27, 12, kaw[2])
    # Ushnisha topknot (육계) & golden crown gem (계주)
    c.rect(21, 8, 26, 9, kaw[0])
    c.px(22, 8, kaw[3])
    c.px(23, 8, kaw[2])
    c.px(24, 8, kaw[2])
    c.px(25, 8, kaw[1])
    c.px(23, 9, org[5])  # sacred 계주 jewel
    c.px(24, 9, aka[7])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-tmp-drum — 48x48px (3x3, Class A)
# 법고·대형 목어·운판 법구 세트 — Carved wooden fish percussion instrument beside
# a crimson temple Dharma drum.
# ---------------------------------------------------------------------------
def make_tmp_drum() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    crm = R["cream"]
    blu = R["blue"]
    mid = R["midori"]
    stn = R["stone"]
    kur = R["kuro"]
    ink = R["ink"]

    # Unified ground contact shadow across both stands
    c.ellipse(13.5, 43.0, 11.5, 2.8, kur[0])
    c.ellipse(34.5, 43.0, 11.5, 2.8, kur[0])
    c.hline(8, 40, 44, kur[1])

    # ===================================================================
    # PART A (Left, x=2..23): Crimson Dharma Drum (법고) on Carved Stand
    # ===================================================================
    # Rear stand legs (3/4 depth, higher base at y=39)
    for lx in (6, 17):
        c.rect(lx, 27, lx + 2, 39, dwd[0])
        c.vline(lx + 1, 28, 38, dwd[3])
    c.rect(6, 35, 19, 37, dwd[0])
    c.hline(7, 18, 36, red[1])

    # Front stand legs & carved stretcher (y=28..43)
    for lx, is_left in ((4, True), (19, False)):
        c.rect(lx, 28, lx + 3, 43, dwd[0])
        c.vline(lx + 1, 29, 42, flw[3] if is_left else flw[2])
        c.vline(lx + 2, 29, 42, dwd[3])
        # Brass foot cap
        c.hline(lx + 1, lx + 2, 42, org[4] if is_left else org[3])
    # Front crimson & gold crossbar holding drumstick rest
    c.rect(6, 37, 20, 39, dwd[0])
    c.hline(7, 19, 38, red[2])
    c.px(12, 38, org[4])
    c.px(13, 38, org[5])
    # Curved cradle brackets supporting the drum belly
    c.rect(5, 25, 21, 29, dwd[0])
    c.hline(6, 20, 26, org[4])
    c.hline(6, 20, 27, red[2])

    # 3/4 Barrel-Shaped Crimson Dharma Drum (법고, x=2..23, y=9..28)
    # Barrel curves out to left-back (x=2..16), drumhead ellipse faces right-front at cx=16.8!
    for y in range(9, 29):
        dy = (y - 18.5) / 9.5
        if abs(dy) > 1.0:
            continue
        bulge = math.sqrt(max(0.0, 1.0 - dy * dy))
        lx = int(round(5.5 - bulge * 3.2))
        rx = 17
        c.px(lx, y, red[0])
        for x in range(lx + 1, rx + 1):
            # Cylindrical top-to-bottom lighting across crimson lacquered staves
            if dy < -0.55:
                col = brk[5] if x < 12 else brk[4]
            elif dy < -0.15:
                col = brk[4] if x < 13 else red[3]
            elif dy < 0.35:
                col = brk[3] if x < 12 else red[2]
            elif dy < 0.72:
                col = red[1]
            else:
                col = red[0]
            # Stave wood joint lines
            if y in (13, 18, 23) and lx + 1 < x < rx - 1:
                col = red[1] if dy < 0 else red[0]
            c.px(x, y, col)
        c.px(lx + 1, y, brk[4] if dy < 0 else red[1])

    # Top & bottom outline of barrel
    c.hline(5, 16, 9, red[0])
    c.hline(5, 16, 28, red[0])
    # Golden painted lotus/cloud medallion on crimson barrel flank
    c.px(8, 16, org[5])
    c.px(9, 16, org[4])
    c.px(10, 17, cha[7])
    c.px(7, 17, org[4])
    c.px(8, 17, org[5])
    c.px(9, 18, org[3])
    # Row of brass tack studs along left edge of barrel
    for ty in range(11, 27, 3):
        dy = (ty - 18.5) / 9.5
        bulge = math.sqrt(max(0.0, 1.0 - dy * dy))
        tx = int(round(6.8 - bulge * 2.5))
        c.px(tx, ty, org[5] if dy < 0.2 else org[3])

    # 3/4 Elliptical Rawhide Drumhead (북가죽, cx=16.5, cy=18.5, rx=6.0, ry=9.5)
    for y in range(9, 29):
        for x in range(10, 24):
            dx = (x - 16.5) / 6.0
            dy = (y - 18.5) / 9.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                r = math.sqrt(r2)
                if r > 0.86:
                    col = red[0]
                elif r > 0.73:
                    # Crimson rim studded with brass rivets
                    if (x + y) % 3 == 0:
                        col = org[5] if dy < 0.2 else org[3]
                    else:
                        col = brk[3] if dy < 0 else red[1]
                else:
                    # Taut parchment skin shaded top-left to bottom-right
                    col = crm[6] if (dx + dy < -0.25) else (cha[7] if (dx + dy < 0.25) else crm[4])
                c.px(x, y, col)

    # Painted 3-swirl Samtaegeuk / Dharma Wheel emblem on drumhead center (16..18, 17..20)
    c.px(16, 17, red[3])
    c.px(17, 17, red[3])
    c.px(18, 18, org[4])
    c.px(17, 18, org[5])
    c.px(16, 18, blu[3])
    c.px(16, 19, blu[4])
    c.px(17, 19, org[4])
    c.px(17, 20, red[2])

    # Pair of drumsticks (북채) resting at front base (y=39..41)
    c.line(8, 40, 16, 39, cha[7])
    c.line(9, 41, 17, 40, cha[5])
    c.rect(16, 38, 17, 39, red[3])
    c.rect(17, 40, 18, 41, red[4])

    # ===================================================================
    # PART B (Right, x=24..46): Timber Rack + Cloud Gong (운판) + Wooden Fish (목어)
    # ===================================================================
    # Stone plinth shoes for sanctuary rack posts
    c.rect(25, 38, 29, 41, stn[0])
    c.rect(26, 39, 28, 40, stn[4])
    c.rect(41, 41, 45, 44, stn[0])
    c.rect(42, 42, 44, 43, stn[5])

    # Rear-left rack post (x=26..28, y=4..39)
    c.rect(26, 4, 28, 39, dwd[0])
    c.vline(27, 5, 38, flw[3])

    # Lower 3/4 diagonal stretcher bar connecting rear post to front-right post
    c.line(28, 37, 42, 40, dwd[0])
    c.line(28, 38, 42, 41, flw[3])
    c.line(28, 39, 42, 42, dwd[0])

    # Hanging Bronze Cloud Gong (운판, upper-left bay x=29..37, y=8..19)
    c.vline(33, 6, 9, red[3])  # crimson suspension cord
    # Scalloped cloud silhouette
    c.ellipse(33.0, 11.0, 2.8, 2.2, kur[0])
    c.ellipse(31.5, 14.2, 3.2, 2.8, kur[0])
    c.ellipse(34.8, 14.2, 3.2, 2.8, kur[0])
    c.ellipse(33.2, 16.5, 2.6, 2.2, kur[0])
    # Fill cloud plate with patinated bronze + golden strike boss
    for y in range(10, 19):
        for x in range(29, 38):
            if c.get_alpha(x, y) == 255:
                # Check if interior (all 4 neighbors opaque)
                if all(c.get_alpha(x + dx, y + dy) == 255 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    if (x + y) % 5 == 0:
                        c.px(x, y, mid[3])  # verdigris patina fleck
                    else:
                        c.px(x, y, cha[6] if x < 33 else cha[4])
    c.px(33, 14, org[5])  # polished strike center boss
    c.px(34, 14, org[4])
    c.px(33, 11, None)  # traditional crescent sky cutout near top of unpan!

    # Upper 3/4 Sloped Sanctuary Crossbeam (angled (24,4) -> (46,7))
    for x in range(24, 47):
        by = 4 + (x - 24) // 7
        if x in (24, 46):
            by -= 1  # upturned temple beam ends
        c.px(x, by, dwd[0])
        c.px(x, by + 1, cha[6] if x < 36 else cha[5])
        c.px(x, by + 2, red[2])
        c.px(x, by + 3, dwd[0])
    # Brass end caps on top beam
    c.px(24, 4, org[5])
    c.px(46, 7, org[4])

    # Front-right vertical rack post (x=42..44, y=7..42)
    c.rect(42, 7, 44, 42, dwd[0])
    c.vline(43, 8, 41, flw[4])

    # Braided crimson ropes suspending the Large Carved Wooden Fish (목어)
    c.vline(30, 8, 24, red[2])
    c.vline(31, 8, 24, red[4])
    c.vline(39, 19, 25, red[2])
    c.vline(40, 9, 25, red[3])

    # --- Large Carved Hardwood Fish (대형 목어, x=24..45, y=21..37) ---
    # 1) Sculpted plump hollow camphor-wood fish body (cx=34.0, cy=29.5, rx=7.5, ry=6.0)
    c.ellipse(34.0, 29.8, 7.6, 5.8, dwd[0])
    # Fierce dragon-carp head on left (x=24..30, y=25..35)
    c.ellipse(27.8, 30.2, 3.8, 4.6, dwd[0])
    # Upturned bifurcated tail fin on right (x=40..45, y=21..34)
    for ty in range(21, 35):
        tx_end = 44 if (ty <= 25 or ty >= 31) else 42
        if ty in (22, 23, 33):
            tx_end = 45
        for tx in range(39, tx_end + 1):
            c.px(tx, ty, dwd[0])

    # Shade interior of wooden fish in rich warm honey-amber hardwood + carved scales
    for y in range(22, 36):
        for x in range(25, 45):
            if c.get_alpha(x, y) != 255:
                continue
            if not all(c.get_alpha(x + dx, y + dy) == 255 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                continue
            # 3/4 top-left sunlit wooden back vs warm amber belly
            if y < 27:
                col = cha[7] if x < 37 else org[4]
            elif y < 31:
                # Carved fish scale lattice on mid-flank
                if 31 <= x <= 39 and ((x + y) % 2 == 0):
                    col = org[4] if y < 29 else cha[5]
                else:
                    col = cha[6] if x < 36 else cha[4]
            else:
                col = cha[4] if x < 35 else cha[3]
            c.px(x, y, col)

    # Dragon-carp crest horn, fierce eye, and sacred wooden pearl in mouth
    c.px(27, 24, dwd[0])
    c.px(28, 24, org[5])  # dorsal/head horn
    c.px(29, 25, cha[7])
    c.rect(27, 28, 28, 29, dwd[0])
    c.px(27, 28, org[5])  # carved eye glint
    c.px(24, 31, dwd[0])
    c.px(25, 31, org[5])  # sacred pearl held in jaws!
    c.px(25, 32, org[4])
    # Tail fin carved ridges
    c.line(41, 26, 44, 23, cha[7])
    c.line(41, 30, 44, 32, org[4])

    # Iconic Deep Hollow Acoustic Resonance Slit along lower belly (x=28..39, y=32..33)
    c.hline(28, 38, 32, ink[0])
    c.hline(29, 37, 33, dwd[0])
    c.rect(38, 31, 39, 32, ink[0])  # round terminal resonance hole!
    c.hline(29, 37, 31, cha[7])  # sharp sunlit upper lip of carved slit

    # Padded wooden striker baton (목어채) resting on lower stretcher
    c.line(31, 39, 38, 41, cha[7])
    c.rect(30, 38, 31, 39, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-tmp-inc — 48x48px (3x3, Class A)
# 경내 대형 청동 보정 향로·연기 — Courtyard bronze incense cauldron brimming
# with glowing joss sticks and soft ash.
# ---------------------------------------------------------------------------
def make_tmp_inc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]
    mid = R["midori"]
    mos = R["moss"]
    stn = R["stone"]
    crm = R["cream"]
    kin = R["kinari"]
    cwh = R["coolwhite"]
    kaw = R["kawara"]
    kur = R["kuro"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 43.2, 18.8, 3.4, kur[0])
    c.ellipse(23.5, 42.8, 16.5, 2.4, kur[1])

    # --- 3/4 Octagonal Carved Granite Pedestal Slab (x=7..40, y=36..44) ---
    for y in range(36, 45):
        chamfer = max(0, 39 - y) if y < 39 else (1 if y == 44 else 0)
        lx, rx = 7 + chamfer, 40 - chamfer
        c.px(lx, y, stn[0])
        c.px(rx, y, stn[0])
        for x in range(lx + 1, rx):
            if y == 36:
                col = stn[0]
            elif y <= 40:
                # 3/4 flat stone top plane
                col = crm[4] if (y == 37 and x < 26) else (stn[5] if x < 24 else stn[4])
            elif y == 41:
                col = crm[5] if x < 25 else stn[5]  # front stone bevel lip
            elif y < 44:
                col = stn[3] if x < 24 else stn[2]  # front vertical plinth face
            else:
                col = stn[0]
            c.px(x, y, col)
    # Stone joint seams & damp moss flecks on plinth
    c.vline(17, 41, 43, stn[1])
    c.vline(30, 41, 43, stn[1])
    c.px(9, 43, mos[3])
    c.px(10, 43, mos[2])
    c.px(38, 43, mos[2])

    # --- Rear Tripod Leg (center-back depth, x=21..26, y=32..38) ---
    c.rect(21, 32, 26, 38, kur[0])
    c.rect(22, 33, 25, 37, cha[2])
    c.px(22, 36, mid[2])

    # --- Upright Cast-Bronze Loop Handles / Ears (방형 양귀, left & right) ---
    # Left loop ear (x=5..10, y=14..26)
    c.rect(5, 14, 10, 26, kur[0])
    c.rect(6, 15, 9, 25, cha[5])
    c.vline(6, 15, 24, org[4])
    c.px(6, 15, cha[7])
    c.vline(8, 16, 24, mid[3])  # verdigris bronze accent
    c.rect(7, 17, 8, 22, None)  # pierced loop window!
    c.vline(6, 17, 22, kur[0])
    c.vline(9, 17, 22, kur[0])
    c.hline(7, 8, 16, kur[0])
    c.hline(7, 8, 23, kur[0])
    c.vline(5, 15, 25, kur[0])
    c.px(6, 16, org[4])

    # Right loop ear (x=37..42, y=14..26)
    c.rect(37, 14, 42, 26, kur[0])
    c.rect(38, 15, 41, 25, cha[3])
    c.vline(41, 15, 24, cha[4])
    c.vline(39, 16, 24, mid[2])
    c.rect(39, 17, 40, 22, None)  # pierced loop window!
    c.vline(38, 17, 22, kur[0])
    c.vline(41, 17, 22, kur[0])
    c.hline(39, 40, 16, kur[0])
    c.hline(39, 40, 23, kur[0])
    c.vline(42, 15, 25, kur[0])

    # --- Bulbous Cast-Bronze Cauldron Belly (x=9..38, y=16..34) ---
    for y in range(16, 35):
        for x in range(9, 39):
            dx = (x - 23.5) / 14.5
            dy = (y - 24.5) / 9.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                r = math.sqrt(r2)
                if r > 0.90:
                    col = kur[0]
                else:
                    # Directional 3/4 top-left metallic bronze + aged verdigris patina
                    lit = -dx * 0.65 - dy * 0.55
                    if dy > 0.58:
                        col = kur[1] if dx > 0 else cha[1]
                    elif lit > 0.35:
                        col = cha[6]
                    elif lit > 0.08:
                        col = cha[4]
                    elif lit > -0.22:
                        col = cha[3]
                    else:
                        col = cha[2]
                    # Verdigris patina Band & Cast Lotus/Taotie Relief around belly (y=24..29)
                    if 24 <= y <= 29 and abs(dx) < 0.82:
                        if y in (24, 29):
                            col = mid[3] if dx < 0 else mid[2]
                        elif (x + y) % 3 == 0:
                            col = org[4] if dx < 0.1 else cha[5]
                        elif (x * 2 + y) % 5 == 0:
                            col = mid[3] if dx < 0 else mid[1]
                c.px(x, y, col)

    # Central Golden Dharma-Lotus Relief Boss on front of cauldron (x=21..26, y=25..29)
    c.rect(21, 25, 26, 29, cha[1])
    c.rect(22, 26, 25, 28, org[4])
    c.px(22, 26, org[5])
    c.px(23, 27, cha[7])

    # --- Two Heavy Front Lion-Paw Bronze Tripod Legs (x=10..15 & x=32..37, y=29..41) ---
    for lx0, is_left in ((10, True), (32, False)):
        # Sculpted lion-mask knee boss (수면문)
        c.rect(lx0, 29, lx0 + 5, 34, kur[0])
        c.rect(lx0 + 1, 30, lx0 + 4, 33, cha[5] if is_left else cha[3])
        c.px(lx0 + 1, 30, org[4] if is_left else cha[5])
        c.px(lx0 + 2, 31, org[5] if is_left else org[3])
        c.px(lx0 + 3, 32, mid[3] if is_left else mid[2])
        # Tapered leg shaft & clawed paw resting on stone plinth
        c.rect(lx0 + 1, 34, lx0 + 4, 39, kur[0])
        c.vline(lx0 + 2, 34, 38, cha[5] if is_left else cha[3])
        c.vline(lx0 + 3, 34, 38, cha[2])
        # Clawed bronze foot pad at y=39..40
        c.rect(lx0, 39, lx0 + 5, 40, kur[0])
        c.hline(lx0 + 1, lx0 + 4, 39, org[4] if is_left else cha[4])

    # --- 3/4 Elliptical Bronze Rim & Soft Ash Bed (cx=23.5, cy=18.5, rx=13.8, ry=5.2) ---
    for y in range(13, 25):
        for x in range(9, 39):
            dx = (x - 23.5) / 13.8
            dy = (y - 18.5) / 5.2
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                r = math.sqrt(r2)
                if r > 0.88:
                    col = kur[0]
                elif r > 0.70:
                    # Thick double-bevelled polished bronze lip
                    col = cha[7] if (dx + dy < -0.2) else (org[4] if dx < 0.2 else cha[4])
                elif r > 0.60:
                    col = kur[1]  # inner rim recess
                else:
                    # Soft mounded pale temple incense ash (향재)
                    ash_d = (x - 23.0) * 0.05 + (y - 18.0) * 0.12
                    col = crm[5] if ash_d < -0.15 else (kin[4] if ash_d < 0.2 else kin[3])
                    # Tiny fallen crimson stem flecks on ash
                    if (x, y) in ((16, 19), (28, 20), (21, 21)):
                        col = red[2]
                c.px(x, y, col)

    # Warm ember glow reflection on center ash mound
    for gx, gy in ((20, 18), (23, 18), (26, 18), (22, 19), (25, 19)):
        c.px(gx, gy, aka[6])

    # --- Cluster of Glowing Joss Sticks (향불, y=8..19) ---
    # Each tuple: (base_x, base_y, tip_x, tip_y)
    sticks = [
        (16, 18, 14, 11),
        (18, 19, 17, 10),
        (20, 18, 20, 9),
        (22, 19, 22, 10),
        (24, 17, 24, 8),
        (25, 19, 26, 10),
        (27, 18, 28, 9),
        (29, 19, 30, 11),
        (31, 18, 33, 11),
    ]
    for bx, by, tx, ty in sticks:
        c.line(bx, by, tx, ty + 2, red[2] if bx > 23 else red[3])
        c.px(tx, ty + 1, kin[3])  # grey burning ash collar
        c.px(tx, ty, org[5])      # bright glowing golden-orange ember!
        if ty <= 9:
            c.px(tx, ty, wht[6] if tx == 24 else aka[7])
            c.px(tx, ty + 1, org[4])

    # --- Graceful Curling Fragrant Smoke Wisps (향연, 100% opaque crisp pixel ribbons, y=1..8) ---
    smoke_pts = [
        # Left wisp
        (17, 8, kaw[6]), (16, 7, cwh[4]), (16, 6, cwh[5]), (17, 5, kaw[6]), (18, 4, cwh[4]), (17, 3, kaw[5]),
        # Center main curling ribbon
        (24, 6, cwh[5]), (23, 5, wht[6]), (24, 5, kaw[6]), (22, 4, cwh[5]), (23, 4, cwh[4]),
        (23, 3, cwh[5]), (24, 3, kaw[5]), (25, 2, cwh[5]), (24, 1, cwh[4]),
        # Right wisp
        (29, 7, kaw[6]), (30, 6, cwh[4]), (30, 5, cwh[5]), (29, 4, kaw[6]), (28, 3, kaw[5]), (29, 2, kaw[4]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-tmp-lot — 48x48px (3x3, Class A)
# 연등 줄줄이 매달린 목재 연등 거치대 — Timber festival frame hung with rows of
# warm glowing pink-and-gold lotus lanterns.
# ---------------------------------------------------------------------------
def make_tmp_lot() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]
    pnk = R["pink"]
    grn = R["green"]
    mid = R["midori"]
    stn = R["stone"]
    crm = R["cream"]
    kur = R["kuro"]
    wht = R["white"]

    # Ground contact shadows beneath left & right 3/4 timber trestle bases
    c.ellipse(7.0, 43.0, 5.8, 2.6, kur[0])
    c.ellipse(40.0, 43.0, 5.8, 2.6, kur[0])
    c.hline(8, 39, 44, kur[1])

    # Helper to draw a blooming glowing Lotus Lantern
    def draw_lotus_lantern(cx: int, top_y: int, is_pink: bool, large: bool, sway: int = 0) -> None:
        # Suspension cord + golden top cap
        c.px(cx, top_y, cha[5])
        c.hline(cx - 1, cx + 1, top_y + 1, org[4])
        c.px(cx, top_y + 1, org[5])

        out_col = pnk[0] if is_pink else org[0]
        p_hi = pnk[5] if is_pink else org[5]
        p_mid = pnk[4] if is_pink else org[4]
        p_low = pnk[3] if is_pink else org[3]
        p_shd = pnk[2] if is_pink else org[2]

        if not large:
            # Upper-rear row lantern (7px wide x 7px body + green calyx + short tassel)
            by = top_y + 2
            c.rect(cx - 2, by, cx + 2, by + 5, out_col)
            c.rect(cx - 3, by + 1, cx + 3, by + 4, out_col)
            # Pointed lotus petal tips on upper shoulders
            c.px(cx - 3, by, out_col)
            c.px(cx + 3, by, out_col)
            # Radiant inner candle-lit petals
            c.rect(cx - 2, by + 1, cx + 2, by + 4, p_mid)
            c.px(cx - 2, by + 1, p_hi)
            c.px(cx - 1, by + 1, p_hi)
            c.px(cx, by + 2, wht[6] if is_pink else aka[7])  # glowing candle heart!
            c.px(cx, by + 3, aka[7] if is_pink else org[5])
            c.px(cx + 2, by + 2, p_low)
            c.px(cx + 2, by + 3, p_shd)
            c.px(cx + 1, by + 4, p_low)
            # Green lotus calyx leaf base (연받침)
            c.hline(cx - 2, cx + 2, by + 5, grn[1])
            c.px(cx - 1, by + 5, grn[4])
            c.px(cx, by + 5, grn[3])
            c.px(cx + 1, by + 5, grn[2])
            # Short red silk tassel
            c.px(cx, by + 6, red[3])
            c.px(cx, by + 7, org[4])
        else:
            # Foreground larger blooming lotus lantern (9px wide x 9px body + calyx + prayer wish tag!)
            by = top_y + 2
            c.rect(cx - 3, by, cx + 3, by + 7, out_col)
            c.rect(cx - 4, by + 2, cx + 4, by + 5, out_col)
            # Sculpted pointed lotus petal crown tips
            for dx in (-3, -1, 1, 3):
                c.px(cx + dx, by - 1, out_col)
            # Multi-petal glowing interior
            for py in range(by + 1, by + 7):
                for px in range(cx - 3, cx + 4):
                    if px < cx:
                        col = p_hi if py <= by + 3 else p_mid
                    elif px == cx:
                        col = p_hi if py <= by + 2 else p_mid
                    else:
                        col = p_low if py <= by + 4 else p_shd
                    # Crisp vertical lotus petal clefts
                    if px in (cx - 2, cx + 2) and py >= by + 2:
                        col = p_low if px < cx else p_shd
                    c.px(px, py, col)
            # Outer side wing petals
            for py in range(by + 2, by + 5):
                c.px(cx - 3, py, p_hi if py == by + 2 else p_mid)
                c.px(cx + 3, py, p_shd)
            # Warm radiant lantern candle core
            c.px(cx, by + 2, wht[6])
            c.px(cx - 1, by + 3, aka[7])
            c.px(cx, by + 3, org[5] if is_pink else wht[6])
            c.px(cx + 1, by + 3, aka[7])
            c.px(cx, by + 4, org[5])

            # Green lotus leaf calyx base (연받침, by+7..by+8)
            c.hline(cx - 3, cx + 3, by + 7, grn[0])
            c.px(cx - 2, by + 7, grn[4])
            c.px(cx - 1, by + 7, grn[5])
            c.px(cx, by + 7, grn[3])
            c.px(cx + 1, by + 7, grn[3])
            c.px(cx + 2, by + 7, grn[2])
            c.hline(cx - 1, cx + 1, by + 8, org[4])  # golden bottom tassel ring

            # Hanging crimson cord & fluttering paper wish slip (소원지)
            c.px(cx, by + 9, red[3])
            tx = cx + sway
            c.rect(tx - 1, by + 10, tx + 1, by + 15, red[1] if is_pink else pnk[1])
            # Paper wish tag face (white/pink paper with tiny red calligraphy stroke)
            tag_fill = crm[6] if is_pink else pnk[5]
            c.vline(tx, by + 10, by + 14, tag_fill)
            c.px(tx, by + 12, red[3])  # tiny wish brush mark
            c.px(tx, by + 14, tag_fill)

    # --- 1) Rear Timber Posts & Upper Crossbeam (3/4 back tier) ---
    # Rear stone plinth blocks
    for sx in (6, 38):
        c.rect(sx, 36, sx + 3, 39, stn[0])
        c.rect(sx + 1, 37, sx + 2, 38, stn[4])
    # Rear vertical posts (x=6..8 and x=39..41, y=3..37)
    for px0, is_left in ((6, True), (39, False)):
        c.rect(px0, 3, px0 + 2, 37, dwd[0])
        c.vline(px0 + 1, 4, 36, flw[3] if is_left else flw[2])
        c.px(px0 + 1, 3, org[4])

    # Upper Vermilion-and-Darkwood Hanging Crossbeam (x=4..43, y=4..6)
    c.rect(4, 4, 43, 6, dwd[0])
    c.hline(5, 42, 4, dwd[0])
    c.hline(5, 42, 5, brk[4])
    for bx in range(8, 41, 6):
        c.px(bx, 5, org[5])

    # --- 2) Upper-Rear Row of 4 Glowing Lotus Lanterns (cx=12, 20, 27, 35) ---
    draw_lotus_lantern(12, 7, is_pink=True, large=False)
    draw_lotus_lantern(20, 7, is_pink=False, large=False)
    draw_lotus_lantern(27, 7, is_pink=True, large=False)
    draw_lotus_lantern(35, 7, is_pink=False, large=False)

    # --- 3) 3/4 Side Timber Sleepers & Stepped Front Posts + Front Crossbeam ---
    # Side sleeper sills connecting rear posts forward to front posts
    for lx_back, lx_front in ((6, 3), (39, 42)):
        c.line(lx_back, 37, lx_front, 42, dwd[0])
        c.line(lx_back + 1, 37, lx_front + 1, 42, flw[3])
        c.line(lx_back + 2, 37, lx_front + 2, 42, dwd[0])
        # Diagonal mid-height bracket brace supporting front beam
        c.line(lx_back + 1, 13, lx_front + 1, 18, dwd[0])
        c.line(lx_back + 1, 14, lx_front + 1, 19, red[2])

    # Front granite plinth blocks (y=41..44)
    for sx, is_left in ((2, True), (41, False)):
        c.rect(sx, 41, sx + 4, 44, stn[0])
        c.hline(sx + 1, sx + 3, 42, crm[5] if is_left else stn[5])
        c.hline(sx + 1, sx + 3, 43, stn[3])

    # Front vertical posts (x=3..5 and x=42..44, y=15..42)
    for px0, is_left in ((3, True), (42, False)):
        c.rect(px0, 15, px0 + 2, 42, dwd[0])
        c.vline(px0 + 1, 16, 41, red[3] if is_left else red[2])
        c.px(px0 + 1, 15, org[5] if is_left else org[4])  # brass post finial

    # Foreground Stepped Crossbeam (x=1..46, y=17..19)
    c.rect(1, 17, 46, 19, dwd[0])
    c.px(1, 16, dwd[0])  # upturned beam tips
    c.px(2, 16, org[5])
    c.px(46, 16, dwd[0])
    c.px(45, 16, org[4])
    c.hline(2, 45, 17, cha[7])  # sunlit 3/4 top edge of beam
    c.hline(2, 45, 18, red[2])  # vermilion front face
    for bx in (11, 20, 28, 37):
        c.px(bx, 18, org[5])  # brass lantern hook medallions

    # --- 4) Foreground Row of 4 Large Blooming Lotus Lanterns + Swaying Wish Tags ---
    draw_lotus_lantern(11, 20, is_pink=False, large=True, sway=1)
    draw_lotus_lantern(20, 20, is_pink=True, large=True, sway=0)
    draw_lotus_lantern(28, 20, is_pink=False, large=True, sway=1)
    draw_lotus_lantern(37, 20, is_pink=True, large=True, sway=0)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-tmp-scr — 48x48px (3x3, Class A)
# 회전하는 팔각 불경 윤장대 서가 — Ornate octagonal lacquered revolving
# scripture bookcase with brass trim.
# ---------------------------------------------------------------------------
def make_tmp_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    crm = R["cream"]
    blu = R["blue"]
    mid = R["midori"]
    kaw = R["kawara"]
    stn = R["stone"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 43.2, 17.5, 3.0, kur[0])
    c.ellipse(23.5, 42.8, 15.0, 2.0, kur[1])

    # --- Carved Octagonal Granite Pivot Base (x=10..37, y=38..44) ---
    c.rect(10, 39, 37, 44, stn[0])
    c.rect(12, 38, 35, 39, stn[0])
    c.hline(13, 25, 38, crm[5])
    c.hline(26, 34, 38, stn[5])
    c.hline(11, 25, 39, stn[5])
    c.hline(26, 36, 39, stn[4])
    for y in range(40, 44):
        for x in range(11, 37):
            # Carved stone lotus petals around pivot base
            is_petal = ((x - 11) % 4 != 0)
            c.px(x, y, (stn[4] if x < 24 else stn[3]) if is_petal else stn[1])
    c.hline(10, 37, 44, stn[0])

    # --- Central Heavy Revolving Pivot Post & 4 Radial Push-Handles (윤장대 회전축·손잡이) ---
    # Rear radial handles (3/4 back depth, y=32..34)
    c.line(8, 32, 15, 34, dwd[0])
    c.line(8, 33, 15, 35, cha[5])
    c.px(7, 32, org[5])  # brass handle tip
    c.line(39, 32, 32, 34, dwd[0])
    c.line(39, 33, 32, 35, cha[3])
    c.px(40, 32, org[4])

    # Central iron-collared pivot axle (x=21..26, y=34..40)
    c.rect(21, 34, 26, 40, dwd[0])
    c.rect(22, 35, 25, 39, dwd[2])
    c.px(22, 36, cha[5])
    c.hline(21, 26, 38, stl[3])
    c.px(22, 38, stl[5])  # polished iron bearing ring

    # Front radial push-handles extending left & right (y=35..37)
    c.line(5, 36, 15, 34, dwd[0])
    c.line(5, 37, 15, 35, cha[6])
    c.line(6, 38, 15, 36, dwd[0])
    c.rect(4, 36, 5, 37, org[5])  # left front brass pommel
    c.line(42, 36, 32, 34, dwd[0])
    c.line(42, 37, 32, 35, cha[4])
    c.line(41, 38, 32, 36, dwd[0])
    c.rect(42, 36, 43, 37, org[4])  # right front brass pommel

    # --- Octagonal Lacquered Revolving Sutra Bookcase Body (x=10..37, y=14..35) ---
    # Lower carved lotus gallery molding (y=33..35, x=9..38)
    c.rect(9, 33, 38, 35, dwd[0])
    c.hline(10, 24, 33, org[5])
    c.hline(25, 37, 33, org[3])
    c.hline(10, 24, 34, red[3])
    c.hline(25, 37, 34, red[1])

    # Main 3 visible octagonal faces (y=15..32):
    # Left 45-deg face (x=11..17), Center front face (x=18..29), Right 45-deg face (x=30..36)
    c.rect(10, 15, 37, 33, dwd[0])

    # 1) Left 45-deg Face (x=11..17, brightly lit top-left)
    c.rect(11, 16, 17, 32, brk[4])
    c.vline(11, 16, 32, org[4])  # outer brass corner strip
    # Two open sutra scroll bays on left face
    for by0, by1 in ((17, 23), (25, 31)):
        c.rect(12, by0, 16, by1, ink[0])
        # Stacked bound sutra scroll ends (cream/gold/indigo silk covers)
        scroll_cols = [cha[7], crm[5], blu[4], org[5], crm[6], red[4]]
        idx_s = 0
        for sy in range(by0 + 1, by1, 2):
            for sx in range(12, 17):
                c.px(sx, sy, scroll_cols[idx_s % len(scroll_cols)])
                idx_s += 1
        c.hline(12, 16, by1, cha[6])  # wooden shelf lip

    # 2) Center Front Face (x=18..29)
    c.rect(18, 16, 29, 32, red[2])
    # Brass-trimmed corner pilasters at x=18 and x=29
    c.vline(18, 16, 32, org[5])
    c.vline(29, 16, 32, org[3])
    for hy in (17, 24, 31):
        c.px(19, hy, org[4])
        c.px(28, hy, org[3])
    # Upper Center Bay (y=17..24): Open Revolving Sutra Scrolls behind lattice rail
    c.rect(20, 17, 27, 23, ink[0])
    for sy in (18, 20, 22):
        for sx in range(20, 28):
            col = crm[6] if (sx + sy) % 3 == 0 else (org[4] if (sx + sy) % 3 == 1 else blu[3])
            c.px(sx, sy, col)
    # Delicate golden guardrail across upper shelf
    c.hline(20, 27, 23, cha[6])
    c.px(22, 22, cha[5])
    c.px(25, 22, cha[5])

    # Lower Center Bay (y=25..31): Carved Vermilion Door with Golden Dharma Wheel (법륜)
    c.rect(20, 25, 27, 31, red[1])
    c.frame(20, 25, 27, 31, cha[5])
    # 8-point Golden Dharma Wheel emblem at (22..25, 26..30)
    c.rect(22, 27, 25, 29, org[5])
    c.px(23, 26, org[5])
    c.px(24, 26, org[4])
    c.px(23, 30, org[4])
    c.px(24, 30, org[3])
    c.px(21, 28, org[5])
    c.px(26, 28, org[3])
    c.px(23, 28, red[1])  # hub

    # 3) Right 45-deg Face (x=30..36, shaded)
    c.rect(30, 16, 36, 32, red[1])
    c.vline(36, 16, 32, cha[4])  # shaded brass corner strip
    for by0, by1 in ((17, 23), (25, 31)):
        c.rect(31, by0, 35, by1, ink[0])
        scroll_cols_r = [cha[4], crm[3], blu[2], org[3], cha[5]]
        idx_s = 0
        for sy in range(by0 + 1, by1, 2):
            for sx in range(31, 36):
                c.px(sx, sy, scroll_cols_r[idx_s % len(scroll_cols_r)])
                idx_s += 1
        c.hline(31, 35, by1, cha[3])

    # --- Under-Eave Dancheong Bracket Frieze (공포, x=9..38, y=13..15) ---
    c.rect(9, 13, 38, 15, dwd[0])
    for x in range(10, 38):
        m = x % 3
        c.px(x, 14, mid[4] if m == 0 else (org[4] if m == 1 else red[3]))

    # --- Ornate Octagonal Pagoda Canopy Roof (팔각 기와 지붕, x=5..42, y=1..14) ---
    for y in range(5, 14):
        t = (y - 5) / 8.0
        hw = int(round(2.5 + (t ** 0.85) * 16.0))
        lx, rx = int(round(23.5 - hw)), int(round(23.5 + hw))
        c.px(lx, y, kaw[0])
        c.px(rx, y, kaw[0])
        for x in range(lx + 1, rx):
            # 3 sloped octagonal roof facets separated by golden brass hip ridges
            rel = (x - 23.5) / max(hw, 1.0)
            if rel < -0.42:
                col = kaw[6] if (x + y) % 2 == 0 else kaw[5]
            elif rel < 0.35:
                col = kaw[4] if (x % 2 == 0) else kaw[3]
            else:
                col = kaw[2] if (x % 2 == 0) else kaw[1]
            c.px(x, y, col)

    # Upturned eave tips + scalloped octagonal front eave lip (y=12..13)
    c.px(4, 12, kaw[0])
    c.px(5, 12, org[5])
    c.px(43, 12, kaw[0])
    c.px(42, 12, org[3])
    c.hline(6, 16, 13, kaw[5])
    c.hline(17, 30, 13, kaw[4])
    c.hline(31, 41, 13, kaw[2])
    c.hline(5, 42, 14, kaw[0])
    c.hline(16, 31, 14, org[4])  # brass front eave trim

    # 4 Radiating Brass/Gold Octagonal Hip Ridges meeting at apex
    c.line(22, 5, 6, 12, org[5])
    c.line(23, 5, 16, 13, cha[7])
    c.line(24, 5, 31, 13, org[4])
    c.line(25, 5, 41, 12, cha[5])

    # Tiny dangling Golden Wind-Bells (풍경) under the 4 octagonal eave corners
    for wx, wy in ((6, 14), (16, 15), (31, 15), (41, 14)):
        c.px(wx, wy, org[5] if wx < 24 else org[4])
        c.px(wx, wy + 1, cha[6] if wx < 24 else cha[4])

    # Golden Lotus Finial Jewel (보주, y=1..5)
    c.rect(22, 2, 25, 5, cha[0])
    c.hline(23, 24, 1, cha[0])
    c.px(23, 2, wht[6])
    c.px(24, 2, org[5])
    c.px(23, 3, org[5])
    c.px(24, 3, org[4])
    c.hline(22, 25, 4, cha[6])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-tmp-don — 32x32px (2x2, Class A)
# 시주함 붉은 칠 목재 공양 궤짝 — Slotted red-and-gold lacquered temple offering
# box bound with brass corners.
# ---------------------------------------------------------------------------
def make_tmp_don() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    kur = R["kuro"]
    ink = R["ink"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 13.2, 2.5, kur[0])
    c.hline(5, 26, 29, kur[1])

    # Sturdy Corner Bracket Feet (x=4..8 and x=23..27, y=26..29)
    for fx, is_left in ((4, True), (23, False)):
        c.rect(fx, 26, fx + 4, 29, dwd[0])
        c.hline(fx + 1, fx + 3, 27, org[4] if is_left else org[3])
        c.hline(fx + 1, fx + 3, 28, cha[4] if is_left else cha[2])

    # --- Front & Side Chest Body (x=4..27, y=13..27) ---
    c.rect(4, 13, 27, 27, dwd[0])
    for y in range(14, 26):
        for x in range(5, 27):
            if y == 14:
                col = red[0]  # crisp lid-overhang shadow
            elif x < 14 and y < 21:
                col = brk[4]
            elif x < 21:
                col = red[3] if y < 20 else brk[3]
            else:
                col = red[2] if y < 21 else red[1]
            c.px(x, y, col)

    # Thick Engraved Brass Corner Straps & Bottom Binding
    for y in range(14, 27):
        c.px(5, y, org[5] if y % 3 != 0 else cha[7])
        c.px(6, y, org[3])
        c.px(25, y, org[3])
        c.px(26, y, org[2] if y % 3 != 0 else cha[5])
    c.hline(5, 26, 26, org[3])
    c.hline(5, 15, 26, org[4])

    # Center Brass Lock-Plate & Padlock (자물쇠, x=14..17, y=14..17)
    c.rect(13, 14, 18, 17, dwd[0])
    c.rect(14, 14, 17, 16, org[5])
    c.px(15, 15, cha[1])  # keyhole
    c.px(16, 16, org[3])

    # Auspicious Temple Offering Plaque (불전/복전 lotus medallion, x=10..21, y=18..25)
    c.rect(10, 18, 21, 25, cha[5])
    c.rect(11, 19, 20, 24, dwd[1])
    # Crisp blooming golden lotus emblem on dark lacquer plaque
    c.hline(13, 18, 23, org[4])
    c.hline(12, 19, 22, org[5])
    c.px(13, 21, cha[7])
    c.px(15, 20, wht[6])
    c.px(16, 20, org[5])
    c.px(18, 21, org[4])
    c.px(15, 21, org[5])
    c.px(16, 21, org[4])

    # --- 3/4 Overhanging Slotted Coin-Grate Top Lid (투전구 상판, x=2..29, y=4..13) ---
    # Trapezoidal/orthographic flared temple offering top
    c.rect(3, 4, 28, 12, dwd[0])
    c.rect(2, 6, 29, 13, dwd[0])
    c.px(2, 5, dwd[0])
    c.px(29, 5, dwd[0])

    # Vermilion top frame (y=5..11) + front bevel lip (y=12)
    for y in range(5, 12):
        for x in range(3, 29):
            c.px(x, y, brk[5] if (y == 5 and x < 20) else (brk[4] if x < 18 else red[3]))
    c.hline(3, 18, 12, red[3])
    c.hline(19, 28, 12, red[1])

    # 4 Gleaming Brass L-Corner Plates on 3/4 Top Lid
    for cx0, cy0, hi in ((3, 5, True), (25, 5, False), (3, 10, True), (25, 10, False)):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 1, org[5] if hi else org[4])
    c.px(3, 5, wht[6])

    # Recessed Slotted Coin-Drop Louver Grate (투전 살대, x=7..24, y=6..10)
    c.rect(6, 6, 25, 11, dwd[0])
    c.rect(7, 6, 24, 10, ink[0])  # deep coin drop darkness
    # 3 slanted golden-hardwood louver slats leaving 2 crisp dark coin slots (y=7 & y=9)
    for ly in (6, 8, 10):
        c.hline(7, 17, ly, cha[7])
        c.hline(18, 24, ly, cha[5])
    # Vertical center divider bar
    c.vline(15, 6, 10, cha[4])
    c.vline(16, 6, 10, dwd[1])

    # One gleaming golden coin poised mid-drop in the front slot!
    c.px(12, 8, org[5])
    c.px(13, 8, wht[6])
    c.px(12, 9, org[4])
    c.px(13, 9, org[5])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-tmp-gink — 64x64px (4x4, Class B)
# 천년 고찰 황금빛 은행나무(클러스터) — Ancient temple ginkgo tree crowned with
# luminous layered golden leaf clusters (CRITICAL: organic overlapping
# multi-lobed golden foliage clusters + gnarled dark trunk/roots, NEVER a smooth oval).
# ---------------------------------------------------------------------------
def make_tmp_gink() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]
    mos = R["moss"]
    mid = R["midori"]
    kur = R["kuro"]

    # --- 1) Irregular Dappled Ground Contact Shadow & Fallen Golden Ginkgo Leaves ---
    for sx, sy, rx, ry in (
        (24.0, 57.5, 11.5, 3.0),
        (36.5, 57.8, 12.0, 3.2),
        (17.0, 56.2, 6.5, 2.2),
        (46.0, 56.5, 6.8, 2.2),
    ):
        c.ellipse(sx, sy, rx, ry, kur[0])
    c.ellipse(31.0, 58.0, 14.0, 2.0, kur[1])

    # Scattered fallen golden ginkgo fan-leaves on temple ground around roots
    fallen_leaves = [
        (11, 56, org[4]), (12, 56, org[5]), (15, 59, cha[6]), (20, 61, org[4]),
        (27, 61, org[5]), (35, 61, cha[7]), (42, 60, org[4]), (48, 58, org[5]),
        (51, 55, org[3]), (16, 54, org[3]), (44, 54, cha[6]), (30, 62, org[3]),
    ]
    for fx, fy, fcol in fallen_leaves:
        c.px(fx, fy, fcol)

    # --- 2) Gnarled Buttress Roots, Ancient Fluted Trunk & Crooked Spreading Boughs ---
    def draw_bark_limb(x0: int, y0: int, x1: int, y1: int, r0: float, r1: float) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rad = r0 + (r1 - r0) * t
            ix_min = int(cx - rad - 1)
            ix_max = int(cx + rad + 1)
            iy_min = int(cy - rad - 1)
            iy_max = int(cy + rad + 1)
            for y in range(iy_min, iy_max + 1):
                for x in range(ix_min, ix_max + 1):
                    d = math.hypot(x - cx, y - cy)
                    if d <= rad:
                        rel_x = (x - cx) / max(rad, 0.5)
                        if d > rad - 0.85:
                            col = dwd[0]
                        elif rel_x < -0.35:
                            col = wod[4] if (x + y) % 3 != 0 else ced[3]
                        elif rel_x < 0.15:
                            col = wod[2] if (y % 4 != 0) else dwd[2]
                        else:
                            col = dwd[2] if rel_x < 0.55 else dwd[1]
                        c.px(x, y, col)

    # Massive spreading buttress roots gripping the courtyard earth (y=49..60)
    draw_bark_limb(28, 49, 15, 58, 3.2, 1.3)
    draw_bark_limb(30, 51, 22, 60, 2.8, 1.2)
    draw_bark_limb(34, 51, 39, 60, 2.8, 1.2)
    draw_bark_limb(36, 49, 48, 57, 3.2, 1.3)

    # Main twisted 1,000-year gnarled ginkgo trunk (x=25..38, y=33..54)
    draw_bark_limb(32, 53, 31, 43, 6.2, 5.4)
    draw_bark_limb(31, 43, 31, 33, 5.4, 4.8)

    # Deep vertical bark fissures, hollow tree knot (옹이), and ancient root moss
    for fy in range(36, 54):
        c.px(30 + (fy % 2), fy, dwd[0])
        if fy % 3 == 0:
            c.px(27, fy, wod[5])
            c.px(34, fy, dwd[1])
    # Hollow knot on lower trunk
    c.rect(31, 48, 33, 50, dwd[0])
    c.px(31, 48, wod[3])
    # Moss patches in damp root hollows
    for mx, my, mc in (
        (20, 56, mos[3]), (21, 56, mos[2]), (25, 55, mos[3]), (26, 56, mid[3]),
        (36, 56, mos[2]), (42, 55, mos[3]), (43, 56, mos[1]),
    ):
        c.px(mx, my, mc)

    # Sacred Crimson Temple Prayer Ribbon (당산나무 붉은 천/금줄) tied around trunk waist (y=43..45)
    for rx in range(26, 37):
        ry_off = 1 if 29 <= rx <= 33 else 0
        c.px(rx, 43 + ry_off, red[0])
        c.px(rx, 44 + ry_off, brk[4] if rx < 31 else (red[3] if rx < 34 else red[2]))
        c.px(rx, 45 + ry_off, red[1])
    # Knot & two fluttering crimson ribbon tails on right side of trunk
    c.rect(34, 44, 36, 46, red[3])
    c.px(35, 44, brk[5])
    c.line(36, 46, 39, 50, red[3])
    c.line(35, 46, 37, 51, red[2])

    # Three Major Crooked Spreading Boughs reaching out into canopy lobes!
    draw_bark_limb(29, 35, 13, 26, 3.4, 1.6)   # Far-left spreading bough
    draw_bark_limb(21, 30, 19, 17, 2.4, 1.4)   # Upper-left fork
    draw_bark_limb(31, 34, 30, 14, 3.5, 1.6)   # Tall central crooked spine
    draw_bark_limb(34, 35, 50, 27, 3.4, 1.6)   # Far-right spreading bough
    draw_bark_limb(41, 30, 43, 17, 2.4, 1.4)   # Upper-right fork

    # --- 3) Multi-Lobed Serrated Golden Ginkgo Leaf Clusters (NEVER a smooth oval!) ---
    def stamp_fan_tuft(tx: int, ty: int, tone: int) -> None:
        """Stamp a tiny jagged fan-shaped ginkgo leaf spray (3x3 / 4x3 serrated tuft)."""
        # Tone 0 (deepest interior shadow) -> Tone 5 (radiant sunlit golden crown tip)
        palette_tones = [
            (org[0], cha[2], org[1]),   # 0: deep interior amber-brown shadow
            (cha[2], org[1], org[2]),   # 1: lower canopy shade
            (org[1], org[2], cha[5]),   # 2: rich bronze-amber mid-shade
            (org[2], org[3], cha[6]),   # 3: warm golden ginkgo mid-tone
            (org[3], org[4], cha[7]),   # 4: bright sunlit golden yellow-amber
            (org[4], org[5], aka[7]),   # 5: radiant sunlit golden crown highlight
        ]
        shd, mid_c, hi = palette_tones[max(0, min(5, tone))]
        # Serrated bilobed ginkgo fan pattern (notched top edge, tapered stem base)
        c.px(tx - 1, ty - 1, hi)
        c.px(tx + 1, ty - 1, hi if tone >= 4 else mid_c)  # bilobed fan notch at (tx, ty-1)!
        c.px(tx - 2, ty, hi if tone >= 3 else mid_c)
        c.px(tx - 1, ty, hi)
        c.px(tx, ty, mid_c)
        c.px(tx + 1, ty, mid_c)
        c.px(tx + 2, ty, shd)
        c.px(tx - 1, ty + 1, mid_c)
        c.px(tx, ty + 1, shd)
        c.px(tx + 1, ty + 1, shd)

    def build_ginkgo_lobe(cx: float, cy: float, rx: float, ry: float, base_tone: int, phase: float) -> None:
        """Construct an organic scalloped ginkgo bough cluster from overlapping fan tufts."""
        # Ring of outer scalloped sub-tufts with irregular radial modulation (deep notches!)
        n_outer = 13
        for k in range(n_outer):
            ang = (2.0 * math.pi * k / n_outer) + phase
            # Irregular multi-frequency radius so silhouette is deeply lobed, never oval!
            mod = 0.78 + 0.24 * math.sin(ang * 3.0 + phase * 2.0) + 0.14 * math.cos(ang * 5.0 - phase)
            px = int(round(cx + math.cos(ang) * rx * mod))
            py = int(round(cy + math.sin(ang) * ry * mod))
            # Directional top-left sunlight across the lobe
            light_bias = -math.cos(ang) * 0.85 - math.sin(ang) * 1.15
            t_adj = base_tone + (1 if light_bias > 0.45 else (-1 if light_bias < -0.35 else 0))
            stamp_fan_tuft(px, py, t_adj)

        # Inner billowing sub-tufts
        n_inner = 7
        for k in range(n_inner):
            ang = (2.0 * math.pi * k / n_inner) + phase * 1.7
            px = int(round(cx + math.cos(ang) * rx * 0.46))
            py = int(round(cy + math.sin(ang) * ry * 0.44))
            light_bias = -math.cos(ang) * 0.7 - math.sin(ang) * 1.0
            t_adj = base_tone + (1 if light_bias > 0.15 else 0)
            stamp_fan_tuft(px, py, t_adj)
        # Crown center tuft
        stamp_fan_tuft(int(round(cx - 1)), int(round(cy - 1)), base_tone + 1)

    # Layer A: Deep back-canopy shadow lobes (creates rich 3D depth behind branches)
    build_ginkgo_lobe(19.0, 15.0, 8.0, 5.8, base_tone=1, phase=0.4)
    build_ginkgo_lobe(43.0, 16.0, 8.5, 5.8, base_tone=1, phase=1.9)
    build_ginkgo_lobe(31.0, 27.0, 8.2, 5.0, base_tone=0, phase=2.7)

    # Re-expose upper crooked darkwood branch forks weaving *through* the deep canopy!
    draw_bark_limb(26, 33, 18, 25, 2.2, 1.3)
    draw_bark_limb(35, 33, 44, 26, 2.2, 1.3)
    draw_bark_limb(31, 32, 30, 22, 2.3, 1.3)

    # Layer B: Wide asymmetric outer bough plumes (distinct stepped wing lobes!)
    build_ginkgo_lobe(10.5, 26.5, 7.5, 5.5, base_tone=3, phase=1.1)   # Far-left jutting plume
    build_ginkgo_lobe(18.0, 34.0, 6.2, 4.2, base_tone=2, phase=2.3)   # Lower-left drooping fan spray
    build_ginkgo_lobe(51.5, 25.5, 7.8, 5.2, base_tone=2, phase=0.8)   # Far-right jutting plume
    build_ginkgo_lobe(46.5, 33.5, 5.8, 4.0, base_tone=1, phase=3.1)   # Lower-right stepped spray

    # Layer C: Luminous mid-canopy & high asymmetric sunlit temple crown!
    build_ginkgo_lobe(20.5, 20.5, 7.5, 5.5, base_tone=4, phase=0.6)   # Sunlit mid-left billow
    build_ginkgo_lobe(40.5, 20.5, 7.2, 5.2, base_tone=3, phase=2.1)   # Warm gold mid-right billow
    build_ginkgo_lobe(29.0, 10.0, 9.0, 6.2, base_tone=4, phase=1.5)   # High sunlit main crown (y=2..17)
    build_ginkgo_lobe(31.5, 21.5, 6.5, 4.8, base_tone=4, phase=2.9)   # Center-front sunlit cluster

    # Deliberate bark/branch peek-through windows inside canopy so skeletal boughs breathe!
    for bx, by, bcol in (
        (23, 27, dwd[0]), (24, 27, wod[2]), (24, 28, dwd[1]), (25, 28, dwd[0]),
        (37, 27, dwd[0]), (38, 27, dwd[1]), (38, 28, dwd[0]), (36, 28, dwd[2]),
        (30, 28, dwd[1]), (31, 28, wod[3]), (31, 29, wod[2]),
    ):
        c.px(bx, by, bcol)

    # Subtle trace of 4 lingering olive-gold autumn transition leaves in lower shaded crevices
    for ox, oy in ((15, 31), (16, 32), (45, 30), (48, 31)):
        c.px(ox, oy, mid[5])

    # --- 4) Crisp Coloured Dark Outline & Specular Sunlit Leaf Tips Pass ---
    # Remove any isolated 1px orphan leaf speck first
    for y in range(1, 45):
        for x in range(1, 63):
            if c.get_alpha(x, y) == 255:
                n_cnt = sum(
                    1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1))
                    if c.get_alpha(x + dx, y + dy) == 255
                )
                if n_cnt == 0:
                    c.px(x, y, None)

    # Apply crisp dark non-black outline around foliage perimeter (warm deep amber org[0] top-left, cha[0]/dwd[0] bottom-right)
    canopy_mask = np.zeros((64, 64), dtype=bool)
    foliage_rgbs = {col[:3] for col in (org + cha + aka + mid)}
    for y in range(0, 44):
        for x in range(0, 64):
            rgb = c.get_rgb(x, y)
            if rgb in foliage_rgbs:
                canopy_mask[y, x] = True

    for y in range(1, 43):
        for x in range(1, 63):
            if canopy_mask[y, x]:
                is_edge = any(
                    c.get_alpha(x + dx, y + dy) == 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    # Top-left lit outline uses warm dark amber org[0]; bottom/right uses deep cha[0]
                    below_empty = c.get_alpha(x, y + 1) == 0 or c.get_alpha(x + 1, y) == 0
                    c.px(x, y, cha[0] if below_empty else org[0])

    # Crisp radiant golden fan-leaf highlights right inside top-left cluster crests
    highlight_tufts = [
        (25, 5), (27, 4), (29, 5), (22, 7), (16, 12), (18, 17), (21, 18),
        (8, 23), (10, 24), (29, 19), (31, 19), (38, 17), (49, 22),
    ]
    for hx, hy in highlight_tufts:
        c.px(hx, hy, org[5])
        c.px(hx + 1, hy, aka[7])
        c.px(hx, hy + 1, cha[7])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-tmp-bas — 48x32px (3x2, Class A)
# 손 씻는 용머리 석조 감로수 수반 — Carved granite purification trough fed by a
# bronze dragon-head water spout.
# ---------------------------------------------------------------------------
def make_tmp_bas() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    ibu = R["ibushi"]
    crm = R["cream"]
    mos = R["moss"]
    mid = R["midori"]
    grn = R["green"]
    gls = R["glass"]
    tel = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    kur = R["kuro"]
    wht = R["white"]

    # Ground contact shadow & wet dark splash stone apron
    c.ellipse(23.5, 28.0, 21.0, 3.0, kur[0])
    c.rect(5, 26, 43, 29, kur[1])
    c.px(11, 29, gls[3])  # wet splash sheen on ground stone
    c.px(12, 29, gls[4])
    c.px(26, 29, gls[3])

    # --- Carved Rectangular Granite Purification Trough (석조 수반, x=4..35, y=10..28) ---
    c.rect(4, 10, 35, 28, stn[0])
    c.px(4, 10, None)
    c.px(4, 28, None)

    # 3/4 Thick Chiselled Granite Rim (y=10..20)
    for y in range(11, 21):
        for x in range(5, 35):
            if y <= 12:
                col = crm[5] if x < 24 else stn[5]
            elif y >= 19:
                col = crm[4] if (y == 19 and x < 26) else stn[5]
            elif x <= 7:
                col = stn[6] if x == 5 else stn[5]
            else:
                col = stn[4]
            c.px(x, y, col)
    # Rim ashlar block joints
    c.vline(16, 11, 12, stn[2])
    c.vline(22, 19, 20, stn[2])

    # Crystal-Clear Turquoise/Azure Spring Water Inside Basin (x=8..32, y=12..18)
    c.hline(8, 32, 12, stn[1])  # inner back stone lip above water
    for y in range(13, 19):
        for x in range(8, 33):
            dist = math.hypot((x - 27.0) * 0.85, (y - 15.5) * 1.35)
            if y == 13 or x == 8:
                col = gls[2]  # recessed rim shadow on water
            elif 2.3 <= dist <= 3.2 or 5.2 <= dist <= 6.0:
                col = gls[6] if x < 28 else gls[5]  # concentric water ripple rings!
            elif dist < 2.3:
                col = wht[6] if dist < 1.3 else gls[6]
            elif (x + y) % 4 == 0:
                col = tel[4]
            else:
                col = gls[4] if x < 24 else gls[3]
            c.px(x, y, col)
    c.hline(8, 32, 19, stn[0])  # crisp inner front rim wall line (on y=18..19 boundary)
    c.hline(5, 34, 19, crm[4])  # restore bright top-front granite rim bevel!

    # Front Vertical Carved Granite Wall of Trough (y=21..27, x=5..34)
    c.hline(5, 34, 21, stn[2])
    for y in range(22, 28):
        for x in range(5, 35):
            c.px(x, y, stn[3] if x < 21 else stn[2])
    # Two carved recessed lotus-scroll relief panels on front granite face
    for px0, px1 in ((8, 18), (21, 31)):
        c.rect(px0, 22, px1, 26, ibu[1])
        c.rect(px0 + 1, 23, px1 - 1, 25, stn[3] if px0 < 15 else stn[2])
        # Tiny carved stone lotus motif inside each panel
        mx = (px0 + px1) // 2
        c.px(mx, 23, crm[4])
        c.hline(mx - 1, mx + 1, 24, stn[5])
    # Damp temple moss growing along wet stone corners & base
    for mx, my, mi in (
        (5, 25, 3), (6, 26, 4), (7, 27, 3), (5, 27, 2),
        (19, 27, 3), (20, 27, 2), (32, 27, 2), (33, 26, 3), (34, 27, 1),
    ):
        c.px(mx, my, mos[mi])

    # --- Bamboo Rest & Wooden Dipper Ladle (표주박 국자, left corner x=7..18, y=9..21) ---
    # Two green bamboo poles laid across left side of trough
    for bx in (10, 14):
        c.vline(bx, 10, 21, mid[5])
        c.px(bx, 13, grn[1])  # bamboo node joint
        c.px(bx, 18, grn[1])
    # Wooden purification ladle resting diagonally on the bamboo poles
    c.rect(9, 13, 13, 16, cha[0])
    c.rect(10, 14, 12, 15, gls[5])  # clear water cupped inside ladle!
    c.px(10, 13, cha[7])
    c.px(11, 13, cha[6])
    c.px(10, 16, cha[5])
    c.px(11, 16, cha[5])
    # Slender ladle handle extending up-right
    c.line(13, 13, 17, 10, cha[7])
    c.line(13, 14, 17, 11, cha[4])

    # --- Stepped Rear Granite Water Pillar (x=34..43, y=2..28) ---
    c.rect(35, 6, 43, 28, stn[0])
    for y in range(7, 28):
        for x in range(36, 43):
            col = stn[5] if x < 39 else (stn[4] if x < 41 else stn[2])
            c.px(x, y, col)
    c.vline(36, 7, 26, crm[4])  # sunlit front-left pillar arris
    c.px(36, 26, mos[3])
    c.px(37, 27, mos[2])
    c.px(42, 27, mos[1])

    # Pyramidal Carved Stone Cap on Pillar (x=34..44, y=2..6)
    for y, (lx, rx) in enumerate(((37, 41), (36, 42), (35, 43), (34, 44), (34, 44)), start=2):
        c.px(lx, y, stn[0])
        c.px(rx, y, stn[0])
        for x in range(lx + 1, rx):
            c.px(x, y, crm[5] if x < 39 else stn[3])
    c.hline(37, 41, 2, stn[0])
    c.hline(34, 44, 6, stn[0])
    c.hline(35, 39, 5, crm[5])

    # --- Cast-Bronze Dragon-Head Water Spout (청동 용두 토수구, x=26..36, y=5..13) ---
    # Bronze mounting escutcheon plate on left face of stone pillar
    c.rect(34, 7, 36, 13, kur[0])
    c.vline(35, 8, 12, cha[4])
    # Swept-back golden-bronze dragon horns & verdigris mane
    c.line(31, 7, 35, 5, org[5])
    c.line(32, 8, 35, 6, cha[5])
    c.px(33, 6, mid[4])
    # Sculpted dragon head, fierce golden eye, patinated bronze snout & open jaws
    c.rect(27, 8, 34, 12, kur[0])
    c.hline(28, 33, 8, cha[6])
    c.hline(27, 33, 9, mid[3])  # verdigris bronze ridge
    c.px(28, 9, org[4])         # upturned dragon nose curl
    c.px(27, 8, org[5])
    c.px(31, 8, org[5])         # fierce golden dragon eye!
    c.px(30, 10, cha[5])
    c.px(31, 10, cha[4])
    c.px(32, 10, mid[2])
    # Open mouth cavity & lower bronze jaw
    c.hline(28, 31, 11, kur[0])
    c.hline(29, 33, 12, cha[3])
    c.px(30, 12, org[3])

    # --- Sparkling Arching Stream of Spring Water (감로수 물줄기) ---
    c.px(28, 11, wht[6])
    c.px(27, 11, gls[6])
    c.px(27, 12, wht[6])
    c.px(26, 12, gls[5])
    c.px(27, 13, gls[6])
    c.px(26, 13, wht[6])
    c.px(26, 14, gls[6])
    c.px(27, 14, wht[6])
    c.px(27, 15, wht[6])
    # Tiny bright splash droplets dancing above the water ripples
    c.px(24, 14, wht[6])
    c.px(29, 13, gls[6])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-tmp-flr — 48x48px (3x3, Class C decal)
# 불당 앞 연꽃 양각 원형 석판(바닥) — Walkable pale granite temple courtyard
# stone carved with a blooming lotus medallion.
# ---------------------------------------------------------------------------
def make_tmp_flr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    ibu = R["ibushi"]
    crm = R["cream"]
    kin = R["kinari"]
    mos = R["moss"]
    cha = R["cha"]

    cx, cy = 23.5, 23.5
    rx, ry = 22.0, 21.0  # subtle 3/4 walkable ground foreshortening, zero vertical wall

    for y in range(48):
        for x in range(48):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue

            ang = math.atan2(dy, dx)  # -pi..pi
            # Top-left directional light bevel scalar (+1 at top-left, -1 at bottom-right)
            lit = (-dx * 0.707 - dy * 0.707) / max(r, 0.15)

            if r > 0.945:
                # Flush walkable stone seating seam outline (no cast shadow!)
                col = stn[0] if lit < 0.2 else ibu[1]
            elif r > 0.80:
                # Outer 8-Segment Pale Granite Curb Ring
                # Check radial keystone mortar joints at 22.5 deg + k*45 deg
                deg = (math.degrees(ang) + 360.0) % 360.0
                joint_dist = min( abs(((deg - 22.5 + 22.5) % 45.0) - 22.5), 45.0 )
                # Simpler exact distance to nearest (22.5 + 45*k):
                rem = (deg - 22.5) % 45.0
                j_deg = min(rem, 45.0 - rem)
                if j_deg < 1.9:
                    col = stn[1]
                elif j_deg < 3.4:
                    col = crm[5]
                elif r > 0.90:
                    col = crm[5] if lit > 0.15 else (kin[4] if lit > -0.25 else stn[4])
                else:
                    col = crm[4] if lit > 0.2 else (kin[4] if lit > -0.25 else kin[3])
            elif r > 0.755:
                # Recessed carved circular groove
                col = stn[1] if lit > 0 else stn[2]
            elif r > 0.665:
                # Carved Pearl-Bead Border Channel (연주문 background bed)
                col = ibu[2] if lit > 0 else stn[2]
            elif r > 0.225:
                # --- Blooming 8-Petal Double-Layer Lotus Relief Field (연화문 양각) ---
                deg = (math.degrees(ang) + 360.0) % 360.0

                # Primary 8 petals centered at 0, 45, 90, ...
                p1_rem = deg % 45.0
                p1_d = min(p1_rem, 45.0 - p1_rem) / 22.5  # 0 at petal centerline -> 1 at valley
                # Plump sacred ogee lotus petal profile reaching r=0.66
                t1 = max(0.0, min(1.0, (r - 0.225) / (0.66 - 0.225)))
                # Width swells at mid-petal then tapers to a sharp sacred tip at t1=1.0
                p1_halfw = (1.0 - (t1 ** 1.65)) * (0.82 + 0.35 * math.sin(t1 * math.pi))

                # Secondary 8 interstitial petal tips centered at 22.5 + 45*k
                p2_d = 1.0 - p1_d  # 0 at interstitial centerline -> 1 at primary centerline
                t2 = max(0.0, min(1.0, (r - 0.38) / (0.645 - 0.38)))
                p2_halfw = (1.0 - (t2 ** 1.45)) * 0.68 if r >= 0.38 else -1.0

                if p1_d <= p1_halfw and r <= 0.66:
                    edge_prox = p1_halfw - p1_d
                    # Determine side of petal relative to top-left directional light
                    sector_center = round(deg / 45.0) * 45.0
                    sc_rad = math.radians(sector_center)
                    # Cross product / tangent dot light vector (-0.707, -0.707)
                    side_ang = math.sin(ang - sc_rad)
                    tx, ty = -math.sin(sc_rad), math.cos(sc_rad)
                    tangent_light = (tx * -0.707 + ty * -0.707) * (1.0 if side_ang >= 0 else -1.0)
                    radial_light = math.cos(sc_rad) * -0.707 + math.sin(sc_rad) * -0.707
                    petal_lit = 0.55 * radial_light + 0.55 * tangent_light

                    if edge_prox < 0.11 or r > 0.645:
                        col = stn[1]  # crisp chiselled petal outline groove
                    elif edge_prox < 0.27:
                        # Raised carved outer lip of lotus petal
                        col = crm[6] if petal_lit > 0.1 else (crm[5] if petal_lit > -0.2 else kin[3])
                    elif p1_d < 0.08 and r < 0.60:
                        # Central carved petal vein ridge
                        col = crm[5] if radial_light >= -0.1 else kin[4]
                    else:
                        # Gently dished pale granite petal interior
                        col = crm[4] if petal_lit > 0.15 else (kin[4] if petal_lit > -0.2 else stn[4])
                elif p2_d <= p2_halfw and 0.38 <= r <= 0.645:
                    edge2 = p2_halfw - p2_d
                    if edge2 < 0.13 or r > 0.625:
                        col = stn[1]
                    elif edge2 < 0.32:
                        col = crm[4] if lit > 0 else kin[3]
                    else:
                        col = kin[3] if lit > 0 else stn[3]
                else:
                    # Deep recessed granite spandrel background between petal tips
                    col = stn[2] if lit < 0 else ibu[2]
            else:
                # --- Central Sacred Lotus Seed-Pod Medallion (연방, r <= 0.225) ---
                if r > 0.19:
                    col = stn[1]
                elif r > 0.145:
                    col = crm[6] if lit > 0.1 else (crm[4] if lit > -0.2 else stn[4])
                else:
                    col = crm[4] if lit > 0 else kin[4]

            c.px(x, y, col)

    # Stamp 20 crisp raised 2x2 pale-granite Pearls (연주문) evenly around r_mid = 0.712
    for k in range(20):
        ang = 2.0 * math.pi * k / 20.0
        px = int(round(cx + math.cos(ang) * rx * 0.712))
        py = int(round(cy + math.sin(ang) * ry * 0.712))
        c.px(px, py, crm[6])
        c.px(px + 1, py, crm[4])
        c.px(px, py + 1, kin[4])
        c.px(px + 1, py + 1, stn[2])

    # Stamp 1 central + 6 ring sacred Lotus Seeds (연자) on the central seed-pod
    seed_coords = [(23, 23)] + [
        (int(round(23.5 + math.cos(k * math.pi / 3.0) * 2.3)),
         int(round(23.5 + math.sin(k * math.pi / 3.0) * 2.2)))
        for k in range(6)
    ]
    for sx, sy in seed_coords:
        c.px(sx, sy, cha[6])  # warm weathered mineral-gold granite seed boss
        c.px(sx + 1, sy + 1, stn[2])

    # Tiny weathered courtyard moss flecks in 4 outer stone seam crevices
    for mx, my, mi in ((9, 8, 3), (10, 7, 2), (38, 39, 3), (37, 40, 2), (8, 37, 2), (39, 9, 2)):
        if c.get_alpha(mx, my) == 255:
            c.px(mx, my, mos[mi])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-tmp-pag", 3, 4, "Class A", make_tmp_pag),
    ("mu-w03-tmp-bud", 3, 4, "Class A", make_tmp_bud),
    ("mu-w03-tmp-drum", 3, 3, "Class A", make_tmp_drum),
    ("mu-w03-tmp-inc", 3, 3, "Class A", make_tmp_inc),
    ("mu-w03-tmp-lot", 3, 3, "Class A", make_tmp_lot),
    ("mu-w03-tmp-scr", 3, 3, "Class A", make_tmp_scr),
    ("mu-w03-tmp-don", 2, 2, "Class A", make_tmp_don),
    ("mu-w03-tmp-gink", 4, 4, "Class B", make_tmp_gink),
    ("mu-w03-tmp-bas", 3, 2, "Class A", make_tmp_bas),
    ("mu-w03-tmp-flr", 3, 3, "Class C (decal)", make_tmp_flr),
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
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b05 Shaolin & Ancient Temple (4x QA + 1x | murim-wuxia.json)",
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
        stage_y = y0 + 14 + (256 - sp4.height) // 2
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

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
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
