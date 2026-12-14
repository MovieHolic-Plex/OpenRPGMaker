#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Sky-Island Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 sky_island vehicle chassis (4 variants total),
locked 100% to harness/object-gen-v2/palettes/sky-island.json:
  - Facing right (+x), 100% 0-degree horizontal deck/keel/envelope centerline (ZERO skew)
  - Generous sunlit 3/4 top deck / upper envelope curvature (>= 24% skiff, >= 22% dirigible)
  - Crisp dark grounded contact shadow using palette darkest ink[0] (#0c1727), ZERO #000000
  - Binary alpha (0 or 255), pv=0, av=0, blk=0

Chassis & Variants:
  1. si-veh-cloud-skiff (80x32, 5x2 tiles) — draw_cloud_skiff(variant="a"|"b")
     - "a": Sleek sky-island docked wooden & brass cloud-skiff cruiser facing right —
            broad sunlit 3/4 teak deck (>= 24% height) with brass helm wheel & glowing
            cyan aether crystal engine core in stern, azure-and-gold trimmed hull,
            folded side stabilizer fins, crisp contact shadow on dock deck.
     - "b": Sky-courier cargo skiff with canvas-covered aether supply crates on deck,
            copper hull plating, rear brass twin-propeller housing.

  2. si-veh-sky-dirigible (96x48, 6x3 tiles) — draw_sky_dirigible(variant="a"|"b")
     - "a": Moored ivory-and-sky-blue passenger balloon airship dirigible facing right —
            full sunlit 3/4 ribbed cream envelope with azure gold-trimmed stripe & tail fins,
            suspended mahogany gondola cabin with brass portholes & glowing aether thruster
            below, grounded dock shadow.
     - "b": Sky-citadel expedition corvette airship — crimson-and-brass armored envelope
            with copper strapping, twin side propeller pods, observation bridge gondola.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


def _draw_dock_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    rows: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark celeste-indigo grounded contact shadow using ink[0..2] — ZERO #000000."""
    ink = R["ink"]
    for dy in range(rows):
        y = y_top + dy
        inset = abs(dy - (rows // 2)) * 2 + (1 if dy == rows - 1 else 0)
        lx = x0 + inset
        rx = x1 - inset
        if lx > rx:
            continue
        cv.hline(lx, rx, y, ink[0])
        # Feathered penumbra tips using ink[1] and ink[2]
        cv.set(lx, y, ink[2] if dy in (0, rows - 1) else ink[1])
        cv.set(rx, y, ink[2] if dy in (0, rows - 1) else ink[1])
        if rx - lx >= 4:
            cv.set(lx + 1, y, ink[1])
            cv.set(rx - 1, y, ink[1])


# ==============================================================================
# 1. CLOUD SKIFF CHASSIS — 80x32 (5x2 tiles), facing right (+x)
# ==============================================================================


def _skiff_deck_x_bounds(y: int) -> tuple[int, int]:
    """Return horizontal (x_left, x_right) bounds for the broad sunlit 3/4 teak deck (y=6..15).

    10px tall flat-horizontal 3/4 deck band (31.25% of 32px canvas height, >= 24% rule).
    Far gunwale curves smoothly forward to the sharp prow tip (y=11, x=77), and the near
    gunwale (y=14..15) meets the continuous raked bow stem without any gap above y=16.
    """
    table = {
        6: (11, 66),
        7: (9, 70),
        8: (8, 73),
        9: (7, 75),
        10: (7, 77),
        11: (7, 77),
        12: (7, 76),
        13: (8, 76),
        14: (8, 75),
        15: (8, 75),
    }
    return table[y]


def _skiff_hull_x_bounds(y: int) -> tuple[int, int]:
    """Return horizontal (x_left, x_right) bounds for orthographic side hull (y=16..26)."""
    table = {
        16: (8, 74),
        17: (8, 73),
        18: (9, 71),
        19: (9, 69),
        20: (10, 67),
        21: (10, 65),
        22: (11, 63),
        23: (12, 61),
        24: (13, 59),
        25: (15, 56),
        26: (17, 53),
    }
    return table[y]


def _draw_skiff_teak_deck(cv: Canvas, R: dict[str, list[RGBA]], variant: str) -> None:
    """Broad sunlit 3/4 teak wood deck (y=6..15, 10px = 31.25% height) + brass coaming rails."""
    cha = R["cha"]
    orange = R["orange"]
    yellow = R["yellow"]

    # Fill deck plank interior (y=6..15)
    for y in range(6, 16):
        xl, xr = _skiff_deck_x_bounds(y)
        if y == 6:
            # Far (north) raised gunwale sel-out in warm dark teak/bronze
            cv.hline(xl, xr, y, cha[2])
            for rx in range(xl + 4, xr - 2, 8):
                cv.set(rx, y, orange[3])
        elif y == 7:
            # Sunlit far brass & teak gunwale cap rail
            cv.hline(xl, xr, y, orange[4])
            for rx in range(xl + 2, xr - 1, 6):
                cv.set(rx, y, yellow[5])
                cv.set(rx + 1, y, orange[5])
            cv.set(xl, y, cha[2])
            cv.set(xr, y, orange[3])
        elif y == 15:
            # Near (south) gleaming dead-horizontal brass rub-rail / gunwale lip
            cv.hline(xl, xr, y, orange[4])
            for rx in range(xl + 3, xr - 2, 5):
                cv.set(rx, y, orange[5])
                if rx % 10 == 3:
                    cv.set(rx + 1, y, yellow[5])
            cv.set(xl, y, orange[2])
            cv.set(xr - 1, y, orange[5])
            cv.set(xr, y, orange[3])
        else:
            # Interior 3/4 long horizontal ship-teak planks (y=8..14)
            is_seam_row = y in (10, 13)
            for x in range(xl + 2, xr - 2):
                if y == 8:
                    # Subtle inner coaming shadow + sunlit plank edge
                    c = cha[4] if x % 6 == 0 else cha[5]
                elif is_seam_row:
                    # Clean continuous horizontal plank seam
                    c = cha[4] if (x + y) % 9 != 0 else cha[5]
                else:
                    # Long sunlit golden-teak boards with staggered butt joints every 14px
                    joint_period = 14
                    joint_x = ((y * 5) + 4) % joint_period
                    if (x - xl) % joint_period == joint_x:
                        c = cha[4]
                    elif y == 9 and (x % 5 != 0):
                        c = cha[7]  # bright sunlit upper-3/4 teak plank
                    elif y in (11, 12) and (x + y) % 4 == 0:
                        c = cha[7]
                    else:
                        c = cha[6]
                cv.set(x, y, c)

            # Bow & stern solid brass-inlaid teak caps
            cv.set(xl, y, cha[2])
            cv.set(xl + 1, y, orange[3])
            cv.set(xr - 2, y, orange[4])
            cv.set(xr - 1, y, orange[5] if y <= 11 else orange[4])
            cv.set(xr, y, orange[3] if y >= 12 else orange[5])

    # Forward sunlit golden prow figurehead spear facing right (+x)
    cv.hline(75, 78, 10, orange[5])
    cv.set(77, 10, yellow[5])
    cv.set(78, 10, orange[3])
    cv.hline(75, 78, 11, orange[4])
    cv.set(78, 11, orange[2])
    # Foredeck brass mooring cleat & hawse plate (x=64..68, y=9..12)
    cv.rect(64, 9, 67, 11, cha[4])
    cv.hline(64, 67, 9, orange[5])
    cv.set(65, 10, yellow[5])
    cv.set(66, 10, orange[3])

    if variant == "a":
        # Cruiser recessed cockpit sole grating & brass coaming trim (x=28..43, y=9..13)
        cv.rect(28, 9, 43, 13, cha[4])
        cv.hline(28, 43, 9, cha[3])
        cv.hline(28, 43, 13, cha[5])
        for gx in range(30, 43, 3):
            cv.vline(gx, 10, 12, cha[5])
            cv.set(gx + 1, 11, cha[3])
        # Cushioned azure captain bench seat (x=34..38, y=9..13)
        blue = R["blue"]
        cv.rect(34, 9, 37, 13, blue[3])
        cv.hline(34, 37, 9, blue[5])
        cv.hline(34, 37, 10, blue[4])


def _draw_skiff_cruiser_details(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Variant 'a': Azure-and-gold cruiser hull, stern cyan aether crystal core, brass helm, folded fin."""
    cha = R["cha"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    glass = R["glass"]
    teal = R["teal"]
    foliage = R["foliage"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    steel = R["steel"]
    ink = R["ink"]

    # 1. Orthographic Side Hull (y=16..26): Azure upper livery + gold waist band + dark teak bilge
    for y in range(16, 27):
        xl, xr = _skiff_hull_x_bounds(y)
        for x in range(xl, xr + 1):
            is_border = x in (xl, xr)
            if y == 16:
                c = blue[2] if is_border else (blue[5] if x % 7 != 0 else blue[4])
            elif y in (17, 18):
                c = blue[1] if is_border else (blue[4] if (x + y) % 5 != 0 else blue[3])
            elif y == 19:
                c = blue[1] if is_border else blue[2]
            elif y == 20:
                # 0-degree horizontal gleaming gold/brass waist molding
                if is_border:
                    c = orange[2]
                elif x % 6 == 0:
                    c = yellow[5]
                elif x % 3 == 0:
                    c = orange[5]
                else:
                    c = orange[4]
            elif y in (21, 22):
                # Lower rich teak timber strake
                c = cha[1] if is_border else (cha[3] if (x + y) % 8 != 0 else cha[2])
            elif y in (23, 24):
                c = cha[1] if is_border else (cha[2] if x % 6 != 0 else cha[1])
            elif y == 25:
                c = cha[0] if is_border else cha[1]
            else:
                # y == 26: brass-shod keel bar
                c = orange[2] if x % 4 != 0 else orange[3]
            cv.set(x, y, c)

    # Forward golden bow scroll accent on right prow (x=66..74, y=16..19)
    cv.hline(69, 73, 16, orange[5])
    cv.set(72, 16, yellow[5])
    cv.hline(67, 72, 17, orange[4])
    cv.hline(69, 71, 18, orange[3])

    # Three brass-rimmed glowing cyan portholes along upper azure hull
    for px in (22, 57, 63):
        cv.rect(px - 1, 17, px + 1, 18, orange[4])
        cv.set(px - 1, 17, orange[5])
        cv.set(px, 17, glass[6])
        cv.set(px, 18, glass[4])

    # 2. Folded Side Stabilizer Fin (x=25..53, y=18..23) — sleek horizontal stowed aero-fin
    # Upper brass hinge mount & leading edge (y=18..19)
    cv.hline(26, 52, 18, orange[2])
    cv.hline(25, 53, 19, orange[4])
    for hx in (27, 39, 50):
        cv.set(hx, 19, yellow[5])
    # Sunlit 3/4 folded wing top bevel (y=20)
    cv.hline(24, 52, 20, white[6])
    for fx in range(26, 52, 4):
        cv.set(fx, 20, coolwhite[4])
    cv.set(24, 20, orange[3])
    cv.set(52, 20, orange[5])
    # Layered azure-and-ivory feather slats (y=21..22)
    cv.hline(23, 50, 21, coolwhite[5])
    for fx in range(25, 50, 5):
        cv.set(fx, 21, blue[4])
        cv.set(fx + 1, 21, blue[5])
    cv.hline(22, 47, 22, blue[3])
    for fx in range(24, 47, 5):
        cv.set(fx, 22, orange[4])
    # Crisp under-fin cast shadow on lower hull (y=23)
    cv.hline(23, 48, 23, ink[0])

    # Docked brass-and-iron cradle skids under keel (y=26..27)
    for sx in (21, 49):
        cv.rect(sx, 25, sx + 6, 27, steel[2])
        cv.hline(sx, sx + 6, 25, orange[3])
        cv.hline(sx + 1, sx + 5, 26, steel[4])
        cv.hline(sx, sx + 6, 27, ink[1])

    # 3. Stern Glowing Cyan Aether Crystal Engine Core (x=3..21, y=3..14)
    # Rear twin brass exhaust vent nozzles (x=2..6, y=7..13)
    cv.rect(3, 6, 7, 8, steel[2])
    cv.hline(3, 6, 7, orange[4])
    cv.set(2, 7, glass[6])
    cv.set(3, 7, foliage[5])
    cv.rect(3, 11, 7, 13, steel[2])
    cv.hline(3, 6, 12, orange[4])
    cv.set(2, 12, glass[6])
    cv.set(3, 12, foliage[5])

    # Brass cradle housing & containment rings (x=7..21, y=3..14)
    cv.rect(8, 4, 20, 13, cha[2])
    cv.hline(9, 19, 3, orange[3])
    cv.hline(8, 20, 4, orange[5])
    cv.hline(8, 20, 13, orange[4])
    # Vertical brass containment bands at x=9, 14, 19
    for bx in (9, 14, 19):
        cv.vline(bx, 4, 13, orange[4])
        cv.set(bx, 4, yellow[5])
        cv.set(bx, 5, orange[5])
        cv.set(bx, 13, orange[2])

    # Luminous faceted cyan aether crystal core inside cradle (x=10..18, y=5..12)
    for cy in range(5, 13):
        for cx in range(10, 19):
            if cx == 14:
                continue  # brass center ring overlaps crystal
            dist = abs(cy - 8.5)
            if dist <= 1.0:
                c = white[6] if (cx + cy) % 2 == 0 else glass[6]
            elif dist <= 2.0:
                c = foliage[6] if cx % 2 == 0 else glass[5]
            elif dist <= 3.0:
                c = teal[4] if cy < 9 else glass[4]
            else:
                c = glass[2]
            cv.set(cx, cy, c)
    # Specular crystal star-glint & cyan deck glow spill
    cv.set(11, 6, white[6])
    cv.set(16, 6, white[6])
    cv.hline(21, 24, 9, glass[5])
    cv.hline(21, 23, 10, teal[4])

    # 4. Brass Spoked Ship's Helm Wheel, Binnacle Pedestal & Crystal Windscreen (x=43..59, y=3..12)
    # Binnacle pedestal column (x=48..50, y=6..12)
    cv.rect(48, 6, 50, 12, cha[2])
    cv.hline(48, 50, 6, orange[5])
    cv.vline(49, 7, 11, orange[4])
    cv.set(49, 7, glass[6])  # glowing cyan compass dome
    # Distinct 3/4 oval brass spoked ship's helm wheel (x=43..47, y=3..10)
    cv.hline(44, 46, 3, yellow[5])
    cv.hline(44, 46, 10, orange[2])
    cv.vline(43, 4, 9, orange[5])
    cv.vline(47, 4, 9, orange[3])
    cv.rect(44, 5, 46, 8, cha[2])  # dark wheel interior so spokes pop
    cv.set(45, 6, yellow[5])  # brass hub
    cv.set(45, 7, orange[4])
    for sx, sy in ((44, 5), (46, 5), (44, 8), (46, 8), (42, 4), (42, 9)):
        cv.set(sx, sy, orange[4])
    cv.set(45, 2, yellow[5])  # top king-spoke peg
    # Forward low canted brass-framed crystal windscreen (x=53..59, y=4..11)
    cv.hline(54, 57, 4, orange[5])
    cv.rect(54, 5, 58, 10, glass[5])
    cv.vline(55, 5, 9, white[6])
    cv.vline(57, 5, 10, glass[4])
    cv.vline(53, 5, 10, orange[4])
    cv.vline(59, 6, 11, orange[3])


def _draw_skiff_cargo_details(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Variant 'b': Copper hull plating, canvas-covered aether supply crates, rear twin-propeller housing."""
    cha = R["cha"]
    aka = R["aka"]
    orange = R["orange"]
    yellow = R["yellow"]
    straw = R["straw"]
    glass = R["glass"]
    teal = R["teal"]
    foliage = R["foliage"]
    white = R["white"]
    steel = R["steel"]
    ink = R["ink"]

    # 1. Orthographic Side Hull (y=16..26): Riveted copper hull plating + heavy bronze bumper rail
    for y in range(16, 27):
        xl, xr = _skiff_hull_x_bounds(y)
        for x in range(xl, xr + 1):
            is_border = x in (xl, xr)
            plate_seam = (x - 10) % 9 == 0
            rivet_col = (x - 10) % 9 in (1, 8)
            if y == 16:
                if is_border:
                    c = aka[2]
                elif rivet_col:
                    c = aka[7]
                else:
                    c = aka[6]
            elif y in (17, 18):
                if is_border:
                    c = aka[2]
                elif plate_seam:
                    c = aka[3]
                elif y == 17 and rivet_col:
                    c = aka[7]
                else:
                    c = aka[5] if (x + y) % 4 != 0 else aka[4]
            elif y == 19:
                c = aka[1] if is_border else (aka[3] if not plate_seam else aka[2])
            elif y == 20:
                # Heavy dark-bronze & iron rub-strake
                c = steel[1] if is_border else (orange[4] if x % 5 == 0 else steel[3])
            elif y in (21, 22):
                if is_border:
                    c = aka[1]
                elif plate_seam:
                    c = aka[2]
                elif y == 21 and rivet_col:
                    c = aka[6]
                else:
                    c = aka[4] if x % 3 != 0 else aka[3]
            elif y in (23, 24):
                c = aka[0] if is_border else (aka[2] if not plate_seam else aka[1])
            elif y == 25:
                c = aka[0] if is_border else aka[1]
            else:
                # y == 26: reinforced steel-copper keel shoe
                c = steel[2] if x % 4 != 0 else orange[3]
            cv.set(x, y, c)

    # Compact industrial copper/steel stabilizer vane + rope dock fenders
    cv.hline(31, 49, 20, orange[4])
    cv.hline(30, 50, 21, steel[5])
    for vx in range(33, 49, 4):
        cv.set(vx, 21, white[5])
    cv.hline(30, 48, 22, steel[3])
    cv.hline(31, 47, 23, ink[0])

    # Braided rope dock fenders hanging over copper side (x=24, 56)
    for fx in (24, 56):
        cv.vline(fx, 16, 22, straw[4])
        cv.vline(fx + 1, 16, 22, straw[2])
        cv.set(fx, 17, straw[5])
        cv.set(fx, 20, straw[5])
        cv.set(fx, 23, ink[1])

    # Heavy cargo docking skids under keel (y=25..27)
    for sx in (19, 50):
        cv.rect(sx, 25, sx + 7, 27, steel[2])
        cv.hline(sx, sx + 7, 25, steel[4])
        cv.hline(sx + 1, sx + 6, 26, orange[3])
        cv.hline(sx, sx + 7, 27, ink[1])

    # 2. Rear Brass Twin-Propeller Housing (x=1..19, y=2..16)
    # Upper & lower twin shrouded brass propeller ducts (3/4 view stacked fore/aft at stern)
    # Far (upper) cylindrical brass propeller shroud (x=4..16, y=2..7)
    cv.rect(6, 2, 15, 7, orange[3])
    cv.hline(7, 14, 2, orange[4])
    cv.hline(6, 15, 3, yellow[5])  # cylindrical top specular highlight
    cv.hline(6, 15, 4, orange[5])
    cv.hline(6, 15, 6, orange[2])
    cv.hline(6, 15, 7, cha[1])  # crisp separation groove between twin propeller ducts
    for rx in (8, 12, 15):
        cv.vline(rx, 2, 6, orange[4])
    cv.vline(6, 2, 7, steel[2])
    # Spinning far rotor blades on left of duct (x=2..5, y=1..8)
    cv.vline(4, 1, 7, steel[5])
    cv.vline(3, 2, 6, white[6])
    cv.rect(2, 4, 4, 5, orange[4])  # upper brass spinner cone
    cv.set(3, 4, yellow[5])

    # Near (lower) brass propeller shroud (x=5..18, y=7..15)
    cv.rect(7, 8, 17, 14, orange[3])
    cv.hline(7, 17, 8, yellow[5])
    cv.hline(7, 17, 9, orange[5])
    cv.hline(7, 17, 13, orange[2])
    cv.hline(7, 17, 14, orange[1])
    # Brass reinforcement ribs & cyan aether feed manifold
    for rx in (9, 13, 16):
        cv.vline(rx, 8, 14, orange[4])
    cv.rect(14, 10, 16, 11, glass[6])
    cv.set(15, 10, white[6])
    # Spinning near rotor blades on left (x=1..6, y=6..16)
    cv.vline(5, 6, 16, steel[4])
    cv.vline(4, 7, 15, steel[6])
    cv.set(4, 8, white[6])
    cv.set(4, 14, white[5])
    cv.rect(2, 10, 5, 12, orange[4])  # prominent brass hub cone
    cv.set(3, 10, yellow[5])

    # 3. Canvas-Covered Aether Supply Crates on Deck (x=21..51, y=3..13)
    # Crate Stack 1 (aft larger tarp-covered double crate, x=22..36, y=3..13)
    # Wooden crate base peeking below canvas tarp (y=10..13)
    cv.rect(22, 10, 36, 13, cha[4])
    cv.hline(22, 36, 13, cha[2])
    for cx in (22, 29, 36):
        cv.vline(cx, 10, 13, cha[2])
    #Glowing cyan aether vial slot visible in crate slat (x=25..27, y=11..12)
    cv.rect(25, 11, 27, 12, glass[5])
    cv.set(26, 11, white[6])
    # Sunlit 3/4 cream/straw canvas tarp draped over top (x=21..37, y=3..10)
    cv.hline(23, 35, 3, straw[3])
    cv.rect(22, 4, 36, 7, straw[5])
    cv.hline(23, 35, 4, yellow[5])  # sunlit top tarp plane
    for tx in range(24, 35, 4):
        cv.set(tx, 6, straw[4])
    # Tarp side skirt & scalloped folds (y=8..10)
    cv.rect(21, 8, 37, 9, straw[4])
    for tx in range(22, 37, 3):
        cv.set(tx, 10, straw[3])
        cv.set(tx + 1, 9, straw[3])
    # Vertical orange/leather lashing ropes over tarp (x=25, 33)
    for lx in (25, 33):
        cv.vline(lx, 3, 13, orange[3])
        cv.set(lx, 4, orange[5])
        cv.set(lx, 5, orange[4])

    # Crate Stack 2 (forward strapped aether canister + canvas crate, x=38..50, y=4..13)
    cv.rect(39, 5, 49, 12, straw[4])
    cv.hline(40, 48, 4, straw[3])
    cv.hline(40, 48, 5, straw[5])
    cv.hline(40, 47, 6, yellow[5])
    cv.rect(39, 10, 49, 12, cha[5])
    cv.hline(39, 49, 12, cha[2])
    # Lashed glowing cyan aether pressure cylinder beside tarp (x=46..50, y=6..12)
    cv.rect(46, 6, 50, 12, orange[3])
    cv.hline(47, 49, 6, orange[5])
    cv.rect(47, 8, 49, 10, foliage[6])
    cv.set(48, 8, white[6])
    cv.set(48, 9, glass[6])
    cv.vline(42, 4, 12, orange[3])
    cv.set(42, 5, orange[5])

    # 4. Forward Courier Brass Helm Post & Compass Lamp (x=54..60, y=4..12)
    cv.rect(56, 6, 58, 12, cha[2])
    cv.vline(57, 6, 11, orange[4])
    cv.vline(55, 4, 10, orange[4])
    cv.set(55, 4, yellow[5])
    cv.set(55, 7, yellow[5])
    # Forward cyan navigation lantern on prow post (x=60..62, y=6..9)
    cv.rect(60, 6, 62, 9, orange[3])
    cv.set(61, 6, orange[5])
    cv.set(61, 7, white[6])
    cv.set(61, 8, glass[5])


def draw_cloud_skiff(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Type C Orthographic 3/4 sky-island cloud skiff facing right."""
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported cloud_skiff variant: {variant!r}")
    R = _get_ramps()
    cv = Canvas(80, 32)

    # 1. Crisp grounded contact shadow on dock deck (y=27..30, ZERO #000000)
    _draw_dock_contact_shadow(cv, 9, 68, 27, 4, R)

    # 2. Broad sunlit 3/4 teak deck (>= 24% height: y=6..15 = 10px = 31.25%)
    _draw_skiff_teak_deck(cv, R, variant)

    # 3. Variant-specific hull, propulsion & deck fittings
    if variant == "a":
        _draw_skiff_cruiser_details(cv, R)
    else:
        _draw_skiff_cargo_details(cv, R)

    return cv.im


# ==============================================================================
# 2. SKY DIRIGIBLE CHASSIS — 96x48 (6x3 tiles), facing right (+x)
# ==============================================================================


def _dirigible_env_x_bounds(y: int) -> tuple[int, int] | None:
    """Return horizontal (x_left, x_right) bounds for the 0-degree balloon envelope (y=2..27).

    Total envelope height = 26px (y=2..27), centered on horizontal axis y=14.5,
    blunt aerodynamic right nose (x up to 91) and tapered left tail cone (x down to 7).
    Sunlit 3/4 upper envelope dome + ribbed top occupies y=2..15 (14px = 29.2% of 48px height).
    """
    if y < 2 or y > 27:
        return None
    # Normalized vertical distance from horizontal envelope centerline y=14.5
    dy = abs(y - 14.5) / 13.0  # 0.038 .. 0.962
    profile = math.sqrt(max(0.0, 1.0 - dy * dy))
    # Asymmetric fore-aft aerodynamic dirigible hull: fuller right nose, tapered left stern
    x_center = 52.0
    right_span = 39.5 * (profile ** 0.72)
    left_span = 45.0 * (profile ** 0.95)
    xl = int(round(x_center - left_span))
    xr = int(round(x_center + right_span))
    return (max(7, xl), min(91, xr))


def _draw_dirigible_passenger(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Variant 'a': Ivory-and-sky-blue passenger balloon dirigible, mahogany gondola, cyan thruster."""
    cream = R["cream"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    yellow = R["yellow"]
    orange = R["orange"]
    blue = R["blue"]
    cha = R["cha"]
    brick = R["brick"]
    glass = R["glass"]
    teal = R["teal"]
    foliage = R["foliage"]
    steel = R["steel"]
    ink = R["ink"]

    # 1. Far/Dorsal & Ventral Tail Fins behind envelope stern (x=3..22)
    # Upper dorsal fin (x=5..21, y=1..9) — horizontal top edge, azure with gold trim
    for fy in range(1, 10):
        fxl = 5 + max(0, (6 - fy) // 2)
        fxr = 21
        for fx in range(fxl, fxr + 1):
            if fy == 1:
                c = orange[3]
            elif fy == 2:
                c = orange[5] if fx % 3 != 0 else yellow[5]
            elif fx == fxl:
                c = orange[4]
            elif fx <= 9:
                # Gold-trimmed rudder flap
                c = blue[4] if fy <= 5 else blue[3]
            else:
                c = blue[5] if fy <= 4 else (blue[4] if fy <= 7 else blue[3])
            cv.set(fx, fy, c)
    cv.vline(10, 2, 8, orange[3])  # vertical rudder hinge line

    # Lower ventral fin (x=7..20, y=21..28)
    for fy in range(21, 29):
        fxl = 7 + max(0, (fy - 23))
        for fx in range(fxl, 21):
            if fy == 28 or fx == fxl:
                c = blue[1]
            elif fy == 27:
                c = orange[3]
            else:
                c = blue[2] if fy >= 25 else blue[3]
            cv.set(fx, fy, c)

    # 2. Full Sunlit 3/4 Ribbed Cream/Ivory Envelope (y=2..27) + Azure Gold-Trimmed Stripe
    for y in range(2, 28):
        bounds = _dirigible_env_x_bounds(y)
        if bounds is None:
            continue
        xl, xr = bounds
        bulge = 1.0 - (abs(y - 14.5) / 13.0) ** 2
        for x in range(xl, xr + 1):
            is_edge = x in (xl, xr) or (y in (2, 27))
            # Barrel-curved meridian gore seams wrapping over 3/4 cylindrical dome
            curve_shift = int(round(((x - 51.0) / 34.0) * bulge * 2.2))
            meridian = (((x - curve_shift - 14) % 11) == 0) and (xl + 4 <= x <= xr - 4)

            if y == 2:
                # Sunlit material-tinted crown sel-out (NOT pitch black)
                c = cream[2] if x % 5 != 0 else cream[3]
            elif 3 <= y <= 6:
                # Broad sunlit 3/4 top dome crown (ivory/white + warm sun sheen)
                if is_edge:
                    c = cream[3]
                elif meridian:
                    c = cream[4]
                elif y in (3, 4) and (x + y) % 3 != 0:
                    c = white[6] if (x % 7 != 0) else yellow[5]
                else:
                    c = cream[6] if (x + y) % 4 != 0 else white[5]
            elif y == 7:
                # Upper longitudinal 3/4 gore rib seam (0-degree horizontal!)
                c = cream[3] if is_edge else (cream[4] if x % 4 != 0 else cream[5])
            elif 8 <= y <= 11:
                # Upper-mid sunlit 3/4 cream gore panel
                if is_edge:
                    c = cream[2]
                elif meridian:
                    c = cream[3]
                elif y in (8, 9):
                    c = cream[6] if (x + y) % 5 != 0 else cream[5]
                else:
                    c = cream[5] if (x + y) % 4 != 0 else cream[4]
            elif y == 12:
                # Second longitudinal 3/4 gore rib above stripe
                c = cream[2] if is_edge else cream[4]
            elif y == 13:
                # Upper horizontal gold pinstripe
                c = orange[3] if is_edge else (yellow[5] if x % 5 == 0 else orange[5])
            elif 14 <= y <= 17:
                # Equatorial Sky-Blue / Azure Livery Stripe
                if is_edge:
                    c = blue[2]
                elif y == 14:
                    c = blue[5] if x % 6 != 0 else coolwhite[5]
                elif y in (15, 16):
                    c = blue[4] if (x + y) % 4 != 0 else blue[3]
                else:
                    c = blue[3]
            elif y == 18:
                # Lower horizontal gold pinstripe
                c = orange[2] if is_edge else (orange[5] if x % 6 == 0 else orange[4])
            elif 19 <= y <= 22:
                # Lower-side shaded cream gore panel
                if is_edge:
                    c = cream[1]
                elif meridian:
                    c = cream[2]
                elif y <= 20:
                    c = cream[4] if (x + y) % 4 != 0 else cream[3]
                else:
                    c = cream[3] if (x + y) % 3 != 0 else cream[2]
            elif y == 23:
                # Lower longitudinal gore seam
                c = cream[1] if is_edge else cream[2]
            elif 24 <= y <= 26:
                # Deep shaded under-belly with subtle sky-bounce reflection at y=25
                if is_edge:
                    c = cream[0]
                elif y == 25 and not meridian and (x % 4 == 0):
                    c = coolwhite[2]
                else:
                    c = cream[1] if y < 26 else cream[0]
            else:
                # y == 27: envelope bottom keel sel-out
                c = cream[0]
            cv.set(x, y, c)

    # Golden celeste winged emblem along azure stripe forward-mid (x=62..73, y=15..16)
    cv.hline(62, 72, 15, yellow[5])
    cv.hline(64, 70, 16, orange[5])
    cv.rect(67, 14, 69, 17, orange[5])
    cv.set(68, 15, white[6])
    cv.set(68, 16, glass[6])

    # Brass aerodynamic nose cone cap & mooring probe on right (+x) (x=88..94, y=11..18)
    for ny in range(11, 19):
        nxl = 88 + abs(ny - 14) // 2
        _, nxr = _dirigible_env_x_bounds(ny) or (88, 91)
        for nx in range(nxl, nxr + 1):
            c = yellow[5] if ny <= 13 else (orange[4] if ny <= 16 else orange[2])
            cv.set(nx, ny, c)
    cv.hline(91, 94, 14, orange[5])
    cv.set(93, 14, yellow[5])
    cv.hline(91, 94, 15, orange[3])

    # Near Side Horizontal 3/4 Tail Stabilizer Fin (x=3..22, y=14..18) — sunlit flat top plane!
    cv.hline(4, 21, 14, orange[4])
    cv.hline(3, 22, 15, white[6])
    for fx in range(5, 21, 4):
        cv.set(fx, 15, blue[5])
    cv.hline(3, 21, 16, coolwhite[5])
    cv.hline(4, 20, 17, blue[2])
    cv.hline(5, 19, 18, ink[1])

    # 3. Envelope Keel Catenary Bar & Suspension Rigging Struts (y=26..30, x=26..72)
    cv.hline(25, 73, 27, orange[3])
    for rx in range(27, 73, 6):
        cv.set(rx, 27, orange[5])
    for sx in (28, 36, 44, 52, 60, 68):
        cv.vline(sx, 28, 30, steel[4])
        cv.set(sx + 1, 29, steel[2])

    # 4. Suspended Mahogany Gondola Cabin (x=25..74, y=30..40)
    # Sunlit 3/4 mahogany & brass roof deck (y=30..31)
    cv.hline(26, 73, 30, orange[4])
    for rx in range(28, 72, 5):
        cv.set(rx, 30, yellow[5])
    cv.hline(25, 74, 31, cha[6])
    for rx in range(27, 73, 4):
        cv.set(rx, 31, cha[5])

    # Mahogany cabin walls (y=32..39) with tapered boat-like bow & stern
    for gy in range(32, 40):
        gxl = 25 + (1 if gy >= 38 else 0) + (1 if gy == 39 else 0)
        gxr = 74 - (1 if gy >= 37 else 0) - (1 if gy >= 39 else 0)
        for gx in range(gxl, gxr + 1):
            is_border = gx in (gxl, gxr)
            if gy == 32:
                c = cha[2] if is_border else brick[4]
            elif 33 <= gy <= 36:
                c = cha[1] if is_border else (brick[3] if (gx + gy) % 5 != 0 else cha[3])
            elif gy == 37:
                # Gleaming horizontal brass gondola waist molding
                c = orange[2] if is_border else (orange[5] if gx % 4 == 0 else orange[4])
            elif gy == 38:
                c = cha[1] if is_border else cha[2]
            else:
                c = cha[0] if is_border else cha[1]
            cv.set(gx, gy, c)

    # Forward panoramic brass-mullioned pilot windows facing right (x=65..74, y=32..36)
    cv.rect(65, 33, 73, 36, glass[5])
    cv.hline(65, 73, 33, glass[6])
    cv.set(71, 33, white[6])
    cv.set(72, 34, white[6])
    cv.vline(68, 32, 36, orange[4])
    cv.vline(71, 32, 36, orange[4])
    cv.vline(74, 33, 36, orange[5])

    # Four round brass-rimmed lit passenger portholes (x=32, 40, 48, 56; y=33..36)
    for px in (32, 40, 48, 56):
        cv.rect(px - 1, 33, px + 2, 36, orange[4])
        cv.set(px, 33, yellow[5])
        cv.set(px, 34, white[6])
        cv.set(px + 1, 34, glass[6])
        cv.set(px, 35, glass[5])
        cv.set(px + 1, 35, glass[4])

    # Passenger boarding door with brass handle (x=60..63, y=33..38)
    cv.rect(60, 33, 63, 38, cha[2])
    cv.rect(61, 33, 62, 35, glass[5])
    cv.set(61, 33, white[6])
    cv.set(62, 36, yellow[5])

    # 5. Glowing Cyan Aether Thruster Pod Below Gondola + Forward Landing Skid (y=38..42)
    # Ventral/aft brass & steel aether thruster pod (x=21..46, y=39..42)
    cv.rect(24, 39, 45, 42, steel[2])
    cv.hline(25, 44, 39, orange[4])
    for bx in (28, 35, 42):
        cv.vline(bx, 39, 42, orange[4])
        cv.set(bx, 40, yellow[5])
    # Glowing cyan crystal chamber in thruster belly (x=30..41, y=40..41)
    for tx in range(30, 42):
        if tx == 35:
            continue
        cv.set(tx, 40, white[6] if tx % 3 == 0 else glass[6])
        cv.set(tx, 41, foliage[5] if tx % 2 == 0 else teal[4])
    # Rear cyan plasma exhaust nozzle flare on left of thruster (x=18..24, y=39..41)
    cv.rect(22, 39, 24, 41, orange[3])
    cv.hline(19, 22, 40, white[6])
    cv.set(18, 40, glass[6])
    cv.hline(20, 22, 39, foliage[5])
    cv.hline(20, 22, 41, glass[5])

    # Forward brass-and-iron mooring landing skid (x=56..68, y=40..42)
    cv.vline(58, 40, 41, steel[3])
    cv.vline(65, 40, 41, steel[3])
    cv.hline(56, 68, 42, orange[3])
    cv.hline(57, 67, 41, steel[4])


def _draw_dirigible_corvette(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Variant 'b': Crimson-and-brass armored corvette, copper strapping, twin side pods, bridge gondola."""
    red = R["red"]
    maple = R["maple"]
    aka = R["aka"]
    orange = R["orange"]
    yellow = R["yellow"]
    steel = R["steel"]
    cha = R["cha"]
    glass = R["glass"]
    teal = R["teal"]
    foliage = R["foliage"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    ink = R["ink"]

    # 1. Armored Crimson-and-Brass Tail Fins (x=2..22)
    # Upper dorsal armored fin (x=4..21, y=1..9)
    for fy in range(1, 10):
        fxl = 4 + max(0, (6 - fy) // 2)
        for fx in range(fxl, 22):
            if fy == 1:
                c = orange[3]
            elif fy == 2 or fx == fxl:
                c = orange[5] if (fx + fy) % 3 != 0 else yellow[5]
            elif fx == 10:
                c = steel[2]
            elif fy <= 5:
                c = red[4] if (fx + fy) % 4 != 0 else red[5]
            else:
                c = red[3] if fx > 10 else maple[3]
            cv.set(fx, fy, c)

    # Lower ventral armored fin (x=6..20, y=21..28)
    for fy in range(21, 29):
        fxl = 6 + max(0, fy - 23)
        for fx in range(fxl, 21):
            if fy == 28 or fx == fxl:
                c = maple[1]
            elif fy == 27:
                c = orange[3]
            else:
                c = maple[2] if fy >= 25 else red[2]
            cv.set(fx, fy, c)

    # 2. Crimson-and-Brass Armored Envelope with Vertical Copper Strapping (y=2..27)
    strap_centers = (23, 36, 49, 62, 75)
    for y in range(2, 28):
        bounds = _dirigible_env_x_bounds(y)
        if bounds is None:
            continue
        xl, xr = bounds
        bulge = 1.0 - (abs(y - 14.5) / 13.0) ** 2
        for x in range(xl, xr + 1):
            is_edge = x in (xl, xr) or (y in (2, 27))
            curve_shift = int(round(((x - 51.0) / 34.0) * bulge * 2.2))
            sx_eff = x - curve_shift
            # Check if sx_eff lies on one of the 2px-wide curved copper strapping bands
            on_strap = any(
                (sc <= sx_eff <= sc + 1) and (xl + 2 <= x <= xr - 2) for sc in strap_centers
            )
            strap_rivet = any(
                (sx_eff == sc - 1 or sx_eff == sc + 2)
                and (y % 4 == 1)
                and (xl + 3 <= x <= xr - 3)
                for sc in strap_centers
            )

            if 13 <= y <= 17:
                # Heavy 0-degree horizontal Brass & Steel Armored Girdle Belt
                if is_edge:
                    c = orange[1]
                elif y == 13:
                    c = yellow[5] if x % 4 == 0 else orange[5]
                elif y == 14:
                    c = orange[4] if x % 7 != 0 else orange[5]
                elif y in (15, 16):
                    if (x - 16) % 8 == 0:
                        c = orange[2]  # armor plate seam
                    elif (x - 16) % 8 in (1, 7) and y == 15:
                        c = yellow[5]  # brass bolt head
                    else:
                        c = orange[3] if y == 15 else cha[4]
                else:
                    c = orange[1]
            elif on_strap:
                # Burnished Copper Strapping wrapping 3/4 over the crimson hull
                if y == 2:
                    c = aka[4]
                elif 3 <= y <= 6:
                    c = aka[7] if y <= 4 else aka[6]
                elif 7 <= y <= 12:
                    c = aka[5] if y <= 10 else aka[4]
                elif 18 <= y <= 22:
                    c = aka[3] if y <= 20 else aka[2]
                else:
                    c = aka[1]
            elif strap_rivet:
                c = orange[5] if y <= 12 else orange[3]
            else:
                # Armored Crimson Envelope Panels (broad sunlit 3/4 top dome y=2..12)
                if y == 2:
                    c = red[2] if x % 5 != 0 else red[3]
                elif 3 <= y <= 6:
                    if is_edge:
                        c = red[2]
                    elif y in (3, 4) and (x + y) % 3 != 0:
                        c = red[5] if x % 6 != 0 else orange[5]
                    else:
                        c = red[4] if (x + y) % 4 != 0 else red[5]
                elif y == 7:
                    # Horizontal armored seam rib
                    c = maple[2] if is_edge else red[3]
                elif 8 <= y <= 12:
                    if is_edge:
                        c = maple[2]
                    elif y <= 10:
                        c = red[4] if (x + y) % 4 != 0 else red[3]
                    else:
                        c = red[3] if (x + y) % 3 != 0 else maple[3]
                elif 18 <= y <= 22:
                    if is_edge:
                        c = maple[1]
                    elif y <= 20:
                        c = red[2] if (x + y) % 4 != 0 else maple[3]
                    else:
                        c = maple[2] if (x + y) % 3 != 0 else maple[1]
                elif y == 23:
                    c = maple[0] if is_edge else maple[1]
                else:
                    c = maple[0] if (y == 27 or is_edge) else maple[1]
            cv.set(x, y, c)

    # Heavy Armored Brass Ramming Bow Cone & Twin Pitot Lances on Right (+x) (x=86..94, y=10..19)
    for ny in range(10, 20):
        nxl = 86 + abs(ny - 14) // 2
        _, nxr = _dirigible_env_x_bounds(ny) or (86, 91)
        for nx in range(nxl, nxr + 1):
            if ny == 10 or ny == 19:
                c = orange[2]
            elif ny <= 13:
                c = yellow[5] if (nx + ny) % 2 == 0 else orange[5]
            elif ny <= 16:
                c = orange[4]
            else:
                c = orange[2]
            cv.set(nx, ny, c)
    cv.hline(91, 94, 13, steel[5])
    cv.set(94, 13, white[6])
    cv.hline(91, 94, 15, orange[4])

    # Near Side Horizontal 3/4 Armored Tail Stabilizer Fin (x=2..22, y=14..18)
    cv.hline(3, 21, 14, yellow[5])
    cv.hline(2, 22, 15, aka[6])
    for fx in range(4, 21, 4):
        cv.set(fx, 15, orange[5])
    cv.hline(2, 21, 16, red[4])
    cv.hline(3, 20, 17, maple[1])
    cv.hline(4, 19, 18, ink[0])

    # 3. Twin Side Propeller Pods Mounted on Envelope Outriggers (y=17..25)
    # Aft pod at x=31..43, Forward pod at x=57..69
    for pod_x in (31, 57):
        # Brass outrigger mounting collar onto girdle
        cv.rect(pod_x + 3, 17, pod_x + 8, 18, steel[2])
        cv.hline(pod_x + 3, pod_x + 8, 17, orange[4])
        # Cylindrical 3/4 copper-and-brass engine nacelle (pod_x+1 .. pod_x+10, y=19..24)
        cv.hline(pod_x + 2, pod_x + 9, 19, orange[5])
        cv.set(pod_x + 5, 19, yellow[5])
        cv.rect(pod_x + 1, 20, pod_x + 10, 22, aka[5])
        cv.hline(pod_x + 1, pod_x + 10, 20, aka[6])
        cv.hline(pod_x + 1, pod_x + 10, 23, aka[2])
        cv.hline(pod_x + 2, pod_x + 9, 24, ink[0])
        # Brass band & glowing cyan aether intake port on nacelle
        cv.vline(pod_x + 4, 19, 23, orange[4])
        cv.vline(pod_x + 8, 19, 23, orange[4])
        cv.rect(pod_x + 9, 20, pod_x + 10, 21, glass[6])
        cv.set(pod_x + 10, 20, white[6])
        # Spinning twin-blade propeller disc at rear (left) of each pod (pod_x-1 .. pod_x+1, y=17..25)
        cv.vline(pod_x, 17, 25, steel[6])
        cv.vline(pod_x - 1, 18, 24, white[6])
        cv.rect(pod_x - 1, 20, pod_x + 1, 22, orange[4])
        cv.set(pod_x, 21, yellow[5])

    # 4. Heavy Armored Keel Truss & Suspension Struts (y=26..30, x=22..76)
    cv.hline(22, 76, 27, steel[3])
    for rx in range(24, 76, 5):
        cv.set(rx, 27, orange[4])
    for sx in (24, 32, 41, 50, 59, 68, 74):
        cv.vline(sx, 28, 30, steel[4])
        cv.set(sx + 1, 28, steel[2])
        cv.set(sx + 1, 29, orange[3])

    # 5. Observation Bridge Gondola (x=20..79, y=29..41)
    # Forward brass rangefinder / astrolabe dome on bridge roof (x=67..72, y=27..29)
    cv.hline(68, 71, 27, orange[5])
    cv.rect(67, 28, 72, 29, orange[4])
    cv.set(69, 28, glass[6])
    cv.set(70, 28, white[6])

    # Sunlit 3/4 armored steel & brass bridge roof deck (y=29..31, x=21..78)
    cv.hline(22, 77, 29, orange[4])
    for rx in range(24, 77, 6):
        cv.set(rx, 29, yellow[5])
    cv.hline(21, 78, 30, steel[5])
    for rx in range(23, 77, 4):
        cv.set(rx, 30, steel[6])
    cv.hline(21, 79, 31, orange[4])

    # Gondola hull body: Aft armored corvette quarters (x=21..55) + Forward observation bridge (x=56..79)
    for gy in range(32, 41):
        gxl = 21 + (1 if gy >= 38 else 0) + (1 if gy == 40 else 0)
        gxr = 79 - (1 if gy >= 37 else 0) - (2 if gy >= 39 else 0)
        for gx in range(gxl, gxr + 1):
            is_border = gx in (gxl, gxr)
            if 32 <= gy <= 36 and gx >= 56:
                # Multi-pane panoramic glass observation bridge facing right (+x)
                if is_border or gx in (56, 62, 68, 74):
                    c = orange[4] if gy <= 34 else orange[3]  # brass window mullions
                elif gy == 32:
                    c = white[6] if gx % 3 != 0 else glass[6]
                elif gy in (33, 34):
                    c = glass[5] if (gx + gy) % 3 != 0 else glass[6]
                else:
                    c = glass[4] if gy == 35 else teal[3]
            elif gy == 37:
                # Heavy 0-degree brass & copper armored beltline across entire gondola
                c = orange[2] if is_border else (yellow[5] if gx % 5 == 0 else orange[4])
            elif 32 <= gy <= 36:
                # Aft armored steel & copper hull plates (x=21..55)
                seam = (gx - 22) % 8 == 0
                if is_border:
                    c = steel[1]
                elif seam:
                    c = steel[2]
                elif gy == 32:
                    c = aka[5] if gx % 4 != 0 else aka[6]
                else:
                    c = steel[4] if gy <= 34 else steel[3]
            elif gy in (38, 39):
                c = steel[1] if is_border else (steel[3] if gy == 38 else steel[2])
            else:
                # gy == 40: dark armored keel
                c = steel[0] if is_border else steel[1]
            cv.set(gx, gy, c)

    # Square armored brass viewports along aft quarters (x=27, 35, 43, 50; y=33..35)
    for vx in (27, 35, 43, 50):
        cv.rect(vx - 1, 33, vx + 2, 35, orange[4])
        cv.set(vx, 34, glass[6])
        cv.set(vx + 1, 34, glass[5])
        cv.set(vx, 33, yellow[5])

    # Stern armored twin-nozzle cyan aether thruster at left of gondola (x=15..22, y=33..38)
    cv.rect(18, 33, 21, 38, steel[2])
    cv.hline(18, 21, 33, orange[4])
    cv.hline(18, 21, 36, orange[3])
    cv.hline(15, 18, 34, white[6])
    cv.set(14, 34, glass[6])
    cv.hline(16, 18, 35, foliage[5])
    cv.hline(15, 18, 37, glass[6])

    # Ventral observation crystal sensor dome + heavy landing gear skids (y=40..42)
    cv.rect(47, 40, 53, 42, orange[3])
    cv.hline(48, 52, 41, glass[6])
    cv.set(50, 41, white[6])

    for sx in (28, 60):
        cv.rect(sx, 40, sx + 10, 42, steel[2])
        cv.hline(sx + 1, sx + 9, 41, orange[4])
        cv.hline(sx, sx + 10, 42, steel[1])


def draw_sky_dirigible(variant: str = "a") -> Image.Image:
    """Draw 96x48 (6x3 tiles) Type C Orthographic 3/4 sky-island dirigible facing right."""
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported sky_dirigible variant: {variant!r}")
    R = _get_ramps()
    cv = Canvas(96, 48)

    # 1. Grounded moored dock shadow directly beneath gondola & envelope (y=43..46, ZERO #000000)
    _draw_dock_contact_shadow(cv, 15, 83, 43, 4, R)

    # 2. Variant-specific envelope, tail fins, pods & suspended gondola
    if variant == "a":
        _draw_dirigible_passenger(cv, R)
    else:
        _draw_dirigible_corvette(cv, R)

    return cv.im


# ==============================================================================
# 3. SKY-DOCK PREVIEW SHEET (1x -> 4x) & STRICT PALETTE VERIFICATION
# ==============================================================================


def build_sky_dock_preview_1x() -> Image.Image:
    """Arrange all 4 variants on a sky-island celeste marble & timber pier (100% locked palette)."""
    R = _get_ramps()
    stone = R["stone"]
    concrete = R["concrete"]
    floorwood = R["floorwood"]
    orange = R["orange"]
    glass = R["glass"]

    w, h = 232, 120
    cv = Canvas(w, h)

    # Sky-island celeste marble & timber dock background
    for y in range(h):
        for x in range(w):
            if y < 6 or y >= h - 6:
                # Celeste stone pier coping border with glowing cyan rune inlay
                if y in (2, h - 3) and (x % 16 in (6, 7, 8, 9)):
                    c = glass[5]
                elif y in (0, h - 1):
                    c = stone[2]
                else:
                    c = concrete[5] if (x // 16) % 2 == 0 else concrete[4]
            elif 52 <= y <= 57:
                # Mid-pier brass & stone divider curb between skiff berth and dirigible berth
                c = orange[4] if y == 54 and x % 8 != 0 else stone[4]
            else:
                # Sunlit sky-dock planking (16px tile grid hints)
                plank_row = y % 4
                if plank_row == 0:
                    c = floorwood[2]
                elif (x + (y // 4) * 7) % 16 == 0:
                    c = floorwood[2]
                elif plank_row == 1:
                    c = floorwood[4]
                else:
                    c = floorwood[3]
            cv.set(x, y, c)

    skiff_a = draw_cloud_skiff("a")
    skiff_b = draw_cloud_skiff("b")
    dirig_a = draw_sky_dirigible("a")
    dirig_b = draw_sky_dirigible("b")

    cv.im.alpha_composite(skiff_a, (22, 12))
    cv.im.alpha_composite(skiff_b, (130, 12))
    cv.im.alpha_composite(dirig_a, (14, 62))
    cv.im.alpha_composite(dirig_b, (122, 62))
    return cv.im


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"blk={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    skiff_a = draw_cloud_skiff("a")
    skiff_b = draw_cloud_skiff("b")
    dirig_a = draw_sky_dirigible("a")
    dirig_b = draw_sky_dirigible("b")

    assert skiff_a.size == (80, 32), f"Expected (80, 32), got {skiff_a.size}"
    assert skiff_b.size == (80, 32), f"Expected (80, 32), got {skiff_b.size}"
    assert dirig_a.size == (96, 48), f"Expected (96, 48), got {dirig_a.size}"
    assert dirig_b.size == (96, 48), f"Expected (96, 48), got {dirig_b.size}"

    outputs = [
        ("pieces/si-veh-cloud-skiff-a.png", pieces_dir / "si-veh-cloud-skiff-a.png", skiff_a),
        ("pieces/si-veh-cloud-skiff-b.png", pieces_dir / "si-veh-cloud-skiff-b.png", skiff_b),
        ("pieces/si-veh-sky-dirigible-a.png", pieces_dir / "si-veh-sky-dirigible-a.png", dirig_a),
        ("pieces/si-veh-sky-dirigible-b.png", pieces_dir / "si-veh-sky-dirigible-b.png", dirig_b),
    ]

    for _, path, img in outputs:
        img.save(path)

    preview_1x = build_sky_dock_preview_1x()
    preview_4x_path = out_dir / "preview_si_b1_4x.png"
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4),
        Image.Resampling.NEAREST,
    ).save(preview_4x_path)

    print("=== Sky-Island Vehicles Verification (sky-island.json) ===")
    for label, path, _ in outputs:
        rep = verify_sprite(
            path,
            allowed_rgb,
            forbid_pure_black=True,
            check_craft=True,
        )
        print(_format_report(label, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep.errors}")

    print("\n=== 4x Preview Verification ===")
    rep_prev = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
    print(_format_report("preview_si_b1_4x.png", rep_prev))
    if not rep_prev.ok or rep_prev.palette_violations or rep_prev.alpha_violations or rep_prev.pure_black_pixels:
        raise SystemExit(f"Verification failed for preview_si_b1_4x.png: {rep_prev.errors}")


if __name__ == "__main__":
    main()
