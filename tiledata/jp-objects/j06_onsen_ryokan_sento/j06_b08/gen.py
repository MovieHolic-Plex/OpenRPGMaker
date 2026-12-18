#!/usr/bin/env python3
"""
J06 Onsen, Ryokan & Sento (j06_onsen_ryokan_sento) — Batch j06_b08
온천거리 오락·사격장·스마트볼·인력거·온천신사 10종 (1-Pass Pure Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- No baked-in people
- Strict 3/4 top-down RPG perspective (Form-Class A / C physical depth)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW.items()
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, color)
        self.hline(x1, x2, y2, color)
        self.vline(x1, y1, y2, color)
        self.vline(x2, y1, y2, color)

    def line(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ==============================================================================
# 1. jp-j06-onsen-shateki-shop (64x48, 4x3, Class A)
# Nostalgic Showa hot-spring town streetfront cork-rifle shooting parlor
# with warm wood shelves of retro toys, glowing '射的' lantern, and cork guns
# ==============================================================================
def gen_onsen_shateki_shop() -> None:
    c = Canvas(64, 48)
    sh = P["asphalt"][1]
    dw0, dw1, dw2, dw3 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2], P["darkwood"][3]
    wd1, wd2, wd3, wd4, wd5, wd6 = P["wood"][1], P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5], P["wood"][6]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2], P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    kw1, kw2, kw3, kw4, kw5, kw6 = P["kawara"][1], P["kawara"][2], P["kawara"][3], P["kawara"][4], P["kawara"][5], P["kawara"][6]

    # Opaque grounding shadow (bottom-right bias)
    c.fill_rect(4, 44, 61, 46, sh)
    c.hline(5, 60, 47, sh)

    # --- 1. Top 3/4 Kawara & Cedar Streetfront Overhang Canopy (y=1..10, 8px deep roof plane) ---
    c.stroke_rect(2, 1, 61, 9, kw1)
    c.hline(3, 60, 2, kw5)  # ridge cap highlight
    c.hline(3, 60, 3, kw4)
    c.fill_rect(3, 4, 60, 7, kw3)
    c.hline(3, 60, 8, kw2)
    # Kawara vertical tile ribs across the roof slope
    for rx in range(5, 59, 4):
        c.vline(rx, 3, 7, kw5)
        c.vline(rx + 1, 4, 8, kw2)
    # Cedar front fascia beam (y=9..10) + under-eave shadow (y=11)
    c.hline(2, 61, 9, cd5)
    c.hline(2, 61, 10, cd3)
    c.hline(3, 60, 11, dw0)

    # Central wooden '射的' shop sign plaque mounted on the front eave (x=24..39, y=5..12)
    c.fill_rect(24, 5, 39, 12, dw0)
    c.stroke_rect(25, 6, 38, 11, cd5)
    c.fill_rect(26, 7, 37, 10, P["cream"][5])
    # Pixel kanji motif '射的' in dark ink & vermilion accent
    c.vline(28, 7, 10, dw0)
    c.hline(27, 30, 8, dw0)
    c.set(30, 9, P["red"][3])
    c.stroke_rect(33, 7, 35, 10, dw0)
    c.set(34, 8, P["red"][3])

    # --- 2. Outer Timber Pillars & Recessed Dark Wood Prize Wall (x=3..60, y=11..29) ---
    c.fill_rect(3, 11, 60, 29, dw0)
    # Left & Right structural cedar pillars
    c.fill_rect(4, 11, 7, 30, wd3)
    c.vline(4, 11, 30, cd5)
    c.vline(7, 11, 30, dw1)
    c.fill_rect(56, 11, 59, 30, wd2)
    c.vline(56, 11, 30, cd4)
    c.vline(59, 11, 30, dw1)

    # Recessed back wall backdrop (x=8..55, y=12..29)
    c.fill_rect(8, 12, 55, 29, dw1)
    for vx in range(11, 54, 5):
        c.vline(vx, 12, 28, dw2)

    # Festive Red-and-White Showa Curtain Valance at top of opening (x=8..23, x=40..55, y=11..13)
    for vx in list(range(8, 24, 4)) + list(range(40, 54, 4)):
        c.fill_rect(vx, 11, vx + 1, 13, P["red"][3])
        c.hline(vx, vx + 1, 13, P["red"][2])
        c.fill_rect(vx + 2, 11, vx + 3, 13, P["cream"][6])
        c.hline(vx + 2, vx + 3, 13, P["cream"][4])

    # --- 3. Two Stepped Cedar Prize Shelves Packed with Retro Showa Toys ---
    # Shelf 1 (upper: y=19..20) & Shelf 2 (lower: y=26..27)
    for sy in (19, 26):
        c.hline(10, 53, sy, cd5)
        c.hline(10, 53, sy + 1, wd2)

    # Upper Shelf Prizes (sitting on y=18):
    # (a) Red Daruma Doll (x=14..17, y=14..18)
    c.fill_rect(14, 14, 17, 18, P["red"][3])
    c.hline(15, 16, 14, P["red"][4])
    c.fill_rect(15, 15, 16, 16, P["cream"][5])
    c.set(15, 15, dw0)
    c.set(16, 15, dw0)
    c.hline(15, 16, 17, P["yellow"][4])

    # (b) Retro Blue Tin Robot (x=20..23, y=13..18)
    c.fill_rect(21, 13, 22, 14, P["steel"][5])
    c.set(21, 12, P["red"][4])
    c.fill_rect(20, 15, 23, 17, P["blue"][3])
    c.set(21, 16, P["yellow"][4])
    c.set(22, 16, P["red"][3])
    c.set(20, 18, P["steel"][4])
    c.set(23, 18, P["steel"][4])

    # (c) Lucky White Maneki-Neko Cat (x=26..29, y=14..18)
    c.fill_rect(26, 15, 29, 18, P["white"][6])
    c.set(26, 14, P["red"][3])
    c.set(29, 14, P["white"][6])
    c.hline(26, 29, 17, P["red"][3])
    c.set(27, 18, P["yellow"][4])
    c.set(27, 16, dw0)
    c.set(28, 16, dw0)

    # (d) Vintage Caramel & Biscuit Gift Boxes (x=32..37, y=14..18)
    c.fill_rect(32, 14, 34, 18, P["yellow"][4])
    c.hline(32, 34, 14, P["yellow"][5])
    c.set(33, 16, P["red"][3])
    c.fill_rect(35, 15, 37, 18, P["teal"][3])
    c.hline(35, 37, 15, P["teal"][5])

    # (e) Kokeshi & Tin Can Pyramid (x=40..49, y=14..18)
    c.fill_rect(40, 14, 41, 15, P["cream"][5])
    c.hline(40, 41, 14, P["kuro"][0])
    c.fill_rect(40, 16, 41, 18, P["red"][3])
    # 3-can target pyramid
    c.fill_rect(44, 16, 45, 18, P["steel"][5])
    c.set(44, 17, P["red"][3])
    c.fill_rect(47, 16, 48, 18, P["steel"][5])
    c.set(47, 17, P["blue"][3])
    c.fill_rect(45, 14, 47, 15, P["yellow"][4])

    # Lower Shelf Prizes (sitting on y=25):
    # Boxed sweets, stacked target cans, retro monster toy, soda bottles
    c.fill_rect(14, 22, 17, 25, P["pink"][3])
    c.hline(14, 17, 22, P["pink"][5])
    c.set(15, 24, P["white"][6])

    c.fill_rect(19, 21, 22, 25, P["green"][3])
    c.hline(19, 22, 21, P["green"][5])
    c.fill_rect(20, 23, 21, 24, P["yellow"][4])

    c.fill_rect(25, 22, 28, 25, P["cream"][5])
    c.hline(25, 28, 22, P["red"][3])
    c.set(26, 24, P["red"][3])

    c.fill_rect(31, 21, 33, 25, P["orange"][3])
    c.hline(31, 33, 21, P["yellow"][5])
    c.fill_rect(35, 22, 38, 25, P["blue"][4])
    c.hline(35, 38, 23, P["white"][6])

    # Target figurines with white point tags dropping below shelf
    c.fill_rect(41, 22, 43, 25, P["red"][4])
    c.set(42, 21, P["yellow"][5])
    c.fill_rect(45, 22, 48, 25, P["straw"][4])
    c.hline(45, 48, 22, P["straw"][5])
    for tx in (16, 26, 36, 46):
        c.set(tx, 20, P["white"][6])
        c.set(tx, 27, P["white"][6])

    # --- 4. Glowing Left & Right Hanging '射的' Chochin Paper Lanterns ---
    for lx in (5, 51):
        c.hline(lx + 1, lx + 5, 13, P["kuro"][0])
        c.fill_rect(lx, 14, lx + 6, 21, P["red"][3])
        c.fill_rect(lx + 1, 15, lx + 5, 20, P["orange"][4])
        c.fill_rect(lx + 2, 15, lx + 4, 19, P["yellow"][5])
        # Red rib lines & dark calligraphy stroke inside lantern
        c.set(lx, 16, P["red"][4])
        c.set(lx, 19, P["red"][4])
        c.vline(lx + 3, 16, 19, P["red"][1])
        c.hline(lx + 2, lx + 4, 17, P["red"][1])
        c.hline(lx + 1, lx + 5, 22, P["kuro"][0])
        c.set(lx + 3, 23, P["yellow"][4])

    # --- 5. Deep 3/4 Foreground Cedar Shooting Counter (y=29..45, Class A 6px Top!) ---
    c.stroke_rect(2, 28, 61, 44, dw0)
    # 6px deep flat rectangular counter top (y=29..34)
    c.fill_rect(3, 29, 60, 34, cd4)
    c.hline(3, 60, 29, cd3)
    c.hline(3, 60, 34, cd5)
    # Subtle horizontal wood grain streaks on counter top
    for gx, gy in ((8, 31), (22, 32), (38, 30), (49, 33)):
        c.hline(gx, gx + 6, gy, cd3)
    # 1px crisp sunlit front edge (y=35) + 1px under-lip eave shadow (y=36)
    c.hline(3, 60, 35, cd6)
    c.hline(3, 60, 36, dw1)

    # Three Cork-Rifles & Two Cork-Pellet Dishes Resting on the 6px Counter Top!
    for rx in (12, 29, 45):
        # Barrel pointing up-right toward shelves
        c.line(rx + 2, 33, rx + 5, 29, P["steel"][5])
        c.line(rx + 3, 33, rx + 6, 29, P["steel"][2])
        c.set(rx + 6, 28, P["orange"][4])  # loaded orange cork tip!
        # Wooden rifle buttstock resting near front edge
        c.fill_rect(rx, 33, rx + 2, 34, wd2)
        c.set(rx + 1, 33, wd4)
    # Two small round wooden dishes holding cork pellets on counter top
    for bx in (21, 38):
        c.fill_rect(bx, 31, bx + 3, 33, dw2)
        c.set(bx + 1, 32, P["orange"][4])
        c.set(bx + 2, 31, P["cream"][5])

    # Lower Counter Vertical Cedar Wainscot & Showa Price Placard (y=37..43)
    c.fill_rect(3, 37, 60, 43, wd3)
    for sx in range(5, 59, 3):
        c.vline(sx, 37, 43, wd2)
        c.vline(sx + 1, 37, 42, wd4)
    c.hline(3, 60, 43, dw2)

    # Retro '1回 500円' enamel sign plate centered on counter front (x=25..38, y=38..42)
    c.fill_rect(25, 38, 38, 42, P["red"][2])
    c.fill_rect(26, 39, 37, 41, P["cream"][6])
    c.hline(27, 29, 40, P["red"][3])
    c.hline(31, 36, 40, P["navy"][2])

    c.save("jp-j06-onsen-shateki-shop")


# ==============================================================================
# 2. jp-j06-smartball-row (48x32, 3x2, Class A)
# Iconic retro Japanese hot-spring arcade row of twin vintage wooden glass-top
# smartball pinball machines glowing warm amber bulbs
# ==============================================================================
def gen_smartball_row() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wd2, wd3, wd4, wd5, wd6 = P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5], P["wood"][6]
    cd4, cd5, cd6 = P["cedar"][4], P["cedar"][5], P["cedar"][6]

    # Grounding shadow beneath both smartball cabinets
    c.fill_rect(3, 28, 45, 30, sh)

    machines = [
        (3, 22, P["green"][2], P["red"][3], P["orange"][4]),
        (25, 44, P["navy"][2], P["pink"][3], P["teal"][4]),
    ]

    for x1, x2, felt_col, ring_a, ring_b in machines:
        # --- 1. Raised Wooden Backbox Header (y=2..11) with 5px 3/4 Top Plane ---
        c.stroke_rect(x1, 2, x2, 11, dw0)
        # 5px 3/4 flat top face (y=2..6)
        c.fill_rect(x1 + 1, 2, x2 - 1, 6, wd4)
        c.hline(x1 + 1, x2 - 1, 2, wd3)
        c.hline(x1 + 1, x2 - 1, 6, cd5)
        # 1px sunlit front edge (y=7)
        c.hline(x1 + 1, x2 - 1, 7, cd6)
        # Glowing Amber Marquee Glass (y=8..11)
        c.fill_rect(x1 + 1, 8, x2 - 1, 10, P["orange"][3])
        c.fill_rect(x1 + 3, 8, x2 - 3, 10, P["yellow"][4])
        # Warm glowing marquee bulbs & score motifs
        for bx in range(x1 + 2, x2 - 1, 3):
            c.set(bx, 8, P["yellow"][5])
        c.hline(x1 + 5, x1 + 9, 9, ring_a)
        c.hline(x1 + 11, x2 - 4, 9, P["red"][3])
        c.hline(x1 + 1, x2 - 1, 11, dw1)

        # --- 2. Deep 3/4 Glass-Top Wooden Smartball Playfield (y=12..22) ---
        c.stroke_rect(x1, 12, x2, 23, dw0)
        # Left & Right polished mahogany side rails (2px each)
        c.fill_rect(x1 + 1, 12, x1 + 2, 21, wd5)
        c.vline(x1 + 1, 12, 21, cd5)
        c.fill_rect(x2 - 2, 12, x2 - 1, 21, wd4)
        c.vline(x2 - 1, 12, 21, wd2)

        # Vintage colourful smartball board under glass (x1+3 .. x2-3, y=12..21)
        c.fill_rect(x1 + 3, 12, x2 - 3, 21, P["cream"][5])
        c.hline(x1 + 3, x2 - 3, 12, felt_col)
        # Right plunger shooter lane separator
        c.vline(x2 - 4, 13, 21, P["yellow"][3])
        c.set(x2 - 3, 20, P["white"][6])  # ready steel ball in shooter lane!

        # Colourful numbered target pockets & brass nails
        c.fill_rect(x1 + 5, 14, x1 + 7, 15, ring_a)
        c.set(x1 + 6, 14, P["yellow"][5])
        c.fill_rect(x1 + 10, 14, x1 + 12, 15, ring_b)
        c.set(x1 + 11, 14, P["yellow"][5])

        c.fill_rect(x1 + 7, 17, x1 + 10, 19, P["yellow"][4])
        c.fill_rect(x1 + 8, 18, x1 + 9, 18, P["red"][3])  # center 15-ball jackpot pocket!

        c.set(x1 + 4, 18, ring_b)
        c.set(x1 + 13, 18, ring_a)
        # Bright white glass smartballs rolling across pins
        c.set(x1 + 5, 16, P["white"][6])
        c.set(x1 + 12, 17, P["white"][6])
        c.set(x1 + 9, 20, P["white"][6])
        # Subtle diagonal glass sheen
        c.line(x1 + 4, 15, x1 + 7, 12, P["glass"][6])
        c.line(x1 + 8, 20, x1 + 12, 16, P["glass"][5])

        # Front wooden lockdown molding bar (y=22) + eave shadow (y=23)
        c.hline(x1 + 1, x2 - 1, 22, cd6)
        c.hline(x1 + 1, x2 - 1, 23, dw1)

        # --- 3. Front Cabinet Apron, Chrome Ball Tray, Brass Plunger & Legs (y=24..29) ---
        c.fill_rect(x1 + 1, 24, x2 - 1, 26, wd3)
        # Recessed steel ball return trough
        c.fill_rect(x1 + 4, 24, x1 + 12, 25, P["steel"][2])
        c.hline(x1 + 5, x1 + 11, 25, P["steel"][5])
        # 100-yen coin mech & gleaming brass spring plunger knob on right
        c.fill_rect(x1 + 14, 24, x1 + 15, 25, P["steel"][4])
        c.set(x1 + 14, 24, P["red"][3])
        c.fill_rect(x2 - 3, 24, x2 - 2, 26, P["yellow"][4])
        c.set(x2 - 3, 24, P["yellow"][5])
        c.hline(x1, x2, 27, dw0)

        # Sturdy vintage wooden legs at left & right corners (y=27..29)
        c.fill_rect(x1 + 1, 27, x1 + 3, 29, wd3)
        c.vline(x1 + 1, 27, 29, wd5)
        c.vline(x1, 27, 29, dw0)
        c.fill_rect(x2 - 3, 27, x2 - 1, 29, wd2)
        c.vline(x2 - 3, 27, 29, wd4)
        c.vline(x2, 27, 29, dw0)

    c.save("jp-j06-smartball-row")


# ==============================================================================
# 3. jp-j06-onsen-jizo-shrine (48x48, 3x3, Class A)
# Charming hot-spring town mossy cedar shrine dedicated to the hot-spring deity
# (Yakushi/Yugami) flanked by steaming mineral basin and red lanterns
# ==============================================================================
def gen_onsen_jizo_shrine() -> None:
    c = Canvas(48, 48)
    sh = P["asphalt"][1]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wd2, wd3, wd4, wd5 = P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    cd3, cd4, cd5, cd6 = P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    st0, st1, st2, st3, st4, st5, st6 = P["stone"]
    ms1, ms2, ms3, ms4 = P["moss"][1], P["moss"][2], P["moss"][3], P["moss"][4]

    # Grounding shadow across shrine plinth, lantern post, and mineral basin
    c.fill_rect(3, 42, 46, 45, sh)
    c.fill_rect(16, 44, 33, 46, sh)

    # --- 1. Mossy Stepped Stone Shrine Plinth (x=11..35, y=32..43) ---
    c.stroke_rect(11, 32, 35, 42, st0)
    c.hline(12, 34, 32, st5)  # 3/4 stone platform top edge
    c.hline(12, 34, 33, st4)
    c.fill_rect(12, 34, 34, 41, st3)
    # Ashlar stone block joints & mossy crevices
    c.hline(12, 34, 37, st1)
    for jx in (17, 24, 30):
        c.vline(jx, 33, 37, st1)
    for jx in (15, 28):
        c.vline(jx, 38, 41, st1)
    for mx, my in ((12, 33), (13, 34), (32, 33), (33, 34), (12, 40), (34, 39)):
        c.set(mx, my, ms3)
        c.set(mx, my + 1, ms2)

    # --- 2. Central Cedar Sanctuary Body (x=13..33, y=15..32) ---
    c.fill_rect(13, 15, 33, 32, dw0)
    # Left & Right thick cedar sanctuary pillars & paneled walls
    c.fill_rect(14, 16, 16, 31, wd3)
    c.vline(14, 16, 31, cd5)
    c.fill_rect(30, 16, 32, 31, wd2)
    c.vline(30, 16, 31, cd4)
    # Open lattice sanctuary doors folded outward (x=17..18 and x=28..29)
    c.fill_rect(17, 19, 18, 30, cd4)
    c.fill_rect(28, 19, 29, 30, cd3)
    for ly in range(20, 30, 2):
        c.set(17, ly, dw1)
        c.set(28, ly, dw1)

    # Dark inner altar recess & Stone Yakushi / Yugami Deity Statue (x=19..27, y=19..31)
    c.fill_rect(19, 19, 27, 31, dw1)
    # Warm altar candle glow on left & right of deity
    c.set(19, 28, P["orange"][4])
    c.set(19, 27, P["yellow"][5])
    c.set(27, 28, P["orange"][4])
    c.set(27, 27, P["yellow"][5])
    # Stone halo & sculpted Yakushi/Jizo hot-spring deity
    c.fill_rect(21, 21, 25, 24, st4)
    c.fill_rect(22, 20, 24, 23, st6)  # serene round stone head
    c.set(22, 22, st2)
    c.set(24, 22, st2)
    # Bright vermilion sacred bib & stone robes + medicine jar
    c.fill_rect(21, 24, 25, 27, P["red"][3])
    c.hline(22, 24, 24, P["red"][4])
    c.fill_rect(20, 27, 26, 30, st4)
    c.set(23, 26, P["yellow"][4])  # Yakushi medicine pot!

    # Sacred Shimenawa Straw Rope, White Shide Zigzags & Brass Bell (y=16..20)
    c.hline(15, 31, 16, P["straw"][4])
    c.hline(16, 30, 17, P["straw"][3])
    for sx in (17, 20, 26, 29):
        c.set(sx, 17, P["white"][6])
        c.set(sx + 1, 18, P["white"][6])
        c.set(sx, 19, P["white"][5])
    # Golden suzu bell & red-white braided cord down front center
    c.fill_rect(22, 17, 24, 18, P["yellow"][4])
    c.set(23, 17, P["yellow"][5])

    # --- 3. Deep 3/4 Mossy Cedar-Bark & Kawara Shrine Roof (x=8..38, y=2..15, 12px deep!) ---
    # Ornamental ridge beam (y=2..4)
    c.fill_rect(12, 2, 34, 4, P["kawara"][1])
    c.hline(13, 33, 2, P["kawara"][6])
    c.hline(13, 33, 3, P["kawara"][4])
    # Brass ridge finials & central '♨' / jewel crest
    c.fill_rect(13, 1, 14, 2, P["yellow"][4])
    c.fill_rect(32, 1, 33, 2, P["yellow"][4])
    c.fill_rect(22, 1, 24, 2, P["yellow"][5])

    # Stepped 3/4 hipped cedar-bark roof slope (y=5..13)
    for ry in range(5, 13):
        expand = (ry - 4) // 2
        lx = 12 - expand
        rx = 34 + expand
        c.hline(lx - 1, rx + 1, ry, dw0)
        shade = cd4 if ry < 8 else (cd3 if ry < 11 else wd3)
        c.hline(lx, rx, ry, shade)
        # Vertical cedar-bark grain ribs
        for gx in range(lx + 1, rx, 3):
            c.set(gx, ry, cd5 if ry < 9 else cd4)
    # Organic green moss cushions growing across roof shingles
    moss_clusters = [
        (13, 6, 3), (12, 7, 4), (27, 6, 4), (28, 7, 5),
        (10, 10, 4), (11, 11, 3), (30, 10, 4), (20, 9, 3),
    ]
    for mx, my, mw in moss_clusters:
        c.hline(mx, mx + mw - 1, my, ms3)
        c.set(mx + 1, my, ms4)
        if my + 1 <= 12:
            c.hline(mx, mx + mw - 2, my + 1, ms2)

    # Crisp sunlit front roof eave (y=13) + copper trim (y=14) + under-eave shadow (y=15)
    c.hline(8, 38, 13, cd6)
    c.hline(9, 37, 14, P["teal"][2])
    c.hline(10, 36, 15, dw0)

    # --- 4. Foreground Cedar Saisen Offering Box (x=18..28, y=35..44, Class A 4px top) ---
    c.stroke_rect(18, 35, 28, 44, dw0)
    c.fill_rect(19, 36, 27, 38, cd5)  # 3/4 slatted offering grate top
    c.hline(20, 26, 37, dw1)
    c.hline(19, 27, 39, cd6)          # sunlit front lip
    c.fill_rect(19, 40, 27, 43, wd3)  # front wooden box body
    c.fill_rect(22, 41, 24, 42, P["cream"][5])  # '奉納' label

    # --- 5. Left Flank: Vermilion Shrine Standing Lantern (x=2..9, y=19..43) ---
    c.fill_rect(3, 19, 8, 21, P["kawara"][2])
    c.hline(2, 9, 21, P["kawara"][5])
    c.stroke_rect(3, 22, 8, 29, dw0)
    c.fill_rect(4, 23, 7, 28, P["orange"][4])
    c.fill_rect(5, 23, 6, 27, P["yellow"][5])
    c.set(5, 25, P["red"][3])
    c.hline(3, 8, 29, P["red"][3])
    # Vermilion pillar & mossy stone base
    c.fill_rect(5, 30, 6, 39, P["red"][3])
    c.vline(5, 30, 39, P["red"][4])
    c.fill_rect(3, 40, 8, 43, st2)
    c.hline(4, 7, 40, st5)
    c.set(3, 41, ms3)

    # --- 6. Right Flank: Steaming Hot-Spring Mineral Stone Basin (x=36..46, y=16..44) ---
    # Mossy carved volcanic stone basin (y=26..43)
    c.fill_rect(36, 27, 46, 43, st0)
    c.fill_rect(37, 27, 45, 32, st4)  # 3/4 thick oval stone rim top
    c.hline(38, 44, 26, st5)
    # 5px turquoise steaming mineral water surface inside basin (x=38..44, y=28..31)
    c.fill_rect(38, 28, 44, 31, P["teal"][4])
    c.hline(39, 43, 29, P["teal"][5])
    c.set(40, 30, P["white"][6])
    c.hline(37, 45, 32, st6)  # bright front rim edge
    c.fill_rect(37, 33, 45, 42, st3)
    c.fill_rect(42, 34, 45, 42, st2)
    # Carved stone band & mineral crust texture on basin front
    c.hline(37, 45, 37, st1)
    c.hline(37, 44, 38, st4)
    c.vline(41, 33, 37, st1)
    c.set(39, 33, P["cream"][5])  # pale mineral deposit drip under rim
    c.set(40, 34, P["cream"][4])
    # Moss tufts on basin side
    c.fill_rect(37, 35, 38, 36, ms3)
    c.set(37, 35, ms4)
    c.fill_rect(41, 40, 44, 42, ms2)
    # Bamboo spout & ladle resting across basin
    c.fill_rect(43, 23, 45, 27, P["foliage"][4])
    c.vline(43, 23, 27, P["foliage"][5])
    c.set(42, 27, P["white"][6])  # hot spring water splash
    c.line(36, 31, 41, 28, P["straw"][5])  # bamboo hishaku ladle handle
    # Curling white hot-spring steam wisps (binary alpha, y=16..24)
    for sx, sy in ((39, 24), (40, 23), (39, 22), (38, 20), (39, 19), (40, 17), (42, 21), (43, 19), (42, 18)):
        c.set(sx, sy, P["white"][6] if sy % 2 == 0 else P["coolwhite"][4])

    c.save("jp-j06-onsen-jizo-shrine")


# ==============================================================================
# 4. jp-j06-onsen-rickshaw-rk (48x32, 3x2, Class C)
# Classic sleek black-and-crimson two-wheeled Japanese tourist rickshaw
# (jinrikisha) parked cleanly with folded canopy and brass lamps
# ==============================================================================
def gen_onsen_rickshaw_rk() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]
    kr0, kr1, kr2, kr3, kr4, kr5 = P["kuro"][:6]
    rd1, rd2, rd3, rd4, rd5 = P["red"][1:6]
    yl3, yl4, yl5 = P["yellow"][3], P["yellow"][4], P["yellow"][5]
    st2, st3, st4, st5 = P["steel"][2:6]

    # Grounding shadow under near/far wheels and resting front shafts
    c.fill_rect(4, 27, 13, 29, sh)
    c.fill_rect(21, 27, 42, 30, sh)
    c.hline(14, 21, 28, sh)

    # --- 1. Far Spoked Wheel (offset higher & darker for Class C 3/4 depth: center 27,18, r=6) ---
    fw_cx, fw_cy = 27, 18
    for dx in range(-6, 7):
        for dy in range(-6, 7):
            d2 = dx * dx + dy * dy
            if 26 <= d2 <= 40:
                c.set(fw_cx + dx, fw_cy + dy, kr1)
    # Far wheel spokes
    c.hline(fw_cx - 5, fw_cx + 5, fw_cy, st2)
    c.vline(fw_cx, fw_cy - 5, fw_cy + 5, st2)
    c.line(fw_cx - 4, fw_cy - 4, fw_cx + 4, fw_cy + 4, st2)
    c.line(fw_cx - 4, fw_cy + 4, fw_cx + 4, fw_cy - 4, st2)

    # --- 2. Twin Parallel Curved Pulling Shafts (梶棒, extending left x=3..20) ---
    # Far shaft (higher/darker: y=18..24)
    c.line(6, 24, 19, 18, kr1)
    c.line(6, 25, 19, 19, P["wood"][2])
    c.set(5, 24, yl3)
    # Crossbar & resting prop stand at front left (x=4..8, y=24..28)
    c.line(5, 24, 4, 27, kr2)
    c.vline(6, 26, 28, kr1)

    # --- 3. Accordion-Folded Black Leather Canopy Hood (x=28..44, y=4..15) ---
    c.fill_rect(30, 5, 42, 13, kr0)
    c.fill_rect(31, 4, 41, 9, kr2)
    # Pleated 3/4 top folds of folded hood
    c.hline(31, 40, 4, kr4)
    c.hline(33, 42, 6, kr4)
    c.hline(34, 43, 8, kr3)
    c.fill_rect(41, 7, 44, 12, kr1)
    # Crimson inner hood lining & chrome folding stay bars
    c.fill_rect(29, 7, 32, 11, rd2)
    c.line(31, 13, 39, 7, st4)
    c.set(35, 10, yl4)

    # --- 4. Sleek Black-Lacquered Carriage Tub & Plush Crimson Velvet Seat (x=17..41, y=9..22) ---
    # Tufted crimson backrest & 4px 3/4 velvet seat cushion top
    c.fill_rect(27, 9, 34, 15, rd2)
    c.fill_rect(28, 9, 33, 13, rd4)
    c.hline(28, 33, 9, rd5)
    # 4px seat cushion plane (x=21..32, y=14..17)
    c.fill_rect(21, 14, 32, 17, rd3)
    c.hline(22, 31, 14, rd5)
    c.hline(21, 31, 15, rd4)

    # Glossy black carriage side panel & curved footboard (x=16..39, y=13..22)
    c.fill_rect(22, 16, 39, 22, kr0)
    c.fill_rect(23, 16, 38, 21, kr2)
    c.hline(23, 37, 16, kr4)  # glossy armrest highlight
    # Delicate gold pinstripe scroll along carriage body
    c.hline(24, 36, 19, yl4)
    c.set(37, 18, yl5)
    # Sloped front legwell & footboard (x=16..23, y=17..23)
    c.fill_rect(17, 18, 22, 22, kr1)
    c.line(16, 22, 21, 15, kr3)
    # Folded crimson tour blanket draped neatly at front dash
    c.fill_rect(19, 14, 21, 17, rd4)
    c.set(20, 14, rd5)

    # Near pulling shaft sweeping cleanly from carriage underside to front brass grip (x=3..22)
    c.line(4, 26, 21, 21, P["wood"][5])
    c.line(4, 27, 21, 22, kr0)
    c.fill_rect(3, 26, 4, 27, yl5)  # gleaming brass shaft tip!
    c.vline(5, 27, 28, kr0)         # front ground rest block
    # Brass passenger step stirrup (踏台) below front footboard
    c.vline(19, 22, 24, st4)
    c.hline(17, 20, 24, st5)

    # Glowing Brass Carriage Side Lantern on Iron Bracket (x=19..22, y=8..13)
    c.vline(22, 12, 15, kr0)
    c.hline(19, 22, 8, kr0)
    c.hline(20, 21, 8, yl4)
    c.stroke_rect(19, 9, 22, 12, kr0)
    c.fill_rect(20, 9, 21, 11, P["orange"][4])
    c.set(20, 10, yl5)
    c.hline(20, 21, 12, yl4)

    # --- 5. Near Large Slender Spoked Wheel & Sweeping Fender (center 31,21, r=7) ---
    nw_cx, nw_cy = 31, 21
    # Curved black mudguard fender arching above wheel
    for dx in range(-7, 8):
        fy = nw_cy - 8 + (dx * dx) // 14
        c.set(nw_cx + dx, fy, kr4)
        c.set(nw_cx + dx, fy + 1, kr0)

    # Crisp radial spokes
    c.hline(nw_cx - 6, nw_cx + 6, nw_cy, st4)
    c.vline(nw_cx, nw_cy - 6, nw_cy + 6, st4)
    c.line(nw_cx - 4, nw_cy - 4, nw_cx + 4, nw_cy + 4, st3)
    c.line(nw_cx - 4, nw_cy + 4, nw_cx + 4, nw_cy - 4, st3)

    # Outer black rubber tire + inner steel rim ring
    for dx in range(-7, 8):
        for dy in range(-7, 8):
            d2 = dx * dx + dy * dy
            if 38 <= d2 <= 56:
                c.set(nw_cx + dx, nw_cy + dy, kr0 if dy > 0 else kr2)
            elif 30 <= d2 < 38:
                c.set(nw_cx + dx, nw_cy + dy, st4 if dy <= 0 else st2)

    # Gleaming brass axle hub
    c.fill_rect(nw_cx - 1, nw_cy - 1, nw_cx + 1, nw_cy + 1, yl4)
    c.set(nw_cx, nw_cy, yl5)

    c.save("jp-j06-onsen-rickshaw-rk")


# ==============================================================================
# 5. jp-j06-onsen-kokeshi-disp (48x32, 3x2, Class A)
# Artisan Japanese hot-spring craft cabinet showcasing charming hand-painted
# red-and-black cylindrical wooden kokeshi dolls
# ==============================================================================
def gen_onsen_kokeshi_disp() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wd2, wd3, wd4, wd5 = P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    cd3, cd4, cd5, cd6 = P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]

    # Grounding shadow
    c.fill_rect(4, 28, 45, 30, sh)

    # --- 1. Artisan Keyaki/Cedar Cabinet Frame & 6px 3/4 Top Plane (x=3..44, y=2..29) ---
    c.stroke_rect(3, 2, 44, 29, dw0)
    # 6px deep 3/4 rectangular top (y=2..7)
    c.fill_rect(4, 2, 43, 7, cd4)
    c.hline(4, 43, 2, cd3)
    c.hline(4, 43, 7, cd5)
    for gx, gy in ((8, 4), (20, 5), (33, 3)):
        c.hline(gx, gx + 6, gy, cd3)
    # 1px sunlit front edge (y=8) + 1px overhang shadow (y=9)
    c.hline(4, 43, 8, cd6)
    c.hline(4, 43, 9, dw1)

    # Small wooden 'こけし' craft plaque & green moss-ball accent resting on top corners
    c.fill_rect(6, 3, 13, 6, dw0)
    c.fill_rect(7, 4, 12, 5, P["cream"][6])
    c.set(8, 4, P["red"][3])
    c.hline(10, 11, 4, dw0)
    # Mini ceramic dish with green kokedama moss ball on top right
    c.hline(37, 40, 6, P["stone"][5])
    c.fill_rect(38, 4, 39, 5, P["moss"][3])
    c.set(38, 4, P["moss"][4])

    # --- 2. Recessed Dark Wood Showcase with Crimson Display Plinth (x=5..42, y=10..22) ---
    c.fill_rect(4, 10, 4, 28, wd4)
    c.fill_rect(43, 10, 43, 28, wd3)
    c.fill_rect(5, 10, 42, 22, dw1)
    # Back gallery wood paneling
    for px in range(10, 41, 7):
        c.vline(px, 10, 20, dw0)

    # Crimson-felt & cedar stepped display plinth at bottom of showcase (y=20..22)
    c.hline(6, 41, 20, P["red"][2])
    c.hline(6, 41, 21, cd5)
    c.hline(5, 42, 22, wd4)

    # Helper to draw an unmistakable hand-painted cylindrical Tohoku Kokeshi doll
    def draw_hero_kokeshi(
        cx: int,
        base_y: int,
        body_w: int,
        body_h: int,
        head_w: int,
        head_h: int,
        kimono_main: tuple,
        kimono_stripe: tuple,
        floral_dot: tuple,
    ) -> None:
        # Cylindrical lathed wooden torso (centred at cx)
        bx1 = cx - body_w // 2
        bx2 = bx1 + body_w - 1
        by1 = base_y - body_h + 1
        c.fill_rect(bx1, by1, bx2, base_y, kimono_main)
        # Collar & floral lathed kimono rings
        c.hline(bx1, bx2, by1, P["kuro"][0])
        if body_h >= 5:
            c.hline(bx1, bx2, by1 + 1, kimono_stripe)
            c.hline(bx1, bx2, base_y - 1, P["cream"][5])
            c.set(bx1 + (1 if body_w >= 3 else 0), by1 + 3, floral_dot)
        else:
            c.hline(bx1, bx2, by1 + 1, kimono_stripe)
            c.set(bx1, base_y - 1, floral_dot)
        # Shaded right edge of cylindrical body
        if body_w >= 3:
            c.vline(bx2, by1 + 1, base_y, P["red"][1] if kimono_main == P["red"][3] else dw2)

        # Round pale mizuki-wood head with black bobbed hair & bangs (おかっぱ頭)
        hx1 = cx - head_w // 2
        hx2 = hx1 + head_w - 1
        hy2 = by1 - 1
        hy1 = hy2 - head_h + 1
        c.fill_rect(hx1, hy1, hx2, hy2, P["cream"][6])
        # Black painted crown, bangs & side locks
        c.hline(hx1, hx2, hy1, P["kuro"][0])
        c.set(hx1, hy1 + 1, P["kuro"][0])
        c.set(hx2, hy1 + 1, P["kuro"][0])
        if head_h >= 4:
            c.set(hx1, hy1 + 2, P["kuro"][0])
            c.set(hx2, hy1 + 2, P["kuro"][0])
            # Serene curved eyes & tiny red lip dot
            c.set(hx1 + 1, hy1 + 2, dw1)
            c.set(hx2 - 1, hy1 + 2, dw1)
            c.set(cx, hy2, P["red"][3])
        else:
            c.set(cx, hy2, P["cream"][4])
        # Tiny red hair ribbon dot at top crown
        c.set(cx, hy1, P["red"][3])

    # Five distinct, well-spaced Hero Kokeshi Dolls across the display gallery (base_y = 20)
    # 1. Classic Naruko Kokeshi (left, medium-tall)
    draw_hero_kokeshi(9, 20, 3, 5, 4, 4, P["red"][3], P["yellow"][4], P["white"][6])
    # 2. Petite Tsugaru Kokeshi (mid-left, compact)
    draw_hero_kokeshi(16, 20, 2, 4, 3, 3, P["cream"][5], P["red"][3], P["moss"][3])
    # 3. Grand Master Yajiro Kokeshi (center centerpiece, tallest!)
    draw_hero_kokeshi(23, 20, 3, 6, 5, 4, P["red"][3], P["yellow"][5], P["white"][6])
    # 4. Indigo-Plum Kokeshi (mid-right, medium)
    draw_hero_kokeshi(31, 20, 3, 4, 3, 3, P["navy"][2], P["red"][4], P["yellow"][4])
    # 5. Vermilion Sakunami Kokeshi (right, medium-tall)
    draw_hero_kokeshi(38, 20, 3, 5, 4, 4, P["maple"][4], P["cream"][6], P["yellow"][4])

    # Tiny white artisan price/origin cards along shelf front
    for tx in (8, 16, 23, 31, 38):
        c.set(tx, 21, P["white"][6])

    # Subtle diagonal showcase glass reflection hints in upper corners
    c.line(6, 13, 8, 11, P["glass"][5])
    c.line(39, 13, 41, 11, P["glass"][5])

    # --- 3. Lower Sliding Lattice Storage Doors (y=23..28) ---
    c.fill_rect(5, 23, 42, 28, wd3)
    c.hline(5, 42, 23, dw1)
    # Three sliding wooden cabinet doors with vertical slats & brass pulls
    for dx1, dx2 in ((6, 17), (18, 29), (30, 41)):
        c.stroke_rect(dx1, 24, dx2, 27, wd2)
        c.fill_rect(dx1 + 1, 25, dx2 - 1, 26, wd4)
        for sx in range(dx1 + 2, dx2 - 1, 2):
            c.vline(sx, 25, 26, cd4)
        c.set(dx2 - 2, 25, P["yellow"][4])

    c.save("jp-j06-onsen-kokeshi-disp")


# ==============================================================================
# 6. jp-j06-onsen-arcade-retro (48x32, 3x2, Class A)
# Beloved nostalgic Japanese ryokan game-corner pairing a retro wooden CRT
# arcade cabinet beside a colorful mallet whack-a-mole machine
# ==============================================================================
def gen_onsen_arcade_retro() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]
    dw0, dw1 = P["darkwood"][0], P["darkwood"][1]
    wd2, wd3, wd4, wd5 = P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    cd4, cd5, cd6 = P["cedar"][4], P["cedar"][5], P["cedar"][6]
    kr0, kr1, kr2 = P["kuro"][0], P["kuro"][1], P["kuro"][2]

    # Grounding shadow beneath both machines
    c.fill_rect(3, 28, 45, 30, sh)

    # ==========================================================================
    # LEFT: Showa Woodgrain Upright CRT Arcade Cabinet (x=3..23, y=2..29)
    # ==========================================================================
    c.stroke_rect(3, 2, 23, 29, dw0)
    # 5px deep 3/4 wooden top face (y=2..6)
    c.fill_rect(4, 2, 22, 6, wd4)
    c.hline(4, 22, 2, wd3)
    c.hline(4, 22, 6, cd5)
    # 1px sunlit front top edge (y=7)
    c.hline(4, 22, 7, cd6)

    # Lit Orange-Yellow Retro Marquee Banner (y=8..10)
    c.fill_rect(4, 8, 22, 10, P["orange"][3])
    c.fill_rect(6, 8, 20, 9, P["yellow"][5])
    c.hline(8, 12, 9, P["red"][3])
    c.hline(14, 18, 9, P["blue"][3])

    # Wood side cheeks & recessed dark CRT monitor bezel (y=11..18)
    c.fill_rect(4, 11, 5, 28, wd4)
    c.fill_rect(21, 11, 22, 28, wd3)
    c.fill_rect(6, 11, 20, 18, kr0)
    # Glowing dark-blue CRT tube (x=7..19, y=12..17) with pixel space invaders!
    c.fill_rect(7, 12, 19, 17, P["glass"][1])
    c.hline(8, 18, 12, P["glass"][2])
    # Pixel invaders & player ship on CRT screen
    for ix in (9, 13, 17):
        c.set(ix, 13, P["pink"][4])
        c.set(ix, 14, P["teal"][5])
    c.set(13, 15, P["yellow"][5])  # laser shot
    c.hline(12, 14, 17, P["white"][6])  # player ship
    c.set(8, 13, P["glass"][5])  # curved CRT glass glint

    # Jutting 3/4 Control Panel Deck (x=4..22, y=19..21)
    c.fill_rect(4, 19, 22, 21, P["coolwhite"][4])
    c.hline(4, 22, 21, P["coolwhite"][5])
    # Red ball-top joystick + colourful arcade buttons (1P / 2P)
    c.vline(8, 19, 20, P["steel"][3])
    c.set(8, 18, P["red"][4])
    c.set(11, 20, P["red"][3])
    c.set(13, 19, P["yellow"][4])
    c.set(16, 19, P["red"][4])
    c.set(18, 20, P["blue"][4])

    # Lower Wood Front & Steel Coin Door (y=22..28)
    c.hline(4, 22, 22, kr1)
    c.fill_rect(6, 23, 20, 28, wd3)
    c.fill_rect(10, 24, 16, 28, kr2)
    c.stroke_rect(10, 24, 16, 28, P["steel"][3])
    c.set(12, 25, P["red"][4])     # glowing 100-yen coin reject switch
    c.set(14, 25, P["yellow"][4])

    # ==========================================================================
    # RIGHT: Colourful Showa Whack-a-Mole ('モグラたたき') Machine (x=25..44, y=5..29)
    # ==========================================================================
    # Raised Scoreboard Backbox (x=26..43, y=5..12) with 4px 3/4 Top Cap
    c.stroke_rect(26, 5, 43, 12, kr0)
    c.fill_rect(27, 5, 42, 8, P["blue"][4])
    c.hline(27, 42, 5, P["blue"][3])
    c.hline(27, 42, 8, P["blue"][5])  # sunlit front cap edge
    # Cheerful Yellow-and-Red Carnival Scoreboard Face (y=9..12)
    c.fill_rect(27, 9, 42, 11, P["yellow"][4])
    c.hline(27, 42, 9, P["red"][3])
    # Digital score LED window ('880')
    c.fill_rect(31, 10, 38, 11, kr0)
    for dx in (32, 34, 36):
        c.set(dx, 10, P["red"][4])
        c.set(dx, 11, P["yellow"][5])

    # Deep 3/4 Green Mole-Burrow Playfield Deck (x=25..44, y=13..21, 9px deep!)
    c.stroke_rect(25, 13, 44, 29, kr0)
    c.fill_rect(26, 13, 43, 20, P["green"][3])
    c.hline(26, 43, 13, P["green"][2])
    # Bright yellow side bumpers
    c.vline(26, 13, 20, P["yellow"][4])
    c.vline(43, 13, 20, P["yellow"][3])
    c.hline(26, 43, 21, P["yellow"][5])  # sunlit front deck lip

    # 5 Mole Holes (3 back row, 2 front row) + 2 Cute Popping Moles!
    holes = [(29, 15), (34, 15), (39, 15), (31, 18), (37, 18)]
    for hx, hy in holes:
        c.fill_rect(hx, hy, hx + 2, hy + 1, kr0)
        c.hline(hx, hx + 2, hy + 1, kr1)

    # Popping Mole 1 at (29, 13..15) & Popping Mole 2 at (37, 16..18)
    for mx, my in ((29, 13), (37, 16)):
        c.fill_rect(mx, my, mx + 2, my + 2, P["cha"][5])
        c.hline(mx, mx + 2, my, P["cha"][6])
        c.set(mx + 1, my + 1, P["pink"][4])  # cute pink mole nose!
        c.set(mx, my + 1, kr0)
        c.set(mx + 2, my + 1, kr0)

    # Padded Soft Yellow-Red Mallet Resting on Right Rail (x=41..44, y=17..20)
    c.fill_rect(41, 17, 43, 18, P["red"][4])
    c.set(42, 17, P["yellow"][5])
    c.vline(42, 19, 20, wd5)

    # Cheerful Red & Cream Striped Carnival Lower Skirt (y=22..28)
    c.hline(26, 43, 22, kr1)
    for sx in range(26, 44):
        stripe_col = P["red"][3] if ((sx - 26) // 2) % 2 == 0 else P["cream"][6]
        c.vline(sx, 23, 28, stripe_col)
    # Center steel coin box
    c.fill_rect(33, 24, 36, 27, P["steel"][3])
    c.set(34, 25, P["red"][4])

    c.save("jp-j06-onsen-arcade-retro")


# ==============================================================================
# 7. jp-j06-onsen-sign-cluster (32x48, 2x3, Class C)
# Tall rustic cedar hot-spring resort crossroads signpost sprouting
# multi-directional painted wooden planks pointing to baths and inns
# ==============================================================================
def gen_onsen_sign_cluster() -> None:
    c = Canvas(32, 48)
    sh = P["asphalt"][1]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wd2, wd3, wd4, wd5 = P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    cd3, cd4, cd5, cd6 = P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    st0, st1, st2, st3, st4, st5 = P["stone"][:6]
    ms2, ms3, ms4 = P["moss"][2], P["moss"][3], P["moss"][4]

    # Grounding shadow beneath stone cairn base
    c.fill_rect(7, 43, 26, 46, sh)

    # --- 1. Mossy Mountain-Stone Cairn Base (x=7..24, y=36..44) ---
    c.fill_rect(8, 37, 23, 43, st0)
    # Layered 3/4 rounded river stones
    stones = [
        (11, 36, 19, 39, st4, st5),
        (8, 39, 14, 43, st3, st4),
        (14, 39, 20, 43, st4, st5),
        (19, 39, 23, 43, st2, st4),
    ]
    for x1, y1, x2, y2, body, hi in stones:
        c.stroke_rect(x1, y1, x2, y2, st0)
        c.fill_rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, body)
        c.hline(x1 + 1, x2 - 1, y1 + 1, hi)
    # Moss patches nestled between base stones
    c.fill_rect(9, 38, 11, 39, ms3)
    c.set(10, 38, ms4)
    c.fill_rect(19, 37, 21, 38, ms2)
    c.set(20, 37, ms3)

    # --- 2. Tall Rustic Square Cedar Post (x=13..18, y=5..38) ---
    c.stroke_rect(13, 5, 18, 38, dw0)
    c.fill_rect(14, 6, 17, 37, wd3)
    c.vline(14, 6, 37, cd4)  # sunlit left post face
    c.vline(17, 6, 37, wd2)  # shaded right post face

    # Miniature Shingled Gable Post-Cap Roof (x=10..21, y=2..6)
    c.hline(13, 18, 2, P["kawara"][5])
    c.hline(11, 20, 3, P["kawara"][4])
    c.hline(10, 21, 4, P["kawara"][3])
    c.hline(10, 21, 5, cd5)
    c.hline(11, 20, 6, dw0)

    # --- 3. Four Staggered Multi-Directional Painted Wooden Arrow Planks ---
    # Plank 1 (y=8..13, pointing LEFT x=2..20): Cream board with crimson '♨' & ink text
    c.fill_rect(4, 8, 20, 13, dw0)
    c.set(2, 10, dw0)
    c.vline(3, 9, 12, dw0)
    c.fill_rect(4, 9, 19, 12, P["cream"][5])
    c.hline(4, 19, 9, P["cream"][6])
    c.vline(3, 10, 11, P["cream"][6])
    # Red '♨' emblem + dark calligraphy strokes
    c.fill_rect(6, 10, 8, 11, P["red"][3])
    c.set(7, 9, P["red"][4])
    for tx in (11, 13, 16, 18):
        c.vline(tx, 10, 11, dw1)

    # Plank 2 (y=15..20, pointing RIGHT x=11..29): Warm Cedar board ('旅館街 ->')
    c.fill_rect(11, 15, 27, 20, dw0)
    c.vline(28, 16, 19, dw0)
    c.set(29, 17, dw0)
    c.fill_rect(12, 16, 27, 19, cd4)
    c.hline(12, 27, 16, cd6)
    c.vline(28, 17, 18, cd5)
    # Crisp white painted inn lettering + gold bolt
    for tx in (14, 17, 20, 23):
        c.vline(tx, 17, 18, P["white"][6])
    c.set(25, 17, P["yellow"][5])
    c.set(15, 16, P["steel"][4])

    # Plank 3 (y=22..27, pointing LEFT x=3..21): Deep Indigo-Navy board ('<- 足湯・射的')
    c.fill_rect(5, 22, 21, 27, dw0)
    c.vline(4, 23, 26, dw0)
    c.set(3, 24, dw0)
    c.fill_rect(5, 23, 20, 26, P["navy"][3])
    c.hline(5, 20, 23, P["navy"][4])
    c.vline(4, 24, 25, P["navy"][4])
    for tx in (7, 10, 13, 17):
        c.vline(tx, 24, 25, P["white"][6])
    c.set(15, 24, P["yellow"][4])

    # Plank 4 (y=29..34, pointing RIGHT x=12..28): Weathered Dark-Tea Wood ('湯神神社 ->')
    c.fill_rect(12, 29, 26, 34, dw0)
    c.vline(27, 30, 33, dw0)
    c.set(28, 31, dw0)
    c.fill_rect(13, 30, 26, 33, P["cha"][4])
    c.hline(13, 26, 30, P["cha"][6])
    c.vline(27, 31, 32, P["cha"][5])
    c.fill_rect(14, 31, 15, 32, P["red"][3])  # vermilion shrine stamp
    for tx in (18, 21, 24):
        c.vline(tx, 31, 32, P["cream"][6])

    # Tiny warm hanging guide lantern on left bracket under Plank 3 (x=7..10, y=28..33)
    c.hline(8, 12, 28, dw0)
    c.fill_rect(8, 29, 10, 32, P["orange"][4])
    c.set(9, 30, P["yellow"][5])
    c.hline(8, 10, 33, dw0)

    c.save("jp-j06-onsen-sign-cluster")


# ==============================================================================
# 8. jp-j06-onsen-umbrella-ln (32x32, 2x2, Class C)
# Hospitable ryokan doorway wooden umbrella rack holding guest bamboo-handled
# wagasa and clear vinyl umbrellas
# ==============================================================================
def gen_onsen_umbrella_ln() -> None:
    c = Canvas(32, 32)
    sh = P["asphalt"][1]
    dw0, dw1 = P["darkwood"][0], P["darkwood"][1]
    wd2, wd3, wd4, wd5 = P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    cd4, cd5, cd6 = P["cedar"][4], P["cedar"][5], P["cedar"][6]

    # Grounding shadow
    c.fill_rect(5, 28, 28, 30, sh)

    # --- 1. Slate/Zinc Drip-Tray Plinth Base & Back Rack Frame (x=5..26, y=13..28) ---
    # Base plinth (y=25..28)
    c.stroke_rect(5, 25, 26, 28, dw0)
    c.fill_rect(6, 26, 25, 27, P["ibushi"][3])  # slate drip pan
    c.hline(6, 25, 25, cd4)
    c.hline(6, 25, 28, dw0)

    # Back top cedar rail of the 3/4 grid stand (y=13..14) + back corner legs
    c.hline(5, 26, 13, dw0)
    c.hline(6, 25, 14, wd3)
    c.vline(6, 14, 25, wd2)
    c.vline(25, 14, 25, wd2)

    # --- 2. Umbrellas Standing Inside the Open Grid Slots (drawn before front rail!) ---
    # (A) Vermilion Red Oiled-Paper Wagasa (left slot: x=8..11, y=4..26)
    c.fill_rect(9, 4, 10, 7, P["straw"][4])     # bamboo top cap & handle neck
    c.set(9, 4, P["straw"][5])
    c.fill_rect(8, 8, 11, 25, P["red"][3])      # rolled vermilion wagasa body
    c.vline(8, 8, 25, P["red"][4])              # sunlit left crease
    c.vline(11, 8, 25, P["red"][1])
    c.hline(8, 11, 10, P["white"][6])           # traditional white concentric ring band!
    c.hline(8, 11, 19, P["white"][5])

    # (B) Deep Indigo-Navy Bangasa / Wagasa (second slot: x=12..15, y=5..26)
    c.fill_rect(13, 5, 14, 8, P["straw"][5])
    c.fill_rect(12, 9, 15, 25, P["navy"][3])
    c.vline(12, 9, 25, P["navy"][4])
    c.vline(15, 9, 25, P["navy"][1])
    c.hline(12, 15, 11, P["white"][6])          # crisp white crest band

    # (C) Clear Vinyl Umbrella 1 with White Curved J-Hook Handle (x=16..19, y=4..26)
    # Curved white plastic J-handle at y=4..8
    c.hline(17, 19, 4, P["white"][6])
    c.vline(19, 4, 6, P["coolwhite"][4])
    c.vline(17, 4, 8, P["white"][6])
    # Rolled translucent-look frosted vinyl canopy (glass/coolwhite tones)
    c.fill_rect(16, 9, 18, 25, P["glass"][5])
    c.vline(16, 9, 25, P["white"][6])           # crisp specular vinyl highlight
    c.vline(18, 9, 25, P["glass"][3])
    c.hline(16, 18, 14, P["white"][6])          # snap strap band

    # (D) Clear Vinyl Umbrella 2 Leaning Slightly Right (x=20..24, y=5..26)
    c.hline(21, 23, 5, P["cream"][6])
    c.vline(23, 5, 7, P["cream"][4])
    c.vline(21, 5, 9, P["cream"][6])
    c.fill_rect(20, 10, 23, 25, P["coolwhite"][4])
    c.vline(20, 10, 25, P["white"][6])
    c.vline(23, 10, 25, P["coolwhite"][2])
    c.hline(20, 23, 15, P["white"][6])

    # --- 3. Foreground 3/4 Cedar Grid Frame, Legs & '貸傘' Courtesy Plaque ---
    # Side rails connecting back (y=13) to front (y=17)
    c.fill_rect(5, 14, 6, 17, cd5)
    c.fill_rect(25, 14, 26, 17, cd4)
    # Front horizontal cedar grid bar (y=16..17) wrapping IN FRONT of the umbrellas!
    c.hline(5, 26, 16, cd6)
    c.hline(5, 26, 17, wd3)
    c.hline(5, 26, 18, dw0)
    # Internal vertical grid dividers
    for gx in (11, 16, 20):
        c.vline(gx, 14, 16, cd4)

    # Front left & right cedar legs + middle support post (y=17..27)
    c.fill_rect(5, 17, 6, 27, wd4)
    c.vline(5, 17, 27, cd5)
    c.vline(4, 13, 28, dw0)
    c.fill_rect(25, 17, 26, 27, wd3)
    c.vline(27, 13, 28, dw0)

    # Hospitable Hanging Wooden '貸傘' (Courtesy Umbrella) Plaque on Front Center (x=12..19, y=18..23)
    c.stroke_rect(12, 18, 19, 23, dw0)
    c.fill_rect(13, 19, 18, 22, P["cream"][6])
    c.vline(14, 19, 21, dw1)
    c.vline(16, 19, 21, dw1)
    c.set(17, 21, P["red"][3])  # tiny red ryokan seal stamp!

    c.save("jp-j06-onsen-umbrella-ln")


# ==============================================================================
# 9. jp-j06-onsen-bus-shuttle (48x32, 3x2, Class A)
# Charming Japanese hot-spring resort shuttle-bus waiting shelter with cedar
# bench, warm lantern, and '旅館送迎' pickup sign
# ==============================================================================
def gen_onsen_bus_shuttle() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wd2, wd3, wd4, wd5 = P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    cd3, cd4, cd5, cd6 = P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    kw1, kw2, kw3, kw4, kw5, kw6 = P["kawara"][1:7]

    # Grounding shadow under shelter stone slab and shuttle bus sign
    c.fill_rect(3, 28, 35, 30, sh)
    c.fill_rect(37, 28, 46, 30, sh)

    # ==========================================================================
    # LEFT/CENTER: Cedar & Kawara Waiting Shelter (x=2..34, y=2..29)
    # ==========================================================================
    # Stone flagstone threshold floor slab (x=3..33, y=26..28)
    c.stroke_rect(3, 26, 33, 28, P["flagstone"][0])
    c.hline(4, 32, 26, P["flagstone"][4])
    c.hline(4, 32, 27, P["flagstone"][3])
    for fx in (10, 18, 26):
        c.vline(fx, 26, 27, P["flagstone"][1])

    # Shelter Back Wall & Lattice Window (x=4..32, y=10..26)
    c.fill_rect(4, 10, 32, 25, dw1)
    # Left & Right stout cedar pillars
    c.fill_rect(3, 10, 5, 27, wd4)
    c.vline(3, 10, 27, cd5)
    c.vline(2, 10, 28, dw0)
    c.fill_rect(31, 10, 33, 27, wd3)
    c.vline(31, 10, 27, cd4)
    c.vline(34, 10, 28, dw0)

    # Back wooden wainscot (y=19..25) & upper open lattice window (x=15..26, y=12..18)
    c.fill_rect(6, 19, 30, 25, wd2)
    c.stroke_rect(15, 12, 26, 18, cd4)
    c.fill_rect(16, 13, 25, 17, P["glass"][2])
    # Wooden lattice bars + glass highlight inside shelter window
    for lx in (18, 21, 23):
        c.vline(lx, 13, 17, cd3)
    c.line(16, 16, 19, 13, P["glass"][5])

    # Shuttle Bus Timetable Board on Left Back Wall (x=6..13, y=12..18)
    c.stroke_rect(6, 12, 13, 18, cd4)
    c.fill_rect(7, 13, 12, 17, P["cream"][6])
    c.hline(7, 12, 13, P["blue"][3])  # timetable header bar
    c.hline(8, 11, 15, P["red"][3])
    c.hline(8, 12, 16, P["navy"][2])

    # Warm Glowing Hanging Paper Lantern under Right Eave (x=27..30, y=11..16)
    c.hline(28, 29, 11, dw0)
    c.fill_rect(27, 12, 30, 15, P["orange"][4])
    c.fill_rect(28, 12, 29, 14, P["yellow"][5])
    c.set(28, 13, P["red"][3])
    c.hline(28, 29, 16, dw0)

    # Built-in Cedar Waiting Bench (x=7..28, y=20..27) with 4px 3/4 Seat Plane
    c.stroke_rect(7, 20, 28, 24, dw0)
    c.fill_rect(8, 20, 27, 22, cd5)
    c.hline(8, 27, 20, cd4)
    c.hline(8, 27, 23, cd6)  # crisp sunlit bench front lip
    # Cozy green zabuton guest cushion resting on bench
    c.fill_rect(11, 20, 15, 22, P["midori"][4])
    c.hline(12, 14, 20, P["midori"][5])
    # Bench legs
    c.fill_rect(9, 24, 10, 27, wd3)
    c.fill_rect(25, 24, 26, 27, wd3)

    # --- 7px Deep 3/4 Kawara-Tiled & Cedar Roof (x=2..34, y=2..10) ---
    c.stroke_rect(2, 2, 34, 9, kw1)
    c.hline(3, 33, 2, kw6)  # bright ridge tile cap
    c.hline(3, 33, 3, kw4)
    c.fill_rect(3, 4, 33, 7, kw3)
    for rx in range(5, 32, 3):
        c.vline(rx, 3, 7, kw5)
        c.vline(rx + 1, 4, 7, kw2)
    # Warm cedar front eave beam (y=8..9) + under-eave shadow (y=10)
    c.hline(2, 34, 8, cd6)
    c.hline(2, 34, 9, cd4)
    c.hline(3, 33, 10, dw0)

    # ==========================================================================
    # RIGHT: Classic '旅館送迎' Shuttle-Bus Stop Signpost (x=36..45, y=4..29)
    # ==========================================================================
    # Round Blue-and-White Bus Stop Disc at Top (x=37..44, y=4..11)
    c.fill_rect(38, 4, 43, 11, P["blue"][1])
    c.fill_rect(37, 5, 44, 10, P["blue"][3])
    c.hline(39, 42, 4, P["blue"][4])
    c.fill_rect(39, 6, 42, 8, P["white"][6])  # crisp mini white bus emblem
    c.set(39, 9, P["yellow"][4])
    c.set(42, 9, P["yellow"][4])
    c.set(40, 5, P["red"][4])  # tiny red '♨' crest above bus

    # Vertical '旅館送迎' Wooden Signboard (x=38..43, y=12..22)
    c.stroke_rect(38, 12, 43, 22, dw0)
    c.fill_rect(39, 13, 42, 21, P["cream"][6])
    c.hline(39, 42, 13, P["red"][3])
    # Vertical calligraphy characters ('旅館送迎')
    for cy in (15, 17, 19, 20):
        c.hline(40, 41, cy, dw1)

    # Steel post & heavy carved stone footing block (y=23..29)
    c.fill_rect(40, 23, 41, 25, P["steel"][4])
    c.stroke_rect(37, 25, 44, 29, P["stone"][0])
    c.hline(38, 43, 25, P["stone"][5])  # 3/4 stone block top
    c.fill_rect(38, 26, 43, 28, P["stone"][3])

    c.save("jp-j06-onsen-bus-shuttle")


# ==============================================================================
# 10. jp-j06-onsen-foot-towel-vm (32x32, 2x2, Class A)
# Compact retro cream-and-blue coin-operated towel dispenser kiosk beside
# a hot-spring footbath displaying neatly rolled '♨' towels
# ==============================================================================
def gen_onsen_foot_towel_vm() -> None:
    c = Canvas(32, 32)
    sh = P["asphalt"][1]
    kr0, kr1 = P["kuro"][0], P["kuro"][1]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    cr2, cr3, cr4, cr5, cr6 = P["cream"][2:7]
    st1, st2, st3, st4, st5 = P["steel"][1:6]

    # Grounding shadow
    c.fill_rect(6, 28, 28, 30, sh)

    # --- 1. Compact Retro Cream-and-Blue Kiosk Body & 6px 3/4 Top (x=5..26, y=2..29) ---
    c.stroke_rect(5, 2, 26, 28, kr0)

    # 6px deep 3/4 sky-blue painted steel cabinet roof top (y=2..7)
    c.fill_rect(6, 2, 25, 7, bl4)
    c.hline(6, 25, 2, bl2)
    c.hline(6, 25, 3, bl3)
    c.hline(6, 25, 7, bl5)
    # 1px crisp sunlit front edge (y=8) + 1px overhang shadow (y=9)
    c.hline(6, 25, 8, P["coolwhite"][5])
    c.hline(6, 25, 9, bl1)

    # --- 2. Retro Blue Header Banner ('♨ タオル 100円', y=10..13) ---
    c.fill_rect(6, 10, 25, 13, bl3)
    # Red-and-white '♨' badge on left (x=7..10, y=10..12)
    c.fill_rect(7, 10, 10, 12, P["red"][3])
    c.set(8, 10, P["white"][6])
    c.set(9, 10, P["white"][6])
    c.hline(8, 9, 11, P["white"][6])
    # Crisp white lettering & yellow '100¥' pill on right
    c.hline(12, 17, 11, P["white"][6])
    c.fill_rect(19, 10, 24, 12, P["yellow"][4])
    c.hline(20, 23, 11, P["red"][2])

    # --- 3. Cream Painted Front Body, Rolled '♨' Towel Showcase & Coin Panel (y=14..27) ---
    c.fill_rect(6, 14, 25, 27, cr5)
    c.vline(6, 14, 27, cr6)   # sunlit left bevel
    c.vline(25, 14, 27, cr3)  # shaded right bevel

    # Glass Showcase Window (x=7..19, y=14..22)
    c.stroke_rect(7, 14, 19, 22, st2)
    c.fill_rect(8, 15, 18, 21, P["glass"][1])
    # Two display shelves inside window (y=18 and y=21) holding neatly rolled white '♨' towels!
    c.hline(8, 18, 18, st4)
    for row_y in (15, 19):
        for tx in (9, 12, 15):
            # Cylindrical rolled white bath towel (2x2 or 2x3) stamped with red '♨' mark!
            c.fill_rect(tx, row_y, tx + 1, row_y + 1, P["white"][6])
            c.set(tx, row_y + 1, P["red"][3])
    # Subtle glass reflection pixel
    c.set(8, 15, P["glass"][5])
    c.set(9, 15, P["glass"][6])

    # Brushed-Steel Coin & Button Strip (x=20..24, y=14..22)
    c.fill_rect(20, 14, 24, 22, st4)
    c.vline(20, 14, 22, st5)
    c.set(22, 15, kr0)             # vertical 100Y coin slot
    c.set(22, 16, P["red"][4])     # coin LED indicator
    c.fill_rect(21, 18, 23, 18, bl3)         # push button 1
    c.fill_rect(21, 20, 23, 20, P["red"][3]) # push button 2
    c.set(22, 22, kr1)             # tiny coin return cup

    # Lower Recessed Towel Pickup Flap Chute (x=8..19, y=24..26)
    c.stroke_rect(8, 24, 19, 26, st2)
    c.fill_rect(9, 25, 18, 25, st1)
    c.hline(9, 18, 24, st4)

    # Sturdy dark steel leveling feet (y=28..29)
    c.fill_rect(7, 28, 9, 29, kr1)
    c.fill_rect(22, 28, 24, 29, kr1)

    c.save("jp-j06-onsen-foot-towel-vm")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j06-onsen-shateki-shop", 4, 3, "A"),
    ("jp-j06-smartball-row", 3, 2, "A"),
    ("jp-j06-onsen-jizo-shrine", 3, 3, "A"),
    ("jp-j06-onsen-rickshaw-rk", 3, 2, "C"),
    ("jp-j06-onsen-kokeshi-disp", 3, 2, "A"),
    ("jp-j06-onsen-arcade-retro", 3, 2, "A"),
    ("jp-j06-onsen-sign-cluster", 2, 3, "C"),
    ("jp-j06-onsen-umbrella-ln", 2, 2, "C"),
    ("jp-j06-onsen-bus-shuttle", 3, 2, "A"),
    ("jp-j06-onsen-foot-towel-vm", 2, 2, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 316
    cell_h = 330
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J06 Onsen, Ryokan & Sento - Batch j06_b08 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_onsen_shateki_shop()
    gen_smartball_row()
    gen_onsen_jizo_shrine()
    gen_onsen_rickshaw_rk()
    gen_onsen_kokeshi_disp()
    gen_onsen_arcade_retro()
    gen_onsen_sign_cluster()
    gen_onsen_umbrella_ln()
    gen_onsen_bus_shuttle()
    gen_onsen_foot_towel_vm()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
