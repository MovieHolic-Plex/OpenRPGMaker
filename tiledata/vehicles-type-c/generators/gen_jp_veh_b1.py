#!/usr/bin/env python3
"""WAVE 1B Canonical Type C Orthographic 3/4 Japanese City Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 Japanese city vehicle chassis
(facing right, 100% 0-degree horizontal roof/hood/bed/beltline/sill edges,
generous sunlit flat top roof planes >= 20% height, zero diagonal/isometric skew,
crisp dark-indigo ground contact shadow using ink[0], ZERO #000000):

  1. pieces/jp-veh-keitora-a.png (64x32, 4x2 tiles)
     Iconic Japanese white cab-over Kei-truck (Keitora) facing right.
     Callable: draw_keitora(variant="a")
       - "a": open corrugated flatbed carrying neatly stacked cardboard/produce crates
       - "b": classic blue vinyl tarp cargo lashed with tie-down ropes
       - "c": colorful Japanese farm harvest crates filled with fresh vegetables

  2. pieces/jp-veh-taxi-jp-a.png (80x32, 5x2 tiles)
     Iconic Japanese Tokyo Toyota Crown Comfort boxy 3-box sedan taxi facing right.
     Callable: draw_jp_taxi(variant="a")
       - "a": classic Tokyo bright yellow body + crimson-red waist stripe + white andon sign
       - "b": classic Tokyo emerald-green/teal Kojin/Kokusai livery + gold/cream stripe
       - "c": sleek executive black Crown Comfort (kuro-taku) + chrome trim & warm andon sign

Also saves 4x nearest-neighbor previews:
  - jp-veh-keitora-a_4x.png
  - jp-veh-taxi-jp-a_4x.png
  - preview_jp_b1_4x.png (all 6 variants arranged on Japanese asphalt street)

Verifies every PNG & variant against fable-city.json via objectgen_v2.palette.verify_sprite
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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


def _draw_indigo_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark-indigo grounded contact shadow using ink[0] (#1a1226) + ink[1] tips."""
    ink = R["ink"]
    cv.hline(x0 + 3, x1 - 3, y_top, ink[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
    cv.hline(x0, x1, y_top + 2, ink[0])
    cv.set(x0, y_top + 2, ink[1])
    cv.set(x1, y_top + 2, ink[1])
    cv.hline(x0 + 2, x1 - 2, y_top + 3, ink[0])
    cv.set(x0 + 2, y_top + 3, ink[1])
    cv.set(x1 - 2, y_top + 3, ink[1])


def _draw_kei_steel_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    arch_top: RGBA,
    arch_lip: RGBA,
) -> None:
    """Crisp 9x9 circular dark rubber tire + 12-inch stamped silver kei-truck steelie rim."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]

    # Horizontal sculpted wheel-arch lip directly above dark wheelhouse
    cv.hline(cx - 3, cx + 3, cy - 6, arch_top)
    cv.hline(cx - 4, cx + 4, cy - 5, arch_lip)

    # Recessed 1px dark wheelhouse void above tire
    for dy in range(-4, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, ink[0])

    # 9x9 circular rubber tire (dx,dy in -4..4, r^2 <= 20 -> touches cy + 4 = 26)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                if dy == 4 or dx == 4:
                    c = kuro[0]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[2]  # NW upper rubber tread sheen
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # 5x5 stamped silver kei steel wheel disc with 4 lug holes + dark center hub cap
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, steel[4])
    for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1)]:
        cv.set(cx + sx, cy + sy, cw[5])
    for sx, sy in [(1, 1), (2, 0), (0, 2), (-1, 1)]:
        cv.set(cx + sx, cy + sy, steel[3])
    # Stamped ventilation slots & dark center hub nut
    for sx, sy in [(-1, -2), (1, -2), (-2, 1), (1, 2)]:
        cv.set(cx + sx, cy + sy, steel[2])
    cv.set(cx, cy, kuro[2])


def _draw_crown_taxi_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    flare_top: RGBA,
    flare_lip: RGBA,
) -> None:
    """Crisp 9x9 circular dark rubber tire + classic Crown Comfort multi-spoke silver hubcap."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]

    # Sculpted horizontal fender arch flare right above dark wheelhouse
    cv.hline(cx - 3, cx + 3, cy - 6, flare_top)
    cv.hline(cx - 4, cx + 4, cy - 5, flare_lip)

    # Recessed 1px dark wheel arch void
    for dy in range(-4, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, ink[0])

    # 9x9 circular rubber tire (touches cy + 4 = 26)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                if dy == 4 or dx == 4:
                    c = kuro[0]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[2]
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # Classic Toyota Crown Comfort bright silver/chrome mesh hubcap (5x5 rounded)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, steel[4])
    for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1), (0, 1)]:
        cv.set(cx + sx, cy + sy, cw[5])
    for sx, sy in [(1, 1), (2, 0), (0, 2), (-1, 1)]:
        cv.set(cx + sx, cy + sy, steel[5])
    cv.set(cx - 1, cy - 2, steel[2])
    cv.set(cx + 1, cy + 2, steel[2])
    cv.set(cx, cy, white[6])  # chrome Crown emblem center cap


def draw_keitora(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) iconic Japanese white cab-over Kei-truck facing right.

    Variants:
      - 'a': Open corrugated flatbed carrying neatly stacked cardboard/produce crates
      - 'b': Blue vinyl tarp cargo lashed tightly with tie-down ropes
      - 'c': Colorful farm harvest crates overflowing with fresh green/orange/white veggies
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported keitora variant {variant!r}; expected 'a', 'b', or 'c'")

    R = _get_ramps()
    cv = Canvas(64, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    green = R["green"]
    foliage = R["foliage"]
    cedar = R["cedar"]
    cream = R["cream"]
    floorwood = R["floorwood"]
    straw = R["straw"]

    # 1. Crisp dark-indigo ground contact shadow (y=25..28, x=5..59, ink[0] primary)
    _draw_indigo_contact_shadow(cv, 5, 59, 25, R)

    # 2. Flatbed Interior & Cargo Area (x=5..37) + Torii Headache Rack (x=37..38)
    # 2a. Strictly 0-degree horizontal north flatbed rail (y=11..12, x=6..36)
    cv.hline(6, 36, 11, kawara[2])
    cv.set(5, 12, kawara[2])
    cv.hline(6, 36, 12, white[5])

    # Visible 3/4 interior corrugated steel bed floor (x=6..36, y=13..15)
    for by in (13, 14, 15):
        base_c = cw[3] if by == 13 else (cw[2] if by == 14 else steel[4])
        cv.hline(6, 36, by, base_c)
    # Longitudinal bed-floor corrugation ribs (strictly horizontal!)
    cv.hline(7, 35, 13, white[5])
    cv.hline(7, 35, 14, cw[1])
    cv.hline(7, 35, 15, cw[3])
    cv.vline(5, 12, 15, kawara[2])

    # 2b. Torii (鳥居) white steel cab-guard headache rack right behind cab (x=37..38, y=5..15)
    cv.hline(37, 38, 5, kawara[2])
    cv.vline(37, 6, 15, white[5])
    cv.vline(38, 6, 15, kawara[2])  # dark cab-to-bed separation shadow groove
    for ry in (7, 9, 11, 13):
        cv.set(37, ry, cw[2])

    # 2c. Variant-specific cargo sitting on the 3/4 flatbed (x=7..36)
    if variant == "a":
        # Variant 'a': Rear third (x=7..14) shows open corrugated steel flatbed floor;
        # mid-to-front (x=15..36) carries 2 neatly stacked cardboard/produce cartons!
        # Left medium produce carton (x=15..24, y=9..15)
        cv.hline(16, 24, 9, cedar[1])       # 0-deg horizontal carton north edge
        cv.vline(15, 10, 15, cedar[1])
        cv.hline(16, 24, 10, cream[5])      # sunlit 3/4 top cardboard flap
        cv.hline(16, 24, 11, cream[6])      # center kraft tape strip across top
        cv.hline(16, 24, 12, cedar[6])      # south top bevel
        cv.hline(16, 24, 13, cedar[4])      # vertical south carton wall
        cv.hline(16, 24, 14, cedar[3])
        cv.hline(16, 24, 15, cedar[2])
        # Tiny green farm produce label on medium carton south face
        cv.hline(18, 20, 13, white[5])
        cv.hline(18, 20, 14, green[3])
        cv.vline(24, 10, 15, cedar[2])

        # Right larger stacked cardboard shipping box against cab guard (x=25..36, y=7..15)
        cv.hline(26, 35, 7, cedar[1])       # 0-deg horizontal north edge
        cv.vline(25, 8, 15, cedar[1])
        cv.hline(26, 36, 8, cedar[6])       # sunlit 3/4 top plane
        cv.hline(26, 36, 9, cream[6])       # horizontal packing tape seam
        cv.hline(26, 36, 10, cedar[5])
        cv.hline(26, 36, 11, cream[5])      # crisp south top edge of box
        cv.hline(26, 36, 12, cedar[4])      # vertical south carton face
        cv.hline(26, 36, 13, floorwood[4])
        cv.hline(26, 36, 14, cedar[3])
        cv.hline(26, 36, 15, cedar[2])
        # Crisp red fragile/produce shipping stamp + box seam
        cv.hline(28, 30, 13, red[4])
        cv.set(31, 13, white[5])
        cv.hline(26, 36, 12, cedar[2])      # lid overlap shadow line
        cv.hline(26, 35, 11, cream[5])

    elif variant == "b":
        # Variant 'b': Classic Japanese bright blue waterproof vinyl tarp lashed over cargo (x=8..36, y=7..16)
        cv.hline(9, 35, 7, blue[1])         # strictly 0-deg horizontal north tarp ridge
        cv.set(8, 8, blue[1])
        cv.set(36, 8, blue[1])
        # Sunlit 3/4 blue vinyl tarp top plane (y=8..11) with realistic longitudinal folds
        cv.hline(9, 35, 8, blue[5])
        cv.hline(11, 17, 8, cw[5])          # bright vinyl sheen highlight
        cv.hline(25, 32, 8, cw[5])
        cv.hline(8, 36, 9, blue[4])
        cv.hline(10, 34, 9, blue[5])
        cv.hline(8, 36, 10, blue[3])        # longitudinal tarp crease valley
        cv.hline(8, 36, 11, blue[5])        # crisp horizontal south tarp crown
        # Vertical south tarp side skirt overhanging upper bed rail (y=12..16)
        cv.hline(8, 36, 12, blue[3])
        cv.hline(8, 36, 13, blue[3])
        cv.hline(8, 36, 14, blue[2])
        cv.hline(8, 36, 15, blue[2])
        cv.hline(8, 36, 16, blue[1])
        cv.vline(8, 9, 15, blue[1])
        cv.vline(36, 9, 15, blue[1])
        # Vertical tarp fold highlights
        for fx in (15, 23, 30):
            cv.vline(fx, 12, 15, blue[4])
        # Tan/straw tie-down ropes crossing tarp down to dropside hooks
        for rx in (12, 19, 26, 33):
            cv.vline(rx, 8, 16, straw[4])
            cv.set(rx, 8, straw[5])

    else:
        # Variant 'c': 3 colorful Japanese farm harvest crates overflowing with fresh vegetables (x=8..36)
        # Crate 1 (left, x=8..16, y=9..15): yellow plastic crate with leafy green cabbages
        cv.hline(9, 16, 9, foliage[1])
        cv.hline(9, 16, 10, foliage[5])
        cv.set(10, 10, foliage[6])
        cv.set(14, 10, foliage[6])
        cv.hline(9, 16, 11, foliage[4])
        cv.set(12, 11, foliage[6])
        cv.vline(8, 10, 15, yellow[1])
        cv.hline(9, 16, 12, yellow[5])      # bright yellow crate rim
        cv.hline(9, 16, 13, yellow[3])
        cv.hline(9, 16, 14, yellow[4])
        cv.hline(9, 16, 15, yellow[2])
        for vx in (10, 12, 14):
            cv.set(vx, 13, yellow[1])       # ventilated crate slots

        # Crate 2 (middle, x=17..26, y=8..15): green plastic crate with white daikon radishes & greens
        cv.hline(18, 26, 8, foliage[1])
        cv.hline(18, 26, 9, white[6])
        cv.hline(23, 25, 9, foliage[5])
        cv.hline(18, 26, 10, cw[4])
        cv.hline(19, 22, 10, white[6])
        cv.hline(24, 25, 10, foliage[6])
        cv.vline(17, 9, 15, green[1])
        cv.hline(18, 26, 11, green[4])      # green crate top rim
        cv.hline(18, 26, 12, green[3])
        cv.hline(18, 26, 13, green[2])
        cv.hline(18, 26, 14, green[3])
        cv.hline(18, 26, 15, green[1])
        for vx in (19, 21, 23, 25):
            cv.set(vx, 13, green[0])

        # Crate 3 (right, x=27..36, y=8..15): harvest crate heaped with bright orange carrots / mikan
        cv.hline(28, 35, 8, orange[1])
        cv.hline(28, 36, 9, orange[5])
        cv.set(30, 9, yellow[5])
        cv.set(34, 9, foliage[5])
        cv.hline(28, 36, 10, orange[4])
        cv.set(29, 10, orange[5])
        cv.set(32, 10, orange[5])
        cv.set(35, 10, foliage[4])
        cv.vline(27, 9, 15, cedar[1])
        cv.hline(28, 36, 11, cedar[6])      # crate top rim
        cv.hline(28, 36, 12, cedar[4])
        cv.hline(28, 36, 13, cedar[3])
        cv.hline(28, 36, 14, cedar[4])
        cv.hline(28, 36, 15, cedar[2])
        for vx in (29, 31, 33, 35):
            cv.set(vx, 13, cedar[1])

    # 2d. South Dropside Corrugated White Steel Panel (x=5..37, y=16..20) — 100% 0-degree horizontal!
    if variant != "b":
        cv.hline(6, 37, 16, white[6])       # bright sunlit south bed-rail top lip
    else:
        # Under blue tarp skirt, south rail lip peeks at left & right corners + rope tie points
        cv.hline(6, 7, 16, white[6])
        cv.set(37, 16, white[6])
    cv.set(5, 16, kawara[2])
    cv.hline(6, 37, 17, white[5])
    cv.hline(6, 37, 18, cw[3])              # horizontal stamped dropside corrugation groove
    cv.hline(6, 37, 19, cw[4])
    cv.hline(5, 37, 20, kawara[2])          # strictly horizontal dropside bottom sill
    cv.vline(5, 17, 20, kawara[2])
    cv.vline(37, 17, 20, cw[1])             # front bed hinge seam

    # Rear tailgate vertical latch handle (x=6..7) & 4 external rope tie-down hooks
    cv.vline(6, 16, 19, steel[4])
    cv.set(7, 17, kawara[3])
    for hx in (12, 19, 26, 33):
        cv.set(hx, 18, white[6] if variant != "b" else straw[4])
        cv.set(hx, 19, kawara[3])

    # 2e. Dark Steel Ladder-Frame Chassis, Mid-Ship Battery/Fuel Box & Tailgate Lamps (y=21..23)
    # Rear combination tail/brake/turn lamp tucked under left tailgate (x=5..8, y=21..22)
    cv.set(5, 21, red[3])
    cv.set(6, 21, red[5])
    cv.set(7, 21, orange[4])
    cv.set(8, 21, white[6])
    cv.hline(5, 8, 22, kuro[1])
    # Dark rear mudflap behind rear tire (x=10..11, y=21..24)
    cv.rect(10, 21, 11, 24, kuro[1])
    cv.set(10, 24, steel[4])

    # Exposed horizontal dark steel ladder-frame rail under flatbed (x=12..38, y=21..22)
    cv.hline(12, 38, 21, kuro[2])
    cv.hline(12, 38, 22, steel[1])

    # Mid-chassis battery & fuel/tool box between rear and front axles (x=24..34, y=21..23)
    cv.rect(24, 21, 34, 23, steel[1])
    cv.hline(25, 33, 21, steel[4])
    cv.hline(25, 33, 22, steel[3])
    cv.hline(28, 30, 22, cw[5])             # silver battery cover latch
    cv.hline(25, 33, 23, kuro[1])

    # 3. Flat-Nosed White Cab-Over Cabin on Right (x=39..59)
    # 3a. Clearly Visible Flat Horizontal 3/4 Cab Roof Plane (y=3..9, x=39..53 -> 7px tall = 29% height!)
    # Small roof pillar radio antenna tip (x=51..52, y=2)
    cv.set(51, 2, steel[3])
    cv.set(52, 2, steel[4])

    cv.hline(40, 52, 3, kawara[2])          # strictly 0-deg horizontal north roof outline
    cv.set(39, 4, kawara[2])
    cv.set(53, 4, kawara[2])
    cv.hline(40, 52, 4, white[6])           # bright NW sunlit roof crown
    cv.hline(39, 53, 5, white[5])
    cv.set(39, 5, kawara[3])
    cv.hline(39, 53, 6, white[5])
    cv.hline(41, 51, 6, cw[4])              # longitudinal stamped kei roof stiffening rib
    cv.hline(39, 53, 7, white[5])
    cv.hline(39, 53, 8, cw[3])              # longitudinal rain-gutter drip channel
    cv.hline(39, 53, 9, white[6])           # strictly 0-deg horizontal bright south roof eave!

    # 3b. Side Cab Door Window (drawn before A-pillar so A-pillar bevel stays razor-clean)
    cv.vline(39, 10, 21, kawara[3])
    cv.vline(40, 10, 14, white[5])
    max_x_at_row = {10: 52, 11: 53, 12: 53, 13: 54, 14: 54}
    for wy in range(10, 15):
        for wx in range(41, max_x_at_row[wy] + 1):
            if wy == 10:
                cv.set(wx, wy, kuro[1])      # upper rubber window channel
            else:
                g = glass[0] if wy <= 11 else (glass[1] if wy <= 13 else glass[2])
                cv.set(wx, wy, g)
    cv.vline(41, 10, 14, kuro[1])

    # 45-degree pale-cyan sky reflection on side cab window
    for d in range(4):
        cv.set(44 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(45 + d, 14 - d, glass[4])
    cv.set(49, 13, glass[3])
    cv.set(50, 12, glass[3])

    # 3c. Steep Top-Edge Blue-Tinted 3/4 Front Windshield (x=54..57, y=4..13) — ZERO isometric skew!
    ws_top = {54: 4, 55: 6, 56: 8, 57: 10}
    for wx, wy0 in ws_top.items():
        cv.set(wx, wy0, kawara[2])
        if wy0 > 4:
            cv.set(wx, wy0 - 1, kawara[2])
        cv.vline(wx, wy0 + 1, 13, glass[1])

    # Crisp diagonal pale-cyan sky reflection across steep 3/4 cab-over windshield
    cv.vline(54, 6, 9, glass[6])
    cv.vline(55, 8, 11, glass[5])
    cv.vline(56, 10, 12, glass[4])
    # Dark front wiper blade & cowl at windshield base (x=57, y=11..13)
    cv.vline(57, 11, 13, kuro[1])

    # Continuous steep white cab-over A-pillar sloping from south roof eave (53,9) to (56,15)
    a_pillar = [
        (53, 9),
        (53, 10),
        (54, 11),
        (54, 12),
        (55, 13),
        (55, 14),
        (56, 15),
    ]
    for ax, ay in a_pillar:
        cv.set(ax, ay, white[6])
        if ay <= 14:
            cv.set(ax - 1 if ay in (11, 13) else ax, ay, cw[4] if ay in (10, 12, 14) else white[6])
    # Keep crisp 2px pillar separation between side glass and front windshield
    cv.set(53, 10, white[6])
    cv.set(53, 11, cw[4])
    cv.set(54, 11, white[6])
    cv.set(54, 12, white[6])
    cv.set(54, 13, cw[4])
    cv.set(55, 13, white[6])
    cv.set(55, 14, white[6])

    # Upright black kei-truck side mirror tucked cleanly at front lower window corner (x=51..52, y=12..14)
    cv.rect(51, 12, 52, 14, kuro[1])
    cv.vline(51, 12, 13, steel[5])          # mirror glass edge glint
    cv.set(53, 14, kuro[2])                 # mirror arm mount on A-pillar base

    # Strictly 0-deg horizontal cab beltline & short front nose cowl (y=13..15)
    cv.hline(57, 58, 12, kawara[2])
    cv.hline(57, 58, 13, white[6])          # short flat-nosed front top brow!
    cv.set(59, 13, kawara[2])
    cv.hline(56, 58, 14, white[5])
    cv.set(59, 14, kawara[2])
    cv.hline(39, 58, 15, white[6])          # strictly horizontal cab beltline + front nose ridge
    cv.set(59, 15, kawara[2])

    # White cab door & lower body sheet metal (y=16..22, x=39..58)
    cv.hline(40, 57, 16, white[5])
    cv.hline(40, 57, 17, cw[4])
    cv.hline(40, 57, 18, cw[3])
    cv.hline(40, 57, 19, cw[2])
    cv.hline(40, 56, 20, cw[2])
    cv.hline(40, 56, 21, cw[1])
    cv.hline(39, 56, 22, kawara[2])         # strictly 0-deg horizontal cab bottom sill

    # Cab door shutlines, black recessed flap handle & amber fender turn repeater
    cv.vline(41, 16, 21, cw[2])             # rear door seam
    cv.vline(54, 16, 20, cw[2])             # front door seam
    cv.hline(43, 44, 16, steel[5])          # door handle bar
    cv.hline(43, 44, 17, kuro[1])           # handle recess
    cv.set(55, 17, orange[4])               # side amber repeater
    # Dark recessed footstep pocket behind front wheel (x=41..43, y=20..21)
    cv.rect(41, 20, 43, 21, kuro[1])
    cv.hline(41, 43, 21, steel[4])

    # 3d. Vertical Right-Facing Flat Front Face: Headlamp, Grille & Kei Yellow-Plate Bumper (x=56..59)
    # Amber front corner turn lamp + bright square halogen headlamp (y=16..18)
    cv.set(56, 16, orange[5])
    cv.set(56, 17, orange[4])
    cv.hline(57, 58, 16, white[6])
    cv.set(57, 17, glass[5])
    cv.set(58, 17, glass[6])
    cv.vline(59, 16, 18, kawara[2])
    # Front cooling air-intake slot (y=18)
    cv.hline(57, 58, 18, kuro[1])
    cv.set(57, 18, steel[3])

    # Rugged dark resin/steel kei front bumper (x=56..59, y=19..22) + iconic yellow Kei license plate!
    cv.hline(56, 59, 19, steel[3])
    cv.rect(56, 20, 59, 21, kuro[2])
    cv.hline(56, 58, 22, kuro[1])
    cv.set(59, 22, ink[1])
    # Iconic Japanese Kei-car yellow front license plate accent on right bumper nose
    cv.set(59, 20, yellow[5])
    cv.set(59, 21, yellow[4])

    # 4. Two Crisp 9x9 Kei-Truck Steel Wheels on Horizontal Axle Line (cx=16 & cx=49, cy=22 -> ground y=26)
    _draw_kei_steel_wheel(cv, 16, 22, R, arch_top=steel[3], arch_lip=kuro[1])
    _draw_kei_steel_wheel(cv, 49, 22, R, arch_top=white[5], arch_lip=cw[2])

    return cv.im


def draw_jp_taxi(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) iconic Japanese Tokyo Toyota Crown Comfort boxy sedan taxi facing right.

    Variants:
      - 'a': Classic Tokyo bright yellow body + bold crimson-red waist stripe + white andon sign
      - 'b': Classic Tokyo green/teal Kojin/Kokusai body + golden-cream waist stripe + white andon sign
      - 'c': Sleek black Crown Comfort (executive kuro-taku) + silver-chrome trim + warm andon sign
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported jp_taxi variant {variant!r}; expected 'a', 'b', or 'c'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    teal = R["teal"]
    green = R["green"]
    cha = R["cha"]

    # Livery palette selection per variant (100% locked fable-city.json ramps)
    if variant == "a":
        # Classic Tokyo Yellow Taxi (Nihon Kotsu / Daiwa Four-Company yellow + crimson-red waist stripe)
        out_n = cha[2]            # warm dark amber-brown sel-out contour (#5a2e33)
        out_low = cha[1]          # deep lower sill contour (#3d1f30)
        top_spec = cream[6]       # sunlit horizontal roof/hood/trunk eave specular (#faf3dc)
        top_bright = yellow[5]    # bright sunlit roof/hood crown (#f8eca0)
        top_mid = yellow[4]       # main sunlit top plane (#ecd060)
        top_shade = yellow[3]     # east/seam falloff (#d4ac38)
        top_seam = yellow[2]      # drip-molding & hood crease (#aa8024)
        side_up = yellow[4]       # upper door shoulder below beltline
        side_mid = yellow[3]      # mid door panel
        side_low = yellow[2]      # lower door panel above rocker
        shut_col = yellow[1]      # vertical door shutline
        stripe_hi = red[5]        # crimson waist stripe top glint
        stripe_core = red[3]      # bold crimson-red waist stripe (#b84434)
        stripe_seam = red[1]      # door shutline across red stripe
        andon_top = white[6]
        andon_face = white[5]
        andon_crest = red[4]      # red Tokyo taxi company emblem dot on white andon lantern
        belt_trim = steel[5]
    elif variant == "b":
        # Classic Green/Teal Tokyo Taxi (Tokyo Musen / Kojin / Kokusai emerald-teal + yellow-cream stripe)
        out_n = teal[1]           # deep emerald-teal sel-out contour (#144a50)
        out_low = teal[0]         # dark lower sill (#0c2a34)
        top_spec = teal[5]        # sunlit mint-teal specular eave (#a4dcc0)
        top_bright = teal[4]      # bright sunlit emerald-teal crown (#6cbca0)
        top_mid = teal[3]         # main sunlit top plane (#3c9888)
        top_shade = green[3]      # rich emerald mid-top (#3c9858)
        top_seam = teal[2]        # drip-molding & hood crease (#20706c)
        side_up = teal[4]
        side_mid = green[3]
        side_low = teal[2]
        shut_col = teal[1]
        stripe_hi = cream[6]      # crisp cream-white pinstripe highlight
        stripe_core = yellow[4]   # golden-yellow waist band
        stripe_seam = yellow[2]
        andon_top = white[6]
        andon_face = cream[6]
        andon_crest = green[3]
        belt_trim = cw[4]
    else:
        # Sleek Black Toyota Crown Comfort (Executive Tokyo Kuro-Taku + gleaming chrome trim)
        out_n = kuro[1]           # obsidian sel-out contour (#201e30)
        out_low = kuro[0]         # deep sill (#14121f)
        top_spec = kuro[6]        # crisp metallic lacquer highlight on horizontal eaves (#949aa2)
        top_bright = kuro[5]      # sunlit horizontal black roof/hood sheen (#727685)
        top_mid = kuro[4]         # main horizontal top plane (#575a6c)
        top_shade = kuro[3]       # top plane falloff (#414257)
        top_seam = kuro[2]        # subtle drip-molding / hood crease (#2f2e42)
        side_up = kuro[4]         # upper door specular roll
        side_mid = kuro[2]        # deep glossy black door body
        side_low = kuro[1]        # lower door shadow
        shut_col = kuro[0]
        stripe_hi = cw[5]         # executive chrome waist/molding glint
        stripe_core = steel[4]    # sleek chrome-silver waist molding
        stripe_seam = steel[2]
        andon_top = white[6]
        andon_face = yellow[5]    # warm glowing lantern on executive black roof
        andon_crest = orange[4]
        belt_trim = cw[5]

    # 1. Crisp dark-indigo ground contact shadow (y=25..28, x=9..71, ink[0] primary)
    _draw_indigo_contact_shadow(cv, 9, 71, 25, R)
    cv.hline(14, 66, 29, ink[0])
    cv.set(14, 29, ink[1])
    cv.set(66, 29, ink[1])

    # 2. Clearly Visible Flat Horizontal 3/4 Roof Plane (y=4..10, x=23..49 -> 7px = 30.4% height!)
    # Strictly 0-degree horizontal north roof outline (y=4)
    cv.hline(24, 48, 4, out_n)
    cv.set(23, 5, out_n)
    cv.set(49, 5, out_n)

    # Sunlit flat horizontal roof sheet metal (y=5..9)
    cv.hline(24, 48, 5, top_spec)
    cv.hline(23, 49, 6, top_bright)
    cv.hline(23, 49, 7, top_mid)
    cv.hline(23, 49, 8, top_shade)
    cv.hline(23, 49, 9, top_seam)           # horizontal longitudinal roof drip channel
    # Strictly 0-degree horizontal bright south roof eave (y=10)
    cv.hline(23, 49, 10, top_spec)

    # Iconic Japanese Taxi Roof Lantern (`行灯` Andon Sign) perched ON TOP of 3/4 roof (x=33..41, y=2..7)
    cv.hline(35, 39, 2, kawara[1])          # 0-deg horizontal lantern top bezel
    cv.set(34, 3, kawara[1])
    cv.set(40, 3, kawara[1])
    cv.hline(35, 39, 3, andon_top)          # glowing lantern crown
    cv.set(33, 4, kawara[1])
    cv.set(41, 4, kawara[1])
    cv.hline(34, 40, 4, andon_face)         # glowing front/side lantern face
    cv.set(36, 4, andon_crest)              # company crest emblem in center of andon
    cv.set(37, 4, andon_crest)
    cv.set(38, 4, andon_top)
    cv.set(33, 5, kuro[1])
    cv.set(41, 5, kuro[1])
    cv.hline(34, 40, 5, andon_face)
    cv.hline(34, 40, 6, kuro[1])            # rubber mounting pedestal inside roof plane
    cv.hline(34, 40, 7, top_seam)           # 1px contact shadow cast onto sunlit 3/4 roof

    # 3. Formal Upright Boxy Rear 3/4 Backlight (x=18..22, y=5..11) + Flat 3-Box Trunk Deck (x=9..20, y=10..15)
    rear_glass_top = [(22, 5), (21, 6), (20, 7), (19, 8), (18, 9)]
    for gx, gy in rear_glass_top:
        cv.set(gx, gy, out_n)
        if gy + 1 <= 11:
            cv.vline(gx, gy + 1, 11, glass[1])
    cv.vline(22, 6, 10, glass[2])
    cv.set(21, 7, glass[5])
    cv.set(20, 8, glass[5])
    cv.set(20, 9, glass[3])

    # Strictly horizontal boxy 3/4 trunk deck on left (x=9..20, y=10..15)
    cv.hline(11, 18, 10, out_n)             # 0-deg horizontal north trunk edge
    cv.set(10, 11, out_n)
    cv.hline(11, 19, 11, top_spec)
    cv.set(9, 12, out_n)
    cv.hline(10, 19, 12, top_bright)
    cv.hline(12, 18, 12, top_seam)          # horizontal trunk lid panel seam
    cv.set(9, 13, out_n)
    cv.hline(10, 19, 13, top_mid)
    cv.set(9, 14, out_n)
    cv.hline(10, 19, 14, top_shade)
    cv.set(9, 15, out_n)
    cv.hline(10, 19, 15, top_spec)          # 0-deg horizontal south trunk crest highlight

    # 4. Steep Front 3/4 Windshield (x=50..54, y=5..14) + Long Flat 3/4 Hood (x=54..70, y=10..15)
    ws_north = [(50, 5), (51, 6), (52, 7), (53, 8), (54, 9)]
    for wx, wy in ws_north:
        cv.set(wx, wy, out_n)
    for wx in range(50, 55):
        y_top = 5 + (wx - 50) + 1
        y_bot = min(14, 10 + (wx - 49))
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[1])

    # Pale-cyan sky reflection across steep 3/4 windshield + red 空車 (vacant) LED sign at base!
    for wx, wy in [(50, 7), (51, 8), (52, 9), (53, 10)]:
        cv.set(wx, wy, glass[6])
        if wy + 1 <= 13:
            cv.set(wx, wy + 1, glass[4])
    cv.vline(54, 10, 13, kuro[1])           # dark wiper cowl at windshield base
    cv.set(53, 13, red[5])                  # glowing red 空車 (vacant taxi) dashboard sign!

    # Long Boxy Flat Horizontal 3/4 Hood Top Plane (x=54..70, y=10..15) — 0-degree horizontal!
    cv.hline(55, 67, 10, out_n)             # strictly 0-deg horizontal north hood outline
    cv.set(68, 11, out_n)
    cv.hline(55, 67, 11, top_spec)
    cv.set(69, 12, out_n)
    cv.hline(55, 68, 12, top_bright)
    cv.hline(57, 65, 12, top_spec)          # sunlit NW hood crown
    cv.set(70, 13, out_n)
    cv.hline(55, 69, 13, top_mid)
    cv.hline(57, 67, 13, top_seam)          # classic horizontal Crown Comfort center hood crease
    cv.set(70, 14, out_n)
    cv.hline(55, 69, 14, top_shade)
    cv.set(70, 15, out_n)
    cv.hline(54, 69, 15, top_spec)          # strictly 0-deg horizontal south hood-fender crest

    # Signature Japanese Chrome Fender Mirrors (`フェンダーミラー`) on Front Hood Wings (x=63..65)!
    # Far-side north fender mirror peeking above north hood edge (x=64..65, y=8..9)
    cv.set(64, 8, kuro[1])
    cv.set(65, 8, steel[4])
    cv.set(64, 9, kuro[2])
    # Near-side south chrome fender mirror mounted on front hood fender crest (x=63..64, y=13..15)
    cv.set(63, 13, white[6])
    cv.set(64, 13, steel[5])
    cv.set(63, 14, steel[3])
    cv.set(64, 14, kuro[1])
    cv.set(63, 15, kuro[1])

    # 5. Formal Upright Side Greenhouse Windows (x=20..53, y=11..14)
    for wy in range(11, 15):
        x_left = 23 - (wy - 11)
        x_right = 49 + (wy - 11)
        base_g = glass[0] if wy <= 12 else (glass[1] if wy == 13 else glass[2])
        cv.hline(x_left, x_right, wy, base_g)

    # Re-assert crisp continuous C-pillar (left) & A-pillar (right) over side window edges!
    for step in range(5):
        cx_p = 23 - step
        cy_p = 10 + step
        cv.set(cx_p, cy_p, top_spec)
        if step < 4:
            cv.set(cx_p + 1, cy_p, top_mid)
        ax_p = 49 + step
        ay_p = 10 + step
        cv.set(ax_p, ay_p, top_spec)
        if step < 4:
            cv.set(ax_p - 1 if step > 0 else ax_p, ay_p + 1 if step == 0 else ay_p, glass[0] if step > 0 else top_shade)
    for step in range(6):
        ax = 49 + step
        ay = 10 + step
        cv.set(ax, ay, top_spec)
        if step < 5:
            cv.set(ax + 1, ay + 1, top_spec)
            cv.set(ax, ay + 1, top_shade)
    # Restore red 空車 sign pixel inside lower front windshield corner
    cv.set(53, 13, red[5])

    # Chrome upper window frame molding under roof eave (y=11) + upright B-pillar & rear quarter bar
    cv.hline(24, 48, 11, kuro[1])
    cv.vline(25, 11, 14, kuro[1])           # rear passenger quarter window bar
    cv.vline(36, 11, 14, kuro[1])           # upright B-pillar
    cv.vline(37, 11, 14, steel[3])

    # Subtle Japanese taxi white lace seat-cover headrest hints inside rear & front cabin!
    cv.hline(26, 27, 13, white[5])
    cv.set(26, 14, cw[3])
    cv.set(39, 13, white[5])

    # Crisp 45-degree pale-cyan sky glints across rear & front side glass
    for d in range(3):
        cv.set(29 + d, 14 - d, glass[5])
        cv.set(30 + d, 14 - d, glass[3])
    for d in range(4):
        cv.set(42 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(43 + d, 14 - d, glass[4])

    # Strictly 0-degree horizontal chrome window beltline trim (y=15, x=20..53)
    cv.hline(20, 53, 15, belt_trim)

    # 6. Boxy 3-Box Side Body, Signature Continuous Waist Stripe, Chrome Front Grille & Bumpers (y=16..22)
    cv.hline(10, 69, 16, side_up)
    cv.hline(10, 69, 17, side_mid)
    # Signature 0-degree horizontal continuous Tokyo taxi waist stripe (y=18)
    if variant == "a":
        cv.hline(12, 66, 18, red[3])        # bold continuous crimson-red Nihon Kotsu/Four-Taxi waist band!
        cv.hline(26, 36, 18, red[4])        # subtle sunlit door-center crimson sheen
        cv.hline(38, 52, 18, red[4])
    elif variant == "b":
        cv.hline(12, 66, 18, yellow[4])     # bold continuous golden-yellow Kojin/Kokusai waist band!
        cv.hline(26, 36, 18, yellow[5])
        cv.hline(38, 52, 18, yellow[5])
    else:
        cv.hline(11, 68, 17, stripe_hi)     # crisp silver-chrome waist molding on executive black taxi
        cv.hline(12, 67, 18, side_mid)
    cv.hline(10, 69, 19, side_mid if variant != "c" else kuro[2])
    cv.hline(10, 69, 20, side_low)
    # Horizontal lower protective rub strip & chrome rocker trim (y=20..21)
    if variant == "c":
        cv.hline(26, 52, 20, stripe_hi)     # gleaming chrome lower door molding on black Crown Comfort
        cv.hline(10, 69, 21, kuro[1])
    else:
        cv.hline(26, 52, 20, kuro[2])       # classic Crown Comfort black side rub-strip molding
        cv.hline(10, 69, 21, side_low)
    # Strictly 0-degree horizontal bottom chassis sill (y=22)
    cv.hline(10, 69, 22, out_low)
    cv.hline(26, 52, 22, kuro[1])

    # Vertical door shutlines (rear door x=25, B-pillar x=37, front fender x=53)
    for dx_s in (25, 37, 53):
        cv.vline(dx_s, 16, 17, shut_col)
        cv.set(dx_s, 18, stripe_seam if variant in ("a", "b") else shut_col)
        cv.vline(dx_s, 19, 21, shut_col)

    # Chrome pull door handles on rear passenger auto-door & driver door
    cv.hline(27, 29, 16, white[6])
    cv.hline(27, 29, 17, shut_col)
    cv.hline(39, 41, 16, white[6])
    cv.hline(39, 41, 17, shut_col)
    # Tiny amber side turn repeater on front fender behind wheel arch (x=61, y=17)
    cv.set(61, 17, orange[4])

    # Left-Edge Vertical Rear Combination Taillights & Protruding Rear Bumper (x=8..13, y=16..22)
    cv.vline(9, 16, 18, out_n)
    cv.hline(9, 11, 16, orange[4])          # top amber turn lens
    cv.hline(9, 11, 17, red[4])             # mid crimson brake lens
    cv.set(10, 17, red[5])
    cv.hline(9, 11, 18, white[5])           # lower white reverse bar
    # Protruding Crown Comfort black/chrome rear bumper (x=8..13, y=19..22)
    cv.hline(8, 13, 19, steel[5])           # chrome upper bumper molding
    cv.rect(8, 20, 13, 21, kuro[2])
    cv.set(8, 20, kuro[1])
    cv.hline(9, 13, 22, kuro[0])
    cv.set(11, 22, steel[4])                # tailpipe tip

    # Right-Edge Vertical Front Face: Chrome Crown Grille, Headlamp, Amber Corner & Bumper (x=67..71)
    # Wrap-around amber corner turn signal (x=67..68, y=16..17)
    cv.hline(67, 68, 16, orange[5])
    cv.hline(67, 68, 17, orange[4])
    # Rectangular crystal halogen headlamp (x=69..70, y=16..17)
    cv.set(69, 16, white[6])
    cv.set(69, 17, glass[6])
    # Formal upright chrome Crown Comfort radiator grille on right nose (x=70..71, y=16..18)
    cv.set(70, 16, white[6])
    cv.set(70, 17, steel[5])
    cv.set(70, 18, steel[6])
    cv.vline(71, 16, 18, steel[3])
    cv.hline(67, 69, 18, side_up)

    # Protruding front bumper with upper chrome trim & dark resin impact beam (x=67..71, y=19..22)
    cv.hline(67, 71, 19, steel[5])          # gleaming chrome bumper top bar
    cv.set(71, 19, white[6])
    cv.rect(67, 20, 71, 21, kuro[2])
    cv.hline(67, 70, 22, kuro[1])
    cv.set(71, 22, ink[1])
    # Commercial green Japanese taxi license plate accent on front bumper nose
    cv.set(71, 20, green[3])
    cv.set(71, 21, green[2])

    # 7. Two Crisp 9x9 Tires with Silver Multi-Spoke Crown Hubcaps (cx=21 & cx=58, cy=22 -> ground y=26)
    _draw_crown_taxi_wheel(cv, 21, 22, R, flare_top=side_up, flare_lip=shut_col)
    _draw_crown_taxi_wheel(cv, 58, 22, R, flare_top=side_up, flare_lip=shut_col)

    return cv.im


def build_asphalt_preview_1x() -> Image.Image:
    """Compose all 6 variants (keitora a/b/c + jp_taxi a/b/c) on a Japanese asphalt street (1x)."""
    R = _get_ramps()
    asphalt = R["asphalt"]
    tarmac = R["tarmac"]
    pavement = R["pavement"]
    lane = R["lane"]
    white = R["white"]
    yellow = R["yellow"]

    # 16px tile-aligned 1x road canvas: 272x96 (17x6 tiles -> 1088x384 at 4x)
    w, h = 272, 96
    cv = Canvas(w, h)

    # Top sidewalk curb & concrete apron (y=0..11)
    cv.rect(0, 0, w - 1, 7, pavement[4])
    for x in range(0, w, 16):
        cv.vline(x, 0, 7, pavement[3])
    cv.hline(0, w - 1, 8, pavement[5])      # bright curb edge
    cv.hline(0, w - 1, 9, pavement[2])      # vertical curb drop
    cv.hline(0, w - 1, 10, asphalt[1])      # gutter shadow

    # Textured two-lane Japanese asphalt roadway (y=11..91)
    for y in range(11, 92):
        base = tarmac[2] if (y % 4 != 0) else tarmac[3]
        cv.hline(0, w - 1, y, base)
        # Subtle staggered aggregate speckles using locked tarmac/asphalt tones
        for x in range((y * 7) % 11, w, 13):
            cv.set(x, y, tarmac[1] if (x + y) % 2 == 0 else tarmac[4])

    # Japanese white outer shoulder lines (y=13 & y=89)
    cv.hline(0, w - 1, 13, lane[5])
    cv.hline(0, w - 1, 89, lane[5])

    # Dashed white center lane divider between top Keitora lane and bottom Taxi lane (y=50..51)
    for x in range(10, w - 10, 28):
        cv.rect(x, 50, min(w - 8, x + 15), 51, white[5])
        cv.hline(x, min(w - 8, x + 15), 51, lane[4])

    # Bottom curb edge (y=92..95)
    cv.hline(0, w - 1, 92, pavement[5])
    cv.rect(0, 93, w - 1, 95, pavement[3])
    # Subtle yellow tactile paving block accents along top sidewalk
    for x in range(12, w - 12, 32):
        cv.rect(x, 3, x + 7, 5, yellow[4])

    road = cv.im
    # Top lane (y=15): Keitora variants a, b, c (each 64x32)
    for idx, var in enumerate(("a", "b", "c")):
        sp = draw_keitora(variant=var)
        road.alpha_composite(sp, (14 + idx * 86, 15))

    # Bottom lane (y=56): Tokyo Taxi variants a, b, c (each 80x32)
    for idx, var in enumerate(("a", "b", "c")):
        sp = draw_jp_taxi(variant=var)
        road.alpha_composite(sp, (8 + idx * 88, 56))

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
    keitora_a = draw_keitora("a")
    taxi_a = draw_jp_taxi("a")

    keitora_1x_path = pieces_dir / "jp-veh-keitora-a.png"
    taxi_1x_path = pieces_dir / "jp-veh-taxi-jp-a.png"
    keitora_4x_path = out_dir / "jp-veh-keitora-a_4x.png"
    taxi_4x_path = out_dir / "jp-veh-taxi-jp-a_4x.png"
    preview_4x_path = out_dir / "preview_jp_b1_4x.png"

    assert keitora_a.size == (64, 32), f"Expected (64, 32), got {keitora_a.size}"
    assert taxi_a.size == (80, 32), f"Expected (80, 32), got {taxi_a.size}"

    keitora_a.save(keitora_1x_path)
    taxi_a.save(taxi_1x_path)
    keitora_a.resize((64 * 4, 32 * 4), Image.Resampling.NEAREST).save(keitora_4x_path)
    taxi_a.resize((80 * 4, 32 * 4), Image.Resampling.NEAREST).save(taxi_4x_path)

    preview_1x = build_asphalt_preview_1x()
    preview_1x.resize((preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST).save(
        preview_4x_path
    )

    print("=== Primary Canonical Pieces ===")
    for label, path, uclass in [
        ("pieces/jp-veh-keitora-a.png", keitora_1x_path, "car-side"),
        ("pieces/jp-veh-taxi-jp-a.png", taxi_1x_path, "truck-side"),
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

    # 2. Verify ALL 6 variants (keitora a/b/c + jp_taxi a/b/c) via verify_sprite
    print("\n=== All 6 Variants Verification (a/b/c) ===")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for v in ("a", "b", "c"):
            kp = tmp_dir / f"jp-veh-keitora-{v}.png"
            draw_keitora(v).save(kp)
            krep = verify_sprite(
                kp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="car-side",
                check_craft=True,
            )
            print(_format_report(f"keitora(variant={v!r})", krep))
            if not krep.ok or krep.palette_violations or krep.alpha_violations or krep.pure_black_pixels:
                raise SystemExit(f"Verification failed for keitora({v}): {krep.errors}")

        for v in ("a", "b", "c"):
            tp = tmp_dir / f"jp-veh-taxi-jp-{v}.png"
            draw_jp_taxi(v).save(tp)
            trep = verify_sprite(
                tp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="truck-side",
                check_craft=True,
            )
            print(_format_report(f"jp_taxi(variant={v!r})", trep))
            if not trep.ok or trep.palette_violations or trep.alpha_violations or trep.pure_black_pixels:
                raise SystemExit(f"Verification failed for jp_taxi({v}): {trep.errors}")

    # 3. Verify 4x preview images also have zero palette/alpha/pure_black violations
    print("\n=== 4x Previews Verification ===")
    for label, p4 in [
        ("jp-veh-keitora-a_4x.png", keitora_4x_path),
        ("jp-veh-taxi-jp-a_4x.png", taxi_4x_path),
        ("preview_jp_b1_4x.png", preview_4x_path),
    ]:
        rep4 = verify_sprite(p4, allowed_rgb, forbid_pure_black=True)
        print(_format_report(label, rep4))
        if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep4.errors}")


if __name__ == "__main__":
    main()
