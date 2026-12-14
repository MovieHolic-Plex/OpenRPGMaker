#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Murim Wuxia Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 Murim/Jianghu vehicle chassis
(4 variants total, 80x32 each = 5x2 tiles, facing right +x, 100% 0-degree
horizontal roof/body/axle/pole edges, generous sunlit 3/4 top planes >= 22-35%
height, zero diagonal/isometric skew, crisp dark grounded contact shadow using
ink[0] #0f1723, ZERO #000000), locked 100% to murim-wuxia.json:

  1. mu-veh-escort-wagon (80x32, 5x2 tiles) — draw_escort_wagon(variant="a"|"b")
     - "a": Martial-arts Escort Bureau (표국 마차) treasure wagon facing right —
            dark iron-strapped lacquered wooden cargo box with arched
            woven-bamboo/canvas top (>= 22% sunlit 3/4 top surface), fluttering
            triangular escort pennant flag pole at front-right corner,
            iron-bound chests visible at rear, heavy spoked wooden wheels,
            horizontal pulling shafts.
     - "b": Open-top Jianghu supply & wine-jar convoy cart loaded with
            red-sealed earthenware Shaoxing wine jars & wooden weapon crates.

  2. mu-veh-sect-carriage (80x32, 5x2 tiles) — draw_sect_carriage(variant="a"|"b")
     - "a": Noble Jianghu sect carriage facing right — upturned curved
            dark-jade/slate tiled pavilion roof (>= 24% sunlit 3/4 roof plane)
            & gold ridge finial, carved vermilion-lacquer window lattice with
            parted silk curtains, hanging red paper lantern, spoked carriage
            wheels, horizontal front shafts.
     - "b": Aristocratic imperial-style sedan palanquin (가마) resting on long
            horizontal lacquered carrying poles, jade-green & gold brocade
            canopy, tasseled eaves.

Saves:
  - pieces/mu-veh-escort-wagon-a.png
  - pieces/mu-veh-escort-wagon-b.png
  - pieces/mu-veh-sect-carriage-a.png
  - pieces/mu-veh-sect-carriage-b.png
  - preview_mu_b1_4x.png

Verifies all PNGs against murim-wuxia.json via objectgen_v2.palette.verify_sprite
(forbid_pure_black=True, pv=0, av=0, blk=0).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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
    *,
    shaft_x1: int | None = None,
) -> None:
    """Crisp dark grounded contact shadow using murim-wuxia ink[0] (#0f1723) + ink[1] tips."""
    ink = R["ink"]
    cv.hline(x0 + 4, x1 - 4, y_top, ink[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
    cv.hline(x0, x1, y_top + 2, ink[0])
    cv.set(x0, y_top + 2, ink[1])
    cv.set(x1, y_top + 2, ink[1])
    cv.hline(x0 + 3, x1 - 3, y_top + 3, ink[0])
    cv.set(x0 + 3, y_top + 3, ink[1])
    cv.set(x1 - 3, y_top + 3, ink[1])

    if shaft_x1 is not None and shaft_x1 > x1:
        # Subtle narrow ground shadow strip directly beneath horizontal front pulling shafts
        cv.hline(x1 + 2, shaft_x1 - 2, y_top + 2, ink[1])
        cv.hline(x1 + 4, shaft_x1 - 5, y_top + 2, ink[0])


def _draw_spoked_wooden_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    ornate: bool = False,
) -> None:
    """11x11 (r=5) heavy iron-rimmed 8-spoke Jianghu wooden wagon/carriage wheel."""
    ink = R["ink"]
    steel = R["steel"]
    kuro = R["kuro"]
    cha = R["cha"]
    wood = R["wood"]
    red = R["red"]
    orange = R["orange"]

    # Recessed dark wheelhouse arch shadow behind upper half of wheel
    for dy in range(-5, 1):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 34 and dy <= -1:
                cv.set(cx + dx, cy + dy, ink[0])

    # 1. Outer forged-iron tire & wooden felloe ring (dx,dy in -5..5)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            r2 = dx * dx + dy * dy
            if 18 <= r2 <= 28:
                # Outer forged-iron tire tread (NW lit steel, SE dark iron)
                if dy <= -2 and dx <= 2:
                    c = steel[4] if not ornate else steel[5]
                elif dy >= 3 or dx >= 3:
                    c = kuro[1]
                else:
                    c = steel[2]
                cv.set(cx + dx, cy + dy, c)
            elif 11 <= r2 <= 17:
                # Inner wooden felloe rim (vermilion-gilt for sect carriage, hardwood for escort wagon)
                if ornate:
                    c = red[4] if (dy <= -1 and dx <= 2) else red[2]
                else:
                    c = cha[5] if (dy <= -1 and dx <= 2) else cha[3]
                cv.set(cx + dx, cy + dy, c)
            elif r2 <= 10:
                # Dark void between spokes
                cv.set(cx + dx, cy + dy, ink[0])

    # 2. 8 crisp radial wooden spokes (+ cardinal & x diagonal)
    spoke_hi = orange[4] if ornate else cha[6]
    spoke_mid = cha[5] if ornate else cha[4]
    spoke_sh = red[2] if ornate else wood[3]

    # Cardinal spokes
    for d in (2, 3):
        cv.set(cx, cy - d, spoke_hi)       # N spoke
        cv.set(cx - d, cy, spoke_hi)       # W spoke
        cv.set(cx + d, cy, spoke_mid)      # E spoke
        cv.set(cx, cy + d, spoke_sh)       # S spoke

    # Diagonal spokes
    cv.set(cx - 2, cy - 2, spoke_hi)       # NW
    cv.set(cx + 2, cy - 2, spoke_mid)      # NE
    cv.set(cx - 2, cy + 2, spoke_mid)      # SW
    cv.set(cx + 2, cy + 2, spoke_sh)       # SE

    # 3. Center protruding iron/brass axle hub (3x3)
    hub_rim = orange[3] if ornate else steel[2]
    hub_core = orange[5] if ornate else steel[5]
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cv.set(cx + dx, cy + dy, hub_rim)
    cv.set(cx, cy, hub_core)
    cv.set(cx - 1, cy - 1, orange[4] if ornate else steel[4])


def _draw_horizontal_pulling_shafts(
    cv: Canvas,
    x_start: int,
    R: dict[str, list[RGBA]],
    *,
    lacquered: bool = False,
) -> None:
    """100% 0-degree horizontal parallel pulling shafts (끌채) facing right (+x)."""
    wood = R["wood"]
    darkwood = R["darkwood"]
    cha = R["cha"]
    red = R["red"]
    maple = R["maple"]
    steel = R["steel"]
    orange = R["orange"]

    # Far (north) horizontal shaft at y=18..19 (x=x_start..75)
    far_top = red[2] if lacquered else cha[4]
    far_bot = maple[1] if lacquered else wood[2]
    cv.hline(x_start, 74, 18, far_top)
    cv.hline(x_start, 74, 19, far_bot)
    cv.set(75, 18, orange[4] if lacquered else steel[4])
    cv.set(75, 19, orange[2] if lacquered else steel[2])

    # Transverse wooden harness yoke bar connecting far & near shafts near front tip (x=72..73)
    cv.vline(72, 19, 21, cha[5] if not lacquered else orange[4])
    cv.vline(73, 19, 21, wood[2])

    # Near (south) horizontal shaft at y=21..22 (x=x_start-1..77)
    near_top = red[4] if lacquered else cha[6]
    near_bot = maple[2] if lacquered else wood[2]
    cv.hline(x_start - 1, 76, 21, near_top)
    cv.hline(x_start - 1, 76, 22, near_bot)
    band_c = orange[4] if lacquered else steel[4]
    cv.vline(x_start + 7, 21, 22, band_c)
    cv.set(x_start + 7, 22, darkwood[2])
    # Near shaft front hitch ring & finial tip (x=76..78)
    cv.set(77, 21, orange[5] if lacquered else steel[5])
    cv.set(78, 21, orange[4] if lacquered else steel[4])
    cv.set(77, 22, orange[3] if lacquered else steel[2])
    cv.set(78, 22, darkwood[2])


def _draw_rear_escort_chests(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Iron-bound Escort Bureau treasure chests visible on rear tailgate & open rear bay."""
    wood = R["wood"]
    darkwood = R["darkwood"]
    maple = R["maple"]
    brick = R["brick"]
    cha = R["cha"]
    steel = R["steel"]
    orange = R["orange"]
    red = R["red"]

    # Horizontal rear tailgate shelf protruding left at y=20..22, x=3..12
    cv.hline(3, 12, 20, cha[5])
    cv.hline(3, 12, 21, wood[3])
    cv.hline(4, 12, 22, darkwood[2])
    cv.vline(3, 20, 21, steel[4])           # iron tailgate corner bracket

    # Lower heavy iron-bound treasure chest (x=4..13, y=13..19) with generous 3/4 lid plane
    cv.hline(5, 13, 13, darkwood[2])        # chest top back rim
    cv.hline(4, 13, 14, brick[5])           # sunlit 3/4 chest lid plane
    cv.hline(4, 13, 15, brick[4])           # chest lid bevel
    cv.hline(4, 13, 16, darkwood[2])        # lid seam shadow
    cv.rect(4, 17, 13, 19, maple[2])        # crimson-mahogany chest body
    cv.hline(5, 12, 18, brick[3])
    # Forged-iron straps & gleaming gold/brass lock plate
    cv.vline(4, 14, 19, steel[3])
    cv.vline(5, 14, 19, steel[5])
    cv.vline(12, 14, 19, steel[4])
    cv.set(8, 16, orange[5])                # gleaming brass padlock clasp
    cv.set(8, 17, orange[5])
    cv.set(9, 17, red[4])                   # red escort wax seal strip
    cv.set(9, 18, red[3])

    # Upper iron-bound strongbox stacked inside open rear arch mouth (x=6..14, y=9..12)
    cv.hline(7, 14, 9, wood[2])
    cv.hline(6, 14, 10, cha[6])             # sunlit 3/4 strongbox lid
    cv.rect(6, 11, 14, 12, wood[3])
    cv.vline(6, 10, 12, steel[4])
    cv.vline(11, 10, 12, steel[4])
    cv.set(9, 11, orange[5])                # upper strongbox brass lock


def _draw_escort_pennant_flag(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Fluttering triangular Escort Bureau pennant flag pole mounted high at front-right corner."""
    wood = R["wood"]
    cha = R["cha"]
    steel = R["steel"]
    red = R["red"]
    maple = R["maple"]
    orange = R["orange"]

    # Tall upright spear flagpole mounted at front-right corner of cargo box (x=57, y=0..15)
    cv.set(57, 0, steel[6])                 # gleaming silver spearhead tip
    cv.set(57, 1, steel[4])
    cv.set(56, 1, red[4])                   # red horsehair spear-neck tuft
    cv.set(58, 1, red[3])
    cv.vline(57, 2, 15, cha[5])
    cv.vline(58, 10, 15, wood[2])           # iron mounting bracket on front corner post
    cv.set(58, 11, steel[5])
    cv.set(58, 14, steel[5])

    # Fluttering triangular crimson-and-gold Escort Bureau pennant flying proudly above roof (x=42..56, y=1..7)
    rows = [
        (1, 52, 56),
        (2, 48, 56),
        (3, 44, 56),
        (4, 42, 56),
        (5, 46, 56),
        (6, 50, 56),
        (7, 54, 56),
    ]
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            is_top_or_tip = (x <= x0 + 1 or y == 1 or (x == x1 and y == 1))
            is_bot_edge = (
                (y == 5 and x <= 49)
                or (y == 6 and x <= 53)
                or (y == 7)
            )
            if is_top_or_tip:
                c = orange[5]
            elif is_bot_edge:
                c = orange[4]
            else:
                c = red[4] if (y <= 3 and (x + y) % 3 != 0) else (red[3] if y <= 5 else maple[3])
            cv.set(x, y, c)
        # Crisp dark crimson sel-out shadow beneath lower pennant edge where it passes over bamboo roof
        if y >= 5:
            for x in range(x0, min(55, x0 + 4) + 1):
                if y + 1 <= 8:
                    cv.set(x, y + 1, maple[0])

    # Bold golden Escort Bureau character/emblem ("鏢") centered on crimson field (x=51..54, y=3..5)
    cv.set(51, 3, orange[5])
    cv.set(54, 3, orange[5])
    cv.hline(51, 54, 4, orange[5])
    cv.set(52, 5, orange[4])
    cv.set(53, 5, orange[5])


def _draw_shaoxing_wine_jar(
    cv: Canvas,
    cx: int,
    y_top: int,
    R: dict[str, list[RGBA]],
    *,
    front_row: bool = True,
) -> None:
    """Plump bulbous earthenware Shaoxing wine jar with flat 3/4 red-cloth seal & '酒' diamond label."""
    wood = R["wood"]
    brick = R["brick"]
    aka = R["aka"]
    red = R["red"]
    orange = R["orange"]
    cream = R["cream"]

    # 1. Sunlit flat circular Red-Cloth Seal Top (y_top..y_top+1, 5px wide)
    cv.hline(cx - 2, cx + 2, y_top, red[4])
    cv.hline(cx - 1, cx + 1, y_top, red[5])
    cv.set(cx - 1, y_top, aka[7])           # sunlit red silk fold highlight
    cv.hline(cx - 2, cx + 2, y_top + 1, red[5] if front_row else red[4])
    cv.set(cx + 2, y_top + 1, red[3])

    # 2. Cinched Neck bound with Golden Hemp Cord & Ruffled Red Seal Skirt (y_top+2)
    cv.hline(cx - 2, cx + 2, y_top + 2, red[2])
    cv.hline(cx - 1, cx + 1, y_top + 2, orange[5])

    # 3. Plump Rounded Terracotta / Glazed-Clay Amphora Belly (7px wide at y_top+3..y_top+5)
    for dy in (3, 4, 5):
        y = y_top + dy
        cv.set(cx - 3, y, wood[1])          # left dark clay sel-out contour
        cv.set(cx - 2, y, brick[5] if dy == 3 else brick[4])
        cv.set(cx - 1, y, aka[6] if dy == 3 else brick[5])
        cv.set(cx, y, brick[4] if dy == 3 else brick[3])
        cv.set(cx + 1, y, brick[3] if dy == 3 else brick[2])
        cv.set(cx + 2, y, brick[2] if dy == 3 else brick[1])
        cv.set(cx + 3, y, wood[1])          # right dark clay sel-out contour

    # Tapered lower jar base (5px wide at y_top+6..y_top+7)
    for dy in (6, 7):
        y = y_top + dy
        cv.set(cx - 2, y, wood[1])
        cv.set(cx - 1, y, brick[3])
        cv.set(cx, y, brick[2])
        cv.set(cx + 1, y, brick[1])
        cv.set(cx + 2, y, wood[1])

    # 4. Classic White Diamond Paper "酒" Label pasted on front-row jar bellies!
    if front_row:
        cv.set(cx, y_top + 3, cream[6])
        cv.hline(cx - 1, cx + 1, y_top + 4, cream[6])
        cv.set(cx, y_top + 4, red[3])       # crimson "酒" character stroke
        cv.set(cx, y_top + 5, cream[5])


def draw_escort_wagon(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Murim Escort Wagon / Supply Convoy Cart facing right (+x).

    Variants:
      - 'a': Martial-arts Escort Bureau (표국 마차) treasure wagon with arched
             woven-bamboo/canvas top (>= 22% sunlit 3/4 top surface), fluttering
             triangular escort pennant flag at front-right corner, rear iron-bound
             treasure chests, iron-strapped lacquered cargo box, heavy spoked wheels.
      - 'b': Open-top Jianghu supply & wine-jar convoy cart loaded with red-sealed
             earthenware Shaoxing wine jars & wooden weapon crates.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported escort_wagon variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    steel = R["steel"]
    red = R["red"]
    orange = R["orange"]

    # 1. Grounded dark contact shadow (y=26..29, x=8..62 + front shaft shadow to x=76)
    _draw_contact_shadow(cv, 8, 62, 26, R, shaft_x1=76)

    # 2. Front horizontal pulling shafts (x=59..78, strictly 0-degree horizontal)
    _draw_horizontal_pulling_shafts(cv, 60, R, lacquered=False)

    if variant == "a":
        # 3A-1. Rear visible iron-bound treasure chests on tailgate bay (x=3..14, y=9..22)
        _draw_rear_escort_chests(cv, R)

        # 3A-2. Generous Sunlit Arched Woven-Bamboo / Oiled-Canvas 3/4 Top Plane
        # Spans y=5..12 (8px tall out of 24px wagon body height y=5..28 = 33.3% >= 22%!)
        # Strictly 0-degree horizontal ridge & longitudinal ribs (x=13..56)
        cv.hline(15, 54, 5, cha[2])             # 0-deg horizontal north sel-out contour
        cv.set(14, 6, cha[2])
        cv.set(55, 6, cha[2])

        # Sunlit woven bamboo slat weave across y=6..11 (broken into crisp 2px weave clusters)
        for y, c_hi, c_lo in [
            (6, aka[7], cha[7]),                # NW sunlit bamboo crown highlight
            (7, cha[7], aka[6]),                # bright sunlit upper 3/4 plane
            (8, cha[6], aka[5]),                # warm golden woven bamboo mid-top
            (9, cha[6], cha[5]),                # mid 3/4 curve
            (10, cha[5], cha[4]),               # lower arched shoulder
            (11, cha[4], cha[3]),               # eave roll above horizontal trim rail
        ]:
            x_left = 14 if y == 6 else 13
            x_right = 55 if y == 6 else 56
            for x in range(x_left, x_right + 1):
                c = c_hi if ((x // 2 + y) % 2 == 0) else c_lo
                cv.set(x, y, c)

        # Dark interior opening shadow along left rear arch mouth (x=13..14, y=7..11)
        cv.vline(13, 7, 11, darkwood[2])
        cv.vline(14, 8, 11, ink[0])

        # 4 Transverse bent-hardwood & iron-riveted hoop ribs across arched cover
        for rx in (15, 27, 41, 54):
            cv.vline(rx, 5, 11, wood[2])
            cv.vline(rx + 1, 6, 11, cha[4])
            cv.set(rx, 6, cha[5])               # sunlit rib crown
            cv.set(rx, 11, steel[4])            # iron eave rivet

        # Strictly 0-degree horizontal eave binding beam (y=12, x=12..57)
        cv.hline(12, 57, 12, darkwood[2])
        for rx in (15, 22, 29, 36, 43, 50, 55):
            cv.set(rx, 12, steel[5])

        # 3A-3. Dark Iron-Strapped Lacquered Wooden Cargo Box (y=13..22, x=12..56)
        cv.hline(12, 56, 13, wood[4])           # upper horizontal wood molding
        cv.hline(12, 56, 14, darkwood[4])
        cv.hline(12, 56, 15, darkwood[3])
        cv.hline(12, 56, 16, steel[3])          # strictly 0-deg horizontal mid-waist iron band
        cv.hline(12, 56, 17, darkwood[3])
        cv.hline(12, 56, 18, darkwood[2])
        cv.hline(12, 56, 19, wood[1])
        cv.hline(11, 61, 20, steel[3])          # heavy horizontal iron-bound chassis sill top
        cv.hline(11, 61, 21, darkwood[3])
        cv.hline(11, 61, 22, darkwood[1])       # strictly 0-deg horizontal underframe bottom

        # Subtle wood plank grain clusters along side box
        for x in range(16, 54, 5):
            cv.hline(x, min(53, x + 2), 14, wood[3])
            cv.hline(x + 1, min(53, x + 3), 18, darkwood[3])

        # Vertical forged-iron reinforcing straps & silver rivets
        for sx in (13, 22, 34, 46, 55):
            cv.vline(sx, 13, 21, steel[2])
            cv.set(sx, 13, steel[5])
            cv.set(sx, 16, steel[6])
            cv.set(sx, 20, steel[5])

        # Escort Bureau vermilion-and-gold crest plaque centered on cargo wall (x=25..31, y=13..18)
        cv.rect(25, 13, 31, 18, red[2])
        cv.rect(26, 14, 30, 17, darkwood[1])
        cv.set(28, 14, orange[5])               # gold bureau crest motif
        cv.hline(27, 29, 15, orange[5])
        cv.set(27, 16, orange[4])
        cv.set(29, 16, orange[4])
        cv.set(28, 17, orange[4])

        # Front driver bench & footboard (x=57..62, y=15..22) + small brass road lantern
        cv.hline(57, 61, 15, floorwood[5])      # sunlit 3/4 driver seat plank top
        cv.hline(57, 61, 16, cha[5])
        cv.rect(57, 17, 60, 19, wood[2])
        cv.hline(59, 63, 19, cha[5])            # horizontal front footboard step
        # Hanging brass escort road lantern under front eave (x=60..62, y=11..14)
        cv.hline(58, 61, 11, steel[4])          # iron lantern arm protruding right
        cv.rect(60, 12, 62, 14, orange[4])
        cv.set(61, 13, orange[5])
        cv.hline(60, 62, 14, wood[2])

        # 3A-4. Fluttering Triangular Escort Pennant Flag Pole at front-right corner!
        _draw_escort_pennant_flag(cv, R)

    else:
        # Variant 'b': Open-top Jianghu Supply & Wine-Jar Convoy Cart
        # Back-row Shaoxing earthenware wine jars staggered in 3/4 depth (cx=18, 27, y=6..13)
        for jx in (18, 27):
            _draw_shaoxing_wine_jar(cv, jx, 6, R, front_row=False)

        # Front-row plump bulbous Shaoxing wine jars with white '酒' labels (cx=14, 23, y=10..17)
        for jx in (14, 23):
            _draw_shaoxing_wine_jar(cv, jx, 10, R, front_row=True)

        # Stacked Wooden Weapon Crates & Bundled Jianghu Broadsword/Spear Case (x=32..55, y=5..18)
        # Upper long lacquered sword/spear rack box resting atop weapon crate (x=35..53, y=5..8)
        cv.hline(35, 53, 5, wood[2])
        cv.hline(35, 53, 6, cha[7])             # sunlit 3/4 top of sword case
        cv.hline(35, 53, 7, cha[5])
        cv.hline(35, 53, 8, darkwood[3])
        # Brass clasps + wrapped steel broadsword hilt & crimson sword-pommel tassel at front
        for bx in (37, 44, 51):
            cv.vline(bx, 6, 8, orange[4])
        cv.hline(54, 56, 6, steel[6])           # protruding wrapped sword pommel/guard
        cv.set(55, 7, orange[5])
        cv.vline(56, 7, 9, red[4])              # hanging crimson sword tassel!

        # Main Heavy Wooden Weapon Crate with wide sunlit 3/4 plank top (x=32..55, y=9..18)
        # Sunlit 3/4 crate lid plane: y=9..12 (4px deep horizontal plank top)
        cv.hline(32, 55, 9, wood[2])
        cv.hline(33, 54, 10, cha[7])
        cv.hline(33, 54, 11, floorwood[5])
        cv.hline(33, 54, 12, cha[6])
        cv.hline(34, 53, 11, cha[5])            # horizontal lid plank seam
        for cx_br in (33, 43, 44, 54):
            cv.vline(cx_br, 10, 12, steel[3])
            cv.set(cx_br, 10, steel[5])

        # Vertical crate front wall (y=13..18, x=32..55)
        cv.hline(32, 55, 13, wood[3])
        cv.rect(33, 14, 54, 17, cha[4])
        cv.hline(33, 54, 15, cha[5])
        cv.vline(32, 10, 17, wood[2])
        cv.vline(43, 10, 17, wood[2])           # dual-crate divider seam
        cv.vline(44, 10, 17, wood[1])
        cv.vline(55, 10, 17, wood[1])
        # Iron corner straps & hemp lashing ropes across weapon crates
        for sx in (33, 42, 45, 54):
            cv.vline(sx, 13, 17, steel[3])
        cv.vline(38, 9, 18, orange[4])          # vertical hemp tie-down rope
        cv.vline(49, 9, 18, orange[4])

        # Open-Top Slatted Wooden Side-Rail & Heavy Flatbed Sill (x=9..61, y=16..22)
        cv.hline(9, 56, 16, cha[6])             # strictly 0-deg horizontal upper guardrail
        cv.hline(9, 56, 17, wood[3])
        for post_x in (9, 18, 28, 36, 46, 56):
            cv.vline(post_x, 15, 20, wood[2])
            cv.set(post_x, 15, cha[7])
            cv.set(post_x, 19, steel[5])        # stake iron bolt

        # Heavy 0-degree horizontal flatbed timber beam & iron underframe (y=19..22, x=9..61)
        cv.hline(9, 61, 19, floorwood[4])
        cv.hline(9, 61, 20, steel[3])
        cv.hline(9, 61, 21, darkwood[3])
        cv.hline(9, 61, 22, darkwood[1])
        for rx in range(11, 60, 6):
            cv.set(rx, 20, steel[5])

        # Front driver footboard & coiled hemp supply rope + drinking wine gourd (x=57..62, y=14..19)
        cv.rect(57, 15, 60, 18, cha[5])
        cv.hline(57, 60, 14, aka[6])            # coiled rope top highlight
        cv.hline(57, 60, 16, wood[3])
        cv.set(61, 15, orange[5])               # golden wine gourd tied at front stake
        cv.set(61, 16, red[4])
        cv.set(61, 17, orange[4])

    # 4. Two Heavy 11x11 Spoked Wooden Wheels on 100% 0-degree Horizontal Axle (cy=23 -> y=18..28)
    _draw_spoked_wooden_wheel(cv, 20, 23, R, ornate=False)
    _draw_spoked_wooden_wheel(cv, 48, 23, R, ornate=False)

    return cv.im


def _draw_sect_pavilion_roof(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Upturned curved dark-jade/slate tiled pavilion roof (>= 24% height) & gold ridge finial."""
    kawara = R["kawara"]
    rooftile = R["rooftile"]
    teal = R["teal"]
    foliage = R["foliage"]
    darkwood = R["darkwood"]
    orange = R["orange"]
    cha = R["cha"]

    # 1. Sculpted Gold Lotus Ridge Finial (x=34..36, y=1..3) & Twin Dragon-Tail Ridge Tips (치미)
    cv.set(35, 1, orange[5])
    cv.hline(34, 36, 2, orange[5])
    cv.set(36, 2, orange[4])
    cv.hline(33, 37, 3, orange[4])
    cv.set(35, 3, orange[5])

    # Left & right upturned golden ridge-end ornaments (x=15..16 & x=54..55, y=2..3)
    cv.set(15, 2, orange[5])
    cv.hline(15, 16, 3, orange[4])
    cv.set(55, 2, orange[5])
    cv.hline(54, 55, 3, orange[4])

    # Strictly 0-degree horizontal glazed dark-jade/slate roof ridge beam (용마루, x=17..53, y=3..4)
    cv.hline(17, 32, 3, kawara[1])
    cv.hline(38, 53, 3, kawara[1])
    cv.hline(16, 54, 4, rooftile[5])
    for x in range(17, 54, 3):
        cv.set(x, 4, teal[3])                   # glazed dark-jade ridge joints
    cv.hline(33, 37, 4, orange[3])              # finial collar seat

    # 2. Generous Sunlit 3/4 Dark-Jade & Qingwa Blue-Slate Glazed Tile Slope
    # Spans y=4..10 (total roof y=1..11 = 11px / 28px = 39.3% >= 24%!)
    # Rich deep dark-jade & slate tile ribs (distinct from bright emerald brocade on variant b)
    tile_rows = [
        (5, 14, 56, teal[3], kawara[2], rooftile[5]),
        (6, 13, 57, kawara[4], teal[1], teal[4]),
        (7, 12, 58, teal[2], kawara[2], kawara[5]),
        (8, 11, 59, kawara[3], foliage[1], teal[3]),
        (9, 10, 60, teal[1], kawara[1], kawara[4]),
    ]
    for y, x0, x1, c_rib, c_chan, c_glint in tile_rows:
        for x in range(x0, x1 + 1):
            mod = x % 3
            if mod == 0:
                c = c_glint if (y <= 7 and x < 48) else c_rib
            elif mod == 1:
                c = c_rib
            else:
                c = c_chan
            cv.set(x, y, c)
        cv.set(x0, y, kawara[0])
        cv.set(x1, y, kawara[0])

    # 3. Upturned Flying Pavilion Eave Corners (비첨, left x=8..11, right x=59..62, y=7..9)
    cv.set(8, 7, orange[5])
    cv.hline(9, 11, 8, teal[3])
    cv.set(9, 8, orange[4])
    cv.set(10, 9, orange[4])

    cv.set(62, 7, orange[5])
    cv.hline(59, 61, 8, teal[3])
    cv.set(61, 8, orange[4])
    cv.set(60, 9, orange[4])

    # 4. Strictly 0-degree Horizontal Gilded Eave Drip-Tile Line (막새기와, y=10..11, x=11..59)
    for x in range(11, 60):
        cv.set(x, 10, orange[5] if (x % 2 == 1) else kawara[1])
    cv.hline(12, 58, 11, darkwood[2])           # crisp horizontal eave underside soffit
    cv.hline(14, 56, 11, cha[2])


def _draw_hanging_red_lantern(
    cv: Canvas,
    cx: int,
    y_cord: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Glowing red silk/paper Jianghu carriage lantern suspended freely from eave tip."""
    darkwood = R["darkwood"]
    red = R["red"]
    orange = R["orange"]
    aka = R["aka"]

    cv.set(cx, y_cord, orange[5])               # gold suspension cord under upturned eave
    cv.hline(cx - 1, cx + 1, y_cord + 1, darkwood[2])  # top lacquer cap
    cv.set(cx, y_cord + 1, orange[5])
    # Plump 5px-wide glowing red paper lantern body
    for dy, c_edge, c_core in [
        (2, red[3], orange[5]),
        (3, red[4], aka[7]),
        (4, red[3], orange[4]),
    ]:
        cv.set(cx - 2, y_cord + dy, red[2])
        cv.set(cx - 1, y_cord + dy, c_edge)
        cv.set(cx, y_cord + dy, c_core)
        cv.set(cx + 1, y_cord + dy, c_edge)
        cv.set(cx + 2, y_cord + dy, red[2])
    cv.hline(cx - 1, cx + 1, y_cord + 5, darkwood[2])  # bottom lacquer cap
    cv.set(cx, y_cord + 5, orange[4])
    # Swaying crimson-and-gold silk tassel
    cv.set(cx, y_cord + 6, red[4])
    cv.set(cx, y_cord + 7, orange[4])


def draw_sect_carriage(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Noble Jianghu Sect Carriage / Imperial Sedan Palanquin facing right (+x).

    Variants:
      - 'a': Noble Jianghu sect carriage facing right — upturned curved dark-jade/slate
             tiled pavilion roof (>= 24% height) & gold ridge finial, carved
             vermilion-lacquer window lattice with parted silk curtains, hanging
             red paper lantern, ornate spoked carriage wheels, front shafts.
      - 'b': Aristocratic imperial-style sedan palanquin (가마) resting on long
             100% 0-degree horizontal lacquered carrying poles, jade-green & gold
             brocade canopy (>= 26% height), tasseled eaves.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported sect_carriage variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    glass = R["glass"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cha = R["cha"]
    red = R["red"]
    maple = R["maple"]
    orange = R["orange"]
    teal = R["teal"]
    foliage = R["foliage"]
    cream = R["cream"]

    if variant == "a":
        # 1. Grounded dark contact shadow (y=26..29, x=10..62 + front shaft shadow to x=76)
        _draw_contact_shadow(cv, 10, 62, 26, R, shaft_x1=76)

        # 2. Horizontal vermilion-lacquered pulling shafts (x=59..78)
        _draw_horizontal_pulling_shafts(cv, 60, R, lacquered=True)

        # 3. Upturned Dark-Jade / Slate Tiled Pavilion Roof (y=1..11, x=8..62)
        _draw_sect_pavilion_roof(cv, R)

        # 4. Carved Vermilion-Lacquer Pavilion Cabin (y=12..22, x=15..55)
        cv.hline(15, 55, 12, red[3])
        for gx in range(17, 54, 4):
            cv.set(gx, 12, orange[4])

        # Vermilion structural corner & window-frame pillars (주칠 기둥)
        for px0, px1 in [(15, 16), (25, 26), (44, 45), (54, 55)]:
            cv.vline(px0, 12, 20, red[4])
            cv.vline(px1, 12, 20, maple[2])
            cv.set(px0, 13, orange[5])          # gold capital collar
            cv.set(px0, 20, orange[4])          # gold base collar

        # Left & right carved vermilion lacquer side panels (x=17..24 & x=46..53, y=13..20)
        for sx0, sx1 in [(17, 24), (46, 53)]:
            cv.rect(sx0, 13, sx1, 20, maple[2])
            cv.rect(sx0 + 1, 14, sx1 - 1, 19, red[2])
            cv.hline(sx0 + 1, sx1 - 1, 14, cha[6])
            cv.hline(sx0 + 1, sx1 - 1, 19, cha[5])
            mx = (sx0 + sx1) // 2
            cv.hline(mx - 1, mx + 1, 16, orange[5])
            cv.hline(mx - 1, mx + 1, 17, orange[4])

        # Central Ceremonial Window Lattice with Parted Silk Curtains (x=27..43, y=13..18)
        cv.rect(27, 13, 43, 18, orange[4])      # gilded carved window frame
        cv.rect(28, 14, 42, 18, ink[0])         # deep interior cabin shadow
        # Carved vermilion lattice muntins & warm interior tea-lantern sheen (x=33..37)
        cv.rect(33, 14, 37, 18, glass[1])
        cv.vline(35, 14, 18, red[3])
        cv.hline(33, 37, 16, red[3])
        cv.set(34, 15, orange[3])
        cv.set(36, 15, orange[3])

        # Parted celadon-cream silk curtains draped left (x=28..32) & right (x=38..42)
        for lx in range(28, 33):
            sh = cream[6] if lx in (28, 30) else teal[5]
            cv.vline(lx, 14, 16, sh)
        cv.hline(28, 31, 17, teal[4])
        cv.hline(28, 30, 18, teal[3])
        cv.set(31, 16, orange[5])               # gold silk tieback knot!

        for rx in range(38, 43):
            sh = cream[6] if rx in (40, 42) else teal[5]
            cv.vline(rx, 14, 16, sh)
        cv.hline(39, 42, 17, teal[4])
        cv.hline(40, 42, 18, teal[3])
        cv.set(39, 16, orange[5])               # gold silk tieback knot!

        # Carved wainscot apron below central window (x=27..43, y=19..20)
        cv.hline(27, 43, 19, red[3])
        cv.hline(27, 43, 20, maple[2])
        for gx in (29, 32, 35, 38, 41):
            cv.set(gx, 19, orange[5])

        # Front driver veranda deck (x=56..60, y=17..20) & rear trunk step (x=11..14, y=18..20)
        cv.hline(56, 59, 17, orange[5])         # low carved veranda rail
        cv.hline(56, 59, 18, red[3])
        cv.hline(56, 61, 19, cha[6])            # sunlit 3/4 veranda deck
        cv.hline(56, 61, 20, maple[2])

        cv.hline(11, 14, 18, cha[6])
        cv.rect(11, 19, 14, 20, maple[2])
        cv.set(12, 19, orange[4])

        # Strictly 0-degree horizontal carved chassis base beam (x=11..61, y=21..22)
        cv.hline(11, 61, 21, darkwood[3])
        cv.hline(11, 61, 22, darkwood[1])
        for gx in range(13, 60, 4):
            cv.set(gx, 21, orange[4])

        # 5. Hanging Red Paper Lantern suspended cleanly in open air under front flying eave (cx=62, y=8..15)
        _draw_hanging_red_lantern(cv, 62, 8, R)

        # 6. Two Ornate Vermilion-and-Gold 11x11 Spoked Carriage Wheels (cx=22 & 48, cy=23)
        _draw_spoked_wooden_wheel(cv, 22, 23, R, ornate=True)
        _draw_spoked_wooden_wheel(cv, 48, 23, R, ornate=True)

    else:
        # Variant 'b': Aristocratic Imperial-Style Sedan Palanquin (가마) on Long Horizontal Poles
        # 1. Grounded dark contact shadow under cabin trestle feet (x=19..60, y=25..28)
        #    + soft ground drop-shadow strips beneath the elevated long horizontal carrying poles!
        _draw_contact_shadow(cv, 19, 60, 25, R)
        cv.hline(5, 18, 28, ink[1])
        cv.hline(8, 16, 28, ink[0])
        cv.hline(61, 75, 28, ink[1])
        cv.hline(63, 72, 28, ink[0])

        # 2. Far (North) Long 100% 0-degree Horizontal Lacquered Carrying Pole (y=17..18, x=5..74)
        cv.hline(6, 22, 17, red[3])
        cv.hline(6, 22, 18, maple[1])
        cv.hline(57, 73, 17, red[3])
        cv.hline(57, 73, 18, maple[1])
        # Gilded bronze lotus pole-end finials on far pole (x=4..5 & x=74..75)
        cv.hline(4, 5, 17, orange[5])
        cv.hline(4, 5, 18, orange[3])
        cv.hline(74, 75, 17, orange[5])
        cv.hline(74, 75, 18, orange[3])

        # Woven silk/leather bearer cross-straps linking far & near poles at rear (x=10..11) & front (x=67..68)
        for bx in (10, 11, 67, 68):
            cv.vline(bx, 18, 20, cha[6] if bx % 2 == 0 else cha[4])

        # 3. Generous Jade-Green & Gold Brocade Canopy (y=1..11, x=18..61 -> 11px / 27px = 40.7% height!)
        # Imperial Gold Lotus-Sphere Finial (금보주, x=38..40, y=1..3)
        cv.set(39, 1, orange[5])
        cv.hline(38, 40, 2, orange[5])
        cv.set(40, 2, orange[4])
        cv.hline(35, 43, 3, orange[4])
        cv.hline(37, 41, 3, orange[5])

        # Sunlit 3/4 Emerald Jade-Green Silk Canopy Woven with Gold Brocade Embroidery (y=4..8)
        canopy_rows = [
            (4, 24, 55, teal[5], foliage[6], teal[4]),
            (5, 22, 57, teal[5], teal[4], foliage[5]),
            (6, 21, 58, teal[4], teal[3], foliage[4]),
            (7, 20, 59, teal[3], foliage[3], teal[2]),
            (8, 19, 60, teal[2], foliage[2], teal[3]),
        ]
        for y, x0, x1, c_hi, c_alt, c_sh in canopy_rows:
            for x in range(x0, x1 + 1):
                if ((x - 23) % 6 == 0 and y in (5, 7)) or ((x - 26) % 6 == 0 and y == 6):
                    c = orange[5] if y <= 6 else orange[4]
                else:
                    c = c_hi if ((x + y) % 3 != 0 and x < 50) else (c_alt if x < 44 else c_sh)
                cv.set(x, y, c)
            cv.set(x0, y, teal[0])
            cv.set(x1, y, teal[0])

        # 4 Gilded canopy structural ribs radiating down the 3/4 brocade dome
        for rx in (25, 34, 44, 54):
            cv.vline(rx, 4 if 25 < rx < 54 else 5, 8, orange[4])
            cv.set(rx, 5, orange[5])

        # Upturned Gilded Phoenix Eave Tips at left (x=17..19) & right (x=60..62, y=7..8)
        cv.set(17, 7, orange[5])
        cv.hline(18, 19, 8, orange[4])
        cv.set(62, 7, orange[5])
        cv.hline(60, 61, 8, orange[4])

        # 4. Strictly 0-degree Horizontal Gold Brocade Valance & Tasseled Eaves (y=9..12, x=19..60)
        for x in range(19, 61):
            cv.set(x, 9, orange[5] if (x % 2 == 0) else orange[3])
            cv.set(x, 10, red[3] if (x % 3 != 0) else orange[4])
        # Lush hanging crimson-red & gold silk eave tassels (y=11..12)
        for x in range(20, 60):
            if x % 3 == 0:
                cv.set(x, 11, orange[5])
                cv.set(x, 12, orange[4])
            elif x % 3 == 1:
                cv.set(x, 11, red[4])
                cv.set(x, 12, red[3])
            else:
                cv.set(x, 11, darkwood[1])

        # 5. Aristocratic Carved Palanquin Cabin (y=13..23, x=22..57)
        for px0, px1 in [(22, 23), (31, 32), (46, 47), (55, 56)]:
            cv.vline(px0, 12, 21, red[4])
            cv.vline(px1, 12, 21, maple[2])
            cv.set(px0, 12, orange[5])

        # Left & right brocade-inlaid lacquer side panels (x=24..30 & x=48..54, y=13..19)
        for sx0, sx1 in [(24, 30), (48, 54)]:
            cv.rect(sx0, 13, sx1, 19, maple[2])
            cv.rect(sx0 + 1, 14, sx1 - 1, 18, teal[1])
            mx = (sx0 + sx1) // 2
            cv.set(mx, 15, orange[5])
            cv.hline(mx - 1, mx + 1, 16, orange[5])
            cv.set(mx, 17, orange[4])

        # Central Window with Gilded Fretwork & Parted Jade-Gold Silk Curtains (x=33..45, y=13..18)
        cv.rect(33, 13, 45, 18, orange[4])
        cv.rect(34, 14, 44, 18, ink[0])
        cv.rect(38, 14, 40, 18, glass[1])
        cv.vline(39, 14, 18, orange[4])
        cv.hline(38, 40, 16, orange[4])
        # Parted jade-green & cream-gold silk curtains (left x=34..37, right x=41..44)
        for lx in range(34, 38):
            cv.vline(lx, 14, 16, cream[6] if lx == 35 else teal[5])
        cv.hline(34, 36, 17, teal[4])
        cv.set(37, 16, red[4])
        for rx in range(41, 45):
            cv.vline(rx, 14, 16, cream[6] if rx == 43 else teal[5])
        cv.hline(42, 44, 17, teal[4])
        cv.set(41, 16, red[4])

        # Front right rolled jade-bamboo blind accent (x=57, y=13..19) + hanging red tassel pendant at front eave (x=62)
        cv.vline(57, 13, 19, teal[3])
        cv.set(57, 14, orange[5])
        cv.set(57, 17, orange[4])
        # Delicate imperial gold-and-crimson knotted silk eave pendant hanging from front phoenix tip (x=62, y=8..14)
        cv.set(62, 8, orange[4])
        cv.hline(61, 63, 9, orange[5])
        cv.set(62, 10, teal[4])                 # carved jade bi-disc knot!
        cv.hline(61, 63, 10, teal[5])
        cv.set(62, 10, orange[5])
        cv.vline(62, 11, 14, red[4])            # long swaying crimson silk tassel
        cv.set(61, 13, red[3])
        cv.set(63, 13, red[3])

        # Lower carved wainscot below window (x=33..45, y=19)
        cv.hline(33, 45, 19, red[3])
        for gx in (35, 39, 43):
            cv.set(gx, 19, orange[5])

        # 6. Near (South) Long 100% 0-degree Horizontal Lacquered Carrying Pole (y=20..21, x=2..77)
        cv.hline(4, 75, 20, red[4])
        cv.hline(4, 75, 21, maple[2])
        cv.hline(2, 4, 20, orange[5])
        cv.hline(2, 4, 21, orange[3])
        cv.set(2, 19, orange[5])
        cv.hline(75, 77, 20, orange[5])
        cv.hline(75, 77, 21, orange[3])
        cv.set(77, 19, orange[5])
        for mx in (23, 24, 39, 54, 55):
            cv.vline(mx, 20, 21, orange[5] if mx % 2 == 1 else orange[3])

        # 7. Strictly 0-degree Horizontal Gilded Lotus Plinth & Carved Resting Trestle Feet (y=22..26)
        cv.hline(21, 58, 22, darkwood[3])
        for lx in range(22, 58, 3):
            cv.set(lx, 22, orange[4])
        cv.hline(21, 58, 23, darkwood[1])

        for fx0, fx1 in [(23, 26), (52, 55)]:
            cv.rect(fx0, 24, fx1, 25, wood[3])
            cv.hline(fx0, fx1, 24, cha[5])
            cv.hline(fx0 - 1, fx1 + 1, 26, orange[4])
            cv.set(fx0 - 1, 26, wood[2])
            cv.set(fx1 + 1, 26, wood[2])

    return cv.im


def build_flagstone_preview_1x() -> Image.Image:
    """Compose all 4 variants onto a 208x96 (13x6 tiles) Jiangnan blue-stone road scene."""
    R = _get_ramps()
    w, h = 208, 96
    cv = Canvas(w, h)

    stone = R["stone"]
    flagstone = R["flagstone"]
    pavement = R["pavement"]
    earth = R["earth"]
    soil = R["soil"]
    moss = R["moss"]

    # Top mossy granite curb & earthen shoulder (y=0..9)
    cv.rect(0, 0, w - 1, 4, earth[2])
    for x in range(3, w, 9):
        cv.hline(x, min(w - 1, x + 2), 2, earth[4])
        cv.set((x + 4) % w, 3, moss[3])
    cv.hline(0, w - 1, 5, stone[5])             # sunlit granite curb top
    cv.rect(0, 6, w - 1, 7, stone[4])
    cv.hline(0, w - 1, 8, stone[2])             # curb vertical riser
    cv.hline(0, w - 1, 9, stone[0])             # gutter shadow

    # Jiangnan blue-grey granite flagstone roadway (청회 화강석 가도, y=10..87)
    for y in range(10, 88):
        row_band = (y - 10) // 8
        is_mortar_h = ((y - 10) % 8 == 0)
        for x in range(w):
            stag = (row_band % 2) * 10
            is_mortar_v = ((x + stag) % 20 == 0)
            if is_mortar_h or is_mortar_v:
                c = flagstone[1] if (x + y) % 5 != 0 else moss[1]
            else:
                slab_id = ((x + stag) // 20 + row_band * 3) % 4
                base = [flagstone[3], pavement[3], flagstone[2], stone[3]][slab_id]
                if (y - 10) % 8 == 1:
                    base = flagstone[4] if slab_id % 2 == 0 else pavement[4]
                c = base
            cv.set(x, y, c)

    # Center carved stone drainage / lane median strip (y=48..50)
    cv.hline(0, w - 1, 48, stone[4])
    cv.hline(0, w - 1, 49, flagstone[1])
    for x in range(6, w - 6, 12):
        cv.hline(x, x + 3, 49, stone[0])
    cv.hline(0, w - 1, 50, stone[2])

    # Bottom granite curb & earthen verge (y=88..95)
    cv.hline(0, w - 1, 88, stone[0])
    cv.hline(0, w - 1, 89, stone[5])
    cv.rect(0, 90, w - 1, 91, stone[3])
    cv.hline(0, w - 1, 92, soil[2])
    cv.rect(0, 93, w - 1, 95, earth[1])

    scene = cv.im
    # Top row (y=13): Escort Wagon variants a & b (each 80x32)
    scene.alpha_composite(draw_escort_wagon("a"), (16, 13))
    scene.alpha_composite(draw_escort_wagon("b"), (112, 13))

    # Bottom row (y=54): Sect Carriage variants a & b (each 80x32)
    scene.alpha_composite(draw_sect_carriage("a"), (16, 54))
    scene.alpha_composite(draw_sect_carriage("b"), (112, 54))

    return scene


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

    variants = [
        ("mu-veh-escort-wagon-a.png", draw_escort_wagon("a")),
        ("mu-veh-escort-wagon-b.png", draw_escort_wagon("b")),
        ("mu-veh-sect-carriage-a.png", draw_sect_carriage("a")),
        ("mu-veh-sect-carriage-b.png", draw_sect_carriage("b")),
    ]

    print("=== 4 Canonical Murim Vehicle Pieces (1x) ===")
    for fname, img in variants:
        assert img.size == (80, 32), f"{fname}: expected (80, 32), got {img.size}"
        out_path = pieces_dir / fname
        img.save(out_path)
        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class="truck-side",
            check_craft=True,
        )
        print(_format_report(f"pieces/{fname}", rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification FAILED for {fname}: {rep.errors}")

    preview_4x_path = out_dir / "preview_mu_b1_4x.png"
    preview_1x = build_flagstone_preview_1x()
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4),
        Image.Resampling.NEAREST,
    ).save(preview_4x_path)

    print("\n=== 4x Preview Sheet Verification ===")
    rep4 = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
    print(_format_report("preview_mu_b1_4x.png", rep4))
    if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
        raise SystemExit(f"Verification FAILED for preview_mu_b1_4x.png: {rep4.errors}")


if __name__ == "__main__":
    main()
