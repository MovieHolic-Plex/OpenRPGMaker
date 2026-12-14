#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Snow-North Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 Northern Snow (`snow_north`) vehicle
chassis (4 variants total), locked 100% to `harness/object-gen-v2/palettes/snow-north.json`:

  1. `sn-veh-dog-sled` (64x32, 4x2 tiles) — `draw_dog_sled(variant="a"|"b")`:
     - `sn-veh-dog-sled-a`: Nordic expedition timber cargo dog-sled facing right,
       lashed leather/fur supply packs, curved wooden runners, lantern on rear handle,
       crisp sunlit top surface of cargo & curved bow.
     - `sn-veh-dog-sled-b`: Arctic ice-scout sled with blue waterproof tarpaulin cover,
       brass compass/lantern crate, snow-dusted timber frame.

  2. `sn-veh-reindeer-sleigh` (80x32, 5x2 tiles) — `draw_reindeer_sleigh(variant="a"|"b")`:
     - `sn-veh-reindeer-sleigh-a`: Ornate northern wooden passenger sleigh facing right,
       gilded crimson/dark-wood curved sleigh body, upholstered fur seat bench
       (generous sunlit 3/4 top interior & backrest), scrolled iron runners, brass coach lamps.
     - `sn-veh-reindeer-sleigh-b`: Frost-bound Viking merchant ice-sledge carrying oak barrels,
       bundled furs, and runic wooden side planks.

Strict Type C Orthographic 3/4 compliance:
  - Facing right (+x), 100% 0-degree horizontal top/roof/cargo/sill/runner edges, ZERO skew.
  - Generous sunlit flat top plane (>= 35% of silhouette height).
  - Crisp dark grounded contact shadow beneath runners using `ink[0]` (#0b1729) / `ink[1]`,
    ZERO #000000 anywhere (`pure_black=0`).
  - Material-tinted selective outlines for crisp readability on both bright snow & dark cobble.
  - Binary alpha (`0` or `255` only), `pv=0`, `av=0`, `blk=0`.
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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


def _draw_arctic_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_base: int,
    R: dict[str, list[RGBA]],
    *,
    bow_x1: int | None = None,
) -> None:
    """Crisp dark grounded contact shadow beneath horizontal runners using ink[0]/ink[1]."""
    ink = R["ink"]
    cv.hline(x0 + 1, x1 - 1, y_base, ink[0])
    cv.set(x0, y_base, ink[1])
    cv.set(x1, y_base, ink[1])
    cv.hline(x0 + 3, x1 - 2, y_base + 1, ink[0])
    cv.set(x0 + 2, y_base + 1, ink[1])
    cv.set(x1 - 1, y_base + 1, ink[1])
    cv.hline(x0 + 6, x1 - 5, y_base + 2, ink[1])
    if bow_x1 is not None and bow_x1 > x1:
        cv.hline(x1, bow_x1 - 1, y_base - 1, ink[1])
        cv.set(bow_x1, y_base - 1, ink[2])


def _draw_dog_sled_undercarriage(
    cv: Canvas,
    R: dict[str, list[RGBA]],
    *,
    snow_dusted: bool,
) -> None:
    """Shared 64x32 Type C 3/4 twin curved wooden runners, brush bow & rear handlebar frame."""
    ink = R["ink"]
    wood = R["wood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    straw = R["straw"]
    cha = R["cha"]
    white = R["white"]
    coolwhite = R["coolwhite"]

    # 1. Grounded contact shadow directly beneath runners (y=27..29)
    _draw_arctic_contact_shadow(cv, 3, 54, 27, R, bow_x1=58)

    # 2. Far-side 3/4 runner & recessed under-deck void (y=22..24)
    cv.rect(9, 22, 50, 24, ink[0])
    cv.hline(8, 51, 23, wood[2])
    cv.hline(8, 50, 24, steel[1])

    # Far-side curved front runner sweeping upward in 3/4 depth (2px left/higher than near)
    for px, py in [
        (51, 22),
        (52, 21),
        (54, 20),
        (55, 18),
        (56, 16),
        (57, 14),
        (57, 12),
    ]:
        cv.set(px, py, wood[1])
        cv.set(px + 1, py, wood[3])

    # 3. Near-side 100% 0-degree horizontal runner glide beam (x=3..52, y=25..26)
    cv.hline(3, 52, 25, cedar[4] if snow_dusted else floorwood[4])
    for x in range(7, 51, 7):
        cv.set(x, 25, wood[4])
    if snow_dusted:
        for sx in (3, 4, 16, 17, 28, 29, 41, 42):
            cv.set(sx, 25, white[5])
    # Forged iron runner shoe along bottom (y=26)
    cv.hline(3, 52, 26, steel[2])
    for gx0, gx1 in [(13, 18), (26, 32), (40, 46)]:
        cv.hline(gx0, gx1, 26, steel[4])
    cv.set(2, 25, wood[2])

    # 4. Vertical mortised ash stanchions linking horizontal runner to deck sill
    for sx in (12, 23, 34, 45):
        cv.vline(sx, 22, 24, cedar[4])
        cv.vline(sx + 1, 22, 24, wood[2])
        cv.set(sx, 22, straw[4] if not snow_dusted else steel[4])

    # 5. Sweeping laminated curved wooden front runner + iron shoe (x=52..60, y=13..26)
    # Crisp outer dark-wood/steel contour + warm sunlit inner ash lamination
    for bx, by_inner, by_outer in [
        (52, 25, 26),
        (53, 24, 25),
        (54, 23, 25),
        (55, 22, 24),
        (56, 21, 23),
        (57, 19, 21),
        (58, 17, 19),
        (59, 15, 17),
        (60, 13, 15),
    ]:
        cv.vline(bx, by_inner, by_outer, cedar[4])
        cv.set(bx, by_inner, cedar[5])
        cv.set(bx, by_outer, kuro[2] if bx < 58 else wood[2])
    if snow_dusted:
        cv.set(55, 22, white[5])
        cv.set(58, 17, coolwhite[4])

    # Single slender curved ash bow strut connecting deck sill (x=50,y=20) to mid-bow (x=57,y=19)
    cv.hline(50, 54, 20, wood[3])
    cv.hline(54, 56, 19, cedar[4])
    cv.hline(50, 54, 21, darkwood[1])

    # 6. 3/4 Horizontal Curved Brush-Bow Hoop at sled prow (x=50..62, y=10..15)
    # Material-tinted upper sel-out on far bow hoop so it reads crisply on bright white snow
    cv.hline(50, 56, 10, wood[2])
    cv.hline(56, 59, 11, wood[2])
    # Sunlit 3/4 top surface of far-side brush-bow rim
    cv.hline(50, 56, 11, white[5] if snow_dusted else cedar[5])
    cv.hline(56, 59, 12, white[6] if snow_dusted else cedar[6])
    # Cross-lashed rawhide webbing inside the horizontal 3/4 brush-bow opening
    cv.rect(51, 12, 56, 13, wood[1])
    for wx in (52, 54, 56):
        cv.set(wx, 12, straw[4])
        cv.set(wx + 1, 13, straw[3])
    # Rounded laminated bow apex + forged iron tow-ring shackle facing +x
    cv.set(60, 12, wood[2])
    cv.vline(60, 13, 14, cedar[5])
    cv.set(61, 13, kuro[2])
    cv.set(61, 14, steel[5])
    cv.set(62, 14, steel[3])
    cv.set(61, 15, kuro[2])
    # Near-side horizontal bow rim continuing the y=14..15 basket rail at 0 degrees
    cv.hline(50, 59, 14, cedar[5] if not snow_dusted else white[5])
    cv.hline(50, 59, 15, wood[2])

    # 7. 100% 0-degree horizontal main timber sled deck sill (x=8..51, y=20..21)
    cv.hline(8, 51, 20, cedar[5] if snow_dusted else floorwood[4])
    for jx in range(11, 50, 8):
        cv.set(jx, 20, wood[3])
    if snow_dusted:
        for sx in (10, 11, 19, 20, 31, 32, 43, 44, 49):
            cv.set(sx, 20, white[5] if sx % 2 == 0 else coolwhite[4])
    cv.hline(8, 51, 21, darkwood[1])

    # 8. Rear musher footboard & 3/4 arched wooden handlebar (x=4..10, y=4..25)
    cv.hline(3, 8, 24, wood[2] if not snow_dusted else coolwhite[2])
    cv.hline(4, 8, 24, cedar[4] if not snow_dusted else white[5])
    # Far-side rear handlebar stanchion (x=8..9)
    cv.vline(8, 5, 19, wood[2])
    cv.vline(9, 6, 14, wood[3])
    # Near-side rear handlebar stanchion (x=5..6) with dark outer edge on x=4
    cv.vline(5, 6, 23, wood[2])
    cv.vline(6, 6, 23, cedar[4])
    # 3/4 Top horizontal handlebar crossbar + crisp upper sel-out (y=4..6)
    cv.hline(6, 9, 4, wood[2] if not snow_dusted else coolwhite[1])
    cv.hline(6, 9, 5, white[6] if snow_dusted else cedar[6])
    cv.hline(5, 8, 6, cedar[4] if not snow_dusted else coolwhite[4])
    cv.set(7, 5, cha[2])  # leather mushing grip wrap
    cv.hline(6, 8, 13, wood[2])


def draw_dog_sled(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) Nordic Dog-Sled (`sn-veh-dog-sled-a` or `sn-veh-dog-sled-b`)."""
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported dog_sled variant: {variant!r}")
    R = _get_ramps()
    cv = Canvas(64, 32)

    wood = R["wood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    straw = R["straw"]
    cha = R["cha"]
    earth = R["earth"]
    soil = R["soil"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    cream = R["cream"]
    kinari = R["kinari"]
    blue = R["blue"]
    navy = R["navy"]
    orange = R["orange"]
    yellow = R["yellow"]
    glass = R["glass"]
    red = R["red"]

    _draw_dog_sled_undercarriage(cv, R, snow_dusted=(variant == "b"))

    if variant == "a":
        # === Variant A: Nordic expedition timber cargo dog-sled ===
        # Material-tinted selective top outline (y=5..6) so cargo pops against bright snow!
        cv.hline(10, 22, 5, kinari[1])   # fur bundle top sel-out
        cv.hline(23, 31, 5, cha[2])      # russet leather pack top sel-out
        cv.hline(32, 39, 5, soil[1])     # umber pack top sel-out
        cv.hline(40, 48, 6, wood[2])     # forward provision chest top sel-out
        cv.vline(49, 7, 8, wood[2])
        cv.hline(48, 50, 8, straw[2])

        # --- Generous Sunlit 3/4 Top Surface of Cargo (y=6..13, 8px tall = 35% height) ---
        # 1) Rolled arctic fur pelt bundle at rear cargo top (x=10..22, y=6..13)
        cv.rect(10, 6, 22, 12, cream[5])
        cv.hline(10, 22, 6, white[6])
        cv.hline(10, 22, 7, cream[6])
        for fx, fy, fc in [
            (11, 8, white[6]),
            (12, 9, cream[4]),
            (15, 7, white[6]),
            (16, 9, straw[4]),
            (17, 10, cream[4]),
            (20, 8, white[5]),
            (21, 10, cream[4]),
            (11, 11, cream[4]),
            (15, 11, straw[4]),
            (18, 11, kinari[3]),
            (21, 12, straw[3]),
        ]:
            cv.set(fx, fy, fc)
        cv.hline(10, 22, 13, straw[3])
        # Two vertical dark-leather cinch straps + gleaming brass buckles
        for lx in (13, 19):
            cv.set(lx, 5, cha[1])
            cv.vline(lx, 6, 13, cha[2])
            cv.set(lx, 7, cha[3])
            cv.set(lx, 10, orange[5])

        # 2) Oiled saddle-leather & russet expedition supply packs (x=23..39, y=6..13)
        # Left russet leather pack (x=23..31)
        cv.rect(23, 6, 31, 12, cha[6])
        cv.hline(24, 30, 6, cha[7])
        cv.hline(24, 30, 7, cha[7])
        cv.hline(23, 31, 12, cha[4])
        cv.hline(23, 31, 13, cha[3])
        cv.vline(23, 6, 12, cha[4])
        cv.vline(31, 6, 13, cha[2])
        # Right oiled umber leather pack (x=32..39)
        cv.rect(32, 6, 39, 12, earth[4])
        cv.hline(33, 38, 6, earth[5])
        cv.hline(33, 38, 7, earth[5])
        cv.hline(32, 39, 12, earth[2])
        cv.hline(32, 39, 13, soil[2])
        cv.vline(39, 6, 13, soil[1])
        # Diamond-hitch hemp rope lashing crisscrossing the sunlit leather packs
        for rx, ry in [
            (24, 6),
            (25, 7),
            (26, 8),
            (27, 9),
            (28, 10),
            (29, 11),
            (30, 10),
            (31, 9),
            (32, 8),
            (33, 7),
            (34, 6),
            (35, 7),
            (36, 8),
            (37, 9),
            (38, 10),
            (29, 6),
            (28, 7),
            (27, 8),
            (26, 9),
            (25, 10),
            (34, 11),
            (35, 10),
            (36, 9),
            (37, 8),
        ]:
            cv.set(rx, ry, straw[5] if ry <= 8 else straw[4])

        # 3) Forward timber provision chest & coiled ice-rope at bow (x=40..50, y=7..13)
        cv.rect(40, 7, 48, 12, floorwood[5])
        cv.hline(40, 48, 7, cedar[6])
        cv.hline(40, 48, 10, floorwood[4])
        cv.hline(40, 48, 13, floorwood[3])
        cv.vline(48, 7, 13, wood[3])
        # Brass corner clasps + snow tuft on crate top
        cv.hline(40, 42, 7, white[6])
        cv.set(47, 7, orange[4])
        cv.set(47, 12, orange[4])
        # Coiled hemp tow-line tucked ahead of crate into bow (x=49..50, y=9..13)
        cv.rect(49, 9, 50, 13, straw[4])
        cv.set(49, 9, straw[5])
        cv.set(50, 10, straw[5])
        cv.set(50, 13, straw[2])

        # --- 100% 0-Degree Horizontal Near-Side Timber Basket Rail (x=9..50, y=14..15) ---
        cv.hline(9, 50, 14, cedar[5])
        cv.hline(9, 50, 15, wood[2])
        for kx in (13, 19, 25, 31, 37, 43, 48):
            cv.set(kx, 14, straw[5])
            cv.set(kx, 15, cha[2])

        # --- Slatted Sled Basket Side & Shaded Lower Cargo Belly (x=9..50, y=16..19) ---
        cv.rect(9, 16, 22, 19, cream[2])
        cv.hline(9, 22, 16, cream[3])
        cv.rect(23, 16, 31, 19, cha[3])
        cv.hline(23, 31, 19, cha[2])
        cv.rect(32, 16, 39, 19, soil[2])
        cv.hline(32, 39, 16, earth[2])
        cv.rect(40, 16, 50, 19, floorwood[2])
        cv.hline(40, 50, 16, floorwood[3])
        # Vertical ash basket slats + diagonal rawhide side lashings
        for bx in range(9, 51, 6):
            cv.vline(bx, 16, 19, cedar[4])
            cv.vline(min(50, bx + 1), 16, 19, wood[2])
        for rx in (12, 18, 26, 34, 42):
            cv.set(rx, 16, straw[4])
            cv.set(rx + 1, 17, straw[4])
            cv.set(rx + 2, 18, straw[3])

        # --- Glowing Brass Storm Lantern Hanging on Rear Handlebar (x=1..4, y=8..15) ---
        cv.hline(2, 4, 8, kuro[2])        # forged iron hook on rear post
        cv.set(2, 9, cha[3])
        cv.hline(1, 3, 10, cha[5])        # brass lantern hood
        cv.set(2, 10, orange[4])
        cv.rect(1, 11, 3, 13, orange[4])  # glowing warm glass pane
        cv.vline(0, 11, 13, cha[2])       # crisp outer cage wire against bright snow
        cv.vline(4, 11, 13, cha[2])
        cv.set(2, 11, orange[5])
        cv.set(2, 12, yellow[5])          # bright flame core
        cv.set(1, 12, orange[5])
        cv.set(3, 12, orange[5])
        cv.hline(1, 3, 14, cha[4])        # brass oil reservoir base
        cv.set(2, 15, darkwood[2])

    else:
        # === Variant B: Arctic ice-scout sled with blue waterproof tarpaulin cover,
        #     brass compass/lantern crate, snow-dusted timber frame ===

        # --- 1. Blue Waterproof Tarpaulin Cover (x=9..41, y=5..19) ---
        # Crisp 100% 0-degree horizontal top sel-out (y=5) so tarp pops off white snow
        cv.hline(10, 40, 5, blue[2])
        cv.vline(9, 6, 13, blue[2])
        cv.vline(41, 6, 13, navy[1])

        # Generous Sunlit Flat 3/4 Tarp Top Plane (x=10..40, y=6..12, 7px tall)
        cv.rect(10, 6, 40, 12, blue[4])
        cv.rect(11, 6, 39, 10, blue[5])
        # Heat-welded tarp panel seams & subtle canvas ripples
        for sx in (19, 29):
            cv.vline(sx, 6, 12, blue[3])
            cv.vline(sx + 1, 6, 11, blue[5])
        for fx, fy in [(14, 9), (15, 9), (23, 10), (24, 10), (34, 9), (35, 10)]:
            cv.set(fx, fy, blue[4])
        # Wind-blown snow patches settled on sunlit tarp roof (with coolwhite[1] outer rim)
        for sx, sy, sc in [
            (11, 5, coolwhite[1]),
            (12, 5, coolwhite[1]),
            (11, 6, white[5]),
            (12, 6, white[6]),
            (13, 6, white[5]),
            (12, 7, coolwhite[4]),
            (25, 5, coolwhite[1]),
            (26, 5, coolwhite[1]),
            (25, 6, white[5]),
            (26, 6, white[6]),
            (27, 7, white[5]),
            (36, 5, coolwhite[1]),
            (36, 6, white[6]),
            (37, 6, white[5]),
            (37, 7, coolwhite[4]),
        ]:
            cv.set(sx, sy, sc)
        # 100% 0-degree horizontal sunlit tarp eave/shoulder crease (y=13)
        cv.hline(10, 40, 13, blue[5])
        for cx in (12, 13, 27, 28, 38):
            cv.set(cx, 13, coolwhite[4])

        # Shaded vertical near-side waterproof tarp skirt (x=9..41, y=14..18)
        cv.rect(9, 14, 41, 17, blue[3])
        cv.hline(9, 41, 17, blue[2])
        cv.hline(9, 41, 18, navy[1])
        for vx in (14, 22, 31, 38):
            cv.vline(vx, 14, 17, blue[2])
            cv.set(vx, 17, blue[1])
        cv.vline(9, 14, 18, blue[1])
        cv.vline(41, 14, 18, navy[1])
        # Transverse hemp tie-down ropes crossing over top plane and down side skirt
        for rx in (16, 26, 35):
            cv.set(rx, 5, straw[3])
            cv.vline(rx, 6, 12, straw[5])
            cv.set(rx, 13, yellow[5])
            cv.vline(rx, 14, 19, straw[4])
        # Metal grommets along horizontal bottom tarp hem (y=18) + exposed timber base (y=19)
        cv.hline(9, 41, 19, wood[2])
        for gx in (11, 16, 21, 26, 31, 35, 39):
            cv.set(gx, 18, steel[5])
            cv.set(gx, 19, straw[4])

        # --- 2. Fore-Deck Brass Compass & Scout Lantern Crate (x=42..55, y=7..19) ---
        # Crisp timber sel-out around instrument crate top
        cv.hline(42, 50, 7, wood[2])
        cv.vline(51, 8, 9, wood[2])
        # Sunlit 3/4 hardwood crate lid (x=42..50, y=8..13)
        cv.rect(42, 8, 50, 13, cedar[4])
        cv.hline(42, 49, 8, cedar[5])
        cv.set(42, 8, white[6])
        cv.set(43, 8, white[5])
        # Brass corner plates
        for bx, by in [(50, 8), (42, 13), (50, 13)]:
            cv.set(bx, by, orange[4])
        # Inset gleaming brass arctic survey compass on sunlit top plane (x=44..49, y=9..12)
        cv.rect(44, 9, 49, 12, cha[3])     # dark brass bezel rim
        cv.hline(45, 48, 9, orange[5])    # sunlit brass bezel top
        cv.rect(45, 10, 48, 11, glass[5]) # icy cyan dial face
        cv.set(45, 10, glass[6])
        cv.set(47, 10, red[4])            # crimson north needle!
        cv.set(46, 11, white[6])          # south needle pivot

        # Near-side crate side wall & snow-dusted horizontal rail tie-in (y=14..19)
        cv.hline(42, 50, 14, white[5])
        cv.hline(42, 50, 15, wood[3])
        cv.rect(42, 16, 50, 19, wood[3])
        cv.hline(43, 49, 16, floorwood[3])
        cv.vline(42, 15, 19, cha[5])      # brass corner straps
        cv.vline(50, 15, 19, cha[5])
        cv.set(46, 17, orange[5])         # brass latch plate

        # Front-mounted brass bullseye scout lantern projecting +x (x=51..55, y=9..15)
        cv.hline(51, 53, 9, cha[2])       # crisp dark-brass top hood edge
        cv.rect(51, 10, 53, 14, cha[5])
        cv.hline(51, 53, 10, orange[4])
        cv.vline(54, 10, 14, cha[2])      # lens bezel ring against snow
        cv.vline(54, 11, 13, orange[5])
        cv.set(54, 12, yellow[5])         # bright scout beam core
        cv.vline(55, 11, 13, cha[3])
        cv.set(55, 12, orange[5])

    return cv.im


def _draw_brass_coach_lamp(
    cv: Canvas,
    cx: int,
    y_top: int,
    R: dict[str, list[RGBA]],
    *,
    small: bool = False,
) -> None:
    """Ornate northern brass coach lamp with dark cage mullions & warm glowing glass."""
    cha = R["cha"]
    orange = R["orange"]
    yellow = R["yellow"]
    darkwood = R["darkwood"]
    if small:
        cv.set(cx, y_top, cha[2])
        cv.hline(cx - 1, cx + 1, y_top + 1, cha[6])
        cv.hline(cx - 1, cx + 1, y_top + 2, orange[5])
        cv.set(cx, y_top + 2, yellow[5])
        cv.set(cx - 2, y_top + 2, darkwood[2])
        cv.set(cx + 2, y_top + 2, darkwood[2])
        cv.set(cx, y_top + 3, cha[3])
        return
    cv.set(cx, y_top, cha[2])
    cv.hline(cx - 1, cx + 1, y_top + 1, orange[5])
    cv.hline(cx - 2, cx + 2, y_top + 2, darkwood[2])
    cv.rect(cx - 1, y_top + 2, cx + 1, y_top + 4, orange[5])
    cv.set(cx, y_top + 3, yellow[5])
    cv.vline(cx - 2, y_top + 3, y_top + 4, darkwood[2])
    cv.vline(cx + 2, y_top + 3, y_top + 4, darkwood[2])
    cv.hline(cx - 1, cx + 1, y_top + 5, cha[5])
    cv.set(cx, y_top + 6, darkwood[2])


def draw_reindeer_sleigh(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Northern Reindeer Sleigh (`sn-veh-reindeer-sleigh-a` or `b`)."""
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported reindeer_sleigh variant: {variant!r}")
    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    wood = R["wood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    straw = R["straw"]
    cha = R["cha"]
    earth = R["earth"]
    soil = R["soil"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    cream = R["cream"]
    kinari = R["kinari"]
    red = R["red"]
    maple = R["maple"]
    aka = R["aka"]
    orange = R["orange"]
    yellow = R["yellow"]

    # 1. Grounded contact shadow beneath long horizontal runners (y=27..29)
    _draw_arctic_contact_shadow(cv, 4, 69, 27, R, bow_x1=74)

    if variant == "a":
        # === Variant A: Ornate northern wooden passenger sleigh, gilded crimson/dark-wood
        #     curved sleigh body, upholstered fur seat bench (sunlit 3/4 interior),
        #     scrolled iron runners, brass coach lamps ===

        # --- 1. Bold 2px-Thick Scrolled Wrought-Iron Runners (x=2..78, y=11..26) ---
        # Under-hull 3/4 recessed shadow + far-side wrought-iron runner bar (y=22..24)
        cv.rect(10, 22, 65, 24, ink[0])
        cv.hline(9, 66, 23, steel[2])
        cv.hline(10, 65, 24, kuro[1])
        # Far-side front gooseneck iron scroll peeking behind near volute (3/4 twin-runner cue)
        for px, py in [
            (66, 22),
            (68, 21),
            (69, 19),
            (70, 17),
            (71, 15),
            (71, 13),
            (70, 12),
            (69, 12),
        ]:
            cv.set(px, py, kuro[1])
            cv.set(px + 1, py, steel[3])

        # Near-side 100% 0-degree horizontal wrought-iron runner blade (x=6..66, y=25..26)
        cv.hline(6, 66, 25, steel[5])
        cv.hline(6, 66, 26, kuro[2])
        for gx in range(11, 64, 10):
            cv.hline(gx, gx + 4, 25, steel[6])

        # Rear wrought-iron C-scroll volute with dark iron backing (x=2..6, y=21..25)
        for rx, ry, rc in [
            (5, 25, kuro[2]),
            (4, 25, kuro[2]),
            (3, 24, kuro[2]),
            (2, 23, kuro[2]),
            (2, 22, kuro[2]),
            (3, 21, kuro[2]),
            (4, 20, kuro[2]),
            (5, 21, kuro[2]),
            (5, 24, steel[5]),
            (4, 24, steel[5]),
            (3, 23, steel[6]),
            (3, 22, steel[6]),
            (4, 21, steel[5]),
            (5, 22, steel[4]),
            (4, 23, orange[5]),  # gilded rosette center pin
        ]:
            cv.set(rx, ry, rc)

        # 4 Ornate S-scroll iron support struts (y=22..24)
        for sx in (15, 29, 44, 58):
            cv.set(sx, 22, steel[4])
            cv.set(sx + 1, 22, orange[5])
            cv.set(sx + 1, 23, steel[5])
            cv.set(sx + 2, 23, kuro[2])
            cv.set(sx + 1, 24, steel[4])
            cv.set(sx + 2, 24, steel[5])

        # Bold 2px-ribbon front gooseneck scrolled iron runner + spiral volute (x=66..77)
        # Dark kuro[1]/kuro[2] outer contour so scroll pops crisply on grey cobblestone!
        for ox, oy in [
            (67, 25),
            (68, 25),
            (69, 24),
            (70, 23),
            (71, 22),
            (72, 21),
            (73, 19),
            (74, 18),
            (75, 16),
            (76, 15),
            (76, 14),
            (75, 12),
            (74, 12),
            (73, 12),
            (72, 13),
            (71, 14),
            (71, 15),
            (72, 16),
            (73, 16),
        ]:
            cv.set(ox, oy, kuro[1])
        # Gleaming forged-steel inner ribbon + gilded volute eye
        for fx, fy, fc in [
            (67, 24, steel[5]),
            (68, 24, steel[5]),
            (69, 23, steel[5]),
            (70, 22, steel[5]),
            (71, 21, steel[6]),
            (72, 20, steel[5]),
            (72, 19, steel[5]),
            (73, 18, steel[6]),
            (74, 17, steel[5]),
            (74, 16, steel[6]),
            (75, 15, steel[6]),
            (75, 14, steel[6]),
            (75, 13, steel[5]),
            (74, 13, steel[6]),
            (73, 13, steel[5]),
            (72, 14, steel[5]),
            (72, 15, steel[4]),
            (73, 15, orange[5]),  # gilded spiral center stud
            (73, 14, yellow[5]),
        ]:
            cv.set(fx, fy, fc)
        # Wrought-iron spreader bar from sleigh prow to runner neck
        cv.hline(69, 72, 18, kuro[2])
        cv.hline(69, 71, 19, steel[5])
        # Gilded brass reindeer-team harness hitch ring at nose (+x)
        cv.set(77, 14, cha[3])
        cv.set(77, 15, yellow[5])
        cv.set(78, 15, orange[5])
        cv.set(78, 16, cha[4])
        cv.set(77, 16, orange[4])

        # --- 2. Generous Sunlit 3/4 Open Sleigh Interior, Fur Seat & Curved Prow (y=3..13) ---
        # Far-side brass coach lamp peeking above far cowl pillar (3/4 depth pair!)
        _draw_brass_coach_lamp(cv, 55, 3, R, small=True)

        # (A) Sweeping Gilded Crimson Backrest Shell + Plush Fur Upholstery (x=5..21, y=4..13)
        # Outer gilded crimson curved swan-backrest shell wrapping behind the fur cushion
        cv.hline(8, 18, 4, cha[3])            # crisp upper gold-brown sel-out
        cv.hline(8, 18, 5, orange[5])         # 0-degree horizontal gilded crest rim
        cv.set(7, 5, cha[3])
        cv.set(6, 6, maple[1])
        cv.vline(5, 7, 12, maple[1])          # curved rear crimson hood outer contour
        cv.vline(6, 7, 13, red[3])
        cv.vline(7, 6, 13, red[4])
        cv.vline(8, 6, 13, aka[5])            # sunlit crimson lacquer bevel on backrest curve
        cv.set(7, 6, orange[5])
        cv.set(6, 13, darkwood[2])

        # Sunlit plush tufted white/cream arctic-fur backrest & top throw (x=9..21, y=6..12)
        cv.rect(9, 6, 19, 12, cream[5])
        cv.hline(9, 18, 6, white[6])          # thick sunlit fur crest roll
        cv.hline(9, 19, 7, cream[6])
        cv.vline(19, 6, 8, kinari[2])
        for tx, ty, tc in [
            (11, 8, white[6]),
            (12, 9, straw[4]),
            (15, 8, white[6]),
            (16, 9, straw[4]),
            (13, 11, straw[4]),
            (17, 11, straw[4]),
            (10, 10, cream[4]),
        ]:
            cv.set(tx, ty, tc)

        # (B) Broad Flat 3/4 Horizontal Fur Passenger Bench Seat Cushion (x=15..36, y=9..13)
        cv.hline(20, 35, 8, kinari[2])        # subtle seat back seam
        cv.rect(16, 9, 35, 13, cream[5])
        cv.hline(17, 34, 9, white[6])         # bright sunlit top edge of seat cushion
        cv.hline(17, 34, 10, cream[6])
        for tx, ty in [(19, 11), (23, 11), (27, 11), (31, 11), (21, 12), (25, 12), (29, 12), (33, 12)]:
            cv.set(tx, ty, straw[4])          # tufted fur seat buttons
        # Crimson velvet seat front bolster (x=35..36)
        cv.vline(35, 9, 13, red[4])
        cv.vline(36, 9, 13, maple[2])

        # (C) 100% 0-degree horizontal far-side gunwale & open 3/4 cabin footwell (x=20..54)
        cv.hline(20, 53, 6, darkwood[2])      # crisp top sel-out of far gunwale
        cv.hline(20, 53, 7, orange[5])        # far-side gilded brass rail molding
        cv.hline(20, 53, 8, darkwood[4])      # far-side polished walnut rail
        cv.hline(37, 53, 9, maple[2])         # far-side inner crimson cabin wall
        # Open 3/4 footwell floor + folded crimson/ermine lap robe (x=37..52, y=10..13)
        cv.rect(37, 10, 52, 13, darkwood[2])
        cv.rect(39, 10, 48, 13, red[3])
        cv.hline(40, 47, 10, red[4])
        cv.hline(40, 47, 11, white[5])        # ermine fur stripe across lap blanket

        # (D) Sweeping Curved Sunlit 3/4 Fore-Deck & Gilded Swan-Prow (x=54..72, y=5..13)
        cv.hline(56, 66, 6, maple[1])         # crisp upper sel-out of fore-deck
        cv.rect(54, 7, 68, 13, red[4])
        cv.hline(55, 66, 7, orange[4])        # far-side gilded fore-deck trim
        cv.hline(55, 67, 8, aka[5])           # broad sunlit crimson lacquer top plane
        cv.hline(55, 68, 9, aka[6])
        cv.hline(55, 68, 10, red[4])
        cv.hline(54, 69, 13, red[3])
        # Inlaid gilded gold Nordic scroll rosette on sunlit fore-deck top
        for gx, gy, gc in [
            (59, 9, yellow[5]),
            (60, 9, orange[5]),
            (61, 9, yellow[5]),
            (62, 10, orange[5]),
            (63, 10, yellow[4]),
            (60, 11, orange[4]),
            (61, 11, cha[6]),
        ]:
            cv.set(gx, gy, gc)
        # Sculpted curved swan-neck wooden prow crest rising at x=67..72, y=5..13
        cv.hline(68, 70, 5, cha[3])
        cv.hline(67, 70, 6, orange[5])
        cv.set(71, 6, cha[3])
        cv.vline(72, 7, 11, maple[1])         # crisp dark-crimson front prow contour
        cv.vline(71, 7, 12, orange[5])        # gilded prow leading edge
        cv.vline(70, 7, 13, aka[5])
        cv.vline(69, 7, 13, red[4])
        cv.set(70, 7, yellow[5])

        # --- 3. Near-Side Exterior Gilded Crimson & Dark-Wood Hull (x=6..71, y=14..21) ---
        # 100% 0-degree horizontal near-side dark-walnut gunwale rail (y=14)
        cv.hline(7, 70, 14, darkwood[4])
        cv.hline(10, 67, 14, darkwood[5])
        # 100% 0-degree horizontal gilded brass waist molding (y=15)
        cv.hline(7, 70, 15, orange[4])
        for bx in range(9, 69, 3):
            cv.set(bx, 15, yellow[5])

        # Sculpted crimson-lacquer side body with gilded scrollwork (x=7..70, y=16..19)
        cv.rect(8, 16, 69, 19, red[3])
        cv.hline(8, 69, 16, red[4])
        cv.hline(9, 68, 19, maple[2])
        cv.vline(7, 15, 18, maple[1])         # crisp rear hull contour
        cv.vline(70, 14, 18, maple[1])        # crisp front hull contour
        cv.vline(69, 15, 18, orange[4])
        # Dark-wood & brass vertical pilasters dividing 4 side bays
        for px in (22, 38, 53):
            cv.vline(px, 16, 19, darkwood[2])
            cv.vline(px + 1, 16, 19, cha[6])
        # Gilded gold filigree scroll motifs inside each crimson side bay
        for sx in (11, 26, 41, 57):
            cv.hline(sx + 1, sx + 6, 17, orange[5])
            cv.set(sx, 18, orange[4])
            cv.set(sx + 2, 17, yellow[5])
            cv.set(sx + 5, 17, yellow[5])
            cv.hline(sx + 2, sx + 5, 18, cha[6])
            cv.set(sx + 7, 18, orange[4])

        # 100% 0-degree horizontal dark-wood bottom rocker sill (x=8..68, y=20..21)
        cv.hline(8, 68, 20, darkwood[4])
        for dx in range(12, 67, 6):
            cv.set(dx, 20, orange[4])
        cv.hline(9, 67, 21, darkwood[1])

        # Near-side ornate brass coach lamps (front cowl pillar + rear backrest pillar)
        _draw_brass_coach_lamp(cv, 53, 7, R, small=False)
        _draw_brass_coach_lamp(cv, 12, 7, R, small=True)

    else:
        # === Variant B: Frost-bound Viking merchant ice-sledge carrying oak barrels,
        #     bundled furs, and runic wooden side planks ===

        # --- 1. Heavy Iron-Shod Timber Sledge Runners & Viking Carved Prow (x=3..78) ---
        # Under-deck recessed shadow + far-side heavy timber runner (y=22..24)
        cv.rect(8, 22, 65, 24, ink[0])
        cv.hline(7, 66, 23, wood[2])
        cv.hline(8, 65, 24, steel[1])
        # Far-side Viking carved timber prow tip peeking in 3/4 depth (x=67..72, y=10..21)
        for px, py in [
            (67, 21),
            (68, 19),
            (69, 17),
            (70, 15),
            (70, 13),
            (71, 11),
            (70, 10),
        ]:
            cv.set(px, py, darkwood[1])
            cv.set(px + 1, py, wood[3])

        # Near-side 100% 0-degree horizontal heavy timber & iron runner (x=4..66, y=25..26)
        cv.set(3, 25, darkwood[1])
        cv.hline(4, 66, 25, cedar[4])
        for wx in range(6, 65, 5):
            cv.set(wx, 25, wood[4])
        for fx in (5, 6, 17, 18, 32, 33, 48, 49, 61, 62):
            cv.set(fx, 25, coolwhite[4] if fx % 2 else white[5])
        cv.hline(4, 66, 26, kuro[2])
        for gx in range(9, 63, 11):
            cv.hline(gx, gx + 5, 26, steel[4])

        # 4 Stout mortised oak cross-bunks with forged iron bolts (y=22..24)
        for bx in (12, 27, 43, 58):
            cv.rect(bx, 22, bx + 2, 24, wood[3])
            cv.vline(bx, 22, 24, cedar[4])
            cv.set(bx + 1, 23, steel[5])

        # Rear heavy timber tail-step & frost-capped corner stake (x=3..7)
        cv.hline(3, 6, 22, wood[2])
        cv.rect(3, 23, 6, 24, wood[3])
        cv.hline(4, 6, 23, white[5])
        cv.vline(5, 6, 20, darkwood[2])
        cv.vline(6, 6, 20, cedar[4])
        cv.hline(5, 6, 5, coolwhite[1])
        cv.hline(5, 6, 6, white[6])
        cv.hline(5, 6, 11, steel[4])

        # Bold Carved Viking Dragon/Scroll Timber Prow + Iron Bands & Hitch (x=66..78)
        prow_cols = [
            (67, 23, 25),
            (68, 22, 25),
            (69, 20, 24),
            (70, 18, 22),
            (71, 16, 20),
            (72, 13, 18),
            (73, 11, 17),
            (74, 11, 16),
            (75, 12, 15),
        ]
        for px, y0, y1 in prow_cols:
            cv.vline(px, y0, y1, wood[4])
            cv.set(px, y0, cedar[5])
            cv.set(px, y1, darkwood[1])       # crisp dark contour against grey cobble!
        cv.vline(76, 12, 14, darkwood[1])
        cv.hline(72, 74, 10, coolwhite[1])
        cv.hline(72, 74, 11, white[6])        # frost cap on prow crest
        cv.set(71, 12, darkwood[2])
        cv.set(73, 13, orange[5])             # gleaming bronze rivet eye
        # Forged iron binding straps across curved timber prow
        cv.hline(70, 72, 18, steel[5])
        cv.hline(72, 75, 15, steel[5])
        cv.hline(67, 70, 20, wood[3])
        # Heavy forged iron reindeer-yoke drawbar ring at nose (+x)
        cv.set(76, 15, steel[5])
        cv.set(77, 15, steel[6])
        cv.set(78, 15, kuro[2])
        cv.set(77, 16, kuro[2])
        cv.set(76, 16, steel[3])

        # --- 2. Generous Sunlit 3/4 Merchant Cargo Plane: Oak Barrels & Furs (y=3..13) ---
        # (A) Twin Horizontal Hooped Oak Casks in 3/4 depth (x=8..24, y=3..13)
        cv.hline(10, 20, 3, cha[2])           # top sel-out of far oak cask
        cv.rect(9, 4, 21, 8, cha[5])
        cv.hline(10, 20, 4, cha[6])
        cv.hline(9, 21, 5, cha[7])
        cv.vline(8, 5, 8, cha[2])
        cv.vline(22, 5, 7, cha[2])
        for hx in (12, 18):
            cv.vline(hx, 4, 8, steel[3])
            cv.set(hx, 5, steel[6])
        cv.hline(13, 16, 4, white[6])         # rime snow dusted on far barrel

        # Near-side horizontal oak barrel (x=9..24, y=7..13)
        cv.hline(11, 22, 6, cha[3])
        cv.rect(10, 7, 23, 13, cha[5])
        cv.hline(11, 22, 7, cha[6])
        cv.hline(10, 23, 8, cha[7])           # bright sunlit upper staves
        cv.hline(10, 23, 9, cha[6])
        cv.hline(10, 23, 11, cha[4])          # stave seam shadow
        cv.hline(10, 23, 12, cha[3])
        cv.hline(10, 23, 13, cha[2])
        cv.vline(9, 8, 13, cha[2])
        for hx in (13, 20):
            cv.vline(hx, 7, 13, steel[2])
            cv.set(hx, 8, steel[6])
            cv.set(hx, 9, steel[5])
        # Circular oak barrel head facing +x (x=23..24, y=8..12)
        cv.vline(23, 8, 12, floorwood[4])
        cv.vline(24, 8, 12, cha[2])
        cv.set(23, 10, darkwood[1])           # oak bung plug

        # (B) Upright Stout Hooped Oak Trade Barrel showing flat 3/4 circular lid (x=25..36)
        cv.hline(27, 34, 4, kuro[2])          # top iron chime sel-out
        cv.hline(26, 35, 5, steel[5])
        cv.rect(26, 6, 35, 8, floorwood[5])
        cv.hline(27, 34, 6, cha[7])
        cv.hline(27, 34, 7, floorwood[4])
        cv.set(28, 6, white[6])               # snow tuft inside barrel chime
        cv.set(29, 6, coolwhite[4])
        cv.hline(26, 35, 9, steel[4])         # near-side upper iron chime hoop
        cv.vline(25, 6, 13, cha[2])
        cv.vline(36, 6, 13, cha[2])
        # Cylindrical vertical oak staves below lid (y=10..13)
        cv.rect(26, 10, 35, 13, cha[5])
        cv.vline(26, 10, 13, cha[3])
        cv.vline(28, 10, 13, cha[6])
        cv.vline(30, 10, 13, cha[6])
        cv.vline(32, 10, 13, cha[4])
        cv.vline(35, 10, 13, cha[2])
        cv.hline(26, 35, 12, steel[2])        # mid iron hoop
        cv.set(29, 12, steel[5])
        cv.set(30, 12, steel[5])

        # (C) Stacked Bundled Northern Furs & Pelts (x=37..55, y=4..13)
        # Material-tinted top sel-out so white & brown fur rolls pop off snow maps
        cv.hline(38, 45, 4, coolwhite[1])
        cv.hline(46, 54, 4, soil[1])
        # Back-left snowy arctic-fox fur roll (x=37..45, y=5..9)
        cv.rect(37, 5, 45, 9, white[5])
        cv.hline(38, 44, 5, white[6])
        for fx, fy, fc in [(38, 7, coolwhite[3]), (41, 6, white[6]), (43, 7, coolwhite[4])]:
            cv.set(fx, fy, fc)
        # Back-right brown-bear & sable pelt bundle (x=46..55, y=5..9)
        cv.rect(46, 5, 55, 9, earth[4])
        cv.hline(47, 54, 5, earth[5])
        cv.vline(55, 5, 13, soil[1])
        for fx, fy, fc in [(48, 7, soil[3]), (50, 6, earth[5]), (52, 7, soil[2]), (54, 8, wood[3])]:
            cv.set(fx, fy, fc)
        # Front wide silver-wolf & reindeer fur bundle (x=37..54, y=9..13)
        cv.rect(37, 9, 54, 13, cream[5])
        cv.hline(38, 54, 9, cream[6])
        cv.hline(37, 54, 13, kinari[2])
        for fx, fy, fc in [
            (39, 10, white[6]),
            (40, 11, kinari[3]),
            (43, 10, straw[4]),
            (45, 11, white[5]),
            (48, 10, cream[6]),
            (49, 12, kinari[3]),
            (52, 11, straw[4]),
            (54, 10, white[5]),
        ]:
            cv.set(fx, fy, fc)
        # Rawhide & hemp lashing ropes binding the fur bundles
        for lx in (41, 46, 51):
            cv.set(lx, 4, straw[2] if lx != 46 else cha[1])
            cv.vline(lx, 5, 13, straw[5] if lx != 46 else cha[2])
            cv.set(lx, 12, straw[3])

        # (D) Fore-deck Iron-Bound Viking Strongbox & Storm Lantern Post (x=56..69, y=4..13)
        cv.hline(56, 64, 7, darkwood[1])
        cv.rect(56, 8, 64, 13, darkwood[4])
        cv.hline(56, 64, 8, wood[5])
        cv.hline(56, 59, 8, white[6])         # frost crust on chest lid
        cv.set(57, 9, coolwhite[4])
        cv.vline(57, 8, 13, steel[4])         # iron chest straps
        cv.vline(63, 8, 13, steel[4])
        cv.set(60, 10, orange[5])             # bronze lock plate
        # Iron bow lantern stanchion + glowing amber Viking storm lantern (x=65..69)
        cv.vline(65, 5, 13, kuro[2])
        cv.hline(65, 67, 4, kuro[2])
        cv.hline(66, 68, 5, cha[5])
        cv.rect(66, 6, 68, 9, orange[5])
        cv.vline(69, 6, 9, darkwood[2])       # lantern outer cage wire
        cv.set(67, 7, yellow[5])
        cv.set(67, 8, yellow[5])
        cv.hline(66, 68, 10, cha[3])

        # --- 3. Runic Wooden Side Planks & Frost-Bound Sledge Frame (x=7..67, y=14..21) ---
        # 100% 0-degree horizontal frost-dusted upper plank rail (y=14)
        cv.hline(7, 66, 14, cedar[5])
        for sx in (8, 9, 10, 18, 19, 28, 29, 30, 42, 43, 56, 57, 58, 64, 65):
            cv.set(sx, 14, white[6] if sx % 2 == 0 else coolwhite[4])

        # Heavy twin horizontal oak strakes (y=15..19)
        cv.rect(7, 15, 66, 16, floorwood[3])
        cv.hline(7, 66, 15, floorwood[4])
        cv.hline(7, 66, 17, darkwood[2])      # horizontal plank seam
        cv.rect(7, 18, 66, 19, wood[3])
        cv.hline(7, 66, 18, floorwood[3])
        cv.vline(7, 14, 20, darkwood[1])
        cv.vline(66, 14, 20, darkwood[1])

        # 5 Vertical forged-iron strap bindings with bright rivets
        for ix in (8, 22, 36, 50, 64):
            cv.vline(ix, 14, 20, steel[3])
            cv.vline(ix + 1, 14, 20, kuro[2])
            cv.set(ix, 15, steel[5])
            cv.set(ix, 19, steel[5])

        # Incised Elder Futhark Nordic runes carved cleanly into oak plank bays (y=15..18)
        # Warm pale-ash/ochre carved wood inlay (cedar[6] / cha[7]) + darkwood[1] shadow groove
        rune_glyphs = [
            # Bay 1 (x=14..16): Fehu (ᚠ) — merchant wealth
            [(14, 15), (14, 16), (14, 17), (14, 18), (15, 16), (16, 15), (15, 17), (16, 16)],
            # Bay 2 (x=28..30): Raido (ᚱ) — northern journey
            [(28, 15), (28, 16), (28, 17), (28, 18), (29, 15), (30, 16), (29, 17), (30, 18)],
            # Bay 3 (x=42..44): Algiz (ᛉ) — ward & protection
            [(43, 15), (43, 16), (43, 17), (43, 18), (42, 15), (44, 15), (42, 16), (44, 16)],
            # Bay 4 (x=56..58): Othala (ᛟ) — clan & trade hall
            [(57, 15), (56, 16), (58, 16), (57, 17), (56, 18), (58, 18)],
        ]
        for glyph in rune_glyphs:
            for gx, gy in glyph:
                cv.set(gx + 1, gy, darkwood[1])
            for gx, gy in glyph:
                cv.set(gx, gy, cha[7] if gy % 2 == 1 else cedar[6])

        # 100% 0-degree horizontal heavy bottom timber deck sill (x=7..67, y=20..21)
        cv.hline(7, 67, 20, wood[4])
        for fx in (11, 12, 25, 40, 41, 53, 62):
            cv.set(fx, 20, coolwhite[4])
        cv.hline(7, 67, 21, darkwood[1])

    return cv.im


def build_snow_cobble_preview_1x() -> Image.Image:
    """Build 16px-tile-aligned 1x preview canvas (208x96 -> 832x384 at 4x) on snow & cobble."""
    R = _get_ramps()
    white = R["white"]
    coolwhite = R["coolwhite"]
    stone = R["stone"]
    flagstone = R["flagstone"]
    pavement = R["pavement"]
    cedar = R["cedar"]

    w, h = 208, 96
    cv = Canvas(w, h)

    # Top snowbank border (y=0..8)
    cv.rect(0, 0, w - 1, 6, white[6])
    cv.hline(0, w - 1, 7, white[5])
    cv.hline(0, w - 1, 8, coolwhite[3])
    for x in range(4, w - 4, 19):
        cv.hline(x, min(w - 2, x + 6), 5, coolwhite[4])
        cv.hline(x + 3, min(w - 2, x + 9), 8, white[5])

    # Upper lane: Packed snow expedition trail (y=9..47) for Dog-Sled variants
    for y in range(9, 48):
        base = white[4] if (y % 5 != 0) else coolwhite[4]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 11) % 17, w, 17):
            cv.set(x, y, white[5] if (x + y) % 2 == 0 else coolwhite[3])
    # Subtle twin sled runner tracks pressed into packed snow (y=39, 41)
    cv.hline(6, w - 6, 39, coolwhite[2])
    cv.hline(6, w - 6, 41, coolwhite[3])

    # Mid timber & frost curb divider between snow trail and Viking cobblestone road (y=48..51)
    cv.hline(0, w - 1, 48, white[6])
    cv.hline(0, w - 1, 49, cedar[4])
    cv.hline(0, w - 1, 50, pavement[2])
    cv.hline(0, w - 1, 51, stone[1])

    # Lower lane: Frost-dusted northern granite cobblestone street (y=52..91) for Reindeer Sleighs
    cv.rect(0, 52, w - 1, 91, flagstone[3])
    for row_idx, y0 in enumerate(range(52, 91, 4)):
        offset = 4 if (row_idx % 2) else 0
        cv.hline(0, w - 1, y0, stone[2])  # horizontal mortar joint
        for x0 in range(-offset, w, 8):
            if 0 <= x0 < w:
                cv.vline(x0, y0, min(91, y0 + 3), stone[2])
            c_top = flagstone[4] if ((x0 // 8 + row_idx) % 2 == 0) else stone[4]
            c_mid = flagstone[3] if ((x0 // 8 + row_idx) % 3 != 0) else pavement[3]
            cv.hline(max(0, x0 + 1), min(w - 1, x0 + 6), min(91, y0 + 1), c_top)
            cv.hline(max(0, x0 + 1), min(w - 1, x0 + 6), min(91, y0 + 2), c_mid)
            # Frost & snow settled in cobblestone joints
            if (x0 + row_idx * 5) % 16 == 0 and 0 <= x0 + 2 < w:
                cv.set(x0 + 1, y0, coolwhite[4])
                cv.set(x0 + 2, y0, white[5])

    # Bottom snow-drifted stone curb (y=92..95)
    cv.hline(0, w - 1, 92, white[5])
    cv.hline(0, w - 1, 93, coolwhite[4])
    cv.rect(0, 94, w - 1, 95, stone[3])

    sheet = cv.im
    # Top snow lane: sn-veh-dog-sled-a (64x32) and sn-veh-dog-sled-b (64x32)
    sheet.alpha_composite(draw_dog_sled("a"), (24, 13))
    sheet.alpha_composite(draw_dog_sled("b"), (120, 13))

    # Bottom cobble lane: sn-veh-reindeer-sleigh-a (80x32) and sn-veh-reindeer-sleigh-b (80x32)
    sheet.alpha_composite(draw_reindeer_sleigh("a"), (16, 56))
    sheet.alpha_composite(draw_reindeer_sleigh("b"), (112, 56))

    return sheet


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"pure_black={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256[:16]} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    palette = load_palette(PALETTE_PATH)

    specs: list[tuple[str, Image.Image, tuple[int, int], str]] = [
        ("pieces/sn-veh-dog-sled-a.png", draw_dog_sled("a"), (64, 32), "car-side"),
        ("pieces/sn-veh-dog-sled-b.png", draw_dog_sled("b"), (64, 32), "car-side"),
        ("pieces/sn-veh-reindeer-sleigh-a.png", draw_reindeer_sleigh("a"), (80, 32), "truck-side"),
        ("pieces/sn-veh-reindeer-sleigh-b.png", draw_reindeer_sleigh("b"), (80, 32), "truck-side"),
    ]

    print("=== Snow-North Vehicle 1x Pieces Verification ===")
    for rel_path, img, expected_size, uclass in specs:
        assert img.size == expected_size, f"{rel_path}: expected {expected_size}, got {img.size}"
        full_path = out_dir / rel_path
        img.save(full_path)
        rep = verify_sprite(
            full_path,
            palette,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(rel_path, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification FAILED for {rel_path}: {rep.errors}")

    preview_1x = build_snow_cobble_preview_1x()
    preview_4x_path = out_dir / "preview_sn_b1_4x.png"
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4),
        Image.Resampling.NEAREST,
    ).save(preview_4x_path)

    print("\n=== 4x Preview Sheet Verification ===")
    rep_prev = verify_sprite(preview_4x_path, palette, forbid_pure_black=True)
    print(_format_report("preview_sn_b1_4x.png", rep_prev))
    if (
        not rep_prev.ok
        or rep_prev.palette_violations
        or rep_prev.alpha_violations
        or rep_prev.pure_black_pixels
    ):
        raise SystemExit(f"Verification FAILED for preview_sn_b1_4x.png: {rep_prev.errors}")


if __name__ == "__main__":
    main()
