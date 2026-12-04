#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 01 (b01_am).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-am-arcade-stool.png   (16x16, 1x1) - Glossy red vinyl arcade stool
  2. jp-ogv2-in-am-pachinko-stool.png (16x16, 1x1) - Navy vinyl pachinko stool on floor rail
  3. jp-ogv2-in-am-ashtray-stand.png  (16x32, 1x2) - Waist-high chrome standing sand ashtray
  4. jp-ogv2-in-andon.png             (16x16, 1x1) - Glowing wooden square washi floor andon
  5. jp-ogv2-in-as-chair-toppled.png  (16x16, 1x1) - Toppled steel-pipe & plywood school chair
  6. jp-ogv2-in-as-desk-toppled.png   (16x16, 1x1) - Toppled dusty cream classroom student desk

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

    def row(self, x0: int, y: int, cols: list[tuple[int, int, int, int]]) -> None:
        for dx, col in enumerate(cols):
            self.set(x0 + dx, y, col)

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

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-am-arcade-stool.png (16x16, 1x1) - Red Vinyl Arcade Stool
# =============================================================================
def gen_arcade_stool() -> Path:
    c = Canvas(16, 16)
    red, maple, pnk = R["red"], R["maple"], R["pink"]
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]

    # --- 3/4 Elliptical Glossy Red Vinyl Cushion Top Face (y=2..6) ---
    c.row(5, 2, [red[1], red[2], red[2], red[1], red[1], maple[0]])
    c.row(3, 3, [red[1], red[4], pnk[5], red[5], red[5], red[4], red[3], red[3], red[2], maple[0]])
    c.row(2, 4, [red[1], red[4], pnk[5], red[5], red[4], red[4], red[3], red[3], red[3], red[2], red[2], maple[0]])
    c.row(2, 5, [red[1], red[4], red[4], red[4], red[3], red[3], red[3], red[2], red[2], red[2], maple[2], maple[0]])
    # Stitched vinyl piping lip separating 3/4 top plane from cylindrical cushion side
    c.row(2, 6, [maple[0], red[3], red[5], red[5], red[4], red[4], red[3], red[3], red[2], maple[3], maple[1], maple[0]])

    # --- Plump Cylindrical Vinyl Drum Side (y=7..8) ---
    c.row(2, 7, [maple[0], red[2], red[3], red[3], red[2], red[2], maple[3], red[1], red[1], maple[1], maple[1], maple[0]])
    c.row(3, 8, [maple[0], red[1], red[2], red[2], maple[2], red[1], maple[1], maple[1], maple[0], maple[0]])

    # --- Polished Chrome Under-Seat Trim Ring (y=9) ---
    c.row(4, 9, [steel[1], steel[5], cw[5], steel[6], steel[4], steel[3], steel[1], steel[0]])

    # --- Central Telescoping Chrome Column (y=10..11, x=6..9) ---
    c.row(6, 10, [steel[0], steel[3], steel[1], steel[0]])
    c.row(6, 11, [steel[1], cw[5], steel[4], steel[0]])

    # --- Weighted 3/4 Elliptical Chrome Disc Base & Rubber Ring (y=12..14) ---
    c.row(5, 12, [steel[2], steel[5], cw[5], steel[4], steel[2], steel[0]])
    c.row(4, 13, [steel[1], steel[6], cw[4], steel[5], steel[4], steel[3], steel[2], steel[0]])
    c.row(4, 14, [steel[0], kuro[1], kuro[2], kuro[2], kuro[1], kuro[0], kuro[0], steel[0]])

    # --- Bottom-Right Ground Contact Shadow ---
    c.shadow(12, 13, inner=False)
    c.shadow(12, 14, inner=True)
    c.shadow(13, 14, inner=False)
    for x in range(5, 12):
        c.shadow(x, 15, inner=True)
    c.shadow(12, 15, inner=False)
    c.shadow(13, 15, inner=False)

    return c.save("jp-ogv2-in-am-arcade-stool.png")


# =============================================================================
# 2. jp-ogv2-in-am-pachinko-stool.png (16x16, 1x1) - Navy Pachinko Rail Stool
# =============================================================================
def gen_pachinko_stool() -> Path:
    c = Canvas(16, 16)
    navy, blue = R["navy"], R["blue"]
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]

    # --- 3/4 Elliptical Glossy Navy Vinyl Cushion Top Face (y=2..6) ---
    c.row(5, 2, [navy[1], navy[2], navy[2], navy[1], navy[1], navy[0]])
    c.row(3, 3, [navy[1], navy[4], blue[5], navy[5], blue[4], navy[4], navy[3], navy[3], navy[2], navy[0]])
    c.row(2, 4, [navy[1], navy[4], cw[5], blue[5], navy[4], navy[3], navy[3], navy[3], navy[2], navy[2], navy[1], navy[0]])
    # Subtle tufted center button dimple at (7..8, 5)
    c.row(2, 5, [navy[1], navy[4], navy[4], navy[3], navy[3], navy[1], navy[4], navy[2], navy[2], navy[2], navy[1], navy[0]])
    # Stitched front-top cushion welt seam
    c.row(2, 6, [navy[0], navy[3], navy[5], blue[4], navy[4], navy[4], navy[3], navy[3], navy[2], navy[2], navy[1], navy[0]])

    # --- Plump Cylindrical Navy Vinyl Side (y=7..8) ---
    c.row(2, 7, [navy[0], navy[2], navy[3], blue[2], navy[2], navy[2], navy[2], navy[1], navy[1], navy[1], navy[0], navy[0]])
    c.row(3, 8, [navy[0], navy[1], navy[2], navy[2], navy[1], navy[1], navy[1], navy[0], navy[0], navy[0]])

    # --- Under-Seat Swivel Shell Collar (y=9) ---
    c.row(4, 9, [kuro[1], kuro[4], steel[5], kuro[5], kuro[3], kuro[2], kuro[1], kuro[0]])

    # --- Chrome Hydraulic Column (y=10..11, x=6..9) ---
    c.row(6, 10, [steel[0], steel[4], steel[2], steel[0]])
    c.row(6, 11, [steel[2], cw[5], steel[4], steel[0]])

    # --- Horizontal Bolted Steel Floor Rail & Central Slider Flange (y=12..14, x=1..14) ---
    c.row(1, 12, [
        steel[1], steel[3], steel[3], steel[2],
        steel[4], steel[6], cw[5], steel[4], steel[2],
        steel[2], steel[2], steel[2], steel[2], steel[0],
    ])
    c.row(1, 13, [
        steel[1], cw[4], steel[4], kuro[2],
        steel[5], steel[5], steel[6], steel[4], steel[3],
        kuro[2], steel[3], steel[3], steel[5], steel[0],
    ])
    c.row(1, 14, [
        kuro[0], kuro[1], kuro[2], kuro[1],
        kuro[2], steel[2], steel[3], steel[1], kuro[1],
        kuro[1], kuro[1], kuro[0], kuro[1], kuro[0],
    ])

    # --- Bottom-Right Ground Contact Shadow ---
    c.shadow(15, 13, inner=False)
    c.shadow(15, 14, inner=True)
    for x in range(2, 14):
        c.shadow(x, 15, inner=True)
    c.shadow(14, 15, inner=False)
    c.shadow(15, 15, inner=False)

    return c.save("jp-ogv2-in-am-pachinko-stool.png")


# =============================================================================
# 3. jp-ogv2-in-am-ashtray-stand.png (16x32, 1x2) - Chrome Standing Ashtray
# =============================================================================
def gen_ashtray_stand() -> Path:
    c = Canvas(16, 32)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    conc, stone, kuro = R["concrete"], R["stone"], R["kuro"]
    org = R["orange"]

    # --- Waist-High Cylindrical Stainless Bowl + Silica Sand & Ash (y=9..15, x=3..12) ---
    # Top elliptical rim back arc
    c.row(5, 9, [steel[2], steel[5], cw[5], steel[5], steel[4], steel[1]])
    # Recessed grey silica sand dish + ash dots + tiny filter cigarette butt
    c.row(4, 10, [steel[2], cw[5], stone[3], conc[5], stone[4], kuro[2], conc[4], steel[2]])
    c.row(3, 11, [steel[1], steel[6], conc[5], kuro[1], white[6], org[4], conc[5], stone[5], steel[4], steel[0]])
    c.row(3, 12, [steel[1], steel[5], conc[4], conc[6], stone[3], conc[5], conc[4], stone[4], steel[3], steel[0]])
    # Gleaming 3/4 front elliptical chrome rim bevel
    c.row(3, 13, [steel[1], steel[4], cw[5], white[6], steel[6], steel[5], steel[4], steel[3], steel[2], steel[0]])
    # Polished cylindrical stainless head drum with vertical reflection & bounce light
    c.row(3, 14, [steel[0], steel[3], steel[6], cw[5], steel[5], steel[4], steel[2], steel[3], steel[1], steel[0]])
    c.row(4, 15, [steel[0], steel[4], steel[5], steel[4], steel[3], steel[1], steel[2], steel[0]])

    # --- Slender Polished Chrome Column (y=16..25, x=6..9) ---
    c.row(6, 16, [steel[0], steel[2], steel[1], steel[0]])  # under-bowl shadow collar
    for y in range(17, 21):
        hi = cw[5] if y in (17, 18) else steel[6]
        c.row(6, y, [steel[2], hi, steel[4], steel[0]])
    # Decorative mid-column chrome joint ring
    c.row(6, 21, [steel[3], white[6], steel[5], steel[1]])
    for y in range(22, 26):
        hi = cw[5] if y == 22 else steel[6]
        c.row(6, y, [steel[2], hi, steel[3], steel[0]])

    # --- Weighted 3/4 Domed Chrome Base & Rubber Rim (y=26..29, x=3..12) ---
    c.row(5, 26, [steel[1], steel[5], cw[5], steel[4], steel[2], steel[0]])
    c.row(4, 27, [steel[1], steel[6], cw[5], steel[5], steel[4], steel[3], steel[2], steel[0]])
    c.row(3, 28, [steel[0], steel[4], cw[4], steel[5], steel[4], steel[3], steel[2], steel[3], steel[1], steel[0]])
    c.row(4, 29, [steel[0], kuro[2], kuro[3], kuro[2], kuro[1], kuro[0], kuro[1], steel[0]])

    # --- Bottom-Right Ground Contact Shadow ---
    c.shadow(13, 28, inner=False)
    c.shadow(12, 29, inner=True)
    c.shadow(13, 29, inner=False)
    for x in range(5, 12):
        c.shadow(x, 30, inner=True)
    c.shadow(12, 30, inner=False)
    c.shadow(13, 30, inner=False)

    return c.save("jp-ogv2-in-am-ashtray-stand.png")


# =============================================================================
# 4. jp-ogv2-in-andon.png (16x16, 1x1) - Traditional Wooden Square Floor Andon
# =============================================================================
def gen_andon() -> Path:
    c = Canvas(16, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    yel, org, cream, white = R["yellow"], R["orange"], R["cream"], R["white"]

    # --- 3/4 Open Top Wooden Frame (kasagi) & Warm Interior Glow (y=1..4, x=3..12) ---
    c.row(3, 1, [wood[2], cedar[4], cedar[3], cedar[3], cedar[3], cedar[3], cedar[2], cedar[2], wood[2], dw[1]])
    c.row(3, 2, [wood[1], cedar[5], org[4], yel[4], yel[5], yel[5], yel[4], org[3], wood[3], dw[0]])
    c.row(3, 3, [wood[1], cedar[5], yel[4], yel[5], cream[6], yel[5], yel[4], org[4], wood[3], dw[0]])
    # Crisp sunlit front-top wooden rail bevel
    c.row(3, 4, [wood[2], cedar[6], cedar[6], cedar[5], cedar[6], cedar[5], cedar[5], cedar[4], cedar[3], dw[1]])

    # --- Front Glowing Washi Paper Shade & Kumiko Lattice (y=5..10, x=3..12) ---
    c.row(3, 5, [wood[1], cedar[4], org[3], yel[4], yel[4], yel[4], yel[3], org[3], wood[3], dw[0]])
    c.row(3, 6, [wood[1], cedar[4], yel[4], yel[5], cream[6], yel[5], yel[4], org[4], wood[3], dw[0]])
    # Delicate horizontal kumiko wooden lattice bar warmly backlit
    c.row(3, 7, [wood[1], cedar[4], wood[4], org[3], cedar[3], cedar[3], org[3], wood[3], wood[3], dw[0]])
    # Warm oil-wick core glow
    c.row(3, 8, [wood[1], cedar[3], yel[4], yel[5], white[6], cream[6], yel[5], org[4], wood[2], dw[0]])
    c.row(3, 9, [wood[0], cedar[3], org[4], yel[5], yel[5], yel[5], yel[4], org[3], wood[2], dw[0]])
    c.row(3, 10, [wood[0], cedar[3], org[3], org[4], yel[4], yel[4], org[4], org[2], wood[2], dw[0]])

    # --- Stepped Wooden Pedestal Base (dai) Catching Warm Lantern Light (y=11..14, x=2..13) ---
    c.row(2, 11, [wood[2], cedar[5], cedar[5], cedar[6], org[5], yel[4], yel[4], org[4], cedar[5], cedar[4], cedar[3], dw[1]])
    c.row(2, 12, [wood[1], cedar[4], cedar[4], wood[5], cedar[5], cedar[5], cedar[5], wood[5], wood[4], wood[3], wood[2], dw[0]])
    # Recessed oil-wick drawer apron with tiny brass pull at x=7..8
    c.row(2, 13, [dw[1], wood[2], dw[3], dw[4], dw[3], yel[4], org[3], dw[3], dw[2], dw[2], dw[1], dw[0]])
    # Carved corner feet with open shadow arch underneath
    c.set(2, 14, dw[0])
    c.set(3, 14, wood[1])
    c.set(4, 14, dw[0])
    for x in range(5, 11):
        c.shadow(x, 14, inner=True)
    c.set(11, 14, dw[0])
    c.set(12, 14, dw[1])
    c.set(13, 14, dw[0])

    # --- Bottom-Right Ground Contact Shadow ---
    c.shadow(14, 12, inner=False)
    c.shadow(14, 13, inner=True)
    c.shadow(14, 14, inner=False)
    for x in range(3, 13):
        c.shadow(x, 15, inner=True)
    c.shadow(13, 15, inner=False)
    c.shadow(14, 15, inner=False)

    return c.save("jp-ogv2-in-andon.png")


# =============================================================================
# 5. jp-ogv2-in-as-chair-toppled.png (16x16, 1x1) - Toppled School Chair
# =============================================================================
def gen_chair_toppled() -> Path:
    c = Canvas(16, 16)
    cedar, wood, dw = R["cedar"], R["wood"], R["darkwood"]
    straw, stone = R["straw"], R["stone"]
    steel, kuro = R["steel"], R["kuro"]
    org, brk, roof = R["orange"], R["brick"], R["rooftile"]

    # --- 4 Tubular Steel Legs Jutting Up / North-East (y=1..7) ---
    # Rear-left lower leg (x=2..3, y=4..6)
    c.set(2, 4, kuro[1])  # rubber foot cap
    c.set(2, 5, steel[4])
    c.set(3, 5, steel[2])
    c.set(3, 6, steel[3])

    # Rear-right lower leg extending east/NE with rust (x=13..14, y=4..8)
    c.set(14, 4, kuro[0])  # rubber foot cap
    c.set(14, 5, brk[3])   # rusted pipe
    c.set(13, 5, steel[3])
    c.set(13, 6, brk[2])
    c.set(13, 7, steel[2])
    c.set(13, 8, steel[1])

    # Front-left upper leg sticking up from standing seat top (x=3..5, y=1..4)
    c.set(3, 1, kuro[2]); c.set(4, 1, kuro[0])  # rubber foot ferrule
    c.set(3, 2, steel[5]); c.set(4, 2, steel[2])
    c.set(4, 3, steel[5]); c.set(5, 3, steel[2])
    c.set(4, 4, steel[4]); c.set(5, 4, steel[1])
    c.set(3, 4, steel[2])  # side H-stretcher bar to rear-left leg

    # Front-right upper leg with flaky orange-red rust (x=11..13, y=1..4)
    c.set(12, 1, kuro[1]); c.set(13, 1, kuro[0])  # rubber foot ferrule
    c.set(12, 2, org[3]);  c.set(13, 2, brk[2])   # flaking rust
    c.set(11, 3, brk[4]);  c.set(12, 3, roof[2])
    c.set(11, 4, steel[4]); c.set(12, 4, brk[2])
    c.set(13, 4, steel[2])  # side H-stretcher bar to rear-right leg

    # --- Vertically Standing Plywood Seat Pan + Steel Under-Frame (y=5..9, x=3..12) ---
    # 3/4 top edge of the standing wooden seat pan (sunlit waterfall lip)
    c.row(3, 5, [wood[2], cedar[6], cedar[6], cedar[5], cedar[5], straw[4], cedar[4], cedar[4], wood[4], dw[1]])
    c.row(3, 6, [wood[1], steel[4], cedar[4], wood[5], wood[4], wood[4], wood[3], wood[3], brk[3], dw[0]])
    # Underside plywood & grey tubular steel U-frame
    c.row(3, 7, [kuro[1], steel[4], wood[3], dw[4], wood[3], dw[3], wood[2], dw[3], steel[2], kuro[0]])
    c.row(3, 8, [kuro[1], steel[3], steel[4], steel[3], steel[3], brk[2], steel[2], steel[3], steel[2], kuro[0]])
    c.row(4, 9, [dw[1], steel[4], dw[2], dw[2], dw[1], dw[1], steel[3], dw[0]])

    # --- Open Floor Gap Bridged ONLY by Twin Steel Backrest Spine Pipes (y=10..11) ---
    # y=10: transparent everywhere except the two steel spine tubes at x=4..5 and x=10..11!
    c.set(4, 10, steel[1]); c.set(5, 10, steel[5])
    c.set(10, 10, steel[3]); c.set(11, 10, steel[0])
    # y=11: twin steel spine tubes + floor shadow right behind fallen backrest
    c.set(4, 11, steel[1]); c.set(5, 11, steel[4])
    for sx in range(6, 10):
        c.shadow(sx, 11, inner=True)
    c.set(10, 11, brk[3]); c.set(11, 11, steel[0])

    # --- Curved Plywood Backrest Slat Resting Flat on Floor (y=12..14, x=2..13) ---
    c.row(2, 12, [wood[1], cedar[5], cedar[5], steel[4], cedar[4], straw[3], cedar[4], cedar[4], steel[3], cedar[3], wood[3], dw[1]])
    c.row(2, 13, [wood[2], cedar[6], cedar[5], steel[5], cedar[5], cedar[4], stone[3], cedar[4], steel[4], wood[4], wood[3], dw[0]])
    c.row(2, 14, [dw[1], wood[3], wood[3], kuro[1], wood[2], wood[2], wood[2], wood[1], kuro[0], wood[1], dw[1], dw[0]])

    # --- Bottom-Right Ground Contact Shadow ---
    c.shadow(14, 8, inner=False)
    c.shadow(14, 13, inner=False)
    c.shadow(14, 14, inner=True)
    for x in range(3, 13):
        c.shadow(x, 15, inner=True)
    c.shadow(13, 15, inner=False)
    c.shadow(14, 15, inner=False)

    return c.save("jp-ogv2-in-as-chair-toppled.png")


# =============================================================================
# 6. jp-ogv2-in-as-desk-toppled.png (16x16, 1x1) - Toppled Student Desk
# =============================================================================
def gen_desk_toppled() -> Path:
    c = Canvas(16, 16)
    cream, kinari = R["cream"], R["kinari"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    stone, flag = R["stone"], R["flagstone"]
    steel, kuro = R["steel"], R["kuro"]
    org, brk, roof = R["orange"], R["brick"], R["rooftile"]

    # --- 4 Rusty Tubular Steel Legs Extending North-East (y=0..11, x=6..15) ---
    # Leg 1 (back-west leg, x=6..11, y=0..4)
    c.set(10, 0, kuro[1]); c.set(11, 0, kuro[0])  # rubber foot cap
    c.set(9, 1, steel[4]); c.set(10, 1, steel[1])
    c.set(8, 2, steel[4]); c.set(9, 2, brk[2])
    c.set(7, 3, steel[3]); c.set(8, 3, steel[1])
    c.set(6, 4, steel[3])

    # Leg 2 (front-west upper leg with heavy rust, x=9..14, y=1..5)
    c.set(13, 1, kuro[1]); c.set(14, 1, kuro[0])  # rubber foot cap
    c.set(12, 2, org[3]);  c.set(13, 2, brk[2])   # flaking orange rust
    c.set(11, 3, brk[4]);  c.set(12, 3, roof[2])
    c.set(10, 4, steel[5]); c.set(11, 4, steel[2])
    c.set(9, 5, steel[5]);  c.set(10, 5, steel[2])

    # Leg 3 (back-east leg, x=11..15, y=4..8)
    c.set(15, 4, kuro[1]); c.set(15, 5, kuro[0])  # rubber foot cap
    c.set(14, 5, steel[4]); c.set(14, 6, steel[1])
    c.set(13, 6, brk[3]);   c.set(13, 7, roof[1])
    c.set(12, 7, steel[3]); c.set(12, 8, steel[1])

    # Leg 4 (lower-east leg resting toward floor + side stretcher bar, x=11..15, y=7..11)
    c.set(15, 7, kuro[1]); c.set(15, 8, kuro[0])  # rubber foot cap
    c.set(14, 8, steel[5]); c.set(14, 9, steel[1])
    c.set(13, 9, org[2]);   c.set(13, 10, brk[1])
    c.set(12, 10, steel[4]); c.set(12, 11, steel[0])
    c.set(11, 11, steel[2])
    # Side steel H-stretcher connecting Leg 2/3/4
    c.set(12, 5, steel[2]); c.set(12, 6, steel[2]); c.set(13, 8, steel[2])

    # --- Under-Desk Grey Sheet-Metal Book Cubby (x=6..12, y=4..10) ---
    cubby_pixels = [
        (7, 4, steel[3]), (8, 4, steel[2]),
        (6, 5, steel[4]), (7, 5, steel[3]), (8, 5, steel[2]),
        (9, 6, steel[3]), (10, 6, kuro[2]),
        (10, 7, steel[3]), (11, 7, kuro[2]),
        (11, 8, steel[2]), (12, 8, kuro[1]),
        (11, 9, brk[2]),   (12, 9, kuro[0]),
        (10, 10, steel[2]), (11, 10, kuro[1]),
    ]
    for cx, cy, ccol in cubby_pixels:
        c.set(cx, cy, ccol)

    # --- Tilted Dusty Cream Melamine Tabletop Facing South/SW (x=1..12, y=5..14) ---
    # Molded wooden edge-band bevel along sunlit top-left & upper-right + dusty cream surface
    desktop_rows = [
        (6, 5, [wood[3], cedar[5], wood[2]]),
        (5, 6, [wood[3], cedar[5], cream[5], cream[4], wood[3]]),
        (4, 7, [wood[3], cedar[5], cream[6], cream[5], cream[4], flag[4], wood[2]]),
        (3, 8, [wood[3], cedar[4], cream[5], cream[5], stone[4], cream[3], cream[3], wood[2]]),
        (2, 9, [wood[2], cedar[4], cream[5], cream[4], cream[1], kinari[3], cream[3], flag[3], dw[2]]),
        (1, 10, [wood[2], cream[5], cream[4], stone[2], cream[4], cream[3], flag[3], cream[2], dw[1]]),
        (1, 11, [dw[2], cream[3], cream[4], kinari[3], cream[3], stone[3], cream[2], dw[1]]),
        (2, 12, [dw[2], cream[2], cream[3], flag[3], cream[2], dw[1]]),
        (3, 13, [dw[1], cream[2], cream[1], dw[1]]),
        (4, 14, [dw[0], wood[1], dw[0]]),
    ]
    for rx, ry, rcols in desktop_rows:
        c.row(rx, ry, rcols)

    # --- Grounded Bottom-Right Contact Shadow ---
    c.shadow(13, 11, inner=False)
    c.shadow(14, 10, inner=False)
    for sx in range(8, 13):
        c.shadow(sx, 13, inner=(sx <= 11))
    for sx in range(7, 13):
        c.shadow(sx, 14, inner=(sx <= 11))
    for sx in range(4, 13):
        c.shadow(sx, 15, inner=(sx <= 10))

    return c.save("jp-ogv2-in-as-desk-toppled.png")


def main() -> None:
    paths = [
        gen_arcade_stool(),
        gen_pachinko_stool(),
        gen_ashtray_stand(),
        gen_andon(),
        gen_chair_toppled(),
        gen_desk_toppled(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
