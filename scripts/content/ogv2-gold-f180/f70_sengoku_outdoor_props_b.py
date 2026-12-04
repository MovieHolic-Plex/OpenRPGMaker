#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F70) — Sengoku-Edo Outdoor Kaido & Castle-Town Props B.

Handcrafted strict 3/4 top-down RPG pixel-art generator locked 100% to
`harness/object-gen-v2/palettes/sengoku-edo.json` (`pv=0, av=0, #000000=0`).
Enforces material-specific `ramp[0]` soft contours, generous 3/4 top planes,
carved Mikage/Ishigaki granite (`어영석/화강석`), smoked Ibushi-Kawara roof tiles
(`이부시 기와`), seasoned Hinoki/Sugi timber (`히노키/삼나무`), crimson Mouzen &
Wagasa (`주칠 노다테가사/비모전`), and pure geometric Kamon crests & pictograms
with ZERO Kanji/Kana/Hangul/English text anywhere.

Produces 5 sprites:
  1. se-f18-prop-ochaya-dango-tea-stall.png  (4x3 = 64x48px, type: "prop")
  2. se-f18-prop-stone-toro-lantern-pair.png (4x3 = 64x48px, type: "prop")
  3. se-f18-prop-kosatsuba-edict-board.png   (4x3 = 64x48px, type: "prop")
  4. se-f18-prop-sake-kagamibiraki-barrels.png (4x2 = 64x32px, type: "prop")
  5. se-f18-prop-samurai-yari-teppo-rack.png (4x2 = 64x32px, type: "prop")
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

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "meta_f70.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black detected in {name}: {h}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with binary alpha and material-ramp helpers."""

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

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.p(x, y, c)

    def ellipse_under(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.p_under(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [pt[1] for pt in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.p(x, y, c)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([px for row in self.px for px in row])
        return img


# ===========================================================================
# 1. se-f18-prop-ochaya-dango-tea-stall.png (4x3 = 64x48px)
# ===========================================================================
def build_ochaya_dango_tea_stall() -> Image.Image:
    cv = Canvas(64, 48)

    # 1) Grounded 2-tone cool slate shadow under Mouzen bench, stepping stone & tea stand
    cv.poly([(4, 34), (45, 34), (62, 33), (62, 45), (46, 46), (5, 46)], C("kuro", 2))
    cv.poly([(6, 35), (44, 35), (60, 34), (60, 44), (45, 45), (7, 45)], C("kuro", 1))
    cv.ellipse_under(20.5, 45.0, 7.5, 2.2, C("kuro", 2))

    # 2) Under-bench wooden slat stretcher & rear leg tips (`床几脚`, y=38..44)
    cv.hline(9, 41, 41, C("wood", 1))
    cv.hline(9, 41, 42, C("wood", 0))
    for lx in (8, 24, 40):
        # Rear inset bench leg peeking behind the front valance
        cv.vline(lx + 2, 39, 41, C("darkwood", 1))
        # Sturdy front seasoned keyaki/cedar bench legs
        for dy in range(38, 45):
            cv.p(lx, dy, C("wood", 0))
            cv.p(lx + 1, dy, C("wood", 3) if dy < 43 else C("wood", 2))
            cv.p(lx + 2, dy, C("wood", 1) if dy >= 42 else C("wood", 2))
            cv.p(lx + 3, dy, C("wood", 0))
        cv.hline(lx, lx + 3, 44, C("darkwood", 0))

    # Tucked woven straw tea-basket (`茶籠`) beneath the right side of the bench (`x=30..37, y=39..43`)
    for y in range(39, 44):
        for x in range(30, 38):
            if x in (30, 37) or y == 43:
                cv.p(x, y, C("yellow", 0))
            else:
                weave = C("yellow", 3) if (x + y) % 2 == 0 else C("cha", 4)
                cv.p(x, y, weave if y < 42 else C("yellow", 1))

    # Flat Mikage granite stepping stone (`沓脱石`, `x=14..26, y=43..46`) in front of bench
    for y in range(43, 47):
        for x in range(14, 27):
            if (x in (14, 26) and y in (43, 46)):
                continue
            if x in (14, 26) or y in (43, 46):
                cv.p(x, y, C("stone", 0) if y >= 45 else C("stone", 1))
            elif y == 44:
                cv.p(x, y, C("stone", 5) if (x + y) % 3 != 0 else C("stone", 4))
            else:
                cv.p(x, y, C("stone", 3) if x % 2 == 0 else C("stone", 2))

    # 3) Crimson Mouzen Bench (`緋毛氈床几`, 3/4 top seat y=24..34 + front valance y=35..39)
    for y in range(24, 35):
        # Slight 3/4 perspective foreshortening (rear narrower by 1px)
        inset = 1 if y <= 26 else 0
        x0, x1 = 6 + inset, 44 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 24:
                cv.p(x, y, C("red", 0))
                continue
            # Dark indigo & gold brocade corner runner trim (`縁布`) on left & right ends
            if x in (x0 + 1, x1 - 1):
                cv.p(x, y, C("navy", 1) if y % 2 == 0 else C("cha", 5))
                continue
            # Sunlit NW wool felt gradient + subtle woven nap texture
            n = hnoise(x, y, 71)
            if y == 25 or (y <= 27 and x < 24):
                shade = 4 if n > 70 else 3
            elif y == 34:
                shade = 4  # Bright front-edge crease roll before hanging skirt
            elif x > 36 and y > 30:
                shade = 2 if n < 150 else 3
            else:
                shade = 3 if n > 55 else 2
            cv.p(x, y, C("red", shade))

    # Hanging front crimson Mouzen skirt (`垂れ`, y=35..39) with soft pleats & gold Ume Kamon
    for y in range(35, 40):
        for x in range(6, 45):
            if x in (6, 44) or y == 39:
                cv.p(x, y, C("red", 0))
            elif y == 38:
                # Golden brocade hem stripe along bottom of felt drape
                cv.p(x, y, C("cha", 5) if x % 2 == 0 else C("red", 2))
            else:
                pleat = (x - 7) % 6
                if pleat == 0:
                    cv.p(x, y, C("red", 1))
                elif pleat == 1 and y <= 36:
                    cv.p(x, y, C("red", 3))
                else:
                    cv.p(x, y, C("red", 2))

    # Pure geometric 5-dot Golden Ume-bachi Kamon medallion on left front skirt (`cx=14, cy=36`)
    cv.p(14, 36, C("red", 1))
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)):
        cv.p(14 + dx, 36 + dy, C("yellow", 4) if dy <= 0 else C("cha", 6))

    # Woven round straw seat cushion (`円座`, `cx=14.5, cy=29.5`) on left half of bench
    for y in range(27, 33):
        for x in range(10, 20):
            nx = (x - 14.5) / 4.6
            ny = (y - 29.5) / 2.6
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.80:
                    cv.p(x, y, C("yellow", 0) if ny > 0.2 else C("cha", 3))
                elif d < 0.28:
                    cv.p(x, y, C("cha", 4))
                else:
                    ring = int(d * 5.0) % 2
                    cv.p(x, y, C("yellow", 4) if (ring == 0 and nx + ny < 0.2) else C("cha", 5))

    # 4) Lacquer Serving Tray with 3-Color Sanshoku Dango Skewers & Yunomi Teacups (`x=23..42, y=25..33`)
    for y in range(25, 34):
        for x in range(23, 43):
            if x in (23, 42) or y in (25, 33):
                cv.p(x, y, C("kuro", 0))
            elif x in (24, 41) or y in (26, 32):
                cv.p(x, y, C("aka", 4) if (x == 24 or y == 26) else C("aka", 2))
            else:
                # Dark glossy Ro-iro lacquer bed so Pink-White-Green dango pop unmistakably!
                cv.p(x, y, C("kuro", 1) if (x + y) % 3 == 0 else C("wood", 1))

    # Three Sanshoku Dango skewers (`三色団子`: Sakura Pink -> Rice White -> Yomogi Green + bamboo stick)
    for idx, sy in enumerate((27, 29, 31)):
        ox = idx % 2
        cv.hline(34 + ox, 35 + ox, sy, C("yellow", 4))  # Bamboo skewer tip (`串`)
        for bx, ramp_name, hi, lo in (
            (26 + ox, "pink", 5, 3),
            (29 + ox, "white", 6, 4),
            (32 + ox, "midori", 6, 4),
        ):
            cv.rect(bx, sy - 1, bx + 1, sy, C(ramp_name, lo))
            cv.p(bx, sy - 1, C(ramp_name, hi))

    # Pair of Blue-and-White Porcelain Yunomi Teacups (`湯呑み`) filled with steamed green tea
    for cx_cup, cy_cup in ((38, 27), (39, 30)):
        cv.rect(cx_cup, cy_cup, cx_cup + 2, cy_cup + 2, C("blue", 3))
        cv.hline(cx_cup, cx_cup + 2, cy_cup, C("white", 6))
        cv.p(cx_cup + 1, cy_cup, C("midori", 5))
        cv.p(cx_cup, cy_cup + 1, C("white", 5))

    # 5) Side Hinoki Tea Cabinet, Glowing Hibachi Brazier & Cast-Iron Tetsubin Kettle (`x=46..60, y=13..44`)
    # Hinoki wooden tea stand (`茶台`, 3/4 top deck y=30..35 + slatted front cabinet y=36..44)
    for y in range(30, 36):
        for x in range(46, 60):
            if x in (46, 59) or y == 30:
                cv.p(x, y, C("cedar", 0))
            elif y == 31 or x == 47:
                cv.p(x, y, C("cedar", 5))
            elif y == 35:
                cv.p(x, y, C("cedar", 2))
            else:
                cv.p(x, y, C("cedar", 4) if (x + y) % 4 != 0 else C("cedar", 3))

    for y in range(36, 45):
        for x in range(46, 60):
            if x in (46, 59) or y == 44:
                cv.p(x, y, C("cedar", 0))
            elif x in (47, 58) or y == 36:
                cv.p(x, y, C("cedar", 3) if x == 47 else C("cedar", 2))
            elif 38 <= y <= 42 and 49 <= x <= 56:
                # Open lower shelf holding stacked white tea bowls & red Natsume tea caddy
                cv.p(x, y, C("darkwood", 0))
            else:
                cv.p(x, y, C("cedar", 2) if x % 2 == 0 else C("cedar", 1))

    # Stacked porcelain bowls (`x=49..52, y=40..42`) + vermilion Natsume tea caddy (`x=54..56, y=39..42`)
    for by, bc in ((40, C("white", 6)), (41, C("white", 4))):
        cv.hline(49, 52, by, bc)
    cv.hline(50, 51, 42, C("white", 2))
    cv.rect(54, 39, 56, 42, C("red", 3))
    cv.hline(54, 56, 39, C("cha", 6))
    cv.p(54, 40, C("red", 4))
    # Glazed Terracotta Hibachi Charcoal Brazier (`火鉢`, `cx=53.0, cy=28.5`)
    for y in range(25, 34):
        for x in range(47, 59):
            nx, ny = (x - 53.0) / 5.6, (y - 29.0) / 4.2
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.82:
                    cv.p(x, y, C("aka", 0))
                elif y <= 27 and abs(nx) < 0.72:
                    if abs(nx) < 0.42 and y == 27:
                        cv.p(x, y, C("yellow", 5) if x % 2 == 0 else C("orange", 5))
                    else:
                        cv.p(x, y, C("orange", 3) if (x + y) % 2 == 0 else C("straw", 2))
                else:
                    shade = 5 if (nx < -0.25 and ny < 0.1) else (4 if nx < 0.15 else (3 if nx < 0.5 else 1))
                    cv.p(x, y, C("aka", shade))
    # Hobnail Cast-Iron Tetsubin Kettle (`南部鉄瓶`, `cx=53.0, cy=23.5`) on iron Gotoku trivet
    for y in range(20, 27):
        for x in range(49, 58):
            nx, ny = (x - 53.0) / 4.3, (y - 23.5) / 3.2
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.80:
                    cv.p(x, y, C("kuro", 0))
                elif (x + y) % 2 == 0 and nx < 0.35:
                    # Arare hobnail iron texture glints
                    cv.p(x, y, C("steel", 4) if (nx < -0.2 and ny < 0) else C("steel", 2))
                else:
                    cv.p(x, y, C("steel", 1) if nx < 0.3 else C("kuro", 1))

    # Tetsubin bronze lid (`銅蓋`), knob, pouring spout, arched iron handle & visible steam wisps
    cv.hline(51, 55, 20, C("cha", 5))
    cv.p(53, 19, C("orange", 5))
    cv.p(48, 22, C("steel", 3))
    cv.p(47, 21, C("kuro", 0))
    cv.p(48, 23, C("kuro", 0))
    cv.hline(51, 55, 16, C("kuro", 1))
    cv.vline(50, 17, 20, C("kuro", 1))
    cv.vline(56, 17, 20, C("kuro", 0))
    cv.p(52, 16, C("steel", 4))
    for sx, sy in ((46, 19), (45, 17), (46, 15), (45, 13)):
        cv.p(sx, sy, C("coolwhite", 4))
        cv.p(sx + 1, sy, C("coolwhite", 2))

    # 6) Tall Nodategasa / Janome Red Wagasa Parasol (`野点傘`, pole at `x=20..21`, canopy `y=2..21`)
    for y in range(18, 39):
        cv.p(20, y, C("darkwood", 2) if y % 4 != 0 else C("cha", 5))
        cv.p(21, y, C("darkwood", 0))
    # Pole cast shadow subtle line across crimson bench top
    cv.line(22, 26, 25, 29, C("red", 1))

    # 3/4 Octagonal/Ribbed Red-and-White Janome Wagasa Canopy (`cx=20.5, cy=11.5, rx=17.5, ry=9.2`)
    cx_u, cy_u, rx_u, ry_u = 20.5, 11.5, 17.5, 9.2
    apex_x, apex_y = 20.5, 8.5
    for y in range(2, 22):
        for x in range(2, 39):
            nx = (x - cx_u) / rx_u
            ny = (y - cy_u) / ry_u
            # Scalloped front/lower edge ripple between bamboo ribs
            ang = math.atan2(y - apex_y, x - apex_x)
            rib_wave = 0.035 * math.cos(ang * 12.0)
            d = math.hypot(nx, ny)
            if d > 1.0 + rib_wave:
                continue
            # Distance from the raised 3/4 central hub `(20.5, 8.5)` for concentric Janome bullseye rings
            dh = math.hypot((x - apex_x) / rx_u, (y - apex_y) / ry_u)
            # Check proximity to one of 12 radial bamboo ribs
            rib_phase = abs(((ang / math.pi) * 6.0) - round((ang / math.pi) * 6.0))
            is_rib = rib_phase < 0.085 and dh > 0.14
            nw_lit = (nx * 0.7 + ny * 0.7) < -0.08

            if d > 0.91 + rib_wave:
                # Outer dark oiled-paper contour + protruding bamboo rib tips
                cv.p(x, y, C("darkwood", 0) if is_rib else C("red", 0))
            elif dh < 0.13:
                # Black-lacquer & gilded brass umbrella hub (`ろくろ`)
                cv.p(x, y, C("orange", 5) if dh < 0.06 else C("kuro", 1))
            elif 0.40 <= dh <= 0.56:
                # Classic crisp white Janome (`蛇の目`) concentric ring!
                if is_rib:
                    cv.p(x, y, C("cream", 3) if not nw_lit else C("white", 4))
                else:
                    cv.p(x, y, C("white", 6) if nw_lit else (C("white", 5) if nx < 0.35 else C("white", 3)))
            else:
                # Deep Edo vermilion-crimson oiled washi canopy
                if is_rib:
                    cv.p(x, y, C("red", 4) if nw_lit else C("red", 1))
                elif nw_lit:
                    cv.p(x, y, C("red", 4) if dh < 0.72 else C("red", 3))
                elif nx > 0.38 or ny > 0.55:
                    cv.p(x, y, C("red", 1) if dh > 0.68 else C("red", 2))
                else:
                    cv.p(x, y, C("red", 3) if (x + y) % 5 != 0 else C("red", 2))

    # Gilded top finial cap (`傘頭`, `x=20..21, y=6..8`)
    cv.hline(20, 21, 6, C("yellow", 5))
    cv.hline(20, 21, 7, C("orange", 4))

    return cv.to_image()


# ===========================================================================
# 2. se-f18-prop-stone-toro-lantern-pair.png (4x3 = 64x48px)
# ===========================================================================
def build_stone_toro_lantern_pair() -> Image.Image:
    cv = Canvas(64, 48)

    # 1) Grounded 2-tone cool slate shadow linking both Kasuga Toro & center Tsukubai garden
    cv.poly([(3, 36), (60, 36), (62, 40), (61, 46), (3, 46), (2, 40)], C("kuro", 2))
    cv.poly([(5, 37), (58, 37), (60, 40), (59, 45), (5, 45), (4, 40)], C("kuro", 1))

    # 2) Low Garden Stepping Stones & Velvety Moss Cushion Bed (`飛石·苔庭`, `x=18..46, y=36..45`)
    for cx_m, cy_m, rx_m, ry_m in ((23.0, 41.5, 6.5, 3.0), (32.0, 42.0, 8.5, 3.2), (40.5, 41.5, 6.0, 2.8)):
        for y in range(int(cy_m - ry_m - 1), int(cy_m + ry_m + 2)):
            for x in range(int(cx_m - rx_m - 1), int(cx_m + rx_m + 2)):
                d = math.hypot((x - cx_m) / rx_m, (y - cy_m) / ry_m)
                if d <= 1.0:
                    if d > 0.82:
                        cv.p(x, y, C("moss", 0))
                    else:
                        n = hnoise(x // 2, y // 2, 19)
                        shade = 4 if (y < cy_m and n > 140) else (3 if n > 75 else 2)
                        cv.p(x, y, C("moss", shade))

    # Small river cobbles (`ごろた石`) tucked around the Tsukubai basin
    for gx, gy, gr in ((22, 43, 1.8), (26, 44, 1.6), (37, 44, 1.9), (41, 43, 1.6)):
        cv.disc(gx, gy, gr, C("flagstone", 1))
        cv.p(gx, gy - 1, C("flagstone", 4))
        cv.p(gx - 1, gy, C("flagstone", 3))

    # Clustered shade fern tuft (`羊歯`) rooted directly behind the Tsukubai (`x=22..27, y=29..34`)
    cv.poly([(22, 31), (25, 28), (28, 31), (27, 34), (23, 34)], C("foliage", 1))
    for fx, fy, fc in ((23, 31, 4), (24, 30, 5), (25, 29, 4), (26, 30, 3), (24, 32, 3), (26, 32, 2)):
        cv.p(fx, fy, C("foliage", fc))

    # 3) Center Carved Boulder Tsukubai Water Basin (`蹲踞`) & Bamboo Shishi-Odoshi (`x=23..41, y=16..43`)
    # Natural rough-hewn granite water basin (`cx=30.0, cy=36.5, rx=6.5, ry=5.0`)
    for y in range(31, 43):
        for x in range(23, 38):
            nx = (x - 30.0) / 6.8
            ny = (y - 36.8) / 5.2
            d = math.hypot(nx, ny)
            if d > 1.0:
                continue
            # Sunken 3/4 oval water mirror on the top plane (`cy=34.5, rx=4.2, ry=2.3`)
            wd = math.hypot((x - 30.0) / 4.2, (y - 34.5) / 2.3)
            if wd <= 1.0:
                if wd > 0.78:
                    cv.p(x, y, C("teal", 1))
                elif 0.42 <= wd <= 0.60 and y <= 35:
                    # Concentric white/cyan water ripple ring!
                    cv.p(x, y, C("white", 6) if x <= 30 else C("glass", 5))
                else:
                    cv.p(x, y, C("glass", 4) if (x + y) % 2 == 0 else C("teal", 3))
            elif d > 0.84:
                cv.p(x, y, C("stone", 0))
            else:
                # Mossy rough-chiseled boulder exterior
                n = hnoise(x, y, 33)
                if y >= 38 and n > 165:
                    cv.p(x, y, C("moss", 3) if y < 40 else C("moss", 2))
                elif y <= 33 or nx < -0.25:
                    cv.p(x, y, C("stone", 4) if n > 90 else C("stone", 3))
                else:
                    cv.p(x, y, C("stone", 2) if n > 80 else C("stone", 1))

    # Hinoki bamboo water ladle (`柄杓` *hishaku*) resting across the back lip of the Tsukubai
    cv.hline(24, 33, 32, C("cedar", 5))
    cv.hline(24, 26, 31, C("cedar", 6))
    cv.p(25, 32, C("cedar", 3))

    # Tall upright Moso bamboo water-spout post (`筧` *kakehi*, `x=36..38, y=16..36`)
    for y in range(16, 37):
        is_node = y in (19, 24, 29, 34)
        cv.p(36, y, C("midori", 6) if not is_node else C("yellow", 4))
        cv.p(37, y, C("midori", 4) if not is_node else C("midori", 5))
        cv.p(38, y, C("midori", 1))
    # Cap & horizontal bamboo spout pipe (`x=31..37, y=20..21`) bound with black Shuro palm cord
    cv.hline(36, 38, 16, C("yellow", 4))
    cv.hline(31, 36, 20, C("midori", 5))
    cv.hline(31, 36, 21, C("midori", 2))
    cv.rect(35, 19, 38, 21, C("kuro", 0))
    cv.p(36, 20, C("kuro", 2))

    # Sparkling vertical water stream (`水筋`, `x=31, y=22..27`) splashing into rocker mouth
    for wy in range(22, 28):
        cv.p(31, wy, C("white", 6) if wy % 2 == 0 else C("glass", 5))
    cv.p(30, 26, C("glass", 6))

    # Shishi-Odoshi (`鹿威し`) pivot uprights (`x=33..34, y=26..37`) + wet knock-stone (`x=38..41, y=35..38`)
    cv.disc(39.5, 36.5, 2.0, C("stone", 1))
    cv.p(39, 35, C("stone", 4))
    for y in range(26, 38):
        cv.p(33, y, C("midori", 4))
        cv.p(34, y, C("midori", 1))
    #Diagonal hollow green bamboo rocker tube (`(29, 26)` -> `(39, 32)`)
    for step in range(11):
        rx_b = 29 + step
        ry_b = 26 + (step * 6) // 10
        cv.p(rx_b, ry_b - 1, C("midori", 6) if step < 8 else C("midori", 5))
        cv.p(rx_b, ry_b, C("midori", 4))
        cv.p(rx_b, ry_b + 1, C("midori", 1))
    # Bevel-cut open bamboo mouth (`x=28..30, y=25..27`) & black palm-twine pivot knot `(33, 29)`
    cv.p(28, 26, C("yellow", 5))
    cv.p(29, 26, C("teal", 4))
    cv.rect(33, 28, 34, 29, C("kuro", 0))

    # 4) Parametric Sculpted Ishigaki Granite Kasuga Toro Lantern (`春日石灯籠`)
    def draw_kasuga_toro(cx: int, moss_side: int, seed: int) -> None:
        # A) Kiso (`基礎` Carved Hexagonal Plinth Base, `y=36..44`, width `17px`)
        for y in range(36, 45):
            hw = 6 if y <= 37 else (7 if y <= 40 else 8)
            for x in range(cx - hw, cx + hw + 1):
                if x in (cx - hw, cx + hw) or y == 44:
                    cv.p(x, y, C("stone", 0))
                elif y == 36:
                    cv.p(x, y, C("stone", 5) if x <= cx else C("stone", 4))
                elif y == 37:
                    cv.p(x, y, C("stone", 4) if x < cx + 2 else C("stone", 3))
                elif y == 39:
                    # Carved inverted-lotus waist (`反花`)
                    cv.p(x, y, C("stone", 4) if (x - cx) % 2 == 0 else C("stone", 2))
                else:
                    n = hnoise(x, y, seed)
                    if y >= 41 and (x - cx) * moss_side >= 1 and n > 115:
                        cv.p(x, y, C("moss", 3) if y == 41 else C("moss", 2))
                    else:
                        cv.p(x, y, C("stone", 3) if x < cx else (C("stone", 2) if x < cx + 4 else C("stone", 1)))

        # B) Sao (`竿` Cylindrical Granite Pillar Shaft with central nodal ring, `y=24..36`)
        for y in range(24, 37):
            is_ring = y in (30, 31)
            hw = 4 if is_ring else 3
            for x in range(cx - hw, cx + hw + 1):
                dx = x - cx
                if dx in (-hw, hw):
                    cv.p(x, y, C("stone", 0))
                elif y <= 25:
                    # Warm downward shadow/amber under Chudai platform
                    cv.p(x, y, C("stone", 1) if dx >= 0 else C("stone", 2))
                elif is_ring and y == 30:
                    cv.p(x, y, C("stone", 5) if dx <= 0 else C("stone", 3))
                else:
                    shade = 5 if dx == -hw + 1 else (4 if dx <= 0 else (3 if dx == 1 else 2))
                    cv.p(x, y, C("stone", shade))

        # C) Chudai (`中台` Flared Lotus Middle Platform catching warm amber light, `y=19..24`)
        for y in range(19, 25):
            hw = 7 if y <= 21 else (6 if y == 22 else 5)
            for x in range(cx - hw, cx + hw + 1):
                dx = x - cx
                if dx in (-hw, hw) or y == 24:
                    cv.p(x, y, C("stone", 0))
                elif y == 19:
                    # Top ledge bathed in warm amber spill from the Hibukuro firebox!
                    if abs(dx) <= 4:
                        cv.p(x, y, C("cha", 6) if abs(dx) <= 2 else C("cha", 5))
                    else:
                        cv.p(x, y, C("stone", 5) if dx < 0 else C("stone", 3))
                elif y == 20:
                    cv.p(x, y, C("stone", 5) if dx < 0 else C("stone", 3))
                elif y == 22 and (x - cx) % 2 == 0:
                    # Carved lotus petals around underside of Chudai
                    cv.p(x, y, C("stone", 4) if dx < 0 else C("stone", 2))
                else:
                    cv.p(x, y, C("stone", 2) if dx < 2 else C("stone", 1))

        # D) Hibukuro (`火袋` Hexagonal Lattice Firebox Glowing Warm Amber, `y=12..18`)
        for y in range(12, 19):
            for x in range(cx - 5, cx + 6):
                dx = x - cx
                # Carved granite corner mullions (`x = cx-5, cx-2, cx+2, cx+5`)
                if dx in (-5, 5):
                    cv.p(x, y, C("stone", 0))
                elif dx in (-2, 2):
                    cv.p(x, y, C("stone", 2) if dx == -2 else C("stone", 1))
                elif y == 12:
                    cv.p(x, y, C("stone", 1))
                else:
                    # Radiant warm oil-wick & washi window glow (`white[6]` -> `yellow[5]` -> `orange[5..3]`)
                    dist_flame = abs(dx) + abs(y - 15.5)
                    if dist_flame <= 1.2:
                        cv.p(x, y, C("white", 6))
                    elif dist_flame <= 2.4:
                        cv.p(x, y, C("yellow", 5))
                    elif dist_flame <= 3.8:
                        cv.p(x, y, C("orange", 5))
                    else:
                        cv.p(x, y, C("orange", 4) if y >= 15 else C("orange", 3))

        # Subtle lattice cross-bar on the front firebox pane (`y=15` side panes)
        cv.p(cx - 4, 15, C("orange", 2))
        cv.p(cx - 3, 15, C("orange", 3))
        cv.p(cx + 3, 15, C("orange", 3))
        cv.p(cx + 4, 15, C("orange", 2))

        # E) Kasa (`笠` Sweeping Hexagonal Granite Umbrella Roof + Warabite Corner Scrolls + Moss, `y=5..12`)
        for y in range(5, 13):
            t = (y - 5) / 7.0
            hw = int(round(2 + t * 7.2))
            for x in range(cx - hw, cx + hw + 1):
                dx = x - cx
                if y == 12:
                    # Eave soffit catching warm upward lantern glow near center
                    cv.p(x, y, C("cha", 4) if abs(dx) <= 3 else C("stone", 0))
                    continue
                if dx in (-hw, hw):
                    cv.p(x, y, C("stone", 0))
                    continue
                # 6-faceted 3/4 pyramid roof shading + radial hip ribs (`降り棟`)
                is_hip = abs(abs(dx) - int(round(t * 4.2))) == 0 and y >= 7
                n = hnoise(x, y, seed + 50)
                # Clustered moss cushion (`苔`) clinging to damp roof slope!
                if 7 <= y <= 10 and (dx * moss_side >= 0) and n > 120:
                    cv.p(x, y, C("moss", 4) if (dx <= 0 and y <= 8) else (C("moss", 3) if n > 175 else C("moss", 2)))
                elif is_hip:
                    cv.p(x, y, C("stone", 5) if dx <= 0 else C("stone", 3))
                elif dx < -1:
                    cv.p(x, y, C("stone", 5) if y <= 8 else C("stone", 4))
                elif dx <= 2:
                    cv.p(x, y, C("stone", 4) if y <= 9 else C("stone", 3))
                else:
                    cv.p(x, y, C("stone", 2) if y <= 9 else C("stone", 1))

        # Upturned Warabite (`蕨手`) corner roof scrolls at `(cx-9, 9..11)` and `(cx+9, 9..11)`
        for sx_dir, s_hi, s_mid in ((-1, C("stone", 5), C("stone", 3)), (1, C("stone", 3), C("stone", 2))):
            wx = cx + sx_dir * 9
            cv.p(wx, 9, s_hi)
            cv.p(wx, 10, s_mid)
            cv.p(wx + sx_dir, 10, C("stone", 0))
            cv.p(wx, 11, C("stone", 0))

        # F) Hoju (`宝珠` Sacred Onion-Bud Jewel Finial & Ukebana Lotus Base, `y=1..5`)
        cv.hline(cx - 2, cx + 2, 5, C("stone", 2))
        cv.p(cx - 1, 5, C("stone", 4))
        cv.hline(cx - 1, cx + 1, 4, C("stone", 3))
        cv.hline(cx - 1, cx + 1, 3, C("stone", 5))
        cv.p(cx + 1, 3, C("stone", 2))
        cv.p(cx, 2, C("stone", 6))
        cv.p(cx - 1, 2, C("stone", 4))
        cv.p(cx + 1, 2, C("stone", 0))
        cv.p(cx, 1, C("stone", 0))

    # Left & Right Kasuga Toro flanking the bamboo Shishi-odoshi water garden
    draw_kasuga_toro(12, moss_side=-1, seed=101)
    draw_kasuga_toro(51, moss_side=1, seed=202)

    return cv.to_image()


# ===========================================================================
# 3. se-f18-prop-kosatsuba-edict-board.png (4x3 = 64x48px)
# ===========================================================================
def build_kosatsuba_edict_board() -> Image.Image:
    cv = Canvas(64, 48)

    # 1) Grounded 2-tone cool slate shadow under Ishigaki plinth & overhanging Kawara eaves
    cv.poly([(3, 36), (60, 36), (62, 41), (61, 47), (3, 47), (2, 41)], C("kuro", 2))
    cv.poly([(5, 37), (58, 37), (60, 41), (59, 46), (5, 46), (4, 41)], C("kuro", 1))

    # 2) Battered Ishigaki Granite Stone Plinth (`石垣基壇`, 3/4 top terrace y=31..35 + battered wall y=36..44)
    for y in range(31, 36):
        inset = 35 - y
        x0, x1 = 6 + inset, 57 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 31:
                cv.p(x, y, C("stone", 0))
            elif y == 32:
                cv.p(x, y, C("stone", 5) if (x + y) % 4 != 0 else C("stone", 4))
            else:
                # Packed gravel & Mikage flagstone deck top
                cv.p(x, y, C("flagstone", 4) if (x + y * 3) % 5 != 0 else C("flagstone", 3))

    # Battered polygonal Ishigaki stonework (`x=5..58, y=36..44`) with Sangi-zumi corner quoins
    for y in range(36, 45):
        batter = (y - 36) // 4
        x0, x1 = 6 - batter, 57 + batter
        course = (y - 36) // 3
        cy_mod = (y - 36) % 3
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 44:
                cv.p(x, y, C("stone", 0))
                continue
            # Sangi-zumi (`算木積み`) alternating long/short corner stones on left & right quoins
            quoin_w_l = 6 if course % 2 == 0 else 4
            quoin_w_r = 4 if course % 2 == 0 else 6
            is_joint_h = cy_mod == 0 and y > 36
            is_quoin_joint = (x == x0 + quoin_w_l) or (x == x1 - quoin_w_r)
            in_interior = (x0 + quoin_w_l < x < x1 - quoin_w_r)
            is_vert_joint = in_interior and ((x + course * 5) % 9 == 0)

            if is_joint_h or is_quoin_joint or is_vert_joint:
                cv.p(x, y, C("stone", 1) if y < 42 else C("stone", 0))
            elif y >= 42 and (x < x0 + 5 or x > x1 - 5) and hnoise(x, y, 88) > 150:
                cv.p(x, y, C("moss", 2))
            else:
                n = hnoise(x // 2, course, 41)
                if cy_mod == 1 and x < 42:
                    cv.p(x, y, C("stone", 4) if n > 90 else C("stone", 3))
                else:
                    cv.p(x, y, C("stone", 3) if (x < 34 and n > 80) else C("stone", 2))

    # 3) Main Hinoki Timber Pavilion Frame (`檜柱·貫`) & Recessed Dark Wood Backing (`x=11..52, y=16..35`)
    # Shaded interior space behind the edict plaques
    cv.rect(15, 17, 48, 32, C("darkwood", 1))
    # Horizontal hinoki tie-beams (`貫`, `y=20..21` and `y=29..30`) supporting the plaques
    for by in (20, 29):
        cv.hline(14, 49, by, C("cedar", 3))
        cv.hline(14, 49, by + 1, C("cedar", 1))

    # Stout left & right Hinoki cypress pillars (`x=11..14` and `x=49..52`, `y=16..35`)
    for px0 in (11, 49):
        for y in range(16, 36):
            if y >= 33:
                # Forged black-iron Ne-maki base collar (`根巻金具`) + brass rivets
                cv.p(px0, y, C("kuro", 0))
                cv.p(px0 + 1, y, C("kuro", 3) if y != 34 else C("cha", 6))
                cv.p(px0 + 2, y, C("kuro", 2))
                cv.p(px0 + 3, y, C("kuro", 0))
            elif y <= 17:
                # Deep eave shadow under Kawara roof
                cv.hline(px0, px0 + 3, y, C("wood", 1))
            else:
                cv.p(px0, y, C("cedar", 1))
                cv.p(px0 + 1, y, C("cedar", 5))
                cv.p(px0 + 2, y, C("cedar", 4) if y % 5 != 0 else C("cedar", 3))
                cv.p(px0 + 3, y, C("cedar", 1))

    # Slanted 3/4 protective wooden Kosatsu backing ledge (`雨除け板`, `x=15..48, y=31..32`)
    cv.hline(15, 48, 31, C("cedar", 4))
    cv.hline(15, 48, 32, C("wood", 1))

    # 4) Five Pentagon-Topped Hinoki Edict Plaques (`五枚の高札`, ZERO TEXT — Kamon & Seal Icons Only!)
    # Helper draws a pointed-gable (`圭頭`) cypress plaque with copper/gilded cap, geometric Kamon & red seal
    plaque_specs = [
        (16, 21, 19, 30, "copper", "diamond_navy"),
        (23, 28, 18, 30, "iron", "crimson_ring"),
        (29, 35, 17, 30, "gold", "gold_aoi"),
        (36, 41, 18, 30, "iron", "coin_medallion"),
        (42, 47, 19, 30, "copper", "plum_dots"),
    ]
    for x0, x1, y_top, y_bot, cap_metal, motif in plaque_specs:
        cx_p = (x0 + x1) // 2
        # Fill pentagon-peaked hinoki board + dark shadow gap on right/bottom
        for y in range(y_top, y_bot + 1):
            row_inset = max(0, (y_top + 2) - y)
            rx0, rx1 = x0 + row_inset, x1 - row_inset
            for x in range(rx0, rx1 + 1):
                if y <= y_top + 1:
                    # Metal protective gable cap (`銅板/金銅金具`) on pentagon peak
                    if cap_metal == "gold":
                        cv.p(x, y, C("yellow", 5) if x <= cx_p else C("cha", 6))
                    elif cap_metal == "copper":
                        cv.p(x, y, C("aka", 5) if x <= cx_p else C("aka", 3))
                    else:
                        cv.p(x, y, C("ibushi", 5) if x <= cx_p else C("ibushi", 2))
                elif x == rx1 or y == y_bot:
                    cv.p(x, y, C("cedar", 2))
                elif x == rx0:
                    cv.p(x, y, C("cedar", 6))
                else:
                    cv.p(x, y, C("cedar", 5) if (x + y) % 4 != 0 else C("cedar", 6))

        # Pure Geometric Clan Kamon Emblem in upper plaque center (ZERO script/strokes!)
        ky = y_top + 4
        if motif == "gold_aoi":
            # Grand central Shogunate/Magistrate circular gold emblem (`3x3` symmetric disc)
            cv.rect(cx_p - 1, ky - 1, cx_p + 1, ky + 1, C("kuro", 1))
            cv.p(cx_p, ky - 1, C("yellow", 5))
            cv.p(cx_p - 1, ky, C("yellow", 5))
            cv.p(cx_p + 1, ky, C("orange", 5))
            cv.p(cx_p, ky + 1, C("orange", 5))
            cv.p(cx_p, ky, C("cha", 6))
        elif motif == "diamond_navy":
            # Symmetric Indigo Takeda-diamond crest
            cv.p(cx_p, ky - 1, C("navy", 2))
            cv.hline(cx_p - 1, cx_p + 1, ky, C("navy", 1))
            cv.p(cx_p, ky, C("yellow", 5))
            cv.p(cx_p, ky + 1, C("navy", 2))
        elif motif == "crimson_ring":
            # Symmetric Crimson Sun-Disc Kamon (`日の丸紋`)
            cv.rect(cx_p - 1, ky - 1, cx_p + 1, ky + 1, C("red", 3))
            cv.p(cx_p - 1, ky - 1, C("red", 4))
            cv.p(cx_p, ky, C("white", 6))
        elif motif == "coin_medallion":
            # Round Golden Coin Emblem with square center dot
            cv.rect(cx_p - 1, ky - 1, cx_p + 1, ky + 1, C("cha", 6))
            cv.p(cx_p - 1, ky - 1, C("yellow", 5))
            cv.p(cx_p, ky, C("cedar", 2))
        else:
            # Symmetric 4-petal Indigo/Gold Blossom Dot
            cv.p(cx_p, ky - 1, C("navy", 2))
            cv.p(cx_p - 1, ky, C("navy", 2))
            cv.p(cx_p + 1, ky, C("navy", 2))
            cv.p(cx_p, ky + 1, C("navy", 2))
            cv.p(cx_p, ky, C("orange", 5))

        # Clean horizontal ornamental brass bar + circular vermilion Hanko seal dot (`朱印`) at bottom
        cv.hline(x0 + 1, x1 - 2, y_bot - 4, C("cha", 5))
        cv.p(x1 - 2, y_bot - 2, C("red", 3))
        cv.p(x1 - 3, y_bot - 2, C("red", 4))

    # 5) Front Komayose Black-Capped Wooden Palisade Fence (`木柵`, `x=8..55, y=34..43`)
    # Top black-lacquered Kasagi cap rail (`笠木`, `y=34..35`) & lower Nuki rail (`y=40`)
    cv.hline(8, 55, 34, C("kuro", 4))
    cv.hline(8, 55, 35, C("kuro", 1))
    cv.hline(9, 54, 40, C("wood", 2))
    # Rhythmic vertical pickets every 4px allowing carved Ishigaki stone behind to show through!
    for fx in range(9, 56, 4):
        is_post = fx in (9, 25, 37, 53)
        cv.p(fx, 33, C("kuro", 2) if is_post else C("cedar", 4))
        for fy in range(36, 44):
            cv.p(fx, fy, C("kuro", 1) if is_post else C("cedar", 4))
            if fx + 1 <= 55:
                cv.p(fx + 1, fy, C("kuro", 0) if is_post else C("cedar", 2))

    # 6) Wide 3/4 Smoked Ibushi-Kawara Tiled Gable Roof (`本瓦葺切妻屋根`, `x=3..60, y=1..17`)
    # Main horizontal ridge beam (`大棟`, `x=7..56, y=3..5`) stacked in silver-grey Ibushi courses
    cv.hline(7, 56, 3, C("ibushi", 7))
    cv.hline(7, 56, 4, C("ibushi", 4))
    cv.hline(7, 56, 5, C("kawara", 1))

    # Sculpted Onigawara (`鬼瓦` ridge-end finials with golden roundel crests) at `x=5..8` & `x=55..58`
    for ox in (6, 56):
        cv.rect(ox - 1, 2, ox + 1, 5, C("ibushi", 2))
        cv.hline(ox - 1, ox + 1, 1, C("ibushi", 5))
        cv.p(ox, 1, C("ibushi", 7))
        cv.p(ox, 3, C("yellow", 5))
        cv.p(ox + 1, 4, C("ibushi", 0))

    # Sloping 3/4 Hongawara roof pitch (`y=6..14`, alternating convex Marugawara ribs & concave troughs)
    for y in range(6, 15):
        spread = (y - 6) // 3
        x0, x1 = 5 - spread, 58 + spread
        is_course_step = (y - 6) % 3 == 2
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                # Bargeboard / Kugakawara gable verge trim (`袖瓦`)
                cv.p(x, y, C("kawara", 0))
                continue
            if x in (x0 + 1, x1 - 1):
                cv.p(x, y, C("ibushi", 5) if x == x0 + 1 else C("ibushi", 3))
                continue
            rib_mod = (x - 6) % 4
            nw_sun = x < 34
            if rib_mod == 0:
                # Convex round Marugawara ridge (`丸瓦`)
                cv.p(x, y, C("ibushi", 6) if nw_sun else C("ibushi", 5))
            elif rib_mod == 1:
                cv.p(x, y, C("ibushi", 3) if not is_course_step else C("kawara", 1))
            elif rib_mod == 2:
                # Concave pan tile (`平瓦`) trough
                cv.p(x, y, C("kawara", 1) if is_course_step else (C("ibushi", 2) if nw_sun else C("kawara", 2)))
            else:
                cv.p(x, y, C("kawara", 2) if not is_course_step else C("kawara", 0))

    # Crisp front eave row of circular Nokimarugawara end-tiles (`軒丸瓦`, `y=15..16`) + hinoki rafter tails
    for x in range(3, 61):
        if x in (3, 60):
            # Upturned bronze eave corner caps
            cv.p(x, 14, C("cha", 6))
            cv.p(x, 15, C("cha", 4))
            cv.p(x, 16, C("kawara", 0))
        elif (x - 6) % 4 == 0:
            cv.p(x, 15, C("ibushi", 7))
            cv.p(x + 1 if x < 59 else x, 15, C("ibushi", 4))
            cv.p(x, 16, C("kawara", 0))
        else:
            cv.p(x, 15, C("kawara", 2))
            cv.p(x, 16, C("kawara", 0))

    # Warm hinoki rafter tails (`垂木`) peeking beneath the dark eave shadow at `y=17`
    for rx in range(8, 57, 4):
        cv.p(rx, 17, C("cedar", 4))
        cv.p(rx + 1, 17, C("kuro", 0))

    return cv.to_image()


# ===========================================================================
# 4. se-f18-prop-sake-kagamibiraki-barrels.png (4x2 = 64x32px)
# ===========================================================================
def build_sake_kagamibiraki_barrels() -> Image.Image:
    cv = Canvas(64, 32)

    # 1) Grounded 2-tone slate contact shadow under pyramid skid, open cask & stacked Masu cups
    cv.poly([(3, 24), (60, 24), (62, 27), (61, 31), (4, 31), (2, 27)], C("kuro", 2))
    cv.poly([(5, 25), (58, 25), (60, 27), (59, 30), (6, 30), (4, 27)], C("kuro", 1))

    # 2) Festive Crimson-Draped Timber Display Skid (`飾り台座`, `x=5..43, y=25..30`) under 3-barrel stack
    for y in range(25, 31):
        for x in range(5, 44):
            if x in (5, 43) or y == 30:
                cv.p(x, y, C("wood", 0))
            elif y == 25:
                cv.p(x, y, C("red", 4) if x < 28 else C("red", 3))
            elif y in (26, 27):
                # Crimson Mouzen runner draped over timber stand with golden corner studs
                if x in (7, 41) and y == 26:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("red", 2) if (x + y) % 3 != 0 else C("red", 1))
            else:
                # Stout cedar skid feet at left, center, right; recessed shadow between
                if x in range(7, 13) or x in range(22, 27) or x in range(36, 42):
                    cv.p(x, y, C("wood", 3) if y == 28 else C("wood", 1))
                else:
                    cv.p(x, y, C("kuro", 0))

    # 3) Reusable Straw-Wrapped Komodaru Sake Cask Builder (`菰樽`, ZERO TEXT — Pure Kamon Crests!)
    def draw_komodaru(cx: int, top_y: int, rx: int, h_body: int, crest: str, bow: bool) -> None:
        bot_y = top_y + h_body
        # A) Cylindrical Woven Straw Komo Body (`菰`, `y = top_y + 3 .. bot_y`)
        for y in range(top_y + 3, bot_y + 1):
            t_v = (y - (top_y + 3)) / max(1.0, (h_body - 3))
            barrel_bulge = 1 if 0.25 <= t_v <= 0.78 else 0
            hw = rx + barrel_bulge
            for x in range(cx - hw, cx + hw + 1):
                dx = x - cx
                nx = dx / max(1.0, hw)
                if dx in (-hw, hw) or y == bot_y:
                    cv.p(x, y, C("wood", 0) if nx > 0 else C("yellow", 0))
                    continue

                # Black-and-tan horizontal braided rope bands (`横縄`) near top & bottom
                is_rope_band = y in (top_y + 5, bot_y - 2)
                # Vertical black palm/straw binding straps (`縦縄`) at `dx in (-hw+3, -2, 2, hw-3)`
                is_vert_cord = abs(dx) in (hw - 2, 4)

                # Central white diamond/square ceremonial cloth panel (`印菰`)
                in_label = (top_y + 7 <= y <= bot_y - 2) and (abs(dx) <= 4)

                if in_label:
                    if abs(dx) == 4 or y in (top_y + 7, bot_y - 2):
                        # Festive vermilion-red border around white medallion panel
                        cv.p(x, y, C("red", 3) if nx <= 0 else C("red", 2))
                    else:
                        cv.p(x, y, C("white", 6) if nx < 0.2 else C("white", 4))
                elif is_rope_band:
                    cv.p(x, y, C("kuro", 1) if (x % 2 == 0) else C("cha", 5))
                elif is_vert_cord:
                    cv.p(x, y, C("kuro", 1) if y % 2 == 0 else C("kuro", 2))
                else:
                    # Cylindrical woven golden-straw texture (`yellow[1..4]` + `cha[4..6]`)
                    weave = (x + y) % 2 == 0
                    if nx < -0.35:
                        cv.p(x, y, C("yellow", 4) if weave else C("cha", 6))
                    elif nx < 0.25:
                        cv.p(x, y, C("yellow", 3) if weave else C("cha", 5))
                    elif nx < 0.65:
                        cv.p(x, y, C("yellow", 2) if weave else C("cha", 4))
                    else:
                        cv.p(x, y, C("yellow", 1))

        # B) Strict 3/4 Circular Straw-Bound Top Rim & Recessed Hinoki Kagami Lid (`鏡板`)
        cy_top = top_y + 2.8
        for y in range(top_y, top_y + 6):
            for x in range(cx - rx - 1, cx + rx + 2):
                nx = (x - cx) / (rx + 0.5)
                ny = (y - cy_top) / 2.8
                d = math.hypot(nx, ny)
                if d > 1.0:
                    continue
                if d > 0.76:
                    if ny > 0.35:
                        cv.p(x, y, C("cha", 3) if (x + y) % 2 == 0 else C("yellow", 2))
                    else:
                        cv.p(x, y, C("yellow", 5) if (x + y) % 2 == 0 else C("cha", 6))
                else:
                    if y == int(cy_top):
                        cv.p(x, y, C("cedar", 3))
                    else:
                        cv.p(x, y, C("cedar", 6) if nx < 0.15 else C("cedar", 5))
        cv.p(cx + 2, int(cy_top) - 1, C("wood", 2))

        # C) Pure Geometric Sengoku/Edo Kamon Crest inside the white label (ZERO text!)
        ly = top_y + 10
        if crest == "gold_sunburst":
            cv.rect(cx - 2, ly - 1, cx + 2, ly + 1, C("navy", 1))
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.p(cx + dx, ly + dy, C("yellow", 5) if dx + dy <= 0 else C("orange", 5))
        elif crest == "takeda_bishi":
            for dx, dy in ((0, -1), (-2, 0), (0, 0), (2, 0), (0, 1)):
                cv.p(cx + dx, ly + dy, C("red", 3) if dx + dy >= 0 else C("red", 4))
        elif crest == "indigo_ume":
            for dx, dy in ((0, -1), (-2, 0), (2, 0), (-1, 1), (1, 1)):
                cv.p(cx + dx, ly + dy, C("navy", 2))
            cv.p(cx, ly, C("orange", 5))

        # D) Celebratory Red-and-White Braided Rope (`紅白飾り縄`) draped cleanly below top rim
        ry_rope = top_y + 5
        for x in range(cx - rx, cx + rx + 1):
            sag = 1 if abs(x - cx) <= rx // 2 else 0
            is_red = ((x - cx) // 2) % 2 == 0
            cv.p(x, ry_rope + sag, C("red", 4) if is_red else C("white", 6))
        if bow:
            cv.p(cx - 2, ry_rope, C("red", 4))
            cv.p(cx + 2, ry_rope, C("white", 6))
            cv.p(cx, ry_rope + 1, C("yellow", 5))
            cv.p(cx - 1, ry_rope + 2, C("red", 4))
            cv.p(cx + 1, ry_rope + 2, C("white", 6))

    # Bottom pair of ceremonial Komodaru barrels (`cx=14` and `cx=34`, `top_y=12`)
    draw_komodaru(14, top_y=12, rx=8, h_body=14, crest="takeda_bishi", bow=False)
    draw_komodaru(34, top_y=12, rx=8, h_body=14, crest="indigo_ume", bow=False)
    # Cast shadow of crowning top barrel onto the shoulders of the two lower barrels
    cv.ellipse(24.0, 15.0, 8.8, 2.2, C("wood", 0))
    # Crowning top Komodaru barrel (`cx=24, top_y=1`)
    draw_komodaru(24, top_y=1, rx=8, h_body=14, crest="gold_sunburst", bow=True)

    # 4) Right-Side Opened Kagamibiraki Sake Barrel (`鏡開き樽`, `cx=52, top_y=12`) + Mallet (`木槌`)
    # Straw-wrapped cylindrical body (`x=44..60, y=15..29`)
    for y in range(15, 30):
        hw = 8 if 17 <= y <= 26 else 7
        for x in range(52 - hw, 52 + hw + 1):
            dx = x - 52
            if dx in (-hw, hw) or y == 29:
                cv.p(x, y, C("wood", 0))
            elif y == 18:
                # Red-and-white braided festival rope around opened barrel
                cv.p(x, y, C("red", 4) if (dx // 2) % 2 == 0 else C("white", 6))
            elif 20 <= y <= 26 and abs(dx) <= 3:
                if abs(dx) == 3 or y in (20, 26):
                    cv.p(x, y, C("navy", 2))
                elif dx == 0 and y == 23:
                    cv.p(x, y, C("orange", 5))
                elif abs(dx) + abs(y - 23) == 1:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("white", 5))
            elif abs(dx) == 5:
                cv.p(x, y, C("kuro", 1))
            else:
                cv.p(x, y, C("yellow", 3) if (dx < 1 and (x + y) % 2 == 0) else C("cha", 4))

    # Open 3/4 Sake Rim (`cx=52.0, cy=15.0, rx=7.8, ry=3.2`) brimming with clear shimmering sake!
    for y in range(12, 19):
        for x in range(44, 61):
            d = math.hypot((x - 52.0) / 7.8, (y - 15.0) / 3.2)
            if d > 1.0:
                continue
            if d > 0.76:
                cv.p(x, y, C("yellow", 4) if y <= 15 else C("cha", 3))
            elif 0.42 <= d <= 0.62 and y <= 15:
                # Crisp white surface ripple glint on clear Ginjo sake!
                cv.p(x, y, C("white", 6))
            else:
                cv.p(x, y, C("glass", 5) if (x + y) % 2 == 0 else C("coolwhite", 4))

    # Cracked/parted cedar Kagami lid planks (`割れた鏡板`) propped up at back-left `(45..50, 9..14)`
    cv.poly([(44, 13), (48, 9), (51, 11), (47, 15)], C("cedar", 5))
    cv.line(45, 13, 48, 10, C("cedar", 6))
    cv.line(48, 10, 50, 12, C("cedar", 2))

    # Ceremonial Wooden Kagamibiraki Mallet (`木槌` *kizuchi*) resting across right rim `(49..58, 10..16)`
    cv.line(49, 16, 54, 12, C("floorwood", 4))
    cv.line(49, 17, 54, 13, C("wood", 1))
    # Cylindrical hardwood mallet head (`x=53..58, y=10..13`) wrapped with festive red-white cord
    cv.rect(53, 10, 58, 13, C("floorwood", 4))
    cv.hline(53, 58, 10, C("cedar", 6))
    cv.hline(53, 58, 13, C("wood", 1))
    cv.vline(55, 10, 13, C("red", 4))
    cv.vline(56, 10, 13, C("white", 6))

    # 5) Stacked Square Hinoki Masu Sake Cups (`木枡`, foreground `x=39..47, y=23..30`)
    for mx, my, filled in ((39, 26, False), (44, 26, True), (41, 22, True)):
        # 5x5 square cypress box cup in crisp 3/4 top-down
        cv.rect(mx, my, mx + 4, my + 4, C("cedar", 5))
        cv.hline(mx, mx + 4, my, C("cedar", 6))
        cv.vline(mx, my, my + 4, C("cedar", 6))
        cv.hline(mx, mx + 4, my + 4, C("wood", 1))
        cv.vline(mx + 4, my, my + 4, C("cedar", 3))
        # Hollow square interior (`3x2` top opening)
        if filled:
            cv.rect(mx + 1, my + 1, mx + 3, my + 1, C("glass", 5))
            cv.p(mx + 2, my + 1, C("white", 6))
        else:
            cv.rect(mx + 1, my + 1, mx + 3, my + 1, C("floorwood", 2))
        # Tiny symmetric circular gourd/dot crest burned on front face (zero text)
        cv.p(mx + 2, my + 3, C("cha", 3))

    return cv.to_image()


# ===========================================================================
# 5. se-f18-prop-samurai-yari-teppo-rack.png (4x2 = 64x32px)
# ===========================================================================
def build_samurai_yari_teppo_rack() -> Image.Image:
    cv = Canvas(64, 32)

    # 1) Grounded 2-tone cool slate shadow under timber trestle feet & Sashimono banner pole
    cv.poly([(4, 24), (59, 24), (61, 27), (60, 31), (5, 31), (3, 27)], C("kuro", 2))
    cv.poly([(6, 25), (57, 25), (59, 27), (58, 30), (7, 30), (5, 27)], C("kuro", 1))

    # 2) Lacquered Samurai Armory Trestle Base (`武具掛台`, 3/4 slotted base plank `y=23..28` + feet `y=22..30`)
    # Flared 3/4 left & right black-lacquer trestle shoes (`x=5..12` and `x=44..51`) with brass end-caps
    for fx0 in (5, 44):
        for y in range(22, 31):
            for x in range(fx0, fx0 + 7):
                if x in (fx0, fx0 + 6) or y in (22, 30):
                    cv.p(x, y, C("kuro", 0))
                elif y in (28, 29) and fx0 + 1 <= x <= fx0 + 5:
                    # Engraved brass shoe fittings (`金具`) on front toe
                    cv.p(x, y, C("yellow", 5) if (y == 28 and x == fx0 + 2) else C("cha", 5))
                elif y == 23:
                    cv.p(x, y, C("kuro", 4))
                else:
                    cv.p(x, y, C("kuro", 2) if x < fx0 + 4 else C("kuro", 1))

    # Wide 3/4 Slotted Butt-Rest Deck (`台板`, `x=9..48, y=23..28`) with vermilion lacquer front bevel!
    for y in range(23, 29):
        for x in range(9, 49):
            if y == 23:
                cv.p(x, y, C("kuro", 4))
            elif y in (24, 25):
                # 3/4 horizontal black-urushi top deck with recessed socket dimples for weapons
                if x in (14, 15, 19, 20, 25, 26, 32, 33, 37, 38, 42, 43) and y == 25:
                    cv.p(x, y, C("kuro", 0))
                else:
                    cv.p(x, y, C("kuro", 2) if (x + y) % 4 != 0 else C("kuro", 3))
            elif y == 26:
                # Crisp vermilion-lacquer (`朱塗り`) decorative front edge molding
                cv.p(x, y, C("aka", 4) if x < 34 else C("aka", 3))
            elif y == 27:
                cv.p(x, y, C("kuro", 1))
            else:
                cv.p(x, y, C("kuro", 0))

    # Upright lacquered side posts (`x=8..10` and `x=46..48`, `y=12..26`) + upper notched crossbar (`y=14..16`)
    for px0 in (8, 46):
        for y in range(12, 27):
            is_brass = y in (13, 20)
            cv.p(px0, y, C("kuro", 0))
            cv.p(px0 + 1, y, C("yellow", 5) if is_brass else C("kuro", 4))
            cv.p(px0 + 2, y, C("cha", 5) if is_brass else C("kuro", 2))
        # Sculpted Giboshi-style post cap (`擬宝珠`, `y=11`)
        cv.hline(px0, px0 + 2, 11, C("cha", 6))
        cv.p(px0 + 1, 10, C("yellow", 5))

    # 3/4 Notched Upper Cross-Rail (`貫木`, `x=7..49, y=14..16`) behind/cradling the shafts & barrels
    cv.hline(7, 49, 14, C("aka", 4))
    cv.hline(7, 49, 15, C("kuro", 2))
    cv.hline(7, 49, 16, C("kuro", 0))
    for nx_pin in (12, 17, 22, 29, 35, 40, 45):
        cv.p(nx_pin, 15, C("cha", 5))

    # 3) Left Arsenal Bay — Jumonji-Yari, Tall Su-Yari & Curved Naginata Halberd (`x=12..28, y=1..26`)
    # Weapon A (`x=14..15`): Cross-Bladed Jumonji-Yari (`十文字槍`) with crimson horsehair tassel (`朱房`)
    for y in range(10, 26):
        if 11 <= y <= 13:
            # Ringed Sendan-maki lacquer & mother-of-pearl ferrule wrap
            cv.p(14, y, C("white", 5) if y % 2 == 1 else C("kuro", 2))
            cv.p(15, y, C("cha", 5) if y % 2 == 1 else C("kuro", 0))
        else:
            cv.p(14, y, C("darkwood", 3))
            cv.p(15, y, C("darkwood", 0))
    cv.hline(14, 15, 25, C("cha", 5))  # Ishizuki bronze butt ferrule
    # Flared crimson horsehair tuft (`朱房`, `x=12..17, y=8..10`)
    cv.hline(13, 16, 8, C("red", 4))
    cv.hline(12, 17, 9, C("red", 3))
    cv.p(13, 9, C("red", 5))
    cv.p(12, 10, C("red", 2))
    cv.p(17, 10, C("red", 1))
    # Forged steel Jumonji cross-spear blade (`y=1..7` + crescent side wings `x=11..18, y=4..6`)
    cv.p(14, 1, C("steel", 2))
    cv.p(15, 1, C("steel", 1))
    for y in range(2, 8):
        cv.p(13, y if y >= 5 else 5, C("steel", 1))
        cv.p(14, y, C("white", 6) if y <= 4 else C("steel", 5))
        cv.p(15, y, C("steel", 2))
    for wx, wy, wc in (
        (11, 4, C("steel", 2)), (12, 5, C("steel", 5)), (13, 6, C("steel", 3)),
        (16, 6, C("steel", 3)), (17, 5, C("steel", 5)), (18, 4, C("steel", 2)),
    ):
        cv.p(wx, wy, wc)

    # Weapon B (`x=19..20`): Tall Straight Su-Yari (`大身素槍`) with white silk tuft
    for y in range(9, 26):
        cv.p(19, y, C("cedar", 4) if y % 4 != 0 else C("cedar", 5))
        cv.p(20, y, C("wood", 1))
    cv.hline(19, 20, 25, C("cha", 5))
    # White horsehair collar tuft (`白房`, `x=18..21, y=8..9`) framed cleanly
    cv.hline(18, 21, 8, C("white", 5))
    cv.p(19, 8, C("white", 6))
    cv.p(18, 9, C("white", 3))
    cv.p(21, 9, C("white", 2))
    # Long diamond-ground steel spear blade (`y=1..7`) with crisp dark steel edge
    cv.p(19, 1, C("steel", 2))
    for y in range(2, 8):
        cv.p(19, y, C("white", 6) if y in (3, 4) else C("steel", 5))
        cv.p(20, y, C("steel", 1))

    # Weapon C (`x=24..28`): Sweeping Curved Naginata Halberd (`薙刀`) with golden tsuba guard
    for y in range(11, 26):
        cv.p(25, y, C("darkwood", 3) if y > 13 else C("aka", 4))
        cv.p(26, y, C("darkwood", 0))
    cv.hline(25, 26, 25, C("cha", 5))
    # Oval gilded brass Tsuba handguard at `y=10`
    cv.hline(24, 27, 10, C("yellow", 5))
    cv.p(27, 10, C("cha", 5))
    # Gracefully curved single-edged Naginata blade (`y=1..9`, crisp dark spine + bright bevel + steel contour)
    naginata_rows = [
        (9, 25, 26),
        (8, 25, 27),
        (7, 25, 27),
        (6, 25, 28),
        (5, 25, 28),
        (4, 26, 28),
        (3, 26, 28),
        (2, 27, 28),
    ]
    for ny_b, bx0, bx1 in naginata_rows:
        cv.p(bx0, ny_b, C("steel", 1))  # Mune (dark blade spine on left)
        if bx1 - bx0 >= 2:
            cv.p(bx0 + 1, ny_b, C("white", 6) if ny_b <= 5 else C("steel", 5))
        cv.p(bx1, ny_b, C("steel", 3) if ny_b <= 4 else C("steel", 4))
    cv.p(28, 1, C("steel", 2))

    # 4) Right Arsenal Bay — Three Tanegashima Matchlock Teppo Rifles & Powder Horn (`x=31..46, y=4..26`)
    for r_idx, rx in enumerate((32, 37, 42)):
        top_b = 4 + (r_idx % 2)
        # Octagonal blued-steel gun barrel (`銃身`, `y = top_b .. 18`) with brass barrel bands (`胴金`)
        cv.hline(rx, rx + 1, top_b, C("steel", 5))  # Flared muzzle crown
        cv.p(rx, top_b - 1, C("kuro", 0))
        for y in range(top_b + 1, 19):
            if y in (9, 13):
                # Gleaming brass barrel bands
                cv.p(rx, y, C("yellow", 5))
                cv.p(rx + 1, y, C("cha", 5))
            else:
                cv.p(rx, y, C("steel", 4) if y < 14 else C("steel", 3))
                cv.p(rx + 1, y, C("steel", 1))

        # Polished red-oak Japanese pistol-grip rifle stock (`銃床`, `y=17..25`, flaring 1px right at heel)
        for y in range(17, 26):
            shift = 1 if y >= 22 else 0
            sx = rx + shift
            cv.p(sx - 1 if y >= 19 else sx, y, C("aka", 3))
            cv.p(sx, y, C("aka", 4) if y < 22 else C("wood", 3))
            cv.p(sx + 1, y, C("wood", 1))
        # Gleaming brass Karakuri matchlock plate & serpentine hammer (`カラクリ`, `y=18..20`)
        cv.rect(rx, 18, rx + 1, 19, C("yellow", 5))
        cv.p(rx + 1, 17, C("orange", 5))
        cv.p(rx + 1, 20, C("cha", 5))

    # Coiled Hemp Match-Cord (`火縄`) & Crimson Lacquer Bullet/Powder Pouch (`胴乱`) on right post (`x=45..49`)
    cv.p(46, 17, C("yellow", 4))
    cv.p(45, 18, C("yellow", 5))
    cv.p(45, 19, C("cha", 5))
    cv.disc(47.0, 20.5, 1.8, C("red", 2))
    cv.p(47, 20, C("red", 4))
    cv.p(47, 19, C("cha", 6))

    # 5) Tall Castle Clan Sashimono War Banner (`指物旗`, `x=50..61, y=1..29` — ZERO TEXT, Bold Kamon!)
    # Seasoned golden-bamboo vertical banner pole (`竿`, `x=50, y=1..29`) + iron mounting clamps
    for y in range(1, 30):
        cv.p(50, y, C("yellow", 4) if y % 5 != 0 else C("cha", 4))
        if y >= 22:
            cv.p(51, y, C("wood", 1))
    # Iron bracket rings clamping Sashimono pole to the right post of the weapon rack
    cv.hline(48, 51, 15, C("kuro", 1))
    cv.hline(48, 51, 24, C("kuro", 1))
    # Top horizontal arm (`横棒`, `x=50..60, y=2`) + gilded finial ball at `(50, 1)`
    cv.p(50, 1, C("yellow", 5))
    cv.hline(51, 60, 2, C("yellow", 4))
    cv.p(61, 2, C("orange", 5))

    # Fluttering Deep Indigo Sashimono Banner Cloth (`x=51..60, y=3..22`) with Chichi cloth loops
    for y in range(3, 23):
        wave_r = 60 if (y // 5) % 2 == 0 else 59
        for x in range(51, wave_r + 1):
            # White cloth tie loops (`乳` *chichi*) along pole edge `x=51` and top `y=3`
            if (x == 51 and y % 4 == 1) or (y == 3 and x in (53, 56, 59)):
                cv.p(x, y, C("white", 6))
                continue
            if x == wave_r or y == 22:
                cv.p(x, y, C("navy", 0))
                continue
            # Two crisp horizontal white battle-stripes (`二引両`) near bottom hem (`y=18` and `y=20`)
            if y in (18, 20):
                cv.p(x, y, C("white", 6) if x in (54, 55, 56) else C("white", 4))
                continue
            # Wind-rippled indigo silk shading
            if x in (54, 55):
                cv.p(x, y, C("navy", 3))
            elif x >= 58:
                cv.p(x, y, C("navy", 1))
            else:
                cv.p(x, y, C("navy", 2))

    # Bold Pure-Geometric Golden Clan Kamon Crest (`丸に四つ目菱`, `cx=55.0, cy=10.0`) — ZERO TEXT!
    for y in range(6, 15):
        for x in range(51, 60):
            d = math.hypot(x - 55.0, y - 10.0)
            if 3.2 <= d <= 4.1:
                cv.p(x, y, C("yellow", 5) if (x + y) <= 65 else C("cha", 6))
    for dx, dy in ((0, -2), (-2, 0), (0, 0), (2, 0), (0, 2)):
        cv.p(55 + dx, 10 + dy, C("yellow", 5) if dx + dy <= 0 else C("orange", 5))
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cv.p(55 + dx, 10 + dy, C("cha", 6))

    return cv.to_image()


# ===========================================================================
# Metadata & Verification Runner
# ===========================================================================
METADATA_F70: list[dict] = [
    {
        "id": "se-f18-prop-ochaya-dango-tea-stall",
        "name": "주홍 노다테가사와 삼색당고 가도 찻집 다점",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "prop",
            "ochaya",
            "tea-stall",
            "dango",
            "wagasa",
            "tetsubin",
            "kaido",
        ],
        "description": "진홍 비모전(緋毛氈)을 깐 가도 찻집 평상 위로 대형 주홍 사노메 노다테가사 양산을 펼치고 쟁반 위 삼색당고 꼬치와 녹차 찻잔, 숯불 화로 위 무쇠 남부철병 주전자를 차려낸 에도 가도 다점 소품",
    },
    {
        "id": "se-f18-prop-stone-toro-lantern-pair",
        "name": "이끼 낀 화강석 가스가 석등 쌍과 시시오도시 수조",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "prop",
            "stone-lantern",
            "toro",
            "kasuga",
            "shishi-odoshi",
            "tsukubai",
            "bamboo",
        ],
        "description": "푸른 이끼가 내려앉은 어영석 조각 가스가 석등(春日灯籠) 한 쌍이 호박빛 등불을 밝히고 그 사이로 청죽 대통 물줄기와 시시오도시(鹿威し), 츠쿠바이 돌수조가 어우러진 성하·신사 정원 석등 소품",
    },
    {
        "id": "se-f18-prop-kosatsuba-edict-board",
        "name": "이부시 기와 지붕과 이시가키 기단 고사츠바 방문각",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "prop",
            "kosatsuba",
            "edict-board",
            "kawara",
            "ishigaki",
            "kamon",
            "kaido",
        ],
        "description": "다듬은 이시가키 석축 기단과 흑칠 목책 울타리 위로 은회색 이부시 기와 맞배지붕을 얹고 가몬 문장과 붉은 인장 문양을 새긴 히노키 오매 고사츠(高札) 목패 다섯 장을 내건 관아 방문각",
    },
    {
        "id": "se-f18-prop-sake-kagamibiraki-barrels",
        "name": "홍백 새끼줄 고모다루 축연 술통 탑과 카가미비라키 목추·마스잔",
        "type": "prop",
        "w": 4,
        "h": 2,
        "tags": [
            "sengoku-edo",
            "prop",
            "sake-barrel",
            "komodaru",
            "kagamibiraki",
            "masu",
            "festival",
            "castle-town",
        ],
        "description": "홍백 장식줄과 가몬 문장 표지를 두른 짚단 고모다루(菰樽) 술통 3단 적층 탑 옆에 거울 뚜껑을 깨어 맑은 청주를 채운 카가미비라키 술통과 나무 망치(木槌), 삼나무 사각 마스잔을 함께 차린 축연 소품",
    },
    {
        "id": "se-f18-prop-samurai-yari-teppo-rack",
        "name": "성곽 번소 주칠·흑칠 십문자창·나기나타·화승총 무구 거치대와 사시모노 군기",
        "type": "prop",
        "w": 4,
        "h": 2,
        "tags": [
            "sengoku-edo",
            "prop",
            "weapon-rack",
            "yari",
            "naginata",
            "teppo",
            "sashimono",
            "samurai",
        ],
        "description": "주칠·흑칠 옻칠에 황동 장식을 더한 성곽 번소 무구 거치대에 십문자창·장창·나기나타와 다네가시마 화승총 세 자루, 화약통을 세워 거치하고 금빛 가몬 문장의 남색 사시모노 군기를 꽂은 무기고 소품",
    },
]

BUILDERS: list[tuple[str, Callable[[], Image.Image], tuple[int, int]]] = [
    ("se-f18-prop-ochaya-dango-tea-stall.png", build_ochaya_dango_tea_stall, (64, 48)),
    ("se-f18-prop-stone-toro-lantern-pair.png", build_stone_toro_lantern_pair, (64, 48)),
    ("se-f18-prop-kosatsuba-edict-board.png", build_kosatsuba_edict_board, (64, 48)),
    ("se-f18-prop-sake-kagamibiraki-barrels.png", build_sake_kagamibiraki_barrels, (64, 32)),
    ("se-f18-prop-samurai-yari-teppo-rack.png", build_samurai_yari_teppo_rack, (64, 32)),
]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_PIECES_DIR)
    ap.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    ap.add_argument("--preview-4x-dir", type=Path, default=None)
    args = ap.parse_args(argv)

    allowed = load_palette(PALETTE_PATH)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f70_se_props_b_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            img = builder()
            if img.size != expected_size:
                raise AssertionError(f"{filename}: got {img.size}, expected {expected_size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:44s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations != 0
                or rep.alpha_violations != 0
                or rep.pure_black_pixels != 0
            ):
                all_ok = False
            else:
                staged.append(stage_path)

        if not all_ok:
            return 1

        for sp in staged:
            dest = out_dir / sp.name
            shutil.copy2(sp, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                    im4.save(args.preview_4x_dir / sp.name, format="PNG")

    meta_out = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(json.dumps(METADATA_F70, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[META] Wrote {len(METADATA_F70)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
