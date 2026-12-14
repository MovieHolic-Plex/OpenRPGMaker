#!/usr/bin/env python3
"""WAVE 3A (`steampunk_city` vehicle remake) — Type C Orthographic 3/4 Steampunk Vehicles (Batch B1).

Generates 2 canonical Victorian Steampunk city vehicle chassis in strict Type C Orthographic 3/4
top-down perspective (facing RIGHT, 100% 0-degree horizontal roof/clerestory/boiler/beltline/sill
edges, >=20% flat top roof plane, vertical right-facing front face, brass/iron spoked wheels on
horizontal axle, dark-indigo `ink[0]` ground contact shadow, ZERO `#000000`):

  1. `pieces/sp-veh-steam-carriage-a.png` (80x32, 5x2 tiles)
     Ornate Victorian horseless steam carriage facing right: flat leather/wood cab roof (y=4..10)
     with brass trim rail, warm glowing brass carriage windows, riveted copper/brass front steam
     boiler hood on right with short brass smokestack & warm lantern headlight, mahogany/crimson
     lower body with gold trim, 2 brass-rimmed spoked wheels on horizontal axle, crisp shadow.
     Callable: `draw_steam_carriage(variant="a")` ("a": mahogany/brass, "b": navy/brass royal coach)

  2. `pieces/sp-veh-steam-tram-a.png` (112x48, 7x3 tiles)
     Victorian steampunk city streetcar tram facing right: flat raised clerestory copper/slate
     roof (y=4..14) with brass steam dome, bell & short vent stack, row of arched warm-lit
     passenger windows along cream upper body, riveted crimson/mahogany lower paneling with
     polished brass pipes & rivets, brass cowcatcher & warm lantern headlamp on right front nose,
     cast-iron wheel bogies underneath, crisp ground shadow.
     Callable: `draw_steam_tram(variant="a")` ("a": crimson/cream & brass, "b": emerald-green/brass)

Verifies ALL 4 variants pass `pv=0, av=0, pure_black=0` against `fable-city.json`.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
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


# =============================================================================
# 1. VICTORIAN HORSELESS STEAM CARRIAGE (80x32, 5x2 tiles)
# =============================================================================


def _draw_carriage_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Grounded dark-indigo contact shadow (y=25..29, x=8..71) using ink[0] (NO #000000)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    cv.hline(12, 68, 25, asphalt[0])
    cv.hline(9, 70, 26, ink[0])
    cv.hline(8, 71, 27, ink[0])
    cv.set(8, 27, ink[1])
    cv.set(71, 27, ink[1])
    cv.hline(10, 69, 28, ink[0])
    cv.set(10, 28, kuro[1])
    cv.set(69, 28, kuro[1])
    cv.hline(14, 66, 29, ink[1])
    cv.set(14, 29, asphalt[0])
    cv.set(66, 29, asphalt[0])


def _draw_brass_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    fender_hi: RGBA,
    fender_mid: RGBA,
) -> None:
    """Crisp 11x11 Victorian brass-rimmed spoked carriage wheel centered at (cx, cy=22)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    yellow = R["yellow"]
    orange = R["orange"]
    wood = R["wood"]
    white = R["white"]

    # Curved horizontal Victorian mudguard fender arch over wheel (y=cy-6..cy-4)
    cv.hline(cx - 4, cx + 4, cy - 6, fender_hi)
    cv.hline(cx - 5, cx + 5, cy - 5, fender_mid)
    cv.set(cx - 6, cy - 4, fender_mid)
    cv.set(cx + 6, cy - 4, fender_mid)

    # Recessed dark-indigo wheel-well void behind spokes
    arch_half = {-4: 5, -3: 5, -2: 5, -1: 5, 0: 5, 1: 4}
    for dy, hw in arch_half.items():
        cv.hline(cx - hw, cx + hw, cy + dy, ink[0])

    # 11x11 outer iron-shod tread ring (spans cy-5..cy+5 = 17..27)
    outer_ring = {
        -5: (-2, 2),
        -4: (-3, 3),
        -3: (-4, 4),
        -2: (-5, 5),
        -1: (-5, 5),
        0: (-5, 5),
        1: (-5, 5),
        2: (-5, 5),
        3: (-4, 4),
        4: (-3, 3),
        5: (-2, 2),
    }
    # Fill interior of wheel void cleanly with ink[0] so spokes read sharply
    for dy, (x0, x1) in outer_ring.items():
        for dx in range(x0, x1 + 1):
            is_outer = (
                dx in (x0, x1)
                or abs(dy) == 5
                or (abs(dy) == 4 and abs(dx) == 3)
                or (abs(dy) == 3 and abs(dx) == 4)
            )
            if is_outer:
                if dy <= -2 and dx <= 1:
                    c = asphalt[2]  # NW lit iron tire rim
                elif dy >= 3 or dx >= 4:
                    c = ink[0]
                else:
                    c = kuro[1]
            else:
                c = ink[0]
            cv.set(cx + dx, cy + dy, c)

    # Inner polished brass felloe ring (radius ~3.5px)
    brass_ring_pts = [
        (-1, -4, yellow[5]), (0, -4, yellow[5]), (1, -4, yellow[4]),
        (-2, -3, yellow[5]), (2, -3, yellow[4]),
        (-3, -2, yellow[5]), (3, -2, orange[4]),
        (-4, -1, yellow[4]), (4, -1, orange[3]),
        (-4, 0, yellow[4]),  (4, 0, orange[3]),
        (-4, 1, yellow[3]),  (4, 1, orange[2]),
        (-3, 2, yellow[3]),  (3, 2, orange[2]),
        (-2, 3, orange[3]),  (2, 3, yellow[2]),
        (-1, 4, orange[3]),  (0, 4, yellow[2]), (1, 4, yellow[2]),
    ]
    for dx, dy, c in brass_ring_pts:
        cv.set(cx + dx, cy + dy, c)

    # 8 wooden/brass spokes radiating from central hub (cross + diagonal spokes)
    spoke_pts = [
        # Vertical & horizontal cross spokes (bright polished brass/oak)
        (0, -3, yellow[4]), (0, -2, yellow[5]), (0, -1, yellow[4]),
        (0, 1, orange[3]),  (0, 2, yellow[3]),  (0, 3, wood[4]),
        (-3, 0, yellow[4]), (-2, 0, yellow[5]), (-1, 0, yellow[4]),
        (1, 0, yellow[4]),  (2, 0, orange[4]), (3, 0, orange[3]),
        # 4 diagonal spokes
        (-2, -2, wood[6]), (-1, -1, yellow[3]),
        (2, -2, wood[5]),  (1, -1, orange[3]),
        (-2, 2, wood[5]),  (-1, 1, wood[4]),
        (2, 2, wood[4]),   (1, 1, wood[3]),
    ]
    for dx, dy, c in spoke_pts:
        cv.set(cx + dx, cy + dy, c)

    # Gleaming central brass hubcap
    cv.set(cx, cy, white[6])
    cv.set(cx - 1, cy, yellow[5])
    cv.set(cx, cy - 1, yellow[5])
    cv.set(cx + 1, cy, orange[4])
    cv.set(cx, cy + 1, orange[3])


def draw_steam_carriage(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2) Victorian Horseless Steam Carriage in Type C Ortho 3/4 facing right.

    Variants:
      - 'a': Polished mahogany/crimson & brass Victorian horseless steam carriage
             with glowing copper boiler, short brass smokestack & warm brass lantern.
      - 'b': Royal navy-blue & polished brass steam coach with blued-steel/brass
             steam boiler, gold royal crest & warm brass lantern.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported steam_carriage variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    wood = R["wood"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    rooftile = R["rooftile"]
    brick = R["brick"]
    maple = R["maple"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    navy = R["navy"]
    blue = R["blue"]
    ibushi = R["ibushi"]

    # 1. Dark-indigo grounded contact shadow (y=25..29)
    _draw_carriage_shadow(cv, R)

    # 2. Ornate Brass North Roof Gallery Rail (y=3, x=17..45) + Flat Cab Roof (y=4..10, x=15..47)
    # Fine Victorian brass luggage gallery rail along north edge of roof
    cv.hline(17, 45, 3, yellow[4])
    for post_x in range(18, 45, 4):
        cv.set(post_x, 3, yellow[5])
    cv.set(17, 3, orange[3])
    cv.set(45, 3, orange[3])

    # Flat Leather / Oiled-Wood Cab Roof Plane (y=4..10 -> 7px = 35% of body height!)
    if variant == "a":
        roof_out = darkwood[1]
        roof_hi = cedar[4]
        roof_main = wood[4]
        roof_mid = wood[3]
        roof_seam = darkwood[3]
    else:
        roof_out = navy[1]
        roof_hi = ibushi[4]
        roof_main = navy[3]
        roof_mid = navy[2]
        roof_seam = navy[1]

    # Strictly 0-degree horizontal north roof edge (y=4)
    cv.hline(16, 46, 4, roof_out)
    for rx in range(18, 45, 4):
        cv.set(rx, 4, yellow[3])  # brass rail stanchion feet along y=4

    cv.hline(15, 47, 5, roof_hi)
    cv.set(15, 5, roof_out)
    cv.set(47, 5, roof_out)

    cv.hline(15, 47, 6, roof_main)
    cv.hline(16, 46, 7, roof_seam)  # longitudinal plank/leather seam
    cv.hline(15, 47, 8, roof_main)
    cv.hline(15, 47, 9, roof_mid)

    # Transverse roof rib seams + brass corner brackets on flat roof
    for seam_x in (22, 31, 40):
        cv.vline(seam_x, 5, 9, roof_seam)
        cv.set(seam_x + 1, 5, roof_hi)
    for bx, by in [(16, 5), (46, 5), (16, 9), (46, 9)]:
        cv.set(bx, by, yellow[4])

    # Small brass rooftop cabin ventilator dome (x=27..30, y=6..8)
    cv.rect(27, 6, 30, 8, orange[3])
    cv.hline(27, 29, 6, yellow[5])
    cv.set(28, 7, yellow[4])
    cv.hline(28, 31, 9, roof_out)  # 1px SE roof shadow

    # Strictly 0-degree horizontal south polished brass roof drip molding (y=10)
    cv.hline(15, 48, 10, yellow[5])
    cv.set(15, 10, orange[3])
    cv.set(48, 10, yellow[4])

    # 3. Rear Coal & Copper Water Tender Trunk (x=7..14, y=11..21)
    # Strictly horizontal 3/4 top lid of rear tender (y=11..14, x=8..14)
    cv.hline(9, 14, 11, darkwood[1] if variant == "a" else navy[1])
    cv.hline(8, 14, 12, orange[4] if variant == "a" else steel[5])  # copper/steel water tank lid
    cv.hline(8, 14, 13, rooftile[4] if variant == "a" else steel[4])
    cv.set(10, 12, yellow[5])  # brass water filler cap on tender top
    cv.set(11, 12, orange[3])
    cv.hline(8, 14, 14, yellow[4])  # horizontal brass tender rim

    # Tender lower body & vertical rear face (x=7..14, y=15..21)
    tender_dark = wood[1] if variant == "a" else navy[0]
    tender_mid = wood[3] if variant == "a" else navy[2]
    tender_hi = cedar[3] if variant == "a" else blue[3]
    cv.rect(8, 15, 14, 21, tender_mid)
    cv.hline(8, 14, 15, tender_hi)
    cv.vline(8, 15, 21, tender_dark)
    cv.hline(8, 14, 21, ink[0])
    # Rivets & vertical copper feed pipe on tender
    cv.set(10, 16, yellow[4])
    cv.set(13, 16, yellow[4])
    cv.vline(12, 17, 20, orange[4])  # copper water feed tube
    # Glowing ruby rear tail-lantern on left rear corner (x=7..8, y=16..18)
    cv.set(7, 16, yellow[4])
    cv.set(7, 17, red[5])
    cv.set(8, 17, orange[5])
    cv.set(7, 18, orange[3])

    # 4. Cab Upper Structure, Glowing Brass Carriage Windows & Steep Front Windscreen (y=11..15)
    cab_frame = maple[2] if variant == "a" else navy[2]
    cab_frame_hi = brick[4] if variant == "a" else blue[3]
    cab_outline = darkwood[1] if variant == "a" else navy[0]

    cv.rect(15, 11, 47, 15, cab_frame)
    cv.vline(15, 11, 15, cab_outline)
    cv.vline(16, 11, 14, cab_frame_hi)
    cv.vline(29, 11, 14, yellow[4])  # central brass B-pillar trim
    cv.vline(30, 11, 14, cab_frame)
    cv.vline(45, 11, 14, yellow[4])  # forward brass A-pillar post

    # Helper for warm glowing Victorian brass-framed carriage window
    def paint_carriage_window(wx0: int, wx1: int, *, has_curtain: bool) -> None:
        # Brass window bezel top & bottom
        cv.hline(wx0, wx1, 11, orange[3])
        for wy in range(12, 15):
            for wx in range(wx0, wx1 + 1):
                # Warm gas-lamp interior glow gradient
                if wy == 12:
                    c = cream[6] if (wx - wx0) in (2, 3, 4) else yellow[4]
                elif wy == 13:
                    c = yellow[5] if (wx - wx0) in (3, 4) else orange[4]
                else:
                    c = orange[3]
                cv.set(wx, wy, c)
        # Exterior pale sky reflection pinpoint at top-left
        cv.set(wx0 + 1, 12, white[6])
        cv.set(wx0 + 2, 12, glass[6])
        # Rich crimson/gold velvet drape at window edges
        if has_curtain:
            drape = red[3] if variant == "a" else yellow[3]
            cv.vline(wx0, 12, 14, drape)
            cv.vline(wx1, 12, 14, drape)
            cv.set(wx0, 13, yellow[4])

    # Rear quarter passenger window (x=18..27) & Carriage door window (x=32..43)
    paint_carriage_window(18, 27, has_curtain=True)
    paint_carriage_window(32, 43, has_curtain=False)
    # Central vertical brass mullion inside door glass
    cv.vline(38, 12, 14, orange[3])

    # Steep Right-Facing Front 3/4 Driver Windscreen (x=47..50, y=6..14)
    ws_pts = [(47, 6), (48, 7), (49, 8), (50, 10)]
    for wx, wy in ws_pts:
        cv.set(wx, wy, orange[3])
    for wx in range(47, 51):
        y_top = 7 + max(0, wx - 47)
        if y_top <= 14:
            cv.vline(wx, y_top, 14, glass[2])
    # Crisp sky reflection + warm brass binnacle glow at base of windscreen
    cv.set(48, 9, glass[6])
    cv.set(49, 10, glass[5])
    cv.set(49, 11, glass[4])
    cv.set(48, 13, yellow[5])
    cv.set(49, 14, orange[4])

    # Strictly 0-degree horizontal polished brass waist beltline (y=15, x=15..50)
    cv.hline(15, 50, 15, yellow[5])
    cv.set(15, 15, orange[3])

    # 5. Lower Coachwork Body (y=16..22, x=15..50) — Mahogany/Crimson ('a') vs Royal Navy ('b')
    if variant == "a":
        body_hi = red[3]
        body_mid = maple[3]
        body_deep = maple[2]
        body_low = wood[2]
        body_sill = darkwood[1]
        fender_hi, fender_mid = orange[4], maple[2]
    else:
        body_hi = blue[3]
        body_mid = navy[3]
        body_deep = navy[2]
        body_low = navy[1]
        body_sill = navy[0]
        fender_hi, fender_mid = yellow[4], navy[2]

    cv.hline(15, 50, 16, body_hi)
    cv.hline(15, 50, 17, body_mid)
    cv.hline(15, 50, 18, body_mid)
    cv.hline(15, 50, 19, body_deep)
    cv.hline(15, 50, 20, yellow[4])   # gleaming 0-degree horizontal gold filigree lower pinstripe
    cv.hline(15, 50, 21, body_low)
    cv.hline(15, 50, 22, body_sill)   # strictly 0-degree horizontal coach bottom sill

    # Vertical carriage door shutlines (x=31 and x=44) + brass T-handle + royal gilded crest
    cv.vline(31, 16, 21, darkwood[1] if variant == "a" else navy[0])
    cv.vline(44, 16, 21, darkwood[1] if variant == "a" else navy[0])
    cv.hline(33, 34, 17, yellow[5])   # brass door latch handle
    # Gilded Victorian carriage crest medallion centered on door (x=37..39, y=18..19)
    cv.set(38, 17, yellow[4])
    cv.set(37, 18, yellow[5])
    cv.set(38, 18, white[6])
    cv.set(39, 18, yellow[5])
    cv.set(38, 19, orange[4])

    # Brass carriage boarding foot-step stirrup below door (x=36..39, y=23..24)
    cv.vline(36, 22, 24, orange[3])
    cv.vline(39, 22, 24, orange[3])
    cv.hline(36, 39, 24, yellow[4])

    # Exterior Carriage Side Brass Cowl Lamp at A-pillar (x=46..48, y=12..14)
    cv.set(47, 12, yellow[4])
    cv.set(47, 13, white[6])
    cv.set(48, 13, yellow[5])
    cv.set(47, 14, orange[3])

    # 6. Riveted Copper/Brass Front Steam Boiler Hood on Right (x=50..70, y=10..22)
    # Strictly 0-degree horizontal boiler top plane (y=10..14, x=50..69)
    if variant == "a":
        # Glowing burnished copper & polished brass boiler
        b_out = brick[1]
        b_hi = orange[5]
        b_top = rooftile[5]
        b_mid = rooftile[3]
        b_low = brick[3]
        b_deep = brick[1]
    else:
        # Blued-steel & gleaming brass royal steam boiler
        b_out = steel[1]
        b_hi = steel[6]
        b_top = steel[5]
        b_mid = R["kawara"][4]
        b_low = steel[3]
        b_deep = steel[1]

    cv.hline(51, 68, 10, b_out)       # 0-degree horizontal north boiler silhouette
    cv.hline(51, 69, 11, b_hi)        # sunlit NW boiler crown highlight
    cv.hline(51, 69, 12, b_top)
    cv.hline(51, 69, 13, b_mid)
    cv.hline(51, 69, 14, yellow[4])   # 0-degree horizontal brass boiler side-trim strap

    # Boiler cylindrical side & glowing firebox grille (y=15..22, x=50..69)
    cv.hline(50, 69, 15, b_mid)
    cv.hline(50, 69, 16, b_low)
    cv.hline(50, 69, 17, b_low)
    cv.hline(50, 69, 18, b_deep)
    cv.hline(50, 69, 19, b_deep)
    cv.hline(50, 69, 20, b_deep)
    cv.hline(50, 70, 21, steel[2])
    cv.hline(50, 70, 22, ink[0])      # 0-degree horizontal front chassis frame rail

    # Vertical polished brass boiler tension bands + copper rivet pinpoints (x=54, 60, 66)
    for band_x in (54, 60, 66):
        cv.vline(band_x, 11, 16, yellow[4])
        cv.set(band_x, 11, yellow[5])
        cv.set(band_x, 14, yellow[5])
    for riv_x in (52, 56, 58, 62, 64, 68):
        cv.set(riv_x, 12, b_hi)

    # Glowing amber/crimson coal firebox grate porthole ahead of cab (x=50..53, y=16..18)
    cv.rect(50, 16, 53, 18, red[3])
    cv.set(51, 16, yellow[5])
    cv.set(52, 16, orange[5])
    cv.set(51, 17, orange[5])
    cv.set(52, 17, red[5])

    # Horizontal polished brass steam delivery pipe & piston cylinder chest (x=48..55, y=19..21)
    cv.hline(48, 56, 19, yellow[5])
    cv.hline(48, 53, 20, orange[4])
    cv.hline(48, 53, 21, orange[3])

    # Miniature Brass Steam Whistle on boiler top (x=55..56, y=7..10)
    cv.set(55, 7, yellow[5])
    cv.set(55, 8, yellow[4])
    cv.set(55, 9, orange[4])
    cv.set(56, 9, yellow[3])

    # Short Brass Smokestack rising vertically from front boiler hood (x=61..64, y=3..11)
    # Subtle pale wisps of white steam drifting leftward (x=57..60, y=2..3)
    cv.set(59, 2, white[6])
    cv.set(60, 2, cw[5])
    cv.set(57, 3, cw[4])
    cv.set(58, 3, white[5])
    # Flared brass stack crown (y=3..4)
    cv.hline(60, 65, 3, yellow[5])
    cv.set(60, 3, yellow[4])
    cv.set(65, 3, orange[4])
    cv.hline(61, 64, 4, orange[4])
    cv.set(62, 3, ink[0])             # dark flue opening inside crown
    cv.set(63, 3, ink[0])
    # Vertical copper/brass smokestack barrel (y=5..10)
    for sy in range(5, 11):
        cv.set(61, sy, yellow[5] if sy <= 7 else yellow[4])
        cv.set(62, sy, orange[4])
        cv.set(63, sy, rooftile[4] if variant == "a" else orange[3])
        cv.set(64, sy, brick[2] if variant == "a" else yellow[2])
    # Flanged brass base collar on boiler hood (y=10..11)
    cv.hline(60, 65, 10, yellow[4])
    cv.hline(60, 65, 11, orange[3])

    # Vertical Right-Facing Front Smokebox Door & Warm Brass Lantern Headlight (x=68..73)
    # Riveted circular brass/iron front boiler smokebox face (x=68..70, y=12..20)
    cv.vline(69, 12, 20, orange[3])
    cv.vline(70, 12, 20, brick[2] if variant == "a" else steel[2])
    cv.set(70, 15, yellow[5])         # central smokebox locking star wheel
    cv.set(69, 15, white[6])
    cv.set(70, 16, orange[4])

    # Warm Glowing Brass Lantern Headlight mounted on front-right nose (x=70..73, y=12..17)
    cv.hline(71, 72, 12, yellow[5])   # lantern pagoda chimney cap
    cv.hline(70, 73, 13, orange[4])   # upper brass lantern rim
    cv.set(70, 14, yellow[4])
    cv.set(71, 14, white[6])          # brilliant warm lantern flame core
    cv.set(72, 14, yellow[5])
    cv.set(73, 14, glass[6])          # glass lens front highlight
    cv.set(70, 15, orange[4])
    cv.set(71, 15, yellow[5])
    cv.set(72, 15, orange[5])
    cv.set(73, 15, yellow[5])
    cv.hline(70, 73, 16, orange[3])   # lower brass lantern cup
    cv.set(71, 17, yellow[3])         # brass swan-neck lantern bracket
    cv.vline(71, 18, 19, steel[2])    # forged iron front chassis gooseneck strut

    # Front brass buffer bar at bottom right (x=70..72, y=20..22)
    cv.rect(70, 20, 72, 21, yellow[4])
    cv.set(72, 20, yellow[5])
    cv.hline(70, 72, 22, orange[2])

    # 7. Two Brass-Rimmed Spoked Wheels on Strictly Horizontal Axle (cx=22 & cx=60, cy=22)
    _draw_brass_spoked_wheel(cv, 22, 22, R, fender_hi=fender_hi, fender_mid=fender_mid)
    _draw_brass_spoked_wheel(cv, 60, 22, R, fender_hi=fender_hi, fender_mid=fender_mid)

    return cv.im


# =============================================================================
# 2. VICTORIAN STEAMPUNK CITY STREETCAR TRAM (112x48, 7x3 tiles)
# =============================================================================


def _draw_tram_bogie(
    cv: Canvas,
    x_left_wheel: int,
    x_right_wheel: int,
    cy: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Draw a Victorian cast-iron 2-axle tram wheel bogie with brass springs & coupling rod (cy=40)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    yellow = R["yellow"]
    orange = R["orange"]
    white = R["white"]

    # Dark underframe shadow recess behind bogie (y=38..42)
    cv.rect(x_left_wheel - 4, cy - 2, x_right_wheel + 4, cy + 2, ink[0])

    # Cast-iron bogie equalizer sideframe beam & central brass coil suspension spring (behind/between wheels)
    mid_x = (x_left_wheel + x_right_wheel) // 2
    cv.hline(x_left_wheel - 3, x_right_wheel + 3, cy - 1, steel[3])
    cv.hline(x_left_wheel + 3, x_right_wheel - 3, cy, steel[2])

    # Two 7x7 flanged cast-iron & brass spoked tram wheels (spans cy-3..cy+3 = 37..43)
    wheel_half = {-3: 2, -2: 3, -1: 3, 0: 3, 1: 3, 2: 3, 3: 2}
    for wx in (x_left_wheel, x_right_wheel):
        for dy, hw in wheel_half.items():
            for dx in range(-hw, hw + 1):
                is_rim = abs(dx) == hw or abs(dy) == 3
                if is_rim:
                    if dy <= -1 and dx <= 1:
                        c = steel[5]  # NW-lit flanged steel wheel tread sheen
                    elif dy == 3:
                        c = ink[0]
                    else:
                        c = steel[2]
                else:
                    # Inner brass spoked web inside dark void
                    if (dx == 0 and abs(dy) <= 2) or (dy == 0 and abs(dx) <= 2):
                        c = yellow[4] if (dx + dy) <= 0 else orange[3]
                    else:
                        c = ink[0]
                cv.set(wx + dx, cy + dy, c)
        # Bright brass axle journal cap at wheel center
        cv.set(wx, cy, white[6])
        cv.set(wx - 1, cy, yellow[5])
        cv.set(wx + 1, cy, orange[4])

    # Horizontal brass coupling / brake rod linking the two axle hubs + central brass coil spring
    cv.hline(x_left_wheel + 2, x_right_wheel - 2, cy + 1, yellow[4])
    cv.rect(mid_x - 1, cy - 2, mid_x + 1, cy + 1, orange[3])
    cv.hline(mid_x - 1, mid_x + 1, cy - 2, yellow[5])
    cv.hline(mid_x - 1, mid_x + 1, cy, yellow[5])


def draw_steam_tram(variant: str = "a") -> Image.Image:
    """Draw 112x48 (7x3) Victorian Steampunk Streetcar Tram in Type C Ortho 3/4 facing right.

    Variants:
      - 'a': Crimson/mahogany, warm cream & polished brass Victorian streetcar tram
             with copper/slate raised clerestory roof, brass steam dome, bell, short
             vent stack, arched warm-lit passenger windows, brass pipes, cowcatcher
             & warm front lantern headlamp.
      - 'b': Emerald-green, warm cream & polished brass Victorian city tram with
             verdigris-slate/brass clerestory roof, brass steam dome, bell, short
             vent stack, arched warm-lit windows, brass pipes & cowcatcher.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported steam_tram variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(112, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    kawara = R["kawara"]
    ibushi = R["ibushi"]
    tile = R["tile"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    kinari = R["kinari"]
    glass = R["glass"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    rooftile = R["rooftile"]
    brick = R["brick"]
    maple = R["maple"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    teal = R["teal"]
    cha = R["cha"]

    # 1. Grounded Dark-Indigo Contact Shadow (y=41..45, x=6..109, ZERO #000000)
    cv.hline(9, 106, 41, asphalt[0])
    cv.hline(7, 108, 42, ink[0])
    cv.hline(6, 109, 43, ink[0])
    cv.hline(7, 108, 44, ink[0])
    cv.set(7, 44, ink[1])
    cv.set(108, 44, ink[1])
    cv.hline(11, 104, 45, asphalt[1])

    # 2. Clearly Visible Flat 3/4 Lower Canopy Roof + Raised Clerestory Roof (y=4..16 -> 13px = 35%!)
    # 2A. Lower Perimeter Canopy Roof Deck (front/rear motorman bonnets + north/south eaves, y=7..16, x=7..104)
    if variant == "a":
        canopy_out = ibushi[1]
        canopy_hi = ibushi[5]
        canopy_main = ibushi[3]
        canopy_mid = ibushi[2]
        cler_out = darkwood[2]
        cler_hi = orange[4]       # burnished copper clerestory top highlight
        cler_main = rooftile[4]   # warm weathered copper sheet
        cler_mid = brick[4]
        cler_rib = yellow[4]
    else:
        canopy_out = tile[1]
        canopy_hi = kawara[5]
        canopy_main = tile[3]
        canopy_mid = tile[2]
        cler_out = teal[0]
        cler_hi = teal[4]         # verdigris-copper & slate clerestory top highlight
        cler_main = teal[3]
        cler_mid = kawara[4]
        cler_rib = yellow[4]

    canopy_spans: dict[int, tuple[int, int]] = {
        7: (10, 101),
        8: (9, 102),
        9: (8, 103),
        10: (8, 103),
        11: (7, 104),
        12: (7, 104),
        13: (7, 104),
        14: (7, 104),
        15: (7, 104),
    }
    for y, (x0, x1) in canopy_spans.items():
        if y == 7:
            cv.hline(x0, x1, y, canopy_out)
        elif y == 8:
            cv.hline(x0, x1, y, canopy_hi)
        elif y in (9, 10, 11, 12, 13):
            cv.hline(x0, x1, y, canopy_main)
        elif y == 14:
            cv.hline(x0, x1, y, canopy_hi)   # sunlit south lower roof deck bevel
        elif y == 15:
            cv.hline(x0, x1, y, canopy_mid)
        cv.set(x0, y, canopy_out)
        cv.set(x1, y, canopy_out)

    # Transverse standing-seam ribs across front/rear canopy bonnets & lower roof eave
    for rx_seam in (13, 24, 36, 48, 60, 72, 84, 96):
        cv.vline(rx_seam, 8, 14, canopy_mid)

    # Strictly 0-degree horizontal polished brass roof rain-gutter molding (y=16, x=7..104)
    cv.hline(7, 104, 16, yellow[5])
    cv.set(7, 16, orange[3])
    cv.set(104, 16, orange[3])

    # 2B. Flat Raised Clerestory Monitor Roof (y=4..12, x=17..93 — strictly 0-degree horizontal!)
    cv.hline(18, 92, 4, cler_out)       # 0-degree horizontal north clerestory edge
    cv.hline(17, 93, 5, cler_hi)        # sunlit NW copper/verdigris clerestory crown
    cv.set(17, 5, cler_out)
    cv.set(93, 5, cler_out)
    cv.hline(17, 93, 6, cler_main)
    cv.hline(17, 93, 7, cler_mid)
    cv.hline(17, 93, 8, cler_main)
    cv.hline(17, 93, 9, cler_hi)        # south clerestory roof eave highlight
    cv.hline(17, 93, 10, orange[3])     # brass clerestory sub-eave trim

    # Transverse riveted brass standing seams across flat clerestory top plane
    for cx_rib in range(23, 90, 9):
        cv.vline(cx_rib, 5, 9, cler_rib)
        cv.set(cx_rib + 1, 6, cler_mid)

    # Clerestory vertical south transom wall with glowing stained-glass ventilator lights (y=11..12, x=17..93)
    cv.rect(17, 11, 93, 12, darkwood[2] if variant == "a" else green[0])
    for tx in range(19, 90, 5):
        # Alternating warm amber & ruby/emerald Victorian stained-glass clerestory lights
        c_top = yellow[5] if ((tx // 5) % 2 == 0) else (red[4] if variant == "a" else teal[5])
        c_bot = orange[4] if ((tx // 5) % 2 == 0) else (orange[4] if variant == "a" else green[4])
        cv.hline(tx, tx + 2, 11, c_top)
        cv.hline(tx, tx + 2, 12, c_bot)
        cv.set(tx + 3, 11, yellow[4])   # brass transom mullion
        cv.set(tx + 3, 12, orange[3])
    # 1px cast shadow of raised clerestory onto south lower roof deck (y=13)
    cv.hline(18, 94, 13, canopy_out)

    # 2C. Steampunk Rooftop Fittings: Brass Steam Dome, Copper Condenser Coils, Short Stack & Signal Bell
    # (i) Copper rooftop steam condenser pipe rack at rear-mid clerestory (x=23..39, y=6..8)
    cv.hline(23, 47, 7, orange[4])
    cv.hline(23, 47, 8, yellow[4])
    for clamp_x in (25, 31, 37, 43):
        cv.vline(clamp_x, 6, 8, steel[4])

    # (ii) Sculpted Polished Brass Steam Dome centered on clerestory (x=48..57, y=2..9)
    cv.hline(51, 54, 2, orange[3])
    cv.hline(50, 55, 3, yellow[5])
    cv.set(51, 3, white[6])             # gleaming specular highlight on brass dome crown
    cv.set(52, 3, white[6])
    cv.hline(49, 56, 4, yellow[5])
    cv.set(49, 4, yellow[4])
    cv.set(56, 4, orange[4])
    cv.hline(49, 56, 5, yellow[4])
    cv.set(51, 5, yellow[5])
    cv.set(55, 5, orange[3])
    cv.hline(49, 56, 6, orange[4])
    cv.hline(49, 56, 7, orange[3])
    cv.hline(48, 57, 8, yellow[4])      # bolted brass base flange
    cv.hline(48, 57, 9, darkwood[1])    # dome shadow ring
    for rx_bolt in (49, 51, 54, 56):
        cv.set(rx_bolt, 8, yellow[5])

    # Forward horizontal copper steam header pipe from dome to smokestack (x=57..77, y=7)
    cv.hline(57, 77, 7, orange[4])
    cv.hline(57, 77, 8, rooftile[3])

    # (iii) Short Brass/Copper Vent Smokestack toward front of clerestory (x=78..83, y=1..9)
    # Gentle white steam wisps trailing left (x=72..77, y=1..2)
    cv.set(75, 1, white[6])
    cv.set(76, 1, cw[5])
    cv.set(72, 2, cw[4])
    cv.set(73, 2, white[5])
    cv.set(74, 2, cw[5])
    # Flared brass crown ring (y=1..2)
    cv.hline(77, 84, 1, yellow[5])
    cv.set(77, 1, yellow[4])
    cv.set(84, 1, orange[4])
    cv.set(80, 1, ink[0])               # flue bore opening
    cv.set(81, 1, ink[0])
    cv.hline(78, 83, 2, orange[4])
    # Riveted copper/brass stack shaft (y=3..8)
    for sy in range(3, 9):
        cv.set(78, sy, yellow[5] if sy <= 5 else yellow[4])
        cv.set(79, sy, yellow[4])
        cv.set(80, sy, orange[4])
        cv.set(81, sy, rooftile[4])
        cv.set(82, sy, brick[3])
        cv.set(83, sy, darkwood[2])
    cv.hline(77, 84, 8, yellow[4])      # stack base collar
    cv.hline(77, 84, 9, orange[3])

    # (iv) Motorman's Brass Signal Bell on front canopy roof (x=96..99, y=5..8)
    cv.set(97, 5, yellow[5])
    cv.set(98, 5, yellow[4])
    cv.hline(96, 99, 6, yellow[5])
    cv.set(96, 6, white[6])
    cv.hline(96, 99, 7, orange[4])
    cv.set(95, 7, steel[3])             # bell yoke bracket
    cv.set(100, 7, steel[2])
    cv.hline(96, 99, 8, canopy_out)

    # 3. Warm Cream Upper Body, Destination Fascia & 7 Arched Warm-Lit Passenger Windows (y=17..26)
    frieze_bg = maple[1] if variant == "a" else green[0]
    pillar_out = maple[0] if variant == "a" else green[0]

    # Strictly 0-degree horizontal upper frieze & gilded destination signboard (y=17..18)
    cv.hline(7, 104, 17, cream[6])
    cv.hline(7, 104, 18, cream[4])
    cv.set(7, 17, pillar_out)
    cv.set(104, 17, pillar_out)
    cv.set(7, 18, pillar_out)
    cv.set(104, 18, pillar_out)

    # Ornate brass-framed Victorian destination board centered along frieze (x=28..81, y=17..18)
    cv.rect(28, 17, 81, 18, frieze_bg)
    cv.vline(28, 17, 18, yellow[4])
    cv.vline(81, 17, 18, yellow[4])
    for lx in range(31, 79, 3):
        cv.set(lx, 17, yellow[5] if (lx % 6 == 1) else cream[5])
        cv.set(lx + 1, 18, orange[4])

    # Warm cream window-gallery wall base (y=19..26, x=7..104)
    for wy in range(19, 27):
        c_wall = cream[6] if wy <= 20 else (cream[5] if wy <= 24 else kinari[4])
        cv.hline(7, 104, wy, c_wall)
        cv.set(7, wy, pillar_out)

    # Helper to paint an arched Victorian warm-lit passenger window (y=19..26)
    def paint_arched_window(wx0: int, wx1: int) -> None:
        # Carved dark-mahogany/emerald & brass arch spandrels in top corners (y=19..20)
        spandrel_c = maple[2] if variant == "a" else green[2]
        for wy in range(19, 27):
            for wx in range(wx0, wx1 + 1):
                is_corner = (wy == 19 and wx in (wx0, wx0 + 1, wx1 - 1, wx1)) or (
                    wy == 20 and wx in (wx0, wx1)
                )
                if is_corner:
                    c = yellow[4] if (wy == 19 and wx in (wx0 + 1, wx1 - 1)) else spandrel_c
                elif wy == 19:
                    c = orange[3]  # top arch brass keystone molding
                elif wy == 20:
                    # Upper stained transom glass band
                    c = yellow[5] if ((wx - wx0) % 2 == 0) else orange[4]
                elif wy == 21:
                    c = wood[2]    # horizontal wooden transom bar
                else:
                    # Warm gas-lit passenger saloon interior + subtle seat/passenger silhouette
                    if wy >= 25 and ((wx - wx0) in (2, 3, 5, 6)):
                        c = cha[3] if variant == "a" else wood[3]
                    elif wy in (22, 23) and ((wx - wx0) in (3, 4)):
                        c = cream[6]  # glowing interior gas chandelier core
                    elif wy <= 23:
                        c = yellow[5]
                    else:
                        c = orange[4]
                cv.set(wx, wy, c)
        # Crisp diagonal pale-cyan exterior glass reflection glint
        cv.set(wx0 + 1, 22, white[6])
        cv.set(wx0 + 2, 22, glass[6])
        cv.set(wx0 + 1, 23, glass[5])

    # 7 Rhythmic Arched Passenger Windows across the cream saloon gallery
    window_bays = [
        (18, 25),
        (28, 35),
        (38, 45),
        (48, 55),
        (58, 65),
        (68, 75),
        (78, 85),
    ]
    for bx0, bx1 in window_bays:
        paint_arched_window(bx0, bx1)
        # Fluted cream & brass colonnette pilaster between windows
        cv.vline(bx0 - 1, 20, 26, cream[3])
        cv.set(bx0 - 1, 19, yellow[4])

    # Narrow brass-framed steam-gauge alcove window ahead of front vestibule (x=88..91, y=20..26)
    cv.rect(88, 20, 91, 26, kuro[1])
    cv.hline(88, 91, 20, yellow[4])
    cv.rect(89, 21, 90, 23, cream[5])   # illuminated pressure dial face
    cv.set(89, 22, red[4])              # gauge needle
    cv.hline(89, 90, 25, orange[4])     # vertical copper sight-glass

    # 4. Strictly 0-Degree Horizontal Brass Waist Beltline + Riveted Lower Paneling (y=27..38)
    cv.hline(7, 105, 27, yellow[5])
    cv.hline(7, 105, 28, orange[3])
    cv.set(7, 27, orange[3])

    if variant == "a":
        p_hi = red[4]
        p_upper = red[3]
        p_mid = maple[3]
        p_deep = maple[2]
        p_border = maple[1]
        p_sill = darkwood[1]
    else:
        p_hi = green[4]
        p_upper = green[3]
        p_mid = teal[2]
        p_deep = green[2]
        p_border = green[1]
        p_sill = green[0]

    cv.hline(7, 105, 29, p_hi)
    cv.hline(7, 105, 30, p_upper)
    cv.hline(7, 105, 31, p_mid)
    cv.hline(7, 105, 32, p_mid)
    cv.hline(7, 105, 33, p_deep)
    cv.hline(7, 105, 34, p_deep)
    cv.hline(7, 105, 35, p_border)
    # Twin Horizontal Polished Copper & Brass Exterior Steam Pipes along lower body (y=36..37)!
    cv.hline(16, 100, 36, orange[4])    # upper burnished copper steam pipe
    cv.hline(16, 100, 37, yellow[4])    # lower polished brass return pipe
    cv.hline(7, 15, 36, p_deep)
    cv.hline(7, 15, 37, p_border)
    cv.hline(101, 105, 36, p_deep)
    cv.hline(101, 105, 37, p_border)
    # Strictly 0-degree horizontal heavy solebar sill (y=38)
    cv.hline(7, 105, 38, p_sill)

    # Recessed Victorian Wainscot Panel Dividers + Brass Corner Rivets + Pipe Clamps (x=17..92)
    for px_div in range(17, 93, 10):
        cv.vline(px_div, 29, 35, p_border)
        cv.set(px_div + 2, 30, yellow[4])   # upper-left brass rivet
        cv.set(px_div + 8, 30, yellow[4])   # upper-right brass rivet
        cv.set(px_div + 2, 34, orange[3])   # lower-left brass rivet
        cv.set(px_div + 8, 34, orange[3])   # lower-right brass rivet
        # Vertical steel/brass pipe strap clamp across the twin steam pipes
        cv.vline(px_div, 36, 37, steel[4])
        cv.set(px_div + 1, 36, orange[5])
        cv.set(px_div + 1, 37, yellow[5])

    # Ornate Gilded Victorian Municipal Tramway Crest Plaque centered on lower side (x=49..56, y=30..34)
    cv.rect(49, 30, 56, 34, yellow[3])
    cv.rect(50, 31, 55, 33, p_sill)
    cv.hline(51, 54, 31, yellow[5])
    cv.set(52, 32, white[6])
    cv.set(53, 32, yellow[5])
    cv.hline(51, 54, 33, orange[4])

    # Rear & Front Boarding Vestibule Doors with Polished Brass Grab-Rails (x=9..15 and x=93..99)
    for dx0, dx1 in ((9, 15), (93, 99)):
        cv.rect(dx0, 19, dx1, 37, darkwood[2] if variant == "a" else green[1])
        cv.vline(dx0, 19, 37, pillar_out)
        cv.vline(dx1, 19, 37, pillar_out)
        # Twin narrow warm-lit door glass panes
        for gx in (dx0 + 1, dx0 + 2, dx0 + 4, dx0 + 5):
            cv.vline(gx, 20, 27, yellow[4])
            cv.set(gx, 21, cream[6])
            cv.set(gx, 22, yellow[5])
        cv.set(dx0 + 1, 20, glass[6])
        cv.vline(dx0 + 3, 19, 37, pillar_out)  # center bi-fold door stile
        # Lower carved wood/brass door kick panels
        cv.rect(dx0 + 1, 29, dx1 - 1, 35, wood[3] if variant == "a" else teal[2])
        cv.hline(dx0 + 1, dx1 - 1, 28, yellow[4])
        # Gleaming vertical brass boarding grab-handles flanking door + brass step tread
        cv.vline(dx0, 25, 35, yellow[5])
        cv.vline(dx1, 25, 35, orange[4])
        cv.hline(dx0 + 1, dx1 - 1, 37, yellow[4])
        cv.hline(dx0 + 1, dx1 - 1, 39, yellow[3])  # suspended brass boarding step

    # Rear Left Tail-Lantern & Brass Buffer (x=6..8)
    cv.set(6, 29, yellow[4])
    cv.set(6, 30, red[5])               # glowing ruby rear marker lamp
    cv.set(7, 30, orange[5])
    cv.set(6, 31, orange[3])
    cv.rect(5, 37, 7, 38, steel[3])     # rear iron coupling buffer
    cv.set(5, 37, yellow[4])

    # 5. Right Front Motorman Nose, Steep Windscreen, Warm Brass Lantern Headlamp & Cowcatcher
    # Steep Right-Facing 3/4 Brass-Framed Motorman Windscreen (x=100..105, y=19..26)
    cv.vline(100, 19, 26, yellow[4])    # vertical brass corner post
    cv.vline(101, 19, 26, glass[2])
    cv.vline(102, 19, 26, glass[4])
    cv.vline(103, 19, 26, glass[5])
    cv.vline(104, 20, 26, glass[3])
    cv.set(102, 20, white[6])           # bright sky glint on front windscreen
    cv.set(103, 21, glass[6])
    cv.set(101, 24, yellow[5])          # brass regulator throttle wheel inside cab
    cv.set(102, 25, orange[4])
    cv.vline(105, 20, 26, orange[3])    # vertical right front brass window mullion

    # Strictly Vertical Right-Facing Front Nose Apron (x=101..105, y=27..38 — ZERO skew!)
    cv.hline(100, 105, 27, yellow[5])
    cv.rect(101, 28, 104, 37, p_mid)
    cv.hline(101, 104, 29, p_hi)
    cv.vline(105, 28, 37, p_sill)
    # Front brass boiler louver grille on nose apron (x=102..104, y=31..35)
    cv.rect(102, 31, 104, 35, steel[2])
    cv.hline(102, 104, 32, yellow[4])
    cv.hline(102, 104, 34, orange[3])

    # Prominent Warm Brass Lantern Headlamp on Right Front Nose (x=105..108, y=28..33)
    cv.hline(106, 107, 28, yellow[5])   # brass lantern chimney cap
    cv.hline(105, 108, 29, orange[4])   # upper lantern hood
    cv.set(105, 30, yellow[4])
    cv.set(106, 30, white[6])           # incandescent gas/arc core
    cv.set(107, 30, yellow[5])
    cv.set(108, 30, glass[6])           # convex lens highlight
    cv.set(105, 31, orange[4])
    cv.set(106, 31, yellow[5])
    cv.set(107, 31, orange[5])
    cv.set(108, 31, yellow[5])
    cv.hline(105, 108, 32, orange[3])   # lower brass lantern cup
    cv.set(106, 33, yellow[3])          # iron/brass mounting bracket

    # Slatted Polished Brass Cowcatcher (Pilot) at Front Bottom-Right (x=103..110, y=36..42)
    # Horizontal top mounting beam (y=36..37) & horizontal bottom pilot shoe (y=42)
    cv.hline(103, 106, 36, yellow[5])
    cv.hline(103, 107, 37, orange[4])
    # Dark iron backing triangle behind slatted brass bars
    for py_off, px_max in enumerate(range(107, 111)):
        cv.hline(103, px_max, 38 + py_off, ink[0])
    # Crisp slatted brass pilot bars sloping down to horizontal toe at (110, 42)
    pilot_bars = [
        [(104, 38), (105, 39), (106, 40), (107, 41)],
        [(106, 38), (107, 39), (108, 40), (109, 41)],
        [(107, 38), (108, 39), (109, 40), (110, 41)],
    ]
    for idx_b, bar in enumerate(pilot_bars):
        c_bar = yellow[5] if idx_b == 2 else (yellow[4] if idx_b == 1 else orange[4])
        for bx, by in bar:
            cv.set(bx, by, c_bar)
    # Strictly 0-degree horizontal brass cowcatcher bottom shoe (y=42, x=103..110)
    cv.hline(103, 110, 42, yellow[4])
    cv.set(110, 42, yellow[5])
    cv.set(103, 42, orange[3])

    # 6. Underbody Steam Cylinder Chest & Two Cast-Iron 2-Axle Wheel Bogies (cy=40)
    # Central underhung copper-banded steam cylinder & air reservoir (x=47..62, y=39..41)
    cv.rect(47, 39, 62, 41, steel[2])
    cv.hline(48, 61, 39, steel[3])
    cv.hline(47, 62, 41, ink[0])
    for band_x in (50, 55, 59):
        cv.vline(band_x, 39, 40, orange[4])
        cv.set(band_x, 39, yellow[4])

    # Rear Bogie (wheels at cx=23, 37; cy=40) & Front Bogie (wheels at cx=73, 87; cy=40)
    _draw_tram_bogie(cv, 23, 37, 40, R)
    _draw_tram_bogie(cv, 73, 87, 40, R)

    return cv.im


# =============================================================================
# 3. VICTORIAN COBBLESTONE STREET PREVIEW SHEET & STRICT VERIFICATION
# =============================================================================


def _render_4x(im: Image.Image) -> Image.Image:
    return im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)


def build_preview_sheet_4x(
    variants: list[tuple[str, Image.Image]],
    R: dict[str, list[RGBA]],
) -> Image.Image:
    """Compose all 4 variants at 1x on a Victorian cobblestone & tram-rail street, then scale 4x."""
    pavement = R["pavement"]
    stone = R["stone"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    yellow = R["yellow"]
    cw = R["coolwhite"]

    # 1x layout: width 256px, height 120px -> 4x = 1024x480
    pw, ph = 256, 120
    sheet = Canvas(pw, ph)

    # Victorian granite cobblestone street pattern (100% locked fable-city palette)
    for y in range(ph):
        is_mortar_h = (y % 4 == 0)
        row_shift = 3 if ((y // 4) % 2 == 1) else 0
        for x in range(pw):
            is_mortar_v = ((x + row_shift) % 6 == 0)
            if is_mortar_h or is_mortar_v:
                c = pavement[0] if ((x + y) % 5 != 0) else asphalt[1]
            else:
                h_val = ((x // 6) * 13 + (y // 4) * 7) % 11
                if y == (y // 4) * 4 + 1:
                    # Top bevel highlight of individual cobble setts
                    c = pavement[3] if h_val < 5 else (stone[2] if h_val < 8 else pavement[2])
                else:
                    c = pavement[1] if h_val < 6 else (asphalt[2] if h_val < 9 else stone[1])
            sheet.set(x, y, c)

    # Raised granite sidewalk/median curb bands separating Carriage lane (top) & Tramway lane (bottom)
    for curb_y in (4, 52, 114):
        sheet.hline(0, pw - 1, curb_y, pavement[4])
        sheet.hline(0, pw - 1, curb_y + 1, pavement[2])
        for joint_x in range(0, pw, 12):
            sheet.vline(joint_x, curb_y, curb_y + 1, pavement[0])

    # Recessed Victorian cast-iron streetcar rails along the bottom tramway lane (y=98 & y=104)
    for rail_y in (97, 103):
        sheet.hline(4, pw - 5, rail_y, steel[4])
        sheet.hline(4, pw - 5, rail_y + 1, asphalt[0])

    placements = [
        # Top Lane (y=12): Steam Carriage 'a' (mahogany/brass) & 'b' (royal navy/brass)
        (variants[0][1], 28, 12, R["orange"][4]),
        (variants[1][1], 148, 12, R["blue"][4]),
        # Bottom Tramway Lane (y=60): Steam Tram 'a' (crimson/cream) & 'b' (emerald/brass)
        (variants[2][1], 10, 60, R["red"][4]),
        (variants[3][1], 134, 60, R["green"][4]),
    ]

    for sprite, ox, oy, badge_c in placements:
        # Small brass-rimmed indicator pip above-left of each vehicle
        sheet.rect(ox + 1, oy + 1, ox + 4, oy + 2, badge_c)
        sheet.set(ox + 1, oy + 1, yellow[5])
        sheet.set(ox + 4, oy + 2, cw[4])
        sheet.im.alpha_composite(sprite, (ox, oy))

    return _render_4x(sheet.im)


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    tmp_verify_dir = out_dir / ".tmp_verify_b1"
    pieces_dir.mkdir(parents=True, exist_ok=True)
    tmp_verify_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)
    R = _get_ramps()

    all_variants: list[tuple[str, Image.Image, tuple[int, int], bool]] = [
        ("sp-veh-steam-carriage-a", draw_steam_carriage("a"), (80, 32), True),
        ("sp-veh-steam-carriage-b", draw_steam_carriage("b"), (80, 32), False),
        ("sp-veh-steam-tram-a", draw_steam_tram("a"), (112, 48), True),
        ("sp-veh-steam-tram-b", draw_steam_tram("b"), (112, 48), False),
    ]

    try:
        for stem, im, expected_size, save_canonical in all_variants:
            assert im.size == expected_size, f"{stem}: expected {expected_size}, got {im.size}"
            target_1x = (pieces_dir / f"{stem}.png") if save_canonical else (tmp_verify_dir / f"{stem}.png")
            im.save(target_1x)

            if save_canonical:
                out_4x = out_dir / f"{stem}_4x.png"
                _render_4x(im).save(out_4x)

            rep: SpriteReport = verify_sprite(
                target_1x,
                allowed_rgb,
                forbid_pure_black=True,
                check_craft=True,
            )
            print(
                f"[{stem}] size={rep.width}x{rep.height} ({rep.width // 16}x{rep.height // 16} tiles) | "
                f"ok={rep.ok} | pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels} | opaque={rep.opaque_pixels} "
                f"colors={rep.unique_colors} | dL_span={rep.oklab_dl_span:.2f} "
                f"adj_dL={rep.adj_oklab_dl:.2f} | dark_outline={rep.dark_outline_ratio:.2f} "
                f"flat_rect={rep.flat_rect_ratio:.2f} | sha256={rep.pixel_sha256}"
            )
            if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
                raise SystemExit(f"Verification FAILED for {stem}: {rep.errors}")

        preview_4x_path = out_dir / "preview_sp_b1_4x.png"
        preview_4x = build_preview_sheet_4x([(s, im) for s, im, _, _ in all_variants], R)
        preview_4x.save(preview_4x_path)
        prev_rep = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
        print(
            f"[preview_sp_b1_4x] size={prev_rep.width}x{prev_rep.height} | "
            f"pv={prev_rep.palette_violations} av={prev_rep.alpha_violations} "
            f"pure_black={prev_rep.pure_black_pixels} | ok={prev_rep.ok}"
        )
        if not prev_rep.ok:
            raise SystemExit(f"Preview sheet palette check failed: {prev_rep.errors}")
    finally:
        shutil.rmtree(tmp_verify_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
