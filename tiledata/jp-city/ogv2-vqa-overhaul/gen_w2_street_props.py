#!/usr/bin/env python3
"""1-Pass Carbon Medium generator for Wave 2 Japanese street & konbini props.

Produces 11 1x PNG sprites in `tiledata/jp-city/ogv2-vqa-overhaul/pieces/`
strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(palette_violations == 0, alpha_violations == 0, pure_black == 0).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hex_list
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, color)

    def line(
        self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
    ) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# ---------------------------------------------------------------------------
# 1-3. 3/4 Top-Down Japanese Bicycles (32x32, 2x2 tiles)
# ---------------------------------------------------------------------------
def _draw_wheel_34(c: Canvas, cx: int, cy: int) -> None:
    """Draw a 3/4 foreshortened bicycle wheel with 2px tire tread depth & spokes."""
    tire_deep = R["kuro"][0]
    tire_mid = R["kuro"][1]
    tire_lit = R["kuro"][2]
    tire_hi = R["kuro"][3]
    rim_hi = R["steel"][5]
    rim_mid = R["steel"][4]
    spoke = R["steel"][3]
    hub = R["steel"][6]

    # Outer tire ellipse points (width ~9px, height ~11px) + 1px 3D tread offset right
    ring = [
        (-1, -5), (0, -5), (1, -5),
        (-3, -4), (-2, -4), (2, -4), (3, -4),
        (-4, -3), (4, -3),
        (-4, -2), (4, -2),
        (-4, -1), (4, -1),
        (-4, 0), (4, 0),
        (-4, 1), (4, 1),
        (-4, 2), (4, 2),
        (-3, 3), (-2, 3), (2, 3), (3, 3),
        (-1, 4), (0, 4), (1, 4),
    ]
    # 3D side tread thickness (+1 in x)
    for dx, dy in ring:
        c.set(cx + dx + 1, cy + dy, tire_deep)

    # Delicate inner spokes (leaving transparent spaces between spokes)
    for sx, sy in [
        (0, -3), (0, -2), (0, 1), (0, 2),
        (-2, -1), (2, -1), (-2, 1), (2, 1),
        (-1, -2), (1, 2), (1, -2), (-1, 2),
    ]:
        c.set(cx + sx, cy + sy, spoke)

    # Metallic inner rim
    rim_pts = [
        (-1, -4), (0, -4), (1, -4),
        (-2, -3), (2, -3),
        (-3, -2), (3, -2),
        (-3, -1), (3, -1),
        (-3, 0), (3, 0),
        (-3, 1), (3, 1),
        (-2, 2), (2, 2),
        (-1, 3), (0, 3), (1, 3),
    ]
    for dx, dy in rim_pts:
        col = rim_hi if (dx + dy) <= 0 else rim_mid
        c.set(cx + dx, cy + dy, col)

    # Main rubber tire ring
    for dx, dy in ring:
        if dy <= -3 and dx <= 1:
            col = tire_hi if dy == -5 else tire_lit
        elif dx <= -2:
            col = tire_lit
        else:
            col = tire_mid
        c.set(cx + dx, cy + dy, col)

    # Center axle hub
    c.set(cx, cy, hub)
    c.set(cx + 1, cy, rim_mid)


def draw_bicycle(variant: str, filename: str) -> Path:
    c = Canvas(32, 32)
    sh0 = R["asphalt"][0]
    sh1 = R["pavement"][0]

    if variant == "sora":
        f_out = R["glass"][2]
        f_dark = R["glass"][3]
        f_mid = R["glass"][4]
        f_hi = R["glass"][5]
        f_spec = R["glass"][6]
        s_dark, s_mid, s_hi = R["cedar"][1], R["cedar"][3], R["cedar"][5]
        commuter = False
    elif variant == "aka":
        f_out = R["red"][0]
        f_dark = R["red"][1]
        f_mid = R["red"][3]
        f_hi = R["red"][4]
        f_spec = R["red"][5]
        s_dark, s_mid, s_hi = R["cream"][1], R["cream"][3], R["cream"][5]
        commuter = False
    else:  # midori commuter
        f_out = R["green"][0]
        f_dark = R["green"][1]
        f_mid = R["green"][2]
        f_hi = R["green"][3]
        f_spec = R["green"][4]
        s_dark, s_mid, s_hi = R["wood"][1], R["wood"][3], R["wood"][5]
        commuter = True

    # 1. Opaque ground shadow (wheels + angled kickstand shadow)
    c.hline(5, 13, 25, sh1)
    c.hline(4, 14, 26, sh0)
    c.hline(6, 17, 27, sh1)
    c.hline(14, 29, 27, sh1)
    c.hline(15, 29, 28, sh0)
    c.hline(19, 27, 26, sh1)

    # 2. Front (left-upper) & Rear (right-lower) wheels in 3/4 perspective
    _draw_wheel_34(c, 8, 21)
    _draw_wheel_34(c, 23, 22)

    # 3. Painted 3/4 fenders (2px wide showing top lit surface + side edge)
    front_fender = [(5, 15), (6, 15), (7, 15), (8, 15), (9, 15), (10, 16), (11, 17), (12, 18), (12, 19)]
    for fx, fy in front_fender:
        c.set(fx, fy, f_hi if fx <= 9 else f_mid)
        c.set(fx + 1, fy + 1, f_dark)
    c.set(7, 15, f_spec)
    c.set(8, 15, f_spec)

    rear_fender = [
        (19, 18), (19, 17), (20, 16), (21, 16), (22, 16),
        (23, 16), (24, 16), (25, 16), (26, 17), (27, 18), (28, 19), (28, 20)
    ]
    for rx, ry in rear_fender:
        c.set(rx, ry, f_hi if ry <= 17 else f_mid)
        c.set(rx, ry + 1, f_dark)
    c.set(22, 16, f_spec)
    c.set(23, 16, f_spec)
    # Rear red tail reflector
    c.set(28, 18, R["red"][5])
    c.set(29, 19, R["red"][3])

    # 4. Rear stays, chain guard, crank & angled kickstand
    # Kickstand (parked, leaning slightly forward-right onto shadow)
    c.line(18, 22, 16, 27, R["steel"][2])
    c.set(17, 25, R["steel"][4])
    c.set(16, 27, R["kuro"][1])

    # Seat stays (from seat cluster (18,14) to rear hub (23,22))
    c.line(18, 14, 22, 21, f_dark)
    c.line(18, 15, 23, 22, f_mid)

    # Chain case / chain guard (mamachari full painted case vs commuter sleek guard)
    if not commuter:
        c.hline(15, 23, 20, f_hi)
        c.hline(14, 24, 21, f_mid)
        c.hline(15, 23, 22, f_dark)
        c.set(16, 20, f_spec)
        c.set(15, 22, f_out)
    else:
        c.hline(15, 23, 20, f_hi)
        c.hline(15, 23, 21, R["kuro"][2])
        c.hline(16, 22, 22, R["steel"][2])

    # Crank arm & pedal
    c.set(15, 21, R["steel"][6])
    c.set(14, 22, R["steel"][4])
    c.set(13, 23, R["kuro"][1])
    c.set(14, 23, R["kuro"][2])

    # 5. Frame tubes & front fork (step-through mamachari vs commuter diamond)
    # Dual front fork blades showing 3/4 gap
    c.line(10, 13, 7, 20, f_dark)
    c.line(11, 13, 8, 21, f_hi)
    c.set(8, 21, R["steel"][6])

    # Seat tube
    c.line(15, 20, 18, 13, f_mid)
    c.line(16, 20, 19, 13, f_dark)

    if not commuter:
        # Curved step-through twin down-tube
        pts_hi = [(11, 13), (11, 14), (12, 15), (12, 16), (13, 17), (14, 18), (14, 19), (15, 20)]
        for px, py in pts_hi:
            c.set(px, py, f_hi)
            c.set(px, py + 1, f_mid)
            c.set(px + 1, py + 1, f_dark)
        c.set(11, 12, f_hi)
        c.set(10, 12, f_out)
    else:
        # Commuter sloping top tube + straight down tube
        c.line(11, 12, 18, 14, f_hi)
        c.line(11, 13, 18, 15, f_mid)
        c.line(11, 14, 15, 20, f_mid)
        c.line(12, 15, 16, 20, f_dark)

    # Small dynamo front headlight under basket
    c.set(8, 14, R["steel"][4])
    c.set(7, 14, R["yellow"][5])

    # 6. 3/4 Rear luggage rack (visible flat top grid!)
    c.hline(20, 27, 13, R["steel"][4])  # far rail
    c.hline(20, 28, 15, R["steel"][6])  # near rail
    for rx in (21, 23, 25, 27):
        c.set(rx, 14, R["steel"][5])
    c.set(28, 14, R["steel"][4])
    # Rack support strut down to hub
    c.line(25, 16, 23, 21, R["steel"][3])

    # 7. 3/4 Wide Saddle Top (broad lit leather seat + dark skirt)
    c.set(18, 12, R["steel"][5])  # seatpost chrome
    c.hline(17, 20, 9, s_hi)
    c.hline(16, 21, 10, s_mid)
    c.set(18, 10, s_hi)
    c.set(19, 10, s_hi)
    c.hline(16, 21, 11, s_dark)
    c.set(15, 10, s_dark)  # saddle nose

    # 8. 3/4 Open Wire Front Basket (open rectangular top mouth + lattice mesh)
    # Far top rim y=8, near top rim y=10, dark hollow interior y=9
    c.hline(3, 8, 8, R["steel"][4])
    c.set(2, 9, R["steel"][5])
    c.hline(3, 7, 9, R["kuro"][1])  # hollow inside basket opening
    c.set(8, 9, R["steel"][3])
    c.hline(2, 8, 10, R["steel"][6])  # bright front top rim
    # Wire basket front & side mesh (y=11..13)
    for by in range(11, 14):
        for bx in range(2, 9):
            if bx in (2, 8):
                c.set(bx, by, R["steel"][4] if bx == 2 else R["steel"][2])
            elif (bx + by) % 2 == 0:
                c.set(bx, by, R["steel"][5])
            else:
                c.set(bx, by, R["kuro"][2])
    c.hline(3, 8, 14, R["steel"][3])  # basket bottom tray

    # 9. 3/4 Top Handlebars (two grips separated vertically to show top plane!)
    # Far handlebar sweep & dark grip (y=4..6)
    c.set(10, 8, R["steel"][5])
    c.set(10, 7, R["steel"][5])
    c.set(10, 6, R["steel"][6])
    c.set(11, 5, R["steel"][5])
    c.set(12, 4, R["kuro"][2])  # far grip
    c.set(13, 4, R["kuro"][1])
    c.set(13, 5, R["kuro"][0])
    # Stem & near handlebar sweep + near grip (y=8..10)
    c.set(10, 11, R["steel"][5])
    c.set(10, 10, R["steel"][6])
    c.set(10, 9, R["steel"][6])
    c.set(11, 9, R["steel"][6])
    c.set(12, 9, R["steel"][5])
    c.set(13, 9, R["kuro"][3])  # near grip
    c.set(14, 9, R["kuro"][2])
    c.set(14, 10, R["kuro"][1])
    c.set(15, 10, R["kuro"][0])
    # Tiny brass bell on handlebar
    c.set(11, 8, R["yellow"][4])

    return c.save(filename)


# ---------------------------------------------------------------------------
# 4. jp-c-gaado-light.png — 16x32 low cast-iron guard bollard street light
# ---------------------------------------------------------------------------
def draw_gaado_light() -> Path:
    c = Canvas(16, 32)
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Opaque ground shadow (NO white box anywhere — pure transparent exterior)
    c.hline(5, 13, 27, sh1)
    c.hline(4, 14, 28, sh0)
    c.hline(5, 13, 29, sh1)

    # Carved stone plinth base (3/4 beveled granite block x=3..11, y=24..28)
    c.hline(4, 10, 24, R["stone"][5])
    c.set(4, 24, R["stone"][6])
    c.set(10, 24, R["stone"][3])
    c.hline(3, 9, 25, R["stone"][5])
    c.set(3, 25, R["stone"][4])
    c.set(10, 25, R["stone"][2])
    c.set(11, 25, R["stone"][1])
    for y in (26, 27):
        c.set(3, y, R["stone"][2])
        c.set(4, y, R["stone"][4])
        c.hline(5, 8, y, R["stone"][3])
        c.set(9, y, R["stone"][2])
        c.set(10, y, R["stone"][1])
        c.set(11, y, R["stone"][0])
    c.hline(3, 11, 28, R["stone"][0])

    # Fluted dark cast-iron bollard column (x=4..10, y=15..24)
    # Lower iron collar ring (y=23..24)
    c.hline(4, 10, 23, R["kuro"][2])
    c.set(4, 23, R["kuro"][4])
    c.set(5, 23, R["kuro"][5])
    c.set(10, 23, R["kuro"][0])

    for y in range(15, 23):
        c.set(4, y, R["kuro"][1])
        c.set(5, y, R["kuro"][5] if y < 20 else R["kuro"][4])
        c.set(6, y, R["kuro"][3])
        c.set(7, y, R["kuro"][1])  # flute groove
        c.set(8, y, R["kuro"][3])
        c.set(9, y, R["kuro"][1])
        c.set(10, y, R["kuro"][0])

    # Upper collar under lantern + warm amber bounce reflection
    c.set(5, 15, R["orange"][3])
    c.set(6, 15, R["yellow"][3])
    c.set(8, 15, R["orange"][2])
    c.hline(4, 10, 14, R["kuro"][2])
    c.set(4, 14, R["kuro"][4])
    c.set(10, 14, R["kuro"][0])

    # Warm amber glass lantern chamber (x=4..10, y=9..13)
    for y in range(9, 14):
        c.set(4, y, R["kuro"][2])   # left iron cage bar
        c.set(10, y, R["kuro"][0])  # right iron cage bar
        # Glowing amber glass panes (x=5..6 and x=8..9) + center iron mullion x=7
        c.set(5, y, R["yellow"][4] if y in (10, 11, 12) else R["orange"][4])
        c.set(6, y, R["cream"][6] if y in (10, 11) else R["yellow"][5])
        c.set(7, y, R["kuro"][2] if y in (9, 13) else R["orange"][2])
        c.set(8, y, R["yellow"][5] if y in (10, 11) else R["orange"][4])
        c.set(9, y, R["orange"][4] if y in (10, 11) else R["orange"][3])

    # Sleek 3/4 cast-iron domed lantern cap (x=3..11, y=4..8)
    c.set(6, 4, R["ibushi"][5])
    c.set(7, 4, R["kuro"][4])
    c.set(8, 4, R["kuro"][2])

    c.set(5, 5, R["ibushi"][5])
    c.set(6, 5, R["ibushi"][6])
    c.set(7, 5, R["kuro"][4])
    c.set(8, 5, R["kuro"][3])
    c.set(9, 5, R["kuro"][1])

    c.set(4, 6, R["kuro"][4])
    c.set(5, 6, R["ibushi"][5])
    c.set(6, 6, R["kuro"][4])
    c.set(7, 6, R["kuro"][3])
    c.set(8, 6, R["kuro"][2])
    c.set(9, 6, R["kuro"][1])
    c.set(10, 6, R["kuro"][0])

    c.hline(3, 11, 7, R["kuro"][3])
    c.set(3, 7, R["ibushi"][5])
    c.set(4, 7, R["kuro"][5])
    c.set(10, 7, R["kuro"][1])
    c.set(11, 7, R["kuro"][0])

    c.hline(3, 11, 8, R["kuro"][0])
    c.set(4, 8, R["kuro"][2])
    c.set(5, 8, R["orange"][3])  # warm under-brim glow
    c.set(6, 8, R["yellow"][3])
    c.set(8, 8, R["orange"][2])

    return c.save("jp-c-gaado-light.png")


# ---------------------------------------------------------------------------
# 5. jp-c-lamp-post.png — 16x64 modern slender steel curved streetlamp
# ---------------------------------------------------------------------------
def draw_lamp_post() -> Path:
    c = Canvas(16, 64)
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Opaque ground shadow
    c.hline(4, 13, 59, sh1)
    c.hline(3, 15, 60, sh0)
    c.hline(5, 14, 61, sh1)

    # Concrete footing pad (x=2..9, y=58..60)
    c.hline(3, 8, 58, R["concrete"][5])
    c.set(9, 58, R["concrete"][2])
    c.hline(2, 8, 59, R["concrete"][3])
    c.set(2, 59, R["concrete"][4])
    c.set(9, 59, R["concrete"][1])
    c.hline(2, 9, 60, R["concrete"][0])

    # Anchored 3/4 steel flange plate with 4 corner bolts (x=3..8, y=55..57)
    c.hline(3, 8, 55, R["steel"][4])
    c.hline(3, 8, 56, R["steel"][3])
    c.hline(3, 8, 57, R["steel"][1])
    for bx, by in [(3, 55), (8, 55), (4, 56), (7, 56)]:
        c.set(bx, by, R["steel"][6])

    # Tapered lower steel base sleeve (x=4..7, y=42..54)
    c.set(4, 42, R["steel"][6])
    c.set(5, 42, R["steel"][5])
    c.set(6, 42, R["steel"][3])
    c.set(7, 42, R["steel"][1])
    for y in range(43, 55):
        c.set(4, y, R["steel"][5])
        c.set(5, y, R["steel"][4])
        c.set(6, y, R["steel"][2])
        c.set(7, y, R["steel"][0])
    # Maintenance hatch panel seam on base sleeve
    for y in range(46, 52):
        c.set(5, y, R["steel"][3] if y not in (46, 51) else R["steel"][1])
    c.set(6, 49, R["steel"][5])  # tiny lock latch

    # Slender upper cylindrical steel shaft (x=4..6, y=9..41)
    for y in range(9, 42):
        c.set(4, y, R["steel"][5])
        c.set(5, y, R["steel"][3])
        c.set(6, y, R["steel"][1])

    # Municipal blue/white street utility collar band (y=26..29)
    c.set(4, 26, R["coolwhite"][5])
    c.set(5, 26, R["coolwhite"][4])
    c.set(6, 26, R["coolwhite"][2])
    for y in (27, 28):
        c.set(4, y, R["blue"][4])
        c.set(5, y, R["blue"][3])
        c.set(6, y, R["blue"][1])
    c.set(5, 27, R["coolwhite"][5])
    c.set(4, 29, R["coolwhite"][4])
    c.set(5, 29, R["coolwhite"][3])
    c.set(6, 29, R["coolwhite"][1])

    # Upper collar joint (y=15)
    c.set(4, 15, R["steel"][6])
    c.set(5, 15, R["steel"][4])
    c.set(6, 15, R["steel"][0])

    # Curved steel gooseneck arch arm (sweeping from (4..6, 9) up-right to hood)
    arm_top = [(4, 8), (5, 7), (5, 6), (6, 5), (7, 4), (8, 4), (9, 4)]
    arm_mid = [(5, 8), (6, 7), (6, 6), (7, 5), (8, 5), (9, 5)]
    arm_bot = [(6, 8), (7, 7), (7, 6), (8, 6), (9, 6)]
    for ax, ay in arm_bot:
        c.set(ax, ay, R["steel"][1])
    for ax, ay in arm_mid:
        c.set(ax, ay, R["steel"][4])
    for ax, ay in arm_top:
        c.set(ax, ay, R["steel"][6])

    # 3/4 Sleek modern luminaire hood (x=8..15, y=4..10)
    # Visible 3/4 silver-steel upper shell (y=5..7)
    c.hline(9, 13, 5, R["steel"][6])
    c.set(14, 5, R["steel"][4])
    c.hline(8, 14, 6, R["steel"][5])
    c.set(9, 6, R["steel"][6])
    c.set(10, 6, R["steel"][6])
    c.set(15, 6, R["steel"][2])
    c.hline(8, 15, 7, R["steel"][3])
    c.set(8, 7, R["steel"][4])
    c.set(15, 7, R["steel"][0])

    # Glowing warm LED/sodium underside lens (x=9..14, y=8..10)
    c.set(8, 8, R["steel"][1])
    c.hline(9, 14, 8, R["yellow"][5])
    c.set(10, 8, R["cream"][6])
    c.set(11, 8, R["cream"][6])
    c.set(12, 8, R["cream"][6])
    c.set(15, 8, R["steel"][0])

    c.set(9, 9, R["orange"][4])
    c.hline(10, 13, 9, R["yellow"][5])
    c.set(11, 9, R["cream"][6])
    c.set(12, 9, R["cream"][6])
    c.set(14, 9, R["orange"][4])

    c.hline(10, 13, 10, R["orange"][4])
    c.set(11, 10, R["yellow"][4])
    c.set(12, 10, R["yellow"][4])

    # Subtle warm light glint on upper pole
    c.set(6, 10, R["yellow"][3])
    c.set(6, 11, R["orange"][3])

    return c.save("jp-c-lamp-post.png")


# ---------------------------------------------------------------------------
# 6-8. 3/4 Japanese Drink Vending Machines (32x32, 2x2 tiles)
# ---------------------------------------------------------------------------
def draw_vending_machine(variant: str, filename: str) -> Path:
    c = Canvas(32, 32)
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    if variant == "aka":
        b_out = R["red"][0]
        b_side_dk = R["red"][1]
        b_side = R["red"][2]
        b_main = R["red"][3]
        b_lit = R["red"][4]
        b_hi = R["red"][5]
        fascia_bg = R["red"][3]
        header_stripe = R["white"][6]
        header_sub = R["red"][4]
        cans = [
            # 3 rows x 5 cans: (top_col, bot_col, hot_or_cold_dot)
            [
                (R["red"][4], R["white"][6], R["blue"][4]),
                (R["red"][3], R["red"][4], R["blue"][4]),
                (R["orange"][5], R["orange"][3], R["blue"][4]),
                (R["yellow"][5], R["yellow"][3], R["blue"][4]),
                (R["green"][4], R["green"][2], R["blue"][4]),
            ],
            [
                (R["blue"][5], R["white"][6], R["blue"][4]),
                (R["blue"][3], R["blue"][4], R["blue"][4]),
                (R["glass"][5], R["white"][5], R["blue"][4]),
                (R["pink"][4], R["white"][6], R["blue"][4]),
                (R["teal"][4], R["teal"][2], R["blue"][4]),
            ],
            [
                (R["cedar"][4], R["wood"][2], R["red"][4]),
                (R["cream"][5], R["cedar"][3], R["red"][4]),
                (R["yellow"][4], R["orange"][3], R["red"][4]),
                (R["aka"][4], R["cream"][5], R["red"][4]),
                (R["green"][3], R["cream"][5], R["red"][4]),
            ],
        ]
    elif variant == "sora":
        b_out = R["blue"][0]
        b_side_dk = R["blue"][1]
        b_side = R["blue"][2]
        b_main = R["coolwhite"][4]
        b_lit = R["coolwhite"][5]
        b_hi = R["white"][6]
        fascia_bg = R["blue"][3]
        header_stripe = R["blue"][4]
        header_sub = R["white"][6]
        cans = [
            [
                (R["blue"][4], R["white"][6], R["blue"][4]),
                (R["blue"][4], R["white"][6], R["blue"][4]),
                (R["glass"][5], R["blue"][3], R["blue"][4]),
                (R["white"][6], R["blue"][4], R["blue"][4]),
                (R["teal"][4], R["white"][6], R["blue"][4]),
            ],
            [
                (R["yellow"][5], R["white"][6], R["blue"][4]),
                (R["orange"][4], R["yellow"][5], R["blue"][4]),
                (R["green"][4], R["white"][6], R["blue"][4]),
                (R["pink"][4], R["pink"][5], R["blue"][4]),
                (R["red"][4], R["white"][6], R["blue"][4]),
            ],
            [
                (R["blue"][3], R["coolwhite"][5], R["blue"][4]),
                (R["glass"][4], R["white"][6], R["blue"][4]),
                (R["cedar"][3], R["cream"][5], R["red"][4]),
                (R["wood"][3], R["yellow"][4], R["red"][4]),
                (R["orange"][4], R["cream"][5], R["red"][4]),
            ],
        ]
    else:  # midori (Japanese green tea vending machine: deep green + cream trim)
        b_out = R["green"][0]
        b_side_dk = R["midori"][1]
        b_side = R["green"][1]
        b_main = R["green"][2]
        b_lit = R["green"][3]
        b_hi = R["midori"][5]
        fascia_bg = R["cream"][5]
        header_stripe = R["cream"][6]
        header_sub = R["green"][2]
        cans = [
            [
                (R["foliage"][5], R["green"][2], R["blue"][4]),
                (R["foliage"][6], R["green"][3], R["blue"][4]),
                (R["green"][4], R["cream"][5], R["blue"][4]),
                (R["midori"][5], R["midori"][2], R["blue"][4]),
                (R["moss"][4], R["green"][2], R["blue"][4]),
            ],
            [
                (R["orange"][4], R["cedar"][2], R["blue"][4]),
                (R["yellow"][4], R["wood"][3], R["blue"][4]),
                (R["cream"][6], R["teal"][3], R["blue"][4]),
                (R["foliage"][5], R["cream"][6], R["blue"][4]),
                (R["cedar"][4], R["cream"][4], R["blue"][4]),
            ],
            [
                (R["green"][3], R["yellow"][4], R["red"][4]),
                (R["orange"][4], R["red"][2], R["red"][4]),
                (R["cedar"][3], R["cream"][5], R["red"][4]),
                (R["foliage"][4], R["green"][1], R["red"][4]),
                (R["cream"][5], R["orange"][3], R["red"][4]),
            ],
        ]

    # 1. Opaque right & bottom cast ground shadow
    c.rect(26, 25, 29, 29, sh1)
    c.rect(26, 26, 28, 29, sh0)
    c.hline(5, 29, 29, sh0)
    c.hline(6, 28, 30, sh1)

    # 2. 3/4 Slanted/Stepped Top Cap Plane (y=2..7, clearly visible roof depth!)
    top_fill = R["blue"][4] if variant == "sora" else b_lit
    top_mid = R["blue"][3] if variant == "sora" else b_main
    top_hi = R["glass"][6] if variant == "sora" else b_hi

    c.hline(6, 26, 2, b_out)
    c.hline(5, 25, 3, top_mid)
    c.set(5, 3, b_out)
    c.set(26, 3, b_out)

    c.hline(4, 24, 4, top_fill)
    c.set(4, 4, b_out)
    # Recessed roof vent seam in center of top plane
    c.hline(9, 20, 4, top_mid)
    c.set(25, 4, b_side)
    c.set(26, 4, b_out)

    c.hline(4, 23, 5, top_fill)
    c.set(3, 5, b_out)
    c.hline(8, 19, 5, top_hi)
    c.set(24, 5, b_side)
    c.set(25, 5, b_side_dk)
    c.set(26, 5, b_out)

    c.hline(3, 23, 6, top_hi)
    c.set(3, 6, b_out)
    c.set(24, 6, b_side)
    c.set(25, 6, b_side_dk)
    c.set(26, 6, b_out)

    # Front cornice lip y=7
    c.hline(3, 23, 7, top_mid)
    c.set(3, 7, b_out)
    c.hline(4, 15, 7, top_hi)
    c.set(24, 7, b_side_dk)
    c.set(25, 7, b_side_dk)
    c.set(26, 7, b_out)

    # 3. Right 3D Side Wall (x=24..26, y=8..28)
    for y in range(8, 28):
        c.set(24, y, b_side)
        c.set(25, y, b_side_dk)
        c.set(26, y, b_out)
    # Side cooling louver vents near bottom of right wall
    for vy in (22, 24, 26):
        c.set(24, vy, b_out)
        c.set(25, vy, R["kuro"][0])

    # 4. Front Cabinet Body (x=3..23, y=8..28)
    c.rect(3, 8, 23, 27, b_main)
    # Left & right front vertical edges
    c.vline(3, 8, 28, b_out)
    c.vline(4, 8, 27, b_lit)
    c.vline(23, 8, 27, b_side)

    # Optional two-tone fascia styling (blue lower wave on sora, cream frame on midori)
    if variant == "sora":
        c.rect(5, 22, 22, 27, fascia_bg)
        c.hline(5, 22, 22, R["glass"][5])
    elif variant == "midori":
        c.rect(5, 8, 22, 9, fascia_bg)
        c.vline(5, 10, 21, R["cream"][4])
        c.vline(22, 10, 21, R["cream"][3])

    # Header brand banner (x=5..22, y=8..9)
    c.hline(6, 21, 8, header_stripe)
    c.hline(6, 21, 9, header_sub)
    # Crisp mini pixel logo motif in header
    c.set(8, 8, header_sub)
    c.set(9, 9, header_stripe)
    c.set(12, 8, header_sub)
    c.set(15, 9, header_stripe)
    c.set(18, 8, header_sub)

    # 5. Lit Upper Glass Display Window (x=5..21, y=10..20)
    c.rect(5, 10, 21, 20, R["steel"][1])  # dark steel bezel
    c.rect(6, 11, 20, 19, R["coolwhite"][5] if variant != "midori" else R["cream"][6])

    # Draw 3 shelves x 5 mini cans/bottles
    shelf_ys = [(11, 12, 13), (14, 15, 16), (17, 18, 19)]
    can_xs = [6, 9, 12, 15, 18]
    for r_idx, (cy0, cy1, sy) in enumerate(shelf_ys):
        # Shelf bar + hot/cold button strip
        c.hline(6, 20, sy, R["kuro"][2])
        for c_idx, cx in enumerate(can_xs):
            top_c, bot_c, dot_c = cans[r_idx][c_idx]
            # 2x2 mini can/bottle with silver cap glint
            c.set(cx, cy0, top_c)
            c.set(cx + 1, cy0, R["white"][6] if r_idx == 0 and c_idx == 0 else top_c)
            c.set(cx, cy1, bot_c)
            c.set(cx + 1, cy1, bot_c)
            # Tiny selection button & hot/cold LED dot on shelf bar
            c.set(cx, sy, dot_c)
            c.set(cx + 1, sy, R["steel"][4])

    # Subtle diagonal glass reflection in upper-left of display
    c.set(6, 11, R["white"][6])
    c.set(7, 11, R["glass"][6])
    c.set(6, 12, R["glass"][6])

    # 6. Control Strip, Coin/Bill Mechanism & Digital Display (y=21..25)
    c.hline(5, 16, 21, R["kuro"][2])
    for bx in (6, 9, 12, 15):
        c.set(bx, 21, R["steel"][5])

    # Right payment console (x=18..22, y=21..26)
    c.rect(18, 21, 22, 26, R["kuro"][1])
    c.set(19, 21, R["green"][4])   # glowing 7-seg price LED
    c.set(20, 21, R["green"][3])
    c.set(21, 22, R["steel"][6])   # coin slot
    c.set(19, 23, R["yellow"][4])  # bill slot arrow
    c.set(20, 23, R["kuro"][0])    # bill intake
    c.rect(20, 25, 21, 26, R["kuro"][0])  # coin return cup

    # 7. Recessed Bottom Pickup Flap (x=6..16, y=23..26)
    c.hline(6, 16, 23, R["kuro"][0])      # deep upper recess shadow
    c.rect(6, 24, 16, 25, R["glass"][1])  # dark smoked acrylic push flap
    c.hline(7, 15, 24, R["steel"][4])     # silver push bar
    c.set(8, 25, R["glass"][3])           # acrylic reflection
    c.set(9, 25, R["glass"][2])
    c.hline(6, 16, 26, R["steel"][2])     # bottom tray sill

    # 8. Sturdy Dark Steel Kickplate Base (y=28)
    c.hline(3, 25, 28, R["kuro"][0])
    c.hline(4, 22, 28, R["kuro"][1])

    return c.save(filename)


# ---------------------------------------------------------------------------
# 9. jp-c-bench.png — 32x16 3/4 Japanese wooden-slat park bench
# ---------------------------------------------------------------------------
def draw_bench() -> Path:
    c = Canvas(32, 16)
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # 1. Opaque ground shadow under legs & seat
    c.hline(3, 29, 14, sh1)
    c.hline(2, 7, 14, sh0)
    c.hline(14, 18, 14, sh0)
    c.hline(26, 30, 14, sh0)
    c.hline(3, 7, 15, sh1)
    c.hline(15, 18, 15, sh1)
    c.hline(26, 30, 15, sh1)

    # Under-bench dark iron stretcher & center leg (x=15..16, y=12..14)
    c.hline(5, 26, 12, R["kuro"][0])
    c.vline(15, 12, 14, R["kuro"][3])
    c.vline(16, 12, 14, R["kuro"][0])

    # Vertical iron backrest support spines (visible through slat gaps at x=10, 21)
    for sx in (10, 21):
        c.vline(sx, 1, 7, R["kuro"][1])

    # 2. Wooden Backrest Slats (2 distinct planks with wood grain, x=4..27, y=1..6)
    # Upper backrest plank (y=1..3)
    c.hline(4, 27, 1, R["cedar"][5])
    c.hline(5, 18, 1, R["cedar"][6])
    c.hline(4, 27, 2, R["cedar"][4])
    for gx in (7, 13, 19, 24):
        c.set(gx, 2, R["cedar"][3])
    c.hline(4, 27, 3, R["wood"][2])
    # Reveal iron spine notch between planks at y=3
    c.set(10, 3, R["kuro"][0])
    c.set(21, 3, R["kuro"][0])

    # Lower backrest plank (y=4..6)
    c.hline(4, 27, 4, R["cedar"][5])
    c.hline(4, 27, 5, R["cedar"][3])
    for gx in (6, 12, 16, 23):
        c.set(gx, 5, R["cedar"][4])
    c.hline(4, 27, 6, R["wood"][1])  # deep crease where backrest meets seat

    # 3. Angled 3/4 Wooden Seat Planks (x=3..28, y=7..11 — wide 5px top plane!)
    # Rear seat plank (y=7..8)
    c.hline(4, 27, 7, R["cedar"][5])
    c.hline(4, 27, 8, R["cedar"][4])
    for gx in (8, 14, 20, 25):
        c.set(gx, 8, R["cedar"][5])

    # Subtle slat seam between rear & front seat planks (y=9)
    c.hline(4, 27, 9, R["wood"][3])
    for gx in (10, 16, 21):
        c.set(gx, 9, R["wood"][1])

    # Front sunlit bullnose seat plank (y=10..11)
    c.hline(4, 27, 10, R["cedar"][6])
    for gx in (9, 15, 22):
        c.set(gx, 10, R["cedar"][5])
    c.hline(4, 27, 11, R["cedar"][2])
    c.set(4, 11, R["wood"][2])
    c.set(27, 11, R["wood"][2])

    # 4. Dark Cast-Iron Curved Side Armrests & Legs (left x=2..4, right x=27..29)
    # Left cast-iron frame
    c.vline(3, 1, 6, R["kuro"][4])
    c.vline(4, 1, 6, R["kuro"][1])
    # Curved 3/4 left armrest top (y=5..8)
    c.set(2, 6, R["kuro"][4])
    c.set(3, 5, R["ibushi"][5])
    c.set(2, 7, R["ibushi"][5])
    c.set(3, 7, R["kuro"][4])
    c.set(4, 7, R["kuro"][1])
    c.set(2, 8, R["kuro"][5])
    c.set(3, 8, R["kuro"][2])
    # Left front & rear legs (y=9..14)
    for y in range(9, 15):
        c.set(2, y, R["kuro"][3] if y < 13 else R["kuro"][2])
        c.set(3, y, R["kuro"][1])
    c.set(4, 12, R["kuro"][2])
    c.set(4, 13, R["kuro"][0])

    # Right cast-iron frame
    c.vline(27, 1, 6, R["kuro"][3])
    c.vline(28, 1, 6, R["kuro"][0])
    # Curved 3/4 right armrest top (y=5..8)
    c.set(28, 5, R["ibushi"][5])
    c.set(29, 6, R["kuro"][2])
    c.set(27, 7, R["ibushi"][5])
    c.set(28, 7, R["kuro"][3])
    c.set(29, 7, R["kuro"][0])
    c.set(27, 8, R["kuro"][4])
    c.set(28, 8, R["kuro"][2])
    c.set(29, 8, R["kuro"][0])
    # Right front & rear legs (y=9..14)
    for y in range(9, 15):
        c.set(27, y, R["kuro"][3] if y < 13 else R["kuro"][2])
        c.set(28, y, R["kuro"][1])
        if y <= 13:
            c.set(29, y, R["kuro"][0])

    return c.save("jp-c-bench.png")


# ---------------------------------------------------------------------------
# 10. jp-c-stone-lantern.png — 16x32 carved granite Japanese toro lantern
# ---------------------------------------------------------------------------
def draw_stone_lantern() -> Path:
    c = Canvas(16, 32)
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]
    st = R["stone"]
    ms = R["moss"]

    # 1. Opaque ground shadow
    c.hline(4, 14, 28, sh1)
    c.hline(3, 15, 29, sh0)
    c.hline(5, 13, 30, sh1)

    # 2. Kiso — Tiered Carved Granite Pedestal Base (x=2..12, y=25..29)
    c.hline(4, 10, 25, st[4])
    c.set(4, 25, st[5])
    c.set(10, 25, st[2])

    c.hline(3, 11, 26, st[5])
    c.set(3, 26, st[6])
    c.set(4, 26, ms[3])  # moss patch on pedestal step
    c.set(5, 26, ms[2])
    c.set(10, 26, st[3])
    c.set(11, 26, st[2])

    for y in (27, 28):
        c.set(2, y, st[2])
        c.set(3, y, st[4])
        c.set(4, y, st[4] if y == 27 else ms[2])
        c.hline(5, 8, y, st[3])
        c.set(9, y, st[2])
        c.set(10, y, st[1])
        c.set(11, y, st[1])
        c.set(12, y, st[0])
    c.hline(2, 12, 29, st[0])

    # 3. Sao — Carved Granite Pillar + Middle Ring (x=5..9, y=20..24)
    for y in range(20, 25):
        c.set(5, y, st[5])
        c.set(6, y, st[4])
        c.set(7, y, st[3])
        c.set(8, y, st[2])
        c.set(9, y, st[1])
    # Carved central node band at y=22
    c.set(4, 22, st[4])
    c.set(5, 22, st[6])
    c.set(9, 22, st[2])
    c.set(10, 22, st[0])

    # 4. Chudai — Projecting Lotus Platform (x=3..11, y=17..19)
    c.hline(3, 11, 17, st[5])
    c.set(3, 17, st[6])
    c.set(4, 17, ms[3])
    c.set(10, 17, st[3])
    c.set(11, 17, st[1])

    c.hline(3, 11, 18, st[3])
    c.set(3, 18, st[4])
    c.set(5, 18, st[4])
    c.set(7, 18, st[4])
    c.set(10, 18, st[1])
    c.set(11, 18, st[0])

    c.hline(4, 10, 19, st[1])
    c.set(4, 19, st[2])
    c.set(10, 19, st[0])

    # 5. Hibukuro — Warm Glowing Paper Firebox Chamber (x=4..10, y=12..16)
    for y in range(12, 17):
        c.set(4, y, st[4] if y > 12 else st[2])  # left stone pillar
        c.set(9, y, st[2])                       # right-front stone mullion
        c.set(10, y, st[1])                      # right shaded stone face
        # Warm glowing shoji lattice window (x=5..8)
        c.set(5, y, R["orange"][4] if y != 14 else R["orange"][2])
        c.set(6, y, R["cream"][6] if y in (13, 14) else R["yellow"][5])
        c.set(7, y, R["yellow"][5] if y in (13, 14) else R["yellow"][4])
        c.set(8, y, R["orange"][4] if y != 14 else R["orange"][2])
    # Wooden lattice cross-bar subtle detail
    c.set(6, 12, R["orange"][3])
    c.set(7, 12, R["orange"][3])

    # 6. Kasa — Mossy Pyramidal Carved Granite Roof + Hoju Finial (y=2..11)
    # Hoju lotus bud finial (y=2..4)
    c.set(7, 2, st[6])
    c.set(6, 3, st[5])
    c.set(7, 3, st[4])
    c.set(8, 3, st[2])
    c.set(6, 4, st[4])
    c.set(7, 4, st[3])
    c.set(8, 4, st[1])

    # Pyramidal slopes (y=5..9)
    roof_rows = [
        (5, 5, 9),
        (6, 4, 10),
        (7, 3, 11),
        (8, 2, 12),
        (9, 1, 13),
    ]
    for ry, x0, x1 in roof_rows:
        for rx in range(x0, x1 + 1):
            if rx == x0:
                col = st[5] if ry < 9 else st[6]
            elif rx < 7:
                col = st[5] if (rx + ry) % 2 == 0 else st[4]
            elif rx == 7:
                col = st[4]
            elif rx < x1:
                col = st[3] if rx <= 9 else st[2]
            else:
                col = st[1]
            c.set(rx, ry, col)

    # Upturned warabi-te corner curls at y=8..9
    c.set(1, 8, st[5])
    c.set(13, 8, st[2])

    # Lush temple moss patches nestled naturally on the granite roof
    moss_pts = [
        (5, 5, ms[3]), (6, 5, ms[4]),
        (4, 6, ms[3]), (5, 6, ms[4]), (6, 6, ms[2]),
        (3, 7, ms[2]), (4, 7, ms[3]), (9, 7, ms[2]), (10, 7, ms[1]),
        (3, 8, ms[3]), (8, 8, ms[2]), (9, 8, ms[3]), (10, 8, ms[1]),
        (2, 9, ms[2]), (9, 9, ms[1]),
    ]
    for mx, my, mcol in moss_pts:
        c.set(mx, my, mcol)

    # Thick carved eaves rim (y=10) & under-eaves shadow (y=11)
    c.hline(2, 12, 10, st[2])
    c.hline(2, 6, 10, st[4])
    c.set(11, 10, st[1])
    c.set(12, 10, st[0])
    c.hline(4, 10, 11, st[0])
    c.set(6, 11, R["orange"][2])  # warm firebox bounce under eaves
    c.set(7, 11, R["orange"][2])

    return c.save("jp-c-stone-lantern.png")


# ---------------------------------------------------------------------------
# 11. jp-c-in-cv-hotcase.png — 16x16 konbini stainless hot-snack glass warmer
# ---------------------------------------------------------------------------
def draw_konbini_hotcase() -> Path:
    c = Canvas(16, 16)
    st = R["steel"]

    # Opaque counter shadow (y=14)
    c.hline(2, 14, 14, R["asphalt"][0])
    c.set(2, 14, R["pavement"][0])
    c.set(14, 13, R["pavement"][0])

    # 1. Top Rear Stainless Frame Rail (y=1, x=2..13)
    c.set(2, 1, st[2])
    c.hline(3, 11, 1, st[6])
    c.set(12, 1, st[4])
    c.set(13, 1, st[1])

    # 2. 3/4 Slanted Glass Top Roof & Upper Snack Rack (y=2..5)
    # Warm interior heat-lamp glow + glass diagonal reflection
    c.set(2, 2, st[5])
    c.set(3, 2, R["white"][6])       # specular glass streak
    c.set(4, 2, R["glass"][6])
    c.hline(5, 11, 2, R["yellow"][5])  # warm top lamp glow
    c.set(8, 2, R["cream"][6])
    c.set(12, 2, st[4])
    c.set(13, 2, st[2])

    c.set(1, 3, st[4])
    c.set(2, 3, R["glass"][6])       # diagonal glass glint
    c.set(3, 3, R["coolwhite"][5])
    c.hline(4, 11, 3, R["cream"][5])
    c.set(12, 3, st[4])
    c.set(13, 3, R["glass"][3])      # 3D right side glass pane
    c.set(14, 3, st[1])

    # Upper slanted snack trays (y=4..5): karaage, croquettes, yakitori
    for y in (4, 5):
        c.set(1, y, st[5] if y == 4 else st[4])
        c.set(12, y, st[5])
        c.set(13, y, R["glass"][2])
        c.set(14, y, st[1])

    # Tray 1 (left, x=2..4): golden karaage nuggets
    c.set(2, 4, R["orange"][5])
    c.set(3, 4, R["yellow"][4])
    c.set(4, 4, R["orange"][4])
    c.hline(2, 4, 5, R["kuro"][2])   # dark tray liner
    c.set(3, 5, R["orange"][3])

    c.set(5, 4, st[3])               # tray divider
    c.set(5, 5, st[2])

    # Tray 2 (middle, x=6..8): crispy korokke croquettes
    c.set(6, 4, R["orange"][4])
    c.set(7, 4, R["orange"][5])
    c.set(8, 4, R["cedar"][4])
    c.hline(6, 8, 5, R["red"][1])    # warm tray liner
    c.set(7, 5, R["orange"][3])

    c.set(9, 4, st[3])               # tray divider
    c.set(9, 5, st[2])

    # Tray 3 (right, x=10..11): golden skewer / frank
    c.set(10, 4, R["yellow"][5])
    c.set(11, 4, R["orange"][4])
    c.set(10, 5, R["orange"][3])
    c.set(11, 5, R["kuro"][2])

    # 3. Middle Stainless Shelf Bar (y=6)
    c.set(1, 6, st[4])
    c.hline(2, 11, 6, st[5])
    c.set(12, 6, st[6])
    c.set(13, 6, st[3])
    c.set(14, 6, st[1])

    # 4. Lower Front Glass Showcase & Golden Cutlets / Steamed Buns (y=7..9)
    for y in (7, 8, 9):
        c.set(1, y, st[4])
        c.set(12, y, st[5])
        c.set(13, y, R["glass"][2] if y < 9 else st[2])
        c.set(14, y, st[0])

    # Lower compartment warm glow & snacks
    # Left (x=2..4): golden Famichiki fried chicken fillets
    c.set(2, 7, R["glass"][6])       # small glass corner glint
    c.set(3, 7, R["orange"][5])
    c.set(4, 7, R["yellow"][4])
    c.set(2, 8, R["orange"][4])
    c.set(3, 8, R["orange"][3])
    c.set(4, 8, R["orange"][5])
    c.hline(2, 4, 9, R["kuro"][2])

    c.vline(5, 7, 9, st[2])          # center divider

    # Center (x=6..8): golden-brown menchi-katsu / hash browns
    c.set(6, 7, R["yellow"][5])
    c.set(7, 7, R["orange"][4])
    c.set(8, 7, R["orange"][5])
    c.set(6, 8, R["orange"][3])
    c.set(7, 8, R["cedar"][4])
    c.set(8, 8, R["orange"][3])
    c.hline(6, 8, 9, R["red"][1])

    c.vline(9, 7, 9, st[2])          # right divider

    # Right (x=10..11): plump warm white nikuman buns
    c.set(10, 7, R["cream"][6])
    c.set(11, 7, R["white"][6])
    c.set(10, 8, R["cream"][5])
    c.set(11, 8, R["cream"][6])
    c.hline(10, 11, 9, st[3])

    # 5. Thin Price-Tag Rail (y=10)
    c.set(1, 10, st[2])
    c.hline(2, 11, 10, st[3])
    for tx, tc in [(3, R["white"][6]), (4, R["red"][3]), (7, R["white"][6]), (8, R["red"][3]), (10, R["white"][6])]:
        c.set(tx, 10, tc)
    c.set(12, 10, st[4])
    c.set(13, 10, st[2])
    c.set(14, 10, st[0])

    # 6. Brushed Stainless-Steel Counter Base (y=11..13)
    c.set(1, 11, st[3])
    c.hline(2, 11, 11, st[6])
    c.set(12, 11, st[5])
    c.set(13, 11, st[2])
    c.set(14, 11, st[0])

    c.set(1, 12, st[2])
    c.hline(2, 11, 12, st[4])
    c.set(3, 12, st[1])              # vent slot
    c.set(5, 12, st[1])              # vent slot
    c.set(10, 12, R["orange"][4])    # warm power indicator LED
    c.set(11, 12, R["kuro"][1])      # thermostat dial
    c.set(12, 12, st[3])
    c.set(13, 12, st[1])
    c.set(14, 12, st[0])

    c.hline(1, 13, 13, st[0])
    c.hline(2, 11, 13, st[1])

    return c.save("jp-c-in-cv-hotcase.png")


EXPECTED_SPECS: list[tuple[str, int, int]] = [
    ("jp-c-bike-sora.png", 32, 32),
    ("jp-c-bike-aka.png", 32, 32),
    ("jp-c-bike-midori.png", 32, 32),
    ("jp-c-gaado-light.png", 16, 32),
    ("jp-c-lamp-post.png", 16, 64),
    ("jp-c-vending-aka.png", 32, 32),
    ("jp-c-vending-sora.png", 32, 32),
    ("jp-c-vending-midori.png", 32, 32),
    ("jp-c-bench.png", 32, 16),
    ("jp-c-stone-lantern.png", 16, 32),
    ("jp-c-in-cv-hotcase.png", 16, 16),
]


def main() -> None:
    draw_bicycle("sora", "jp-c-bike-sora.png")
    draw_bicycle("aka", "jp-c-bike-aka.png")
    draw_bicycle("midori", "jp-c-bike-midori.png")
    draw_gaado_light()
    draw_lamp_post()
    draw_vending_machine("aka", "jp-c-vending-aka.png")
    draw_vending_machine("sora", "jp-c-vending-sora.png")
    draw_vending_machine("midori", "jp-c-vending-midori.png")
    draw_bench()
    draw_stone_lantern()
    draw_konbini_hotcase()

    allowed = load_palette(PALETTE_PATH)
    all_ok = True
    for fname, exp_w, exp_h in EXPECTED_SPECS:
        fpath = OUT_DIR / fname
        rep = verify_sprite(fpath, allowed, forbid_pure_black=True)
        dim_ok = (rep.width == exp_w) and (rep.height == exp_h)
        status = "PASS" if (rep.ok and dim_ok) else "FAIL"
        if status != "PASS":
            all_ok = False
        print(
            f"[{status}] {fname:24s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:3d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha={rep.pixel_sha256[:12]}"
        )
    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
