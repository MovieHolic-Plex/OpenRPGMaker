#!/usr/bin/env python3
"""Carbon Medium 1-pass pixel-art generator for r05_jp_in_home_office (7 objects).

Generates 7 Gold-standard 3/4 top-down Japanese home, traditional, and office
indoor props strictly locked to harness/object-gen-v2/palettes/fable-city.json
with binary alpha (0/255) and zero pure black (#000000 == 0px).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = _load_ramps()
ALLOWED_RGBA = {c for ramp in R.values() for c in ramp}
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        for y, row in enumerate(self.buf):
            for x, c in enumerate(row):
                assert c == CLEAR or c in ALLOWED_RGBA, f"Illegal color {c} at ({x},{y})"
                assert c[3] in (0, 255), f"Non-binary alpha {c} at ({x},{y})"
                assert c[:3] != (0, 0, 0) or c[3] == 0, f"Pure black at ({x},{y})"
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


def draw_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    c.ellipse(cx, cy, rx, ry, R["pavement"][0])
    c.ellipse(cx + 0.5, cy, max(1.0, rx - 1.2), max(0.8, ry - 0.6), R["asphalt"][0])


# ---------------------------------------------------------------------------
# 1. jp-ogv2-in-kamidana (2x1 -> 32x16)
# 카미다나(神棚) 가정용 신단: 엄격한 3/4 정사영 — 선반 윗면 4px + 신사 지붕 경사 윗면 4px + 정면
# ---------------------------------------------------------------------------
def gen_kamidana() -> Canvas:
    c = Canvas(32, 16)
    cd = R["cedar"]
    cr = R["cream"]
    dw = R["darkwood"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["straw"]
    yl = R["yellow"]
    fo = R["foliage"]
    gr = R["green"]

    # --- Upper Shimenawa (注連縄) & White Shide flanking the central shrine roof (y=1..5) ---
    for x in range(2, 9):
        yr = 1 if (x % 2 == 0) else 2
        c.px(x, yr, st[4] if x % 3 != 0 else yl[4])
        c.px(x, yr + 1, st[2])
    for x in range(23, 30):
        yr = 1 if (x % 2 == 0) else 2
        c.px(x, yr, st[4] if x % 3 != 0 else yl[3])
        c.px(x, yr + 1, st[2])
    # Zig-zag white paper Shide (紙垂) hanging cleanly above the shelf back
    for sx in (3, 7, 24, 28):
        c.px(sx, 3, wh[6])
        c.px(sx + 1, 4, wh[5])
        c.px(sx, 5, wh[6])

    # --- Central Miyagata (宮形) Hinoki Shrine (strictly vertical edges, no side face) ---
    # Roof ridge back outline + gold Katsuogi ridge ornaments (x=9..22, y=0)
    c.hline(9, 22, 0, cd[0])
    for kx in (11, 14, 17, 20):
        c.px(kx, 0, yl[4])

    # 3/4 Pitched Roof Top Surface: 4px parallel rectangle (y=1..4, x=9..22)
    c.rect(9, 1, 22, 5, cd[0])
    c.hline(10, 21, 1, cd[4])  # upper slope near ridge
    c.hline(10, 21, 2, cd[5])  # mid-upper hinoki bark slope
    c.hline(10, 21, 3, cd[6])  # mid-lower lit roof slope
    for rx in (12, 15, 18):
        c.px(rx, 2, cd[4])     # subtle vertical hinoki plank grain
    # 1px bright roof front eave edge (y=4) + gold corner fittings
    c.hline(10, 21, 4, cr[5])
    c.px(10, 4, yl[4])
    c.px(21, 4, yl[4])
    # 1px dark under-eave shadow (y=5)
    c.hline(10, 21, 5, dw[1])

    # --- 3/4 Wide Hinoki Offering Shelf (棚板, x=1..30, strictly vertical left/right edges) ---
    c.rect(1, 8, 30, 15, cd[0])

    # 4px Parallel Rectangular Shelf Top Surface (y=9..12, x=2..29)
    c.hline(2, 29, 9, cd[4])
    c.hline(2, 29, 10, cd[5])
    c.hline(2, 29, 11, cd[6])
    # 1px crisp bright front edge highlight (y=12)
    c.hline(2, 29, 12, cr[5])
    # 1px dark under-shelf eave shadow (y=13)
    c.hline(2, 29, 13, dw[1])
    # Shelf vertical front fascia + carved bracket accents (y=14, bottom outline y=15)
    c.hline(2, 29, 14, cd[3])
    for bx in (6, 7, 24, 25):
        c.px(bx, 14, cd[5])

    # --- Shrine Front Sanctuary Body resting on back of shelf (x=10..21, y=6..9) ---
    c.rect(10, 6, 21, 9, cd[0])
    c.rect(11, 6, 20, 8, cd[5])
    c.vline(11, 6, 8, cr[4])   # front-left hinoki pillar
    c.vline(20, 6, 8, cd[4])   # front-right hinoki pillar (strictly symmetric front)
    # Miniature sanctuary double doors (扉) + golden brass hardware
    c.rect(14, 6, 17, 8, cd[2])
    c.vline(15, 6, 8, cd[4])
    c.vline(16, 6, 8, cd[3])
    c.px(15, 7, yl[5])
    c.px(16, 7, yl[4])
    c.hline(11, 20, 9, cd[3])  # sanctuary base sill resting at y=9, leaving y=10..12 open in front

    # --- Pair of Compact Sakaki Vases (榊立て) at back corners (x=4..5 & x=26..27) ---
    # Leaves shelf top y=9..12 wide open across the vast majority of x=2..29!
    for vx in (4, 26):
        c.px(vx, 5, fo[2])
        c.px(vx + 1, 5, gr[3])
        c.px(vx, 6, fo[5])
        c.px(vx + 1, 6, fo[3])
        c.hline(vx, vx + 1, 7, wh[6])  # porcelain vase top lip
        c.hline(vx, vx + 1, 8, wh[5])
        c.hline(vx, vx + 1, 9, cw[2])

    return c


# ---------------------------------------------------------------------------
# 2. jp-ogv2-in-ikebana (1x1 -> 16x16)
# 일본 전통 꽃꽂이(生け花): 엄격한 3/4 정사영 — 화병 아가리 타원 입구 4px + 나무 받침판 윗면 3~4px
# ---------------------------------------------------------------------------
def gen_ikebana() -> Canvas:
    c = Canvas(16, 16)
    dw = R["darkwood"]
    wd = R["wood"]
    ak = R["aka"]
    mi = R["midori"]
    ku = R["kuro"]
    gl = R["glass"]
    fo = R["foliage"]
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]

    # --- 3/4 Lacquered Wooden Display Board (敷板, x=1..14, strictly vertical outer edges) ---
    c.rect(1, 9, 14, 15, dw[0])
    # 4px Parallel Rectangular Top Surface (y=10..13, x=2..13 — 2 full rows open in front + 4px wings!)
    c.hline(2, 13, 10, ak[2])
    c.hline(2, 13, 11, ak[3])
    c.hline(2, 13, 12, ak[4])
    # 1px crisp bright front edge highlight (y=13)
    c.hline(2, 13, 13, ak[6])
    # 1px dark under-edge eave shadow / vertical front face (y=14)
    c.hline(2, 13, 14, dw[1])

    # --- 3/4 Celadon Ceramic Suiban Vase (x=3..12, y=4..11) ---
    # Vase front body & base resting cleanly on wooden board (y=8..11)
    c.hline(5, 10, 11, ku[0])
    c.rect(4, 8, 11, 10, mi[0])
    c.px(3, 8, mi[0])
    c.px(12, 8, mi[0])
    # Glazed celadon body shading (y=9..10) + curved dark under-rim shadow (y=8..9)
    c.hline(5, 10, 8, mi[1])   # dark shadow under curved front rim
    c.px(4, 8, mi[4])
    c.px(11, 8, mi[2])
    c.hline(4, 11, 9, mi[4])
    c.hline(5, 10, 9, mi[3])
    c.px(5, 9, mi[6])          # left ceramic specular gleam
    c.px(11, 9, mi[1])
    c.hline(5, 10, 10, mi[2])
    c.hline(6, 8, 10, mi[3])

    # True Curved 4px Elliptical Vase Mouth & Water Basin (y=4..7, x=3..12)
    # y=4: curved back arc of ceramic mouth
    c.hline(5, 10, 4, mi[0])
    c.hline(6, 9, 4, mi[5])
    # y=5: upper water ellipse
    c.px(4, 5, mi[0])
    c.px(5, 5, mi[5])
    c.hline(6, 9, 5, gl[4])
    c.px(6, 5, gl[6])          # water sparkle
    c.px(10, 5, mi[4])
    c.px(11, 5, mi[0])
    # y=6: widest middle of water ellipse + brass kenzan frog
    c.px(3, 6, mi[0])
    c.px(4, 6, mi[6])
    c.hline(5, 10, 6, gl[3])
    c.px(7, 6, yl[4])          # golden kenzan pin frog under water
    c.px(11, 6, mi[5])
    c.px(12, 6, mi[0])
    # y=7: curved bright front elliptical ceramic rim highlight!
    c.px(4, 7, mi[0])
    c.px(5, 7, mi[6])
    c.hline(6, 9, 7, mi[7])
    c.px(10, 7, mi[5])
    c.px(11, 7, mi[0])

    # --- Asymmetric Ikebana Branches & Camellia Blossoms rising into y=0..3 ---
    # Stems emerge cleanly from (7,5)..(8,5) leaving the 4px oval mouth unmistakable!
    c.line(7, 5, 3, 1, dw[2])
    c.px(2, 0, wd[3])
    c.line(8, 5, 12, 2, dw[2])
    c.px(13, 1, wd[3])

    # Glossy evergreen Camellia leaves in y=2..3
    for lx, ly, col in (
        (4, 3, fo[3]), (5, 3, fo[5]),
        (10, 3, fo[5]), (11, 3, fo[3]),
    ):
        c.px(lx, ly, col)

    # Focal Crimson Camellia Blossom (椿) at center-top (x=6..9, y=0..3)
    c.rect(6, 1, 9, 2, rd[2])
    c.hline(7, 8, 0, rd[4])
    c.px(6, 1, rd[4])
    c.px(7, 1, rd[5])
    c.px(7, 2, yl[5])          # golden stamen core
    c.px(8, 2, rd[4])
    c.hline(7, 8, 3, rd[2])

    # Soft-pink Camellia bud upper-left (x=1..3, y=1..2)
    c.px(1, 1, pk[3])
    c.px(2, 1, pk[5])
    c.px(3, 2, fo[4])

    # Accent pink-red bud upper-right (x=12..13, y=1..2)
    c.px(12, 1, pk[5])
    c.px(13, 2, rd[3])

    return c


# ---------------------------------------------------------------------------
# 3. jp-ogv2-in-tv-old (1x1 -> 16x16)
# 레트로 브라운관(CRT) TV: 엄격한 3/4 정사영 — 브라운관 뒤통수+상판 윗면 5px + 1px 앞모서리 + 1px 처마그림자 + 정면 유리 화면 7px
# ---------------------------------------------------------------------------
def gen_tv_old() -> Canvas:
    c = Canvas(16, 16)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    ku = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]
    rd = R["red"]

    # Compact Rabbit-Ear V Antenna above back center (y=0..1)
    c.px(4, 0, st[6])
    c.px(5, 1, st[4])
    c.px(11, 0, st[5])
    c.px(10, 1, st[3])

    # Strict Orthographic 3/4 TV Cabinet Box (x=1..14, y=1..15 — strictly vertical left/right walls!)
    c.rect(1, 1, 14, 15, wd[0])

    # --- 5px Parallel Rectangular CRT Top Housing + Walnut Cabinet Top (y=2..6, x=2..13) ---
    # y=2..3: Thick rear CRT hood & top ventilation deck (kept in unified warm wood/cedar ramp!)
    c.hline(2, 13, 2, cd[4])
    c.px(7, 2, st[4])          # antenna swivel base flush on rear top
    c.px(8, 2, st[2])
    c.hline(2, 13, 3, cd[4])
    for vx in (4, 6, 9, 11):
        c.px(vx, 3, wd[3])     # rear CRT heat-vent slots on top plane
    # y=4..5: Smooth Showa walnut top surface
    c.hline(2, 13, 4, cd[5])
    c.hline(2, 13, 5, cd[6])
    # y=6: 1px crisp bright front edge highlight
    c.hline(2, 13, 6, cr[5])

    # --- y=7: 1px dark under-eave shadow across full front width ---
    c.hline(2, 13, 7, dw[1])

    # --- y=8..14: 7px Front Bezel, Curved CRT Glass Screen (7px tall!), & Rotary Dials ---
    # Left & right vertical wood bezel pillars (x=2, x=13)
    c.vline(2, 8, 14, cd[3])
    c.vline(13, 8, 14, wd[3])

    # 7px-tall Curved CRT Glass Screen (x=3..9, y=8..14 -> 7x7 screen!)
    c.rect(3, 8, 9, 14, gl[0])
    c.rect(4, 8, 8, 14, gl[2])
    c.rect(3, 9, 9, 13, gl[2])
    c.rect(4, 9, 8, 13, gl[3])
    # Curved phosphor glass top-left specular reflection
    c.px(4, 9, wh[6])
    c.px(5, 9, gl[6])
    c.px(4, 10, gl[6])
    c.px(5, 10, gl[4])
    # Deep curved glass corner shadows
    c.px(8, 13, gl[1])
    c.px(9, 13, gl[0])

    # Right Control Panel with VHF/UHF Rotary Dials & Speaker Grille (x=10..12, y=8..14)
    c.rect(10, 8, 12, 14, ku[1])
    # Upper VHF channel dial
    c.px(11, 9, cr[5])
    c.px(11, 10, st[4])
    # Lower UHF tuning dial
    c.px(11, 11, cr[4])
    c.px(11, 12, st[3])
    # Red power indicator + speaker grille slots
    c.px(10, 13, rd[4])
    c.px(11, 13, ku[3])
    c.px(12, 13, ku[2])
    c.hline(10, 12, 14, wd[2])

    return c


# ---------------------------------------------------------------------------
# 4. jp-ogv2-in-h2-irori (1x1 -> 16x16)
# 일본 전통 화덕 이로리(囲炉裏): 엄격한 3/4 정사영 — 상단 화덕 테두리+내부 재·숯불 수평 개구부 6px + 앞면 테두리 4px
# ---------------------------------------------------------------------------
def gen_irori() -> Canvas:
    c = Canvas(16, 16)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    cc = R["concrete"]
    ku = R["kuro"]
    ib = R["ibushi"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]

    # Strict Orthographic 3/4 Square Keyaki Hearth Frame (x=1..14, y=1..15 — vertical left/right walls!)
    c.rect(1, 1, 14, 15, dw[0])

    # --- Horizontal 3/4 Top Plane of Hearth Frame & Sunken Ash Opening (y=2..11 -> 10px deep!) ---
    # Back wooden rim top plane (y=2..3)
    c.hline(2, 13, 2, wd[4])
    c.hline(2, 13, 3, wd[5])
    # Left & Right wooden rim top planes (x=2..3 and x=12..13, y=2..11)
    c.rect(2, 2, 3, 10, wd[4])
    c.vline(2, 2, 10, wd[5])
    c.rect(12, 2, 13, 10, wd[3])
    c.vline(12, 2, 10, wd[4])
    # Mitered corner join lines on wooden frame
    c.px(2, 2, dw[3])
    c.px(13, 2, dw[3])
    c.px(2, 10, dw[3])
    c.px(13, 10, dw[3])

    # Wide-Open Sunken Interior Ash & Charcoal Pit (x=4..11, y=4..9 -> 8px wide x 6px tall!)
    # y=4: 1px inner north drop wall proving sunken horizontal pit depth
    c.hline(4, 11, 4, dw[1])
    c.hline(5, 10, 4, sn[1])
    # y=5..9: 5px flat raked white-gray ash bed viewed clearly from above
    c.rect(4, 5, 11, 9, sn[5])
    c.rect(5, 6, 10, 8, sn[6])
    for ax in (4, 6, 8, 10):
        c.px(ax, 5, sn[4])
        c.px(ax + 1, 9, cc[5])

    # Glowing Red-Orange Charcoal Embers + Iron Gotoku Trivet Prongs in center of ash (x=6..9, y=6..8)
    c.rect(6, 6, 9, 8, ku[1])
    c.px(6, 6, ib[3])          # cast-iron trivet corner prong 1
    c.px(9, 6, ib[3])          # cast-iron trivet corner prong 2
    c.px(7, 6, rd[4])
    c.px(8, 6, og[4])
    c.px(6, 7, rd[3])
    c.px(7, 7, yl[5])          # white-hot live charcoal core
    c.px(8, 7, og[5])
    c.px(9, 7, rd[4])
    c.px(6, 8, ib[2])          # trivet front prong 3
    c.px(7, 8, og[3])
    c.px(8, 8, rd[3])
    c.px(9, 8, ib[2])          # trivet front prong 4

    # Front wooden rim top surface (y=10..11) ending with 1px bright front edge highlight (y=11)
    c.hline(2, 13, 10, wd[5])
    c.hline(2, 13, 11, cd[5])

    # --- 4px Vertical Front Face of Hearth Frame (y=12..15) ---
    # y=12: 1px dark under-edge eave shadow
    c.hline(2, 13, 12, dw[1])
    # y=13..14: Sturdy aged-keyaki front apron with black-iron corner hardware
    c.hline(2, 13, 13, wd[3])
    c.hline(2, 13, 14, dw[3])
    for hx in (2, 3, 12, 13):
        c.px(hx, 13, ku[1])
    # y=15 is dark bottom outline dw[0]

    return c


# ---------------------------------------------------------------------------
# 5. jp-ogv2-in-fd-water-jug (1x2 -> 16x32)
# 정수기 물병 스탠드: 엄격한 3/4 정사영 — 생수통 둥근 윗면 타원 4px + 정수기 본체 상판 윗면 5px + 1px 앞모서리 + 1px 처마그림자 + 정면
# ---------------------------------------------------------------------------
def gen_water_jug() -> Canvas:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    ku = R["kuro"]

    # Subtle centered bottom contact line (no side protrusion!)
    c.hline(3, 12, 31, R["pavement"][0])

    # --- Top Sky-Blue 5-Gallon Water Jug (x=4..11, strictly vertical cylinder walls) ---
    # True Curved 4px Elliptical Top Cap (y=1..4, modeled on view34-guide ellipse cap!)
    c.hline(6, 9, 0, gl[1])
    c.hline(5, 10, 1, gl[1])
    c.hline(6, 9, 1, gl[6])
    c.hline(4, 11, 2, gl[1])
    c.hline(5, 10, 2, gl[6])
    c.px(6, 2, wh[6])          # top cap specular gleam
    c.px(7, 2, wh[6])
    c.hline(4, 11, 3, gl[1])
    c.hline(5, 10, 3, gl[5])
    # Curved front arc of elliptical top cap (y=4: x=6..9 bright cap, x=5 & x=10 curved rim!)
    c.px(4, 4, gl[1])
    c.px(5, 4, bl[3])
    c.hline(6, 9, 4, gl[6])
    c.px(10, 4, bl[2])
    c.px(11, 4, gl[0])

    # Vertical Cylindrical Bottle Body (x=4..11, y=5..9)
    # Curved under-cap shadow at y=5 (x=6..9) cleanly separating the 4px oval cap!
    c.px(4, 5, gl[1])
    c.px(5, 5, gl[5])
    c.hline(6, 9, 5, bl[2])
    c.px(10, 5, gl[2])
    c.px(11, 5, gl[0])
    for y in range(6, 10):
        c.px(4, y, gl[1])
        c.px(5, y, gl[5])
        c.px(6, y, wh[6] if y in (6, 8) else gl[6])
        c.px(7, y, gl[4])
        c.px(8, y, gl[3])
        c.px(9, y, bl[3])
        c.px(10, y, gl[2])
        c.px(11, y, gl[0])
    # Molded structural rib at y=7
    c.hline(5, 9, 7, bl[3])
    c.px(5, 7, gl[4])

    # --- Strict Orthographic 3/4 White Upright Dispenser Body (x=2..13, y=10..30) ---
    # Strictly vertical left (x=2) and right (x=13) outlines — zero side face!
    c.rect(2, 10, 13, 30, cw[0])

    # 5px Parallel Rectangular Dispenser Top Deck (y=11..15, x=3..12)
    c.rect(3, 11, 12, 14, cw[4])
    c.hline(3, 12, 13, cw[5])
    c.hline(3, 12, 14, wh[5])
    # Bottle neck & blue support collar seated neatly in back-center (x=5..10, y=10..12)
    c.hline(5, 10, 10, gl[1])
    c.hline(6, 9, 10, gl[4])
    c.hline(5, 10, 11, bl[2])
    c.hline(6, 9, 11, gl[3])
    c.hline(6, 9, 12, bl[1])
    # Note: y=13..15 across full width x=3..12 AND wings x=3..4, 11..12 on y=11..12 form a clear 5px top!
    # y=15: 1px crisp bright white front edge highlight
    c.hline(3, 12, 15, wh[6])

    # y=16: 1px dark under-eave shadow above control/faucet front
    c.hline(3, 12, 16, st[1])

    # --- Vertical Front Face (y=17..29, x=3..12) ---
    c.rect(3, 17, 12, 29, wh[5])
    c.vline(3, 17, 29, wh[6])  # subtle left front bevel
    c.vline(12, 17, 29, cw[3]) # subtle right front bevel (inside vertical outline x=13)

    # Status LED Header Band (y=17)
    c.px(5, 17, rd[4])         # hot indicator
    c.px(7, 17, gr[4])         # power indicator
    c.px(10, 17, bl[4])        # cold indicator

    # Recessed Dispensing Alcove (x=4..11, y=18..24)
    c.rect(4, 18, 11, 24, st[1])
    c.rect(4, 19, 11, 22, cw[1])
    c.hline(4, 11, 18, st[0])
    # Left Hot Tap (Red) & Right Cold Tap (Blue)
    c.px(6, 19, wh[6])
    c.px(6, 20, rd[4])
    c.px(6, 21, rd[2])
    c.px(9, 19, wh[6])
    c.px(9, 20, bl[4])
    c.px(9, 21, bl[2])

    # Drip Tray Grate inside lower alcove (x=4..11, y=23..24)
    c.hline(4, 11, 23, st[5])
    for gx in (5, 7, 9, 10):
        c.px(gx, 23, st[2])
    c.hline(4, 11, 24, st[2])

    # Lower Storage Cabinet Front Door (y=25..29) & Dark Base Plinth (y=30)
    c.hline(3, 12, 25, cw[2])
    c.hline(6, 9, 26, cw[1])   # recessed door handle pocket
    c.hline(2, 13, 30, ku[1])

    return c


# ---------------------------------------------------------------------------
# 6. jp-ogv2-in-ox-shredder (1x2 -> 16x32)
# 사무실 문서 파쇄기: 3/4 쿨화이트/그레이 전동 문서 세단기, 상단 투입구 반쯤 들어간 흰 서류 용지, 하단 투명 창
# ---------------------------------------------------------------------------
def gen_shredder() -> Canvas:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    ku = R["kuro"]
    bl = R["blue"]
    gr = R["green"]
    rd = R["red"]
    cr = R["cream"]

    # Ground shadow at bottom-right
    draw_ground_shadow(c, 8.5, 29.5, 6.2, 1.8)

    # Caster wheels under base corners (y=29..30)
    for wx in (3, 9, 12):
        c.px(wx, 29, ku[1])
        c.px(wx, 30, ku[0])

    # --- 3/4 Shredder Main Housing (x=2..13, y=9..29) ---
    # 3/4 Top Deck Plane (x=2..13, y=9..14 -> 6px deep top surface!)
    c.rect(2, 9, 13, 14, st[0])
    c.rect(3, 10, 12, 13, cw[4])
    c.hline(3, 11, 10, wh[5])  # top-left bright bevel
    c.hline(3, 10, 13, wh[6])  # front edge of top deck highlight
    c.vline(12, 10, 13, cw[3])

    # Dark Throat Paper Feed Slot across top deck (x=4..9, y=11..12)
    c.hline(4, 9, 11, ku[0])
    c.hline(4, 9, 12, st[1])

    # Top-right Power / Reverse Control Buttons
    c.px(11, 11, gr[3])  # green auto/ready LED button
    c.px(11, 12, rd[3])  # red reverse/stop button

    # --- Half-Inserted White A4 Document Sheet sticking out of feed slot (x=5..9, y=3..11) ---
    c.rect(4, 3, 9, 11, cw[0])   # crisp cool-gray paper outline
    c.px(4, 3, CLEAR)            # slight tilted/curled top corner feel
    c.px(4, 2, cw[0])
    c.hline(5, 8, 2, cw[0])
    c.rect(5, 3, 8, 10, wh[6])   # bright A4 white paper
    c.vline(8, 4, 10, wh[5])
    # Tiny printed header & text lines on the document being shredded
    c.hline(5, 7, 4, bl[3])      # blue document title bar
    c.hline(5, 7, 6, cw[2])      # text line 1
    c.hline(5, 8, 8, cw[2])      # text line 2
    c.hline(5, 6, 9, cw[3])      # text line 3 disappearing into slot!

    # --- Front Cabinet & 3/4 Right Side Wall (y=14..28) ---
    c.rect(2, 14, 13, 28, st[0])
    # Front face (x=3..10) in clean Japanese office cool-white
    c.rect(3, 14, 10, 27, cw[4])
    c.vline(3, 14, 27, wh[5])    # lit left edge
    c.vline(10, 14, 27, cw[3])
    # 3/4 Right side face (x=11..12) in cool shaded gray
    c.rect(11, 12, 12, 27, cw[2])
    c.vline(12, 12, 27, st[3])
    c.vline(13, 11, 27, st[0])
    # Side ventilation louvers on right panel
    for vy in (16, 18, 20):
        c.px(11, vy, st[2])
        c.px(12, vy, st[1])

    # Pull-out Waste Bin Drawer Seam & Recessed Grip Handle (y=16..18)
    c.hline(3, 10, 16, st[2])
    c.rect(5, 17, 8, 18, st[1])
    c.hline(5, 8, 17, ku[1])     # deep finger pull pocket

    # Lower Transparent Smoked-Glass Viewing Window showing Shredded Paper Pile (x=5..8, y=20..26)
    c.rect(5, 20, 8, 26, st[1])
    c.rect(6, 20, 7, 23, gl[1])  # dark smoked window upper half
    c.px(6, 20, gl[4])           # glass diagonal reflection
    c.px(6, 21, gl[3])
    # Visible white/cream shredded paper strips piled at bottom of window (y=23..26)
    c.px(6, 23, wh[5])
    c.px(7, 23, cw[3])
    c.px(6, 24, cr[5])
    c.px(7, 24, wh[6])
    c.px(6, 25, wh[4])
    c.px(7, 25, cr[4])
    c.hline(6, 7, 26, cw[2])

    return c


# ---------------------------------------------------------------------------
# 7. jp-ogv2-in-ox-water-boiler (1x2 -> 16x32)
# 탕비실 벽걸이 전기 온수기: 엄격한 3/4 정사영 — 본체 상단 5px 평행 직사각형 윗면 + 1px 앞모서리 + 1px 처마그림자 + 정면 + 하단 배수대 4px 윗면
# ---------------------------------------------------------------------------
def gen_water_boiler() -> Canvas:
    c = Canvas(16, 32)
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ku = R["kuro"]
    rd = R["red"]
    bl = R["blue"]
    gr = R["green"]
    og = R["orange"]

    # --- Strict Orthographic 3/4 Wall-Mounted Stainless & White Boiler Tank (x=2..13, y=1..20) ---
    # Strictly vertical left (x=2) and right (x=13) outlines — zero side face!
    c.rect(2, 1, 13, 20, st[0])

    # 5px Parallel Rectangular Brushed-Steel Top Plane (y=2..6) + 1px Front Edge Highlight (y=7)
    c.rect(3, 2, 12, 6, st[5])
    c.hline(3, 12, 2, st[6])   # upper top sheen
    c.hline(3, 12, 3, st[4])
    # Flush subtle steam-vent slot on top plane without breaking rectangular top continuity
    c.hline(7, 8, 3, st[3])
    c.hline(3, 12, 6, st[6])
    # y=7: 1px crisp bright front edge highlight
    c.hline(3, 12, 7, wh[6])

    # y=8: 1px dark under-eave shadow separating top deck from front face
    c.hline(3, 12, 8, st[1])

    # --- Vertical Front Face of Boiler Tank (y=9..19, x=3..12) ---
    # Upper brushed stainless steel band (y=9..10)
    c.rect(3, 9, 12, 10, st[4])
    c.hline(3, 12, 9, st[5])
    # Center white enamel tank front panel (y=11..18)
    c.rect(3, 11, 12, 18, wh[5])
    c.vline(3, 11, 18, wh[6])  # left vertical front bevel
    c.vline(12, 11, 18, cw[3]) # right vertical front bevel (inside x=13 outline)
    # Lower brushed stainless steel apron (y=19)
    c.hline(3, 12, 19, st[4])

    # Vertical Water-Level Sight Gauge Tube on front-left (x=4..5, y=12..17)
    c.rect(4, 12, 5, 17, st[2])
    c.vline(4, 12, 17, gl[2])
    c.vline(5, 12, 17, gl[4])
    c.hline(4, 5, 14, gl[6])   # bright water meniscus mark
    c.px(4, 12, gl[5])
    for gy in (13, 15, 17):
        c.px(6, gy, cw[2])     # level graduation ticks

    # Digital Temp Display & Red/Blue Dispense Buttons on front-right (x=8..11, y=12..17)
    c.rect(8, 12, 10, 13, ku[0])
    c.px(8, 13, og[4])         # glowing "98°C" digits
    c.px(9, 13, og[5])
    # Red Boil/Hot Button & Blue Cold/Refill Button
    c.px(8, 15, rd[4])
    c.px(8, 16, rd[3])
    c.px(10, 15, bl[4])
    c.px(10, 16, bl[3])
    # Green keep-warm status LED
    c.px(9, 17, gr[4])

    # Chrome Hot-Water Faucet Spigot centered below tank (x=7..8, y=21..22)
    c.px(7, 21, rd[4])         # red hot-water safety collar
    c.px(8, 21, st[4])
    c.px(7, 22, st[6])         # chrome nozzle tip
    c.px(8, 22, st[2])

    # --- Lower 3/4 Wall-Mounted Stainless Drain Cup Tray (x=2..13, y=23..29) ---
    # Strictly vertical left (x=2) and right (x=13) tray edges!
    c.rect(2, 23, 13, 29, st[0])
    # 4px Parallel Rectangular Perforated Grate Top Plane (y=24..27, x=3..12)
    c.rect(3, 24, 12, 26, st[4])
    c.hline(3, 12, 24, st[5])
    for gx in (4, 6, 9, 11):
        c.px(gx, 25, st[2])    # perforated drain slots
    # y=27: 1px crisp bright front edge highlight of drain tray
    c.hline(3, 12, 27, st[6])
    # y=28: 1px dark under-edge shadow / tray front fascia
    c.hline(3, 12, 28, st[1])

    # Centered Vertical Stainless Drain Pipe below tray (x=7..8, y=30..31)
    c.vline(7, 30, 31, st[4])
    c.vline(8, 30, 31, st[1])

    return c


GENERATORS = [
    ("jp-ogv2-in-kamidana", gen_kamidana),
    ("jp-ogv2-in-ikebana", gen_ikebana),
    ("jp-ogv2-in-tv-old", gen_tv_old),
    ("jp-ogv2-in-h2-irori", gen_irori),
    ("jp-ogv2-in-fd-water-jug", gen_water_jug),
    ("jp-ogv2-in-ox-shredder", gen_shredder),
    ("jp-ogv2-in-ox-water-boiler", gen_water_boiler),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in GENERATORS:
        canvas = fn()
        out_path = OUT_DIR / f"{name}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
