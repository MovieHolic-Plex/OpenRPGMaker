#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J16 Japanese Vehicles — Batch j16_b06
(물류 트럭·택배차·쓰레기차·공사차량 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (parked unmanned vehicles & machinery)
  - True 3/4 top-down orthographic perspective (deep horizontal top planes)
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
    ("jp-j16-courier-truck-j", 5, 3, "A"),
    ("jp-j16-konbini-truck-j", 5, 3, "A"),
    ("jp-j16-garbage-truck-b", 5, 3, "A"),
    ("jp-j16-dekotora-chrome", 5, 3, "A"),
    ("jp-j16-dump-truck-jp", 5, 3, "A"),
    ("jp-j16-mini-excavator", 4, 3, "A"),
    ("jp-j16-forklift-wh-jp", 3, 2, "B"),
    ("jp-j16-tow-truck-jp", 5, 3, "A"),
    ("jp-j16-tanker-fuel-jp", 5, 3, "A"),
    ("jp-j16-tractor-red-jp", 4, 2, "B"),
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

    def save(self, stem: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{stem}.png")


# ---------------------------------------------------------------------------
# Shared Heavy-Vehicle Helpers (Truck Wheels, Glass Glints, Cab Shell)
# ---------------------------------------------------------------------------
def draw_truck_wheel_9(c: Canvas, x0: int, y0: int, hub_style: str = "steel") -> None:
    """9x9 heavy commercial 2-ton/4-ton truck tire with wheel-well arch & multi-lug drum."""
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    red = P["red"]
    yellow = P["yellow"]

    # Wheel-well dark arch cutout
    c.hline(x0 + 2, x0 + 6, y0 - 1, kuro[0])
    c.set(x0 + 1, y0, kuro[0])
    c.set(x0 + 7, y0, kuro[0])
    c.vline(x0 - 1, y0 + 2, y0 + 5, kuro[0])
    c.vline(x0 + 9, y0 + 2, y0 + 5, kuro[0])

    # Chunky 9x9 rubber tire body
    c.fill_rect(x0 + 2, y0, x0 + 6, y0 + 8, kuro[1])
    c.fill_rect(x0 + 1, y0 + 1, x0 + 7, y0 + 7, kuro[1])
    c.fill_rect(x0, y0 + 2, x0 + 8, y0 + 6, kuro[1])

    # Top-left rubber tread highlight & bottom contact shadow
    c.hline(x0 + 2, x0 + 5, y0, kuro[2])
    c.set(x0 + 1, y0 + 1, kuro[2])
    c.set(x0, y0 + 3, kuro[2])
    c.hline(x0 + 2, x0 + 6, y0 + 8, kuro[0])
    c.set(x0 + 1, y0 + 7, kuro[0])
    c.set(x0 + 7, y0 + 7, kuro[0])

    # 5x5 steel/chrome multi-lug truck rim
    if hub_style == "dekotora":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 6, y0 + 6, steel[5])
        c.set(x0 + 2, y0 + 2, cw[5])
        c.set(x0 + 3, y0 + 2, steel[6])
        c.set(x0 + 2, y0 + 3, steel[6])
        c.fill_rect(x0 + 3, y0 + 3, x0 + 5, y0 + 5, red[3])
        c.set(x0 + 4, y0 + 4, yellow[5])
    elif hub_style == "heavy":
        c.fill_rect(x0 + 2, y0 + 2, x0 + 6, y0 + 6, steel[3])
        c.hline(x0 + 2, x0 + 5, y0 + 2, steel[5])
        c.vline(x0 + 2, y0 + 2, y0 + 5, steel[5])
        c.fill_rect(x0 + 3, y0 + 3, x0 + 5, y0 + 5, kuro[2])
        c.set(x0 + 4, y0 + 4, steel[5])
    else:
        c.fill_rect(x0 + 2, y0 + 2, x0 + 6, y0 + 6, steel[4])
        c.set(x0 + 2, y0 + 2, steel[6])
        c.set(x0 + 3, y0 + 2, steel[5])
        c.set(x0 + 2, y0 + 3, steel[5])
        c.set(x0 + 6, y0 + 6, steel[2])
        c.fill_rect(x0 + 3, y0 + 3, x0 + 5, y0 + 5, steel[2])
        c.set(x0 + 4, y0 + 4, kuro[1])
        c.set(x0 + 3, y0 + 3, steel[5])


def paint_window_glint(c: Canvas, x1: int, y1: int, x2: int, y2: int) -> None:
    """Dark unmanned cab glass with crisp diagonal sky reflection."""
    glass = P["glass"]
    c.fill_rect(x1, y1, x2, y2, glass[1])
    c.hline(x1, x2, y1, glass[0])
    if y2 - y1 >= 3:
        c.hline(x1, x2, y2, glass[2])
    span = y2 - y1
    start_x = x1 + max(1, (x2 - x1) // 2)
    for dy in range(span + 1):
        gx = start_x - dy // 2
        if x1 <= gx <= x2:
            c.set(gx, y1 + dy, glass[5])
        if x1 <= gx + 1 <= x2:
            c.set(gx + 1, y1 + dy, glass[6] if dy < 2 else glass[4])
        if x1 <= gx + 3 <= x2 and dy > 0:
            c.set(gx + 3, y1 + dy, glass[3])


def draw_side_underrun_guard(c: Canvas, x1: int, x2: int, y_top: int) -> None:
    """Iconic Japanese two-bar aluminum side underrun safety guard (巻き込み防止ガード)."""
    steel = P["steel"]
    kuro = P["kuro"]
    c.vline(x1 + 2, y_top - 1, y_top + 3, kuro[1])
    c.vline(x2 - 2, y_top - 1, y_top + 3, kuro[1])
    c.hline(x1, x2, y_top, steel[5])
    c.hline(x1, x2, y_top + 1, steel[3])
    c.hline(x1, x2, y_top + 2, steel[5])


def draw_coe_cab_right(
    c: Canvas,
    *,
    x0: int = 53,
    y_roof: int = 13,
    upper_ramp: list[RGBA],
    lower_ramp: list[RGBA],
    stripe_col: RGBA | None = None,
    bumper_chrome: bool = False,
    plate_green: bool = True,
) -> None:
    """
    Standard Japanese 2-ton/4-ton Cab-Over-Engine (Isuzu Elf / Hino Dutro style)
    facing right, with a 7px deep 3/4 roof top plane, sloped windshield,
    front Japanese under-mirror (ガッツミラー), vertical corner headlamp, and zero people.
    x spans x0..(x0+22), bottom at y=38.
    """
    kuro = P["kuro"]
    steel = P["steel"]
    glass = P["glass"]
    orange = P["orange"]
    green = P["green"]
    white = P["white"]
    cw = P["coolwhite"]

    # Cab back gap shadow
    c.vline(x0 - 1, y_roof + 2, 37, kuro[0])

    # 3/4 Cab Roof Top Plane (7px deep: y_roof .. y_roof+6)
    c.hline(x0 + 1, x0 + 15, y_roof - 1, upper_ramp[1])
    c.fill_rect(x0, y_roof, x0 + 16, y_roof + 6, upper_ramp[4])
    c.fill_rect(x0 + 1, y_roof, x0 + 14, y_roof + 2, upper_ramp[5])
    # Stamped longitudinal roof ribs
    c.hline(x0 + 2, x0 + 13, y_roof + 3, upper_ramp[3])
    c.hline(x0 + 2, x0 + 13, y_roof + 4, upper_ramp[5])
    c.hline(x0, x0 + 16, y_roof + 6, upper_ramp[5])  # crisp front/side roof drip rail
    c.hline(x0, x0 + 16, y_roof + 7, upper_ramp[2])  # 1px under-drip shadow

    # Sloped 3/4 Front Windshield (x0+17 .. x0+22, y_roof+1 .. y_roof+12)
    for i in range(6):
        wx = x0 + 17 + i
        yt = y_roof + 1 + (i * 6) // 5
        c.vline(wx, yt, y_roof + 12, glass[1])
        c.set(wx, yt, kuro[0])
        if yt + 1 <= y_roof + 11:
            c.set(wx, yt + 1, glass[5] if i in (1, 2, 3) else glass[3])
        if yt + 2 <= y_roof + 11 and i in (1, 2, 3):
            c.set(wx, yt + 2, glass[6] if i == 2 else glass[4])

    # Iconic Japanese Front Corner Under-Mirror (ガッツミラー) at right nose!
    c.hline(x0 + 22, x0 + 23, y_roof + 8, kuro[1])
    c.fill_rect(x0 + 23, y_roof + 6, x0 + 24, y_roof + 7, kuro[2])
    c.set(x0 + 23, y_roof + 6, steel[5])

    # Cab Upper Door Body (y_roof+8 .. 28)
    c.fill_rect(x0, y_roof + 8, x0 + 22, 28, upper_ramp[4])
    c.vline(x0, y_roof, 37, upper_ramp[1])
    c.vline(x0 + 22, y_roof + 8, 36, upper_ramp[1])

    # Cab Lower Door Body (29 .. 37)
    c.fill_rect(x0, 29, x0 + 22, 37, lower_ramp[3])
    c.hline(x0 + 1, x0 + 21, 29, lower_ramp[4])
    c.hline(x0 + 1, x0 + 21, 36, lower_ramp[2])
    c.hline(x0, x0 + 22, 37, lower_ramp[0])
    if stripe_col is not None:
        c.hline(x0, x0 + 21, 28, stripe_col)

    # Side Door Window (angled front bottom corner characteristic of Japanese Elf/Canter!)
    c.stroke_rect(x0 + 3, y_roof + 8, x0 + 15, y_roof + 14, kuro[1])
    paint_window_glint(c, x0 + 4, y_roof + 9, x0 + 14, y_roof + 13)
    # Side Door Mirror Arm & Housing
    c.fill_rect(x0 + 14, y_roof + 10, x0 + 16, y_roof + 13, kuro[0])
    c.set(x0 + 15, y_roof + 10, steel[4])

    # Door panel seam, vertical grab handle, step & amber turn repeater
    c.vline(x0 + 2, y_roof + 8, 36, lower_ramp[1])
    c.vline(x0 + 16, y_roof + 14, 36, lower_ramp[1])
    c.hline(x0 + 4, x0 + 6, 30, kuro[1])  # horizontal truck door handle
    c.set(x0 + 5, 30, steel[5])
    c.fill_rect(x0 + 3, 35, x0 + 7, 36, kuro[1])  # cab boarding step pocket
    c.hline(x0 + 17, x0 + 18, 32, orange[4])  # side amber blinker

    # Vertical Japanese COE Corner Headlamp + Amber Signal
    c.fill_rect(x0 + 21, 29, x0 + 22, 30, orange[4])
    c.fill_rect(x0 + 21, 31, x0 + 22, 34, cw[5])
    c.set(x0 + 22, 31, white[6])

    # Front Bumper & Commercial Green/White License Plate
    if bumper_chrome:
        c.fill_rect(x0 + 19, 35, x0 + 23, 37, steel[5])
        c.hline(x0 + 20, x0 + 23, 35, cw[5])
        c.hline(x0 + 19, x0 + 23, 37, steel[2])
    else:
        c.fill_rect(x0 + 19, 35, x0 + 23, 37, kuro[2])
        c.hline(x0 + 20, x0 + 23, 35, steel[4])
        c.hline(x0 + 19, x0 + 23, 37, kuro[0])

    if plate_green:
        c.fill_rect(x0 + 22, 35, x0 + 23, 36, green[2])
        c.set(x0 + 23, 35, white[6])
    else:
        c.fill_rect(x0 + 22, 35, x0 + 23, 36, white[6])
        c.set(x0 + 22, 36, green[3])


# ---------------------------------------------------------------------------
# 1. jp-j16-courier-truck-j (5x3 = 80x48, Class A, truck-side)
#    Iconic cream-and-green Japanese 2-ton parcel-delivery box truck with
#    tall aluminum cargo box and side access door. NO people.
# ---------------------------------------------------------------------------
def gen_courier_truck_j() -> None:
    c = Canvas(80, 48)
    cream = P["cream"]
    teal = P["teal"]
    green = P["green"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    steel = P["steel"]
    cw = P["coolwhite"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow (top-left light -> right-bottom shadow)
    c.fill_rect(6, 41, 76, 44, asphalt[0])
    c.hline(9, 77, 45, asphalt[0])

    # Dark chassis rail & fuel tank under cargo box
    c.fill_rect(9, 36, 53, 38, kuro[1])
    c.fill_rect(32, 36, 41, 39, steel[2])  # fuel tank
    c.hline(33, 40, 36, steel[4])
    draw_side_underrun_guard(c, 28, 46, 37)

    # Tall 3/4 Aluminum Parcel Cargo Box Roof Top Plane (x=4..51, y=4..14 -> 11px deep!)
    c.hline(5, 50, 3, steel[2])
    c.fill_rect(4, 4, 51, 14, cw[4])
    c.fill_rect(5, 4, 49, 7, cw[5])  # warm top-left aluminum sheen
    # Stamped transverse aluminum roof ribs
    for rx in range(9, 48, 6):
        c.vline(rx, 5, 13, cw[3])
        c.vline(rx + 1, 5, 13, cw[5])
    c.hline(4, 51, 14, white := P["white"][6])  # crisp 1px front-side roof drip rail
    c.hline(4, 51, 15, cream[2])  # 1px under-cornice shadow

    # Aerodynamic Cream Roof Wind-Fairing on Cab Roof (x=53..61, y=7..12)
    for dx in range(9):
        top_y = 7 + (dx * 5) // 8
        c.vline(53 + dx, top_y, 12, cream[4])
        c.set(53 + dx, top_y, cream[6])
    c.vline(53, 7, 12, cream[2])

    # Cargo Box Side Wall: Iconic Japanese Cream-Tan & Deep Emerald-Teal Parcel Livery
    # Upper cream section (y=16..26)
    c.fill_rect(4, 16, 51, 26, cream[4])
    c.hline(5, 50, 16, cream[5])
    # Crisp golden-yellow courier belt stripe (y=27..28)
    c.hline(4, 51, 27, yellow[5])
    c.hline(4, 51, 28, orange[4])
    # Lower emerald-teal courier band (y=29..35)
    c.fill_rect(4, 29, 51, 35, teal[2])
    c.hline(5, 50, 29, teal[3])
    c.hline(4, 51, 35, green[0])
    # Vertical aluminum corner extrusions (non-black!)
    c.vline(3, 5, 35, steel[2])
    c.vline(4, 5, 35, steel[5])
    c.vline(51, 5, 35, steel[4])
    c.vline(52, 5, 35, kuro[1])

    # Subtle vertical aluminum panel seams + Courier Oval Emblem Motif on right half
    for px in (12, 31, 40):
        c.vline(px, 16, 26, cream[3])
        c.vline(px, 29, 34, teal[1])
    # Stylized golden oval parcel badge (x=34..43, y=19..24)
    c.fill_rect(35, 19, 42, 24, teal[2])
    c.hline(36, 41, 18, teal[2])
    c.hline(36, 41, 25, teal[2])
    c.fill_rect(36, 20, 41, 23, yellow[4])
    c.hline(37, 40, 21, yellow[5])
    c.set(38, 22, kuro[1])
    c.set(40, 22, kuro[1])

    # Recessed Side Sliding/Hinged Parcel Access Door (x=15..25, y=17..34)
    c.stroke_rect(15, 17, 25, 34, steel[3])
    c.vline(16, 18, 33, cream[2])
    # Small upper safety peek window in side cargo door
    paint_window_glint(c, 18, 19, 22, 22)
    # Chrome door handle & latch bar
    c.vline(23, 24, 27, steel[6])
    c.set(23, 26, kuro[1])
    # Pull-out aluminum step below side door
    c.hline(17, 23, 36, steel[5])

    # Rear corner clearance lights, brake tail lamps & amber bottom side markers
    c.set(4, 5, red[4])
    c.set(50, 5, yellow[5])
    c.fill_rect(3, 31, 4, 34, red[3])
    c.set(3, 31, orange[4])
    for mx in (9, 28, 48):
        c.set(mx, 34, orange[4])

    # 2-Ton Cream & Emerald-Teal Cab on Right
    draw_coe_cab_right(
        c,
        x0=53,
        y_roof=13,
        upper_ramp=cream,
        lower_ramp=teal,
        stripe_col=yellow[5],
        bumper_chrome=False,
        plate_green=True,
    )

    # Heavy 9x9 2-Ton Truck Wheels
    draw_truck_wheel_9(c, 15, 34, hub_style="steel")
    draw_truck_wheel_9(c, 60, 34, hub_style="steel")

    c.save("jp-j16-courier-truck-j")


# ---------------------------------------------------------------------------
# 2. jp-j16-konbini-truck-j (5x3 = 80x48, Class A, truck-side)
#    Clean white refrigerated Japanese convenience-store supply box truck
#    with tri-color accent stripe and roof cooling unit. NO people.
# ---------------------------------------------------------------------------
def gen_konbini_truck_j() -> None:
    c = Canvas(80, 48)
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    orange = P["orange"]
    green = P["green"]
    red = P["red"]
    blue = P["blue"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(6, 41, 76, 44, asphalt[0])
    c.hline(9, 77, 45, asphalt[0])

    # Chassis & stainless side underrun guard + underbody chiller battery box
    c.fill_rect(9, 36, 53, 38, kuro[1])
    c.fill_rect(30, 36, 39, 39, steel[3])
    c.hline(31, 38, 36, steel[5])
    draw_side_underrun_guard(c, 27, 46, 37)

    # Deep 3/4 Insulated White FRP Refrigerated Box Roof Top Plane (x=4..51, y=5..15 -> 11px deep!)
    c.hline(5, 50, 4, cw[1])
    c.fill_rect(4, 5, 51, 15, white[5])
    c.fill_rect(5, 5, 48, 8, white[6])  # bright top-left thermal white sheen
    for rx in (14, 26, 38):
        c.vline(rx, 6, 14, cw[3])
        c.vline(rx + 1, 6, 14, white[6])
    c.hline(4, 51, 15, white[6])  # 1px crisp front roof edge
    c.hline(4, 51, 16, cw[2])  # 1px under-eave shadow

    # Nose-Mounted / Over-Cab Thermo-King Refrigeration Cooling Unit (x=48..57, y=6..13)
    # Projects forward over the cab roof in 3/4 view!
    c.fill_rect(49, 6, 56, 9, cw[5])  # 4px 3/4 cooling pod top cap
    c.hline(49, 56, 5, cw[1])
    c.hline(49, 56, 9, white[6])
    c.fill_rect(49, 10, 57, 13, cw[3])  # pod front/side housing
    c.fill_rect(51, 10, 53, 12, kuro[1])  # left condenser grille
    c.fill_rect(55, 10, 56, 12, kuro[1])  # right condenser fan grille
    c.set(49, 11, green[4])  # glowing chilled temperature status LED
    c.hline(53, 58, 14, cw[1])  # shadow cast onto cab roof

    # Insulated White Refrigerated Side Wall (x=4..51, y=17..35)
    c.fill_rect(4, 17, 51, 35, white[5])
    c.hline(5, 50, 17, white[6])
    c.hline(4, 51, 34, cw[3])
    c.hline(4, 51, 35, cw[1])
    # Stainless corner protectors
    c.vline(3, 6, 35, cw[1])
    c.vline(4, 5, 35, steel[5])
    c.vline(51, 5, 35, steel[5])
    c.vline(52, 6, 35, kuro[1])

    # Iconic Tri-Color Konbini Ribbon Stripe (Orange + Emerald-Green + Crimson-Red!)
    c.hline(5, 50, 25, orange[4])
    c.hline(5, 50, 26, orange[5])
    c.hline(5, 50, 27, white[6])
    c.hline(5, 50, 28, green[3])
    c.hline(5, 50, 29, green[4])
    c.hline(5, 50, 30, red[3])

    # Chilled Snowflake / Blue Eco Badge on upper right of box (x=38..43, y=19..23)
    c.fill_rect(38, 19, 43, 23, blue[4])
    c.set(40, 20, white[6])
    c.set(41, 21, white[6])
    c.set(39, 21, cw[5])
    c.set(40, 22, white[6])

    # Heavy Insulated Side Chiller Door with Dual Stainless Cam-Lock Bars (x=18..28, y=18..34)
    c.stroke_rect(18, 18, 28, 34, cw[2])
    c.vline(21, 18, 34, steel[5])  # vertical freezer cam-lock rod 1
    c.vline(25, 18, 34, steel[5])  # vertical freezer cam-lock rod 2
    c.set(21, 26, steel[2])  # latch handle
    c.set(25, 26, steel[2])

    # Rear stainless lock rod, red tail lamp & blue/amber marker LEDs
    c.vline(5, 17, 34, steel[4])
    c.set(4, 6, blue[4])
    c.fill_rect(3, 31, 4, 34, red[3])
    c.set(3, 31, orange[4])
    for mx in (10, 32, 48):
        c.set(mx, 34, orange[4])

    # Clean White 2-Ton Cab with Matching Konbini Accent Stripe
    draw_coe_cab_right(
        c,
        x0=53,
        y_roof=14,
        upper_ramp=white,
        lower_ramp=cw,
        stripe_col=green[3],
        bumper_chrome=False,
        plate_green=True,
    )
    # Extend tri-color ribbon onto cab door!
    c.hline(54, 73, 29, orange[4])
    c.hline(54, 73, 30, green[3])
    c.hline(54, 73, 31, red[3])

    # 9x9 Commercial Truck Wheels
    draw_truck_wheel_9(c, 15, 34, hub_style="steel")
    draw_truck_wheel_9(c, 60, 34, hub_style="steel")

    c.save("jp-j16-konbini-truck-j")


# ---------------------------------------------------------------------------
# 3. jp-j16-garbage-truck-b (5x3 = 80x48, Class A, truck-side)
#    Classic sky-blue and white Japanese municipal neighborhood
#    garbage-compactor packer truck with rear loading hopper. NO people.
# ---------------------------------------------------------------------------
def gen_garbage_truck_b() -> None:
    c = Canvas(80, 48)
    blue = P["blue"]
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    green = P["green"]
    kuro = P["kuro"]
    cedar = P["cedar"]
    straw = P["straw"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(5, 41, 76, 44, asphalt[0])
    c.hline(8, 77, 45, asphalt[0])

    # Chassis, sewage catch tank & side guard
    c.fill_rect(10, 36, 53, 38, kuro[1])
    c.fill_rect(6, 36, 12, 38, steel[2])  # rear hopper leachate drip sump
    draw_side_underrun_guard(c, 28, 47, 37)

    # --- Rear Loading Tailgate Hopper Assembly (パッカーホッパー, x=3..16, y=8..36) ---
    # Curved 3/4 Hopper Upper Crown (y=8..16)
    c.hline(8, 16, 7, blue[1])
    c.fill_rect(7, 8, 16, 16, blue[4])
    c.fill_rect(8, 8, 15, 11, blue[5])
    c.vline(6, 10, 21, blue[3])
    c.vline(5, 13, 21, blue[2])
    # Top hydraulic tailgate lift cylinder hinge linking hopper to main drum
    c.hline(13, 19, 9, steel[5])
    c.hline(14, 18, 10, cw[5])
    c.set(13, 9, yellow[4])
    c.set(19, 9, yellow[4])

    # Recessed Dark Rear Compactor Loading Mouth / Trough on Far Left (x=3..7, y=21..34)
    c.fill_rect(4, 21, 7, 34, kuro[1])
    c.vline(3, 23, 34, kuro[0])
    c.vline(5, 22, 31, steel[2])  # internal crusher blade plate
    c.vline(6, 22, 32, steel[4])
    # Lower hopper lip in sky-blue + yellow/dark safety hazard chevron bar
    c.fill_rect(3, 32, 8, 35, blue[3])
    for hx in range(3, 9):
        c.set(hx, 34, yellow[4] if hx % 2 == 0 else kuro[1])
    # Hopper vertical pillar & operator push-button control box (x=8..16, y=17..35)
    c.fill_rect(8, 17, 16, 35, blue[3])
    c.fill_rect(8, 23, 16, 26, white[5])  # white municipal stripe wrapping onto hopper
    c.vline(16, 8, 35, blue[0])  # tailgate split seam!
    # Push-button packer switch box on hopper side (yellow box + green/red buttons)
    c.fill_rect(10, 27, 13, 30, yellow[4])
    c.set(11, 28, green[4])
    c.set(12, 29, red[4])

    # --- Main Compactor Body with Deep 3/4 Roof Top Plane (x=17..51, y=7..35) ---
    # 10px Deep 3/4 Sky-Blue & White Compactor Roof Top Plane (y=7..16)
    c.hline(17, 50, 6, blue[1])
    c.fill_rect(17, 7, 51, 16, blue[4])
    c.fill_rect(18, 7, 49, 10, blue[5])  # bright top-left sky-blue crown
    # Longitudinal roof hydraulic lines & stiffening ribs
    c.hline(19, 49, 11, steel[5])
    c.hline(19, 49, 13, blue[3])
    c.hline(17, 51, 16, white[6])  # crisp 3/4 roof edge highlight
    c.hline(17, 51, 17, blue[2])

    # Vertical Compactor Side Wall: Sky-Blue + Crisp White Municipal Waist Band
    c.fill_rect(17, 18, 51, 35, blue[3])
    c.fill_rect(17, 23, 51, 27, white[5])
    c.hline(17, 51, 23, white[6])
    c.hline(17, 51, 35, blue[0])
    c.vline(51, 7, 35, blue[1])
    c.vline(52, 8, 35, kuro[1])

    # Characteristic Curved/Vertical Rib Stiffeners on Japanese Packer Body
    for rx in (24, 33, 42):
        c.vline(rx, 18, 22, blue[2])
        c.vline(rx + 1, 18, 22, blue[4])
        c.vline(rx, 28, 34, blue[2])
        c.vline(rx + 1, 28, 34, blue[4])

    # Clipped Street-Cleaning Bamboo Broom along lower packer side!
    c.hline(31, 44, 32, cedar[4])  # wooden broom handle
    c.fill_rect(44, 31, 47, 33, straw[4])  # straw bristles
    c.vline(44, 31, 33, red[3])  # broom binding

    # --- Clean White & Sky-Blue 2-Ton Municipal Cab (x=53..75) ---
    draw_coe_cab_right(
        c,
        x0=53,
        y_roof=13,
        upper_ramp=white,
        lower_ramp=blue,
        stripe_col=blue[5],
        bumper_chrome=False,
        plate_green=False,
    )
    # Compact Amber Municipal Rotary Beacon on Cab Roof
    c.fill_rect(60, 10, 63, 12, orange[4])
    c.fill_rect(61, 10, 62, 11, yellow[5])
    c.hline(60, 63, 12, kuro[1])

    # 9x9 Heavy Municipal Truck Wheels
    draw_truck_wheel_9(c, 18, 34, hub_style="steel")
    draw_truck_wheel_9(c, 60, 34, hub_style="steel")

    c.save("jp-j16-garbage-truck-b")


# ---------------------------------------------------------------------------
# 4. jp-j16-dekotora-chrome (5x3 = 80x48, Class A, truck-side)
#    Dazzling Japanese retro chrome-and-neon dekotora art truck glowing with
#    colorful rooftop marker lights and painted wave mural box. NO people.
# ---------------------------------------------------------------------------
def gen_dekotora_chrome() -> None:
    c = Canvas(80, 48)
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    navy = P["navy"]
    blue = P["blue"]
    teal = P["teal"]
    pink = P["pink"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    green = P["green"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(5, 42, 78, 44, asphalt[0])
    c.hline(8, 79, 45, asphalt[0])

    # Deep Chrome Side Skirt Panels & Twin Vertical Chrome Exhaust Stacks behind cab
    c.fill_rect(26, 36, 48, 39, steel[5])
    c.hline(26, 48, 36, cw[5])
    c.hline(26, 48, 38, yellow[5])  # neon under-skirt marker strip!
    c.hline(26, 48, 39, steel[2])
    c.vline(51, 4, 37, steel[6])  # tall chrome vertical exhaust stack!
    c.vline(52, 5, 37, steel[3])

    # --- Art Cargo Box with 10px Deep 3/4 Chrome Roof & Neon Marker Lights (x=4..50, y=6..36) ---
    c.hline(5, 49, 5, steel[2])
    c.fill_rect(4, 6, 50, 15, steel[5])
    c.fill_rect(5, 6, 48, 9, cw[5])  # gleaming stainless roof deck
    for rx in range(10, 46, 6):
        c.vline(rx, 7, 13, steel[4])
        c.vline(rx + 1, 7, 13, white[6])

    # Dazzling Jewel-Colored Marker Lamps all along Top & Front Cornice of 3/4 Box Roof!
    neon_cycle = [yellow[5], pink[4], teal[5], orange[5], green[4]]
    for idx, lx in enumerate(range(5, 50, 3)):
        col = neon_cycle[idx % len(neon_cycle)]
        c.set(lx, 5, col)
        c.set(lx, 15, col)
        c.set(lx + 1, 15, white[6])
    c.hline(4, 50, 16, steel[2])

    # Polished Chrome Box Frame Border (x=4..50, y=17..35)
    c.fill_rect(4, 17, 50, 35, steel[5])
    c.stroke_rect(5, 17, 49, 34, cw[5])
    # Rear vertical 10-lamp cherry-blossom tail-light cluster (left edge x=3..4)
    for ty in range(18, 34, 2):
        c.set(3, ty, red[4])
        c.set(3, ty + 1, orange[5])

    # --- Hand-Painted Ukiyo-e Rising Sun & Crashing Ocean Wave Mural (x=6..48, y=18..33) ---
    # Deep indigo night sky backdrop
    c.fill_rect(6, 18, 48, 33, navy[1])
    c.hline(6, 48, 18, navy[0])
    # Blazing Golden-Crimson Rising Sun & Rays on right half (x=30..45, y=19..28)
    for sy in range(19, 29):
        for sx in range(29, 46):
            dist2 = (sx - 37) ** 2 + ((sy - 25) * 1.4) ** 2
            if dist2 <= 14:
                c.set(sx, sy, yellow[5] if dist2 <= 5 else orange[4])
            elif dist2 <= 28:
                c.set(sx, sy, red[4] if (sx + sy) % 2 == 0 else red[3])
    # Golden sunbeams radiating left
    c.hline(21, 28, 20, orange[4])
    c.hline(24, 30, 23, yellow[4])
    c.hline(43, 47, 21, orange[4])

    # Crashing Hokusai Great Wave & White Seafoam Crests across bottom & left!
    # Big curling primary wave crest (x=8..28, y=20..33)
    c.fill_rect(6, 28, 48, 33, blue[2])
    c.fill_rect(7, 25, 25, 32, blue[3])
    c.fill_rect(10, 21, 21, 26, blue[4])
    c.fill_rect(13, 20, 23, 22, teal[4])
    # Foamy white wave claws & spray pixels
    for fx, fy in (
        (12, 20), (13, 19), (14, 19), (15, 19), (16, 19), (17, 19), (18, 20),
        (20, 20), (21, 21), (22, 20), (23, 21), (24, 22),
        (9, 24), (10, 23), (11, 22), (26, 27), (27, 26), (28, 26), (29, 27),
        (33, 29), (34, 28), (35, 28), (36, 29), (40, 30), (41, 29), (42, 30),
    ):
        c.set(fx, fy, white[6])
    c.hline(7, 47, 32, teal[3])
    c.hline(8, 46, 31, blue[4])
    # Glowing pink/amber neon bottom border on box
    for lx in range(6, 49, 2):
        c.set(lx, 35, pink[4] if (lx // 2) % 2 == 0 else yellow[5])

    # --- Towering Chrome Rooftop Sheet-Carrier Light Rack (シートデッキ, x=54..68, y=2..12) ---
    c.fill_rect(55, 2, 66, 5, steel[5])  # 3/4 chrome rack top crown
    c.hline(56, 65, 2, white[6])
    # Top row of jewel marker cones
    for idx, mx in enumerate(range(56, 66, 2)):
        c.set(mx, 1, neon_cycle[idx % len(neon_cycle)])
    # Illuminated Andon Nameplate Tiers (Ichibanboshi style!)
    c.stroke_rect(54, 5, 67, 11, steel[6])
    c.fill_rect(55, 6, 66, 8, pink[4])  # glowing magenta-pink upper neon sign
    c.hline(56, 65, 7, yellow[5])
    c.fill_rect(55, 9, 66, 10, teal[4])  # glowing turquoise lower sign
    c.set(58, 9, white[6])
    c.set(61, 9, white[6])
    c.set(64, 9, white[6])
    # Twin chrome trumpet air horns on sides of rack
    c.hline(67, 70, 8, cw[5])
    c.set(70, 7, white[6])

    # --- Custom Metallic Navy & Chrome Cab + Extended Visor + Massive Chrome Cowcatcher Bumper ---
    draw_coe_cab_right(
        c,
        x0=53,
        y_roof=12,
        upper_ramp=navy,
        lower_ramp=steel,
        stripe_col=pink[4],
        bumper_chrome=True,
        plate_green=True,
    )
    # Projecting Chrome Windshield Sun-Visor (フロントバイザー, x=69..77, y=12..15)
    c.fill_rect(69, 12, 76, 14, steel[6])
    c.hline(70, 76, 12, white[6])
    c.set(71, 13, green[4])
    c.set(74, 13, pink[4])
    c.set(76, 14, yellow[5])
    # Ornate Chrome Mirror Stay Bracket & Rectangular Chrome Mirror Head (ミラーステー)
    c.hline(75, 77, 15, steel[5])
    c.vline(77, 15, 22, steel[4])
    c.fill_rect(76, 17, 78, 20, cw[5])
    c.vline(78, 17, 20, steel[2])
    c.hline(75, 77, 22, steel[5])

    # Massive Forward-Projecting Chrome Dekotora Cowcatcher Bumper (ラッセル戻し, x=71..79, y=33..39)
    c.fill_rect(71, 33, 78, 39, steel[5])
    c.hline(71, 78, 33, white[6])
    c.hline(72, 79, 35, cw[5])
    c.hline(72, 79, 37, steel[6])
    c.hline(71, 78, 39, steel[2])
    # Glowing amber/yellow fog lamps embedded in chrome bumper
    c.set(74, 36, yellow[5])
    c.set(77, 36, orange[5])
    c.set(78, 38, pink[4])

    # Custom Red-Hub Chrome Dekotora Wheels
    draw_truck_wheel_9(c, 15, 35, hub_style="dekotora")
    draw_truck_wheel_9(c, 60, 35, hub_style="dekotora")

    c.save("jp-j16-dekotora-chrome")


# ---------------------------------------------------------------------------
# 5. jp-j16-dump-truck-jp (5x3 = 80x48, Class A, truck-side)
#    Sturdy sky-blue Japanese 4-ton construction dump truck loaded with
#    grey gravel and chrome safety bumper. NO people.
# ---------------------------------------------------------------------------
def gen_dump_truck_jp() -> None:
    c = Canvas(80, 48)
    blue = P["blue"]
    teal = P["teal"]
    green = P["green"]
    stone = P["stone"]
    concrete = P["concrete"]
    ibushi = P["ibushi"]
    steel = P["steel"]
    cw = P["coolwhite"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(6, 41, 76, 44, asphalt[0])
    c.hline(9, 77, 45, asphalt[0])

    # Heavy 4-Ton Chassis Subframe, Hoist Cylinder & Chrome Side Underrun Guard
    c.fill_rect(8, 34, 53, 37, kuro[1])
    c.hline(10, 52, 34, kuro[2])
    # Diagonal hydraulic dump hoist cylinder & air tank under bed
    c.hline(41, 47, 33, steel[5])
    c.fill_rect(31, 35, 39, 38, kuro[2])
    c.hline(32, 38, 35, steel[4])
    draw_side_underrun_guard(c, 28, 47, 37)

    # --- Steel Cab-Protector Headboard (プロテクター, x=48..51, y=8..21) ---
    c.fill_rect(48, 8, 51, 21, blue[3])
    c.hline(48, 51, 8, blue[5])
    c.vline(51, 8, 21, blue[1])

    # --- Deep 3/4 Open Dump Bed & Mounded Crushed Grey Gravel (x=5..49, y=10..21) ---
    # Far steel dump bed rim (y=12..13)
    c.hline(5, 48, 12, blue[2])
    c.hline(5, 48, 13, blue[4])

    # Chunky Multi-Faceted Crushed Grey Gravel Mound rising in 3/4 view (x=7..47, y=9..20)
    # Organic multi-peak silhouette with crisp dark mineral upper contour so it pops on light or dark maps!
    gravel_peaks = [
        13, 12, 11, 11, 10, 10, 9, 9, 9, 10, 10, 11, 11, 10, 10, 9, 9, 9, 9, 10,
        10, 10, 9, 9, 9, 10, 10, 11, 10, 9, 9, 10, 10, 11, 11, 11, 12, 12, 13, 13, 14,
    ]
    for idx_g, gx in enumerate(range(7, 48)):
        y_top = gravel_peaks[idx_g]
        c.set(gx, y_top, concrete[1])  # crisp mineral ridge outline
        c.set(gx, y_top + 1, ibushi[6] if idx_g % 5 != 4 else concrete[4])
        if y_top + 2 <= 18:
            c.vline(gx, y_top + 2, 18, concrete[3])
    # Crisp 2x2 / 3x2 crushed rock facets (top-left lit ibushi[6]/concrete[5], shadow stone[2])
    light_rocks = [(11, 12), (14, 10), (19, 11), (23, 10), (29, 10), (35, 11), (40, 12), (16, 14), (27, 14), (34, 14)]
    for rx, ry in light_rocks:
        c.fill_rect(rx, ry, rx + 2, ry + 1, ibushi[6])
    mid_light_rocks = [(9, 14), (21, 13), (31, 12), (42, 14)]
    for rx, ry in mid_light_rocks:
        c.fill_rect(rx, ry, rx + 2, ry + 1, concrete[5])
    dark_rocks = [(9, 16), (14, 17), (19, 16), (24, 17), (29, 17), (34, 16), (39, 17), (44, 16)]
    for rx, ry in dark_rocks:
        c.fill_rect(rx, ry, rx + 2, ry + 1, stone[2])
    mid_rocks = [(12, 15), (21, 15), (26, 15), (36, 14), (41, 15)]
    for rx, ry in mid_rocks:
        c.fill_rect(rx, ry, rx + 1, ry + 1, concrete[2])

    # Folded Olive-Green Automatic Side Spill-Tarp Flap (コボレーン, x=7..46, y=19..20)
    c.hline(7, 46, 19, green[3])
    c.hline(7, 46, 20, green[2])
    for gx in (12, 24, 36, 45):
        c.vline(gx, 19, 20, steel[5])  # tarp pivot arms

    # --- Heavy Box-Ribbed Sky-Blue Steel Dump Sideboard & Tailgate (x=4..50, y=21..33) ---
    c.hline(4, 50, 21, blue[5])  # thick 3/4 near bed top rail highlight
    c.fill_rect(4, 22, 50, 32, blue[3])
    c.hline(4, 50, 32, blue[4])  # bottom horizontal box beam
    c.hline(4, 50, 33, blue[1])
    # Vertical steel box-section stiffener ribs along dump bed
    for rx in (12, 20, 28, 36, 44):
        c.vline(rx, 22, 31, blue[4])
        c.vline(rx + 1, 22, 31, blue[2])
    # Top-hinged rear tailgate pins & bottom dump lock claw on far left (x=4..6)
    c.fill_rect(4, 20, 5, 21, steel[5])
    c.vline(5, 21, 33, blue[1])
    c.fill_rect(3, 31, 5, 33, steel[4])
    # Rear red brake lamp & side reflectors
    c.fill_rect(4, 34, 5, 35, red[3])
    c.set(4, 34, orange[4])
    for mx in (10, 29, 48):
        c.set(mx, 33, yellow[4])

    # --- Sturdy Sky-Blue 4-Ton Cab with Chrome Safety Bumper (x=53..76) ---
    draw_coe_cab_right(
        c,
        x0=53,
        y_roof=12,
        upper_ramp=blue,
        lower_ramp=blue,
        stripe_col=cw[5],
        bumper_chrome=True,
        plate_green=True,
    )
    # Iconic 3 Green Roof Speed-Indicator Lenses (速度表示灯) on Japanese 4-Ton Dump Cab!
    c.fill_rect(65, 10, 69, 11, steel[3])
    c.set(66, 10, green[4])
    c.set(67, 10, green[5])
    c.set(68, 10, green[4])
    # Extra-wide extended Chrome Safety Front Bumper
    c.fill_rect(71, 35, 77, 38, steel[5])
    c.hline(72, 77, 35, cw[5])
    c.hline(71, 77, 38, steel[2])
    c.set(76, 36, yellow[5])  # yellow fog lamp

    # Rugged Heavy-Lug 4-Ton Construction Wheels
    draw_truck_wheel_9(c, 14, 34, hub_style="heavy")
    draw_truck_wheel_9(c, 60, 34, hub_style="heavy")

    c.save("jp-j16-dump-truck-jp")


# ---------------------------------------------------------------------------
# 6. jp-j16-mini-excavator (4x3 = 64x48, Class A, truck-side)
#    Compact bright-yellow Japanese street-work mini hydraulic excavator
#    with rubber tracks, folded boom and digging bucket. NO people.
# ---------------------------------------------------------------------------
def gen_mini_excavator() -> None:
    c = Canvas(64, 48)
    yellow = P["yellow"]
    orange = P["orange"]
    teal = P["teal"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    red = P["red"]
    asphalt = P["asphalt"]

    # Ground drop shadow under rubber tracks, dozer blade & digging bucket
    c.fill_rect(7, 41, 60, 44, asphalt[0])
    c.hline(9, 58, 45, asphalt[0])

    # --- Rubber Crawler Undercarriage (3/4 Far Track + Near Track + Dozer Blade) ---
    # Far rubber track top edge peeking behind in 3/4 perspective (x=8..35, y=31..33)
    c.fill_rect(8, 31, 35, 33, kuro[2])
    for tx in range(9, 35, 3):
        c.set(tx, 31, kuro[3])
    # Central swivel turntable ring
    c.fill_rect(14, 32, 26, 35, kuro[1])

    # Near rubber crawler track assembly (x=6..36, y=34..42)
    c.fill_rect(8, 34, 34, 42, kuro[1])
    c.fill_rect(7, 35, 35, 41, kuro[1])
    c.fill_rect(6, 36, 36, 40, kuro[1])
    # Top rubber tread lugs & bottom ground contact
    for tx in range(8, 35, 2):
        c.set(tx, 34, kuro[3])
        c.set(tx, 42, kuro[0])
    # Inner track frame beam & steel rollers / drive sprocket / idler
    c.fill_rect(9, 36, 33, 40, kuro[0])
    c.fill_rect(13, 37, 29, 39, steel[2])  # track tension beam
    c.fill_rect(8, 37, 11, 40, steel[4])  # rear drive sprocket
    c.set(9, 38, steel[6])
    c.fill_rect(31, 37, 34, 40, steel[4])  # front idler wheel
    c.set(32, 38, steel[6])
    for rx in (15, 21, 27):
        c.fill_rect(rx, 39, rx + 1, 40, steel[4])  # lower track rollers

    # Front Hydraulic Backfill Dozer Blade resting on ground (x=36..43, y=35..42)
    c.hline(35, 39, 38, kuro[2])  # push arm
    c.hline(35, 39, 39, yellow[3])
    c.fill_rect(39, 35, 42, 42, yellow[4])
    c.vline(39, 35, 42, yellow[2])
    c.hline(39, 42, 35, yellow[5])
    c.vline(43, 36, 42, steel[5])  # bright scraped steel cutting edge!

    # --- Compact Tail-Swing Revolving House & 4-Post Canopy (UNMANNED!) ---
    # Far ROPS rear/front canopy posts
    c.vline(12, 11, 22, kuro[2])
    c.vline(25, 11, 21, kuro[2])

    # Unmanned Operator Floor, Empty Vinyl Suspension Seat & Twin Control Levers (ZERO PEOPLE!)
    c.fill_rect(12, 20, 27, 23, kuro[1])  # cab floor deck
    c.fill_rect(13, 15, 16, 20, kuro[2])  # empty high-back seat backrest
    c.hline(14, 16, 15, kuro[4])
    c.fill_rect(14, 19, 19, 21, kuro[3])  # empty seat cushion
    # Twin hydraulic joystick levers & travel pedals (completely unmanned!)
    c.vline(22, 16, 20, kuro[3])
    c.set(22, 15, red[4])  # joystick knob
    c.vline(24, 17, 20, steel[4])
    c.set(24, 16, kuro[4])

    # Deep 3/4 ROPS Canopy Roof Top Plane (x=10..28, y=5..11 -> 7px deep!)
    c.hline(11, 27, 4, yellow[1])
    c.fill_rect(10, 5, 28, 11, yellow[4])
    c.fill_rect(11, 5, 26, 7, yellow[5])  # warm top-left roof highlight
    c.hline(12, 25, 8, yellow[3])  # stamped canopy rib
    c.hline(10, 28, 11, yellow[5])  # crisp 1px front canopy edge
    c.hline(10, 28, 12, orange[2])  # 1px under-canopy shadow
    # Front LED work lamp mounted on canopy brow
    c.fill_rect(27, 10, 28, 11, cw[5])

    # Near ROPS canopy posts & grab handle
    c.vline(11, 12, 22, kuro[0])
    c.vline(26, 12, 22, kuro[0])
    c.vline(27, 12, 22, kuro[2])

    # Sculpted 3/4 Yellow Engine Hood & Rounded Tail Counterweight (x=5..29, y=21..32)
    # 5px deep 3/4 engine hood top deck (x=6..20, y=20..24)
    c.fill_rect(6, 20, 20, 24, yellow[4])
    c.hline(7, 19, 20, yellow[5])
    c.hline(7, 19, 21, yellow[5])
    # Side engine housing & counterweight (y=24..32)
    c.fill_rect(5, 24, 29, 31, yellow[3])
    c.hline(6, 28, 24, yellow[5])
    # Iconic Kubota/Yanmar teal accent stripe & dark radiator louver grille
    c.hline(7, 24, 26, teal[2])
    c.hline(7, 23, 27, teal[4])
    c.fill_rect(10, 28, 17, 30, kuro[1])  # engine cooling louvers
    # Rounded cast-iron rear counterweight with black/yellow hazard band (x=5..9, y=28..32)
    c.fill_rect(5, 29, 28, 32, orange[3])
    for hx in range(5, 11):
        c.set(hx, 31, yellow[5] if hx % 2 == 0 else kuro[0])
    c.hline(6, 28, 32, orange[1])
    c.vline(4, 22, 31, orange[1])

    # --- Folded Hydraulic Boom, Dipper Stick, Chrome Cylinders & Digging Bucket (x=28..61) ---
    # Lower Boom Lift Hydraulic Cylinder (x=30..41, y=21..29)
    for step in range(8):
        cx = 30 + step
        cy = 29 - step
        if step < 4:
            c.fill_rect(cx, cy - 1, cx + 1, cy, yellow[3])  # cylinder barrel
        else:
            c.set(cx, cy, cw[5])  # gleaming chrome piston rod
            c.set(cx + 1, cy, steel[4])

    # Curved Box-Section Main Boom rising from x=28,y=24 up to apex x=43,y=9..14
    # Draws a true 3/4 3px-thick top plate (yellow[5]) + darker vertical side cheek (yellow[3]/orange[3])!
    for dx in range(16):
        bx = 28 + dx
        by_top = 22 - (dx * 13) // 15
        c.vline(bx, by_top, by_top + 2, yellow[5])  # 3/4 boom top plate
        c.vline(bx, by_top + 3, by_top + 5, yellow[3])  # boom side face
        c.set(bx, by_top - 1, orange[1])
        c.set(bx, by_top + 6, orange[2])
    # Top stick hydraulic cylinder riding along upper boom spine (x=33..45, y=7..14)
    for step in range(11):
        sx = 34 + step
        sy = 14 - (step * 6) // 10
        c.set(sx, sy, yellow[4] if step < 6 else cw[5])
        c.set(sx, sy + 1, orange[2] if step < 6 else steel[4])
    # Curved black hydraulic hose loop at boom apex
    c.hline(41, 45, 7, kuro[1])
    c.set(46, 8, kuro[1])

    # Boom-to-Dipper Apex Pivot Boss (x=43..47, y=9..14)
    c.fill_rect(43, 9, 47, 14, yellow[4])
    c.hline(43, 47, 9, yellow[5])
    c.fill_rect(44, 11, 45, 12, steel[5])  # pivot grease pin

    # Descending Dipper Arm / Stick (x=45..55, y=13..32) + Bucket Cylinder
    for dy in range(19):
        ax = 45 + (dy * 8) // 18
        ay = 13 + dy
        c.hline(ax, ax + 3, ay, yellow[4])
        c.set(ax + 3, ay, yellow[5])  # top-front lit face of stick
        c.set(ax - 1, ay, orange[2])
        # Parallel bucket cylinder on outer edge of dipper arm
        if 2 <= dy <= 10:
            c.set(ax + 5, ay, yellow[3])
            c.set(ax + 6, ay, orange[2])
        elif 11 <= dy <= 16:
            c.set(ax + 5, ay, cw[5])  # chrome rod

    # Curled Steel Digging Bucket with 3/4 Top Shell & Sharp Teeth (x=48..60, y=31..41)
    c.hline(51, 58, 30, steel[1])
    c.fill_rect(50, 31, 59, 35, steel[4])  # 5px 3/4 curved bucket back/top shell!
    c.hline(51, 58, 31, steel[5])
    c.fill_rect(50, 35, 60, 40, steel[2])  # dark steel bucket side cheek
    c.vline(60, 33, 40, steel[1])
    c.hline(50, 59, 40, steel[0])
    c.fill_rect(51, 36, 56, 39, kuro[1])  # hollow bucket interior scoop
    c.set(54, 32, steel[6])  # bucket linkage pin
    # Gleaming forged steel digging teeth curled left-downward (clean gap from dozer blade!)
    for ty, tx in ((36, 49), (38, 48), (40, 49)):
        c.hline(tx, tx + 2, ty, steel[6])
        c.set(tx, ty, cw[5])
        c.set(tx, ty + 1, steel[1])

    c.save("jp-j16-mini-excavator")


# ---------------------------------------------------------------------------
# 7. jp-j16-forklift-wh-jp (3x2 = 48x32, Class B)
#    Compact orange-and-grey Japanese warehouse counterbalanced forklift
#    carrying a wrapped wooden pallet of cardboard boxes. NO people.
# ---------------------------------------------------------------------------
def gen_forklift_wh_jp() -> None:
    c = Canvas(48, 32)
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    cedar = P["cedar"]
    wood = P["wood"]
    straw = P["straw"]
    cream = P["cream"]
    asphalt = P["asphalt"]

    # Ground drop shadow under forklift & under elevated wooden pallet!
    c.fill_rect(4, 28, 28, 30, asphalt[0])
    c.fill_rect(31, 28, 46, 29, asphalt[0])

    # --- 3/4 Overhead Safety Guard Cage Roof (x=7..21, y=3..7 -> 5px deep!) ---
    c.fill_rect(7, 3, 21, 7, kuro[2])
    c.hline(8, 20, 3, steel[4])  # top-left overhead guard rim
    # Transverse safety roof bars visible in 3/4 perspective
    for gx in (10, 14, 18):
        c.vline(gx, 4, 6, kuro[0])
        c.vline(gx + 1, 4, 6, steel[3])
    c.hline(7, 21, 7, steel[4])  # front/side roof rail highlight
    # Amber warehouse safety strobe beacon on rear roof corner
    c.fill_rect(7, 1, 8, 2, orange[5])
    c.set(7, 1, yellow[5])

    # Overhead guard 4 posts & completely UNMANNED operator compartment (ZERO people!)
    c.vline(7, 7, 15, kuro[1])  # rear near post
    c.vline(9, 7, 14, kuro[3])  # rear far post
    c.vline(20, 7, 16, kuro[2])  # front far post
    c.vline(21, 7, 17, kuro[0])  # front near post + headlight
    c.set(22, 11, cw[5])  # mast work headlight

    # Empty black contoured operator seat & angled steering column (NO driver!)
    c.fill_rect(9, 11, 11, 15, kuro[1])  # empty seat backrest
    c.set(10, 11, kuro[3])
    c.fill_rect(10, 15, 14, 16, kuro[2])  # empty seat cushion
    c.vline(18, 12, 16, kuro[2])  # steering column
    c.hline(17, 19, 11, kuro[4])  # steering wheel rim
    c.vline(20, 13, 15, red[4])  # hydraulic lift lever knob

    # --- Industrial Orange & Charcoal Counterbalanced Body (x=2..24, y=14..26) ---
    # 4px Deep 3/4 Rear Counterweight & Engine Hood Top Plane (x=3..16, y=14..17)
    c.hline(4, 15, 13, orange[1])
    c.fill_rect(3, 14, 16, 17, orange[4])
    c.hline(4, 15, 14, orange[5])
    c.hline(3, 17, 17, orange[5])  # crisp 3/4 top lip

    # Orange side body & rounded rear counterweight + charcoal lower step skirt
    c.fill_rect(2, 18, 24, 24, orange[3])
    c.hline(3, 18, 18, orange[4])
    c.fill_rect(14, 20, 22, 25, kuro[2])  # charcoal-grey lower step & fender arch
    c.hline(4, 12, 20, steel[5])  # crisp white/silver Toyota-style warehouse stripe
    c.hline(5, 11, 22, orange[1])  # side radiator vent slit
    c.vline(2, 16, 24, orange[1])
    c.set(2, 18, red[4])  # rear tail/brake light
    c.hline(3, 24, 25, kuro[0])

    # Solid Rubber Warehouse Forklift Wheels (smaller 6x6 rear steer, larger 7x7 front drive)
    # Rear 6x6 steer wheel (x=4..9, y=23..28)
    c.fill_rect(5, 23, 8, 28, kuro[1])
    c.fill_rect(4, 24, 9, 27, kuro[1])
    c.hline(5, 8, 28, kuro[0])
    c.fill_rect(6, 25, 7, 26, steel[4])
    c.set(6, 25, steel[6])

    # Front 7x7 heavy drive wheel (x=17..23, y=22..28)
    c.fill_rect(18, 22, 22, 28, kuro[1])
    c.fill_rect(17, 23, 23, 27, kuro[1])
    c.hline(18, 22, 28, kuro[0])
    c.fill_rect(19, 24, 21, 26, orange[4])
    c.set(20, 25, steel[5])

    # --- Vertical Dual-Stage Steel Lift Mast & Raised Forks (x=25..46) ---
    c.vline(25, 3, 26, kuro[1])  # rear mast rail
    c.vline(26, 2, 26, steel[4])  # gleaming mast I-beam
    c.vline(27, 2, 26, kuro[0])  # mast channel + lift chain
    c.vline(26, 6, 16, cw[5])  # central chrome hydraulic lift ram
    c.hline(25, 27, 2, steel[5])  # mast top crossbar

    # Load backrest guard & horizontal steel fork tines holding pallet at y=24..25 (elevated!)
    c.vline(29, 13, 25, kuro[1])  # steel load backrest
    c.hline(28, 29, 15, kuro[1])
    c.hline(28, 29, 20, kuro[1])
    c.hline(28, 45, 24, steel[4])  # elevated steel fork blade
    c.hline(28, 46, 25, steel[2])

    # --- Wooden Warehouse Pallet & Stretch-Wrapped Cardboard Boxes (x=30..46, y=9..23) ---
    # Wooden Pallet (x=30..45, y=22..23)
    c.hline(30, 45, 22, cedar[5])  # top deck slats
    c.hline(30, 45, 23, wood[3])  # pallet stringer & dark fork pockets
    for px in (33, 39, 43):
        c.set(px, 23, wood[1])  # fork pocket openings

    # Stacked Corrugated Kraft Cardboard Boxes in True 3/4 View (x=31..45, y=9..21)
    # 5px Deep 3/4 Top Plane of Cartons (y=9..13)
    c.hline(32, 44, 8, cedar[2])
    c.fill_rect(31, 9, 45, 13, straw[4])
    c.hline(32, 44, 9, straw[5])
    c.vline(38, 9, 21, cedar[2])  # vertical seam between two stacked columns of boxes!
    c.hline(33, 36, 11, cream[6])  # packing tape strip left box top
    c.hline(40, 43, 11, cream[6])  # packing tape strip right box top
    c.hline(31, 45, 13, straw[5])  # crisp 3/4 carton front edge

    # Vertical Front/Side Faces of Cardboard Cartons (y=14..21)
    c.fill_rect(31, 14, 45, 21, cedar[4])
    c.hline(31, 45, 17, cedar[2])  # horizontal tier split (4 boxes total)
    c.hline(31, 45, 18, straw[4])
    # Crisp white shipping barcode labels
    c.fill_rect(33, 15, 35, 16, white[6])
    c.fill_rect(41, 19, 43, 20, white[6])
    # Binary-opaque pixel stretch-wrap sheen bands across palletized boxes!
    for wy in (15, 19):
        c.set(31, wy, cw[5])
        c.set(37, wy, glass[6])
        c.set(40, wy, glass[6])
        c.set(45, wy, cw[4])

    c.save("jp-j16-forklift-wh-jp")


# ---------------------------------------------------------------------------
# 8. jp-j16-tow-truck-jp (5x3 = 80x48, Class A, truck-side)
#    Clean white-and-blue Japanese roadside assistance flatbed tow truck
#    with amber roof lightbar and rear loading ramp. NO people.
# ---------------------------------------------------------------------------
def gen_tow_truck_jp() -> None:
    c = Canvas(80, 48)
    white = P["white"]
    cw = P["coolwhite"]
    blue = P["blue"]
    steel = P["steel"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(5, 41, 76, 44, asphalt[0])
    c.hline(8, 77, 45, asphalt[0])

    # Chassis subframe & stainless under-bed roadside tool locker
    c.fill_rect(8, 35, 53, 38, kuro[1])
    c.fill_rect(29, 34, 41, 38, steel[4])  # stainless steel roadside tool cabinet
    c.stroke_rect(29, 34, 41, 38, steel[2])
    c.hline(30, 40, 35, cw[5])
    c.set(35, 36, kuro[1])  # T-handle latch
    # Orange traffic cones stored neatly in under-bed basket (x=43..47, y=35..38)
    c.fill_rect(44, 35, 46, 38, orange[4])
    c.hline(44, 46, 36, white[6])

    # --- Folded Upright Rear Hydraulic Loading Ramp Tailgate (x=3..8, y=15..35) ---
    c.fill_rect(4, 15, 8, 35, blue[3])
    c.hline(4, 8, 15, white[6])
    c.vline(3, 16, 35, blue[1])
    c.vline(8, 15, 35, blue[1])
    # Perforated steel ramp tread plate visible on inner 3/4 face (x=6..7, y=17..29)
    c.fill_rect(6, 17, 7, 29, steel[4])
    for ry in range(18, 29, 2):
        c.set(6, ry, steel[2])
    # Yellow & dark hazard safety chevron stripe on rear ramp edge + hydraulic lift cylinder
    for hy in range(18, 30):
        c.set(4, hy, yellow[5] if (hy // 2) % 2 == 0 else kuro[1])
    c.hline(8, 12, 29, cw[5])  # chrome ramp hydraulic cylinder
    # Rear tail/brake lamp
    c.fill_rect(3, 32, 4, 34, red[4])
    c.set(3, 31, orange[4])

    # --- Headboard Gantry Arch & Electric Winch behind Cab (鳥居, x=49..52, y=11..28) ---
    c.fill_rect(50, 11, 52, 28, blue[3])
    c.hline(50, 52, 11, blue[5])
    c.vline(52, 11, 28, blue[1])
    # Rear-facing deck floodlight at top of gantry + heavy steel winch drum at base
    c.fill_rect(48, 12, 49, 13, cw[5])
    c.fill_rect(46, 23, 50, 27, steel[3])  # winch housing
    c.hline(47, 49, 24, steel[5])  # coiled steel cable
    c.set(45, 26, yellow[4])  # yellow tow hook

    # --- Expansive 9px-Deep 3/4 Flatbed Carrier Deck Top Plane (x=9..50, y=20..28) ---
    # Far blue safety side rail (y=19..20)
    c.hline(9, 49, 19, blue[2])
    c.hline(9, 49, 20, white[5])
    # Anti-slip galvanized steel carrier deck floor (y=21..28 -> 8px deep flat surface!)
    c.fill_rect(9, 21, 49, 28, steel[4])
    # Twin perforated tire runner tracks along the 3/4 deck!
    c.fill_rect(10, 22, 45, 23, steel[5])
    c.fill_rect(10, 26, 45, 27, steel[5])
    for tx in range(11, 45, 3):
        c.set(tx, 22, steel[2])
        c.set(tx, 26, steel[2])
    # Bright yellow wheel-chock blocks parked on deck
    c.fill_rect(39, 22, 41, 23, yellow[5])
    c.fill_rect(39, 26, 41, 27, yellow[4])

    # Near Flatbed Side Rail Skirt in Clean White & JAF Royal-Blue (x=9..52, y=29..34)
    c.hline(9, 52, 29, white[6])  # crisp 1px near deck rail lip
    c.fill_rect(9, 30, 52, 31, white[5])
    c.hline(9, 52, 32, red[4])  # crisp crimson-orange roadside accent pinstripe
    c.fill_rect(9, 33, 52, 34, blue[3])
    for mx in (12, 26, 48):
        c.set(mx, 34, orange[4])  # amber side marker LEDs

    # --- Clean White & Royal-Blue JAF-Style 2-Ton Cab + Amber Rooftop Lightbar ---
    draw_coe_cab_right(
        c,
        x0=53,
        y_roof=13,
        upper_ramp=white,
        lower_ramp=blue,
        stripe_col=red[4],
        bumper_chrome=False,
        plate_green=False,
    )
    # White front bumper matching JAF service livery
    c.fill_rect(72, 35, 76, 37, white[5])
    c.hline(72, 76, 35, white[6])
    c.hline(72, 76, 37, blue[2])
    # Circular blue/white JAF-style roadside emblem on cab door
    c.fill_rect(60, 25, 62, 27, blue[4])
    c.set(61, 26, white[6])

    # Wide Glowing Amber Rooftop Emergency Strobe Lightbar (x=58..66, y=9..12)
    c.fill_rect(58, 9, 66, 11, orange[4])
    c.hline(59, 65, 9, yellow[5])
    c.set(60, 10, white[6])
    c.set(64, 10, white[6])
    c.hline(59, 65, 12, steel[3])  # lightbar roof mount feet

    # 9x9 Roadside Carrier Truck Wheels
    draw_truck_wheel_9(c, 16, 34, hub_style="steel")
    draw_truck_wheel_9(c, 60, 34, hub_style="steel")

    c.save("jp-j16-tow-truck-jp")


# ---------------------------------------------------------------------------
# 9. jp-j16-tanker-fuel-jp (5x3 = 80x48, Class A, truck-side)
#    Shiny red-and-silver Japanese neighborhood heating-kerosene delivery
#    mini-tanker truck with side hose reel. NO people.
# ---------------------------------------------------------------------------
def gen_tanker_fuel_jp() -> None:
    c = Canvas(80, 48)
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    cream = P["cream"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground drop shadow
    c.fill_rect(6, 41, 76, 44, asphalt[0])
    c.hline(9, 77, 45, asphalt[0])

    # Chassis & trailing static-grounding strap + fire extinguisher behind cab
    c.fill_rect(8, 34, 53, 37, kuro[1])
    # Red fire extinguisher case behind cab (x=48..50, y=31..36)
    c.fill_rect(48, 31, 50, 36, red[3])
    c.hline(48, 50, 31, red[4])

    # --- 3D Oval-Cylindrical Brushed-Silver & Glossy-Red Kerosene Tank (x=5..50, y=10..31) ---
    # Top Aluminum Safety Catwalk Rail & Twin 3/4 Elliptical Fill-Hatch Domes (y=7..10)
    c.hline(9, 46, 8, steel[5])  # top catwalk handrail
    for px in (10, 22, 33, 45):
        c.vline(px, 8, 10, steel[4])
    for hx in (15, 35):
        c.fill_rect(hx, 8, hx + 5, 10, steel[4])  # 3/4 elliptical manhole dome
        c.hline(hx + 1, hx + 4, 8, cw[5])
        c.set(hx + 2, 7, red[4])  # pressure safety valve cap

    # Curved Cylindrical Tank Body with Elliptical Rounded Ends (NOT a flat rectangle!)
    # Rows y=10..30 shaded cylindrically with top-left specular chrome reflection!
    cyl_rows: list[tuple[int, int, RGBA]] = [
        (8, 47, steel[3]),   # y=10 top silhouette edge
        (6, 49, cw[4]),      # y=11 upper 3/4 silver curve
        (5, 50, cw[5]),      # y=12 bright brushed aluminum crown
        (5, 50, white[6]),   # y=13 pure specular highlight band!
        (5, 50, white[6]),   # y=14 pure specular highlight band!
        (5, 50, cw[5]),      # y=15
        (4, 50, cw[4]),      # y=16
        (4, 50, steel[5]),   # y=17
        (4, 50, steel[4]),   # y=18
        (4, 50, red[4]),     # y=19 glossy crimson-red kerosene belt top highlight
        (4, 50, red[4]),     # y=20
        (4, 50, red[3]),     # y=21 rich red mid-band
        (4, 50, red[3]),     # y=22
        (4, 50, red[2]),     # y=23 lower red curve
        (5, 50, white[5]),   # y=24 crisp white pin-divider
        (5, 50, steel[4]),   # y=25 lower silver belly reflection
        (5, 50, steel[3]),   # y=26
        (6, 49, steel[2]),   # y=27 cylindrical core shadow
        (7, 48, steel[1]),   # y=28 bottom curve
    ]
    for dy, (x_l, x_r, col) in enumerate(cyl_rows):
        y = 10 + dy
        c.hline(x_l, x_r, y, col)
        # Curved 3D end-cap shading at rear (left) and front bulkhead (right)
        c.set(x_l, y, steel[2] if col not in (red[2], red[3], red[4]) else red[1])
        c.set(x_r, y, steel[2] if col not in (red[2], red[3], red[4]) else red[1])

    # Tank Baffle Ring Seams curving vertically across cylinder
    for bx in (19, 32):
        for y in range(11, 28):
            if 19 <= y <= 23:
                c.set(bx, y, red[2])
            elif y not in (13, 14):
                c.set(bx, y, steel[3])

    # Rear Access Ladder on far left (x=5..7, y=12..29) + Black/Orange "危" Hazardous Placard!
    c.vline(6, 12, 28, steel[5])
    for ly in range(14, 28, 3):
        c.hline(5, 7, ly, steel[6])
    # Iconic Japanese Black Square "危" (Hazardous Material) Sign on Tank Side (x=10..14, y=19..23)
    c.fill_rect(10, 19, 14, 23, kuro[0])
    c.stroke_rect(10, 19, 14, 23, steel[5])
    c.set(12, 20, orange[5])
    c.hline(11, 13, 21, yellow[5])
    c.set(11, 22, orange[4])
    c.set(13, 22, orange[5])

    # --- Side Hose-Reel & Digital Flow-Meter Delivery Locker (x=28..45, y=28..37) ---
    c.fill_rect(28, 28, 45, 37, steel[4])
    c.stroke_rect(28, 28, 45, 37, steel[2])
    c.hline(29, 44, 28, cw[5])
    # Left meter compartment (digital counter screen + valve)
    c.fill_rect(30, 30, 34, 35, kuro[1])
    c.fill_rect(31, 31, 33, 32, cw[5])  # white/cyan liter meter readout
    c.set(32, 34, yellow[4])  # brass valve wheel
    # Right Hose Reel Drum wound with Coiled Red/Orange Kerosene Delivery Hose!
    c.fill_rect(36, 30, 43, 36, kuro[0])
    c.fill_rect(37, 31, 42, 35, red[3])
    for hx in (38, 40, 42):
        c.vline(hx, 31, 35, orange[4])  # individual hose coils!
    c.set(36, 33, steel[6])  # reel axle hub
    c.set(43, 35, yellow[5])  # brass fuel nozzle tip

    # Rear brake lamp
    c.fill_rect(4, 31, 5, 34, red[4])
    c.set(4, 31, orange[4])

    # --- Shiny Crimson-Red & Silver 2-Ton Cab + Winter Melody Horn Speaker ---
    draw_coe_cab_right(
        c,
        x0=53,
        y_roof=13,
        upper_ramp=red,
        lower_ramp=cw,
        stripe_col=white[6],
        bumper_chrome=True,
        plate_green=True,
    )
    # Classic Japanese Neighborhood Kerosene-Truck Rooftop Melody Horn Speaker (灯油スピーカー)!
    c.fill_rect(59, 10, 63, 12, cream[5])
    c.vline(63, 9, 12, cream[6])  # flared horn bell facing right!
    c.vline(64, 9, 12, steel[2])
    c.hline(60, 62, 12, kuro[1])

    # Front Bumper "危" (Hazardous Fuel) Black & Orange Badge at nose!
    c.fill_rect(75, 32, 76, 34, kuro[0])
    c.set(76, 33, orange[5])

    # 9x9 Tanker Truck Wheels
    draw_truck_wheel_9(c, 15, 34, hub_style="steel")
    draw_truck_wheel_9(c, 60, 34, hub_style="steel")

    c.save("jp-j16-tanker-fuel-jp")


# ---------------------------------------------------------------------------
# 10. jp-j16-tractor-red-jp (4x2 = 64x32, Class B, truck-side)
#     Classic bright-red Japanese compact rice-paddy farm tractor with
#     chunky muddy rear wheels, sun canopy and rear rotary tiller. NO people.
# ---------------------------------------------------------------------------
def gen_tractor_red_jp() -> None:
    c = Canvas(64, 32)
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    cream = P["cream"]
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    kuro = P["kuro"]
    soil = P["soil"]
    earth = P["earth"]
    asphalt = P["asphalt"]

    # Ground drop shadow under rotary tiller & chunky tractor tires
    c.fill_rect(3, 28, 60, 30, asphalt[0])
    c.hline(19, 57, 31, asphalt[0])

    # --- Rear 3-Point Hydraulic Hitch & Bright-Red Paddy Rotary Tiller (x=2..19, y=16..28) ---
    # Grey steel 3-point hitch linkage arms & PTO shaft connecting tractor to tiller
    c.hline(14, 19, 19, steel[4])  # upper top-link bar
    c.hline(13, 19, 23, kuro[2])   # PTO drive shaft
    c.hline(13, 19, 25, steel[3])  # lower lift arm

    # 3/4 Red Steel Rotary Tiller Hood (ロータリー, x=2..14, y=17..25)
    c.hline(3, 13, 16, red[1])
    c.fill_rect(2, 17, 14, 20, red[4])  # 4px deep 3/4 tiller top cover!
    c.hline(3, 13, 17, orange[5])       # warm top-left sheen
    c.hline(2, 14, 20, red[5])          # crisp 3/4 hood front lip
    c.fill_rect(2, 21, 14, 24, red[3])  # curved rear/side flap shield
    c.hline(2, 6, 24, yellow[4])        # yellow safety leveling-board trim
    c.vline(10, 18, 25, red[2])         # chain-case housing on side of tiller

    # Curved Steel Rotary Cultivating Tines & Freshly Turned Paddy Mud Clods underneath (y=25..28)
    for tx in (4, 7, 10, 12):
        c.set(tx, 25, steel[5])
        c.set(tx - 1, 26, steel[4])
        c.set(tx, 27, soil[2])
    c.fill_rect(3, 27, 13, 28, soil[2])
    c.set(5, 27, soil[3])
    c.set(9, 27, earth[2])
    c.set(12, 28, soil[1])

    # --- 6px-Deep 3/4 Sun Canopy & Unmanned Open Operator Deck (ZERO PEOPLE!) ---
    # Far ROPS/canopy frame tubes
    c.vline(22, 7, 15, kuro[2])
    c.vline(33, 7, 14, kuro[2])

    # Deep 3/4 Sun Canopy Roof Top Plane (x=19..36, y=2..7 -> 6px deep!)
    c.hline(20, 35, 1, red[1])
    c.fill_rect(19, 2, 36, 7, red[4])
    c.fill_rect(21, 3, 34, 5, cream[5])  # classic cream-white FRP sun-shield center panel!
    c.hline(21, 33, 3, cream[6])
    c.hline(19, 36, 7, orange[5])        # crisp 1px front canopy rim
    c.hline(19, 36, 8, red[1])           # 1px under-canopy shade

    # Near ROPS safety frame post & grab handle
    c.vline(20, 8, 16, kuro[0])
    c.vline(21, 8, 16, kuro[2])
    c.vline(34, 8, 14, kuro[1])

    # Completely Unmanned Operator Seat & Steering Wheel (NO driver!)
    c.fill_rect(22, 12, 24, 15, kuro[1])  # empty contoured tractor saddle backrest
    c.set(23, 12, kuro[3])
    c.fill_rect(23, 15, 27, 16, kuro[2])  # empty saddle seat pan
    c.vline(32, 12, 16, kuro[2])          # steering column
    c.hline(31, 34, 11, kuro[4])          # angled steering wheel
    c.set(30, 14, orange[4])              # hydraulic range shift knob

    # Dark Cast-Iron Transmission Belly & Chassis Frame (x=26..52, y=19..24)
    c.fill_rect(26, 19, 52, 24, kuro[2])
    c.hline(31, 46, 23, kuro[1])

    # --- Sculpted Bright-Red Engine Bonnet / Hood + Tall Exhaust Muffler (x=35..59, y=10..22) ---
    # 5px Deep 3/4 Engine Hood Top Plane (x=35..57, y=10..14)
    c.hline(36, 56, 9, red[1])
    c.fill_rect(35, 10, 57, 14, red[4])
    c.hline(36, 55, 10, orange[5])  # bright top-left glossy red highlight
    c.hline(36, 56, 11, red[5])
    c.hline(35, 57, 14, orange[5])  # crisp 3/4 hood shoulder line

    # Vertical Black Exhaust Muffler Stack rising through front hood (x=49..50, y=4..12)
    c.fill_rect(49, 6, 50, 12, kuro[1])
    c.vline(49, 6, 11, kuro[3])
    c.vline(49, 4, 5, steel[4])
    c.set(48, 4, steel[5])  # curved rain-deflector exhaust tip

    # Engine Hood Vertical Side Panel, White Kubota/Yanmar Stripe, Grille & Headlights (y=15..21)
    c.fill_rect(35, 15, 58, 20, red[3])
    c.hline(37, 54, 16, white[6])  # crisp white brand stripe
    c.hline(37, 53, 17, blue := P["blue"][4])  # subtle blue accent under white stripe
    c.fill_rect(40, 18, 47, 19, kuro[1])  # dark engine louver mesh
    # Glowing Front Tractor Headlights & Cast-Iron Front Ballast Weights (x=57..61)
    c.fill_rect(57, 15, 58, 17, cw[5])
    c.set(58, 15, yellow[5])
    c.fill_rect(57, 18, 58, 20, kuro[1])  # front radiator grille
    c.fill_rect(58, 20, 61, 23, kuro[2])  # heavy front suitcase ballast weights
    c.hline(58, 61, 20, steel[4])

    # Sculpted Bright-Red Rear Mudguard Fender with 3/4 Top Arch (x=18..31, y=15..19)
    c.fill_rect(19, 15, 30, 17, red[4])
    c.hline(20, 29, 15, orange[5])
    c.hline(18, 31, 18, red[3])
    c.set(18, 16, orange[4])  # rear amber turn blinker on fender

    # --- Chunky Muddy Rear Paddy Wheel (12x12 at x=19..30, y=18..29) ---
    # Outer chunky chevron lug rubber tire
    c.fill_rect(22, 18, 27, 29, kuro[1])
    c.fill_rect(20, 19, 29, 28, kuro[1])
    c.fill_rect(19, 21, 30, 26, kuro[1])
    # Distinct protruding agricultural chevron tire lugs + dried paddy mud splatters!
    for lx, ly in ((22, 18), (25, 18), (28, 19), (30, 22), (19, 22)):
        c.set(lx, ly, kuro[3])
    # Paddy mud caked on lower tire lugs & sidewalls (soil & earth tones!)
    for mx, my, mcol in (
        (19, 25, soil[2]), (20, 26, soil[3]), (20, 27, earth[2]),
        (21, 28, soil[2]), (23, 29, soil[1]), (25, 29, soil[3]),
        (27, 29, soil[1]), (28, 28, earth[2]), (29, 27, soil[2]), (30, 25, soil[3]),
    ):
        c.set(mx, my, mcol)
    # 6x6 Cream-Yellow Heavy Steel Wheel Disc & Red Planetary Axle Hub (x=22..27, y=21..26)
    c.fill_rect(22, 21, 27, 26, cream[5])
    c.set(22, 21, cream[6])
    c.set(27, 26, earth[3])  # mud fleck on rim
    c.fill_rect(24, 23, 25, 24, red[3])
    c.set(24, 23, orange[4])

    # --- Smaller Chunky Muddy Front Steer Wheel (8x8 at x=47..54, y=22..29) ---
    c.fill_rect(49, 22, 52, 29, kuro[1])
    c.fill_rect(48, 23, 53, 28, kuro[1])
    c.fill_rect(47, 24, 54, 27, kuro[1])
    c.set(49, 22, kuro[3])
    c.set(52, 22, kuro[3])
    # Paddy mud on lower front tire tread
    for mx, my, mcol in ((47, 27, soil[2]), (48, 28, earth[2]), (50, 29, soil[2]), (52, 29, soil[1]), (53, 28, soil[3])):
        c.set(mx, my, mcol)
    # 4x4 Cream-Yellow Front Hub
    c.fill_rect(49, 24, 52, 27, cream[5])
    c.set(50, 25, red[3])
    c.set(51, 26, earth[3])

    c.save("jp-j16-tractor-red-jp")


# ---------------------------------------------------------------------------
# 4x QA Preview Contact Sheet Builder (with 1x Corner Thumbnails & Grid)
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 3
    rows = 4
    cell_w = 420
    cell_h = 300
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
        "J16 Japanese Vehicles - Batch j16_b06 Logistics Trucks, Dekotora & Work Machinery (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (226 - up.height) // 2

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
    gen_courier_truck_j()
    gen_konbini_truck_j()
    gen_garbage_truck_b()
    gen_dekotora_chrome()
    gen_dump_truck_jp()
    gen_mini_excavator()
    gen_forklift_wh_jp()
    gen_tow_truck_jp()
    gen_tanker_fuel_jp()
    gen_tractor_red_jp()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
