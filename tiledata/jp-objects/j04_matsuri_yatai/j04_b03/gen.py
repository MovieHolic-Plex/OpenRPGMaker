#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Batch j04_b03
(본오도리 야구라 櫓·미코시 神輿·축제 무대 구조물 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Matsuri Helpers (Chochin Lanterns, Kohaku Pleated Cloth, Bulbs, Wood)
# ---------------------------------------------------------------------------

def draw_chochin(cv: Canvas, cx: int, y_top: int, red_body: bool = True, small: bool = False) -> None:
    """Festive glowing Japanese paper chochin lantern (3x5 small or 5x6 standard)."""
    kr = P["kuro"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    wh = P["white"]

    if small:
        # 3x5 mini chochin: cap y_top, body y_top+1..y_top+3, bottom ring y_top+4
        cv.set(cx, y_top, kr[1])
        for dy in range(1, 4):
            if red_body:
                c_l = rd[4] if dy == 2 else rd[3]
                c_m = yl[4] if dy == 2 else og[4]
                c_r = rd[2]
            else:
                c_l = wh[5]
                c_m = yl[5] if dy == 2 else wh[6]
                c_r = rd[3] if dy == 2 else wh[3]
            cv.set(cx - 1, y_top + dy, c_l)
            cv.set(cx, y_top + dy, c_m)
            cv.set(cx + 1, y_top + dy, c_r)
        cv.set(cx, y_top + 4, kr[1])
    else:
        # 5x6 standard chochin
        cv.hline(cx - 1, cx + 1, y_top, kr[1])
        for dy in range(1, 5):
            w = 2 if dy in (2, 3) else 1
            for dx in range(-w, w + 1):
                if red_body:
                    if dx == 0 and dy in (2, 3):
                        col = yl[5]
                    elif abs(dx) <= 1 and dy in (2, 3):
                        col = og[4]
                    elif dx < 0:
                        col = rd[4]
                    else:
                        col = rd[2]
                else:
                    # Red top/bottom stripe or white with red kamon band
                    if dy == 1:
                        col = rd[3] if dx >= 0 else rd[4]
                    elif dx == 0 and dy in (2, 3):
                        col = rd[3] if dy == 2 else yl[5]
                    elif dx < 0:
                        col = wh[6]
                    else:
                        col = wh[4]
                cv.set(cx + dx, y_top + dy, col)
        cv.hline(cx - 1, cx + 1, y_top + 5, kr[1])


def draw_kohaku_skirt(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    stripe_w: int = 3,
    top_shadow: bool = True,
    gold_cord: bool = True,
) -> None:
    """
    Crisp vertical pleated red-and-white Japanese Kohaku-maku festival curtain.
    Includes 3D fold shading within each stripe, dark outline edges, and top cord.
    """
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    yl = P["yellow"]
    kr = P["kuro"]

    # Outer dark border on left/right
    cv.vline(x0, y0, y1, mp[0])
    cv.vline(x1, y0, y1, mp[0])

    for x in range(x0 + 1, x1):
        rel = x - (x0 + 1)
        band = (rel // stripe_w) % 2
        sub = rel % stripe_w
        is_red = (band == 0)

        for y in range(y0, y1 + 1):
            if y == y1:
                # Bottom hem outline with slight wave
                wave = (band == 1 and sub == stripe_w - 1)
                cv.set(x, y, mp[1] if is_red else wh[1])
                if wave and y1 - y0 >= 6:
                    cv.set(x, y - 1, rd[2] if is_red else wh[3])
                continue

            if is_red:
                if sub == 0:
                    c = rd[4]
                elif sub == stripe_w - 1:
                    c = rd[1]
                else:
                    c = rd[3]
                if top_shadow and y == y0:
                    c = rd[1]
                elif top_shadow and y == y0 + 1:
                    c = rd[2]
            else:
                if sub == 0:
                    c = wh[6]
                elif sub == stripe_w - 1:
                    c = wh[3]
                else:
                    c = wh[5]
                if top_shadow and y == y0:
                    c = wh[2]
                elif top_shadow and y == y0 + 1:
                    c = wh[4]
            cv.set(x, y, c)

    if gold_cord and (y1 - y0) >= 5:
        cy = y0 + (1 if top_shadow else 0)
        for x in range(x0 + 1, x1):
            cv.set(x, cy, yl[4] if (x % 2 == 0) else rd[3])
        # Decorative agemaki bow knots every ~10px
        for kx in range(x0 + 5, x1 - 3, 10):
            cv.set(kx, cy + 1, rd[4])
            cv.set(kx - 1, cy + 2, wh[6])
            cv.set(kx + 1, cy + 2, rd[3])


def draw_wood_plank_top(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Rich 3/4 horizontal planked timber stage floor with plank joints & sunlit front lip."""
    fw = P["floorwood"]
    cd = P["cedar"]
    wd = P["wood"]

    cv.rect(x0, y0, x1, y1, cd[4])
    # Top far edge outline
    cv.hline(x0, x1, y0, wd[1])
    # Horizontal plank courses every 2px
    for y in range(y0 + 1, y1):
        row_idx = (y - y0)
        base = cd[5] if row_idx % 2 == 1 else cd[4]
        cv.hline(x0 + 1, x1 - 1, y, base)
        if row_idx % 2 == 0:
            cv.hline(x0 + 1, x1 - 1, y, fw[3])
        # Staggered vertical plank joints
        offset = (row_idx * 5) % 9
        for jx in range(x0 + 3 + offset, x1 - 2, 9):
            cv.set(jx, y, wd[2])
    # Side trims and crisp front 1px sunlit edge
    cv.vline(x0, y0, y1, wd[1])
    cv.vline(x1, y0, y1, wd[0])
    cv.hline(x0 + 1, x1 - 1, y1, cd[6])


def draw_timber_post(cv: Canvas, x0: int, y0: int, y1: int, w: int = 3, dark: bool = False) -> None:
    """Vertical 3D shaded timber pillar (w=3 or 4)."""
    wd = P["wood"]
    cd = P["cedar"]
    for y in range(y0, y1 + 1):
        if w == 3:
            cv.set(x0, y, wd[1] if dark else wd[2])
            cv.set(x0 + 1, y, wd[3] if dark else cd[4])
            cv.set(x0 + 2, y, wd[0] if dark else wd[1])
        else:
            cv.set(x0, y, wd[1])
            cv.set(x0 + 1, y, wd[3] if dark else cd[5])
            cv.set(x0 + 2, y, wd[2] if dark else cd[3])
            cv.set(x0 + 3, y, wd[0])


# ---------------------------------------------------------------------------
# 1. jp-j04-yagura-stage (64x64, 4x4, Class A)
# ---------------------------------------------------------------------------

def gen_yagura_stage() -> None:
    """
    Centerpiece Japanese Bon-Odori festival two-tier timber dance tower (yagura)
    draped in red-and-white kohaku vertical cloth, topped with a grand taiko drum
    and glowing festival lanterns.
    """
    cv = Canvas(64, 64)
    sh = P["asphalt"][1]
    wd = P["wood"]
    cd = P["cedar"]
    kw = P["kawara"]
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["stone"]
    kr = P["kuro"]

    # 1) Ground contact shadow (down-right offset)
    cv.rect(7, 58, 59, 61, sh)
    cv.hline(9, 58, 62, sh)
    cv.rect(25, 61, 39, 63, sh)

    # 2) Diagonal festival lantern strings radiating from upper canopy corners to outer posts
    # Outer mini guide bamboo poles at left (x=3..4) and right (x=59..60) supporting lantern strings
    for px in (3, 59):
        cv.vline(px, 20, 56, P["midori"][2])
        cv.vline(px + 1, 20, 56, P["midori"][4])
        # Spiral kohaku tape on outer poles
        for py in range(24, 54, 4):
            cv.hline(px, px + 1, py, rd[3])
            cv.hline(px, px + 1, py + 1, wh[5])
        # Stone base block
        cv.rect(px - 1, 55, px + 2, 58, st[3])
        cv.hline(px - 1, px + 2, 55, st[5])

    # Left & right festoon cables + glowing small chochin lanterns
    cv.line(4, 21, 14, 10, kr[2])
    cv.line(59, 21, 49, 10, kr[2])
    for lx, ly, is_r in [(6, 19, True), (10, 15, False), (53, 15, False), (57, 19, True)]:
        draw_chochin(cv, lx, ly, red_body=is_r, small=True)

    # 3) Lower Stage Deck (Class A: wide 8px deep 3/4 wooden plank floor y=33..40, x=6..57)
    # Rear lower balustrade rail behind deck (y=29..33)
    cv.hline(7, 56, 29, wd[1])
    cv.hline(7, 56, 30, cd[4])
    for bx in range(9, 56, 4):
        cv.vline(bx, 31, 33, wd[2])

    draw_wood_plank_top(cv, 6, 33, 57, 40)

    # Front lower wooden railing above deck lip (x=6..57, y=36..40 with central stair gap x=26..37)
    for seg_x0, seg_x1 in [(7, 25), (38, 56)]:
        cv.hline(seg_x0, seg_x1, 36, wd[1])
        cv.hline(seg_x0, seg_x1, 37, cd[5])
        for rx in range(seg_x0 + 1, seg_x1, 3):
            cv.vline(rx, 38, 40, cd[3])
            cv.set(rx + 1, 39, wd[1])

    # Lower Stage Front Fascia & Pleated Kohaku Bunting Skirt (x=6..57, y=41..55)
    cv.hline(6, 57, 41, wd[0])  # crisp 1px eave shadow under stage lip
    draw_kohaku_skirt(cv, 6, 42, 57, 55, stripe_w=4, top_shadow=True, gold_cord=True)

    # Sturdy timber legs & cross-bracing peeking below kohaku hem (y=56..59)
    cv.rect(8, 56, 55, 58, wd[0])
    for lx in (8, 19, 42, 53):
        draw_timber_post(cv, lx, 55, 59, w=3, dark=False)
        cv.hline(lx - 1, lx + 3, 59, st[4])
        cv.hline(lx - 1, lx + 3, 60, st[2])

    # Central 2-step wooden festival stairs leading onto lower deck (x=26..37, y=42..61)
    # Side stringers
    cv.vline(25, 42, 60, wd[1])
    cv.vline(26, 42, 60, cd[4])
    cv.vline(37, 42, 60, cd[3])
    cv.vline(38, 42, 60, wd[0])
    # 3 distinct 3/4 step treads (3px top + 2px dark riser each)
    for sy in (43, 49, 55):
        cv.rect(27, sy, 36, sy + 2, cd[4])
        cv.hline(27, 36, sy + 2, cd[6])
        cv.rect(27, sy + 3, 36, sy + 4, wd[1])
        cv.hline(27, 36, sy + 3, wd[2])
    cv.hline(25, 38, 60, wd[0])

    # 4) Upper Tower Structure rising from center of lower deck (x=15..48)
    # Rear tower legs (x=18..20, x=43..45)
    draw_timber_post(cv, 18, 11, 35, w=3, dark=True)
    draw_timber_post(cv, 43, 11, 35, w=3, dark=True)

    # Upper Tier Wooden Platform (6px 3/4 top plane y=20..25, x=15..48)
    draw_wood_plank_top(cv, 15, 20, 48, 25)
    # Upper Tier Kohaku Skirted Railing (y=26..33, x=15..48)
    cv.hline(15, 48, 26, wd[0])
    draw_kohaku_skirt(cv, 15, 27, 48, 33, stripe_w=3, top_shadow=True, gold_cord=True)
    # Tower lower legs supporting upper tier down onto lower deck (y=34..37)
    draw_timber_post(cv, 15, 34, 37, w=3, dark=False)
    draw_timber_post(cv, 46, 34, 37, w=3, dark=False)
    # Shadow cast by upper tower onto lower deck
    cv.hline(18, 48, 34, fw_shadow := P["floorwood"][1])
    cv.hline(19, 49, 35, fw_shadow)

    # 5) Grand Centerpiece Odaiko Taiko Drum on Upper Deck (x=24..39, y=12..23)
    # Wooden X-stand
    cv.rect(26, 20, 37, 23, wd[2])
    cv.vline(27, 19, 23, cd[4])
    cv.vline(36, 19, 23, cd[4])
    # Barrel body (3/4 rounded zelkova wood barrel behind front drumhead)
    cv.ellipse_fill(31.5, 16.5, 6.8, 5.2, wd[3])
    cv.ellipse_fill(31.5, 15.8, 6.2, 4.5, cd[3])
    cv.hline(27, 35, 12, cd[5])  # sunlit top of barrel
    cv.hline(28, 34, 11, wd[1])  # barrel top outline
    # Front circular stretched cream leather head (cx=31.5, cy=17.5, r=4.5)
    cv.ellipse_fill(31.5, 17.5, 4.8, 4.5, wd[1])
    cv.ellipse_fill(31.5, 17.5, 3.9, 3.7, cr[5])
    cv.ellipse_fill(31.0, 17.0, 3.0, 2.8, wh[6])
    # Iron tacks around rim
    for tx, ty in [(28, 15), (35, 15), (28, 20), (35, 20), (31, 14), (32, 21)]:
        cv.set(tx, ty, kr[1])
    # Crimson Tomoye crest in center of drumhead
    for tx, ty in [(31, 16), (32, 16), (30, 18), (33, 18), (31, 17)]:
        cv.set(tx, ty, rd[3])
    cv.set(32, 17, rd[4])
    # Festive red-white cord bow over drum top
    cv.hline(29, 34, 12, rd[3])
    cv.set(31, 12, wh[6])
    cv.set(32, 12, yl[4])

    # Front upper corner pillars rising in front of drum edges to canopy (x=15..17, x=46..48)
    draw_timber_post(cv, 15, 10, 25, w=3, dark=False)
    draw_timber_post(cv, 46, 10, 25, w=3, dark=False)
    # Red-white pillar wraps on upper pillars
    for py in (14, 18):
        cv.hline(15, 17, py, rd[3])
        cv.hline(15, 17, py + 1, wh[5])
        cv.hline(46, 48, py, rd[3])
        cv.hline(46, 48, py + 1, wh[5])

    # 6) Top Yagura Canopy Roof & Glowing Festival Lantern Eaves (x=10..53, y=2..14)
    # 3/4 Traditional hipped dark-kawara festival roof with golden ridge & upturned sori corners
    for ry in range(2, 9):
        inset = max(0, (8 - ry))
        x0 = 10 + inset
        x1 = 53 - inset
        # Upturned corner tips at y=6..8
        if ry == 6:
            x0 -= 1
            x1 += 1
        tone = kw[4] if ry in (3, 4) else (kw[3] if ry in (5, 6) else kw[2])
        cv.hline(x0, x1, ry, tone)
        cv.set(x0, ry, kw[1])
        cv.set(x1, ry, kw[0])
        # Vertical kawara tile ribs every 3px
        if 3 <= ry <= 7:
            for tx in range(x0 + 2, x1 - 1, 3):
                cv.set(tx, ry, kw[5] if tx < 32 else kw[3])
                cv.set(tx + 1, ry, kw[1])

    # Golden roof ridge bar (mune) & shachihoko/ornament tips (y=2..3, x=20..43)
    cv.hline(19, 44, 2, kw[0])
    cv.hline(20, 43, 3, yl[4])
    cv.set(20, 2, yl[5])
    cv.set(43, 2, yl[5])
    # Center crimson-and-gold 「祭」 crest finial plaque on front roof eave (x=28..35, y=5..9)
    cv.rect(28, 5, 35, 9, yl[3])
    cv.rect(29, 6, 34, 8, rd[3])
    cv.hline(30, 33, 7, wh[6])
    cv.set(31, 6, wh[6])
    cv.set(32, 8, yl[5])

    # Crisp front eave timber fascia & kohaku diagonal trim (x=10..53, y=9..10)
    cv.hline(10, 53, 9, cd[5])
    for x in range(11, 53):
        if 28 <= x <= 35:
            continue
        cv.set(x, 10, rd[3] if ((x // 2) % 2 == 0) else wh[5])

    # Row of 5 glowing chochin lanterns hanging under front canopy eave (y=10..15)
    for lx, is_r in [(13, True), (21, False), (31, True), (42, False), (50, True)]:
        draw_chochin(cv, lx, 10, red_body=is_r, small=True)
    # Warm bare bulbs between lanterns
    for bx in (17, 26, 37, 46):
        cv.set(bx, 11, yl[5])
        cv.set(bx, 12, og[4])

    cv.save("jp-j04-yagura-stage")


# ---------------------------------------------------------------------------
# 2. jp-j04-yagura-ladder (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_yagura_ladder() -> None:
    """
    Wooden festival scaffold ladder leaning beside a red-and-white striped
    kohaku cloth skirted platform rail (32x48, Class C).
    """
    cv = Canvas(32, 48)
    sh = P["asphalt"][1]
    wd = P["wood"]
    cd = P["cedar"]
    rd = P["red"]
    wh = P["white"]
    st = P["stone"]
    sw = P["straw"]

    # Ground contact shadow
    cv.rect(13, 42, 30, 45, sh)
    cv.rect(3, 44, 15, 46, sh)

    # 1) Right-side Festival Platform Corner & Kohaku Skirt (x=12..30, y=5..44)
    # Rear balustrade top rail (y=5..13)
    cv.hline(13, 30, 5, wd[1])
    cv.hline(13, 30, 6, cd[5])
    cv.hline(13, 30, 7, cd[3])
    for px in (14, 19, 24, 29):
        cv.vline(px, 8, 13, cd[4])
        cv.vline(px + 1, 8, 13, wd[2])
    # Red-white festive ribbon tied on corner post
    cv.rect(13, 7, 15, 9, rd[3])
    cv.set(14, 8, wh[6])

    # 3/4 Wooden stage deck corner (7px deep top plane y=13..19, x=12..30)
    draw_wood_plank_top(cv, 12, 13, 30, 19)

    # Front platform railing on right half (x=20..30, leaving x=12..19 open for ladder access!)
    cv.hline(20, 30, 15, wd[1])
    cv.hline(20, 30, 16, cd[5])
    for rx in (21, 25, 29):
        cv.vline(rx, 17, 19, cd[3])
        cv.set(rx + 1, 18, wd[1])

    # Eave shadow + pleated Kohaku bunting curtain wrapping the platform (x=12..30, y=20..39)
    cv.hline(12, 30, 20, wd[0])
    draw_kohaku_skirt(cv, 12, 21, 30, 39, stripe_w=3, top_shadow=True, gold_cord=True)

    # Platform scaffold legs & cross-brace beneath kohaku skirt (y=40..44)
    cv.rect(14, 40, 29, 41, wd[0])
    for lx in (14, 26):
        draw_timber_post(cv, lx, 39, 43, w=3, dark=False)
        cv.hline(lx - 1, lx + 3, 43, st[4])
        cv.hline(lx - 1, lx + 3, 44, st[2])
    # Diagonal timber brace underneath
    cv.line(17, 42, 25, 40, wd[2])

    # 2) Leaning Cedar Scaffold Ladder on Left-Front (Class C: depth-offset twin rails + 7 rungs)
    # Left/back rail goes from (x=3, y=44) up to (x=11, y=12)
    # Right/front rail goes from (x=10, y=45) up to (x=18, y=13)
    # Cast shadow of ladder onto the kohaku cloth behind it
    for y in range(18, 40):
        t = (y - 13) / 32.0
        sx = int(round(18 - t * 7)) + 2
        if 13 <= sx <= 29:
            cv.set(sx, y, rd[0] if cv.get(sx, y)[0] > 140 else P["white"][1])

    # Draw back/left rail first
    for y in range(12, 45):
        t = (44 - y) / 32.0
        rx = int(round(3 + t * 8))
        cv.set(rx - 1, y, wd[1])
        cv.set(rx, y, cd[5])
        cv.set(rx + 1, y, cd[3])
        cv.set(rx + 2, y, wd[1])

    # Draw 7 horizontal wooden ladder rungs (each 2px tall: sunlit top plane + shaded front face)
    for ry in range(16, 43, 4):
        t = (44 - ry) / 32.0
        lx = int(round(3 + t * 8)) + 1
        rx = int(round(10 + t * 8))
        cv.hline(lx, rx, ry - 1, wd[1])
        cv.hline(lx, rx, ry, cd[6])      # crisp sunlit 3/4 top edge of rung
        cv.hline(lx, rx, ry + 1, cd[3])  # front face of rung
        cv.set(rx, ry + 1, wd[2])

    # Draw front/right rail overlapping rungs cleanly
    for y in range(13, 46):
        t = (45 - y) / 32.0
        rx = int(round(10 + t * 8))
        cv.set(rx - 1, y, wd[1])
        cv.set(rx, y, cd[6] if y < 25 else cd[5])
        cv.set(rx + 1, y, cd[4])
        cv.set(rx + 2, y, wd[0])

    # Rail top caps & straw rope lashing securing ladder top to platform lip
    cv.hline(10, 12, 11, cd[6])
    cv.hline(17, 19, 12, cd[6])
    # Rope lashing knots
    cv.rect(11, 13, 13, 14, sw[4])
    cv.set(12, 13, sw[5])
    cv.rect(17, 14, 19, 15, sw[4])
    cv.set(18, 14, sw[5])

    # Rubber/wood foot pads at bottom of ladder rails
    cv.hline(2, 5, 44, wd[0])
    cv.hline(9, 12, 45, wd[0])

    cv.save("jp-j04-yagura-ladder")


# ---------------------------------------------------------------------------
# 3. jp-j04-mikoshi-gold (48x48, 3x3, Class C)
# ---------------------------------------------------------------------------

def gen_mikoshi_gold() -> None:
    """
    Magnificent black-lacquered and gold-gilded Japanese portable shrine (mikoshi)
    crowned with a gleaming golden phoenix finial, crimson braided cords, and
    long cedar carrying poles (48x48, Class C).
    """
    cv = Canvas(48, 48)
    sh = P["asphalt"][1]
    kr = P["kuro"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    wh = P["white"]

    # 1) Ground contact shadow underneath carrying poles & shrine base
    cv.hline(3, 45, 44, sh)
    cv.hline(11, 38, 45, sh)
    cv.rect(13, 41, 36, 44, sh)

    # 2) Rear Horizontal Cedar Carrying Pole (depth-offset higher y=33..35, slightly darker)
    cv.hline(2, 45, 33, wd[1])
    cv.hline(2, 45, 34, cd[3])
    cv.hline(2, 45, 35, wd[2])
    # Gilded brass end-caps (kanagu) on rear pole ends
    for ex in (1, 2, 45, 46):
        cv.vline(ex, 33, 35, yl[3] if ex in (2, 45) else yl[1])
    cv.set(2, 33, yl[4])
    cv.set(45, 33, yl[4])

    # 3) Shrine Base Platform (Daiwa) & Vermilion/Gold Balustrade (Kouran) (x=11..36, y=30..37)
    # 3/4 base platform slab
    cv.rect(11, 31, 36, 36, kr[1])
    cv.hline(11, 36, 31, yl[4])   # gilded upper molding
    cv.hline(12, 35, 32, kr[3])   # glossy black lacquer bevel
    cv.hline(11, 36, 35, yl[3])   # gilded lower trim
    cv.hline(11, 36, 36, kr[0])

    # Gilded veranda railing (kouran) wrapping around the shrine chamber (x=12..35, y=28..31)
    cv.hline(12, 35, 28, yl[5])
    cv.hline(12, 35, 29, og[3])
    for rx in range(13, 35, 3):
        cv.set(rx, 30, yl[4])
        cv.set(rx + 1, 30, kr[1])
    # Tiny miniature gold torii gate centered at front of shrine chamber (x=20..27, y=24..31)

    # 4) Ornate Gold-Gilded & Black-Lacquer Shrine Chamber (Dou) (x=14..33, y=21..30)
    cv.rect(14, 21, 33, 30, kr[1])
    # Gold corner pillars
    for px in (14, 15, 32, 33):
        cv.vline(px, 21, 30, yl[4] if px in (14, 32) else og[3])
    # Intricate gold lattice panels on left & right bays
    for bx0, bx1 in [(16, 19), (28, 31)]:
        cv.rect(bx0, 22, bx1, 29, yl[2])
        for gx in range(bx0, bx1 + 1):
            for gy in range(22, 30):
                if (gx + gy) % 2 == 0:
                    cv.set(gx, gy, yl[4])
                else:
                    cv.set(gx, gy, kr[2])
    # Center sacred double doors + miniature gold Torii in front (x=20..27, y=22..30)
    cv.rect(20, 22, 27, 29, yl[3])
    cv.vline(23, 22, 29, og[2])
    cv.vline(24, 22, 29, yl[5])
    # Miniature vermilion-and-gold torii standing before doors
    cv.hline(19, 28, 23, yl[5])
    cv.hline(20, 27, 25, rd[4])
    cv.vline(21, 24, 30, yl[4])
    cv.vline(26, 24, 30, yl[4])
    # Round gold sacred mirror (kagami) gleaming at center
    cv.rect(23, 25, 24, 26, wh[6])

    # 5) Deep 3/4 Black-Lacquered Pagoda Roof with Gold Ribs (x=8..39, y=9..21)
    # Sculpted curved 4-sided karahafu/yosemune roof showing clear 3/4 top slopes
    for ry in range(9, 21):
        t = (ry - 9) / 11.0
        half_w = int(round(4 + t * 11.5))
        # Sweeping upturned corner eaves (warabite) near bottom of roof (ry=18..20)
        if ry == 18:
            half_w += 2
        elif ry == 19:
            half_w += 3
        elif ry == 20:
            half_w += 1
        x0 = 24 - half_w
        x1 = 23 + half_w

        for x in range(x0, x1 + 1):
            # Glossy black lacquer shading (sunlit left slope kr[3..4], deep right slope kr[1..2])
            if x < 21:
                col = kr[3] if (ry % 3 != 0) else kr[4]
            elif x <= 26:
                col = kr[2]
            else:
                col = kr[1]
            cv.set(x, ry, col)

        # Crisp gold corner hip ribs radiating from roban box to upturned warabite corners
        cv.set(x0, ry, yl[4])
        cv.set(x0 + 1, ry, yl[5] if ry < 19 else og[3])
        cv.set(x1, ry, og[3])
        cv.set(x1 - 1, ry, yl[4])

    # Center golden roof ribs & front curved karahafu gable arch (y=15..21)
    cv.vline(23, 10, 17, yl[4])
    cv.vline(24, 10, 17, og[3])
    cv.hline(10, 37, 20, yl[4])
    cv.hline(12, 35, 21, kr[0])  # deep eave shadow under roof
    # Curved golden karahafu front arch centerpiece (x=19..28, y=16..20)
    cv.hline(20, 27, 17, yl[5])
    cv.hline(19, 28, 18, yl[4])
    cv.rect(21, 18, 26, 20, kr[1])
    cv.rect(22, 18, 25, 19, yl[5])

    # Golden warabite curl scrolls & hanging wind-bells (fura) at all 4 roof corners
    for wx, wy in [(8, 17), (39, 17), (10, 14), (37, 14)]:
        cv.set(wx, wy, yl[5])
        cv.set(wx, wy + 1, yl[4])
        cv.set(wx, wy + 3, yl[5])  # hanging golden bell

    # Square gilded apex pedestal (Roban) at roof peak (x=20..27, y=8..10)
    cv.rect(20, 8, 27, 10, yl[3])
    cv.hline(20, 27, 8, yl[5])
    cv.hline(21, 26, 9, og[3])

    # 6) Gleaming Golden Phoenix Finial (Houou) Crowning the Apex (x=17..30, y=1..8)
    # Outstretched golden wings sweeping high to left (x=17..21) and right (x=26..30)
    wing_pts_left = [
        (17, 2), (18, 2), (18, 3), (19, 3), (19, 4), (20, 4),
        (18, 4), (19, 5), (20, 5), (21, 5), (20, 6), (21, 6),
    ]
    for lx, ly in wing_pts_left:
        rx = 47 - lx
        cv.set(lx, ly, yl[5] if ly <= 3 else yl[4])
        cv.set(rx, ly, yl[4] if ly <= 3 else og[4])
    # Wing underside shadow accents
    cv.set(19, 6, og[2])
    cv.set(28, 6, og[2])
    # Phoenix body, proud chest, head & crest (x=22..25, y=1..7)
    cv.rect(22, 4, 25, 7, yl[4])
    cv.vline(23, 2, 7, yl[5])
    cv.vline(24, 2, 7, yl[4])
    cv.set(23, 1, wh[6])   # brilliant gold crown catchlight
    cv.set(24, 1, yl[5])
    cv.set(22, 2, yl[5])   # beak facing left-front
    cv.set(25, 6, og[3])

    # 7) Crimson Braided Ceremonial Ropes (Kazari-himo) & Knots (draping from roof peak to eaves/poles)
    cv.line(21, 9, 12, 18, rd[4])
    cv.line(26, 9, 35, 18, rd[3])
    # Ornate crimson bow knots & tassels hanging on front left/right of chamber
    for kx in (15, 32):
        cv.rect(kx - 1, 22, kx + 1, 23, rd[4])
        cv.set(kx, 22, wh[6])
        cv.vline(kx, 24, 27, rd[3])
        cv.set(kx, 28, yl[4])

    # 8) Foreground Long Cedar Carrying Pole & Perpendicular Cross-Beams (y=36..43)
    # Cross-beams projecting forward/backward at x=14..16 and x=31..33
    for cx0 in (14, 31):
        cv.rect(cx0, 35, cx0 + 2, 42, cd[4])
        cv.vline(cx0, 35, 42, wd[2])
        cv.vline(cx0 + 1, 35, 42, cd[5])
        cv.vline(cx0 + 2, 35, 42, wd[1])
        # Front brass end-cap (3/4 square cap at y=42..43)
        cv.rect(cx0, 42, cx0 + 2, 43, yl[4])
        cv.set(cx0 + 1, 42, yl[5])

    # Main Front Horizontal Cedar Carrying Beam (x=1..46, y=38..41)
    cv.hline(2, 45, 37, wd[1])
    cv.hline(2, 45, 38, cd[6])  # crisp 3/4 top highlight along entire cedar pole
    cv.hline(2, 45, 39, cd[4])
    cv.hline(2, 45, 40, cd[3])
    cv.hline(2, 45, 41, wd[1])

    # Gilded brass end-caps on front pole tips (x=1..3 and x=44..46)
    for ex0, ex1 in [(1, 3), (44, 46)]:
        cv.rect(ex0, 38, ex1, 41, yl[3])
        cv.hline(ex0, ex1, 38, yl[5])
        cv.hline(ex0, ex1, 40, og[3])

    # White-and-crimson rope lashing knots where front pole crosses cross-beams
    for lx in (14, 31):
        cv.rect(lx, 38, lx + 2, 40, wh[6])
        cv.set(lx + 1, 39, rd[4])
        cv.set(lx + 2, 40, wh[3])

    cv.save("jp-j04-mikoshi-gold")


# ---------------------------------------------------------------------------
# 4. jp-j04-mikoshi-stand (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_mikoshi_stand() -> None:
    """
    Sturdy pair of wooden sawhorse trestle stands draped with red-and-white
    ceremonial cloth prepared to rest a festival mikoshi (48x32, Class C).
    """
    cv = Canvas(48, 32)
    sh = P["asphalt"][1]
    wd = P["wood"]
    cd = P["cedar"]
    rd = P["red"]
    wh = P["white"]
    yl = P["yellow"]
    sw = P["straw"]

    def draw_single_trestle(x0: int, x1: int) -> None:
        # Contact shadow under front & rear legs
        cv.hline(x0 + 1, x1 + 1, 28, sh)
        cv.hline(x0 + 2, x1, 25, sh)

        # Rear depth-offset legs (y=11..25, darker wood[1..3])
        for lx in (x0 + 3, x1 - 4):
            cv.vline(lx, 11, 24, wd[1])
            cv.vline(lx + 1, 11, 24, wd[3])
            cv.vline(lx + 2, 11, 24, wd[0])
        # Rear lower crossbar
        cv.hline(x0 + 4, x1 - 3, 19, wd[2])
        cv.hline(x0 + 4, x1 - 3, 20, wd[1])

        # Front legs (y=12..28, sunlit cedar[3..5], splayed slightly)
        # Left-front leg
        for dy in range(0, 16):
            y = 12 + dy
            lx = x0 + 2 - (1 if dy >= 8 else 0)
            cv.set(lx, y, wd[1])
            cv.set(lx + 1, y, cd[5])
            cv.set(lx + 2, y, cd[3])
            cv.set(lx + 3, y, wd[0])
        # Right-front leg
        for dy in range(0, 16):
            y = 12 + dy
            rx = x1 - 5 + (1 if dy >= 8 else 0)
            cv.set(rx, y, wd[1])
            cv.set(rx + 1, y, cd[4])
            cv.set(rx + 2, y, cd[2])
            cv.set(rx + 3, y, wd[0])
        # Front horizontal brace bar (y=21..23)
        cv.hline(x0 + 2, x1 - 2, 21, wd[1])
        cv.hline(x0 + 2, x1 - 2, 22, cd[4])
        cv.hline(x0 + 2, x1 - 2, 23, wd[1])
        # Foot caps
        cv.hline(x0 + 1, x0 + 4, 28, wd[0])
        cv.hline(x1 - 4, x1 - 1, 28, wd[0])

        # Heavy 3/4 Top Saddle Beam (x0..x1, y=6..11: 3px flat top plane + 2px front face)
        cv.hline(x0, x1, 6, wd[1])
        cv.rect(x0 + 1, 7, x1 - 1, 9, cd[5])
        cv.hline(x0 + 1, x1 - 1, 9, cd[6])   # 1px sunlit front edge
        cv.hline(x0 + 1, x1 - 1, 10, cd[3])  # front face
        cv.hline(x0, x1, 11, wd[1])
        cv.vline(x0, 6, 11, wd[1])
        cv.vline(x1, 6, 11, wd[0])
        # Straw cushion pads on left & right ends of saddle beam to protect mikoshi poles
        for px in (x0 + 2, x1 - 4):
            cv.rect(px, 6, px + 2, 10, sw[4])
            cv.hline(px, px + 2, 6, sw[5])
            cv.vline(px + 1, 6, 10, rd[3])

        # Draped Ceremonial Kohaku Pleated Cloth over center of beam (x0+3..x1-3, y=7..19)
        cx0, cx1 = x0 + 4, x1 - 4
        # Top wrap across the 3/4 beam surface (y=7..9)
        for x in range(cx0, cx1 + 1):
            is_r = (((x - cx0) // 2) % 2 == 0)
            cv.vline(x, 7, 9, rd[4] if is_r else wh[6])
            cv.set(x, 9, rd[5] if is_r else wh[6])
        # Vertical hanging front skirt (y=10..19)
        draw_kohaku_skirt(cv, cx0 - 1, 10, cx1 + 1, 19, stripe_w=2, top_shadow=False, gold_cord=True)

    # Left and Right Trestle Stands (paired cleanly across 48x32)
    draw_single_trestle(3, 21)
    draw_single_trestle(26, 44)

    # Ceremonial twisted red-and-white Kohaku rope & white shide zigzags linking the two stands
    for x in range(19, 29):
        ry = 12 + (1 if 22 <= x <= 25 else 0)
        cv.set(x, ry, rd[4] if (x % 2 == 0) else wh[6])
        cv.set(x, ry + 1, rd[2] if (x % 2 == 0) else wh[3])
    # Two crisp paper shide lightning zigzags hanging in center gap
    for sx in (21, 25):
        cv.set(sx, 14, wh[6])
        cv.set(sx + 1, 15, wh[5])
        cv.set(sx, 16, wh[6])
        cv.set(sx + 1, 17, wh[4])

    cv.save("jp-j04-mikoshi-stand")


# ---------------------------------------------------------------------------
# 5. jp-j04-dashi-float-sm (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------

def gen_dashi_float_sm() -> None:
    """
    Ornate wooden-wheeled Japanese festival parade float (dashi) decorated with
    crimson brocade curtains, gilded trim, and glowing paper lanterns (48x48, Class A).
    """
    cv = Canvas(48, 48)
    sh = P["asphalt"][1]
    kw = P["kawara"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    kr = P["kuro"]

    # 1) Ground contact shadow
    cv.rect(7, 42, 42, 46, sh)
    cv.hline(3, 12, 45, sh)

    # 2) Heavy Wooden Chassis Underframe & Rear Wheel Hints (y=36..44)
    cv.rect(8, 37, 39, 41, dw[1])
    # Rear axle wheels peeking slightly higher/darker behind front wheels
    for wcx in (16, 35):
        cv.ellipse_fill(wcx, 39.5, 4.0, 4.0, dw[2])

    # 3) Main Float Deck & Ornate Crimson Brocade Curtain (Mizuhiki / Kemaku)
    # 3/4 Middle Wooden Platform Deck Ledge & Gilded Balustrade (x=7..40, y=23..28)
    draw_wood_plank_top(cv, 7, 23, 40, 27)
    # Gilded railing along deck perimeter (y=24..27)
    cv.hline(7, 40, 24, yl[5])
    cv.hline(7, 40, 27, yl[4])
    for rx in range(8, 40, 3):
        cv.vline(rx, 25, 26, yl[3])
        cv.set(rx + 1, 25, rd[3])

    # Rich Crimson Embroidered Brocade Curtain Skirt (x=8..39, y=28..38)
    cv.hline(8, 39, 28, mp[0])  # eave shadow under deck ledge
    cv.rect(8, 29, 39, 37, rd[2])
    cv.vline(8, 28, 38, mp[0])
    cv.vline(39, 28, 38, mp[0])
    # Vertical brocade pleat shading
    for x in range(9, 39):
        if x % 5 == 0:
            cv.vline(x, 29, 37, mp[2])
        elif x % 5 == 2:
            cv.vline(x, 29, 37, rd[3])
    # Gold wave & cloud embroidery across crimson brocade + golden bottom fringe (y=38)
    cv.hline(9, 38, 29, yl[4])
    for gx in range(11, 37, 6):
        cv.hline(gx, gx + 2, 33, yl[4])
        cv.set(gx + 1, 32, yl[5])
        cv.set(gx + 3, 34, og[4])
        cv.set(gx + 4, 34, yl[3])
    # Golden tassel fringe at y=37..38
    for x in range(9, 39):
        cv.set(x, 37, yl[4] if (x % 2 == 0) else og[3])
        cv.set(x, 38, yl[5] if (x % 2 == 0) else mp[1])

    # 4) Four Heavy Spoked Wooden Festival Wheels (foreground left x=9..17 & right x=29..37, y=37..45)
    for wcx in (13, 33):
        # Outer dark iron-bound wood rim
        cv.ellipse_fill(wcx, 41.0, 4.6, 4.6, dw[0])
        cv.ellipse_fill(wcx, 41.0, 3.7, 3.7, cd[3])
        # Inner dark wheel cutouts + cross wooden spokes
        cv.ellipse_fill(wcx, 41.0, 2.5, 2.5, dw[1])
        cv.hline(wcx - 3, wcx + 3, 41, cd[4])
        cv.vline(wcx, 38, 44, cd[4])
        # Sunlit top rim arc & gleaming brass axle hub
        cv.hline(wcx - 2, wcx + 2, 37, cd[5])
        cv.rect(wcx - 1, 40, wcx + 1, 42, yl[4])
        cv.set(wcx, 41, yl[5])

    # Braided white-and-red pull ropes (hikizuna) coiled/extending neatly at front-left base
    cv.line(9, 40, 3, 44, wh[5])
    cv.line(10, 41, 4, 44, rd[3])
    cv.hline(2, 5, 44, wh[6])
    cv.set(3, 44, rd[4])

    # 5) Upper Canopy Pillars, Sacred Taiko/Ornament Interior & Glowing Paper Lanterns (y=13..25)
    # Dark interior depth behind pillars
    cv.rect(11, 14, 36, 23, wd[1])
    # Festive red-white backdrop & golden taiko drum visible inside upper stage
    draw_kohaku_skirt(cv, 14, 15, 33, 22, stripe_w=2, top_shadow=True, gold_cord=False)
    cv.ellipse_fill(23.5, 19.5, 3.5, 3.2, wd[2])
    cv.ellipse_fill(23.5, 19.5, 2.6, 2.4, P["cream"][5])
    cv.set(23, 19, rd[3])
    cv.set(24, 20, rd[3])

    # 4 Crimson-lacquered corner pillars with gold collars
    for px in (10, 36):
        cv.vline(px, 13, 24, rd[2])
        cv.vline(px + 1, 13, 24, rd[4])
        cv.hline(px, px + 1, 15, yl[4])
        cv.hline(px, px + 1, 22, yl[4])

    # Hanging row of glowing red-and-white Chochin paper lanterns under eaves (y=13..18)
    for lx, is_r in [(8, True), (15, False), (23, True), (32, False), (39, True)]:
        draw_chochin(cv, lx, 13, red_body=is_r, small=True)

    # 6) Class A Deep 3/4 Hipped Kawara & Gilded Canopy Roof (x=5..42, y=2..13, 9px top plane!)
    for ry in range(3, 12):
        inset = max(0, (10 - ry) // 2)
        x0 = 6 + inset
        x1 = 41 - inset
        if ry in (10, 11):
            x0 -= 1
            x1 += 1
        for x in range(x0, x1 + 1):
            if x < 24:
                c = kw[4] if ((x - x0) % 3 == 0) else kw[3]
            else:
                c = kw[3] if ((x - x0) % 3 == 0) else kw[2]
            cv.set(x, ry, c)
        # Gilded roof hip edges
        cv.set(x0, ry, yl[4])
        cv.set(x1, ry, og[3])

    # Golden roof ridge & sun-crest finial (y=2..4, x=15..32)
    cv.hline(14, 33, 3, yl[4])
    cv.hline(15, 32, 2, kw[1])
    cv.rect(22, 1, 25, 3, yl[5])
    cv.set(23, 1, wh[6])

    # Crimson & gold front eave beam + central golden karahafu crest (y=11..12)
    cv.hline(5, 42, 11, yl[4])
    cv.hline(6, 41, 12, rd[3])
    cv.rect(21, 9, 26, 12, yl[4])
    cv.rect(22, 10, 25, 11, rd[3])
    cv.hline(23, 24, 10, wh[6])

    cv.save("jp-j04-dashi-float-sm")


# ---------------------------------------------------------------------------
# 6. jp-j04-taiko-drum-lg (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_taiko_drum_lg() -> None:
    """
    Grand festival wooden taiko barrel drum with white stretched leather head,
    crimson tomoye crest, and pair of thick wooden bachi drumsticks on stand (32x32, Class C).
    """
    cv = Canvas(32, 32)
    sh = P["asphalt"][1]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    kr = P["kuro"]

    # 1) Ground contact shadow
    cv.ellipse_fill(16.5, 28.0, 11.5, 2.5, sh)

    # 2) Rear Stand Legs (depth-offset higher y=17..26, darker wood)
    cv.rect(7, 18, 9, 26, dw[2])
    cv.rect(22, 18, 24, 26, dw[1])
    cv.hline(8, 23, 22, dw[2])

    # 3) Grand 3/4 Barrel Drum Body (Zelkova wood barrel tilted slightly back-left -> front-right)
    # Back/top rounded barrel cylinder (showing clear 3/4 top wood staves y=3..18, x=5..25)
    for y in range(3, 22):
        for x in range(4, 27):
            # Barrel union: back ellipse centered at (14.0, 11.5), front head centered at (16.5, 13.5)
            d_back = ((x - 13.5) / 8.8) ** 2 + ((y - 11.2) / 8.2) ** 2
            d_mid = ((x - 15.0) / 9.4) ** 2 + ((y - 12.3) / 8.7) ** 2
            if d_back <= 1.0 or d_mid <= 1.0:
                # Edge outline
                if d_back > 0.84 and d_mid > 0.84:
                    cv.set(x, y, dw[1])
                else:
                    # Rich curved horizontal wood-stave shading (bright top-left, warm mid, deep bottom)
                    if y <= 6:
                        c = cd[5] if x < 17 else cd[4]
                    elif y <= 10:
                        c = cd[4] if (y % 2 == 0) else wd[4]
                    elif y <= 15:
                        c = wd[3] if (y % 2 == 0) else wd[4]
                    else:
                        c = wd[2] if x < 16 else wd[1]
                    cv.set(x, y, c)

    # Top heavy iron carrying ring (kan) & brass boss on barrel crown (x=13..16, y=3..5)
    cv.rect(13, 3, 16, 4, kr[2])
    cv.set(14, 3, yl[4])
    cv.set(15, 4, kr[4])

    # Festive red-and-white ceremonial twisted cord & bow draped over top of drum
    for x in range(8, 22):
        ry = 5 + (1 if (x < 10 or x > 19) else 0)
        cv.set(x, ry, rd[4] if (x % 2 == 0) else wh[6])
    cv.rect(11, 5, 13, 7, rd[3])
    cv.set(12, 6, wh[6])

    # 4) Stretched White Cowhide Drumhead (front-facing 3/4 ellipse cx=16.8, cy=13.5, rx=7.8, ry=7.8)
    for y in range(5, 23):
        for x in range(8, 26):
            d = ((x - 16.8) / 7.8) ** 2 + ((y - 13.5) / 7.8) ** 2
            if d <= 1.0:
                if d > 0.82:
                    cv.set(x, y, dw[1])
                elif d > 0.65:
                    # Leather wrap collar with iron tacks (byou)
                    cv.set(x, y, cr[3] if y > 13 else cr[4])
                else:
                    # Taut drumhead face with subtle top-left sheen
                    cv.set(x, y, wh[6] if (x + y < 30) else cr[5])

    # Ring of black iron tacks (byou) around drumhead perimeter
    for ang_deg in range(0, 360, 30):
        rad = math.radians(ang_deg)
        tx = int(round(16.8 + 6.7 * math.cos(rad)))
        ty = int(round(13.5 + 6.7 * math.sin(rad)))
        cv.set(tx, ty, kr[1])

    # Bold Crimson Mitsudomoe (three-comma festival crest) painted on the drumhead
    tomoe_red = [
        (16, 10), (17, 10), (18, 11), (17, 11),
        (13, 14), (14, 14), (14, 15), (15, 15),
        (19, 14), (20, 14), (19, 15), (18, 16),
        (16, 13), (17, 13),
    ]
    for tx, ty in tomoe_red:
        cv.set(tx, ty, rd[3])
    for tx, ty in [(16, 11), (14, 13), (19, 13)]:
        cv.set(tx, ty, rd[4])

    # 5) Carved Wooden Foreground X-Cradle Stand & Pair of Bachi Drumsticks (y=19..29)
    # Crossed front legs (x=5..10 and x=21..26, y=19..29)
    for lx0 in (6, 22):
        cv.rect(lx0, 19, lx0 + 2, 28, cd[4])
        cv.vline(lx0, 19, 28, wd[1])
        cv.vline(lx0 + 1, 19, 28, cd[5])
        cv.vline(lx0 + 2, 19, 28, wd[1])
        cv.hline(lx0 - 1, lx0 + 3, 28, dw[1])

    # Horizontal front cradle crossbar (x=6..25, y=24..26)
    cv.hline(6, 25, 24, wd[1])
    cv.hline(6, 25, 25, cd[5])
    cv.hline(6, 25, 26, wd[2])
    # Brass corner fittings
    cv.set(7, 25, yl[4])
    cv.set(23, 25, yl[4])

    # Pair of thick pale-hinoki Bachi drumsticks resting angled across front tray (y=22..27)
    # Stick 1 & Stick 2
    cv.line(10, 26, 20, 22, cr[6])
    cv.line(10, 27, 20, 23, cd[5])
    cv.line(12, 27, 22, 23, wh[6])
    cv.line(12, 28, 22, 24, cr[4])
    # Crimson grip tassels at left handle ends
    cv.set(10, 26, rd[4])
    cv.set(12, 27, rd[4])

    cv.save("jp-j04-taiko-drum-lg")


# ---------------------------------------------------------------------------
# 7. jp-j04-kohaku-tent (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------

def gen_kohaku_tent() -> None:
    """
    Classic Japanese festival headquarters white canopy tent skirted with festive
    red-and-white striped kohaku bunting, folding table, and megaphone (no baked-in person)
    (64x48, Class A).
    """
    cv = Canvas(64, 48)
    sh = P["asphalt"][1]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    sl = P["steel"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]

    # 1) Ground contact shadow
    cv.rect(5, 42, 60, 45, sh)
    cv.rect(13, 44, 52, 46, sh)

    # 2) Shaded Tent Interior & Rear/Side Kohaku Bunting Enclosure (x=5..58, y=18..38)
    cv.rect(6, 19, 57, 36, P["pavement"][1])  # shaded interior floor/air depth
    # Rear & inner side walls hung with pleated Kohaku red-and-white curtain (y=19..33)
    draw_kohaku_skirt(cv, 6, 19, 57, 33, stripe_w=3, top_shadow=True, gold_cord=False)
    # Darken interior kohaku top 3 rows under canopy eave for strong 3/4 spatial depth
    for y in range(19, 22):
        for x in range(7, 57):
            r, g, b, _ = cv.get(x, y)
            cv.set(x, y, rd[1] if r > g + 25 else cw[1])

    # Interior backstage props visible behind front desk (stacked cardboard supply boxes & water jug on right)
    cv.rect(45, 25, 53, 32, cd[4])
    cv.hline(45, 53, 25, cd[6])
    cv.hline(45, 53, 28, wd[2])
    cv.rect(9, 25, 16, 32, P["blue"][4])  # blue festival cooler box inside left
    cv.hline(9, 16, 25, wh[6])
    cv.hline(9, 16, 26, wh[4])

    # 3) Four Galvanized Steel Pipe Tent Legs (front legs x=5..6, x=57..58, y=19..43)
    for lx in (5, 57):
        cv.vline(lx, 19, 43, sl[5])
        cv.vline(lx + 1, 19, 43, sl[2])
        # Sandbag weight wrapped around base of tent leg (y=39..43)
        cv.rect(lx - 1, 40, lx + 2, 43, P["straw"][4])
        cv.hline(lx - 1, lx + 2, 40, P["straw"][5])
        cv.hline(lx - 1, lx + 2, 43, wd[1])

    # Warm glowing bare festival bulbs strung under front tent beam (y=19..21)
    cv.hline(7, 56, 19, kr[1])
    for bx in (13, 22, 32, 41, 50):
        cv.set(bx, 20, yl[5])
        cv.set(bx, 21, og[4])

    # 4) Class A Pitched White Festival Canopy Roof (x=3..60, y=2..18 — 13px deep 3/4 roof!)
    # Hipped/gabled white vinyl event tent roof tapering from ridge (x=15..48, y=2) to eaves (x=3..60, y=14)
    for ry in range(2, 15):
        t = (ry - 2) / 12.0
        inset = int(round((1.0 - t) * 12))
        x0 = 3 + inset
        x1 = 60 - inset
        for x in range(x0, x1 + 1):
            # Left triangular hip facet, center sunlit front slope, right shaded hip facet
            if x == x0 or x == x1:
                c = cw[0]
            elif x - x0 <= 2:
                c = wh[6]  # crisp sunlit left hip seam
            elif x1 - x <= 2:
                c = cw[2]  # shaded right hip seam
            elif x < 15 + int((1 - t) * 2):
                c = wh[5]
            elif x > 48 - int((1 - t) * 2):
                c = cw[3]
            else:
                # Subtle canvas panel seams on broad 3/4 front roof slope
                if x in (24, 39):
                    c = cw[3]
                elif ry <= 5:
                    c = wh[6]
                elif ry <= 10:
                    c = wh[5]
                else:
                    c = cw[4]
            cv.set(x, ry, c)
    # Top ridge seam & 2 steel apex finials
    cv.hline(15, 48, 2, cw[1])
    cv.hline(16, 47, 3, wh[6])
    cv.set(16, 1, sl[4])
    cv.set(47, 1, sl[4])

    # Front Hanging White Tent Valance (x=3..60, y=15..18) with Red/White 「本部」 HQ Sign Banner
    cv.hline(3, 60, 14, cw[2])
    cv.rect(3, 15, 60, 18, wh[5])
    cv.vline(3, 14, 18, cw[0])
    cv.vline(60, 14, 18, cw[0])
    # Scalloped bottom trim & subtle vertical panel ticks
    for x in range(4, 60):
        cv.set(x, 18, cw[2] if (x % 4 == 0) else cw[3])
        if x % 8 == 0:
            cv.vline(x, 15, 17, cw[3])

    # Crisp crimson-bordered 「祭り本部」 headquarters banner centered on valance (x=21..42, y=14..18)
    cv.rect(21, 14, 42, 18, rd[3])
    cv.rect(22, 15, 41, 17, wh[6])
    # Pixel kanji-like strokes for 「本 部」 in crimson + red festival sun dot
    cv.set(24, 16, rd[4])
    for kx in (27, 28, 29, 31, 33, 34, 36, 37, 39):
        cv.set(kx, 16, rd[2])
    for kx in (28, 33, 37):
        cv.set(kx, 15, rd[3])
        cv.set(kx, 17, rd[3])

    # 5) Foreground Headquarters Folding Table (x=12..51, y=28..44 — NO PERSON!)
    # 6px deep 3/4 white cloth-draped tabletop (y=28..33)
    cv.hline(12, 51, 28, cw[1])
    cv.rect(13, 29, 50, 32, wh[5])
    cv.hline(13, 50, 30, wh[6])
    # Red ceremonial runner stripe along front edge of tabletop
    cv.hline(13, 50, 33, rd[4])
    cv.vline(12, 28, 44, mp_dark := P["maple"][0])
    cv.vline(51, 28, 44, mp_dark)

    # Pleated Kohaku red-and-white table skirt across front of desk (x=12..51, y=34..44)
    draw_kohaku_skirt(cv, 12, 34, 51, 44, stripe_w=3, top_shadow=True, gold_cord=True)

    # Rich Storytelling Props on the 3/4 Tabletop (NO PERSON):
    # (a) Classic Red-and-White Handheld Festival Megaphone (x=15..22, y=26..31)
    cv.rect(15, 28, 17, 30, rd[3])       # rear battery grip
    cv.set(16, 31, rd[1])                # pistol handle
    cv.rect(18, 27, 21, 30, wh[6])       # flared white horn cone
    cv.vline(21, 26, 31, rd[4])          # bright red front horn rim
    cv.vline(22, 27, 30, kr[2])          # dark horn mouth interior

    # (b) Stack of festival map flyers & wooden clipboard (x=25..34, y=29..32)
    cv.rect(25, 29, 29, 31, yl[5])
    cv.hline(26, 28, 30, rd[3])
    cv.rect(31, 29, 35, 32, cd[4])
    cv.rect(32, 30, 34, 31, wh[6])

    # (c) Metal cash/stamp box & gooseneck desk mic + paper uchiwa fan (x=38..48, y=26..32)
    cv.rect(38, 28, 42, 31, P["blue"][3])
    cv.hline(38, 42, 28, P["blue"][5])
    cv.set(40, 30, yl[4])
    # Desk mic stand
    cv.set(45, 31, kr[1])
    cv.vline(45, 27, 30, sl[3])
    cv.set(44, 26, kr[2])
    # Round red/white uchiwa fan lying flat at right corner
    cv.rect(47, 29, 49, 31, rd[4])
    cv.set(48, 30, wh[6])
    cv.set(46, 31, cd[5])

    cv.save("jp-j04-kohaku-tent")


# ---------------------------------------------------------------------------
# 8. jp-j04-matsuri-arch (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_matsuri_arch() -> None:
    """
    Grand Japanese summer festival entrance timber archway topped with a glowing
    crimson '祭' banner and hanging red-white paper lanterns.
    STRICT RULE: Keep center walk-through cleanly alpha=0!
    """
    cv = Canvas(64, 48)
    sh = P["asphalt"][1]
    wd = P["wood"]
    cd = P["cedar"]
    kw = P["kawara"]
    rd = P["red"]
    wh = P["white"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["stone"]
    kr = P["kuro"]

    # 1) Twin Festive Timber Pillars (Left x=6..13, Right x=50..57) — center x=14..49 stays wide open!
    for side_idx, px0 in enumerate((7, 51)):
        px1 = px0 + 5  # 6px sturdy pillar shaft (7..12 and 51..56)

        # Ground contact shadow ONLY under each pillar base (never crossing center walk-through!)
        cv.rect(px0 - 2, 44, px1 + 3, 46, sh)

        # Timber pillar shaft (y=11..39) wrapped in festive red-and-white spiral Kohaku cloth
        for y in range(11, 40):
            for x in range(px0, px1 + 1):
                stripe = ((y + (x - px0) // 2) // 3) % 2
                if x == px0:
                    c = wd[1]
                elif x == px1:
                    c = wd[0]
                elif stripe == 0:
                    c = rd[4] if x <= px0 + 2 else rd[2]
                else:
                    c = wh[6] if x <= px0 + 2 else wh[4]
                cv.set(x, y, c)

        # Cedar timber collar rings at top and bottom of cloth wrap
        for cy in (12, 13, 37, 38):
            cv.hline(px0, px1, cy, cd[4] if cy % 2 == 0 else wd[2])
            cv.set(px0 + 1, cy, cd[5])

        # Weighted wooden festival pillar box / stone base (x=px0-2 .. px1+2, y=38..45)
        bx0, bx1 = px0 - 2, px1 + 2  # Left: 5..14, Right: 49..58 (Center x=15..48 is 34px wide!)
        # 3px 3/4 top rim of box base (y=38..40)
        cv.hline(bx0, bx1, 38, wd[1])
        cv.hline(bx0 + 1, bx1 - 1, 39, cd[5])
        cv.hline(bx0 + 1, bx1 - 1, 40, cd[6])
        # Front box face with Kohaku mini emblem & dark iron straps (y=41..44)
        cv.rect(bx0, 41, bx1, 44, cd[3])
        cv.vline(bx0, 38, 45, wd[1])
        cv.vline(bx1, 38, 45, wd[0])
        cv.hline(bx0 + 1, bx1 - 1, 42, kr[1])
        cv.hline(bx0, bx1, 45, wd[0])

        # Outer side lantern bracket + hanging glowing chochin outside each pillar
        if side_idx == 0:
            cv.hline(2, 6, 13, cd[4])
            cv.line(4, 14, 6, 17, wd[2])
            draw_chochin(cv, 3, 14, red_body=True, small=False)
        else:
            cv.hline(57, 61, 13, cd[4])
            cv.line(59, 14, 57, 17, wd[2])
            draw_chochin(cv, 60, 14, red_body=True, small=False)

        # Diagonal interior timber corbel brace at upper corner (y=13..18, only 3px inward)
        if side_idx == 0:
            cv.line(13, 17, 16, 13, cd[4])
            cv.line(13, 18, 17, 13, wd[2])
        else:
            cv.line(50, 17, 47, 13, cd[4])
            cv.line(50, 18, 46, 13, wd[2])

    # 2) Archway Upper Crossbeam & 3/4 Tiled Lintel Roof Cap (x=2..61, y=3..13)
    # 5px 3/4 kawara roof cap spanning across the entire top lintel (y=3..7)
    for ry in range(3, 8):
        inset = max(0, 6 - ry)
        x0 = 2 + inset
        x1 = 61 - inset
        if ry == 7:
            x0, x1 = 2, 61
        tone = kw[4] if ry in (4, 5) else kw[2]
        cv.hline(x0, x1, ry, tone)
        cv.set(x0, ry, kw[1])
        cv.set(x1, ry, kw[0])
        if 4 <= ry <= 6:
            for tx in range(x0 + 2, x1 - 1, 3):
                cv.set(tx, ry, kw[5])
                cv.set(tx + 1, ry, kw[1])
    # Golden ridge trim along lintel roof
    cv.hline(5, 58, 3, kw[0])
    cv.hline(6, 57, 4, yl[4])

    # Heavy Cedar Crossbeam & Kohaku Striped Fascia Banner (x=4..59, y=8..12)
    cv.hline(3, 60, 8, cd[5])
    for y in range(9, 12):
        for x in range(4, 60):
            is_r = (((x + y) // 3) % 2 == 0)
            cv.set(x, y, rd[3] if is_r else wh[5])
    cv.hline(4, 59, 12, wd[0])

    # Warm glowing bare bulbs dotted along the crossbeam (y=8)
    for bx in range(7, 58, 5):
        if 21 <= bx <= 42:
            continue
        cv.set(bx, 8, yl[5])

    # 3) Grand Glowing Crimson & Gold 「祭」 Centerpiece Signboard (x=21..42, y=1..13)
    # 3/4 gilded wooden frame box (2px top edge y=1..2 + front plaque y=3..13)
    cv.rect(21, 1, 42, 2, yl[4])
    cv.hline(21, 42, 1, wd[1])
    cv.hline(22, 41, 2, yl[5])
    cv.rect(21, 3, 42, 13, yl[4])
    cv.vline(21, 2, 13, wd[1])
    cv.vline(42, 2, 13, wd[0])
    cv.hline(21, 42, 13, wd[0])
    # Glowing crimson sign face inside gold frame (x=23..40, y=4..12)
    cv.rect(23, 4, 40, 12, rd[3])
    cv.rect(24, 5, 39, 11, rd[4])
    # Corner gold studs & side wave flourishes
    for gx, gy in [(23, 4), (40, 4), (23, 12), (40, 12)]:
        cv.set(gx, gy, yl[5])
    # Left & right decorative gold festival crests flanking center kanji
    for sx in (25, 38):
        cv.vline(sx, 6, 10, yl[4])
        cv.set(sx, 8, wh[6])

    # Crisp, bold pixel Kanji 「祭」 centered at x=28..35, y=5..11 in glowing white/cream
    # Clean 1px crimson breathing room at y=4 and y=12 so the character reads crisply
    matsuri_kanji = [
        # Top-left (夕) & Top-right (又)
        (29, 5), (30, 5), (33, 5), (34, 5),
        (28, 6), (30, 6), (34, 6),
        (29, 7), (31, 7), (32, 7), (33, 7),
        # Altar horizontal strokes (示)
        (28, 8), (29, 8), (30, 8), (31, 8), (32, 8), (33, 8), (34, 8), (35, 8),
        (31, 9), (32, 9),
        (29, 10), (31, 10), (32, 10), (34, 10),
        (28, 11), (31, 11), (35, 11),
    ]
    for kx, ky in matsuri_kanji:
        cv.set(kx, ky, rd[1])  # first pass: 1px right shadow offset
    for kx, ky in matsuri_kanji:
        if kx + 1 <= 39:
            cv.set(kx + 1, ky, rd[1])
    for kx, ky in matsuri_kanji:
        cv.set(kx, ky, wh[6])

    # 4) Row of Hanging Red-and-White Chochin Lanterns under Lintel (y=13..18 ONLY)
    # Center span x=16..47 below y=18 remains 100% transparent (alpha=0)!
    for lx, is_r in [(18, True), (24, False), (31, True), (39, False), (45, True)]:
        draw_chochin(cv, lx, 13, red_body=is_r, small=True)

    # Explicit safety guarantee: clear center walk-through (x=16..47, y=19..47) to alpha=0
    for y in range(19, 48):
        for x in range(16, 48):
            cv.set(x, y, CLEAR)

    cv.save("jp-j04-matsuri-arch")


# ---------------------------------------------------------------------------
# 9. jp-j04-donation-board (64x32, 4x2, Class B)
# ---------------------------------------------------------------------------

def gen_donation_board() -> None:
    """
    Authentic Japanese neighborhood matsuri wooden sponsor signboard (Houno-ban)
    lined neatly with rows of vertical pale-wood donor name plaques and glowing
    top bulb strip (64x32, Class B).
    """
    cv = Canvas(64, 32)
    sh = P["asphalt"][1]
    wd = P["wood"]
    cd = P["cedar"]
    kw = P["kawara"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    kr = P["kuro"]
    st = P["stone"]

    # 1) Ground contact shadow under support legs
    for lx in (6, 30, 54):
        cv.rect(lx - 1, 29, lx + 5, 30, sh)
    cv.hline(8, 57, 29, sh)

    # 2) Rear Depth-Offset Stabilizer Braces & Front Timber Legs (y=25..30)
    for lx in (7, 30, 54):
        # Rear stabilizer foot (higher & darker, shifted +2px right/-2px up)
        cv.rect(lx + 2, 24, lx + 4, 27, wd[1])
        # Front sturdy post leg + stone foot pad
        draw_timber_post(cv, lx, 25, 29, w=3, dark=False)
        cv.hline(lx - 1, lx + 3, 29, st[4])
        cv.hline(lx - 1, lx + 3, 30, st[2])

    # 3) Class B Signboard Housing & 5px Deep 3/4 Pitched Roof Hood (x=3..60, y=2..26)
    # 5px 3/4 pitched dark-copper/kawara rain hood on top (y=2..6) + 1px cedar eave lip (y=7)
    for ry in range(2, 7):
        inset = max(0, 5 - ry)
        x0 = 3 + inset
        x1 = 60 - inset
        c = kw[4] if ry in (3, 4) else kw[2]
        cv.hline(x0, x1, ry, c)
        cv.set(x0, ry, kw[1])
        cv.set(x1, ry, kw[0])
        for tx in range(x0 + 3, x1 - 2, 4):
            cv.set(tx, ry, kw[5])
    cv.hline(6, 57, 2, kw[0])
    cv.hline(3, 60, 7, cd[5])  # crisp 1px front eave edge

    # Main Cedar Signboard Frame (x=5..58, y=8..25)
    cv.rect(5, 8, 58, 25, wd[1])
    cv.vline(5, 8, 25, wd[1])
    cv.vline(6, 8, 25, cd[4])
    cv.vline(57, 8, 25, cd[3])
    cv.vline(58, 8, 25, wd[0])
    cv.hline(5, 58, 25, cd[4])
    cv.hline(5, 58, 26, wd[0])

    # Glowing Top Bare-Bulb Illumination Strip under Roof Eave (x=7..56, y=8..9)
    cv.hline(7, 56, 8, wd[0])
    for bx in range(9, 56, 5):
        cv.set(bx, 8, wh[6])
        cv.set(bx, 9, yl[5])
        cv.set(bx - 1, 9, og[4])
        cv.set(bx + 1, 9, og[4])

    # Festive Red-and-White Kohaku Header Trim + Center Golden 「御奉納」 Title Plaque (y=10..11)
    for x in range(7, 57):
        is_r = (((x - 7) // 3) % 2 == 0)
        cv.set(x, 10, rd[3] if is_r else wh[5])
        cv.set(x, 11, rd[2] if is_r else wh[3])
    # Center header title plate (x=25..38, y=9..12)
    cv.rect(25, 9, 38, 12, yl[4])
    cv.rect(26, 10, 37, 11, kr[1])
    for tx in (28, 30, 32, 33, 35):
        cv.set(tx, 10, yl[5])
        cv.set(tx, 11, wh[6])

    # 4) Two Neat Tiers of Vertical Pale-Hinoki Donor Name Plaques (Fuda 木札)
    # Tier 1: y=13..18 (6px tall), Tier 2: y=20..24 (5px tall)
    # 12 distinct 3px-wide pale hinoki plaques per row (4px pitch across x=8..55), NO checkerboard noise!
    cv.hline(7, 56, 19, cd[3])  # middle horizontal wooden rail dividing the 2 plaque rows
    for tier_idx, (py0, py1) in enumerate([(13, 18), (20, 24)]):
        for i, fx in enumerate(range(8, 55, 4)):
            # 3px wide vertical pale-wood plaque (fx..fx+2) + 1px dark cedar groove (fx+3)
            is_vip = (tier_idx == 0 and i in (0, 5, 6, 11))
            cv.vline(fx, py0, py1, cr[6])
            cv.vline(fx + 1, py0, py1, wh[6] if is_vip else cr[5])
            cv.vline(fx + 2, py0, py1, cr[4])

            # Top red "祝 / 金" donation header mark (gold crown for VIP sponsors)
            if is_vip:
                cv.hline(fx, fx + 2, py0, yl[4])
                cv.set(fx + 1, py0 + 1, rd[3])
                ink_y0 = py0 + 2
            else:
                cv.set(fx + 1, py0, rd[3])
                ink_y0 = py0 + 1

            # Clean centered vertical calligraphy column down the middle pixel (fx+1) only!
            for gy in range(ink_y0, py1):
                # Varied realistic kanji stroke density per donor name without checkerboard artifacts
                if (gy + i) % 3 == 0:
                    cv.set(fx + 1, gy, wd[2])
                else:
                    cv.set(fx + 1, gy, wd[1])

    # Tiny decorative red-white paper flower rosettes at top-left & top-right corners of frame
    for rx in (7, 56):
        cv.set(rx, 10, rd[4])
        cv.set(rx, 11, wh[6])

    cv.save("jp-j04-donation-board")


# ---------------------------------------------------------------------------
# 10. jp-j04-pa-speaker-pole (16x64, 1x4, Class C)
# ---------------------------------------------------------------------------

def gen_pa_speaker_pole() -> None:
    """
    Tall festival bamboo-and-steel PA pole topped with twin white horn speakers
    broadcasting Bon-Odori music and stringing warm bare bulbs (16x64, Class C).
    """
    cv = Canvas(16, 64)
    sh = P["asphalt"][1]
    md = P["midori"]
    fl = P["foliage"]
    sl = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["stone"]
    sw = P["straw"]
    kr = P["kuro"]

    # 1) Ground contact shadow (down-right)
    cv.ellipse_fill(8.5, 60.5, 5.5, 2.2, sh)

    # 2) 3/4 Weighted Concrete Block & Sandbag Collar Base (x=3..12, y=53..61)
    # Concrete base front body (y=56..60) + elliptical 3/4 top cap (y=53..56)
    cv.rect(3, 55, 12, 60, st[2])
    cv.hline(4, 11, 61, st[1])
    cv.vline(3, 55, 60, st[1])
    cv.vline(12, 55, 60, st[0])
    for x in range(4, 10):
        cv.vline(x, 56, 60, st[3] if x >= 7 else st[4])
    # 3/4 Top plane of concrete base (4px deep y=53..56)
    cv.hline(4, 11, 53, st[1])
    cv.rect(4, 54, 11, 55, st[5])
    cv.hline(4, 10, 56, st[6])
    # Tan sandbag tied neatly around pole socket (x=5..10, y=51..54)
    cv.rect(5, 51, 10, 54, sw[4])
    cv.hline(5, 10, 51, sw[5])
    cv.hline(5, 10, 53, rd[3])  # red tie cord

    # 3) Tall Festival Bamboo & Galvanized Steel Pole Shaft (x=6..9, y=4..52)
    # Lower galvanized steel clamp sleeve (y=42..51)
    for y in range(42, 52):
        cv.set(6, y, sl[1])
        cv.set(7, y, sl[5])
        cv.set(8, y, sl[3])
        cv.set(9, y, sl[1])
    cv.hline(5, 10, 42, sl[4])
    cv.hline(5, 10, 47, sl[4])

    # Mid-section festive Red-and-White diagonal Kohaku spiral tape wrap (y=28..41)
    for y in range(28, 42):
        is_r = ((y // 2) % 2 == 0)
        cv.set(6, y, rd[1] if is_r else cw[1])
        cv.set(7, y, rd[4] if is_r else wh[6])
        cv.set(8, y, rd[3] if is_r else wh[4])
        cv.set(9, y, rd[1] if is_r else cw[0])

    # Upper natural green festival bamboo shaft (y=4..27) with bamboo node rings every 6px
    for y in range(4, 28):
        if y in (10, 16, 22):
            # Bamboo node ring
            cv.set(6, y, fl[1])
            cv.set(7, y, md[6])
            cv.set(8, y, md[4])
            cv.set(9, y, fl[0])
        else:
            cv.set(6, y, fl[1])
            cv.set(7, y, fl[5])
            cv.set(8, y, md[3])
            cv.set(9, y, fl[0])
    # Bamboo top cut cap
    cv.hline(6, 9, 3, md[6])

    # Black insulated speaker audio cable spiraling down the pole + small junction box (y=36..39)
    for y in range(13, 50, 5):
        cv.set(6, y, kr[1])
        cv.set(7, y + 1, kr[1])
        cv.set(8, y + 2, kr[0])
        cv.set(9, y + 3, kr[0])
    cv.rect(5, 35, 7, 38, sl[4])
    cv.set(6, 36, rd[4])  # tiny power indicator LED

    # 4) Warm Bare-Bulb Festoon Cross-Arm & Glowing Bulbs (y=18..25)
    # Horizontal bamboo/wire cross-arm at y=19 (x=2..13) stringing festival bulbs!
    cv.hline(2, 13, 19, kr[2])
    cv.line(2, 19, 6, 17, kr[2])
    cv.line(13, 19, 9, 17, kr[2])
    # Left & right glowing warm bare bulbs + center mini chochin accent
    for bx, by in [(2, 20), (4, 21), (11, 21), (13, 20)]:
        cv.set(bx, by - 1, kr[1])
        cv.set(bx, by, wh[6])
        cv.set(bx, by + 1, yl[5])
        cv.set(bx, by + 2, og[4])
    # Mini red festival ribbon tails fluttering from cross-arm
    cv.vline(3, 23, 25, rd[4])
    cv.vline(12, 23, 25, wh[5])

    # 5) Twin White Reflex Trumpet Horn Speakers Mounted at Top (y=4..14)
    # Heavy steel U-mount bracket clamping to pole at y=9..11 (x=4..11)
    cv.hline(4, 11, 10, sl[2])
    cv.hline(5, 10, 11, sl[1])

    # Left Trumpet Horn Speaker (flaring outward from narrow driver x=5..6 to wide white bell x=1..3, y=4..11)
    cv.rect(5, 6, 6, 9, sl[3])         # rear grey driver magnet cap
    cv.vline(4, 6, 9, rd[3])           # crimson band collar at horn neck
    cv.vline(3, 5, 10, wh[5])          # flaring mid cone
    cv.set(3, 5, wh[6])                # sunlit top cone slope
    cv.set(3, 10, cw[2])               # shaded bottom cone slope
    # Wide front horn bell mouth (x=1..2, y=4..11)
    cv.vline(1, 5, 10, cw[2])
    cv.vline(2, 4, 11, wh[6])
    cv.set(1, 4, cw[1])
    cv.set(1, 11, cw[0])
    # Dark acoustic throat + central reflex phase bullet inside bell
    cv.vline(1, 6, 9, kr[2])
    cv.vline(2, 6, 9, cw[3])
    cv.set(2, 7, wh[6])

    # Right Trumpet Horn Speaker (flaring outward to right bell x=13..14, y=6..13)
    cv.rect(9, 8, 10, 11, sl[2])       # rear driver magnet cap
    cv.vline(11, 8, 11, rd[3])         # crimson band collar at horn neck
    cv.vline(12, 7, 12, cw[4])         # flaring mid cone
    cv.set(12, 7, wh[6])               # sunlit top cone slope
    cv.set(12, 12, cw[1])              # shaded bottom cone slope
    # Wide front horn bell mouth (x=13..14, y=6..13)
    cv.vline(13, 6, 13, wh[5])
    cv.vline(14, 7, 12, cw[0])
    cv.set(14, 6, cw[1])
    cv.set(14, 13, cw[0])
    # Dark acoustic throat + central reflex bullet inside right bell
    cv.vline(14, 8, 11, kr[1])
    cv.vline(13, 8, 11, cw[2])
    cv.set(13, 9, wh[5])

    cv.save("jp-j04-pa-speaker-pole")


# ---------------------------------------------------------------------------
# QA 4x Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-yagura-stage", 4, 4, "A"),
    ("jp-j04-yagura-ladder", 2, 3, "C"),
    ("jp-j04-mikoshi-gold", 3, 3, "C"),
    ("jp-j04-mikoshi-stand", 3, 2, "C"),
    ("jp-j04-dashi-float-sm", 3, 3, "A"),
    ("jp-j04-taiko-drum-lg", 2, 2, "C"),
    ("jp-j04-kohaku-tent", 4, 3, "A"),
    ("jp-j04-matsuri-arch", 4, 3, "C"),
    ("jp-j04-donation-board", 4, 2, "B"),
    ("jp-j04-pa-speaker-pole", 1, 4, "C"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 320
    cell_h = 360
    stage_box_h = 264
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b03 - Yagura, Mikoshi & Festival Stage 10x 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(44, 50, 60, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (stage_box_h - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 96, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (60, 86, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(90, 120, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(90, 120, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_yagura_stage()
    gen_yagura_ladder()
    gen_mikoshi_gold()
    gen_mikoshi_stand()
    gen_dashi_float_sm()
    gen_taiko_drum_lg()
    gen_kohaku_tent()
    gen_matsuri_arch()
    gen_donation_board()
    gen_pa_speaker_pole()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
