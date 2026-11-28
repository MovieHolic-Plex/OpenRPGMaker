#!/usr/bin/env python3
"""OGv2 Phase-3 Agent P3-03: Modern Campus — Science, Coding & Maker Labs (Pure 1-Pass).

Generates 6 locked-palette 3/4 pixel-art sprites into:
  tiledata/modern-campus/ogv2-phase3-campus/pieces/

Targets:
  1. mc-ogv2-chem-fume-hood.png       (48x48, 3x3) - Chemistry lab exhaust fume hood
  2. mc-ogv2-sci-lab-island.png       (48x32, 3x2) - School science lab black-slate experiment island
  3. mc-ogv2-bio-skeleton-case.png    (32x48, 2x3) - Biology lab anatomical model & specimen cabinet
  4. mc-ogv2-coding-desk-row.png      (48x32, 3x2) - Computer lab 3-seat coding workstation row
  5. mc-ogv2-maker-3dprinter-bench.png(48x32, 3x2) - Campus makerspace 3D printer & robotics workbench
  6. mc-ogv2-campus-server-rack.png   (32x48, 2x3) - Engineering dept glass-door server & GPU cluster rack
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"

Color = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: Color) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mc-ogv2-chem-fume-hood.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_chem_fume_hood(R: dict[str, list[Color]]) -> Canvas:
    """Chemistry lab exhaust fume hood: top exhaust duct & control panel,
    sliding safety glass sash over distillation & colorful reagent flasks on
    dark chemical-resistant counter, base acid-storage cabinet doors.
    """
    c = Canvas(48, 48)
    cw = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    glass = R["glass"]
    teal = R["teal"]
    green = R["green"]
    blue = R["blue"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    pink = R["pink"]

    # Ground contact shadow (y=47)
    c.hline(4, 44, 47, R["pavement"][0])
    c.px(3, 47, R["pavement"][1])
    c.px(45, 47, R["pavement"][1])

    # 1) 3/4 Hood Roof Plane (x=4..43, y=4..8) + Right 3/4 Depth Side (x=43..44)
    c.hline(5, 42, 4, steel[2])
    for y in range(5, 9):
        xl = 4 if y >= 6 else 5
        xr = 43 if y >= 6 else 42
        for x in range(xl, xr + 1):
            if (x + y) % 9 in (0, 1):
                c.px(x, y, cw[4])
            elif x > 36:
                c.px(x, y, cw[2])
            else:
                c.px(x, y, cw[3])
    c.hline(4, 42, 8, cw[5])  # crisp sunlit front roof bevel
    c.vline(3, 6, 46, steel[1])
    c.vline(43, 6, 45, steel[2])
    c.vline(44, 7, 46, kuro[1])  # 3/4 right side depth edge

    # 2) Top Cylindrical Galvanized Exhaust Duct (x=18..29, y=0..6)
    c.hline(19, 28, 0, steel[2])
    c.hline(20, 27, 1, kuro[1])   # dark duct opening rim at ceiling
    c.hline(18, 29, 1, steel[4])
    c.hline(20, 26, 1, steel[1])
    for y in range(2, 6):
        c.px(18, y, steel[2])
        c.px(19, y, steel[4])
        c.px(20, y, steel[5])
        c.hline(21, 23, y, steel[6])  # bright cylindrical left-center sheen
        c.hline(24, 25, y, steel[4])
        c.hline(26, 27, y, steel[3])
        c.px(28, y, steel[2])
        c.px(29, y, steel[1])
    # Bolted damper collar ring on roof (y=5..6)
    c.hline(17, 30, 5, steel[3])
    c.hline(18, 29, 5, steel[5])
    for bx in (18, 21, 26, 29):
        c.px(bx, 5, kuro[2])
    c.hline(17, 30, 6, steel[2])
    c.hline(19, 28, 6, steel[4])
    c.hline(18, 30, 7, cw[1])  # contact shadow on hood roof

    # 3) Control Fascia Header Panel (x=4..43, y=9..12)
    c.rect(4, 9, 42, 12, cw[3])
    c.hline(4, 42, 9, cw[4])
    c.hline(4, 42, 12, steel[2])
    # Left digital airflow monitor & safe-flow bar (x=6..18, y=10..11)
    c.rect(6, 10, 18, 11, kuro[1])
    c.hline(7, 11, 10, green[4])
    c.px(8, 10, green[5])
    c.hline(7, 10, 11, green[3])
    c.px(13, 10, teal[4])
    c.px(14, 10, teal[5])
    c.px(16, 10, yellow[4])  # sash-height indicator dot
    c.px(17, 11, green[4])
    # Center louver vent slots (x=21..30, y=10..11)
    for lx in range(21, 31, 2):
        c.px(lx, 10, steel[2])
        c.px(lx, 11, steel[3])
    # Right fan & task-light rocker switches (x=34..40, y=10..11)
    c.rect(34, 10, 40, 11, steel[2])
    c.px(35, 10, orange[4])  # blower switch ON
    c.px(35, 11, orange[3])
    c.px(37, 10, teal[4])    # light switch ON
    c.px(37, 11, teal[3])
    c.px(39, 10, cw[5])      # aux switch
    c.px(39, 11, cw[3])

    # 4) Fume Chamber Side Piers & Recessed Interior (y=13..28)
    # Left & Right white powder-coated side piers
    c.rect(4, 13, 5, 28, cw[4])
    c.vline(5, 13, 28, kuro[2])   # left sash track channel
    c.rect(41, 13, 42, 28, cw[2])
    c.vline(41, 13, 28, kuro[2])  # right sash track channel

    # Interior white chemical baffle back wall (x=6..40, y=13..23)
    c.rect(6, 13, 40, 23, cw[2])
    c.hline(7, 39, 13, white[6])  # bright overhead LED light strip
    c.hline(6, 40, 14, cw[4])
    # Horizontal fume extraction baffle slots on back wall
    for sy in (16, 20):
        c.hline(8, 17, sy, steel[1])
        c.hline(20, 29, sy, steel[1])
        c.hline(32, 38, sy, steel[1])
    # Side interior walls in 3/4 perspective (left shaded wall x=6..7)
    c.rect(6, 14, 7, 24, cw[1])
    c.vline(40, 14, 24, steel[2])

    # Dark Epoxy/Slate 3/4 Work Counter inside Hood (x=6..40, y=24..28)
    c.hline(6, 40, 24, kuro[2])
    c.rect(6, 25, 40, 28, asphalt[1])
    c.hline(7, 39, 25, asphalt[2])
    c.hline(8, 36, 27, asphalt[2])
    # Small recessed cup sink on far right (x=36..39, y=26..27)
    c.rect(36, 26, 39, 27, kuro[0])

    # 5) Apparatus & Colorful Reagent Glassware on Counter (y=15..28)
    # (a) Left Reagent Flask Trio (x=8..17)
    # Amber stock reagent bottle (x=8..10, y=21..26)
    c.px(9, 21, kuro[2])          # screw cap
    c.rect(8, 22, 10, 26, orange[3])
    c.vline(8, 22, 25, orange[4])
    c.px(8, 23, yellow[5])        # glass glint
    c.px(9, 24, white[5])         # tiny hazard label square
    # Cyan/Blue Erlenmeyer flask (x=11..14, y=20..27)
    c.hline(12, 13, 20, glass[5])
    c.hline(12, 13, 21, glass[4])
    c.hline(11, 14, 22, glass[5])
    c.rect(11, 23, 14, 26, blue[4])
    c.hline(11, 13, 23, glass[6])  # meniscus
    c.px(11, 24, white[6])
    c.vline(14, 23, 26, blue[2])
    c.hline(11, 14, 27, glass[3])
    # Magenta/Pink volumetric flask (x=15..17, y=21..27)
    c.px(16, 21, glass[6])
    c.px(16, 22, glass[4])
    c.px(16, 23, glass[5])
    c.rect(15, 24, 17, 27, pink[4])
    c.px(15, 24, white[6])
    c.px(17, 26, pink[2])

    # (b) Center Distillation Apparatus on Retort Stand (x=19..34, y=15..27)
    # Vertical steel retort rod & base (x=19, y=15..27)
    c.vline(19, 15, 27, steel[4])
    c.hline(18, 21, 27, kuro[2])
    # Clamp holding round-bottom flask (x=19..21, y=19)
    c.hline(19, 21, 19, steel[3])
    # Red/grey electric heating mantle (x=20..24, y=24..27)
    c.rect(20, 24, 24, 27, red[3])
    c.hline(20, 23, 24, orange[4])  # glowing heating element rim
    c.vline(24, 24, 27, red[1])
    c.px(21, 26, green[4])          # mantle indicator dot
    # Boiling round-bottom flask with amber-gold reaction liquid (x=20..24, y=19..23)
    c.hline(21, 23, 18, glass[5])   # distillation head neck
    c.px(22, 17, red[4])            # thermometer top bulb
    c.px(22, 19, glass[6])
    c.rect(20, 20, 24, 23, glass[4])
    c.rect(20, 21, 24, 23, yellow[4])
    c.hline(21, 23, 21, yellow[5])  # bubbling meniscus
    c.px(20, 20, white[6])
    c.px(24, 23, orange[3])
    # Diagonal Liebig water condenser (x=24..31, y=18..22)
    c.px(24, 18, glass[5])
    c.px(25, 19, teal[5])
    c.px(26, 19, glass[6])
    c.px(26, 20, teal[4])
    c.px(27, 20, teal[5])
    c.px(28, 20, glass[6])
    c.px(28, 21, teal[4])
    c.px(29, 21, teal[5])
    c.px(30, 21, glass[5])
    c.px(30, 22, teal[3])
    c.px(31, 22, glass[6])
    # Orange silicone cooling water hoses dropping from condenser
    c.vline(26, 21, 25, orange[4])
    c.vline(29, 22, 26, orange[3])
    # Receiving beaker with emerald-cyan distillate (x=31..34, y=23..27)
    c.vline(31, 23, 27, glass[6])
    c.vline(34, 23, 27, glass[3])
    c.rect(32, 24, 33, 27, green[4])
    c.hline(32, 33, 24, green[5])
    c.hline(31, 34, 27, glass[4])

    # (c) Right Graduated Cylinder & Gas/Water Utility Taps (x=36..39)
    c.vline(36, 20, 26, glass[5])
    c.vline(37, 22, 26, teal[4])
    c.hline(35, 37, 26, glass[4])
    # Color-coded lab utility turret on right pier
    c.px(39, 22, yellow[4])  # gas cock
    c.px(39, 23, steel[4])
    c.px(38, 23, steel[5])   # nozzle

    # 6) Half-Lowered Sliding Tempered Safety Glass Sash (x=6..40, y=13..22)
    # Subtle diagonal specular streaks on safety glass pane (preserving apparatus clarity)
    for gx, gy in [
        (8, 15), (9, 14), (10, 13),
        (13, 18), (14, 17), (15, 16), (16, 15),
        (27, 16), (28, 15), (29, 14),
        (34, 19), (35, 18), (36, 17),
    ]:
        c.px(gx, gy, white[6])
    for gx, gy in [(9, 15), (14, 18), (28, 16), (35, 19)]:
        c.px(gx, gy, glass[5])
    # Sash side stiles & yellow safety stop blocks
    c.vline(6, 13, 21, glass[4])
    c.vline(40, 13, 21, glass[3])
    c.px(6, 20, yellow[4])
    c.px(40, 20, yellow[4])
    # Aerodynamic brushed-steel sash bottom handle bar at y=22 (aperture y=23..28 open!)
    c.hline(6, 40, 21, glass[5])
    c.hline(6, 40, 22, steel[5])
    c.hline(12, 34, 22, kuro[2])   # recessed grip bar
    c.hline(13, 33, 22, steel[6])  # chrome grab handle highlight

    # 7) Countertop Airfoil Sill & Spill Lip (x=2..45, y=29..31)
    c.hline(2, 44, 29, asphalt[4])
    c.hline(4, 38, 29, asphalt[5])
    c.hline(2, 44, 30, kuro[2])
    # Airfoil intake slots along front sill
    for sx in range(6, 41, 4):
        c.hline(sx, sx + 1, 30, kuro[0])
    c.hline(3, 44, 31, kuro[0])
    c.px(45, 29, asphalt[2])
    c.px(45, 30, kuro[1])

    # 8) Base Acid & Flammables Storage Cabinet (x=4..42, y=32..46)
    c.rect(4, 32, 42, 44, cw[3])
    # Left Acid/Corrosive Door (x=4..22, y=32..44)
    c.rect(5, 33, 22, 43, cw[3])
    c.hline(5, 21, 33, cw[4])
    c.vline(5, 33, 43, cw[4])
    c.hline(5, 22, 43, steel[3])
    c.vline(23, 32, 44, kuro[1])  # center door seam
    # Chrome vertical handle
    c.px(21, 36, white[6])
    c.vline(21, 37, 39, steel[5])
    # Geometric Hazard Diamond Icon (Yellow/Black corrosive diamond, zero text)
    c.px(12, 36, yellow[5])
    c.hline(11, 13, 37, yellow[4])
    c.px(12, 37, kuro[1])
    c.px(12, 38, orange[4])
    # Louver vents near bottom of acid door
    for vy in (40, 42):
        c.hline(9, 16, vy, steel[2])

    # Right Solvent/Flammables Door (x=24..42, y=32..44)
    c.rect(24, 33, 41, 43, cw[2])
    c.hline(24, 40, 33, cw[3])
    c.vline(24, 33, 42, cw[4])
    c.hline(24, 41, 43, steel[2])
    # Chrome vertical handle
    c.px(25, 36, white[6])
    c.vline(25, 37, 39, steel[5])
    # Geometric Red Flame-Diamond Hazard Icon (zero text)
    c.px(33, 36, red[4])
    c.hline(32, 34, 37, red[4])
    c.px(33, 37, yellow[5])
    c.px(33, 38, red[3])
    for vy in (40, 42):
        c.hline(30, 37, vy, steel[2])

    # Chemical-resistant dark kickplate plinth (y=45..46)
    c.hline(4, 43, 45, asphalt[1])
    c.hline(4, 43, 46, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 2. mc-ogv2-sci-lab-island.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_sci_lab_island(R: dict[str, list[Color]]) -> Canvas:
    """School science lab black-slate experiment island: wide dark slate 3/4
    tabletop with twin goosenecks/sink, Erlenmeyer flasks (cyan/emerald/amber),
    test-tube rack, microscope & Bunsen burner flame, timber base & tucked stools.
    """
    c = Canvas(48, 32)
    asphalt = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    glass = R["glass"]
    teal = R["teal"]
    green = R["green"]
    blue = R["blue"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    pink = R["pink"]
    navy = R["navy"]

    # Ground contact shadow (y=30..31)
    c.hline(3, 44, 30, R["pavement"][0])
    c.hline(6, 13, 31, R["pavement"][0])
    c.hline(20, 27, 31, R["pavement"][0])
    c.hline(34, 41, 31, R["pavement"][0])

    # 1) Timber Island Base Cabinet & Knee-Well Bays (x=3..44, y=18..29)
    c.rect(3, 18, 44, 29, dwood[1])
    c.hline(3, 44, 18, dwood[0])  # deep shadow under slate overhang
    # Timber structural piers at x=3..5, x=17..19, x=28..30, x=42..44
    for px1, px2 in [(3, 5), (17, 19), (28, 30), (42, 44)]:
        c.rect(px1, 19, px2, 29, cedar[3])
        c.vline(px1, 19, 28, cedar[4])
        c.vline(px2, 19, 29, wood[2])
        c.hline(px1, px2, 29, dwood[2])
    # Timber top apron rail across island front (y=19..20)
    c.hline(4, 43, 19, cedar[3])
    c.hline(4, 43, 20, wood[3])
    # Dual power outlet plates on center piers
    c.rect(18, 22, 19, 24, steel[4])
    c.px(18, 23, kuro[1])
    c.rect(28, 22, 29, 24, steel[4])
    c.px(29, 23, kuro[1])
    # Center-back oak cupboard door visible between center piers (x=20..27, y=21..28)
    c.rect(20, 21, 27, 28, wood[3])
    c.rect(21, 22, 26, 27, wood[2])
    c.px(23, 24, yellow[4])
    c.px(24, 24, yellow[4])

    # 2) Three Tucked Lab Stools in Knee Bays (x=7..14, x=20..27, x=33..40)
    for sx in (7, 20, 33):
        # Round cushioned lab stool top (navy/slate vinyl + warm wood rim, y=21..23)
        c.hline(sx + 1, sx + 6, 21, navy[3])
        c.hline(sx + 2, sx + 5, 21, navy[4])
        c.hline(sx, sx + 7, 22, navy[2])
        c.px(sx + 1, 22, navy[4])
        c.hline(sx, sx + 7, 23, cedar[4])  # laminated birch/oak seat base ring
        c.px(sx + 7, 23, wood[2])
        # Tubular steel legs & circular chrome footring (y=24..30)
        c.vline(sx + 1, 24, 29, steel[4])
        c.vline(sx + 6, 24, 29, steel[2])
        c.vline(sx + 3, 24, 28, steel[1])  # back third leg
        c.hline(sx + 1, sx + 6, 27, steel[5])  # chrome footring
        c.px(sx + 6, 27, steel[3])
        # Rubber glides on floor
        c.px(sx + 1, 30, kuro[1])
        c.px(sx + 6, 30, kuro[1])

    # 3) Wide Black-Slate 3/4 Tabletop (x=1..46, y=7..17)
    c.hline(3, 44, 7, kuro[2])
    for y in range(8, 16):
        xl = 2 if y == 8 else 1
        xr = 45 if y == 8 else 46
        for x in range(xl, xr + 1):
            if x == xl:
                col = asphalt[2]
            elif x == xr:
                col = kuro[0]
            elif (x + y * 2) % 11 == 0:
                col = asphalt[3]  # subtle slate mineral sheen
            elif y >= 14 and 4 <= x <= 38:
                col = asphalt[2]
            else:
                col = asphalt[1] if x < 36 else kuro[1]
            c.px(x, y, col)
    # Crisp 2px thick chemical-slate front bullnose edge (y=16..17)
    c.hline(1, 46, 16, asphalt[4])
    c.hline(4, 34, 16, asphalt[5])
    c.px(1, 16, asphalt[2])
    c.px(46, 16, kuro[1])
    c.hline(1, 46, 17, kuro[1])
    c.px(46, 17, kuro[0])

    # 4) Center Recessed Epoxy Sink & Twin Gooseneck Lab Faucets (x=19..28, y=2..13)
    # Recessed dark basin (x=19..28, y=9..13)
    c.hline(19, 28, 9, kuro[0])
    c.rect(19, 10, 28, 13, kuro[0])
    c.hline(20, 27, 13, asphalt[2])
    c.vline(19, 9, 13, kuro[2])
    c.vline(28, 9, 13, asphalt[2])
    c.px(23, 12, steel[4])  # stainless strainer drain
    c.px(24, 12, steel[3])
    # Twin tall chrome gooseneck faucets (Left x=20..22, Right x=25..27)
    for fx, tap_col in [(20, blue[4]), (25, red[4])]:
        c.hline(fx + 1, fx + 2, 2, steel[6])
        c.px(fx, 3, steel[5])
        c.px(fx + 2, 3, steel[4])
        c.px(fx + 2, 4, cw[4])   # spout tip
        c.px(fx + 2, 5, glass[5])  # tiny water droplet glint
        c.vline(fx, 4, 8, steel[5])
        c.vline(fx + 1, 6, 8, steel[3])
        c.hline(fx - 1, fx + 1, 8, steel[4])  # deck escutcheon
        c.px(fx - 1, 7, tap_col)              # color-coded wrist blade

    # 5) Left Experiment Zone: Bunsen Burner Flame, Flasks & Test-Tube Rack (x=4..18)
    # (a) Bunsen Burner + Roaring Blue/Amber Flame (x=4..7, y=3..12)
    c.px(5, 3, orange[4])         # outer flame tip
    c.px(5, 4, yellow[5])         # luminous tip
    c.px(6, 4, orange[4])
    c.px(5, 5, glass[6])          # hot inner blue-cyan cone
    c.px(6, 5, blue[4])
    c.px(5, 6, blue[5])
    c.vline(5, 7, 10, steel[5])   # burner barrel
    c.vline(6, 7, 10, steel[3])
    c.px(6, 9, yellow[4])         # brass air-collar ring
    c.hline(4, 7, 11, steel[4])   # heavy cast base
    c.hline(4, 7, 12, kuro[2])
    c.hline(7, 9, 11, orange[3])  # gas hose to table turret
    c.px(9, 10, yellow[4])        # gas turret tap

    # (b) Trio of Erlenmeyer Flasks: Cyan, Emerald & Amber (x=10..18, y=5..14)
    # Cyan Erlenmeyer (x=10..12, y=6..11)
    c.px(11, 6, glass[6])
    c.px(11, 7, glass[4])
    c.hline(10, 12, 8, glass[5])
    c.rect(10, 9, 12, 11, teal[4])
    c.px(10, 9, glass[6])
    c.px(11, 9, teal[5])
    c.px(12, 11, teal[2])
    # Emerald Erlenmeyer (x=14..16, y=5..10)
    c.px(15, 5, glass[6])
    c.px(15, 6, glass[4])
    c.hline(14, 16, 7, glass[5])
    c.rect(14, 8, 16, 10, green[4])
    c.px(14, 8, white[6])
    c.px(15, 8, green[5])
    c.px(16, 10, green[2])
    # Amber Erlenmeyer (x=14..17, y=10..15)
    c.hline(15, 16, 10, glass[6])
    c.hline(15, 16, 11, glass[4])
    c.hline(14, 17, 12, yellow[5])
    c.rect(14, 13, 17, 15, orange[4])
    c.px(14, 13, white[6])
    c.vline(17, 13, 15, orange[2])

    # (c) Wooden Test-Tube Rack (x=5..12, y=12..15)
    c.hline(5, 12, 13, cedar[4])  # upper rack rail
    c.hline(5, 12, 15, cedar[3])  # base rail
    c.vline(5, 13, 15, wood[3])
    c.vline(12, 13, 15, wood[2])
    for tx, tcol in [(6, red[4]), (8, blue[4]), (9, green[4]), (11, yellow[5])]:
        c.px(tx, 11, glass[6])
        c.px(tx, 12, tcol)
        c.px(tx, 14, tcol)

    # 6) Right Zone: Compound Binocular Microscope & Lab Notebook (x=30..44)
    # Compound Microscope (x=30..35, y=3..13)
    c.px(30, 3, kuro[2])          # tilted ocular eyepieces
    c.px(31, 3, kuro[3])
    c.px(31, 4, cw[5])            # optical head
    c.px(32, 4, cw[4])
    c.px(33, 5, cw[5])            # curved white arm
    c.vline(34, 6, 10, cw[4])
    c.vline(35, 7, 10, cw[2])
    c.px(32, 6, steel[5])         # objective nosepiece turret
    c.px(31, 7, steel[4])         # objective lens
    c.px(32, 7, yellow[4])        # 40x band
    c.hline(30, 33, 8, kuro[2])   # mechanical stage
    c.hline(31, 32, 8, glass[6])  # glass slide
    c.px(31, 8, pink[4])          # stained bio specimen
    c.px(34, 9, kuro[2])          # focus knob
    c.px(32, 10, yellow[5])       # bottom LED illuminator glow
    c.hline(30, 35, 11, cw[3])    # horseshoe base
    c.hline(30, 35, 12, kuro[2])

    # Open Lab Notebook & Dropper Bottle on Far Right (x=37..44, y=9..14)
    c.rect(37, 11, 43, 14, white[6])
    c.vline(40, 11, 14, cw[3])    # center spine crease
    c.hline(38, 39, 12, blue[3])  # lab notes
    c.hline(41, 42, 12, teal[4])  # plotted curve
    c.hline(38, 39, 13, cw[3])
    c.hline(37, 43, 14, cw[4])    # page thickness
    c.px(44, 12, red[4])          # red pen beside notebook
    c.px(44, 13, red[3])
    # Cobalt-blue reagent dropper bottle (x=38..39, y=7..10)
    c.px(38, 7, kuro[2])          # rubber pipette bulb
    c.rect(38, 8, 39, 10, blue[3])
    c.px(38, 8, blue[5])

    return c


# ---------------------------------------------------------------------------
# 3. mc-ogv2-bio-skeleton-case.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_bio_skeleton_case(R: dict[str, list[Color]]) -> Canvas:
    """Biology lab anatomical model & specimen cabinet:
    Left: standing white anatomical skeleton model on wheeled stand.
    Right: tall wood-and-glass cabinet displaying specimen jars & microscope.
    """
    c = Canvas(32, 48)
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    kinari = R["kinari"]
    glass = R["glass"]
    steel = R["steel"]
    kuro = R["kuro"]
    teal = R["teal"]
    green = R["green"]
    foliage = R["foliage"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    pink = R["pink"]
    blue = R["blue"]

    # Ground contact shadows (y=46..47)
    c.hline(2, 10, 46, R["pavement"][0])
    c.hline(13, 30, 47, R["pavement"][0])

    # =========================================================================
    # RIGHT HALF: Tall Walnut/Oak & Glass Specimen Cabinet (x=13..30, y=2..46)
    # =========================================================================
    # 1) 3/4 Top Wood Cornice (x=13..30, y=2..6)
    c.hline(14, 29, 2, wood[1])
    c.rect(14, 3, 24, 4, cedar[4])
    c.rect(25, 3, 29, 4, cedar[3])
    c.hline(14, 23, 5, cedar[5])  # sunlit front cornice bevel
    c.hline(24, 29, 5, cedar[4])
    c.hline(13, 29, 6, wood[1])
    c.vline(13, 3, 46, wood[2])
    c.vline(29, 3, 45, wood[2])
    c.vline(30, 4, 46, dwood[0])  # 3/4 right cabinet side edge

    # Top Botanical Fern Pot & Anatomical Model Box on Cornice (y=0..4)
    c.px(16, 0, foliage[5])
    c.px(18, 0, foliage[4])
    c.hline(15, 19, 1, foliage[4])
    c.px(16, 1, foliage[6])
    c.px(19, 1, foliage[2])
    c.rect(16, 2, 18, 4, R["brick"][4])
    c.px(16, 2, R["brick"][5])
    c.px(18, 4, R["brick"][2])
    # Labelled specimen archive box on right cornice (x=22..27, y=1..4)
    c.rect(22, 1, 27, 4, cream[4])
    c.hline(22, 26, 1, cream[6])
    c.px(24, 2, teal[3])
    c.vline(27, 2, 4, cream[2])

    # 2) Upper Glass Display Cabinet Body (x=13..30, y=7..33)
    c.rect(14, 7, 28, 33, dwood[1])  # deep dark cabinet interior
    for sy in (7, 16, 25):
        c.hline(14, 28, sy, dwood[0])

    # Shelf 1 (y=8..14): Three Preserved Formalin Specimen Jars
    # Jar A (x=15..17, y=9..14): Green frog/leaf in teal fluid
    c.hline(15, 17, 9, kuro[2])
    c.rect(15, 10, 17, 14, teal[2])
    c.px(15, 11, glass[6])
    c.px(16, 11, foliage[5])
    c.px(16, 12, green[5])
    c.px(16, 13, foliage[4])
    # Jar B (x=19..21, y=8..14): Amber marine starfish/cephalopod specimen
    c.hline(19, 21, 8, steel[4])
    c.rect(19, 9, 21, 14, yellow[2])
    c.px(19, 10, white[6])
    c.px(20, 10, orange[4])
    c.px(20, 11, orange[5])
    c.px(20, 12, red[4])
    # Jar C (x=24..27, y=9..14): Tall botanical/coral jar in cyan glass
    c.hline(25, 26, 9, kuro[2])
    c.rect(24, 10, 27, 14, glass[3])
    c.px(24, 11, white[6])
    c.px(25, 11, pink[4])
    c.px(26, 12, pink[5])
    c.px(25, 13, pink[3])
    # Shelf 1 wood plank (y=15)
    c.hline(14, 28, 15, cedar[4])
    c.hline(23, 28, 15, cedar[3])

    # Shelf 2 (y=17..23): Pinned Butterfly Frame + Anatomical Heart Jar + Mini Skull
    # Entomology frame (x=15..19, y=17..23)
    c.rect(15, 17, 19, 23, cream[5])
    c.px(16, 18, blue[4])    # morpho butterfly wings
    c.px(18, 18, blue[4])
    c.px(17, 19, kuro[1])
    c.px(16, 21, orange[4])  # monarch butterfly wings
    c.px(18, 21, orange[4])
    c.px(17, 21, kuro[1])
    # Red anatomical heart/organ jar (x=23..25, y=18..23)
    c.hline(23, 25, 18, steel[4])
    c.rect(23, 19, 25, 23, glass[2])
    c.px(23, 20, glass[6])
    c.px(24, 20, red[4])
    c.px(24, 21, red[3])
    c.px(24, 22, pink[3])
    # Comparative hominid skull cast (x=26..28, y=20..23)
    c.rect(26, 20, 28, 22, cream[5])
    c.px(26, 20, white[6])
    c.px(26, 21, kuro[1])
    c.px(28, 21, kuro[1])
    c.hline(26, 27, 23, cream[3])
    # Shelf 2 wood plank (y=24)
    c.hline(14, 28, 24, cedar[4])
    c.hline(23, 28, 24, cedar[3])

    # Shelf 3 (y=26..32): Brass Microscope + Slide Box + Specimen Jar
    # Brass & black monocular microscope (x=15..18, y=26..32)
    c.px(16, 26, kuro[3])
    c.vline(16, 27, 29, yellow[5])
    c.px(17, 28, yellow[4])
    c.vline(17, 29, 31, kuro[2])
    c.hline(15, 17, 30, glass[5])
    c.hline(15, 18, 32, yellow[4])
    # Slide box & emerald specimen jar (x=23..27, y=27..32)
    c.rect(23, 29, 25, 32, wood[4])
    c.hline(23, 25, 29, cedar[5])
    c.hline(26, 28, 27, kuro[2])
    c.rect(26, 28, 28, 32, teal[3])
    c.px(26, 29, white[6])
    c.px(27, 30, green[5])

    # Glass Door Mullion, Wood Frame & Diagonal Glass Reflections (y=7..33)
    c.vline(14, 7, 33, cedar[3])
    c.vline(21, 7, 33, wood[2])   # center vertical wood door stile
    c.vline(22, 7, 33, cedar[3])
    c.vline(28, 7, 33, wood[2])
    c.hline(14, 28, 33, cedar[4])
    # Crisp glass reflection streaks across left & right panes
    for gx, gy in [(15, 8), (16, 7), (18, 16), (19, 15), (24, 8), (25, 7), (26, 25), (27, 24)]:
        c.px(gx, gy, white[6])
    # Brass glass-door handles
    c.vline(20, 19, 21, yellow[5])
    c.vline(23, 19, 21, yellow[4])

    # 3) Lower Wood Storage Cabinet Doors & Plinth (x=13..30, y=34..46)
    c.hline(14, 28, 34, wood[1])
    # Left wood door (x=14..21, y=35..44)
    c.rect(14, 35, 21, 44, cedar[3])
    c.hline(14, 20, 35, cedar[4])
    c.rect(15, 36, 19, 43, wood[4])
    c.vline(21, 35, 44, dwood[1])
    c.vline(20, 38, 39, yellow[5])
    # Right wood door (x=22..28, y=35..44)
    c.rect(22, 35, 28, 44, cedar[2])
    c.hline(22, 27, 35, cedar[3])
    c.rect(24, 36, 27, 43, wood[3])
    c.vline(23, 38, 39, yellow[4])
    # Base plinth (y=45..46)
    c.hline(13, 29, 45, wood[1])
    c.hline(13, 30, 46, dwood[0])

    # =========================================================================
    # LEFT HALF: Standing White Anatomical Skeleton on Wheeled Stand (x=1..11)
    # =========================================================================
    # 1) Chrome Support Pole & 5-Star Wheeled Medical Stand Base (x=1..11, y=7..46)
    c.vline(6, 9, 43, steel[3])  # rear vertical metal support rod
    # 3/4 Cross Base & Caster Wheels (y=42..46)
    c.hline(4, 8, 42, cw[4])
    c.hline(2, 10, 43, cw[5])
    c.px(6, 43, steel[5])
    c.hline(2, 10, 44, steel[3])
    # 4 visible caster wheels on base tips
    for wx in (2, 5, 8, 10):
        c.px(wx, 45, kuro[2])
        c.px(wx, 46, kuro[1])

    # 2) Cranium, Orbit Sockets & Mandible (x=4..8, y=5..10)
    c.hline(5, 7, 5, white[6])
    c.hline(4, 8, 6, white[6])
    c.px(8, 6, cream[5])
    c.hline(4, 8, 7, cream[5])
    c.px(4, 7, white[6])
    c.px(5, 7, kuro[1])          # left eye socket
    c.px(6, 7, white[5])         # nasal bridge
    c.px(7, 7, kuro[1])          # right eye socket
    c.hline(4, 8, 8, cream[5])
    c.px(6, 8, kuro[2])          # nasal aperture
    c.hline(5, 7, 9, white[6])   # maxilla teeth row
    c.hline(5, 7, 10, cream[4])  # mandible jawbone

    # 3) Cervical Spine, Clavicles & Ribcage (x=2..10, y=11..19)
    c.px(6, 11, cream[4])        # neck vertebra
    c.hline(3, 9, 12, white[6])  # broad clavicles / shoulder girdle
    c.px(3, 12, cream[5])
    c.px(9, 12, cream[4])
    # Ribcage with alternating bright ribs & dark intercostal spaces (x=4..8, y=13..19)
    for ry in range(13, 19):
        if ry % 2 == 1:
            c.hline(4, 8, ry, white[6] if ry < 17 else cream[5])
            c.px(8, ry, cream[4])
        else:
            c.px(4, ry, cream[5])
            c.px(5, ry, kuro[1])   # left intercostal cavity
            c.px(6, ry, white[5])  # central sternum
            c.px(7, ry, kuro[1])   # right intercostal cavity
            c.px(8, ry, cream[3])
    # Floating lower ribs at y=19
    c.px(4, 19, cream[4])
    c.px(6, 19, cream[5])
    c.px(8, 19, kinari[2])

    # 4) Hanging Articulated Arms & Bony Hands (x=2 & x=10, y=13..26)
    # Left arm (x=2..3)
    c.vline(2, 13, 17, white[6])   # humerus
    c.px(2, 18, cream[4])          # elbow joint
    c.vline(2, 19, 23, cream[5])   # radius/ulna
    c.px(2, 24, white[5])          # carpals/hand
    c.px(3, 24, cream[4])
    c.px(2, 25, cream[4])
    # Right arm (x=9..10)
    c.vline(10, 13, 17, cream[5])
    c.px(10, 18, kinari[2])
    c.vline(10, 19, 23, cream[4])
    c.px(10, 24, cream[5])
    c.px(9, 24, kinari[2])
    c.px(10, 25, cream[3])

    # 5) Lumbar Spine & Iliac Pelvis (x=4..8, y=20..25)
    c.vline(6, 20, 22, cream[5])
    c.px(6, 21, white[6])
    # Butterfly pelvis girdle (y=22..25)
    c.hline(4, 8, 22, white[6])
    c.px(6, 22, cream[4])
    c.hline(4, 8, 23, cream[5])
    c.px(4, 23, white[6])
    c.px(5, 24, kuro[1])          # left obturator foramen
    c.px(7, 24, kuro[1])          # right obturator foramen
    c.px(4, 24, cream[5])
    c.px(6, 24, cream[4])         # sacrum
    c.px(8, 24, cream[3])
    c.px(4, 25, cream[4])
    c.px(8, 25, kinari[2])

    # 6) Femurs, Patellae, Tibia/Fibula & Skeletal Feet (y=26..41)
    # Left leg (x=4..5) & Right leg (x=7..8)
    c.vline(4, 26, 32, white[6])  # left femur
    c.vline(8, 26, 32, cream[5])  # right femur
    c.px(4, 33, cream[4])         # left patella knee joint
    c.px(5, 33, white[6])
    c.px(7, 33, cream[5])         # right patella knee joint
    c.px(8, 33, kinari[2])
    # Lower legs (tibia + fibula hint, y=34..39)
    c.vline(4, 34, 39, cream[4])
    c.vline(5, 34, 39, white[6])
    c.vline(7, 34, 39, cream[5])
    c.vline(8, 34, 39, kinari[2])
    # Articulated skeletal feet resting above base (y=40..41)
    c.hline(3, 5, 40, white[6])
    c.hline(3, 5, 41, cream[4])
    c.hline(7, 9, 40, cream[5])
    c.hline(7, 9, 41, kinari[2])

    return c


# ---------------------------------------------------------------------------
# 4. mc-ogv2-coding-desk-row.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_coding_desk_row(R: dict[str, list[Color]]) -> Canvas:
    """Computer lab 3-seat coding workstation row: 3 sleek widescreen monitors
    showing dark-mode syntax-highlighted code blocks, keyboards, mice, privacy
    divider strip & 3 tucked blue mesh task chairs.
    """
    c = Canvas(48, 32)
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    steel = R["steel"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    tile = R["tile"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    green = R["green"]
    pink = R["pink"]
    yellow = R["yellow"]
    orange = R["orange"]

    # Ground contact shadows under legs & 3 chair 5-star bases (y=30..31)
    c.hline(2, 45, 30, R["pavement"][1])
    for cx in (6, 20, 34):
        c.hline(cx, cx + 7, 31, R["pavement"][0])

    # 1) Rear Acoustic Privacy Divider Strip (x=2..45, y=1..10)
    c.hline(2, 45, 1, steel[5])   # brushed aluminum top trim cap
    c.rect(2, 2, 45, 9, tile[2])  # acoustic felt screen in slate-teal
    for px in range(3, 45, 2):
        c.px(px, 2, tile[3])
    c.vline(2, 1, 10, steel[3])
    c.vline(45, 1, 10, steel[2])

    # 2) Wide 3/4 Light-Birch & Coolwhite Coding Desk (x=1..46, y=10..17)
    # Under-desk modesty shadow & mini PC boxes first (y=18..29)
    c.rect(2, 18, 45, 23, kuro[0])
    # Steel desk frame end legs (x=2..3 and x=44..45, y=18..29)
    c.rect(2, 18, 3, 29, steel[3])
    c.vline(2, 18, 29, steel[4])
    c.rect(44, 18, 45, 29, steel[2])
    c.vline(45, 18, 29, kuro[1])
    # Compact under-desk mini workstation PCs at dividers (x=15..17, x=29..31, y=19..25)
    for pcx in (15, 29):
        c.rect(pcx, 19, pcx + 2, 25, kuro[2])
        c.px(pcx + 1, 20, teal[4])  # glowing cyan power LED
        c.px(pcx + 1, 22, steel[4])

    # 3/4 Desktop Plane (x=1..46, y=10..17)
    c.hline(2, 45, 10, cw[3])
    c.rect(1, 11, 46, 15, cw[5])
    c.hline(2, 45, 11, cw[4])  # rear cable channel strip
    for gx in (10, 24, 38):
        c.hline(gx, gx + 1, 11, kuro[2])  # cable grommets
    # Subtle warm birch/laminate sheen toward front
    c.hline(2, 45, 15, white[6])
    c.vline(1, 11, 16, steel[3])
    c.vline(46, 11, 16, steel[1])
    # Crisp front desk edge bevel & steel under-apron (y=16..17)
    c.hline(1, 46, 16, cw[3])
    c.hline(4, 40, 16, cw[4])
    c.hline(1, 46, 17, kuro[2])

    # 3) Three Sleek Widescreen Monitors with Dark-Mode Syntax Code (y=2..11)
    monitor_xs = [4, 18, 32]  # each monitor is 12px wide: mx..mx+11
    for idx, mx in enumerate(monitor_xs):
        # Matte charcoal ultra-thin bezel (mx..mx+11, y=2..9)
        c.rect(mx, 2, mx + 11, 9, kuro[1])
        c.hline(mx, mx + 10, 2, kuro[3])
        c.px(mx + 5, 2, steel[5])      # webcam dot
        c.vline(mx + 11, 2, 9, kuro[0])
        c.px(mx + 10, 9, teal[4])      # monitor power LED

        # Dark-Mode IDE Viewport (mx+1..mx+10, y=3..8)
        c.rect(mx + 1, 3, mx + 10, 8, navy[0])
        c.vline(mx + 1, 3, 7, kuro[1])  # left file-explorer sidebar

        if idx == 0:
            # Seat 1: Python/TS syntax code blocks + blue status bar
            c.hline(mx + 2, mx + 4, 3, pink[4])
            c.hline(mx + 6, mx + 8, 3, teal[4])
            c.hline(mx + 3, mx + 6, 4, yellow[4])
            c.hline(mx + 7, mx + 9, 4, cw[4])
            c.hline(mx + 3, mx + 7, 5, green[4])
            c.hline(mx + 2, mx + 4, 6, blue[4])
            c.hline(mx + 5, mx + 8, 6, orange[4])
            c.hline(mx + 3, mx + 6, 7, teal[5])
            c.hline(mx + 1, mx + 10, 8, blue[3])
        elif idx == 1:
            # Seat 2: Split editor + passing green unit-test terminal
            c.hline(mx + 2, mx + 5, 3, teal[4])
            c.hline(mx + 6, mx + 9, 3, yellow[5])
            c.hline(mx + 3, mx + 7, 4, pink[4])
            c.hline(mx + 3, mx + 8, 5, cw[4])
            c.hline(mx + 2, mx + 10, 6, kuro[1])  # terminal split bar
            c.hline(mx + 2, mx + 5, 7, green[5])  # green PASS bar
            c.hline(mx + 7, mx + 9, 7, teal[4])
            c.hline(mx + 1, mx + 10, 8, teal[3])
        else:
            # Seat 3: Dual-column code + orange/cyan profiler graph
            c.hline(mx + 2, mx + 4, 3, orange[4])
            c.hline(mx + 5, mx + 6, 3, blue[4])
            c.hline(mx + 3, mx + 6, 4, green[4])
            c.hline(mx + 2, mx + 5, 5, pink[4])
            c.hline(mx + 3, mx + 6, 6, yellow[4])
            c.vline(mx + 7, 3, 7, kuro[2])        # split pane divider
            c.vline(mx + 8, 5, 7, teal[4])        # mini runtime bars
            c.vline(mx + 9, 4, 7, orange[4])
            c.px(mx + 10, 6, green[4])
            c.px(mx + 10, 7, green[4])
            c.hline(mx + 1, mx + 10, 8, pink[3])

        # Brushed aluminum monitor neck & V-stand on desktop (y=10..11)
        c.vline(mx + 5, 10, 11, steel[4])
        c.vline(mx + 6, 10, 11, steel[5])
        c.hline(mx + 3, mx + 8, 11, steel[5])

        # Mechanical TKL Keyboard (mx+1..mx+8, y=13..15) & Mouse (mx+10, y=13..14)
        c.rect(mx + 1, 13, mx + 8, 15, kuro[2])
        c.hline(mx + 2, mx + 7, 13, cw[5])
        c.hline(mx + 2, mx + 7, 14, cw[3])
        c.px(mx + 1, 13, orange[4])  # ESC accent keycap
        c.px(mx + 8, 14, teal[4])    # Enter accent keycap
        # Wireless mouse on dark mousepad
        c.rect(mx + 9, 13, mx + 11, 15, asphalt[2])
        c.px(mx + 10, 13, white[6])
        c.px(mx + 10, 14, cw[4])

    # 4) Three Tucked Blue Mesh Ergonomic Task Chairs (y=17..30)
    chair_xs = [6, 20, 34]  # each chair spans cx-1..cx+8 (10px with armrests)
    for cx in chair_xs:
        # Polymer armrests peeking at desk edge (y=19..23)
        c.vline(cx - 1, 19, 23, kuro[2])
        c.px(cx - 1, 19, kuro[4])
        c.vline(cx + 8, 19, 23, kuro[1])
        c.px(cx + 8, 19, kuro[3])

        # Curved charcoal polymer backrest frame + breathable blue mesh (cx..cx+7, y=17..24)
        c.hline(cx + 1, cx + 6, 17, kuro[3])
        c.hline(cx + 2, cx + 5, 17, blue[5])  # top blue mesh rim highlight
        c.vline(cx, 18, 24, kuro[2])
        c.vline(cx + 7, 18, 24, kuro[1])
        for cy in range(18, 24):
            for bx in range(cx + 1, cx + 7):
                if cy == 21:
                    # Horizontal lumbar support band across mesh back
                    col = kuro[2] if bx in (cx + 1, cx + 6) else navy[2]
                else:
                    # Breathable blue mesh checkerboard weave
                    if (bx + cy) % 2 == 0:
                        col = blue[4] if bx < cx + 5 else blue[3]
                    else:
                        col = blue[3] if cy < 21 else blue[2]
                c.px(bx, cy, col)
        # Bottom backrest frame & blue seat cushion corners peeking out (y=24..25)
        c.hline(cx, cx + 7, 24, kuro[2])
        c.px(cx, 24, blue[4])
        c.px(cx + 7, 24, blue[3])
        c.hline(cx + 1, cx + 6, 25, kuro[1])

        # Central pneumatic cylinder & 5-star caster wheel base (y=26..30)
        c.vline(cx + 3, 26, 28, steel[3])
        c.vline(cx + 4, 26, 28, kuro[2])
        c.hline(cx + 1, cx + 6, 28, kuro[2])
        c.px(cx, 29, kuro[2])
        c.px(cx + 3, 29, steel[4])
        c.px(cx + 7, 29, kuro[1])
        # Caster wheels
        c.px(cx, 30, kuro[1])
        c.px(cx + 3, 30, kuro[1])
        c.px(cx + 7, 30, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 5. mc-ogv2-maker-3dprinter-bench.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_maker_3dprinter_bench(R: dict[str, list[Color]]) -> Canvas:
    """Campus makerspace 3D printer & robotics workbench: enclosed orange/charcoal
    3D printer with filament spool, soldering station, small wheeled robot
    chassis & pegboard tools on heavy maple bench.
    """
    c = Canvas(48, 32)
    fwood = R["floorwood"]
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    steel = R["steel"]
    kuro = R["kuro"]
    cw = R["coolwhite"]
    white = R["white"]
    orange = R["orange"]
    yellow = R["yellow"]
    teal = R["teal"]
    green = R["green"]
    blue = R["blue"]
    red = R["red"]
    glass = R["glass"]

    # Ground contact shadow (y=30..31)
    c.hline(2, 45, 31, R["pavement"][0])

    # 1) Back Perforated Steel Pegboard with Hanging Maker Tools (x=19..45, y=1..11)
    c.rect(19, 1, 45, 11, steel[2])
    c.hline(19, 45, 1, orange[4])   # makerspace orange top accent rail
    c.vline(19, 1, 11, steel[4])
    c.vline(45, 1, 11, kuro[1])
    # Pegboard hole grid
    for py in range(3, 11, 2):
        for px in range(21, 44, 2):
            c.px(px, py, kuro[1])
    # Hanging Tool 1: Orange-grip flush cutters / pliers (x=21..23, y=3..7)
    c.px(22, 3, steel[6])
    c.hline(21, 23, 4, steel[5])
    c.vline(21, 5, 7, orange[4])
    c.vline(23, 5, 7, orange[3])
    # Hanging Tool 2: Chrome box wrench & precision screwdriver (x=26..29, y=2..8)
    c.px(26, 2, steel[6])
    c.vline(26, 3, 7, steel[5])
    c.px(26, 8, steel[6])
    c.vline(29, 3, 5, yellow[4])
    c.vline(29, 6, 8, steel[5])
    # Hanging Tool 3: Digital steel calipers (x=32..36, y=3..8)
    c.hline(32, 35, 3, steel[5])
    c.rect(33, 4, 35, 5, kuro[1])
    c.vline(33, 3, 8, steel[5])
    c.px(34, 8, steel[4])
    # Hanging Tool 4: Roll of blue Kapton/painter tape (x=39..43, y=3..7)
    c.hline(40, 42, 3, blue[4])
    c.vline(39, 4, 6, blue[4])
    c.vline(43, 4, 6, blue[3])
    c.hline(40, 42, 7, blue[3])
    c.rect(40, 4, 42, 6, steel[2])  # open center hole of tape roll
    c.px(41, 4, steel[5])           # peg hook

    # 2) Heavy Steel Frame & Lower Storage Shelf under Bench (x=2..45, y=20..30)
    c.rect(3, 20, 44, 29, kuro[0])
    # Heavy charcoal steel legs (x=2..4, x=23..24, x=43..45)
    for lx1, lx2 in [(2, 4), (23, 24), (43, 45)]:
        c.rect(lx1, 20, lx2, 30, kuro[2])
        c.vline(lx1, 20, 29, kuro[4])
        c.hline(lx1, lx2, 30, steel[3])  # leveling foot pads
    # Lower storage shelf plank (y=27..28)
    c.hline(4, 43, 27, cedar[4])
    c.hline(4, 43, 28, wood[2])
    # Colorful organizer parts bins on lower shelf (y=23..26)
    c.rect(6, 23, 11, 26, blue[3])
    c.hline(6, 11, 23, blue[4])
    c.px(8, 24, white[6])
    c.rect(13, 23, 18, 26, red[3])
    c.hline(13, 18, 23, red[4])
    c.px(15, 24, white[6])
    c.rect(27, 23, 33, 26, yellow[3])
    c.hline(27, 33, 23, yellow[4])
    # Coiled orange power reel on right shelf (x=36..40, y=23..26)
    c.rect(36, 23, 40, 26, orange[4])
    c.rect(37, 24, 39, 25, kuro[2])

    # 3) Heavy Maple Butcher-Block 3/4 Workbench Top (x=1..46, y=11..19)
    c.hline(2, 45, 11, wood[3])
    for y in range(12, 18):
        for x in range(1, 47):
            if x == 1:
                col = wood[3]
            elif x == 46:
                col = wood[2]
            elif (x + y * 5) % 9 == 0:
                col = fwood[4]
            elif y % 2 == 0:
                col = cedar[6] if x < 36 else cedar[5]
            else:
                col = cream[5] if x < 30 else cedar[5]
            c.px(x, y, col)
    # Thick 2px laminated butcher-block front edge (y=18..19)
    for x in range(1, 47):
        c.px(x, 18, cedar[5] if x % 3 != 0 else fwood[4])
        c.px(x, 19, wood[3] if x < 38 else wood[2])
    c.px(1, 18, wood[3])
    c.px(46, 18, wood[2])
    c.px(46, 19, wood[1])

    # 4) Left: Enclosed Orange & Charcoal 3D Printer + Top Filament Spool (x=3..17, y=0..17)
    # Top-mounted PLA Filament Spool (x=7..12, y=0..3)
    c.hline(8, 11, 0, kuro[2])
    c.vline(7, 1, 2, kuro[2])
    c.vline(12, 1, 2, kuro[1])
    c.rect(8, 1, 11, 2, teal[4])    # bright cyan-teal filament windings
    c.hline(8, 10, 1, teal[5])
    c.px(9, 2, kuro[3])             # spool hub
    c.vline(13, 1, 3, white[6])     # white PTFE Bowden filament guide tube
    c.px(10, 3, steel[4])           # spool bracket

    # 3/4 Top Lid of Enclosed 3D Printer (x=3..17, y=3..5)
    c.hline(4, 16, 3, kuro[3])
    c.rect(4, 4, 16, 5, kuro[2])
    c.rect(6, 4, 14, 4, glass[3])   # smoked acrylic top window
    # Anodized orange corner caps on 3/4 roof
    c.px(3, 4, orange[4])
    c.px(4, 5, orange[5])
    c.px(16, 4, orange[3])
    c.px(15, 5, orange[4])
    c.vline(17, 4, 16, kuro[0])     # 3/4 right side depth panel

    # Printer Front Chassis (x=3..16, y=6..17)
    c.rect(3, 6, 16, 17, kuro[2])
    c.vline(3, 6, 16, orange[4])    # anodized orange left frame pillar
    c.vline(4, 6, 15, orange[5])
    c.vline(15, 6, 15, orange[4])   # anodized orange right frame pillar
    c.vline(16, 6, 16, orange[2])

    # Illuminated Build Chamber Window (x=5..14, y=6..14)
    c.rect(5, 6, 14, 14, kuro[0])
    c.hline(6, 13, 6, white[6])     # bright internal chamber LED bar
    # CoreXY X-gantry rail & orange printhead extruder (y=8..10)
    c.hline(5, 14, 8, steel[4])
    c.rect(8, 7, 10, 9, orange[4])
    c.px(9, 8, kuro[2])             # cooling fan
    c.px(9, 10, yellow[5])          # brass hotend nozzle tip
    # Half-printed cyan/teal 3D benchy/gear part on PEI bed (x=8..11, y=11..12)
    c.hline(8, 10, 11, teal[5])
    c.hline(8, 11, 12, teal[4])
    # Heated textured gold PEI build plate (y=13)
    c.hline(6, 13, 13, yellow[4])
    c.hline(7, 12, 14, steel[3])    # Z-stage bed frame
    # Glass door diagonal reflection glint
    c.px(6, 8, glass[5])
    c.px(7, 7, white[6])

    # Lower Orange Apron & Color Touchscreen (x=3..16, y=15..17)
    c.hline(3, 16, 15, orange[4])
    c.rect(3, 16, 16, 17, kuro[1])
    c.rect(10, 15, 14, 16, kuro[0])  # mini LCD touchscreen
    c.hline(11, 12, 15, teal[4])
    c.px(13, 16, orange[5])
    c.px(5, 16, steel[5])            # USB/SD slot

    # 5) Center: Green Self-Healing Cutting Mat & Soldering Station (x=19..31, y=9..17)
    # Green cutting mat on maple bench (x=19..31, y=13..17)
    c.rect(19, 13, 31, 17, green[2])
    c.hline(19, 31, 13, green[3])
    for mx in range(20, 31, 2):
        c.px(mx, 15, green[4])
        c.px(mx, 17, green[3])
    # Blue/Yellow Digital Soldering Station (x=19..23, y=9..13)
    c.rect(19, 9, 23, 13, blue[3])
    c.hline(19, 22, 9, blue[4])
    c.rect(20, 10, 22, 11, kuro[0])  # temperature readout screen
    c.hline(20, 21, 10, green[5])
    c.px(20, 12, yellow[4])          # temp dial
    c.px(22, 12, red[4])             # power switch
    # Soldering iron stand + brass sponge (x=24..26, y=8..13)
    c.px(25, 8, orange[4])           # iron handle sticking up
    c.px(25, 9, steel[5])
    c.px(24, 10, steel[4])
    c.rect(24, 11, 26, 13, kuro[2])
    c.px(25, 12, yellow[4])          # brass tip cleaner wool
    # Green PCB prototype board & solder spool on mat (x=26..30, y=14..16)
    c.rect(26, 14, 30, 16, green[4])
    c.px(27, 14, kuro[1])            # MCU chip
    c.px(28, 14, kuro[1])
    c.px(29, 15, yellow[5])          # gold solder pads
    c.px(27, 16, red[4])             # status LED

    # 6) Right: Small 4-Wheel Autonomous Robot Rover Chassis (x=33..44, y=9..17)
    # Top spinning LiDAR turret puck (x=37..39, y=9..10)
    c.hline(37, 39, 9, kuro[3])
    c.px(38, 9, teal[4])
    c.hline(37, 39, 10, kuro[1])
    # Upper microcontroller & battery deck (x=34..42, y=11..13)
    c.rect(34, 11, 42, 13, yellow[4])  # anodized yellow-gold robotics chassis plate
    c.rect(36, 11, 40, 12, blue[4])    # blue Arduino/SBC controller board
    c.px(37, 11, white[6])
    c.px(40, 11, red[4])               # power LED
    c.px(41, 12, green[5])
    # Twin front ultrasonic rangefinder "eyes" facing left-front (x=33..34, y=11..12)
    c.px(33, 11, steel[6])
    c.px(33, 12, kuro[2])
    c.px(34, 12, steel[6])
    # Four chunky black rubber robot wheels with yellow hubs (y=13..16)
    for wx in (34, 40):
        c.rect(wx, 14, wx + 2, 16, kuro[1])
        c.hline(wx, wx + 2, 14, kuro[3])  # tire tread highlight
        c.px(wx + 1, 15, yellow[4])       # wheel hub
    # Rear wheels peeking at y=11..12
    c.px(35, 10, kuro[2])
    c.px(41, 10, kuro[2])

    return c


# ---------------------------------------------------------------------------
# 6. mc-ogv2-campus-server-rack.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_campus_server_rack(R: dict[str, list[Color]]) -> Canvas:
    """Engineering dept glass-door server & GPU cluster rack: twin 3/4 dark-slate
    42U cabinets with perforated mesh/tinted glass doors, blinking emerald/cyan/amber
    rack-mount blade LEDs & overhead cable tray.
    """
    c = Canvas(32, 48)
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    glass = R["glass"]
    cw = R["coolwhite"]
    white = R["white"]
    teal = R["teal"]
    green = R["green"]
    blue = R["blue"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]

    # Ground contact shadow (y=47)
    c.hline(2, 30, 47, R["pavement"][0])

    # 1) Overhead Ladder Cable Tray & Structured Fiber/CAT6 Bundles (x=1..30, y=0..5)
    c.hline(1, 30, 1, steel[4])   # rear tray rail
    c.hline(1, 30, 3, steel[5])   # front tray rail
    for rx in range(2, 30, 4):
        c.px(rx, 2, steel[3])     # ladder rungs
    # Neat structured trunk bundles lying in tray (y=0..2): cyan CAT6 + yellow single-mode fiber
    c.hline(3, 14, 0, blue[4])
    c.hline(4, 12, 2, teal[4])
    c.hline(15, 27, 0, yellow[4])
    c.hline(16, 26, 2, orange[4])
    # Cable waterfalls curving down into cabinet roof brush ports (y=3..6)
    c.vline(8, 3, 6, blue[4])
    c.vline(9, 3, 6, teal[5])
    c.vline(21, 3, 6, yellow[5])
    c.vline(22, 3, 6, orange[4])

    # 2) Twin 3/4 Dark-Slate 42U Cabinet Roofs (x=2..29, y=4..9) + Right 3/4 Side (x=29..30)
    c.hline(3, 28, 4, kuro[3])
    for y in range(5, 9):
        for x in range(2, 29):
            if x == 15:
                c.px(x, y, kuro[1])  # seam between twin 42U cabinets
            elif (x + y) % 8 == 0:
                c.px(x, y, kuro[4])
            else:
                c.px(x, y, kuro[2] if x < 15 else asphalt[2])
    # Roof exhaust fan grilles & cable brush grommets
    c.rect(5, 6, 7, 7, kuro[0])
    c.rect(18, 6, 20, 7, kuro[0])
    c.rect(8, 6, 10, 6, kuro[0])   # left brush port
    c.rect(21, 6, 23, 6, kuro[0])  # right brush port
    # Crisp 3/4 roof front bevel (y=9)
    c.hline(2, 14, 9, kuro[5])
    c.px(15, 9, kuro[1])
    c.hline(16, 28, 9, kuro[4])
    # Right 3/4 cabinet depth side wall (x=29..30, y=5..45)
    c.vline(29, 5, 45, kuro[1])
    c.vline(30, 6, 46, kuro[0])
    for lv in range(12, 40, 4):
        c.px(29, lv, asphalt[1])   # side ventilation louvers

    # 3) Main Twin Cabinet Chassis Frames (x=2..28, y=10..44)
    c.rect(2, 10, 28, 44, kuro[1])
    # Vertical outer & center cabinet stiles
    c.vline(2, 10, 44, kuro[3])
    c.vline(14, 10, 44, kuro[2])
    c.vline(15, 10, 44, kuro[0])   # center split gap between Rack A & Rack B
    c.vline(16, 10, 44, kuro[3])
    c.vline(28, 10, 44, kuro[2])

    # Top Digital Rack Header Strips (y=10..11)
    c.hline(4, 7, 10, teal[4])     # Rack 01 temp/power LED bar
    c.px(12, 10, green[5])
    c.hline(18, 21, 10, green[4])  # Rack 02 temp/power LED bar
    c.px(26, 10, teal[5])

    # =========================================================================
    # LEFT RACK (x=3..13, y=12..42): Smoked-Glass Door over GPU Cluster Nodes
    # =========================================================================
    c.rect(3, 12, 13, 42, glass[0])
    c.vline(3, 12, 42, steel[2])   # internal 19-inch EIA mounting rail left
    c.vline(13, 12, 42, steel[1])  # internal mounting rail right

    # 1U Top-of-Rack Switch (y=12..13)
    c.hline(4, 12, 12, kuro[2])
    for sx, scol in [(4, green[5]), (6, teal[5]), (7, green[4]), (9, yellow[5]), (11, teal[4])]:
        c.px(sx, 12, scol)
    c.hline(4, 12, 13, blue[3])    # horizontal patch cable bundle

    # Three 4U AI GPU Compute Nodes (y=15..19, y=21..25, y=27..31)
    for idx, gy in enumerate((15, 21, 27)):
        c.rect(4, gy, 12, gy + 4, kuro[1])
        c.hline(4, 12, gy, kuro[3])
        # Silver rack ears
        c.vline(3, gy, gy + 3, steel[4])
        c.vline(13, gy, gy + 3, steel[3])
        # Illuminated GPU airflow hex bezel bars
        accent = teal[5] if idx != 1 else green[5]
        accent_lo = teal[3] if idx != 1 else green[3]
        c.hline(5, 10, gy + 1, accent_lo)
        c.px(5, gy + 1, accent)
        c.px(8, gy + 1, accent)
        c.hline(5, 10, gy + 3, accent_lo)
        c.px(6, gy + 3, accent)
        # Activity & amber load LEDs on right of node
        c.px(11, gy + 1, yellow[5] if idx == 0 else green[4])
        c.px(11, gy + 2, orange[4] if idx == 2 else teal[4])

    # 2U Rack Console / Telemetry Bezel (y=33..35)
    c.rect(4, 33, 12, 35, kuro[2])
    c.rect(5, 33, 9, 34, blue[2])
    c.px(6, 33, teal[5])
    c.px(7, 34, teal[4])
    c.px(8, 33, green[5])
    c.px(11, 34, green[4])

    # Bottom 4U Smart UPS Battery Unit (y=37..42)
    c.rect(4, 37, 12, 42, kuro[1])
    c.hline(4, 12, 37, steel[3])
    c.hline(5, 9, 39, green[4])    # 100% battery charge bar
    c.px(5, 39, green[5])
    c.px(11, 39, yellow[4])

    # Smoked-Glass Door Diagonal Specular Streaks & Swing Handle
    for gx, gy in [(4, 16), (5, 15), (6, 14), (5, 28), (6, 27), (7, 26), (8, 25)]:
        c.px(gx, gy, glass[5])
    c.px(6, 15, white[6])
    c.vline(13, 23, 26, steel[5])  # left rack swing latch handle

    # =========================================================================
    # RIGHT RACK (x=17..27, y=12..42): Perforated Mesh Door over Blade & NVMe
    # =========================================================================
    # Dark perforated hex-mesh background pattern
    for y in range(12, 43):
        for x in range(17, 28):
            c.px(x, y, kuro[1] if (x + y) % 2 == 0 else kuro[0])

    # 2U Fiber Patch Panel & Core Router (y=12..15)
    c.hline(18, 26, 12, kuro[3])
    for px, pcol in [(18, yellow[5]), (20, teal[5]), (22, green[5]), (24, orange[4]), (26, teal[4])]:
        c.px(px, 13, pcol)
    c.hline(18, 26, 14, yellow[4])  # neat yellow fiber management duct

    # 7U Vertical Blade Server Chassis (y=16..23: 5 vertical blades)
    c.hline(17, 27, 16, steel[3])
    for bx in range(18, 27, 2):
        c.vline(bx, 17, 23, kuro[2])
        c.px(bx, 17, green[5] if bx % 4 == 2 else teal[5])
        c.px(bx, 19, teal[4] if bx != 22 else orange[4])
        c.px(bx, 22, steel[4])     # blade ejector tab
    c.hline(17, 27, 24, steel[2])

    # High-Density 24-Bay NVMe Storage Array (y=26..35)
    for sy in (26, 29, 32):
        c.hline(18, 26, sy, kuro[2])
        for dx in (18, 20, 22, 24, 26):
            # Hot-swap drive caddy status LEDs blinking emerald/cyan/amber
            led = (
                green[5]
                if (dx + sy) % 3 == 0
                else (teal[5] if (dx + sy) % 3 == 1 else yellow[5])
            )
            c.px(dx, sy + 1, led)
            c.px(dx, sy + 2, kuro[2])

    # Bottom Redundant Power Distribution & UPS (y=37..42)
    c.rect(18, 37, 26, 42, kuro[1])
    c.hline(18, 26, 37, steel[3])
    c.hline(19, 22, 39, teal[4])
    c.px(24, 39, green[5])
    c.px(25, 39, orange[4])

    # Right Rack Swing Handle Latch (x=17, y=23..26)
    c.vline(17, 23, 26, steel[5])

    # 4) Heavy Steel Plinth & Leveling Feet (y=44..46)
    c.hline(2, 29, 44, kuro[2])
    c.hline(2, 29, 45, kuro[0])
    for fx in (3, 13, 17, 27):
        c.px(fx, 46, steel[3])
        c.px(fx + 1, 46, kuro[1])

    return c


def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("mc-ogv2-chem-fume-hood.png", build_chem_fume_hood),
        ("mc-ogv2-sci-lab-island.png", build_sci_lab_island),
        ("mc-ogv2-bio-skeleton-case.png", build_bio_skeleton_case),
        ("mc-ogv2-coding-desk-row.png", build_coding_desk_row),
        ("mc-ogv2-maker-3dprinter-bench.png", build_maker_3dprinter_bench),
        ("mc-ogv2-campus-server-rack.png", build_campus_server_rack),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = False

    print(
        f"{'Sprite':<34} {'Size':<7} {'Opaque':>6} {'Colors':>6} "
        f"{'PV':>3} {'AV':>3} {'Black':>5} {'Status':<6} {'SHA256'}"
    )
    print("-" * 116)
    for filename, fn in builders:
        out_path = OUT_DIR / filename
        canvas = fn(ramps)
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            failed = True
        print(
            f"{filename:<34} {f'{rep.width}x{rep.height}':<7} "
            f"{rep.opaque_pixels:>6} {rep.unique_colors:>6} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} "
            f"{rep.pure_black_pixels:>5} {status:<6} {sha}"
        )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
