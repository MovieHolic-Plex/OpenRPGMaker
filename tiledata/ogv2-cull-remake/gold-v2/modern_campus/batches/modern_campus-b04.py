#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch modern_campus-b04 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (strictly locked, binary alpha, zero #000000).
Every item is individually hand-crafted pixel-by-pixel with zero shared box templates.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_campus-b04_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, "PNG")


def draw_key_box(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-key-box (16x32): Wall-mounted open steel key cabinet with 3 hook tiers & color tags."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    asphalt = R["asphalt"]
    ink = R["ink"]
    white = R["white"]
    cha = R["cha"]

    # Main wall-mounted steel box housing (x=1..10, y=4..24) + swung-open right door (x=11..14, y=5..26)
    # Unified 4px 3/4 top plane (y=4..7) + crisp front lip at y=7
    c.hline(1, 10, 4, kuro[1])
    c.fill(2, 5, 9, 6, steel[4])
    c.hline(2, 6, 5, steel[5])    # smooth upper-left directional light
    c.set(2, 6, steel[5])
    c.hline(2, 8, 7, steel[6])    # bright 1px front top edge
    c.set(9, 7, steel[5])

    # Cabinet side frames & bottom frame
    c.vline(1, 5, 24, kuro[1])
    c.vline(2, 8, 22, steel[3])   # inner left steel wall thickness
    c.vline(10, 5, 24, kuro[0])   # hinge seam column
    c.hline(2, 9, 23, steel[4])   # bottom inner sill
    c.hline(1, 10, 24, kuro[0])   # cabinet bottom outline

    # Recessed dark backplate (x=3..9, y=8..22)
    c.fill(3, 8, 9, 22, asphalt[1])
    c.hline(3, 9, 8, kuro[0])     # overhang shadow under cabinet top
    c.vline(3, 9, 22, asphalt[0])

    # 3 horizontal key-hook rails + colorful tagged keys
    # Tier 1: rail at y=10
    c.hline(3, 9, 10, steel[3])
    for hx in (4, 6, 8):
        c.set(hx, 10, steel[5])
    c.set(4, 11, R["red"][4])
    c.set(4, 12, steel[6])
    c.set(4, 13, steel[5])

    c.set(6, 11, R["blue"][4])
    c.set(6, 12, steel[6])
    c.set(6, 13, cha[6])

    c.set(8, 11, R["foliage"][5])
    c.set(8, 12, steel[5])

    # Tier 2: rail at y=14
    c.hline(3, 9, 14, steel[3])
    for hx in (4, 6, 8):
        c.set(hx, 14, steel[5])
    c.set(4, 15, R["orange"][4])
    c.set(4, 16, cha[7])
    c.set(4, 17, cha[5])

    c.set(6, 15, R["teal"][4])
    c.set(6, 16, steel[6])
    c.set(6, 17, steel[4])

    c.set(8, 15, R["pink"][4])
    c.set(8, 16, steel[6])

    # Tier 3: rail at y=18 (middle hook empty for lived-in staffroom feel)
    c.hline(3, 9, 18, steel[3])
    for hx in (4, 6, 8):
        c.set(hx, 18, steel[5])
    c.set(4, 19, R["blue"][5])
    c.set(4, 20, steel[6])
    c.set(4, 21, steel[4])

    c.set(8, 19, R["orange"][5])
    c.set(8, 20, cha[7])
    c.set(8, 21, cha[5])

    # Swung-open right door wing stepping forward diagonally (x=11..14)
    # Top thickness stepping down-right: y=5 -> y=6 -> y=7
    c.set(11, 5, kuro[1])
    c.set(12, 5, kuro[1])
    c.set(13, 6, kuro[1])
    c.set(14, 7, kuro[0])
    c.set(11, 6, steel[5])
    c.set(12, 6, steel[6])
    c.set(13, 7, steel[6])

    # Open door inner panel
    c.vline(11, 7, 23, steel[2])
    c.vline(12, 7, 24, steel[3])
    c.vline(13, 8, 24, steel[4])
    c.vline(14, 8, 25, kuro[0])

    # Protruding chrome lock latch tab on outer door edge
    c.set(14, 15, steel[6])
    c.set(15, 15, steel[4])
    c.set(15, 16, kuro[0])

    # White room-number index card inside open door
    c.fill(11, 8, 13, 13, white[5])
    c.set(12, 8, white[6])
    c.set(12, 9, R["blue"][3])
    c.set(12, 11, steel[3])
    c.set(13, 11, steel[3])

    # Spare tagged key on inner door
    c.set(12, 16, steel[5])
    c.set(12, 17, R["red"][4])
    c.set(12, 18, steel[6])
    c.set(12, 20, steel[5])
    c.set(12, 21, R["green"][4])
    c.set(12, 22, steel[5])

    # Diagonally stepped bottom edge of open door
    c.set(11, 24, kuro[0])
    c.set(12, 25, kuro[0])
    c.set(13, 25, kuro[0])
    c.set(14, 26, kuro[0])

    # Wall drop shadow under cabinet & swung door
    c.hline(2, 10, 25, ink[0])
    c.hline(3, 9, 26, ink[0])
    c.set(11, 25, ink[0])
    c.set(12, 26, ink[0])
    c.set(13, 26, ink[0])
    c.set(14, 27, ink[0])
    return c


def draw_music_stand(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-music-stand (16x32): Black iron music stand — tilted rack, single white score sheet, tripod."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    concrete = R["concrete"]
    cha = R["cha"]
    ink = R["ink"]

    # Tilted black iron music desk rack (x=2..13, y=4..12) — clearly visible dark iron wings framing the sheet!
    c.hline(3, 12, 4, kuro[1])
    c.fill(2, 5, 13, 12, kuro[2])
    # Sculpted curved iron shoulders & metallic upper-left rim sheen
    c.set(2, 5, kuro[1])
    c.set(13, 5, kuro[0])
    c.vline(2, 6, 12, kuro[3])
    c.vline(3, 5, 12, kuro[3])
    c.set(3, 5, kuro[4])
    c.vline(12, 5, 12, kuro[1])
    c.vline(13, 6, 12, kuro[0])

    # Single crisp white sheet of music resting on the tilted black rack (x=4..11, y=5..12)
    c.fill(4, 5, 11, 12, white[5])
    c.fill(4, 5, 8, 7, white[6])  # upper-left paper illumination
    c.vline(4, 5, 12, white[6])
    c.vline(11, 6, 12, white[3])  # subtle right paper edge shade
    c.set(11, 5, white[4])        # slight page corner lift

    # Horizontal gray staff lines (zero musical notes per spec: "위에 흰 악보 한 장, 음표 없이 회색 줄")
    for sy in (7, 9, 11):
        c.hline(5, 10, sy, concrete[3])
        c.set(10, sy, concrete[2])

    # Protruding 3/4 bottom music lip / tray shelf (x=1..14, y=13..15)
    c.set(1, 13, kuro[1])
    c.hline(2, 8, 13, kuro[4])    # visible 3/4 top lip of music shelf
    c.hline(9, 13, 13, kuro[3])
    c.set(14, 13, kuro[0])

    c.set(1, 14, kuro[0])
    c.hline(2, 8, 14, kuro[5])    # crisp metallic front edge
    c.hline(9, 13, 14, kuro[3])
    c.set(14, 14, kuro[0])

    c.hline(2, 13, 15, kuro[0])   # underside eave shadow

    # Slender central telescoping iron column (x=7..8, y=16..25)
    for y in range(16, 26):
        c.set(7, y, kuro[4] if y < 20 else kuro[3])
        c.set(8, y, kuro[1])
    # Height-adjustment collar + small brass tension knob at y=19..20
    c.set(6, 19, kuro[2])
    c.set(7, 19, steel[5])
    c.set(8, 19, kuro[2])
    c.set(9, 19, cha[6])
    c.set(6, 20, kuro[0])
    c.set(9, 20, kuro[0])

    # Tripod central collar (y=25..26)
    c.set(7, 25, kuro[5])
    c.set(8, 25, kuro[2])
    c.set(7, 26, kuro[3])
    c.set(8, 26, kuro[1])

    # Third (rear) tripod leg extending back-upward (y=24..25) — darker depth offset!
    c.set(9, 25, kuro[2])
    c.set(10, 24, kuro[3])
    c.set(11, 24, kuro[1])
    c.set(10, 25, ink[0])
    c.set(11, 25, ink[0])

    # Front-left splayed iron leg with crisp metallic specular top edge so it pops on dark floors
    c.set(6, 26, kuro[5])
    c.set(6, 27, kuro[1])
    c.set(5, 27, kuro[5])
    c.set(5, 28, kuro[1])
    c.set(4, 28, kuro[4])
    c.set(4, 29, kuro[0])
    c.set(3, 29, kuro[4])
    c.set(2, 29, kuro[2])         # rubber foot cap
    c.set(2, 30, ink[0])
    c.set(3, 30, ink[0])
    c.set(4, 30, ink[0])

    # Front-right splayed iron leg
    c.set(9, 26, kuro[4])
    c.set(9, 27, kuro[1])
    c.set(10, 27, kuro[4])
    c.set(10, 28, kuro[0])
    c.set(11, 28, kuro[3])
    c.set(11, 29, kuro[0])
    c.set(12, 29, kuro[3])
    c.set(13, 29, kuro[1])        # rubber foot cap
    c.set(11, 30, ink[0])
    c.set(12, 30, ink[0])
    c.set(13, 30, ink[0])

    # Center tripod projected floor shadow
    c.hline(6, 9, 29, ink[0])

    return c


def draw_scale(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-scale (16x32): Infirmary digital scale — white platform, slender post, glowing green window."""
    c = Canvas(16, 32)
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    asphalt = R["asphalt"]
    green = R["green"]
    foliage = R["foliage"]
    kuro = R["kuro"]
    ink = R["ink"]

    # Top display head (x=4..11, y=3..8) with clear 3/4 top bevel (y=3..4)
    c.hline(5, 10, 3, cw[1])
    c.set(4, 4, cw[1])
    c.hline(5, 9, 4, white[6])
    c.set(10, 4, white[5])
    c.set(11, 4, cw[0])

    # Display front housing (y=5..8)
    c.fill(4, 5, 11, 8, white[4])
    c.vline(4, 5, 7, cw[1])
    c.vline(11, 5, 7, cw[0])
    c.hline(5, 10, 5, white[5])
    c.hline(5, 10, 8, cw[2])
    c.set(4, 8, cw[0])
    c.set(11, 8, cw[0])

    # Dark screen bezel + glowing green light cluster (no digits)
    c.fill(5, 6, 10, 7, foliage[0])
    c.set(6, 6, green[5])
    c.set(7, 6, green[5])
    c.set(8, 6, green[4])
    c.set(9, 6, foliage[4])
    c.set(6, 7, green[4])
    c.set(7, 7, green[4])
    c.set(8, 7, green[3])

    # Sleek 3px slender vertical column (x=6..8, y=9..20)
    c.hline(6, 8, 9, cw[1])
    c.set(7, 9, white[4])
    for y in range(10, 21):
        c.set(6, y, cw[1])
        c.set(7, y, white[6])     # crisp lit enamel post
        c.set(8, y, cw[2])
    # Flip-out stadiometer height bar tab on column
    c.set(9, 12, steel[5])
    c.set(10, 12, steel[4])
    c.set(9, 13, cw[0])

    # Base weighing platform (x=2..13, y=20..29) — deep 6px 3/4 top plane (y=20..25)
    c.hline(3, 12, 20, cw[1])
    c.fill(3, 21, 12, 25, white[5])
    c.vline(2, 21, 27, cw[1])
    c.vline(3, 21, 25, white[6])
    c.vline(12, 21, 25, white[4])
    c.vline(13, 21, 27, cw[0])

    # Dark non-slip ribbed rubber foot-mat inset on top plane (x=4..11, y=21..24)
    c.fill(4, 21, 11, 24, asphalt[1])
    for rx in (4, 5, 6, 9, 10, 11):
        c.set(rx, 22, asphalt[3])
        c.set(rx, 24, asphalt[3])
    c.vline(7, 21, 24, asphalt[2])
    c.vline(8, 21, 24, asphalt[0])

    # Column base collar joining platform rear
    c.set(6, 20, cw[2])
    c.set(7, 20, white[6])
    c.set(8, 20, cw[2])

    # Bright 1px front bevel of white platform (y=26) + 2px vertical skirt (y=27..28)
    c.hline(3, 9, 26, white[6])
    c.hline(10, 12, 26, white[4])
    c.hline(3, 12, 27, cw[2])
    c.hline(3, 7, 27, cw[3])
    c.hline(3, 12, 28, cw[0])
    c.set(2, 28, cw[0])
    c.set(13, 28, cw[0])

    # Rubber feet + grounded contact shadow
    c.hline(3, 13, 29, ink[0])
    c.set(3, 29, kuro[1])
    c.set(4, 29, kuro[2])
    c.set(11, 29, kuro[1])
    c.set(12, 29, kuro[1])
    c.hline(4, 13, 30, ink[0])

    return c


def draw_sink(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-sink (16x32): Wall-hung white porcelain sink with mirror above, silver tap & drainpipe."""
    c = Canvas(16, 32)
    white = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    steel = R["steel"]
    pink = R["pink"]
    ink = R["ink"]

    # Wall mirror (x=4..11, y=1..9) — clean wall gap between mirror and faucet!
    c.hline(4, 11, 1, cw[1])
    c.vline(4, 2, 8, cw[1])
    c.vline(11, 2, 8, cw[0])
    c.fill(5, 2, 10, 8, glass[4])
    c.fill(5, 2, 7, 4, glass[5])
    c.fill(8, 6, 10, 8, glass[3])
    # Crisp diagonal mirror reflections
    c.set(5, 5, glass[6])
    c.set(6, 4, white[6])
    c.set(7, 3, white[6])
    c.set(8, 2, glass[6])
    c.set(7, 7, glass[6])
    c.set(8, 6, glass[6])
    c.set(9, 5, glass[5])

    # Mirror shelf ledge (y=9) + small pink soap bar + under-shelf shadow (y=10)
    c.hline(4, 11, 9, white[5])
    c.set(4, 9, cw[2])
    c.set(11, 9, cw[1])
    c.hline(5, 11, 10, cw[0])
    c.set(9, 8, pink[5])
    c.set(10, 8, pink[3])

    # Porcelain sink backsplash & rear deck (x=3..12, y=13..14)
    c.hline(3, 12, 13, cw[1])
    c.hline(3, 12, 14, white[5])
    c.set(3, 14, white[6])
    c.set(4, 14, white[6])

    # Silver chrome faucet arching above center rear deck (y=12..14)
    c.set(7, 12, steel[6])
    c.set(8, 12, steel[4])
    c.set(7, 13, steel[5])
    c.set(8, 13, steel[2])
    c.set(7, 14, steel[6])
    c.set(5, 14, R["blue"][4])    # cold tap
    c.set(10, 14, R["red"][4])    # hot tap

    # Rounded D-shaped 3/4 porcelain basin top plane (x=2..13, y=15..19 — 6px deep y=14..19)
    c.vline(2, 15, 20, cw[1])
    c.vline(13, 15, 20, cw[0])
    c.fill(3, 15, 12, 19, white[5])
    c.vline(3, 15, 19, white[6])
    c.vline(12, 15, 19, white[4])

    # Deeply sculpted oval inner washbowl (x=4..11, y=15..18)
    c.hline(5, 10, 15, cw[0])     # crisp deep inner back shadow under deck
    c.set(4, 15, cw[1])
    c.set(11, 15, cw[0])
    c.fill(4, 16, 11, 16, cw[1])
    c.fill(4, 17, 11, 18, cw[3])
    c.set(4, 18, white[4])
    c.set(5, 18, white[5])        # gleaming wet inner curve
    c.set(6, 18, white[4])
    # Silver drain hole
    c.set(7, 17, ink[0])
    c.set(8, 17, steel[3])

    # Bright curved front porcelain rim (y=19)
    c.hline(4, 10, 19, white[6])
    c.set(3, 19, white[5])
    c.set(11, 19, white[4])

    # Sculpted rounded front porcelain apron (y=20..23)
    c.hline(3, 12, 20, white[4])
    c.hline(4, 8, 20, white[5])
    c.set(12, 20, cw[3])

    c.set(2, 21, cw[0])
    c.hline(3, 12, 21, cw[3])
    c.hline(4, 7, 21, white[4])
    c.set(12, 21, cw[2])
    c.set(13, 21, cw[0])

    c.set(3, 22, cw[1])
    c.hline(4, 11, 22, cw[2])
    c.set(12, 22, cw[0])

    c.hline(5, 10, 23, cw[0])
    c.hline(6, 9, 23, cw[1])

    # Underneath: silver chrome P-trap drainpipe + wall brackets (y=24..30)
    c.set(5, 24, cw[1])
    c.set(10, 24, cw[0])
    c.set(7, 24, steel[5])
    c.set(8, 24, steel[2])
    for y in range(25, 29):
        c.set(7, y, steel[6] if y < 28 else steel[4])
        c.set(8, y, steel[2])
    c.set(9, 27, steel[4])
    c.set(9, 28, steel[1])
    c.set(6, 28, steel[3])

    c.hline(5, 11, 29, ink[0])
    c.hline(6, 10, 30, ink[0])

    return c


def draw_tea_shelf(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-tea-shelf (16x32): Wooden tea sideboard with white electric kettle, teacup & glass doors."""
    c = Canvas(16, 32)
    cha = R["cha"]
    dw = R["darkwood"]
    white = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    kuro = R["kuro"]
    midori = R["midori"]
    aka = R["aka"]
    blue = R["blue"]
    ink = R["ink"]

    # Wooden cabinet 3/4 top counter (x=1..14, y=10..15 — 6px deep!)
    c.hline(2, 13, 10, cha[1])
    c.set(1, 11, cha[1])
    c.set(14, 11, cha[0])
    c.fill(2, 11, 13, 14, cha[5])
    c.hline(2, 9, 11, cha[6])
    c.hline(3, 11, 13, cha[6])
    c.set(11, 12, cha[4])
    c.set(12, 14, cha[4])

    # Cabinet side outlines + 1px bright front wooden lip (y=15) + 1px eave shadow (y=16)
    c.vline(1, 12, 28, cha[0])
    c.vline(14, 12, 28, cha[0])
    c.hline(2, 10, 15, cha[7])
    c.hline(11, 13, 15, cha[6])
    c.hline(2, 13, 16, cha[1])

    # Prop 1 on counter: White electric kettle on left (x=2..8, y=3..13) with crisp outline!
    c.hline(4, 6, 3, cw[0])       # top lid contour
    c.set(5, 3, kuro[1])          # lid button
    c.set(3, 4, cw[1])
    c.hline(4, 6, 4, white[6])
    c.set(7, 4, cw[1])

    # Kettle pitcher body (x=3..7, y=5..12) + outer contour & spout
    c.fill(4, 5, 6, 12, white[5])
    c.vline(3, 5, 11, cw[1])      # crisp left body edge
    c.vline(4, 5, 11, white[6])   # bright left pitcher highlight
    c.vline(6, 6, 12, cw[4])
    c.vline(7, 5, 12, cw[1])      # crisp right body edge
    # Spout on upper-right (x=8, y=5..6)
    c.set(7, 5, white[6])
    c.set(8, 5, cw[2])
    c.set(8, 6, cw[0])
    # Black handle loop on left (x=2, y=6..10)
    c.set(2, 6, kuro[2])
    c.vline(2, 7, 10, kuro[0])
    c.set(3, 7, kuro[1])
    # Vertical blue water-gauge window
    c.set(5, 7, glass[3])
    c.set(5, 8, glass[5])
    c.set(5, 9, glass[4])
    c.set(5, 10, glass[2])
    # Circular dark power base on counter
    c.hline(3, 7, 12, kuro[2])
    c.hline(3, 7, 13, kuro[0])
    c.set(4, 12, kuro[3])

    # Prop 2 on counter: Ceramic teacup with green tea on wooden saucer tray (x=9..13, y=9..13)
    c.fill(9, 12, 13, 13, dw[3])
    c.hline(9, 12, 12, cha[3])
    # Crisp 3px teacup (x=10..12, y=9..12)
    c.set(10, 9, white[6])
    c.set(11, 9, midori[5])       # green tea surface visible in 3/4!
    c.set(12, 9, cw[3])
    c.set(10, 10, white[6])
    c.set(11, 10, white[5])
    c.set(12, 10, cw[2])
    c.set(10, 11, white[4])
    c.set(11, 11, cw[3])
    c.set(12, 11, cw[1])

    # Front cabinet face with twin sliding glass doors (y=17..27)
    c.vline(2, 17, 27, cha[5])
    c.vline(13, 17, 27, cha[4])
    c.vline(7, 17, 26, cha[5])
    c.vline(8, 17, 26, cha[2])
    c.hline(2, 13, 27, cha[4])
    c.hline(3, 8, 27, cha[5])

    # Glass panes interior (left x=3..6, right x=9..12, y=17..26)
    c.fill(3, 17, 6, 26, glass[0])
    c.fill(9, 17, 12, 26, glass[0])
    c.hline(3, 6, 21, cha[3])     # middle shelf inside glass
    c.hline(9, 12, 21, cha[3])

    # Upper shelf contents (y=18..20): white & celadon teacups
    c.fill(3, 19, 4, 20, white[5])
    c.set(3, 19, white[6])
    c.fill(5, 18, 6, 20, cw[4])
    c.set(5, 18, white[6])

    c.fill(9, 19, 10, 20, midori[5])
    c.set(9, 19, midori[6])
    c.fill(11, 19, 12, 20, white[4])
    c.set(11, 19, white[6])

    # Lower shelf contents (y=23..26): colorful tea canisters
    c.fill(3, 23, 4, 26, aka[4])
    c.vline(3, 23, 26, aka[5])
    c.hline(3, 4, 23, cha[7])

    c.fill(5, 24, 6, 26, midori[4])
    c.set(5, 24, midori[6])

    c.fill(9, 23, 10, 26, cha[6])
    c.set(9, 23, cha[7])

    c.fill(11, 24, 12, 26, blue[4])
    c.set(11, 24, white[5])

    # Diagonal glass sheen streaks
    c.set(3, 18, glass[5])
    c.set(4, 17, glass[6])
    c.set(5, 23, glass[5])
    c.set(6, 22, glass[4])
    c.set(9, 18, glass[4])
    c.set(10, 17, glass[5])
    c.set(10, 25, glass[4])
    c.set(11, 24, glass[5])

    # Sturdy short cabinet legs + recessed kick shadow + grounded floor shadow
    c.fill(2, 28, 3, 29, cha[3])
    c.set(1, 28, cha[0])
    c.set(1, 29, ink[0])
    c.fill(12, 28, 13, 29, cha[2])
    c.set(14, 28, cha[0])
    c.set(14, 29, ink[0])
    c.fill(4, 28, 11, 29, ink[0])
    c.hline(2, 14, 30, ink[0])
    c.set(15, 29, ink[0])

    return c


def draw_tv_stand(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-tv-stand (16x32): Tall rolling steel AV stand with black flat-panel TV & lower deck."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    ink = R["ink"]
    white = R["white"]

    # Class B Upper Flat-Panel TV (x=1..14, y=2..12) — slim 1-2px top bezel!
    c.hline(2, 13, 2, kuro[4])
    c.hline(2, 7, 2, kuro[5])
    c.set(1, 2, kuro[1])
    c.set(14, 2, kuro[0])

    c.fill(1, 3, 14, 12, kuro[1])
    c.vline(1, 3, 12, kuro[2])
    c.vline(14, 3, 12, kuro[0])
    c.hline(2, 13, 12, kuro[2])
    c.set(7, 12, steel[5])
    c.set(8, 12, steel[4])
    c.set(12, 12, R["red"][4])    # standby LED

    # Dark glossy flat screen glass (x=2..13, y=4..11)
    c.fill(2, 4, 13, 11, glass[0])
    c.fill(2, 4, 7, 7, ink[1])
    for dx, dy in ((3, 10), (4, 9), (5, 8), (6, 7), (7, 6), (8, 5), (9, 4)):
        c.set(dx, dy, glass[3])
        if 4 <= dx <= 8:
            c.set(dx, dy - 1 if dy > 4 else dy, glass[4])
    c.set(5, 7, glass[5])
    c.set(6, 6, glass[5])
    for dx, dy in ((8, 10), (9, 9), (10, 8), (11, 7)):
        c.set(dx, dy, glass[2])

    # Twin steel mounting poles connecting TV to rolling cart (y=13..15)
    for y in range(13, 16):
        c.set(4, y, steel[5])
        c.set(5, y, kuro[1])
        c.set(10, y, steel[4])
        c.set(11, y, kuro[0])

    # Rolling steel AV cart lower body (x=2..13, y=16..29)
    # Deep 4px dark-painted steel 3/4 top shelf (y=16..19) + bright front lip (y=19)
    c.hline(3, 12, 16, kuro[0])
    c.set(2, 17, kuro[1])
    c.set(13, 17, kuro[0])
    c.fill(3, 17, 12, 18, kuro[3])
    c.hline(3, 8, 17, kuro[4])
    c.hline(2, 13, 19, steel[5])  # crisp metallic front edge of cart top
    c.set(2, 19, kuro[3])
    c.set(13, 19, kuro[1])

    # Open interior cavity of rolling cart (x=4..11, y=20..26) framed by tubular steel legs
    c.fill(4, 20, 11, 25, ink[0])
    for y in range(20, 28):
        c.set(2, y, steel[4])
        c.set(3, y, kuro[1])
        c.set(12, y, steel[3])
        c.set(13, y, kuro[0])

    # Compact silver/charcoal AV media box on upper rack (x=4..10, y=21..22)
    c.hline(4, 10, 21, steel[5])
    c.hline(4, 10, 22, kuro[2])
    c.set(5, 22, R["teal"][4])    # glowing green/cyan status LED
    c.hline(7, 9, 22, kuro[0])

    # Lower 3/4 steel shelf (y=26..27) + small white remote/cable box on left (x=5..7, y=24..25)
    c.hline(4, 11, 26, kuro[3])
    c.hline(3, 12, 27, steel[4])
    c.fill(5, 24, 7, 25, white[5])
    c.set(5, 24, white[6])
    c.set(7, 25, R["coolwhite"][2])

    # 4 distinct caster wheels + grounded floor contact shadow (y=28..30)
    c.hline(3, 13, 30, ink[0])
    c.hline(4, 11, 29, ink[0])
    # Rear casters tucked higher
    c.set(4, 28, steel[3])
    c.set(5, 28, kuro[1])
    c.set(10, 28, steel[2])
    c.set(11, 28, kuro[0])
    # Front-left caster wheel (bracket + wheel)
    c.set(2, 28, steel[5])
    c.set(3, 28, kuro[2])
    c.set(2, 29, kuro[4])
    c.set(3, 29, kuro[1])
    # Front-right caster wheel
    c.set(12, 28, steel[4])
    c.set(13, 28, kuro[1])
    c.set(12, 29, kuro[3])
    c.set(13, 29, kuro[0])

    return c


def draw_urinal(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-urinal (16x32): Wall-hung white porcelain urinal — silver flush pipe, arched shaded cavity."""
    c = Canvas(16, 32)
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    stone = R["stone"]
    ink = R["ink"]

    # Silver chrome flush valve & vertical pipe at top (y=3..9)
    c.set(7, 3, steel[5])
    c.set(8, 3, steel[3])
    c.set(6, 4, steel[6])
    c.set(7, 4, steel[5])
    c.set(8, 4, steel[4])
    c.set(9, 4, steel[2])
    c.set(6, 5, steel[3])
    c.set(7, 5, steel[6])
    c.set(8, 5, steel[2])
    c.set(9, 5, steel[1])
    for y in range(6, 9):
        c.set(7, y, steel[6])
        c.set(8, y, steel[2])
    c.hline(6, 9, 9, steel[4])
    c.set(7, 9, steel[6])

    # Sculpted curved 3/4 top hood of white porcelain urinal (y=9..13 — 5px curved dome!)
    c.set(5, 9, cw[1])
    c.set(10, 9, cw[1])
    c.hline(4, 11, 10, white[5])
    c.hline(5, 8, 10, white[6])
    c.set(4, 10, cw[1])
    c.set(11, 10, cw[0])

    c.hline(3, 12, 11, white[5])
    c.hline(4, 9, 11, white[6])
    c.set(3, 11, cw[1])
    c.set(12, 11, cw[0])

    c.hline(3, 12, 12, white[6])
    c.set(10, 12, white[5])
    c.set(11, 12, white[4])
    c.set(3, 12, cw[1])
    c.set(12, 12, cw[0])

    # Arched hood overhang & organic curved inner shadow (y=13..15)
    c.set(3, 13, cw[1])
    c.set(4, 13, white[6])
    c.set(5, 13, white[5])
    c.hline(6, 9, 13, cw[1])      # arched inner shadow apex
    c.set(10, 13, white[4])
    c.set(11, 13, white[4])
    c.set(12, 13, cw[0])

    c.set(3, 14, cw[1])
    c.set(4, 14, white[6])
    c.set(5, 14, cw[2])
    c.hline(6, 9, 14, cw[0])      # deep shadow under porcelain hood arch
    c.set(10, 14, cw[1])
    c.set(11, 14, white[4])
    c.set(12, 14, cw[0])

    # Elongated porcelain body wings + curved inner recess (y=15..22)
    for y in range(15, 23):
        c.set(3, y, cw[1])
        c.set(4, y, white[6] if y < 21 else white[5])
        c.set(11, y, white[4] if y < 20 else cw[3])
        c.set(12, y, cw[0])

        if y == 15:
            c.set(5, y, cw[1])
            c.hline(6, 9, y, cw[1])
            c.set(10, y, cw[0])
        elif y <= 19:
            c.hline(5, 10, y, cw[2])
            c.set(6, y, cw[3])
            c.set(7, y, cw[3])
            c.set(10, y, cw[1])
        else:
            c.hline(5, 10, y, cw[3])
            c.set(5, y, cw[2])
            c.set(6, y, white[4])

    # Ceramic drain strainer inside lower basin
    c.set(7, 21, steel[2])
    c.set(8, 21, steel[1])
    c.set(7, 22, steel[1])
    c.set(8, 22, cw[2])

    # Protruding 3/4 lower catch-basin lip & rounded bowl underside (y=23..26)
    c.set(3, 23, cw[1])
    c.hline(4, 9, 23, white[6])
    c.set(10, 23, white[5])
    c.set(11, 23, white[4])
    c.set(12, 23, cw[0])

    c.set(4, 24, cw[1])
    c.hline(5, 10, 24, white[4])
    c.set(6, 24, white[5])
    c.set(11, 24, cw[0])

    c.set(5, 25, cw[1])
    c.hline(6, 9, 25, cw[3])
    c.set(10, 25, cw[0])

    c.hline(6, 9, 26, cw[1])
    c.set(7, 26, cw[2])

    # Lower drain trap collar & base pedestal pad (y=27..30)
    c.set(7, 27, steel[5])
    c.set(8, 27, steel[2])
    c.set(6, 28, stone[3])
    c.set(7, 28, stone[5])
    c.set(8, 28, stone[3])
    c.set(9, 28, stone[1])
    c.hline(5, 10, 29, stone[1])
    c.hline(6, 8, 29, stone[3])
    c.hline(5, 11, 30, ink[0])

    return c


def draw_nurse_bed(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-nurse-bed (16x48): Infirmary single bed — white steel pipe headboard, white pillow/sheet, sky-blue blanket."""
    c = Canvas(16, 48)
    white = R["white"]
    cw = R["coolwhite"]
    blue = R["blue"]
    kuro = R["kuro"]
    ink = R["ink"]

    # North curved white tubular steel pipe headboard (x=1..14, y=2..10) — clean open vertical bars, no AC grille!
    c.hline(3, 12, 2, cw[1])
    c.set(2, 3, cw[1])
    c.hline(3, 10, 3, white[6])   # gleaming white curved top tube
    c.hline(11, 12, 3, white[4])
    c.set(13, 3, cw[0])

    for y in range(4, 11):
        c.set(1, y, cw[1])
        c.set(2, y, white[6])
        c.set(13, y, white[4])
        c.set(14, y, cw[0])

    # Clean airy tubular hospital headboard interior: 3 slender vertical white spindles (x=5, 8, 10)
    c.hline(3, 12, 4, cw[2])      # top tube underside shading
    c.fill(3, 5, 12, 7, ink[0])   # open wall gap behind pipe frame
    c.hline(3, 12, 8, white[5])   # lower horizontal pipe rail above mattress
    for sx in (5, 8, 10):
        for sy in (5, 6, 7):
            c.set(sx, sy, white[5] if sy < 7 else cw[3])

    # Mattress & white top sheet head area (x=1..14, y=9..20)
    c.vline(1, 9, 39, cw[1])
    c.vline(14, 9, 39, ink[0])
    c.fill(2, 9, 13, 19, white[4])
    c.hline(2, 13, 9, cw[3])

    # Plump white hospital pillow (x=3..12, y=10..16)
    c.hline(4, 11, 10, white[6])
    c.fill(3, 11, 12, 14, white[5])
    c.fill(3, 11, 8, 13, white[6])
    c.vline(12, 11, 14, cw[4])
    c.hline(6, 9, 13, cw[3])
    c.set(5, 12, white[5])
    c.hline(4, 11, 15, cw[3])
    c.hline(3, 12, 16, cw[2])

    # Crisp folded-back white top sheet cuff (y=18..20)
    c.hline(2, 13, 18, cw[3])
    c.hline(2, 11, 19, white[6])
    c.hline(12, 13, 19, white[5])
    c.hline(2, 10, 20, white[5])
    c.hline(11, 13, 20, cw[4])

    # Sky-blue infirmary blanket (x=2..13, y=21..37)
    c.hline(2, 13, 21, blue[3])
    c.fill(2, 22, 13, 37, blue[4])
    c.vline(2, 22, 36, blue[5])
    c.fill(3, 22, 8, 25, blue[5])
    c.vline(12, 22, 37, blue[3])
    c.vline(13, 21, 37, blue[2])

    # Soft horizontal fabric fold creases across blanket
    c.hline(3, 12, 27, blue[3])
    c.hline(3, 10, 28, blue[5])
    c.hline(3, 12, 33, blue[3])
    c.hline(3, 9, 34, blue[5])
    c.hline(2, 13, 37, blue[2])

    # South curved white tubular steel footboard (x=1..14, y=36..41)
    c.hline(3, 12, 36, cw[1])
    c.set(2, 37, cw[2])
    c.hline(3, 10, 37, white[6])
    c.hline(11, 12, 37, white[4])
    c.set(13, 37, cw[1])

    for y in (38, 39):
        c.set(1, y, cw[1])
        c.set(2, y, white[6])
        c.set(13, y, white[4])
        c.set(14, y, ink[0])
    # Open pipe footboard gap showing blue blanket foot behind 3 vertical white spindles
    c.fill(3, 38, 12, 39, blue[2])
    c.hline(3, 12, 38, blue[1])
    for sx in (5, 8, 10):
        c.set(sx, 38, cw[3])
        c.set(sx, 39, white[5])

    # White steel lower bed frame rail (y=40..41)
    c.set(1, 40, cw[1])
    c.hline(2, 11, 40, white[5])
    c.hline(12, 13, 40, cw[3])
    c.set(14, 40, ink[0])
    c.hline(1, 14, 41, cw[0])
    c.hline(2, 12, 41, cw[2])

    # Open under-bed clearance + white tubular legs & medical casters (y=42..46)
    c.hline(2, 14, 45, ink[0])
    c.hline(2, 14, 46, ink[0])

    for y in range(42, 45):
        c.set(1, y, cw[1])
        c.set(2, y, white[6] if y < 44 else kuro[3])
        c.set(3, y, cw[2] if y < 44 else kuro[1])
    c.set(2, 45, kuro[2])
    c.set(3, 45, kuro[0])

    for y in range(42, 45):
        c.set(12, y, cw[3] if y < 44 else kuro[2])
        c.set(13, y, white[4] if y < 44 else kuro[1])
        c.set(14, y, ink[0])
    c.set(12, 45, kuro[1])
    c.set(13, 45, kuro[0])

    return c


def draw_staff_desk(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-staff-desk (32x16): Gray steel teacher's desk (2 tiles) — green mat, papers/bookstand left, small monitor right."""
    c = Canvas(32, 16)
    concrete = R["concrete"]
    steel = R["steel"]
    white = R["white"]
    cw = R["coolwhite"]
    midori = R["midori"]
    kuro = R["kuro"]
    glass = R["glass"]
    ink = R["ink"]

    # 3/4 Cool mid-gray steel desktop plane (x=1..30, y=3..8 — 6px deep!)
    # Mid-gray tone makes both the white exam paper stack and pale-green mat pop crisply!
    c.hline(1, 30, 3, steel[1])
    c.fill(2, 4, 29, 7, concrete[4])
    c.fill(2, 4, 15, 5, concrete[5])  # upper-left sheen on gray steel top
    c.vline(1, 4, 8, steel[1])
    c.vline(30, 4, 8, steel[0])

    # Crisp 1px bright front desktop bevel (y=8) + 1px overhang shadow (y=9)
    c.hline(2, 21, 8, concrete[6])
    c.hline(22, 29, 8, concrete[5])
    c.hline(1, 30, 9, steel[0])

    # Center prop: Pale-green teacher's desk mat (x=12..20, y=4..7)
    c.fill(12, 4, 20, 7, midori[5])
    c.hline(12, 18, 4, midori[6])
    c.hline(12, 20, 7, midori[3])
    # Tiny white memo pad & pen on the green mat
    c.set(14, 5, white[6])
    c.set(15, 5, white[5])
    c.set(14, 6, white[5])
    c.set(15, 6, cw[3])
    c.set(18, 5, kuro[1])
    c.set(19, 6, kuro[2])

    # Left props: Metal bookend + upright binders/registers (y=0..6) & crisp white exam paper stack (x=8..10)
    c.vline(2, 2, 6, steel[2])
    c.vline(3, 2, 6, steel[5])    # steel L-bookend
    # Navy binder (x=4, y=1..6)
    c.vline(4, 1, 6, R["navy"][3])
    c.set(4, 1, R["navy"][5])
    c.set(4, 3, white[5])
    # Red class register (x=5..6, y=0..6)
    c.vline(5, 0, 6, R["red"][4])
    c.vline(6, 0, 6, R["red"][2])
    c.set(5, 0, R["red"][5])
    c.set(5, 2, white[6])
    # Teal folder (x=7, y=1..6)
    c.vline(7, 1, 6, R["teal"][4])
    c.set(7, 1, R["teal"][5])
    # Neat stack of bright white test papers (x=8..10, y=4..7) — clear separation against concrete[4]!
    c.fill(8, 4, 10, 6, white[6])
    c.set(10, 5, white[5])
    c.set(10, 6, white[5])
    c.hline(8, 10, 7, cw[2])
    c.set(11, 7, concrete[2])     # tiny cast shadow on desktop

    # Right prop: Compact LCD office monitor (x=22..28, y=0..7 — Class B slim 1px bezel!)
    c.hline(23, 27, 0, kuro[3])
    c.set(22, 0, kuro[1])
    c.set(28, 0, kuro[0])
    c.fill(22, 1, 28, 5, kuro[1])
    c.vline(28, 1, 5, kuro[0])
    c.fill(23, 1, 27, 4, glass[1])
    c.set(23, 3, glass[3])
    c.set(24, 2, glass[5])
    c.set(25, 1, glass[4])
    c.set(26, 3, glass[2])
    c.set(27, 5, R["green"][4])
    c.set(25, 6, kuro[2])
    c.hline(24, 26, 7, kuro[2])
    c.set(21, 6, kuro[1])         # mouse beside mat

    # Front steel desk body: Twin drawer pedestals + recessed center knee-well (y=10..15)
    c.vline(1, 10, 14, steel[1])
    c.vline(10, 10, 14, steel[0])
    c.fill(2, 10, 9, 14, steel[4])
    c.hline(2, 9, 12, steel[1])
    c.hline(2, 9, 14, steel[2])
    c.set(5, 10, steel[6])
    c.set(6, 10, steel[5])
    c.set(5, 13, steel[6])
    c.set(6, 13, steel[5])

    # Center recessed knee-well modesty panel (x=11..20, y=10..12) + open knee clearance below!
    c.fill(11, 10, 20, 12, steel[1])
    c.hline(11, 20, 10, kuro[0])
    c.hline(11, 20, 13, ink[0])

    # Right drawer pedestal (x=21..30, y=10..14)
    c.vline(21, 10, 14, steel[1])
    c.vline(30, 10, 14, steel[0])
    c.fill(22, 10, 29, 14, steel[3])
    c.hline(22, 29, 11, steel[1])
    c.hline(22, 29, 14, steel[1])
    c.set(25, 10, steel[5])
    c.set(26, 10, steel[5])
    c.set(28, 10, kuro[0])
    c.set(25, 12, steel[6])
    c.set(26, 12, steel[5])

    c.hline(2, 10, 15, ink[0])
    c.hline(21, 30, 15, ink[0])
    c.set(31, 14, ink[0])
    c.set(31, 15, ink[0])

    return c


def draw_book_island(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-sc-book-island (32x32): Library 1.2m low double-sided wooden island bookcase (2x2)."""
    c = Canvas(32, 32)
    cha = R["cha"]
    dw = R["darkwood"]
    white = R["white"]
    kinari = R["kinari"]
    aka = R["aka"]
    blue = R["blue"]
    navy = R["navy"]
    midori = R["midori"]
    teal = R["teal"]
    steel = R["steel"]
    ink = R["ink"]

    # 1.2m waist-high island shelf body (x=1..30, y=7..29) + featured books on top (y=2..9)
    # Deep 7px 3/4 wooden top board (x=1..30, y=7..13)
    c.hline(2, 29, 7, cha[1])
    c.set(1, 8, cha[1])
    c.set(30, 8, cha[0])
    c.fill(2, 8, 29, 12, cha[5])
    c.fill(2, 8, 16, 9, cha[6])
    c.hline(18, 26, 9, cha[6])
    c.hline(3, 14, 11, cha[6])
    c.hline(17, 28, 11, cha[5])
    # Center longitudinal join seam hinting at double-sided back-to-back island structure
    c.hline(2, 29, 10, cha[4])
    c.set(13, 10, cha[3])
    c.set(20, 10, cha[3])

    # Crisp 1px bright front bevel of wooden top (y=13) + 1px overhang shadow (y=14)
    c.vline(1, 9, 28, cha[0])
    c.vline(30, 9, 28, cha[0])
    c.hline(2, 20, 13, cha[7])
    c.hline(21, 29, 13, cha[6])
    c.hline(2, 29, 14, cha[1])

    # Top display Prop 1 (left, x=4..11, y=2..9): Propped featured library book with material-colored outline!
    c.hline(5, 9, 2, aka[1])
    c.vline(4, 3, 8, aka[1])
    c.fill(5, 3, 9, 8, aka[4])
    c.vline(5, 3, 8, aka[5])
    c.hline(5, 8, 3, aka[5])
    c.vline(9, 3, 8, aka[2])
    c.vline(10, 3, 8, white[5])   # 3/4 page block thickness
    c.vline(11, 4, 8, cha[2])     # right outline of page block
    c.fill(6, 5, 8, 6, cha[7])    # cover emblem
    c.set(7, 5, white[6])
    c.hline(5, 10, 9, steel[4])   # wire display stand lip
    c.set(11, 9, cha[3])

    # Top display Prop 2 (right, x=21..28, y=4..9): Pair of flat-stacked reference books with crisp outlines
    c.hline(23, 26, 4, midori[1])
    c.set(22, 5, midori[1])
    c.set(27, 5, midori[1])
    c.fill(23, 5, 26, 6, midori[5])
    c.hline(23, 25, 5, midori[6])
    c.hline(23, 26, 7, white[6])
    c.set(22, 6, navy[1])
    c.set(21, 7, navy[1])
    c.set(28, 7, navy[0])
    c.fill(22, 7, 27, 8, navy[4])
    c.hline(23, 26, 7, white[5])  # top book's page block resting on navy book
    c.set(22, 7, navy[5])
    c.hline(22, 26, 9, white[5])  # bottom book's front page block
    c.set(27, 9, navy[2])
    c.set(28, 8, navy[0])
    c.set(28, 9, cha[3])

    # Wooden bookcase structural frame (y=15..28)
    c.vline(2, 15, 28, cha[5])
    c.vline(29, 15, 28, cha[4])
    c.vline(15, 15, 27, cha[5])
    c.vline(16, 15, 27, cha[3])

    # Dark recessed interior cavities for upper (y=15..20) & lower (y=22..27) bays
    c.fill(3, 15, 14, 20, dw[0])
    c.fill(17, 15, 28, 20, dw[0])
    c.fill(3, 22, 14, 27, dw[0])
    c.fill(17, 22, 28, 27, dw[0])

    # Middle horizontal wooden shelf board (y=21)
    c.hline(3, 14, 21, cha[6])
    c.hline(17, 28, 21, cha[5])
    c.hline(17, 21, 21, cha[6])

    def spine(x: int, w: int, y_top: int, y_bot: int, ramp: list[tuple[int, int, int, int]], band_y: int | None = None) -> None:
        c.vline(x, y_top, y_bot, ramp[4])
        c.set(x, y_top, ramp[5])
        if w >= 2:
            c.vline(x + 1, y_top, y_bot, ramp[3] if w == 3 else ramp[2])
            c.set(x + 1, y_top, ramp[4])
        if w == 3:
            c.vline(x + 2, y_top, y_bot, ramp[2])
        if band_y is not None:
            c.set(x, band_y, white[5])
            if w >= 2:
                c.set(x + 1, band_y, kinari[3])

    # Upper-left bay books (x=3..14, y=16..20)
    spine(3, 2, 16, 20, blue, 17)
    spine(5, 2, 17, 20, kinari, 18)
    spine(7, 2, 16, 20, aka, 17)
    spine(9, 2, 16, 20, midori, 18)
    # Leaning book at x=11..13
    c.set(11, 17, cha[7])
    c.set(11, 18, cha[6])
    c.set(12, 18, cha[5])
    c.set(12, 19, cha[6])
    c.set(13, 19, cha[5])
    c.set(13, 20, cha[4])
    c.set(12, 20, cha[4])

    # Upper-right bay books (x=17..28, y=16..20)
    spine(17, 2, 16, 20, navy, 17)
    spine(19, 3, 16, 20, cha, 18)
    spine(22, 2, 17, 20, teal, 18)
    spine(24, 2, 16, 20, aka, 17)
    spine(26, 2, 16, 20, blue, 18)

    # Lower-left bay taller reference volumes (x=3..14, y=23..27)
    spine(3, 3, 23, 27, navy, 24)
    spine(6, 2, 23, 27, kinari, 25)
    spine(8, 2, 24, 27, midori, 25)
    spine(10, 3, 23, 27, aka, 24)
    spine(13, 2, 23, 27, cha, 25)

    # Lower-right bay volumes + steel bookend (x=17..28, y=23..27)
    spine(17, 2, 23, 27, teal, 24)
    spine(19, 3, 23, 27, blue, 24)
    spine(22, 2, 24, 27, aka, 25)
    spine(24, 2, 23, 27, kinari, 24)
    c.vline(26, 24, 27, steel[4])
    c.set(27, 27, steel[3])

    # Bottom wooden shelf rail (y=28) + sturdy island plinth feet (y=29) + floor shadow (y=30)
    c.hline(2, 20, 28, cha[5])
    c.hline(21, 29, 28, cha[4])

    c.hline(2, 30, 29, ink[0])
    c.hline(2, 30, 30, ink[0])
    c.vline(31, 28, 30, ink[0])

    c.fill(2, 29, 5, 29, cha[3])
    c.set(1, 29, cha[0])
    c.fill(14, 29, 17, 29, cha[3])
    c.fill(26, 29, 29, 29, cha[2])
    c.set(30, 29, cha[0])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_palette()

    builders = {
        "mc-in-sc-key-box": draw_key_box,
        "mc-in-sc-music-stand": draw_music_stand,
        "mc-in-sc-scale": draw_scale,
        "mc-in-sc-sink": draw_sink,
        "mc-in-sc-tea-shelf": draw_tea_shelf,
        "mc-in-sc-tv-stand": draw_tv_stand,
        "mc-in-sc-urinal": draw_urinal,
        "mc-in-sc-nurse-bed": draw_nurse_bed,
        "mc-in-sc-staff-desk": draw_staff_desk,
        "mc-in-sc-book-island": draw_book_island,
    }

    for item_id, fn in builders.items():
        canvas = fn(R)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
