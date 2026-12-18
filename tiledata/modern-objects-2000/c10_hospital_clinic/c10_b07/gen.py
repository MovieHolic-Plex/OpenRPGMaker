#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c10_hospital_clinic - Batch c10_b07 (임상병리실·채혈실·건강검진센터 10종)

Strictly locked 100% to fable-city.json (pv=0, av=0, pure-black #000000 = 0px).
Obeys Form-Class A/B 3/4 orthographic physical-depth rules:
- Zero isometric side walls, zero 1-point trapezoids, strictly vertical outer silhouettes.
- Class A thick bodies: 5-8px top deck + 1px front highlight lip + 1-2px eave shadow + vertical front face.
- Class B composite units: 5-9px deep lower bench/cart/platform + 1-2px slim flat display screens.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)

R: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols]
    for name, cols in PAL_DATA["ramps"].items()
}
ALLOWED_RGB = {c[:3] for cols in R.values() for c in cols}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must not be in palette"

TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def rounded_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0 + 1, x1 - 1, y0, outline)
        self.hline(x0 + 1, x1 - 1, y1, outline)
        self.vline(x0, y0 + 1, y1 - 1, outline)
        self.vline(x1, y0 + 1, y1 - 1, outline)

    def shadow_band(self, x0: int, y0: int, x1: int, y1: int) -> None:
        sh_dark = R["pavement"][0]
        sh_soft = R["pavement"][1]
        self.rect(x0 + 1, y0, x1 - 1, y1, sh_soft)
        self.rect(x0 + 2, y0, x1 - 2, max(y0, y1 - 1), sh_dark)

    def verify_and_save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(out_path, "PNG")


def draw_vial(c: Canvas, x: int, y_top: int, cap_col: tuple[int, int, int, int], height: int = 4) -> None:
    """Crisp clinical vacutainer blood vial with colored stopper and dark blood column."""
    c.set(x, y_top, cap_col)
    if height >= 4:
        c.set(x, y_top + 1, R["glass"][6])
        for dy in range(2, height):
            c.set(x, y_top + dy, R["red"][2])
    else:
        c.set(x, y_top + 1, R["glass"][6])
        c.set(x, y_top + 2, R["red"][2])


# ==============================================================================
# 1. mo2k-c10-blood-draw-chair (32x32, 2x2, Class A)
# ==============================================================================
def gen_blood_draw_chair() -> Canvas:
    c = Canvas(32, 32)
    c.shadow_band(2, 28, 30, 30)

    # --- Right side: Attached Phlebotomy Vial & Supply Side-Cabinet (x=19..30, y=10..28) ---
    cab_out = R["coolwhite"][0]
    c.rect(19, 11, 30, 28, cab_out)
    # 6px 3/4 stainless tray top deck (y=12..17)
    c.rect(20, 12, 29, 16, R["coolwhite"][4])
    c.hline(20, 29, 12, R["steel"][5])       # stainless tray back rim
    c.hline(20, 29, 13, R["steel"][3])       # inner recessed lip shadow
    c.vline(20, 12, 16, R["white"][5])       # left tray rim
    c.hline(20, 29, 17, R["white"][6])       # 1px front edge highlight
    c.hline(20, 29, 18, R["coolwhite"][1])   # 1px eave shadow

    # Drawer & supply front face (y=19..27)
    c.rect(20, 19, 29, 27, R["white"][5])
    c.vline(20, 19, 27, R["white"][6])
    c.vline(29, 19, 27, R["coolwhite"][3])
    c.hline(20, 29, 22, R["coolwhite"][2])   # drawer divider
    c.hline(23, 26, 20, R["steel"][4])       # drawer pull
    # Biohazard sharps emblem on lower cabinet door
    c.rect(23, 24, 26, 26, R["orange"][4])
    c.set(24, 25, R["yellow"][5])
    c.hline(19, 30, 28, R["steel"][2])       # plinth

    # Test-tube vial rack + alcohol cotton jar inside tray (x=20..28, y=9..16)
    c.rect(22, 12, 28, 15, R["blue"][2])
    c.hline(22, 28, 12, R["blue"][4])
    vial_caps = [R["pink"][4], R["red"][4], R["glass"][5], R["green"][4], R["yellow"][4]]
    for idx, cap in enumerate(vial_caps):
        draw_vial(c, 23 + idx, 9, cap, 4)
    # Alcohol swab jar at front-left of tray
    c.rect(20, 14, 21, 16, R["glass"][6])
    c.hline(20, 21, 13, R["steel"][5])

    # --- Left/Center: Padded Phlebotomy Blood-Draw Chair (x=2..18, y=2..29) ---
    t_out = R["teal"][0]
    # Chrome chair legs & central hydraulic column (y=23..29)
    c.rect(4, 23, 5, 29, R["steel"][2])
    c.vline(4, 23, 28, R["steel"][5])
    c.rect(15, 23, 16, 29, R["steel"][2])
    c.vline(15, 23, 28, R["steel"][5])
    c.rect(9, 24, 11, 28, R["steel"][3])
    c.vline(9, 24, 28, R["steel"][6])
    c.hline(7, 13, 29, R["steel"][4])

    # Class A Backrest: unbroken 5px 3/4 top cushion (y=3..7) + crease (y=8) + front face (y=9..15)
    c.rounded_box(3, 2, 17, 16, R["teal"][3], t_out)
    c.rect(4, 3, 16, 7, R["teal"][4])        # 5px 3/4 top bolster plane
    c.hline(4, 15, 3, R["teal"][5])          # top-left highlight
    c.hline(4, 16, 7, R["teal"][5])          # 1px front lip
    c.hline(4, 16, 8, R["teal"][1])          # 1px eave crease
    c.rect(4, 9, 16, 15, R["teal"][3])       # vertical cushion front
    c.vline(4, 9, 14, R["teal"][4])
    c.vline(16, 9, 15, R["teal"][2])
    # Clean sanitary white headrest pillow mounted cleanly on upper front backrest (y=8..12)
    c.hline(6, 14, 8, R["white"][6])         # top pillow wrap lip
    c.rect(6, 9, 14, 11, R["white"][5])
    c.vline(6, 9, 11, R["white"][6])
    c.hline(6, 14, 12, R["coolwhite"][3])    # bottom pillow shadow

    # Class A Seat Cushion: 6px 3/4 seat top deck (y=15..20) + eave (y=21) + front apron (y=22..23)
    c.rect(3, 15, 17, 23, t_out)
    c.rect(4, 15, 16, 19, R["teal"][4])
    c.hline(5, 15, 15, R["teal"][3])         # rear seat crease under backrest
    c.hline(4, 10, 17, R["teal"][5])         # warm top-left cushion sheen
    c.hline(4, 16, 20, R["teal"][5])         # 1px seat front edge
    c.hline(4, 16, 21, R["teal"][1])         # 1px eave shadow
    c.rect(4, 22, 16, 23, R["teal"][2])      # front vertical apron
    c.hline(4, 15, 22, R["teal"][3])

    # Left padded armrest (x=2..4, y=12..21)
    c.rect(2, 12, 4, 18, t_out)
    c.rect(2, 12, 4, 15, R["teal"][4])
    c.hline(2, 4, 15, R["teal"][5])
    c.vline(3, 18, 22, R["steel"][4])

    # Wide Adjustable Phlebotomy Flip-Across Armrest (x=13..21, y=13..18) + Tourniquet!
    c.vline(16, 18, 23, R["steel"][5])       # chrome support post
    c.vline(17, 18, 23, R["steel"][2])
    c.rect(13, 13, 21, 18, R["teal"][0])
    c.rect(14, 13, 20, 16, R["teal"][4])     # 4px padded blood-draw arm deck
    c.hline(14, 20, 13, R["teal"][5])
    c.hline(14, 20, 17, R["teal"][5])        # front edge
    # Elastic orange tourniquet strap with white quick-release buckle draped over armrest
    c.vline(17, 13, 18, R["orange"][4])
    c.vline(18, 13, 19, R["orange"][3])
    c.set(17, 15, R["white"][6])             # quick-release buckle
    c.set(18, 19, R["orange"][4])            # hanging strap tip

    return c


# ==============================================================================
# 2. mo2k-c10-hematology-analy (48x32, 3x2, Class B)
# ==============================================================================
def gen_hematology_analy() -> Canvas:
    c = Canvas(48, 32)
    c.shadow_band(2, 28, 45, 30)

    # --- Lower Clinical Pathology Benchtop & Base Cabinets (x=2..45, y=14..29) ---
    b_out = R["coolwhite"][0]
    c.rect(2, 14, 45, 29, b_out)
    # 6px 3/4 lab bench top deck (y=15..20)
    c.rect(3, 15, 44, 19, R["coolwhite"][4])
    c.hline(3, 44, 15, R["coolwhite"][5])
    c.hline(3, 44, 20, R["white"][6])        # 1px front lip
    c.hline(3, 44, 21, R["coolwhite"][1])    # 1px eave shadow

    # Front cabinetry (3 clinical bays: x=3..16, x=18..31, x=33..44, y=22..28)
    c.rect(3, 22, 44, 28, R["white"][5])
    c.hline(3, 44, 22, R["blue"][3])         # crisp clinical blue trim strip under counter
    for divider_x in (17, 32):
        c.vline(divider_x, 22, 28, R["coolwhite"][2])
        c.vline(divider_x + 1, 23, 28, R["white"][6])
    # Drawer seams & steel pulls
    c.hline(4, 16, 25, R["coolwhite"][2])
    c.hline(8, 12, 24, R["steel"][4])
    c.hline(8, 12, 27, R["steel"][4])
    c.hline(23, 27, 24, R["steel"][4])
    c.vline(35, 24, 26, R["steel"][4])
    # Reagent warning label on right cabinet door
    c.rect(40, 24, 42, 26, R["blue"][4])
    c.hline(2, 45, 29, R["steel"][1])        # dark kickplate plinth

    # --- Left/Center: Boxy White Automated Hematology Analyzer (x=4..26, y=2..18) ---
    c.rect(4, 2, 26, 18, R["coolwhite"][0])
    # 6px 3/4 top deck (y=3..7 + front lip y=8) shaded distinctly from front face
    c.rect(5, 3, 25, 7, R["coolwhite"][5])
    c.hline(5, 25, 3, R["white"][6])
    c.vline(5, 3, 7, R["white"][6])
    c.vline(16, 3, 7, R["coolwhite"][3])     # reagent lid seam on top deck
    # Top cooling vents & status beacon
    for vx in (7, 9, 11, 13):
        c.hline(vx, vx + 1, 5, R["coolwhite"][2])
    c.rect(22, 4, 24, 5, R["green"][4])      # READY green beacon
    c.set(22, 4, R["green"][5])
    c.hline(5, 25, 8, R["white"][6])         # 1px crisp front bevel highlight
    c.hline(5, 25, 9, R["coolwhite"][1])     # 1px eave shadow

    # Front face of analyzer (y=10..17)
    c.rect(5, 10, 25, 17, R["white"][4])
    c.vline(5, 10, 17, R["white"][6])
    c.vline(17, 10, 17, R["coolwhite"][2])   # module seam
    c.vline(25, 10, 17, R["coolwhite"][3])
    # Left clear blue acrylic sample-probe window (x=6..16, y=10..16)
    c.rect(6, 10, 16, 16, R["glass"][2])
    c.rect(7, 11, 15, 15, R["glass"][3])
    # Illuminated laser probe & carousel inside chamber
    c.vline(11, 11, 14, R["steel"][6])       # aspiration needle
    c.set(11, 14, R["teal"][5])              # cyan optical flow-cell glow
    c.hline(8, 14, 15, R["steel"][4])        # sample rotor tray
    c.set(9, 14, R["red"][4])
    c.set(13, 14, R["pink"][4])
    # Diagonal specular glass reflection
    c.set(7, 11, R["white"][6])
    c.set(8, 12, R["glass"][6])
    c.set(7, 12, R["glass"][5])

    # Right control module, thermal paper slip & autoloader slot (x=18..24, y=10..18)
    c.hline(18, 24, 10, R["blue"][4])        # brand accent bar
    c.rect(18, 12, 21, 14, R["navy"][0])     # mini LCD status
    c.hline(19, 20, 13, R["teal"][5])
    c.rect(22, 11, 24, 12, R["white"][6])    # white thermal printout slip
    c.set(23, 14, R["green"][4])             # start button
    # Autoloader sample tray jutting slightly on front deck
    c.rect(18, 16, 24, 18, R["steel"][3])
    c.set(19, 15, R["red"][4])
    c.set(21, 15, R["pink"][4])
    c.set(23, 15, R["glass"][5])

    # --- Right-Center: Class B Slim Pathology Monitor, Keyboard & Mouse (x=28..38, y=4..19) ---
    # Physically slim 1-2px top bezel (NO thick 5px CRT block!)
    c.rect(28, 4, 38, 13, R["kuro"][1])
    c.hline(28, 38, 4, R["steel"][5])        # 1px slim top bezel edge
    c.rect(29, 5, 37, 12, R["navy"][0])      # dark clinical screen
    # Scattergram & CBC histogram bars on screen
    c.set(30, 7, R["teal"][5])
    c.set(31, 6, R["teal"][4])
    c.set(31, 7, R["green"][4])
    c.set(32, 8, R["pink"][4])
    c.set(33, 7, R["pink"][5])
    c.set(32, 9, R["yellow"][4])
    c.hline(35, 36, 6, R["white"][6])
    c.hline(35, 36, 8, R["teal"][5])
    c.hline(35, 36, 10, R["blue"][5])
    c.hline(30, 36, 11, R["blue"][3])
    # Monitor stand, slim keyboard & mouse on bench
    c.rect(32, 14, 34, 16, R["steel"][3])
    c.hline(30, 36, 16, R["steel"][4])
    c.rect(28, 17, 36, 19, R["coolwhite"][2])
    c.hline(29, 35, 18, R["white"][6])       # keyboard keys
    c.rect(37, 18, 38, 19, R["white"][6])    # optical mouse

    # --- Far Right: Stepped Test-Tube Racks (x=39..44, y=11..18) ---
    c.rect(39, 14, 44, 18, R["blue"][3])
    c.hline(39, 44, 14, R["blue"][5])
    for idx, cap in enumerate([R["red"][4], R["pink"][4], R["glass"][5], R["yellow"][4]]):
        draw_vial(c, 40 + idx, 11, cap, 4)

    return c


# ==============================================================================
# 3. mo2k-c10-biosafety-cab (48x48, 3x3, Class A)
# ==============================================================================
def gen_biosafety_cab() -> Canvas:
    c = Canvas(48, 48)
    c.shadow_band(3, 44, 44, 46)

    out = R["coolwhite"][0]
    # --- Lower Stand Frame, Reagent Locker & Tucked Lab Stool (y=31..45) ---
    for lx0, lx1 in ((3, 7), (40, 44)):
        c.rect(lx0, 31, lx1, 44, out)
        c.rect(lx0 + 1, 32, lx1 - 1, 43, R["coolwhite"][4])
        c.vline(lx0 + 1, 32, 43, R["white"][6])
        c.rect(lx0 + 1, 44, lx1 - 1, 45, R["steel"][2])
    c.rect(8, 32, 39, 33, R["coolwhite"][2])
    c.hline(8, 39, 41, R["steel"][3])

    # Under-bench chemical/media locker on right (x=26..39, y=33..43)
    c.rect(26, 33, 39, 43, out)
    c.rect(27, 34, 38, 42, R["white"][5])
    c.vline(32, 34, 42, R["coolwhite"][2])
    c.vline(33, 34, 42, R["white"][6])
    c.set(31, 38, R["steel"][4])
    c.set(34, 38, R["steel"][4])
    c.rect(35, 35, 37, 36, R["blue"][4])

    # Tucked round lab stool on left (x=11..21, y=34..45) - ellipse top cap >=4px
    c.vline(16, 38, 43, R["steel"][4])
    c.vline(15, 38, 43, R["steel"][6])
    c.hline(12, 20, 44, R["steel"][3])
    c.set(12, 45, R["kuro"][1])
    c.set(16, 45, R["kuro"][1])
    c.set(20, 45, R["kuro"][1])
    c.rect(13, 34, 19, 37, R["teal"][4])
    c.rect(12, 35, 20, 36, R["teal"][4])
    c.hline(13, 18, 34, R["teal"][5])
    c.hline(13, 19, 37, R["teal"][2])

    # --- Upper Main Class II Biosafety Cabinet Hood (x=3..44, y=2..31) ---
    c.rect(3, 2, 44, 31, out)

    # 7px 3/4 Top Deck (y=3..8 + 1px front lip y=9)
    c.rect(4, 3, 43, 8, R["coolwhite"][4])
    c.hline(4, 43, 3, R["white"][6])
    c.vline(4, 3, 8, R["white"][5])
    # Engineered top access seams & conduit lines flanking HEPA housing
    c.vline(11, 4, 8, R["coolwhite"][3])
    c.vline(36, 4, 8, R["coolwhite"][3])
    c.hline(6, 10, 6, R["coolwhite"][3])
    c.hline(37, 41, 6, R["coolwhite"][3])
    # Top HEPA exhaust blower box (x=14..33, y=2..6)
    c.rect(14, 2, 33, 6, R["steel"][2])
    c.rect(15, 3, 32, 5, R["steel"][5])
    for gx in range(17, 29, 2):
        c.vline(gx, 3, 5, R["steel"][2])
    c.set(30, 4, R["glass"][5])              # Magnehelic pressure gauge
    # 1px crisp front top edge & 1px eave shadow
    c.hline(4, 43, 9, R["white"][6])
    c.hline(4, 43, 10, R["coolwhite"][1])

    # Front Header Fascia (y=11..14)
    c.rect(4, 11, 43, 14, R["white"][5])
    c.hline(4, 43, 14, R["blue"][3])         # clinical blue laminar stripe
    c.rect(7, 12, 13, 13, R["blue"][4])      # brand badge
    c.rect(15, 12, 16, 13, R["orange"][4])   # biohazard badge
    # Digital airflow & UV control panel
    c.rect(28, 11, 36, 13, R["navy"][0])
    c.hline(29, 33, 12, R["teal"][5])        # 0.45 m/s readout
    c.set(35, 12, R["green"][4])
    c.set(38, 12, R["glass"][5])             # UV lamp active LED
    c.set(40, 12, R["yellow"][4])

    # Left & Right vertical hood pillars & steel sash guide tracks (x=4..6, x=41..43, y=15..30)
    c.rect(4, 15, 6, 30, R["white"][5])
    c.vline(6, 15, 28, R["steel"][3])
    c.rect(41, 15, 43, 30, R["coolwhite"][4])
    c.vline(41, 15, 28, R["steel"][3])

    # --- Glowing Blue/Cyan UV Sterile Work Chamber Behind Glass Sash (x=7..40, y=15..29) ---
    c.hline(7, 40, 15, R["glass"][6])        # UV tube bright core
    c.hline(7, 40, 16, R["blue"][5])         # UV upper wash
    c.rect(7, 17, 40, 23, R["glass"][4])     # perforated back laminar wall
    for py in (18, 21):
        for px_i in range(9, 39, 3):
            c.set(px_i, py, R["glass"][2])
    # Interior 3/4 stainless work deck (y=24..28)
    c.rect(7, 24, 40, 28, R["glass"][5])
    c.hline(7, 40, 24, R["glass"][3])

    # Interior lab items:
    # 1) Micropipette carousel stand (x=10..15, y=18..27)
    c.vline(12, 18, 26, R["white"][6])
    c.hline(10, 14, 27, R["steel"][4])
    c.hline(10, 14, 19, R["blue"][4])
    c.vline(10, 19, 23, R["teal"][5])
    c.vline(14, 19, 23, R["blue"][5])

    # 2) Pink nutrient media Erlenmeyer flask & stacked Petri culture dishes (x=18..29, y=21..27)
    c.rect(19, 24, 22, 26, R["pink"][4])
    c.hline(19, 22, 26, R["pink"][3])
    c.rect(20, 21, 21, 23, R["glass"][6])
    c.hline(20, 21, 21, R["blue"][4])
    # Petri dish stacks (agar culture plates)
    c.rect(25, 25, 28, 27, R["white"][6])
    c.hline(25, 28, 25, R["pink"][4])
    c.rect(25, 23, 28, 24, R["white"][6])
    c.hline(25, 28, 23, R["yellow"][4])

    # 3) Microtube rack & orange biohazard waste beaker (x=31..38, y=22..27)
    c.rect(31, 24, 35, 27, R["blue"][3])
    c.set(32, 23, R["white"][6])
    c.set(34, 23, R["yellow"][5])
    c.rect(36, 23, 38, 27, R["orange"][4])
    c.hline(36, 38, 23, R["orange"][5])

    # Sliding Tempered Glass Sash lower bar (y=25) & specular glints
    c.hline(7, 40, 25, R["glass"][6])
    c.rect(21, 25, 26, 25, R["steel"][5])
    for d in range(4):
        c.set(9 + d, 17 + d, R["white"][6])
        c.set(34 + d, 18 + d, R["glass"][6])

    # Front stainless perforated air-intake sill (y=29..30)
    c.rect(4, 29, 43, 30, R["steel"][5])
    for sx in range(8, 40, 2):
        c.set(sx, 29, R["steel"][1])

    return c


# ==============================================================================
# 4. mo2k-c10-specimen-fridge (32x48, 2x3, Class A)
# ==============================================================================
def gen_specimen_fridge() -> Canvas:
    c = Canvas(32, 48)
    c.shadow_band(3, 44, 28, 46)

    out = R["coolwhite"][0]
    # Heavy upright -80C Ultra-Low Temperature Specimen Freezer (x=3..28, y=2..44)
    c.rect(3, 2, 28, 44, out)

    # 7px 3/4 Insulated Top Deck (y=3..8 + 1px front lip y=9)
    c.rect(4, 3, 27, 8, R["coolwhite"][4])
    c.hline(4, 27, 3, R["white"][6])
    c.vline(4, 3, 8, R["white"][5])
    c.rect(7, 4, 19, 7, R["coolwhite"][2])
    for gx in range(8, 19, 2):
        c.vline(gx, 4, 6, R["coolwhite"][1])
    c.rect(22, 4, 25, 6, R["steel"][4])
    c.hline(4, 27, 9, R["white"][6])         # 1px front top bevel
    c.hline(4, 27, 10, R["coolwhite"][1])    # 1px eave shadow

    # Clinical Dark-Blue Subzero Monitoring Header (y=11..16)
    c.rect(4, 11, 27, 16, R["blue"][2])
    c.hline(4, 27, 11, R["blue"][4])
    # Glowing -80C LED panel (x=6..17, y=12..15)
    c.rect(6, 12, 17, 15, R["navy"][0])
    c.hline(7, 8, 13, R["teal"][5])          # '-'
    c.rect(10, 12, 11, 14, R["glass"][6])    # '8'
    c.rect(13, 12, 14, 14, R["glass"][6])    # '0'
    c.set(16, 12, R["teal"][5])              # '°'
    c.set(19, 13, R["green"][4])             # status OK LED
    c.set(21, 13, R["glass"][5])             # defrost/frost LED
    c.rect(23, 12, 25, 14, R["steel"][4])    # USB temperature log port

    # Thick Double-Gasket Insulated Freezer Door (x=4..27, y=17..38)
    c.rect(4, 17, 27, 38, R["coolwhite"][2]) # perimeter magnetic gasket
    c.rect(5, 18, 26, 37, R["white"][5])
    c.hline(5, 26, 18, R["white"][6])
    c.vline(5, 18, 37, R["white"][6])
    c.vline(26, 18, 37, R["coolwhite"][3])

    # Heavy left compression hinges
    for hy in (20, 33):
        c.rect(3, hy, 5, hy + 2, R["steel"][3])
        c.set(4, hy, R["steel"][5])

    # Inner sub-chamber divider seam
    c.hline(6, 22, 27, R["coolwhite"][3])
    c.hline(6, 22, 28, R["white"][6])

    # Upper door details: Frost/ULT blue badge + biohazard decal + rack inventory card pocket
    c.rect(7, 20, 12, 24, R["blue"][4])
    c.set(9, 21, R["white"][6])
    c.set(10, 22, R["glass"][6])
    c.set(8, 22, R["glass"][6])
    c.set(9, 23, R["white"][6])
    # Stainless specimen inventory card holder (x=14..21, y=20..24)
    c.frame(14, 20, 21, 24, R["steel"][4])
    c.rect(15, 21, 20, 23, R["white"][6])
    c.hline(16, 19, 22, R["blue"][3])

    # Lower door details: Heated vacuum relief port + Circular 7-Day Temp Chart Recorder!
    c.rect(7, 31, 9, 33, R["steel"][3])
    c.set(8, 32, R["steel"][6])
    c.rect(7, 35, 9, 36, R["orange"][4])     # biohazard warning sticker
    # Circular 7-day paper chart recorder (x=14..20, y=30..35)
    c.rounded_box(14, 30, 20, 35, R["glass"][6], R["steel"][3])
    c.set(17, 32, R["red"][4])               # chart recorder center hub & red trace
    c.set(16, 31, R["teal"][4])
    c.set(18, 33, R["teal"][4])

    # Iconic Heavy Bolted Cam-Latch Freezer Handle (x=23..28, y=23..31)
    c.rect(23, 23, 27, 31, R["steel"][2])
    c.rect(24, 24, 26, 30, R["steel"][5])
    c.vline(24, 24, 30, R["steel"][6])
    c.rect(24, 26, 26, 28, R["blue"][3])
    c.set(27, 25, R["steel"][4])
    c.set(27, 29, R["steel"][4])

    # Lower Compressor Louver Grille & Heavy Casters (y=39..45)
    c.rect(4, 39, 27, 43, R["steel"][2])
    for ly in (40, 42):
        c.hline(6, 21, ly, R["steel"][0])
    c.rect(23, 40, 25, 42, R["steel"][4])
    c.set(24, 41, R["green"][4])
    c.rect(4, 44, 7, 45, R["steel"][3])
    c.rect(24, 44, 27, 45, R["steel"][3])

    return c


# ==============================================================================
# 5. mo2k-c10-audiometry-booth (32x48, 2x3, Class A)
# ==============================================================================
def gen_audiometry_booth() -> Canvas:
    c = Canvas(32, 48)
    c.shadow_band(2, 44, 29, 46)

    # Compact Soundproof Clinic Hearing-Test Booth (x=2..29, y=2..45)
    frame_dark = R["steel"][1]
    c.rect(2, 2, 29, 44, frame_dark)

    # 7px 3/4 Acoustic Roof Deck (y=3..8 + 1px front lip y=9)
    c.rect(3, 3, 28, 8, R["kinari"][4])
    c.hline(3, 28, 3, R["white"][6])
    c.vline(3, 3, 8, R["kinari"][5])
    c.vline(8, 4, 8, R["kinari"][3])         # modular acoustic roof panel seam
    c.vline(23, 4, 8, R["kinari"][3])
    # Roof silent ventilation muffler unit (x=10..21, y=2..6)
    c.rect(10, 2, 21, 6, R["steel"][2])
    c.rect(11, 3, 20, 5, R["steel"][4])
    c.hline(11, 20, 3, R["steel"][5])
    c.hline(3, 28, 9, R["white"][6])         # 1px front roof edge
    c.hline(3, 28, 10, R["steel"][2])        # acoustic roof eave trim

    # Front Soundproof Booth Outer Wall Pillars & Header (y=11..42)
    c.rect(3, 11, 28, 42, R["kinari"][5])
    c.vline(3, 11, 42, R["white"][6])
    c.vline(28, 11, 42, R["kinari"][3])

    # "TEST IN PROGRESS" illuminated indicator lamp on header (x=11..20, y=11..12)
    c.rect(11, 11, 20, 12, R["navy"][0])
    c.hline(12, 19, 11, R["teal"][5])

    # Heavy Sealed Acoustic Door (x=6..25, y=13..42)
    c.frame(6, 13, 25, 42, R["steel"][2])
    c.rect(7, 14, 24, 41, R["white"][5])
    c.vline(7, 14, 41, R["white"][6])
    for hy in (16, 27, 37):
        c.rect(5, hy, 6, hy + 2, R["steel"][4])

    # Double-glazed Soundproof Observation Window (x=9..22, y=15..29)
    c.rect(9, 15, 22, 29, R["steel"][1])
    c.frame(10, 16, 21, 28, R["steel"][3])   # thick double-pane inner acoustic frame reveal
    # Deep warm-shadowed quilted acoustic foam cabin interior (x=11..20, y=17..27)
    c.rect(11, 17, 20, 27, R["stone"][3])
    c.hline(11, 20, 17, R["cream"][4])       # warm ceiling downlight wash at top of cabin
    for wy in range(19, 26, 2):
        for wx in range(12, 20, 2):
            c.set(wx, wy, R["stone"][2])     # acoustic wedge-foam shadow dimples

    # Hanging Diagnostic Audiometry Headphones inside booth (x=11..16, y=18..24)
    # Red = Right ear, Blue = Left ear
    c.hline(12, 15, 18, R["kuro"][0])        # headband arch on hook
    c.vline(12, 19, 20, R["steel"][5])
    c.vline(15, 19, 20, R["steel"][5])
    c.rect(11, 20, 12, 22, R["red"][4])      # Red R-earcup
    c.set(11, 20, R["red"][5])
    c.rect(15, 20, 16, 22, R["blue"][4])     # Blue L-earcup
    c.set(15, 20, R["blue"][5])
    c.vline(13, 23, 26, R["kuro"][1])        # cord + patient response handheld button
    c.set(13, 25, R["white"][6])

    # Interior Round Padded Patient Stool visible in lower cabin (x=15..20, y=24..27)
    c.rect(15, 24, 19, 26, R["teal"][4])
    c.hline(15, 19, 24, R["teal"][5])
    c.vline(17, 26, 27, R["steel"][4])

    # Diagonal double-glazed windowpane specular reflection streak
    c.set(18, 17, R["white"][6])
    c.set(19, 18, R["glass"][6])
    c.set(20, 19, R["glass"][5])
    c.set(19, 17, R["glass"][6])

    # Lower door perforated acoustic panel & heavy compression lever handle (y=31..40)
    c.rect(9, 32, 20, 39, R["coolwhite"][4])
    c.hline(9, 20, 32, R["coolwhite"][3])
    for py in (34, 36, 38):
        for px_i in range(10, 20, 2):
            c.set(px_i, py, R["coolwhite"][2])
    c.rect(22, 28, 24, 33, R["steel"][3])
    c.hline(20, 23, 30, R["steel"][6])

    # Isolated vibration-damping floor threshold & jack panel (y=43..45)
    c.rect(2, 43, 29, 44, R["steel"][3])
    c.hline(3, 28, 43, R["steel"][5])
    c.rect(4, 41, 5, 42, R["steel"][4])

    return c


# ==============================================================================
# 6. mo2k-c10-inbody-analyzer (32x48, 2x3, Class B)
# ==============================================================================
def gen_inbody_analyzer() -> Canvas:
    c = Canvas(32, 48)
    c.shadow_band(5, 43, 26, 46)

    # --- Deep 3/4 Foot-Electrode Scale Platform Base (x=5..26, y=33..44) ---
    c.rounded_box(5, 33, 26, 44, R["coolwhite"][4], R["coolwhite"][0])
    # 9px 3/4 top platform deck (y=34..41)
    c.rect(6, 34, 25, 41, R["white"][5])
    c.hline(7, 24, 34, R["white"][6])
    # 4 Sculpted Metallic Oval Foot-Pad Electrodes (left & right forefoot + heel cups)
    # Left foot electrodes (x=8..13, y=35..40)
    c.rect(8, 35, 13, 37, R["steel"][4])
    c.hline(9, 12, 35, R["steel"][6])
    c.hline(9, 12, 36, R["steel"][5])
    c.rect(9, 39, 13, 40, R["steel"][3])
    c.hline(10, 12, 39, R["steel"][5])
    # Right foot electrodes (x=18..23, y=35..40)
    c.rect(18, 35, 23, 37, R["steel"][4])
    c.hline(19, 22, 35, R["steel"][6])
    c.hline(19, 22, 36, R["steel"][5])
    c.rect(18, 39, 22, 40, R["steel"][3])
    c.hline(19, 21, 39, R["steel"][5])
    # Center divider & front beveled silver skirt (y=41..43)
    c.vline(15, 35, 40, R["coolwhite"][3])
    c.vline(16, 35, 40, R["white"][6])
    c.hline(6, 25, 41, R["white"][6])        # 1px front lip
    c.hline(6, 25, 42, R["steel"][3])
    c.hline(6, 25, 43, R["steel"][1])

    # --- Sleek Central Column (x=12..19, y=14..35) ---
    c.rect(12, 14, 19, 35, R["coolwhite"][1])
    c.rect(13, 14, 18, 35, R["white"][5])
    c.vline(13, 14, 34, R["white"][6])
    c.vline(18, 14, 34, R["coolwhite"][3])
    c.vline(15, 15, 33, R["teal"][4])        # vertical cyan clinical accent
    c.vline(16, 15, 33, R["blue"][3])

    # --- Articulating Left & Right Hand Electrode Bars (x=4..12 & x=19..27, y=16..27) ---
    c.rect(5, 18, 12, 20, R["coolwhite"][2])
    c.hline(6, 12, 18, R["white"][6])
    c.hline(6, 12, 19, R["coolwhite"][4])

    c.rect(19, 18, 26, 20, R["coolwhite"][2])
    c.hline(19, 25, 18, R["white"][6])
    c.hline(19, 25, 19, R["coolwhite"][4])

    for hx0, hx1 in ((4, 7), (24, 27)):
        c.rounded_box(hx0, 16, hx1, 26, R["kuro"][2], R["kuro"][0])
        c.rect(hx0 + 1, 17, hx1 - 1, 18, R["steel"][6])   # thumb electrode pad
        c.vline(hx0 + 1, 20, 24, R["steel"][5])           # palm electrode bar
        c.set((hx0 + hx1) // 2, 27, R["kuro"][2])
        c.set((hx0 + hx1) // 2 + (1 if hx0 < 15 else -1), 28, R["kuro"][3])

    # --- Upper Class B Slim Tablet Console Head (x=9..22, y=3..14) ---
    # Sleek 1-2px metallic silver/charcoal bezel (NO thick boxy CRT block!)
    c.rounded_box(9, 3, 22, 14, R["kuro"][1], R["steel"][2])
    c.hline(10, 21, 3, R["steel"][6])        # 1px slim silver top edge
    # Crisp dark InBody LCD screen (x=10..21, y=4..11)
    c.rect(10, 4, 21, 11, R["navy"][0])
    c.hline(10, 21, 4, R["blue"][4])         # top UI header
    c.hline(11, 17, 6, R["teal"][5])         # weight bar
    c.hline(11, 18, 8, R["green"][4])        # skeletal muscle bar
    c.hline(11, 15, 10, R["yellow"][4])      # body fat bar
    c.set(20, 6, R["glass"][6])              # body composition figure icon
    c.vline(20, 7, 9, R["glass"][5])
    # Tactile silver number keypad strip at bottom of slim console (y=12..13)
    c.hline(11, 20, 12, R["steel"][5])
    c.set(12, 13, R["teal"][4])
    c.set(15, 13, R["white"][6])
    c.set(19, 13, R["green"][4])

    return c


# ==============================================================================
# 7. mo2k-c10-endoscopy-tower (32x48, 2x3, Class B)
# ==============================================================================
def gen_endoscopy_tower() -> Canvas:
    c = Canvas(32, 48)
    c.shadow_band(3, 44, 28, 46)

    # --- Side Chrome Scope Hanger Mast & Coiled Black Endoscope (x=24..29, y=7..39) ---
    c.vline(26, 7, 16, R["steel"][4])
    c.hline(24, 28, 7, R["steel"][6])        # chrome hanger cradle hook
    # Ergonomic black endoscope control handle in cradle (x=25..28, y=8..15)
    c.rect(25, 8, 28, 15, R["kuro"][1])
    c.vline(25, 8, 14, R["kuro"][3])         # rim highlight so black handle pops on dark bg
    c.set(26, 9, R["red"][4])                # suction valve
    c.set(26, 11, R["blue"][4])              # air/water valve
    c.set(28, 10, R["steel"][6])             # angulation wheel
    c.hline(25, 28, 15, R["steel"][4])       # metallic boot collar
    # Coiled flexible black insertion tube + umbilical cord with glossy specular sheen
    for sy in range(16, 37):
        c.set(27, sy, R["kuro"][0])
        c.set(28, sy, R["kuro"][2])          # crisp glossy edge highlight along black tube
        if sy % 4 == 0:
            c.set(27, sy, R["steel"][3])
    c.set(27, 37, R["steel"][6])             # gleaming distal optical tip
    # Umbilical light-guide cable looping into Tier-1 Xenon socket
    c.vline(25, 22, 34, R["kuro"][2])
    c.hline(22, 25, 23, R["kuro"][2])
    c.hline(25, 27, 35, R["kuro"][2])

    # --- Top Component: Class B Slim Surgical HD Monitor (x=6..23, y=2..13) ---
    c.rect(6, 2, 23, 13, R["coolwhite"][1])
    c.hline(6, 23, 2, R["white"][6])         # 1px slim top bezel
    c.frame(7, 3, 22, 12, R["white"][5])
    c.rect(8, 4, 21, 11, R["kuro"][0])
    # Vivid coral-pink endoscopic mucosal lumen view (x=10..17, y=5..10)
    c.rect(11, 5, 16, 10, R["red"][3])
    c.rect(10, 6, 17, 9, R["pink"][3])
    c.rect(12, 6, 15, 9, R["pink"][4])
    c.rect(13, 7, 14, 8, R["red"][1])
    c.set(12, 6, R["white"][6])              # wet specular catchlight
    c.set(15, 8, R["orange"][4])
    # Patient telemetry overlay on right of screen
    c.hline(19, 20, 5, R["teal"][5])
    c.hline(19, 20, 7, R["white"][6])
    c.hline(19, 20, 9, R["green"][4])
    # Monitor neck post (x=13..16, y=13..15)
    c.rect(13, 13, 16, 15, R["steel"][3])
    c.vline(14, 13, 15, R["steel"][5])

    # --- Rolling Medical Tower Rack Cart (x=4..24, y=15..45) ---
    out = R["coolwhite"][0]
    # 5px 3/4 Cart Top Shelf Deck (y=15..19)
    c.rect(4, 15, 24, 19, out)
    c.rect(5, 15, 23, 18, R["coolwhite"][4])
    c.hline(5, 23, 15, R["white"][6])
    c.hline(5, 23, 19, R["white"][6])        # 1px front lip
    c.hline(5, 23, 20, R["coolwhite"][1])    # eave shadow

    # Vertical cart structural side pillars (x=4..6 and x=22..24, y=20..41)
    c.rect(4, 20, 6, 41, out)
    c.vline(5, 20, 41, R["white"][5])
    c.rect(22, 20, 24, 41, out)
    c.vline(23, 20, 41, R["coolwhite"][3])

    # Sterile water bottle mounted on left pillar (x=2..4, y=27..33)
    c.rect(2, 28, 4, 33, R["glass"][4])
    c.vline(2, 29, 32, R["glass"][6])
    c.hline(2, 4, 27, R["blue"][4])

    c.rect(7, 21, 21, 40, R["kuro"][1])

    # Tier 1 (y=21..26): Xenon Light Source & Video Processor
    c.rect(7, 21, 21, 25, R["white"][5])
    c.hline(7, 21, 21, R["blue"][4])
    c.rect(8, 22, 12, 24, R["navy"][0])
    c.hline(9, 11, 23, R["teal"][5])
    c.rect(18, 22, 20, 24, R["steel"][2])
    c.set(19, 23, R["glass"][6])             # glowing xenon light-guide port
    c.set(15, 23, R["green"][4])
    c.hline(7, 21, 26, R["coolwhite"][3])

    # Tier 2 (y=28..33): CO2 Insufflator & Flushing Pump
    c.rect(7, 28, 21, 32, R["coolwhite"][5])
    c.rect(8, 29, 13, 31, R["navy"][0])
    c.set(9, 30, R["green"][4])
    c.set(11, 30, R["yellow"][4])
    c.rect(15, 29, 17, 31, R["blue"][3])
    c.set(19, 30, R["teal"][4])
    c.hline(7, 21, 33, R["coolwhite"][3])

    # Tier 3 (y=35..40): Lower Drawer & Isolation Transformer
    c.rect(7, 35, 21, 40, R["white"][4])
    c.hline(7, 21, 35, R["white"][6])
    c.hline(12, 16, 37, R["steel"][3])
    c.set(9, 38, R["orange"][4])

    # 4px 3/4 Rolling Cart Base & 4 Twin-Wheel Medical Casters (y=41..45)
    c.rect(3, 41, 25, 43, R["coolwhite"][4])
    c.hline(4, 24, 41, R["white"][6])
    c.hline(3, 25, 43, R["steel"][2])
    for wx in (4, 9, 19, 23):
        c.rect(wx, 44, wx + 1, 45, R["kuro"][1])
        c.set(wx, 44, R["steel"][5])

    return c


# ==============================================================================
# 8. mo2k-c10-dialysis-machine (48x32, 3x2, Class B)
# ==============================================================================
def gen_dialysis_machine() -> Canvas:
    c = Canvas(48, 32)
    c.shadow_band(2, 28, 45, 30)

    # --- LEFT: Gleaming White-and-Blue Hemodialysis Pump Machine (x=2..20, y=1..29) ---
    c.vline(6, 1, 10, R["steel"][5])
    c.hline(4, 7, 1, R["steel"][5])
    c.rect(3, 2, 5, 6, R["glass"][5])
    c.set(4, 3, R["white"][6])
    c.set(4, 7, R["glass"][4])

    # Class B Slim Touchscreen Monitor Head (x=8..18, y=3..10) - 1px slim top bezel
    c.rect(8, 3, 18, 10, R["coolwhite"][0])
    c.hline(8, 18, 3, R["white"][6])
    c.rect(9, 4, 17, 9, R["navy"][0])
    c.hline(9, 17, 4, R["blue"][4])
    c.hline(10, 14, 6, R["teal"][5])
    c.hline(10, 15, 7, R["green"][4])
    c.set(16, 8, R["yellow"][4])
    c.set(17, 1, R["green"][4])
    c.set(17, 2, R["steel"][4])

    # Main Pump Console Body (x=3..18, y=11..28)
    c.rect(3, 11, 18, 28, R["coolwhite"][0])
    # 5px 3/4 Console Top Shoulder Deck (y=11..15)
    c.rect(4, 11, 17, 14, R["coolwhite"][5])
    c.hline(4, 17, 11, R["blue"][4])
    c.hline(4, 17, 15, R["white"][6])        # 1px front lip
    c.hline(4, 17, 16, R["coolwhite"][1])    # eave shadow

    # Front Pump Face (y=17..27)
    c.rect(4, 17, 17, 27, R["white"][5])
    c.vline(4, 17, 27, R["blue"][3])
    for rx in (6, 11):
        c.rect(rx, 18, rx + 3, 21, R["steel"][1])
        c.rect(rx + 1, 19, rx + 2, 20, R["steel"][6])
        c.set(rx + 1, 18, R["red"][4])
    c.hline(7, 13, 23, R["glass"][5])
    c.rect(6, 24, 9, 27, R["white"][4])
    c.hline(6, 9, 24, R["red"][4])
    c.rect(11, 24, 14, 27, R["white"][4])
    c.hline(11, 14, 24, R["blue"][4])

    # External Vertical Hollow-Fiber Dialyzer Cylinder (x=18..20, y=14..23)
    c.rect(18, 15, 20, 22, R["glass"][5])
    c.vline(19, 16, 21, R["red"][3])
    c.hline(18, 20, 14, R["red"][4])
    c.hline(18, 20, 23, R["blue"][4])
    c.hline(20, 22, 18, R["red"][3])
    c.hline(20, 22, 20, R["blue"][4])

    c.rect(2, 28, 19, 29, R["steel"][3])
    c.set(3, 29, R["kuro"][1])
    c.set(18, 29, R["kuro"][1])

    # --- RIGHT: Comfortable Medical Dialysis Recliner Chair (x=22..45, y=4..29) ---
    ch_out = R["tile"][0]
    c.rect(25, 27, 42, 29, R["steel"][2])
    c.hline(26, 41, 28, R["steel"][5])

    # Unbroken 5px 3/4 Top Bolster (y=4..8) + Crease (y=9) + Reclined Backrest (y=10..15)
    c.rounded_box(24, 4, 43, 16, R["tile"][4], ch_out)
    c.rect(25, 5, 42, 8, R["tile"][5])       # unbroken 5px 3/4 top bolster plane
    c.hline(25, 41, 5, R["tile"][6])
    c.hline(25, 42, 8, R["tile"][6])         # 1px front bolster lip
    c.hline(25, 42, 9, R["tile"][2])         # bolster crease
    c.rect(25, 10, 42, 15, R["tile"][4])
    c.vline(25, 10, 15, R["tile"][5])
    c.vline(42, 10, 15, R["tile"][3])
    # Plush white sanitary head pillow cleanly placed on upper reclined back (y=9..13)
    c.hline(29, 38, 9, R["white"][6])
    c.rect(29, 10, 38, 12, R["white"][5])
    c.vline(29, 10, 12, R["white"][6])
    c.hline(29, 38, 13, R["coolwhite"][3])

    # Deep Seat & Elevated Legrest Ottoman (x=25..42, y=16..27)
    c.rect(25, 16, 42, 27, ch_out)
    c.rect(26, 16, 41, 21, R["tile"][5])     # 6px 3/4 seat deck
    c.hline(26, 41, 21, R["tile"][6])
    c.hline(26, 41, 22, R["tile"][2])
    c.rect(26, 23, 41, 26, R["tile"][3])
    c.hline(26, 41, 23, R["tile"][4])
    # Cozy folded cream patient blanket draped across lap (x=28..39, y=18..23)
    c.rect(28, 18, 39, 22, R["cream"][5])
    c.hline(28, 39, 18, R["cream"][6])
    c.hline(28, 39, 21, R["teal"][4])
    c.hline(28, 39, 23, R["cream"][3])

    # Wide Padded Left & Right Dialysis Armrests (x=22..26 & x=41..45, y=13..25)
    for ax0, ax1 in ((22, 26), (41, 45)):
        c.rect(ax0, 13, ax1, 25, ch_out)
        c.rect(ax0 + 1, 14, ax1 - 1, 18, R["tile"][6])   # 5px wide padded arm deck
        c.hline(ax0 + 1, ax1 - 1, 18, R["white"][6])
        c.hline(ax0 + 1, ax1 - 1, 19, R["tile"][2])
        c.rect(ax0 + 1, 20, ax1 - 1, 24, R["tile"][4])

    return c


# ==============================================================================
# 9. mo2k-c10-checkup-lockers (48x48, 3x3, Class A)
# ==============================================================================
def gen_checkup_lockers() -> Canvas:
    c = Canvas(48, 48)
    c.shadow_band(2, 44, 45, 46)

    w_out = R["cedar"][0]
    # Full Class A Warm Light-Wood & White Checkup Locker Bank (x=2..45, y=3..45)
    c.rect(2, 3, 45, 45, w_out)

    # 7px 3/4 Warm Birch/Oak Top Deck (y=4..9 + 1px front lip y=10)
    c.rect(3, 4, 44, 9, R["cedar"][5])
    c.hline(3, 44, 4, R["cedar"][6])
    c.vline(3, 4, 9, R["cedar"][6])
    c.hline(18, 28, 6, R["cedar"][4])
    c.hline(24, 34, 8, R["cedar"][4])
    c.hline(3, 44, 10, R["cedar"][6])        # 1px crisp front edge
    c.hline(3, 44, 11, R["cedar"][2])        # 2px eave shadow
    c.hline(3, 44, 12, R["cedar"][3])

    # 3D Woven Towel Basket on top-left (x=6..16, y=1..7)
    c.rect(6, 2, 16, 7, R["cedar"][1])
    c.rect(7, 2, 15, 4, R["cream"][3])       # 3px 3/4 basket top opening
    c.rect(8, 1, 14, 3, R["white"][6])       # rolled white towels inside
    c.hline(8, 14, 3, R["teal"][4])
    c.rect(7, 5, 15, 6, R["cream"][5])       # woven basket front face
    # Small keyband return tray on top-right of deck (x=35..42, y=5..8)
    c.rect(35, 5, 42, 8, R["coolwhite"][1])
    c.rect(36, 5, 41, 7, R["white"][5])
    c.set(37, 6, R["teal"][4])
    c.set(39, 6, R["blue"][4])

    # Main Cabinet Oak Frame & Dividers (y=13..44)
    c.rect(3, 13, 44, 44, R["cedar"][4])
    c.vline(3, 13, 44, R["cedar"][5])
    c.vline(44, 13, 44, R["cedar"][3])

    # --- Left & Center Bays: 2x2 White Keycard Lockers (x=5..17 & x=19..31, y=13..36) ---
    locker_num_cols = [R["teal"][4], R["teal"][4], R["blue"][4], R["blue"][4]]
    idx = 0
    for ly0, ly1 in ((13, 24), (25, 36)):
        for lx0, lx1 in ((5, 17), (19, 31)):
            c.rect(lx0, ly0, lx1, ly1, R["coolwhite"][1])
            c.rect(lx0 + 1, ly0 + 1, lx1 - 1, ly1 - 1, R["white"][5])
            c.hline(lx0 + 1, lx1 - 1, ly0 + 1, R["white"][6])
            c.vline(lx0 + 1, ly0 + 1, ly1 - 1, R["white"][6])
            c.hline(lx0 + 1, lx1 - 1, ly1 - 1, R["coolwhite"][4])
            # Number tag badge on top-left
            c.rect(lx0 + 2, ly0 + 2, lx0 + 4, ly0 + 3, locker_num_cols[idx])
            # 2 crisp vent louvers on top-right
            c.hline(lx1 - 5, lx1 - 2, ly0 + 2, R["coolwhite"][2])
            c.hline(lx1 - 5, lx1 - 2, ly0 + 4, R["coolwhite"][2])
            # Electronic RFID wristband lock & handle on right middle
            c.rect(lx1 - 3, ly0 + 6, lx1 - 2, ly0 + 8, R["steel"][4])
            c.set(lx1 - 3, ly0 + 6, R["green"][4])
            idx += 1

    # --- Right Bay: Open Cubbies with Folded Pastel Exam Gowns (x=33..43, y=13..36) ---
    c.rect(33, 13, 43, 36, R["cedar"][1])
    # Shelf 1 (y=13..20): Pastel Mint-Teal Gowns
    c.hline(33, 43, 20, R["cedar"][4])
    for sy, col_top, col_sh in ((15, R["teal"][5], R["teal"][3]), (17, R["teal"][4], R["teal"][2])):
        c.rect(34, sy, 42, sy + 1, col_top)
        c.hline(34, 42, sy + 1, col_sh)
        c.hline(37, 39, sy, R["white"][6])
    # Shelf 2 (y=21..28): Pastel Peach/Pink Gowns
    c.hline(33, 43, 28, R["cedar"][4])
    for sy, col_top, col_sh in ((23, R["pink"][5], R["pink"][3]), (25, R["pink"][4], R["pink"][2])):
        c.rect(34, sy, 42, sy + 1, col_top)
        c.hline(34, 42, sy + 1, col_sh)
        c.hline(37, 39, sy, R["white"][6])
    # Shelf 3 (y=29..36): Pastel Sky-Blue Gowns & White Towels
    c.hline(33, 43, 36, R["cedar"][4])
    c.rect(34, 31, 38, 35, R["glass"][6])
    c.hline(34, 38, 32, R["blue"][4])
    c.hline(34, 38, 34, R["blue"][4])
    c.rect(39, 31, 42, 35, R["white"][6])
    c.hline(39, 42, 33, R["coolwhite"][3])

    # --- Bottom Slipper Cubbies Row (x=5..43, y=38..43) ---
    slipper_cols = [R["teal"][4], R["blue"][4], R["pink"][4], R["cream"][5]]
    cubby_spans = [(5, 13), (15, 23), (25, 33), (35, 43)]
    for (cx0, cx1), scol in zip(cubby_spans, slipper_cols):
        c.rect(cx0, 38, cx1, 43, R["cedar"][1])
        c.rect(cx0 + 2, 40, cx0 + 3, 42, scol)
        c.rect(cx0 + 5, 40, cx0 + 6, 42, scol)
        c.set(cx0 + 2, 40, R["white"][6])
        c.set(cx0 + 5, 40, R["white"][6])

    c.hline(3, 44, 44, R["cedar"][2])

    return c


# ==============================================================================
# 10. mo2k-c10-specimen-passbox (32x32, 2x2, Class A)
# ==============================================================================
def gen_specimen_passbox() -> Canvas:
    c = Canvas(32, 32)
    c.shadow_band(2, 29, 29, 31)

    out = R["coolwhite"][0]
    # Clinical Sample Collection Pass-Box Window Counter (x=2..29, y=2..29)
    c.rect(2, 2, 29, 29, out)

    # 5px 3/4 Upper Stainless/White Pass-Box Top Deck (y=3..6 + 1px front lip y=7)
    c.rect(3, 3, 28, 6, R["coolwhite"][4])
    c.hline(3, 28, 3, R["white"][6])
    c.vline(3, 3, 6, R["white"][5])
    c.hline(3, 28, 7, R["white"][6])         # 1px front top lip
    c.hline(3, 28, 8, R["coolwhite"][2])     # 1px eave shadow

    # Clinical Teal Signage Header (y=9..11)
    c.rect(3, 9, 28, 11, R["teal"][3])
    c.hline(3, 28, 9, R["teal"][4])
    c.hline(5, 7, 10, R["white"][6])         # white medical cross emblem
    c.vline(6, 9, 11, R["white"][6])
    c.hline(10, 19, 10, R["white"][6])
    c.set(24, 10, R["green"][4])             # interlock green LED
    c.set(26, 10, R["orange"][4])

    # Brushed Stainless Twin-Pane Pass-Through Window Frame (x=3..28, y=12..19)
    c.rect(3, 12, 28, 19, R["steel"][4])
    c.vline(3, 12, 19, R["steel"][6])
    c.vline(28, 12, 19, R["steel"][2])

    # Left Sliding Glass Pane (x=5..14, y=12..18) - closed frosted/clear glass with Rack #1 visible behind!
    c.rect(5, 12, 14, 18, R["glass"][3])
    # Rack #1 visible behind glass + specular diagonal reflection
    c.rect(6, 16, 13, 18, R["blue"][3])
    c.set(7, 15, R["red"][4])
    c.set(9, 15, R["pink"][4])
    c.set(11, 15, R["glass"][6])
    c.set(6, 13, R["white"][6])
    c.set(7, 14, R["glass"][6])
    c.set(8, 15, R["glass"][5])
    c.vline(14, 12, 18, R["steel"][6])       # sliding glass mullion handle bar

    # Right Open Pass-Through Chamber (x=15..26, y=12..18) - dark stainless depth + numbered Rack #2 + Urine Cup!
    c.rect(15, 12, 26, 18, R["steel"][1])
    c.hline(15, 26, 12, R["glass"][5])       # interior sterile top light strip
    c.rect(16, 16, 21, 18, R["teal"][3])
    c.hline(16, 21, 16, R["teal"][5])
    c.set(17, 17, R["white"][6])             # rack number label
    for idx, cap in enumerate([R["yellow"][4], R["red"][4], R["green"][4]]):
        draw_vial(c, 18 + idx, 14, cap, 3)
    # Sterile amber urine specimen cup with red screw cap (x=23..25, y=15..18)
    c.rect(23, 16, 25, 18, R["yellow"][4])
    c.set(23, 16, R["glass"][6])
    c.hline(23, 25, 15, R["red"][4])

    # Projecting 4px 3/4 Stainless Steel Counter Sill (x=3..28, y=19..22) + Eave + Base Cabinet
    c.rect(3, 19, 28, 22, R["steel"][5])
    c.hline(3, 28, 19, R["steel"][4])
    c.hline(3, 28, 22, R["white"][6])        # 1px gleaming front bullnose edge
    c.hline(3, 28, 23, R["coolwhite"][1])    # 1px eave shadow
    # Barcode label tray & pen on left counter sill
    c.rect(4, 19, 7, 21, R["white"][6])
    c.set(8, 20, R["blue"][4])

    # Lower Clean White Clinical Wall/Cabinet Base (y=24..28)
    c.rect(3, 24, 28, 28, R["white"][5])
    c.vline(15, 24, 28, R["coolwhite"][2])
    c.vline(16, 24, 28, R["white"][6])
    c.hline(9, 12, 25, R["steel"][4])
    c.hline(19, 22, 25, R["steel"][4])
    c.hline(2, 29, 29, R["steel"][2])        # stainless kickplate

    return c


SPRITES = [
    ("mo2k-c10-blood-draw-chair", "2x2 Class A", gen_blood_draw_chair),
    ("mo2k-c10-hematology-analy", "3x2 Class B", gen_hematology_analy),
    ("mo2k-c10-biosafety-cab", "3x3 Class A", gen_biosafety_cab),
    ("mo2k-c10-specimen-fridge", "2x3 Class A", gen_specimen_fridge),
    ("mo2k-c10-audiometry-booth", "2x3 Class A", gen_audiometry_booth),
    ("mo2k-c10-inbody-analyzer", "2x3 Class B", gen_inbody_analyzer),
    ("mo2k-c10-endoscopy-tower", "2x3 Class B", gen_endoscopy_tower),
    ("mo2k-c10-dialysis-machine", "3x2 Class B", gen_dialysis_machine),
    ("mo2k-c10-checkup-lockers", "3x3 Class A", gen_checkup_lockers),
    ("mo2k-c10-specimen-passbox", "2x2 Class A", gen_specimen_passbox),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 260
    pad = 20
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 33, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c10_b07 (Clinical Lab / Phlebotomy / Health Checkup) - 4x QA Sheet (fable-city locked)",
        fill=(235, 240, 248, 255),
        font=font,
    )

    for i, (sid, meta, img) in enumerate(rendered):
        col_i = i % cols
        row_i = i // cols
        cx = pad + col_i * cell_w
        cy = header_h + pad + row_i * cell_h

        card_x0, card_y0 = cx + 8, cy + 6
        card_x1, card_y1 = cx + cell_w - 8, cy + cell_h - 10
        draw.rectangle([card_x0, card_y0, card_x1, card_y1], fill=(44, 48, 62, 255), outline=(78, 86, 108, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        ox = cx + (cell_w - up.width) // 2
        oy = cy + 20 + (196 - up.height) // 2

        for gy in range(0, up.height + 1, 16 * scale):
            draw.line([(ox, oy + gy), (ox + up.width, oy + gy)], fill=(62, 68, 86, 255))
        for gx in range(0, up.width + 1, 16 * scale):
            draw.line([(ox + gx, oy), (ox + gx, oy + up.height)], fill=(62, 68, 86, 255))

        sheet.alpha_composite(up, (ox, oy))

        short_id = sid.replace("mo2k-c10-", "")
        draw.text((cx + 16, card_y1 - 34), short_id, fill=(242, 245, 250, 255), font=font)
        draw.text((cx + 16, card_y1 - 18), f"{meta} ({img.width}x{img.height}px)", fill=(155, 195, 220, 255), font=font)

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, fn in SPRITES:
        canvas = fn()
        out_file = PIECES_DIR / f"{sid}.png"
        canvas.verify_and_save(out_file)
        rendered.append((sid, meta, canvas.img))
        print(f"OK {sid}.png ({canvas.w}x{canvas.h})")

    build_preview_4x(rendered)
    print(f"Saved 4x preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
