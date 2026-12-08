#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c09_b09.

Category: c09_school_lab / c09_b09 (캠퍼스 야외·교문·자전거·동상·벤치 10종)
Palette:  100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:    Strict 3/4 orthographic perspective obeying Form-Class A/B/C,
          colored material outlines (0px #000000), binary alpha (0 or 255).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict binary-alpha, palette-locked pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Opaque ground shadow rounded by 1px corners, only onto transparent pixels."""
        sh_outer = R["pavement"][0]
        sh_inner = R["asphalt"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if self.get(x, y) == CLEAR:
                    edge = x == x0 or x == x1 or y == y0 or y == y1
                    self.set(x, y, sh_outer if edge else sh_inner)

    def brick_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        *,
        course_h: int = 3,
        brick_w: int = 5,
        seed: int = 0,
    ) -> None:
        """Warm collegiate red-brick running-bond masonry."""
        mortar = R["stone"][4]
        mortar_shadow = R["brick"][1]
        tones = [R["brick"][3], R["brick"][4], R["brick"][5], R["aka"][4]]
        for y in range(y0, y1 + 1):
            ry = y - y0
            row_idx = ry // course_h
            in_row = ry % course_h
            offset = (brick_w // 2) if (row_idx % 2 == 1) else 0
            for x in range(x0, x1 + 1):
                rx = x - x0 + offset
                if in_row == course_h - 1:
                    # Horizontal mortar line (subtle broken stone mortar)
                    c = mortar if ((x + row_idx) % 2 == 0) else R["brick"][2]
                    self.set(x, y, c)
                elif rx % brick_w == 0:
                    c = mortar if (in_row == 0) else mortar_shadow
                    self.set(x, y, c)
                else:
                    b_idx = rx // brick_w
                    hval = (b_idx * 7 + row_idx * 13 + seed) % 7
                    base = tones[hval % len(tones)]
                    # Top-left warm lighting gradient across width
                    if x > (x0 + x1) // 2 + 2 and base == R["brick"][5]:
                        base = R["brick"][3]
                    elif x < (x0 + x1) // 2 - 2 and in_row == 0 and hval % 3 == 0:
                        base = R["brick"][5]
                    self.set(x, y, base)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c09-school-gate-post (2x3 = 32x48, Class A)
# Red-brick and granite school entrance gate pillar inlaid with a polished
# bronze school-name plaque and lamp topper
# ---------------------------------------------------------------------------
def gen_school_gate_post() -> Canvas:
    c = Canvas(32, 48)
    stone = R["stone"]
    brick = R["brick"]
    cream = R["cream"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    kuro = R["kuro"]

    # Bottom-right contact shadow
    c.shadow_rect(6, 43, 28, 46)

    # Tiered granite plinth base (strictly vertical sides x=5..26)
    c.box(5, 38, 26, 45, stone[0], stone[3])
    c.hline(6, 25, 38, stone[5])  # top back bevel
    c.hline(6, 25, 39, stone[6])  # 3/4 granite step top
    c.hline(6, 25, 40, cream[5])  # crisp sunlit front lip
    c.rect(6, 41, 25, 44, stone[3])
    c.vline(6, 41, 44, stone[4])
    c.vline(25, 41, 44, stone[2])
    c.hline(6, 25, 44, stone[1])
    # Granite block joint lines
    c.vline(12, 41, 43, stone[2])
    c.vline(19, 41, 43, stone[2])

    # Main red-brick square pillar shaft (x=7..24, y=16..38)
    c.box(7, 16, 24, 38, brick[0], brick[3])
    c.brick_fill(8, 17, 23, 37, course_h=3, brick_w=5, seed=3)

    # Limestone corner quoins alternating down left & right vertical edges
    for qy in (18, 24, 30, 35):
        c.rect(8, qy, 9, min(37, qy + 1), stone[5])
        c.set(8, qy, stone[6])
        c.rect(22, qy, 23, min(37, qy + 1), stone[4])

    # Eave shadow directly under overhanging limestone cap
    c.hline(8, 23, 17, brick[1])
    c.hline(8, 23, 18, brick[2])

    # Polished bronze school-name plaque inlaid on front face (x=10..21, y=20..34)
    c.box(10, 20, 21, 34, cha[0], cha[2])
    c.hline(11, 20, 21, yel[3])   # sunlit upper bevel
    c.vline(11, 21, 33, yel[2])   # sunlit left bevel
    c.hline(11, 20, 33, cha[1])   # lower inner shadow
    c.rect(12, 22, 19, 32, cha[1])
    # Corner brass rivets
    for rx, ry in ((11, 21), (20, 21), (11, 33), (20, 33)):
        c.set(rx, ry, yel[4])
    # Golden school crest + vertical engraved calligraphy strokes
    c.rect(14, 23, 17, 24, yel[4])
    c.set(15, 23, yel[5])
    for gy in (26, 28, 30, 31):
        c.hline(14, 17, gy, yel[4])
        c.set(15, gy, cream[5])
    c.set(16, 27, yel[3])
    c.set(14, 29, yel[3])

    # Class A overhanging limestone cap slab (6px deep 3/4 top plane: y=10..15, x=5..26)
    c.box(5, 9, 26, 16, stone[0], stone[5])
    c.rect(6, 10, 25, 13, stone[5])
    # Top plane stone highlights & snug bottom-right lantern cast shadow
    c.hline(6, 25, 10, stone[4])
    c.rect(6, 11, 18, 13, stone[6])
    c.rect(13, 11, 21, 12, stone[3])  # snug lantern shadow on cap top
    c.hline(14, 20, 13, stone[4])
    c.hline(6, 25, 14, cream[6])      # 1px crisp front edge highlight
    c.hline(6, 25, 15, stone[3])      # front cornice molding face
    c.set(6, 15, stone[4])
    c.set(25, 15, stone[2])

    # Campus wrought-iron & warm-amber glass lantern topper (x=11..20, y=2..12)
    # Base pedestal sitting in center of 3/4 cap plane
    c.rect(12, 10, 19, 12, kuro[1])
    c.hline(13, 18, 11, kuro[3])
    # Glowing 4-pane lantern glass housing
    c.box(12, 5, 19, 10, kuro[1], yel[4])
    c.rect(13, 6, 18, 9, yel[5])
    c.rect(14, 7, 16, 8, cream[6])    # bright bulb core
    c.hline(13, 18, 9, org[4])        # warm amber lower glow
    c.vline(15, 6, 9, kuro[2])        # center mullion bar
    # Hipped wrought-iron lantern cap + finial spire
    c.hline(11, 20, 5, kuro[1])
    c.hline(12, 19, 4, kuro[3])
    c.set(13, 4, kuro[5])
    c.hline(14, 17, 3, kuro[2])
    c.hline(15, 16, 2, yel[4])        # brass spire tip

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c09-campus-map-sign (3x3 = 48x48, Class B)
# Freestanding navy-and-steel university campus wayfinding map kiosk showing
# color-coded buildings and 'YOU ARE HERE'
# ---------------------------------------------------------------------------
def gen_campus_map_sign() -> Canvas:
    c = Canvas(48, 48)
    navy = R["navy"]
    steel = R["steel"]
    conc = R["concrete"]
    cream = R["cream"]
    white = R["white"]
    cwhite = R["coolwhite"]
    lawn = R["lawn"]
    fol = R["foliage"]
    brick = R["brick"]
    blue = R["blue"]
    yel = R["yellow"]
    teal = R["teal"]
    red = R["red"]
    glass = R["glass"]

    # Contact shadow
    c.shadow_rect(6, 43, 43, 46)

    # Low concrete pedestal anchor base (3/4 top surface + front edge)
    c.box(6, 39, 41, 44, conc[0], conc[3])
    c.rect(7, 40, 40, 41, conc[5])
    c.hline(7, 40, 41, conc[6])
    c.hline(7, 40, 42, conc[3])
    c.hline(7, 40, 43, conc[2])

    # Brushed-steel twin support legs rising from pedestal
    for lx in (9, 35):
        c.box(lx, 35, lx + 3, 41, steel[1], steel[4])
        c.vline(lx + 1, 36, 40, steel[5])
        c.vline(lx + 2, 36, 40, steel[3])
        # Base flange bolts
        c.hline(lx - 1, lx + 4, 40, steel[2])
        c.set(lx, 40, steel[5])

    # Main freestanding wayfinding kiosk cabinet (x=4..43, y=5..36)
    # Class B slim top canopy (3px top plane y=5..7 + 1px steel trim y=8)
    c.box(4, 5, 43, 36, navy[0], navy[2])
    c.rect(5, 6, 42, 7, steel[4])
    c.hline(5, 30, 6, steel[5])
    c.hline(5, 42, 8, steel[6])       # crisp slim 1px metallic front edge

    # Navy university header banner (y=9..13)
    c.rect(5, 9, 42, 13, navy[1])
    c.hline(5, 42, 9, navy[3])
    # Side brushed-steel vertical trim columns
    c.rect(5, 9, 6, 35, steel[4])
    c.vline(5, 9, 35, steel[5])
    c.rect(41, 9, 42, 35, steel[3])

    # Gold university shield emblem in header left
    c.rect(8, 10, 10, 12, yel[4])
    c.set(8, 10, yel[5])
    c.set(9, 12, yel[3])
    # Crisp pixel title "CAMPUS MAP" bars
    for tx, tw in ((13, 3), (17, 2), (20, 3), (24, 2), (27, 2), (31, 3), (35, 2), (38, 2)):
        c.hline(tx, tx + tw - 1, 10, white[6])
        c.hline(tx, tx + tw - 1, 11, cwhite[4])

    # Recessed illuminated map display board (x=8..39, y=14..32)
    c.box(8, 14, 39, 32, steel[2], cream[6])
    c.hline(9, 38, 15, cwhite[3])     # subtle inner top bezel shadow

    # Map canvas (x=9..31, y=16..31) + Right Legend Sidebar (x=32..38, y=15..31)
    c.rect(9, 16, 31, 31, cream[5])

    # Green quad lawns on campus map
    c.rect(10, 17, 19, 23, lawn[4])
    c.rect(21, 17, 30, 22, lawn[3])
    c.rect(10, 25, 18, 30, lawn[3])
    c.rect(23, 25, 30, 30, lawn[4])
    # Tiny tree dots on map
    for mx, my in ((11, 18), (18, 22), (29, 18), (11, 29), (29, 29)):
        c.set(mx, my, fol[3])

    # Campus stream / pond curve in bottom-center
    c.rect(19, 27, 23, 30, glass[5])
    c.hline(20, 22, 28, glass[6])

    # White pedestrian pathways crossing quad
    c.hline(9, 31, 24, white[6])
    c.vline(20, 16, 31, white[6])
    c.line(14, 24, 20, 19, white[6])

    # Color-coded campus buildings on map!
    # 1) Red Brick Main Hall (top-left)
    c.rect(12, 18, 16, 21, brick[4])
    c.hline(12, 16, 18, brick[5])
    c.hline(12, 16, 21, brick[2])
    # 2) Blue Science & Engineering Center (top-right)
    c.rect(23, 18, 28, 21, blue[3])
    c.hline(23, 28, 18, blue[5])
    # 3) Golden-Yellow Central Library (bottom-left)
    c.rect(12, 26, 16, 28, yel[3])
    c.hline(12, 16, 26, yel[5])
    # 4) Teal Dormitory Wing (bottom-right)
    c.rect(25, 26, 28, 29, teal[3])
    c.hline(25, 28, 26, teal[5])

    # Prominent "YOU ARE HERE" red target pin at central plaza intersection (x=20, y=24)
    c.rect(19, 23, 21, 25, white[6])
    c.set(20, 24, red[3])
    c.set(20, 23, red[4])

    # Right-hand directory legend sidebar (x=32..38, y=15..31)
    c.vline(32, 15, 31, steel[4])
    c.rect(33, 15, 38, 31, navy[1])
    # "YOU ARE HERE" red badge at top of sidebar
    c.rect(34, 16, 37, 18, red[3])
    c.set(35, 17, white[6])
    c.set(36, 17, yel[5])
    # Color-coded legend entries matching the 4 buildings
    legend_rows = [
        (20, brick[4]),
        (23, blue[4]),
        (26, yel[4]),
        (29, teal[4]),
    ]
    for ly, lcol in legend_rows:
        c.set(34, ly, lcol)
        c.hline(36, 37, ly, cwhite[4])

    # Lower navy footer bar (y=33..35) with directional arrow & QR/info badge
    c.rect(7, 33, 40, 35, navy[2])
    c.hline(10, 18, 34, cwhite[3])
    c.hline(23, 29, 34, yel[4])
    c.rect(36, 33, 38, 35, white[5])
    c.set(37, 34, navy[1])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c09-bike-rack-campus (4x2 = 64x32, Class C)
# Galvanized campus bicycle parking rack holding 3 colorful commuter bikes in
# red, teal, and cream
# ---------------------------------------------------------------------------
def _draw_parked_bike(
    c: Canvas,
    bx: int,
    frame_ramp: list[tuple[int, int, int, int]],
    *,
    has_basket: bool = False,
    has_carrier: bool = False,
    book_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a crisp 3/4 angled commuter bicycle parked into a low wheel-slot rack."""
    tire_dk = R["asphalt"][0]
    tire_md = R["asphalt"][2]
    rim = R["steel"][5]
    chrome = R["steel"][6]
    leather_dk = R["wood"][1]
    leather_lt = R["cedar"][4]
    f_out = frame_ramp[1]
    f_mid = frame_ramp[3]
    f_hi = frame_ramp[4]
    f_top = frame_ramp[5] if len(frame_ramp) > 5 else frame_ramp[4]

    # Rear wheel (3/4 depth offset up-left: x=bx..bx+4, y=12..22)
    c.box(bx + 1, 12, bx + 3, 22, tire_dk, rim)
    c.vline(bx, 14, 20, tire_dk)
    c.vline(bx + 4, 14, 20, tire_md)
    c.vline(bx + 2, 14, 20, R["steel"][3])  # inner spoke shadow
    c.set(bx + 2, 17, chrome)               # rear hub

    # Optional rear commuter rack
    if has_carrier:
        c.hline(bx, bx + 4, 11, R["steel"][5])
        c.vline(bx + 1, 12, 16, R["steel"][4])

    # Frame rear triangle + seat tube
    c.line(bx + 2, 17, bx + 6, 20, f_out)
    c.line(bx + 2, 16, bx + 6, 19, f_mid)
    c.line(bx + 6, 20, bx + 5, 11, f_mid)
    c.set(bx + 5, 12, f_hi)

    # Brown leather saddle (y=9..10)
    c.hline(bx + 3, bx + 7, 10, leather_dk)
    c.hline(bx + 4, bx + 6, 9, leather_lt)

    # Crisp step-through / diamond frame tubes to head tube (bx+10, 12..15)
    c.line(bx + 5, 13, bx + 10, 13, f_top)
    c.line(bx + 5, 14, bx + 10, 14, f_mid)
    c.line(bx + 6, 20, bx + 10, 15, f_hi)
    # Bottom bracket crank & pedal
    c.rect(bx + 5, 19, bx + 6, 20, R["steel"][4])
    c.set(bx + 5, 21, tire_dk)

    # Front wheel (parked forward/down-right inside rack slot: x=bx+9..bx+13, y=16..27)
    c.box(bx + 10, 16, bx + 12, 27, tire_dk, rim)
    c.vline(bx + 9, 18, 25, tire_dk)
    c.vline(bx + 13, 18, 25, tire_md)
    c.vline(bx + 11, 18, 25, R["steel"][3])
    c.set(bx + 11, 21, chrome)              # front hub
    # Painted front fender arch
    c.hline(bx + 9, bx + 12, 15, f_top)

    # Front fork & head tube
    c.vline(bx + 10, 11, 19, f_hi)
    c.vline(bx + 11, 12, 18, f_out)

    # Chrome handlebars & grips (y=7..10)
    c.vline(bx + 10, 8, 10, chrome)
    c.hline(bx + 7, bx + 13, 8, chrome)
    c.set(bx + 6, 9, leather_dk)
    c.set(bx + 13, 9, leather_dk)
    c.set(bx + 12, 7, R["yellow"][4])       # brass bell

    # Optional front wire basket or headlamp
    if has_basket:
        c.box(bx + 10, 10, bx + 14, 14, R["steel"][1], R["steel"][4])
        if book_col is not None:
            c.rect(bx + 11, 9, bx + 13, 11, book_col)
            c.set(bx + 12, 9, R["white"][6])
        c.hline(bx + 10, bx + 14, 10, chrome)
    else:
        c.set(bx + 11, 11, R["yellow"][5])
        c.set(bx + 12, 11, R["cream"][6])


def gen_bike_rack_campus() -> Canvas:
    c = Canvas(64, 32)
    steel = R["steel"]
    conc = R["concrete"]

    # Ground shadow under rack & 3 bikes
    c.shadow_rect(3, 24, 61, 30)
    c.shadow_rect(8, 21, 56, 25)

    # Low concrete anchor curb behind rack (y=21..24)
    c.box(4, 21, 59, 24, conc[1], conc[4])
    c.hline(5, 58, 22, conc[5])

    # Galvanized steel low wheel-holder base rails (rear rail y=23, front rail y=28)
    c.hline(4, 59, 23, steel[3])
    c.hline(4, 59, 27, steel[5])
    c.hline(4, 59, 28, steel[1])

    # Low galvanized wheel-clamp hoops (leaving y=6..18 open air so bike frames shine!)
    # Slots at x=5 (empty left slot), 18 (Bike 1), 28 (empty mid slot), 36 (Bike 2), 54 (Bike 3)
    all_slots = [5, 18, 28, 36, 54]
    for sx in all_slots:
        c.vline(sx, 19, 23, steel[2])       # rear hoop bar
        c.hline(sx, sx + 3, 18, steel[5])   # top arch of wheel slot
        c.set(sx + 1, 18, steel[6])
        c.vline(sx + 3, 19, 27, steel[4])   # front hoop bar
        c.vline(sx + 4, 20, 27, steel[1])

    # 3 colorful commuter bikes in Red, Teal, and Cream
    _draw_parked_bike(c, 8, R["red"], has_basket=True, book_col=R["blue"][4])
    _draw_parked_bike(c, 26, R["teal"], has_basket=False, has_carrier=True)
    _draw_parked_bike(c, 44, R["cream"], has_basket=True, has_carrier=True, book_col=R["pink"][3])

    # Re-draw front clamp bar of occupied wheel slots so front tires sit snugly inside rack!
    for sx in (18, 36, 54):
        c.vline(sx + 3, 19, 27, steel[6])
        c.vline(sx + 4, 20, 27, steel[1])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c09-campus-clock-twr (2x4 = 32x64, Class A)
# Iconic red-brick and limestone university quad landmark clock pillar with
# brass clock face and lantern cap
# ---------------------------------------------------------------------------
def gen_campus_clock_twr() -> Canvas:
    c = Canvas(32, 64)
    stone = R["stone"]
    brick = R["brick"]
    cream = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    teal = R["teal"]
    mid = R["midori"]
    navy = R["navy"]
    ink = R["ink"]
    cha = R["cha"]
    kuro = R["kuro"]

    # Ground contact shadow
    c.shadow_rect(4, 58, 29, 62)

    # Two-tier monumental limestone base (strictly vertical outer sides)
    # Bottom plinth (x=4..27, y=55..60)
    c.box(4, 55, 27, 60, stone[0], stone[3])
    c.hline(5, 26, 56, stone[6])
    c.hline(5, 26, 57, stone[4])
    c.hline(5, 26, 59, stone[1])
    # Upper stepped limestone dado block (x=5..26, y=49..55)
    c.box(5, 49, 26, 55, stone[0], stone[4])
    c.hline(6, 25, 50, stone[6])
    c.hline(6, 25, 51, cream[5])
    c.rect(6, 52, 25, 54, stone[3])
    # Bronze cornerstone date tablet ("1924" vibe)
    c.rect(11, 52, 20, 54, cha[1])
    c.hline(12, 19, 53, yel[4])

    # Main tall collegiate red-brick clock shaft (x=6..25, y=16..49)
    c.box(6, 16, 25, 49, brick[0], brick[3])
    c.brick_fill(7, 17, 24, 48, course_h=3, brick_w=5, seed=11)

    # Limestone corner pilasters / vertical trim accents
    for y in range(18, 49, 4):
        c.rect(7, y, 8, min(48, y + 1), stone[5])
        c.rect(23, y, 24, min(48, y + 1), stone[4])

    # Limestone horizontal belt course separating lower shaft & upper clock chamber (y=34..36)
    c.rect(6, 34, 25, 36, stone[0])
    c.hline(7, 24, 34, stone[6])
    c.hline(7, 24, 35, stone[4])
    c.hline(7, 24, 37, brick[1])      # shadow under belt course

    # Lower shaft arched collegiate crest & carillon louver niche (x=10..21, y=38..47)
    c.box(10, 39, 21, 47, stone[1], kuro[1])
    c.hline(11, 20, 38, stone[5])
    c.hline(12, 19, 37, stone[6])
    # Brass bell chime louvers & university shield inside niche
    for ly in (40, 42, 44, 46):
        c.hline(12, 19, ly, cha[3])
    c.rect(14, 41, 17, 44, navy[2])
    c.set(15, 41, yel[5])
    c.set(16, 42, yel[4])
    c.hline(14, 17, 44, yel[3])

    # Eave shadow under main top cornice
    c.hline(7, 24, 17, brick[0])
    c.hline(7, 24, 18, brick[1])

    # Prominent circular polished-brass clock face (center x=15.5, y=26, radius ~6)
    c.ellipse_fill(15.5, 26.0, 6.3, 6.3, cha[0])     # dark bronze outer rim
    c.ellipse_fill(15.5, 26.0, 5.5, 5.5, yel[3])     # brass bezel
    # Top-left brass highlight on bezel
    for bx, by in ((12, 22), (13, 21), (14, 21), (15, 21), (11, 23), (11, 24)):
        c.set(bx, by, yel[5])
    c.ellipse_fill(15.5, 26.0, 4.3, 4.3, cream[6])   # ivory clock dial
    c.ellipse_fill(15.5, 26.0, 3.6, 3.6, R["white"][6])

    # 12, 3, 6, 9 cardinal hour markers
    c.set(15, 22, navy[1])
    c.set(16, 22, navy[1])
    c.set(19, 26, navy[1])
    c.set(15, 30, navy[1])
    c.set(12, 26, navy[1])
    # Clock hands (~10:10 collegiate classic!)
    c.line(15, 26, 13, 24, ink[0])    # hour hand
    c.line(16, 26, 18, 23, ink[0])    # minute hand
    c.set(15, 26, yel[4])             # brass center pin

    # Class A overhanging limestone roof cornice deck (6px deep 3/4 top plane: y=10..15, x=4..27)
    c.box(4, 10, 27, 16, stone[0], stone[5])
    c.rect(5, 11, 26, 14, stone[5])
    c.rect(5, 11, 18, 13, stone[6])   # sunlit top-left slab
    c.rect(11, 12, 22, 13, stone[3])  # snug cupola shadow on roof plane
    c.hline(5, 26, 15, cream[6])      # bright front cornice edge
    c.hline(5, 26, 16, stone[3])      # cornice fascia

    # Verdigris-copper & glowing brass lantern belfry cupola on roof (x=10..21, y=1..12)
    c.box(10, 6, 21, 12, kuro[1], yel[4])
    c.rect(11, 7, 20, 11, yel[5])
    c.rect(13, 8, 17, 10, cream[6])   # glowing lantern heart
    c.hline(11, 20, 11, org[4])
    # Dark bronze corner colonnettes of lantern
    for cx in (11, 15, 16, 20):
        c.vline(cx, 7, 11, kuro[2])
    # Verdigris patinated copper pyramidal cap + golden weathervane finial
    c.hline(9, 22, 6, mid[1])
    c.hline(10, 21, 5, teal[3])
    c.hline(11, 16, 5, teal[4])
    c.hline(12, 19, 4, teal[3])
    c.hline(12, 15, 4, teal[5])
    c.hline(14, 17, 3, mid[2])
    c.hline(15, 16, 2, yel[4])
    c.set(15, 1, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c09-statue-founder (2x3 = 32x48, Class C)
# Verdigris-bronze campus memorial statue of a seated reading figure atop a
# clean tiered granite plinth
# ---------------------------------------------------------------------------
def gen_statue_founder() -> Canvas:
    c = Canvas(32, 48)
    stone = R["stone"]
    conc = R["concrete"]
    cream = R["cream"]
    white = R["white"]
    mid = R["midori"]
    teal = R["teal"]
    cha = R["cha"]
    yel = R["yellow"]

    # Ground contact shadow
    c.shadow_rect(5, 43, 28, 46)

    # Clean tiered granite pedestal plinth
    # Bottom wide step (x=5..26, y=40..44)
    c.box(5, 40, 26, 44, stone[0], stone[3])
    c.hline(6, 25, 41, stone[6])
    c.hline(6, 25, 42, stone[4])
    c.hline(6, 25, 43, stone[2])

    # Main granite pedestal block (x=7..24, y=27..40) with 4px 3/4 top plane (y=27..30)
    c.box(7, 27, 24, 40, stone[0], stone[4])
    c.rect(8, 28, 23, 30, stone[5])
    c.rect(8, 28, 15, 29, stone[6])   # sunlit top-left granite surface
    c.rect(11, 29, 22, 30, stone[3])  # statue base cast shadow on plinth top
    c.hline(8, 23, 31, white[5])      # crisp sunlit front granite bevel
    c.rect(8, 32, 23, 39, conc[4])
    c.vline(8, 32, 39, conc[5])
    c.vline(23, 32, 39, conc[2])
    c.hline(8, 23, 39, conc[2])

    # Inlaid bronze memorial dedication plaque on plinth front
    c.box(10, 34, 21, 38, cha[0], cha[2])
    c.hline(11, 20, 35, yel[4])
    c.hline(12, 19, 36, cream[4])

    # Verdigris-bronze seated reading figure + sculpted chair (y=5..29)
    # Sculpted bronze bench/chair seat & side armrests on plinth (x=9..22, y=19..29)
    c.box(9, 20, 22, 29, mid[0], mid[2])
    c.vline(10, 20, 27, mid[4])       # sunlit left bronze armrest
    c.vline(21, 20, 27, mid[1])       # shaded right bronze armrest

    # Draped academic coat/skirt & seated knees extending forward (x=11..20, y=19..29)
    c.rect(11, 20, 20, 28, mid[2])
    # Left leg & knee fold (sunlit verdigris)
    c.rect(12, 20, 15, 27, mid[3])
    c.vline(13, 20, 26, teal[4])
    c.set(13, 20, teal[5])
    # Right leg & knee fold
    c.rect(16, 20, 19, 27, mid[2])
    c.vline(17, 21, 26, mid[4])
    c.vline(15, 21, 27, mid[1])       # deep drapery fold between knees
    # Bronze shoes peeking out at front of plinth top (y=28..29)
    c.rect(12, 28, 14, 29, cha[1])
    c.set(13, 28, teal[4])
    c.rect(17, 28, 19, 29, cha[1])
    c.set(17, 28, mid[3])

    # Sculpted sloped shoulders & academic gown torso (organic silhouette, NOT boxy!)
    c.hline(13, 18, 11, mid[0])
    c.rect(12, 12, 19, 18, mid[3])
    c.vline(11, 13, 17, mid[0])
    c.vline(20, 13, 17, mid[0])
    # Left curved arm & sunlit shoulder patina
    c.vline(12, 12, 16, teal[4])
    c.set(12, 12, teal[5])
    c.set(13, 12, teal[5])
    # Right arm in bronze shadow
    c.vline(19, 12, 16, mid[2])
    # Coat collar & lapel V-fold
    c.set(15, 12, cha[2])
    c.set(16, 12, cha[2])
    c.set(15, 13, mid[1])

    # Open angled bronze book held in hands over lap (x=11..20, y=15..19)
    c.hline(12, 19, 15, mid[0])
    c.rect(12, 16, 15, 18, teal[5])   # sunlit left open page
    c.rect(16, 16, 19, 18, mid[5])    # right open page
    c.set(17, 16, mid[6])
    c.vline(15, 16, 18, cha[2])       # center spine crease
    c.hline(11, 20, 19, cha[1])       # lower book cover & bronze hands
    c.set(11, 17, teal[4])            # left bronze hand holding cover
    c.set(20, 17, mid[3])             # right bronze hand

    # Organic rounded scholar head & hair bowed gently over book (x=13..18, y=5..11)
    c.hline(14, 17, 5, mid[0])        # rounded top crown (chamfered corners!)
    c.hline(14, 17, 6, teal[5])       # sunlit verdigris crown
    c.rect(13, 7, 18, 9, mid[3])
    c.vline(13, 6, 9, mid[0])         # left head contour
    c.vline(18, 6, 9, mid[0])         # right head contour
    c.rect(14, 7, 15, 8, teal[4])     # sculpted hair wave / temple highlight
    c.hline(14, 17, 9, mid[4])        # downward-reading brow & cheek
    c.set(15, 8, mid[1])              # gentle downcast eye crease
    c.set(17, 8, mid[1])
    c.hline(14, 17, 10, mid[2])       # tapered chin
    c.set(13, 10, CLEAR)
    c.set(18, 10, CLEAR)
    c.hline(14, 17, 11, mid[1])       # chin shadow over collar

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c09-flagpole-trio (2x4 = 32x64, Class C)
# White campus flagpole on stepped concrete base flying colorful school and
# national pennants in the breeze
# ---------------------------------------------------------------------------
def gen_flagpole_trio() -> Canvas:
    c = Canvas(32, 64)
    conc = R["concrete"]
    cwhite = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    yel = R["yellow"]
    blue = R["blue"]
    navy = R["navy"]
    red = R["red"]
    teal = R["teal"]

    # Ground contact shadow
    c.shadow_rect(4, 58, 28, 62)

    # Stepped schoolyard concrete flagpole podium base (x=4..25, y=49..60)
    # Lower wide tier (y=55..60)
    c.box(4, 55, 25, 60, conc[0], conc[3])
    c.rect(5, 56, 24, 57, conc[5])
    c.hline(5, 24, 57, conc[6])
    c.hline(5, 24, 58, conc[3])
    c.hline(5, 24, 59, conc[2])

    # Upper podium block holding the 3 mast collars (x=5..24, y=49..55)
    c.box(5, 49, 24, 55, conc[0], conc[4])
    c.rect(6, 50, 23, 51, conc[6])    # 3/4 flat concrete top
    c.hline(6, 23, 52, white[5])      # sunlit front edge
    c.rect(6, 53, 23, 54, conc[3])
    # Brass emblem plaque centered on concrete base front
    c.rect(12, 53, 17, 54, yel[3])
    c.set(13, 53, yel[5])

    # Three steel mast base sockets on the podium top (x=7, x=13, x=19)
    for px in (7, 13, 19):
        c.rect(px - 1, 48, px + 2, 51, steel[2])
        c.hline(px, px + 1, 48, steel[5])

    # Left flanking pole (x=7..8, y=13..49)
    c.vline(7, 13, 49, white[6])
    c.vline(8, 13, 49, cwhite[2])
    c.set(7, 12, yel[5])              # gold ball finial
    c.set(8, 12, yel[3])
    c.set(6, 39, steel[4])            # halyard cleat

    # Right flanking pole (x=19..20, y=13..49)
    c.vline(19, 13, 49, white[6])
    c.vline(20, 13, 49, cwhite[2])
    c.set(19, 12, yel[5])
    c.set(20, 12, yel[3])
    c.set(18, 39, steel[4])

    # Left flag (crimson & gold school crest flag fluttering right: x=9..17, y=15..22)
    # Placed cleanly between left pole (7..8) and right pole (19..20), behind center pole!
    for fx in range(9, 18):
        wy = 1 if ((fx - 9) // 3) % 2 == 1 else 0
        c.vline(fx, 15 + wy, 21 + wy, red[3] if wy == 0 else red[2])
        c.set(fx, 15 + wy, yel[4])    # gold top trim
        c.set(fx, 21 + wy, red[1])    # bottom edge
    c.rect(10, 17, 11, 19, yel[5])    # school crest on left flag

    # Center tallest main flagpole (x=13..14, y=3..49) — drawn over left flag tip!
    c.vline(13, 3, 49, white[6])
    c.vline(14, 3, 49, cwhite[2])
    c.vline(15, 6, 47, cwhite[1])     # taut halyard rope line
    c.set(12, 37, steel[4])           # center cleat
    # Gleaming brass finial orb at y=1..2
    c.rect(13, 1, 14, 2, yel[4])
    c.set(13, 1, yel[5])

    # Main top national-style flag flying proudly from center mast (x=15..28, y=4..12)
    for fx in range(15, 29):
        dx = fx - 15
        wy = 1 if (dx in (3, 4, 5, 10, 11, 12)) else 0
        shade = white[6] if wy == 0 else cwhite[4]
        c.vline(fx, 4 + wy, 11 + wy, shade)
        c.set(fx, 4 + wy, cwhite[0])  # crisp top cloth contour
        c.set(fx, 11 + wy, cwhite[0]) # crisp bottom cloth contour
    c.vline(28, 5, 12, cwhite[0])
    # Crisp red/blue center taegeuk/emblem disc + corner trigram accents
    c.rect(20, 6, 23, 8, red[3])
    c.rect(20, 8, 23, 9, blue[3])
    c.set(21, 7, red[4])
    c.set(22, 8, blue[4])
    for tx, ty in ((17, 6), (25, 6), (17, 10), (25, 10)):
        c.set(tx, ty, navy[1])

    # Right university pennant flag flying right from right mast (x=21..30, y=15..22)
    for dx in range(0, 10):
        fx = 21 + dx
        half_h = max(0, 3 - (dx * 3) // 9)
        wy = 1 if (dx in (3, 4, 5, 9)) else 0
        cy = 18 + wy
        y0, y1 = cy - half_h, cy + half_h
        col = navy[3] if wy == 0 else navy[2]
        c.vline(fx, y0, y1, col)
        c.set(fx, y0, teal[4])        # bright teal-gold top piping
        if y1 > y0:
            c.set(fx, y1, navy[0])
    # Gold chevron emblem near hoist of university pennant
    c.vline(22, 17, 19, yel[5])
    c.set(23, 18, yel[4])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c09-campus-bench-tbl (3x2 = 48x32, Class A)
# Warm cedar campus lawn picnic table with attached benches, scattered college
# textbooks, and iced-coffee cups
# ---------------------------------------------------------------------------
def gen_campus_bench_tbl() -> Canvas:
    c = Canvas(48, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    steel = R["steel"]
    white = R["white"]
    cream = R["cream"]
    blue = R["blue"]
    navy = R["navy"]
    red = R["red"]
    green = R["green"]
    org = R["orange"]

    # Ground contact shadow
    c.shadow_rect(4, 25, 45, 30)

    # Rear attached bench visible behind tabletop (x=7..40, y=6..10, darker for 3/4 depth)
    c.box(7, 6, 40, 10, wood[0], cedar[3])
    c.hline(8, 39, 7, cedar[4])
    c.hline(8, 39, 8, cedar[3])
    c.hline(8, 39, 9, wood[2])

    # Galvanized/dark-steel under-frame legs & diagonal A-braces (y=18..29)
    for lx in (10, 35):
        c.rect(lx, 18, lx + 2, 28, steel[1])
        c.vline(lx + 1, 18, 28, steel[3])
    # Cross stretcher bar under table
    c.hline(9, 38, 22, steel[1])

    # Class A main warm-cedar tabletop (strictly rectangular x=6..41, y=8..19)
    # 8px flat 3/4 top surface (y=9..16) + 1px front highlight (y=17) + 2px front apron (y=18..19)
    c.box(6, 8, 41, 19, wood[0], cedar[4])
    # Three horizontal cedar planks on top plane
    c.rect(7, 9, 40, 11, cedar[5])
    c.hline(7, 40, 11, cedar[2])      # plank gap 1
    c.rect(7, 12, 40, 14, cedar[5])
    c.hline(7, 40, 14, cedar[2])      # plank gap 2
    c.rect(7, 15, 40, 16, cedar[4])
    # Subtle woodgrain knots & warm sunlit left-top highlights
    for gx, gy in ((10, 10), (16, 13), (28, 10), (35, 15)):
        c.hline(gx, gx + 3, gy, cedar[6])
    for kx, ky in ((14, 15), (27, 13), (37, 10)):
        c.set(kx, ky, cedar[3])
    # Crisp 1px front lip + 2px front timber edge + eave shadow onto legs
    c.hline(7, 40, 17, cedar[6])
    c.hline(7, 40, 18, cedar[2])
    c.hline(7, 40, 19, wood[1])

    # Front attached bench (x=3..44, y=20..26, lower & brighter in 3/4 foreground)
    # 4px top seat plane (y=21..23) + front lip (y=24) + front edge (y=25)
    c.box(3, 20, 44, 26, wood[0], cedar[4])
    c.hline(4, 43, 21, cedar[5])
    c.hline(4, 43, 22, cedar[2])      # center plank split
    c.hline(4, 43, 23, cedar[5])
    c.hline(4, 30, 23, cedar[6])      # sunlit highlight
    c.hline(4, 43, 24, cedar[3])      # front thickness
    c.hline(4, 43, 25, wood[1])
    # Front bench foot posts touching ground (y=26..29)
    for fx in (8, 37):
        c.rect(fx, 26, fx + 2, 29, wood[0])
        c.vline(fx + 1, 26, 28, steel[4])

    # --- College props scattered on tabletop ---
    # 1) Open college textbook on left (x=10..18, y=10..15)
    c.box(10, 10, 18, 15, navy[1], white[6])
    c.vline(14, 11, 14, cream[3])     # center book gutter
    c.hline(11, 13, 12, blue[4])      # chart header
    c.hline(11, 13, 13, steel[4])     # text lines
    c.hline(15, 17, 12, steel[4])
    c.hline(15, 16, 13, red[3])       # highlighted line

    # 2) Stacked colorful textbooks center-right (x=22..29, y=9..15)
    # Bottom green textbook
    c.box(22, 11, 29, 15, green[1], green[3])
    c.hline(23, 28, 12, green[4])
    c.hline(23, 28, 14, cream[5])     # white page block edge
    # Upper slightly rotated crimson handbook
    c.box(23, 9, 28, 13, red[1], red[3])
    c.hline(24, 27, 10, red[4])
    c.hline(24, 27, 12, white[5])

    # 3) Two takeaway iced-coffee cups with dome lids & straws!
    # Cup A (iced americano, x=33..36, y=8..15)
    c.rect(33, 11, 36, 15, wood[1])
    c.rect(34, 11, 35, 14, wood[3])
    c.set(34, 12, cedar[5])           # ice cube glint
    c.hline(33, 36, 10, white[6])     # clear dome lid rim
    c.hline(34, 35, 9, R["coolwhite"][4])
    c.set(35, 8, green[4])            # green straw tip
    c.set(35, 7, green[5])

    # Cup B (crisp white-cup iced latte with blue sleeve beside open book, x=19..21, y=10..16)
    c.rect(19, 12, 21, 16, R["coolwhite"][1])
    c.set(20, 13, white[6])
    c.set(20, 14, blue[4])            # campus cafe blue cup sleeve
    c.set(20, 15, white[5])
    c.hline(19, 21, 11, white[6])     # dome lid
    c.set(20, 10, org[4])             # orange straw
    c.set(21, 9, org[5])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c09-incinerator-shed (3x2 = 48x32, Class A)
# Weathered outdoor schoolyard utility locker/box storing garden hoses, rakes,
# chalk bags, and watering cans
# ---------------------------------------------------------------------------
def gen_incinerator_shed() -> Canvas:
    c = Canvas(48, 32)
    kaw = R["kawara"]
    tile = R["tile"]
    steel = R["steel"]
    kuro = R["kuro"]
    cha = R["cha"]
    cedar = R["cedar"]
    wood = R["wood"]
    white = R["white"]
    cwhite = R["coolwhite"]
    blue = R["blue"]
    green = R["green"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow
    c.shadow_rect(4, 26, 46, 30)

    # Main schoolyard outdoor utility storage locker (strictly vertical x=4..37, y=5..28)
    # Class A 7px deep 3/4 corrugated metal sloped lid/roof (y=5..11) + 1px drip lip (y=12)
    c.box(3, 5, 38, 12, kuro[1], kaw[5])
    c.rect(4, 6, 37, 11, kaw[5])
    # Corrugated roof ribs running front-to-back + subtle weathered rust spots
    for rx in range(5, 37, 3):
        c.vline(rx, 6, 11, kaw[6])
        if rx + 1 <= 36:
            c.vline(rx + 1, 6, 11, kaw[4])
    c.hline(4, 37, 6, kaw[4])
    c.set(11, 8, cha[3])              # subtle weathered patina spot
    c.set(28, 9, cha[4])
    c.hline(4, 37, 11, kaw[7])        # bright front roof lip
    c.hline(4, 37, 12, kaw[2])        # front roof fascia

    # Locker cabinet body (x=4..37, y=13..28)
    c.box(4, 13, 37, 28, kuro[0], tile[3])
    c.hline(5, 36, 13, kuro[1])       # 1px eave shadow under roof overhang
    # Bottom concrete/steel base rail
    c.hline(5, 36, 27, steel[2])

    # Left door (closed weathered blue-grey steel door: x=5..19, y=14..26)
    c.box(5, 14, 19, 26, tile[0], tile[3])
    c.vline(6, 15, 25, tile[4])       # sunlit left edge
    # Louvered ventilation slats
    for vy in (16, 18, 20):
        c.hline(8, 16, vy, tile[1])
        c.hline(8, 16, vy + 1, tile[4])
    # Yellow equipment label plaque + chrome latch handle
    c.rect(8, 23, 12, 24, yel[4])
    c.vline(17, 19, 22, steel[6])
    c.set(14, 25, cha[3])             # tiny rust fleck near bottom

    # Right compartment (open utility bay revealing rakes, chalk bags & hose: x=20..36, y=14..26)
    c.box(20, 14, 36, 26, kuro[0], kuro[1])
    c.hline(21, 35, 25, wood[2])      # wooden floor slat inside locker

    # 1) Two plump white/blue field-marking chalk bags stacked inside left-bottom (x=21..27, y=20..25)
    # Bottom sack
    c.box(21, 22, 27, 25, cwhite[1], white[5])
    c.hline(22, 26, 23, blue[3])      # blue stripe on chalk bag
    # Top sack
    c.box(21, 19, 27, 22, cwhite[1], white[6])
    c.hline(23, 25, 20, red[3])       # red stripe

    # 2) Standing garden rake & yard broom leaning inside center (x=28..31, y=15..25)
    c.vline(28, 15, 25, cedar[5])     # wooden rake shaft
    c.hline(26, 30, 15, org[4])       # bright orange leaf-rake tine head
    c.hline(26, 30, 16, org[3])
    c.vline(30, 16, 25, cedar[4])     # second wooden tool handle
    c.rect(29, 23, 31, 25, R["straw"][4])  # straw broom head at bottom

    # 3) Coiled green garden hose hung on right interior hook (x=31..35, y=16..23)
    c.ellipse_fill(33.0, 19.5, 2.3, 3.2, green[2])
    c.ellipse_fill(33.0, 19.5, 1.4, 2.1, green[4])
    c.rect(32, 18, 34, 20, kuro[1])   # open center of hose coil
    c.set(33, 16, steel[5])           # wall hook
    c.set(32, 22, yel[4])             # brass hose nozzle

    # 4) Classic bright-red metal/plastic watering can sitting beside right wall (x=38..45, y=18..28)
    # Can cylindrical body
    c.box(38, 20, 43, 28, red[0], red[3])
    c.hline(39, 42, 20, red[5])       # 3/4 ellipse top rim
    c.rect(39, 21, 42, 21, kuro[1])   # open top fill hole
    c.vline(39, 22, 27, red[4])       # sunlit left highlight
    # Top arch carry handle
    c.hline(39, 42, 18, red[4])
    c.set(38, 19, red[2])
    c.set(43, 19, red[2])
    # Angled spout & brass rose sprinkler head on right
    c.line(43, 26, 45, 22, red[0])    # crisp underside contour
    c.line(43, 25, 45, 21, red[3])
    c.line(43, 24, 45, 20, red[4])
    c.box(44, 18, 46, 21, R["cha"][1], yel[4])
    c.set(45, 19, yel[5])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c09-campus-banner-st (4x3 = 64x48, Class C)
# Festive blue-and-yellow university festival welcome truss arch strung with
# pennant flags and bold banner
# ---------------------------------------------------------------------------
_TINY_FONT_5X6: dict[str, tuple[str, ...]] = {
    "W": (
        "#...#",
        "#...#",
        "#.#.#",
        "#.#.#",
        "##.##",
        "#...#",
    ),
    "E": (
        "####",
        "#...",
        "###.",
        "#...",
        "#...",
        "####",
    ),
    "L": (
        "#...",
        "#...",
        "#...",
        "#...",
        "#...",
        "####",
    ),
    "C": (
        ".###",
        "#...",
        "#...",
        "#...",
        "#...",
        ".###",
    ),
    "O": (
        ".##.",
        "#..#",
        "#..#",
        "#..#",
        "#..#",
        ".##.",
    ),
    "M": (
        "#...#",
        "##.##",
        "#.#.#",
        "#...#",
        "#...#",
        "#...#",
    ),
}


def _draw_truss_column(c: Canvas, x0: int, y0: int, y1: int) -> None:
    """Draw a 6px-wide Class C 3/4 aluminum lattice box-truss tower."""
    steel = R["steel"]
    # Rear depth chord (offset 1px inner/darker)
    c.vline(x0 + 2, y0, y1, steel[2])
    c.vline(x0 + 4, y0, y1, steel[1])
    # Diagonal zig-zag bracing
    direction = 1
    y = y0 + 1
    while y < y1 - 1:
        y_next = min(y1 - 1, y + 4)
        if direction == 1:
            c.line(x0 + 1, y, x0 + 4, y_next, steel[4])
        else:
            c.line(x0 + 4, y, x0 + 1, y_next, steel[3])
        c.hline(x0 + 1, x0 + 4, y, steel[3])
        direction *= -1
        y = y_next
    # Crisp vertical front tubular chords (bright left, shaded right)
    c.vline(x0, y0, y1, steel[2])
    c.vline(x0 + 1, y0, y1, steel[6])
    c.vline(x0 + 5, y0, y1, steel[5])


def gen_campus_banner_st() -> Canvas:
    c = Canvas(64, 48)
    steel = R["steel"]
    kuro = R["kuro"]
    blue = R["blue"]
    navy = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    teal = R["teal"]
    white = R["white"]

    # Ground contact shadows ONLY under left & right truss towers (open walkway center!)
    c.shadow_rect(3, 41, 16, 46)
    c.shadow_rect(48, 41, 61, 46)
    # Subtle faint overhead banner drop-shadow band on ground? Keep walkway crisp & open!

    # Left & Right weighted ballast base plates (3/4 top surface + yellow/dark safety stripes)
    for bx in (4, 49):
        c.box(bx, 39, bx + 10, 45, kuro[0], steel[3])
        c.rect(bx + 1, 40, bx + 9, 41, steel[5])
        c.hline(bx + 1, bx + 9, 41, steel[6])
        # Safety hazard stripes along front face (y=42..44)
        for sx in range(bx + 1, bx + 10):
            stripe = yel[4] if ((sx - bx) // 2) % 2 == 0 else kuro[1]
            c.vline(sx, 42, 44, stripe)
        # Orange sandbag weights resting on back of base plate
        c.rect(bx + 1, 38, bx + 3, 40, org[3])
        c.set(bx + 2, 38, org[4])

    # Left & Right vertical aluminum box-truss columns (x=6..11 and x=51..56, y=6..40)
    _draw_truss_column(c, 6, 6, 40)
    _draw_truss_column(c, 51, 6, 40)

    # Top horizontal spanning box-truss header beam (x=5..58, y=4..9)
    c.box(5, 4, 58, 9, steel[1], steel[2])
    # Top 3/4 chord highlights & diagonal truss web lacing
    c.hline(6, 57, 4, steel[4])
    c.hline(6, 57, 5, steel[6])       # sunlit upper front tube
    for tx in range(7, 55, 6):
        c.line(tx, 6, tx + 3, 8, steel[5])
        c.line(tx + 3, 8, tx + 6, 6, steel[3])
    c.hline(6, 57, 9, steel[5])       # lower horizontal chord

    # Little festive rooftop corner flags atop truss corners (x=7 and x=55, y=1..4)
    for fx, fcol, out_col in ((7, yel[4], yel[1]), (55, blue[4], navy[0])):
        c.vline(fx, 1, 4, steel[5])
        c.hline(fx + 1, fx + 4, 1, out_col)
        c.hline(fx + 1, fx + 3, 2, yel[5] if fcol == yel[4] else blue[5])
        c.hline(fx + 1, fx + 2, 3, fcol)

    # Vertical festive side banners hanging down front of left & right truss columns (y=19..34)
    for sx, is_left in ((7, True), (52, False)):
        c.box(sx, 19, sx + 3, 33, navy[0], yel[4] if is_left else blue[3])
        c.hline(sx + 1, sx + 2, 20, yel[5] if is_left else yel[4])
        for dot_y in (23, 26, 29):
            c.hline(sx + 1, sx + 2, dot_y, blue[2] if is_left else yel[5])
        # Swallowtail V-notch bottom
        c.set(sx + 1, 34, yel[3] if is_left else blue[2])
        c.set(sx + 2, 34, CLEAR)
        _draw_truss_column_touchup = sx  # sits cleanly on truss face

    # Bold royal-blue & golden-yellow main WELCOME banner (x=11..52, y=9..19)
    c.box(11, 9, 52, 19, navy[0], blue[2])
    # Gold top & bottom festive border trim
    c.hline(12, 51, 10, yel[4])
    c.hline(12, 36, 10, yel[5])
    c.hline(12, 51, 18, yel[3])
    # Inner royal blue field gradient
    c.rect(12, 11, 51, 14, blue[3])
    c.rect(12, 15, 51, 17, blue[2])
    # Grommet ties attaching banner to truss
    for gx in (13, 22, 31, 41, 50):
        c.set(gx, 9, steel[6])

    # Crisp 5x6 pixel "WELCOME" lettering centered on banner (y=11..16)
    word = "WELCOME"
    total_w = sum(len(_TINY_FONT_5X6[ch][0]) for ch in word) + (len(word) - 1)
    cur_x = 32 - total_w // 2
    for ch in word:
        glyph = _TINY_FONT_5X6[ch]
        gw = len(glyph[0])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    # Drop shadow first
                    c.set(cur_x + gx + 1, 12 + gy, navy[0])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    col = white[6] if gy < 3 else yel[5]
                    c.set(cur_x + gx, 11 + gy, col)
        cur_x += gw + 1

    # Festive golden star/rosette accents flanking "WELCOME"
    for rx in (13, 50):
        c.set(rx, 14, yel[5])
        c.set(rx, 13, org[4])
        c.set(rx, 15, org[4])

    # Graceful string of colorful pennant bunting flags draped under the banner (x=12..51, y=20..24)
    bunting_cols = [yel[4], red[3], teal[4], white[6], org[4], blue[4], yel[5]]
    for idx, px in enumerate(range(13, 50, 4)):
        # Catenary sag: middle flags hang 1-2px lower
        dist_center = abs(px + 1 - 32)
        sag = 2 if dist_center < 8 else (1 if dist_center < 15 else 0)
        by = 20 + sag
        bcol = bunting_cols[idx % len(bunting_cols)]
        c.hline(px - 1, px + 3, by - 1, c_cord := white[4])
        c.hline(px, px + 2, by, bcol)
        c.hline(px, px + 1, by + 1, bcol)
        c.set(px + 1, by + 2, bcol)

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c09-flowerbed-school (3x2 = 48x32, Class C)
# Low red-brick schoolyard garden planter bursting with blooming spring tulips,
# green foliage, and wooden plant tags
# ---------------------------------------------------------------------------
def _draw_tulip(
    c: Canvas,
    tx: int,
    ty: int,
    ramp: list[tuple[int, int, int, int]],
) -> None:
    """Draw a jewel-crisp 3x4 cupped tulip blossom + green stem & pointed leaf."""
    fol = R["foliage"]
    # Stem reaching into foliage tuft
    c.vline(tx, ty + 3, ty + 6, fol[2])
    c.set(tx - 1, ty + 5, fol[5])
    # 3-petal tulip cup (3px wide x 4px tall) with colored contour so light tulips pop!
    hi = ramp[-1]
    mid = ramp[-2]
    sh = ramp[-3]
    dk = ramp[1]
    c.set(tx - 1, ty, hi)             # left sunlit petal tip
    c.set(tx + 1, ty, mid)            # right petal tip
    c.set(tx, ty, sh)                 # inner cup center
    c.set(tx - 1, ty + 1, hi)
    c.set(tx, ty + 1, mid)
    c.set(tx + 1, ty + 1, sh)
    c.set(tx - 1, ty + 2, sh)
    c.set(tx, ty + 2, mid)
    c.set(tx + 1, ty + 2, dk)         # shaded bottom-right cup contour
    c.set(tx, ty + 3, dk)             # cup base calyx


def gen_flowerbed_school() -> Canvas:
    c = Canvas(48, 32)
    brick = R["brick"]
    stone = R["stone"]
    cream = R["cream"]
    soil = R["soil"]
    fol = R["foliage"]
    moss = R["moss"]
    cedar = R["cedar"]
    red = R["red"]
    yel = R["yellow"]
    pink = R["pink"]
    org = R["orange"]
    white = R["white"]

    # Ground contact shadow
    c.shadow_rect(3, 26, 46, 30)

    # Low rectangular red-brick raised planter (strictly vertical outer walls x=3..44, y=11..28)
    # Back coping rim (y=11..12)
    c.box(3, 11, 44, 28, brick[0], soil[1])
    c.hline(4, 43, 11, stone[5])
    c.hline(4, 43, 12, brick[3])

    # Rich dark garden soil bed inside planter (x=6..41, y=13..20)
    c.rect(6, 13, 41, 20, soil[1])
    for sx in range(7, 41, 3):
        c.set(sx, 18 + (sx % 2), soil[0])
        c.set(sx + 1, 17, soil[2])

    # Left & Right 2px brick side rim tops (strictly vertical x=4..5 and x=42..43)
    c.rect(4, 12, 5, 20, stone[5])
    c.vline(4, 12, 20, stone[6])
    c.rect(42, 12, 43, 20, stone[4])

    # Front sun-lit brick/limestone coping ledge (y=20..21) + 6px red-brick front wall (y=22..27)
    c.hline(4, 43, 20, stone[5])
    c.hline(4, 34, 20, stone[6])
    c.hline(4, 43, 21, cream[5])      # crisp 1px front coping lip
    c.brick_fill(4, 22, 43, 27, course_h=3, brick_w=5, seed=7)
    c.hline(4, 43, 22, brick[2])      # subtle under-coping shadow
    # Charming schoolyard moss accent near bottom-left & right bricks
    c.hline(5, 8, 27, moss[2])
    c.set(6, 26, moss[3])
    c.hline(39, 41, 27, moss[2])

    # Lush multi-layered green foliage clusters filling the bed (y=10..19)
    leaf_clusters = [
        (9, 15, 4, 3),
        (14, 14, 4, 3),
        (20, 15, 5, 3),
        (26, 14, 5, 3),
        (32, 15, 4, 3),
        (38, 15, 4, 3),
    ]
    for cx, cy, rx, ry in leaf_clusters:
        c.ellipse_fill(cx, cy, rx, ry, fol[2])
        c.ellipse_fill(cx - 0.5, cy - 0.5, rx - 1, ry - 0.8, fol[4])
    # Pointed tulip leaf blades arching organically (some cascading 1px over front coping!)
    blades = [
        (7, 17, 6, 13, fol[5]),
        (11, 18, 12, 13, fol[4]),
        (18, 18, 17, 12, fol[5]),
        (22, 19, 24, 14, fol[4]),
        (28, 18, 27, 12, fol[5]),
        (31, 19, 32, 21, fol[4]),     # gentle leaf tip draping over front rim
        (12, 19, 11, 21, fol[3]),     # second draping leaf tip
        (36, 18, 35, 13, fol[5]),
        (40, 17, 41, 13, fol[4]),
    ]
    for x0, y0, x1, y1, lcol in blades:
        c.line(x0, y0, x1, y1, lcol)
        c.set(x1, y1, fol[6] if lcol == fol[5] else fol[5])

    # Two cute wooden T-shaped school botany name tags planted in front soil
    for tag_x in (15, 33):
        c.vline(tag_x + 1, 17, 19, cedar[2])
        c.box(tag_x, 15, tag_x + 3, 17, cedar[2], cream[5])
        c.hline(tag_x + 1, tag_x + 2, 16, cedar[4])

    # Bursting spring tulip blossoms arranged in joyful natural clusters (back row + front row!)
    # Back row tulips (y=6..8)
    _draw_tulip(c, 9, 7, red)
    _draw_tulip(c, 14, 6, red)
    _draw_tulip(c, 19, 7, yel)
    _draw_tulip(c, 24, 5, yel)
    _draw_tulip(c, 29, 6, pink)
    _draw_tulip(c, 35, 7, pink)
    _draw_tulip(c, 39, 8, white)

    # Front row tulips (y=9..11, staggered horizontally for rich depth)
    _draw_tulip(c, 7, 11, org)
    _draw_tulip(c, 12, 10, red)
    _draw_tulip(c, 21, 10, yel)
    _draw_tulip(c, 27, 10, white)
    _draw_tulip(c, 37, 10, pink)

    return c


# ---------------------------------------------------------------------------
# Batch registry & 4x QA contact sheet builder
# ---------------------------------------------------------------------------
SPECS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mo2k-c09-school-gate-post", 2, 3, "A", gen_school_gate_post),
    ("mo2k-c09-campus-map-sign", 3, 3, "B", gen_campus_map_sign),
    ("mo2k-c09-bike-rack-campus", 4, 2, "C", gen_bike_rack_campus),
    ("mo2k-c09-campus-clock-twr", 2, 4, "A", gen_campus_clock_twr),
    ("mo2k-c09-statue-founder", 2, 3, "C", gen_statue_founder),
    ("mo2k-c09-flagpole-trio", 2, 4, "C", gen_flagpole_trio),
    ("mo2k-c09-campus-bench-tbl", 3, 2, "A", gen_campus_bench_tbl),
    ("mo2k-c09-incinerator-shed", 3, 2, "A", gen_incinerator_shed),
    ("mo2k-c09-campus-banner-st", 4, 3, "C", gen_campus_banner_st),
    ("mo2k-c09-flowerbed-school", 3, 2, "C", gen_flowerbed_school),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    card_w = 310
    card_h = 330
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 : c09_b09 (Campus Gate, Map Kiosk, Bikes, Clock Tower, Statue, Flagpole, Picnic, Truss, Tulips - 4x QA)",
        fill=(232, 234, 242, 255),
        font=font,
    )

    for idx, (sid, tw, th, fcls, im) in enumerate(rendered):
        r = idx // cols
        col = idx % cols
        cx0 = pad + col * (card_w + 12)
        cy0 = header_h + r * (card_h + 12)
        cx1 = cx0 + card_w - 1
        cy1 = cy0 + card_h - 1

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(40, 43, 58, 255), outline=(74, 80, 102, 255))

        up_w, up_h = im.width * scale, im.height * scale
        ix0 = cx0 + (card_w - up_w) // 2
        iy0 = cy0 + (card_h - 56 - up_h) // 2 + 8

        # Subtle 16px-tile checkerboard backdrop at 4x (64px tiles) + 1px sprite border
        tile_px = 16 * scale
        for ty in range(th):
            for tx in range(tw):
                chk = (50, 54, 72, 255) if (tx + ty) % 2 == 0 else (44, 48, 64, 255)
                bx0 = ix0 + tx * tile_px
                by0 = iy0 + ty * tile_px
                draw.rectangle([bx0, by0, bx0 + tile_px - 1, by0 + tile_px - 1], fill=chk)
        draw.rectangle([ix0 - 1, iy0 - 1, ix0 + up_w, iy0 + up_h], outline=(96, 104, 130, 255))

        up = im.resize((up_w, up_h), resample=Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (ix0, iy0))

        short_name = sid.replace("mo2k-c09-", "")
        draw.text((cx0 + 12, cy1 - 42), short_name, fill=(238, 240, 248, 255), font=font)
        draw.text(
            (cx0 + 12, cy1 - 24),
            f"{tw}x{th} Class {fcls} ({im.width}x{im.height}px)",
            fill=(164, 172, 196, 255),
            font=font,
        )

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH, format="PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, tw, th, fcls, fn in SPECS:
        canvas = fn()
        assert canvas.w == tw * 16 and canvas.h == th * 16, f"Bad size for {sid}"
        out_path = PIECES_DIR / f"{sid}.png"
        canvas.save(out_path)
        rendered.append((sid, tw, th, fcls, canvas.im))
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h}, Class {fcls})")
    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
