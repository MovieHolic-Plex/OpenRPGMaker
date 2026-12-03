#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) generator for 6 steampunk_city workshop/interior objects.

Generates:
  1. sp-ogv2-furnace.png       (32x32, 2x2)
  2. sp-ogv2-lathe.png         (48x32, 3x2)
  3. sp-ogv2-inn-counter.png   (48x32, 3x2)
  4. sp-ogv2-workbench.png     (48x32, 3x2)
  5. sp-ogv2-terminal.png      (32x32, 2x2)
  6. sp-ogv2-curio-cabinet.png (32x32, 2x2)

All colors strictly come from harness/object-gen-v2/palettes/fable-city.json,
binary alpha (0 or 255), zero #000000 pixels, true 3/4 top-down perspective.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int) -> None:
        """Draw crisp 2-tone opaque ground cast shadow before sprite body."""
        sh_outer = R["asphalt"][0]
        sh_core = R["kuro"][0]
        for y in range(y0, y1 + 1):
            inset = 1 if (y == y0 or y == y1) else 0
            for x in range(x0 + inset, x1 - inset + 1):
                is_edge = (x == x0 + inset or x == x1 - inset or y == y1)
                self.set(x, y, sh_outer if is_edge else sh_core)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out)
        return out


# =============================================================================
# 1. sp-ogv2-furnace.png (32x32, 2x2)
# Victorian steampunk riveted brick-and-cast-iron smelting furnace
# =============================================================================
def gen_furnace() -> Path:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    brick = R["brick"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    wht = R["white"]
    con = R["concrete"]

    # Ground shadow (shifted right/bottom under top-left light)
    c.shadow_under(4, 30, 28, 31)
    c.hline(5, 29, 27, kuro[0])

    # Sloped/beveled 3/4 brick dome & upper kiln hood (y=4..13, ~34% height)
    # Rows widen from y=4 (x=8..23) down to y=13 (x=3..27)
    slope_spans = {
        4: (9, 21),
        5: (7, 23),
        6: (6, 24),
        7: (5, 25),
        8: (5, 25),
        9: (4, 26),
        10: (4, 26),
        11: (3, 27),
        12: (3, 27),
    }
    for y, (x0, x1) in slope_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 4:
                c.set(x, y, brick[0])
                continue
            # Top-left sunlit brick courses on 3/4 sloped crown
            row_band = (y - 4) // 2
            offset = 2 if (row_band % 2) else 0
            is_mortar_h = ((y - 4) % 2 == 0 and y > 5)
            is_mortar_v = ((x + offset) % 4 == 0)
            # Illumination gradient: brighter NW, richer terracotta SE
            dist_nw = (x - x0) * 0.45 + (y - 4) * 0.65
            if is_mortar_h or is_mortar_v:
                col = brick[2] if dist_nw < 5.5 else brick[1]
            else:
                if dist_nw < 3.2:
                    col = brick[6]
                elif dist_nw < 5.8:
                    col = brick[5]
                elif dist_nw < 8.2:
                    col = brick[4]
                else:
                    col = brick[3]
            c.set(x, y, col)
        # Top-left rim highlight on slope edge
        if y in (5, 6, 7, 9):
            c.set(x0 + 1, y, brick[6])

    # Brass chimney stack collar at top-center (x=10..19, y=0..6) in 3/4 oval
    c.hline(11, 18, 0, yel[0])
    c.hline(10, 19, 1, yel[0])
    c.hline(11, 18, 1, yel[4])
    c.set(12, 1, yel[5])
    # Open dark flue seen from 3/4 above with glowing inner heat
    c.hline(10, 19, 2, yel[0])
    c.hline(11, 18, 2, kuro[0])
    c.hline(12, 16, 2, red[1])
    c.set(13, 2, org[2])
    c.set(14, 2, org[3])
    # Brass collar rim & vertical barrel
    c.hline(10, 19, 3, yel[2])
    c.hline(11, 14, 3, yel[5])
    c.hline(15, 17, 3, yel[3])
    for y in (4, 5):
        c.set(10, y, yel[0])
        c.set(11, y, yel[4])
        c.set(12, y, yel[5] if y == 4 else yel[4])
        c.set(13, y, yel[3])
        c.set(14, y, yel[3])
        c.set(15, y, yel[2])
        c.set(16, y, yel[2])
        c.set(17, y, yel[1])
        c.set(18, y, yel[1])
        c.set(19, y, yel[0])
    # Riveted brass flange ring on brick slope (y=6)
    c.hline(9, 20, 6, yel[0])
    c.hline(10, 19, 6, yel[2])
    for rx in (11, 14, 17):
        c.set(rx, 6, yel[5])

    # Copper steam pipe & round brass pressure gauge on top-right (x=21..29, y=5..12)
    # Copper pipe feeding from chimney/dome into gauge
    c.hline(20, 23, 5, org[1])
    c.hline(20, 23, 4, org[4])
    c.set(21, 4, org[5])
    c.vline(29, 8, 15, org[2])
    c.vline(28, 11, 15, org[4])
    # Pressure gauge bezel (x=22..28, y=5..11)
    for gy in range(5, 12):
        for gx in range(22, 29):
            dx = gx - 25
            dy = gy - 8
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                if d2 >= 7:
                    c.set(gx, gy, yel[0] if (dx + dy > 1) else yel[3])
                elif d2 >= 5:
                    c.set(gx, gy, yel[4] if (dx + dy <= 0) else yel[2])
                else:
                    c.set(gx, gy, crm[6] if (dx + dy <= 0) else crm[4])
    # Gauge red needle & center pin
    c.set(25, 8, kuro[1])
    c.set(26, 7, red[3])
    c.set(24, 7, crm[6])
    c.set(23, 6, yel[5])  # specular glint on brass bezel

    # Heavy riveted cast-iron cornice belt (y=13..15, x=2..28) separating 3/4 top from front
    c.hline(2, 28, 13, kuro[0])
    c.hline(3, 27, 13, steel[4])
    c.hline(4, 14, 13, steel[5])
    c.hline(2, 28, 14, kuro[2])
    c.hline(3, 27, 14, kuro[3])
    for rx in (4, 8, 12, 16, 20, 24, 26):
        c.set(rx, 14, steel[5])
        c.set(rx + 1, 14, kuro[1])
    c.hline(2, 28, 15, kuro[0])

    # Vertical front kiln body (x=3..27, y=16..27)
    for y in range(16, 28):
        for x in range(3, 28):
            if x == 3 or x == 27:
                c.set(x, y, kuro[0])
            elif x in (4, 5) or x in (25, 26):
                # Cast-iron corner pilasters with rivets
                shade = kuro[4] if x == 4 else (kuro[3] if x in (5, 25) else kuro[2])
                c.set(x, y, shade)
            else:
                # Brick masonry front
                rb = (y - 16) // 3
                off = 2 if (rb % 2) else 0
                mh = ((y - 16) % 3 == 0)
                mv = ((x + off) % 4 == 0)
                if mh or mv:
                    c.set(x, y, brick[1])
                else:
                    c.set(x, y, brick[4] if x < 12 else (brick[3] if x < 20 else brick[2]))
        # Rivets down the iron pilasters
        if y in (17, 20, 23, 26):
            c.set(4, y, steel[5])
            c.set(25, y, steel[4])

    # Mid-body iron strap band (y=21)
    c.hline(4, 26, 21, kuro[2])
    c.hline(4, 26, 20, kuro[4])

    # Arched cast-iron firebox frame (x=8..22, y=16..26)
    for y in range(16, 27):
        for x in range(8, 23):
            dx = x - 15
            if y == 16 and abs(dx) > 4:
                continue
            if y == 17 and abs(dx) > 6:
                continue
            # Outer iron arch frame (2px thick)
            is_frame = (
                (y == 16 and abs(dx) <= 4)
                or (y == 17 and abs(dx) in (5, 6))
                or (y == 18 and abs(dx) in (6, 7))
                or (y >= 19 and abs(dx) in (6, 7))
                or y == 26
            )
            if is_frame:
                if abs(dx) == 7 or y == 26:
                    c.set(x, y, kuro[0])
                elif dx < 0 and y < 22:
                    c.set(x, y, steel[4])
                else:
                    c.set(x, y, kuro[3])
            elif abs(dx) <= 5 and 17 <= y <= 25:
                # Blazing molten coals & roaring fire core inside!
                heat = (25 - y) * 0.4 + (5 - abs(dx)) * 0.9
                if y >= 24:
                    # Bed of glowing coals
                    col = yel[5] if (x + y) % 3 == 0 else (org[5] if (x % 2 == 0) else red[3])
                elif heat > 5.8:
                    col = wht[6]
                elif heat > 4.6:
                    col = yel[5]
                elif heat > 3.5:
                    col = yel[4]
                elif heat > 2.3:
                    col = org[4]
                else:
                    col = red[3] if (x + y) % 2 == 0 else org[2]
                c.set(x, y, col)

    # Iron grate vertical bars across lower firebox (y=21..25) + brass door latch on right
    for gx in (11, 14, 17, 19):
        for gy in range(21, 26):
            c.set(gx, gy, kuro[1] if gy < 24 else red[1])
    # Brass hinge (left) & latch handle (right)
    c.set(8, 19, yel[4])
    c.set(8, 23, yel[4])
    c.set(21, 21, yel[4])
    c.set(22, 21, yel[5])
    c.set(22, 22, yel[2])

    # Protruding 3/4 cast-iron ash tray lip in front of firebox (x=7..23, y=26..28)
    c.hline(7, 23, 26, kuro[1])
    c.hline(8, 22, 26, steel[3])
    # Warm orange firelight spilled onto ash pan + grey coal ash
    c.hline(10, 20, 26, org[3])
    c.hline(12, 18, 26, org[4])
    c.set(10, 27, con[4])
    c.set(11, 27, con[3])
    c.set(19, 27, con[3])
    c.hline(7, 23, 27, kuro[3])
    c.hline(11, 19, 27, org[2])
    c.hline(7, 23, 28, kuro[0])

    # Sturdy corner cast-iron feet (y=28..30)
    c.rect(3, 28, 6, 29, kuro[2])
    c.set(4, 28, steel[4])
    c.hline(3, 6, 30, kuro[0])
    c.rect(24, 28, 27, 29, kuro[1])
    c.set(25, 28, kuro[3])
    c.hline(24, 27, 30, kuro[0])

    return c.save("sp-ogv2-furnace.png")


# =============================================================================
# 2. sp-ogv2-lathe.png (48x32, 3x2)
# Industrial brass-and-cast-iron metal lathe in true 3/4 view
# =============================================================================
def gen_lathe() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    ibu = R["ibushi"]

    # Ground shadow under both A-frame legs & chip bed
    c.shadow_under(4, 45, 27, 31)
    # Open floor gap slightly lighter between legs on upper shadow row for A-frame silhouette
    for x in range(16, 33):
        c.set(x, 27, (0, 0, 0, 0))
    c.shadow_under(5, 16, 27, 31)
    c.shadow_under(32, 45, 27, 31)
    c.hline(14, 34, 29, kuro[0])
    c.hline(15, 33, 30, R["asphalt"][0])

    # Flared Victorian cast-iron A-frame pedestal legs (left: x=6..14, right: x=33..41, y=19..29)
    for base_x in (6, 33):
        for y in range(19, 30):
            spread = (y - 19) // 4
            lx0 = base_x - spread
            lx1 = base_x + 8 + spread
            for x in range(lx0, lx1 + 1):
                # Hollow arched cutout in middle of pedestal leg (y=23..28)
                mid = x - (base_x + 4)
                if y >= 23 and abs(mid) <= 1:
                    continue
                if x == lx0 or x == lx1 or y == 29:
                    c.set(x, y, kuro[0])
                elif x == lx0 + 1:
                    c.set(x, y, steel[4] if y < 25 else kuro[4])
                elif abs(mid) == 2 and y >= 23:
                    c.set(x, y, kuro[1])
                else:
                    c.set(x, y, kuro[3] if x < base_x + 5 else kuro[2])
        # Flanged iron foot pads
        c.hline(base_x - 2, base_x + 1, 29, kuro[2])
        c.hline(base_x + 7, base_x + 10, 29, kuro[2])
        c.hline(base_x - 2, base_x + 1, 30, kuro[0])
        c.hline(base_x + 7, base_x + 10, 30, kuro[0])

    # Lower iron tie-bar & brass treadle rod connecting legs (y=25..26, x=13..35)
    c.hline(13, 35, 25, steel[3])
    c.hline(13, 35, 26, kuro[0])

    # 3/4 Swarf / Chip Pan Tray (x=4..43, y=17..20)
    c.hline(4, 43, 17, kuro[1])
    c.hline(3, 44, 18, kuro[0])
    c.hline(4, 43, 18, steel[4])
    c.hline(4, 43, 19, kuro[3])
    c.hline(3, 44, 20, kuro[0])
    # Tiny curled copper/brass metal shavings in the chip pan!
    for sx, col in ((19, org[4]), (21, yel[4]), (26, org[5]), (29, yel[3]), (31, org[3])):
        c.set(sx, 18, col)

    # =========================================================================
    # TRUE 3/4 SUNLIT TWIN CAST-IRON BED WAYS / RAILS (x=5..42, y=10..17)
    # Broad horizontal top plane clearly visible from above!
    # =========================================================================
    # Rear precision V-way rail (y=10..11)
    c.hline(5, 42, 9, kuro[0])
    c.hline(5, 42, 10, steel[6])   # bright sunlit precision ground steel top!
    c.hline(5, 42, 11, steel[4])
    # Recessed dark bed gap & cross-webbing seen from 3/4 above (y=12..13)
    c.hline(5, 42, 12, kuro[1])
    c.hline(5, 42, 13, kuro[2])
    for wx in range(16, 38, 4):
        c.set(wx, 12, kuro[3])
        c.set(wx, 13, kuro[3])
    # Front precision V-way rail (y=14..15)
    c.hline(5, 42, 14, steel[6])   # sunlit top of front rail!
    c.hline(5, 42, 15, steel[3])
    # Vertical front apron of lathe bed + gleaming brass leadscrew (y=16..17)
    c.hline(5, 42, 16, kuro[2])
    for lx in range(15, 41):
        c.set(lx, 16, yel[4] if (lx % 2 == 0) else yel[2])  # threaded brass leadscrew!
    c.hline(5, 42, 17, kuro[0])

    # =========================================================================
    # LEFT: Headstock Housing, Brass Change Gears & Pulley Wheel (x=2..17, y=2..16)
    # =========================================================================
    # 3/4 Headstock sunlit top cover (x=5..15, y=3..7)
    c.hline(6, 14, 2, kuro[0])
    c.rect(5, 3, 15, 7, kuro[4])
    c.hline(6, 14, 3, steel[5])    # top-left sunlit bevel
    c.hline(6, 14, 4, ibu[5])
    c.hline(6, 14, 5, ibu[4])
    c.hline(5, 15, 7, steel[4])    # front lip of top casting
    c.vline(5, 3, 15, kuro[0])
    c.vline(15, 3, 15, kuro[0])
    # Headstock front face (x=6..14, y=8..15)
    c.rect(6, 8, 14, 15, kuro[3])
    c.hline(6, 14, 15, kuro[0])
    # Brass sight-glass oiler cup on very top of headstock (x=9..11, y=0..2)
    c.set(10, 0, yel[4])
    c.hline(9, 11, 1, yel[5])
    c.set(10, 1, org[4])
    c.hline(9, 11, 2, yel[2])

    # Exposed meshing Victorian brass gears on headstock left/front!
    # Large upper-left brass gear (center 5, 7, r=3.5)
    for gy in range(3, 12):
        for gx in range(1, 10):
            dx, dy = gx - 5, gy - 7
            d2 = dx * dx + dy * dy
            if d2 <= 13:
                is_tooth = d2 >= 9 and ((gx + gy) % 2 == 0)
                if d2 >= 10 and not is_tooth:
                    continue
                if d2 >= 9:
                    c.set(gx, gy, yel[0] if dx + dy > 1 else yel[4])
                elif d2 <= 2:
                    c.set(gx, gy, steel[5] if dx <= 0 else kuro[1])
                else:
                    c.set(gx, gy, yel[5] if (dx + dy < 0) else (yel[3] if dy <= 1 else yel[2]))
    # Smaller meshing lower brass gear (center 9, 12, r=2.6)
    for gy in range(9, 16):
        for gx in range(6, 13):
            dx, dy = gx - 9, gy - 12
            d2 = dx * dx + dy * dy
            if d2 <= 7:
                if d2 >= 5:
                    c.set(gx, gy, yel[0] if (gx + gy) % 2 else yel[4])
                elif d2 == 0:
                    c.set(gx, gy, kuro[1])
                else:
                    c.set(gx, gy, yel[5] if dx + dy <= 0 else yel[2])
    # Brass inspection plate & rivets on headstock front
    c.rect(12, 9, 14, 11, yel[3])
    c.set(12, 9, yel[5])

    # Heavy 3-jaw steel chuck on right side of headstock (x=15..18, y=6..14)
    c.rect(15, 6, 18, 14, steel[3])
    c.hline(15, 18, 6, kuro[0])
    c.hline(15, 18, 14, kuro[0])
    c.vline(18, 6, 14, kuro[1])
    c.hline(16, 17, 7, steel[6])   # top jaw highlight
    c.hline(16, 17, 8, steel[5])
    c.hline(16, 17, 10, kuro[2])
    c.hline(16, 17, 12, steel[4])  # bottom jaw

    # =========================================================================
    # CENTER: Glowing Burnished Copper Workpiece & 3/4 Tool Carriage (x=19..34)
    # =========================================================================
    # Cylindrical copper/bronze workpiece spinning on axis (x=19..33, y=8..12)
    c.hline(19, 33, 8, org[1])
    c.hline(19, 33, 9, org[5])     # sunlit upper cylinder highlight
    c.hline(21, 28, 9, yel[5])     # hot freshly-turned copper gleam!
    c.set(24, 9, wht[6])           # bright cutting point spark!
    c.hline(19, 33, 10, org[4])
    c.hline(19, 33, 11, org[3])
    c.hline(19, 33, 12, org[1])
    # Turned stepped shoulder detail on copper shaft
    c.vline(29, 8, 12, org[2])
    c.vline(30, 9, 11, org[5])

    # 3/4 Cross-slide Carriage & Tool Post (x=22..29, y=10..19)
    # Tool post & HSS cutter bit engaging the copper shaft at (24, 10)
    c.rect(23, 11, 27, 14, steel[4])
    c.set(24, 10, steel[6])        # cutting tool tip
    c.set(25, 11, yel[4])          # brass clamping bolt
    # Saddle top spanning across the bed ways
    c.rect(22, 13, 29, 15, ibu[4])
    c.hline(22, 29, 13, steel[5])
    c.vline(22, 12, 18, kuro[0])
    c.vline(29, 12, 18, kuro[0])
    # Carriage apron hanging in front of bed with twin brass handwheels!
    c.rect(22, 16, 29, 19, kuro[3])
    c.hline(22, 29, 19, kuro[0])
    # Left brass traverse handwheel (x=23..25, y=17..19)
    c.rect(23, 17, 25, 19, yel[3])
    c.set(23, 17, yel[5])
    c.set(24, 18, kuro[1])
    # Right cross-feed brass crank jutting forward (x=27..28, y=16..18)
    c.set(27, 16, yel[5])
    c.set(28, 17, yel[4])
    c.set(28, 18, yel[2])

    # =========================================================================
    # RIGHT: 3/4 Tailstock & Spoked Brass Handwheel Crank (x=34..46, y=5..15)
    # =========================================================================
    # Live center & steel quill barrel extending left into copper workpiece (x=33..36, y=9..11)
    c.set(33, 10, steel[6])
    c.hline(34, 36, 9, steel[5])
    c.hline(34, 36, 10, steel[3])
    c.hline(34, 36, 11, kuro[1])
    # Tailstock 3/4 casting (top plane y=5..8, front y=9..15, x=36..42)
    c.hline(37, 41, 4, kuro[0])
    c.rect(36, 5, 42, 8, ibu[4])
    c.hline(37, 41, 5, steel[6])   # sunlit 3/4 top of tailstock!
    c.hline(37, 41, 6, steel[4])
    c.set(39, 4, yel[4])           # brass quill-lock lever on top
    c.set(40, 3, yel[5])
    c.rect(36, 9, 42, 14, kuro[3])
    c.vline(36, 5, 14, kuro[0])
    c.vline(42, 5, 14, kuro[0])
    c.hline(36, 42, 15, kuro[0])

    # Spoked brass tailstock handwheel crank on right end (x=43..46, y=6..13)
    c.hline(42, 43, 9, steel[4])
    for gy in range(6, 14):
        for gx in range(43, 47):
            dx, dy = gx - 44.5, gy - 9.5
            d2 = dx * dx + dy * dy
            if 2.2 <= d2 <= 11.5:
                c.set(gx, gy, yel[5] if (dx + dy < 0) else (yel[3] if dy < 1.5 else yel[0]))
            elif d2 < 2.2:
                c.set(gx, gy, yel[4])
    # Protruding crank handle knob on right
    c.set(46, 10, yel[5])
    c.set(47, 10, yel[2])

    return c.save("sp-ogv2-lathe.png")


# =============================================================================
# 3. sp-ogv2-inn-counter.png (48x32, 3x2)
# Ornate Victorian tavern/inn mahogany counter in 3/4 view
# =============================================================================
def gen_inn_counter() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    dw = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    wht = R["white"]
    nav = R["navy"]
    ink = R["ink"]

    # Ground shadow (shifted bottom-right)
    c.shadow_under(3, 46, 28, 31)

    # =========================================================================
    # BROAD SUNLIT 3/4 POLISHED MAHOGANY COUNTERTOP (x=2..45, y=4..15 = 37.5% H!)
    # =========================================================================
    c.hline(3, 44, 4, dw[0])
    for y in range(5, 15):
        c.set(2, y, dw[0])
        c.set(45, y, dw[0])
        for x in range(3, 45):
            # Rich horizontal mahogany planks with polished diagonal specular sheen
            plank = (y - 5) // 3
            is_seam = ((y - 5) % 3 == 0 and y > 5)
            sheen = (x + y * 2)
            if is_seam:
                col = cha[3] if x < 30 else cha[2]
            elif y == 5:
                col = cha[6] if x < 34 else cha[5]
            elif 22 <= sheen <= 26 or 50 <= sheen <= 53:
                col = cha[7] if y < 11 else cha[6]  # specular varnish gleam!
            else:
                base = 5 if (plank % 2 == 0) else 4
                if x < 16 and y < 11:
                    base += 1  # warm pool from oil lamp + top-left sunlight
                col = cha[min(6, base)]
            c.set(x, y, col)
    # Molded overhanging bullnose front edge of countertop + inlaid brass trim strip (y=14..16)
    c.hline(2, 45, 14, cha[6])
    c.hline(4, 24, 14, cha[7])
    c.hline(2, 45, 15, yel[3])     # Victorian brass edge inlay!
    for bx in range(4, 44, 4):
        c.set(bx, 15, yel[5])
    c.hline(2, 45, 16, dw[0])      # crisp overhang shadow under bullnose

    # =========================================================================
    # VERTICAL CARVED MAHOGANY WAINSCOTING & BRASS FOOT-RAIL (x=3..44, y=17..28)
    # =========================================================================
    c.rect(3, 17, 44, 28, dw[2])
    c.vline(3, 17, 28, dw[0])
    c.vline(44, 17, 28, dw[0])
    c.hline(4, 43, 17, dw[1])      # shadow right under counter lip

    # Four fluted mahogany pilasters with brass corbel caps (x=4..5, 16..17, 30..31, 42..43)
    for px in (4, 16, 30, 42):
        c.vline(px, 18, 27, cha[4])
        c.vline(px + 1, 18, 27, dw[3])
        c.set(px, 18, yel[4])      # brass corbel accent under counter overhang
        c.set(px + 1, 18, yel[2])

    # Three ornate recessed Victorian panels (x=7..14, x=19..28, x=33..40, y=18..25)
    for (px0, px1) in ((7, 14), (19, 28), (33, 40)):
        # Outer sunken shadow (top/left dark, bottom/right lighter wood bevel)
        c.hline(px0, px1, 18, dw[1])
        c.vline(px0, 18, 25, dw[1])
        c.hline(px0, px1, 25, cha[4])
        c.vline(px1, 18, 25, cha[4])
        # Raised inner fielded panel
        c.rect(px0 + 1, 19, px1 - 1, 24, cha[3])
        c.hline(px0 + 1, px1 - 1, 19, cha[5])
        c.vline(px0 + 1, 19, 24, cha[4])
        # Brass diamond rosette in panel center
        mx = (px0 + px1) // 2
        c.set(mx, 21, yel[5])
        c.set(mx + 1, 21, yel[3])
        c.set(mx, 22, yel[3])
        c.set(mx + 1, 22, dw[1])

    # Dark molded plinth base (y=27..28)
    c.hline(3, 44, 27, dw[1])
    c.hline(3, 44, 28, dw[0])

    # Gleaming horizontal Victorian brass foot-rail mounted on brackets (y=26..27, x=4..43)
    c.hline(5, 42, 26, yel[4])
    c.hline(7, 26, 26, yel[5])
    c.hline(5, 42, 27, yel[1])
    for brx in (6, 17, 30, 41):
        c.set(brx, 25, yel[2])
        c.set(brx, 26, yel[5])
        c.set(brx, 27, yel[3])

    # =========================================================================
    # COUNTERTOP PROPS: Oil Lamp, Open Guest Ledger, Inkwell+Quill, Brass Bell
    # =========================================================================
    # 1) Glowing Victorian Brass Oil Lamp on left (x=6..12, y=1..11)
    # Warm glow halo on mahogany around lamp base
    for gx in range(5, 15):
        for gy in range(8, 13):
            if abs(gx - 9) + abs(gy - 10) <= 4:
                c.set(gx, gy, ced[5] if abs(gx - 9) <= 2 else cha[6])
    # Brass pedestal foot & reservoir bowl (y=8..11)
    c.hline(7, 11, 11, dw[1])
    c.hline(7, 11, 10, yel[3])
    c.set(8, 10, yel[5])
    c.hline(6, 12, 9, yel[2])
    c.hline(7, 11, 8, yel[4])
    c.set(8, 8, yel[5])
    # Glass chimney & bright flickering amber/white flame (y=1..7)
    c.hline(8, 10, 1, org[2])
    c.hline(7, 11, 2, org[3])
    c.set(9, 2, yel[4])
    for ly in range(3, 8):
        c.set(7, ly, org[3])
        c.set(8, ly, yel[5] if ly >= 4 else org[4])
        c.set(9, ly, wht[6] if ly in (5, 6) else yel[5])
        c.set(10, ly, yel[4] if ly >= 5 else org[4])
        c.set(11, ly, org[2])

    # 2) Open Leather-Bound Guest Ledger in center (x=17..29, y=5..12)
    c.rect(17, 6, 29, 12, dw[1])       # dark leather cover + drop shadow
    c.rect(17, 5, 28, 11, red[1])      # maroon leather binding rim
    # Left & right open cream parchment pages
    c.rect(18, 6, 22, 10, crm[6])
    c.rect(24, 6, 27, 10, crm[5])
    c.vline(23, 6, 10, crm[2])         # center spine crease
    # Tiny handwritten guest names (ink lines)
    for py in (7, 9):
        c.hline(19, 21, py, ink[2])
        c.hline(25, 26, py, ink[2])
    # Red silk bookmark ribbon hanging over front page edge
    c.vline(23, 10, 13, red[3])
    c.set(23, 13, red[4])

    # 3) Glass Inkwell & Feather Quill (x=31..35, y=4..10)
    c.rect(31, 8, 33, 10, nav[1])
    c.set(31, 8, nav[4])
    c.set(32, 8, yel[4])               # brass inkwell collar
    # Angled white feather quill rising top-right
    c.set(32, 7, yel[3])
    c.set(33, 6, crm[5])
    c.set(34, 5, wht[6])
    c.set(35, 4, wht[6])
    c.set(34, 6, crm[4])

    # 4) Polished Dome Brass Service Bell on right (x=37..42, y=6..11)
    c.hline(37, 42, 11, dw[1])         # dark base ring + shadow
    c.hline(37, 41, 10, dw[2])
    c.hline(37, 41, 9, yel[3])
    c.hline(38, 40, 8, yel[4])
    c.set(38, 8, yel[5])
    c.set(38, 9, wht[6])               # crisp specular glint on dome!
    c.set(39, 7, yel[5])               # top striker button

    return c.save("sp-ogv2-inn-counter.png")


# =============================================================================
# 4. sp-ogv2-workbench.png (48x32, 3x2)
# Master clockmaker/engineer wooden workbench in 3/4 view
# =============================================================================
def gen_workbench() -> Path:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    wood = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    cw = R["coolwhite"]
    wht = R["white"]

    # Ground shadow under 4 legs & lower tool shelf
    c.shadow_under(3, 46, 28, 31)

    # =========================================================================
    # LOWER RECESSED TOOL SHELF, LEGS & PROPS (y=17..30)
    # =========================================================================
    # Back legs (partially visible behind shelf)
    c.rect(6, 21, 8, 26, wood[1])
    c.rect(38, 21, 40, 26, wood[1])

    # Recessed lower wooden slat shelf (x=5..41, y=23..27) seen in 3/4!
    c.rect(5, 23, 41, 26, wood[2])
    c.hline(5, 41, 23, wood[3])
    c.hline(5, 41, 25, wood[1])        # slat seam
    c.hline(5, 41, 27, dw[0])

    # Props sitting on the lower shelf (y=21..26):
    # (a) Red painted steel mechanic toolbox (x=9..17, y=21..25)
    c.rect(9, 22, 17, 25, red[2])
    c.hline(9, 17, 22, red[4])         # sunlit top lid of toolbox
    c.vline(17, 22, 25, red[0])
    c.set(13, 23, steel[5])            # steel latch clasp
    c.hline(12, 14, 21, kuro[2])       # handle
    # (b) Long-spout copper/brass oil can (x=21..26, y=21..25)
    c.rect(21, 23, 24, 25, org[3])
    c.set(22, 23, yel[4])
    c.set(22, 22, org[5])
    c.set(24, 22, yel[4])              # angled spout
    c.set(25, 21, yel[5])
    # (c) Coiled copper wire & spare iron gear on right of shelf (x=29..36, y=22..25)
    c.rect(29, 23, 33, 25, org[2])
    c.hline(30, 32, 23, org[4])
    c.rect(35, 23, 37, 25, steel[3])
    c.set(36, 23, steel[5])

    # Front timber apron with two wide clockmaker tool drawers (x=5..41, y=17..21)
    c.rect(5, 17, 41, 21, wood[3])
    c.hline(5, 41, 17, wood[1])        # shadow under tabletop overhang
    c.hline(5, 41, 21, wood[0])
    # Left drawer (x=7..21, y=18..20) & Right drawer (x=23..37, y=18..20)
    for (dx0, dx1) in ((7, 21), (23, 37)):
        c.rect(dx0, 18, dx1, 20, wood[4])
        c.hline(dx0, dx1, 20, wood[2])
        c.vline(dx1, 18, 20, wood[1])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 19, yel[4])  # brass cup pull
        c.set(mx, 19, yel[5])

    # Sturdy front square oak legs (left: x=3..6, right: x=40..43, y=17..29)
    for lx in (3, 40):
        c.rect(lx, 17, lx + 3, 29, wood[3])
        c.vline(lx, 17, 29, wood[0])
        c.vline(lx + 1, 17, 28, wood[5])
        c.vline(lx + 3, 17, 29, wood[1])
        c.hline(lx, lx + 3, 29, wood[0])

    # =========================================================================
    # BROAD SCRATCHED TIMBER TABLETOP IN 3/4 VIEW (x=2..44, y=3..16 = 40%+ H!)
    # =========================================================================
    # Raised wooden backstop rail along north edge (x=2..44, y=2..4) preventing cogs rolling off
    c.hline(3, 43, 2, wood[0])
    c.hline(2, 44, 3, ced[5])
    c.hline(2, 44, 4, wood[3])
    c.vline(2, 3, 16, wood[0])
    c.vline(44, 3, 16, wood[0])

    # Thick butcher-block timber planks (y=5..14)
    for y in range(5, 15):
        for x in range(3, 44):
            plank = (y - 5) // 3
            is_seam = ((y - 5) % 3 == 0 and y > 5)
            if is_seam:
                col = wood[4]
            else:
                # Warm sunlit oak/cedar planks
                if (x + plank * 7) % 13 == 0:
                    col = wood[5]      # wood knot / dark scratch
                elif x < 26 and y < 11:
                    col = ced[5] if plank % 2 == 0 else ced[4]
                else:
                    col = ced[4] if plank % 2 == 0 else wood[6]
            c.set(x, y, col)

    # Scratches, bench-dog peg holes & oil stain on timber surface
    c.hline(21, 24, 12, wood[3])
    c.set(22, 13, wood[3])
    for dhx in (5, 34):
        c.set(dhx, 13, wood[1])        # square bench-dog hole

    # Thick front slab edge of butcher-block tabletop (y=15..16)
    c.hline(2, 44, 15, wood[5])
    c.hline(3, 25, 15, ced[5])
    c.hline(2, 44, 16, wood[0])

    # =========================================================================
    # RICH WORKSHOP PROPS ON TOP: Blueprint, Brass Cogs, Calipers, Heavy Iron Vise
    # =========================================================================
    # 1) Unrolled Technical Clockwork Blueprint (x=6..20, y=5..13)
    c.rect(6, 6, 20, 13, blu[1])       # shadow/edge
    c.rect(6, 5, 19, 12, blu[3])       # cyan-blue blueprint sheet
    c.vline(6, 5, 12, blu[5])          # curled left roll highlight!
    c.vline(7, 5, 12, blu[2])
    c.vline(19, 5, 12, cw[4])          # crisp white border margin
    c.hline(7, 19, 5, cw[4])
    c.hline(7, 19, 12, blu[4])
    # Schematic white gear circle & crosshairs drawn on blueprint!
    for (bx, by) in ((11, 7), (12, 7), (13, 7), (10, 8), (14, 8), (10, 9), (14, 9), (11, 10), (12, 10), (13, 10)):
        c.set(bx, by, cw[5])
    c.set(12, 8, wht[6])
    c.hline(16, 17, 7, cw[5])
    c.hline(16, 17, 9, cw[4])
    # Brass paperweight holding top-right corner of blueprint
    c.set(18, 6, yel[5])
    c.set(18, 7, yel[2])

    # 2) Interlocking Brass Clockwork Cogs (x=22..31, y=5..11)
    # Large brass cog (center 25, 8)
    for gy in range(5, 12):
        for gx in range(22, 29):
            dx, dy = gx - 25, gy - 8
            d2 = dx * dx + dy * dy
            if d2 <= 9:
                if d2 >= 6 and (gx + gy) % 2 == 1:
                    continue
                if d2 == 0:
                    c.set(gx, gy, wood[3])  # center bore hole showing wood!
                elif d2 >= 6:
                    c.set(gx, gy, yel[2] if dx + dy > 0 else yel[4])
                else:
                    c.set(gx, gy, yel[5] if dx + dy <= 0 else yel[3])
    # Smaller brass pinion cog (x=29..32, y=9..12)
    c.rect(29, 9, 31, 11, yel[4])
    c.set(29, 9, yel[5])
    c.set(30, 10, wood[2])
    c.set(31, 11, yel[2])

    # 3) Steel Dividers / Calipers & Screwdriver (x=31..37, y=5..12)
    # V-shaped steel calipers (pivot at 34, 5; legs to 32, 9 and 36, 9)
    c.set(34, 5, yel[5])               # brass pivot joint
    c.set(33, 6, steel[6])
    c.set(33, 7, steel[5])
    c.set(32, 8, steel[4])
    c.set(35, 6, steel[5])
    c.set(35, 7, steel[4])
    c.set(36, 8, steel[3])
    # Red-handled clockmaker screwdriver (x=25..31, y=12..13)
    c.hline(25, 27, 13, red[3])
    c.set(26, 13, red[4])
    c.hline(28, 31, 13, steel[5])

    # 4) Heavy Cast-Iron & Steel Bench Vise Clamped to Front-Right Corner (x=36..46, y=9..20)
    # Fixed rear jaw bolted onto tabletop (x=37..42, y=9..13)
    c.rect(37, 9, 42, 13, kuro[3])
    c.hline(37, 42, 9, kuro[0])
    c.hline(38, 41, 10, steel[6])      # hardened steel jaw face!
    c.vline(37, 9, 13, kuro[0])
    c.vline(42, 9, 13, kuro[0])
    # Clamped brass bar stock held in the vise jaws (x=36..43, y=12)
    c.hline(36, 43, 12, yel[4])
    c.set(37, 12, yel[5])
    # Movable front jaw & heavy cast-iron slide overhanging front edge (x=37..43, y=13..18)
    c.rect(37, 13, 43, 18, kuro[4])
    c.hline(38, 42, 13, steel[6])      # front steel jaw top!
    c.hline(38, 42, 14, steel[4])
    c.vline(37, 13, 18, kuro[0])
    c.vline(43, 13, 18, kuro[0])
    c.hline(37, 43, 18, kuro[0])
    # Vise lead-screw hub & diagonal steel T-bar handle protruding front-right (x=38..46, y=16..20)
    c.rect(39, 16, 41, 18, steel[4])
    c.set(40, 16, yel[4])
    # Angled T-bar lever with brass end-knobs
    c.set(38, 19, yel[4])
    c.set(39, 18, steel[5])
    c.set(40, 17, steel[6])
    c.set(41, 17, steel[5])
    c.set(42, 16, steel[5])
    c.set(44, 15, steel[5])
    c.set(45, 15, yel[5])
    c.set(46, 15, yel[2])

    return c.save("sp-ogv2-workbench.png")


# =============================================================================
# 5. sp-ogv2-terminal.png (32x32, 2x2)
# Steampunk brass-and-mahogany telegraph / aether punch-card terminal
# =============================================================================
def gen_terminal() -> Path:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cha = R["cha"]
    dw = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    ink = R["ink"]

    # Ground shadow
    c.shadow_under(4, 29, 28, 31)

    # =========================================================================
    # LOWER RIVETED CAST-IRON CABINET (x=4..26, y=18..29)
    # =========================================================================
    c.rect(4, 18, 26, 29, kuro[3])
    c.vline(4, 18, 29, kuro[0])
    c.vline(26, 18, 29, kuro[0])
    c.hline(4, 26, 29, kuro[0])
    c.hline(5, 25, 18, kuro[1])        # shadow under overhanging console desk!

    # Iron corner straps with bright steel rivets
    for y in range(19, 29):
        c.set(5, y, kuro[4])
        c.set(25, y, kuro[2])
        if y in (20, 23, 26):
            c.set(5, y, steel[5])
            c.set(25, y, steel[4])

    # Left bay: Warm inner aether-boiler glow peeking through brass louvers (x=7..13, y=20..27)
    c.rect(7, 20, 13, 27, kuro[1])
    for ly in (21, 23, 25):
        c.hline(8, 12, ly, yel[3])
        c.hline(8, 10, ly, yel[4])
        c.hline(9, 11, ly + 1, org[3] if ly == 23 else org[2])

    # Right bay: Riveted iron access hatch with brass hand-wheel latch (x=15..23, y=20..27)
    c.rect(15, 20, 23, 27, kuro[2])
    c.hline(15, 23, 20, steel[3])
    c.vline(15, 20, 27, steel[3])
    c.hline(15, 23, 27, kuro[0])
    c.vline(23, 20, 27, kuro[0])
    # Brass valve/latch wheel on door
    c.rect(18, 22, 20, 24, yel[3])
    c.set(18, 22, yel[5])
    c.set(19, 23, kuro[1])
    c.set(20, 24, yel[2])

    # Splayed cast-iron feet (y=28..30)
    c.rect(3, 28, 6, 30, kuro[2])
    c.set(4, 28, steel[4])
    c.hline(3, 6, 30, kuro[0])
    c.rect(24, 28, 27, 30, kuro[1])
    c.hline(24, 27, 30, kuro[0])

    # =========================================================================
    # SLANTED 3/4 BRASS & MAHOGANY CONSOLE DESK (x=2..27, y=8..17, ~32% height!)
    # =========================================================================
    for y in range(8, 18):
        # Desk widens slightly as it slopes forward toward the operator
        x0 = 3 if y < 11 else 2
        x1 = 26 if y < 11 else 27
        c.set(x0, y, dw[0])
        c.set(x1, y, dw[0])
        # Polished mahogany side cheeks (2px wide on each side)
        c.set(x0 + 1, y, cha[6] if y < 13 else cha[5])
        c.set(x0 + 2, y, cha[4])
        c.set(x1 - 2, y, cha[4])
        c.set(x1 - 1, y, cha[3])
        # Brushed Victorian brass console deck inside!
        for x in range(x0 + 3, x1 - 2):
            c.set(x, y, yel[3] if (x + y < 28) else yel[2])
    # Front mahogany & brass lip of slanted console desk (y=17)
    c.hline(2, 27, 16, cha[5])
    c.hline(4, 25, 16, yel[4])
    c.hline(2, 27, 17, dw[0])

    # Cream Aether Punch-Card sticking out of brass reader slot (x=6..14, y=8..11)
    c.hline(6, 15, 11, kuro[0])        # punch-card reader slot!
    c.rect(7, 8, 14, 10, crm[6])
    c.vline(14, 8, 10, crm[4])
    # Tiny punched binary data holes on the card
    for (hx, hy) in ((8, 9), (10, 8), (11, 9), (13, 9), (9, 10), (12, 10)):
        c.set(hx, hy, ink[1])

    # Staggered Ivory Typewriter / Telegraph Keys in recessed dark key-well (x=5..21, y=12..15)
    c.rect(5, 12, 21, 15, kuro[0])
    for kx in range(6, 21, 2):
        c.set(kx, 12, wht[6])
        c.set(kx, 13, crm[4])
    for kx in range(7, 21, 2):
        c.set(kx, 14, wht[6])
        c.set(kx, 15, crm[5])

    # Brass Morse telegraph tapper lever on right side of desk (x=22..24, y=12..15)
    c.set(23, 12, yel[5])
    c.set(23, 13, yel[4])
    c.rect(22, 14, 24, 15, dw[2])      # ebonite tapper knob
    c.set(23, 14, cha[5])

    # =========================================================================
    # TOP: GLOWING AMBER VACUUM TUBES, OSCILLOSCOPE DIAL & COILED COPPER TUBES
    # =========================================================================
    # Mahogany & brass hooded upper turret (x=5..23, y=2..8)
    c.hline(6, 22, 2, dw[0])
    c.rect(5, 3, 23, 8, cha[3])
    c.hline(6, 22, 3, cha[6])          # sunlit 3/4 top rim of turret!
    c.hline(6, 22, 4, cha[5])
    c.vline(5, 3, 8, dw[0])
    c.vline(23, 3, 8, dw[0])

    # Two glowing amber glass vacuum tubes rising on top-left (x=6..9 and x=10..13, y=0..6)
    for tx in (6, 10):
        c.hline(tx + 1, tx + 2, 0, yel[3])      # brass top cap
        c.set(tx + 1, 0, yel[5])
        for ty in range(1, 6):
            c.set(tx, ty, org[2])
            c.set(tx + 1, ty, wht[6] if ty in (2, 3) else yel[5])   # hot filament!
            c.set(tx + 2, ty, yel[4] if ty in (2, 3) else org[4])
            c.set(tx + 3, ty, org[1])
        c.hline(tx, tx + 3, 6, yel[3])          # brass socket collar
        c.set(tx + 1, 6, yel[5])

    # Large round amber-lit vacuum dial / aether readout (x=15..22, y=1..8)
    for dy in range(1, 9):
        for dx in range(15, 23):
            ox, oy = dx - 18.5, dy - 4.5
            d2 = ox * ox + oy * oy
            if d2 <= 13.5:
                if d2 >= 9.0:
                    c.set(dx, dy, yel[0] if (ox + oy > 1) else yel[4])
                elif d2 >= 6.2:
                    c.set(dx, dy, yel[5] if (ox + oy < 0) else yel[2])
                else:
                    # Glowing amber cathode face with bright waveform!
                    is_wave = (dy == 4 and dx in (17, 20)) or (dy == 3 and dx == 18) or (dy == 5 and dx == 19)
                    c.set(dx, dy, wht[6] if is_wave else (yel[4] if d2 < 2.5 else org[3]))
    c.set(16, 2, wht[6])               # glass bezel glint

    # Coiled copper aether pressure tubes looping down the right side (x=24..29, y=4..22)
    c.hline(23, 27, 4, org[4])
    c.set(25, 4, org[5])
    c.hline(23, 28, 5, org[2])
    for cy in range(6, 22):
        # Helical copper coil loops!
        loop = (cy % 3)
        if loop == 0:
            c.set(26, cy, org[2])
            c.set(27, cy, org[5])
            c.set(28, cy, org[4])
            c.set(29, cy, org[1])
        elif loop == 1:
            c.set(25, cy, org[3])
            c.set(26, cy, yel[4])
            c.set(27, cy, org[3])
            c.set(28, cy, org[1])
        else:
            c.set(26, cy, org[1])
            c.set(27, cy, org[2])
    # Brass fitting entering lower iron cabinet at y=22
    c.rect(25, 21, 27, 22, yel[3])
    c.set(26, 21, yel[5])

    return c.save("sp-ogv2-terminal.png")


# =============================================================================
# 6. sp-ogv2-curio-cabinet.png (32x32, 2x2)
# Victorian mahogany glass curio cabinet in 3/4 view
# =============================================================================
def gen_curio_cabinet() -> Path:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    dw = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    gls = R["glass"]
    teal = R["teal"]
    red = R["red"]
    fol = R["foliage"]
    nav = R["navy"]
    crm = R["cream"]
    wht = R["white"]
    ink = R["ink"]

    # Ground shadow under bracket feet & arched apron
    c.shadow_under(4, 29, 28, 31)

    # =========================================================================
    # SUNLIT 3/4 BEVELED MAHOGANY CORNICE TOP (x=2..28, y=1..9 = ~30% height!)
    # =========================================================================
    # Stepped Victorian crown crest at rear-top (x=8..22, y=1..2)
    c.hline(9, 21, 1, dw[0])
    c.hline(8, 22, 2, cha[5])
    c.set(15, 1, yel[5])               # central brass finial ornament!
    c.set(15, 2, yel[4])
    c.set(7, 2, yel[4])                # corner brass finials
    c.set(23, 2, yel[3])

    # Broad sunlit 3/4 beveled mahogany top plane (x=3..27, y=3..7)
    for y in range(3, 8):
        x0 = 4 if y == 3 else 3
        x1 = 26 if y == 3 else 27
        c.set(x0, y, dw[0])
        c.set(x1, y, dw[0])
        for x in range(x0 + 1, x1):
            if y == 3:
                col = ced[5] if x < 20 else cha[6]
            elif y == 4:
                col = cha[6] if (x + y) % 5 != 0 else cha[7]
            elif y in (5, 6):
                col = cha[5] if x < 18 else cha[4]
            else:
                col = cha[6]           # front bevel highlight
            c.set(x, y, col)

    # Overhanging Victorian cornice molding with brass dentil trim (x=2..28, y=8..9)
    c.hline(2, 28, 8, cha[3])
    for bx in range(4, 27, 2):
        c.set(bx, 8, yel[4] if bx < 18 else yel[3])
    c.hline(2, 28, 9, dw[0])

    # =========================================================================
    # GLASS-FRONT DISPLAY CASE WITH 4 CURIOSITIES (x=3..27, y=10..22)
    # =========================================================================
    # Outer mahogany stiles (x=3..4, x=26..27) & center mullion door frame (x=15)
    c.rect(3, 10, 27, 22, ink[0])      # deep velvet interior backdrop
    for y in range(10, 23):
        c.set(3, y, dw[0])
        c.set(4, y, cha[5] if y < 18 else cha[4])
        c.set(26, y, cha[3])
        c.set(27, y, dw[0])

    # Subtle dark-blue glass depth & interior back-panel wood tone
    for y in range(10, 22):
        for x in range(5, 26):
            if x == 15:
                continue
            c.set(x, y, gls[0] if (x + y) % 3 else ink[1])

    # Mid-height wooden display shelf (y=16) & bottom display deck (y=22)
    c.hline(5, 25, 16, cha[5])
    c.hline(4, 26, 22, cha[4])

    # --- CURIO 1 (Upper-Left, x=6..13, y=11..15): Miniature Brass Astrolabe ---
    c.hline(8, 11, 15, yel[3])         # brass pedestal base
    c.set(9, 14, yel[4])
    # Interlocking armillary brass rings!
    for (ax, ay, acol) in (
        (8, 11, yel[5]), (9, 11, yel[5]), (10, 11, yel[4]),
        (7, 12, yel[4]), (9, 12, wht[6]), (11, 12, yel[3]),
        (7, 13, yel[3]), (8, 13, yel[5]), (10, 13, yel[4]), (11, 13, yel[2]),
        (9, 13, yel[4]),
    ):
        c.set(ax, ay, acol)

    # --- CURIO 2 (Upper-Right, x=17..24, y=10..15): Glowing Cyan Aether Crystal Vial ---
    # Faint cyan luminescence cast onto shelf & back wall!
    c.hline(18, 23, 16, teal[4])
    c.set(18, 13, gls[2])
    c.set(23, 13, gls[2])
    # Cork stopper & glass neck (y=10..11)
    c.hline(20, 21, 10, ced[4])
    c.hline(19, 22, 11, gls[5])
    # Glowing cyan crystal potion flask (x=19..22, y=12..15)
    c.rect(19, 12, 22, 15, teal[4])
    c.set(19, 12, gls[6])              # glass highlight
    c.set(20, 13, wht[6])              # radiant white-cyan crystal core!
    c.set(21, 13, teal[5])
    c.set(20, 14, teal[5])
    c.set(22, 14, teal[3])
    c.hline(19, 22, 15, teal[2])

    # --- CURIO 3 (Lower-Left, x=6..13, y=17..21): Ornate Antique Mantel Clock ---
    c.rect(7, 18, 12, 21, cha[4])
    c.hline(8, 11, 17, cha[5])         # arched mahogany clock top
    c.set(7, 17, yel[4])               # tiny brass finials
    c.set(12, 17, yel[3])
    # Round cream dial face (x=9..10, y=18..19) + gold pendulum window below
    c.rect(9, 18, 10, 19, crm[6])
    c.set(9, 18, wht[6])
    c.set(10, 19, ink[2])              # clock hands
    c.hline(9, 10, 20, yel[4])         # brass pendulum bob
    c.hline(7, 12, 21, yel[3])

    # --- CURIO 4 (Lower-Right, x=17..25, y=17..21): Antique Leather Tomes ---
    # Standing row of 3 thick leather-bound volumes (red, emerald, navy) + 1 leaning book
    # Red tome (x=17..18)
    c.rect(17, 17, 18, 21, red[3])
    c.set(17, 17, crm[5])              # gilded top page edges!
    c.set(17, 19, yel[4])              # gold spine band
    # Emerald folio (x=19..20)
    c.rect(19, 18, 20, 21, fol[3])
    c.set(19, 18, crm[5])
    c.set(19, 20, yel[4])
    # Tall navy grimoire (x=21..22)
    c.rect(21, 17, 22, 21, nav[3])
    c.set(21, 17, crm[6])
    c.set(21, 19, yel[5])
    # Leaning tan/mahogany tome (x=23..24)
    c.set(23, 18, cha[5])
    c.set(23, 19, cha[4])
    c.set(24, 20, cha[4])
    c.set(24, 21, cha[3])

    # Center mahogany door mullion & brass lockplate + crisp diagonal glass reflections!
    c.vline(15, 10, 22, cha[4])
    c.set(14, 16, yel[5])              # tiny brass door knobs!
    c.set(16, 16, yel[4])
    # Diagonal glass specular sheen streaks over upper corners (binary alpha, crisp!)
    for (gx, gy) in ((5, 11), (6, 10), (5, 13), (7, 11), (16, 11), (17, 10), (5, 18), (6, 17)):
        c.set(gx, gy, gls[5] if gx in (5, 16) else gls[6])

    # =========================================================================
    # LOWER MAHOGANY DRAWERS & CARVED BRACKET FEET (x=3..27, y=23..29)
    # =========================================================================
    c.rect(3, 23, 27, 27, dw[2])
    c.vline(3, 23, 29, dw[0])
    c.vline(27, 23, 29, dw[0])
    c.hline(3, 27, 27, dw[0])

    # Two carved mahogany base drawers (left: x=5..14, right: x=16..25, y=24..26)
    for (dx0, dx1) in ((5, 14), (16, 25)):
        c.rect(dx0, 24, dx1, 26, cha[3])
        c.hline(dx0, dx1, 24, cha[5])
        c.hline(dx0, dx1, 26, dw[1])
        mx = (dx0 + dx1) // 2
        c.set(mx, 25, yel[5])          # gleaming brass drop-pull!
        c.set(mx + 1, 25, yel[3])

    # Carved Victorian bracket feet at corners (x=3..6 and x=24..27, y=28..29)
    # leaving arched shadow gap (x=7..23) underneath!
    c.rect(3, 28, 6, 29, cha[3])
    c.set(4, 28, cha[5])
    c.hline(3, 6, 30, dw[0])
    c.rect(24, 28, 27, 29, dw[3])
    c.hline(24, 27, 30, dw[0])

    return c.save("sp-ogv2-curio-cabinet.png")


def main() -> None:
    outputs = [
        gen_furnace(),
        gen_lathe(),
        gen_inn_counter(),
        gen_workbench(),
        gen_terminal(),
        gen_curio_cabinet(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
