#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b10 (공장·창고·현장 바닥 소품 & 안전 디테일 10종)
Blank-slate 1-Pass object-gen-v2 pixel art generator locked 100% to fable-city.json.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in P.values()
    for c in ramp
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must not be in palette"


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int] | None):
        if 0 <= x < self.w and 0 <= y < self.h:
            if color is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: tuple[int, int, int, int], border: tuple[int, int, int, int]):
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, fill: tuple[int, int, int, int], outline: tuple[int, int, int, int] | None = None):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        inside = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
                    self.set(x, y, fill)
        if outline is not None:
            for (x, y) in inside:
                if (x - 1, y) not in inside or (x + 1, y) not in inside or (x, y - 1) not in inside or (x, y + 1) not in inside:
                    self.set(x, y, outline)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int] | None = None):
        col = color or P["asphalt"][0]
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    nx = (x - cx) / max(rx, 0.001)
                    ny = (y - cy) / max(ry, 0.001)
                    if nx * nx + ny * ny <= 1.0:
                        self.set(x, y, col)

    def verify_and_save(self, out_path: Path):
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(out_path)


# ---------------------------------------------------------------------------
# 1. mo2k-c18-fire-ext-cart (2x2 = 32x32, Form-Class C)
#    Bright-crimson industrial wheeled large-capacity fire-extinguisher
#    cylinder beside a red metal fire-sand bucket
# ---------------------------------------------------------------------------
def gen_fire_ext_cart() -> Canvas:
    c = Canvas(2, 2)
    red = P["red"]
    maple = P["maple"]
    st = P["steel"]
    ku = P["kuro"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    sw = P["straw"]

    # Ground contact shadows (left cart + right sand bucket)
    c.shadow_ellipse(10.5, 28.5, 8.2, 2.2, P["asphalt"][0])
    c.shadow_ellipse(24.0, 29.0, 6.2, 2.0, P["asphalt"][0])

    # --- LEFT: Wheeled Heavy Industrial 50kg Fire Extinguisher Cart ---
    # Rear cart push-handle frame (3/4 tubular arch behind cylinder)
    c.hline(6, 13, 2, st[3])
    c.hline(7, 12, 2, st[5])  # top highlight on chrome/steel push bar
    c.set(5, 3, st[2])
    c.set(14, 3, st[2])
    c.vline(5, 4, 11, st[1])
    c.vline(6, 3, 9, st[3])
    c.vline(14, 4, 11, st[1])
    c.vline(13, 3, 9, st[2])

    # Back right wheel (higher & darker for Class C 3/4 depth offset)
    c.rect(14, 21, 16, 26, ku[1])
    c.vline(16, 22, 25, ku[0])
    c.set(15, 23, st[3])

    # Main Crimson Pressurized Cylinder (x=6..14, y=7..27)
    # Body shading (vertical cylindrical shading)
    for y in range(9, 27):
        c.set(6, y, maple[0])
        c.set(7, y, red[2])
        c.set(8, y, red[4])
        c.set(9, y, red[5] if y < 18 else red[4])
        c.set(10, y, red[3])
        c.set(11, y, red[3])
        c.set(12, y, red[2])
        c.set(13, y, red[1])
        c.set(14, y, maple[0])
    # Rounded bottom base skirt of cylinder
    c.hline(6, 14, 27, maple[0])
    c.hline(7, 13, 26, red[1])
    c.hline(8, 11, 26, red[2])

    # 5px 3/4 Elliptical Top Dome Cap of Cylinder (y=6..10)
    c.hline(8, 12, 6, maple[1])
    c.hline(7, 13, 7, red[3])
    c.hline(8, 11, 7, red[5])  # specular dome sheen
    c.hline(7, 13, 8, red[4])
    c.set(8, 8, wh[5])  # glossy highlight dot
    c.set(6, 8, maple[0])
    c.set(14, 8, maple[0])
    c.hline(7, 13, 9, red[2])
    c.hline(8, 12, 10, red[1])  # collar seam shadow

    # Brass valve manifold, lever & pressure gauge dial on dome top (y=3..7)
    c.rect(9, 4, 11, 6, yl[3])
    c.set(9, 4, yl[5])
    c.hline(10, 13, 3, yl[4])  # squeeze discharge lever
    c.hline(11, 13, 4, ku[1])
    # Round mini pressure gauge (x=8..9, y=4..5)
    c.set(8, 4, wh[6])
    c.set(8, 5, P["green"][4])  # green 'charged' pressure zone

    # White/Yellow Industrial Safety Instruction Label Band (y=14..18)
    for y in range(14, 19):
        c.set(7, y, wh[3])
        c.set(8, y, wh[5])
        c.set(9, y, wh[6])
        c.set(10, y, wh[5])
        c.set(11, y, wh[4])
        c.set(12, y, wh[2])
    # Micro graphic on label: red flame badge + dark text lines
    c.rect(8, 15, 9, 17, red[3])
    c.set(8, 15, yl[4])
    c.hline(10, 11, 15, ku[1])
    c.hline(10, 11, 17, ku[2])
    # Yellow inspection tag hanging from neck
    c.rect(6, 11, 7, 12, yl[4])

    # Dark steel retaining bracket straps holding cylinder to cart
    c.hline(6, 14, 12, ku[1])
    c.hline(7, 10, 12, st[3])
    c.hline(6, 14, 22, ku[1])
    c.hline(7, 10, 22, st[3])

    # Front left rubber wheel (lower & brighter for 3/4 depth offset, x=2..6, y=22..29)
    c.rect(2, 23, 5, 28, ku[1])
    c.hline(3, 4, 22, ku[2])
    c.hline(3, 4, 29, ku[0])
    c.vline(2, 23, 28, ku[0])
    c.vline(5, 23, 28, ku[0])
    c.rect(3, 25, 4, 26, st[4])  # steel axle hub
    c.set(3, 25, st[6])
    # Front steel kickstand leg
    c.vline(12, 27, 29, st[2])
    c.hline(11, 13, 29, ku[0])

    # Coiled Black Rubber Hose & Flared Discharge Horn on side (x=14..17, y=10..24)
    c.line(12, 5, 16, 10, ku[1])
    c.vline(16, 10, 20, ku[0])
    c.vline(15, 11, 19, ku[2])
    # Flared black discharge horn nozzle pointed down-right
    c.rect(15, 20, 17, 23, ku[1])
    c.vline(17, 21, 24, ku[0])
    c.hline(15, 17, 24, ku[0])
    c.set(16, 21, ku[3])

    # --- RIGHT: Red Metal Fire-Sand Bucket ('FIRE SAND') + Scoop Shovel ---
    # Small scoop shovel sticking out of sand at top-right (x=26..29, y=10..16)
    c.line(26, 16, 28, 11, P["wood"][4])
    c.line(27, 16, 29, 11, P["wood"][2])
    c.hline(27, 29, 10, red[3])  # red D-grip handle
    c.set(28, 10, red[5])

    # Bucket tapered steel body (x=19..29, y=17..29)
    for y in range(18, 29):
        inset = 1 if y >= 25 else 0
        x0 = 19 + inset
        x1 = 29 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.set(x, y, maple[0])
            elif x <= x0 + 2:
                c.set(x, y, red[4] if x == x0 + 2 else red[3])
            elif x <= x0 + 5:
                c.set(x, y, red[3])
            elif x <= x1 - 2:
                c.set(x, y, red[2])
            else:
                c.set(x, y, red[1])
    c.hline(20, 28, 29, maple[0])

    # White stencil band on sand bucket (y=22..25)
    c.hline(20, 28, 22, wh[4])
    c.hline(20, 28, 23, wh[5])
    c.hline(20, 28, 24, wh[4])
    c.set(21, 23, red[3])
    c.set(23, 23, red[3])
    c.set(25, 23, red[3])
    c.set(27, 23, red[2])

    # 5px 3/4 Elliptical Open Top Rim of Bucket Filled with Dry Golden Sand (y=15..19)
    c.ellipse(24.0, 17.0, 5.2, 2.3, sw[4], maple[0])
    # Mounded golden sand texture inside rim
    c.hline(21, 27, 16, cr[4])
    c.hline(20, 28, 17, sw[4])
    c.hline(21, 26, 17, cr[5])
    c.set(22, 16, cr[6])
    c.set(25, 17, sw[3])
    c.set(23, 18, sw[2])
    # Curved 3/4 front lip highlight of red bucket rim (y=18..20)
    c.set(20, 18, red[4])
    c.set(28, 18, red[3])
    c.hline(21, 27, 19, red[4])
    c.hline(22, 24, 19, red[5])
    c.set(20, 19, maple[1])
    c.set(28, 19, maple[1])
    c.hline(21, 27, 20, maple[1])  # curved under-rim shadow
    # Wire bail handle resting across front of bucket (y=19..21)
    c.set(19, 18, st[4])
    c.set(29, 18, st[3])
    c.set(20, 20, st[5])
    c.set(28, 20, st[3])
    c.hline(21, 27, 21, st[4])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c18-cable-reel-orange (1x2 = 16x32, Form-Class C)
#    Heavy-duty safety-orange industrial extension-cord steel reel wound
#    with thick black jobsite power cable
# ---------------------------------------------------------------------------
def gen_cable_reel_orange() -> Canvas:
    c = Canvas(1, 2)
    org = P["orange"]
    ku = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]
    red = P["red"]
    asp = P["asphalt"]

    # Ground shadow
    c.shadow_ellipse(8.0, 28.5, 6.4, 2.0, asp[0])

    # Rear tubular support stand bar (offset higher & darker for Class C 3/4 depth)
    c.hline(4, 11, 25, ku[0])
    c.set(3, 24, st[1])
    c.set(12, 24, st[1])

    # Open tubular steel A-frame handle uprights (leaving transparent gap x=5..10, y=5..7!)
    c.vline(4, 4, 9, st[4])
    c.vline(3, 5, 9, ku[0])
    c.vline(11, 4, 9, st[2])
    c.vline(12, 5, 9, ku[0])
    c.hline(4, 11, 4, st[3])
    # Ergonomic molded black rubber carry grip centered on top bar (x=5..10, y=2..4)
    c.rect(5, 2, 10, 4, ku[1])
    c.hline(6, 9, 2, ku[3])
    c.hline(5, 10, 4, ku[0])

    # Rear Safety-Orange Steel Flange Rim (visible at right/top-right in 3/4 view! x=9..14, y=8..23)
    c.ellipse(9.6, 16.0, 4.6, 7.2, org[2], org[0])
    c.vline(13, 12, 20, org[3])

    # Thick Wound Black Jobsite Power Cable Coils between Front & Rear Orange Flanges (x=6..12, y=8..23)
    c.ellipse(8.3, 16.2, 4.6, 7.0, ku[1], ku[0])
    for y in range(10, 23):
        rib = ku[3] if (y % 2 == 0) else ku[1]
        c.set(11, y, rib)
        c.set(12, y, ku[2] if (y % 2 == 0) else ku[0])
    c.hline(6, 10, 9, ku[2])
    c.set(7, 9, ku[3])
    c.set(9, 9, ku[3])

    # Front Safety-Orange Stamped-Steel Circular Flange Disc (cx=6.5, cy=16.5, rx=4.8, ry=7.2)
    c.ellipse(6.5, 16.5, 4.8, 7.2, org[3], org[0])
    for y in range(10, 24):
        for x in range(2, 11):
            if c.get(x, y) == org[3]:
                if x + y < 21:
                    c.set(x, y, org[4])
                elif x + y > 25:
                    c.set(x, y, org[2])
    c.hline(4, 8, 10, org[5])
    c.vline(2, 13, 18, org[5])

    # Compact Center 4-Outlet Industrial Socket Hub on Front Orange Disc (x=4..8, y=14..19)
    c.box(4, 14, 8, 19, ku[1], ku[0])
    c.set(5, 15, yl[5])  # yellow splash-proof outlet 1
    c.set(7, 15, yl[4])  # yellow splash-proof outlet 2
    c.set(5, 17, yl[4])  # yellow splash-proof outlet 3
    c.set(7, 17, red[4])  # red thermal overload reset button

    # Winding crank knob protruding on front-left of orange disc (x=1..2, y=18..19)
    c.rect(1, 18, 2, 19, ku[2])
    c.set(1, 18, ku[4])

    # Front wide tubular steel stand legs (lower & brighter for 3/4 depth, y=23..29)
    c.line(4, 23, 2, 28, st[5])
    c.line(5, 23, 3, 28, st[2])
    c.line(9, 23, 11, 28, st[4])
    c.hline(2, 11, 28, st[4])
    c.hline(3, 10, 29, ku[0])
    # Black rubber anti-slip feet caps
    c.rect(1, 27, 2, 29, ku[1])
    c.set(1, 27, ku[3])
    c.rect(11, 27, 12, 29, ku[1])

    # Trailing heavy black cable lead & yellow industrial plug on floor (x=10..14, y=24..30)
    c.line(10, 23, 13, 28, ku[0])
    c.line(11, 24, 14, 28, ku[2])
    c.rect(12, 29, 14, 30, yl[4])
    c.set(12, 29, yl[5])
    c.set(14, 30, st[5])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c18-jerrycans-fuel (2x1 = 32x16, Form-Class C)
#    Row of rugged stamped-steel military/industrial fuel jerrycans in
#    crimson gasoline red, diesel yellow, and olive drab
# ---------------------------------------------------------------------------
def draw_single_jerrycan(c: Canvas, x0: int, y0: int, ramp: list, out_col: tuple, badge_col: tuple, has_spout: bool = False):
    st = P["steel"]
    ku = P["kuro"]
    # Width = 9px (x0..x0+8), Height = 13px (y0..y0+12)
    # 1. Top triple-bar stamped carry handle + 3/4 top shoulder cap (y0..y0+3, 4px deep top!)
    c.rect(x0 + 1, y0, x0 + 7, y0 + 3, ramp[3])
    c.hline(x0 + 1, x0 + 7, y0, out_col)
    c.vline(x0, y0 + 1, y0 + 3, out_col)
    c.vline(x0 + 8, y0 + 1, y0 + 3, out_col)
    # Handle grip cutout slot showing 3/4 depth
    c.hline(x0 + 3, x0 + 6, y0 + 1, out_col)
    c.hline(x0 + 2, x0 + 6, y0, ramp[4])
    # 3/4 top flat shoulder deck (y0+2..y0+3)
    c.hline(x0 + 1, x0 + 7, y0 + 2, ramp[4])
    c.hline(x0 + 1, x0 + 7, y0 + 3, ramp[5])  # crisp front 1px shoulder edge!
    # Angled screw/bayonet fuel filler cap on left shoulder (x0+1..x0+2, y0..y0+2)
    c.rect(x0 + 1, y0, x0 + 2, y0 + 1, st[5])
    c.set(x0 + 1, y0 + 2, st[2])
    if has_spout:
        # Clipped black flexible pouring nozzle across top
        c.line(x0 + 2, y0 + 1, x0 + 6, y0 - 1, ku[1])
        c.set(x0 + 7, y0 - 1, yl_tip := P["yellow"][4])

    # 2. Vertical Stamped-Steel Front Body (y0+4..y0+12)
    c.hline(x0 + 1, x0 + 7, y0 + 4, ramp[1])  # 1px eave shadow under top shoulder
    for y in range(y0 + 5, y0 + 12):
        c.set(x0, y, out_col)
        c.set(x0 + 1, y, ramp[4])
        for x in range(x0 + 2, x0 + 7):
            c.set(x, y, ramp[3] if x < x0 + 5 else ramp[2])
        c.set(x0 + 7, y, ramp[1])
        c.set(x0 + 8, y, out_col)
    c.hline(x0, x0 + 8, y0 + 12, out_col)
    c.vline(x0, y0 + 4, y0 + 12, out_col)
    c.vline(x0 + 8, y0 + 4, y0 + 12, out_col)

    # Iconic indented 'X' cross-stiffener stamping on front panel (x0+2..x0+6, y0+5..y0+10)
    c.box(x0 + 2, y0 + 5, x0 + 6, y0 + 10, ramp[2], ramp[1])
    c.line(x0 + 2, y0 + 5, x0 + 6, y0 + 9, ramp[4])
    c.line(x0 + 6, y0 + 5, x0 + 2, y0 + 9, ramp[4])
    c.set(x0 + 4, y0 + 7, ramp[5])  # center embossed diamond highlight
    # Hazard / ID stencil dot
    c.rect(x0 + 3, y0 + 6, x0 + 5, y0 + 6, badge_col)


def gen_jerrycans_fuel() -> Canvas:
    c = Canvas(2, 1)
    # Ground contact shadow across bottom row
    c.rect(2, 14, 30, 15, P["asphalt"][0])
    c.set(1, 14, P["asphalt"][1])
    c.set(30, 14, P["asphalt"][1])

    # Can 1 (Left, x=1..9, y=1..13): Crimson Gasoline Red
    draw_single_jerrycan(
        c, 1, 1,
        ramp=P["red"],
        out_col=P["maple"][0],
        badge_col=P["yellow"][4],
        has_spout=False,
    )

    # Can 2 (Center, x=11..19, y=2..14, stepped 1px forward for 3/4 staging!): Diesel Hazard Yellow
    draw_single_jerrycan(
        c, 11, 2,
        ramp=P["yellow"],
        out_col=P["wood"][0],
        badge_col=P["red"][3],
        has_spout=True,
    )

    # Can 3 (Right, x=21..29, y=1..13): Military/Industrial Olive Drab
    draw_single_jerrycan(
        c, 21, 1,
        ramp=P["moss"],
        out_col=P["foliage"][0],
        badge_col=P["white"][5],
        has_spout=False,
    )

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c18-work-light-tripod (2x3 = 32x48, Form-Class C)
#    Yellow telescoping construction tripod work light beaming twin dazzling
#    white LED floodlamp panels
# ---------------------------------------------------------------------------
def gen_work_light_tripod() -> Canvas:
    c = Canvas(2, 3)
    yl = P["yellow"]
    org = P["orange"]
    ku = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    red = P["red"]

    # Ground shadows under 3 tripod feet & coiled cable
    c.shadow_ellipse(16.0, 43.0, 12.0, 3.0, P["asphalt"][0])
    c.shadow_ellipse(19.0, 39.5, 4.0, 1.5, P["asphalt"][0])

    # --- TOP: Twin Dazzling White LED Floodlamp Panels (y=3..15) ---
    for lx in (3, 17):
        # 2px 3/4 Top Aluminum Heat-Sink Housing Cap (y=3..4)
        c.hline(lx + 1, lx + 10, 3, ku[2])
        c.hline(lx, lx + 11, 4, ku[3])
        # Cooling fin ticks on top cap
        for fx in range(lx + 2, lx + 10, 2):
            c.set(fx, 3, st[4])
        # Yellow protective corner bumper frame around floodlamp (lx..lx+11, y=4..14)
        c.box(lx, 5, lx + 11, 14, ku[1], ku[0])
        # Yellow corner roll-guards
        for cx_off in (0, 1, 10, 11):
            c.set(lx + cx_off, 5, yl[4])
            c.set(lx + cx_off, 14, yl[3])
        c.vline(lx, 5, 7, yl[4])
        c.vline(lx + 11, 5, 7, yl[3])
        c.vline(lx, 12, 14, yl[3])
        c.vline(lx + 11, 12, 14, yl[2])

        # Dazzling White COB LED Emitter Array Panel (lx+2..lx+9, y=6..13)
        c.rect(lx + 2, 6, lx + 9, 13, cw[4])
        c.rect(lx + 3, 7, lx + 8, 12, wh[6])
        # Specular glass sheen & crisp LED reflector grid
        c.hline(lx + 2, lx + 9, 9, cw[3])
        c.vline(lx + 5, 6, 13, cw[3])
        c.set(lx + 3, 7, wh[6])
        c.set(lx + 4, 7, gl[6])
        c.set(lx + 7, 8, yl[5])  # warm LED diode core glint
        c.set(lx + 4, 11, yl[5])
        c.set(lx + 7, 11, gl[6])

        # Mounting U-yoke bracket under each floodlamp (y=15..16)
        c.vline(lx + 3, 15, 16, ku[1])
        c.vline(lx + 8, 15, 16, ku[1])
        c.set(lx + 2, 10, red[4])  # side tilt locking knob in red

    # Horizontal Yellow Cross-Bar T-Mount (x=5..26, y=16..17)
    c.rect(5, 16, 26, 17, yl[3])
    c.hline(6, 25, 16, yl[5])
    c.hline(5, 26, 17, yl[2])
    c.set(4, 16, ku[1])
    c.set(27, 16, ku[1])
    c.set(4, 17, ku[0])
    c.set(27, 17, ku[0])

    # Black power splitter cables looping from lamps to mast junction box
    c.line(9, 15, 14, 20, ku[1])
    c.line(22, 15, 17, 20, ku[0])

    # --- CENTER: Telescoping Chrome & Yellow Mast Pole (x=14..17, y=18..35) ---
    # Upper chrome inner telescoping tube (y=18..22)
    for y in range(18, 23):
        c.set(15, y, st[6])
        c.set(16, y, st[3])
    # Upper locking collar clamp + red power switch box (y=22..24)
    c.rect(14, 22, 17, 24, ku[1])
    c.set(15, 22, ku[3])
    c.set(14, 23, red[4])  # red master switch

    # Mid & Lower yellow telescoping mast sections (y=25..38)
    for y in range(25, 39):
        c.set(14, y, ku[0])
        c.set(15, y, yl[5] if y < 30 else yl[4])
        c.set(16, y, yl[3] if y < 30 else yl[2])
        c.set(17, y, yl[0])
    # Mid twist-lock collar at y=30..31
    c.rect(14, 30, 17, 31, ku[1])
    c.set(15, 30, ku[3])

    # --- BOTTOM: 3-Legged Collapsible Tripod Base (Class C 3/4 depth offset, y=33..46) ---
    # Central sliding tripod hub collar at y=34..36
    c.rect(13, 34, 18, 36, ku[1])
    c.hline(14, 17, 34, ku[3])

    # 1. Rear-right tripod leg (shorter/higher & shaded darker for 3/4 perspective depth!)
    c.line(17, 35, 21, 39, yl[1])
    c.line(18, 35, 22, 39, ku[0])
    c.rect(21, 39, 23, 40, ku[1])  # rear rubber foot

    # Horizontal/angled steel spreader struts connecting legs to lower mast hub (y=39..40)
    c.rect(14, 38, 17, 40, ku[1])
    c.line(9, 40, 14, 39, st[3])
    c.line(22, 40, 17, 39, st[2])

    # 2. Front-left wide tripod leg (bright lit yellow, x=4..14, y=35..45)
    c.line(14, 35, 5, 44, yl[5])
    c.line(14, 36, 6, 44, yl[3])
    c.line(13, 35, 4, 44, ku[0])
    c.line(15, 36, 7, 44, yl[1])
    # Front-left heavy black rubber foot pad
    c.rect(3, 44, 6, 46, ku[1])
    c.hline(4, 5, 44, ku[3])
    c.hline(3, 6, 46, ku[0])

    # 3. Front-right wide tripod leg (x=17..27, y=35..45)
    c.line(17, 35, 26, 44, yl[4])
    c.line(17, 36, 25, 44, yl[2])
    c.line(18, 35, 27, 44, ku[0])
    # Front-right heavy black rubber foot pad
    c.rect(25, 44, 28, 46, ku[1])
    c.hline(26, 27, 44, ku[3])
    c.hline(25, 28, 46, ku[0])

    # Coiled black power extension cord winding down mast to floor at bottom-left
    for wy in (20, 26, 32):
        c.set(14, wy, ku[1])
        c.set(17, wy + 1, ku[0])
    c.ellipse(10.5, 44.0, 3.0, 1.4, ku[2], ku[0])
    c.rect(12, 44, 13, 45, yl[4])  # yellow power plug end

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c18-cardboard-bale-p (2x2 = 32x32, Form-Class A)
#    Tidy warehouse staging bundle of flattened corrugated shipping cartons
#    tied with twine beside clear stretch-wrap rolls
# ---------------------------------------------------------------------------
def gen_cardboard_bale_p() -> Canvas:
    c = Canvas(2, 2)
    cd = P["cedar"]
    wd = P["wood"]
    fw = P["floorwood"]
    cr = P["cream"]
    sw = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    ku = P["kuro"]

    # Ground shadow
    c.rect(3, 29, 30, 30, P["asphalt"][0])
    c.set(2, 29, P["asphalt"][1])

    # --- LEFT/MAIN: Class A Tidy Flattened Cardboard Carton Bundle on Wood Skid (x=2..21, y=7..29) ---
    # Strict orthogonal vertical sides x=2..21 (ZERO trapezoid, ZERO isometric side face!)

    # Low wooden warehouse skid base (x=2..21, y=26..29)
    c.rect(2, 26, 21, 29, wd[3])
    c.hline(2, 21, 26, wd[4])
    c.hline(2, 21, 29, wd[0])
    c.vline(2, 26, 29, wd[0])
    c.vline(21, 26, 29, wd[0])
    # Forklift entry cutouts in wooden skid
    c.rect(5, 27, 9, 28, wd[0])
    c.rect(14, 27, 18, 28, wd[0])
    c.rect(10, 27, 13, 28, wd[4])  # center wooden block

    # 1. Class A Deep Parallel 3/4 Top Plane (x=2..21, y=7..14 -> 8px deep!)
    c.box(2, 7, 21, 14, cd[4], wd[1])
    # Inner top kraft cardboard texture, flap seam lines & shipping sticker
    c.rect(3, 8, 20, 14, cd[4])
    c.hline(3, 20, 8, cd[5])
    # Cardboard die-cut center flap seam & fold slots on top carton
    c.hline(4, 19, 11, cd[3])
    c.vline(11, 8, 14, cd[3])
    c.set(6, 9, cd[5])
    c.set(17, 12, cd[3])
    # White shipping barcode label + red fragile accent on top carton
    c.rect(13, 8, 18, 10, wh[5])
    c.set(14, 9, ku[2])
    c.set(16, 9, ku[2])
    c.set(17, 9, P["red"][3])

    # 2. Crisp 1px Front Top Edge Highlight (y=15) + 1px Eave/Lip Shadow (y=16)
    c.hline(2, 21, 15, cd[6])
    c.set(2, 15, wd[1])
    c.set(21, 15, wd[1])
    c.hline(2, 21, 16, wd[2])
    c.set(2, 16, wd[0])
    c.set(21, 16, wd[0])

    # 3. Front Vertical Layered Stack Face (x=2..21, y=17..25 -> 10+ compressed corrugated sheets!)
    layer_tones = [cd[4], wd[3], cd[5], sw[2], cd[3], wd[2], cd[4], fw[3], wd[2]]
    for idx, y in enumerate(range(17, 26)):
        base_col = layer_tones[idx % len(layer_tones)]
        c.hline(3, 20, y, base_col)
        c.set(2, y, wd[0])
        c.set(21, y, wd[0])
        # Subtle corrugated flute edge dots & stepped box flap offsets
        for fx in range(4, 20, 3):
            if (fx + idx) % 2 == 0:
                c.set(fx, y, wd[1] if base_col != wd[2] else cd[3])

    # Cross-Tied Twine / Poly Straps Binding the Bundle (2 vertical loops x=7, x=16 + 1 horizontal cross)
    for sx in (7, 16):
        # Across top plane (y=7..15)
        c.vline(sx, 7, 15, cr[5])
        c.vline(sx + 1, 8, 14, sw[2])
        # Down front vertical stack face (y=16..25)
        c.vline(sx, 16, 25, cr[4])
        c.vline(sx + 1, 16, 25, wd[1])
    # Horizontal twine cross-strap on top plane (y=11) + knotted bow at (7, 15)
    c.hline(3, 20, 11, cr[5])
    c.set(7, 15, wh[6])
    c.set(6, 16, cr[5])
    c.set(8, 16, cr[5])

    # --- RIGHT: Twin Upright Clear Stretch-Wrap Rolls (x=22..30, y=6..29) ---
    # Back/Taller Roll (x=22..27, y=6..27)
    for y in range(8, 28):
        c.set(22, y, cw[1])
        c.set(23, y, cw[4])
        c.set(24, y, wh[6])  # glossy clear plastic sheen
        c.set(25, y, gl[5])
        c.set(26, y, cw[3])
        c.set(27, y, cw[0])
    c.hline(23, 26, 27, cw[0])
    # Cardboard core protruding 1px & 4px 3/4 elliptical top cap (y=5..8)
    c.ellipse(24.5, 7.0, 2.6, 1.6, cw[4], cw[1])
    c.hline(23, 26, 6, wh[5])
    # Brown cardboard inner tube core visible in center of top ellipse
    c.rect(24, 5, 25, 7, cd[4])
    c.set(24, 6, wd[1])  # hollow core hole

    # Front/Shorter Stretch-Wrap Roll (x=24..30, y=13..29, stepped forward in 3/4!)
    for y in range(15, 29):
        c.set(24, y, cw[0])
        c.set(25, y, cw[4])
        c.set(26, y, wh[6])  # bright vertical plastic reflection
        c.set(27, y, gl[6])
        c.set(28, y, gl[4])
        c.set(29, y, cw[2])
        c.set(30, y, cw[0])
    c.hline(25, 29, 29, cw[0])
    # 4px 3/4 elliptical top cap of front wrap roll (y=13..16)
    c.ellipse(27.0, 14.5, 3.0, 1.7, cw[5], cw[1])
    c.rect(26, 13, 28, 14, cd[4])
    c.set(27, 14, wd[0])  # hollow cardboard tube hole

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c18-shop-vac-drum (2x2 = 32x32, Form-Class C)
#    Heavy wheeled stainless-steel and yellow industrial wet/dry shop-vac
#    drum cleaner with corrugated black suction hose
# ---------------------------------------------------------------------------
def gen_shop_vac_drum() -> Canvas:
    c = Canvas(2, 2)
    st = P["steel"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    ku = P["kuro"]
    red = P["red"]

    # Ground shadows under vacuum caster base & floor squeegee nozzle
    c.shadow_ellipse(12.5, 28.5, 9.5, 2.2, P["asphalt"][0])
    c.shadow_ellipse(25.5, 29.0, 5.2, 1.8, P["asphalt"][0])

    # --- Wheeled Polymer Caster Base Skirt (x=4..20, y=24..29) ---
    # Rear caster wheels (higher, y=25..27)
    c.rect(4, 25, 5, 27, ku[0])
    c.rect(19, 25, 20, 27, ku[0])
    # Base bumper ring
    c.ellipse(12.0, 25.0, 8.2, 2.3, ku[2], ku[0])
    c.hline(6, 17, 25, ku[3])
    # Front swivel casters (lower for 3/4 depth, y=27..29)
    for wx in (6, 17):
        c.rect(wx, 27, wx + 2, 29, ku[1])
        c.set(wx + 1, 28, yl[4])  # yellow caster hub
        c.hline(wx, wx + 2, 29, ku[0])

    # --- Brushed Stainless-Steel Cylindrical Drum (x=5..19, y=11..25) ---
    for y in range(11, 25):
        c.set(5, y, st[0])
        c.set(6, y, st[2])
        c.set(7, y, st[4])
        c.set(8, y, st[6])
        c.set(9, y, cw[5])  # gleaming mirror-brushed stainless specular highlight!
        c.set(10, y, st[5])
        c.set(11, y, st[4])
        c.set(12, y, st[3])
        c.set(13, y, st[3])
        c.set(14, y, st[2])
        c.set(15, y, st[2])
        c.set(16, y, st[1])
        c.set(17, y, st[3])  # subtle secondary rim bounce light
        c.set(18, y, st[1])
        c.set(19, y, st[0])
    # Bottom drum curve
    c.hline(6, 18, 25, st[1])
    c.hline(8, 15, 25, st[3])
    # Horizontal rolled stiffening bead across stainless drum (y=18..19)
    c.hline(6, 18, 18, st[5])
    c.set(9, 18, P["white"][6])
    c.hline(6, 18, 19, st[1])
    # Industrial yellow/black badge sticker on upper drum (x=9..15, y=14..16)
    c.rect(9, 14, 15, 16, yl[4])
    c.hline(10, 14, 15, ku[1])
    # Black side clamping latches locking motor lid to drum (x=4..5, x=19..20, y=11..13)
    c.rect(4, 11, 5, 13, ku[1])
    c.rect(19, 11, 20, 13, ku[1])

    # --- Top Hazard-Yellow Motor Head with 5px 3/4 Elliptical Cap (x=5..19, y=4..12) ---
    # Motor skirt (y=8..11)
    for y in range(8, 12):
        c.set(5, y, ku[0])
        c.set(6, y, yl[2])
        c.set(7, y, yl[4])
        c.set(8, y, yl[5])
        for x in range(9, 16):
            c.set(x, y, yl[4] if x < 13 else yl[3])
        c.set(16, y, yl[2])
        c.set(17, y, yl[1])
        c.set(18, y, yl[1])
        c.set(19, y, ku[0])
    c.hline(6, 18, 12, ku[1])  # rubber gasket seal ring between lid & steel tank
    # Motor cooling louver slots & bright red waterproof rocker switch
    c.hline(13, 16, 10, ku[1])
    c.rect(8, 9, 9, 10, red[4])
    c.set(8, 9, red[5])

    # 5px 3/4 Elliptical Top Motor Cap (y=5..9)
    c.ellipse(12.0, 7.0, 6.5, 2.2, yl[4], P["wood"][0])
    c.hline(8, 14, 6, yl[5])
    # Top black ergonomic carry handle bridging across motor cap (x=9..15, y=3..6)
    c.hline(9, 15, 3, ku[3])
    c.hline(9, 15, 4, ku[1])
    c.vline(9, 4, 6, ku[1])
    c.vline(15, 4, 6, ku[0])

    # --- Front Hose Inlet Port + Corrugated Black Suction Hose + Stainless Wand & Floor Nozzle ---
    # Front suction coupler port on drum (x=11..14, y=20..22)
    c.box(11, 20, 14, 22, ku[2], ku[0])

    # Upright Stainless-Steel Extension Wand & Wide Wet/Dry Floor Squeegee Nozzle (x=21..30, y=6..29)
    # Floor squeegee head (x=21..30, y=26..29, 3/4 angled floor head with yellow squeegee blade)
    c.box(21, 26, 30, 29, ku[2], ku[0])
    c.hline(22, 29, 27, ku[3])  # 3/4 top bevel of floor nozzle
    c.hline(22, 29, 28, yl[4])  # bright yellow wet-squeegee strip!
    # Chrome/stainless wand tube rising from floor nozzle (x=25..26, y=8..26)
    for y in range(8, 27):
        c.set(25, y, st[5] if y % 7 != 0 else ku[1])
        c.set(26, y, st[2] if y % 7 != 0 else ku[0])
    # Curved black ergonomic wand grip elbow at top (x=23..26, y=6..8)
    c.hline(23, 25, 6, ku[2])
    c.hline(23, 26, 7, ku[1])

    # Thick Corrugated Black Suction Hose looping from drum inlet (13,21) -> down (18,24) -> up to wand top (23,7)
    hose_pts = [
        (13, 21), (15, 22), (17, 23), (19, 23), (21, 22),
        (22, 20), (22, 18), (22, 16), (22, 14), (21, 12),
        (21, 10), (22, 8), (23, 7),
    ]
    for idx, (hx, hy) in enumerate(hose_pts):
        rib = ku[3] if (idx % 2 == 0) else ku[1]
        c.rect(hx, hy, hx + 1, hy + 1, rib)
        c.set(hx + 2, hy + 1, ku[0])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c18-spill-kit-drum (1x2 = 16x32, Form-Class A)
#    Bright hazard-yellow industrial spill-response wheeled overpack drum
#    stamped 'SPILL KIT' with white absorbent pads peeking out
# ---------------------------------------------------------------------------
def gen_spill_kit_drum() -> Canvas:
    c = Canvas(1, 2)
    yl = P["yellow"]
    org = P["orange"]
    wd = P["wood"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    red = P["red"]
    tl = P["teal"]

    # Ground shadow
    c.shadow_ellipse(8.0, 29.0, 6.2, 2.0, P["asphalt"][0])

    # Rear/side heavy black molded transport wheels peeking at bottom base (y=25..29)
    c.rect(1, 25, 3, 29, ku[1])
    c.vline(1, 26, 28, ku[0])
    c.set(2, 27, P["steel"][4])
    c.rect(12, 25, 14, 29, ku[1])
    c.vline(14, 26, 28, ku[0])

    # --- Class A Cylindrical Ribbed Hazard-Yellow Overpack Salvage Drum (x=2..13, y=5..28) ---
    for y in range(9, 28):
        # Taper bottom 1px at y>=26
        x0 = 3 if y >= 27 else 2
        x1 = 12 if y >= 27 else 13
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.set(x, y, wd[0])
            elif x == x0 + 1:
                c.set(x, y, yl[3])
            elif x in (x0 + 2, x0 + 3):
                c.set(x, y, yl[5])  # crisp cylindrical left highlight
            elif x <= x0 + 6:
                c.set(x, y, yl[4])
            elif x <= x1 - 2:
                c.set(x, y, yl[3])
            else:
                c.set(x, y, yl[1])
    c.hline(3, 12, 28, wd[0])

    # Horizontal molded overpack drum stiffening ribs (y=12..13 and y=24..25)
    for ry in (12, 24):
        c.hline(3, 11, ry, yl[5])
        c.set(12, ry, yl[3])
        c.hline(3, 12, ry + 1, yl[2])
        c.set(2, ry, wd[0])
        c.set(13, ry, wd[0])

    # Bold 'SPILL KIT' Hazard Stencil & Red Warning Placard on Front (x=4..11, y=14..22)
    # Red warning header bar (y=14..15)
    c.rect(4, 14, 11, 15, red[3])
    c.hline(4, 9, 14, red[4])
    c.set(5, 14, wh[6])
    c.set(7, 14, wh[5])
    c.set(9, 14, wh[5])
    # Crisp micro-pixel 'SPILL' / 'KIT' dark stencil rows + red/white hazmat diamond (y=17..22)
    # Row 1 'SPILL' (y=17..18)
    for sx in (4, 6, 8, 9, 11):
        c.set(sx, 17, ku[0])
    for sx in (5, 6, 8, 9, 11):
        c.set(sx, 18, ku[1])
    # Row 2 hazmat diamond (x=4..6, y=20..22) + 'KIT' (x=8..11, y=20..21)
    c.set(5, 20, red[3])
    c.set(4, 21, red[3])
    c.set(5, 21, wh[6])
    c.set(6, 21, red[3])
    c.set(5, 22, red[2])
    for sx in (8, 9, 11):
        c.set(sx, 20, ku[0])
    for sx in (8, 11):
        c.set(sx, 21, ku[1])

    # --- Class A 6px 3/4 Elliptical Open Top Rim + Peeking White Absorbent Pads & Lid! (y=3..10) ---
    # 6px 3/4 Elliptical Drum Rim (cx=7.5, cy=7.2, rx=5.5, ry=2.6)
    c.ellipse(7.5, 7.2, 5.5, 2.6, ku[1], wd[0])
    c.ellipse(7.5, 7.0, 4.5, 1.9, cw[3], None)
    # Folded crisp white oil-absorbent pads & yellow/teal hazmat items peeking 1-2px out of the elliptical opening!
    c.rect(4, 4, 8, 7, wh[6])
    c.hline(4, 8, 5, cw[3])    # folded absorbent sheet seam
    c.rect(8, 5, 11, 7, wh[5])
    c.hline(8, 10, 6, cw[2])
    c.rect(10, 5, 11, 6, tl[4])  # teal nitrile safety glove accent
    c.set(4, 7, org[4])          # orange hazmat disposal bag corner

    # Curved 3/4 front yellow drum collar lip & black lever-lock clamp ring (y=8..10)
    c.set(3, 8, yl[4])
    c.set(12, 8, yl[2])
    c.hline(4, 11, 9, yl[5])
    c.set(3, 9, ku[1])
    c.set(12, 9, ku[0])
    c.hline(4, 11, 10, ku[1])
    c.rect(6, 9, 8, 10, P["steel"][5])  # steel lever-lock clasp on front rim

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c18-toolbox-drill-st (2x1 = 32x16, Form-Class C)
#    Compact jobsite tradesman vignette: teal/yellow cordless power drill,
#    spare battery charger, tape measure, and black tool case
# ---------------------------------------------------------------------------
def gen_toolbox_drill_st() -> Canvas:
    c = Canvas(2, 1)
    ku = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    yl = P["yellow"]
    red = P["red"]
    wh = P["white"]
    gr = P["green"]

    # Ground shadows under all 4 tradesman items
    c.rect(2, 13, 14, 14, P["asphalt"][0])
    c.rect(15, 14, 30, 15, P["asphalt"][0])

    # --- 1. LEFT (x=1..13, y=2..13): Heavy Molded Black Hard-Shell Tool Case (3/4 view) ---
    # 5px 3/4 Top Lid Plane (x=1..13, y=2..6)
    c.box(1, 2, 13, 6, ku[2], ku[0])
    c.rect(2, 3, 12, 5, ku[3])
    # Molded structural ribs & teal/yellow brand nameplate on top lid
    c.vline(4, 3, 5, ku[1])
    c.vline(10, 3, 5, ku[1])
    c.rect(6, 3, 8, 4, tl[4])
    c.set(6, 3, yl[4])
    # 1px crisp front top lid edge (y=6)
    c.hline(2, 12, 6, ku[4])
    # Front vertical tool case body (x=1..13, y=7..12)
    c.box(1, 7, 13, 12, ku[1], ku[0])
    c.hline(2, 12, 8, ku[2])  # lid seam split
    # Twin bright hazard-yellow snap latches (x=3..4 and x=10..11, y=7..9)
    c.rect(3, 7, 4, 9, yl[4])
    c.set(3, 7, yl[5])
    c.rect(10, 7, 11, 9, yl[4])
    c.set(10, 7, yl[5])
    # Center ergonomic folding carry handle (x=6..8, y=9..11)
    c.rect(6, 9, 8, 10, ku[3])
    c.hline(6, 8, 11, ku[0])

    # --- 2. CENTER (x=15..23, y=3..14): Standing Teal/Yellow Cordless Power Drill ---
    # 18V Slide-on Li-Ion Battery Base standing on ground (x=15..20, y=11..14)
    c.box(15, 11, 20, 14, ku[1], ku[0])
    c.hline(16, 19, 11, ku[3])  # 3/4 top of battery pack
    c.set(16, 12, yl[4])        # yellow 18V stripe
    c.set(17, 12, yl[5])
    c.set(19, 12, red[4])       # red LED fuel gauge dot

    # Angled Teal & Black Rubberized Pistol Grip + Trigger (x=16..18, y=7..11)
    c.vline(16, 7, 10, ku[1])
    c.vline(17, 7, 10, tl[3])
    c.vline(18, 7, 10, tl[2])
    c.set(19, 8, yl[4])         # yellow variable-speed trigger!

    # Upper Horizontal 3/4 Cylindrical Brushless Motor Housing (x=14..22, y=3..7)
    c.rect(15, 3, 20, 7, tl[3])
    c.hline(15, 19, 3, tl[5])   # 3/4 top barrel highlight!
    c.hline(15, 19, 4, tl[4])
    c.hline(15, 19, 6, tl[1])
    c.hline(15, 20, 7, tl[0])
    c.vline(14, 4, 6, ku[1])    # black rear rubber bumper cap
    c.set(17, 5, ku[1])         # motor vent slot
    c.set(15, 5, yl[4])         # yellow torque mode accent
    # Keyless black tapered chuck + gleaming steel Phillips bit pointing right (x=20..24, y=4..6)
    c.rect(20, 4, 21, 6, ku[2])
    c.set(20, 4, ku[4])
    c.set(21, 6, ku[0])
    c.hline(22, 24, 5, st[6])   # steel driver bit!
    c.set(22, 5, st[4])

    # --- 3. RIGHT-BACK (x=24..30, y=2..8): Rapid Battery Charger Dock + Spare Battery ---
    c.box(24, 3, 30, 8, ku[2], ku[0])
    c.hline(25, 29, 4, tl[2])   # teal charger deck top
    # Spare black/yellow battery docked on left of charger (x=25..27, y=1..5)
    c.box(25, 1, 28, 5, ku[1], ku[0])
    c.hline(26, 27, 2, ku[3])
    c.hline(26, 27, 4, yl[4])
    # Glowing green & red charge status LEDs on charger front-right
    c.set(29, 5, gr[4])
    c.set(29, 6, red[4])

    # --- 4. RIGHT-FRONT (x=23..30, y=9..14): Yellow Rubber-Armored Pocket Tape Measure ---
    c.box(25, 9, 30, 14, ku[1], ku[0])
    c.rect(26, 10, 29, 13, yl[4])
    c.hline(26, 29, 9, yl[5])   # 3/4 top highlight of tape measure
    c.set(27, 11, ku[1])        # black thumb lock button
    c.set(28, 12, st[5])        # silver belt clip center
    # Extended yellow measuring tape blade & steel hook tip peeking out left (x=22..25, y=13)
    c.hline(22, 24, 13, yl[5])
    c.set(22, 13, st[5])        # steel end-hook

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c18-pallet-totes-blu (2x2 = 32x32, Form-Class A)
#    Crisply interlocking stack of four royal-blue ribbed industrial plastic
#    parts-tote crates with white barcode label cards
# ---------------------------------------------------------------------------
def gen_pallet_totes_blu() -> Canvas:
    c = Canvas(2, 2)
    bl = P["blue"]
    nv = P["navy"]
    ku = P["kuro"]
    wh = P["white"]
    st = P["steel"]
    red = P["red"]

    # Ground shadow (strict bottom-right contact shadow)
    c.rect(5, 29, 28, 30, P["asphalt"][0])
    c.set(28, 28, P["asphalt"][0])

    # Strict Class A Orthogonal Rectangular Bounds: x=4..27 (24px wide), y=3..29
    # ZERO trapezoid taper, ZERO isometric side face!

    # --- 1. Class A Deep Parallel 3/4 Top Lid Plane (x=4..27, y=3..9 -> 7px deep!) ---
    c.box(4, 3, 27, 9, bl[3], nv[0])
    # Raised outer interlocking stacking rim on top plane
    c.hline(5, 26, 3, bl[4])
    c.hline(5, 26, 4, bl[5])
    c.vline(5, 4, 8, bl[4])
    c.vline(26, 4, 8, bl[2])
    # Recessed inner crocodile hinged twin-lid deck (x=6..25, y=5..8)
    c.rect(6, 5, 25, 8, bl[3])
    c.hline(6, 25, 5, bl[2])  # inner rim drop shadow
    # Interlocking crocodile zig-zag lid teeth seam down center (y=6..7)
    for zx in range(8, 24, 2):
        c.set(zx, 6, nv[1])
        c.set(zx + 1, 7, bl[4])
    # White shipping manifest barcode sticker stuck on top-left lid flap
    c.rect(8, 6, 12, 8, wh[5])
    c.set(9, 7, ku[2])
    c.set(11, 7, red[3])

    # --- 2. Crisp 1px Front Top Rim Highlight (y=10) + 1px Eave Shadow (y=11) ---
    c.hline(4, 27, 10, bl[5])
    c.set(4, 10, nv[0])
    c.set(27, 10, nv[0])
    c.hline(4, 27, 11, nv[0])

    # --- 3. Four Interlocking Stacked Royal-Blue Ribbed Crate Tiers (y=12..29) ---
    # Tiers:
    #   Crate 1 (top): y=12..15
    #   Crate 2:       y=16..19
    #   Crate 3:       y=20..24
    #   Crate 4 (bot): y=25..29
    tiers = [
        (12, 15, 16),  # (y_top, y_bot, label_x)
        (16, 19, 17),
        (20, 24, 16),
        (25, 29, 17),
    ]
    for idx, (yt, yb, lx) in enumerate(tiers):
        # Fill crate body
        for y in range(yt, yb + 1):
            c.set(4, y, nv[0])
            c.set(27, y, nv[0])
            for x in range(5, 27):
                if x <= 7:
                    c.set(x, y, bl[4])
                elif x >= 24:
                    c.set(x, y, bl[1])
                else:
                    c.set(x, y, bl[3] if y < yb else bl[2])

        # Interlocking top stacking collar rim on tiers 2, 3, 4 (yt)
        if idx > 0:
            c.hline(5, 26, yt, bl[5])
            c.hline(21, 26, yt, bl[4])
            if yb - yt >= 4:
                c.hline(5, 26, yt + 1, nv[1])  # under-collar shadow

        # Molded vertical plastic stiffening ribs on left (x=6, 8) and right (x=23, 25)
        ry0 = yt + 1
        ry1 = yb - (1 if yb == 29 else 0)
        for rx, rlight, rshade in ((6, bl[5], bl[2]), (8, bl[4], nv[1]), (23, bl[3], nv[1]), (25, bl[2], nv[0])):
            c.vline(rx, ry0, ry1, rlight)
            c.vline(rx + 1, ry0, ry1, rshade)

        # Recessed dark ergonomic hand-grip slot on left-center (x=10..13)
        gy = yt + 1 if (yb - yt) <= 3 else yt + 2
        c.hline(10, 13, gy, nv[0])
        c.hline(10, 13, gy + 1, bl[4])

        # Crisp White Barcode Label Card in Molded Card-Holder Pocket (x=lx..lx+5)
        cy0 = yt + 1 if (yb - yt) <= 3 else yt + 2
        cy1 = min(yb - (1 if yb == 29 else 0), cy0 + 1)
        c.rect(lx, cy0, lx + 4, cy1, wh[6])
        # Barcode stripes & color-coded inventory dot on white card
        accent = [red[3], P["yellow"][4], P["green"][3], bl[3]][idx]
        c.set(lx, cy0, accent)
        c.set(lx + 2, cy1, ku[2])
        c.set(lx + 3, cy0, ku[1])

    # Bottom outline of lowest tote
    c.hline(4, 27, 29, nv[0])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c18-safety-mirror-wh (2x2 = 32x32, Form-Class B)
#     Warehouse aisle safety wall cluster featuring a gleaming domed convex
#     forklift-warning mirror above a yellow 'FORKLIFT ZONE' sign
# ---------------------------------------------------------------------------
def gen_safety_mirror_wh() -> Canvas:
    c = Canvas(2, 2)
    st = P["steel"]
    co = P["concrete"]
    ku = P["kuro"]
    yl = P["yellow"]
    org = P["orange"]
    red = P["red"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground/base shadow beneath wall safety column panel
    c.rect(5, 30, 28, 30, P["asphalt"][0])

    # --- Backing Warehouse Aisle Steel/Concrete Mounting Panel (Class B slim 2px top bevel! x=4..27, y=2..29) ---
    # Slim 2px Class B top header cap (y=2..3 — proportional slim wall panel cap, NOT 6px brick roof!)
    c.hline(4, 27, 2, st[5])
    c.hline(4, 27, 3, st[3])
    c.set(4, 2, st[1])
    c.set(27, 2, st[1])

    # Main industrial ribbed steel/concrete mounting board (x=4..27, y=4..29)
    c.box(4, 4, 27, 29, co[3], ku[0])
    for y in range(5, 26):
        c.set(5, y, co[4])
        c.set(26, y, co[2])
        if y % 4 == 0:
            c.hline(5, 26, y, co[2])  # subtle industrial wall seam lines
    # Corner mounting bolts
    for bx, by in ((6, 5), (25, 5)):
        c.set(bx, by, st[5])
        c.set(bx, by + 1, st[1])

    # Bottom Yellow/Black Diagonal Hazard Chevron Bumper Strip (x=5..26, y=27..28)
    for x in range(5, 27):
        stripe = yl[4] if ((x + 0) // 2) % 2 == 0 else ku[1]
        stripe2 = yl[3] if ((x + 1) // 2) % 2 == 0 else ku[0]
        c.set(x, 27, stripe)
        c.set(x, 28, stripe2)

    # --- UPPER FEATURE: Gleaming Domed Convex Forklift-Warning Mirror (cx=15.5, cy=10.5) ---
    # Top steel J-bracket mounting arm (x=14..17, y=1..4)
    c.rect(14, 1, 17, 3, ku[2])
    c.hline(15, 16, 1, st[4])

    # Drop shadow of protruding dome mirror on backing panel
    c.ellipse(16.5, 11.8, 7.2, 6.6, co[1])

    # High-Visibility Safety-Orange/Red Weather Hood Visor Rim (cx=15.5, cy=10.5, rx=7.2, ry=6.5)
    # 2px overhanging 3/4 orange top weather visor hood!
    c.ellipse(15.5, 10.2, 7.2, 6.4, org[4], red[0])
    c.ellipse(15.5, 10.7, 7.0, 6.1, org[3], red[1])
    c.hline(11, 20, 4, org[5])   # bright top 3/4 visor hood highlight!
    c.hline(10, 21, 5, org[4])

    # Convex Spherical Mirror Dome Glass (cx=15.5, cy=11.0, rx=5.6, ry=5.0)
    c.ellipse(15.5, 11.0, 5.6, 5.0, gl[2], ku[1])
    # Spherical wide-angle warehouse reflection gradient inside dome:
    for y in range(6, 17):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.4
            dy = (y - 11.0) / 4.8
            d2 = dx * dx + dy * dy
            if d2 <= 0.92:
                if dx + dy < -0.45:
                    c.set(x, y, gl[5])
                elif dx + dy < 0.05:
                    c.set(x, y, gl[4])
                elif dx + dy < 0.55:
                    c.set(x, y, gl[2])
                else:
                    c.set(x, y, gl[1])

    # Curved wide-angle warehouse aisle reflection (tiny reflected orange pallet-rack & yellow floor line!)
    c.hline(13, 18, 13, P["asphalt"][2])
    c.hline(14, 17, 14, yl[3])   # reflected yellow aisle safety line curving in mirror!
    c.vline(18, 10, 12, org[3])  # reflected orange rack upright

    # Brilliant curved spherical white specular window glare arc on upper-left of convex dome!
    for gx, gy in ((12, 8), (13, 7), (14, 7), (15, 7), (11, 9), (12, 9), (11, 10)):
        c.set(gx, gy, wh[6])
    c.set(13, 8, cw[5])
    c.set(16, 8, gl[6])
    c.set(18, 14, gl[4])  # subtle bottom-right spherical bounce glint

    # --- LOWER FEATURE: Yellow 'FORKLIFT ZONE' Warning Sign Plaque (x=6..25, y=18..26) ---
    # Slim 1px Class B top sign bevel (y=18)
    c.hline(6, 25, 18, st[5])
    c.box(6, 19, 25, 26, yl[4], ku[0])
    c.hline(7, 24, 20, yl[5])

    # Left of sign (x=8..13, y=20..25): Mini Black/Orange Forklift Silhouette Icon!
    c.vline(12, 20, 24, ku[0])       # forklift mast
    c.hline(12, 13, 24, ku[0])       # lifting forks facing right!
    c.rect(8, 22, 11, 24, org[3])    # orange forklift body
    c.hline(9, 11, 21, ku[1])        # roll cage roof
    c.set(8, 25, ku[0])              # rear wheel
    c.set(11, 25, ku[0])             # front wheel

    # Right of sign (x=15..23, y=20..25): Crisp Dark Micro-Text 'FORKLIFT' / 'ZONE' + Red Caution Header
    c.hline(15, 23, 20, red[3])      # red 'CAUTION' top bar
    # Clean 2-line stencil typography separated by 1px yellow space
    for tx in (15, 16, 18, 19, 21, 22, 23):
        c.set(tx, 22, ku[0])         # 'FORKLIFT' line
    for tx in (15, 17, 18, 20, 22, 23):
        c.set(tx, 24, ku[0])         # 'ZONE' line

    return c


ITEMS = [
    ("mo2k-c18-fire-ext-cart", 2, 2, "C", "Fire Ext Cart & Sand", gen_fire_ext_cart),
    ("mo2k-c18-cable-reel-orange", 1, 2, "C", "Orange Cable Reel", gen_cable_reel_orange),
    ("mo2k-c18-jerrycans-fuel", 2, 1, "C", "3x Fuel Jerrycans", gen_jerrycans_fuel),
    ("mo2k-c18-work-light-tripod", 2, 3, "C", "Twin LED Tripod Light", gen_work_light_tripod),
    ("mo2k-c18-cardboard-bale-p", 2, 2, "A", "Cardboard Bale & Wrap", gen_cardboard_bale_p),
    ("mo2k-c18-shop-vac-drum", 2, 2, "C", "Stainless Shop-Vac", gen_shop_vac_drum),
    ("mo2k-c18-spill-kit-drum", 1, 2, "A", "Yellow Spill Kit Drum", gen_spill_kit_drum),
    ("mo2k-c18-toolbox-drill-st", 2, 1, "C", "Drill & Tool Case Set", gen_toolbox_drill_st),
    ("mo2k-c18-pallet-totes-blu", 2, 2, "A", "4x Blue Parts Totes", gen_pallet_totes_blu),
    ("mo2k-c18-safety-mirror-wh", 2, 2, "B", "Convex Mirror & Sign", gen_safety_mirror_wh),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, str, Image.Image]]):
    scale = 4
    cols = 5
    rows = 2
    cell_w = 220
    cell_h = 276
    pad = 20
    header_h = 54
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 -- c18_b10 (Industrial/Warehouse Floor Props & Safety 10) | 4x QA Sheet | fable-city (pv=0, av=0, #000=0)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, wt, ht, fcls, label, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        # Card box
        draw.rectangle(
            [cx0 + 6, cy0 + 6, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(44, 46, 62, 255),
            outline=(84, 90, 112, 255),
            width=1,
        )

        # Checkerboard + 16px tile grid stage centered in card
        sw = img.width * scale
        sh = img.height * scale
        sx0 = cx0 + (cell_w - sw) // 2
        sy0 = cy0 + 18 + (196 - sh) // 2

        for ty in range(0, sh, 8):
            for tx in range(0, sw, 8):
                chk = (62, 65, 82, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (52, 55, 70, 255)
                draw.rectangle([sx0 + tx, sy0 + ty, sx0 + tx + 7, sy0 + ty + 7], fill=chk)

        # Tile grid lines (every 16*4 = 64px)
        for gx in range(0, sw + 1, 16 * scale):
            draw.line([(sx0 + gx, sy0), (sx0 + gx, sy0 + sh)], fill=(96, 104, 128, 255), width=1)
        for gy in range(0, sh + 1, 16 * scale):
            draw.line([(sx0, sy0 + gy), (sx0 + sw, sy0 + gy)], fill=(96, 104, 128, 255), width=1)

        up = img.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx0, sy0))

        # Labels
        short_id = item_id.replace("mo2k-c18-", "")
        draw.text((cx0 + 14, cy0 + cell_h - 44), f"{short_id}", fill=(252, 250, 244, 255), font=font)
        badge_col = (104, 188, 116, 255) if fcls == "A" else ((134, 184, 200, 255) if fcls == "B" else (236, 208, 96, 255))
        draw.text(
            (cx0 + 14, cy0 + cell_h - 26),
            f"{wt}x{ht} ({img.width}x{img.height}px) | Class {fcls}",
            fill=badge_col,
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for item_id, wt, ht, fcls, label, fn in ITEMS:
        canvas = fn()
        assert canvas.w == wt * 16 and canvas.h == ht * 16, f"Size mismatch for {item_id}"
        out_file = PIECES_DIR / f"{item_id}.png"
        canvas.verify_and_save(out_file)
        rendered.append((item_id, wt, ht, fcls, label, canvas.img))
        print(f"Generated {out_file.name} ({canvas.w}x{canvas.h}px, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
