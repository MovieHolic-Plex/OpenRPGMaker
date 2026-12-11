#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b08.

World: hunter_gate / Slug: hg01_association_guild_hq / Batch: hg01_b08
Title: 헌터 장비점·포션·스킬북 부티크 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
            self.buf[y, x] = (0, 0, 0, 0) if col is None else col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-shp-pot (3x3 = 48x48, Class A)
# Lit boutique shelf lined with ruby health and sapphire mana potions.
# ---------------------------------------------------------------------------
def make_shp_pot() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    dwd, wod, cha = R["darkwood"], R["wood"], R["cha"]
    whi, gls, tel = R["white"], R["glass"], R["teal"]
    red, blu, nav, org, asp = R["red"], R["blue"], R["navy"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 44, 44, 46, 2, asp[0])
    c.hline(6, 42, 47, asp[1])

    # Main Luxury Darkwood & Brushed-Steel Boutique Cabinet (x=3..44, y=2..45)
    c.chamfer_rect(3, 2, 44, 45, 1, dwd[0])

    # 6px deep 3/4 Top Cornice Plane (y=3..8)
    c.rect(4, 3, 43, 7, dwd[4])
    c.hline(4, 43, 3, wod[4])
    c.vline(4, 3, 7, wod[5])
    # Brushed brass/gold crown trim & top LED strip bar
    c.hline(4, 43, 8, cha[6])
    c.hline(6, 41, 9, whi[6])  # ceiling downlight glow bar

    # Side vertical darkwood & steel pilasters (x=4..5 & x=42..43, y=9..38)
    c.rect(4, 9, 5, 38, dwd[3])
    c.vline(4, 9, 38, wod[4])
    c.rect(42, 9, 43, 38, dwd[2])

    # Illuminated Glass-Backed Boutique Interior (x=6..41, y=10..38)
    c.rect(6, 10, 41, 38, nav[0])

    # Helper to draw round ruby health potion or diamond sapphire mana potion
    def draw_ruby_flask(fx: int, fy: int) -> None:
        c.hline(fx + 1, fx + 2, fy - 5, cha[6])       # cork stopper
        c.hline(fx + 1, fx + 2, fy - 4, gls[5])       # glass neck
        c.rect(fx, fy - 3, fx + 3, fy, red[2])        # ruby body
        c.rect(fx, fy - 2, fx + 2, fy - 1, red[4])
        c.px(fx + 1, fy - 2, whi[6])                  # glass glint
        c.px(fx + 2, fy, red[1])

    def draw_mana_flask(fx: int, fy: int) -> None:
        c.hline(fx + 1, fx + 2, fy - 5, ibu[6])       # silver stopper
        c.hline(fx + 1, fx + 2, fy - 4, gls[6])       # neck
        c.rect(fx, fy - 3, fx + 3, fy, blu[2])        # sapphire body
        c.rect(fx + 1, fy - 3, fx + 2, fy, blu[4])
        c.px(fx + 1, fy - 2, whi[6])
        c.px(fx + 2, fy - 1, gls[6])

    def draw_elixir_vial(fx: int, fy: int) -> None:
        c.px(fx + 1, fy - 5, org[5])                  # gold cap
        c.rect(fx, fy - 4, fx + 2, fy, tel[2])
        c.vline(fx + 1, fy - 3, fy - 1, tel[5])
        c.px(fx + 1, fy - 3, whi[6])

    # 3 Lit Glass Display Shelves (y=18, y=27, y=36)
    for tier_idx, sy in enumerate((18, 27, 36)):
        # Backlight glow strip behind bottles
        c.hline(7, 40, sy - 7, gls[2])
        # Glass shelf edge with cyan edge-lighting
        c.hline(6, 41, sy, gls[5])
        c.hline(6, 41, sy + 1, stl[2])
        if tier_idx == 0:
            # Top Tier: Premium Ruby Health Potions
            for px_x in (8, 14, 20, 27, 34):
                draw_ruby_flask(px_x, sy - 1)
        elif tier_idx == 1:
            # Mid Tier: Sapphire Mana Potions
            for px_x in (8, 14, 21, 28, 34):
                draw_mana_flask(px_x, sy - 1)
        else:
            # Lower Tier: Alternating High-Elixirs, Ruby & Mana Flasks
            draw_ruby_flask(8, sy - 1)
            draw_elixir_vial(15, sy - 1)
            draw_mana_flask(20, sy - 1)
            draw_elixir_vial(27, sy - 1)
            draw_ruby_flask(33, sy - 1)

    # Subtle front vitrine glass reflection lines
    c.line(8, 15, 12, 11, gls[4])
    c.line(33, 33, 38, 28, gls[3])

    # Lower Darkwood Storage Drawer Plinth (y=39..45)
    c.rect(4, 39, 43, 44, dwd[2])
    c.hline(4, 43, 39, cha[5])
    c.vline(23, 40, 44, dwd[0])
    # Twin brass drawer pulls
    c.hline(12, 15, 41, cha[6])
    c.hline(32, 35, 41, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-shp-bok (3x3 = 48x48, Class A)
# Illuminated glass display holding glowing leather-bound skill tomes.
# ---------------------------------------------------------------------------
def make_shp_bok() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    dwd, wod, cha, crm = R["darkwood"], R["wood"], R["cha"], R["cream"]
    whi, gls, tel = R["white"], R["glass"], R["teal"]
    red, blu, nav, asp = R["red"], R["blue"], R["navy"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(5, 44, 43, 46, 2, asp[0])
    c.hline(7, 41, 47, asp[1])

    # --- 1) Upper 3/4 Glass Vitrine Hood (x=5..42, y=4..28) ---
    c.chamfer_rect(5, 4, 42, 28, 1, kur[0])
    # 6px deep 3/4 Glass Top Pane of Vitrine (y=5..10)
    c.rect(6, 5, 41, 9, gls[2])
    c.frame(6, 5, 41, 9, stl[4])
    c.hline(7, 40, 6, gls[4])
    c.line(10, 9, 14, 5, whi[6])
    c.hline(6, 41, 10, whi[6])  # crisp front glass top edge

    # Vitrine interior backdrop: dark navy velvet stepped risers (x=6..41, y=11..27)
    c.rect(6, 11, 41, 27, gls[0])
    c.rect(7, 21, 40, 27, nav[1])
    c.hline(7, 40, 21, nav[3])

    # Skill Tome 1 (Left, x=9..17, y=15..24): Crimson Berserker/Flame Leather Tome
    c.rect(9, 15, 17, 24, red[0])
    c.rect(10, 16, 16, 23, red[2])
    c.vline(10, 16, 23, red[4])         # leather spine
    c.hline(10, 16, 24, crm[4])         # bottom page block edge
    c.frame(11, 17, 15, 22, cha[6])     # gold leaf border
    c.px(13, 19, whi[6])                # glowing fire-skill rune core
    c.px(13, 20, cha[7])

    # Skill Tome 2 (Center Elevated Lectern, x=19..28, y=12..22): Open Sapphire Arcane Tome!
    c.rect(20, 20, 27, 24, cha[5])      # brass reading stand
    c.rect(19, 13, 28, 20, blu[1])      # open blue leather cover
    # Left & Right glowing parchment pages
    c.rect(20, 14, 23, 19, crm[5])
    c.rect(24, 14, 27, 19, crm[4])
    c.vline(23, 14, 19, crm[2])         # center spine crease
    # Glowing cyan magic skill circle & runes floating off pages!
    c.hline(21, 22, 15, blu[4])
    c.hline(21, 22, 17, gls[5])
    c.rect(25, 15, 26, 16, gls[6])
    c.px(23, 12, whi[6])
    c.px(25, 12, gls[6])

    # Skill Tome 3 (Right, x=30..38, y=15..24): Shadow-Dagger Kuro Leather Tome
    c.rect(30, 15, 38, 24, kur[0])
    c.rect(31, 16, 37, 23, kur[2])
    c.vline(31, 16, 23, stl[4])
    c.hline(31, 37, 24, crm[4])
    c.frame(32, 17, 36, 22, tel[4])
    c.vline(34, 18, 21, whi[6])         # glowing teal dagger rune

    # Vitrine side glass mullions & diagonal glass sheen
    c.vline(6, 11, 27, gls[4])
    c.vline(41, 11, 27, gls[3])
    c.line(8, 17, 13, 12, whi[6])
    c.line(34, 25, 39, 20, gls[4])

    # --- 2) Lower Security Pedestal Base (x=4..43, y=28..45) ---
    c.chamfer_rect(4, 28, 43, 45, 1, dwd[0])
    # Brass & darkwood upper molding collar (y=28..30)
    c.hline(5, 42, 28, cha[6])
    c.hline(5, 42, 29, dwd[4])
    c.hline(5, 42, 30, dwd[1])
    # Front paneled darkwood cabinet with biometric security lock (y=31..43)
    c.rect(5, 31, 42, 43, dwd[2])
    c.vline(5, 31, 43, wod[3])
    c.frame(8, 33, 21, 41, dwd[4])
    c.frame(26, 33, 39, 41, dwd[4])
    # Central glowing security badge & keyhole lock
    c.rect(22, 34, 25, 38, kur[1])
    c.rect(23, 35, 24, 36, gls[6])
    c.hline(5, 42, 44, cha[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-shp-scr (2x3 = 32x48, Class A)
# Wooden-and-steel rack holding rolled magic scrolls tied with ribbon.
# ---------------------------------------------------------------------------
def make_shp_scr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl = R["kuro"], R["steel"]
    dwd, wod, cha, crm, kin = R["darkwood"], R["wood"], R["cha"], R["cream"], R["kinari"]
    whi, gls, red, blu, tel, asp = R["white"], R["glass"], R["red"], R["blue"], R["teal"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(5, 44, 28, 46, 2, asp[0])
    c.hline(7, 26, 47, asp[1])

    # --- 1) Tall Boutique Darkwood & Steel Scroll Stand (x=4..27, y=3..45) ---
    c.chamfer_rect(4, 3, 27, 45, 1, dwd[0])

    # 3/4 Top Open Cubby Bin holding Upright Rolled Return Scrolls (y=4..14)
    c.rect(5, 4, 26, 9, dwd[3])
    c.hline(5, 26, 4, wod[4])
    c.rect(7, 5, 24, 12, dwd[1])
    # 4 upright rolled parchment scrolls sticking out of top cubby!
    for sx, rcol in [(8, red[4]), (12, blu[4]), (17, tel[4]), (21, cha[6])]:
        c.rect(sx, 3, sx + 2, 12, crm[5])
        c.vline(sx, 3, 12, crm[6])
        c.px(sx + 1, 3, dwd[2])         # spiral rolled scroll end!
        c.hline(sx, sx + 2, 8, rcol)    # colored silk ribbon band
        c.px(sx + 1, 9, whi[6])         # glowing mana wax seal

    # Front lip of top bin (y=13..14)
    c.hline(5, 26, 13, cha[6])
    c.hline(5, 26, 14, dwd[1])

    # Side brushed-steel frame rails (x=5..6 & x=25..26, y=14..38)
    c.rect(5, 14, 6, 38, stl[4])
    c.vline(5, 14, 38, stl[5])
    c.rect(25, 14, 26, 38, stl[3])

    # --- 2) Two Horizontal Tiered Racks of Rolled Buff/Teleport Scrolls (y=15..36) ---
    c.rect(7, 15, 24, 37, dwd[1])
    for sy, ribbons in [(17, [red[3], blu[4], tel[4]]), (27, [blu[4], cha[6], red[4]])]:
        # 3 Horizontal Scroll Rolls resting on rack cradle
        for idx, rcol in enumerate(ribbons):
            ry = sy + idx * 3
            c.hline(8, 23, ry, crm[5])
            c.hline(8, 23, ry + 1, kin[3])
            # Wooden scroll spindle tips on left & right ends
            c.px(8, ry, cha[6])
            c.px(23, ry, cha[5])
            # Tied ribbon & glowing rune seal in center
            c.vline(15, ry, ry + 1, rcol)
            c.vline(16, ry, ry + 1, rcol)
            c.px(15, ry, whi[6])
        c.hline(7, 24, sy + 8, stl[4])

    # --- 3) Lower Plaque & Plinth Drawer (y=38..45) ---
    c.rect(5, 38, 26, 44, dwd[3])
    c.hline(5, 26, 38, wod[5])
    # Illuminated cyan scroll boutique emblem plate
    c.rect(10, 40, 21, 42, kur[1])
    c.hline(12, 19, 41, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-shp-arm (3x3 = 48x48, Class A)
# Glass boutique display showcasing sleek black-and-blue combat gear.
# ---------------------------------------------------------------------------
def make_shp_arm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, nav, cha, asp = R["glass"], R["teal"], R["blue"], R["navy"], R["cha"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(5, 44, 44, 46, 3, asp[0])
    c.hline(8, 41, 47, asp[1])

    # --- 1) Top Brushed-Steel Light Canopy (x=5..42, y=2..9) ---
    c.chamfer_rect(5, 2, 42, 9, 2, kur[0])
    # 5px deep 3/4 canopy roof plane (y=3..7)
    c.chamfer_rect(6, 3, 41, 7, 1, stl[4])
    c.hline(7, 40, 3, stl[5])
    c.rect(14, 4, 33, 6, kur[2])
    c.hline(16, 31, 5, gls[6])
    c.hline(6, 41, 8, whi[6])   # front metal rim
    c.hline(7, 40, 9, gls[6])   # ceiling spotlight bar

    # --- 2) Glass Vitrine Enclosure (x=6..41, y=10..35) ---
    c.rect(6, 10, 41, 35, gls[0])
    c.vline(6, 10, 35, stl[4])
    c.vline(41, 10, 35, stl[3])
    # Illuminated vertical rear accent pillar inside vitrine
    c.rect(21, 10, 26, 34, nav[1])
    c.vline(23, 10, 34, gls[2])

    # Mannequin Stand Pole & Neck Collar
    c.vline(23, 12, 34, stl[4])
    c.vline(24, 12, 34, kur[2])
    c.hline(22, 25, 12, ibu[6])

    # --- Sleek Black-and-Sapphire Hunter Combat Armor Suit (y=13..31) ---
    # Sculpted Left & Right Pauldrons (Shoulder Armor x=13..18 & x=29..34, y=14..19)
    c.chamfer_rect(13, 14, 18, 19, 1, kur[0])
    c.rect(14, 15, 17, 18, blu[3])
    c.hline(14, 17, 15, blu[5])
    c.px(15, 16, whi[6])
    c.chamfer_rect(29, 14, 34, 19, 1, kur[0])
    c.rect(30, 15, 33, 18, blu[2])
    c.hline(30, 33, 15, blu[4])

    # Armored Chestplate & Abdomen Plates (x=18..29, y=14..26)
    c.chamfer_rect(17, 14, 30, 26, 1, kur[0])
    c.rect(18, 15, 29, 21, kur[2])
    c.vline(19, 15, 20, kur[4])
    # Glowing Sapphire/Cyan Mana-Core Reactor on sternum (x=22..25, y=16..18)
    c.rect(22, 16, 25, 18, blu[4])
    c.rect(23, 17, 24, 17, whi[6])
    c.hline(20, 27, 19, gls[5])
    # Segmented abdomen plates & tactical utility belt (y=22..26)
    c.rect(19, 22, 28, 24, kur[3])
    c.hline(18, 29, 25, cha[6])  # gold/brass tactical buckle belt
    c.rect(23, 25, 24, 26, whi[6])

    # Hanging Forearm Gauntlets & Combat Tassets (y=20..30)
    c.rect(14, 20, 16, 27, kur[2])
    c.vline(14, 22, 26, gls[5])
    c.rect(31, 20, 33, 27, kur[1])
    c.vline(33, 22, 26, blu[4])
    # Thigh tasset skirts
    c.rect(18, 27, 22, 31, blu[2])
    c.rect(25, 27, 29, 31, blu[1])

    # Crisp diagonal glass vitrine reflections
    c.line(8, 18, 14, 12, whi[6])
    c.line(9, 19, 15, 13, gls[5])
    c.line(33, 33, 39, 27, gls[4])

    # --- 3) Sleek Boutique Base Pedestal (x=5..42, y=35..45) ---
    c.chamfer_rect(5, 35, 42, 45, 2, kur[0])
    c.chamfer_rect(6, 36, 41, 38, 1, stl[4])
    c.hline(7, 40, 38, whi[6])
    c.rect(6, 39, 41, 44, kur[2])
    # S-Rank Gear Specification Plaque on front pedestal
    c.rect(17, 40, 30, 43, kur[0])
    c.hline(19, 24, 41, cha[6])
    c.hline(26, 28, 41, gls[6])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-shp-cnt (4x2 = 64x32, Class B)
# Sleek retail counter with glass jewelry tray and card reader.
# ---------------------------------------------------------------------------
def make_shp_cnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    dwd, wod, cha = R["darkwood"], R["wood"], R["cha"]
    cwh, whi = R["coolwhite"], R["white"]
    gls, tel, blu, red, nav, asp = R["glass"], R["teal"], R["blue"], R["red"], R["navy"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 29, 61, 30, 2, asp[0])
    c.hline(6, 59, 31, asp[1])

    # --- 1) Main Boutique Counter Body (x=2..61, y=8..29) ---
    c.chamfer_rect(2, 8, 61, 29, 1, kur[0])

    # 9px Deep 3/4 Polished Marble & Darkwood Countertop (y=9..17)
    c.rect(3, 9, 60, 17, dwd[3])
    c.hline(3, 60, 9, wod[4])
    c.rect(31, 10, 59, 16, cwh[5])  # cool-white marble checkout surface on right

    # Left Inset Illuminated Glass Artifact & Ring Showcase Tray (x=5..29, y=10..16)
    c.rect(5, 10, 29, 16, nav[0])
    c.frame(5, 10, 29, 16, cha[6])
    # Velvet slots holding enchanted rings & mana necklaces
    for rx, gem in [(8, red[4]), (12, gls[6]), (16, tel[5]), (21, cha[7]), (25, blu[5])]:
        c.rect(rx, 12, rx + 2, 14, nav[2])
        c.px(rx + 1, 12, cha[6])
        c.px(rx + 1, 13, gem)
        c.px(rx, 12, whi[6])
    # Glass cover glint
    c.line(7, 15, 11, 11, whi[6])

    # Floating Cyan Holographic POS Register Display (x=34..47, y=2..13)
    c.rect(38, 11, 43, 13, stl[4])  # chrome stand base
    c.rect(34, 2, 47, 10, gls[2])
    c.frame(34, 2, 47, 10, gls[6])
    c.hline(35, 46, 2, whi[6])
    c.rect(35, 3, 46, 9, gls[0])
    # Item appraisal bars & gold total readout on holo screen
    c.hline(36, 41, 4, gls[6])
    c.hline(36, 40, 6, tel[5])
    c.hline(36, 44, 8, cha[7])
    c.rect(43, 4, 45, 6, whi[6])

    # Hunter License NFC Card Reader Terminal on right counter (x=50..56, y=11..15)
    c.rect(50, 11, 56, 15, kur[1])
    c.rect(51, 12, 55, 13, gls[5])
    c.px(52, 14, tel[5])
    c.px(54, 14, whi[6])

    # Crisp 1px Front Counter Lip (y=17) & Overhang Shadow (y=18)
    c.hline(3, 30, 17, cha[6])
    c.hline(31, 60, 17, whi[6])
    c.hline(3, 60, 18, kur[0])

    # --- 2) Front Slatted Darkwood & Brushed-Gold Facade (y=19..28) ---
    c.rect(3, 19, 60, 27, dwd[2])
    # Vertical architectural wood slats
    for sx in range(5, 59, 3):
        c.vline(sx, 20, 26, wod[3])
        c.vline(sx + 1, 20, 26, dwd[1])
    # Central recessed illuminated boutique logo bar (x=22..41, y=21..24)
    c.rect(22, 21, 41, 24, kur[1])
    c.frame(22, 21, 41, 24, cha[6])
    c.hline(25, 38, 22, gls[6])
    c.px(31, 22, whi[6])
    c.px(32, 22, whi[6])

    # Brushed steel kickplate (y=28)
    c.hline(3, 60, 28, stl[4])
    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-shp-run (3x2 = 48x32, Class B)
# Display table holding glowing carved rune stones on dark velvet.
# ---------------------------------------------------------------------------
def make_shp_run() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd, wod, cha = R["darkwood"], R["wood"], R["cha"]
    kur, stl, whi = R["kuro"], R["steel"], R["white"]
    gls, tel, blu, nav, red, org, asp = (
        R["glass"], R["teal"], R["blue"], R["navy"], R["red"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(5, 28, 44, 30, 2, asp[0])
    c.hline(7, 42, 31, asp[1])

    # --- 1) Boutique Table Legs & Lower Display Stretcher Shelf (y=19..29) ---
    # Lower wooden stretcher shelf (x=7..40, y=23..26)
    c.rect(7, 23, 40, 26, dwd[1])
    c.hline(8, 39, 24, dwd[3])
    # Small velvet storage boxes on lower shelf
    c.rect(13, 22, 20, 24, nav[2])
    c.hline(14, 19, 22, cha[6])
    c.rect(27, 22, 34, 24, red[1])
    c.hline(28, 33, 22, cha[6])
    # 4 Sculpted Darkwood & Brass-Tipped Legs
    for lx in (4, 41):
        c.rect(lx, 19, lx + 2, 29, dwd[0])
        c.vline(lx + 1, 19, 27, wod[3])
        c.hline(lx, lx + 2, 28, cha[6])  # brass foot ferrule
    for blx in (8, 37):
        c.rect(blx, 20, blx + 1, 26, dwd[1])

    # --- 2) 13px Deep 3/4 Darkwood & Velvet Display Tabletop (x=3..44, y=6..19) ---
    c.chamfer_rect(3, 6, 44, 19, 2, dwd[0])
    # Outer darkwood & brass inlay frame (y=7..17)
    c.chamfer_rect(4, 7, 43, 17, 1, wod[3])
    c.hline(5, 42, 7, wod[5])
    c.frame(6, 8, 41, 16, cha[5])
    # Plush deep navy-indigo velvet cushion bed (x=7..40, y=9..15)
    c.rect(7, 9, 40, 15, nav[0])
    c.rect(8, 10, 39, 14, nav[1])

    # 6 Carved Glowing Rune Stones arranged in 2x3 presentation grid!
    runes = [
        (10, 9, gls[6], blu[3]),   # Frost/Mana Rune
        (21, 9, org[5], red[2]),   # Flame/Burst Rune
        (32, 9, tel[5], tel[2]),   # Wind/Haste Rune
        (11, 13, blu[5], nav[3]),  # Shield/Ward Rune
        (22, 13, whi[6], gls[4]),  # S-Rank Sovereign Rune
        (33, 13, red[4], red[1]),  # Blood/Strike Rune
    ]
    for rx, ry, glow_col, body_col in runes:
        c.rect(rx, ry, rx + 4, ry + 2, kur[2])
        c.rect(rx + 1, ry, rx + 3, ry + 2, body_col)
        c.px(rx + 2, ry + 1, glow_col)
        c.px(rx + 1, ry, whi[6] if glow_col == whi[6] else glow_col)

    # Crisp 1px front wooden table rim & apron (y=17..19)
    c.hline(5, 42, 17, cha[6])
    c.hline(4, 43, 18, dwd[2])
    c.hline(5, 42, 19, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-shp-dag (3x2 = 48x32, Class B)
# Horizontal glass counter displaying gleaming enchanted daggers.
# ---------------------------------------------------------------------------
def make_shp_dag() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, cwh = R["white"], R["coolwhite"]
    gls, tel, blu, red, cha, asp = R["glass"], R["teal"], R["blue"], R["red"], R["cha"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 29, 45, 30, 2, asp[0])
    c.hline(6, 43, 31, asp[1])

    # Main Horizontal Weapon Vitrine Counter (x=2..45, y=6..29)
    c.chamfer_rect(2, 6, 45, 29, 1, kur[0])

    # --- 1) 11px Deep 3/4 Framed Glass Top Vitrine (y=7..17) ---
    c.rect(3, 7, 44, 17, stl[4])
    c.hline(3, 44, 7, stl[5])
    # Deep crimson velvet display bed visible through top glass (x=5..42, y=8..16)
    c.rect(5, 8, 42, 16, red[0])
    c.rect(6, 9, 41, 15, red[1])

    # Dagger 1 (Left, x=7..17, y=10..14): Curved Cyan-Mana Assassin Kris
    c.line(8, 14, 10, 12, kur[2])       # dark grip
    c.px(8, 14, cha[6])                 # gold pommel
    c.line(10, 11, 11, 13, cha[6])      # crossguard
    c.line(11, 12, 16, 10, gls[6])      # glowing cyan enchanted blade
    c.line(12, 12, 16, 11, whi[6])

    # Dagger 2 (Center, x=19..29, y=11..13): Gleaming Silver Stiletto with Sapphire Gem
    c.hline(19, 21, 12, kur[3])         # wrapped hilt
    c.px(19, 12, blu[5])                # sapphire pommel
    c.vline(22, 10, 14, ibu[6])         # silver guard
    c.hline(23, 29, 12, whi[6])         # razor platinum blade
    c.hline(23, 28, 13, stl[4])

    # Dagger 3 (Right, x=31..40, y=10..14): Twin Venom-Teal Fang Dirk
    c.line(32, 14, 34, 12, d_grip := kur[1])
    c.px(32, 14, tel[5])
    c.px(34, 11, stl[5])
    c.line(35, 12, 40, 10, tel[5])
    c.px(38, 11, whi[6])

    # Top glass diagonal specular reflection & front chrome bezel (y=17)
    c.line(8, 15, 14, 9, whi[6])
    c.line(29, 15, 35, 9, gls[5])
    c.hline(3, 44, 17, whi[6])

    # --- 2) Front Glass Viewing Strip & Brushed-Steel Security Plinth (y=18..28) ---
    # Front glass strip (y=18..22) showing crimson cushion side edge & blade glints
    c.rect(3, 18, 44, 22, stl[3])
    c.rect(5, 19, 42, 21, gls[1])
    c.hline(6, 41, 21, red[2])
    c.hline(12, 16, 20, gls[6])
    c.hline(23, 28, 20, whi[6])
    c.hline(35, 39, 20, tel[5])

    # Brushed-steel security cabinet base (y=23..28)
    c.rect(3, 23, 44, 27, stl[3])
    c.hline(3, 44, 23, ibu[6])
    c.vline(24, 24, 27, kur[1])
    c.rect(21, 25, 22, 26, gls[6])  # electronic showcase lock
    c.hline(3, 44, 28, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-shp-bag (2x3 = 32x48, Class A)
# Retail stand displaying tactical hunter backpacks and grappling hooks.
# ---------------------------------------------------------------------------
def make_shp_bag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    mos, cha, crm = R["moss"], R["cha"], R["cream"]
    whi, gls, blu, org, asp = R["white"], R["glass"], R["blue"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 44, 29, 46, 2, asp[0])
    c.hline(6, 27, 47, asp[1])

    # --- 1) Modular Steel Retail Pegboard Stand (x=3..28, y=3..45) ---
    c.chamfer_rect(3, 3, 28, 45, 1, kur[0])
    # 5px deep 3/4 Top Header Canopy & Brand Strip (y=4..8)
    c.rect(4, 4, 27, 7, kur[3])
    c.hline(4, 27, 4, stl[4])
    c.hline(7, 24, 6, gls[6])  # cyan "RAID GEAR" LED bar
    c.hline(4, 27, 8, ibu[6])

    # Pegboard Backdrop (x=5..26, y=9..41)
    c.rect(5, 9, 26, 41, stl[1])
    for py in range(11, 22, 3):
        for px_x in range(7, 25, 3):
            c.px(px_x, py, kur[0])

    # --- 2) Upper Pegboard: Grappling Hook, Coiled Rope & Carabiners (y=10..21) ---
    # Coiled tactical climbing rope (x=7..14, y=11..18)
    c.ellipse(10.5, 14.5, 3.5, 3.5, cha[5])
    c.ellipse(10.5, 14.5, 1.6, 1.6, stl[1])
    c.hline(9, 12, 11, cha[7])
    c.hline(9, 12, 14, org[4])  # keeper strap

    # 3-Prong Brushed-Steel Grappling Hook & Chain (x=17..24, y=10..19)
    c.vline(20, 11, 17, ibu[6])
    c.px(20, 10, whi[6])        # top shackle ring
    # Left, Right & Center grappling claws
    c.line(20, 16, 17, 14, stl[5])
    c.px(17, 13, whi[6])
    c.line(20, 16, 23, 14, stl[5])
    c.px(23, 13, whi[6])
    c.px(20, 18, whi[6])

    # Mid Display Shelf (y=21..22)
    c.hline(5, 26, 21, ibu[6])
    c.hline(5, 26, 22, kur[1])

    # --- 3) Lower Shelf: Twin Tactical Hunter Raid Backpacks (y=23..40) ---
    # Left Pack (x=6..15, y=24..39): Olive-Moss Expedition Rucksack + Bedroll
    c.rect(7, 23, 14, 25, cha[6])       # top strapped bedroll!
    c.hline(7, 14, 23, crm[4])
    c.chamfer_rect(6, 26, 15, 39, 1, mos[0])
    c.rect(7, 26, 14, 38, mos[2])
    c.hline(7, 14, 27, mos[4])          # 3/4 top flap of pack
    c.rect(8, 32, 13, 37, mos[3])       # front MOLLE pocket
    c.vline(9, 28, 37, kur[1])          # left buckle strap
    c.vline(12, 28, 37, kur[1])         # right buckle strap
    c.px(9, 31, ibu[6])
    c.px(12, 31, ibu[6])
    c.vline(15, 32, 36, gls[6])         # side mana-potion holster!

    # Right Pack (x=17..25, y=25..39): Matte-Kuro & Sapphire Assault Pack
    c.chamfer_rect(17, 25, 25, 39, 1, kur[0])
    c.rect(18, 26, 24, 38, kur[2])
    c.hline(18, 24, 26, stl[4])         # 3/4 top lid
    c.rect(19, 28, 23, 30, blu[4])      # sapphire hunter rank patch
    c.rect(19, 32, 23, 37, kur[3])
    c.hline(19, 23, 34, gls[5])         # reflective cyan strip

    # Base Deck Plinth (y=41..44)
    c.rect(4, 41, 27, 44, stl[3])
    c.hline(4, 27, 41, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-shp-sgn (2x3 = 32x48, Class A)
# Sleek A-frame sidewalk sign with glowing cyan sword-and-potion icon.
# ---------------------------------------------------------------------------
def make_shp_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, tel = R["white"], R["glass"], R["teal"]
    red, cha, asp = R["red"], R["cha"], R["asphalt"]

    # Ground contact shadow under front & rear A-frame legs
    c.chamfer_rect(5, 42, 28, 46, 2, asp[0])

    # --- 1) Rear Angled Support Struts of 3/4 A-Frame (x=22..26, y=8..42) ---
    c.line(21, 7, 26, 41, kur[0])
    c.line(22, 8, 25, 41, stl[3])
    # Side folding spreader hinge bar connecting front & back legs (y=28)
    c.hline(21, 24, 28, ibu[5])

    # --- 2) Front Brushed-Steel & Kuro A-Frame Display Board (x=5..23, y=5..44) ---
    c.chamfer_rect(5, 5, 23, 41, 1, kur[0])
    # 3px deep 3/4 Top Hinge Crown Bar (y=5..7)
    c.rect(6, 5, 22, 7, ibu[6])
    c.hline(6, 22, 5, whi[6])
    # Brushed-steel side & bottom frame bezels
    c.rect(6, 8, 22, 40, stl[3])
    c.vline(6, 8, 40, stl[5])

    # Front Legs extending below board (y=41..44)
    c.rect(6, 41, 8, 44, kur[1])
    c.px(6, 41, stl[4])
    c.rect(20, 41, 22, 44, kur[1])

    # --- 3) Illuminated Dark-Glass Neon Sign Face (x=8..20, y=9..38) ---
    c.rect(8, 9, 20, 38, gls[0])
    c.frame(8, 9, 20, 38, gls[4])

    # Top neon header bar ("SHOP")
    c.hline(10, 18, 11, tel[5])
    c.px(11, 11, whi[6])
    c.px(14, 11, whi[6])
    c.px(17, 11, whi[6])

    # Glowing Cyan Diagonal Sword Icon (x=10..18, y=15..25)
    c.line(10, 24, 12, 22, cha[6])      # gold hilt
    c.line(11, 20, 13, 22, cha[7])      # crossguard
    c.line(12, 21, 18, 15, gls[6])      # glowing cyan blade
    c.line(13, 21, 18, 16, whi[6])

    # Glowing Ruby Potion Flask Icon overlapping lower-right (x=14..18, y=22..28)
    c.hline(16, 17, 22, cha[6])         # cork
    c.hline(16, 17, 23, gls[6])         # neck
    c.rect(15, 24, 18, 27, red[3])      # ruby potion belly
    c.rect(15, 25, 17, 26, red[5])
    c.px(16, 25, whi[6])

    # Neat Neon Menu / Price Bars at bottom of sign (y=31..35)
    c.hline(10, 15, 31, gls[5])
    c.hline(17, 18, 31, cha[7])
    c.hline(10, 14, 33, tel[5])
    c.hline(17, 18, 33, cha[7])
    c.hline(10, 16, 35, gls[5])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-shp-mat (3x2 = 48x32, Class D, decal=true)
# Flat dark boutique entry rug decal with neat metallic border.
# ---------------------------------------------------------------------------
def make_shp_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    til, tar, lan, cha = R["tile"], R["tarmac"], R["lane"], R["cha"]

    # Low-contrast calm boutique rug decal (x=2..45, y=5..26)
    c.chamfer_rect(2, 5, 45, 26, 1, tar[0])
    # Brushed metallic outer frame (`lane[2..3]`)
    c.rect(3, 6, 44, 25, lan[3])
    c.hline(3, 44, 25, lan[1])
    # Deep calm slate-navy woven pile (`tile[0..2]`)
    c.rect(5, 8, 42, 23, til[1])
    # Subtle muted brass inner hairline frame (`cha[4]`)
    c.frame(7, 10, 40, 21, cha[4])
    # Subtle woven pile texture (2px calm runs)
    for y in range(11, 21, 2):
        for x in range(9, 39, 4):
            c.hline(x, x + 1, y, til[2] if ((x + y) // 2) % 2 == 0 else til[0])

    # Central calm boutique diamond crest
    c.hline(22, 25, 15, cha[5])
    c.hline(22, 25, 16, cha[5])
    c.px(23, 14, lan[4])
    c.px(24, 14, lan[4])
    c.px(23, 17, lan[3])
    c.px(24, 17, lan[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-shp-pot", 3, 3, "Class A", make_shp_pot),
    ("hg-w01-shp-bok", 3, 3, "Class A", make_shp_bok),
    ("hg-w01-shp-scr", 2, 3, "Class A", make_shp_scr),
    ("hg-w01-shp-arm", 3, 3, "Class A", make_shp_arm),
    ("hg-w01-shp-cnt", 4, 2, "Class B", make_shp_cnt),
    ("hg-w01-shp-run", 3, 2, "Class B", make_shp_run),
    ("hg-w01-shp-dag", 3, 2, "Class B", make_shp_dag),
    ("hg-w01-shp-bag", 2, 3, "Class A", make_shp_bag),
    ("hg-w01-shp-sgn", 2, 3, "Class A", make_shp_sgn),
    ("hg-w01-shp-mat", 3, 2, "Class D (decal)", make_shp_mat),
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
    cols, rows = 5, 2
    cell_w, cell_h = 300, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG01 Hunter Association & Guild HQ - Batch hg01_b08 Hunter Potion & Skillbook Boutique (4x QA + 1x | hunter-gate.json)",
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
        stage_y = y0 + 10 + (260 - sp4.height) // 2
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
