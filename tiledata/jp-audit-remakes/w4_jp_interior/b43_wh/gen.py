#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 43 (b43_wh).

Generates 6 Gold-standard 3/4 top-down RPG warehouse & underground-mall interior objects:
  1. jp-ogv2-in-wh-chain-hoist.png    (16x32, 1x2) - Yellow overhead chain hoist
  2. jp-ogv2-in-wh-emergency-lamp.png (16x32, 1x2) - Lit red wall emergency lamp
  3. jp-ogv2-in-wh-exit-sign.png      (16x32, 1x2) - Lit green exit sign (door + arrow, no person/text)
  4. jp-ogv2-in-wh-item-manifest.png  (16x32, 1x2) - Hanging cargo manifest clipboard with red mark
  5. jp-ogv2-in-wh-light-hang.png     (16x32, 1x2) - Lit steel-shade pendant warehouse lamp
  6. jp-ogv2-in-wh-mall-bench.png     (32x16, 2x1) - Dusty backless plank bench with missing slat

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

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
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-wh-chain-hoist.png (16x32, 1x2) - Yellow Overhead Chain Hoist
# =============================================================================
def gen_chain_hoist() -> Path:
    c = Canvas(16, 32)
    steel, kuro = R["steel"], R["kuro"]
    yel, org = R["yellow"], R["orange"]

    # --- Overhead 3/4 Steel I-Beam Rail (y=1..4, x=2..13) ---
    # Rear top flange outline
    c.hline(2, 9, 1, steel[1])
    c.hline(10, 13, 1, steel[0])
    # Sunlit 3/4 top flange surface
    for x, col in [
        (2, steel[4]), (3, steel[5]), (4, steel[6]), (5, steel[5]),
        (6, steel[4]), (7, steel[4]), (8, steel[4]), (9, steel[4]),
        (10, steel[3]), (11, steel[3]), (12, steel[2]), (13, steel[1]),
    ]:
        c.set(x, 2, col)
    # Recessed dark web channel of the I-beam
    c.hline(2, 13, 3, kuro[1])
    c.set(2, 3, steel[2])
    c.set(13, 3, kuro[0])
    # Lower front flange lip
    for x, col in [
        (2, steel[2]), (3, steel[4]), (4, steel[4]), (5, steel[3]),
        (10, steel[3]), (11, steel[2]), (12, steel[1]), (13, kuro[0]),
    ]:
        c.set(x, 4, col)

    # Trolley clamp & suspension shackle (x=6..9, y=2..5)
    c.set(6, 2, kuro[3]); c.set(9, 2, kuro[2])
    c.set(6, 3, steel[6]); c.set(7, 3, kuro[3]); c.set(8, 3, kuro[2]); c.set(9, 3, steel[5])
    c.set(6, 4, kuro[2]); c.set(7, 4, steel[5]); c.set(8, 4, kuro[2]); c.set(9, 4, kuro[1])
    c.set(7, 5, steel[5]); c.set(8, 5, kuro[2])

    # --- 3/4 Safety-Yellow Chain Hoist Gearbox Housing (x=4..11, y=6..13) ---
    hoist_rows: list[tuple[int, int, list[tuple[int, int, int, int]]]] = [
        # y=6..7: angled 3/4 top housing dome
        (6, 5, [yel[1], yel[4], yel[5], yel[4], yel[3], yel[0]]),
        (7, 4, [yel[2], yel[5], yel[5], yel[4], yel[4], org[3], org[2], org[0]]),
        # y=8..12: molded front gearbox drum, center steel hub axle, hazard stripe
        (8, 4, [yel[1], yel[4], yel[5], org[3], org[2], yel[3], org[2], org[0]]),
        (9, 4, [yel[1], yel[4], org[3], steel[6], steel[4], org[3], yel[2], org[0]]),
        (10, 4, [yel[1], yel[3], yel[4], steel[3], kuro[2], org[2], org[1], org[0]]),
        (11, 4, [yel[0], yel[3], org[3], yel[3], org[2], kuro[1], yel[3], org[0]]),
        (12, 4, [org[0], org[2], org[3], org[2], org[2], org[1], yel[1], kuro[0]]),
        # y=13: underside chain-guide throat
        (13, 5, [yel[0], kuro[2], org[0], org[0], kuro[1], kuro[0]]),
    ]
    for y, x0, cols in hoist_rows:
        for dx, col in enumerate(cols):
            c.set(x0 + dx, y, col)

    # --- Dual Hanging Steel Load Chains (y=14..23, left x=5..6, right x=9..10) ---
    for y in range(14, 24):
        if y % 2 == 0:
            # Edge-on vertical chain link with crisp metallic glint
            c.set(5, y, kuro[2]); c.set(6, y, steel[6])
            c.set(9, y, steel[5]); c.set(10, y, kuro[1])
        else:
            # Face-on oval chain link
            c.set(5, y, steel[4]); c.set(6, y, kuro[1])
            c.set(9, y, steel[3]); c.set(10, y, kuro[0])

    # --- Bottom Swivel Pulley Block / Clevis (y=24..26, x=5..10) ---
    block_rows: list[tuple[int, int, list[tuple[int, int, int, int]]]] = [
        (24, 5, [steel[2], yel[5], steel[5], steel[4], yel[3], org[0]]),
        (25, 5, [yel[1], yel[4], steel[6], kuro[2], org[3], org[0]]),
        (26, 5, [org[0], kuro[1], steel[5], kuro[2], kuro[0]]),
    ]
    for y, x0, cols in block_rows:
        for dx, col in enumerate(cols):
            c.set(x0 + dx, y, col)

    # --- Forged Steel Crane Hook with Safety Latch (y=27..31, x=6..10) ---
    c.set(7, 27, steel[5]); c.set(8, 27, kuro[2])
    c.set(6, 28, steel[5]); c.set(7, 28, steel[3]); c.set(8, 28, org[4])  # safety latch
    c.set(6, 29, steel[4]); c.set(7, 29, kuro[2]); c.set(9, 29, steel[6]); c.set(10, 29, kuro[1])
    c.set(7, 30, steel[5]); c.set(8, 30, steel[3]); c.set(9, 30, kuro[1])
    c.set(7, 31, kuro[0]); c.set(8, 31, kuro[0])

    return c.save("jp-ogv2-in-wh-chain-hoist.png")


# =============================================================================
# 2. jp-ogv2-in-wh-emergency-lamp.png (16x32, 1x2) - Lit Red Emergency Lamp
# =============================================================================
def gen_emergency_lamp() -> Path:
    c = Canvas(16, 32)
    steel, kuro, ink = R["steel"], R["kuro"], R["ink"]
    red, maple, aka = R["red"], R["maple"], R["aka"]
    org, yel, pink, white = R["orange"], R["yellow"], R["pink"], R["white"]

    # Top wall conduit stub (y=5..6, x=7..8)
    c.set(7, 5, steel[4]); c.set(8, 5, kuro[1])
    c.set(7, 6, steel[5]); c.set(8, 6, kuro[2])

    # --- 3/4 Cast-Metal Wall Bracket & Protective Visor Cap (y=7..11, x=4..11) ---
    mount_rows: list[tuple[int, int, list[tuple[int, int, int, int]]]] = [
        (7, 5, [steel[2], steel[5], steel[5], steel[4], steel[3], kuro[1]]),
        (8, 4, [steel[2], steel[6], steel[5], steel[5], steel[4], steel[3], steel[2], kuro[1]]),
        (9, 4, [kuro[2], steel[6], steel[3], steel[3], steel[3], steel[2], steel[5], kuro[0]]),
        (10, 4, [kuro[1], steel[4], kuro[3], kuro[3], kuro[3], kuro[2], kuro[2], kuro[0]]),
        # Underside lip catching warm crimson upward bounce light
        (11, 4, [kuro[1], aka[4], red[4], red[5], red[5], red[3], aka[2], kuro[0]]),
    ]
    for y, x0, cols in mount_rows:
        for dx, col in enumerate(cols):
            c.set(x0 + dx, y, col)
    # Subtle wall contact shadow on right of metal mount
    for sy in range(9, 13):
        c.set(12, sy, ink[0])

    # --- Glowing Round Red Glass Dome with Specular & Filament Core (y=12..17) ---
    dome_rows: list[tuple[int, int, list[tuple[int, int, int, int]]]] = [
        (12, 5, [red[2], white[6], pink[5], red[5], red[3], red[1], red[0]]),
        (13, 4, [red[1], red[4], pink[5], yel[5], org[5], red[4], red[2], maple[0]]),
        (14, 4, [red[1], red[4], red[5], org[5], red[5], red[4], red[2], maple[0]]),
        (15, 4, [maple[0], red[3], red[4], red[5], red[4], red[3], maple[2], red[0]]),
        (16, 5, [red[1], red[3], red[4], red[4], red[2], maple[1]]),
        (17, 6, [maple[1], red[2], red[2], red[0]]),
    ]
    for y, x0, cols in dome_rows:
        for dx, col in enumerate(cols):
            c.set(x0 + dx, y, col)

    # --- Crimson Light Wash & Diffused Glow Flecks on Wall Below (y=18..24) ---
    c.set(6, 18, red[2]); c.set(7, 18, red[3]); c.set(8, 18, red[3]); c.set(9, 18, maple[2])
    glow_dots = [
        (5, 19, red[3]), (8, 19, red[4]), (10, 19, red[2]),
        (4, 20, maple[2]), (6, 20, red[2]), (9, 20, red[2]), (11, 20, maple[1]),
        (7, 21, red[3]), (5, 22, red[1]), (10, 22, maple[1]),
        (8, 23, red[1]), (6, 24, maple[0]),
    ]
    for gx, gy, gcol in glow_dots:
        c.set(gx, gy, gcol)

    return c.save("jp-ogv2-in-wh-emergency-lamp.png")


# =============================================================================
# 3. jp-ogv2-in-wh-exit-sign.png (16x32, 1x2) - Lit Green Exit Sign (No Person/Text)
# =============================================================================
def gen_exit_sign() -> Path:
    c = Canvas(16, 32)
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    grn, teal = R["green"], R["teal"]

    # Mounting brackets above housing (y=3, x=4..5 and x=10..11)
    c.set(4, 3, steel[4]); c.set(5, 3, kuro[1])
    c.set(10, 3, steel[3]); c.set(11, 3, kuro[1])

    # --- 3/4 Top Plane of White Enamel Sign Housing (y=4..5, x=1..14) ---
    c.hline(2, 9, 4, cw[2])
    c.hline(10, 13, 4, cw[1])
    for x in range(1, 15):
        if x == 1:
            c.set(x, 5, cw[3])
        elif x <= 7:
            c.set(x, 5, white[6])
        elif x <= 11:
            c.set(x, 5, white[5])
        elif x <= 13:
            c.set(x, 5, cw[4])
        else:
            c.set(x, 5, steel[1])

    # --- Front White Bezel & 3/4 Right Side Depth (y=6..15, x=1..14) ---
    # Top white bezel row (y=6)
    c.set(1, 6, cw[3])
    c.hline(2, 12, 6, white[6])
    c.set(13, 6, white[5])
    c.set(14, 6, steel[1])

    # Side bezels & right wall shadow (y=7..13)
    for y in range(7, 14):
        c.set(1, y, cw[2] if y < 11 else cw[1])
        c.set(2, y, white[6] if y < 11 else white[5])
        c.set(13, y, white[4] if y < 11 else cw[4])
        c.set(14, y, steel[1] if y < 11 else kuro[1])
        c.set(15, y, teal[0])

    # --- Luminous Emerald Green Panel (x=3..12, y=7..13; center row y=10) ---
    for y in range(7, 14):
        for x in range(3, 13):
            if y in (7, 13) and x in (3, 12):
                c.set(x, y, grn[3])
            elif y == 13:
                c.set(x, y, teal[4] if 5 <= x <= 10 else grn[3])
            elif 4 <= x <= 11 and 8 <= y <= 12:
                c.set(x, y, grn[5] if (x + y) % 3 == 0 else grn[4])
            else:
                c.set(x, y, grn[4] if y < 11 else grn[3])

    # Crisp Right Arrow (→) on left half (x=4..7, y=8..12) — zero person/letters
    arrow_px = [
        (5, 8, white[5]),
        (5, 9, grn[5]), (6, 9, white[6]),
        (4, 10, white[6]), (5, 10, white[6]), (6, 10, white[6]), (7, 10, white[6]),
        (5, 11, grn[5]), (6, 11, white[6]),
        (5, 12, white[5]),
    ]
    for ax, ay, acol in arrow_px:
        c.set(ax, ay, acol)

    # Crisp Open Doorway Frame (Π) on right half (x=9..11, y=8..13)
    c.hline(9, 11, 8, white[6])
    for dy in range(9, 13):
        c.set(9, dy, white[6])
        c.set(10, dy, grn[5] if dy <= 10 else teal[5])
        c.set(11, dy, white[5])
    c.set(9, 13, grn[5]); c.set(11, 13, grn[5])

    # Bottom white bezel (y=14) & glowing bottom diffuser slot (y=15)
    c.set(1, 14, cw[1])
    c.set(2, 14, white[4]); c.set(3, 14, white[5])
    c.hline(4, 11, 14, teal[5])
    c.set(12, 14, white[4]); c.set(13, 14, cw[3]); c.set(14, 14, steel[0]); c.set(15, 14, teal[0])

    c.set(2, 15, teal[1]); c.set(3, 15, teal[2])
    c.hline(4, 11, 15, grn[3])
    c.set(12, 15, teal[2]); c.set(13, 15, teal[1]); c.set(14, 15, teal[0])

    # --- Emerald Green Glow Lines Spilled Below Sign (y=16..19) ---
    c.set(3, 16, teal[2]); c.set(4, 16, grn[3])
    c.hline(5, 10, 16, grn[4])
    c.set(11, 16, grn[3]); c.set(12, 16, teal[2])

    c.hline(4, 5, 17, teal[2])
    c.hline(6, 9, 17, grn[3])
    c.hline(10, 11, 17, teal[2])

    c.set(5, 18, teal[1])
    c.hline(6, 9, 18, grn[2])
    c.set(10, 18, teal[1])

    c.set(6, 19, teal[0]); c.set(7, 19, grn[1]); c.set(8, 19, grn[1]); c.set(9, 19, teal[0])

    return c.save("jp-ogv2-in-wh-exit-sign.png")


# =============================================================================
# 4. jp-ogv2-in-wh-item-manifest.png (16x32, 1x2) - Cargo Manifest Clipboard
# =============================================================================
def gen_item_manifest() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    steel, kuro, white = R["steel"], R["kuro"], R["white"]
    cream, straw = R["cream"], R["straw"]
    conc, pav = R["concrete"], R["pavement"]
    red, maple, ink = R["red"], R["maple"], R["ink"]

    # Forged wall nail & hanging loop (y=4..5, x=7..9)
    c.set(7, 4, steel[6]); c.set(8, 4, kuro[2])
    c.set(7, 5, steel[4]); c.set(8, 5, kuro[1]); c.set(9, 5, ink[0])

    # Wall drop shadow behind right & bottom of hanging clipboard
    for sy in range(8, 21):
        c.set(13, sy, ink[0])
    c.hline(5, 12, 21, ink[0])

    # --- 3/4 Hardwood Clipboard Backing (x=3..12, y=6..20) ---
    c.hline(4, 11, 6, cedar[4])
    c.set(10, 6, wood[3]); c.set(11, 6, wood[2])
    for y in range(7, 20):
        for x in range(3, 13):
            if x == 3:
                c.set(x, y, wood[2] if y in (7, 19) else (cedar[4] if y < 13 else wood[4]))
            elif x == 12:
                c.set(x, y, wood[1] if y < 14 else dw[1])
            elif y == 19:
                c.set(x, y, wood[2] if x < 8 else wood[1])
            else:
                c.set(x, y, wood[4] if (x + y) % 3 != 0 else cedar[3])
    # Bottom 3/4 board edge (y=20)
    c.hline(4, 7, 20, wood[1])
    c.hline(8, 11, 20, dw[1])
    c.set(12, 20, dw[0])

    # --- Spring-Loaded Brushed Steel Clip at Top (x=5..10, y=6..8) ---
    c.set(6, 6, steel[6]); c.set(7, 6, steel[5]); c.set(8, 6, steel[4]); c.set(9, 6, kuro[2])
    c.set(5, 7, steel[5]); c.set(6, 7, white[6]); c.set(7, 7, steel[5])
    c.set(8, 7, steel[4]); c.set(9, 7, steel[3]); c.set(10, 7, kuro[2])
    c.set(5, 8, kuro[2]); c.hline(6, 8, 8, steel[3]); c.set(9, 8, kuro[2]); c.set(10, 8, kuro[1])

    # --- Stacked Yellowed Manifest Sheets (x=4..11, y=9..18) ---
    # Second & third yellowed sheets peeking along right (x=11) and bottom (y=18)
    for y in range(9, 18):
        c.set(11, y, straw[4] if y < 15 else straw[3])
    c.hline(5, 10, 18, cream[3])
    c.set(11, 18, straw[2])

    # Top yellowed manifest page (x=4..10, y=9..17) with dog-eared corner at (10,17)
    for y in range(9, 18):
        for x in range(4, 11):
            if y == 9:
                c.set(x, y, cream[4] if 5 <= x <= 9 else cream[5])
            elif x + y < 19:
                c.set(x, y, cream[6])
            elif x + y < 24:
                c.set(x, y, cream[5])
            else:
                c.set(x, y, cream[4])
    # Dog-ear fold at bottom-right of top sheet exposing page underneath
    c.set(9, 16, cream[6]); c.set(10, 16, cream[6])
    c.set(9, 17, cream[6]); c.set(10, 17, straw[3])

    # --- Ruled Grey Manifest Bars (No Letters) & Red Smuggling Clue Mark ---
    # Header bar (y=10)
    c.set(5, 10, pav[3]); c.set(6, 10, pav[3]); c.set(7, 10, conc[3]); c.set(8, 10, conc[3])
    # Cargo row 1 (y=12)
    c.set(5, 12, conc[3]); c.set(6, 12, conc[3]); c.set(8, 12, conc[2]); c.set(9, 12, conc[2])
    # Cargo row 2 (y=14) + distinct Red Contraband Mark/Stamp at (8..9, 14..15)
    c.set(5, 14, conc[2]); c.set(6, 14, conc[2]); c.set(7, 14, conc[3])
    c.set(8, 14, red[4]); c.set(9, 14, red[3])
    c.set(8, 15, red[3]); c.set(9, 15, maple[2])
    # Cargo row 3 (y=16)
    c.set(5, 16, conc[3]); c.set(6, 16, conc[3]); c.set(7, 16, conc[2])

    return c.save("jp-ogv2-in-wh-item-manifest.png")


# =============================================================================
# 5. jp-ogv2-in-wh-light-hang.png (16x32, 1x2) - Lit Pendant Warehouse Lamp
# =============================================================================
def gen_light_hang() -> Path:
    c = Canvas(16, 32)
    steel, kuro = R["steel"], R["kuro"]
    yel, org, cream, white = R["yellow"], R["orange"], R["cream"], R["white"]

    # Ceiling rose canopy (y=1..2, x=6..9)
    c.set(6, 1, steel[3]); c.set(7, 1, steel[4]); c.set(8, 1, kuro[2]); c.set(9, 1, kuro[1])
    c.set(7, 2, steel[5]); c.set(8, 2, kuro[2])

    # Long braided suspension cord (y=3..8, x=7..8)
    for y in range(3, 9):
        c.set(7, y, kuro[4] if y % 2 == 1 else kuro[3])
        c.set(8, y, kuro[1])

    # Brass/steel lamp-holder socket neck (y=9..10, x=6..9)
    c.set(6, 9, kuro[2]); c.set(7, 9, steel[5]); c.set(8, 9, steel[3]); c.set(9, 9, kuro[1])
    c.set(6, 10, yel[2]); c.set(7, 10, yel[4]); c.set(8, 10, org[2]); c.set(9, 10, kuro[1])

    # --- 3/4 Conical Steel Enamel Warehouse Shade (y=11..15, x=3..12) ---
    shade_rows: list[tuple[int, int, list[tuple[int, int, int, int]]]] = [
        (11, 5, [steel[4], steel[5], steel[4], steel[3], steel[2], kuro[1]]),
        (12, 4, [steel[4], steel[6], steel[5], steel[4], steel[3], steel[2], kuro[2], kuro[1]]),
        (13, 3, [steel[3], steel[5], steel[6], steel[4], steel[3], steel[2], kuro[3], kuro[2], kuro[1], kuro[0]]),
        (14, 3, [kuro[2], steel[4], steel[3], steel[3], kuro[2], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]),
        # Warm lit inner reflector rim & upper filament glow
        (15, 4, [org[2], org[4], yel[5], white[6], white[6], yel[5], org[3], org[1]]),
    ]
    for y, x0, cols in shade_rows:
        for dx, col in enumerate(cols):
            c.set(x0 + dx, y, col)

    # --- Glowing Yellow Incandescent Bulb Below Shade (y=16..18) ---
    c.set(5, 16, org[3]); c.set(6, 16, yel[5]); c.set(7, 16, white[6])
    c.set(8, 16, cream[6]); c.set(9, 16, yel[4]); c.set(10, 16, org[2])
    c.set(6, 17, yel[4]); c.set(7, 17, yel[5]); c.set(8, 17, yel[4]); c.set(9, 17, org[4])
    c.set(7, 18, org[4]); c.set(8, 18, org[3])

    # --- Warm Yellow Light Motes / Dust Halo Around Bulb (y=17..24) ---
    motes = [
        (4, 17, yel[4]), (11, 17, yel[3]),
        (5, 19, yel[5]), (10, 19, yel[4]),
        (3, 20, org[3]), (7, 20, yel[4]), (12, 20, org[2]),
        (5, 22, org[4]), (9, 22, yel[3]),
        (11, 23, yel[1]), (7, 24, org[2]),
    ]
    for mx, my, mcol in motes:
        c.set(mx, my, mcol)

    return c.save("jp-ogv2-in-wh-light-hang.png")


# =============================================================================
# 6. jp-ogv2-in-wh-mall-bench.png (32x16, 2x1) - Dusty Plank Bench (Missing Slat)
# =============================================================================
def gen_mall_bench() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    steel, kuro, ink = R["steel"], R["kuro"], R["ink"]
    stone, conc = R["stone"], R["concrete"]

    # --- Ground Contact Shadow (y=14..15, x=3..30) ---
    for x in range(3, 30):
        c.shadow(x, 14, inner=(4 <= x <= 28))
    for x in range(5, 31):
        c.shadow(x, 15, inner=(6 <= x <= 28))

    # --- Welded Steel Under-Frame & Two Heavy Iron Legs (y=10..14) ---
    c.hline(3, 28, 10, kuro[1])
    c.set(3, 10, steel[2]); c.set(28, 10, kuro[0])
    # Stretcher bar under seat
    c.hline(8, 23, 11, ink[0])

    # Left iron leg assembly (x=4..8, y=11..14) + Right iron leg assembly (x=23..27, y=11..14)
    for lx, lit_bias in [(5, True), (24, False)]:
        for y in range(11, 14):
            c.set(lx, y, steel[4] if lit_bias else steel[3])
            c.set(lx + 1, y, kuro[3] if lit_bias else kuro[2])
            c.set(lx + 2, y, kuro[1])
            c.set(lx + 3, y, kuro[0])
        # Flanged steel footpad at y=14
        c.set(lx - 1, 14, steel[3] if lit_bias else steel[2])
        c.set(lx, 14, steel[4] if lit_bias else steel[3])
        c.set(lx + 1, 14, kuro[2])
        c.set(lx + 2, 14, kuro[0])
        c.set(lx + 3, 14, kuro[0])

    # --- 3/4 Top Plane: 3 Weathered Wooden Slats (x=2..29, y=2..9) ---
    # Slat 1 (Rear plank, y=2..4, x=2..29) with wood grain & settled grey dust patches
    for x in range(3, 29):
        if 12 <= x <= 17:
            c.set(x, 2, stone[2])  # dusty rear edge
        else:
            c.set(x, 2, wood[2] if x < 19 else wood[1])

    for y in (3, 4):
        c.set(2, y, wood[3] if y == 3 else wood[2])
        c.set(29, y, wood[0])
        for x in range(3, 29):
            # Dust patches settled on rear-mid (x=11..17) and right (x=26..28)
            if (11 <= x <= 17 and (x + y) % 2 == 0) or (26 <= x <= 28 and y == 3):
                c.set(x, y, stone[4] if x < 15 else conc[4])
            elif (x + y * 3) % 5 == 0:
                c.set(x, y, wood[4] if x < 20 else wood[3])
            else:
                c.set(x, y, cedar[4] if x < 16 else cedar[3])
    # Recessed iron bolt heads on Slat 1
    c.set(6, 3, kuro[2]); c.set(6, 4, steel[3])
    c.set(25, 3, kuro[2]); c.set(25, 4, steel[2])

    # Slat 2 (Middle plank, y=5..6): LEFT HALF INTACT (x=2..17), RIGHT HALF MISSING (x=18..29)!
    c.set(2, 5, wood[2]); c.set(2, 6, wood[2])
    for x in range(3, 16):
        c.set(x, 5, wood[2] if x % 4 == 0 else wood[3])  # plank seam + grain
        if 12 <= x <= 14:
            c.set(x, 6, stone[3])  # dust drift near broken edge
        else:
            c.set(x, 6, cedar[4] if x < 11 else wood[4])
    c.set(6, 5, kuro[2]); c.set(6, 6, steel[3])

    # Jagged splintered break at x=15..18 where right half of Slat 2 broke off
    c.set(15, 5, wood[4]); c.set(16, 5, cedar[5]); c.set(17, 5, cedar[6]); c.set(18, 5, wood[2])
    c.set(15, 6, cedar[4]); c.set(16, 6, cedar[5]); c.set(17, 6, dw[0]); c.set(18, 6, ink[0])

    # Missing plank cavity (x=19..29, y=5..6):
    # y=5 shows the 1px vertical front thickness of Slat 1; y=6 is open void + exposed steel bracket!
    c.hline(19, 29, 5, dw[0])
    # Exposed steel cross-support strap at x=24..26 with empty bolt hole at (25, 6)
    c.set(24, 5, steel[2]); c.set(25, 5, kuro[2]); c.set(26, 5, kuro[0])
    c.set(24, 6, steel[3]); c.set(25, 6, ink[0]); c.set(26, 6, kuro[0])

    # Slat 3 (Front plank, y=7..8 top face + y=9 vertical front apron, x=2..29)
    c.set(2, 7, wood[2]); c.set(2, 8, wood[3]); c.set(2, 9, wood[1])
    c.set(29, 7, wood[1]); c.set(29, 8, wood[1]); c.set(29, 9, dw[0])
    for x in range(3, 29):
        # y=7: seam shadow where Slat 2 exists (x<=17), exposed lit back bevel where Slat 2 is missing (x>=18)
        if x <= 17:
            c.set(x, 7, wood[2] if x % 5 != 0 else dw[2])
        elif 19 <= x <= 23:
            c.set(x, 7, stone[4])  # dusty exposed edge
        else:
            c.set(x, 7, cedar[4] if x < 25 else wood[4])

        # y=8: sunlit front-top bevel with settled dust patches (x=8..10 and x=19..23)
        if 8 <= x <= 10 or 19 <= x <= 23:
            c.set(x, 8, stone[5] if x % 2 == 0 else conc[4])
        elif x < 16:
            c.set(x, 8, cedar[6] if x % 3 != 0 else cedar[5])
        else:
            c.set(x, 8, cedar[5] if x < 24 else wood[5])

        # y=9: thick front vertical plank face with wood grain
        if x % 6 == 0:
            c.set(x, 9, wood[1])
        else:
            c.set(x, 9, wood[3] if x < 18 else wood[2])

    # Iron bolts on Slat 3
    c.set(6, 7, kuro[2]); c.set(6, 8, steel[4])
    c.set(25, 7, kuro[2]); c.set(25, 8, steel[3])

    return c.save("jp-ogv2-in-wh-mall-bench.png")


def main() -> None:
    funcs = [
        gen_chain_hoist,
        gen_emergency_lamp,
        gen_exit_sign,
        gen_item_manifest,
        gen_light_hang,
        gen_mall_bench,
    ]
    for fn in funcs:
        out = fn()
        print(f"wrote {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
