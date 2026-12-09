#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J14 Japanese Konbini, Vending & Daily Infra — Batch j14_b06
(우체국·공중전화·은행·생활 관공서 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned post-office counter, phone booth, ATM corner)
  - True 3/4 top-down orthographic RPG perspective matching Form-Class A/B rules
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def drop_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA | None = None) -> None:
        sh = c if c is not None else P["pavement"][0]
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, sh)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# Helper: Crisp '〒' Japanese Postal Mark
# ==============================================================================
def draw_yubin_mark(c: Canvas, cx: int, y_top: int, fg: RGBA, shadow: RGBA | None = None) -> None:
    """Draws an authentic crisp Japanese '〒' postal symbol centered around cx."""
    if shadow is not None:
        c.hline(cx - 3, cx + 3, y_top + 1, shadow)
        c.hline(cx - 4, cx + 4, y_top + 3, shadow)
        c.fill_rect(cx, y_top + 3, cx + 1, y_top + 7, shadow)
    # Upper short bar
    c.hline(cx - 3, cx + 3, y_top, fg)
    # Lower wider bar
    c.hline(cx - 4, cx + 4, y_top + 2, fg)
    # Center vertical stem (2px thick for clarity)
    c.fill_rect(cx - 1, y_top + 2, cx, y_top + 6, fg)


# ==============================================================================
# 1. jp-j14-postbox-red-sq (2x3 = 32x48, Class A)
# Iconic glossy crimson Japanese square dual-slot street postbox (郵便差出箱13号)
# ==============================================================================
def gen_postbox_red_sq() -> None:
    c = Canvas(32, 48)
    rd = P["red"]
    mp = P["maple"]
    st = P["steel"]
    cn = P["concrete"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    kr = P["kuro"]

    # Ground drop shadow (bottom-right)
    c.drop_shadow(7, 42, 28, 46)
    c.drop_shadow(6, 44, 27, 46)

    # Concrete sidewalk mounting pad (3/4 slab: top y=39..41, front y=42..44)
    c.fill_rect(5, 39, 26, 44, cn[0])
    c.fill_rect(6, 39, 25, 41, cn[4])
    c.hline(6, 20, 39, cn[5])
    c.hline(6, 25, 41, cn[5])  # front concrete edge
    c.fill_rect(6, 42, 25, 43, cn[2])
    c.hline(6, 15, 42, cn[3])

    # Dark steel central pedestal post & bolt flange
    c.fill_rect(10, 40, 21, 41, st[2])
    c.hline(11, 19, 40, st[4])
    c.set(11, 40, st[1])
    c.set(20, 40, st[1])
    c.fill_rect(12, 34, 19, 40, st[1])
    c.fill_rect(13, 34, 15, 39, st[3])
    c.vline(14, 35, 39, st[4])
    c.fill_rect(16, 34, 18, 39, st[2])

    # Main square postbox body (x=5..26, y=4..34)
    # 1) Overhanging 3/4 Weather-Hood Top (y=4..11, 8px deep Class A top!)
    c.fill_rect(4, 4, 27, 11, mp[0])
    c.fill_rect(5, 5, 26, 10, rd[3])
    # Warm top-left glossy specular bevel on top surface
    c.fill_rect(5, 5, 19, 8, rd[4])
    c.hline(6, 15, 6, rd[5])
    c.hline(6, 11, 7, rd[5])
    c.vline(25, 5, 10, rd[2])
    c.vline(26, 5, 10, mp[2])
    # Crisp 1px bright front lip at y=10 + dark hood underside shadow y=11..12
    c.hline(5, 24, 10, rd[5])
    c.hline(5, 26, 11, mp[0])

    # 2) Front Crimson Body (x=5..26, y=12..34)
    c.fill_rect(5, 12, 26, 34, mp[0])
    c.fill_rect(6, 12, 25, 33, rd[3])
    # Eave shadow directly under top hood
    c.hline(6, 25, 12, mp[1])
    c.hline(6, 25, 13, rd[2])
    # Glossy vertical highlight rib on left, deeper crimson shade on right
    c.vline(6, 14, 32, rd[4])
    c.vline(7, 15, 31, rd[5])
    c.fill_rect(22, 14, 25, 33, rd[2])
    c.vline(25, 13, 33, mp[2])
    # Subtle lower bevel
    c.hline(6, 24, 33, mp[2])

    # 3) Dual Mail Slots (y=14..19)
    # Left slot: Standard letters/postcards (white/red header label)
    c.fill_rect(7, 14, 14, 19, mp[1])
    c.hline(8, 13, 14, wh[6])       # white classification label strip
    c.set(9, 14, rd[3])             # tiny red accent dot on label
    c.fill_rect(8, 15, 13, 16, kr[0])  # dark mail opening shadow
    c.fill_rect(8, 17, 13, 18, cw[4])  # stainless steel swinging mail flap
    c.hline(8, 12, 17, wh[6])

    # Right slot: Express / Large / International (blue header strip like Japan Post)
    c.fill_rect(17, 14, 24, 19, mp[1])
    c.hline(18, 23, 14, bl[4])      # iconic blue slot indicator bar
    c.set(19, 14, wh[6])
    c.fill_rect(18, 15, 23, 16, kr[0])
    c.fill_rect(18, 17, 23, 18, cw[4])
    c.hline(18, 22, 17, wh[6])

    # Center divider post between slots
    c.vline(15, 14, 19, rd[4])
    c.vline(16, 14, 19, rd[2])

    # 4) Iconic White '〒' Postal Emblem (centered around x=16, y=22..28)
    draw_yubin_mark(c, 16, 22, wh[6], shadow=mp[1])
    # Thin white horizontal stripe/text bar under '〒' ('POST / 郵便')
    c.hline(12, 19, 30, wh[5])
    c.set(14, 30, rd[3])
    c.set(17, 30, rd[3])

    # White collection timetable sticker & silver lock on lower-left/right
    c.fill_rect(8, 28, 10, 31, wh[5])
    c.hline(8, 10, 28, bl[3])
    c.set(9, 30, cw[2])
    # Silver keyhole latch on right
    c.fill_rect(23, 25, 24, 26, st[5])
    c.set(23, 26, st[2])

    c.save("jp-j14-postbox-red-sq")


# ==============================================================================
# 2. jp-j14-postbox-round-r (2x3 = 32x48, Class A)
# Nostalgic cast-iron Showa cylindrical red Japanese pillar postbox (丸型ポスト1号)
# ==============================================================================
def gen_postbox_round_r() -> None:
    c = Canvas(32, 48)
    rd = P["red"]
    mp = P["maple"]
    sn = P["stone"]
    ms = P["moss"]
    wh = P["white"]
    yl = P["yellow"]
    kr = P["kuro"]

    # Ground drop shadow
    c.drop_shadow(8, 42, 28, 46)
    c.drop_shadow(6, 44, 26, 46)

    # Weathered Showa circular/octagonal stone plinth (y=38..45)
    c.fill_ellipse(15.5, 42.5, 10.5, 3.0, sn[0])
    c.fill_ellipse(15.5, 41.5, 9.8, 2.6, sn[2])
    c.fill_ellipse(15.5, 39.8, 9.5, 2.4, sn[4])
    c.hline(9, 19, 38, sn[5])
    # Subtle moss/weathering specks on stone base
    c.set(8, 42, ms[2])
    c.set(9, 43, ms[1])
    c.set(22, 42, sn[1])
    c.set(13, 43, sn[3])

    # Flared cast-iron red base skirt (y=34..40)
    c.fill_ellipse(15.5, 38.8, 7.8, 2.0, mp[0])
    for y in range(34, 39):
        hw = 7 if y < 36 else 8
        for x in range(16 - hw, 16 + hw):
            if x in (16 - hw, 16 + hw - 1):
                col = mp[0]
            elif x < 12:
                col = rd[4]
            elif x < 17:
                col = rd[3]
            elif x < 20:
                col = rd[2]
            else:
                col = mp[2]
            c.set(x, y, col)
    # Molded base collar ring at y=34
    c.hline(9, 22, 34, mp[1])
    c.hline(10, 18, 33, rd[4])

    # Cylindrical cast-iron main shaft (x=9..22, y=11..33)
    for y in range(11, 34):
        for x in range(9, 23):
            if x in (9, 22):
                col = mp[0]
            elif x == 10:
                col = rd[4]
            elif x in (11, 12):
                col = rd[5] if y % 2 == 0 or x == 11 else rd[4]
            elif x <= 16:
                col = rd[3]
            elif x <= 19:
                col = rd[2]
            elif x == 20:
                col = mp[2]
            else:
                col = mp[1]
            c.set(x, y, col)

    # Embossed horizontal cast-iron rings around cylinder (curved 1px downward in center!)
    for ry in (20, 29):
        c.hline(10, 21, ry, mp[1])
        c.hline(12, 19, ry + 1, rd[4])
        c.set(10, ry, rd[4])
        c.set(21, ry, mp[0])

    # 3/4 Domed Cast-Iron Cap + Overhanging Elliptical Brim (y=3..13)
    # Elliptical overhanging brim underside shadow on shaft
    c.hline(10, 21, 13, mp[0])
    c.hline(11, 20, 14, mp[1])
    # Wide brim (x=7..24, y=8..12)
    c.fill_ellipse(15.5, 10.0, 9.0, 2.8, mp[0])
    c.fill_ellipse(15.5, 9.5, 8.2, 2.3, rd[3])
    # Domed upper crown (y=4..9)
    c.fill_ellipse(15.5, 7.6, 7.2, 2.8, mp[0])
    c.fill_ellipse(15.5, 7.5, 6.4, 2.4, rd[3])
    c.fill_ellipse(13.8, 6.8, 4.0, 1.6, rd[4])
    c.fill_ellipse(13.0, 6.3, 2.2, 1.0, rd[5])
    # Curved front lip highlight on brim so 3/4 elliptical cap reads clearly
    c.hline(10, 19, 11, rd[4])
    c.hline(11, 16, 11, rd[5])
    c.set(8, 10, rd[4])
    c.set(22, 10, mp[2])
    # Top finial knob (宝珠 cap button)
    c.fill_rect(14, 3, 17, 5, mp[0])
    c.fill_rect(15, 3, 16, 4, rd[4])
    c.set(15, 3, rd[5])

    # Recessed mail slot mouth with protruding rain visor (y=15..19, x=11..20)
    c.hline(11, 20, 15, rd[5])      # visor top highlight
    c.fill_rect(11, 16, 20, 19, mp[0])
    c.fill_rect(12, 16, 19, 18, kr[0])  # deep dark mail slot
    c.hline(12, 19, 19, rd[4])      # lower lip catch

    # Embossed Showa '〒' Mark on front belly (y=22..28)
    draw_yubin_mark(c, 16, 22, wh[6], shadow=mp[0])

    # Lower cast-iron collection hatch door & brass padlock (y=30..35)
    c.stroke_rect(12, 30, 19, 34, mp[1])
    c.vline(13, 31, 33, rd[4])
    # Tiny brass padlock on right edge of hatch
    c.fill_rect(18, 31, 19, 33, yl[3])
    c.set(18, 31, yl[5])

    c.save("jp-j14-postbox-round-r")


# ==============================================================================
# 3. jp-j14-phonebooth-green (2x3 = 32x48, Class A)
# Classic aluminum-and-glass Japanese street telephone booth with green NTT phone
# ==============================================================================
def gen_phonebooth_green() -> None:
    c = Canvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    fl = P["foliage"]
    cr = P["cream"]
    yl = P["yellow"]
    cn = P["concrete"]
    kr = P["kuro"]

    # Ground drop shadow
    c.drop_shadow(6, 43, 29, 47)
    c.drop_shadow(4, 45, 27, 47)

    # Concrete booth foundation slab (x=4..26, y=42..45)
    c.fill_rect(4, 42, 26, 45, cn[0])
    c.fill_rect(5, 42, 25, 43, cn[4])
    c.hline(5, 19, 42, cn[5])
    c.fill_rect(5, 44, 25, 44, cn[2])

    # Booth outer silver aluminum frame (x=4..26, y=2..42)
    # 1) 3/4 Flat Anodized Aluminum Roof Cap (y=2..8, 7px deep Class A roof!)
    c.fill_rect(4, 2, 26, 8, st[1])
    c.fill_rect(5, 3, 25, 7, cw[3])
    c.fill_rect(5, 3, 20, 5, cw[4])
    c.hline(5, 17, 3, cw[5])
    # Raised roof ventilation/light housing unit on top slab
    c.fill_rect(10, 4, 20, 6, st[3])
    c.fill_rect(11, 4, 19, 5, cw[5])
    # Crisp 1px front roof overhang lip at y=8
    c.hline(4, 26, 8, cw[5])
    c.set(4, 8, st[2])
    c.set(26, 8, st[2])

    # 2) Illuminated White-and-Green '公衆電話' Acrylic Fascia Header (y=9..12)
    c.fill_rect(4, 9, 26, 12, st[1])
    c.fill_rect(6, 9, 24, 11, wh[6])
    c.hline(6, 24, 11, cr[5])
    # Green NTT phone emblem + pixel kanji strokes across header
    c.fill_rect(8, 10, 10, 11, gr[3])
    c.set(9, 10, wh[6])
    for gx in (12, 14, 17, 19, 21):
        c.set(gx, 10, gr[2])
    c.hline(12, 22, 9, gr[4])

    # 3) Glass Cabin Body (x=5..25, y=13..42)
    c.fill_rect(5, 13, 25, 42, st[1])

    # Interior back panel & warm fluorescent ceiling glow seen through glass!
    c.fill_rect(7, 13, 23, 16, cr[5])     # warm interior ceiling light
    c.hline(9, 21, 14, wh[6])             # glowing fluorescent tube
    c.hline(8, 22, 15, yl[5])
    # Interior glass walls & back corner mullions showing 3D cabin volume
    c.fill_rect(7, 17, 23, 38, gl[5])
    c.fill_rect(18, 17, 23, 38, gl[4])    # shaded right interior glass
    c.vline(9, 17, 38, st[4])             # back-left interior aluminum post
    c.vline(21, 17, 38, st[3])            # back-right interior aluminum post

    # Interior stainless steel directory shelf (y=28..30) + yellow Townpage phonebook!
    c.fill_rect(8, 28, 22, 30, st[2])
    c.hline(8, 22, 28, cw[4])
    # Yellow Japanese phonebook tucked in cubby below shelf
    c.fill_rect(9, 30, 14, 32, yl[4])
    c.hline(9, 14, 30, yl[5])
    c.vline(14, 30, 32, yl[2])
    # Lower glass cabin floor & kickplate
    c.fill_rect(7, 34, 23, 38, gl[3])
    c.fill_rect(6, 39, 24, 41, st[4])     # brushed aluminum bottom kickplate
    c.hline(6, 24, 39, cw[4])

    # 4) Iconic Emerald-Green NTT Card Payphone inside booth (x=11..19, y=18..28)
    c.fill_rect(11, 18, 19, 27, gr[0])
    c.fill_rect(12, 18, 18, 20, gr[4])    # 3/4 top of green payphone
    c.fill_rect(12, 21, 18, 27, gr[3])    # emerald green body
    c.vline(12, 19, 26, gr[4])
    # Dark charcoal handset hanging on left side of phone + curly cord
    c.fill_rect(10, 19, 12, 25, kr[1])
    c.set(11, 20, kr[3])
    c.set(10, 26, kr[1])
    c.set(11, 27, kr[1])
    # Silver metallic keypad & glowing green telecard slot
    c.fill_rect(14, 22, 17, 24, cw[4])
    c.set(15, 20, kr[1])                  # small LCD readout
    c.set(16, 20, kr[1])
    c.hline(14, 16, 26, fl[5])            # glowing green card slot!

    # 5) Front Aluminum Door Mullions, Handle & Crisp Glass Glints (drawn over interior)
    # Left & right vertical aluminum pillars
    c.fill_rect(5, 13, 6, 42, st[1])
    c.vline(6, 13, 41, cw[4])
    c.fill_rect(24, 13, 25, 42, st[1])
    c.vline(24, 13, 41, st[4])
    # Horizontal mid door rail & vertical door frame bar
    c.hline(7, 23, 33, st[4])
    c.vline(22, 14, 41, cw[3])            # folding/hinged glass door stile
    # Vertical door pull handle
    c.fill_rect(21, 24, 21, 29, wh[6])
    c.set(21, 29, st[2])
    # Subtle clean glass specular glints (no X-spam!)
    c.set(8, 19, wh[6])
    c.set(9, 20, gl[6])
    c.set(8, 35, gl[6])
    c.set(9, 36, wh[6])

    c.save("jp-j14-phonebooth-green")


# ==============================================================================
# 4. jp-j14-payphone-pink-w (2x2 = 32x32, Class A)
# Retro pastel-pink tabletop/wall-shelf Japanese 10-yen coin payphone + phonebook
# ==============================================================================
def gen_payphone_pink_w() -> None:
    c = Canvas(32, 32)
    pk = P["pink"]
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    kr = P["kuro"]

    # Ground/wall bracket drop shadow
    c.drop_shadow(7, 27, 27, 30)

    # Compact wooden/metal shopfront telephone shelf unit (x=5..26, y=18..29)
    # 3/4 Top Wooden Shelf Deck (y=18..22, 5px deep Class A top!)
    c.fill_rect(5, 18, 26, 29, wd[0])
    c.fill_rect(6, 18, 25, 21, cd[5])
    c.hline(6, 21, 18, cd[6])
    c.hline(6, 25, 21, cd[6])             # front shelf edge highlight
    # Open Phonebook Cubby Underneath (y=22..28)
    c.fill_rect(6, 22, 25, 28, wd[2])
    c.vline(6, 22, 28, cd[4])             # left wooden side cheek
    c.vline(25, 22, 28, cd[3])            # right wooden side cheek
    c.hline(6, 25, 28, cd[4])             # bottom cubby sill
    # Thick Yellow Townpage Phonebook + White Directory inside cubby!
    c.fill_rect(8, 24, 17, 27, yl[4])
    c.hline(8, 17, 24, yl[5])             # top pages/cover edge
    c.hline(9, 16, 26, wh[5])             # page edges
    c.fill_rect(18, 25, 23, 27, cw[4])
    c.hline(18, 23, 25, wh[6])

    # Iconic Retro Pastel-Pink Japanese 10-Yen Payphone on top (x=7..24, y=3..20)
    # Cast shadow of phone on wooden shelf
    c.hline(9, 24, 20, cd[2])

    # Coiled pink telephone cord hanging on left (x=5..7, y=9..18)
    for cy in (10, 12, 14, 16):
        c.set(5, cy, pk[1])
        c.set(6, cy, pk[3])
        c.set(6, cy + 1, pk[0])
    c.set(7, 9, pk[2])
    c.set(7, 17, pk[2])

    # Main chunky rounded pink telephone body (x=8..23, y=6..19)
    c.fill_rect(8, 7, 23, 19, pk[0])
    # 3/4 Top Housing Deck (y=7..11, 5px deep!)
    c.fill_rect(9, 7, 22, 11, pk[4])
    c.hline(10, 19, 8, pk[5])
    c.hline(9, 22, 11, pk[5])             # crisp front shoulder edge
    # Front/sloped pink casing (y=12..18)
    c.fill_rect(9, 12, 22, 18, pk[3])
    c.fill_rect(9, 12, 12, 18, pk[4])     # warm left light
    c.vline(9, 12, 17, pk[5])
    c.fill_rect(20, 12, 22, 18, pk[2])    # right shading

    # Chrome cradle prongs on top (x=11..12 and x=19..20, y=5..7)
    c.fill_rect(11, 5, 12, 7, st[5])
    c.fill_rect(19, 5, 20, 7, st[4])

    # Chunky Pastel-Pink Handset resting horizontally across cradle (x=6..25, y=3..7)
    # Handle bar across middle
    c.fill_rect(9, 3, 22, 5, pk[0])
    c.hline(10, 21, 4, pk[4])
    c.hline(11, 18, 3, pk[5])
    # Left & right ear/mouthpiece cups
    c.fill_rect(6, 4, 10, 7, pk[0])
    c.fill_rect(7, 4, 9, 6, pk[4])
    c.set(7, 4, pk[5])
    c.fill_rect(21, 4, 25, 7, pk[0])
    c.fill_rect(22, 4, 24, 6, pk[3])
    c.set(22, 4, pk[4])

    # Top-right chrome 10-yen coin slot turret
    c.fill_rect(18, 8, 21, 10, st[5])
    c.set(19, 9, kr[1])                   # coin insertion slit
    c.set(18, 8, wh[6])

    # Classic Ivory Rotary Dial / Push-Plate on front belly (x=11..17, y=12..17)
    c.fill_ellipse(14.0, 14.8, 3.3, 2.7, pk[1])
    c.fill_ellipse(14.0, 14.5, 2.8, 2.3, wh[6])
    c.fill_ellipse(14.0, 14.5, 1.2, 1.0, cr[3])
    # Tiny silver coin-return scoop at bottom-right of phone
    c.fill_rect(19, 15, 21, 17, st[2])
    c.set(20, 16, st[5])

    c.save("jp-j14-payphone-pink-w")


# ==============================================================================
# 5. jp-j14-postoffice-cnt (4x2 = 64x32, Class B)
# Unmanned friendly red-accented Japanese local post-office service counter
# with glass divider, parcel scale and ticket dispenser. NO people.
# ==============================================================================
def gen_postoffice_cnt() -> None:
    c = Canvas(64, 32)
    rd = P["red"]
    mp = P["maple"]
    cr = P["cream"]
    kn = P["kinari"]
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    fl = P["foliage"]
    bl = P["blue"]
    kr = P["kuro"]

    # Floor drop shadow
    c.drop_shadow(4, 28, 62, 30)

    # 1) Lower Thick Service Counter Body (x=2..61, y=12..29) — Class B Base (7px 3/4 top!)
    c.fill_rect(2, 12, 61, 29, wd[0])
    # Deep 3/4 Warm-Cream Countertop Surface (y=12..18, 7px deep!)
    c.fill_rect(3, 13, 60, 18, cr[5])
    c.hline(3, 55, 13, cr[6])
    c.fill_rect(3, 13, 20, 16, cr[6])
    c.hline(3, 60, 18, wh[6])             # crisp front counter lip highlight

    # Signature Japan Post Crimson-Red Front Fascia Trim Strip (y=19..20)
    c.fill_rect(3, 19, 60, 20, rd[3])
    c.hline(3, 48, 19, rd[4])
    # Tiny white '〒' mark on left front red fascia
    c.hline(8, 10, 19, wh[6])
    c.set(9, 20, wh[6])

    # Warm Cedar & Kinari Panelled Front Skirt (y=21..27) + Stainless Kickplate (y=28)
    c.fill_rect(3, 21, 60, 27, kn[4])
    c.hline(3, 60, 21, kn[2])             # under-lip shadow
    # Decorative vertical cedar wood panels & trim dividers
    for px in (3, 21, 45, 60):
        c.vline(px, 21, 27, cd[3])
    c.fill_rect(5, 22, 19, 26, cd[5])
    c.hline(5, 19, 22, cd[6])
    c.fill_rect(23, 22, 43, 26, kn[5])
    c.stroke_rect(24, 22, 42, 26, cd[4])
    c.fill_rect(47, 22, 58, 26, cd[5])
    # Stainless steel floor kickplate
    c.hline(3, 60, 28, st[3])
    c.hline(5, 40, 28, st[4])

    # 2) Left Section: Digital Stainless Parcel Scale + Taped Yu-Pack Cardboard Box (x=5..24)
    # Recessed stainless steel weighing platform (3/4 slab x=5..16, y=11..16)
    c.fill_rect(5, 11, 16, 16, st[1])
    c.fill_rect(6, 11, 15, 14, st[5])
    c.hline(6, 13, 11, cw[5])
    c.hline(6, 15, 15, st[3])
    # Digital weight readout tower behind scale (x=9..14, y=5..11)
    c.fill_rect(10, 8, 12, 11, st[2])
    c.fill_rect(8, 5, 14, 8, kr[1])
    c.hline(9, 13, 5, st[4])
    c.hline(9, 12, 6, fl[5])              # glowing green weight digits!
    c.set(13, 7, rd[4])

    # Cute taped Yu-Pack parcel box resting beside scale (x=17..23, y=9..16)
    c.fill_rect(17, 9, 23, 16, wd[1])
    c.fill_rect(18, 9, 22, 11, cd[5])     # 3/4 box top
    c.vline(20, 9, 11, cr[4])             # packing tape strip across top
    c.fill_rect(18, 12, 22, 15, cd[4])    # box front
    c.fill_rect(19, 12, 21, 13, wh[6])    # white/pink Yu-Pack address slip
    c.set(19, 12, rd[3])

    # 3) Center Section: Unmanned Service Window with Slim Class-B Glass Divider (x=25..47)
    # Slim 1-2px silver aluminum partition posts (y=2..15)
    c.fill_rect(25, 2, 26, 15, st[2])
    c.vline(25, 2, 14, cw[4])
    c.fill_rect(46, 2, 47, 15, st[2])
    c.vline(46, 2, 14, cw[4])
    # Top slim sign bar across glass divider ('郵便 〒' red & '貯金' green badges!)
    c.hline(25, 47, 2, st[4])
    c.fill_rect(27, 3, 36, 6, rd[3])      # Red '郵便' (Postal) plaque
    c.hline(28, 30, 4, wh[6])
    c.set(29, 5, wh[6])
    c.hline(32, 35, 4, wh[6])
    c.fill_rect(37, 3, 45, 6, gr[3])      # Green '貯金' (Postal Savings) plaque
    c.hline(39, 43, 4, wh[6])
    c.set(41, 5, wh[6])

    # Translucent clear glass screen panel (y=7..14) with semicircular pass-through slot
    for gy in range(7, 14):
        for gx in range(27, 46):
            # Pass-through arc opening at bottom center (x=33..39, y=11..13)
            if gy >= 11 and 33 <= gx <= 39:
                continue
            c.set(gx, gy, gl[6] if (gx + gy) % 7 == 0 else cw[4] if gy == 7 else gl[5])
    # Crisp rim around pass-through opening
    c.hline(33, 39, 10, cw[5])
    c.vline(32, 11, 13, cw[5])
    c.vline(40, 11, 13, cw[5])

    # Green desk writing mat, red stamp pad & pen stand on counter (y=14..17)
    c.fill_rect(30, 14, 41, 16, gr[2])
    c.hline(30, 41, 14, gr[3])
    c.fill_rect(42, 14, 44, 15, rd[4])    # vermilion ink pad / pen cup
    c.set(43, 12, bl[3])                  # upright ballpoint pen
    c.set(43, 13, wh[6])

    # 4) Right Section: Queue Number Ticket Dispenser ('番号札' Kiosk, x=50..58, y=6..16)
    c.fill_rect(50, 6, 58, 16, st[1])
    c.fill_rect(51, 6, 57, 8, cw[5])      # 3/4 top of dispenser
    c.fill_rect(51, 9, 57, 15, cw[4])     # front casing
    c.fill_rect(52, 9, 56, 12, bl[4])     # glowing blue touchscreen
    c.hline(53, 55, 10, wh[6])            # button UI
    c.hline(52, 55, 13, kr[1])            # ticket dispenser slot
    c.fill_rect(53, 14, 54, 15, wh[6])    # white paper ticket sticking out!

    c.save("jp-j14-postoffice-cnt")


# ==============================================================================
# 6. jp-j14-bank-atm-corner (4x3 = 64x48, Class A)
# Clean navy-and-white Japanese street-corner bank ATM vestibule with 2 machines
# ==============================================================================
def gen_bank_atm_corner() -> None:
    c = Canvas(64, 48)
    nv = P["navy"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    cr = P["cream"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground drop shadow
    c.drop_shadow(4, 43, 62, 46)

    # Tiled ATM vestibule floor apron (x=2..61, y=42..45)
    c.fill_rect(2, 42, 61, 45, pv[1])
    c.fill_rect(3, 42, 60, 44, pv[5])
    for tx in range(11, 58, 10):
        c.vline(tx, 42, 44, pv[3])
    # Yellow tactile braille guidance block strip in front of ATMs!
    c.hline(12, 21, 43, yl[4])
    c.hline(36, 45, 43, yl[4])

    # Main ATM Corner Booth Structure (x=2..61, y=2..42)
    # 1) Deep 3/4 Top Roof Canopy (y=2..9, 8px deep Class A roof!)
    c.fill_rect(2, 2, 61, 9, nv[0])
    c.fill_rect(3, 3, 60, 8, cw[4])
    c.fill_rect(3, 3, 46, 6, cw[5])
    # Recessed roof equipment seam
    c.stroke_rect(7, 4, 56, 7, cw[3])
    c.hline(3, 60, 8, wh[6])              # crisp front roof edge

    # 2) Clean Navy-Blue Regional Bank Fascia Sign Band (y=9..15)
    c.fill_rect(2, 9, 61, 15, nv[0])
    c.fill_rect(3, 10, 60, 14, nv[2])
    c.hline(3, 60, 10, nv[3])
    # Gold/white bank emblem medallion on left (x=6..10, y=11..13)
    c.fill_rect(6, 11, 10, 13, yl[4])
    c.set(8, 12, nv[2])
    # Crisp pixel 'ATM' lettering in white (x=14..26, y=11..13)
    # 'A'
    c.vline(14, 11, 13, wh[6])
    c.vline(16, 11, 13, wh[6])
    c.set(15, 11, wh[6])
    c.set(15, 12, wh[6])
    # 'T'
    c.hline(18, 20, 11, wh[6])
    c.vline(19, 11, 13, wh[6])
    # 'M'
    c.vline(22, 11, 13, wh[6])
    c.vline(26, 11, 13, wh[6])
    c.set(23, 11, wh[6])
    c.set(24, 12, wh[6])
    c.set(25, 11, wh[6])
    # Japanese kanji bank nameplate bar (x=30..47) + Green '営業中' (Open) indicator (x=51..58)
    c.hline(30, 46, 12, cw[5])
    for kx in (31, 34, 37, 41, 44):
        c.set(kx, 11, wh[6])
        c.set(kx + 1, 13, cw[4])
    c.fill_rect(51, 11, 58, 13, gr[2])
    c.hline(52, 57, 12, fl[5])

    # 3) Booth Frame Pillars, Warm Downlight Ceiling & Privacy Partitions (y=16..42)
    c.fill_rect(2, 16, 61, 42, cw[0])
    # Warm LED soffit light strip under header
    c.fill_rect(5, 16, 58, 17, cr[6])
    # Left & right outer white structural walls
    c.fill_rect(3, 16, 5, 41, cw[4])
    c.vline(5, 16, 41, wh[6])
    c.fill_rect(58, 16, 60, 41, cw[3])
    # Center frosted-blue/white privacy divider wing between the 2 ATMs (x=28..30)
    c.fill_rect(28, 17, 30, 41, cw[2])
    c.vline(29, 18, 40, bl[4])            # frosted blue acrylic privacy fin!

    # Helper to draw one authentic Japanese Touchscreen ATM terminal in a bay
    def draw_atm_unit(x0: int) -> None:
        # x0..x0+19 (20px wide), y=18..41
        c.fill_rect(x0, 18, x0 + 19, 41, cw[1])
        # Upper recessed hood & security mirror header (y=18..21)
        c.fill_rect(x0 + 1, 18, x0 + 18, 20, nv[2])
        c.fill_rect(x0 + 7, 19, x0 + 12, 19, st[5])  # convex rear-view mirror strip
        # Customer screen surround (y=21..27)
        c.fill_rect(x0 + 1, 21, x0 + 18, 27, cw[4])
        # Glowing cyan-blue touchscreen LCD (x0+3..x0+12, y=22..26)
        c.fill_rect(x0 + 3, 22, x0 + 12, 26, bl[2])
        c.fill_rect(x0 + 4, 22, x0 + 11, 25, bl[4])
        c.hline(x0 + 4, x0 + 9, 22, gl[6])
        # On-screen Japanese transaction buttons
        c.fill_rect(x0 + 5, 24, x0 + 7, 25, wh[6])
        c.fill_rect(x0 + 9, 24, x0 + 10, 25, yl[4])
        # Right-side handset / intercom & guidance decal (x0+14..x0+17)
        c.fill_rect(x0 + 15, 22, x0 + 16, 26, kr[2])

        # Protruding 3/4 Console Deck (y=28..32, 5px deep!)
        c.fill_rect(x0 + 1, 28, x0 + 18, 32, cw[5])
        c.hline(x0 + 1, x0 + 18, 32, wh[6])  # front console edge
        # Shielded PIN pad, glowing green card slot, passbook (通帳) & cash shutter
        c.fill_rect(x0 + 3, 29, x0 + 8, 31, st[2])   # cash dispenser shutter
        c.hline(x0 + 4, x0 + 7, 30, st[4])
        c.fill_rect(x0 + 10, 29, x0 + 12, 31, st[4])  # PIN keypad
        c.hline(x0 + 14, x0 + 16, 29, fl[5])         # glowing green IC card slot
        c.hline(x0 + 14, x0 + 17, 31, kr[1])         # passbook slot

        # Lower clean white & navy vault body (y=33..41)
        c.fill_rect(x0 + 1, 33, x0 + 18, 41, cw[3])
        c.hline(x0 + 1, x0 + 18, 33, cw[1])          # under-deck shadow
        c.fill_rect(x0 + 2, 35, x0 + 17, 38, cw[4])
        c.fill_rect(x0 + 1, 39, x0 + 18, 41, nv[2])  # navy base kick-band

    # Draw Twin ATMs (Left Bay x=7..26, Right Bay x=31..50)
    draw_atm_unit(7)
    draw_atm_unit(31)

    # 4) Right Side Utility Stand: Cash Envelopes & Receipt Disposal Bin (x=51..57, y=24..41)
    c.vline(51, 17, 41, cw[1])
    # 3/4 Top Writing & Receipt Tray Ledge (y=24..28)
    c.fill_rect(52, 24, 57, 28, cw[5])
    c.hline(52, 57, 28, wh[6])
    # Tiny upright stack of white/navy bank cash envelopes on tray (y=21..25)
    c.fill_rect(53, 21, 56, 25, wh[6])
    c.hline(53, 56, 21, nv[3])
    # Receipt waste slot & lower bin front (y=29..41)
    c.fill_rect(52, 29, 57, 41, cw[3])
    c.hline(53, 56, 30, kr[1])            # receipt drop slot
    c.fill_rect(53, 33, 56, 35, bl[4])    # '不要レシート' blue recycle label
    c.fill_rect(52, 39, 57, 41, nv[2])

    c.save("jp-j14-bank-atm-corner")


# ==============================================================================
# 7. jp-j14-koban-notice-bd (3x3 = 48x48, Class A)
# Roofed wooden Japanese neighborhood community bulletin board (町内会掲示板)
# ==============================================================================
def gen_koban_notice_bd() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    kw = P["kawara"]
    sn = P["stone"]
    md = P["midori"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    pk = P["pink"]
    bl = P["blue"]
    lw = P["lawn"]
    gl = P["glass"]
    ik = P["ink"]

    # Ground shadows under left & right posts + board overhang shadow
    c.drop_shadow(8, 43, 15, 46)
    c.drop_shadow(39, 43, 46, 46)
    c.drop_shadow(13, 44, 39, 45)

    # Left & Right Stone Post Plinths (y=41..45)
    for px in (6, 37):
        c.fill_rect(px - 1, 41, px + 5, 45, sn[0])
        c.fill_rect(px, 41, px + 4, 42, sn[5])
        c.fill_rect(px, 43, px + 4, 44, sn[3])
        c.set(px + 4, 43, sn[2])

    # Sturdy Cedar Support Posts (x=6..10 and x=37..41, y=13..41)
    for px in (6, 37):
        c.fill_rect(px, 13, px + 4, 41, wd[0])
        c.fill_rect(px + 1, 13, px + 2, 40, cd[4])
        c.vline(px + 1, 14, 40, cd[5])
        c.vline(px + 3, 13, 40, wd[3])

    # 1) 3/4 Pitched Kawara-Slate Shelter Roof (x=2..45, y=3..13 — 11px deep Class A roof!)
    c.fill_rect(3, 3, 44, 4, wd[0])
    c.hline(4, 43, 4, cd[5])              # wooden ridge pole (棟木)
    c.hline(4, 32, 3, cd[6])
    # Sloped kawara roof plane (y=5..11) widening slightly at eaves (x=2..45)
    c.fill_rect(2, 5, 45, 12, kw[0])
    for ry in range(5, 11):
        base = kw[4] if ry < 8 else kw[3]
        c.hline(3, 44, ry, base)
    # Warm top-left sunlight across left half of roof + crisp vertical tile ribs every 4px
    for tx in range(3, 44):
        if (tx - 3) % 4 == 0:
            c.vline(tx, 5, 10, kw[1])     # tile seam valley
        elif (tx - 3) % 4 == 1:
            c.vline(tx, 5, 9, kw[5] if tx < 28 else kw[4])  # tile ridge highlight
    # Front tile eave tips & warm cedar fascia trim at y=11..12
    c.hline(3, 44, 11, cd[5])
    for tx in range(4, 44, 4):
        c.set(tx, 10, kw[6])              # round軒丸瓦 eave-end tile dots!
    c.hline(2, 45, 12, wd[1])

    # 2) Wooden Bulletin Cabinet Frame (x=5..42, y=13..36)
    c.fill_rect(5, 13, 42, 36, wd[0])
    c.fill_rect(6, 13, 41, 35, cd[4])
    # Eave shadow cast onto upper wood frame
    c.hline(6, 41, 13, wd[1])
    c.hline(6, 41, 14, wd[2])
    # Projecting 3/4 bottom wooden sill ledge (x=4..43, y=35..36)
    c.fill_rect(4, 35, 43, 36, wd[0])
    c.hline(5, 42, 35, cd[6])
    c.hline(5, 42, 36, wd[3])

    # Top centered wooden nameplate plaque ('町内会掲示板', x=16..31, y=13..16)
    c.fill_rect(16, 13, 31, 16, wd[1])
    c.fill_rect(17, 14, 30, 15, cr[6])
    for kx in (19, 22, 25, 28):
        c.set(kx, 14, ik[1])
        c.set(kx, 15, ik[2])

    # 3) Recessed Dark-Green Felt Notice Interior (x=8..39, y=17..33) behind sliding glass
    c.fill_rect(8, 17, 39, 33, wd[1])
    c.fill_rect(9, 18, 38, 32, md[2])
    c.fill_rect(9, 18, 22, 26, md[3])     # subtle top-left felt illumination

    # Pinned Flyers, Festival Poster, Safety Notice & Local Neighborhood Map!
    # (a) Top-left: White Traffic/Crime Safety Poster with bold Red Header (x=10..15, y=19..25)
    c.fill_rect(10, 19, 15, 25, wh[6])
    c.hline(10, 15, 19, rd[3])            # red alert banner
    c.set(12, 18, rd[4])                  # red pushpin
    c.hline(11, 14, 21, ik[2])
    c.fill_rect(11, 23, 13, 24, bl[4])

    # (b) Bottom-left: Yellow Safety / Evacuation Drill Notice (x=10..15, y=27..31)
    c.fill_rect(10, 27, 15, 31, yl[5])
    c.hline(10, 15, 27, yl[3])
    c.hline(11, 14, 29, ik[2])
    c.hline(11, 13, 30, rd[3])

    # (c) Center-left: Pink Matsuri Festival Flyer with red Chochin Lantern icon (x=17..22, y=19..28)
    c.fill_rect(17, 19, 22, 28, pk[5])
    c.hline(17, 22, 19, pk[3])
    c.fill_rect(19, 21, 20, 23, rd[3])    # red festival lantern motif
    c.set(19, 22, yl[5])
    c.hline(18, 21, 25, pk[2])
    c.hline(18, 20, 27, pk[2])

    # (d) Right Pane: Detailed Local Neighborhood Map ('町内案内図', x=25..37, y=18..26)
    c.fill_rect(25, 18, 37, 26, cr[6])
    c.hline(25, 37, 18, bl[3])            # map header bar
    # Green park block, blue river curve, road grid & red 'You Are Here' pin
    c.fill_rect(26, 20, 29, 22, lw[4])    # local park
    c.vline(34, 19, 25, bl[4])            # canal/river
    c.set(35, 25, bl[4])
    c.hline(26, 36, 23, cr[3])            # main street
    c.vline(31, 19, 26, cr[3])            # cross street
    c.set(31, 23, rd[3])                  # red '現在地' dot!

    # (e) Bottom-right: Blue Garbage Recycling Calendar & White Circular Memo (y=28..31)
    c.fill_rect(25, 28, 30, 31, bl[5])
    c.hline(25, 30, 28, bl[3])
    c.set(27, 30, wh[6])
    c.set(29, 30, yl[4])
    c.fill_rect(32, 28, 37, 31, wh[5])
    c.hline(33, 36, 29, ik[2])
    c.hline(33, 35, 30, rd[3])

    # Center wooden/aluminum sliding glass mullion & subtle glass glints
    c.vline(23, 17, 33, cd[3])
    c.vline(24, 17, 33, wd[2])
    c.set(11, 26, gl[6])
    c.set(12, 25, wh[6])
    c.set(35, 20, wh[6])
    c.set(36, 21, gl[6])

    c.save("jp-j14-koban-notice-bd")


# ==============================================================================
# 8. jp-j14-disaster-radio (2x4 = 32x64, Class A)
# Tall silver Japanese municipal disaster-warning loudspeaker pole (防災行政無線)
# ==============================================================================
def gen_disaster_radio() -> None:
    c = Canvas(32, 64)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cn = P["concrete"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground drop shadow (cast right-down from concrete base & tall pole)
    c.drop_shadow(11, 58, 28, 62)
    c.drop_shadow(18, 56, 29, 60)

    # 1) Octagonal Reinforced Concrete Foundation Plinth (x=9..22, y=54..61)
    c.fill_rect(9, 54, 22, 61, cn[0])
    # 3/4 Top Concrete Bevel Slab (y=54..57, 4px top around pole)
    c.fill_rect(10, 54, 21, 57, cn[4])
    c.hline(10, 18, 54, cn[5])
    c.hline(10, 21, 57, cn[5])            # front plinth edge
    # Front Concrete Plinth Face (y=58..60)
    c.fill_rect(10, 58, 21, 60, cn[2])
    c.fill_rect(10, 58, 15, 60, cn[3])
    # Steel anchor flange & bolts around base of pole
    c.fill_rect(11, 54, 20, 56, st[2])
    c.hline(12, 19, 54, st[4])
    c.set(12, 55, st[5])
    c.set(19, 55, st[1])

    # 2) Tall Cylindrical Galvanized Steel Pole (x=13..18, y=7..54)
    for y in range(7, 55):
        c.set(13, y, st[1])
        c.set(14, y, cw[4])
        c.set(15, y, cw[5])               # bright left-center cylindrical specular
        c.set(16, y, st[4])
        c.set(17, y, st[3])
        c.set(18, y, st[1])

    # Alternating Maintenance Climbing Step Bolts along pole shaft
    for sy in range(20, 44, 6):
        c.hline(11, 12, sy, st[3])
        c.set(11, sy, st[5])
        c.hline(19, 20, sy + 3, st[2])
        c.set(20, sy + 3, st[4])

    # 3) Lower Municipal Radio Control Box mounted on pole (x=8..17, y=43..52)
    c.fill_rect(8, 43, 17, 52, st[1])
    # 3/4 Top Hood of Control Cabinet (y=43..45)
    c.fill_rect(9, 43, 16, 45, cw[5])
    # Front Cabinet Door (y=46..51)
    c.fill_rect(9, 46, 16, 51, cw[3])
    c.vline(9, 46, 51, cw[4])
    c.fill_rect(11, 47, 13, 48, yl[4])    # yellow municipal/voltage badge
    c.set(12, 47, rd[3])
    c.set(15, 49, st[1])                  # door latch

    # 4) Angled Photovoltaic Solar Panel Array mid-pole (x=6..25, y=25..34)
    # Steel support bracket arm behind panel
    c.fill_rect(12, 32, 19, 34, st[2])
    # 3/4 Tilted Aluminum-Framed Solar Panel (x=6..25, y=25..32)
    c.fill_rect(6, 25, 25, 32, st[1])
    c.hline(7, 24, 25, cw[5])             # bright upper aluminum frame edge
    c.vline(6, 25, 32, cw[4])
    c.hline(7, 24, 32, st[4])             # lower frame lip
    # Deep navy/blue solar cell grid inside (x=7..24, y=26..31)
    c.fill_rect(7, 26, 24, 31, nv[2])
    c.fill_rect(7, 26, 16, 28, bl[2])     # top-left sky reflection on glass
    # Crisp silver photovoltaic cell busbars
    for gx in (11, 15, 20):
        c.vline(gx, 26, 31, bl[4])
    c.hline(7, 24, 28, cw[3])
    c.set(8, 26, wh[6])
    c.set(9, 27, bl[5])

    # 5) Top Lightning Rod Antenna & 4-Directional Megaphone Horn Cluster (y=1..20)
    # Whip antenna / lightning finial at very top (y=1..6)
    c.vline(15, 1, 6, st[2])
    c.vline(16, 2, 6, st[1])
    c.set(15, 1, cw[5])
    c.set(15, 2, wh[6])
    c.fill_rect(14, 5, 17, 7, st[2])
    # Pole top 3/4 cylindrical cap & red aviation/status beacon dot
    c.fill_rect(12, 6, 19, 8, st[1])
    c.hline(13, 18, 6, cw[5])
    c.hline(13, 18, 7, st[4])
    c.set(16, 5, rd[4])

    # Upper Back-Left & Back-Right Megaphone Horns (y=5..11, angled back-outward)
    # Back-left horn (x=5..11, y=5..10)
    c.fill_rect(5, 5, 11, 10, st[1])
    c.fill_rect(6, 6, 10, 9, cw[3])
    c.hline(6, 10, 6, cw[5])
    c.fill_rect(6, 7, 7, 9, st[2])
    # Back-right horn (x=20..26, y=5..10)
    c.fill_rect(20, 5, 26, 10, st[1])
    c.fill_rect(21, 6, 25, 9, cw[3])
    c.hline(21, 25, 6, cw[4])
    c.fill_rect(24, 7, 25, 9, st[2])

    # Horizontal Steel Cross-Arm Ring (x=8..23, y=11..13)
    c.fill_rect(8, 11, 23, 13, st[2])
    c.hline(9, 22, 11, st[4])

    # Front-Left & Front-Right Wide Reflex Megaphone Horns (y=8..17)
    # Left flared megaphone horn (x=2..11, y=8..17)
    c.fill_rect(8, 10, 11, 14, st[1])     # neck driver outline
    c.hline(9, 11, 11, st[4])
    c.hline(9, 11, 12, st[3])
    c.fill_rect(2, 8, 8, 16, st[1])       # flared bell material outline
    c.fill_rect(3, 9, 7, 10, cr[6])       # 3/4 top hood of horn
    c.fill_rect(6, 11, 7, 15, cw[4])      # outer bell cheek
    # Open left-front horn mouth showing dark interior & central acoustic bullet!
    c.fill_rect(3, 11, 5, 15, st[2])
    c.vline(3, 10, 15, cw[5])             # bright inner rim bevel inside dark contour
    c.set(4, 13, cw[4])                   # inner reflex cone

    # Right flared megaphone horn (x=20..29, y=8..17)
    c.fill_rect(20, 10, 23, 14, st[1])    # neck driver outline
    c.hline(20, 22, 11, st[4])
    c.hline(20, 22, 12, st[3])
    c.fill_rect(23, 8, 29, 16, st[1])     # flared bell material outline
    c.fill_rect(24, 9, 28, 10, cr[5])     # 3/4 top hood of horn
    c.fill_rect(24, 11, 25, 15, cw[3])    # outer bell cheek
    c.fill_rect(26, 11, 28, 15, st[2])    # open mouth interior
    c.vline(28, 10, 15, cw[4])            # bright inner rim bevel inside dark contour
    c.set(27, 13, cw[3])                  # inner reflex cone

    # Center-Front Forward-Facing Horn Bell (x=11..20, y=13..20)
    c.fill_rect(11, 13, 20, 20, st[1])
    c.hline(12, 19, 14, cr[6])            # 3/4 top hood lip
    c.stroke_rect(12, 15, 19, 19, cw[5])  # flared front rectangular rim inside contour
    c.fill_rect(13, 16, 18, 18, st[2])    # dark acoustic cavity
    c.fill_rect(15, 17, 16, 17, cw[4])    # central reflex driver cone!

    c.save("jp-j14-disaster-radio")


# ==============================================================================
# 9. jp-j14-fire-hydrant-jp (2x3 = 32x48, Class A)
# Bright red Japanese roadside steel fire-hose cabinet topped with round plaque
# ==============================================================================
def gen_fire_hydrant_jp() -> None:
    c = Canvas(32, 48)
    rd = P["red"]
    mp = P["maple"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cn = P["concrete"]
    cr = P["cream"]
    yl = P["yellow"]
    gl = P["glass"]

    # Ground drop shadow
    c.drop_shadow(7, 42, 28, 46)

    # Concrete Roadside Curb Pad (x=4..27, y=41..45)
    c.fill_rect(4, 41, 27, 45, cn[0])
    c.fill_rect(5, 41, 26, 42, cn[4])
    c.hline(5, 20, 41, cn[5])
    c.fill_rect(5, 43, 26, 44, cn[2])

    # Short Red Steel Cabinet Legs (x=7..9 and x=22..24, y=39..42)
    for lx in (7, 22):
        c.fill_rect(lx, 39, lx + 2, 42, mp[0])
        c.vline(lx + 1, 39, 41, rd[3])

    # 1) Top Round Red '消火栓' Hydrant Sign Plaque on Steel Pole (y=1..18)
    # Steel pole rising behind cabinet (x=14..17, y=13..19)
    c.fill_rect(14, 13, 17, 19, st[1])
    c.vline(15, 13, 18, cw[5])
    c.vline(16, 13, 18, st[3])

    # Circular Hydrant Sign (cx=15.5, cy=7.5, radius=6.2 -> y=1..14, x=9..22)
    # Subtle 1px silver backing disc offset right for 3/4 sign thickness
    c.fill_ellipse(16.2, 7.5, 6.2, 6.2, st[2])
    c.fill_ellipse(15.5, 7.5, 6.2, 6.2, mp[0])
    # Crisp white outer reflective ring
    c.fill_ellipse(15.5, 7.5, 5.4, 5.4, wh[6])
    # Bright vermilion-red inner circle
    c.fill_ellipse(15.5, 7.5, 4.1, 4.1, rd[3])
    c.fill_ellipse(14.5, 6.5, 2.3, 2.3, rd[4])
    # Crisp white '消火栓' kanji pixel strokes + white arrow/bar across sign center
    c.hline(12, 19, 7, wh[6])
    c.set(13, 6, wh[6])
    c.set(15, 6, wh[6])
    c.set(16, 8, wh[6])
    c.set(18, 6, wh[6])
    c.hline(13, 18, 9, wh[5])

    # 2) Bright Red Steel Fire-Hose Cabinet (`消火栓ホース格納箱`, x=5..26, y=18..39)
    # Overhanging 3/4 Sloped Weather-Hood Roof (x=4..27, y=18..24, 7px deep Class A top!)
    c.fill_rect(4, 18, 27, 24, mp[0])
    c.fill_rect(5, 19, 26, 23, rd[3])
    c.fill_rect(5, 19, 20, 21, rd[4])
    c.hline(6, 16, 19, rd[5])
    # Pole socket collar on top of cabinet roof
    c.fill_rect(14, 18, 17, 19, st[3])
    c.set(15, 18, cw[5])
    # Crisp front roof drip edge at y=23 + dark eave shadow at y=24..25
    c.hline(5, 25, 23, rd[5])
    c.hline(5, 26, 24, mp[0])

    # Front Double-Door Steel Cabinet Body (x=5..26, y=25..39)
    c.fill_rect(5, 25, 26, 39, mp[0])
    c.fill_rect(6, 25, 25, 38, rd[3])
    c.hline(6, 25, 25, mp[1])             # under-hood shadow
    c.vline(6, 26, 37, rd[4])             # left lit edge
    c.fill_rect(23, 26, 25, 38, rd[2])    # right shaded side
    c.vline(25, 26, 38, mp[2])

    # Recessed Double Doors & Center Seam
    c.stroke_rect(7, 26, 24, 37, mp[2])
    c.vline(15, 26, 37, mp[1])            # center door split
    c.vline(16, 26, 37, rd[4])

    # Upper Acrylic Inspection Window showing Coiled White Canvas Hose & Brass Nozzle!
    c.fill_rect(8, 27, 23, 31, gl[1])
    c.fill_rect(9, 28, 22, 30, gl[2])
    # Neatly folded/coiled cream fire hose layers inside window + golden brass nozzle
    c.hline(10, 18, 28, cr[5])
    c.hline(10, 19, 29, cr[6])
    c.hline(11, 18, 30, cr[4])
    c.fill_rect(20, 28, 21, 30, yl[4])    # brass fire nozzle!
    c.set(20, 28, yl[5])
    c.set(9, 28, gl[6])                   # window glass glint

    # Chrome T-handle latch in center + bold white '消火栓' stencil marks on lower doors
    c.fill_rect(14, 32, 17, 33, cw[5])
    c.set(15, 34, st[4])
    # Bold white stencil blocks on left & right lower door panels
    c.hline(9, 13, 35, wh[6])
    c.hline(10, 12, 36, wh[5])
    c.hline(18, 22, 35, wh[6])
    c.hline(19, 21, 36, wh[5])

    c.save("jp-j14-fire-hydrant-jp")


# ==============================================================================
# 10. jp-j14-aed-wall-box (2x2 = 32x32, Class A)
# Clean white-and-orange Japanese public wall-mounted AED cabinet with heart-bolt
# ==============================================================================
def gen_aed_wall_box() -> None:
    c = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    og = P["orange"]
    rd = P["red"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    fl = P["foliage"]

    # Wall/floor mounting drop shadow
    c.drop_shadow(7, 27, 28, 30)

    # Main White-and-Orange AED Steel Cabinet (x=5..26, y=3..28)
    # 1) Deep 3/4 Cabinet Top Surface (y=3..8, 6px deep Class A top!)
    c.fill_rect(5, 3, 26, 28, cw[0])
    c.fill_rect(6, 4, 25, 8, cw[4])
    c.fill_rect(6, 4, 19, 6, cw[5])
    c.hline(6, 25, 8, wh[6])              # crisp front top edge

    # Emergency Red-Orange Alarm Strobe Dome on top center (x=14..17, y=1..4)
    c.fill_rect(14, 2, 17, 4, rd[1])
    c.fill_rect(14, 2, 17, 3, og[4])
    c.hline(15, 16, 1, og[5])
    c.set(15, 2, wh[6])                   # bright strobe highlight

    # 2) Vibrant Safety-Orange Header Band with Crisp White 'AED' Lettering (y=9..13)
    c.fill_rect(6, 9, 25, 13, og[3])
    c.hline(6, 22, 9, og[4])
    # 'A' (x=7..9, y=10..12)
    c.vline(7, 11, 12, wh[6])
    c.vline(9, 11, 12, wh[6])
    c.set(8, 10, wh[6])
    c.hline(7, 9, 11, wh[6])
    # 'E' (x=11..13, y=10..12)
    c.vline(11, 10, 12, wh[6])
    c.hline(11, 13, 10, wh[6])
    c.set(12, 11, wh[6])
    c.hline(11, 13, 12, wh[6])
    # 'D' (x=15..17, y=10..12)
    c.vline(15, 10, 12, wh[6])
    c.set(16, 10, wh[6])
    c.set(16, 12, wh[6])
    c.set(17, 11, wh[6])
    # Glowing green 'OK / Standby' LED status badge on right of header (x=21..23)
    c.fill_rect(21, 10, 23, 12, gr[1])
    c.set(22, 11, fl[5])

    # 3) Clean White Front Cabinet Door (y=14..27)
    c.fill_rect(6, 14, 25, 27, wh[6])
    c.fill_rect(21, 14, 25, 27, cw[4])    # subtle right-side shading
    c.hline(6, 25, 26, og[3])             # bottom orange safety stripe
    c.hline(6, 25, 27, cw[3])

    # Left half of door: Iconic Heart-with-Lightning-Bolt Emblem (x=7..15, y=15..23)
    # Crisp 9x8 pixel Heart shape in bright red-orange
    c.hline(8, 10, 16, rd[3])
    c.hline(12, 14, 16, rd[3])
    c.hline(7, 15, 17, rd[3])
    c.hline(7, 15, 18, rd[3])
    c.hline(7, 15, 19, og[3])
    c.hline(8, 14, 20, og[3])
    c.hline(9, 13, 21, rd[3])
    c.hline(10, 12, 22, rd[3])
    c.set(11, 23, rd[2])
    # Top-left highlight on heart lobe
    c.set(8, 17, og[5])
    # Crisp White Lightning Bolt ('⚡') cutting diagonally through heart!
    c.set(12, 17, wh[6])
    c.set(11, 18, wh[6])
    c.hline(10, 12, 19, wh[6])
    c.set(11, 20, wh[6])
    c.set(10, 21, wh[6])

    # Right half of door: Clear Viewing Window revealing Orange/Teal AED Carry Unit (x=17..23, y=15..24)
    c.stroke_rect(17, 15, 23, 24, cw[2])
    c.fill_rect(18, 16, 22, 23, gl[5])
    # Portable AED machine visible inside window!
    c.fill_rect(19, 18, 21, 22, og[4])    # orange AED body
    c.hline(19, 21, 17, st[2])            # carry handle
    c.set(20, 19, tl[3])                  # teal power button
    c.set(20, 21, wh[6])
    c.set(18, 16, wh[6])                  # glass specular glint

    # Vertical silver door latch handle on right stile
    c.vline(24, 18, 22, st[3])
    c.set(24, 18, cw[5])

    c.save("jp-j14-aed-wall-box")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-postbox-red-sq", 2, 3, "A"),
    ("jp-j14-postbox-round-r", 2, 3, "A"),
    ("jp-j14-phonebooth-green", 2, 3, "A"),
    ("jp-j14-payphone-pink-w", 2, 2, "A"),
    ("jp-j14-postoffice-cnt", 4, 2, "B"),
    ("jp-j14-bank-atm-corner", 4, 3, "A"),
    ("jp-j14-koban-notice-bd", 3, 3, "A"),
    ("jp-j14-disaster-radio", 2, 4, "A"),
    ("jp-j14-fire-hydrant-jp", 2, 3, "A"),
    ("jp-j14-aed-wall-box", 2, 2, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 340
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J14 Konbini, Vending & Daily Infra - Batch j14_b06 Post, Phone, Bank & Civic Props (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_postbox_red_sq()
    gen_postbox_round_r()
    gen_phonebooth_green()
    gen_payphone_pink_w()
    gen_postoffice_cnt()
    gen_bank_atm_corner()
    gen_koban_notice_bd()
    gen_disaster_radio()
    gen_fire_hydrant_jp()
    gen_aed_wall_box()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
