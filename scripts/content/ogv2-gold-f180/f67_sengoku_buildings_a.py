#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F67) — Sengoku-Edo Hero Buildings A.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/sengoku-edo.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
crisp pure Himeji white `shikkui` plaster (`white` & `coolwhite`, ZERO yellow cast!),
smoked silver-charcoal `ibushi-kawara` fluted roof tiles, cool `ishigaki` granite
masonry, `namako-kabe` diamond-tiled fireproof walls, and strict Mode-1 (`방식 1`)
Japanese Kamon & Pictogram plaques/noren (ZERO Kanji/Kana/Hangul/English text anywhere).

Generates 4 Hero Buildings (280-410 lines per sprite):
  1. se-f18-bld-tenshu-castle-keep.png       (8x9 = 128x144px, signSlot: dx=3, dy=6, w=2, h=1)
  2. se-f18-bld-samurai-bukeyashiki-gate.png (8x6 = 128x96px,  signSlot: dx=3, dy=3, w=2, h=1)
  3. se-f18-bld-katana-swordsmith-kajiya.png (6x6 =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  4. se-f18-bld-sake-brewery-sakagura.png    (7x6 = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "meta_f67.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas locked to `sengoku-edo.json` material ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_edo_contact_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Soft 2-step cool slate contact shadow anchored beneath stone plinths."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x - x0 + y - y0 < 2) or (x1 - x + y1 - y < 2):
                continue
            edge = min(x - x0, x1 - x, y1 - y)
            tone = 0 if (y <= y0 + 2 and edge >= 2) else 1
            cv.p_under(x, y, C("pavement", tone))


def draw_namako_kabe_panel(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, sun_limit_x: int
) -> None:
    """Authentic Edo `namako-kabe` diagonal charcoal slate tiles + raised white shikkui ribs."""
    cv.rect(x0, y0, x1, y1, C("kuro", 0))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            u = (x + y) % 8
            v = (x - y) % 8
            sun = x < sun_limit_x
            if u == 0 or v == 0:
                cv.p(x, y, C("white", 6 if sun else 5))
            elif u == 1 or v == 7:
                cv.p(x, y, C("coolwhite", 3 if sun else 2))
            else:
                n = _hnoise(x // 4, y // 4, 19) % 3
                tone = 2 + (1 if (u in (2, 3) and sun) else 0) - (1 if n == 0 else 0)
                cv.p(x, y, C("ibushi", max(1, min(4, tone))))
    cv.hline(x0, x1, y0, C("stone", 1))
    cv.hline(x0, x1, y1, C("kuro", 0))


def draw_chochin_lantern(cv: Canvas, cx: int, top_y: int, crest_col: Color) -> None:
    """Samurai gate/shop paper lantern (`takachochin`) with mon dot — zero text."""
    cv.p(cx, top_y, C("darkwood", 1))
    cv.hline(cx - 1, cx + 1, top_y + 1, C("kuro", 1))
    for dy in range(2, 8):
        hw = 2 if dy in (3, 4, 5, 6) else 1
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw:
                cv.p(cx + dx, top_y + dy, C("stone", 2 if dx < 0 else 1))
            elif dy % 2 == 0:
                cv.p(cx + dx, top_y + dy, C("white", 6 if dx <= 0 else 5))
            else:
                cv.p(cx + dx, top_y + dy, C("coolwhite", 4))
    cv.p(cx, top_y + 4, crest_col)
    cv.p(cx, top_y + 5, crest_col)
    cv.hline(cx - 1, cx + 1, top_y + 8, C("kuro", 1))


# ==============================================================================
# 1. SENGOKU DAIMYO TENSHUKAKU CASTLE KEEP (8x9 tiles = 128x144px)
#    signSlot: {"dx": 3, "dy": 6, "w": 2, "h": 1} -> x=48..79, y=96..111
# ==============================================================================
def build_tenshu_castle_keep() -> Canvas:
    cv = Canvas(128, 144)

    # ------------------------------------------------------------------
    # A. Ground Shadow & Battered `Ogi-no-Kobai` Ishigaki Foundation (y=101..142)
    # ------------------------------------------------------------------
    draw_edo_contact_shadow(cv, 4, 135, 123, 142)

    for y in range(103, 140):
        t = (y - 103) / 36.0
        # Classic concave fan-slope (`ogi-no-kobai`) batter widening toward base
        spread = int(round((t ** 1.35) * 9.0))
        x0 = 15 - spread
        x1 = 112 + spread
        course = (y - 103) // 5
        ry = (y - 103) % 5
        stagger = ((course * 7) + 3) % 13
        quoin_w = 9 if course % 2 == 0 else 6

        for x in range(x0, x1 + 1):
            dist_l = x - x0
            dist_r = x1 - x
            if dist_l == 0 or dist_r == 0 or y == 139:
                cv.p(x, y, C("stone", 0))
                continue

            # Interlocked `sangi-zumi` corner quoins (long-short dressed granite)
            if dist_l <= quoin_w or dist_r <= quoin_w:
                is_left = dist_l <= quoin_w
                in_mortar = ry == 0 or (dist_l == quoin_w if is_left else dist_r == quoin_w)
                if in_mortar:
                    cv.p(x, y, C("stone", 1))
                elif ry == 1 and is_left:
                    cv.p(x, y, C("concrete", 6))
                else:
                    base = 5 if is_left else 3
                    cv.p(x, y, C("stone", base - (1 if ry == 4 else 0)))
                continue

            # Polygonal `uchikomi-hagi` granite field blocks + subtle moss near foot
            joint_x = (x + stagger + (_hnoise(x // 9, course, 11) % 3) - 1) % 11
            if ry == 0 or joint_x == 0:
                if y >= 129 and _hnoise(x, course, 43) % 5 == 0:
                    cv.p(x, y, C("moss", 2))
                else:
                    cv.p(x, y, C("stone", 1 if x < 84 else 0))
            else:
                blk_n = _hnoise((x + stagger) // 11, course, 29) % 4
                sun = 1 if (x < 74 and ry == 1) else 0
                shade = -1 if (x > 92 or ry == 4) else 0
                if y >= 132 and blk_n == 0 and ry >= 3 and _hnoise(x, y, 71) % 4 == 0:
                    cv.p(x, y, C("moss", 3))
                elif blk_n == 1:
                    tone = max(2, min(6, 3 + sun + shade))
                    cv.p(x, y, C("concrete", tone))
                else:
                    tone = max(2, min(6, 3 + (blk_n % 2) + sun + shade))
                    cv.p(x, y, C("stone", tone))

    # Top Ishigaki stone coping + pure-white `shikkui` embrasure parapet (`y=100..103`)
    cv.hline(14, 113, 102, C("stone", 5))
    cv.hline(14, 113, 103, C("stone", 2))
    for px0, px1 in ((15, 45), (82, 112)):
        cv.rect(px0, 99, px1, 101, C("white", 5 if px0 < 50 else 4))
        cv.hline(px0 - 1, px1 + 1, 98, C("ibushi", 2))
        cv.hline(px0, px1, 99, C("white", 6 if px0 < 50 else 5))
        for sx in range(px0 + 5, px1 - 3, 8):
            cv.rect(sx, 100, sx + 1, 101, C("kuro", 1))

    # ------------------------------------------------------------------
    # B. Iron-Studded `Kurogane-Mon` South Castle Gate (`dx=3..4`, `x=44..83, y=109..141`)
    # ------------------------------------------------------------------
    cv.rect(44, 110, 83, 139, C("stone", 0))
    # Dressed granite portal jambs
    for y in range(111, 139):
        c_tone_l = 5 if (y - 111) % 6 != 0 else 2
        c_tone_r = 3 if (y - 111) % 6 != 0 else 1
        cv.rect(45, y, 48, y, C("stone", c_tone_l))
        cv.rect(79, y, 82, y, C("stone", c_tone_r))

    # Massive keyaki gate frame & `kabuki` lintel beam (`x=48..79, y=111..138`)
    cv.rect(48, 111, 79, 115, C("darkwood", 1))
    cv.hline(48, 79, 112, C("wood", 3))
    cv.hline(48, 79, 114, C("kuro", 1))
    cv.rect(49, 115, 51, 138, C("darkwood", 2))
    cv.rect(76, 115, 78, 138, C("darkwood", 1))

    # Double iron-strapped & iron-studded armored doors (`x=52..75, y=116..138`)
    for y in range(116, 139):
        strap = (y - 116) % 5 in (0, 1)
        for x in range(52, 76):
            if x in (63, 64):
                cv.p(x, y, C("kuro", 0))
            elif strap:
                stud = (x - 52) % 4 == 2 and (y - 116) % 5 == 0
                if stud:
                    cv.p(x, y, C("steel", 5 if x < 64 else 4))
                else:
                    cv.p(x, y, C("kuro", 2 if x < 64 else 1))
            else:
                plank = (x - 52) % 3
                cv.p(x, y, C("wood", (3 if plank == 0 else 2) if x < 64 else 1))

    # Twin gilded brass ring-knockers (`hachiyo-kanagu`, cx=59 & cx=68, y=126..129)
    for kx in (59, 68):
        cv.rect(kx - 1, 126, kx + 1, 128, C("orange", 4))
        cv.p(kx, 126, C("orange", 5))
        cv.p(kx, 128, C("kuro", 0))

    # Stepped granite castle threshold treads (`x=45..82, y=138..142`)
    for step_i, sy in enumerate((138, 140, 141)):
        sx0, sx1 = 47 - step_i, 80 + step_i
        cv.hline(sx0, sx1, sy, C("stone", 5 if step_i < 2 else 4))
        if sy + 1 <= 142:
            cv.hline(sx0, sx1, sy + 1, C("stone", 2 if step_i < 2 else 0))

    draw_chochin_lantern(cv, 42, 115, C("orange", 4))
    draw_chochin_lantern(cv, 85, 115, C("orange", 4))

    # ------------------------------------------------------------------
    # C. Mode-1 Golden Daimyo Kamon Plaque (`signSlot`: dx=3, dy=6, w=2, h=1 -> x=48..79, y=96..111)
    #    Pictogram: Golden Triple-Hollyhock / Daimyo Folding-Fan Crest (ZERO text!)
    # ------------------------------------------------------------------
    cv.rect(48, 97, 79, 109, C("kuro", 0))
    cv.rect(49, 98, 78, 108, C("orange", 3))
    cv.hline(49, 78, 98, C("orange", 5))
    cv.vline(49, 98, 108, C("orange", 4))
    cv.rect(51, 100, 76, 106, C("kuro", 1))
    for cx_k, cy_k in ((50, 99), (77, 99), (50, 107), (77, 107)):
        cv.p(cx_k, cy_k, C("cha", 7))

    # Central Golden Triple-Hollyhock (`Mitsuba-Aoi`) Ring Crest (`cx=63.5, cy=103`)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if 11 <= d2 <= 20:
                cv.p(63 + (1 if dx >= 0 else 0) + dx, 103 + dy, C("orange", 5 if dy <= 0 else 4))
    # 3 symmetric hollyhock leaves inside ring
    for px, py, col in (
        (63, 100, C("cha", 7)), (64, 100, C("orange", 5)),
        (62, 101, C("orange", 5)), (63, 101, C("white", 6)), (64, 101, C("orange", 5)), (65, 101, C("orange", 4)),
        (60, 103, C("orange", 5)), (61, 103, C("cha", 7)), (66, 103, C("cha", 7)), (67, 103, C("orange", 4)),
        (60, 104, C("orange", 4)), (61, 104, C("orange", 5)), (62, 104, C("orange", 4)),
        (65, 104, C("orange", 4)), (66, 104, C("orange", 5)), (67, 104, C("orange", 3)),
        (63, 105, C("orange", 4)), (64, 105, C("orange", 4)),
    ):
        cv.p(px, py, col)

    # Flanking Golden Folding-Fan (`Sensu`) Wing Emblems (`x=53..57` and `x=70..74`)
    for wx, mdir in ((53, 1), (74, -1)):
        cv.p(wx, 105, C("orange", 4))
        cv.line(wx, 105, wx + mdir * 4, 101, C("orange", 5))
        cv.line(wx, 105, wx + mdir * 4, 103, C("cha", 7))
        cv.line(wx, 105, wx + mdir * 3, 105, C("orange", 4))
        cv.vline(wx + mdir * 4, 101, 104, C("white", 6 if mdir == 1 else 5))

    # ------------------------------------------------------------------
    # D. Tier 1 Pure Himeji Shikkui Walls, Ishi-Otoshi & Skirt Roof (y=66..97)
    # ------------------------------------------------------------------
    cv.rect(16, 85, 111, 97, C("white", 0))
    for y in range(86, 97):
        for x in range(17, 111):
            if y == 86:
                cv.p(x, y, C("coolwhite", 2))
            elif x < 68:
                cv.p(x, y, C("white", 6 if (x < 42 and y >= 88) else 5))
            elif x < 92:
                cv.p(x, y, C("white", 4))
            else:
                cv.p(x, y, C("coolwhite", 3))

    # Projecting corner `ishi-otoshi` (stone-drop machicolation boxes) on L & R corners
    for ix0, ix1, sun_i in ((14, 22, True), (105, 113, False)):
        cv.rect(ix0, 86, ix1, 98, C("white", 0))
        cv.rect(ix0 + 1, 87, ix1 - 1, 95, C("white", 6 if sun_i else 4))
        cv.hline(ix0, ix1, 96, C("darkwood", 1))
        cv.hline(ix0 + 1, ix1 - 1, 97, C("kuro", 0))
        cv.vline((ix0 + ix1) // 2, 88, 94, C("coolwhite", 2))

    # Tier-1 vertical `mushiko-mado` plaster lattice windows (`x=26..43`, `x=84..101`)
    for wx0, wx1 in ((26, 43), (84, 101)):
        cv.rect(wx0, 87, wx1, 94, C("coolwhite", 1))
        for x in range(wx0 + 1, wx1):
            if (x - wx0) % 2 == 1:
                cv.vline(x, 88, 93, C("white", 6 if wx0 < 50 else 5))
            else:
                cv.vline(x, 88, 93, C("kuro", 1))
        cv.hline(wx0 - 1, wx1 + 1, 95, C("white", 4))

    # Central Tier-1 `sama` castle defense loopholes (`ya-zama` & triangular `teppo-zama`, `x=50..77`)
    for sx_l in (52, 63, 75):
        cv.rect(sx_l - 1, 89, sx_l + 1, 93, C("coolwhite", 2))
        cv.vline(sx_l, 90, 92, C("kuro", 1))
    for tx_l in (57, 70):
        cv.hline(tx_l - 1, tx_l + 1, 92, C("kuro", 1))
        cv.p(tx_l, 91, C("kuro", 1))
        cv.hline(tx_l - 2, tx_l + 2, 93, C("coolwhite", 2))

    # Tier-1 Broad 3/4 `Ibushi-Kawara` Hipped Skirt Roof (`y=66..85`, `x=6..121`)
    for y in range(66, 86):
        t = (y - 66) / 19.0
        flare = int(round(t * 9 + (t ** 2) * 3))
        rx0, rx1 = 18 - flare, 109 + flare
        for x in range(rx0, rx1 + 1):
            wing = max(0, (rx0 + 5) - x, x - (rx1 - 5))
            lift = wing // 2
            flute = (x - 64) % 4
            if x in (rx0, rx1) or y == 66:
                col = C("ibushi", 0)
            elif y == 85:
                col = C("ibushi", 6 if flute in (1, 2) else 1)
            elif y == 84:
                col = C("kawara", 7 if flute == 1 else 2)
            else:
                sun = 1 if x < 74 else 0
                if flute == 0:
                    col = C("ibushi", 1 if y % 4 != 0 else 0)
                elif flute == 1:
                    col = C("ibushi", 3 if y % 4 == 0 else (4 + sun))
                elif flute == 2:
                    col = C("kawara", 3 + sun)
                else:
                    col = C("ibushi", 2)
            cv.p(x, y - lift, col)
            if lift > 0 and y < 85:
                cv.p_under(x, y - lift + 1, col)

    # Diagonal silver-topped hip ridges (`sumimune`) on Tier 1
    for s in range(18):
        ly = 67 + s
        lx = 18 - int(round(s * 0.62))
        rx = 109 + int(round(s * 0.62))
        cv.rect(lx, ly - 1, lx + 1, ly, C("ibushi", 6 if s % 3 == 0 else 4))
        cv.rect(rx - 1, ly - 1, rx, ly, C("ibushi", 5 if s % 3 == 0 else 3))

    # Twin Triangular `Chidori-Hafū` Plover Gables on Tier 1 (`cx=35` & `cx=92`, `y=69..84`)
    for gcx in (35, 92):
        cv.rect(gcx - 1, 67, gcx + 1, 70, C("ibushi", 6))
        for gy in range(70, 85):
            hw = int(round((gy - 70) * 0.85)) + 2
            for dx in range(-hw, hw + 1):
                edge = hw - abs(dx)
                if edge == 0:
                    cv.p(gcx + dx, gy, C("ibushi", 0))
                elif edge <= 2:
                    cv.p(gcx + dx, gy, C("ibushi", 6 if edge == 1 else 4))
                elif gy == 84:
                    cv.p(gcx + dx, gy, C("darkwood", 1))
                elif abs(dx) <= 1 and 73 <= gy <= 78:
                    cv.p(gcx + dx, gy, C("orange", 5 if gy == 74 else 4))
                else:
                    cv.p(gcx + dx, gy, C("white", 6 if gcx < 64 else 5))

    # ------------------------------------------------------------------
    # E. Tier 2 Pure Shikkui Walls, Undulating `Kara-Hafū` & 2nd Roof (y=37..66)
    # ------------------------------------------------------------------
    cv.rect(24, 54, 103, 66, C("white", 0))
    for y in range(55, 66):
        for x in range(25, 103):
            if y == 55:
                cv.p(x, y, C("coolwhite", 2))
            else:
                cv.p(x, y, C("white", 6 if x < 68 else (5 if x < 88 else 3)))

    for wx0, wx1 in ((29, 43), (84, 98)):
        cv.rect(wx0, 57, wx1, 63, C("coolwhite", 1))
        for x in range(wx0 + 1, wx1):
            cv.vline(x, 58, 62, C("white", 6 if (x % 2 == 0) else 1) if (x % 2 == 0) else C("kuro", 1))

    # Tier-2 3/4 `Ibushi-Kawara` Roof (`y=37..54`, `x=16..111`)
    for y in range(37, 55):
        t = (y - 37) / 17.0
        flare = int(round(t * 8 + (t ** 2) * 2))
        rx0, rx1 = 26 - flare, 101 + flare
        for x in range(rx0, rx1 + 1):
            wing = max(0, (rx0 + 5) - x, x - (rx1 - 5))
            lift = wing // 2
            flute = (x - 64) % 4
            if x in (rx0, rx1) or y == 37:
                col = C("ibushi", 0)
            elif y == 54:
                col = C("ibushi", 6 if flute in (1, 2) else 1)
            elif y == 53:
                col = C("kawara", 7 if flute == 1 else 2)
            else:
                sun = 1 if x < 72 else 0
                if flute == 0:
                    col = C("ibushi", 1)
                elif flute == 1:
                    col = C("ibushi", 3 if y % 4 == 0 else (4 + sun))
                elif flute == 2:
                    col = C("kawara", 3 + sun)
                else:
                    col = C("ibushi", 2)
            cv.p(x, y - lift, col)
            if lift > 0 and y < 54:
                cv.p_under(x, y - lift + 1, col)

    # Central Undulating `Kara-Hafū` Cusped Bow Gable (`cx=63.5, x=46..81, y=46..64`)
    for x in range(46, 82):
        u = abs(x - 63.5) / 17.5
        # Smooth bell-curve arch (`kara-hafu` cusped silhouette)
        arch_top = 46 + int(round((1.0 - math.cos(min(1.0, u) * math.pi)) * 5.5))
        for y in range(arch_top, 64):
            if y == arch_top:
                cv.p(x, y, C("ibushi", 0))
            elif y <= arch_top + 2:
                cv.p(x, y, C("ibushi", 6 if y == arch_top + 1 else 4))
            elif y == 63:
                cv.p(x, y, C("darkwood", 1))
            elif y <= 62 and abs(x - 63.5) <= (15.5 - (62 - y) * 0.85):
                if abs(x - 63.5) <= 2.2 and 52 <= y <= 57:
                    cv.p(x, y, C("orange", 5 if y <= 54 else 4))
                elif 59 <= y <= 62 and int(abs(x - 63.5)) % 2 == 1 and abs(x - 63.5) <= 9:
                    cv.p(x, y, C("kuro", 1))
                else:
                    cv.p(x, y, C("white", 6 if x < 66 else 5))

    # ------------------------------------------------------------------
    # F. Tier 3 Top Watchtower, Grand `Irimoya` Roof & Twin Golden Shachihoko (y=1..37)
    # ------------------------------------------------------------------
    cv.rect(32, 27, 95, 37, C("white", 0))
    for y in range(28, 37):
        for x in range(33, 95):
            cv.p(x, y, C("white", 6 if x < 68 else (5 if x < 84 else 4)))
    cv.hline(32, 95, 28, C("coolwhite", 2))

    # Twin cusped `katō-mado` bell-shaped daimyo observatory windows (`cx=48` & `cx=79`)
    for kcx in (48, 79):
        cv.rect(kcx - 5, 30, kcx + 5, 35, C("darkwood", 2))
        for dy in range(30, 36):
            hw = 2 if dy == 30 else (3 if dy in (31, 32, 33) else 4)
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw:
                    cv.p(kcx + dx, dy, C("orange", 4 if dy == 30 else 3))
                elif dx % 2 == 0:
                    cv.p(kcx + dx, dy, C("kuro", 1))
                else:
                    cv.p(kcx + dx, dy, C("wood", 4))

    # Grand 3/4 `Irimoya` Top Tenshu Roof (`y=9..27`, `x=22..105`)
    for y in range(9, 28):
        t = (y - 9) / 18.0
        flare = int(round(t * 10 + (t ** 2) * 3))
        rx0, rx1 = 35 - flare, 92 + flare
        for x in range(rx0, rx1 + 1):
            wing = max(0, (rx0 + 6) - x, x - (rx1 - 6))
            lift = wing // 2
            flute = (x - 64) % 4
            if x in (rx0, rx1):
                col = C("ibushi", 0)
            elif y == 27:
                col = C("ibushi", 6 if flute in (1, 2) else 1)
            elif y == 26:
                col = C("kawara", 7 if flute == 1 else 2)
            else:
                sun = 1 if (x < 72 and y < 21) else 0
                if flute == 0:
                    col = C("ibushi", 1 if y % 4 != 0 else 0)
                elif flute == 1:
                    col = C("ibushi", min(7, 4 + sun + (1 if y <= 14 else 0)))
                elif flute == 2:
                    col = C("kawara", 3 + sun)
                else:
                    col = C("ibushi", 2)
            cv.p(x, y - lift, col)
            if lift > 0 and y < 27:
                cv.p_under(x, y - lift + 1, col)

    # Central Top Pediment `Chidori-Hafū` (`cx=63.5, y=13..26`)
    for gy in range(13, 27):
        hw = int(round((gy - 13) * 0.9)) + 2
        for x in range(64 - hw, 64 + hw):
            edge = min(x - (64 - hw), (64 + hw - 1) - x)
            if edge == 0:
                cv.p(x, gy, C("ibushi", 0))
            elif edge <= 2:
                cv.p(x, gy, C("ibushi", 6 if edge == 1 else 4))
            elif abs(x - 63.5) <= 1.6 and 17 <= gy <= 21:
                cv.p(x, gy, C("orange", 5))
            else:
                cv.p(x, gy, C("white", 6 if x < 64 else 5))

    # Stacked `Oomune` Main Ridge Beam (`x=35..92, y=7..11`)
    cv.rect(35, 7, 92, 11, C("ibushi", 0))
    for x in range(36, 92):
        cv.p(x, 8, C("kawara", 7 if x % 3 != 0 else 4))
        cv.p(x, 9, C("ibushi", 4))
        cv.p(x, 10, C("ibushi", 6 if x % 2 == 0 else 2))

    # Twin Golden `Shachihoko` Roof Dolphins (`left x=33..41`, `right x=86..94`, `y=1..10`)
    shachi_pixels = (
        (0, 9, C("orange", 2)), (1, 9, C("orange", 4)), (2, 9, C("orange", 5)), (3, 9, C("cha", 7)), (4, 9, C("orange", 3)),
        (-1, 8, C("orange", 3)), (0, 8, C("red", 3)), (1, 8, C("white", 6)), (2, 8, C("orange", 5)), (3, 8, C("orange", 4)),
        (-1, 7, C("orange", 4)), (0, 7, C("orange", 5)), (1, 7, C("cha", 7)), (2, 7, C("orange", 4)), (-2, 6, C("orange", 3)),
        (-1, 6, C("white", 6)), (0, 6, C("orange", 5)), (1, 6, C("orange", 3)), (-2, 5, C("orange", 4)), (-1, 5, C("cha", 7)),
        (0, 5, C("orange", 4)), (-2, 4, C("orange", 5)), (-1, 4, C("white", 6)), (0, 4, C("orange", 3)), (-3, 3, C("orange", 4)),
        (-2, 3, C("cha", 7)), (-1, 3, C("orange", 5)), (0, 3, C("orange", 4)), (-3, 2, C("orange", 5)), (-2, 2, C("white", 6)),
        (0, 2, C("cha", 7)), (1, 2, C("orange", 4)), (-2, 1, C("orange", 4)), (0, 1, C("orange", 5)),
    )
    for dx_s, sy_s, scol in shachi_pixels:
        cv.p(36 + dx_s, sy_s, scol)
        cv.p(91 - dx_s, sy_s, scol)
    for sx_base, s_dir in ((36, 1), (91, -1)):
        for dx_s, sy_s, _ in shachi_pixels:
            px_s = sx_base + s_dir * dx_s
            for nx, ny in ((px_s - 1, sy_s), (px_s + 1, sy_s), (px_s, sy_s - 1), (px_s, sy_s + 1)):
                if ny <= 9:
                    cv.p_under(nx, ny, C("orange", 0))
    return cv


# ==============================================================================
# 2. NAGAYAMON SAMURAI RESIDENCE GATEHOUSE (8x6 tiles = 128x96px)
#    signSlot: {"dx": 3, "dy": 3, "w": 2, "h": 1} -> x=48..79, y=48..63
# ==============================================================================
def build_samurai_bukeyashiki_gate() -> Canvas:
    cv = Canvas(128, 96)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow, Granite Wing Plinths & Portal Flagstones (y=84..94)
    # ------------------------------------------------------------------
    draw_edo_contact_shadow(cv, 4, 88, 123, 94)

    # Dressed granite foundation plinths under left (`x=6..47`) and right (`x=80..121`) wings
    for px0, px1 in ((6, 47), (80, 121)):
        cv.rect(px0, 84, px1, 90, C("stone", 0))
        for y in range(85, 90):
            for x in range(px0 + 1, px1):
                if y == 85:
                    cv.p(x, y, C("stone", 5 if px0 < 50 else 4))
                elif (x - px0) % 10 == 0:
                    cv.p(x, y, C("stone", 1))
                else:
                    cv.p(x, y, C("stone", (4 if y < 88 else 2) if px0 < 50 else (3 if y < 88 else 2)))

    # Paved granite threshold flagstones running straight through the open gate (`x=48..79, y=82..92`)
    for y in range(82, 93):
        for x in range(48, 80):
            if y == 92 or x in (48, 79):
                cv.p(x, y, C("flagstone", 1))
            elif y in (85, 89) or (x + (4 if y >= 86 else 0)) % 8 == 0:
                cv.p(x, y, C("flagstone", 2))
            else:
                sun_f = 1 if (y >= 88 and 54 <= x <= 72) else 0
                cv.p(x, y, C("flagstone", 3 + sun_f))

    # ------------------------------------------------------------------
    # B. Guardhouse Wings: `Namako-Kabe` Lower Walls & Pure Shikkui Upper Walls (y=42..84)
    # ------------------------------------------------------------------
    for wx0, wx1, sun_lim in ((7, 46, 42), (81, 120, 96)):
        # Upper pure Himeji white shikkui plaster (`y=43..65`)
        cv.rect(wx0, 43, wx1, 65, C("white", 0))
        for y in range(44, 65):
            for x in range(wx0 + 1, wx1):
                if y <= 45:
                    cv.p(x, y, C("coolwhite", 2 if y == 44 else 3))
                elif x < sun_lim:
                    cv.p(x, y, C("white", 6 if y >= 47 else 5))
                else:
                    cv.p(x, y, C("white", 4 if x < 108 else 3))

        # Horizontal cedar waist-rail (`nuki`, `y=65..66`)
        cv.hline(wx0, wx1, 65, C("darkwood", 2))
        cv.hline(wx0, wx1, 66, C("darkwood", 0))

        # Lower `namako-kabe` diamond-tiled fireproof wall (`y=67..84`)
        draw_namako_kabe_panel(cv, wx0, 67, wx1, 84, sun_lim)

        # Outer corner dark keyaki timber post (`hashira`)
        edge_x = wx0 if wx0 < 50 else wx1 - 1
        cv.rect(edge_x, 43, edge_x + 1, 84, C("darkwood", 1 if wx0 < 50 else 0))

    # Projecting Samurai `De-Goshi` / `Mushiko-Mado` Guard Lattice Windows (`y=47..63`)
    for bx0, bx1, is_left in ((13, 39, True), (88, 114, False)):
        # Overhead mini wooden rain hood (`hisashi`)
        cv.hline(bx0 - 1, bx1 + 1, 47, C("darkwood", 0))
        cv.hline(bx0 - 1, bx1 + 1, 48, C("wood", 4 if is_left else 3))
        # Window box frame + vertical keyaki bars over shadowed guardroom interior
        cv.rect(bx0, 49, bx1, 60, C("darkwood", 1))
        for x in range(bx0 + 2, bx1 - 1):
            if (x - bx0) % 3 == 0:
                cv.vline(x, 50, 59, C("wood", 5 if is_left else 4))
            elif (x - bx0) % 3 == 1:
                cv.vline(x, 50, 59, C("wood", 2))
            else:
                cv.vline(x, 50, 59, C("kuro", 0))
        cv.hline(bx0 + 1, bx1 - 1, 54, C("wood", 3))
        # Projecting timber sill + 3 carved wooden corbel brackets (`ude-gi`)
        cv.hline(bx0 - 1, bx1 + 1, 61, C("wood", 5 if is_left else 4))
        cv.hline(bx0 - 1, bx1 + 1, 62, C("darkwood", 1))
        for cx_b in (bx0 + 3, (bx0 + bx1) // 2, bx1 - 3):
            cv.rect(cx_b - 1, 63, cx_b, 64, C("darkwood", 2))

    # ------------------------------------------------------------------
    # C. Open Central Wooden Gate Portal (`x=46..81, y=44..90`)
    # ------------------------------------------------------------------
    # Massive iron-shod keyaki `kagami-bashira` gate pillars (`x=46..50` & `x=77..81`)
    for px0, px1, p_sun in ((46, 50, True), (77, 81, False)):
        cv.rect(px0, 44, px1, 90, C("darkwood", 0))
        for y in range(45, 90):
            if y >= 81:
                # Black iron base shoe (`ishizuki-kanagu`) with brass rivets
                cv.hline(px0 + 1, px1 - 1, y, C("kuro", 2 if p_sun else 1))
                if y in (83, 87):
                    cv.p(px0 + 2, y, C("orange", 4))
            elif y in (63, 73):
                cv.hline(px0 + 1, px1 - 1, y, C("kuro", 2))
                cv.p(px0 + 2, y, C("steel", 5))
            else:
                cv.vline(px0 + 1, y, y, C("wood", 4 if p_sun else 3))
                cv.vline(px0 + 2, y, y, C("wood", 3 if p_sun else 2))
                cv.vline(px0 + 3, y, y, C("darkwood", 2 if p_sun else 1))

    # Deep vaulted portal interior + swung-open heavy iron-studded gate doors (`x=51..76, y=62..89`)
    cv.hline(51, 76, 62, C("darkwood", 0))
    cv.hline(51, 76, 63, C("wood", 2))

    # Left & right open timber gate leaves (`x=51..56` & `x=71..76`) seen in 3/4 foreshortening
    for lx0, lx1, l_sun in ((51, 56, True), (71, 76, False)):
        cv.rect(lx0, 64, lx1, 88, C("darkwood", 1))
        for y in range(65, 88):
            if (y - 65) % 6 == 0:
                cv.hline(lx0 + 1, lx1 - 1, y, C("kuro", 2))
                cv.p((lx0 + lx1) // 2, y, C("orange", 4))
            else:
                cv.vline(lx0 + 1, y, y, C("wood", 4 if l_sun else 2))
                cv.vline(lx0 + 2, y, y, C("wood", 3 if l_sun else 2))
                cv.vline(lx0 + 3, y, y, C("darkwood", 2))
        # Inner edge highlight of open door leaf
        inner_x = lx1 if l_sun else lx0
        cv.vline(inner_x, 64, 88, C("wood", 5 if l_sun else 3))

    # Central open samurai residence courtyard vista (`x=57..70, y=64..82`)
    for y in range(64, 83):
        for x in range(57, 71):
            if y <= 67:
                # Deep vaulted gate ceiling beams in shadow
                cv.p(x, y, C("asphalt", 0 if y <= 65 else 1))
            elif y == 68:
                # Inner `hikae-bei` screen-wall kawara coping glimpsed across courtyard
                cv.p(x, y, C("ibushi", 3 if x % 2 == 0 else 2))
            elif y <= 75:
                # Sunlit inner shikkui screen wall (`y=69..74`) + granite base (`y=75`)
                if y == 75:
                    cv.p(x, y, C("stone", 3))
                else:
                    cv.p(x, y, C("white", 5 if x < 65 else 4))
            else:
                # Receding inner courtyard gravel & stepping flagstones
                step_p = (x + y) % 5 == 0
                cv.p(x, y, C("flagstone", 2 if step_p else 3))

    # Pruned courtyard pine bough (`matsu`) & miniature stone `toro` lantern inside vista
    for px_m, py_m, mcol in (
        (58, 70, C("midori", 5)), (59, 70, C("green", 4)), (60, 70, C("foliage", 3)),
        (58, 71, C("green", 3)), (59, 71, C("foliage", 4)), (61, 71, C("midori", 5)), (62, 71, C("foliage", 2)),
        (59, 72, C("foliage", 1)), (60, 72, C("wood", 3)), (60, 73, C("wood", 2)), (60, 74, C("wood", 2)),
    ):
        cv.p(px_m, py_m, mcol)
    # Stone `kasuga-doro` courtyard lantern on right side of inner vista (`x=66..68, y=70..75`)
    cv.hline(66, 68, 70, C("stone", 4))
    cv.p(67, 69, C("stone", 5))
    cv.p(67, 71, C("orange", 5))
    cv.hline(66, 68, 72, C("stone", 3))
    cv.vline(67, 73, 74, C("stone", 4))

    draw_chochin_lantern(cv, 43, 66, C("navy", 2))
    draw_chochin_lantern(cv, 84, 66, C("navy", 2))

    # ------------------------------------------------------------------
    # D. Mode-1 Crossed-Feathers (`Taka-no-ha`) Kamon Plaque (`signSlot`: dx=3, dy=3, w=2, h=1)
    #    Pixel box: x=48..79, y=48..63 — ZERO Kanji/Kana/Hangul/English text!
    # ------------------------------------------------------------------
    # Heavy `kabuki` upper lintel beam (`x=51..76, y=45..47`) with brass `rokuyo` nail covers
    cv.rect(51, 45, 76, 47, C("darkwood", 1))
    cv.hline(51, 76, 46, C("wood", 3))
    for rx_n in (54, 60, 67, 73):
        cv.p(rx_n, 46, C("orange", 4))

    cv.rect(50, 48, 77, 61, C("darkwood", 0))
    cv.rect(51, 49, 76, 60, C("wood", 3))
    cv.hline(51, 76, 49, C("cha", 6))
    cv.vline(51, 49, 60, C("cha", 5))
    cv.rect(53, 51, 74, 58, C("kuro", 1))
    for kx, ky in ((52, 50), (75, 50), (52, 59), (75, 59)):
        cv.p(kx, ky, C("orange", 5))

    # Outer golden clan ring (`Maru-ni-Chigai-Takanoha`) centered at (63.5, 54.5)
    for y in range(50, 60):
        for x in range(58, 70):
            dx_r = x - 63.5
            dy_r = y - 54.5
            d2 = dx_r * dx_r + dy_r * dy_r
            if 15.0 <= d2 <= 24.5:
                cv.p(x, y, C("orange", 5 if dy_r <= 0 else 4))

    # Two diagonally crossed hawk feathers (`Chigai-Takanoha`) inside ring + wing scrolls
    cv.line(60, 57, 67, 52, C("white", 6))
    cv.line(60, 56, 66, 52, C("orange", 5))
    cv.line(61, 57, 67, 53, C("coolwhite", 4))
    cv.line(67, 57, 60, 52, C("white", 6))
    cv.line(67, 56, 61, 52, C("orange", 5))
    cv.line(66, 57, 60, 53, C("coolwhite", 4))
    # Hawk-feather dark barred tip markings & central golden quill crossing
    cv.p(66, 52, C("kuro", 1))
    cv.p(61, 52, C("kuro", 1))
    cv.p(63, 54, C("orange", 5))
    cv.p(64, 55, C("white", 6))
    for sx_f, m_f in ((55, 1), (72, -1)):
        cv.p(sx_f, 54, C("orange", 5))
        cv.p(sx_f + m_f, 53, C("cha", 7))
        cv.p(sx_f + m_f, 55, C("orange", 4))
        cv.p(sx_f + m_f * 2, 54, C("orange", 3))

    # ------------------------------------------------------------------
    # E. Heavy `Ibushi-Kawara` Irimoya Gatehouse Roof (y=4..46, x=2..125)
    # ------------------------------------------------------------------
    # Eave shadow & rafter tails (`taruki`, `y=43..45`)
    cv.hline(4, 123, 43, C("kuro", 0))
    cv.hline(6, 121, 44, C("darkwood", 1))
    for rx in range(7, 121, 4):
        cv.p(rx, 43, C("wood", 4))
        cv.p(rx + 1, 43, C("wood", 3))

    # Broad 3/4 fluted `ibushi-kawara` tile slope (`y=9..42`)
    for y in range(9, 43):
        t = (y - 9) / 33.0
        flare = int(round(t * 9 + (t ** 2) * 2))
        rx0, rx1 = 12 - flare, 115 + flare
        for x in range(rx0, rx1 + 1):
            wing = max(0, (rx0 + 5) - x, x - (rx1 - 5))
            lift = wing // 2
            flute = (x - 64) % 4
            if x in (rx0, rx1):
                col = C("ibushi", 0)
            elif y == 42:
                col = C("ibushi", 6 if flute in (1, 2) else 1)
            elif y == 41:
                col = C("kawara", 7 if flute == 1 else 2)
            else:
                sun = 1 if (x < 76 and y < 29) else 0
                course_break = (y - 9) % 5 == 0
                if flute == 0:
                    col = C("ibushi", 0 if course_break else 1)
                elif flute == 1:
                    col = C("ibushi", 3 if course_break else min(7, 4 + sun + (1 if y <= 16 else 0)))
                elif flute == 2:
                    col = C("kawara", 2 if course_break else (3 + sun))
                else:
                    col = C("ibushi", 2 if x < 92 else 1)
            cv.p(x, y - lift, col)
            if lift > 0 and y < 42:
                cv.p_under(x, y - lift + 1, col)

    # Left & right `irimoya` side-gable silver hip ridges (`x=4..16` & `x=111..123`)
    for s in range(28):
        ly = 13 + s
        lx = 13 - int(round(s * 0.36))
        rx = 114 + int(round(s * 0.36))
        cv.rect(lx, ly, lx + 1, ly + 1, C("ibushi", 6 if s % 3 == 0 else 4))
        cv.rect(rx - 1, ly, rx, ly + 1, C("ibushi", 5 if s % 3 == 0 else 3))

    # Central North-Receding Gatehouse Pediment Gable (`cx=63.5, y=10..42`) over portal
    # North-receding ridge spine (`munagi`) connecting gable apex back to main ridge
    for ry_m in range(10, 25):
        cv.p(62, ry_m, C("ibushi", 1))
        cv.p(63, ry_m, C("kawara", 6 if ry_m % 2 == 0 else 5))
        cv.p(64, ry_m, C("ibushi", 4))
        cv.p(65, ry_m, C("ibushi", 0))
    cv.rect(62, 21, 65, 25, C("ibushi", 6))
    cv.p(63, 20, C("orange", 5))
    cv.p(64, 20, C("orange", 4))
    for gy in range(25, 43):
        hw = int(round((gy - 25) * 0.95)) + 2
        for x in range(64 - hw, 64 + hw):
            edge = min(x - (64 - hw), (64 + hw - 1) - x)
            if edge == 0:
                cv.p(x, gy, C("ibushi", 0))
            elif edge <= 2:
                cv.p(x, gy, C("ibushi", 6 if edge == 1 else 4))
            elif gy == 42:
                cv.p(x, gy, C("darkwood", 1))
            elif abs(x - 63.5) <= 2.0 and 30 <= gy <= 35:
                cv.p(x, gy, C("orange", 5 if gy <= 32 else 4))
            elif gy >= 37 and x % 2 == 0:
                cv.p(x, gy, C("wood", 4))
            else:
                cv.p(x, gy, C("white", 6 if x < 64 else 5))

    # Heavy Stacked `Oomune` Main Ridge + `Onigawara` Demon-Tile Endcaps (`x=11..116, y=4..9`)
    cv.rect(12, 5, 115, 9, C("ibushi", 0))
    for x in range(14, 114):
        cv.p(x, 6, C("kawara", 7 if x % 3 != 0 else 4))
        cv.p(x, 7, C("ibushi", 4))
        cv.p(x, 8, C("ibushi", 6 if x % 2 == 0 else 2))
    for ox in (12, 113):
        cv.rect(ox, 3, ox + 2, 8, C("ibushi", 1))
        cv.rect(ox, 4, ox + 2, 6, C("ibushi", 6))
        cv.p(ox + 1, 3, C("kawara", 7))
        cv.p(ox + 1, 5, C("orange", 4))

    return cv


# ==============================================================================
# 3. EDO MASTER KATANA SMITHY — KAJIYA (6x6 tiles = 96x96px)
#    signSlot: {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x=16..79, y=48..63
# ==============================================================================
def build_katana_swordsmith_kajiya() -> Canvas:
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow, Granite Curb & Tamped-Earth `Doma` Floor (y=83..94)
    # ------------------------------------------------------------------
    draw_edo_contact_shadow(cv, 4, 88, 91, 94)

    # Stone foundation curb left & right + central forge threshold step (`x=30..63`)
    cv.rect(6, 85, 89, 90, C("stone", 0))
    for x in range(7, 89):
        if 31 <= x <= 62:
            cv.p(x, 86, C("asphalt", 2))
            cv.p(x, 87, C("asphalt", 1))
            cv.p(x, 88, C("flagstone", 4 if x < 52 else 3))
            cv.p(x, 89, C("flagstone", 2))
            cv.p(x, 91, C("flagstone", 3))
        else:
            cv.p(x, 86, C("stone", 5 if x < 31 else 4))
            cv.vline(x, 87, 89, C("stone", 3 if (x % 8 != 0) else 1))

    # ------------------------------------------------------------------
    # B. Machiya Walls, Open `Tatara` Forge Bay & Anvil (y=62..87)
    # ------------------------------------------------------------------
    # Outer Machiya timber posts (`x=6..9`, `x=27..29`, `x=63..65`, `x=86..89`)
    cv.rect(6, 46, 89, 86, C("darkwood", 0))

    # Left Narrow Bay (`x=9..26, y=63..85`): white shikkui + slatted `mushiko` vent + tool rack + yakisugi
    cv.rect(9, 63, 26, 74, C("white", 5))
    cv.hline(9, 26, 63, C("coolwhite", 2))
    # Slatted smithy smoke-escape window (`x=11..20, y=65..71`) + hanging iron tongs (`x=22..24`)
    cv.rect(11, 65, 20, 71, C("coolwhite", 1))
    for x in range(12, 20):
        cv.vline(x, 66, 70, C("white", 6) if x % 2 == 0 else C("kuro", 1))
    cv.hline(10, 21, 71, C("wood", 4))
    cv.hline(22, 25, 66, C("wood", 3))
    cv.vline(23, 67, 72, C("steel", 3))
    cv.p(22, 72, C("steel", 4))
    cv.p(24, 72, C("steel", 4))
    cv.rect(9, 75, 26, 85, C("darkwood", 2))
    for x in range(10, 26, 3):
        cv.vline(x, 75, 85, C("darkwood", 0))

    # Right Sword-Display Bay (`x=65..86, y=63..85`): white shikkui + `koshi-mado` window + yakisugi
    cv.rect(65, 63, 86, 77, C("white", 4))
    cv.rect(65, 78, 86, 85, C("darkwood", 1))
    for x in range(66, 86, 3):
        cv.vline(x, 78, 85, C("darkwood", 3))

    # `Koshi-mado` Swordsmith Display Window (`x=67..84, y=65..76`) glimpsing polished katana rack!
    cv.rect(67, 65, 84, 76, C("kuro", 0))
    # Two horizontal polished katana blades on wooden `katana-kake` stand inside window
    cv.vline(72, 68, 75, C("wood", 4))
    cv.vline(79, 68, 75, C("wood", 4))
    cv.hline(69, 82, 69, C("steel", 6))
    cv.hline(69, 71, 69, C("orange", 4))
    cv.hline(69, 82, 73, C("white", 6))
    cv.hline(69, 71, 73, C("red", 3))
    # Fine vertical wooden `koshi` lattice bars partially screening the window
    for x in range(68, 84, 4):
        cv.vline(x, 66, 75, C("wood", 4))
    cv.hline(66, 85, 76, C("wood", 5))

    # Central Open `Tatara` Forge Workshop Bay (`x=29..63, y=63..86`)
    for y in range(63, 87):
        for x in range(29, 64):
            cv.p(x, y, C("asphalt", 0 if y < 74 else 1))

    # Glowing Clay & Refractory Stone `Tatara` Charcoal Furnace (`x=31..46, y=71..85`)
    cv.rect(31, 73, 46, 85, C("stone", 1))
    cv.hline(31, 46, 73, C("stone", 4))
    cv.rect(32, 74, 45, 84, C("brick", 1))
    for x in range(32, 46, 4):
        cv.vline(x, 74, 84, C("stone", 0))
    # Wooden box-bellows (`fuki-go`) piston handle on left of furnace (`x=30..33, y=77..81`)
    cv.rect(30, 78, 33, 81, C("wood", 4))
    cv.hline(29, 31, 79, C("cedar", 5))
    # Incandescent pine-charcoal firebed (`x=34..44, y=74..80`) + white-hot billet!
    cv.rect(34, 75, 44, 80, C("red", 2))
    cv.rect(35, 76, 43, 79, C("orange", 4))
    cv.rect(36, 77, 42, 78, C("orange", 5))
    cv.hline(37, 41, 77, C("white", 6))
    cv.p(38, 74, C("orange", 5))
    cv.p(41, 73, C("cha", 7))
    cv.p(36, 75, C("red", 4))

    # Warm forge firelight cast onto rear brick wall & floor
    cv.hline(34, 52, 85, C("brick", 2))
    cv.hline(36, 48, 86, C("orange", 2))

    # Heavy Forged-Steel Block Anvil (`Kanashiki`, `x=50..58, y=77..86`) on Stout Oak Block
    cv.rect(51, 81, 57, 86, C("wood", 2))
    cv.vline(52, 81, 86, C("wood", 4))
    cv.rect(50, 77, 58, 80, C("steel", 2))
    cv.hline(50, 58, 77, C("steel", 6))
    cv.hline(51, 57, 78, C("steel", 4))
    # Glowing orange-white katana billet + raised tongs on anvil!
    cv.hline(46, 55, 76, C("orange", 5))
    cv.hline(48, 53, 76, C("white", 6))
    cv.line(55, 76, 60, 74, C("steel", 3))
    # Blacksmith hammer leaning against anvil stump (`x=59..61, y=80..86`)
    cv.vline(60, 80, 85, C("cedar", 4))
    cv.rect(59, 84, 61, 86, C("steel", 4))

    # Lifted Indigo `Noren` Curtain Across Top of Forge Opening (`x=29..63, y=63..71`)
    cv.hline(29, 63, 63, C("cedar", 4))
    for panel_i, (nx0, nx1) in enumerate(((30, 37), (38, 45), (46, 53), (54, 61))):
        is_lifted = panel_i in (1, 2)
        ny1 = 67 if is_lifted else 71
        cv.rect(nx0, 64, nx1, ny1, C("navy", 1))
        for y in range(64, ny1 + 1):
            for x in range(nx0, nx1 + 1):
                if x == nx0:
                    cv.p(x, y, C("navy", 3))
                elif y == ny1:
                    cv.p(x, y, C("navy", 4 if is_lifted else 2))
                else:
                    cv.p(x, y, C("navy", 2 if x < nx1 - 1 else 1))
        if is_lifted:
            # Crisp hemp tie-up loop showing rolled cloth bundle — zero text!
            mid_x = (nx0 + nx1) // 2
            cv.vline(mid_x, 64, 67, C("white", 6))
        else:
            # Tiny circular white 3-dot smithy crest (`mitsuboshi`) — zero text!
            mid_x = (nx0 + nx1) // 2
            cv.p(mid_x, 67, C("white", 6))
            cv.p(mid_x - 1, 69, C("white", 6))
            cv.p(mid_x + 1, 69, C("white", 6))

    # ------------------------------------------------------------------
    # C. Exterior Quenching Water Trough (`Mizu-Bune`) & Charcoal Sack (`x=5..27, y=77..92`)
    # ------------------------------------------------------------------
    # Stone & cedar water trough (`x=6..21, y=79..91`) filled with cool blue-teal quench water
    cv.rect(6, 79, 21, 91, C("wood", 0))
    cv.rect(7, 80, 20, 84, C("glass", 3))
    cv.hline(7, 20, 80, C("wood", 4))
    cv.hline(8, 19, 81, C("glass", 5))
    cv.hline(9, 16, 82, C("white", 6))
    cv.hline(8, 19, 83, C("teal", 3))
    cv.hline(7, 20, 84, C("wood", 5))
    # Wooden water ladle (`hishaku`) resting diagonally across trough rim + rising quench steam
    cv.line(15, 83, 21, 78, C("cedar", 5))
    cv.rect(13, 82, 15, 83, C("cha", 6))
    cv.p(11, 77, C("coolwhite", 4))
    cv.p(12, 75, C("white", 6))
    for y in range(85, 91):
        cv.hline(7, 20, y, C("wood", 3 if y != 88 else 1))
    cv.vline(9, 85, 90, C("kuro", 2))
    cv.vline(18, 85, 90, C("kuro", 2))

    # Woven straw pine-charcoal sack (`sumi-dawara`, `x=22..27, y=81..91`) + split pine billets
    cv.rect(22, 82, 27, 91, C("cha", 2))
    cv.rect(23, 83, 26, 90, C("cha", 5))
    cv.hline(23, 26, 86, C("kuro", 1))
    cv.hline(23, 26, 82, C("kuro", 1))
    cv.p(24, 81, C("kuro", 2))
    cv.p(25, 81, C("kuro", 0))
    cv.rect(27, 87, 29, 91, C("wood", 3))
    cv.p(28, 87, C("cedar", 5))

    # ------------------------------------------------------------------
    # D. Mode-1 Crossed-Katana & Hammer Pictogram Signboard (`signSlot`: dx=1, dy=3, w=4, h=1)
    #    Pixel box: x=16..79, y=48..63 — ZERO Kanji/Kana/Hangul/English text!
    # ------------------------------------------------------------------
    # Upper machiya shikkui wall band behind signboard (`x=8..87, y=47..62`)
    for y in range(47, 63):
        for x in range(8, 88):
            cv.p(x, y, C("white", 5 if x < 56 else 4))
    cv.rect(6, 46, 9, 62, C("white", 6))
    cv.rect(86, 46, 89, 62, C("coolwhite", 3))

    # Keyaki-Framed Indigo-Black Lacquer Swordsmith Plaque (`x=18..77, y=49..61`)
    cv.rect(18, 49, 77, 61, C("darkwood", 0))
    cv.rect(19, 50, 76, 60, C("cha", 5))
    cv.hline(19, 76, 50, C("orange", 5))
    cv.rect(21, 52, 74, 58, C("kuro", 0))
    cv.rect(22, 53, 73, 57, C("navy", 0))
    for kx, ky in ((20, 51), (75, 51), (20, 59), (75, 59)):
        cv.p(kx, ky, C("orange", 5))

    # Pictogram 1: Two Gracefully Curved (`Sori`) Katana Blades Crossed Across Plaque
    for step_k in range(32):
        # Curved katana arc `sori` dipping slightly at mid-blade then sweeping up to `kissaki` tip
        ky_arc = 57 - int(round((step_k / 31.0) * 5.0 - math.sin((step_k / 31.0) * math.pi) * 0.9))
        # Left-to-right blade
        lx_k = 33 + step_k
        cv.p(lx_k, ky_arc, C("white", 6 if step_k > 4 else 5))
        cv.p(lx_k, min(57, ky_arc + 1), C("steel", 4))
        # Right-to-left blade
        rx_k = 62 - step_k
        cv.p(rx_k, ky_arc, C("white", 6 if step_k > 4 else 5))
        cv.p(rx_k, min(57, ky_arc + 1), C("steel", 4))
    # Diamond-wrapped `tsuka` hilts + golden `tsuba` handguards at bottom-left & bottom-right
    cv.rect(26, 56, 31, 57, C("navy", 4))
    cv.p(28, 56, C("orange", 5))
    cv.p(30, 57, C("orange", 5))
    cv.vline(32, 55, 58, C("orange", 5))
    cv.rect(64, 56, 69, 57, C("navy", 4))
    cv.p(67, 56, C("orange", 5))
    cv.p(65, 57, C("orange", 5))
    cv.vline(63, 55, 58, C("orange", 5))

    # Pictogram 2: Central Upright Forging Hammer (`Otsuchi`) + Golden Spark (`cx=47..48, y=51..58`)
    cv.vline(47, 53, 58, C("cha", 6))
    cv.vline(48, 53, 58, C("cha", 4))
    cv.rect(44, 52, 51, 54, C("steel", 5))
    cv.hline(44, 51, 52, C("white", 6))
    cv.hline(44, 51, 54, C("steel", 2))
    cv.p(47, 51, C("orange", 5))
    cv.p(48, 51, C("orange", 5))
    cv.p(45, 51, C("red", 4))
    cv.p(50, 51, C("red", 4))

    # ------------------------------------------------------------------
    # E. Dark `Ibushi-Kawara` Machiya Roof, `Udatsu` Firewalls & Smoke Vent (y=2..47)
    # ------------------------------------------------------------------
    cv.hline(3, 92, 46, C("kuro", 0))
    for rx in range(5, 91, 3):
        cv.p(rx, 46, C("wood", 3))

    # Main 3/4 `ibushi-kawara` machiya roof slope (`y=15..45`, `x=3..92`)
    for y in range(15, 46):
        t = (y - 15) / 30.0
        flare = int(round(t * 5))
        rx0, rx1 = 8 - flare, 87 + flare
        for x in range(rx0, rx1 + 1):
            flute = (x - 48) % 4
            if x in (rx0, rx1):
                col = C("ibushi", 0)
            elif y == 45:
                col = C("ibushi", 6 if flute in (1, 2) else 1)
            elif y == 44:
                col = C("kawara", 7 if flute == 1 else 2)
            else:
                sun = 1 if (x < 56 and y < 33) else 0
                c_brk = (y - 15) % 5 == 0
                if flute == 0:
                    col = C("kuro", 1 if not c_brk else 0)
                elif flute == 1:
                    col = C("ibushi", 3 if c_brk else (4 + sun))
                elif flute == 2:
                    col = C("kawara", 2 if c_brk else (3 + sun))
                else:
                    col = C("ibushi", 1 if x > 66 else 2)
            cv.p(x, y, col)

    # Stepped Edo `Udatsu` White Plaster Firewalls on Left (`x=4..9`) & Right (`x=86..91`)
    for ux0, ux1, u_sun in ((4, 9, True), (86, 91, False)):
        cv.rect(ux0, 22, ux1, 45, C("white", 0))
        cv.rect(ux0 + 1, 24, ux1 - 1, 44, C("white", 6 if u_sun else 4))
        cv.hline(ux0 - 1, ux1 + 1, 22, C("ibushi", 6 if u_sun else 4))
        cv.hline(ux0 - 1, ux1 + 1, 23, C("ibushi", 1))
        cv.hline(ux0, ux1, 33, C("ibushi", 5 if u_sun else 3))

    # Main roof ridge (`oomune`, `x=9..86, y=12..15`)
    cv.rect(9, 12, 86, 15, C("ibushi", 0))
    for x in range(10, 86):
        cv.p(x, 13, C("kawara", 6 if x % 3 != 0 else 3))
        cv.p(x, 14, C("ibushi", 4))

    # Raised `Koshi-Yane` Forge Smoke-Vent Monitor (`x=25..62, y=4..16`) + Forge Smoke Wisp
    cv.rect(27, 10, 60, 15, C("darkwood", 1))
    for x in range(29, 59, 3):
        cv.vline(x, 11, 14, C("wood", 4))
        cv.p(x + 1, 12, C("orange", 4 if 35 <= x <= 44 else 2))
    for y in range(5, 11):
        rx0, rx1 = 26 - (y - 5) // 2, 61 + (y - 5) // 2
        for x in range(rx0, rx1 + 1):
            flute = x % 3
            if x in (rx0, rx1) or y == 5:
                cv.p(x, y, C("ibushi", 0))
            elif y == 6:
                cv.p(x, y, C("kawara", 7 if flute != 0 else 4))
            elif y == 10:
                cv.p(x, y, C("ibushi", 6 if flute == 1 else 2))
            else:
                cv.p(x, y, C("ibushi", 4 if flute == 1 else 2))

    # Subtle forge smoke & ember spark drifting from vent (`y=1..4`)
    for sx_p, sy_p, scol in (
        (38, 4, C("coolwhite", 3)), (39, 3, C("coolwhite", 4)), (40, 3, C("white", 5)),
        (42, 2, C("coolwhite", 4)), (43, 2, C("white", 6)), (45, 1, C("coolwhite", 3)),
        (36, 2, C("orange", 5)),
    ):
        cv.p(sx_p, sy_p, scol)

    return cv


# ==============================================================================
# 4. TRADITIONAL WHITE-PLASTER & DARK-CEDAR SAKE BREWERY — SAKAGURA (7x6 = 112x96px)
#    signSlot: {"dx": 2, "dy": 3, "w": 3, "h": 1} -> x=32..79, y=48..63
# ==============================================================================
def build_sake_brewery_sakagura() -> Canvas:
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow, Granite Plinth & Entrance Flagstones (y=84..94)
    # ------------------------------------------------------------------
    draw_edo_contact_shadow(cv, 4, 88, 107, 94)

    cv.rect(6, 85, 105, 90, C("stone", 0))
    for x in range(7, 105):
        if 33 <= x <= 62:
            cv.p(x, 86, C("flagstone", 4))
            cv.p(x, 87, C("flagstone", 3))
            cv.p(x, 88, C("flagstone", 5 if x < 52 else 4))
            cv.p(x, 89, C("flagstone", 2))
            cv.p(x, 91, C("flagstone", 3))
        else:
            cv.p(x, 86, C("stone", 5 if x < 33 else 4))
            cv.vline(x, 87, 89, C("stone", 3 if (x % 9 != 0) else 1))

    # ------------------------------------------------------------------
    # B. Sakagura Walls: Pure White `Shikkui`, Dark Cedar & `Namako-Kabe` Base (y=45..85)
    # ------------------------------------------------------------------
    cv.rect(6, 45, 105, 85, C("darkwood", 0))

    # Left `Dozo` Storehouse Wing (`x=8..31, y=46..85`): thick white shikkui + namako-kabe base
    for y in range(46, 70):
        for x in range(8, 32):
            cv.p(x, y, C("white", 6 if (x < 26 and y >= 48) else 5))
    cv.hline(8, 31, 46, C("coolwhite", 2))
    cv.hline(8, 31, 70, C("darkwood", 1))
    draw_namako_kabe_panel(cv, 8, 71, 31, 85, 28)

    # Deep-set iron-barred `kura` fermentation window on left wing (`x=13..25, y=50..59`)
    cv.rect(13, 50, 25, 59, C("coolwhite", 1))
    cv.rect(14, 51, 24, 58, C("kuro", 0))
    for x in range(16, 24, 2):
        cv.vline(x, 52, 57, C("steel", 4))
    cv.hline(12, 26, 59, C("white", 4))

    # Right Dark-Cedar (`Yakisugi`) & White-Shikkui Wing (`x=64..103, y=46..85`)
    for y in range(46, 61):
        for x in range(64, 104):
            cv.p(x, y, C("white", 5 if x < 84 else 4))
    # Dark vertical `yakisugi` cedar clapboard band (`y=61..73`) + slatted brewery vent
    for y in range(61, 74):
        for x in range(64, 104):
            plank = (x - 64) % 3
            cv.p(x, y, C("darkwood", 3 if plank == 0 else (2 if plank == 1 else 1)))
    cv.rect(83, 49, 98, 57, C("darkwood", 1))
    for x in range(85, 97, 2):
        cv.vline(x, 50, 56, C("wood", 4))
    draw_namako_kabe_panel(cv, 64, 74, 103, 85, 78)

    # ------------------------------------------------------------------
    # C. Central Brewery Entrance (`dx=2..3`, `x=32..63, y=64..86`) & `Sugidama`
    # ------------------------------------------------------------------
    cv.rect(32, 64, 63, 86, C("darkwood", 1))
    cv.rect(34, 65, 61, 86, C("asphalt", 0))

    # Sliding cedar `kura-do` lattice doors left (`x=34..40`) & right (`x=55..61`)
    for dx0, dx1, d_sun in ((34, 40, True), (55, 61, False)):
        cv.rect(dx0, 66, dx1, 86, C("wood", 3 if d_sun else 2))
        for x in range(dx0 + 1, dx1, 2):
            cv.vline(x, 67, 85, C("cedar", 4 if d_sun else 3))
        cv.hline(dx0, dx1, 76, C("darkwood", 1))

    # Glimpsed giant cedar `kioke` sake fermentation vat + stirring paddle inside dark `kura`
    cv.rect(43, 74, 52, 85, C("wood", 2))
    for vx in range(44, 52, 2):
        cv.vline(vx, 75, 84, C("wood", 3))
    cv.hline(43, 52, 74, C("cedar", 4))
    cv.hline(43, 52, 78, C("cha", 5))
    cv.hline(43, 52, 82, C("cha", 4))
    # Brewer's wooden `kai-bo` mash paddle leaning beside vat + warm interior lantern glint
    cv.line(41, 85, 44, 73, C("cedar", 5))
    cv.p(53, 75, C("orange", 5))
    cv.p(53, 76, C("orange", 3))

    # Short Indigo Brewer's `Noren` (`x=35..60, y=65..72`) with circular `Janome` ring emblem (ZERO text!)
    cv.hline(34, 61, 65, C("cedar", 5))
    for nx0, nx1 in ((35, 42), (44, 51), (53, 60)):
        cv.rect(nx0, 66, nx1, 72, C("navy", 2))
        cv.vline(nx0, 66, 72, C("navy", 3))
        cv.hline(nx0, nx1, 72, C("navy", 4))
    # Traditional Sake Brewer's `Janome` (white bullseye circle) on center noren panel
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d2 = dx * dx + dy * dy
            if 2 <= d2 <= 5:
                cv.p(47 + dx, 69 + dy, C("white", 6))

    # Projecting Lower Entrance `Hisashi` Eave Rooflet (`x=21..74, y=61..64`)
    cv.hline(21, 74, 61, C("ibushi", 0))
    for x in range(22, 74):
        cv.p(x, 62, C("kawara", 6 if x % 3 == 1 else 3))
        cv.p(x, 63, C("ibushi", 5 if x % 2 == 0 else 2))
    cv.hline(22, 73, 64, C("darkwood", 0))

    # Iconic Hanging Green Cedar `Sugidama` (`스기다마 / 酒林`) Ball under Eaves (`cx=26, cy=71.5`)
    cv.vline(26, 64, 65, C("cha", 6))
    # Pitched mini cedar rooflet (`kazari-yane`, `y=65..67`) + bottom braided tassel
    cv.hline(24, 28, 65, C("wood", 4))
    cv.hline(22, 30, 66, C("cedar", 5))
    cv.hline(21, 31, 67, C("darkwood", 1))
    for y in range(67, 78):
        for x in range(20, 33):
            dx_s = x - 26.0
            dy_s = y - 72.0
            d2 = dx_s * dx_s + dy_s * dy_s
            notch = (_hnoise(x, y, 57) % 3 == 0)
            if d2 <= (24.0 if notch else 29.5):
                tuft = _hnoise(x // 2, y // 2, 83) % 3
                if d2 >= 20.5 and (dx_s > 0.5 or dy_s > 1.0):
                    cv.p(x, y, C("foliage", 0))
                elif dx_s <= -1.0 and dy_s <= -0.5:
                    cv.p(x, y, C("midori", 6 if tuft == 0 else 5))
                elif dx_s + dy_s < 2.2:
                    cv.p(x, y, C("green", 4 if tuft != 1 else 3))
                else:
                    cv.p(x, y, C("foliage", 2 if tuft == 0 else 1))
    cv.p(26, 78, C("cha", 6))
    cv.p(26, 79, C("red", 3))

    # ------------------------------------------------------------------
    # D. Stacked Straw-Wrapped `Komodaru` Sake Casks (`x=67..103, y=66..91`, ZERO Kanji!)
    # ------------------------------------------------------------------
    # Low timber display stand (`x=67..103, y=88..91`)
    cv.rect(67, 88, 103, 91, C("darkwood", 1))
    cv.hline(67, 103, 88, C("wood", 5))

    def draw_komodaru_cask(bx0: int, by0: int) -> None:
        """16x14px 3/4 straw-mat `komodaru` sake barrel with braided ropes & crest (ZERO text!)."""
        # Barrel outline (`16w x 14h`)
        for dy in range(14):
            inset = 2 if dy in (0, 13) else (1 if dy in (1, 12) else 0)
            for dx in range(inset, 16 - inset):
                x, y = bx0 + dx, by0 + dy
                if dx in (inset, 15 - inset) or dy in (0, 13):
                    cv.p(x, y, C("cha", 1))
                elif dy <= 3:
                    # 3/4 circular cedar top lid + woven straw rim
                    if 3 <= dx <= 12 and dy in (1, 2):
                        cv.p(x, y, C("cedar", 6 if dy == 1 else 5))
                    else:
                        cv.p(x, y, C("cha", 7))
                else:
                    # Woven golden straw mat (`komo`) + black/indigo diagonal binding ropes
                    rope = ((dx + dy) % 5 == 0) or (dy in (5, 11))
                    if rope:
                        cv.p(x, y, C("navy", 1 if dx < 11 else 0))
                    else:
                        sun_b = 1 if dx < 9 else (-1 if dx > 12 else 0)
                        cv.p(x, y, C("cha", max(4, min(7, 6 + sun_b - (dy % 2)))))
        # Crisp circular vermilion & white Kamon crest medallion on front (ZERO Kanji!)
        cv.rect(bx0 + 6, by0 + 6, bx0 + 9, by0 + 9, C("white", 6))
        cv.rect(bx0 + 7, by0 + 7, bx0 + 8, by0 + 8, C("red", 3))
        cv.p(bx0 + 7, by0 + 7, C("orange", 5))

    # Bottom 2 casks + 1 centered top cask (`2+1` celebratory pyramid!)
    draw_komodaru_cask(68, 75)
    draw_komodaru_cask(86, 75)
    draw_komodaru_cask(77, 62)

    # ------------------------------------------------------------------
    # E. Mode-1 Sake-Gourd & Cedar-Cup Pictogram Plaque (`signSlot`: dx=2, dy=3, w=3, h=1)
    #    Pixel box: x=32..79, y=48..63 — ZERO Kanji/Kana/Hangul/English text!
    # ------------------------------------------------------------------
    for y in range(46, 61):
        for x in range(32, 64):
            cv.p(x, y, C("white", 6 if x < 54 else 5))

    cv.rect(34, 48, 77, 60, C("darkwood", 0))
    cv.rect(35, 49, 76, 59, C("wood", 3))
    cv.hline(35, 76, 49, C("cha", 6))
    cv.vline(35, 49, 59, C("cha", 5))
    cv.rect(37, 51, 74, 57, C("kuro", 1))
    for kx, ky in ((36, 50), (75, 50), (36, 58), (75, 58)):
        cv.p(kx, ky, C("orange", 5))

    # Pictogram 1: Figure-8 Golden Sake Bottle-Gourd (`Hyōtan`, `cx=47, y=51..57`) + Vermilion Cord
    cv.p(47, 51, C("red", 4))
    cv.rect(46, 52, 48, 53, C("orange", 5))
    cv.p(46, 52, C("white", 6))
    cv.hline(46, 48, 54, C("red", 3))
    cv.p(49, 54, C("red", 4))
    cv.p(50, 55, C("red", 3))
    for dy_g, hw_g in ((55, 3), (56, 3), (57, 2)):
        for dx_g in range(-hw_g, hw_g + 1):
            col_g = C("white", 6) if (dx_g == -1 and dy_g == 55) else C("orange", 5 if dx_g <= 0 else 4)
            cv.p(47 + dx_g, dy_g, col_g)

    # Vermilion `Sakazuki` Saucer Cup (`x=52..55, y=55..57`) + Square Cedar `Masu` Cup (`x=58..66, y=52..57`)
    cv.hline(52, 55, 56, C("red", 3))
    cv.hline(53, 54, 57, C("red", 2))
    cv.hline(53, 54, 55, C("white", 6))
    cv.rect(58, 53, 66, 57, C("cha", 5))
    cv.hline(58, 66, 53, C("cha", 7))
    cv.vline(58, 53, 57, C("cha", 6))
    cv.hline(59, 65, 54, C("glass", 6))
    cv.hline(60, 64, 53, C("white", 6))
    cv.vline(66, 53, 57, C("cha", 3))
    cv.p(62, 55, C("cha", 3))

    # Flanking golden rice-ear sprigs (`ine`) on left (`x=39..42`) & right (`x=69..72`)
    for rx_s, m_s in ((39, 1), (72, -1)):
        cv.line(rx_s, 56, rx_s + m_s * 2, 52, C("orange", 5))
        cv.p(rx_s + m_s, 52, C("cha", 7))
        cv.p(rx_s + m_s * 2, 54, C("cha", 7))
        cv.p(rx_s + m_s, 55, C("orange", 4))

    # ------------------------------------------------------------------
    # F. Heavy `Ibushi-Kawara` Sakagura Storehouse Roof & Vent Turret (y=3..46)
    # ------------------------------------------------------------------
    cv.hline(4, 107, 45, C("kuro", 0))
    for rx in range(6, 106, 4):
        cv.p(rx, 45, C("wood", 4))

    # Broad 3/4 fluted `ibushi-kawara` storehouse roof (`y=13..44`, `x=3..108`)
    for y in range(13, 45):
        t = (y - 13) / 31.0
        flare = int(round(t * 6))
        rx0, rx1 = 9 - flare, 102 + flare
        for x in range(rx0, rx1 + 1):
            flute = (x - 56) % 4
            if x in (rx0, rx1):
                col = C("ibushi", 0)
            elif y == 44:
                col = C("ibushi", 6 if flute in (1, 2) else 1)
            elif y == 43:
                col = C("kawara", 7 if flute == 1 else 2)
            else:
                sun = 1 if (x < 66 and y < 32) else 0
                c_brk = (y - 13) % 5 == 0
                if flute == 0:
                    col = C("ibushi", 0 if c_brk else 1)
                elif flute == 1:
                    col = C("ibushi", 3 if c_brk else min(7, 4 + sun + (1 if y <= 19 else 0)))
                elif flute == 2:
                    col = C("kawara", 2 if c_brk else (3 + sun))
                else:
                    col = C("ibushi", 2 if x < 82 else 1)
            cv.p(x, y, col)

    # Thick Fireproof White `Dozo` Stepped Gable Borders (`x=4..9` & `x=102..107`, `y=18..44`)
    for gx0, gx1, g_sun in ((4, 9, True), (102, 107, False)):
        cv.rect(gx0, 18, gx1, 44, C("white", 0))
        cv.rect(gx0 + 1, 20, gx1 - 1, 43, C("white", 6 if g_sun else 4))
        cv.hline(gx0 - 1, gx1 + 1, 18, C("ibushi", 6 if g_sun else 4))
        cv.hline(gx0 - 1, gx1 + 1, 19, C("ibushi", 1))
        cv.hline(gx0, gx1, 30, C("ibushi", 5 if g_sun else 3))

    # Main roof ridge (`oomune`, `x=9..102, y=10..13`) + `onigawara` endcaps
    cv.rect(9, 10, 102, 13, C("ibushi", 0))
    for x in range(11, 101):
        cv.p(x, 11, C("kawara", 7 if x % 3 != 0 else 4))
        cv.p(x, 12, C("ibushi", 4))
    for ox in (9, 100):
        cv.rect(ox, 8, ox + 2, 12, C("ibushi", 5))
        cv.p(ox + 1, 8, C("kawara", 7))

    # Raised Sakagura Steaming-Rice Vent Cupola (`Koshi-Yane`, `x=39..72, y=3..14`)
    cv.rect(41, 8, 70, 13, C("white", 5))
    for x in range(44, 68, 3):
        cv.vline(x, 9, 12, C("darkwood", 2))
        cv.vline(x + 1, 9, 12, C("wood", 4))
    for y in range(3, 9):
        rx0, rx1 = 39 - (y - 3) // 2, 72 + (y - 3) // 2
        for x in range(rx0, rx1 + 1):
            flute = x % 3
            if x in (rx0, rx1) or y == 3:
                cv.p(x, y, C("ibushi", 0))
            elif y == 4:
                cv.p(x, y, C("kawara", 7 if flute != 0 else 4))
            elif y == 8:
                cv.p(x, y, C("ibushi", 6 if flute == 1 else 2))
            else:
                cv.p(x, y, C("ibushi", 4 if flute == 1 else 2))

    return cv


# ==============================================================================
# METADATA (`meta_f67.json`) & CLI VERIFICATION PIPELINE
# ==============================================================================
METADATA_F67 = [
    {
        "id": "se-f18-bld-tenshu-castle-keep",
        "name": "전국 다이묘 백로성 천수각",
        "type": "building",
        "w": 8,
        "h": 9,
        "signSlot": {"dx": 3, "dy": 6, "w": 2, "h": 1},
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "building",
            "castle",
            "tenshu",
            "keep",
            "daimyo",
        ],
        "description": "부채꼴 경사의 화강암 이시가키 성벽과 철징 박힌 남문 쿠로가네몬, 순백 히메지 백회벽과 치도리하후·카라하후 3층 이부시 기와 지붕, 한 쌍의 황금 샤치호코와 황금 가몬 현판을 갖춘 다이묘 천수각",
    },
    {
        "id": "se-f18-bld-samurai-bukeyashiki-gate",
        "name": "무가저택 나가야몬 장옥문",
        "type": "building",
        "w": 8,
        "h": 6,
        "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "building",
            "samurai",
            "bukeyashiki",
            "nagayamon",
            "gatehouse",
        ],
        "description": "마름모꼴 나마코카베 해삼벽 하단과 순백 백회벽 돌출 격자창 문번소, 중후한 이부시 기와 팔작지붕과 활짝 열린 중앙 목조 대문, 교차 매깃털 가몬 현판을 갖춘 사무라이 무가저택 나가야몬",
    },
    {
        "id": "se-f18-bld-katana-swordsmith-kajiya",
        "name": "에도 명검 대장간 카지야",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "building",
            "smithy",
            "kajiya",
            "katana",
            "swordsmith",
        ],
        "description": "연기 배출 솟을지붕과 방화벽 우다츠를 얹은 이부시 기와 마치야, 걷어 올린 남색 노렌 너머로 붉게 타오르는 타타라 화덕과 모루, 야외 담금질 수조와 교차 일본도·망치 픽토그램 현판을 갖춘 카지야",
    },
    {
        "id": "se-f18-bld-sake-brewery-sakagura",
        "name": "에도 전통 양조장 사카구라",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "building",
            "sakagura",
            "brewery",
            "sake",
            "kura",
        ],
        "description": "나마코카베 기단과 순백 백회벽·그을린 삼나무 판벽, 처마 밑 푸른 스기다마 삼나무 공과 가몬 문양 짚단 술통 코모다루 더미, 조롱박·마스 술잔 픽토그램 현판을 갖춘 전통 사카구라",
    },
]

BUILDERS = [
    ("se-f18-bld-tenshu-castle-keep.png", build_tenshu_castle_keep, (128, 144)),
    ("se-f18-bld-samurai-bukeyashiki-gate.png", build_samurai_bukeyashiki_gate, (128, 96)),
    ("se-f18-bld-katana-swordsmith-kajiya.png", build_katana_swordsmith_kajiya, (96, 96)),
    ("se-f18-bld-sake-brewery-sakagura.png", build_sake_brewery_sakagura, (112, 96)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_f67.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f67_se_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_F67, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_F67)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
