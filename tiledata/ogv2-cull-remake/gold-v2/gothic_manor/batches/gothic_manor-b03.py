#!/usr/bin/env python3
"""Bespoke gold-standard pixel art generator for gothic_manor-b03 (10 items).

Every item is individually hand-crafted pixel-by-pixel for 3/4 top-down RPG view
using strictly locked colors from harness/object-gen-v2/palettes/gothic-manor.json,
binary alpha (0 or 255), and zero generic box templates.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "gothic_manor-b03_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hv = h.lstrip("#")
            r, g, b = int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = c

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. gm-museum-bench (32x16): 짙은 초록 가죽 쿠션 긴 의자(넓은 윗면·단추), 짧은 놋쇠 다리
# ---------------------------------------------------------------------------
def build_gm_museum_bench(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    ink = R["ink"]
    kuro = R["kuro"]
    fol = R["foliage"]
    mid = R["midori"]
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]

    # Grounded shadow under bench and brass feet
    c.hline(3, 29, 14, ink[0])
    c.hline(4, 28, 15, kuro[0])
    c.set(2, 14, kuro[0])
    c.set(30, 14, kuro[0])

    # Back recessed brass legs (slightly higher/darker for 3/4 depth)
    for lx in (7, 23):
        c.set(lx, 12, cha[3])
        c.set(lx + 1, 12, cha[1])
        c.set(lx, 13, cha[2])
        c.set(lx + 1, 13, dw[0])

    # Front turned ornate brass legs (claw/ball profile)
    for lx in (3, 26):
        c.vline(lx, 12, 14, dw[0])
        c.vline(lx + 3, 12, 14, dw[0])
        c.set(lx + 1, 12, cha[6])
        c.set(lx + 2, 12, cha[4])
        c.set(lx + 1, 13, cha[5])
        c.set(lx + 2, 13, cha[3])
        c.set(lx + 1, 14, cha[7])  # brass ball foot glint
        c.set(lx + 2, 14, cha[3])

    # Carved dark mahogany apron frame + brass upholstery tacks (y=10..11)
    c.hline(2, 29, 11, dw[0])
    c.hline(3, 28, 10, dw[2])
    c.hline(3, 16, 10, wd[2])
    c.set(2, 10, dw[0])
    c.set(29, 10, dw[0])
    # Central carved brass rosette on apron
    c.set(15, 10, cha[5])
    c.set(16, 10, cha[6])
    c.set(15, 11, cha[3])
    c.set(16, 11, cha[4])
    for tx in (4, 8, 12, 19, 23, 27):
        c.set(tx, 10, cha[5])

    # Pillowed emerald leather cushion silhouette (top y=2..7, front bolster y=8..9)
    c.hline(4, 27, 1, fol[0])
    c.set(3, 2, fol[0])
    c.set(28, 2, fol[0])
    c.vline(1, 3, 9, fol[0])
    c.vline(30, 3, 9, fol[0])
    c.set(2, 2, fol[0])
    c.set(29, 2, fol[0])

    # Top cushion plane (6px tall: y=2..7) with upper-left directional leather sheen
    c.hline(3, 28, 2, mid[3])
    c.hline(4, 18, 2, fol[4])
    for y in range(3, 8):
        for x in range(2, 30):
            if x < 10 and y <= 4:
                c.set(x, y, fol[3])
            elif x > 24 or y == 7:
                c.set(x, y, mid[2])
            else:
                c.set(x, y, fol[2])

    # Diamond button tufting across the wide 3/4 top plane
    row1_tufts = [7, 13, 19, 25]
    row2_tufts = [10, 16, 22]
    for tx in row1_tufts:
        c.set(tx - 1, 3, mid[1])
        c.set(tx + 1, 3, mid[1])
        c.set(tx - 1, 5, mid[1])
        c.set(tx + 1, 5, mid[1])
        c.set(tx - 2, 3, fol[4])
        c.set(tx - 1, 2, fol[4])
        c.set(tx + 2, 4, fol[3])
        c.set(tx, 4, fol[0])
        c.set(tx, 3, fol[1])

    for tx in row2_tufts:
        c.set(tx - 1, 5, mid[1])
        c.set(tx + 1, 5, mid[1])
        c.set(tx - 2, 5, fol[3])
        c.set(tx + 2, 5, fol[3])
        c.set(tx, 6, fol[0])
        c.set(tx, 5, fol[1])

    # Left bolster highlight & right bolster falloff
    c.vline(2, 3, 6, fol[3])
    c.set(2, 3, fol[4])
    c.vline(29, 3, 7, fol[1])

    # 1px crisp front leather piping nose (y=7) with subtle pillowed curves
    for x in range(2, 29):
        c.set(x, 7, fol[3] if x < 22 else mid[2])
    c.hline(4, 15, 7, fol[4])
    for px in row2_tufts:
        c.set(px, 7, fol[2])

    # Vertical pleated front face of thick cushion (y=8..9)
    for x in range(2, 30):
        c.set(x, 8, fol[1] if x < 24 else mid[0])
        c.set(x, 9, mid[0])
    for px in (7, 13, 19, 25):
        c.set(px, 8, fol[0])
        c.set(px - 1, 8, fol[2])
    for px in row2_tufts:
        c.set(px, 8, mid[0])
        c.set(px - 1, 8, fol[2])
    c.set(2, 9, fol[0])
    c.set(29, 9, fol[0])

    c.save("gm-museum-bench")


# ---------------------------------------------------------------------------
# 2. gm-paint-cursed (16x32): 저주받은 초상(귀족 남자, 붉게 빛나는 눈, 살짝 돌아간 고개)
# ---------------------------------------------------------------------------
def build_gm_paint_cursed(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    cha = R["cha"]
    st = R["steel"]
    cw = R["coolwhite"]
    pv = R["pavement"]
    red = R["red"]
    nav = R["navy"]

    # Wall drop shadow (right & bottom)
    c.vline(14, 4, 29, kuro[0])
    c.vline(15, 6, 28, ink[0])
    c.hline(3, 14, 29, kuro[0])
    c.hline(4, 13, 30, ink[0])

    # Gothic spiked/bat-wing crested tarnished iron & dark-bronze frame (x=1..13, y=1..28)
    c.hline(6, 8, 1, dw[0])
    c.hline(5, 9, 2, cha[4])  # 3/4 top edge of crest
    c.set(4, 2, dw[0])
    c.set(10, 2, dw[0])
    c.set(2, 2, cha[4])       # Left gothic finial spike
    c.set(1, 3, dw[0])
    c.set(12, 2, cha[3])      # Right gothic finial spike
    c.set(13, 3, dw[0])

    # 2px 3/4 horizontal top frame thickness ledge (y=3..4)
    c.hline(2, 12, 3, cha[4])
    c.hline(3, 9, 3, cha[5])
    c.hline(2, 12, 4, cha[2])
    # Tiny pale skull cameo embedded in top crest center (x=6..8, y=2..4)
    c.set(7, 2, cw[3])
    c.set(6, 3, cw[2])
    c.set(7, 3, cw[4])
    c.set(8, 3, cw[1])
    c.set(7, 4, red[3])

    # Outer vertical carved frame rails (x=1..2 and x=12..13, y=4..27)
    for y in range(4, 28):
        c.set(1, y, dw[0])
        c.set(2, y, cha[3] if y % 4 != 0 else cha[5])
        c.set(12, y, cha[2] if y % 4 != 0 else cha[3])
        c.set(13, y, dw[0])

    # Bottom ornate apron & corner spikes (y=26..28)
    c.hline(2, 12, 26, cha[2])
    c.hline(1, 13, 27, dw[1])
    c.set(2, 28, dw[0])
    c.set(12, 28, dw[0])
    c.hline(5, 9, 28, dw[0])
    c.hline(6, 8, 27, cha[3])

    # Recessed dark inner rabbet around canvas (x=3..11, y=5..25)
    c.hline(3, 11, 5, kuro[0])
    c.vline(3, 5, 25, kuro[0])

    # Canvas background (x=3..11, y=6..25): ominous midnight indigo & vignette
    for y in range(6, 26):
        for x in range(3, 12):
            if x == 3 or x == 11 or y == 6:
                c.set(x, y, ink[0])
            elif y < 15:
                c.set(x, y, nav[1] if (x + y) % 3 == 0 else nav[0])
            else:
                c.set(x, y, ink[1] if x < 7 else ink[0])

    # Ghostly cobweb in upper-right corner of canvas
    c.set(10, 6, st[4])
    c.set(11, 7, st[3])
    c.set(9, 6, st[2])
    c.set(10, 8, st[2])
    c.set(11, 9, st[3])

    # Cursed Aristocrat Portrait (head slightly tilted & turned toward viewer!)
    # Swept dark raven hair with silver temple streak (y=8..12)
    c.hline(5, 9, 8, kuro[0])
    c.hline(4, 9, 9, kuro[0])
    c.set(5, 8, st[4])   # silver aristocratic streak
    c.set(6, 9, st[3])
    c.set(4, 10, kuro[0])
    c.set(4, 11, kuro[1])
    c.set(10, 10, kuro[0])
    c.set(10, 11, kuro[0])

    # Gaunt pale face, head tilted slightly (x=5..9, y=10..16)
    c.hline(5, 8, 10, cw[3])
    c.set(5, 10, cw[4])
    c.hline(5, 9, 11, cw[2])
    c.hline(5, 9, 12, cw[2])
    c.hline(5, 9, 13, cw[2])
    c.set(7, 12, cw[3])   # sharp aquiline nose bridge
    c.set(7, 13, cw[3])
    c.hline(6, 9, 14, cw[2])
    c.set(5, 14, pv[2])   # gaunt hollow cheek shadow
    c.hline(6, 8, 15, cw[1])
    c.set(7, 16, cw[2])   # pointed chin

    # Furrowed dark brows + TWO UNMISTAKABLE GLOWING BLOOD-RED EYES (tilted 1px: y=11..12 & y=12..13)
    c.set(5, 11, ink[0])  # left furrowed brow
    c.set(6, 11, ink[0])
    c.set(8, 11, ink[0])  # right furrowed brow
    c.set(9, 12, ink[0])
    # Left glowing crimson eye at (5..6, 12)
    c.set(5, 12, red[5])  # hot glowing red iris!
    c.set(6, 12, red[3])  # blood-crimson aura
    c.set(5, 13, red[2])  # eerie red under-eye glow
    # Right glowing crimson eye tilted slightly lower at (8..9, 12..13)
    c.set(8, 12, red[3])  # crimson socket glow
    c.set(9, 13, red[2])
    c.set(8, 13, red[5])  # hot glowing red iris!

    # Sinister crooked smirk (y=15)
    c.set(7, 15, red[1])
    c.set(8, 15, ink[0])

    # High-collared Victorian dark velvet cloak, pale cravat & blood-ruby brooch (y=16..25)
    c.set(4, 16, red[1])
    c.set(4, 17, red[2])
    c.set(10, 17, red[1])
    c.set(10, 18, red[0])
    for y in range(18, 26):
        for x in range(3, 12):
            c.set(x, y, kuro[1] if x < 7 else kuro[0])
    c.vline(3, 19, 25, kuro[2])  # broad lit left shoulder
    c.vline(5, 18, 22, kuro[2])  # coat lapel edge
    c.vline(9, 19, 23, ink[1])   # right coat lapel
    # Pale silk cravat & ruby pin (x=6..8, y=17..21)
    c.set(6, 17, cw[3])
    c.set(7, 17, cw[4])
    c.set(7, 18, red[4])         # glowing ruby cravat pin
    c.set(6, 18, red[2])
    c.set(8, 18, cw[2])
    c.set(7, 19, cw[3])
    c.set(7, 20, cw[2])

    c.save("gm-paint-cursed")


# ---------------------------------------------------------------------------
# 3. gm-paint-landscape (32x16): 넓은 금 액자 풍경화 (달 뜬 폭풍 하늘, 검은 고성, 고사목)
# ---------------------------------------------------------------------------
def build_gm_paint_landscape(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    nav = R["navy"]
    tl = R["tile"]
    cw = R["coolwhite"]
    crm = R["cream"]
    moss = R["moss"]

    # Cast drop shadow on wall (right & bottom)
    c.vline(30, 3, 14, kuro[0])
    c.hline(3, 30, 14, kuro[0])
    c.hline(4, 29, 15, ink[0])

    # Sculpted Baroque Gilded Gold Frame with dark outer contour & scalloped corners (x=1..29, y=1..13)
    # Outer dark-bronze contour (non-boxy scalloped corners + central top/bottom crest!)
    c.hline(3, 27, 1, dw[1])
    c.hline(12, 18, 0, dw[1])  # raised baroque crest at top center!
    c.hline(13, 17, 1, cha[7])
    c.hline(3, 27, 13, dw[0])
    c.vline(1, 3, 11, dw[1])
    c.vline(29, 3, 11, dw[0])
    # 4 protruding carved baroque corner bosses
    for cx, cy, col in (
        (1, 1, dw[1]), (2, 1, cha[6]), (1, 2, cha[6]),
        (29, 1, dw[0]), (28, 1, cha[5]), (29, 2, cha[4]),
        (1, 13, dw[0]), (2, 13, cha[3]), (1, 12, cha[4]),
        (29, 13, dw[0]), (28, 13, cha[2]), (29, 12, cha[2]),
    ):
        c.set(cx, cy, col)

    # 2px 3/4 top frame thickness plane (y=2..3) & gilded moldings
    c.hline(2, 28, 2, cha[6])
    c.hline(4, 22, 2, cha[7])
    c.set(2, 2, org[5])
    c.set(15, 2, org[5])
    c.hline(2, 28, 12, cha[4])
    c.vline(2, 3, 11, cha[6])
    c.vline(28, 3, 11, cha[3])

    # Dark inner rabbet bevel around canvas (x=3..27, y=3..11)
    c.hline(3, 27, 3, dw[0])
    c.vline(3, 3, 11, dw[1])
    c.vline(27, 3, 11, cha[2])

    # Panoramic Stormy Landscape Canvas (x=4..26, y=4..11 -> 23x8)
    for y in range(4, 12):
        for x in range(4, 27):
            if y <= 5:
                c.set(x, y, nav[1] if (x + y) % 2 == 0 else tl[1])
            elif y <= 7:
                c.set(x, y, tl[2] if (x // 2 + y) % 2 == 0 else nav[2])
            else:
                c.set(x, y, tl[1])

    # Billowing moonlit storm clouds across sky
    for x, y in ((10, 5), (11, 5), (12, 6), (17, 5), (18, 6), (19, 7), (25, 5), (26, 6)):
        c.set(x, y, tl[3])
    for x, y in ((19, 4), (20, 7), (24, 7), (25, 4)):
        c.set(x, y, tl[4])

    # Glowing Pale Full Moon in upper-right sky (x=21..23, y=4..6)
    c.fill(20, 4, 24, 7, tl[4])
    c.fill(21, 4, 23, 6, crm[5])
    c.set(20, 4, tl[3])
    c.set(24, 7, tl[3])
    c.set(22, 4, crm[6])
    c.set(21, 5, crm[6])
    c.set(22, 5, crm[6])

    # Clean diagonal jagged lightning streak on left sky (no cross artifact!)
    c.set(10, 4, cw[5])
    c.set(9, 5, cw[5])
    c.set(10, 6, cw[5])
    c.set(9, 7, cw[4])
    c.set(9, 8, tl[5])

    # Craggy dark hill & moorland horizon (y=8..11)
    c.hline(4, 26, 11, ink[0])
    c.hline(4, 25, 10, kuro[0])
    c.hline(11, 21, 9, kuro[0])
    c.hline(12, 19, 8, kuro[1])
    c.set(19, 9, tl[3])   # moonlit cliff rim
    c.set(20, 10, tl[2])
    c.set(6, 10, moss[0])

    # Unmistakable Multi-Spire Gothic Castle Silhouette on the Hill (x=12..19, y=4..9)
    c.fill(13, 7, 18, 9, ink[0])
    c.vline(15, 4, 8, ink[0])   # tall needle main spire
    c.vline(16, 5, 8, kuro[0])
    c.set(16, 5, tl[4])         # moonlight silver rim on main spire
    c.set(16, 6, tl[3])
    c.vline(13, 5, 8, ink[0])   # left battlement tower
    c.vline(18, 5, 8, ink[0])   # right turret spire
    c.set(19, 6, tl[3])         # moonlit rim on right turret
    c.vline(19, 7, 8, kuro[0])
    # Tiny glowing amber castle windows
    c.set(15, 7, org[5])
    c.set(18, 7, org[4])

    # Foreground Gnarled Dead Tree on left bluff (x=4..8, y=5..11)
    c.vline(6, 7, 11, dw[0])
    c.set(5, 11, dw[0])
    c.set(7, 11, dw[0])
    c.set(5, 8, dw[0])
    c.set(4, 7, dw[1])
    c.set(5, 6, dw[0])
    c.set(4, 5, dw[1])
    c.set(7, 7, dw[0])
    c.set(8, 6, dw[1])

    c.save("gm-paint-landscape")


# ---------------------------------------------------------------------------
# 4. gm-paint-portrait (16x32): 두꺼운 금 액자 속 창백한 귀부인 초상(어두운 배경, 흰 깃)
# ---------------------------------------------------------------------------
def build_gm_paint_portrait(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    mid = R["midori"]
    wh = R["white"]
    crm = R["cream"]
    aka = R["aka"]
    mp = R["maple"]

    # Cast drop shadow on north wall (right & bottom)
    c.vline(14, 3, 29, kuro[0])
    c.vline(15, 5, 28, ink[0])
    c.hline(2, 14, 29, kuro[0])
    c.hline(3, 13, 30, ink[0])

    # Thick Baroque Gilded Gold Frame with dark bronze contour & crown cartouche (x=1..13, y=0..28)
    c.hline(5, 9, 0, dw[1])
    c.hline(5, 9, 1, cha[7])
    c.set(4, 1, dw[1])
    c.set(10, 1, dw[1])
    c.hline(2, 12, 1, dw[1])
    c.hline(5, 9, 1, cha[7])

    # 2px 3/4 horizontal top frame thickness (y=2..3)
    c.hline(2, 12, 2, cha[7])
    c.set(1, 2, dw[1])
    c.set(13, 2, dw[0])
    c.hline(2, 12, 3, cha[5])
    c.set(7, 2, org[5])  # golden crown jewel

    # Thick double-molded gold verticals with dark outer contour (x=1..2 and x=12..13, y=3..27)
    for y in range(3, 28):
        c.set(1, y, dw[1] if y % 6 != 0 else cha[5])
        c.set(2, y, cha[6] if y < 20 else cha[5])
        c.set(12, y, cha[4])
        c.set(13, y, dw[0] if y % 6 != 0 else cha[3])

    # Thick gilded bottom rail + carved corner bosses (y=26..28)
    c.hline(2, 12, 26, cha[5])
    c.hline(2, 12, 27, cha[3])
    c.hline(2, 12, 28, dw[0])
    c.hline(5, 9, 28, cha[2])
    for cx, cy in ((2, 3), (12, 3), (2, 26), (12, 26)):
        c.set(cx, cy, org[5] if cx == 2 else cha[5])

    # Inner dark rabbet + gilded oval spandrel corners (x=3..11, y=4..25)
    c.hline(3, 11, 4, dw[1])
    for y in range(5, 26):
        for x in range(3, 12):
            c.set(x, y, mid[0] if (x + y) % 2 == 0 else ink[0])

    # Oval gold spandrels at the 4 corners of the canvas
    for sx, sy in ((3, 5), (4, 5), (3, 6), (10, 5), (11, 5), (11, 6),
                   (3, 24), (3, 25), (4, 25), (11, 24), (11, 25), (10, 25)):
        c.set(sx, sy, cha[4] if sx < 7 else cha[2])

    # Pale Victorian Noblewoman inside oval aperture
    # Upswept dark Victorian bouffant/chignon hair + pearl comb (y=6..12)
    c.hline(6, 8, 6, dw[1])
    c.set(7, 6, crm[6])   # pearl hair ornament
    c.set(8, 6, cha[6])   # gold comb glint
    c.hline(5, 9, 7, dw[0])
    c.set(6, 7, wd[2])
    c.hline(4, 10, 8, dw[0])
    c.set(5, 8, wd[1])
    c.set(4, 9, dw[0])
    c.set(5, 9, dw[1])
    c.set(9, 9, dw[0])
    c.set(10, 9, dw[0])
    c.set(5, 10, dw[0])
    c.set(9, 10, dw[0])
    c.set(5, 11, dw[1])
    c.set(9, 11, dw[0])

    # Porcelain-pale serene oval face & slender neck (y=9..14, x=6..8)
    c.hline(6, 8, 9, crm[5])
    c.set(6, 9, crm[6])
    c.hline(6, 8, 10, crm[5])
    c.set(6, 10, ink[0])   # serene dark left eye
    c.set(8, 10, ink[0])   # serene dark right eye
    c.hline(6, 8, 11, crm[6])
    c.set(8, 11, crm[4])
    c.hline(6, 8, 12, crm[5])
    c.set(7, 12, aka[4])   # delicate rose lip
    c.set(7, 13, crm[5])   # chin
    c.set(7, 14, crm[4])   # slender neck
    c.set(6, 14, crm[3])

    # Iconic High Ruffled White Lace Collar / Victorian Jabot (y=15..18, x=4..10)
    c.hline(5, 9, 15, wh[5])
    c.set(6, 15, wh[6])
    c.set(8, 15, wh[6])
    c.hline(4, 10, 16, wh[6])
    c.set(5, 16, wh[4])
    c.set(9, 16, wh[4])
    c.set(7, 16, mp[3])    # ruby cameo brooch at throat!
    c.hline(5, 9, 17, wh[5])
    c.set(7, 17, wh[6])
    c.set(6, 18, wh[4])
    c.set(7, 18, wh[6])
    c.set(8, 18, wh[3])

    # Deep plum-burgundy velvet gown bodice & puffed sleeves (y=18..25)
    for y in range(18, 25):
        for x in range(4, 11):
            if (x, y) in ((6, 18), (7, 18), (8, 18)):
                continue
            if x <= 5:
                c.set(x, y, mp[3] if y < 22 else mp[2])
            elif x >= 9:
                c.set(x, y, mp[1])
            else:
                c.set(x, y, mp[2])
    c.set(6, 23, wh[5])
    c.set(8, 23, wh[4])
    c.set(7, 24, crm[5])
    c.set(6, 24, crm[4])

    c.save("gm-paint-portrait")


# ---------------------------------------------------------------------------
# 5. gm-pew (48x16): 어두운 오크 예배당 긴 의자 (등받이 윗면, 넓은 좌판 윗면, 끝 첨두 판)
# ---------------------------------------------------------------------------
def build_gm_pew(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(48, 16)
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cha = R["cha"]

    # Grounded floor shadow spanning all 3 tiles
    c.hline(2, 46, 15, ink[0])
    c.hline(1, 7, 14, kuro[0])
    c.hline(40, 46, 14, kuro[0])
    c.hline(21, 26, 14, kuro[0])
    c.hline(7, 40, 14, ink[0])

    # Central recessed oak trestle support leg (x=22..25, y=12..14)
    c.fill(22, 12, 25, 14, dw[1])
    c.vline(23, 12, 14, wd[2])
    c.vline(22, 12, 14, dw[0])
    c.vline(25, 12, 14, dw[0])

    # Horizontal Backrest between Gothic end-standards (x=7..40)
    c.hline(7, 40, 1, dw[0])
    # 2px Backrest top plane (y=2..3)
    for x in range(7, 41):
        c.set(x, 2, fw[2] if (x // 5) % 2 == 0 else wd[4])
        c.set(x, 3, fw[3] if x < 34 else fw[2])
    # Backrest front face (y=4..6) with recessed Gothic vertical linenfold panels
    c.hline(7, 40, 4, dw[0])
    for x in range(7, 41):
        is_mullion = (x - 7) % 5 == 0
        c.set(x, 5, wd[2] if is_mullion else dw[2])
        c.set(x, 6, wd[1] if is_mullion else dw[1])

    # Wide 3/4 Oak Seat Plank Top Surface (x=7..40, y=7..10 -> 4px deep flat lit seat!)
    c.hline(7, 40, 7, dw[1])
    for x in range(7, 41):
        grain = (x * 3) % 7 == 0
        c.set(x, 8, fw[3] if grain else wd[5])
        c.set(x, 9, fw[3] if x < 28 else wd[4])
        c.set(x, 10, wd[4] if grain else fw[2])
    # Crisp 1px front seat nose highlight (y=11)
    for x in range(7, 41):
        c.set(x, 11, fw[4] if x < 28 else fw[3])

    # Under-seat overhang shadow & carved Gothic spandrel brackets (y=12..13)
    c.hline(7, 40, 12, dw[0])
    for x in range(7, 41):
        if x in (7, 8, 9, 20, 21, 26, 27, 38, 39, 40):
            c.set(x, 13, dw[2])
        else:
            c.set(x, 13, ink[0])

    # Left & Right Sculpted Pointed-Arch Gothic Pew End-Standards (끝 첨두 판)
    def draw_pew_end(x0: int, is_left: bool) -> None:
        # Pointed Gothic lancet spire peak (y=0..3, tapering 1px -> 3px -> 5px -> 6px)
        cx = x0 + 2
        c.set(cx, 0, dw[0])
        c.set(cx, 1, cha[5] if is_left else cha[4])  # trefoil finial tip
        c.set(cx - 1, 1, dw[0])
        c.set(cx + 1, 1, dw[0])
        c.set(cx - 1, 2, fw[3])
        c.set(cx, 2, fw[4] if is_left else fw[3])
        c.set(cx + 1, 2, wd[2])
        c.set(cx - 2, 2, dw[0])
        c.set(cx + 2, 2, dw[0])
        # Upper lancet gable shoulder (y=3..6, 5px wide: x0..x0+4)
        for y in range(3, 7):
            c.set(x0, y, dw[0])
            c.set(x0 + 4, y, dw[0])
            c.set(x0 + 1, y, fw[3] if is_left else wd[4])  # 3/4 slab thickness
            c.set(x0 + 2, y, dw[2] if y >= 4 else wd[4])   # sunken lancet arch tip
            c.set(x0 + 3, y, dw[1] if y >= 4 else wd[2])
        # Forward armrest/seat projection step (y=7..12, widens 1px at armrest top!)
        for y in range(7, 13):
            c.set(x0, y, dw[0])
            c.set(x0 + 5, y, dw[0])
            if y == 7:
                # Visible 3/4 armrest top ledge!
                c.hline(x0 + 1, x0 + 4, 7, fw[3] if is_left else wd[4])
            else:
                c.set(x0 + 1, y, wd[4] if is_left else wd[3])
                c.set(x0 + 2, y, dw[2])  # sunken gothic tracery panel
                c.set(x0 + 3, y, dw[1])
                c.set(x0 + 4, y, wd[2] if is_left else wd[1])
        # Wide stepped oak base shoe (y=13..14, x0..x0+5)
        c.hline(x0, x0 + 5, 13, wd[3] if is_left else wd[2])
        c.set(x0, 13, dw[0])
        c.set(x0 + 5, 13, dw[0])
        c.hline(x0, x0 + 5, 14, dw[0])

    draw_pew_end(1, True)
    draw_pew_end(41, False)

    c.save("gm-pew")


# ---------------------------------------------------------------------------
# 6. gm-piano (48x32): 검은 그랜드 피아노 (곡선 몸통 윗면, 비스듬히 열린 덮개·속 금 현, 상아 건반, 의자)
# ---------------------------------------------------------------------------
def build_gm_piano(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(48, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    st = R["steel"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    wh = R["white"]
    dw = R["darkwood"]

    # 1. Grounded contact shadows on floor (piano legs, pedal lyre, bench)
    c.hline(6, 40, 26, ink[0])
    c.hline(7, 39, 27, kuro[0])
    c.hline(13, 32, 30, ink[0])
    c.hline(14, 31, 31, kuro[0])
    c.hline(14, 20, 22, ink[0])

    # 2. Rear tail leg (x=15..17, y=17..22)
    c.vline(15, 17, 21, kuro[0])
    c.vline(16, 17, 21, kuro[2])
    c.vline(17, 17, 21, kuro[1])
    c.set(16, 22, cha[4])

    # 3. Curved S-Shaped Grand Piano Body Rim & Exposed Golden Harp (y=5..15)
    s_right = {
        5: 23,
        6: 25,
        7: 27,
        8: 28,
        9: 30,
        10: 33,
        11: 36,
        12: 38,
        13: 39,
        14: 39,
    }
    for y, rx in s_right.items():
        c.set(5, y, kuro[0])
        # Thick 2px 3/4 glossy ebony S-curved bentside rim top!
        c.set(rx, y, kuro[0])
        c.set(rx - 1, y, st[3] if y <= 11 else kuro[3])
        c.set(rx - 2, y, kuro[2])
        for x in range(6, rx - 2):
            if (x + y) % 3 == 0:
                c.set(x, y, cha[6])  # gleaming diagonal brass string
            elif (x + y) % 3 == 1:
                c.set(x, y, cha[4])  # gilded cast-iron harp plate
            else:
                c.set(x, y, org[3])  # bronze soundboard depth

    # Crimson felt damper ribbon & cast-iron soundboard holes inside harp
    c.hline(10, 29, 12, red[2])
    c.hline(12, 35, 13, cha[5])
    for hx in (24, 27, 30, 34):
        c.set(hx, 11, cha[2])

    # Vertical 3/4 outer wall depth along the curved right bentside
    for bx, by in ((26, 7), (27, 8), (28, 9), (30, 10), (33, 11), (36, 12), (38, 13)):
        c.vline(bx, by + 1, min(16, by + 3), kuro[1])
        c.set(bx + 1, min(16, by + 2), kuro[0])

    # 4. Smoothly Sculpted Diagonally Propped-Open Glossy Ebony Lid (y=1..12)
    lid_spans = {
        1: (12, 20),
        2: (9, 23),
        3: (7, 25),
        4: (6, 27),
        5: (5, 29),
        6: (5, 30),
        7: (5, 31),
        8: (5, 30),
        9: (5, 27),
        10: (5, 23),
        11: (5, 18),
        12: (5, 13),
    }
    for y, (lx, rx) in lid_spans.items():
        for x in range(lx, rx + 1):
            if x == lx or y == 1:
                c.set(x, y, kuro[0])
            elif x == rx:
                c.set(x, y, st[3])   # crisp gleaming open lid edge
            elif x == rx - 1:
                c.set(x, y, kuro[3])
            else:
                band = (x + y * 2) % 11
                if band in (0, 1):
                    c.set(x, y, kuro[3])
                elif band == 2:
                    c.set(x, y, st[2])
                else:
                    c.set(x, y, kuro[1] if x < 20 else ink[1])
        if lx + 1 <= rx - 2 and y <= 5:
            c.set(lx + 1, y, st[3])

    # Gleaming diagonal brass prop stick supporting the open lid (x=29..35, y=7..13)
    for px, py in ((30, 8), (31, 9), (32, 10), (33, 11), (34, 12)):
        c.set(px, py, cha[7])
        c.set(px - 1, py, cha[4])

    # 5. Front Horizontal Pinblock Hood (3/4 closed front lid flap: y=13..15) + Music Stand
    # Gives strong 3/4 horizontal top plane right behind the keyboard!
    c.hline(6, 38, 13, kuro[3])
    c.hline(6, 17, 13, st[2])
    c.hline(6, 38, 14, kuro[2])
    c.hline(6, 38, 15, kuro[0])

    # Ornate Music Stand & Open Ivory Score (x=18..26, y=11..14)
    c.hline(17, 27, 11, kuro[0])
    c.fill(18, 12, 21, 14, crm[5])
    c.fill(23, 12, 26, 14, crm[4])
    c.vline(22, 12, 14, kuro[2])
    c.set(19, 12, kuro[3])
    c.set(20, 13, kuro[3])
    c.set(24, 12, kuro[3])
    c.set(25, 13, kuro[3])

    # Twin Gothic brass candle sconces flanking the music desk
    for sx in (14, 30):
        c.set(sx, 14, cha[5])
        c.set(sx, 13, crm[5])
        c.set(sx, 12, org[5])

    # 6. Cheek Blocks & Ivory/Ebony Keyboard Bed (x=5..39, y=15..20)
    for bx0 in (5, 36):
        c.fill(bx0, 15, bx0 + 3, 17, kuro[3])
        c.hline(bx0 + 1, bx0 + 2, 15, st[3])
        c.fill(bx0, 18, bx0 + 3, 20, kuro[1])
        c.vline(bx0, 15, 20, kuro[0])
        c.vline(bx0 + 3, 15, 20, kuro[0])

    for x in range(9, 36):
        c.set(x, 18, wh[6] if x % 2 == 1 else crm[4])
        c.set(x, 17, crm[5] if x % 2 == 1 else crm[3])
        note = (x - 9) % 7
        if note in (0, 2, 4, 5):
            c.set(x, 16, ink[0])
            c.set(x, 17, kuro[1])
        else:
            c.set(x, 16, crm[5])

    c.hline(5, 39, 19, kuro[2])
    c.hline(5, 39, 20, kuro[0])
    c.set(22, 19, cha[6])
    c.set(21, 19, cha[4])
    c.set(23, 19, cha[4])

    # 7. Front Turned Piano Legs & Central Brass Pedal Lyre (y=21..26)
    for lx in (6, 36):
        c.vline(lx, 21, 26, kuro[0])
        c.vline(lx + 1, 21, 25, kuro[3])
        c.vline(lx + 2, 21, 25, kuro[1])
        c.set(lx + 1, 26, cha[6])
        c.set(lx + 2, 26, cha[3])

    c.vline(21, 21, 24, kuro[2])
    c.vline(23, 21, 24, kuro[1])
    c.hline(20, 24, 24, kuro[0])
    c.set(21, 25, cha[6])
    c.set(22, 25, cha[5])
    c.set(23, 25, cha[6])

    # 8. Matching Tufted Crimson Velvet Piano Bench in Front (x=14..30, y=24..30)
    c.hline(15, 29, 23, dw[0])
    c.hline(15, 29, 24, red[3])
    c.hline(16, 24, 24, red[4])
    for x in range(15, 30):
        c.set(x, 25, red[1] if x in (18, 22, 26) else red[2])
        c.set(x, 26, red[3] if x < 25 else red[2])
    c.vline(14, 24, 27, dw[0])
    c.vline(30, 24, 27, dw[0])
    c.hline(15, 29, 27, kuro[1])
    c.set(16, 27, cha[5])
    c.set(28, 27, cha[5])
    for blx in (15, 28):
        c.vline(blx, 28, 30, kuro[0])
        c.vline(blx + 1, 28, 29, kuro[3])
        c.set(blx + 1, 30, cha[4])

    c.save("gm-piano")


# ---------------------------------------------------------------------------
# 7. gm-planter (16x16): 넓은 돌 화분(위에서 보이는 흙 아가리)에 마른 덩굴
# ---------------------------------------------------------------------------
def build_gm_planter(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    ink = R["ink"]
    kuro = R["kuro"]
    stn = R["stone"]
    pv = R["pavement"]
    soil = R["soil"]
    wd = R["wood"]
    dw = R["darkwood"]
    ced = R["cedar"]
    moss = R["moss"]
    brk = R["brick"]
    cha = R["cha"]

    # Grounded shadow
    c.hline(3, 13, 14, ink[0])
    c.hline(4, 12, 15, kuro[0])

    # Clean Sculpted 3/4 Elliptical Stone Urn Rim & Dark Soil Mouth (y=2..6, x=2..13)
    c.hline(4, 11, 2, stn[0])
    c.set(3, 3, stn[0])
    c.set(12, 3, stn[0])
    c.vline(1, 4, 6, stn[0])
    c.vline(14, 4, 6, stn[0])
    # Smooth continuous elliptical stone lip (back arc y=3, sides x=2..3 & 12..13, front lip y=6)
    c.hline(4, 9, 3, stn[5])
    c.hline(10, 11, 3, stn[4])
    c.set(2, 4, stn[5])
    c.set(2, 5, stn[4])
    c.set(3, 6, stn[5])
    c.set(13, 4, stn[3])
    c.set(13, 5, stn[2])
    c.set(12, 6, stn[3])
    # Rich dark soil bed clearly visible inside the open mouth (x=3..12, y=4..5)
    c.hline(3, 12, 4, dw[1])
    c.hline(4, 10, 4, soil[1])
    c.set(5, 4, soil[2])
    c.hline(3, 12, 5, dw[0])
    c.hline(4, 11, 5, soil[0])
    c.set(7, 5, soil[1])
    # Unbroken front elliptical stone rim lip (y=6..7)
    c.hline(4, 9, 6, stn[5])
    c.hline(10, 11, 6, stn[3])
    c.hline(3, 12, 7, stn[2])
    c.hline(9, 12, 7, stn[1])
    c.set(2, 7, stn[0])
    c.set(13, 7, stn[0])

    # Rounded & Fluted Stone Urn Body (y=8..10) + Tapered Neck (y=11) + Plinth Base (y=12..14)
    for y in range(8, 11):
        c.set(2, y, stn[0])
        c.set(13, y, stn[0])
        c.set(3, y, stn[4])
        c.set(4, y, stn[5] if y == 8 else stn[4])
        c.set(5, y, stn[3])
        c.set(6, y, stn[2])   # vertical carved flute
        c.set(7, y, stn[4])
        c.set(8, y, stn[3])
        c.set(9, y, stn[2])   # vertical carved flute
        c.set(10, y, stn[2])
        c.set(11, y, pv[1])
        c.set(12, y, stn[1])

    c.hline(3, 12, 11, stn[0])
    c.hline(4, 7, 11, stn[3])
    c.hline(8, 11, 11, stn[1])

    # Stepped square stone plinth base (y=12..14, x=3..12)
    c.hline(3, 12, 12, stn[4])
    c.hline(8, 12, 12, stn[2])
    c.set(3, 12, stn[0])
    c.set(12, 12, stn[0])
    c.hline(3, 12, 13, stn[2])
    c.hline(8, 12, 13, stn[1])
    c.set(3, 13, stn[0])
    c.set(12, 13, stn[0])
    c.hline(3, 12, 14, stn[0])

    # Damp moss accents on lower stone
    c.set(5, 10, moss[2])
    c.set(4, 12, moss[2])
    c.set(10, 9, moss[1])

    # Gnarled Dry Vines & Shriveled Dead Leaves (asymmetrical so the elliptical stone rim stays super clear!)
    # Forked gnarled dry vine rising out of center-left soil (y=0..4)
    c.set(6, 4, cha[3])
    c.set(6, 3, cha[4])
    c.set(5, 2, cha[5])
    c.set(4, 1, ced[4])
    c.set(7, 2, cha[4])
    c.set(8, 1, cha[5])
    c.set(9, 0, ced[3])
    c.set(5, 1, brk[2])   # shriveled dry russet leaf
    c.set(8, 2, brk[3])

    # Single graceful trailing dead vine draping over right-front rim & down the urn (x=9..12, y=5..12)
    for vx, vy, col in (
        (9, 5, cha[3]),
        (10, 6, cha[4]),   # crosses rim at just ONE clean point on the right!
        (10, 7, cha[5]),
        (9, 8, cha[4]),
        (10, 9, cha[3]),
        (11, 10, cha[4]),
        (11, 11, wd[2]),
    ):
        c.set(vx, vy, col)
    c.set(8, 8, brk[3])   # dry leaf on front vine
    c.set(11, 8, brk[2])

    c.save("gm-planter")


# ---------------------------------------------------------------------------
# 8. gm-pot-shelf (32x32): 벽에 붙인 나무 선반 장 (윗판, 구리 냄비·흙 단지·병, 걸린 국자)
# ---------------------------------------------------------------------------
def build_gm_pot_shelf(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ced = R["cedar"]
    soil = R["soil"]
    cha = R["cha"]
    org = R["orange"]
    st = R["steel"]
    gls = R["glass"]
    fol = R["foliage"]
    mid = R["midori"]
    crm = R["cream"]
    brk = R["brick"]

    # Wall cast shadow on right & under bottom brackets/utensils
    c.vline(30, 5, 29, kuro[0])
    c.vline(31, 6, 28, ink[0])
    c.hline(3, 29, 25, kuro[0])

    # 1. Deep 3/4 Top Wooden Shelf Board (x=2..29, y=3..7 -> 5px visible top plane!)
    c.hline(2, 29, 2, dw[0])
    for y in range(3, 7):
        c.set(2, y, dw[0])
        c.set(29, y, dw[0])
        for x in range(3, 29):
            if y == 5:
                c.set(x, y, wd[2])
            else:
                c.set(x, y, fw[2] if (x + y) % 5 == 0 else wd[4])
    c.hline(2, 29, 7, fw[3])
    c.set(2, 7, dw[0])
    c.set(29, 7, dw[0])
    c.hline(3, 28, 8, dw[0])

    # Props sitting ON TOP of the shelf board (y=0..5)
    c.hline(7, 8, 1, cha[5])
    c.hline(6, 9, 2, brk[4])
    c.fill(6, 3, 9, 4, brk[3])
    c.vline(6, 2, 4, brk[2])
    c.set(7, 3, brk[5])
    c.hline(6, 9, 5, dw[1])

    c.set(23, 0, cha[6])
    c.set(24, 0, cha[4])
    c.hline(23, 24, 1, fol[4])
    c.fill(22, 2, 25, 4, fol[2])
    c.set(22, 2, fol[5])
    c.set(23, 3, fol[4])
    c.vline(25, 2, 4, fol[0])
    c.hline(22, 25, 5, dw[1])

    # 2. Wooden Shelf Carcass, Side Uprights & Recessed Planked Backboard (x=2..29, y=8..24)
    for y in range(8, 25):
        c.set(2, y, dw[0])
        c.set(3, y, wd[4] if y < 20 else wd[3])
        c.set(28, y, wd[2])
        c.set(29, y, dw[0])
        for x in range(4, 28):
            c.set(x, y, dw[0] if x % 6 == 0 else dw[1])

    # Middle Shelf Floor (y=14..16)
    c.hline(4, 27, 14, wd[3])
    c.hline(4, 27, 15, wd[4])
    c.hline(3, 28, 16, fw[3])
    c.hline(4, 27, 17, dw[0])

    # Bottom Shelf Floor (y=22..24)
    c.hline(4, 27, 22, wd[3])
    c.hline(4, 27, 23, wd[4])
    c.hline(2, 29, 24, fw[3])
    c.set(2, 24, dw[0])
    c.set(29, 24, dw[0])

    # Carved wooden wall brackets at bottom left & right (y=25..27)
    for bx in (3, 27):
        c.set(bx, 25, wd[3])
        c.set(bx + 1, 25, wd[2])
        c.set(bx, 26, wd[2])
        c.set(bx + 1, 26, dw[1])
        c.set(bx, 27, dw[0])

    # 3. Upper Compartment Contents (y=8..15)
    # (a) Large Burnished Copper Stockpot with crisp elliptical lid & iron handles (x=5..13, y=8..15)
    c.hline(8, 10, 8, cha[6])
    c.hline(6, 12, 9, org[4])
    c.hline(7, 10, 9, cha[7])
    c.hline(6, 12, 10, org[1])   # crisp dark under-lid seam!
    c.set(7, 10, org[3])
    for y in range(11, 15):
        c.set(6, y, org[3])
        c.set(7, y, org[5])
        c.set(8, y, cha[6])
        c.set(9, y, org[3])
        c.set(10, y, org[2])
        c.set(11, y, org[1])
        c.set(12, y, org[0])
    c.hline(7, 11, 15, dw[0])
    c.set(5, 11, st[3])
    c.set(5, 12, st[1])
    c.set(13, 11, st[2])
    c.set(13, 12, st[0])

    # (b) Medium Copper Saucepan (x=15..22, y=9..15)
    c.hline(16, 19, 10, cha[6])
    c.set(17, 9, cha[5])
    for y in range(11, 15):
        c.set(15, y, org[2])
        c.set(16, y, org[5])
        c.set(17, y, org[4])
        c.set(18, y, org[3])
        c.set(19, y, org[1])
        c.set(20, y, org[0])
    c.set(21, 11, st[3])
    c.set(22, 10, st[4])

    # (c) Tall Glazed Cream Stoneware Jug (x=23..26, y=9..15)
    c.hline(24, 25, 9, cha[5])
    c.hline(24, 25, 10, crm[5])
    for y in range(11, 15):
        c.set(23, y, crm[4])
        c.set(24, y, crm[6])
        c.set(25, y, crm[3])
        c.set(26, y, crm[1])

    # 4. Lower Compartment Contents (y=17..23)
    c.hline(6, 9, 17, crm[4])
    c.hline(6, 9, 18, cha[4])
    for y in range(19, 23):
        c.set(5, y, soil[2])
        c.set(6, y, ced[4])
        c.set(7, y, ced[3])
        c.set(8, y, soil[3])
        c.set(9, y, soil[1])
        c.set(10, y, soil[0])

    c.hline(13, 15, 18, brk[4])
    for y in range(19, 23):
        c.set(12, y, brk[2])
        c.set(13, y, brk[5])
        c.set(14, y, brk[3])
        c.set(15, y, brk[1])
        c.set(16, y, brk[0])

    c.set(19, 17, cha[5])
    c.set(20, 17, cha[4])
    c.hline(19, 20, 18, gls[4])
    for y in range(19, 23):
        c.set(18, y, gls[3])
        c.set(19, y, gls[6] if y == 20 else gls[5])
        c.set(20, y, gls[2])
        c.set(21, y, gls[0])

    c.set(24, 18, cha[6])
    c.hline(24, 25, 19, mid[4])
    for y in range(20, 23):
        c.set(23, y, mid[3])
        c.set(24, y, mid[5])
        c.set(25, y, mid[2])
        c.set(26, y, mid[0])

    # 5. Under-Shelf Wrought-Iron Hook Bar & Hanging Utensils (y=25..31)
    c.hline(5, 26, 25, st[3])
    for hx in (8, 14, 20, 25):
        c.set(hx, 25, st[5])

    c.vline(8, 26, 29, cha[6])
    c.vline(9, 26, 29, kuro[0])
    c.hline(7, 9, 29, cha[5])
    c.set(7, 30, cha[7])
    c.set(8, 30, cha[5])
    c.set(9, 30, cha[3])
    c.hline(7, 9, 31, kuro[0])

    c.vline(14, 26, 28, st[4])
    c.vline(15, 26, 30, kuro[0])
    c.fill(13, 29, 15, 30, st[3])
    c.set(13, 29, st[6])
    c.set(14, 30, st[1])
    c.hline(13, 15, 31, kuro[0])

    c.vline(20, 26, 27, st[4])
    c.hline(19, 21, 27, org[4])
    for y in range(28, 31):
        c.set(18, y, org[4])
        c.set(19, y, cha[6] if y == 28 else org[4])
        c.set(20, y, org[3])
        c.set(21, y, org[2])
        c.set(22, y, org[1])
        c.set(23, y, kuro[0])
    c.hline(19, 22, 31, kuro[0])

    c.vline(25, 26, 28, cha[5])
    c.set(24, 29, cha[6])
    c.set(25, 29, cha[4])
    c.set(26, 29, kuro[0])
    c.set(25, 30, kuro[0])

    c.save("gm-pot-shelf")


# ---------------------------------------------------------------------------
# 9. gm-pumpkin-lantern (16x16): 눈·입을 파낸 큰 호박 속에서 촛불이 깜빡인다(꼭지 윗면)
# ---------------------------------------------------------------------------
def build_gm_pumpkin_lantern(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    ink = R["ink"]
    kuro = R["kuro"]
    org = R["orange"]
    cha = R["cha"]
    brk = R["brick"]
    crm = R["cream"]
    wd = R["wood"]
    moss = R["moss"]

    # Grounded shadow + warm flickering candlelight spill on ground
    c.hline(3, 13, 14, ink[0])
    c.hline(4, 12, 15, kuro[0])
    c.set(6, 14, org[1])
    c.set(7, 14, org[2])
    c.set(8, 14, org[2])
    c.set(9, 14, org[1])

    # Squat 5-lobed pumpkin contour (x=1..14, y=2..13)
    c.hline(4, 11, 2, brk[0])
    c.set(3, 3, brk[0])
    c.set(12, 3, brk[0])
    c.set(2, 4, brk[0])
    c.set(13, 4, brk[0])
    c.vline(1, 5, 11, brk[0])
    c.vline(14, 5, 11, brk[0])
    c.set(2, 12, brk[0])
    c.set(13, 12, brk[0])
    c.hline(3, 12, 13, brk[0])

    # Fill 3/4 top crown (y=3..5, warm lit top) & deeper Gothic autumn rind front (y=6..12)
    # Deeper front rind makes the blazing candle-lit eyes & grin POP with dramatic contrast!
    for y in range(3, 13):
        for x in range(2, 14):
            if (x in (2, 13) and y in (3, 4, 12)):
                continue
            if x in (4, 8, 11) and y >= 5:
                c.set(x, y, org[1] if x < 11 else org[0])  # deep rib grooves
            elif y <= 4:
                c.set(x, y, org[4] if x < 8 else org[3])    # lit 3/4 top crown!
            elif y == 5:
                c.set(x, y, org[3] if x < 9 else org[2])
            elif x <= 3:
                c.set(x, y, org[3] if y < 9 else org[2])
            elif x >= 12:
                c.set(x, y, org[0])
            else:
                c.set(x, y, org[2] if y < 10 else org[1])

    # Upper-left crown specular highlights
    c.set(4, 3, cha[6])
    c.set(5, 3, org[4])
    c.set(3, 5, org[4])

    # Sunken stem pit on 3/4 top crown & curling woody stem (꼭지 윗면, y=1..4)
    c.hline(6, 9, 3, org[1])
    c.set(7, 4, org[1])
    c.set(8, 4, org[1])
    c.set(7, 3, moss[2])
    c.set(8, 3, wd[2])
    c.set(7, 2, moss[3])
    c.set(8, 2, wd[3])
    c.set(8, 1, moss[3])
    c.set(9, 1, wd[4])
    c.set(10, 1, wd[2])

    # Blazing Carved Face with 1px dark upper cut-edge so inner flame glows intensely!
    # Left triangular eye (x=4..6, y=6..8)
    c.set(5, 6, brk[0])   # dark upper cut rind edge
    c.set(4, 7, org[5])
    c.set(5, 7, crm[6])   # white-hot flickering candle flame!
    c.set(6, 7, org[5])
    c.hline(4, 6, 8, org[4])

    # Right triangular eye (x=9..11, y=6..8)
    c.set(10, 6, brk[0])  # dark upper cut rind edge
    c.set(9, 7, org[5])
    c.set(10, 7, crm[6])  # white-hot candle core!
    c.set(11, 7, org[4])
    c.hline(9, 11, 8, org[4])

    # Carved nose triangle (x=7..8, y=8..9)
    c.set(7, 8, brk[0])
    c.set(7, 9, org[5])
    c.set(8, 9, org[4])

    # Wicked Jagged Jack-o'-Lantern Grin (x=4..11, y=10..12)
    c.hline(5, 10, 9, org[0])  # upper mouth shadow cut
    c.set(3, 10, org[4])
    c.set(12, 10, org[3])
    for gx in range(4, 12):
        if gx in (6, 9):
            # Dark pumpkin fangs silhouette jutting into blazing candle flame!
            c.set(gx, 10, brk[0])
            c.set(gx, 11, org[5])
        else:
            c.set(gx, 10, crm[6] if gx in (7, 8) else org[5])
            c.set(gx, 11, crm[6] if gx in (5, 7, 8, 10) else org[5])
    # Fire-lit lower carved lip thickness (y=12)
    c.hline(5, 10, 12, org[3])
    c.set(7, 12, org[4])
    c.set(8, 12, org[4])

    c.save("gm-pumpkin-lantern")


# ---------------------------------------------------------------------------
# 10. gm-reeds-dead (16x16): 연못가 마른 갈대 다발(누런 이삭)
# ---------------------------------------------------------------------------
def build_gm_reeds_dead(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    moss = R["moss"]
    soil = R["soil"]

    # Damp pondside mud & mossy root crown at base (x=3..13, y=13..15)
    c.hline(3, 13, 14, ink[0])
    c.hline(4, 12, 15, kuro[0])
    c.hline(4, 12, 13, moss[0])
    c.set(5, 13, moss[1])
    c.set(8, 13, soil[1])
    c.set(11, 13, moss[1])
    c.set(6, 14, dw[1])
    c.set(9, 14, moss[0])

    # Back darker reed stems & bent broken stalk for natural 3/4 clump depth
    for sx, sy in ((6, 8), (6, 9), (6, 10), (6, 11), (6, 12),
                   (9, 7), (9, 8), (9, 9), (9, 10), (9, 11), (9, 12)):
        c.set(sx, sy, dw[2])

    # Bent broken dry stalk on right (x=10..14, y=9..12)
    for bx, by, col in (
        (10, 11, wd[3]), (11, 10, cha[4]), (12, 9, cha[5]),
        (13, 10, cha[4]), (14, 11, ced[3])
    ):
        c.set(bx, by, col)

    # Graceful arching dry reed blades fanning left & right
    for bx, by, col in (
        (5, 12, cha[4]), (4, 11, cha[5]), (3, 10, cha[6]), (2, 10, ced[4]), (1, 11, wd[3]),
        (7, 11, wd[2]), (8, 10, cha[4]), (11, 12, cha[4]), (12, 11, cha[5]), (13, 12, wd[2]),
    ):
        c.set(bx, by, col)

    # Organic wind-fanned dry stalks (NOT parallel vertical posts!)
    # Stalk A: leans gently left from root x=6 -> x=3 (y=5..13)
    for sx, sy in ((6, 13), (5, 12), (5, 11), (5, 10), (4, 9), (4, 8), (4, 7), (3, 6)):
        c.set(sx, sy, cha[5] if sy < 10 else cha[4])

    # Stalk B: tall central stalk curving slightly x=7 -> x=7 -> x=8 (y=4..13)
    for sx, sy in ((7, 13), (7, 12), (7, 11), (7, 10), (7, 9), (7, 8), (7, 7), (7, 6), (7, 5)):
        c.set(sx, sy, cha[5])

    # Stalk C: right stalk leaning gently right from root x=9 -> x=11 (y=5..13)
    for sx, sy in ((9, 13), (9, 12), (10, 11), (10, 10), (10, 9), (10, 8), (11, 7), (11, 6)):
        c.set(sx, sy, cha[4])

    # Lush Feathery Buff-Yellow Reed Plumes & Cattail Heads (누런 이삭!)
    # Plume A (left leaning feathery plume: x=2..4, y=2..6)
    c.set(2, 2, cha[7])
    c.set(3, 2, ced[5])
    c.set(2, 3, cha[6])
    c.set(3, 3, cha[7])
    c.set(4, 3, ced[6])
    c.set(3, 4, cha[7])
    c.set(4, 4, cha[5])
    c.set(3, 5, cha[5])
    c.set(4, 5, cha[4])

    # Plume B (tallest golden-buff windswept plume curving right at tip: x=6..9, y=0..5)
    c.set(8, 0, cha[7])
    c.set(9, 0, ced[6])
    c.set(7, 1, cha[7])
    c.set(8, 1, ced[6])
    c.set(6, 2, cha[6])
    c.set(7, 2, cha[7])
    c.set(8, 2, cha[5])
    c.set(6, 3, cha[7])
    c.set(7, 3, cha[6])
    c.set(8, 3, ced[5])
    c.set(7, 4, cha[5])
    c.set(8, 4, cha[4])

    # Plume C (right velvety brown cattail bursting with pale buff seed fluff: x=10..13, y=2..6)
    c.set(12, 2, cha[6])
    c.set(11, 3, cha[3])  # dark brown cattail spadix
    c.set(12, 3, cha[2])
    c.set(13, 3, ced[6])  # bursting seed down
    c.set(10, 4, cha[7])  # sunlit seed fluff
    c.set(11, 4, cha[3])
    c.set(12, 4, cha[2])
    c.set(13, 4, cha[6])
    c.set(11, 5, cha[3])
    c.set(12, 5, cha[5])

    # Foreground short lower plume (x=8..9, y=6..8) for rich cluster volume
    c.set(8, 6, cha[7])
    c.set(9, 6, ced[5])
    c.set(8, 7, cha[6])
    c.set(8, 8, cha[4])

    c.save("gm-reeds-dead")


def main() -> None:
    ramps = load_ramps()
    build_gm_museum_bench(ramps)
    build_gm_paint_cursed(ramps)
    build_gm_paint_landscape(ramps)
    build_gm_paint_portrait(ramps)
    build_gm_pew(ramps)
    build_gm_piano(ramps)
    build_gm_planter(ramps)
    build_gm_pot_shelf(ramps)
    build_gm_pumpkin_lantern(ramps)
    build_gm_reeds_dead(ramps)
    print(f"Generated 10 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
