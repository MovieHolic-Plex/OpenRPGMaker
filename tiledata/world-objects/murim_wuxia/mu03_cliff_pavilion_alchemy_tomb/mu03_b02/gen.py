#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu03_b02.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b02
Title: 연단실·선단 화로·기문둔갑 진법 (10)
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

    def ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, r_in_ratio: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        r2_in = r_in_ratio * r_in_ratio
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if r2_in <= d2 <= 1.0:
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
# 1. mu-w03-alc-furn — 48x64px (3x4, Class A)
# 팔괘 문양 대형 청동 연단로(단약 화로) — Monumental ornate bronze Daoist
# alchemy furnace etched with Bagua symbols and warm embers.
# ---------------------------------------------------------------------------
def make_alc_furn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stn = R["stone"]
    kaw = R["kawara"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    brk = R["brick"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 58.0, 21.0, 4.8, kur[0])
    c.ellipse(23.5, 57.5, 19.0, 3.8, kur[1])

    # --- Octagonal Carved Stone Hearth Plinth (y=51..61, x=4..43) ---
    # 3/4 octagonal top face (y=50..56) + front vertical stone riser (y=57..60)
    for y in range(50, 57):
        cut = max(0, (52 - y) * 2) if y < 52 else max(0, (y - 55) * 2)
        x0, x1 = 5 + cut, 42 - cut
        c.hline(x0, x1, y, kur[1])
        if x1 - x0 >= 4:
            c.hline(x0 + 1, x1 - 1, y, stn[3] if y <= 53 else stn[2])
            if y == 51:
                c.hline(x0 + 2, x1 - 2, y, stn[4])
    # Front stone vertical face (y=56..60)
    for y in range(56, 61):
        cut = 2 if y == 60 else 0
        x0, x1 = 6 + cut, 41 - cut
        c.hline(x0, x1, y, kur[0] if y == 60 else kur[1])
        if y < 60:
            c.hline(x0 + 1, x1 - 1, y, stn[1] if y >= 58 else stn[2])
            # Stone slab joints
            for jx in (14, 23, 33):
                c.px(jx, y, kur[1])
            # Left highlight
            c.hline(x0 + 1, x0 + 6, y, stn[3] if y == 56 else stn[2])

    # Warm ember light cast onto hearth stone top in front of firebox
    c.ellipse(23.5, 54.0, 7.5, 2.2, org[0])
    c.ellipse(23.5, 53.8, 5.0, 1.4, org[1])
    c.hline(21, 26, 54, org[2])

    # --- Three Heavy Bronze Beast-Claw Tripod Legs (left, right, center-front) ---
    # Left leg (x=8..14, y=45..55) & Right leg (x=33..39, y=45..55)
    for lx, is_left in ((8, True), (33, False)):
        c.rect(lx, 46, lx + 6, 54, mid[0])
        c.rect(lx + 1, 47, lx + 5, 53, mid[3] if is_left else mid[2])
        c.vline(lx + 2, 47, 52, mid[5] if is_left else mid[3])
        c.vline(lx + 4, 47, 52, cha[3])
        # Brass beast-knee mask + 3 talons on stone
        c.rect(lx + 1, 47, lx + 4, 49, cha[5] if is_left else cha[4])
        c.px(lx + 2, 47, org[4])
        for tx in (lx, lx + 2, lx + 4):
            c.px(tx + 1, 54, cha[5])
            c.px(tx + 1, 55, mid[0])

    # --- Two Monumental Upturned Bronze Cloud/Dragon Ear Handles (x=2..9, x=38..45, y=24..43) ---
    for side in (-1, 1):
        if side == -1:
            # Left ear handle
            c.rect(2, 26, 8, 41, mid[0])
            c.rect(3, 27, 7, 40, mid[3])
            c.rect(5, 30, 7, 37, None)  # pierced handle window
            c.frame(4, 29, 8, 38, mid[0])
            c.vline(3, 27, 39, cha[6])
            c.hline(3, 7, 27, org[4])
            c.px(2, 25, mid[0])
            c.px(3, 25, org[5])
            c.px(4, 25, cha[5])
            c.vline(4, 28, 39, mid[4])
        else:
            # Right ear handle
            c.rect(39, 26, 45, 41, mid[0])
            c.rect(40, 27, 44, 40, mid[2])
            c.rect(40, 30, 42, 37, None)
            c.frame(39, 29, 43, 38, mid[0])
            c.vline(43, 27, 39, mid[3])
            c.vline(44, 28, 39, cha[3])
            c.hline(40, 44, 27, cha[5])
            c.px(45, 25, mid[0])
            c.px(44, 25, cha[5])
            c.px(43, 25, mid[3])

    # --- Main Bulging Bronze Cauldron Belly (y=29..51, cx=23.5) ---
    for y in range(29, 52):
        t = (y - 29) / 22.0  # 0..1
        # Wide belly curve peaking around y=40
        half_w = int(round(13.5 + 3.5 * math.sin(t * math.pi)))
        x0, x1 = 24 - half_w, 23 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 51:
                c.px(x, y, mid[0])
                continue
            # Cylindrical top-left directional bronze + verdigris shading
            nx = (x - 23.5) / max(half_w, 1)
            if nx < -0.62:
                col = mid[3]
            elif nx < -0.25:
                col = mid[5] if y < 38 else mid[4]
            elif nx < 0.15:
                col = mos[3] if (x + y) % 5 == 0 else mid[3]
            elif nx < 0.55:
                col = mid[2]
            elif nx < 0.82:
                col = mid[1]
            else:
                col = mid[2]  # subtle rim bounce
            c.px(x, y, col)

    # Golden-brass decorative molding bands around belly (y=30..31, y=38..39, y=49..50)
    for by in (30, 38, 49):
        for x in range(9, 39):
            if c.get_alpha(x, by) == 255 and c.get_alpha(x - 1, by) == 255 and c.get_alpha(x + 1, by) == 255:
                nx = (x - 23.5) / 15.0
                if nx < -0.35:
                    c.px(x, by, org[5])
                    c.px(x, by + 1, cha[5])
                elif nx < 0.25:
                    c.px(x, by, cha[6])
                    c.px(x, by + 1, cha[4])
                else:
                    c.px(x, by, cha[4])
                    c.px(x, by + 1, cha[2])

    # --- Etched Bagua Trigram Panels around Upper Belly Band (y=32..37) ---
    # Left trigram (Li ☲: x=12..15), Center-left (Qian ☰: x=17..20),
    # Center Taiji boss (x=22..25), Center-right (Kan ☵: x=27..30), Right (Kun ☷: x=32..35)
    trigram_panels = [
        (12, (1, 0, 1), org[4]),
        (17, (1, 1, 1), org[5]),
        (27, (0, 1, 0), cha[6]),
        (32, (0, 0, 0), cha[5]),
    ]
    for tx0, bars, bcol in trigram_panels:
        for bi, solid in enumerate(bars):
            yy = 33 + bi * 2
            if yy <= 37:
                for dx in range(4):
                    if not solid and dx in (1, 2):
                        c.px(tx0 + dx, yy, mid[1])
                    else:
                        c.px(tx0 + dx, yy, bcol)
    # Center raised golden Taiji emblem (x=22..25, y=33..36)
    c.rect(22, 33, 25, 36, cha[2])
    c.px(22, 33, org[5])
    c.px(23, 33, org[5])
    c.px(22, 34, org[4])
    c.px(23, 34, tel[5])  # spirit jade yin-yang core dot
    c.px(24, 35, org[4])
    c.px(25, 35, cha[5])
    c.px(24, 36, cha[5])

    # --- Front Arched Firebox & Roaring Alchemy Embers (x=17..30, y=40..50) ---
    c.rect(17, 41, 30, 50, cha[1])
    c.hline(18, 29, 40, cha[1])
    # Brass arch frame
    c.hline(18, 29, 40, org[4])
    c.vline(17, 41, 49, org[4])
    c.vline(30, 41, 49, cha[4])
    c.hline(17, 30, 50, cha[3])
    # Glowing fire core inside firebox (x=18..29, y=41..49)
    c.rect(18, 41, 29, 49, org[1])
    c.rect(19, 42, 28, 49, brk[3])
    c.ellipse(23.5, 46.5, 4.8, 3.2, org[3])
    c.ellipse(23.5, 46.8, 3.5, 2.3, org[4])
    c.ellipse(23.5, 47.0, 2.2, 1.5, org[5])
    c.px(23, 47, wht[6])
    c.px(24, 47, wht[6])
    c.px(22, 45, org[5])
    c.px(25, 45, aka[7])
    # Vertical dark-bronze grate bars across the fire opening
    for gx in (20, 23, 26):
        c.vline(gx, 42, 49, cha[0])
        c.px(gx, 45, cha[2])

    # Glowing side ember vents (x=11..13, x=34..36, y=43..46)
    for vx in (11, 34):
        c.rect(vx, 43, vx + 2, 46, cha[0])
        c.vline(vx + 1, 44, 45, org[4])
        c.px(vx + 1, 44, org[5])

    # Center-front short stabilizer claw foot under firebox (x=21..26, y=51..55)
    c.rect(21, 51, 26, 54, mid[0])
    c.rect(22, 51, 25, 53, cha[4])
    c.hline(22, 25, 52, org[4])

    # --- 3/4 Constricted Neck & Broad Rim Collar (Top Plane Visible! y=19..29) ---
    # Neck cylinder (x=12..35, y=24..29)
    c.rect(12, 24, 35, 29, mid[0])
    for y in range(25, 29):
        for x in range(13, 35):
            nx = (x - 23.5) / 11.0
            c.px(x, y, mid[4] if nx < -0.3 else (mid[3] if nx < 0.25 else mid[1]))
    # Flared 3/4 elliptical bronze mouth rim (cx=23.5, cy=22.5, rx=14.5, ry=4.5)
    c.ellipse(23.5, 23.0, 14.8, 4.6, mid[0])
    c.ellipse(23.5, 22.5, 13.8, 3.8, cha[5])
    c.ellipse(23.5, 22.2, 12.6, 3.0, org[4])
    # Top-left bright specular arc on 3/4 rim plane
    for x in range(13, 25):
        c.px(x, 20, org[5])
    c.ellipse(23.5, 22.3, 10.5, 2.3, mid[2])

    # --- Tiered Domed Lotus/Bagua Alchemy Lid (y=8..22) ---
    for y in range(10, 23):
        t = (22 - y) / 12.0  # 0 at base, 1 at crown
        rx = 11.2 * math.sqrt(max(0.08, 1.0 - t * t * 0.82))
        x0, x1 = int(round(23.5 - rx)), int(round(23.5 + rx))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 10:
                c.px(x, y, mid[0])
            else:
                nx = (x - 23.5) / max(rx, 1.0)
                if y in (14, 19):
                    col = org[5] if nx < -0.2 else (cha[6] if nx < 0.3 else cha[3])
                else:
                    col = mid[5] if nx < -0.35 else (mid[4] if nx < 0.1 else (mid[2] if nx < 0.55 else mid[1]))
                c.px(x, y, col)

    # Glowing jade-gold alchemy vapor slits in lid (y=16..17) + rising spirit wisps
    for sx in (17, 21, 26, 30):
        c.px(sx, 16, mid[0])
        c.px(sx, 17, tel[5])
        c.px(sx, 15, tel[4])
    # Ethereal jade elixir vapor wisps rising left & right of finial (y=2..9)
    for wx, wy, wcol in (
        (15, 11, tel[4]), (14, 9, tel[5]), (15, 7, gls[6]), (14, 5, gls[5]),
        (32, 11, tel[4]), (33, 9, tel[5]), (32, 7, gls[6]), (33, 5, tel[4]),
    ):
        c.px(wx, wy, wcol)

    # Ornate Gourd-Lotus Finial Knob at Crown of Lid (x=20..27, y=2..10)
    c.rect(20, 8, 27, 10, mid[0])
    c.hline(21, 26, 9, org[4])
    c.ellipse(23.5, 6.0, 2.8, 2.6, mid[0])
    c.ellipse(23.5, 6.0, 1.9, 1.8, org[4])
    c.px(23, 5, org[5])
    c.px(23, 3, mid[0])
    c.px(24, 3, mid[0])
    c.px(23, 4, org[5])
    c.px(24, 4, cha[5])
    c.px(23, 2, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-alc-shelf — 48x48px (3x3, Class A)
# 영초·천년설삼·단약병 4단 약재장 — Lacquered alchemist rack glowing faintly
# with jade vials, lotus roots, and rare herbs.
# ---------------------------------------------------------------------------
def make_alc_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    tel = R["teal"]
    fol = R["foliage"]
    gls = R["glass"]
    blu = R["blue"]
    crm = R["cream"]
    wht = R["white"]
    ced = R["cedar"]

    # Ground contact shadow
    c.ellipse(23.5, 45.0, 21.5, 2.4, kur[0])
    c.hline(4, 43, 45, kur[0])
    c.hline(5, 42, 46, kur[1])

    # --- 3/4 Top Roof Board of Cabinet (x=3..44, y=3..9) ---
    # Distinct 3/4 top surface (y=3..7) + crimson-lacquered front molding (y=8..9)
    c.rect(4, 3, 43, 9, dwd[0])
    c.rect(5, 4, 42, 7, flw[3])
    c.hline(5, 42, 4, flw[5])  # top-left bright wood bevel
    c.hline(5, 42, 5, flw[4])
    # Upturned Chinese cabinet roof wing tips
    for wx in (3, 44):
        c.px(wx, 3, dwd[0])
        c.px(wx, 4, mpl[3])
        c.px(wx, 5, dwd[0])
    # Front cornice edge in deep crimson lacquer + brass center clasp
    c.hline(4, 43, 8, mpl[3])
    c.hline(4, 43, 9, dwd[0])
    c.rect(22, 8, 25, 9, org[4])
    c.px(23, 8, org[5])

    # Small items resting on top plane of cabinet (scroll tube + tiny jade gourd)
    c.rect(9, 2, 17, 5, dwd[0])
    c.hline(10, 16, 3, cha[7])
    c.hline(10, 16, 4, cha[5])
    c.px(13, 3, red[3])  # red ribbon around scroll
    c.rect(34, 1, 38, 5, tel[0])
    c.rect(35, 2, 37, 4, tel[4])
    c.px(35, 2, wht[6])
    c.px(36, 1, red[3])

    # --- Cabinet Backboard & Side Uprights (x=4..43, y=9..43) ---
    c.rect(4, 9, 43, 43, dwd[0])
    # Dark recessed interior backboard (y=10..33)
    c.rect(7, 10, 40, 33, dwd[1])
    # Subtle vertical plank seams on backboard
    for bx in (15, 23, 32):
        c.vline(bx, 10, 33, dwd[0])

    # Left & Right Lacquered Vertical Posts (x=4..6 and x=41..43)
    for px0, is_left in ((4, True), (41, False)):
        c.vline(px0, 9, 45, dwd[0])
        c.vline(px0 + 1, 10, 44, mpl[3] if is_left else mpl[2])
        c.vline(px0 + 2, 10, 44, dwd[3] if is_left else dwd[2])
        # Carved foot at y=43..45
        c.rect(px0, 43, px0 + 3 if is_left else px0 + 2, 45, dwd[0])
        c.px(px0 + 1, 44, mpl[2])

    # Center vertical divider post for shelves (x=23..24, y=10..33)
    c.vline(23, 10, 33, flw[2])
    c.vline(24, 10, 33, dwd[1])

    # --- Three Open Shelf Planks (3/4 visible shelf floor + front edge) ---
    # Tier 1 floor: y=16..17 | Tier 2 floor: y=24..25 | Tier 3 floor: y=32..33
    for sy in (16, 24, 32):
        c.hline(7, 40, sy, flw[3])      # 3/4 shelf top surface strip
        c.hline(7, 40, sy + 1, mpl[2])  # crimson lacquered shelf front edge
        c.px(23, sy + 1, org[4])        # brass joint stud

    # --- TIER 1 (y=10..15): Luminous Jade & Cobalt Elixir Vials ---
    # Left bay (x=8..22): 3 glowing celadon-jade pill bottles with red cloth stoppers
    for vx, vh in ((9, 5), (14, 6), (19, 5)):
        y_top = 16 - vh
        c.rect(vx, y_top, vx + 3, 15, tel[0])
        c.rect(vx + 1, y_top + 1, vx + 2, 15, tel[4])
        c.px(vx + 1, y_top + 1, wht[6])
        c.px(vx + 1, y_top + 2, tel[5])
        c.hline(vx + 1, vx + 2, y_top, red[3])  # cinnabar stopper
    # Right bay (x=26..39): wide porcelain elixir jar + 2 blue-and-white bottles
    c.rect(26, 11, 31, 15, tel[0])
    c.rect(27, 12, 30, 15, gls[5])
    c.px(27, 12, wht[6])
    c.px(28, 13, red[3])  # red diamond label
    c.px(29, 13, org[5])
    c.hline(27, 30, 11, red[3])
    for bx in (33, 37):
        c.rect(bx, 11, bx + 2, 15, blu[0])
        c.px(bx + 1, 12, wht[5])
        c.px(bx + 1, 13, blu[4])
        c.px(bx + 1, 14, wht[4])
        c.px(bx + 1, 11, org[4])

    # --- TIER 2 (y=18..23): Thousand-Year Snow Ginseng (천년설삼) & Spirit Fungi ---
    # Left bay: Glowing glass/jade specimen cylinder with pale golden-white Snow Ginseng root
    c.rect(8, 18, 14, 23, tel[1])
    c.rect(9, 19, 13, 23, tel[3])
    c.hline(9, 13, 18, cha[5])  # brass cap
    # Forked white-gold ginseng root floating inside
    c.px(11, 19, wht[6])
    c.px(11, 20, cha[7])
    c.px(10, 21, wht[6])
    c.px(12, 21, cha[7])
    c.px(10, 22, cha[6])
    c.px(12, 22, wht[5])
    # Beside it: crimson Ganoderma lucidum (영지버섯) on jade tray (x=16..21)
    c.hline(16, 21, 23, tel[4])
    c.ellipse(18.5, 20.5, 2.6, 1.6, red[1])
    c.ellipse(18.5, 20.3, 1.9, 1.1, red[3])
    c.px(17, 20, org[5])
    c.px(18, 22, cha[5])
    c.px(19, 22, cha[4])
    # Right bay (x=26..39): 2 radiant jade spirit gourds + golden pill box
    for gx in (26, 31):
        c.rect(gx, 19, gx + 3, 23, fol[0])
        c.rect(gx + 1, 21, gx + 2, 23, fol[5])
        c.px(gx + 1, 19, fol[6])
        c.px(gx + 1, 20, red[3])  # waist cord
        c.px(gx + 1, 18, org[5])
    c.rect(35, 20, 39, 23, dwd[0])
    c.rect(36, 21, 38, 22, org[4])
    c.px(36, 21, org[5])

    # --- TIER 3 (y=26..31): Rare Spirit Herbs (영초) & Segmented Lotus Roots (연근) ---
    # Left bay: Green glowing spirit-herb bundles tied with red string (x=8..21)
    for hx in (8, 13, 18):
        c.rect(hx, 27, hx + 3, 31, fol[1])
        c.px(hx + 1, 27, fol[6])
        c.px(hx + 2, 27, fol[5])
        c.px(hx + 1, 28, fol[5])
        c.px(hx + 2, 28, fol[4])
        c.hline(hx + 1, hx + 2, 29, red[3])
        c.px(hx + 1, 30, fol[4])
        c.px(hx + 2, 30, fol[3])
    # Right bay: Pale segmented lotus roots (x=26..34) + amber medicine jar (x=36..39)
    # 3 plump cream-tan lotus root segments linked together
    for lx in (26, 29, 32):
        c.rect(lx, 29, lx + 2, 31, ced[1])
        c.px(lx + 1, 29, crm[5])
        c.px(lx + 1, 30, ced[5])
        c.px(lx, 30, ced[4])
    c.px(28, 30, dwd[0])
    c.px(31, 30, dwd[0])
    # Amber jar
    c.rect(36, 27, 39, 31, cha[1])
    c.rect(37, 28, 38, 30, org[4])
    c.px(37, 28, org[5])
    c.hline(37, 38, 27, red[3])

    # --- TIER 4 (y=34..43): 3x2 Apothecary Herb Drawer Chest (약재 서랍) ---
    c.rect(7, 34, 40, 42, dwd[1])
    col_bounds = [(7, 17), (19, 28), (30, 40)]
    row_bounds = [(34, 37), (39, 42)]
    for ry0, ry1 in row_bounds:
        for cx0, cx1 in col_bounds:
            c.rect(cx0, ry0, cx1, ry1, dwd[0])
            c.rect(cx0 + 1, ry0 + 1, cx1 - 1, ry1 - 1, flw[2])
            c.hline(cx0 + 1, cx1 - 1, ry0 + 1, flw[3])
            mid_x = (cx0 + cx1) // 2
            # Small white herb name label + golden brass ring pull
            c.px(cx0 + 2, ry0 + 1, crm[5])
            c.px(cx0 + 3, ry0 + 1, crm[4])
            c.px(mid_x, ry0 + 2, org[5])
            c.px(mid_x + 1, ry0 + 2, cha[5])

    # Bottom carved apron rail (y=43) with center cloud cutout
    c.hline(6, 41, 43, mpl[2])
    c.hline(6, 41, 44, dwd[0])
    c.hline(16, 31, 44, None)

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-alc-tbl — 48x32px (3x2, Class A)
# 연단 배합 저울·막자사발·비방서 탁자 — Wooden Daoist alchemy desk cluttered
# with mortar, cinnabar powder, and brass scales.
# ---------------------------------------------------------------------------
def make_alc_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    mpl = R["maple"]
    stn = R["stone"]
    tel = R["teal"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    blu = R["blue"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.5, kur[0])
    c.hline(5, 42, 29, kur[1])

    # --- Four Table Legs & Lower Stretcher Shelf (y=18..29) ---
    # Back inner legs (slightly recessed: x=8..10, x=37..39)
    for bx in (8, 37):
        c.rect(bx, 19, bx + 2, 26, dwd[0])
        c.vline(bx + 1, 20, 25, dwd[2])

    # Lower wooden storage stretcher shelf (x=7..40, y=23..25)
    c.rect(7, 23, 40, 25, dwd[0])
    c.hline(8, 39, 24, flw[2])
    # Under-shelf ceramic cinnabar jar & herb basket
    c.rect(13, 20, 17, 24, cha[1])
    c.rect(14, 21, 16, 23, brk[4])
    c.px(14, 21, brk[5])
    c.rect(30, 21, 35, 24, dwd[0])
    c.rect(31, 22, 34, 23, cha[5])

    # Front carved legs (x=4..7 and x=40..43, y=18..29)
    for lx, is_left in ((4, True), (40, False)):
        c.rect(lx, 18, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 19, 28, flw[3] if is_left else flw[2])
        c.vline(lx + 2, 19, 28, flw[1])
        c.px(lx + 1, 28, cha[5])  # brass foot ferrule

    # --- Front Table Apron & Drawer (x=4..43, y=17..20) ---
    c.rect(4, 17, 43, 20, dwd[0])
    c.hline(5, 42, 18, mpl[2])
    c.hline(5, 42, 19, dwd[2])
    # Center alchemy drawer face (x=17..30, y=17..20)
    c.frame(17, 17, 30, 20, dwd[0])
    c.hline(18, 29, 18, flw[2])
    c.hline(18, 29, 19, flw[1])
    c.px(23, 18, org[5])
    c.px(24, 18, org[4])

    # --- Broad 3/4 Rectangular Tabletop (x=2..45, y=6..17) ---
    c.rect(2, 6, 45, 17, dwd[0])
    # Outer mitered hardwood frame
    c.rect(3, 7, 44, 16, flw[3])
    c.hline(3, 44, 7, flw[5])   # top-left bright bevel highlight
    c.vline(3, 7, 16, flw[4])
    c.hline(3, 44, 16, mpl[3])  # front lip bevel
    # Inner recessed tabletop field (x=5..42, y=8..15)
    c.rect(5, 8, 42, 15, flw[2])
    for gy in (10, 13):
        c.hline(6, 41, gy, flw[3])

    # --- LEFT APPARATUS: Stone/Jade Mortar & Pestle + Cinnabar Dish (x=6..17) ---
    # White porcelain saucer with heaped bright vermilion cinnabar powder (x=13..17, y=12..15)
    c.ellipse(15.0, 13.8, 2.6, 1.5, stn[2])
    c.ellipse(15.0, 13.6, 2.0, 1.1, wht[5])
    c.px(14, 13, red[3])
    c.px(15, 13, red[4])
    c.px(16, 13, brk[4])
    c.px(15, 12, red[3])

    # Heavy carved dark-jade/stone mortar (막자사발, x=6..13, y=8..14)
    c.ellipse(9.5, 12.0, 3.8, 2.4, kur[1])
    c.ellipse(9.5, 11.5, 3.2, 2.0, stn[3])
    c.ellipse(9.5, 10.0, 3.6, 1.8, kur[1])
    c.ellipse(9.5, 10.0, 2.7, 1.2, red[2])  # crushed cinnabar inside bowl
    c.px(9, 10, red[4])
    c.px(10, 10, org[4])
    c.hline(7, 10, 11, stn[5])  # rim highlight
    # Stone pestle leaning up-right out of mortar (x=10..13, y=6..10)
    c.line(10, 10, 13, 6, kur[1])
    c.line(9, 10, 12, 6, stn[5])
    c.px(12, 6, wht[5])

    # --- CENTER APPARATUS: Precision Brass Balance Scale (황동 저울, x=18..30, y=1..15) ---
    # Brass base foot on tabletop (x=21..26, y=12..15)
    c.rect(21, 13, 26, 15, cha[1])
    c.hline(22, 25, 13, org[4])
    c.hline(22, 25, 14, cha[5])
    # Vertical brass pillar rising above table (x=23..24, y=2..13)
    c.vline(23, 2, 13, org[5])
    c.vline(24, 2, 13, cha[3])
    c.px(23, 1, org[5])
    c.px(24, 1, cha[4])
    # Horizontal balance beam (x=18..29, y=4)
    c.hline(18, 29, 4, org[5])
    c.hline(19, 28, 5, cha[3])
    c.px(18, 3, org[4])
    c.px(29, 3, org[4])
    # Left & Right suspended scale pans with fine cords
    for px_c, powder_col in ((19, wht[6]), (28, red[3])):
        c.vline(px_c - 1, 5, 9, cha[4])
        c.vline(px_c + 1, 5, 9, cha[3])
        # Brass pan dish (y=10..11)
        c.hline(px_c - 2, px_c + 2, 10, cha[1])
        c.hline(px_c - 1, px_c + 1, 10, org[5])
        c.hline(px_c - 1, px_c + 1, 11, cha[5])
        # Measured alchemy ingredient mound in pan
        c.px(px_c, 9, powder_col)
        c.px(px_c - 1, 9, powder_col)

    # --- RIGHT APPARATUS: Open Secret Recipe Manual (비방서) & Jade Vial (x=31..43) ---
    # Open thread-bound book at 3/4 angle (x=31..41, y=9..15)
    c.rect(31, 9, 41, 15, blu[0])  # indigo silk cover border
    # Left & right cream paper pages
    c.rect(32, 9, 35, 14, crm[5])
    c.rect(37, 9, 40, 14, crm[4])
    c.vline(36, 9, 14, cha[3])  # center spine crease
    # Tiny vertical columns of ink script + red alchemist seal stamp
    for py in (10, 12, 13):
        c.px(33, py, kur[2])
        c.px(34, py, kur[2])
        c.px(38, py, kur[2])
    c.px(39, 12, red[3])
    c.px(39, 13, red[4])  # vermilion seal

    # Glowing jade pill bottle at back-right corner (x=40..43, y=5..9)
    c.rect(40, 5, 43, 9, tel[0])
    c.rect(41, 6, 42, 8, tel[5])
    c.px(41, 6, wht[6])
    c.hline(41, 42, 5, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-alc-pill — 32x48px (2x3, Class A)
# 부적 붙인 청동 진법 기둥(진기석) — Tall carved stone formation pillar
# wrapped in yellow talisman strips glowing pale jade.
# ---------------------------------------------------------------------------
def make_alc_pill() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    kaw = R["kawara"]
    stn = R["stone"]
    mid = R["midori"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    tel = R["teal"]
    fol = R["foliage"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 12.5, 2.8, kur[0])
    c.ellipse(15.5, 44.0, 10.5, 2.0, kur[1])

    # --- Octagonal Carved Stone & Bronze Formation Base (x=5..26, y=35..45) ---
    # 3/4 upper pedestal ledge (y=35..39)
    for y in range(35, 40):
        cut = 2 if y in (35, 39) else 1
        c.hline(5 + cut, 26 - cut, y, kur[0])
        c.hline(6 + cut, 25 - cut, y, kaw[4] if y <= 37 else kaw[3])
    c.hline(8, 18, 36, kaw[6])  # top-left stone bevel highlight

    # Front vertical plinth blocks (y=39..44) with glowing jade qi groove
    for y in range(39, 45):
        cut = 2 if y == 44 else 0
        c.hline(5 + cut, 26 - cut, y, kur[0])
        if y < 44:
            for x in range(6, 26):
                col = kaw[3] if x < 12 else (kaw[2] if x < 20 else kaw[1])
                c.px(x, y, col)
    # Glowing jade spirit-channel carved into front plinth + bronze corner claws
    c.rect(13, 40, 18, 42, tel[1])
    c.hline(14, 17, 41, tel[5])
    c.px(15, 41, wht[6])
    for bx in (6, 23):
        c.rect(bx, 41, bx + 2, 44, mid[0])
        c.px(bx + 1, 42, cha[5])
        c.px(bx + 1, 43, org[4])

    # --- Main Octagonal Carved Stone Shaft (x=8..23, y=11..36) ---
    for y in range(11, 36):
        c.px(8, y, kur[0])
        c.px(23, y, kur[0])
        # Left lit facet (x=9..11)
        for x in range(9, 12):
            c.px(x, y, kaw[5] if x == 9 else kaw[4])
        # Front main facet (x=12..19)
        for x in range(12, 20):
            c.px(x, y, kaw[3] if x < 16 else kaw[2])
        # Right shadow facet (x=20..22)
        for x in range(20, 23):
            c.px(x, y, kaw[1] if x < 22 else kur[1])

    # Deeply Chiseled Glowing Pale-Jade Qi Formation Runes up Center Facet (x=14..17, y=15..32)
    c.rect(14, 15, 17, 32, tel[0])
    # Intricate vertical Daoist formation circuit glowing teal -> celadon white
    rune_rows = [
        (16, (1, 1)),
        (17, (1, 0)),
        (18, (1, 1)),
        (20, (0, 1)),
        (21, (1, 1)),
        (22, (1, 0)),
        (24, (1, 1)),
        (25, (0, 1)),
        (26, (1, 1)),
        (28, (1, 0)),
        (29, (1, 1)),
        (31, (1, 1)),
    ]
    for ry, (l_on, r_on) in rune_rows:
        if l_on:
            c.px(15, ry, tel[5] if ry % 3 == 0 else tel[4])
        if r_on:
            c.px(16, ry, gls[6] if ry % 4 == 0 else tel[4])
    # Side jade rune dots on left/right facets
    for sy in (17, 22, 27):
        c.px(10, sy, tel[5])
        c.px(21, sy, tel[3])

    # --- Patinated Bronze Locking Bands (y=12..14 and y=33..35) ---
    for by in (12, 33):
        c.rect(7, by, 24, by + 2, mid[0])
        for x in range(8, 24):
            nx = (x - 15.5) / 8.0
            c.px(x, by, org[5] if nx < -0.3 else (cha[6] if nx < 0.25 else cha[3]))
            c.px(x, by + 1, mid[4] if nx < -0.2 else (mid[3] if nx < 0.3 else mid[1]))

    # --- Cinnabar Binding Cord & Hanging Yellow Talisman Strips (부적) ---
    # Taut crimson cord tied twice around upper-mid shaft (y=19..20)
    c.hline(7, 24, 19, red[1])
    c.hline(8, 23, 19, red[3])
    c.hline(8, 23, 20, red[2])
    c.px(10, 19, red[4])
    c.px(19, 19, red[4])

    # Left-front hanging yellow talisman strip (x=9..12, y=20..30)
    c.rect(9, 20, 12, 30, cha[2])
    c.rect(10, 20, 11, 29, org[5])
    for ty in (21, 23, 25, 27):
        c.px(10 if ty % 4 == 1 else 11, ty, red[3])
    c.px(10, 28, red[2])

    # Right-front angled yellow talisman strip (x=18..21, y=20..28)
    c.rect(18, 20, 21, 28, cha[2])
    c.rect(19, 20, 20, 27, cha[7])
    c.px(19, 20, org[5])
    for ty in (21, 23, 25):
        c.px(19, ty, red[3])
        if ty == 23:
            c.px(20, ty + 1, red[2])

    # Side fluttering talisman tag sticking out on left (x=5..8, y=20..25)
    c.rect(5, 21, 8, 25, cha[2])
    c.rect(6, 21, 7, 24, org[4])
    c.px(6, 22, red[3])
    c.px(7, 23, red[3])

    # --- 3/4 Bronze-and-Stone Lotus Capital & Glowing Spirit Jade Orb (y=1..11) ---
    # 3/4 flared stone & bronze lotus crown (x=6..25, y=6..11)
    c.rect(6, 7, 25, 11, kur[0])
    c.hline(7, 24, 8, kaw[5])
    c.hline(7, 24, 9, kaw[3])
    c.hline(8, 23, 10, mid[3])
    # Bronze lotus prongs cradling top orb
    for px_p in (8, 12, 19, 23):
        c.vline(px_p, 5, 8, mid[0])
        c.px(px_p, 5, org[5] if px_p < 16 else cha[5])
        c.px(px_p, 6, cha[5])

    # Luminous Spirit Jade Qi Orb nestled in crown (cx=15.5, cy=5.0, r=3.5)
    c.ellipse(15.5, 5.0, 3.8, 3.4, tel[0])
    c.ellipse(15.5, 5.0, 2.9, 2.5, tel[4])
    c.ellipse(14.8, 4.3, 1.7, 1.4, tel[5])
    c.px(14, 3, wht[6])
    c.px(15, 3, wht[6])
    c.px(14, 4, gls[6])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-alc-comp — 32x32px (2x2, Class A)
# 대형 황동 나경(풍수·기문 나침반) 받침대 — Ornate rotating brass geomancer
# Luopan compass mounted on a carved rosewood pedestal.
# ---------------------------------------------------------------------------
def make_alc_comp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    mpl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 12.0, 2.5, kur[0])
    c.hline(6, 25, 29, kur[1])

    # --- Carved Rosewood Quad-Foot Pedestal Base (y=19..29) ---
    # 4 splayed cabriole legs + stepped base plinth
    c.rect(6, 24, 25, 28, dwd[0])
    c.hline(7, 24, 25, mpl[2])
    c.hline(7, 24, 26, dwd[2])
    # Left & right carved claw feet
    for fx, is_left in ((5, True), (23, False)):
        c.rect(fx, 25, fx + 3, 29, dwd[0])
        c.rect(fx + 1, 26, fx + 2, 28, mpl[3] if is_left else mpl[1])
        c.px(fx + 1, 28, org[4])
    # Turned central rosewood & brass column (x=11..20, y=19..25)
    c.rect(11, 19, 20, 25, dwd[0])
    c.hline(12, 19, 20, org[4])  # brass swivel ring
    c.px(13, 20, org[5])
    for y in range(21, 25):
        c.px(12, y, mpl[3])
        c.px(13, y, flw[3])
        c.px(14, y, mpl[2])
        c.px(15, y, mpl[2])
        c.px(16, y, dwd[3])
        c.px(17, y, dwd[2])
        c.px(18, y, dwd[1])
        c.px(19, y, dwd[1])

    # --- 3/4 Foreshortened Square Rosewood Earth-Plate (지반, x=3..28, y=4..20) ---
    # Tapered 3/4 trapezoid top plate (y=4..16) + thick front edge (y=17..20)
    for y in range(4, 17):
        inset = (16 - y) // 5  # subtle 3/4 perspective convergence toward back
        x0, x1 = 3 + inset, 28 - inset
        c.hline(x0, x1, y, dwd[0])
        if y == 4:
            continue
        for x in range(x0 + 1, x1):
            col = mpl[3] if (x < 10 or y == 5) else (mpl[2] if x < 21 else dwd[2])
            c.px(x, y, col)
    # Front vertical thickness of Earth-Plate (x=3..28, y=17..20)
    c.rect(3, 17, 28, 20, dwd[0])
    c.hline(4, 27, 17, flw[4])  # crisp front lip highlight
    c.hline(4, 27, 18, mpl[2])
    c.hline(4, 27, 19, dwd[2])

    # Ornate golden-brass corner brackets on all 4 corners of Earth-Plate
    for bx, by in ((5, 5), (24, 5), (4, 15), (25, 15)):
        c.rect(bx, by, bx + 2, by + 1, org[4])
        c.px(bx, by, org[5])
    # Front apron brass corner clasps
    c.rect(4, 17, 6, 19, org[4])
    c.px(4, 17, org[5])
    c.rect(25, 17, 27, 19, cha[5])

    # --- Rotating Circular Brass Heaven-Plate (천반, cx=15.5, cy=10.5, rx=9.6, ry=5.6) ---
    cx, cy, rx, ry = 15.5, 10.5, 9.6, 5.6
    for y in range(4, 17):
        for x in range(5, 27):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if d > 1.02:
                continue
            if d > 0.90:
                col = cha[1]  # crisp recessed ring groove
            elif d > 0.72:
                # Outer 24-Mountain feng-shui ring in burnished golden brass
                col = org[5] if (dx + dy) < -0.35 else (cha[7] if (dx + dy) < 0.25 else cha[5])
                # Radial division ticks
                ang = int(round(math.atan2(dy, dx) * 12 / math.pi))
                if ang % 3 == 0:
                    col = cha[2]
            elif d > 0.62:
                col = cha[2]  # concentric ring divider
            elif d > 0.36:
                # Inner Bagua ring
                col = org[4] if (dx + dy) < 0.0 else cha[6]
                if abs(dx) < 0.12 or abs(dy) < 0.14:
                    col = red[3]  # cardinal cinnabar markings
            elif d > 0.26:
                col = cha[1]  # rim of central Heaven Pool
            else:
                # Central Heaven Pool (천지): polished pale jade-white enamel disk
                col = wht[5] if dx < 0 else tel[5]
            c.px(x, y, col)

    # South-pointing magnetic needle inside central Heaven Pool (cx=15..16, cy=10..11)
    c.px(15, 10, red[3])
    c.px(16, 11, red[4])
    c.px(15, 11, org[5])
    c.px(16, 10, wht[6])

    # Crisp red silk alignment threads (십자 천심선) stretched across plate N-S and E-W
    # Keep tiny gaps around needle so needle pops
    for x in (6, 7, 24, 25):
        c.px(x, 10, red[3])
    c.px(15, 5, red[3])
    c.px(16, 16, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-alc-tali — 48x32px (3x2, Class A)
# 노란 부적·주사(붉은 먹) 그리는 서안 — Daoist talisman drafting desk spread
# with yellow paper strips, cinnabar ink, and brush.
# ---------------------------------------------------------------------------
def make_alc_tali() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    mpl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    brk = R["brick"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 22.0, 2.4, kur[0])
    c.hline(4, 43, 29, kur[1])

    # --- Rolled-End Daoist Writing Desk Legs (권서안, left x=4..8, right x=39..43) ---
    for lx, is_left in ((4, True), (39, False)):
        c.rect(lx, 18, lx + 4, 29, dwd[0])
        c.rect(lx + 1, 19, lx + 3, 28, mpl[2] if is_left else mpl[1])
        # Pierced cloud cutout window in side panel leg
        c.vline(lx + 2, 22, 25, dwd[0])
        c.hline(lx, lx + 4, 28, dwd[0])
        c.hline(lx + 1, lx + 3, 27, flw[3] if is_left else flw[2])

    # Carved Front Apron with Golden Fretwork Scroll (x=8..39, y=18..21)
    c.rect(8, 18, 39, 21, dwd[0])
    c.hline(9, 38, 19, mpl[2])
    c.hline(9, 38, 20, dwd[2])
    for gx in (13, 17, 30, 34):
        c.px(gx, 19, org[4])
        c.px(gx + 1, 19, cha[5])

    # --- 3/4 Rosewood Desk Surface + Rolled Scroll Wing Ends (y=6..18) ---
    # Main tabletop (x=5..42, y=7..18)
    c.rect(5, 7, 42, 18, dwd[0])
    c.rect(6, 8, 41, 16, mpl[2])
    c.hline(6, 41, 8, flw[4])   # top-left bevel highlight
    c.hline(6, 41, 17, mpl[3])  # front edge highlight
    c.rect(7, 9, 40, 15, dwd[3])
    for gy in (11, 14):
        c.hline(8, 39, gy, mpl[2])

    # Rolled scroll-end wings (권서안 양끝 말림: x=2..5 and x=42..45, y=6..17)
    for wx, is_left in ((2, True), (42, False)):
        c.rect(wx, 6, wx + 3, 17, dwd[0])
        c.rect(wx + 1, 7, wx + 2, 15, flw[4] if is_left else flw[3])
        c.hline(wx + 1, wx + 2, 7, flw[5] if is_left else flw[4])
        c.hline(wx + 1, wx + 2, 16, mpl[3])
        # Scroll spiral end cap on front face (y=15..17)
        c.px(wx + 1, 16, org[4])

    # --- LEFT OF DESK: Neat Stack of Cut Yellow Talisman Blank Strips (x=8..14, y=9..15) ---
    c.rect(8, 9, 13, 15, cha[2])
    c.rect(9, 9, 12, 13, org[5])
    c.hline(9, 12, 14, cha[6])  # paper stack thickness edge
    # One finished talisman lying slightly offset (x=12..15, y=10..15)
    c.rect(12, 10, 15, 15, cha[3])
    c.rect(13, 10, 14, 14, cha[7])
    c.px(13, 11, red[3])
    c.px(14, 12, red[3])
    c.px(13, 13, red[2])

    # --- CENTER OF DESK: Dark Felt Mat + Long Draping Yellow Talisman in Progress ---
    # Dark slate writing pad (x=16..30, y=8..16)
    c.rect(16, 8, 30, 16, kur[0])
    c.rect(17, 9, 29, 15, kur[1])

    # Long golden-yellow talisman strip stretching across mat and draping over front apron! (x=20..26, y=9..23)
    c.rect(20, 9, 26, 23, cha[2])
    c.rect(21, 9, 25, 16, org[5])   # flat on tabletop (bright lit yellow)
    c.hline(21, 25, 17, cha[7])     # bend over front lip
    c.rect(21, 18, 25, 22, org[4])  # hanging vertical tail in front of apron

    # Carved celadon-jade paperweight bar pinning top of talisman (x=20..26, y=8..9)
    c.rect(20, 8, 26, 9, tel[1])
    c.hline(21, 25, 8, tel[5])
    c.px(22, 8, wht[6])

    # Intricate Cinnabar-Red Daoist Seal-Script Rune brushed down the talisman (x=22..24, y=10..21)
    c.px(23, 10, red[3])
    c.hline(22, 24, 11, red[3])
    c.px(22, 12, red[4])
    c.px(24, 12, red[2])
    c.hline(22, 24, 13, red[3])
    c.px(23, 14, red[4])
    c.px(22, 15, red[3])
    c.px(24, 15, red[3])
    c.px(23, 16, brk[3])
    # Hanging tail runes
    c.hline(22, 24, 18, red[2])
    c.px(23, 19, red[3])
    c.px(22, 20, red[2])
    c.px(24, 20, red[3])
    c.px(23, 21, red[2])

    # --- RIGHT OF DESK: Cinnabar Inkstone (주사 벼루), Brushes & Seal Block (x=31..40) ---
    # Carved dark stone inkstone brimming with wet glowing vermilion ink (x=31..36, y=10..15)
    c.rect(31, 10, 36, 15, kur[0])
    c.rect(32, 11, 35, 14, kur[2])
    c.rect(32, 11, 34, 13, red[3])  # pool of wet cinnabar ink
    c.px(33, 11, red[4])
    c.px(32, 12, org[3])

    # Calligraphy brush resting diagonally across a jade brush-rest (x=35..40, y=8..15)
    c.rect(37, 11, 39, 12, tel[4])  # tiny 3-peak jade brush rest
    c.line(39, 8, 36, 14, cha[6])   # bamboo brush handle
    c.px(36, 14, wht[5])            # white goat-hair brush tuft
    c.px(35, 15, red[3])            # cinnabar-soaked brush tip!

    # Square cinnabar seal chop / brass water dropper at back-right (x=32..34, y=7..9)
    c.rect(32, 7, 34, 9, cha[1])
    c.px(33, 7, org[5])
    c.px(33, 8, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-alc-gord — 32x48px (2x3, Class A)
# 천년 영액 담은 초대형 옥빛 호리병 — Oversized luminous jade-glazed ceramic
# elixir gourd resting on a carved cradle.
# ---------------------------------------------------------------------------
def make_alc_gord() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    mpl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    tel = R["teal"]
    fol = R["foliage"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 12.5, 2.8, kur[0])
    c.ellipse(15.5, 44.0, 10.5, 2.0, kur[1])

    # --- Carved Rosewood Saddle Cradle Stand (x=5..26, y=35..45) ---
    c.rect(5, 38, 26, 44, dwd[0])
    c.hline(6, 25, 39, mpl[3])
    c.hline(6, 25, 40, mpl[2])
    c.hline(6, 25, 41, dwd[2])
    # Carved splayed legs on left & right + center arch cutout
    c.rect(5, 41, 9, 45, dwd[0])
    c.rect(6, 41, 8, 44, mpl[3])
    c.rect(22, 41, 26, 45, dwd[0])
    c.rect(23, 41, 25, 44, mpl[1])
    c.rect(11, 43, 20, 44, None)  # arched clearance under stand
    # Curved cradle arms hugging gourd belly (x=5..8 and x=23..26, y=34..38)
    for cx0, is_left in ((5, True), (23, False)):
        c.rect(cx0, 34, cx0 + 3, 38, dwd[0])
        c.rect(cx0 + 1, 35, cx0 + 2, 37, flw[3] if is_left else mpl[2])
        c.px(cx0 + 1, 35, org[5] if is_left else org[4])  # brass stud

    # --- Oversized Luminous Jade-Glazed Double-Bulb Gourd (y=6..39) ---
    # Profile function: lower belly (y=21..39, max r=10.5 at y=30),
    # waist constriction (y=19..21, r=4.8), upper bulb (y=9..19, max r=7.0 at y=14),
    # neck spout (y=6..9, r=3.2)
    def gourd_radius(y: int) -> float:
        if 6 <= y <= 8:
            return 3.2
        if 9 <= y <= 19:
            t = (y - 14.0) / 5.5
            return 4.6 + 2.5 * max(0.0, 1.0 - t * t)
        if y == 20:
            return 4.8
        if 21 <= y <= 39:
            t = (y - 30.0) / 9.5
            return 5.0 + 5.6 * max(0.0, 1.0 - t * t)
        return 0.0

    for y in range(6, 40):
        r = gourd_radius(y)
        x0, x1 = int(round(15.5 - r)), int(round(15.5 + r))
        for x in range(x0, x1 + 1):
            # Dark jade-teal non-black outline
            r_prev = gourd_radius(y - 1) if y > 6 else 0
            r_next = gourd_radius(y + 1) if y < 39 else 0
            x0_p, x1_p = int(round(15.5 - r_prev)), int(round(15.5 + r_prev))
            x0_n, x1_n = int(round(15.5 - r_next)), int(round(15.5 + r_next))
            is_edge = (
                x == x0 or x == x1 or y == 6 or y == 39
                or x < x0_p or x > x1_p or x < x0_n or x > x1_n
            )
            if is_edge:
                c.px(x, y, tel[0])
                continue

            # Rich spherical 3/4 celadon-jade ceramic glaze shading
            nx = (x - 15.5) / max(r, 1.0)
            # Determine vertical bulb local ny for crisp double-bulb specular highlights
            if y <= 19:
                ny = (y - 14.0) / 5.5
            else:
                ny = (y - 30.0) / 9.5

            dist_hl = math.sqrt((nx + 0.38) ** 2 + (ny + 0.32) ** 2)
            if dist_hl < 0.24:
                col = wht[6]  # gleaming ceramic glaze specular
            elif dist_hl < 0.48:
                col = gls[6]
            elif nx < -0.55:
                col = tel[4]
            elif nx < 0.05:
                col = tel[5] if dist_hl < 0.78 else tel[4]
            elif nx < 0.48:
                col = tel[3]
            elif nx < 0.78:
                col = tel[2]
            else:
                col = tel[3]  # subtle translucent jade rim bounce
            c.px(x, y, col)

    # Subtle internal golden-spirit elixir glow & cloud-scroll motif on lower belly
    for gx, gy in ((14, 28), (15, 27), (16, 28), (17, 29), (15, 31), (16, 30)):
        c.px(gx, gy, fol[6])
    c.px(15, 29, wht[6])

    # --- 3/4 Glazed Mouth Rim & Cinnabar Cloth Stopper at Crown (y=2..7) ---
    # 3/4 elliptical jade lip at y=6..7
    c.hline(12, 19, 6, tel[0])
    c.hline(13, 18, 6, gls[6])
    c.hline(13, 18, 7, tel[4])
    # Domed crimson silk brocade stopper tied with gold cord (x=12..19, y=2..5)
    c.rect(12, 3, 19, 5, red[0])
    c.hline(13, 18, 2, red[0])
    c.rect(13, 3, 18, 4, red[3])
    c.px(14, 3, red[4])
    c.px(15, 3, red[4])
    c.hline(13, 18, 5, org[5])  # gold binding thread around neck of stopper

    # --- Braided Crimson Waist Cord, Jade Bead, Tassels & Yellow Talisman Seal ---
    # Waist cord at constriction y=19..21
    c.hline(10, 21, 20, red[0])
    c.hline(11, 20, 19, red[3])
    c.hline(11, 20, 20, red[4])
    c.px(13, 20, org[5])

    # Square diamond yellow paper talisman pasted on front-right belly (x=15..20, y=23..28)
    c.rect(16, 23, 20, 28, cha[2])
    c.rect(17, 24, 19, 27, org[5])
    c.px(18, 24, red[3])
    c.px(17, 25, red[3])
    c.px(19, 26, red[3])
    c.px(18, 27, red[2])

    # Knot + two crimson/gold silk tassels hanging down left-center from waist (x=12..15, y=21..30)
    c.rect(13, 20, 14, 21, org[5])  # golden knot bead
    c.vline(12, 22, 28, red[3])
    c.px(12, 29, org[5])
    c.vline(14, 22, 29, red[2])
    c.px(14, 30, org[4])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-alc-lamp — 48x32px (3x2, Class A)
# 칠성등(일곱 불꽃 청동 등잔대) — Stepped bronze Daoist ritual lamp stand
# holding seven glowing golden oil flames.
# ---------------------------------------------------------------------------
def make_alc_lamp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    mid = R["midori"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 20.5, 2.4, kur[0])
    c.hline(6, 41, 29, kur[1])

    # --- Stepped Patinated Bronze Altar Plinth Base (x=6..41, y=22..29) ---
    # Lower bronze foot tier (y=25..28)
    c.rect(6, 25, 41, 28, mid[0])
    c.hline(7, 40, 25, cha[6])  # golden-brass bevel highlight
    c.hline(7, 40, 26, mid[3])
    c.hline(7, 40, 27, mid[2])
    # Carved cloud-feet cutouts along bottom edge (y=28)
    for cx0 in (12, 21, 31):
        c.hline(cx0, cx0 + 4, 28, None)

    # Upper 3/4 bronze pedestal deck (x=9..38, y=21..24)
    c.rect(9, 21, 38, 24, mid[0])
    c.rect(10, 22, 37, 23, mid[4])
    c.hline(10, 37, 22, mid[5])
    # Etched golden Bagua / star studs along front of base
    for sx in (11, 16, 21, 26, 31, 36):
        c.px(sx, 26, org[5])
    # Warm golden flame bounce glow across bronze deck
    for gx in (14, 21, 28, 34):
        c.px(gx, 22, cha[6])

    # --- Seven-Star (북두칠성) Stepped Bronze Stems & Lotus Oil Saucers ---
    # Coordinates (cx, saucer_y) trace the 4-star Dipper bowl (left-center)
    # and 3-star Dipper handle (center-right) in clear 3/4 depth & stepped heights!
    lamps = [
        # Back row lamps (drawn first for clean painter's order)
        (10, 12),  # Star 1: Dubhe (upper-left bowl)
        (22, 10),  # Star 4: Megrez (center peak pivot)
        (35, 9),   # Star 6: Mizar (high right handle)
        (29, 13),  # Star 5: Alioth (mid-right handle)
        # Front row lamps (overlapping slightly forward in 3/4)
        (15, 17),  # Star 2: Merak (front-left bowl)
        (24, 16),  # Star 3: Phecda (front-center bowl)
        (41, 14),  # Star 7: Alkaid (far-right handle tip)
    ]

    # Curved bronze constellation Scroll-Arm connecting stems (y=16..20)
    c.line(10, 16, 15, 19, mid[0])
    c.line(15, 19, 24, 18, mid[0])
    c.line(22, 14, 29, 16, mid[0])
    c.line(29, 16, 35, 13, mid[0])
    c.line(35, 13, 41, 17, mid[0])
    c.line(10, 15, 15, 18, cha[5])
    c.line(22, 13, 29, 15, cha[5])
    c.line(29, 15, 35, 12, cha[5])
    c.line(35, 12, 41, 16, cha[4])

    # Draw vertical bronze stems from each lamp down to pedestal deck (y=22)
    for lx, ly in lamps:
        stem_end = min(22, ly + 10)
        c.vline(lx - 1, ly + 2, stem_end, mid[0])
        c.vline(lx, ly + 2, stem_end, cha[5])
        c.vline(lx + 1, ly + 2, stem_end, mid[2])
        # Small bronze node ring midway on stem
        ny = (ly + 2 + stem_end) // 2
        c.hline(lx - 1, lx + 1, ny, org[4])

    # Draw each 3/4 Lotus Oil Saucer + Glowing Golden Teardrop Flame
    for lx, ly in lamps:
        # 3/4 bronze lotus saucer (width 7px: lx-3..lx+3, height 3px: ly..ly+2)
        c.hline(lx - 2, lx + 2, ly + 2, mid[0])
        c.hline(lx - 3, lx + 3, ly + 1, mid[0])
        c.hline(lx - 2, lx + 2, ly + 1, cha[5])
        c.px(lx - 2, ly + 1, org[4])
        # Top plane of saucer brimming with shimmering golden oil
        c.hline(lx - 3, lx + 3, ly, cha[2])
        c.hline(lx - 2, lx + 2, ly, org[4])
        c.px(lx - 1, ly, org[5])

        # Bright 16-bit Daoist oil flame rising 5px above saucer (ly-5 .. ly-1)
        # Outer warm amber-red flame aura / tip
        c.px(lx, ly - 5, org[2])
        c.px(lx, ly - 4, org[3])
        c.hline(lx - 1, lx + 1, ly - 3, org[3])
        c.hline(lx - 1, lx + 1, ly - 2, org[4])
        c.hline(lx - 1, lx + 1, ly - 1, org[5])
        # Brilliant white-hot & golden core
        c.px(lx, ly - 3, org[5])
        c.px(lx, ly - 2, aka[7])
        c.px(lx, ly - 1, wht[6])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-alc-bell — 32x32px (2x2, Class A)
# 도사 의식용 방울·목어·칠성검 거치대 — Carved wooden stand holding a
# peach-wood sword, brass ritual bell, and wooden fish.
# ---------------------------------------------------------------------------
def make_alc_bell() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    mpl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    brk = R["brick"]
    red = R["red"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 13.0, 2.4, kur[0])
    c.hline(4, 27, 29, kur[1])

    # --- 3/4 Carved Rosewood Altar Stand & Upper Sword Rack (x=3..28, y=4..29) ---
    # Lower 3/4 platform table (x=3..28, y=19..28)
    c.rect(3, 19, 28, 26, dwd[0])
    # 3/4 top surface of stand (y=20..23)
    c.rect(4, 20, 27, 23, flw[2])
    c.hline(4, 27, 20, flw[4])
    # Front apron & carved bracket legs (y=24..28)
    c.hline(4, 27, 24, mpl[3])
    c.hline(4, 27, 25, mpl[2])
    for fx, is_left in ((3, True), (25, False)):
        c.rect(fx, 25, fx + 3, 29, dwd[0])
        c.rect(fx + 1, 26, fx + 2, 28, mpl[3] if is_left else mpl[1])
    c.px(15, 24, org[5])
    c.px(16, 24, org[4])

    # Twin upright sword-rack posts at rear of platform (x=6..8, x=23..25, y=4..20)
    for px0, is_left in ((6, True), (23, False)):
        c.rect(px0, 4, px0 + 2, 20, dwd[0])
        c.vline(px0 + 1, 5, 19, flw[3] if is_left else flw[2])
        c.px(px0 + 1, 4, org[5] if is_left else cha[5])  # brass finial cap
        # Sword cradle notch peg at y=10..11
        c.px(px0 - 1 if is_left else px0 + 3, 11, dwd[0])

    # Ornate carved top crossbar between posts (x=6..25, y=6..7)
    c.rect(6, 6, 25, 7, dwd[0])
    c.hline(7, 24, 6, mpl[3])
    # Tiny jade Taiji medallion in center of crossbar (x=15..16, y=5..7)
    c.rect(15, 5, 16, 7, org[4])
    c.px(15, 6, tel[5])
    c.px(16, 6, wht[6])

    # --- 1) Seven-Star Peach-Wood Sword (칠성도목검) horizontally on rack (x=2..29, y=9..13) ---
    # Hilt & yellow silk tassel on left (x=2..9)
    c.rect(4, 10, 8, 12, dwd[0])
    c.hline(5, 7, 11, org[4])  # braided yellow cord grip
    c.px(3, 11, org[5])        # brass pommel
    # Hanging golden-yellow & cinnabar sword tassel (x=3..4, y=12..17)
    c.vline(3, 12, 16, org[5])
    c.vline(4, 13, 17, red[3])
    # Brass talismanic crossguard (x=8..9, y=9..13)
    c.rect(8, 9, 9, 13, cha[1])
    c.vline(8, 9, 13, org[5])
    c.px(9, 11, org[4])
    # Warm reddish-mahogany Peach-Wood Blade (x=10..29, y=10..12)
    c.rect(10, 10, 27, 12, brk[1])
    c.hline(10, 27, 10, aka[5])  # top bevel of peach-wood blade
    c.hline(10, 27, 11, brk[3])  # center ridge
    c.px(28, 11, aka[5])
    c.px(29, 11, brk[1])         # sword point
    # Seven inlaid golden-brass stars (북두칠성) gleaming along blade!
    for idx_s, sx in enumerate((11, 13, 16, 18, 21, 23, 25)):
        sy = 10 if idx_s % 2 == 0 else 11
        c.px(sx, sy, wht[6] if idx_s in (0, 3, 6) else org[5])

    # --- 2) Daoist Brass Ritual Hand-Bell (삼청령, left front of stand: x=6..12, y=14..23) ---
    # Three-pronged trident brass handle (y=14..17)
    c.px(9, 14, org[5])
    c.hline(8, 10, 15, org[5])
    c.px(9, 16, cha[5])
    # Flared gleaming golden-brass bell body (x=6..12, y=17..22)
    c.rect(7, 17, 11, 19, cha[1])
    c.rect(6, 19, 12, 22, cha[1])
    c.rect(8, 17, 10, 19, org[4])
    c.rect(7, 19, 11, 21, org[4])
    c.vline(8, 17, 21, org[5])
    c.px(8, 18, wht[6])  # bright brass specular
    c.hline(7, 11, 22, cha[5])
    c.px(9, 22, cha[1])  # dark clapper notch

    # --- 3) Carved Crimson Wooden Fish (목어) & Striker on Cushion (right: x=15..26, y=15..23) ---
    # Brocade silk cushion beneath wooden fish (x=15..25, y=21..23)
    c.rect(15, 21, 25, 23, red[0])
    c.hline(16, 24, 21, tel[4])
    c.hline(16, 24, 22, tel[3])

    # Plump rounded crimson-lacquered Wooden Fish (x=15..24, y=15..21)
    c.ellipse(19.5, 18.2, 4.6, 3.0, dwd[0])
    c.ellipse(19.5, 18.0, 3.7, 2.2, red[2])
    c.ellipse(18.8, 17.3, 2.4, 1.4, red[3])
    c.px(18, 16, red[4])
    c.px(19, 16, aka[6])  # polished wood highlight
    # Hollow resonant mouth slit + carved fish eye on left
    c.hline(16, 19, 19, dwd[0])
    c.px(17, 17, org[5])  # fish eye ring
    # Carved tail fin ridge on right
    c.px(23, 17, red[3])
    c.px(24, 17, org[4])
    # Small wooden striker mallet lying beside cushion (x=22..26, y=22..23)
    c.line(22, 23, 26, 21, cha[6])
    c.px(22, 23, red[4])  # padded mallet head

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-alc-circ — 64x64px (4x4, Class C, decal)
# 바닥 황금 팔괘 기문진법 원진(바닥) — Walkable luminous golden-jade Daoist
# Bagua formation inlaid into dark stone.
# ---------------------------------------------------------------------------
def make_alc_circ() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kur = R["kuro"]
    kaw = R["kawara"]
    stn = R["stone"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    tel = R["teal"]
    fol = R["foliage"]
    gls = R["glass"]
    wht = R["white"]

    cx, cy = 31.5, 31.5
    r_max = 30.2

    # --- Walkable Flush Octagonal-Circular Dark Slate Medallion Base ---
    # Class C decal: completely flush with ground, zero drop shadow or vertical front wall!
    for y in range(64):
        for x in range(64):
            dx = x - cx
            dy = y - cy
            # Octagonal norm + circular norm blend for crisp Daoist Bagua plate silhouette
            oct_d = max(abs(dx), abs(dy), (abs(dx) + abs(dy)) * 0.7071)
            rad = math.sqrt(dx * dx + dy * dy)

            if oct_d > 30.6:
                continue

            if oct_d > 29.3:
                # Flush outer dark stone bevel seam
                col = kaw[0]
            elif oct_d > 27.8:
                # Outer inlaid golden-brass octagonal border
                col = org[5] if (dx + dy) < -8 else (org[4] if (dx + dy) < 12 else cha[5])
            elif oct_d > 26.8:
                col = kaw[1]
            elif rad > 23.2:
                # Outer Qi Men 8-Gate (팔문) dark slate ring with subtle stone grain
                col = kaw[2] if ((x * 3 + y * 5) % 11 == 0) else kaw[1]
            elif rad > 21.8:
                # Luminous spirit-jade meridian circle
                col = gls[6] if (dx + dy) < -6 else (tel[5] if (dx + dy) < 10 else tel[4])
            elif rad > 14.2:
                # Middle Bagua Trigram (팔괘) dark slate ring
                col = kaw[1] if ((x + y) % 7 != 0) else kaw[2]
            elif rad > 12.8:
                # Inner golden-brass ring framing Taiji & hexagram star
                col = org[5] if (dx + dy) < 0 else cha[6]
            elif rad > 9.4:
                # Inner Qi channel ring (glowing deep teal-jade)
                col = tel[2] if ((x ^ y) % 3 == 0) else tel[1]
            elif rad > 8.3:
                # Bright golden Taiji bezel ring
                col = org[5] if (dx + dy) < 4 else org[4]
            else:
                # --- Central Swirling Yin-Yang Taiji (태극) Core (r <= 8.3) ---
                # S-curve divider: upper swirl circle centered at (cx, cy - 4.15, r=4.15),
                # lower swirl circle centered at (cx, cy + 4.15, r=4.15)
                d_top = math.sqrt(dx * dx + (dy + 4.15) ** 2)
                d_bot = math.sqrt(dx * dx + (dy - 4.15) ** 2)
                if d_top < 4.15:
                    is_yang = True
                elif d_bot < 4.15:
                    is_yang = False
                else:
                    is_yang = dx < 0

                if is_yang:
                    # Luminous Jade-Gold Yang half
                    col = tel[5] if (dx + dy) < -2 else tel[4]
                    if d_top < 1.35:
                        # Dark obsidian Yin eye dot inside Yang
                        col = kaw[0] if d_top > 0.7 else org[5]
                else:
                    # Deep Obsidian-Indigo Yin half
                    col = kaw[0] if (dx + dy) > 2 else kaw[1]
                    if d_bot < 1.35:
                        # Luminous jade-white Yang eye dot inside Yin
                        col = wht[6] if d_bot < 0.75 else tel[5]

            c.px(x, y, col)

    # --- Intersecting Golden Qi-Men Octagram / Radial Meridian Lines ---
    # 8 sector divider lines across the Bagua & 8-Gate rings (r=14..27)
    angles_8 = [i * (math.pi / 4.0) for i in range(8)]
    for ang in angles_8:
        # Divider lies halfway between trigrams (shifted by pi/8)
        sa = ang + math.pi / 8.0
        ca_v, sa_v = math.cos(sa), math.sin(sa)
        for step in range(14, 28):
            px_i = int(round(cx + ca_v * step))
            py_i = int(round(cy + sa_v * step))
            c.px(px_i, py_i, tel[3] if step < 22 else cha[4])

    # Inner 8-pointed star ticks in r=9.5..12.8
    for ang in angles_8:
        ca_v, sa_v = math.cos(ang), math.sin(ang)
        for step in range(10, 13):
            px_i = int(round(cx + ca_v * step))
            py_i = int(round(cy + sa_v * step))
            c.px(px_i, py_i, org[5] if step == 11 else tel[5])

    # --- 8 Crisp Inlaid Golden Bagua Trigrams (팔괘: ☰ ☷ ☲ ☵ ☱ ☶ ☴ ☳) at r=18.0 ---
    # Each trigram has 3 concentric bars tangent to the circle, cleanly separated by 2px!
    bagua_specs = [
        (0, -1, (1, 1, 1)),         # N: Qian ☰
        (0, 1, (0, 0, 0)),          # S: Kun ☷
        (-1, 0, (1, 0, 1)),         # W: Li ☲
        (1, 0, (0, 1, 0)),          # E: Kan ☵
        (-0.7071, -0.7071, (0, 1, 1)),  # NW: Dui ☱
        (0.7071, -0.7071, (1, 0, 0)),   # NE: Gen ☶
        (-0.7071, 0.7071, (1, 1, 0)),   # SW: Xun ☴
        (0.7071, 0.7071, (0, 0, 1)),    # SE: Zhen ☳
    ]
    for ux, uy, bars in bagua_specs:
        # Tangent unit vector (-uy, ux)
        tx, ty = -uy, ux
        for b_idx, is_solid in enumerate(bars):
            r_bar = 16.0 + b_idx * 2.0  # r = 16, 18, 20
            bx_c = cx + ux * r_bar
            by_c = cy + uy * r_bar
            for t_off in (-3, -2, -1, 0, 1, 2, 3):
                px_i = int(round(bx_c + tx * t_off))
                py_i = int(round(by_c + ty * t_off))
                if not is_solid and t_off == 0:
                    c.px(px_i, py_i, kaw[0])
                else:
                    c.px(px_i, py_i, org[5] if (ux + uy) <= 0 else aka[7])

    # --- 8 Glowing Jade Spirit Nodes & Cinnabar Rune Accents on Outer 8-Gate Ring (r=25.2) ---
    for idx_n, ang in enumerate(angles_8):
        nx_c = int(round(cx + math.cos(ang) * 25.2))
        ny_c = int(round(cy + math.sin(ang) * 25.2))
        # 3x3 diamond spirit socket alternating glowing jade and cinnabar-gold
        is_cardinal = (idx_n % 2 == 0)
        c.px(nx_c, ny_c, wht[6] if is_cardinal else org[5])
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.px(nx_c + ox, ny_c + oy, tel[5] if is_cardinal else red[3])

        # Golden Qi-Men seal glyph marks halfway between nodes at r=25.2
        ga = ang + math.pi / 8.0
        gx_c = int(round(cx + math.cos(ga) * 25.2))
        gy_c = int(round(cy + math.sin(ga) * 25.2))
        c.px(gx_c, gy_c, org[4])
        c.px(gx_c + (1 if gx_c < 32 else -1), gy_c, cha[6])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-alc-furn", 3, 4, "Class A", make_alc_furn),
    ("mu-w03-alc-shelf", 3, 3, "Class A", make_alc_shelf),
    ("mu-w03-alc-tbl", 3, 2, "Class A", make_alc_tbl),
    ("mu-w03-alc-pill", 2, 3, "Class A", make_alc_pill),
    ("mu-w03-alc-comp", 2, 2, "Class A", make_alc_comp),
    ("mu-w03-alc-tali", 3, 2, "Class A", make_alc_tali),
    ("mu-w03-alc-gord", 2, 3, "Class A", make_alc_gord),
    ("mu-w03-alc-lamp", 3, 2, "Class A", make_alc_lamp),
    ("mu-w03-alc-bell", 2, 2, "Class A", make_alc_bell),
    ("mu-w03-alc-circ", 4, 4, "Class C (decal)", make_alc_circ),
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
    cell_w, cell_h = 324, 344
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b02 Daoist Alchemy & Qi-Men Formation (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 34, 46, 255),
            outline=(66, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(94, 104, 130, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 60, 255),
            outline=(96, 106, 132, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(162, 174, 198, 255),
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
