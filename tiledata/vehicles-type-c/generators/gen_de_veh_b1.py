#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Desert East Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 desert_east vehicle chassis
(4 variants total, facing right +x, 100% 0-degree horizontal canopy/bed/rail edges,
generous sunlit 3/4 top planes >= 22% height, zero diagonal/isometric skew,
crisp dark-indigo ground contact shadow using ink[0], ZERO #000000), locked 100%
to harness/object-gen-v2/palettes/fable-city.json:

  1. de-veh-caravan-wagon (80x32, 5x2 tiles) — draw_caravan_wagon(variant="a"|"b")
     - "a": Silk-canopy desert merchant caravan wagon facing right — carved cedar wood bed
            with brass trim, broad sunlit 3/4 crimson-and-gold striped arched canopy top
            (>= 22% height) with tasseled valence, stacked spice sacks & rolled carpets
            visible inside, brass hanging lantern at rear, sturdy iron-rimmed spoked wheels,
            wooden pulling shafts extending right.
     - "b": Royal oasis teal-and-ivory silk-draped merchant howdah/wagon loaded with amphora
            jars, gilded treasure chest, and patterned woven tapestry canopy.

  2. de-veh-spice-cart (64x32, 4x2 tiles) — draw_spice_cart(variant="a"|"b")
     - "a": Bazaar two-wheeled wooden spice & produce handcart facing right — generous 3/4
            top open bed overflowing with colorful saffron, turmeric, crimson paprika bowls
            & burlap sacks, sun-bleached wooden side slats, spoked wheels, front pull handles.
     - "b": Oasis water-bearer wooden cart carrying large glazed terracotta & turquoise clay
            water amphorae lashed with hemp ropes.

Saves:
  - pieces/de-veh-caravan-wagon-a.png
  - pieces/de-veh-caravan-wagon-b.png
  - pieces/de-veh-spice-cart-a.png
  - pieces/de-veh-spice-cart-b.png
  - preview_de_b1_4x.png

Verifies every PNG against fable-city.json via objectgen_v2.palette.verify_sprite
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


def _draw_spoked_wheel_11(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    royal: bool = False,
) -> None:
    """11x11 iron-rimmed carved wooden spoked wheel (radius 5 -> bottom touches cy+5)."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cedar = R["cedar"]
    wood = R["wood"]
    yellow = R["yellow"]
    cream = R["cream"]

    # Dark recessed wheelhouse backing behind upper half of wheel
    for dy in range(-5, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 28:
                cv.set(cx + dx, cy + dy, ink[0])

    # Outer iron tire rim + inner wooden felloe ring + dark spoke gaps
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if 18 <= d2 <= 27:
                # Outer forged iron tire band
                if dy >= 4 or dx >= 4:
                    c = kuro[1]
                elif dy <= -3 and dx <= 1:
                    c = steel[4]  # NW sun glint on iron rim
                else:
                    c = steel[2]
                cv.set(cx + dx, cy + dy, c)
            elif 11 <= d2 < 18:
                # Wooden felloe ring inside iron tire
                if dy <= -2 and dx <= 2:
                    c = yellow[4] if royal else cedar[5]
                elif dy >= 3 or dx >= 3:
                    c = wood[2]
                else:
                    c = cedar[4] if not royal else cedar[5]
                cv.set(cx + dx, cy + dy, c)
            elif d2 < 11:
                # Dark shadow void between spokes
                cv.set(cx + dx, cy + dy, ink[0])

    # 8 crisp wooden spokes (+ and x)
    spoke_hi = cream[5] if royal else cedar[5]
    spoke_mid = yellow[3] if royal else cedar[3]
    for step in (-3, -2, -1, 1, 2, 3):
        cv.set(cx + step, cy, spoke_hi if step < 0 else spoke_mid)
        cv.set(cx, cy + step, spoke_hi if step < 0 else spoke_mid)
    for step in (-2, -1, 1, 2):
        cv.set(cx + step, cy + step, spoke_hi if step < 0 else spoke_mid)
        cv.set(cx + step, cy - step, spoke_hi if step < 0 else spoke_mid)

    # Turned wooden + brass/iron hub (3x3 cross)
    hub_ring = yellow[3] if royal else wood[3]
    hub_cap = yellow[5] if royal else yellow[4]
    for hx, hy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        cv.set(cx + hx, cy + hy, hub_ring)
    cv.set(cx, cy, hub_cap)


def _draw_spoked_wheel_9(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    royal: bool = False,
) -> None:
    """9x9 front steerable iron-rimmed wooden spoked wheel (radius 4 -> touches cy+4)."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cedar = R["cedar"]
    wood = R["wood"]
    yellow = R["yellow"]
    cream = R["cream"]

    for dy in range(-4, 1):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                cv.set(cx + dx, cy + dy, ink[0])

    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if 12 <= d2 <= 18:
                if dy == 4 or dx == 4:
                    c = kuro[1]
                elif dy <= -2 and dx <= 1:
                    c = steel[4]
                else:
                    c = steel[2]
                cv.set(cx + dx, cy + dy, c)
            elif 7 <= d2 < 12:
                c = (yellow[4] if royal else cedar[5]) if dy <= -1 else cedar[3]
                cv.set(cx + dx, cy + dy, c)
            elif d2 < 7:
                cv.set(cx + dx, cy + dy, ink[0])

    spoke_hi = cream[5] if royal else cedar[5]
    spoke_mid = yellow[3] if royal else cedar[3]
    for step in (-2, -1, 1, 2):
        cv.set(cx + step, cy, spoke_hi if step < 0 else spoke_mid)
        cv.set(cx, cy + step, spoke_hi if step < 0 else spoke_mid)
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        cv.set(cx + sx, cy + sy, spoke_hi if sy < 0 else spoke_mid)

    cv.set(cx, cy, yellow[5] if royal else yellow[4])


def draw_caravan_wagon(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Type C Orthographic 3/4 desert caravan wagon facing right (+x).

    Variants:
      - 'a': Crimson-and-gold striped silk arched canopy (>= 22% height) with tasseled
             valence, carved cedar bed with brass trim, spice sacks & rolled carpets
             inside, rear hanging brass lantern, iron-rimmed spoked wheels, wooden shafts.
      - 'b': Royal oasis teal-and-ivory patterned woven tapestry howdah/wagon loaded with
             amphora jars, gilded treasure chest, silk corner drapes, and gilded trim.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported caravan wagon variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)
    royal = variant == "b"

    ink = R["ink"]
    steel = R["steel"]
    cedar = R["cedar"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    floorwood = R["floorwood"]
    cream = R["cream"]
    kinari = R["kinari"]
    straw = R["straw"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    teal = R["teal"]
    blue = R["blue"]
    navy = R["navy"]
    glass = R["glass"]
    brick = R["brick"]
    pink = R["pink"]
    foliage = R["foliage"]

    # 1. Grounded dark-indigo contact shadow under wagon & wheels (y=25..28, x=7..61)
    _draw_indigo_contact_shadow(cv, 7, 61, 25, R)

    # 2. Rear Brass Hanging Lantern on Forged Bracket (x=2..7, y=11..19)
    cv.hline(4, 7, 11, yellow[3])
    cv.set(3, 12, yellow[4])
    cv.set(6, 12, wood[2])  # diagonal brace to wagon post
    # Lantern cap, glowing amber glass body, and finial drop
    cv.hline(3, 5, 13, yellow[4])
    cv.set(4, 12, yellow[5])
    cv.rect(3, 14, 5, 17, orange[4])
    cv.vline(4, 14, 16, cream[6])       # hot flame core
    cv.set(3, 15, yellow[5])
    cv.set(5, 15, yellow[4])
    cv.hline(3, 5, 18, yellow[3])
    cv.set(4, 19, yellow[2])

    # 3. Broad Sunlit 3/4 Arched Canopy Top (y=2..10 -> 9px tall = 33% of 27px sprite height!)
    #    100% 0-degree horizontal ridge & eaves across x=9..59!
    if variant == "a":
        # Crimson-and-gold striped arched silk canopy across 7 bow bays (x=8..60)
        # Stripe helper: alternating 5px crimson silk & 3px saffron-gold brocade bands
        def _stripe_is_gold(x: int) -> bool:
            rel = (x - 9) % 8
            return rel in (5, 6)

        # North 0-deg horizontal upper arch silhouette (y=2, x=10..58)
        for x in range(10, 59):
            cv.set(x, 2, yellow[2] if _stripe_is_gold(x) else red[1])
        cv.set(9, 3, red[1])
        cv.set(59, 3, red[1])

        # Broad sunlit 3/4 arched top surface (y=3..9)
        for y in range(3, 10):
            x_start = 9 if y in (3, 9) else 8
            x_end = 59 if y in (3, 9) else 60
            for x in range(x_start, x_end + 1):
                is_bow_rib = (x - 9) % 8 == 7
                gold = _stripe_is_gold(x)
                if is_bow_rib:
                    # Raised cedar/brass canopy hoop rib
                    c = (
                        yellow[5]
                        if y in (4, 5)
                        else (yellow[4] if y in (3, 6, 7) else yellow[2])
                    )
                elif gold:
                    if y == 3:
                        c = yellow[4]
                    elif y in (4, 5):
                        c = cream[6] if (x + y) % 2 == 0 else yellow[5]
                    elif y in (6, 7):
                        c = yellow[4]
                    elif y == 8:
                        c = yellow[3]
                    else:
                        c = yellow[5]  # crisp 0-deg south canopy eave highlight
                else:
                    if y == 3:
                        c = red[3]
                    elif y in (4, 5):
                        c = red[5] if (x + y) % 3 != 0 else red[4]
                    elif y in (6, 7):
                        c = red[4] if y == 6 else red[3]
                    elif y == 8:
                        c = red[2]
                    else:
                        c = red[4]     # crisp 0-deg south canopy eave rim
                cv.set(x, y, c)

        # Left & right arched wooden end-bows framing canopy opening (x=8, x=60)
        cv.vline(8, 4, 9, cedar[2])
        cv.vline(60, 4, 9, cedar[3])

        # Horizontal golden braid & scalloped crimson valence with tassels (y=10..12, x=8..60)
        cv.hline(8, 60, 10, yellow[4])
        for x in range(8, 61):
            if x % 2 == 0:
                cv.set(x, 10, yellow[5])
            scallop = (x % 4) in (0, 1, 2)
            cv.set(x, 11, red[2] if (x % 4 == 1) else red[3])
            if not scallop:
                # Dangling golden silk tassel drop at y=12
                cv.set(x, 11, yellow[4])
                cv.set(x, 12, yellow[5])
            elif x % 4 == 1:
                cv.set(x, 12, red[1])

    else:
        # Variant 'b': Royal oasis teal-and-ivory woven tapestry howdah canopy (y=1..10)
        # 4 ornate gilded dome finials on corner posts (x=9, x=59)
        for fx in (9, 59):
            cv.set(fx, 1, cream[6])
            cv.set(fx, 2, yellow[5])

        # Strictly 0-deg horizontal north tapestry crown border (y=2, x=10..58)
        for x in range(10, 59):
            cv.set(x, 2, teal[1] if (x % 6) < 4 else yellow[2])

        # Sunlit 3/4 royal teal & ivory brocade tapestry top plane (y=3..9, x=8..60)
        for y in range(3, 10):
            x_start = 9 if y in (3, 9) else 8
            x_end = 59 if y in (3, 9) else 60
            for x in range(x_start, x_end + 1):
                bay = (x - 10) % 12
                is_rib = bay == 11
                in_ivory_panel = 3 <= bay <= 7 and 4 <= y <= 8
                if is_rib:
                    c = cream[6] if y in (4, 5) else (yellow[5] if y <= 7 else yellow[3])
                elif y == 3:
                    c = teal[3] if bay < 3 or bay > 8 else cream[4]
                elif y == 9:
                    # Strictly 0-deg horizontal gilded south tapestry cornice
                    c = yellow[5] if (x % 2 == 0) else yellow[4]
                elif in_ivory_panel:
                    # Woven diamond oasis medallion in gold & teal on ivory silk
                    dx_m = abs(bay - 5)
                    dy_m = abs(y - 6)
                    if dx_m + dy_m == 0:
                        c = teal[4]
                    elif dx_m + dy_m == 1:
                        c = yellow[5]
                    elif dx_m + dy_m == 2:
                        c = navy[3] if y >= 6 else teal[3]
                    else:
                        c = cream[6] if y <= 5 else cream[5]
                else:
                    # Lush sunlit oasis turquoise silk field
                    if y in (4, 5):
                        c = teal[5] if (x + y) % 3 == 0 else teal[4]
                    elif y in (6, 7):
                        c = teal[3] if y == 7 else teal[4]
                    else:
                        c = teal[2]
                cv.set(x, y, c)

        cv.vline(8, 4, 9, yellow[3])
        cv.vline(60, 4, 9, yellow[4])

        # Royal scalloped ivory-and-teal valence + pearl/gold fringe (y=10..12)
        for x in range(8, 61):
            cv.set(x, 10, teal[2] if (x % 3 == 0) else teal[4])
            if x % 4 in (0, 1):
                cv.set(x, 11, cream[5])
                cv.set(x, 12, yellow[5] if x % 4 == 0 else teal[3])
            else:
                cv.set(x, 11, teal[2])
                if x % 4 == 2:
                    cv.set(x, 12, cream[6])

    # 4. Shaded Interior Gallery & Visible Merchant Cargo (x=8..60, y=12..16)
    # Recessed shaded far canopy wall
    for y in range(12, 17):
        for x in range(9, 60):
            if cv.px[x, y][3] == 0:
                cv.set(x, y, darkwood[1] if y <= 13 else wood[1])

    # Sturdy vertical corner & mid canopy support posts
    post_c_dark = wood[2] if not royal else darkwood[3]
    post_c_hi = cedar[5] if not royal else yellow[4]
    for px in (8, 34, 59):
        cv.vline(px, 11, 16, post_c_dark)
        cv.vline(px + 1, 12, 16, post_c_hi)

    if variant == "a":
        # Stacked burlap spice sacks in rear bay (x=10..23, y=12..16)
        # Left plump sack with open crimson paprika mouth (x=10..16)
        cv.rect(10, 13, 16, 16, straw[4])
        cv.hline(11, 15, 13, red[4])       # mounded crimson spice inside open neck
        cv.hline(12, 14, 12, red[5])
        cv.hline(10, 16, 14, cream[5])     # sunlit sack shoulder
        cv.hline(10, 16, 16, straw[2])
        # Second stacked sack with golden turmeric peak (x=17..23)
        cv.rect(17, 13, 23, 16, cream[4])
        cv.hline(18, 22, 12, yellow[5])    # golden turmeric mound
        cv.set(20, 12, cream[6])
        cv.hline(17, 23, 13, straw[5])
        cv.hline(17, 23, 15, cream[3])
        cv.set(19, 15, red[3])             # red merchant seal stamp

        # Rolled Persian & desert carpets sticking out at 3/4 angle (x=24..33, y=12..16)
        # Upper rolled crimson-teal-gold carpet
        cv.rect(24, 12, 33, 14, red[3])
        cv.hline(25, 32, 12, red[4])
        for rx in (26, 29, 32):
            cv.vline(rx, 12, 14, yellow[5])
            cv.set(rx - 1, 13, teal[4])
        cv.vline(33, 12, 14, cream[5])     # rolled rug spiral end
        cv.set(33, 13, red[2])
        # Lower rolled indigo-and-ochre carpet
        cv.rect(24, 15, 33, 16, navy[3])
        cv.hline(25, 32, 15, navy[4])
        for rx in (25, 28, 31):
            cv.set(rx, 15, yellow[4])
            cv.set(rx, 16, orange[4])

        # Mid-front bay (x=36..58): Cedar spice chest, brass ewer & front driver seat
        cv.rect(36, 13, 45, 16, cedar[3])
        cv.hline(36, 45, 13, cedar[5])     # sunlit chest lid
        cv.hline(36, 45, 14, yellow[4])    # brass chest band
        cv.set(40, 14, cream[6])           # brass lock plate
        # Gleaming brass ewer / oil jug (x=46..49, y=13..16)
        cv.vline(47, 13, 16, yellow[5])
        cv.vline(48, 14, 16, yellow[3])
        cv.set(46, 14, yellow[4])
        # Front cushioned driver seat & leather pack facing right (x=51..58, y=13..16)
        cv.rect(51, 14, 57, 16, red[3])
        cv.hline(52, 57, 13, orange[4])
        cv.hline(52, 57, 14, red[4])
        cv.vline(51, 12, 16, cedar[4])     # driver backrest

    else:
        # Variant 'b': Gathered silk corner drapes + gilded chest + glazed oasis amphorae!
        # Gathered teal silk curtains at rear (x=9..12) and front (x=55..58)
        for cx0 in (9, 55):
            cv.rect(cx0, 12, cx0 + 2, 16, teal[3])
            cv.vline(cx0 + 1, 12, 16, teal[5])
            cv.hline(cx0, cx0 + 2, 14, yellow[5])  # gold silk curtain tieback

        # Gilded royal treasure chest (x=14..25, y=12..16)
        cv.hline(15, 24, 12, yellow[5])            # arched gilded lid crown
        cv.hline(14, 25, 13, darkwood[4])
        cv.hline(14, 25, 14, yellow[4])            # gold chest trim band
        cv.rect(14, 15, 25, 16, darkwood[3])
        for bx in (15, 19, 20, 24):
            cv.vline(bx, 13, 16, yellow[5])
        cv.set(19, 14, cream[6])                   # jeweled lock clasp
        cv.set(20, 14, red[4])                     # ruby cabochon

        # Trio of glazed oasis amphora jars in mid bay (x=27..45, y=11..16)
        # Amphora 1 (x=27..32): Turquoise glazed jar
        cv.hline(28, 31, 12, yellow[5])            # gilded rim
        cv.rect(28, 13, 31, 16, teal[4])
        cv.vline(29, 13, 16, teal[5])
        cv.set(27, 13, teal[3])                    # ear handles
        cv.set(32, 13, teal[3])
        # Amphora 2 (x=36..41): Cobalt blue royal jar
        cv.hline(37, 40, 11, cream[6])             # ivory stopper
        cv.hline(37, 40, 12, blue[5])
        cv.rect(37, 13, 40, 16, blue[4])
        cv.vline(38, 13, 15, glass[5])
        cv.hline(37, 40, 14, yellow[4])            # gold belly band
        # Amphora 3 (x=42..46): Warm terracotta jar
        cv.hline(43, 45, 12, cream[5])
        cv.rect(42, 13, 46, 16, brick[5])
        cv.vline(43, 13, 16, orange[4])

        # Front silk bolster cushions & ivory scroll tube facing right (x=48..54, y=13..16)
        cv.rect(48, 14, 54, 16, pink[3])
        cv.hline(49, 54, 13, kinari[5])
        cv.hline(49, 53, 14, pink[4])
        cv.set(51, 15, yellow[5])

    # 5. Strictly 0-Degree Horizontal Wagon Bed & Carved Side Panels (x=7..60, y=17..21)
    if variant == "a":
        # Sunlit carved cedar upper bed rail (y=17) with brass studs
        cv.hline(7, 60, 17, cedar[6])
        cv.set(7, 17, yellow[5])
        cv.set(60, 17, yellow[5])
        for sx in range(12, 58, 6):
            cv.set(sx, 17, yellow[5])

        # Carved cedar side panels (y=18..20)
        cv.hline(7, 60, 18, cedar[4])
        cv.hline(7, 60, 19, cedar[3])
        cv.hline(7, 60, 20, wood[3])
        # Vertical brass-trimmed stanchions & carved arabesque coffer reliefs
        for px in (7, 16, 25, 34, 43, 52, 60):
            cv.vline(px, 18, 20, wood[2])
            cv.set(px, 18, yellow[4])
            cv.set(px, 20, yellow[3])
        for cx0 in (10, 19, 28, 37, 46, 55):
            cv.hline(cx0, cx0 + 3, 19, cedar[5])
            cv.set(cx0 + 1, 19, yellow[4])

        # Heavy lower chassis sill (y=21)
        cv.hline(7, 60, 21, wood[1])
        cv.hline(8, 59, 21, wood[2])
    else:
        # Royal gilded rail + dark rosewood & ivory/teal inlaid coffer panels (y=17..21)
        cv.hline(7, 60, 17, yellow[5])
        for sx in range(9, 60, 4):
            cv.set(sx, 17, cream[6])
        cv.hline(7, 60, 18, darkwood[4])
        cv.hline(7, 60, 19, wood[2])
        cv.hline(7, 60, 20, darkwood[3])
        for px in (7, 16, 25, 34, 43, 52, 60):
            cv.vline(px, 18, 20, yellow[4])
            cv.set(px, 18, yellow[5])
        for cx0 in (10, 19, 28, 37, 46, 55):
            cv.hline(cx0, cx0 + 3, 19, cream[5])
            cv.set(cx0 + 1, 19, teal[4])
            cv.set(cx0 + 2, 19, teal[5])
        cv.hline(7, 60, 21, yellow[3])

    # 6. Undercarriage Axle Beams, Hanging Water-Skin / Rope & Pulling Shafts (x=61..77)
    cv.hline(12, 56, 22, wood[1])
    # Coiled desert rope & leather canteen slung mid-chassis between axles (x=32..41, y=22..24)
    cv.rect(32, 22, 36, 24, straw[3])
    cv.hline(33, 35, 22, straw[5])
    cv.rect(38, 22, 41, 24, floorwood[3] if not royal else teal[3])
    cv.set(39, 23, yellow[4])

    # Two parallel 3/4 wooden pulling shafts extending right (+x, x=61..77)
    shaft_top = cream[5] if royal else cedar[5]
    shaft_mid = yellow[3] if royal else cedar[3]
    shaft_far = wood[3] if not royal else darkwood[4]
    # Far (north) draft shaft (y=16..17, x=61..75) — strictly 0-degree horizontal!
    cv.hline(61, 74, 16, shaft_far)
    cv.hline(61, 75, 17, wood[2])
    cv.hline(74, 75, 16, yellow[4])        # brass harness tip
    # Whiffletree horizontal draft crossbar linking the two shafts (x=63..64, y=16..20)
    cv.vline(63, 16, 20, wood[2])
    cv.vline(64, 16, 20, shaft_top)
    # Near (south) draft shaft (y=19..20, x=61..77) — strictly 0-degree horizontal!
    cv.hline(61, 76, 19, shaft_top)
    cv.hline(61, 76, 20, shaft_mid)
    cv.hline(75, 77, 19, yellow[5])        # gleaming brass hitch ferrule
    cv.set(77, 20, yellow[3])
    cv.set(76, 21, steel[3])               # iron hitch ring hanging at tip

    # 7. Sturdy Iron-Rimmed Spoked Wooden Wheels (grounded on y=27)
    # Rear heavy 11x11 wheel at (19, 22) -> bottom y=27
    _draw_spoked_wheel_11(cv, 19, 22, R, royal=royal)
    # Front steerable 9x9 wheel at (51, 23) -> bottom y=27
    _draw_spoked_wheel_9(cv, 51, 23, R, royal=royal)

    return cv.im


def draw_spice_cart(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) Type C Orthographic 3/4 desert bazaar handcart facing right (+x).

    Variants:
      - 'a': Bazaar two-wheeled wooden spice & produce handcart — generous 3/4 top open bed
             overflowing with saffron, turmeric, crimson paprika bowls & burlap sacks,
             sun-bleached wooden side slats, spoked wheels, front pull handles.
      - 'b': Oasis water-bearer wooden cart carrying large glazed terracotta & turquoise
             clay water amphorae lashed with hemp ropes.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported spice cart variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(64, 32)

    ink = R["ink"]
    steel = R["steel"]
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    straw = R["straw"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    teal = R["teal"]
    blue = R["blue"]
    glass = R["glass"]
    brick = R["brick"]
    rooftile = R["rooftile"]
    foliage = R["foliage"]
    green = R["green"]

    # 1. Grounded dark-indigo contact shadow (y=25..28, x=6..48)
    _draw_indigo_contact_shadow(cv, 6, 48, 25, R)

    # 2. Far (North) 0-Degree Horizontal Cart Bed Rail & Interior Bed Floor (x=5..46, y=8..14)
    cv.hline(6, 45, 8, wood[2])            # strictly 0-deg north outer sel-out
    cv.hline(6, 45, 9, cream[5])           # sun-bleached wooden north top rail
    cv.rect(6, 10, 45, 14, wood[1])        # recessed shaded interior wooden tray floor

    # Rear backboard post (x=5..6) & front headboard post (x=45..46)
    cv.vline(5, 9, 20, wood[2])
    cv.vline(6, 9, 14, cedar[4])
    cv.vline(45, 9, 14, cedar[5])
    cv.vline(46, 9, 20, wood[2])

    # 3. Generous 3/4 Open Top Cargo Plane (y=5..14 -> 10px tall = 42% of 24px sprite height!)
    if variant == "a":
        # Variant 'a': Overflowing colorful 3D conical spice mounds in oval 3/4 bowls & burlap sacks!
        # Sack 1 (x=7..15, y=6..14): Rolled-collar burlap sack heaped with conical crimson paprika
        cv.hline(10, 12, 6, red[5])        # NW sunlit cone apex
        cv.set(12, 6, red[3])
        cv.hline(9, 13, 7, red[4])
        cv.hline(9, 11, 7, red[5])
        cv.set(13, 7, red[2])              # SE shaded cone slope
        cv.hline(8, 14, 8, red[4])
        cv.hline(8, 10, 8, red[5])
        cv.hline(13, 14, 8, red[2])
        cv.hline(8, 14, 9, red[3])
        cv.set(14, 9, red[1])
        # Rolled oval burlap sack cuff wrapping the spice cone (y=9..14)
        cv.set(7, 9, cream[5])
        cv.set(15, 9, straw[3])
        cv.hline(8, 14, 10, cream[5])
        cv.set(14, 10, straw[4])
        cv.rect(7, 11, 15, 13, straw[4])
        cv.vline(8, 11, 13, cream[4])      # left sack pleat highlight
        cv.vline(11, 11, 13, straw[3])     # sack vertical fold
        cv.vline(14, 11, 13, straw[2])     # right sack shadow
        cv.hline(8, 14, 14, straw[2])
        # Wooden spice scoop handle angled out of paprika mound
        cv.set(7, 6, cedar[6])
        cv.set(8, 7, cedar[5])

        # Bowl 2 (x=17..25, y=6..14): Round 3/4 glazed blue-rim bowl heaped with golden turmeric
        cv.hline(20, 22, 6, cream[6])      # bright sunlit turmeric peak
        cv.set(22, 6, yellow[4])
        cv.hline(19, 23, 7, yellow[5])
        cv.set(19, 7, cream[6])
        cv.set(23, 7, yellow[3])
        cv.hline(18, 24, 8, yellow[5])
        cv.hline(22, 24, 8, yellow[4])
        cv.set(24, 8, yellow[2])
        cv.hline(18, 24, 9, yellow[4])
        cv.hline(22, 24, 9, yellow[3])
        # Oval 3/4 ceramic bowl rim & curved belly (y=9..14)
        cv.set(17, 9, blue[5])
        cv.set(25, 9, blue[3])
        cv.hline(18, 24, 10, cream[6])     # curved front bowl lip
        cv.hline(17, 25, 11, blue[4])
        cv.hline(18, 20, 11, blue[5])
        cv.hline(18, 24, 12, blue[3])
        cv.hline(19, 23, 13, blue[2])

        # Bowl 3 (x=27..35, y=6..14): Terracotta bowl of fiery saffron + front green cardamom dish
        cv.hline(29, 31, 6, yellow[5])     # sunlit saffron crest
        cv.set(31, 6, orange[4])
        cv.hline(28, 33, 7, orange[5])
        cv.set(29, 7, yellow[5])
        cv.set(32, 7, red[4])              # crimson saffron threads
        cv.set(33, 7, orange[3])
        cv.hline(27, 34, 8, orange[4])
        cv.hline(28, 30, 8, orange[5])
        cv.hline(32, 34, 8, orange[2])
        # Curved terracotta bowl lip around saffron (y=9..10)
        cv.set(27, 9, brick[6])
        cv.hline(28, 33, 9, brick[5])
        cv.set(34, 9, brick[3])
        cv.hline(28, 33, 10, brick[3])
        # Small round brass dish in foreground brimming with green cardamom pods (x=29..35, y=11..14)
        cv.hline(30, 34, 11, foliage[6])
        cv.set(33, 11, green[4])
        cv.set(34, 11, foliage[3])
        cv.hline(29, 35, 12, foliage[4])
        cv.hline(30, 32, 12, foliage[5])
        cv.hline(29, 35, 13, yellow[5])    # curved brass dish rim
        cv.hline(30, 34, 14, yellow[3])

        # Sack & Scale 4 (x=36..44, y=6..14): Tied vertical burlap spice sack + brass balance scale
        cv.hline(38, 40, 6, cream[5])      # flared sack top tuft above rope tie
        cv.set(40, 6, straw[3])
        cv.hline(38, 40, 7, red[4])        # crimson cord cinching sack neck
        cv.rect(37, 8, 41, 13, cream[4])
        cv.vline(37, 8, 12, cream[5])      # NW sunlit burlap belly
        cv.vline(41, 8, 13, straw[3])      # SE shaded burlap belly
        cv.set(39, 10, red[3])             # merchant emblem stamp on sack
        cv.hline(37, 41, 13, straw[2])
        # Gleaming brass balance scale & ruby pomegranates at front-right (x=41..44, y=10..14)
        cv.hline(41, 44, 10, yellow[5])    # horizontal balance beam
        cv.vline(43, 10, 14, yellow[4])    # vertical brass pillar
        cv.set(41, 12, yellow[5])          # hanging left pan
        cv.hline(42, 44, 14, yellow[5])    # scale base
        cv.set(36, 12, red[5])             # ripe pomegranate beside sack
        cv.set(36, 13, red[3])

    else:
        # Variant 'b': Oasis water-bearer cart with 4 sculpted narrow-neck bulbous glazed
        # terracotta & turquoise clay water amphorae cushioned in straw & lashed with hemp ropes!
        # Straw cushioning bed lining visible around jars (y=12..14)
        cv.rect(7, 12, 44, 14, straw[3])
        for sx in range(8, 44, 3):
            cv.set(sx, 13, straw[5])

        # Amphora 1 (left, x=7..15, y=5..14): Sculpted warm terracotta water amphora
        cv.hline(9, 13, 5, brick[6])       # flared 3/4 circular mouth lip
        cv.hline(10, 12, 5, straw[5])      # cork stopper center
        cv.hline(10, 12, 6, brick[4])      # pinched narrow neck!
        cv.set(10, 6, brick[5])
        cv.set(8, 7, brick[5])             # curved left ear handle
        cv.set(14, 7, brick[3])            # curved right ear handle
        cv.set(8, 8, brick[4])
        cv.set(14, 8, brick[2])
        # Bulbous rounded amphora belly (x=8..14, y=8..13, tapered at y=14)
        cv.hline(9, 13, 7, brick[5])
        cv.rect(8, 8, 14, 13, brick[4])
        cv.rect(9, 8, 11, 11, brick[6])    # NW sunlit terracotta shoulder
        cv.vline(14, 9, 13, brick[2])      # SE shadow curve
        cv.hline(8, 14, 11, cream[5])      # painted ivory wave band
        cv.set(14, 11, cream[3])
        cv.hline(9, 13, 14, brick[2])

        # Amphora 2 (center-left, x=16..25, y=4..14): Tall royal glazed turquoise amphora
        cv.hline(18, 23, 4, teal[5])       # flared glazed 3/4 mouth lip
        cv.hline(19, 22, 4, cream[6])      # sealed ivory wax stopper
        cv.hline(19, 22, 5, teal[3])       # pinched narrow neck!
        cv.set(19, 5, teal[5])
        cv.vline(17, 6, 8, teal[4])        # graceful left loop handle
        cv.vline(24, 6, 8, teal[2])        # graceful right loop handle
        cv.hline(18, 23, 6, teal[4])
        cv.rect(17, 7, 24, 13, teal[4])    # wide bulbous turquoise belly
        cv.rect(18, 7, 20, 10, teal[5])    # wet turquoise glaze specular sheen
        cv.set(19, 8, glass[6])
        cv.vline(24, 8, 13, teal[2])
        cv.hline(17, 24, 10, yellow[4])    # golden ochre kiln band
        cv.set(18, 10, yellow[5])
        cv.hline(18, 23, 14, teal[1])

        # Amphora 3 (center-right, x=26..35, y=5..14): Cobalt-blue & turquoise oasis amphora
        cv.hline(28, 33, 5, blue[5])       # flared 3/4 mouth lip
        cv.hline(29, 32, 5, straw[5])      # cork stopper
        cv.hline(29, 32, 6, blue[3])       # pinched narrow neck!
        cv.set(29, 6, blue[5])
        cv.vline(27, 7, 8, blue[4])        # left ear handle
        cv.vline(34, 7, 8, blue[2])        # right ear handle
        cv.hline(28, 33, 7, blue[4])
        cv.rect(27, 8, 34, 13, blue[4])    # bulbous cobalt belly
        cv.rect(28, 8, 30, 10, glass[5])   # bright sky-glazed shoulder highlight
        cv.hline(27, 34, 11, teal[5])      # turquoise wave stripe
        cv.set(34, 11, teal[3])
        cv.vline(34, 9, 13, blue[2])
        cv.hline(28, 33, 14, blue[1])

        # Amphora 4 (front-right, x=36..44, y=6..14): Pinched-neck ochre terracotta pitcher + ladle
        cv.hline(38, 42, 6, rooftile[6])   # flared lip & cork
        cv.hline(39, 41, 7, rooftile[4])   # pinched narrow neck
        cv.set(37, 8, rooftile[5])         # handle
        cv.rect(37, 8, 43, 13, rooftile[4])
        cv.rect(38, 8, 40, 11, rooftile[5])
        cv.set(39, 9, rooftile[6])
        cv.vline(43, 9, 13, brick[3])
        cv.hline(38, 42, 14, brick[2])
        # Wooden water dipper handle resting at front corner (x=44, y=6..10)
        cv.vline(44, 6, 10, cedar[6])

        # Taut horizontal hemp lashing rope across all 4 amphora bellies (y=12)
        for rx in range(7, 45):
            cv.set(rx, 12, cream[5] if rx % 2 == 0 else straw[4])

    # 4. Near (South) Sun-Bleached Wooden Side Slats (x=5..46, y=15..20) — 100% 0-degree horizontal!
    cv.hline(5, 46, 15, cream[6] if variant == "a" else cream[5])  # sunlit south top rail
    cv.set(5, 15, steel[4])                # iron corner bracket
    cv.set(46, 15, steel[4])
    # Upper sun-bleached cedar plank (y=16..17)
    cv.hline(6, 45, 16, cedar[6])
    cv.hline(6, 45, 17, cedar[5])
    # Subtle sun-bleached woodgrain variation clusters
    for gx in (9, 10, 21, 22, 34, 35, 41):
        cv.set(gx, 16, cream[5])
    # 1px horizontal open slat gap at y=18
    cv.hline(6, 45, 18, wood[1])
    # Lower sun-bleached cedar plank (y=19..20)
    cv.hline(6, 45, 19, cedar[5])
    cv.hline(6, 45, 20, cedar[3])
    cv.hline(5, 46, 21, wood[1])           # strictly 0-deg bottom bed sill

    # 4 vertical wooden stake cleats with iron rivets along side wall
    for sx in (6, 18, 31, 45):
        cv.vline(sx, 15, 20, cedar[4])
        cv.set(sx, 16, steel[5])
        cv.set(sx, 19, steel[3])

    # Variant 'b' vertical hemp tie-down ropes lashed from amphorae to side cleats
    if variant == "b":
        for lx in (11, 21, 31, 40):
            cv.vline(lx, 12, 19, straw[4])
            cv.set(lx, 15, cream[6])       # bright rope wrap over top rail
            cv.set(lx, 19, straw[2])       # knot at lower plank

    # 5. Undercarriage Prop Stand & Front Wooden Pull Handles Extending Right (x=47..60)
    # Rear small wooden balance skids (x=8..9, y=22..24)
    cv.vline(8, 22, 24, wood[2])
    cv.vline(9, 22, 24, cedar[4])
    # Sturdy front wooden resting prop leg keeping parked handcart 0-deg level (x=42..43, y=22..26)
    cv.vline(42, 22, 26, wood[2])
    cv.vline(43, 22, 26, cedar[4])
    cv.hline(42, 43, 26, steel[2])         # iron shoe on ground

    # Far (north) wooden pull handle (y=13..14, x=47..58) — strictly 0-degree horizontal!
    cv.hline(47, 58, 13, wood[3])
    cv.hline(47, 58, 14, wood[2])
    # Near (south) wooden pull handle (y=17..18, x=47..60) — strictly 0-degree horizontal!
    cv.hline(47, 59, 17, cream[5])
    cv.hline(47, 59, 18, cedar[4])
    # 3/4 front wooden grip crossbar linking north & south handles (x=58..60, y=13..18)
    cv.vline(58, 13, 17, wood[2])
    cv.vline(59, 13, 18, cedar[6])
    cv.vline(60, 14, 18, straw[4])         # hemp-wrapped handgrip

    # 6. Two-Wheeled Bazaar Spoked Wheel Assembly
    # Subtle far-side (north) wheel lower rim hint peeking behind axle (x=28..31, y=24..25)
    cv.hline(29, 31, 24, wood[2])
    cv.hline(29, 31, 25, steel[1])
    # Primary near-side 11x11 iron-rimmed wooden spoked wheel centered at (25, 22) -> touches y=27
    _draw_spoked_wheel_11(cv, 25, 22, R, royal=False)

    return cv.im


def build_desert_preview_1x() -> Image.Image:
    """Arrange all 4 desert_east vehicle variants on a sun-baked desert sandstone bazaar road."""
    R = _get_ramps()
    cream = R["cream"]
    straw = R["straw"]
    earth = R["earth"]
    soil = R["soil"]
    stone = R["stone"]

    w, h = 192, 96
    bg = Canvas(w, h)

    # Warm desert bazaar compacted sandstone & earth courtyard backdrop (100% locked palette!)
    for y in range(h):
        for x in range(w):
            if y < 8 or y >= h - 8:
                # Bazaar sandstone curb border
                c = stone[5] if (x // 16 + y // 4) % 2 == 0 else cream[3]
                if y in (7, h - 8):
                    c = earth[1]
            elif y in (47, 48):
                # Mid courtyard flagstone drainage course
                c = stone[4] if (x % 12) < 10 else earth[1]
            else:
                # Sun-baked desert sand & packed earth with organic non-repeating pebble clusters
                mix = ((x * 73856093) ^ (y * 19349663) ^ ((x + y) * 83492791)) & 0xFFFF
                hsh = mix % 41
                if hsh == 0:
                    c = cream[4]
                elif hsh in (1, 2):
                    c = earth[4]
                elif hsh == 3:
                    c = straw[4]
                else:
                    c = earth[5] if ((mix >> 5) & 1) == 0 else soil[5]
            bg.set(x, y, c)

    out = bg.im
    # Top lane (y=12): Caravan Wagon variants a & b (each 80x32)
    out.alpha_composite(draw_caravan_wagon("a"), (10, 11))
    out.alpha_composite(draw_caravan_wagon("b"), (102, 11))

    # Bottom lane (y=54): Spice Cart variants a & b (each 64x32)
    out.alpha_composite(draw_spice_cart("a"), (18, 54))
    out.alpha_composite(draw_spice_cart("b"), (110, 54))

    return out


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"blk={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256[:16]} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("de-veh-caravan-wagon-a.png", draw_caravan_wagon("a"), (80, 32), "truck-side"),
        ("de-veh-caravan-wagon-b.png", draw_caravan_wagon("b"), (80, 32), "truck-side"),
        ("de-veh-spice-cart-a.png", draw_spice_cart("a"), (64, 32), "car-side"),
        ("de-veh-spice-cart-b.png", draw_spice_cart("b"), (64, 32), "car-side"),
    ]

    print("=== Desert East 1x Canonical Pieces Verification ===")
    for fname, img, expected_size, uclass in specs:
        assert img.size == expected_size, f"{fname}: expected {expected_size}, got {img.size}"
        out_path = pieces_dir / fname
        img.save(out_path)
        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(f"pieces/{fname}", rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {fname}: {rep.errors}")

    preview_1x = build_desert_preview_1x()
    preview_4x_path = out_dir / "preview_de_b1_4x.png"
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4),
        Image.Resampling.NEAREST,
    ).save(preview_4x_path)

    print("\n=== 4x Preview Sheet Verification ===")
    rep4 = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
    print(_format_report("preview_de_b1_4x.png", rep4))
    if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
        raise SystemExit(f"Verification failed for preview_de_b1_4x.png: {rep4.errors}")


if __name__ == "__main__":
    main()
