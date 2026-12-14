#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Prehistoric & Wizarding World Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 vehicle chassis (4 variants total):
  1. ph-veh-bone-travois (64x32, 4x2 tiles, LOCKED 100% to prehistoric.json)
     Callable: draw_bone_travois(variant="a" | "b")
       - "a": Prehistoric mammoth-bone & timber hunting travois sled facing right —
              lashed rawhide cargo platform (sunlit 3/4 top plane >= 25% height)
              carrying tied spotted pelts, knapped flint spears, and woven reed basket,
              curved bleached ivory tusk runners, 0-degree horizontal twin pulling poles.
       - "b": Carved tribal dugout log canoe / log-raft facing right — generous sunlit
              3/4 hollowed timber interior (>= 28% height) with lashed wooden paddles,
              conical woven willow fish-trap & raw golden amber bundle, ivory totem prow,
              grounded dark waterline contact shadow.

  2. wz-veh-magic-coach (80x32, 5x2 tiles, LOCKED 100% to fable-city.json)
     Callable: draw_magic_coach(variant="a" | "b")
       - "a": Enchanted wizarding academy midnight-blue & brass-gilded carriage facing right —
              domed arcane roof with generous sunlit 3/4 flat top deck (>= 25% height) &
              inlaid gold star/crescent crest, warm glowing leaded-glass windows, floating
              ornate arcane coach lamps, high spoked wheels, elevated driver box & shafts on right.
       - "b": Royal wizarding express crimson-and-gold magical trunk coach facing right —
              flat 3/4 roof rack carrying strapped brass owl-cage (with snowy owl) & leather
              potion trunks, glowing brass coach lantern, gilded door trim & royal crest.

Saves:
  - pieces/ph-veh-bone-travois-a.png
  - pieces/ph-veh-bone-travois-b.png
  - pieces/wz-veh-magic-coach-a.png
  - pieces/wz-veh-magic-coach-b.png
  - preview_ph_wz_b1_4x.png

Verifies ph-veh-* strictly against prehistoric.json and wz-veh-* strictly against
fable-city.json via objectgen_v2.palette.verify_sprite(..., forbid_pure_black=True).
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

PREHISTORIC_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
FABLE_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


_PH_RAMPS: dict[str, list[RGBA]] | None = None
_WZ_RAMPS: dict[str, list[RGBA]] | None = None


def _get_ph_ramps() -> dict[str, list[RGBA]]:
    global _PH_RAMPS
    if _PH_RAMPS is None:
        _PH_RAMPS = load_ramps(PREHISTORIC_PALETTE_PATH)
    return _PH_RAMPS


def _get_wz_ramps() -> dict[str, list[RGBA]]:
    global _WZ_RAMPS
    if _WZ_RAMPS is None:
        _WZ_RAMPS = load_ramps(FABLE_PALETTE_PATH)
    return _WZ_RAMPS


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
    """Crisp dark grounded contact shadow using palette's darkest ink[0] + ink[1] feathering."""
    ink = R["ink"]
    cv.hline(x0 + 3, x1 - 3, y_top, ink[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
    cv.hline(x0, x1, y_top + 2, ink[0])
    cv.set(x0, y_top + 2, ink[1])
    cv.set(x1, y_top + 2, ink[1])
    cv.hline(x0 + 2, x1 - 2, y_top + 3, ink[0])
    cv.set(x0 + 2, y_top + 3, ink[1])
    cv.set(x1 - 2, y_top + 3, ink[1])


# ==============================================================================
# CHASSIS 1: ph-veh-bone-travois (64x32, 4x2 tiles, prehistoric.json)
# ==============================================================================


def _draw_travois_sled_a(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """ph-veh-bone-travois-a: Mammoth-bone & timber hunting travois sled facing right."""
    ink = R["ink"]
    cream = R["cream"]
    kinari = R["kinari"]
    white = R["white"]
    wood = R["wood"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    darkwood = R["darkwood"]
    straw = R["straw"]
    yellow = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    orange = R["orange"]
    foliage = R["foliage"]
    kuro = R["kuro"]
    stone = R["stone"]

    # 1. Grounded contact shadow under bone sled runners & front harness prop (y=25..28)
    _draw_contact_shadow(cv, 4, 45, 25, R)
    # Smaller contact shadow pad under right-side timber yoke prop stand (x=47..58, y=25..27)
    cv.hline(48, 57, 26, ink[0])
    cv.hline(47, 58, 27, ink[0])
    cv.set(47, 27, ink[1])
    cv.set(58, 27, ink[1])

    # 2. Far (North) Mammoth-Bone Runner glimpsed in 3/4 depth + front wooden prop leg
    # Glimpsed rear heel & front curved tusk tip of far runner
    cv.hline(5, 9, 20, cream[2])
    cv.hline(6, 9, 21, cream[1])
    cv.hline(39, 43, 20, cream[3])
    cv.set(44, 19, cream[4])
    cv.set(45, 18, cream[5])
    cv.set(45, 17, cream[2])
    # Short wooden parking prop leg holding the horizontal pulling poles level on right (x=51..52, y=19..26)
    cv.vline(51, 19, 26, wood[3])
    cv.vline(52, 19, 26, wood[1])
    cv.set(51, 22, cedar[4])

    # 3. Near (South) Curved Mammoth-Ivory Tusk Sled Runner (x=4..46, y=18..26)
    # 0-degree horizontal ivory sled runner beam (x=6..41, y=23..26)
    cv.hline(6, 41, 23, cream[6])        # sunlit ivory top ridge
    cv.hline(6, 41, 24, cream[4])        # warm bleached mammoth-bone core
    cv.hline(6, 41, 25, cream[2])        # lower bone shadow
    cv.hline(7, 40, 26, ink[0])          # crisp dark ground contact line
    # Bone growth rings & weathered cracks along ivory runner
    for gx in (10, 16, 22, 29, 35):
        cv.set(gx, 24, kinari[2])
        cv.set(gx + 1, 23, white[6])
    # Red-ochre painted tribal hunter bands on ivory tusk runner
    for ox in (14, 32):
        cv.vline(ox, 23, 25, red[3])
        cv.set(ox, 23, aka[5])

    # Upturned rear ivory runner heel (x=4..6, y=21..25)
    cv.set(4, 21, cream[2])
    cv.set(4, 22, cream[5])
    cv.set(5, 22, cream[6])
    cv.set(4, 23, cream[3])
    cv.set(5, 23, cream[4])
    cv.hline(4, 5, 24, cream[2])
    cv.set(5, 25, ink[0])

    # Dramatic curved mammoth-tusk prow curving up on the right (x=41..47, y=17..25)
    cv.hline(41, 43, 22, cream[6])
    cv.hline(42, 44, 23, cream[4])
    cv.hline(41, 43, 24, cream[2])
    cv.set(42, 25, ink[0])
    # Upward curved ivory tusk tip
    cv.hline(43, 45, 21, cream[6])
    cv.set(45, 22, cream[3])
    cv.hline(44, 46, 20, cream[6])
    cv.set(46, 21, cream[2])
    cv.set(45, 19, white[6])
    cv.set(46, 19, cream[5])
    cv.set(47, 18, white[6])
    cv.set(47, 17, cream[4])
    cv.set(46, 17, cream[2])
    # Ochre ring near tusk tip
    cv.set(45, 20, red[4])
    cv.set(46, 20, red[2])

    # 3 vertical mammoth-rib struts + dark sinew lashings joining runner to cargo pole (x=11..12, 24..25, 37..38)
    for sx in (11, 24, 37):
        cv.vline(sx, 19, 23, cream[5])
        cv.vline(sx + 1, 19, 23, cream[2])
        # Sinew cross-wrap at runner joint
        cv.hline(sx, sx + 1, 22, cha[2])
        cv.set(sx, 21, straw[5])

    # 4. Strictly 0-Degree Horizontal Twin Timber Pulling Poles Extending Right (x=4..61)
    # 4a. North (far) horizontal timber pulling pole (y=9..11, x=4..60)
    cv.hline(4, 60, 9, wood[1])          # 0-deg north bark sel-out
    cv.hline(4, 60, 10, cedar[5])        # sunlit peeled pine top
    cv.hline(4, 60, 11, wood[3])         # cylindrical inner shadow
    for kx in (6, 44, 50, 57):
        cv.set(kx, 10, cedar[6])
    # Tapered front pole tip at x=61
    cv.set(61, 10, cedar[4])
    cv.set(61, 11, wood[2])

    # 4b. Generous Sunlit 3/4 Lashed Rawhide & Split-Sapling Cargo Deck (x=7..40, y=10..17)
    # Transverse mammoth-bone end beams at x=7..8 and x=39..40
    for bx in (7, 39):
        cv.vline(bx, 10, 17, cream[5])
        cv.vline(bx + 1, 10, 17, cream[3])
    # Stretched rawhide & split-sapling 3/4 horizontal deck bed (x=9..38, y=11..16)
    for dy in range(11, 17):
        c_base = straw[4] if dy % 2 == 1 else straw[3]
        cv.hline(9, 38, dy, c_base)
    # Visible crisscross rawhide webbing thongs across exposed deck edges
    for wx in range(9, 39, 3):
        cv.set(wx, 11, cha[3])
        cv.set(wx + 1, 15, cream[5])
        cv.set(wx, 16, cha[2])

    # 4c. Transverse bone/timber harness yoke spreaders on right between twin poles (x=46..47 & x=55..56)
    for yx in (46, 55):
        cv.vline(yx, 10, 18, cream[5])
        cv.vline(yx + 1, 10, 18, cream[2])
        # Rawhide lashing knots at north & south pole intersections
        cv.rect(yx, 9, yx + 1, 11, cha[3])
        cv.set(yx, 10, straw[5])

    # Braided rawhide pulling harness trace loops at front right tips (x=58..61, y=12..16)
    cv.set(58, 12, straw[4])
    cv.set(59, 13, straw[5])
    cv.set(60, 14, straw[4])
    cv.set(59, 15, cha[5])
    cv.set(58, 16, cha[4])

    # 5. Prehistoric Hunting Cargo on the 3/4 Platform (Sunlit top plane y=6..16 >= 31% height!)
    # 5a. Left cargo (x=9..21, y=6..16): Stacked rolled spotted animal pelts & mammoth fur
    # North sel-out of pelts (0-deg horizontal)
    cv.hline(10, 20, 6, cha[2])
    cv.set(9, 7, cha[2])
    cv.set(21, 7, cha[2])
    # Generous sunlit 3/4 top plane of rolled spotted pelts (y=7..11)
    cv.hline(10, 20, 7, cha[6])
    cv.hline(9, 21, 8, cha[7])
    cv.hline(9, 21, 9, cha[5])          # crease between twin stacked fur rolls
    cv.hline(9, 21, 10, cha[7])
    cv.hline(9, 21, 11, cha[6])
    # Creamy inner hide roll ends on left/right + prehistoric leopard dark spots on top plane
    for ry in (8, 10, 11):
        cv.set(9, ry, cream[5])
        cv.set(21, ry, kinari[4])
    for sx, sy in [(11, 7), (15, 8), (19, 8), (13, 10), (18, 11)]:
        cv.set(sx, sy, darkwood[2])
    # Shaded vertical south face of pelt bundle (y=12..15)
    cv.hline(9, 21, 12, cha[4])
    cv.hline(9, 21, 13, cha[3])
    cv.hline(9, 21, 14, cha[2])
    cv.hline(10, 20, 15, darkwood[2])
    # Two red-ochre rawhide tie-down straps cinching the pelts (x=12 & x=17)
    for tx in (12, 17):
        cv.vline(tx, 7, 15, red[3])
        cv.set(tx, 7, aka[6])
        cv.set(tx, 10, aka[5])

    # 5b. Center-Right cargo (x=23..33, y=6..15): Woven Reed Hunter's Basket with domed lid & bone tools
    cv.hline(24, 32, 6, straw[2])        # 0-deg woven basket lid north edge
    # Sunlit 3/4 woven reed basket top plane (y=7..10) with textured concentric willow-weave & leather handle
    cv.hline(23, 33, 7, straw[5])
    cv.hline(23, 33, 8, yellow[4])
    cv.hline(23, 33, 9, straw[5])
    cv.hline(23, 33, 10, yellow[5])      # bright sunlit south woven rim of basket
    for wx in range(24, 33, 2):
        cv.set(wx, 7, yellow[5])
        cv.set(wx, 8, straw[3])
        cv.set(wx + 1 if wx < 32 else wx, 9, cha[5])
    # Braided rawhide handle loop & tucked fern sprig + carved bone awl on basket lid
    cv.hline(27, 29, 7, cha[3])
    cv.set(28, 7, aka[5])
    cv.set(25, 8, foliage[4])
    cv.set(26, 9, foliage[5])
    cv.hline(30, 32, 8, cream[6])        # carved bone scraper tucked under lid strap
    # Woven basket south vertical wall (y=11..15) with 2px checkerboard reed weave + ochre band
    for by in range(11, 16):
        for bx in range(23, 34):
            if by == 13:
                c = red[3] if (bx % 2 == 0) else straw[4]
            elif by == 15:
                c = straw[1]
            else:
                c = straw[4] if ((bx + by) % 2 == 0) else yellow[3]
            cv.set(bx, by, c)
    cv.vline(23, 10, 14, straw[2])
    cv.vline(33, 10, 14, straw[1])

    # 5c. Twin Long 0-Degree Horizontal Knapped-Flint Hunting Spears Lashed Pointing Right (x=10..48)
    # Spear 1 (upper deck slot, y=11..12, shaft x=14..41, tapered leaf flint blade x=42..48)
    cv.hline(14, 41, 11, floorwood[5])
    cv.hline(22, 41, 12, wood[2])
    # Sinew hafting collar + red ochre feather tuft at x=40..41
    cv.vline(41, 11, 12, cream[6])
    cv.set(40, 12, red[4])
    cv.set(40, 13, orange[5])
    # Tapered razor-sharp knapped flint spearhead pointing right (+x, x=42..48)
    cv.hline(42, 44, 10, stone[4])       # upper flint shoulder
    cv.set(42, 10, kuro[2])
    cv.hline(42, 47, 11, stone[6])       # bright chipped flint spine
    cv.set(48, 11, white[6])             # 1px razor point!
    cv.hline(42, 45, 12, kuro[2])        # dark lower obsidian bevel
    cv.set(43, 12, stone[4])

    # Spear 2 (south cargo lash, y=15, shaft x=8..39, staggered obsidian point x=40..45)
    cv.hline(8, 39, 15, cedar[6])
    cv.hline(8, 39, 16, wood[2])
    cv.vline(39, 15, 16, straw[5])
    cv.hline(40, 42, 14, stone[4])
    cv.hline(40, 44, 15, stone[6])
    cv.set(45, 15, white[6])
    cv.hline(40, 42, 16, kuro[1])

    # 6. South (Near) 0-Degree Horizontal Timber Pulling Pole (y=17..19, x=4..61)
    cv.hline(4, 60, 17, cedar[6])        # bright sunlit 0-deg top edge of near timber pole
    cv.hline(4, 61, 18, floorwood[4])    # warm peeled-timber mid-core
    cv.hline(5, 60, 19, wood[1])         # crisp 0-deg bottom shadow edge
    cv.set(4, 18, wood[2])
    cv.set(61, 17, cedar[4])
    # Bark knots along south pole
    for kx in (15, 28, 42, 52):
        cv.set(kx, 18, wood[3])
    # Rawhide cross-lashings binding south pole to struts & yoke spreaders
    for lx in (7, 11, 24, 37, 46, 55):
        cv.rect(lx, 17, lx + 1, 19, cha[3])
        cv.set(lx, 17, straw[5])
        cv.set(lx + 1, 18, cha[5])


def _draw_dugout_canoe_b(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """ph-veh-bone-travois-b: Carved tribal dugout log canoe / log-raft facing right."""
    ink = R["ink"]
    cream = R["cream"]
    white = R["white"]
    wood = R["wood"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    darkwood = R["darkwood"]
    straw = R["straw"]
    yellow = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    orange = R["orange"]
    rooftile = R["rooftile"]
    foliage = R["foliage"]
    glass = R["glass"]
    cw = R["coolwhite"]

    # 1. Crisp grounded waterline contact shadow (y=25..28, x=4..59, darkest ink[0])
    _draw_contact_shadow(cv, 4, 59, 25, R)

    # 2. North (Far) Outrigger Stabilizer Float Log glimpsed behind canoe (x=15..46, y=7..9)
    # Gives instant log-raft / tribal outrigger dugout silhouette in 3/4 view!
    cv.hline(16, 45, 7, wood[1])
    cv.hline(15, 46, 8, cedar[5])
    cv.set(15, 8, cream[4])              # carved tapered float end
    cv.set(46, 8, cream[4])
    # Twin transverse outrigger cross-booms connecting float log into north gunwale (x=20..21, 40..41)
    for bx in (20, 40):
        cv.rect(bx, 7, bx + 1, 9, straw[5])
        cv.set(bx + 1, 8, cha[3])

    # 3. Generous Sunlit 3/4 Hollowed Timber Dugout Interior & 0-Degree Gunwales (y=9..18 = 10px = 31.2%!)
    # 3a. Strictly 0-degree horizontal North Gunwale (y=9..10, x=9..52)
    cv.hline(9, 52, 9, darkwood[2])      # 0-deg north bark sel-out
    cv.hline(9, 52, 10, cedar[6])        # sunlit adze-carved top gunwale rim
    for nx in (14, 26, 36, 48):
        cv.set(nx, 10, cream[5])         # bright chipped adze facet highlights

    # 3b. Fire-Hollowed & Adze-Carved Timber Interior Cavity (x=10..51, y=11..16)
    cv.hline(10, 51, 11, darkwood[2])    # recessed inner north wall shadow
    cv.hline(10, 51, 12, wood[3])
    for iy in (13, 14, 15, 16):
        c_floor = floorwood[3] if iy % 2 == 1 else cedar[3]
        cv.hline(10, 51, iy, c_floor)
    # Longitudinal adze-scraped wood grain streaks inside floor
    for gx in (13, 24, 38, 47):
        cv.hline(gx, gx + 3, 14, floorwood[4])

    # Integral carved transverse log thwarts / ribs across 3/4 cavity (x=23..24 & x=37..38)
    for tx in (23, 37):
        cv.vline(tx, 10, 17, cedar[6])
        cv.vline(tx + 1, 10, 17, floorwood[4])
        cv.set(tx, 10, cream[5])

    # 3c. Aft & Fore Solid Carved Log Decks (Sunlit 3/4 flat top surfaces!)
    # Stern flat carved log block (x=4..10, y=10..17) with coiled mooring rope
    cv.hline(5, 9, 9, darkwood[2])
    cv.rect(4, 10, 10, 16, cedar[5])
    cv.hline(5, 10, 11, cedar[6])
    cv.vline(4, 10, 16, wood[2])
    # Coiled hemp mooring rope on sunlit stern deck (x=5..9, y=11..15)
    cv.rect(6, 11, 9, 14, straw[4])
    cv.hline(6, 8, 11, straw[5])
    cv.set(7, 12, straw[2])
    cv.set(8, 13, straw[5])
    cv.hline(6, 9, 14, straw[3])

    # Bow / Prow sunlit 3/4 carved deck & twin Mammoth-Ivory Totem Horns facing right (+x, x=51..61)
    cv.hline(52, 57, 9, darkwood[2])
    cv.rect(51, 10, 58, 17, cedar[5])
    cv.hline(52, 57, 11, cedar[6])
    cv.hline(52, 58, 12, floorwood[5])
    # Lashed red-ochre rawhide collar securing twin curved mammoth-ivory totem tusks at prow (x=54..61)
    cv.rect(54, 10, 55, 17, red[3])
    cv.vline(54, 11, 16, aka[5])
    # North ivory prow horn (y=7..9, x=56..60)
    cv.hline(56, 58, 9, cream[5])
    cv.hline(57, 59, 8, cream[6])
    cv.set(60, 7, white[6])
    cv.set(59, 7, cream[3])
    # South main curved ivory prow tusk pointing right & up (x=56..61, y=11..15)
    cv.hline(56, 59, 14, cream[5])
    cv.hline(57, 60, 13, cream[6])
    cv.hline(58, 61, 12, white[6])
    cv.set(61, 11, white[6])
    cv.set(60, 11, cream[4])
    cv.hline(56, 59, 15, cream[2])

    # 4. Interior Cargo inside the 3/4 Hollowed Dugout (x=11..50)
    # 4a. Aft bay (x=11..22, y=11..16): Conical Woven Willow Fish-Trap + glinting silver fish
    cv.hline(12, 21, 11, straw[5])
    cv.hline(11, 22, 12, yellow[4])
    cv.hline(11, 22, 13, straw[4])
    cv.hline(11, 22, 14, yellow[3])
    cv.hline(12, 21, 15, straw[2])
    # Dark inverted funnel entrance on left (x=11..12, y=12..14) + woven hoop ribs
    cv.vline(11, 12, 14, straw[1])
    cv.set(12, 13, darkwood[1])
    for hx in (14, 17, 20):
        cv.vline(hx, 11, 15, cha[4])
        cv.set(hx, 11, straw[5])
    # Glinting caught river-fish tail peeking inside trap weave
    cv.set(15, 12, glass[5])
    cv.set(16, 13, cw[5])
    cv.set(18, 12, glass[6])

    # 4b. Mid bay (x=25..36, y=9..16): Fern-cushioned Raw Golden Amber & Pelt Trade Bundle
    # Emerald jungle fern fronds lining the cavity
    cv.hline(25, 36, 15, foliage[3])
    cv.set(25, 13, foliage[5])
    cv.set(26, 12, foliage[6])
    cv.set(35, 12, foliage[5])
    cv.set(36, 14, foliage[4])
    # Open rawhide wrap holding chunky translucent golden prehistoric amber nodules (x=26..34, y=9..15)
    cv.hline(27, 33, 9, orange[2])
    cv.hline(27, 34, 10, orange[5])
    cv.hline(26, 34, 11, orange[4])
    cv.hline(26, 34, 12, orange[3])
    cv.set(28, 10, yellow[5])            # bright sunlit amber resin glint
    cv.set(29, 10, white[6])
    cv.set(32, 11, yellow[5])
    cv.set(30, 12, rooftile[5])
    # Tied rawhide bundle base & sinew cord (y=13..15)
    cv.hline(26, 34, 13, cha[6])
    cv.hline(26, 34, 14, cha[4])
    cv.hline(27, 33, 15, cha[2])
    cv.vline(30, 10, 15, straw[5])

    # 4c. Fore bay (x=35..51): Twin Lashed Carved Wooden Paddles (0-degree horizontal!)
    # Upper paddle (shaft x=35..43, broad red-ochre tipped leaf blade x=44..50, y=11..13)
    cv.hline(35, 43, 12, cedar[6])
    cv.set(35, 12, cream[5])             # T-grip handle
    cv.hline(44, 49, 11, floorwood[5])
    cv.hline(44, 50, 12, floorwood[4])
    cv.hline(44, 49, 13, wood[3])
    cv.vline(48, 11, 13, red[4])         # tribal red-ochre painted paddle stripe
    cv.vline(49, 11, 13, cream[5])

    # Lower paddle resting along south gunwale (blade on left x=39..44, shaft x=45..52, y=15..16)
    cv.hline(39, 44, 15, floorwood[5])
    cv.hline(39, 44, 16, floorwood[3])
    cv.vline(40, 15, 16, red[4])
    cv.hline(45, 52, 15, cedar[6])

    # 5. Strictly 0-Degree Horizontal South Gunwale & Sculpted Adze-Carved Log Hull (y=17..25)
    cv.hline(6, 56, 17, cedar[6])        # bright sunlit 0-deg south gunwale top lip
    cv.hline(5, 57, 18, floorwood[4])    # upper chine bevel
    # Rawhide gunwale lashing wraps
    for lx in (10, 20, 23, 37, 40, 50):
        cv.vline(lx, 17, 18, straw[5])
        cv.set(lx + 1, 17, cha[3])

    # Tribal carved & painted hull side with sleek boat rocker taper at bow & stern (y=19..25)
    cv.hline(5, 58, 19, wood[4])
    # Prehistoric red-ochre & bone-clay chevron frieze along mid-hull (y=20..21, x=8..54)
    cv.hline(6, 57, 20, wood[3])
    cv.hline(8, 55, 21, wood[2])
    for px in range(10, 51, 4):
        cv.set(px, 20, red[4])
        cv.set(px + 1, 20, cream[5])
        cv.set(px + 1, 21, red[3])
        cv.set(px + 2, 21, aka[5])
    # Painted tribal spirit-eye on right bow cheek (x=52..55, y=19..21)
    cv.hline(52, 55, 19, cream[5])
    cv.hline(52, 55, 20, cream[6])
    cv.set(54, 20, ink[0])               # pupil looking right (+x)
    cv.set(53, 20, red[3])
    cv.hline(52, 54, 21, red[3])

    # Lashed south rubbing-strake / side stabilizer pole along hull (x=13..48, y=22..23)
    cv.hline(9, 53, 22, wood[2])
    cv.hline(13, 48, 22, cedar[5])       # sunlit top of side stabilizer log
    cv.hline(11, 51, 23, darkwood[2])
    cv.hline(13, 48, 23, wood[3])
    for rx in (15, 26, 36, 46):
        cv.vline(rx, 22, 23, straw[4])

    # Wet dark-timber lower bilge & keel resting in waterline shadow (y=24..25)
    cv.hline(12, 49, 24, darkwood[1])
    cv.hline(14, 47, 25, ink[0])


def draw_bone_travois(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) prehistoric vehicle locked 100% to prehistoric.json."""
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported bone_travois variant {variant!r}; expected 'a' or 'b'")
    R = _get_ph_ramps()
    cv = Canvas(64, 32)
    if variant == "a":
        _draw_travois_sled_a(cv, R)
    else:
        _draw_dugout_canoe_b(cv, R)
    return cv.im


# ==============================================================================
# CHASSIS 2: wz-veh-magic-coach (80x32, 5x2 tiles, fable-city.json)
# ==============================================================================


def _draw_spoked_carriage_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    radius: int,
    R: dict[str, list[RGBA]],
    *,
    spoke_light: RGBA,
    spoke_mid: RGBA,
    rim_gold: RGBA,
) -> None:
    """Draw high spoked Victorian wizarding carriage wheel (radius=5 rear, radius=4 front)."""
    ink = R["ink"]
    kuro = R["kuro"]
    yellow = R["yellow"]
    cream = R["cream"]

    r_out_sq = radius * radius + 2
    r_in_sq = (radius - 1) * (radius - 1)

    # Dark under-coach void behind upper half of wheel so spokes read crisply
    for dy in range(-radius, 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= r_out_sq:
                cv.set(cx + dx, cy + dy, ink[0])

    # 8 radiating spokes inside wheel interior
    for dy in range(-(radius - 1), radius):
        for dx in range(-(radius - 1), radius):
            d2 = dx * dx + dy * dy
            if 1 < d2 <= r_in_sq:
                on_cross = (dx == 0 or dy == 0)
                on_diag = (abs(dx) == abs(dy))
                if on_cross or on_diag:
                    c = spoke_light if (dy <= 0 and dx <= 1) else spoke_mid
                    cv.set(cx + dx, cy + dy, c)

    # Outer iron-shod tire + gilded inner felloe ring
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            d2 = dx * dx + dy * dy
            if r_in_sq < d2 <= r_out_sq:
                if dy >= radius - 1 or dx >= radius:
                    c = ink[0]
                elif dy <= -(radius - 1) and dx <= 1:
                    c = kuro[3]
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)
            elif r_in_sq - 3 < d2 <= r_in_sq and radius >= 5:
                # Subtle gilded inner wheel rim accent on the larger rear wheel
                if not (dx == 0 or dy == 0 or abs(dx) == abs(dy)):
                    cv.set(cx + dx, cy + dy, rim_gold)

    # Brass center hubcap
    for sx, sy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        cv.set(cx + sx, cy + sy, yellow[4])
    cv.set(cx, cy, cream[6])


def _draw_glowing_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    R: dict[str, list[RGBA]],
    *,
    frame_c: RGBA,
) -> None:
    """Warm candlelit leaded-glass coach window with gilded frame & muntin crossbars."""
    yellow = R["yellow"]
    orange = R["orange"]
    cream = R["cream"]
    wood = R["wood"]

    # Outer gilded window molding
    cv.rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1, frame_c)
    # Warm enchanted interior glow gradient
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y == y0:
                c = orange[3]            # upper velvet curtain valance shadow
            elif y == y0 + 1:
                c = yellow[5]
            elif y == y1:
                c = orange[4]
            else:
                c = cream[6] if (x + y) % 3 == 0 else yellow[5]
            cv.set(x, y, c)

    # Fine dark-brass leaded muntin crossbar
    mx = (x0 + x1) // 2
    my = (y0 + y1) // 2
    cv.vline(mx, y0 + 1, y1, wood[2])
    cv.hline(x0, x1, my, orange[3])
    cv.set(x0 + 1, y0 + 1, cream[6])     # crisp upper-left glass glint


def draw_magic_coach(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) wizarding carriage locked 100% to fable-city.json."""
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported magic_coach variant {variant!r}; expected 'a' or 'b'")

    R = _get_wz_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    navy = R["navy"]
    blue = R["blue"]
    red = R["red"]
    maple = R["maple"]
    brick = R["brick"]
    yellow = R["yellow"]
    orange = R["orange"]
    cream = R["cream"]
    white = R["white"]
    cw = R["coolwhite"]
    wood = R["wood"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    straw = R["straw"]
    glass = R["glass"]
    teal = R["teal"]
    foliage = R["foliage"]
    green = R["green"]
    pink = R["pink"]

    is_acad = (variant == "a")

    # Livery palette selection (Midnight-Blue & Brass vs Royal Crimson & Gold)
    if is_acad:
        body_sel = navy[1]
        body_dark = navy[1]
        body_mid = navy[2]
        body_light = navy[3]
        body_hi = navy[4]
        roof_base = navy[3]
        roof_mid = navy[4]
        roof_hi = blue[4]
        roof_spec = navy[5]
    else:
        body_sel = maple[1]
        body_dark = maple[1]
        body_mid = red[2]
        body_light = red[3]
        body_hi = brick[5]
        roof_base = red[2]
        roof_mid = red[3]
        roof_hi = red[4]
        roof_spec = brick[5]

    # 1. Crisp Dark-Indigo Grounded Contact Shadow (y=26..29, x=5..73, ink[0] #1a1226)
    _draw_contact_shadow(cv, 5, 73, 26, R)

    # 2. Glimpsed Far-Side Wheels & Undercarriage Axle Beam (for rich 3/4 depth)
    # Far rear wheel rim arc peeking at (cx=19, cy=22) & far front wheel at (cx=63, cy=23)
    for dx in range(-3, 5):
        cv.set(19 + dx, 26, ink[1])
        cv.set(63 + dx, 26, ink[1])
    # Horizontal wrought-iron undercarriage reach bar & gilded swan-neck perch (y=22..23, x=14..64)
    cv.hline(14, 64, 23, kuro[1])
    cv.hline(53, 63, 22, yellow[3])      # gilded swan-neck curve under driver box

    # 3. Rear C-Spring Suspension & Rear Boot / Trunk Platform (x=3..12, y=13..23)
    # Ornate curved gilded C-spring (x=4..9, y=19..23)
    cv.hline(5, 11, 22, yellow[3])
    cv.set(4, 21, yellow[4])
    cv.set(4, 20, yellow[5])
    cv.set(5, 19, yellow[4])
    cv.hline(5, 12, 21, kuro[2])         # rear boot timber platform

    if is_acad:
        # Variant 'a': Midnight-blue brass-bound arcane spellbook trunk on rear boot (x=5..11, y=15..20)
        cv.hline(6, 11, 15, navy[1])
        cv.hline(5, 11, 16, navy[4])     # sunlit 3/4 top lid of rear boot
        cv.hline(5, 11, 17, yellow[4])   # brass clasp band
        cv.rect(5, 18, 11, 20, navy[2])
        cv.vline(5, 16, 20, yellow[3])
        cv.vline(8, 16, 20, yellow[4])
    else:
        # Variant 'b': Tall mahogany & brass royal express steamer trunk on rear rack (x=3..11, y=13..20)
        cv.hline(4, 11, 13, wood[1])
        cv.hline(4, 11, 14, cedar[6])    # sunlit 3/4 flat trunk top
        cv.hline(4, 11, 15, cedar[5])
        cv.hline(3, 11, 16, yellow[5])   # bright brass trunk rim & latch
        cv.rect(3, 17, 11, 20, wood[4])
        cv.hline(4, 11, 19, wood[3])
        for sx in (5, 9):
            cv.vline(sx, 14, 20, straw[5])  # leather trunk straps
            cv.set(sx, 16, yellow[5])

    # 4. Main Ornate Wizarding Coach Cabin Body (x=12..54, y=3..24)
    # 4a. Generous Sunlit 3/4 Flat Top Roof Deck (y=3..11 -> 9px roof assembly, 8px deck = 25.0% height!)
    cv.hline(13, 53, 3, body_sel)        # strictly 0-deg horizontal north roof edge
    cv.hline(12, 54, 4, yellow[4])       # north gilded brass cornice rail
    # Sunlit 3/4 flat top roof deck (y=5..10, x=12..54)
    cv.hline(12, 54, 5, roof_hi)
    cv.hline(12, 54, 6, roof_spec)
    cv.hline(12, 54, 7, roof_mid)
    cv.hline(12, 54, 8, roof_mid)
    cv.hline(12, 54, 9, roof_hi)
    cv.hline(12, 54, 10, roof_base)
    cv.vline(12, 5, 10, yellow[3])       # west gilded roof trim
    cv.vline(54, 5, 10, yellow[4])       # east gilded roof trim
    # Strictly 0-deg horizontal south gilded brass roof cornice rail (y=11)
    cv.hline(11, 55, 11, yellow[5])
    cv.set(11, 11, cream[6])
    cv.set(55, 11, cream[6])

    if is_acad:
        # Variant 'a' Roof Feature: Inlaid Gold Crescent Moon & Arcane Star Crest on flat 3/4 roof deck!
        # Ornate gilded brass corner spirelets at roof corners
        cv.set(12, 3, yellow[5])
        cv.set(54, 3, yellow[5])
        # Subtle gilded inner border rectangle on flat roof deck (x=16..50, y=5..9)
        cv.hline(16, 50, 5, blue[4])
        for rx in (17, 23, 43, 49):
            cv.set(rx, 7, glass[6])      # tiny arcane silver-cyan constellation stars
            cv.set(rx + 1, 9, navy[5])
        # Gleaming gold crescent moon (x=28..33, y=5..9)
        for mx, my in [
            (30, 5), (31, 5), (32, 5),
            (29, 6), (30, 6),
            (28, 7), (29, 7),
            (29, 8), (30, 8),
            (30, 9), (31, 9), (32, 9),
        ]:
            cv.set(mx, my, yellow[5])
        cv.set(29, 7, cream[6])
        cv.set(30, 6, cream[6])
        # Gleaming 4-point arcane gold star beside crescent (x=35..39, y=5..9)
        cv.vline(37, 5, 9, yellow[5])
        cv.hline(35, 39, 7, yellow[5])
        cv.set(37, 7, cream[6])
        cv.set(36, 6, yellow[4])
        cv.set(38, 8, yellow[4])
    else:
        # Variant 'b' Roof Feature: Wrought-iron/brass roof rack loaded with Leather Potion Trunks & Snowy Owl Cage!
        # North & south brass roof-rack rails with vertical stanchions (0-degree horizontal!)
        cv.hline(14, 53, 3, yellow[3])
        cv.hline(14, 53, 4, yellow[5])
        for post_x in (14, 27, 40, 52):
            cv.set(post_x, 3, cream[6])
            cv.set(post_x, 10, yellow[4])

        # Roof Item 1 (x=16..28, y=3..9): Stacked Leather & Emerald Apothecary Potion Trunks
        # Leather steamer trunk (x=16..23, y=4..9)
        cv.hline(16, 23, 4, wood[2])
        cv.hline(16, 23, 5, cedar[6])    # sunlit 3/4 flat trunk lid
        cv.hline(16, 23, 6, cedar[5])
        cv.hline(16, 23, 7, yellow[4])   # brass trim strip
        cv.hline(16, 23, 8, wood[4])
        cv.hline(16, 23, 9, wood[3])
        cv.vline(18, 5, 9, straw[5])     # buckle strap
        cv.vline(21, 5, 9, straw[5])
        # Emerald potion chest + glowing magenta/cyan vials (x=24..30, y=5..9)
        cv.hline(24, 30, 5, foliage[1])
        cv.hline(24, 30, 6, green[4])    # sunlit 3/4 green chest lid
        cv.hline(24, 30, 7, foliage[4])
        cv.hline(24, 30, 8, foliage[2])
        cv.hline(24, 30, 9, foliage[1])
        # Glowing corked potion bottles strapped in side rack (x=28..30)
        cv.set(28, 6, cream[5])          # cork
        cv.set(28, 7, pink[4])           # magenta elixir
        cv.set(28, 8, pink[5])
        cv.set(30, 6, cream[5])
        cv.set(30, 7, glass[6])          # cyan mana draught
        cv.set(30, 8, teal[4])

        # Roof Item 2 (x=33..43, y=1..9): Domed Brass Owl-Cage with Crisp Perched Snowy Owl inside!
        cv.hline(36, 40, 1, yellow[4])
        cv.set(38, 0, yellow[5])         # brass top ring handle
        cv.hline(34, 42, 2, yellow[5])
        cv.hline(33, 43, 3, yellow[3])
        # Dark recessed cage interior (x=34..42, y=3..7) so snowy owl silhouette pops cleanly!
        cv.rect(34, 3, 42, 7, ink[0])
        cv.hline(35, 41, 7, wood[4])     # wooden owl perch bar inside cage
        # Petite snowy white owl (x=37..39, y=3..6) with dark cage air gap on both sides!
        cv.hline(37, 39, 3, white[6])    # round snowy owl head
        cv.set(37, 4, yellow[5])         # amber left eye
        cv.set(38, 4, white[6])
        cv.set(39, 4, yellow[5])         # amber right eye
        cv.hline(37, 39, 5, white[6])    # snowy chest
        cv.set(39, 5, cw[3])             # speckled wing
        cv.hline(37, 38, 6, cw[4])       # tucked tail/feet on perch
        # Delicate brass cage side arches & wire bar glint
        cv.vline(33, 4, 8, yellow[4])
        cv.vline(43, 4, 8, yellow[3])
        cv.vline(35, 3, 7, yellow[2])
        cv.vline(41, 3, 7, yellow[2])
        cv.hline(33, 43, 8, yellow[4])
        cv.hline(33, 43, 9, wood[2])     # leather tie-down base pad + crimson strap
        cv.vline(38, 8, 9, red[3])

        # Roof Item 3 (x=45..51, y=5..9): Rolled scarlet & gold wizard travelling rug
        cv.hline(45, 51, 5, maple[2])
        cv.hline(45, 51, 6, brick[5])
        cv.hline(45, 51, 7, yellow[4])
        cv.hline(45, 51, 8, maple[4])
        cv.vline(47, 5, 9, straw[5])
        cv.vline(50, 5, 9, straw[5])

    # 4b. Coach Cabin Side Elevation (y=12..23, x=12..54)
    # Upper frieze shadow directly beneath overhanging 0-deg roof cornice (y=12)
    cv.hline(12, 54, 12, body_dark)
    # Main upper cabin wall (y=13..17)
    cv.rect(12, 13, 54, 17, body_mid)
    cv.vline(12, 12, 22, yellow[3])      # rear gilded corner pillar
    cv.vline(54, 12, 22, yellow[4])      # front gilded corner pillar

    # 3 Warm Glowing Leaded-Glass Windows (Rear quarter, Central Door, Front quarter)
    _draw_glowing_window(cv, 15, 13, 22, 17, R, frame_c=yellow[3])
    _draw_glowing_window(cv, 29, 13, 37, 17, R, frame_c=yellow[4])
    _draw_glowing_window(cv, 44, 13, 51, 17, R, frame_c=yellow[3])

    # Strictly 0-degree horizontal gilded waist molding (y=18, x=12..54)
    cv.hline(12, 54, 18, yellow[5])
    for gx in range(14, 54, 6):
        cv.set(gx, 18, cream[6])

    # Sculpted lower coach hull (y=19..23, x=13..53) with slightly tucked curved rocker bottom
    cv.hline(13, 53, 19, body_light)
    cv.hline(13, 53, 20, body_mid)
    cv.hline(14, 52, 21, body_mid)
    cv.hline(15, 51, 22, body_dark)
    cv.hline(16, 50, 23, yellow[3])      # gilded bottom rocker trim

    # Central Royal/Academy Coach Door Frame & Crest (x=27..39, y=12..23)
    cv.vline(27, 12, 23, yellow[4])
    cv.vline(39, 12, 23, yellow[4])
    if not is_acad:
        # Extra rich double-gilded royal express door trim on variant 'b'
        cv.vline(28, 19, 22, yellow[5])
        cv.vline(38, 19, 22, yellow[5])
        cv.hline(28, 38, 22, yellow[4])
    # Brass door latch handle on right side of door (x=37..38, y=19)
    cv.set(37, 19, cream[6])
    cv.set(38, 19, yellow[5])
    # Miniature gilded crest emblem centered on lower door panel (x=32..34, y=20..21)
    cv.hline(32, 34, 20, yellow[5])
    cv.set(33, 20, cream[6])
    cv.set(33, 21, yellow[4])
    # Decorative brass scrollwork on rear & front lower quarter panels
    cv.hline(18, 22, 20, body_hi)
    cv.set(20, 20, yellow[4])
    cv.hline(44, 48, 20, body_hi)
    cv.set(46, 20, yellow[4])

    # Folding iron & brass boarding step beneath central door (x=31..35, y=24..25)
    cv.vline(31, 23, 25, kuro[2])
    cv.vline(35, 23, 25, kuro[2])
    cv.hline(31, 35, 25, yellow[4])

    # 5. Floating / Mounted Ornate Arcane Coach Lamps
    if is_acad:
        # Variant 'a': Floating-feel ornate arcane coach lamps hovering in mid-air with clear gap!
        # Rear floating arcane lantern (x=5..8, y=4..9) hovering clear of rear cabin pillar (x=12)!
        cv.set(10, 11, yellow[4])        # small brass spell-anchor stub on coach corner (2px air gap!)
        cv.hline(6, 7, 4, yellow[5])     # pointed brass lantern spire
        cv.hline(5, 8, 5, yellow[4])
        cv.rect(5, 6, 8, 7, glass[6])    # arcane starlight cyan-gold core
        cv.set(6, 6, white[6])
        cv.set(7, 7, yellow[5])
        cv.hline(5, 8, 8, yellow[3])
        cv.set(6, 9, teal[5])            # hovering arcane levitation mote underneath
        cv.set(9, 7, glass[5])           # tiny floating magic spark between lamp & coach

        # Front floating ornate coach lamp hovering ahead of cabin pillar (x=58..61, y=3..9, 2px gap above seat y=12!)
        cv.set(55, 8, yellow[4])         # small brass spell-anchor on front pillar (2px air gap to x=58!)
        cv.set(56, 6, glass[5])          # tiny hovering arcane spark mote in the air gap
        cv.hline(59, 60, 3, yellow[5])   # spire finial
        cv.hline(58, 61, 4, yellow[4])
        cv.rect(58, 5, 61, 7, yellow[5])
        cv.set(59, 5, white[6])          # bright magical flame
        cv.set(60, 6, cream[6])
        cv.set(58, 6, glass[6])          # arcane blue-cyan halo rim
        cv.set(61, 6, glass[5])
        cv.hline(58, 61, 8, yellow[4])
        cv.set(59, 9, teal[5])           # floating levitation spark below lantern
    else:
        # Variant 'b': Classic gleaming golden-amber brass express lantern mounted at front (x=56..60, y=6..12)
        cv.hline(55, 57, 11, yellow[3])  # solid brass mounting arm
        cv.hline(57, 59, 6, yellow[5])
        cv.hline(56, 60, 7, yellow[4])
        cv.rect(57, 8, 59, 10, yellow[5])
        cv.set(58, 8, white[6])
        cv.set(58, 9, cream[6])
        cv.vline(56, 8, 10, orange[4])
        cv.vline(60, 8, 10, cream[5])    # bright forward lens projecting right (+x)
        cv.hline(57, 59, 11, yellow[4])
        cv.set(58, 12, yellow[3])

    # 6. Elevated Front Driver's Box (Coachman's Seat), Footboard & Hitch Shafts on Right (x=55..77)
    # 3/4 Tufted Seat Cushion & Brass Armrest Rail (x=55..63, y=12..15)
    seat_top = navy[4] if is_acad else cedar[6]
    seat_side = navy[2] if is_acad else floorwood[3]
    cv.hline(55, 62, 12, yellow[4])      # 0-deg brass grab rail along seat top
    cv.hline(55, 63, 13, seat_top)       # sunlit 3/4 flat driver bench cushion
    cv.hline(55, 63, 14, seat_top)
    cv.set(57, 13, cream[5] if not is_acad else blue[5])
    cv.set(60, 13, cream[5] if not is_acad else blue[5])
    cv.hline(55, 63, 15, seat_side)

    # Driver's box pedestal & forward footboard/dashboard facing right (+x, x=55..69, y=15..21)
    cv.rect(55, 16, 64, 20, body_mid)
    cv.hline(55, 64, 16, yellow[4])      # 0-deg gilded belt trim
    cv.vline(64, 16, 20, yellow[3])
    # Forward coachman's footboard & curved dashboard lip on right (x=65..69, y=14..20)
    cv.vline(68, 14, 19, yellow[4])      # upright brass-trimmed splash dashboard
    cv.vline(69, 14, 18, body_light)
    cv.hline(65, 68, 18, cedar[5])       # sunlit 3/4 footboard floor
    cv.hline(65, 68, 19, body_dark)
    cv.hline(56, 67, 21, kuro[1])

    # Strictly 0-Degree Horizontal Twin Enchanted Hitch / Harness Shafts Extending Right (x=67..77)
    # North (far) harness shaft (y=17..18, x=68..76)
    cv.hline(68, 75, 17, wood[3])
    cv.hline(68, 76, 18, wood[1])
    cv.set(76, 17, yellow[4])            # gilded brass shaft tip
    # Transverse splinter-bar / whiffletree at x=69..70
    cv.vline(69, 17, 21, yellow[4])
    # South (near) 0-degree horizontal harness shaft (y=20..21, x=67..77)
    cv.hline(67, 76, 20, cedar[6] if not is_acad else yellow[4])
    cv.hline(67, 76, 21, wood[2])
    cv.set(77, 20, cream[6])             # gleaming brass front finial
    cv.set(77, 21, yellow[4])

    # 7. High Spoked Carriage Wheels (Rear larger radius=5 at cx=17, cy=23; Front radius=4 at cx=61, cy=24)
    spoke_hi = yellow[5] if not is_acad else yellow[4]
    spoke_lo = cedar[4] if not is_acad else yellow[2]
    _draw_spoked_carriage_wheel(
        cv, 17, 23, 5, R, spoke_light=spoke_hi, spoke_mid=spoke_lo, rim_gold=yellow[3]
    )
    _draw_spoked_carriage_wheel(
        cv, 61, 24, 4, R, spoke_light=spoke_hi, spoke_mid=spoke_lo, rim_gold=yellow[3]
    )

    return cv.im


# ==============================================================================
# 4x PREVIEW SHEET BUILDER & STRICT PALETTE VERIFICATION
# ==============================================================================


def build_preview_1x() -> Image.Image:
    """Build 1x dual-biome showcase sheet (192x96 -> 768x384 at 4x):
    Top band (y=0..47): Prehistoric packed earth & fern trail (prehistoric.json colors)
    Bottom band (y=48..95): Wizarding cobblestone & flagstone street (fable-city.json colors)
    """
    R_ph = _get_ph_ramps()
    R_wz = _get_wz_ramps()

    w, h = 192, 96
    cv = Canvas(w, h)

    # Top Band (y=0..47): Prehistoric packed earth, river pebbles & jungle fern border
    ph_earth = R_ph["earth"]
    ph_soil = R_ph["soil"]
    ph_fol = R_ph["foliage"]
    ph_stone = R_ph["stone"]
    cv.rect(0, 0, w - 1, 5, ph_fol[2])
    for x in range(0, w, 4):
        cv.set(x, 5, ph_fol[4])
        cv.set((x + 2) % w, 4, ph_fol[5])
    for y in range(6, 46):
        base = ph_earth[2] if (y % 5 != 0) else ph_earth[1]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 7) % 11, w, 13):
            cv.set(x, y, ph_soil[2] if (x + y) % 2 == 0 else ph_earth[4])
        if y in (12, 39):
            for x in range(4, w - 4, 17):
                cv.set(x, y, ph_stone[3])
    cv.hline(0, w - 1, 46, ph_soil[1])
    cv.hline(0, w - 1, 47, R_ph["ink"][0])

    # Bottom Band (y=48..95): Wizarding world twilight cobblestone & curb lane
    wz_pave = R_wz["pavement"]
    wz_tarmac = R_wz["tarmac"]
    wz_stone = R_wz["stone"]
    cv.rect(0, 48, w - 1, 53, wz_pave[3])
    for x in range(0, w, 16):
        cv.vline(x, 48, 53, wz_pave[1])
    cv.hline(0, w - 1, 54, wz_pave[5])
    cv.hline(0, w - 1, 55, wz_tarmac[0])
    for y in range(56, 93):
        base = wz_tarmac[2] if (y % 4 != 0) else wz_tarmac[1]
        cv.hline(0, w - 1, y, base)
        off = 4 if ((y // 4) % 2 == 1) else 0
        for x in range(off, w, 8):
            cv.set(x, y, wz_tarmac[3] if y % 4 == 1 else wz_tarmac[0])
        for x in range((y * 5) % 13, w, 19):
            cv.set(x, y, wz_stone[2])
    cv.hline(0, w - 1, 93, wz_pave[4])
    cv.rect(0, 94, w - 1, 95, wz_pave[2])

    sheet = cv.im
    # Composite Prehistoric variants on top trail (64x32 each)
    sheet.alpha_composite(draw_bone_travois("a"), (18, 10))
    sheet.alpha_composite(draw_bone_travois("b"), (108, 10))

    # Composite Wizarding Coach variants on bottom street (80x32 each)
    sheet.alpha_composite(draw_magic_coach("a"), (12, 58))
    sheet.alpha_composite(draw_magic_coach("b"), (100, 58))

    return sheet


def _top_plane_ratio_str(im: Image.Image, top_y0: int, top_y1: int) -> str:
    rows = top_y1 - top_y0 + 1
    pct = (rows / im.height) * 100.0
    return f"{rows}/{im.height}px ({pct:.1f}%)"


def _format_report(label: str, rep: SpriteReport, extra: str = "") -> str:
    ext = f" {extra}" if extra else ""
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"blk={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f}{ext} sha256={rep.pixel_sha256[:16]}... ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    ph_allowed = load_palette(PREHISTORIC_PALETTE_PATH)
    wz_allowed = load_palette(FABLE_PALETTE_PATH)

    ph_a = draw_bone_travois("a")
    ph_b = draw_bone_travois("b")
    wz_a = draw_magic_coach("a")
    wz_b = draw_magic_coach("b")

    assert ph_a.size == (64, 32), f"Expected (64, 32), got {ph_a.size}"
    assert ph_b.size == (64, 32), f"Expected (64, 32), got {ph_b.size}"
    assert wz_a.size == (80, 32), f"Expected (80, 32), got {wz_a.size}"
    assert wz_b.size == (80, 32), f"Expected (80, 32), got {wz_b.size}"

    p_ph_a = pieces_dir / "ph-veh-bone-travois-a.png"
    p_ph_b = pieces_dir / "ph-veh-bone-travois-b.png"
    p_wz_a = pieces_dir / "wz-veh-magic-coach-a.png"
    p_wz_b = pieces_dir / "wz-veh-magic-coach-b.png"
    p_prev = out_dir / "preview_ph_wz_b1_4x.png"

    ph_a.save(p_ph_a)
    ph_b.save(p_ph_b)
    wz_a.save(p_wz_a)
    wz_b.save(p_wz_b)

    preview_1x = build_preview_1x()
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST
    ).save(p_prev)

    checks = [
        ("pieces/ph-veh-bone-travois-a.png", p_ph_a, ph_allowed, "car-side", _top_plane_ratio_str(ph_a, 6, 16)),
        ("pieces/ph-veh-bone-travois-b.png", p_ph_b, ph_allowed, "car-side", _top_plane_ratio_str(ph_b, 9, 17)),
        ("pieces/wz-veh-magic-coach-a.png", p_wz_a, wz_allowed, "truck-side", _top_plane_ratio_str(wz_a, 4, 11)),
        ("pieces/wz-veh-magic-coach-b.png", p_wz_b, wz_allowed, "truck-side", _top_plane_ratio_str(wz_b, 3, 11)),
    ]

    print("=== Wave 3A Prehistoric & Wizarding Vehicles Verification ===")
    for label, path, allowed_rgb, uclass, top_info in checks:
        rep = verify_sprite(
            path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(label, rep, extra=f"top_plane={top_info}"))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification FAILED for {label}: {rep.errors}")

    # Verify 4x preview sheet against union of the two locked palettes + zero pure black + binary alpha
    prev_rep = verify_sprite(p_prev, ph_allowed | wz_allowed, forbid_pure_black=True)
    print(_format_report("preview_ph_wz_b1_4x.png", prev_rep))
    if not prev_rep.ok or prev_rep.palette_violations or prev_rep.alpha_violations or prev_rep.pure_black_pixels:
        raise SystemExit(f"Preview verification FAILED: {prev_rep.errors}")


if __name__ == "__main__":
    main()
