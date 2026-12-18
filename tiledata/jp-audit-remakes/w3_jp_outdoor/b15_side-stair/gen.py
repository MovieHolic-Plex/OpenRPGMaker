#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b15_side-stair.

Generates 6 Gold-standard 3/4 top-down RPG assets for `jp-city`:
  1. jp-ogv2-side-stair-r.png    (48x32, 3x2) - Exterior granite/concrete side stair w/ stainless handrail & ashlar wall
  2. jp-ogv2-st-carport.png      (48x48, 3x3) - Japanese suburban curved polycarbonate aluminum carport canopy
  3. jp-ogv2-st-earth-accent-0.png (16x16, 1x1) - Calm scattered warm pebbles & tiny grass blades decal
  4. jp-ogv2-st-earth-accent-1.png (16x16, 1x1) - Calm compacted dirt tuft, tiny dry leaves & fine pebble cluster
  5. jp-ogv2-st-earth-accent-2.png (16x16, 1x1) - Calm shallow tire-rut / dry soil ripple & sparse clover sprigs
  6. jp-ogv2-st-earth-accent-3.png (16x16, 1x1) - Calm mossy flat stepping pebble & tiny weed blades

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-side-stair-r.png (48x32, 3x2)
#    Japanese Exterior Granite/Concrete Side Stairway (matching before_strip_4x)
# =============================================================================
def gen_side_stair_r() -> Path:
    c = Canvas(48, 32)
    conc, pav, stone, flag = R["concrete"], R["pavement"], R["stone"], R["flagstone"]
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]
    moss, mid, ink = R["moss"], R["midori"], R["ink"]

    # Step geometry matching `before_strip_4x.png` & terrace cliff height:
    # Enters from east (right, x=36..44 lowest step), ascends west (left, x=0..11 flush with terrace).
    # Each step tuple: (x0, x1, y_top, y_cope, y_wall)
    steps = [
        (0, 11, 0, 13, 16),
        (12, 23, 4, 17, 20),
        (24, 35, 8, 21, 24),
        (36, 44, 12, 25, 28),
    ]

    # --- 1) East-side & bottom ground contact shadow (x=45..47, y=13..31) ---
    for y in range(13, 32):
        c.shadow(45, y, inner=(y >= 15))
        if y >= 15:
            c.shadow(46, y, inner=(y >= 26))
        if y >= 27:
            c.shadow(47, y, inner=False)

    # --- 2) Weathered Ashlar Stone Retaining Side Wall (y=y_wall..31) ---
    # Coursed stone masonry with staggered joints, top-left lit bevels & damp base moss
    for sx0, sx1, _y_top, _y_cope, y_wall in steps:
        for y in range(y_wall, 32):
            rel_y = y - y_wall
            for x in range(sx0, sx1 + 1):
                if y == 31:
                    # Grounded dark stone plinth shadow line
                    c.set(x, y, ink[0] if x > sx0 else stone[0])
                    continue
                if y == 30:
                    # Heavy base foundation curb (dodai)
                    c.set(x, y, stone[1] if (x % 6 != 0) else pav[1])
                    continue
                if x == sx1 and sx1 == 44:
                    c.set(x, y, stone[0])
                    continue
                if rel_y == 0:
                    # Deep cast shadow directly beneath overhanging granite coping
                    c.set(x, y, stone[0] if (x % 4 == 0) else stone[1])
                    continue

                # 4px-tall staggered ashlar courses (y=16, 20, 24, 28 align across all 4 steps!)
                course = (y - 16) // 4
                cy = (y - 16) % 4
                brick_w = 6
                bx = (x + (3 if course % 2 == 1 else 0)) % brick_w

                if cy == 0:
                    # Horizontal mortar joint
                    col = stone[1] if x < 30 else pav[1]
                elif bx == 0:
                    # Vertical mortar joint between ashlar blocks
                    col = stone[1] if cy < 3 else stone[0]
                elif cy == 1:
                    # Sunlit top bevel of each cut stone block
                    if bx == 1:
                        col = stone[5] if x < 24 else stone[4]
                    else:
                        col = stone[4] if x < 32 else flag[3]
                elif cy == 2:
                    # Mid dressed stone face with subtle grain variation
                    if bx == 1:
                        col = stone[4] if x < 28 else stone[3]
                    elif (x + y) % 5 == 0:
                        col = pav[3]
                    else:
                        col = stone[3] if x < 34 else stone[2]
                else:
                    # Lower shaded edge of block above next mortar line
                    col = stone[2] if bx < 5 else stone[1]

                c.set(x, y, col)

    # Subtle vertical step-cheek shadow seams where retaining wall steps down at x=12, 24, 36
    for seam_x, seam_y0 in [(12, 20), (24, 24), (36, 28)]:
        for y in range(seam_y0, 30):
            if (y - 16) % 4 != 0:
                c.set(seam_x, y, stone[2] if y % 2 == 0 else pav[2])

    # Damp Japanese street moss accents tucked into lower stone joints (y=27..29)
    moss_pts = [
        (2, 29, moss[1]), (3, 29, moss[2]), (4, 28, moss[2]), (5, 29, mid[2]),
        (14, 29, moss[1]), (15, 29, moss[2]), (16, 28, flag[2]),
        (27, 29, moss[1]), (28, 29, mid[2]),
    ]
    for mx, my, mcol in moss_pts:
        c.set(mx, my, mcol)

    # --- 3) Treads, East-Facing Risers & Sloped Granite Cheek Coping ---
    for idx, (sx0, sx1, y_top, y_cope, _y_wall) in enumerate(steps):
        # North/back low concrete stringer curb (y=y_top..y_top+1)
        for x in range(sx0, sx1 + 1):
            c.set(x, y_top, stone[0] if x == sx1 else pav[1])
            c.set(x, y_top + 1, white[5] if x < sx1 - 1 else conc[4])

        # Bush-hammered granite tread surface (y=y_top+2 .. y_cope-1)
        y_mid_seam = y_top + 7  # central slab joint dividing tread into 2 granite blocks
        for y in range(y_top + 2, y_cope):
            for x in range(sx0, sx1 + 1):
                # Leftmost edge on lower steps receives cast shadow from upper riser!
                if idx > 0 and x == sx0:
                    c.set(x, y, conc[2] if y == y_mid_seam else conc[3])
                    continue
                if idx > 0 and x == sx0 + 1:
                    c.set(x, y, conc[4] if y != y_mid_seam else conc[3])
                    continue

                # East-facing vertical riser edge & tactile anti-slip nosing at step drop (x=sx1-2..sx1)
                if x == sx1:
                    # Crisp dark riser drop edge
                    c.set(x, y, pav[1] if idx < 3 else stone[0])
                    continue
                if x == sx1 - 1:
                    # Sunlit granite bullnose edge
                    c.set(x, y, white[6] if y < y_cope - 1 else conc[6])
                    continue
                if x == sx1 - 2:
                    # Ribbed dark-bronze/grey tactile anti-slip groove strip!
                    c.set(x, y, pav[2] if (y % 2 == 0) else conc[5])
                    continue

                # Main dressed granite slab interior
                if y == y_mid_seam:
                    col = conc[4] if (x % 4 != 0) else conc[3]
                elif y == y_mid_seam + 1:
                    col = white[5] if x < 28 else conc[6]
                elif y == y_top + 2:
                    col = white[5] if ((x + idx) % 3 != 0) else conc[6]
                elif y == y_cope - 1:
                    col = conc[4]
                else:
                    # Subtle granite mineral speckle (zero flat fill!)
                    hval = (x * 5 + y * 3 + idx * 7) % 11
                    if hval in (0, 4):
                        col = white[5] if idx < 2 else conc[6]
                    elif hval in (2, 8):
                        col = conc[5]
                    else:
                        col = conc[6] if idx < 3 else conc[5]
                c.set(x, y, col)

        # Exposed 3/4 east-facing vertical riser wall where upper step drops 4px onto next step!
        # At x = sx1 (11, 23, 35), rows y_top..y_top+3 are exposed above the next step's back curb;
        # we give x=sx1..sx1+1 a true 3/4 shaded riser block face!
        if idx < 3:
            next_y_top = steps[idx + 1][2]
            for ry in range(y_top + 1, next_y_top + 1):
                c.set(sx1, ry, conc[2] if ry < next_y_top else pav[1])
                c.set(sx1 + 1, ry, pav[1] if ry > y_top + 1 else stone[0])
            # Riser cheek drop along the front coping transition (y_cope .. y_cope+3)
            for ry in range(y_cope, y_cope + 4):
                c.set(sx1, ry, conc[3] if ry == y_cope else pav[2])

        # Front granite cheek coping cap (y = y_cope .. y_cope+2, 3px thick overhanging cap)
        for x in range(sx0, sx1 + 1):
            if x == sx1 and idx == 3:
                c.set(x, y_cope, stone[1])
                c.set(x, y_cope + 1, stone[0])
                c.set(x, y_cope + 2, stone[0])
                continue
            # Top sunlit bevel of coping
            c.set(x, y_cope, white[6] if (x < sx1 - 1 and x % 6 != 0) else conc[5])
            # Front vertical face of granite coping
            c.set(x, y_cope + 1, conc[5] if x < 30 else conc[4])
            # Lower coping drip-edge above wall shadow
            c.set(x, y_cope + 2, conc[3] if (x % 6 != 0) else conc[2])

    # --- 4) Sleek Brushed Stainless-Steel Tubular Handrail (front/south coping mount) ---
    # 4 vertical stainless stanchion posts bolted onto the granite coping at x=3, 15, 27, 39
    post_xs = [(3, 13), (15, 17), (27, 21), (39, 25)]
    for px, py_base in post_xs:
        # Bolted steel base flange on granite coping + 1px diagonal cast shadow
        c.set(px - 1, py_base, steel[3])
        c.set(px, py_base, steel[2])
        c.set(px + 1, py_base, conc[3])  # flange shadow on coping
        # Vertical stainless post rising 5px above coping
        for py in range(py_base - 5, py_base):
            c.set(px, py, cw[5] if py % 2 == 0 else steel[5])
            c.set(px + 1, py, steel[2])
        # Subtle diagonal post shadow cast onto tread just behind/right of post base
        c.set(px + 1, py_base - 1, conc[3])
        c.set(px + 2, py_base - 1, conc[4])

    # Continuous sloped stainless top handrail + parallel mid-safety cable/rod
    # Slope: y_rail(x) = 7 + (x // 3), descending smoothly 1px every 3px across the 4x12px steps!
    for x in range(0, 43):
        ry = 7 + (x // 3)
        # Bright sunlit brushed-stainless top highlight
        top_col = white[6] if (x % 7 in (1, 2, 3)) else (cw[5] if x < 32 else steel[6])
        bot_col = steel[2] if x % 3 != 2 else steel[1]
        c.set(x, ry, top_col)
        c.set(x, ry + 1, bot_col)
        # Sleek thinner middle safety rod 2px below top rail (between stanchions)
        if 3 < x < 39 and x not in (15, 16, 27, 28):
            c.set(x, ry + 3, steel[4] if x % 2 == 0 else steel[3])

    # Curved stainless D-loop terminal return at east entry end (x=42..44, y=21..24)
    c.set(43, 21, cw[5])
    c.set(43, 22, steel[5]); c.set(44, 22, steel[2])
    c.set(43, 23, steel[4]); c.set(44, 23, steel[1])
    c.set(42, 24, steel[3]); c.set(43, 24, steel[2])

    return c.save("jp-ogv2-side-stair-r.png")


# =============================================================================
# 2. jp-ogv2-st-carport.png (48x48, 3x3)
#    Japanese Suburban Curved Polycarbonate & Aluminum Carport Canopy
# =============================================================================
def gen_carport() -> Path:
    c = Canvas(48, 48)
    steel, kuro, cha = R["steel"], R["kuro"], R["cha"]
    glass, tile = R["glass"], R["tile"]
    white, cw, conc = R["white"], R["coolwhite"], R["concrete"]

    def arch_dy(x: int) -> int:
        """Graceful 2px barrel-vault curve across the 48px carport span."""
        if 15 <= x <= 32:
            return 0
        if 7 <= x <= 39:
            return 1
        return 2

    # --- 1) Open Parking Floor Underneath: Recessed Rear Columns & Foreground Columns ---
    # Central parking bay x=8..39, y=26..47 stays 100% transparent!

    # Recessed rear extruded dark-bronze/silver columns (y=26..35) for true 3/4 depth
    for rx0, is_left in [(5, True), (41, False)]:
        # Grounded post cast shadow to bottom-right of rear column footing
        for sx in range(rx0 + 1, rx0 + 5):
            c.shadow(sx, 35, inner=(sx <= rx0 + 3))
            c.shadow(sx + 1, 36, inner=False)
        # Concrete anchor pad at y=34..35
        c.hline(rx0, rx0 + 2, 34, conc[4] if is_left else conc[3])
        c.hline(rx0, rx0 + 2, 35, conc[1])
        # Rear aluminum/dark-bronze column shaft y=25..33
        for y in range(25, 34):
            c.set(rx0, y, steel[4] if is_left else steel[3])
            c.set(rx0 + 1, y, cha[1] if y % 3 != 0 else kuro[2])
            c.set(rx0 + 2, y, kuro[0])

    # Angled dark-bronze cantilever knee-braces / side tie-beams under side eaves (y=26..30)
    # Left side beam connecting front column (x=2..4) and rear column (x=5..7)
    for dy, bx in enumerate(range(4, 8)):
        c.set(bx, 26 + (dy // 2), kuro[2])
        c.set(bx, 27 + (dy // 2), kuro[0])
    # Right side beam connecting rear column (x=41..43) and front column (x=43..45)
    for dy, bx in enumerate(range(40, 44)):
        c.set(bx, 27 - (dy // 3), kuro[1])
        c.set(bx, 28 - (dy // 3), kuro[0])

    # Foreground heavy extruded aluminum/dark-bronze main columns:
    # Left column at x=2..4 (y=26..44), Right column at x=43..45 (y=26..44)
    for fx0, is_left in [(2, True), (43, False)]:
        # Grounded post cast shadow extending bottom-right (opaque ink[0..1], zero alpha violations!)
        sh_end = fx0 + 6 if is_left else 47
        for sx in range(fx0 + 1, sh_end + 1):
            c.shadow(sx, 45, inner=(sx <= fx0 + 4))
            c.shadow(sx, 46, inner=(sx <= fx0 + 2))
        if is_left:
            c.shadow(fx0 + 5, 44, inner=False)
        else:
            c.shadow(46, 44, inner=True)
            c.shadow(47, 44, inner=False)

        # Bolted concrete & steel anchor baseplate (y=43..45)
        bp_x0 = fx0 - 1
        bp_x1 = fx0 + 3
        c.hline(bp_x0, bp_x1, 43, conc[5] if is_left else conc[4])
        c.hline(bp_x0, bp_x1, 44, conc[3] if is_left else conc[2])
        c.hline(bp_x0, bp_x1, 45, kuro[1])
        # Anchor bolts
        c.set(bp_x0 + 1, 43, steel[2])
        c.set(bp_x1 - 1, 43, steel[2])

        # Main vertical H-profile aluminum/dark-bronze column shaft (y=26..42)
        for y in range(26, 43):
            if y == 26:
                # Shadow directly under gutter/canopy overhang
                c.set(fx0, y, kuro[1])
                c.set(fx0 + 1, y, kuro[0])
                c.set(fx0 + 2, y, kuro[0])
            else:
                # Left lit anodized silver flange + dark-bronze recessed core + dark right edge
                c.set(fx0, y, steel[5] if is_left else steel[4])
                c.set(fx0 + 1, y, cha[1] if (y % 4 != 0) else kuro[2])
                c.set(fx0 + 2, y, kuro[0])

    # Slender rainwater PVC downspout pipe & silver mounting brackets along right column (x=42, y=26..43)
    c.set(42, 26, steel[3])
    c.set(42, 27, conc[4])  # collector elbow from right eave gutter
    for y in range(28, 43):
        c.set(42, y, steel[5] if y in (30, 35, 40) else conc[4])
    c.set(41, 43, conc[3])  # drain kick-out shoe at bottom

    # --- 2) Curved Polycarbonate Canopy Roof & Cantilever Aluminum Ribs (x=1..46, y=2..26) ---
    rib_xs = {2, 10, 19, 28, 37, 45}

    for x in range(1, 47):
        dy = arch_dy(x)
        y_back = 2 + dy
        y_fascia = 22 + dy  # 3px front fascia at y_fascia .. y_fascia+2

        # Outer side rain gutters at x=1 and x=46
        if x == 1:
            c.vline(1, y_back + 1, y_fascia + 1, steel[2])
            for gy in range(y_back + 2, y_fascia):
                c.set(1, gy, steel[5] if gy < 16 else steel[4])
            c.set(1, y_fascia + 1, kuro[1])
            continue
        if x == 46:
            c.vline(46, y_back + 1, y_fascia + 1, kuro[0])
            for gy in range(y_back + 2, y_fascia):
                c.set(46, gy, steel[2] if gy < 14 else kuro[1])
            continue

        # Back arch rim outline & sunlit aluminum rear cap (y_back .. y_back+1)
        c.set(x, y_back, steel[1] if x < 28 else kuro[1])
        c.set(x, y_back + 1, cw[5] if x < 22 else (steel[5] if x < 36 else steel[4]))

        # Front arched aluminum nose fascia + dark-bronze trim + under-canopy shadow (y_fascia .. y_fascia+2)
        c.set(x, y_fascia, white[6] if (12 <= x <= 26) else (cw[5] if x < 34 else steel[5]))
        c.set(x, y_fascia + 1, cha[1] if x not in rib_xs else steel[3])
        c.set(x, y_fascia + 2, glass[0] if (8 <= x <= 39) else kuro[0])

        # Structural aluminum arch ribs (x in rib_xs, plus 1px shadow side)
        if x in rib_xs:
            for y in range(y_back + 1, y_fascia + 1):
                if y == y_back + 1 or y == y_fascia:
                    c.set(x, y, white[6] if x <= 28 else cw[5])
                else:
                    c.set(x, y, cw[5] if (x <= 28 and y < 15) else steel[5])
            continue
        if (x - 1) in rib_xs and x < 45:
            # Dark-bronze / shadowed right side of each extruded aluminum rib
            for y in range(y_back + 2, y_fascia):
                c.set(x, y, steel[2] if y < 14 else kuro[2])
            continue

        # --- Translucent Sky-Tinted Corrugated Polycarbonate Pane Interior ---
        # Determine which of the 5 bays we are in (0..4 from left to right)
        bay = 0 if x < 10 else (1 if x < 19 else (2 if x < 28 else (3 if x < 37 else 4)))
        for y in range(y_back + 2, y_fascia):
            rel_y = y - (y_back + 2)  # 0 .. 17 from back to front

            # Base curved-vault sky gradient: brighter top-left/crown, deeper cool blue toward right/front
            vault_shade = 0
            if bay <= 1 and rel_y < 6:
                vault_shade = 5
            elif bay == 2 and rel_y < 5:
                vault_shade = 5
            elif bay <= 2 and rel_y < 12:
                vault_shade = 4
            elif bay == 3 and rel_y < 9:
                vault_shade = 4
            elif bay <= 3 and rel_y < 15:
                vault_shade = 3
            else:
                vault_shade = 2

            # Subtle vertical polycarbonate micro-corrugation flute every 2px
            is_flute = (x % 2 == 0)
            col = glass[vault_shade] if is_flute else tile[min(6, vault_shade + 1)]

            # Horizontal sub-frame purlins (母屋) visible softly THROUGH translucent sheet!
            if rel_y in (5, 11):
                col = tile[max(2, vault_shade)] if is_flute else glass[max(1, vault_shade - 1)]

            # Crisp diagonal sky specular streaks (matching campus-bus-shelter gold reference!)
            diag = (x - bay * 9) + rel_y
            if diag in (7, 8):
                col = white[6] if (diag == 7 and bay <= 3 and rel_y < 12) else cw[5]
            elif diag in (6, 9):
                col = glass[6] if bay <= 3 else glass[5]
            elif diag == 14 and rel_y > 6:
                # Secondary faint sky reflection glint near lower-right of pane
                col = glass[min(6, vault_shade + 2)]

            # Recessed inner shadow directly below back rim & bright reflection lip above front fascia
            if rel_y == 0:
                col = tile[3] if bay <= 2 else tile[2]
            elif y == y_fascia - 1:
                col = glass[min(5, vault_shade + 1)]

            c.set(x, y, col)

    # Anodized aluminum rib-cap bolts along front arched fascia at rib intersections
    for rx in sorted(rib_xs):
        fy = 22 + arch_dy(rx)
        c.set(rx, fy, white[6] if rx <= 28 else cw[5])
        c.set(rx, fy + 1, steel[4])

    return c.save("jp-ogv2-st-carport.png")


# =============================================================================
# 3. jp-ogv2-st-earth-accent-0.png (16x16, 1x1)
#    Calm Low-Contrast Earth Decal 0: Scattered Warm Pebbles & Tiny Grass Blades
# =============================================================================
def gen_earth_accent_0() -> Path:
    c = Canvas(16, 16)
    E1, E2, E3, E4, E5 = R["earth"][1], R["earth"][2], R["earth"][3], R["earth"][4], R["earth"][5]
    S2, S3, S4 = R["stone"][2], R["stone"][3], R["stone"][4]
    F2, F3, F4 = R["flagstone"][2], R["flagstone"][3], R["flagstone"][4]
    M2, M3, M4 = R["moss"][2], R["moss"][3], R["moss"][4]
    L2, L3, L4 = R["lawn"][2], R["lawn"][3], R["lawn"][4]
    _ = CLEAR

    # Strictly calm mid-tone range (L=47.9..70.5 -> dL < 20, zero dark outlines!)
    grid = [
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  M4, _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  M3, L4, M3, _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  M3, _,  L3, M2, L3, _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  L3, E4, E3, E2, E3, E4, _,  _,  _,  _,  _,  _],
        [_,  _,  _,  E3, S4, S4, S3, E3, E4, E3, _,  _,  _,  _,  _,  _],
        [_,  _,  _,  E2, S3, F3, S2, E2, E3, F4, S3, _,  _,  _,  _,  _],
        [_,  _,  E4, E3, E2, E1, E2, E3, E2, S3, F2, E2, _,  _,  _,  _],
        [_,  _,  E3, E2, _,  _,  _,  _,  E2, E1, E2, _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  E4, E3, _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  E2, E2, _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)
    # Warm sunlit mineral highlight on main pebble without exceeding calm dL ceiling
    c.set(4, 7, E5)
    c.set(2, 9, E4)
    c.set(7, 3, M4)
    c.set(4, 6, L2)
    return c.save("jp-ogv2-st-earth-accent-0.png")


# =============================================================================
# 4. jp-ogv2-st-earth-accent-1.png (16x16, 1x1)
#    Calm Low-Contrast Earth Decal 1: Compacted Dirt Tuft, Dry Leaves & Fine Pebbles
# =============================================================================
def gen_earth_accent_1() -> Path:
    c = Canvas(16, 16)
    E1, E2, E3, E4, E5 = R["earth"][1], R["earth"][2], R["earth"][3], R["earth"][4], R["earth"][5]
    S2, S3 = R["stone"][2], R["stone"][3]
    F2, F3, F4 = R["flagstone"][2], R["flagstone"][3], R["flagstone"][4]
    C2, C3, C4 = R["cedar"][2], R["cedar"][3], R["cedar"][4]
    ST2, ST3 = R["straw"][2], R["straw"][3]
    _ = CLEAR

    grid = [
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  ST3, C4, _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  E4, C3, C2, E4, E3, _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  E4, E5, E4, E3, E4, E3, E2, _,  _,  _,  _,  _,  _],
        [_,  _,  E3, E4, E3, E3, E2, E3, C4, ST3, C3, _,  _,  _,  _,  _],
        [_,  _,  _,  E2, E2, E1, E2, F4, S3, C2, E2, _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  E2, E3, S3, F2, F4, F3, E2, _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  E2, E1, S2, F2, _,  _,  _,  _,  _],
        [_,  _,  _,  _,  ST2, E3, _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)
    return c.save("jp-ogv2-st-earth-accent-1.png")


# =============================================================================
# 5. jp-ogv2-st-earth-accent-2.png (16x16, 1x1)
#    Calm Low-Contrast Earth Decal 2: Shallow Tire-Rut / Soil Ripple & Clover Sprigs
# =============================================================================
def gen_earth_accent_2() -> Path:
    c = Canvas(16, 16)
    E1, E2, E3, E4, E5 = R["earth"][1], R["earth"][2], R["earth"][3], R["earth"][4], R["earth"][5]
    M2, M3, M4 = R["moss"][2], R["moss"][3], R["moss"][4]
    L2, L3, L4 = R["lawn"][2], R["lawn"][3], R["lawn"][4]
    _ = CLEAR

    # Gentle diagonal shallow tire-rut / dry soil ripple + two delicate 3-leaf clover sprigs
    grid = [
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  M4, _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  E3, L4, M3, L3, _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  E3, E2, E1, E2, M2, E3, _,  _,  _,  _],
        [_,  _,  _,  _,  E3, E2, E1, E2, E4, E5, E4, E3, _,  _,  _,  _],
        [_,  _,  _,  E3, E1, E2, E4, E5, E4, E3, E2, E1, E2, _,  _,  _],
        [_,  _,  E2, E1, E4, E5, E4, E3, E2, E1, E2, E4, E4, _,  _,  _],
        [_,  _,  E3, E4, E3, E2, E1, E2, E4, E4, E3, E3, _,  _,  _,  _],
        [_,  _,  _,  M4, L4, E3, E4, E4, E3, _,  _,  _,  _,  _,  _,  _],
        [_,  _,  L3, M2, L3, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  L2, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)
    return c.save("jp-ogv2-st-earth-accent-2.png")


# =============================================================================
# 6. jp-ogv2-st-earth-accent-3.png (16x16, 1x1)
#    Calm Low-Contrast Earth Decal 3: Mossy Flat Stepping Pebble & Tiny Weed Blades
# =============================================================================
def gen_earth_accent_3() -> Path:
    c = Canvas(16, 16)
    E1, E2, E3 = R["earth"][1], R["earth"][2], R["earth"][3]
    S2, S3, S4 = R["stone"][2], R["stone"][3], R["stone"][4]
    F2, F3, F4 = R["flagstone"][2], R["flagstone"][3], R["flagstone"][4]
    M2, M3, M4 = R["moss"][2], R["moss"][3], R["moss"][4]
    L2, L3, L4 = R["lawn"][2], R["lawn"][3], R["lawn"][4]
    ST2 = R["straw"][2]
    _ = CLEAR

    grid = [
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  M4, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  L3, M3, M4, F4, F4, M3, _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  M2, F4, S4, F4, F3, M4, M3, _,  _,  _,  _,  _,  _],
        [_,  _,  _,  E3, F4, F3, S3, F3, F3, M2, L4, _,  _,  _,  _,  _],
        [_,  _,  _,  E2, F3, S3, F3, F2, S2, M3, L3, ST2, _,  _,  _,  _],
        [_,  _,  _,  _,  S2, F2, S2, F2, E2, L2, M2, _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  E2, E1, E2, _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)
    return c.save("jp-ogv2-st-earth-accent-3.png")


def main() -> None:
    outputs = [
        gen_side_stair_r(),
        gen_carport(),
        gen_earth_accent_0(),
        gen_earth_accent_1(),
        gen_earth_accent_2(),
        gen_earth_accent_3(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
