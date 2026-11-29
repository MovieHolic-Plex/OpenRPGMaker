#!/usr/bin/env python3
"""OGv2 Murim Wave W05 — Murim Dojo & Martial Arts Training Yard Props.

Generates 6 strict 3/4 top-down pixel-art sprites into tiledata/murim-ogv2-bundle/pieces/
locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).

Sprites:
1. mu-dojo-sandbag-frame.png   (48x48, 3x3) — Heavy Timber Sandbag & Iron-Palm Training Frame
2. mu-dojo-stone-locks.png     (32x32, 2x2) — Martial Strength Stone Locks & Brass Kettlebells
3. mu-dojo-archery-targets.png (48x32, 3x2) — Jianghu Straw Archery & Throwing-Dagger Targets
4. mu-dojo-stone-lions.png     (48x32, 3x2) — Pair of Guardian Stone Lions
5. mu-dojo-meditation-dais.png (32x32, 2x2) — Qi-Cultivation Cushions & Incense Brazier
6. mu-dojo-drum-rack.png       (32x48, 2x3) — Ceremonial Martial War Drum
"""
from __future__ import annotations

import json
import math
import sys
import shutil
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mu-dojo-sandbag-frame.png (48x48, 3x3)
# Heavy Timber Sandbag & Iron-Palm Training Frame (사주대 철사장 수련틀)
# ---------------------------------------------------------------------------
def build_sandbag_frame() -> Image.Image:
    cv = Canvas(48, 48)
    sh0 = C("kuro", 0)
    sh1 = C("stone", 0)

    # Ground contact shadows: rear rail, front stone plinths, hanging bag drop shadows, iron-sand basin
    cv.hline(5, 31, 35, sh1)
    cv.rect(2, 42, 11, 44, sh0)
    cv.rect(25, 42, 34, 44, sh0)
    cv.hline(9, 27, 42, sh0)
    cv.hline(10, 26, 43, sh1)
    # Soft opaque drop-shadow ovals beneath the two suspended sandbags
    cv.ellipse_fill(13.5, 38.5, 3.6, 1.4, sh1)
    cv.ellipse_fill(22.5, 37.5, 3.4, 1.3, sh1)
    # Iron-sand basin ground shadow on the right
    cv.rect(33, 42, 46, 44, sh0)
    cv.hline(35, 45, 45, sh0)

    # Rear 3/4 stabilizer rail & rear foot extensions (gives unmistakable 3/4 depth)
    cv.hline(6, 30, 32, C("wood", 5))
    cv.hline(6, 30, 33, C("wood", 3))
    cv.hline(6, 30, 34, C("darkwood", 0))
    for rx in (5, 27):
        cv.rect(rx, 31, rx + 4, 35, C("darkwood", 2))
        cv.hline(rx, rx + 4, 31, C("cedar", 4))
        cv.hline(rx, rx + 4, 35, sh0)

    # Front ground timber tie-beam connecting the two stone plinths (y=38..41)
    cv.hline(8, 28, 38, C("darkwood", 0))
    cv.hline(8, 28, 39, C("cedar", 4))
    cv.hline(8, 28, 40, C("wood", 3))
    cv.hline(8, 28, 41, C("darkwood", 1))

    # Left & Right sculpted stone anchor plinths (x=3..10 and x=26..33, y=36..43)
    for px in (3, 26):
        # Outline box
        cv.rect(px, 36, px + 7, 43, sh0)
        # 3/4 flat top face of stone plinth (y=37..38)
        cv.hline(px + 1, px + 6, 37, C("stone", 6))
        cv.hline(px + 1, px + 6, 38, C("stone", 5))
        cv.set(px + 6, 37, C("stone", 4))
        # Front beveled stone face (y=39..42)
        for y in range(39, 43):
            cv.set(px + 1, y, C("stone", 4))
            cv.set(px + 2, y, C("stone", 4))
            cv.set(px + 3, y, C("stone", 3))
            cv.set(px + 4, y, C("stone", 3))
            cv.set(px + 5, y, C("stone", 2))
            cv.set(px + 6, y, C("stone", 1))
        # Carved inner relief slot on stone front
        cv.hline(px + 2, px + 5, 40, C("stone", 2))
        cv.hline(px + 2, px + 5, 41, C("stone", 4))

    # Diagonal lower knee braces on posts
    cv.line(9, 34, 12, 38, C("wood", 4))
    cv.line(9, 35, 12, 39, C("darkwood", 1))
    cv.line(27, 34, 24, 38, C("wood", 3))
    cv.line(27, 35, 24, 39, C("darkwood", 0))

    # Two heavy vertical darkwood/wood posts (x=5..9 and x=27..31, y=8..37)
    for px in (5, 27):
        for y in range(8, 38):
            cv.set(px, y, C("darkwood", 0))
            cv.set(px + 1, y, C("cedar", 4) if y % 5 != 0 else C("wood", 5))
            cv.set(px + 2, y, C("wood", 5) if y % 7 != 0 else C("cedar", 3))
            cv.set(px + 3, y, C("wood", 3))
            cv.set(px + 4, y, C("darkwood", 1))
        # Heavy iron reinforcing bands near top and bottom of posts
        for by in (12, 35):
            cv.hline(px, px + 4, by, C("steel", 2))
            cv.set(px + 1, by, C("steel", 5))
            cv.set(px + 2, by, C("yellow", 4))  # brass rivet
            cv.set(px + 4, by, C("kuro", 0))

    # Diagonal upper corner braces under the gallows crossbeam
    for i in range(5):
        # Left brace
        cv.set(9 + i, 13 - i, C("cedar", 4))
        cv.set(9 + i, 14 - i, C("wood", 3))
        cv.set(9 + i, 15 - i, C("darkwood", 0))
        # Right brace
        cv.set(27 - i, 13 - i, C("wood", 4))
        cv.set(27 - i, 14 - i, C("wood", 2))
        cv.set(27 - i, 15 - i, C("darkwood", 0))

    # Massive overhead horizontal crossbeam in 3/4 view (x=1..35, y=3..9)
    cv.hline(2, 34, 3, C("darkwood", 0))
    # 3/4 flat top face of crossbeam (y=4..5)
    cv.hline(2, 34, 4, C("cedar", 6))
    cv.hline(20, 34, 4, C("cedar", 5))
    cv.hline(2, 34, 5, C("wood", 6))
    # Front vertical face of crossbeam (y=6..8)
    cv.hline(1, 35, 6, C("wood", 4))
    cv.hline(1, 35, 7, C("wood", 3))
    cv.hline(1, 35, 8, C("darkwood", 2))
    cv.hline(2, 34, 9, C("darkwood", 0))
    # End-grain tenon caps on left (x=1..3) and right (x=33..35)
    cv.vline(1, 4, 8, C("darkwood", 0))
    cv.vline(2, 5, 7, C("cedar", 5))
    cv.vline(35, 4, 8, C("darkwood", 0))
    cv.vline(34, 5, 7, C("darkwood", 2))
    # Post cap mortises poking slightly at top of crossbeam (x=6..8 and x=28..30, y=2..4)
    for px in (6, 28):
        cv.hline(px, px + 2, 2, C("darkwood", 0))
        cv.hline(px, px + 2, 3, C("cedar", 5))
        cv.set(px + 2, 3, C("wood", 4))

    # Iron suspension collars wrapped around crossbeam at x=12..15 and x=21..24
    for cx0 in (12, 21):
        cv.vline(cx0, 3, 9, C("kuro", 0))
        cv.vline(cx0 + 1, 4, 8, C("steel", 5))
        cv.vline(cx0 + 2, 4, 8, C("steel", 3))
        cv.vline(cx0 + 3, 3, 9, C("kuro", 0))
        cv.set(cx0 + 1, 4, C("steel", 6))

    # Helper to draw a heavy cylindrical canvas sandbag in 3/4 view
    def draw_sandbag(x0: int, y_top: int, y_bot: int, warm_straw: bool) -> None:
        cx_l = x0 + 3
        cx_r = x0 + 4
        # Iron ring & braided hemp rope (y=10 .. y_top-2)
        cv.set(cx_l, 10, C("steel", 5))
        cv.set(cx_r, 10, C("steel", 2))
        for ry in range(11, y_top - 1):
            cv.set(cx_l, ry, C("straw", 5) if ry % 2 == 0 else C("straw", 4))
            cv.set(cx_r, ry, C("straw", 2) if ry % 2 == 0 else C("wood", 3))
        # Gathered canvas crown / ruffled ear above knot
        cv.hline(x0 + 2, x0 + 5, y_top - 2, C("darkwood", 0))
        cv.set(x0 + 2, y_top - 1, C("kinari", 4))
        cv.set(x0 + 3, y_top - 1, C("cream", 6))
        cv.set(x0 + 4, y_top - 1, C("straw", 4))
        cv.set(x0 + 5, y_top - 1, C("darkwood", 1))
        # Tight hemp neck binding
        cv.hline(x0 + 1, x0 + 6, y_top, C("straw", 3))
        cv.set(x0 + 2, y_top, C("straw", 5))
        cv.set(x0 + 3, y_top, C("yellow", 4))
        cv.set(x0 + 6, y_top, C("darkwood", 0))

        # Plump cylindrical bag body (x0 .. x0+7, width 8px)
        mid_y = (y_top + y_bot) // 2
        for y in range(y_top + 1, y_bot):
            if y == y_top + 1:
                # Curved 3/4 top shoulder highlight
                cols = [
                    C("darkwood", 0),
                    C("cream", 5),
                    C("cream", 6),
                    C("cream", 6),
                    C("kinari", 5),
                    C("straw", 4),
                    C("straw", 2),
                    C("darkwood", 0),
                ]
            elif mid_y - 2 <= y <= mid_y + 1:
                # Crimson red martial strike sash wrapped tightly around belly
                if y == mid_y - 2:
                    cols = [
                        C("maple", 0),
                        C("red", 3),
                        C("red", 5),
                        C("red", 4),
                        C("red", 4),
                        C("red", 2),
                        C("maple", 1),
                        C("darkwood", 0),
                    ]
                elif y == mid_y + 1:
                    cols = [
                        C("maple", 0),
                        C("red", 2),
                        C("red", 3),
                        C("red", 2),
                        C("maple", 2),
                        C("maple", 1),
                        C("red", 0),
                        C("darkwood", 0),
                    ]
                else:
                    cols = [
                        C("maple", 0),
                        C("red", 3),
                        C("red", 4),
                        C("red", 5),
                        C("red", 3),
                        C("red", 2),
                        C("maple", 1),
                        C("darkwood", 0),
                    ]
            elif y >= y_bot - 2:
                # Reinforced leather/hemp bottom cup
                cols = [
                    C("darkwood", 0),
                    C("wood", 4),
                    C("cedar", 5),
                    C("cedar", 4),
                    C("wood", 4),
                    C("wood", 2),
                    C("darkwood", 2),
                    C("darkwood", 0),
                ]
            else:
                # Heavy woven canvas body (kinari vs warm straw) — smooth cylindrical shading
                if warm_straw:
                    cols = [
                        C("darkwood", 0),
                        C("straw", 4),
                        C("cream", 6) if y < mid_y else C("straw", 5),
                        C("straw", 5),
                        C("straw", 4) if (y % 4 != 0) else C("straw", 3),
                        C("straw", 3),
                        C("straw", 2),
                        C("darkwood", 0),
                    ]
                else:
                    cols = [
                        C("darkwood", 0),
                        C("kinari", 3),
                        C("cream", 6) if y < mid_y else C("kinari", 5),
                        C("kinari", 4),
                        C("kinari", 3) if (y % 4 != 0) else C("straw", 3),
                        C("kinari", 2),
                        C("kinari", 1),
                        C("darkwood", 0),
                    ]
            for dx, col in enumerate(cols):
                cv.set(x0 + dx, y, col)

        # Tied crimson sash knot & hanging tail on front of bag
        cv.set(x0 + 3, mid_y, C("red", 5))
        cv.set(x0 + 4, mid_y + 1, C("red", 4))
        cv.set(x0 + 3, mid_y + 2, C("red", 4))
        cv.set(x0 + 4, mid_y + 2, C("maple", 2))
        cv.set(x0 + 3, mid_y + 3, C("red", 3))

        # Rounded bottom outline
        cv.hline(x0 + 1, x0 + 6, y_bot, C("darkwood", 0))
        cv.hline(x0 + 2, x0 + 5, y_bot - 1, C("wood", 3))
        cv.set(x0 + 2, y_bot - 1, C("cedar", 4))

    draw_sandbag(10, 15, 34, warm_straw=False)  # Left heavy kinari canvas bag
    draw_sandbag(19, 14, 31, warm_straw=True)   # Right slightly higher straw canvas bag

    # -----------------------------------------------------------------------
    # Right-side Stone Iron-Palm Sand Basin (철사장 모래독/화로, x=33..46, y=25..43)
    # -----------------------------------------------------------------------
    # Stepped square stone pedestal base (x=34..45, y=34..43)
    cv.rect(34, 39, 45, 43, sh0)
    cv.hline(35, 44, 39, C("stone", 5))
    cv.hline(35, 44, 40, C("stone", 4))
    for x in range(35, 45):
        sh_c = C("stone", 4) if x < 39 else (C("stone", 3) if x < 42 else C("stone", 1))
        cv.set(x, 41, sh_c)
        cv.set(x, 42, C("stone", 2) if x < 40 else C("stone", 1))

    # Sculpted stone waist under basin (x=35..44, y=33..38)
    cv.rect(35, 33, 44, 38, sh0)
    for y in range(34, 39):
        for x in range(36, 44):
            col = C("stone", 4) if x < 39 else (C("stone", 3) if x < 41 else C("stone", 2))
            if y == 36:
                col = C("stone", 2) if x < 40 else C("stone", 1)
            cv.set(x, y, col)

    # Clean pixel-sculpted octagonal/oval stone basin bowl in 3/4 view (x=33..46, y=25..33)
    basin_rows = [
        (25, 36, 43),
        (26, 34, 45),
        (27, 33, 46),
        (28, 33, 46),
        (29, 33, 46),
        (30, 33, 46),
        (31, 34, 45),
        (32, 35, 44),
        (33, 36, 43),
    ]
    for y, bx0, bx1 in basin_rows:
        cv.hline(bx0, bx1, y, sh0)
        if 26 <= y <= 32:
            for x in range(bx0 + 1, bx1):
                if y >= 31:
                    # Lower stone bowl belly
                    cv.set(x, y, C("stone", 4) if x < 39 else (C("stone", 3) if x < 42 else C("stone", 2)))
                else:
                    # 3/4 Flat stone rim top face
                    cv.set(x, y, C("stone", 6) if (x + y < 67) else (C("stone", 5) if x < 42 else C("stone", 3)))

    # Interior dark coarse iron-sand bed (철사, y=27..30, x=35..44)
    sand_rows = [
        (27, 36, 43),
        (28, 35, 44),
        (29, 35, 44),
        (30, 36, 43),
    ]
    for y, sx0, sx1 in sand_rows:
        for x in range(sx0, sx1 + 1):
            if (x + y) % 3 == 0:
                cv.set(x, y, C("steel", 3))
            elif (x * 3 + y) % 5 == 0:
                cv.set(x, y, C("kuro", 3))
            else:
                cv.set(x, y, C("kuro", 1))
    # Subtle warm mineral / heated sand glints & palm strike hollows
    cv.set(38, 28, C("steel", 4))
    cv.set(41, 29, C("cha", 4))
    cv.set(39, 29, C("kuro", 0))
    cv.set(40, 28, C("steel", 2))

    # Folded cotton strike-conditioning pad draped on front-left rim (x=35..38, y=30..32)
    cv.rect(35, 30, 38, 32, C("darkwood", 0))
    cv.hline(35, 37, 30, C("cream", 6))
    cv.hline(35, 37, 31, C("cream", 4))
    cv.set(36, 31, C("red", 3))  # crimson stitch stripe

    return cv.im


# ---------------------------------------------------------------------------
# 2. mu-dojo-stone-locks.png (32x32, 2x2)
# Martial Strength Stone Locks & Brass Kettlebells (석쇄 역사 수련석)
# ---------------------------------------------------------------------------
def build_stone_locks() -> Image.Image:
    cv = Canvas(32, 32)
    sh0 = C("kuro", 0)
    sh1 = C("stone", 0)

    # Ground contact shadow beneath the low wooden rack mat
    cv.rect(2, 28, 30, 29, sh0)
    cv.hline(3, 29, 30, sh1)

    # Low heavy wooden rack pad in 3/4 view (x=1..29, y=14..28)
    cv.rect(1, 14, 29, 28, C("darkwood", 0))
    # Flat 3/4 planked top surface (x=2..28, y=15..25)
    for y in range(15, 26):
        for x in range(2, 29):
            if y in (18, 22):
                col = C("wood", 3)
            elif x == 2 or y == 15:
                col = C("cedar", 5)
            elif x > 24:
                col = C("wood", 4)
            else:
                col = C("cedar", 4) if (x + y) % 5 != 0 else C("wood", 5)
            cv.set(x, y, col)
    # Iron corner rivets on wooden mat
    for rx, ry in ((3, 16), (27, 16), (3, 24), (27, 24)):
        cv.set(rx, ry, C("steel", 4))
    # Front vertical timber edge (y=26..27) & cleat feet (y=28)
    cv.hline(2, 28, 26, C("cedar", 3))
    cv.hline(2, 28, 27, C("wood", 2))
    for fx in (3, 14, 25):
        cv.hline(fx, fx + 2, 28, C("darkwood", 2))

    # Helper to draw a carved 3/4 Chinese Stone Lock (석쇄) with clear top face & grip cutout
    def draw_lock(
        x0: int,
        y0: int,
        w: int,
        h: int,
        ramp: str,
        is_bronze: bool = False,
        red_cord: bool = False,
    ) -> None:
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        y_shoulder = y0 + 4

        # Drop contact shadow on rack pad
        cv.hline(x0 + 1, min(28, x1 + 1), min(27, y1 + 1), sh0)

        # 1) Main trapezoidal/rectangular weight body (y_shoulder .. y1)
        cv.rect(x0, y_shoulder, x1, y1, C("darkwood", 0) if is_bronze else sh0)

        # 3/4 Top flat shoulder face around the handle (y_shoulder + 1 .. y_shoulder + 2)
        top_hi = C("yellow", 5) if is_bronze else C(ramp, 6 if ramp == "stone" else 5)
        top_mid = C("yellow", 4) if is_bronze else C(ramp, 5 if ramp == "stone" else 4)
        cv.hline(x0 + 1, x1 - 1, y_shoulder + 1, top_hi)
        cv.hline(x0 + 1, x1 - 1, y_shoulder + 2, top_mid)
        cv.set(x1 - 1, y_shoulder + 1, top_mid)

        # Front vertical sculpted face (y_shoulder + 3 .. y1 - 1)
        for y in range(y_shoulder + 3, y1):
            for x in range(x0 + 1, x1):
                rel = (x - (x0 + 1)) / max(1, (w - 3))
                if is_bronze:
                    if rel < 0.35:
                        col = C("yellow", 4)
                    elif rel < 0.7:
                        col = C("orange", 3)
                    else:
                        col = C("cha", 2)
                else:
                    hi_idx = 4 if ramp == "stone" else 4
                    mid_idx = 3 if ramp == "stone" else 3
                    lo_idx = 1 if ramp == "stone" else 1
                    col = C(ramp, hi_idx if rel < 0.35 else (mid_idx if rel < 0.72 else lo_idx))
                cv.set(x, y, col)

        # Recessed decorative panel / boss on front face
        if w >= 9 and (y1 - y_shoulder) >= 8:
            cv.rect(x0 + 3, y_shoulder + 4, x1 - 3, y1 - 2, C(ramp, 2))
            cv.hline(x0 + 3, x1 - 3, y1 - 2, C(ramp, 4))
            cv.set(x0 + 4, y_shoulder + 5, C(ramp, 5))
        elif is_bronze:
            # Gleaming golden embossed boss on front of bronze kettlebell-lock
            cv.set(x0 + 3, y_shoulder + 4, C("yellow", 5))
            cv.set(x0 + 4, y_shoulder + 4, C("yellow", 4))
            cv.set(x0 + 3, y_shoulder + 5, C("orange", 4))
        elif w >= 8:
            cv.hline(x0 + 2, x1 - 2, y_shoulder + 4, C(ramp, 2))

        # 2) Carved Padlock Arch Handle on top (x0+1 .. x1-1, y0 .. y_shoulder + 1)
        hx0 = x0 + 1
        hx1 = x1 - 1
        cv.rect(hx0, y0, hx1, y_shoulder, C("darkwood", 0) if is_bronze else sh0)
        # Top horizontal grip bar with 3/4 top highlight (y0+1 .. y0+2)
        bar_hi = C("yellow", 5) if is_bronze else (C("white", 5) if ramp == "stone" else C(ramp, 5))
        bar_lo = C("orange", 3) if is_bronze else C(ramp, 4 if ramp == "stone" else 3)
        cv.hline(hx0 + 1, hx1 - 1, y0 + 1, bar_hi)
        cv.hline(hx0 + 1, hx1 - 1, y0 + 2, bar_lo)
        # Vertical side posts of handle (stop cleanly at y_shoulder so top face stays solid)
        for hy in range(y0 + 1, y_shoulder + 1):
            cv.set(hx0 + 1, hy, bar_hi if hy <= y0 + 2 else top_mid)
            cv.set(hx1 - 1, hy, C("orange", 3) if is_bronze else C(ramp, 2))

        # Distinct DARK GRIP CUTOUT SLOT right beneath the top grip bar!
        slot_x0 = hx0 + 2
        slot_x1 = hx1 - 2
        if slot_x0 <= slot_x1:
            cv.hline(slot_x0, slot_x1, y0 + 3, sh0)
            cv.hline(slot_x0, slot_x1, y0 + 4, sh0)
            # Bright inner sill floor directly below the grip hole so the cutout pops in 3/4!
            cv.hline(slot_x0, slot_x1, y0 + 5, top_hi)

        # Optional crimson martial grip cord tied to handle post
        if red_cord:
            cv.set(hx0 + 1, y0 + 2, C("red", 4))
            cv.set(hx0 + 1, y0 + 3, C("red", 3))
            cv.set(hx0, y0 + 4, C("red", 4))

    # Back-to-front graded cluster of 4 stone/flagstone locks + 1 heavy bronze weight:
    # 1. Back-left giant master stone lock (11x15)
    draw_lock(2, 3, 11, 15, "stone", red_cord=True)
    # 2. Back-center medium-heavy flagstone lock (9x13)
    draw_lock(13, 5, 9, 13, "flagstone")
    # 3. Right-side heavy yellow/orange cast-bronze weight (8x13)
    draw_lock(21, 11, 8, 13, "yellow", is_bronze=True)
    # 4. Front-left medium stone lock (8x11)
    draw_lock(4, 15, 8, 11, "stone")
    # 5. Front-center compact flagstone novice lock (8x10)
    draw_lock(12, 16, 8, 10, "flagstone")

    return cv.im


# ---------------------------------------------------------------------------
# 3. mu-dojo-archery-targets.png (48x32, 3x2)
# Jianghu Straw Archery & Throwing-Dagger Targets (궁술 암기 표적판)
# ---------------------------------------------------------------------------
def build_archery_targets() -> Image.Image:
    cv = Canvas(48, 32)
    sh0 = C("kuro", 0)
    sh1 = C("stone", 0)

    def draw_target_stand(cx: int, cy: int) -> None:
        # 1. Ground contact shadows for all 3 tripod legs (front-left, front-right, rear-center)
        cv.rect(cx - 8, 28, cx - 4, 29, sh0)
        cv.rect(cx + 4, 28, cx + 8, 29, sh0)
        cv.rect(cx - 1, 25, cx + 1, 26, sh0)
        cv.hline(cx - 6, cx + 6, 28, sh1)
        cv.set(cx - 7, 30, sh0)
        cv.set(cx + 7, 30, sh0)

        # 2. Rear tripod support leg extending straight backward in 3/4 depth (y=21..25)
        for ry in range(21, 26):
            cv.set(cx - 1, ry, C("darkwood", 0))
            cv.set(cx, ry, C("wood", 3))
            cv.set(cx + 1, ry, C("darkwood", 0))

        # 3. Top crossed tripod finial peeking above the circular straw target (y=1..4)
        cv.set(cx - 2, 1, C("darkwood", 0))
        cv.set(cx - 1, 1, C("cedar", 5))
        cv.set(cx + 1, 1, C("wood", 4))
        cv.set(cx + 2, 1, C("darkwood", 0))
        cv.hline(cx - 2, cx + 2, 2, C("wood", 5))
        cv.set(cx, 2, C("straw", 5))  # hemp lashing knot
        cv.hline(cx - 1, cx + 1, 3, C("straw", 4))
        cv.set(cx - 2, 3, C("darkwood", 0))
        cv.set(cx + 2, 3, C("darkwood", 0))

        # 4. Splayed Left & Right front wooden tripod legs below target (y=19..29)
        for dy in range(11):
            y = 19 + dy
            lx = cx - 4 - (dy * 3) // 8
            rx = cx + 3 + (dy * 3) // 8
            # Left leg
            cv.set(lx - 1, y, C("darkwood", 0))
            cv.set(lx, y, C("cedar", 5))
            cv.set(lx + 1, y, C("wood", 3))
            cv.set(lx + 2, y, C("darkwood", 0))
            # Right leg
            cv.set(rx - 1, y, C("darkwood", 0))
            cv.set(rx, y, C("wood", 4))
            cv.set(rx + 1, y, C("wood", 2))
            cv.set(rx + 2, y, C("darkwood", 0))

        # 5. Thick 3/4 Coiled Straw Cylinder Rim (shifted +1.2x, -0.8y to show 3D thickness!)
        for y in range(cy - 10, cy + 11):
            for x in range(cx - 10, cx + 12):
                d_back = ((x - (cx + 1.0)) / 9.2) ** 2 + ((y - (cy - 0.7)) / 8.6) ** 2
                if d_back <= 1.0:
                    if d_back > 0.80:
                        cv.set(x, y, C("darkwood", 0))
                    else:
                        # Braided straw side thickness
                        cv.set(
                            x,
                            y,
                            C("straw", 5)
                            if (x + y < cx + cy - 2)
                            else (C("straw", 3) if y < cy + 2 else C("straw", 1)),
                        )

        # 6. Tilted Circular Target Face with Concentric Rings:
        # Outer woven straw border -> RED -> WHITE -> BLUE -> YELLOW bullseye!
        rx_f = 8.4
        ry_f = 7.9
        for y in range(cy - 9, cy + 10):
            for x in range(cx - 9, cx + 10):
                dist = math.sqrt(((x - cx) / rx_f) ** 2 + ((y - cy) / ry_f) ** 2)
                if dist <= 1.02:
                    ul = (x - cx) + (y - cy) < 1  # upper-left lighting hemisphere
                    if dist > 0.90:
                        col = C("darkwood", 0)
                    elif dist > 0.74:
                        # Braided straw outer rim
                        if (x + y) % 3 == 0:
                            col = C("straw", 5) if ul else C("straw", 3)
                        else:
                            col = C("straw", 4) if ul else C("straw", 2)
                    elif dist > 0.56:
                        # Ring 1: RED
                        col = C("red", 4) if ul else C("red", 2)
                    elif dist > 0.39:
                        # Ring 2: WHITE
                        col = C("white", 6) if ul else C("white", 4)
                    elif dist > 0.22:
                        # Ring 3: BLUE
                        col = C("blue", 4) if ul else C("blue", 2)
                    else:
                        # Bullseye: YELLOW
                        col = C("yellow", 5) if ul else C("yellow", 4)
                    cv.set(x, y, col)
        # Pinpoint vermilion center dot in bullseye
        cv.set(cx, cy, C("orange", 3))

        # 7. Horizontal wooden cradle crossbar across lower front of target (y=20..22)
        cv.hline(cx - 8, cx + 8, 20, C("cedar", 5))
        cv.hline(cx - 8, cx + 8, 21, C("wood", 3))
        cv.hline(cx - 8, cx + 8, 22, C("darkwood", 0))
        cv.set(cx - 8, 20, C("darkwood", 0))
        cv.set(cx + 8, 20, C("darkwood", 0))
        # Two wooden peg brackets holding the straw wheel + hemp lashing
        for px in (cx - 5, cx + 5):
            cv.set(px, 19, C("cedar", 6))
            cv.set(px, 20, C("straw", 5))
            cv.set(px, 21, C("straw", 3))

    # Build Left Target (cx=12, cy=12) and Right Target (cx=35, cy=12)
    draw_target_stand(12, 12)
    draw_target_stand(35, 12)

    # -----------------------------------------------------------------------
    # Left Target Projectiles: TWO feathered arrows stuck in the bullseye!
    # -----------------------------------------------------------------------
    # Drop shadows cast by arrow shafts across target face
    cv.line(12, 12, 5, 11, C("red", 1))
    cv.line(13, 14, 7, 15, C("blue", 1))

    # Arrow 1 (dead-center bullseye at (12, 12), shaft slanting forward-left to (4, 8))
    cv.set(12, 12, C("kuro", 0))  # buried steel arrowhead entry hole
    cv.line(11, 11, 4, 8, C("cedar", 6))
    cv.line(11, 12, 5, 9, C("wood", 3))
    # Crisp white & crimson split feather fletching at tail (x=3..6, y=7..9)
    cv.set(4, 7, C("white", 6))
    cv.set(5, 7, C("white", 5))
    cv.set(3, 8, C("red", 4))
    cv.set(4, 9, C("white", 5))
    cv.set(5, 9, C("red", 3))

    # Arrow 2 (tightly grouped in bullseye at (13, 13), shaft slanting to (6, 12))
    cv.set(13, 13, C("kuro", 0))
    cv.line(12, 13, 6, 12, C("cedar", 5))
    cv.set(6, 11, C("white", 6))
    cv.set(7, 11, C("white", 5))
    cv.set(5, 12, C("red", 4))
    cv.set(6, 13, C("white", 4))

    # -----------------------------------------------------------------------
    # Right Target Projectiles: TWO Jianghu throwing daggers (암기 비도) in bullseye!
    # -----------------------------------------------------------------------
    # Dagger 1: buried right in center bullseye (35, 12), angled up-left with crimson silk tassel
    cv.set(35, 12, C("kuro", 0))       # impact slit
    cv.set(34, 11, C("steel", 6))      # gleaming steel blade neck
    cv.set(34, 12, C("steel", 4))
    cv.set(33, 10, C("yellow", 5))     # brass crossguard
    cv.set(32, 11, C("yellow", 3))
    cv.set(32, 9, C("darkwood", 3))    # cord-wrapped hilt
    cv.set(31, 8, C("yellow", 4))      # ring pommel
    # Fluttering crimson tassel (홍수)
    cv.set(30, 9, C("red", 4))
    cv.set(29, 10, C("red", 5))
    cv.set(30, 10, C("red", 3))
    cv.set(29, 11, C("maple", 2))

    # Dagger 2: buried in lower-right edge of bullseye (36, 13), angled down-left with tassel
    cv.set(36, 13, C("kuro", 0))
    cv.set(35, 14, C("steel", 6))
    cv.set(34, 14, C("steel", 4))
    cv.set(33, 15, C("yellow", 5))     # brass guard
    cv.set(32, 15, C("darkwood", 2))   # hilt
    cv.set(31, 16, C("red", 4))        # crimson tassel
    cv.set(30, 17, C("red", 3))
    cv.set(31, 17, C("maple", 2))

    return cv.im


# ---------------------------------------------------------------------------
# 4. mu-dojo-stone-lions.png (48x32, 3x2)
# Pair of Guardian Stone Lions (문파 수호 석사자 한쌍) — transparent middle gap!
# ---------------------------------------------------------------------------
def build_stone_lions() -> Image.Image:
    cv = Canvas(48, 32)
    sh0 = C("kuro", 0)
    sh1 = C("stone", 0)

    def draw_guardian_lion(x_plinth: int, facing_right: bool) -> None:
        # Plinth spans x_plinth .. x_plinth + 16 (17px wide):
        # Left lion: x_plinth = 3 (x=3..19). Right lion: x_plinth = 28 (x=28..44).
        # Transparent gap in middle: x=21..26 stays 100% alpha=0!
        x0 = x_plinth
        x1 = x_plinth + 16

        # 1. Ground contact shadow under plinth (y=29..30)
        cv.rect(x0 - 1, 29, x1 + 1, 30, sh0)
        cv.clear_px(x0 - 1, 30)
        cv.clear_px(x1 + 1, 30)

        # 2. Sculpted rectangular Sumi-style stone plinth (y=20..28)
        cv.rect(x0, 20, x1, 28, sh0)
        # 3/4 Flat top platform surface of plinth (y=21..22)
        cv.hline(x0 + 1, x1 - 1, 21, C("white", 5))
        cv.hline(x0 + 1, x1 - 1, 22, C("stone", 6))
        cv.set(x1 - 1, 21, C("stone", 5))
        cv.set(x1 - 1, 22, C("stone", 4))
        # Upper cornice lip (y=23)
        cv.hline(x0 + 1, x1 - 1, 23, C("stone", 4))
        cv.hline(x0 + 10, x1 - 1, 23, C("stone", 3))
        # Recessed carved lotus waist (y=24..25)
        cv.hline(x0 + 2, x1 - 2, 24, C("stone", 1))
        cv.hline(x0 + 2, x1 - 2, 25, C("stone", 2))
        for lx in range(x0 + 3, x1 - 2, 3):
            cv.set(lx, 24, C("stone", 4))
            cv.set(lx, 25, C("stone", 5))
        # Flared stone base molding (y=26..27)
        for x in range(x0 + 1, x1):
            col = C("stone", 5) if x < x0 + 7 else (C("stone", 4) if x < x0 + 12 else C("stone", 2))
            cv.set(x, 26, col)
            cv.set(x, 27, C("stone", 3) if x < x0 + 10 else C("stone", 1))

        # Helper to mirror local lion x-coordinate dx in [0..16] when right lion faces left
        def lx(dx: int) -> int:
            return (x0 + dx) if facing_right else (x1 - dx)

        # Light direction is ALWAYS global top-left (smaller screen x = brighter!)
        def stone_shade(screen_x: int, center_x: float, tier: int = 0) -> tuple[int, int, int, int]:
            # tier: +1 bright highlight, 0 midbody, -1 recessed
            delta = screen_x - center_x
            if tier >= 1:
                return C("white", 6) if delta < -2.5 else (C("white", 5) if delta <= 0.5 else (C("stone", 6) if delta <= 2.5 else C("stone", 4)))
            if tier == 0:
                return C("white", 5) if delta < -3.0 else (C("stone", 6) if delta <= -0.5 else (C("stone", 4) if delta <= 2.5 else C("stone", 2)))
            return C("stone", 3) if delta <= 0 else C("stone", 1)

        cx_body = (x0 + x1) / 2.0

        # 3. Muscular seated torso, haunches & outer planted foreleg (dx=3..12, y=12..21)
        for y in range(12, 22):
            for dx in range(3, 13):
                sx = lx(dx)
                if dx in (3, 12):
                    cv.set(sx, y, sh0)
                else:
                    cv.set(sx, y, stone_shade(sx, cx_body, 0))
        # Sculpted curly stone tail hugging the outer haunch (dx=1..3, y=14..20)
        for ty in range(15, 21):
            cv.set(lx(1), ty, sh0)
            cv.set(lx(2), ty, stone_shade(lx(2), cx_body, 1 if ty <= 17 else 0))
        # Curly tail plume curling onto back shoulder (dx=2..3, y=13..15)
        cv.set(lx(2), 14, sh0)
        cv.set(lx(3), 14, C("white", 5) if facing_right else C("stone", 4))
        cv.set(lx(4), 15, C("stone", 2))

        # Chest sternum highlight (dx=7..10, y=14..17)
        for y in range(14, 18):
            for dx in range(7, 11):
                sx = lx(dx)
                cv.set(sx, y, stone_shade(sx, cx_body, 1))
        # Outer planted paw claws on plinth top (dx=4..7, y=20..21)
        for dx in (4, 6, 7):
            cv.set(lx(dx), 21, C("white", 6) if dx < 6 else C("stone", 4))
        cv.set(lx(5), 21, C("stone", 2))
        # Dark crease separating haunch and front leg
        cv.vline(lx(7), 16, 20, C("stone", 2))

        # 4. Carved Stone Sphere (수구/여의주) under inner raised paw (dx=11..15, y=16..21)
        sp_cx = (lx(11) + lx(15)) / 2.0
        for y in range(16, 22):
            for dx in range(11, 16):
                sx = lx(dx)
                d = ((sx - sp_cx) / 2.5) ** 2 + ((y - 18.8) / 2.4) ** 2
                if d <= 1.05:
                    if d > 0.72:
                        cv.set(sx, y, sh0)
                    else:
                        cv.set(sx, y, stone_shade(sx, sp_cx, 1 if y <= 18 else 0))
        # Carved brocade band across sphere
        cv.set(int(round(sp_cx)), 19, C("stone", 3))
        # Lion's inner raised foreleg & paw resting squarely atop the stone sphere!
        for dx in range(10, 15):
            sx = lx(dx)
            cv.set(sx, 15, sh0 if dx in (10, 14) else stone_shade(sx, sp_cx, 1))
            cv.set(sx, 16, sh0 if dx == 14 else C("white", 6 if sx <= sp_cx else 4))
        cv.set(lx(12), 17, C("white", 6))
        cv.set(lx(13), 17, C("stone", 5))

        # 5. Festive Crimson Red Ribbon Collar & Golden Bell (dx=4..12, y=12..14)
        for dx in range(4, 13):
            sx = lx(dx)
            if dx in (4, 12):
                cv.set(sx, 12, C("maple", 1))
            else:
                cv.set(sx, 12, C("red", 4) if sx <= cx_body else C("red", 3))
                cv.set(sx, 13, C("red", 3) if sx <= cx_body else C("maple", 2))
        # Gleaming bronze bell at throat (dx=9..10, y=13..14) + ribbon tail (dx=5, y=14)
        cv.set(lx(9), 13, C("yellow", 5))
        cv.set(lx(10), 13, C("yellow", 4))
        cv.set(lx(9), 14, C("orange", 3))
        cv.set(lx(5), 14, C("red", 4))

        # 6. Broad 3/4 Lion Head with Sculpted Curly Mane Bumps, Snout & Roaring Fangs (dx=3..14, y=2..12)
        cx_head = (lx(3) + lx(14)) / 2.0
        # Dark head silhouette
        for y in range(2, 13):
            for dx in range(3, 15):
                sx = lx(dx)
                d = ((dx - 8.5) / 5.8) ** 2 + ((y - 7.2) / 5.3) ** 2
                if d <= 1.0:
                    cv.set(sx, y, sh0)

        # Fill sculpted stone head & crisp snail-curl mane bumps (y=3..11)
        for y in range(3, 12):
            for dx in range(4, 14):
                sx = lx(dx)
                d = ((dx - 8.5) / 4.9) ** 2 + ((y - 7.2) / 4.4) ** 2
                if d <= 1.0:
                    # Distinct alternating snail-curl relief on top crown (y<=5) and outer mane (dx<=6)
                    if y <= 5 or dx <= 6:
                        curl = (dx + y) % 2 == 0
                        cv.set(sx, y, stone_shade(sx, cx_head, 1 if curl else -1))
                    else:
                        cv.set(sx, y, stone_shade(sx, cx_head, 0))

        # Upturned stone ear tips (dx=5 and dx=12, y=3..4)
        cv.set(lx(5), 3, C("white", 6))
        cv.set(lx(12), 4, C("stone", 5))

        # Heavy fierce brow ridge (dx=7..13, y=6)
        for dx in range(7, 14):
            cv.set(lx(dx), 6, C("white", 6) if lx(dx) <= cx_head else C("stone", 5))

        # Deep-set fierce eyes looking toward the entrance path (dx=8 and dx=12, y=7)
        cv.set(lx(8), 7, sh0)
        cv.set(lx(7), 7, C("stone", 4))
        cv.set(lx(12), 7, sh0)
        cv.set(lx(11), 7, C("white", 5))

        # Broad square lion nose & whisker pads (dx=8..13, y=8..9)
        for dx in range(8, 14):
            sx = lx(dx)
            cv.set(sx, 8, C("white", 6) if sx <= cx_head else C("stone", 5))
            cv.set(sx, 9, C("stone", 6) if sx <= cx_head else C("stone", 4))
        cv.set(lx(10), 8, C("white", 6))
        cv.set(lx(7), 9, C("stone", 3))  # cheek groove separating mane from snout

        # Open roaring mouth with white stone fangs (dx=8..13, y=10..11)
        for dx in range(8, 13):
            cv.set(lx(dx), 10, sh1)
        cv.set(lx(8), 10, C("white", 6))   # left fang
        cv.set(lx(12), 10, C("white", 5))  # right fang
        for dx in range(8, 13):
            cv.set(lx(dx), 11, C("stone", 5) if lx(dx) <= cx_head else C("stone", 4))

    # Left Lion (x=3..19, facing inward-right) & Right Lion (x=28..44, facing inward-left)
    draw_guardian_lion(3, facing_right=True)
    draw_guardian_lion(28, facing_right=False)

    # Guarantee 100% transparent gap in center corridor (x=21..26)
    for y in range(32):
        for x in range(21, 27):
            cv.clear_px(x, y)

    return cv.im


# ---------------------------------------------------------------------------
# 5. mu-dojo-meditation-dais.png (32x32, 2x2)
# Qi-Cultivation Cushions & Incense Brazier (단전호흡 좌선 포단)
# ---------------------------------------------------------------------------
def build_meditation_dais() -> Image.Image:
    cv = Canvas(32, 32)
    sh0 = C("kuro", 0)
    sh1 = C("stone", 0)

    # 1. Ground contact shadow under low cedar platform
    cv.rect(2, 28, 30, 29, sh0)
    cv.hline(3, 29, 30, sh1)

    # 2. Low cedar wood meditation dais (x=1..30, y=7..28) in 3/4 view
    cv.rect(1, 7, 30, 27, C("darkwood", 0))
    # Outer mitred cedar frame top (x=2..29, y=8..24)
    cv.rect(2, 8, 29, 24, C("cedar", 5))
    cv.hline(2, 29, 8, C("cedar", 6))
    cv.vline(2, 8, 24, C("cedar", 6))
    cv.vline(29, 8, 24, C("cedar", 3))
    cv.hline(2, 29, 24, C("cedar", 3))

    # Interior warm cedar planked deck (x=3..28, y=9..23)
    cv.rect(3, 9, 28, 23, C("darkwood", 2))
    for y in range(9, 24):
        for x in range(4, 28):
            if y in (12, 16, 20):
                col = C("cedar", 3)
            elif (x + y * 3) % 11 == 0:
                col = C("cedar", 5)
            else:
                col = C("cedar", 4)
            cv.set(x, y, col)

    # Front sculpted cedar apron & stubby corner feet (y=25..28)
    cv.hline(2, 29, 25, C("cedar", 3))
    cv.hline(2, 29, 26, C("wood", 3))
    # Clear decorative arch under-apron cutouts so legs stand out cleanly
    for x in (7, 8, 9, 10, 11, 12, 19, 20, 21, 22, 23, 24):
        cv.set(x, 27, sh0)
    # Carved cedar feet (left x=2..5, center x=14..17, right x=26..29)
    for fx in (2, 14, 26):
        cv.rect(fx, 26, fx + 3, 28, C("darkwood", 0))
        cv.hline(fx + 1, fx + 2, 26, C("cedar", 4))
        cv.hline(fx + 1, fx + 2, 27, C("wood", 3))

    # 3. Helper to draw crisp pixel-sculpted woven straw + rooftile round meditation mat (포단)
    def draw_podan(x0: int, y0: int) -> None:
        # 9px wide (x0..x0+8) x 7px tall (y0..y0+6) crisp round cushion in 3/4 view!
        # Contact shadow under front curve (y0+6)
        cv.hline(x0 + 2, x0 + 6, y0 + 6, C("darkwood", 0))
        cv.hline(x0 + 1, x0 + 7, y0 + 5, C("darkwood", 0))
        # Plump side bolster in rooftile brocade (y0+4..y0+5)
        for dx in range(2, 7):
            cv.set(x0 + dx, y0 + 5, C("rooftile", 3) if dx <= 4 else C("rooftile", 1))
        # Clean rounded cushion outline & woven straw + rooftile top face (y0..y0+4)
        rows = [
            (0, 2, 6),
            (1, 1, 7),
            (2, 0, 8),
            (3, 0, 8),
            (4, 1, 7),
        ]
        for dy, rx0, rx1 in rows:
            cv.set(x0 + rx0, y0 + dy, C("darkwood", 0))
            cv.set(x0 + rx1, y0 + dy, C("darkwood", 0))
            for dx in range(rx0 + 1, rx1):
                ul = (dx + dy) <= 5
                if dy == 0:
                    cv.set(x0 + dx, y0 + dy, C("darkwood", 0))
                elif dy in (1, 4) or dx in (rx0 + 1, rx1 - 1):
                    # Rooftile crimson-terracotta woven border band
                    cv.set(x0 + dx, y0 + dy, C("rooftile", 4) if ul else C("rooftile", 2))
                else:
                    # Inner braided straw weave
                    cv.set(x0 + dx, y0 + dy, C("straw", 5) if ul else C("straw", 3))
        # Inner straw core (3x2) + central tuft knot
        cv.hline(x0 + 2, x0 + 6, y0 + 2, C("straw", 5))
        cv.set(x0 + 6, y0 + 2, C("straw", 4))
        cv.hline(x0 + 2, x0 + 6, y0 + 3, C("straw", 4))
        cv.set(x0 + 6, y0 + 3, C("straw", 3))
        cv.set(x0 + 4, y0 + 2, C("rooftile", 2))  # center stitched tuft

    # Arrange 3 meditation cushions harmoniously around the north-center brazier
    draw_podan(4, 12)   # Left-north cushion (x=4..12, y=12..18)
    draw_podan(19, 12)  # Right-north cushion (x=19..27, y=12..18)
    draw_podan(11, 17)  # South-center master cushion (x=11..19, y=17..23)

    # 4. Small Smoking Yellow/Cha Bronze Incense Burner at North Center (x=11..20, y=1..12)
    # Dark stone heat coaster on the cedar deck (x=12..19, y=10..11)
    cv.hline(13, 18, 11, C("darkwood", 0))
    cv.hline(12, 19, 10, C("stone", 2))
    cv.hline(13, 18, 10, C("stone", 4))

    # Three tiny bronze tripod feet touching coaster (y=9..10)
    cv.set(13, 10, C("yellow", 4))
    cv.set(15, 10, C("yellow", 5))
    cv.set(18, 10, C("cha", 3))

    # Rounded bulbous yellow/cha bronze censer cauldron (x=12..19, y=5..9)
    cv.hline(13, 18, 5, C("darkwood", 0))
    cv.hline(13, 18, 9, C("darkwood", 0))
    for y in (6, 7, 8):
        cv.set(12, y, C("darkwood", 0))
        cv.set(19, y, C("darkwood", 0))
    # Twin upturned bronze loop ears at x=11 and x=20 (y=6..7)
    cv.set(11, 6, C("yellow", 5))
    cv.set(11, 7, C("cha", 4))
    cv.set(20, 6, C("yellow", 4))
    cv.set(20, 7, C("cha", 2))
    # Rounded metallic bronze belly shading (y=7..8)
    belly_cols_7 = [C("yellow", 5), C("yellow", 4), C("cha", 6), C("cha", 5), C("cha", 4), C("cha", 2)]
    belly_cols_8 = [C("cha", 6), C("yellow", 4), C("cha", 5), C("cha", 4), C("cha", 3), C("cha", 2)]
    for dx in range(6):
        cv.set(13 + dx, 7, belly_cols_7[dx])
        cv.set(13 + dx, 8, belly_cols_8[dx])

    # 3/4 Open circular mouth with pale incense ash & glowing ember stick (y=5..6)
    cv.set(13, 6, C("yellow", 5))
    cv.hline(14, 17, 6, C("stone", 6))  # pale incense ash inside mouth
    cv.set(18, 6, C("yellow", 4))
    cv.set(15, 6, C("cha", 3))          # planted incense stick
    cv.set(15, 5, C("red", 4))          # glowing vermilion incense ember tip!

    # Crisp 100% opaque curling smoke wisp rising at north center (y=1..4)
    cv.set(15, 4, C("coolwhite", 4))
    cv.set(16, 4, C("white", 6))
    cv.set(16, 3, C("coolwhite", 3))
    cv.set(15, 2, C("coolwhite", 4))
    cv.set(16, 1, C("coolwhite", 3))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mu-dojo-drum-rack.png (32x48, 2x3)
# Ceremonial Martial War Drum (연무장 대고 북틀)
# ---------------------------------------------------------------------------
def build_drum_rack() -> Image.Image:
    cv = Canvas(32, 48)
    sh0 = C("kuro", 0)
    sh1 = C("stone", 0)

    # 1. Ground contact shadows under twin sled feet & crossbar (y=43..46)
    cv.rect(2, 43, 10, 45, sh0)
    cv.rect(21, 43, 29, 45, sh0)
    cv.hline(9, 22, 44, sh0)
    cv.hline(10, 21, 45, sh1)
    cv.hline(4, 9, 46, sh0)
    cv.hline(22, 27, 46, sh0)

    # 2. Carved darkwood 3/4 sled feet (left x=3..9, right x=22..28, y=36..44)
    for sx in (3, 22):
        # Rear foot heel extending north (y=36..39)
        cv.rect(sx + 1, 36, sx + 5, 39, C("darkwood", 0))
        cv.hline(sx + 2, sx + 4, 36, C("wood", 5))
        cv.hline(sx + 2, sx + 4, 37, C("darkwood", 4))
        # Front shoe extending south (y=40..44)
        cv.rect(sx, 40, sx + 6, 44, C("darkwood", 0))
        # 3/4 Top bevel of front foot
        cv.hline(sx + 1, sx + 5, 40, C("cedar", 4))
        cv.hline(sx + 1, sx + 5, 41, C("darkwood", 4))
        cv.hline(sx + 1, sx + 5, 42, C("darkwood", 2))
        cv.hline(sx + 1, sx + 5, 43, C("darkwood", 1))
        # Gilded brass toe cap at front of shoe
        cv.hline(sx + 2, sx + 4, 42, C("yellow", 4))
        cv.set(sx + 2, 41, C("yellow", 5))

    # 3. Lower horizontal carved crossbar (x=7..24, y=36..40)
    cv.rect(7, 36, 24, 40, C("darkwood", 0))
    cv.hline(8, 23, 37, C("wood", 5))      # 3/4 top face
    cv.hline(8, 23, 38, C("darkwood", 4))  # front rail
    cv.hline(8, 23, 39, C("darkwood", 2))
    # Central golden medallion on lower crossbar
    cv.rect(15, 37, 16, 38, C("yellow", 4))
    cv.set(15, 37, C("yellow", 5))

    # 4. Twin vertical side pillars (left x=5..8, right x=23..26, y=8..41)
    for px in (5, 23):
        for y in range(8, 42):
            cv.set(px, y, C("darkwood", 0))
            cv.set(px + 1, y, C("wood", 4) if y % 6 != 0 else C("cedar", 4))
            cv.set(px + 2, y, C("darkwood", 4))
            cv.set(px + 3, y, C("darkwood", 1))
        # Ornate gilded brass collars along pillars
        for by in (13, 24, 34):
            cv.hline(px, px + 3, by, C("yellow", 3))
            cv.set(px + 1, by, C("yellow", 5))
            cv.set(px + 3, by, C("darkwood", 0))

    # 5. Upper ornate crossbeam & carved darkwood/yellow Dragon-Head Stand Crown (y=2..10)
    # Crossbeam (x=4..27, y=6..9)
    cv.rect(4, 6, 27, 9, C("darkwood", 0))
    cv.hline(5, 26, 6, C("cedar", 5))     # 3/4 top edge
    cv.hline(5, 26, 7, C("darkwood", 4))
    cv.hline(7, 24, 7, C("yellow", 4))    # gilded frieze line
    cv.hline(5, 26, 8, C("darkwood", 2))

    # Central golden flame/cloud finial atop crossbeam (x=13..18, y=2..6)
    cv.hline(14, 17, 2, C("darkwood", 0))
    cv.set(15, 1, C("yellow", 5))
    cv.set(16, 1, C("orange", 4))
    cv.hline(14, 17, 3, C("yellow", 5))
    cv.hline(13, 18, 4, C("yellow", 4))
    cv.set(15, 4, C("red", 4))            # crimson jewel core
    cv.set(16, 4, C("red", 3))
    cv.hline(13, 18, 5, C("orange", 3))
    cv.set(12, 5, C("darkwood", 0))
    cv.set(19, 5, C("darkwood", 0))

    # Left Carved Dragon Head facing left-outward (x=1..6, y=3..10)
    cv.rect(1, 5, 5, 9, C("darkwood", 0))
    cv.set(4, 3, C("yellow", 5))          # swept-back golden horn
    cv.set(5, 4, C("yellow", 4))
    cv.set(6, 4, C("orange", 3))
    cv.hline(2, 5, 5, C("yellow", 5))     # gilded snout bridge
    cv.set(1, 6, C("yellow", 4))          # upturned dragon nose
    cv.set(2, 6, C("yellow", 5))
    cv.set(3, 6, C("red", 4))             # fierce red dragon eye
    cv.set(4, 6, C("darkwood", 4))
    cv.hline(1, 4, 7, C("darkwood", 2))   # open mouth
    cv.set(2, 8, C("yellow", 4))          # lower jaw
    cv.set(3, 8, C("orange", 3))
    # Hanging crimson silk tassel from left dragon jaw (x=3, y=9..15)
    cv.set(3, 9, C("yellow", 5))
    for ty in range(10, 15):
        cv.set(3, ty, C("red", 4) if ty < 13 else C("red", 2))

    # Right Carved Dragon Head facing right-outward (x=25..30, y=3..10)
    cv.rect(26, 5, 30, 9, C("darkwood", 0))
    cv.set(27, 3, C("yellow", 5))         # swept-back golden horn
    cv.set(26, 4, C("yellow", 4))
    cv.set(25, 4, C("orange", 3))
    cv.hline(26, 29, 5, C("yellow", 4))   # gilded snout bridge
    cv.set(30, 6, C("yellow", 3))
    cv.set(29, 6, C("yellow", 4))
    cv.set(28, 6, C("red", 4))            # fierce red dragon eye
    cv.set(27, 6, C("darkwood", 3))
    cv.hline(27, 30, 7, C("darkwood", 1))
    cv.set(29, 8, C("yellow", 3))
    cv.set(28, 8, C("orange", 2))
    # Hanging crimson silk tassel from right dragon jaw (x=28, y=9..15)
    cv.set(28, 9, C("yellow", 4))
    for ty in range(10, 15):
        cv.set(28, ty, C("red", 3) if ty < 13 else C("maple", 1))

    # 6. Brass suspension chains linking crossbeam & pillars to the barrel drum
    cv.vline(15, 9, 12, C("yellow", 5))
    cv.vline(16, 9, 12, C("orange", 3))
    cv.line(9, 13, 11, 15, C("yellow", 4))
    cv.line(22, 13, 20, 15, C("yellow", 3))

    # 7. Crimson Red Lacquered Barrel War Drum (주칠 대고, x=7..24, y=11..33)
    # 7a) Visible 3/4 curved crimson wooden stave barrel top (cx=15.5, cy=18.5)
    for y in range(11, 23):
        for x in range(7, 25):
            d_top = ((x - 15.5) / 8.5) ** 2 + ((y - 18.5) / 7.5) ** 2
            if d_top <= 1.02:
                if d_top > 0.82:
                    cv.set(x, y, C("darkwood", 0))
                else:
                    # Curved wooden staves receding north in rich crimson lacquer
                    if x < 11:
                        col = C("red", 3)
                    elif x < 16:
                        col = C("red", 5) if y <= 15 else C("red", 4)
                    elif x < 20:
                        col = C("red", 3)
                    else:
                        col = C("maple", 2)
                    # Stave seam lines
                    if x in (11, 15, 19) and y < 17:
                        col = C("red", 2)
                    cv.set(x, y, col)
    # Rear brass tack row along upper barrel curve & central brass suspension ring
    for tx in (10, 13, 18, 21):
        cv.set(tx, 13, C("yellow", 4))
    cv.rect(15, 11, 16, 13, C("yellow", 5))
    cv.set(16, 12, C("orange", 3))

    # 7b) Stretched Cream Hide Front Drumhead (cx=15.5, cy=24.5, rx=8.2, ry=7.8)
    cx_d = 15.5
    cy_d = 24.5
    rx_d = 8.2
    ry_d = 7.8
    for y in range(16, 34):
        for x in range(7, 25):
            dist = math.sqrt(((x - cx_d) / rx_d) ** 2 + ((y - cy_d) / ry_d) ** 2)
            if dist <= 1.02:
                ul = (x - cx_d) + (y - cy_d) < 0.5
                if dist > 0.88:
                    col = C("darkwood", 0)
                elif dist > 0.73:
                    # Crimson lacquer front rim with brass tack rivets
                    if (x + y) % 3 == 0:
                        col = C("yellow", 5) if ul else C("yellow", 4)
                    else:
                        col = C("red", 4) if ul else C("maple", 2)
                else:
                    # Stretched cream rawhide drumhead
                    if (x - cx_d) + (y - cy_d) < -3.0:
                        col = C("cream", 6)
                    elif (x - cx_d) + (y - cy_d) < 2.5:
                        col = C("cream", 5)
                    else:
                        col = C("cream", 4)
                cv.set(x, y, col)

    # 7c) Circular Coiled Tomoe / Taiji-like Swirl Emblem in center of cream drumhead!
    for y in range(20, 30):
        for x in range(11, 21):
            dx = x - cx_d
            dy = y - cy_d
            r = math.sqrt(dx * dx + dy * dy)
            if r <= 4.3:
                if r > 3.5:
                    # Crisp circular outer ring around swirl
                    cv.set(x, y, C("cream", 2))
                else:
                    # S-curve boundary for coiled taiji/tomoe swirl
                    s_val = dy + 1.4 * math.sin(dx * 0.85)
                    # Upper-left crimson lobe, lower-right deep blue lobe, golden comma accents
                    if abs(dx + 1.2) <= 0.7 and abs(dy + 1.0) <= 0.7:
                        cv.set(x, y, C("yellow", 5))  # bright gold swirl eye
                    elif abs(dx - 1.2) <= 0.7 and abs(dy - 1.0) <= 0.7:
                        cv.set(x, y, C("yellow", 4))  # second gold swirl eye
                    elif s_val < 0:
                        cv.set(x, y, C("red", 4) if dx < 0 else C("red", 3))
                    else:
                        cv.set(x, y, C("blue", 3) if dx < 0 else C("blue", 2))

    # 8. Pair of Wooden Drumsticks (북채) resting on pegs along the lower crossbar (y=35..38)
    # Stick 1 (upper, mallet head on left x=9..10, shaft x=11..20, red grip wrap x=19..20)
    cv.rect(9, 35, 10, 36, C("cream", 6))
    cv.set(9, 36, C("cream", 4))
    cv.hline(11, 18, 35, C("cedar", 6))
    cv.hline(11, 18, 36, C("wood", 3))
    cv.hline(19, 20, 35, C("red", 4))
    cv.hline(19, 20, 36, C("maple", 1))

    # Stick 2 (slightly angled/offset on lower rest, mallet head on right x=21..22, shaft x=11..20)
    cv.hline(11, 12, 37, C("red", 3))
    cv.hline(13, 20, 37, C("cedar", 5))
    cv.rect(21, 36, 22, 37, C("cream", 6))
    cv.set(22, 37, C("cream", 4))

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)
    pal = load_palette(PALETTE_PATH)

    specs = [
        ("mu-dojo-sandbag-frame.png", (48, 48), build_sandbag_frame),
        ("mu-dojo-stone-locks.png", (32, 32), build_stone_locks),
        ("mu-dojo-archery-targets.png", (48, 32), build_archery_targets),
        ("mu-dojo-stone-lions.png", (48, 32), build_stone_lions),
        ("mu-dojo-meditation-dais.png", (32, 32), build_meditation_dais),
        ("mu-dojo-drum-rack.png", (32, 48), build_drum_rack),
    ]

    all_ok = True
    for filename, expected_size, builder in specs:
        im = builder()
        assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
        out_path = _stage_dir / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, pal, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:30s} | {rep.width}x{rep.height} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"| ok={rep.ok} | sha256={rep.pixel_sha256[:16]} | {status}"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        _stage_tmp.cleanup()
        sys.exit(1)
    for _f in _stage_dir.glob('*.png'):
        shutil.copy2(_f, OUT_DIR / _f.name)
    _stage_tmp.cleanup()


if __name__ == "__main__":
    main()
