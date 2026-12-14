#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Occult-Zombie Urban Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 post-apocalyptic Korean urban quarantine
vehicle chassis (facing RIGHT, 100% 0-degree horizontal roof/hood/box/beltline/sill
edges, clearly visible flat top roof planes >= 20% height, ZERO diagonal/isometric skew,
steep shattered/barred windshields, vertical right-facing front faces, 2 crisp tires on
horizontal axles, dark ground contact shadow using ink[0], ZERO #000000):

  1. pieces/oz-veh-burned-taxi-a.png (80x32, 5x2 tiles)
     Abandoned soot-stained Korean urban zombie-outbreak taxi facing right.
     Callable: draw_oz_burned_taxi(variant="a")
       - "a": scorched/abandoned yellow-soot Korean taxi with crooked cracked roof light,
              shattered dark glass, peeling muted yellow/orange paint with rust/char
              patches & buckled hood corner, 2 deflated/dusty tires.
       - "b": barricaded survivor sedan with bolted roof supply rack, barred side
              windows, louvered windshield visor, welded steel hood slats & ram bumper.

  2. pieces/oz-veh-decon-truck-a.png (96x48, 6x3 tiles)
     Military quarantine biohazard decon truck facing right.
     Callable: draw_oz_decon_truck(variant="a")
       - "a": biohazard olive/yellow quarantine decon military truck with flat olive-steel
              rear containment box (x=4..60, flat roof deck y=4..13 with NBC vents &
              yellow/black hazard trim, biohazard emblem on side), armored cab (x=62..90)
              with flat roof, yellow beacon, barred windshield & heavy ram bumper.
       - "b": abandoned Korean 119 city box ambulance with grimy white patient module,
              red cross emblem on roof & side, crimson stripe, blood/soot stains, and
              broken red/blue rooftop strobe bar.

Also saves 4x nearest-neighbor previews:
  - oz-veh-burned-taxi-a_4x.png
  - oz-veh-decon-truck-a_4x.png
  - preview_oz_b1_4x.png (all 4 variants arranged on dark cracked quarantine asphalt)

Verifies every PNG & variant against occult-zombie.json via objectgen_v2.palette.verify_sprite
(pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path = PALETTE_PATH) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


_RAMPS: dict[str, list[RGBA]] | None = None


def _get_ramps() -> dict[str, list[RGBA]]:
    global _RAMPS
    if _RAMPS is None:
        _RAMPS = load_ramps(PALETTE_PATH)
    return _RAMPS


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


# =============================================================================
# 1. BURNED KOREAN TAXI / BARRICADED SURVIVOR SEDAN (80x32, 5x2 tiles)
# =============================================================================


def _draw_sedan_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Grounded dark contact shadow (y=25..29) using ink[0] (#0f1723) + ink[1]/asphalt[0] tips."""
    ink = R["ink"]
    asphalt = R["asphalt"]
    cv.hline(x0 + 3, x1 - 3, 25, asphalt[0])
    cv.hline(x0 + 1, x1 - 1, 26, ink[0])
    cv.hline(x0, x1, 27, ink[0])
    cv.set(x0, 27, ink[1])
    cv.set(x1, 27, ink[1])
    cv.hline(x0 + 2, x1 - 2, 28, ink[0])
    cv.set(x0 + 2, 28, ink[1])
    cv.set(x1 - 2, 28, ink[1])
    cv.hline(x0 + 6, x1 - 6, 29, ink[1])
    cv.set(x0 + 6, 29, asphalt[0])
    cv.set(x1 - 6, 29, asphalt[0])


def _draw_sedan_apocalypse_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    flare_top: RGBA,
    flare_lip: RGBA,
    deflated: bool = True,
) -> None:
    """Crisp 9x9 dusty/deflated or armored steelie wheel on horizontal axle (cy=22, ground y=26)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    soil = R["soil"]
    earth = R["earth"]
    cha = R["cha"]

    # Sculpted horizontal fender arch flare above recessed wheelhouse
    cv.hline(cx - 3, cx + 3, cy - 6, flare_top)
    cv.hline(cx - 4, cx + 4, cy - 5, flare_lip)

    # Recessed dark wheel-well arch void
    for dy in range(-4, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, ink[0])

    if deflated:
        # Deflated & ash-dusted rubber tire: smooth upper curve + wide flat-bottom squat (dx=-3..3 at dy=4)
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dy < 3:
                    in_tire = dx * dx + dy * dy <= 20
                elif dy == 3:
                    in_tire = abs(dx) <= 4
                else:
                    in_tire = abs(dx) <= 3  # wider flat deflated contact patch (normal circle is <=2)
                if not in_tire:
                    continue
                if dy == 4:
                    # Flat squatted rubber footprint dusted with dry urban ash
                    c = soil[1] if abs(dx) == 2 else kuro[0]
                elif dy == 3 and abs(dx) in (3, 4):
                    c = earth[1] if abs(dx) == 3 else kuro[0]  # pinched lower sidewall bulge
                elif dy <= -2 and dx <= 1:
                    c = asphalt[3]  # dusty NW rubber tread highlight
                elif (dx + dy) % 3 == 0 and abs(dx) >= 3 and dy >= 0:
                    c = soil[2]     # dry urban dust on tire shoulder
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

        # Exposed rusty stamped black/steel wheel rim (missing hubcap!)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    cv.set(cx + dx, cy + dy, steel[2])
        for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1)]:
            cv.set(cx + sx, cy + sy, steel[4])
        for sx, sy in [(1, 1), (0, 2), (-1, 2)]:
            cv.set(cx + sx, cy + sy, cha[2])  # rusted steelie rim spots
        for sx, sy in [(-1, -2), (1, -2), (-2, 1), (2, 0)]:
            cv.set(cx + sx, cy + sy, kuro[0])  # dark steelie lug/vent holes
        cv.set(cx, cy, cha[3])  # rusted axle spindle nut
    else:
        # Heavy reinforced survivor sedan tire + bolted armor hub plate
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= 20:
                    if dy == 4 or dx == 4:
                        c = kuro[0]
                    elif dy <= -2 and dx <= 1:
                        c = asphalt[3]
                    elif dy == 3 and abs(dx) <= 2:
                        c = soil[1]
                    else:
                        c = kuro[1]
                    cv.set(cx + dx, cy + dy, c)

        # Bolted steel disc hub
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    cv.set(cx + dx, cy + dy, steel[3])
        for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1)]:
            cv.set(cx + sx, cy + sy, steel[5])
        for sx, sy in [(1, 1), (2, 0), (0, 2), (-1, 1)]:
            cv.set(cx + sx, cy + sy, steel[2])
        cv.set(cx, cy, kuro[1])


def draw_oz_burned_taxi(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Occult-Zombie Korean urban taxi / survivor sedan facing right.

    Variants:
      - 'a': Scorched/abandoned yellow-soot Korean taxi with crooked cracked roof light,
             shattered dark windshield & side glass, peeling muted yellow/orange body
             with rust/char patches & buckled hood corner, 2 deflated/dusty tires.
      - 'b': Barricaded survivor sedan with bolted steel roof supply rack, barred windows,
             louvered windshield armor, welded steel hood slats & heavy front ram bumper.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported burned_taxi variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    orange = R["orange"]
    yellow = R["yellow"]
    maple = R["maple"]
    red = R["red"]
    soil = R["soil"]
    earth = R["earth"]
    midori = R["midori"]
    teal = R["teal"]

    if variant == "a":
        # Muted faded Korean urban yellow/amber-orange taxi palette + rust/char tones
        out_n = cha[2]        # warm dark rust-brown sel-out (#5a2e33)
        out_low = kuro[1]     # soot-darkened lower sill (#1a212b)
        top_spec = cha[7]     # sunlit faded yellow-amber roof/hood eave (#e8c890)
        top_bright = aka[6]   # warm Korean taxi amber-orange crown (#e0a070)
        top_mid = cha[6]      # main muted yellow-ochre top plane (#d0a068)
        top_shade = cha[5]    # weathered amber shade (#b47a4c)
        top_seam = cha[4]     # oxidized roof drip seam (#95593f)
        side_up = cha[6]      # upper door shoulder
        side_mid = aka[5]     # Korean taxi muted orange-amber mid door (#c87850)
        side_low = cha[4]     # grimy lower door panel
        shut_col = cha[2]     # dark door shutline
    else:
        # Barricaded gunmetal-slate Korean survivor sedan palette
        out_n = ibushi[1]     # dark gunmetal sel-out (#2a313b)
        out_low = kuro[1]
        top_spec = ibushi[6]  # sunlit cold gunmetal eave (#b5bdc6)
        top_bright = ibushi[5]
        top_mid = ibushi[4]   # main slate-steel roof/hood top (#777f88)
        top_shade = ibushi[3]
        top_seam = ibushi[2]
        side_up = ibushi[4]
        side_mid = ibushi[3]
        side_low = ibushi[2]
        shut_col = kuro[1]

    # 1. Grounded dark contact shadow (y=25..29, x=8..72)
    _draw_sedan_contact_shadow(cv, 8, 72 if variant == "b" else 71, R)

    # 2. Clearly Visible Flat Horizontal 3/4 Roof Plane (y=4..10, x=22..49 -> 7px = 30.4% height!)
    # Strictly 0-degree horizontal north roof outline (y=4)
    cv.hline(23, 48, 4, out_n)
    cv.set(22, 5, out_n)
    cv.set(49, 5, out_n)

    # Flat horizontal roof sheet metal (y=5..9) + strictly 0-degree south roof eave (y=10)
    cv.hline(23, 48, 5, top_spec)
    cv.hline(22, 49, 6, top_bright)
    cv.hline(22, 49, 7, top_mid)
    cv.hline(22, 49, 8, top_shade)
    cv.hline(22, 49, 9, top_seam)
    cv.hline(22, 49, 10, top_spec)

    if variant == "a":
        # Feathered soot & scorch plumes across flat yellow-amber roof + rust blisters
        cv.hline(43, 47, 5, cha[5])
        cv.hline(45, 48, 5, soil[2])
        cv.hline(42, 46, 6, soil[2])
        cv.hline(47, 49, 6, kuro[2])
        cv.hline(40, 44, 7, cha[4])
        cv.hline(45, 49, 7, kuro[1])
        cv.hline(43, 46, 8, soil[1])
        cv.hline(47, 49, 8, kuro[2])
        cv.hline(45, 49, 9, kuro[1])
        cv.hline(46, 49, 10, cha[5])  # heat-dulled south roof eave near burned A-pillar
        # Peeling paint & rust spot on rear-left roof corner
        cv.hline(24, 27, 6, yellow[4])
        cv.hline(25, 28, 8, cha[3])
        cv.set(26, 7, aka[3])

        # Tilted, Cracked Korean Taxi Roof Cap ("TAXI" / 택시 lantern, x=32..41, y=1..7)
        # Left base still clamped at y=6; right side wrenched upward 1px & cracked open!
        cv.hline(33, 36, 3, cha[2])           # left half top bezel (lower/tilted)
        cv.hline(37, 40, 2, kuro[2])          # right half top bezel (tilted 1px higher!)
        cv.set(32, 4, cha[2])
        cv.hline(33, 36, 4, yellow[5])        # faded cream-yellow taxi sign shell
        cv.set(37, 3, ink[0])                 # dark jagged crack fissure splitting roof sign!
        cv.hline(38, 40, 3, yellow[4])
        cv.set(41, 3, kuro[2])
        cv.set(32, 5, kuro[1])
        cv.hline(33, 35, 5, cha[7])           # faded amber "TAXI" face
        cv.set(35, 5, teal[2])                # faded Seoul/city taxi blue-teal glyph mark
        cv.set(36, 5, ink[0])                 # diagonal crack continuing through lantern
        cv.set(37, 4, kuro[1])
        cv.hline(38, 40, 4, cha[6])
        cv.set(41, 4, ink[0])                 # broken-off right corner exposing dark bulb cavity
        # Crooked detached rubber mounting bar & exposed wire on roof (y=5..7)
        cv.hline(33, 37, 6, kuro[1])
        cv.hline(38, 40, 5, kuro[2])          # popped right bracket lifted 1px off roof
        cv.set(39, 6, ink[0])                 # dark gap beneath lifted sign bracket
        cv.hline(33, 40, 7, soil[1])          # soot/contact shadow under crooked taxi sign
    else:
        # Variant 'b': Welded low-profile survivor roof cargo rack (x=25..46, y=2..8)
        # 4 dark mounting feet bolted onto roof
        for fx in (26, 33, 39, 45):
            cv.set(fx, 8, kuro[1])
            cv.set(fx, 5, kuro[1])
        # Steel tubular roof-rack perimeter frame
        cv.hline(26, 45, 3, steel[2])
        cv.hline(26, 45, 7, steel[5])
        cv.vline(25, 4, 7, steel[3])
        cv.vline(46, 4, 7, steel[4])
        # Crimson-rust fuel jerrycan (x=27..32, y=3..6) + olive ammo/supply box (x=34..43, y=3..6)
        cv.rect(27, 4, 32, 6, maple[3])
        cv.hline(27, 31, 3, maple[4])
        cv.set(28, 4, maple[5])
        cv.set(31, 5, maple[1])               # stamped X rib on jerrycan
        cv.rect(34, 4, 43, 6, midori[3])
        cv.hline(34, 43, 3, midori[5])
        cv.hline(34, 43, 6, midori[2])
        # Tie-down strap across cargo
        cv.vline(38, 3, 7, yellow[4])

    # 3. Rear 3/4 Backlight (x=17..21, y=5..11) + Boxy Flat 3/4 Trunk Deck (x=9..20, y=10..15)
    rear_glass_top = [(21, 5), (20, 6), (19, 7), (18, 8), (17, 9)]
    for gx, gy in rear_glass_top:
        cv.set(gx, gy, out_n)
        if gy + 1 <= 11:
            cv.vline(gx, gy + 1, 11, glass[0] if variant == "a" else kuro[2])
    if variant == "a":
        # Shattered hole & jagged glass shards in rear backlight
        cv.rect(19, 8, 20, 10, ink[0])
        cv.set(21, 7, glass[5])
        cv.set(18, 9, glass[4])
    else:
        # Bolted steel louvers over rear glass
        for ly in (7, 9, 11):
            cv.hline(18, 21, ly, steel[4])

    # Strictly 0-degree horizontal 3/4 trunk deck (x=9..19, y=10..15)
    cv.hline(11, 18, 10, out_n)
    cv.set(10, 11, out_n)
    cv.hline(11, 19, 11, top_spec if variant == "b" else yellow[3])
    cv.set(9, 12, out_n)
    cv.hline(10, 19, 12, top_bright)
    cv.set(9, 13, out_n)
    cv.hline(10, 19, 13, top_mid)
    cv.set(9, 14, out_n)
    cv.hline(10, 19, 14, top_shade)
    cv.set(9, 15, out_n)
    cv.hline(10, 19, 15, top_spec)

    if variant == "a":
        # Rust blister & popped 1px dark trunk-ajar gap on burned taxi
        cv.hline(12, 16, 12, cha[3])
        cv.set(14, 13, aka[3])
        cv.hline(10, 15, 14, ink[0])          # dark gap of slightly popped trunk lid!
        cv.hline(10, 15, 13, cha[5])
    else:
        # Bolted steel trunk reinforcement plate
        cv.rect(12, 11, 17, 13, steel[3])
        cv.hline(12, 17, 11, steel[5])
        cv.set(12, 12, kuro[1])
        cv.set(17, 12, kuro[1])

    # 4. Steep Front 3/4 Windshield (x=50..54, y=5..14) + Flat 3/4 Hood (x=54..70, y=10..15)
    ws_north = [(50, 5), (51, 6), (52, 7), (53, 8), (54, 9)]
    for wx, wy in ws_north:
        cv.set(wx, wy, kuro[2] if variant == "a" else out_n)
    for wx in range(50, 55):
        y_top = 5 + (wx - 50) + 1
        y_bot = min(14, 10 + (wx - 49))
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[0])

    if variant == "a":
        # Shattered dark front windshield: dark zombie-impact hole + radial pale spiderweb cracks!
        cv.rect(51, 8, 52, 11, ink[0])
        cv.set(50, 7, glass[6])
        cv.set(50, 8, glass[4])
        cv.set(51, 7, cw[4])
        cv.set(53, 9, glass[6])
        cv.set(53, 11, glass[5])
        cv.set(52, 12, cw[4])
        cv.vline(54, 10, 13, kuro[1])         # scorched wiper blade & cowl
    else:
        # Armored horizontal welded steel windshield visor slats clipped to steep windshield slope!
        for sy in (7, 9, 11, 13):
            x_s = max(50, 50 + (sy - 7) // 2)
            x_e = min(54, 50 + (sy - 5))
            cv.hline(x_s, x_e, sy, steel[5])
            cv.set(x_e, sy, steel[2])
            if sy + 1 <= 13:
                x_e2 = min(54, 50 + (sy + 1 - 5))
                cv.hline(x_s, x_e2, sy + 1, ink[0])
                cv.set(x_e2, sy + 1, kuro[2])

    # Long Flat Horizontal 3/4 Hood Top Plane (x=54..70, y=10..15) — strictly 0-degree horizontal!
    cv.hline(55, 67, 10, kuro[2] if variant == "a" else out_n)
    cv.set(68, 11, kuro[1] if variant == "a" else out_n)
    cv.hline(55, 67, 11, top_spec)
    cv.set(69, 12, kuro[1] if variant == "a" else out_n)
    cv.hline(55, 68, 12, top_bright)
    cv.set(70, 13, kuro[1] if variant == "a" else out_n)
    cv.hline(55, 69, 13, top_mid)
    cv.set(70, 14, kuro[1] if variant == "a" else out_n)
    cv.hline(55, 69, 14, top_shade)
    cv.set(70, 15, kuro[1] if variant == "a" else out_n)
    cv.hline(54, 69, 15, top_spec)

    if variant == "a":
        # Burned engine char patch & buckled front-right hood corner (x=61..70, y=10..15)!
        cv.hline(59, 67, 11, cha[5])
        cv.hline(62, 67, 11, kuro[2])
        cv.hline(60, 68, 12, cha[3])          # blistered rust border around engine burn
        cv.hline(63, 68, 12, kuro[1])         # deep black-grey soot char
        cv.hline(58, 63, 13, aka[3])          # oxidized orange-brown heat scorch
        cv.hline(64, 69, 13, kuro[0])         # charred hood core
        cv.hline(61, 65, 14, cha[2])
        # Buckled front-right hood corner lifted 1px exposing dark engine bay gap (x=65..69, y=14..15)!
        cv.hline(65, 69, 13, cha[5])          # bent-up crumpled hood lip highlight
        cv.set(67, 12, cha[6])                # sharp crease kink on buckled hood
        cv.hline(65, 69, 14, ink[0])          # dark exposed engine bay gap under buckled hood!
        cv.hline(64, 69, 15, kuro[2])         # charred front fender crest below gap
    else:
        # Variant 'b': 3 heavy welded transverse steel hood armor slats across flat 3/4 hood!
        for sx in (57, 61, 65):
            cv.vline(sx, 11, 14, steel[6])    # sunlit leading bevel of welded steel hood slat
            cv.vline(sx + 1, 11, 14, steel[4])
            cv.vline(sx + 2, 11, 14, kuro[2]) # weld shadow edge
            cv.set(sx + 1, 11, white[5])      # top bolt rivet glint
            cv.set(sx + 1, 14, kuro[1])       # bottom bolt rivet
        # Longitudinal center armor spine bar tying slats together
        cv.hline(56, 68, 12, steel[5])

    # 5. Side Greenhouse Windows (x=20..53, y=11..14) — Shattered ('a') or Barred ('b')
    for wy in range(11, 15):
        x_left = 22 - (wy - 11)
        x_right = 49 + (wy - 11)
        cv.hline(x_left, x_right, wy, glass[0])

    # Continuous C-pillar (left) & A-pillar (right)
    for step in range(5):
        cx_p = 22 - step
        cy_p = 10 + step
        cv.set(cx_p, cy_p, top_spec)
        if step < 4:
            cv.set(cx_p + 1, cy_p, top_mid)
        ax_p = 49 + step
        ay_p = 10 + step
        p_col = (kuro[3] if step >= 2 else cha[5]) if variant == "a" else top_spec
        cv.set(ax_p, ay_p, p_col)
        if step < 4:
            cv.set(ax_p + 1, ay_p + 1, p_col)

    # Upper window channel & upright B-pillar (x=36..37) + rear quarter post (x=25)
    cv.hline(23, 48, 11, kuro[1])
    cv.vline(25, 11, 14, kuro[1])
    cv.vline(36, 11, 14, kuro[1])
    cv.vline(37, 11, 14, kuro[2] if variant == "a" else steel[3])

    if variant == "a":
        # Rear passenger window smashed out: dark jagged cavity + sharp pale broken glass teeth!
        cv.rect(28, 12, 33, 14, ink[0])
        cv.set(27, 12, glass[5])
        cv.set(30, 12, glass[6])              # jagged upper glass tooth hanging down
        cv.set(34, 12, glass[4])
        cv.set(27, 14, glass[4])
        cv.set(32, 14, glass[5])              # jagged lower shard sticking up
        cv.set(34, 13, glass[5])
        # Front driver window spiderweb cracks + soot stain
        cv.rect(40, 12, 46, 14, glass[1])
        cv.rect(42, 12, 44, 13, ink[0])       # punched-out hole
        cv.set(41, 12, glass[6])
        cv.set(41, 13, glass[4])
        cv.set(45, 12, cw[4])
        cv.set(45, 14, glass[5])
        cv.set(47, 13, glass[4])
    else:
        # Variant 'b': Welded vertical iron rebar & horizontal steel bar barricading side windows!
        cv.hline(23, 35, 13, steel[3])
        cv.hline(38, 50, 13, steel[3])
        for bx in (24, 27, 30, 33, 39, 42, 45, 48):
            cv.vline(bx, 11, 14, steel[5])
            cv.set(bx, 11, white[5])          # weld tack highlight

    # Strictly 0-degree horizontal window beltline (y=15, x=19..53)
    cv.hline(19, 53, 15, soil[2] if variant == "a" else steel[4])
    if variant == "a":
        cv.hline(24, 38, 15, steel[4])        # surviving chrome belt molding segment
        # Broken dangling driver side mirror hanging down door at (x=50..51, y=15..17)
        cv.set(50, 15, kuro[1])
        cv.set(50, 16, kuro[2])
        cv.set(51, 17, glass[5])
    else:
        # Armored steel side mirror guard (x=50..51, y=13..15)
        cv.rect(50, 13, 51, 15, steel[4])
        cv.set(50, 13, white[5])

    # 6. Side Body, Peeling Paint / Armor Plates, Vertical Front Face & Bumpers (y=16..22)
    cv.hline(10, 69, 16, side_up)
    cv.hline(10, 69, 17, side_mid)
    cv.hline(10, 69, 18, side_mid)
    cv.hline(10, 69, 19, side_low)
    cv.hline(10, 69, 20, side_low)
    cv.hline(10, 69, 21, side_low)
    # Strictly 0-degree horizontal bottom sill (y=22)
    cv.hline(10, 69, 22, out_low)

    # Vertical door shutlines (rear door x=25, B-pillar x=37, front fender x=53)
    for dx_s in (25, 37, 53):
        cv.vline(dx_s, 16, 21, shut_col)

    if variant == "a":
        # Faded Korean taxi blue-teal / dark side waist band (y=18) interrupted by rust & fire char!
        cv.hline(12, 49, 18, teal[2])
        cv.hline(27, 35, 18, teal[3])
        cv.hline(14, 18, 18, cha[3])          # peeled rust interrupting stripe
        # Peeling pale-yellow sun-bleached patches & dark rust/blood corrosion on doors
        cv.hline(27, 33, 16, cha[7])
        cv.hline(39, 45, 16, aka[6])
        cv.rect(29, 19, 34, 20, cha[3])       # rusted lower rear door patch
        cv.set(31, 20, aka[2])
        cv.rect(42, 20, 48, 21, soil[1])      # road grime & rust along rocker
        cv.hline(38, 40, 19, maple[2])        # dried dark zombie blood smear below driver handle!
        cv.set(39, 20, maple[1])
        # Scorched black soot & blistered metal wrapping down front fender (x=51..69, y=16..21)
        cv.rect(52, 16, 56, 19, soil[1])
        cv.rect(62, 16, 68, 19, kuro[1])
        cv.hline(59, 64, 17, cha[3])
        cv.hline(60, 66, 18, kuro[2])
        cv.hline(54, 66, 20, soil[1])

        # Door handles (rear x=27..28, front x=39..40)
        cv.hline(27, 28, 17, steel[4])
        cv.hline(39, 40, 17, kuro[2])

        # Left-Edge Cracked Rear Taillights & Scuffed Rear Bumper (x=8..13, y=16..22)
        cv.vline(9, 16, 18, out_n)
        cv.hline(9, 11, 16, aka[4])
        cv.set(10, 17, maple[4])              # cracked crimson lens
        cv.set(9, 17, ink[0])                 # broken lens cavity
        cv.hline(9, 11, 18, steel[3])
        cv.hline(8, 13, 19, steel[3])
        cv.rect(8, 20, 13, 21, kuro[2])
        cv.hline(9, 13, 22, kuro[0])

        # Right-Edge Vertical Front Face: Smashed Dark Headlamp, Grille & Sagging Bumper (x=67..71)
        cv.set(67, 16, aka[5])                # cracked amber corner blinker
        cv.set(68, 16, kuro[1])
        cv.rect(69, 16, 70, 17, ink[0])       # smashed-out dark right headlamp socket!
        cv.set(69, 17, glass[4])              # broken glass shard in socket
        cv.vline(71, 16, 18, steel[2])        # bent dark radiator grille slats
        cv.set(70, 18, steel[3])
        # Bent sagging front bumper (x=67..71, y=19..23 — front tip droops 1px at x=69..71!)
        cv.hline(67, 69, 19, steel[3])
        cv.hline(70, 71, 19, kuro[1])         # dark recessed gap above sagging bumper tip (no pinhole!)
        cv.hline(70, 71, 20, steel[4])        # drooping chrome bumper tip
        cv.rect(67, 20, 69, 21, kuro[2])
        cv.rect(69, 21, 71, 22, kuro[1])
        cv.hline(69, 71, 23, kuro[0])         # 1px sag overhang above contact shadow
        cv.set(71, 21, yellow[3])             # bent dirty Korean taxi yellow license plate!
    else:
        # Variant 'b': Welded scrap-steel door armor plates + rivets + blood splatter on ram
        # Bolted steel armor panel across rear & front doors (x=26..51, y=17..20)
        cv.rect(26, 17, 35, 20, steel[3])
        cv.hline(26, 35, 17, steel[5])
        cv.rect(38, 17, 51, 20, steel[3])
        cv.hline(38, 51, 17, steel[5])
        for rx in (27, 34, 39, 45, 50):
            cv.set(rx, 18, white[5])
            cv.set(rx, 20, kuro[1])
        # Diagonal yellow/black survivor hazard stencil on rear quarter (x=13..18, y=17..18)
        for hx in range(13, 19):
            cv.set(hx, 17, cha[7] if hx % 2 == 0 else kuro[1])
            cv.set(hx, 18, kuro[1] if hx % 2 == 0 else cha[6])

        # Rear bumper & caged taillights (x=8..13, y=16..22)
        cv.hline(9, 11, 16, maple[4])
        cv.hline(9, 11, 17, kuro[1])          # horizontal steel cage bar across taillight
        cv.hline(9, 11, 18, maple[3])
        cv.rect(8, 19, 13, 22, steel[2])
        cv.hline(8, 13, 19, steel[4])

        # Right-Edge Vertical Front Face + Heavy Welded Steel Bull-Bar Ram Bumper (x=68..73, y=15..22)
        cv.rect(68, 16, 70, 18, kuro[1])
        cv.set(69, 16, yellow[5])             # caged halogen headlamp glint
        cv.set(69, 17, steel[4])              # mesh bar over headlamp
        # Protruding heavy vertical steel push-bar & spiked ram bumper (x=70..73, y=15..22)
        cv.vline(71, 15, 22, steel[5])        # heavy upright steel push post
        cv.vline(72, 16, 22, steel[3])
        cv.hline(68, 72, 19, steel[5])        # upper steel ram crossbeam
        cv.hline(68, 73, 20, steel[4])        # forward ram wedge nose
        cv.hline(68, 73, 21, kuro[2])
        cv.hline(68, 72, 22, kuro[1])
        cv.set(73, 18, steel[6])              # upper ram tooth
        cv.set(73, 20, maple[3])              # dried blood stain on ram tip!
        cv.set(72, 21, maple[2])

    # 7. Two Deflated/Dusty ('a') or Armored ('b') 9x9 Tires on Horizontal Axle (cx=21 & cx=58, cy=22)
    _draw_sedan_apocalypse_wheel(
        cv,
        21,
        22,
        R,
        flare_top=side_up,
        flare_lip=shut_col,
        deflated=(variant == "a"),
    )
    _draw_sedan_apocalypse_wheel(
        cv,
        58,
        22,
        R,
        flare_top=kuro[2] if variant == "a" else side_up,
        flare_lip=kuro[1] if variant == "a" else shut_col,
        deflated=(variant == "a"),
    )

    return cv.im


# =============================================================================
# 2. MILITARY BIOHAZARD DECON TRUCK / ABANDONED CITY AMBULANCE (96x48, 6x3 tiles)
# =============================================================================


def _draw_heavy_truck_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Dark grounded contact shadow (y=41..46, x=4..92) using ink[0] (#0f1723) core."""
    ink = R["ink"]
    asphalt = R["asphalt"]
    cv.hline(7, 89, 41, asphalt[0])
    cv.hline(5, 91, 42, ink[0])
    cv.hline(4, 92, 43, ink[0])
    cv.hline(4, 92, 44, ink[0])
    cv.set(4, 44, ink[1])
    cv.set(92, 44, ink[1])
    cv.hline(6, 90, 45, ink[1])
    cv.set(6, 45, asphalt[0])
    cv.set(90, 45, asphalt[0])
    cv.hline(10, 86, 46, asphalt[1])


def _draw_heavy_truck_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    military: bool = True,
) -> None:
    """Crisp 13x13 heavy military off-road tire ('a') or 11x11 ambulance commercial tire ('b') at cy=38."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    soil = R["soil"]
    midori = R["midori"]
    white = R["white"]

    if military:
        # Trapezoidal armored military wheel-arch void (y=31..39)
        arch_half = {-7: 4, -6: 5, -5: 6, -4: 7, -3: 7, -2: 7, -1: 7, 0: 7, 1: 7}
        for dy, hw in arch_half.items():
            cv.hline(cx - hw, cx + hw, cy + dy, ink[0])

        # Heavy 13x13 knobby military tire (spans cy-6..cy+6 = 32..44)
        tire_half = {
            -6: 2,
            -5: 4,
            -4: 5,
            -3: 6,
            -2: 6,
            -1: 6,
            0: 6,
            1: 6,
            2: 6,
            3: 6,
            4: 5,
            5: 4,
            6: 2,
        }
        for dy, hw in tire_half.items():
            for dx in range(-hw, hw + 1):
                is_outer = abs(dx) == hw or abs(dy) == 6 or (abs(dy) == 5 and abs(dx) == 4)
                if is_outer:
                    # Knobby alternating tread lugs around perimeter!
                    if (dx + dy) % 2 == 0 and dy <= 2:
                        c = asphalt[2] if dy <= -2 else kuro[2]
                    else:
                        c = ink[0] if dy >= 4 else kuro[0]
                else:
                    if dy <= -3 and dx <= 2:
                        c = asphalt[3]  # NW lit heavy rubber tread shoulder
                    elif abs(dx) >= 4 and (dx + dy) % 3 == 0:
                        c = soil[2]     # dry quarantine mud/dust on tire lugs
                    elif dy >= 3 or dx >= 4:
                        c = kuro[0]
                    else:
                        c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

        # Heavy 7x7 military olive-steel planetary wheel hub with 6 lug bolts
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 10:
                    cv.set(cx + dx, cy + dy, midori[2] if (abs(dx) + abs(dy) >= 3) else steel[2])
        for lx, ly in [(-2, -1), (0, -2), (2, -1), (-2, 1), (0, 2), (2, 1)]:
            cv.set(cx + lx, cy + ly, steel[5] if ly <= 0 else steel[3])
        # Protruding planetary axle hub dome in center
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, kuro[1])
        cv.set(cx - 1, cy - 1, steel[4])
        cv.set(cx, cy, midori[4])
    else:
        # Commercial 11x11 city ambulance wheel (spans cy-5..cy+5 = 33..43)
        arch_half = {-6: 3, -5: 4, -4: 5, -3: 6, -2: 6, -1: 6, 0: 6, 1: 6}
        for dy, hw in arch_half.items():
            cv.hline(cx - hw, cx + hw, cy + dy, ink[0])

        tire_half = {-5: 2, -4: 3, -3: 4, -2: 5, -1: 5, 0: 5, 1: 5, 2: 5, 3: 4, 4: 3, 5: 2}
        for dy, hw in tire_half.items():
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw or abs(dy) == 5:
                    c = kuro[0] if dy >= 2 else asphalt[1]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[3]
                elif dy == 4 and abs(dx) <= 2:
                    c = soil[2]  # road dust along lower sidewall
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

        # Commercial silver/white stamped ambulance steel wheel hub
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    cv.set(cx + dx, cy + dy, steel[4])
        for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1)]:
            cv.set(cx + sx, cy + sy, white[5])
        for sx, sy in [(1, 1), (2, 0), (0, 2)]:
            cv.set(cx + sx, cy + sy, steel[2])
        cv.set(cx, cy, kuro[1])


def _draw_biohazard_placard(cv: Canvas, x0: int, y0: int, R: dict[str, list[RGBA]]) -> None:
    """Draw crisp 15x11 high-contrast biohazard quarantine placard at (x0..x0+14, y0..y0+10)."""
    kuro = R["kuro"]
    cha = R["cha"]
    yellow = R["yellow"]

    # Dark steel placard backing (15x11: x0..x0+14, y0..y0+10) with bright yellow-amber frame
    cv.rect(x0, y0, x0 + 14, y0 + 10, kuro[1])
    cv.hline(x0 + 1, x0 + 13, y0, cha[6])
    cv.hline(x0 + 1, x0 + 13, y0 + 10, cha[5])
    cv.vline(x0, y0 + 1, y0 + 9, cha[6])
    cv.vline(x0 + 14, y0 + 1, y0 + 9, cha[5])

    # Crisp pixel-authored 3-ring Biohazard Trefoil (☣) centered at (cx=x0+7, cy=y0+5)
    cx, cy = x0 + 7, y0 + 5
    hi = yellow[5]   # bright pale-yellow highlight (#eeebd4)
    am = cha[7]      # vivid hazard amber-yellow (#e8c890)
    md = cha[6]      # warm gold-amber (#d0a068)

    # Top biohazard crescent lobe (y = cy-3..cy-1)
    cv.hline(cx - 1, cx + 1, cy - 3, hi)
    cv.set(cx, cy - 3, kuro[1])               # characteristic top horn notch!
    cv.hline(cx - 2, cx + 2, cy - 2, am)
    cv.set(cx, cy - 2, kuro[1])               # inner crescent cutout
    cv.set(cx - 1, cy - 1, hi)
    cv.set(cx + 1, cy - 1, hi)

    # Bottom-left crescent lobe (cx-4..cx-1, cy..cy+3)
    cv.set(cx - 3, cy, am)
    cv.set(cx - 2, cy, hi)
    cv.set(cx - 4, cy + 1, am)
    cv.set(cx - 1, cy + 1, md)
    cv.set(cx - 4, cy + 2, kuro[1])           # outer horn gap
    cv.set(cx - 3, cy + 2, am)
    cv.set(cx - 2, cy + 2, kuro[1])           # inner hole
    cv.set(cx - 1, cy + 2, am)
    cv.hline(cx - 3, cx - 1, cy + 3, md)

    # Bottom-right crescent lobe (cx+1..cx+4, cy..cy+3)
    cv.set(cx + 2, cy, hi)
    cv.set(cx + 3, cy, am)
    cv.set(cx + 1, cy + 1, md)
    cv.set(cx + 4, cy + 1, am)
    cv.set(cx + 1, cy + 2, am)
    cv.set(cx + 2, cy + 2, kuro[1])           # inner hole
    cv.set(cx + 3, cy + 2, am)
    cv.set(cx + 4, cy + 2, kuro[1])           # outer horn gap
    cv.hline(cx + 1, cx + 3, cy + 3, md)

    # Central biohazard void & inner ring connector bridge
    cv.set(cx, cy, kuro[0])
    cv.set(cx, cy + 1, hi)


def _draw_red_cross_emblem(cv: Canvas, cx: int, cy: int, R: dict[str, list[RGBA]]) -> None:
    """Draw crisp 9x9 Korean 119 ambulance Red Cross emblem with white border at (cx, cy)."""
    white = R["white"]
    maple = R["maple"]
    red = R["red"]

    # Crisp white cross halo border
    cv.rect(cx - 2, cy - 4, cx + 2, cy + 4, white[6])
    cv.rect(cx - 4, cy - 2, cx + 4, cy + 2, white[6])
    # Bold crimson Red Cross core (3px arm thickness)
    cv.rect(cx - 1, cy - 3, cx + 1, cy + 3, maple[4])
    cv.rect(cx - 3, cy - 1, cx + 3, cy + 1, maple[4])
    # Top-left NW specular bevel on cross arms
    cv.hline(cx - 1, cx + 1, cy - 3, red[4])
    cv.hline(cx - 3, cx - 2, cy - 1, red[4])
    cv.hline(cx - 3, cx + 3, cy + 1, maple[3])
    cv.hline(cx - 1, cx + 1, cy + 3, maple[2])


def draw_oz_decon_truck(variant: str = "a") -> Image.Image:
    """Draw 96x48 (6x3 tiles) Military Biohazard Decon Truck / City Ambulance facing right.

    Variants:
      - 'a': Military quarantine biohazard decon truck with flat olive-steel rear
             containment box (x=4..60, flat top roof deck y=4..13 with roof vents &
             yellow/black hazard trim, biohazard emblem on side), armored cab (x=62..90)
             with flat roof, yellow beacon light, barred windshield & heavy bumper,
             2 heavy military tires on horizontal axle, dark ground shadow.
      - 'b': Abandoned Korean 119 city box ambulance with grimy clinical white patient
             module (x=4..60, flat roof deck y=4..13 with roof red cross & HVAC),
             red cross & crimson emergency band on side, dark blood/soot smears,
             cab (x=62..90) with broken red/blue strobe lightbar & cracked windshield.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported decon_truck variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(96, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    midori = R["midori"]
    moss = R["moss"]
    cha = R["cha"]
    aka = R["aka"]
    yellow = R["yellow"]
    maple = R["maple"]
    red = R["red"]
    blue = R["blue"]
    green = R["green"]
    soil = R["soil"]
    concrete = R["concrete"]

    is_decon = variant == "a"

    # 1. Dark Grounded Contact Shadow (y=41..46, x=4..92, ink[0] core)
    _draw_heavy_truck_shadow(cv, R)

    # 2. Rear Containment / Medical Box (x=4..60)
    # 2a. Clearly Visible Flat Horizontal Top Roof Deck (y=4..13, x=4..60 -> 10px = 28.6% body height!)
    if is_decon:
        r_out = midori[1]
        r_spec = midori[6]
        r_hi = midori[5]
        r_mid = midori[4]
        r_rib = moss[3]
        r_sh = midori[2]
    else:
        r_out = concrete[1]
        r_spec = white[6]
        r_hi = white[5]
        r_mid = cw[4]
        r_rib = cw[2]
        r_sh = concrete[2]

    # Strictly 0-degree horizontal north roof outline (y=4)
    cv.hline(5, 59, 4, r_out)
    for y in range(5, 13):
        if y == 5:
            row_c = r_spec
        elif y in (6, 8, 10):
            row_c = r_hi if y == 6 else r_mid
        elif y in (7, 9, 11):
            row_c = r_rib
        else:
            row_c = r_spec  # bright sunlit south roof crown above hazard trim
        cv.hline(5, 59, y, row_c)
        cv.set(4, y, r_out)
        cv.set(60, y, r_out)

    # Transverse structural roof panel seams breaking up horizontal runs
    for sx in (15, 27, 39, 51):
        cv.vline(sx, 5, 12, r_rib if is_decon else cw[3])

    if is_decon:
        # Strictly 0-degree horizontal south roof deck edge (y=13..14) with Yellow/Black Hazard Trim!
        for hx in range(4, 61):
            is_yel = ((hx // 2) % 2 == 0)
            cv.set(hx, 13, cha[7] if is_yel else kuro[1])
            cv.set(hx, 14, kuro[1] if ((hx + 1) // 2) % 2 == 0 else yellow[4])
        cv.set(4, 13, r_out)
        cv.set(60, 13, r_out)

        # 2 Sculpted 3D Rooftop NBC HEPA Filtration & Decon Exhaust Vents on Roof Deck (y=5..11)
        # Left NBC dual-fan air scrubber unit (x=9..23, y=6..11)
        cv.hline(10, 24, 12, r_sh)
        cv.vline(24, 7, 12, r_sh)
        cv.rect(9, 6, 23, 11, moss[4])
        cv.hline(9, 23, 6, midori[6])
        cv.hline(9, 23, 11, midori[2])
        for fx in (11, 18):
            cv.rect(fx, 7, fx + 3, 9, kuro[1])
            cv.hline(fx, fx + 3, 8, steel[3])
            cv.set(fx, 7, steel[5])

        # Right square decon chemical exhaust hatch + yellow hazard stencil (x=36..47, y=6..11)
        cv.hline(37, 48, 12, r_sh)
        cv.vline(48, 7, 12, r_sh)
        cv.rect(36, 6, 47, 11, steel[3])
        cv.hline(36, 47, 6, steel[5])
        cv.hline(36, 47, 11, kuro[2])
        cv.rect(38, 7, 45, 9, kuro[1])
        cv.hline(39, 44, 8, steel[4])
        cv.set(53, 8, cha[7])                 # small roof antenna/sensor beacon dot
        cv.set(53, 9, kuro[1])
    else:
        # Variant 'b': Ambulance flat white roof south eave (y=13..14) + HVAC pod + Roof Red Cross + grime!
        cv.hline(4, 60, 13, white[6])
        cv.hline(4, 60, 14, cw[3])
        cv.set(4, 13, r_out)
        cv.set(60, 13, r_out)
        # Soot/ash stains streaked across abandoned ambulance roof
        cv.hline(44, 57, 6, soil[3])
        cv.hline(47, 58, 7, concrete[2])
        cv.hline(10, 18, 10, concrete[3])
        # Rooftop medical HVAC condenser pod (x=10..24, y=6..11)
        cv.hline(11, 25, 12, cw[1])
        cv.rect(10, 6, 24, 11, cw[5])
        cv.hline(10, 24, 6, white[6])
        cv.hline(10, 24, 11, cw[2])
        for fx in (12, 19):
            cv.rect(fx, 7, fx + 3, 9, kuro[1])
            cv.set(fx, 7, steel[4])
        # Rooftop air-recognition Red Cross painted on flat top deck (x=32..38, y=6..11)
        cv.rect(34, 6, 36, 10, maple[4])
        cv.rect(32, 7, 38, 9, maple[4])
        # Rear roof amber/red warning corner pods
        cv.rect(5, 5, 7, 6, maple[4])
        cv.rect(5, 11, 7, 12, maple[4])

    # 2b. Vertical Side Wall of Rear Box (x=4..60, y=15..36) — 100% 0-degree horizontal edges!
    if is_decon:
        # Upper olive-drab reinforced canvas/steel containment wall (y=15..29) + lower steel skirt (y=33..36)
        for wy in range(15, 36):
            if wy == 15:
                c = midori[2]                 # recessed shadow under upper hazard eave
            elif wy <= 20:
                c = moss[3] if wy % 2 == 0 else midori[4]
            elif wy <= 29:
                c = midori[3] if wy % 3 != 0 else moss[2]
            else:
                c = midori[2]
            cv.hline(5, 59, wy, c)

        # Box left/right vertical structural corner posts & rivets
        cv.vline(4, 14, 36, midori[1])
        cv.vline(5, 15, 35, midori[5])
        cv.vline(60, 14, 36, midori[1])
        cv.vline(59, 15, 35, midori[2])

        # Vertical structural steel ribs & canvas tie-down seams along containment box
        for rx in (14, 36, 46):
            cv.vline(rx, 15, 29, midori[2])
            cv.vline(rx + 1, 15, 29, midori[5])

        # Rear double-door heavy latch bar & step handles on left edge (x=6..12, y=17..28)
        cv.rect(7, 17, 12, 28, moss[2])
        cv.hline(7, 12, 17, steel[4])
        cv.vline(9, 18, 27, steel[4])         # vertical cam-lock containment bar
        cv.set(9, 22, white[5])

        # Iconic Biohazard Quarantine Placard (☣) mounted prominently on side wall (x=18..32, y=17..27)
        _draw_biohazard_placard(cv, 18, 17, R)

        # Decon Shower Manifold, Pressure Gauges & Coiled Hose Locker on front-right of box (x=48..57, y=17..28)
        cv.rect(48, 17, 57, 28, kuro[1])
        cv.hline(48, 57, 17, steel[4])
        cv.vline(48, 18, 28, steel[3])
        # Pressure gauges & valves inside decon locker
        cv.rect(49, 19, 51, 20, white[5])
        cv.set(50, 19, maple[4])              # red danger needle on pressure gauge
        cv.set(53, 19, cha[7])                # brass decon valve wheel
        cv.set(55, 19, green[4] if "green" in R else midori[6])
        # Coiled yellow decon spray hose hung on steel bracket (x=50..55, y=22..27)
        cv.rect(50, 22, 55, 27, cha[6])
        cv.hline(51, 54, 22, cha[7])
        cv.rect(52, 24, 53, 25, kuro[1])      # center hole of hose coil
        cv.set(56, 25, steel[5])              # stainless spray nozzle

        # Bold Continuous Horizontal Yellow/Black Diagonal Hazard Warning Stripe (y=30..32, x=5..59)
        cv.hline(5, 59, 29, kuro[1])
        for hx in range(5, 60):
            for dy in range(2):
                stripe_on = (((hx + dy) // 2) % 2 == 0)
                cv.set(hx, 30 + dy, cha[7] if stripe_on else kuro[1])
        cv.hline(5, 59, 32, kuro[1])

        # Lower olive steel skirt & strictly 0-degree horizontal bottom box sill (y=33..36)
        cv.hline(5, 59, 33, midori[4])
        cv.hline(5, 59, 34, midori[2])
        cv.hline(5, 59, 35, moss[1])
        cv.hline(4, 60, 36, midori[0])        # strictly 0-degree horizontal bottom sill!
    else:
        # Variant 'b': Abandoned Korean 119 City Box Ambulance side body (x=4..60, y=15..36)
        for wy in range(15, 36):
            if wy <= 20:
                c = white[5] if wy <= 17 else cw[4]
            elif wy <= 25:
                c = cw[4]
            elif wy in (26, 27, 28):
                # Bold horizontal crimson-red 119 emergency ambulance stripe!
                c = red[4] if wy == 26 else (maple[4] if wy == 27 else maple[3])
            elif wy <= 33:
                c = cw[3] if wy <= 31 else concrete[3]
            else:
                c = concrete[2]
            cv.hline(5, 59, wy, c)

        cv.vline(4, 14, 36, concrete[1])
        cv.vline(5, 15, 35, white[6])
        cv.vline(60, 14, 36, concrete[1])
        cv.hline(4, 60, 36, kuro[1])          # strictly 0-degree horizontal bottom sill!

        # Crisp 9x9 Red Cross Emblem on upper-left patient module (cx=14, cy=20)
        _draw_red_cross_emblem(cv, 14, 20, R)

        # Frosted/shattered dark ambulance patient-bay window (x=24..38, y=17..23)
        cv.rect(24, 17, 38, 23, kuro[1])
        cv.rect(25, 18, 37, 22, glass[1])
        cv.hline(25, 37, 21, cw[5])           # classic lower frosted privacy band on ambulance glass!
        # Smashed zombie handprint/breach hole in ambulance side window!
        cv.rect(30, 18, 33, 21, ink[0])
        cv.set(29, 18, glass[6])
        cv.set(34, 19, glass[5])
        cv.set(31, 22, maple[3])              # blood drip on broken frosted sill
        cv.set(31, 23, maple[2])

        # Side sliding/hinged medical entry door (x=42..53, y=16..34) with small window & dark blood smears!
        cv.vline(42, 16, 34, concrete[2])
        cv.vline(53, 16, 34, concrete[2])
        cv.rect(44, 18, 51, 22, glass[0])
        cv.set(45, 19, glass[5])
        cv.set(51, 25, kuro[1])               # door paddle latch
        # Dark dried blood & grime splatters around ambulance side door & lower skirt
        cv.rect(43, 29, 47, 32, maple[2])
        cv.set(45, 33, maple[1])
        cv.set(48, 30, maple[3])
        cv.rect(16, 31, 22, 34, soil[2])      # mud/soot splash behind rear tire

    # 2c. Underbody Heavy Ladder Frame, Chemical/Oxygen Tank & Tail Lamps (y=37..40)
    # Recessed rear combination tail/brake lamps under left corner (x=4..8, y=37..39)
    cv.rect(4, 37, 8, 39, kuro[1])
    cv.set(5, 37, maple[4])
    cv.set(6, 37, cha[6])
    cv.set(5, 38, red[4])
    # Rear rubber mudflap behind rear wheel (x=12..13, y=37..41)
    cv.rect(12, 37, 13, 41, kuro[1])

    # Exposed horizontal heavy steel chassis frame & mid-ship decon tank / battery box (x=31..59, y=37..40)
    cv.hline(29, 63, 37, kuro[1])
    cv.hline(29, 63, 38, steel[1])
    if is_decon:
        # Cylindrical pressurized stainless decon solution tank + yellow bio-hazard band (x=34..53, y=37..40)
        cv.rect(34, 37, 53, 40, steel[2])
        cv.hline(35, 52, 37, steel[5])
        cv.hline(35, 52, 38, steel[4])
        cv.hline(35, 52, 40, kuro[1])
        for strap_x in (38, 49):
            cv.vline(strap_x, 37, 40, kuro[1])
        cv.vline(43, 37, 39, cha[7])          # yellow chemical hazard band on tank
        cv.vline(44, 37, 39, cha[6])
    else:
        # Ambulance underbody oxygen/equipment locker box (x=35..53, y=37..40)
        cv.rect(35, 37, 53, 40, concrete[2])
        cv.hline(36, 52, 37, cw[4])
        cv.hline(36, 52, 40, kuro[1])
        cv.set(40, 38, steel[5])
        cv.set(48, 38, steel[5])

    # 2d. Structural 2px Separation & Vertical Exhaust / NBC Snorkel Stack between Box & Cab (x=60..61)
    if is_decon:
        cv.vline(61, 6, 36, kuro[1])          # dark gap + heavy snorkel pipe mount
        cv.vline(60, 6, 35, steel[3])         # vertical NBC intake/exhaust stack pipe
        cv.hline(59, 61, 5, kuro[2])          # mushroom rain cap atop snorkel stack!
        cv.vline(60, 10, 28, steel[4])        # perforated heat shield on stack
        for py in range(11, 28, 3):
            cv.set(60, py, kuro[1])
    else:
        cv.vline(61, 10, 36, ink[0])          # crisp 1px dark module-to-cab gap

    # 3. Armored Military Cab / Ambulance Cab on Right (x=62..91)
    # 3a. Clearly Visible Flat Horizontal Cab Roof (x=62..82, y=9..15 -> 7px flat 3/4 cab roof!)
    cab_out = midori[1] if is_decon else concrete[1]
    cab_spec = midori[6] if is_decon else white[6]
    cab_hi = midori[5] if is_decon else white[5]
    cab_mid = midori[4] if is_decon else cw[4]
    cab_rib = moss[3] if is_decon else cw[2]

    cv.hline(63, 81, 9, cab_out)              # strictly 0-degree horizontal north cab roof edge!
    for cy_r in range(10, 16):
        c = cab_spec if cy_r in (10, 15) else (cab_hi if cy_r == 11 else (cab_rib if cy_r == 13 else cab_mid))
        cv.hline(62, 82, cy_r, c)
        cv.set(62, cy_r, cab_out)
        cv.set(82, cy_r, cab_out)

    if is_decon:
        # Armored circular commander/vent roof hatch (x=65..69, y=11..13) + Glowing Yellow Rotary Beacon!
        cv.rect(65, 11, 69, 13, moss[4])
        cv.hline(65, 69, 11, midori[6])
        # Bright Yellow Quarantine Rotary Beacon Light on Cab Roof (x=73..77, y=6..11)
        cv.hline(74, 76, 6, cha[4])           # crisp dark-amber top dome bezel
        cv.set(73, 7, cha[4])
        cv.set(77, 7, cha[4])
        cv.hline(74, 76, 7, yellow[5])        # bright yellow beacon crown
        cv.set(75, 7, white[6])               # intense rotary strobe hotspot!
        cv.set(73, 8, cha[5])
        cv.hline(74, 76, 8, cha[7])           # rich amber-yellow lens body
        cv.set(74, 8, aka[7])
        cv.set(77, 8, cha[5])
        cv.hline(73, 77, 9, cha[4])
        cv.hline(73, 77, 10, kuro[1])         # black armored beacon guard base
        cv.hline(73, 77, 11, midori[2])       # 1px contact shadow on flat cab roof
    else:
        # Variant 'b': Broken Red/Blue Ambulance Emergency Strobe Lightbar (x=71..80, y=6..11)
        # Rear-left red strobe module cracked; front-right blue/clear dome smashed open!
        cv.hline(72, 75, 6, maple[2])
        cv.rect(71, 7, 75, 9, maple[4])       # red emergency strobe half
        cv.set(72, 7, red[5])
        cv.set(75, 7, ink[0])                 # jagged crack splitting center speaker!
        cv.set(76, 8, steel[4])               # exposed siren speaker grille
        cv.set(77, 8, ink[0])                 # smashed-off right strobe dome cavity!
        cv.hline(78, 79, 8, blue[4])          # surviving broken blue polycarbonate shard
        cv.set(79, 7, blue[2])                # framed upper edge of broken blue strobe shard
        cv.set(78, 7, glass[6])               # sharp broken strobe shard glint
        cv.hline(71, 79, 10, kuro[1])         # lightbar mounting bar on roof
        cv.hline(72, 79, 11, cw[2])

    # 3b. Steep Barred/Cracked 3/4 Front Windshield (x=82..86, y=10..22) & Side Cab Window (x=65..80, y=16..22)
    # Side cab door frame & window (x=64..81, y=16..22)
    cv.vline(62, 16, 36, cab_out)
    cv.vline(63, 16, 35, cab_hi)
    for wy in range(16, 23):
        max_wx = 80 + (wy - 16) // 2
        cv.hline(65, max_wx, wy, glass[0] if is_decon else glass[1])
    cv.hline(65, 80, 16, kuro[1])
    cv.vline(65, 16, 22, kuro[1])

    if is_decon:
        # Welded vertical steel riot bars & horizontal cross-brace over side cab window!
        cv.hline(66, 81, 19, steel[3])
        for bx in (68, 71, 74, 77):
            cv.vline(bx, 17, 22, steel[5])
            cv.set(bx, 17, white[5])
    else:
        # Cracked side ambulance cab glass with diagonal fracture glints
        cv.rect(71, 18, 74, 20, ink[0])
        cv.set(70, 18, glass[6])
        cv.set(75, 19, glass[5])
        cv.set(73, 21, cw[4])

    # Steep 3/4 Front Windshield (x=83..87, y=10..22) — ZERO isometric skew!
    for wx in range(83, 88):
        y_top = 10 + (wx - 83) * 2
        if y_top <= 21:
            cv.set(wx, y_top, cab_out)
            cv.vline(wx, y_top + 1, 22, glass[0] if is_decon else glass[1])

    if is_decon:
        # Armored horizontal steel louver slats strictly clipped to steep 3/4 windshield slope!
        for sy in (13, 15, 17, 19, 21):
            xs = 83 + max(0, (sy - 13) // 2)
            xe = min(87, 83 + (sy - 10) // 2)
            if xs <= xe:
                cv.hline(xs, xe, sy, steel[5])
                cv.set(xe, sy, steel[2])      # dark outer visor frame along front slope
            if sy + 1 <= 21:
                xe_next = min(87, 83 + (sy + 1 - 10) // 2)
                if xs <= xe_next:
                    cv.hline(xs, xe_next, sy + 1, ink[0])
                    cv.set(xe_next, sy + 1, kuro[2])
    else:
        # Cracked steep ambulance windshield with spiderweb fracture
        cv.rect(84, 16, 85, 19, ink[0])
        cv.set(83, 14, glass[6])
        cv.set(84, 15, cw[4])
        cv.set(86, 18, glass[5])
        cv.set(86, 20, glass[6])

    # Continuous steep A-pillar separating side window from steep front windshield
    for step in range(8):
        ax = 81 + step // 2
        ay = 15 + step
        cv.set(ax, ay, cab_spec)
        cv.set(ax + 1, ay, cab_mid)

    # Heavy external west-coast truck side mirror bracket (x=79..80, y=17..22)
    cv.rect(79, 18, 80, 21, kuro[1])
    cv.vline(79, 18, 20, steel[5])
    cv.set(81, 18, kuro[2])
    cv.set(81, 21, kuro[2])

    # 3c. Short Flat Armored Hood / Nose (x=85..90, y=21..24) & Cab Door Body (x=62..90, y=23..36)
    # Strictly 0-degree horizontal cab beltline (y=23) & flat front hood brow (y=22..24)
    cv.hline(86, 89, 21, cab_out)
    cv.hline(86, 89, 22, cab_spec)
    cv.set(90, 22, cab_out)
    cv.hline(63, 89, 23, cab_spec)            # strictly 0-degree horizontal cab beltline!
    cv.set(90, 23, cab_out)

    for cy_b in range(24, 37):
        if is_decon:
            c = midori[4] if cy_b <= 26 else (midori[3] if cy_b <= 32 else midori[2])
        else:
            if cy_b in (26, 27, 28):
                c = red[4] if cy_b == 26 else (maple[4] if cy_b == 27 else maple[3])
            else:
                c = white[5] if cy_b <= 25 else (cw[3] if cy_b <= 32 else concrete[2])
        cv.hline(63, 89, cy_b, c)
    cv.hline(62, 89, 36, kuro[1])             # strictly 0-degree horizontal cab bottom sill!

    # Cab door shutlines (x=64, x=81), recessed paddle handle & armored cab step pocket
    cv.vline(64, 24, 35, cab_out)
    cv.vline(81, 24, 32, cab_out)
    cv.hline(67, 69, 26, steel[5])
    cv.hline(67, 69, 27, kuro[1])
    # Recessed cab boarding step pocket above rocker (x=66..70, y=34..36)
    cv.rect(66, 34, 69, 35, kuro[1])
    cv.hline(66, 69, 35, steel[4])

    if is_decon:
        # Bolted cab door armor panel + yellow quarantine tactical stencil & hazard chevron!
        cv.rect(71, 26, 79, 30, moss[3])
        cv.hline(71, 79, 26, midori[5])
        # High-visibility yellow tactical quarantine stencil mark on cab door
        cv.hline(73, 77, 28, cha[7])
        cv.set(75, 27, yellow[5])
        cv.set(75, 29, cha[6])
        # Yellow/black hazard stripe continuation on lower cab fender (x=82..88, y=30..31)
        for hx in range(82, 89):
            cv.set(hx, 30, cha[7] if (hx // 2) % 2 == 0 else kuro[1])
            cv.set(hx, 31, kuro[1] if ((hx + 1) // 2) % 2 == 0 else yellow[4])
    else:
        # Ambulance cab door "119" / star-of-life blue mark & blood/soot smudge
        cv.rect(73, 24, 75, 25, blue[4])
        cv.set(74, 24, white[6])
        cv.rect(82, 31, 86, 33, soil[2])

    # 3d. Vertical Right-Facing Front Face & Heavy Ram / Commercial Bumper (x=88..92, y=24..40)
    if is_decon:
        # Vertical armored radiator louver grille (x=89..90, y=24..33)
        cv.rect(89, 24, 90, 33, kuro[1])
        for gy in (25, 27, 29, 31, 33):
            cv.hline(89, 90, gy, steel[4])
        # Brush-caged military halogen headlamp (x=87..88, y=27..30) + amber blackout lamp
        cv.set(87, 25, cha[6])
        cv.rect(87, 27, 88, 30, kuro[1])
        cv.set(88, 28, yellow[5])
        cv.set(88, 29, steel[4])              # horizontal steel cage bar across lens
        cv.set(88, 30, cha[7])

        # Heavy Protruding Armored Ram / Winch Bumper (x=86..92, y=34..40)
        cv.vline(91, 25, 34, steel[4])        # upright tubular steel brush-guard post!
        cv.set(91, 25, steel[6])
        cv.hline(89, 91, 28, steel[3])        # brush-guard crossbar
        cv.rect(86, 34, 92, 39, steel[2])
        cv.hline(86, 92, 34, steel[5])        # heavy flat top plate of winch bumper
        cv.hline(87, 92, 35, steel[4])
        cv.hline(86, 91, 39, kuro[1])
        cv.hline(87, 91, 40, kuro[0])
        # Yellow/black hazard corner & heavy steel tow shackle on front bumper nose
        cv.set(92, 36, cha[7])
        cv.set(92, 37, kuro[1])
        cv.set(92, 38, cha[6])
        cv.set(89, 37, steel[6])              # winch fairlead roller highlight
    else:
        # Ambulance vertical radiator grille, broken headlamp & front bumper (x=88..91, y=24..39)
        cv.rect(89, 25, 90, 32, kuro[1])
        cv.vline(90, 25, 32, steel[4])
        cv.rect(87, 27, 88, 30, glass[5])     # rectangular ambulance headlamp
        cv.set(88, 27, white[6])
        cv.set(87, 31, cha[6])                # amber turn signal
        # Front red strobe flasher in grille
        cv.set(89, 26, maple[4])
        # Commercial ambulance front bumper (x=86..91, y=34..39)
        cv.hline(86, 91, 34, steel[5])
        cv.rect(86, 35, 91, 38, kuro[2])
        cv.hline(86, 90, 39, kuro[1])
        cv.set(91, 36, white[5])              # front license plate
        cv.set(91, 37, green[3] if "green" in R else midori[4])

    # 4. Two Heavy Tires on Horizontal Axle Line (cx=22 & cx=75, cy=38 -> ground y=44 / 43)
    _draw_heavy_truck_wheel(cv, 22, 38, R, military=is_decon)
    _draw_heavy_truck_wheel(cv, 75, 38, R, military=is_decon)

    return cv.im


# =============================================================================
# 3. DARK CRACKED ASPHALT 4-VARIANT SHOWCASE PREVIEW (1x -> 4x)
# =============================================================================


def build_cracked_asphalt_preview_1x() -> Image.Image:
    """Compose all 4 variants on a dark cracked quarantine asphalt street (1x)."""
    R = _get_ramps()
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    tarmac = R["tarmac"]
    pavement = R["pavement"]
    lane = R["lane"]
    cha = R["cha"]
    yellow = R["yellow"]
    maple = R["maple"]
    soil = R["soil"]

    # Tile-aligned 1x road canvas: 224x112 (14x7 tiles -> 896x448 at 4x)
    w, h = 224, 112
    cv = Canvas(w, h)

    # Top cracked concrete sidewalk & quarantine curb (y=0..10)
    cv.rect(0, 0, w - 1, 7, pavement[2])
    for x in range(0, w, 16):
        cv.vline(x, 0, 7, pavement[1])
    cv.hline(0, w - 1, 8, pavement[3])        # worn concrete curb lip
    # Chipped yellow/black quarantine curb paint sections along top sidewalk edge
    for x in range(8, w - 8, 24):
        for dx in range(12):
            cv.set(x + dx, 8, cha[6] if (dx // 2) % 2 == 0 else kuro[1])
    cv.hline(0, w - 1, 9, pavement[0])
    cv.hline(0, w - 1, 10, asphalt[0])        # dark gutter shadow

    # Dark weathered quarantine asphalt roadway (y=11..106)
    for y in range(11, 107):
        base = asphalt[1] if (y % 5 != 0) else tarmac[1]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 9) % 13, w, 15):
            cv.set(x, y, asphalt[0] if (x + y) % 2 == 0 else asphalt[2])

    # Jagged branching dark cracks across the abandoned asphalt!
    crack_paths = [
        [(24, 14), (25, 16), (26, 18), (28, 20), (29, 23), (28, 26), (30, 29)],
        [(108, 12), (109, 15), (107, 18), (106, 21), (108, 24), (110, 26)],
        [(107, 18), (104, 20), (102, 21)],
        [(188, 16), (190, 19), (189, 22), (191, 25), (193, 28)],
        [(46, 52), (48, 55), (47, 58), (49, 61), (51, 64), (50, 67)],
        [(114, 54), (112, 57), (113, 60), (111, 63), (109, 66)],
        [(165, 92), (167, 95), (166, 98), (168, 101), (170, 104)],
    ]
    for path in crack_paths:
        for cx_p, cy_p in path:
            cv.set(cx_p, cy_p, ink[0])
            cv.set(cx_p + 1, cy_p, asphalt[2])  # subtle raised crack lip

    # Faded, chipped dashed lane divider between upper Sedan lane and lower Truck lane (y=49..50)
    for x in range(12, w - 12, 32):
        for dx in range(16):
            if (x + dx) % 7 != 0:             # chipped paint gaps
                cv.set(x + dx, 49, lane[2])
                cv.set(x + dx, 50, lane[0])

    # Subtle dark oil/scorch & dried blood stains on empty asphalt patches
    cv.rect(103, 36, 108, 38, soil[0])
    cv.set(105, 39, maple[1])
    cv.rect(110, 88, 115, 90, asphalt[0])

    # Bottom curb edge (y=107..111)
    cv.hline(0, w - 1, 107, pavement[3])
    cv.rect(0, 108, w - 1, 111, pavement[1])

    road = cv.im
    # Top lane (y=14): Burned Korean Taxi ('a') & Barricaded Survivor Sedan ('b') (each 80x32)
    road.alpha_composite(draw_oz_burned_taxi("a"), (18, 14))
    road.alpha_composite(draw_oz_burned_taxi("b"), (124, 14))

    # Bottom lane (y=55): Biohazard Decon Truck ('a') & Abandoned City Ambulance ('b') (each 96x48)
    road.alpha_composite(draw_oz_decon_truck("a"), (10, 55))
    road.alpha_composite(draw_oz_decon_truck("b"), (116, 55))

    return road


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"pure_black={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    # 1. Save & verify canonical primary sprites + 4x previews
    taxi_a = draw_oz_burned_taxi("a")
    decon_a = draw_oz_decon_truck("a")

    taxi_1x_path = pieces_dir / "oz-veh-burned-taxi-a.png"
    decon_1x_path = pieces_dir / "oz-veh-decon-truck-a.png"
    taxi_4x_path = out_dir / "oz-veh-burned-taxi-a_4x.png"
    decon_4x_path = out_dir / "oz-veh-decon-truck-a_4x.png"
    preview_4x_path = out_dir / "preview_oz_b1_4x.png"

    assert taxi_a.size == (80, 32), f"Expected (80, 32), got {taxi_a.size}"
    assert decon_a.size == (96, 48), f"Expected (96, 48), got {decon_a.size}"

    taxi_a.save(taxi_1x_path)
    decon_a.save(decon_1x_path)
    taxi_a.resize((80 * 4, 32 * 4), Image.Resampling.NEAREST).save(taxi_4x_path)
    decon_a.resize((96 * 4, 48 * 4), Image.Resampling.NEAREST).save(decon_4x_path)

    preview_1x = build_cracked_asphalt_preview_1x()
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4),
        Image.Resampling.NEAREST,
    ).save(preview_4x_path)

    print("=== Primary Canonical Pieces ===")
    for label, path, uclass in [
        ("pieces/oz-veh-burned-taxi-a.png", taxi_1x_path, "truck-side"),
        ("pieces/oz-veh-decon-truck-a.png", decon_1x_path, None),
    ]:
        rep = verify_sprite(
            path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(label, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep.errors}")

    # 2. Verify ALL 4 variants (burned_taxi a/b + decon_truck a/b) via verify_sprite
    print("\n=== All 4 Variants Verification (a/b) ===")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for v in ("a", "b"):
            tp = tmp_dir / f"oz-veh-burned-taxi-{v}.png"
            draw_oz_burned_taxi(v).save(tp)
            trep = verify_sprite(
                tp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="truck-side",
                check_craft=True,
            )
            print(_format_report(f"draw_oz_burned_taxi(variant={v!r})", trep))
            if not trep.ok or trep.palette_violations or trep.alpha_violations or trep.pure_black_pixels:
                raise SystemExit(f"Verification failed for burned_taxi({v}): {trep.errors}")

        for v in ("a", "b"):
            dp = tmp_dir / f"oz-veh-decon-truck-{v}.png"
            draw_oz_decon_truck(v).save(dp)
            drep = verify_sprite(
                dp,
                allowed_rgb,
                forbid_pure_black=True,
                check_craft=True,
            )
            print(_format_report(f"draw_oz_decon_truck(variant={v!r})", drep))
            if not drep.ok or drep.palette_violations or drep.alpha_violations or drep.pure_black_pixels:
                raise SystemExit(f"Verification failed for decon_truck({v}): {drep.errors}")

    # 3. Verify 4x preview PNGs also pass pv=0, av=0, pure_black=0
    print("\n=== 4x Previews Verification ===")
    for label, p4 in [
        ("oz-veh-burned-taxi-a_4x.png", taxi_4x_path),
        ("oz-veh-decon-truck-a_4x.png", decon_4x_path),
        ("preview_oz_b1_4x.png", preview_4x_path),
    ]:
        rep4 = verify_sprite(p4, allowed_rgb, forbid_pure_black=True)
        print(_format_report(label, rep4))
        if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep4.errors}")


if __name__ == "__main__":
    main()
