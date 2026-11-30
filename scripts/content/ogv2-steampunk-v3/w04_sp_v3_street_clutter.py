#!/usr/bin/env python3
"""OGv2 Steampunk v3 Full-Spectrum Wave 04 (W04): Victorian Street Clutter & Sidewalk Curios.

Pure 1-Pass procedural pixel-art generator locked 100% to
`tiledata/steampunk-city/steampunk-fable-master.json` (`pv=0, av=0, pure_black=0`, ZERO text):
  1. sp-ogv2-v3-penny-farthing-duo.png    (32x32) - Cast-iron & brass rack with Crimson & Racing-Green Penny-Farthings
  2. sp-ogv2-v3-apothecary-vitrine.png    (32x32) - Beveled glass & walnut 3/4 skylight curio cabinet with glowing elixirs
  3. sp-ogv2-v3-barrel-organ-cart.png     (32x32) - Busker's burgundy velvet, walnut & brass mechanical crank barrel-organ cart
  4. sp-ogv2-v3-fruit-crate-display.png   (32x32) - Stepped two-tier greengrocer tilted crate stand with overflowing fruit & scale
  5. sp-ogv2-v3-pneumatic-post-pillar.png (16x32) - Cylindrical crimson Royal Pneumatic Post pillar box with cyan sight-tube
  6. sp-ogv2-v3-aframe-pub-sign.png       (16x32) - Angled 3/4 walnut & brass A-frame sandwich board with cog/tankard & lantern
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "tiledata" / "steampunk-city" / "steampunk-fable-master.json"
OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v3-fullspectrum" / "pieces"

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        ya = max(0, int(math.floor(cy - ry - 1)))
        yb = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        xa = max(0, int(math.floor(cx - rx - 1)))
        xb = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [p[1] for p in pts]
        ya = max(0, int(math.floor(min(ys))))
        yb = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(ya, yb + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i])))
                xb = min(self.w - 1, int(math.floor(xs[i + 1])))
                for x in range(xa, xb + 1):
                    self.px[x, y] = c


def _draw_high_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    foreground: bool = True,
) -> None:
    """Sculpt a 3/4 slightly foreshortened spoked brass Penny-Farthing high wheel."""
    brs = P["gilded_brass"]
    brz = P["antique_bronze"]
    slv = P["tarnished_silver"]
    soot = P["boiler_soot"]
    rx = r - 0.35
    ry = r + 0.25

    # Fine radial brass & silver wire spokes (leaving airy open space between spokes)
    spoke_c_hi = brs[9] if foreground else brz[7]
    spoke_c_lo = slv[7] if foreground else brz[4]
    for step in range(-r + 2, r - 1):
        if step == 0:
            continue
        c_v = spoke_c_hi if step < 0 else spoke_c_lo
        cv.dot(cx, cy + step, c_v)
        if abs(step) <= r - 2:
            cv.dot(cx + step, cy, spoke_c_hi if step < 0 else spoke_c_lo)
    diag = max(2, int(round((r - 2) * 0.68)))
    for step in range(-diag, diag + 1):
        if step == 0:
            continue
        cv.dot(cx + step, cy + step, spoke_c_lo if step > 0 else spoke_c_hi)
        cv.dot(cx + step, cy - step, spoke_c_hi if step < 0 else spoke_c_lo)

    # Outer rubber tire + inner gleaming brass felloe rim
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = math.hypot(nx, ny)
            if 0.89 <= d <= 1.07:
                # Rubber tire shaded by top-left daylight
                if x <= cx and y < cy - 1:
                    tc = soot[5] if foreground else soot[3]
                elif y >= cy + r - 2:
                    tc = soot[0]
                elif x > cx + 2:
                    tc = soot[1]
                else:
                    tc = soot[2]
                cv.dot(x, y, tc)
            elif 0.74 <= d < 0.89:
                # Inner brass rim ring
                if x <= cx and y <= cy:
                    rc = brs[11] if foreground else brs[8]
                elif y > cy + 2:
                    rc = brs[4] if foreground else brz[4]
                else:
                    rc = brs[8] if foreground else brz[6]
                cv.dot(x, y, rc)

    # Central brass hubcap
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, brs[7] if foreground else brz[6])
    cv.dot(cx - 1, cy - 1, brs[12] if foreground else brs[9])
    cv.dot(cx, cy, brs[13] if foreground else brs[10])
    cv.dot(cx + 1, cy + 1, brs[3] if foreground else brz[3])


def _draw_trailing_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    foreground: bool = True,
) -> None:
    """Sculpt a small r=3 rear trailing Penny-Farthing wheel."""
    brs = P["gilded_brass"]
    brz = P["antique_bronze"]
    soot = P["boiler_soot"]
    # Cross spokes
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)]:
        cv.dot(cx + dx, cy + dy, brs[8] if foreground else brz[6])
    # Circular rubber tire (3px radius sculpted ring)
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
        if dx <= 0 and dy < 0:
            tc = soot[4] if foreground else soot[3]
        elif dy >= 2:
            tc = soot[0]
        else:
            tc = soot[2] if foreground else soot[1]
        cv.dot(cx + dx, cy + dy, tc)
    # Inner brass rim accents
    cv.dot(cx - 1, cy - 2, brs[10] if foreground else brz[8])
    cv.dot(cx + 1, cy - 2, brs[7] if foreground else brz[6])
    cv.dot(cx, cy, brs[12] if foreground else brs[9])


# =============================================================================
# 1. sp-ogv2-v3-penny-farthing-duo.png (32x32, 2x2)
# =============================================================================
def gen_penny_farthing_duo() -> Canvas:
    cv = Canvas(32, 32)
    soot = P["boiler_soot"]
    asp = P["asphalt"]
    irn = P["prussian_iron"]
    brs = P["gilded_brass"]
    brz = P["antique_bronze"]
    cop = P["burnished_copper"]
    grn = P["british_racing_green"]
    crm = P["crimson_enamel"]
    lth = P["oiled_leather"]
    amb = P["gaslight_amber"]
    cyn = P["aether_cyan"]
    wht = P["white"]

    # 1) 2-Step Ground Contact Shadow across angled rack & trailing wheels (y=24..31)
    cv.ellipse(15.5, 27.5, 13.5, 3.3, soot[2])
    cv.ellipse(19.0, 28.5, 11.0, 2.5, soot[1])
    cv.ellipse(11.5, 26.5, 9.5, 2.0, asp[0])
    cv.ellipse(20.5, 28.5, 8.5, 1.8, asp[0])
    cv.ellipse(5.5, 25.0, 3.5, 1.4, soot[1])
    cv.ellipse(9.5, 29.0, 3.8, 1.4, asp[0])

    # 2) Victorian Cast-Iron & Brass Wheel-Stand Rack (Back & Base 3/4 Plane)
    # Slanted 3/4 ground base rails (two parallel iron sleepers from NW to SE)
    cv.line(6, 23, 27, 26, irn[2])
    cv.line(6, 24, 27, 27, irn[5])   # 3/4 top glint of north rack rail
    cv.line(4, 26, 25, 29, irn[4])   # 3/4 top glint of south rack rail
    cv.line(4, 27, 25, 30, irn[0])   # dark iron lower contour
    # Transverse wheel-slot crossbars on ground plane (proving 3/4 rack depth!)
    for rx0, ry0, rx1, ry1 in [(8, 23, 6, 26), (15, 24, 13, 27), (19, 25, 17, 28), (26, 26, 24, 29)]:
        cv.line(rx0, ry0, rx1, ry1, irn[3])
        cv.dot(rx0, ry0, brs[7])

    # Far-left cast-iron & brass rack stanchion post (x=6..8, y=14..24)
    cv.vline(7, 15, 23, irn[2])
    cv.vline(6, 16, 23, irn[5])
    cv.dot(7, 14, brs[9])
    cv.dot(6, 14, brs[12])           # turned brass finial on back post
    # Rear brass cross-tie bar holding front wheel slots (y=17..19)
    cv.line(7, 17, 28, 20, brs[5])
    cv.line(7, 16, 28, 19, brs[9])

    # 3) BACK PENNY-FARTHING (#1 — `british_racing_green` Frame, NW slot)
    # Small rear trailing wheel at (5, 22) + Large front brass wheel at (13, 15, r=8)
    _draw_trailing_wheel(cv, 5, 22, foreground=False)
    _draw_high_wheel(cv, 13, 15, 8, foreground=False)

    # Sculpted curved `british_racing_green` spine & front fork
    # Graceful S-curved tubular backbone from neck (13, 6) over wheel to rear hub (5, 22)
    spine_grn = [
        (13, 6), (11, 6), (9, 7), (7, 8), (6, 10),
        (5, 12), (4, 14), (4, 16), (4, 18), (5, 20), (5, 21),
    ]
    for sx, sy in spine_grn:
        cv.dot(sx, sy, grn[7])
        cv.dot(sx + 1, sy, grn[2] if sy > 10 else grn[4])
    cv.dot(8, 7, grn[10])            # sunlit emerald enamel glint on upper curve
    cv.dot(10, 6, grn[9])
    cv.dot(4, 15, grn[0])            # material-colored dark green outer contour
    cv.dot(3, 19, brz[7])            # tiny rear mounting peg!

    # Racing-green front fork straddling wheel down to hub (13, 15)
    cv.line(13, 6, 13, 14, grn[6])
    cv.line(14, 7, 14, 14, grn[1])
    cv.dot(13, 15, brs[12])          # hub nut & back crank arm
    cv.line(13, 15, 12, 18, brz[8])
    cv.dot(11, 18, lth[4])           # pedal block

    # Sprung `oiled_leather` saddle on back bike (x=8..11, y=4..6)
    cv.hline(8, 11, 5, lth[8])       # 3/4 leather saddle top plane
    cv.hline(8, 10, 4, lth[11])      # sunlit nose/crown highlight
    cv.hline(8, 11, 6, lth[2])       # dark leather underside
    cv.dot(9, 6, brs[8])             # coiled brass saddle spring

    # Swept brass handlebars & tiny carbide headlamp on back bike (x=12..17, y=3..7)
    cv.vline(13, 4, 6, brs[9])       # steering stem
    cv.line(11, 3, 15, 4, brs[11])   # 3/4 swept brass handlebar span
    cv.dot(11, 3, lth[6])            # far walnut/leather grip
    cv.dot(15, 4, lth[9])            # near grip
    # Tiny brass & cyan-lens carbide lamp on steering head (x=15..16, y=5..7)
    cv.rect(15, 5, 16, 7, brs[8])
    cv.dot(15, 5, cop[9])
    cv.dot(16, 6, cyn[10])           # cool carbide lens glint

    # 4) FOREGROUND PENNY-FARTHING (#2 — `crimson_enamel` Frame, SE slot)
    # Small rear trailing wheel at (9, 25) + Large front spoked brass wheel at (20, 19, r=8)
    _draw_trailing_wheel(cv, 9, 25, foreground=True)
    _draw_high_wheel(cv, 20, 19, 8, foreground=True)

    # Sculpted S-curved `crimson_enamel` tubular spine from steering head (20, 9) to (9, 25)
    spine_crm = [
        (20, 9), (18, 9), (16, 10), (14, 11), (12, 13),
        (11, 15), (10, 17), (9, 19), (9, 21), (9, 23), (9, 24),
    ]
    for sx, sy in spine_crm:
        cv.dot(sx, sy, crm[7])
        cv.dot(sx + 1, sy, crm[3] if sy > 13 else crm[5])
    # Crisp specular crimson enamel highlights along sunlit upper spine
    cv.dot(17, 9, crm[10])
    cv.dot(15, 10, crm[10])
    cv.dot(13, 12, crm[9])
    # Material-colored `crimson_enamel[0]` deep contour along underside of spine
    for sx, sy in [(17, 10), (15, 11), (13, 13), (11, 16), (10, 20), (8, 18), (8, 20), (8, 22)]:
        cv.dot(sx, sy, crm[0] if sx >= 10 else crm[2])
    cv.hline(7, 8, 22, brs[9])       # brass mounting step above rear wheel!

    # Foreground `crimson_enamel` front fork blades + brass crown lug (x=19..21, y=10..19)
    cv.hline(19, 21, 10, brs[11])    # gleaming brass fork crown
    cv.line(20, 11, 20, 18, crm[8])
    cv.line(21, 11, 21, 18, crm[2])
    cv.dot(20, 13, crm[10])
    # Hub crank arms & pedals on foreground wheel
    cv.dot(20, 19, brs[13])
    cv.line(20, 19, 18, 17, brs[10]) # upper-left crank
    cv.hline(17, 18, 16, lth[3])     # upper pedal
    cv.line(20, 19, 22, 22, brs[8])  # lower-right crank
    cv.hline(22, 23, 22, lth[5])     # lower pedal with sunlit top

    # Sprung `oiled_leather` saddle on foreground bike (x=14..18, y=7..9)
    cv.hline(14, 18, 8, lth[9])      # broad 3/4 saddle top plane
    cv.hline(15, 18, 7, lth[12])     # sunlit oiled-leather saddle ridge
    cv.dot(14, 7, lth[10])           # cantle curl
    cv.hline(14, 18, 9, lth[2])      # deep leather contour
    cv.dot(15, 9, brs[10])           # twin brass coil springs under saddle
    cv.dot(17, 9, brs[8])

    # Swept-back brass mustache handlebars & leather grips (x=18..24, y=6..9)
    cv.vline(20, 7, 9, brs[11])      # polished brass steering stem
    cv.line(18, 6, 20, 7, brs[12])   # left handlebar wing
    cv.line(20, 7, 23, 8, brs[12])   # right handlebar wing (3/4 angled)
    cv.hline(17, 18, 6, lth[8])      # left leather grip
    cv.hline(23, 24, 8, lth[10])     # right foreground leather grip
    cv.dot(21, 6, brs[13])           # tiny brass handlebar bell!

    # Foreground Brass & Copper Carbide Headlamp (x=22..26, y=9..13)
    cv.rect(22, 10, 24, 12, brs[9])  # brass lamp body
    cv.hline(22, 24, 9, cop[9])      # burnished copper vent chimney cap
    cv.dot(23, 9, cop[11])
    cv.hline(22, 24, 12, brs[3])     # lamp underside shadow
    cv.vline(25, 10, 12, amb[12])    # glowing convex gas/carbide lens!
    cv.dot(25, 10, wht[6])           # crisp specular lens spark
    cv.dot(26, 11, amb[9])           # bezel rim tip

    # 5) Foreground Cast-Iron & Brass Rack Standard & Wheel Guide Arch (x=24..29, y=17..29)
    # Ornate scrolled iron wheel-fork cradle embracing foreground front tire
    cv.vline(27, 18, 27, irn[4])
    cv.vline(28, 19, 27, irn[1])
    cv.line(25, 29, 27, 20, irn[5])  # angled foreground iron scroll brace
    cv.line(26, 29, 28, 21, irn[1])
    # Turned brass acorn finial & collar on foreground rack post
    cv.rect(27, 16, 28, 17, brs[9])
    cv.dot(27, 15, brs[13])
    cv.dot(27, 16, brs[12])
    cv.dot(25, 28, brs[8])           # brass bolt on rack foot

    return cv


# =============================================================================
# 2. sp-ogv2-v3-apothecary-vitrine.png (32x32, 2x2)
# =============================================================================
def gen_apothecary_vitrine() -> Canvas:
    cv = Canvas(32, 32)
    soot = P["boiler_soot"]
    asp = P["asphalt"]
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    gls = P["glass"]
    cw = P["coolwhite"]
    wht = P["white"]
    vel = P["burgundy_velvet"]
    cyn = P["aether_cyan"]
    vio = P["voltaic_violet"]
    amy = P["stained_amethyst"]
    rub = P["stained_ruby"]
    emr = P["glazed_emerald"]
    alc = P["alchem_emerald"]
    amb = P["gaslight_amber"]

    # 1) 2-Step Ground Contact Shadow beneath cabriole legs & open apron gap (y=27..31)
    cv.ellipse(16.5, 29.0, 12.8, 2.4, soot[2])
    cv.ellipse(17.0, 29.3, 10.2, 1.6, asp[0])
    cv.ellipse(6.0, 29.5, 2.6, 1.1, asp[0])
    cv.ellipse(23.5, 29.5, 2.6, 1.1, asp[0])
    cv.ellipse(27.5, 27.5, 2.2, 1.0, soot[1])

    # 2) Back Cabriole Legs (3/4 recessed on north/right side, y=23..28)
    # Far-left back leg (peeking at x=8..9, y=24..28)
    cv.vline(8, 24, 27, wal[2])
    cv.vline(9, 24, 27, wal[1])
    cv.dot(8, 28, brs[5])
    # Far-right 3/4 side cabriole leg (x=27..28, y=22..27)
    cv.dot(27, 22, wal[4])
    cv.dot(28, 23, wal[3])
    cv.vline(28, 24, 26, wal[2])
    cv.vline(27, 23, 26, wal[0])
    cv.hline(27, 28, 27, brs[6])     # brass ball-and-claw foot

    # 3) Ornate Brass Gallery Cresting & Ridge Finials at Top Back (y=1..5, x=6..26)
    # Raised walnut rear gallery backboard (x=6..25, y=3..5)
    cv.rect(6, 3, 25, 5, wal[4])
    cv.hline(7, 24, 3, brs[10])      # gilded brass crest rail
    cv.hline(6, 25, 4, wal[6])
    # Filigree brass finials & central apothecary sun-medallion crest (zero text!)
    cv.dot(6, 2, brs[12])
    cv.dot(6, 1, brs[9])
    cv.dot(25, 2, brs[11])
    cv.dot(25, 1, brs[8])
    # Sculpted central brass crest arch (x=13..18, y=1..3)
    cv.hline(14, 17, 2, brs[11])
    cv.hline(15, 16, 1, brs[13])
    cv.dot(13, 3, brs[9])
    cv.dot(18, 3, brs[9])
    cv.dot(15, 2, cyn[10])           # tiny cabochon jewel in crest!

    # 4) 3/4 Pitched Brass-and-Beveled-Glass Skylight Top Lid (y=5..10, ~32% cabinet depth!)
    # Parallelogram lid sloping forward-left from (6..25, y=5) to (3..24, y=10)
    # Plus right-side 3/4 angled cornice slope from (25, y=5) to (28, y=8)
    cv.poly([(6, 5), (25, 5), (24, 10), (3, 10)], gls[2])
    # Three beveled skylight glass bays framed by brass rafters
    # Left skylight bay (overhead glow from cyan retort below!)
    cv.poly([(7, 6), (11, 6), (10, 9), (5, 9)], gls[3])
    cv.line(6, 8, 9, 6, cw[4])       # diagonal skylight glint
    cv.dot(8, 8, cyn[7])             # upward cyan radiosity through glass lid
    # Center skylight bay
    cv.poly([(13, 6), (18, 6), (17, 9), (12, 9)], gls[3])
    cv.line(13, 9, 16, 6, cw[5])     # crisp coolwhite beveled reflection
    cv.dot(15, 8, brs[10])           # top of scale finial seen through lid
    # Right skylight bay (overhead glow from violet phial below!)
    cv.poly([(20, 6), (24, 6), (23, 9), (19, 9)], gls[2])
    cv.line(20, 8, 22, 6, gls[5])
    cv.dot(21, 8, vio[7])            # upward violet radiosity through glass lid

    # Gilded brass skylight frame bars & sloped mullions
    cv.line(6, 5, 25, 5, brs[9])     # upper hinge rail
    cv.line(6, 5, 3, 10, brs[11])    # sunlit left brass lid frame
    cv.line(12, 5, 11, 10, brs[9])   # left-center skylight mullion
    cv.line(19, 5, 18, 10, brs[8])   # right-center skylight mullion
    cv.line(25, 5, 24, 10, brs[10])  # front-right lid corner rib
    cv.hline(3, 24, 10, brs[12])     # gleaming front beveled brass lid lip
    cv.dot(4, 10, brs[13])
    cv.dot(14, 10, brs[13])
    # Right-side 3/4 triangular walnut & brass pediment cheek (x=25..28, y=5..10)
    cv.poly([(25, 5), (28, 8), (28, 10), (24, 10)], wal[4])
    cv.line(25, 5, 28, 8, brs[8])
    cv.line(25, 9, 28, 8, wal[2])

    # 5) Main Cabinet Interior & 3/4 Right Side Glass Facet (y=11..23)
    # Recessed burgundy-velvet & dark walnut curio backdrop (x=4..23, y=11..22)
    cv.rect(4, 11, 23, 22, vel[1])
    cv.rect(5, 11, 22, 15, vel[2])   # upper bay velvet lining
    cv.rect(5, 17, 22, 22, wal[1])   # lower bay dark walnut floor/back
    cv.hline(5, 22, 22, wal[3])      # interior display deck plane

    # Right-side 3/4 depth glass wall (x=24..28, y=9..23) proving 3D cabinet volume!
    cv.poly([(24, 10), (28, 8), (28, 21), (24, 23)], wal[3])
    cv.poly([(25, 10), (27, 9), (27, 20), (25, 21)], gls[1])
    cv.vline(26, 11, 15, gls[3])     # side window glass sheen
    cv.dot(26, 13, vio[6])           # violet bottle visible from side pane too!
    cv.dot(26, 18, amb[7])           # amber jar glow visible from side pane!
    cv.vline(28, 8, 21, wal[0])      # material-colored dark walnut outer right contour
    cv.vline(24, 10, 23, wal[6])     # front-right walnut corner pilaster
    cv.vline(3, 10, 23, wal[7])      # sunlit front-left walnut corner pilaster
    cv.vline(2, 11, 23, wal[0])      # material-colored dark walnut outer left contour

    # Interior beveled glass middle shelf (y=16, x=4..23) + brass shelf brackets
    cv.hline(4, 23, 16, gls[5])
    cv.hline(5, 11, 16, cw[4])       # sunlit shelf edge
    cv.dot(5, 16, brs[9])
    cv.dot(22, 16, brs[8])

    # 6) Glowing Elixir Retorts, Phials & Brass Balance Scale Inside!
    # --- TOP SHELF (y=11..15) ---
    # (A) Left: `aether_cyan` Swan-Neck Alchemical Retort (x=5..10, y=11..15)
    cv.rect(6, 13, 8, 15, cyn[7])    # round glowing cyan belly
    cv.dot(6, 13, cyn[11])           # bright cyan highlight
    cv.dot(7, 14, cyn[10])
    cv.dot(8, 15, cyn[4])
    cv.dot(7, 12, gls[6])            # glass neck
    cv.dot(7, 11, tek[8])            # tiny cork stopper
    cv.line(8, 12, 10, 14, cyn[9])   # curved swan-neck retort beak!
    cv.dot(10, 15, cyn[11])          # glowing cyan distillate droplet!

    # (B) Center: Miniature `gilded_brass` Apothecary Pan Scale (x=11..16, y=11..15)
    cv.vline(13, 11, 15, brs[11])    # central brass pillar
    cv.hline(12, 14, 15, brs[8])     # scale pedestal foot
    cv.hline(11, 15, 12, brs[12])    # balance crossbar
    cv.dot(13, 11, brs[13])          # top pointer finial
    cv.dot(11, 14, brs[10])          # left tiny brass pan
    cv.dot(12, 14, brs[9])
    cv.dot(15, 14, brs[10])          # right tiny brass pan
    cv.dot(16, 14, brs[7])

    # (C) Right: `voltaic_violet` Round-Bottomed Phial on Copper Ring (x=18..22, y=11..15)
    cv.rect(19, 13, 21, 15, vio[7])
    cv.dot(19, 13, vio[11])          # bright voltaic highlight
    cv.dot(20, 14, vio[10])
    cv.dot(21, 14, amy[8])
    cv.dot(20, 12, gls[6])           # narrow phial neck
    cv.dot(20, 11, brs[11])          # gold stopper
    cv.dot(18, 15, cop[7])           # copper tripod leg left
    cv.dot(22, 15, cop[6])           # copper tripod leg right

    # --- BOTTOM SHELF (y=17..22) ---
    # (D) Bottom-Left: Faceted `stained_ruby` Crimson Tonic Decanter (x=5..9, y=17..22)
    cv.rect(6, 19, 8, 22, rub[8])
    cv.hline(5, 9, 20, rub[7])       # wide faceted belly
    cv.hline(6, 8, 19, rub[11])      # bright ruby meniscus
    cv.dot(6, 20, rub[13])           # jewel-like ruby glint
    cv.dot(8, 21, rub[4])
    cv.dot(7, 18, gls[5])            # bottle neck
    cv.dot(7, 17, brs[12])           # faceted brass stopper

    # (E) Bottom-Center: Tall `glazed_emerald` Spiral Draught Cylinder (x=11..15, y=17..22)
    cv.rect(12, 18, 14, 22, emr[7])
    cv.vline(12, 18, 21, emr[12])    # luminous emerald edge
    cv.dot(13, 19, alc[10])
    cv.dot(13, 21, emr[10])
    cv.vline(14, 19, 22, emr[4])
    cv.hline(12, 14, 17, cop[9])     # burnished copper cap collar

    # (F) Bottom-Right: `burnished_copper` Alembic & `gaslight_amber` Jar (x=17..22, y=18..22)
    cv.rect(18, 19, 21, 22, amb[9])  # glowing golden tincture jar
    cv.dot(18, 19, amb[13])
    cv.dot(19, 20, amb[11])
    cv.hline(18, 21, 18, cop[8])     # copper jar lid
    cv.dot(22, 21, cop[6])

    # 7) Front Beveled Glass Astragal Frame & Diagonal `coolwhite` Glass Glints
    # Central vertical double-door brass astragal & walnut stiles (x=13..14, y=11..23)
    # Wait: keep x=14 thin so the scale & emerald bottle remain clearly visible!
    cv.vline(14, 11, 22, brs[7])     # slender brass center door mullion
    cv.dot(13, 17, brs[12])          # left brass door knob
    cv.dot(15, 17, brs[13])          # right brass door knob
    #Brass corner brackets on front glass bezel
    for bx, by in [(4, 11), (23, 11), (4, 22), (23, 22)]:
        cv.dot(bx, by, brs[10])
    # Crisp diagonal `coolwhite` glass glints across front panes (non-occluding)
    cv.line(5, 17, 7, 15, cw[5])
    cv.dot(8, 14, wht[6])
    cv.line(16, 15, 18, 13, cw[4])
    cv.line(20, 21, 22, 19, cw[4])

    # 8) Scalloped `walnut_burl` Apron Skirt & Carved Front Cabriole Legs (y=23..30)
    # Molded walnut & brass waist rail (y=23..24)
    cv.hline(3, 24, 23, brs[9])
    cv.hline(3, 24, 24, wal[5])
    cv.line(24, 23, 28, 21, brs[7])  # 3/4 right-side brass waist rail
    cv.line(24, 24, 28, 22, wal[3])
    # Scalloped apron valence along y=25 (arched open center!)
    cv.hline(4, 9, 25, wal[4])
    cv.hline(12, 16, 25, wal[4])     # central scalloped pendant drop
    cv.hline(19, 24, 25, wal[3])
    cv.dot(14, 24, brs[12])          # brass keyhole escutcheon on central apron
    cv.dot(14, 25, brs[8])
    cv.hline(13, 15, 26, wal[0])     # dark walnut scalloped tip

    # Front-Left Carved S-Curve Cabriole Leg (x=3..6, y=24..30)
    cv.rect(3, 24, 5, 26, wal[6])    # knee scroll bulge
    cv.dot(3, 25, tek[9])            # sunlit knee carving highlight
    cv.dot(2, 25, wal[0])            # contour
    cv.rect(4, 27, 5, 29, wal[5])    # slender curved ankle
    cv.vline(3, 27, 29, wal[0])
    cv.hline(3, 5, 30, brs[10])      # gilded brass lion-paw foot!
    cv.dot(3, 30, brs[12])

    # Front-Right Carved S-Curve Cabriole Leg (x=22..25, y=24..30)
    cv.rect(23, 24, 25, 26, wal[5])  # knee scroll bulge
    cv.dot(23, 25, tek[8])
    cv.vline(25, 24, 26, wal[0])
    cv.rect(22, 27, 23, 29, wal[4])  # curved ankle
    cv.vline(24, 27, 29, wal[0])
    cv.hline(22, 24, 30, brs[9])     # gilded brass lion-paw foot!
    cv.dot(22, 30, brs[12])

    return cv


# =============================================================================
# 3. sp-ogv2-v3-barrel-organ-cart.png (32x32, 2x2)
# =============================================================================
def gen_barrel_organ_cart() -> Canvas:
    cv = Canvas(32, 32)
    soot = P["boiler_soot"]
    asp = P["asphalt"]
    irn = P["prussian_iron"]
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    vel = P["burgundy_velvet"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    brz = P["antique_bronze"]
    ivo = P["portland_ivory"]
    cw = P["coolwhite"]
    wht = P["white"]

    # 1) 2-Step Ground Contact Shadow under cart wheels & front prop leg (y=26..31)
    cv.ellipse(17.5, 28.5, 11.5, 2.5, soot[2])
    cv.ellipse(17.0, 29.0, 8.8, 1.7, asp[0])
    cv.ellipse(25.5, 28.5, 2.8, 1.2, asp[0])

    # 2) Far-Side Spoked Cart Wheel (3/4 recessed north-left, cx=13, cy=23, r=5)
    for y in range(18, 29):
        for x in range(8, 19):
            d = math.hypot(x - 13, y - 23)
            if 4.1 <= d <= 5.3:
                cv.dot(x, y, soot[1] if y < 24 else soot[0])
            elif 1.2 <= d < 4.1:
                if x == 13 or y == 23 or abs(x - 13) == abs(y - 23):
                    cv.dot(x, y, wal[2])
    cv.rect(12, 22, 14, 24, brz[4])

    # 3) Wrought-Iron Undercarriage Axle Frame & Front Resting Prop Leg (y=22..28)
    cv.hline(9, 25, 23, irn[2])
    cv.hline(10, 24, 24, irn[0])
    # Curved wrought-iron front support leg with scrolled foot at (25..26, y=23..28)
    cv.vline(25, 23, 27, irn[4])
    cv.vline(26, 23, 27, irn[1])
    cv.hline(25, 27, 28, brs[7])     # brass shoe on prop leg

    # 4) Left-Shoulder `burnished_copper` Steam Pressure Bulb & Steam Wisp (x=2..7, y=2..14)
    # Delicate curling steam puffs above the copper bulb valve (x=2..5, y=2..5)
    cv.dot(3, 2, cw[3])
    cv.dot(2, 3, cw[4])
    cv.dot(3, 3, wht[6])
    cv.dot(4, 4, cw[5])
    cv.dot(4, 5, cw[3])
    # Brass whistle tip & tiny pressure dial on top of copper bulb
    cv.dot(5, 5, brs[12])
    cv.rect(5, 6, 6, 7, brs[9])
    cv.dot(6, 6, ivo[11])            # tiny white pressure gauge face!
    # Bulbous `burnished_copper` pressure regulator sphere (x=3..7, y=8..13)
    cv.rect(4, 8, 6, 13, cop[6])
    cv.vline(3, 9, 12, cop[3])       # curved left contour of bulb
    cv.dot(3, 8, cop[0])
    cv.dot(3, 13, cop[0])
    cv.dot(4, 9, cop[11])            # bright sunlit copper specular gleam!
    cv.dot(5, 9, cop[10])
    cv.dot(4, 10, cop[9])
    cv.vline(6, 9, 12, cop[4])
    cv.hline(4, 6, 11, brs[9])       # equatorial brass rivet band around bulb
    cv.hline(5, 7, 13, cop[2])       # lower copper feed elbow into organ case

    # 5) 3/4 Inlaid `walnut_burl` & `teak_varnish` Top Lid (x=7..26, y=5..11, ~35% depth!)
    # Sculpted 3/4 parallelogram top lid: back edge (9..26, y=5) -> front edge (7..24, y=11)
    cv.poly([(9, 5), (26, 5), (24, 11), (7, 11)], wal[6])
    # Sunlit marquetry border & diamond parquetry inlay in `teak_varnish` + `gilded_brass`
    cv.hline(9, 26, 5, wal[2])       # north top contour
    cv.hline(9, 25, 6, tek[9])       # sunlit top-back bevel
    cv.poly([(10, 7), (23, 7), (22, 10), (9, 10)], tek[6])
    # Ornate marquetry lozenge & brass music-lyre inlay on the 3/4 top lid!
    cv.hline(13, 19, 8, brs[10])
    cv.hline(14, 18, 7, tek[10])
    cv.hline(14, 18, 9, tek[8])
    cv.dot(16, 8, brs[13])           # gleaming brass center medallion on lid
    cv.dot(11, 8, brs[9])            # left brass lid hinge plate
    cv.dot(21, 8, brs[9])            # right brass lid hinge plate
    cv.hline(7, 24, 11, brs[11])     # molded brass front lid lip!
    cv.dot(8, 11, brs[13])

    # 6) Ornate Carved `walnut_burl`, `burgundy_velvet` & `gilded_brass` Organ Case (x=6..27, y=11..23)
    # Right-side 3/4 angled walnut cabinet wall (x=24..27, y=6..21)
    cv.poly([(24, 11), (27, 6), (27, 20), (24, 23)], wal[3])
    cv.poly([(25, 11), (26, 8), (26, 19), (25, 21)], wal[4])
    cv.line(25, 14, 26, 12, brs[7])  # side brass carry-ring / trim
    cv.vline(27, 6, 20, wal[0])      # material-colored dark walnut right contour

    # Front walnut case frame & scrolled side pilasters (x=7..24, y=12..23)
    cv.rect(7, 12, 24, 22, wal[4])
    cv.hline(7, 24, 23, wal[0])      # deep walnut bottom molding contour
    cv.hline(8, 23, 22, brs[8])      # lower gilded brass base molding
    # Scrolled gilded-brass caryatid corner brackets on front pilasters
    cv.vline(7, 12, 22, wal[7])
    cv.vline(6, 13, 21, wal[0])      # left walnut contour
    cv.dot(7, 12, brs[12])
    cv.dot(7, 13, brs[10])
    cv.dot(7, 21, brs[10])
    cv.vline(24, 12, 22, wal[5])
    cv.dot(24, 12, brs[11])
    cv.dot(24, 21, brs[9])

    # Recessed pleated `burgundy_velvet` sound-screen aperture (x=8..23, y=12..21)
    cv.rect(8, 12, 23, 21, vel[2])
    for vx in range(8, 24):
        shade = vel[6] if vx % 2 == 0 else vel[3]
        cv.vline(vx, 12, 20, shade)
        if vx % 2 == 0:
            cv.dot(vx, 13, vel[8])   # rich crimson-burgundy silk sheen

    # 7) Row of Graduated Gleaming Vertical Brass Organ Pipes on Front (x=9..22, y=8..21)
    # Tall outer & center pipes rise slightly over y=11 cornice (y=8..10) to break any box!
    pipe_specs = [
        # (x, top_y, mouth_y, highlight_tone)
        (9, 9, 18, 12),
        (11, 10, 18, 13),
        (13, 12, 19, 11),
        (15, 9, 17, 13),
        (16, 8, 17, 13),             # central tall principal pipe!
        (17, 9, 17, 11),
        (19, 12, 19, 12),
        (21, 10, 18, 12),
        (22, 9, 18, 9),
    ]
    for px, py_top, py_mouth, hi_idx in pipe_specs:
        # Conical pipe foot below mouth
        cv.vline(px, py_mouth + 1, 21, brs[7])
        # Dark labium pipe mouth opening (creates iconic organ-pipe V/W smile!)
        cv.dot(px, py_mouth, wal[0])
        # Gleaming cylindrical brass pipe body above mouth
        cv.vline(px, py_top, py_mouth - 1, brs[10])
        cv.dot(px, py_top + 1, brs[hi_idx])
        cv.dot(px, py_top + 2, brs[hi_idx])
        # Burnished copper / dark brass crown collar at pipe top
        cv.dot(px, py_top, cop[9] if px % 2 == 0 else brs[13])
    # Horizontal gilded-brass pipe rack retaining bar across front (y=15, x=8..23)
    for rx in range(8, 24):
        if rx not in (9, 11, 13, 15, 16, 17, 19, 21, 22):
            cv.dot(rx, 15, brs[8])
        else:
            cv.dot(rx, 15, brs[12])

    # 8) Side Mechanical Hand-Crank Wheel on Left (x=1..6, y=13..21)
    # Brass bearing hub jutting from left organ wall at (5..6, y=16..17)
    cv.rect(5, 16, 6, 17, brs[9])
    # Open spoked S-curved crank wheel at (cx=3, cy=17, r=3)
    for dx, dy in [(0, -3), (1, -3), (-1, -2), (2, -2), (-2, -1), (-2, 0), (-2, 1), (-1, 2), (0, 3), (1, 2)]:
        cv.dot(3 + dx, 17 + dy, brs[10] if dy < 0 else brs[6])
    cv.dot(3, 17, brs[13])           # crank center hub
    cv.line(3, 17, 1, 14, brs[11])   # S-curved brass crank arm reaching up-left
    cv.hline(0, 1, 13, tek[10])      # turned wooden busker handle grip!
    cv.hline(0, 1, 14, wal[3])

    # 9) Curved Busker Push-Handles on Right (x=27..31, y=12..16)
    # Far handle (higher 3/4) & near handle (lower 3/4)
    cv.line(27, 12, 30, 11, brs[7])
    cv.dot(30, 11, tek[8])
    cv.line(26, 15, 30, 14, brs[11])
    cv.hline(30, 31, 14, tek[10])    # polished wooden push grip
    cv.dot(30, 15, wal[2])

    # 10) Foreground Spoked Wooden & Brass Cart Wheel (cx=17, cy=25, r=5)
    # Spokes first (cardinal + diagonal wooden spokes)
    for step in range(-4, 5):
        sc = tek[9] if step < 0 else tek[5]
        cv.dot(17 + step, 25, sc)
        cv.dot(17, 25 + step, sc)
    for step in range(-3, 4):
        cv.dot(17 + step, 25 + step, tek[7])
        cv.dot(17 + step, 25 - step, tek[7])
    # Iron tire & gleaming brass/teak felloe rim
    for y in range(20, 31):
        for x in range(12, 23):
            d = math.hypot(x - 17, y - 25)
            if 4.35 <= d <= 5.45:
                if x <= 17 and y < 25:
                    tc = soot[4]
                elif y >= 29:
                    tc = soot[0]
                else:
                    tc = soot[2]
                cv.dot(x, y, tc)
            elif 3.35 <= d < 4.35:
                cv.dot(x, y, brs[10] if (x + y < 42) else tek[6])
    # Central gleaming brass wheel hubcap
    cv.rect(16, 24, 18, 26, brs[8])
    cv.dot(16, 24, brs[12])
    cv.dot(17, 25, brs[13])
    cv.dot(18, 26, brs[4])

    return cv


# =============================================================================
# 4. sp-ogv2-v3-fruit-crate-display.png (32x32, 2x2)
# =============================================================================
def gen_fruit_crate_display() -> Canvas:
    cv = Canvas(32, 32)
    soot = P["boiler_soot"]
    asp = P["asphalt"]
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    brs = P["gilded_brass"]
    crm = P["crimson_enamel"]
    rub = P["stained_ruby"]
    mrg = P["marigold_awning"]
    gld = P["autumn_gold"]
    amb = P["gaslight_amber"]
    ivy = P["english_ivy"]
    lim = P["citrus_lime"]
    emr = P["glazed_emerald"]
    lin = P["parchment_linen"]

    def _apple(ax: int, ay: int, bright: bool = True) -> None:
        """Sculpt a 3x3 plump glossy red apple cluster unit."""
        cv.rect(ax - 1, ay - 1, ax + 1, ay + 1, rub[8] if bright else crm[6])
        cv.dot(ax - 1, ay - 1, rub[12] if bright else rub[10])  # specular apple shine
        cv.dot(ax, ay - 1, crm[4])                               # stem dimple
        cv.dot(ax + 1, ay + 1, crm[2])                           # shaded bottom-right
        cv.dot(ax - 1, ay + 1, crm[4])

    def _citrus_pear(ox: int, oy: int, pear: bool = False) -> None:
        """Sculpt a 3x3 golden orange or pear mound unit."""
        cv.rect(ox - 1, oy, ox + 1, oy + 1, mrg[8])
        cv.hline(ox - 1 if not pear else ox, ox + (0 if pear else 1), oy - 1, gld[11])
        cv.dot(ox - 1 if not pear else ox, oy - 1, amb[12])      # sunlit citrus highlight
        cv.dot(ox + 1, oy + 1, mrg[4])                           # warm orange shadow

    # 1) 2-Step Sidewalk Ground Contact Shadow (y=26..31)
    cv.ellipse(16.0, 28.5, 14.0, 2.6, soot[2])
    cv.ellipse(16.5, 29.0, 11.2, 1.8, asp[0])
    cv.ellipse(4.5, 29.0, 2.5, 1.1, asp[0])
    cv.ellipse(27.5, 29.0, 2.5, 1.1, asp[0])

    # 2) Under-Stand Shaded Recess, Trestle Legs & Tucked Burlap Fruit Basket (y=22..30)
    # Rear A-frame trestle legs (x=5..6 and x=24..25, y=22..27)
    cv.vline(6, 22, 27, wal[2])
    cv.vline(24, 22, 27, wal[2])
    cv.hline(6, 24, 25, wal[3])      # lower under-shelf stretcher rail
    # Tucked wicker/burlap reserve basket under center of stand (x=11..19, y=24..28)
    cv.rect(11, 25, 19, 28, lin[5])
    cv.hline(11, 19, 25, lin[9])     # sunlit rim of reserve basket
    cv.hline(11, 19, 28, wal[1])
    for bx in (12, 14, 16, 18):
        cv.dot(bx, 26, lin[3])       # woven basket texture
        cv.dot(bx + 1, 27, lin[3])
    # Extra red apples peeking inside under-basket!
    cv.dot(13, 24, rub[9])
    cv.dot(15, 24, mrg[9])
    cv.dot(17, 24, rub[8])

    # Three sculpted foreground notched wooden trestle legs (left, center, right)
    for lx in (3, 15, 27):
        cv.vline(lx, 24, 29, tek[7])
        cv.vline(lx + 1, 24, 29, wal[4])
        cv.vline(lx - 1 if lx == 3 else lx + 2 if lx == 27 else lx + 1, 25, 29, wal[0])
        cv.hline(lx, lx + 1, 29, soot[3])  # iron foot shoe

    # 3) Stepped Two-Tier A-Frame Side Cheeks (Left x=2..5, Right x=26..29, NOT a flat box!)
    # Notice how the upper tier sits back at x=4..22, y=5..14 while the lower tier steps
    # forward-down to x=2..28, y=15..25, creating a true stepped diagonal profile!
    cv.poly([(4, 6), (6, 6), (4, 24), (2, 24)], wal[5])
    cv.line(4, 6, 2, 24, wal[0])     # angled outer-left A-frame rail contour
    cv.line(5, 6, 3, 24, tek[8])     # sunlit left wooden stile

    # Upper-Right Side Shelf Block supporting the Corner Brass Balance Scale (x=22..30, y=9..15)
    cv.poly([(22, 9), (29, 9), (30, 12), (23, 12)], tek[8])  # 3/4 wooden shelf top plane
    cv.hline(23, 29, 10, tek[10])
    cv.rect(23, 12, 30, 14, wal[4])  # shelf apron + carved bracket
    cv.hline(23, 30, 12, tek[6])
    cv.line(28, 14, 26, 17, wal[3])  # diagonal wooden corbel brace under scale shelf
    cv.dot(30, 12, wal[0])
    cv.dot(30, 13, wal[0])

    # 4) UPPER TIER TILTED WOODEN CRATES (x=4..23, y=4..14)
    # Backboard & tilted crate side dividers (`walnut_burl` + `teak_varnish`)
    cv.rect(5, 5, 22, 13, wal[2])    # deep crate interior shadow
    cv.hline(5, 22, 4, tek[8])       # sunlit top-back wooden crate rim
    cv.hline(5, 22, 3, wal[1])       # soft dark wood back contour
    cv.vline(13, 4, 13, tek[7])      # center wooden partition between upper crates
    cv.vline(14, 4, 13, wal[3])
    cv.vline(22, 4, 13, tek[6])      # right crate wall

    # --- Upper-Left Crate: Overflowing Glossy Red Apples (x=5..12, y=3..12) ---
    # Back crown of apples breaking above crate top rim (y=3..5)!
    _apple(7, 4, bright=True)
    _apple(10, 4, bright=True)
    cv.dot(9, 2, ivy[9])             # fresh green apple leaf sprig at crown!
    cv.dot(8, 3, ivy[6])
    # Mid & front rows of overlapping round apples in tilted 3/4 crate plane
    _apple(6, 7, bright=True)
    _apple(9, 7, bright=False)
    _apple(11, 7, bright=True)
    _apple(7, 10, bright=True)
    _apple(10, 10, bright=True)
    cv.dot(12, 9, ivy[8])

    # --- Upper-Right Crate: Overflowing Golden Pears & Oranges (x=15..21, y=3..12) ---
    _citrus_pear(16, 4, pear=True)
    _citrus_pear(19, 4, pear=True)
    cv.dot(17, 2, lim[9])            # bright leaf on top pear!
    _citrus_pear(16, 7, pear=False)
    _citrus_pear(19, 7, pear=False)
    _citrus_pear(21, 8, pear=True)
    _citrus_pear(16, 10, pear=False)
    _citrus_pear(19, 10, pear=False)
    cv.dot(15, 9, ivy[8])

    # Upper Tier Slatted Wooden Front Lip & Iron Corner Brackets (y=12..14, x=4..23)
    cv.hline(4, 23, 12, tek[9])      # sunlit top edge of tilted front crate slat
    cv.hline(4, 23, 13, tek[6])
    cv.hline(4, 23, 14, wal[1])      # cast shadow onto lower tier!
    for ix in (4, 13, 22):
        cv.rect(ix, 12, ix + 1, 13, soot[4])  # wrought-iron crate corner straps
        cv.dot(ix, 12, soot[7])

    # 5) CORNER GILDED BRASS PAN BALANCE SCALE (x=22..31, y=1..11)
    # Pedestal base sitting on the upper-right wooden shelf (x=25..28, y=9..11)
    cv.hline(25, 28, 10, brs[9])
    cv.hline(26, 27, 9, brs[11])
    cv.vline(26, 2, 9, brs[11])      # gleaming vertical brass scale column
    cv.dot(26, 1, brs[13])           # top pointer finial
    # Curved balance beam (tilted 1px under weight of sample apple!)
    cv.line(23, 3, 29, 2, brs[12])
    cv.dot(26, 2, brs[13])
    # Left suspended brass pan (x=22..25, y=6..7) holding a glossy red apple!
    cv.dot(23, 4, brs[7])            # suspension chain
    cv.dot(24, 5, brs[7])
    cv.dot(23, 5, rub[11])           # sample red apple sitting in left scale pan!
    cv.dot(24, 5, crm[7])
    cv.hline(22, 25, 6, brs[12])     # gleaming brass pan dish
    cv.hline(23, 24, 7, brs[6])
    # Right suspended brass pan (x=28..31, y=5..6) holding brass weights!
    cv.dot(29, 3, brs[7])            # suspension chain
    cv.dot(30, 4, brs[7])
    cv.dot(29, 4, brs[13])           # tiny brass weight cylinder
    cv.hline(28, 31, 5, brs[12])     # gleaming right brass pan dish
    cv.hline(29, 30, 6, brs[6])

    # 6) LOWER TIER STEPPED-FORWARD TILTED CRATES (x=2..28, y=15..25)
    # Three wide 3/4 tilted compartments: Green Grapes (left) | Oranges (mid) | Apples (right)
    cv.rect(3, 15, 27, 23, wal[1])   # deep crate bed
    cv.vline(10, 15, 22, tek[7])     # left-mid plank divider
    cv.vline(11, 15, 22, wal[3])
    cv.vline(19, 15, 22, tek[7])     # mid-right plank divider
    cv.vline(20, 15, 22, wal[3])
    cv.vline(28, 15, 24, wal[4])     # right crate cheek
    cv.vline(29, 16, 24, wal[0])     # material-colored dark walnut contour

    # --- Lower-Left Compartment: Lush Green Grape Clusters (x=3..9, y=14..23) ---
    # Sculpted 2x2 berry pearls in `citrus_lime`, `glazed_emerald`, and `english_ivy`
    # spilling over the front wooden lip at y=22..24!
    cv.hline(4, 8, 14, ivy[6])       # vine leaf canopy at top of bunch
    cv.dot(5, 14, ivy[10])
    cv.dot(8, 15, ivy[9])
    grape_berries = [
        (4, 16, 10), (6, 16, 9), (8, 16, 8),
        (3, 18, 9), (5, 18, 11), (7, 18, 10), (9, 18, 7),
        (4, 20, 10), (6, 20, 11), (8, 20, 8),
        (5, 22, 10), (7, 22, 9),     # cascading grapes draping over front crate slat!
        (6, 23, 8),
    ]
    for gx, gy, tone in grape_berries:
        cv.rect(gx, gy, gx + 1, gy + 1, lim[min(10, tone - 2)])
        cv.dot(gx, gy, lim[min(11, tone)])
        cv.dot(gx + 1, gy + 1, ivy[4])
    cv.dot(5, 17, emr[12])           # dewy emerald grape gleam

    # --- Lower-Center Compartment: Heaped Golden Valencia Oranges (x=12..18, y=15..22) ---
    _citrus_pear(13, 16, pear=False)
    _citrus_pear(16, 16, pear=False)
    _citrus_pear(18, 17, pear=False)
    _citrus_pear(13, 19, pear=False)
    _citrus_pear(16, 19, pear=False)
    _citrus_pear(14, 21, pear=False)
    _citrus_pear(17, 21, pear=False)
    cv.dot(15, 15, ivy[9])           # green orange leaf

    # --- Lower-Right Compartment: Ruby & Russet Apples (x=21..27, y=15..22) ---
    _apple(22, 16, bright=True)
    _apple(25, 16, bright=True)
    _apple(23, 19, bright=False)
    _apple(26, 19, bright=True)
    _apple(22, 21, bright=True)
    _apple(25, 21, bright=True)
    cv.dot(24, 15, lim[9])           # crisp green apple leaf

    # Lower Tier Slatted Wooden Front Apron & Iron Brackets (y=22..24, x=2..28)
    # Leave x=5..7 at y=22..23 draped by the cascading green grape bunch!
    for fx in range(2, 29):
        if fx in (5, 6, 7):
            cv.dot(fx, 24, tek[6])
            continue
        cv.dot(fx, 22, tek[10] if fx < 20 else tek[8])  # sunlit front lip bevel
        cv.dot(fx, 23, tek[7] if fx % 6 != 0 else wal[3])
        cv.dot(fx, 24, wal[2])
    cv.hline(2, 28, 25, wal[0])      # material-colored dark walnut underside contour
    # Wrought-iron corner straps on lower crate front
    for ix in (2, 10, 19, 27):
        cv.rect(ix, 22, ix + 1, 24, soot[4])
        cv.dot(ix, 22, soot[8])

    return cv


# =============================================================================
# 5. sp-ogv2-v3-pneumatic-post-pillar.png (16x32, 1x2)
# =============================================================================
def gen_pneumatic_post_pillar() -> Canvas:
    cv = Canvas(16, 32)
    soot = P["boiler_soot"]
    asp = P["asphalt"]
    irn = P["prussian_iron"]
    crm = P["crimson_enamel"]
    rub = P["stained_ruby"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    cyn = P["aether_cyan"]
    gls = P["glass"]
    cw = P["coolwhite"]
    ivo = P["portland_ivory"]
    lin = P["parchment_linen"]

    # 1) 2-Step Elliptical Sidewalk Contact Shadow (x=1..15, y=27..31)
    cv.ellipse(8.0, 29.0, 6.8, 2.2, soot[2])
    cv.ellipse(8.3, 29.3, 5.3, 1.5, asp[0])

    # 2) Fluted Cast-Iron `boiler_soot` Cylindrical Base Plinth (x=2..13, y=23..29)
    # Curved bottom rim (y=28..29 narrower at ends so cylinder curvature is unmistakable!)
    for y in range(24, 29):
        for x in range(2, 14):
            if y == 28 and x in (2, 13):
                continue
            # Cylindrical fluting across cast-iron base
            if x == 2:
                c = soot[1]
            elif x == 3:
                c = soot[5]
            elif x in (4, 5):
                c = soot[7] if x == 4 else soot[4]
            elif x in (6, 7):
                c = soot[6] if x == 6 else soot[3]
            elif x in (8, 9):
                c = soot[5] if x == 8 else soot[2]
            elif x in (10, 11):
                c = irn[2] if x == 10 else soot[1]
            else:
                c = soot[0]
            cv.dot(x, y, c)
    # Curved bottom contour of plinth (y=29, x=4..11)
    cv.hline(3, 12, 28, soot[1])
    cv.hline(4, 11, 29, soot[0])
    cv.dot(5, 28, soot[4])
    cv.dot(7, 28, soot[3])
    # 3/4 Molded cast-iron & brass collar ring between plinth & crimson cylinder (y=23..24)
    cv.hline(2, 12, 23, soot[6])
    cv.hline(4, 8, 23, soot[8])      # sunlit top-left plinth torus highlight
    cv.dot(13, 24, soot[0])
    cv.hline(3, 11, 24, soot[2])

    # 3) Cylindrical `crimson_enamel` Pillar Body (x=3..11, y=9..22)
    # Smooth cylindrical horizontal shading across columns x=3..11
    col_tones = {
        3: crm[2],
        4: crm[6],
        5: crm[9],                   # sunlit top-left cylinder highlight column!
        6: crm[8],
        7: crm[6],
        8: crm[5],
        9: crm[4],
        10: crm[2],
        11: crm[0],                  # material-colored deep crimson right contour
    }
    for y in range(9, 23):
        for x, c in col_tones.items():
            cv.dot(x, y, c)
    # Specular glossy crimson-ruby highlights along sunlit column x=5
    for sy in (10, 15, 16, 20, 21):
        cv.dot(5, sy, rub[11])
    # Leftcopper pneumatic return pipe hugging left flank (x=2, y=14..22)
    cv.vline(2, 15, 22, cop[6])
    cv.dot(2, 14, brs[9])            # brass elbow into pillar
    cv.dot(2, 16, cop[10])           # sunlit copper glint
    cv.dot(2, 19, brs[8])            # brass pipe clamp

    # 4) Brass Mail Slot Visor, Letter Glint & Royal Crown Emblem (x=4..10, y=11..21, ZERO text!)
    # Protruding curved `gilded_brass` hooded mail-slot visor (x=4..9, y=11..12)
    cv.hline(4, 9, 11, brs[11])
    cv.hline(5, 7, 11, brs[13])      # gleaming brass visor ridge
    cv.hline(4, 9, 12, brs[7])
    # Dark recessed mail slot opening (x=5..8, y=13) + crisp corner of a posted envelope!
    cv.hline(5, 8, 13, crm[0])
    cv.hline(5, 6, 13, lin[12])      # white/cream letter corner slipping into slot!
    cv.hline(4, 9, 14, brs[9])       # lower brass slot lip

    # Recessed collection-door seam & purely pictorial embossed brass crown motif (ZERO letters!)
    cv.vline(4, 15, 21, crm[4])
    cv.vline(9, 15, 21, crm[1])
    cv.hline(5, 8, 21, crm[2])
    # Tiny 3-point embossed brass crown ornament (x=6..8, y=16..18)
    cv.dot(6, 16, brs[11])
    cv.dot(7, 15, brs[13])           # center crown peak
    cv.dot(8, 16, brs[9])
    cv.hline(6, 8, 17, brs[10])      # crown band
    cv.dot(7, 17, rub[10])           # tiny ruby jewel in crown band
    # Brass keyhole lock escutcheon on right of door (x=9, y=18..19)
    cv.dot(9, 18, brs[11])
    cv.dot(9, 19, brs[6])

    # 5) Glass Pneumatic Tube Sight-Cylinder (`aether_cyan`) & Brass Pressure Dial (x=11..14, y=8..22)
    # Upper & lower brass/copper pipe manifolds curving out of right flank (x=11..13)
    cv.hline(11, 13, 12, cop[8])
    cv.hline(11, 13, 21, cop[6])
    cv.dot(11, 22, brs[6])
    # Glowing `aether_cyan` glass pneumatic tube sight-cylinder (x=11..13, y=13..20)
    cv.vline(11, 13, 20, cyn[5])     # inner cyan glow washing pillar edge
    cv.vline(12, 13, 20, cyn[10])    # radiant cyan pneumatic core!
    cv.vline(13, 13, 20, gls[3])     # curved glass outer wall
    cv.dot(12, 13, cw[5])            # diagonal coolwhite glass glint top
    cv.dot(12, 14, cyn[11])
    cv.dot(12, 19, cyn[11])
    cv.dot(13, 18, cw[4])            # glass reflection streak
    # Miniature brass pneumatic dispatch capsule visible mid-flight inside tube (y=16..17)!
    cv.dot(12, 16, brs[12])
    cv.dot(12, 17, cop[9])
    # Brass protective tie-rod & mid collar on sight-cylinder
    cv.dot(14, 14, brs[7])
    cv.dot(14, 19, brs[6])

    # Round `gilded_brass` Pressure Dial Gauge perched atop sight-cylinder (x=11..14, y=8..11)
    cv.rect(11, 8, 14, 11, brs[8])
    cv.dot(11, 8, brs[12])           # sunlit brass bezel
    cv.dot(14, 8, brs[5])
    cv.dot(14, 11, brs[3])
    cv.rect(12, 9, 13, 10, ivo[11])  # crisp ivory dial face
    cv.dot(13, 9, crm[3])            # tiny pressure needle tick!

    # 6) Domed 3/4 `crimson_enamel` & `gilded_brass` Crown Cap & Finial (x=2..13, y=2..9)
    # Overhanging circular eaves collar with 3/4 curved brass rim (x=2..12, y=8..9)
    cv.hline(2, 12, 8, brs[10])
    cv.hline(4, 8, 8, brs[13])       # gleaming sunlit front-left brass eaves rim
    cv.hline(3, 11, 9, crm[1])       # cast eaves shadow under cap lip
    cv.dot(2, 9, crm[0])

    # Sculpted 3/4 domed crimson cap (y=4..7, tapering organically from x=3..11 to x=5..9)
    cv.hline(3, 11, 7, crm[6])
    cv.hline(4, 7, 7, crm[9])
    cv.hline(3, 11, 6, crm[7])
    cv.hline(4, 7, 6, crm[10])       # bright 3/4 top-left dome plane!
    cv.dot(5, 6, rub[12])            # glossy dome specular spot
    cv.dot(10, 6, crm[3])
    cv.dot(11, 6, crm[1])
    cv.hline(4, 10, 5, crm[8])
    cv.hline(5, 7, 5, crm[10])
    cv.dot(10, 5, crm[2])
    cv.hline(5, 9, 4, brs[9])        # brass crown collar ring at dome summit
    cv.dot(6, 4, brs[12])

    # Turned `gilded_brass` Royal Acorn/Spire Finial at Apex (x=6..8, y=1..3)
    cv.hline(6, 8, 3, brs[10])
    cv.dot(6, 3, brs[13])
    cv.hline(6, 8, 2, brs[11])
    cv.dot(7, 2, brs[13])
    cv.dot(7, 1, brs[12])            # finial tip

    return cv


# =============================================================================
# 6. sp-ogv2-v3-aframe-pub-sign.png (16x32, 1x2)
# =============================================================================
def gen_aframe_pub_sign() -> Canvas:
    cv = Canvas(16, 32)
    soot = P["boiler_soot"]
    asp = P["asphalt"]
    wal = P["walnut_burl"]
    tek = P["teak_varnish"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    grn = P["british_racing_green"]
    amb = P["gaslight_amber"]
    ivo = P["portland_ivory"]
    cw = P["coolwhite"]
    wht = P["white"]

    # 1) 2-Step Ground Contact Shadow under Front Feet & Splayed Rear Leg (y=26..31)
    # Distinct shadow bridge proving open A-frame straddle on sidewalk!
    cv.ellipse(7.0, 29.3, 5.8, 1.9, soot[2])
    cv.ellipse(12.2, 27.8, 3.2, 1.5, soot[2])
    cv.ellipse(6.5, 29.6, 4.2, 1.2, asp[0])
    cv.ellipse(13.0, 27.8, 2.0, 1.0, asp[0])

    # 2) Hinged Rear Board & Splayed Back Leg + Visible Side Strut Gap (x=10..15, y=8..28)
    # Splayed rear leg angles out from top hinge (x=11, y=8) down to rear foot (x=14, y=27),
    # leaving CLEAR open air at (x=11..12, y=18..26) between front & back boards!
    for ry in range(8, 28):
        rx = 11 + (ry - 8) // 6      # steps outward: 11 -> 12 -> 13 -> 14
        cv.dot(rx, ry, wal[4] if ry < 16 else wal[3])
        cv.dot(rx + 1, ry, wal[1] if ry < 22 else wal[0])
    # Rear board upper cross-rail peeking in 3/4 depth (y=9..15, x=11..12)
    cv.vline(11, 10, 15, wal[2])
    cv.hline(14, 15, 27, brs[6])     # brass ferrule shoe on rear A-frame foot!
    # Folding `gilded_brass` side spreader strut bar bridging the open A-frame gap at y=21!
    cv.hline(10, 13, 21, brs[9])
    cv.dot(11, 21, brs[12])          # gleaming brass pivot rivet in center of gap!
    cv.hline(11, 12, 22, wal[0])

    # 3) Front Angled 3/4 `walnut_burl` & `gilded_brass` Sign Frame (x=2..11, y=6..29)
    # Slanted 3/4 Top Hinge Crest Bar (front-left x=2..10 at y=8..9, stepping to x=11 at y=7..8)
    cv.hline(3, 11, 7, tek[9])       # 3/4 visible sunlit wooden top plane of crest bar!
    cv.hline(2, 10, 8, wal[7])       # front upper bevel of crest bar
    cv.hline(2, 10, 9, wal[4])
    # Twin brass top strap hinges & turned brass ball finials (x=3 & x=10)
    cv.dot(4, 7, brs[12])            # left brass hinge strap
    cv.dot(9, 7, brs[11])            # right brass hinge strap
    cv.dot(3, 6, brs[13])            # front-left brass finial ball
    cv.dot(3, 5, brs[10])
    cv.dot(10, 5, brs[12])           # back-right brass finial ball (1px higher in 3/4!)
    cv.dot(10, 6, brs[9])

    # Left & Right Carved Walnut Stiles + Sturdy Front Legs with Open Bottom Arch (y=9..29)
    # Left walnut stile (warmed near top by hanging amber gas lantern!)
    for ly in range(9, 29):
        if ly <= 14:
            c_in = tek[9]            # warm gaslight amber/teak radiosity on left stile!
            c_out = wal[3]
        else:
            c_in = wal[6]
            c_out = wal[0]           # material-colored dark walnut outer contour
        cv.dot(2, ly, c_out)
        cv.dot(3, ly, c_in)
    # Right foreground walnut stile (x=10, y=8..29)
    for ry in range(8, 29):
        cv.dot(10, ry, wal[5] if ry < 20 else wal[4])
        if ry >= 16:
            cv.dot(9, ry, wal[3])
    cv.vline(10, 25, 28, wal[4])
    cv.vline(9, 26, 28, wal[6])
    # Brass foot ferrules on both front legs (y=29, leaving x=4..8 open arch at y=27..29!)
    cv.hline(2, 3, 29, brs[9])
    cv.dot(3, 29, brs[12])
    cv.hline(9, 10, 29, brs[8])
    cv.dot(9, 29, brs[11])
    # Scalloped bottom walnut rail of sign panel (x=3..10, y=25..26)
    cv.hline(3, 10, 25, wal[5])
    cv.hline(4, 8, 26, wal[0])       # arched underside contour above open foot gap

    # 4) Recessed `british_racing_green` Enameled Sign Panel & Brass Bezel (x=4..9, y=10..24, ZERO text!)
    # Inner gilded-brass pinstripe bezel border
    cv.hline(4, 9, 10, brs[9])
    cv.hline(4, 9, 24, brs[7])
    # Rich British-racing-green vitreous enamel background (x=4..9, y=11..23)
    for py in range(11, 24):
        for px in range(4, 10):
            if px + py <= 17:
                gc = grn[5]          # subtle top-left sheen on green enamel
            elif px >= 8 or py >= 21:
                gc = grn[2]
            else:
                gc = grn[3]
            cv.dot(px, py, gc)
    cv.dot(4, 11, grn[7])            # corner enamel glint

    # 5) Embossed Golden Cogwheel & Foaming Copper Tankard Emblem (x=4..9, y=11..23, ZERO text!)
    # (A) Upper-Left Embossed Golden Cogwheel (center at x=6, y=14)
    # Gear ring & distinct teeth in gleaming `gilded_brass`
    cog_ring = [
        (5, 12, 12), (6, 11, 13), (7, 12, 11),  # top teeth & rim
        (4, 13, 11),              (8, 13, 9),   # side teeth
        (4, 14, 12),              (8, 14, 8),
        (4, 15, 9),               (8, 15, 7),
        (5, 16, 8),  (6, 16, 9),  (7, 16, 7),
    ]
    for gx, gy, tone in cog_ring:
        cv.dot(gx, gy, brs[tone])
    cv.rect(5, 13, 7, 15, brs[9])
    cv.dot(5, 13, brs[12])
    cv.dot(6, 14, grn[1])            # central dark green axle bore of cogwheel!

    # (B) Foreground Foaming `burnished_copper` Ale Tankard (x=5..9, y=15..22)
    # Billowy frothy `portland_ivory` / `white` foam head crowning the tankard (y=15..17)!
    cv.hline(5, 7, 16, ivo[11])
    cv.hline(6, 7, 15, wht[6])       # bright frothy peak
    cv.dot(5, 17, wht[6])            # tiny white foam drip spilling down left rim!
    cv.dot(8, 16, ivo[10])
    # Cylindrical `burnished_copper` tankard body (x=5..8, y=17..22)
    for ty in range(17, 23):
        cv.dot(5, ty, cop[9] if ty > 17 else wht[6])
        cv.dot(6, ty, cop[11])       # bright burnished copper highlight stripe!
        cv.dot(7, ty, cop[7])
        cv.dot(8, ty, cop[4])
    # Brass barrel-hoop bands on tankard top & base + right D-handle
    cv.hline(5, 8, 18, brs[11])
    cv.hline(5, 8, 22, brs[9])
    cv.hline(5, 8, 23, grn[0])       # crisp dark-green drop shadow beneath tankard
    # Brass D-handle on right of tankard (x=9, y=18..21)
    cv.dot(9, 18, brs[10])
    cv.vline(9, 19, 20, brs[8])
    cv.dot(9, 21, brs[6])

    # 6) Hooked Steaming Brass Gas Lantern at Top-Left Corner (x=0..3, y=2..14)
    # Delicate curling `coolwhite` steam wisp rising above lantern vent (x=1..2, y=2..5)
    cv.dot(2, 2, cw[3])
    cv.dot(1, 3, cw[4])
    cv.dot(1, 4, cw[5])
    cv.dot(2, 5, wht[5])
    # Scrolled brass swan-neck hook bracket from top-left stile (x=1..3, y=6..7)
    cv.hline(1, 2, 6, brs[11])
    cv.dot(1, 7, brs[9])
    cv.dot(2, 7, brs[7])
    # Hanging miniature brass lantern body (x=0..2, y=8..13)
    cv.hline(0, 2, 8, cop[9])        # burnished copper lantern pagoda cap
    cv.dot(1, 8, brs[13])
    cv.rect(0, 9, 2, 11, amb[10])    # warm glowing gaslight glass cage!
    cv.dot(1, 9, wht[6])             # incandescent gas mantle core!
    cv.dot(1, 10, amb[13])
    cv.dot(0, 10, amb[8])
    cv.dot(2, 10, amb[12])
    cv.hline(0, 2, 12, brs[8])       # brass lantern base cup
    cv.dot(1, 13, brs[5])            # bottom drop finial

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("sp-ogv2-v3-penny-farthing-duo.png", gen_penny_farthing_duo),
        ("sp-ogv2-v3-apothecary-vitrine.png", gen_apothecary_vitrine),
        ("sp-ogv2-v3-barrel-organ-cart.png", gen_barrel_organ_cart),
        ("sp-ogv2-v3-fruit-crate-display.png", gen_fruit_crate_display),
        ("sp-ogv2-v3-pneumatic-post-pillar.png", gen_pneumatic_post_pillar),
        ("sp-ogv2-v3-aframe-pub-sign.png", gen_aframe_pub_sign),
    ]

    failed = False
    print(
        f"{'Sprite':<40} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6}  {'Status':<6}  {'SHA256'}"
    )
    print("-" * 150)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<40} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6}  {status:<6}  {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
