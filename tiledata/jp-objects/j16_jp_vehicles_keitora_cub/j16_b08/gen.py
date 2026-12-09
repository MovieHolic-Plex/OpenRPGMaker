#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b08
(도로 공사·교통 신호·고속도로·톨게이트 10종)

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
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j16-traffic-light-h", 4, 2, "A"),
    ("jp-j16-ped-signal-jp", 2, 4, "A"),
    ("jp-j16-etc-toll-arch", 4, 3, "A"),
    ("jp-j16-roadwork-barric", 4, 2, "B"),
    ("jp-j16-roadwork-sign-j", 2, 3, "A"),
    ("jp-j16-led-arrow-board", 3, 3, "A"),
    ("jp-j16-highway-sign-gr", 4, 3, "A"),
    ("jp-j16-speed-radar-orb", 2, 4, "A"),
    ("jp-j16-road-stop-mark", 3, 2, "C"),
    ("jp-j16-road-zebra-jp", 4, 2, "C"),
]


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {
        name: [hex_to_rgba(h) for h in hex_list]
        for name, hex_list in data["ramps"].items()
    }


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Binary-alpha integer pixel canvas strictly locked to fable-city.json."""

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
                assert c[:3] in ALLOWED_RGB, f"Color {c} not in fable-city.json"
            self._px[x, y] = c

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

    def save(self, stem: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{stem}.png")


# ---------------------------------------------------------------------------
# Shared Helpers for Galvanized Steel Poles, Domed Caps & Lenses
# ---------------------------------------------------------------------------
def draw_galvanized_pole(c: Canvas, x0: int, y_top: int, y_bot: int, width: int = 5) -> None:
    """Vertical cylindrical galvanized steel mast with 4px 3/4 elliptical top cap."""
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]

    # Vertical cylinder shaft shading (warm top-left light)
    for dx in range(width):
        if dx == 0:
            col = steel[2]
        elif dx == 1:
            col = cw[5]
        elif dx == 2:
            col = steel[5]
        elif dx == width - 1:
            col = steel[1]
        else:
            col = steel[3]
        c.vline(x0 + dx, y_top + 2, y_bot, col)

    # 4px 3/4 elliptical domed cap at top (y_top .. y_top+3)
    c.hline(x0 + 1, x0 + width - 2, y_top - 1, steel[2])
    c.hline(x0 + 1, x0 + width - 2, y_top, white[6])
    c.hline(x0, x0 + width - 1, y_top + 1, cw[5])
    c.hline(x0, x0 + width - 1, y_top + 2, cw[4])
    c.hline(x0 + 1, x0 + width - 2, y_top + 3, steel[6])
    c.set(x0, y_top + 1, steel[3])
    c.set(x0 + width - 1, y_top + 2, steel[2])


def draw_circular_signal_lens(
    c: Canvas,
    cx: int,
    cy: int,
    *,
    dark_rim: RGBA,
    visor_hi: RGBA,
    core_dark: RGBA,
    core_mid: RGBA,
    core_bright: RGBA,
    glint: RGBA,
) -> None:
    """7x7 hooded Japanese circular LED traffic signal lens centered at (cx, cy)."""
    kuro = P["kuro"]
    # Projecting 3/4 curved sun-visor hood (庇) overhanging upper arc
    c.hline(cx - 2, cx + 2, cy - 4, visor_hi)
    c.hline(cx - 3, cx + 3, cy - 3, dark_rim)
    c.set(cx - 3, cy - 2, dark_rim)
    c.set(cx + 3, cy - 2, dark_rim)

    # Dark recessed bezel socket
    c.fill_rect(cx - 2, cy - 2, cx + 2, cy + 2, kuro[0])
    c.hline(cx - 1, cx + 1, cy - 3, kuro[0])
    c.hline(cx - 1, cx + 1, cy + 3, kuro[0])
    c.vline(cx - 3, cy - 1, cy + 1, kuro[0])
    c.vline(cx + 3, cy - 1, cy + 1, kuro[0])

    # 5x5 glowing round LED disc
    c.fill_rect(cx - 1, cy - 2, cx + 1, cy + 2, core_mid)
    c.fill_rect(cx - 2, cy - 1, cx + 2, cy + 1, core_mid)
    # Deep lower-right shade & bright upper-left glow
    c.hline(cx - 1, cx + 1, cy + 2, core_dark)
    c.set(cx + 2, cy + 1, core_dark)
    c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, core_bright)
    c.set(cx - 1, cy - 1, glint)


# ---------------------------------------------------------------------------
# 1. jp-j16-traffic-light-h (4x2 = 64x32, Class A)
#    Iconic horizontal Japanese 3-lens traffic signal head (green, yellow, red)
#    mounted on a sleek galvanized cantilever arm.
# ---------------------------------------------------------------------------
def gen_traffic_light_h() -> None:
    c = Canvas(64, 32)
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    kuro = P["kuro"]
    teal = P["teal"]
    green = P["green"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    navy = P["navy"]
    concrete = P["concrete"]
    asphalt = P["asphalt"]

    # Ground shadow under mast anchor base on left + faint overhead drop shadow line
    c.fill_rect(4, 27, 15, 29, asphalt[0])
    c.hline(6, 16, 30, asphalt[0])

    # Concrete & bolted octagonal steel flange base for left support mast (x=3..13, y=24..28)
    c.fill_rect(3, 25, 13, 27, concrete[4])
    c.hline(4, 12, 24, concrete[5])
    c.hline(3, 13, 28, concrete[1])
    c.fill_rect(4, 23, 12, 25, steel[4])
    c.hline(5, 11, 23, cw[5])
    for bx in (5, 8, 11):
        c.set(bx, 24, steel[1])

    # Left vertical galvanized steel mast stub (x=5..10, y=3..24) with 4px 3/4 domed cap
    draw_galvanized_pole(c, 5, 3, 23, width=6)

    # Small gray signal junction box mounted on lower pole shaft (x=4..6, y=16..21)
    c.fill_rect(3, 16, 5, 21, cw[3])
    c.hline(3, 5, 16, white[5])
    c.stroke_rect(3, 16, 5, 21, steel[2])

    # Sleek Twin-Tube Galvanized Cantilever Truss Arm extending right (x=11..60)
    # Upper tension strut pipe (y=6..8) + Lower primary arm tube (y=13..16)
    c.hline(11, 26, 6, cw[5])
    c.hline(11, 26, 7, steel[4])
    c.hline(11, 26, 8, steel[2])
    # Main horizontal cantilever pipe (x=11..60, y=13..16)
    c.hline(11, 60, 13, steel[2])
    c.hline(11, 60, 14, white[6])
    c.hline(11, 60, 15, steel[5])
    c.hline(11, 60, 16, steel[2])
    # End cap on right tip of arm (x=60..61)
    c.vline(60, 13, 16, cw[4])
    c.vline(61, 14, 15, steel[2])
    # Pole-to-arm heavy clamp collars (x=10..12)
    c.fill_rect(10, 5, 12, 9, steel[4])
    c.vline(11, 5, 9, cw[5])
    c.fill_rect(10, 12, 12, 17, steel[4])
    c.vline(11, 12, 17, cw[5])

    # Coiled black electrical feeder cable looping from mast to signal head
    for px, py in ((12, 18), (13, 19), (14, 20), (15, 20), (16, 20), (17, 19), (18, 18), (24, 18), (25, 19), (26, 18)):
        c.set(px, py, kuro[1])

    # Crisp Japanese Intersection Name Plaque (交差点名標識) on arm left of signal (x=14..24, y=7..14)
    # 2px 3/4 top edge + white plate + navy border & kanji motif
    c.hline(14, 24, 7, cw[4])
    c.hline(14, 24, 8, white[6])
    c.fill_rect(14, 9, 24, 14, white[5])
    c.stroke_rect(14, 9, 24, 14, navy[3])
    for kx in (16, 19, 22):
        c.fill_rect(kx, 11, kx + 1, 12, navy[2])

    # --- Iconic Horizontal Japanese 3-Lens Signal Head (x=27..59, y=5..23) ---
    # Class A 6px deep 3/4 rounded-capsule signal housing top plane (y=5..10)!
    c.hline(29, 57, 4, steel[2])
    c.hline(28, 58, 5, cw[4])
    c.fill_rect(27, 6, 59, 10, cw[4])
    c.fill_rect(29, 5, 56, 8, cw[5])  # bright top-left galvanized/enamel sheen
    c.hline(30, 55, 6, white[6])
    # Twin galvanized mounting saddle brackets clamping over the 3/4 top hood
    for sx in (34, 51):
        c.fill_rect(sx, 4, sx + 2, 11, steel[4])
        c.vline(sx + 1, 4, 10, cw[5])
    # Crisp 1px 3/4 front cornice lip (y=11) + 1px under-eave shadow (y=12)
    c.hline(27, 59, 11, white[6])
    c.hline(27, 59, 12, steel[2])

    # Front rounded capsule signal faceplate (x=27..59, y=13..23)
    c.fill_rect(27, 13, 59, 22, cw[3])
    c.hline(28, 58, 23, steel[1])
    # Capsule rounded left & right end contours (non-black steel[1..2] outline!)
    c.vline(26, 7, 21, steel[2])
    c.vline(60, 7, 21, steel[1])
    c.set(27, 5, steel[2])
    c.set(59, 5, steel[2])
    c.set(27, 22, steel[1])
    c.set(59, 22, steel[1])
    # Vertical bay divider seams between the 3 lenses
    c.vline(38, 13, 22, steel[2])
    c.vline(48, 13, 22, steel[2])

    # 3 Authentic Japanese Traffic Lenses (Left = Blue-Green 青, Center = Yellow 黄, Right = Red 赤)
    # 1) Left: Glowing Japanese Ao-Shingo (Blue-Green)
    draw_circular_signal_lens(
        c, 33, 18,
        dark_rim=steel[1], visor_hi=steel[4],
        core_dark=teal[2], core_mid=teal[4], core_bright=teal[5], glint=white[6],
    )
    # 2) Center: Amber-Yellow
    draw_circular_signal_lens(
        c, 43, 18,
        dark_rim=steel[1], visor_hi=steel[4],
        core_dark=orange[3], core_mid=orange[5], core_bright=yellow[5], glint=white[6],
    )
    # 3) Right: Crimson-Red
    draw_circular_signal_lens(
        c, 53, 18,
        dark_rim=steel[1], visor_hi=steel[4],
        core_dark=red[2], core_mid=red[4], core_bright=red[5], glint=yellow[5],
    )

    c.save("jp-j16-traffic-light-h")


# ---------------------------------------------------------------------------
# 2. jp-j16-ped-signal-jp (2x4 = 32x64, Class A)
#    Tall Japanese street-corner pedestrian crossing signal pole showing
#    glowing green walk silhouette and crosswalk push-button box.
# ---------------------------------------------------------------------------
def gen_ped_signal_jp() -> None:
    c = Canvas(32, 64)
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    kuro = P["kuro"]
    teal = P["teal"]
    green = P["green"]
    red = P["red"]
    yellow = P["yellow"]
    orange = P["orange"]
    navy = P["navy"]
    concrete = P["concrete"]
    asphalt = P["asphalt"]

    # Ground drop shadow at bottom-right
    c.fill_rect(14, 58, 28, 61, asphalt[0])
    c.hline(16, 29, 62, asphalt[0])

    # 3/4 Concrete sidewalk footing pad (x=13..26, y=54..60)
    c.hline(14, 25, 53, concrete[2])
    c.fill_rect(13, 54, 26, 57, concrete[5])  # 4px 3/4 concrete top bevel
    c.hline(14, 25, 54, concrete[6])
    c.hline(13, 26, 57, concrete[6])
    c.fill_rect(13, 58, 26, 60, concrete[3])
    c.hline(13, 26, 60, concrete[1])

    # Heavy bolted steel base flange (x=15..24, y=52..55)
    c.fill_rect(15, 52, 24, 55, steel[4])
    c.hline(16, 23, 52, cw[5])
    c.hline(15, 24, 55, steel[2])
    c.set(16, 54, steel[1])
    c.set(19, 54, steel[1])
    c.set(23, 54, steel[1])

    # Tall galvanized steel corner signal pole (x=17..22, y=3..52)
    draw_galvanized_pole(c, 17, 3, 52, width=6)

    # Acoustic bird-chirp speaker box for visually impaired (音響装置, x=22..28, y=12..19)
    c.fill_rect(22, 12, 28, 14, cw[5])  # 3px 3/4 top cap
    c.hline(22, 28, 11, steel[2])
    c.fill_rect(22, 15, 28, 19, cw[3])
    c.stroke_rect(22, 15, 28, 19, steel[2])
    c.hline(24, 26, 16, kuro[1])  # speaker louver slots
    c.hline(24, 26, 18, kuro[1])

    # Steel support arms connecting pole (x=17) to left pedestrian signal box (x=4..15)
    for ay in (11, 28):
        c.hline(15, 18, ay, white[6])
        c.hline(15, 18, ay + 1, steel[4])
        c.hline(15, 18, ay + 2, steel[2])

    # --- Iconic Japanese Vertical Pedestrian Signal Housing (歩行者用信号機, x=3..15, y=6..33) ---
    # Class A 5px deep 3/4 top roof plane (y=6..10)
    c.hline(4, 14, 5, steel[2])
    c.fill_rect(3, 6, 15, 10, cw[4])
    c.fill_rect(4, 6, 13, 8, cw[5])
    c.hline(5, 12, 6, white[6])
    c.hline(3, 15, 10, white[6])  # crisp 1px front roof lip
    c.hline(3, 15, 11, steel[2])  # 1px under-eave shadow

    # Signal front body frame (x=3..15, y=12..33)
    c.fill_rect(3, 12, 15, 33, cw[3])
    c.vline(3, 6, 33, steel[2])
    c.vline(15, 6, 33, steel[1])
    c.hline(3, 15, 33, steel[1])
    c.hline(4, 14, 22, steel[2])  # divider between upper red & lower green bays

    # Upper Bay (x=5..13, y=13..21): Hooded Unlit Red Standing Figure (subtle dim crimson silhouette)
    c.hline(4, 14, 12, steel[4])  # upper sun visor rim
    c.hline(4, 14, 13, kuro[1])   # visor shadow
    c.fill_rect(5, 14, 13, 21, kuro[0])
    # Subtle dim unlit red standing figure hint
    c.set(9, 15, red[1])
    c.fill_rect(8, 16, 10, 18, red[0])
    c.vline(8, 19, 20, red[0])
    c.vline(10, 19, 20, red[0])

    # Lower Bay (x=5..13, y=23..32): Hooded GLOWING GREEN WALKING SILHOUETTE (青信号!)
    c.hline(4, 14, 22, steel[4])  # lower sun visor rim
    c.hline(4, 14, 23, kuro[1])
    c.fill_rect(5, 24, 13, 32, teal[0])
    c.stroke_rect(5, 24, 13, 32, kuro[0])
    # Crisp Striding Glowing Blue-Green Pedestrian Silhouette facing left!
    c.fill_rect(8, 25, 9, 26, white[6])  # glowing head
    c.set(9, 26, teal[5])
    c.fill_rect(8, 27, 9, 29, teal[5])   # torso
    c.set(7, 28, green[5])               # forward swinging arm
    c.set(6, 28, teal[4])
    c.set(10, 28, teal[5])               # rear swinging arm
    c.set(11, 29, green[4])
    c.set(8, 30, white[6])               # striding front leg
    c.set(7, 31, teal[5])
    c.set(10, 30, teal[5])               # striding back leg
    c.set(11, 31, green[5])

    # --- Iconic Bright Yellow Japanese Crosswalk Push-Button Box (押ボタン箱, x=14..24, y=36..47) ---
    # 3px 3/4 yellow top cap (y=36..38)
    c.hline(15, 23, 35, yellow[1])
    c.fill_rect(14, 36, 24, 38, yellow[4])
    c.hline(15, 23, 36, yellow[5])
    c.hline(14, 24, 38, yellow[5])
    # Yellow front box body (y=39..47)
    c.fill_rect(14, 39, 24, 47, yellow[4])
    c.stroke_rect(14, 39, 24, 47, orange[2])
    # White top instruction plaque ("押ボタン")
    c.fill_rect(15, 40, 23, 41, white[6])
    c.set(17, 40, navy[2])
    c.set(19, 40, navy[2])
    c.set(21, 40, navy[2])
    # Dark "おまちください" wait indicator window
    c.fill_rect(16, 42, 22, 43, kuro[0])
    c.hline(17, 21, 42, orange[4])  # subtle lit wait text glow
    # Prominent round red/silver push-button in center!
    c.fill_rect(18, 44, 20, 46, cw[5])
    c.set(19, 45, red[4])

    c.save("jp-j16-ped-signal-jp")


# ---------------------------------------------------------------------------
# 3. jp-j16-etc-toll-arch (4x3 = 64x48, Class A)
#    Iconic purple-and-white Japanese expressway ETC automated toll-gate
#    gantry arch with glowing ETC display and raised barrier.
#    Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_etc_toll_arch() -> None:
    c = Canvas(64, 48)
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    navy = P["navy"]
    ink = P["ink"]
    pink = P["pink"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    teal = P["teal"]
    green = P["green"]
    kuro = P["kuro"]
    concrete = P["concrete"]
    asphalt = P["asphalt"]

    # Ground shadows under Left & Right toll islands ONLY (center lane x=16..47 open walkthrough!)
    c.fill_rect(3, 43, 16, 46, asphalt[0])
    c.fill_rect(48, 43, 61, 46, asphalt[0])

    # --- Left & Right Concrete Toll Island Curbs (x=3..14 and x=49..60, y=34..44) ---
    for ix1, ix2 in ((3, 14), (49, 60)):
        # 4px 3/4 concrete island top deck (y=34..37)
        c.hline(ix1 + 1, ix2 - 1, 33, concrete[2])
        c.fill_rect(ix1, 34, ix2, 37, concrete[5])
        c.hline(ix1 + 1, ix2 - 1, 34, concrete[6])
        c.hline(ix1, ix2, 37, white[6])
        # Front curb face with iconic yellow-and-dark diagonal hazard nose bumper (y=38..44)
        c.fill_rect(ix1, 38, ix2, 44, concrete[3])
        for hx in range(ix1 + 1, ix2):
            for hy in range(40, 44):
                stripe = ((hx + hy) // 2) % 2 == 0
                c.set(hx, hy, yellow[4] if stripe else kuro[1])
        c.hline(ix1, ix2, 44, concrete[0])
        c.vline(ix1, 34, 44, concrete[1])
        c.vline(ix2, 34, 44, concrete[1])

    # --- Left & Right White/Purple Gantry Pillars rising from Toll Islands (y=20..35) ---
    for px1, px2 in ((5, 11), (52, 58)):
        c.fill_rect(px1, 20, px2, 35, white[5])
        c.vline(px1, 20, 35, cw[2])
        c.vline(px1 + 1, 20, 35, white[6])
        c.vline(px2, 20, 35, cw[1])
        # NEXCO purple-indigo vertical accent stripe on each pillar
        c.vline(px1 + 3, 21, 34, navy[3])
        c.vline(px1 + 4, 21, 34, pink[2])
        # Anchor base plate on island top
        c.hline(px1 - 1, px2 + 1, 35, steel[3])

    # Left Island Optical Vehicle Sensor Post & Lane Signal Lamp (x=12..14, y=24..34)
    c.fill_rect(12, 25, 14, 34, kuro[1])
    c.hline(12, 14, 24, steel[5])
    c.set(13, 27, teal[5])    # green lane active indicator
    c.set(13, 30, orange[4])  # infrared axle beam eye

    # Right Island Automated ETC Barrier Machine & RAISED Red/White Toll Barrier Arm!
    # Class A barrier machine cabinet (x=46..51, y=27..38) with 4px 3/4 top cap
    c.fill_rect(46, 27, 51, 30, white[6])
    c.hline(46, 51, 26, cw[2])
    c.fill_rect(46, 31, 51, 38, navy[3])
    c.hline(47, 50, 32, pink[3])
    c.stroke_rect(46, 31, 51, 38, ink[1])
    c.fill_rect(47, 34, 49, 36, cw[4])  # pivot hub housing
    # RAISED Open Red-and-White Striped Barrier Arm pointing steeply upward (open walkthrough!)
    arm_pixels = [
        (47, 33), (47, 32), (47, 31), (46, 30), (46, 29), (46, 28),
        (45, 27), (45, 26), (45, 25), (44, 24), (44, 23), (44, 22),
    ]
    for idx, (ax, ay) in enumerate(arm_pixels):
        bar_col = red[4] if (idx // 2) % 2 == 0 else white[6]
        c.set(ax, ay, bar_col)
        c.set(ax + 1, ay, red[2] if (idx // 2) % 2 == 0 else cw[3])

    # --- Overhead NEXCO Purple-and-White ETC Gantry Arch Canopy (x=3..60, y=2..20) ---
    # Class A 7px Deep 3/4 Canopy Roof Deck (y=2..8)
    c.hline(4, 59, 1, cw[1])
    c.fill_rect(3, 2, 60, 8, cw[4])
    c.fill_rect(5, 2, 57, 5, white[5])  # warm top-left roof highlight
    # Purple side end-caps on 3/4 roof
    c.fill_rect(3, 2, 6, 8, navy[3])
    c.fill_rect(57, 2, 60, 8, navy[3])
    # Transverse structural roof seams
    for rx in (14, 23, 40, 49):
        c.vline(rx, 2, 7, cw[2])
        c.vline(rx + 1, 2, 7, white[6])
    c.hline(3, 60, 8, white[6])   # crisp 1px front canopy cornice edge
    c.hline(3, 60, 9, cw[1])      # 1px under-cornice shadow

    # Central Overhead DSRC Microwave ETC Antenna Pod mounted on canopy lip (x=27..36, y=4..10)
    c.fill_rect(27, 4, 36, 6, white[6])  # pod 3/4 top
    c.stroke_rect(27, 4, 36, 9, navy[2])
    c.fill_rect(28, 7, 35, 9, navy[4])   # angled blue-purple radar transceiver face
    c.hline(29, 34, 8, teal[5])

    # Iconic NEXCO Violet-Purple & Crisp White Front Fascia Signboard (x=3..60, y=10..20)
    c.fill_rect(3, 10, 60, 20, white[5])
    c.stroke_rect(3, 10, 60, 20, ink[2])
    c.hline(4, 59, 10, white[6])

    # Rich NEXCO ETC Purple-Indigo Banner Field (x=5..37, y=11..19)
    c.fill_rect(5, 11, 37, 19, navy[3])
    c.hline(5, 37, 11, navy[4])
    c.hline(5, 37, 18, pink[2])  # signature NEXCO magenta-violet lower accent glow
    c.hline(5, 37, 19, ink[2])

    # Bold Crisp White "E T C" Pixel Typography (x=7..25, y=13..17, 5px tall!)
    # 'E' (x=7..11)
    c.vline(7, 13, 17, white[6])
    c.vline(8, 13, 17, white[6])
    c.hline(9, 11, 13, white[6])
    c.hline(9, 10, 15, white[6])
    c.hline(9, 11, 17, white[6])
    # 'T' (x=13..17)
    c.hline(13, 17, 13, white[6])
    c.vline(15, 13, 17, white[6])
    c.vline(16, 13, 17, cw[4])
    # 'C' (x=19..23)
    c.hline(20, 23, 13, white[6])
    c.vline(19, 14, 16, white[6])
    c.vline(20, 14, 16, white[6])
    c.hline(20, 23, 17, white[6])

    # White "専用" (ETC Only) Pill Sub-Badge inside purple banner (x=26..35, y=13..17)
    c.fill_rect(26, 13, 35, 17, white[6])
    c.fill_rect(27, 14, 29, 16, navy[3])
    c.fill_rect(32, 14, 34, 16, navy[3])

    # Recessed Dark Electronic LED Matrix Display Panel on Right (x=39..58, y=11..19)
    c.fill_rect(39, 11, 58, 19, kuro[0])
    c.stroke_rect(39, 11, 58, 19, steel[2])
    # Glowing Amber "20" km/h speed limit motif (x=41..48) + Bright Cyan-Green Down Arrow "↓" (x=51..55)
    # '2'
    c.hline(41, 43, 13, orange[5])
    c.set(43, 14, orange[5])
    c.hline(41, 43, 15, yellow[5])
    c.set(41, 16, orange[5])
    c.hline(41, 43, 17, orange[5])
    # '0'
    c.stroke_rect(45, 13, 47, 17, orange[5])
    c.set(45, 13, yellow[5])
    # Glowing green/teal open-lane arrow '↓'
    c.vline(53, 13, 17, teal[5])
    c.set(51, 15, green[5])
    c.set(52, 16, teal[5])
    c.set(54, 16, teal[5])
    c.set(55, 15, green[5])

    # Dark truss shadow under arch span connecting pillars
    c.hline(12, 51, 21, ink[1])

    c.save("jp-j16-etc-toll-arch")


# ---------------------------------------------------------------------------
# 4. jp-j16-roadwork-barric (4x2 = 64x32, Class B)
#    Cute iconic Japanese street-construction animal-shaped safety barricades
#    (green frog and yellow bunny) holding striped cross-bars and amber blinkers.
# ---------------------------------------------------------------------------
def gen_roadwork_barric() -> None:
    c = Canvas(64, 32)
    foliage = P["foliage"]
    green = P["green"]
    yellow = P["yellow"]
    cream = P["cream"]
    orange = P["orange"]
    red = P["red"]
    pink = P["pink"]
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadows under left frog stand, right bunny stand & cross-bar shadow line
    c.fill_rect(4, 27, 20, 29, asphalt[0])
    c.fill_rect(44, 27, 60, 29, asphalt[0])
    c.hline(18, 46, 28, asphalt[0])

    # --- Rear A-Frame Support Legs (3/4 Depth Offset: darker & shifted 2px up-right!) ---
    # Frog rear dark-green A-frame back leg (x=8..18, y=10..26)
    c.fill_rect(8, 24, 18, 25, foliage[1])
    c.vline(9, 14, 24, foliage[2])
    c.vline(17, 14, 24, foliage[1])
    # Bunny rear ochre-yellow A-frame back leg (x=47..57, y=10..26)
    c.fill_rect(47, 24, 57, 25, yellow[1])
    c.vline(48, 14, 24, yellow[2])
    c.vline(56, 14, 24, yellow[1])

    # --- Horizontal Yellow & Dark-Slate Hazard-Striped Steel Cross-Bars (トラ柄単管, x=15..48) ---
    for by in (14, 21):
        for bx in range(15, 49):
            is_yl = ((bx + by) // 2) % 2 == 0
            c.set(bx, by, yellow[5] if is_yl else kuro[2])      # 3/4 cylindrical top highlight
            c.set(bx, by + 1, yellow[4] if is_yl else kuro[1])  # mid cylinder
            c.set(bx, by + 2, orange[3] if is_yl else kuro[0])  # bottom shadow

    # Hanging Center Construction Safety Notice Placard (x=26..37, y=16..21)
    c.fill_rect(26, 16, 37, 21, white[6])
    c.stroke_rect(26, 16, 37, 21, orange[4])
    c.hline(28, 35, 18, green[3])  # "安全第一" green cross/text motif
    c.hline(29, 34, 19, kuro[1])

    # Clip-on Glowing Amber-Red Night Construction Blinker Lamp (工事灯) at center top (x=30..33, y=8..13)
    c.fill_rect(30, 11, 33, 13, yellow[4])  # yellow battery collar clamped onto upper bar
    c.stroke_rect(30, 11, 33, 13, orange[2])
    c.fill_rect(30, 8, 33, 10, orange[4])   # glowing translucent amber-red lens dome
    c.fill_rect(31, 8, 32, 9, yellow[5])
    c.set(30, 9, red[4])
    c.set(33, 10, red[3])

    # --- Left Animal Stand: Cute Molded Green Frog Barricade (カエル型バリケード, x=4..18, y=5..28) ---
    # Wide webbed frog base feet + black rubber anti-slip boots (y=26..28)
    c.fill_rect(4, 26, 8, 28, kuro[1])
    c.fill_rect(14, 26, 18, 28, kuro[1])
    c.hline(5, 7, 26, foliage[5])
    c.hline(15, 17, 26, foliage[5])

    # Molded green plastic frog body frame & legs (x=5..17, y=11..26)
    c.fill_rect(5, 11, 17, 25, foliage[4])
    c.vline(5, 11, 25, foliage[2])
    c.vline(6, 11, 25, foliage[5])
    c.vline(17, 11, 25, foliage[1])
    # Hollow inner A-frame belly cutout showing street through center (x=9..13, y=17..24)
    c.fill_rect(9, 17, 13, 24, TRANSPARENT)
    c.hline(9, 13, 17, foliage[2])
    c.vline(8, 17, 24, foliage[2])
    c.vline(14, 17, 24, foliage[5])

    # Frog rounded head with 3px 3/4 molded top thickness & twin bulging frog eyes (y=5..13)
    c.fill_rect(6, 8, 16, 13, foliage[5])
    c.hline(7, 15, 7, foliage[6])  # 3/4 head crown highlight
    # Left eye bulge (x=6..9, y=5..8) & Right eye bulge (x=13..16, y=5..8)
    for ex in (6, 13):
        c.fill_rect(ex, 5, ex + 3, 8, foliage[5])
        c.hline(ex + 1, ex + 2, 4, foliage[3])
        c.hline(ex + 1, ex + 2, 5, foliage[6])
        c.fill_rect(ex + 1, 6, ex + 2, 7, white[6])
        c.set(ex + 2, 7, kuro[0])  # cheerful dark pupil
    # Cute rosy cheeks & happy frog smile
    c.set(7, 10, pink[4])
    c.set(15, 10, pink[4])
    c.hline(9, 13, 11, foliage[1])
    c.set(8, 10, foliage[1])
    c.set(14, 10, foliage[1])
    # Frog clamp paws gripping upper (y=14..16) and lower (y=21..23) cross-bars!
    c.fill_rect(15, 13, 18, 16, foliage[5])
    c.stroke_rect(15, 13, 18, 16, foliage[2])
    c.fill_rect(15, 20, 18, 23, foliage[5])
    c.stroke_rect(15, 20, 18, 23, foliage[2])

    # --- Right Animal Stand: Cute Molded Yellow Bunny Barricade (ウサギ型バリケード, x=45..59, y=3..28) ---
    # Wide bunny base feet + black rubber pads
    c.fill_rect(45, 26, 49, 28, kuro[1])
    c.fill_rect(55, 26, 59, 28, kuro[1])
    c.hline(46, 48, 26, yellow[5])
    c.hline(56, 58, 26, yellow[5])

    # Molded bright-yellow plastic bunny body & legs (x=46..58, y=11..25)
    c.fill_rect(46, 11, 58, 25, yellow[4])
    c.vline(46, 11, 25, yellow[2])
    c.vline(47, 11, 25, yellow[5])
    c.vline(58, 11, 25, orange[2])
    # Hollow inner A-frame belly cutout (x=50..54, y=17..24)
    c.fill_rect(50, 17, 54, 24, TRANSPARENT)
    c.hline(50, 54, 17, orange[2])
    c.vline(49, 17, 24, orange[2])
    c.vline(55, 17, 24, yellow[5])

    # Tall upright rounded Bunny Ears with 3/4 rim highlight & pastel-pink inner hollows (y=3..9)
    for bx in (47, 54):
        c.hline(bx + 1, bx + 2, 2, yellow[2])
        c.fill_rect(bx, 3, bx + 3, 8, yellow[4])
        c.hline(bx + 1, bx + 2, 3, cream[6])   # 3/4 top ear rim highlight
        c.vline(bx, 4, 8, yellow[5])
        c.vline(bx + 3, 4, 8, orange[2])
        c.fill_rect(bx + 1, 5, bx + 2, 7, pink[4])  # cute pink inner ear!

    # Rounded bunny head with 3/4 crown highlight, sweet dark eyes, pink nose & cheeks (y=8..13)
    c.fill_rect(47, 8, 57, 13, yellow[5])
    c.hline(48, 56, 8, cream[6])
    c.set(49, 10, kuro[0])  # left eye
    c.set(55, 10, kuro[0])  # right eye
    c.set(52, 11, pink[3])  # cute pink bunny nose
    c.set(48, 11, pink[4])  # cheek blush
    c.set(56, 11, pink[4])
    # Bunny clamp paws gripping the left cross-bars (x=45..48)
    c.fill_rect(45, 13, 48, 16, yellow[5])
    c.stroke_rect(45, 13, 48, 16, orange[2])
    c.fill_rect(45, 20, 48, 23, yellow[5])
    c.stroke_rect(45, 20, 48, 23, orange[2])

    c.save("jp-j16-roadwork-barric")


# ---------------------------------------------------------------------------
# 5. jp-j16-roadwork-sign-j (2x3 = 32x48, Class A)
#    Bright yellow Japanese roadside A-frame construction warning board with
#    hard-hat apologetic-sign pictogram and flashing beacon.
# ---------------------------------------------------------------------------
def gen_roadwork_sign_j() -> None:
    c = Canvas(32, 48)
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    cream = P["cream"]
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    blue = P["blue"]
    navy = P["navy"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow at bottom-right
    c.fill_rect(6, 42, 27, 45, asphalt[0])
    c.hline(8, 28, 46, asphalt[0])

    # Rear angled A-frame steel support legs & bottom ballast shelf (3/4 depth behind board!)
    c.vline(9, 12, 41, steel[2])
    c.vline(10, 12, 41, steel[3])
    c.vline(22, 12, 41, steel[1])
    c.vline(23, 12, 41, steel[2])
    c.hline(9, 23, 40, steel[2])

    # Blue plastic water-weight ballast blocks / sandbag resting on bottom A-frame rack (x=8..23, y=38..42)
    c.fill_rect(9, 38, 22, 42, blue[3])
    c.hline(10, 21, 38, blue[5])  # 3/4 top highlight of ballast tank
    c.hline(9, 22, 42, blue[1])

    # Front steel A-frame legs & rubber floor shoes planting at y=44
    c.fill_rect(6, 38, 7, 44, steel[4])
    c.vline(6, 38, 44, cw[5])
    c.fill_rect(5, 43, 8, 44, kuro[1])
    c.fill_rect(24, 38, 25, 44, steel[3])
    c.vline(24, 38, 44, steel[5])
    c.fill_rect(23, 43, 26, 44, kuro[1])

    # --- Class A 5px Deep 3/4 Galvanized Steel A-Frame Top Hinge Housing (x=6..25, y=7..11) ---
    c.hline(7, 24, 6, steel[2])
    c.fill_rect(6, 7, 25, 11, steel[4])
    c.fill_rect(7, 7, 23, 9, cw[5])
    c.hline(8, 22, 7, white[6])
    c.hline(6, 25, 11, white[6])  # crisp 1px front lip
    c.hline(6, 25, 12, orange[2])  # 1px under-lip shadow onto yellow signboard

    # Flashing Red-Amber Warning Beacon mounted atop center of top cap (x=14..17, y=2..7)
    c.fill_rect(14, 6, 17, 7, steel[3])  # metal beacon socket
    c.fill_rect(14, 2, 17, 5, red[4])    # glowing crimson/amber beacon dome
    c.hline(15, 16, 2, yellow[5])
    c.set(15, 3, white[6])
    c.set(16, 4, orange[5])

    # --- Bright Yellow Reflective Japanese Roadwork Signboard Face (x=6..25, y=13..38) ---
    c.fill_rect(6, 13, 25, 38, yellow[4])
    c.fill_rect(7, 13, 23, 25, yellow[5])  # bright top-left reflective sheen
    # Outer galvanized steel & dark border frame
    c.vline(5, 8, 38, steel[3])
    c.vline(6, 13, 38, steel[5])
    c.vline(25, 13, 38, steel[3])
    c.vline(26, 8, 38, steel[1])
    c.hline(6, 25, 38, steel[2])

    # Bold Red Header Box ("工事中" — Under Construction, x=8..23, y=14..18)
    c.fill_rect(8, 14, 23, 18, red[3])
    c.hline(8, 23, 14, red[4])
    # 3 crisp white pixel kanji motifs: 工 (9..11), 事 (14..17), 中 (20..22)
    # '工'
    c.hline(9, 11, 15, white[6])
    c.set(10, 16, white[6])
    c.hline(9, 11, 17, white[6])
    # '事'
    c.hline(14, 17, 15, white[6])
    c.hline(14, 17, 16, cw[5])
    c.vline(16, 15, 17, white[6])
    # '中'
    c.stroke_rect(20, 15, 22, 17, white[6])
    c.vline(21, 14, 18, white[6])

    # --- Printed 2D Flat Graphic Pictogram inside Yellow Signboard (おじぎ看板 symbol, y=20..36) ---
    # Printed navy inner border line framing the flat pictogram so it reads strictly as printed graphic
    c.stroke_rect(8, 20, 23, 36, orange[2])

    # Small printed 2D red/white traffic cone icon at bottom-left of graphic (x=9..12, y=31..35)
    c.hline(9, 12, 35, red[3])
    c.fill_rect(10, 32, 11, 34, red[4])
    c.hline(10, 11, 33, white[6])

    # Printed 2D navy-blue apologetic bowing hard-hat graphic symbol (45-deg bow, x=13..21, y=22..35)
    # Tilted white safety helmet dome on bowed head (x=13..16, y=22..25)
    c.fill_rect(13, 23, 16, 24, white[6])
    c.hline(14, 16, 22, white[6])
    c.set(15, 23, P["green"][3])  # tiny green safety cross on printed helmet
    c.hline(13, 15, 25, navy[2])  # tilted helmet brim
    c.fill_rect(14, 26, 15, 27, orange[3])  # printed flat face graphic under brim
    # 45-degree bowing back & torso graphic (angled up-right from head to hip, x=16..21, y=24..30)
    c.fill_rect(16, 24, 18, 26, navy[2])
    c.fill_rect(18, 26, 20, 29, navy[2])
    c.hline(17, 19, 25, white[6])  # printed white safety vest V-stripe!
    c.vline(17, 27, 29, navy[1])   # arm held respectfully at side during bow
    # Straight vertical printed legs at right (x=19..21, y=30..35)
    c.vline(19, 30, 35, navy[2])
    c.vline(20, 30, 35, navy[2])

    c.save("jp-j16-roadwork-sign-j")


# ---------------------------------------------------------------------------
# 6. jp-j16-led-arrow-board (3x3 = 48x48, Class A)
#    Trailer-mounted Japanese night roadwork solar LED directional arrow
#    signboard glowing crisp amber chevrons.
# ---------------------------------------------------------------------------
def gen_led_arrow_board() -> None:
    c = Canvas(48, 48)
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    blue = P["blue"]
    glass = P["glass"]
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow under trailer wheels, outriggers & tow hitch
    c.fill_rect(6, 41, 43, 45, asphalt[0])
    c.hline(9, 44, 46, asphalt[0])

    # --- Lower Section: Class A Yellow Japanese Roadwork Sign Trailer Chassis (y=29..45) ---
    # 4 Corner Stabilizer Outrigger Jacks (アウトリガー, x=5..7 and x=40..42, y=36..43)
    for ox in (5, 40):
        c.hline(ox, ox + 3, 37, steel[4])
        c.vline(ox + 1, 37, 42, steel[5])
        c.vline(ox + 2, 37, 42, steel[2])
        c.fill_rect(ox, 42, ox + 3, 43, yellow[4])  # yellow jack footpad

    # Class A 5px Deep 3/4 Trailer Battery/Generator Deck Top Plane (x=9..38, y=30..34)
    c.hline(10, 37, 29, orange[2])
    c.fill_rect(9, 30, 38, 34, yellow[4])
    c.fill_rect(10, 30, 36, 32, yellow[5])
    # Diamond-plate aluminum battery hatch lid on trailer top deck (x=14..33, y=31..33)
    c.fill_rect(14, 31, 33, 33, steel[5])
    c.hline(15, 32, 31, cw[5])
    for dx in range(16, 32, 4):
        c.set(dx, 32, white[6])
    c.hline(9, 38, 34, yellow[5])   # crisp 1px front deck edge
    c.hline(9, 38, 35, orange[2])   # 1px under-lip shadow

    # Vertical Trailer Front Skirt & Hazard Chevron Bumper (x=9..38, y=36..40)
    c.fill_rect(9, 36, 38, 40, yellow[3])
    for hx in range(15, 33):
        is_yl = (hx // 2) % 2 == 0
        c.set(hx, 38, yellow[5] if is_yl else kuro[1])
        c.set(hx, 39, yellow[4] if is_yl else kuro[0])
    c.hline(9, 38, 40, kuro[1])

    # Pair of Chunky Rubber Trailer Tires in fenders (x=9..14 and x=33..38, y=37..44)
    for wx in (9, 33):
        c.hline(wx, wx + 5, 36, orange[3])  # yellow wheel fender lip
        c.fill_rect(wx, 37, wx + 5, 43, kuro[1])
        c.hline(wx + 1, wx + 4, 44, kuro[0])
        c.vline(wx, 38, 42, kuro[2])
        c.fill_rect(wx + 2, 39, wx + 3, 41, steel[5])  # silver wheel hub

    # Front Tow Hitch Tongue & Jack Wheel (x=22..25, y=40..45)
    c.fill_rect(22, 40, 25, 44, steel[4])
    c.vline(23, 40, 44, cw[5])
    c.fill_rect(22, 44, 25, 45, kuro[1])
    c.set(20, 38, red[4])  # trailer tail reflector left
    c.set(27, 38, red[4])  # trailer tail reflector right

    # Twin Galvanized Telescoping Mast Uprights supporting LED board (x=17..19 & x=28..30, y=27..31)
    for mx in (17, 28):
        c.vline(mx, 27, 31, steel[3])
        c.vline(mx + 1, 27, 31, cw[5])
        c.vline(mx + 2, 27, 31, steel[1])

    # --- Upper Section: Solar Roof Cap + Night LED Directional Arrow Board (x=5..42, y=2..27) ---
    # Class A 5px Deep 3/4 Photovoltaic Solar Panel Top Array (x=8..39, y=2..6)
    c.hline(9, 38, 1, steel[2])
    c.fill_rect(8, 2, 39, 6, steel[5])  # brushed aluminum solar frame
    c.hline(9, 38, 2, white[6])
    # Deep solar blue cell matrix inside aluminum bezel (x=10..37, y=3..5)
    c.fill_rect(10, 3, 37, 5, blue[2])
    c.hline(10, 37, 3, glass[4])  # sky reflection across solar glass
    for sx in (16, 23, 30):
        c.vline(sx, 3, 5, cw[4])  # silver solar cell busbars
    c.hline(8, 39, 6, cw[5])      # crisp front edge of solar crown

    # Heavy Dark-Hooded Weatherproof LED Matrix Sign Cabinet (x=5..42, y=7..27)
    c.fill_rect(5, 7, 42, 9, kuro[3])    # 3px 3/4 top cabinet visor hood
    c.hline(6, 41, 7, steel[4])
    c.hline(5, 42, 9, kuro[0])           # visor shadow
    c.fill_rect(5, 10, 42, 27, kuro[1])
    c.stroke_rect(5, 10, 42, 27, kuro[2])
    c.hline(5, 42, 27, kuro[0])

    # Twin Corner Flashing Red/Amber Warning Strobe Pods (x=3..5 and x=42..44, y=8..11)
    for fx in (3, 42):
        c.fill_rect(fx, 8, fx + 2, 11, orange[4])
        c.set(fx + 1, 8, yellow[5])
        c.set(fx + 1, 10, red[4])

    # Deep Dark LED Matrix Display Screen (x=7..40, y=10..25)
    c.fill_rect(7, 10, 40, 25, kuro[0])

    # 3 Bold, Crisp Glowing Amber-Gold LED Chevrons ">>>" pointing right!
    # Chevron centers at x = 12, 22, 32; vertical span y = 12..23 (height 12px)
    for cx0 in (10, 20, 30):
        for dy in range(6):
            y_top = 12 + dy
            y_bot = 23 - dy
            px = cx0 + dy
            # Warm amber LED outer glow
            c.set(px - 1, y_top, orange[2])
            c.set(px - 1, y_bot, orange[2])
            c.set(px + 3, y_top, orange[3])
            c.set(px + 3, y_bot, orange[3])
            # Crisp 3px wide bright LED chevron stroke
            c.set(px, y_top, orange[4])
            c.set(px, y_bot, orange[4])
            c.set(px + 1, y_top, yellow[5])
            c.set(px + 1, y_bot, yellow[5])
            c.set(px + 2, y_top, orange[5])
            c.set(px + 2, y_bot, orange[5])
        # Brightest white-gold apex LEDs at chevron nose (dy=5 -> y=17..18)
        c.set(cx0 + 6, 17, white[6])
        c.set(cx0 + 6, 18, white[6])

    c.save("jp-j16-led-arrow-board")


# ---------------------------------------------------------------------------
# 7. jp-j16-highway-sign-gr (4x3 = 64x48, Class A)
#    Classic dark-green Japanese expressway overhead exit gantry signboard
#    with crisp white arrows and interchange badge.
# ---------------------------------------------------------------------------
def gen_highway_sign_gr() -> None:
    c = Canvas(64, 48)
    green = P["green"]
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    blue = P["blue"]
    yellow = P["yellow"]
    orange = P["orange"]
    kuro = P["kuro"]
    concrete = P["concrete"]
    asphalt = P["asphalt"]

    # Ground shadows under Left & Right gantry bases ONLY (open walkthrough/drive-under center!)
    c.fill_rect(2, 43, 12, 46, asphalt[0])
    c.fill_rect(53, 43, 62, 46, asphalt[0])

    # --- Left & Right Concrete Jersey-Barrier Footings + Galvanized Gantry Columns ---
    for gx0 in (3, 54):
        # 3/4 Concrete footing block (x=gx0..gx0+6, y=37..44)
        c.hline(gx0 + 1, gx0 + 5, 36, concrete[2])
        c.fill_rect(gx0, 37, gx0 + 6, 39, concrete[5])  # 3px 3/4 concrete top bevel
        c.hline(gx0 + 1, gx0 + 5, 37, concrete[6])
        c.fill_rect(gx0, 40, gx0 + 6, 44, concrete[3])
        c.hline(gx0, gx0 + 6, 44, concrete[1])
        # Heavy galvanized gantry column (x=gx0+1..gx0+5, y=5..37) with 4px 3/4 domed cap
        draw_galvanized_pole(c, gx0 + 1, 5, 37, width=5)
        # Yellow/dark hazard reflective collar near base (y=32..35)
        for hy in range(32, 36):
            for hx in range(gx0 + 1, gx0 + 6):
                c.set(hx, hy, yellow[4] if ((hx + hy) % 2 == 0) else kuro[1])

    # Twin Horizontal Galvanized Steel Truss Cross-Beams spanning between columns (y=13..15 & y=22..24)
    for ty in (13, 22):
        c.hline(8, 55, ty, white[6])
        c.hline(8, 55, ty + 1, steel[4])
        c.hline(8, 55, ty + 2, steel[2])

    # --- Overhead NEXCO Green Expressway Signboard & 3/4 Top Catwalk/Lighting Hood (x=10..53, y=3..28) ---
    # Class A 6px Deep 3/4 Galvanized Signboard Top Casing & Maintenance Hood (y=3..8)
    c.hline(11, 52, 2, steel[2])
    c.fill_rect(10, 3, 53, 8, steel[4])
    c.fill_rect(11, 3, 51, 6, cw[4])
    c.hline(12, 50, 4, cw[5])
    # 3 Forward-Projecting Overhead Sign Floodlight Fixtures (x=17, 30, 43 at y=1..5)
    for lx in (17, 30, 43):
        c.fill_rect(lx, 1, lx + 3, 3, cw[5])
        c.hline(lx, lx + 3, 1, white[6])
        c.fill_rect(lx, 4, lx + 3, 5, yellow[5])  # warm downward lamp glow on hood
    c.hline(10, 53, 8, white[6])   # crisp 1px front top edge
    c.hline(10, 53, 9, green[0])   # 1px eave shadow onto green board

    # Classic NEXCO Dark-Green ("公団グリーン") Expressway Signboard Face (x=10..53, y=10..28)
    c.fill_rect(10, 10, 53, 28, green[2])
    c.fill_rect(11, 10, 38, 17, green[3])  # subtle upper-left floodlit green sheen
    c.hline(10, 53, 27, green[1])
    c.hline(10, 53, 28, green[0])
    c.vline(10, 10, 28, green[0])
    c.vline(53, 10, 28, green[0])

    # Crisp 1px White Rounded Inner Highway Border (x=11..52, y=11..26)
    c.hline(12, 51, 11, white[6])
    c.hline(12, 51, 26, white[6])
    c.vline(11, 12, 25, white[6])
    c.vline(52, 12, 25, white[6])

    # Vertical White Dashed Lane-Split Divider separating Left EXIT (出口) from Right Straight Mainline
    for dy in range(13, 25, 2):
        c.set(35, dy, white[6])

    # --- Left Section (x=13..33): Japanese Left-Hand Expressway EXIT "[出口] [IC 5] + ↙ Arrow" ---
    # White "[出口]" (Exit) Reverse Pill Badge (x=13..21, y=13..16)
    c.fill_rect(13, 13, 21, 16, white[6])
    c.fill_rect(14, 14, 16, 15, green[2])
    c.fill_rect(18, 14, 20, 15, green[2])

    # Interchange Number Badge "[ 5 ]" (x=23..32, y=13..16) — White-bordered green/blue IC box
    c.stroke_rect(23, 13, 32, 16, white[6])
    c.fill_rect(24, 14, 31, 15, green[1])
    c.hline(27, 29, 14, yellow[5])
    c.hline(27, 29, 15, white[6])

    # Bold Crisp White Down-Left Diagonal Exit Arrow "↙" (x=13..20, y=18..24)
    for d in range(6):
        c.set(19 - d, 18 + d, white[6])
        c.set(20 - d, 18 + d, white[6])
    c.hline(13, 17, 24, white[6])  # arrow head bottom barb
    c.vline(13, 20, 24, white[6])  # arrow head left barb

    # Crisp White Destination Kanji/Romaji Pixel Text Bars (x=22..33, y=19..24)
    c.fill_rect(22, 19, 24, 21, white[6])
    c.fill_rect(26, 19, 28, 21, white[6])
    c.fill_rect(30, 19, 32, 21, white[6])
    c.hline(22, 32, 23, cw[4])  # small English romaji sub-caption line

    # --- Right Section (x=37..50): Mainline Route Shield "[E1]" + Straight-Ahead Arrow "↑" ---
    # Blue Expressway Route Number Shield (x=39..48, y=13..16)
    c.fill_rect(39, 13, 48, 16, blue[3])
    c.stroke_rect(39, 13, 48, 16, white[6])
    c.hline(41, 46, 14, white[6])
    c.hline(42, 45, 15, cw[5])

    # Bold Crisp White Straight-Ahead Arrow "↑" (x=42..46, y=18..24)
    c.vline(43, 18, 24, white[6])
    c.vline(44, 18, 24, white[6])
    c.hline(41, 46, 20, white[6])
    c.hline(42, 45, 19, white[6])

    c.save("jp-j16-highway-sign-gr")


# ---------------------------------------------------------------------------
# 8. jp-j16-speed-radar-orb (2x4 = 32x64, Class A)
#    Tall silver Japanese expressway automated speed-camera enforcement pole
#    ("Orbis" / オービス) with twin dark sensor housings.
# ---------------------------------------------------------------------------
def gen_speed_radar_orb() -> None:
    c = Canvas(32, 64)
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    kuro = P["kuro"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    glass = P["glass"]
    teal = P["teal"]
    concrete = P["concrete"]
    asphalt = P["asphalt"]

    # Ground drop shadow at bottom-right
    c.fill_rect(9, 58, 27, 61, asphalt[0])
    c.hline(11, 28, 62, asphalt[0])

    # 3/4 Reinforced Concrete Foundation Pier (x=10..23, y=54..60)
    c.hline(11, 22, 53, concrete[2])
    c.fill_rect(10, 54, 23, 57, concrete[5])  # 4px 3/4 concrete top bevel
    c.hline(11, 22, 54, concrete[6])
    c.hline(10, 23, 57, white[5])
    c.fill_rect(10, 58, 23, 60, concrete[3])
    c.hline(10, 23, 60, concrete[1])

    # Heavy Steel Anchor Flange with Gusset Ribs (x=12..21, y=51..54)
    c.fill_rect(12, 52, 21, 54, steel[4])
    c.hline(13, 20, 52, cw[5])
    for bx in (13, 16, 20):
        c.set(bx, 53, steel[1])

    # Tall Heavy Silver Galvanized Enforcement Mast Pole (x=14..19, y=3..52)
    draw_galvanized_pole(c, 14, 3, 52, width=6)
    # Side maintenance climbing step rungs along pole shaft
    for ry in range(32, 50, 4):
        c.hline(20, 21, ry, steel[4])
        c.set(21, ry + 1, steel[2])

    # Roadside Locked Stainless Computer Control Cabinet at lower left (制御盤, x=5..13, y=39..52)
    c.hline(6, 12, 38, steel[2])
    c.fill_rect(5, 39, 13, 42, cw[5])  # 4px 3/4 weather-sloped cabinet top
    c.hline(6, 12, 39, white[6])
    c.hline(5, 13, 42, white[6])
    c.fill_rect(5, 43, 13, 52, cw[3])
    c.stroke_rect(5, 43, 13, 52, steel[2])
    c.hline(7, 11, 45, steel[2])  # cooling vent louvers
    c.hline(7, 11, 47, steel[2])
    c.set(11, 48, kuro[1])        # cabinet key lock
    c.fill_rect(7, 49, 10, 50, yellow[4])  # high-voltage warning decal

    # Horizontal Galvanized Crossbar Frame holding Twin Orbis Housings (x=3..28, y=15..18)
    c.hline(3, 28, 15, white[6])
    c.hline(3, 28, 16, steel[4])
    c.hline(3, 28, 17, steel[2])

    # --- Twin Armored Silver & Dark Orbis Sensor Housings (Left = IR Strobe, Right = Speed Camera) ---
    for hx0, is_flash in ((3, True), (18, False)):
        # Class A 5px Deep 3/4 Silver Sun-Shield Roof Hood (x=hx0..hx0+10, y=8..12)
        c.hline(hx0 + 1, hx0 + 9, 7, steel[2])
        c.fill_rect(hx0, 8, hx0 + 10, 12, cw[4])
        c.fill_rect(hx0 + 1, 8, hx0 + 8, 10, cw[5])
        c.hline(hx0 + 1, hx0 + 8, 8, white[6])
        c.hline(hx0, hx0 + 10, 12, white[6])  # crisp 1px front sun-visor edge

        # Outer armored silver side cheeks & deep dark recessed sensor cavity (y=13..23)
        c.fill_rect(hx0, 13, hx0 + 10, 23, steel[3])
        c.vline(hx0, 8, 23, steel[2])
        c.vline(hx0 + 10, 8, 23, steel[1])
        c.hline(hx0, hx0 + 10, 23, steel[1])
        # Deep dark hooded interior cavity (x=hx0+1..hx0+9, y=13..22)
        c.fill_rect(hx0 + 1, 13, hx0 + 9, 22, kuro[0])
        c.hline(hx0 + 1, hx0 + 9, 13, kuro[1])

        if is_flash:
            # Left Housing: Menacing Deep-Crimson Infrared Strobe Flash Reflector Grid!
            c.fill_rect(hx0 + 2, 15, hx0 + 8, 20, red[1])
            c.fill_rect(hx0 + 3, 16, hx0 + 7, 19, red[3])
            c.fill_rect(hx0 + 4, 16, hx0 + 6, 18, red[4])
            c.set(hx0 + 4, 16, orange[5])  # hot ruby flash tube glint
            c.set(hx0 + 7, 21, red[4])     # armed red LED
        else:
            # Right Housing: Multi-Coated Telephoto Enforcement Camera Lens!
            c.stroke_rect(hx0 + 2, 15, hx0 + 8, 21, steel[4])  # metallic lens barrel ring
            c.fill_rect(hx0 + 3, 16, hx0 + 7, 20, glass[1])
            c.fill_rect(hx0 + 4, 17, hx0 + 6, 19, glass[3])
            c.set(hx0 + 4, 17, glass[6])   # crisp cyan optical lens reflection
            c.set(hx0 + 5, 18, glass[5])
            c.set(hx0 + 8, 21, teal[5])    # active radar link LED

    # Lower Center Doppler Millimeter-Wave Radar Horn & Warning Plaque (x=11..22, y=26..31)
    c.fill_rect(11, 26, 22, 27, cw[5])  # 2px 3/4 top edge
    c.fill_rect(11, 28, 22, 31, kuro[1])
    c.stroke_rect(11, 28, 22, 31, steel[3])
    c.fill_rect(13, 29, 20, 30, white[5])
    c.hline(14, 19, 29, red[3])  # red/white radar enforcement plate motif

    c.save("jp-j16-speed-radar-orb")


# ---------------------------------------------------------------------------
# 9. jp-j16-road-stop-mark (3x2 = 48x32, Class C)
#    Walkable ground decal of bold white Japanese asphalt road marking
#    ('止まれ' style) above a thick white stop bar.
# ---------------------------------------------------------------------------
def gen_road_stop_mark() -> None:
    c = Canvas(48, 32)
    tarmac = P["tarmac"]
    lane = P["lane"]
    white = P["white"]
    cw = P["coolwhite"]

    # Low-contrast weathered dark Japanese asphalt patch (x=1..46, y=1..30) with chamfered corners
    for y in range(1, 31):
        for x in range(1, 47):
            # Chamfer 4 corners by 2px so ground decal blends organically onto street maps
            if (x + y <= 3) or ((47 - x) + y <= 3) or (x + (31 - y) <= 3) or ((47 - x) + (31 - y) <= 3):
                continue
            # Subtle coarse asphalt aggregate grain + vertical wheel-path polish (x=11..17, 30..36)
            in_wheel_track = (11 <= x <= 17) or (30 <= x <= 36)
            h_val = (x * 7 + y * 13 + (x ^ y) * 3) % 11
            if x in (1, 46) or y in (1, 30):
                col = tarmac[0]
            elif in_wheel_track:
                col = tarmac[3] if h_val < 5 else (tarmac[4] if h_val == 5 else tarmac[2])
            else:
                col = tarmac[2] if h_val < 6 else (tarmac[1] if h_val < 9 else tarmac[3])
            c.set(x, y, col)

    # Subtle weathered crack line in asphalt top-right & bottom-left
    for cx, cy in ((38, 3), (39, 4), (40, 4), (8, 28), (9, 28), (10, 29)):
        c.set(cx, cy, tarmac[0])

    # Helper to paint weathered road-thermoplastic white pixel (slightly worn in tire tracks!)
    def paint_road_white(px: int, py: int, is_bottom_edge: bool = False) -> None:
        in_track = (12 <= px <= 16) or (31 <= px <= 35)
        wear = (px * 5 + py * 3) % 7 == 0
        if is_bottom_edge:
            c.set(px, py, cw[2] if in_track else white[3])
        elif in_track and wear:
            c.set(px, py, lane[5])
        elif wear:
            c.set(px, py, white[4])
        else:
            c.set(px, py, white[6] if py % 2 == 0 else white[5])

    def fill_paint_rect(x1: int, y1: int, x2: int, y2: int) -> None:
        for py in range(y1, y2 + 1):
            for px in range(x1, x2 + 1):
                paint_road_white(px, py)
        # 1px thermoplastic paint relief shadow on bottom edge
        for px in range(x1, x2 + 1):
            if c.img.getpixel((px, min(30, y2 + 1)))[:3] not in (white[5][:3], white[6][:3], white[4][:3]):
                c.set(px, min(30, y2 + 1), tarmac[0])

    # --- Bold White Japanese Asphalt Road Marking: "止 ま れ" (y=5..18) ---
    # 1) '止' (x=6..16, y=5..18)
    fill_paint_rect(10, 5, 11, 17)   # center vertical stem
    fill_paint_rect(12, 10, 15, 11)  # middle right horizontal branch
    fill_paint_rect(6, 9, 7, 17)     # left shorter vertical stem
    fill_paint_rect(5, 16, 16, 17)   # bottom full horizontal baseline

    # 2) 'ま' (x=19..29, y=5..18)
    fill_paint_rect(24, 5, 25, 15)   # central vertical spine
    fill_paint_rect(19, 7, 28, 8)    # upper horizontal bar
    fill_paint_rect(20, 11, 28, 12)  # lower horizontal bar
    fill_paint_rect(20, 14, 25, 15)  # top of bottom loop
    fill_paint_rect(19, 15, 20, 17)  # left wall of bottom loop
    fill_paint_rect(24, 15, 25, 17)  # right wall of bottom loop
    fill_paint_rect(20, 17, 24, 18)  # bottom curve of loop (leaving clean hole at x=21..23, y=16!)
    fill_paint_rect(26, 15, 29, 17)  # rightward tail sweep of 'ま'

    # 3) 'れ' (x=32..43, y=5..18)
    fill_paint_rect(34, 5, 35, 18)   # left vertical post
    fill_paint_rect(32, 8, 35, 9)    # left upper horizontal cross-stroke
    fill_paint_rect(32, 14, 33, 15)  # left lower diagonal kick
    fill_paint_rect(33, 12, 34, 13)
    fill_paint_rect(36, 9, 37, 10)   # arch rising right from post
    fill_paint_rect(37, 7, 40, 8)    # upper right arch peak
    fill_paint_rect(39, 8, 40, 16)   # right vertical descent
    fill_paint_rect(40, 16, 43, 17)  # bottom-right outward hook ('れ' tail)

    # --- Thick White Horizontal Japanese Stop Bar (停止線, x=4..43, y=23..26) ---
    for py in range(23, 27):
        for px in range(4, 44):
            paint_road_white(px, py, is_bottom_edge=(py == 26))
    c.hline(4, 43, 27, tarmac[0])

    c.save("jp-j16-road-stop-mark")


# ---------------------------------------------------------------------------
# 10. jp-j16-road-zebra-jp (4x2 = 64x32, Class C)
#     Walkable ground decal of crisp white Japanese pedestrian crosswalk
#     zebra stripes painted across weathered dark asphalt.
# ---------------------------------------------------------------------------
def gen_road_zebra_jp() -> None:
    c = Canvas(64, 32)
    tarmac = P["tarmac"]
    lane = P["lane"]
    white = P["white"]
    cw = P["coolwhite"]
    yellow = P["yellow"]

    # Low-contrast weathered dark Japanese asphalt mat (x=1..62, y=1..30) with chamfered corners
    for y in range(1, 31):
        for x in range(1, 63):
            if (x + y <= 3) or ((63 - x) + y <= 3) or (x + (31 - y) <= 3) or ((63 - x) + (31 - y) <= 3):
                continue
            in_wheel_track = (15 <= x <= 21) or (42 <= x <= 48)
            h_val = (x * 11 + y * 7 + (x ^ y) * 5) % 12
            if x in (1, 62) or y in (1, 30):
                col = tarmac[0]
            elif in_wheel_track:
                col = tarmac[3] if h_val < 6 else (tarmac[4] if h_val == 6 else tarmac[2])
            else:
                col = tarmac[2] if h_val < 7 else (tarmac[1] if h_val < 10 else tarmac[3])
            c.set(x, y, col)

    # Subtle dark asphalt cracks & aggregate flecks between stripes
    for cx, cy in ((12, 7), (12, 8), (13, 9), (31, 21), (32, 22), (51, 11), (52, 12)):
        c.set(cx, cy, tarmac[0])

    # Subtle yellow tactile curb-approach warning dots (点字鋲 motif) at far left & right edges
    for ty in (9, 16, 23):
        c.set(3, ty, yellow[3])
        c.set(60, ty, yellow[3])

    # 6 Symmetric Modern Japanese Ladderless Zebra Stripes (はしご抜き横断歩道)
    # 6 stripes of width 6px with 4px asphalt gaps: x = 6..11, 16..21, 26..31, 32->wait:
    # Exact centering across 64px: 6*6 + 5*4 = 56px -> x = 4..9, 14..19, 24..29, 34..39, 44..49, 54..59?
    # Wait: with tactile dots at x=3 and x=60, let's place 6 crisp 6px stripes at:
    # x = 5..10, 15..20, 25..30, 34..39, 44..49, 54..59 (margins: 5px left, 4px gaps, 5px right -> symmetric!)
    stripe_ranges = [(5, 10), (15, 20), (25, 30), (34, 39), (44, 49), (54, 59)]
    for sx1, sx2 in stripe_ranges:
        for py in range(4, 27):
            for px in range(sx1, sx2 + 1):
                in_tire_wear = (15 <= px <= 20) or (44 <= px <= 49)
                scuff = ((px * 7 + py * 11) % 9 == 0)
                if py == 26:
                    # 1px painted thermoplastic front-bottom bevel
                    c.set(px, py, cw[2] if in_tire_wear else white[3])
                elif py == 4:
                    # Crisp top-left lit white paint edge
                    c.set(px, py, white[6])
                elif in_tire_wear and scuff and (10 <= py <= 21):
                    # Authentic tire-track wear streak across busy lane stripes
                    c.set(px, py, lane[4] if (px + py) % 2 == 0 else cw[3])
                elif scuff:
                    c.set(px, py, white[4])
                else:
                    c.set(px, py, white[6] if (px == sx1 or py <= 6) else white[5])
        # Subtle 1px dark paint relief shadow below each white bar
        c.hline(sx1, sx2, 27, tarmac[0])

    c.save("jp-j16-road-zebra-jp")


# ---------------------------------------------------------------------------
# 4x QA Preview Contact Sheet Builder (with 1x Corner Thumbnails & Grid)
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 3
    rows = 4
    cell_w = 380
    cell_h = 320
    header_h = 46

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J16 Japanese Vehicles - Batch j16_b08 Traffic Signals, Roadwork & Expressway (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 10 + (256 - up.height) // 2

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

        # 1x corner thumbnail in bottom-right of cell
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 8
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
    gen_traffic_light_h()
    gen_ped_signal_jp()
    gen_etc_toll_arch()
    gen_roadwork_barric()
    gen_roadwork_sign_j()
    gen_led_arrow_board()
    gen_highway_sign_gr()
    gen_speed_radar_orb()
    gen_road_stop_mark()
    gen_road_zebra_jp()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
