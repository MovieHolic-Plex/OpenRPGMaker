#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b08.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b08
Title: 우주 도서관·박물관·기념관 전시물 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-mus-ship (3x2 = 48x32, Class A)
# Illuminated museum pedestal showcasing a detailed silver-and-gold starship
# scale model under a 3/4 glass vitrine.
# ---------------------------------------------------------------------------
def make_mus_ship() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow (chamfered)
    c.hline(6, 44, 29, asp[0])
    c.hline(7, 45, 30, asp[0])
    c.px(5, 29, asp[1])
    c.px(45, 29, asp[1])

    # --- Lower Museum Pedestal (x=3..44, y=18..29, chamfered octagonal corners) ---
    c.rect(4, 19, 43, 29, kur[1])
    c.rect(3, 20, 44, 28, kur[1])

    # Recessed dark-titanium toe-kick with subtle cyan museum floor-wash LED
    c.hline(5, 42, 28, kur[0])
    c.hline(8, 39, 28, gls[3])
    c.hline(14, 33, 28, gls[4])

    # Front white-and-platinum architectural cabinet (y=20..27)
    c.rect(4, 20, 43, 27, whi[5])
    c.rect(4, 20, 12, 27, whi[6])   # top-left sunlit face
    c.rect(35, 20, 43, 27, cwh[3])  # shaded right face
    c.vline(4, 20, 27, ibu[5])      # brushed steel left corner trim
    c.vline(43, 20, 27, stl[3])     # brushed steel right corner trim
    c.hline(4, 43, 20, whi[6])      # crisp pedestal deck collar lip
    c.hline(4, 43, 27, cwh[2])
    # Panel seam grooves
    c.vline(13, 21, 27, cwh[3])
    c.vline(34, 21, 27, cwh[2])

    # Centered golden-brass & obsidian museum placard (x=17..30, y=22..26)
    c.rect(17, 22, 30, 26, kur[1])
    c.hline(18, 29, 23, org[5])
    c.px(18, 23, cha[7])
    c.hline(18, 27, 24, whi[5])
    c.hline(18, 25, 25, cwh[3])
    c.px(29, 25, gls[5])

    # --- 3/4 Glass Vitrine Enclosure (x=4..43, y=2..19) ---
    # 1) 3/4 Top Glass Roof Plane (y=2..8 -> 7px deep flat top plane!)
    c.hline(5, 42, 2, gls[2])
    c.rect(5, 3, 42, 7, gls[3])
    c.hline(5, 42, 3, gls[4])  # rear inner bevel
    # Diagonal top-glass specular reflection bands
    for dx in range(7):
        c.px(10 + dx, 3 + (dx // 2), gls[5])
        c.px(11 + dx, 3 + (dx // 2), gls[6])
        c.px(29 + dx, 3 + (dx // 2), gls[4])
    c.hline(5, 42, 8, gls[6])   # crisp sunlit front-top glass edge
    c.hline(7, 22, 8, whi[6])   # bright top-left specular catch
    c.vline(4, 3, 19, gls[4])   # left glass edge
    c.vline(43, 3, 19, gls[2])  # right glass edge

    # Brushed-chrome vitrine corner clips
    for cx0, cy0 in ((4, 2), (42, 2), (4, 8), (42, 8)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, ibu[6])

    # 2) Front Vitrine Interior & Illuminated 3/4 Pedestal Deck (y=9..19)
    c.rect(5, 9, 42, 16, nav[0])
    c.rect(6, 9, 41, 14, gls[0])
    # Illuminated 3/4 interior display deck (y=15..19)
    c.rect(5, 15, 42, 18, nav[1])
    c.hline(6, 41, 15, blu[3])   # rear LED channel
    c.hline(6, 41, 18, gls[6])   # glowing front LED light-strip inside glass
    c.vline(6, 15, 18, gls[5])
    c.vline(41, 15, 18, blu[4])
    c.hline(4, 43, 19, ibu[5])   # chrome vitrine base gasket frame

    # Subtle glass reflections at extreme left/right of front pane
    c.line(6, 10, 8, 13, gls[5])
    c.line(39, 11, 41, 14, gls[3])

    # --- Scale Silver & Golden Starship Model Inside Vitrine (x=8..39, y=6..17) ---
    # Circular chrome turntable mount & twin brass support struts
    c.hline(19, 28, 17, ibu[5])
    c.hline(20, 27, 16, ibu[6])
    c.vline(20, 13, 16, cha[6])
    c.vline(27, 13, 16, cha[5])

    # Rear-upper swept delta wing & upper ion nacelle (3/4 depth!)
    c.hline(16, 24, 7, ibu[5])
    c.hline(14, 26, 8, ibu[6])
    c.rect(10, 8, 16, 9, ibu[5])
    c.px(15, 8, org[4])          # golden nacelle ring
    c.px(9, 8, gls[6])           # upper ion thruster glow
    c.px(8, 8, blu[4])

    # Main streamlined silver-and-gold starship hull pointing right (x=11..39, y=9..13)
    c.hline(12, 35, 9, whi[6])   # sunlit dorsal spine
    c.hline(11, 38, 10, whi[5])
    c.hline(11, 39, 11, ibu[6])  # sharp needle prow at x=38..39
    c.hline(12, 36, 12, ibu[4])
    c.hline(14, 31, 13, stl[2])  # shaded belly hull

    # Golden flagship dorsal crest, nose trim & sapphire bridge canopy
    c.hline(18, 28, 9, org[5])
    c.hline(19, 27, 10, cha[7])
    c.px(37, 10, org[5])
    c.px(38, 11, cha[7])
    # Sapphire command bridge canopy (x=29..33, y=9..10)
    c.hline(29, 32, 9, gls[6])
    c.hline(30, 33, 10, blu[4])
    c.px(30, 9, whi[6])
    # Illuminated micro-portholes along mid-deck
    for px_x in (17, 20, 23, 26):
        c.px(px_x, 11, gls[6])

    # Foreground lower swept delta wing & lower ion thruster nacelle (y=12..15)
    c.hline(17, 28, 13, whi[6])
    c.hline(15, 25, 14, cha[6])  # golden wing leading trim
    c.rect(10, 12, 17, 14, ibu[6])
    c.hline(10, 17, 14, stl[3])
    c.vline(16, 12, 14, org[5])  # gold nacelle collar
    # Radiant cyan-white ion exhaust plume at stern
    c.px(9, 12, whi[6])
    c.px(9, 13, gls[6])
    c.px(8, 13, gls[5])
    c.px(10, 11, gls[6])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-mus-suit (2x3 = 32x48, Class A)
# Tall glass display case spotlighting a vintage white-and-gold EVA space suit.
# ---------------------------------------------------------------------------
def make_mus_suit() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    til = R["tile"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 28, 45, asp[0])
    c.hline(6, 27, 46, asp[1])

    # --- Top 3/4 Brushed-Titanium Spotlight Canopy (x=3..28, y=2..11 -> 10px top!) ---
    c.rect(4, 2, 27, 11, kur[1])
    c.rect(3, 3, 28, 10, kur[1])
    # 3/4 flat roof deck (y=3..8)
    c.rect(4, 3, 27, 8, ibu[5])
    c.hline(4, 27, 3, ibu[4])
    c.rect(4, 4, 15, 8, ibu[6])  # top-left daylight gradient
    # Recessed spotlight driver module on roof top
    c.rect(10, 4, 21, 6, stl[2])
    c.hline(11, 20, 5, ibu[5])
    c.px(12, 5, gls[6])
    # Front canopy brow & downward museum spotlight ring (y=8..11)
    c.hline(4, 27, 8, whi[5])    # crisp front-top edge
    c.hline(4, 27, 9, stl[3])
    c.hline(4, 27, 10, kur[2])
    c.hline(8, 23, 11, gls[4])   # recessed ceiling diffuser
    c.hline(12, 19, 11, whi[6])  # bright museum spotlight core

    # --- Glass Showcase Walls & Deep Navy Backdrop (x=3..28, y=12..37) ---
    c.rect(4, 12, 27, 37, nav[0])
    # Soft vertical spotlight wash behind suit
    c.rect(9, 12, 22, 35, til[0])
    c.rect(12, 12, 19, 16, til[1])
    # Glass vertical frame mullions
    c.vline(3, 11, 38, stl[2])
    c.vline(4, 12, 37, gls[4])
    c.vline(27, 12, 37, gls[2])
    c.vline(28, 11, 38, kur[1])

    # --- Vintage White-and-Gold EVA Space Suit Inside Case (x=7..24, y=13..37) ---
    # Support armature pole & PLSS life-support backpack behind shoulders
    c.rect(9, 15, 22, 24, cwh[2])
    c.rect(10, 16, 21, 23, cwh[4])
    c.vline(21, 13, 16, cha[7])  # golden comm whip antenna
    c.px(21, 12, org[5])

    # Spherical White Pressure Helmet & Reflective Gold Solar Visor (x=11..20, y=13..20)
    c.ellipse(15.5, 16.5, 4.6, 3.8, whi[5])
    c.ellipse(14.8, 15.8, 3.6, 2.8, whi[6])
    # Reflective Gold EVA Bubble Visor (x=12..19, y=15..19)
    c.rect(13, 15, 18, 19, org[3])
    c.rect(12, 16, 19, 18, org[4])
    c.rect(13, 15, 16, 17, org[5])
    c.px(13, 16, whi[6])         # crisp museum spotlight glint on gold visor!
    c.px(14, 15, whi[6])
    c.px(18, 18, cha[3])         # curved right visor shade
    # Gold anodized neck disconnect ring
    c.hline(11, 20, 20, cha[6])
    c.hline(12, 18, 20, org[5])

    # Padded Vintage White EVA Torso & Chest Telemetry Box (x=10..21, y=21..28)
    c.rect(10, 21, 21, 28, whi[5])
    c.rect(10, 21, 14, 27, whi[6])
    c.vline(21, 21, 28, cwh[3])
    # Agency blue patch & golden chest harness straps
    c.vline(11, 21, 27, cha[5])
    c.vline(20, 21, 27, cha[4])
    c.px(19, 22, blu[4])
    # Chest Display & Control Unit (DCM) (x=13..18, y=23..26)
    c.rect(13, 23, 18, 26, stl[2])
    c.rect(14, 24, 17, 25, cwh[4])
    c.px(14, 24, red[4])         # oxygen purge valve
    c.px(17, 24, blu[4])         # coolant port
    c.px(15, 25, org[5])         # gold gauge

    # Articulated Ribbed EVA Arms & Gloves (x=7..9 left, x=22..24 right, y=21..29)
    c.rect(7, 22, 9, 28, whi[5])
    c.vline(7, 22, 27, whi[6])
    c.px(8, 22, org[5])          # gold mission shoulder patch
    c.hline(7, 9, 24, cwh[3])    # elbow joint rib
    c.hline(7, 9, 27, org[4])    # gold wrist ring
    c.rect(7, 28, 9, 29, cwh[4]) # left EVA glove

    c.rect(22, 22, 24, 28, cwh[4])
    c.vline(24, 22, 27, cwh[2])
    c.hline(22, 24, 24, cwh[2])
    c.hline(22, 24, 27, cha[5])  # gold wrist ring
    c.rect(22, 28, 24, 29, cwh[3])

    # Golden Waist Ring & Pressurized EVA Legs + Heavy Boots (y=28..37)
    c.hline(11, 20, 28, cha[6])
    c.hline(12, 17, 28, org[5])
    # Left leg (x=11..15) & Right leg (x=16..20)
    c.rect(11, 29, 15, 35, whi[5])
    c.vline(11, 29, 35, whi[6])
    c.rect(16, 29, 20, 35, cwh[4])
    c.vline(16, 30, 35, cwh[1])  # inner leg separation shadow
    # Golden thermal knee bands (y=32)
    c.hline(11, 15, 32, org[4])
    c.hline(16, 20, 32, cha[5])
    # Heavy Lunar/Orbital EVA Overshoe Boots (y=35..37)
    c.rect(10, 35, 15, 37, stl[3])
    c.hline(10, 14, 35, ibu[6])
    c.px(11, 36, cha[6])
    c.rect(16, 35, 21, 37, stl[2])
    c.hline(16, 20, 35, ibu[5])
    c.px(19, 36, cha[5])

    # Front glass specular streak (overlaying gently without hiding visor/chest)
    c.line(5, 14, 7, 19, gls[5])
    c.px(6, 15, whi[6])
    c.line(25, 29, 26, 33, gls[4])

    # --- Lower 3/4 Showcase Pedestal Base (x=3..28, y=36..44) ---
    # Illuminated inner turntable ring at y=37..38
    c.hline(5, 26, 37, gls[5])
    c.hline(4, 27, 38, ibu[6])   # front lower glass bezel
    c.rect(3, 39, 28, 44, kur[1])
    c.rect(4, 39, 27, 43, kur[3])
    c.rect(4, 39, 11, 43, kur[4])
    c.hline(4, 27, 39, ibu[5])
    # Golden heritage museum nameplate
    c.rect(11, 40, 20, 42, kur[0])
    c.hline(12, 19, 41, org[5])
    c.px(12, 41, cha[7])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-mus-meteor (2x2 = 32x32, Class A)
# Backlit museum stone pedestal holding a pitted metallic asteroid fragment.
# ---------------------------------------------------------------------------
def make_mus_meteor() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.hline(6, 27, 29, asp[0])
    c.hline(7, 28, 30, asp[1])

    # --- Backlit Dark-Granite Museum Pedestal (x=4..27, y=15..29) ---
    c.rect(5, 15, 26, 29, kur[1])
    c.rect(4, 16, 27, 28, kur[1])

    # 1) 3/4 Chamfered Stone Top Deck + Glowing Cyan Uplight Ring (y=15..20 -> 6px top!)
    c.rect(5, 16, 26, 19, stn[4])
    c.hline(6, 25, 15, stn[3])
    c.rect(5, 16, 13, 19, stn[5])
    c.hline(5, 26, 20, stn[6])   # crisp sunlit front granite bevel
    # Recessed circular backlit cyan/sapphire uplight channel
    c.ellipse(15.5, 17.5, 6.8, 2.0, blu[3])
    c.ellipse(15.5, 17.5, 5.8, 1.5, gls[5])
    c.hline(11, 20, 18, gls[6])  # bright front uplight arc
    c.hline(13, 18, 17, whi[6])

    # 2) Faceted Granite Front Elevation (y=21..28)
    c.rect(5, 21, 26, 27, flg[2])
    c.rect(5, 21, 9, 27, stn[3])   # sunlit left chamfer facet
    c.rect(22, 21, 26, 27, flg[0]) # shaded right chamfer facet
    c.hline(5, 26, 21, flg[1])     # under-lip shadow
    c.hline(4, 27, 28, kur[2])     # stepped base plinth

    # Brushed-platinum geological data plaque (x=10..21, y=23..26)
    c.rect(10, 23, 21, 26, kur[0])
    c.rect(11, 24, 20, 25, ibu[5])
    c.px(12, 24, gls[6])
    c.hline(14, 19, 24, whi[6])
    c.hline(14, 18, 25, stl[2])

    # Three steel specimen mounting prongs rising out of uplight ring
    for px_x in (9, 16, 22):
        c.vline(px_x, 14, 17, stl[3])
        c.px(px_x, 15, ibu[6])

    # --- Sculpted Craggy Iron-Nickel Meteorite Fragment (x=6..25, y=2..16) ---
    # Asymmetric organic asteroid row spans: (y, x0, x1)
    meteor_rows = [
        (2, 11, 16),
        (3, 9, 19),
        (4, 8, 22),
        (5, 7, 24),
        (6, 6, 25),
        (7, 6, 25),
        (8, 6, 25),
        (9, 6, 25),
        (10, 6, 24),
        (11, 7, 24),
        (12, 7, 23),
        (13, 8, 23),
        (14, 9, 22),
        (15, 11, 20),
        (16, 13, 18),
    ]
    for my, mx0, mx1 in meteor_rows:
        for mx in range(mx0, mx1 + 1):
            is_edge = (mx == mx0 or mx == mx1 or my == 2 or my >= 15)
            if is_edge:
                # Top-left metallic outline vs dark lower-right fusion-crust outline
                if mx <= 13 and my <= 9:
                    col = stl[2]
                elif my >= 14:
                    col = blu[2]  # cyan uplight bounce on lower edge
                else:
                    col = kur[0]
            else:
                # 3D top-left directional metallic lighting + bronzy iron fusion crust
                light_score = (16 - mx) * 0.9 + (10 - my) * 1.3
                if light_score > 9.5:
                    col = ibu[7]
                elif light_score > 5.5:
                    col = ibu[5]
                elif light_score > 1.5:
                    col = stl[4]
                elif light_score > -3.0:
                    col = cha[3] if (mx + my) % 3 == 0 else stl[2]
                else:
                    col = ibu[1]
            c.px(mx, my, col)

    # Bright top-left hammered metallic ridge highlights (Widmanstatten sheen)
    for hx, hy in [(11, 3), (12, 3), (9, 4), (10, 4), (8, 5), (8, 6), (14, 4), (15, 4)]:
        c.px(hx, hy, whi[6] if hy <= 4 and hx <= 12 else ibu[7])

    # Characteristic Regmaglypts (5 thumbprint ablation craters with dark core & bright SE lip)
    craters = [(11, 6), (17, 5), (20, 9), (14, 10), (9, 10)]
    for cx, cy in craters:
        c.rect(cx, cy, cx + 1, cy + 1, kur[0])
        c.px(cx, cy, cha[1])
        c.px(cx + 2, cy + 1, ibu[6])  # crater rim catching top-left light
        c.px(cx + 1, cy + 2, stl[5])

    # Extraterrestrial golden-bronze sulfide & crystalline olivine glints
    c.px(15, 7, cha[6])
    c.px(16, 7, org[4])
    c.px(12, 8, tel[4])
    c.px(18, 11, cha[5])

    # Cyan uplight bounce-glow kissing the jagged underside of the asteroid
    for ux, uy in [(10, 14), (11, 15), (12, 15), (14, 16), (15, 16), (17, 16), (19, 15), (21, 14)]:
        c.px(ux, uy, gls[5] if uy >= 15 else gls[4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-mus-holo (4x2 = 64x32, Class A, hang=true)
# Wide glowing translucent blue museum timeline display panel mounted on wall.
# ---------------------------------------------------------------------------
def make_mus_holo() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    tel = R["teal"]
    ink = R["ink"]

    # Clean wall-cast shadow directly behind/below wall-mounted bracket (hang=true!)
    c.hline(4, 61, 29, ink[0])
    c.vline(61, 4, 28, ink[0])

    # --- Upper 3/4 Wall-Mounted Titanium Holo-Projector Hood (x=2..60, y=2..7) ---
    c.rect(3, 2, 59, 7, kur[1])
    c.rect(2, 3, 60, 7, kur[1])
    # 3/4 Top Ledge of Wall Housing (y=2..5 -> 4px visible 3/4 top plane)
    c.hline(4, 58, 2, stl[2])    # rear wall-flush seam
    c.rect(3, 3, 59, 4, ibu[5])  # sunlit titanium top plane
    c.rect(3, 3, 24, 4, ibu[6])
    c.hline(3, 59, 5, whi[5])    # crisp front-top bevel
    # Housing module expansion seams
    for sx in (16, 31, 46):
        c.vline(sx, 3, 5, stl[3])
        c.px(sx + 1, 4, whi[6])
    # Front downward emitter bezel (y=6..7) with glowing cyan holo-projector lenses
    c.hline(3, 59, 6, stl[2])
    c.hline(3, 59, 7, kur[0])
    for lx in range(7, 57, 6):
        c.hline(lx, lx + 1, 6, gls[6])
        c.px(lx, 6, whi[6])

    # --- Lower Slim Titanium Wall-Stabilizer Rail (x=3..59, y=26..28) ---
    c.rect(3, 26, 59, 28, kur[1])
    c.hline(4, 58, 26, ibu[6])   # 3/4 top lip catching blue hologram glow
    c.hline(4, 58, 27, stl[3])
    for lx in (12, 25, 39, 51):
        c.px(lx, 27, gls[5])

    # Side glass clamping brackets (x=2..4 and x=58..60)
    for bx0, bx1 in ((2, 4), (58, 60)):
        c.rect(bx0, 8, bx1, 25, kur[1])
        c.vline(bx0 + 1, 8, 25, ibu[5])

    # --- Panoramic Translucent Glowing Blue Holo-Timeline Panel (x=5..57, y=8..25) ---
    c.rect(5, 8, 57, 25, nav[0])
    c.rect(6, 9, 56, 24, blu[0])

    # Subtle era column shading bands & diagonal translucent glass sheen
    for ex0, ex1 in ((7, 17), (20, 31), (34, 44), (47, 55)):
        c.rect(ex0, 10, ex1, 23, nav[1])
    c.line(8, 23, 19, 10, blu[1])
    c.line(9, 23, 20, 10, gls[2])
    c.line(36, 23, 47, 10, blu[1])

    # Luminous edge-lit cyan glass perimeter frame
    c.hline(5, 57, 8, gls[6])
    c.hline(5, 57, 25, gls[5])
    c.vline(5, 8, 25, gls[5])
    c.vline(57, 8, 25, gls[4])

    # --- Central Chronological Space-History Timeline Axis (y=17, x=7..55) ---
    c.hline(7, 54, 17, gls[5])
    for tx in range(9, 53, 3):
        c.px(tx, 16, blu[3])
    # Forward timeline arrowhead at x=53..55
    c.px(55, 17, whi[6])
    c.px(54, 16, gls[6])
    c.px(54, 18, gls[6])

    # 4 Major Era Milestone Nodes along y=17
    for nx, ring_col in ((12, gls[6]), (25, org[5]), (39, gls[6]), (51, org[5])):
        c.rect(nx - 1, 16, nx + 1, 18, ring_col)
        c.px(nx, 17, whi[6])

    # Era I (x=8..16): Early Launch Rocket + Orbital Arc + Era Text Ticks
    c.px(12, 10, whi[6])
    c.vline(12, 11, 14, gls[6])
    c.vline(11, 12, 14, blu[4])
    c.px(10, 14, gls[5])
    c.px(13, 14, gls[5])
    c.px(12, 15, org[5])         # rocket ignition dot
    # Orbital arc sweeping to Era II
    for ox, oy in [(14, 11), (16, 11), (18, 12), (19, 13)]:
        c.px(ox, oy, blu[4])
    c.hline(9, 15, 20, gls[5])
    c.hline(9, 13, 22, blu[4])

    # Era II (x=20..30): Rotating Torus Wheel Space Station
    c.ellipse(25.0, 12.5, 3.6, 2.6, gls[5])
    c.ellipse(25.0, 12.5, 2.0, 1.3, nav[1])
    c.px(25, 12, whi[6])         # central station hub
    c.px(25, 10, whi[6])
    c.hline(22, 28, 12, gls[6])
    # Data histogram / date bars below Era II
    c.hline(21, 29, 20, gls[5])
    c.hline(21, 27, 22, blu[4])
    c.px(21, 20, org[5])

    # Era III (x=34..44): Deep-Space Warp Cruiser Silhouette
    c.hline(36, 42, 12, gls[6])
    c.hline(35, 43, 13, whi[6])  # arrowhead cruiser hull
    c.hline(37, 41, 14, blu[4])
    c.px(35, 11, gls[5])
    c.px(35, 14, gls[5])
    c.px(34, 13, tel[5])         # warp wake pulse
    # Telemetry chart below Era III
    c.hline(35, 43, 20, gls[5])
    c.hline(35, 41, 22, tel[4])

    # Era IV (x=47..55): Galactic Ringed Colony / Stargate Beacon
    c.ellipse(51.0, 12.5, 2.2, 2.0, gls[6])
    c.px(51, 12, whi[6])
    c.line(47, 14, 55, 11, org[5])  # golden dyson/planetary ring
    c.px(48, 10, whi[6])
    c.px(54, 14, tel[5])
    c.hline(48, 54, 20, whi[6])
    c.hline(48, 53, 22, gls[5])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-mus-relic (2x2 = 32x32, Class A)
# Sleek dark pedestal with glass bell jar preserving a mysterious geometric
# alloy artifact.
# ---------------------------------------------------------------------------
def make_mus_relic() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    kaw = R["kawara"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.hline(7, 26, 29, asp[0])
    c.hline(8, 27, 30, asp[1])

    # --- Sleek Dark Containment Pedestal (x=5..26, y=17..29, cylindrical/octagonal) ---
    c.rect(6, 18, 25, 29, kur[0])
    c.rect(5, 19, 26, 28, kur[0])

    # 1) 3/4 Elliptical Stasis Deck & Brass Clamping Collar (y=17..21)
    c.ellipse(15.5, 19.2, 9.8, 2.4, stl[3])
    c.ellipse(15.5, 19.0, 8.2, 1.8, tel[2])
    c.ellipse(15.5, 19.0, 6.2, 1.2, tel[4])
    c.hline(12, 19, 19, tel[5])  # glowing teal stasis pad
    c.hline(14, 17, 19, whi[6])
    # Golden-brass security clamps on left & right of bell-jar collar
    c.rect(5, 19, 7, 20, cha[6])
    c.rect(24, 19, 26, 20, cha[5])
    c.hline(7, 24, 21, ibu[5])   # front sunlit collar rim

    # 2) Cylindrical Dark-Obsidian Pedestal Body (y=22..28)
    for px_x in range(6, 26):
        if px_x in (6, 25):
            col = kur[0]
        elif 7 <= px_x <= 10:
            col = kur[3]         # cylindrical top-left sheen
        elif 11 <= px_x <= 16:
            col = kur[2]
        elif 17 <= px_x <= 21:
            col = kur[1]
        else:
            col = nav[0]
        c.vline(px_x, 22, 27, col)
    c.hline(7, 24, 28, kur[1])

    # Biometric containment lock panel on front (x=11..20, y=23..26)
    c.rect(11, 23, 20, 26, nav[0])
    c.hline(11, 20, 23, stl[3])
    c.px(12, 24, red[4])         # armed laser seal indicator
    c.px(12, 25, red[3])
    c.hline(14, 19, 24, tel[4])  # stasis field stability bar
    c.hline(14, 17, 25, cha[5])

    # --- Arched Cylindrical Glass Bell Jar Dome (x=7..24, y=2..19) ---
    dome_spans = [
        (2, 13, 18),
        (3, 11, 20),
        (4, 9, 22),
        (5, 8, 23),
        (6, 8, 23),
    ]
    for dy, dx0, dx1 in dome_spans:
        c.hline(dx0, dx1, dy, gls[0])
        c.px(dx0, dy, gls[4])
        c.px(dx1, dy, gls[2])
    c.hline(13, 18, 2, gls[5])   # bell-jar crown highlight
    c.px(15, 1, ibu[6])          # tiny top glass/chrome finial knob
    c.px(16, 1, stl[4])

    # Cylindrical bell-jar walls (y=7..18, x=7..24)
    for gy in range(7, 19):
        for gx in range(8, 24):
            if gy <= 16:
                c.px(gx, gy, nav[0] if gx > 16 else gls[0])
        c.px(7, gy, gls[4])      # left glass contour
        c.px(24, gy, gls[2])     # right glass contour

    # Curved specular bell-jar highlight crescent on left + secondary rim glint on right
    for hy in range(5, 16):
        hx = 9 if hy >= 7 else 10
        c.px(hx, hy, gls[6] if hy <= 11 else gls[5])
    c.px(11, 4, whi[6])
    c.px(10, 5, whi[6])
    c.vline(22, 8, 15, gls[3])

    # --- Levitating Mysterious Geometric Alloy Artifact Inside Bell Jar (y=6..15) ---
    # Faint vertical stasis levitation particles below relic (y=16..17)
    c.px(14, 17, tel[4])
    c.px(17, 16, tel[3])

    # Intersecting ancient iridium-gold gyroscopic ring (x=10..21, y=9..12)
    c.line(10, 12, 21, 9, kaw[5])
    c.px(10, 12, cha[7])
    c.px(21, 9, cha[5])

    # Faceted alien golden-bronze octahedron core (cx=15.5, cy=10.5)
    # Upper pyramid (y=6..10)
    c.hline(15, 16, 6, whi[6])
    c.hline(14, 15, 7, cha[7])
    c.px(16, 7, cha[5])
    c.hline(13, 15, 8, org[5])
    c.hline(16, 18, 8, cha[5])
    c.hline(12, 15, 9, cha[7])
    c.hline(16, 19, 9, cha[4])
    c.hline(11, 14, 10, org[4])
    c.hline(17, 20, 10, cha[3])

    # Lower inverted pyramid (y=11..15)
    c.hline(11, 14, 11, cha[6])
    c.hline(17, 20, 11, kaw[2])
    c.hline(12, 15, 12, cha[5])
    c.hline(16, 19, 12, kaw[1])
    c.hline(13, 15, 13, org[4])
    c.hline(16, 18, 13, cha[3])
    c.px(14, 14, cha[6])
    c.px(15, 14, cha[4])
    c.px(16, 14, kaw[2])
    c.hline(15, 16, 15, tel[5])  # glowing bottom apex tip

    # Radiant alien teal-cyan energy core at heart of octahedron
    c.rect(14, 10, 17, 11, tel[4])
    c.rect(15, 10, 16, 11, whi[6])
    c.px(15, 9, tel[5])
    c.px(16, 12, tel[5])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-mus-bench (3x2 = 48x32, Class A)
# Elegant curved white-and-slate gallery bench positioned for viewing exhibits.
# ---------------------------------------------------------------------------
def make_mus_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    asp = R["asphalt"]

    def arch(x: int) -> int:
        """Smooth forward crescent sweep: 0px at ends (x=3,44), +3px at center (x=23..24)."""
        dx = (x - 23.5) / 20.5
        return int(round(3.2 * max(0.0, 1.0 - dx * dx)))

    # 1) Curved Recessed Titanium Cove Base & Contact Shadow
    for x in range(5, 43):
        a = arch(x)
        c.px(x + 1, 25 + a, asp[0])
        c.px(x + 1, 26 + a, asp[1])
        # Recessed dark plinth + cool-cyan gallery floor-wash accent
        c.px(x, 23 + a, kur[1])
        c.px(x, 24 + a, gls[4] if 10 <= x <= 37 else kur[2])
    for x in range(15, 33):
        c.px(x, 24 + arch(x), gls[5])

    # 2) Sculpted Curved White Composite Front Shell & Rounded End Arms (x=2..45)
    for x in range(3, 45):
        a = arch(x)
        y_top = 10 + a
        y_seat_front = 17 + a
        y_apron_bot = 22 + a

        # Left & right curved wrap-around white composite end-caps (x=3..6 and x=41..44)
        if x <= 6 or x >= 41:
            end_trim = 1 if (x in (3, 44)) else 0
            for y in range(y_top + end_trim, y_apron_bot + 1 - end_trim):
                if y == y_top + end_trim:
                    col = whi[6] if x <= 6 else cwh[4]
                elif x <= 6:
                    col = whi[6] if y <= y_seat_front else whi[5]
                else:
                    col = cwh[3] if y <= y_seat_front else cwh[2]
                c.px(x, y, col)
            c.px(x, y_apron_bot - end_trim, cwh[1])
        else:
            # 3/4 Deep Dark-Slate Upholstered Curved Seat Cushion (9px deep top plane!)
            for y in range(9 + a, y_seat_front + 1):
                if y == 9 + a:
                    col = til[1]  # rear seam under backrest bolster
                elif y <= 11 + a:
                    col = til[2]
                elif y <= 15 + a:
                    col = til[4] if x < 24 else til[3]
                elif y == 16 + a:
                    col = til[5]  # sunlit rounded front cushion roll!
                else:
                    col = til[2]  # cushion tuck seam above white shell
                c.px(x, y, col)

            # Curved white architectural front apron (y_seat_front+1 .. y_apron_bot)
            for y in range(y_seat_front + 1, y_apron_bot + 1):
                if y == y_seat_front + 1:
                    col = whi[6] if x < 34 else whi[5]
                elif y == y_apron_bot:
                    col = cwh[2]
                else:
                    col = whi[5] if x < 18 else (cwh[4] if x < 34 else cwh[3])
                c.px(x, y, col)

    # Upholstered cushion stitch channels & white shell panel joints
    for sx in (13, 20, 27, 34):
        a = arch(sx)
        c.vline(sx, 10 + a, 16 + a, til[1])
        c.vline(sx + 1, 11 + a, 15 + a, til[4])
    for jx in (15, 32):
        a = arch(jx)
        c.vline(jx, 18 + a, 22 + a, cwh[3])

    # 3) Raised Curved Low Backrest Bolster Ridge Along Spine (x=7..40)
    for x in range(7, 41):
        a = arch(x)
        # White composite outer backrest cradle + dark-slate padded bolster top
        c.px(x, 5 + a, ibu[4] if x > 32 else cwh[3])
        c.px(x, 6 + a, whi[6] if x < 30 else whi[5])  # white outer shell crest
        c.px(x, 7 + a, til[5] if x < 28 else til[4])  # sunlit slate bolster top
        c.px(x, 8 + a, til[3])                        # bolster front face
        c.px(x, 9 + a, til[1])                        # shadow crease onto seat
    # Rounded bolster end caps
    for ex, col_hi in ((7, whi[6]), (40, cwh[3])):
        ea = arch(ex)
        c.vline(ex, 6 + ea, 9 + ea, col_hi)

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-mus-pod (2x3 = 32x48, Class A)
# Curved acoustic glass study cubicle with built-in desk and glowing holo-reader.
# ---------------------------------------------------------------------------
def make_mus_pod() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    kin = R["kinari"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    til = R["tile"]
    nav = R["navy"]
    gls = R["glass"]
    blu = R["blue"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 28, 45, asp[0])
    c.hline(6, 27, 46, asp[1])

    # --- 1) Curved 3/4 White-and-Titanium Acoustic Roof Canopy (x=3..28, y=2..12 -> 11px top!) ---
    c.hline(6, 25, 2, cwh[2])
    c.rect(4, 3, 27, 11, kur[1])
    c.rect(3, 5, 28, 11, kur[1])

    # Sunlit curved composite roof plane (y=3..9)
    c.rect(5, 3, 26, 9, whi[5])
    c.rect(4, 5, 27, 9, whi[5])
    c.rect(4, 4, 16, 9, whi[6])  # top-left daylight highlight
    c.rect(22, 4, 27, 9, cwh[4]) # right curved shoulder

    # Recessed silent acoustic air-exchange module on roof top (x=9..22, y=4..7)
    c.rect(9, 4, 22, 7, stl[3])
    c.rect(10, 5, 21, 6, kur[2])
    for gx in range(11, 21, 2):
        c.vline(gx, 5, 6, ibu[5])

    # Glowing cyan quiet-pod status strip & crisp roof brow (y=10..12)
    c.hline(4, 27, 10, cwh[4])
    c.hline(8, 23, 10, gls[6])   # cyan occupancy LED strip
    c.hline(12, 19, 10, whi[6])
    c.hline(4, 27, 11, whi[6])   # crisp front roof lip
    c.hline(4, 27, 12, kur[2])   # upper doorframe channel

    # --- 2) Curved Left & Right Acoustic Composite Side Shells (y=11..43) ---
    # Left pillar (x=3..6)
    c.vline(3, 12, 42, cwh[2])
    c.vline(4, 12, 42, whi[6])
    c.vline(5, 12, 42, whi[5])
    c.vline(6, 12, 42, stl[3])
    # Right pillar (x=25..28)
    c.vline(25, 12, 42, stl[2])
    c.vline(26, 12, 42, cwh[4])
    c.vline(27, 12, 42, cwh[2])
    c.vline(28, 12, 42, kur[1])

    # --- 3) Sound-Proofed Interior Visible Through Curved Front Glass (x=7..24, y=13..41) ---
    # Ribbed dark-slate acoustic felt back wall (y=13..25)
    c.rect(7, 13, 24, 25, nav[0])
    for sx in range(8, 24, 2):
        c.vline(sx, 14, 24, til[1])
    # Soft warm overhead reading downlight inside ceiling
    c.hline(11, 20, 13, gls[4])
    c.hline(14, 17, 13, org[5])

    # Built-in cantilevered study desk (x=7..24, y=25..28)
    c.rect(7, 25, 24, 26, kin[4])   # 3/4 light desk surface
    c.hline(7, 24, 26, whi[5])      # sunlit front desk edge
    c.hline(7, 24, 27, stl[3])      # desk fascia
    c.rect(7, 28, 24, 41, kur[0])   # shaded legroom floor well
    c.rect(7, 38, 24, 41, til[1])   # acoustic carpet floor

    # Glowing Floating Cyan Holo-Reader on Desk (x=10..21, y=18..25)
    c.rect(14, 24, 17, 25, ibu[5])  # holo-projector base stand
    c.rect(10, 18, 21, 23, gls[2])
    c.frame(10, 18, 21, 23, gls[6])
    c.px(10, 18, whi[6])
    # Crisp digital text & star-diagram lines on holo-reader
    c.hline(12, 16, 20, whi[6])
    c.hline(12, 19, 21, gls[5])
    c.rect(18, 19, 19, 20, org[5])  # highlighted diagram chart

    # Ergonomic Swivel Study Chair Tucked at Desk (x=11..19, y=28..40)
    c.rect(12, 28, 18, 33, til[3])  # curved mesh/padded chair back
    c.hline(12, 17, 28, til[5])     # sunlit chair crest
    c.vline(12, 28, 33, til[4])
    c.rect(11, 34, 19, 35, kur[3])  # seat cushion
    c.vline(15, 36, 39, ibu[5])     # chrome pneumatic cylinder
    c.hline(12, 18, 39, stl[4])     # 5-star caster base
    c.px(12, 40, kur[1])
    c.px(15, 40, kur[1])
    c.px(18, 40, kur[1])

    # --- 4) Curved Front Acoustic Glass Door Details & Threshold ---
    # Glass door frame stiles & chrome vertical pull handle
    c.vline(7, 13, 41, gls[4])
    c.vline(24, 13, 41, gls[3])
    c.vline(22, 24, 30, whi[6])     # sleek chrome door handle
    c.vline(23, 24, 30, stl[3])

    # Subtle frosted acoustic privacy micro-stripes on lower glass (y=35..37)
    for fx in range(8, 24, 2):
        c.px(fx, 35, gls[4])
        c.px(fx + 1, 37, gls[3])

    # Diagonal glass specular reflections at top-left
    c.line(8, 15, 11, 18, gls[5])
    c.px(8, 15, whi[6])
    c.line(8, 17, 9, 18, gls[6])

    # Brushed-titanium sound-sealed floor threshold (x=4..27, y=42..44)
    c.hline(4, 27, 42, ibu[6])
    c.hline(4, 27, 43, stl[3])
    c.hline(5, 26, 44, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-mus-shelf (3x3 = 48x48, Class A)
# Futuristic archive shelf storing rows of glowing crystal data cartridges.
# ---------------------------------------------------------------------------
def make_mus_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    nav = R["navy"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 45, 45, asp[0])
    c.hline(5, 44, 46, asp[1])

    # --- 1) Chamfered 3/4 Top Archive Crown Deck (x=2..45, y=2..12 -> 11px deep top!) ---
    c.rect(4, 2, 43, 12, kur[1])
    c.rect(2, 4, 45, 44, kur[1])

    # Sunlit 3/4 brushed-platinum & white roof plane (y=3..10)
    c.rect(4, 3, 43, 10, cwh[4])
    c.rect(3, 5, 44, 10, whi[5])
    c.rect(3, 4, 22, 10, whi[6])
    c.hline(4, 43, 3, cwh[3])

    # Twin recessed optical-bus cooling modules on top plane
    for mx0, mx1 in ((7, 21), (26, 40)):
        c.rect(mx0, 4, mx1, 8, stl[2])
        c.rect(mx0 + 1, 5, mx1 - 1, 7, kur[2])
        for fx in range(mx0 + 2, mx1 - 1, 2):
            c.vline(fx, 5, 7, ibu[5])
        c.hline(mx0 + 2, mx1 - 2, 6, gls[5])  # glowing optical data-bus core

    # Crisp front crown bevel & sector header badge (y=10..13)
    c.hline(3, 44, 10, whi[6])
    c.hline(3, 44, 11, ibu[5])
    c.hline(3, 44, 12, stl[2])
    c.rect(21, 10, 26, 12, kur[1])
    c.hline(22, 25, 11, gls[6])

    # --- 2) Structural Side Pilasters & Center Spine Divider (y=13..43) ---
    # Left angled titanium pilaster (x=2..5)
    c.vline(3, 13, 43, whi[6])
    c.vline(4, 13, 43, whi[5])
    c.vline(5, 13, 43, stl[3])
    # Center spine divider (x=23..24)
    c.vline(23, 13, 43, ibu[5])
    c.vline(24, 13, 43, stl[2])
    # Right angled titanium pilaster (x=42..45)
    c.vline(42, 13, 43, stl[2])
    c.vline(43, 13, 43, cwh[3])
    c.vline(44, 13, 43, cwh[2])

    # --- 3) Three Illuminated Shelf Tiers of Glowing Crystal Data Cartridges ---
    # Cartridge styles: 'C' = cyan crystal, 'B' = sapphire disc, 'T' = teal archive,
    # 'G' = rare gold master cartridge, '.' = checked-out empty bay slot
    bay_layouts = [
        # Tier 1 (y=14..20)
        ("CCBGC", "TC.CB", 14),
        # Tier 2 (y=23..29)
        ("BT.CC", "CGBTC", 23),
        # Tier 3 (y=32..38)
        ("CCTBG", "BCCT.", 32),
    ]

    for left_pat, right_pat, ty0 in bay_layouts:
        ty1 = ty0 + 6
        # Dark recessed backplane for both bays
        c.rect(6, ty0 - 1, 22, ty1, nav[0])
        c.rect(25, ty0 - 1, 41, ty1, nav[0])
        # Overhead LED strip under each shelf ceiling
        c.hline(7, 21, ty0 - 1, blu[2])
        c.hline(26, 40, ty0 - 1, blu[2])

        # Center spine tier status indicator LED
        c.px(23, ty0 + 2, gls[6])

        for bay_x0, pat in ((7, left_pat), (26, right_pat)):
            for idx, kind in enumerate(pat):
                cx = bay_x0 + idx * 3
                if kind == ".":
                    # Checked-out empty optical slot showing backplane socket pin
                    c.vline(cx, ty0 + 1, ty1 - 1, kur[0])
                    c.px(cx + 1, ty0 + 3, blu[3])
                    continue

                if kind == "C":
                    c_hi, c_mid, c_sh = whi[6], gls[6], gls[4]
                elif kind == "B":
                    c_hi, c_mid, c_sh = gls[6], blu[5], blu[3]
                elif kind == "T":
                    c_hi, c_mid, c_sh = whi[6], tel[5], tel[3]
                else:  # 'G' rare gold master crystal
                    c_hi, c_mid, c_sh = whi[6], org[5], cha[5]

                # 2px wide crystal data cartridge with metallic cap & base latch
                c.hline(cx, cx + 1, ty0, ibu[6])        # top metallic cartridge grip
                c.vline(cx, ty0 + 1, ty1 - 1, c_mid)    # glowing left crystal facet
                c.vline(cx + 1, ty0 + 1, ty1 - 1, c_sh) # shaded right crystal facet
                c.px(cx, ty0 + 1, c_hi)                 # bright upper crystal glint
                c.px(cx, ty0 + 2, c_hi)
                c.hline(cx, cx + 1, ty1, stl[4])        # bottom optical connector shoe

        # Shelf deck lip below tier (ty1+1 .. ty1+2)
        c.hline(6, 22, ty1 + 1, ibu[6])
        c.hline(25, 41, ty1 + 1, ibu[6])
        c.hline(6, 22, ty1 + 2, gls[4])
        c.hline(25, 41, ty1 + 2, gls[4])

    # --- 4) Base Plinth & Archive Bus Kickplate (y=41..43) ---
    c.rect(5, 41, 42, 43, kur[2])
    c.hline(8, 17, 42, kur[0])
    c.hline(30, 39, 42, kur[0])
    c.rect(21, 41, 26, 43, kur[1])
    c.hline(22, 25, 42, gls[5])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-mus-rope (3x1 = 48x16, Class A)
# Slim chrome gallery posts linked by a crisp thin cyan barrier beam.
# ---------------------------------------------------------------------------
def make_mus_rope() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    whi = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Draw twin brushed-chrome stanchion posts at left (x=3..9) & right (x=38..44)
    for px0, is_left in ((3, True), (38, False)):
        # Elliptical contact shadow under disc base
        c.hline(px0 + 1, px0 + 7, 14, asp[0])
        c.hline(px0 + 2, px0 + 6, 15, asp[1])

        # Weighted 3/4 circular chrome disc base (x=px0..px0+6, y=11..14)
        c.hline(px0 + 1, px0 + 5, 11, stl[3])
        c.hline(px0, px0 + 6, 12, ibu[6])
        c.px(px0 + 1, 12, whi[6])
        c.px(px0 + 5, 12, stl[4])
        c.hline(px0, px0 + 6, 13, ibu[7])   # sunlit front disc bevel
        c.px(px0, 13, stl[2])
        c.px(px0 + 6, 13, kur[2])
        c.hline(px0 + 1, px0 + 5, 14, kur[1])

        # Slim cylindrical chrome stanchion column (x=px0+2..px0+4, y=1..12)
        sx = px0 + 2
        # 3/4 rounded top finial cap (y=1..3 -> 3px visible 3/4 cap!)
        c.hline(sx, sx + 2, 1, stl[3])
        c.px(sx, 2, whi[6])
        c.px(sx + 1, 2, ibu[7])
        c.px(sx + 2, 2, ibu[5])
        c.hline(sx, sx + 2, 3, whi[6])
        c.px(sx + 2, 3, stl[4])

        # Cylindrical brushed-chrome shaft (y=4..11)
        c.vline(sx, 4, 11, whi[6])
        c.vline(sx + 1, 4, 11, ibu[5])
        c.vline(sx + 2, 4, 11, stl[2])

        # Dark emitter collar bands & inward laser emitter nozzles (y=5..6 and y=9)
        for ey in (5, 9):
            c.hline(sx, sx + 2, ey, kur[2])
            nozzle_x = sx + 3 if is_left else sx - 1
            c.px(nozzle_x, ey, kur[1])
            c.px(nozzle_x, ey, whi[6])
            c.px(sx + 1, ey, gls[6])

    # --- Crisp Thin Cyan Laser Barrier Beams Spanning x=10..37 ---
    # Primary upper laser beam (y=5 crisp core + y=6 subtle sapphire under-edge)
    c.hline(10, 37, 5, gls[6])
    c.hline(10, 12, 5, whi[6])   # left emitter hot core
    c.hline(35, 37, 5, whi[6])   # right emitter hot core
    c.px(19, 5, whi[6])          # harmonic laser shimmer node
    c.px(28, 5, whi[6])
    c.hline(10, 37, 6, blu[3])

    # Secondary lower security beam (y=9)
    c.hline(10, 37, 9, gls[5])
    c.px(10, 9, gls[6])
    c.px(37, 9, gls[6])
    c.px(23, 9, gls[6])
    c.px(24, 9, gls[6])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-mus-plq-dc (2x2 = 32x32, Class C, decal=true)
# Walkable brushed-steel commemorative floor plaque engraved with star emblem.
# Lies completely flat on the deck (no drop shadow, calm figure-ground contrast).
# ---------------------------------------------------------------------------
def make_mus_plq_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    til = R["tile"]
    cha = R["cha"]
    gls = R["glass"]

    cx, cy = 15.5, 15.5

    # Flush octagonal/circular brushed-steel floor medallion (r <= 13.6)
    for y in range(2, 30):
        for x in range(2, 30):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            # Subtle octagonal chamfer blend so it seats cleanly into 16px floor tiles
            oct_d = max(abs(dx), abs(dy), (abs(dx) + abs(dy)) * 0.72)
            if oct_d > 13.5:
                continue

            if oct_d > 12.5:
                # Outer flush deck seating bevel (top-left catch, bottom-right recess)
                col = stl[2] if (dx + dy) < 0 else ibu[5]
            elif oct_d > 10.6:
                # Outer brushed-titanium mounting flange
                col = ibu[5] if (dx * 0.7 + dy) < -1.5 else (ibu[4] if (dx + dy) < 4 else stl[3])
            elif dist > 9.6:
                # Engraved recessed ring groove
                col = til[2]
            elif dist > 7.5:
                # Dark-slate constellation ring band
                col = til[3] if (dx + dy) < 0 else til[2]
            else:
                # Inner brushed-platinum emblem field (subtle diagonal brushed grain)
                grain = (x + y) % 4
                col = ibu[5] if grain == 0 else (ibu[4] if grain in (1, 2) else stl[3])
            c.px(x, y, col)

    # 8 flush deck rivets around the outer mounting flange
    rivets = [(15, 3), (16, 28), (3, 15), (28, 16), (6, 6), (25, 6), (6, 25), (25, 25)]
    for rx, ry in rivets:
        c.px(rx, ry, stl[2])

    # Delicate constellation star-nodes along the slate ring
    for sx, sy in [(15, 7), (22, 9), (24, 16), (21, 22), (16, 24), (9, 22), (7, 15), (10, 9)]:
        c.px(sx, sy, gls[5] if (sx + sy) % 2 == 0 else ibu[6])

    # --- Engraved 8-Pointed Galactic Compass Star Emblem (flush beveled inlay) ---
    # 4 diagonal minor rays
    for d in range(2, 6):
        c.px(15 - d, 15 - d, ibu[6])
        c.px(16 + d, 15 - d, cha[6])
        c.px(15 - d, 16 + d, cha[5])
        c.px(16 + d, 16 + d, stl[2])

    # 4 cardinal major star points (North y=7..13, South y=18..24, West x=7..13, East x=18..24)
    for step in range(1, 8):
        # North ray (split bevel: left sunlit champagne-platinum, right shaded bronze-steel)
        c.px(15, 15 - step, cha[6] if step < 6 else ibu[6])
        c.px(16, 15 - step, cha[4] if step < 6 else stl[3])
        if step <= 3:
            c.px(14, 15 - step, ibu[5])
            c.px(17, 15 - step, stl[2])
        # South ray
        c.px(15, 16 + step, cha[5] if step < 6 else ibu[5])
        c.px(16, 16 + step, cha[3] if step < 6 else stl[2])
        if step <= 3:
            c.px(14, 16 + step, ibu[4])
            c.px(17, 16 + step, pav[2])
        # West ray
        c.px(15 - step, 15, cha[6] if step < 6 else ibu[6])
        c.px(15 - step, 16, cha[4] if step < 6 else stl[3])
        if step <= 3:
            c.px(15 - step, 14, ibu[5])
            c.px(15 - step, 17, stl[2])
        # East ray
        c.px(16 + step, 15, cha[5] if step < 6 else ibu[5])
        c.px(16 + step, 16, cha[3] if step < 6 else stl[2])
        if step <= 3:
            c.px(16 + step, 14, ibu[4])
            c.px(16 + step, 17, pav[2])

    # Center commemorative orbital ring & sapphire-cyan star core
    c.rect(14, 14, 17, 17, cha[5])
    c.px(14, 14, cha[6])
    c.rect(15, 15, 16, 16, gls[5])
    c.px(15, 15, gls[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-mus-ship", 3, 2, "Class A", make_mus_ship),
    ("sf-w03-mus-suit", 2, 3, "Class A", make_mus_suit),
    ("sf-w03-mus-meteor", 2, 2, "Class A", make_mus_meteor),
    ("sf-w03-mus-holo", 4, 2, "Class A (hang)", make_mus_holo),
    ("sf-w03-mus-relic", 2, 2, "Class A", make_mus_relic),
    ("sf-w03-mus-bench", 3, 2, "Class A", make_mus_bench),
    ("sf-w03-mus-pod", 2, 3, "Class A", make_mus_pod),
    ("sf-w03-mus-shelf", 3, 3, "Class A", make_mus_shelf),
    ("sf-w03-mus-rope", 3, 1, "Class A", make_mus_rope),
    ("sf-w03-mus-plq-dc", 2, 2, "Class C (decal)", make_mus_plq_dc),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF03 Orbital Plaza & Industry - Batch sf03_b08 Space Library, Museum & Memorial (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
