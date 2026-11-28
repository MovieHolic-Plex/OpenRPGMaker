#!/usr/bin/env python3
"""Worker OGv2 P5-04: Sengoku/Edo Teahouse, Sake Brewery, Apothecary, Sobaya & Onsen Objects (6 sprites, 1-pass).

Generates 6 authentic 3/4 top-down Edo objects in `tiledata/historical-ogv2-phase5/pieces/`,
strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, pure_black=0, zero English letters):
  1. se-ogv2-chaya-red-bench.png      (48x48) - 野点傘と緋毛氈の床几 (crimson parasol + scarlet bench + dango & tea set)
  2. se-ogv2-komodaru-stack.png       (48x48) - 菰樽積み (3+2 straw sake casks with wave/crest/Fuji bands & masu cups)
  3. se-ogv2-apothecary-hyakumi.png   (48x48) - 百味箪笥と薬研 (36-drawer brass-ringed herb chest + bronze yagen counter)
  4. se-ogv2-sobaya-noodle-boiler.png (48x32) - 蕎麦釜とせいろ積み (plaster kamado cauldron, bamboo strainer & seiro stack)
  5. se-ogv2-rotenburo-rock-bath.png  (64x48) - 露天岩風呂 (mossy garden boulders, milky blue bath, bamboo spout & sake tray)
  6. se-ogv2-shamisen-koto-corner.png (48x32) - 琴と三味線 (6-foot paulownia koto with 13 bridges + upright shamisen & bachi)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/historical-ogv2-phase5/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Typed accessor for `fable-city.json` ramps (guarantees zero #000000 and pv=0)."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Integer-grid RGBA pixel canvas with strictly binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[y][x] = col

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [p for row in self.px for p in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. se-ogv2-chaya-red-bench.png (48x48)
# ---------------------------------------------------------------------------
def build_chaya_red_bench(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 48)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow (bottom-right offset from upper-left light)
    cv.rect(8, 42, 44, 44, shadow)
    cv.hline(9, 43, 45, shadow)
    cv.rect(18, 37, 25, 39, shadow)
    cv.rect(26, 44, 38, 46, shadow)

    # Stone parasol stand block (傘立て) behind bench center-left
    cv.rect(18, 32, 24, 38, pal.c("stone", 0))
    cv.rect(19, 33, 23, 35, pal.c("stone", 4))
    cv.hline(19, 22, 33, pal.c("stone", 5))
    cv.rect(19, 36, 23, 37, pal.c("stone", 2))

    # Tall bamboo/lacquered parasol pole (柄) rising from stone block
    for y in range(16, 35):
        cv.set(20, y, pal.c("wood", 4) if y % 4 != 0 else pal.c("yellow", 4))
        cv.set(21, y, pal.c("kuro", 2) if y % 4 != 0 else pal.c("yellow", 3))
        cv.set(22, y, pal.c("kuro", 0))

    # Wooden bench legs & stretchers peeking beneath the scarlet cloth (床几の脚)
    for lx in (8, 23, 38):
        # Back leg hint
        cv.rect(lx - 1, 39, lx, 42, pal.c("darkwood", 0))
        cv.set(lx, 40, pal.c("darkwood", 2))
        # Front leg
        cv.rect(lx + 1, 39, lx + 3, 44, pal.c("wood", 0))
        cv.vline(lx + 1, 39, 43, pal.c("wood", 4))
        cv.vline(lx + 2, 39, 43, pal.c("wood", 2))
    # Horizontal wooden stretcher rail under seat
    cv.hline(9, 40, 41, pal.c("darkwood", 1))
    cv.hline(9, 40, 40, pal.c("wood", 2))

    # Scarlet felt-draped Edo bench (緋毛氈の床几) — 3/4 top seat + front skirt
    # Outer material silhouette (maple[0]/red[0], rounded top corners)
    cv.rect(6, 27, 42, 39, pal.c("maple", 0))
    cv.hline(7, 41, 26, pal.c("maple", 0))
    cv.set(6, 39, TRANSPARENT)
    cv.set(42, 39, TRANSPARENT)

    # 3/4 Top seat surface (y=27..34, 8px deep = 42% of bench height)
    for y in range(27, 35):
        for x in range(7, 42):
            # Subtle wool weave & parasol cast shadow on upper-left-center
            in_canopy_shade = (11 <= x <= 29 and 27 <= y <= 29)
            if in_canopy_shade:
                col = pal.c("red", 2) if (x + y) % 3 != 0 else pal.c("maple", 3)
            elif x < 26 and y < 32:
                col = pal.c("red", 4) if (x * 3 + y) % 5 == 0 else pal.c("red", 3)
            else:
                col = pal.c("red", 3) if (x + y) % 4 != 0 else pal.c("red", 2)
            cv.set(x, y, col)

    # Crisp seat front fold edge (y=34)
    cv.hline(7, 36, 34, pal.c("red", 4))
    cv.hline(37, 41, 34, pal.c("red", 3))

    # Front vertical scarlet felt drape (垂れ, y=35..38) with vertical pleats & gold corner brocade
    for y in range(35, 39):
        for x in range(7, 42):
            col = pal.c("red", 1) if y >= 37 else pal.c("red", 2)
            if x in (12, 18, 25, 31, 37):
                col = pal.c("maple", 1)
            elif x in (13, 19, 26, 32, 38) and y < 38:
                col = pal.c("red", 3)
            cv.set(x, y, col)
    # Gold corner embroidery knots on felt skirt
    for gx in (8, 40):
        cv.set(gx, 37, pal.c("yellow", 4))
        cv.set(gx, 38, pal.c("yellow", 2))

    # Left prop on bench: Black-lacquer tray + white plate + 2 Sanshoku Dango skewers (三色団子)
    cv.rect(9, 27, 20, 33, pal.c("kuro", 0))
    cv.rect(10, 28, 19, 32, pal.c("kuro", 1))
    cv.frame(10, 28, 19, 32, pal.c("red", 2))
    # White ceramic dish
    cv.rect(11, 28, 18, 32, pal.c("white", 4))
    cv.rect(11, 28, 17, 31, pal.c("white", 5))
    # Two skewers of pink / white / green dango balls
    for sy in (29, 31):
        # Bamboo skewer stick protruding right
        cv.set(18, sy, pal.c("straw", 4))
        cv.set(19, sy, pal.c("straw", 5))
        # Pink sakura dango (left)
        cv.set(11, sy, pal.c("pink", 5))
        cv.set(12, sy, pal.c("pink", 3))
        # Snow white dango (middle)
        cv.set(13, sy, pal.c("white", 6))
        cv.set(14, sy, pal.c("white", 4))
        # Uji matcha green dango (right)
        cv.set(15, sy, pal.c("green", 4))
        cv.set(16, sy, pal.c("moss", 3))

    # Right prop on bench: Cedar tea tray + celadon teapot (急須) + 2 ceramic teacups (湯呑)
    cv.rect(27, 28, 39, 33, pal.c("wood", 0))
    cv.rect(28, 29, 38, 32, pal.c("cedar", 3))
    cv.hline(28, 37, 29, pal.c("cedar", 4))
    # Kyusu teapot (x=28..33, y=25..31)
    cv.rect(29, 26, 32, 30, pal.c("teal", 1))
    cv.rect(29, 26, 31, 29, pal.c("teal", 3))
    cv.set(30, 27, pal.c("teal", 5))
    cv.set(28, 27, pal.c("teal", 3))  # spout
    cv.set(27, 26, pal.c("teal", 4))
    cv.set(33, 27, pal.c("cedar", 5))  # side wooden handle
    cv.set(34, 27, pal.c("cedar", 3))
    cv.set(30, 25, pal.c("yellow", 4))  # lid finial
    # Two ceramic Yunomi teacups with green matcha visible inside 3/4 rim
    for cx, cy in ((35, 27), (36, 30)):
        cv.rect(cx, cy, cx + 2, cy + 2, pal.c("cream", 2))
        cv.set(cx, cy, pal.c("cream", 5))
        cv.set(cx + 2, cy, pal.c("cream", 4))
        cv.set(cx + 1, cy, pal.c("green", 3))  # green tea inside cup
        cv.set(cx, cy + 1, pal.c("cream", 4))

    # Garden stepping stone (沓脱石) in front-right
    cv.rect(26, 42, 37, 45, pal.c("stone", 0))
    cv.rect(27, 42, 36, 44, pal.c("stone", 3))
    cv.hline(27, 35, 42, pal.c("stone", 5))
    cv.hline(28, 34, 43, pal.c("stone", 4))
    cv.set(27, 44, pal.c("moss", 3))
    cv.set(28, 44, pal.c("moss", 2))

    # Wide crimson Japanese oiled-paper parasol (野点傘, cx=21, cy=11.5, rx=18, ry=9.2)
    pcx, pcy = 21.0, 11.5
    prx, pry = 18.2, 9.2
    crown_x, crown_y = 21.0, 5.5

    # Underside dark bamboo hub shadow just beneath back/front rim
    cv.rect(18, 19, 24, 21, pal.c("kuro", 1))

    for y in range(2, 22):
        for x in range(2, 41):
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            r2 = dx * dx + dy * dy
            # Subtle scalloped edge along lower rim
            ang = math.atan2(y - crown_y, (x - crown_x) * 0.65)
            scallop = 0.035 * abs(math.cos(ang * 8.0)) if y > 11 else 0.0
            limit = 1.0 - scallop
            if r2 <= limit:
                dist_crown = math.hypot((x - crown_x) / 16.5, (y - crown_y) / 9.5)
                lit = -(dx * 0.65 + dy * 0.55)  # positive on upper-left
                # Outer 1px rim border
                if r2 >= limit - 0.13:
                    col = pal.c("maple", 0) if y >= 13 else pal.c("red", 0)
                # Inner dark lacquer crown cap
                elif dist_crown < 0.16:
                    col = pal.c("kuro", 2) if lit > 0 else pal.c("kuro", 0)
                # Classic Edo Janome white bullseye ring (蛇の目輪)
                elif 0.24 <= dist_crown <= 0.38:
                    if lit > 0.18:
                        col = pal.c("white", 6)
                    elif lit > -0.12:
                        col = pal.c("white", 5)
                    else:
                        col = pal.c("cream", 3)
                else:
                    if lit > 0.32:
                        col = pal.c("red", 5) if dist_crown < 0.6 else pal.c("red", 4)
                    elif lit > 0.06:
                        col = pal.c("red", 3)
                    elif lit > -0.22:
                        col = pal.c("red", 2)
                    else:
                        col = pal.c("red", 1) if y < 18 else pal.c("maple", 1)
                cv.set(x, y, col)

    # Radial bamboo ribs (竹骨) across parasol canopy
    for k in range(16):
        theta = (2.0 * math.pi * k) / 16.0
        tx = int(round(pcx + (prx - 1.5) * math.cos(theta)))
        ty = int(round(pcy + (pry - 1.2) * math.sin(theta)))
        steps = max(abs(tx - int(crown_x)), abs(ty - int(crown_y)))
        for s in range(2, steps):
            rx_p = int(round(crown_x + (tx - crown_x) * s / steps))
            ry_p = int(round(crown_y + (ty - crown_y) * s / steps))
            cur = cv.get(rx_p, ry_p)
            if cur == TRANSPARENT or cur in (pal.c("maple", 0), pal.c("red", 0)):
                continue
            if cur in (pal.c("white", 6), pal.c("white", 5), pal.c("cream", 3)):
                cv.set(rx_p, ry_p, pal.c("cream", 2))
            elif rx_p < 21 and ry_p < 12:
                cv.set(rx_p, ry_p, pal.c("red", 4))
            else:
                cv.set(rx_p, ry_p, pal.c("maple", 2))

    # Top brass & black-lacquer finial (ろくろ頭)
    cv.rect(20, 3, 22, 5, pal.c("kuro", 1))
    cv.set(20, 3, pal.c("kuro", 3))
    cv.set(21, 2, pal.c("yellow", 5))
    cv.set(21, 3, pal.c("yellow", 4))
    cv.set(22, 3, pal.c("yellow", 2))

    return cv


# ---------------------------------------------------------------------------
# 2. se-ogv2-komodaru-stack.png (48x48)
# ---------------------------------------------------------------------------
def _draw_komodaru(cv: Canvas, pal: PaletteBank, bx: int, by: int, motif: str) -> None:
    """Draw one 13x18 straw-wrapped Edo sake cask (菰樽) in crisp 3/4 top-down view."""
    # Cylindrical body (y = by+4 .. by+17, x = bx .. bx+12)
    for dy in range(4, 18):
        y = by + dy
        x_min = 2 if dy == 17 else (1 if dy == 16 else 0)
        x_max = 10 if dy == 17 else (11 if dy == 16 else 12)
        for dx in range(x_min, x_max + 1):
            x = bx + dx
            if dx == x_min or dx == x_max or dy == 17:
                cv.set(x, y, pal.c("wood", 0))
                continue
            # Horizontal cylindrical straw shading (lit from upper-left)
            if dx <= 2:
                s_idx = 4 if (dx + dy) % 2 == 0 else 3
            elif dx <= 5:
                s_idx = 5 if (dx + dy) % 2 == 0 else 4
            elif dx <= 8:
                s_idx = 3 if (dx + dy) % 2 == 0 else 4
            elif dx <= 10:
                s_idx = 2 if dy % 2 == 0 else 1
            else:
                s_idx = 1
            cv.set(x, y, pal.c("straw", s_idx))

    # Ceremonial decorative belly mat (印菰, dy=8..13, dx=2..10)
    for dy in range(8, 14):
        for dx in range(2, 11):
            shade = 5 if dx <= 5 else (4 if dx <= 8 else 2)
            cv.set(bx + dx, by + dy, pal.c("kinari", shade))

    # Purely pictorial Edo brewery crests (zero text/letters)
    if motif == "wave":
        # Indigo Seigaiha waves + crimson rising sun disk
        for dx in range(2, 11):
            if (dx % 3) != 1:
                cv.set(bx + dx, by + 12, pal.c("navy", 2 if dx < 8 else 1))
            if ((dx + 1) % 3) != 1:
                cv.set(bx + dx, by + 13, pal.c("navy", 3 if dx < 8 else 2))
        cv.rect(bx + 5, by + 9, bx + 7, by + 10, pal.c("red", 3))
        cv.set(bx + 5, by + 9, pal.c("red", 4))
    elif motif == "crest":
        # Bold crimson & gold ceremonial brewery medallion (丸に梅鉢)
        for dx in range(4, 9):
            for dy in range(8, 13):
                if abs(dx - 6) + abs(dy - 10) <= 3:
                    cv.set(bx + dx, by + dy, pal.c("navy", 2))
        cv.rect(bx + 5, by + 9, bx + 7, by + 11, pal.c("red", 3))
        cv.set(bx + 6, by + 10, pal.c("yellow", 5))
        for ox, oy in ((4, 10), (8, 10), (6, 8), (6, 12)):
            cv.set(bx + ox, by + oy, pal.c("yellow", 4))
    elif motif == "fuji":
        # Mt. Fuji with snow cap & crimson sun
        for dy, span in ((13, range(2, 11)), (12, range(3, 10)), (11, range(4, 9)), (10, range(5, 8))):
            for dx in span:
                if dy <= 11 and 5 <= dx <= 7:
                    cv.set(bx + dx, by + dy, pal.c("white", 6 if dx <= 6 else 4))
                else:
                    cv.set(bx + dx, by + dy, pal.c("navy", 3 if dx <= 6 else 1))
        cv.set(bx + 9, by + 9, pal.c("red", 3))
        cv.set(bx + 8, by + 9, pal.c("red", 4))

    # Thick braided horizontal binding ropes (横縄) at top (dy=6..7) & bottom (dy=14..15)
    for rope_dy in (6, 7, 14, 15):
        for dx in range(1, 12):
            if (dx + rope_dy) % 2 == 0:
                rcol = pal.c("navy", 2 if dx <= 7 else 0)
            else:
                rcol = pal.c("straw", 5 if dx <= 6 else 2)
            cv.set(bx + dx, by + rope_dy, rcol)

    # Vertical binding ropes (縦縄) at dx=3, 6, 9 outside center crest
    for vdx in (3, 6, 9):
        for dy in (5, 6, 7, 14, 15, 16):
            cv.set(bx + vdx, by + dy, pal.c("navy", 1 if vdx <= 6 else 0))

    # 3/4 Elliptical Top Rim & Cedar Lid (鏡, dy=0..5)
    rim_spans = {0: (3, 9), 1: (1, 11), 2: (0, 12), 3: (0, 12), 4: (1, 11), 5: (2, 10)}
    for dy, (x0, x1) in rim_spans.items():
        for dx in range(x0, x1 + 1):
            x, y = bx + dx, by + dy
            is_edge = dx in (x0, x1) or dy in (0, 5)
            if is_edge:
                if dy <= 1 and dx <= 8:
                    cv.set(x, y, pal.c("straw", 2))
                else:
                    cv.set(x, y, pal.c("wood", 0) if dy == 5 else pal.c("straw", 1))
            elif dy in (1, 4) or dx in (x0 + 1, x1 - 1):
                # Braided top straw roll
                cv.set(x, y, pal.c("straw", 5 if (dx + dy) <= 8 else 3))
            else:
                # Recessed cedar wood lid (鏡板)
                cv.set(x, y, pal.c("cedar", 5 if dx <= 6 else 4))
    # Wooden bung stopper + crisp white/navy cross-ties around rim
    cv.set(bx + 6, by + 2, pal.c("wood", 2))
    for rx_d, ry_d in ((2, 1), (6, 0), (10, 1), (2, 4), (6, 4), (10, 4)):
        cv.set(bx + rx_d, by + ry_d, pal.c("white", 5) if rx_d <= 6 else pal.c("white", 3))
        if ry_d + 1 <= 5:
            cv.set(bx + rx_d, by + ry_d + 1, pal.c("navy", 2))


def build_komodaru_stack(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 48)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow
    cv.rect(3, 43, 45, 45, shadow)
    cv.hline(4, 46, 46, shadow)

    # Sturdy cedar wooden display plinth / skid (台木, x=2..45, y=40..45)
    for sx in (5, 22, 38):
        cv.rect(sx, 42, sx + 4, 45, pal.c("darkwood", 0))
        cv.rect(sx + 1, 42, sx + 3, 44, pal.c("wood", 2))
    cv.rect(2, 39, 45, 42, pal.c("wood", 0))
    cv.hline(3, 44, 39, pal.c("cedar", 5))
    cv.hline(3, 44, 40, pal.c("cedar", 4))
    cv.hline(3, 44, 41, pal.c("wood", 3))

    # Bottom row: 3 sake barrels (菰樽)
    _draw_komodaru(cv, pal, 3, 22, "wave")
    _draw_komodaru(cv, pal, 31, 22, "wave")
    _draw_komodaru(cv, pal, 17, 23, "crest")  # center cask 1px proud for 3/4 depth

    # Cast contact shadow on bottom barrel lids under upper 2 barrels
    cv.rect(11, 22, 22, 25, pal.c("wood", 0))
    cv.rect(25, 22, 35, 25, pal.c("wood", 0))

    # Upper row: 2 sake barrels nestled in pyramid valleys
    _draw_komodaru(cv, pal, 10, 6, "fuji")
    _draw_komodaru(cv, pal, 24, 6, "fuji")

    # Festive red-and-white Mizuhiki ornament + cedar sprig (杉玉飾り) at top center valley
    cv.rect(22, 4, 25, 7, pal.c("foliage", 1))
    cv.rect(22, 4, 24, 6, pal.c("foliage", 4))
    cv.set(22, 4, pal.c("foliage", 5))
    cv.set(21, 6, pal.c("red", 4))
    cv.set(25, 6, pal.c("white", 6))
    cv.set(23, 3, pal.c("red", 3))
    cv.set(24, 3, pal.c("white", 5))

    # Foreground left: Stacked square wooden Masu sake cups (枡, x=5..12, y=39..46)
    # Lower tilted/base masu
    cv.rect(5, 41, 11, 46, pal.c("wood", 0))
    cv.rect(6, 42, 10, 45, pal.c("cedar", 3))
    cv.hline(6, 10, 42, pal.c("cedar", 5))
    # Upper filled masu cup with clear sake surface
    cv.rect(7, 38, 13, 43, pal.c("wood", 0))
    cv.rect(8, 39, 12, 42, pal.c("cedar", 4))
    cv.hline(8, 12, 38, pal.c("cream", 5))
    cv.rect(9, 39, 11, 40, pal.c("glass", 6))
    cv.set(9, 39, pal.c("white", 6))

    # Foreground right: Red-lacquer saucer + white Tokkuri flask + overflowing Masu (もっきり酒)
    cv.rect(34, 42, 45, 46, pal.c("maple", 0))
    cv.rect(35, 43, 44, 45, pal.c("red", 2))
    cv.hline(35, 43, 43, pal.c("red", 3))
    # White porcelain Tokkuri flask (徳利, x=35..38, y=36..44)
    cv.rect(35, 39, 38, 44, pal.c("white", 2))
    cv.rect(35, 39, 37, 43, pal.c("white", 5))
    cv.set(36, 40, pal.c("white", 6))
    cv.hline(35, 38, 41, pal.c("navy", 3))  # blue glaze stripe
    cv.rect(36, 36, 37, 38, pal.c("white", 5))
    cv.hline(35, 38, 36, pal.c("white", 6))
    # Square cypress Masu cup (x=39..44, y=39..45)
    cv.rect(39, 39, 44, 45, pal.c("wood", 0))
    cv.rect(40, 41, 43, 44, pal.c("cedar", 4))
    cv.vline(40, 41, 44, pal.c("cedar", 5))
    cv.frame(39, 39, 44, 41, pal.c("cream", 5))
    cv.rect(40, 40, 43, 40, pal.c("glass", 6))
    cv.set(41, 40, pal.c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 3. se-ogv2-apothecary-hyakumi.png (48x48)
# ---------------------------------------------------------------------------
def build_apothecary_hyakumi(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 48)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow
    cv.rect(4, 43, 45, 45, shadow)
    cv.hline(5, 46, 46, shadow)

    # Back Tall Cabinet: Hyakumi-dansu (百味箪笥, x=4..43, y=3..32)
    cv.rect(4, 3, 43, 32, pal.c("darkwood", 0))
    # 3/4 Top plane of medicine cabinet (y=3..7)
    cv.rect(5, 4, 42, 7, pal.c("darkwood", 3))
    cv.hline(5, 41, 4, pal.c("wood", 4))
    cv.hline(5, 42, 5, pal.c("darkwood", 4))
    cv.hline(5, 42, 7, pal.c("wood", 5))  # bright front cornice bevel
    # Side stiles
    cv.vline(5, 8, 31, pal.c("darkwood", 2))
    cv.vline(42, 8, 31, pal.c("darkwood", 1))

    # Antique porcelain herb jars & dried herbs atop chest (y=1..6)
    for jx, cloth_ramp in ((7, "red"), (13, "navy"), (36, "red")):
        cv.rect(jx, 2, jx + 4, 6, pal.c("white", 2))
        cv.rect(jx + 1, 2, jx + 3, 5, pal.c("white", 5))
        cv.set(jx + 1, 3, pal.c("white", 6))
        # Cobalt Imari floral band
        cv.set(jx + 1, 4, pal.c("blue", 3))
        cv.set(jx + 2, 5, pal.c("blue", 4))
        cv.set(jx + 3, 4, pal.c("blue", 2))
        # Cloth-wrapped jar stopper
        cv.hline(jx + 1, jx + 3, 1, pal.c(cloth_ramp, 3))
        cv.hline(jx, jx + 4, 2, pal.c(cloth_ramp, 2))

    # Woven basket of dried medicinal roots & mugwort bundles atop center-right (x=21..33, y=1..6)
    cv.rect(21, 3, 32, 6, pal.c("wood", 0))
    cv.rect(22, 4, 31, 5, pal.c("straw", 3))
    cv.hline(22, 30, 3, pal.c("straw", 4))
    for hx, hcol in (
        (22, pal.c("moss", 4)),
        (23, pal.c("moss", 3)),
        (24, pal.c("foliage", 4)),
        (26, pal.c("straw", 5)),
        (27, pal.c("orange", 4)),
        (29, pal.c("moss", 5)),
        (30, pal.c("foliage", 3)),
    ):
        cv.vline(hx, 1, 3, hcol)
    cv.set(25, 2, pal.c("red", 3))  # dried jujube/wolfberry accent

    # 36 miniature herb drawers (6 cols x 6 rows = 36 brass-ringed drawers, x=6..41, y=8..31)
    for r in range(6):
        dy0 = 8 + r * 4
        for c in range(6):
            dx0 = 6 + c * 6
            # Subtle aged wood variation across drawers
            variant = (r * 5 + c * 3) % 3
            ramp = "wood" if variant != 2 else "cha"
            top_hi = pal.c(ramp, 4 if variant == 0 else 3)
            mid_tone = pal.c(ramp, 2 if variant == 1 else 3)
            cv.hline(dx0, dx0 + 4, dy0, top_hi)
            cv.rect(dx0, dy0 + 1, dx0 + 4, dy0 + 2, mid_tone)
            # Tiny white washi classification slip on left of drawer
            if (r + c) % 4 != 3:
                cv.set(dx0, dy0 + 1, pal.c("kinari", 5))
            # Gleaming brass ring pull (真鍮引き手) in center of every drawer (36 pulls!)
            cv.set(dx0 + 2, dy0 + 1, pal.c("yellow", 5 if (r + c) % 2 == 0 else 4))
            cv.set(dx0 + 2, dy0 + 2, pal.c("orange", 2))

            # Two drawers slightly pulled open showing herbs inside
            if (r == 2 and c == 1) or (r == 1 and c == 4):
                herb_col = pal.c("moss", 4) if c == 1 else pal.c("orange", 4)
                cv.hline(dx0, dx0 + 4, dy0, herb_col)
                cv.rect(dx0, dy0 + 1, dx0 + 4, dy0 + 3, pal.c("wood", 4))
                cv.set(dx0 + 2, dy0 + 2, pal.c("yellow", 5))

    # Front Low Apothecary Counter (帳場台, x=3..44, y=28..44)
    cv.rect(3, 28, 44, 44, pal.c("darkwood", 0))

    # 3/4 Countertop surface (y=29..36, 8px deep = 47% of counter height)
    for y in range(29, 36):
        for x in range(4, 44):
            tone = 5 if (x < 24 and y < 33) else (4 if y < 35 else 3)
            if y in (31, 34):
                col = pal.c("cedar", max(2, tone - 1))
            else:
                col = pal.c("cedar", tone)
            cv.set(x, y, col)
    # Front molded counter lip (y=36)
    cv.hline(4, 43, 36, pal.c("cedar", 6))
    cv.hline(4, 43, 37, pal.c("darkwood", 1))

    # Counter front recessed panels & iron corner hardware (y=38..43)
    cv.rect(4, 38, 43, 43, pal.c("darkwood", 2))
    for px0, px1 in ((6, 16), (19, 28), (31, 41)):
        cv.rect(px0, 39, px1, 42, pal.c("wood", 2))
        cv.hline(px0, px1, 39, pal.c("wood", 1))
        cv.hline(px0, px1, 42, pal.c("wood", 3))
    # Iron kanagu brackets & brass studs
    for kx in (4, 17, 29, 42):
        cv.rect(kx, 38, kx + 1, 39, pal.c("kuro", 2))
        cv.set(kx, 38, pal.c("yellow", 3))

    # Hero Countertop Prop 1: Boat-shaped Bronze Yagen Herb Grinder (薬研, x=7..22, y=25..34)
    # Contact shadow on counter
    cv.hline(9, 21, 34, pal.c("wood", 1))
    # Upturned boat trough hull (x=7..22, y=29..33)
    cv.hline(7, 22, 29, pal.c("kuro", 1))
    cv.hline(8, 21, 30, pal.c("ibushi", 3))
    cv.rect(9, 31, 20, 33, pal.c("ibushi", 1))
    cv.hline(10, 19, 33, pal.c("kuro", 0))
    # Upturned pointed prows left & right
    cv.set(6, 28, pal.c("ibushi", 4))
    cv.set(7, 28, pal.c("ibushi", 3))
    cv.set(22, 28, pal.c("ibushi", 3))
    cv.set(23, 28, pal.c("ibushi", 2))
    # Crushed green/golden herbs inside boat trough
    cv.hline(10, 19, 30, pal.c("moss", 4))
    cv.set(12, 30, pal.c("yellow", 4))
    cv.set(17, 30, pal.c("moss", 5))
    # Vertical circular bronze grinding wheel (車) & wooden cross-axle handle
    cv.rect(13, 26, 16, 31, pal.c("yellow", 3))
    cv.rect(14, 25, 15, 32, pal.c("yellow", 4))
    cv.set(14, 26, pal.c("yellow", 5))
    cv.set(15, 31, pal.c("orange", 2))
    # Wooden axle handles sticking out left/right of wheel center
    cv.hline(11, 18, 28, pal.c("cedar", 5))
    cv.set(11, 29, pal.c("wood", 2))
    cv.set(18, 29, pal.c("wood", 2))

    # Hero Countertop Prop 2: Unfolded white Washi dosing papers (薬包紙, x=25..33, y=30..34)
    for wx, wy, pcol in ((25, 30, pal.c("red", 3)), (29, 31, pal.c("moss", 3))):
        cv.rect(wx, wy, wx + 3, wy + 2, pal.c("white", 5))
        cv.set(wx, wy, pal.c("white", 6))
        cv.set(wx + 3, wy + 2, pal.c("white", 3))
        cv.set(wx + 1, wy + 1, pcol)  # measured herbal powder pinch
    # Brass dosing spoon (薬匙)
    cv.line(32, 29, 34, 33, pal.c("yellow", 4))

    # Hero Countertop Prop 3: Celadon & white porcelain jars on right (x=35..42, y=25..34)
    # Celadon glaze jar
    cv.rect(35, 26, 38, 33, pal.c("teal", 1))
    cv.rect(35, 27, 37, 32, pal.c("teal", 4))
    cv.set(36, 28, pal.c("teal", 5))
    cv.hline(36, 37, 25, pal.c("cedar", 4))  # wooden cork
    # Small white porcelain jar
    cv.rect(39, 28, 42, 34, pal.c("white", 2))
    cv.rect(39, 29, 41, 33, pal.c("white", 5))
    cv.set(40, 29, pal.c("white", 6))
    cv.hline(39, 42, 31, pal.c("blue", 3))
    cv.hline(40, 41, 28, pal.c("red", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. se-ogv2-sobaya-noodle-boiler.png (48x32)
# ---------------------------------------------------------------------------
def build_sobaya_noodle_boiler(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow
    cv.rect(3, 28, 45, 30, shadow)
    cv.hline(4, 46, 29, shadow)

    # Left & Center: Earthen Plaster Kamado Stove (蕎麦竈, x=2..28, y=10..29)
    cv.rect(2, 10, 28, 29, pal.c("wood", 0))

    # 3/4 Top plaster/brick deck (y=11..18, 8px deep = 42% of stove height)
    for y in range(11, 19):
        for x in range(3, 28):
            if y == 11 or x == 3:
                col = pal.c("cream", 4)
            elif (x + y) % 5 == 0:
                col = pal.c("rooftile", 4)  # warm clay brick aggregate fleck
            else:
                col = pal.c("cream", 3 if x < 20 else 2)
            cv.set(x, y, col)
    # Molded front lip of plaster stove (y=19)
    cv.hline(3, 27, 19, pal.c("cream", 5))

    # Front vertical plaster wall (y=20..28)
    for y in range(20, 29):
        for x in range(3, 28):
            col = pal.c("cream", 2 if y < 24 else 1)
            if (x * 3 + y) % 7 == 0:
                col = pal.c("stone", 3)
            cv.set(x, y, col)

    # Stacked split firewood logs on left recess (薪, x=4..9, y=23..28)
    cv.rect(4, 23, 9, 28, pal.c("darkwood", 0))
    for lx, ly in ((5, 24), (7, 24), (4, 26), (6, 26), (8, 26)):
        cv.rect(lx, ly, lx + 1, ly + 1, pal.c("cedar", 5))
        cv.set(lx + 1, ly + 1, pal.c("wood", 3))

    # Glowing arched firebox opening (焚き口, x=12..20, y=21..28)
    cv.hline(13, 19, 20, pal.c("kuro", 2))  # soot smudge above arch
    cv.rect(12, 22, 20, 28, pal.c("kuro", 0))
    cv.hline(13, 19, 21, pal.c("kuro", 1))
    # Blazing charcoal & embers inside firebox
    cv.rect(13, 24, 19, 28, pal.c("red", 2))
    cv.rect(14, 25, 18, 28, pal.c("orange", 4))
    cv.rect(15, 26, 17, 27, pal.c("yellow", 5))
    cv.set(14, 27, pal.c("red", 4))
    cv.set(18, 27, pal.c("orange", 5))
    cv.hline(13, 19, 28, pal.c("orange", 2))  # warm hearth glow

    # Wide Winged Cast-Iron Cauldron (羽釜, x=5..24, y=8..17)
    # Wide iron flange (鍔) resting on stove deck
    cv.ellipse_fill(14.5, 13.5, 9.8, 4.2, pal.c("kuro", 0))
    cv.ellipse_fill(14.5, 13.0, 9.0, 3.6, pal.c("kuro", 2))
    cv.ellipse_fill(14.5, 12.2, 7.8, 3.4, pal.c("kuro", 1))
    # Iron pot rim highlight
    for x in range(7, 22):
        cv.set(x, 9, pal.c("steel", 3 if x < 15 else 1))

    # Boiling milky buckwheat water + noodle strands on right half of pot (x=13..21, y=10..14)
    cv.ellipse_fill(15.0, 12.2, 6.5, 2.5, pal.c("cream", 4))
    for bx_p, by_p in ((15, 11), (17, 12), (19, 11), (16, 13), (20, 12)):
        cv.set(bx_p, by_p, pal.c("white", 6))  # rolling boil foam
    for nx_p, ny_p in ((14, 12), (18, 13), (16, 12), (19, 13)):
        cv.set(nx_p, ny_p, pal.c("stone", 3))  # swirling soba strands

    # Thick half-circle cypress wooden pot lid on left half (釜蓋, x=7..14, y=9..15)
    for y in range(9, 16):
        for x in range(7, 15):
            if ((x - 14.0) / 7.2) ** 2 + ((y - 12.2) / 3.3) ** 2 <= 1.0:
                cv.set(x, y, pal.c("cedar", 5 if y % 2 == 0 else 4))
    cv.vline(14, 9, 15, pal.c("wood", 1))
    # Lid wooden handle bar
    cv.rect(10, 10, 11, 14, pal.c("wood", 2))
    cv.vline(10, 10, 14, pal.c("cedar", 6))

    # Long-handled bamboo noodle strainer basket (揚げざる / tebo, x=18..30, y=5..12)
    # Woven bamboo basket cylinder
    cv.rect(18, 6, 23, 12, pal.c("wood", 1))
    for y in range(7, 12):
        for x in range(19, 23):
            cv.set(x, y, pal.c("straw", 5 if (x + y) % 2 == 0 else 3))
    # Drained soba noodles inside basket top
    cv.hline(19, 22, 6, pal.c("stone", 4))
    cv.set(20, 7, pal.c("stone", 5))
    cv.set(21, 7, pal.c("stone", 3))
    # Diagonal long bamboo handle extending right
    cv.line(23, 8, 30, 5, pal.c("wood", 1))
    cv.line(23, 7, 30, 4, pal.c("cedar", 5))

    # Crisp opaque white steam wisps rising from boiling cauldron (湯気, alpha=255)
    steam_pixels = [
        (15, 7, 5), (16, 6, 6), (15, 5, 6), (14, 4, 5), (15, 3, 6), (16, 2, 4),
        (19, 5, 5), (20, 4, 6), (19, 3, 6), (18, 2, 5), (19, 1, 4),
    ]
    for sx, sy, s_idx in steam_pixels:
        cv.set(sx, sy, pal.c("white", s_idx))

    # Right Section: Wooden Prep Counter (x=28..45, y=14..29)
    cv.rect(28, 14, 45, 29, pal.c("darkwood", 0))
    # 3/4 Cypress countertop (y=15..19)
    cv.rect(29, 15, 44, 19, pal.c("cedar", 4))
    cv.hline(29, 44, 15, pal.c("cedar", 5))
    cv.hline(29, 44, 19, pal.c("cedar", 6))
    # Sliding wooden lattice cupboard doors below (引き戸, y=20..28)
    cv.rect(29, 20, 44, 28, pal.c("wood", 2))
    cv.vline(36, 20, 28, pal.c("darkwood", 0))
    for lx in range(30, 44, 2):
        if lx != 36:
            cv.vline(lx, 21, 27, pal.c("wood", 3))

    # Blue-and-white Soba-choko dipping cup & scallion plate on counter (x=29..32, y=14..18)
    cv.rect(29, 15, 31, 18, pal.c("white", 5))
    cv.hline(29, 31, 16, pal.c("blue", 3))
    cv.set(30, 15, pal.c("darkwood", 1))  # dark tsuyu broth inside cup
    cv.set(32, 17, pal.c("green", 4))  # chopped negi dish

    # Tall Stack of 5 Square Vermilion/Black Lacquered Seiro Soba Trays (せいろ積み, x=33..44, y=2..18)
    for tier, ty in enumerate((16, 13, 10, 7)):
        ox = 1 if tier == 2 else 0  # subtle hand-stacked life!
        x0, x1 = 33 + ox, 43 + ox
        cv.hline(x0, x1, ty + 2, pal.c("kuro", 0))
        # Black-lacquered corner posts + brilliant vermilion center rail
        for row_y in (ty, ty + 1):
            cv.rect(x0, row_y, x0 + 1, row_y, pal.c("kuro", 1 if row_y == ty else 0))
            cv.rect(x1 - 1, row_y, x1, row_y, pal.c("kuro", 0))
            cv.hline(x0 + 2, x1 - 2, row_y, pal.c("red", 4 if row_y == ty else 2))
            cv.set(x0 + 3, ty, pal.c("aka", 5))

    # Topmost Open Square Seiro (y=2..6, x=33..43) filled with fresh buckwheat soba!
    cv.rect(33, 2, 43, 6, pal.c("kuro", 0))
    cv.frame(33, 2, 43, 6, pal.c("red", 3))
    # Black lacquer corners on top tray
    for cx_p, cy_p in ((33, 2), (43, 2), (33, 6), (43, 6)):
        cv.set(cx_p, cy_p, pal.c("kuro", 1))
    cv.hline(34, 42, 2, pal.c("red", 4))
    # Bamboo sudare mat + mound of grey-tan soba noodles + shredded nori
    cv.rect(34, 3, 42, 5, pal.c("straw", 3))
    cv.rect(35, 3, 41, 5, pal.c("stone", 4))
    for sx_p, sy_p in ((36, 3), (38, 4), (40, 3), (37, 5)):
        cv.set(sx_p, sy_p, pal.c("stone", 5))
    cv.set(38, 3, pal.c("foliage", 1))  # kizami-nori garnish
    cv.set(39, 4, pal.c("foliage", 2))

    return cv


# ---------------------------------------------------------------------------
# 5. se-ogv2-rotenburo-rock-bath.png (64x48)
# ---------------------------------------------------------------------------
def _draw_mossy_boulder(
    cv: Canvas,
    pal: PaletteBank,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    moss_bias: float = 0.25,
    seed: int = 1,
) -> None:
    """Sculpt one faceted 3/4 garden boulder with upper-left lighting & mossy pockets."""
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 1)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Angular chiseled rock perturbation
            ang = math.atan2(dy, dx)
            jag = 0.08 * math.sin(ang * 3.0 + seed) + 0.05 * math.cos(ang * 5.0 - seed * 2)
            r2 = dx * dx + dy * dy
            limit = 1.0 + jag
            if r2 > limit:
                continue

            if r2 >= limit - 0.24:
                cv.set(x, y, pal.c("kuro", 0) if dy > 0.3 else pal.c("ibushi", 0))
                continue

            # 3/4 Planar top facet vs chiseled front/side faces
            lit = -(dx * 0.55 + dy * 0.75)
            hval = ((x * 13 + y * 29 + seed * 17) % 11) / 11.0
            if dy < 0.08 and lit > -0.05 and hval < moss_bias:
                # Lush damp moss patch on upper boulder shoulder
                m_idx = 4 if lit > 0.25 else (3 if lit > 0.0 else 2)
                cv.set(x, y, pal.c("moss", m_idx))
            elif lit > 0.35:
                cv.set(x, y, pal.c("ibushi", 5) if seed % 2 == 0 else pal.c("stone", 5))
            elif lit > 0.08:
                cv.set(x, y, pal.c("ibushi", 4) if hval > 0.3 else pal.c("stone", 4))
            elif lit > -0.22:
                # Diagonal rock fracture crease
                if (x + y + seed) % 7 == 0:
                    cv.set(x, y, pal.c("ibushi", 1))
                else:
                    cv.set(x, y, pal.c("ibushi", 3) if seed % 2 == 0 else pal.c("stone", 3))
            else:
                cv.set(x, y, pal.c("ibushi", 1) if dy > 0.45 else pal.c("ibushi", 2))


def build_rotenburo_rock_bath(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 48)
    shadow = pal.c("ink", 0)

    # Outer ground contact shadow beneath southern & eastern boulder ring
    cv.ellipse_fill(33.0, 27.5, 29.5, 18.5, shadow)
    cv.rect(50, 38, 60, 45, shadow)

    # Base dark stone basin before water fill
    cv.ellipse_fill(31.5, 24.5, 27.5, 16.5, pal.c("ibushi", 1))

    # Milky sky-blue thermal hot-spring water pool (乳白色の露天湯, cx=31.5, cy=24.5, rx=23, ry=13)
    wcx, wcy, wrx, wry = 31.5, 24.8, 22.8, 12.8
    for y in range(10, 40):
        for x in range(7, 56):
            dx = (x - wcx) / wrx
            dy = (y - wcy) / wry
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            # Submerged stone shelf & northern rock shadow along pool perimeter
            if r2 > 0.80 or dy < -0.68:
                col = pal.c("glass", 3) if dy < -0.5 else pal.c("glass", 4)
            elif r2 > 0.56:
                col = pal.c("glass", 5)
            else:
                # Milky mineral sky-blue swirls in center
                swirl = math.sin(x * 0.28 + y * 0.2) + math.cos(x * 0.17 - y * 0.35)
                if swirl > 0.65:
                    col = pal.c("coolwhite", 5)
                elif swirl > -0.15:
                    col = pal.c("glass", 6)
                else:
                    col = pal.c("glass", 5)
            cv.set(x, y, col)

    # Sculpted ring of 16 mossy natural garden boulders (野面石組み)
    # Drawn back-to-front (North -> Sides -> South) for authentic 3/4 overlap!
    boulders = [
        # Northern back ridge (chunky, dramatic, mossy)
        (24.0, 9.5, 6.8, 5.2, 0.50, 1),
        (33.5, 8.8, 7.2, 5.0, 0.45, 2),
        (43.0, 10.0, 6.8, 5.2, 0.55, 3),
        (14.5, 10.5, 7.8, 6.0, 0.60, 4),  # NW anchor rock for bamboo spout
        (51.5, 13.0, 6.5, 5.2, 0.45, 5),
        # Upper-left & upper-right bank boulders
        (8.0, 17.0, 6.0, 5.2, 0.50, 6),
        (56.5, 19.5, 5.8, 5.2, 0.35, 7),
        # Mid-left & mid-right boulders
        (6.5, 25.0, 5.8, 5.2, 0.40, 8),
        (57.0, 27.0, 5.8, 5.0, 0.45, 9),
        # Lower-left & lower-right boulders
        (9.5, 32.5, 6.2, 4.8, 0.50, 10),
        (53.5, 33.5, 6.2, 4.8, 0.35, 11),
        # Southern foreground rim boulders (low-profile 3/4 so water stays wide open)
        (17.5, 37.5, 6.5, 4.5, 0.40, 12),
        (26.5, 39.5, 6.8, 4.4, 0.30, 13),
        (36.5, 39.5, 6.8, 4.4, 0.45, 14),
        (45.5, 37.5, 6.4, 4.5, 0.35, 15),
    ]
    for bcx, bcy, brx, bry, mbias, bseed in boulders:
        _draw_mossy_boulder(cv, pal, bcx, bcy, brx, bry, moss_bias=mbias, seed=bseed)

    # Crisp milky-white water lapping edge along inner rock shoreline
    for y in range(13, 36):
        for x in range(11, 53):
            cur = cv.get(x, y)
            if cur in (pal.c("glass", 3), pal.c("glass", 4), pal.c("glass", 5)):
                up = cv.get(x, y - 1)
                if up in (pal.c("kuro", 0), pal.c("ibushi", 0), pal.c("ibushi", 1)):
                    if (x + y) % 2 == 0:
                        cv.set(x, y, pal.c("glass", 6))

    # NW Bamboo Hot-Water Spout (湯口 / yuguchi, x=9..21, y=3..20)
    # Upright thick green bamboo post
    cv.rect(10, 3, 13, 13, pal.c("foliage", 1))
    cv.vline(11, 4, 12, pal.c("moss", 4))
    cv.vline(12, 4, 12, pal.c("moss", 3))
    cv.hline(10, 13, 3, pal.c("straw", 4))  # cut bamboo top
    cv.hline(10, 13, 8, pal.c("straw", 4))  # bamboo node ring
    # Angled bamboo water spout pipe jutting SE over pool
    for i in range(10):
        px, py = 9 + i, 5 + (i // 2)
        cv.set(px, py - 1, pal.c("foliage", 1))
        cv.set(px, py, pal.c("moss", 5 if i % 3 != 0 else 4))
        cv.set(px, py + 1, pal.c("moss", 2))
        cv.set(px, py + 2, pal.c("foliage", 1))
    # Black hemp rope binding knot (シュロ縄)
    cv.rect(11, 5, 13, 8, pal.c("kuro", 0))
    cv.set(12, 6, pal.c("kuro", 2))
    # Open bamboo spout tip + gushing hot spring water stream & splash rings!
    cv.rect(18, 9, 19, 11, pal.c("straw", 4))
    for wy in range(11, 19):
        cv.set(18, wy, pal.c("white", 6))
        cv.set(19, wy, pal.c("glass", 6) if wy % 2 == 0 else pal.c("white", 5))
    # Concentric splash foam & ripples around (18.5, 18.5)
    for rx_s, ry_s, rcol in ((5.5, 2.6, pal.c("glass", 6)), (3.2, 1.6, pal.c("white", 6))):
        for a_deg in range(0, 360, 18):
            rad = math.radians(a_deg)
            sx = int(round(18.5 + rx_s * math.cos(rad)))
            sy = int(round(18.5 + ry_s * math.sin(rad)))
            if sy >= 16:
                cv.set(sx, sy, rcol)

    # Floating Golden Yuzu Citrus Pair on left-center water (柚子, x=24..28, y=27..30)
    cv.set(24, 29, pal.c("white", 5))
    cv.rect(25, 27, 26, 28, pal.c("yellow", 4))
    cv.set(25, 27, pal.c("yellow", 5))
    cv.set(26, 26, pal.c("green", 3))
    cv.set(28, 29, pal.c("yellow", 4))

    # Floating Hinoki Cedar Tray with Sake Carafe & Cup (浮き盆と徳利, x=34..45, y=19..28)
    # Gentle water ripple ring around tray
    cv.frame(33, 23, 45, 28, pal.c("white", 5))
    cv.set(33, 23, pal.c("glass", 6))
    cv.set(45, 23, pal.c("glass", 6))
    # Cedar tray body
    cv.rect(34, 22, 44, 27, pal.c("wood", 1))
    cv.rect(35, 22, 43, 26, pal.c("cedar", 4))
    cv.hline(34, 44, 22, pal.c("cedar", 6))
    cv.vline(34, 22, 26, pal.c("cedar", 5))
    # White porcelain Tokkuri sake carafe (x=36..39, y=19..25)
    cv.rect(36, 21, 39, 25, pal.c("white", 3))
    cv.rect(36, 21, 38, 24, pal.c("white", 6))
    cv.hline(36, 39, 23, pal.c("blue", 3))
    cv.rect(37, 19, 38, 20, pal.c("white", 5))
    cv.hline(36, 39, 19, pal.c("white", 6))
    # Small white Ochoko sake cup (猪口, x=41..43, y=23..25)
    cv.rect(41, 23, 43, 25, pal.c("white", 5))
    cv.set(42, 23, pal.c("glass", 6))
    cv.hline(41, 43, 24, pal.c("blue", 3))

    # Rising opaque white steam wisps across bath (湯気, alpha=255)
    onsen_steam = [
        # Wisp 1 near hot spout
        (22, 15, 6), (23, 14, 6), (23, 13, 5), (22, 12, 6), (21, 11, 5), (22, 10, 6), (23, 9, 4),
        # Wisp 2 center-back
        (30, 17, 5), (31, 16, 6), (31, 15, 6), (30, 14, 6), (29, 13, 5), (30, 12, 6), (31, 11, 5), (31, 10, 4),
        # Wisp 3 right pool
        (46, 19, 5), (47, 18, 6), (46, 17, 6), (45, 16, 5), (46, 15, 6), (47, 14, 4),
    ]
    for sx, sy, s_idx in onsen_steam:
        cv.set(sx, sy, pal.c("white", s_idx) if s_idx >= 5 else pal.c("coolwhite", 4))

    # Front-right Hinoki Cypress Wash Bucket (桧桶, x=52..58, y=36..43) beside boulder
    cv.rect(52, 37, 58, 43, pal.c("wood", 0))
    cv.rect(53, 38, 57, 42, pal.c("cedar", 4))
    cv.vline(53, 38, 42, pal.c("cedar", 5))
    cv.hline(53, 57, 39, pal.c("orange", 3))  # copper hoop 1
    cv.hline(53, 57, 41, pal.c("orange", 2))  # copper hoop 2
    cv.hline(53, 57, 36, pal.c("cedar", 6))
    cv.hline(53, 57, 37, pal.c("wood", 2))  # bucket interior

    return cv


# ---------------------------------------------------------------------------
# 6. se-ogv2-shamisen-koto-corner.png (48x32)
# ---------------------------------------------------------------------------
def build_shamisen_koto_corner(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)
    shadow = pal.c("ink", 0)

    # Ground contact shadows
    cv.rect(3, 25, 36, 27, shadow)
    cv.rect(11, 28, 21, 30, shadow)
    cv.rect(34, 27, 46, 30, shadow)

    # Back-center Edo musician's crimson & gold brocade Zabuton cushion (座布団, x=13..25, y=8..14)
    cv.rect(13, 8, 25, 14, pal.c("maple", 0))
    cv.rect(14, 9, 24, 13, pal.c("red", 2))
    cv.rect(15, 9, 23, 11, pal.c("red", 3))
    cv.hline(15, 21, 9, pal.c("red", 4))
    # Gold silk center tuft & corner tassels
    cv.set(19, 10, pal.c("yellow", 5))
    for zx, zy in ((13, 8), (25, 8), (13, 13), (25, 13)):
        cv.set(zx, zy, pal.c("yellow", 4))

    # Brocade cushions/stands supporting Koto head (right, x=29..35, y=21..26) & tail (left, x=3..7, y=22..26)
    cv.rect(29, 21, 35, 26, pal.c("maple", 0))
    cv.rect(30, 22, 34, 25, pal.c("red", 2))
    cv.hline(30, 33, 22, pal.c("red", 4))
    cv.set(32, 23, pal.c("yellow", 4))

    cv.rect(3, 22, 7, 26, pal.c("maple", 0))
    cv.rect(4, 23, 6, 25, pal.c("red", 2))
    cv.set(5, 23, pal.c("yellow", 4))

    # 6-Foot Scorched Paulownia Koto Zither (箏, x=2..35, y=14..24, 34px long!)
    # Gentle authentic upward slope toward right head (龍頭)
    for x in range(2, 36):
        y_shift = -1 if x >= 19 else 0
        y_top = 15 + y_shift
        y_bot = 23 + y_shift
        cv.set(x, y_top - 1, pal.c("darkwood", 0))
        cv.set(x, y_bot + 1, pal.c("darkwood", 0))

        # Ornate crimson/indigo/gold brocade cloth head wrap (錦包み, x=31..35)
        if x >= 31:
            for y in range(y_top, y_bot + 1):
                if (x + y) % 3 == 0:
                    cv.set(x, y, pal.c("yellow", 4))
                elif y <= y_top + 4:
                    cv.set(x, y, pal.c("red", 3 if x < 34 else 2))
                else:
                    cv.set(x, y, pal.c("navy", 2))
            continue

        # Tail decorative end (龍尾, x=2..3)
        if x <= 3:
            for y in range(y_top, y_bot + 1):
                cv.set(x, y, pal.c("darkwood", 2 if y < y_top + 4 else 1))
            continue

        # 3/4 Cambered Yakigiri Paulownia Soundboard (y_top .. y_top+5) + Front Vertical Side (y_top+6 .. y_bot)
        for dy in range(0, 9):
            y = y_top + dy
            if dy <= 5:
                # Scorched paulownia wood grain streaks
                grain = (x * 3 + dy * 5) % 7 == 0
                if dy in (1, 2):
                    col = pal.c("cedar", 3 if grain else 5)
                elif dy in (0, 3, 4):
                    col = pal.c("cedar", 2 if grain else 4)
                else:
                    col = pal.c("wood", 5)  # front camber lip
            else:
                # Front vertical side (磯)
                col = pal.c("wood", 2 if dy == 6 else 1)
            cv.set(x, y, col)

    # Left & right end nut bars (雲角 x=4, 龍角 x=30)
    cv.vline(4, 15, 20, pal.c("white", 4))
    cv.vline(30, 14, 19, pal.c("white", 5))

    # Silk strings spanning soundboard
    for x in range(5, 30):
        ys = -1 if x >= 19 else 0
        for sy in (15 + ys, 17 + ys, 19 + ys):
            if x % 2 == 0:
                cv.set(x, sy, pal.c("cream", 5))

    # 13 Distinct White Ivory Bridges (十三本の琴柱) in iconic diagonal flying-geese formation (雁行)!
    bridge_xs = [6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 29]
    for idx, bx in enumerate(bridge_xs):
        ys = -1 if bx >= 19 else 0
        # Diagonal chevron row across upper/mid/lower strings
        row_off = (idx % 5)
        by = 15 + ys + min(4, row_off)
        cv.set(bx, by, pal.c("white", 6))
        if by + 1 <= 19 + ys:
            cv.set(bx, by + 1, pal.c("white", 3))

    # Small crimson brocade finger-pick case (爪箱) with 3 white Koto-zume picks in front
    cv.rect(11, 26, 20, 29, pal.c("maple", 0))
    cv.rect(12, 27, 19, 28, pal.c("red", 2))
    for px_k in (13, 15, 17):
        cv.set(px_k, 27, pal.c("white", 6))

    # Right Side: Wooden Upright Stand (三味線立て, x=35..46, y=18..29) + Upright Shamisen (三味線)
    cv.rect(35, 23, 45, 29, pal.c("darkwood", 0))
    cv.rect(36, 24, 44, 28, pal.c("wood", 2))
    cv.hline(36, 44, 24, pal.c("wood", 4))
    # Upright side posts of shamisen stand
    cv.vline(36, 18, 24, pal.c("darkwood", 2))
    cv.vline(44, 18, 24, pal.c("darkwood", 1))

    # Shamisen Long Dark Redwood Neck (棹, x=40..41, y=2..16)
    cv.vline(39, 3, 15, pal.c("darkwood", 0))
    cv.vline(40, 2, 16, pal.c("maple", 2))
    cv.vline(41, 2, 16, pal.c("cream", 5))  # 3 taut silk strings catching light
    cv.vline(42, 3, 15, pal.c("darkwood", 0))

    # Curved Headstock (天神, y=1..4) & 3 Prominent Ivory Tuning Pegs (糸巻き)
    cv.rect(40, 1, 41, 3, pal.c("maple", 1))
    cv.set(41, 1, pal.c("maple", 3))
    # 2 pegs left, 1 peg right
    cv.hline(37, 39, 3, pal.c("yellow", 5))
    cv.hline(37, 39, 5, pal.c("yellow", 4))
    cv.hline(42, 44, 4, pal.c("yellow", 5))

    # Shamisen Rounded-Square White Skin Soundbox (胴, x=37..44, y=15..25)
    cv.rect(37, 16, 44, 24, pal.c("darkwood", 0))
    cv.hline(38, 43, 15, pal.c("darkwood", 0))
    cv.hline(38, 43, 25, pal.c("darkwood", 0))
    # Taut snowy white drumhead
    cv.rect(38, 16, 43, 24, pal.c("white", 5))
    cv.rect(38, 16, 41, 21, pal.c("white", 6))
    cv.vline(43, 17, 23, pal.c("kinari", 3))  # right curve shading
    # Crimson & gold Doukake armrest cloth on left rim of soundbox (胴掛け)
    cv.rect(37, 17, 38, 21, pal.c("red", 3))
    cv.set(37, 19, pal.c("yellow", 4))
    # Strings, bamboo bridge (駒), and crimson tail cord (音緒) across white skin
    cv.vline(40, 16, 23, pal.c("cream", 4))
    cv.vline(41, 16, 23, pal.c("cream", 3))
    cv.hline(39, 42, 21, pal.c("straw", 4))  # bridge
    cv.rect(40, 23, 41, 25, pal.c("red", 3))  # neo cord

    # Flared White Ivory Ginkgo-Leaf Plectrum (撥 / Bachi, x=31..37, y=25..30) resting in front!
    cv.rect(31, 26, 37, 30, pal.c("darkwood", 0))
    # Wide flared white ivory striking blade (left) -> narrow handle (right)
    cv.vline(32, 25, 29, pal.c("white", 6))
    cv.vline(33, 26, 29, pal.c("white", 5))
    cv.vline(34, 26, 28, pal.c("white", 4))
    cv.hline(35, 37, 27, pal.c("yellow", 4))
    cv.hline(35, 37, 28, pal.c("yellow", 2))

    return cv


def main() -> int:
    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    jobs = [
        ("se-ogv2-chaya-red-bench.png", (48, 48), build_chaya_red_bench),
        ("se-ogv2-komodaru-stack.png", (48, 48), build_komodaru_stack),
        ("se-ogv2-apothecary-hyakumi.png", (48, 48), build_apothecary_hyakumi),
        ("se-ogv2-sobaya-noodle-boiler.png", (48, 32), build_sobaya_noodle_boiler),
        ("se-ogv2-rotenburo-rock-bath.png", (64, 48), build_rotenburo_rock_bath),
        ("se-ogv2-shamisen-koto-corner.png", (48, 32), build_shamisen_koto_corner),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = 0
    for filename, expected_wh, builder in jobs:
        out_path = OUT_DIR / filename
        canvas = builder(pal)
        assert (canvas.w, canvas.h) == expected_wh, f"{filename}: {canvas.w}x{canvas.h} != {expected_wh}"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{filename:34s} {rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            failed += 1

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
