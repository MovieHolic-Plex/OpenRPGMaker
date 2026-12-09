#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b04
(일본 클래식카·JDM 스포츠카·캠핑밴 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (parked unmanned vehicles)
  - True 3/4 top-down orthographic perspective (clear roof, hood, trunk & awning top planes)
"""

from __future__ import annotations

import json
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

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.px(x, y, c)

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

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


def draw_jdm_wheel(
    c: PixelCanvas,
    cx: int,
    cy: int,
    diameter: int,
    rim_style: str = "silver",
    arch_col: RGBA | None = None,
) -> None:
    """
    Draw sculpted wheel-well arch + circular rubber tire + style-specific JDM/classic rim.
    diameter: 7 (micro 3-wheeler front), 8 (kei/classic), or 9 (JDM sport coupe).
    rim_style: 'watanabe_dark', 'bronze_te37', 'silver_5spoke', 'retro_chrome',
               'whitewall_hub', 'tuner_dark', 'kei_white'
    """
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    yellow = P["yellow"]
    white = P["white"]
    red = P["red"]
    arch = arch_col if arch_col is not None else kuro[0]

    if diameter == 7:
        # 7x7 micro-truck wheel (cx-3..cx+3, cy-3..cy+3)
        c.hline(cx - 2, cx + 2, cy - 4, arch)
        c.vline(cx - 4, cy - 2, cy + 1, arch)
        c.vline(cx + 4, cy - 2, cy + 1, arch)
        for dy in range(-3, 4):
            sp = 2 if abs(dy) == 3 else 3
            for dx in range(-sp, sp + 1):
                shade = kuro[2] if (dx + dy <= -2) else (kuro[0] if (dx >= 2 or dy >= 2) else kuro[1])
                c.px(cx + dx, cy + dy, shade)
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, steel[4])
        c.px(cx - 1, cy - 1, white[6])
        c.px(cx, cy, steel[2])
        return

    if diameter == 8:
        # 8x8 wheel (x0..x0+7, y0..y0+7)
        x0, y0 = cx - 4, cy - 4
        c.hline(x0 + 1, x0 + 6, y0 - 1, arch)
        c.vline(x0 - 1, y0 + 1, y0 + 5, arch)
        c.vline(x0 + 8, y0 + 1, y0 + 5, arch)
        for ry in range(8):
            trim = 2 if ry in (0, 7) else (1 if ry in (1, 6) else 0)
            for rx in range(trim, 8 - trim):
                shade = kuro[2] if (rx + ry <= 4) else (kuro[0] if (rx >= 6 or ry >= 6) else kuro[1])
                c.px(x0 + rx, y0 + ry, shade)
        if rim_style == "kei_white":
            c.rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, white[4])
            c.rect(x0 + 2, y0 + 2, x0 + 4, y0 + 4, white[6])
            c.px(x0 + 3, y0 + 3, steel[4])
            c.px(x0 + 4, y0 + 4, steel[3])
        elif rim_style == "whitewall_hub":
            c.rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, white[5])
            c.rect(x0 + 3, y0 + 3, x0 + 4, y0 + 4, steel[5])
            c.px(x0 + 3, y0 + 3, white[6])
        else:
            c.rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, steel[3])
            c.rect(x0 + 2, y0 + 2, x0 + 4, y0 + 4, steel[5])
            c.px(x0 + 2, y0 + 2, white[6])
            c.px(x0 + 3, y0 + 3, kuro[1])
        return

    # 9x9 JDM sports wheel (cx-4..cx+4, cy-4..cy+4)
    c.hline(cx - 3, cx + 3, cy - 5, arch)
    c.px(cx - 4, cy - 4, arch)
    c.px(cx + 4, cy - 4, arch)
    c.vline(cx - 5, cy - 3, cy + 1, arch)
    c.vline(cx + 5, cy - 3, cy + 1, arch)

    for dy in range(-4, 5):
        sp = 2 if abs(dy) == 4 else (3 if abs(dy) == 3 else 4)
        for dx in range(-sp, sp + 1):
            shade = kuro[2] if (dx + dy <= -3) else (kuro[0] if (dx >= 3 or dy >= 3) else kuro[1])
            c.px(cx + dx, cy + dy, shade)

    if rim_style == "watanabe_dark":
        # Dark gunmetal 8-spoke Watanabe center + polished silver outer barrel lip
        for dy in range(-2, 3):
            sp = 1 if abs(dy) == 2 else 2
            for dx in range(-sp, sp + 1):
                is_lip = abs(dx) == 2 or abs(dy) == 2
                c.px(cx + dx, cy + dy, steel[5] if is_lip else kuro[3])
        c.px(cx - 1, cy - 1, kuro[4])
        c.px(cx, cy - 2, steel[6])
        c.px(cx - 2, cy, steel[6])
        c.px(cx, cy, kuro[1])
    elif rim_style == "bronze_te37":
        # Forged bronze 6-spoke TE37 rim
        for dy in range(-2, 3):
            sp = 1 if abs(dy) == 2 else 2
            for dx in range(-sp, sp + 1):
                col = cha[4] if (dx + dy > 0) else cha[5]
                c.px(cx + dx, cy + dy, col)
        c.px(cx - 1, cy - 1, yellow[4])
        c.px(cx, cy - 2, cha[6])
        c.px(cx - 2, cy, cha[6])
        c.px(cx, cy, kuro[1])
    elif rim_style == "tuner_dark":
        # Dark multi-spoke street tuner alloy with crimson center cap
        for dy in range(-2, 3):
            sp = 1 if abs(dy) == 2 else 2
            for dx in range(-sp, sp + 1):
                c.px(cx + dx, cy + dy, kuro[2] if (dx + dy > 0) else kuro[4])
        c.px(cx - 1, cy - 1, steel[4])
        c.px(cx, cy - 2, kuro[5])
        c.px(cx - 2, cy, kuro[5])
        c.px(cx, cy, red[4])
    elif rim_style == "retro_chrome":
        # Classic 1970s deep-dish chrome lip + charcoal star spoke
        for dy in range(-2, 3):
            sp = 1 if abs(dy) == 2 else 2
            for dx in range(-sp, sp + 1):
                is_lip = abs(dx) == 2 or abs(dy) == 2
                c.px(cx + dx, cy + dy, steel[6] if is_lip else steel[3])
        c.px(cx - 1, cy - 1, white[6])
        c.px(cx, cy, kuro[1])
    else:
        # Crisp 5-spoke silver alloy rim (RX-7 / NSX)
        for dy in range(-2, 3):
            sp = 1 if abs(dy) == 2 else 2
            for dx in range(-sp, sp + 1):
                c.px(cx + dx, cy + dy, steel[3] if (dx + dy > 1) else steel[5])
        c.px(cx - 1, cy - 1, white[6])
        c.px(cx, cy - 2, steel[6])
        c.px(cx - 2, cy, steel[6])
        c.px(cx, cy, kuro[1])


# ---------------------------------------------------------------------------
# 1. jp-j16-jdm-ae86-panda (4x2 = 64x32, Class B, car-side)
# Iconic 1980s white-over-black two-tone Japanese mountain-pass hatchback coupe
# with pop-up headlight lines and dark alloy wheels. NO people.
# ---------------------------------------------------------------------------
def gen_jdm_ae86_panda() -> None:
    c = PixelCanvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    pave = P["pavement"]

    # Contact shadow & dark chassis underbody + far-side tire peeks
    c.rect(5, 28, 60, 30, pave[0])
    c.hline(7, 58, 30, pave[1])
    c.rect(7, 25, 56, 27, kuro[0])
    c.rect(10, 27, 14, 28, kuro[1])
    c.rect(44, 27, 48, 28, kuro[1])

    # 1) 3/4 White Cabin Roof Top Plane (x=21..41, y=7..12, 6px deep!)
    c.hline(22, 40, 7, cw[1])
    c.rect(21, 8, 41, 11, white[5])
    c.rect(22, 8, 35, 9, white[6])          # warm top-left roof highlight
    c.rect(25, 9, 32, 10, kuro[2])          # tilted dark factory sunroof panel on roof top
    c.hline(25, 32, 9, glass[4])
    c.hline(21, 41, 12, white[6])           # crisp 1px front roof-rail edge

    # 2) Raked 3/4 Front Windshield (x=15..20, y=8..16) & Fastback Liftback Hatch Glass (x=42..55, y=8..16)
    for i, wx in enumerate(range(15, 21)):
        ty = 13 - i
        c.vline(wx, ty, 16, glass[2] if i % 2 == 0 else glass[4])
        c.px(wx, ty, cw[1])
        if i in (2, 3):
            c.vline(wx, ty + 1, 15, glass[6])

    # Long sloped 1980s AE86 liftback rear hatch glass plane (3/4 top-rear visible!)
    for i, rx in enumerate(range(42, 56)):
        ty = 8 + (i // 2)
        c.vline(rx, ty, 15, glass[1] if i > 6 else glass[2])
        c.px(rx, ty, kuro[1])               # black liftback glass molding
        if i in (2, 3, 4):
            c.px(rx, ty + 1, glass[5])      # sky glint across hatch glass
        if i in (6, 9, 12):
            c.px(rx, ty + 2, orange[3])     # subtle amber rear defroster lines

    # Black TRD-style ducktail rear hatch lip spoiler (x=55..59, y=13..15)
    c.rect(55, 13, 59, 15, kuro[1])
    c.hline(55, 58, 13, kuro[3])
    c.px(59, 14, kuro[0])

    # 2-Door Hatchback Coupe Side Windows (x=21..44, y=13..16) - unmanned cockpit
    c.box(20, 13, 45, 16, kuro[1])
    c.rect(21, 13, 33, 16, glass[1])        # front coupe door glass
    c.rect(36, 13, 44, 16, glass[0])        # triangular rear quarter glass
    c.rect(34, 13, 35, 16, kuro[1])         # black B-pillar
    # White diagonal B/C pillar sail panel separating side window from rear hatch
    c.vline(45, 12, 16, white[5])
    c.vline(46, 13, 16, cw[4])
    # Unmanned interior dash & bucket seat back (ZERO people)
    c.hline(21, 24, 15, kuro[2])
    c.rect(31, 14, 32, 16, kuro[2])
    for d in range(3):
        c.px(24 + d, 15 - d, glass[5])
        c.px(25 + d, 15 - d, glass[6])
        c.px(38 + d, 15 - d, glass[4])
    # Black folding 80s aero door mirror
    c.rect(19, 15, 21, 17, kuro[1])
    c.px(19, 15, kuro[4])

    # 3) Low Wedge 3/4 White Hood Top Plane + Retractable Pop-Up Headlight Seams (x=4..16, y=13..17, 5px deep!)
    c.hline(7, 15, 13, cw[1])
    c.rect(5, 14, 16, 17, white[5])
    c.rect(6, 14, 15, 15, white[6])         # sunlit hood top plane
    c.hline(10, 15, 16, cw[4])              # sculpted Trueno hood crease
    # Iconic closed pop-up headlight lid rectangles on left nose top (x=5..8, y=14..16)
    c.box(5, 14, 8, 16, cw[2])
    c.rect(6, 15, 7, 15, white[6])
    c.hline(4, 16, 17, white[6])            # crisp front/near hood fender edge

    # 4) Iconic High-Tech Panda Two-Tone Body: White Upper Shoulder + Black Belt & Lower Skirts
    # Upper crisp white fender & door shoulder panel (x=4..58, y=17..19)
    c.rect(4, 17, 58, 19, white[5])
    c.hline(5, 48, 17, white[6])
    c.rect(49, 17, 58, 19, cw[4])
    # Flush black door handle & subtle dark JDM touge shop pixel stripe on white door
    c.hline(31, 32, 18, kuro[1])
    for tx in (23, 25, 26, 28, 30):
        c.px(tx, 19, kuro[2])

    # Signature Panda Black Rub-Strip Molding (y=20) & Glossy Black Lower Bumpers/Skirts (y=20..25)
    c.hline(3, 59, 20, kuro[3])             # upper black belt highlight
    c.rect(3, 21, 59, 25, kuro[1])
    c.hline(4, 58, 25, kuro[0])
    c.vline(3, 18, 24, kuro[0])
    c.vline(59, 16, 24, kuro[0])
    # Door vertical seam
    c.vline(34, 17, 24, kuro[0])
    c.vline(20, 17, 24, kuro[0])

    # Front Trueno Bumper Details (x=3..7): Amber Corner Lamp + Yellow Touge Fog Light + Chin Lip
    c.rect(3, 19, 5, 20, orange[4])         # wrap-around amber turn indicator
    c.px(4, 19, orange[5])
    c.rect(4, 22, 5, 23, yellow[4])         # recessed yellow mountain-pass fog lamp
    c.px(4, 22, yellow[5])
    c.hline(3, 7, 24, kuro[2])              # protruding front JDM chin splitter

    # Rear Redline Tail Light & Single Stainless Exhaust Tip (x=57..60)
    c.rect(57, 17, 59, 19, red[4])
    c.px(58, 17, red[5])
    c.px(57, 19, orange[4])
    c.rect(58, 25, 60, 26, steel[5])        # JDM under-axle stainless exhaust pipe

    # 5) Dark Gunmetal 8-Spoke Watanabe Alloy Wheels (9x9)
    draw_jdm_wheel(c, 14, 24, 9, rim_style="watanabe_dark")
    draw_jdm_wheel(c, 47, 24, 9, rim_style="watanabe_dark")

    c.save("jp-j16-jdm-ae86-panda")


# ---------------------------------------------------------------------------
# 2. jp-j16-jdm-gtr-sky-bl (4x2 = 64x32, Class B, car-side)
# Legendary deep bayside-blue Japanese twin-turbo JDM sports coupe with
# rear GT wing, aggressive grille and bronze wheels. NO people.
# ---------------------------------------------------------------------------
def gen_jdm_gtr_sky_bl() -> None:
    c = PixelCanvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    blue = P["blue"]
    navy = P["navy"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow & dark underbody diffuser
    c.rect(5, 28, 61, 30, pave[0])
    c.hline(7, 59, 30, pave[1])
    c.rect(7, 25, 57, 27, kuro[0])
    c.rect(10, 27, 14, 28, kuro[1])
    c.rect(45, 27, 49, 28, kuro[1])

    # 1) 3/4 Bayside-Blue Coupe Roof Top Plane (x=21..40, y=7..12, 6px deep!)
    c.hline(22, 39, 7, navy[0])
    c.rect(21, 8, 40, 11, blue[3])
    c.rect(22, 8, 34, 9, blue[4])           # vibrant sunlit Bayside Blue crown
    c.hline(23, 31, 8, blue[5])
    c.hline(22, 39, 10, blue[2])            # subtle roof contour
    c.hline(21, 40, 12, blue[5])            # crisp 1px front roof rail

    # 2) Raked 3/4 Windshield (x=15..20, y=8..16) & Coupe Rear Backlight (x=41..48, y=8..15)
    for i, wx in enumerate(range(15, 21)):
        ty = 13 - i
        c.vline(wx, ty, 16, glass[2] if i % 2 == 0 else glass[4])
        c.px(wx, ty, navy[0])
        if i in (2, 3):
            c.vline(wx, ty + 1, 15, glass[6])

    for i, rx in enumerate(range(41, 49)):
        ty = 8 + i
        if ty <= 15:
            c.vline(rx, ty, 15, glass[1] if i > 3 else glass[3])
            c.px(rx, ty, navy[0])
            if i in (1, 2):
                c.vline(rx, ty + 1, 14, glass[5])

    # GT-R 2-Door Coupe Side Greenhouse with Iconic Kinked Rear Quarter Window (x=21..42, y=13..16)
    c.box(20, 13, 42, 16, kuro[0])
    c.rect(21, 13, 33, 16, glass[1])        # frameless front coupe window
    c.rect(36, 13, 41, 16, glass[0])        # tinted rear quarter glass
    c.rect(34, 13, 35, 16, kuro[1])         # black B-pillar
    # Thick muscular Bayside-Blue C-pillar (x=42..45, y=11..16)
    c.rect(42, 12, 44, 16, blue[3])
    c.vline(42, 12, 15, blue[4])
    # Unmanned dark sport cabin & dashboard boost-gauge pod hint (ZERO people!)
    c.hline(21, 25, 15, kuro[2])
    c.px(23, 14, steel[4])
    c.rect(31, 14, 32, 16, kuro[2])
    for d in range(3):
        c.px(25 + d, 15 - d, glass[5])
        c.px(26 + d, 15 - d, glass[6])
        c.px(37 + d, 15 - d, glass[4])
    # Bayside-Blue aero door mirror
    c.rect(19, 15, 21, 17, blue[2])
    c.px(19, 15, blue[5])

    # 3) Long Twin-Turbo 3/4 Front Hood Top Plane (x=4..16, y=13..17, 5px deep!)
    c.hline(6, 15, 13, navy[0])
    c.rect(4, 14, 16, 17, blue[3])
    c.rect(5, 14, 15, 15, blue[4])          # bright sunlit metallic blue hood
    c.hline(7, 13, 14, blue[5])
    c.hline(9, 11, 15, navy[1])             # NACA carbon hood intake duct!
    c.hline(4, 16, 17, blue[5])             # sharp front fender crease

    # 3/4 Rear Trunk Deck (x=47..58, y=13..16) + High-Mount Twin-Blade Rear GT Wing (x=53..60, y=9..15)
    c.hline(48, 57, 13, navy[0])
    c.rect(47, 14, 58, 16, blue[3])
    c.hline(48, 55, 14, blue[4])
    # Pedestal struts with open air gap underneath at x=54 & x=57
    c.vline(55, 11, 14, kuro[1])
    c.vline(58, 11, 14, kuro[0])
    # 3/4 GT Wing top blade (x=53..60, y=9..11) + black carbon endplate
    c.hline(53, 59, 9, navy[0])
    c.rect(53, 10, 59, 11, blue[4])
    c.hline(54, 58, 10, blue[5])
    c.rect(57, 10, 59, 12, navy[1])         # sculpted wing endplate

    # 4) Widebody Bayside-Blue Box Fenders, Side Skirts & Aggressive Intercooler Nose (y=17..25)
    c.rect(3, 18, 59, 24, blue[2])
    c.hline(5, 57, 18, blue[4])             # upper muscular beltline highlight
    # Flared widebody front & rear box-fender arches
    c.rect(8, 17, 19, 19, blue[4])
    c.rect(42, 17, 53, 19, blue[3])
    c.hline(43, 51, 17, blue[4])
    # Deep sculpted side air vent behind front wheel + aero side skirt
    c.vline(20, 19, 23, navy[0])
    c.vline(35, 17, 23, navy[1])            # coupe door seam
    c.hline(32, 33, 19, blue[5])            # flush door handle
    c.hline(19, 42, 24, blue[1])
    c.hline(19, 42, 25, navy[0])            # low carbon side-skirt sill

    # Aggressive Front Nose: Sharp Xenon Headlight, Dark Mesh Grille & Silver FMIC Intercooler (x=3..7)
    c.vline(3, 16, 24, navy[0])
    c.rect(4, 16, 7, 18, white[6])          # angry xenon projector headlight
    c.px(6, 16, glass[5])
    c.px(7, 17, orange[4])                  # amber corner blink
    c.rect(3, 19, 5, 20, kuro[0])           # open dark GT-R nose grille intake
    c.px(4, 19, red[4])                     # tiny red 'GT-R' grille badge dot!
    # Silver front-mount twin-turbo intercooler gleaming inside lower air dam!
    c.rect(3, 22, 6, 24, steel[5])
    c.hline(4, 5, 22, steel[6])
    c.hline(2, 7, 25, kuro[1])              # aggressive black front splitter lip!

    # Rear Skyline Dual Round Tail Lights & Large Titanium Exhaust Cannon (x=57..60)
    c.vline(59, 15, 24, navy[0])
    c.rect(58, 16, 59, 17, red[4])          # outer signature round tail lamp
    c.px(58, 16, red[5])
    c.px(57, 17, red[3])                    # inner twin round lamp peek
    c.rect(57, 24, 60, 26, kuro[1])         # rear carbon diffuser
    c.rect(58, 25, 60, 26, steel[6])        # fat Nismo titanium exhaust tip

    # 5) Forged Bronze 6-Spoke TE37 Wheels (9x9)
    draw_jdm_wheel(c, 14, 24, 9, rim_style="bronze_te37", arch_col=navy[0])
    draw_jdm_wheel(c, 47, 24, 9, rim_style="bronze_te37", arch_col=navy[0])

    c.save("jp-j16-jdm-gtr-sky-bl")


# ---------------------------------------------------------------------------
# 3. jp-j16-jdm-rx7-yellow (4x2 = 64x32, Class B, car-side)
# Sleek vibrant yellow 1990s Japanese rotary sports coupe with curved
# roofline, rear spoiler and low aerodynamic stance. NO people.
# ---------------------------------------------------------------------------
def gen_jdm_rx7_yellow() -> None:
    c = PixelCanvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    yellow = P["yellow"]
    orange = P["orange"]
    glass = P["glass"]
    red = P["red"]
    pave = P["pavement"]

    # Ground contact shadow & low rotary chassis underbody
    c.rect(5, 28, 60, 30, pave[0])
    c.hline(7, 58, 30, pave[1])
    c.rect(8, 25, 55, 27, kuro[0])
    c.rect(11, 27, 14, 28, kuro[1])
    c.rect(44, 27, 47, 28, kuro[1])

    # 1) Curved Double-Bubble 3/4 Sunburst-Yellow Roof Top Plane (x=22..39, y=8..13, 6px deep!)
    c.hline(24, 38, 8, yellow[1])
    c.rect(22, 9, 39, 12, yellow[4])
    c.hline(23, 36, 9, yellow[5])           # sunlit near/top bubble highlight
    c.hline(23, 38, 10, yellow[3])          # iconic FD3S central double-bubble valley
    c.hline(22, 38, 11, yellow[5])          # second near-side bubble highlight
    c.hline(22, 39, 13, yellow[5])          # crisp 1px front roof rail

    # 2) Flowing Wrap-Around 3/4 Windshield (x=16..21) & Curved Smoked Glass Hatch (x=40..52)
    for i, wx in enumerate(range(16, 22)):
        ty = 14 - i
        c.vline(wx, ty, 16, glass[2] if i % 2 == 0 else glass[4])
        c.px(wx, ty, kuro[1])
        if i in (2, 3):
            c.vline(wx, ty + 1, 15, glass[6])

    # Curved 3/4 compound-glass rear hatch dome
    for i, rx in enumerate(range(40, 53)):
        ty = 9 + (i // 2)
        c.vline(rx, ty, 15, glass[1] if i > 5 else glass[2])
        c.px(rx, ty, kuro[0])
        if i in (2, 3, 4):
            c.px(rx, ty + 1, glass[5])

    # Teardrop Black-Surround Coupe Side Glass (x=22..41, y=14..17) - unmanned
    c.box(21, 14, 41, 17, kuro[0])
    c.rect(22, 14, 34, 16, glass[1])
    c.rect(36, 14, 40, 16, glass[0])
    c.vline(35, 14, 17, kuro[1])            # hidden B-pillar + flush door handle zone
    c.px(35, 16, kuro[3])                   # iconic FD RX-7 black C-pillar hidden door handle!
    # Unmanned dark rotary cockpit (ZERO people)
    c.hline(22, 25, 16, kuro[2])
    c.px(32, 15, kuro[2])
    for d in range(3):
        c.px(25 + d, 16 - d, glass[5])
        c.px(26 + d, 16 - d, glass[6])
    # Sculpted yellow aero mirror
    c.rect(20, 16, 22, 17, yellow[3])
    c.px(20, 16, yellow[5])

    # 3) Long Flowing 3/4 Yellow Rotary Hood Top Plane (x=4..17, y=14..18, 5px deep!)
    c.hline(7, 16, 14, yellow[1])
    c.rect(5, 15, 17, 18, yellow[4])
    c.rect(6, 15, 15, 16, yellow[5])        # gleaming curved yellow hood crown
    # Retractable pop-up headlight lid seams on nose top
    c.box(5, 15, 8, 17, yellow[2])
    c.px(6, 16, yellow[5])
    c.hline(5, 17, 18, yellow[5])           # front fender arch crest

    # 3/4 Rear Deck & High-Arching Yellow Rear Spoiler Hoop (x=52..59, y=10..17)
    c.rect(52, 14, 58, 17, yellow[4])
    c.hline(52, 57, 14, yellow[5])
    # Hoop spoiler uprights with pass-through air gap at x=55..56, y=13
    c.vline(54, 11, 14, yellow[2])
    c.vline(58, 11, 14, yellow[1])
    c.hline(53, 59, 10, yellow[1])
    c.rect(53, 11, 59, 12, yellow[5])       # 3/4 yellow spoiler top blade
    c.hline(54, 58, 12, yellow[4])

    # 4) Sensuous Curved Yellow Body Sides, Brake Ducts & Smoked Tail-Light Visor (y=18..25)
    c.rect(4, 18, 59, 24, yellow[4])
    c.hline(10, 18, 17, yellow[5])          # curvy front fender swell!
    c.hline(42, 52, 17, yellow[5])          # curvy rear haunch swell!
    c.rect(5, 22, 58, 24, yellow[3])        # warm lower body tumblehome shade
    c.hline(19, 42, 24, orange[3])          # rich golden-amber belly curve
    c.hline(6, 56, 25, yellow[0])           # non-black warm dark outline!
    c.vline(3, 18, 23, yellow[0])
    c.vline(59, 16, 23, yellow[0])

    # Side fender heat-extractor vent behind front wheel & door cut
    c.rect(20, 20, 21, 22, kuro[0])
    c.vline(35, 18, 23, yellow[2])

    # Low Aero Front Nose: Smoked Turn Lens, Rotary Oil-Cooler Ducts & Black Chin Splitter (x=3..7)
    c.rect(3, 19, 6, 20, kuro[1])
    c.px(4, 19, orange[4])                  # sleek recessed amber driving/turn lamp
    c.px(5, 19, white[6])
    c.rect(3, 22, 6, 23, kuro[0])           # wide front rotary radiator/oil-cooler mouth
    c.hline(2, 8, 24, kuro[1])              # low black aero front lip spoiler

    # Iconic FD3S Full-Width Smoked Black Tail-Light Band at Rear (x=56..59, y=17..19)
    c.rect(56, 17, 59, 19, kuro[0])
    c.px(58, 18, red[4])
    c.px(59, 18, red[5])
    c.px(57, 18, orange[4])
    c.rect(58, 24, 60, 25, steel[5])        # single oval racing muffler tip

    # 5) Sleek 5-Spoke Silver Alloy Sports Wheels (9x9)
    draw_jdm_wheel(c, 14, 24, 9, rim_style="silver_5spoke", arch_col=yellow[0])
    draw_jdm_wheel(c, 47, 24, 9, rim_style="silver_5spoke", arch_col=yellow[0])

    c.save("jp-j16-jdm-rx7-yellow")


# ---------------------------------------------------------------------------
# 4. jp-j16-jdm-nsx-red-sd (4x2 = 64x32, Class B, car-side)
# Iconic crimson-and-black-roof 1990s Japanese mid-engine supercar coupe
# with low wedge nose and integrated rear wing. NO people.
# ---------------------------------------------------------------------------
def gen_jdm_nsx_red_sd() -> None:
    c = PixelCanvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    red = P["red"]
    maple = P["maple"]
    orange = P["orange"]
    glass = P["glass"]
    pave = P["pavement"]

    # Ground contact shadow & low exotic mid-engine flat undertray
    c.rect(4, 28, 61, 30, pave[0])
    c.hline(6, 59, 30, pave[1])
    c.rect(7, 25, 57, 27, kuro[0])
    c.rect(11, 27, 14, 28, kuro[1])
    c.rect(46, 27, 49, 28, kuro[1])

    # 1) Jet-Fighter Black Contrast Canopy 3/4 Roof Top Plane (x=20..37, y=8..13, 6px deep!)
    c.hline(21, 36, 8, kuro[0])
    c.rect(20, 9, 37, 12, kuro[2])
    c.rect(21, 9, 32, 10, kuro[3])          # glossy black roof top highlight
    c.hline(22, 29, 9, kuro[4])             # specular black canopy sheen
    c.hline(20, 37, 13, kuro[4])            # crisp 1px front black roof rail

    # 2) Sweeping Fighter-Canopy 3/4 Windshield (x=14..19) & Mid-Engine Fastback Glass (x=38..47)
    for i, wx in enumerate(range(14, 20)):
        ty = 14 - i
        c.vline(wx, ty, 16, glass[2] if i % 2 == 0 else glass[4])
        c.px(wx, ty, kuro[0])               # black A-pillar frame!
        if i in (2, 3):
            c.vline(wx, ty + 1, 15, glass[6])

    for i, rx in enumerate(range(38, 48)):
        ty = 9 + (i // 2)
        c.vline(rx, ty, 15, glass[1] if i > 4 else glass[2])
        c.px(rx, ty, kuro[0])               # black floating canopy B/C pillar!
        if i in (1, 2):
            c.px(rx, ty + 1, glass[5])

    # Seamless Black-Pillar Supercar Side Windows (x=20..40, y=14..17) - unmanned
    c.box(19, 14, 41, 17, kuro[0])
    c.rect(20, 14, 33, 16, glass[1])
    c.rect(36, 14, 40, 16, glass[0])
    c.rect(34, 14, 35, 17, kuro[1])         # black B-pillar blending into jet canopy
    # Unmanned mid-engine cockpit dash & dark seat headrest (ZERO people)
    c.hline(20, 23, 16, kuro[2])
    c.px(31, 15, kuro[2])
    for d in range(3):
        c.px(23 + d, 16 - d, glass[5])
        c.px(24 + d, 16 - d, glass[6])
    # Formula-Red aero mirror
    c.rect(18, 16, 20, 17, red[3])
    c.px(18, 16, red[4])

    # 3) Ultra-Low Exotic Wedge 3/4 Crimson Front Hood Top Plane (x=3..15, y=15..18, 4px deep!)
    c.hline(6, 14, 15, maple[1])
    c.rect(4, 16, 15, 18, red[3])
    c.hline(5, 14, 16, red[4])              # sunlit Formula-Red wedge nose top
    c.hline(9, 12, 16, kuro[1])             # NSX-R front hood radiator duct!
    # Closed pop-up supercar headlight lid seams (x=4..7, y=16..17)
    c.box(4, 16, 7, 17, maple[2])
    c.px(5, 16, red[5])
    c.hline(3, 15, 18, red[4])

    # Long Mid-Engine 3/4 Rear Engine Deck & Integrated Flush Rear Wing (x=45..60, y=12..17)
    # Dark slatted mid-engine bay cover (x=45..51, y=14..16)
    c.rect(45, 14, 51, 16, kuro[1])
    for lx in (46, 48, 50):
        c.vline(lx, 14, 16, kuro[3])
    # Long crimson rear quarter deck & integrated hoop wing (x=52..60, y=12..17)
    c.rect(52, 14, 59, 17, red[3])
    c.hline(52, 57, 14, red[4])
    # Integrated flush NSX wing top plane at y=12..13 with 1px daylight/shadow slot at x=55..56, y=14
    c.hline(54, 59, 12, maple[1])
    c.rect(54, 13, 60, 14, red[4])
    c.hline(55, 59, 13, red[5])
    c.hline(55, 57, 15, kuro[0])            # open integrated wing pass-through slot!

    # 4) Formula-Red Mid-Engine Wedge Body, Side Intake Scoop & Full-Width Tail Lamp (y=18..25)
    c.rect(3, 18, 60, 24, red[3])
    c.hline(4, 58, 18, red[4])              # crisp razor-sharp supercar shoulder crease
    c.hline(9, 17, 17, red[4])              # low front wheel arch crest
    c.hline(43, 53, 17, red[4])             # muscular rear mid-engine haunch
    c.rect(4, 23, 59, 24, red[2])
    c.hline(5, 58, 25, red[0])              # deep crimson-plum outline (zero pure black)
    c.vline(2, 19, 23, red[0])
    c.vline(60, 15, 24, red[0])

    # Signature Black Mid-Engine Side Air Intake Scoop behind door (x=39..42, y=19..23)!
    c.vline(35, 18, 24, maple[1])           # door cut
    c.rect(39, 19, 42, 22, kuro[0])
    c.vline(39, 19, 22, red[4])             # leading intake edge highlight
    c.px(41, 20, kuro[2])

    # Wedge Nose Front Air Dam, Slim Turn Signal & Chin Spoiler (x=2..7, y=19..24)
    c.rect(3, 19, 6, 20, orange[4])         # slim flush bumper turn/parking bar
    c.px(4, 19, white[6])
    c.rect(3, 21, 7, 23, kuro[0])           # wide low front radiator intake
    c.hline(2, 8, 24, kuro[1])              # black front chin spoiler

    # Full-Width Glowing NSX Tail-Light Bar & Twin Exhaust Tips (x=57..60)
    c.rect(57, 16, 60, 18, red[4])
    c.hline(58, 60, 17, red[5])
    c.px(59, 17, orange[5])
    c.rect(58, 24, 60, 25, steel[5])

    # 5) Forged Supercar 5-Spoke Alloy Wheels (9x9, slightly wider rear stance at x=48)
    draw_jdm_wheel(c, 14, 24, 9, rim_style="silver_5spoke", arch_col=red[0])
    draw_jdm_wheel(c, 48, 24, 9, rim_style="silver_5spoke", arch_col=red[0])

    c.save("jp-j16-jdm-nsx-red-sd")


# ---------------------------------------------------------------------------
# 5. jp-j16-retro-datsun-gn (4x2 = 64x32, Class B, car-side)
# Classic 1970s dark-green Japanese vintage fastback coupe with long sculpted
# hood, chrome bumpers and fender-mounted mirrors. NO people.
# ---------------------------------------------------------------------------
def gen_retro_datsun_gn() -> None:
    c = PixelCanvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    foliage = P["foliage"]
    green = P["green"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow & vintage coupe underbody
    c.rect(5, 28, 60, 30, pave[0])
    c.hline(7, 58, 30, pave[1])
    c.rect(8, 25, 56, 27, kuro[0])
    c.rect(11, 27, 14, 28, kuro[1])
    c.rect(45, 27, 48, 28, kuro[1])

    # 1) Compact Set-Back 3/4 British-Racing-Green Cabin Roof Top Plane (x=28..43, y=7..12, 6px deep!)
    c.hline(29, 42, 7, foliage[0])
    c.rect(28, 8, 43, 11, foliage[3])
    c.rect(29, 8, 39, 9, foliage[4])        # warm top-left sunlit vintage green roof
    c.hline(29, 42, 10, foliage[2])
    c.hline(28, 43, 12, foliage[4])         # crisp 1px front roof rail

    # 2) Raked 3/4 Windshield (x=23..28, y=8..16) & Classic Fastback Hatch Glass (x=44..56, y=8..16)
    for i, wx in enumerate(range(23, 29)):
        ty = 13 - i
        c.vline(wx, ty, 16, glass[2] if i % 2 == 0 else glass[4])
        c.px(wx, ty, steel[5])              # vintage chrome windshield trim!
        if i in (2, 3):
            c.vline(wx, ty + 1, 15, glass[6])

    for i, rx in enumerate(range(44, 57)):
        ty = 8 + (i // 2)
        c.vline(rx, ty, 15, glass[1] if i > 5 else glass[2])
        c.px(rx, ty, steel[4])              # chrome fastback hatch trim
        if i in (2, 3):
            c.px(rx, ty + 1, glass[5])

    # Classic Chrome-Trimmed S30Z Side Windows + C-Pillar 'Z' Badge (x=28..47, y=13..16)
    c.box(27, 13, 47, 16, steel[5])         # gleaming 1970s chrome window frame!
    c.rect(28, 14, 39, 15, glass[1])        # front door glass
    c.rect(41, 14, 46, 15, glass[0])        # pointed 240Z rear quarter window
    c.vline(40, 13, 16, steel[4])
    # Unmanned vintage cockpit (wooden steering wheel rim glint & dark bucket seat, ZERO people!)
    c.px(29, 15, P["cedar"][4])
    c.px(37, 15, kuro[2])
    c.px(32, 15, glass[5])
    c.px(33, 14, glass[6])
    # Green C-pillar sail panel with iconic round silver 'Z' vent emblem (x=48, y=14)
    c.rect(48, 12, 50, 16, foliage[3])
    c.px(49, 14, white[6])

    # 3) Extra-Long Sculpted 3/4 Vintage Hood Top Plane + Fender-Mounted Bullet Mirrors! (x=5..23, y=13..17)
    c.hline(7, 22, 13, foliage[0])
    c.rect(5, 14, 23, 17, foliage[3])
    c.hline(7, 21, 14, foliage[4])          # long sculpted S30Z power-bulge ridge!
    c.hline(8, 21, 15, green[3])
    c.hline(6, 22, 17, foliage[4])          # crisp near-side fender crest
    # Sugar-scoop recessed round headlight cove on front nose (x=5..8, y=15..18)
    c.rect(5, 15, 7, 18, foliage[1])
    c.rect(5, 16, 6, 17, white[6])          # round glass headlamp deep in sugar-scoop!
    c.px(6, 15, steel[5])

    # ICONIC 1970s Japanese Fender-Mounted Bullet Mirrors (フェンダーミラー) forward on hood fenders!
    # Far-side fender mirror peeking above back of hood (x=13..14, y=10..12)
    c.vline(13, 11, 12, steel[4])
    c.rect(13, 10, 14, 11, kuro[2])
    c.px(13, 10, steel[6])
    # Near-side fender mirror mounted on front fender crest (x=11..12, y=13..16)
    c.vline(12, 15, 16, steel[4])
    c.rect(11, 13, 12, 14, kuro[2])
    c.px(11, 13, white[6])                  # chrome bullet cap glint

    # 4) Deep Dark-Green Fastback Body, ZG Fender Flares & Gleaming Chrome Bumpers (y=18..25)
    c.rect(5, 18, 58, 24, foliage[2])
    c.hline(6, 57, 18, foliage[3])          # classic Z side character crease
    c.rect(6, 22, 57, 24, foliage[1])
    c.hline(7, 56, 25, foliage[0])
    c.vline(4, 17, 23, foliage[0])
    c.vline(58, 15, 23, foliage[0])

    # Door seam & chrome push-button handle
    c.vline(27, 17, 24, foliage[0])
    c.vline(40, 17, 24, foliage[0])
    c.hline(37, 38, 19, steel[6])
    # Subtle silver rocker trim strip
    c.hline(20, 42, 24, steel[4])

    # Dark charcoal bolt-on ZG wheel-arch fender flares around both 9x9 wheels
    c.hline(11, 17, 18, kuro[2])
    c.hline(45, 51, 18, kuro[2])

    # Gleaming 1970s Front Chrome Bumper + Recessed Dark Grille (x=3..7, y=19..22)
    c.rect(4, 18, 5, 20, kuro[0])           # deep recessed Z grille cavity
    c.rect(3, 20, 7, 22, steel[5])          # protruding chrome front bumper blade!
    c.hline(3, 6, 20, white[6])             # bright chrome top reflection
    c.px(5, 21, kuro[1])                    # rubber bumper overrider guard
    c.px(6, 23, orange[4])                  # lower valance amber turn lamp

    # Gleaming Rear Chrome Bumper, Vintage Tail Lamps & Vertical Twin Exhaust (x=56..60)
    c.rect(57, 16, 58, 18, red[4])
    c.px(58, 18, orange[4])
    c.rect(56, 20, 60, 22, steel[5])        # protruding chrome rear bumper!
    c.hline(57, 60, 20, white[6])
    c.px(58, 21, kuro[1])
    c.rect(58, 24, 59, 25, steel[5])

    # 5) Classic Deep-Dish Chrome-Lip Vintage Wheels (9x9)
    draw_jdm_wheel(c, 14, 24, 9, rim_style="retro_chrome", arch_col=kuro[1])
    draw_jdm_wheel(c, 48, 24, 9, rim_style="retro_chrome", arch_col=kuro[1])

    c.save("jp-j16-retro-datsun-gn")


# ---------------------------------------------------------------------------
# 6. jp-j16-showa-3wheel-tr (3x2 = 48x32, Class B, truck-side)
# Nostalgic 1960s Showa mint-blue Japanese three-wheeled micro-truck with
# round single headlight and canvas cargo top. NO people.
# ---------------------------------------------------------------------------
def gen_showa_3wheel_tr() -> None:
    c = PixelCanvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    teal = P["teal"]
    straw = P["straw"]
    cream = P["cream"]
    wood = P["wood"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow (narrower at single front wheel x=6..13, wider under rear bed x=14..45)
    c.rect(6, 28, 45, 30, pave[0])
    c.hline(14, 44, 30, pave[1])
    c.rect(14, 25, 41, 27, kuro[0])
    # Far-side rear tire peek ONLY at rear axle (3-wheeler has NO second front wheel!)
    c.rect(32, 27, 35, 28, kuro[1])

    # 1) Tall Nostalgic Canvas Cargo Hood Top (x=23..44, y=5..17) with 6px 3/4 Top Plane!
    c.hline(24, 43, 5, straw[0])
    c.rect(23, 6, 44, 10, cream[4])         # 5px deep 3/4 canvas roof top plane
    c.rect(24, 6, 39, 8, cream[5])          # warm sunlit canvas roof crown
    c.hline(23, 44, 10, cream[6])           # 1px canvas roof eave crease
    # Vertical canvas side curtain (y=11..17) with arched bow ribs & tie-down rope loops
    c.rect(23, 11, 44, 17, straw[4])
    c.hline(24, 43, 11, straw[3])           # eave shadow under canvas roof edge
    for bx in (28, 33, 38):
        c.vline(bx, 6, 10, cream[3])        # roof bow ribs across top plane!
        c.vline(bx, 11, 17, straw[2])       # vertical canvas frame ribs
        c.px(bx + 1, 12, cream[4])
    # Small clear vinyl peep window & rear canvas flap seam on right end
    c.rect(25, 13, 27, 15, glass[2])
    c.px(26, 13, glass[5])
    c.vline(44, 6, 17, straw[1])
    # Canvas tie-down cord hooks along bed rail (y=17)
    for hx in range(25, 44, 3):
        c.px(hx, 17, cream[6])

    # 2) Rounded 1960s Showa Mint-Blue Single-Seat Cab (x=11..22, y=6..24)
    # 3/4 curved mint cab roof top plane (x=13..22, y=7..11, 5px deep!)
    c.hline(14, 21, 7, teal[0])
    c.rect(13, 8, 22, 10, teal[4])
    c.rect(14, 8, 20, 9, teal[5])           # pastel Showa mint roof highlight
    c.hline(13, 22, 11, cream[6])           # cute cream roof drip-rail trim!

    # Upright split windshield (x=10..13, y=9..16)
    for i, wx in enumerate(range(10, 14)):
        ty = 13 - i
        c.vline(wx, ty, 16, glass[3] if i != 2 else glass[6])
        c.px(wx, ty, teal[1])

    # Cab side door opening / window (x=14..21, y=12..17) - unmanned brown vinyl bench seat
    c.box(13, 12, 22, 17, teal[1])
    c.rect(14, 12, 21, 16, glass[1])
    c.rect(19, 14, 21, 16, wood[4])         # unmanned vintage brown seat backrest (ZERO people!)
    c.px(15, 15, kuro[2])                   # handlebar steering post hint
    c.px(16, 14, glass[5])
    c.px(17, 13, glass[6])
    # Tiny round chrome mirror on A-pillar
    c.px(12, 14, white[6])
    c.px(12, 15, steel[4])

    # 3) Tapered Single-Wheel Snub Nose, Round Chrome Single Headlight & Front Fender (x=4..13)
    # 3/4 tapered mint nose cowl top plane (x=5..11, y=13..16, 4px deep!)
    c.hline(6, 10, 13, teal[0])
    c.rect(5, 14, 11, 16, teal[4])
    c.hline(6, 10, 14, teal[5])
    c.rect(5, 17, 13, 20, teal[3])
    # ICONIC Single Big Round Chrome-Bezel Headlight centered on front nose tip (x=3..6, y=15..18)!
    c.rect(3, 15, 6, 18, steel[5])          # chrome headlamp housing ring
    c.rect(4, 16, 5, 17, white[6])          # bright round glass bulb
    c.px(4, 15, white[6])
    c.px(7, 18, orange[4])                  # tiny round amber winker on nose cheek
    # Curved mint front motorcycle-style mudguard fender arching right over the single front wheel!
    c.hline(6, 12, 19, teal[5])
    c.hline(5, 12, 20, teal[3])
    c.px(5, 21, teal[2])
    # Single Front Fork Strut & 7x7 Front Wheel at cx=9, cy=24
    c.vline(10, 20, 23, steel[4])
    draw_jdm_wheel(c, 9, 24, 7, arch_col=teal[0])

    # 4) Mint-Blue Cab Door & Drop-Side Steel Cargo Bed (x=13..45, y=18..25)
    c.rect(13, 18, 44, 24, teal[3])
    c.hline(14, 22, 18, teal[4])
    c.hline(23, 44, 18, teal[5])            # crisp drop-side cargo bed top rail
    # Stamped horizontal ribs on Showa steel cargo bed (x=24..43, y=20..22)
    c.hline(24, 43, 20, teal[2])
    c.hline(24, 43, 21, teal[4])
    c.hline(24, 43, 23, teal[2])
    c.hline(14, 43, 24, teal[1])
    c.vline(22, 12, 24, teal[0])            # cab-to-bed separation gap
    c.vline(13, 17, 24, teal[0])
    c.vline(44, 18, 24, teal[0])
    c.px(19, 19, steel[6])                  # chrome cab door handle

    # Retro white Showa shop emblem circle on cab door & tiny round ruby tail lamp
    c.rect(16, 20, 17, 21, cream[6])
    c.px(44, 22, red[4])
    c.px(44, 23, orange[4])
    c.rect(43, 24, 45, 25, steel[4])        # rear bumperette

    # 5) Rear Axle 8x8 Micro-Truck Wheel
    draw_jdm_wheel(c, 36, 24, 8, rim_style="kei_white", arch_col=teal[0])

    c.save("jp-j16-showa-3wheel-tr")


# ---------------------------------------------------------------------------
# 7. jp-j16-keivan-camper-j (4x3 = 64x48, Class A, car-side)
# Charming beige-and-cream Japanese micro-camper kei-van with popped roof
# tent, side awning and folded camp table. NO people.
# ---------------------------------------------------------------------------
def gen_keivan_camper_j() -> None:
    c = PixelCanvas(64, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    cedar = P["cedar"]
    earth = P["earth"]
    wood = P["wood"]
    teal = P["teal"]
    foliage = P["foliage"]
    glass = P["glass"]
    navy = P["navy"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    pave = P["pavement"]

    # Ground contact shadow under camper van + awning table zone
    c.rect(7, 42, 60, 45, pave[0])
    c.hline(9, 58, 45, pave[1])
    c.rect(10, 39, 54, 41, kuro[0])
    c.rect(12, 41, 16, 42, kuro[1])
    c.rect(44, 41, 48, 42, kuro[1])

    # 1) Class A Popped Fiberglass Roof Tent Cap (3/4 Top Plane x=17..55, y=3..10, 8px deep!)
    c.hline(18, 54, 3, cream[1])
    c.rect(17, 4, 55, 9, cream[5])
    c.rect(18, 4, 43, 7, cream[6])          # bright sunlit cream pop-top roof shell
    c.hline(19, 53, 8, cream[4])            # molded fiberglass roof rib
    c.hline(17, 55, 10, cream[6])           # crisp 1px front pop-top shell rim
    c.vline(16, 5, 10, cream[2])
    c.vline(56, 5, 10, cream[2])
    # Slim rooftop solar panel mounted flat on 3/4 pop-top shell (x=37..49, y=5..8)
    c.box(37, 5, 49, 8, steel[4])
    c.rect(38, 6, 48, 7, navy[2])
    c.vline(41, 6, 7, navy[4])
    c.vline(45, 6, 7, navy[4])

    # Warm Tan/Terracotta Pop-Up Tent Canvas Walls & Zippered Mesh Windows (x=18..54, y=11..17)
    c.rect(18, 11, 54, 17, cedar[4])
    c.hline(18, 54, 11, cedar[2])           # eave shadow directly beneath pop-top cap!
    c.rect(18, 12, 30, 17, cedar[5])        # sunlit left/front canvas fold
    # Front-left angled 3/4 tent nose canvas panel (x=17..22) + two dark screened mesh windows
    c.vline(17, 11, 17, cedar[2])
    c.vline(55, 11, 17, cedar[1])
    for mx1, mx2 in ((22, 31), (36, 48)):
        c.box(mx1, 12, mx2, 16, orange[3])  # warm orange zipper trim!
        c.rect(mx1 + 1, 13, mx2 - 1, 15, kuro[1])
        for sx in range(mx1 + 2, mx2 - 1, 2):
            c.px(sx, 14, kuro[3])           # fine bug-mesh screen texture
    # Chrome scissor-lift struts at ends of pop-up tent
    c.vline(19, 12, 17, steel[5])
    c.vline(53, 12, 17, steel[4])

    # 2) Kei-Van Upper Cream Roof Gutter & 3/4 Striped Side Awning Canopy (x=23..55, y=17..23)
    # Base van roof shoulder & white aluminum awning cassette box (x=13..56, y=17..19)
    c.rect(13, 17, 56, 19, cream[5])
    c.hline(13, 22, 17, cream[6])
    c.box(23, 17, 55, 18, cream[2])
    c.hline(24, 54, 17, white[6])           # awning cassette housing

    # Projecting 3/4 Striped Camp Awning Top Plane (x=22..54, y=19..23, 5px deep!)
    # Alternating pastel-cream & forest-mint stripes angled slightly forward-left
    for ax in range(22, 55):
        for ay in range(19, 23):
            band = ((ax - 22) + (ay - 19)) // 3
            is_mint = (band % 2 == 1)
            col = (teal[3] if ay == 22 else teal[4]) if is_mint else (cream[5] if ay == 22 else cream[6])
            c.px(ax, ay, col)
    c.hline(22, 54, 18, cream[2])           # back hinge seam
    c.vline(21, 19, 23, teal[1])
    c.vline(55, 19, 23, teal[1])
    # Cute scalloped 1px awning front valance fringe at y=23..24 + shadow cast onto van glass at y=24!
    for ax in range(22, 55):
        val_c = teal[2] if (((ax - 22) + 3) // 3) % 2 == 1 else cream[3]
        c.px(ax, 23, val_c)
        if ax % 2 == 0:
            c.px(ax, 24, val_c)

    # 3) Boxy Two-Tone Kei-Van Body (x=5..58, y=19..39): Cream Upper + Sand-Beige Lower
    # Upright 3/4 kei-van front windshield (x=8..13, y=19..27)
    for i, wx in enumerate(range(8, 14)):
        ty = 23 - (i // 2)
        c.vline(wx, ty, 27, glass[2] if i % 2 == 0 else glass[5])
        c.px(wx, ty, cream[2])
    # Cream upper cabin wall & pillars (x=13..57, y=19..28)
    c.rect(13, 19, 57, 28, cream[5])
    # Front cab window (x=14..22, y=20..27) - unmanned dashboard
    c.box(13, 20, 23, 27, kuro[1])
    c.rect(14, 21, 22, 26, glass[1])
    c.hline(14, 17, 25, kuro[2])
    c.px(16, 23, glass[5])
    c.px(17, 22, glass[6])
    # Black folding kei van mirror
    c.rect(12, 24, 14, 27, kuro[1])
    c.px(12, 25, steel[5])

    # Camper Sliding-Door & Rear Windows under awning (x=25..53, y=24..27) with cozy gingham camp curtains!
    for wx1, wx2 in ((25, 37), (40, 53)):
        c.box(wx1, 24, wx2, 28, kuro[1])
        c.rect(wx1 + 1, 25, wx2 - 1, 27, glass[0])
        # Little tied-back warm cream/orange camper curtains at window sides (ZERO people!)
        c.rect(wx1 + 1, 25, wx1 + 2, 27, cream[4])
        c.rect(wx2 - 2, 25, wx2 - 1, 27, cream[4])
        c.px(wx1 + 5, 26, glass[4])

    # Snub-Nose 3/4 Kei Hood Ledge (x=5..10, y=26..28, 3px snub nose!)
    c.hline(6, 10, 26, cream[2])
    c.rect(5, 27, 12, 28, cream[6])

    # Warm Sand-Beige Lower Camper Body (x=5..57, y=29..38) + Crisp Cream Belt Stripe
    c.hline(5, 57, 29, cream[6])            # two-tone belt trim
    c.rect(5, 30, 57, 38, earth[4])
    c.hline(6, 56, 30, cedar[5])            # sunlit beige upper crease
    c.rect(6, 36, 56, 38, earth[2])
    c.hline(5, 57, 38, earth[0])
    c.vline(4, 28, 37, earth[0])
    c.vline(57, 20, 38, earth[0])

    # Door seams, handles & external camper shore-power / water inlet hatches
    c.vline(23, 20, 37, earth[1])
    c.vline(38, 28, 37, earth[1])
    c.px(21, 30, kuro[1])
    c.px(26, 30, kuro[1])
    c.rect(49, 31, 51, 32, cream[5])        # white RV power/water hookup port

    # Cute Round Retro Kei Headlight, Front Grille & Yellow Kei Plate on Nose (x=4..8, y=29..37)
    c.rect(5, 29, 7, 31, white[6])          # round retro headlamp
    c.px(8, 31, orange[4])                  # amber winker
    c.rect(4, 34, 7, 37, kuro[1])           # black rugged camper front bumper
    c.rect(4, 35, 5, 36, yellow[4])         # signature yellow kei-car license plate!

    # Rear Tailgate Chrome Ladder & Spare Camp Pack on Right End (x=57..60)
    c.vline(57, 29, 34, red[4])             # vertical kei tail lamp
    c.px(57, 29, red[5])
    c.vline(59, 21, 36, steel[4])           # rear roof-access ladder rail
    for ry in range(23, 36, 3):
        c.hline(58, 59, ry, steel[5])
    c.rect(56, 36, 59, 38, kuro[1])         # rear bumper

    # 4) Retro White-Rim 8x8 Kei Camper Wheels
    draw_jdm_wheel(c, 15, 38, 8, rim_style="kei_white", arch_col=earth[0])
    draw_jdm_wheel(c, 47, 38, 8, rim_style="kei_white", arch_col=earth[0])

    # 5) Slender Awning Telescoping Poles & Foreground Folded/Compact Wooden Camp Table!
    # Left & right slender aluminum awning support poles stepping down into foreground (x=23 & x=53)
    c.vline(23, 24, 43, steel[4])
    c.vline(24, 24, 43, steel[2])
    c.px(23, 43, kuro[1])
    c.vline(53, 24, 43, steel[4])
    c.vline(54, 24, 43, steel[2])
    c.px(53, 43, kuro[1])

    # Compact slatted cedar camp table set neatly under the awning (x=30..42, y=35..44)
    # Table ground shadow
    c.rect(30, 43, 43, 45, pave[0])
    # Crossed X-folding silver aluminum camp-table legs (y=39..44)
    for step in range(5):
        c.px(32 + step, 39 + step, steel[4])
        c.px(36 - step, 39 + step, steel[3])
        c.px(37 + step, 39 + step, steel[4])
        c.px(41 - step, 39 + step, steel[3])
    # 3/4 Slatted Roll-Top Cedar Wood Table Surface (x=30..42, y=35..38, 4px deep!)
    c.box(30, 35, 42, 38, wood[1])
    c.rect(31, 36, 41, 37, cedar[5])
    for sx in (33, 36, 39):
        c.vline(sx, 36, 37, cedar[3])       # slatted roll-top wood planks
    c.hline(31, 41, 38, cedar[6])           # crisp 1px front tabletop edge
    # Tiny crimson enamel coffee kettle & cream camp mug resting on table (unmanned!)
    c.rect(33, 33, 35, 35, red[4])
    c.px(34, 32, kuro[2])                   # kettle lid knob
    c.px(33, 33, red[5])
    c.rect(38, 34, 39, 35, cream[6])        # tiny enamel mug

    c.save("jp-j16-keivan-camper-j")


# ---------------------------------------------------------------------------
# 8. jp-j16-jdm-touge-ns (3x3 = 48x48, Class A, car-nose)
# Iconic panda two-tone 1980s Japanese mountain-pass sports coupe facing
# forward with yellow fog lamps and popped headlights. NO people.
# ---------------------------------------------------------------------------
def gen_jdm_touge_ns() -> None:
    c = PixelCanvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    pave = P["pavement"]

    # Bottom-right orthographic contact drop shadow (vertical coupe footprint x=7..40)
    c.rect(9, 43, 43, 46, pave[0])
    c.rect(41, 14, 42, 45, pave[0])

    # 1) Subtle Black Rear Hatch Spoiler Lip + Class A 3/4 White Cabin Roof Top Plane (y=4..18)
    c.hline(11, 36, 4, kuro[0])
    c.hline(10, 37, 5, kuro[2])             # black TRD rear hatch wing peeking behind roof
    c.hline(10, 37, 6, glass[1])            # subtle rear liftback glass peek

    # Main orthographic white roof slab (x=9..38, y=7..18, 12px deep Class A top plane!)
    c.box(9, 7, 38, 18, cw[1])
    c.rect(10, 8, 37, 17, white[5])
    c.rect(10, 8, 29, 15, white[6])         # warm top-left sunlit roof crown
    c.rect(34, 8, 37, 17, cw[4])            # right-side cylindrical roof shading
    # Tinted dark sunroof panel inset on roof top (x=15..32, y=10..14)
    c.box(15, 10, 32, 14, kuro[1])
    c.rect(16, 11, 31, 13, glass[1])
    c.hline(17, 25, 11, glass[4])           # sky reflection on sunroof
    # Crisp 1px front roof-brow highlight above windshield
    c.hline(10, 37, 18, white[6])

    # 2) Strict Vertical Coupe Outer Contours & Wide Raked Front Windshield (x=8..39, y=19..26)
    c.vline(7, 9, 42, kuro[1])              # strict vertical left side (NO trapezoid!)
    c.vline(40, 9, 42, kuro[0])             # strict vertical right side
    c.vline(8, 19, 26, white[6])            # left white A-pillar
    c.vline(39, 19, 26, cw[3])              # right white A-pillar

    c.box(9, 19, 38, 26, kuro[1])
    c.rect(10, 20, 37, 25, glass[1])
    c.rect(11, 20, 36, 22, glass[2])
    # Unmanned JDM interior: twin dark sport bucket-seat headrests, rear-view mirror & steering rim (ZERO people!)
    c.rect(13, 22, 16, 25, kuro[0])         # right-hand-drive passenger bucket headrest
    c.rect(31, 22, 34, 25, kuro[0])         # RHD driver bucket headrest (empty seat!)
    c.hline(30, 35, 24, kuro[2])            # Nardi sport steering wheel top rim
    c.rect(22, 20, 25, 21, kuro[0])         # center rear-view mirror
    # Diagonal sky reflections across windshield glass
    for d in range(6):
        c.px(12 + d, 25 - d, glass[5])
        c.px(13 + d, 25 - d, glass[6])
        c.px(23 + d, 25 - d, glass[4])
        c.px(24 + d, 25 - d, glass[5])
    # Resting black windshield wipers
    c.hline(12, 20, 26, kuro[0])
    c.hline(26, 34, 26, kuro[0])

    # Black folding 1980s aero side mirrors jutting out at x=4..6 and x=41..43
    c.rect(4, 23, 6, 25, kuro[1])
    c.hline(4, 6, 23, kuro[3])
    c.rect(41, 23, 43, 25, kuro[0])
    c.hline(41, 42, 23, kuro[2])

    # 3) Class A 3/4 Sculpted White Wedge Hood Top Plane (x=8..39, y=27..35, 9px deep!)
    c.rect(8, 27, 39, 35, white[5])
    c.rect(10, 27, 31, 32, white[6])        # sunlit white hood surface
    c.rect(35, 27, 39, 35, cw[4])
    # Sculpted AE86 Trueno hood panel character creases
    c.vline(15, 28, 34, cw[3])
    c.vline(32, 28, 34, cw[2])
    c.hline(16, 31, 35, white[6])           # crisp leading hood nose edge above grille

    # ICONIC POPPED-UP Rectangular Dual Headlights (リトラクタブルヘッドライト raised at y=30..36!)
    # Left popped-up lamp housing (x=9..15, y=30..36): 3/4 black top cap y=30..31 + bright glowing glass lens y=32..35
    c.box(9, 30, 15, 36, kuro[0])
    c.rect(10, 31, 14, 32, kuro[3])         # 3/4 top lid of popped headlight!
    c.hline(10, 13, 31, white[5])           # white painted top lid cover!
    c.rect(10, 33, 14, 35, white[6])        # blazing rectangular glass headlamp
    c.px(13, 34, glass[5])
    c.px(10, 35, yellow[5])                 # warm halogen inner glint

    # Right popped-up lamp housing (x=32..38, y=30..36)
    c.box(32, 30, 38, 36, kuro[0])
    c.rect(33, 31, 37, 32, kuro[2])
    c.hline(33, 36, 31, cw[4])              # white painted top lid cover
    c.rect(33, 33, 37, 35, white[6])
    c.px(36, 34, glass[5])
    c.px(33, 35, yellow[5])

    # 4) Panda Black Front Bumper Belt, Trueno Slot Grille, Yellow Touge Fog Lamps & Plate (y=36..42)
    c.rect(8, 36, 39, 42, kuro[1])
    c.hline(8, 38, 37, kuro[3])             # glossy black bumper top highlight

    # Slim central Trueno lettered air slot between popped headlights (x=16..31, y=36)
    c.hline(16, 31, 36, kuro[0])
    for lx in (21, 23, 24, 26):
        c.px(lx, 36, cw[4])                 # tiny pixel 'TRUENO' nose badge hint!

    # Wrap-around amber front bumper turn indicators (x=9..13 & x=34..38, y=38)
    c.rect(9, 38, 13, 38, orange[4])
    c.px(10, 38, orange[5])
    c.rect(34, 38, 38, 38, orange[4])
    c.px(37, 38, orange[3])

    # TWIN GLOWING YELLOW JDM TOUGE FOG LAMPS inset beside center intake (x=14..17 & x=30..33, y=39..41)!
    c.box(13, 39, 17, 41, kuro[0])
    c.rect(14, 39, 16, 40, yellow[4])
    c.px(14, 39, yellow[5])
    c.px(15, 39, white[6])

    c.box(30, 39, 34, 41, kuro[0])
    c.rect(31, 39, 33, 40, yellow[4])
    c.px(31, 39, yellow[5])
    c.px(32, 39, white[6])

    # Japanese white front license plate (x=20..27, y=39..41)
    c.box(19, 39, 28, 42, kuro[0])
    c.rect(20, 39, 27, 41, white[6])
    c.px(22, 40, green[2])
    c.px(24, 40, green[2])
    c.px(25, 40, green[2])

    # Aggressive black JDM front chin lip spoiler (y=42)
    c.hline(8, 39, 42, kuro[2])
    c.hline(13, 34, 42, kuro[0])

    # 5) Wide Sticky Front Touge Tires at Bottom Corners (x=8..13 & x=34..39, y=42..45)
    for tx in (8, 34):
        c.rect(tx, 42, tx + 5, 45, kuro[0])
        c.rect(tx + 1, 43, tx + 3, 44, kuro[2])
        c.vline(tx + 2, 43, 45, kuro[1])

    c.save("jp-j16-jdm-touge-ns")


# ---------------------------------------------------------------------------
# 9. jp-j16-classic-wagon-w (4x2 = 64x32, Class B, car-side)
# Vintage cream-and-woodgrain 1980s Japanese boxy station wagon topped with
# a chrome roof rack and colorful surfboards. NO people.
# ---------------------------------------------------------------------------
def gen_classic_wagon_w() -> None:
    c = PixelCanvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cream = P["cream"]
    cedar = P["cedar"]
    wood = P["wood"]
    teal = P["teal"]
    orange = P["orange"]
    yellow = P["yellow"]
    glass = P["glass"]
    red = P["red"]
    pave = P["pavement"]

    # Ground contact shadow & boxy wagon chassis underbody
    c.rect(5, 28, 60, 30, pave[0])
    c.hline(7, 58, 30, pave[1])
    c.rect(8, 25, 56, 27, kuro[0])
    c.rect(11, 27, 14, 28, kuro[1])
    c.rect(45, 27, 48, 28, kuro[1])

    # 1) Long Boxy 3/4 Vintage-Cream Station-Wagon Roof Top Plane (x=18..55, y=8..12, 5px deep!)
    c.hline(19, 54, 8, cream[1])
    c.rect(18, 9, 55, 11, cream[5])
    c.rect(19, 9, 44, 10, cream[6])         # sunlit cream wagon roof
    c.hline(18, 55, 12, cream[6])           # crisp 1px front roof rail

    # Chrome Roof Rack + Two Colorful Overlapping 3/4 Surfboards on Top (x=19..56, y=2..9)!
    # Far/back surfboard (ocean mint-turquoise 3/4 top deck, x=21..53, y=2..5)
    c.hline(23, 51, 2, teal[1])
    c.rect(20, 3, 53, 5, teal[4])
    c.hline(21, 49, 3, teal[5])             # sunlit turquoise surfboard deck
    c.hline(22, 51, 4, cream[6])            # classic cream surfboard center stringer stripe!
    c.px(19, 4, teal[4])                    # pointed surfboard nose facing forward-left
    c.px(54, 3, white[6])                   # tiny upturned surfboard tail fin glint!

    # Near/front surfboard (sunset coral-orange & yellow 3/4 top deck, x=22..55, y=4..7)
    c.hline(24, 53, 4, orange[2])
    c.rect(22, 5, 55, 7, orange[4])
    c.hline(23, 52, 5, orange[5])           # bright sunset coral deck
    c.hline(24, 53, 6, yellow[5])           # retro yellow racing stripe along surfboard!
    c.px(21, 6, orange[4])                  # pointed surfboard nose

    # Chrome roof-rack crossbars, stanchion feet & black tie-down straps securing surfboards
    c.hline(25, 52, 8, steel[5])            # near chrome roof-rack side rail
    for rx in (27, 47):
        c.vline(rx, 8, 9, steel[6])         # chrome rack feet bolted to roof
        c.vline(rx + 1, 3, 7, kuro[1])      # black webbing tie-down strap over surfboards!

    # 2) Three-Window Boxy 1980s Station-Wagon Greenhouse (x=13..56, y=9..16)
    # Upright angled 3/4 front windshield (x=13..18, y=9..16)
    for i, wx in enumerate(range(13, 19)):
        ty = 14 - i
        c.vline(wx, ty, 16, glass[2] if i % 2 == 0 else glass[4])
        c.px(wx, ty, cream[2])
        if i in (2, 3):
            c.vline(wx, ty + 1, 15, glass[6])

    # Three boxy chrome-trimmed side windows: Front Door + Rear Door + Long Cargo Wagon Glass
    c.box(18, 13, 55, 16, steel[4])
    c.rect(19, 13, 29, 16, glass[1])        # front door window
    c.rect(32, 13, 41, 16, glass[1])        # rear passenger window
    c.rect(44, 13, 54, 16, glass[0])        # long boxy rear cargo bay window
    # Cream B, C & D pillars
    c.rect(30, 13, 31, 16, cream[4])
    c.rect(42, 13, 43, 16, cream[4])
    c.rect(55, 11, 56, 16, cream[4])        # upright boxy wagon tailgate D-pillar
    # Angled rear tailgate glass peek at x=57
    c.vline(57, 11, 16, glass[2])
    # Unmanned interior dash & bench headrests (ZERO people!)
    c.hline(19, 22, 15, wood[3])
    c.px(27, 15, wood[3])
    c.px(39, 15, wood[3])
    for wx0 in (21, 34, 46):
        c.px(wx0, 15, glass[5])
        c.px(wx0 + 1, 14, glass[6])
    # Chrome rectangular door mirror
    c.rect(17, 15, 18, 17, steel[5])
    c.px(17, 15, white[6])

    # 3) Boxy 3/4 Vintage-Cream Front Hood Top Plane (x=5..15, y=14..17, 4px deep!)
    c.hline(6, 14, 14, cream[1])
    c.rect(5, 15, 15, 17, cream[5])
    c.rect(6, 15, 14, 16, cream[6])         # flat sunlit 80s boxy hood top
    c.hline(5, 18, 17, cream[6])

    # 4) Rich 1980s Faux-Woodgrain ('Woody') Side Panels Framed in Light Maple Trim (y=18..24)!
    c.rect(5, 18, 57, 24, cream[4])
    # Light tan/maple perimeter molding surrounding the dark walnut woodgrain panels (x=7..55, y=18..23)
    c.box(7, 18, 55, 23, cedar[6])
    # Warm mahogany/walnut woodgrain body insert with subtle horizontal grain streaks
    for wy in range(19, 23):
        for wx in range(8, 55):
            grain = wood[4] if ((wx + wy * 3) % 5 in (0, 1)) else cedar[3]
            if wy == 22:
                grain = wood[2]
            c.px(wx, wy, grain)
    c.hline(5, 57, 24, cream[3])
    c.hline(6, 56, 25, wood[0])
    c.vline(4, 17, 23, wood[0])
    c.vline(58, 16, 23, wood[0])

    # Door cut lines & chrome handles across woodgrain
    c.vline(30, 17, 24, wood[1])
    c.vline(42, 17, 24, wood[1])
    c.hline(27, 28, 19, steel[6])
    c.hline(39, 40, 19, steel[6])

    # Boxy 1980s Quad/Rectangular Headlight, Chrome Front & Rear Bumpers & Tail Light
    c.rect(4, 17, 7, 19, white[6])          # square 80s halogen headlight
    c.px(7, 18, orange[4])                  # corner amber signal
    c.rect(3, 21, 7, 23, steel[5])          # gleaming chrome front bumper
    c.hline(3, 6, 21, white[6])
    c.px(4, 22, kuro[1])                    # black rubber bumper end-cap strip

    c.vline(57, 17, 20, red[4])             # vertical boxy station-wagon tail lamp
    c.px(57, 17, orange[4])
    c.px(57, 19, red[5])
    c.rect(56, 21, 60, 23, steel[5])        # gleaming chrome rear step bumper
    c.hline(57, 60, 21, white[6])

    # 5) Vintage Whitewall / Chrome-Hubcap Wagon Wheels (8x8)
    draw_jdm_wheel(c, 14, 24, 8, rim_style="whitewall_hub", arch_col=wood[0])
    draw_jdm_wheel(c, 47, 24, 8, rim_style="whitewall_hub", arch_col=wood[0])

    c.save("jp-j16-classic-wagon-w")


# ---------------------------------------------------------------------------
# 10. jp-j16-sport-coupe-wh (4x2 = 64x32, Class B, car-side)
# Crisp championship-white Japanese street-tuner sports hatchback with
# crimson emblem, rear wing and sporty dark rims. NO people.
# ---------------------------------------------------------------------------
def gen_sport_coupe_wh() -> None:
    c = PixelCanvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow & low street-tuner hot-hatch underbody
    c.rect(5, 28, 60, 30, pave[0])
    c.hline(7, 58, 30, pave[1])
    c.rect(8, 25, 56, 27, kuro[0])
    c.rect(11, 27, 14, 28, kuro[1])
    c.rect(45, 27, 48, 28, kuro[1])

    # 1) 3/4 Championship-White Hot-Hatch Roof Top Plane (x=19..48, y=7..12, 6px deep!)
    c.hline(20, 47, 7, cw[1])
    c.rect(19, 8, 48, 11, white[5])
    c.rect(20, 8, 40, 9, white[6])          # crisp sunlit Championship White roof crown
    c.hline(21, 46, 10, cw[4])              # subtle longitudinal roof rib
    c.hline(19, 48, 12, white[6])           # crisp 1px front roof rail

    # High-Mount Tilted Type-R Rear Roof Wing (x=48..56, y=5..10, clearly elevated & angled!)
    c.hline(49, 55, 5, cw[1])
    c.rect(48, 6, 56, 8, white[6])          # bright 3/4 upper Type-R wing blade!
    c.hline(49, 56, 8, cw[4])
    c.rect(50, 9, 55, 10, kuro[1])          # black underside baseplate / gurney flap

    # 2) Raked 3/4 Front Windshield (x=13..18, y=8..16) & Steep Rear Hatch Glass (x=51..57, y=9..16)
    for i, wx in enumerate(range(13, 19)):
        ty = 13 - i
        c.vline(wx, ty, 16, glass[2] if i % 2 == 0 else glass[4])
        c.px(wx, ty, cw[1])
        if i in (2, 3):
            c.vline(wx, ty + 1, 15, glass[6])

    for i, rx in enumerate(range(51, 57)):
        ty = 9 + i
        if ty <= 16:
            c.vline(rx, ty, 16, glass[1] if i > 2 else glass[3])
            c.px(rx, ty, kuro[1])
            if i == 1:
                c.vline(rx, ty + 1, 15, glass[5])

    # Sporty 3-Door Hot-Hatch Side Windows (x=19..50, y=13..16) - unmanned Recaro seat hint!
    c.box(18, 13, 50, 16, kuro[1])
    c.rect(19, 13, 33, 16, glass[1])        # long coupe-door glass
    c.rect(36, 13, 49, 16, glass[0])        # dark privacy-tinted rear Type-R quarter window
    c.rect(34, 13, 35, 16, kuro[1])         # black B-pillar
    c.rect(50, 11, 51, 16, white[5])        # white C-pillar
    # Unmanned interior dash & crimson Recaro bucket-seat backrest top (clearly seat upholstery, ZERO people!)
    c.hline(19, 22, 15, kuro[2])
    c.rect(31, 15, 32, 16, red[3])          # signature red Recaro seat shoulder bolster inside empty cabin
    for d in range(3):
        c.px(23 + d, 15 - d, glass[5])
        c.px(24 + d, 15 - d, glass[6])
        c.px(39 + d, 15 - d, glass[4])
    # Championship-white Spoon/aero door mirror
    c.rect(17, 15, 19, 17, white[5])
    c.px(17, 15, white[6])
    c.px(18, 16, kuro[1])

    # 3) Low Sculpted 3/4 Championship-White Hood Top Plane (x=4..15, y=14..17, 4px deep!)
    c.hline(6, 14, 14, cw[1])
    c.rect(4, 15, 15, 17, white[5])
    c.rect(5, 15, 14, 16, white[6])         # bright sunlit white hood top
    c.hline(4, 16, 17, white[6])

    # 4) Championship-White Aero Body, Crimson Type-R Emblems & Side Skirts (y=18..25)
    c.rect(4, 18, 58, 24, white[5])
    c.hline(5, 56, 18, white[6])            # crisp upper body shoulder highlight
    c.rect(48, 18, 58, 23, cw[4])           # subtle rear quarter shading
    c.hline(5, 57, 23, cw[4])
    # Color-matched Championship White lower aero front lip, side skirts & rear valance (y=24..25)
    c.hline(4, 58, 24, white[6])            # protruding aero skirt upper ridge!
    c.hline(4, 58, 25, cw[2])               # clean non-black bottom outline
    c.vline(3, 17, 24, cw[1])
    c.vline(58, 16, 24, cw[1])

    # Black side molding delete / clean Type-R door seam + white door handle + CRIMSON TYPE-R DECAL
    c.vline(19, 17, 23, cw[2])
    c.vline(35, 17, 23, cw[2])
    c.hline(32, 33, 19, cw[3])              # flush white door handle
    # Iconic Crimson 'TYPE R' side quarter badge/decal ahead of rear wheel (x=38..40, y=22)!
    c.hline(38, 39, 22, red[4])
    c.px(40, 22, kuro[2])

    # Front Street-Tuner Nose: Big Crystal Headlight, Black Mesh Grille & CRIMSON 'H' EMBLEM (x=3..8)
    c.rect(5, 16, 8, 18, white[6])          # oversized clear JDM crystal headlight
    c.px(6, 17, glass[5])
    c.px(8, 17, orange[4])                  # amber corner reflector
    c.rect(3, 18, 4, 19, kuro[1])           # black honeycomb Type-R mesh grille
    c.px(4, 18, red[4])                     # BRIGHT CRIMSON HONDA TYPE-R NOSE EMBLEM!
    c.rect(3, 22, 6, 23, kuro[1])           # lower bumper air dam mesh

    # Rear Ruby-and-Clear Vertical Hatch Tail Light & Angled Stainless N1 Muffler (x=55..60)
    c.rect(56, 15, 58, 18, red[4])
    c.px(57, 15, red[5])
    c.px(57, 17, white[6])                  # clear crystal reverse lens bar
    c.px(58, 19, red[4])                    # tiny rear crimson Type-R hatch badge!
    c.rect(57, 24, 60, 26, steel[5])        # angled street-tuner stainless exhaust canister
    c.px(59, 24, white[6])

    # 5) Sporty Dark Gunmetal Multi-Spoke Tuner Rims with Red Center Cap (9x9)
    draw_jdm_wheel(c, 14, 24, 9, rim_style="tuner_dark", arch_col=kuro[1])
    draw_jdm_wheel(c, 47, 24, 9, rim_style="tuner_dark", arch_col=kuro[1])

    c.save("jp-j16-sport-coupe-wh")


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x upscale + 1x corner thumbnail + grid & labels)
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j16-jdm-ae86-panda", 4, 2, "B"),
    ("jp-j16-jdm-gtr-sky-bl", 4, 2, "B"),
    ("jp-j16-jdm-rx7-yellow", 4, 2, "B"),
    ("jp-j16-jdm-nsx-red-sd", 4, 2, "B"),
    ("jp-j16-retro-datsun-gn", 4, 2, "B"),
    ("jp-j16-showa-3wheel-tr", 3, 2, "B"),
    ("jp-j16-keivan-camper-j", 4, 3, "A"),
    ("jp-j16-jdm-touge-ns", 3, 3, "A"),
    ("jp-j16-classic-wagon-w", 4, 2, "B"),
    ("jp-j16-sport-coupe-wh", 4, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 356
    cell_h = 312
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
        "J16 Japanese Vehicles - Batch j16_b04 JDM Sports Coupes, Showa Classics & Kei Camper (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (216 - up.height) // 2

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

        short_label = name.replace("jp-j16-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_jdm_ae86_panda()
    gen_jdm_gtr_sky_bl()
    gen_jdm_rx7_yellow()
    gen_jdm_nsx_red_sd()
    gen_retro_datsun_gn()
    gen_showa_3wheel_tr()
    gen_keivan_camper_j()
    gen_jdm_touge_ns()
    gen_classic_wagon_w()
    gen_sport_coupe_wh()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
