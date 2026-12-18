#!/usr/bin/env python3
"""1-Pass object-gen-v2 pixel art generator for Modern Objects 2000 — Batch c17_b10.

Category: c17_salon_studio / c17_b10 (악기점·서점공방·열쇠·시계수리·생활서비스 10종)
Palette: strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Strict binary-alpha, locked-palette pixel canvas."""

    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px_access[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px_access[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px_access[x, y] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def checker(self, x0: int, y0: int, x1: int, y1: int, c0: RGBA, c1: RGBA, phase: int = 0) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px_access[x, y] = c0 if ((x + y + phase) & 1) == 0 else c1

    def wood_grain_h(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        base: RGBA,
        light: RGBA,
        dark: RGBA,
        seed: int = 0,
    ) -> None:
        self.rect(x0, y0, x1, y1, base)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                v = ((x * 7 + y * 19 + seed * 13) % 17)
                if v in (0, 1):
                    self.px(x, y, light)
                elif v == 8:
                    self.px(x, y, dark)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Top-left light -> opaque bottom-right ground contact shadow."""
        sh_outer = R["asphalt"][1]
        sh_core = R["asphalt"][0]
        self.rect(x0 + 1, y0, x1, y1, sh_outer)
        self.rect(x0 + 2, y0, x1 - 1, y1 - 1 if y1 > y0 else y1, sh_core)
        # Soften extreme corners
        self.px(x0 + 1, y1, CLEAR)
        self.px(x1, y0, sh_outer)

    def save(self, stem: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{stem}.png"
        self.im.save(out)
        return out


# ==============================================================================
# 1. mo2k-c17-watchmaker-desk (3x2 = 48x32, Form-Class A)
# High-rimmed wooden watchmaker's repair bench with articulated task lamp,
# green bench mat, tiny screwdriver carousel, and watch movement
# ==============================================================================
def gen_watchmaker_desk() -> Path:
    c = Canvas(3, 2)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    md = R["midori"]
    gn = R["green"]
    cr = R["cream"]
    cw = R["coolwhite"]
    gl = R["glass"]
    sl = R["soil"]

    # Ground contact shadow (offset bottom-right)
    c.ground_shadow(3, 28, 46, 30)

    # Outer desk silhouette (strictly vertical left/right walls x=2..44)
    c.rect(2, 6, 44, 29, dw[1])

    # High 3-sided wooden watchmaker gallery rim (keeps tiny watch gears from rolling off)
    # Back gallery rail y=6..8
    c.hline(3, 43, 6, dw[1])
    c.hline(3, 43, 7, cd[5])
    c.hline(4, 42, 8, wd[2])
    # Left & right raised side rims (x=2..4 and x=42..44, y=7..18)
    c.rect(3, 7, 4, 18, cd[4])
    c.vline(4, 8, 17, wd[2])
    c.rect(42, 7, 43, 18, cd[3])
    c.vline(42, 8, 17, wd[2])

    # Deep Class A 3/4 wooden tabletop (y=9..17 -> 9px flat inner top + 2px back rail = 11px top depth!)
    c.wood_grain_h(4, 9, 41, 17, cd[3], cd[4], wd[4], seed=3)
    # Subtle warm lamp pool on tabletop left-center
    c.wood_grain_h(8, 9, 28, 16, cd[4], cd[5], cd[3], seed=7)

    # Crisp 1px front bevel edge (y=18) + 1px under-lip eave shadow (y=19)
    c.hline(3, 43, 18, cd[5])
    c.hline(4, 18, 18, cd[6])
    # Jeweler's subtle bench-pin mount at center front edge (x=21..25)
    c.hline(19, 27, 18, cd[4])
    c.hline(3, 43, 19, dw[1])

    # Front elevation (y=20..29): Left & right 4-drawer banks + center leather catch-apron bay
    # Left drawer bank (x=3..16, y=20..28)
    c.rect(3, 20, 16, 28, wd[3])
    for dy in (20, 22, 24, 26):
        c.hline(4, 15, dy, wd[4])
        c.hline(4, 15, dy + 1, wd[2])
        c.px(9, dy, yl[4])
        c.px(10, dy, yl[3])
    c.vline(16, 20, 28, dw[1])

    # Right drawer bank (x=30..43, y=20..28)
    c.rect(30, 20, 43, 28, wd[3])
    for dy in (20, 22, 24, 26):
        c.hline(31, 42, dy, wd[4])
        c.hline(31, 42, dy + 1, wd[2])
        c.px(36, dy, yl[4])
        c.px(37, dy, yl[3])
    c.vline(30, 20, 28, dw[1])

    # Center kneehole + traditional watchmaker's leather catch hammock (x=17..29, y=20..28)
    c.rect(17, 20, 29, 28, dw[0])
    c.rect(18, 26, 28, 27, dw[2])  # rear stretcher bar
    # Curved brown leather catch-tray slung under center
    c.hline(18, 28, 20, sl[2])
    c.hline(18, 28, 21, sl[3])
    c.hline(19, 27, 22, sl[2])
    c.hline(20, 26, 23, sl[1])
    c.hline(21, 25, 24, dw[2])
    # Wooden V-notch bench pin jutting at x=22..24, y=18..20
    c.rect(22, 18, 24, 19, cd[5])
    c.px(23, 20, wd[3])
    # Recessed floor shadow under kneehole bay
    c.rect(17, 28, 29, 28, R["asphalt"][0])
    c.rect(17, 29, 29, 29, R["asphalt"][1])

    # --- Props on Tabletop ---
    # 1) Green Watchmaker's Self-Healing Bench Mat (x=12..32, y=10..16)
    c.rect(12, 10, 32, 16, gn[1])
    c.rect(13, 10, 31, 15, gn[2])
    c.hline(13, 31, 10, md[4])
    c.vline(13, 10, 15, md[4])
    # Tiny measurement ruled ticks along mat bottom
    for mx in range(15, 31, 3):
        c.px(mx, 15, gn[4])

    # 2) Open Brass Mechanical Watch Movement in movement holder + Case & Strap
    # White nylon movement holder ring (x=20..25, y=11..14)
    c.rect(20, 11, 25, 14, cw[4])
    c.rect(21, 11, 24, 13, yl[3])  # brass movement plate
    c.px(22, 12, yl[5])            # balance wheel glint
    c.px(24, 12, yl[4])            # mainspring barrel
    c.px(23, 13, R["red"][3])      # tiny synthetic ruby jewel bearing!
    # Watch steel case + brown leather strap beside it (x=14..18, y=11..14)
    c.vline(15, 11, 14, R["cha"][2])
    c.rect(14, 12, 17, 13, st[5])
    c.px(15, 12, gl[6])
    c.px(18, 12, yl[4])  # crown
    # Fine steel tweezers & black eye loupe (x=27..30, y=12..15)
    c.line(27, 11, 28, 13, st[5])
    c.rect(29, 13, 30, 14, kr[1])
    c.px(29, 13, gl[5])  # loupe lens reflection

    # 3) Rotating Precision Screwdriver Carousel (x=34..39, y=8..14)
    c.rect(34, 12, 39, 14, st[2])
    c.hline(35, 38, 12, yl[3])
    c.hline(35, 38, 13, yl[4])
    # Upright micro-screwdrivers with color-coded tops
    c.vline(35, 9, 11, st[4])
    c.px(35, 8, R["red"][4])
    c.vline(36, 8, 11, st[5])
    c.px(36, 7, R["blue"][4])
    c.vline(37, 8, 11, st[4])
    c.px(37, 7, yl[5])
    c.vline(38, 9, 11, st[5])
    c.px(38, 8, gn[4])

    # 4) Clear Dust-Dome Parts Box (x=34..40, y=15..17)
    c.rect(34, 15, 40, 16, gl[5])
    c.hline(35, 39, 15, R["white"][6])
    c.px(36, 16, yl[4])
    c.px(38, 16, st[5])

    # 5) Articulated Watchmaker's Bench Task Lamp (back-left, x=4..16, y=1..11)
    # Clamp base on back-left rim
    c.rect(5, 6, 7, 9, kr[2])
    c.px(6, 7, st[4])
    # Lower arm slanting up-left & upper arm reaching right
    c.line(5, 6, 4, 3, st[4])
    c.line(6, 6, 5, 3, st[2])
    c.px(4, 3, yl[4])  # brass elbow joint
    c.line(5, 3, 10, 1, st[5])
    c.line(5, 4, 10, 2, st[3])
    # Wide precision fluorescent/LED shade hood (x=9..17, y=2..5)
    c.rect(9, 2, 16, 3, kr[3])
    c.hline(10, 15, 2, st[4])
    c.rect(8, 4, 17, 4, kr[2])
    c.hline(9, 16, 5, cr[6])  # bright warm LED tube underside
    c.hline(10, 15, 5, yl[5])

    return c.save("mo2k-c17-watchmaker-desk")


# ==============================================================================
# 2. mo2k-c17-key-cutter-booth (3x2 = 48x32, Form-Class A)
# Locksmith counter with mechanical brass key-duplicating machine in front of
# a dense pegboard glittering with rows of silver and gold blank keys
# ==============================================================================
def gen_key_cutter_booth() -> Path:
    c = Canvas(3, 2)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    nv = R["navy"]
    tl = R["tile"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    cw = R["coolwhite"]
    cc = R["concrete"]
    rd = R["red"]
    og = R["orange"]

    # Ground contact shadow
    c.ground_shadow(3, 28, 46, 30)

    # --- Upper Back Key-Blank Pegboard Cabinet (x=4..43, y=1..14) ---
    # Class A 4px 3/4 top cap (y=1..4) + 1px front lip (y=5)
    c.rect(4, 1, 43, 14, dw[1])
    c.wood_grain_h(5, 2, 42, 4, wd[4], cd[4], wd[3], seed=2)
    c.hline(4, 43, 5, cd[5])
    # Left & right wooden cabinet side stiles
    c.rect(4, 6, 5, 14, wd[3])
    c.rect(42, 6, 43, 14, wd[3])
    # Dark slate-navy pegboard interior (x=6..41, y=6..14)
    c.rect(6, 6, 41, 14, nv[0])
    c.checker(6, 6, 41, 14, nv[0], kr[1], phase=1)

    # Small red/yellow Korean "열쇠" badge at top-left of board (x=7..12, y=6..8)
    c.rect(7, 6, 12, 8, rd[3])
    c.px(8, 7, yl[5])
    c.px(10, 7, R["white"][6])
    c.px(11, 7, yl[5])

    # Dense glittering rows of hanging gold & silver key blanks!
    # Row 1 (y=7..10) & Row 2 (y=11..14)
    key_cols_r1 = [
        (14, "gold"), (17, "silver"), (20, "gold"), (23, "silver"),
        (26, "silver"), (29, "gold"), (32, "blue"), (35, "silver"), (38, "gold"), (40, "silver"),
    ]
    for kx, kind in key_cols_r1:
        if kind == "gold":
            head, hi, blade = yl[3], yl[5], yl[4]
        elif kind == "blue":
            head, hi, blade = R["blue"][3], R["blue"][5], cw[4]
        else:
            head, hi, blade = st[4], cw[5], st[5]
        # Key bow (2x2 head) + vertical hanging blade (2px)
        c.rect(kx, 7, kx + 1, 8, head)
        c.px(kx, 7, hi)
        c.px(kx, 9, blade)
        c.px(kx + 1, 10, head)

    key_cols_r2 = [
        (7, "silver"), (10, "gold"), (13, "silver"), (16, "gold"), (19, "red"),
        (22, "gold"), (25, "silver"), (28, "gold"), (31, "silver"), (34, "gold"), (37, "silver"), (40, "gold"),
    ]
    for kx, kind in key_cols_r2:
        if kind == "gold":
            head, hi, blade = yl[3], yl[5], yl[4]
        elif kind == "red":
            head, hi, blade = rd[3], rd[5], st[5]
        else:
            head, hi, blade = st[4], cw[5], st[5]
        c.rect(kx, 11, kx + 1, 12, head)
        c.px(kx, 11, hi)
        c.px(kx, 13, blade)

    # --- Lower Forward-Projecting Class A Locksmith Work Counter (x=2..45, y=14..29) ---
    c.rect(2, 14, 45, 29, kr[0])
    # Deep 7px 3/4 flat industrial steel-laminate countertop (y=14..20)
    c.rect(3, 14, 44, 20, cc[4])
    c.hline(3, 44, 14, cc[3])
    c.rect(4, 15, 43, 19, cc[5])
    # Dark rubber work mat under key machine (x=7..28, y=15..19)
    c.rect(7, 15, 28, 19, kr[2])
    c.hline(7, 28, 15, kr[3])
    # Small brass pin-oil can & wire brush on far-left counter corner (x=4..6, y=13..18)
    c.rect(4, 15, 5, 18, yl[3])
    c.px(4, 15, yl[5])
    c.px(5, 14, st[5])
    c.px(5, 13, rd[4])

    # Crisp 1px front bevel (y=21) + 1px overhang shadow (y=22)
    c.hline(2, 45, 21, cc[6])
    c.hline(3, 44, 22, kr[1])

    # Front shop cabinet facade (x=3..44, y=23..28) — classic Korean blue-steel locksmith booth
    c.rect(3, 23, 44, 28, tl[1])
    # Left display sign panel (x=4..24, y=23..28) with golden key icon
    c.rect(4, 23, 24, 28, nv[2])
    c.frame(4, 23, 24, 28, tl[3])
    # Iconic pixel golden key emblem on front counter sign (x=8..20, y=25..27)
    c.rect(8, 24, 11, 27, yl[4])
    c.rect(9, 25, 10, 26, nv[2])  # key bow hole
    c.px(8, 24, yl[5])
    c.hline(12, 19, 25, yl[5])     # key shaft
    c.px(17, 26, yl[4])            # key teeth
    c.px(19, 26, yl[4])
    # Right steel drawers (x=26..43, y=23..28)
    c.rect(26, 23, 43, 28, tl[2])
    c.hline(26, 43, 25, tl[0])
    c.hline(27, 42, 23, tl[4])
    c.hline(27, 42, 26, tl[3])
    c.hline(33, 36, 24, cw[5])  # drawer pull 1
    c.hline(33, 36, 27, cw[5])  # drawer pull 2

    # --- Mechanical Brass Key-Duplicating Machine on Counter (x=8..27, y=10..19) ---
    # Heavy cast-iron machine bed (x=9..25, y=15..18)
    c.rect(9, 15, 25, 18, tl[2])
    c.hline(9, 25, 15, tl[4])
    c.hline(9, 25, 18, tl[0])
    # Red power switch & brass filings glint on bed
    c.px(10, 17, rd[4])
    c.px(16, 18, yl[5])
    c.px(17, 17, yl[4])
    # Left brass clamp jaw + gold master key (x=10..14, y=12..15)
    c.rect(10, 12, 13, 15, yl[3])
    c.hline(10, 13, 12, yl[5])
    c.px(9, 13, yl[5])   # master key bow sticking out left
    c.px(14, 13, st[4])  # tracer guide pin
    # Center motorized cutter spindle & amber spark shield (x=15..18, y=10..15)
    c.rect(15, 10, 18, 14, kr[2])
    c.rect(15, 10, 18, 11, og[4])  # orange safety hood cap
    c.px(16, 10, yl[5])
    c.vline(16, 12, 14, cw[5])     # gleaming rotary cutter disc
    c.vline(17, 12, 14, st[4])
    # Right brass clamp jaw + silver blank key (x=19..23, y=12..15)
    c.rect(19, 12, 22, 15, yl[3])
    c.hline(19, 22, 12, yl[5])
    c.px(23, 13, cw[5])  # silver key bow sticking out right
    # Right manual feed hand-wheel (x=25..27, y=12..16)
    c.vline(25, 14, 15, st[4])
    c.vline(26, 12, 16, kr[1])
    c.px(26, 12, st[5])
    c.px(27, 14, yl[4])

    # --- Right Counter Props: Heavy Brass Padlock, Caliper & Key-Tag Tray ---
    # Brass padlock (x=30..33, y=14..18)
    c.hline(31, 32, 14, st[5])
    c.px(30, 15, st[4])
    c.px(33, 15, st[5])
    c.rect(30, 16, 33, 18, yl[4])
    c.hline(30, 33, 16, yl[5])
    c.px(31, 17, dw[1])  # keyhole
    # Steel vernier caliper / file (x=35..36, y=15..19)
    c.vline(35, 15, 19, st[5])
    c.px(36, 16, st[4])
    # Red key-tag & stamp tray (x=38..43, y=15..18)
    c.rect(38, 15, 43, 18, rd[2])
    c.rect(39, 16, 42, 17, rd[4])
    c.px(39, 16, yl[5])
    c.px(41, 16, cw[5])
    c.px(40, 17, R["blue"][4])

    return c.save("mo2k-c17-key-cutter-booth")


# ==============================================================================
# 3. mo2k-c17-phone-repair-bn (3x2 = 48x32, Form-Class A)
# Electronics repair bench with ESD blue silicone mat, binocular soldering
# microscope, hot-air rework station, and opened smartphone
# ==============================================================================
def gen_phone_repair_bn() -> Path:
    c = Canvas(3, 2)
    st = R["steel"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    gl = R["glass"]
    gn = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # Ground contact shadow
    c.ground_shadow(3, 28, 46, 30)

    # --- Class A Technical ESD Workbench (x=2..45, y=9..29) ---
    # 10px deep 3/4 rectangular ESD tabletop (y=9..18)
    c.rect(2, 9, 45, 18, kr[1])
    c.rect(3, 9, 44, 18, cw[3])
    c.rect(3, 10, 44, 17, cw[4])
    c.hline(3, 44, 9, st[3])  # back dark conductive trim

    # Crisp 1px front bevel (y=19) + 1px under-lip shadow (y=20)
    c.hline(2, 45, 19, cw[5])
    c.hline(3, 25, 19, wh[6])
    c.hline(2, 45, 20, kr[1])

    # Lower structure (y=21..29): Left open ESD leg & power bay + Right 3-drawer steel cabinet
    # Left heavy steel frame legs (x=3..5, y=21..29)
    c.rect(3, 21, 5, 29, kr[1])
    c.vline(4, 21, 28, st[3])
    # Kneehole recessed under-desk shelf/crossbar (x=6..27, y=21..26)
    c.rect(6, 21, 27, 23, kr[0])
    c.hline(6, 27, 24, st[2])
    c.hline(6, 27, 25, kr[1])
    # Under-desk power strip + coiled yellow ESD wrist-strap cord
    c.rect(9, 22, 18, 23, cw[3])
    c.px(10, 22, rd[4])
    c.px(13, 22, kr[1])
    c.px(15, 22, kr[1])
    c.px(7, 21, yl[4])
    c.px(8, 22, yl[4])
    c.px(7, 23, yl[3])

    # Right 3-drawer steel tool cabinet (x=28..44, y=21..29)
    c.rect(28, 21, 44, 29, kr[1])
    c.rect(29, 21, 43, 28, st[3])
    for dy in (21, 24, 27):
        c.hline(29, 43, dy, st[4])
        if dy < 27:
            c.hline(29, 43, dy + 2, kr[1])
        c.hline(34, 38, dy + 1, cw[5])
    # Yellow ESD static warning badge on top drawer
    c.rect(30, 21, 31, 22, yl[4])
    c.px(30, 22, kr[1])

    # --- Benchtop Equipment ---
    # 1) Blue ESD Silicone Repair Mat (x=13..36, y=10..17)
    c.rect(13, 10, 36, 17, bl[2])
    c.rect(14, 11, 35, 16, bl[3])
    # Top molded screw/IC organizer compartments along y=10..11
    for sx in range(14, 35, 3):
        c.rect(sx, 10, sx + 1, 11, bl[4])
        if sx % 2 == 0:
            c.px(sx, 10, cw[5])  # tiny sorted screw glint
    c.hline(14, 35, 17, bl[1])

    # 2) Hot-Air Rework & Soldering Station (left, x=4..12, y=5..16)
    # 3/4 top face of station (y=5..7)
    c.rect(4, 5, 11, 15, kr[0])
    c.rect(5, 5, 10, 7, kr[3])
    c.hline(5, 10, 8, st[4])
    # Front control face (y=9..15)
    c.rect(5, 9, 10, 14, kr[2])
    # Glowing red 7-seg temp display ("380") + green air LED
    c.rect(6, 9, 9, 10, kr[0])
    c.px(6, 9, rd[4])
    c.px(7, 9, rd[5])
    c.px(8, 9, rd[4])
    c.px(9, 10, gn[4])
    # Two rotary knobs + cord
    c.px(6, 12, st[5])
    c.px(9, 12, yl[4])
    c.px(6, 14, og[4])
    # Docked hot-air wand on right side cradle (x=11..12, y=8..14)
    c.vline(11, 9, 13, kr[2])
    c.vline(11, 7, 8, st[5])  # stainless nozzle pointing up
    c.px(12, 14, kr[1])       # hose loop

    # 3) Stereo Binocular Soldering Microscope (x=14..23, y=1..15)
    # Base plate on ESD mat with green motherboard PCB underneath objective
    c.rect(15, 13, 22, 15, cw[4])
    c.hline(15, 22, 15, st[2])
    c.rect(17, 13, 21, 14, gn[2])  # PCB under inspection
    c.px(18, 13, yl[4])
    c.px(20, 14, gn[4])
    # Vertical chrome pillar column (x=16..17, y=5..12)
    c.vline(16, 5, 12, st[5])
    c.vline(17, 5, 12, st[3])
    # White stereo zoom microscope head (x=16..22, y=4..9)
    c.rect(16, 4, 22, 8, wh[5])
    c.hline(16, 22, 4, wh[6])
    c.rect(17, 8, 21, 9, kr[2])     # dark objective turret
    c.hline(17, 21, 10, wh[6])      # bright LED ring-light halo!
    c.px(22, 6, kr[2])              # zoom adjustment knob
    # Angled twin black binocular eyepieces (y=1..4)
    c.hline(17, 21, 4, kr[2])
    c.rect(17, 2, 18, 3, kr[1])
    c.rect(20, 2, 21, 3, kr[1])
    c.px(16, 1, kr[1])
    c.px(17, 1, gl[5])              # left ocular lens reflection
    c.px(21, 1, kr[1])
    c.px(22, 1, gl[5])              # right ocular lens reflection

    # 4) Opened Smartphone Under Repair on Mat (x=25..34, y=11..16)
    # Left open phone housing (battery + green logic board + gold flex cable)
    c.rect(25, 11, 29, 16, kr[1])
    c.rect(26, 12, 27, 15, kr[2])   # black Li-ion pouch battery
    c.px(26, 13, og[4])             # orange battery pull-tab / kapton tape
    c.vline(28, 12, 15, gn[3])      # L-shaped green logic board
    c.px(28, 12, yl[4])             # camera connector gold shield
    # Flex ribbon bridging to detached OLED display half (x=30..34, y=11..16)
    c.px(29, 13, og[4])
    c.rect(30, 11, 34, 16, kr[1])
    c.rect(31, 12, 33, 15, gl[2])
    c.line(31, 14, 33, 12, gl[5])   # glossy glass reflection
    # Tiny cyan pry spudger & suction cup next to phone
    c.line(35, 13, 35, 15, R["teal"][4])

    # 5) Yellow Digital Multimeter & Flux Bottle on right benchtop (x=38..43, y=10..16)
    c.rect(38, 11, 41, 16, yl[4])
    c.hline(38, 41, 11, yl[5])
    c.rect(39, 12, 40, 13, gl[5])   # LCD screen
    c.px(39, 14, kr[2])             # selector dial
    c.px(38, 16, rd[4])             # red probe lead
    c.px(41, 16, kr[1])             # black probe lead
    # White IPA alcohol dispenser bottle (x=42..43, y=10..14)
    c.rect(42, 11, 43, 14, wh[5])
    c.px(42, 10, bl[4])

    return c.save("mo2k-c17-phone-repair-bn")


# ==============================================================================
# 4. mo2k-c17-instrument-wall (4x3 = 64x48, Form-Class B)
# Warm-wood music shop slatwall gallery neatly hanging a gleaming lineup of
# electric guitars, acoustic dreadnoughts, and violins (Nagwon-arcade style)
# ==============================================================================
def gen_instrument_wall() -> Path:
    c = Canvas(4, 3)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    rt = R["rooftile"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]

    # Ground contact shadow
    c.ground_shadow(3, 44, 62, 46)

    # --- Top 3/4 Walnut Canopy Cornice (Class B upper cap: 5px deep top y=1..5 + edge y=6 + LED valence y=7) ---
    c.rect(2, 1, 61, 45, dw[1])
    c.wood_grain_h(3, 2, 60, 5, wd[4], cd[4], wd[3], seed=5)
    c.hline(2, 61, 6, cd[5])
    # Warm spotlight valence track (y=7)
    c.hline(3, 60, 7, dw[2])
    for lx in (10, 23, 35, 46, 55):
        c.hline(lx - 1, lx + 1, 7, cr[6])
        c.px(lx, 7, yl[5])

    # --- Warm-Wood Horizontal-Grooved Slatwall Gallery (x=4..59, y=8..34) ---
    # Side walnut pilasters (x=2..4 and x=59..61)
    c.rect(2, 7, 4, 35, wd[3])
    c.vline(3, 7, 35, cd[4])
    c.rect(59, 7, 61, 35, wd[3])
    c.vline(60, 7, 35, wd[2])

    # Warm honey-cedar slatwall planks
    c.wood_grain_h(5, 8, 58, 34, cd[3], cd[4], fw[2], seed=11)
    # Soft warm spotlight wash along upper slatwall (y=8..13)
    for lx in (10, 23, 35, 46, 55):
        c.rect(lx - 2, 8, lx + 2, 10, cd[4])
        c.hline(lx - 1, lx + 1, 8, cd[5])
    # Dark horizontal slatwall mounting grooves every 4px
    for gy in range(11, 35, 4):
        c.hline(5, 58, gy, wd[1])
        c.hline(5, 58, gy + 1, cd[4])

    # --- Lower 3/4 Boutique Display Plinth & Drawer Stage (x=2..61, y=35..45) ---
    # 5px deep 3/4 padded stage shelf (y=35..39) + 1px front walnut edge (y=40) + 5px drawer base (y=41..45)
    c.rect(2, 35, 61, 39, wd[4])
    c.rect(4, 35, 59, 38, nv[1])  # plush dark-navy studio carpet deck
    c.hline(4, 59, 35, nv[0])
    c.hline(2, 61, 40, cd[5])
    c.hline(3, 60, 41, dw[1])
    # 4 Walnut accessory drawers along y=42..44
    for bi, bx in enumerate((3, 18, 33, 47)):
        bw = 13 if bi < 3 else 13
        c.rect(bx, 42, bx + bw, 44, wd[3])
        c.hline(bx, bx + bw, 42, wd[4])
        c.hline(bx + 5, bx + 8, 43, yl[4])

    # Small music-shop stompboxes & mini tweed amp on the lower plinth deck (y=34..38)
    # Mini vintage tweed practice amp on left (x=6..12, y=34..38)
    c.rect(6, 34, 12, 38, dw[1])
    c.rect(7, 34, 11, 35, yl[4])
    c.rect(7, 36, 11, 37, wd[2])
    c.px(8, 35, rd[4])
    # Colorful guitar effect pedals (overdrive, chorus, delay) at center (x=26..37, y=36..38)
    c.rect(26, 36, 28, 38, og[4])
    c.px(27, 37, st[5])
    c.rect(30, 36, 32, 38, tl[4])
    c.px(31, 37, st[5])
    c.rect(34, 36, 36, 38, bl[4])
    c.px(35, 37, st[5])
    # Velvet violin rosin / tuner box on right (x=50..56, y=35..38)
    c.rect(50, 35, 56, 38, dw[2])
    c.hline(51, 55, 35, rd[3])
    c.px(53, 36, yl[4])

    # --- 5 Hanging String Instruments on Slatwall ---
    # 1) Guitar 1 (x=6..15, y=9..32): Cherry-Red Stratocaster Electric
    c.rect(9, 11, 12, 12, kr[1])      # wall yoke hanger
    c.rect(10, 9, 11, 12, cr[4])      # maple headstock
    c.px(12, 9, st[5])                # tuners
    c.px(12, 11, st[5])
    # Drop shadow on slatwall
    c.rect(8, 21, 15, 32, dw[1])
    # Neck
    c.rect(10, 13, 11, 22, cr[4])
    c.vline(11, 13, 21, cr[3])
    # Double-cutaway Strat red body (x=6..14, y=20..31)
    c.rect(7, 21, 13, 31, rd[3])
    c.rect(6, 23, 14, 29, rd[3])
    c.vline(7, 19, 22, rd[4])         # longer left upper horn
    c.vline(6, 20, 23, rd[4])
    c.vline(13, 20, 22, rd[2])        # right cutaway horn
    c.vline(7, 24, 29, rd[4])         # top-left body highlight
    c.px(7, 20, rd[5])
    # Crisp white Strat pickguard + 3 pickups + chrome bridge
    c.rect(8, 23, 12, 28, wh[5])
    c.px(8, 22, wh[6])
    c.hline(9, 11, 24, kr[2])
    c.hline(9, 11, 26, kr[2])
    c.hline(9, 11, 29, st[5])         # chrome tremolo bridge

    # 2) Guitar 2 (x=18..28, y=9..33): Natural Spruce Dreadnought Acoustic
    c.rect(21, 11, 24, 12, kr[1])     # yoke hanger
    c.rect(22, 9, 23, 12, dw[3])      # mahogany headstock
    c.px(21, 9, st[5])
    c.px(24, 9, st[5])
    c.px(21, 11, st[5])
    c.px(24, 11, st[5])
    # Drop shadow
    c.rect(20, 20, 28, 33, dw[1])
    # Rosewood fretboard
    c.rect(22, 13, 23, 21, dw[2])
    # Dreadnought hourglass spruce body (x=18..27, y=19..32)
    c.rect(19, 19, 26, 23, cr[4])     # upper bout
    c.rect(20, 23, 25, 25, cr[4])     # waist
    c.rect(18, 25, 27, 31, cr[4])     # wide lower bout
    c.hline(19, 26, 32, cr[3])
    # Spruce top highlight & warm cedar edge shading
    c.vline(19, 20, 22, cr[5])
    c.vline(18, 26, 30, cr[5])
    c.vline(27, 25, 31, cd[3])
    # Round soundhole + rosette + tortoiseshell pickguard + rosewood bridge
    c.rect(21, 22, 24, 25, cr[2])
    c.rect(22, 23, 23, 24, dw[0])
    c.rect(24, 24, 25, 27, R["brick"][1])  # teardrop pickguard
    c.hline(21, 24, 28, dw[2])             # bridge
    c.hline(22, 23, 28, wh[5])             # bone saddle

    # 3) Guitar 3 (x=30..40, y=9..33): Tobacco-Sunburst Les Paul Electric
    c.rect(33, 11, 36, 12, kr[1])
    c.rect(34, 9, 35, 12, kr[1])      # black Gibson-style headstock
    c.px(34, 9, yl[4])                # gold logo inlay
    c.px(33, 10, yl[4])
    c.px(36, 10, yl[4])
    # Drop shadow
    c.rect(32, 21, 40, 33, dw[1])
    # Bound fretboard with trapezoid inlays
    c.rect(34, 13, 35, 21, dw[2])
    c.px(34, 15, cr[5])
    c.px(35, 18, cr[5])
    # Single-cutaway Les Paul body (x=30..39, y=20..32)
    c.rect(31, 20, 38, 24, dw[2])
    c.px(38, 20, cd[3])               # lower right single cutaway reveals warm slatwall wood (no hole!)
    c.rect(31, 20, 35, 22, dw[2])
    c.rect(30, 25, 39, 31, dw[2])
    c.hline(31, 38, 32, dw[2])
    # Sunburst gradient: darkwood rim -> orange flame -> golden yellow center + cream binding
    c.rect(31, 25, 38, 30, rt[3])
    c.rect(32, 21, 36, 30, og[3])
    c.rect(33, 23, 36, 29, yl[4])
    c.rect(34, 25, 35, 28, yl[5])
    # Cream pickguard + twin gold humbucker pickups + gold bridge
    c.rect(33, 22, 36, 23, yl[3])
    c.rect(33, 25, 36, 26, yl[3])
    c.rect(37, 23, 37, 26, cr[5])
    c.hline(33, 36, 28, st[5])

    # 4) Guitar 4 (x=42..50, y=8..32): Surf-Blue Electric Bass
    c.rect(44, 11, 47, 12, kr[1])
    c.rect(45, 8, 46, 11, cr[4])      # taller 4-in-line bass headstock
    c.vline(47, 8, 10, st[5])         # 4 large clover bass tuners
    # Drop shadow
    c.rect(44, 21, 50, 32, dw[1])
    # Long bass neck
    c.rect(45, 12, 46, 21, cr[4])
    # Offset surf-blue / lake-placid-blue body (x=42..49, y=20..31)
    c.rect(43, 20, 48, 31, bl[3])
    c.rect(42, 22, 49, 29, bl[3])
    c.vline(43, 19, 23, bl[4])        # tall upper bass horn
    c.vline(42, 22, 28, tl[4])        # surf highlight
    c.px(43, 19, tl[5])
    # White pearl pickguard + split bass pickup + heavy chrome bridge
    c.rect(44, 23, 47, 28, wh[5])
    c.hline(44, 46, 25, kr[1])
    c.hline(44, 47, 30, st[5])

    # 5) Violin & Hanging Pernambuco Bow (x=52..58, y=10..31)
    c.rect(53, 12, 56, 13, kr[1])
    c.rect(54, 10, 55, 12, dw[2])     # carved violin scroll
    c.px(53, 11, dw[1])               # ebony tuning pegs
    c.px(56, 11, dw[1])
    c.rect(54, 13, 55, 18, kr[1])     # ebony fingerboard
    # Waisted amber-varnish violin body (x=52..57, y=17..27)
    c.rect(53, 17, 56, 20, rt[3])
    c.rect(52, 18, 57, 19, og[3])     # upper bouts
    c.rect(53, 20, 56, 22, og[3])     # C-bout waist
    c.rect(52, 22, 57, 26, rt[3])     # lower bouts
    c.rect(53, 22, 56, 26, og[4])
    c.hline(53, 56, 27, rt[2])
    c.px(53, 18, og[5])               # varnish sheen
    c.px(53, 21, dw[0])               # left f-hole
    c.px(56, 21, dw[0])               # right f-hole
    c.vline(54, 24, 27, kr[1])        # ebony tailpiece
    c.px(53, 26, kr[1])               # ebony chinrest
    # Hanging Violin Bow right beside it (x=58, y=11..29)
    c.vline(58, 11, 29, wd[4])
    c.vline(57, 13, 27, wh[5])        # white horsehair ribbon!
    c.px(58, 28, kr[1])               # ebony frog

    return c.save("mo2k-c17-instrument-wall")


# ==============================================================================
# 5. mo2k-c17-optical-lens-lab (2x2 = 32x32, Form-Class A)
# Optometrist examination table mounting a crisp white auto-refractor eye-test
# machine with chin rest and optical lens trial case
# ==============================================================================
def gen_optical_lens_lab() -> Path:
    c = Canvas(2, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    gn = R["green"]
    bl = R["blue"]
    rd = R["red"]
    nv = R["navy"]
    yl = R["yellow"]

    # Ground contact shadow
    c.ground_shadow(3, 28, 30, 30)

    # --- Class A Motorized Optometrist Examination Table (x=2..29, y=13..29) ---
    # 7px deep 3/4 clinical white tabletop (y=13..19)
    c.rect(2, 13, 29, 20, st[2])
    c.rect(3, 13, 28, 19, cw[4])
    c.rect(3, 14, 28, 18, wh[5])
    # Crisp 1px front bevel (y=20) + 1px under-table eave shadow (y=21)
    c.hline(2, 29, 20, wh[6])
    c.hline(3, 28, 21, st[1])

    # Motorized central lifting column & H-base (y=22..29)
    # Control switch box under left front edge (x=5..8, y=22..23)
    c.rect(5, 22, 8, 23, kr[2])
    c.px(6, 22, gn[4])
    c.px(7, 22, bl[4])
    # Central telescoping elevation column (x=12..19, y=22..27)
    c.rect(12, 22, 19, 27, st[2])
    c.rect(13, 22, 18, 24, cw[3])
    c.rect(13, 25, 18, 27, cw[4])
    c.vline(14, 22, 27, wh[5])
    # Wide H-foot stabilizer base (x=5..26, y=27..29)
    c.rect(5, 27, 26, 29, kr[1])
    c.hline(6, 25, 27, cw[4])
    c.hline(6, 25, 28, st[3])
    # Blue up/down foot pedal on base (x=8..10, y=28)
    c.hline(8, 10, 28, bl[4])

    # --- Crisp White Auto-Refractor Eye-Test Machine (x=4..16, y=2..17) ---
    # Sliding grey carriage base on tabletop (x=4..14, y=14..17)
    c.rect(4, 15, 14, 17, st[2])
    c.rect(5, 14, 13, 16, cw[3])
    # Black operator joystick (x=6, y=12..15)
    c.vline(6, 12, 15, kr[1])
    c.px(6, 12, kr[3])

    # Sculpted 3/4 optical housing (x=5..13, y=2..13)
    # 4px deep 3/4 rounded white top plane (y=2..5)
    c.rect(5, 2, 13, 13, cw[1])
    c.rect(6, 2, 12, 5, wh[5])
    c.hline(6, 12, 5, wh[6])  # crisp 3/4 front top edge!
    # Main white body (y=6..12)
    c.rect(6, 6, 12, 12, cw[4])
    c.vline(6, 6, 12, wh[5])
    # Tilt LCD alignment monitor on operator front (x=6..11, y=7..11)
    c.rect(6, 7, 11, 11, kr[1])
    c.rect(7, 8, 10, 10, gl[1])
    # Bright green eye-alignment target ring on LCD!
    c.px(8, 8, gn[4])
    c.px(9, 8, gn[4])
    c.px(8, 10, gn[4])
    c.px(9, 10, gn[4])
    c.px(9, 9, wh[6])
    # Optical measurement lens barrel facing right toward patient chinrest (x=12..13, y=6..8)
    c.rect(12, 6, 13, 8, kr[1])
    c.px(13, 7, gl[5])

    # Patient Forehead & Chin-Rest Arch Frame (x=14..16, y=4..15)
    c.vline(15, 4, 15, cw[3])
    c.vline(16, 5, 14, st[2])
    c.hline(14, 15, 4, bl[4])   # blue forehead strap
    c.hline(14, 15, 11, wh[6])  # chin-rest cup

    # --- Opened Optical Trial Lens Set Briefcase (x=17..28, y=6..18) ---
    # Raised open lid at back (x=18..27, y=6..11)
    c.rect(18, 6, 27, 11, kr[1])
    c.frame(18, 6, 27, 11, st[4])
    c.rect(19, 7, 26, 10, nv[1])
    c.hline(20, 25, 8, wh[5])   # calibration chart card tucked inside lid

    # Open 3/4 velvet lens tray on tabletop (x=17..28, y=11..18)
    c.rect(17, 11, 28, 18, kr[1])
    c.frame(17, 11, 28, 17, st[5])
    c.rect(18, 12, 27, 16, rd[1])  # deep crimson velvet tray
    # Twinkling rows of silver (- sphere) and gold (+ sphere) trial lens rims!
    for lx in (19, 21, 23, 25):
        c.px(lx, 12, cw[5])
        c.px(lx, 13, st[4])
        c.px(lx + 1, 14, yl[5])
        c.px(lx + 1, 15, yl[3])
    # Red/blue optometrist trial frame resting at front-right (x=20..25, y=16)
    c.px(20, 16, rd[4])
    c.px(21, 16, gl[6])
    c.px(22, 16, st[5])
    c.px(23, 16, gl[6])
    c.px(24, 16, bl[4])

    return c.save("mo2k-c17-optical-lens-lab")


# ==============================================================================
# 6. mo2k-c17-optical-display (3x3 = 48x48, Form-Class A)
# Modern eyewear boutique lit wooden display tower holding rows of trendy
# eyeglasses and sunglasses with integrated try-on mirror
# ==============================================================================
def gen_optical_display() -> Path:
    c = Canvas(3, 3)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    gl = R["glass"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    rt = R["rooftile"]
    nv = R["navy"]
    md = R["midori"]
    bl = R["blue"]
    tl = R["teal"]

    # Ground contact shadow
    c.ground_shadow(4, 44, 46, 46)

    # --- Class A Tall Boutique Wooden Display Tower (x=3..44, y=2..45) ---
    c.rect(3, 2, 44, 33, dw[1])

    # 6px deep 3/4 warm oak roof slab (y=2..7) + 1px bright front edge (y=8) + 1px eave shadow (y=9)
    c.wood_grain_h(4, 3, 43, 7, cd[4], cd[5], cd[3], seed=4)
    c.hline(3, 44, 8, cd[6])
    c.hline(4, 43, 9, wd[2])

    # Oak vertical structural stiles: Left (x=3..4), Divider (x=31..32), Right (x=43..44)
    c.rect(3, 9, 4, 33, cd[3])
    c.vline(4, 9, 33, cd[4])
    c.rect(31, 9, 32, 33, cd[3])
    c.vline(31, 9, 33, cd[4])
    c.rect(43, 9, 44, 33, cd[3])

    # --- Left & Center Illuminated Eyewear Showcase (x=5..30, y=10..32) ---
    # Warm backlit acrylic panel (glowing cream-white gradient)
    c.rect(5, 10, 30, 12, cr[6])
    c.rect(5, 13, 30, 22, wh[6])
    c.rect(5, 23, 30, 32, wh[5])
    c.hline(5, 30, 10, yl[5])  # concealed top LED light bar

    # Helper to draw a crisp 5px-wide pair of pixel eyeglasses/sunglasses on a shelf
    def draw_glasses(gx: int, gy: int, frame_c: RGBA, lens_c: RGBA, glint_c: RGBA) -> None:
        # Left & right brow rims + thinner metallic bridge at (gx+2, gy)
        c.hline(gx, gx + 1, gy, frame_c)
        c.px(gx + 2, gy, st[4])         # delicate nose bridge
        c.hline(gx + 3, gx + 4, gy, frame_c)
        # Lenses (2px wide each, separated by backlit white nose gap at gx+2, gy+1)
        c.px(gx, gy + 1, lens_c)
        c.px(gx + 1, gy + 1, glint_c)
        c.px(gx + 3, gy + 1, lens_c)
        c.px(gx + 4, gy + 1, glint_c)

    # 4 Display Shelves (y=15, 20, 25, 30) holding 12 distinct pairs of trendy eyewear!
    shelf_rows = [
        (
            15,
            [
                (7, kr[1], gl[5], gl[6]),     # Classic black horn-rims
                (15, rt[2], gl[5], wh[6]),    # Tortoiseshell browline
                (23, yl[3], gl[6], wh[6]),    # Gold wire rounds
            ],
        ),
        (
            20,
            [
                (7, kr[1], kr[2], gl[4]),     # Jet-black sunglasses
                (15, og[3], R["pink"][3], R["pink"][5]),  # Coral-rose tint sunglasses
                (23, nv[2], gl[3], gl[5]),    # Navy aviator sunglasses
            ],
        ),
        (
            25,
            [
                (7, st[3], gl[6], wh[6]),     # Silver titanium minimalist
                (15, md[2], gl[5], gl[6]),    # Olive-crystal acetate
                (23, rd[2], gl[5], wh[6]),    # Burgundy cat-eye
            ],
        ),
        (
            30,
            [
                (7, wd[2], R["soil"][2], og[4]),  # Walnut-brown sun lenses
                (15, bl[3], bl[4], gl[6]),        # Seongsu blue-tint street frames
                (23, kr[2], gl[5], wh[6]),        # Matte charcoal squares
            ],
        ),
    ]

    for sy, pairs in shelf_rows:
        # Slim oak & acrylic display shelf + 1px soft cast shadow below
        c.hline(5, 30, sy, cd[4])
        if sy + 1 <= 32:
            c.hline(5, 30, sy + 1, cw[3])
        for gx, fc, lc, gc in pairs:
            draw_glasses(gx, sy - 2, fc, lc, gc)

    # --- Right Integrated LED Try-On Mirror & Velvet Tray Bay (x=33..42, y=10..32) ---
    c.rect(33, 10, 42, 27, cr[6])  # glowing LED halo border around mirror
    c.rect(34, 11, 41, 26, gl[4])  # mirror glass
    c.rect(35, 12, 40, 25, gl[5])
    # Crisp diagonal specular mirror reflections
    c.line(35, 16, 39, 12, gl[6])
    c.line(35, 17, 40, 12, wh[6])
    c.line(36, 23, 40, 19, gl[6])
    # Cozy recessed try-on cubby below mirror (x=33..42, y=28..32)
    c.rect(33, 28, 42, 32, wd[2])
    c.rect(34, 30, 41, 32, nv[2])  # velvet pad
    # Open eyeglass case + teal lens cleaner spray bottle
    c.rect(35, 30, 38, 31, cd[5])
    c.px(36, 30, kr[1])
    c.vline(40, 29, 31, tl[4])
    c.px(40, 28, wh[6])

    # --- Lower Stepped-Out Oak Storage Credenza Base (x=2..45, y=33..45) ---
    c.rect(2, 33, 45, 45, dw[1])
    # 3px 3/4 counter ledge (y=33..35)
    c.hline(3, 44, 33, cd[4])
    c.hline(3, 44, 34, cd[5])
    c.hline(2, 45, 35, cd[6])
    c.hline(3, 44, 36, wd[2])
    # 3 sleek warm-oak boutique storage cabinets (x=3..16, 17..30, 31..44, y=37..43)
    for cx0, cx1 in ((3, 16), (17, 30), (31, 44)):
        c.wood_grain_h(cx0, 37, cx1, 43, cd[3], cd[4], wd[4], seed=cx0)
        c.hline(cx0 + 4, cx1 - 4, 38, wd[2])  # minimal recessed finger pull
        if cx1 < 44:
            c.vline(cx1, 37, 43, dw[1])
    # Dark recessed toe-kick plinth at y=44..45
    c.rect(4, 44, 43, 45, dw[0])
    c.px(2, 45, CLEAR)
    c.px(3, 45, CLEAR)
    c.px(45, 45, CLEAR)

    return c.save("mo2k-c17-optical-display")


# ==============================================================================
# 7. mo2k-c17-fortune-tarot-tb (2x2 = 32x32, Form-Class A)
# Atmospheric deep-indigo velvet-draped tarot reading table spread with
# golden-backed tarot cards, glowing crystal orb, and brass candle
# ==============================================================================
def gen_fortune_tarot_tb() -> Path:
    c = Canvas(2, 2)
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]
    gl = R["glass"]
    rd = R["red"]
    dw = R["darkwood"]
    kr = R["kuro"]

    # Ground contact shadow
    c.ground_shadow(3, 28, 30, 30)

    # Turned dark-walnut table legs peeking under the velvet drape (y=26..29)
    c.rect(4, 26, 6, 29, dw[1])
    c.vline(5, 26, 28, dw[3])
    c.rect(25, 26, 27, 29, dw[1])
    c.vline(26, 26, 28, dw[2])

    # --- Class A Deep-Indigo Velvet Reading Table (x=2..29, y=7..27) ---
    # 10px deep 3/4 rectangular velvet tabletop (x=3..28, y=7..16)
    c.rect(2, 7, 29, 26, nv[0])
    c.rect(3, 7, 28, 16, nv[1])
    # Soft warm candlelight & crystal glow pool across center of velvet top
    c.rect(6, 8, 24, 15, nv[2])
    c.rect(8, 8, 20, 13, nv[3])

    # Fine golden Mystic Border inset around the 3/4 tabletop + 1px bright gold front braid (y=17)
    c.hline(4, 27, 8, yl[2])
    c.vline(4, 8, 15, yl[2])
    c.vline(27, 8, 15, yl[2])
    c.px(4, 8, yl[4])
    c.px(27, 8, yl[4])
    c.hline(3, 28, 17, yl[4])
    c.hline(6, 23, 17, yl[5])

    # Draped Pleated Indigo Velvet Tablecloth Skirt (x=2..29, y=18..26)
    # Rich vertical chiaroscuro folds so it reads as soft heavy velvet drape!
    fold_tones = [
        nv[0], nv[1], nv[2], nv[3], nv[2], nv[0], nv[1], nv[2], nv[1],
        nv[0], nv[1], nv[3], nv[3], nv[2], nv[1], nv[0], nv[1], nv[2],
        nv[3], nv[2], nv[1], nv[0], nv[1], nv[2], nv[1], nv[0], nv[1], nv[0],
    ]
    for idx, fx in enumerate(range(2, 30)):
        tone = fold_tones[idx]
        c.vline(fx, 18, 25, tone)
    # Top 1px eave crease under the golden tabletop braid
    c.hline(3, 28, 18, nv[0])

    # Scalloped gold-embroidered hem & dangling golden tassels (y=25..27)
    for fx in range(3, 29):
        if fx % 3 == 0:
            c.px(fx, 25, yl[3])
            c.px(fx, 26, yl[5])
            c.px(fx, 27, og[3])  # dangling tassel tip
        else:
            c.px(fx, 25, yl[4])
            c.px(fx, 26, nv[0] if fx % 2 else CLEAR)

    # --- Mystical Props on Tabletop ---
    # 1) Glowing Crystal Divination Orb on 3-Claw Brass Stand (center-back, x=13..19, y=3..11)
    # Brass base (y=9..11)
    c.hline(14, 18, 10, yl[3])
    c.px(14, 11, yl[4])
    c.px(16, 11, yl[5])
    c.px(18, 11, yl[3])
    # Crystal sphere (7x7 circle at x=13..19, y=3..9)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                ox, oy = 16 + dx, 6 + dy
                if d2 >= 8:
                    col = gl[3] if (dx + dy) < 0 else bl[2]
                elif (dx + dy) <= -2:
                    col = gl[6]
                elif (dx + dy) <= 1:
                    col = gl[5]
                else:
                    col = bl[4]
                c.px(ox, oy, col)
    # Bright specular star glint inside crystal orb
    c.px(15, 4, wh[6])
    c.px(14, 5, wh[6])
    c.px(15, 5, gl[6])

    # 2) Lit Brass Candlestick (back-left, x=5..9, y=2..11)
    c.hline(5, 9, 10, yl[3])
    c.hline(6, 8, 11, yl[4])
    c.px(6, 10, yl[5])
    # Cream wax pillar candle (x=6..8, y=5..9)
    c.rect(6, 5, 8, 9, cr[5])
    c.vline(6, 5, 9, cr[6])
    c.vline(8, 6, 9, cr[3])
    # Warm flickering teardrop flame (x=7, y=2..4)
    c.px(7, 2, og[4])
    c.px(7, 3, yl[5])
    c.px(7, 4, wh[6])
    c.px(6, 3, yl[4])

    # 3) Stacked Gold-Edged Tarot Deck (right, x=22..26, y=8..12)
    c.rect(22, 10, 26, 12, yl[3])  # gilded card-stack thickness!
    c.hline(22, 26, 12, yl[2])
    c.rect(22, 8, 26, 10, yl[4])   # ornate golden back of top card
    c.rect(23, 9, 25, 9, nv[1])
    c.px(24, 9, yl[5])

    # 4) 4-Card Arcana Reading Spread across front reading zone (y=12..15)
    # Card 1 (left, face-up Sun/Chalice card: x=7..9, y=12..15)
    c.rect(7, 12, 9, 15, cr[5])
    c.px(8, 13, rd[4])
    c.px(8, 14, yl[4])
    # Card 2 (center-left, face-up Star/Moon card: x=11..13, y=12..15)
    c.rect(11, 12, 13, 15, cr[6])
    c.px(12, 13, bl[4])
    c.px(12, 14, nv[2])
    # Card 3 (center-right, face-up Sword/Tower card: x=15..17, y=12..15)
    c.rect(15, 12, 17, 15, cr[5])
    c.px(16, 13, yl[5])
    c.px(16, 14, rd[3])
    # Card 4 (right-front, face-down golden mystery card: x=19..21, y=12..15)
    c.rect(19, 12, 21, 15, yl[4])
    c.rect(20, 13, 20, 14, nv[2])
    c.px(20, 13, yl[5])

    return c.save("mo2k-c17-fortune-tarot-tb")


# ==============================================================================
# 8. mo2k-c17-stamp-engraver (2x2 = 32x32, Form-Class A)
# Compact craft desktop laser-engraver box next to a glass tray of carved
# wooden seal stamps and crimson ink pads
# ==============================================================================
def gen_stamp_engraver() -> Path:
    c = Canvas(2, 2)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    st = R["steel"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    rd = R["red"]
    gl = R["glass"]
    md = R["midori"]
    gn = R["green"]
    cr = R["cream"]

    # Ground contact shadow
    c.ground_shadow(3, 28, 30, 30)

    # --- Class A Seal-Workshop Wooden Counter (x=2..29, y=13..29) ---
    c.rect(2, 13, 29, 29, dw[1])
    # 7px deep 3/4 walnut tabletop (y=13..19)
    c.wood_grain_h(3, 13, 28, 19, wd[4], cd[4], wd[3], seed=9)
    # Crisp 1px front bevel (y=20) + 1px overhang shadow (y=21)
    c.hline(2, 29, 20, cd[5])
    c.hline(3, 28, 21, dw[1])

    # Front apothecary-style stamp-blank cubby drawers (x=3..28, y=22..28)
    for row_y in (22, 25):
        for col_x in (3, 12, 21):
            c.rect(col_x, row_y, col_x + 7, row_y + 2, wd[3])
            c.hline(col_x, col_x + 7, row_y, wd[4])
            c.hline(col_x + 3, col_x + 4, row_y + 1, yl[4])  # brass label pull

    # --- Compact Desktop Laser-Engraver Box (left, x=3..16, y=3..17) ---
    c.rect(3, 3, 16, 17, kr[1])
    # Class A 5px deep 3/4 top lid (y=3..7) + 1px front lid bevel (y=8)
    c.rect(4, 3, 15, 7, cw[4])
    c.hline(4, 15, 3, cw[3])
    # Inset amber protective top viewing skylight (x=6..13, y=4..6)
    c.rect(6, 4, 13, 6, og[3])
    c.hline(6, 13, 4, og[2])
    c.px(7, 5, og[5])
    c.hline(4, 15, 8, wh[6])  # bright 1px front top bevel!

    # Front housing + orange laser-safety acrylic window (y=9..14)
    c.rect(4, 9, 15, 14, cw[3])
    c.vline(4, 9, 14, wh[5])
    c.rect(6, 9, 13, 13, rt[2])
    c.rect(7, 10, 12, 12, og[3])
    # Inside enclosure: dark rotary clamp holding a wooden stamp + bright cyan/white laser beam spot!
    c.vline(9, 9, 10, gl[6])   # laser head beam
    c.px(9, 11, wh[6])         # active bright laser focal spark!
    c.px(10, 11, yl[5])
    c.rect(9, 12, 10, 13, cd[4])  # boxwood stamp blank inside

    # Dark lower control bezel (y=15..17) with Red E-Stop button & Green LED
    c.rect(4, 15, 15, 16, kr[2])
    c.px(6, 15, rd[4])         # emergency stop button
    c.px(8, 15, gn[4])         # active status LED
    c.hline(11, 13, 15, st[4]) # exhaust grill
    c.vline(17, 14, 17, wd[2]) # subtle tabletop contact shadow beside engraver

    # --- Glass Display Tray of Carved Seal Stamps (도장) & Crimson Ink Pads (인주) (x=18..28, y=8..18) ---
    # Framed display tray on counter (x=18..28, y=11..18)
    c.rect(18, 11, 28, 18, dw[1])
    c.rect(19, 12, 27, 17, cr[4])
    c.hline(19, 27, 11, cd[5])

    # Upright carved cylindrical seal stamps (도장) in back row of tray (y=8..13)
    # 1) Golden boxwood stamp (황양목 도장) + red tassel
    c.rect(19, 9, 20, 13, cd[5])
    c.px(19, 9, cd[6])
    c.px(18, 10, rd[4])  # crimson silk tassel
    # 2) Black buffalo-horn stamp (흑수우 도장)
    c.rect(22, 8, 23, 13, kr[1])
    c.px(22, 8, st[4])
    c.px(22, 11, yl[4])  # inlaid gold band
    # 3) Celadon jade seal stamp (옥도장) + red tassel
    c.rect(25, 9, 26, 13, md[4])
    c.px(25, 9, md[6])
    c.px(27, 10, rd[4])

    # Open Round Porcelain/Brass Crimson Seal-Ink Pad (인주함, x=23..27, y=14..17) + stamped paper slip
    # Stamped white rice-paper test slip on left of tray (x=19..22, y=14..17)
    c.rect(19, 14, 21, 17, wh[6])
    c.rect(20, 15, 20, 16, rd[3])  # crisp red square seal impression!
    # Round brass/porcelain vermilion ink pot (x=23..27, y=14..17)
    c.rect(23, 14, 27, 17, yl[4])
    c.rect(24, 15, 26, 16, rd[3])  # vivid vermilion red seal paste!
    c.px(24, 15, rd[4])

    return c.save("mo2k-c17-stamp-engraver")


# ==============================================================================
# 9. mo2k-c17-drone-repair-tb (3x2 = 48x32, Form-Class A)
# Hobby-tech workshop table displaying a quadcopter drone under maintenance,
# spare propellers, RC controller, and balance charger
# ==============================================================================
def gen_drone_repair_tb() -> Path:
    c = Canvas(3, 2)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    cw = R["coolwhite"]
    wh = R["white"]
    og = R["orange"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    md = R["midori"]
    gn = R["green"]
    gl = R["glass"]

    # Ground contact shadow
    c.ground_shadow(3, 28, 46, 30)

    # --- Class A Hobby-Tech Workbench (x=2..45, y=8..29) ---
    # 10px deep 3/4 composite & birch-trimmed tabletop (y=8..17)
    c.rect(2, 8, 45, 18, kr[1])
    c.rect(3, 8, 44, 17, cd[4])       # solid birch wood edge banding
    c.rect(4, 9, 43, 16, ib[2])       # charcoal composite tech worktop
    c.hline(4, 43, 9, ib[1])

    # Crisp 1px bright birch front edge (y=18) + 1px under-lip shadow (y=19)
    c.hline(2, 45, 18, cd[5])
    c.hline(4, 26, 18, cd[6])
    c.hline(2, 45, 19, kr[0])

    # Lower structure (y=20..29): Left modular parts-bin drawer rack + Right open shelf with drone case
    # Left modular small-parts organizer cabinet (x=3..18, y=20..29)
    c.rect(3, 20, 18, 29, kr[1])
    c.rect(4, 20, 17, 28, kr[2])
    bins = [
        (5, 21, og[4]), (9, 21, og[3]), (13, 21, bl[4]),
        (5, 24, bl[3]), (9, 24, yl[4]), (13, 24, cw[4]),
        (5, 27, st[4]), (9, 27, st[3]), (13, 27, rd[3]),
    ]
    for bx, by, bc in bins:
        c.rect(bx, by, bx + 2, by + 1, bc)
        c.px(bx + 1, by, wh[5])  # tiny bin label tag

    # Right open steel lower shelf frame (x=19..44, y=20..29)
    c.rect(42, 20, 44, 29, kr[1])
    c.vline(43, 20, 28, st[3])
    c.rect(19, 20, 41, 26, kr[0])  # shadowed under-shelf space
    c.hline(19, 43, 27, st[3])     # steel lower shelf deck
    c.hline(19, 43, 28, kr[1])
    # Rugged Pelican-style black drone transport case on lower shelf (x=21..32, y=22..26)
    c.rect(21, 22, 32, 26, kr[2])
    c.hline(21, 32, 22, kr[3])
    c.px(23, 24, og[4])  # orange latches
    c.px(30, 24, og[4])
    c.hline(25, 28, 22, st[4])  # handle
    # Spare RC wheels / parts box on right of lower shelf (x=34..40, y=23..26)
    c.rect(34, 23, 40, 26, rd[3])
    c.hline(34, 40, 23, wh[5])

    # --- Props on Workbench ---
    # 1) Dark-green cutting mat in center (x=14..33, y=9..16)
    c.rect(14, 9, 33, 16, md[1])
    c.rect(15, 10, 32, 15, md[2])
    for gx in range(16, 32, 4):
        c.px(gx, 10, md[4])
        c.px(gx, 15, md[4])

    # 2) Quadcopter Drone Under Maintenance (x=15..31, y=8..16)
    # 4 Diagonal carbon-fiber X-arms from center (23, 12) to motor pods
    c.line(23, 12, 17, 10, kr[1])
    c.line(23, 12, 29, 10, kr[1])
    c.line(23, 13, 17, 15, kr[1])
    c.line(23, 13, 29, 15, kr[1])

    # Mounted twin-blade propellers on 3 motor pods (front-right motor left exposed under repair!)
    # Top-left prop (center 17, 10)
    c.hline(15, 19, 9, cw[5])
    c.px(17, 10, st[4])
    # Top-right prop (center 29, 10)
    c.hline(27, 31, 9, cw[5])
    c.px(29, 10, st[4])
    # Bottom-left prop (center 17, 15)
    c.hline(15, 19, 15, cw[4])
    c.px(17, 15, st[5])
    # Bottom-right exposed copper brushless motor stator (29, 15) — propeller removed!
    c.rect(28, 14, 30, 15, kr[2])
    c.px(29, 14, og[4])  # copper winding glint

    # Central quadcopter fuselage & orange canopy + exposed flight controller (x=21..25, y=10..14)
    c.rect(21, 10, 25, 14, kr[1])
    c.rect(22, 11, 24, 13, og[4])
    c.px(22, 11, og[5])
    c.px(23, 12, gn[4])  # exposed flight-controller LED/PCB
    c.px(23, 14, gl[5])  # front FPV camera lens!

    # Detached spare orange/white propellers + hex driver beside drone (x=31..34, y=12..16)
    c.line(31, 12, 33, 12, og[4])
    c.line(31, 14, 33, 14, og[5])
    c.vline(34, 11, 15, yl[4])  # hex driver handle + shaft
    c.px(34, 15, st[5])

    # 3) Anodized Blue Dual LiPo Balance Charger & Battery Pack (left, x=4..12, y=5..16)
    # Charger 3/4 box (x=4..11, y=5..12)
    c.rect(4, 5, 11, 12, kr[1])
    c.rect(5, 5, 10, 7, bl[4])    # 3/4 top face
    c.hline(5, 10, 7, bl[5])
    c.rect(5, 8, 10, 11, bl[3])   # front panel
    c.rect(6, 8, 9, 9, gl[5])     # glowing cyan telemetry LCD
    c.px(6, 10, yl[4])            # buttons
    c.px(8, 10, rd[4])
    # Charging leads + chunky LiPo battery pack (x=5..12, y=13..16)
    c.px(11, 11, rd[4])
    c.px(12, 12, yl[4])           # yellow XT60 connector!
    c.rect(5, 13, 11, 16, kr[1])
    c.rect(6, 14, 10, 15, bl[4])
    c.px(7, 14, yl[5])

    # 4) Twin-Stick RC Radio Transmitter Controller (right, x=35..43, y=5..16)
    # Top T-antenna (x=38..40, y=5..7)
    c.hline(38, 40, 5, kr[2])
    c.vline(39, 5, 7, kr[1])
    # Ergonomic transmitter body with contoured side rubber grips (x=35..43, y=8..15)
    c.rect(35, 8, 43, 15, kr[1])
    c.rect(36, 8, 42, 14, st[3])
    c.vline(35, 9, 15, kr[2])
    c.vline(43, 9, 15, kr[2])
    c.rect(38, 14, 40, 15, ib[2]) # contoured bottom grip notch
    c.px(36, 8, og[4])            # left shoulder toggle
    c.px(42, 8, og[4])            # right shoulder toggle
    c.px(39, 11, yl[4])           # neck-strap lanyard hook
    # Twin gimbal wells + bright sticks (x=36..37 and x=41..42, y=10..11)
    c.rect(36, 10, 37, 11, kr[1])
    c.px(37, 10, wh[6])
    c.rect(41, 10, 42, 11, kr[1])
    c.px(41, 10, wh[6])
    # Center telemetry LCD screen
    c.rect(38, 12, 40, 13, gl[5])

    return c.save("mo2k-c17-drone-repair-tb")


# ==============================================================================
# 10. mo2k-c17-antique-clock-wl (3x3 = 48x48, Form-Class A)
# Charming clock-shop wooden display corner featuring a tall walnut pendulum
# grandfather clock flanked by vintage brass wall clocks
# ==============================================================================
def gen_antique_clock_wl() -> Path:
    c = Canvas(3, 3)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    md = R["midori"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]
    gl = R["glass"]
    nv = R["navy"]
    tl = R["tile"]
    rt = R["rooftile"]
    kr = R["kuro"]

    # Ground contact shadow
    c.ground_shadow(3, 44, 46, 46)

    # --- Flanking Walnut & Heritage-Green Display Cabinet Wings (x=3..44, y=3..44) ---
    c.rect(3, 3, 44, 44, dw[1])

    # Class A 5px deep 3/4 walnut crown top (y=3..7) + 1px bright front molding (y=8) + 1px shadow (y=9)
    c.wood_grain_h(4, 4, 43, 7, wd[4], cd[4], wd[3], seed=6)
    c.hline(3, 44, 8, cd[5])
    c.hline(4, 43, 9, dw[1])

    # Walnut outer side stiles
    c.rect(3, 9, 4, 33, wd[3])
    c.vline(4, 9, 33, wd[4])
    c.rect(43, 9, 44, 33, wd[3])

    # Heritage deep forest-green wainscot clock-gallery back panels (left x=5..17, right x=30..42, y=10..32)
    c.rect(5, 10, 17, 32, md[1])
    c.checker(6, 11, 16, 31, md[1], md[2], phase=0)
    c.rect(30, 10, 42, 32, md[1])
    c.checker(31, 11, 41, 31, md[1], md[2], phase=1)

    # Lower display credenza shelf & base cabinets on left & right (y=33..44)
    # 4px deep 3/4 walnut shelf top (y=33..36) + 1px front lip (y=37)
    c.wood_grain_h(3, 33, 17, 36, wd[4], cd[4], wd[3], seed=1)
    c.wood_grain_h(30, 33, 44, 36, wd[4], cd[4], wd[3], seed=2)
    c.hline(3, 17, 37, cd[5])
    c.hline(30, 44, 37, cd[5])
    c.hline(3, 17, 38, dw[1])
    c.hline(30, 44, 38, dw[1])
    # Lower paneled walnut cabinet doors (y=39..43)
    for wx0, wx1 in ((4, 16), (31, 43)):
        c.rect(wx0, 39, wx1, 43, wd[3])
        c.frame(wx0 + 1, 39, wx1 - 1, 42, wd[4])
        c.px((wx0 + wx1) // 2, 41, yl[4])

    # --- Flanking Wall Clocks & Mantel Clocks ---
    # 1) Left Upper (x=6..15, y=10..21): Vintage Octagonal Wooden Schoolhouse Regulator Clock
    c.rect(7, 10, 14, 17, rt[2])
    c.rect(6, 11, 15, 16, wd[4])
    c.hline(7, 14, 10, cd[5])
    # Crisp cream dial (x=8..13, y=12..15)
    c.rect(8, 12, 13, 15, cr[6])
    c.px(10, 13, dw[0])
    c.px(10, 12, dw[0])
    c.px(12, 13, dw[0])
    # Lower pendulum drop box (x=8..13, y=18..20)
    c.rect(8, 17, 13, 20, wd[3])
    c.rect(9, 18, 12, 19, gl[1])
    c.px(10, 19, yl[5])  # tiny brass bob

    # 2) Left Lower Wall (x=7..14, y=22..30): Carved Chalet Cuckoo Clock
    c.hline(9, 12, 22, cd[5])      # gable peak
    c.hline(8, 13, 23, cd[4])
    c.hline(7, 14, 24, wd[4])      # wide eaves
    c.rect(8, 24, 13, 28, wd[3])
    c.px(10, 24, og[4])            # tiny cuckoo window
    c.rect(9, 26, 11, 27, cr[5])   # round clock face
    c.px(10, 26, dw[0])
    # Hanging brass pine-cone weights (y=29..30)
    c.px(9, 29, yl[3])
    c.px(9, 30, yl[4])
    c.px(12, 29, yl[4])

    # 3) Left Credenza Shelf (x=7..12, y=31..35): Twin-Bell Brass Carriage/Alarm Clock
    c.px(8, 31, yl[5])             # left brass bell
    c.px(11, 31, yl[5])            # right brass bell
    c.rect(8, 32, 11, 35, yl[3])
    c.rect(9, 33, 10, 34, wh[6])

    # 4) Right Upper (x=32..41, y=10..20): Gilded Sunburst Brass Wall Clock
    # Radiant golden sunburst rays
    for rx, ry in ((36, 10), (37, 10), (36, 19), (37, 19), (32, 14), (32, 15), (41, 14), (41, 15),
                   (33, 11), (40, 11), (33, 18), (40, 18)):
        c.px(rx, ry, yl[4])
    c.rect(34, 11, 39, 18, yl[3])
    c.rect(33, 12, 40, 17, yl[4])
    c.hline(34, 39, 11, yl[5])
    # Crisp white dial (x=35..38, y=13..16)
    c.rect(35, 13, 38, 16, wh[6])
    c.px(36, 14, kr[1])
    c.px(36, 13, kr[1])
    c.px(37, 14, kr[1])

    # 5) Right Lower Wall (x=33..40, y=22..29): Enamel Blue Station Wall Clock
    c.rect(34, 22, 39, 28, tl[2])
    c.rect(33, 23, 40, 27, tl[3])
    c.hline(34, 39, 22, tl[5])
    c.rect(35, 24, 38, 26, cr[6])
    c.px(36, 25, kr[1])
    c.px(37, 24, kr[1])

    # 6) Right Credenza Shelf (x=34..39, y=30..35): Glass-Domed Brass Torsion Anniversary Clock
    c.rect(35, 30, 38, 34, gl[4])
    c.vline(35, 31, 33, gl[6])     # glass dome sheen
    c.px(36, 30, wh[6])
    c.rect(36, 31, 37, 32, cr[6])  # tiny clock face inside dome
    c.hline(36, 37, 34, yl[5])     # 4-ball brass torsion pendulum
    c.hline(34, 39, 35, yl[3])     # round brass base

    # --- Centerpiece: Tall Walnut Pendulum Grandfather Clock (괘종시계, x=17..30, y=1..45) ---
    # Casts 1px vertical shadow onto right display wing (x=31, y=9..44)
    c.vline(31, 10, 32, md[0])
    c.vline(31, 33, 44, dw[1])

    # Outer grandfather clock body
    c.rect(17, 1, 30, 45, dw[1])

    # Class A 5px deep 3/4 stepped walnut hood top (y=1..5) + brass finial + 1px bright hood cornice (y=6)
    c.wood_grain_h(18, 2, 29, 5, wd[4], cd[4], wd[3], seed=15)
    c.hline(17, 30, 6, cd[5])
    c.hline(18, 29, 7, dw[2])
    # Central gleaming brass spire finial at top center (x=23..24, y=0..2)
    c.rect(23, 0, 24, 1, yl[5])
    c.hline(22, 25, 2, yl[3])

    # Hood dial section (x=18..29, y=8..18)
    c.rect(18, 8, 29, 18, wd[3])
    c.vline(18, 8, 18, cd[4])      # left colonnette highlight
    c.vline(29, 8, 18, wd[2])      # right colonnette
    # Blue-and-gold Moon-Phase Arch + Square Brass & Cream Roman Dial (x=20..27, y=9..17)
    c.rect(21, 9, 26, 10, nv[2])   # astronomical moon-phase arch
    c.px(23, 9, yl[5])             # golden crescent moon
    c.px(24, 9, yl[4])
    c.px(25, 10, wh[6])            # tiny star
    # Ornate square brass dial plate + cream chapter ring (y=11..17)
    c.rect(20, 11, 27, 17, yl[3])
    c.px(20, 11, yl[5])
    c.px(27, 11, yl[4])
    c.px(20, 17, yl[4])
    c.px(27, 17, yl[4])
    c.rect(21, 12, 26, 16, cr[6])
    # Gold cardinal chapter-ring ticks (12, 3, 6, 9) + crisp L-shaped clock hands (12:15)
    c.px(23, 12, yl[3])
    c.px(21, 14, yl[3])
    c.px(26, 14, yl[3])
    c.px(23, 16, yl[3])
    c.vline(23, 12, 14, dw[0])     # tall minute hand pointing to 12
    c.hline(23, 25, 14, dw[0])     # shorter hour hand pointing to 3

    # Tall Glass-Door Waist Trunk (x=18..29, y=19..37)
    c.hline(18, 29, 19, cd[4])
    c.rect(18, 20, 29, 37, wd[3])
    c.vline(18, 20, 37, wd[4])
    # Recessed dark glass pendulum window (x=20..27, y=21..35)
    c.rect(20, 21, 27, 35, dw[0])
    c.vline(20, 21, 35, gl[1])
    # Subtle glass reflection diagonal
    c.px(21, 23, gl[4])
    c.px(22, 22, gl[4])
    c.px(21, 32, gl[3])
    # Twin hanging cylindrical brass drive weights on chains!
    c.vline(21, 21, 22, yl[2])
    c.rect(21, 23, 22, 27, yl[4])
    c.vline(21, 23, 27, yl[5])
    c.vline(26, 21, 23, yl[2])
    c.rect(25, 24, 26, 28, yl[3])
    c.vline(25, 24, 28, yl[4])
    # Center brass pendulum rod + gleaming round golden pendulum bob (y=21..34)
    c.vline(23, 21, 30, yl[3])
    c.rect(22, 30, 25, 33, yl[4])
    c.rect(23, 31, 24, 32, yl[5])
    c.px(22, 30, wh[6])            # bright specular highlight on brass bob!
    # Tiny brass door keyhole
    c.px(28, 28, yl[4])

    # Stepped Moulded Walnut Plinth Base (x=17..30, y=38..45)
    c.hline(17, 30, 38, cd[5])     # 3/4 plinth step highlight
    c.rect(18, 39, 29, 44, wd[3])
    c.rect(20, 40, 27, 43, fw[3])  # warm burl-walnut raised panel
    c.frame(20, 40, 27, 43, wd[4])
    # Carved bracket feet at y=45 (recessed center cutout)
    c.rect(21, 45, 26, 45, R["asphalt"][0])

    return c.save("mo2k-c17-antique-clock-wl")


def build_preview_4x(sprites: Sequence[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor labeled QA sheet at preview_4x.png."""
    cols = 5
    rows = (len(sprites) + cols - 1) // cols
    cell_w, cell_h = 276, 236
    header_h = 34
    canvas = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (14, 10),
        "Modern Objects 2000 - c17_b10 (4x Nearest-Neighbor QA Sheet | Palette: fable-city.json)",
        fill=(235, 240, 250, 255),
    )

    for idx, sp in enumerate(sprites):
        c_idx, r_idx = idx % cols, idx // cols
        x0 = c_idx * cell_w
        y0 = header_h + r_idx * cell_h
        # Checkerboard stage box so binary alpha & ground shadows are easy to inspect
        bx0, by0, bx1, by1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(by0, by1, 12):
            for cx in range(bx0, bx1, 12):
                shade = (44, 49, 62, 255) if (((cx - bx0) // 12 + (cy - by0) // 12) & 1) == 0 else (37, 42, 54, 255)
                draw.rectangle([cx, cy, min(bx1, cx + 11), min(by1, cy + 11)], fill=shade)
        draw.rectangle([bx0, by0, bx1, by1], outline=(76, 86, 108, 255))

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        label = f"{idx + 1}. {sp.stem.replace('mo2k-c17-', '')} ({w}x{h})"
        draw.text((x0 + 10, y0 + 6), label, fill=(228, 234, 246, 255))

        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = bx0 + ((bx1 - bx0) - scaled.width) // 2
        py = by0 + ((by1 - by0) - scaled.height) // 2
        canvas.alpha_composite(scaled, (px, py))

    canvas.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_watchmaker_desk,
        gen_key_cutter_booth,
        gen_phone_repair_bn,
        gen_instrument_wall,
        gen_optical_lens_lab,
        gen_optical_display,
        gen_fortune_tarot_tb,
        gen_stamp_engraver,
        gen_drone_repair_tb,
        gen_antique_clock_wl,
    ]
    written = [fn() for fn in generators]
    preview = build_preview_4x(written)
    print(f"Generated {len(written)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x QA sheet -> {preview}")


if __name__ == "__main__":
    main()
