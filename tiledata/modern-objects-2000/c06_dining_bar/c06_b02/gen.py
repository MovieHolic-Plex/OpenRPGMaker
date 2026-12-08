#!/usr/bin/env python3
"""1-Pass Blank-Slate Generator for Modern Objects 2,000 — Batch c06_b02
(초밥·라멘·오마카세 카운터 바 10종).

Locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, black=0).
Strict 3/4 orthographic projection following Form-Class A/C rules.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hex_list
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Integer-grid binary-alpha pixel canvas locked to fable-city ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0)] * w for _ in range(h)
        ]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ---------------------------------------------------------------------------
# 1. mo2k-c06-sushi-neta-case (3x2 = 48x32, Form-Class A)
# Hinoki-wood sushi counter topped with chilled glass neta display case
# ---------------------------------------------------------------------------
def draw_sushi_neta_case() -> Canvas:
    c = Canvas(48, 32)
    cedar = R["cedar"]
    cream = R["cream"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    glass = R["glass"]
    steel = R["steel"]
    white = R["white"]
    cool = R["coolwhite"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    pink = R["pink"]
    green = R["green"]
    moss = R["moss"]
    kuro = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow (bottom-right offset)
    c.rect(3, 30, 46, 31, ink[0])
    c.set(2, 30, ink[0])
    c.set(46, 29, ink[0])

    # Main Hinoki Counter Body (x=1..45, y=7..29)
    # Outer dark cedar contour
    c.rect(1, 7, 45, 29, cedar[0])

    # 3/4 Top Hinoki Plane (y=8..14 = 7px deep rectangular top)
    c.rect(2, 8, 44, 14, cream[5])
    # Top-left warm hinoki sheen & subtle wood grain runs
    c.hline(2, 43, 8, cream[6])
    for gx, gy in [(5, 10), (14, 12), (24, 13), (36, 10), (39, 13)]:
        c.hline(gx, gx + 4, gy, cream[4])
    for gx, gy in [(9, 13), (29, 14), (40, 11)]:
        c.hline(gx, gx + 3, gy, cedar[5])

    # 1px crisp front edge bevel + 1px slab thickness + 1px overhang eave shadow
    c.hline(2, 44, 15, cream[6])
    c.hline(2, 44, 16, cedar[4])
    c.hline(2, 44, 17, cedar[1])

    # Front vertical slatted Kumiko / Hinoki facade (y=18..28)
    c.rect(2, 18, 44, 27, cedar[4])
    # Top & bottom horizontal cedar rails
    c.hline(2, 44, 18, cedar[3])
    c.hline(2, 44, 27, cedar[2])
    # Vertical hinoki slats with subtle left-to-right warm shading
    for x in range(3, 44):
        if x in (15, 30):
            # Main pillar stiles
            c.vline(x, 18, 27, cedar[2])
        elif x % 3 == 0:
            c.vline(x, 19, 26, cedar[3])
        elif x % 3 == 1:
            c.vline(x, 19, 26, cedar[5])
            c.set(x, 19, cedar[6])
        else:
            c.vline(x, 19, 26, cedar[4])
    # Right side softer shade
    for y in range(19, 27):
        c.set(43, y, cedar[3])
        c.set(44, y, cedar[2])
    # Recessed dark kickplate plinth (y=28..29)
    c.rect(2, 28, 44, 29, darkwood[1])
    c.hline(2, 44, 29, darkwood[0])

    # Chilled Glass Neta Showcase mounted on counter top (x=3..34, y=2..12)
    # Cast shadow of case on hinoki top
    c.hline(4, 35, 13, cream[3])
    c.vline(35, 7, 13, cream[3])

    # Steel base frame of neta case
    c.rect(3, 2, 34, 12, steel[1])
    # 3/4 Top Glass Canopy (y=3..6 = 4px flat chilled glass roof)
    c.rect(4, 3, 33, 6, glass[5])
    c.hline(4, 33, 3, glass[6])
    # Crisp steel top mullions & diagonal glass specular glints
    c.hline(4, 33, 6, steel[4])
    for sx in (7, 8, 18, 19, 28):
        c.set(sx, 4, white[6])
        c.set(sx - 1, 5, glass[6])

    # Inside chilled bed & sushi neta cuts visible through front glass (y=7..11)
    c.rect(4, 7, 33, 11, glass[2])
    # Crushed ice & bamboo sasa leaf mat along bottom
    c.hline(5, 32, 11, cool[5])
    c.hline(5, 32, 10, moss[3])
    for lx in range(6, 32, 4):
        c.set(lx, 10, green[3])

    # 1) Crimson Maguro / Otoro block (x=5..10, y=8..10)
    c.rect(5, 8, 10, 10, red[2])
    c.rect(6, 8, 9, 9, red[3])
    c.set(7, 8, red[4])
    c.set(9, 9, pink[4])

    # 2) Marbled Orange Salmon block (x=12..17, y=8..10)
    c.rect(12, 8, 17, 10, orange[3])
    c.rect(13, 8, 16, 9, orange[4])
    c.set(13, 8, white[5])
    c.set(15, 9, white[5])
    c.set(16, 8, orange[5])

    # 3) Golden Tamagoyaki egg block with nori band (x=19..24, y=8..10)
    c.rect(19, 8, 24, 10, yellow[3])
    c.rect(20, 8, 23, 9, yellow[4])
    c.hline(20, 23, 8, yellow[5])
    c.vline(21, 8, 10, kuro[0])

    # 4) White/Pink Madai & Ebi shrimp (x=26..31, y=8..10)
    c.rect(26, 8, 28, 10, white[5])
    c.set(27, 8, pink[4])
    c.rect(29, 8, 32, 10, red[4])
    c.hline(30, 31, 8, orange[5])
    c.set(31, 9, white[6])

    # Vertical stainless divider mullion in middle of glass case + bottom steel trim
    c.vline(18, 3, 11, steel[3])
    c.hline(4, 33, 12, steel[3])
    c.set(4, 7, glass[6])
    c.set(5, 8, glass[5])

    # Right side of counter (x=36..43): Served sushi geta board + soy dish + tea cup
    # Black lacquer geta plate (x=36..42, y=9..12)
    c.rect(36, 9, 42, 12, kuro[0])
    c.rect(37, 9, 41, 11, kuro[2])
    # 2 tiny nigiri pieces on geta
    c.set(38, 10, white[6])
    c.set(38, 9, red[3])
    c.set(40, 10, white[6])
    c.set(40, 9, orange[4])
    c.set(37, 11, green[4])  # wasabi dot
    # Tiny ceramic yunomi green tea cup (x=42..43, y=13..14)
    c.rect(41, 13, 43, 14, R["midori"][3])
    c.set(42, 13, green[4])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c06-sushi-conveyor-s (3x2 = 48x32, Form-Class A)
# Modern kaiten-zushi conveyor belt counter carrying colorful plates & tea tap
# ---------------------------------------------------------------------------
def draw_sushi_conveyor_s() -> Canvas:
    c = Canvas(48, 32)
    steel = R["steel"]
    cedar = R["cedar"]
    cream = R["cream"]
    navy = R["navy"]
    blue = R["blue"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    pink = R["pink"]
    white = R["white"]
    kuro = R["kuro"]
    ink = R["ink"]
    darkwood = R["darkwood"]

    # Bottom-right contact shadow
    c.rect(2, 30, 46, 31, ink[0])

    # Outer counter body (x=1..46, y=3..29)
    c.rect(1, 3, 46, 29, kuro[0])

    # Upper Tier: Stainless Steel Kaiten Conveyor Track Housing (y=4..10 = 7px deep)
    c.rect(2, 4, 45, 10, steel[2])
    c.hline(2, 45, 4, steel[4])
    c.hline(2, 45, 10, steel[1])

    # Crescent-slat conveyor belt running horizontally (y=5..9)
    for x in range(2, 46):
        tone = steel[4] if (x % 4 != 0) else steel[2]
        c.vline(x, 5, 9, tone)
        if x % 4 == 1:
            c.set(x, 6, steel[5])
            c.set(x, 7, steel[5])

    # Plate 1 on belt (x=5..12, y=4..9): Crimson Red Plate + Tuna Nigiri pair
    c.ellipse_fill(8.5, 6.8, 3.8, 2.3, red[1])
    c.ellipse_fill(8.5, 6.5, 3.5, 2.0, red[3])
    c.ellipse_fill(8.5, 6.5, 2.3, 1.3, white[5])
    # Two maguro nigiri
    c.hline(7, 8, 6, red[4])
    c.hline(9, 10, 6, red[3])
    c.set(8, 7, white[6])
    c.set(10, 7, white[6])

    # Plate 2 on belt (x=20..27, y=4..9): Gold Rim Premium Plate + Ikura Gunkan
    c.ellipse_fill(23.5, 6.8, 3.8, 2.3, yellow[1])
    c.ellipse_fill(23.5, 6.5, 3.5, 2.0, yellow[4])
    c.ellipse_fill(23.5, 6.5, 2.3, 1.3, white[6])
    # Dark nori wrap + bright salmon roe dots
    c.rect(22, 6, 25, 7, kuro[0])
    c.set(22, 5, orange[4])
    c.set(23, 5, orange[5])
    c.set(24, 5, orange[4])
    c.set(25, 5, red[4])

    # Plate 3 on belt (x=34..41, y=4..9): Cobalt Blue Plate + Salmon & Tamago
    c.ellipse_fill(37.5, 6.8, 3.8, 2.3, blue[1])
    c.ellipse_fill(37.5, 6.5, 3.5, 2.0, blue[4])
    c.ellipse_fill(37.5, 6.5, 2.3, 1.3, white[5])
    c.hline(36, 37, 6, orange[4])
    c.hline(38, 39, 6, yellow[4])
    c.set(37, 5, white[6])

    # Step shadow between raised belt housing and lower customer dining counter
    c.hline(2, 45, 11, cedar[2])

    # Lower Customer Dining Counter Top (y=12..16 = 5px deep warm pale hinoki table)
    c.rect(2, 12, 45, 16, cream[5])
    c.hline(2, 45, 12, cream[6])
    for gx in (6, 18, 31):
        c.hline(gx, gx + 5, 14, cream[4])

    # Props on Customer Dining Ledge:
    # 1) Push-button Hot Green Tea Tap + Matcha Cup (x=7..13, y=10..15)
    c.rect(7, 10, 9, 13, steel[3])
    c.set(8, 10, steel[6])
    c.set(8, 12, green[4])  # push valve
    # Ceramic yunomi cup filled with green tea
    c.rect(11, 12, 13, 15, cream[3])
    c.rect(11, 12, 13, 13, white[5])
    c.set(12, 12, green[4])

    # 2) Black Lacquer Gari (Pickled Ginger) Box + Soy Sauce Bottle (x=21..29)
    c.rect(21, 12, 25, 15, kuro[0])
    c.rect(22, 12, 24, 14, kuro[2])
    c.hline(22, 23, 13, pink[4])  # pink ginger peek
    # Red-cap soy bottle
    c.rect(27, 12, 28, 15, kuro[1])
    c.hline(27, 28, 11, red[3])

    # 3) Tall Stack of Finished Kaiten Plates on right (x=39..43, y=10..15)
    c.hline(39, 43, 15, blue[2])
    c.hline(39, 43, 14, blue[4])
    c.hline(39, 43, 13, red[3])
    c.hline(39, 43, 12, yellow[4])
    c.hline(40, 42, 11, white[6])

    # Counter Front Lip (y=17) + Eave Shadow (y=18)
    c.hline(2, 45, 17, cream[6])
    c.hline(2, 45, 18, cedar[1])

    # Modern Japanese Indigo & Cedar Front Facade (y=19..28)
    c.rect(2, 19, 45, 27, navy[1])
    # Cedar timber frame trim around 3 indigo panels
    c.hline(2, 45, 19, cedar[4])
    c.hline(2, 45, 27, cedar[3])
    for px0, px1 in [(3, 15), (17, 30), (32, 44)]:
        c.rect(px0, 20, px1, 26, navy[2])
        c.hline(px0, px1, 20, navy[1])
        c.hline(px0 + 1, px1 - 1, 21, navy[3])
        # Subtle wave / crest motif dot in center of middle panel
        if px0 == 17:
            c.hline(22, 25, 23, white[5])
            c.hline(23, 24, 22, red[3])
    for sx in (2, 16, 31, 45):
        c.vline(sx, 19, 27, cedar[4])
    # Dark recessed kickplate (y=28..29)
    c.rect(2, 28, 45, 29, darkwood[0])
    c.hline(3, 44, 28, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c06-ramen-counter-2p (3x2 = 48x32, Form-Class A)
# Ichiran-style wooden ramen counter booth with dividers, steaming bowl & tap
# ---------------------------------------------------------------------------
def draw_ramen_counter_2p() -> Canvas:
    c = Canvas(48, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    straw = R["straw"]
    cream = R["cream"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    pink = R["pink"]
    white = R["white"]
    steel = R["steel"]
    glass = R["glass"]
    kuro = R["kuro"]
    ink = R["ink"]
    cha = R["cha"]
    foliage = R["foliage"]

    # Bottom-right contact shadow
    c.rect(3, 30, 46, 31, ink[0])
    c.set(2, 30, ink[0])

    # Main 2-person Ichiran Booth Frame (x=1..45, y=2..29)
    c.rect(1, 2, 45, 29, darkwood[0])

    # Back Booth Bamboo Roller Blinds (Sudare) & Red Curtain Header (y=3..9)
    for bx0, bx1 in [(3, 22), (25, 43)]:
        # Crimson top noren valance strip (y=3..4)
        c.rect(bx0, 3, bx1, 4, red[2])
        c.hline(bx0 + 1, bx1 - 1, 3, red[3])
        # Small gold/white Ichiran-style crest mark in center of red valance
        mid = (bx0 + bx1) // 2
        c.set(mid, 3, cream[6])
        c.set(mid, 4, yellow[4])
        # Woven bamboo sudare blind slats (y=5..8)
        for sy in range(5, 9):
            tone = straw[4] if sy % 2 == 1 else straw[2]
            c.hline(bx0, bx1, sy, tone)
            # Vertical binding threads on bamboo blind
            c.set(bx0 + 4, sy, wood[2])
            c.set(bx1 - 4, sy, wood[2])
        # Small open serving pass slot at bottom of blind (y=8..9)
        c.rect(bx0, 9, bx1, 9, darkwood[1])
        c.hline(bx0 + 5, bx1 - 5, 8, darkwood[0])

    # Strict 3/4 Orthographic Wooden Privacy Divider Partitions (NO side trapezoid!)
    # Left wall (x=1..2), Center divider (x=23..24), Right wall (x=44..45)
    for dx in (1, 23, 44):
        # 3/4 Top edge of partition board (y=2..10 = 9px top thickness edge)
        c.vline(dx, 2, 10, wood[5])
        c.vline(dx + 1, 2, 10, wood[4])
        c.set(dx, 2, cedar[6])
        # Front vertical nose of partition projecting to front edge of counter (y=11..18)
        c.vline(dx, 11, 18, wood[3])
        c.vline(dx + 1, 11, 18, wood[2])
        c.set(dx, 11, cedar[5])

    # Deep 3/4 Wooden Counter Tabletop (y=10..17 = 8px deep!)
    for bx0, bx1 in [(3, 22), (25, 43)]:
        c.rect(bx0, 10, bx1, 17, cedar[4])
        c.hline(bx0, bx1, 10, cedar[3])  # back corner shadow
        c.rect(bx0, 11, bx1, 16, cedar[5])
        # Partition cast shadow on left of each bay
        c.vline(bx0, 10, 17, cedar[3])

    # Counter Front Bevel Lip (y=18) + Overhang Eave Shadow (y=19)
    c.hline(2, 44, 18, cedar[6])
    c.hline(2, 44, 19, darkwood[0])

    # Under-Counter Knee Recess & Bag-Hook Apron (y=20..29)
    c.rect(2, 20, 44, 29, darkwood[1])
    c.hline(2, 44, 20, wood[2])
    c.hline(2, 44, 21, wood[3])
    # Center support leg & side panels
    c.rect(2, 20, 4, 29, wood[2])
    c.rect(22, 20, 24, 29, wood[2])
    c.rect(42, 20, 44, 29, wood[2])
    # Deep recessed footwell bays
    c.rect(5, 22, 21, 28, darkwood[0])
    c.rect(25, 22, 41, 28, darkwood[0])
    c.hline(5, 21, 28, darkwood[2])
    c.hline(25, 41, 28, darkwood[2])
    # Small chrome bag hooks under counter front rail
    c.set(7, 21, steel[5])
    c.set(27, 21, steel[5])

    # --- Booth 1 Props (x=3..22): Steaming Tonkotsu Ramen Bowl + Tap + Chopsticks ---
    # Individual Chilled Water Tap (x=4..5, y=8..12) + Water Cup (x=4..5, y=13..15)
    c.vline(4, 8, 11, steel[4])
    c.set(5, 9, steel[6])
    c.rect(4, 13, 5, 15, glass[5])
    c.set(4, 13, white[6])

    # Wooden Chopstick Holder Box on right of bay 1 (x=19..21, y=10..13)
    c.rect(19, 10, 21, 13, wood[2])
    c.hline(19, 20, 11, straw[5])  # wooden hashi tips

    # Iconic Crimson-and-Black Donburi Ramen Bowl (x=8..17, y=11..16)
    c.ellipse_fill(12.5, 14.0, 4.8, 2.7, kuro[0])
    c.ellipse_fill(12.5, 13.5, 4.5, 2.4, red[2])
    c.hline(9, 16, 12, red[3])
    # Rich milky-golden Tonkotsu broth interior
    c.ellipse_fill(12.5, 13.4, 3.7, 1.7, cream[4])
    c.hline(10, 15, 13, cream[5])
    # Toppings: Chashu pork slice, Ajitama egg half, Green scallions, Nori square, Red chili dot
    c.rect(14, 10, 16, 12, foliage[0])  # dark crispy nori sheet sticking up!
    c.hline(10, 11, 13, cha[5])  # chashu
    c.set(14, 13, white[6])  # egg white
    c.set(14, 14, orange[4])  # jammy yolk
    c.set(12, 13, red[3])  # secret red chili tare dot in center!
    c.set(11, 14, green[4])  # negi
    c.set(13, 12, green[5])  # negi
    # Connected curling steam wisps rising cleanly across dark pass opening (y=6..10)
    c.set(11, 10, R["coolwhite"][4])
    c.set(11, 9, white[6])
    c.set(10, 8, white[5])
    c.set(13, 9, R["coolwhite"][4])
    c.set(13, 8, white[6])

    # --- Booth 2 Props (x=25..43): Tray + Ramen Bowl + Order Sheet + Tap ---
    # Water Tap
    c.vline(26, 8, 11, steel[4])
    c.set(27, 9, steel[6])
    # Paper custom-flavor order sheet & red pen (x=26..28, y=13..16)
    c.rect(26, 13, 28, 16, white[6])
    c.set(27, 14, red[3])
    c.set(27, 15, kuro[2])

    # Black serving tray + second Ramen Bowl (x=30..40, y=11..16)
    c.rect(30, 12, 40, 16, kuro[1])
    c.ellipse_fill(35.0, 13.8, 4.2, 2.3, red[2])
    c.ellipse_fill(35.0, 13.4, 3.3, 1.5, cream[5])
    c.set(33, 13, cha[4])
    c.set(36, 13, orange[4])
    c.set(35, 14, green[4])
    c.rect(37, 10, 38, 12, foliage[0])  # nori
    # Connected steam wisp across dark pass slot
    c.set(34, 10, R["coolwhite"][4])
    c.set(34, 9, white[6])
    c.set(35, 8, white[5])
    # Side gyoza dish neatly inside bay 2 (x=41..42, y=13..15)
    c.rect(41, 13, 42, 15, white[5])
    c.set(41, 14, orange[4])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c06-omakase-hinoki (4x2 = 64x32, Form-Class A)
# Refined pale-hinoki omakase sushi counter with black geta, sake & knife
# ---------------------------------------------------------------------------
def draw_omakase_hinoki() -> Canvas:
    c = Canvas(64, 32)
    cream = R["cream"]
    kinari = R["kinari"]
    cedar = R["cedar"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    straw = R["straw"]
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    pink = R["pink"]
    green = R["green"]
    midori = R["midori"]
    teal = R["teal"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(3, 30, 62, 31, ink[0])
    c.set(2, 30, ink[0])
    c.set(62, 29, ink[0])

    # Grand Single-Slab Pale Hinoki Omakase Counter (x=1..61, y=5..29)
    c.rect(1, 5, 61, 29, cedar[1])

    # Thick 10px 3/4 Top Plane of silky pale Hinoki cypress (y=6..15)
    c.rect(2, 6, 60, 15, cream[5])
    c.hline(2, 60, 6, cream[6])
    c.hline(2, 48, 7, cream[6])
    # Subtle natural hinoki grain lines
    for gx, gy, gl in [
        (5, 9, 8),
        (17, 11, 9),
        (31, 8, 7),
        (42, 10, 10),
        (50, 14, 7),
        (12, 14, 6),
    ]:
        c.hline(gx, gx + gl, gy, kinari[4])
    for gx, gy in [(22, 13), (38, 12), (54, 9)]:
        c.hline(gx, gx + 4, gy, cream[4])

    # Sculpted Thick Hinoki Slab Front Edge (3px thick monumental slab y=16..18)
    c.hline(2, 60, 16, cream[6])
    c.hline(2, 60, 17, cream[4])
    c.hline(2, 60, 18, cedar[5])

    # Recessed Under-Slab Shadow + Warm Indirect Architectural Cove Glow (y=19..20)
    c.hline(2, 60, 19, darkwood[1])
    c.hline(3, 59, 20, yellow[4])

    # Architectural Vertical Kumiko Cedar Ribbed Front Wall (y=21..27)
    c.rect(2, 21, 60, 27, cedar[3])
    for x in range(3, 60):
        if x % 2 == 1:
            c.vline(x, 21, 27, cedar[5])
            c.set(x, 21, cream[4])  # grazing cove light on each vertical slat!
        else:
            c.vline(x, 21, 27, cedar[2])
    # Dark granite base plinth (y=28..29)
    c.rect(2, 28, 60, 29, kuro[1])
    c.hline(2, 60, 29, kuro[0])

    # --- Omakase Top Artifacts ---
    # 1) Copper-Banded Hinoki Shari Hangiri (Sushi Rice Tub) on left chef side (x=4..13, y=3..9)
    c.ellipse_fill(8.5, 6.8, 4.6, 2.5, cedar[2])
    # Barrel sides + twin copper hoops
    c.rect(4, 5, 13, 8, cedar[4])
    c.hline(5, 12, 6, orange[4])
    c.hline(5, 12, 8, orange[3])
    # 3/4 Ellipse wooden lid on top of hangiri (y=3..6 = 4px ellipse cap)
    c.ellipse_fill(8.5, 4.6, 4.4, 1.8, cedar[5])
    c.ellipse_fill(8.5, 4.5, 3.6, 1.3, cream[5])
    c.hline(6, 11, 4, cedar[4])  # lid handle bar

    # 2) Chef's Raised Hinoki Cutting Board (Manaita) & Gleaming Yanagiba Knife (x=20..39, y=5..9)
    c.rect(20, 6, 39, 9, cedar[5])
    c.rect(21, 6, 38, 8, cream[4])
    c.hline(20, 39, 5, cream[6])
    c.hline(20, 39, 9, cedar[2])  # crisp raised board shadow & geta feet
    c.set(21, 10, cedar[2])
    c.set(38, 10, cedar[2])
    # Long slender Yanagiba sashimi knife resting on board (x=25..37, y=7..8)
    c.hline(25, 28, 7, cedar[6])  # magnolia handle
    c.set(28, 7, kuro[0])  # buffalo horn bolster
    c.hline(29, 36, 7, steel[3])  # blade spine contrast
    c.hline(29, 37, 8, steel[6])  # razor mirror bevel
    c.set(35, 7, white[6])
    # Fresh crimson tuna saku block being sliced on board (x=21..24, y=6..7)
    c.rect(21, 6, 24, 7, red[2])
    c.hline(21, 23, 6, red[4])

    # 3) Three Glazed Kuro-Oribe Black Ceramic Geta Plates for 3 Omakase Guests (y=11..14)
    # Guest 1 Geta (x=7..16, y=11..14): Otoro & Kohada silver-skin nigiri
    c.rect(7, 11, 16, 14, kuro[0])
    c.rect(8, 11, 15, 13, kuro[2])
    c.set(9, 12, white[6])
    c.hline(9, 10, 11, pink[4])  # fatty otoro
    c.set(12, 12, white[6])
    c.hline(12, 13, 11, steel[5])  # silver kohada
    c.set(14, 13, pink[4])  # gari ginger

    # Guest 2 Geta (x=25..34, y=11..14): Akami Maguro & Golden Uni Gunkan
    c.rect(25, 11, 34, 14, kuro[0])
    c.rect(26, 11, 33, 13, kuro[2])
    c.set(27, 12, white[6])
    c.hline(27, 28, 11, red[3])  # ruby akami
    c.rect(30, 11, 31, 12, kuro[0])  # nori gunkan
    c.hline(30, 31, 10, orange[4])  # uni sea urchin crown!
    c.set(32, 13, green[4])  # fresh grated wasabi

    # Guest 3 Geta (x=42..51, y=11..14): Salmon & Tamago nigiri + wooden chopstick rest
    c.rect(42, 11, 51, 14, kuro[0])
    c.rect(43, 11, 50, 13, kuro[2])
    c.set(44, 12, white[6])
    c.hline(44, 45, 11, orange[4])
    c.set(47, 12, white[6])
    c.hline(47, 48, 11, yellow[4])
    # Chopsticks on ceramic hash置き next to plates
    c.hline(18, 22, 13, cream[3])
    c.hline(36, 40, 13, cream[3])

    # 4) Celadon Porcelain Sake Tokkuri Carafe & Two Ochoko Cups on right (x=53..59, y=5..13)
    # Tokkuri bottle (x=54..57, y=5..11)
    c.rect(54, 7, 57, 11, teal[2])
    c.rect(55, 8, 56, 10, teal[4])
    c.rect(55, 5, 56, 6, teal[3])
    c.hline(54, 57, 5, midori[6])  # flared lip
    c.set(55, 8, white[6])  # porcelain glaze glint
    # Two small sake ochoko cups (x=53..54 & x=57..58, y=12..13)
    c.rect(53, 12, 54, 13, midori[5])
    c.rect(57, 12, 58, 13, midori[5])
    c.set(53, 12, white[6])
    c.set(57, 12, white[6])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c06-izakaya-counter (3x2 = 48x32, Form-Class A)
# Warm dark-wood Japanese izakaya bar counter with shochu bottles & beer mug
# ---------------------------------------------------------------------------
def draw_izakaya_counter() -> Canvas:
    c = Canvas(48, 32)
    darkwood = R["darkwood"]
    wood = R["wood"]
    floorwood = R["floorwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    green = R["green"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    red = R["red"]
    glass = R["glass"]
    white = R["white"]
    cool = R["coolwhite"]
    kuro = R["kuro"]
    cha = R["cha"]
    tile = R["tile"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(3, 30, 46, 31, ink[0])
    c.set(2, 30, ink[0])

    # Main Dark-Wood Izakaya Bar Body (x=1..45, y=8..29)
    c.rect(1, 8, 45, 29, darkwood[0])

    # Deep 8px 3/4 Polished Keyaki/Walnut Bar Counter Top (y=9..16)
    c.rect(2, 9, 44, 16, wood[3])
    c.hline(2, 44, 9, floorwood[4])
    # Warm amber lacquer reflections across dark wood top
    c.rect(3, 10, 43, 15, floorwood[2])
    for gx, gy in [(5, 11), (16, 13), (28, 11), (37, 14)]:
        c.hline(gx, gx + 5, gy, floorwood[3])
    c.hline(6, 14, 10, floorwood[4])

    # Raised Rear Bottle Ledge along back of counter (x=2..30, y=6..9)
    c.rect(2, 6, 30, 9, darkwood[2])
    c.hline(2, 30, 6, wood[4])

    # Row of Iconic Glowing Shochu & Sake Isshobin Bottles (y=1..8)
    # Bottle 1: Emerald Green Sake Bottle (x=4..6, y=1..8)
    c.vline(5, 1, 3, green[3])
    c.rect(4, 3, 6, 8, green[1])
    c.vline(4, 4, 7, green[3])
    c.rect(4, 5, 6, 6, cream[5])  # calligraphy label
    c.set(5, 5, kuro[1])

    # Bottle 2: Warm Amber Shochu Bottle (x=8..10, y=2..8)
    c.vline(9, 2, 3, orange[4])
    c.rect(8, 4, 10, 8, orange[1])
    c.vline(8, 4, 7, orange[3])
    c.rect(8, 5, 10, 7, white[5])
    c.set(9, 6, red[3])

    # Bottle 3: Deep Cobalt Blue Ginjo Bottle (x=12..14, y=1..8)
    c.vline(13, 1, 3, yellow[4])  # gold foil neck
    c.rect(12, 3, 14, 8, blue[1])
    c.vline(12, 4, 7, blue[3])
    c.rect(12, 5, 14, 6, yellow[4])

    # Bottle 4: Clear Glass Shochu Bottle (x=16..18, y=2..8)
    c.vline(17, 2, 3, glass[5])
    c.rect(16, 4, 18, 8, glass[3])
    c.vline(16, 4, 7, glass[6])
    c.rect(16, 5, 18, 6, cream[6])

    # Bottle 5: Squat Brown Ceramic Shochu Jug (Kame/Tokkuri, x=20..23, y=3..8)
    c.hline(21, 22, 3, cream[5])
    c.rect(20, 4, 23, 8, cha[2])
    c.rect(20, 5, 22, 7, cha[4])
    c.hline(20, 23, 4, cream[4])

    # Stack of blue-and-white izakaya kobachi ceramic bowls on ledge (x=25..29, y=4..8)
    c.rect(25, 5, 29, 8, tile[2])
    c.hline(25, 29, 5, white[5])
    c.hline(25, 29, 7, white[5])
    c.hline(26, 28, 4, tile[5])

    # --- Bar Top Food & Frosted Draft Beer Mug ---
    # Vertical wooden hand-written menu stand on left front (x=4..7, y=10..15)
    c.rect(4, 10, 7, 15, wood[2])
    c.rect(5, 10, 6, 14, cream[6])
    c.set(5, 11, kuro[1])
    c.set(6, 13, red[3])

    # Appetizer 1: White plate of glazed Yakitori skewers (x=12..19, y=11..15)
    c.rect(12, 12, 19, 15, kuro[1])
    c.rect(13, 12, 18, 14, white[5])
    c.hline(14, 17, 12, cha[4])
    c.hline(14, 17, 13, orange[3])
    c.set(18, 12, cream[5])  # skewer stick tip
    c.set(18, 13, cream[5])

    # Appetizer 2: Small dark bowl of bright green Edamame pods (x=23..28, y=11..15)
    c.ellipse_fill(25.5, 13.2, 2.8, 1.8, kuro[0])
    c.ellipse_fill(25.5, 12.8, 2.2, 1.3, green[3])
    c.set(25, 12, green[4])
    c.set(26, 13, green[5])

    # Frosted Golden Draft Beer Mug (Nama-Biru!) on right (x=34..40, y=7..15)
    # Coaster under mug
    c.hline(34, 39, 15, red[2])
    # Mug body
    c.rect(34, 9, 38, 14, orange[3])
    c.rect(35, 10, 37, 13, yellow[4])
    c.vline(35, 10, 13, yellow[5])  # sparkling golden core
    c.vline(34, 9, 14, cool[4])  # frosted glass left edge
    c.vline(38, 9, 14, cool[3])
    # Glass mug handle on right (x=39..40, y=10..13)
    c.hline(39, 40, 10, cool[5])
    c.vline(40, 10, 13, cool[4])
    c.hline(39, 40, 13, cool[3])
    # Fluffy snowy beer foam crown (y=7..9)
    c.rect(34, 8, 38, 9, white[6])
    c.hline(35, 37, 7, white[6])
    c.set(38, 8, white[4])

    # Counter Front Bevel (y=17) + Overhang Eave Shadow (y=18)
    c.hline(2, 44, 17, floorwood[5])
    c.hline(2, 44, 18, darkwood[0])

    # Warm Dark-Wood Paneled Front Face + Brass Footrail (y=19..29)
    c.rect(2, 19, 44, 28, darkwood[3])
    # Warm under-counter amber lantern glow strip at y=19
    c.hline(3, 43, 19, floorwood[2])
    for px0, px1 in [(4, 15), (18, 28), (31, 42)]:
        c.rect(px0, 20, px1, 26, darkwood[2])
        c.box(px0, 20, px1, 26, darkwood[1])
        c.hline(px0 + 1, px1 - 1, 21, darkwood[4])
    # Gleaming Brass Footrail spanning front of bar (y=27)
    c.hline(3, 43, 27, yellow[3])
    c.hline(4, 42, 27, yellow[4])
    for bx in (6, 23, 40):
        c.set(bx, 28, yellow[2])  # brass bracket mounts
    c.hline(2, 44, 29, darkwood[0])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c06-oden-pot-counter (2x2 = 32x32, Form-Class A)
# Warm wooden counter built around a steaming 6-compartment brass oden pot
# ---------------------------------------------------------------------------
def draw_oden_pot_counter() -> Canvas:
    c = Canvas(32, 32)
    cedar = R["cedar"]
    cream = R["cream"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    straw = R["straw"]
    yellow = R["yellow"]
    orange = R["orange"]
    cha = R["cha"]
    stone = R["stone"]
    white = R["white"]
    steel = R["steel"]
    kuro = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(3, 30, 30, 31, ink[0])
    c.set(2, 30, ink[0])

    # Square Cedar Oden Counter Body (x=1..29, y=6..29)
    c.rect(1, 6, 29, 29, wood[0])

    # Deep 11px 3/4 Cedar Top Plane framing the sunken brass vat (y=7..17)
    c.rect(2, 7, 28, 17, cedar[5])
    c.hline(2, 28, 7, cream[5])
    c.vline(2, 7, 17, cream[5])
    c.vline(28, 7, 17, cedar[4])

    # Sunken Hammered-Brass 6-Compartment Oden Pot (x=4..25, y=8..16)
    c.box(4, 8, 25, 16, yellow[1])
    c.box(5, 8, 24, 16, yellow[4])
    c.hline(5, 24, 8, yellow[5])  # bright top brass rim

    # Warm amber dashi broth fill
    c.rect(5, 9, 24, 15, cha[2])

    # Brass Grid Dividers -> 6 compartments (2 rows x 3 cols)
    # Cols: [5..10], [12..17], [19..24]; Rows: [9..11], [13..15]
    c.hline(5, 24, 12, yellow[4])
    c.vline(11, 9, 15, yellow[4])
    c.vline(18, 9, 15, yellow[4])

    # Cell 1 (Top-Left x=5..10, y=9..11): Simmered Golden Daikon Radish rounds
    c.rect(6, 9, 7, 10, cream[5])
    c.rect(8, 10, 9, 11, cream[4])
    c.set(6, 9, cream[6])

    # Cell 2 (Top-Mid x=12..17, y=9..11): Grey Triangular Konnyaku
    c.hline(13, 16, 11, stone[3])
    c.hline(14, 16, 10, stone[4])
    c.set(15, 9, stone[5])

    # Cell 3 (Top-Right x=19..24, y=9..11): Wavy Fishcake (Odeng) Skewers
    c.hline(20, 22, 10, cream[5])
    c.hline(20, 22, 11, orange[4])
    c.set(23, 9, straw[5])  # bamboo skewer tip poking out right
    c.set(23, 10, straw[5])

    # Cell 4 (Bot-Left x=5..10, y=13..15): Simmered Boiled Eggs (Tamago)
    c.rect(6, 13, 7, 14, white[5])
    c.set(6, 13, white[6])
    c.rect(8, 14, 9, 15, cream[5])

    # Cell 5 (Bot-Mid x=12..17, y=13..15): Brown-crust Chikuwa Tube Rolls
    c.hline(13, 16, 13, orange[4])
    c.hline(13, 16, 14, cha[4])
    c.set(16, 14, cha[1])  # hollow chikuwa end

    # Cell 6 (Bot-Right x=19..24, y=13..15): Mochi Kinchaku Tofu Pouch + Skewer
    c.rect(20, 13, 22, 15, yellow[4])
    c.set(21, 13, R["green"][3])  # tied gourd string
    c.set(23, 14, straw[5])

    # Side Condiments on Right Counter Ledge (x=26..28): Yellow Karashi pot & Ladle
    c.rect(26, 10, 27, 11, yellow[5])
    c.hline(25, 28, 14, steel[5])  # stainless soup ladle handle resting on rim

    # Rising fragrant connected pixel steam wisps above oden vat (y=2..6)
    for sx, sy0 in [(9, 5), (15, 4), (21, 5)]:
        c.set(sx, sy0, R["coolwhite"][4])
        c.set(sx - 1, sy0 - 1, white[6])
        c.set(sx, sy0 - 2, white[5])

    # Counter Front Edge Bevel (y=18) + Overhang Eave Shadow (y=19)
    c.hline(2, 28, 18, cream[6])
    c.hline(2, 28, 19, wood[1])

    # Front Cedar Lattice Sliding-Cabinet Facade (y=20..28)
    c.rect(2, 20, 28, 27, cedar[3])
    # Two sliding wooden shoji/lattice cabinet doors (x=4..14 and x=16..26)
    for dx0, dx1 in [(4, 14), (16, 26)]:
        c.box(dx0, 21, dx1, 26, wood[2])
        c.rect(dx0 + 1, 22, dx1 - 1, 25, cedar[4])
        # Fine vertical lattice ribs
        for lx in range(dx0 + 2, dx1 - 1, 2):
            c.vline(lx, 22, 25, cedar[2])
    c.vline(15, 20, 27, wood[1])
    # Dark wood plinth (y=28..29)
    c.rect(2, 28, 28, 29, darkwood[1])
    c.hline(2, 28, 29, darkwood[0])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c06-noren-curtain-jp (3x2 = 48x32, Form-Class C)
# Indigo-dyed split Japanese restaurant fabric noren curtain on bamboo pole
# ---------------------------------------------------------------------------
def draw_noren_curtain_jp() -> Canvas:
    c = Canvas(48, 32)
    navy = R["navy"]
    blue = R["blue"]
    white = R["white"]
    straw = R["straw"]
    moss = R["moss"]
    wood = R["wood"]
    cedar = R["cedar"]
    stone = R["stone"]
    ink = R["ink"]

    # Form-Class C: Open Timber Entry Frame + Bamboo Pole + 4-Panel Split Noren
    # Ground contact shadows under left/right doorway posts + subtle curtain floor shadow
    c.rect(2, 29, 8, 31, ink[0])
    c.rect(42, 29, 47, 31, ink[0])
    c.hline(9, 41, 30, ink[1])

    # Left & Right Japanese Cedar Entry Pillars (x=2..5 and x=42..45, y=3..29)
    for px0 in (2, 42):
        px1 = px0 + 3
        c.rect(px0, 3, px1, 29, wood[0])
        # 3/4 Top Post Cap (y=3..6 = 4px top bracket cap)
        c.rect(px0 + 1, 3, px1 - 1, 5, cedar[6])
        c.hline(px0, px1, 6, cedar[5])
        # Vertical cedar pillar shaft (y=7..26)
        c.vline(px0 + 1, 7, 26, cedar[4])
        c.vline(px0 + 2, 7, 26, wood[3])
        # Carved dark granite column base block (Tsuka-ishi, y=27..29)
        c.rect(px0, 27, px1, 29, stone[1])
        c.hline(px0, px1 - 1, 27, stone[3])

    # Overhead Timber Lintel Tie-Beam behind bamboo pole (x=6..41, y=3..5)
    c.hline(6, 41, 3, cedar[4])
    c.hline(6, 41, 4, wood[2])

    # Horizontal Seasoned Bamboo Pole (x=1..46, y=5..7 = 3px cylinder)
    c.hline(1, 46, 5, straw[5])
    c.hline(1, 46, 6, straw[3])
    c.hline(1, 46, 7, straw[1])
    # Bamboo node joints
    for nx in (10, 20, 28, 38):
        c.vline(nx, 5, 7, moss[2])
        c.set(nx + 1, 5, straw[5])
    # End caps of bamboo pole sticking 1px past posts
    c.vline(1, 5, 7, wood[1])
    c.vline(46, 5, 7, wood[1])

    # 4 Split Indigo-Dyed (Ai-zome) Fabric Noren Panels (y=7..23)
    # Panels: [7..14], [16..23], [25..32], [34..40] with crisp 1-2px open slits!
    panels = [(7, 14), (16, 23), (25, 32), (34, 40)]
    for idx, (x0, x1) in enumerate(panels):
        # Fabric rod-pocket loops wrapping over bamboo pole at y=5..7
        for lx in (x0 + 1, x0 + 2, x1 - 2, x1 - 1):
            c.set(lx, 5, navy[3])
            c.set(lx, 6, navy[2])
            c.set(lx, 7, navy[1])

        # Main draped indigo cloth panel (y=8..23)
        c.rect(x0, 8, x1, 23, navy[2])
        # Material-colored indigo contour (NO pure black)
        c.vline(x0, 8, 23, navy[0])
        c.vline(x1, 8, 23, navy[0])
        c.hline(x0, x1, 23, navy[0])

        # Top-left sunlit indigo cloth sheen & subtle vertical fabric fold
        c.vline(x0 + 1, 8, 21, navy[3])
        c.vline(x0 + 2, 8, 19, blue[2])
        c.vline(x1 - 1, 9, 22, navy[1])
        # Bottom stitched white sashiko hem accent line at y=22
        for hx in range(x0 + 1, x1, 2):
            c.set(hx, 22, navy[4])

        # Crisp White Dyed Shop Crest (Kamon) & Traditional Shop Marks!
        if idx == 1:
            # Left half of big central circular Japanese crest (x=19..23, y=11..18)
            c.vline(20, 13, 16, white[6])
            c.hline(21, 23, 11, white[6])
            c.hline(21, 23, 18, white[5])
            c.hline(21, 23, 14, white[6])
            c.set(22, 13, white[6])
            c.set(22, 16, white[5])
        elif idx == 2:
            # Right half of big central circular Japanese crest (x=25..29, y=11..18)
            c.vline(28, 13, 16, white[5])
            c.hline(25, 27, 11, white[6])
            c.hline(25, 27, 18, white[5])
            c.hline(25, 27, 14, white[6])
            c.set(26, 13, white[6])
            c.set(26, 16, white[5])
        elif idx == 0:
            # Vertical white calligraphy characters on far-left flap
            c.hline(10, 11, 11, white[6])
            c.set(10, 12, white[5])
            c.hline(10, 11, 15, white[6])
            c.set(11, 16, white[5])
        elif idx == 3:
            # Vertical white seal mark on far-right flap
            c.rect(36, 11, 37, 13, R["red"][3])
            c.set(36, 11, R["red"][4])
            c.set(37, 16, white[5])
            c.set(37, 18, white[6])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c06-chochin-lanterns (3x1 = 48x16, Form-Class C)
# Three glowing warm vermilion-red paper izakaya chochin lanterns under eave
# ---------------------------------------------------------------------------
def draw_chochin_lanterns() -> Canvas:
    c = Canvas(48, 16)
    wood = R["wood"]
    cedar = R["cedar"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    kuro = R["kuro"]
    cream = R["cream"]

    # Overhead Timber Eave Hanging Bar (x=1..46, y=0..2)
    c.hline(1, 46, 0, cedar[5])
    c.hline(1, 46, 1, wood[3])
    c.hline(1, 46, 2, wood[1])
    # Rope cord swags between the 3 lanterns
    for rx in range(4, 44):
        if rx not in range(5, 14) and rx not in range(20, 29) and rx not in range(35, 44):
            c.set(rx, 3, kuro[1])

    # Draw 3 Plump Glowing Vermilion Chochin Lanterns at centers cx = 9, 24, 39
    for idx, cx in enumerate((9, 24, 39)):
        # Iron hook & 3/4 Top Black Lacquer Ring Cap (y=2..4)
        c.set(cx, 2, kuro[2])
        c.hline(cx - 2, cx + 2, 3, kuro[0])
        c.hline(cx - 3, cx + 3, 4, kuro[1])
        c.hline(cx - 1, cx + 1, 3, kuro[3])  # 3/4 top rim highlight

        # Plump Ribbed Paper Lantern Body (y=5..12, width 11px at belly y=7..10)
        for dy, half_w in [
            (5, 4),
            (6, 5),
            (7, 5),
            (8, 5),
            (9, 5),
            (10, 5),
            (11, 5),
            (12, 4),
        ]:
            for dx in range(-half_w, half_w + 1):
                x = cx + dx
                # Material-colored crimson contour on outer edges
                if abs(dx) == half_w:
                    col = red[0] if dx > 0 else red[1]
                elif abs(dx) == half_w - 1:
                    col = red[2] if dx > 0 else red[3]
                elif abs(dx) == 2:
                    col = red[4] if dy % 2 == 1 else red[3]
                else:
                    # Warm glowing candle/bulb core inside vermilion paper!
                    if dy in (7, 8, 9) and dx in (-1, 0):
                        col = yellow[4]
                    elif dy in (6, 10) and dx in (-1, 0, 1):
                        col = orange[4]
                    else:
                        col = orange[3]
                # Subtle horizontal bamboo rib shadow line at y=7 and y=10
                if dy in (7, 10) and abs(dx) in (2, 3):
                    col = red[2]
                c.set(x, dy, col)

        # Bold Crisp Black Brushstroke Kanji Emblem on center of each lantern
        if idx == 0:
            # '酒' (Sake) stylized pixel glyph
            c.vline(cx - 1, 7, 10, kuro[0])
            c.hline(cx, cx + 1, 7, kuro[0])
            c.hline(cx, cx + 1, 9, kuro[0])
            c.set(cx + 1, 10, kuro[0])
        elif idx == 1:
            # '呑' / '祭' bold izakaya glyph
            c.hline(cx - 1, cx + 1, 7, kuro[0])
            c.set(cx, 8, kuro[0])
            c.hline(cx - 1, cx + 1, 9, kuro[0])
            c.set(cx - 1, 10, kuro[0])
            c.set(cx + 1, 10, kuro[0])
        else:
            # '肴' (Sakana) glyph
            c.set(cx - 1, 7, kuro[0])
            c.set(cx + 1, 7, kuro[0])
            c.hline(cx - 1, cx + 1, 8, kuro[0])
            c.vline(cx, 9, 10, kuro[0])

        # Bottom Black Lacquer Collar (y=13..14) + Centered Gold Tassel Cord (y=14..15)
        c.hline(cx - 3, cx + 3, 13, kuro[0])
        c.hline(cx - 2, cx + 2, 14, kuro[1])
        c.set(cx, 14, yellow[3])
        c.set(cx, 15, yellow[5])
        c.set(cx - 1, 8, yellow[5])  # warm bright candle core highlight

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c06-sake-barrel-deco (2x2 = 32x32, Form-Class A)
# Traditional decorative straw-wrapped sake cask barrel (Komodaru) on stand
# Strictly follows view34-guide.png "OK barrel: ellipse top" (8-9px ellipse!)
# ---------------------------------------------------------------------------
def draw_sake_barrel_deco() -> Canvas:
    c = Canvas(32, 32)
    straw = R["straw"]
    cream = R["cream"]
    cedar = R["cedar"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    red = R["red"]
    navy = R["navy"]
    blue = R["blue"]
    yellow = R["yellow"]
    kuro = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow under wooden stand
    c.rect(5, 29, 29, 31, ink[0])
    c.set(4, 29, ink[0])

    # --- Wooden Cross-Beam Display Stand at bottom (x=4..27, y=24..29) ---
    c.rect(4, 25, 27, 27, wood[1])
    c.hline(5, 26, 25, cedar[4])
    c.hline(5, 26, 26, wood[3])
    # Three chunky 3/4 wooden pedestal feet (left x=5..8, center x=14..17, right x=23..26)
    for fx in (5, 14, 23):
        c.rect(fx, 26, fx + 3, 29, wood[0])
        c.rect(fx, 26, fx + 2, 28, cedar[4] if fx < 20 else wood[3])
        c.set(fx, 26, cedar[5])

    # --- Plump Woven-Straw Barrel Body (y=7..25, cx=15.5) ---
    for y in range(7, 26):
        # Gentle barrel bulge in middle (y=13..18 -> half_w=11, tapering to 10 at top/bot)
        if 11 <= y <= 19:
            hw = 11
        elif 9 <= y <= 22:
            hw = 10
        else:
            hw = 9
        x0 = 16 - hw
        x1 = 15 + hw
        for x in range(x0, x1 + 1):
            # Cylindrical top-left lighting across woven straw mat (komo)
            rel = x - x0
            width = x1 - x0
            if x == x0 or x == x1:
                col = straw[0]
            elif rel <= 2:
                col = straw[3]
            elif rel <= int(width * 0.45):
                col = straw[5] if (x + y) % 2 == 0 else straw[4]
            elif rel <= int(width * 0.72):
                col = straw[3] if (y % 2 == 0) else straw[4]
            else:
                col = straw[1] if rel >= width - 2 else straw[2]
            c.set(x, y, col)

    # Bottom curvature rim of barrel sitting on stand (y=24..25)
    c.hline(7, 24, 25, straw[0])
    c.hline(8, 23, 24, straw[1])

    # Braided Black-and-Straw Horizontal Rope Bands around barrel
    for ry in (11, 22):
        c.hline(6, 25, ry, kuro[1])
        for rx in range(7, 25, 2):
            c.set(rx, ry, straw[4])

    # Decorative Diagonal Rope Lattice on Left & Right Flanks
    for dy in range(12, 22):
        lx = 6 + ((dy - 12) % 3)
        rx = 25 - ((dy - 12) % 3)
        c.set(lx, dy, straw[1])
        c.set(rx, dy, straw[0])

    # Central Printed Sake Brewery Crest Banner on Front Belly (x=9..22, y=12..21)
    c.rect(9, 12, 22, 21, cream[5])
    c.box(9, 12, 22, 21, navy[1])
    c.hline(10, 21, 13, cream[6])
    # Bold Crimson Rising-Sun Circle & Indigo Wave / Kanji Emblem!
    c.ellipse_fill(15.5, 16.0, 3.1, 2.6, red[3])
    c.set(14, 15, red[4])
    c.set(15, 15, red[4])
    # Crisp Indigo Wave & Gold Seal lines across lower crest
    c.hline(11, 20, 19, navy[2])
    c.hline(12, 19, 20, blue[3])
    c.set(11, 14, kuro[0])
    c.set(20, 14, kuro[0])
    c.set(20, 15, yellow[4])

    # --- CRITICAL 3/4 Ellipse Barrel Top (y=2..10 = 9px tall smooth ellipse!) ---
    # Outer thick braided straw crown ring (y=2..10, x=5..26)
    c.ellipse_fill(15.5, 6.0, 10.6, 4.3, straw[0])
    c.ellipse_fill(15.5, 5.9, 9.6, 3.5, straw[4])
    c.ellipse_fill(15.5, 5.7, 9.0, 3.1, straw[5])
    # Clean radial black rope bindings tucked inside braided rim (preserving smooth outer contour)
    for bx, by in [
        (7, 6),
        (11, 3),
        (15, 3),
        (20, 3),
        (24, 6),
        (10, 8),
        (15, 9),
        (21, 8),
    ]:
        c.set(bx, by, kuro[1])

    # Recessed Circular Cedar Wood Lid inside the braided straw crown (y=4..8)
    c.ellipse_fill(15.5, 6.0, 7.0, 2.3, cedar[3])
    c.ellipse_fill(15.5, 6.0, 6.3, 1.9, cream[5])
    # Plank seam & traditional red/black brewery stamp on wooden lid
    c.hline(10, 21, 6, cedar[4])
    c.rect(15, 5, 16, 6, red[3])
    c.set(13, 5, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c06-ticket-vend-jp (2x3 = 32x48, Form-Class A)
# Classic Japanese restaurant meal-ticket vending machine (Shokken-ki)
# Strictly follows view34-guide.png "OK cabinet top 5+ + edge + eave"
# ---------------------------------------------------------------------------
def draw_ticket_vend_jp() -> Canvas:
    c = Canvas(32, 48)
    steel = R["steel"]
    cool = R["coolwhite"]
    white = R["white"]
    kuro = R["kuro"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    blue = R["blue"]
    navy = R["navy"]
    ink = R["ink"]

    # Ground contact shadow (bottom-right offset)
    c.rect(5, 45, 30, 47, ink[0])
    c.set(4, 46, ink[0])
    c.vline(29, 43, 45, ink[0])

    # Tall Steel Meal-Ticket Machine Cabinet (x=3..28, y=2..45)
    c.rect(3, 2, 28, 45, steel[0])

    # --- 3/4 Top Plane (y=3..8 = 6px deep rectangular top plane!) ---
    c.rect(4, 3, 27, 8, cool[4])
    c.hline(4, 27, 3, cool[5])
    c.vline(4, 3, 8, cool[5])
    # Top service hatch seam & subtle vent louvers on steel roof
    c.box(6, 4, 25, 7, cool[3])
    for vx in range(8, 24, 3):
        c.set(vx, 5, steel[3])

    # --- 1px Bright Front Edge (y=9) + 2px Recessed Overhang Eave Shadow (y=10..11) ---
    c.hline(4, 27, 9, white[6])
    c.hline(4, 27, 10, steel[2])
    c.hline(4, 27, 11, steel[1])

    # --- Front Vertical Cabinet Body (y=12..44) ---
    c.rect(4, 12, 27, 43, cool[4])
    # Subtle left highlight & right shade on painted steel frame
    c.vline(4, 12, 43, white[5])
    c.vline(27, 12, 43, cool[2])

    # Top Illuminated Vermilion Header Banner ("食券 / RAMEN TICKET", x=5..26, y=12..15)
    c.rect(5, 12, 26, 15, red[2])
    c.rect(6, 13, 25, 14, red[3])
    # Crisp glowing yellow/white banner characters
    for tx in (8, 9, 12, 13, 16, 18, 21, 22):
        c.set(tx, 13, yellow[5])
        if tx in (8, 13, 18, 22):
            c.set(tx, 14, white[6])

    # Recessed Inner Menu & Payment Panel (x=5..26, y=16..35)
    c.rect(5, 16, 26, 35, cool[2])
    c.rect(6, 17, 20, 34, cool[5])  # White backlit menu face

    # Row 1: 3 Large Featured Photo-Menu Buttons (Ramen Specials! y=18..22)
    photo_specs = [
        (7, red[3], yellow[4]),     # Spicy Ramen Special
        (12, orange[4], white[6]),  # Tonkotsu Chashu Special
        (17, navy[3], yellow[5]),   # Tsukemen Set
    ]
    for bx, dish_c, acc_c in photo_specs:
        c.rect(bx, 18, bx + 3, 22, kuro[1])
        c.rect(bx, 18, bx + 2, 20, dish_c)
        c.set(bx + 1, 19, acc_c)
        c.hline(bx, bx + 2, 21, white[6])  # bottom price tag strip

    # Rows 2..5: Crisp 4x3 Grid of Colorful Meal-Ticket Push Buttons (y=24..34)
    btn_rows = [
        [orange[4], orange[4], yellow[4], yellow[4]],  # Noodle bowls
        [red[3], red[4], R["pink"][4], orange[3]],     # Rice & Gyoza
        [green[4], green[3], blue[4], blue[3]],        # Toppings & Extra noodles
        [yellow[5], cool[3], blue[5], green[5]],       # Beer & Drinks
    ]
    for r_idx, row_cols in enumerate(btn_rows):
        by = 24 + r_idx * 3
        if by + 1 > 34:
            break
        for c_idx, bcol in enumerate(row_cols):
            bx = 7 + c_idx * 3 + (1 if c_idx >= 2 else 0)
            if bx + 1 <= 19:
                c.rect(bx, by, bx + 1, by + 1, bcol)
                c.set(bx, by, white[6] if r_idx == 0 and c_idx == 0 else bcol)
                # Tiny dark shadow pixel underneath button
                if by + 2 <= 34:
                    c.hline(bx, bx + 1, by + 2, cool[3])

    # Right-Side Dark Steel Payment Bezel (x=21..25, y=17..34)
    c.rect(21, 17, 25, 34, kuro[1])
    # Green LED Digital Yen Display (y=18..20)
    c.rect(22, 18, 24, 20, kuro[0])
    c.hline(22, 24, 19, green[5])
    c.set(24, 18, green[4])
    # Glowing Bill Insertion Slot (y=22..24)
    c.rect(22, 22, 24, 24, kuro[0])
    c.hline(22, 24, 22, green[4])
    c.hline(22, 24, 23, kuro[3])
    # Chrome Coin Slot & Red Cancel/Return Lever (y=26..29)
    c.rect(22, 26, 23, 28, steel[5])
    c.set(22, 27, kuro[0])
    c.set(24, 27, red[3])
    c.set(24, 28, red[4])
    # Keypad / Receipt indicator light (y=31..33)
    c.rect(22, 31, 24, 33, steel[3])
    c.set(23, 32, yellow[4])

    # --- Lower Dispenser Recess & Locking Service Door (y=36..43) ---
    c.hline(5, 26, 36, steel[3])
    # Ticket Output Pocket with Fresh Printed Paper Ticket poking out! (x=8..17, y=37..40)
    c.rect(8, 37, 17, 40, kuro[0])
    c.hline(8, 17, 40, steel[4])
    # Crisp printed meal ticket sticking out
    c.rect(11, 38, 14, 39, white[6])
    c.hline(11, 13, 38, blue[4])

    # Coin Return Cup on right (x=21..25, y=37..40)
    c.rect(21, 37, 25, 40, kuro[1])
    c.hline(21, 25, 40, steel[4])

    # Lower cabinet maintenance door seam & keyhole (y=41..43)
    c.box(6, 41, 25, 43, cool[3])
    c.set(23, 42, steel[1])

    # Dark steel plinth base (y=44..45)
    c.rect(3, 44, 28, 45, steel[1])
    c.hline(3, 28, 45, kuro[0])

    return c


GENERATORS = [
    ("mo2k-c06-sushi-neta-case", "1. Sushi Neta Case (3x2)", draw_sushi_neta_case),
    ("mo2k-c06-sushi-conveyor-s", "2. Kaiten Conveyor (3x2)", draw_sushi_conveyor_s),
    ("mo2k-c06-ramen-counter-2p", "3. Ramen Booth 2P (3x2)", draw_ramen_counter_2p),
    ("mo2k-c06-omakase-hinoki", "4. Omakase Hinoki (4x2)", draw_omakase_hinoki),
    ("mo2k-c06-izakaya-counter", "5. Izakaya Bar (3x2)", draw_izakaya_counter),
    ("mo2k-c06-oden-pot-counter", "6. Oden Counter (2x2)", draw_oden_pot_counter),
    ("mo2k-c06-noren-curtain-jp", "7. Indigo Noren (3x2)", draw_noren_curtain_jp),
    ("mo2k-c06-chochin-lanterns", "8. Chochin 3x (3x1)", draw_chochin_lanterns),
    ("mo2k-c06-sake-barrel-deco", "9. Komodaru Barrel (2x2)", draw_sake_barrel_deco),
    ("mo2k-c06-ticket-vend-jp", "10. Ticket Machine (2x3)", draw_ticket_vend_jp),
]


def build_preview_4x(saved: list[tuple[str, str, Path]]) -> None:
    cols = 5
    rows = 2
    cell_w = 280
    cell_h = 240
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (_item_id, label, path) in enumerate(saved):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = row * cell_h
        # Checkerboard dark stage card
        draw.rectangle(
            [x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8],
            fill=(38, 43, 56, 255),
            outline=(72, 80, 100, 255),
        )
        for cy in range(y0 + 28, y0 + cell_h - 10, 16):
            for cx in range(x0 + 10, x0 + cell_w - 10, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, x0 + cell_w - 10), min(cy + 15, y0 + cell_h - 10)],
                        fill=(44, 50, 64, 255),
                    )
        im = Image.open(path).convert("RGBA")
        draw.text((x0 + 10, y0 + 7), f"{label} [{im.width}x{im.height}]", fill=(235, 240, 248, 255))
        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = y0 + 26 + ((cell_h - 34) - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, str, Path]] = []
    for item_id, label, fn in GENERATORS:
        canvas = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        saved.append((item_id, label, out_path))
    build_preview_4x(saved)
    print(f"Generated {len(saved)} sprites into {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
