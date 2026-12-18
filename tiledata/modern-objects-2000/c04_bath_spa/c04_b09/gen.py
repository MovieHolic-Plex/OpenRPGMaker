#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 Carbon Medium generator for:
Batch c04_b09 — 욕실 배관·환기·난방·안전 10종 (Modern Objects 2,000)

Locked strictly to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
Form-Class A/B/C 3/4 top-down orthographic pixel art.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c04-bath-vent-fan (1x1 -> 16x16, Form-Class B)
#    Clean matte-white square bathroom exhaust fan and warm-air dryer grille
# ---------------------------------------------------------------------------
def draw_bath_vent_fan() -> Path:
    c = Canvas(1, 1)
    w, cw, st, ku, or_, yl, tl, pv = (
        P["white"],
        P["coolwhite"],
        P["steel"],
        P["kuro"],
        P["orange"],
        P["yellow"],
        P["teal"],
        P["pavement"],
    )

    # Wall drop shadow (bottom-right, top-left warm light)
    c.vline(14, 3, 13, pv[1])
    c.hline(3, 13, 14, pv[1])
    c.set(13, 14, pv[1])
    c.set(14, 13, pv[1])

    # Rounded-corner matte-white housing outline (x=1..13, y=1..13)
    c.hline(2, 12, 1, cw[0])
    c.hline(2, 12, 13, cw[0])
    c.vline(1, 2, 12, cw[0])
    c.vline(13, 2, 12, cw[0])
    c.set(2, 2, cw[0])
    c.set(12, 2, cw[0])
    c.set(2, 12, cw[0])
    c.set(12, 12, cw[0])

    # Interior fill base
    c.rect(2, 3, 12, 11, w[5])
    c.hline(3, 11, 2, w[6])  # Slim 2px Form-Class B 3/4 top bezel plane
    c.hline(3, 9, 3, w[6])   # Front top highlight edge
    c.hline(10, 12, 3, w[5])
    c.hline(3, 11, 12, cw[4])
    c.vline(12, 3, 11, cw[4])

    # Upper PTC warm-air heater vent slot (x=3..10, y=4..5) + LED indicators
    c.hline(3, 9, 4, ku[1])
    c.set(4, 4, or_[3])
    c.set(5, 4, or_[4])
    c.set(6, 4, yl[4])
    c.set(7, 4, or_[4])
    c.set(8, 4, or_[2])
    c.hline(3, 9, 5, cw[3])
    c.hline(4, 8, 5, w[5])  # Angled warm-air louver blade

    # Status LEDs on right control patch (x=11)
    c.set(11, 4, or_[4])  # Heater active amber LED
    c.set(11, 5, tl[4])   # Vent fan green-teal LED

    # Center divider rib (y=6)
    c.hline(2, 9, 6, w[6])
    c.hline(10, 12, 6, w[4])

    # Main square exhaust intake louver grille (x=3..11, y=7..11)
    c.rect(3, 7, 11, 11, cw[3])
    for gy in (7, 9, 11):
        c.hline(4, 10, gy, w[5])
        c.set(4, gy, w[6])
    for gy in (8, 10):
        c.hline(4, 10, gy, st[1])
        c.set(5, gy, cw[1])
        c.set(9, gy, cw[1])

    # Subtle central turbine fan hub visible behind louver center (x=6..8, y=8..10)
    c.rect(6, 8, 8, 10, cw[4])
    c.set(6, 8, w[6])
    c.set(7, 8, w[5])
    c.set(6, 9, w[5])
    c.set(7, 9, w[6])
    c.set(8, 10, cw[2])

    return c.save("mo2k-c04-bath-vent-fan")


# ---------------------------------------------------------------------------
# 2. mo2k-c04-grab-bar-safety (2x1 -> 32x16, Form-Class C)
#    Sturdy brushed-stainless L-shaped wall-mounted accessibility safety grab bar
# ---------------------------------------------------------------------------
def draw_grab_bar_safety() -> Path:
    c = Canvas(2, 1)
    st, w, pv = P["steel"], P["white"], P["pavement"]

    # Cast shadow on bathroom wall (offset +2px right, +2px down to show 3D wall standoff)
    c.hline(6, 27, 13, pv[1])
    c.hline(7, 28, 14, pv[2])
    c.vline(28, 3, 13, pv[1])
    c.vline(29, 4, 13, pv[2])

    # 1) Left Wall-Mounting Circular Escutcheon Flange (x=2..6, y=7..12) sitting flush on wall
    c.hline(3, 5, 7, st[0])
    c.hline(3, 5, 12, st[0])
    c.vline(2, 8, 11, st[0])
    c.vline(6, 8, 11, st[1])
    c.rect(3, 8, 5, 11, st[4])
    c.set(3, 8, w[6])
    c.set(4, 8, st[6])
    c.set(3, 9, st[6])
    c.set(5, 11, st[2])

    # 2) Top Wall-Mounting Circular Escutcheon Flange (x=22..27, y=1..5) sitting flush on wall
    c.hline(23, 26, 1, st[0])
    c.hline(23, 26, 5, st[1])
    c.vline(22, 2, 4, st[0])
    c.vline(27, 2, 4, st[0])
    c.rect(23, 2, 26, 4, st[4])
    c.set(23, 2, w[6])
    c.set(24, 2, st[6])
    c.set(23, 3, st[6])
    c.set(26, 4, st[2])

    # 3) Corner Wall Standoff Post tucked cleanly behind the L-bend (x=22..23, y=7..8)
    c.set(22, 7, st[0])
    c.set(23, 7, st[5])
    c.set(22, 8, st[3])

    # Protruding Horizontal Brushed-Stainless Grab Rail (x=5..25, y=8..12)
    c.hline(6, 23, 8, st[1])    # Top dark steel contour
    c.hline(5, 25, 9, st[6])    # Upper cylinder highlight
    c.hline(6, 13, 9, w[6])     # Warm top-left gleam
    c.hline(5, 25, 10, st[5])   # Mid brushed steel cylinder
    c.hline(5, 25, 11, st[3])   # Lower cylinder core shadow
    c.hline(5, 25, 12, st[0])   # Bottom dark steel outline
    c.vline(4, 9, 11, st[1])    # Collar seam where bar meets left flange

    # Textured anti-slip knurled stainless grip zone on horizontal span (x=9..19)
    for gx in (9, 11, 13, 17, 19):
        c.set(gx, 9, st[5])
        c.set(gx, 10, st[3])
        c.set(gx, 11, st[2])

    # Protruding Vertical Brushed-Stainless Grab Rail (x=23..27, y=3..11)
    c.vline(23, 4, 8, st[1])    # Left dark steel contour
    c.vline(24, 3, 10, st[6])   # Left cylinder highlight
    c.vline(24, 5, 8, w[6])     # Specular gleam
    c.vline(25, 3, 10, st[5])   # Center brushed body
    c.vline(26, 3, 11, st[3])   # Right cylinder core shadow
    c.vline(27, 4, 11, st[0])   # Right dark steel outline
    c.hline(24, 26, 3, st[1])   # Collar seam where bar projects out from top flange

    # Knurled grip ribs on vertical grab section (y=6, 8)
    for gy in (6, 8):
        c.set(24, gy, st[5])
        c.set(25, gy, st[3])
        c.set(26, gy, st[2])

    # Smooth 90-degree rounded elbow bend at (x=23..27, y=8..12)
    c.set(23, 8, st[1])
    c.set(24, 9, w[6])
    c.set(25, 9, st[5])
    c.set(25, 10, st[5])
    c.set(26, 10, st[3])
    c.set(26, 11, st[2])
    c.set(27, 11, st[0])
    c.set(26, 12, st[0])
    c.set(27, 12, TRANSPARENT)

    return c.save("mo2k-c04-grab-bar-safety")


# ---------------------------------------------------------------------------
# 3. mo2k-c04-shower-chair-care (1x1 -> 16x16, Form-Class C)
#    Clean white perforated ergonomic bath/shower seat on aluminum legs with rubber tips
# ---------------------------------------------------------------------------
def draw_shower_chair_care() -> Path:
    c = Canvas(1, 1)
    w, cw, st, ku, tl, pv = (
        P["white"],
        P["coolwhite"],
        P["steel"],
        P["kuro"],
        P["teal"],
        P["pavement"],
    )

    # Ground contact shadows beneath the 4 angled feet (back higher, front lower)
    c.hline(3, 6, 12, pv[2])
    c.hline(9, 12, 12, pv[2])
    c.hline(2, 13, 14, pv[1])
    c.hline(3, 5, 15, pv[0])
    c.hline(10, 13, 15, pv[0])

    # Back aluminum legs (recessed & darker in 3/4 depth, ending at y=12)
    c.vline(4, 7, 11, st[0])
    c.vline(5, 7, 11, st[3])
    c.vline(10, 7, 11, st[3])
    c.vline(11, 7, 11, st[0])
    # Back anti-slip rubber tips (y=11..12)
    c.rect(4, 11, 5, 12, ku[2])
    c.rect(10, 11, 11, 12, ku[2])

    # Aluminum H-frame cross-brace bar (y=10)
    c.hline(4, 11, 10, st[4])
    c.hline(5, 10, 11, st[1])

    # Front angled tubular aluminum legs (brighter & lower in 3/4 depth, ending at y=14)
    # Front-left leg
    c.set(3, 7, st[0])
    c.set(4, 7, st[5])
    c.set(2, 8, st[0])
    c.set(3, 8, w[6])
    c.set(4, 8, st[4])
    for ly in range(9, 13):
        c.set(2, ly, st[0])
        c.set(3, ly, st[6] if ly < 11 else st[5])
        c.set(4, ly, st[2])
    # Front-left flared non-slip rubber suction foot (y=13..14)
    c.rect(1, 13, 4, 14, ku[1])
    c.set(2, 13, tl[2])
    c.set(3, 13, ku[3])

    # Front-right leg
    c.set(11, 7, st[4])
    c.set(12, 7, st[0])
    c.set(11, 8, st[5])
    c.set(12, 8, st[3])
    c.set(13, 8, st[0])
    for ly in range(9, 13):
        c.set(11, ly, st[2])
        c.set(12, ly, st[5])
        c.set(13, ly, st[0])
    # Front-right flared non-slip rubber suction foot (y=13..14)
    c.rect(11, 13, 14, 14, ku[1])
    c.set(12, 13, tl[2])
    c.set(13, 13, ku[2])

    # Ergonomic molded white saddle seat (x=1..14, y=1..7 -> 4px 3/4 top plane y=2..5!)
    c.hline(3, 12, 1, cw[0])
    c.set(2, 2, cw[0])
    c.set(13, 2, cw[0])
    c.vline(1, 3, 5, cw[0])
    c.vline(14, 3, 5, cw[0])
    c.set(2, 6, cw[0])
    c.set(13, 6, cw[0])
    c.hline(3, 12, 7, cw[0])

    # 3/4 Top Seat Plane (y=2..5) — slightly raised side wings + concave center
    c.hline(3, 12, 2, w[5])
    c.hline(4, 8, 2, w[6])
    c.rect(2, 3, 13, 5, w[5])
    # Raised ergonomic side bolsters
    c.rect(2, 3, 4, 5, w[6])
    c.rect(11, 3, 13, 4, w[5])
    c.set(12, 5, cw[4])
    # Concave center saddle shading
    c.rect(5, 3, 10, 5, cw[5])
    c.hline(5, 9, 5, w[5])

    # Side hand-grip slots + central drainage perforation holes
    c.set(3, 4, cw[1])
    c.set(12, 4, cw[1])
    for hx, hy in ((6, 3), (8, 3), (10, 3), (5, 4), (7, 4), (9, 4)):
        c.set(hx, hy, cw[1])

    # Crisp 1px bright front seat lip (y=6) + seat thickness bevel
    c.hline(3, 10, 6, w[6])
    c.hline(11, 12, 6, cw[4])

    return c.save("mo2k-c04-shower-chair-care")


# ---------------------------------------------------------------------------
# 4. mo2k-c04-water-heater-tank (1x2 -> 16x32, Form-Class A)
#    Cylindrical white wall/floor electric storage water heater tank with temp dial & copper valves
# ---------------------------------------------------------------------------
def draw_water_heater_tank() -> Path:
    c = Canvas(1, 2)
    w, cw, st, ku, or_, yl, rd, bl, nv, pv = (
        P["white"],
        P["coolwhite"],
        P["steel"],
        P["kuro"],
        P["orange"],
        P["yellow"],
        P["red"],
        P["blue"],
        P["navy"],
        P["pavement"],
    )

    # Wall/floor cast shadow on right and base
    c.vline(14, 5, 25, pv[1])
    c.hline(4, 13, 30, pv[1])
    c.hline(5, 12, 31, pv[0])

    # Lower copper hot & cold water pipes + shutoff valves (y=24..30)
    # Left Hot Pipe (x=5..6)
    c.vline(4, 26, 29, or_[0])
    c.vline(5, 25, 30, or_[4])
    c.vline(6, 25, 30, or_[2])
    c.hline(5, 6, 26, rd[3])  # Red hot-water collar
    # Hot mixing valve wheel (x=3..5, y=27..28)
    c.set(3, 27, rd[1])
    c.set(4, 27, rd[4])
    c.set(3, 28, rd[2])
    c.set(4, 28, yl[4])

    # Right Cold Pipe (x=9..10)
    c.vline(9, 25, 30, or_[4])
    c.vline(10, 25, 30, or_[2])
    c.vline(11, 26, 29, or_[0])
    c.hline(9, 10, 26, bl[3])  # Blue cold-water collar
    # Cold shutoff valve wheel (x=10..12, y=27..28)
    c.set(11, 27, bl[4])
    c.set(12, 27, bl[1])
    c.set(11, 28, yl[4])
    c.set(12, 28, bl[2])

    # Center drain plug
    c.set(7, 25, st[4])
    c.set(8, 25, st[2])
    c.set(7, 26, st[1])
    c.set(8, 26, st[1])

    # Wall mounting bracket tabs peeking on left & right at y=13..15
    c.vline(1, 13, 15, st[1])
    c.vline(14, 13, 15, st[0])

    # Side brass T&P safety pressure relief valve on right (x=13..14, y=9..12)
    c.set(14, 9, yl[4])
    c.set(14, 10, or_[3])
    c.set(14, 11, or_[2])
    c.set(14, 12, or_[0])

    # Cylindrical Tank Body (x=2..13, y=4..24)
    col_ramp = {
        3: cw[5],
        4: w[6],
        5: w[6],
        6: w[5],
        7: w[5],
        8: cw[5],
        9: cw[5],
        10: cw[4],
        11: cw[2],
        12: cw[1],
    }
    for ty in range(5, 24):
        c.set(2, ty, cw[0])
        c.set(13, ty, cw[0])
        for tx in range(3, 13):
            c.set(tx, ty, col_ramp[tx])

    # Rounded Elliptical Bottom Skirt Seam (y=23..25)
    c.set(2, 24, TRANSPARENT)
    c.set(13, 24, TRANSPARENT)
    c.set(3, 24, cw[0])
    c.set(12, 24, cw[0])
    for tx in range(4, 12):
        c.set(tx, 24, cw[2] if tx > 8 else cw[4])
    c.hline(4, 11, 25, cw[0])

    # Form-Class A Elliptical 3/4 Top Cap (y=1..6 -> full 5px tall rounded ellipse!)
    c.hline(5, 10, 1, cw[0])
    c.set(3, 2, cw[0])
    c.set(4, 2, cw[0])
    c.hline(5, 10, 2, w[6])
    c.set(11, 2, cw[0])
    c.set(12, 2, cw[0])

    c.set(2, 3, cw[0])
    c.hline(3, 9, 3, w[6])
    c.hline(10, 11, 3, w[5])
    c.set(12, 3, cw[4])
    c.set(13, 3, cw[0])

    c.set(2, 4, cw[0])
    c.hline(3, 8, 4, w[6])
    c.hline(9, 10, 4, w[5])
    c.hline(11, 12, 4, cw[4])
    c.set(13, 4, cw[0])

    # Curved elliptical front rim highlight (y=4..5) + curved elliptical cap seam (y=5..6)
    c.set(3, 4, w[6])
    c.set(12, 4, cw[3])
    c.set(3, 5, cw[3])
    c.set(4, 5, cw[4])
    c.hline(5, 9, 5, w[6])
    c.set(10, 5, w[5])
    c.set(11, 5, cw[2])
    c.set(12, 5, cw[1])
    c.hline(5, 8, 6, cw[3])
    c.hline(9, 10, 6, cw[2])

    # Top dielectric hot/cold nipple bosses on top ellipse cap
    c.set(5, 2, rd[3])
    c.set(5, 3, st[5])
    c.set(10, 2, bl[3])
    c.set(10, 3, st[4])

    # Upper sleek brand badge (x=6..9, y=9..10)
    c.rect(6, 9, 9, 10, nv[3])
    c.set(6, 9, bl[4])
    c.set(7, 9, w[6])

    # Lower Thermostat & Temperature Dial Module (x=5..10, y=15..20)
    c.rect(5, 15, 10, 20, ku[1])
    c.hline(6, 9, 15, ku[3])
    # Circular white analog/digital temp dial (x=6..9, y=16..18)
    c.rect(6, 16, 9, 18, w[6])
    c.set(6, 17, bl[4])   # Cool range arc
    c.set(9, 17, rd[3])   # Hot range arc
    c.set(7, 17, ku[1])   # Dial needle pivot
    c.set(8, 16, rd[4])   # Pointer pointing warm
    # Heating active pilot LED + rotary knob below
    c.set(6, 19, or_[4])  # Amber heating LED
    c.set(7, 19, rd[4])   # Warm glow dot
    c.set(9, 19, st[5])   # Temp adjust knob

    return c.save("mo2k-c04-water-heater-tank")


# ---------------------------------------------------------------------------
# 5. mo2k-c04-soap-disp-wall (1x1 -> 16x16, Form-Class B)
#    Triple clear-and-black wall-mounted hotel shower pump dispensers
# ---------------------------------------------------------------------------
def draw_soap_disp_wall() -> Path:
    c = Canvas(1, 1)
    ku, st, gl, w, cw, or_, cr, tl, pv = (
        P["kuro"],
        P["steel"],
        P["glass"],
        P["white"],
        P["coolwhite"],
        P["orange"],
        P["cream"],
        P["teal"],
        P["pavement"],
    )

    # Wall cast shadow (x=14, y=14)
    c.vline(14, 3, 13, pv[0])
    c.hline(2, 14, 14, pv[0])

    # Unified matte-black wall bracket backplate (x=1..13, y=2..12)
    c.rect(1, 2, 13, 12, ku[0])
    c.hline(2, 12, 2, ku[2])

    # Three hotel dispenser bottles:
    # 1: Shampoo (amber honey) at x=2..4
    # 2: Conditioner (pearl cream) at x=6..8
    # 3: Body wash (eucalyptus teal) at x=10..12
    bottles = [
        (2, [or_[5], or_[4], or_[2]], cr[4]),
        (6, [w[6], cr[5], cr[3]], cw[3]),
        (10, [tl[5], tl[4], tl[2]], tl[5]),
    ]

    for bx, liq, lbl_r in bottles:
        # Matte-black 3/4 locking cap (y=1..3)
        c.hline(bx, bx + 2, 1, ku[0])
        c.set(bx, 2, ku[4])
        c.set(bx + 1, 2, ku[3])
        c.set(bx + 2, 2, ku[2])
        c.set(bx, 3, ku[2])
        c.set(bx + 1, 3, ku[1])
        c.set(bx + 2, 3, ku[0])

        # Clear chamber top headspace (y=4) showing transparent reservoir
        c.set(bx, 4, gl[6])
        c.set(bx + 1, 4, gl[4])
        c.set(bx + 2, 4, gl[2])

        # Liquid fill inside clear cylinder (y=5..10)
        for by in range(5, 11):
            c.set(bx, by, liq[0])
            c.set(bx + 1, by, liq[1])
            c.set(bx + 2, by, liq[2])

        # Crisp minimalist white hotel label band (y=7..8)
        c.set(bx, 7, w[6])
        c.set(bx + 1, 7, w[5])
        c.set(bx, 8, w[5])
        c.set(bx + 1, 8, lbl_r)

        # Matte-black bottom pump collar + chrome push button & nozzle (y=11..13)
        c.set(bx, 11, ku[3])
        c.set(bx + 1, 11, ku[2])
        c.set(bx + 2, 11, ku[1])

        c.set(bx, 12, ku[1])
        c.set(bx + 1, 12, st[6])  # Chrome push bar
        c.set(bx + 2, 12, ku[0])

        c.set(bx + 1, 13, st[4])  # Chrome spout tip
        c.set(bx, 13, ku[0])
        c.set(bx + 2, 13, ku[0])

    return c.save("mo2k-c04-soap-disp-wall")


# ---------------------------------------------------------------------------
# 6. mo2k-c04-bath-shelf-glass (2x1 -> 32x16, Form-Class B)
#    Slim tempered-glass wall shelf with chrome guard rail holding skincare jars & facial foam
# ---------------------------------------------------------------------------
def draw_bath_shelf_glass() -> Path:
    c = Canvas(2, 1)
    gl, tl, st, w, cw, pk, or_, yl, ku, bl, cr, ti, pv = (
        P["glass"],
        P["teal"],
        P["steel"],
        P["white"],
        P["coolwhite"],
        P["pink"],
        P["orange"],
        P["yellow"],
        P["kuro"],
        P["blue"],
        P["cream"],
        P["tile"],
        P["pavement"],
    )

    # Wall cast shadow beneath glass shelf (y=13..14) with cool aqua glass refraction tint
    c.hline(3, 29, 13, ti[2])
    c.hline(4, 28, 14, cw[1])
    c.rect(4, 13, 6, 14, pv[1])
    c.rect(25, 13, 27, 14, pv[1])

    # Chrome wall-mount clamp brackets at back of shelf (x=4..6 and x=25..27)
    for cx in (4, 25):
        c.rect(cx, 7, cx + 2, 9, st[4])
        c.hline(cx, cx + 2, 7, st[0])
        c.set(cx, 8, w[6])
        c.set(cx + 1, 8, st[6])
        c.set(cx + 2, 8, st[2])

    # Slim tempered-glass shelf plane (x=2..29, y=8..12)
    c.hline(3, 28, 8, gl[2])   # Back wall-side edge
    c.rect(2, 9, 29, 11, gl[5])
    c.hline(3, 28, 9, gl[6])
    # Diagonal tempered-glass sheen streaks
    for sx in (5, 6, 14, 15, 23, 24):
        c.set(sx, 9, w[6])
        c.set(sx - 1, 10, w[6])
        c.set(sx - 2, 11, gl[6])
    # Signature polished emerald-aqua tempered-glass front edge (y=12)
    c.hline(2, 29, 12, tl[4])
    for gx in (5, 11, 19, 26):
        c.set(gx, 12, tl[5])
    c.vline(1, 9, 12, gl[1])
    c.vline(30, 9, 12, gl[1])
    c.hline(2, 29, 12, tl[3])
    c.hline(4, 24, 12, tl[4])

    # --- Skincare items sitting on the glass shelf (y=1..10) ---

    # Item 1 (x=6..10, y=1..9): Pastel blush facial foam cleanser squeeze tube
    c.hline(6, 10, 1, pk[1])    # Crimped top seal outline
    c.hline(6, 10, 2, pk[5])
    c.set(6, 2, w[6])
    c.rect(6, 3, 10, 7, pk[3])
    c.vline(6, 3, 7, pk[1])
    c.vline(10, 3, 7, pk[1])
    c.vline(7, 3, 7, pk[4])
    # Crisp white front label on tube
    c.rect(7, 4, 9, 6, w[6])
    c.set(8, 5, pk[3])
    # Flip-cap base at y=8..9
    c.rect(7, 8, 9, 9, w[5])
    c.set(7, 8, w[6])
    c.set(6, 8, cw[0])
    c.set(10, 8, cw[0])

    # Item 2 (x=12..15, y=2..9): Frosted aqua toner pump bottle
    c.hline(13, 15, 2, w[6])    # Pump nozzle head
    c.set(12, 2, cw[1])
    c.set(13, 3, st[6])         # Chrome pump neck
    c.set(14, 3, st[3])
    c.rect(12, 4, 15, 9, bl[4])
    c.vline(12, 4, 9, ti[1])
    c.vline(15, 4, 9, ti[1])
    c.vline(13, 4, 9, gl[6])
    c.set(13, 6, w[6])          # Minimalist label
    c.set(14, 6, w[5])
    c.set(13, 7, w[5])
    c.set(14, 7, cw[3])

    # Item 3 (x=17..20, y=3..9): Luxury amber serum dropper bottle
    c.rect(18, 3, 19, 4, ku[1])  # Black rubber pipette bulb
    c.set(18, 3, ku[3])
    c.hline(17, 20, 5, yl[4])    # Gold dropper collar
    c.set(17, 5, yl[2])
    c.set(18, 5, yl[5])
    c.rect(17, 6, 20, 9, or_[3])
    c.vline(17, 6, 9, or_[0])
    c.vline(20, 6, 9, or_[0])
    c.vline(18, 6, 9, or_[4])
    c.set(18, 7, cr[6])          # Tiny apothecary label
    c.set(19, 7, cr[4])
    c.set(18, 8, cr[5])

    # Item 4 (x=21..25, y=5..9): Round cream moisturizer jar with gold 3/4 lid
    c.hline(22, 24, 4, yl[1])
    c.hline(21, 25, 5, yl[4])    # Gold 3/4 top lid
    c.set(21, 5, yl[1])
    c.set(22, 5, yl[5])
    c.set(25, 5, yl[1])
    c.hline(21, 25, 6, yl[3])
    c.set(22, 6, yl[5])
    c.set(21, 6, yl[1])
    c.set(25, 6, yl[1])
    # Frosted cream jar body (y=7..9)
    c.rect(21, 7, 25, 9, w[5])
    c.vline(21, 7, 9, cw[0])
    c.vline(25, 7, 9, cw[0])
    c.vline(22, 7, 9, w[6])
    c.vline(24, 7, 9, cw[4])

    # --- Chrome Gallery Guard Rail running across the front (y=10) ---
    # Corner returns & end posts at x=2..3 and x=28..29
    c.vline(2, 8, 11, st[0])
    c.vline(3, 8, 11, st[5])
    c.vline(28, 8, 11, st[5])
    c.vline(29, 8, 11, st[0])
    # Front horizontal chrome guard bar passing cleanly in front of bottle bases!
    c.hline(3, 28, 10, st[6])
    for rx in (5, 6, 7, 15, 16, 24, 25):
        c.set(rx, 10, w[6])
    c.set(14, 11, st[3])  # Center support pin into glass

    return c.save("mo2k-c04-bath-shelf-glass")


# ---------------------------------------------------------------------------
# 7. mo2k-c04-floor-drain-tile (2x1 -> 32x16, Form-Class A)
#    Flat floor-layer brushed stainless linear shower trench drain grate flush in tile
# ---------------------------------------------------------------------------
def draw_floor_drain_tile() -> Path:
    c = Canvas(2, 1)
    st, cw, w, ku, gl, pv = (
        P["steel"],
        P["coolwhite"],
        P["white"],
        P["kuro"],
        P["glass"],
        P["pavement"],
    )

    # Outer beveled shower-floor tile surround slab (x=1..30, y=2..14)
    c.hline(2, 29, 2, pv[2])
    c.hline(2, 29, 13, pv[2])
    c.hline(2, 29, 14, pv[0])   # 1px 3/4 front slab thickness bevel
    c.vline(1, 3, 13, pv[2])
    c.vline(30, 3, 13, pv[1])

    # Porcelain wet-zone tile collar around trench drain (x=2..29, y=3..12)
    c.rect(2, 3, 29, 12, cw[3])
    c.hline(2, 29, 3, cw[4])    # Top-lit bevel on north tile edge
    c.vline(2, 3, 12, cw[4])
    c.hline(2, 29, 12, cw[2])
    # Subtle mitered shower slope & tile grout lines
    for gx in (10, 21):
        c.vline(gx, 3, 4, cw[1])
        c.vline(gx, 11, 12, cw[1])
    c.set(2, 3, cw[5])
    c.set(3, 4, cw[2])
    c.set(28, 4, cw[2])

    # Recessed Stainless Steel Linear Trench Channel (x=4..27, y=4..11)
    c.box_outline(4, 4, 27, 11, st[1])
    c.hline(4, 27, 4, st[0])    # Dark north outer lip
    c.hline(5, 26, 5, st[1])    # 1px 3/4 sunken channel wall shadow!
    c.hline(4, 27, 11, st[6])   # South rim catching top-left light
    c.vline(4, 5, 10, st[1])    # West sunken wall shadow
    c.vline(27, 5, 10, st[5])   # East lit inner lip

    # Brushed-Stainless Slotted Grate Insert (x=5..26, y=6..10)
    for gy in range(6, 11):
        for gx in range(5, 27):
            # Sleek diagonal brushed stainless sheen across grate
            diag = gx + gy
            if diag in (14, 15, 25, 26):
                col = w[6]
            elif diag in (12, 13, 16, 23, 24, 27):
                col = st[6]
            elif diag in (11, 17, 18, 22, 28):
                col = st[5]
            else:
                col = st[4]
            c.set(gx, gy, col)

    # Precision linear drainage slots (2 rows x 3 segments = 6 crisp dark water-trap slots)
    slot_spans = [(6, 10), (12, 19), (21, 25)]
    for sy in (7, 9):
        for sx0, sx1 in slot_spans:
            c.hline(sx0, sx1, sy, ku[0])
            c.set(sx0, sy, st[0])

    # Subtle water reflection glint down inside central sump trap
    c.set(15, 7, gl[3])
    c.set(16, 7, gl[4])
    c.set(15, 9, gl[2])

    return c.save("mo2k-c04-floor-drain-tile")


# ---------------------------------------------------------------------------
# 8. mo2k-c04-laundry-chute-bath (1x2 -> 16x32, Form-Class B)
#    Clean recessed stainless steel wall laundry-chute flap door with subtle handle
# ---------------------------------------------------------------------------
def draw_laundry_chute_bath() -> Path:
    c = Canvas(1, 2)
    st, w, ku, ti, pv = P["steel"], P["white"], P["kuro"], P["tile"], P["pavement"]

    # Wall drop shadow (right & bottom)
    c.vline(14, 4, 28, pv[1])
    c.hline(3, 14, 29, pv[1])

    # Outer brushed-stainless wall trim housing (x=1..13, y=2..28)
    c.box_outline(1, 2, 13, 28, st[0])

    # Form-Class B 3/4 Top Ledge of Wall Frame (y=3..4 -> 2px top + front highlight)
    c.hline(2, 12, 3, st[6])
    c.hline(3, 8, 3, w[6])
    c.hline(2, 9, 4, w[6])
    c.hline(10, 12, 4, st[5])

    # Left & Right 2px brushed stainless flange stiles + bottom sill
    for fy in range(5, 28):
        c.set(2, fy, st[6] if fy < 16 else st[5])
        c.set(3, fy, st[5] if fy < 16 else st[4])
        c.set(11, fy, st[4])
        c.set(12, fy, st[3])
    c.hline(2, 12, 26, st[6])   # Bottom inner frame sill catching light
    c.hline(2, 12, 27, st[4])

    # Four subtle corner mounting screws
    for sx, sy in ((2, 5), (12, 5), (2, 27), (12, 27)):
        c.set(sx, sy, st[2])

    # Recessed Chute Throat & Angled Bottom-Hinged Flap Door (x=4..10, y=5..25)
    c.hline(3, 11, 5, st[1])    # Inner frame top bevel
    c.hline(4, 10, 6, ku[1])    # Deep recessed chute soffit shadow
    c.hline(4, 10, 7, st[1])    # Upper flap recess shadow
    c.vline(3, 6, 25, st[1])    # Left inner alcove recess

    # Brushed-stainless flap door panel (x=4..10, y=8..24)
    for dy in range(8, 25):
        for dx in range(4, 11):
            diag = dx + dy
            if diag in (16, 17, 18):
                col = w[6]
            elif diag in (14, 15, 19, 20):
                col = st[6]
            elif diag in (12, 13, 21, 22, 23):
                col = st[5]
            else:
                col = st[4]
            c.set(dx, dy, col)

    # Door perimeter gap
    c.vline(10, 8, 24, st[2])

    # Sleek recessed horizontal finger-pull handle near top of flap (x=5..9, y=10..11)
    c.hline(5, 9, 10, ku[1])
    c.set(5, 10, st[1])
    c.hline(5, 9, 11, w[6])
    c.set(9, 11, st[6])

    # Subtle etched downward chute / laundry glyph in center (x=6..8, y=16..19)
    c.vline(7, 16, 18, ti[3])
    c.set(6, 18, ti[3])
    c.set(8, 18, ti[3])
    c.set(7, 19, ti[2])

    # Bottom barrel hinge knuckles (y=25)
    c.hline(4, 10, 25, st[1])
    c.set(4, 25, st[5])
    c.set(5, 25, st[3])
    c.set(9, 25, st[5])
    c.set(10, 25, st[3])

    return c.save("mo2k-c04-laundry-chute-bath")


# ---------------------------------------------------------------------------
# 9. mo2k-c04-first-aid-bath (1x1 -> 16x16, Form-Class A)
#    Crisp white enameled wall first-aid medicine box with bold red cross emblem
# ---------------------------------------------------------------------------
def draw_first_aid_bath() -> Path:
    c = Canvas(1, 1)
    w, cw, rd, st, pv = P["white"], P["coolwhite"], P["red"], P["steel"], P["pavement"]

    # Wall/drop shadow on right & bottom (x=14, y=15)
    c.vline(14, 2, 14, pv[1])
    c.hline(3, 14, 15, pv[1])

    # Strict Form-Class A rectangular box (x=2..13, y=0..14) — straight vertical sides!
    c.box_outline(2, 0, 13, 14, cw[0])

    # 4px deep 3/4 Top Horizontal Plane (y=1..3 + y=4 bright front edge = 4px!)
    c.rect(3, 1, 12, 3, w[5])
    c.hline(3, 9, 1, cw[5])
    c.hline(3, 10, 2, w[6])
    c.hline(10, 12, 3, cw[5])
    c.hline(3, 10, 4, w[6])     # 1px crisp bright front-top edge
    c.hline(11, 12, 4, w[5])

    # 1px eave / upper door recess shadow (y=5)
    c.hline(3, 12, 5, cw[2])

    # Front vertical enameled cabinet door (x=3..12, y=6..13 -> 8px tall!)
    c.rect(3, 6, 12, 13, w[5])
    c.rect(3, 6, 8, 10, w[6])   # Upper-left glossy enamel sheen
    c.vline(12, 7, 13, cw[4])
    c.hline(4, 12, 13, cw[4])

    # Left hinge knuckles (x=2) & Right chrome clasp latch (x=12..13)
    c.set(2, 7, st[2])
    c.set(2, 12, st[2])
    c.set(12, 9, st[6])
    c.set(12, 10, st[4])
    c.set(13, 9, st[2])
    c.set(13, 10, st[1])

    # Bold 6x6 Red Cross Emblem (x=5..10, y=7..12) with chunky 2px arms & 2x2 white corners!
    for cy in range(7, 13):
        for cx in range(5, 11):
            in_v = cx in (7, 8)
            in_h = cy in (9, 10)
            if in_v or in_h:
                if (cx == 7 and cy <= 9) or (cy == 9 and cx <= 7):
                    col = rd[4]
                elif cx == 10 or cy == 12:
                    col = rd[2]
                else:
                    col = rd[3]
                c.set(cx, cy, col)

    return c.save("mo2k-c04-first-aid-bath")


# ---------------------------------------------------------------------------
# 10. mo2k-c04-humidistat-panel (1x1 -> 16x16, Form-Class B)
#     Sleek matte-black flush wall digital thermostat & floor-heating controller with amber numbers
# ---------------------------------------------------------------------------
def draw_humidistat_panel() -> Path:
    c = Canvas(1, 1)
    ku, st, or_, yl, tl, gl, rd, pv = (
        P["kuro"],
        P["steel"],
        P["orange"],
        P["yellow"],
        P["teal"],
        P["glass"],
        P["red"],
        P["pavement"],
    )

    # Flush wall drop shadow (x=14, y=14)
    c.vline(14, 3, 13, pv[0])
    c.hline(3, 14, 14, pv[0])

    # Sleek square matte-black housing (x=2..13, y=2..13)
    c.box_outline(2, 2, 13, 13, ku[0])

    # Slim Form-Class B 3/4 top anodized bezel (y=3)
    c.hline(3, 9, 3, ku[4])
    c.hline(10, 12, 3, ku[3])
    c.set(3, 3, st[4])  # Subtle corner chamfer glint

    # Side & bottom slim metallic frame bevels
    c.vline(2, 3, 12, ku[1])
    c.hline(3, 12, 12, ku[2])

    # Deep obsidian OLED glass display (x=3..12, y=4..11)
    c.rect(3, 4, 12, 11, ku[0])
    # Subtle dark-glass diagonal sheen on top-left corner
    c.set(3, 4, ku[2])
    c.set(4, 4, ku[1])
    c.set(3, 5, ku[1])

    # Warm subtle OLED backlight halo around digits
    for hx, hy in ((7, 6), (7, 8), (5, 6), (5, 8), (9, 8)):
        c.set(hx, hy, or_[0])

    # Crisp 3x5 Amber Digital Temperature Readout: "24°"
    # Digit "2" at x=4..6, y=5..9
    digit_2 = [
        (4, 5), (5, 5), (6, 5),
                        (6, 6),
        (4, 7), (5, 7), (6, 7),
        (4, 8),
        (4, 9), (5, 9), (6, 9),
    ]
    for idx, (dx, dy) in enumerate(digit_2):
        c.set(dx, dy, yl[5] if dy == 5 and dx < 6 else (yl[4] if idx % 2 == 0 else or_[4]))

    # Digit "4" at x=8..10, y=5..9
    digit_4 = [
        (8, 5),         (10, 5),
        (8, 6),         (10, 6),
        (8, 7), (9, 7), (10, 7),
                        (10, 8),
                        (10, 9),
    ]
    for dx, dy in digit_4:
        c.set(dx, dy, yl[5] if (dx == 8 and dy == 5) else (yl[4] if dy <= 7 else or_[4]))

    # Degree symbol dot "°" at (11, 5)
    c.set(11, 5, yl[4])

    # Bottom smart status bar (y=11):
    # Cyan humidity droplet (x=4..5), warm floor-heating wave (x=7..8), touch +/- (x=10..11)
    c.set(4, 11, gl[5])
    c.set(5, 11, tl[4])
    c.set(7, 11, or_[4])
    c.set(8, 11, rd[3])
    c.set(10, 11, ku[4])
    c.set(11, 11, ku[5])

    return c.save("mo2k-c04-humidistat-panel")


# ---------------------------------------------------------------------------
# Render 4x QA Preview Sheet (checkerboard + 1x & 4x side-by-side cards)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c04-bath-vent-fan", "1. Vent/Heater (B)", draw_bath_vent_fan),
    ("mo2k-c04-grab-bar-safety", "2. Grab Bar (C)", draw_grab_bar_safety),
    ("mo2k-c04-shower-chair-care", "3. Shower Chair (C)", draw_shower_chair_care),
    ("mo2k-c04-water-heater-tank", "4. Water Heater (A)", draw_water_heater_tank),
    ("mo2k-c04-soap-disp-wall", "5. 3x Soap Disp (B)", draw_soap_disp_wall),
    ("mo2k-c04-bath-shelf-glass", "6. Glass Shelf (B)", draw_bath_shelf_glass),
    ("mo2k-c04-floor-drain-tile", "7. Trench Drain (A)", draw_floor_drain_tile),
    ("mo2k-c04-laundry-chute-bath", "8. Laundry Chute (B)", draw_laundry_chute_bath),
    ("mo2k-c04-first-aid-bath", "9. First-Aid Box (A)", draw_first_aid_bath),
    ("mo2k-c04-humidistat-panel", "10. Thermostat (B)", draw_humidistat_panel),
]


def render_preview(paths: list[tuple[str, str, Path]]) -> None:
    cols = 5
    rows = 2
    cell_w = 180
    cell_h = 180
    pad = 12
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (pid, label, path) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h

        draw.rectangle([ox + 3, oy + 3, ox + cell_w - 4, oy + cell_h - 4], fill=(46, 48, 64, 255), outline=(78, 82, 104, 255))

        sp = Image.open(path).convert("RGBA")
        up = sp.resize((sp.width * 4, sp.height * 4), Image.NEAREST)

        # Checkerboard behind 4x sprite
        cx0 = ox + (cell_w - up.width) // 2
        cy0 = oy + 26 + (130 - up.height) // 2
        chk = 8
        for cy in range(0, up.height, chk):
            for cx in range(0, up.width, chk):
                shade = (62, 65, 82, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (52, 55, 70, 255)
                draw.rectangle(
                    [cx0 + cx, cy0 + cy, min(cx0 + cx + chk - 1, cx0 + up.width - 1), min(cy0 + cy + chk - 1, cy0 + up.height - 1)],
                    fill=shade,
                )
        sheet.alpha_composite(up, (cx0, cy0))
        # Also composite 1x thumbnail in top-right corner of card
        sheet.alpha_composite(sp, (ox + cell_w - sp.width - 10, oy + 8))
        draw.text((ox + 8, oy + 8), label, fill=(235, 238, 245, 255))
        draw.text((ox + 8, oy + cell_h - 18), f"{sp.width}x{sp.height}", fill=(168, 174, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for pid, label, fn in ITEMS:
        out = fn()
        generated.append((pid, label, out))
    render_preview(generated)
    print(f"Generated {len(generated)} pieces into {PIECES_DIR} and preview {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
