#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8, Abandoned School, Hospital & Ruins
Batch j18_b10 — 8번출구·폐허·탐험 마이크로소품 (10 Class C micro-props, all 32x16 px / 2x1 tiles)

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

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if (x in (x1, x2)) and (y in (y1, y2)):
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# 1. jp-j18-crowbar-boltcut (32x16, 2x1, Class C)
# Red-painted iron pry crowbar resting beside heavy green steel bolt cutters.
# ==============================================================================
def gen_crowbar_boltcut() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    mp = P["maple"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gr = P["green"]
    fl = P["foliage"]
    md = P["midori"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows (bottom-right offset)
    c.shadow_oval(7.5, 11.8, 6.2, 2.2, pv[0], pv[1])
    c.shadow_oval(22.8, 12.0, 6.8, 2.5, pv[0], pv[1])

    # --- LEFT: Red-Painted Forged Gooseneck Pry Crowbar (x=1..14, y=2..14) ---
    # Gooseneck hook curve at top-left (x=1..7, y=2..6) with bare steel nail-puller claw
    c.hline(3, 6, 2, mp[0])            # outer top dark contour of gooseneck hook
    c.set(2, 3, st[1])
    c.set(7, 3, mp[0])
    # Bare forged steel split pry claw pointing left-down (x=1..4, y=3..6)
    c.set(3, 3, wh[6])                 # gleaming steel gooseneck highlight
    c.set(4, 3, rd[5])                 # red enamel transition
    c.set(5, 3, rd[4])
    c.set(6, 3, rd[3])
    c.set(1, 4, cw[5])                 # upper claw prong tip
    c.set(2, 4, st[4])
    c.set(1, 6, st[5])                 # lower claw prong tip (V-notch gap at (1, 5)!)
    c.set(2, 5, kr[0])                 # dark V-slot nail-puller notch
    c.set(2, 6, st[3])
    c.set(3, 4, st[3])
    c.set(3, 5, st[1])

    # Diagonal hexagonal red-painted iron shaft (from (5,4) down-right to (12,11))
    shaft_steps = [
        (5, 4), (6, 5), (7, 6), (8, 7), (9, 8), (10, 9), (11, 10), (12, 11)
    ]
    for sx, sy in shaft_steps:
        c.set(sx, sy - 1, mp[0])       # crisp upper dark-maroon contour
        c.set(sx, sy, rd[5])           # sunlit hexagonal top ridge
        c.set(sx + 1, sy, rd[4])       # mid-red bar face
        c.set(sx - 1, sy + 1, mp[1])   # 3/4 underside shadow bevel
        c.set(sx, sy + 1, mp[2])       # lower front facet
    # Slight chipped-steel wear fleck mid-shaft
    c.set(8, 7, cw[4])

    # Flattened bare-steel chisel pry tip at bottom-right of crowbar (x=11..14, y=11..13)
    c.set(12, 11, st[4])
    c.set(13, 11, cw[5])
    c.set(14, 12, wh[6])               # sharp polished pry bevel edge
    c.set(13, 12, st[4])
    c.set(12, 12, st[2])
    c.hline(12, 14, 13, kr[0])         # underside contact contour

    # --- RIGHT: Heavy Industrial Green Steel Bolt Cutters (x=16..30, y=1..14) ---
    # Heavy forged dark-steel compound cutter jaws at top (x=20..26, y=1..6)
    c.hline(22, 24, 1, kr[0])          # closed jaw apex contour
    c.set(21, 2, kr[0])
    c.set(25, 2, kr[0])
    c.set(22, 2, wh[6])                # razor-beveled silver cutting edge left
    c.set(23, 2, kr[1])                # tight jaw bite seam
    c.set(24, 2, cw[4])                # right cutting edge
    # Broad forged jaw cheeks (y=3..4)
    c.vline(20, 3, 5, kr[0])
    c.vline(26, 3, 5, kr[0])
    c.fill_rect(21, 3, 25, 4, st[3])
    c.set(21, 3, cw[5])                # sunlit steel cheek
    c.set(23, 3, kr[0])                # central jaw split line
    c.set(23, 4, kr[0])
    c.set(21, 4, wh[6])                # left pivot bolt head glint
    c.set(25, 4, st[5])                # right pivot bolt head glint

    # Compound eccentric hinge link plate (x=20..26, y=5..6)
    c.fill_rect(21, 5, 25, 6, kr[2])
    c.hline(21, 25, 5, st[2])
    c.set(22, 5, st[5])                # compound hinge bolt L
    c.set(24, 5, st[4])                # compound hinge bolt R
    c.set(23, 6, kr[0])

    # Twin flared green-enameled tubular steel handle arms (y=7..11)
    # Left handle arm angling from x=21 down-left to x=18
    left_arm = [(21, 7), (20, 8), (19, 9), (19, 10)]
    for ax, ay in left_arm:
        c.set(ax - 1, ay, md[0])       # outer left dark contour
        c.set(ax, ay, fl[5])           # sunlit green cylindrical top
        c.set(ax + 1, ay, gr[3])       # inner green cylinder shade
        c.set(ax + 2, ay, md[0])       # inner gap contour
    # Right handle arm angling from x=25 down-right to x=27
    right_arm = [(25, 7), (26, 8), (27, 9), (27, 10)]
    for ax, ay in right_arm:
        c.set(ax - 2, ay, md[0])
        c.set(ax - 1, ay, fl[5])       # sunlit top-left edge of right arm
        c.set(ax, ay, gr[3])
        c.set(ax + 1, ay, md[1])

    # Ribbed Black Rubber Ergonomic Grips at ends of both arms (y=11..13)
    # Left rubber grip (x=17..20, y=11..13)
    c.fill_rect(17, 11, 19, 13, kr[1])
    c.vline(18, 11, 12, kr[4])         # cylindrical rubber highlight
    c.set(17, 12, kr[3])
    c.hline(17, 19, 13, kr[0])
    # Right rubber grip (x=26..29, y=11..13)
    c.fill_rect(27, 11, 29, 13, kr[1])
    c.vline(27, 11, 12, kr[4])
    c.set(28, 12, kr[2])
    c.hline(27, 29, 13, kr[0])

    c.save("jp-j18-crowbar-boltcut")


# ==============================================================================
# 2. jp-j18-gas-mask-filter (32x16, 2x1, Class C)
# Industrial black respirator dust mask beside a spare yellow filter cartridge
# and safety goggles.
# ==============================================================================
def gen_gas_mask_filter() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gl = P["glass"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.0, 12.2, 6.2, 2.3, pv[0], pv[1])
    c.shadow_oval(17.5, 12.4, 3.3, 1.8, pv[0], pv[1])
    c.shadow_oval(25.5, 11.4, 5.2, 2.2, pv[0], pv[1])

    # --- LEFT: Industrial Black Twin-Filter Half-Face Respirator Mask (x=1..13, y=2..13) ---
    # Grey elastic head-harness strap loop curving behind mask (x=4..10, y=2..4)
    c.hline(5, 9, 2, kr[2])
    c.set(4, 3, st[3])
    c.set(10, 3, kr[1])
    c.set(3, 4, kr[2])
    c.set(11, 4, kr[1])

    # Molded dark charcoal silicone nose-bridge & snout cup in 3/4 view (x=4..10, y=4..12)
    c.hline(6, 8, 4, kr[0])
    c.fill_rect(5, 5, 9, 11, kr[2])
    c.vline(4, 6, 10, kr[0])
    c.vline(10, 6, 10, kr[0])
    c.hline(5, 9, 12, kr[0])
    # Sunlit silicone nose-bridge ridge (x=6..7, y=5..7)
    c.set(6, 5, st[5])
    c.set(7, 5, kr[4])
    c.set(6, 6, kr[4])
    # Front circular exhalation valve cover grille (x=6..8, y=8..10)
    c.fill_rect(6, 8, 8, 10, kr[3])
    c.set(6, 8, cw[4])                 # valve cap rim highlight
    c.set(7, 9, kr[0])                 # dark central breather louver slot
    c.set(7, 11, kr[1])

    # Twin side round particulate/vapor filter cartridges attached to cheeks!
    # Left cheek cartridge (x=1..4, y=7..11)
    c.fill_rect(1, 7, 3, 10, kr[1])
    c.hline(1, 3, 7, yl[5])            # yellow NIOSH/JIS filter band highlight
    c.hline(1, 3, 8, pk[4])            # magenta P100 particulate ring accent
    c.hline(2, 3, 9, st[4])            # grey intake grille face
    c.set(2, 8, wh[6])
    c.hline(1, 3, 11, kr[0])
    # Right cheek cartridge (x=10..13, y=7..11)
    c.fill_rect(11, 7, 13, 10, kr[1])
    c.hline(11, 13, 7, yl[4])
    c.hline(11, 13, 8, pk[3])
    c.hline(11, 12, 9, st[3])
    c.hline(11, 13, 11, kr[0])

    # --- CENTER: Spare Yellow Chemical Filter Cartridge Standing Upright (x=15..20, y=6..13) ---
    # 3/4 elliptical yellow filter top cap (x=15..19, y=6..9)
    c.hline(16, 18, 6, dw[1])
    c.hline(15, 19, 7, yl[5])
    c.set(16, 7, wh[6])                # bright yellow cap glint
    c.hline(15, 19, 8, yl[4])
    c.set(17, 7, kr[1])                # dark threaded central bayonet port!
    c.set(17, 8, st[3])
    # Cylindrical yellow & charcoal filter canister wall (x=15..19, y=9..12)
    c.hline(15, 19, 9, or_[3])         # front rim bevel
    c.hline(15, 19, 10, kr[2])         # dark charcoal band
    c.set(16, 10, kr[4])
    c.hline(15, 19, 11, yl[4])         # lower yellow stripe
    c.set(19, 11, or_[2])
    c.hline(16, 18, 12, dw[0])

    # --- RIGHT: Clear Polycarbonate Safety Goggles in 3/4 Perspective (x=21..30, y=3..11) ---
    # Dark elastic goggle headband looping behind (x=23..29, y=3..5)
    c.hline(24, 28, 3, kr[2])
    c.set(22, 4, kr[3])
    c.set(29, 4, kr[1])

    # Thick wraparound translucent top shroud & white/grey rubber frame (x=21..30, y=5..10)
    c.hline(22, 29, 5, cw[2])
    c.hline(21, 30, 6, wh[6])          # sunlit top ventilated goggle frame
    c.set(24, 6, cw[3])                # micro vent perforation dots on top shroud
    c.set(27, 6, cw[3])
    c.vline(21, 7, 9, cw[2])
    c.vline(30, 7, 9, gl[2])

    # Wide 3/4 pale-cyan protective polycarbonate lens front (x=22..29, y=7..10)
    c.fill_rect(22, 7, 29, 9, gl[5])
    c.hline(22, 25, 7, gl[6])
    c.set(23, 7, wh[6])                # crisp diagonal glass specular reflection
    c.set(22, 8, wh[6])
    c.set(27, 8, gl[6])
    # Center nose-bridge arch notch at bottom of goggles (x=25..26, y=9..10)
    c.hline(22, 24, 10, gl[2])         # left lower lens rim
    c.hline(25, 26, 9, cw[3])          # raised nose-bridge arch
    c.hline(27, 29, 10, gl[1])         # right lower lens rim

    c.save("jp-j18-gas-mask-filter")


# ==============================================================================
# 3. jp-j18-radio-flashlight (32x16, 2x1, Class C)
# Rugged black walkie-talkie transceiver beside a bright aluminum LED flashlight
# and spare batteries.
# ==============================================================================
def gen_radio_flashlight() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gr = P["green"]
    fl = P["foliage"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    gl = P["glass"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 11, 14, pv[0], pv[1])
    c.shadow_rect(12, 9, 23, 12, pv[0], pv[1])
    c.shadow_rect(24, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Rugged Black Walkie-Talkie Transceiver (x=1..10, y=1..13) ---
    # Rubberized stubby UHF whip antenna on top-left (x=3..4, y=1..4)
    c.vline(3, 1, 4, kr[3])
    c.vline(4, 1, 4, kr[0])
    c.set(3, 1, st[4])                 # antenna tip glint
    # Top rotary volume/channel knob on top-right (x=7..8, y=3..4)
    c.hline(7, 8, 3, kr[3])
    c.set(7, 4, or_[4])                # orange anodized weather-seal ring!
    c.set(8, 4, kr[1])

    # Rugged ABS transceiver body in 3/4 view (x=2..10, y=4..13)
    c.stroke_rect(2, 4, 10, 11, kr[0])
    c.hline(3, 9, 13, kr[0])
    c.vline(2, 11, 12, kr[1])
    c.vline(10, 11, 12, kr[0])
    # Orange rubber Push-To-Talk (PTT) side button jutting on left edge (x=1, y=6..8)
    c.vline(1, 6, 8, or_[4])
    c.set(1, 6, or_[5])

    # Top face of walkie-talkie (x=3..9, y=5..10)
    c.fill_rect(3, 5, 9, 10, kr[2])
    c.hline(3, 9, 5, kr[4])            # top housing bevel
    # Glowing emerald-green backlit LCD channel display (x=4..7, y=6..7)
    c.fill_rect(4, 6, 7, 7, fl[6])
    c.set(4, 6, wh[6])
    c.set(5, 7, gr[2])                 # micro channel digit '08' ticks
    c.set(7, 7, gr[2])
    c.set(8, 6, rd[5])                 # glowing red RX/TX indicator LED!

    # Moulded speaker louver grille & keypad below screen (x=4..8, y=8..10)
    c.hline(4, 8, 8, kr[0])
    c.hline(4, 8, 9, st[3])
    c.hline(4, 8, 10, kr[0])
    # 2px 3/4 bottom front thickness (y=11..12) with charging contacts
    c.hline(3, 9, 11, kr[3])
    c.hline(3, 9, 12, kr[1])
    c.set(5, 12, yl[4])                # brass drop-in charger contact L
    c.set(7, 12, yl[4])                # brass drop-in charger contact R

    # --- CENTER: Bright Brushed-Aluminum Tactical LED Flashlight (x=11..22, y=3..11) ---
    # Cylindrical silver aluminum body barrel (x=11..17, y=5..9)
    c.hline(12, 17, 5, st[2])
    c.vline(11, 6, 8, kr[2])           # black rubber tail-switch button on left end
    c.set(11, 6, st[4])
    c.hline(12, 17, 6, wh[6])          # bright specular aluminum top highlight!
    c.hline(12, 17, 7, cw[4])          # brushed silver mid-barrel
    # Fine diamond knurling texture along barrel
    for kx in (13, 15, 17):
        c.set(kx, 7, st[4])
    c.hline(12, 17, 8, st[3])          # lower cylindrical roll-off
    c.hline(12, 17, 9, st[1])

    # Flared machined-aluminum LED reflector head facing right in 3/4 (x=18..22, y=3..10)
    c.hline(18, 21, 3, st[2])
    c.hline(18, 21, 4, wh[6])          # gleaming machined bezel top edge
    c.fill_rect(18, 5, 20, 8, cw[4])
    c.vline(18, 5, 8, st[5])           # cooling fin groove highlight
    c.hline(18, 20, 8, st[3])
    c.hline(18, 21, 9, st[1])
    c.hline(19, 21, 10, kr[0])
    # 3/4 Elliptical glowing cool-white LED lens face (x=21..22, y=4..9)
    c.vline(22, 5, 8, st[3])
    c.fill_rect(21, 5, 21, 8, gl[6])
    c.set(21, 5, wh[6])
    c.set(21, 7, yl[5])                # warm CREE LED die visible inside reflector!
    c.set(22, 6, wh[6])
    c.set(22, 7, gl[5])

    # --- RIGHT: Pair of Spare AA Alkaline Batteries (2px clear gap from flashlight, x=24..30) ---
    # Battery 1 (upper horizontal AA cell, x=25..30, y=4..7)
    c.hline(25, 29, 4, dw[1])
    c.hline(25, 27, 5, kr[4])          # sunlit black jacket top
    c.hline(25, 27, 6, kr[1])          # shaded black jacket bottom
    c.hline(28, 29, 5, or_[5])         # gleaming copper-gold positive end!
    c.set(28, 5, yl[5])
    c.hline(28, 29, 6, or_[3])
    c.set(30, 5, wh[6])                # silver positive button terminal nub!
    c.set(30, 6, st[3])
    c.hline(25, 29, 7, kr[0])

    # Battery 2 (lower foreground horizontal AA cell, oriented left, x=24..30, y=10..13)
    c.hline(25, 30, 10, dw[1])
    c.set(24, 11, wh[6])               # silver positive terminal nub pointing left!
    c.set(24, 12, st[3])
    c.hline(25, 26, 11, yl[5])         # gleaming copper-gold top band
    c.hline(25, 26, 12, or_[3])
    c.hline(27, 30, 11, kr[4])         # black alkaline body
    c.hline(27, 30, 12, kr[1])
    c.hline(25, 30, 13, kr[0])

    c.save("jp-j18-radio-flashlight")


# ==============================================================================
# 4. jp-j18-medical-chart-s (32x16, 2x1, Class C)
# Scattered yellowed Japanese hospital patient clipboard, glass syringe and
# spilled amber pill bottle.
# ==============================================================================
def gen_medical_chart_s() -> None:
    c = Canvas(32, 16)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    cr = P["cream"]
    sw = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    rd = P["red"]
    mp = P["maple"]
    tl = P["tile"]
    gl = P["glass"]
    or_ = P["orange"]
    yl = P["yellow"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 14, 14, pv[0], pv[1])
    c.shadow_rect(15, 11, 20, 14, pv[0], pv[1])
    c.shadow_oval(26.0, 9.8, 4.8, 2.5, pv[0], pv[1])

    # --- LEFT: Yellowed Japanese Hospital Patient Clipboard (Karute, x=1..13, y=1..13) ---
    # Pressed brown masonite clipboard backing board in 3/4 view (x=1..13, y=2..13)
    c.stroke_rect(1, 2, 13, 12, dw[1])
    c.hline(2, 12, 13, dw[0])          # 1px 3/4 front board thickness
    c.fill_rect(2, 3, 12, 11, wd[4])
    c.hline(2, 12, 3, cd[4])           # sunlit top wood rim
    c.vline(2, 3, 11, cd[4])

    # Chrome spring clipboard clip centered at top edge (x=5..9, y=1..3)
    c.hline(6, 8, 1, st[2])
    c.hline(5, 9, 2, wh[6])            # gleaming chrome clip top bar
    c.hline(5, 9, 3, st[3])
    c.set(7, 2, cw[4])

    # Aged yellowed hospital patient chart paper sheet (x=3..11, y=4..11)
    c.fill_rect(3, 4, 11, 11, cr[5])
    c.hline(3, 9, 4, cr[6])
    # Slightly dog-eared yellowed corner & damp stain at bottom-right (x=10..11, y=10..11)
    c.set(11, 10, sw[4])
    c.set(10, 11, sw[4])
    c.set(11, 11, wd[4])               # folded corner revealing wood underneath!
    # Tiny red hospital cross / hanko stamp + ruled medical chart lines!
    c.set(4, 5, rd[4])                 # red hospital emblem / urgent stamp
    c.set(5, 5, rd[3])
    c.hline(7, 10, 5, tl[3])           # patient name header line
    c.hline(4, 10, 7, st[4])           # chart grid row 1
    c.hline(4, 9, 9, st[4])            # chart grid row 2
    c.set(6, 8, mp[3])                 # red fever spike dot on chart!
    c.set(8, 8, tl[2])

    # --- CENTER: Vintage Reusable Glass & Steel Medical Syringe (x=15..19, y=2..14) ---
    # Stainless steel T-bar plunger handle at top (x=16..18, y=2..4)
    c.hline(16, 18, 2, wh[6])          # flat thumb-rest disc
    c.vline(17, 3, 4, st[4])           # plunger shaft
    # Clear cylindrical glass syringe barrel in 3/4 (x=15..19, y=5..10)
    c.hline(15, 19, 5, cw[5])          # flared glass finger-flange collar!
    c.vline(15, 6, 10, gl[2])
    c.vline(19, 6, 10, gl[1])
    c.vline(16, 6, 10, wh[6])          # crisp glass barrel specular highlight
    c.vline(17, 6, 8, gl[5])           # upper empty glass chamber
    c.vline(18, 6, 8, gl[4])
    # Rubber plunger stopper & pale-amber residual medicine inside lower barrel (y=8..10)
    c.hline(16, 18, 8, kr[2])          # dark rubber stopper ring
    c.hline(16, 18, 9, yl[4])          # pale amber serum liquid
    c.set(16, 9, yl[5])
    c.hline(16, 18, 10, st[4])         # stainless steel Luer-lock nose cone
    # Fine glinting hypodermic needle tip extending down (x=17, y=11..14)
    c.set(17, 11, st[3])
    c.set(17, 12, cw[5])
    c.set(17, 13, st[4])

    # --- RIGHT: Tipped Amber Glass Pill Bottle & Spilled Capsules (x=21..30, y=3..14) ---
    # Tipped brown-amber glass prescription bottle lying horizontally (x=23..30, y=4..9)
    # Open bottle mouth facing left (x=22..23, y=5..8)
    c.vline(22, 5, 8, dw[2])
    c.set(22, 5, or_[4])               # glass lip highlight
    c.set(22, 6, kr[0])                # dark open bottle throat
    c.set(22, 7, kr[0])
    # Cylindrical amber glass body (x=24..30, y=4..9)
    c.hline(24, 29, 4, dw[1])
    c.hline(24, 29, 5, yl[4])          # translucent amber top highlight!
    c.hline(24, 29, 6, or_[4])         # glowing amber glass mid
    c.hline(24, 29, 7, or_[2])         # deep amber shade
    c.hline(24, 29, 8, dw[2])
    c.hline(24, 29, 9, dw[0])
    c.vline(30, 5, 8, dw[1])           # bottle base right contour
    # White paper pharmacy prescription label wrapped around center (x=26..28, y=5..8)
    c.fill_rect(26, 5, 28, 8, wh[5])
    c.hline(26, 28, 5, wh[6])
    c.set(27, 6, rd[4])                # red '劇薬' / Rx warning bar on label
    c.set(27, 7, tl[3])

    # Fallen white ribbed plastic screw cap on floor at bottom-right (x=27..30, y=11..13)
    c.hline(28, 30, 11, wh[6])
    c.hline(27, 30, 12, cw[4])
    c.hline(28, 30, 13, cw[1])

    # Spilled white & red-and-white capsule pills scattered out of bottle mouth! (x=20..26, y=10..13)
    # Capsule 1 (x=21..22, y=10)
    c.set(21, 10, rd[4])
    c.set(22, 10, wh[6])
    # Capsule 2 (x=23..24, y=12)
    c.set(23, 12, wh[6])
    c.set(24, 12, rd[5])
    # White round tablet 3 (x=20, y=12)
    c.set(20, 12, wh[6])
    c.set(20, 13, cw[3])
    # White tablet 4 (x=25, y=10)
    c.set(25, 10, wh[6])

    c.save("jp-j18-medical-chart-s")


# ==============================================================================
# 5. jp-j18-cracked-glasses (32x16, 2x1, Class C)
# Dropped cracked eyeglasses resting beside a muddy lost Japanese indoor school
# uwabaki slipper.
# ==============================================================================
def gen_cracked_glasses() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    sl = P["soil"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 11, 15, 13, pv[0], pv[1])
    c.shadow_oval(23.5, 11.8, 6.5, 2.6, pv[0], pv[1])

    # --- LEFT: Dropped Unfolded Cracked Eyeglasses in 3/4 View (x=1..15, y=3..12) ---
    # Open folded-back dark acetate/metal temple arms receding up-back (y=3..7)
    # Left temple arm (x=2..5, y=3..7)
    c.set(4, 3, kr[2])                 # curved ear-hook tip
    c.set(5, 3, kr[1])
    c.set(3, 4, kr[3])
    c.set(2, 5, st[4])                 # silver temple hinge glint
    c.set(2, 6, kr[2])
    # Right temple arm (x=12..15, y=3..7)
    c.set(12, 3, kr[2])
    c.set(13, 3, kr[1])
    c.set(14, 4, kr[2])
    c.set(15, 5, kr[2])
    c.set(15, 6, st[3])

    # Front 3/4 Eyeglass Rims & Twin Lenses resting upright-tilted (x=1..15, y=7..12)
    # Left Lens Rim (x=1..7, y=7..11)
    c.stroke_rect(1, 7, 7, 11, kr[0])
    c.hline(2, 6, 7, kr[3])            # sunlit top black acetate brow-bar
    c.fill_rect(2, 8, 6, 10, gl[5])    # pale cyan prescription glass lens
    # Sharp diagonal spiderweb crack across the left lens!
    c.set(3, 8, wh[6])                 # bright white fractured glass edge
    c.set(4, 8, gl[1])                 # dark crack fissure
    c.set(4, 9, wh[6])
    c.set(5, 9, gl[1])
    c.set(3, 10, gl[2])
    c.set(5, 10, wh[6])

    # Nose bridge connecting left & right rims (x=8, y=8..9)
    c.set(8, 8, st[5])                 # silver nose-bridge bar
    c.set(8, 9, kr[1])

    # Right Lens Rim (x=9..15, y=7..11)
    c.stroke_rect(9, 7, 15, 11, kr[0])
    c.hline(10, 14, 7, kr[3])
    c.fill_rect(10, 8, 14, 10, gl[5])
    c.set(10, 8, wh[6])                # intact lens specular glint
    c.set(11, 8, gl[6])
    c.set(13, 10, gl[3])

    # --- RIGHT: Muddy Lost Japanese Indoor School Uwabaki Slipper (x=17..30, y=4..13) ---
    # Clean 3/4 horizontal-angled slip-on school shoe (heel on left x=17..22, red toe on right x=26..30)
    c.hline(18, 22, 4, cw[1])          # top heel collar contour
    c.hline(23, 27, 5, cw[1])          # smooth sloping vamp top contour
    c.hline(28, 29, 6, mp[1])          # toe-cap top contour
    c.vline(17, 5, 10, dw[1])          # heel back edge
    c.vline(30, 7, 11, mp[1])          # rounded red toe front edge
    c.hline(18, 25, 12, dw[1])         # muddy sole bottom contour
    c.hline(26, 29, 12, mp[0])         # red rubber toe-bumper bottom contour

    # Off-white canvas shoe body (x=18..27, y=5..10)
    c.fill_rect(18, 5, 22, 10, wh[5])
    c.fill_rect(23, 6, 26, 10, wh[5])
    c.hline(18, 22, 5, wh[6])          # sunlit white canvas collar rim
    c.hline(24, 26, 6, wh[6])          # sunlit canvas vamp

    # Dark shadowed foot opening & dirty cream insole inside slipper (x=19..22, y=6..8)
    c.fill_rect(19, 6, 22, 8, dw[2])   # deep shoe interior cavity
    c.hline(19, 21, 7, cr[3])          # dusty insole inside opening
    # White elastic instep band stretching cleanly across shoe throat (x=23, y=6..8)
    c.vline(23, 6, 8, wh[6])
    c.set(23, 8, cw[3])

    # Iconic Crimson-Red Rubber Uwabaki Toe-Cap Crescent & Continuous Rubber Outsole Rim!
    c.fill_rect(27, 7, 29, 10, rd[4])
    c.vline(26, 8, 10, rd[4])
    c.set(27, 7, rd[5])                # sunlit red rubber toe highlight
    c.set(28, 7, rd[5])
    c.hline(18, 25, 11, cr[3])         # off-white/muddy rubber sole sidewall
    c.hline(26, 29, 11, rd[3])         # red rubber front toe bumper lip!

    # Realistic dried brown mud stains & scuffs splashed along lower canvas heel & arch!
    c.set(18, 9, sl[2])
    c.set(19, 10, sl[3])
    c.set(20, 10, wd[3])
    c.set(21, 10, sl[2])
    c.set(22, 9, sl[3])
    c.set(23, 10, wd[2])
    c.set(20, 11, sl[2])
    c.set(21, 11, sl[1])

    c.save("jp-j18-cracked-glasses")


# ==============================================================================
# 6. jp-j18-padlock-chain (32x16, 2x1, Class C)
# Heavy rusted brass padlock tangled with cut iron chain links and a ring of old
# keys.
# ==============================================================================
def gen_padlock_chain() -> None:
    c = Canvas(32, 16)
    yl = P["yellow"]
    or_ = P["orange"]
    br = P["brick"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    mp = P["maple"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 11, 14, pv[0], pv[1])
    c.shadow_oval(16.8, 11.5, 5.5, 2.6, pv[0], pv[1])
    c.shadow_oval(26.8, 11.6, 4.2, 2.5, pv[0], pv[1])

    # --- LEFT: Heavy Rusted Solid-Brass Padlock with Cut U-Shackle (x=2..10, y=1..13) ---
    # Hardened steel U-shackle at top (x=3..9, y=1..6) — right leg freshly sheared open!
    c.hline(4, 8, 1, kr[0])
    c.set(3, 2, kr[0])
    c.set(9, 2, kr[0])
    c.hline(4, 8, 2, wh[6])            # gleaming top curve of steel shackle
    c.vline(3, 3, 6, st[4])            # intact left shackle leg entering lock body
    c.vline(4, 3, 6, kr[1])
    c.set(8, 3, st[3])                 # right shackle leg
    c.set(9, 3, st[2])
    c.set(9, 4, wh[6])                 # bright freshly bolt-cut silver shear face!
    # 1px air gap at y=5 showing the shackle was snipped cleanly!

    # Chunky 3/4 rectangular tarnished & rust-spotted brass padlock body (x=2..10, y=6..13)
    c.stroke_rect(2, 6, 10, 12, dw[0])
    c.hline(3, 9, 13, dw[0])
    # 3/4 top brass shoulder plate (x=3..9, y=6..7)
    c.hline(3, 9, 6, yl[5])
    c.set(3, 6, wh[6])                 # brass shoulder corner glint
    c.set(4, 6, kr[0])                 # left shackle hole
    c.set(8, 6, kr[0])                 # empty right shackle socket hole!
    c.hline(3, 9, 7, yl[4])

    # Laminated / solid brass front face with rust oxidation patches (x=3..9, y=8..12)
    c.fill_rect(3, 8, 9, 11, yl[3])
    c.vline(3, 8, 11, yl[4])           # sunlit left brass bevel
    c.vline(9, 8, 11, or_[2])          # shaded right brass edge
    # Rust & corrosion streaks from decades in damp ruins
    c.set(4, 9, br[3])
    c.set(5, 10, or_[3])
    c.set(8, 8, br[2])
    c.set(7, 11, wd[3])
    # Dark keyhole slot in center of brass face (x=6, y=9..11)
    c.set(6, 9, kr[0])
    c.set(6, 10, kr[0])
    c.set(6, 11, dw[1])
    c.hline(3, 9, 12, or_[2])

    # --- CENTER: Tangled & Cut Heavy Iron Chain Links (x=11..22, y=4..13) ---
    def draw_chain_link(lx: int, ly: int, rusted: bool = False) -> None:
        """5x4 oval 3/4 iron chain link with hollow dark center."""
        c.hline(lx + 1, lx + 3, ly, st[5] if not rusted else br[4])
        c.set(lx, ly + 1, cw[5] if not rusted else st[4])
        c.set(lx + 4, ly + 1, st[2])
        c.set(lx, ly + 2, st[3])
        c.set(lx + 4, ly + 2, kr[1])
        c.hline(lx + 1, lx + 3, ly + 3, kr[0])
        # Hollow center of iron link
        c.hline(lx + 1, lx + 3, ly + 1, kr[0])
        c.hline(lx + 1, lx + 3, ly + 2, pv[0])

    # Snaking 4 interlocked heavy chain links + severed broken link end!
    draw_chain_link(11, 8, rusted=True)
    draw_chain_link(14, 5, rusted=False)
    draw_chain_link(17, 7, rusted=True)
    # Severed broken 4th link at (19..22, 10..13) with bright silver cut ends!
    c.hline(20, 21, 10, st[4])
    c.set(19, 11, st[3])
    c.set(19, 12, kr[1])
    c.hline(20, 22, 13, kr[0])
    c.set(22, 10, wh[6])               # freshly sheared bright steel cut face!
    c.set(22, 12, wh[6])               # lower sheared jaw cut!

    # --- RIGHT: Steel Split Key-Ring with Fanned Old Facility Keys & Tag (x=23..30, y=3..13) ---
    # Circular steel split key-ring (x=24..27, y=4..7)
    c.hline(25, 26, 4, wh[6])
    c.set(24, 5, cw[4])
    c.set(27, 5, st[3])
    c.set(24, 6, st[3])
    c.set(27, 6, st[2])
    c.hline(25, 26, 7, st[2])

    # Faded red plastic facility room-number tag clipped to top-right of ring (x=28..30, y=3..5)
    c.fill_rect(28, 3, 30, 5, rd[4])
    c.set(28, 3, rd[5])
    c.set(29, 4, wh[5])                # tiny white label spot on red key tag
    c.set(30, 5, mp[1])

    # Key 1: Old tarnished brass master key angling down-left (x=23..25, y=8..13)
    c.hline(24, 25, 8, yl[5])          # brass key bow collar
    c.vline(24, 9, 12, yl[4])          # brass key blade shaft
    c.vline(25, 9, 12, dw[1])          # key shadow edge
    c.set(23, 11, yl[5])               # warded brass key bit tooth 1
    c.set(23, 12, or_[3])              # warded brass key bit tooth 2

    # Key 2: Dark oxidized iron skeleton/ward key angling down-right (x=27..29, y=7..13)
    c.hline(27, 28, 7, st[4])
    c.vline(28, 8, 12, st[3])          # iron key shaft
    c.vline(27, 8, 12, kr[0])
    c.set(29, 10, cw[4])               # serrated steel key teeth on right
    c.set(29, 12, st[4])
    c.set(28, 13, kr[0])

    c.save("jp-j18-padlock-chain")


# ==============================================================================
# 7. jp-j18-spray-paint-cn (32x16, 2x1, Class C)
# Pair of bright neon-orange and white spray-paint cans resting beside a chalk
# stick.
# ==============================================================================
def gen_spray_paint_cn() -> None:
    c = Canvas(32, 16)
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    kr = P["kuro"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(5.8, 12.6, 4.6, 1.8, pv[0], pv[1])
    c.shadow_rect(12, 11, 23, 13, pv[0], pv[1])
    c.shadow_rect(24, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Upright Bright Neon-Orange Explorer Spray-Paint Can (x=2..9, y=1..13) ---
    # White plastic spray nozzle button on top center (x=5..6, y=1..2)
    c.hline(5, 6, 1, wh[6])
    c.set(5, 2, cw[4])
    c.set(6, 2, or_[4])                # tiny orange nozzle orifice dot!

    # 3/4 Elliptical Chrome Dome & Rolled Top Chime Rim (x=2..9, y=3..5)
    c.hline(3, 8, 3, st[2])
    c.hline(3, 8, 4, wh[6])            # gleaming metallic dome shoulder
    c.set(2, 4, st[2])
    c.set(9, 4, st[1])
    c.hline(3, 8, 5, cw[4])            # front chrome chime lip
    c.set(2, 5, kr[1])
    c.set(9, 5, kr[0])

    # Vibrant Neon-Orange Cylindrical Aerosol Body (x=2..9, y=6..12)
    c.vline(2, 6, 12, mp[1])           # dark warm-crimson left contour
    c.vline(9, 6, 12, dw[0])           # dark right contour
    c.vline(3, 6, 12, or_[5])          # bright sunlit neon-orange highlight column!
    c.vline(4, 6, 12, yl[5])           # intense neon specular core!
    c.fill_rect(5, 6, 6, 12, or_[4])   # saturated orange mid-cylinder
    c.vline(7, 6, 12, or_[3])          # cylinder roll-off
    c.vline(8, 6, 12, rd[3])           # deep warm orange-red right shade

    # Crisp White & Dark-Navy Graphic Brand Band across middle of orange can (x=3..8, y=8..10)
    c.hline(3, 8, 8, wh[6])
    c.hline(3, 7, 9, kr[1])            # bold dark stencil stripe
    c.set(4, 9, yl[5])                 # neon hazard diamond dot on label!
    c.set(6, 9, or_[5])
    c.hline(3, 8, 10, cw[4])

    # Rolled silver bottom rim of upright can (x=3..8, y=13)
    c.hline(3, 8, 13, st[3])
    c.set(4, 13, cw[5])
    c.set(8, 13, kr[1])

    # --- CENTER: White Spray-Paint Can Lying Horizontally in 3/4 View (x=11..22, y=6..12) ---
    # Horizontal white enameled cylinder (can body x=11..19, chrome shoulder & white nozzle x=20..22)
    c.hline(12, 19, 6, cw[1])          # top cylinder contour
    c.vline(11, 7, 11, cw[2])          # rolled steel base on left
    c.hline(12, 19, 7, wh[6])          # bright pure-white top highlight along horizontal can!
    c.hline(12, 19, 8, wh[5])          # clean white mid-tone
    c.hline(12, 19, 9, cw[4])
    c.hline(12, 19, 10, cw[2])         # lower cool shadow
    c.hline(12, 19, 11, cw[0])
    c.hline(12, 19, 12, kr[0])         # bottom contact contour

    # Crisp Cobalt-Blue Japanese Hardware Label Band on white spray can (x=14..17, y=7..10)
    c.vline(14, 7, 10, bl[5])
    c.fill_rect(15, 7, 16, 10, bl[4])
    c.set(15, 7, wh[6])                # white graphic text tick on blue band
    c.set(16, 8, wh[5])
    c.vline(17, 7, 10, nv[2])

    # Chrome dome & white actuator tip on right end of horizontal can (x=20..22, y=7..11)
    c.vline(20, 7, 11, st[4])          # rolled metal neck ring
    c.set(20, 7, wh[6])
    c.vline(21, 8, 10, cw[4])          # domed tin shoulder
    c.set(22, 9, wh[6])                # protruding white spray nozzle tip!
    c.set(21, 11, kr[1])

    # --- RIGHT: Slender White Explorer Chalk Stick & Broken Yellow Chalk Nib (x=23..30, y=4..13) ---
    # Short broken piece of yellow school/marking chalk above (x=25..29, y=5..7)
    c.hline(25, 29, 5, yl[5])
    c.set(25, 5, wh[6])
    c.hline(25, 29, 6, yl[3])
    c.hline(25, 29, 7, dw[1])

    # Long slender cylindrical white calcium chalk stick in foreground (x=23..30, y=10..12)
    c.hline(23, 30, 9, cw[1])
    c.hline(23, 29, 10, wh[6])         # crisp matte-white chalk top edge
    c.hline(23, 29, 11, cw[3])         # cylindrical chalk lower shade
    c.set(30, 10, cw[4])               # flat circular chalk end-face
    c.set(30, 11, cw[2])
    c.hline(23, 30, 12, kr[1])

    c.save("jp-j18-spray-paint-cn")


# ==============================================================================
# 8. jp-j18-camera-polaroid (32x16, 2x1, Class C)
# Compact explorer digital camera resting beside a crumpled Japanese underground
# passageway map.
# ==============================================================================
def gen_camera_polaroid() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(3, 11, 14, 14, pv[0], pv[1])
    c.shadow_oval(23.2, 11.8, 7.2, 2.8, pv[0], pv[1])

    # --- LEFT: Compact Explorer Digital Camera in 3/4 Top-Down View (x=1..14, y=3..13) ---
    # Tiny black-and-red wrist lanyard loop trailing from left lug (x=1..2, y=10..12)
    c.set(1, 10, kr[2])
    c.set(1, 11, rd[4])
    c.set(2, 12, kr[1])

    # Rugged Matte-Black & Brushed-Silver Rectangular Camera Body (x=2..13, y=3..11)
    c.stroke_rect(2, 3, 13, 10, kr[0])
    c.hline(3, 12, 11, kr[0])

    # Brushed-aluminum 3/4 top control plate (x=3..12, y=4..5)
    c.fill_rect(3, 4, 12, 5, cw[4])
    c.hline(3, 12, 4, wh[6])           # crisp top silver bevel highlight
    c.set(4, 4, rd[4])                 # anodized red shutter release button!
    c.set(6, 4, kr[2])                 # mode dial wheel
    c.set(11, 4, kr[1])                # power switch

    # Front matte-black magnesium body & rubber grip (x=3..12, y=6..10)
    c.fill_rect(3, 6, 12, 10, kr[2])
    c.fill_rect(3, 6, 4, 10, kr[1])    # textured ergonomic right-hand grip on left side
    c.set(3, 7, kr[3])
    c.set(3, 9, kr[3])
    # Built-in xenon flash window & red AF-assist lamp at top-right of front face (x=10..12, y=6)
    c.set(11, 6, wh[6])                # bright xenon flash tube window
    c.set(12, 6, gl[5])
    c.set(5, 6, or_[5])                # tiny AF-assist / self-timer amber LED

    # Protruding Telescopic Multi-Ring Optical Zoom Lens Barrel in 3/4 (x=6..11, y=6..12)
    c.hline(7, 10, 6, st[5])           # outer silver lens mount ring top
    c.vline(6, 7, 10, st[4])
    c.vline(11, 7, 10, kr[1])
    c.hline(7, 10, 11, kr[2])
    c.hline(7, 10, 12, kr[0])          # protruding front barrel shadow contour
    # Deep coated cyan-blue optical glass lens inside barrel (x=7..10, y=7..10)
    c.fill_rect(7, 7, 10, 10, gl[2])
    c.fill_rect(8, 8, 9, 9, gl[4])
    c.set(7, 7, wh[6])                 # crisp multi-coated glass lens glint!
    c.set(8, 7, gl[6])
    c.set(10, 10, gl[5])               # secondary rear element reflection

    # --- RIGHT: Crumpled Japanese Underground Passageway Map (x=15..30, y=2..14) ---
    # Irregular creased 3/4 folded paper map silhouette (3 vertical fold panels with ridge shading!)
    # Outer dark paper-edge contour (non-black cool slate / cream contour)
    c.hline(17, 21, 2, cw[1])
    c.hline(22, 26, 3, cw[1])
    c.hline(27, 29, 2, cw[1])
    c.vline(16, 3, 7, cw[1])
    c.vline(15, 8, 11, cw[0])
    c.vline(30, 3, 11, cw[0])
    c.hline(16, 20, 12, cw[0])
    c.hline(21, 25, 13, pv[1])
    c.hline(26, 29, 12, cw[0])

    # Panel 1 (left sunlit fold facet, x=17..20, y=3..11)
    c.fill_rect(17, 3, 20, 11, wh[6])
    c.vline(16, 8, 11, wh[5])
    # Panel 2 (middle valley-shaded fold facet, x=21..25, y=4..12)
    c.fill_rect(21, 4, 25, 12, cw[4])
    c.vline(21, 4, 12, cw[3])          # crisp vertical paper crease shadow!
    # Panel 3 (right angled sunlit/cream fold facet, x=26..29, y=3..11)
    c.fill_rect(26, 3, 29, 11, cr[6])
    c.vline(26, 3, 11, wh[6])          # raised paper fold ridge highlight!

    # Printed Japanese Underground Subway Passageway Schematic & Explorer Marks on Map!
    # Iconic Exit-8 bright yellow sign box header on top-left of map (x=17..19, y=4..5)
    c.fill_rect(17, 4, 19, 5, yl[5])
    c.set(18, 4, kr[1])                # tiny '8' tick inside yellow header!
    # Orthogonal blue/grey underground corridor loop diagram lines spanning folds!
    c.hline(18, 27, 7, bl[4])          # main east-west underground concourse line
    c.vline(19, 6, 10, bl[4])          # west stair branch
    c.vline(24, 5, 10, st[3])          # loop service corridor
    c.hline(20, 24, 10, bl[3])         # lower return passage loop!
    # Hand-drawn red ink explorer circle / 'X' anomaly marker at corridor bend (x=27..28, y=6..8)
    c.set(27, 6, rd[4])
    c.set(28, 7, rd[5])
    c.set(27, 8, rd[4])
    c.set(22, 7, rd[4])                # red checkpoint dot mid-corridor

    c.save("jp-j18-camera-polaroid")


# ==============================================================================
# 9. jp-j18-canned-ration-w (32x16, 2x1, Class C)
# Emergency Japanese silver pull-tab bread ration can beside a half-full clear
# plastic water bottle.
# ==============================================================================
def gen_canned_ration_w() -> None:
    c = Canvas(32, 16)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    kr = P["kuro"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.5, 12.6, 5.8, 2.0, pv[0], pv[1])
    c.shadow_rect(15, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Japanese Emergency Pull-Tab Bread Ration Can (x=2..12, y=2..13) ---
    # True 3/4 Elliptical Silver Pull-Tab Can Lid (4px deep ellipse: y=2..5, x=2..12)
    c.hline(4, 10, 2, st[2])           # back rim contour
    c.hline(3, 11, 3, wh[6])           # bright silver top chime rim
    c.set(2, 4, st[2])
    c.set(12, 4, st[1])
    c.hline(3, 11, 4, cw[4])           # recessed brushed-aluminum lid surface
    # Stamped concentric groove & gleaming silver pull-tab ring on lid (x=6..9, y=3..4)
    c.set(5, 4, st[3])
    c.set(7, 3, st[3])                 # pull-tab rivet
    c.hline(8, 9, 4, wh[6])            # raised silver pull-ring!
    c.hline(3, 11, 5, wh[6])           # sunlit front chime lip!
    c.set(2, 5, st[3])
    c.set(12, 5, st[2])

    # Cylindrical Tin Ration Can Body with Japanese Disaster-Food Label (x=2..12, y=6..13)
    c.vline(2, 6, 12, dw[1])
    c.vline(12, 6, 12, dw[0])
    # Warm cream & emergency-red/orange ration label ('非常食 / パン')
    c.hline(3, 11, 6, rd[4])           # top red Japanese '非常食' disaster-ration banner stripe!
    c.set(3, 6, rd[5])
    c.set(4, 6, rd[5])
    c.set(11, 6, mp[2])
    # Cream label center with golden baked-bread emblem & text ticks (y=7..11)
    c.fill_rect(3, 7, 11, 11, cr[5])
    c.vline(3, 7, 11, cr[6])           # sunlit left cylinder curve
    c.vline(4, 7, 11, wh[6])           # vertical paper highlight
    c.vline(10, 7, 11, cr[3])          # right cylinder roll-off
    c.vline(11, 7, 11, cr[2])
    # Golden-brown bread loaf icon & red kanji stamp in center of can label (x=6..8, y=8..10)
    c.hline(6, 8, 8, or_[4])
    c.set(6, 8, yl[5])
    c.hline(6, 8, 9, or_[3])
    c.set(5, 10, rd[4])
    c.hline(7, 9, 10, st[3])

    # Silver bottom metal chime rim of ration can (y=12..13)
    c.hline(3, 11, 12, st[4])
    c.set(4, 12, wh[6])
    c.set(11, 12, st[2])
    c.hline(4, 10, 13, kr[1])

    # --- RIGHT: Half-Full Clear PET Plastic Mineral Water Bottle Lying in 3/4 (x=14..30, y=5..13) ---
    # Molded clear PET bottle lying horizontally (base on left x=14, blue screw cap on right x=28..30)
    c.hline(15, 25, 5, gl[3])          # upper clear plastic contour
    c.vline(14, 6, 11, gl[2])          # molded petaloid clear bottle bottom on left

    # Upper half of horizontal bottle: Clear air space + crisp white specular plastic sheen (y=6..8)
    c.hline(15, 25, 6, wh[6])          # continuous glossy PET top reflection line!
    c.hline(15, 25, 7, cw[4])          # translucent upper air space
    # Molded vertical expansion ribs along clear PET plastic (x=16, 18)
    c.set(16, 7, gl[4])
    c.set(18, 7, gl[4])
    c.hline(15, 25, 8, gl[6])          # bright horizontal half-full water meniscus surface!

    # Lower half of horizontal bottle: Shimmering half-full clear water volume! (y=9..11)
    c.hline(15, 25, 9, gl[5])          # sunlit refracted cyan water body
    c.hline(15, 25, 10, gl[4])
    c.set(16, 10, wh[6])               # refracted caustic water glint at bottom!
    c.set(19, 10, gl[6])
    c.hline(15, 25, 11, gl[2])         # deep water underside rim
    c.hline(15, 25, 12, gl[1])

    # Classic Sky-Blue & White Japanese Mineral Water Wrapper Band around middle (x=20..23, y=5..12)
    c.fill_rect(20, 6, 23, 11, bl[4])
    c.hline(20, 23, 6, bl[5])          # sunlit top of blue label
    c.set(20, 6, wh[6])
    c.hline(21, 22, 8, wh[6])          # clean white snow-peak band on blue label
    c.hline(20, 23, 10, bl[3])
    c.hline(20, 23, 11, nv[2])

    # Tapered clear bottle shoulder & neck on right (x=26..27, y=6..11)
    c.set(26, 6, gl[3])
    c.set(26, 7, wh[6])
    c.set(26, 8, gl[5])
    c.set(26, 9, gl[4])
    c.set(26, 10, gl[2])
    c.set(26, 11, gl[1])
    c.vline(27, 7, 10, cw[5])          # threaded neck ring

    # Ribbed Cobalt-Blue Plastic Screw Cap on far right (x=28..30, y=7..10)
    c.hline(28, 30, 7, bl[5])
    c.set(28, 7, wh[6])
    c.hline(28, 30, 8, bl[4])
    c.hline(28, 30, 9, nv[3])
    c.hline(28, 30, 10, nv[1])

    c.save("jp-j18-canned-ration-w")


# ==============================================================================
# 10. jp-j18-exit-sign-brkn (32x16, 2x1, Class C)
# Fallen cracked green emergency exit sign plaque beside a flickering dead glass
# fluorescent tube.
# ==============================================================================
def gen_exit_sign_brkn() -> None:
    c = Canvas(32, 16)
    gr = P["green"]
    fl = P["foliage"]
    md = P["midori"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 8, 20, 10, pv[0], pv[1])
    c.shadow_rect(24, 6, 30, 9, pv[0], pv[1])
    c.shadow_rect(4, 13, 31, 15, pv[0], pv[1])

    # --- UPPER-LEFT: Fallen Cracked Green Emergency Exit Sign Plaque (x=1..19, y=1..9) ---
    # Brushed-aluminum & off-white subway lightbox frame in 3/4 view
    c.stroke_rect(1, 1, 19, 8, st[1])
    c.hline(2, 18, 1, wh[6])           # sunlit top aluminum frame bezel
    c.vline(1, 2, 7, cw[4])
    # 2px 3/4 front metal housing thickness (y=8..9)
    c.hline(2, 18, 8, st[4])
    c.hline(2, 18, 9, st[1])
    c.set(1, 8, st[2])
    c.set(19, 8, kr[1])

    # Emerald-Green Japanese Emergency Exit Acrylic Face (x=2..18, y=2..7)
    c.fill_rect(2, 2, 18, 7, gr[3])
    c.hline(2, 11, 2, gr[4])           # residual dim luminescent glow on left half
    c.fill_rect(13, 2, 18, 7, md[2])   # darkened dead unlit right half beyond crack!

    # Crisp White Geometric Exit Doorway + Left Directional Arrow Graphic (ZERO people!)
    # White open doorway portal frame on left (x=4..6, y=3..6)
    c.fill_rect(4, 3, 6, 6, wh[6])
    c.vline(5, 4, 6, gr[4])            # green open doorway threshold cutout
    # Bold white '←' directional evacuation arrow in center (x=8..11, y=4..6)
    c.hline(8, 11, 5, wh[6])           # arrow shaft
    c.set(9, 4, wh[6])                 # upper arrow barb
    c.set(9, 6, cw[5])                 # lower arrow barb
    # White 'EXIT / 非常口' micro-letter ticks on darkened right side (x=14..17, y=4..5)
    c.set(15, 4, cw[3])
    c.set(17, 4, cw[3])
    c.hline(14, 17, 5, cw[2])

    # Jagged Diagonal Fracture Crack Splitting the Acrylic Sign Face! (x=11..14, y=2..7)
    c.set(12, 2, kr[0])
    c.set(11, 3, wh[6])                # bright fractured acrylic edge glint
    c.set(12, 3, kr[0])
    c.set(13, 4, kr[0])
    c.set(12, 4, gr[5])
    c.set(13, 5, kr[0])
    c.set(14, 6, kr[0])
    c.set(13, 6, wh[6])
    c.set(14, 7, kr[0])

    # Torn Red & Blue Power Wires poking out of broken right fixture end (x=20..22, y=3..6)
    c.set(20, 3, rd[4])
    c.set(21, 3, rd[5])
    c.set(22, 4, yl[5])                # bare copper wire tip!
    c.set(20, 5, bl[4])
    c.set(21, 6, bl[3])

    # --- UPPER-RIGHT: Fallen Glow-Starter Capacitor & Broken Acrylic Shard (x=24..29, y=4..8) ---
    # Broken green acrylic corner shard + small cylindrical white FG-1E glow-starter bulb
    c.set(24, 5, gr[4])                # green sign shard
    c.set(25, 5, wh[6])
    c.set(24, 6, md[1])
    # Tiny cylindrical white/aluminum fluorescent starter (グロー球, x=27..29, y=5..7)
    c.hline(27, 28, 5, wh[6])
    c.hline(27, 28, 6, cw[4])
    c.set(29, 5, st[4])                # brass/aluminum starter base pins
    c.set(29, 6, st[2])
    c.hline(27, 29, 7, kr[1])

    # --- FOREGROUND: Long Flickering Dead Glass T8 Fluorescent Tube (x=3..30, y=10..14) ---
    # 28px-long slender glass tube lying across foreground so full T8 proportions read unmistakably!
    # Left aluminum bi-pin end cap (x=3..5, y=11..13)
    c.set(3, 11, yl[5])                # upper brass bi-pin prong
    c.set(3, 13, yl[4])                # lower brass bi-pin prong
    c.vline(4, 11, 13, st[4])
    c.set(4, 11, wh[6])
    c.vline(5, 11, 13, st[2])

    # Right aluminum bi-pin end cap (x=28..30, y=11..13)
    c.vline(28, 11, 13, st[3])
    c.vline(29, 11, 13, st[4])
    c.set(29, 11, cw[5])
    c.set(30, 11, yl[5])               # right brass bi-pin prong 1
    c.set(30, 13, yl[3])               # right brass bi-pin prong 2

    # Cylindrical Frosted-Glass Fluorescent Tube Body (x=6..27, y=10..14)
    c.hline(5, 28, 10, st[2])          # crisp upper glass contour
    c.hline(6, 27, 11, cw[5])          # frosted phosphor tube top highlight
    c.hline(6, 27, 12, cw[3])          # dead unlit cool-grey phosphor mid-tone
    c.hline(6, 27, 13, st[2])          # shaded lower glass curve
    c.hline(5, 28, 14, kr[0])          # dark bottom contact contour

    # Characteristic burnt-out dark cathode soot rings near both ends of dead tube! (x=6..8 & x=25..27)
    c.fill_rect(6, 11, 7, 13, kr[3])
    c.set(6, 11, st[4])
    c.fill_rect(26, 11, 27, 13, kr[2])
    c.set(26, 11, st[3])

    # Faint dying warm-amber / pale-cyan cathode flicker near left-center + hairline crack on right!
    c.hline(9, 13, 11, wh[6])          # flickering bright phosphor surge!
    c.hline(10, 12, 12, yl[5])         # warm dying mercury-vapor orange/yellow flicker core!
    c.set(9, 12, or_[4])
    c.hline(14, 17, 11, gl[6])         # pale cyan ionization glow tail
    # Hairline fracture crack & dark dead gap around x=21..22
    c.set(21, 11, kr[1])
    c.set(22, 12, kr[0])
    c.set(20, 12, wh[6])               # glass crack reflection

    c.save("jp-j18-exit-sign-brkn")


# ==============================================================================
# QA 4x Preview Sheet Builder (with 1x corner thumbnails & clean grid)
# ==============================================================================
ITEMS = [
    ("jp-j18-crowbar-boltcut", 2, 1, "C"),
    ("jp-j18-gas-mask-filter", 2, 1, "C"),
    ("jp-j18-radio-flashlight", 2, 1, "C"),
    ("jp-j18-medical-chart-s", 2, 1, "C"),
    ("jp-j18-cracked-glasses", 2, 1, "C"),
    ("jp-j18-padlock-chain", 2, 1, "C"),
    ("jp-j18-spray-paint-cn", 2, 1, "C"),
    ("jp-j18-camera-polaroid", 2, 1, "C"),
    ("jp-j18-canned-ration-w", 2, 1, "C"),
    ("jp-j18-exit-sign-brkn", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 204
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J18 Exit-8, Abandoned School/Hospital & Ruins Micro-Props - Batch j18_b10 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 18 + (116 - up.height) // 2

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
        ty = y0 + cell_h - sprite.height - 12
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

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
    gen_crowbar_boltcut()
    gen_gas_mask_filter()
    gen_radio_flashlight()
    gen_medical_chart_s()
    gen_cracked_glasses()
    gen_padlock_chain()
    gen_spray_paint_cn()
    gen_camera_polaroid()
    gen_canned_ration_w()
    gen_exit_sign_brkn()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
