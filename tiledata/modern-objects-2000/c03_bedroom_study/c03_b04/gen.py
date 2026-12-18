#!/usr/bin/env python3
"""1-Pass blank-slate Carbon Medium generator for c03_b04:
컴퓨터 책상·게이밍 데스크·의자 10종 (Modern Objects 2,000).

Outputs 10 palette-locked 1x PNGs into pieces/<id>.png and renders preview_4x.png.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append(rgb)
        out[name] = ramp
    return out


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c03-desk-gaming-rgb (3x2 = 48x32, Form Class B)
# Matte-black carbon gaming desk (deep 6px+ top with RGB keyboard, mouse,
# headset) + 2 slim thin-bezel monitors
# ---------------------------------------------------------------------------
def draw_desk_gaming_rgb() -> Path:
    c = Canvas(3, 2)  # 48x32
    kuro = R["kuro"]
    steel = R["steel"]
    navy = R["navy"]
    teal = R["teal"]
    pink = R["pink"]
    blue = R["blue"]
    red = R["red"]
    green = R["green"]
    yellow = R["yellow"]
    cw = R["coolwhite"]
    pave = R["pavement"]
    asph = R["asphalt"]

    # Ground contact shadow (opaque dark tone, slight bottom-right offset)
    c.hline(4, 10, 30, pave[0])
    c.hline(38, 44, 30, pave[0])
    c.hline(8, 40, 29, asph[0])

    # Rear modesty cable tray & hanging power brick under desk (y=21..24)
    c.rect(8, 21, 39, 23, kuro[1])
    c.hline(8, 39, 24, kuro[0])
    # Subtle RGB ambient wall/under-desk bounce
    c.hline(11, 21, 22, pink[1])
    c.hline(26, 36, 22, teal[1])
    # Braided display cables dropping into tray
    c.vline(15, 21, 23, kuro[0])
    c.vline(32, 21, 23, kuro[0])

    # Strictly vertical Z/T steel gaming legs (left x=4..7, right x=40..43)
    # Rear inner support posts (darker, depth offset)
    c.rect(8, 22, 9, 28, kuro[0])
    c.rect(38, 22, 39, 28, kuro[0])
    c.vline(8, 22, 27, kuro[1])
    c.vline(38, 22, 27, kuro[1])

    # Front main vertical legs
    for lx in (4, 40):
        c.rect(lx, 21, lx + 3, 29, kuro[0])
        c.vline(lx + 1, 21, 28, kuro[3])  # top-left lit vertical edge
        c.vline(lx + 2, 21, 28, kuro[2])
        # Crimson gamer accent gusset at top of leg
        c.set(lx + 1, 22, red[3])
        c.set(lx + 2, 22, red[2])
        c.set(lx + 1, 23, red[2])
        # Leveling foot pad at y=29..30
        c.hline(lx - 1, lx + 4, 29, kuro[2])
        c.hline(lx - 1, lx + 4, 30, kuro[0])
        c.set(lx, 29, kuro[4])

    # Deep 3/4 Matte-Black Carbon Tabletop (x=2..45, y=13..20 -> 7px top + 1px front lip)
    c.rect(2, 13, 45, 20, kuro[0])
    c.rect(3, 14, 44, 19, kuro[2])
    # Subtle carbon-fiber top-left sheen
    for y in range(14, 19):
        for x in range(3, 20):
            if (x + y) % 4 == 0:
                c.set(x, y, kuro[3])
    c.hline(3, 44, 14, kuro[3])
    # Ergonomic subtle center cockpit notch highlight on front bevel (y=20)
    c.hline(3, 44, 20, kuro[3])
    # Embedded RGB front edge accent strip
    c.hline(4, 13, 20, pink[3])
    c.hline(14, 23, 20, blue[4])
    c.hline(24, 33, 20, teal[4])
    c.hline(34, 43, 20, pink[4])
    # 1px dark under-eave shadow at y=21 across knee space
    c.hline(3, 44, 21, kuro[0])

    # Extended XXL RGB Gaming Desk Mat (x=10..39, y=15..19)
    c.rect(10, 15, 39, 19, kuro[1])
    # Glowing RGB stitched border around mat
    c.hline(11, 24, 15, pink[3])
    c.hline(25, 38, 15, teal[4])
    c.hline(11, 24, 19, blue[4])
    c.hline(25, 38, 19, green[4])
    c.vline(10, 16, 18, pink[3])
    c.vline(39, 16, 18, teal[4])

    # Dual Monitor Arm Base clamped at rear center (x=22..25, y=12..14)
    c.rect(22, 12, 25, 14, kuro[0])
    c.rect(23, 12, 24, 13, kuro[3])
    # Monitor necks
    c.rect(14, 12, 16, 14, kuro[1])
    c.set(15, 13, kuro[3])
    c.rect(31, 12, 33, 14, kuro[1])
    c.set(32, 13, kuro[3])

    # --- SLIM Thin-Bezel Monitor 1 (Left: x=6..23, y=2..12 -> 1px bezel!) ---
    c.rect(6, 2, 23, 12, kuro[0])
    c.hline(7, 22, 2, kuro[3])  # 1px slim top edge highlight (NO thick CRT forehead!)
    # Screen active area: x=7..22, y=3..11 (cyberpunk action RPG game scene)
    c.rect(7, 3, 22, 7, navy[1])
    c.rect(7, 8, 22, 11, navy[0])
    # Neon city skyline & synthwave horizon in game
    c.hline(7, 22, 7, pink[3])
    c.rect(11, 4, 13, 7, navy[3])
    c.vline(12, 4, 6, teal[4])
    c.rect(16, 3, 18, 7, blue[2])
    c.set(17, 5, pink[4])
    # Perspective synth grid & player hero sprite
    c.hline(12, 16, 9, teal[5])
    c.set(14, 8, cw[5])
    c.set(10, 10, pink[3])
    c.set(19, 10, teal[3])
    # Crisp 1px top-left HP / Mana HUD bars
    c.hline(8, 10, 3, green[4])
    c.hline(8, 9, 4, yellow[4])
    # Crisp bottom 1px chin with tiny power LED
    c.hline(7, 22, 12, kuro[1])
    c.set(21, 12, teal[4])

    # --- SLIM Thin-Bezel Monitor 2 (Right: x=24..41, y=2..12 -> 1px bezel!) ---
    c.rect(24, 2, 41, 12, kuro[0])
    c.hline(25, 40, 2, kuro[3])  # 1px slim top edge
    # Screen active area: x=25..40, y=3..11 (Stream chat + voice channels + minimap)
    c.rect(25, 3, 28, 11, kuro[1])  # left sidebar
    c.set(26, 4, teal[4])
    c.set(26, 6, pink[4])
    c.set(26, 8, yellow[4])
    c.rect(29, 3, 40, 11, navy[0])
    # Chat / waveform lines
    c.hline(30, 35, 4, cw[4])
    c.hline(30, 38, 5, blue[4])
    c.hline(30, 34, 7, pink[4])
    c.hline(30, 39, 8, cw[3])
    c.hline(30, 36, 10, teal[4])
    # Subtle glass diagonal sheen
    c.set(38, 3, navy[3])
    c.set(37, 4, navy[3])
    c.hline(25, 40, 12, kuro[1])
    c.set(39, 12, teal[4])

    # --- Peripherals on the deep 3/4 tabletop ---
    # 65% RGB Mechanical Keyboard (x=14..27, y=16..18)
    c.rect(14, 16, 27, 18, kuro[0])
    # Rainbow RGB backlit keycap rows
    rgb_keys = [pink[4], red[4], yellow[4], green[4], teal[4], blue[4], pink[3]]
    for i, kx in enumerate(range(15, 27)):
        col = rgb_keys[i % len(rgb_keys)]
        c.set(kx, 16, col)
        c.set(kx, 17, cw[4] if i % 2 == 0 else col)
    c.hline(17, 23, 18, kuro[3])  # spacebar

    # Ultralight RGB Gaming Mouse (x=31..33, y=16..18)
    c.rect(31, 16, 33, 18, kuro[0])
    c.set(32, 16, teal[5])  # scroll wheel glow
    c.set(32, 17, kuro[4])
    c.set(32, 18, pink[4])  # palm RGB logo

    # Gaming Headset on left side of desk (x=4..8, y=14..18)
    c.hline(5, 7, 14, kuro[4])  # headband arch
    c.set(4, 15, kuro[2])
    c.set(8, 15, kuro[2])
    c.rect(4, 16, 5, 17, kuro[1])  # left earcup
    c.set(4, 16, pink[4])  # RGB earcup ring
    c.rect(7, 16, 8, 17, kuro[1])  # right earcup
    c.set(8, 16, teal[4])

    # Tall Neon Energy Drink Can on right (x=41..43, y=13..17)
    c.rect(41, 13, 43, 17, kuro[0])
    c.set(42, 13, steel[5])  # silver pull-tab top
    c.set(42, 14, green[4])
    c.set(42, 15, kuro[1])
    c.set(42, 16, green[5])

    return c.save("mo2k-c03-desk-gaming-rgb")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-desk-mac-minimal (3x2 = 48x32, Form Class B)
# Warm oak standing desk with wide slim silver 32-inch studio monitor,
# desk mat, mechanical keyboard, warm monitor lightbar
# ---------------------------------------------------------------------------
def draw_desk_mac_minimal() -> Path:
    c = Canvas(3, 2)  # 48x32
    cedar = R["cedar"]
    wood = R["wood"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    kuro = R["kuro"]
    blue = R["blue"]
    teal = R["teal"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    green = R["green"]
    cream = R["cream"]
    foli = R["foliage"]
    brick = R["brick"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # Ground contact shadow
    c.hline(4, 11, 30, pave[0])
    c.hline(37, 44, 30, pave[0])
    c.hline(10, 38, 29, pave[0])

    # Clean under-desk cable management tray (white/silver)
    c.rect(10, 21, 37, 22, cw[1])
    c.hline(10, 37, 23, cw[0])

    # Motorized Standing Desk Dual-Column White/Silver Legs (strictly vertical)
    for lx in (5, 39):
        # Inner telescoping stage
        c.rect(lx, 21, lx + 3, 29, cw[0])
        c.vline(lx + 1, 21, 24, cw[4])
        c.vline(lx + 2, 21, 24, cw[3])
        # Outer lower column stage
        c.vline(lx + 1, 25, 28, white[5])
        c.vline(lx + 2, 25, 28, cw[4])
        # Sleek T-foot base at y=29..30
        c.hline(lx - 1, lx + 4, 29, white[5])
        c.hline(lx - 1, lx + 4, 30, cw[0])

    # Warm Oak Standing Desk Tabletop (x=2..45, y=13..20 -> deep 7px 3/4 slab!)
    c.rect(2, 13, 45, 20, wood[1])  # warm dark-brown wood contour (no pure black)
    c.rect(3, 14, 44, 19, cedar[4])
    # Top-left warm sunlight highlight & natural oak grain lines
    c.hline(3, 44, 14, cedar[5])
    c.hline(3, 24, 14, cedar[6])
    for gx, gy in ((5, 16), (6, 16), (9, 18), (10, 18), (36, 16), (37, 16), (40, 18), (41, 18)):
        c.set(gx, gy, cedar[3])
    for gx, gy in ((7, 15), (8, 15), (38, 15), (42, 17)):
        c.set(gx, gy, cedar[5])
    # Solid oak front slab thickness (y=20) + 1px under-eave shadow (y=21)
    c.hline(3, 44, 20, cedar[3])
    c.hline(3, 20, 20, cedar[4])
    c.hline(4, 43, 21, wood[1])

    # Digital height-preset controller mounted under right front edge (x=35..38, y=20..21)
    c.rect(35, 20, 38, 21, kuro[1])
    c.set(36, 20, teal[5])  # glowing "112" OLED height readout
    c.set(37, 20, cw[5])

    # Charcoal Wool-Felt Desk Mat (x=12..35, y=15..19)
    c.rect(12, 15, 35, 19, asph[2])
    c.hline(12, 35, 15, asph[3])
    c.hline(12, 35, 19, asph[1])

    # Aluminum Studio Display Stand & Mac Studio Mini Cube
    c.rect(22, 12, 25, 14, steel[2])
    c.rect(23, 12, 24, 14, steel[5])
    # Silver Mac Studio on right (x=37..41, y=12..15: clean 2px top + 2px front)
    c.rect(37, 12, 41, 15, steel[1])
    c.hline(38, 40, 12, cw[5])
    c.hline(38, 40, 13, steel[5])
    c.hline(38, 40, 14, steel[3])
    c.set(38, 14, kuro[1])  # front SD slot
    c.set(40, 14, white[6])  # tiny status LED

    # --- Wide Slim Silver 32-inch Studio Monitor (x=10..37, y=2..12) ---
    # 1px machined aluminum outer frame + 1px inner dark glass rim (SLIM flat panel!)
    c.rect(10, 2, 37, 12, steel[2])
    c.hline(11, 36, 2, steel[5])
    c.vline(10, 2, 11, steel[4])
    # Active 5K Retina screen (x=11..36, y=3..11)
    # Minimalist warm California dune/coastal wallpaper
    c.rect(11, 3, 36, 6, blue[4])
    c.hline(11, 36, 3, blue[3])
    c.hline(11, 36, 6, teal[4])
    c.rect(11, 7, 36, 11, orange[4])
    c.hline(11, 36, 7, cream[5])
    c.hline(20, 36, 9, orange[3])
    # Clean floating creative window (Figma / code / notes)
    c.rect(15, 4, 29, 9, white[6])
    c.hline(15, 29, 4, cw[4])  # titlebar
    c.set(16, 4, red[3])  # traffic light dots
    c.set(17, 4, yellow[4])
    c.set(18, 4, green[4])
    c.rect(16, 6, 21, 8, blue[4])  # design canvas card
    c.hline(23, 28, 6, cw[2])
    c.hline(23, 27, 7, cw[3])
    c.hline(23, 26, 8, orange[4])
    # Translucent macOS bottom dock
    c.hline(18, 29, 11, cw[5])
    c.set(20, 11, blue[3])
    c.set(22, 11, orange[3])
    c.set(24, 11, teal[3])
    c.set(26, 11, kuro[2])

    # --- Warm Monitor Lightbar clipped at top center (x=18..29, y=1..2) ---
    c.hline(18, 29, 1, kuro[2])
    c.set(23, 1, kuro[4])
    c.set(24, 1, kuro[4])
    # Warm golden downward task light edge along top of screen bezel
    c.hline(19, 28, 2, yellow[5])

    # --- Custom White/Grey Mechanical Keyboard & Mouse on Desk Mat ---
    c.rect(15, 16, 27, 18, steel[1])
    c.hline(16, 26, 16, white[6])
    c.hline(16, 26, 17, cw[4])
    c.set(16, 16, orange[3])  # artisan orange ESC keycap!
    c.set(26, 17, teal[3])    # accent enter keycap
    c.hline(18, 23, 18, white[5])  # spacebar

    # Minimal white ergonomic wireless mouse (x=30..32, y=16..18)
    c.rect(30, 16, 32, 18, steel[2])
    c.set(31, 16, white[6])
    c.set(31, 17, white[5])

    # Left Desk Decor: Potted green succulent + warm ceramic coffee mug
    # Mini terracotta succulent (x=4..6, y=11..15)
    c.rect(4, 13, 6, 15, brick[2])
    c.set(5, 14, brick[4])
    c.set(5, 11, foli[5])
    c.hline(4, 6, 12, foli[4])
    c.set(6, 12, foli[2])
    # Ceramic mug (x=7..9, y=15..17)
    c.rect(7, 15, 9, 17, cw[1])
    c.set(8, 15, wood[2])   # espresso crema
    c.set(8, 16, white[6])  # white ceramic body
    c.set(10, 16, white[5])  # mug handle

    return c.save("mo2k-c03-desk-mac-minimal")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-desk-lshape-pc (3x3 = 48x48, Form Class B)
# Spacious L-shaped charcoal-and-oak corner PC workstation with thin monitor,
# glowing glass PC tower, and side drawer
# ---------------------------------------------------------------------------
def draw_desk_lshape_pc() -> Path:
    c = Canvas(3, 3)  # 48x48
    cedar = R["cedar"]
    wood = R["wood"]
    kuro = R["kuro"]
    steel = R["steel"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    pink = R["pink"]
    glass = R["glass"]
    cw = R["coolwhite"]
    white = R["white"]
    yellow = R["yellow"]
    red = R["red"]
    green = R["green"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # --- Ground Shadows ---
    c.hline(3, 9, 34, pave[0])      # under left steel leg
    c.hline(8, 30, 33, pave[0])     # under back modesty frame
    c.rect(30, 44, 45, 45, pave[0]) # under right return drawer pedestal

    # --- Under-Desk Left Wing Support Frame & Modesty Panel (y=23..34) ---
    # Charcoal modesty panel under main top (x=7..30, y=23..27)
    c.rect(7, 23, 30, 26, kuro[1])
    c.hline(7, 30, 27, kuro[0])
    # Inner corner vertical support leg (x=28..30, y=23..33)
    c.rect(28, 23, 30, 33, kuro[0])
    c.vline(29, 24, 32, kuro[2])
    # Left outer charcoal steel frame leg (strictly vertical x=3..6, y=23..34)
    c.rect(3, 23, 6, 34, kuro[0])
    c.vline(4, 23, 33, kuro[3])
    c.vline(5, 23, 33, kuro[2])
    c.hline(3, 7, 34, kuro[1])

    # --- Spacious L-Shaped Warm Oak Tabletop ---
    # Main horizontal wing: x=2..45, y=13..21 (8px deep 3/4 surface)
    # Right forward return wing: x=30..45, y=21..36 (extends downward on right!)
    c.rect(2, 13, 45, 22, wood[1])
    c.rect(30, 21, 45, 37, wood[1])

    # Fill oak wood top seamlessly across the L-shape
    c.rect(3, 14, 44, 20, cedar[4])
    c.rect(31, 20, 44, 35, cedar[4])
    # Top-left warm wood highlights
    c.hline(3, 31, 14, cedar[6])
    c.hline(32, 44, 14, cedar[5])
    c.vline(3, 14, 20, cedar[5])
    c.vline(31, 22, 35, cedar[5])
    # Wood grain streaks on both wings
    for gx, gy in ((5, 16), (6, 16), (26, 15), (27, 15), (35, 24), (36, 24), (39, 29), (40, 29), (34, 33), (35, 33)):
        c.set(gx, gy, cedar[3])
    for gx, gy in ((4, 18), (28, 18), (33, 26), (41, 31)):
        c.set(gx, gy, cedar[5])

    # Front oak slab bevels (1px front edge + 1px dark under-lip)
    # Main wing left front edge (x=3..30, y=21)
    c.hline(3, 30, 21, cedar[3])
    c.hline(3, 30, 22, wood[1])
    c.hline(7, 29, 23, kuro[0])  # eave shadow over knee well
    # Right L-return front edge (x=31..44, y=36)
    c.hline(31, 44, 36, cedar[3])
    c.hline(31, 44, 37, wood[1])

    # --- Built-in Charcoal 2-Drawer Storage Pedestal under Right Wing (x=30..45, y=38..44) ---
    c.rect(30, 38, 45, 44, kuro[0])
    c.hline(31, 44, 38, kuro[1])  # eave shadow directly below oak return lip
    # Upper drawer (y=39..41)
    c.rect(31, 39, 44, 40, kuro[2])
    c.hline(31, 44, 39, kuro[3])
    c.hline(36, 39, 40, steel[5])  # brushed silver pull
    c.hline(31, 44, 41, kuro[0])   # drawer seam
    # Lower drawer (y=42..43)
    c.rect(31, 42, 44, 43, kuro[2])
    c.hline(36, 39, 42, steel[5])  # brushed silver pull
    # Base plinth
    c.hline(31, 44, 44, kuro[1])

    # --- Slim 27-inch Thin-Bezel Monitor on Main Left/Center Wing (x=8..27, y=2..13) ---
    # Stand neck & flat base
    c.rect(16, 12, 19, 15, kuro[1])
    c.hline(15, 20, 15, kuro[2])
    # Monitor slim 1px bezel (x=8..27, y=2..12)
    c.rect(8, 2, 27, 12, kuro[0])
    c.hline(9, 26, 2, kuro[3])
    # Dual-pane workspace screen (x=9..26, y=3..11)
    c.rect(9, 3, 17, 11, navy[0])   # dark code editor pane
    c.hline(10, 14, 4, pink[4])
    c.hline(11, 16, 5, teal[4])
    c.hline(11, 15, 6, yellow[4])
    c.hline(10, 16, 8, blue[4])
    c.hline(11, 14, 9, green[4])
    c.rect(18, 3, 26, 11, blue[2])  # right preview / 3D viewport pane
    c.rect(19, 4, 25, 9, cw[5])
    c.rect(20, 5, 24, 7, teal[3])
    c.hline(20, 23, 8, kuro[3])
    c.hline(9, 26, 12, kuro[1])
    c.set(25, 12, teal[4])

    # --- Glowing Glass RGB PC Tower on Back-Right Corner of L-Desk (x=33..43, y=2..17) ---
    # Strict 3/4 rectangular case: 4px flat top (y=2..5) + front/glass showcase (y=6..17)
    c.rect(33, 2, 43, 17, kuro[0])
    # 4px top face (y=3..5)
    c.rect(34, 3, 42, 5, kuro[2])
    c.hline(34, 42, 3, kuro[3])
    c.hline(35, 41, 4, kuro[1])  # top magnetic radiator mesh
    c.set(36, 4, teal[3])
    c.set(39, 4, pink[3])
    c.set(35, 5, teal[5])        # top-front power button LED
    c.hline(34, 42, 6, kuro[4])  # crisp 1px front top edge
    # Tempered glass front showing 2 rounded glowing RGB ring fans (y=7..16)
    c.rect(34, 7, 42, 16, glass[0])
    # Upper cyan ring fan (x=36..40, y=7..11, rounded corners)
    c.hline(37, 39, 7, teal[5])
    c.hline(37, 39, 11, teal[3])
    c.vline(36, 8, 10, teal[5])
    c.vline(40, 8, 10, teal[3])
    c.rect(37, 8, 39, 10, teal[1])
    c.set(38, 9, cw[5])
    c.set(37, 8, glass[5])
    # Lower magenta ring fan (x=36..40, y=12..16, rounded corners)
    c.hline(37, 39, 12, pink[5])
    c.hline(37, 39, 16, pink[3])
    c.vline(36, 13, 15, pink[5])
    c.vline(40, 13, 15, pink[3])
    c.rect(37, 13, 39, 15, pink[1])
    c.set(38, 14, cw[5])
    # Glass reflection highlight on left edge
    c.vline(34, 8, 14, glass[4])

    # --- Desk Mat, Keyboard, Mouse on Main Wing ---
    c.rect(8, 15, 29, 19, asph[2])
    c.hline(8, 29, 15, asph[3])
    # Keyboard (x=10..21, y=16..18)
    c.rect(10, 16, 21, 18, kuro[0])
    c.hline(11, 20, 16, cw[4])
    c.hline(11, 20, 17, cw[3])
    c.set(11, 16, red[3])
    c.hline(13, 18, 18, cw[5])
    # Mouse (x=24..26, y=16..18)
    c.rect(24, 16, 26, 18, kuro[0])
    c.set(25, 16, teal[4])
    c.set(25, 17, kuro[3])

    # Left speaker / desk clock (x=4..6, y=14..17)
    c.rect(4, 14, 6, 17, kuro[1])
    c.set(5, 14, kuro[3])
    c.set(5, 16, yellow[4])

    # --- Items on Right L-Return Surface (x=32..43, y=19..35) ---
    # Smartphone on stand (x=33..36, y=19..22)
    c.rect(33, 19, 36, 22, kuro[0])
    c.rect(34, 19, 35, 21, blue[4])
    c.set(34, 19, cw[5])

    # Open A4 Hardcover Notebook & Pen on Return Wing (x=33..42, y=24..30)
    c.rect(33, 24, 42, 30, navy[1])  # navy notebook cover border
    c.rect(34, 24, 37, 29, white[6]) # left page
    c.rect(38, 24, 41, 29, white[5]) # right page
    c.vline(37, 24, 29, cw[2])       # center spine crease
    c.hline(35, 36, 26, cw[2])
    c.hline(35, 36, 28, cw[2])
    c.hline(39, 40, 26, blue[3])
    c.set(39, 24, red[3])            # red ribbon bookmark
    c.set(39, 30, red[3])
    # Brass pen beside notebook
    c.vline(43, 25, 29, yellow[4])
    c.set(43, 24, kuro[1])

    # Coaster & Mug near front corner of L-return (x=34..37, y=32..34)
    c.rect(34, 32, 36, 34, white[5])
    c.set(35, 32, wood[2])
    c.set(37, 33, white[4])

    return c.save("mo2k-c03-desk-lshape-pc")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-desk-laptop-study (2x2 = 32x32, Form Class B)
# Compact birch study desk with open silver laptop, notebook, pen cup,
# iced americano, and slim desk lamp
# ---------------------------------------------------------------------------
def draw_desk_laptop_study() -> Path:
    c = Canvas(2, 2)  # 32x32
    cream = R["cream"]
    cedar = R["cedar"]
    wood = R["wood"]
    steel = R["steel"]
    kuro = R["kuro"]
    cw = R["coolwhite"]
    white = R["white"]
    blue = R["blue"]
    teal = R["teal"]
    yellow = R["yellow"]
    red = R["red"]
    green = R["green"]
    orange = R["orange"]
    pave = R["pavement"]

    # Ground shadow connecting legs
    c.hline(3, 28, 30, pave[0])
    c.hline(5, 27, 29, pave[0])

    # Rear birch legs (depth-offset inward & darker for authentic 3/4 depth)
    c.rect(6, 22, 7, 28, wood[2])
    c.vline(6, 22, 27, cedar[2])
    c.rect(24, 22, 25, 28, wood[2])
    c.vline(24, 22, 27, cedar[2])

    # Front vertical birch legs (x=3..5 and x=26..28, y=22..30)
    for lx in (3, 26):
        c.rect(lx, 21, lx + 2, 30, wood[2])
        c.vline(lx + 1, 22, 29, cream[4])
        c.set(lx + 1, 29, cedar[4])

    # Under-desk birch drawer apron (x=4..27, y=19..22)
    c.rect(3, 19, 28, 22, wood[2])
    c.rect(5, 20, 15, 21, cream[3])  # left drawer
    c.hline(9, 11, 20, cedar[2])     # recessed pull
    c.rect(17, 20, 26, 21, cream[3]) # right drawer
    c.hline(20, 22, 20, cedar[2])    # recessed pull

    # Deep 3/4 Light-Birch Tabletop (x=2..29, y=11..18 -> 7px top + 1px front lip)
    c.rect(2, 11, 29, 18, wood[2])
    c.rect(3, 12, 28, 17, cream[4])
    c.hline(3, 28, 12, cream[6])     # warm sunlit back-top highlight
    c.vline(3, 12, 17, cream[5])
    # Subtle birch wood grain
    for gx, gy in ((5, 14), (6, 14), (22, 13), (23, 13), (19, 16)):
        c.set(gx, gy, cream[3])
    # Front 1px birch bevel at y=18 + eave line y=19
    c.hline(3, 28, 18, cream[5])
    c.hline(16, 28, 18, cream[4])
    c.hline(4, 27, 19, wood[2])

    # --- Slim Modern Silver/White Desk Lamp on Top-Left (x=4..9, y=3..13) ---
    # Weighted round lamp base on desk
    c.rect(4, 12, 6, 13, steel[2])
    c.set(5, 12, white[6])
    # Vertical slim neck + angled LED bar head (x=5..10, y=3..11)
    c.vline(5, 4, 11, steel[4])
    c.vline(4, 5, 11, steel[2])
    c.hline(5, 10, 3, steel[4])
    c.hline(6, 10, 4, yellow[5])  # warm glowing LED strip under lamp bar!
    c.set(8, 5, cream[6])

    # --- Open Silver 14-inch Laptop in Center (x=11..21, y=5..16) ---
    # Slim upper display lid (x=11..21, y=5..11) — 1px bezel!
    c.rect(11, 5, 21, 11, kuro[1])
    c.hline(11, 21, 5, steel[5])  # thin 1px aluminum lid top edge
    # Bright study screen (x=12..20, y=6..10)
    c.rect(12, 6, 20, 10, white[6])
    c.hline(12, 20, 6, blue[3])   # lecture / browser top bar
    c.rect(13, 8, 15, 9, teal[4]) # diagram chart
    c.hline(17, 19, 8, cw[3])
    c.hline(17, 19, 9, orange[3])
    # Lower aluminum keyboard base resting flat on 3/4 tabletop (x=11..21, y=12..16)
    c.rect(11, 12, 21, 16, steel[2])
    c.rect(12, 12, 20, 15, steel[5])
    # Dark Chiclet keyboard matrix (x=12..20, y=12..13)
    c.rect(12, 12, 20, 13, kuro[2])
    c.set(14, 12, kuro[4])
    c.set(17, 13, kuro[4])
    # Center trackpad (x=15..17, y=14..15)
    c.rect(15, 14, 17, 15, steel[4])

    # --- Pen Cup at Back-Right (x=22..24, y=7..12) ---
    # Colorful pens/highlighters sticking up (y=7..9)
    c.vline(22, 8, 9, red[3])
    c.vline(23, 7, 9, yellow[4])
    c.vline(24, 8, 9, blue[3])
    # Ceramic sage/teal pen cup (y=10..12)
    c.rect(22, 10, 24, 12, teal[1])
    c.vline(23, 10, 11, teal[4])
    c.set(22, 10, teal[5])

    # --- Open Small Study Notebook on Front-Left (x=4..9, y=14..17) ---
    c.rect(4, 14, 9, 17, blue[2])
    c.rect(5, 14, 8, 16, white[6])
    c.set(6, 15, cw[3])
    c.set(7, 15, yellow[4])  # highlighter mark

    # --- Clear Cup of Iced Americano with Green Straw on Front-Right (x=25..28, y=13..17) ---
    # Green straw poking up cleanly at x=27, y=11..12
    c.set(27, 11, green[4])
    c.set(27, 12, green[4])
    # Clear dome lid / rim (y=13)
    c.hline(25, 28, 13, cw[5])
    # Dark espresso + floating ice cubes inside clear cup (x=25..28, y=14..17)
    c.rect(25, 14, 28, 17, wood[1])
    c.set(26, 14, cw[5])     # ice cube 1
    c.set(27, 15, cream[5])  # ice cube 2
    c.set(26, 16, wood[3])   # rich amber-brown coffee glow

    return c.save("mo2k-c03-desk-laptop-study")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-desk-drafting (2x2 = 32x32, Form Class B)
# Tilted wooden architect/artist drafting table with pinned blueprint sheet,
# ruler, and rolling supply caddy
# ---------------------------------------------------------------------------
def draw_desk_drafting() -> Path:
    c = Canvas(2, 2)  # 32x32
    cedar = R["cedar"]
    wood = R["wood"]
    kuro = R["kuro"]
    steel = R["steel"]
    blue = R["blue"]
    cw = R["coolwhite"]
    white = R["white"]
    yellow = R["yellow"]
    red = R["red"]
    orange = R["orange"]
    teal = R["teal"]
    pave = R["pavement"]

    # Ground contact shadows
    c.hline(3, 21, 30, pave[0])
    c.hline(22, 30, 30, pave[0])

    # --- Tubular Matte-Black Steel Drafting Frame Base (x=4..20, y=19..30) ---
    # Rear crossbar & angle-tilt mechanism (darker depth)
    c.hline(6, 18, 22, kuro[1])
    c.vline(8, 19, 25, kuro[1])
    c.vline(16, 19, 25, kuro[1])
    # Red tilt-lock handwheel knob on side of mechanism
    c.set(19, 21, red[3])
    c.set(20, 21, red[4])
    # Strictly vertical main front legs (x=4..5 and x=18..19, y=19..30)
    for lx in (4, 18):
        c.rect(lx, 19, lx + 1, 29, kuro[0])
        c.vline(lx, 20, 28, kuro[3])
        c.hline(lx - 1, lx + 2, 29, kuro[2])
        c.hline(lx - 1, lx + 2, 30, kuro[0])
    # Footrest bar across front legs (y=26..27)
    c.hline(6, 17, 26, steel[4])
    c.hline(6, 17, 27, kuro[0])

    # --- Tilted Warm Maple/Oak Drafting Board (x=2..21, y=5..18) ---
    # Strictly rectangular horizontal/vertical edges (zero trapezoid!)
    c.rect(2, 5, 21, 18, wood[1])
    c.rect(3, 6, 20, 17, cedar[5])
    c.hline(3, 20, 6, cedar[6])   # sunlit top wooden edge
    c.vline(3, 6, 17, cedar[6])
    # Metal pencil-stop ledge along bottom edge of tilted board (y=18..19)
    c.hline(2, 21, 18, steel[5])
    c.hline(2, 21, 19, kuro[1])
    # Pencil & white eraser resting in the ledge
    c.hline(6, 10, 18, yellow[4])
    c.set(11, 18, red[4])
    c.hline(14, 15, 18, white[6])

    # Clamp-on Swing Architect Task Light at Top-Right of Board (x=15..20, y=1..5)
    c.vline(19, 2, 5, kuro[2])
    c.hline(15, 19, 1, kuro[2])
    c.hline(14, 17, 2, kuro[3])
    c.hline(14, 17, 3, yellow[5])  # warm bulb glow over blueprint!

    # --- Pinned Architectural Blueprint Sheet (x=4..18, y=7..16) ---
    c.rect(4, 7, 18, 16, blue[2])
    c.frame(5, 8, 17, 15, blue[4])  # blueprint titleblock border
    # Crisp white floorplan / elevation technical drawing lines
    c.frame(6, 9, 12, 13, cw[5])
    c.vline(9, 9, 13, cw[5])
    c.hline(6, 12, 11, blue[5])
    c.rect(14, 9, 16, 11, blue[4])
    c.hline(14, 16, 14, cw[5])
    # 4 corner masking-tape tabs holding blueprint down
    for tx, ty in ((4, 7), (18, 7), (4, 16), (18, 16)):
        c.set(tx, ty, yellow[5])

    # Amber/Yellow Transparent Triangle & T-Square Ruler over Blueprint
    c.hline(10, 19, 12, yellow[4])  # T-square blade
    c.vline(19, 11, 13, kuro[2])    # T-square head on right board edge
    c.set(13, 10, yellow[5])        # drafting triangle peak
    c.hline(12, 14, 11, yellow[4])

    # --- Rolling White Art/Drafting Supply Caddy on Right (x=22..30, y=15..30) ---
    # Rolled white blueprint tubes & colorful markers sticking up from top tray (y=10..15)!
    # Rolled blueprint tubes (x=23..25, y=10..15)
    c.rect(23, 10, 24, 15, cw[2])
    c.vline(23, 10, 15, white[6])
    c.set(24, 10, blue[3])          # blue inner curl of rolled plan!
    c.rect(25, 11, 26, 15, cw[3])
    c.vline(25, 11, 15, white[5])
    # Copic markers / brush pens in right slot (x=27..29, y=12..15)
    c.vline(27, 12, 15, orange[4])
    c.vline(28, 13, 15, teal[4])
    c.vline(29, 12, 15, red[3])

    # Caddy Body (Class A/B mini box: 4px 3/4 top tray y=15..18 + drawer front y=19..28)
    c.rect(22, 15, 30, 28, cw[0])
    # 4px top tray rim & recessed divider (y=15..18)
    c.rect(23, 15, 29, 17, cw[3])
    c.hline(23, 29, 18, white[6])   # crisp 1px front top edge
    c.hline(23, 29, 19, cw[1])      # 1px eave shadow
    # Two storage drawers (y=20..23 and y=24..27)
    c.rect(23, 20, 29, 23, white[5])
    c.hline(25, 27, 21, cw[2])      # handle 1
    c.hline(23, 29, 24, cw[1])      # seam
    c.rect(23, 25, 29, 27, white[5])
    c.hline(25, 27, 26, cw[2])      # handle 2
    # Twin rolling casters at y=29..30
    c.rect(23, 29, 24, 30, kuro[1])
    c.rect(28, 29, 29, 30, kuro[1])

    return c.save("mo2k-c03-desk-drafting")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-chair-gaming-blk (1x2 = 16x32, Form Class C)
# High-back racing-style black gaming chair with crimson bolstering,
# lumbar pillow, armrests, and 5-star casters (front-facing 3/4!)
# ---------------------------------------------------------------------------
def draw_chair_gaming_blk() -> Path:
    c = Canvas(1, 2)  # 16x32
    kuro = R["kuro"]
    red = R["red"]
    steel = R["steel"]
    cw = R["coolwhite"]
    pave = R["pavement"]

    # Ground shadow under 5-star caster footprint
    c.hline(3, 12, 30, pave[0])
    c.hline(4, 11, 29, pave[0])

    # --- High-Back Racing Bucket Backrest (y=2..17) ---
    # Headrest crest (x=5..10, y=2..6)
    c.hline(6, 9, 2, kuro[0])
    c.rect(5, 3, 10, 6, kuro[0])
    c.hline(6, 9, 3, red[3])      # crimson top racing stripe
    c.set(6, 3, red[4])
    c.rect(6, 4, 9, 4, kuro[3])
    # Neck pillow strapped at y=5..6
    c.rect(6, 5, 9, 6, red[3])
    c.hline(6, 9, 5, red[4])
    c.set(7, 5, cw[5])            # tiny embroidered logo dot

    # Winged shoulder & torso bucket backrest (x=3..12, y=7..16)
    c.rect(3, 7, 12, 16, kuro[0])
    # Cut upper-outer shoulder corners for sleek racing bucket silhouette
    c.clear(3, 7)
    c.clear(12, 7)
    c.set(4, 7, kuro[0])
    c.set(11, 7, kuro[0])
    # Harness pass-through vents at y=8
    c.set(6, 8, kuro[0])
    c.set(9, 8, kuro[0])
    c.set(7, 8, kuro[2])
    c.set(8, 8, kuro[2])
    # Crimson contoured side bolsters (x=4 and x=11, y=8..16)
    c.vline(4, 8, 15, red[4])     # left lit crimson bolster
    c.vline(5, 9, 13, red[2])
    c.vline(11, 8, 15, red[2])    # right shaded crimson bolster
    c.vline(10, 9, 13, red[1])
    # Quilted matte-black center spine panel (x=6..9, y=9..13)
    c.rect(6, 9, 9, 13, kuro[2])
    c.hline(6, 9, 10, kuro[1])
    c.hline(6, 9, 12, kuro[1])
    c.set(6, 9, kuro[3])

    # Plump Crimson Lumbar Support Pillow (x=5..10, y=14..16)
    c.rect(5, 14, 10, 16, red[2])
    c.hline(5, 9, 14, red[4])
    c.hline(6, 9, 15, red[3])

    # --- 4D T-Armrests (x=1..3 and x=12..14, y=14..20) ---
    # Top flat 3/4 armrest pads (2px top surface + 1px front edge)
    c.rect(1, 14, 3, 16, kuro[0])
    c.hline(1, 3, 14, kuro[4])
    c.hline(1, 3, 15, kuro[3])
    c.vline(2, 17, 20, kuro[1])   # left armrest vertical post

    c.rect(12, 14, 14, 16, kuro[0])
    c.hline(12, 14, 14, kuro[3])
    c.hline(12, 14, 15, kuro[2])
    c.vline(13, 17, 20, kuro[0])  # right armrest vertical post

    # --- Deep 3/4 Contoured Seat Pan (x=3..12, y=17..21) ---
    c.rect(3, 17, 12, 21, kuro[0])
    # 3px visible top seat surface (y=17..19)
    c.rect(5, 17, 10, 19, kuro[2])
    c.hline(5, 9, 17, kuro[3])
    # Raised crimson side thigh bolsters on seat top!
    c.vline(4, 17, 19, red[4])
    c.vline(11, 17, 19, red[2])
    # 2px front seat lip (y=20..21) with crimson piping
    c.hline(4, 11, 20, red[3])
    c.hline(4, 11, 21, kuro[1])

    # --- Gas-Lift Cylinder & 5-Star Caster Base (y=22..30) ---
    # Seat mechanism & hydraulic piston (x=7..8, y=22..26)
    c.rect(6, 22, 9, 23, kuro[1])
    c.vline(7, 23, 26, steel[3])
    c.vline(8, 23, 26, kuro[0])

    # Rear-angled spokes (higher y=25..26, darker for 3/4 depth)
    c.set(4, 26, kuro[1])
    c.set(5, 26, kuro[1])
    c.set(10, 26, kuro[1])
    c.set(11, 26, kuro[1])
    # Front-left, front-center, front-right spokes (y=26..28 with red racing inlays)
    c.hline(3, 12, 27, kuro[2])
    c.set(5, 27, red[3])
    c.set(10, 27, red[2])
    c.set(7, 27, kuro[3])
    c.set(8, 27, kuro[2])

    # 5 dual-wheel casters (back-left x=3 y=27..28, front-left x=4 y=28..30,
    # center-front x=7..8 y=28..30, front-right x=11 y=28..30, back-right x=12 y=27..28)
    for wx, wy in ((3, 28), (5, 29), (8, 29), (10, 29), (12, 28)):
        c.set(wx, wy - 1, kuro[2])
        c.set(wx, wy, kuro[0])
    c.set(5, 30, kuro[0])
    c.set(8, 30, kuro[0])
    c.set(10, 30, kuro[0])

    return c.save("mo2k-c03-chair-gaming-blk")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-chair-ergo-mesh (1x2 = 16x32, Form Class C)
# Modern grey breathable-mesh ergonomic task chair with headrest,
# curved lumbar frame, and silver wheel base (front-facing 3/4!)
# ---------------------------------------------------------------------------
def draw_chair_ergo_mesh() -> Path:
    c = Canvas(1, 2)  # 16x32
    ibu = R["ibushi"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    pave = R["pavement"]

    # Ground contact shadow
    c.hline(3, 12, 30, pave[0])
    c.hline(5, 10, 29, pave[0])

    # --- Curved Breathable Mesh Headrest (x=5..10, y=3..6) ---
    c.rect(5, 3, 10, 6, steel[1])
    c.hline(6, 9, 3, cw[4])  # light-grey polymer top rim
    for y in (4, 5):
        for x in range(6, 10):
            c.set(x, y, ibu[3] if (x + y) % 2 == 0 else ibu[2])
    # Neck spine connector at y=6..7
    c.rect(7, 6, 8, 7, cw[3])

    # --- Ergonomic Sculpted Mesh Backrest (x=3..12, y=7..16) ---
    # Light-grey polymer outer shell frame
    c.rect(3, 7, 12, 16, steel[1])
    c.clear(3, 7)
    c.clear(12, 7)
    c.hline(5, 10, 7, cw[4])
    c.vline(4, 8, 15, cw[4])     # left lit polymer frame
    c.vline(11, 8, 15, cw[2])    # right shaded polymer frame
    # Breathable grey mesh weave inside (x=5..10, y=8..15) — smooth adjacent weave
    for y in range(8, 16):
        for x in range(5, 11):
            c.set(x, y, ibu[3] if (x + y) % 2 == 0 else ibu[2])
    # Visible Y-frame / horizontal lumbar support band behind mesh (y=12..13)
    c.hline(5, 10, 13, cw[3])
    c.set(7, 11, cw[3])
    c.set(8, 11, cw[2])
    c.set(6, 10, cw[3])
    c.set(9, 10, cw[2])

    # --- Contoured Grey Armrests (x=2..3 and x=12..13, y=14..19) ---
    c.rect(2, 14, 3, 15, ibu[4])
    c.set(2, 14, ibu[5])
    c.vline(2, 16, 19, cw[3])
    c.set(3, 19, steel[1])

    c.rect(12, 14, 13, 15, ibu[3])
    c.vline(13, 16, 19, cw[2])
    c.set(12, 19, steel[1])

    # --- Waterfall Breathable Mesh Seat Pan (x=3..12, y=17..21) ---
    c.rect(3, 17, 12, 21, steel[1])
    # 3px visible 3/4 seat top surface (y=17..19)
    for y in range(17, 20):
        for x in range(4, 12):
            c.set(x, y, ibu[4] if (x + y) % 2 == 0 else ibu[3])
    c.hline(4, 9, 17, ibu[5])
    # 2px curved front waterfall edge (y=20..21)
    c.hline(4, 11, 20, cw[3])
    c.hline(4, 11, 21, steel[1])

    # --- Polished Brushed-Silver 5-Star Wheel Base (y=22..30) ---
    # Under-seat tilt control box & chrome gas cylinder
    c.rect(6, 22, 9, 23, kuro[2])
    c.vline(7, 23, 26, cw[5])
    c.vline(8, 23, 26, steel[3])

    # Rear-angled silver spokes (depth-offset y=26, slightly darker steel[3])
    c.hline(4, 6, 26, steel[3])
    c.hline(9, 11, 26, steel[2])
    # Front-angled polished aluminum spokes (y=27..28, bright steel[5..6])
    c.hline(3, 12, 27, steel[5])
    c.set(4, 27, cw[5])
    c.set(7, 27, cw[5])
    c.hline(3, 12, 28, steel[1])

    # 5 dark twin-wheel casters cleanly connected
    for wx, wy in ((3, 28), (5, 29), (8, 29), (10, 29), (12, 28)):
        c.set(wx, wy, kuro[1])
    c.set(5, 30, kuro[0])
    c.set(8, 30, kuro[0])
    c.set(10, 30, kuro[0])

    return c.save("mo2k-c03-chair-ergo-mesh")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-chair-study-wood (1x2 = 16x32, Form Class C)
# Warm curved-plywood study desk chair with oatmeal seat pad and slim swivel base
# ---------------------------------------------------------------------------
def draw_chair_study_wood() -> Path:
    c = Canvas(1, 2)  # 16x32
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    kinari = R["kinari"]
    steel = R["steel"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    pave = R["pavement"]

    # Ground shadow
    c.hline(3, 12, 30, pave[0])
    c.hline(5, 10, 29, pave[0])

    # --- Warm Curved Bent-Plywood Backrest Shell (x=3..12, y=6..14) ---
    c.rect(3, 6, 12, 14, wood[1])
    # Round the upper & lower shell corners for authentic mid-century plywood curve
    for cx, cy in ((3, 6), (12, 6), (3, 14), (12, 14)):
        c.clear(cx, cy)
    c.hline(4, 11, 6, wood[1])
    c.hline(4, 11, 14, wood[1])
    # Sculpted curved oak/walnut plywood grain (concave shell shading: bright left, warm center, deep right)
    c.rect(4, 7, 11, 13, cedar[4])
    c.hline(5, 10, 7, cedar[6])    # top laminate edge highlight
    c.vline(4, 8, 12, cedar[5])    # lit left wing
    c.vline(5, 8, 12, cedar[5])
    c.rect(6, 9, 9, 12, cedar[3])  # subtle concave center depth
    c.vline(10, 8, 12, cedar[3])
    c.vline(11, 8, 12, cedar[2])   # shaded right wing
    # Subtle wood grain flecks + dual chrome backrest rivets
    c.set(7, 11, cw[4])
    c.set(8, 11, steel[3])

    # Open airy lumbar gap (y=15) with central brushed-steel spine bracket (x=7..8)
    c.vline(7, 14, 16, cw[5])
    c.vline(8, 14, 16, steel[3])

    # --- Curved Plywood Seat Shell + Plump Oatmeal Cushion (x=3..12, y=16..21) ---
    c.rect(3, 16, 12, 21, wood[1])
    c.clear(3, 16)
    c.clear(12, 16)
    # Bentwood side arms/cradles wrapping the cushion (x=3..4 and x=11..12)
    c.vline(4, 16, 20, cedar[5])
    c.vline(11, 16, 20, cedar[3])
    # 3px deep 3/4 oatmeal fabric seat pad (x=5..10, y=16..19)
    c.rect(5, 16, 10, 19, cream[5])
    c.hline(5, 9, 16, cream[6])
    c.hline(5, 10, 19, kinari[2])  # front cushion piping
    # Warm curved plywood front seat lip (y=20)
    c.hline(4, 11, 20, cedar[4])
    c.set(5, 20, cedar[5])
    c.hline(4, 11, 21, wood[1])

    # --- Connected Slim Brushed-Steel 5-Star Swivel Base (y=22..30) ---
    c.rect(6, 22, 9, 22, kuro[2])
    c.vline(7, 23, 26, cw[5])
    c.vline(8, 23, 26, steel[2])

    # Rear-angled spokes (depth-offset y=26)
    c.hline(4, 6, 26, steel[2])
    c.hline(9, 11, 26, steel[1])
    # Front radiating brushed-steel spokes (y=27..28)
    c.hline(4, 11, 27, steel[4])
    c.set(5, 27, cw[5])
    c.set(7, 27, cw[5])
    c.hline(4, 11, 28, steel[1])
    # Small tidy black casters
    for wx, wy in ((3, 28), (5, 29), (8, 29), (10, 29), (12, 28)):
        c.set(wx, wy, kuro[1])
    c.set(5, 30, kuro[0])
    c.set(8, 30, kuro[0])
    c.set(10, 30, kuro[0])

    return c.save("mo2k-c03-chair-study-wood")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-pc-tower-glass (1x2 = 16x32, Form Class A)
# Mid-tower matte-black PC case with glass front/side showing glowing
# cyan-and-magenta cooling fans (strict 3/4 orthographic Class A box!)
# ---------------------------------------------------------------------------
def draw_pc_tower_glass() -> Path:
    c = Canvas(1, 2)  # 16x32
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    teal = R["teal"]
    pink = R["pink"]
    blue = R["blue"]
    cw = R["coolwhite"]
    pave = R["pavement"]

    # Ground contact shadow + subtle RGB underglow bounce
    c.hline(2, 14, 30, pave[0])
    c.hline(4, 7, 30, teal[0])
    c.hline(8, 11, 30, pink[0])

    # Strictly vertical rectangular mid-tower chassis (x=2..13, y=4..29)
    # ZERO isometric side wall, ZERO trapezoid!
    c.rect(2, 4, 13, 28, kuro[0])

    # --- Class A Deep 6px Flat Rectangular Top Face (y=4..9) ---
    c.rect(3, 5, 12, 9, kuro[2])
    c.hline(3, 12, 5, kuro[3])
    c.vline(3, 5, 9, kuro[3])
    # Recessed top magnetic mesh dust filter (x=4..11, y=6..8) with subtle radiator glow
    c.rect(4, 6, 11, 8, kuro[1])
    c.set(5, 7, teal[2])
    c.set(6, 7, teal[3])
    c.set(9, 7, pink[2])
    c.set(10, 7, pink[3])
    # Top-front I/O ports & glowing power button at y=9
    c.set(4, 9, teal[5])   # power LED ring
    c.set(6, 9, steel[4])  # USB-A
    c.set(8, 9, steel[4])  # USB-A
    c.set(10, 9, kuro[0])  # USB-C

    # Crisp 1px Front Top Bezel Edge (y=10) + 1px Eave Shadow (y=11)
    c.hline(3, 12, 10, kuro[4])
    c.hline(2, 13, 11, kuro[0])

    # --- Front Tempered-Glass Showcase Panel (x=3..12, y=12..26) ---
    c.rect(3, 12, 12, 26, glass[0])

    # Fan 1 (Top: y=12..16) — Vibrant Glowing Cyan ARGB Ring Fan
    c.hline(6, 9, 12, teal[4])
    c.hline(6, 9, 16, teal[3])
    c.vline(5, 13, 15, teal[5])
    c.vline(10, 13, 15, teal[3])
    c.rect(6, 13, 9, 15, teal[1])
    c.set(7, 14, cw[5])    # bright fan hub
    c.set(8, 14, teal[5])
    c.set(6, 13, glass[5]) # spinning blade highlight

    # Fan 2 (Middle: y=17..21) — Vibrant Glowing Magenta/Pink ARGB Ring Fan
    c.hline(6, 9, 17, pink[4])
    c.hline(6, 9, 21, pink[3])
    c.vline(5, 18, 20, pink[5])
    c.vline(10, 18, 20, pink[3])
    c.rect(6, 18, 9, 20, pink[1])
    c.set(7, 19, cw[5])
    c.set(8, 19, pink[4])
    c.set(9, 18, pink[5])

    # Fan 3 (Bottom: y=22..26) — Glowing Dual Cyan-Blue ARGB Ring Fan
    c.hline(6, 9, 22, blue[4])
    c.hline(6, 9, 26, teal[3])
    c.vline(5, 23, 25, teal[4])
    c.vline(10, 23, 25, blue[3])
    c.rect(6, 23, 9, 25, blue[1])
    c.set(7, 24, cw[5])
    c.set(8, 24, blue[5])

    # Crisp Tempered-Glass Left Bevel & Diagonal Specular Sheen
    c.vline(3, 12, 25, glass[3])
    c.set(4, 13, glass[5])
    c.set(4, 14, glass[4])
    c.vline(12, 12, 26, kuro[1])

    # Bottom PSU Shroud Bezel (y=27..28) & Case Rubber Feet (y=29..30)
    c.rect(3, 27, 12, 28, kuro[1])
    c.hline(4, 7, 27, kuro[3])
    c.set(11, 27, pink[4])  # tiny illuminated case badge
    c.rect(3, 29, 4, 30, kuro[0])
    c.set(3, 29, kuro[2])
    c.rect(11, 29, 12, 30, kuro[0])
    c.set(11, 29, kuro[2])

    return c.save("mo2k-c03-pc-tower-glass")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-desk-pedestal-3d (1x2 = 16x32, Form Class A)
# Compact matte-white under-desk rolling 3-drawer file pedestal with lock
# and top tray (strict 3/4 orthographic Class A box!)
# ---------------------------------------------------------------------------
def draw_desk_pedestal_3d() -> Path:
    c = Canvas(1, 2)  # 16x32
    cw = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    kuro = R["kuro"]
    yellow = R["yellow"]
    red = R["red"]
    blue = R["blue"]
    pave = R["pavement"]

    # Ground contact shadow
    c.hline(3, 13, 30, pave[0])
    c.hline(5, 11, 29, pave[0])

    # Main Matte-White Cabinet Body (x=2..13, y=6..28)
    # Material-colored slate outline cw[0] (#5c6480) — zero pure black!
    c.rect(2, 6, 13, 28, cw[0])

    # --- Class A Deep 6px Flat Rectangular Top Face with Organizer Tray (y=6..11) ---
    c.rect(3, 7, 12, 11, white[5])
    c.hline(3, 12, 7, white[6])
    c.vline(3, 7, 11, white[6])
    # Molded recessed pencil/sticky-note tray inside top (x=4..11, y=8..10)
    c.rect(4, 8, 11, 10, cw[3])
    c.hline(4, 11, 8, cw[2])
    # Yellow sticky note pad + red/blue pen resting neatly in top tray
    c.rect(5, 9, 6, 10, yellow[4])
    c.set(5, 9, yellow[5])
    c.hline(8, 10, 9, red[3])
    c.set(10, 10, blue[3])

    # Crisp 1px Front Top Edge (y=12) + 1px Eave Shadow (y=13)
    c.hline(3, 12, 12, white[6])
    c.hline(3, 12, 13, cw[1])

    # --- Drawer 1: Top Utility Drawer with Cylinder Key Lock (y=14..17) ---
    c.rect(3, 14, 12, 17, white[5])
    c.vline(3, 14, 17, white[6])
    c.vline(12, 14, 17, cw[3])
    # Recessed finger-pull channel
    c.hline(5, 9, 15, cw[2])
    c.hline(5, 9, 16, white[6])
    # Brushed-silver key lock cylinder on upper right (x=11, y=15)
    c.set(11, 15, steel[2])
    c.set(10, 15, cw[4])

    # Drawer Seam 1 (y=18)
    c.hline(3, 12, 18, cw[1])

    # --- Drawer 2: Middle Stationery Drawer (y=19..22) ---
    c.rect(3, 19, 12, 22, white[5])
    c.vline(3, 19, 22, white[6])
    c.vline(12, 19, 22, cw[3])
    c.hline(5, 9, 20, cw[2])
    c.hline(5, 9, 21, white[6])

    # Drawer Seam 2 (y=23)
    c.hline(3, 12, 23, cw[1])

    # --- Drawer 3: Deep Hanging-File Bottom Drawer (y=24..28) ---
    c.rect(3, 24, 12, 27, white[5])
    c.vline(3, 24, 27, white[6])
    c.vline(12, 24, 27, cw[3])
    c.hline(5, 9, 25, cw[2])
    c.hline(5, 9, 26, white[6])
    # Subtle small label card holder on file drawer
    c.hline(6, 8, 27, cw[3])
    # Bottom cabinet edge shadow
    c.hline(3, 12, 28, cw[1])

    # --- Rolling Twin-Wheel Casters (y=29..30) ---
    c.rect(3, 29, 4, 30, kuro[1])
    c.set(3, 29, steel[3])
    c.rect(11, 29, 12, 30, kuro[1])
    c.set(11, 29, steel[3])

    return c.save("mo2k-c03-desk-pedestal-3d")


# ---------------------------------------------------------------------------
# 4x QA Preview Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c03-desk-gaming-rgb", "B", draw_desk_gaming_rgb),
    ("mo2k-c03-desk-mac-minimal", "B", draw_desk_mac_minimal),
    ("mo2k-c03-desk-lshape-pc", "B", draw_desk_lshape_pc),
    ("mo2k-c03-desk-laptop-study", "B", draw_desk_laptop_study),
    ("mo2k-c03-desk-drafting", "B", draw_desk_drafting),
    ("mo2k-c03-chair-gaming-blk", "C", draw_chair_gaming_blk),
    ("mo2k-c03-chair-ergo-mesh", "C", draw_chair_ergo_mesh),
    ("mo2k-c03-chair-study-wood", "C", draw_chair_study_wood),
    ("mo2k-c03-pc-tower-glass", "A", draw_pc_tower_glass),
    ("mo2k-c03-desk-pedestal-3d", "A", draw_desk_pedestal_3d),
]


def render_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 248
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "c03_b04 - Computer Desks, Gaming Desks & Chairs (10 items, 4x Nearest, fable-city.json)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, fcls, png_path) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        # Card background
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5],
            fill=(48, 50, 66, 255),
            outline=(78, 82, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)

        # Draw subtle 16px-tile checkerboard backdrop centered in card
        bx = cx0 + (cell_w - up.width) // 2
        by = cy0 + 22 + (192 - up.height) // 2
        tile_px = 16 * scale
        for ty in range(sp.height // 16):
            for tx in range(sp.width // 16):
                c_bg = (60, 63, 80, 255) if (tx + ty) % 2 == 0 else (54, 57, 73, 255)
                draw.rectangle(
                    [bx + tx * tile_px, by + ty * tile_px, bx + (tx + 1) * tile_px - 1, by + (ty + 1) * tile_px - 1],
                    fill=c_bg,
                )
        sheet.alpha_composite(up, (bx, by))
        draw.rectangle(
            [bx - 1, by - 1, bx + up.width, by + up.height],
            outline=(96, 102, 126, 255),
        )

        short_id = item_id.replace("mo2k-c03-", "")
        draw.text(
            (cx0 + 10, cy0 + 8),
            f"[{fcls}] {short_id} ({sp.width}x{sp.height})",
            fill=(220, 226, 236, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, fcls, fn in ITEMS:
        out = fn()
        generated.append((item_id, fcls, out))
        print(f"Generated {out.relative_to(REPO_ROOT)}")
    prev = render_preview_4x(generated)
    print(f"Rendered 4x preview -> {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
