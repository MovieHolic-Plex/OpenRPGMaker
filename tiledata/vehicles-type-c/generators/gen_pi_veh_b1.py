#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Pirate Isles Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 vehicle chassis (4 variants total)
for `pirate_isles`, locked 100% to `harness/object-gen-v2/palettes/pirate-isles.json`
(facing right `+x`, 100% 0-degree horizontal gunwale/bed/axle edges, generous sunlit
3/4 top deck / cargo plane >= 24% height, zero diagonal/isometric skew, crisp dark
grounded contact shadow using ink[0], ZERO #000000):

  1. `pi-veh-corsair-boat` (80x32, 5x2 tiles) — `draw_corsair_boat(variant="a"|"b")`
     - `pi-veh-corsair-boat-a`: Docked pirate wooden jolly-boat / corsair tender facing
       right — broad sunlit 3/4 weathered planked interior & thwart benches (>= 24%
       height), crimson-trimmed gunwale, furled canvas sail & stowed oars, brass stern
       lantern, grounded shadow/waterline edge.
     - `pi-veh-corsair-boat-b`: Whaler smuggler longboat loaded with oak rum kegs,
       iron-bound treasure chest, coiled harpoon rope, teal-painted hull stripe.

  2. `pi-veh-rum-dray` (64x32, 4x2 tiles) — `draw_rum_dray(variant="a"|"b")`
     - `pi-veh-rum-dray-a`: Port Royale heavy dockside wooden rum-barrel dray cart
       facing right — sunlit 3/4 plank flatbed carrying three iron-hooped oak rum
       barrels & rope-tied crates, heavy spoked wooden wheels, front draft handles.
     - `pi-veh-rum-dray-b`: Pirate quartermaster's munitions & plunder cart carrying a
       brass swivel cannon barrel, stacked cannonballs, and a locked gold-trimmed
       strongbox.

Saves:
  - pieces/pi-veh-corsair-boat-a.png
  - pieces/pi-veh-corsair-boat-b.png
  - pieces/pi-veh-rum-dray-a.png
  - pieces/pi-veh-rum-dray-b.png
  - preview_pi_b1_4x.png

Verifies every PNG against pirate-isles.json via objectgen_v2.palette.verify_sprite
(pv=0, av=0, pure_black=0).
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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


def _draw_boat_waterline_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark maritime waterline & grounded contact shadow using ink[0..2] + glass[1..2]."""
    ink = R["ink"]
    glass = R["glass"]
    teal = R["teal"]

    cv.hline(x0 + 2, x1 - 4, y_top, ink[0])
    cv.hline(x0, x1 - 1, y_top + 1, ink[0])
    cv.set(x0, y_top + 1, ink[1])
    cv.set(x1, y_top + 1, glass[2])
    cv.hline(x0 + 1, x1 - 2, y_top + 2, ink[1])
    # Subtle broken lagoon foam / wet hull reflection ticks along waterline
    for wx in range(x0 + 4, x1 - 4, 9):
        cv.hline(wx, wx + 2, y_top + 2, glass[2])
        cv.set(wx + 1, y_top + 1, teal[1])
    cv.hline(x0 + 5, x1 - 7, y_top + 3, ink[2])
    for wx in range(x0 + 8, x1 - 9, 11):
        cv.hline(wx, wx + 1, y_top + 3, glass[1])


def _draw_dray_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark grounded contact shadow using ink[0] (#0d1726) + ink[1..2] soft tips."""
    ink = R["ink"]
    cv.hline(x0 + 3, x1 - 3, y_top, ink[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
    cv.hline(x0, x1, y_top + 2, ink[0])
    cv.set(x0, y_top + 2, ink[1])
    cv.set(x1, y_top + 2, ink[1])
    cv.hline(x0 + 3, x1 - 3, y_top + 3, ink[1])
    cv.set(x0 + 3, y_top + 3, ink[2])
    cv.set(x1 - 3, y_top + 3, ink[2])


def _draw_brass_stern_lantern(cv: Canvas, x: int, y: int, R: dict[str, list[RGBA]]) -> None:
    """Gleaming brass stern lantern on wrought-iron gooseneck bracket (x..x+4, y..y+6)."""
    steel = R["steel"]
    rooftile = R["rooftile"]
    orange = R["orange"]
    yellow = R["yellow"]
    wood = R["wood"]

    # Iron gooseneck mounting bracket rising from stern transom
    cv.vline(x + 2, y + 5, y + 7, steel[2])
    cv.set(x + 1, y + 6, steel[3])
    # Conical brass chimney cap
    cv.set(x + 2, y, rooftile[4])
    cv.hline(x + 1, x + 3, y + 1, rooftile[5])
    cv.set(x + 1, y + 1, yellow[5])
    # Warm glowing amber glass lantern housing
    cv.vline(x + 1, y + 2, y + 3, orange[4])
    cv.vline(x + 2, y + 2, y + 3, yellow[5])
    cv.set(x + 2, y + 2, rooftile[6])
    cv.vline(x + 3, y + 2, y + 3, rooftile[4])
    # Brass base plate
    cv.hline(x + 1, x + 3, y + 4, rooftile[3])
    cv.set(x + 2, y + 4, rooftile[5])
    cv.set(x, y + 2, wood[2])


def _draw_rum_keg_34(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    R: dict[str, list[RGBA]],
    *,
    brand_red: bool = True,
) -> None:
    """Draw a coopered 3/4 oak rum barrel lying horizontally (x0..x0+w-1, y0..y0+h-1)."""
    cha = R["cha"]
    wood = R["wood"]
    cedar = R["cedar"]
    steel = R["steel"]
    kuro = R["kuro"]
    red = R["red"]
    cream = R["cream"]

    x1 = x0 + w - 1
    y1 = y0 + h - 1

    # Rounded barrel stave silhouette
    cv.hline(x0 + 1, x1 - 1, y0, wood[2])  # material-tinted upper outline
    cv.hline(x0 + 1, x1 - 1, y1, wood[0])  # dark underside outline
    cv.vline(x0, y0 + 1, y1 - 1, wood[1])
    cv.vline(x1, y0 + 1, y1 - 1, wood[1])

    # Stave rows from sunlit 3/4 top down to shaded belly
    for dy in range(1, h - 1):
        py = y0 + dy
        if dy == 1:
            c = cha[6]
        elif dy == 2:
            c = cha[7]
        elif dy == 3:
            c = cha[5]
        elif dy == 4:
            c = cedar[4]
        elif dy == 5:
            c = cha[4]
        elif dy == 6:
            c = cha[3]
        else:
            c = wood[2]
        cv.hline(x0 + 1, x1 - 1, py, c)

    # Horizontal stave seam shadow lines to break up flat fills
    if h >= 8:
        cv.hline(x0 + 1, x1 - 2, y0 + 3, cha[4])
        cv.hline(x0 + 1, x1 - 2, y0 + 5, wood[3])

    # Right circular recessed barrel head (3/4 visible end face)
    for dy in range(2, h - 2):
        cv.set(x1 - 1, y0 + dy, wood[3] if dy > 3 else cha[4])

    # Twin wrought-iron barrel hoops
    h_left = x0 + 2
    h_right = x1 - 2
    for hx in (h_left, h_right):
        cv.set(hx, y0, steel[2])
        for dy in range(1, h - 1):
            py = y0 + dy
            if dy <= 2:
                hc = steel[5]
            elif dy <= 4:
                hc = steel[3]
            else:
                hc = kuro[2]
            cv.set(hx, py, hc)
        cv.set(hx, y1, kuro[1])

    # Cork bung stopper on sunlit top & optional crimson rum stencil mark
    mid_x = (x0 + x1) // 2
    cv.set(mid_x, y0 + 2, cream[5])
    if brand_red and w >= 9:
        cv.set(mid_x - 1, y0 + 4, red[3])
        cv.set(mid_x, y0 + 4, red[4])


def draw_corsair_boat(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Pirate Isles Type C Orthographic 3/4 Corsair Boat facing right.

    Variants:
      - 'a': Docked pirate wooden jolly-boat / corsair tender — broad sunlit 3/4
             weathered planked interior & thwart benches (>= 24% height), crimson-trimmed
             gunwale, furled canvas sail & stowed oars, brass stern lantern.
      - 'b': Whaler smuggler longboat loaded with oak rum kegs, iron-bound treasure
             chest, coiled harpoon rope & iron harpoon, teal-painted hull stripe.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported corsair_boat variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    brick = R["brick"]
    maple = R["maple"]
    teal = R["teal"]
    cream = R["cream"]
    straw = R["straw"]
    soil = R["soil"]
    rooftile = R["rooftile"]
    yellow = R["yellow"]
    orange = R["orange"]

    # 1. Grounded waterline & contact shadow (y=25..28, x=6..73)
    _draw_boat_waterline_shadow(cv, 6, 73, 25, R)

    # 2. Hull Profile Bounds (Facing Right +x)
    # Midship (x=10..58) has 100% 0-degree horizontal north gunwale (y=7..8)
    # and south gunwale (y=17..18), giving an 8px interior deck plane (y=9..16 = 25% of 32px!).
    def north_y(x: int) -> int:
        if x < 8:
            return 9
        if x < 10:
            return 8
        if x <= 58:
            return 7
        if x <= 62:
            return 8
        if x <= 66:
            return 9
        if x <= 69:
            return 10
        if x <= 72:
            return 11
        return 12

    def south_gunwale_y(x: int) -> int:
        if x < 8:
            return 16
        if x <= 62:
            return 17
        if x <= 67:
            return 16
        if x <= 71:
            return 15
        return 14

    def keel_y(x: int) -> int:
        if x < 7:
            return 22
        if x < 9:
            return 24
        if x <= 61:
            return 25
        if x <= 65:
            return 24
        if x <= 68:
            return 23
        if x <= 70:
            return 21
        if x <= 72:
            return 19
        return 16

    # 3. Stern Rudder &Pintle Irons (x=2..7, y=12..25)
    # Heavy vertical oak rudder blade trailing behind transom
    cv.vline(3, 16, 24, wood[2])
    cv.vline(4, 15, 25, cha[4])
    cv.vline(5, 14, 25, cha[3])
    cv.vline(6, 13, 24, darkwood[2])
    cv.set(4, 15, cha[6])
    # Iron rudder pintle & gudgeon straps
    cv.hline(4, 7, 17, steel[3])
    cv.set(5, 17, steel[5])
    cv.hline(4, 7, 22, steel[2])
    cv.set(5, 22, steel[4])

    # 4. Broad Sunlit 3/4 Planked Interior Hull & Sole (x=8..72, y=8..16)
    for x in range(8, 73):
        ny = north_y(x)
        sy = south_gunwale_y(x)
        # Material-tinted north gunwale outer sel-out & sunlit top rail
        if variant == "a":
            cv.set(x, ny, maple[2] if 12 <= x <= 58 else wood[2])
            cv.set(x, ny + 1, red[4] if 10 <= x <= 60 else cha[5])
        else:
            cv.set(x, ny, teal[1] if 12 <= x <= 58 else wood[2])
            cv.set(x, ny + 1, cha[6] if 10 <= x <= 60 else cedar[5])

        # Interior weathered oak floorboards (y = ny+2 .. sy-1)
        for y in range(ny + 2, sy):
            if y == ny + 2:
                # Shadow just under north inwale
                c = wood[3] if (x % 6 != 0) else wood[2]
            elif y in (11, 14):
                # Sunlit deck plank seam rows
                c = floorwood[3] if ((x + y) % 9 != 0) else wood[3]
            elif y in (10, 12, 15):
                c = cedar[5] if ((x + y * 3) % 7 != 0) else floorwood[5]
            else:
                c = floorwood[4] if ((x * 2 + y) % 5 != 0) else cedar[6]
            cv.set(x, y, c)

    # Transverse internal hull ribs (curved futtocks visible across 3/4 sole)
    for rx in range(13, 63, 7):
        ny = north_y(rx)
        sy = south_gunwale_y(rx)
        for y in range(ny + 2, sy):
            cv.set(rx, y, wood[3] if y > ny + 2 else wood[2])

    # Stern transom headboard & stern sheets bench (x=7..12)
    cv.vline(7, 9, 17, wood[1])
    cv.vline(8, 9, 16, cha[4])
    cv.rect(9, 10, 12, 15, floorwood[5])
    cv.vline(12, 10, 15, wood[3])
    # Wooden tiller arm reaching forward from rudder post over stern bench
    cv.hline(5, 13, 12, cha[6])
    cv.hline(6, 13, 13, wood[2])

    # Foredeck grating triangular apron inside the bow (x=63..71)
    for x in range(63, 72):
        ny = north_y(x)
        sy = south_gunwale_y(x)
        for y in range(ny + 1, sy):
            cv.set(x, y, cha[5] if (x + y) % 2 == 0 else wood[3])

    # 5. Variant-Specific 3/4 Interior Fittings & Cargo
    if variant == "a":
        # Three broad sunlit 3/4 transverse wooden thwart benches across hull
        for bx in (18, 33, 48):
            cv.vline(bx - 1, 9, 16, wood[2])
            cv.rect(bx, 9, bx + 2, 16, cedar[6])
            cv.vline(bx + 1, 9, 16, cream[4])  # sunlit seatplank sheen
            cv.vline(bx + 2, 9, 16, floorwood[4])
            cv.vline(bx + 3, 9, 16, wood[1])  # crisp cast shadow on sole
            # Iron thwart knee brackets at north & south inwales
            cv.set(bx + 1, 9, steel[3])
            cv.set(bx + 1, 16, steel[3])

        # Stowed horizontal wooden spar & furled sun-bleached canvas sail along north side (x=15..60, y=8..11)
        cv.hline(14, 62, 9, cha[5])  # wooden mast/yard spar tips sticking out
        cv.hline(14, 16, 10, cha[4])
        cv.hline(59, 62, 10, cha[4])
        # Rolled cream canvas sail bundle (x=17..58, y=8..11)
        cv.hline(18, 57, 8, cream[3])
        cv.hline(17, 58, 9, cream[6])
        cv.hline(17, 58, 10, cream[5])
        cv.hline(18, 57, 11, straw[3])
        # Diagonal canvas fold creases & crimson reef-gasket lashings every 7px
        for gx in range(21, 57, 7):
            cv.vline(gx, 8, 11, red[3])
            cv.set(gx, 9, red[4])
            cv.set(gx - 2, 10, cream[3])
            cv.set(gx + 2, 9, cream[4])

        # Pair of stowed wooden oars resting horizontally along south side (x=19..56, y=14..15)
        cv.hline(28, 56, 14, cedar[6])  # upper oar shaft
        cv.hline(26, 54, 15, floorwood[4])  # second oar shaft tucked beside
        # Wider flat oar blades toward stern (x=19..28, y=13..15) with crimson blade tips
        cv.rect(20, 13, 27, 15, cedar[5])
        cv.hline(22, 27, 13, cream[5])
        cv.rect(19, 13, 21, 15, red[3])
        cv.set(20, 13, red[4])

        # Coiled bow painter line on foredeck apron (x=55..61, y=12..15)
        cv.rect(56, 12, 60, 15, straw[4])
        cv.hline(57, 59, 12, straw[5])
        cv.hline(57, 59, 13, soil[2])
        cv.hline(57, 59, 14, cream[5])

        # Gleaming brass stern lantern on gooseneck bracket (x=4..8, y=3..9)
        _draw_brass_stern_lantern(cv, 4, 3, R)

    else:
        # Variant 'b': Whaler smuggler longboat loaded with rum kegs, treasure chest & harpoon
        # Central wooden thwart bench dividing aft keg hold from forward chest hold (x=35..37)
        cv.rect(35, 9, 37, 16, cedar[5])
        cv.vline(36, 9, 16, cedar[6])
        cv.vline(38, 9, 16, wood[1])

        # Two coopered oak rum kegs stowed in aft-mid hold (x=13..22 and x=24..33, y=8..16)
        _draw_rum_keg_34(cv, 13, 8, 10, 8, R, brand_red=True)
        _draw_rum_keg_34(cv, 24, 9, 10, 8, R, brand_red=True)
        # Small third smuggler powder keg nested forward near stern sheets (x=9..13, y=11..16)
        cv.rect(9, 11, 12, 15, cha[5])
        cv.hline(9, 12, 11, cha[6])
        cv.vline(10, 11, 15, steel[3])

        # Iron-bound pirate treasure chest stowed forward of midship (x=40..52, y=7..16)
        cv.hline(41, 51, 7, wood[2])  # 0-deg north chest lid edge
        cv.vline(40, 8, 16, kuro[2])
        cv.vline(52, 8, 16, kuro[1])
        # Sunlit 3/4 mahogany & oak chest lid (y=8..11)
        cv.hline(41, 51, 8, brick[4])
        cv.hline(41, 51, 9, cha[6])
        cv.hline(41, 51, 10, brick[3])
        cv.hline(41, 51, 11, cha[5])
        # Chest front elevation (y=12..16)
        cv.hline(41, 51, 12, kuro[2])  # lid seam band
        cv.hline(41, 51, 13, brick[2])
        cv.hline(41, 51, 14, wood[3])
        cv.hline(41, 51, 15, wood[2])
        cv.hline(41, 51, 16, darkwood[1])
        # Wrought-iron strapping bands across chest lid & front
        for ix in (41, 46, 51):
            cv.vline(ix, 8, 15, steel[3])
            cv.set(ix, 8, steel[5])
            cv.set(ix, 11, steel[4])
        # Gleaming gold/brass lock escutcheon plate in center
        cv.rect(45, 11, 47, 13, rooftile[5])
        cv.set(46, 11, yellow[5])
        cv.set(46, 12, ink[0])  # keyhole

        # Coiled whaler harpoon line in forward sheets (x=54..62, y=10..15)
        cv.rect(55, 11, 61, 15, straw[4])
        cv.hline(56, 60, 10, straw[5])
        cv.hline(56, 60, 12, soil[3])
        cv.hline(57, 59, 13, straw[5])
        cv.hline(56, 60, 14, straw[3])
        cv.set(58, 12, cream[5])

        # Long wooden-shafted iron whaling harpoon resting across bow gunwale pointing +x (x=53..78, y=9..10)
        cv.hline(53, 70, 10, cha[6])
        cv.hline(54, 69, 11, wood[2])
        # Forged barbed steel harpoon head projecting past bow stem (x=71..78)
        cv.hline(71, 77, 10, steel[5])
        cv.hline(71, 77, 11, kuro[1])   # crisp dark iron underside edge
        cv.set(78, 10, steel[6])
        cv.set(75, 9, steel[4])         # upper barb
        cv.set(76, 9, kuro[2])
        cv.set(74, 12, steel[2])        # lower barb

    # 6. South Gunwale Rail & Clinker-Planked Outer Hull Elevation (y=17..25)
    # Midship x=9..62 is 100% 0-degree horizontal!
    for x in range(7, 75):
        sy = south_gunwale_y(x)
        ky = keel_y(x)
        if sy > ky:
            continue

        # South gunwale top rail & trim molding (sy .. sy+1)
        if variant == "a":
            # Crimson-trimmed gunwale with brass oarlock pins
            cv.set(x, sy, red[4] if 9 <= x <= 64 else red[3])
            if sy + 1 <= ky:
                cv.set(x, sy + 1, maple[3] if (x % 8 != 0) else red[2])
        else:
            # Sunlit teak gunwale + crisp cream pinstripe over vivid teal hull stripe
            cv.set(x, sy, cha[6] if 9 <= x <= 64 else cha[5])
            if sy + 1 <= ky:
                cv.set(x, sy + 1, cream[5] if 9 <= x <= 66 else cream[3])

        # Clinker lapstrake hull planks below gunwale (sy+2 .. ky)
        for y in range(sy + 2, ky + 1):
            rel = y - (sy + 2)
            if y == ky:
                # Bottom keel / wet bilge edge
                c = darkwood[1] if 12 <= x <= 62 else ink[1]
            elif variant == "b" and rel in (0, 1):
                # Variant 'b': Vivid Caribbean teal-painted upper hull stripe!
                if rel == 0:
                    c = teal[4] if (x % 7 != 0) else teal[5]
                else:
                    c = teal[2] if (x % 9 != 0) else teal[3]
            else:
                # Weathered horizontal teak lapstrake planks with trunnel rivets & butt seams
                if rel == 0:
                    c = cha[4] if (x % 10 != 0) else wood[4]
                elif rel == 1:
                    c = wood[3]  # clinker lap shadow line
                elif rel == 2:
                    c = cha[3] if ((x + 5) % 11 != 0) else wood[4]
                elif rel == 3:
                    c = wood[2]
                else:
                    c = darkwood[3] if (x % 6 != 0) else wood[1]
            cv.set(x, y, c)

    # Brass oarlock tholepins along south gunwale (variant 'a') or iron ringbolts (variant 'b')
    if variant == "a":
        for ox in (22, 37, 52):
            cv.set(ox, 16, rooftile[6])
            cv.set(ox, 17, yellow[5])
    else:
        for ox in (20, 36, 50):
            cv.set(ox, 18, steel[5])

    # 7. Stout Raked Oak Bow Stem, Cutwater & Short Iron-Bound Bowsprit Stub (x=72..78)
    cv.vline(73, 12, 18, cha[5])
    cv.vline(74, 12, 16, cha[6])
    cv.vline(75, 12, 14, wood[3])
    # Short horizontal bowsprit / iron mooring ring at bow nose (+x)
    if variant == "a":
        cv.hline(74, 77, 12, cha[6])
        cv.hline(75, 77, 13, wood[3])
        cv.set(78, 13, steel[4])  # iron bow ring
    else:
        cv.set(75, 13, steel[4])
        cv.set(76, 13, steel[5])

    return cv.im


def _draw_spoked_wooden_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Draw 11x11 (radius 5) heavy iron-tired spoked wooden dray wheel centered at (cx, cy)."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cha = R["cha"]
    wood = R["wood"]
    cedar = R["cedar"]
    rooftile = R["rooftile"]
    yellow = R["yellow"]

    # Clear wheel interior with recessed dark under-axle shadow, then carve felloe, iron tire & 8 spokes
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            r2 = dx * dx + dy * dy
            if r2 > 26:
                continue
            if r2 >= 21:
                # Outer wrought-iron tire band (continuous circular loop!)
                if dy >= 4:
                    c = ink[0]
                elif dy <= -3:
                    c = steel[4]
                else:
                    c = steel[2] if dx < 0 else steel[3]
                cv.set(cx + dx, cy + dy, c)
            elif r2 >= 14:
                # Continuous hardwood felloe inner ring (r2 in 14..20, connects directly to step=3 spokes!)
                c = cha[6] if dy <= -2 else (cha[5] if dy <= 1 else cha[3])
                cv.set(cx + dx, cy + dy, c)
            else:
                # Recessed dark shadow between spokes
                cv.set(cx + dx, cy + dy, wood[0] if dy <= 1 else ink[1])

    # 8 radiating hardwood spokes (+ and x axes) connecting hub (r=1) to felloe (r=4)
    for step in (-3, -2, 2, 3):
        cv.set(cx + step, cy, cha[5] if step < 0 else cha[6])
        cv.set(cx, cy + step, cedar[5] if step < 0 else cha[4])
    for sx, sy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (-3, -2), (3, -2)]:
        if sx * sx + sy * sy < 14:
            cv.set(cx + sx, cy + sy, cha[5] if sy < 0 else wood[4])

    # Stout iron-banded wooden wheel hub / nave (3x3) with gleaming brass axle linchpin
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cv.set(cx + dx, cy + dy, wood[3] if (abs(dx) + abs(dy) == 2) else steel[3])
    cv.set(cx - 1, cy, cha[5])
    cv.set(cx, cy - 1, cha[6])
    cv.set(cx, cy, rooftile[5])
    cv.set(cx, cy, yellow[5])


def draw_rum_dray(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) Port Royale Type C Orthographic 3/4 Wooden Dray Cart facing right.

    Variants:
      - 'a': Port Royale heavy dockside wooden rum-barrel dray cart — sunlit 3/4 plank
             flatbed carrying three iron-hooped oak rum barrels & rope-tied crates,
             heavy spoked wooden wheels, front draft handles.
      - 'b': Pirate quartermaster's munitions & plunder cart carrying a brass swivel
             cannon barrel, stacked cannonballs, and a locked gold-trimmed strongbox.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported rum_dray variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(64, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    cha = R["cha"]
    red = R["red"]
    cream = R["cream"]
    straw = R["straw"]
    rooftile = R["rooftile"]
    yellow = R["yellow"]
    orange = R["orange"]

    # 1. Crisp dark grounded contact shadow (y=26..29, x=5..56)
    _draw_dray_contact_shadow(cv, 5, 56, 26, R)

    # 2. Sunlit 3/4 Plank Flatbed Deck (x=5..49, y=9..17) — 100% 0-degree horizontal!
    # North flatbed edge rail (y=9..10)
    cv.hline(6, 48, 9, wood[2])
    cv.hline(6, 48, 10, cedar[6])
    # Longitudinal sunlit plank deck surface (y=11..17)
    for y in range(11, 18):
        for x in range(6, 49):
            if y in (13, 16):
                c = wood[3] if (x % 9 == 0) else floorwood[3]  # horizontal plank seam & butt joint
            elif y in (11, 15):
                c = cedar[5] if ((x + y) % 8 != 0) else cream[4]
            else:
                c = floorwood[4] if ((x * 3 + y) % 7 != 0) else cedar[6]
            cv.set(x, y, c)

    # Rear iron-bound stake headboard (x=4..6, y=7..20)
    cv.vline(4, 8, 20, wood[1])
    cv.vline(5, 7, 20, cha[5])
    cv.vline(6, 8, 18, wood[3])
    cv.set(5, 7, steel[4])  # iron post cap
    cv.set(5, 11, steel[3])

    # Front corner stake post (x=48..49, y=8..20)
    cv.vline(48, 8, 20, cha[5])
    cv.vline(49, 9, 20, wood[2])
    cv.set(48, 8, steel[4])

    # 3. Variant-Specific Cargo on the Sunlit 3/4 Flatbed
    if variant == "a":
        # Three fat iron-hooped oak rum barrels stowed across aft & mid flatbed (x=7..35, y=5..14)
        # Leaving y=15..17 of sunlit plank flatbed & timber chocks visible along the south apron!
        for bx in (7, 17, 27):
            # Wooden barrel chock wedges on flatbed floor
            cv.hline(bx + 1, bx + 7, 15, wood[1])
            _draw_rum_keg_34(cv, bx, 5, 9, 10, R, brand_red=True)
            # Manila hemp lashing rope cinching each barrel down to chassis tie-rings
            rx = bx + 4
            cv.vline(rx, 5, 17, straw[4])
            cv.set(rx, 6, straw[5])
            cv.set(rx, 16, straw[3])

        # Stacked rope-tied supply crates on forward flatbed (x=37..47, y=7..15)
        cv.hline(38, 46, 7, wood[2])  # 0-deg horizontal crate lid north edge
        cv.vline(37, 8, 15, wood[2])
        cv.vline(47, 8, 15, wood[1])
        # Sunlit 3/4 crate top lid (y=8..10)
        cv.hline(38, 46, 8, cedar[6])
        cv.hline(38, 46, 9, cream[4])
        cv.hline(38, 46, 10, cedar[5])
        # Slatted crate south face (y=11..15)
        cv.hline(38, 46, 11, wood[3])
        cv.hline(38, 46, 12, floorwood[4])
        cv.hline(38, 46, 13, wood[2])
        cv.hline(38, 46, 14, floorwood[3])
        cv.hline(38, 46, 15, wood[1])
        # Crossed hemp rope bindings around crate
        cv.vline(40, 8, 15, straw[5])
        cv.vline(44, 8, 15, straw[4])
        cv.hline(38, 46, 12, straw[4])
        cv.set(42, 9, red[3])  # red wax cargo seal

    else:
        # Variant 'b': Quartermaster's munitions & plunder cart
        # 1) Locked gold-trimmed strongbox stowed aft (x=7..19, y=7..16)
        cv.hline(8, 18, 7, kuro[2])  # 0-deg north edge
        cv.vline(7, 8, 16, kuro[1])
        cv.vline(19, 8, 16, kuro[1])
        # Sunlit 3/4 crimson-lacquered & dark-iron chest top lid (y=8..11)
        cv.hline(8, 18, 8, rooftile[5])  # rear gold trim bar
        cv.hline(8, 18, 9, red[3])
        cv.hline(8, 18, 10, red[4])
        cv.hline(8, 18, 11, yellow[5])   # front gold lid rim
        # Strongbox front wall (y=12..16)
        cv.hline(8, 18, 12, kuro[2])
        cv.hline(8, 18, 13, red[2])
        cv.hline(8, 18, 14, kuro[3])
        cv.hline(8, 18, 15, red[1])
        cv.hline(8, 18, 16, kuro[1])
        # Heavy gold corner straps & ornate central padlock plate
        for gx in (8, 13, 18):
            cv.vline(gx, 8, 15, rooftile[5])
            cv.set(gx, 8, yellow[5])
            cv.set(gx, 11, rooftile[6])
        cv.rect(12, 12, 14, 14, yellow[5])
        cv.set(13, 13, ink[0])  # keyhole

        # 2) Wooden shot-garland tray with stacked cast-iron cannonballs mid-bed (x=21..30, y=9..16)
        # Low oak tray rim on sunlit flatbed
        cv.rect(21, 14, 30, 16, cha[5])
        cv.hline(21, 30, 14, cedar[6])
        cv.hline(21, 30, 16, wood[2])
        # Pyramid of round dark cast-iron cannonballs (3x3 spheres with crisp steel specular dots)
        balls = [(22, 12), (25, 12), (28, 12), (23, 10), (27, 10), (25, 8)]
        for bx, by in balls:
            cv.rect(bx, by, bx + 2, by + 2, kuro[2])
            cv.set(bx + 2, by + 2, kuro[0])
            cv.set(bx, by, steel[4])
            cv.set(bx + 1, by, steel[5])

        # 3) Brass Swivel Cannon on Stepped Oak Naval Gun Carriage (x=31..56, y=6..16)
        # Stepped oak naval carriage cheeks (x=33..46, y=10..16)
        cv.rect(34, 12, 46, 16, cha[4])
        cv.rect(36, 10, 45, 12, cha[5])
        cv.hline(36, 45, 10, cedar[6])
        cv.hline(34, 46, 16, wood[2])
        # Iron carriage bolts & hemp breechings rope
        for cx_b in (37, 41, 44):
            cv.set(cx_b, 13, steel[4])
            cv.set(cx_b, 15, kuro[1])
        cv.hline(32, 36, 14, straw[4])
        cv.set(33, 15, straw[5])

        # 0-degree horizontal tapered gleaming brass cannon barrel pointing right (+x, x=30..55, y=6..11)
        # Cascabel knob at breech left (x=30..31, y=8..9)
        cv.rect(30, 8, 31, 9, rooftile[4])
        cv.set(30, 8, yellow[5])
        # Heavy breech & chase barrel (x=32..53, y=7..10)
        cv.hline(32, 52, 6, rooftile[3])   # upper brass sel-out
        cv.hline(32, 53, 7, yellow[5])     # bright sunlit top of brass barrel
        cv.hline(33, 51, 7, rooftile[6])   # specular crest highlight
        cv.hline(32, 53, 8, rooftile[5])
        cv.hline(32, 53, 9, orange[3])
        cv.hline(32, 52, 10, rooftile[2])  # shaded bronze underside
        # Raised brass reinforce rings & trunnion capsquare
        for rx in (35, 41, 47):
            cv.vline(rx, 6, 10, rooftile[5])
            cv.set(rx, 7, rooftile[6])
            cv.set(rx, 10, rooftile[3])
        cv.rect(40, 9, 42, 11, steel[3])   # iron trunnion bracket
        cv.set(41, 9, steel[5])
        # Flared muzzle astragal & dark cannon bore at right (+x, x=53..56, y=6..11)
        cv.vline(54, 6, 11, rooftile[5])
        cv.set(54, 7, yellow[5])
        cv.vline(55, 6, 11, rooftile[4])
        cv.vline(55, 8, 9, ink[0])         # crisp dark muzzle bore

    # 4. Strictly 0-Degree Horizontal South Flatbed Rail & Heavy Timber Chassis Sill (y=18..21)
    cv.hline(5, 49, 18, cha[6])            # bright horizontal south deck bevel
    cv.hline(5, 49, 19, cha[4])            # heavy side sill beam
    cv.hline(5, 49, 20, wood[3])           # lower chassis timber
    cv.hline(7, 47, 21, darkwood[1])       # undercarriage shadow sill
    # Iron stake pockets & bolt studs along south chassis beam
    for sx in range(8, 47, 6):
        cv.vline(sx, 18, 20, steel[3])
        cv.set(sx, 18, steel[5])

    # 5. Front Draft Handles / Twin Pull Shafts & Folding Prop Leg on Right (+x, x=50..61)
    # Far (north) draft shaft visible in 3/4 perspective (x=49..59, y=14..15)
    cv.hline(49, 59, 14, wood[3])
    cv.hline(49, 58, 15, cha[5])
    cv.set(59, 15, steel[4])
    # Near (south) primary horizontal draft shaft & iron hitch ring (x=49..61, y=18..19)
    cv.hline(49, 60, 18, cha[6])
    cv.hline(49, 60, 19, wood[3])
    # Transverse draft crossbar handle joining the twin shafts (x=58..59, y=15..18)
    cv.vline(58, 15, 18, cedar[6])
    cv.vline(59, 15, 18, wood[3])
    # Forged iron draft hitch ring at nose tip (x=61, y=18..19)
    cv.set(61, 18, steel[5])
    cv.set(61, 19, steel[3])

    # Sturdy vertical wooden parking prop leg keeping parked dray 0-deg horizontal (x=51..52, y=20..26)
    cv.vline(51, 20, 26, cha[5])
    cv.vline(52, 20, 26, wood[2])
    cv.hline(50, 53, 26, steel[2])  # iron foot shoe on dock

    # 6. Heavy Spoked Wooden Wheels (cx=15 and cx=39, cy=22, radius 5 -> y=17..27)
    _draw_spoked_wooden_wheel(cv, 15, 22, R)
    _draw_spoked_wooden_wheel(cv, 39, 22, R)

    return cv.im


def build_pirate_dock_preview_1x() -> Image.Image:
    """Arrange all 4 Pirate Isles vehicle variants on a sunlit Port Royale timber pier & lagoon."""
    R = _get_ramps()
    w, h = 188, 96
    cv = Canvas(w, h)

    wood = R["wood"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    cha = R["cha"]
    stone = R["stone"]
    flagstone = R["flagstone"]
    glass = R["glass"]
    teal = R["teal"]
    ink = R["ink"]

    # Top Zone (y=0..47): Sunlit Caribbean turquoise lagoon along stone quay seawall
    # Upper stone quay coping (y=0..7)
    cv.rect(0, 0, w - 1, 5, flagstone[4])
    for x in range(0, w, 16):
        cv.vline(x, 0, 5, flagstone[2])
    cv.hline(0, w - 1, 6, stone[5])
    cv.hline(0, w - 1, 7, stone[1])

    # Turquoise harbour water (y=8..46) for the two Corsair Boats
    for y in range(8, 47):
        base = glass[3] if y < 18 else (teal[2] if y < 34 else glass[2])
        cv.hline(0, w - 1, y, base)
        # Subtle horizontal water ripples
        for rx in range((y * 7) % 19, w - 6, 23):
            cv.hline(rx, rx + 4, y, teal[4] if y % 3 == 0 else glass[4])

    # Heavy timber dock edge beam & pilings separating water from pier deck (y=47..51)
    cv.hline(0, w - 1, 47, ink[0])
    cv.hline(0, w - 1, 48, cha[6])
    cv.hline(0, w - 1, 49, cha[4])
    cv.hline(0, w - 1, 50, wood[2])

    # Bottom Zone (y=51..95): Sunlit Port Royale weathered plank pier / cobblestone wharf for Rum Drays
    for y in range(51, 96):
        if (y - 51) % 6 == 0:
            cv.hline(0, w - 1, y, wood[2])
        else:
            c = floorwood[4] if ((y - 51) % 6 in (1, 2)) else cedar[4]
            cv.hline(0, w - 1, y, c)
            for px in range(((y // 6) * 17) % 32, w, 32):
                cv.set(px, y, wood[3])

    # Mooring bollards along pier edge
    for bx in (10, 94, 178):
        cv.rect(bx, 46, bx + 2, 49, wood[1])
        cv.hline(bx, bx + 2, 46, cha[5])

    scene = cv.im
    # Top row (lagoon): Corsair Boat 'a' and 'b' (80x32 each)
    scene.alpha_composite(draw_corsair_boat("a"), (10, 12))
    scene.alpha_composite(draw_corsair_boat("b"), (98, 12))

    # Bottom row (timber wharf): Rum Dray 'a' and 'b' (64x32 each)
    scene.alpha_composite(draw_rum_dray("a"), (18, 56))
    scene.alpha_composite(draw_rum_dray("b"), (106, 56))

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

    variants = [
        ("pieces/pi-veh-corsair-boat-a.png", draw_corsair_boat("a"), (80, 32), "truck-side"),
        ("pieces/pi-veh-corsair-boat-b.png", draw_corsair_boat("b"), (80, 32), "truck-side"),
        ("pieces/pi-veh-rum-dray-a.png", draw_rum_dray("a"), (64, 32), "car-side"),
        ("pieces/pi-veh-rum-dray-b.png", draw_rum_dray("b"), (64, 32), "car-side"),
    ]

    print("=== 1x Canonical Pieces Verification ===")
    for rel_path, img, expected_size, uclass in variants:
        assert img.size == expected_size, f"Expected {expected_size} for {rel_path}, got {img.size}"
        full_path = out_dir / rel_path
        img.save(full_path)
        rep = verify_sprite(
            full_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(rel_path, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {rel_path}: {rep.errors}")

    preview_4x_path = out_dir / "preview_pi_b1_4x.png"
    preview_1x = build_pirate_dock_preview_1x()
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4),
        Image.Resampling.NEAREST,
    ).save(preview_4x_path)

    print("\n=== 4x Preview Sheet Verification ===")
    rep_prev = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
    print(_format_report("preview_pi_b1_4x.png", rep_prev))
    if (
        not rep_prev.ok
        or rep_prev.palette_violations
        or rep_prev.alpha_violations
        or rep_prev.pure_black_pixels
    ):
        raise SystemExit(f"Verification failed for preview_pi_b1_4x.png: {rep_prev.errors}")


if __name__ == "__main__":
    main()
