#!/usr/bin/env python3
"""Gold-standard Carbon Medium pixel-art generator for Micro-Batch jp_city-b22 (10 items).

Every sprite is authored with dedicated pixel-level craftsmanship in 3/4 orthographic
perspective (top-left light -> bottom-right shadow volume), strictly locked to
harness/object-gen-v2/palettes/fable-city.json with binary alpha and zero pure black.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b22_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-in-wh-panel-board (16x32) — 분전반(문 열림)
# ---------------------------------------------------------------------------
def draw_panel_board() -> Path:
    c = Canvas(16, 32)
    st = R["steel"]
    ku = R["kuro"]
    ink = R["ink"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    cw = R["coolwhite"]
    bl = R["blue"]
    ch = R["cha"]
    md = R["midori"]

    # Upper wall conduits feeding into top of distribution cabinet
    for cx in (4, 8):
        c.vline(cx, 0, 2, ku[0])
        c.vline(cx + 1, 0, 2, st[5])
        c.vline(cx + 2, 0, 2, st[2])

    # 3/4 Cabinet Top Face (y=2..7 -> 6px parallel top plane)
    c.hline(2, 11, 2, ku[0])
    c.rect(1, 3, 12, 27, ku[0])
    # Top plane fill (x=2..11, y=3..6)
    c.rect(2, 3, 11, 6, st[4])
    c.rect(2, 3, 8, 5, st[5])
    c.hline(2, 7, 3, st[6])
    c.vline(2, 3, 5, st[6])
    # Top conduit collar nuts & grime speck
    c.set(5, 4, st[2])
    c.set(9, 4, st[2])
    c.set(10, 5, st[3])
    # Front lip (y=6) + eave overhang shadow (y=7)
    c.hline(2, 8, 6, st[6])
    c.hline(9, 11, 6, st[5])
    c.hline(2, 11, 7, st[1])

    # Cabinet left/right outer frame & header bar
    c.vline(2, 8, 26, st[4])
    c.vline(2, 8, 17, st[5])
    c.rect(3, 8, 10, 10, st[2])
    c.hline(3, 10, 8, st[1])

    # Single glowing red pilot lamp + two unlit lamps on header
    c.set(3, 9, rd[2])
    c.set(4, 9, rd[5])
    c.set(5, 9, rd[3])
    c.set(4, 8, rd[2])
    c.set(4, 10, rd[3])
    c.set(7, 9, md[1])  # dead dark green lamp
    c.set(9, 9, st[0])  # dead dark lamp

    # Deep recessed breaker interior (x=3..10, y=11..23)
    c.rect(3, 11, 10, 23, ku[0])
    c.vline(3, 12, 22, bl[2])   # blue trunk wire on left side
    c.set(3, 15, og[3])         # copper/orange wire tie
    c.set(3, 19, rd[3])

    # Main upper breaker bar (y=12..13)
    c.rect(4, 12, 9, 13, st[3])
    c.set(4, 12, og[4])         # main orange breaker toggle
    c.set(5, 12, og[3])
    c.set(6, 12, ku[1])
    c.set(8, 12, cw[3])

    # Breaker Row 1 (y=15..17)
    for bx, col in ((4, cw[4]), (5, st[4]), (6, cw[3]), (7, st[3]), (8, cw[4]), (9, st[4])):
        c.set(bx, 15, col)
        c.set(bx, 16, ku[1])
        c.set(bx, 17, st[2])
    # One tripped breaker switch in red/orange
    c.set(7, 16, st[4])
    c.set(7, 17, rd[3])

    # Breaker Row 2 (y=19..21)
    for bx, col in ((4, st[4]), (5, cw[4]), (6, st[3]), (7, cw[3]), (8, st[4]), (9, cw[2])):
        c.set(bx, 19, col)
        c.set(bx, 20, ku[1])
        c.set(bx, 21, st[2])
    # Brass neutral busbar screws at y=22
    for bx in (5, 7, 9):
        c.set(bx, 22, yl[3])

    # Lower cabinet apron with yellow-dark diagonal hazard stripe (no text!)
    for x in range(3, 11):
        for y in (24, 25):
            stripe = ((x + y) % 3)
            if stripe == 0:
                c.set(x, y, ku[1])
            elif stripe == 1:
                c.set(x, y, yl[4])
            else:
                c.set(x, y, yl[3])
    c.hline(2, 10, 26, st[2])

    # Half-open cabinet door swinging forward-right in 3/4 angle (x=10..15, y=6..28)
    # Hinge spine at x=10..11, free edge projecting south-east to x=14 (outline x=15)
    c.set(11, 6, ku[0])
    c.hline(12, 14, 7, ku[0])
    # Visible 3/4 top edge thickness of swung-open door
    c.set(11, 7, st[5])
    c.set(12, 8, st[6])
    c.set(13, 8, st[5])
    c.set(14, 8, st[4])
    c.vline(15, 8, 28, ku[0])
    c.hline(11, 14, 28, ku[0])

    # Open door front/angled steel panel (x=11..14, y=9..27)
    for y in range(9, 28):
        c.set(11, y, st[2])
        c.set(12, y, st[4])
        c.set(13, y, st[3])
        c.set(14, y, st[2])
    # Door inner bevel highlight & rust/grime
    c.vline(12, 9, 15, st[5])
    c.set(14, 25, ch[2])
    c.set(13, 26, ch[3])
    c.set(14, 26, ch[2])
    # Yellow-dark hazard warning band across swung door (y=12..13, no text)
    c.set(12, 12, yl[4])
    c.set(13, 12, ku[1])
    c.set(14, 12, yl[3])
    c.set(12, 13, ku[1])
    c.set(13, 13, yl[3])
    c.set(14, 13, ku[1])
    # Chrome vertical swing handle on door
    c.vline(13, 17, 20, st[6])
    c.vline(14, 18, 20, ku[1])

    # Lower cable conduits & grounded wall shadow (y=28..31)
    c.rect(4, 28, 9, 30, ku[0])
    c.vline(5, 28, 30, st[3])
    c.vline(6, 28, 30, st[1])
    c.vline(8, 28, 30, st[3])
    c.hline(10, 14, 29, ink[0])
    c.hline(5, 13, 31, ink[0])

    return c.save("jp-in-wh-panel-board")


# ---------------------------------------------------------------------------
# 2. jp-in-wh-catwalk-ladder (16x48) — 중이층 사다리
# ---------------------------------------------------------------------------
def draw_catwalk_ladder() -> Path:
    c = Canvas(16, 48)
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    ku = R["kuro"]
    ink = R["ink"]
    asph = R["asphalt"]

    # Top dark mezzanine hatch opening ("꼭대기는 어둠", y=0..8)
    c.rect(2, 0, 13, 8, ku[0])
    c.rect(3, 1, 12, 5, ku[0])
    c.hline(3, 12, 6, ku[1])
    c.hline(3, 12, 7, asph[1])
    # Heavy steel mezzanine floor trim flanking the hatch
    c.rect(1, 1, 3, 7, ku[0])
    c.rect(12, 1, 14, 7, ku[0])
    c.vline(2, 2, 6, st[4])
    c.set(2, 2, st[5])
    c.vline(13, 2, 6, st[2])
    c.set(13, 2, st[4])

    # Wall standoff brackets behind ladder rails (y=12, 26, 39)
    for by in (12, 26, 39):
        c.rect(2, by, 5, by + 2, ku[0])
        c.rect(10, by, 13, by + 2, ku[0])
        c.hline(3, 4, by + 1, st[3])
        c.hline(11, 12, by + 1, st[2])
        c.set(3, by + 3, ink[0])
        c.set(12, by + 3, ink[0])

    # Recessed vertical yellow steel ladder rails (x=4..5 and x=10..11, y=2..45)
    for y in range(2, 46):
        in_top_dark = y < 6
        in_cage = 6 <= y <= 24
        c.set(3, y, ku[0])
        c.set(12, y, ku[0])
        if in_top_dark:
            c.set(4, y, yl[1])
            c.set(5, y, yl[0])
            c.set(10, y, yl[1])
            c.set(11, y, yl[0])
        elif in_cage:
            c.set(4, y, yl[3])
            c.set(5, y, yl[1])
            c.set(6, y, ku[0])
            c.set(9, y, ku[0])
            c.set(10, y, yl[2])
            c.set(11, y, yl[0])
        else:
            c.set(4, y, yl[4] if y % 5 != 0 else yl[5])
            c.set(5, y, yl[2])
            c.set(6, y, ku[0])
            c.set(9, y, ku[0])
            c.set(10, y, yl[3])
            c.set(11, y, yl[1])

    # Horizontal rungs every 4px (y=5..41)
    for ry in range(5, 43, 4):
        c.hline(5, 10, ry - 1, ku[0])
        if ry < 8:
            c.hline(6, 9, ry, yl[1])
        elif ry <= 24:
            c.hline(6, 9, ry, yl[2])
            c.set(7, ry, st[4])
            c.set(8, ry, st[3])
        else:
            c.hline(6, 9, ry, yl[4])
            c.set(7, ry, st[5])  # scuffed metal boot wear in center
            c.set(8, ry, st[4])
        c.hline(6, 9, ry + 1, ku[0])

    # Upper 3/4 Rounded Safety Cage ("위쪽 등받이 안전 울(둥근 테)", y=4..26)
    # Vertical safety cage flat-bars wrapping in front (x=2, x=8, x=13)
    for y in range(6, 25):
        c.set(1, y, ku[0])
        c.set(2, y, yl[4])
        c.set(3, y, ku[0])
        c.set(12, y, ku[0])
        c.set(13, y, yl[2])
        c.set(14, y, ku[0])
    # Center front cage bar (x=7..8) layered over rungs with dark edge
    for y in range(7, 26):
        c.set(7, y, yl[4] if y < 18 else yl[5])
        c.set(8, y, yl[2])

    # 4 curved 3/4 elliptical hoops bowing southward (+3px in front center)
    for y0 in (4, 10, 16, 22):
        # Back attachments at rails (x=3..4 and x=11..12, y=y0..y0+1)
        c.set(3, y0, yl[3])
        c.set(12, y0, yl[1])
        # Side flare (x=2, 13 at y0+1..y0+2)
        c.set(1, y0 + 1, ku[0])
        c.set(2, y0 + 1, yl[5])
        c.set(2, y0 + 2, yl[3])
        c.set(13, y0 + 1, yl[3])
        c.set(13, y0 + 2, yl[1])
        c.set(14, y0 + 1, ku[0])
        # Front curved hoop arc (x=3..12 at y0+2..y0+3)
        c.set(3, y0 + 2, yl[5])
        c.set(4, y0 + 2, yl[5])
        c.set(11, y0 + 2, yl[3])
        c.set(12, y0 + 2, yl[2])
        c.hline(3, 4, y0 + 3, yl[2])
        c.hline(11, 12, y0 + 3, yl[1])
        c.hline(5, 10, y0 + 2, ku[0])
        for x in range(5, 11):
            top_col = yl[5] if x <= 7 else (yl[4] if x <= 9 else yl[3])
            bot_col = yl[2] if x <= 7 else yl[1]
            c.set(x, y0 + 3, top_col)
            c.set(x, y0 + 4, bot_col)
        c.hline(5, 10, y0 + 5, ku[0])

    # Slight rust/chip weathering on lower rails
    c.set(4, 35, og[2])
    c.set(10, 38, og[2])
    c.set(5, 42, og[1])

    # Bolted steel floor footplates at bottom (y=44..47)
    c.rect(2, 44, 6, 46, ku[0])
    c.rect(9, 44, 13, 46, ku[0])
    c.hline(3, 5, 45, st[4])
    c.set(3, 45, st[5])
    c.hline(10, 12, 45, st[3])
    c.set(12, 45, st[2])
    c.hline(4, 7, 47, ink[0])
    c.hline(10, 14, 47, ink[0])

    return c.save("jp-in-wh-catwalk-ladder")


# ---------------------------------------------------------------------------
# 3. jp-in-wh-forklift (16x48) — 지게차(멈춤, 포크 남쪽)
# ---------------------------------------------------------------------------
def draw_forklift() -> Path:
    c = Canvas(16, 48)
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    ku = R["kuro"]
    ink = R["ink"]
    cw = R["coolwhite"]

    # 1) Chunky Yellow Rear Counterweight Hood (north end, y=2..10, x=2..13)
    c.hline(4, 11, 2, ku[0])
    c.rect(2, 3, 13, 10, ku[0])
    c.hline(4, 11, 3, yl[5])
    c.rect(3, 4, 12, 9, yl[4])
    c.rect(9, 4, 12, 9, yl[3])
    c.vline(3, 4, 8, yl[5])
    c.vline(12, 4, 9, og[3])
    # Recessed dark counterweight radiator grille & exhaust stack
    c.hline(5, 10, 5, yl[2])
    c.hline(5, 10, 6, ku[1])
    c.set(11, 2, ku[1])
    c.set(11, 3, st[4])

    # Rear rubber tires peeking at x=1 and x=14 (y=6..11)
    c.rect(1, 6, 1, 11, ku[0])
    c.vline(1, 7, 10, ku[2])
    c.rect(14, 6, 14, 11, ku[0])
    c.vline(14, 7, 10, ku[1])

    # 2) Overhead Safety Guard Steel Roof Grid ("위 쇠 지붕(안전 가드) 격자", y=8..18, x=2..13)
    c.rect(2, 8, 13, 18, ku[0])
    # Yellow lower chassis rails peeking outside roof posts at x=2, 13
    c.vline(2, 9, 25, ku[0])
    c.vline(13, 9, 25, ku[0])
    # Outer steel guard frame (10px parallel 3/4 top face)
    c.hline(3, 12, 8, st[5])
    c.hline(9, 12, 8, st[4])
    c.vline(3, 8, 17, st[5])
    c.vline(12, 8, 17, st[3])
    c.hline(3, 12, 17, st[5])
    c.hline(9, 12, 17, st[4])
    # Slotted longitudinal roof grille bars (x=5, 7, 9, 10) + dark cab slots between
    c.rect(4, 9, 11, 16, ku[0])
    for gx, col in ((5, st[4]), (7, st[4]), (9, st[3]), (11, ku[3])):
        c.vline(gx, 9, 16, col)
    c.hline(4, 11, 12, st[3])
    # Amber warning beacon on rear-right roof corner
    c.set(11, 7, og[5])
    c.set(12, 7, og[4])
    c.set(11, 8, rd[3])

    # 3) Open Cab: Yellow Side Body Panels + Black Seat & Steering Wheel (y=18..26)
    c.rect(2, 18, 13, 26, ku[0])
    # Vibrant yellow side body skirts framing the cab (x=2..3 and x=12..13)
    c.vline(2, 18, 25, ku[0])
    c.vline(3, 18, 25, yl[4])
    c.set(3, 19, yl[5])
    c.set(3, 20, yl[5])
    c.vline(12, 18, 25, yl[3])
    c.vline(13, 18, 25, ku[0])
    # Deep cab floorwell (x=4..11, y=18..25)
    c.rect(4, 18, 11, 25, ink[0])
    # Black contoured driver's seat ("그 아래 검은 좌석", x=5..10, y=18..22)
    c.hline(5, 10, 18, ku[4])
    c.rect(5, 19, 10, 21, ku[2])
    c.vline(5, 19, 21, ku[3])
    c.hline(5, 10, 22, ku[1])
    # Round black steering wheel & levers ("과 핸들", x=5..9, y=22..25)
    c.hline(6, 8, 22, ku[5])
    c.set(5, 23, ku[4])
    c.set(7, 23, st[4])  # steering hub
    c.set(9, 23, ku[3])
    c.hline(6, 8, 24, ku[4])
    c.set(10, 23, rd[4])  # red hydraulic lift knob
    c.set(10, 24, ku[3])

    # 4) Vibrant Yellow Front Cowl, Fenders & Chunky Front Drive Tires (y=25..34)
    # Chunky black rubber front drive wheels (x=1..2 and x=13..14, y=27..34)
    c.rect(1, 27, 2, 34, ku[0])
    c.vline(1, 28, 33, ku[2])
    c.set(1, 29, ku[3])
    c.set(1, 31, ku[3])
    c.rect(13, 27, 14, 34, ku[0])
    c.vline(14, 28, 33, ku[1])
    c.set(14, 30, ku[2])

    # Wide yellow front body & wheel arches (x=2..13, y=25..34)
    c.rect(2, 25, 13, 34, ku[0])
    c.rect(3, 25, 12, 33, yl[4])
    c.rect(3, 25, 7, 30, yl[5])
    c.rect(9, 26, 12, 33, yl[3])
    c.vline(12, 26, 33, og[3])
    # Front work headlights on yellow fenders at (3, 26) and (12, 26)
    c.set(3, 26, cw[5])
    c.set(12, 26, cw[4])
    # Diagonal black-yellow industrial stripe on front lower skirt (y=33)
    for hx in range(3, 13):
        c.set(hx, 33, ku[1] if hx % 2 == 0 else yl[3])

    # 5) Front Dual-Column Mast ("앞쪽 두 기둥 마스트", x=4..5 and x=10..11, y=27..39)
    # Mounted cleanly at the front axle so the yellow body & cab remain richly visible!
    c.hline(4, 11, 27, ku[0])
    c.hline(4, 11, 28, st[4])  # upper mast tie bar
    for my in range(28, 40):
        # Left mast column
        c.set(4, my, st[5] if my < 36 else st[4])
        c.set(5, my, ku[2])
        # Right mast column
        c.set(10, my, st[4] if my < 36 else st[3])
        c.set(11, my, ku[1])
    # Notice x=6..9 at y=29..32 lets the yellow front hood peek behind the mast,
    # with central hydraulic lift cylinder at x=7..8!
    for cy in range(30, 39):
        c.set(7, cy, st[5] if cy % 2 == 0 else st[4])
        c.set(8, cy, ku[2])

    # Fork carriage crossbar at bottom of mast (x=3..12, y=36..39)
    c.hline(3, 12, 36, ku[0])
    c.hline(4, 11, 37, st[4])
    c.hline(4, 11, 38, ku[2])
    c.hline(3, 12, 39, ku[0])

    # 6) Lowered Twin Steel Forks on Floor ("바닥에 내려놓은 쇠 포크 두 갈래", y=39..46)
    for fx0 in (4, 9):
        c.rect(fx0 - 1, 39, fx0 + 3, 45, ku[0])
        for fy in range(39, 45):
            c.set(fx0, fy, st[5])
            c.set(fx0 + 1, fy, st[4])
            c.set(fx0 + 2, fy, st[2])
        c.set(fx0, 40, st[6])
        c.set(fx0, 41, st[6])
        c.set(fx0 + 1, 43, st[5])
        # Tapered silver fork tips resting on floor (y=45..46)
        c.set(fx0 - 1, 45, TRANSPARENT)
        c.set(fx0 + 3, 45, ink[0])
        c.set(fx0, 45, st[5])
        c.set(fx0 + 1, 45, st[6])
        c.set(fx0 + 2, 45, ku[0])
        c.set(fx0, 46, ku[0])
        c.set(fx0 + 1, 46, ku[0])
        c.set(fx0 + 2, 46, ink[0])
        c.set(fx0 + 1, 47, ink[0])

    # Ground shadow under front tires
    c.hline(1, 3, 35, ink[0])
    c.hline(12, 14, 35, ink[0])

    return c.save("jp-in-wh-forklift")


# ---------------------------------------------------------------------------
# 4. jp-in-wh-mall-pillar (16x48) — 지하상가 둥근 기둥
# ---------------------------------------------------------------------------
def draw_mall_pillar() -> Path:
    c = Canvas(16, 48)
    cn = R["concrete"]
    sn = R["stone"]
    cr = R["cream"]
    wt = R["white"]
    ak = R["aka"]
    kw = R["kawara"]
    yl = R["yellow"]
    ink = R["ink"]

    # 1) Cylindrical shaft first (x=2..13, y=6..43)
    shaft_ramp = [
        ink[1],   # x=2 left dark outline
        cn[4],    # x=3 bounce light
        cn[6],    # x=4 bright specular highlight
        cn[5],    # x=5 lit stone
        cn[5],    # x=6 lit stone
        cn[4],    # x=7 mid-light
        cn[3],    # x=8 mid
        cn[2],    # x=9 mid-shadow
        cn[1],    # x=10 core shadow
        cn[1],    # x=11 core shadow
        cn[0],    # x=12 deep right edge
        ink[0],   # x=13 right dark outline
    ]
    for y in range(6, 44):
        for i, col in enumerate(shaft_ramp):
            c.set(2 + i, y, col)

    # Subtle curved horizontal stone mortar seams (bowing +1px downward in center!)
    for sy in (15, 32):
        for x in range(3, 13):
            yy = sy + (1 if 5 <= x <= 10 else 0)
            c.set(x, yy, cn[2] if x <= 7 else cn[0])
    # Subtle stone grain & damp lower mottling
    for gx, gy, gc in (
        (5, 11, cn[6]), (8, 13, sn[3]), (4, 18, cn[5]), (9, 19, cn[1]),
        (5, 35, sn[4]), (7, 37, cn[2]), (10, 36, cn[0]), (4, 38, cn[3]),
    ):
        c.set(gx, gy, gc)

    # 2) Top 3/4 Elliptical Ceiling Collar Ring ("위 천장 쪽 테두리 고리", y=0..8, 5px ellipse cap!)
    # Matches view34-guide.png "OK column: ellipse cap 5"
    c.hline(4, 11, 0, ink[1])
    c.hline(2, 3, 1, ink[1])
    c.hline(12, 13, 1, ink[0])
    for y in range(2, 6):
        c.set(1, y, ink[1])
        c.set(14, y, ink[0])
    # 5px tall elliptical top plane (y=1..5)
    for y in range(1, 6):
        x0 = 4 if y in (1, 5) else 2
        x1 = 11 if y in (1, 5) else 13
        for x in range(x0, x1 + 1):
            c.set(x, y, cn[6] if x <= 7 else (cn[5] if x <= 10 else cn[4]))
    # Curved collar vertical band (y=4..7) bowing downward in front center
    for x in range(2, 14):
        drop = 2 if 5 <= x <= 10 else (1 if x in (3, 4, 11, 12) else 0)
        col_hi = cn[6] if x <= 5 else (cn[5] if x <= 8 else (cn[3] if x <= 10 else cn[1]))
        col_lo = cn[4] if x <= 5 else (cn[3] if x <= 8 else (cn[1] if x <= 10 else cn[0]))
        c.set(x, 4 + drop, col_hi)
        c.set(x, 5 + drop, col_lo)
        # Cast shadow on shaft under collar
        if 3 <= x <= 12:
            c.set(x, 6 + drop, cn[1] if x <= 5 else cn[0])
            c.set(x, 7 + drop, cn[2] if x <= 5 else cn[0])
    c.set(1, 5, ink[1])
    c.set(14, 5, ink[0])

    # 3) Torn Poster Remnant at Waist ("허리에 떨어진 벽보 자국", y=20..28, x=4..10)
    # Sticky yellowed glue/stain where bottom-right half was ripped away
    c.rect(5, 22, 10, 28, sn[2])
    c.set(10, 25, cn[1])
    c.set(9, 27, sn[1])
    # Remaining top-left triangular torn paper piece
    paper_rows = [
        (21, 4, 9),
        (22, 4, 9),
        (23, 4, 8),
        (24, 4, 7),
        (25, 4, 6),
        (26, 4, 5),
    ]
    for py, px0, px1 in paper_rows:
        for px in range(px0, px1 + 1):
            c.set(px, py, cr[6] if px <= 6 else cr[5])
        # Curled white torn edge along the diagonal tear!
        c.set(px1, py, wt[6])
    # Faded red title bar & muted blue print blocks on remaining flyer scrap
    c.hline(5, 8, 22, ak[4])
    c.set(5, 22, ak[5])
    c.set(5, 24, kw[4])
    c.set(6, 24, kw[5])
    # Tiny tape bits at top corners
    c.set(4, 21, yl[3])
    c.set(9, 21, yl[2])

    # 4) Bottom Curved Elliptical Base Collar Ring ("아래 받침 고리", y=39..46)
    for x in range(1, 15):
        drop = 2 if 5 <= x <= 10 else (1 if x in (3, 4, 11, 12) else 0)
        y_top = 39 + drop
        y_bot = 43 + drop
        if x in (1, 14):
            c.vline(x, y_top, y_bot, ink[1] if x == 1 else ink[0])
            continue
        # Top curved rim of base torus
        rim_col = cn[6] if x <= 6 else (cn[5] if x <= 9 else (cn[3] if x <= 11 else cn[2]))
        mid_col = cn[5] if x <= 5 else (cn[4] if x <= 8 else (cn[2] if x <= 10 else cn[1]))
        low_col = cn[3] if x <= 5 else (cn[2] if x <= 8 else (cn[1] if x <= 10 else cn[0]))
        c.set(x, y_top - 1, cn[1] if x <= 7 else cn[0])  # subtle crease line
        c.set(x, y_top, rim_col)
        c.set(x, y_top + 1, mid_col)
        c.set(x, y_top + 2, mid_col)
        c.set(x, y_bot, low_col)
        c.set(x, y_bot + 1, ink[0])

    # Grounded right-bottom floor shadow
    c.set(14, 45, ink[0])
    c.set(15, 45, ink[0])
    c.hline(5, 14, 47, ink[0])

    return c.save("jp-in-wh-mall-pillar")


# ---------------------------------------------------------------------------
# 5. jp-in-wh-pipes (16x48) — 세로 배관과 밸브
# ---------------------------------------------------------------------------
def draw_pipes() -> Path:
    c = Canvas(16, 48)
    st = R["steel"]
    ku = R["kuro"]
    ink = R["ink"]
    rd = R["red"]
    yl = R["yellow"]
    wt = R["white"]
    tl = R["tile"]
    gl = R["glass"]
    ch = R["cha"]
    rf = R["rooftile"]

    # Wet water-leak puddle at base FIRST so pipe flanges sit cleanly over it (y=42..47)
    puddle = [
        (42, 3, 12, tl[1]),
        (43, 1, 14, tl[2]),
        (44, 0, 15, tl[1]),
        (45, 0, 15, gl[1]),
        (46, 1, 15, tl[1]),
        (47, 3, 14, tl[0]),
    ]
    for py, x0, x1, col in puddle:
        c.hline(x0, x1, py, col)
    # Specular water sheen & rusty sediment in puddle
    c.set(2, 45, gl[5])
    c.set(3, 45, tl[4])
    c.set(4, 46, tl[3])
    c.set(9, 46, gl[4])
    c.set(10, 46, tl[3])
    c.set(13, 45, tl[3])
    c.set(5, 44, ch[2])
    c.set(10, 44, ch[1])

    # Wall mounting strap clamps behind both pipes (y=9..10 and y=36..37)
    for cy in (9, 36):
        c.rect(1, cy, 14, cy + 1, ku[0])
        c.hline(2, 13, cy, st[2])
        c.set(7, cy, st[4])
        c.set(8, cy, st[2])

    # Twin thick vertical steel pipes: left (x=2..6) and right (x=9..13), y=1..43
    pipe_cols = [ku[0], st[5], st[6], st[3], st[1]]
    for y in range(2, 44):
        c.set(7, y, ink[0])  # narrow shadow gap between pipes
        c.set(8, y, ku[0])
        for dx, col in enumerate(pipe_cols):
            # Left pipe
            lcol = st[5] if (dx == 2 and y % 3 == 0) else col
            c.set(2 + dx, y, lcol)
            # Right pipe (slightly softer highlight)
            rcol = st[5] if dx == 2 else (st[4] if dx == 1 else col)
            c.set(9 + dx, y, rcol)
        c.set(14, y, ku[0])

    # Top 3/4 elliptical ceiling entry flanges (y=0..4)
    for px0 in (2, 9):
        c.hline(px0, px0 + 4, 0, ku[0])
        c.set(px0 - 1, 1, ku[0])
        c.set(px0 + 5, 1, ku[0])
        c.hline(px0, px0 + 4, 1, st[5])
        c.set(px0 + 1, 1, st[6])
        c.hline(px0, px0 + 4, 2, st[4])
        c.set(px0 + 4, 2, st[2])
        c.hline(px0, px0 + 4, 3, st[1])
        c.set(px0 + 2, 3, st[3])  # curved center dip

    # Protruding bolted coupling rings ("이음 고리") at y=13..15 and y=31..33 + floor collars y=41..43
    for fy in (13, 31, 41):
        for px0 in (1, 8):
            c.set(px0, fy, ku[0])
            c.set(px0 + 6, fy, ku[0])
            c.set(px0, fy + 1, st[3])
            c.set(px0 + 6, fy + 1, ku[0])
            for dx in range(1, 6):
                drop = 1 if 2 <= dx <= 4 else 0
                hi = st[6] if dx <= 2 else (st[4] if dx <= 4 else st[2])
                lo = st[3] if dx <= 2 else (st[2] if dx <= 4 else st[1])
                c.set(px0 + dx, fy + drop, hi)
                c.set(px0 + dx, fy + 1 + drop, lo)
                if fy < 40:
                    c.set(px0 + dx, fy + 2 + drop, ku[0])

    # Rusty water-drip streaks down lower pipes (y=28..43)
    for rx, ry, rc in (
        (4, 29, ch[3]), (4, 30, ch[2]), (5, 34, rf[2]), (5, 35, ch[2]),
        (4, 38, ch[3]), (4, 39, ch[2]), (4, 40, ch[1]),
        (11, 25, ch[3]), (11, 26, ch[2]), (12, 35, ch[2]), (11, 39, ch[2]), (11, 40, ch[1]),
    ):
        c.set(rx, ry, rc)

    # Cross-manifold bridge at waist (y=23..25, x=6..9)
    c.rect(6, 23, 9, 25, st[2])
    c.hline(6, 9, 23, st[4])
    c.hline(6, 9, 26, ku[0])

    # Round Pressure Gauge on right pipe ("둥근 압력계(눈금만)", x=8..14, y=17..23)
    c.vline(11, 23, 24, yl[3])  # brass stem
    c.hline(10, 12, 17, ku[0])
    c.hline(10, 12, 23, ku[0])
    c.vline(8, 19, 21, ku[0])
    c.vline(14, 19, 21, ku[0])
    for cx, cy in ((9, 18), (13, 18), (9, 22), (13, 22)):
        c.set(cx, cy, ku[0])
    # Circular white dial face with steel inner rim
    c.hline(10, 12, 18, wt[6])
    c.rect(9, 19, 13, 21, wt[5])
    c.hline(10, 12, 22, wt[4])
    c.set(9, 19, wt[6])
    # Tick marks & diagonal dark pointer needle (no numbers!)
    c.set(11, 18, st[3])
    c.set(9, 20, st[3])
    c.set(13, 20, rd[3])        # red limit tick
    c.set(12, 18, rd[4])        # red limit zone
    c.set(11, 20, ku[0])        # center pivot
    c.set(12, 19, ku[1])        # needle tip

    # Red Handwheel Valve on left pipe ("빨간 핸들 밸브", x=1..7, y=22..28)
    c.hline(2, 6, 29, ku[0])    # cast shadow on pipe
    c.hline(3, 5, 22, ku[0])
    c.hline(3, 5, 28, ku[0])
    c.vline(1, 24, 26, ku[0])
    c.vline(7, 24, 26, ku[0])
    for cx, cy in ((2, 23), (6, 23), (2, 27), (6, 27)):
        c.set(cx, cy, ku[0])
    # Circular red wheel rim with top-left highlight & dark spoke openings
    c.hline(3, 5, 23, rd[5])
    c.set(5, 23, rd[4])
    c.vline(2, 24, 26, rd[4])
    c.set(2, 24, rd[5])
    c.vline(6, 24, 26, rd[2])
    c.hline(3, 5, 27, rd[2])
    c.set(5, 27, rd[1])
    # Dark spoke gaps & brass center stem nut
    c.set(3, 24, ku[0])
    c.set(5, 24, ku[0])
    c.set(3, 26, ku[0])
    c.set(5, 26, ku[0])
    c.set(4, 24, rd[3])
    c.set(4, 26, rd[2])
    c.set(3, 25, rd[3])
    c.set(5, 25, rd[2])
    c.set(4, 25, yl[4])         # brass center nut

    return c.save("jp-in-wh-pipes")


# ---------------------------------------------------------------------------
# Shared helper for 2x2 underground mall shopfront frame + 3/4 shutter box
# ---------------------------------------------------------------------------
def _paint_shopfront_housing(
    c: Canvas,
    box_ramp: list[tuple[int, int, int, int]],
    pier_ramp: list[tuple[int, int, int, int]],
    rust_spots: bool = False,
) -> None:
    ku = R["kuro"]
    ch = R["cha"]
    br = R["brick"]

    # Outer dark silhouette
    c.rect(0, 0, 31, 31, ku[0])

    # Left & right vertical shopfront guide piers (x=0..3 and x=28..31, y=1..30)
    for x0, is_left in ((0, True), (28, False)):
        # 3/4 pier top cap (y=1..5)
        c.rect(x0 + 1, 1, x0 + 2, 5, pier_ramp[5] if is_left else pier_ramp[4])
        c.set(x0 + 1, 1, pier_ramp[6])
        # Pier front column (y=6..29)
        for y in range(6, 30):
            c.set(x0 + 1, y, pier_ramp[4] if is_left else pier_ramp[3])
            c.set(x0 + 2, y, pier_ramp[3] if is_left else pier_ramp[2])
    # Deep guide channel slot at x=3 and x=28
    c.vline(3, 6, 29, ku[0])
    c.vline(28, 6, 29, ku[0])

    # Protruding Shutter Housing Box ("위에 셔터 박스(윗면이 보인다)")
    # 5px parallel 3/4 Top Face (y=1..5, x=3..28)
    for y in range(1, 6):
        for x in range(3, 29):
            col = box_ramp[5] if x < 18 else box_ramp[4]
            if y == 1 and x < 22:
                col = box_ramp[6]
            c.set(x, y, col)
    # Center housing seam & subtle top dust
    c.vline(15, 1, 5, box_ramp[3])
    c.vline(16, 1, 5, box_ramp[5])
    c.set(8, 3, box_ramp[4])
    c.set(23, 2, box_ramp[3])
    c.set(25, 4, box_ramp[3])

    # Bright 1px front bevel lip (y=6)
    c.hline(3, 19, 6, box_ramp[6])
    c.hline(20, 28, 6, box_ramp[5])

    # 2px Vertical Front Fascia of shutter box (y=7..8)
    c.hline(3, 28, 7, box_ramp[3])
    c.hline(3, 14, 7, box_ramp[4])
    c.hline(3, 28, 8, box_ramp[1])
    c.vline(15, 7, 8, box_ramp[2])
    # Tiny inspection rivets
    for rx in (5, 13, 18, 26):
        c.set(rx, 7, box_ramp[5])

    if rust_spots:
        c.set(15, 6, ch[3])
        c.set(15, 7, br[2])
        c.set(26, 8, ch[2])
        c.set(6, 8, ch[2])


# ---------------------------------------------------------------------------
# 6. jp-in-wh-shopfront-half (32x32) — 반쯤 열린 가게 셔터
# ---------------------------------------------------------------------------
def draw_shopfront_half() -> Path:
    c = Canvas(32, 32)
    st = R["steel"]
    ib = R["ibushi"]
    ku = R["kuro"]
    asph = R["asphalt"]
    ch = R["cha"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    kn = R["kinari"]
    mp = R["maple"]
    nv = R["navy"]

    _paint_shopfront_housing(c, st, ib, rust_spots=False)

    # Half-lowered corrugated steel shutter (y=9..18, x=4..27)
    c.hline(4, 27, 9, ku[0])  # deep shadow under shutter box
    for sy, (crest, body, groove) in (
        (10, (st[5], st[3], st[1])),
        (13, (st[5], st[4], st[1])),
    ):
        for x in range(4, 28):
            c.set(x, sy, crest if x < 20 else st[4])
            c.set(x, sy + 1, body if x < 22 else st[2])
            c.set(x, sy + 2, groove)
    # Subtle grime on shutter slats
    c.set(7, 11, ch[2])
    c.set(23, 11, ib[2])
    c.set(24, 14, ch[2])

    # Waist-height steel bottom locking bar (y=16..18)
    c.hline(4, 27, 16, st[5])
    c.hline(19, 27, 16, st[4])
    c.hline(4, 27, 17, st[3])
    c.hline(4, 27, 18, ku[0])
    # Twin recessed latch grips & center keyhole
    c.hline(8, 10, 17, ku[1])
    c.hline(21, 23, 17, ku[1])
    c.set(15, 17, st[6])
    c.set(16, 17, ku[0])

    # Pitch-dark shop interior seen beneath waist-high shutter (x=4..27, y=19..29)
    c.rect(4, 19, 27, 29, ku[0])
    # Dim floor tiles just inside threshold (y=27..29)
    c.rect(4, 28, 27, 29, asph[0])
    for tx in range(5, 27, 4):
        c.set(tx, 29, asph[1])

    # LEFT INTERIOR (x=5..14, y=19..28): Stacked Cardboard Boxes in 3/4 perspective!
    # Rear upper box disappearing behind shutter (x=6..12, y=19..23)
    c.rect(6, 19, 12, 22, ch[2])
    c.vline(6, 20, 22, ch[3])
    c.vline(9, 19, 21, cr[2])  # packing tape

    # Front-left medium cardboard box (x=5..10, y=22..28) — clear 3/4 top + front!
    c.rect(5, 22, 10, 24, ch[5])   # 3px parallel top face
    c.hline(5, 9, 22, ch[6])       # top highlight
    c.hline(5, 10, 23, cr[4])      # packing tape stripe across top
    c.rect(5, 25, 10, 28, ch[3])   # shaded front face
    c.vline(5, 25, 28, ch[4])
    c.set(7, 25, cr[3])            # tape flap overlapping front
    c.vline(11, 23, 28, ku[0])

    # Front-right smaller box (x=10..14, y=24..28)
    c.rect(10, 24, 14, 25, cd[4])  # 2px top face
    c.hline(10, 13, 24, cd[5])
    c.set(12, 24, cr[3])
    c.rect(10, 26, 14, 28, cd[2])  # front face
    c.vline(10, 26, 28, cd[3])

    # RIGHT INTERIOR (x=15..26, y=19..28): Garment rack rail & hanging clothes (NO mannequin!)
    # Horizontal chrome rail at y=19 + wire hanger hooks at y=20 + rack stand at x=26
    c.hline(15, 26, 19, st[3])
    for hx in (17, 20, 24):
        c.set(hx, 19, st[5])
        c.set(hx, 20, cd[4])  # wooden hanger shoulder neck
    c.vline(26, 19, 28, st[2])
    c.hline(16, 26, 28, st[1])

    # 3 distinct garments with angled shoulders, sleeve folds & dark gaps (NO book-stripe look!)
    # 1) Muted teal jacket on hanger (x=16..18, y=21..26)
    c.set(17, 21, tl[4])
    c.set(16, 22, tl[4])
    c.set(17, 22, tl[3])
    c.set(18, 22, tl[2])
    c.vline(16, 23, 26, tl[3])
    c.vline(17, 23, 26, tl[2])
    c.vline(18, 23, 25, tl[1])

    # 2) Dusty cream/kinari shirt on hanger (x=19..21, y=21..25)
    c.set(20, 21, kn[4])
    c.set(19, 22, kn[4])
    c.set(20, 22, kn[3])
    c.set(21, 22, kn[2])
    c.vline(19, 23, 25, kn[3])
    c.vline(20, 23, 25, kn[2])
    c.vline(21, 23, 24, kn[1])

    # 3) Deep maroon/maple coat on hanger (x=23..25, y=21..27) — 1px gap at x=22!
    c.set(24, 21, mp[4])
    c.set(23, 22, mp[4])
    c.set(24, 22, mp[3])
    c.set(25, 22, mp[2])
    c.vline(23, 23, 27, mp[4])
    c.vline(24, 23, 27, mp[2])
    c.vline(25, 23, 26, mp[1])

    # Bottom shopfront threshold sill (y=30..31)
    c.hline(1, 30, 30, st[2])
    c.hline(4, 27, 30, asph[2])
    c.hline(0, 31, 31, ku[0])

    return c.save("jp-in-wh-shopfront-half")


# ---------------------------------------------------------------------------
# 7. jp-in-wh-shopfront-shutter (32x32) — 가게 셔터(내림)
# ---------------------------------------------------------------------------
def draw_shopfront_shutter() -> Path:
    c = Canvas(32, 32)
    st = R["steel"]
    ib = R["ibushi"]
    ku = R["kuro"]
    ch = R["cha"]
    br = R["brick"]
    fl = R["flagstone"]
    yl = R["yellow"]

    _paint_shopfront_housing(c, st, ib, rust_spots=True)

    # Recessed overhang shadow under housing box (y=9)
    c.hline(4, 27, 9, ku[0])

    # Full closed horizontal corrugated grey steel slats (y=10..26)
    for idx, sy in enumerate(range(10, 26, 3)):
        for x in range(4, 28):
            # Subtle top-left -> bottom-right falloff across the 2-tile curtain
            lit = (x + idx * 2) < 26
            crest = st[5] if lit else st[4]
            if idx == 0 and x < 14:
                crest = st[6]
            body = st[4] if (x + idx * 2) < 20 else st[3]
            groove = st[1] if x < 18 else ku[1]
            c.set(x, sy, crest)
            if sy + 1 <= 26:
                c.set(x, sy + 1, body)
            if sy + 2 <= 26:
                c.set(x, sy + 2, groove)

    # Vertical rusty water-drip stains & lower dust grime ("먼지와 녹 물때")
    rust_drips = [
        (7, 10, ch[2]), (7, 11, ch[3]), (7, 12, br[2]), (7, 13, ch[3]), (8, 14, ch[2]), (8, 15, fl[2]),
        (22, 10, br[2]), (22, 11, ch[3]), (23, 12, ch[2]), (23, 13, ch[3]), (23, 14, br[2]),
        (23, 15, ch[2]), (23, 16, ch[2]), (24, 17, fl[2]),
        (14, 19, fl[2]), (15, 20, ch[2]), (6, 24, fl[2]), (7, 25, ch[2]),
        (19, 24, fl[2]), (20, 25, ch[2]), (25, 24, ch[2]), (26, 25, br[2]),
    ]
    for rx, ry, rc in rust_drips:
        c.set(rx, ry, rc)

    # Dust mottling along lower slats (y=24..26)
    for dx in (5, 9, 12, 18, 21, 24, 27):
        c.set(dx, 26, fl[1])

    # Reinforced bottom locking bar with handles & central keyhole (y=27..29)
    c.hline(4, 18, 27, st[5])
    c.hline(19, 27, 27, st[4])
    c.rect(4, 28, 27, 29, st[3])
    c.hline(18, 27, 29, st[2])
    # Left & right recessed hand-grip slots
    for hx0 in (7, 21):
        c.hline(hx0, hx0 + 3, 28, ku[0])
        c.hline(hx0, hx0 + 3, 29, st[5])
    # Central cylinder lock escutcheon + keyhole (x=14..17)
    c.rect(14, 27, 17, 29, st[5])
    c.set(15, 27, yl[3])
    c.set(15, 28, ku[0])
    c.set(16, 28, ku[0])
    c.set(17, 29, st[3])

    # Floor threshold track & base shadow (y=30..31)
    c.hline(1, 30, 30, st[2])
    c.hline(5, 11, 30, fl[2])
    c.hline(20, 26, 30, fl[1])
    c.hline(0, 31, 31, ku[0])

    return c.save("jp-in-wh-shopfront-shutter")


# ---------------------------------------------------------------------------
# 8. jp-in-wh-shopfront-shutter-b (32x32) — 가게 셔터(크림 칠, 내림)
# ---------------------------------------------------------------------------
def draw_shopfront_shutter_b() -> Path:
    c = Canvas(32, 32)
    cr = R["cream"]
    kn = R["kinari"]
    ch = R["cha"]
    br = R["brick"]
    rf = R["rooftile"]
    dw = R["darkwood"]
    ku = R["kuro"]
    st = R["steel"]

    # Warm vintage cream shutter box + aged brown-charcoal iron piers
    _paint_shopfront_housing(c, cr, ch, rust_spots=True)
    # Sun-faded ghost mark on housing fascia where an old shop sign used to hang
    c.hline(9, 22, 7, cr[5])
    c.set(9, 7, br[2])
    c.set(22, 7, br[2])

    # Deep warm overhang shadow under shutter box (y=9)
    c.hline(4, 27, 9, dw[1])

    # Full closed faded-cream corrugated slats (y=10..26)
    for idx, sy in enumerate(range(10, 26, 3)):
        for x in range(4, 28):
            val = x + idx * 2
            crest = cr[6] if val < 16 else (cr[5] if val < 28 else cr[4])
            body = cr[4] if val < 18 else (cr[3] if val < 28 else kn[2])
            groove = cr[1] if x < 17 else cr[0]
            c.set(x, sy, crest)
            if sy + 1 <= 26:
                c.set(x, sy + 1, body)
            if sy + 2 <= 26:
                c.set(x, sy + 2, groove)

    # Peeling enamel paint clusters exposing dark rust spots ("칠이 벗겨진 자리에 녹 점")
    # Each cluster has pale blistered cream edge + warm orange-rust halo + dark iron-oxide core
    rust_clusters = [
        # (center_x, center_y)
        (8, 13),
        (21, 15),
        (13, 19),
        (24, 22),
        (6, 24),
        (18, 25),
    ]
    for cx, cy in rust_clusters:
        c.set(cx - 1, cy - 1, cr[6])  # flaking paint lip
        c.set(cx, cy - 1, cr[6])
        c.set(cx - 1, cy, rf[3])      # rust halo
        c.set(cx, cy, br[2])          # dark rust core
        c.set(cx + 1, cy, ch[3])      # oxidized brown
        c.set(cx, cy + 1, ch[2])      # rust drip

    # Extra lower corner rust & weathered chips along bottom slats
    for rx, ry, rc in (
        (4, 25, br[2]), (5, 26, ch[2]), (26, 25, br[2]), (27, 26, ch[2]),
        (26, 24, rf[3]), (10, 25, ch[3]), (15, 12, ch[3]),
    ):
        c.set(rx, ry, rc)

    # Bottom faded-cream bar with vintage iron pull handles (y=27..29)
    c.hline(4, 18, 27, cr[5])
    c.hline(19, 27, 27, cr[4])
    c.rect(4, 28, 27, 29, cr[3])
    c.hline(19, 27, 29, cr[2])
    c.set(4, 29, ch[2])
    c.set(27, 29, ch[2])
    # Twin recessed dark iron handles + center lock latch
    for hx0 in (8, 20):
        c.hline(hx0, hx0 + 3, 28, dw[1])
        c.hline(hx0, hx0 + 3, 29, st[4])
    c.set(15, 28, ch[2])
    c.set(16, 28, dw[0])

    # Weathered floor threshold (y=30..31)
    c.hline(1, 30, 30, ch[2])
    c.hline(6, 25, 30, cr[1])
    c.hline(0, 31, 31, ku[0])

    return c.save("jp-in-wh-shopfront-shutter-b")


# ---------------------------------------------------------------------------
# 9. jp-in-wh-escalator-down (32x48) — 멈춘 에스컬레이터(아래로)
# ---------------------------------------------------------------------------
def draw_escalator_down() -> Path:
    c = Canvas(32, 48)
    st = R["steel"]
    gl = R["glass"]
    ku = R["kuro"]
    ink = R["ink"]
    yl = R["yellow"]

    # Outer floor-well footprint & north glass barrier silhouette
    c.rect(1, 1, 30, 46, ku[0])
    c.hline(2, 29, 47, ink[0])

    # 1) North End Translucent Glass Safety Partition ("북쪽 끝 유리 칸막이", y=1..12, x=2..29)
    # Top stainless handrail cap of partition (y=2..3)
    c.hline(2, 29, 2, st[6])
    c.hline(20, 29, 2, st[5])
    c.hline(2, 29, 3, st[3])
    # Stainless corner & center mullions (x=2..3, x=15..16, x=28..29)
    for mx in (2, 15, 28):
        c.vline(mx, 2, 11, st[5])
        c.vline(mx + 1, 2, 11, st[3])
    # Blue-tinted tempered glass panes (x=4..14 and x=17..27, y=4..10)
    # Upper glass shows brighter mall reflection, lower part darkens over the open pit behind it
    for gx0, gx1 in ((4, 14), (17, 27)):
        for y in range(4, 11):
            base = gl[4] if y <= 6 else (gl[3] if y <= 8 else gl[1])
            for x in range(gx0, gx1 + 1):
                c.set(x, y, base)
        # Diagonal glass specular reflection streaks
        for d in range(5):
            c.set(gx0 + 2 + d, 4 + d, gl[6])
            c.set(gx0 + 3 + d, 4 + d, gl[5])
            if d < 3:
                c.set(gx0 + 7 + d, 5 + d, gl[5])

    # North stainless floor curb rim around top of pit (y=11..13, x=2..29)
    c.hline(2, 29, 11, st[5])
    c.hline(2, 29, 12, st[4])
    c.hline(6, 25, 13, ku[0])

    # 2) Deep Escalator Floor Pit & Descending Steps ("북쪽으로 갈수록 어두워지는 쇠 디딤판", x=6..25, y=14..35)
    c.rect(6, 14, 25, 35, ku[0])

    # Exposed inner vertical pit cheek walls growing deeper toward north!
    # Left inner pit wall (x=6, catches top-left ambient light near south, fades north)
    for y in range(14, 35):
        c.set(6, y, ku[1] if y < 20 else (st[1] if y < 27 else st[2]))
        c.set(25, y, ku[0] if y < 24 else ku[1])

    # Steps descending northward (from south flush y=35 down into pitch-black abyss y=14..18)
    # Notice: descending away from viewer -> we see horizontal grooved treads stepping DOWN
    # (1px dark drop shadow at the SOUTH edge of each lower step, progressively darker north!)
    down_steps = [
        # (y_top, y_bot, tread_hi, tread_lo, yellow_col)
        (18, 20, ku[2], ku[0], None),      # Step 6 fading into pit darkness
        (21, 23, st[1], ku[0], yl[0]),     # Step 5 deep shadow
        (24, 26, st[2], st[1], yl[1]),     # Step 4 dark steel
        (27, 29, st[3], st[1], yl[2]),     # Step 3 mid-dark
        (30, 32, st[4], st[2], yl[3]),     # Step 2 mid-bright
        (33, 35, st[5], st[3], yl[4]),     # Step 1 top step below comb
    ]
    for y0, y1, hi, lo, ycol in down_steps:
        for y in range(y0, y1 + 1):
            for x in range(7, 25):
                if y == y1:
                    # 1px cast shadow from the higher step just south of it!
                    col = ku[0] if ycol != yl[4] else st[1]
                else:
                    col = hi if (x % 2 == 1) else lo
                c.set(x, y, col)
            if ycol is not None and y < y1:
                c.set(7, y, ycol)
                c.set(24, y, ycol)

    # 3) Parallel Left & Right Glass Balustrades + Black Rubber Handrails (x=2..5 and x=26..29, y=12..44)
    for side in ("left", "right"):
        if side == "left":
            x_curb, x_r0, x_r1, x_gl = 2, 3, 4, 5
        else:
            x_gl, x_r0, x_r1, x_curb = 26, 27, 28, 29

        # Outer brushed stainless floor curb (y=12..45)
        for y in range(12, 46):
            c.set(x_curb, y, st[5] if side == "left" else st[3])

        # Tempered glass balustrade inner rim visible along step well (y=13..39)
        for y in range(13, 40):
            gcol = gl[5] if (y % 5 in (0, 1)) else gl[3]
            c.set(x_gl, y, gcol)

        # Horizontal/level black rubber handrail loop on top (y=11..38)
        for y in range(11, 39):
            c.set(x_r0, y, ku[3] if y % 4 != 0 else ku[4])  # rubber specular sheen
            c.set(x_r1, y, ku[1])

        # South rounded newel turn of black rubber handrail + glass end (y=38..44)
        c.set(x_r0, 39, ku[4])
        c.set(x_r1, 39, ku[2])
        c.set(x_gl, 39, gl[5])
        c.set(x_r0, 40, ku[3])
        c.set(x_r1, 40, ku[1])
        c.set(x_gl, 40, gl[4])
        c.set(x_r0, 41, ku[1])
        c.set(x_r1, 41, ku[0])
        c.set(x_gl, 41, st[4])
        # Stainless newel pedestal base (y=42..44)
        for ny in range(42, 45):
            c.set(x_r0, ny, st[5] if side == "left" else st[4])
            c.set(x_r1, ny, st[3])
            c.set(x_gl, ny, st[2])

    # 4) Walkable South Comb-Plate Landing ("아랫줄 빗살판 두 칸", x=6..25, y=36..45)
    # Sleek 1px yellow-steel comb teeth meshing with top step grooves (y=36..37)
    for x in range(7, 25):
        c.set(x, 36, yl[4] if x % 2 == 1 else ku[1])
        c.set(x, 37, st[5] if x % 2 == 1 else st[3])
    c.set(6, 36, st[4])
    c.set(25, 36, st[3])
    c.set(6, 37, st[4])
    c.set(25, 37, st[3])

    # Brushed stainless steel anti-slip grooved landing plate (y=38..45, x=2..29)
    for y in range(38, 46):
        for x in range(6, 26):
            if x in (15, 16):
                col = st[3] if x == 15 else st[5]  # 2-tile center seam
            elif y == 38:
                col = st[6] if x < 18 else st[5]
            elif y == 45:
                col = st[3]
            else:
                col = st[5] if (x % 2 == 0) else st[4]
            c.set(x, y, col)
    # Crisp stainless outer threshold lip at y=45
    c.hline(2, 5, 45, st[4])
    c.hline(26, 29, 45, st[3])

    return c.save("jp-in-wh-escalator-down")


# ---------------------------------------------------------------------------
# 10. jp-in-wh-escalator-stopped (32x48) — 멈춘 에스컬레이터(위로)
# ---------------------------------------------------------------------------
def draw_escalator_stopped() -> Path:
    c = Canvas(32, 48)
    st = R["steel"]
    cn = R["concrete"]
    ib = R["ibushi"]
    gl = R["glass"]
    ku = R["kuro"]
    ink = R["ink"]
    yl = R["yellow"]

    # 1) North Wall Upper-Level Portal Archway & Dark Tunnel ("북쪽 벽 속 어둠으로... 올라가고", y=0..15)
    c.rect(0, 0, 31, 15, ku[0])
    # 3/4 Top header beam of north wall portal (y=1..5, x=1..30)
    for y in range(1, 6):
        for x in range(1, 31):
            col = cn[5] if x < 19 else cn[4]
            if y == 1 and x < 22:
                col = cn[6]
            c.set(x, y, col)
    c.hline(1, 20, 5, cn[6])
    c.hline(21, 30, 5, cn[5])
    # Portal front lintel fascia (y=6..7) + powered-off dark indicator sign box in center
    c.hline(1, 30, 6, ib[3])
    c.hline(1, 30, 7, ib[1])
    c.rect(12, 5, 19, 7, ku[0])
    c.rect(13, 6, 18, 6, ku[2])  # dead unlit indicator strip ("전원이 끊겨 멈춘")

    # Left & right concrete wall portal jambs (x=0..4 and x=27..31, y=6..16)
    for y in range(6, 17):
        c.set(1, y, cn[4])
        c.set(2, y, cn[3])
        c.set(3, y, ib[2])
        c.set(28, y, ib[2])
        c.set(29, y, cn[3])
        c.set(30, y, cn[2])

    # Pitch-dark upper floor throat inside the portal (x=5..26, y=8..14)
    c.rect(5, 8, 26, 15, ku[0])

    # Main escalator footprint below portal (x=1..30, y=14..46)
    c.rect(1, 14, 30, 46, ku[0])
    c.hline(2, 29, 47, ink[0])

    # 2) Climbing Grooved Steel Steps with Front Risers & Yellow Edge Borders (x=7..24, y=9..36)
    # Climbing UPWARD south->north: each 4px step shows:
    # - 2px horizontal grooved tread (with bright yellow borders at x=7 and x=24 + bright front nose)
    # - 2px vertical front riser facing south toward viewer (darker grooved steel cleats!)
    up_steps = [
        # (y_tread0, tread_hi, tread_lo, nose_hi, riser_hi, riser_lo, ycol)
        (9, ku[1], ku[0], ku[2], ku[1], ku[0], None),      # Step 7 disappearing into dark portal
        (13, st[2], st[1], st[3], ku[2], ku[0], yl[1]),    # Step 6 entering portal shadow
        (17, st[3], st[2], st[4], st[1], ku[0], yl[2]),    # Step 5 upper slope
        (21, st[4], st[2], st[5], st[2], ku[1], yl[3]),    # Step 4 mid-upper
        (25, st[4], st[3], st[5], st[2], st[0], yl[3]),    # Step 3 mid
        (29, st[5], st[3], st[6], st[2], st[1], yl[4]),    # Step 2 lower-mid
        (33, st[5], st[3], st[6], st[3], st[1], yl[4]),    # Step 1 bottom step above comb
    ]
    for yt, thi, tlo, nhi, rhi, rlo, ycol in up_steps:
        # Row 0 of step: rear horizontal tread
        for x in range(7, 25):
            c.set(x, yt, thi if (x % 2 == 1) else tlo)
        # Row 1 of step: front nose of horizontal tread (catches top light!)
        for x in range(7, 25):
            c.set(x, yt + 1, nhi if (x % 2 == 1) else thi)
        # Yellow safety edge borders on both ends of tread ("디딤판 양끝 노란 테")
        if ycol is not None:
            c.set(7, yt, ycol)
            c.set(7, yt + 1, ycol)
            c.set(24, yt, ycol)
            c.set(24, yt + 1, ycol)
        # Rows 2..3 of step: vertical front riser facing viewer (darker vertical teeth!)
        for x in range(7, 25):
            c.set(x, yt + 2, rhi if (x % 2 == 1) else rlo)
            c.set(x, yt + 3, rlo if (x % 2 == 1) else ku[0])

    # 3) Climbing Left & Right Glass Balustrades, Steel Truss Skirts & Black Handrails (y=8..44)
    for side in ("left", "right"):
        if side == "left":
            x_truss, x_r0, x_r1, x_skirt = 2, 3, 4, 6
            x_gl = 5
        else:
            x_skirt, x_gl, x_r0, x_r1, x_truss = 25, 26, 27, 28, 29

        # Heavy stainless outer truss casing climbing into north portal (y=9..45)
        for y in range(9, 46):
            c.set(x_truss, y, st[5] if (side == "left" and y > 13) else st[3])

        # Inner brushed steel step-skirt panel (x=6 left, x=25 right, y=10..38)
        for y in range(10, 39):
            c.set(x_skirt, y, st[1] if y < 15 else (st[3] if side == "left" else st[2]))

        # Climbing blue-tinted tempered glass balustrade panel (y=9..40)
        for y in range(9, 41):
            if y < 13:
                gcol = gl[2]
            else:
                gcol = gl[6] if (y % 6 == 0) else (gl[5] if (y % 6 == 1) else gl[4])
            c.set(x_gl, y, gcol)

        # Thick black rubber handrail climbing up into upper portal darkness (y=8..38)
        for y in range(8, 39):
            if y < 12:
                c.set(x_r0, y, ku[1])
                c.set(x_r1, y, ku[0])
            else:
                c.set(x_r0, y, ku[4] if (y % 4 == 1) else ku[3])
                c.set(x_r1, y, ku[1])

        # Rounded south newel return loop at entrance (y=38..44)
        c.set(x_r0, 39, ku[5])
        c.set(x_r1, 39, ku[2])
        c.set(x_r0, 40, ku[3])
        c.set(x_r1, 40, ku[1])
        c.set(x_r0, 41, ku[2])
        c.set(x_r1, 41, ku[0])
        c.set(x_gl, 41, gl[5])
        # Stainless steel newel base at bottom entrance (y=42..44)
        for ny in range(42, 45):
            c.set(x_r0, ny, st[5] if side == "left" else st[4])
            c.set(x_r1, ny, st[3])
            c.set(x_gl, ny, st[4] if side == "left" else st[3])
            c.set(x_skirt, ny, st[3])

    # 4) Walkable South Comb-Plate Landing ("발판 두 칸(빗살판)은 걸을 수 있고", y=37..45)
    # Sleek 1px yellow-steel comb strip where bottom step riser meets landing (y=37..38)
    for x in range(7, 25):
        c.set(x, 37, yl[4] if x % 2 == 1 else ku[1])
        c.set(x, 38, st[5] if x % 2 == 1 else st[3])
    c.set(6, 37, st[4])
    c.set(25, 37, st[3])
    c.set(6, 38, st[4])
    c.set(25, 38, st[3])

    # Grooved stainless steel landing floor plate (y=39..45, x=6..25)
    for y in range(39, 46):
        for x in range(6, 26):
            if x in (15, 16):
                col = st[3] if x == 15 else st[5]
            elif y == 39:
                col = st[6] if x < 19 else st[5]
            elif y == 45:
                col = st[3]
            else:
                col = st[5] if (x % 2 == 0) else st[4]
            c.set(x, y, col)
    c.hline(2, 5, 45, st[4])
    c.hline(26, 29, 45, st[3])

    return c.save("jp-in-wh-escalator-stopped")


def main() -> None:
    builders = [
        draw_panel_board,
        draw_catwalk_ladder,
        draw_forklift,
        draw_mall_pillar,
        draw_pipes,
        draw_shopfront_half,
        draw_shopfront_shutter,
        draw_shopfront_shutter_b,
        draw_escalator_down,
        draw_escalator_stopped,
    ]
    for fn in builders:
        p = fn()
        print(f"Generated {p.name}")


if __name__ == "__main__":
    main()
