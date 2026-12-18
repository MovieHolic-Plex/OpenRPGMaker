#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for c06_b01 (Commercial Kitchen 10 items).

Strict 3/4 orthographic perspective (Form-Class A & B), 100% locked to fable-city.json
(pv=0, av=0, #000000 = 0px), material-colored dark outlines, top-left warm lighting.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def p(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int], cut_corners: bool = False) -> None:
        self.hline(x0 + (1 if cut_corners else 0), x1 - (1 if cut_corners else 0), y0, col)
        self.hline(x0 + (1 if cut_corners else 0), x1 - (1 if cut_corners else 0), y1, col)
        self.vline(x0, y0 + (1 if cut_corners else 0), y1 - (1 if cut_corners else 0), col)
        self.vline(x1, y0 + (1 if cut_corners else 0), y1 - (1 if cut_corners else 0), col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.1, rx)
                dy = (y - cy) / max(0.1, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, col)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int], inner_scale: float = 0.78) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.1, rx)
                dy = (y - cy) / max(0.1, ry)
                d2 = dx * dx + dy * dy
                if inner_scale * inner_scale < d2 <= 1.05:
                    self.p(x, y, col)

    def brushed_steel_plane(self, x0: int, y0: int, x1: int, y1: int, bright: bool = True) -> None:
        """Render clean brushed stainless steel surface with top-left warm directional sheen."""
        st = R["steel"]
        cw = R["coolwhite"]
        w = max(1, x1 - x0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                rel_x = (x - x0) / w
                diag = (x - x0) + (y - y0) * 2
                if bright:
                    if rel_x < 0.22:
                        base = st[5]
                    elif rel_x < 0.68:
                        base = st[5] if (y - y0) % 3 != 2 else st[4]
                    else:
                        base = st[4]
                    if 4 <= (diag % 21) <= 6 and rel_x < 0.72:
                        base = cw[4]
                else:
                    if rel_x < 0.58:
                        base = st[4]
                    else:
                        base = st[3]
                    if 3 <= (diag % 19) <= 4 and rel_x < 0.65:
                        base = st[5]
                self.p(x, y, base)

    def ground_shadow(self, x0: int, x1: int, y_base: int, right_ext: int = 1) -> None:
        sh0 = R["asphalt"][0]
        sh1 = R["pavement"][0]
        self.hline(x0 + 1, min(self.w - 1, x1 + right_ext), y_base, sh0)
        if y_base + 1 < self.h:
            self.hline(x0 + 2, min(self.w - 1, x1 + right_ext), y_base + 1, sh1)

    def stainless_legs(self, xs: list[int], y0: int, y1: int) -> None:
        st = R["steel"]
        for lx in xs:
            self.vline(lx, y0, y1, st[1])
            self.vline(lx + 1, y0, y1, st[5])
            self.vline(lx + 2, y0, y1, st[2])
            self.hline(lx, lx + 2, y1, R["kuro"][1])

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c06-wok-station-2b (48x32, Form Class A)
# Heavy commercial stainless Chinese wok stove with roaring orange flames,
# seasoned black carbon wok, and water faucet.
# ---------------------------------------------------------------------------
def gen_wok_station_2b() -> Path:
    c = Canvas(48, 32)
    st, ku, orng, yl, rd, wd, cd, bl, cw = (
        R["steel"], R["kuro"], R["orange"], R["yellow"], R["red"],
        R["wood"], R["cedar"], R["blue"], R["coolwhite"]
    )

    # Ground shadow & 4 heavy stainless legs + lower undershelf
    c.ground_shadow(2, 45, 30, 1)
    c.stainless_legs([4, 22, 41], 23, 29)
    # Lower stainless undershelf (y=25..27)
    c.rect(6, 25, 41, 26, st[3])
    c.hline(6, 41, 25, st[4])
    c.hline(6, 41, 27, st[1])
    # Prep bowls & oil bottle on undershelf
    c.ellipse_fill(12, 24, 3.2, 1.5, st[5])
    c.hline(9, 15, 25, st[2])
    c.ellipse_fill(18, 24, 2.5, 1.3, cw[4])
    c.rect(34, 22, 36, 25, yl[3])
    c.p(35, 21, rd[3])

    # Rear low stainless backsplash (x=2..45, y=3..6)
    c.rect(2, 3, 45, 6, st[4])
    c.hline(2, 45, 3, st[0])
    c.hline(3, 44, 4, cw[4])
    c.vline(2, 3, 16, st[0])
    c.vline(45, 3, 16, st[0])

    # Main Class-A 3/4 deep stainless range top deck (x=2..45, y=7..16 -> 10px deep!)
    c.brushed_steel_plane(3, 7, 44, 15, bright=True)
    # Recessed water-cooled deck trough groove
    c.rect(4, 8, 43, 14, st[4])
    c.brushed_steel_plane(5, 8, 42, 14, bright=True)
    c.hline(4, 43, 7, st[2])
    # Crisp front bullnose lip (y=15..16) + 1px dark eave shadow (y=17)
    c.hline(3, 44, 15, cw[5])
    c.hline(3, 44, 16, st[4])
    c.hline(2, 45, 17, st[0])

    # Center swivel chrome water faucet on backsplash (x=22..26, y=1..9)
    c.vline(24, 2, 7, st[2])
    c.vline(23, 2, 7, cw[5])
    c.hline(23, 26, 1, st[1])
    c.hline(23, 26, 2, cw[5])
    c.p(26, 3, st[4])
    c.p(26, 4, bl[4])  # cold water droplet!
    c.p(21, 5, bl[3])  # valve tab
    c.p(26, 6, rd[3])

    # RIGHT BURNER (cx=34, cy=11): Heavy cast-iron jet wok ring + roaring flames
    c.ellipse_fill(34, 11, 7.2, 4.0, ku[0])
    c.ellipse_fill(34, 11, 5.8, 3.1, ku[1])
    c.ellipse_ring(34, 11, 7.0, 3.8, ku[3], 0.82)
    # Cast-iron spider lugs
    for lx, ly in [(28, 11), (40, 11), (34, 7), (34, 14), (30, 8), (38, 8)]:
        c.p(lx, ly, ku[4])
    # Roaring jet flames (blue inner core + fiery orange/yellow outer tongues)
    c.ellipse_fill(34, 11, 4.2, 2.2, rd[3])
    c.ellipse_fill(34, 11, 3.2, 1.6, orng[4])
    c.ellipse_fill(34, 11, 2.0, 1.0, bl[5])
    for fx, fy, fc in [
        (30, 9, orng[4]), (31, 8, yl[4]), (33, 7, yl[5]), (35, 7, orng[5]),
        (37, 8, yl[4]), (38, 10, orng[4]), (32, 10, yl[5]), (36, 10, yl[5]),
        (34, 9, yl[5]), (31, 12, orng[4]), (37, 12, orng[4]), (34, 6, orng[4]),
    ]:
        c.p(fx, fy, fc)

    # LEFT BURNER (cx=14, cy=10): Roaring orange flames licking under seasoned black carbon wok
    c.ellipse_fill(14, 11, 7.5, 4.2, ku[0])
    # Flames licking around base of wok
    for fx, fy, fc in [
        (6, 10, orng[4]), (7, 9, yl[4]), (7, 12, orng[4]), (8, 13, yl[4]),
        (21, 9, orng[4]), (22, 10, yl[4]), (21, 12, orng[4]), (19, 14, yl[4]),
        (11, 14, orng[5]), (16, 14, orng[5]), (14, 15, rd[4]),
    ]:
        c.p(fx, fy, fc)

    # Seasoned black carbon-steel wok (wide 3/4 elliptical bowl cx=14, cy=9.5, rx=7.2, ry=4.3)
    c.ellipse_fill(14, 10, 7.2, 4.2, ku[0])
    c.ellipse_fill(14, 9.5, 6.8, 3.8, ku[1])
    c.ellipse_fill(13.5, 9.2, 5.8, 3.1, ku[2])
    # Metallic seasoned sheen on upper-left inner wall & rim
    c.ellipse_ring(14, 9.5, 7.0, 4.0, ku[4], 0.85)
    for hx in range(10, 18):
        c.p(hx, 6, ku[5])
    # Sizzling colorful stir-fry inside the wok! (beef, bok choy greens, red bell pepper, egg)
    stir = [
        (11, 9, wd[3]), (12, 9, R["foliage"][5]), (13, 9, yl[4]), (14, 9, rd[4]),
        (15, 9, R["foliage"][4]), (16, 9, wd[4]), (17, 9, yl[5]),
        (10, 10, R["foliage"][4]), (11, 10, orng[4]), (12, 10, wd[2]), (13, 10, R["foliage"][6]),
        (14, 10, yl[5]), (15, 10, rd[3]), (16, 10, R["foliage"][5]),
        (12, 11, yl[4]), (13, 11, wd[3]), (14, 11, orng[5]), (15, 11, R["foliage"][4]),
        (13, 8, orng[4]), (15, 8, R["foliage"][5]), (12, 7, cw[5]), (16, 6, cw[5]),  # sizzle steam!
    ]
    for sx, sy, sc in stir:
        c.p(sx, sy, sc)
    # Wok ear loop (top-right) & wooden handle projecting forward-left (x=4..9, y=12..16)
    c.p(20, 7, ku[4])
    c.p(21, 7, ku[2])
    c.p(8, 12, st[4])
    c.p(7, 13, st[3])
    for i, (wx, wy) in enumerate([(6, 13), (5, 14), (4, 15), (3, 16)]):
        c.p(wx, wy, cd[5] if i < 3 else wd[2])
        c.p(wx + 1, wy, wd[3])
        c.p(wx, wy + 1, wd[1])

    # Stainless wok ladle resting on right side of deck (x=40..44, y=8..14)
    c.ellipse_fill(42, 9, 1.8, 1.2, st[5])
    c.p(42, 9, cw[5])
    c.vline(42, 11, 14, cd[4])
    c.p(42, 14, wd[2])

    # Front stainless apron & gas manifold controls (x=2..45, y=18..23)
    c.brushed_steel_plane(3, 18, 44, 22, bright=False)
    c.vline(2, 18, 23, st[0])
    c.vline(45, 18, 23, st[0])
    c.hline(2, 45, 23, st[0])
    # Horizontal gas manifold pipe across front
    c.hline(5, 42, 20, st[5])
    c.hline(5, 42, 21, st[2])
    # Left & Right burner control clusters (red gas valves, pilot sight flame, knee levers)
    for bx in (14, 34):
        c.rect(bx - 4, 19, bx - 2, 21, ku[1])
        c.p(bx - 3, 20, rd[4])  # red flame dial
        c.p(bx, 19, orng[5])    # pilot flame hole
        c.rect(bx + 2, 19, bx + 3, 21, ku[1])
        c.p(bx + 2, 20, bl[4])  # water/air valve
        # Vertical knee-lever paddle hanging below apron
        c.vline(bx - 1, 22, 25, st[5])
        c.vline(bx, 22, 25, st[1])

    return c.save("mo2k-c06-wok-station-2b")


# ---------------------------------------------------------------------------
# 2. mo2k-c06-teppan-grill-lg (48x32, Form Class A)
# Polished steel commercial teppanyaki flat-top griddle sizzling with steak,
# shrimp, and garlic chips + metal spatulas.
# ---------------------------------------------------------------------------
def gen_teppan_grill_lg() -> Path:
    c = Canvas(48, 32)
    st, ku, cw, wd, dw, rd, orng, yl, cr, fg = (
        R["steel"], R["kuro"], R["coolwhite"], R["wood"], R["darkwood"],
        R["red"], R["orange"], R["yellow"], R["cream"], R["foliage"]
    )

    c.ground_shadow(2, 45, 30, 1)
    c.stainless_legs([4, 41], 28, 29)

    # Raised stainless splash guard around back & sides of griddle (x=2..45, y=4..16)
    c.box_outline(2, 4, 45, 28, st[0])
    c.hline(3, 44, 4, st[5])
    c.hline(3, 44, 5, st[3])

    # Deep Class-A 3/4 teppanyaki top surface (y=6..15 -> 10px deep!)
    # Outer stainless frame + dark perimeter grease gutter
    c.rect(3, 6, 44, 15, st[4])
    c.rect(5, 6, 42, 14, ku[1])  # grease channel
    # Mirror-polished thick steel hotplate (x=6..41, y=6..13)
    for y in range(6, 14):
        for x in range(6, 42):
            d = (x * 2 + y * 3) % 19
            col = cw[4] if x < 28 else cw[3]
            if d in (2, 3, 4):
                col = cw[5]
            elif d in (11, 12):
                col = st[5]
            c.p(x, y, col)
    # Grease drain slot at front-left of gutter
    c.rect(6, 14, 9, 14, ku[0])

    # Sizzling marbled ribeye steak (x=8..17, y=8..12)
    c.ellipse_fill(12.5, 10.2, 4.6, 2.3, dw[1])
    c.ellipse_fill(12.5, 9.8, 4.2, 2.0, wd[2])
    c.ellipse_fill(12.3, 9.6, 3.4, 1.5, wd[3])
    # Grill sear marks + medium-rare pink slice edge + melting garlic butter pat
    for sx in (10, 12, 14):
        c.p(sx, 9, dw[0])
        c.p(sx + 1, 10, dw[0])
    c.hline(10, 14, 11, rd[3])
    c.p(12, 9, yl[5])
    c.p(13, 9, yl[4])

    # Three sizzling curled pink-orange prawns/shrimp (x=20..29, y=7..12)
    shrimps = [(20, 8), (24, 10), (28, 8)]
    for sx, sy in shrimps:
        c.p(sx, sy, orng[4])
        c.p(sx + 1, sy, orng[5])
        c.p(sx + 2, sy, rd[3])
        c.p(sx + 2, sy + 1, orng[4])
        c.p(sx + 1, sy + 2, orng[5])
        c.p(sx, sy + 2, rd[4])      # red tail fan
        c.p(sx + 1, sy + 1, R["white"][6])  # plump white prawn inner curve

    # Golden crispy garlic chips & chopped green scallions (x=31..36, y=7..11)
    for gx, gy, gc in [
        (32, 8, cr[5]), (33, 8, yl[4]), (34, 9, cr[6]), (32, 9, wd[4]),
        (35, 8, fg[5]), (33, 10, cr[4]), (35, 10, fg[4]), (31, 10, yl[5]),
        (36, 9, cr[5]), (34, 7, fg[5]),
    ]:
        c.p(gx, gy, gc)

    # Pair of metal teppanyaki spatulas resting at right (x=35..41, y=10..14)
    # Spatula 1
    c.rect(35, 11, 37, 12, cw[5])
    c.hline(35, 37, 12, st[3])
    c.p(38, 12, wd[3])
    c.p(39, 13, wd[4])
    c.p(40, 13, wd[1])
    # Spatula 2
    c.rect(37, 9, 39, 10, cw[5])
    c.p(40, 10, wd[3])
    c.p(41, 11, wd[2])

    # Crisp sizzle steam pixels
    for sx, sy in [(11, 6), (15, 7), (23, 6), (27, 6)]:
        c.p(sx, sy, R["white"][6])

    # Front stainless bullnose lip (y=15..16) + 1px dark eave shadow (y=17)
    c.hline(3, 44, 15, cw[5])
    c.hline(3, 44, 16, st[4])
    c.hline(2, 45, 17, st[0])

    # Front control fascia (y=18..21) + heavy double cabinet doors (y=22..28)
    c.brushed_steel_plane(3, 18, 44, 21, bright=False)
    c.hline(3, 44, 22, st[1])
    # 3 thermostat dials + glowing orange heat LEDs
    for dx in (10, 24, 38):
        c.rect(dx - 1, 19, dx + 1, 20, ku[1])
        c.p(dx, 19, st[5])
        c.p(dx + 3, 19, orng[5])
        c.p(dx + 3, 20, rd[3])

    # Lower stainless cabinet doors (x=3..44, y=23..28)
    c.brushed_steel_plane(3, 23, 23, 27, bright=False)
    c.brushed_steel_plane(25, 23, 44, 27, bright=False)
    c.vline(24, 23, 28, st[0])
    c.box_outline(5, 24, 21, 27, st[2])
    c.box_outline(27, 24, 42, 27, st[2])
    # Recessed handles
    c.vline(20, 24, 26, ku[1])
    c.vline(28, 24, 26, ku[1])

    return c.save("mo2k-c06-teppan-grill-lg")


# ---------------------------------------------------------------------------
# 3. mo2k-c06-deep-fryer-dbl (32x32, Form Class A)
# Commercial stainless steel dual-basket deep fryer with golden fries/tonkatsu
# draining in raised wire baskets.
# ---------------------------------------------------------------------------
def gen_deep_fryer_dbl() -> Path:
    c = Canvas(32, 32)
    st, ku, cw, orng, yl, rd, cr, wh = (
        R["steel"], R["kuro"], R["coolwhite"], R["orange"],
        R["yellow"], R["red"], R["cream"], R["white"]
    )

    c.ground_shadow(3, 28, 30, 1)
    c.stainless_legs([5, 24], 28, 29)

    # High stainless flue splashback & basket hanger bar (x=3..28, y=2..6)
    c.rect(3, 2, 28, 6, st[4])
    c.box_outline(3, 2, 28, 28, st[0])
    c.hline(4, 27, 3, cw[4])
    # Flue exhaust slots at top
    for vx in (7, 10, 20, 23):
        c.hline(vx, vx + 1, 4, st[1])
    c.hline(4, 27, 6, st[2])

    # Deep Class-A 3/4 rectangular fryer top tank (x=4..27, y=7..15 -> 9px deep!)
    c.brushed_steel_plane(4, 7, 27, 15, bright=True)
    # Twin deep oil vats (Left: x=5..14, Right: x=17..26, y=8..14)
    for vx0, vx1 in [(5, 14), (17, 26)]:
        c.rect(vx0, 8, vx1, 14, ku[1])
        c.rect(vx0 + 1, 9, vx1 - 1, 13, orng[2])
        c.hline(vx0 + 1, vx1 - 1, 10, orng[3])
        c.hline(vx0 + 1, vx1 - 1, 12, yl[2])

    # LEFT WIRE BASKET: Raised on flue hanger draining golden French fries (x=6..13, y=5..11)
    c.box_outline(6, 5, 13, 11, st[3])
    c.hline(6, 13, 5, cw[5])
    # Pile of crispy golden French fries inside raised basket
    fries = [
        (7, 6, yl[5]), (8, 6, yl[4]), (9, 5, yl[5]), (10, 6, orng[4]), (11, 6, yl[5]), (12, 7, yl[4]),
        (7, 7, orng[4]), (8, 7, yl[5]), (9, 7, yl[4]), (10, 7, yl[5]), (11, 7, orng[4]),
        (7, 8, yl[4]), (8, 8, orng[4]), (9, 8, yl[5]), (10, 8, yl[4]), (11, 8, yl[5]), (12, 8, orng[4]),
        (8, 9, yl[4]), (10, 9, yl[5]), (12, 9, yl[3]),
    ]
    for fx, fy, fc in fries:
        c.p(fx, fy, fc)
    # Wire mesh cross-bars over front of basket
    for mx in range(7, 13, 2):
        c.p(mx, 10, st[5])
    # Insulated black/red fryer basket handle extending forward (x=9..10, y=11..16)
    c.vline(9, 11, 13, st[5])
    c.rect(9, 13, 10, 16, ku[1])
    c.p(9, 14, rd[4])

    # RIGHT WIRE BASKET: Lowered into bubbling oil frying golden tonkatsu cutlets (x=18..25, y=8..13)
    c.box_outline(18, 8, 25, 13, st[4])
    # Bubbling white/cream frying foam + golden breaded cutlets
    cutlets = [
        (19, 9, wh[6]), (20, 9, orng[4]), (21, 9, yl[4]), (22, 9, cr[6]), (23, 9, orng[4]), (24, 9, wh[5]),
        (19, 10, orng[4]), (20, 10, yl[5]), (21, 10, orng[3]), (22, 10, orng[4]), (23, 10, yl[4]), (24, 10, cr[6]),
        (19, 11, cr[6]), (20, 11, orng[3]), (21, 11, wh[6]), (22, 11, yl[4]), (23, 11, orng[3]), (24, 11, wh[6]),
        (20, 12, cr[5]), (22, 12, wh[6]), (24, 12, yl[4]),
    ]
    for fx, fy, fc in cutlets:
        c.p(fx, fy, fc)
    # Right basket handle jutting forward (x=21..22, y=13..18)
    c.vline(21, 13, 15, st[5])
    c.rect(21, 15, 22, 18, ku[1])
    c.p(21, 16, rd[4])

    # Front stainless bullnose lip (y=15..16) + 1px dark eave shadow (y=17)
    c.hline(4, 27, 15, cw[5])
    c.hline(4, 27, 16, st[4])
    c.hline(3, 28, 17, st[0])
    # Re-stamp handles overlapping the front lip cleanly!
    c.rect(9, 14, 10, 16, ku[1])
    c.p(9, 14, rd[4])
    c.rect(21, 15, 22, 18, ku[1])
    c.p(21, 16, rd[4])

    # Commercial fryer front service cabinet (x=4..27, y=18..27)
    c.brushed_steel_plane(4, 18, 27, 27, bright=False)
    # Twin thermostat dials & power lamps
    c.rect(7, 19, 8, 20, ku[1])
    c.p(7, 19, st[5])
    c.p(11, 19, orng[5])
    c.rect(18, 19, 19, 20, ku[1])
    c.p(18, 19, st[5])
    c.p(24, 19, orng[5])
    # Recessed lower cabinet door with vertical handle & louver vents
    c.box_outline(6, 22, 25, 27, st[2])
    c.vline(23, 23, 25, ku[1])
    c.hline(8, 13, 24, st[1])
    c.hline(8, 13, 26, st[1])

    return c.save("mo2k-c06-deep-fryer-dbl")


# ---------------------------------------------------------------------------
# 4. mo2k-c06-ramen-boiler-6 (32x32, Form Class A)
# Japanese ramen-shop steaming stainless noodle boiler fitted with 6
# wooden-handled mesh noodle baskets.
# ---------------------------------------------------------------------------
def gen_ramen_boiler_6() -> Path:
    c = Canvas(32, 32)
    st, ku, cw, wd, cd, yl, cr, wh, orng, bl, rd = (
        R["steel"], R["kuro"], R["coolwhite"], R["wood"], R["cedar"],
        R["yellow"], R["cream"], R["white"], R["orange"], R["blue"], R["red"]
    )

    c.ground_shadow(2, 29, 30, 1)
    c.stainless_legs([4, 25], 28, 29)

    # Crisp opaque steam wisps rising above boiler (y=1..4)
    for sx, sy, sc in [
        (8, 2, wh[6]), (9, 1, cw[4]), (15, 1, wh[6]), (16, 2, cw[5]),
        (23, 2, wh[6]), (24, 1, cw[4]), (12, 3, cw[5]), (20, 3, wh[5]),
    ]:
        c.p(sx, sy, sc)

    # Low rear stainless splashback & water refill tap (x=2..29, y=4..6)
    c.box_outline(2, 4, 29, 28, st[0])
    c.hline(3, 28, 5, cw[4])
    # Refill tap on rear right
    c.vline(26, 2, 5, cw[5])
    c.vline(27, 2, 5, st[1])
    c.p(25, 2, st[1])
    c.p(25, 3, bl[4])

    # Deep Class-A 3/4 stainless boiler deck (x=3..28, y=6..16 -> 11px deep!)
    c.brushed_steel_plane(3, 6, 28, 15, bright=True)
    c.hline(3, 28, 16, cw[5])
    c.hline(2, 29, 17, st[0])

    # 6 round tebo mesh noodle baskets in 2 rows x 3 cols:
    # Back row: y=8, Front row: y=13; cols: x=8, 16, 24
    cols_x = [8, 16, 24]
    # Back row baskets + angled-up cedar handles
    for bx in cols_x:
        # Handle pointing up-left from rear rim
        c.p(bx - 2, 5, st[2])
        c.p(bx - 3, 4, cd[5])
        c.p(bx - 4, 3, cd[4])
        c.p(bx - 3, 3, wd[1])
        # Dark recessed boiler well + mesh rim + boiling golden noodles
        c.ellipse_fill(bx, 8.5, 3.3, 2.2, ku[1])
        c.ellipse_fill(bx, 8.5, 2.5, 1.5, yl[4])
        c.p(bx - 1, 8, yl[5])
        c.p(bx + 1, 8, wh[6])
        c.p(bx, 9, orng[4])
        c.ellipse_ring(bx, 8.5, 2.9, 1.8, cw[5], 0.72)

    # Front row baskets + wooden tebo handles jutting forward over front lip!
    for bx in cols_x:
        c.ellipse_fill(bx, 13.0, 3.3, 2.2, ku[1])
        c.ellipse_fill(bx, 13.0, 2.5, 1.5, yl[4])
        c.p(bx - 1, 13, wh[6])
        c.p(bx, 13, yl[5])
        c.p(bx + 1, 13, orng[4])
        c.ellipse_ring(bx, 13.0, 2.9, 1.8, cw[5], 0.72)
        # Metal ferrule + upright/forward wooden tebo handle (y=15..19)
        c.p(bx, 15, st[5])
        c.rect(bx - 1, 16, bx, 19, cd[4])
        c.vline(bx - 1, 16, 19, cd[5])
        c.vline(bx, 16, 19, wd[3])
        c.hline(bx - 1, bx, 19, wd[1])

    # Front stainless body (x=3..28, y=18..27)
    c.brushed_steel_plane(3, 18, 28, 27, bright=False)
    # Re-stamp front 3 wooden basket handles cleanly over front panel top
    for bx in cols_x:
        c.rect(bx - 1, 16, bx, 19, cd[4])
        c.vline(bx - 1, 16, 19, cd[5])
        c.vline(bx, 16, 19, wd[3])
        c.hline(bx - 1, bx, 19, wd[1])

    # 3 gas burner knobs + glowing orange pilot windows + brass overflow drain valve
    for bx in cols_x:
        c.rect(bx - 1, 22, bx, 23, ku[1])
        c.p(bx - 1, 22, st[5])
        c.p(bx + 2, 22, orng[5])
    # Brass drain cock on lower left
    c.rect(5, 25, 6, 26, yl[3])
    c.p(5, 24, rd[3])

    return c.save("mo2k-c06-ramen-boiler-6")


# ---------------------------------------------------------------------------
# 5. mo2k-c06-yakitori-grill (32x32, Form Class A)
# Long narrow tabletop/counter binchotan charcoal yakitori grill lined with
# sizzling glazed chicken skewers.
# ---------------------------------------------------------------------------
def gen_yakitori_grill() -> Path:
    c = Canvas(32, 32)
    st, ku, cw, wd, dw, cd, rt, orng, yl, rd, fg, cr = (
        R["steel"], R["kuro"], R["coolwhite"], R["wood"], R["darkwood"],
        R["cedar"], R["rooftile"], R["orange"], R["yellow"], R["red"],
        R["foliage"], R["cream"]
    )

    c.ground_shadow(2, 29, 30, 1)
    c.stainless_legs([3, 26], 21, 29)

    # Lower stainless storage shelf (y=25..27) with binchotan charcoal wooden box
    c.rect(5, 26, 26, 27, st[3])
    c.hline(5, 26, 26, st[4])
    c.hline(5, 26, 28, st[1])
    # Wooden charcoal box on lower shelf (x=7..16, y=23..26)
    c.rect(7, 23, 16, 26, wd[3])
    c.box_outline(7, 23, 16, 26, wd[1])
    c.hline(8, 15, 23, ku[1])
    c.p(10, 23, ku[3])
    c.p(13, 23, rd[3])
    # White/red uchiwa fan on right of shelf (x=19..24, y=23..26)
    c.ellipse_fill(21.5, 24.5, 2.3, 1.5, R["white"][5])
    c.p(21, 24, rd[4])
    c.p(22, 25, rd[4])
    c.p(24, 25, cd[4])

    # Deep Class-A 3/4 rectangular yakitori charcoal trough (x=2..29, y=5..15 -> 11px deep!)
    c.box_outline(2, 5, 29, 21, st[0])
    # Thick refractory brick & stainless rim
    c.rect(3, 6, 28, 15, cr[3])
    c.hline(3, 28, 6, cw[4])
    # Glowing binchotan charcoal pit (x=4..23, y=8..13)
    c.rect(4, 8, 23, 13, ku[0])
    embers = [
        (5, 9, rd[3]), (6, 9, orng[4]), (7, 10, yl[4]), (8, 9, ku[2]), (9, 10, orng[5]),
        (10, 9, rd[4]), (11, 11, yl[5]), (12, 9, orng[4]), (13, 10, ku[1]), (14, 11, orng[5]),
        (15, 9, yl[4]), (16, 10, rd[4]), (17, 12, orng[4]), (18, 9, yl[5]), (19, 11, rd[3]),
        (20, 10, orng[4]), (21, 9, ku[2]), (22, 11, yl[4]), (6, 12, orng[4]), (9, 12, rd[3]),
        (13, 12, yl[4]), (16, 12, orng[5]), (20, 12, rd[4]),
    ]
    for ex, ey, ec in embers:
        c.p(ex, ey, ec)

    # Front & rear chrome skewer support bars (y=7 and y=14)
    c.hline(4, 23, 7, cw[5])
    c.hline(4, 23, 14, cw[5])

    # 5 sizzling glazed negima yakitori skewers across the grill (x=6, 9, 13, 17, 20)
    for idx, sx in enumerate([6, 9, 13, 17, 20]):
        # Bamboo tip at back
        c.p(sx, 6, cd[5])
        # Alternating tare-glazed chicken chunks & bright green grilled scallion!
        # Meat 1 (y=8..9)
        c.rect(sx, 8, sx + 1, 9, rt[3])
        c.p(sx, 8, orng[4])
        # Green negi scallion (y=10)
        c.p(sx, 10, fg[5])
        c.p(sx + 1, 10, fg[3])
        # Meat 2 (y=11..12)
        c.rect(sx, 11, sx + 1, 12, rt[4] if idx % 2 == 0 else wd[3])
        c.p(sx + 1, 12, dw[0])  # char spot!
        # Meat 3 (y=13)
        c.p(sx, 13, rt[3])
        c.p(sx + 1, 13, orng[4])
        # Bamboo skewer stick protruding forward over front bar (y=14..17)
        c.vline(sx, 14, 17, cd[5])

    # Ceramic dark-glazed tare sauce pot on right deck (x=24..28, y=8..13)
    c.ellipse_fill(26, 11, 2.0, 2.2, dw[1])
    c.ellipse_fill(26, 9.2, 1.8, 1.1, dw[3])
    c.p(26, 9, rt[2])
    c.p(25, 10, wd[5])

    # Crisp sizzle smoke wisps above skewers (y=3..5)
    for wx, wy in [(8, 4), (13, 3), (14, 4), (18, 4)]:
        c.p(wx, wy, cw[4])

    # Front stainless lip (y=15) + eave shadow (y=16) + grill body with draft vents (y=17..21)
    c.hline(3, 28, 15, st[4])
    c.hline(2, 29, 16, st[0])
    c.brushed_steel_plane(3, 17, 28, 20, bright=False)
    # Re-stamp bamboo skewer handles overlapping lip cleanly!
    for sx in [6, 9, 13, 17, 20]:
        c.vline(sx, 15, 17, cd[5])
        c.p(sx + 1, 16, st[1])
    # Twin sliding air-draft vent shutters with glowing ember slits
    for vx in (7, 17):
        c.rect(vx, 18, vx + 4, 19, ku[1])
        c.p(vx + 1, 19, orng[4])
        c.p(vx + 3, 19, rd[4])

    return c.save("mo2k-c06-yakitori-grill")


# ---------------------------------------------------------------------------
# 6. mo2k-c06-steamer-dimsum (32x32, Form Class A)
# Commercial stainless steamer station stacked high with steaming woven
# bamboo dim-sum baskets.
# ---------------------------------------------------------------------------
def gen_steamer_dimsum() -> Path:
    c = Canvas(32, 32)
    st, ku, cw, cd, wd, sw, wh, yl, orng, rd, gl = (
        R["steel"], R["kuro"], R["coolwhite"], R["cedar"], R["wood"],
        R["straw"], R["white"], R["yellow"], R["orange"], R["red"], R["glass"]
    )

    c.ground_shadow(3, 28, 30, 1)
    c.stainless_legs([4, 25], 28, 29)

    # Commercial stainless steamer base counter (x=3..28, y=12..28)
    c.box_outline(3, 12, 28, 28, st[0])
    # Deep Class-A 3/4 stainless steamer deck (y=13..17 -> 5px visible around bamboo stacks)
    c.brushed_steel_plane(4, 13, 27, 16, bright=True)
    c.hline(4, 27, 17, cw[5])
    c.hline(3, 28, 18, st[0])

    def draw_bamboo_tier(cx: int, y_bot: int, rx: int = 5) -> None:
        """Draw one cylindrical woven bamboo seiro tier."""
        for y in range(y_bot - 3, y_bot + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = x - cx
                if abs(dx) == rx:
                    col = wd[1]
                elif dx < -1:
                    col = cd[5] if (x + y) % 2 == 0 else sw[4]
                elif dx <= 2:
                    col = cd[4] if (x + y) % 2 == 0 else sw[3]
                else:
                    col = cd[2] if (x + y) % 2 == 0 else wd[3]
                c.p(x, y, col)
        # Dark woven bamboo rim band separating tiers
        c.hline(cx - rx + 1, cx + rx - 1, y_bot, wd[2])
        c.p(cx - 2, y_bot - 1, wd[1])
        c.p(cx + 2, y_bot - 1, wd[1])

    # LEFT TOWER (cx=10): 3 stacked bamboo tiers + domed woven lid (y=3..15)
    for yb in (15, 12, 9):
        draw_bamboo_tier(10, yb, rx=5)
    # 6px-deep 3/4 elliptical woven bamboo dome lid (cx=10, cy=5.5, rx=5.2, ry=2.8)
    c.ellipse_fill(10, 5.8, 5.3, 2.8, wd[1])
    c.ellipse_fill(10, 5.6, 4.6, 2.3, cd[4])
    c.ellipse_fill(9.5, 5.2, 3.2, 1.5, sw[4])
    # Woven herringbone texture & top handle loop on lid
    for lx in range(7, 14, 2):
        c.p(lx, 6, cd[2])
    c.hline(9, 11, 4, wd[2])
    c.p(10, 3, cd[5])

    # RIGHT STACK (cx=21): 2 stacked bamboo tiers + open 6px elliptical top showing dim-sum!
    for yb in (15, 12):
        draw_bamboo_tier(21, yb, rx=5)
    # Deep 3/4 elliptical open basket top (cx=21, cy=8.5, rx=5.3, ry=2.8 -> 6px tall ellipse!)
    c.ellipse_fill(21, 8.5, 5.3, 2.8, wd[1])
    c.ellipse_fill(21, 8.5, 4.5, 2.2, wd[2])
    c.ellipse_ring(21, 8.5, 5.1, 2.6, cd[5], 0.78)
    # Plump white pleated xiaolongbao / har gow + golden shumai inside!
    # Top-left dumpling (white)
    c.rect(18, 7, 20, 8, wh[5])
    c.p(19, 7, wh[6])
    c.p(20, 8, cw[3])
    # Top-right golden shumai with orange crab roe dot
    c.rect(22, 7, 23, 8, yl[4])
    c.p(22, 7, orng[4])
    # Bottom-left golden shumai
    c.rect(19, 9, 20, 10, yl[5])
    c.p(19, 9, orng[4])
    # Bottom-right white dumpling
    c.rect(21, 9, 23, 10, wh[6])
    c.p(23, 10, cw[3])

    # Crisp opaque white steam puffs rising above dim-sum!
    for sx, sy, sc in [
        (6, 2, wh[6]), (7, 1, cw[4]), (14, 2, cw[5]),
        (20, 4, wh[6]), (21, 3, cw[4]), (24, 4, wh[5]), (25, 3, cw[4]),
    ]:
        c.p(sx, sy, sc)

    # Front stainless steamer cabinet (x=4..27, y=19..27)
    c.brushed_steel_plane(4, 19, 27, 27, bright=False)
    # Round steam pressure gauge (x=7..9, y=20..22)
    c.rect(7, 20, 9, 22, ku[1])
    c.rect(7, 20, 8, 21, wh[6])
    c.p(8, 21, rd[4])
    # Water-level sight glass tube (x=12, y=20..25)
    c.vline(12, 20, 25, ku[1])
    c.vline(12, 22, 25, gl[4])
    c.p(12, 21, gl[6])
    # Heavy burner valve & cabinet access panel (x=16..25, y=20..26)
    c.box_outline(16, 20, 25, 26, st[2])
    c.rect(18, 22, 19, 23, ku[1])
    c.p(18, 22, rd[4])
    c.p(22, 22, orng[5])  # pilot light

    return c.save("mo2k-c06-steamer-dimsum")


# ---------------------------------------------------------------------------
# 7. mo2k-c06-pizza-oven-brick (48x48, Form Class A)
# Tiled dome wood-fired pizzeria brick oven with glowing fiery mouth,
# stacked firewood below, and long wooden peel.
# ---------------------------------------------------------------------------
def gen_pizza_oven_brick() -> Path:
    c = Canvas(48, 48)
    br, rt, stn, cr, wd, dw, cd, st, ku, orng, yl, rd, wh, fg, cw = (
        R["brick"], R["rooftile"], R["stone"], R["cream"], R["wood"], R["darkwood"],
        R["cedar"], R["steel"], R["kuro"], R["orange"], R["yellow"], R["red"],
        R["white"], R["foliage"], R["coolwhite"]
    )

    c.ground_shadow(3, 44, 46, 1)

    # 1. Top cylindrical chimney flue (x=20..27, y=1..8) with 4px-deep 3/4 elliptical cap!
    c.rect(20, 3, 27, 8, st[3])
    c.vline(20, 3, 8, st[0])
    c.vline(21, 3, 8, cw[4])
    c.vline(22, 3, 8, st[5])
    c.vline(26, 3, 8, st[2])
    c.vline(27, 3, 8, st[0])
    # Copper base collar where flue meets brick dome (y=7..8)
    c.hline(19, 28, 7, rt[4])
    c.hline(19, 28, 8, rt[1])
    # 4px-deep 3/4 elliptical chimney cap (y=1..4)
    c.ellipse_fill(23.5, 2.5, 4.0, 1.8, st[1])
    c.ellipse_fill(23.5, 2.5, 2.8, 1.0, ku[0])
    c.ellipse_ring(23.5, 2.5, 3.8, 1.7, cw[4], 0.72)

    # 2. Tiled wood-fired terracotta mosaic dome (cx=23.5, cy=25, rx=19.5, ry=19) -> y=6..25
    cx, cy, rx, ry = 23.5, 25.0, 19.5, 19.0
    for y in range(6, 26):
        for x in range(4, 44):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.90:
                    c.p(x, y, br[0])
                else:
                    # 3D sphere lighting from top-left (-0.45, -0.55)
                    lit = -dx * 0.55 - dy * 0.65
                    # Staggered mosaic brick tile courses
                    row = (y - 6) // 3
                    seam_y = ((y - 6) % 3) == 0
                    seam_x = ((x + (row % 2) * 3) % 5) == 0
                    if seam_y or seam_x:
                        col = br[2] if lit > 0.05 else br[1]
                    else:
                        if lit > 0.42:
                            col = rt[5] if (x + row) % 2 == 0 else br[5]
                        elif lit > 0.15:
                            col = br[4] if (x + row) % 3 != 0 else rt[4]
                        elif lit > -0.15:
                            col = br[3]
                        else:
                            col = br[2] if lit > -0.35 else br[1]
                    c.p(x, y, col)

    # 3. Deep Class-A 3/4 stone hearth slab & front apron (x=2..45, y=24..30 -> 7px deep!)
    c.rect(2, 24, 45, 29, stn[4])
    c.box_outline(2, 24, 45, 30, stn[0])
    for y in range(25, 29):
        for x in range(3, 45):
            col = stn[5] if x < 28 else stn[4]
            if (x + y * 3) % 11 == 0:
                col = stn[6] if x < 30 else stn[3]
            c.p(x, y, col)
    # Stone hearth bullnose front lip (y=29..30) + eave shadow (y=31)
    c.hline(3, 44, 29, stn[6])
    c.hline(3, 44, 30, stn[3])

    # 4. Keystone arched firebrick oven mouth (x=13..34, y=14..26)
    for y in range(14, 27):
        for x in range(13, 35):
            dx = (x - 23.5) / 10.5
            dy = (y - 25.0) / 11.0 if y < 25 else 0.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.66:
                    # Alternating stone & firebrick keystone voussoirs
                    ang_idx = int((dx + 1.2) * 5) + (y // 2)
                    col = cr[4] if ang_idx % 2 == 0 else stn[3]
                    if d2 > 0.88:
                        col = br[0]
                    c.p(x, y, col)
                else:
                    # Blazing dark oven chamber interior
                    c.p(x, y, dw[0])

    # Oven hearth floor inside mouth (x=16..31, y=24..26) with warm fire glow!
    c.rect(16, 24, 31, 26, rt[2])
    c.hline(17, 30, 25, orng[3])

    # Roaring wood fire inside left-back of oven chamber (x=17..23, y=18..25)
    flames = [
        (17, 24, wd[1]), (18, 24, dw[2]), (19, 24, rd[4]), (20, 24, orng[5]),
        (17, 23, rd[3]), (18, 23, orng[4]), (19, 23, yl[5]), (20, 23, yl[4]), (21, 23, orng[4]),
        (18, 22, orng[5]), (19, 22, yl[5]), (20, 22, wh[6]), (21, 22, yl[4]), (22, 22, rd[4]),
        (18, 21, rd[4]), (19, 21, orng[5]), (20, 21, yl[5]), (21, 21, orng[4]),
        (19, 20, orng[4]), (20, 20, yl[4]), (20, 19, rd[4]),
    ]
    for fx, fy, fc in flames:
        c.p(fx, fy, fc)

    # Bubbling Margherita pizza baking inside right side of hearth (x=24..30, y=23..25)
    c.ellipse_fill(27, 24.3, 3.3, 1.4, cr[4])
    c.ellipse_fill(27, 24.3, 2.3, 0.9, rd[3])
    c.p(26, 24, wh[6])  # mozzarella
    c.p(28, 24, wh[6])
    c.p(27, 24, fg[5])  # fresh basil leaf

    # 5. Lower masonry brick pedestal with vertical walls (x=3..44, y=31..45)
    c.rect(3, 31, 44, 45, br[2])
    c.box_outline(3, 31, 44, 45, br[0])
    # Brick courses on left & right piers
    for y in range(32, 45):
        row = y // 2
        for x in range(4, 44):
            if (y % 2) == 0 or ((x + (row % 2) * 3) % 6) == 0:
                c.p(x, y, br[1])
            else:
                c.p(x, y, br[3] if x < 24 else br[2])
    # Eave shadow right under hearth slab (y=31)
    c.hline(3, 44, 31, br[0])

    # Recessed firewood alcove under oven (x=11..36, y=33..44) packed with split oak logs!
    c.rect(11, 33, 36, 44, dw[0])
    c.box_outline(11, 33, 36, 44, stn[1])
    c.hline(11, 36, 33, stn[2])
    # Stacked round split firewood log ends (3 rows of logs!)
    log_centers = [
        (14, 42), (18, 42), (22, 42), (26, 42), (30, 42), (34, 42),
        (16, 39), (20, 39), (24, 39), (28, 39), (32, 39),
        (14, 36), (18, 36), (22, 36), (27, 36), (31, 36),
    ]
    for lx, ly in log_centers:
        c.ellipse_fill(lx, ly, 1.9, 1.5, wd[2])
        c.rect(lx - 1, ly - 1, lx + 1, ly, cd[4])
        c.p(lx, ly, cd[5])
        c.p(lx - 1, ly + 1, wd[3])

    # Stone base plinth (y=44..45)
    c.hline(4, 43, 44, stn[4])
    c.hline(3, 44, 45, stn[1])

    # 6. Long wooden pizza peel resting diagonally on right front (x=37..44, y=17..44)
    # Peel handle going straight into center of wooden paddle
    for i, y in enumerate(range(17, 37)):
        px = 39 + (i // 11)
        c.p(px, y, cd[5])
        c.p(px + 1, y, wd[2])
    # Wooden pizza peel paddle blade at bottom right (x=37..44, y=36..44)
    c.rect(38, 36, 43, 43, cd[4])
    c.box_outline(37, 36, 44, 44, wd[1], cut_corners=True)
    c.vline(38, 37, 43, cd[5])
    c.vline(43, 37, 43, wd[3])

    return c.save("mo2k-c06-pizza-oven-brick")


# ---------------------------------------------------------------------------
# 8. mo2k-c06-soup-kettle-com (32x32, Form Class A)
# Deep commercial stainless stockpot simmering milky bone broth over a heavy
# low gas burner with huge ladle.
# ---------------------------------------------------------------------------
def gen_soup_kettle_com() -> Path:
    c = Canvas(32, 32)
    st, ku, cw, cr, wh, yl, orng, bl, fg, rd = (
        R["steel"], R["kuro"], R["coolwhite"], R["cream"], R["white"],
        R["yellow"], R["orange"], R["blue"], R["foliage"], R["red"]
    )

    c.ground_shadow(3, 28, 30, 1)

    # Low heavy-duty commercial square gas stockpot stove base (x=3..28, y=18..29)
    c.stainless_legs([4, 25], 26, 29)
    c.box_outline(3, 18, 28, 27, st[0])
    # 3/4 burner top frame (y=18..22)
    c.brushed_steel_plane(4, 18, 27, 22, bright=False)
    c.rect(6, 19, 25, 22, ku[0])
    # Blue-and-orange gas flame ring glowing beneath stockpot!
    for fx in range(8, 24, 2):
        c.p(fx, 22, bl[5])
        c.p(fx + 1, 22, orng[5])
    # Front stainless burner apron (y=23..27) with heavy red/brass dual gas valve
    c.hline(4, 27, 23, cw[4])
    c.brushed_steel_plane(4, 24, 27, 26, bright=False)
    c.rect(14, 24, 17, 26, ku[1])
    c.p(15, 25, rd[4])
    c.p(16, 25, yl[4])
    c.p(11, 25, orng[5])  # pilot sight

    # Giant cylindrical commercial stainless stockpot (x=6..25, y=4..21)
    # Cylindrical vertical shading + curved elliptical bottom (y=18..21)
    for y in range(7, 22):
        for x in range(6, 26):
            # Curved elliptical bottom cutoff
            if y >= 19:
                dx = (x - 15.5) / 10.0
                dy = (y - 18.5) / 3.2
                if dx * dx + dy * dy > 1.0:
                    continue
                if dx * dx + dy * dy > 0.78:
                    c.p(x, y, st[0])
                    continue
            if x == 6 or x == 25:
                col = st[0]
            elif x in (7, 8):
                col = st[3]
            elif x in (9, 10, 11):
                col = cw[5] if x == 10 else cw[4]  # specular cylindrical highlight!
            elif x in (12, 13, 14, 15):
                col = st[5]
            elif x in (16, 17, 18, 19):
                col = st[4]
            elif x in (20, 21, 22):
                col = st[2]
            else:
                col = st[3]  # subtle right-edge bounce light
            c.p(x, y, col)

    # Riveted heavy loop side handles (left x=3..6, right x=25..28, y=11..14)
    for hx0, hx1 in [(3, 5), (26, 28)]:
        c.box_outline(hx0, 11, hx1, 14, st[1])
        c.hline(hx0, hx1, 11, cw[4])
    c.p(8, 12, st[2])
    c.p(8, 14, st[2])
    c.p(23, 12, st[1])
    c.p(23, 14, st[1])

    # Deep 8px-tall 3/4 elliptical pot opening (cx=15.5, cy=7.0, rx=9.8, ry=3.8 -> y=3..11!)
    c.ellipse_fill(15.5, 7.0, 9.8, 3.8, st[0])
    c.ellipse_fill(15.5, 7.0, 8.8, 3.1, st[3])
    # Simmering milky ivory bone broth inside pot (y=5..10)
    c.ellipse_fill(15.5, 7.4, 8.0, 2.5, cr[5])
    c.ellipse_fill(15.0, 7.4, 6.2, 1.8, wh[5])
    # Simmer bubbles, golden marrow droplets & green leek slices
    broth_details = [
        (11, 7, yl[4]), (12, 8, wh[6]), (14, 7, cr[6]), (15, 8, fg[5]),
        (16, 7, wh[6]), (13, 6, yl[4]), (18, 8, fg[4]), (20, 7, yl[4]),
        (14, 9, wh[6]), (17, 9, cr[4]),
    ]
    for bx, by, bc in broth_details:
        c.p(bx, by, bc)
    # Gleaming rolled stainless top rim ring
    c.ellipse_ring(15.5, 7.0, 9.5, 3.6, cw[5], 0.84)
    c.hline(11, 20, 10, cw[5])
    c.hline(10, 21, 11, st[1])

    # Huge hooked stainless soup ladle dipping into broth & resting up-right (x=16..27, y=1..8)
    c.ellipse_fill(18.0, 7.8, 2.4, 1.1, st[4])
    c.p(18, 8, wh[6])
    for i, (lx, ly) in enumerate([(20, 7), (21, 6), (22, 5), (23, 4), (24, 3), (25, 2), (26, 1)]):
        c.p(lx, ly, cw[5])
        c.p(lx + 1, ly, st[2])
    # Hooked ladle tip
    c.p(27, 2, st[1])
    c.p(27, 3, st[3])

    # Crisp steam wisps rising above simmering broth (y=1..3)
    for sx, sy, sc in [(10, 2, wh[6]), (11, 1, cw[4]), (15, 2, cw[5]), (16, 1, wh[6])]:
        c.p(sx, sy, sc)

    return c.save("mo2k-c06-soup-kettle-com")


# ---------------------------------------------------------------------------
# 9. mo2k-c06-salamander-grill (32x32, Form Class A)
# Brushed stainless upper infrared restaurant broiler/salamander glowing
# bright orange over gratin dishes.
# ---------------------------------------------------------------------------
def gen_salamander_grill() -> Path:
    c = Canvas(32, 32)
    st, ku, cw, orng, yl, rd, wh, cr, rt, fg = (
        R["steel"], R["kuro"], R["coolwhite"], R["orange"], R["yellow"],
        R["red"], R["white"], R["cream"], R["rooftile"], R["foliage"]
    )

    c.ground_shadow(2, 29, 30, 1)
    c.stainless_legs([3, 26], 27, 29)

    # Lower stainless chef prep counter base (x=2..29, y=17..28)
    c.box_outline(2, 17, 29, 28, st[0])
    # 5px-deep 3/4 counter deck (y=18..22) catching warm orange broiler reflection!
    c.brushed_steel_plane(3, 18, 28, 21, bright=True)
    c.rect(9, 19, 22, 21, cr[4])
    c.hline(11, 20, 19, yl[4])
    # Bullnose lip (y=22) + eave shadow (y=23) + stainless drawer fascia (y=24..27)
    c.hline(3, 28, 22, cw[5])
    c.hline(2, 29, 23, st[0])
    c.brushed_steel_plane(3, 24, 28, 27, bright=False)
    c.box_outline(5, 25, 15, 27, st[2])
    c.box_outline(17, 25, 26, 27, st[2])
    c.hline(9, 11, 26, ku[1])
    c.hline(20, 22, 26, ku[1])

    # Twin heavy stainless vertical support pillars mounting salamander (x=4..6, x=25..27, y=15..19)
    for px in (4, 25):
        c.rect(px, 15, px + 2, 19, st[3])
        c.vline(px, 15, 19, st[1])
        c.vline(px + 1, 15, 19, cw[4])

    # Upper Class-A Salamander Broiler Unit (x=3..28, y=2..16)
    c.box_outline(3, 2, 28, 16, st[0])
    # Deep 5px 3/4 horizontal brushed stainless top hood (y=3..7)
    c.brushed_steel_plane(4, 3, 27, 6, bright=True)
    # Heat exhaust louver slots on top plane
    for lx in (7, 12, 17, 22):
        c.hline(lx, lx + 2, 4, st[1])
        c.hline(lx, lx + 2, 5, st[3])
    # Bright front top edge (y=7) + upper control header (y=8..9)
    c.hline(4, 27, 7, cw[5])
    c.rect(4, 8, 27, 9, st[3])
    c.p(6, 8, rd[4])    # red power rocker
    c.p(9, 8, ku[1])    # heat dial
    c.p(24, 8, orng[5]) # heat lamp
    c.hline(12, 20, 8, ku[1])  # black insulated pull-down bar

    # Open glowing infrared broiler cavity (x=5..26, y=10..15)
    c.rect(5, 10, 26, 15, rd[1])
    # Blazing upper infrared ceramic elements (y=10..11)
    for x in range(6, 26):
        c.p(x, 10, yl[5] if x % 2 == 0 else orng[5])
        c.p(x, 11, orng[4] if x % 3 != 0 else rd[4])
    # Warm radiant orange backglow (y=12..13)
    c.rect(6, 12, 25, 13, orng[2])

    # Slide-out chrome broiler wire rack (y=15) holding 2 sizzling oval gratin dishes!
    c.hline(5, 26, 15, cw[5])
    for gx in (10, 21):
        # White ceramic oval au-gratin dish with golden-brown bubbling cheese crust
        c.ellipse_fill(gx, 13.8, 3.6, 1.5, wh[5])
        c.hline(gx - 3, gx + 3, 14, wh[6])
        c.hline(gx - 2, gx + 2, 13, yl[4])
        c.p(gx - 1, 13, orng[4])
        c.p(gx + 1, 13, rt[3])  # broiled cheese spot!
        c.p(gx, 12, yl[5])
        c.p(gx, 13, fg[4])      # parsley dot

    return c.save("mo2k-c06-salamander-grill")


# ---------------------------------------------------------------------------
# 10. mo2k-c06-pass-heatlamp (48x32, Form Class B)
# Stainless restaurant kitchen pass counter under dual hanging copper heat
# lamps holding plated gourmet dishes & order tickets.
# ---------------------------------------------------------------------------
def gen_pass_heatlamp() -> Path:
    c = Canvas(48, 32)
    st, ku, cw, rt, orng, yl, rd, wh, cr, wd, fg = (
        R["steel"], R["kuro"], R["coolwhite"], R["rooftile"], R["orange"],
        R["yellow"], R["red"], R["white"], R["cream"], R["wood"], R["foliage"]
    )

    c.ground_shadow(2, 45, 30, 1)
    c.stainless_legs([4, 23, 41], 28, 29)

    # Lower Class-A commercial stainless pass counter & heated plate cabinet (x=2..45, y=11..28)
    c.box_outline(2, 11, 45, 28, st[0])
    # Deep 8px 3/4 horizontal stainless pass counter top (y=12..19)
    c.brushed_steel_plane(3, 12, 44, 18, bright=True)

    # Warm golden pools of light on stainless deck beneath the two copper heat lamps (cx=16, cx=31)
    for lcx in (16, 31):
        c.ellipse_fill(lcx, 15.5, 6.5, 2.6, cr[4])
        c.ellipse_fill(lcx, 15.5, 4.5, 1.8, cr[5])

    # 3 Plated Gourmet Dishes on crisp white porcelain ovals across the pass!
    # Dish 1 (Left, cx=12, cy=15.5): Seared steak entree, red wine reduction, mash & asparagus
    c.ellipse_fill(12, 15.8, 4.4, 2.2, wh[3])
    c.ellipse_fill(12, 15.4, 4.0, 1.9, wh[6])
    c.rect(10, 15, 12, 16, wd[2])  # steak
    c.p(11, 15, rd[3])             # demi-glace
    c.p(13, 15, yl[5])             # mash
    c.p(14, 15, fg[4])             # greens
    c.p(13, 16, fg[5])

    # Dish 2 (Center, cx=23, cy=15.5): Golden saffron pasta/risotto with tomato & basil
    c.ellipse_fill(23, 15.8, 4.2, 2.1, wh[3])
    c.ellipse_fill(23, 15.4, 3.8, 1.8, wh[6])
    c.ellipse_fill(23, 15.3, 2.4, 1.1, yl[4])
    c.p(23, 15, rd[4])
    c.p(22, 15, yl[5])
    c.p(24, 15, fg[5])

    # Dish 3 (Right, cx=33, cy=15.5): Crispy golden fish/cutlet with lemon wedge & herb salad
    c.ellipse_fill(33, 15.8, 4.4, 2.2, wh[3])
    c.ellipse_fill(33, 15.4, 4.0, 1.9, wh[6])
    c.rect(31, 15, 34, 16, orng[4])
    c.p(32, 15, yl[4])
    c.p(35, 15, yl[5])  # lemon
    c.p(34, 16, fg[5])

    # Shiny chrome service bell on far right of pass (x=40..42, y=15..17)
    c.rect(40, 16, 42, 17, ku[1])
    c.rect(40, 15, 42, 16, cw[5])
    c.p(41, 14, st[4])

    # Front stainless bullnose lip (y=19..20) + eave shadow (y=21)
    c.hline(3, 44, 19, cw[5])
    c.hline(3, 44, 20, st[4])
    c.hline(2, 45, 21, st[0])

    # Lower stainless warming cabinet (y=22..27): open warm plate cubby on left + sliding doors
    c.brushed_steel_plane(3, 22, 44, 27, bright=False)
    # Left plate cubby (x=5..14, y=23..27) holding two stacks of white porcelain plates
    c.rect(5, 23, 14, 27, ku[1])
    for px in (6, 11):
        c.rect(px, 24, px + 2, 27, wh[5])
        c.hline(px, px + 2, 24, wh[6])
        c.hline(px, px + 2, 26, wh[3])
    # Sliding stainless warming doors on center-right (x=16..42, y=23..27)
    c.box_outline(16, 23, 29, 27, st[2])
    c.box_outline(30, 23, 42, 27, st[2])
    c.vline(27, 24, 26, ku[1])
    c.vline(32, 24, 26, ku[1])

    # Class-B Slim Upper Gantry Frame & Ticket Rail (slender 2px stainless posts & top rail!)
    # Left & right tubular stainless gantry posts (x=4..5, x=42..43, y=2..14)
    for gx in (4, 42):
        c.vline(gx, 2, 14, st[1])
        c.vline(gx + 1, 2, 14, cw[5])
        c.hline(gx - 1, gx + 2, 14, st[2])

    # Slim 2px stainless overhead pass bar & order-ticket clip rail (x=3..44, y=2..3)
    c.hline(3, 44, 1, st[0])
    c.hline(3, 44, 2, cw[5])
    c.hline(3, 44, 3, st[2])

    # Hanging paper order tickets / chits clipped along the rail!
    tickets = [(7, wh[6], 7), (10, cr[5], 6), (22, wh[6], 7), (36, wh[6], 7), (39, yl[5], 6)]
    for tx, tcol, ty1 in tickets:
        c.rect(tx, 3, tx + 1, ty1, tcol)
        c.p(tx, 3, st[4])  # clip ball
        c.p(tx, 5, st[3])  # tiny printed line
        if ty1 >= 7:
            c.p(tx + 1, 6, rd[3])

    # Dual suspended burnished copper dome heat lamps (cx=16, cx=31, y=4..10)
    for lcx in (16, 31):
        # Braided cord + brass socket neck (y=4..5)
        c.p(lcx, 4, ku[1])
        c.hline(lcx - 1, lcx + 1, 5, rt[2])
        c.p(lcx, 5, orng[4])
        # Conical/domed burnished copper shade (y=6..9)
        for dy, hw in [(6, 2), (7, 3), (8, 4), (9, 4)]:
            for dx in range(-hw, hw + 1):
                x = lcx + dx
                if abs(dx) == hw:
                    col = rt[0]
                elif dx < -1:
                    col = orng[4]
                elif dx == -1:
                    col = yl[4]  # specular copper sheen!
                elif dx <= 1:
                    col = rt[4]
                else:
                    col = rt[2]
                c.p(x, dy, col)
        # Glowing infrared heat bulb underside at y=9..10!
        c.hline(lcx - 3, lcx + 3, 9, orng[5])
        c.hline(lcx - 2, lcx + 2, 9, yl[5])
        c.hline(lcx - 1, lcx + 1, 10, wh[6])

    return c.save("mo2k-c06-pass-heatlamp")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render clean 4x nearest-neighbor inspection contact sheet preview_4x.png."""
    cols = 5
    rows = 2
    cell_w, cell_h = 232, 236
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 34, 44, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(paths):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 22, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(44, 50, 64, 255),
            outline=(76, 86, 106, 255),
        )
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 8, y0 + 5), f"{idx + 1}. {p.stem[9:]} ({w}x{h})", fill=(232, 238, 248, 255))
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 22 + ((cell_h - 28) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))
    out = HERE / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    paths = [
        gen_wok_station_2b(),
        gen_teppan_grill_lg(),
        gen_deep_fryer_dbl(),
        gen_ramen_boiler_6(),
        gen_yakitori_grill(),
        gen_steamer_dimsum(),
        gen_pizza_oven_brick(),
        gen_soup_kettle_com(),
        gen_salamander_grill(),
        gen_pass_heatlamp(),
    ]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} pieces + {preview}")


if __name__ == "__main__":
    main()
