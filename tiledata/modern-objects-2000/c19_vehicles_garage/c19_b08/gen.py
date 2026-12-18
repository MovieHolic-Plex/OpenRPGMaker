#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 19 (c19_vehicles_garage), Batch c19_b08
주유소·셀프세차장·전기차충전 라운지 10종 (Gas Station, Self Car-Wash & EV Charging Hub)
1-Pass Blank-Slate Pixel Art Generator (fable-city.json locked, pv=0, av=0, #000000=0px)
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)["ramps"]

R: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in cols] for k, cols in _RAW.items()
}


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vspan(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hspan(x0, x1, y0, col)
        self.hspan(x0, x1, y1, col)
        self.vspan(x0, y0, y1, col)
        self.vspan(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int, core_pad: int = 2) -> None:
        """Opaque 2-tone grounded drop shadow offset to bottom-right (upper-left sun)."""
        sh_outer = R["asphalt"][1]
        sh_core = R["asphalt"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.put(x, y, sh_outer)
        if x1 - x0 >= core_pad * 2 and y1 - y0 >= 1:
            self.rect(x0 + core_pad, y0, x1 - core_pad, max(y0, y1 - 1), sh_core)

    def box34(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_h: int,
        out_col: tuple[int, int, int, int],
        top_fill: tuple[int, int, int, int],
        top_hi: tuple[int, int, int, int],
        lip_col: tuple[int, int, int, int],
        eave_col: tuple[int, int, int, int],
        front_fill: tuple[int, int, int, int],
        front_lt: tuple[int, int, int, int],
        front_dk: tuple[int, int, int, int],
    ) -> int:
        """
        Strict Form-Class A 3/4 orthographic box:
        - Strictly vertical left/right walls (no trapezoid, no isometric side face)
        - Parallel rectangular top plane of depth `top_h`
        - 1px bright front lip + 1px undercut eave shadow + vertical front face
        Returns y coordinate where front face body begins (below eave).
        """
        self.rect(x0, y0, x1, y1, out_col)
        ty0 = y0 + 1
        ty1 = y0 + top_h - 1
        self.rect(x0 + 1, ty0, x1 - 1, ty1, top_fill)
        self.hspan(x0 + 1, x1 - 2, ty0, top_hi)
        self.vspan(x0 + 1, ty0, ty1, top_hi)
        y_lip = ty1 + 1
        self.hspan(x0 + 1, x1 - 1, y_lip, lip_col)
        y_eave = y_lip + 1
        self.hspan(x0 + 1, x1 - 1, y_eave, eave_col)
        fy0 = y_eave + 1
        fy1 = y1 - 1
        if fy0 <= fy1:
            self.rect(x0 + 1, fy0, x1 - 1, fy1, front_fill)
            self.vspan(x0 + 1, fy0, fy1, front_lt)
            self.vspan(x1 - 1, fy0, fy1, front_dk)
        return fy0

    def digit3x5(self, x: int, y: int, ch: str, col: tuple[int, int, int, int], hi: tuple[int, int, int, int] | None = None) -> None:
        glyphs = {
            "0": ["111", "101", "101", "101", "111"],
            "1": ["010", "110", "010", "010", "111"],
            "2": ["111", "001", "111", "100", "111"],
            "3": ["111", "001", "011", "001", "111"],
            "4": ["101", "101", "111", "001", "001"],
            "5": ["111", "100", "111", "001", "111"],
            "6": ["111", "100", "111", "101", "111"],
            "7": ["111", "001", "001", "010", "010"],
            "8": ["111", "101", "111", "101", "111"],
            "9": ["111", "101", "111", "001", "111"],
        }
        g = glyphs.get(ch)
        if not g:
            return
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == "1":
                    c = hi if (hi and ry == 0 and rx <= 1) else col
                    self.put(x + rx, y + ry, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


# ==============================================================================
# 1. mo2k-c19-gas-island-twin (4x3 = 64x48, Form-Class A)
# Modern self-service gas-station concrete curb island mounting twin
# yellow/green/blue fuel dispensers, receipt screens, hanging black hoses,
# and overhead grade signs.
# ==============================================================================
def gen_gas_island_twin() -> Path:
    c = Canvas(4, 3)  # 64x48

    # Grounded drop shadow under the entire concrete island
    c.ground_shadow(3, 44, 62, 46, core_pad=3)

    # Raised Concrete Safety Curb Island (x=2..60, y=33..44) — strict 3/4 slab
    c.rect(3, 33, 59, 44, R["concrete"][0])
    c.vspan(2, 35, 43, R["concrete"][0])
    c.vspan(60, 35, 43, R["concrete"][0])

    # 3/4 Top Concrete Deck (y=34..39, 6px deep)
    c.rect(4, 34, 58, 39, R["concrete"][4])
    c.rect(3, 35, 59, 39, R["concrete"][4])
    c.hspan(4, 58, 34, R["concrete"][5])
    for jx in (19, 31, 43):
        c.vspan(jx, 35, 39, R["concrete"][3])
    c.hspan(6, 56, 36, R["concrete"][5])

    # Crisp 1px bright front curb lip (y=40) + vertical concrete curb wall (y=41..43)
    c.hspan(3, 59, 40, R["concrete"][6])
    c.rect(3, 41, 59, 43, R["concrete"][2])
    c.hspan(4, 58, 41, R["concrete"][3])

    # Yellow-and-charcoal hazard nose bumper stripes at left & right island ends
    for bx0, bx1 in ((3, 9), (53, 59)):
        for x in range(bx0, bx1 + 1):
            is_ylw = ((x + 1) // 2) % 2 == 0
            c.put(x, 40, R["yellow"][5] if is_ylw else R["kuro"][2])
            c.put(x, 41, R["yellow"][4] if is_ylw else R["kuro"][1])
            c.put(x, 42, R["yellow"][4] if is_ylw else R["kuro"][1])
            c.put(x, 43, R["yellow"][2] if is_ylw else R["kuro"][0])

    # Compact Yellow Steel U-Bollards at left (x=3..8) & right (x=54..59) ends with crisp dark outline
    for ux in (3, 54):
        c.hspan(ux + 1, ux + 5, 38, R["concrete"][2])
        # Dark material outline around U-arch
        c.rect(ux, 26, ux + 5, 37, R["yellow"][0])
        c.hspan(ux + 1, ux + 4, 25, R["yellow"][0])
        # Hollow center of U-bollard revealing sky above y=33 and concrete deck below y=34
        for hy in range(28, 38):
            bg = (0, 0, 0, 0) if hy < 33 else (R["concrete"][0] if hy == 33 else R["concrete"][4])
            c.put(ux + 2, hy, bg)
            c.put(ux + 3, hy, bg)
        # Lit yellow tubular arch & legs
        c.hspan(ux + 1, ux + 4, 26, R["yellow"][5])
        c.hspan(ux + 1, ux + 4, 27, R["yellow"][4])
        c.vspan(ux + 1, 27, 36, R["yellow"][4])
        c.vspan(ux + 4, 27, 36, R["yellow"][3])
        for by in (30, 34):
            c.put(ux + 1, by, R["kuro"][1])
            c.put(ux + 4, by, R["kuro"][1])
        c.put(ux + 1, 37, R["steel"][3])
        c.put(ux + 4, 37, R["steel"][3])

    def draw_dispenser(dx0: int) -> None:
        dx1 = dx0 + 18  # 19px wide dispenser
        c.rect(dx0 + 2, 36, dx1 + 1, 38, R["concrete"][2])

        # 1) Overhead Grade Header Canopy Box (dx0..dx1, y=3..14) — Class A 5px top plane
        fy_hdr = c.box34(
            dx0,
            3,
            dx1,
            14,
            top_h=5,
            out_col=R["steel"][0],
            top_fill=R["coolwhite"][4],
            top_hi=R["white"][6],
            lip_col=R["white"][6],
            eave_col=R["tile"][1],
            front_fill=R["navy"][2],
            front_lt=R["blue"][4],
            front_dk=R["navy"][1],
        )
        c.hspan(dx0 + 3, dx1 - 3, 5, R["coolwhite"][3])
        c.hspan(dx0 + 3, dx1 - 3, 6, R["coolwhite"][5])

        # Overhead grade sign fascia (y=10..13): Yellow / Green / Blue grade blocks
        c.rect(dx0 + 2, fy_hdr, dx0 + 6, 13, R["yellow"][4])
        c.hspan(dx0 + 2, dx0 + 5, fy_hdr, R["yellow"][5])
        c.put(dx0 + 4, fy_hdr + 1, R["kuro"][1])

        c.rect(dx0 + 7, fy_hdr, dx0 + 11, 13, R["green"][4])
        c.hspan(dx0 + 7, dx0 + 10, fy_hdr, R["green"][5])
        c.put(dx0 + 9, fy_hdr + 1, R["white"][6])

        c.rect(dx0 + 12, fy_hdr, dx0 + 16, 13, R["blue"][4])
        c.hspan(dx0 + 12, dx0 + 15, fy_hdr, R["blue"][5])
        c.put(dx0 + 14, fy_hdr + 1, R["white"][6])

        # 2) Main Dispenser Body Column (dx0+1 .. dx1-1 = 17px wide, y=14..37)
        bx0, bx1 = dx0 + 1, dx1 - 1
        c.rect(bx0, 14, bx1, 37, R["steel"][0])
        c.rect(bx0 + 1, 15, bx1 - 1, 36, R["coolwhite"][4])
        c.vspan(bx0 + 1, 15, 36, R["white"][6])
        c.vspan(bx0 + 2, 15, 36, R["coolwhite"][3])
        c.vspan(bx1 - 2, 15, 36, R["coolwhite"][2])
        c.vspan(bx1 - 1, 15, 36, R["steel"][2])

        # Dark Slate Upper Meter & Touchscreen Console (bx0+3 .. bx1-3 = 11px wide, y=15..25)
        c.rect(bx0 + 3, 15, bx1 - 3, 25, R["kuro"][0])
        c.rect(bx0 + 4, 16, bx1 - 4, 19, R["ink"][0])
        c.hspan(bx0 + 5, bx0 + 10, 17, R["green"][5])
        c.put(bx0 + 7, 17, R["ink"][0])
        c.hspan(bx0 + 6, bx0 + 10, 18, R["yellow"][4])
        c.put(bx0 + 8, 18, R["ink"][0])

        # Blue Touchscreen + White Receipt Paper Slip + RF Card Tap Pad (y=21..24)
        c.rect(bx0 + 4, 21, bx0 + 8, 24, R["glass"][3])
        c.rect(bx0 + 4, 21, bx0 + 7, 23, R["glass"][5])
        c.put(bx0 + 5, 22, R["white"][6])
        c.rect(bx0 + 10, 21, bx0 + 12, 22, R["steel"][3])
        c.hspan(bx0 + 10, bx0 + 11, 22, R["white"][6])
        c.put(bx0 + 10, 23, R["white"][5])
        c.rect(bx0 + 10, 24, bx0 + 12, 24, R["teal"][4])

        # 3) Symmetrical 3-Nozzle Holster Bay (bx0+3 .. bx1-3 = 11px wide, y=26..32)
        c.rect(bx0 + 3, 26, bx1 - 3, 32, R["kuro"][2])
        c.hspan(bx0 + 3, bx1 - 3, 26, R["kuro"][0])
        # Symmetrical positions inside 11px bay: +3..+4 (Yellow), +7..+8 (Green), +11..+12 (Blue)
        nozzle_specs = [
            (bx0 + 3, R["yellow"][4], R["yellow"][5], R["yellow"][2]),
            (bx0 + 7, R["green"][4], R["green"][5], R["green"][2]),
            (bx0 + 11, R["blue"][4], R["blue"][5], R["blue"][2]),
        ]
        for nx, ncol, nhi, ndk in nozzle_specs:
            c.rect(nx, 27, nx + 1, 31, R["ink"][0])
            c.put(nx, 28, nhi)
            c.put(nx + 1, 28, ncol)
            c.put(nx, 29, ncol)
            c.put(nx + 1, 29, ndk)
            c.put(nx, 30, R["steel"][5])
            c.put(nx + 1, 31, ndk)

        # Lower Kickplate Skirt (y=33..36)
        c.rect(bx0 + 2, 33, bx1 - 2, 36, R["blue"][3])
        c.hspan(bx0 + 2, bx1 - 2, 33, R["blue"][4])
        c.hspan(bx0 + 2, bx1 - 2, 36, R["navy"][1])

        # 4) Hanging Black Rubber Fuel Hoses looping smoothly on outer sides
        hx_l = dx0 - 1
        c.put(dx0, 15, R["steel"][3])
        c.vspan(hx_l, 16, 33, R["kuro"][1])
        c.put(hx_l, 34, R["kuro"][0])
        c.hspan(hx_l + 1, bx0 + 3, 35, R["kuro"][0])
        c.vspan(bx0 + 3, 32, 34, R["kuro"][1])

        hx_r = dx1 + 1
        c.put(dx1, 15, R["steel"][3])
        c.vspan(hx_r, 16, 33, R["kuro"][0])
        c.put(hx_r, 34, R["kuro"][0])
        c.hspan(bx0 + 12, hx_r - 1, 35, R["kuro"][0])
        c.vspan(bx0 + 12, 32, 34, R["kuro"][1])

    draw_dispenser(10)
    draw_dispenser(34)

    # Center Island Red Fire-Extinguisher Cabinet between the twin pumps (x=29..33, y=23..37)
    c.box34(
        29,
        23,
        33,
        37,
        top_h=4,
        out_col=R["red"][0],
        top_fill=R["red"][4],
        top_hi=R["red"][5],
        lip_col=R["red"][5],
        eave_col=R["red"][1],
        front_fill=R["red"][3],
        front_lt=R["red"][4],
        front_dk=R["red"][2],
    )
    c.rect(30, 30, 32, 33, R["white"][5])
    c.vspan(31, 31, 33, R["red"][3])
    c.hspan(29, 33, 37, R["kuro"][1])

    return c.save("mo2k-c19-gas-island-twin")


# ==============================================================================
# 2. mo2k-c19-gas-price-pylon (2x4 = 32x64, Form-Class B)
# Tall modern gas-station roadside LED fuel-price pylon totem glowing bright
# green and amber digital liter prices on dark slate bezel.
# ==============================================================================
def gen_gas_price_pylon() -> Path:
    c = Canvas(2, 4)  # 32x64

    # Grounded drop shadow at base
    c.ground_shadow(3, 60, 30, 62, core_pad=3)

    # Heavy Stepped Concrete Base Plinth (x=2..29, y=52..60) — crisp 3/4 top terrace
    c.box34(
        2,
        52,
        29,
        60,
        top_h=4,
        out_col=R["concrete"][0],
        top_fill=R["concrete"][4],
        top_hi=R["concrete"][5],
        lip_col=R["concrete"][6],
        eave_col=R["concrete"][1],
        front_fill=R["concrete"][3],
        front_lt=R["concrete"][4],
        front_dk=R["concrete"][2],
    )
    for ax in (4, 27):
        c.put(ax, 54, R["steel"][2])

    # Main Tall Roadside Pylon Totem Monolith (x=4..27 = 24px wide, y=2..54)
    # Form-Class B: 5px 3/4 top cap (y=3..6), bright lip (y=7), eave shadow (y=8), slim slate bezel front
    fy = c.box34(
        4,
        2,
        27,
        54,
        top_h=5,
        out_col=R["kuro"][0],
        top_fill=R["steel"][4],
        top_hi=R["steel"][6],
        lip_col=R["white"][6],
        eave_col=R["kuro"][1],
        front_fill=R["kuro"][2],
        front_lt=R["steel"][4],
        front_dk=R["kuro"][1],
    )
    # Top solar sensor panel & red aviation beacon on cap
    c.rect(8, 4, 23, 5, R["glass"][2])
    c.hspan(8, 16, 4, R["glass"][4])
    c.hspan(15, 16, 1, R["red"][4])
    c.put(15, 1, R["red"][5])
    c.hspan(15, 16, 2, R["kuro"][1])

    # Anodized silver side frame columns running vertically down the pylon
    c.vspan(5, fy, 53, R["steel"][5])
    c.vspan(6, fy, 53, R["steel"][3])
    c.vspan(25, fy, 53, R["steel"][2])
    c.vspan(26, fy, 53, R["kuro"][1])

    # Brand Crown Illuminated Emblem Header (x=7..24, y=9..17)
    c.rect(7, 9, 24, 17, R["blue"][2])
    c.rect(8, 10, 23, 16, R["blue"][4])
    c.hspan(8, 22, 10, R["blue"][5])
    # Glowing emerald-and-gold Eco-Star emblem
    c.rect(12, 11, 19, 15, R["green"][4])
    c.rect(13, 12, 18, 14, R["yellow"][5])
    c.hspan(14, 17, 12, R["white"][6])
    c.hspan(15, 16, 11, R["white"][6])

    c.hspan(5, 26, 18, R["kuro"][0])
    c.hspan(6, 25, 19, R["steel"][4])

    # 3 Uniform 18px-wide LED Fuel-Price Display Modules (x=7..24, y=20..46)
    # Layout inside x=7..24:
    # - Grade Tag Pill: x=7..8 (2px)
    # - Dark Gap: x=9 (1px)
    # - Four crisp 3x5 LED digits at x=10..12, x=14..16, x=18..20, x=22..24!
    rows = [
        (21, R["yellow"][4], R["yellow"][5], "1645", R["green"][5], R["white"][6], R["green"][1]),
        (30, R["blue"][4], R["blue"][5], "1528", R["yellow"][5], R["white"][6], R["orange"][1]),
        (39, R["teal"][4], R["teal"][5], "0985", R["green"][4], R["green"][5], R["green"][1]),
    ]
    for ry, tag_c, tag_hi, price_str, led_c, led_hi, dim_bg in rows:
        c.rect(7, ry, 24, ry + 6, R["ink"][0])
        c.hspan(7, 24, ry + 7, R["kuro"][3])

        # Left fuel-grade color indicator pill (x=7..8)
        c.rect(7, ry + 1, 8, ry + 5, tag_c)
        c.put(7, ry + 1, tag_hi)

        # Subtle unlit LED matrix dots
        for gx in range(10, 25, 2):
            for gy in range(ry + 1, ry + 6, 2):
                c.put(gx, gy, dim_bg)

        # Four full 3x5 LED digits with 1px dark spacing
        for idx, ch in enumerate(price_str):
            c.digit3x5(10 + idx * 4, ry + 1, ch, led_c, led_hi)

    # Bottom "24H" + Open-Arrow LED Ticker Strip (x=7..24, y=48..51)
    c.rect(7, 48, 24, 51, R["ink"][0])
    # Amber "24" badge on left (x=8..13) + Cyan directional entry arrow on right (x=16..22)
    c.hspan(8, 9, 49, R["orange"][5])
    c.hspan(8, 9, 50, R["orange"][4])
    c.hspan(11, 12, 49, R["orange"][5])
    c.put(12, 50, R["orange"][4])
    # Glowing cyan entry arrow ">>>"
    for ax in (16, 19, 22):
        c.put(ax, 49, R["teal"][5])
        c.put(ax + 1, 50, R["glass"][6])

    return c.save("mo2k-c19-gas-price-pylon")


# ==============================================================================
# 3. mo2k-c19-self-wash-bay (2x3 = 32x48, Form-Class A)
# Stainless-steel coin-op self car-wash bay control kiosk with glowing mode
# buttons, hanging high-pressure spray wand, and blue foam brush.
# ==============================================================================
def gen_self_wash_bay() -> Path:
    c = Canvas(2, 3)  # 32x48

    # Grounded drop shadow
    c.ground_shadow(3, 44, 30, 46, core_pad=3)

    # Concrete Wet-Bay Mounting Pad (x=3..29, y=41..44)
    c.rect(3, 41, 29, 44, R["concrete"][1])
    c.rect(4, 41, 28, 42, R["concrete"][4])
    c.hspan(4, 28, 43, R["concrete"][2])

    # Main Brushed Stainless-Steel Coin-Op Control Kiosk (x=7..22, y=6..42)
    fy = c.box34(
        7,
        6,
        22,
        42,
        top_h=6,
        out_col=R["steel"][0],
        top_fill=R["steel"][5],
        top_hi=R["steel"][6],
        lip_col=R["white"][6],
        eave_col=R["steel"][1],
        front_fill=R["steel"][4],
        front_lt=R["steel"][6],
        front_dk=R["steel"][2],
    )
    # Top status beacon dome on stainless roof
    c.rect(13, 3, 16, 6, R["teal"][1])
    c.rect(14, 4, 15, 5, R["teal"][5])
    c.put(14, 4, R["white"][6])
    c.hspan(9, 20, 9, R["white"][6])

    # Dark Recessed Control Console Faceplate (x=9..20, y=14..32)
    c.rect(9, fy, 20, 32, R["kuro"][1])
    c.frame(9, fy, 20, 32, R["steel"][2])

    # Top Red/Amber Remaining-Time LED Countdown Window (x=10..19, y=15..18)
    c.rect(10, 15, 19, 18, R["ink"][0])
    c.rect(11, 16, 12, 17, R["red"][4])
    c.put(11, 16, R["red"][5])
    c.rect(14, 16, 15, 17, R["red"][5])
    c.put(16, 16, R["yellow"][5])
    c.rect(17, 16, 18, 17, R["yellow"][4])

    # Left Column: 5 Glowing Mode Selector Buttons (y=20..28)
    modes = [
        (20, R["blue"][5], R["blue"][3]),
        (22, R["teal"][5], R["teal"][3]),
        (24, R["pink"][5], R["pink"][3]),
        (26, R["yellow"][5], R["yellow"][3]),
        (28, R["green"][5], R["green"][3]),
    ]
    for my, b_hi, b_mid in modes:
        c.put(11, my, b_hi)
        c.put(12, my, b_mid)
        c.hspan(13, 14, my, R["steel"][5])

    # Right Column: RF Wash-Card Tap Pad + Coin Slot + Return Cup (x=16..19, y=20..31)
    c.rect(16, 20, 19, 24, R["blue"][3])
    c.rect(17, 21, 18, 23, R["glass"][5])
    c.put(17, 21, R["white"][6])
    c.vspan(17, 26, 27, R["ink"][0])
    c.put(18, 26, R["yellow"][4])
    c.rect(16, 29, 19, 30, R["kuro"][0])
    c.hspan(16, 19, 31, R["steel"][5])

    # Lower Stainless Vault Door (y=34..40) with T-handle lock & louvers
    c.frame(9, 34, 20, 40, R["steel"][2])
    c.rect(10, 35, 19, 39, R["steel"][4])
    c.vspan(10, 35, 39, R["steel"][5])
    c.hspan(17, 18, 37, R["kuro"][1])
    c.put(18, 36, R["steel"][6])
    c.hspan(11, 14, 36, R["steel"][2])
    c.hspan(11, 14, 38, R["steel"][2])

    # LEFT SIDE: High-Pressure Trigger Spray Wand in Stainless Holster Quiver (x=2..6)
    # Braided black high-pressure hose looping from upper bracket down to wand grip
    c.hspan(3, 6, 15, R["steel"][2])
    c.vspan(2, 16, 36, R["kuro"][0])
    c.vspan(3, 17, 19, R["kuro"][2])
    c.hspan(3, 4, 37, R["kuro"][0])
    # Stainless quiver tube holding lance tip at bottom (x=4..6, y=28..41)
    c.rect(4, 28, 6, 41, R["steel"][1])
    c.vspan(5, 29, 40, R["steel"][5])
    # Slim stainless spray lance rising above with crisp dark contour (x=4..6, y=4..19)
    c.vspan(4, 5, 19, R["steel"][1])
    c.vspan(5, 5, 19, R["steel"][6])
    c.vspan(6, 5, 19, R["steel"][2])
    c.hspan(4, 5, 4, R["yellow"][4])  # brass quick-connect nozzle tip
    # Black ergonomic pistol trigger grip + red trigger safety (x=3..6, y=20..27)
    c.rect(3, 20, 6, 27, R["kuro"][0])
    c.vspan(4, 21, 26, R["kuro"][3])
    c.vspan(5, 22, 25, R["red"][4])

    # RIGHT SIDE: Bright Blue Hog-Hair Foam Brush in Sudsy Bucket Holster (x=23..29)
    # Cylindrical stainless foam-brush bucket (x=23..29, y=31..42)
    c.rect(23, 31, 29, 42, R["steel"][0])
    c.rect(24, 33, 28, 41, R["steel"][3])
    c.vspan(24, 33, 41, R["steel"][5])
    c.vspan(25, 33, 41, R["steel"][4])
    # Organic white soap foam cuff inside bucket mouth (x=24..28, y=30..32 — no stray outer tabs!)
    c.hspan(24, 28, 31, R["white"][6])
    c.hspan(24, 27, 30, R["white"][6])
    c.hspan(25, 28, 32, R["coolwhite"][4])
    c.put(26, 32, R["white"][6])

    # Aluminum brush shaft rising up with dark edge (x=25..27, y=8..24) + blue foam hose coils
    c.vspan(25, 8, 24, R["steel"][1])
    c.vspan(26, 8, 24, R["steel"][6])
    c.vspan(27, 8, 24, R["steel"][1])
    c.put(26, 7, R["kuro"][1])
    for hy in (12, 15, 18, 21):
        c.hspan(23, 25, hy, R["blue"][4])
        c.hspan(23, 25, hy + 1, R["blue"][1])

    # Thick Bright Blue Bristled Foam-Brush Head with dark blue outer contour (x=23..29, y=24..30)
    c.rect(23, 24, 29, 30, R["blue"][0])
    c.rect(24, 25, 28, 29, R["blue"][4])
    c.hspan(24, 27, 25, R["blue"][5])
    c.vspan(24, 25, 29, R["blue"][5])
    c.vspan(28, 26, 29, R["blue"][2])
    c.put(26, 27, R["glass"][6])  # soap suds sparkle on blue bristles

    return c.save("mo2k-c19-self-wash-bay")


# ==============================================================================
# 4. mo2k-c19-carwash-vac-stn (2x3 = 32x48, Form-Class A)
# Bright blue-and-silver self car-wash drying-zone vacuum & air-blower pedestal
# with long coiled black suction hose and mat clips.
# ==============================================================================
def gen_carwash_vac_stn() -> Path:
    c = Canvas(2, 3)  # 32x48

    # Grounded drop shadow
    c.ground_shadow(4, 44, 29, 46, core_pad=3)

    # Concrete Mounting Pedestal Pad (x=5..26, y=42..44)
    c.rect(5, 42, 26, 44, R["concrete"][1])
    c.hspan(6, 25, 42, R["concrete"][5])
    c.hspan(6, 25, 43, R["concrete"][3])

    # Main Cylindrical Vacuum Turbine Pedestal (x=7..23, y=4..42)
    # Form-Class A Drum: 7px 3/4 elliptical blue dome cap (y=4..10) + front lip (y=11) + shadow (y=12)
    c.rect(8, 5, 22, 42, R["navy"][0])
    c.vspan(7, 7, 41, R["navy"][0])
    c.vspan(23, 7, 41, R["navy"][0])
    c.hspan(10, 20, 4, R["navy"][0])

    # 3/4 Elliptical Blue Turbine Dome Top Plane (y=5..10)
    c.hspan(10, 20, 5, R["blue"][5])
    c.rect(8, 6, 22, 10, R["blue"][4])
    c.rect(9, 6, 18, 8, R["blue"][5])
    c.hspan(10, 15, 6, R["glass"][6])
    # Central stainless turbine exhaust cap on top center
    c.rect(13, 6, 17, 8, R["steel"][2])
    c.rect(14, 6, 16, 7, R["steel"][6])
    c.hspan(8, 22, 11, R["blue"][5])
    c.hspan(8, 22, 12, R["blue"][1])

    # Upper Cobalt-Blue Turbine Housing Drum (y=13..22)
    for y in range(13, 23):
        c.put(8, y, R["blue"][3])
        c.hspan(9, 12, y, R["blue"][5])
        c.hspan(13, 18, y, R["blue"][4])
        c.hspan(19, 21, y, R["blue"][3])
        c.put(22, y, R["blue"][2])

    # Crisp White & Yellow Brand Band + Twin Stainless Mat-Holder Alligator Clips (y=15..20)
    c.hspan(9, 21, 15, R["white"][6])
    c.hspan(9, 21, 16, R["yellow"][4])
    c.hspan(9, 21, 18, R["steel"][2])
    for cx in (10, 19):
        c.rect(cx, 17, cx + 1, 20, R["steel"][5])
        c.put(cx, 17, R["white"][6])
        c.put(cx + 1, 20, R["kuro"][1])

    # Heavy Drum Clamp Ring at y=23
    c.hspan(7, 23, 23, R["kuro"][1])
    c.hspan(9, 17, 23, R["steel"][5])
    c.put(8, 23, R["steel"][6])
    c.put(22, 23, R["steel"][4])

    # Lower Brushed-Silver Stainless Dust Canister Body (y=24..41)
    for y in range(24, 42):
        c.put(7, y, R["steel"][0])
        c.put(8, y, R["steel"][4])
        c.hspan(9, 12, y, R["steel"][6])
        c.hspan(13, 18, y, R["steel"][5])
        c.hspan(19, 21, y, R["steel"][3])
        c.put(22, y, R["steel"][2])
        c.put(23, y, R["steel"][0])

    # Coin / Timer Control Box on Front of Silver Drum (x=11..19, y=25..33)
    c.rect(11, 25, 19, 33, R["kuro"][1])
    c.frame(11, 25, 19, 33, R["steel"][2])
    c.rect(12, 26, 18, 28, R["ink"][0])
    c.hspan(13, 16, 27, R["green"][5])
    c.put(13, 30, R["green"][5])
    c.put(15, 30, R["yellow"][5])
    c.vspan(17, 30, 31, R["steel"][5])

    # Bottom Dust-Bin Cleanout Hatch (x=11..19, y=35..40)
    c.frame(11, 35, 19, 40, R["steel"][3])
    c.hspan(14, 16, 37, R["kuro"][2])

    # LEFT SIDE: Long Coiled Black Corrugated Vacuum Suction Hose + Orange Crevice Nozzle (x=2..7, y=15..41)
    c.rect(4, 15, 7, 17, R["kuro"][1])
    c.hspan(4, 7, 15, R["steel"][5])
    c.put(3, 16, R["kuro"][2])
    c.put(2, 17, R["kuro"][1])
    for y in range(18, 40):
        rib = R["kuro"][3] if (y % 2 == 0) else R["kuro"][1]
        c.put(2, y, rib)
        c.put(3, y, R["kuro"][0] if (y % 2 == 0) else R["kuro"][2])
    for y in range(18, 39):
        rib = R["kuro"][2] if (y % 2 == 1) else R["kuro"][0]
        c.put(5, y, rib)
    c.hspan(2, 5, 40, R["kuro"][0])
    c.hspan(3, 5, 39, R["kuro"][2])
    # Bright Orange Flat Crevice Vacuum Nozzle with dark contour holstered at x=4..6, y=24..32
    c.rect(4, 24, 6, 32, R["orange"][0])
    c.rect(4, 25, 5, 31, R["orange"][4])
    c.vspan(4, 25, 30, R["orange"][5])

    # RIGHT SIDE: Coiled Yellow/Orange Air-Blower Spiral Hose & Silver Pistol Air-Gun (x=24..30, y=14..36)
    # Cohesive dark contour backing for the spiral air hose & pistol air-gun
    c.rect(24, 15, 29, 19, R["steel"][0])
    c.hspan(27, 30, 15, R["steel"][0])
    c.hspan(27, 30, 16, R["steel"][6])  # slim air-gun barrel nozzle
    c.rect(25, 16, 27, 18, R["steel"][5])
    c.put(26, 18, R["red"][4])           # red air trigger
    c.hspan(24, 28, 19, R["steel"][4])   # hose hook bracket

    # Cohesive spiral air-hose cylinder with dark valley outlines (x=24..29, y=20..36)
    c.rect(24, 20, 29, 36, R["orange"][0])
    for sy in range(21, 36, 3):
        c.hspan(25, 28, sy, R["yellow"][5])
        c.hspan(25, 28, sy + 1, R["orange"][4])
        c.put(25, sy + 1, R["yellow"][4])
        if sy + 2 <= 35:
            c.hspan(25, 28, sy + 2, R["orange"][1])

    return c.save("mo2k-c19-carwash-vac-stn")


# ==============================================================================
# 5. mo2k-c19-ev-hub-canopy (4x3 = 64x48, Form-Class A)
# Futuristic white-and-cyan ultra-fast 350kW EV charging station island with
# twin slim charger towers, glowing cyan charge rings, and overhead cable booms.
# ==============================================================================
def gen_ev_hub_canopy() -> Path:
    c = Canvas(4, 3)  # 64x48

    # Grounded drop shadow
    c.ground_shadow(3, 44, 62, 46, core_pad=3)

    # 1) Futuristic Raised EV Charging Island Platform (x=2..60, y=34..44)
    c.rect(3, 34, 59, 44, R["kuro"][0])
    c.vspan(2, 36, 43, R["kuro"][0])
    c.vspan(60, 36, 43, R["kuro"][0])
    c.rect(3, 35, 59, 39, R["coolwhite"][3])
    c.hspan(4, 58, 35, R["coolwhite"][4])
    for jx in (18, 31, 44):
        c.vspan(jx, 35, 39, R["coolwhite"][2])
    c.rect(28, 36, 34, 38, R["teal"][3])
    c.hspan(29, 33, 37, R["teal"][5])

    # Glowing Cyan LED Perimeter Curb Strip (y=40) + Dark Slate Curb Face (y=41..43)
    c.hspan(3, 59, 40, R["teal"][5])
    c.hspan(8, 24, 40, R["glass"][6])
    c.hspan(38, 54, 40, R["glass"][6])
    c.rect(3, 41, 59, 43, R["kuro"][2])
    c.hspan(4, 58, 41, R["kuro"][3])

    # 2) Sleek Overhead Cantilever Portal Canopy & Solar Roof (x=5..57, y=2..11) — Class A
    c.box34(
        5,
        2,
        57,
        11,
        top_h=5,
        out_col=R["coolwhite"][0],
        top_fill=R["coolwhite"][5],
        top_hi=R["white"][6],
        lip_col=R["white"][6],
        eave_col=R["teal"][4],
        front_fill=R["kuro"][2],
        front_lt=R["coolwhite"][4],
        front_dk=R["kuro"][1],
    )
    for sx0, sx1 in ((9, 28), (34, 53)):
        c.rect(sx0, 4, sx1, 6, R["glass"][1])
        c.hspan(sx0, sx1 - 3, 4, R["glass"][3])
        for gx in range(sx0 + 4, sx1, 5):
            c.vspan(gx, 4, 6, R["glass"][2])
        c.put(sx0 + 2, 4, R["glass"][5])
        c.put(sx0 + 3, 5, R["glass"][4])

    # Continuous Glowing Cyan 350kW Horizon Strip across canopy fascia (y=8..9)
    c.hspan(6, 56, 8, R["teal"][5])
    c.hspan(10, 26, 8, R["glass"][6])
    c.hspan(36, 52, 8, R["glass"][6])
    c.hspan(6, 56, 9, R["teal"][3])
    c.hspan(6, 56, 10, R["kuro"][1])

    # 3) Overhead Swinging Cable-Management Boom Arms under canopy soffit
    for bx0, bx1, tip_x in ((7, 12, 7), (25, 28, 27), (34, 37, 35), (50, 55, 55)):
        c.rect(bx0, 11, bx1, 12, R["kuro"][2])
        c.put(tip_x, 12, R["teal"][5])

    def draw_ev_tower(tx0: int) -> None:
        tx1 = tx0 + 14
        c.rect(tx0 + 1, 37, tx1 + 1, 38, R["coolwhite"][1])

        c.rect(tx0, 11, tx1, 37, R["coolwhite"][0])
        c.rect(tx0 + 1, 11, tx1 - 1, 36, R["coolwhite"][5])
        c.vspan(tx0 + 1, 11, 36, R["white"][6])
        c.vspan(tx0 + 2, 11, 36, R["white"][6])
        c.vspan(tx1 - 2, 11, 36, R["coolwhite"][3])
        c.vspan(tx1 - 1, 11, 36, R["coolwhite"][2])
        c.hspan(tx0 + 1, tx1 - 1, 11, R["coolwhite"][2])

        gx0, gx1 = tx0 + 3, tx1 - 3
        c.rect(gx0, 12, gx1, 34, R["glass"][0])

        # Signature Glowing Cyan Circular Charge Halo Ring (7x7 ring)
        cx, cy = tx0 + 7, 16
        ring_pts = [
            (-1, -3), (0, -3), (1, -3),
            (-2, -2), (2, -2),
            (-3, -1), (3, -1),
            (-3, 0), (3, 0),
            (-3, 1), (3, 1),
            (-2, 2), (2, 2),
            (-1, 3), (0, 3), (1, 3),
        ]
        for dx, dy in ring_pts:
            col = R["glass"][6] if (dx <= 0 and dy <= 0) else R["teal"][5]
            c.put(cx + dx, cy + dy, col)
        c.put(cx, cy - 1, R["white"][6])
        c.put(cx, cy, R["teal"][5])
        c.put(cx, cy + 1, R["green"][5])

        # High-res Portrait SOC Battery Touchscreen (y=21..28)
        c.rect(gx0 + 1, 21, gx1 - 1, 28, R["glass"][1])
        c.rect(gx0 + 2, 22, gx1 - 2, 24, R["teal"][4])
        c.hspan(gx0 + 2, gx1 - 3, 22, R["green"][5])
        c.hspan(gx0 + 2, gx0 + 5, 26, R["white"][6])
        c.hspan(gx0 + 2, gx0 + 4, 27, R["glass"][5])
        c.put(gx1 - 2, 27, R["teal"][5])

        c.hspan(gx0 + 1, gx1 - 1, 30, R["teal"][4])
        c.rect(gx0 + 1, 31, gx1 - 1, 33, R["kuro"][2])
        c.rect(tx0 + 1, 35, tx1 - 1, 36, R["kuro"][2])
        c.hspan(tx0 + 2, tx1 - 2, 35, R["steel"][4])

    draw_ev_tower(11)
    draw_ev_tower(37)

    # All 4 Liquid-Cooled CCS Fast-Charge Cables forming complete smooth U-loops from overhead booms!
    # Outer Left Cable (boom x=7 -> loop y=35 -> plug x=10)
    c.vspan(7, 13, 33, R["kuro"][1])
    c.vspan(8, 14, 22, R["kuro"][2])
    c.put(8, 34, R["kuro"][0])
    c.put(9, 35, R["kuro"][0])
    c.vspan(10, 31, 34, R["kuro"][1])
    c.rect(9, 26, 11, 30, R["kuro"][2])
    c.vspan(10, 26, 29, R["white"][6])
    c.put(9, 27, R["teal"][5])

    # Inner Left Cable (boom x=27 -> loop y=34 -> plug x=25..26)
    c.vspan(27, 13, 33, R["kuro"][1])
    c.put(26, 34, R["kuro"][0])
    c.vspan(25, 31, 33, R["kuro"][1])
    c.rect(25, 26, 26, 30, R["kuro"][2])
    c.vspan(25, 26, 29, R["white"][5])
    c.put(26, 27, R["teal"][5])

    # Inner Right Cable (boom x=35 -> loop y=34 -> plug x=36..37)
    c.vspan(35, 13, 33, R["kuro"][1])
    c.put(36, 34, R["kuro"][0])
    c.vspan(37, 31, 33, R["kuro"][1])
    c.rect(36, 26, 37, 30, R["kuro"][2])
    c.vspan(37, 26, 29, R["white"][6])
    c.put(36, 27, R["teal"][5])

    # Outer Right Cable (boom x=55 -> loop y=35 -> plug x=52)
    c.vspan(55, 13, 33, R["kuro"][0])
    c.put(54, 34, R["kuro"][0])
    c.put(53, 35, R["kuro"][0])
    c.vspan(52, 31, 34, R["kuro"][1])
    c.rect(51, 26, 53, 30, R["kuro"][2])
    c.vspan(52, 26, 29, R["coolwhite"][4])
    c.put(53, 27, R["teal"][5])

    # Center Compact Payment Terminal Pedestal (x=29..33, y=23..37)
    c.box34(
        29,
        23,
        33,
        37,
        top_h=4,
        out_col=R["kuro"][1],
        top_fill=R["coolwhite"][4],
        top_hi=R["white"][6],
        lip_col=R["teal"][5],
        eave_col=R["kuro"][2],
        front_fill=R["kuro"][2],
        front_lt=R["coolwhite"][3],
        front_dk=R["kuro"][1],
    )
    c.rect(30, 29, 32, 32, R["glass"][4])
    c.put(30, 29, R["white"][6])

    return c.save("mo2k-c19-ev-hub-canopy")


# ==============================================================================
# 6. mo2k-c19-mat-washer-mach (2x2 = 32x32, Form-Class A)
# Compact stainless-and-orange self car-wash rubber floor-mat automatic roller
# washer machine with horizontal feed slot.
# ==============================================================================
def gen_mat_washer_mach() -> Path:
    c = Canvas(2, 2)  # 32x32

    # Grounded drop shadow
    c.ground_shadow(4, 28, 29, 30, core_pad=3)

    # Heavy rubber leveling feet at y=27..28
    for fx in (5, 25):
        c.rect(fx, 27, fx + 2, 28, R["kuro"][1])
        c.put(fx, 27, R["kuro"][3])

    # Main Industrial Stainless & Safety-Orange Roller Cabinet (x=3..28, y=3..27)
    # Strict Class A: 6px deep 3/4 top hood (y=4..8), bright front lip (y=9), eave shadow (y=10)
    c.box34(
        3,
        3,
        28,
        27,
        top_h=6,
        out_col=R["steel"][0],
        top_fill=R["steel"][5],
        top_hi=R["steel"][6],
        lip_col=R["white"][6],
        eave_col=R["steel"][1],
        front_fill=R["steel"][4],
        front_lt=R["steel"][6],
        front_dk=R["steel"][2],
    )

    # Molded Safety-Orange Side Cowls wrapping both top-left/right and front side pillars
    c.rect(4, 4, 7, 8, R["orange"][4])
    c.hspan(4, 7, 4, R["orange"][5])
    c.vspan(4, 4, 8, R["orange"][5])
    c.hspan(4, 7, 9, R["orange"][5])
    c.hspan(4, 7, 10, R["orange"][1])
    c.rect(4, 11, 6, 26, R["orange"][3])
    c.vspan(4, 11, 26, R["orange"][4])

    c.rect(24, 4, 27, 8, R["orange"][3])
    c.hspan(24, 26, 4, R["orange"][4])
    c.hspan(24, 27, 9, R["orange"][4])
    c.hspan(24, 27, 10, R["orange"][0])
    c.rect(25, 11, 27, 26, R["orange"][2])
    c.vspan(27, 11, 26, R["orange"][1])

    # Top lid brushed stainless details: hinged seam, caution decal & Red E-Stop mushroom button
    c.hspan(9, 22, 6, R["steel"][4])
    c.hspan(9, 22, 7, R["white"][6])
    c.rect(10, 4, 13, 5, R["yellow"][4])
    c.put(11, 4, R["kuro"][1])
    c.rect(20, 4, 22, 6, R["yellow"][4])
    c.rect(20, 4, 21, 5, R["red"][4])
    c.put(20, 4, R["red"][5])

    # Horizontal Feed Throat & Active Blue Nylon Brush Roller Slot (x=7..24, y=11..15)
    c.rect(7, 11, 24, 15, R["ink"][0])
    for rx in range(8, 24):
        c.put(rx, 12, R["blue"][4] if (rx % 2 == 0) else R["glass"][5])
    # Stainless feed guide table shelf (y=15..16) with orange feed guide markers
    c.hspan(7, 24, 15, R["white"][6])
    c.hspan(7, 24, 16, R["steel"][3])
    c.put(8, 15, R["orange"][4])
    c.put(23, 15, R["orange"][4])

    # Crisp Waffle-Textured Rubber Car Floor-Mat feeding halfway into the roller slot (x=9..19, y=13..19)
    c.rect(9, 13, 19, 19, R["kuro"][0])
    c.rect(10, 13, 18, 18, R["kuro"][2])
    c.hspan(10, 18, 18, R["kuro"][4])  # lit front edge of protruding rubber mat
    for mx in range(11, 18, 2):
        for my in (14, 16):
            c.put(mx, my, R["kuro"][4])
    # Sparkling soap/water beads on wet rubber mat
    c.put(12, 14, R["glass"][6])
    c.put(16, 15, R["white"][6])

    # Right Control Pod: Green START / Red STOP buttons (x=21..24, y=17..21)
    c.rect(21, 17, 24, 21, R["kuro"][1])
    c.put(22, 18, R["green"][5])
    c.put(23, 18, R["green"][3])
    c.put(22, 20, R["red"][5])
    c.put(23, 20, R["red"][3])

    # Lower Washed-Mat Return Chute & Horizontal Stainless Rollers (x=8..20, y=21..25)
    c.rect(8, 21, 20, 25, R["kuro"][1])
    c.hspan(8, 20, 22, R["steel"][6])
    c.hspan(8, 20, 24, R["steel"][5])
    c.hspan(7, 24, 26, R["steel"][2])

    return c.save("mo2k-c19-mat-washer-mach")


# ==============================================================================
# 7. mo2k-c19-wash-bucket-kit (2x1 = 32x16, Form-Class C)
# Car-detailing enthusiast floor kit: foamy sudsy wash bucket, plush microfiber
# towels, wheel brush, and colorful car-wax spray bottles.
# ==============================================================================
def gen_wash_bucket_kit() -> Path:
    c = Canvas(2, 1)  # 32x16

    # Grounded contact shadows for open-contour floor kit cluster (Form-Class C)
    c.ground_shadow(2, 13, 14, 15, core_pad=2)
    c.ground_shadow(13, 13, 30, 15, core_pad=2)

    # 1) Back-Right Trio of Colorful Car-Wax & Detailing Trigger Spray Bottles with crisp dark contours!
    # Bottle A (x=15..19, y=2..11): Golden-Yellow Ceramic Wax Spray Bottle
    c.rect(15, 4, 19, 11, R["yellow"][0])
    c.rect(16, 5, 18, 10, R["yellow"][4])
    c.vspan(16, 5, 10, R["yellow"][5])
    c.hspan(16, 17, 7, R["kuro"][1])   # sleek black label
    c.rect(16, 2, 18, 3, R["kuro"][1])
    c.put(16, 2, R["white"][6])        # white spray nozzle
    c.put(18, 3, R["yellow"][4])       # trigger lever

    # Bottle B (x=20..24, y=1..11): Vivid Pink/Crimson Iron-Remover Wheel Cleaner
    c.rect(20, 3, 24, 11, R["red"][0])
    c.rect(21, 4, 23, 10, R["pink"][4])
    c.vspan(21, 4, 10, R["pink"][5])
    c.hspan(21, 22, 6, R["white"][6])  # crisp white label
    c.hspan(21, 23, 1, R["white"][6])  # white trigger head
    c.put(20, 2, R["pink"][5])         # nozzle tip
    c.put(22, 2, R["coolwhite"][3])

    # Bottle C (x=25..29, y=2..12): Emerald-Green Bug & Glass Cleaner Spray
    c.rect(25, 4, 29, 12, R["green"][0])
    c.rect(26, 5, 28, 11, R["green"][4])
    c.vspan(26, 5, 11, R["green"][5])
    c.hspan(26, 27, 8, R["white"][6])
    c.hspan(26, 28, 2, R["kuro"][1])
    c.put(25, 3, R["green"][5])
    c.put(27, 3, R["kuro"][2])

    # 2) Left: 20L Detailing Wash Bucket with Red Grit-Guard Base & Billowing White Soap Suds (x=2..13, y=1..13)
    # Tapered Glossy Blue Bucket Body (y=6..11) + Red Grit-Guard Base (y=12..13)
    c.rect(3, 5, 12, 13, R["blue"][0])
    for y in range(6, 12):
        c.put(3, y, R["blue"][0])
        c.put(4, y, R["blue"][4])
        c.hspan(5, 6, y, R["blue"][5])   # clean vertical glossy cylinder sheen!
        c.hspan(7, 9, y, R["blue"][3])
        c.hspan(10, 11, y, R["blue"][2])
        c.put(12, y, R["blue"][0])

    # Red Bottom Grit-Guard Base Ring (x=4..11, y=12..13)
    c.put(3, 12, R["red"][0])
    c.hspan(4, 11, 12, R["red"][3])
    c.hspan(5, 7, 12, R["red"][4])
    c.put(12, 12, R["red"][0])
    c.hspan(4, 11, 13, R["red"][0])

    # Crisp 3/4 Elliptical Blue Bucket Upper Rim Collar (x=2..13, y=4..6)
    c.put(2, 4, R["blue"][1])
    c.put(2, 5, R["blue"][3])
    c.hspan(3, 12, 5, R["blue"][5])
    c.hspan(4, 11, 6, R["blue"][1])      # sharp undercut below upper bucket rim!
    c.put(13, 4, R["blue"][0])
    c.put(13, 5, R["blue"][2])

    # Neat Wire Bail Handle Ear resting along left side of bucket (x=1..2, y=6..9)
    c.vspan(1, 6, 8, R["steel"][4])
    c.put(2, 9, R["steel"][5])

    # Billowing White Soap Suds Foam Mound crowning the bucket mouth (y=1..4)
    c.hspan(5, 10, 0, R["coolwhite"][2])
    c.hspan(5, 10, 1, R["white"][6])
    c.put(4, 1, R["coolwhite"][2])
    c.put(11, 1, R["coolwhite"][2])
    c.hspan(3, 12, 2, R["white"][6])
    c.put(2, 2, R["coolwhite"][2])
    c.put(13, 2, R["coolwhite"][2])
    c.hspan(3, 12, 3, R["white"][5])
    c.hspan(4, 11, 4, R["coolwhite"][4])
    c.hspan(5, 9, 4, R["white"][6])
    # Iridescent cyan soap-bubble glints in the foam
    c.put(5, 2, R["glass"][6])
    c.put(9, 2, R["glass"][5])
    c.put(11, 3, R["coolwhite"][3])

    # 3) Foreground Center: Folded Stack of Plush Microfiber Towels (x=13..20, y=9..14)
    c.rect(13, 9, 20, 14, R["teal"][0])
    # Bottom Cyan Towel
    c.hspan(14, 19, 12, R["teal"][5])
    c.hspan(14, 19, 13, R["teal"][3])
    # Top Golden-Yellow Microfiber Towel (3/4 top surface y=9..10 + folded front edge y=11)
    c.hspan(14, 19, 8, R["yellow"][1])
    c.rect(14, 9, 19, 10, R["yellow"][5])
    c.hspan(14, 19, 11, R["yellow"][4])
    c.put(15, 11, R["orange"][3])

    # 4) Foreground Right: Crimson Barrel Wheel Brush resting forward (x=21..30, y=10..14)
    c.rect(21, 10, 26, 14, R["red"][0])
    c.hspan(22, 25, 11, R["red"][5])
    c.hspan(21, 26, 12, R["red"][4])
    c.hspan(22, 25, 13, R["red"][2])
    # Ergonomic black handle on right (x=27..30, y=11..13)
    c.rect(27, 11, 30, 13, R["kuro"][0])
    c.hspan(27, 29, 12, R["kuro"][3])

    return c.save("mo2k-c19-wash-bucket-kit")


# ==============================================================================
# 8. mo2k-c19-lpg-dispenser-kr (2x3 = 32x48, Form-Class A)
# Distinctive cobalt-blue and white Korean LPG autogas station dispenser unit
# with heavy brass coupler nozzle, digital readout, and yellow safety bollards.
# ==============================================================================
def gen_lpg_dispenser_kr() -> Path:
    c = Canvas(2, 3)  # 32x48

    # Grounded drop shadow
    c.ground_shadow(3, 44, 29, 46, core_pad=3)

    # Concrete Island Mounting Pad (x=2..29, y=40..44) — clear 3/4 slab
    c.rect(2, 40, 29, 44, R["concrete"][0])
    c.rect(3, 40, 28, 41, R["concrete"][5])
    c.hspan(3, 28, 42, R["concrete"][6])
    c.hspan(3, 28, 43, R["concrete"][3])

    # Main Korean LPG Autogas Dispenser Cabinet (x=7..24, y=4..41)
    c.box34(
        7,
        4,
        24,
        41,
        top_h=6,
        out_col=R["navy"][0],
        top_fill=R["blue"][4],
        top_hi=R["blue"][5],
        lip_col=R["glass"][6],
        eave_col=R["navy"][1],
        front_fill=R["coolwhite"][5],
        front_lt=R["white"][6],
        front_dk=R["coolwhite"][2],
    )
    c.rect(14, 5, 17, 7, R["steel"][3])
    c.hspan(14, 16, 5, R["steel"][6])

    # Cobalt-Blue Upper Fascia Band (x=8..23, y=11..16) with Crisp White "LPG" Pixel Letters
    c.rect(8, 11, 23, 16, R["blue"][3])
    c.vspan(8, 11, 16, R["blue"][4])
    c.hspan(8, 23, 16, R["navy"][1])

    # 'L'
    c.vspan(10, 12, 15, R["white"][6])
    c.hspan(10, 12, 15, R["white"][6])
    # 'P'
    c.vspan(14, 12, 15, R["white"][6])
    c.hspan(14, 16, 12, R["white"][6])
    c.hspan(14, 16, 14, R["white"][6])
    c.put(16, 13, R["white"][6])
    # 'G'
    c.hspan(18, 21, 12, R["white"][6])
    c.vspan(18, 12, 15, R["white"][6])
    c.hspan(18, 21, 15, R["white"][6])
    c.vspan(21, 14, 15, R["white"][6])
    c.put(20, 14, R["white"][6])

    # Recessed Dark Digital Meter & Circular Analog Pressure-Gauge Window (x=9..22, y=18..25)
    c.rect(9, 18, 22, 25, R["kuro"][0])
    c.frame(9, 18, 22, 25, R["coolwhite"][2])
    c.rect(10, 19, 21, 24, R["ink"][0])
    c.hspan(11, 16, 20, R["green"][5])
    c.put(13, 20, R["ink"][0])
    c.hspan(11, 16, 22, R["yellow"][5])
    c.put(14, 22, R["ink"][0])
    c.hspan(12, 16, 23, R["yellow"][4])
    # Circular LPG Pressure Manometer Dial
    c.rect(18, 20, 20, 22, R["white"][6])
    c.put(19, 21, R["red"][4])
    c.put(20, 20, R["red"][3])

    c.put(10, 27, R["red"][4])
    c.put(11, 27, R["yellow"][4])
    c.hspan(13, 21, 27, R["blue"][4])

    # Center Heavy Stainless Coupler Holster Boot + Chunky Brass Korean LPG Coupler Gun (x=11..19, y=28..35)
    c.rect(11, 28, 19, 35, R["steel"][1])
    c.rect(12, 29, 18, 34, R["kuro"][0])
    c.rect(13, 30, 16, 33, R["yellow"][4])
    c.hspan(13, 15, 30, R["yellow"][5])
    c.put(14, 29, R["steel"][5])
    c.put(16, 32, R["orange"][3])
    c.line(16, 30, 18, 33, R["red"][4])

    # Lower Cobalt-Blue Skirt Panel (x=8..23, y=36..40)
    c.rect(8, 36, 23, 40, R["blue"][3])
    c.hspan(8, 23, 36, R["blue"][4])
    c.vspan(8, 36, 40, R["blue"][4])
    c.vspan(23, 36, 40, R["blue"][2])

    # High-Pressure Black LPG Hose with Yellow Breakaway Valve looping cleanly on right flank (x=25..26, y=17..28)
    c.put(24, 17, R["steel"][4])
    c.rect(25, 18, 26, 19, R["yellow"][4])
    c.put(25, 18, R["yellow"][5])
    c.vspan(25, 20, 28, R["kuro"][1])
    c.vspan(26, 20, 28, R["kuro"][0])
    c.hspan(17, 23, 35, R["kuro"][0])
    c.put(16, 34, R["kuro"][1])

    # Foreground Twin Yellow Steel Safety U-Bollards with Crisp Dark Contour (Left x=1..6, Right x=25..30)
    for bx in (1, 25):
        # Dark outline around U-bollard arch & legs
        c.rect(bx, 29, bx + 5, 41, R["yellow"][0])
        c.hspan(bx + 1, bx + 4, 28, R["yellow"][0])
        # Restore background inside hollow center of U-bollard (x=bx+2..bx+3, y=31..40)
        for hy in range(31, 41):
            bg = (0, 0, 0, 0) if hy < 40 else R["concrete"][5]
            c.put(bx + 2, hy, bg)
            c.put(bx + 3, hy, bg)
        # Bright safety-yellow pipe arch & vertical legs
        c.hspan(bx + 1, bx + 4, 29, R["yellow"][5])
        c.hspan(bx + 1, bx + 4, 30, R["yellow"][4])
        c.vspan(bx + 1, 30, 40, R["yellow"][4])
        c.vspan(bx + 4, 30, 40, R["yellow"][3])
        # Black reflective hazard bands
        for sy in (33, 37):
            c.put(bx + 1, sy, R["kuro"][1])
            c.put(bx + 4, sy, R["kuro"][1])
        # Steel base bolt plates
        c.put(bx + 1, 41, R["steel"][3])
        c.put(bx + 4, 41, R["steel"][3])

    return c.save("mo2k-c19-lpg-dispenser-kr")


# ==============================================================================
# 9. mo2k-c19-tire-shine-vend (2x3 = 32x48, Form-Class A)
# Crisp blue-and-yellow car-wash vending kiosk stocked with blue windshield
# washer-fluid jugs, drying towels, and air fresheners behind glass.
# ==============================================================================
def gen_tire_shine_vend() -> Path:
    c = Canvas(2, 3)  # 32x48

    # Grounded drop shadow
    c.ground_shadow(5, 44, 28, 46, core_pad=3)

    # Sturdy Leveling Legs (y=43..44)
    c.rect(5, 43, 7, 44, R["kuro"][1])
    c.rect(24, 43, 26, 44, R["kuro"][1])

    # Main Royal-Blue & Bright-Yellow Car-Care Vending Kiosk (x=4..27, y=3..43)
    c.box34(
        4,
        3,
        27,
        43,
        top_h=6,
        out_col=R["navy"][0],
        top_fill=R["blue"][4],
        top_hi=R["blue"][5],
        lip_col=R["yellow"][5],
        eave_col=R["blue"][1],
        front_fill=R["blue"][3],
        front_lt=R["blue"][4],
        front_dk=R["blue"][2],
    )
    c.hspan(6, 25, 6, R["blue"][3])
    c.hspan(6, 25, 7, R["blue"][5])

    # Bright Yellow & Blue Car-Wash Supplies Header Marquee (x=6..25, y=11..14)
    c.rect(6, 11, 25, 14, R["yellow"][4])
    c.hspan(6, 25, 11, R["yellow"][5])
    c.rect(8, 12, 18, 13, R["blue"][3])
    for lx in (9, 11, 14, 16):
        c.put(lx, 12, R["white"][6])
        c.put(lx, 13, R["glass"][6])
    c.put(21, 12, R["white"][6])
    c.put(22, 12, R["blue"][4])
    c.put(22, 13, R["white"][6])

    # Left Illuminated Glass Merchandise Showcase Window (x=6..20, y=15..34)
    c.rect(6, 15, 20, 34, R["kuro"][1])
    c.rect(7, 16, 19, 33, R["glass"][1])
    c.hspan(7, 19, 16, R["glass"][5])

    # SHELF 1 (y=17..20): Rolled Microfiber Drying Towels (Yellow, Pink, Cyan) + Pine-Tree Air Fresheners
    c.rect(8, 17, 9, 20, R["yellow"][4])
    c.put(8, 17, R["yellow"][5])
    c.rect(11, 17, 12, 20, R["pink"][4])
    c.put(11, 17, R["pink"][5])
    c.rect(14, 17, 15, 20, R["teal"][4])
    c.put(14, 17, R["teal"][5])
    # Pine-tree air fresheners
    c.put(17, 17, R["green"][5])
    c.hspan(17, 18, 18, R["green"][4])
    c.hspan(17, 18, 19, R["green"][3])
    c.put(17, 20, R["yellow"][4])
    c.hspan(7, 19, 21, R["steel"][5])

    # SHELF 2 (y=22..26): Tire-Shine Aerosol Cans (Black+Orange Caps) & Wax Sponges
    for cx in (8, 11, 14):
        c.put(cx, 22, R["orange"][5])
        c.vspan(cx, 23, 26, R["kuro"][3])
        c.put(cx, 24, R["yellow"][4])
    c.rect(16, 23, 18, 24, R["yellow"][5])
    c.rect(16, 25, 18, 26, R["orange"][4])
    c.hspan(7, 19, 27, R["steel"][5])

    # SHELF 3 (y=28..33): Three Translucent Cyan-Blue 1.8L Windshield Washer-Fluid Jugs
    for jx in (8, 12, 16):
        c.put(jx + 1, 28, R["blue"][4])
        c.rect(jx, 29, jx + 2, 33, R["glass"][5])
        c.vspan(jx, 29, 33, R["glass"][6])
        c.vspan(jx + 2, 29, 33, R["blue"][4])
        c.hspan(jx, jx + 1, 31, R["white"][6])

    # Unobtrusive corner glass sheen glints on empty glass spaces
    c.put(7, 18, R["white"][6])
    c.put(7, 17, R["glass"][6])
    c.put(19, 29, R["glass"][6])
    c.put(19, 28, R["white"][6])

    # Right Vending Control Column (x=21..25, y=15..34)
    c.rect(21, 15, 25, 34, R["yellow"][4])
    c.rect(22, 16, 25, 33, R["blue"][2])
    c.rect(22, 17, 24, 18, R["ink"][0])
    c.hspan(22, 23, 17, R["red"][4])
    c.rect(22, 20, 24, 22, R["teal"][4])
    c.put(22, 20, R["white"][6])
    c.hspan(22, 24, 24, R["ink"][0])
    c.hspan(22, 24, 25, R["green"][5])
    for by in (27, 29):
        c.put(22, by, R["white"][6])
        c.put(24, by, R["white"][5])
    c.rect(22, 31, 24, 32, R["steel"][3])

    # Lower Yellow-Trimmed Delivery Push-Flap Bin (x=6..20, y=36..41)
    c.rect(6, 36, 20, 41, R["kuro"][0])
    c.hspan(6, 20, 36, R["yellow"][5])
    c.rect(7, 37, 19, 40, R["kuro"][2])
    c.hspan(9, 17, 38, R["steel"][4])

    return c.save("mo2k-c19-tire-shine-vend")


# ==============================================================================
# 10. mo2k-c19-gas-window-sqg (1x2 = 16x32, Form-Class A)
# Compact black gas-station island windshield-washer squeegee bucket combined
# with a paper-towel dispenser and waste slot.
# ==============================================================================
def gen_gas_window_sqg() -> Path:
    c = Canvas(1, 2)  # 16x32

    # Grounded drop shadow
    c.ground_shadow(3, 29, 14, 30, core_pad=2)

    # Molded Charcoal-Black Island Service Valet Column (x=4..13, y=3..29)
    # Strict Class A: 5px deep 3/4 molded top lid (y=4..7), crisp front rim (y=8), eave shadow (y=9)
    c.box34(
        4,
        3,
        13,
        29,
        top_h=5,
        out_col=R["kuro"][0],
        top_fill=R["kuro"][4],
        top_hi=R["kuro"][6],
        lip_col=R["kuro"][5],
        eave_col=R["kuro"][1],
        front_fill=R["kuro"][3],
        front_lt=R["kuro"][4],
        front_dk=R["kuro"][1],
    )
    c.hspan(6, 11, 5, R["kuro"][5])
    c.hspan(6, 11, 6, R["kuro"][3])

    # Upper Hooded Paper-Towel Dispenser Visor (x=6..12, y=10..14)
    c.rect(6, 10, 11, 12, R["kuro"][2])
    c.hspan(6, 11, 10, R["kuro"][5])
    c.hspan(6, 11, 12, R["ink"][0])
    # Crisp Blue-White Folded Paper Towel Sheet hanging ready to pull (x=7..10, y=12..14)
    c.hspan(7, 10, 12, R["coolwhite"][4])
    c.hspan(7, 10, 13, R["white"][6])
    c.hspan(7, 9, 14, R["glass"][6])

    # Divider Belt Moulding at y=15..16
    c.hspan(5, 12, 15, R["kuro"][1])
    c.hspan(5, 11, 16, R["kuro"][4])

    # RIGHT HALF (x=8..12, y=17..27): Waste Disposal Slot & Fluted Trash Bin Body
    c.rect(8, 17, 11, 20, R["ink"][0])
    c.hspan(8, 11, 17, R["kuro"][5])
    c.put(9, 22, R["white"][6])
    c.put(10, 22, R["coolwhite"][4])
    c.put(9, 23, R["coolwhite"][3])
    for rx in (8, 10, 12):
        c.vspan(rx, 24, 27, R["kuro"][2])

    # LEFT SIDE HOLSTER (x=1..7, y=5..26): Side-Mounted Blue Squeegee Bucket + Crisp T-Bar Squeegee!
    c.rect(1, 15, 7, 25, R["kuro"][0])
    c.rect(2, 17, 6, 24, R["kuro"][3])
    c.vspan(2, 17, 24, R["kuro"][4])
    c.vspan(6, 17, 24, R["kuro"][2])
    # 3/4 Open Top Rim filled with Sparkling Cyan Windshield Washer Fluid (y=15..17)
    c.hspan(2, 6, 15, R["kuro"][5])
    c.hspan(2, 6, 16, R["glass"][5])
    c.hspan(3, 5, 16, R["glass"][6])
    c.hspan(2, 6, 17, R["kuro"][5])

    # Slim Aluminum Squeegee Handle Shaft rising out of the cyan water bucket (x=3..4, y=9..15)
    c.vspan(3, 9, 15, R["kuro"][0])
    c.vspan(4, 9, 15, R["steel"][6])
    # Crisp Outlined T-Bar Windshield Squeegee Head at top (x=1..6, y=5..8)
    c.rect(1, 5, 6, 8, R["kuro"][0])
    c.hspan(2, 5, 6, R["red"][4])     # red squeegee bar
    c.put(2, 6, R["red"][5])
    c.hspan(2, 5, 7, R["white"][6])   # white nylon bug-scrub sponge mesh

    # Weighted Flared Base Skirt at y=28..29 (x=3..13)
    c.rect(3, 28, 13, 29, R["kuro"][0])
    c.hspan(4, 12, 28, R["kuro"][4])
    c.put(4, 28, R["kuro"][5])

    return c.save("mo2k-c19-gas-window-sqg")


# ==============================================================================
# Batch Registry & 4x Labeled QA Contact Sheet
# ==============================================================================
ITEMS = [
    ("mo2k-c19-gas-island-twin", "4x3 Class A | Twin Self-Gas Island", gen_gas_island_twin),
    ("mo2k-c19-gas-price-pylon", "2x4 Class B | LED Fuel Price Pylon", gen_gas_price_pylon),
    ("mo2k-c19-self-wash-bay", "2x3 Class A | Self-Wash Coin Kiosk", gen_self_wash_bay),
    ("mo2k-c19-carwash-vac-stn", "2x3 Class A | Vacuum & Air-Gun Stn", gen_carwash_vac_stn),
    ("mo2k-c19-ev-hub-canopy", "4x3 Class A | 350kW EV Hub Island", gen_ev_hub_canopy),
    ("mo2k-c19-mat-washer-mach", "2x2 Class A | Auto Mat Roller Washer", gen_mat_washer_mach),
    ("mo2k-c19-wash-bucket-kit", "2x1 Class C | Detailing Bucket Kit", gen_wash_bucket_kit),
    ("mo2k-c19-lpg-dispenser-kr", "2x3 Class A | Korean LPG Dispenser", gen_lpg_dispenser_kr),
    ("mo2k-c19-tire-shine-vend", "2x3 Class A | Car-Care Vending Kiosk", gen_tire_shine_vend),
    ("mo2k-c19-gas-window-sqg", "1x2 Class A | Island Squeegee Valet", gen_gas_window_sqg),
]


def build_preview_4x(saved: list[tuple[str, str, Path]]) -> Path:
    cols = 2
    rows = (len(saved) + cols - 1) // cols
    cell_w, cell_h = 324, 332
    pad = 16
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 15),
        "Modern Objects 2000 - c19_b08 (Gas Station, Self-Wash & EV Hub 10-Pack | 4x QA, fable-city)",
        fill=(252, 250, 244, 255),
        font=font,
    )

    for idx, (item_id, subtitle, path) in enumerate(saved):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 12
        cy1 = cy0 + cell_h - 12

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(42, 40, 56, 255), outline=(87, 90, 108, 255), width=1)

        spr = Image.open(path).convert("RGBA")
        up = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)

        avail_h = (cy1 - 44) - (cy0 + 10)
        sx = cx0 + (cell_w - 12 - up.width) // 2
        sy = cy0 + 10 + max(0, (avail_h - up.height) // 2)

        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (58, 56, 72, 255) if ((bx // 8 + by // 8) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle(
                    [sx + bx, sy + by, min(sx + up.width - 1, sx + bx + 7), min(sy + up.height - 1, sy + by + 7)],
                    fill=chk,
                )

        for gx in range(64, up.width, 64):
            draw.line([(sx + gx, sy), (sx + gx, sy + up.height - 1)], fill=(72, 70, 88, 255), width=1)
        for gy in range(64, up.height, 64):
            draw.line([(sx, sy + gy), (sx + up.width - 1, sy + gy)], fill=(72, 70, 88, 255), width=1)

        sheet.alpha_composite(up, (sx, sy))
        bbox = spr.getbbox()
        bw = (bbox[2] - bbox[0]) if bbox else 0
        bh = (bbox[3] - bbox[1]) if bbox else 0
        draw.text((cx0 + 10, cy1 - 34), f"{idx + 1}. {item_id}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx0 + 10, cy1 - 18),
            f"{subtitle} | {spr.width}x{spr.height}px (bbox {bw}x{bh})",
            fill=(168, 174, 176, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    saved: list[tuple[str, str, Path]] = []
    for item_id, subtitle, fn in ITEMS:
        out = fn()
        saved.append((item_id, subtitle, out))
        print(f"Generated {out.relative_to(REPO_ROOT)}")
    prev = build_preview_4x(saved)
    print(f"Generated {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
