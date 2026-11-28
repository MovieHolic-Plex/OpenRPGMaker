#!/usr/bin/env python3
"""OGv2 Phase 2 (W02): Korean rooftop props (16px tall) + market gate & underpass."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def glyph(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> None:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.set(ox + dx + 1, oy + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.set(ox + dx, oy + dy, fg)


def build_roof_garden(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """mc-roof-kr-garden.png (32x16): 3/4 timber planter + styrofoam box + crops + blue watering can."""
    c = Canvas(32, 16)
    wood, cedar, soil = R["wood"], R["cedar"], R["soil"]
    fol, grn, red = R["foliage"], R["green"], R["red"]
    wht, cw, blu, ink = R["white"], R["coolwhite"], R["blue"], R["ink"]

    # --- Left 3/4 timber planter box (x=1..16, y=5..15) ---
    c.box_outline(1, 5, 16, 15, wood[0])
    # 3/4 top wooden rim + dark moist soil bed
    c.hline(2, 15, 5, cedar[5])
    c.hline(2, 15, 8, cedar[6])
    c.vline(2, 5, 8, cedar[4])
    c.vline(15, 5, 8, cedar[3])
    c.rect(3, 6, 14, 7, soil[1])
    for sx, sy, sc in [(4, 6, soil[2]), (7, 7, soil[0]), (10, 6, soil[2]), (13, 7, soil[0])]:
        c.set(sx, sy, sc)
    # Front timber planks + corner posts
    c.rect(2, 9, 15, 11, cedar[4])
    c.hline(2, 15, 11, wood[2])
    c.rect(2, 12, 15, 14, cedar[3])
    c.hline(3, 14, 9, cedar[5])
    c.vline(2, 9, 14, wood[4])
    c.vline(15, 9, 14, wood[3])
    c.set(3, 10, wood[1])
    c.set(14, 10, wood[1])
    c.set(3, 13, wood[1])
    c.set(14, 13, wood[1])

    # Lush chili/tomato bush (left half of timber box, x=2..9, y=0..7)
    c.vline(5, 1, 6, cedar[5])  # wooden plant stake
    bush_pts = [
        (4, 1, fol[2]), (5, 0, fol[1]), (6, 1, fol[2]),
        (3, 2, fol[2]), (4, 2, fol[5]), (5, 2, fol[4]), (6, 2, fol[5]), (7, 2, fol[1]),
        (2, 3, fol[1]), (3, 3, fol[4]), (4, 3, fol[6]), (5, 3, fol[4]), (6, 3, fol[3]), (7, 3, fol[4]), (8, 3, fol[1]),
        (2, 4, fol[2]), (3, 4, fol[3]), (4, 4, fol[5]), (5, 4, fol[3]), (6, 4, fol[5]), (7, 4, fol[2]), (8, 4, fol[2]),
        (3, 5, fol[2]), (4, 5, fol[4]), (5, 5, fol[2]), (6, 5, fol[4]), (7, 5, fol[3]),
        (4, 6, fol[3]), (6, 6, fol[2]),
    ]
    for bx, by, bc in bush_pts:
        c.set(bx, by, bc)
    # Ripe red chilies / cherry tomatoes
    c.set(3, 4, red[4])
    c.set(3, 5, red[3])
    c.set(6, 3, red[4])
    c.set(7, 4, red[5])
    c.set(7, 5, red[3])

    # Curly lettuce heads (right half of timber box, x=9..15, y=2..7)
    lettuce_pts = [
        (10, 2, fol[2]), (11, 2, fol[5]), (12, 2, fol[2]), (13, 2, fol[4]),
        (9, 3, fol[2]), (10, 3, fol[6]), (11, 3, fol[4]), (12, 3, fol[6]), (13, 3, fol[5]), (14, 3, fol[1]),
        (9, 4, fol[3]), (10, 4, fol[5]), (11, 4, grn[4]), (12, 4, fol[4]), (13, 4, grn[5]), (14, 4, fol[3]),
        (10, 5, fol[2]), (11, 5, fol[5]), (12, 5, fol[3]), (13, 5, fol[4]), (14, 5, fol[2]),
        (11, 6, fol[3]), (13, 6, fol[2]),
    ]
    for lx, ly, lc in lettuce_pts:
        c.set(lx, ly, lc)

    # --- Right-center white Korean styrofoam planter box (x=17..25, y=6..15) ---
    c.box_outline(17, 6, 25, 15, cw[0])
    c.hline(17, 25, 15, ink[1])
    # 3/4 thick molded styrofoam top rim + dark soil
    c.hline(18, 24, 6, wht[6])
    c.hline(18, 24, 9, wht[6])
    c.vline(18, 6, 9, wht[5])
    c.vline(24, 6, 9, wht[4])
    c.rect(19, 7, 23, 8, soil[1])
    c.set(20, 7, soil[2])
    c.set(22, 8, soil[0])
    # Molded front body with vertical ribs & blue packing-tape band
    c.rect(18, 10, 24, 14, wht[5])
    c.hline(18, 24, 14, cw[3])
    c.vline(19, 10, 13, wht[6])
    c.vline(21, 10, 13, cw[3])
    c.vline(23, 10, 13, cw[3])
    c.hline(18, 24, 11, blu[4])  # classic parcel tape wrap on rooftop styrofoam box
    c.set(19, 11, blu[5])

    # Upright green scallion / leafy shoots in styrofoam box (x=18..24, y=2..7)
    shoots = [
        (19, 3, grn[2]), (19, 4, grn[4]), (19, 5, grn[3]), (19, 6, fol[3]),
        (20, 2, grn[3]), (20, 3, grn[5]), (20, 4, grn[4]), (20, 5, fol[5]), (20, 6, fol[4]),
        (21, 4, fol[4]), (21, 5, grn[5]), (21, 6, fol[3]), (21, 7, fol[2]),
        (22, 2, fol[2]), (22, 3, grn[4]), (22, 4, grn[5]), (22, 5, grn[3]), (22, 6, fol[4]),
        (23, 4, fol[3]), (23, 5, fol[5]), (23, 6, grn[3]),
    ]
    for sx, sy, sc in shoots:
        c.set(sx, sy, sc)

    # --- Far-right tiny blue plastic watering can (x=25..31, y=7..15) ---
    # Arched handle
    c.hline(28, 30, 7, blu[1])
    c.set(29, 7, blu[4])
    c.set(27, 8, blu[2])
    c.set(30, 8, blu[1])
    # Tank body (x=27..30, y=9..14) + bottom outline y=15
    c.box_outline(27, 9, 31, 15, blu[0])
    c.rect(28, 9, 30, 10, blu[5])   # 3/4 top cap + fill hole
    c.set(29, 9, blu[1])            # dark fill opening
    c.rect(28, 11, 30, 14, blu[3])
    c.vline(28, 11, 14, blu[4])     # highlight on cylindrical tank
    # Angled spout + sprinkler rose (x=25..27, y=9..12)
    c.set(25, 9, blu[5])
    c.set(25, 10, blu[3])
    c.set(26, 10, blu[4])
    c.set(26, 11, blu[2])
    c.set(27, 12, blu[3])

    return c.im


def _draw_onggi(
    c: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    half_w: int,
    R: dict[str, list[tuple[int, int, int, int]]],
    band: bool = False,
) -> None:
    dw, cha, crm, wht = R["darkwood"], R["cha"], R["cream"], R["white"]
    # Lid knob
    c.hline(cx - 1, cx, y_top, cha[5])
    c.set(cx - 1, y_top, cha[7])
    # 3/4 lid top & overhanging rim (y_top+1 .. y_top+3)
    c.hline(cx - half_w + 1, cx + half_w - 1, y_top + 1, dw[1])
    c.hline(cx - half_w + 2, cx + half_w - 2, y_top + 1, cha[5])
    c.hline(cx - half_w, cx + half_w, y_top + 2, dw[0])
    c.hline(cx - half_w + 1, cx + half_w - 1, y_top + 2, cha[4])
    c.hline(cx - half_w + 2, cx, y_top + 2, cha[6])
    # Lid lip / breathable cloth trim
    c.hline(cx - half_w + 1, cx + half_w - 1, y_top + 3, crm[4] if band else cha[5])
    c.set(cx - half_w + 1, y_top + 3, dw[0])
    c.set(cx + half_w - 1, y_top + 3, dw[0])

    # Plump glazed ceramic belly (y_top+4 .. y_bot)
    for y in range(y_top + 4, y_bot + 1):
        rel = (y - (y_top + 4)) / max(1, (y_bot - (y_top + 4)))
        hw = half_w if rel < 0.65 else max(2, half_w - 1)
        x0, x1 = cx - hw, cx + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y_bot:
                col = dw[0]
            elif x == x0 + 1:
                col = cha[3]
            elif x in (x0 + 2, x0 + 3) and rel < 0.55:
                col = cha[6]
            elif x < cx:
                col = cha[3]
            elif x == cx:
                col = cha[2]
            else:
                col = dw[2] if x < x1 - 1 else dw[1]
            c.set(x, y, col)
    # Specular glaze highlight + traditional ochre wavy band
    c.set(cx - half_w + 2, y_top + 5, wht[5])
    c.set(cx - half_w + 2, y_top + 6, cha[7])
    if band and y_top + 6 < y_bot:
        for bx in range(cx - half_w + 2, cx + half_w - 1):
            c.set(bx, y_top + 6 + (bx % 2), cha[5])
        c.set(cx - half_w + 2, y_top + 5, wht[5])


def build_roof_jangdok(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """mc-roof-kr-jangdok.png (32x16): 3/4 stone platform + 3 glossy dark-brown onggi jars."""
    c = Canvas(32, 16)
    stn, ink = R["stone"], R["ink"]

    # --- 3/4 Stone Slab Platform (장독대, x=1..30, y=7..15) ---
    # Top receding plane (x=2..29, y=7..11)
    c.hline(3, 28, 7, stn[1])
    c.rect(2, 8, 29, 11, stn[5])
    c.hline(2, 29, 8, stn[6])
    c.vline(2, 8, 11, stn[2])
    c.vline(29, 8, 11, stn[1])
    # Subtle flagstone slab joints on top surface
    c.vline(10, 8, 11, stn[4])
    c.vline(21, 8, 11, stn[4])
    c.hline(4, 9, 10, stn[4])
    c.hline(22, 27, 9, stn[4])

    # Front chiseled granite riser (x=1..30, y=12..15)
    c.box_outline(1, 12, 30, 15, ink[0])
    c.hline(2, 29, 12, stn[6])  # bright 3/4 front bevel lip
    c.rect(2, 13, 29, 14, stn[3])
    for sx in (8, 16, 23):
        c.vline(sx, 12, 14, stn[1])
        c.vline(sx + 1, 13, 14, stn[4])
    c.hline(2, 29, 14, stn[2])

    # Cast shadows of jars on stone deck
    c.hline(3, 11, 11, stn[2])
    c.hline(12, 21, 11, stn[2])
    c.hline(22, 28, 11, stn[2])

    # --- Three Glossy Onggi Jars (varied heights, crisp 3/4 lids & glaze speculars) ---
    _draw_onggi(c, cx=7, y_top=2, y_bot=11, half_w=4, R=R, band=False)
    _draw_onggi(c, cx=16, y_top=0, y_bot=11, half_w=4, R=R, band=True)
    _draw_onggi(c, cx=25, y_top=3, y_bot=11, half_w=3, R=R, band=False)

    return c.im


def build_roof_laundry(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """mc-roof-kr-laundry-line.png (48x16): 3/4 folding stainless steel laundry rack + shirts & towels."""
    c = Canvas(48, 16)
    stl, wht, cw = R["steel"], R["white"], R["coolwhite"]
    blu, pnk, red = R["blue"], R["pink"], R["red"]

    # --- Stainless steel X-legs & stabilizer base (drawn behind hanging clothes) ---
    # Floor stabilizer feet (y=14..15)
    c.hline(10, 16, 15, stl[0])
    c.hline(11, 15, 14, stl[4])
    c.hline(31, 37, 15, stl[0])
    c.hline(32, 36, 14, stl[4])
    c.hline(15, 32, 14, stl[3])  # lower cross tie bar
    # Left & right X-folding diagonal tubular legs (y=7..14)
    for i in range(8):
        c.set(11 + i, 7 + i, stl[4])
        c.set(12 + i, 7 + i, stl[1])
        c.set(18 - i, 7 + i, stl[5])
        c.set(29 + i, 7 + i, stl[4])
        c.set(30 + i, 7 + i, stl[1])
        c.set(36 - i, 7 + i, stl[5])

    # --- 3/4 Folding Top Rack Frame & Parallel Drying Bars ---
    # Center horizontal bed (x=11..36, y=3..7) showing 3/4 depth
    c.hline(11, 36, 3, stl[5])
    c.hline(11, 36, 5, stl[4])
    c.hline(11, 36, 7, stl[6])
    c.vline(11, 3, 7, stl[2])
    c.vline(36, 3, 7, stl[2])
    # Angled left wing (x=2..11, y=1..7)
    for dx in range(10):
        wy = 2 + (dx // 3)
        c.set(2 + dx, wy, stl[6])
        c.set(2 + dx, wy + 3, stl[5])
    c.vline(2, 2, 5, blu[3])   # blue plastic corner guard on left wing
    c.vline(11, 3, 7, blu[3])  # blue hinge joint
    # Angled right wing (x=36..45, y=1..7)
    for dx in range(10):
        wy = 5 - (dx // 3)
        c.set(36 + dx, wy, stl[6])
        c.set(36 + dx, wy + 3, stl[5])
    c.vline(36, 3, 7, blu[3])  # blue hinge joint
    c.vline(45, 2, 5, blu[3])  # blue plastic corner guard on right wing

    # Wing diagonal support struts
    for i in range(5):
        c.set(6 + i, 6 + i, stl[3])
        c.set(41 - i, 6 + i, stl[3])

    # --- Draped Crisp Laundry (showing 3/4 top fold over bar + hanging front) ---
    # 1) Left wing small pink hand towel (x=4..9, y=3..11)
    c.box_outline(4, 3, 9, 11, pnk[1])
    c.rect(5, 3, 8, 5, pnk[5])   # 3/4 top fold
    c.rect(5, 6, 8, 10, pnk[3])  # hanging front
    c.vline(5, 6, 10, pnk[4])
    c.set(6, 2, red[4])          # clothespin

    # 2) Center-left crisp white shirt (x=12..19, y=3..13)
    c.box_outline(12, 3, 19, 13, cw[0])
    c.rect(13, 3, 18, 5, wht[6])   # sunlit top fold over rack
    c.set(15, 4, cw[2])            # collar neck opening
    c.set(16, 4, cw[2])
    c.rect(13, 6, 18, 12, wht[5])  # shirt body
    c.vline(13, 6, 12, wht[6])
    c.vline(18, 6, 12, cw[3])
    c.hline(13, 18, 12, cw[3])
    # Short sleeves on sides
    c.rect(11, 5, 12, 8, wht[5])
    c.vline(11, 5, 8, cw[0])
    c.rect(19, 5, 20, 8, cw[4])
    c.vline(20, 5, 8, cw[0])
    c.set(14, 2, blu[4])
    c.set(17, 2, blu[4])

    # 3) Center sky-blue bath towel (x=21..27, y=3..13)
    c.box_outline(21, 3, 27, 13, blu[1])
    c.rect(22, 3, 26, 5, blu[5])   # 3/4 top fold
    c.rect(22, 6, 26, 12, blu[4])  # hanging front
    c.vline(26, 6, 12, blu[3])
    c.hline(22, 26, 11, wht[5])    # woven white towel stripe near hem
    c.set(24, 2, red[4])

    # 4) Center-right soft pink towel (x=29..35, y=3..12)
    c.box_outline(29, 3, 35, 12, pnk[1])
    c.rect(30, 3, 34, 5, pnk[5])   # 3/4 top fold
    c.rect(30, 6, 34, 11, pnk[4])  # hanging front
    c.vline(34, 6, 11, pnk[2])
    c.hline(30, 34, 10, wht[5])    # woven stripe
    c.set(32, 2, blu[4])

    # 5) Right wing crisp white towel (x=38..43, y=3..11)
    c.box_outline(38, 3, 43, 11, cw[0])
    c.rect(39, 3, 42, 5, wht[6])
    c.rect(39, 6, 42, 10, cw[4])
    c.vline(39, 6, 10, wht[5])
    c.set(40, 2, red[4])

    return c.im


def build_roof_solar(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """mc-roof-kr-solar-rack.png (32x16): 3/4 tilted rooftop solar PV rack + concrete ballast."""
    c = Canvas(32, 16)
    stl, nav, blu, gls, con, ink = R["steel"], R["navy"], R["blue"], R["glass"], R["concrete"], R["ink"]

    # --- Concrete ballast blocks & galvanized steel legs (y=11..15) ---
    for bx in (2, 14, 26):
        c.box_outline(bx, 13, bx + 3, 15, ink[0])
        c.hline(bx + 1, bx + 2, 13, con[5])
        c.hline(bx + 1, bx + 2, 14, con[3])
        c.vline(bx + 1, 11, 12, stl[4])
        c.vline(bx + 2, 11, 12, stl[2])
    # Horizontal under-rack steel cross-rail
    c.hline(4, 27, 12, stl[2])

    # --- Tilted 3/4 Dual Solar PV Panel Frame (x=1..30, y=0..11) ---
    # Back upper border (tilted slightly narrower x=2..29 at y=0..1 for 3/4 perspective!)
    c.hline(2, 29, 0, stl[0])
    c.hline(2, 29, 1, stl[6])
    # Main rectangular panel zone (x=1..30, y=2..10) + front 3/4 aluminum thickness lip (y=10..11)
    c.vline(1, 1, 11, stl[0])
    c.vline(30, 1, 11, stl[0])
    c.vline(2, 2, 9, stl[5])
    c.vline(29, 2, 9, stl[4])
    c.vline(15, 1, 10, stl[5])  # center aluminum module divider
    c.vline(16, 1, 10, stl[3])
    c.hline(2, 29, 10, stl[6])  # bright front top aluminum edge
    c.hline(2, 29, 11, stl[3])  # front aluminum chassis thickness
    c.hline(1, 30, 11, stl[1])
    for fx in range(2, 30):
        c.set(fx, 10, stl[6])

    # --- Dark Blue-Navy Photovoltaic Cell Arrays (left: x=3..14, right: x=17..28, y=2..9) ---
    for x0, x1 in ((3, 14), (17, 28)):
        for y in range(2, 10):
            for x in range(x0, x1 + 1):
                # Subtle diagonal sky sheen across glossy tempered solar glass
                d = (x - x0) + (y - 2)
                if d in (2, 3):
                    col = blu[3]
                elif d == 4:
                    col = blu[2]
                elif y < 5:
                    col = nav[2]
                elif y < 8:
                    col = nav[1]
                else:
                    col = nav[0]
                c.set(x, y, col)
        # Silver/sky-blue PV cell grid lines & busbars
        for gy in (4, 7):
            for x in range(x0, x1 + 1):
                c.set(x, gy, blu[3] if (x + gy) % 2 == 0 else nav[3])
        for gx in (x0 + 3, x0 + 8):
            for y in range(2, 10):
                c.set(gx, y, gls[5] if y in (3, 4) else blu[4])
        # Bright specular corner glint
        c.set(x0 + 1, 2, gls[6])
        c.set(x0 + 2, 2, blu[5])
        c.set(x0 + 1, 3, blu[5])

    return c.im


def build_market_gate(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """mc-prop-kr-market-gate.png (48x48): Traditional Korean market archway (전통시장).

    CRITICAL GEOMETRY:
    - Left pillar in tile (0,2): x=2..13, y=14..47
    - Right pillar in tile (2,2): x=34..45, y=14..47
    - Middle bottom tile (1,2): x=16..31, y=32..47 is 100% transparent (alpha=0)!
    """
    c = Canvas(48, 48)
    kaw, nav, yel, red, blu = R["kawara"], R["navy"], R["yellow"], R["red"], R["blue"]
    grn, stn, wood, crm, ink = R["green"], R["stone"], R["wood"], R["cream"], R["ink"]

    # --- 1) Left & Right Pillars (x=2..13 and x=34..45, y=14..47) ---
    for px0 in (2, 34):
        px1 = px0 + 11
        # Traditional vermilion-red pillar shaft (x=px0+1..px1-1, y=14..40)
        c.box_outline(px0 + 1, 14, px1 - 1, 41, ink[0])
        for y in range(15, 41):
            c.set(px0 + 2, y, red[2])
            c.set(px0 + 3, y, red[4])
            c.set(px0 + 4, y, red[5] if y % 4 != 0 else red[4])
            c.set(px0 + 5, y, red[3])
            c.set(px0 + 6, y, red[3])
            c.set(px0 + 7, y, red[2])
            c.set(px0 + 8, y, red[1])
            c.set(px0 + 9, y, red[0])
        # Gold/dancheong collar rings on pillar
        for ry in (25, 26, 39, 40):
            c.hline(px0 + 2, px1 - 2, ry, yel[4] if ry in (25, 39) else yel[2])
        c.hline(px0 + 2, px1 - 2, 27, grn[3])

        # Vertical cream/gold market emblem plaque on pillar front (y=29..37)
        c.box_outline(px0 + 4, 29, px0 + 7, 37, yel[2])
        c.rect(px0 + 5, 30, px0 + 6, 36, crm[5])
        for my in (31, 33, 35):
            c.set(px0 + 5, my, nav[2])
            c.set(px0 + 6, my, red[3])

        # Heavy 3/4 carved granite plinth base (주춧돌, x=px0..px1, y=41..47)
        c.box_outline(px0, 41, px1, 47, ink[0])
        c.hline(px0 + 1, px1 - 1, 41, stn[6])  # 3/4 top beveled granite ledge
        c.hline(px0 + 1, px1 - 1, 42, stn[5])
        c.rect(px0 + 1, 43, px1 - 1, 46, stn[3])
        c.vline(px0 + 1, 42, 46, stn[5])
        c.vline(px1 - 1, 42, 46, stn[2])
        c.vline(px0 + 6, 43, 46, stn[2])
        c.hline(px0 + 1, px1 - 1, 46, stn[2])

    # --- 2) Arched Traditional Giwa/Kawara Roof Trim (y=1..11, x=0..47) ---
    for x in range(0, 48):
        # Gentle arch crown higher at center (x=14..33), upturned eaves at x=0..3, 44..47
        if 14 <= x <= 33:
            top_y, bot_y = 1, 9
        elif 8 <= x <= 39:
            top_y, bot_y = 2, 10
        elif 3 <= x <= 44:
            top_y, bot_y = 3, 10
        else:
            top_y, bot_y = 2, 8  # upturned 처마 eave tips!

        c.set(x, top_y, kaw[0])
        c.set(x, top_y + 1, kaw[6] if x % 2 == 0 else kaw[5])  # ridgebeam (용마루)
        for y in range(top_y + 2, bot_y):
            # Vertical tile ribs in 3/4 top view
            rib = (x % 3 == 0)
            if y == top_y + 2:
                col = kaw[4] if rib else kaw[3]
            elif y < bot_y - 1:
                col = kaw[5] if rib else kaw[2]
            else:
                col = kaw[6] if rib else kaw[3]
            c.set(x, y, col)
        c.set(x, bot_y, kaw[0])
        # Warm dancheong under-eave beam (연목/단청)
        if 2 <= x <= 45:
            c.set(x, bot_y + 1, grn[3] if (x // 2) % 2 == 0 else red[3])

    # Ornamental roof ridge end-caps (망와)
    for rx in (4, 43):
        c.vline(rx, 1, 3, kaw[6])
        c.set(rx, 0, kaw[1])

    # --- 3) Ornate Gold & Royal-Navy Signbeam (x=3..44, y=10..24) ---
    c.box_outline(3, 10, 44, 24, ink[0])
    c.hline(4, 43, 10, yel[5])  # 3/4 sunlit gold top rim
    c.hline(4, 43, 11, yel[3])  # gold frame upper bar
    c.hline(4, 43, 23, yel[3])  # gold frame lower bar
    c.vline(4, 11, 23, yel[4])
    c.vline(43, 11, 23, yel[2])
    # Deep royal-navy fascia (x=5..42, y=12..22)
    c.rect(5, 12, 42, 22, nav[1])
    c.hline(5, 42, 12, nav[2])
    c.hline(5, 42, 22, nav[0])
    # Traditional Korean geometric fretwork (전통 문살) at left/right ends
    for fx in (6, 40):
        c.box_outline(fx, 14, fx + 1, 20, yel[2])
        c.set(fx, 17, yel[4])
        c.set(fx + 1, 17, yel[4])

    # Crisp Hangul "전통시장" (6x11 each, y=12..22, centered at x=9..38)
    g_jeon_11 = [
        "####.#",
        "..#..#",
        ".#.###",
        ".#.#.#",
        "#..#.#",
        ".....#",
        "......",
        ".#....",
        ".#....",
        ".#....",
        ".#####",
    ]
    g_tong_11 = [
        ".####.",
        ".#....",
        ".####.",
        ".#....",
        ".####.",
        "...#..",
        "######",
        "......",
        ".####.",
        ".#..#.",
        ".####.",
    ]
    g_si_11 = [
        ".....#",
        "..#..#",
        "..#..#",
        ".#.#.#",
        ".#.#.#",
        "#..#.#",
        "#..#.#",
        ".....#",
        ".....#",
        ".....#",
        ".....#",
    ]
    g_jang_11 = [
        "###.#.",
        ".#..#.",
        ".#..##",
        "#.#.#.",
        "#.#.#.",
        "....#.",
        "......",
        ".####.",
        ".#..#.",
        ".#..#.",
        ".####.",
    ]
    for ox, gl in [(9, g_jeon_11), (17, g_tong_11), (25, g_si_11), (33, g_jang_11)]:
        c.glyph(ox, 12, gl, yel[5], shadow=nav[0])

    # --- 4) Arched Lower Soffit & Cheongsa-Chorong Lanterns (strictly y=25..31!) ---
    # Curved wooden arch brackets flanking the opening (y=25..30, outside center or above y=31)
    for x in range(14, 34):
        arch_h = 25
        if x in (14, 33):
            arch_h = 29
        elif x in (15, 32):
            arch_h = 27
        elif x in (16, 31):
            arch_h = 26
        c.vline(x, 25, arch_h, wood[2])
        c.set(x, arch_h, ink[0])
        if arch_h > 25:
            c.set(x, 25, yel[3])

    # Red & blue Cheongsa-Chorong (청사초롱) lanterns hanging under arch (y=25..31 ONLY!)
    for lx in (17, 28):
        # Hanging cord & top wooden rim (y=25..26)
        c.hline(lx + 1, lx + 2, 25, yel[4])
        c.hline(lx, lx + 3, 26, wood[1])
        # Upper red silk half (y=27..28)
        c.rect(lx, 27, lx + 3, 28, red[4])
        c.set(lx + 1, 27, red[5])
        c.vline(lx, 27, 28, red[2])
        c.vline(lx + 3, 27, 28, red[2])
        # Lower blue silk half (y=29..30)
        c.rect(lx, 29, lx + 3, 30, blu[4])
        c.set(lx + 1, 29, blu[5])
        c.vline(lx, 29, 30, blu[2])
        c.vline(lx + 3, 29, 30, blu[2])
        # Bottom wooden rim (y=31 — strictly stays within row 1!)
        c.hline(lx + 1, lx + 2, 31, yel[3])

    # Guarantee walk-through tile (1,2) [x=16..31, y=32..47] (and x=14..33, y=32..47) is 100% alpha=0
    c.clear(14, 32, 33, 47)
    for ty in range(32, 48):
        for tx in range(16, 32):
            assert c.px[tx, ty][3] == 0, f"Walkable arch violation at ({tx},{ty})"

    return c.im


def build_underpass(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """mc-prop-kr-underpass.png (48x48): Korean boulevard pedestrian underpass canopy opening SOUTH."""
    c = Canvas(48, 48)
    stl, gls, pav, con = R["steel"], R["glass"], R["pavement"], R["concrete"]
    asp, nav, yel, ink = R["asphalt"], R["navy"], R["yellow"], R["ink"]

    # --- 1) 3/4 Curved Steel-and-Sky-Blue Glass Canopy Roof (y=1..24, x=1..46) ---
    for y in range(1, 23):
        # Vaulted arch profile narrows near back crown (y=1..5)
        inset = 0
        if y == 1:
            inset = 6
        elif y == 2:
            inset = 4
        elif y == 3:
            inset = 2
        elif y == 4:
            inset = 1
        x0, x1 = 1 + inset, 46 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 1:
                col = stl[0]
            elif x in (x0 + 1, x1 - 1) or y == 2:
                col = stl[5]
            elif x in (12, 20, 27, 35):
                # Curved longitudinal steel arch ribs
                col = stl[4] if y < 12 else stl[3]
            elif y in (6, 11):
                # Transverse steel purlins across vaulted glass
                col = stl[4]
            else:
                # Vaulted sky-blue glass panels with diagonal sky reflection
                band = (x + y * 2) % 13
                if y <= 5:
                    col = gls[5] if band < 5 else gls[4]
                elif y <= 11:
                    col = gls[6] if band in (2, 3) else (gls[4] if band < 8 else gls[3])
                else:
                    col = gls[3] if band < 6 else gls[2]
            c.set(x, y, col)

    # Front steel portal arch beam (x=1..46, y=14..16)
    c.hline(1, 46, 14, stl[0])
    c.hline(2, 45, 15, stl[6])
    c.hline(2, 45, 16, stl[3])

    # --- 2) Left & Right Glass + Granite Parapet Walls (x=1..12 and x=35..46, y=17..47) ---
    for wx0 in (1, 35):
        wx1 = wx0 + 11
        # Upper tempered glass side enclosure under steel frame (y=17..33)
        c.box_outline(wx0, 17, wx1, 34, stl[0])
        c.vline(wx0 + 1, 17, 33, stl[5])
        c.vline(wx1 - 1, 17, 33, stl[4])
        c.hline(wx0 + 1, wx1 - 1, 17, stl[5])
        c.hline(wx0 + 1, wx1 - 1, 25, stl[4])  # mid horizontal mullion
        for gy in range(18, 34):
            if gy == 25:
                continue
            for gx in range(wx0 + 2, wx1 - 1):
                streak = (gx + gy) % 7 in (0, 1)
                c.set(gx, gy, gls[5] if streak else gls[3])
        c.vline(wx0 + 6, 18, 33, stl[3])  # center glass mullion post

        # Lower dressed grey granite parapet wall (화강암 난간벽, y=34..47)
        c.box_outline(wx0, 34, wx1, 47, ink[0])
        # 3/4 top granite coping slab (y=34..36)
        c.hline(wx0 + 1, wx1 - 1, 34, con[6])
        c.hline(wx0 + 1, wx1 - 1, 35, con[5])
        c.hline(wx0 + 1, wx1 - 1, 36, pav[2])
        # Front/side granite ashlar blocks (y=37..46)
        c.rect(wx0 + 1, 37, wx1 - 1, 46, pav[4])
        c.vline(wx0 + 1, 37, 46, con[5])
        c.vline(wx1 - 1, 37, 46, pav[2])
        c.hline(wx0 + 1, wx1 - 1, 41, pav[2])
        c.vline(wx0 + 5, 37, 41, pav[2])
        c.vline(wx0 + 7, 42, 46, pav[2])
        c.hline(wx0 + 1, wx1 - 1, 46, pav[1])

    # --- 3) Navy & Yellow Hangul "지하보도" Lintel Sign (x=8..39, y=15..25) ---
    c.box_outline(8, 15, 39, 25, ink[0])
    c.box_outline(9, 16, 38, 24, stl[5])
    c.rect(10, 17, 37, 23, nav[1])
    c.hline(10, 37, 24, yel[4])  # bright yellow municipal transit accent stripe

    g_ji = [
        "###.#",
        ".#..#",
        ".#..#",
        "#.#.#",
        "#.#.#",
        "#.#.#",
        "....#",
    ]
    g_ha = [
        ".#..#.",
        "###.#.",
        "....##",
        "###.#.",
        "#.#.#.",
        "###.#.",
        "....#.",
    ]
    g_bo = [
        ".#.#.",
        ".###.",
        ".#.#.",
        ".###.",
        ".....",
        "..#..",
        "#####",
    ]
    g_do = [
        ".###.",
        ".#...",
        ".#...",
        ".###.",
        ".....",
        "..#..",
        "#####",
    ]
    c.glyph(11, 17, g_ji, yel[5])
    c.glyph(17, 17, g_ha, yel[5])
    c.glyph(25, 17, g_bo, yel[5])
    c.glyph(31, 17, g_do, yel[5])

    # --- 4) South-Center Opening: Descending Granite Steps & Center Handrail (x=13..34, y=25..47) ---
    # Deep tunnel portal shadow right below the lintel (y=25..28)
    c.rect(13, 25, 34, 28, asp[0])
    c.hline(14, 33, 28, asp[1])

    # Descending granite steps from south threshold (y=45, bright) plunging north (y=29, shadowed)
    step_bands = [
        (29, 30, pav[0], asp[0]),
        (31, 32, pav[1], asp[0]),
        (33, 34, pav[2], pav[0]),
        (35, 37, pav[3], pav[1]),
        (38, 40, pav[4], pav[1]),
        (41, 43, pav[5], pav[2]),
        (44, 45, pav[6], pav[3]),
    ]
    for y0, y1, tread_col, riser_col in step_bands:
        c.rect(13, y0, 34, y1, tread_col)
        c.hline(13, 34, y0, riser_col)  # step nosing shadow edge
        # Subtle side wall shadow cast onto outer edges of steps
        c.vline(13, y0, y1, pav[1] if y0 > 35 else asp[0])
        c.vline(34, y0, y1, pav[1] if y0 > 35 else asp[0])

    # Korean yellow tactile warning paving strip (점자블록) at south sidewalk threshold (y=46..47)
    c.rect(13, 46, 34, 47, yel[3])
    for tx in range(14, 34, 2):
        c.set(tx, 46, yel[5])
        c.set(tx + 1, 47, yel[2])
    c.hline(13, 34, 47, ink[0])

    # Side stainless handrails hugging inner walls (x=14 and x=33, y=28..45)
    c.vline(14, 28, 45, stl[4])
    c.vline(33, 28, 45, stl[4])

    # Center stainless-steel double handrail + stanchion posts (x=23..24, y=27..46)
    c.vline(23, 27, 45, stl[6])  # sunlit top rail
    c.vline(24, 27, 45, stl[2])  # rail shadow side
    for py in (30, 35, 40, 45):
        c.set(23, py, stl[5])
        c.set(24, py, stl[0])
    # South entrance newel post cap (y=43..46)
    c.rect(23, 43, 24, 46, stl[4])
    c.hline(23, 24, 43, stl[6])
    c.set(24, 46, ink[0])

    return c.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)

    jobs = [
        ("mc-roof-kr-garden.png", (32, 16), build_roof_garden(ramps)),
        ("mc-roof-kr-jangdok.png", (32, 16), build_roof_jangdok(ramps)),
        ("mc-roof-kr-laundry-line.png", (48, 16), build_roof_laundry(ramps)),
        ("mc-roof-kr-solar-rack.png", (32, 16), build_roof_solar(ramps)),
        ("mc-prop-kr-market-gate.png", (48, 48), build_market_gate(ramps)),
        ("mc-prop-kr-underpass.png", (48, 48), build_underpass(ramps)),
    ]

    failed = False
    for filename, expected_size, img in jobs:
        assert img.size == expected_size, f"{filename}: got {img.size}, expected {expected_size}"
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:28s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256} | {status}"
        )
        if not rep.ok:
            failed = True

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
