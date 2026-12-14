#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Farm & Fantasy Village Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 Farm & Fantasy Village vehicle chassis
for `farm_valley` & `beodeul_city` (facing right, 100% 0-degree horizontal roof/hood/
bed-rail/axle/sill edges, generous sunlit flat top planes >= 20% height, zero diagonal
or isometric skew, crisp dark ground contact shadow using ink[0], ZERO #000000):

  1. pieces/fm-veh-tractor-a.png (64x32, 4x2 tiles)
     Classic countryside farm tractor facing right.
     Callable: draw_farm_tractor(variant="a")
       - "a": classic vibrant red vintage farm tractor (cream-ivory wheel dishes)
       - "b": emerald-green modern farm tractor (golden-yellow wheel dishes)

  2. pieces/fm-veh-hay-wagon-a.png (80x32, 5x2 tiles)
     Rustic oak timber 4-wheel farm/village cargo wagon facing right.
     Callable: draw_wooden_wagon(variant="a")
       - "a": oak farm hay-bale wagon (stacked golden straw/hay bales)
       - "b": medieval covered canvas merchant wagon with ribbed cream tarp
       - "c": market produce/barrel loaded wagon (oak casks & apple/veggie crates)

Also saves 4x nearest-neighbor previews:
  - fm-veh-tractor-a_4x.png
  - fm-veh-hay-wagon-a_4x.png
  - preview_fm_b1_4x.png (all 5 variants arranged on countryside dirt road)

Verifies every PNG & variant against farm-valley.json via objectgen_v2.palette.verify_sprite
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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


def _draw_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark slate-indigo grounded contact shadow using ink[0] (#0f1723) + ink[1] tips."""
    ink = R["ink"]
    cv.hline(x0 + 3, x1 - 3, y_top, ink[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
    cv.hline(x0, x1, y_top + 2, ink[0])
    cv.set(x0, y_top + 2, ink[1])
    cv.set(x1, y_top + 2, ink[1])
    cv.hline(x0 + 2, x1 - 2, y_top + 3, ink[0])
    cv.set(x0 + 2, y_top + 3, ink[1])
    cv.set(x1 - 2, y_top + 3, ink[1])


def _draw_tractor_rear_tire_13x13(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    rim_hi: RGBA,
    rim_mid: RGBA,
    rim_low: RGBA,
    hub_core: RGBA,
    hub_hi: RGBA,
) -> None:
    """Huge knobby 13x13 agricultural rear tractor tire (dx,dy in -6..6 -> bottom at cy + 6)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]

    # Recessed dark under-fender wheelhouse arc directly above tire
    for dy in range(-6, 1):
        for dx in range(-7, 8):
            r2 = dx * dx + dy * dy
            if 35 <= r2 <= 49 and dy <= -1:
                cv.set(cx + dx, cy + dy, ink[0])

    # 13x13 circular tractor tire body + alternating knobby agricultural outer tread lugs
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            r2 = dx * dx + dy * dy
            if r2 <= 40:
                # Carve notched lug gaps on outer ring (35 <= r2 <= 40) for unmistakable knobby cleats
                is_outer = r2 >= 33
                lug_notch = is_outer and ((dx + dy) % 2 != 0) and abs(dx) != 6 and abs(dy) != 6
                if lug_notch and r2 >= 38:
                    continue
                if is_outer:
                    if dy >= 4 or dx >= 5:
                        c = kuro[0]
                    elif (dx + dy) % 2 == 0 and dy <= 1:
                        c = kuro[3] if (dy <= -3 and dx <= 2) else asphalt[2]
                    else:
                        c = kuro[1]
                else:
                    # Thick agricultural rubber sidewall with chevron lug ribs
                    if dy >= 4 or dx >= 4:
                        c = kuro[0]
                    elif dy <= -3 and dx <= 1:
                        c = asphalt[3]
                    elif (dx - dy) % 3 == 0 and r2 >= 20:
                        c = kuro[2]
                    else:
                        c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # Ensure exact 13x13 cardinal tread cleats so height=13 (cy-6..cy+6) & width=13 (cx-6..cx+6)
    for ox in (-2, 0, 2):
        cv.set(cx + ox, cy - 6, asphalt[3] if ox <= 0 else kuro[2])
        cv.set(cx + ox, cy + 6, kuro[0])
    for oy in (-2, 0, 2):
        cv.set(cx - 6, cy + oy, asphalt[2] if oy <= 0 else kuro[1])
        cv.set(cx + 6, cy + oy, kuro[0])

    # Heavy 7x7 agricultural deep-dish steel wheel rim (dx,dy in -3..3, r^2 <= 11)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            r2 = dx * dx + dy * dy
            if r2 <= 11:
                if dx + dy <= -2:
                    c = rim_hi
                elif dx + dy >= 2:
                    c = rim_low
                else:
                    c = rim_mid
                cv.set(cx + dx, cy + dy, c)

    # Rim dish inner shadow ring & 6 wheel lug bolts
    for lx, ly in [(-2, -1), (0, -2), (2, -1), (-2, 1), (0, 2), (2, 1)]:
        cv.set(cx + lx, cy + ly, steel[3] if lx + ly >= 0 else rim_hi)

    # Heavy planetary rear axle hub center (3x3 rounded)
    cv.hline(cx - 1, cx + 1, cy, hub_core)
    cv.vline(cx, cy - 1, cy + 1, hub_core)
    cv.set(cx - 1, cy - 1, hub_hi)
    cv.set(cx, cy, hub_hi)
    cv.set(cx + 1, cy + 1, kuro[1])


def _draw_tractor_front_tire_9x9(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    rim_hi: RGBA,
    rim_mid: RGBA,
    rim_low: RGBA,
    hub_core: RGBA,
) -> None:
    """Smaller 9x9 knobby agricultural front steering tire (dx,dy in -4..4 -> bottom at cy + 4)."""
    kuro = R["kuro"]
    asphalt = R["asphalt"]

    # 9x9 circular ribbed rubber steering tire (r^2 <= 20 -> touches cy - 4 .. cy + 4)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            if r2 <= 20:
                if dy == 4 or dx == 4:
                    c = kuro[0]
                elif r2 >= 16 and (dx + dy) % 2 == 0 and dy <= 1:
                    c = kuro[3] if dy <= -2 else asphalt[2]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[2]
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # Crisp 5x5 wheel dish (abs(dx)+abs(dy) <= 3)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                if dx + dy <= -1:
                    c = rim_hi
                elif dx + dy >= 2:
                    c = rim_low
                else:
                    c = rim_mid
                cv.set(cx + dx, cy + dy, c)

    # Central steering hub cap
    cv.set(cx, cy, hub_core)
    cv.set(cx - 1, cy, rim_hi)
    cv.set(cx, cy - 1, rim_hi)
    cv.set(cx + 1, cy + 1, kuro[2])


def draw_farm_tractor(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) Type C Orthographic 3/4 countryside farm tractor facing right.

    Variants:
      - 'a': Classic vibrant red vintage farm tractor (scarlet body + cream-ivory wheel rims)
      - 'b': Emerald-green modern farm tractor (emerald body + golden-yellow wheel rims)
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported farm tractor variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(64, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    red = R["red"]
    maple = R["maple"]
    orange = R["orange"]
    yellow = R["yellow"]
    straw = R["straw"]
    cha = R["cha"]
    green = R["green"]
    foliage = R["foliage"]

    if variant == "a":
        # Classic vibrant red vintage countryside tractor
        out_n = maple[1]          # deep crimson-plum sel-out (#4c1428)
        out_low = maple[0]        # lower shadow contour (#2c1024)
        top_spec = red[5]         # sunlit coral-red eave highlight (#e59b98)
        top_bright = red[4]       # bright sunlit scarlet crown (#d16b74)
        top_mid = maple[4]        # vibrant farm-red main flat plane (#b44c3c)
        top_shade = maple[3]      # rich crimson rib/falloff (#942c30)
        top_seam = maple[2]       # deep crimson hood/roof groove (#701c2c)
        side_hi = maple[4]        # upper hood/fender shoulder
        side_mid = maple[3]       # mid sheet metal
        side_low = maple[2]       # lower hood/fender shadow
        decal_hi = yellow[5]      # vintage cream-ivory hood heritage stripe (#efecc8)
        decal_mid = yellow[4]
        rim_hi = yellow[5]        # vintage cream-ivory wheel dish
        rim_mid = yellow[4]
        rim_low = straw[2]
        hub_core = maple[3]       # red planetary hub center
        hub_hi = red[4]
    else:
        # Emerald-green modern countryside farm tractor
        out_n = green[0]          # deep forest-emerald sel-out (#0e2a2c)
        out_low = foliage[0]      # dark lower contour (#0b2027)
        top_spec = green[5]       # sunlit mint-emerald eave highlight (#a0dca0)
        top_bright = green[4]     # bright sunlit emerald crown (#68bc74)
        top_mid = green[3]        # rich emerald-green main flat plane (#3c9858)
        top_shade = green[2]      # deep emerald rib/falloff (#247048)
        top_seam = green[1]       # dark green hood/roof groove (#164838)
        side_hi = green[4]
        side_mid = green[3]
        side_low = green[2]
        decal_hi = cha[7]         # golden-yellow modern tractor hood stripe (#e8c890)
        decal_mid = cha[6]
        rim_hi = cha[7]           # iconic golden-yellow agricultural wheel dish
        rim_mid = cha[6]
        rim_low = cha[4]
        hub_core = green[2]
        hub_hi = green[4]

    # 1. Ground contact shadow (y=26..29, x=7..58, ink[0] core — zero #000000!)
    # Both tires touch exact horizontal ground line y=27!
    _draw_contact_shadow(cv, 7, 58, 26, R)

    # 2. Heavy Rear 3-Point Agricultural Hitch, Drawbar & Hydraulic Lift on Left (x=5..12, y=18..25)
    cv.hline(7, 12, 19, steel[3])            # upper hydraulic top-link arm
    cv.set(6, 19, kuro[2])
    cv.rect(8, 20, 12, 23, kuro[2])          # cast-iron rear differential / PTO housing
    cv.hline(9, 12, 21, steel[2])
    cv.set(8, 21, steel[4])                  # silver PTO spline stub
    # Lower 3-point hitch draft links extending left (0-deg horizontal!)
    cv.hline(5, 11, 23, steel[4])
    cv.hline(5, 11, 24, kuro[1])
    cv.set(5, 23, steel[5])                  # hitch pin eye
    cv.vline(7, 20, 23, steel[3])            # vertical lift rod

    # 3. Clearly Visible Flat Horizontal 3/4 Cab Roof Plane (y=3..9, x=12..32 -> 7px = 28% height!)
    # Strictly 0-degree horizontal north roof outline (y=3)
    cv.hline(13, 31, 3, out_n)
    cv.set(12, 4, out_n)
    cv.set(32, 4, out_n)

    # Flat sunlit 3/4 cab roof sheet metal (y=4..8)
    cv.hline(13, 31, 4, top_spec)
    cv.hline(12, 32, 5, top_bright)
    cv.hline(12, 32, 6, top_mid)
    cv.hline(14, 30, 6, top_seam)            # horizontal stamped roof stiffening rib
    cv.hline(12, 32, 7, top_mid)
    cv.hline(14, 30, 7, top_bright)          # second roof rib highlight
    cv.hline(12, 32, 8, top_shade)
    # Strictly 0-degree horizontal bright south cab roof eave (y=9)
    cv.hline(12, 32, 9, top_spec)
    cv.set(12, 9, top_mid)

    # Variant roof details: amber rotary farm beacon + modern GPS pod / cab worklights
    # Amber rotary safety beacon perched on rear-north cab roof corner (x=14..15, y=2..3)
    cv.hline(14, 15, 2, cha[7])
    cv.set(14, 2, yellow[5])
    cv.hline(14, 15, 3, orange[3])
    if variant == "b":
        # Modern tractor white/silver GPS receiver dome at front roof center (x=27..29, y=4..5)
        cv.hline(27, 29, 4, white[6])
        cv.hline(27, 29, 5, cw[3])
        # Twin forward cab roof LED worklights (x=32..33, y=8..9)
        cv.set(33, 8, white[6])
        cv.set(33, 9, glass[6])
    else:
        # Vintage single chrome cab worklight on front roof brow (x=32..33, y=8)
        cv.set(32, 8, steel[5])
        cv.set(33, 8, yellow[5])

    # 4. Glass Cab Greenhouse, ROPS Safety Rollbar Pillars & Operator Interior (y=10..17, x=12..33)
    # Fill cab glass interior (x=13..32, y=10..15)
    for wy in range(10, 16):
        g_col = glass[0] if wy <= 11 else (glass[1] if wy <= 13 else glass[2])
        cv.hline(13, 32, wy, g_col)

    # Operator seat backrest (x=16..18, y=12..15) & angled steering wheel (x=26..28, y=12..14) inside cab
    cv.rect(16, 12, 17, 15, cha[4] if variant == "a" else kuro[3])
    cv.set(17, 12, cha[6] if variant == "a" else kuro[5])
    cv.hline(26, 28, 12, kuro[2])            # steering wheel rim
    cv.set(27, 12, steel[4])                 # steering wheel hub
    cv.vline(27, 13, 15, kuro[1])            # steering column

    # Crisp 45-degree pale-cyan sky reflection glints on side & front cab glass
    for d in range(4):
        cv.set(19 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(20 + d, 14 - d, glass[4])
    cv.vline(30, 11, 13, glass[5])
    cv.vline(31, 11, 14, glass[6])

    # Heavy dark ROPS safety rollbar frame & cab window mullions (100% upright / clean!)
    cv.hline(12, 32, 10, kuro[1])            # upper rubber seal under flat roof eave
    cv.vline(12, 10, 15, kuro[1])            # rear ROPS cab post outer
    cv.vline(13, 10, 15, kuro[3])            # rear ROPS cab post bevel
    cv.vline(23, 10, 16, kuro[1])            # center cab door frame B-post
    cv.vline(24, 10, 16, kuro[2])
    cv.vline(32, 10, 15, kuro[2])            # front cab A-pillar inner
    cv.vline(33, 10, 14, kuro[1])            # front cab A-pillar outer

    # Exterior black tractor side mirror mounted on front A-pillar (x=33..34, y=10..12)
    cv.rect(33, 10, 34, 11, kuro[1])
    cv.set(34, 10, steel[5])

    # Lower cab door panel & horizontal sculpted rear fender over 13x13 rear tire
    # Rear fender flat horizontal top shelf (x=10..25, y=13..16) — classic boxy tractor fender!
    cv.hline(11, 24, 13, out_n)
    cv.hline(10, 25, 14, top_spec)           # bright 0-deg horizontal fender top ridge
    cv.hline(10, 25, 15, side_hi)
    cv.hline(9, 11, 15, side_mid)            # rear fender tail lip
    cv.vline(9, 15, 18, out_n)
    cv.vline(10, 16, 18, side_low)
    # Red/amber tail & brake lamp mounted on rear left fender tail (x=9..10, y=14..15)
    cv.set(9, 14, red[4])
    cv.set(10, 14, orange[4])

    # Lower cab door footwell & steel boarding ladder steps (x=25..32, y=16..23)
    cv.rect(25, 16, 32, 19, side_mid)
    cv.hline(25, 32, 16, side_hi)
    cv.set(32, 15, kuro[1])                  # seal A-pillar base into hood cowl (zero pinhole!)
    cv.hline(25, 32, 19, out_low)
    # Silver 2-rung boarding step ladder hanging below cab door (x=26..29, y=20..24)
    cv.vline(26, 20, 24, steel[2])
    cv.vline(29, 20, 24, steel[2])
    cv.hline(26, 29, 21, steel[5])           # upper serrated footstep rung
    cv.hline(26, 29, 23, steel[5])           # lower serrated footstep rung
    cv.hline(26, 29, 24, kuro[1])

    # 5. Flat Horizontal Engine Hood (y=11..16, x=33..56) — 100% 0-Degree Horizontal!
    # Strictly 0-deg horizontal north hood outline (y=11)
    cv.hline(34, 55, 11, out_n)
    cv.set(56, 11, steel[2])                 # crisp chrome grille top sel-out

    # Clearly visible flat 3/4 sunlit engine hood top plane (y=12..14)
    cv.hline(33, 54, 12, top_spec)
    cv.hline(35, 53, 12, top_bright)
    cv.hline(33, 54, 13, top_mid)
    cv.hline(35, 53, 13, top_seam)           # horizontal longitudinal center hood hinge seam
    cv.hline(33, 54, 14, top_bright)
    # Silver radiator filler cap near front of flat hood top plane (x=51..52, y=11..12)
    cv.hline(51, 52, 11, steel[3])
    cv.set(51, 12, white[6])
    cv.set(52, 12, steel[4])

    # Strictly 0-degree horizontal south hood shoulder + heritage stripe + louvered hood skirt (y=15..16)
    cv.hline(33, 54, 15, decal_hi)           # crisp horizontal cream/gold tractor hood stripe!
    cv.hline(34, 36, 15, top_spec)
    cv.set(40, 15, decal_mid)
    cv.set(47, 15, decal_mid)
    cv.hline(33, 54, 16, side_mid)           # horizontal lower hood skirt
    # Engine cooling louvers along hood side (y=16)
    for lx in (36, 38, 45, 47, 49, 51):
        cv.set(lx, 16, top_seam)

    # 6. Exposed Dark Cast-Iron Engine Block, Chassis Rails & Front Counterweight (y=17..22, x=31..59)
    cv.rect(31, 17, 54, 21, kuro[2])         # heavy cast-iron engine & transmission block
    cv.hline(31, 54, 17, kuro[1])            # crisp shadow under horizontal hood overhang
    # Mechanical engine block details: silver oil/fuel filters, cylinder ribs & brass line
    cv.rect(34, 18, 35, 20, steel[4])        # twin spin-on hydraulic/oil filter canister
    cv.set(34, 18, white[6])
    cv.rect(37, 18, 38, 20, cha[6] if variant == "a" else steel[5])
    for ex in (41, 43, 45):
        cv.vline(ex, 18, 20, kuro[4])        # cast cylinder block cooling ribs
    cv.hline(47, 52, 18, steel[3])           # alternator & fan belt drive shroud
    cv.set(49, 19, steel[5])

    # Strictly 0-degree horizontal heavy steel chassis frame rail & front axle bolster (y=21..22)
    cv.hline(30, 56, 21, kuro[3])
    cv.hline(30, 56, 22, kuro[1])

    # 7. Vertical Silver Exhaust Stack Rising from Engine Hood (x=40..42, y=2..15)
    # Angled rain-cap / curved silver exhaust tip at top (y=2..3) with dark sel-out rim
    cv.hline(41, 42, 2, steel[3])
    cv.set(40, 3, steel[2])
    cv.set(41, 3, white[6])
    cv.set(42, 3, steel[4])
    cv.vline(41, 4, 5, steel[5])
    cv.vline(40, 4, 5, steel[2])
    # Cylindrical perforated silver muffler heat-shield barrel (x=40..42, y=6..12)
    for ey in range(6, 13):
        cv.set(40, ey, steel[2])             # left cylinder shadow
        cv.set(41, ey, white[6] if ey % 2 == 0 else steel[6])  # gleaming silver highlight
        cv.set(42, ey, steel[3])             # right cylinder bevel (crisp against light/dark bg)
        if ey in (7, 9, 11):
            cv.set(40, ey, kuro[1])          # muffler heat-shield perforation slots
    # Lower exhaust pipe & dark cast-iron manifold clamp piercing hood (y=13..16)
    cv.set(40, 13, kuro[2])
    cv.set(41, 13, steel[5])
    cv.set(42, 13, kuro[2])
    cv.vline(41, 14, 16, steel[3])
    cv.vline(40, 14, 16, kuro[1])

    # 8. Vertical Right-Facing Front Face: Chrome Radiator Grille, Twin Headlamps & Weight Bumper (x=55..59)
    # Gleaming chrome radiator grille surround & dark horizontal grille slats (x=55..57, y=12..18)
    cv.vline(55, 12, 18, steel[6])           # bright chrome left grille bezel
    cv.set(55, 12, white[6])
    cv.set(56, 12, steel[5])                 # chrome upper grille crown
    cv.set(57, 12, steel[2])                 # upper-right grille corner contour
    cv.vline(57, 13, 18, steel[3])           # right outer grille bezel
    for gy in range(13, 18):
        cv.set(56, gy, kuro[1] if gy % 2 == 1 else steel[4])  # horizontal chrome/dark grille bars
    cv.hline(55, 57, 18, steel[5])           # chrome lower grille chin

    # Iconic protruding twin round tractor headlamps in dark steel housings (x=57..59, y=13..17)
    # Far-side (north) headlamp peeking at upper right nose (x=58..59, y=13..14)
    cv.set(58, 13, kuro[2])
    cv.set(58, 14, yellow[5])
    cv.set(59, 14, steel[3])
    # Near-side (south) headlamp mounted on lower grille cheek (x=56..58, y=15..17)
    cv.set(56, 15, kuro[1])
    cv.set(57, 15, kuro[2])
    cv.set(57, 16, white[6])
    cv.set(58, 16, yellow[5])
    cv.set(58, 15, kuro[2])
    cv.set(57, 17, glass[5])
    cv.set(58, 17, steel[3])

    # Heavy cast-iron front suitcase counterweight bumper block (x=55..59, y=19..22)
    cv.hline(55, 59, 19, steel[4])           # sunlit horizontal top plate of front weights
    cv.hline(55, 58, 19, steel[5])
    cv.rect(55, 20, 59, 21, kuro[2])
    for wx in (56, 58):
        cv.vline(wx, 20, 21, steel[3])       # vertical segmented suitcase weight plates!
    cv.hline(55, 59, 22, kuro[0])
    cv.set(59, 20, steel[4])                 # front tow clevis pin

    # 9. Huge Knobby Rear Tire (13x13 at cx=18, cy=21 -> bottom y=27)
    #    + Smaller Front Steering Tire (9x9 at cx=49, cy=23 -> bottom y=27)
    #    BOTH rest on the EXACT horizontal ground line y=27!
    _draw_tractor_rear_tire_13x13(
        cv,
        18,
        21,
        R,
        rim_hi=rim_hi,
        rim_mid=rim_mid,
        rim_low=rim_low,
        hub_core=hub_core,
        hub_hi=hub_hi,
    )
    _draw_tractor_front_tire_9x9(
        cv,
        49,
        23,
        R,
        rim_hi=rim_hi,
        rim_mid=rim_mid,
        rim_low=rim_low,
        hub_core=hub_core,
    )

    return cv.im


def _draw_spoked_wagon_wheel_11x11(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp 11x11 iron-rimmed spoked oak wooden wagon wheel (dx,dy in -5..5 -> bottom at cy + 5)."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cha = R["cha"]
    darkwood = R["darkwood"]

    # 1. Clear wheel interior with dark undercarriage void so gaps between 8 spokes read crisply
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 18:
                cv.set(cx + dx, cy + dy, ink[0])

    # 2. Outer forged-iron tire rim band + inner oak felloe ring (11x11, dx,dy in -5..5)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            r2 = dx * dx + dy * dy
            if 20 <= r2 <= 29:
                # Forged iron outer tire band
                if dy == 5 or dx == 5:
                    c = kuro[1]
                elif dx + dy <= -3:
                    c = steel[5]             # NW sunlit iron rim sheen
                elif dx + dy <= 1:
                    c = steel[3]
                else:
                    c = steel[2]
                cv.set(cx + dx, cy + dy, c)
            elif 12 <= r2 < 20:
                # Curved honey-oak wooden felloe ring inside the iron tire
                if dx + dy <= -2:
                    c = cha[6]
                elif dx + dy >= 3:
                    c = cha[3]
                else:
                    c = cha[5]
                cv.set(cx + dx, cy + dy, c)

    # 3. Eight crisp radial oak wooden spokes (cardinal + 45-deg diagonals)
    # Cardinal spokes (radius 2..3)
    for r in (2, 3):
        cv.set(cx, cy - r, cha[6])           # north spoke (sunlit)
        cv.set(cx, cy + r, cha[4])           # south spoke
        cv.set(cx - r, cy, cha[6])           # west spoke (sunlit)
        cv.set(cx + r, cy, cha[4])           # east spoke
    # Diagonal spokes at (+/-2, +/-2) bridging hub to felloe while leaving (+/-2,+/-1) dark gaps!
    cv.set(cx - 2, cy - 2, cha[6])
    cv.set(cx + 2, cy - 2, cha[5])
    cv.set(cx - 2, cy + 2, cha[5])
    cv.set(cx + 2, cy + 2, cha[3])

    # 4. Iron-banded wooden central wheel nave / hub (3x3 cross + axle linchpin)
    for sx, sy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        cv.set(cx + sx, cy + sy, darkwood[3] if sx + sy > 0 else steel[3])
    cv.set(cx - 1, cy - 1, cha[5])
    cv.set(cx + 1, cy + 1, darkwood[1])
    cv.set(cx, cy, white[5])                 # bright forged iron axle pin glint


def _draw_hay_bale(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Draw one crisp Type C 3/4 rectangular bound golden straw/hay bale with twin twine bands."""
    cha = R["cha"]
    yellow = R["yellow"]
    straw = R["straw"]
    wood = R["wood"]

    y_crest = y0 + top_h
    # Strictly 0-degree horizontal north outline & warm straw side seams
    cv.hline(x0 + 1, x1 - 1, y0, cha[3])
    cv.vline(x0, y0 + 1, y_crest, cha[4])
    cv.vline(x0, y_crest + 1, y1, cha[3])
    cv.vline(x1, y0 + 1, y_crest, cha[5])
    cv.vline(x1, y_crest + 1, y1, cha[3])

    # Clearly visible sunlit 3/4 top plane of golden straw (y0+1 .. y_crest)
    for y in range(y0 + 1, y_crest):
        base = yellow[5] if y == y0 + 1 else (cha[7] if (y - y0) % 2 == 0 else yellow[4])
        cv.hline(x0 + 1, x1 - 1, y, base)
        # 2-3px horizontal straw stalk clusters for rich natural fiber texture
        for sx in range(x0 + 2 + ((y * 3) % 3), x1 - 2, 5):
            cv.hline(sx, min(x1 - 2, sx + 1), y, cha[6] if (sx + y) % 2 == 0 else yellow[5])

    # Crisp 0-degree horizontal south bale crown edge
    cv.hline(x0 + 1, x1 - 1, y_crest, yellow[5])

    # Shaded vertical south cut-straw face (y_crest+1 .. y1)
    for y in range(y_crest + 1, y1 + 1):
        base = cha[6] if y == y_crest + 1 else (cha[5] if y < y1 else cha[3])
        cv.hline(x0 + 1, x1 - 1, y, base)
        for sx in range(x0 + 1 + ((y * 2) % 3), x1 - 1, 4):
            cv.set(sx, y, yellow[3] if y < y1 else cha[2])

    # Twin sisal/hemp baling twine cords wrapping tightly across top & south face
    t1 = x0 + max(3, (x1 - x0) // 3)
    t2 = x1 - max(3, (x1 - x0) // 3)
    for tx in (t1, t2):
        cv.vline(tx, y0 + 1, y_crest, straw[2])
        cv.vline(tx, y_crest + 1, y1, wood[2])
        cv.set(tx, y_crest, straw[3])


def draw_wooden_wagon(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Type C Orthographic 3/4 rustic oak 4-wheel cargo wagon facing right.

    Variants:
      - 'a': Oak farm hay-bale wagon (stacked golden straw/hay bales, y=4..14)
      - 'b': Medieval covered canvas merchant wagon with ribbed cream tarp
      - 'c': Market produce/barrel loaded wagon (oak barrels & apple/veggie crates)
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported wooden wagon variant {variant!r}; expected 'a', 'b', or 'c'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cha = R["cha"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    cedar = R["cedar"]
    yellow = R["yellow"]
    straw = R["straw"]
    orange = R["orange"]
    aka = R["aka"]
    red = R["red"]
    maple = R["maple"]
    green = R["green"]
    foliage = R["foliage"]

    # 1. Ground contact shadow under wagon body & wheels (y=26..29, x=7..65, ink[0] — zero #000000!)
    # Both 11x11 spoked wooden wheels rest on exact horizontal ground line y=28!
    _draw_contact_shadow(cv, 7, 65, 26, R)
    # Subtle shadow under forward hitch shafts (x=65..74, y=28)
    cv.hline(65, 73, 28, ink[1])

    # 2. North (Far-Side) Oak Bed Rail Rim Peeking Behind Cargo (x=7..61, y=12..14)
    cv.hline(7, 61, 12, darkwood[2])
    cv.hline(7, 61, 13, floorwood[3])
    cv.hline(7, 61, 14, wood[2])             # interior bed shadow trough

    # 3. Variant-Specific Cargo / Canopy Top Plane (y=3..14, x=7..61) — >= 35% of height!
    if variant == "a":
        # Variant 'a': Stacked Golden Straw / Hay Bales (y=4..14, x=8..60)
        # Lower tier: 4 plump bound golden hay bales resting inside the oak rails (y=8..14)
        _draw_hay_bale(cv, 8, 8, 20, 14, 3, R)
        _draw_hay_bale(cv, 21, 8, 33, 14, 3, R)
        _draw_hay_bale(cv, 34, 8, 46, 14, 3, R)
        _draw_hay_bale(cv, 47, 8, 60, 14, 3, R)

        # Cast 1px contact shadow along lower bales right below upper tier (x=13..56, y=11)
        cv.hline(13, 56, 11, cha[3])

        # Upper tier: 3 sunlit golden hay bales stacked neatly on top (y=4..10 -> flat top y=4..8!)
        _draw_hay_bale(cv, 13, 4, 26, 10, 4, R)
        _draw_hay_bale(cv, 27, 4, 41, 10, 4, R)
        _draw_hay_bale(cv, 42, 4, 56, 10, 4, R)

        # Diagonal/vertical hemp tie-down ropes lashing the hay stack down to the oak side stakes
        for rx in (19, 34, 49):
            cv.vline(rx, 5, 14, wood[3])
            cv.set(rx + 1, 5, straw[4])

    elif variant == "b":
        # Variant 'b': Medieval Covered Canvas Merchant Wagon with Ribbed Cream Tarp (y=3..15, x=7..61)
        # Strictly 0-degree horizontal north canvas ridge (y=3, x=9..59)
        cv.hline(9, 59, 3, yellow[1])
        cv.set(8, 4, yellow[1])
        cv.set(7, 5, yellow[1])
        cv.set(60, 4, yellow[1])
        cv.set(61, 5, darkwood[2])

        # Broad sunlit 3/4 cream linen canvas top plane (y=4..10) — 7px tall = 28% height!
        top_rows = [
            (4, straw[5]),     # north-facing top slope
            (5, white[5]),     # bright sunlit NW canvas crown specular
            (6, yellow[5]),    # warm cream sunlit top plane
            (7, yellow[5]),    # broad flat top center
            (8, yellow[4]),    # warm linen mid-top
            (9, straw[4]),     # south upper curve
            (10, yellow[5]),   # 0-deg horizontal south hoop shoulder highlight
        ]
        for ry, col in top_rows:
            x_l = 9 if ry == 4 else (8 if ry == 5 else 7)
            x_r = 59 if ry == 4 else (60 if ry == 5 else 61)
            cv.hline(x_l, x_r, ry, col)

        # Vertical south cream canvas side wall (y=11..14) + scalloped tied hem at y=15
        cv.hline(7, 61, 11, yellow[3])
        cv.hline(7, 61, 12, straw[3])
        cv.hline(7, 61, 13, yellow[2])
        cv.hline(7, 61, 14, straw[2])

        # Left rear canvas end border
        cv.vline(7, 6, 14, yellow[1])
        cv.vline(8, 5, 14, straw[3])

        # 6 prominent bentwood hoop ribs creating crisp rhythmic cream ridges & tension valleys!
        hoop_xs = (10, 20, 30, 40, 50, 58)
        for hx in hoop_xs:
            # Raised sunlit cream rib over the wooden hoop
            cv.vline(hx, 4, 10, white[6] if hx < 58 else yellow[5])
            cv.vline(hx, 11, 14, yellow[4])
            # Shaded canvas tension crease immediately left & right of each hoop
            if hx - 1 >= 9:
                cv.vline(hx - 1, 5, 9, yellow[4])
                cv.vline(hx - 1, 11, 14, straw[2])
            if hx + 1 <= 57:
                cv.vline(hx + 1, 4, 9, straw[4])
                cv.vline(hx + 1, 11, 14, yellow[1])

        # Right-facing 3/4 arched front merchant canopy opening (x=58..61, y=5..14)
        # Curved front oak hoop arch + dark shaded interior revealing merchant crates/sack!
        cv.vline(59, 4, 14, cha[5])          # front wooden hoop arch rim
        cv.vline(61, 6, 14, darkwood[2])     # far-right hoop outer edge
        cv.rect(59, 6, 60, 14, darkwood[1])  # shaded canopy interior opening
        cv.vline(58, 5, 14, yellow[5])       # bright front canvas cuff rolled over front hoop
        # Merchant wooden chest & tied grain sack peeking inside the front opening (x=59..60, y=10..14)
        cv.rect(59, 11, 60, 14, cha[4])
        cv.hline(59, 60, 11, cha[6])
        cv.set(60, 12, steel[5])             # brass chest clasp inside opening
        cv.hline(59, 60, 9, yellow[4])       # rolled sack top

    else:
        # Variant 'c': Market Produce / Barrel Loaded Wagon (y=5..14, x=8..60)
        # 1) Left (x=8..21, y=5..14): Pair of iron-hooped oak tavern/farm barrels with 3/4 top heads!
        # Rear upright barrel #1 (x=8..14, y=6..14)
        cv.hline(9, 13, 6, darkwood[2])
        cv.hline(9, 13, 7, cha[7])           # 3/4 sunlit circular oak barrel head
        cv.hline(8, 14, 8, cha[6])
        cv.set(11, 7, darkwood[1])           # dark bung cork on top plane
        cv.hline(8, 14, 9, steel[5])         # upper forged iron hoop
        cv.hline(8, 14, 10, cha[5])
        cv.hline(8, 14, 11, cha[4])
        cv.hline(8, 14, 12, steel[4])        # lower forged iron hoop
        cv.hline(8, 14, 13, cha[3])
        cv.hline(8, 14, 14, cha[2])
        cv.vline(8, 8, 14, darkwood[2])
        cv.vline(10, 10, 13, cha[6])         # vertical oak stave highlight
        cv.vline(14, 8, 14, darkwood[2])

        # Second taller oak cask #2 beside it (x=15..21, y=5..14)
        cv.hline(16, 20, 5, darkwood[2])
        cv.hline(16, 20, 6, cha[7])          # sunlit 3/4 top head
        cv.hline(15, 21, 7, cha[6])
        cv.set(18, 6, darkwood[1])
        cv.hline(15, 21, 8, steel[5])        # gleaming iron hoop
        cv.hline(15, 21, 9, cha[5])
        cv.hline(15, 21, 10, cha[5])
        cv.hline(15, 21, 11, steel[4])       # mid iron hoop
        cv.hline(15, 21, 12, cha[4])
        cv.hline(15, 21, 13, cha[3])
        cv.hline(15, 21, 14, steel[2])
        cv.vline(15, 7, 14, darkwood[2])
        cv.vline(17, 9, 13, cha[6])
        cv.vline(21, 7, 14, darkwood[2])

        # 2) Center-Left (x=22..34, y=6..14): Slatted orchard crate overflowing with ruby-red apples!
        cv.hline(23, 33, 6, maple[1])
        cv.hline(23, 33, 7, red[4])          # heaped apples 3/4 top plane
        cv.hline(22, 34, 8, maple[4])
        cv.hline(22, 34, 9, red[3])
        # Individual glossy apple highlights & tiny green orchard leaves
        for ax, ay in [(24, 7), (27, 7), (31, 7), (25, 8), (29, 8), (32, 8)]:
            cv.set(ax, ay, red[5])
        cv.set(26, 7, green[4])
        cv.set(30, 7, green[5])
        # Slatted cedar apple crate walls (y=10..14)
        cv.hline(22, 34, 10, cedar[6])       # 0-deg horizontal crate rim
        cv.hline(22, 34, 11, cedar[4])
        cv.hline(22, 34, 12, wood[2])        # crate slat gap showing red apples inside
        cv.hline(24, 32, 12, maple[3])
        cv.hline(22, 34, 13, cedar[4])
        cv.hline(22, 34, 14, cedar[2])
        cv.vline(22, 9, 14, wood[2])
        cv.vline(34, 9, 14, wood[2])

        # 3) Center-Right (x=35..47, y=6..14): Plump tied burlap grain sack + emerald cabbage crate!
        # Tied burlap flour/grain sack (x=35..40, y=6..14)
        cv.hline(36, 39, 6, yellow[2])       # tied sack ears top
        cv.hline(36, 39, 7, yellow[5])       # sunlit sack crown
        cv.hline(36, 39, 8, maple[3])        # red twine neck tie
        cv.rect(35, 9, 40, 13, yellow[4])
        cv.vline(36, 9, 13, yellow[5])
        cv.vline(40, 9, 14, yellow[2])
        cv.hline(35, 40, 14, straw[2])
        # Leafy green cabbage crate (x=41..47, y=7..14)
        cv.hline(42, 46, 7, foliage[1])
        cv.hline(41, 47, 8, green[5])
        cv.hline(41, 47, 9, foliage[5])
        cv.set(43, 8, white[5])
        cv.set(45, 9, green[4])
        cv.hline(41, 47, 10, floorwood[5])
        cv.hline(41, 47, 11, floorwood[3])
        cv.hline(41, 47, 12, foliage[3])
        cv.hline(41, 47, 13, floorwood[3])
        cv.hline(41, 47, 14, floorwood[1])

        # 4) Front-Right (x=48..60, y=6..14): Crate of golden-orange pumpkins & harvest gourds!
        cv.hline(49, 59, 6, aka[2])
        cv.hline(49, 59, 7, aka[6])          # sunlit pumpkin crowns
        cv.hline(48, 60, 8, aka[5])
        cv.hline(48, 60, 9, aka[4])
        for px in (50, 54, 58):
            cv.set(px, 6, green[3])          # green pumpkin stems!
            cv.set(px, 7, aka[7])            # bright golden gourd rib
            cv.set(px - 1, 8, orange[4])
        cv.hline(48, 60, 10, cha[6])         # 0-deg horizontal crate top rail
        cv.hline(48, 60, 11, cha[4])
        cv.hline(48, 60, 12, aka[4])         # orange pumpkins peeking through slats
        cv.hline(48, 60, 13, cha[4])
        cv.hline(48, 60, 14, cha[2])
        cv.vline(48, 8, 14, wood[2])
        cv.vline(60, 8, 14, wood[2])

    # 4. Horizontal Slatted Oak Plank Side Rails (y=15..22, x=6..62) — 100% 0-Degree Horizontal!
    # Top oak side-rail cap (y=15)
    cv.hline(6, 62, 15, cha[6])
    if variant == "b":
        # Scalloped cream canvas hem loops & cord lashings overlapping y=15 rail top
        for lx in range(9, 58, 4):
            cv.hline(lx, lx + 1, 15, yellow[4])
            cv.set(lx + 2, 15, wood[2])

    # Upper horizontal oak plank (y=16) with subtle natural oak grain clusters
    cv.hline(6, 62, 16, cha[5])
    for gx in (11, 24, 36, 48):
        cv.hline(gx, gx + 3, 16, floorwood[4])

    # Horizontal open slat gap / shadow groove between upper & middle oak planks (y=17)
    cv.hline(6, 62, 17, darkwood[2])

    # Middle horizontal oak plank (y=18..19)
    cv.hline(6, 62, 18, cha[6])              # sunlit top bevel of middle plank
    cv.hline(6, 62, 19, cha[4])              # rich honey-oak plank face
    for gx in (14, 27, 40, 52):
        cv.hline(gx, gx + 2, 19, cha[5])

    # Lower plank join seam (y=20) + thick oak wagon bed floor beam (y=21) + bottom sill (y=22)
    cv.hline(6, 62, 20, darkwood[2])
    cv.hline(6, 62, 21, cha[5])
    cv.hline(6, 62, 22, darkwood[1])         # strictly 0-deg horizontal bottom bed sill!

    # Left rear tailgate edge & iron tailgate hinge latch (x=5..7, y=15..22)
    cv.vline(6, 15, 22, darkwood[2])
    cv.vline(5, 16, 21, kuro[2])             # forged iron tailgate hinge bar
    cv.set(5, 16, steel[4])
    cv.set(5, 20, steel[4])

    # Vertical oak stake posts & wrought-iron reinforcement straps with silver rivets!
    stake_xs = (7, 19, 31, 43, 55, 61)
    for sx in stake_xs:
        cv.vline(sx, 15, 22, kuro[2])        # dark wrought-iron vertical strap
        if sx + 1 <= 61:
            cv.vline(sx + 1, 15, 21, wood[3])  # stake post shadow edge
        for ry in (15, 18, 21):
            cv.set(sx, ry, steel[5])         # bright forged iron rivet head

    # Vertical Right-Facing Front Headboard Bulkhead & Hanging Brass Travel Lantern (x=61..64, y=14..22)
    cv.vline(62, 14, 22, cha[4])             # vertical front oak bulkhead face
    cv.set(62, 14, cha[6])
    cv.vline(61, 14, 22, kuro[2])            # front iron corner angle bracket
    cv.set(61, 15, steel[5])
    cv.set(61, 21, steel[5])
    # Warm glowing brass farm/village lantern hanging on front right headboard post (x=63..64, y=14..18)
    cv.set(63, 14, steel[4])                 # iron lantern hook bracket
    cv.set(63, 15, kuro[2])                  # lantern cap
    cv.set(64, 15, kuro[2])
    cv.set(63, 16, yellow[5])                # warm glowing lantern flame
    cv.set(64, 16, cha[7])
    cv.set(63, 17, cha[7])
    cv.set(64, 17, orange[4])
    cv.hline(63, 64, 18, kuro[1])            # lantern base pan

    # 5. Heavy Timber Undercarriage Bolsters, Reach Beam & Forward Wooden Pull-Shafts (x=15..76, y=19..24)
    # Timber undercarriage reach beam & wooden wheel-brake block between rear & front axles (x=23..46)
    cv.hline(23, 46, 23, wood[2])
    cv.hline(25, 44, 24, darkwood[1])
    # Diagonal iron truss rod / hanging water bucket under center bed (x=34..37, y=23..25)
    cv.rect(35, 23, 37, 25, wood[4])
    cv.hline(35, 37, 24, steel[3])           # iron hoop on hanging wooden grease bucket

    # Front steering turntable / bolster block under front headboard (x=56..63, y=23..24)
    cv.rect(56, 23, 62, 24, wood[3])
    cv.hline(58, 62, 23, cha[5])
    cv.set(62, 23, steel[4])                 # iron kingpin / shaft clevis hinge

    # Twin Forward Wooden Pull-Shafts (Thills) Extending Right (x=63..76) — Strictly 0-Degree Horizontal!
    # Far (north) parallel oak pull-shaft (y=19..20, x=63..74)
    cv.hline(63, 73, 19, wood[5])
    cv.hline(63, 73, 20, darkwood[2])
    cv.set(74, 19, steel[4])                 # iron harness tip ferrule

    # Timber whiffletree / singletree crossbar joining the two shafts (x=65..66, y=19..23)
    cv.vline(65, 19, 23, cha[5])
    cv.vline(66, 19, 23, darkwood[2])
    cv.set(65, 21, steel[5])                 # iron singletree center ring

    # Near (south) parallel honey-oak pull-shaft (y=22..23, x=63..76)
    cv.hline(63, 75, 22, cha[6])             # sunlit 0-deg horizontal top edge of oak shaft
    cv.hline(63, 75, 23, cha[3])             # shaded underside of oak shaft
    # Forged iron draft-horse harness ring & tip cap at right end (x=75..76, y=22..23)
    cv.set(75, 22, steel[5])
    cv.set(76, 22, steel[4])
    cv.set(76, 23, kuro[2])

    # 6. Two Crisp 11x11 Iron-Rimmed Spoked Wooden Wagon Wheels (cx=18 & cx=51, cy=23 -> ground y=28)
    _draw_spoked_wagon_wheel_11x11(cv, 18, 23, R)
    _draw_spoked_wagon_wheel_11x11(cv, 51, 23, R)

    return cv.im


def build_countryside_preview_1x() -> Image.Image:
    """Compose all 5 variants (tractor a/b + wooden wagon a/b/c) on a countryside dirt road (1x)."""
    R = _get_ramps()
    lawn = R["lawn"]
    foliage = R["foliage"]
    green = R["green"]
    soil = R["soil"]
    earth = R["earth"]
    straw = R["straw"]
    stone = R["stone"]
    wood = R["wood"]
    cha = R["cha"]
    yellow = R["yellow"]
    pink = R["pink"]
    white = R["white"]

    # 16px tile-aligned 1x scene canvas: 272x96 (17x6 tiles -> 1088x384 at 4x)
    w, h = 272, 96
    cv = Canvas(w, h)

    # 1. Top lush spring meadow verge + rustic timber pasture rail fence (y=0..13)
    for y in range(0, 12):
        g_base = lawn[4] if y < 5 else (lawn[3] if y < 9 else foliage[3])
        cv.hline(0, w - 1, y, g_base)
        for x in range((y * 5) % 9, w, 11):
            cv.set(x, y, green[4] if (x + y) % 2 == 0 else lawn[5])
    # Tiny spring wildflowers dotted along the grassy verge
    for wx in range(10, w - 10, 29):
        cv.set(wx, 3 + (wx % 4), yellow[5] if wx % 2 == 0 else pink[4])
        cv.set(wx + 11, 2 + (wx % 3), white[6])

    # Rustic horizontal split-rail wooden farm fence along top verge (y=4..10)
    cv.hline(0, w - 1, 5, cha[5])
    cv.hline(0, w - 1, 6, wood[3])
    cv.hline(0, w - 1, 8, cha[4])
    for fx in range(8, w, 24):
        cv.rect(fx, 3, fx + 1, 10, wood[4])
        cv.set(fx, 3, cha[6])
        cv.hline(fx - 1, fx + 2, 10, foliage[2])

    # Grass-to-dirt road shoulder transition + fieldstone edging (y=12..14)
    cv.hline(0, w - 1, 12, foliage[2])
    cv.hline(0, w - 1, 13, soil[2])
    for sx in range(6, w - 6, 18):
        cv.hline(sx, sx + 2, 12, stone[4])
        cv.set(sx + 1, 13, stone[2])

    # 2. Packed Countryside Dirt & Gravel Cart Road (y=14..87)
    for y in range(14, 88):
        base = earth[3] if (y % 5 != 0) else earth[2]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 7) % 11, w, 13):
            cv.set(x, y, soil[4] if (x + y) % 2 == 0 else earth[1])

    # Subtle compacted wheel-rut cart tracks along upper tractor lane & lower wagon lane
    for ry in (39, 41, 80, 82):
        cv.hline(0, w - 1, ry, soil[2])
        for x in range(3, w, 9):
            cv.set(x, ry, earth[2])
    # Narrow grassy center crown strip separating upper & lower country lanes (y=48..50)
    cv.hline(0, w - 1, 48, earth[1])
    for x in range(4, w - 4, 7):
        cv.hline(x, min(w - 2, x + 3), 49, straw[2] if x % 2 == 0 else foliage[3])
    cv.hline(0, w - 1, 50, soil[3])

    # 3. Bottom grassy roadside bank (y=88..95)
    cv.hline(0, w - 1, 88, soil[2])
    cv.hline(0, w - 1, 89, foliage[3])
    for y in range(90, 96):
        cv.hline(0, w - 1, y, lawn[3] if y < 93 else lawn[2])
        for x in range((y * 3) % 7, w, 10):
            cv.set(x, y, green[4])

    scene = cv.im
    # Top lane (y=14 -> ground line y=41): Farm Tractor variants 'a' & 'b' (each 64x32)
    scene.alpha_composite(draw_farm_tractor("a"), (36, 14))
    scene.alpha_composite(draw_farm_tractor("b"), (156, 14))

    # Bottom lane (y=54 -> ground line y=82): Wooden Wagon variants 'a', 'b', 'c' (each 80x32)
    for idx, var in enumerate(("a", "b", "c")):
        scene.alpha_composite(draw_wooden_wagon(var), (8 + idx * 88, 54))

    return scene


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
    tractor_a = draw_farm_tractor("a")
    wagon_a = draw_wooden_wagon("a")

    tractor_1x_path = pieces_dir / "fm-veh-tractor-a.png"
    wagon_1x_path = pieces_dir / "fm-veh-hay-wagon-a.png"
    tractor_4x_path = out_dir / "fm-veh-tractor-a_4x.png"
    wagon_4x_path = out_dir / "fm-veh-hay-wagon-a_4x.png"
    preview_4x_path = out_dir / "preview_fm_b1_4x.png"

    assert tractor_a.size == (64, 32), f"Expected (64, 32), got {tractor_a.size}"
    assert wagon_a.size == (80, 32), f"Expected (80, 32), got {wagon_a.size}"

    tractor_a.save(tractor_1x_path)
    wagon_a.save(wagon_1x_path)
    tractor_a.resize((64 * 4, 32 * 4), Image.Resampling.NEAREST).save(tractor_4x_path)
    wagon_a.resize((80 * 4, 32 * 4), Image.Resampling.NEAREST).save(wagon_4x_path)

    preview_1x = build_countryside_preview_1x()
    preview_1x.resize((preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST).save(
        preview_4x_path
    )

    print("=== Primary Canonical Pieces ===")
    for label, path, uclass in [
        ("pieces/fm-veh-tractor-a.png", tractor_1x_path, "car-side"),
        ("pieces/fm-veh-hay-wagon-a.png", wagon_1x_path, "truck-side"),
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

    # 2. Verify ALL 5 variants (tractor a/b + wooden wagon a/b/c) via verify_sprite
    print("\n=== All 5 Variants Verification ===")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for v in ("a", "b"):
            tp = tmp_dir / f"fm-veh-tractor-{v}.png"
            draw_farm_tractor(v).save(tp)
            trep = verify_sprite(
                tp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="car-side",
                check_craft=True,
            )
            print(_format_report(f"farm_tractor(variant={v!r})", trep))
            if not trep.ok or trep.palette_violations or trep.alpha_violations or trep.pure_black_pixels:
                raise SystemExit(f"Verification failed for farm_tractor({v}): {trep.errors}")

        for v in ("a", "b", "c"):
            wp = tmp_dir / f"fm-veh-wooden-wagon-{v}.png"
            draw_wooden_wagon(v).save(wp)
            wrep = verify_sprite(
                wp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="truck-side",
                check_craft=True,
            )
            print(_format_report(f"wooden_wagon(variant={v!r})", wrep))
            if not wrep.ok or wrep.palette_violations or wrep.alpha_violations or wrep.pure_black_pixels:
                raise SystemExit(f"Verification failed for wooden_wagon({v}): {wrep.errors}")

    # 3. Verify 4x preview images also have zero palette/alpha/pure_black violations
    print("\n=== 4x Previews Verification ===")
    for label, p4 in [
        ("fm-veh-tractor-a_4x.png", tractor_4x_path),
        ("fm-veh-hay-wagon-a_4x.png", wagon_4x_path),
        ("preview_fm_b1_4x.png", preview_4x_path),
    ]:
        rep4 = verify_sprite(p4, allowed_rgb, forbid_pure_black=True)
        print(_format_report(label, rep4))
        if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep4.errors}")


if __name__ == "__main__":
    main()
