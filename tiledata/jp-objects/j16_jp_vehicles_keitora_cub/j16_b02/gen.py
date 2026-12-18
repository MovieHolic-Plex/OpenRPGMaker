#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b02
(파토카(경찰차)·구급차·소방차·관공차 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (unmanned parked vehicles)
  - Authentic 3/4 top-down orthographic RPG perspective (visible roof/hood top planes)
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
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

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

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(x_self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            x_self.set(x, y, c)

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

    def ground_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, c)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


def draw_side_wheel(
    c: Canvas,
    cx: int,
    cy: int,
    size: int,
    hub_color: RGBA | None = None,
    arch_color: RGBA | None = None,
) -> None:
    """
    Draw a crisp pixel-art circular rubber wheel + wheel-arch recess + alloy/steel rim.
    size: diameter in pixels (7, 8, 9, 10, or 11).
    """
    kuro = P["kuro"]
    steel = P["steel"]
    arch_c = arch_color if arch_color is not None else kuro[0]
    hub_c = hub_color if hub_color is not None else steel[5]

    if size == 7:
        # 7x7 compact kei wheel centered near (cx, cy) -> x: cx-3..cx+3, y: cy-3..cy+3
        c.hline(cx - 2, cx + 2, cy - 4, arch_c)
        c.vline(cx - 4, cy - 2, cy + 1, arch_c)
        c.vline(cx + 4, cy - 2, cy + 1, arch_c)
        for dy in range(-3, 4):
            span = 2 if abs(dy) == 3 else 3
            for dx in range(-span, span + 1):
                col = kuro[2] if (dx + dy < -2) else (kuro[0] if (dx > 1 or dy > 1) else kuro[1])
                c.set(cx + dx, cy + dy, col)
        # 3x3 silver hubcap
        c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, steel[4])
        c.set(cx - 1, cy - 1, steel[6])
        c.set(cx, cy - 1, hub_c)
        c.set(cx - 1, cy, hub_c)
        c.set(cx, cy, kuro[2])
    elif size == 8:
        # 8x8 kei-truck / kei-van wheel -> x0..x0+7, y0..y0+7
        x0, y0 = cx - 4, cy - 4
        c.hline(x0 + 1, x0 + 6, y0 - 1, arch_c)
        c.vline(x0 - 1, y0 + 1, y0 + 5, arch_c)
        c.vline(x0 + 8, y0 + 1, y0 + 5, arch_c)
        for ry in range(8):
            s = 2 if ry in (0, 7) else (1 if ry in (1, 6) else 0)
            for rx in range(s, 8 - s):
                col = kuro[2] if (rx + ry <= 4) else (kuro[0] if (rx >= 6 or ry >= 6) else kuro[1])
                c.set(x0 + rx, y0 + ry, col)
        # 4x4 steel wheel rim
        c.fill_rect(x0 + 2, y0 + 2, x0 + 5, y0 + 5, steel[3])
        c.fill_rect(x0 + 2, y0 + 2, x0 + 4, y0 + 4, hub_c)
        c.set(x0 + 2, y0 + 2, steel[6])
        c.set(x0 + 3, y0 + 3, kuro[1])
        c.set(x0 + 4, y0 + 4, steel[2])
    elif size == 9:
        # 9x9 sedan / SUV / motorcycle wheel -> cx-4..cx+4, cy-4..cy+4
        c.hline(cx - 3, cx + 3, cy - 5, arch_c)
        c.set(cx - 4, cy - 4, arch_c)
        c.set(cx + 4, cy - 4, arch_c)
        c.vline(cx - 5, cy - 3, cy + 1, arch_c)
        c.vline(cx + 5, cy - 3, cy + 1, arch_c)
        for dy in range(-4, 5):
            span = 2 if abs(dy) == 4 else (3 if abs(dy) == 3 else 4)
            for dx in range(-span, span + 1):
                col = kuro[2] if (dx + dy <= -3) else (kuro[0] if (dx >= 3 or dy >= 3) else kuro[1])
                c.set(cx + dx, cy + dy, col)
        # 5x5 alloy rim
        for dy in range(-2, 3):
            span = 1 if abs(dy) == 2 else 2
            for dx in range(-span, span + 1):
                c.set(cx + dx, cy + dy, steel[3] if (dx + dy > 0) else hub_c)
        c.set(cx - 1, cy - 1, steel[6])
        c.set(cx, cy - 2, steel[6])
        c.set(cx - 2, cy, steel[6])
        c.set(cx, cy, kuro[1])
    else:
        # 11x11 heavy truck / ambulance wheel -> cx-5..cx+5, cy-5..cy+5
        c.hline(cx - 4, cx + 4, cy - 6, arch_c)
        c.set(cx - 5, cy - 5, arch_c)
        c.set(cx + 5, cy - 5, arch_c)
        c.vline(cx - 6, cy - 4, cy + 2, arch_c)
        c.vline(cx + 6, cy - 4, cy + 2, arch_c)
        for dy in range(-5, 6):
            span = 2 if abs(dy) == 5 else (4 if abs(dy) in (3, 4) else 5)
            for dx in range(-span, span + 1):
                col = kuro[2] if (dx + dy <= -4) else (kuro[0] if (dx >= 3 or dy >= 3) else kuro[1])
                c.set(cx + dx, cy + dy, col)
        # 5x5 heavy lug rim
        for dy in range(-2, 3):
            span = 1 if abs(dy) == 2 else 2
            for dx in range(-span, span + 1):
                c.set(cx + dx, cy + dy, steel[3] if (dx + dy > 1) else steel[5])
        c.set(cx - 1, cy - 2, steel[6])
        c.set(cx - 2, cy - 1, steel[6])
        c.fill_rect(cx - 1, cy - 1, cx, cy, hub_c)
        c.set(cx, cy, kuro[1])


# ---------------------------------------------------------------------------
# 1. jp-j16-patocar-sd (4x2 = 64x32, Class B, car-side)
# Iconic Japanese black-and-white panda-livery police cruiser (patocar) sedan
# with glowing crimson rooftop lightbar and gold crest. NO people.
# ---------------------------------------------------------------------------
def gen_patocar_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    yellow = P["yellow"]
    orange = P["orange"]
    pave = P["pavement"]

    # Bottom-right contact shadow + dark underbody chassis + far-side tire hints
    c.fill_rect(6, 28, 61, 30, pave[0])
    c.hline(8, 59, 30, pave[1])
    c.fill_rect(8, 25, 56, 27, kuro[0])
    # Far-side tire bottoms peeking slightly at back-left for 3/4 depth
    c.fill_rect(10, 27, 14, 28, kuro[1])
    c.fill_rect(44, 27, 48, 28, kuro[1])

    # 1) 3/4 Cabin Roof Top Plane (x=19..45, y=6..11, 6px deep crisp white roof!)
    c.hline(20, 43, 6, cw[1])
    c.fill_rect(19, 7, 44, 10, white[5])
    c.fill_rect(19, 7, 36, 8, white[6])     # warm top-left roof highlight
    c.hline(20, 43, 9, cw[4])               # subtle longitudinal roof rib
    c.hline(19, 44, 11, white[6])           # crisp 1px front roof-rail edge
    c.vline(45, 7, 11, cw[2])

    # Iconic Japanese Police White Elevation Riser + Glowing Crimson Boomerang Lightbar (x=24..37, y=2..8)
    # White aerodynamic riser box on roof center
    c.stroke_rect(25, 4, 36, 8, cw[1])
    c.fill_rect(26, 5, 35, 7, white[5])
    c.hline(26, 34, 5, white[6])
    c.hline(26, 35, 8, cw[2])               # riser shadow onto white roof
    # Crimson boomerang strobe bar atop riser (y=2..5)
    c.hline(25, 36, 2, red[1])
    c.fill_rect(24, 3, 37, 5, red[3])
    c.fill_rect(25, 3, 29, 4, red[4])
    c.fill_rect(32, 3, 36, 4, red[4])
    c.set(26, 3, white[6])                  # bright strobe specular glints
    c.set(27, 3, pink[5])
    c.set(34, 3, white[6])
    c.set(33, 3, red[5])
    # Center silver speaker siren grille inside lightbar
    c.fill_rect(30, 3, 31, 5, steel[5])
    c.set(30, 4, kuro[2])

    # 2) Angled 3/4 Front Windshield (x=13..19, y=7..16) & Rear Backlight (x=45..51, y=7..15)
    for step, wx in enumerate(range(13, 19)):
        top_y = 13 - step
        c.vline(wx, top_y, 16, glass[2] if step % 2 == 0 else glass[4])
        c.set(wx, top_y, cw[2])
        if step in (2, 3):
            c.vline(wx, top_y + 1, 15, glass[6])  # bright 3/4 windshield sky reflection
    for step, rx in enumerate(range(45, 51)):
        top_y = 8 + step
        c.vline(rx, top_y, 15, glass[1] if step > 2 else glass[3])
        c.set(rx, top_y, cw[2])
        if step == 1:
            c.vline(rx, top_y + 1, 14, glass[5])

    # Side Cabin Windows (x=19..44, y=12..16) - unmanned dark interior + diagonal reflections
    c.stroke_rect(18, 12, 45, 16, kuro[1])
    c.fill_rect(19, 12, 30, 16, glass[1])   # front door window
    c.fill_rect(33, 12, 44, 16, glass[0])   # tinted rear patrol window
    # B-pillar & C-pillar
    c.fill_rect(31, 12, 32, 16, kuro[1])
    c.vline(45, 11, 16, white[5])
    c.vline(46, 12, 16, white[4])
    # Unmanned dashboard & seat-back hints (ZERO people!)
    c.hline(19, 22, 15, kuro[2])
    c.fill_rect(28, 14, 29, 16, kuro[2])
    c.fill_rect(41, 14, 42, 16, kuro[1])
    # Crisp diagonal glass highlights
    for d in range(4):
        c.set(21 + d, 15 - d, glass[5])
        c.set(22 + d, 15 - d, glass[6])
        c.set(36 + d, 15 - d, glass[4])
    # Side mirror at A-pillar base
    c.fill_rect(18, 15, 20, 17, kuro[1])
    c.set(18, 15, white[6])

    # 3) 3/4 White Front Hood Top Plane (x=5..15, y=13..17, 5px deep!) & White Rear Trunk Top (x=50..59, y=13..16, 4px deep!)
    # Front hood top
    c.hline(7, 14, 13, cw[1])
    c.fill_rect(5, 14, 16, 17, white[5])
    c.fill_rect(6, 14, 15, 15, white[6])    # sunlit white hood plane
    c.hline(5, 16, 17, white[6])            # crisp hood front/near crease
    # Rear white trunk deck top
    c.hline(50, 58, 13, cw[1])
    c.fill_rect(49, 14, 59, 16, white[5])
    c.hline(49, 57, 14, white[6])
    c.hline(49, 59, 17, white[4])
    # Short trunk radio whip antenna stub
    c.vline(53, 10, 13, steel[3])

    # Upper White Panda Shoulder Belt (y=17..18 across fenders, stepping into classic Crown panda two-tone)
    c.fill_rect(5, 17, 18, 18, white[5])
    c.fill_rect(47, 17, 59, 18, cw[4])

    # 4) Glossy Black Lower Panda Body, Doors, Bumpers & Gold Police Crest (y=18..25)
    c.fill_rect(4, 19, 60, 25, kuro[1])
    c.hline(5, 59, 19, kuro[3])             # glossy black upper belt highlight
    c.hline(19, 46, 18, kuro[2])            # black doors rise cleanly up to window sill!
    c.hline(19, 45, 17, kuro[1])            # authentic Japanese patocar black full-door panda cut
    c.hline(5, 59, 25, kuro[0])             # rocker sill bottom outline
    c.vline(3, 18, 24, kuro[0])             # front nose outline
    c.vline(60, 17, 24, kuro[0])            # rear bumper outline

    # Door seam lines & silver handles
    c.vline(31, 17, 24, kuro[0])
    c.vline(44, 17, 24, kuro[0])
    c.hline(28, 29, 19, steel[5])
    c.hline(41, 42, 19, steel[4])

    # Gleaming Gold Japanese Police Chrysanthemum Crest (旭日章) on front black door (x=22..25, y=20..22)
    c.fill_rect(22, 20, 24, 22, yellow[4])
    c.set(23, 21, yellow[5])
    c.set(23, 20, orange[4])
    # Crisp white "警視庁 / POLICE" side lettering along lower doors (x=27..41, y=22..23)
    for lx in (27, 29, 30, 33, 35, 37, 39, 40):
        c.set(lx, 22, white[6])
    c.hline(27, 40, 24, white[5])           # reflective white POLICE rocker stripe

    # Front Nose Details (left end x=3..8): HID Headlight, Gold Nose Emblem & Red Grille Flasher
    c.fill_rect(4, 16, 7, 18, white[6])     # wrap-around HID headlight
    c.set(7, 17, orange[4])                 # amber turn corner
    c.set(4, 15, cw[4])
    c.set(3, 19, yellow[5])                 # gold nose crest on grille tip
    c.set(4, 21, red[4])                    # recessed red patrol flasher in front bumper
    c.hline(3, 6, 23, kuro[2])              # sculpted front bumper chin

    # Rear Tail Light & Bumper (right end x=57..60)
    c.fill_rect(58, 16, 60, 18, red[4])
    c.set(59, 16, red[5])
    c.set(58, 18, orange[4])
    c.hline(57, 60, 19, white[5])           # white upper rear bumper trim

    # 5) Crisp 9x9 Police Cruiser Alloy Wheels
    draw_side_wheel(c, 14, 24, 9, hub_color=steel[5])
    draw_side_wheel(c, 48, 24, 9, hub_color=steel[5])

    c.save("jp-j16-patocar-sd")


# ---------------------------------------------------------------------------
# 2. jp-j16-patocar-ns (3x3 = 48x48, Class A, car-nose)
# Iconic Japanese black-and-white police patrol car facing forward with red
# V-shaped roof strobe bar and white bumper. NO people.
# ---------------------------------------------------------------------------
def gen_patocar_ns() -> None:
    c = Canvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    pave = P["pavement"]

    # Bottom-right drop shadow (orthographic vertical car body x=7..40)
    c.fill_rect(9, 43, 43, 46, pave[0])
    c.fill_rect(41, 14, 42, 45, pave[0])

    # 1) Rear Trunk Lip & Class A 3/4 White Cabin Roof Top Plane (x=8..39, y=4..19, 16px deep!)
    # Subtle rear trunk deck edge peeking behind roof at y=4..5
    c.hline(11, 36, 4, kuro[1])
    c.hline(10, 37, 5, white[4])
    # Main orthographic white roof slab (x=8..39, y=6..19)
    c.stroke_rect(8, 6, 39, 19, cw[1])
    c.fill_rect(9, 7, 38, 18, white[5])
    c.fill_rect(9, 7, 29, 16, white[6])     # warm top-left sunlit roof plane
    c.fill_rect(34, 7, 38, 18, cw[4])       # subtle right cylindrical roof shading
    # Longitudinal roof ribs
    c.vline(14, 7, 18, cw[4])
    c.vline(33, 7, 18, cw[3])
    # Rear roof radio antenna fin
    c.fill_rect(23, 5, 24, 7, cw[3])
    c.set(23, 5, white[6])
    # Crisp 1px front roof-brow highlight above windshield
    c.hline(9, 37, 19, white[6])

    # Iconic Red V-Shaped Boomerang Roof Strobe Bar on White Riser (x=11..36, y=9..16)
    # White aerodynamic riser base + cast shadow on roof
    c.fill_rect(13, 12, 34, 16, cw[2])
    c.fill_rect(14, 11, 33, 15, white[5])
    c.hline(15, 32, 11, cw[3])
    # V-shaped crimson boomerang wings: outer tips at y=9..12, stepping forward to center apex at y=11..14!
    # Outer left & right strobe pods
    c.fill_rect(11, 9, 15, 12, red[3])
    c.stroke_rect(11, 9, 15, 12, red[1])
    c.set(12, 10, white[6])
    c.set(13, 10, red[5])
    c.fill_rect(32, 9, 36, 12, red[3])
    c.stroke_rect(32, 9, 36, 12, red[1])
    c.set(34, 10, white[6])
    c.set(33, 10, red[4])
    # Mid angled V-segments
    c.fill_rect(15, 10, 19, 13, red[4])
    c.hline(15, 19, 10, red[1])
    c.set(17, 11, pink[5])
    c.fill_rect(28, 10, 32, 13, red[3])
    c.hline(28, 32, 10, red[1])
    c.set(30, 11, red[5])
    # Forward V-apex center strobe & siren speaker pod (x=20..27, y=11..14)
    c.stroke_rect(20, 11, 27, 14, red[1])
    c.fill_rect(21, 12, 26, 13, red[4])
    c.fill_rect(23, 12, 24, 13, steel[5])   # central silver siren speaker
    c.set(21, 12, white[6])
    c.set(26, 12, white[6])

    # 2) Wide Front Panoramic Windshield (x=8..39, y=20..27, 8px tall)
    c.vline(7, 8, 41, kuro[1])              # strict vertical left outer contour (NO trapezoid!)
    c.vline(40, 8, 41, kuro[0])             # strict vertical right outer contour
    c.vline(8, 20, 27, white[6])            # left white A-pillar
    c.vline(39, 20, 27, cw[3])              # right white A-pillar
    c.stroke_rect(9, 20, 38, 27, kuro[1])
    c.fill_rect(10, 21, 37, 26, glass[1])
    c.fill_rect(11, 21, 36, 23, glass[2])
    # Unmanned interior dashboard, patrol dashcam & center mirror (ZERO people!)
    c.fill_rect(11, 25, 36, 26, kuro[1])
    c.fill_rect(22, 21, 25, 22, kuro[1])
    c.set(20, 22, steel[5])                 # dashcam lens dot
    # Sweeping diagonal sky reflection bands across glass
    for d in range(6):
        c.set(12 + d, 26 - d, glass[5])
        c.set(13 + d, 26 - d, glass[6])
        c.set(23 + d, 26 - d, glass[4])
        c.set(24 + d, 26 - d, glass[5])
    # Twin resting black windshield wipers
    c.hline(12, 20, 27, kuro[0])
    c.hline(26, 34, 27, kuro[0])

    # Black-and-white panda folding side mirrors jutting out at x=4..6 and x=41..43
    c.fill_rect(4, 24, 6, 26, kuro[1])
    c.hline(4, 6, 24, white[6])
    c.fill_rect(41, 24, 43, 26, kuro[0])
    c.hline(41, 42, 24, cw[4])

    # 3) 3/4 Sculpted Panda Hood (Bonnet) Top Plane (x=8..39, y=28..34, 7px deep!)
    # Classic Japanese Crown Patocar hood: crisp white center & upper fenders, black lower fender cheeks
    c.fill_rect(8, 28, 39, 34, white[5])
    c.fill_rect(10, 28, 30, 32, white[6])   # bright sunlit hood top
    c.fill_rect(34, 28, 39, 34, cw[4])      # right hood contour shade
    # Sculpted hood character lines converging slightly toward grille
    c.vline(13, 29, 34, cw[3])
    c.vline(34, 29, 34, cw[2])
    # Panda black outer fender tops at left/right lower corners
    c.fill_rect(8, 32, 10, 34, kuro[2])
    c.fill_rect(37, 32, 39, 34, kuro[1])
    # Center bug-guard / patrol hood lip above grille
    c.hline(15, 32, 34, cw[4])

    # 4) Front Headlights, Dark Crown Grille + Gold Police Crest & White Bumper (y=35..42)
    # Sharp wrap-around LED headlights (left x=8..14, right x=33..39, y=35..37)
    c.stroke_rect(8, 35, 14, 37, kuro[1])
    c.fill_rect(9, 35, 13, 36, white[6])
    c.set(9, 36, orange[4])                 # outer amber turn lamp
    c.set(13, 36, glass[5])

    c.stroke_rect(33, 35, 39, 37, kuro[0])
    c.fill_rect(34, 35, 38, 36, white[6])
    c.set(38, 36, orange[4])
    c.set(34, 36, glass[5])

    # Central dark police grille (x=15..32, y=35..38) with Gold Crest & Red Patrol Flashers
    c.fill_rect(15, 35, 32, 38, kuro[0])
    c.hline(16, 31, 35, steel[4])           # chrome grille surround top
    c.hline(16, 31, 37, kuro[2])
    # Recessed red grille strobe lights left & right
    c.fill_rect(16, 36, 17, 37, red[4])
    c.set(16, 36, red[5])
    c.fill_rect(30, 36, 31, 37, red[4])
    c.set(30, 36, red[5])
    # Gleaming Gold Chrysanthemum Police Crest (旭日章) centered at x=22..25, y=35..37
    c.fill_rect(22, 35, 25, 37, yellow[4])
    c.fill_rect(23, 35, 24, 36, yellow[5])
    c.set(23, 36, orange[4])

    # Crisp White Front Bumper + Black Panda Lower Chin Valance (y=38..42)
    c.fill_rect(8, 38, 39, 40, white[5])
    c.hline(8, 34, 38, white[6])            # bright top bumper highlight
    c.fill_rect(35, 38, 39, 40, cw[3])
    # Fog lamps inset at bumper corners
    c.fill_rect(9, 39, 11, 40, kuro[1])
    c.set(10, 39, yellow[5])
    c.fill_rect(36, 39, 38, 40, kuro[1])
    c.set(37, 39, yellow[4])
    # Black lower panda chin skirt & lower air dam (y=41..42)
    c.fill_rect(8, 41, 39, 42, kuro[1])
    c.hline(13, 34, 42, kuro[0])

    # Front Japanese white registration plate (x=20..27, y=39..41)
    c.stroke_rect(19, 39, 28, 42, kuro[1])
    c.fill_rect(20, 39, 27, 41, white[6])
    c.set(22, 40, green[2])
    c.set(24, 40, green[2])
    c.set(25, 40, green[2])

    # 5) Chunky Front Rubber Tires at Bottom Corners (x=8..13 and x=34..39, y=42..45)
    for tx in (8, 34):
        c.fill_rect(tx, 42, tx + 5, 45, kuro[0])
        c.fill_rect(tx + 1, 42, tx + 3, 44, kuro[2])
        c.vline(tx + 2, 43, 45, kuro[1])

    c.save("jp-j16-patocar-ns")


# ---------------------------------------------------------------------------
# 3. jp-j16-mini-patocar-sd (3x2 = 48x32, Class B, car-side)
# Cute compact Japanese neighborhood koban mini police kei-car in
# black-and-white panda paint with red rooftop beacon. NO people.
# ---------------------------------------------------------------------------
def gen_mini_patocar_sd() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    yellow = P["yellow"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow + compact kei underbody
    c.fill_rect(5, 28, 45, 30, pave[0])
    c.fill_rect(7, 25, 41, 27, kuro[0])
    c.fill_rect(9, 27, 12, 28, kuro[1])
    c.fill_rect(33, 27, 36, 28, kuro[1])

    # 1) Cute Single Red Rooftop Teardrop/Dome Beacon on Tall-Boy Kei Roof (x=22..27, y=2..6)
    c.fill_rect(22, 5, 27, 6, steel[4])     # silver mounting base
    c.fill_rect(22, 3, 27, 5, red[3])
    c.hline(23, 26, 2, red[2])
    c.fill_rect(23, 3, 25, 4, red[4])
    c.set(23, 3, white[6])                  # shiny dome highlight
    c.set(24, 3, pink[5])

    # 2) 3/4 Boxy White Kei-Car Roof Top Plane (x=13..41, y=6..11, 6px deep!)
    c.hline(14, 40, 6, cw[1])
    c.fill_rect(13, 7, 41, 10, white[5])
    c.fill_rect(14, 7, 33, 8, white[6])
    c.hline(15, 39, 9, cw[4])               # kei roof longitudinal rib
    c.hline(13, 41, 11, white[6])           # crisp 1px front roof rail
    c.vline(42, 7, 16, cw[2])

    # 3) Upright Kei 3/4 Windshield (x=9..13, y=8..16) & Boxy Side Windows (x=14..40, y=12..17)
    for step, wx in enumerate(range(9, 14)):
        top_y = 13 - step
        c.vline(wx, top_y, 16, glass[3] if step != 2 else glass[6])
        c.set(wx, top_y, cw[2])

    c.stroke_rect(13, 12, 41, 17, kuro[1])
    c.fill_rect(14, 12, 26, 16, glass[1])   # tall front kei window
    c.fill_rect(29, 12, 40, 16, glass[0])   # tall square rear kei window
    c.fill_rect(27, 12, 28, 17, kuro[1])    # center pillar
    c.vline(41, 11, 17, white[5])           # white C-pillar
    # Unmanned kei dash & headrest hints (ZERO people!)
    c.hline(14, 17, 16, kuro[2])
    c.set(24, 15, kuro[2])
    # Cute bright diagonal glass shine
    for d in range(4):
        c.set(16 + d, 16 - d, glass[5])
        c.set(17 + d, 16 - d, glass[6])
        c.set(32 + d, 16 - d, glass[4])
    # White door mirror
    c.fill_rect(13, 15, 15, 17, kuro[1])
    c.set(13, 15, white[6])

    # 4) Cute Snub-Nose 3/4 White Hood Top Plane (x=4..10, y=14..17, 4px deep!)
    c.hline(5, 9, 14, cw[1])
    c.fill_rect(4, 15, 10, 17, white[6])
    c.hline(4, 12, 17, white[5])

    # 5) Panda Black Lower Body, Gold Koban Badge & Yellow Kei License Plate (y=18..25)
    c.fill_rect(4, 18, 43, 25, kuro[1])
    c.hline(5, 42, 18, kuro[3])             # glossy black panda belt highlight
    c.hline(5, 42, 25, kuro[0])
    c.vline(3, 17, 24, kuro[0])
    c.vline(43, 16, 24, kuro[0])

    # White upper rear quarter accent above wheel arch for cute kei panda cut
    c.fill_rect(40, 17, 42, 19, white[5])

    # Door seams & handles
    c.vline(27, 17, 24, kuro[0])
    c.vline(39, 17, 24, kuro[0])
    c.set(24, 19, steel[5])
    c.set(36, 19, steel[4])

    # Tiny Gold Police Badge (旭日章) + crisp white "POLICE" pixel dots on black door
    c.fill_rect(18, 20, 19, 21, yellow[5])
    c.set(18, 20, orange[4])
    for lx in (22, 24, 25, 29, 31, 33):
        c.set(lx, 22, white[6])

    # Cute Round/Oval Kei Headlight & Yellow Kei Plate on Nose (x=3..6)
    c.fill_rect(4, 16, 6, 18, white[6])
    c.set(6, 17, orange[4])
    c.fill_rect(3, 22, 4, 23, yellow[4])    # signature yellow kei-car front license plate!

    # Vertical Kei Tail-Light on Rear Pillar (x=42..43, y=14..18)
    c.vline(42, 14, 17, red[4])
    c.set(42, 14, red[5])
    c.set(42, 18, orange[4])

    # 6) Compact 7x7 Kei Wheels
    draw_side_wheel(c, 11, 24, 7, hub_color=steel[5])
    draw_side_wheel(c, 36, 24, 7, hub_color=steel[5])

    c.save("jp-j16-mini-patocar-sd")


# ---------------------------------------------------------------------------
# 4. jp-j16-ambulance-jp-sd (4x3 = 64x48, Class A, truck-side)
# Classic crisp white Japanese high-roof ambulance van with bold crimson
# horizontal stripe, roof lightbars and rear double doors. NO people.
# ---------------------------------------------------------------------------
def gen_ambulance_jp_sd() -> None:
    c = Canvas(64, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    yellow = P["yellow"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow + dark van chassis underbody
    c.fill_rect(6, 42, 61, 45, pave[0])
    c.hline(8, 59, 45, pave[1])
    c.fill_rect(9, 39, 55, 41, kuro[0])
    c.fill_rect(12, 41, 16, 42, kuro[1])
    c.fill_rect(44, 41, 48, 42, kuro[1])

    # 1) Class A High-Roof Top Plane (x=11..58, y=5..15, 11px deep molded white high-roof!)
    c.hline(13, 57, 5, cw[1])
    c.fill_rect(11, 6, 58, 14, white[5])
    c.fill_rect(12, 6, 44, 10, white[6])    # bright sunlit white roof crown
    c.fill_rect(51, 6, 58, 14, cw[4])       # right-rear high-roof shading
    # Molded high-roof longitudinal ribs
    c.hline(14, 56, 9, cw[4])
    c.hline(12, 57, 12, cw[3])
    c.hline(11, 58, 15, white[6])           # crisp 1px front high-roof eave edge
    c.vline(59, 6, 15, cw[2])

    # Integrated Front Brow Crimson Lightbar Pod (x=11..22, y=3..8)
    c.stroke_rect(11, 3, 22, 7, red[1])
    c.fill_rect(12, 4, 21, 6, red[4])
    c.fill_rect(13, 4, 15, 5, white[6])     # clear LED center/corner flasher
    c.set(17, 4, pink[5])
    c.set(20, 4, red[5])

    # Rooftop Medical Extractor Vent Dome (x=31..39, y=7..11) + Side Scene Lamps
    c.stroke_rect(31, 7, 39, 11, cw[2])
    c.fill_rect(32, 8, 38, 10, white[6])
    c.hline(33, 37, 9, cw[3])
    # Twin side scene floodlights along high-roof brow (x=28..30 and x=45..47, y=13..14)
    c.fill_rect(28, 13, 30, 14, cw[2])
    c.set(29, 13, white[6])
    c.fill_rect(45, 13, 47, 14, cw[2])
    c.set(46, 13, red[4])

    # Rear Crimson Rooftop Beacon Bar (x=51..58, y=3..7)
    c.stroke_rect(51, 3, 58, 7, red[1])
    c.fill_rect(52, 4, 57, 6, red[4])
    c.set(53, 4, white[6])
    c.set(55, 4, red[5])

    # 2) Sloped 3/4 Van Nose, Windshield & Medical Compartment Windows (y=12..25)
    # Angled 3/4 front windshield (x=5..12, y=12..24)
    for step, wx in enumerate(range(5, 12)):
        top_y = 19 - step
        c.vline(wx, top_y, 24, glass[2] if step % 2 == 0 else glass[4])
        c.set(wx, top_y, cw[1])
        if step in (2, 3):
            c.vline(wx, top_y + 1, 23, glass[6])

    # White van main side wall (x=4..59, y=16..38)
    c.fill_rect(4, 24, 58, 38, white[5])
    c.fill_rect(12, 16, 58, 25, white[5])
    c.fill_rect(5, 24, 15, 26, white[6])    # short sunlit van hood ledge
    c.vline(3, 24, 37, cw[1])

    # Front Cab Side Window (x=13..23, y=17..24) - unmanned
    c.stroke_rect(12, 16, 24, 24, kuro[1])
    c.fill_rect(13, 17, 23, 23, glass[1])
    c.hline(13, 17, 22, kuro[2])            # unmanned dashboard
    for d in range(4):
        c.set(15 + d, 22 - d, glass[5])
        c.set(16 + d, 22 - d, glass[6])
    # Black van mirror at x=11..13, y=21..24
    c.fill_rect(11, 21, 13, 24, kuro[1])
    c.set(11, 22, steel[5])

    # Sliding Side Door Window (x=27..38, y=16..24) & Rear Patient Window (x=41..53, y=16..24)
    # Authentic Japanese Himedic frosted lower medical privacy band!
    for wx1, wx2 in ((27, 38), (41, 53)):
        c.stroke_rect(wx1, 16, wx2, 24, kuro[1])
        c.fill_rect(wx1 + 1, 17, wx2 - 1, 20, glass[1])
        c.fill_rect(wx1 + 1, 21, wx2 - 1, 23, cw[4])      # frosted white medical privacy glass
        c.hline(wx1 + 1, wx2 - 1, 21, white[6])
        for d in range(3):
            c.set(wx1 + 3 + d, 19 - d, glass[5])

    # 3) Rear Double-Doors Corner Detail on Right End (x=55..60, y=6..38)
    # Slightly angled 3/4 rear double-door frame, twin hinges, rear window peek & bumper step
    c.fill_rect(55, 16, 59, 38, cw[4])
    c.vline(55, 16, 38, cw[2])              # rear corner pillar seam
    c.vline(57, 16, 37, cw[1])              # rear double-door center split seam!
    c.vline(59, 8, 37, cw[1])               # outer rear double-door outline
    # Rear double-door frosted glass panes (x=56 & x=58, y=17..23)
    c.vline(56, 17, 20, glass[2])
    c.vline(56, 21, 23, cw[5])
    c.vline(58, 17, 20, glass[1])
    c.vline(58, 21, 23, cw[3])
    # Heavy silver exterior double-door hinges & rear latch handle
    for hy in (18, 33):
        c.fill_rect(54, hy, 55, hy + 1, steel[4])
        c.fill_rect(58, hy, 59, hy + 1, steel[3])
    c.set(56, 25, kuro[1])                  # rear door handle
    # Rear high-mount brake light & vertical ruby tail light
    c.hline(56, 58, 15, red[4])
    c.vline(59, 26, 31, red[4])
    c.set(59, 26, red[5])
    # Rear diamond-plate step bumper jutting at x=57..60, y=37..39
    c.fill_rect(57, 37, 60, 39, steel[4])
    c.hline(57, 60, 37, steel[6])

    # 4) Bold Crimson Horizontal Ambulance Stripe & Fire/Medical Markings (y=26..29)
    c.fill_rect(4, 26, 59, 29, red[3])
    c.hline(5, 54, 26, red[4])              # vivid crimson top band
    c.hline(5, 54, 29, red[2])
    # Crisp white reflective pulse/accent line inside crimson stripe
    c.hline(14, 29, 28, white[6])
    c.set(30, 27, white[6])
    c.set(31, 26, white[6])
    c.set(32, 28, white[6])
    c.set(33, 29, white[6])
    c.set(34, 27, white[6])
    c.hline(35, 53, 28, white[6])

    # Medical Cross / Fire-Ambulance Emblem on white rear quarter + "救急 / FIRE DEPT" text dots
    c.fill_rect(46, 32, 48, 34, red[4])
    c.set(47, 31, red[4])
    c.set(47, 35, red[4])
    c.set(45, 33, red[4])
    c.set(49, 33, red[4])
    c.set(47, 33, white[6])
    for tx in (29, 31, 33, 35, 37):
        c.set(tx, 32, cw[1])                # crisp dark "東京消防庁" pixel lettering

    # Lower white body shading, sliding door seams, handles & side step
    c.vline(25, 16, 37, cw[2])              # cab door rear seam
    c.vline(26, 25, 37, cw[3])              # sliding door front seam
    c.vline(39, 25, 37, cw[2])              # sliding door rear seam
    c.hline(39, 54, 25, cw[1])              # sliding door guide track
    c.hline(21, 22, 26, kuro[1])            # cab door handle
    c.hline(28, 29, 26, kuro[1])            # sliding door handle
    c.hline(5, 56, 36, cw[4])
    c.hline(5, 56, 37, cw[3])
    c.hline(4, 56, 38, cw[1])               # lower sill outline
    c.hline(26, 39, 39, steel[5])           # silver ambulance boarding step

    # Front Nose Headlight, Red Bumper Strobe & White Bumper (x=3..8, y=26..38)
    c.fill_rect(4, 26, 7, 29, white[6])     # large multi-reflector headlight
    c.set(7, 28, orange[4])
    c.set(4, 27, glass[5])
    c.fill_rect(4, 31, 5, 33, steel[3])     # front siren grille peek
    c.set(4, 35, red[4])                    # front bumper red flasher
    c.fill_rect(3, 34, 8, 38, white[5])
    c.hline(3, 7, 34, white[6])

    # 5) Sturdy 11x11 Ambulance Wheels
    draw_side_wheel(c, 15, 38, 11, hub_color=steel[5])
    draw_side_wheel(c, 47, 38, 11, hub_color=steel[5])

    c.save("jp-j16-ambulance-jp-sd")


# ---------------------------------------------------------------------------
# 5. jp-j16-ambulance-jp-ns (3x3 = 48x48, Class A, truck-nose)
# White Japanese municipal emergency ambulance front-3/4 nose view with red
# stripe, siren grilles and crimson roof beacons. NO people.
# ---------------------------------------------------------------------------
def gen_ambulance_jp_ns() -> None:
    c = Canvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    pave = P["pavement"]

    # Bottom-right drop shadow (orthographic vertical high-roof van x=6..41)
    c.fill_rect(8, 43, 44, 46, pave[0])
    c.fill_rect(42, 10, 43, 45, pave[0])

    # 1) Class A Molded White High-Roof Top Plane (x=7..40, y=3..18, 16px deep!)
    c.hline(9, 38, 3, cw[1])
    c.stroke_rect(7, 4, 40, 18, cw[1])
    c.fill_rect(8, 5, 39, 17, white[5])
    c.fill_rect(8, 5, 29, 14, white[6])     # warm top-left sunlit high-roof
    c.fill_rect(35, 5, 39, 17, cw[4])       # right bevel shade
    # Longitudinal ambulance roof ribs
    for rx in (13, 20, 27, 34):
        c.vline(rx, 6, 13, cw[4] if rx < 30 else cw[3])

    # Rear crimson roof beacons peeking along back edge (x=9..15 and x=32..38, y=3..5)
    c.fill_rect(9, 3, 15, 5, red[3])
    c.hline(10, 14, 3, red[1])
    c.set(11, 4, red[5])
    c.fill_rect(32, 3, 38, 5, red[3])
    c.hline(33, 37, 3, red[1])
    c.set(35, 4, red[5])

    # Central Rooftop Medical HVAC / Exhaust Vent Pod (x=17..30, y=7..11)
    c.stroke_rect(17, 7, 30, 11, cw[2])
    c.fill_rect(18, 8, 29, 10, cw[5])
    c.hline(18, 28, 8, white[6])
    c.fill_rect(20, 9, 22, 10, steel[2])
    c.fill_rect(25, 9, 27, 10, steel[2])
    c.hline(18, 30, 12, cw[3])              # pod cast shadow

    # Prominent Integrated Front Brow Crimson Emergency Lightbar (x=8..39, y=14..18)
    c.stroke_rect(8, 14, 39, 18, red[1])
    c.fill_rect(9, 15, 38, 17, red[3])
    # Left & right bright crimson strobe wings
    c.fill_rect(9, 15, 18, 16, red[4])
    c.fill_rect(29, 15, 38, 16, red[4])
    c.set(11, 15, white[6])
    c.set(13, 15, pink[5])
    c.set(35, 15, white[6])
    c.set(33, 15, red[5])
    # Center clear white LED flasher pod + gold fire star emblem
    c.fill_rect(20, 15, 27, 17, white[5])
    c.fill_rect(21, 15, 26, 16, white[6])
    c.fill_rect(23, 15, 24, 16, yellow[5])  # golden fire-ambulance star in brow

    # 2) Wide Panoramic Van Windshield (x=7..40, y=19..27, 9px tall)
    c.vline(6, 6, 41, cw[1])                # strict vertical left wall (NO trapezoid!)
    c.vline(41, 6, 41, kuro[1])             # strict vertical right wall
    c.vline(7, 19, 27, white[6])            # left white A-pillar
    c.vline(40, 19, 27, cw[3])              # right white A-pillar
    c.stroke_rect(8, 19, 39, 27, kuro[1])
    c.fill_rect(9, 20, 38, 26, glass[1])
    c.fill_rect(10, 20, 37, 23, glass[2])
    # Unmanned cab dashboard & medical dispatch terminal dot (ZERO people!)
    c.fill_rect(10, 25, 37, 26, kuro[1])
    c.fill_rect(22, 24, 25, 25, kuro[2])
    c.set(23, 24, glass[6])
    # Sweeping diagonal sky reflection bands
    for d in range(6):
        c.set(11 + d, 26 - d, glass[5])
        c.set(12 + d, 26 - d, glass[6])
        c.set(23 + d, 26 - d, glass[4])
        c.set(24 + d, 26 - d, glass[5])
    # Twin black wipers
    c.hline(11, 20, 27, kuro[0])
    c.hline(26, 35, 27, kuro[0])

    # Tall Van Side Mirrors at x=3..5 and x=42..44, y=22..26
    c.fill_rect(3, 22, 5, 26, kuro[1])
    c.vline(3, 22, 25, white[6])
    c.set(5, 24, kuro[1])
    c.fill_rect(42, 22, 44, 26, kuro[0])
    c.vline(43, 22, 25, cw[4])

    # 3) Sloped 3/4 Van Nose Top & Bold Crimson Horizontal Stripe (x=7..40, y=28..33)
    c.fill_rect(7, 28, 40, 30, white[5])
    c.fill_rect(8, 28, 32, 29, white[6])    # sunlit white hood ledge
    c.fill_rect(35, 28, 40, 30, cw[4])
    # Bold crimson horizontal emergency stripe across nose (y=31..33)
    c.fill_rect(7, 31, 40, 33, red[3])
    c.hline(8, 35, 31, red[4])
    c.hline(8, 39, 33, red[2])
    # Crisp white reflective center badge + gold fire emblem on nose stripe
    c.fill_rect(21, 31, 26, 33, white[6])
    c.fill_rect(23, 31, 24, 32, red[4])
    c.set(23, 32, yellow[5])

    # 4) Multi-Reflector Headlights, Twin Siren Speaker Grilles & White Bumper (y=34..42)
    c.fill_rect(7, 34, 40, 41, white[5])
    c.fill_rect(35, 34, 40, 41, cw[3])
    # Large headlights (left x=8..14, right x=33..39, y=34..37)
    for hx1, hx2, amb_x in ((8, 14, 8), (33, 39, 39)):
        c.stroke_rect(hx1, 34, hx2, 37, kuro[1])
        c.fill_rect(hx1 + 1, 35, hx2 - 1, 36, white[6])
        c.set(amb_x, 35, orange[4])
        c.set(amb_x, 36, orange[5])

    # Iconic Twin Siren Louver Grilles between headlights (x=16..21 and x=26..31, y=34..37)
    for gx1, gx2 in ((16, 21), (26, 31)):
        c.stroke_rect(gx1, 34, gx2, 37, steel[2])
        c.hline(gx1 + 1, gx2 - 1, 35, steel[5])
        c.hline(gx1 + 1, gx2 - 1, 36, kuro[1])
    # Center white pillar between siren grilles
    c.fill_rect(22, 34, 25, 37, white[6])

    # Heavy White Front Bumper with Recessed Red Emergency Flashers & Green/White Plate (y=38..42)
    c.hline(7, 36, 38, white[6])            # crisp upper bumper edge
    # Recessed red bumper strobe lamps (x=10..12 and x=35..37, y=39..40)
    c.fill_rect(10, 39, 12, 40, red[4])
    c.set(11, 39, white[6])
    c.fill_rect(35, 39, 37, 40, red[4])
    c.set(36, 39, red[5])
    # Lower dark air-dam slot & license plate (x=20..27, y=39..41)
    c.fill_rect(14, 40, 33, 41, kuro[1])
    c.hline(8, 39, 42, cw[1])
    c.fill_rect(20, 39, 27, 41, white[6])
    c.set(22, 40, green[3])
    c.set(24, 40, green[2])
    c.set(25, 40, green[2])

    # 5) Sturdy Van Front Tires (x=8..13 and x=34..39, y=42..45)
    for tx in (8, 34):
        c.fill_rect(tx, 42, tx + 5, 45, kuro[0])
        c.fill_rect(tx + 1, 42, tx + 3, 44, kuro[2])
        c.vline(tx + 2, 43, 45, kuro[1])

    c.save("jp-j16-ambulance-jp-ns")


# ---------------------------------------------------------------------------
# 6. jp-j16-firetruck-jp-sd (5x3 = 80x48, Class A, truck-side)
# Bright crimson Japanese neighborhood pumper fire truck with chrome front
# bumper, rolled hoses, ladder rack and flashing red roof beacons. NO people.
# ---------------------------------------------------------------------------
def gen_firetruck_jp_sd() -> None:
    c = Canvas(80, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    maple = P["maple"]
    pink = P["pink"]
    cream = P["cream"]
    yellow = P["yellow"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow + heavy pumper truck chassis
    c.fill_rect(6, 42, 77, 45, pave[0])
    c.hline(8, 75, 45, pave[1])
    c.fill_rect(10, 39, 71, 41, kuro[0])
    # Under-chassis drivetrain & far-side tire bottoms
    c.fill_rect(29, 39, 46, 41, kuro[1])
    c.hline(31, 44, 39, steel[2])
    c.fill_rect(15, 41, 19, 42, kuro[1])
    c.fill_rect(57, 41, 61, 42, kuro[1])

    # ================= LEFT: DOUBLE-CAB FIRE CREW CABIN (x=4..35, y=3..38) =================
    # 1) Class A 3/4 Crimson Crew-Cab Roof Top Plane (x=10..34, y=6..14, 9px deep!)
    c.hline(12, 34, 6, maple[1])
    c.fill_rect(10, 7, 34, 13, red[3])
    c.fill_rect(11, 7, 29, 10, red[4])      # sunlit fire-engine crimson top plane
    c.hline(12, 26, 7, red[5])
    c.hline(10, 34, 14, red[5])             # crisp 1px front roof-rail highlight
    c.vline(35, 6, 38, maple[0])            # crisp cab/pumper separation gap
    # Crisp white rooftop unit call-sign stencil ("品川1") on 3/4 cab roof
    c.fill_rect(26, 9, 31, 11, white[6])
    c.set(28, 10, red[3])
    c.set(30, 10, red[3])

    # Flashing Twin-Dome Red Roof Lightbar & Chrome Siren Bell (x=12..24, y=3..8)
    c.fill_rect(13, 7, 23, 8, steel[4])     # silver mounting rack
    c.stroke_rect(12, 3, 23, 7, red[0])
    c.fill_rect(13, 4, 22, 6, red[4])
    c.set(14, 4, white[6])                  # left flasher glint
    c.set(15, 4, pink[5])
    c.set(21, 4, white[6])                  # right flasher glint
    c.set(20, 4, red[5])
    # Gleaming chrome siren horn centered in bar
    c.fill_rect(17, 4, 18, 6, steel[6])
    c.set(18, 5, steel[3])

    # 2) Flat-Nose Truck 3/4 Windshield (x=6..11, y=11..23) & Crew-Cab Side Windows (x=12..33, y=15..23)
    for step, wx in enumerate(range(6, 11)):
        top_y = 16 - step
        c.vline(wx, top_y, 23, glass[2] if step % 2 == 0 else glass[4])
        c.set(wx, top_y, maple[1])
        if step == 2:
            c.vline(wx, top_y + 1, 22, glass[6])

    c.stroke_rect(11, 15, 33, 23, kuro[1])
    c.fill_rect(12, 16, 21, 22, glass[1])   # front cab window
    c.fill_rect(24, 16, 32, 22, glass[1])   # rear crew-cab window
    c.fill_rect(22, 15, 23, 23, kuro[1])    # crew-cab B-pillar
    c.vline(34, 14, 24, red[3])
    # Unmanned interior dash & steering wheel top hint (ZERO people!)
    c.hline(12, 16, 21, kuro[2])
    c.set(14, 20, kuro[3])
    for d in range(4):
        c.set(14 + d, 21 - d, glass[5])
        c.set(15 + d, 21 - d, glass[6])
        c.set(26 + d, 21 - d, glass[4])

    # Heavy black vertical truck mirror arm on front nose (x=4..6, y=15..22)
    c.hline(5, 7, 15, kuro[1])
    c.fill_rect(4, 16, 5, 21, kuro[1])
    c.vline(4, 17, 20, steel[5])

    # 3) Crimson Double-Cab Doors, Gold Fire Emblem & Protruding Chrome Front Bumper (y=24..38)
    c.fill_rect(6, 24, 34, 37, red[3])
    c.hline(6, 34, 24, red[5])              # sunlit beltline highlight
    c.fill_rect(6, 25, 33, 27, red[4])
    c.hline(6, 34, 37, maple[1])
    c.vline(5, 23, 33, maple[1])
    # Door seams, silver vertical grab rails & door latches
    c.vline(22, 24, 36, maple[1])
    c.vline(33, 15, 36, maple[1])
    c.vline(21, 24, 29, steel[5])
    c.vline(32, 24, 29, steel[5])
    c.hline(19, 20, 26, steel[6])
    c.hline(29, 30, 26, steel[6])
    # Gold Japanese Fire Emblem (消防章) + crisp white "東京消防庁" stripe
    c.fill_rect(14, 28, 16, 30, yellow[4])
    c.set(15, 29, yellow[5])
    c.hline(24, 31, 29, white[6])
    # Front headlight & amber corner lamp (x=5..8, y=27..31)
    c.fill_rect(5, 27, 8, 30, white[6])
    c.set(8, 29, orange[4])
    c.set(6, 32, red[5])                    # nose strobe
    # Gleaming Protruding Chrome Front Bumper (x=3..10, y=34..38)
    c.stroke_rect(3, 34, 10, 38, steel[2])
    c.fill_rect(4, 35, 9, 37, steel[5])
    c.hline(4, 9, 35, white[6])             # mirror-bright chrome top highlight!
    c.set(5, 36, red[4])                    # front bumper warning flasher
    # Cab boarding step
    c.fill_rect(12, 36, 15, 37, steel[5])

    # ================= RIGHT: PUMPER BODY, LADDER RACK & ROLLED HOSES (x=36..76, y=3..38) =================
    # 4) Class A 3/4 Diamond-Plate Top Deck & Silver Aluminum Extension Ladder Rack (x=36..75, y=4..14)
    c.stroke_rect(36, 6, 75, 14, maple[1])
    c.fill_rect(37, 7, 74, 13, steel[3])    # brushed steel / diamond-plate top deck (8px deep!)
    for dx in range(38, 74, 3):
        c.set(dx, 9, steel[4])
        c.set(dx + 1, 11, steel[2])
    c.hline(36, 75, 14, red[5])             # crimson upper body cornice highlight

    # Long Two-Rail Silver Aluminum Extension Ladder on Roof Rack (x=37..76, y=4..10)
    # Cast shadow of ladder onto 3/4 top deck
    c.hline(38, 74, 11, kuro[1])
    # Far ladder rail (y=4..5) & Near ladder rail (y=9..10) + crisp rungs every 4px!
    c.hline(37, 75, 4, steel[6])
    c.hline(37, 75, 5, steel[4])
    for lx in range(39, 74, 4):
        c.vline(lx, 5, 9, steel[5])
        c.vline(lx + 1, 5, 9, steel[2])
    c.hline(37, 75, 9, white[6])            # bright sunlit near ladder rail
    c.hline(37, 75, 10, steel[4])
    # Rear Flashing Red Roof Beacon behind ladder (x=70..74, y=2..6)
    c.stroke_rect(70, 2, 74, 6, red[0])
    c.fill_rect(71, 3, 73, 5, red[4])
    c.set(71, 3, white[6])

    # 5) Crimson Pumper Compartments: Pump Control Gauges, Silver Shutter & Rolled Hoses (y=15..37)
    c.fill_rect(36, 15, 75, 37, red[3])
    c.fill_rect(36, 15, 74, 16, red[4])
    c.vline(75, 14, 37, maple[0])
    c.hline(36, 75, 37, steel[3])

    # Compartment 1 (x=38..50, y=17..33): Mechanical Water-Pump Control Panel, Gauges & Valves
    c.stroke_rect(38, 17, 50, 33, kuro[0])
    c.fill_rect(39, 18, 49, 32, kuro[1])
    c.fill_rect(39, 18, 49, 23, steel[2])   # upper instrument panel
    # Crisp white circular pressure gauges
    for gx in (40, 44, 47):
        c.fill_rect(gx, 19, gx + 1, 20, white[6])
        c.set(gx + 1, 20, red[4])
    # Chrome throttle lever, discharge valves & heavy black suction intake cap
    c.hline(40, 48, 22, steel[5])
    c.fill_rect(40, 25, 44, 29, steel[4])   # main chrome water intake coupling
    c.fill_rect(41, 26, 43, 28, steel[6])
    c.set(42, 27, kuro[2])
    c.fill_rect(46, 25, 48, 27, red[4])     # red valve wheel
    c.fill_rect(46, 29, 48, 31, yellow[4])  # brass drain valve

    # Black corrugated suction hose strapped horizontally below/above bays (x=38..62, y=34..35)
    c.hline(38, 63, 34, kuro[2])
    c.hline(38, 63, 35, kuro[0])
    for sx in range(39, 63, 2):
        c.set(sx, 34, steel[4])

    # Compartment 2 (x=52..62, y=17..32): Brushed Aluminum Roll-Up Equipment Shutter
    c.stroke_rect(52, 17, 62, 32, steel[2])
    for sy in range(18, 31, 2):
        c.hline(53, 61, sy, steel[5] if sy < 24 else steel[4])
        c.hline(53, 61, sy + 1, steel[3])
    c.hline(54, 60, 30, yellow[4])          # pull-bar latch

    # Compartment 3 (x=64..73, y=17..33): Coiled Cream Canvas Fire Hoses & Brass Nozzles!
    c.stroke_rect(64, 17, 73, 33, kuro[0])
    c.fill_rect(65, 18, 72, 32, kuro[1])
    # Upper & lower rolled canvas fire hose coils viewed cleanly in bay
    for hy in (19, 26):
        c.fill_rect(65, hy, 70, hy + 5, cream[4])
        c.stroke_rect(65, hy, 70, hy + 5, cream[2])
        c.fill_rect(66, hy + 1, 69, hy + 4, cream[6])
        c.fill_rect(67, hy + 2, 68, hy + 3, cream[2])  # spiral coil center
        c.fill_rect(71, hy + 2, 72, hy + 3, yellow[4]) # gleaming brass coupling!

    # Diamond-plate silver lower running boards & rear tail-lamp cluster
    c.hline(25, 51, 37, steel[5])
    c.hline(66, 75, 37, steel[5])
    c.fill_rect(74, 27, 75, 32, red[4])
    c.set(75, 27, red[5])
    c.set(75, 30, orange[4])
    # Rear silver grab ladder / step on back corner
    c.vline(76, 16, 36, steel[4])
    c.fill_rect(75, 36, 77, 38, steel[5])

    # 6) Heavy 11x11 Fire-Truck Wheels with Crimson/Silver Heavy Hubs
    draw_side_wheel(c, 18, 38, 11, hub_color=red[3])
    draw_side_wheel(c, 59, 38, 11, hub_color=red[3])

    c.save("jp-j16-firetruck-jp-sd")


# ---------------------------------------------------------------------------
# 7. jp-j16-firetruck-mini (4x2 = 64x32, Class B, truck-side)
# Compact narrow-alley Japanese town volunteer fire-brigade red kei-truck
# carrying portable water pump and coiled hoses. NO people.
# ---------------------------------------------------------------------------
def gen_firetruck_mini() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    maple = P["maple"]
    pink = P["pink"]
    cream = P["cream"]
    yellow = P["yellow"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow + compact kei-truck underframe & spare tire hint
    c.fill_rect(5, 28, 60, 30, pave[0])
    c.hline(7, 58, 30, pave[1])
    c.fill_rect(8, 24, 54, 26, kuro[0])
    c.fill_rect(27, 24, 37, 26, kuro[1])    # center drive shaft & fuel tank
    c.hline(29, 35, 25, steel[3])
    c.fill_rect(51, 24, 56, 26, kuro[2])    # under-bed spare wheel

    # ================= LEFT: FLAT-NOSE RED KEI-TRUCK CAB (x=4..25, y=2..25) =================
    # Rooftop Red Rotary Beacon + Small Chrome Siren Horn (x=13..21, y=2..6)
    c.fill_rect(13, 5, 21, 6, steel[4])
    c.fill_rect(14, 2, 18, 5, red[3])
    c.fill_rect(15, 3, 17, 4, red[4])
    c.set(15, 2, white[6])
    c.set(16, 3, pink[5])
    # Mini chrome bell/horn beside beacon
    c.fill_rect(19, 3, 21, 4, steel[6])

    # 3/4 Crimson Kei-Truck Cab Roof Top Plane (x=10..24, y=6..10, 5px deep!)
    c.hline(11, 24, 6, maple[1])
    c.fill_rect(10, 7, 24, 9, red[4])
    c.hline(11, 22, 7, red[5])
    c.hline(10, 24, 10, red[5])             # crisp 1px front roof rail
    c.vline(25, 6, 24, maple[0])

    # Upright Kei-Truck 3/4 Windshield (x=5..10, y=8..16) & Door Window (x=11..23, y=11..16)
    for step, wx in enumerate(range(5, 10)):
        top_y = 12 - step
        c.vline(wx, top_y, 16, glass[3] if step != 2 else glass[6])
        c.set(wx, top_y, maple[1])

    c.stroke_rect(10, 11, 23, 16, kuro[1])
    c.fill_rect(11, 12, 22, 15, glass[1])
    c.hline(11, 15, 15, kuro[2])            # unmanned cab dash (ZERO people!)
    for d in range(4):
        c.set(14 + d, 15 - d, glass[5])
        c.set(15 + d, 15 - d, glass[6])
    # Black kei side mirror
    c.fill_rect(9, 14, 11, 16, kuro[1])
    c.set(9, 14, steel[5])

    # Red Kei Cab Door, Gold Volunteer-Brigade Crest (消防団) & Yellow Kei Plate (y=17..24)
    c.fill_rect(4, 17, 24, 24, red[3])
    c.hline(5, 24, 17, red[5])
    c.fill_rect(5, 18, 23, 19, red[4])
    c.hline(5, 24, 24, maple[1])
    c.vline(4, 16, 23, maple[1])
    c.set(21, 18, steel[5])                 # door handle
    # Gold volunteer emblem + white door stripe
    c.fill_rect(15, 19, 16, 20, yellow[5])
    c.hline(12, 22, 21, white[6])
    # Round kei headlight & yellow kei license plate at nose (x=4..6)
    c.fill_rect(4, 17, 6, 19, white[6])
    c.set(6, 18, orange[4])
    c.fill_rect(3, 22, 4, 23, yellow[4])    # signature yellow kei license plate!

    # ================= RIGHT: OPEN BED WITH PORTABLE PUMP & COILED HOSES (x=26..59, y=5..24) =================
    # Silver Roll-Bar / Hose Frame & Spotlight behind Cab (x=26..29, y=5..18)
    c.vline(26, 5, 18, steel[5])
    c.vline(27, 5, 18, steel[3])
    c.hline(26, 30, 5, white[6])
    c.fill_rect(28, 6, 29, 8, cw[5])        # rear work floodlight

    # Back drop-side bed rail visible behind cargo for 3/4 open-bed depth (x=28..58, y=14..15)
    c.hline(28, 58, 14, maple[2])
    c.hline(28, 58, 15, red[2])

    # Cargo 1: Portable Gasoline Fire Water-Pump Unit in center of bed (x=30..43, y=9..18)
    # Tubular silver protective carry cage around pump
    c.stroke_rect(30, 9, 43, 18, steel[4])
    c.hline(30, 43, 9, steel[6])
    # Red 3/4 pump engine cowling + silver cylinder head & gauge
    c.fill_rect(32, 10, 39, 13, red[4])     # 4px 3/4 engine top cover
    c.hline(32, 38, 10, red[5])
    c.fill_rect(32, 14, 39, 17, red[3])
    c.fill_rect(40, 11, 42, 16, steel[5])   # silver water impeller & discharge manifold
    c.set(41, 12, white[6])                 # round pressure gauge
    c.set(34, 15, kuro[1])                  # recoil starter housing
    c.set(35, 15, yellow[4])

    # Cargo 2: Coiled White/Cream Canvas Fire Hoses & Brass Couplings on right of bed (x=45..57, y=9..18)
    # Two upright circular hose coils side-by-side with 3/4 thickness
    for hx in (45, 51):
        c.fill_rect(hx, 10, hx + 5, 17, cream[4])
        c.stroke_rect(hx, 10, hx + 5, 17, cream[2])
        c.fill_rect(hx + 1, 10, hx + 4, 15, cream[6])   # sunlit top/front of canvas coil
        c.fill_rect(hx + 2, 12, hx + 3, 14, cream[2])   # inner coil spiral
        c.fill_rect(hx + 2, 9, hx + 4, 10, yellow[4])   # gleaming brass hose nozzle on top!

    # Near Drop-Side Red Kei-Truck Bed Wall (x=26..59, y=18..23)
    c.fill_rect(26, 18, 59, 23, red[3])
    c.hline(26, 59, 18, white[6])           # crisp white/silver protective top bed lip
    c.hline(26, 58, 19, red[5])
    c.hline(26, 59, 21, red[4])             # stamped horizontal kei bed rib
    c.hline(26, 59, 23, maple[1])
    c.vline(59, 15, 23, maple[0])
    # Drop-side vertical latches & rear tail light
    for lx in (28, 42, 57):
        c.vline(lx, 19, 22, steel[5])
    c.fill_rect(58, 22, 59, 23, red[5])     # tail lamp
    c.set(57, 22, orange[4])

    # Compact 8x8 Kei-Truck Wheels
    draw_side_wheel(c, 13, 24, 8, hub_color=steel[5])
    draw_side_wheel(c, 47, 24, 8, hub_color=steel[5])

    c.save("jp-j16-firetruck-mini")


# ---------------------------------------------------------------------------
# 8. jp-j16-postvan-red-sd (4x2 = 64x32, Class B, car-side)
# Bright red Japanese Japan Post mail-delivery kei-van marked with crisp white
# postal stripe and roof rack. NO people.
# ---------------------------------------------------------------------------
def gen_postvan_red_sd() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    maple = P["maple"]
    yellow = P["yellow"]
    orange = P["orange"]
    pave = P["pavement"]

    # Ground contact shadow + dark kei-van underbody
    c.fill_rect(6, 28, 59, 30, pave[0])
    c.hline(8, 57, 30, pave[1])
    c.fill_rect(9, 25, 53, 27, kuro[0])
    c.fill_rect(11, 27, 15, 28, kuro[1])
    c.fill_rect(44, 27, 48, 28, kuro[1])

    # 1) High-Roof 3/4 Crimson Top Plane (x=13..55, y=4..10, 7px deep!) + Silver Roof Cargo Rack
    c.hline(15, 54, 4, maple[1])
    c.fill_rect(13, 5, 55, 9, red[3])
    c.fill_rect(14, 5, 44, 7, red[4])       # sunlit postal-red 3/4 roof plane
    c.hline(13, 55, 10, red[5])             # crisp 1px front roof rail highlight
    c.vline(56, 5, 10, maple[1])

    # Brushed Aluminum Roof Cargo Basket/Rack mounted over 3/4 roof (x=18..53, y=2..8)
    # Mounting feet + cast shadow on red roof
    for fx in (20, 35, 50):
        c.vline(fx, 3, 8, kuro[1])
        c.set(fx + 1, 8, maple[1])
    # Far rack rail (y=2..3), crossbars, and near bright silver rack rail (y=6..7)
    c.hline(18, 53, 2, steel[5])
    c.hline(18, 53, 3, steel[3])
    for rx in range(22, 52, 6):
        c.vline(rx, 3, 6, steel[4])
    c.hline(18, 53, 6, white[6])
    c.hline(18, 53, 7, steel[4])
    c.vline(18, 2, 7, steel[5])
    c.vline(53, 2, 7, steel[3])

    # 2) Boxy Kei-Van Snub Nose, 3/4 Windshield & Tinted Side Windows (y=8..17)
    # Steep 3/4 front windshield (x=7..13, y=8..16)
    for step, wx in enumerate(range(7, 13)):
        top_y = 13 - step
        c.vline(wx, top_y, 16, glass[2] if step % 2 == 0 else glass[4])
        c.set(wx, top_y, maple[1])
        if step in (2, 3):
            c.vline(wx, top_y + 1, 15, glass[6])

    # Windows along side: cab door (x=14..24), sliding door (x=27..39), mail bay (x=42..53)
    c.stroke_rect(13, 11, 55, 17, kuro[1])
    c.fill_rect(14, 12, 24, 16, glass[1])   # front cab window (ZERO people!)
    c.hline(14, 18, 15, kuro[2])            # unmanned dashboard
    c.fill_rect(25, 11, 26, 17, red[3])     # red B-pillar
    c.fill_rect(27, 12, 39, 16, glass[0])   # tinted sliding-door window
    c.fill_rect(40, 11, 41, 17, red[3])     # red C-pillar
    c.fill_rect(42, 12, 54, 16, glass[0])   # rear parcel bay window with inner protective bars!
    c.hline(43, 53, 14, steel[4])           # inner mail-van window guard bar
    c.hline(43, 53, 16, steel[3])
    c.vline(55, 10, 17, red[3])
    c.vline(56, 11, 25, maple[0])           # vertical boxy kei-van tailgate edge

    # Crisp diagonal glass highlights
    for d in range(4):
        c.set(16 + d, 15 - d, glass[5])
        c.set(17 + d, 15 - d, glass[6])
        c.set(30 + d, 15 - d, glass[4])
        c.set(45 + d, 15 - d, glass[3])
    # Black folding door mirror
    c.fill_rect(12, 14, 14, 17, kuro[1])
    c.set(12, 15, steel[5])

    # 3) Glossy Japan Post Red Body, Crisp White Postal Stripe & Iconic '〒' Mark (y=15..25)
    # Short snub-nose 3/4 hood ledge (x=5..9, y=15..17)
    c.fill_rect(5, 15, 9, 17, red[5])
    c.set(5, 15, maple[1])

    # Main lower van panels (x=5..56, y=18..25)
    c.fill_rect(5, 18, 55, 25, red[3])
    c.hline(6, 54, 18, red[4])
    c.hline(5, 55, 25, maple[1])
    c.vline(4, 16, 24, maple[1])

    # Crisp White Horizontal Postal Stripe (y=19..20) + Authentic White '〒' Postal Symbol!
    c.hline(9, 30, 19, white[6])
    c.hline(9, 30, 20, cw[4])
    c.hline(39, 54, 19, white[6])
    c.hline(39, 54, 20, cw[4])

    # Iconic Japan Post '〒' emblem cleanly rendered on the red sliding-door center (x=32..36, y=18..22)
    c.hline(32, 36, 18, white[6])           # top horizontal bar of 〒
    c.hline(32, 36, 20, white[6])           # second horizontal bar of 〒
    c.vline(34, 20, 23, white[6])           # center vertical stem of 〒

    # Door seams, sliding door track & black handles
    c.vline(25, 18, 24, maple[1])
    c.vline(40, 18, 24, maple[1])
    c.hline(40, 54, 18, maple[0])           # sliding door rail
    c.set(22, 19, kuro[1])
    c.set(28, 19, kuro[1])

    # Front kei-van headlight, dark grille & black/yellow commercial kei plate (x=4..8)
    c.fill_rect(5, 16, 7, 18, white[6])
    c.set(7, 17, orange[4])
    c.fill_rect(4, 20, 6, 22, kuro[1])
    c.fill_rect(4, 23, 5, 24, yellow[4])    # commercial kei number plate!

    # Rear vertical tail light on tailgate pillar (x=55..56, y=14..18)
    c.vline(55, 14, 17, red[5])
    c.set(55, 18, orange[4])

    # 4) Tidy 8x8 Kei-Van Wheels
    draw_side_wheel(c, 13, 24, 8, hub_color=steel[5])
    draw_side_wheel(c, 46, 24, 8, hub_color=steel[5])

    c.save("jp-j16-postvan-red-sd")


# ---------------------------------------------------------------------------
# 9. jp-j16-roadpatrol-yl (4x2 = 64x32, Class B, car-side)
# Bright yellow-and-white Japanese highway and municipal road-patrol SUV
# equipped with roof amber LED arrow board. NO people.
# ---------------------------------------------------------------------------
def gen_roadpatrol_yl() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    blue = P["blue"]
    pave = P["pavement"]

    # Ground contact shadow + high-clearance 4WD SUV chassis
    c.fill_rect(6, 28, 61, 30, pave[0])
    c.hline(8, 59, 30, pave[1])
    c.fill_rect(9, 25, 54, 26, kuro[0])
    c.hline(22, 40, 26, steel[3])           # SUV alloy side running-board step!
    c.fill_rect(11, 27, 15, 28, kuro[1])
    c.fill_rect(44, 27, 48, 28, kuro[1])

    # 1) Rooftop Amber/Yellow Beacon Bar & Raised Highway LED Arrow Board (y=1..8)
    # Front amber/yellow rotary lightbar (x=20..27, y=3..6)
    c.fill_rect(21, 6, 26, 7, steel[4])
    c.stroke_rect(20, 3, 27, 6, orange[1])
    c.fill_rect(21, 4, 26, 5, yellow[4])
    c.set(22, 4, white[6])
    c.set(25, 4, yellow[5])

    # Raised Highway LED Arrow Matrix Board (x=31..48, y=1..7)
    # Silver roof support struts
    c.vline(33, 5, 8, steel[4])
    c.vline(46, 5, 8, steel[3])
    # Dark 3/4 matrix housing (top bezel y=1, glowing LED panel y=2..5, frame y=6)
    c.stroke_rect(31, 1, 48, 6, kuro[0])
    c.hline(32, 47, 1, kuro[3])             # 3/4 top housing highlight
    c.fill_rect(32, 2, 47, 5, kuro[1])
    # Crisp glowing amber/yellow LED directional chevrons ("> > >") inside board!
    for ax in (34, 39, 44):
        c.set(ax, 2, orange[4])
        c.set(ax + 1, 3, yellow[5])
        c.set(ax + 2, 3, white[6])
        c.set(ax + 1, 4, yellow[5])
        c.set(ax, 5, orange[4])

    # 2) 3/4 Bright Highway-Yellow SUV Roof Top Plane (x=18..54, y=6..11, 6px deep!)
    c.hline(19, 53, 6, yellow[1])
    c.fill_rect(18, 7, 54, 10, yellow[4])
    c.fill_rect(19, 7, 42, 8, yellow[5])    # sunlit yellow roof top
    c.hline(20, 52, 9, yellow[3])
    c.hline(18, 54, 11, yellow[5])          # crisp 1px front roof-rail edge
    c.vline(55, 7, 16, yellow[1])

    # 3) Rugged SUV 3/4 Windshield (x=13..18, y=7..16) & 3 Tinted Side Windows (x=19..53, y=12..16)
    for step, wx in enumerate(range(13, 18)):
        top_y = 12 - step
        c.vline(wx, top_y, 16, glass[2] if step % 2 == 0 else glass[4])
        c.set(wx, top_y, yellow[1])
        if step == 2:
            c.vline(wx, top_y + 1, 15, glass[6])

    c.stroke_rect(18, 12, 54, 16, kuro[1])
    c.fill_rect(19, 12, 29, 16, glass[1])   # front SUV door glass
    c.fill_rect(32, 12, 42, 16, glass[0])   # rear passenger glass
    c.fill_rect(45, 12, 53, 16, glass[0])   # cargo quarter glass
    c.fill_rect(30, 12, 31, 16, kuro[1])    # B-pillar
    c.fill_rect(43, 12, 44, 16, yellow[4])  # yellow SUV C-pillar!
    c.vline(54, 11, 16, yellow[4])
    # Unmanned SUV dash (ZERO people!)
    c.hline(19, 22, 15, kuro[2])
    for d in range(4):
        c.set(21 + d, 15 - d, glass[5])
        c.set(22 + d, 15 - d, glass[6])
        c.set(34 + d, 15 - d, glass[4])
        c.set(47 + d, 15 - d, glass[3])
    # Yellow/black SUV wing mirror
    c.fill_rect(17, 15, 19, 17, kuro[1])
    c.set(17, 15, yellow[5])

    # 4) 3/4 Sculpted Bright Yellow SUV Hood Top Plane (x=5..15, y=13..17, 5px deep!)
    c.hline(6, 14, 13, yellow[1])
    c.fill_rect(5, 14, 16, 17, yellow[4])
    c.fill_rect(6, 14, 14, 15, yellow[5])
    c.hline(5, 16, 17, yellow[5])

    # 5) Iconic Yellow-and-White Two-Tone Road Patrol Livery (y=17..25)
    # Upper yellow shoulder (y=17..18) + lower yellow rocker skirt (y=23..24)
    c.fill_rect(4, 17, 56, 25, yellow[4])
    c.hline(5, 55, 17, yellow[5])
    c.hline(5, 55, 24, orange[3])
    c.hline(4, 56, 25, yellow[0])
    c.vline(3, 17, 24, kuro[1])

    # Crisp Bold White Horizontal Mid-Body Highway Patrol Band (x=5..56, y=19..22)
    c.fill_rect(5, 19, 56, 22, white[6])
    c.hline(5, 56, 22, cw[3])
    # Neat blue/dark "道路パトロール / NEXCO" pixel markings along the white band
    for lx in (21, 23, 24, 27, 29, 32, 34, 36, 38, 40):
        c.set(lx, 20, blue[2])
        if lx in (21, 27, 34, 38):
            c.set(lx, 21, blue[3])

    # Door seams & handles
    c.vline(30, 17, 24, cw[2])
    c.vline(43, 17, 24, cw[2])
    c.set(27, 18, kuro[1])
    c.set(40, 18, kuro[1])

    # Front SUV Nose: Headlight, White/Chrome Bull-Bar Guard & Amber Flasher (x=3..8)
    c.fill_rect(4, 16, 7, 18, white[6])
    c.set(7, 17, orange[4])
    c.fill_rect(3, 18, 5, 24, steel[5])     # rugged silver/white front bumper guard
    c.vline(4, 18, 23, white[6])
    c.set(4, 20, orange[4])                 # front amber patrol strobe

    # Rear Tailgate Mounted Spare Tire Cover & Tail Light (x=56..60, y=15..23)
    c.vline(55, 14, 18, red[4])             # vertical SUV tail lamp
    c.stroke_rect(56, 15, 60, 22, kuro[1])  # hard spare-tire cover on back door
    c.fill_rect(57, 16, 59, 21, yellow[4])
    c.vline(57, 16, 20, yellow[5])
    c.vline(58, 17, 20, white[6])

    # 6) Chunky 9x9 All-Terrain SUV Wheels
    draw_side_wheel(c, 14, 24, 9, hub_color=steel[5])
    draw_side_wheel(c, 47, 24, 9, hub_color=steel[5])

    c.save("jp-j16-roadpatrol-yl")


# ---------------------------------------------------------------------------
# 10. jp-j16-police-bike-wh (3x2 = 48x32, Class B)
# Gleaming white Japanese traffic-police patrol motorcycle (shirobai) with
# tall fairing, red patrol flashers and side panniers. NO people.
# ---------------------------------------------------------------------------
def gen_police_bike_wh() -> None:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    yellow = P["yellow"]
    orange = P["orange"]
    pave = P["pavement"]

    # Crisp bottom-right asphalt contact shadow + parked center-stand
    c.fill_rect(6, 28, 43, 30, pave[0])
    c.hline(9, 41, 30, pave[1])

    # 1) Front & Rear Chunky Sport-Touring Motorcycle Wheels (drawn first so fenders & muffler overlap naturally!)
    # Front wheel centered at (10, 24), Rear wheel centered at (36, 24)
    for cx in (10, 36):
        for dy in range(-4, 5):
            span = 2 if abs(dy) == 4 else (3 if abs(dy) == 3 else 4)
            for dx in range(-span, span + 1):
                col = kuro[2] if (dx + dy <= -3) else (kuro[0] if (dx >= 3 or dy >= 3) else kuro[1])
                c.set(cx + dx, 24 + dy, col)
        # Bright silver brake disc rotor & 5-spoke wheel hub
        for dy in range(-2, 3):
            span = 1 if abs(dy) == 2 else 2
            for dx in range(-span, span + 1):
                c.set(cx + dx, 24 + dy, steel[5] if (dx + dy <= 0) else steel[3])
        c.set(cx - 1, 23, white[6])
        c.set(cx, 24, kuro[1])

    # Parked Heavy Black Center-Stand holding unmanned Shirobai upright (x=23..27, y=25..29)
    c.vline(24, 25, 28, kuro[1])
    c.vline(25, 25, 29, kuro[0])
    c.hline(23, 27, 29, kuro[1])

    # 2) Front Fender, Silver Telescopic Forks & Tall Aerodynamic Fairing + Clear Windscreen (x=5..19, y=4..23)
    # Gleaming white sculpted front mudguard fender over front tire (x=5..13, y=19..22)
    c.hline(6, 11, 19, cw[2])
    c.fill_rect(6, 20, 12, 21, white[6])
    c.set(5, 21, white[5])
    c.set(12, 22, cw[3])
    # Telescopic silver front fork tubes descending to front axle (10, 24)
    for step in range(8):
        fx = 13 - (step * 3) // 7
        fy = 16 + step
        c.set(fx, fy, steel[6])
        c.set(fx + 1, fy, steel[3])

    # Clear Tall Angled Polycarbonate Police Windscreen (x=11..16, y=4..11)
    for step in range(7):
        wy = 4 + step
        wx = 14 - (step // 2)
        c.hline(wx, wx + 2, wy, glass[4] if step % 2 == 0 else glass[5])
        c.set(wx, wy, white[6])             # crisp windscreen leading bevel
        c.set(wx + 3, wy + 1, glass[2])

    # Far-side Red Patrol Strobe Lamp peeking on far left of fairing for unmistakable 3/4 stereo depth!
    c.fill_rect(6, 11, 8, 12, red[3])
    c.set(7, 11, red[5])

    # Twin 3/4 Handlebars, Mirrors & Digital Police Meter Pod (x=14..19, y=7..12)
    c.fill_rect(14, 7, 15, 8, kuro[1])      # far handlebar mirror & grip (higher in 3/4!)
    c.set(16, 8, steel[4])
    c.fill_rect(14, 9, 16, 11, kuro[2])     # instrument meter cluster behind screen
    c.set(15, 10, glass[6])
    c.fill_rect(17, 10, 19, 12, kuro[0])    # near handlebar grip & brake lever (lower in 3/4!)
    c.set(18, 11, steel[5])

    # Sculpted Gleaming Pearl-White Upper & Mid Fairing Cowl (x=7..18, y=10..19)
    c.stroke_rect(8, 11, 17, 18, cw[1])
    c.fill_rect(8, 11, 16, 17, white[5])
    c.fill_rect(9, 11, 15, 14, white[6])    # bright 3/4 upper cowl plane
    c.fill_rect(11, 16, 17, 19, cw[4])      # lower fairing side cowling
    # Bright twin headlight lens on nose (x=7..8, y=13..15)
    c.fill_rect(7, 13, 8, 15, white[6])
    c.set(7, 15, glass[5])
    # Iconic Near-Side Front Red Police Patrol Flasher on black crash-guard bracket (x=9..12, y=16..18)
    c.hline(9, 13, 18, kuro[1])
    c.fill_rect(9, 15, 11, 17, red[4])
    c.set(9, 15, white[6])
    c.set(10, 16, pink[5])

    # 3) 3/4 Sculpted White Fuel Tank, Inline-4 Chrome Engine & Black Solo Saddle (x=17..32, y=11..25)
    # 3/4 Rounded Pearl-White Fuel Tank Top & Flank (x=17..24, y=11..16, 6px tall!)
    c.hline(18, 23, 11, cw[2])
    c.fill_rect(17, 12, 24, 15, white[5])
    c.fill_rect(18, 12, 23, 13, white[6])   # gleaming 3/4 tank top plane!
    c.set(21, 12, steel[4])                 # silver fuel cap on top plane
    c.hline(18, 24, 16, cw[3])
    c.set(20, 14, yellow[5])                # tiny gold police crest on tank side!

    # Contoured Black Solo Police Leather Saddle (x=24..31, y=13..17, 3/4 top sheen + bolstered back)
    c.fill_rect(24, 14, 31, 17, kuro[1])
    c.hline(25, 30, 14, kuro[3])            # 3/4 seat top highlight
    c.fill_rect(29, 13, 31, 15, kuro[2])    # stepped rear lumbar bolster

    # Detailed Inline-4 Metal Engine Block, Chrome Crash Bars & Swept Exhaust Pipe (x=16..39, y=18..25)
    c.fill_rect(17, 18, 27, 24, kuro[1])
    # Finned silver cylinder block & chrome crankcase cover
    c.fill_rect(18, 18, 23, 21, steel[4])
    c.hline(18, 23, 18, steel[6])
    c.hline(18, 23, 20, steel[5])
    c.fill_rect(22, 22, 25, 24, steel[5])   # round clutch cover
    c.set(23, 22, white[6])
    # Front chrome engine guard crash-bar loop
    c.vline(16, 18, 23, steel[5])
    c.hline(16, 19, 23, steel[4])
    # Long gleaming horizontal chrome exhaust header & upswept muffler canister (x=20..40, y=22..25)
    c.hline(19, 29, 24, steel[5])
    c.fill_rect(29, 22, 39, 24, steel[5])
    c.hline(29, 39, 22, white[6])           # bright top highlight on chrome muffler
    c.hline(30, 39, 24, steel[3])
    c.set(40, 22, kuro[1])                  # exhaust tip

    # 4) White Rear Radio Top-Box, Side Panniers & Tall Telescopic Red Beacon Pole (x=31..43, y=3..21)
    # Far-side white pannier lid peeking above at y=11..12 for unmistakable 3/4 width!
    c.fill_rect(33, 11, 39, 12, cw[4])
    c.hline(33, 39, 11, white[5])

    # White Rear Police Radio Trunk Box behind solo saddle (x=31..38, y=11..15)
    c.stroke_rect(31, 11, 38, 15, cw[1])
    c.fill_rect(32, 12, 37, 13, white[6])   # 3/4 white lid top plane
    c.fill_rect(32, 14, 37, 14, cw[4])

    # Near-Side Gleaming White Hard Police Pannier Saddlebag (x=30..40, y=15..21)
    c.stroke_rect(30, 15, 40, 21, cw[1])
    c.fill_rect(31, 16, 39, 17, white[6])   # crisp 3/4 curved top lid of pannier!
    c.fill_rect(31, 18, 39, 20, white[5])
    # Dark "POLICE" pixel marking & ruby rear reflector on white pannier
    for px in (32, 34, 35, 37):
        c.set(px, 19, kuro[2])
    c.fill_rect(39, 17, 40, 19, red[4])     # rear tail/brake lamp

    # Signature Shirobai Tall Rear Telescopic Patrol Strobe Pole (x=40..42, y=3..16)
    c.vline(41, 6, 16, steel[5])
    c.vline(42, 7, 16, steel[2])
    # Glowing Red Rotary Police Strobe Beacon Dome at top of pole (x=39..43, y=3..6)
    c.stroke_rect(39, 3, 43, 6, red[1])
    c.fill_rect(40, 4, 42, 5, red[4])
    c.set(40, 3, red[5])
    c.set(40, 4, white[6])                  # bright strobe highlight
    c.set(41, 4, pink[5])

    c.save("jp-j16-police-bike-wh")


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x upscale + 1x corner thumbnail + grid & labels)
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j16-patocar-sd", 4, 2, "B"),
    ("jp-j16-patocar-ns", 3, 3, "A"),
    ("jp-j16-mini-patocar-sd", 3, 2, "B"),
    ("jp-j16-ambulance-jp-sd", 4, 3, "A"),
    ("jp-j16-ambulance-jp-ns", 3, 3, "A"),
    ("jp-j16-firetruck-jp-sd", 5, 3, "A"),
    ("jp-j16-firetruck-mini", 4, 2, "B"),
    ("jp-j16-postvan-red-sd", 4, 2, "B"),
    ("jp-j16-roadpatrol-yl", 4, 2, "B"),
    ("jp-j16-police-bike-wh", 3, 2, "B"),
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
        "J16 Japanese Vehicles - Batch j16_b02 Patocar, Ambulance, Fire Truck & Civic Fleet (4x QA + 1x | fable-city.json)",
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
    gen_patocar_sd()
    gen_patocar_ns()
    gen_mini_patocar_sd()
    gen_ambulance_jp_sd()
    gen_ambulance_jp_ns()
    gen_firetruck_jp_sd()
    gen_firetruck_mini()
    gen_postvan_red_sd()
    gen_roadpatrol_yl()
    gen_police_bike_wh()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
