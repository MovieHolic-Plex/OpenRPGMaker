#!/usr/bin/env python3
"""F24 — Authentic object-gen-v2 Gold Standard Prehistoric Outdoor Clan Craft, Trap & Trading Props B.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `prehistoric`:
  1. pr-f18-prop-amber-barter-stall.png  (4x3 = 64x48px, type: "prop")
     Hide-Canopy Tribal Barter Table laden with golden amber lumps, giant
     spiral conch shells, knapped volcanic obsidian daggers & folded pelts.
  2. pr-f18-prop-fish-drying-rack.png    (4x3 = 64x48px, type: "prop")
     Riverbank Bamboo & Driftwood A-Frame Rack hung with two rows of
     silver-orange primeval river fish, ember smoke pit & woven fish-trap basket.
  3. pr-f18-prop-stone-grain-quern.png   (3x2 = 48x32px, type: "prop")
     Concave Volcanic Basalt Saddle-Quern Grinding Stone with stone muller
     roller, coiled seed winnowing tray & painted red-ochre clay storage jars.
  4. pr-f18-prop-raptor-bamboo-cage.png  (4x3 = 64x48px, type: "prop")
     Heavy Liana-Lashed Log & Giant-Bamboo Capture Cage with cocked guillotine
     drop-gate, carved bone toggle latch & hanging raw meat bait hook inside.
  5. pr-f18-prop-skull-torch-beacon.png  (2x3 = 32x48px, type: "prop")
     Horned Beast Skull Trophy & Pitch-Resin Fire Brazier mounted atop a
     lashed three-pole timber tripod with roaring multi-tongue flames.
  6. pr-f18-prop-water-gourd-cistern.png (3x3 = 48x48px, type: "prop")
     Carved Hollowed Giant Tortoise-Shell Rain Basin on a mossy stone cradle
     fed by a lashed bamboo aqueduct spout with tied bottle-neck gourds.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/prehistoric.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure tribal geometric chevrons/diamonds only).
  - Material-colored [0] ramp contours (`wood[0]`, `darkwood[0]`, `stone[0]`,
    `cha[0]`, `midori[0]`, `aka[0]`, `kuro[0]`, `cream[0]`).
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas Primitives
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around prehistoric.json returning exact opaque RGBA colors."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hexes in raw["ramps"].items():
            cols: list[RGBA] = []
            for h in hexes:
                s = h.lstrip("#")
                rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black detected in {name}")
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer spatial hash in 0..255 for rock/hide/bark grain."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    """Strict integer RGBA canvas enforcing binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA, *, only_empty: bool = False) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if only_empty and self._px[x, y][3] != 0:
                return
            self._px[x, y] = (c[0], c[1], c[2], 255 if c[3] else 0)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, c: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c, only_empty=only_empty)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, *, only_empty: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def contact_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            ny = (y - cy) / max(ry, 0.5)
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                d = math.hypot(nx, ny)
                if d <= 0.76:
                    self.px(x, y, inner, only_empty=True)
                elif d <= 1.0:
                    self.px(x, y, outer, only_empty=True)

    def to_image(self) -> Image.Image:
        return self.img


# ===========================================================================
# 1. pr-f18-prop-amber-barter-stall.png (4x3 = 64x48px, type: "prop")
#    Hide-Canopy Tribal Barter Table laden with golden amber lumps, giant
#    conch shells, volcanic obsidian daggers & folded pelts.
# ===========================================================================


def _draw_barter_stall_frame_and_under_goods(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood, wood, cedar, fwood = pal.ramp("darkwood"), pal.ramp("wood"), pal.ramp("cedar"), pal.ramp("floorwood")
    straw, cha, aka, red = pal.ramp("straw"), pal.ramp("cha"), pal.ramp("aka"), pal.ramp("red")
    asphalt, pave, cream = pal.ramp("asphalt"), pal.ramp("pavement"), pal.ramp("cream")

    # Grounded 2-tone bottom-right shifted contact shadow under stall & posts
    cv.contact_shadow_ellipse(33.0, 43.2, 27.5, 3.6, asphalt[0], pave[1])

    # Rear canopy timber support poles (peeking behind tabletop & under awning: x=8..10, x=52..54)
    for px0 in (8, 52):
        for y in range(13, 42):
            cv.px(px0, y, dwood[0])
            cv.px(px0 + 1, y, wood[3] if y < 24 else wood[1])
            cv.px(px0 + 2, y, dwood[1])

    # Under-table dark recess shadow & X-braced crossbars (x=11..52, y=33..42)
    for y in range(33, 41):
        for x in range(12, 52):
            if y <= 35 or (y <= 38 and 16 <= x <= 48):
                cv.px(x, y, dwood[2] if (y > 35 and (x + y) % 3 == 0) else dwood[1])

    # Under-table Coiled Reed Trade Basket (left-center: x=14..27, y=35..43)
    for y in range(35, 44):
        inset = 1 if y in (35, 43) else 0
        xl, xr = 14 + inset, 27 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 43:
                cv.px(x, y, straw[0])
            elif y == 35:
                cv.px(x, y, aka[4] if x % 2 == 0 else cha[5])
            elif y == 36:
                cv.px(x, y, straw[5] if x < 21 else straw[3])
            else:
                twill = (x + y) % 3
                cv.px(x, y, straw[4] if (twill == 0 and x < 22) else (cha[4] if twill == 1 else straw[2]))

    # Under-table Rolled Cave-Leopard Spotted Hide Bundle (right-center: x=30..48, y=36..43)
    for y in range(36, 44):
        inset = 1 if y in (36, 43) else 0
        xl, xr = 30 + inset, 48 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (36, 43):
                cv.px(x, y, cha[0])
            elif x in (35, 43):
                cv.px(x, y, red[3] if y < 40 else aka[2])
            elif x >= 45:
                cv.px(x, y, cream[4] if (x + y) % 2 == 0 else cha[2])
            elif (x - 31) % 5 == 1 and (y - 37) % 3 == 1:
                cv.px(x, y, dwood[1])
            else:
                cv.px(x, y, cha[6] if y <= 38 else (cha[5] if y <= 40 else cha[3]))

    # Heavy Split-Log Table Legs + Diagonal Timber Braces (x=9..13, x=50..54, y=31..44)
    for leg_x, brace_dir in ((9, 1), (51, -1)):
        for t in range(8):
            bx, by = leg_x + 2 + brace_dir * t, 39 - (t * 6) // 7
            cv.px(bx, by, cedar[4])
            cv.px(bx, by + 1, dwood[0])
        for y in range(31, 45):
            cv.px(leg_x, y, dwood[0])
            cv.px(leg_x + 1, y, cedar[4] if y % 4 != 0 else fwood[4])
            cv.px(leg_x + 2, y, wood[3])
            cv.px(leg_x + 3, y, dwood[0])
        cv.hline(leg_x, leg_x + 3, 33, straw[4])
        cv.hline(leg_x - 1, leg_x + 4, 44, pal.ramp("stone")[1])

    # Woven Reed & Painted Rawhide Table Front Apron Banner (x=15..48, y=32..37)
    for y in range(32, 38):
        for x in range(15, 49):
            if y == 37 and (x % 4 == 0):
                continue
            if x in (15, 48) or y == 37:
                cv.px(x, y, cha[0])
            elif y == 32:
                cv.px(x, y, wood[1])
            else:
                dx_m, dy_m = abs(((x - 17) % 8) - 3), abs(y - 34)
                cv.px(x, y, red[3] if dx_m + dy_m == 2 else (pal.ramp("orange")[4] if dx_m + dy_m < 2 else (cream[4] if y <= 34 else cha[5])))


def _draw_barter_stall_tabletop_and_goods(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood, wood, cedar, fwood = pal.ramp("darkwood"), pal.ramp("wood"), pal.ramp("cedar"), pal.ramp("floorwood")
    straw, cha, orange, roof = pal.ramp("straw"), pal.ramp("cha"), pal.ramp("orange"), pal.ramp("rooftile")
    white, cream, kinari, pink = pal.ramp("white"), pal.ramp("cream"), pal.ramp("kinari"), pal.ramp("pink")
    red, kuro, glass = pal.ramp("red"), pal.ramp("kuro"), pal.ramp("glass")

    # Generous 3/4 Split-Timber Planked Tabletop (x=6..57, y=22..32 -> 11px deep top + front lip!)
    for y in range(22, 33):
        taper = (25 - y) if y < 25 else 0
        xl, xr = 6 + taper, 57 - taper
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (22, 32):
                cv.px(x, y, dwood[0])
            elif y >= 30:
                cv.px(x, y, (straw[4] if y == 30 else straw[2]) if x in (13, 26, 38, 50) else (fwood[3] if y == 30 else wood[2]))
            elif y in (25, 28):
                cv.px(x, y, wood[2] if hnoise(x, y, 11) < 170 else cedar[2])
            else:
                hn = hnoise(x, y, 12)
                cv.px(x, y, cedar[5] if (x < 28 and y < 27 and hn < 130) else (cedar[4] if hn < 165 else fwood[4]))

    # --- GOOD 1 (Left x=9..21, y=19..29): Golden Fossil-Amber Lumps on Dark Hide Mat ---
    for y in range(24, 30):
        inset = 1 if y in (24, 29) else 0
        for x in range(9 + inset, 22 - inset):
            cv.px(x, y, dwood[1] if y < 29 else dwood[0])
    for acx, acy, arx, ary in ((13, 24, 3, 2), (18, 24, 3, 2), (15, 22, 3, 3), (11, 27, 2, 2), (16, 27, 3, 2), (20, 27, 2, 1)):
        for dy in range(-ary, ary + 1):
            for dx in range(-arx, arx + 1):
                if abs(dx) / max(arx, 1) + abs(dy) / max(ary, 1) <= 1.25:
                    px_x, px_y = acx + dx, acy + dy
                    if dy == ary or dx == arx:
                        cv.px(px_x, px_y, orange[0])
                    elif dx <= -1 and dy <= -1:
                        cv.px(px_x, px_y, white[6] if (dx == -1 and dy == -1) else roof[6])
                    elif dx == 0 and dy == 0 and acx == 15:
                        cv.px(px_x, px_y, red[1])
                    else:
                        cv.px(px_x, px_y, orange[5] if dx + dy <= 0 else (orange[4] if dy <= 0 else orange[2]))

    # --- GOOD 2 (Center-Left x=22..34, y=19..29): Two Giant Spiral Conch Shells ---
    for ccx, ccy, crx, cry in ((26, 24, 4, 3), (31, 27, 3, 2)):
        for dy in range(-cry, cry + 1):
            for dx in range(-crx, crx + 1):
                if (dx / (crx + 0.4)) ** 2 + (dy / (cry + 0.4)) ** 2 <= 1.0:
                    px_x, px_y = ccx + dx, ccy + dy
                    if dy == cry or abs(dx) == crx:
                        cv.px(px_x, px_y, cream[0])
                    elif dx >= 0 and dy >= 0:
                        cv.px(px_x, px_y, pink[2] if (dx == 1 and dy == 1) else pink[4])
                    else:
                        cv.px(px_x, px_y, cream[6] if ((dx + dy) % 2 == 0 and dx < 0) else (kinari[4] if dy <= 0 else cream[3]))
        cv.px(ccx - crx, ccy - 1, cream[5])
        cv.px(ccx - crx - 1, ccy - 1, cream[0])

    # --- GOOD 3 (Center-Right x=35..45, y=20..29): Three Knapped Obsidian Daggers ---
    for y in range(23, 30):
        for x in range(35, 46):
            cv.px(x, y, straw[1] if (x in (35, 45) or y in (23, 29)) else (cream[4] if (x + y) % 3 else straw[4]))
    for kx in (37, 40, 43):
        for hy, c_l, c_r in ((20, cream[6], cream[2]), (21, cream[5], cream[1]), (22, red[4], red[2])):
            cv.px(kx, hy, c_l)
            cv.px(kx + 1, hy, c_r)
        for by in range(23, 28):
            cv.px(kx, by, glass[5] if by in (24, 25) else kuro[2])
            cv.px(kx + 1, by, kuro[0])
        cv.px(kx, 28, kuro[0])

    # --- GOOD 4 (Right x=46..55, y=18..29): Stacked Folded Spotted & Russet Pelts ---
    for y in range(25, 30):
        for x in range(46, 56):
            cv.px(x, y, wood[0] if (x in (46, 55) or y == 29) else (pal.ramp("brick")[4] if (x + y) % 2 == 0 else wood[4]))
    for y in range(22, 26):
        for x in range(47, 55):
            cv.px(x, y, cream[0] if x in (47, 54) else (cream[6] if y <= 23 else cream[4]))
    for y in range(18, 23):
        inset = 1 if y == 18 else 0
        for x in range(47 + inset, 55 - inset):
            if x in (47 + inset, 54 - inset) or y == 18:
                cv.px(x, y, cha[0])
            else:
                cv.px(x, y, red[3] if x == 51 else (dwood[1] if (x + y) % 3 == 0 else (orange[5] if y <= 20 else cha[6])))


def _draw_barter_stall_hide_canopy(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood, wood, cedar = pal.ramp("darkwood"), pal.ramp("wood"), pal.ramp("cedar")
    straw, cha, cream = pal.ramp("straw"), pal.ramp("cha"), pal.ramp("cream")
    red, aka, orange = pal.ramp("red"), pal.ramp("aka"), pal.ramp("orange")

    # Front timber canopy posts rising from table corners to eaves (x=5..7, x=56..58, y=11..43)
    for px0 in (5, 56):
        for y in range(11, 44):
            cv.px(px0, y, dwood[0])
            cv.px(px0 + 1, y, cedar[5] if y % 5 != 0 else straw[4])
            cv.px(px0 + 2, y, wood[2] if y < 32 else dwood[0])
        # Protruding sharpened timber pole tips + sinew lashing knots above canopy (y=8..11)
        cv.px(px0 + 1, 8, cedar[5])
        cv.hline(px0, px0 + 2, 9, cedar[3])
        cv.hline(px0, px0 + 2, 10, straw[4])

    # Generous 3/4 Sloped Tanned Mammoth-Hide Canopy Roof (y=2..13, x=3..60)
    # Rear ridge pole at y=2..3 (x=9..54) sloping forward-outward to front eave pole at y=12..13 (x=3..60)
    for y in range(2, 14):
        t = (y - 2) / 11.0
        xl = int(round(9 - 6 * t))
        xr = int(round(54 + 6 * t))
        for x in range(xl, xr + 1):
            if y == 2 or x in (xl, xr):
                cv.px(x, y, cha[0])
            elif y == 3:
                # Lashed bamboo/driftwood ridge pole along top crest
                cv.px(x, y, straw[5] if x % 6 in (0, 1) else cedar[5])
            elif y == 13:
                # Front eave pole under hide lip
                cv.px(x, y, wood[1] if x % 5 else straw[4])
            else:
                # Stitched 3-panel mammoth hide canopy with sinew X-seams at x=22 and x=41
                seam_l = 22 - int(round(2 * t))
                seam_r = 41 + int(round(2 * t))
                if abs(x - seam_l) <= 1 or abs(x - seam_r) <= 1:
                    if x in (seam_l, seam_r):
                        cv.px(x, y, cha[2])
                    else:
                        cv.px(x, y, cream[5] if y % 2 == 0 else cha[4])
                else:
                    hn = hnoise(x, y, 19)
                    if x < seam_l:
                        # Sunlit top-left hide panel
                        cv.px(x, y, cha[7] if (y <= 7 and hn < 150) else (cha[6] if hn < 190 else cedar[5]))
                    elif x <= seam_r:
                        # Center warm ochre-tan hide panel with painted sun-ray chevron emblem (zero text!)
                        dist_c = abs(x - 31.5) + abs(y - 7.5) * 1.2
                        if 2.2 <= dist_c <= 3.6:
                            cv.px(x, y, red[3] if y <= 8 else aka[3])
                        elif dist_c < 2.2:
                            cv.px(x, y, orange[5])
                        else:
                            cv.px(x, y, cha[6] if y <= 6 else cha[5])
                    else:
                        # Shaded right hide panel
                        cv.px(x, y, cha[5] if (y <= 6 and hn < 120) else (cha[4] if hn < 180 else cha[3]))

    # Scalloped Rawhide Front Valence with Painted Red-Ochre & Ivory Zigzag Triangles (y=14..17, x=4..59)
    for y in range(14, 18):
        for x in range(4, 60):
            tooth = (x - 4) % 6
            if y == 17 and tooth in (0, 5):
                continue
            if y == 16 and tooth == 0:
                cv.px(x, y, cha[0])
                continue
            if x in (4, 59) or y == 17 or (y == 16 and tooth in (1, 4)):
                cv.px(x, y, cha[0])
            elif y == 14:
                cv.px(x, y, red[4] if (tooth in (2, 3)) else cream[5])
            else:
                cv.px(x, y, orange[4] if tooth in (2, 3) else cha[4])

    # Dangling Mammoth-Fang & Amber Bead Trade Charms at Left & Right Eaves (x=9, x=54, y=17..21)
    for cx_f in (9, 54):
        cv.px(cx_f, 17, straw[4])
        cv.px(cx_f, 18, orange[5])
        cv.px(cx_f, 19, cream[6])
        cv.px(cx_f, 20, cream[4])
        cv.px(cx_f + (1 if cx_f < 32 else -1), 21, cream[2])


def build_amber_barter_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_barter_stall_frame_and_under_goods(cv, pal)
    _draw_barter_stall_tabletop_and_goods(cv, pal)
    _draw_barter_stall_hide_canopy(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. pr-f18-prop-fish-drying-rack.png (4x3 = 64x48px, type: "prop")
#    Riverbank Bamboo & Driftwood A-Frame Rack hung with rows of silver-orange
#    primeval river fish, smoldering stone smoke pit & woven fish-trap basket.
# ===========================================================================


def _draw_fish_rack_ground_and_smoke_pit(cv: PixelCanvas, pal: PaletteBank) -> None:
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    stone = pal.ramp("stone")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    midori = pal.ramp("midori")

    # Grounded contact shadows under A-frame rack & right woven fish-trap basket
    cv.contact_shadow_ellipse(27.0, 42.5, 22.5, 3.3, asphalt[0], pave[1])
    cv.contact_shadow_ellipse(50.5, 43.2, 10.5, 3.0, asphalt[0], pave[1])

    # True 3/4 inverted-V A-Frame rear legs (splaying BACKWARD-RIGHT from apex!)
    # Left rear bamboo leg: base (x=17, y=39) -> apex (x=10, y=6)
    # Right rear bamboo leg: base (x=49, y=39) -> apex (x=43, y=6)
    for base_x, apex_x in ((17, 10), (49, 43)):
        for y in range(6, 40):
            t = (y - 6) / 33.0
            lx = int(round(apex_x + (base_x - apex_x) * t))
            cv.px(lx - 1, y, midori[0])
            cv.px(lx, y, midori[4] if y % 6 != 0 else pal.ramp("straw")[4])
            cv.px(lx + 1, y, midori[2])
            cv.px(lx + 2, y, midori[0])
        # Cobble stone wedge at rear leg foot
        cv.hline(base_x - 2, base_x + 2, 39, stone[3])
        cv.hline(base_x - 2, base_x + 2, 40, stone[0])

    # Rear 3/4 upper brace bamboo pole connecting rear legs (x=11..44, y=13..14)
    for x in range(11, 45):
        node = (x % 8 == 0)
        cv.px(x, 13, pal.ramp("straw")[4] if node else midori[3])
        cv.px(x, 14, midori[0])

    # Low River-Cobble Smoke-Curing Hearth Pit beneath the rack (x=16..35, y=37..44)
    for y in range(38, 44):
        for x in range(17, 35):
            dx = (x - 25.5) / 9.0
            dy = (y - 40.8) / 3.0
            d = math.hypot(dx, dy)
            if d <= 0.72:
                # Charred alder twigs, glowing embers & warm white wood-ash
                hn = hnoise(x, y, 21)
                if (x in (23, 25, 27) and y in (40, 41)) or hn < 55:
                    cv.px(x, y, orange[5] if (x + y) % 2 == 0 else red[4])
                elif hn < 120:
                    cv.px(x, y, red[2])
                elif hn < 180:
                    cv.px(x, y, stone[4])
                else:
                    cv.px(x, y, dwood[1])
    # Ring of rounded river cobbles framing the smoke pit
    cobbles = [
        (17, 41, 2, 1), (20, 39, 2, 1), (25, 38, 3, 1), (30, 39, 2, 1), (33, 41, 2, 1),
        (19, 43, 2, 1), (24, 43, 3, 1), (29, 43, 3, 1), (32, 42, 2, 1),
    ]
    for rx_c, ry_c, rw, rh in cobbles:
        for dy in range(-rh, rh + 1):
            for dx in range(-rw, rw + 1):
                if abs(dx) / max(rw, 1) + abs(dy) / max(rh, 1) <= 1.3:
                    px_x, px_y = rx_c + dx, ry_c + dy
                    if dy == rh or dx == rw:
                        cv.px(px_x, px_y, stone[0])
                    elif dy < 0:
                        cv.px(px_x, px_y, stone[5] if dx <= 0 else orange[4])
                    else:
                        cv.px(px_x, px_y, stone[3] if dx <= 0 else stone[2])

    # Subtle curling blue-grey curing smoke wisps rising between fish rows
    for sx, sy in ((22, 36), (23, 35), (27, 36), (28, 34), (25, 21), (26, 19)):
        cv.px(sx, sy, cwhite[3] if sy % 2 == 0 else white[5], only_empty=True)


def _draw_primeval_fish(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    top_y: int,
    length: int,
    *,
    facing: int = 1,
    smoked_tint: bool = False,
) -> None:
    """Sculpt a single hung silver-orange primeval salmon/char on reed twine."""
    steel = pal.ramp("steel")
    glass = pal.ramp("glass")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    straw = pal.ramp("straw")
    kuro = pal.ramp("kuro")
    white = pal.ramp("white")

    # Reed twine loop at top_y..top_y+1 + forked caudal tail fin at top_y+1..top_y+3
    cv.px(cx, top_y, straw[4])
    cv.px(cx, top_y + 1, straw[2])
    cv.px(cx - 2, top_y + 1, red[3] if smoked_tint else orange[4])
    cv.px(cx + 2, top_y + 1, red[2] if smoked_tint else steel[2])
    cv.hline(cx - 2, cx + 2, top_y + 2, orange[3] if smoked_tint else steel[4])
    cv.px(cx, top_y + 2, kuro[1])
    cv.hline(cx - 1, cx + 1, top_y + 3, steel[3])

    # Plump fusiform body tapering from caudal peduncle (top_y+4) to head/snout (top_y+length)
    body_h = length - 3
    for i in range(body_h):
        y = top_y + 4 + i
        u = i / max(body_h - 1, 1)  # 0 at tail base, 1 at snout tip
        half_w = 2 if (0.18 <= u <= 0.76) else 1
        if u > 0.90:
            half_w = 0
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            is_belly = (dx * facing) < 0
            if abs(dx) == half_w and half_w >= 2:
                cv.px(x, y, red[1] if is_belly else kuro[0])
            elif u > 0.74:
                # Gill plate & head with tiny eye dot
                if dx == -facing and abs(u - 0.80) < 0.09:
                    cv.px(x, y, kuro[0])
                elif i == int(body_h * 0.74):
                    cv.px(x, y, red[3])  # Crimson gill slit
                else:
                    cv.px(x, y, steel[5] if dx <= 0 else steel[3])
            elif is_belly:
                # Luminous primeval coral-orange belly!
                cv.px(x, y, orange[5] if (i % 2 == 0 and not smoked_tint) else (red[4] if smoked_tint else orange[4]))
            elif dx == 0:
                # Iridescent lateral line & scale diamond glints
                cv.px(x, y, white[6] if (i % 3 == 1 and not smoked_tint) else (glass[5] if i % 2 == 0 else steel[5]))
            else:
                # Blue-silver dorsal scales
                cv.px(x, y, steel[4] if i % 2 == 0 else kuro[3])

    # Crisp 1px dorsal fin nip right beside fish spine (never bridging into neighbor fish!)
    mid_y = top_y + 4 + body_h // 2
    cv.px(cx + facing * 2, mid_y - 2, orange[4] if smoked_tint else glass[4])


def _draw_fish_rack_poles_fish_and_trap(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    midori = pal.ramp("midori")
    stone = pal.ramp("stone")
    orange = pal.ramp("orange")
    steel = pal.ramp("steel")

    # Lower horizontal split-bamboo curing bar (x=7..45, y=23..24) + lower row of 4 cured fish
    for x in range(7, 46):
        node = (x % 7 == 2)
        cv.px(x, 23, straw[5] if node else midori[5])
        cv.px(x, 24, midori[1])
    for fx, flen, fdir in ((15, 12, 1), (22, 11, -1), (29, 12, 1), (36, 11, -1)):
        _draw_primeval_fish(cv, pal, fx, 24, flen, facing=fdir, smoked_tint=True)

    # Upper horizontal giant-bamboo ridge pole (x=4..49, y=8..10) + upper row of 5 fresh silver-orange fish
    for x in range(4, 50):
        node = (x % 8 == 3)
        if x in (4, 49):
            cv.vline(x, 8, 10, midori[0])
        else:
            cv.px(x, 8, midori[0])
            cv.px(x, 9, straw[5] if node else midori[6])
            cv.px(x, 10, midori[2] if not node else cha[4])
    for fx, flen, fdir in ((14, 12, 1), (20, 13, 1), (27, 12, -1), (33, 13, 1), (39, 11, -1)):
        _draw_primeval_fish(cv, pal, fx, 10, flen, facing=fdir, smoked_tint=False)

    # Front slanted driftwood A-frame poles splaying FORWARD-LEFT from apex (forming crisp /\ A-frames!)
    for base_x, apex_x in ((4, 10), (37, 43)):
        for y in range(5, 44):
            t = (y - 5) / 38.0
            lx = int(round(apex_x + (base_x - apex_x) * t))
            cv.px(lx - 1, y, dwood[0])
            cv.px(lx, y, cedar[5] if y % 5 != 0 else wood[5])
            cv.px(lx + 1, y, wood[3])
            cv.px(lx + 2, y, dwood[0])
        # Crisscross liana-vine lashing knots at upper ridge (y=7..11) and middle bar (y=22..25)
        for knot_y, knot_x in ((8, apex_x), (23, int(round(apex_x + (base_x - apex_x) * 0.47)))):
            for dy in range(-1, 3):
                for dx in range(-1, 3):
                    if (dx + dy) % 2 == 0:
                        cv.px(knot_x + dx, knot_y + dy, straw[5] if dx <= 0 else straw[3])
                    else:
                        cv.px(knot_x + dx, knot_y + dy, cha[2])
        # Base boulder chocks anchoring front poles
        cv.hline(base_x - 2, base_x + 3, 43, stone[4])
        cv.hline(base_x - 2, base_x + 3, 44, stone[0])

    # Conical Woven Willow & Split-Bamboo River Fish-Trap Basket on Right (x=41..60, y=31..45)
    # 3/4 cylinder-cone tapering toward tied tail on right (x=60, y=37), wide funnel mouth on left (x=41..47, y=32..44)
    for y in range(31, 45):
        for x in range(41, 61):
            u = (x - 41) / 19.0  # 0 at wide front-left funnel mouth, 1 at tied conical apex
            cy = 38.2 - 1.2 * u
            ry = 6.2 * (1.0 - 0.68 * (u ** 1.25))
            dy_norm = (y - cy) / max(ry, 0.8)
            if abs(dy_norm) <= 1.0:
                if x >= 58:
                    # Gather-tied reed tail knot at conical tip
                    cv.px(x, y, straw[0] if abs(dy_norm) > 0.65 else (pal.ramp("red")[3] if x == 58 else straw[4]))
                elif x <= 46:
                    # 3/4 Open Woven Funnel Rim & Dark Inward-Splinted Trap Throat!
                    rx_m = (x - 43.8) / 2.8
                    d_mouth = math.hypot(rx_m, dy_norm)
                    if d_mouth > 0.78:
                        cv.px(x, y, cha[0] if d_mouth > 0.92 else straw[5])
                    elif d_mouth > 0.45:
                        # Inward-pointing bamboo trap splints
                        cv.px(x, y, straw[3] if (x + y) % 2 == 0 else dwood[1])
                    else:
                        cv.px(x, y, dwood[0])
                else:
                    # Woven longitudinal bamboo ribs + vertical hoop rings at x=49, 53, 56
                    if abs(dy_norm) > 0.84:
                        cv.px(x, y, straw[0])
                    elif x in (49, 53, 56):
                        cv.px(x, y, cha[6] if dy_norm < -0.15 else cha[3])
                    else:
                        rib = (y + (x // 3)) % 2 == 0
                        if dy_norm < -0.25:
                            cv.px(x, y, straw[5] if rib else midori[5])
                        elif dy_norm < 0.35:
                            cv.px(x, y, straw[4] if rib else cha[4])
                        else:
                            cv.px(x, y, straw[2] if rib else cha[2])

    # Caught silver-orange fish tail peeking out of the dark trap funnel mouth (x=39..44, y=37..40)!
    cv.px(39, 37, orange[5])
    cv.px(39, 40, orange[4])
    cv.hline(40, 41, 38, steel[5])
    cv.hline(40, 42, 39, orange[4])
    cv.px(43, 38, steel[3])


def build_fish_drying_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_fish_rack_ground_and_smoke_pit(cv, pal)
    _draw_fish_rack_poles_fish_and_trap(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. pr-f18-prop-stone-grain-quern.png (3x2 = 48x32px, type: "prop")
#    Concave Basalt Saddle-Quern Grinding Stone with muller roller stone,
#    woven seed winnowing tray & painted red-ochre clay jars.
# ===========================================================================


def _draw_quern_reed_mat_and_saddle_stone(cv: PixelCanvas, pal: PaletteBank) -> None:
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")
    stone = pal.ramp("stone")
    conc = pal.ramp("concrete")
    kuro = pal.ramp("kuro")

    # Grounded 2-tone contact shadow beneath reed grinding mat & clay jars
    cv.contact_shadow_ellipse(24.5, 27.2, 21.0, 3.8, asphalt[0], pave[1])

    # Woven Reed Work Mat beneath saddle-quern to catch precious wild-grain flour (x=3..33, y=15..29)
    for y in range(15, 30):
        slant = (22 - y) // 2 if y < 22 else (y - 22) // 3
        xl = 3 + max(0, slant)
        xr = 33 - max(0, (y - 24) // 2)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (15, 29):
                # Fringed woven reed border
                cv.px(x, y, straw[1] if (x + y) % 2 == 0 else straw[3])
            else:
                weave = ((x // 2) + y) % 2
                cv.px(x, y, straw[4] if weave == 0 else yellow[3])

    # Spilled pale-gold wild-grain flour dust scattered on the mat around quern lip (x=13..24, y=23..27)
    for fx, fy in ((14, 25), (15, 26), (16, 25), (17, 26), (18, 24), (19, 25), (12, 24)):
        cv.px(fx, fy, cream[5] if (fx + fy) % 2 == 0 else yellow[4])

    # Heavy Volcanic Basalt Saddle-Quern Block (x=4..27, y=7..25)
    # 1) Chiseled porous basalt front & side vertical rock faces (y=13..25)
    for y in range(13, 26):
        arc_bot = 25 - (1 if (x_test := 0) else 0)
        for x in range(4, 28):
            dist_end = min(x - 4, 27 - x)
            if y == 25 and dist_end < 3:
                continue
            if y == 24 and dist_end < 1:
                continue
            if x in (4, 27) or y == 25 or (y == 24 and dist_end < 3):
                cv.px(x, y, stone[0])
            else:
                hn = hnoise(x, y, 31)
                # Faceted hammer-dressed dark volcanic basalt with shadow on right
                if x < 10:
                    cv.px(x, y, stone[3] if hn < 150 else pave[3])
                elif x < 20:
                    cv.px(x, y, pave[2] if hn < 165 else stone[2])
                else:
                    cv.px(x, y, kuro[2] if hn < 170 else pave[1])

    # 2) Deeply Concave 3/4 Grinding Saddle Trough Top Plane (x=5..26, y=7..19)
    # Raised head bolster at left (x=5..9, y=7..16), dished center saddle (x=9..23, y=9..18),
    # and open pouring lip sloping forward-right into the winnowing tray (x=17..25, y=16..20)!
    for y in range(7, 20):
        for x in range(5, 27):
            # Elliptical 3/4 boulder top footprint tilted slightly down-right
            cy_ref = 12.2 + (x - 6) * 0.16 + (1.4 if 10 <= x <= 21 else 0.0)
            ry_ref = 4.8 if x < 10 else (4.5 if x <= 22 else 3.6)
            dy_n = (y - cy_ref) / ry_ref
            if abs(dy_n) <= 1.0:
                if abs(dy_n) > 0.84 or x in (5, 26):
                    # Crisp dark stone outer contour & sunlit inner bevel of saddle-quern
                    cv.px(x, y, stone[0] if (abs(dy_n) > 0.90 or x in (5, 26) or dy_n > 0.45) else stone[5])
                else:
                    # Smooth abraded concave grinding basin coated with golden-cream crushed meal!
                    trough_d = abs(dy_n) + abs(x - 16.0) / 14.0
                    if trough_d < 0.62:
                        cv.px(x, y, cream[6] if (x + y) % 3 == 0 else yellow[5])
                    elif trough_d < 0.88:
                        cv.px(x, y, yellow[4] if dy_n < 0 else cream[4])
                    else:
                        cv.px(x, y, stone[4] if dy_n < 0 else stone[3])

    # 3) Two-Handed Cylindrical Stone Mulling Roller ("mano") across upper saddle (x=9..21, y=9..13)
    for y in range(9, 14):
        for x in range(9, 22):
            if y in (9, 13) and x in (9, 21):
                continue
            if x in (9, 21) or y in (9, 13):
                cv.px(x, y, stone[0] if y >= 12 else stone[2])
            elif y == 10:
                cv.px(x, y, conc[6] if x < 17 else conc[5])
            elif y == 11:
                cv.px(x, y, conc[4] if (x + y) % 2 == 0 else cream[5])  # Flour clinging to roller
            else:
                cv.px(x, y, conc[2] if x > 15 else stone[3])


def _draw_quern_winnowing_tray_and_ochre_jars(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    cream = pal.ramp("cream")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    roof = pal.ramp("rooftile")
    dwood = pal.ramp("darkwood")

    # Shallow Coiled-Reed Winnowing Tray at Front-Center-Right catching ground meal (x=17..33, y=18..29)
    for y in range(18, 30):
        for x in range(17, 34):
            nx = (x - 25.0) / 8.2
            ny = (y - 23.6) / 5.2
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.84:
                    cv.px(x, y, cha[0] if ny > 0.2 else straw[1])
                elif d > 0.68:
                    # Coiled stitched basket rim
                    cv.px(x, y, cha[6] if (x + y) % 2 == 0 else straw[5])
                else:
                    # Left half fine cream flour, right half unground golden wild-millet seeds!
                    if nx < -0.05:
                        cv.px(x, y, cream[6] if (x + y) % 3 != 0 else cream[4])
                    elif nx < 0.20:
                        cv.px(x, y, yellow[5] if (x + y) % 2 == 0 else cream[5])
                    else:
                        cv.px(x, y, orange[5] if (x * 3 + y) % 2 == 0 else yellow[4])

    # Tall Globular Painted Red-Ochre Clay Seed Storage Jar at Rear-Right (x=29..42, y=3..21)
    for y in range(3, 22):
        if y <= 6:
            # Flared mouth rim & constricted neck
            hw = 4.2 if y in (4, 5) else 3.5
        else:
            # Plump globular amphora belly peaking at y=13
            belly_t = math.sin(math.pi * (y - 6) / 16.0)
            hw = 3.6 + 3.0 * belly_t
        xl = int(round(35.5 - hw))
        xr = int(round(35.5 + hw))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (3, 21):
                cv.px(x, y, aka[0])
            elif y in (4, 5):
                # 3/4 Open Jar Mouth brimming with golden wild grain seeds!
                if x in (xl + 1, xr - 1):
                    cv.px(x, y, aka[5])
                else:
                    cv.px(x, y, orange[5] if (x + y) % 2 == 0 else yellow[5])
            elif y == 6:
                cv.px(x, y, aka[6] if x < 36 else aka[4])
            elif y == 7:
                # Braided rawhide neck cord
                cv.px(x, y, straw[5] if x % 2 == 0 else cha[4])
            elif 10 <= y <= 13:
                # Tribal geometric cream-and-charcoal chevron band around jar shoulder (zero text!)
                zig = abs(((x - 30) % 4) - 2)
                if (y - 10) == zig:
                    cv.px(x, y, cream[6] if x < 38 else cream[4])
                elif (y - 10) == zig + 1:
                    cv.px(x, y, dwood[1])
                else:
                    cv.px(x, y, red[4] if x < 36 else aka[3])
            else:
                # Warm burnished red-ochre clay shading (top-left highlight -> bottom-right shade)
                rel_x = (x - 35.5) / max(hw, 1.0)
                if rel_x < -0.35 and y < 16:
                    cv.px(x, y, aka[6] if rel_x < -0.55 else roof[5])
                elif rel_x < 0.25:
                    cv.px(x, y, red[4] if y < 17 else aka[4])
                else:
                    cv.px(x, y, aka[2] if rel_x < 0.65 else aka[1])

    # Squat Front Wide-Mouth Red-Ochre Meal Pot + Carved Bone Scoop (x=35..45, y=14..27)
    for y in range(15, 28):
        belly = math.sin(math.pi * (y - 14) / 14.0)
        hw = 3.4 + 1.8 * belly
        xl = int(round(40.0 - hw))
        xr = int(round(40.0 + hw))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (15, 27):
                cv.px(x, y, aka[0])
            elif y in (16, 17):
                # Open mouth filled with ground white-gold flour
                cv.px(x, y, cream[6] if x < 41 else yellow[4])
            elif y == 21:
                cv.px(x, y, cream[5] if x % 2 == 0 else dwood[1])
            else:
                cv.px(x, y, aka[5] if x < 39 else (red[3] if x < 42 else aka[2]))
    # Carved mammoth-bone flour scoop handle sticking diagonally out of front pot (x=41..44, y=12..16)
    cv.line(41, 16, 44, 13, cream[6])
    cv.line(42, 16, 45, 13, cream[2])
    cv.px(44, 12, cream[0])


def build_stone_grain_quern(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_quern_reed_mat_and_saddle_stone(cv, pal)
    _draw_quern_winnowing_tray_and_ochre_jars(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. pr-f18-prop-raptor-bamboo-cage.png (4x3 = 64x48px, type: "prop")
#    Heavy Liana-Lashed Log & Bamboo Capture Cage with cocked guillotine
#    drop-gate, carved bone latch & hanging raw meat bait hook inside.
# ===========================================================================


def _draw_raptor_cage_back_and_bait_hook(cv: PixelCanvas, pal: PaletteBank) -> None:
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    straw = pal.ramp("straw")
    midori = pal.ramp("midori")
    foliage = pal.ramp("foliage")
    cream = pal.ramp("cream")
    red = pal.ramp("red")
    brick = pal.ramp("brick")
    pink = pal.ramp("pink")

    # Grounded 2-tone contact shadow under rectangular 3/4 capture cage
    cv.contact_shadow_ellipse(33.5, 42.8, 27.0, 4.0, asphalt[0], pave[1])

    # Lashed Log & Fern-Bedding Interior Floor Platform (x=9..55, y=31..42)
    for y in range(31, 43):
        skew = (37 - y) // 2 if y < 37 else 0
        xl = 9 + max(0, skew)
        xr = 55 - max(0, (y - 38))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 42:
                cv.px(x, y, dwood[0])
            elif y >= 40:
                # Heavy base sill logs along front bottom
                cv.px(x, y, wood[3] if x % 6 != 0 else straw[4])
            else:
                # Dark recessed cage floor scattered with crushed fern leaves & dry straw
                hn = hnoise(x, y, 41)
                if hn < 38:
                    cv.px(x, y, foliage[2])
                elif hn < 72:
                    cv.px(x, y, straw[2])
                else:
                    cv.px(x, y, dwood[1] if y < 36 else dwood[2])

    # Rear-wall shaded vertical bamboo bars (x=14..52, y=10..33) creating deep 3/4 cage parallax
    for bx in range(15, 53, 4):
        for y in range(10, 34):
            cv.px(bx, y, midori[0])
            cv.px(bx + 1, y, midori[2] if y % 5 != 0 else straw[2])
    # Rear middle horizontal bamboo tie-rail (x=13..53, y=21..22)
    cv.hline(13, 53, 21, midori[2])
    cv.hline(13, 53, 22, dwood[0])

    # --- Hanging Primeval Raw Meat Haunch & Carved Bone Bait Hook Inside Right-Center (x=33..45, y=15..34) ---
    # Braided liana trigger cord descending from roof latch to curved ivory bone hook (x=39, y=14..22)
    for y in range(14, 21):
        cv.px(39, y, straw[5] if y % 2 == 0 else straw[3])
        cv.px(40, y, dwood[0])
    # Carved ivory bone hook curving through top of meat haunch (x=37..41, y=20..24)
    cv.hline(38, 40, 20, cream[6])
    cv.px(37, 21, cream[6])
    cv.px(37, 22, cream[4])
    cv.px(41, 21, cream[3])

    # Thick Marbled Primeval Red Meat Leg Haunch with Exposed White Marrow Bone!
    # Protruding femur bone knuckle at top-right (x=41..44, y=21..24) and bottom tip (x=36..38, y=33..35)
    cv.hline(42, 44, 21, cream[6])
    cv.hline(41, 44, 22, cream[5])
    cv.px(44, 23, cream[3])
    for y in range(23, 34):
        for x in range(34, 44):
            nx = (x - 38.8) / 4.4
            ny = (y - 28.0) / 5.2
            if math.hypot(nx, ny) <= 1.0:
                if abs(nx) > 0.78 or abs(ny) > 0.82:
                    cv.px(x, y, red[0])
                elif (x - y) % 5 == 0 and nx < 0.3:
                    # Creamy-pink fat marbling streak across raw meat!
                    cv.px(x, y, pink[5] if nx < 0 else pink[4])
                elif nx < -0.15 and ny < 0.2:
                    cv.px(x, y, red[5])
                elif nx < 0.35:
                    cv.px(x, y, red[3] if ny < 0.3 else brick[4])
                else:
                    cv.px(x, y, red[1])
    # Lower cut marrow bone ring at bottom of meat haunch (x=37..39, y=33..34)
    cv.hline(37, 39, 33, cream[6])
    cv.px(38, 34, red[3])


def _draw_raptor_cage_roof_bars_and_drop_gate(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    midori = pal.ramp("midori")
    green = pal.ramp("green")
    cream = pal.ramp("cream")
    yellow = pal.ramp("yellow")
    stone = pal.ramp("stone")
    red = pal.ramp("red")

    # Rear-left & rear-right 3/4 corner log posts anchoring roof plane (x=12..14, x=50..52, y=7..18)
    for rpx in (12, 50):
        for y in range(7, 19):
            cv.px(rpx, y, dwood[0])
            cv.px(rpx + 1, y, cedar[4] if y > 7 else cedar[6])
            cv.px(rpx + 2, y, dwood[0])

    # 1) Generous 3/4 Top Bamboo-and-Log Roof Grid (y=8..18, rear x=13..52 -> front x=8..56)
    for r_idx, ry_rear in enumerate((9, 11, 13, 15, 17)):
        xl = 13 - r_idx
        xr = 52 + r_idx
        for x in range(xl, xr + 1):
            node = (x % 7 == r_idx % 3)
            cv.px(x, ry_rear, straw[5] if node else (midori[6] if r_idx < 3 else midori[5]))
            if r_idx in (0, 4):
                cv.px(x, ry_rear + (1 if r_idx == 4 else -1), midori[0])
    # 5 transverse roof cross-braces connecting back rail to front rail + liana X-lashings
    for tx_rear, tx_front in ((15, 11), (25, 22), (35, 34), (44, 45), (51, 54)):
        cv.line(tx_rear, 9, tx_front, 18, cedar[4])
        cv.line(tx_rear + 1, 9, tx_front + 1, 18, wood[1])
        for ky in (9, 13, 17):
            kx = int(round(tx_rear + (tx_front - tx_rear) * ((ky - 9) / 8.0)))
            cv.px(kx, ky, straw[5])
            cv.px(kx + 1, ky, cha[3])

    # 2) Front-Right Cage Face: Spaced Giant Green-Bamboo Bars framing the Meat Bait Window (x=31,35,44,49)
    for bx in (31, 35, 44, 49):
        for y in range(18, 42):
            node = (y % 6 == 1)
            cv.px(bx - 1, y, midori[0])
            cv.px(bx, y, straw[5] if node else green[4])
            cv.px(bx + 1, y, cha[3] if node else midori[3])
    # Horizontal lower lash-band across front-right bars at y=35..36 (below meat bait for crisp readability!)
    for x in range(28, 56):
        liana = x in (31, 35, 44, 49)
        cv.px(x, 35, straw[5] if liana else midori[5])
        cv.px(x, 36, cha[2] if liana else midori[1])

    # 3) Heavy Hardwood Corner Log Posts & Stone Ground Wedges (x=7..10, x=26..29, x=54..57)
    for px0, top_y in ((7, 3), (26, 3), (54, 15)):
        for y in range(top_y, 44):
            cv.px(px0, y, dwood[0])
            cv.px(px0 + 1, y, cedar[5] if y % 5 != 0 else straw[4])
            cv.px(px0 + 2, y, wood[3])
            cv.px(px0 + 3, y, dwood[0])
        # Cut log end top plane on each vertical post
        cv.hline(px0 + 1, px0 + 2, top_y, cedar[6])
        cv.hline(px0 - 1, px0 + 4, 43, stone[3])
        cv.hline(px0 - 1, px0 + 4, 44, stone[0])

    # 4) Raised Guillotine Drop-Gate Frame on Front-Left (x=7..29, y=2..41)
    # Overhead guillotine header beam spanning between tall guide posts (x=7..30, y=4..6)
    for x in range(7, 31):
        cv.px(x, 4, dwood[0])
        cv.px(x, 5, cedar[5] if x % 4 != 0 else straw[5])
        cv.px(x, 6, wood[1])
    # Cocked Bamboo-and-Sharpened-Stake Drop-Gate suspended at y=7..25 (leaving dark open jaws y=26..40 below!)
    for sx in (11, 14, 17, 20, 23):
        for y in range(7, 24):
            cv.px(sx, y, midori[5] if y % 5 != 0 else straw[5])
            cv.px(sx + 1, y, midori[2])
        # Sharpened pale hardwood/bone stake fangs pointing down over open entrance!
        cv.px(sx, 24, cream[5])
        cv.px(sx + 1, 24, cedar[3])
        cv.px(sx, 25, cream[3])
    # Twin horizontal liana-lashed crossbars binding the sliding drop-gate (x=10..25, y=10..11 & y=20..21)
    for gy in (10, 20):
        cv.hline(10, 25, gy, cedar[5])
        cv.hline(10, 25, gy + 1, wood[1])
        for sx in (11, 14, 17, 20, 23):
            cv.px(sx, gy, straw[5])
            cv.px(sx + 1, gy + 1, red[3])  # Red war-cord tie knots on trap gate

    # 5) Carved Ivory Bone Toggle Trigger Latch & Taut Liana Trip-Lever on Roof (x=18..40, y=2..14)
    # Pivoting bone rocker lever from drop-gate rope (x=18,y=3) over fulcrum (x=27,y=4) to bone toggle pin (x=34,y=9)
    cv.line(18, 9, 18, 3, straw[5])  # Hoist cord holding heavy drop-gate up
    cv.line(18, 3, 34, 7, cream[6])  # Carved mammoth-rib lever arm
    cv.line(18, 4, 34, 8, cream[2])
    # Carved notched bone catch-pin & taut trip-line leading down to the meat hook at x=39,y=14!
    for by in range(7, 13):
        cv.px(34, by, cream[6] if by < 10 else yellow[4])
        cv.px(35, by, cream[0])
    cv.px(33, 9, red[4])  # Red ochre warning notch on trigger pin
    cv.line(35, 11, 39, 14, straw[5])


def build_raptor_bamboo_cage(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_raptor_cage_back_and_bait_hook(cv, pal)
    _draw_raptor_cage_roof_bars_and_drop_gate(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. pr-f18-prop-skull-torch-beacon.png (2x3 = 32x48px, type: "prop")
#    Horned Beast Skull & Pitch-Resin Fire Brazier mounted atop a lashed
#    three-pole timber tripod.
# ===========================================================================


def _draw_beacon_tripod_and_brazier_basin(cv: PixelCanvas, pal: PaletteBank) -> None:
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    stone = pal.ramp("stone")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    kuro = pal.ramp("kuro")
    cream = pal.ramp("cream")

    # Grounded 2-tone contact shadow + warm firelight rim on base stones
    cv.contact_shadow_ellipse(16.2, 43.5, 12.2, 3.3, asphalt[0], pave[1])

    # Rear-center 3rd tripod pole drawn first for unmistakable 3-pole 3/4 depth (x=15..16, y=16..41)
    for y in range(16, 42):
        cv.px(15, y, dwood[0])
        cv.px(16, y, wood[3] if y > 28 else dwood[2])
        cv.px(17, y, dwood[0])
    cv.hline(14, 18, 41, stone[2])

    # Mid-height triangular wooden brace & dangling bone/ochre clan fetishes (x=9..22, y=30..35)
    cv.hline(9, 22, 30, dwood[0])
    cv.hline(9, 22, 31, cedar[4])
    cv.hline(9, 22, 32, wood[1])
    for fx in (12, 16, 19):
        cv.px(fx, 33, straw[4])
        cv.px(fx, 34, red[4] if fx == 16 else cream[5])
        cv.px(fx, 35, orange[4] if fx == 16 else cream[3])

    # Front-Left & Front-Right splayed timber tripod poles:
    # Left pole: base (x=5, y=44) -> waist fork (x=11, y=22) -> upper brazier horn (x=8, y=13)
    # Right pole: base (x=26, y=44) -> waist fork (x=20, y=22) -> upper brazier horn (x=23, y=13)
    for side, base_x, waist_x, top_x in ((-1, 5, 11, 8), (1, 26, 20, 23)):
        for y in range(13, 45):
            if y >= 22:
                t = (y - 22) / 22.0
                px_c = int(round(waist_x + (base_x - waist_x) * t))
            else:
                t = (22 - y) / 9.0
                px_c = int(round(waist_x + (top_x - waist_x) * t))
            cv.px(px_c - 1, y, dwood[0])
            cv.px(px_c, y, orange[4] if y < 17 else (cedar[5] if side < 0 else cedar[4]))
            cv.px(px_c + 1, y, wood[3] if side < 0 else wood[2])
            cv.px(px_c + 2, y, dwood[0])
        # Basalt anchor stones wedging front pole feet with subtle warm firelight glint
        cv.hline(base_x - 2, base_x + 3, 43, stone[4])
        cv.px(base_x, 43, orange[3])
        cv.hline(base_x - 2, base_x + 3, 44, stone[2])
        cv.hline(base_x - 2, base_x + 3, 45, stone[0])

    # Cradled Basalt & Baked-Clay Pitch-Resin Fire Brazier Bowl (x=7..24, y=11..18)
    for y in range(11, 19):
        taper = max(0, (y - 14))
        xl = 7 + taper
        xr = 24 - taper
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 18:
                cv.px(x, y, stone[0])
            elif y in (11, 12, 13):
                # 3/4 Open Brazier Rim brimming with bubbling black pine-pitch & incandescent coals!
                if x in (xl + 1, xr - 1):
                    cv.px(x, y, orange[4] if y == 11 else stone[4])
                else:
                    hn = hnoise(x, y, 51)
                    if hn < 85:
                        cv.px(x, y, kuro[0])  # Glossy black boiling pitch tar
                    elif hn < 165:
                        cv.px(x, y, red[4])
                    else:
                        cv.px(x, y, orange[5])
            else:
                # Chiseled dark stone & ochre-clay bowl exterior lit from above
                cv.px(x, y, aka[3] if (y == 15 and x % 3 == 0) else (stone[3] if x < 16 else stone[2]))


def _draw_beacon_horned_skull_and_flames(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    roof = pal.ramp("rooftile")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")
    kuro = pal.ramp("kuro")

    # Heavy rawhide cross-lashing collar behind skull (x=10..21, y=20..24)
    for y in range(20, 25):
        cv.hline(10, 21, y, straw[4] if y % 2 == 0 else cha[3])

    # Sweeping Ribbed Beast Horns curving out and sharply UPWARD at tips (x=2..29, y=10..22)
    for side in (-1, 1):
        for step in range(18):
            t = step / 17.0
            hx = 15.5 + side * (4.5 + 8.6 * math.sin(t * 1.38))
            hy = 20.5 - 1.0 * math.sin(math.pi * t) - 9.2 * (t ** 1.85)
            hr = 1.95 * (1.0 - 0.72 * t)
            ri = max(0, int(round(hr)))
            rib = (step % 3 == 1)
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    d = math.hypot(dx, dy)
                    if d <= hr + 0.35:
                        px_x, px_y = int(round(hx + dx)), int(round(hy + dy))
                        if d >= hr - 0.40 and ri >= 1:
                            cv.px(px_x, px_y, straw[0])
                        elif step >= 15:
                            cv.px(px_x, px_y, cream[5] if dy <= 0 else straw[1])
                        elif rib:
                            cv.px(px_x, px_y, cha[3] if dy >= 0 else straw[3])
                        else:
                            cv.px(px_x, px_y, straw[5] if dy < 0 else straw[2])

    # Sculpted 3/4 Bleached Beast Cranium, Brow Ridge, Eye Sockets & Teeth (x=9..22, y=17..29)
    for y in range(17, 30):
        if y <= 22:
            hw = 4 + (y - 17) * 0.55
        else:
            hw = max(2.0, 6.8 - (y - 22) * 0.68)
        xl = int(round(15.5 - hw))
        xr = int(round(15.5 + hw))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (17, 29):
                cv.px(x, y, cream[0] if y > 18 else orange[3])
            elif y == 18:
                # Warm golden firelight dancing across top brow of skull!
                cv.px(x, y, roof[6] if 13 <= x <= 18 else cream[6])
            elif x < 15:
                cv.px(x, y, cream[6] if y < 24 else cream[5])
            elif x <= 17:
                cv.px(x, y, kinari[4] if y < 25 else cream[4])
            else:
                cv.px(x, y, cream[3] if y < 25 else cream[2])

    # Hollow dark eye sockets (x=11..13 & x=18..20, y=22..24) + nasal cavity (x=15..16, y=25..27)
    for ex0 in (11, 18):
        for ey in range(22, 25):
            for ex in range(ex0, ex0 + 3):
                cv.px(ex, ey, dwood[0] if ey < 24 else cream[1])
    cv.vline(15, 25, 27, dwood[0])
    cv.vline(16, 25, 27, dwood[1])
    # Serrated upper jaw teeth at y=28 (x=13..18) + red-ochre clan war diamond on forehead (y=19..21)
    for tx in range(13, 19):
        cv.px(tx, 28, cream[6] if tx % 2 == 1 else dwood[1])
    cv.px(15, 19, red[4])
    cv.px(16, 19, red[4])
    cv.hline(14, 17, 20, red[3])
    cv.px(15, 20, orange[5])
    cv.hline(15, 16, 21, red[2])

    # Roaring Multi-Tongue Pitch-Resin Beacon Flame (x=8..23, y=1..12) + Smoke & Sparks!
    # Outer crimson-vermilion flame silhouette (3 distinct flickering tongues: left x=11, tall center x=16, right x=20)
    for y in range(2, 13):
        for x in range(8, 24):
            # Sum of 3 upward-tapering flame lobes
            u_c = max(0.0, 1.0 - abs(x - 15.8 - (0.6 if y in (5, 6) else -0.4 if y in (3, 4) else 0.0)) / (1.2 + (y - 2) * 0.52))
            u_l = max(0.0, 0.85 - abs(x - 11.2) / (0.8 + max(0, y - 5) * 0.48)) if y >= 5 else 0.0
            u_r = max(0.0, 0.85 - abs(x - 20.2) / (0.8 + max(0, y - 6) * 0.48)) if y >= 6 else 0.0
            heat = max(u_c, u_l, u_r)
            if heat > 0.10:
                if heat > 0.74 and y >= 7:
                    cv.px(x, y, white[6])
                elif heat > 0.54 and y >= 5:
                    cv.px(x, y, roof[6] if (x + y) % 2 == 0 else yellow[5])
                elif heat > 0.36:
                    cv.px(x, y, orange[5] if y >= 6 else orange[4])
                elif heat > 0.22:
                    cv.px(x, y, red[4] if y >= 5 else red[3])
                else:
                    # Crisp deep crimson-maroon flame silhouette edge so fire pops on light & dark maps!
                    cv.px(x, y, red[1])

    # Rising incandescent ember sparks & dark pitch-resin smoke wisps at very top (y=1..5)
    cv.px(16, 1, orange[5])
    cv.px(13, 2, roof[6])
    cv.px(20, 3, red[4])
    cv.px(10, 3, kuro[2])
    cv.px(11, 2, kuro[3])
    cv.px(22, 4, kuro[2])


def build_skull_torch_beacon(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 48)
    _draw_beacon_tripod_and_brazier_basin(cv, pal)
    _draw_beacon_horned_skull_and_flames(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. pr-f18-prop-water-gourd-cistern.png (3x3 = 48x48px, type: "prop")
#    Carved Hollowed Giant Tortoise-Shell / Stone Rain Basin fed by bamboo
#    aqueduct spout with tied bottle-neck drinking gourds.
# ===========================================================================


def _draw_cistern_cradle_and_tortoise_basin(cv: PixelCanvas, pal: PaletteBank) -> None:
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    stone = pal.ramp("stone")
    moss = pal.ramp("moss")
    midori = pal.ramp("midori")
    cha = pal.ramp("cha")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    white = pal.ramp("white")

    # Grounded 2-tone contact shadow under tortoise-shell basin & bamboo stand
    cv.contact_shadow_ellipse(24.5, 42.5, 19.8, 3.8, asphalt[0], pave[1])

    # Mossy Chiseled Basalt Stone Cradle Plinth supporting the giant shell (x=6..36, y=33..44)
    cradle_blocks = [
        (9, 39, 5, 4),
        (16, 41, 5, 3),
        (25, 41, 5, 3),
        (32, 39, 5, 4),
    ]
    for bcx, bcy, brx, bry in cradle_blocks:
        for dy in range(-bry, bry + 1):
            for dx in range(-brx, brx + 1):
                if (dx / (brx + 0.4)) ** 2 + (dy / (bry + 0.4)) ** 2 <= 1.0:
                    px_x, px_y = bcx + dx, bcy + dy
                    if dy == bry or abs(dx) == brx:
                        cv.px(px_x, px_y, stone[0])
                    elif dy <= -1 and (px_x + px_y) % 2 == 0:
                        # Lush damp emerald moss cushion where shell rests on basalt!
                        cv.px(px_x, px_y, moss[3] if dx <= 0 else moss[2])
                    else:
                        cv.px(px_x, px_y, stone[4] if (dx < 0 and dy < 1) else (stone[3] if dx <= 1 else stone[1]))

    # Inverted Giant Prehistoric Tortoise-Shell Rain Basin (x=4..37, y=18..39)
    # 1) Rounded Hexagonal-Scute Exterior Carapace Bowl (y=24..39, x=4..37)
    for y in range(24, 40):
        for x in range(4, 38):
            nx = (x - 20.5) / 16.8
            ny = (y - 24.5) / 14.5
            if ny >= 0 and math.hypot(nx, ny) <= 1.0:
                d = math.hypot(nx, ny)
                if d > 0.90:
                    cv.px(x, y, midori[0])
                else:
                    # Polygonal tortoise carapace scute seams every ~7px horizontally & arched growth rings!
                    scute_u = (x - 5 + (y - 25) // 2) % 7
                    scute_v = (y - 25) % 5
                    is_seam = (scute_u == 0) or (scute_v == 0 and y > 26)
                    if is_seam:
                        cv.px(x, y, midori[1] if nx < 0.2 else midori[0])
                    elif scute_u in (2, 3) and scute_v in (2, 3) and nx < 0.35:
                        # Warm olive-amber keratin scute center boss
                        cv.px(x, y, cha[5] if nx < -0.1 else midori[5])
                    elif nx < -0.25:
                        cv.px(x, y, midori[5] if ny < 0.55 else midori[4])
                    elif nx < 0.35:
                        cv.px(x, y, midori[4] if ny < 0.50 else midori[3])
                    else:
                        cv.px(x, y, midori[2] if ny < 0.60 else midori[1])

    # 2) Generous 3/4 Open Hollowed Rim & Crystal Rainwater Pool (x=5..36, y=18..29)
    for y in range(18, 30):
        for x in range(5, 37):
            nx = (x - 20.5) / 15.8
            ny = (y - 23.6) / 5.6
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.85:
                    # Scalloped bone-and-keratin marginal shell rim notches!
                    notch = ((x + y) % 3 == 0)
                    if ny > 0.35:
                        cv.px(x, y, midori[0] if d > 0.93 else (straw[5] if notch else cream[4]))
                    else:
                        cv.px(x, y, midori[1] if d > 0.93 else (cream[6] if notch else straw[5]))
                elif d > 0.72:
                    # Carved pale bone inner wall above waterline
                    cv.px(x, y, cream[3] if ny < 0 else cream[5])
                else:
                    # Luminous turquoise-cerulean rainwater with delicate oval splash ripples around (x=23, y=23)!
                    rd = math.hypot((x - 23.0) / 1.45, (y - 23.2) / 0.85)
                    if 2.3 <= rd <= 2.85 or 4.8 <= rd <= 5.35:
                        cv.px(x, y, white[6] if (rd < 3.0 and y >= 23) else glass[6])
                    elif ny < -0.28:
                        cv.px(x, y, glass[3] if nx > 0 else teal[3])  # Shaded north inner rim reflection
                    elif rd < 1.15:
                        cv.px(x, y, white[6] if x == 23 else glass[6])
                    else:
                        cv.px(x, y, glass[5] if (nx + ny) < 0.05 else teal[4])


def _draw_cistern_bamboo_spout_and_gourds(cv: PixelCanvas, pal: PaletteBank) -> None:
    midori = pal.ramp("midori")
    green = pal.ramp("green")
    foliage = pal.ramp("foliage")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    wood = pal.ramp("wood")
    glass = pal.ramp("glass")
    white = pal.ramp("white")

    # Twin Vertical Lashed Giant-Bamboo Stand Posts on Right-Rear (x=34..36 & x=41..43, y=5..41)
    for bx, top_y, bot_y in ((34, 8, 37), (41, 5, 41)):
        for y in range(top_y, bot_y + 1):
            node = (y % 6 == 2)
            cv.px(bx, y, midori[0])
            cv.px(bx + 1, y, straw[5] if node else green[4])
            cv.px(bx + 2, y, midori[3] if not node else cha[3])
            cv.px(bx + 3, y, midori[0])
    # Horizontal bamboo cross-brace with liana tie (x=34..44, y=19..20)
    cv.hline(34, 44, 19, straw[5])
    cv.hline(34, 44, 20, midori[2])

    # Broad Primeval Taro-Leaf Rainwater Collector Funnel atop Bamboo Stand (x=32..46, y=2..9)
    for y in range(2, 10):
        for x in range(32, 47):
            nx = (x - 39.2) / 7.2
            ny = (y - 5.5) / 3.6
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.82:
                    cv.px(x, y, foliage[0])
                elif abs(ny) < 0.35 and abs(nx) < 0.45:
                    # Dewdrop rainwater pool inside funnel leaf
                    cv.px(x, y, glass[6] if nx < 0 else glass[4])
                else:
                    cv.px(x, y, green[5] if (nx + ny) < -0.2 else (foliage[5] if nx < 0.2 else foliage[3]))

    # Diagonal Split-Bamboo Aqueduct Spout channeling water from collector (x=39,y=8) to lip (x=23,y=15)!
    for x in range(23, 40):
        t = (39 - x) / 16.0
        sy = int(round(8.5 + 6.5 * t))
        node = (x % 5 == 0)
        cv.px(x, sy - 1, midori[0])
        cv.px(x, sy, white[6] if x % 3 == 0 else glass[5])  # Sparkling open water channel inside split bamboo!
        cv.px(x, sy + 1, straw[5] if node else midori[5])
        cv.px(x, sy + 2, midori[1])
    # Liana rope sling suspending bamboo spout from left bamboo post (x=35, y=8..12)
    cv.vline(35, 8, 12, straw[5])

    # Live Falling Water Stream & Droplets pouring from spout tip (x=22..23, y=15..23) into shell basin!
    for wy in range(15, 24):
        cv.px(23, wy, white[6] if wy % 2 == 0 else glass[6])
        if wy in (16, 19, 22):
            cv.px(22, wy, glass[5])
    # Splash crown droplets above water surface
    cv.px(21, 21, white[6])
    cv.px(25, 21, glass[6])

    # --- Tied Bottle-Neck Calabash Drinking Gourds (2 hanging on right stand + 1 dipper gourd at front-left) ---
    def draw_calabash_gourd(gcx: int, top_y: int) -> None:
        # Wooden cork stopper + red sinew hanging cord
        cv.px(gcx, top_y - 2, straw[4])
        cv.px(gcx, top_y - 1, wood[4])
        cv.hline(gcx - 1, gcx + 1, top_y, red[4])
        # Upper small bulb (top_y+1..top_y+2)
        for dy in (1, 2):
            for dx in (-1, 0, 1):
                cv.px(gcx + dx, top_y + dy, cha[0] if abs(dx) == 1 and dy == 1 else (orange[5] if dx <= 0 else orange[3]))
        # Constricted red-cord waist (top_y+3)
        cv.hline(gcx - 1, gcx + 1, top_y + 3, red[3])
        # Plump lower golden-ochre gourd belly (top_y+4..top_y+8)
        for dy in range(4, 9):
            hw = 2 if dy in (4, 8) else 3
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw or dy == 8:
                    cv.px(gcx + dx, top_y + dy, cha[0])
                elif dx < 0 and dy <= 6:
                    cv.px(gcx + dx, top_y + dy, cha[7] if (dx == -1 and dy == 5) else orange[5])
                else:
                    cv.px(gcx + dx, top_y + dy, orange[4] if dx <= 0 else cha[4])

    # Two gourds tied to the bamboo frame on right (x=38, y=22 and x=43, y=27)
    draw_calabash_gourd(38, 22)
    draw_calabash_gourd(43, 27)
    # Third gourd + carved half-gourd water ladle resting against front-left stone cradle (x=9, y=34)
    draw_calabash_gourd(8, 35)
    # Half-gourd dipper handle & water-filled scoop resting on left rim (x=11..16, y=24..27)
    cv.line(11, 27, 15, 24, cha[6])
    cv.line(11, 28, 15, 25, cha[2])


def build_water_gourd_cistern(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_cistern_cradle_and_tortoise_basin(cv, pal)
    _draw_cistern_bamboo_spout_and_gourds(cv, pal)
    return cv.to_image()


# ===========================================================================
# Staging Verification & CLI Entrypoint
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pr-f18-prop-amber-barter-stall.png", (64, 48), build_amber_barter_stall),
    ("pr-f18-prop-fish-drying-rack.png", (64, 48), build_fish_drying_rack),
    ("pr-f18-prop-stone-grain-quern.png", (48, 32), build_stone_grain_quern),
    ("pr-f18-prop-raptor-bamboo-cage.png", (64, 48), build_raptor_bamboo_cage),
    ("pr-f18-prop-skull-torch-beacon.png", (32, 48), build_skull_torch_beacon),
    ("pr-f18-prop-water-gourd-cistern.png", (48, 48), build_water_gourd_cistern),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f24_prehistoric_props_b_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0:
                failed += 1
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )
            staged_files.append(stage_path)

            if preview_4x_dir is not None:
                preview_4x_dir.mkdir(parents=True, exist_ok=True)
                up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
                up.save(preview_4x_dir / filename, format="PNG")

        if failed:
            print(f"F24 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F24 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate F24 Prehistoric Camp Props B (6 PNGs)")
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Target output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path (prehistoric.json)",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
