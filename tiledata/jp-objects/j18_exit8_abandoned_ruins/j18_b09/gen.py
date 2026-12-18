#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b09
(탐험·폐허 조사 캠프·장비·조명 10종:
 노란 삼각대 휴대용 LED 탐험 투광기·폐허 탐험가 배낭·로프·안전모·무전기·
 빨간 휴대용 발전기와 노란 전선 릴·벽에 세워둔 알루미늄 탐험용 사다리·
 합판으로 급히 막아둔 폐허 문과 화살표·방수 장비 펠리칸 케이스와 식수통·
 노란 위험 경고 기둥과 주황 점멸등·지하 입구 침수방지 모래주머니 방벽·
 주황 배수 펌프 호스와 휴대 양수기·바닥 탐험가 분필·스프레이 유도 화살표)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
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
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.01)) ** 2 + ((y - cy) / max(ry, 0.01)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Ruin Grit & Moss Helper
# ---------------------------------------------------------------------------
def _draw_moss_patch(c: PixelCanvas, x0: int, y0: int, w: int, h: int) -> None:
    ms = P["moss"]
    fl = P["foliage"]
    for dy in range(h):
        for dx in range(w):
            if w > 2 and dx in (0, w - 1) and dy in (0, h - 1):
                continue
            v = (dx * 5 + dy * 3) % 4
            tone = ms[4] if (dy == 0 and v < 2) else (ms[3] if v != 3 else fl[2])
            if dy == h - 1:
                tone = ms[1]
            c.px(x0 + dx, y0 + dy, tone)


# ---------------------------------------------------------------------------
# 1. jp-j18-urbex-work-lmp (2x3 = 32x48, Class A)
# Bright yellow tripod-mounted portable LED construction floodlight
# illuminating a shadowy abandoned ruin.
# ---------------------------------------------------------------------------
def gen_urbex_work_lmp() -> None:
    c = PixelCanvas(32, 48)
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    pv = P["pavement"]
    cn = P["concrete"]

    # --- RUIN FLOOR SHADOW & WARM FLOODLIGHT CONE POOL (y=36..46) ---
    # Shadowy concrete floor base + warm amber/cream light pool in front of lamp
    c.ellipse_fill(16.0, 41.5, 12.5, 4.2, kr[1])
    c.ellipse_fill(15.5, 43.0, 10.5, 2.8, og[0])
    c.ellipse_fill(15.0, 43.5, 7.5, 2.0, yl[1])
    c.ellipse_fill(14.5, 44.0, 4.2, 1.2, yl[2])

    # Small broken concrete rubble chunk sitting in the warm light on left (x=3..8, y=40..43)
    c.rect(4, 41, 7, 43, pv[2])
    c.hline(4, 6, 41, cn[5])  # warm light catching top face of rubble
    c.px(7, 43, kr[0])

    # --- TELESCOPING YELLOW-AND-BLACK TRIPOD STAND (y=19..45) ---
    # Rear 3rd leg (offset higher at y=39 & darker for true 3/4 physical depth!)
    c.line(15, 32, 16, 39, yl[1])
    c.line(16, 32, 17, 39, kr[2])
    c.rect(15, 38, 17, 39, kr[0])  # rear rubber foot

    # Tripod leg brace struts connecting collar to front legs
    c.line(15, 36, 10, 39, st[2])
    c.line(16, 36, 21, 39, st[1])

    # Front-left yellow tubular leg -> rubber foot at (6..8, 43..44)
    c.line(14, 32, 7, 43, yl[0])
    c.line(15, 32, 8, 43, yl[4])
    c.line(14, 33, 7, 42, yl[3])
    c.rect(5, 43, 8, 44, kr[0])
    c.hline(6, 7, 43, kr[3])

    # Front-right yellow tubular leg -> rubber foot at (23..25, 43..44)
    c.line(17, 32, 24, 43, yl[0])
    c.line(16, 32, 23, 43, yl[3])
    c.line(17, 33, 24, 42, yl[2])
    c.rect(23, 43, 26, 44, kr[0])
    c.hline(24, 25, 43, kr[2])

    # Central vertical mast & locking collar hubs (x=13..18, y=19..36)
    c.rect(14, 20, 17, 35, kr[0])
    c.vline(15, 20, 26, st[5])  # upper chrome telescoping inner tube
    c.vline(16, 20, 26, st[3])
    c.vline(15, 27, 35, yl[4])  # lower yellow outer mast tube
    c.vline(16, 27, 35, yl[2])

    # Upper & lower twist-lock collars with red tightening knobs
    c.rect(13, 26, 18, 28, kr[1])
    c.hline(14, 17, 26, kr[3])
    c.px(19, 27, rd[4])  # red wing-knob
    c.px(18, 27, rd[2])
    c.rect(13, 31, 18, 33, kr[1])
    c.hline(14, 17, 31, kr[3])

    # Coiled heavy-duty orange/black power cord wrapping down mast to right floor
    for cx, cy in ((18, 21), (19, 23), (18, 25), (17, 29), (19, 35), (21, 39), (24, 41), (27, 42), (29, 43)):
        c.px(cx, cy, og[3])
        c.px(cx, cy + 1, kr[0])

    # --- U-SHAPED STEEL MOUNTING YOKE BRACKET (x=5..26, y=14..20) ---
    c.hline(7, 24, 19, kr[0])
    c.hline(8, 23, 20, st[2])
    c.vline(5, 13, 18, kr[1])
    c.vline(6, 13, 19, st[3])
    c.vline(25, 13, 19, st[2])
    c.vline(26, 13, 18, kr[0])
    c.px(4, 14, rd[3])   # left tilt-lock knob
    c.px(27, 14, rd[2])  # right tilt-lock knob

    # --- CLASS A DIE-CAST PORTABLE LED FLOODLIGHT HEAD (x=6..25, y=4..18) ---
    # Top padded carry handle above floodlight head (x=12..19, y=1..4)
    c.hline(13, 18, 1, kr[1])
    c.hline(13, 18, 2, yl[4])
    c.vline(12, 2, 4, kr[0])
    c.vline(19, 2, 4, kr[0])

    # Outer die-cast yellow & charcoal casing box (strictly vertical left/right walls!)
    c.box(6, 4, 25, 18, yl[0])

    # 5px deep 3/4 horizontal top plane with dark cooling heatsink fins (y=4..8)
    c.rect(7, 4, 24, 8, yl[4])
    c.hline(7, 24, 4, yl[5])
    # Recessed black aluminum heatsink fins across center-back of top plane (x=9..22, y=5..7)
    for fx in range(9, 23, 2):
        c.vline(fx, 5, 7, kr[1])
        c.vline(fx + 1, 5, 7, st[2])

    # Crisp 1px bright yellow front bezel rim (y=9) + 1px inner hood shadow (y=10)
    c.hline(7, 24, 9, yl[5])
    c.hline(7, 24, 18, yl[2])
    c.vline(7, 9, 17, yl[4])
    c.vline(24, 9, 17, yl[3])

    # Blazing High-Output COB LED Floodlight Array Face (x=8..23, y=10..17)
    c.rect(8, 10, 23, 17, kr[0])   # tempered glass gasket border
    c.rect(9, 11, 22, 16, yl[4])   # warm golden reflector glow
    c.rect(10, 11, 21, 16, cr[6])  # bright warm-white illuminated core

    # 2x3 Grid of ultra-bright LED emitter chips & chrome reflector dividers
    c.vline(13, 11, 16, cw[3])
    c.vline(18, 11, 16, cw[3])
    c.hline(9, 22, 13, yl[5])
    for lx in (11, 15, 20):
        for ly in (12, 15):
            c.px(lx, ly, wh[6])
            c.px(lx + 1, ly, wh[6])
            c.px(lx, ly - 1 if ly == 15 else ly, yl[5])

    # Warm corner bumper guards on floodlight frame
    for bx, by in ((6, 4), (25, 4), (6, 18), (25, 18)):
        c.px(bx, by, kr[0])

    c.save("jp-j18-urbex-work-lmp")


# ---------------------------------------------------------------------------
# 2. jp-j18-urbex-gear-bag (3x2 = 48x32, Class B)
# Urban-explorer rugged backpack resting beside coiled climbing rope,
# yellow helmet and portable radio. NO people.
# ---------------------------------------------------------------------------
def gen_urbex_gear_bag() -> None:
    c = PixelCanvas(48, 32)
    md = P["midori"]
    ms = P["moss"]
    kr = P["kuro"]
    ch = P["cha"]
    og = P["orange"]
    yl = P["yellow"]
    st = P["steel"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    gn = P["green"]
    rd = P["red"]

    # --- OPAQUE GROUND CONTACT SHADOW (x=3..45, y=24..30) ---
    c.ellipse_fill(14.0, 26.5, 11.0, 3.2, kr[1])
    c.ellipse_fill(31.0, 26.5, 13.0, 3.5, kr[1])
    c.hline(7, 42, 29, kr[0])

    # --- 1) RUGGED EXPEDITION BACKPACK ON LEFT (x=4..22, y=3..27) — ZERO PEOPLE! ---
    # Top webbed haul handle loop (x=11..15, y=2..4)
    c.hline(12, 14, 2, kr[1])
    c.px(11, 3, kr[0])
    c.px(15, 3, kr[0])

    # Rolled grey foam sleeping/sit pad strapped across top-back of pack (x=6..20, y=4..6)
    c.box(6, 4, 20, 6, kr[0])
    c.hline(7, 19, 4, st[4])
    c.hline(7, 19, 5, st[3])
    c.vline(9, 4, 6, og[3])   # orange lashing strap
    c.vline(17, 4, 6, og[3])

    # Main upright olive-drab & charcoal rucksack body (x=5..21, y=6..26)
    c.box(5, 6, 21, 26, md[0])
    # 6px deep 3/4 hooded top storm-flap lid (y=6..11) + 1px front rim (y=12) + 1px shadow (y=13)
    c.rect(6, 7, 20, 11, md[3])
    c.hline(7, 19, 7, md[5])
    c.hline(7, 18, 8, md[4])
    c.hline(6, 20, 12, ms[4])   # crisp 3/4 lid front piping
    c.hline(6, 20, 13, md[0])   # under-flap shadow

    # Main front body & protruding 3/4 lower utility pocket (x=6..20, y=14..25)
    c.rect(6, 14, 20, 25, md[2])
    # Side mesh pocket on left holding a cyan reusable Nalgene water bottle (x=3..5, y=15..24)
    c.box(3, 15, 5, 24, kr[0])
    c.rect(4, 15, 4, 18, gl[5])  # cyan bottle shoulder peeking out
    c.px(4, 14, kr[2])           # bottle cap
    c.rect(4, 19, 4, 23, kr[2])  # dark mesh netting

    # Side MOLLE pouch on right of pack + dangling orange locking carabiner (x=21..23, y=14..23)
    c.box(21, 15, 23, 24, md[0])
    c.rect(22, 16, 22, 23, md[2])
    c.px(21, 13, og[4])          # bright orange D-ring carabiner clipped to webbing
    c.px(22, 14, og[5])
    c.px(21, 14, st[5])

    # Protruding lower front zippered organizer pocket (x=7..19, y=17..25)
    c.box(7, 17, 19, 25, md[0])
    c.hline(8, 18, 18, md[4])    # 3/4 pocket top plane
    c.hline(8, 18, 19, kr[1])    # covered zipper track
    c.px(15, 19, st[5])          # silver zipper pull
    c.rect(8, 20, 18, 24, md[3])
    # High-vis orange reflective safety strip sewn onto front pocket
    c.hline(9, 17, 22, og[4])
    c.hline(11, 15, 22, yl[5])

    # Twin vertical leather/webbing compression straps & quick-release buckles (x=9 & x=17)
    for sx in (9, 17):
        c.vline(sx, 8, 17, ch[3])
        c.px(sx, 12, kr[0])      # black fastex buckle
        c.px(sx, 13, st[4])

    # Reinforced charcoal Cordura bottom boot of backpack (y=25..26)
    c.hline(6, 20, 25, kr[2])
    c.hline(6, 20, 26, kr[0])

    # --- 2) BRIGHT YELLOW SAFETY HELMET WITH LED HEADLAMP (upper-right x=25..36, y=7..16) ---
    # Resting right behind the rope coil; 3/4 domed hard-hat shell
    c.ellipse_fill(30.5, 12.0, 5.5, 4.2, yl[0])
    c.ellipse_fill(30.5, 11.8, 4.6, 3.4, yl[3])
    c.ellipse_fill(30.0, 10.2, 3.4, 2.0, yl[5])  # bright 3/4 crown highlight
    c.px(29, 9, wh[6])
    # Front helmet brim visor projecting forward-left (x=25..33, y=14..15)
    c.hline(25, 34, 14, yl[4])
    c.hline(25, 35, 15, yl[1])
    # Dark elastic headlamp strap wrapping around crown + glowing LED headlamp module
    c.hline(26, 35, 12, kr[1])
    c.box(27, 11, 30, 13, kr[0])
    c.rect(28, 12, 29, 12, cw[5])  # bright LED headlamp lens
    c.px(28, 11, gl[6])

    # --- 3) COILED CLIMBING ROPE ON GROUND (center-right x=23..37, y=16..28) ---
    # Outer elliptical coil of thick braided orange-and-cream kernmantle climbing rope
    c.ellipse_fill(30.0, 22.5, 7.2, 5.2, og[0])
    c.ellipse_fill(30.0, 22.2, 6.3, 4.3, og[3])
    c.ellipse_fill(30.0, 21.8, 5.4, 3.4, og[4])
    # Inner concentric rope ring texture & dark hollow center showing ground shadow
    c.ellipse_fill(30.0, 22.2, 4.2, 2.5, og[1])
    c.ellipse_fill(30.0, 22.0, 3.4, 1.9, og[4])
    c.ellipse_fill(30.0, 22.3, 2.1, 1.1, kr[1])
    # Crisp diagonal braided rope strand flecks (cream tracer flecks) & whipping tape tail
    for rx, ry in ((25, 20), (27, 19), (30, 18), (33, 19), (35, 21), (34, 24), (31, 25), (27, 25), (25, 23)):
        c.px(rx, ry, cr[5])
    # Rope tail end & metallic figure-8 belay carabiner resting atop coil
    c.hline(23, 26, 26, og[4])
    c.px(23, 26, wh[5])  # white taped rope tip
    c.rect(32, 20, 34, 21, st[5])
    c.px(33, 21, kr[1])

    # --- 4) RUGGED PORTABLE UHF WALKIE-TALKIE RADIO (front-right x=38..45, y=7..27) ---
    # Tall rubber ducky whip antenna (x=39, y=6..13) + volume knob (x=42, y=12..13)
    c.vline(39, 6, 13, kr[1])
    c.px(39, 6, kr[3])
    c.rect(42, 12, 43, 13, kr[2])
    # Upright rugged black radio body (x=38..44, y=13..27) with 3px 3/4 top shoulder
    c.box(38, 13, 44, 27, kr[0])
    c.rect(39, 14, 43, 15, kr[3])  # 3/4 top bevel of radio chassis
    c.rect(39, 16, 43, 26, kr[1])
    # High-vis orange PTT side button on left edge
    c.vline(38, 17, 20, og[4])
    # Backlit emerald-green LCD channel screen & tiny RX indicator LED
    c.px(42, 16, gn[5])
    c.rect(39, 17, 43, 19, gn[2])
    c.hline(40, 42, 18, gn[5])
    # Speaker grille slots & keypad buttons below screen
    c.hline(39, 43, 21, kr[3])
    c.hline(39, 43, 23, kr[2])
    c.px(40, 25, kr[4])
    c.px(42, 25, og[3])

    c.save("jp-j18-urbex-gear-bag")


# ---------------------------------------------------------------------------
# 3. jp-j18-urbex-generator (3x2 = 48x32, Class B)
# Compact red portable petrol field generator powering a coiled yellow
# heavy-duty extension-cord reel.
# ---------------------------------------------------------------------------
def gen_urbex_generator() -> None:
    c = PixelCanvas(48, 32)
    rd = P["red"]
    ak = P["aka"]
    kr = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]
    og = P["orange"]
    gn = P["green"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]

    # --- GROUND CONTACT SHADOW (x=2..46, y=25..30) ---
    c.rect(3, 27, 30, 29, kr[1])
    c.ellipse_fill(39.0, 27.5, 7.0, 2.2, kr[1])

    # --- 1) COMPACT RED TUBULAR-FRAME PETROL GENERATOR (left x=3..30, y=5..28) ---
    # Rear tubular steel roll-cage top bar (offset higher at y=5 for true 3/4 depth)
    c.hline(5, 28, 5, kr[2])
    c.hline(5, 28, 6, kr[0])

    # Rubber anti-vibration feet at bottom corners (y=28..29)
    for fx in (4, 10, 23, 28):
        c.rect(fx, 28, fx + 1, 29, kr[0])

    # Class B Deep 6px 3/4 Glossy Red Petrol Fuel Tank Top Plane (x=5..28, y=6..11)
    c.box(5, 6, 28, 13, rd[0])
    c.rect(6, 7, 27, 11, rd[3])
    c.hline(6, 26, 7, rd[5])   # specular red highlight along upper-left bevel
    c.hline(6, 27, 8, rd[4])

    # 3/4 Elliptical Chrome/Black Vented Fuel Filler Cap in center of tank (x=14..18, y=7..10)
    c.rect(14, 7, 18, 10, kr[0])
    c.rect(15, 7, 17, 9, st[5])
    c.px(16, 8, rd[4])         # red fuel vent lever on cap
    # Yellow warning label & fuel gauge window on right of tank top
    c.rect(22, 8, 25, 9, yl[4])
    c.px(23, 8, yl[5])
    c.px(10, 9, wh[5])         # tiny fuel-level sight dot

    # Crisp 1px bright red front tank lip (y=12) + 1px dark eave shadow (y=13)
    c.hline(5, 28, 12, rd[4])
    c.hline(5, 28, 13, rd[0])

    # Front tubular steel roll-cage uprights (strictly vertical at x=3..4 and x=29..30!)
    c.vline(3, 7, 27, kr[0])
    c.vline(4, 7, 27, st[2])
    c.vline(29, 7, 27, st[1])
    c.vline(30, 7, 27, kr[0])
    # Front upper & lower horizontal roll-cage bars
    c.hline(4, 29, 11, kr[2])
    c.hline(4, 29, 27, kr[1])

    # Generator Lower Bay (x=5..28, y=14..26): Left Control Panel + Right Petrol Engine
    # Left Electrical Control Panel Box (x=5..17, y=14..26)
    c.box(5, 14, 17, 26, kr[0])
    c.rect(6, 15, 16, 25, st[1])
    # Round analog voltmeter dial (x=7..9, y=16..18) + green AC pilot lamp + red breaker
    c.rect(7, 16, 9, 18, wh[5])
    c.px(8, 17, rd[3])         # meter needle
    c.px(11, 16, gn[5])        # glowing green power LED
    c.px(14, 16, rd[4])        # red engine run switch
    # Twin covered 100V AC sockets (x=7..15, y=20..24)
    c.box(7, 20, 10, 24, kr[0])
    c.rect(8, 21, 9, 23, st[3])
    c.box(12, 20, 15, 24, kr[0])
    c.rect(13, 21, 14, 23, yl[4])  # bright yellow heavy plug inserted into right AC socket!

    # Right Air-Cooled Engine & Recoil Starter Side (x=18..28, y=14..26)
    c.rect(18, 14, 28, 26, kr[1])
    # Brushed aluminum cylinder-head cooling fins (x=18..22, y=15..20)
    for fy in (15, 17, 19):
        c.hline(18, 22, fy, st[4])
        c.hline(18, 22, fy + 1, st[1])
    # Red circular recoil pull-starter housing on right (x=22..28, y=17..25)
    c.box(22, 17, 28, 25, rd[0])
    c.rect(23, 18, 27, 24, rd[3])
    c.rect(24, 20, 26, 22, kr[1])  # center starter grille
    c.px(25, 21, st[4])
    c.rect(20, 21, 21, 22, kr[3])  # black T-pull handle

    # --- 2) HEAVY YELLOW POWER CORD RUNNING ACROSS FLOOR TO REEL (x=13..34, y=23..29) ---
    cord_pts = [(13, 24), (14, 27), (16, 29), (19, 30), (23, 30), (27, 29), (31, 28), (34, 26)]
    for (x1, y1), (x2, y2) in zip(cord_pts, cord_pts[1:]):
        c.line(x1, y1, x2, y2, yl[4])
        c.line(x1, y1 + 1, x2, y2 + 1, yl[0])

    # --- 3) COILED YELLOW EXTENSION-CORD DRUM REEL ON RIGHT (x=32..45, y=8..28) ---
    # Blue/steel A-frame stand base feet (x=32..45, y=26..28) & top ergonomic carry handle (y=8..10)
    c.hline(33, 44, 27, st[2])
    c.hline(33, 44, 28, kr[0])
    c.rect(36, 8, 41, 9, kr[0])
    c.hline(37, 40, 8, bl[4])  # molded blue rubber handle grip
    c.vline(36, 9, 11, st[3])
    c.vline(41, 9, 11, st[2])

    # Drum spool 3/4 depth rim + wound bright-yellow heavy extension cable coils (x=33..44, y=11..25)
    # Rear drum flange edge shifted 1px up-left for 3/4 depth
    c.ellipse_fill(38.0, 17.5, 5.6, 6.2, bl[1])
    # Thick wound yellow cable core visible across top & sides of drum
    c.ellipse_fill(38.8, 18.2, 5.5, 6.2, yl[0])
    c.ellipse_fill(38.8, 18.0, 4.7, 5.3, yl[4])
    # Individual coiled yellow cable ridges across the 3/4 top/side of spool
    for cy in range(13, 24, 2):
        c.hline(35, 42, cy, yl[5])
        c.hline(35, 42, cy + 1, yl[2])

    # Front circular dark-blue steel drum faceplate & 4-outlet socket hub (cx=39, cy=19)
    c.ellipse_fill(39.0, 19.0, 3.8, 4.2, bl[2])
    c.ellipse_fill(39.0, 19.0, 3.0, 3.3, kr[1])
    # 4 outlet dots + red thermal overload breaker button in center hub
    c.px(38, 18, kr[4])
    c.px(40, 18, kr[4])
    c.px(38, 20, kr[4])
    c.px(40, 20, rd[4])  # red reset button
    # Small winding crank knob on outer front flange (x=42..43, y=16..17)
    c.rect(42, 16, 43, 17, kr[0])
    c.px(42, 16, yl[5])

    c.save("jp-j18-urbex-generator")


# ---------------------------------------------------------------------------
# 4. jp-j18-urbex-ladder-al (2x4 = 32x64, Class A)
# Extended lightweight aluminum folding exploration ladder leaning neatly
# against a ruined wall.
# ---------------------------------------------------------------------------
def gen_urbex_ladder_al() -> None:
    c = PixelCanvas(32, 64)
    cn = P["concrete"]
    pv = P["pavement"]
    sn = P["stone"]
    br = P["brick"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    og = P["orange"]
    kr = P["kuro"]

    # --- CLASS A RUINED CONCRETE WALL BACKDROP (x=4..27, y=2..56, strict vertical sides!) ---
    c.box(4, 2, 27, 56, pv[0])

    # 6px deep 3/4 broken concrete wall top coping slab (y=2..7) + 1px front edge (y=8) + 1px eave (y=9)
    c.rect(5, 3, 26, 7, cn[4])
    c.hline(5, 25, 3, cn[5])
    # Chipped missing concrete notch & protruding rusted rebar on right of wall top
    c.rect(22, 3, 26, 5, pv[2])
    c.hline(24, 27, 4, br[2])  # rusted rebar stub
    c.hline(5, 26, 8, cn[5])   # crisp 1px front wall top edge
    c.hline(5, 26, 9, pv[1])   # under-coping shadow

    # Weathered vertical concrete wall surface (x=5..26, y=10..55)
    c.rect(5, 10, 26, 55, cn[2])
    # Subtle plaster wear bands, exposed old red brick patch & diagonal structural crack
    c.rect(6, 11, 16, 26, cn[3])
    c.rect(19, 14, 25, 21, br[1])  # exposed crumbled brick pocket
    for by in (15, 18, 20):
        c.hline(20, 24, by, br[3])
    c.px(22, 16, cn[4])
    # Jagged wall crack descending middle-left
    c.line(7, 24, 11, 32, pv[0])
    c.line(11, 32, 9, 41, pv[0])
    c.px(8, 25, cn[4])
    # Damp lower wall stain & creeping green moss patches near base (y=46..55)
    c.rect(5, 48, 26, 55, pv[2])
    c.hline(5, 26, 55, pv[0])
    _draw_moss_patch(c, 5, 49, 5, 5)
    _draw_moss_patch(c, 22, 51, 4, 4)

    # Ground contact shadow & concrete floor dust in front of wall (y=56..62)
    c.rect(3, 56, 28, 60, kr[1])
    c.hline(5, 26, 61, kr[0])

    # --- CAST SHADOW OF LEANING LADDER ONTO THE RUINED WALL (offset +2px right, +1px down) ---
    c.vline(12, 10, 55, pv[1])
    c.vline(23, 10, 55, pv[1])
    for ry in (14, 20, 26, 38, 44, 50):
        c.hline(12, 23, ry + 1, pv[1])

    # --- EXTENDED LIGHTWEIGHT ALUMINUM FOLDING EXPLORATION LADDER (x=7..24, y=7..61) ---
    # Slight 3/4 forward lean: upper wall-contact tips at y=7..9 (x=9..10 & x=20..21),
    # stepping 1px wider/forward in lower half (x=8..9 & x=21..22) down to stabilizer bar at y=59..61!

    # 1) Upper non-marring orange rubber wall-bumper end caps (y=7..9)
    for lx in (9, 20):
        c.rect(lx, 7, lx + 1, 9, og[3])
        c.px(lx, 7, og[5])
        c.px(lx + 1, 9, og[1])

    # 2) Upper Ladder Section Aluminum Box-Stiles (y=10..31: left x=9..10, right x=20..21)
    for y in range(10, 32):
        # Left stile with crisp dark steel outer edge & brushed coolwhite specular highlight
        c.px(8, y, st[0])
        c.px(9, y, cw[5])
        c.px(10, y, st[4])
        # Right stile
        c.px(20, y, cw[4])
        c.px(21, y, st[3])
        c.px(22, y, st[0])

    # 3) Multi-Position Folding Hinge Locks at Mid-Height (y=31..35, hallmark of folding urbex ladder!)
    for hx in (8, 20):
        c.box(hx, 31, hx + 3, 35, kr[0])
        c.rect(hx + 1, 32, hx + 2, 34, kr[2])
        c.px(hx + 1, 33, og[4])  # bright orange safety release lock button
        c.px(hx + 2, 32, st[5])  # steel pivot rivet

    # 4) Lower Ladder Section Aluminum Box-Stiles (stepped 1px forward/outward: y=36..59)
    for y in range(36, 60):
        # Left lower stile (x=8..9, outer contour x=7)
        c.px(7, y, st[0])
        c.px(8, y, wh[6] if y < 48 else cw[5])
        c.px(9, y, st[4])
        c.px(10, y, st[1])
        # Right lower stile (x=21..22, outer contour x=23)
        c.px(20, y, st[1])
        c.px(21, y, cw[5])
        c.px(22, y, st[3])
        c.px(23, y, st[0])

    # 5) Horizontal Ribbed Aluminum Rungs (each shows 2px 3/4 top step plane + 1px dark underside!)
    upper_rungs = (13, 19, 25)
    for ry in upper_rungs:
        c.hline(10, 20, ry, cw[5])      # bright 3/4 rung top surface
        c.hline(10, 20, ry + 1, st[3])  # front milled anti-slip edge
        c.hline(10, 20, ry + 2, st[0])  # underside shadow
        c.px(9, ry + 1, st[5])          # stile weld rivet
        c.px(21, ry + 1, st[4])

    # Center double-rung flanking the folding hinge joint (y=30 & y=36)
    c.hline(10, 20, 29, cw[4])
    c.hline(10, 20, 30, st[1])
    lower_rungs = (37, 43, 49, 55)
    for ry in lower_rungs:
        c.hline(9, 21, ry, wh[5] if ry == 37 else cw[5])
        c.hline(9, 21, ry + 1, st[3])
        c.hline(9, 21, ry + 2, st[0])
        c.px(8, ry + 1, st[5])
        c.px(22, ry + 1, st[4])

    # 6) Flared Bottom Stabilizer Crossbar & Orange/Black Non-Slip Rubber Feet (x=5..26, y=59..62)
    c.box(5, 59, 26, 61, st[0])
    c.hline(8, 23, 59, cw[5])   # 3/4 top of aluminum stabilizer bar
    c.hline(8, 23, 60, st[3])
    # Heavy ribbed black & orange rubber stabilizer end boots
    for fx1, fx2 in ((5, 8), (23, 26)):
        c.rect(fx1, 59, fx2, 62, kr[0])
        c.hline(fx1 + 1, fx2 - 1, 59, og[4])
        c.hline(fx1 + 1, fx2 - 1, 60, kr[2])

    c.save("jp-j18-urbex-ladder-al")


# ---------------------------------------------------------------------------
# 5. jp-j18-urbex-board-up (3x3 = 48x48, Class A)
# Rough plywood planks hastily nailed across a broken ruin doorway marked
# with an orange spray-painted arrow.
# ---------------------------------------------------------------------------
def gen_urbex_board_up() -> None:
    c = PixelCanvas(48, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    br = P["brick"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    ik = P["ink"]

    # --- GROUND CONTACT SHADOW & RUBBLE THRESHOLD (x=3..44, y=43..46) ---
    c.rect(3, 44, 44, 46, kr[1])
    c.hline(5, 42, 46, kr[0])

    # --- CLASS A BROKEN RUIN CONCRETE DOORWAY WALL (x=4..43, y=2..44, strict vertical outer sides!) ---
    c.box(4, 2, 43, 44, pv[0])

    # 6px deep 3/4 concrete wall top slab (y=2..7) + 1px front lintel edge (y=8) + 1px shadow (y=9)
    c.rect(5, 3, 42, 7, cn[4])
    c.hline(5, 40, 3, cn[5])
    # Broken jagged concrete corner & exposed rust rebar on top-right (x=36..42, y=2..6)
    c.rect(36, 3, 42, 5, pv[2])
    c.hline(38, 43, 4, br[2])
    c.rect(11, 5, 16, 6, cn[3])  # dust patch on slab
    c.hline(5, 42, 8, cn[5])     # crisp 1px front lintel edge
    c.hline(5, 42, 9, pv[1])     # under-lintel eave shadow

    # Ruined concrete wall face surrounding the doorway (x=5..42, y=10..43)
    c.rect(5, 10, 42, 43, cn[2])
    c.rect(5, 10, 11, 32, cn[3])
    # Exposed crumbled red-brick masonry pocket on upper-left & mid-right wall
    c.rect(5, 15, 9, 21, br[1])
    for by in (16, 18, 20):
        c.hline(6, 8, by, br[3])
    c.rect(38, 24, 42, 30, br[1])
    for by in (25, 27, 29):
        c.hline(39, 41, by, br[3])
    # Wall cracks & damp moss along lower concrete plinth
    c.line(38, 11, 41, 18, pv[0])
    c.rect(5, 39, 42, 43, pv[2])
    _draw_moss_patch(c, 5, 39, 6, 5)
    _draw_moss_patch(c, 38, 40, 5, 4)

    # --- BROKEN DARK DOORWAY OPENING & SPLINTERED TIMBER JAMB (x=12..35, y=11..43) ---
    c.box(12, 11, 35, 43, dw[0])
    # Splintered wooden door frame jambs (2px thick)
    c.rect(13, 12, 14, 42, dw[3])
    c.rect(33, 12, 34, 42, dw[2])
    c.hline(13, 34, 12, dw[4])
    # Pitch-dark abandoned hallway void visible inside doorway gaps!
    c.rect(15, 13, 32, 42, kr[0])
    c.rect(17, 14, 30, 41, ik[0])
    # Cracked concrete doorway threshold step at bottom (x=11..36, y=42..44)
    c.rect(11, 42, 36, 44, pv[3])
    c.hline(11, 36, 42, cn[4])

    # --- HASTILY NAILED ROUGH PLYWOOD SHEET & CROSS-PLANKS (x=7..40, y=14..40) ---
    # 1) Main rough tan plywood board nailed across center of doorway (x=10..37, y=18..35)
    c.box(10, 18, 37, 35, dw[1])
    c.hline(11, 36, 18, cd[6])  # 1px 3/4 upper plywood thickness edge catching light
    c.rect(11, 19, 36, 34, cd[4])
    # Natural plywood veneer grain waves & splintered corner notches
    c.hline(12, 24, 21, cd[5])
    c.hline(22, 35, 28, cd[3])
    c.hline(13, 29, 32, sw[3])
    c.rect(10, 25, 11, 27, kr[0])  # ragged chipped notch on left edge of plywood
    c.hline(11, 36, 36, kr[0])     # drop shadow cast by plywood onto dark doorway

    # 2) Upper slightly canted rough pine barricade plank nailed across top (x=7..40, y=13..17)
    for x in range(7, 41):
        dy = 1 if x >= 25 else 0
        c.px(x, 13 + dy, dw[1])
        c.px(x, 14 + dy, sw[5])  # 3/4 top edge of plank
        c.px(x, 15 + dy, cd[4])
        c.px(x, 16 + dy, wd[4])
        c.px(x, 17 + dy, dw[0])

    # 3) Lower slightly canted rough timber plank nailed across bottom (x=8..39, y=35..40)
    for x in range(8, 40):
        dy = -1 if x >= 24 else 0
        c.px(x, 36 + dy, dw[1])
        c.px(x, 37 + dy, cd[5])  # 3/4 top edge of lower plank
        c.px(x, 38 + dy, wd[5])
        c.px(x, 39 + dy, wd[3])
        c.px(x, 40 + dy, dw[0])

    # Glinting silver nail heads hammered hastily into planks & plywood corners
    nails = [
        (9, 15), (13, 15), (34, 16), (38, 16),
        (12, 20), (35, 20), (12, 33), (35, 33),
        (10, 38), (14, 38), (33, 37), (37, 37),
    ]
    for nx, ny in nails:
        c.px(nx, ny, st[6])
        c.px(nx + 1, ny, dw[2])

    # --- BOLD ORANGE SPRAY-PAINTED EXPLORER DIRECTIONAL ARROW ON PLYWOOD (x=15..33, y=22..31) ---
    # Aerosol overspray halo & paint drips first so arrow shaft sits crisp on top
    for sx, sy in ((15, 24), (19, 23), (24, 23), (27, 21), (27, 31), (22, 29), (17, 29)):
        c.px(sx, sy, rd[3])
    c.vline(20, 28, 31, og[2])  # thin orange spray-paint drip running down plywood!
    c.vline(28, 29, 32, og[3])

    # Thick bright fluorescent-orange spray-painted arrow pointing right (`━━▶`)
    c.rect(16, 25, 28, 27, og[3])
    c.hline(17, 28, 26, og[5])  # hot bright orange core
    c.px(21, 26, yl[5])
    c.px(25, 26, yl[5])
    # Bold triangular arrowhead (x=27..33, y=22..30)
    for dx in range(6):
        x = 28 + dx
        half_h = 4 - (dx * 4) // 5
        c.vline(x, 26 - half_h, 26 + half_h, og[3])
        if half_h >= 1:
            c.vline(x, 26 - half_h + 1, 26 + half_h - 1, og[5])
    c.px(30, 26, yl[5])

    c.save("jp-j18-urbex-board-up")


# ---------------------------------------------------------------------------
# 6. jp-j18-urbex-supply-cr (3x2 = 48x32, Class B)
# Sturdy grey-and-orange waterproof hard equipment cases stacked beside
# clear emergency water jugs.
# ---------------------------------------------------------------------------
def gen_urbex_supply_cr() -> None:
    c = PixelCanvas(48, 32)
    st = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    og = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]

    # --- OPAQUE GROUND CONTACT SHADOW (x=2..45, y=25..30) ---
    c.rect(3, 27, 30, 29, kr[1])
    c.ellipse_fill(37.5, 27.5, 8.0, 2.5, kr[1])
    c.hline(5, 43, 29, kr[0])

    # --- 1) BOTTOM LARGE CHARCOAL-GREY WATERPROOF PELICAN EQUIPMENT CASE (x=3..29, y=14..28) ---
    c.box(3, 14, 29, 28, st[0])
    # Visible 3px 3/4 outer grey case lid ledge framing the upper stacked case (y=15..17)
    c.rect(4, 15, 28, 17, st[4])
    c.hline(4, 28, 15, st[5])
    # Crisp 1px front lid rim (y=18) + 1px dark O-ring gasket seam (y=19)
    c.hline(4, 28, 18, st[5])
    c.hline(4, 28, 19, kr[0])
    # Front molded grey hard-case body with corner ribs (y=20..27)
    c.rect(4, 20, 28, 27, st[2])
    c.vline(4, 15, 27, st[3])   # molded left bumper rib
    c.vline(5, 20, 27, st[3])
    c.vline(27, 20, 27, st[1])  # molded right bumper rib
    c.vline(28, 15, 27, st[1])
    # Twin high-vis orange throw latches on lower grey case (x=8..9 & x=23..24)
    for lx in (8, 23):
        c.rect(lx, 18, lx + 1, 22, og[4])
        c.px(lx, 18, og[5])
        c.px(lx + 1, 22, og[1])
    # Folded front rubberized haul handle & white waterproof equipment ID decal
    c.box(13, 22, 19, 25, kr[0])
    c.hline(14, 18, 23, kr[3])
    c.rect(14, 20, 18, 20, wh[5])  # barcode / ID tag
    c.px(11, 21, st[5])            # Purge valve knob

    # --- 2) TOP STACKED SAFETY-ORANGE WATERPROOF HARD CASE (x=6..26, y=4..16) ---
    c.box(6, 4, 26, 16, og[0])
    # 6px deep 3/4 molded top lid (y=5..10) with anti-slip stacking ribs!
    c.rect(7, 5, 25, 10, og[3])
    c.hline(7, 25, 5, og[5])
    for rx in (9, 13, 19, 23):
        c.vline(rx, 6, 9, og[4])
        c.vline(rx + 1, 6, 9, og[2])
    # White stencil cross/survey label on top of orange case (x=15..17, y=6..8)
    c.rect(15, 6, 17, 8, wh[5])
    c.px(16, 7, og[3])

    # Crisp 1px bright front lid edge (y=11) + 1px dark waterproof O-ring seam (y=12)
    c.hline(7, 25, 11, og[5])
    c.hline(7, 25, 12, kr[0])
    # Front face of orange case (y=13..15) + shadow cast onto grey case below (y=16..17)
    c.rect(7, 13, 25, 15, og[2])
    c.hline(7, 25, 16, st[1])
    # Charcoal snap latches & front grip handle on orange case
    for lx in (9, 22):
        c.rect(lx, 11, lx + 1, 14, kr[1])
        c.px(lx, 11, kr[3])
    c.hline(14, 18, 13, kr[0])
    c.hline(14, 18, 14, kr[2])
    c.px(12, 13, st[5])  # silver Vortex purge valve

    # --- 3) PAIR OF CLEAR POLYCARBONATE EMERGENCY WATER JUGS ON RIGHT (x=30..45, y=7..28) ---
    # Rear 12L clear water jug (x=30..38, y=7..25)
    c.box(30, 10, 38, 25, gl[1])
    # Molded top carry handle & red screw cap on rear jug (y=7..10)
    c.rect(33, 7, 36, 9, cw[4])
    c.px(34, 8, kr[1])          # handle grip hole
    c.rect(31, 8, 32, 9, rd[4])  # red filler cap
    # 3px 3/4 translucent top shoulder (y=10..12) + clear water level inside
    c.rect(31, 10, 37, 12, cw[4])
    c.rect(31, 13, 37, 24, gl[4])
    c.hline(31, 37, 14, gl[6])   # visible bright water meniscus surface!
    c.vline(31, 11, 24, cw[5])   # plastic specular highlight

    # Front-right 12L clear emergency water jug with spigot tap (x=35..44, y=10..28)
    c.box(35, 13, 44, 28, gl[1])
    # Molded top carry handle & bright red screw cap (y=10..13)
    c.box(39, 10, 43, 12, gl[2])
    c.hline(40, 42, 10, cw[5])
    c.px(41, 11, kr[1])          # hollow carry handle gap
    c.rect(36, 11, 38, 12, rd[4])
    c.hline(36, 38, 11, rd[5])

    # 4px deep 3/4 beveled clear jug top shoulder (y=13..16) + 1px shoulder ridge (y=17)
    c.rect(36, 13, 43, 16, cw[4])
    c.hline(36, 42, 13, wh[6])
    c.hline(36, 43, 17, gl[6])

    # Clear polycarbonate jug body filled to y=18 with clean drinking water!
    c.rect(36, 18, 43, 27, gl[4])
    c.hline(36, 43, 18, cw[5])   # shimmering water surface meniscus
    # Molded horizontal structural ribs & vertical glass refraction highlight
    c.hline(36, 43, 21, gl[3])
    c.hline(36, 43, 24, gl[3])
    c.vline(36, 18, 26, cw[5])
    c.vline(43, 18, 27, gl[2])

    # Waterproof white & blue "WATER / 飲料水" label band + red dispenser spigot at bottom-left
    c.rect(38, 20, 42, 23, wh[5])
    c.hline(39, 41, 21, gl[3])
    c.px(40, 22, rd[4])
    # Little white/red push-spigot tap sticking out lower-left (x=34..36, y=25..26)
    c.rect(34, 25, 35, 26, wh[5])
    c.px(34, 24, rd[4])

    c.save("jp-j18-urbex-supply-cr")


# ---------------------------------------------------------------------------
# 7. jp-j18-urbex-caution-p (2x3 = 32x48, Class A)
# Yellow reflective hazard warning post paired with a glowing amber
# battery-powered blinking beacon.
# ---------------------------------------------------------------------------
def gen_urbex_caution_p() -> None:
    c = PixelCanvas(32, 48)
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]

    # --- GROUND CONTACT SHADOW & WARM AMBER BEACON GLOW ON FLOOR (y=38..46) ---
    c.ellipse_fill(12.0, 42.0, 9.0, 3.2, kr[1])
    c.ellipse_fill(22.0, 42.5, 7.5, 2.8, og[0])
    c.ellipse_fill(22.5, 43.0, 4.8, 1.6, yl[1])

    # --- 1) WEIGHTED RUBBER BASE & YELLOW REFLECTIVE HAZARD BOLLARD POST (x=4..18, y=5..44) ---
    # Weighted black octagonal rubber base (x=4..18, y=38..44) with 4px 3/4 top plane (y=38..41)
    c.box(5, 38, 17, 44, kr[0])
    c.vline(4, 39, 43, kr[0])
    c.vline(18, 39, 43, kr[0])
    c.rect(5, 39, 17, 41, kr[2])
    c.hline(6, 16, 39, kr[3])    # 3/4 rubber base top bevel
    # Yellow reflective collar ring at base of post
    c.hline(8, 14, 40, yl[3])
    c.hline(5, 17, 42, kr[3])    # front lip of weighted base
    c.hline(5, 17, 43, kr[1])

    # Cylindrical yellow-and-black chevron reflective warning post (x=8..14, y=6..39)
    c.box(8, 6, 14, 39, kr[0])
    # 4px 3/4 elliptical domed yellow top cap (y=5..8) + plastic chain-loop ears!
    c.hline(9, 13, 5, yl[0])
    c.rect(9, 6, 13, 8, yl[4])
    c.hline(9, 12, 6, yl[5])
    c.px(10, 6, wh[6])           # bright specular dot on post dome
    c.hline(9, 13, 9, yl[5])     # front rim of cap
    # Side chain-ring eyelets near top of post (x=6..7 & x=15..16, y=8..9)
    c.rect(6, 8, 7, 9, yl[3])
    c.rect(15, 8, 16, 9, yl[2])

    # Alternating diagonal yellow reflective & dark charcoal hazard stripes along post shaft (y=10..39)
    for y in range(10, 39):
        for x in range(9, 14):
            band = ((x - 9) + y) // 3 % 2
            if band == 0:
                tone = yl[5] if x == 10 else (yl[4] if x <= 11 else yl[3])
                # Warm amber catchlight on right edge near the glowing beacon (y=20..30)
                if x == 13 and 20 <= y <= 30:
                    tone = og[4]
            else:
                tone = kr[2] if x == 10 else kr[1]
            c.px(x, y, tone)

    # Reflective Warning Placard Sign bolted mid-post (x=5..17, y=13..23)
    c.box(5, 13, 17, 23, kr[0])
    c.hline(6, 16, 13, wh[6])    # 1px top placard thickness
    c.rect(6, 14, 16, 22, yl[4])
    c.box(6, 14, 16, 22, yl[5])
    # Crisp dark hazard triangle & `!` mark centered on sign
    c.px(11, 15, kr[0])
    c.hline(10, 12, 16, kr[0])
    c.hline(10, 12, 17, kr[0])
    c.hline(9, 13, 18, kr[0])
    c.hline(9, 13, 19, kr[0])
    c.hline(8, 14, 20, kr[0])
    # Bright yellow inner `!` cutout
    c.vline(11, 16, 18, yl[5])
    c.px(11, 19, kr[0])
    c.px(11, 20, yl[5])
    # Reflective red-white bottom stripe on sign
    c.hline(7, 15, 21, rd[4])
    c.px(9, 21, wh[6])
    c.px(13, 21, wh[6])

    # --- 2) PORTABLE BATTERY-POWERED GLOWING AMBER BLINKING BEACON (x=16..28, y=20..44) ---
    # Heavy yellow-and-black steel battery box resting beside post (x=16..28, y=32..44)
    c.box(16, 32, 28, 44, kr[0])
    # 4px deep 3/4 battery-box top plane (y=32..35) + 1px front lip (y=36)
    c.rect(17, 33, 27, 35, yl[3])
    c.hline(17, 27, 33, og[4])   # bathed in warm amber light from strobe dome above!
    c.px(26, 34, st[5])          # metal toggle power switch
    c.hline(17, 27, 36, yl[5])   # crisp 1px front lip
    # Front face of battery unit (y=37..43) with black rubber corner bumpers & hazard stripe
    c.rect(17, 37, 27, 43, yl[3])
    c.rect(17, 37, 18, 43, kr[1])
    c.rect(26, 37, 27, 43, kr[1])
    c.rect(19, 39, 25, 41, kr[0])
    c.hline(20, 24, 40, og[4])   # reflective battery status label

    # Chrome wire guard arch over the beacon dome (x=18..26, y=20..32)
    c.hline(20, 24, 20, st[4])
    c.vline(18, 22, 32, st[3])
    c.vline(26, 22, 32, st[2])

    # Glowing Amber Cylindrical Fresnel Blinking Strobe Lens (x=19..25, y=21..32)
    # Black mounting collar ring at base (y=31..32)
    c.rect(19, 31, 25, 32, kr[1])
    c.hline(20, 24, 31, kr[3])
    # 4px 3/4 rounded amber Fresnel dome cap (y=21..24) + ribbed glowing body (y=25..30)
    c.hline(20, 24, 21, og[2])
    c.rect(19, 22, 25, 30, og[3])
    c.hline(20, 24, 22, og[5])
    c.hline(20, 24, 23, yl[5])
    # Blazing white-hot LED/xenon flash core inside the amber Fresnel ribs!
    c.rect(20, 24, 24, 29, og[4])
    c.rect(21, 24, 23, 28, yl[5])
    c.rect(21, 25, 22, 27, wh[6])
    # Fresnel horizontal lens refraction ridges
    c.hline(19, 25, 26, og[5])
    c.hline(19, 25, 29, og[2])
    # Subtle warm star-glint pixels right next to the lens edge (binary alpha 255!)
    c.px(17, 26, yl[5])
    c.px(27, 26, yl[5])
    c.px(22, 19, yl[4])

    c.save("jp-j18-urbex-caution-p")


# ---------------------------------------------------------------------------
# 8. jp-j18-urbex-sandbags (3x2 = 48x32, Class B)
# Weathered stacked beige flood-control sandbags guarding an underground
# subway stair entrance.
# ---------------------------------------------------------------------------
def gen_urbex_sandbags() -> None:
    c = PixelCanvas(48, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    cr = P["cream"]
    sw = P["straw"]
    sl = P["soil"]
    wd = P["wood"]
    bl = P["blue"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    ik = P["ink"]

    # --- 1) UNDERGROUND SUBWAY STAIRWELL ENTRANCE PARAPET & DESCENDING STEPS (x=4..43, y=1..18) ---
    # U-shaped concrete subway entrance wing curbs framing the descending stairwell
    c.box(4, 1, 43, 16, pv[0])
    # 4px deep 3/4 concrete coping top along rear & left/right wing walls
    c.rect(5, 2, 42, 4, cn[4])
    c.hline(5, 41, 2, cn[5])
    c.rect(5, 5, 10, 15, cn[4])   # left concrete curb top
    c.rect(37, 5, 42, 15, cn[3])  # right concrete curb top
    c.vline(10, 5, 15, pv[1])
    c.vline(37, 5, 15, pv[1])
    # Front bevel of concrete stairwell curb walls
    c.hline(11, 36, 5, pv[2])

    # Recessed Dark Descending Subway Stairwell Mouth (x=11..36, y=6..17)
    c.rect(11, 6, 36, 17, kr[0])
    c.rect(12, 7, 35, 16, ik[0])
    # 3 descending concrete steps with yellow tactile subway stair nosing disappearing into gloom!
    # Step 1 (highest, front-most near entrance, y=13..15 — partly behind sandbags)
    c.hline(12, 35, 13, yl[3])    # yellow tactile safety strip
    c.hline(12, 35, 14, pv[3])
    # Step 2 (deeper down, y=10..12)
    c.hline(13, 34, 10, yl[2])
    c.hline(13, 34, 11, pv[2])
    c.hline(13, 34, 12, pv[0])
    # Step 3 (deepest visible step in dark flooded shaft, y=8..9)
    c.hline(14, 33, 8, pv[1])
    c.hline(14, 33, 9, kr[0])
    # Brushed stainless-steel subway handrail descending along inner left wall (x=12..14, y=3..12)
    c.line(12, 12, 14, 4, st[4])
    c.line(12, 13, 14, 5, st[2])
    c.vline(14, 4, 8, st[3])

    # --- 2) GROUND SHADOW & BLUE WATERPROOF FLOOD TARP SKIRT (x=2..45, y=25..30) ---
    c.rect(3, 27, 44, 29, kr[1])
    c.hline(5, 42, 30, kr[0])
    # Blue polyethylene flood-barrier tarpaulin tucked under & peeking out beneath sandbags!
    for tx1, tx2, ty in ((4, 14, 27), (18, 29, 28), (33, 43, 27)):
        c.hline(tx1, tx2, ty, bl[3])
        c.hline(tx1 + 1, tx2 - 1, ty + 1, bl[1])
    # Blue tarp edge folded up slightly behind top sandbag row (y=13)
    c.hline(12, 22, 13, bl[3])
    c.hline(27, 36, 13, bl[2])

    # --- 3) STACKED WEATHERED BEIGE BURLAP SANDBAGS BARRICADE (3 courses, x=3..44, y=12..28) ---
    def draw_sandbag(x0: int, y0: int, w: int, h: int, damp: bool = False, knot_right: bool = True) -> None:
        """Draws one plump 3/4 burlap sandbag with 3px rounded top plane, twine tie & seam shadow."""
        # Dark burlap contour
        c.box(x0, y0, x0 + w - 1, y0 + h - 1, sl[0])
        # Cut corner pixels for plump pillow silhouette
        c.px(x0, y0, sl[1])
        c.px(x0 + w - 1, y0, sl[1])

        top_c1 = sw[4] if damp else cr[5]
        top_c2 = sw[3] if damp else cr[4]
        front_c = sl[3] if damp else sw[3]
        shade_c = sl[2] if damp else sw[1]

        # 3px plump 3/4 top surface of sandbag
        c.hline(x0 + 1, x0 + w - 2, y0 + 1, top_c1)
        c.hline(x0 + 1, x0 + w - 2, y0 + 2, top_c2)
        if h >= 6:
            c.hline(x0 + 1, x0 + w - 2, y0 + 3, top_c2 if not damp else sw[2])
            front_y = y0 + 4
        else:
            front_y = y0 + 3

        # Front belly & bottom crease shadow
        for yy in range(front_y, y0 + h - 1):
            c.hline(x0 + 1, x0 + w - 2, yy, front_c if yy == front_y else shade_c)

        # Burlap weave texture dots
        c.px(x0 + 3, y0 + 2, sw[2])
        if w >= 9:
            c.px(x0 + w - 4, y0 + 2, cr[3] if not damp else sl[3])

        # Choked twine-tied bag neck ear on left or right end
        kx = (x0 + w - 2) if knot_right else (x0 + 1)
        c.vline(kx, y0 + 1, y0 + h - 2, wd[2])  # dark twine tie constriction
        ear_x = (x0 + w - 1) if knot_right else x0
        c.vline(ear_x, y0 + 2, y0 + h - 2, top_c2)

    # Bottom Course (4 wide damp mud-stained sandbags resting on tarp, y=22..27)
    draw_sandbag(3, 22, 11, 6, damp=True, knot_right=True)
    draw_sandbag(13, 22, 11, 6, damp=True, knot_right=False)
    draw_sandbag(23, 22, 11, 6, damp=True, knot_right=True)
    draw_sandbag(33, 22, 11, 6, damp=True, knot_right=False)

    # Middle Course (staggered running-bond 4 beige sandbags, y=17..22)
    draw_sandbag(5, 17, 10, 6, damp=False, knot_right=False)
    draw_sandbag(14, 17, 11, 6, damp=False, knot_right=True)
    draw_sandbag(24, 17, 10, 6, damp=True, knot_right=False)
    draw_sandbag(33, 17, 10, 6, damp=False, knot_right=True)

    # Top Course (3 plump sun/lamp-lit beige sandbags crowning the flood wall, y=13..18)
    draw_sandbag(8, 13, 11, 5, damp=False, knot_right=True)
    draw_sandbag(18, 13, 11, 5, damp=False, knot_right=False)
    draw_sandbag(28, 13, 11, 5, damp=False, knot_right=True)

    # Weathered damp moss & mud flecks along lower sandbag joints
    _draw_moss_patch(c, 11, 24, 4, 3)
    _draw_moss_patch(c, 32, 25, 4, 3)

    c.save("jp-j18-urbex-sandbags")


# ---------------------------------------------------------------------------
# 9. jp-j18-urbex-hose-reel (2x3 = 32x48, Class A)
# Heavy orange drainage pump hose coiled beside a muddy portable electric
# sump pump.
# ---------------------------------------------------------------------------
def gen_urbex_hose_reel() -> None:
    c = PixelCanvas(32, 48)
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    tl = P["teal"]
    st = P["steel"]
    kr = P["kuro"]
    sl = P["soil"]
    ea = P["earth"]
    gl = P["glass"]
    ap = P["asphalt"]
    cw = P["coolwhite"]

    # --- MUDDY DRAINAGE PUDDLE & CONTACT SHADOW ON FLOOR (y=35..46) ---
    c.ellipse_fill(16.0, 41.5, 13.5, 4.5, ap[0])
    c.ellipse_fill(18.0, 42.5, 10.5, 3.0, gl[1])  # dark wet water puddle sheen
    c.hline(14, 21, 44, gl[3])                     # wet puddle reflection highlight
    c.ellipse_fill(10.0, 38.5, 7.5, 2.5, sl[1])    # muddy grime under reel cart

    # --- 1) UPRIGHT TUBULAR STEEL HOSE REEL CART WITH COILED ORANGE DRAIN HOSE (x=3..22, y=4..37) ---
    # Upper ergonomic steel push-handle arch of cart (x=6..17, y=3..7)
    c.hline(7, 16, 3, kr[1])
    c.hline(7, 16, 4, st[4])
    c.vline(6, 4, 8, st[3])
    c.vline(17, 4, 8, st[2])

    # Left & right circular/octagonal steel reel side-flange discs + A-frame legs
    c.box(4, 8, 5, 29, st[0])
    c.vline(4, 9, 28, st[4])
    c.box(18, 8, 19, 29, st[0])
    c.vline(18, 9, 28, st[3])

    # Thick Coiled Bright-Orange Heavy PVC Drainage Hose Wound Around Drum (x=6..17, y=7..29)
    # 5 fat vertical/helical hose wraps showing 3/4 rounded top curvature (y=7..11) + front ribs!
    c.box(6, 7, 17, 29, og[0])
    for wrap_idx, wx in enumerate((6, 9, 12, 15)):
        w_end = min(wx + 2, 17)
        # 5px 3/4 top curvature of coiled hose drum (y=7..11)
        c.rect(wx, 8, w_end, 11, og[4])
        c.hline(wx, w_end, 8, og[5])
        if wrap_idx in (1, 2):
            c.px(wx + 1, 8, yl[5])  # wet specular highlight on crown of hose coil
        # Front cylindrical hose body (y=12..27) + bottom shadow (y=28)
        c.rect(wx, 12, w_end, 25, og[3])
        c.vline(wx + 1, 11, 24, og[4])
        c.rect(wx, 26, w_end, 28, og[2])
        # Deep groove seam between adjacent hose coils
        if wx > 6:
            c.vline(wx, 8, 28, rd[1])
    # Mud splatters across lower hose coils
    c.rect(8, 24, 10, 26, sl[3])
    c.rect(13, 25, 15, 27, ea[2])

    # Hand-crank axle & folding handle on right side of reel (x=20..24, y=16..20)
    c.hline(19, 22, 18, st[4])
    c.vline(22, 16, 18, st[3])
    c.rect(22, 15, 24, 16, kr[1])  # black rotating crank grip

    # Cart bottom steel support legs & muddy rubber wheels (x=4..19, y=30..37)
    c.rect(4, 30, 6, 36, kr[0])    # left rubber wheel
    c.vline(5, 31, 35, kr[2])
    c.vline(7, 29, 35, st[3])
    c.vline(16, 29, 34, st[2])
    c.hline(7, 15, 35, st[1])

    # --- 2) MUDDY PORTABLE ELECTRIC SUBMERSIBLE SUMP PUMP (front-right x=16..29, y=19..43) ---
    # Top molded black carry handle above pump motor head (x=20..25, y=19..22)
    c.hline(21, 24, 19, kr[3])
    c.hline(20, 25, 20, kr[0])
    c.vline(20, 20, 22, kr[1])
    c.vline(25, 20, 22, kr[0])

    # Waterproof black rubber power cord arcing out from top gland to upper-right edge
    c.line(26, 23, 29, 27, kr[1])
    c.vline(29, 27, 35, kr[0])

    # Class A Cylindrical Sump Pump Motor Housing (x=17..28, y=22..43)
    # 5px 3/4 elliptical cast-iron/teal top motor cap (y=22..26) + 1px rim (y=27)
    c.ellipse_fill(22.5, 24.5, 5.5, 2.6, tl[0])
    c.ellipse_fill(22.5, 24.3, 4.6, 1.9, tl[3])
    c.hline(20, 24, 23, tl[4])     # bright 3/4 top cap sheen
    c.hline(18, 27, 27, st[4])     # bolted stainless collar flange

    # Cylindrical teal-blue industrial pump body (x=17..28, y=28..38)
    c.box(17, 28, 28, 38, tl[0])
    c.rect(18, 28, 27, 38, tl[2])
    c.rect(19, 28, 21, 37, tl[4])  # 3/4 cylindrical left-front highlight
    c.rect(25, 28, 27, 38, tl[1])  # cylindrical right-side core shadow
    # Metal nameplate & caked dried brown mud splatters on lower pump housing!
    c.rect(22, 30, 24, 32, cw[4])  # spec plate
    c.rect(18, 34, 21, 37, sl[3])  # mud caked on side
    c.rect(22, 36, 26, 38, ea[2])
    c.px(23, 35, ea[3])

    # Lower Perforated Steel Suction Strainer Base (x=17..28, y=39..43) sitting in puddle
    c.box(17, 39, 28, 43, st[0])
    c.rect(18, 39, 27, 42, st[2])
    for sx in (19, 21, 23, 25):
        c.vline(sx, 40, 41, kr[0])  # dark water intake strainer slots
    # Muddy ring around base of strainer
    c.hline(18, 27, 42, sl[2])

    # --- 3) BRASS CAMLOCK COUPLING & THICK ORANGE DISCHARGE HOSE LOOP ON FLOOR ---
    # Side discharge elbow & brass Camlock coupler on left of pump (x=14..17, y=33..36)
    c.rect(14, 33, 17, 36, yl[3])
    c.hline(14, 16, 33, yl[5])
    c.hline(14, 17, 36, yl[1])

    # Thick heavy orange discharge hose curving from coupler across front-left floor (x=4..15, y=34..45)
    hose_arc = [(13, 35), (10, 36), (7, 38), (5, 40), (6, 42), (9, 43), (13, 44)]
    for hx, hy in hose_arc:
        c.rect(hx, hy - 1, hx + 2, hy + 1, og[0])
        c.rect(hx, hy - 1, hx + 1, hy, og[4])
        c.px(hx, hy - 1, og[5])
    # Brass open nozzle collar at end of hose resting by puddle (x=14..15, y=43..45)
    c.rect(14, 43, 15, 45, yl[4])
    c.px(15, 44, kr[0])

    c.save("jp-j18-urbex-hose-reel")


# ---------------------------------------------------------------------------
# 10. jp-j18-urbex-chalk-arw (3x1 = 48x16, Class C)
# Walkable ground decal of bright orange spray-painted explorer directional
# arrows and exit marks on concrete.
# ---------------------------------------------------------------------------
def gen_urbex_chalk_arw() -> None:
    c = PixelCanvas(48, 16)
    pv = P["pavement"]
    tm = P["tarmac"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]

    # --- TRANSPARENT-EDGED WEATHERED CONCRETE SCUFF & HAIRLINE CRACKS (NO rectangular box!) ---
    # Subtle low-contrast concrete dust patches beneath the paint marks so edges stay 100% transparent
    c.ellipse_fill(11.0, 8.0, 7.5, 4.8, pv[2])
    c.ellipse_fill(31.0, 8.0, 14.0, 5.2, pv[2])
    c.ellipse_fill(29.0, 8.0, 10.0, 3.8, tm[3])

    # Hairline concrete floor crack meandering diagonally under the arrow
    crack_pts = [(19, 13), (23, 10), (26, 8), (28, 5), (31, 3)]
    for (x1, y1), (x2, y2) in zip(crack_pts, crack_pts[1:]):
        c.line(x1, y1, x2, y2, pv[0])
        c.px(x1 + 1, y1, pv[3])

    # --- 1) LEFT EXPLORER CHALK SURVEY QUADRANT / EXIT TALLY MARK (x=4..15, y=4..12) ---
    # Urbex search-cleared diamond/X mark + "08" / exit bar in dusty white-yellow chalk!
    c.line(5, 5, 11, 11, cr[5])
    c.line(5, 11, 11, 5, cr[5])
    c.px(8, 8, wh[6])
    # Chalk quadrant dots (clear/safe survey notation)
    c.px(8, 5, yl[5])
    c.px(8, 11, cr[4])
    c.px(5, 8, cr[4])
    # Vertical chalk exit portal bracket `[->` on x=13..15
    c.vline(13, 5, 11, cr[5])
    c.px(14, 5, cr[5])
    c.px(14, 11, cr[5])

    # --- 2) BRIGHT FLUORESCENT-ORANGE SPRAY-PAINTED EXPLORER CHEVRON & BOLD ARROW (x=17..44, y=3..13) ---
    # Realistic aerosol spray-paint overspray speckles & dark contrast halo
    overspray = [
        (17, 5), (19, 3), (23, 4), (27, 5), (32, 5), (35, 2), (40, 4),
        (18, 11), (22, 12), (26, 11), (31, 11), (35, 13), (41, 11), (45, 8),
    ]
    for sx, sy in overspray:
        c.px(sx, sy, rd[3] if (sx + sy) % 2 == 0 else og[2])

    # Lead-in spray-painted double chevron `>` at (x=18..22, y=5..11)
    for dy in range(-3, 4):
        cx = 21 - abs(dy)
        c.px(cx - 1, 8 + dy, og[1])
        c.px(cx, 8 + dy, og[4])
        c.px(cx + 1, 8 + dy, og[5] if abs(dy) <= 1 else og[3])

    # Main bold spray-painted directional shaft (x=24..36, y=6..10, foreshortened for 3/4 ground plane)
    c.hline(24, 36, 6, og[2])
    c.hline(24, 37, 7, og[4])
    c.hline(24, 38, 8, og[5])   # hot fluorescent core
    c.hline(24, 37, 9, og[4])
    c.hline(24, 36, 10, og[1])  # dark underside edge on concrete
    # Hot yellow-orange wet center streak along shaft
    c.hline(26, 35, 8, yl[5])

    # Bold spray-painted arrowhead pointing right (`▶`, x=36..44, y=3..13)
    for dx in range(9):
        x = 36 + dx
        half_h = 5 - (dx * 5) // 8
        c.vline(x, 8 - half_h, 8 + half_h, og[2])
        if half_h >= 1:
            c.vline(x, 8 - half_h + 1, 8 + half_h - 1, og[4])
        if half_h >= 2:
            c.vline(x, 8 - half_h + 2, 8 + half_h - 2, og[5])
        c.px(x, 8 + half_h, og[1])
    c.hline(37, 40, 8, yl[5])
    c.px(44, 8, og[4])

    c.save("jp-j18-urbex-chalk-arw")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-urbex-work-lmp", 2, 3, "A"),
    ("jp-j18-urbex-gear-bag", 3, 2, "B"),
    ("jp-j18-urbex-generator", 3, 2, "B"),
    ("jp-j18-urbex-ladder-al", 2, 4, "A"),
    ("jp-j18-urbex-board-up", 3, 3, "A"),
    ("jp-j18-urbex-supply-cr", 3, 2, "B"),
    ("jp-j18-urbex-caution-p", 2, 3, "A"),
    ("jp-j18-urbex-sandbags", 3, 2, "B"),
    ("jp-j18-urbex-hose-reel", 2, 3, "A"),
    ("jp-j18-urbex-chalk-arw", 3, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 336
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b09 Urbex Survey Camp, Gear & Lighting (4x QA + 1x | fable-city.json)",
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
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j18-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_urbex_work_lmp()
    gen_urbex_gear_bag()
    gen_urbex_generator()
    gen_urbex_ladder_al()
    gen_urbex_board_up()
    gen_urbex_supply_cr()
    gen_urbex_caution_p()
    gen_urbex_sandbags()
    gen_urbex_hose_reel()
    gen_urbex_chalk_arw()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
