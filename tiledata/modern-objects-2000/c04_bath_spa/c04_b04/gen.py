#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — c04_b04 (수건·욕실 매트·세면 소품 10종).

All colors strictly locked to harness/object-gen-v2/palettes/fable-city.json.
Binary alpha (0 or 255), 0 pure-black (#000000) pixels, material-colored outlines,
top-left warm light, authentic Form-Class A/C 3/4 orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# 1. mo2k-c04-towel-warmer-rail (2x2 = 32x32, FormClass C)
def draw_towel_warmer_rail() -> Path:
    c = Canvas(2, 2)
    gold = R["yellow"]
    straw = R["straw"]
    cream = R["cream"]
    kinari = R["kinari"]
    midori = R["midori"]
    pave = R["pavement"]
    orange = R["orange"]

    # Subtle wall drop shadow behind ladder rails
    for x in (7, 28):
        c.vline(x, 3, 29, pave[2])
    for ry in (5, 10, 15, 21, 26):
        c.hline(7, 26, ry + 1, pave[2])

    # 4 Symmetrical Wall Mounting Brackets (projecting cleanly behind/around rails)
    for bx in (3, 25):
        for by in (4, 24):
            c.rect(bx, by, bx + 3, by + 2, gold[1])
            c.hline(bx, bx + 3, by, gold[4])
            c.set(bx + 1, by + 1, gold[3])

    # Brushed-gold vertical side rails (3px rounded metallic tube shading: x=4..6 and x=25..27)
    for lx in (4, 25):
        c.vline(lx, 2, 29, gold[1])       # left dark edge
        c.vline(lx + 1, 2, 29, gold[4])   # warm sunlit brass core
        c.vline(lx + 2, 2, 29, gold[2])   # right shaded cylinder side
        # Top rounded 3/4 cap on each vertical tube
        c.set(lx, 2, gold[2])
        c.set(lx + 1, 1, gold[3])
        c.set(lx + 1, 2, gold[5])
        c.set(lx + 2, 2, gold[2])
        # Bottom end cap
        c.hline(lx, lx + 2, 29, gold[0])

    # 5 Horizontal heated gold rungs across x=6..25
    for ry in (5, 10, 15, 21, 26):
        c.hline(6, 25, ry - 1, gold[5])   # top sunlit highlight
        c.hline(6, 25, ry, gold[3])       # warm gold middle
        c.hline(6, 25, ry + 1, gold[1])   # bottom tube shadow
        c.hline(7, 10, ry - 1, straw[5])  # left specular metallic sheen

    # Smart thermostat power module at bottom-right rail (x=24..28, y=27..30)
    c.rect(24, 27, 28, 30, R["steel"][1])
    c.rect(25, 27, 27, 28, R["steel"][4])  # 3/4 top bevel of switch box
    c.set(26, 29, orange[4])               # warm glowing heater LED
    c.set(27, 29, R["red"][4])

    # --- Towel 1 (Left, draped over Rung 1 at y=4..19, x=7..15): Fluffy Cream Bath Towel ---
    c.vline(16, 6, 19, pave[2])
    c.hline(8, 16, 19, pave[2])
    c.rect(7, 4, 15, 18, kinari[0])
    # 3/4 rounded top fold looping thickly over top heated bar (y=3..6)
    c.hline(8, 14, 3, kinari[1])
    c.hline(8, 14, 4, cream[6])   # bright top fold crest
    c.hline(8, 14, 5, cream[5])   # 3/4 curved upper surface
    c.hline(8, 14, 6, cream[4])
    # Front hanging terry cloth body (y=7..17)
    c.rect(8, 7, 14, 17, cream[5])
    c.vline(8, 5, 17, cream[6])   # left sunlit fold
    c.vline(10, 7, 15, cream[4])  # soft pleat valley
    c.vline(11, 6, 16, cream[6])  # center ridge
    c.vline(13, 7, 17, cream[3])  # right fold valley
    c.vline(14, 5, 17, kinari[2]) # right shaded edge
    # Woven jacquard dobby border band near bottom hem (y=15..16)
    c.hline(8, 14, 15, straw[3])
    c.set(9, 15, gold[4])
    c.set(11, 15, gold[4])
    c.set(13, 15, gold[4])
    c.hline(8, 14, 16, cream[4])
    # Layered back towel flap peeking 1px below front hem
    c.hline(9, 14, 18, kinari[2])
    c.hline(8, 15, 19, kinari[0])

    # --- Towel 2 (Right, draped over Rung 2 at y=9..24, x=15..23): Plush Sage Towel ---
    c.vline(24, 11, 24, pave[2])
    c.rect(15, 9, 23, 24, midori[1])
    # 3/4 thick folded top crest over Rung 2 (y=8..11)
    c.hline(16, 22, 8, midori[2])
    c.hline(16, 22, 9, midori[7])   # sunlit top loop
    c.hline(16, 22, 10, midori[6])  # 3/4 upper fold plane
    c.hline(16, 22, 11, midori[5])
    # Hanging front towel body (y=12..23)
    c.rect(16, 12, 22, 23, midori[5])
    c.vline(16, 10, 23, midori[6])
    c.vline(18, 12, 22, midori[4])
    c.vline(19, 11, 22, midori[6])
    c.vline(21, 12, 23, midori[3])
    c.vline(22, 10, 23, midori[3])
    for tx, ty in ((17, 14), (20, 15), (17, 18), (20, 19)):
        c.set(tx, ty, midori[6])
    # Cream woven spa stripe near bottom hem (y=21)
    c.hline(16, 22, 21, cream[5])
    c.set(22, 21, cream[3])
    c.hline(16, 22, 22, midori[4])
    c.hline(16, 22, 23, midori[3])

    return c.save("mo2k-c04-towel-warmer-rail")


# 2. mo2k-c04-towel-rack-stand (2x2 = 32x32, FormClass C)
def draw_towel_rack_stand() -> Path:
    c = Canvas(2, 2)
    cedar = R["cedar"]
    wood = R["wood"]
    navy = R["navy"]
    blue = R["blue"]
    white = R["white"]
    cream = R["cream"]
    kinari = R["kinari"]
    asphalt = R["asphalt"]

    # Ground contact shadow beneath freestanding base runners (3/4 depth footprint)
    c.rect(3, 28, 29, 30, asphalt[1])
    c.hline(4, 28, 30, asphalt[0])

    # Bottom slatted bamboo shelf connecting back rail (y=24) to front rail (y=28)
    c.rect(4, 24, 27, 28, wood[1])
    for sy, col in ((24, cedar[4]), (25, cedar[5]), (26, wood[2]), (27, cedar[5])):
        c.hline(5, 26, sy, col)
    c.hline(4, 27, 28, wood[2])

    # Left & Right side base skids showing front-to-back 3/4 depth (x=2..5 and x=26..29)
    c.rect(2, 25, 5, 29, wood[1])
    c.hline(3, 4, 25, cedar[5])
    c.hline(3, 4, 26, cedar[4])
    c.rect(26, 25, 29, 29, wood[1])
    c.hline(27, 28, 25, cedar[4])
    c.hline(27, 28, 26, cedar[3])

    # --- Rear Tall Bamboo Bar Frame (higher & slightly inset: x=5..26, top bar y=3..5) ---
    c.vline(5, 3, 25, wood[2])
    c.vline(6, 3, 25, cedar[4])
    c.vline(25, 3, 25, cedar[3])
    c.vline(26, 3, 25, wood[1])
    c.hline(5, 26, 2, wood[2])
    c.hline(5, 26, 3, cedar[6])
    c.hline(5, 26, 4, cedar[4])
    c.hline(6, 25, 5, wood[2])

    # --- Back Towel (Oatmeal striped bath sheet on Rear Bar: x=14..24, y=2..23) ---
    c.rect(14, 2, 24, 23, kinari[0])
    c.hline(15, 23, 2, cream[6])
    c.hline(15, 23, 3, cream[5])
    c.hline(15, 23, 4, kinari[3])
    c.rect(15, 5, 23, 22, kinari[4])
    c.vline(15, 3, 22, cream[5])
    c.vline(18, 5, 22, kinari[3])
    c.vline(19, 5, 22, cream[5])
    c.vline(22, 4, 22, kinari[2])
    c.vline(23, 3, 22, kinari[2])
    c.hline(15, 23, 18, cedar[3])
    c.hline(15, 23, 20, cedar[4])
    for fx in range(15, 24, 2):
        c.set(fx, 23, cream[5])
        c.set(fx + 1 if fx + 1 <= 23 else fx, 23, kinari[1])

    # --- Front Lower Stepped Bamboo Bar Frame (forward & wider: x=2..29, bar y=8..10) ---
    c.hline(14, 24, 11, kinari[1])
    c.vline(2, 8, 28, wood[1])
    c.vline(3, 8, 28, cedar[6])
    c.vline(4, 8, 28, cedar[3])
    for ny in (14, 20):
        c.hline(2, 4, ny, wood[2])
        c.set(3, ny + 1, cedar[6])
    c.vline(27, 8, 28, cedar[5])
    c.vline(28, 8, 28, cedar[3])
    c.vline(29, 8, 28, wood[0])
    for ny in (14, 20):
        c.hline(27, 29, ny, wood[2])
        c.set(27, ny + 1, cedar[5])

    c.hline(3, 28, 7, wood[1])
    c.hline(3, 28, 8, cedar[6])
    c.hline(3, 28, 9, cedar[4])
    c.hline(4, 27, 10, wood[1])

    # --- Front Towel (Striped Navy & Crisp White Bath Sheet on Front Bar: x=6..17, y=7..26) ---
    c.hline(7, 17, 26, wood[1])
    c.rect(6, 7, 17, 25, navy[0])
    c.hline(7, 16, 6, navy[1])
    c.hline(7, 16, 7, blue[4])    # bright sunlit top crest
    c.hline(7, 16, 8, blue[3])    # 3/4 upper fold plane
    c.hline(7, 16, 9, navy[3])
    c.rect(7, 10, 16, 24, navy[2])
    c.vline(7, 8, 24, blue[3])
    c.vline(8, 9, 24, navy[3])
    c.vline(10, 10, 24, navy[1])
    c.vline(11, 9, 24, blue[3])
    c.vline(12, 10, 24, navy[3])
    c.vline(14, 10, 24, navy[1])
    c.vline(16, 8, 24, navy[1])
    for sy in (12, 16, 21, 22):
        c.hline(7, 16, sy, white[5])
        c.set(7, sy, white[6])
        c.set(11, sy, white[6])
        c.set(10, sy, white[3])
        c.set(14, sy, white[3])
        c.set(16, sy, white[2])

    return c.save("mo2k-c04-towel-rack-stand")


# 3. mo2k-c04-bath-mat-diatom (2x1 = 32x16, FormClass A)
def draw_bath_mat_diatom() -> Path:
    c = Canvas(2, 1)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground contact shadow (bottom & right 1px)
    c.hline(3, 30, 14, pv[1])
    c.vline(30, 4, 14, pv[1])

    # Outer slab silhouette with crisp 1px chamfered corners (x=2..29, y=2..13)
    c.rect(2, 3, 29, 12, st[2])
    c.hline(3, 28, 2, st[2])
    c.hline(3, 28, 13, st[1])

    # 3/4 Top pale-grey diatomite stone face (y=3..10 -> 8px deep flat stone surface)
    c.rect(3, 3, 28, 10, cw[4])
    c.hline(3, 28, 3, wh[6])
    c.vline(3, 3, 10, wh[5])

    # Subtle natural diatomite mineral pores
    for sx, sy in ((6, 4), (15, 4), (24, 4), (7, 9), (18, 9), (26, 9)):
        c.set(sx, sy, cw[5])

    # Sleek modern Japanese spa diatomite machined channels:
    # Full-width parallel horizontal drainage grooves + asymmetric right accent channel
    for gy in (5, 8):
        c.hline(5, 26, gy, cw[2])
        c.hline(5, 26, gy + 1, wh[5])
    c.vline(22, 4, 9, cw[2])
    c.vline(23, 4, 9, wh[5])

    # Signature detail: pair of subtle damp water-absorbed footprint marks on left-center!
    # Left damp footprint (x=9..10, y=6..7) & right damp footprint (x=13..14, y=6..7)
    c.rect(9, 6, 10, 7, cw[3])
    c.set(9, 5, cw[1])
    c.rect(13, 6, 14, 7, cw[3])
    c.set(14, 8, cw[1])

    # Crisp 1px front bevel highlight + 2px vertical stone slab front edge (y=11..12)
    c.hline(3, 28, 10, wh[5])
    c.hline(3, 28, 11, cw[2])
    c.hline(3, 28, 12, cw[1])
    c.set(3, 11, cw[3])
    c.set(28, 11, cw[1])

    return c.save("mo2k-c04-bath-mat-diatom")


# 4. mo2k-c04-bath-mat-waffle (2x1 = 32x16, FormClass A)
def draw_bath_mat_waffle() -> Path:
    c = Canvas(2, 1)
    cream = R["cream"]
    kinari = R["kinari"]
    midori = R["midori"]
    pv = R["pavement"]

    # Ground contact shadow underneath rug & tassels
    c.hline(3, 29, 14, pv[1])
    c.vline(30, 5, 13, pv[2])

    # Short cotton fringe tassels on left (x=1..2) & right (x=29..30) ends
    for ty in (4, 6, 8, 10, 12):
        c.hline(1, 2, ty, cream[5])
        c.set(1, ty + 1 if ty + 1 <= 13 else ty, kinari[1])
        c.hline(29, 30, ty, cream[4])
        c.set(30, ty + 1 if ty + 1 <= 13 else ty, pv[1])

    # Main plush bath rug outline with soft rounded fabric corners (x=3..28, y=2..13)
    c.rect(4, 2, 27, 13, midori[2])
    c.rect(3, 3, 28, 12, midori[2])

    # Sage-green woven cotton piping border frame around 3/4 top face (y=3..10)
    c.rect(4, 3, 27, 10, midori[5])
    c.hline(4, 27, 3, midori[6])
    c.vline(4, 3, 10, midori[6])
    c.vline(27, 3, 10, midori[4])

    # Inner plush cream waffle-weave field (x=6..25, y=4..9)
    c.rect(6, 4, 25, 9, cream[5])
    for wy in (4, 6, 8):
        c.hline(6, 25, wy, cream[6])  # sunlit waffle horizontal rib
        for wx in range(6, 25, 2):
            c.set(wx, wy + 1, cream[6])       # vertical waffle rib
            c.set(wx + 1, wy + 1, kinari[2])  # recessed honeycomb pocket shadow

    # Thick plush 3/4 front rolled cotton binding edge (y=11..12)
    c.hline(4, 27, 11, midori[4])
    c.hline(4, 27, 12, midori[3])
    for sx in range(5, 27, 2):
        c.set(sx, 11, midori[5])

    return c.save("mo2k-c04-bath-mat-waffle")


# 5. mo2k-c04-scale-smart-body (1x1 = 16x16, FormClass A)
def draw_scale_smart_body() -> Path:
    c = Canvas(1, 1)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    tl = R["teal"]
    asphalt = R["asphalt"]

    # Ground contact shadow (rounded square footprint)
    c.hline(3, 14, 14, asphalt[1])
    c.vline(14, 4, 13, asphalt[1])

    # Outer rounded-corner smart scale frame (x=1..13, y=2..13)
    c.rect(2, 2, 12, 13, st[2])
    c.rect(1, 3, 13, 12, st[2])

    # 3/4 Tempered white glass top surface (x=2..12, y=3..10 -> 8px deep top plane)
    c.rect(2, 3, 12, 10, cw[5])
    c.hline(2, 12, 3, wh[6])
    c.vline(2, 3, 10, wh[6])
    for d in range(5):
        c.set(3 + d, 8 - d, wh[6])
        c.set(4 + d, 8 - d, wh[6])

    # Top-center black OLED digital readout window (x=4..10, y=4..5)
    c.rect(4, 4, 10, 5, gl[0])
    # 3 Crisp glowing cyan weight digits separated by dark pixel gaps
    c.set(5, 4, gl[6])
    c.set(5, 5, tl[5])
    c.set(7, 4, gl[6])
    c.set(7, 5, tl[5])
    c.set(9, 4, tl[5])
    c.set(9, 5, gl[6])

    # 4 Brushed-steel InBody bio-impedance foot electrodes (2 left, 2 right)
    c.rect(3, 6, 5, 7, st[4])
    c.set(3, 6, st[6])
    c.rect(9, 6, 11, 7, st[4])
    c.set(9, 6, st[6])
    c.set(7, 8, st[5])  # center ITO metallic badge
    c.rect(3, 9, 5, 10, st[4])
    c.set(3, 9, st[6])
    c.rect(9, 9, 11, 10, st[4])
    c.set(9, 9, st[6])

    # Crisp front glass bevel + 2px sleek white/silver scale chassis edge (y=11..12)
    c.hline(2, 12, 11, cw[3])
    c.hline(2, 12, 12, cw[1])
    c.set(2, 11, cw[4])
    c.set(3, 13, asphalt[0])
    c.set(11, 13, asphalt[0])

    return c.save("mo2k-c04-scale-smart-body")


# 6. mo2k-c04-bath-stool-wood (1x1 = 16x16, FormClass A)
def draw_bath_stool_wood() -> Path:
    c = Canvas(1, 1)
    cedar = R["cedar"]
    wood = R["wood"]
    orange = R["orange"]
    gl = R["glass"]
    wh = R["white"]
    tl = R["teal"]
    asphalt = R["asphalt"]

    # Ground contact shadows for stool & foreground hinoki washbowl
    c.hline(6, 15, 12, asphalt[1])
    c.hline(2, 10, 14, asphalt[1])

    # --- Hinoki Wood Bath Stool (x=4..14, y=1..11) ---
    # Stool sturdy block legs (left leg x=5..7, right leg x=11..14)
    c.rect(5, 6, 7, 11, wood[1])
    c.vline(6, 6, 10, cedar[3])
    c.rect(11, 6, 14, 11, wood[1])
    c.vline(12, 6, 10, cedar[5])
    c.vline(13, 6, 10, cedar[3])
    c.hline(7, 11, 8, wood[2])        # under-seat cross stretcher

    # Stool 3/4 rectangular hinoki top slab (x=4..14, y=1..6 -> 5px deep top + front apron!)
    c.rect(4, 1, 14, 6, wood[1])
    c.rect(5, 2, 13, 4, cedar[5])     # warm fragrant cedar top plane
    c.hline(5, 13, 2, cedar[6])       # sunlit back-top edge
    c.hline(7, 9, 3, wood[3])         # center hinoki drainage hand-slot!
    c.hline(5, 13, 5, cedar[3])       # 1px front seat thickness face

    # Folded white & mint spa washcloth neatly draped over right edge of stool (x=10..13, y=2..7)
    c.rect(10, 2, 13, 7, tl[2])
    c.rect(10, 2, 12, 4, wh[6])       # 3/4 cloth top plane on seat
    c.vline(12, 2, 6, wh[5])
    c.rect(10, 5, 12, 6, tl[5])       # mint-striped washcloth front hang

    # --- Matching Round Hinoki Wooden Washbowl (foreground-left: x=1..9, y=7..14) ---
    # Elliptical 3/4 open bowl top (y=7..10 -> 4px ellipse top)
    c.hline(3, 7, 7, wood[2])
    c.hline(2, 8, 8, cedar[6])        # sunlit back wooden rim
    c.hline(2, 8, 9, cedar[5])
    # Shimmering warm bathwater inside the bowl ellipse
    c.hline(3, 7, 8, gl[5])
    c.set(4, 8, wh[6])                # crisp water sparkle
    c.hline(3, 7, 9, tl[4])
    c.hline(2, 8, 10, cedar[6])       # front elliptical wooden rim
    c.set(2, 10, cedar[4])
    c.set(8, 10, cedar[4])
    # Curved cedar stave barrel wall (y=11..13) + shiny copper binding hoop!
    c.vline(1, 8, 12, wood[1])
    c.vline(9, 8, 12, wood[1])
    c.hline(2, 8, 11, cedar[4])
    c.set(3, 11, cedar[5])
    c.hline(2, 8, 12, orange[4])      # copper/brass hoop band
    c.set(3, 12, orange[5])
    c.set(7, 12, orange[2])
    c.hline(2, 8, 13, cedar[3])
    c.hline(3, 7, 14, wood[1])

    return c.save("mo2k-c04-bath-stool-wood")


# 7. mo2k-c04-shower-caddy-tier (1x2 = 16x32, FormClass C)
def draw_shower_caddy_tier() -> Path:
    c = Canvas(1, 2)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]
    pk = R["pink"]
    org = R["orange"]
    crm = R["cream"]
    bl = R["blue"]
    yl = R["yellow"]
    asphalt = R["asphalt"]

    # Ground contact shadow beneath corner caddy legs
    c.hline(3, 13, 30, asphalt[1])

    # Top curved stainless arch & rear corner spine (x=7..8, y=1..28)
    c.hline(6, 9, 1, st[5])
    c.set(7, 1, wh[6])                # top chrome hook glint
    c.hline(4, 5, 2, st[5])
    c.hline(10, 11, 2, st[3])
    c.vline(3, 3, 5, st[5])
    c.vline(12, 3, 5, st[3])
    c.vline(7, 2, 28, st[2])          # rear corner spine rod

    # Left & Right front vertical stainless support rods (x=2..3 and x=12..13)
    for y in range(4, 30):
        c.set(2, y, st[2])
        c.set(3, y, st[5])            # sunlit left rod
        c.set(12, y, st[4])
        c.set(13, y, st[1])           # shaded right rod
    c.rect(2, 29, 3, 30, asphalt[0])
    c.rect(12, 29, 13, 30, asphalt[0])

    def draw_wire_basket_back(ty: int) -> None:
        c.hline(4, 11, ty, st[3])
        c.rect(3, ty + 1, 12, ty + 3, st[2])
        c.hline(4, 11, ty + 2, st[3])

    def draw_wire_basket_front(ty: int) -> None:
        c.hline(2, 13, ty + 2, st[6]) # bright chrome front guardrail wire
        c.set(12, ty + 2, st[4])
        c.hline(3, 12, ty + 4, st[5]) # lower basket tray rim
        c.hline(3, 12, ty + 5, st[1]) # basket underside shadow
        for wx in (5, 8, 10):
            c.set(wx, ty + 3, st[4])

    # --- TIER 1 (Top Basket, y=7..12): Teal Shampoo Pump + Pink Conditioner Pump ---
    draw_wire_basket_back(7)
    c.hline(4, 6, 3, wh[6])           # shampoo pump head & left nozzle beak
    c.set(5, 4, st[4])
    c.rect(4, 5, 7, 10, tl[3])
    c.vline(4, 5, 10, tl[4])
    c.vline(5, 5, 10, tl[5])
    c.rect(5, 7, 6, 8, wh[6])
    c.vline(7, 5, 10, tl[1])

    c.hline(9, 11, 4, wh[6])          # conditioner pump head & right nozzle beak
    c.rect(8, 5, 11, 10, pk[3])
    c.vline(8, 5, 10, pk[5])
    c.rect(9, 7, 10, 8, crm[6])
    c.vline(11, 5, 10, pk[1])
    draw_wire_basket_front(7)

    # --- TIER 2 (Middle Basket, y=15..20): Amber Body-Wash Pump + Cream Cleanser Tube ---
    draw_wire_basket_back(15)
    c.hline(4, 6, 12, asphalt[1])     # matte-black apothecary pump spout
    c.rect(4, 13, 7, 18, org[2])
    c.vline(4, 13, 18, org[4])
    c.rect(5, 15, 6, 16, crm[6])
    c.vline(7, 13, 18, org[0])

    c.hline(8, 11, 13, crm[6])        # crimped facial cleanser tube top
    c.rect(8, 14, 11, 17, crm[5])
    c.vline(8, 14, 17, wh[6])
    c.set(9, 15, tl[4])
    c.hline(9, 10, 18, cw[3])
    draw_wire_basket_front(15)

    # --- TIER 3 (Bottom Basket, y=23..28): Blue Scrub Jar + Fluffy Yellow Bath Pouf ---
    draw_wire_basket_back(23)
    c.hline(4, 7, 21, st[6])
    c.hline(4, 7, 22, st[3])
    c.rect(4, 23, 7, 26, bl[3])
    c.vline(4, 23, 26, bl[5])
    c.set(5, 24, wh[6])
    c.vline(7, 23, 26, bl[1])

    c.rect(8, 22, 11, 26, yl[3])
    c.hline(9, 10, 21, yl[5])
    c.set(8, 22, yl[5])
    c.set(10, 23, yl[5])
    c.set(9, 24, yl[4])
    c.set(11, 24, yl[2])
    draw_wire_basket_front(23)

    return c.save("mo2k-c04-shower-caddy-tier")


# 8. mo2k-c04-bath-slippers-pair (1x1 = 16x16, FormClass A)
def draw_bath_slippers_pair() -> Path:
    c = Canvas(1, 1)
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    asphalt = R["asphalt"]

    def draw_one_slipper(x0: int, y0: int) -> None:
        # 6x11 pastel-blue EVA open-toe bathroom drainage slipper in 3/4 view
        c.hline(x0 + 1, x0 + 5, y0 + 11, asphalt[1])
        c.vline(x0 + 5, y0 + 3, y0 + 11, asphalt[1])

        # Soft pastel-blue upper silhouette + darker navy lower sole edge
        c.rect(x0 + 1, y0, x0 + 4, y0 + 9, bl[2])
        c.rect(x0, y0 + 2, x0 + 5, y0 + 8, bl[2])
        c.hline(x0 + 1, x0 + 4, y0 + 10, nv[1])

        # Open-toe front sole tip (y0+1..y0+2)
        c.hline(x0 + 1, x0 + 4, y0 + 1, bl[5])
        c.hline(x0 + 1, x0 + 4, y0 + 2, bl[4])
        c.set(x0 + 2, y0 + 2, bl[2])      # toe drainage dot

        # Wide arched 3/4 EVA instep band (y0+3..y0+6) — domed & bright!
        c.rect(x0, y0 + 3, x0 + 5, y0 + 5, bl[4])
        c.hline(x0 + 1, x0 + 4, y0 + 3, gl[6])  # top-left pastel sheen on arch
        c.set(x0 + 1, y0 + 4, gl[6])
        c.set(x0 + 5, y0 + 4, bl[2])            # shaded right curve of strap
        c.set(x0 + 5, y0 + 5, bl[2])
        # Two crisp perforation vents on the arched strap
        c.set(x0 + 2, y0 + 4, bl[2])
        c.set(x0 + 3, y0 + 4, bl[2])
        # Cast shadow under front edge of arch onto footbed
        c.hline(x0 + 1, x0 + 4, y0 + 6, bl[2])

        # Recessed heel footbed cup (y0+7..y0+9) + chunky 3/4 EVA sole rim (y0+9..y0+10)
        c.rect(x0 + 1, y0 + 7, x0 + 4, y0 + 8, bl[4])
        c.set(x0 + 1, y0 + 7, bl[5])
        c.set(x0 + 3, y0 + 8, bl[2])            # heel drainage dot
        c.hline(x0 + 1, x0 + 4, y0 + 9, bl[3])  # 3/4 heel rim thickness

    draw_one_slipper(1, 2)
    draw_one_slipper(8, 3)

    return c.save("mo2k-c04-bath-slippers-pair")


# 9. mo2k-c04-towel-basket-roll (1x1 = 16x16, FormClass A)
def draw_towel_basket_roll() -> Path:
    c = Canvas(1, 1)
    cedar = R["cedar"]
    wood = R["wood"]
    straw = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    asphalt = R["asphalt"]

    # Ground contact shadow beneath round rattan basket
    c.hline(3, 13, 14, asphalt[1])
    c.set(13, 13, asphalt[1])

    # Back woven rim of basket peeking behind towels (y=4)
    c.hline(3, 12, 4, wood[2])

    def draw_towel_roll(rx: int, ry: int) -> None:
        # Distinct 4x4 upright rolled white spa towel with crisp 3/4 spiral top & outline separation
        c.rect(rx, ry, rx + 3, ry + 4, cw[2])
        # Bright 3/4 circular top rim + spiral center dot
        c.set(rx + 1, ry, wh[6])
        c.set(rx + 2, ry, wh[6])
        c.set(rx, ry + 1, wh[6])
        c.set(rx + 1, ry + 1, cw[2])   # spiral swirl center!
        c.set(rx + 2, ry + 1, wh[5])
        c.set(rx + 3, ry + 1, cw[3])
        c.set(rx, ry + 2, wh[6])
        c.set(rx + 1, ry + 2, wh[6])
        c.set(rx + 2, ry + 2, crm[5])
        c.set(rx + 3, ry + 2, cw[2])
        # Cylindrical vertical body
        c.vline(rx, ry + 2, ry + 4, wh[6])
        c.vline(rx + 1, ry + 3, ry + 4, wh[5])
        c.vline(rx + 2, ry + 3, ry + 4, crm[5])
        c.vline(rx + 3, ry + 2, ry + 4, cw[1])

    # 4 Distinct Tightly Rolled Spa Towels (2 back row + 2 front row with clear separation!)
    draw_towel_roll(3, 1)   # Back-left roll
    draw_towel_roll(8, 1)   # Back-right roll
    # Subtle shadow crease separating back row from front row
    c.hline(3, 12, 3, cw[1])
    draw_towel_roll(2, 3)   # Front-left roll (x=2..5)
    draw_towel_roll(9, 3)   # Front-right roll (x=9..12)
    # Center-front shadow valley & peeking back towel edge at x=6..8
    c.vline(6, 3, 7, cw[1])
    c.vline(7, 3, 7, wh[5])
    c.vline(8, 3, 7, cw[2])

    # --- Woven Rattan Basket Body & Braided Front Rim (x=1..14, y=7..13) ---
    c.vline(1, 7, 9, wood[2])
    c.set(1, 7, cedar[5])
    c.vline(14, 7, 9, wood[1])
    c.set(14, 7, cedar[3])

    c.hline(2, 13, 7, wood[2])
    for x in range(2, 14):
        col = cedar[6] if x % 2 == 0 else straw[4]
        if x >= 11:
            col = cedar[4] if x % 2 == 0 else wood[3]
        c.set(x, 8, col)

    for y in range(9, 13):
        for x in range(2, 14):
            if x == 2 or x == 13:
                c.set(x, y, wood[1])
            else:
                even = (x + y) % 2 == 0
                if x <= 5:
                    c.set(x, y, cedar[6] if even else cedar[4])
                elif x <= 9:
                    c.set(x, y, cedar[5] if even else wood[3])
                else:
                    c.set(x, y, cedar[3] if even else wood[2])
    c.hline(3, 12, 13, wood[1])
    c.hline(4, 8, 12, cedar[4])

    return c.save("mo2k-c04-towel-basket-roll")


# 10. mo2k-c04-robe-hook-wall (1x2 = 16x32, FormClass C)
def draw_robe_hook_wall() -> Path:
    c = Canvas(1, 2)
    cedar = R["cedar"]
    wood = R["wood"]
    gold = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    pk = R["pink"]
    pv = R["pavement"]

    # --- Upper Warm Oak Wooden Wall Peg Rail (x=1..14, y=2..6) ---
    c.hline(2, 14, 7, pv[2])
    c.rect(1, 2, 14, 6, wood[1])
    c.hline(2, 13, 2, cedar[6])       # 3/4 top wood plank edge
    c.hline(2, 13, 3, cedar[5])
    c.rect(2, 4, 13, 5, cedar[3])     # front oak plank face
    for px in (6, 10, 12):
        c.set(px, 4, gold[5])
        c.set(px, 5, gold[3])

    # Wall drop shadow behind hanging bathrobe & hand towel
    c.vline(11, 8, 28, pv[2])
    c.vline(14, 8, 19, pv[2])
    c.hline(3, 10, 29, pv[2])

    # --- Pastel Blush-Pink Hand Towel on Right Peg (x=10..13, y=5..18) ---
    c.rect(10, 5, 13, 18, pk[1])
    c.set(12, 4, gold[5])
    c.hline(11, 12, 5, pk[5])
    c.rect(11, 6, 12, 17, pk[4])
    c.vline(11, 6, 17, pk[5])
    c.hline(11, 12, 15, wh[6])        # crisp white jacquard stripe
    c.hline(11, 12, 17, pk[3])

    # --- Plush White Waffle-Weave Spa Bathrobe on Left Peg (x=1..11, y=5..28) ---
    # Tailored kimono/shawl robe silhouette: wide draped sleeves, cinched waist sash, flared A-line skirt!
    c.hline(4, 8, 5, cw[0])
    c.rect(3, 6, 9, 8, cw[0])         # plush collar & upper shoulders
    c.rect(1, 9, 11, 18, cw[0])       # wide draped kimono sleeves (x=1..11)
    c.rect(3, 16, 9, 18, cw[0])       # waist notch cleanup: clear (1,16..18) below sleeve tips!
    # Carve under-sleeve side notches at y=18..19 so sleeves clearly separate from cinched waist!
    c.set(1, 18, CLEAR)
    c.set(11, 18, CLEAR)
    c.rect(3, 18, 9, 20, cw[0])       # cinched waist
    c.rect(2, 21, 10, 28, cw[0])      # plush flared A-line robe skirt!

    # Fill robe body
    c.hline(5, 7, 5, wh[6])
    c.set(6, 4, gold[5])              # brass peg holding neck loop
    c.rect(4, 6, 8, 8, wh[5])
    c.rect(2, 9, 10, 17, wh[5])       # shoulders & sleeves fill
    c.rect(4, 17, 8, 20, wh[5])       # waist fill
    c.rect(3, 21, 9, 27, wh[5])       # flared lower skirt fill

    # Plush rolled shawl collar V-neck lapel (x=4..8, y=6..14)
    c.vline(4, 6, 12, wh[6])
    c.vline(5, 7, 14, crm[5])         # warm ivory collar roll
    c.set(6, 7, cw[1])                # deep V-neck hollow shadow
    c.set(6, 8, cw[2])
    c.set(6, 9, cw[3])
    c.vline(7, 7, 14, wh[6])          # right overlapping shawl lapel
    c.vline(6, 12, 27, cw[3])         # front robe wrap seam

    # Distinct Left & Right Hanging Sleeves + Rolled Cuffs (x=2..3 and x=9..10, y=9..17)
    c.vline(2, 9, 16, wh[6])          # sunlit left sleeve
    c.vline(3, 11, 17, cw[2])         # deep armpit/sleeve separation crease!
    c.hline(2, 3, 16, crm[5])         # left rolled waffle cuff
    c.hline(1, 3, 17, cw[0])          # left cuff bottom outline

    c.vline(9, 11, 17, cw[2])         # right sleeve separation crease!
    c.vline(10, 9, 16, cw[4])         # shaded right sleeve
    c.hline(9, 10, 16, crm[4])        # right rolled waffle cuff
    c.hline(9, 11, 17, cw[0])         # right cuff bottom outline

    # Cinched plush waist sash belt + knot + two uneven hanging ribbons (y=17..23)
    c.hline(4, 8, 17, crm[5])         # waist belt band
    c.hline(4, 8, 18, cw[2])          # shadow under waist belt
    c.rect(5, 17, 6, 18, wh[6])       # plump tied knot
    c.vline(5, 19, 22, crm[5])        # left hanging sash ribbon
    c.vline(7, 19, 23, crm[4])        # right hanging sash ribbon

    # Flared skirt folds, waffle-weave dimples & thick bottom hem
    c.vline(3, 21, 27, wh[6])         # sunlit left skirt fold
    c.vline(9, 21, 27, cw[4])         # shaded right skirt fold
    for wx, wy in ((4, 13), (8, 13), (4, 22), (8, 23), (4, 25), (7, 25)):
        c.set(wx, wy, crm[5])
    c.hline(3, 9, 27, crm[4])

    return c.save("mo2k-c04-robe-hook-wall")


def build_preview_sheet(paths: list[Path]) -> Path:
    """Render clean 4x visual inspection grid with dark neutral card background."""
    scale = 4
    cols = 5
    rows = 2
    cell_w = 40 * scale
    cell_h = 40 * scale
    pad = 16
    sheet = Image.new(
        "RGBA",
        (cols * cell_w + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad),
        (42, 44, 54, 255),
    )
    for idx, p in enumerate(paths):
        r, col = divmod(idx, cols)
        ox = pad + col * (cell_w + pad)
        oy = pad + r * (cell_h + pad)
        card = Image.new("RGBA", (cell_w, cell_h), (58, 61, 74, 255))
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        cx = (cell_w - up.width) // 2
        cy = (cell_h - up.height) // 2
        card.alpha_composite(up, (cx, cy))
        sheet.alpha_composite(card, (ox, oy))
    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        draw_towel_warmer_rail(),
        draw_towel_rack_stand(),
        draw_bath_mat_diatom(),
        draw_bath_mat_waffle(),
        draw_scale_smart_body(),
        draw_bath_stool_wood(),
        draw_shower_caddy_tier(),
        draw_bath_slippers_pair(),
        draw_towel_basket_roll(),
        draw_robe_hook_wall(),
    ]
    preview = build_preview_sheet(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
