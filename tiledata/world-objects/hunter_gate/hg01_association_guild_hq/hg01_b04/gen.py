#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b04.

Slug: hg01_association_guild_hq / Batch: hg01_b04
Title: 헌터 아티팩트 대장간·강화실 (10)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        col: tuple[int, int, int, int],
    ) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-fge-anv (3x2 = 48x32, Class B)
# Heavy steel anvil etched with glowing cyan mana-channel runes.
# ---------------------------------------------------------------------------
def make_fge_anv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(25.5, 28.5, 16.5, 3.0, asp[0])

    # --- 1) Iron-Banded Shock-Absorbing Pedestal Block Base (x=12..37, y=19..29) ---
    c.chamfer_rect(12, 19, 37, 29, 2, kur[0])
    c.rect(13, 20, 36, 22, ibu[4])                # 3/4 steel mounting plate top
    c.rect(13, 23, 36, 27, dwd[3])                # dense shock-timber block
    for vx in (17, 23, 29, 33):
        c.vline(vx, 23, 27, dwd[2])
    # Heavy riveted steel retaining bands around block
    c.hline(13, 36, 23, stl[4])
    c.hline(13, 36, 27, stl[3])
    for rx in (15, 24, 34):
        c.px(rx, 23, whi[5])
        c.px(rx, 27, ibu[5])

    # --- 2) Forged Steel Anvil Foot & Rune-Etched Waist (x=14..35, y=12..21) ---
    c.rect(14, 18, 35, 21, kur[0])                # flared anvil feet
    c.hline(15, 34, 19, stl[4])
    c.hline(15, 34, 20, kur[2])
    # Narrowed forged steel waist (x=17..32, y=13..18)
    c.rect(17, 13, 32, 18, kur[0])
    c.rect(18, 14, 31, 17, kur[3])
    # Glowing Cyan Mana-Channel Runes etched across anvil waist!
    c.hline(19, 30, 15, gls[5])
    for rx in (20, 24, 28):
        c.vline(rx, 14, 16, tel[5])
        c.px(rx, 15, whi[6])

    # --- 3) Wide 7px Deep 3/4 Polished Anvil Top Face + Left Horn + Right Heel (y=5..13) ---
    # Tapered conical anvil horn extending left (x=3..14, y=7..13)
    for x in range(3, 15):
        t = (x - 3) / 11.0
        hy0 = int(round(9 - t * 2.5))
        hy1 = int(round(10 + t * 3.0))
        c.vline(x, hy0 - 1, hy1 + 1, kur[0])
        c.vline(x, hy0, hy1, stl[4] if x > 7 else ibu[5])
        c.px(x, hy0, whi[5])                      # sunlit top ridge of horn

    # Main Rectangular 3/4 Anvil Face & Step (x=13..42, y=5..13)
    c.rect(13, 5, 42, 13, kur[0])
    c.rect(14, 6, 41, 11, ibu[5])                 # 6px flat brushed-steel anvil face
    c.hline(14, 41, 6, stl[4])
    # Etched glowing cyan rune circuit & hardy/pritchel holes on anvil top face
    c.hline(17, 34, 8, gls[6])
    c.px(22, 7, tel[5])
    c.px(28, 9, tel[5])
    c.rect(36, 8, 37, 9, kur[0])                  # square hardy hole on right heel
    c.px(39, 8, kur[0])                           # round pritchel hole

    # Crisp 1px Specular Steel Front Edge (y=11) & Forged Cheek Elevation (y=12..13)
    c.hline(14, 41, 11, whi[6])
    c.hline(14, 41, 12, stl[3])
    c.hline(15, 40, 13, kur[1])

    # Rune-Smith's Hammer resting against right side of base (x=37..43, y=21..28)
    c.line(38, 28, 41, 22, cha[6])                # hickory handle
    c.rect(39, 20, 43, 22, kur[0])
    c.rect(40, 21, 42, 21, ibu[6])                # steel hammer head
    c.px(41, 21, gls[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-fge-enc (3x3 = 48x48, Class A)
# High-tech arcane pedestal projecting concentric glowing blue upgrade rings.
# ---------------------------------------------------------------------------
def make_fge_enc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.ellipse(24.5, 42.5, 19.0, 4.2, asp[0])

    # --- 1) Stepped Octagonal High-Tech Arcane Altar Pedestal (x=5..42, y=26..45) ---
    c.chamfer_rect(5, 37, 42, 45, 5, kur[0])
    c.chamfer_rect(6, 38, 41, 42, 4, stl[3])
    c.hline(10, 37, 38, ibu[5])                   # 3/4 lower step top
    c.hline(10, 37, 42, cwh[5])
    c.hline(9, 38, 43, kur[2])
    c.hline(14, 33, 43, gls[5])                   # base mana conduit glow

    # Upper Altar Body & 11px Deep 3/4 Rune-Emitter Top Deck (x=8..39, y=22..38)
    c.chamfer_rect(8, 22, 39, 38, 4, kur[0])
    c.chamfer_rect(9, 23, 38, 32, 3, ibu[5])
    c.chamfer_rect(11, 24, 36, 31, 2, ink[0])     # dark obsidian arcane emitter well
    # Inscribed arcane circle on altar surface
    c.ellipse_ring(23.5, 27.5, 10.5, 2.8, blu[4], steps=80)
    c.ellipse_ring(23.5, 27.5, 5.5, 1.5, gls[6], steps=48)

    # Crisp 1px Front Altar Lip (y=32) & Front Rune-Panel Elevation (y=33..37)
    c.hline(12, 35, 32, whi[6])
    c.rect(10, 33, 37, 37, kur[2])
    # Glowing vertical rune slots across altar front face
    for rx in range(14, 35, 4):
        c.vline(rx, 34, 36, gls[6] if rx in (22, 26) else blu[4])

    # 4 Corner Mana-Injector Pylons around Altar Top
    for px0, py0 in ((8, 20), (37, 20), (10, 28), (35, 28)):
        c.rect(px0, py0, px0 + 2, py0 + 5, kur[0])
        c.vline(px0 + 1, py0 + 1, py0 + 4, cwh[5])
        c.px(px0 + 1, py0 + 1, gls[6])

    # --- 2) Concentric Glowing Blue/Cyan Arcane Upgrade Rings Floating in Air (y=5..25) ---
    # Lower wide upgrade ring (y=20)
    c.ellipse_ring(23.5, 20.5, 14.0, 3.2, blu[4], steps=96)
    for rx in (10, 17, 24, 30, 37):
        c.px(rx, 22 if 15 <= rx <= 31 else 20, gls[6])

    # Middle bright cyan rune ring (y=14)
    c.ellipse_ring(23.5, 14.5, 10.5, 2.5, gls[5], steps=80)
    for rx in (13, 20, 27, 34):
        c.px(rx, 16 if 18 <= rx <= 29 else 14, whi[6])

    # Upper intense upgrade halo ring (y=9)
    c.ellipse_ring(23.5, 9.0, 6.5, 1.7, tel[5], steps=64)

    # Levitating Enchanted S-Rank Blade / Artifact Core in Vertical Energy Column (x=22..25, y=4..27)
    c.vline(23, 6, 27, gls[5])
    c.vline(24, 6, 27, blu[4])
    # Glowing blade silhouette suspended at center (y=5..21)
    c.vline(23, 5, 18, whi[6])
    c.vline(24, 6, 18, gls[6])
    c.hline(21, 26, 17, org[5])                   # golden crossguard suspended in beam
    c.vline(23, 18, 20, org[4])                   # hilt
    c.px(23, 4, whi[6])                           # apex upgrade spark

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-fge-sml (3x3 = 48x48, Class A)
# Compact enclosed industrial smelter glowing bright amber-blue inside.
# ---------------------------------------------------------------------------
def make_fge_sml() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(6, 43, 44, 45, 3, asp[0])
    c.hline(8, 42, 46, asp[1])

    # --- 1) Side Insulated Plasma Coolant Pipes (Left x=4..8, Right x=39..43, y=16..39) ---
    for px0, is_l in ((4, True), (39, False)):
        c.rect(px0, 16, px0 + 4, 39, kur[0])
        c.vline(px0 + 1, 17, 38, ibu[5] if is_l else stl[3])
        c.vline(px0 + 2, 17, 38, stl[3] if is_l else kur[2])
        # Glowing blue plasma-coolant sight-glass segments on side pipes
        c.vline(px0 + 1, 23, 27, gls[6])
        c.vline(px0 + 2, 23, 27, tel[5])

    # --- 2) Heavy Armored Octagonal Industrial Smelter Body (x=8..39, y=6..44) ---
    c.chamfer_rect(8, 6, 39, 44, 3, kur[0])

    # 8px deep 3/4 Armored Top Exhaust Dome & Manifold Cap (y=7..14)
    c.chamfer_rect(9, 7, 38, 14, 2, kur[3])
    c.chamfer_rect(11, 8, 36, 13, 2, stl[4])
    # Twin stubby top exhaust stacks with 3/4 elliptical mouths (x=14..19, x=28..33, y=2..9)
    for sx0 in (14, 28):
        c.rect(sx0, 2, sx0 + 5, 9, kur[0])
        c.rect(sx0 + 1, 3, sx0 + 4, 8, stl[3])
        c.vline(sx0 + 1, 3, 8, ibu[6])
        c.hline(sx0 + 1, sx0 + 4, 3, org[4])      # warm plasma exhaust glow inside stack
        c.hline(sx0 + 1, sx0 + 4, 4, ibu[6])

    c.hline(10, 37, 14, whi[5])                   # crisp 1px front shoulder edge
    c.hline(9, 38, 15, kur[1])                    # 1px overhang shadow

    # --- 3) Front Elevation: Armored Quartz Plasma Window + Ingot Mold Tray (y=16..43) ---
    c.rect(9, 16, 38, 42, kur[2])
    c.rect(9, 16, 12, 42, stl[4])                 # sunlit left armor rib
    c.vline(9, 16, 42, ibu[6])
    c.rect(35, 16, 38, 42, kur[1])                # shaded right armor rib

    # Thick Bolted Quartz Viewport Glowing Amber-Orange & Cyan Plasma Inside! (x=14..33, y=18..30)
    c.chamfer_rect(14, 18, 33, 30, 2, ibu[5])     # bolted steel viewport bezel
    c.chamfer_rect(16, 20, 31, 28, 1, red[2])     # furnace interior wall
    # Dual-tone plasma reaction: blazing cyan plasma arc at top + molten amber-gold mana-ore pool below!
    c.rect(17, 20, 30, 23, gls[5])                # upper cyan plasma induction arc
    c.hline(19, 28, 21, whi[6])
    c.hline(18, 29, 23, tel[5])
    c.rect(17, 24, 30, 28, org[4])                # lower molten mana-metal bath
    c.hline(18, 29, 25, org[5])
    c.hline(20, 27, 26, whi[6])                   # white-hot molten core

    # Pressure Gauge & Digital Temp Readout above/beside viewport (y=16..18)
    c.rect(14, 16, 18, 17, ink[0])
    c.hline(15, 17, 16, tel[5])
    c.rect(29, 16, 33, 17, ink[0])
    c.hline(30, 32, 16, org[5])

    # Lower Tap Spout & Glowing Ingot Mold Drawer (x=15..32, y=33..42)
    c.rect(15, 33, 32, 41, kur[1])
    c.rect(22, 31, 25, 34, stl[4])                # tap chute
    c.vline(23, 33, 36, org[5])                   # trickle of molten amber-cyan alloy
    # 3/4 Projecting Ingot Mold Bed at Base (x=17..30, y=36..41)
    c.rect(17, 36, 30, 40, stl[3])
    c.rect(19, 37, 28, 38, org[5])                # glowing cast mana-alloy ingot!
    c.hline(20, 25, 37, whi[6])
    c.hline(10, 37, 43, ibu[4])                   # heavy base flange

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-fge-wpn (4x3 = 64x48, Class A)
# Illuminated steel rack holding glowing mana-infused swords and spear.
# ---------------------------------------------------------------------------
def make_fge_wpn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(4, 44, 61, 45, asp[0])
    c.hline(6, 59, 46, asp[1])

    # --- 1) Armored Brushed-Steel Weapon Display Rack Frame (x=3..60, y=2..44) ---
    c.rect(3, 2, 60, 44, kur[0])

    # 6px deep 3/4 Top Canopy Hood with Cyan Downlight Strip (y=3..8)
    c.rect(4, 3, 59, 7, ibu[5])
    c.hline(4, 59, 3, stl[3])
    c.rect(4, 3, 11, 7, cwh[4])
    c.rect(52, 3, 59, 7, cwh[3])
    c.hline(4, 59, 8, whi[6])                     # crisp 1px front hood edge
    c.hline(4, 59, 9, kur[1])

    # Side Steel Uprights (x=4..6 and x=57..59)
    c.rect(4, 10, 6, 36, stl[4])
    c.vline(4, 10, 36, cwh[5])
    c.rect(57, 10, 59, 36, stl[2])

    # Dark Armored Slate Backplane with Top LED Wash (x=7..56, y=10..35)
    c.rect(7, 10, 56, 35, ink[0])
    c.hline(8, 55, 10, gls[6])
    c.hline(8, 55, 11, nav[2])
    # Subtle vertical bay dividers
    c.vline(23, 12, 35, nav[1])
    c.vline(40, 12, 35, nav[1])

    # === Weapon Bay 1 (Left, x=11..19): Heavy S-Rank Mana Greatsword ===
    c.px(15, 13, gls[6])                          # pommel gem
    c.vline(15, 14, 17, kur[4])                   # two-handed grip
    c.hline(12, 18, 18, org[5])                   # winged golden crossguard
    # Broad glowing cyan-edged greatsword blade (y=19..33)
    c.rect(14, 19, 16, 32, blu[4])
    c.vline(14, 19, 32, whi[6])                   # razor left highlight
    c.vline(15, 19, 33, gls[6])                   # glowing mana rune core
    c.px(15, 34, whi[6])                          # blade tip

    # === Weapon Bay 2 (Center, x=26..37): Twin Enchanted Assassin Daggers + Katana ===
    # Crimson-rune hunter katana (x=28..29, y=13..34)
    c.vline(28, 13, 16, red[4])                   # wrapped hilt
    c.hline(27, 30, 17, org[5])                   # tsuba guard
    c.vline(28, 18, 33, whi[6])
    c.vline(29, 18, 34, gls[5])
    # Twin short cyan mana daggers mounted horizontally/angled on right of center bay (x=32..38)
    for dy in (18, 26):
        c.px(32, dy, org[5])
        c.vline(33, dy - 1, dy + 1, org[4])
        c.hline(34, 38, dy, whi[6])
        c.hline(34, 37, dy + 1, tel[5])

    # === Weapon Bay 3 (Right, x=44..53): Long Radiant Mana-Crystal Battle Spear ===
    # Spear shaft (x=48, y=18..35)
    c.vline(48, 19, 35, ibu[5])
    c.vline(49, 19, 35, kur[3])
    # Glowing diamond cyan-crystal spearhead at top (y=12..19)
    c.vline(48, 12, 18, whi[6])
    c.vline(49, 13, 18, gls[6])
    c.vline(47, 15, 17, tel[5])
    c.vline(50, 15, 17, blu[4])
    c.hline(46, 51, 18, org[5])                   # golden spear collar

    # Front Magnetic Locking Rail across middle of rack (y=24)
    c.hline(7, 56, 24, stl[3])
    for lx in (15, 28, 48):
        c.px(lx - 2, 24, tel[5])                  # magnetic lock indicator LEDs

    # --- 2) Lower 3/4 Projecting Armory Drawer Base (x=4..59, y=36..43) ---
    c.rect(4, 36, 59, 38, ibu[5])                 # 3px 3/4 lower shelf top
    c.hline(4, 59, 38, whi[6])                    # crisp front lip
    c.rect(4, 39, 59, 43, kur[2])
    for dx0 in (7, 25, 43):
        c.rect(dx0, 40, dx0 + 13, 42, stl[3])
        c.hline(dx0 + 4, dx0 + 9, 41, gls[5])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-fge-arm (2x3 = 32x48, Class A)
# Armored hunter combat suit displayed on a sleek metallic stand.
# ---------------------------------------------------------------------------
def make_fge_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.5, 43.5, 11.5, 3.0, asp[0])

    # --- 1) Sleek Metallic Octagonal Display Stand Base & Pole (x=5..26, y=37..45) ---
    c.chamfer_rect(5, 38, 26, 44, 3, kur[0])
    c.chamfer_rect(6, 39, 25, 42, 2, ibu[5])      # 4px 3/4 base top plate
    c.hline(8, 23, 42, whi[6])
    c.hline(7, 24, 43, kur[2])
    c.hline(11, 20, 43, gls[6])                   # cyan base status bar

    # Central steel mannequin support post & armored greaves (y=28..39)
    c.rect(14, 28, 17, 39, kur[1])
    c.vline(15, 28, 39, ibu[5])
    # Left & Right Tactical Hunter Greaves / Armored Thigh Plates (x=9..13, x=18..22, y=27..38)
    for gx0, is_l in ((9, True), (18, False)):
        c.rect(gx0, 27, gx0 + 4, 37, kur[0])
        c.rect(gx0 + 1, 27, gx0 + 3, 36, nav[2] if is_l else nav[1])
        c.rect(gx0 + 1, 31, gx0 + 3, 33, cwh[4] if is_l else stl[4])  # titanium knee-guard
        c.px(gx0 + 2, 32, gls[6])

    # --- 2) Sculpted S-Rank Hunter Combat Armor Cuirass, Pauldrons & Helmet/Collar (y=4..27) ---
    # Tactical Armored Helmet / Visor Head on Mannequin Top (x=11..20, y=4..11)
    c.chamfer_rect(11, 4, 20, 11, 2, kur[0])
    c.rect(12, 5, 19, 7, ibu[5])                  # 3/4 helmet crown top
    c.hline(13, 18, 5, whi[5])
    c.hline(12, 19, 8, gls[6])                    # glowing cyan tactical T-visor!
    c.px(14, 8, whi[6])
    c.vline(15, 9, 10, gls[5])
    c.rect(12, 9, 14, 10, kur[3])
    c.rect(17, 9, 19, 10, kur[2])

    # Swept Layered Titanium & Navy Shoulder Pauldrons (Left x=4..11, Right x=20..27, y=11..19)
    for px0, px1, is_l in ((4, 11, True), (20, 27, False)):
        c.chamfer_rect(px0, 11, px1, 19, 2, kur[0])
        # 4px 3/4 Pauldron Top Armor Plane (y=12..15)
        c.rect(px0 + 1, 12, px1 - 1, 15, cwh[4] if is_l else stl[4])
        c.hline(px0 + 2, px1 - 2, 12, whi[6] if is_l else cwh[4])
        c.hline(px0 + 1, px1 - 1, 16, gls[6])     # glowing mana-channel seam on shoulder
        c.rect(px0 + 1, 17, px1 - 1, 18, nav[2])
        # Forearm vambraces hanging below pauldrons (y=19..25)
        vx = px0 + 1 if is_l else px1 - 3
        c.rect(vx, 19, vx + 2, 25, kur[0])
        c.vline(vx + 1, 19, 24, stl[4] if is_l else kur[3])

    # Armored Chest Cuirass with Radiant Mana-Reactor Core (x=10..21, y=12..24)
    c.rect(10, 12, 21, 24, kur[0])
    c.rect(11, 12, 20, 15, ibu[5])                # upper collar/clavicle plate
    c.rect(11, 16, 20, 23, nav[2])                # dark navy composite chestplate
    # Glowing Diamond Cyan Mana Core in Center of Chest (x=14..17, y=16..19)
    c.rect(14, 16, 17, 19, gls[5])
    c.rect(15, 17, 16, 18, whi[6])
    # Ribbed abdominal plates
    c.hline(12, 19, 21, stl[4])
    c.hline(12, 19, 23, kur[2])

    # Tactical Hunter Utility Belt with Gold Buckle & Potion Pouches (x=9..22, y=24..27)
    c.rect(9, 24, 22, 27, kur[0])
    c.rect(10, 25, 12, 26, kur[3])                # left pouch
    c.rect(14, 25, 17, 26, org[5])                # gold S-rank belt buckle
    c.rect(19, 25, 21, 26, tel[5])                # mana vial holster

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-fge-vat (3x2 = 48x32, Class B)
# Steel quenching vat filled with shimmering luminescent blue coolant.
# ---------------------------------------------------------------------------
def make_fge_vat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 45, 30, asp[0])
    c.hline(6, 44, 31, asp[1])

    # --- 1) Heavy-Walled Industrial Steel Quenching Trough (x=3..44, y=6..29) ---
    c.chamfer_rect(3, 6, 44, 29, 2, kur[0])

    # Thick 3/4 Brushed-Steel Tank Rim Framing the Coolant Bath (x=4..43, y=7..18)
    c.chamfer_rect(4, 7, 43, 18, 1, ibu[5])
    c.hline(5, 42, 7, stl[3])
    c.vline(4, 8, 17, cwh[5])

    # --- 2) Recessed Shimmering Luminescent Blue-Cyan Mana Coolant Pool (x=7..40, y=9..16) ---
    c.rect(7, 9, 40, 16, kur[1])                  # inner tank wall shadow at north edge
    c.rect(7, 10, 40, 16, blu[3])                 # deep sapphire mana coolant
    c.rect(8, 11, 39, 15, gls[5])                 # glowing cyan coolant body
    # Horizontal liquid ripple highlights & shimmering mana swirls
    c.hline(10, 18, 12, tel[5])
    c.hline(12, 16, 12, whi[6])
    c.hline(24, 35, 14, tel[5])
    c.hline(27, 31, 14, whi[6])
    c.hline(15, 23, 15, gls[6])
    # Forging tongs resting across right rim dipping hot blade tip into coolant! (x=31..42, y=5..14)
    c.line(33, 13, 41, 6, kur[2])
    c.line(34, 13, 42, 6, ibu[6])
    c.rect(31, 13, 34, 14, whi[6])                # bubbling steam ring where blade enters coolant!

    # Crisp 1px Front Steel Rim Lip (y=18) & 1px Overhang Shadow (y=19)
    c.hline(4, 43, 18, whi[6])
    c.hline(4, 43, 19, kur[1])

    # --- 3) Front Vertical Tank Elevation: Ribs, Temp Gauge & Drain Valve (y=20..28) ---
    c.rect(4, 20, 43, 27, stl[3])
    c.vline(4, 20, 27, ibu[5])
    # Vertical structural tank stiffener ribs
    for rx in (13, 24, 34):
        c.vline(rx, 20, 27, kur[2])
        c.vline(rx + 1, 20, 27, ibu[5])

    # Digital Coolant Temp Readout on Left Panel (x=6..11, y=22..25)
    c.rect(6, 22, 11, 25, kur[0])
    c.hline(7, 10, 23, tel[5])
    c.px(8, 24, whi[6])

    # Brass/Orange Coolant Drain Valve Wheel on Right Panel (x=36..40, y=22..26)
    c.rect(37, 22, 39, 25, kur[1])
    c.hline(36, 40, 23, org[5])
    c.vline(38, 22, 25, org[5])

    # Heavy Bolted Skid Feet (y=28)
    c.rect(4, 28, 11, 28, ibu[4])
    c.rect(36, 28, 43, 28, ibu[4])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-fge-grd (3x2 = 48x32, Class B)
# Workshop bench with motorized whetstone wheel and tool tray.
# ---------------------------------------------------------------------------
def make_fge_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, asp[0])

    # --- 1) Heavy Steel & Hardwood Workshop Bench Body (x=3..44, y=10..29) ---
    c.rect(3, 10, 44, 29, kur[0])

    # 8px deep 3/4 Thick Butcher-Block & Steel Worktop (y=11..18)
    c.rect(4, 11, 43, 18, wod[3])
    c.hline(4, 43, 11, dwd[3])
    c.hline(6, 26, 14, wod[4])                    # timber grain
    # Brushed-steel corner reinforcement plates on worktop
    c.rect(4, 11, 6, 18, ibu[5])
    c.rect(41, 11, 43, 18, ibu[4])

    # Crisp 1px Front Steel-Edged Bench Lip (y=19) & Shadow (y=20)
    c.hline(4, 43, 19, ibu[6])
    c.hline(4, 43, 20, kur[1])

    # Front Elevation: Left Tool Drawer + Open Lower Steel Shelf with Whetstone Blocks (y=21..28)
    c.rect(4, 21, 7, 28, stl[3])                  # left steel leg
    c.vline(4, 21, 28, ibu[5])
    c.rect(40, 21, 43, 28, stl[2])                # right steel leg
    # Under-bench drawer row (y=21..23)
    c.rect(8, 21, 22, 23, kur[3])
    c.hline(12, 18, 22, whi[5])
    c.rect(24, 21, 39, 23, kur[3])
    c.hline(29, 34, 22, whi[5])
    # Open lower storage shelf (y=24..28)
    c.rect(8, 24, 39, 26, kur[1])
    c.rect(11, 25, 17, 26, gls[4])                # spare mana-grit block
    c.rect(26, 25, 33, 26, cha[5])                # oilstone box
    c.hline(8, 39, 27, stl[3])

    # --- 2) Motorized High-Speed Mana-Whetstone Grinder on Left of Bench (x=7..23, y=3..16) ---
    # Heavy cast-steel motor housing in center (x=12..18, y=7..15)
    c.rect(11, 13, 19, 16, kur[1])                # bolted motor base
    c.rect(12, 7, 18, 13, kur[0])
    c.rect(13, 8, 17, 12, stl[4])
    c.hline(13, 17, 8, whi[5])                    # 3/4 motor top highlight
    c.px(14, 11, red[5])                          # power toggle switch
    c.px(16, 11, tel[5])                          # active green/cyan indicator

    # Left Coarse Stone Grinding Wheel + Hood (x=7..11, y=4..14)
    c.rect(7, 4, 11, 14, kur[0])
    c.rect(8, 5, 10, 8, ibu[5])                   # wheel safety guard hood
    c.rect(8, 9, 10, 13, cwh[3])                  # spinning stone wheel face
    c.vline(9, 9, 13, whi[6])

    # Right Glowing Cyan Mana-Diamond Honing Wheel + Spark Glint! (x=19..23, y=4..14)
    c.rect(19, 4, 23, 14, kur[0])
    c.rect(20, 5, 22, 8, ibu[5])
    c.rect(20, 9, 22, 13, gls[5])                 # glowing cyan mana-whetstone wheel!
    c.vline(21, 9, 13, whi[6])
    c.px(23, 12, org[5])                          # bright amber grinding spark
    c.px(24, 13, whi[6])

    # --- 3) Organized Steel Tool Tray on Right of Bench (x=26..40, y=11..17) ---
    c.rect(26, 11, 40, 17, kur[1])
    c.frame(26, 11, 40, 17, stl[4])
    # Files, rune chisels, and brass calipers laid neatly in tray
    c.vline(29, 12, 16, whi[6])                   # steel file 1
    c.px(29, 15, cha[6])
    c.vline(32, 12, 16, ibu[6])                   # rune chisel 2
    c.px(32, 15, gls[6])
    c.vline(35, 12, 16, whi[5])                   # rasp 3
    c.px(35, 15, red[4])
    c.rect(37, 13, 38, 15, org[5])                # honing oil bottle

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-fge-trm (2x3 = 32x48, Class A)
# Standing CAD console showing glowing blue weapon schematics.
# ---------------------------------------------------------------------------
def make_fge_trm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(5, 43, 28, 45, 2, asp[0])
    c.hline(7, 26, 46, asp[1])

    # --- 1) Rugged Industrial CAD Terminal Chassis (x=4..27, y=3..44) ---
    c.chamfer_rect(4, 40, 27, 44, 2, kur[0])
    c.rect(5, 41, 26, 42, stl[4])
    c.hline(5, 26, 43, kur[2])

    c.chamfer_rect(5, 3, 26, 41, 1, kur[0])

    # 6px deep 3/4 Industrial Steel Top Hood with Caution Trim (y=4..9)
    c.rect(6, 4, 25, 8, stl[4])
    c.hline(6, 25, 4, stl[3])
    c.vline(6, 4, 8, ibu[6])
    # Amber/dark forge terminal badge on brow
    for hx in range(10, 22):
        c.px(hx, 6, org[5] if hx % 3 != 0 else kur[1])
    c.hline(6, 25, 9, whi[6])                     # crisp 1px front hood lip
    c.hline(6, 25, 10, kur[1])

    # --- 2) Glowing Blue Weapon CAD Schematic Screen (x=7..24, y=11..26) ---
    c.rect(6, 11, 25, 26, stl[3])
    c.rect(8, 11, 23, 25, nav[0])
    # Blueprint grid background
    for gx in (12, 16, 20):
        c.vline(gx, 11, 25, nav[1])
    for gy in (15, 19, 23):
        c.hline(8, 23, gy, nav[1])

    # Diagonal Glowing Cyan Sword CAD Wireframe + Rune Socket Callouts!
    c.line(10, 23, 20, 13, whi[6])                # sword blade spine
    c.line(11, 23, 21, 13, gls[6])                # blade edge wireframe
    c.line(11, 19, 14, 22, org[5])                # crossguard CAD vector
    c.px(10, 23, gls[6])                          # pommel node
    # Dimension callout bars on upper-left & lower-right of CAD screen
    c.hline(9, 14, 13, tel[5])
    c.hline(9, 12, 15, gls[5])
    c.rect(18, 20, 21, 23, blu[3])                # rune socket zoom inset
    c.px(19, 21, whi[6])

    # --- 3) Projecting 5px 3/4 CAD Control Deck & Stylus Pad (x=4..27, y=27..32) ---
    c.rect(4, 27, 27, 32, kur[0])
    c.rect(5, 27, 26, 30, ibu[5])                 # 4px 3/4 control shelf plane
    # Tactile CAD keypad (left) + glowing cyan drafting tablet pad (right)
    c.rect(7, 28, 14, 29, kur[1])
    c.px(8, 28, whi[5])
    c.px(11, 28, org[5])
    c.rect(16, 28, 23, 29, gls[5])
    c.px(18, 28, whi[6])
    c.hline(5, 26, 31, whi[6])                    # crisp front deck lip
    c.hline(5, 26, 32, kur[1])

    # --- 4) Lower Industrial Server & Cooling Louver Cabinet (y=33..40) ---
    c.rect(6, 33, 25, 40, kur[2])
    c.vline(6, 33, 40, stl[4])
    for ly in (35, 37, 39):
        c.hline(9, 22, ly, kur[0])
        c.hline(9, 22, ly - 1, stl[3])
    c.px(22, 34, tel[5])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-fge-mat (3x2 = 48x32, Class C)
# Labeled reinforced crates holding monster fangs, scales, and mana dust.
# ---------------------------------------------------------------------------
def make_fge_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kin = R["kinari"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadows under crates & mana-dust canister
    c.rect(3, 27, 45, 30, asp[0])

    # --- 1) Left Open-Top Reinforced Crate Overflowing with Monster Fangs & Wyvern Scales (x=2..25, y=6..28) ---
    c.rect(2, 8, 25, 28, kur[0])
    # Crate Rim & Dark Interior Well (y=9..17)
    c.rect(3, 9, 24, 17, stl[4])                  # 3/4 steel-reinforced crate top rim
    c.rect(5, 10, 22, 16, kur[1])                 # crate interior cavity

    # Monster Byproducts inside Open Crate!
    # Left cluster: Curved Ivory S-Rank Beast Fangs jutting upward (x=6..13, y=5..15)
    for fx, top_y in ((7, 6), (10, 5), (13, 7)):
        c.vline(fx, top_y + 1, 15, kin[4])
        c.vline(fx + 1, top_y + 2, 15, kin[2])
        c.px(fx + 1, top_y, whi[6])               # sharp curved fang tip!
        c.px(fx, top_y + 1, whi[6])

    # Right cluster: Iridescent Emerald-Teal Wyvern Scales overlapping in crate (x=15..21, y=9..15)
    for sx, sy in ((15, 10), (18, 9), (20, 11), (16, 13), (19, 13)):
        c.rect(sx, sy, sx + 2, sy + 2, fol[4])
        c.px(sx, sy, fol[6])
        c.px(sx + 1, sy + 1, tel[5])

    # Crisp 1px Front Crate Rim Lip (y=17) & Ribbed Front Elevation with Bio-Rank Stencil (y=18..27)
    c.hline(3, 24, 17, ibu[6])
    c.rect(3, 18, 24, 27, kur[3])
    c.rect(3, 18, 5, 27, stl[4])                  # left steel corner bracket
    c.rect(22, 18, 24, 27, stl[3])                # right steel corner bracket
    # White & orange hazard/grade label on crate front (x=8..19, y=20..24)
    c.rect(8, 20, 19, 24, kur[1])
    c.rect(9, 21, 11, 23, org[5])                 # [A+] monster grade tag
    c.hline(13, 18, 21, whi[5])
    c.hline(13, 17, 23, gls[5])

    # --- 2) Right Sealed Reinforced Hazard Crate (x=25..41, y=13..28) ---
    c.rect(25, 13, 41, 28, kur[0])
    # 6px deep 3/4 Ribbed Steel Lid (y=14..19)
    c.rect(26, 14, 40, 19, stl[4])
    c.hline(28, 38, 16, kur[2])
    c.hline(28, 38, 17, ibu[6])
    c.hline(26, 40, 19, whi[6])                   # crisp 1px front lid edge
    # Front Crate Face with Crimson Clasp & Label (y=20..27)
    c.rect(26, 20, 40, 27, stl[2])
    c.rect(32, 20, 34, 22, red[4])                # locking latch
    c.hline(28, 38, 25, org[4])                   # caution stripe

    # --- 3) Glowing Glass Canister of Refined Cyan Mana Dust in Foreground-Right (x=38..45, y=17..29) ---
    c.rect(38, 17, 45, 29, kur[0])
    c.rect(39, 17, 44, 19, ibu[6])                # 3/4 brushed-steel screw cap
    c.hline(39, 44, 18, whi[6])
    # Glass cylinder glowing with shimmering blue-cyan mana dust
    c.rect(39, 20, 44, 27, gls[3])
    c.rect(39, 22, 44, 27, gls[6])                # settled luminous mana dust pile
    c.vline(40, 20, 26, whi[6])                   # specular glass highlight
    c.px(42, 21, whi[6])                          # floating mana spark
    c.hline(39, 44, 28, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-fge-mat2 (3x2 = 48x32, Class D, decal=true)
# Flat dark anti-static floor mat decal with glowing rune trim.
# Calm low-contrast walkable floor palette (dL <= 18.5, adj <= 2.9), zero shadow!
# ---------------------------------------------------------------------------
def make_fge_mat2() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    pav = R["pavement"]
    til = R["tile"]
    gls = R["glass"]

    # Beveled anti-static dark rubber forge floor mat (x=1..46, y=2..29)
    # Restricted to calm mid-dark tones tar[1..5] + til[2..3] + gls[2..3] (L=31..49, span ~18 dL)
    c.chamfer_rect(1, 2, 46, 29, 2, tar[1])
    c.chamfer_rect(2, 3, 45, 28, 2, tar[2])

    # Calm muted-cyan arcane rune circuit border frame (gls[3] + til[3])
    c.frame(4, 5, 43, 26, gls[3])
    c.frame(6, 7, 41, 24, tar[1])

    # Corner arcane rune glyphs etched in calm teal-blue (gls[3] / til[3])
    for cx0 in (5, 39):
        for cy0 in (6, 22):
            c.rect(cx0, cy0, cx0 + 3, cy0 + 3, til[3])
            c.px(cx0 + 1, cy0 + 1, tar[2])
            c.px(cx0 + 2, cy0 + 2, gls[3])

    # Anti-static ribbed rubber traction treads across interior field (x=8..39, y=9..22)
    for ry in range(9, 23, 3):
        c.hline(8, 39, ry, tar[3])
        c.hline(8, 39, ry + 1, tar[2])

    # Central Forging Rune Medallion Inlay (cx=23.5, cy=15.5)
    c.ellipse(23.5, 15.5, 7.5, 5.2, tar[1])
    c.ellipse_ring(23.5, 15.5, 6.8, 4.5, gls[3], steps=56)
    # Stylized anvil/rune crosshair in center
    c.hline(19, 28, 15, til[3])
    c.hline(20, 27, 16, gls[3])
    c.vline(23, 12, 19, til[3])
    c.vline(24, 12, 19, pav[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-fge-anv", 3, 2, "Class B", make_fge_anv),
    ("hg-w01-fge-enc", 3, 3, "Class A", make_fge_enc),
    ("hg-w01-fge-sml", 3, 3, "Class A", make_fge_sml),
    ("hg-w01-fge-wpn", 4, 3, "Class A", make_fge_wpn),
    ("hg-w01-fge-arm", 2, 3, "Class A", make_fge_arm),
    ("hg-w01-fge-vat", 3, 2, "Class B", make_fge_vat),
    ("hg-w01-fge-grd", 3, 2, "Class B", make_fge_grd),
    ("hg-w01-fge-trm", 2, 3, "Class A", make_fge_trm),
    ("hg-w01-fge-mat", 3, 2, "Class C", make_fge_mat),
    ("hg-w01-fge-mat2", 3, 2, "Class D (decal)", make_fge_mat2),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG01 Hunter Association & S-Rank Guild HQ - Batch hg01_b04 Artifact Forge & Upgrade Altar (4x QA | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(56, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 58, 75, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 47, 62, 255), outline=(86, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
