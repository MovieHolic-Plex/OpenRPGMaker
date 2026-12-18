#!/usr/bin/env python3
"""OGv2 Pack F Batch 1 — 5 Apocalypse Vehicles & Military Quarantine Props.

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/fable-city.json with:
- Gold-reference 3/4 top-down perspective (30~40% visible top planes, top-left lighting)
- Material-tinted warm/cool outlines with ZERO #000000 pure black (black == 0)
- 100% palette-locked opaque pixels (pv == 0) and binary alpha 0 or 255 (av == 0)
- Rich multi-ramp weathering (25~55 colors per sprite, zero flat fillRect slabs)
- Grounded opaque cast shadows

Sprites generated:
1. wreck-sedan-ew     (64x32, 4x2 car-side)
2. wreck-sedan-ns     (32x48, 2x3 car-nose)
3. sandbag-checkpoint (48x32, 3x2 military quarantine booth + drop-arm + sandbags + wire)
4. quarantine-tent    (48x48, 3x3 pitched olive relief tent + medical cross + interior cot)
5. supply-crates      (32x32, 2x2 stacked wooden/steel crates + stencil + canvas tarp + rope)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PACK_DIR = ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_f_props"
QA_SHEET_PATH = PACK_DIR / "_qa_b1_4x.png"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = CLEAR) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [bg for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(cx - rx - 1))
        x1 = min(self.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


def phash(x: int, y: int, salt: int = 0) -> int:
    """Deterministic integer hash in 0..255 for pixel micro-patina."""
    v = (x * 73 + y * 131 + salt * 197 + (x ^ y) * 29) ^ (x * 19 + y * 43)
    return (v ^ (v >> 4)) & 255


# ==============================================================================
# 1. wreck-sedan-ew (64x32, 4x2 car-side)
#    Burned/rusted horizontal abandoned sedan matching mc-prop-kr-porter-blue-r
# ==============================================================================
def build_wreck_sedan_ew() -> Canvas:
    cv = Canvas(64, 32)

    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    kaw = R["kawara"]
    tile = R["tile"]
    ibu = R["ibushi"]
    glass = R["glass"]
    cw = R["coolwhite"]
    cha = R["cha"]
    roof = R["rooftile"]
    brick = R["brick"]
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    earth = R["earth"]
    soil = R["soil"]
    dw = R["darkwood"]

    # 1) Grounded opaque cast shadow (y=26..30, shifted slightly down-right)
    cv.hline(7, 58, 26, asph[0])
    cv.hline(5, 61, 27, kuro[0])
    cv.hline(4, 62, 28, kuro[0])
    cv.hline(6, 61, 29, asph[0])
    cv.hline(9, 57, 30, asph[1])
    # Soft outer rim pixels on shadow
    cv.p(4, 27, asph[1])
    cv.p(62, 27, asph[1])
    cv.p(62, 29, asph[1])
    cv.p(5, 29, asph[1])

    # Scattered broken glass shards & rust flakes resting on ground shadow
    for gx, gy, gc in [
        (23, 29, glass[5]), (24, 29, glass[3]), (34, 30, cw[4]),
        (37, 29, glass[4]), (51, 30, cha[3]), (53, 29, brick[2]),
        (11, 30, cha[2]), (43, 29, glass[5]),
    ]:
        cv.p(gx, gy, gc)

    # 2) Undercarriage chassis, exhaust pipe & sagging rocker shadow (y=23..26)
    cv.rect(8, 24, 55, 26, kuro[0])
    # Sagging rusted muffler & exhaust tailpipe on left rear
    cv.hline(3, 9, 25, steel[1])
    cv.hline(2, 6, 26, cha[2])
    cv.p(2, 26, kuro[1])
    # Center sagging chassis rail / catalytic box
    cv.rect(24, 24, 35, 25, steel[1])
    cv.hline(25, 33, 24, steel[2])
    cv.p(28, 25, cha[2])
    cv.p(31, 25, cha[3])

    # 3) Upper Cabin & Buckled 3/4 Roof Plane (x=15..45, y=4..15)
    #    Roof top plane spans y=4..9 (~33% of cabin height) showing clear 3/4 view!
    #    Outline top edge (x=19..38, y=4)
    cv.hline(20, 37, 4, kaw[1])
    cv.p(19, 5, kaw[1])
    cv.p(38, 5, kaw[1])

    # Fill 3/4 roof top plane (y=5..9, x=19..39) with top-left light + buckled dent
    for y in range(5, 10):
        xL = 19 - (y - 5) // 2
        xR = 38 + (y - 5) // 2
        for x in range(xL, xR + 1):
            h = phash(x, y, 11)
            # Top-left sunlit roof crown
            if y == 5:
                c = kaw[6] if x < 31 else kaw[5]
            elif y == 6:
                c = tile[5] if x < 28 else kaw[4]
            elif y == 8:
                c = kaw[4] if x < 30 else kaw[3]
            else:
                c = kaw[5] if h < 90 else tile[4]
            # Buckled/caved-in scorched roof depression (x=26..34, y=6..8)
            if 26 <= x <= 34 and 6 <= y <= 8:
                if 28 <= x <= 32 and y == 7:
                    c = kuro[2] if (x + y) % 2 == 0 else cha[2]
                elif h < 120:
                    c = ibu[2] if x > 29 else kaw[2]
                else:
                    c = cha[3] if x >= 30 else roof[2]
            # Rust blisters along roof drip rail
            if y == 9 and (x in (21, 22, 29, 30, 35, 36)):
                c = cha[3] if x % 2 == 0 else cha[4]
            cv.p(x, y, c)

    # Roof side drip-rail seam at y=9
    cv.hline(17, 20, 9, kaw[5])
    cv.hline(21, 26, 9, tile[5])
    cv.hline(36, 40, 9, kaw[2])

    # 4) Sloped Rear Backlight Window (x=13..18, y=6..12) & 3/4 Trunk Top Plane (x=4..15, y=10..15)
    for y in range(6, 13):
        x0 = 18 - (y - 5)
        x1 = 19 - (y - 6) // 2
        for x in range(max(12, x0), x1 + 1):
            c = glass[1] if (x + y) % 3 != 0 else glass[2]
            if x == x0 + 1 and y in (8, 9, 10):
                c = glass[5]  # diagonal rear glass glint
            cv.p(x, y, c)
        cv.p(max(12, x0) - 1, y, kaw[1])

    # Popped-ajar 3/4 Trunk Decklid Top Plane (x=4..14, y=10..15)
    cv.hline(6, 13, 10, kaw[1])
    for y in range(11, 15):
        for x in range(5, 15):
            h = phash(x, y, 23)
            if y == 11:
                c = kaw[6] if x < 11 else kaw[5]
            elif y == 12:
                c = tile[4] if h < 140 else kaw[4]
            else:
                c = kaw[3] if h < 150 else ibu[3]
            if x in (8, 9, 10) and y in (12, 13):
                c = cha[3] if x == 9 else cha[4]  # trunk rust patch
            cv.p(x, y, c)
    # Dark popped trunk gap line
    cv.hline(4, 11, 14, kuro[0])
    cv.p(4, 12, kaw[1])
    cv.p(4, 13, kaw[2])

    # 5) Sloped 3/4 Front Windshield (x=39..46, y=6..15) — signature Porter 3/4 glass!
    for y in range(6, 16):
        w_left = 38 + (y - 6) // 2
        w_right = 39 + (y - 5) * 7 // 10
        cv.p(w_right + 1, y, kuro[1])  # right A-pillar outer edge
        for x in range(w_left, w_right + 1):
            c = glass[1]
            # Diagonal sky reflection bands
            d = (x - w_left) + (y - 6)
            if d in (3, 4):
                c = cw[5] if d == 3 else glass[6]
            elif d in (7, 8):
                c = glass[5] if d == 7 else glass[3]
            elif y >= 13:
                c = glass[0]
            cv.p(x, y, c)
    # Spiderweb crack hole in front windshield
    cv.p(42, 10, kuro[0])
    cv.p(43, 10, kuro[0])
    cv.p(41, 9, cw[5])
    cv.p(44, 11, cw[4])
    cv.p(43, 9, glass[6])
    cv.p(41, 11, glass[5])

    # 6) Cabin Side Windows (Rear passenger x=18..28, Front driver x=31..39, y=10..15)
    #    Dark burnt interior + headrests + jagged shattered glass shards at edges
    cv.rect(18, 10, 39, 15, kuro[0])
    # Burnt seat headrests visible inside dark cabin
    cv.rect(20, 12, 22, 15, dw[2])
    cv.p(21, 12, dw[3])
    cv.rect(32, 12, 34, 15, dw[2])
    cv.p(33, 12, dw[3])

    # Jagged broken window glass shards clinging to top/corner window frames
    for gx, gy, gc in [
        # Rear window shards with diagonal glints
        (18, 10, glass[3]), (19, 10, glass[5]), (20, 10, cw[4]), (18, 11, glass[4]),
        (19, 11, glass[2]), (18, 12, glass[3]), (25, 10, glass[2]), (26, 10, glass[5]),
        (27, 10, glass[3]), (27, 11, glass[4]), (28, 10, glass[1]), (28, 14, glass[3]),
        (27, 15, glass[5]), (19, 15, glass[4]), (20, 15, glass[2]),
        # Front driver window shards with diagonal glints
        (31, 10, glass[4]), (32, 10, cw[5]), (33, 10, glass[4]), (31, 11, glass[5]),
        (32, 11, glass[2]), (36, 10, glass[3]), (37, 10, glass[6]), (38, 10, glass[4]),
        (38, 11, glass[5]), (39, 12, glass[3]), (35, 15, glass[4]), (36, 15, cw[4]),
    ]:
        cv.p(gx, gy, gc)

    # C-pillar (x=16..17), B-pillar (x=29..30), A-pillar (x=39..41)
    cv.vline(17, 9, 15, kaw[3])
    cv.vline(16, 10, 15, kaw[4])
    cv.vline(29, 10, 15, kaw[2])
    cv.vline(30, 10, 15, kuro[2])
    for y in range(10, 16):
        ax = 38 + (y - 9) // 2
        cv.p(ax, y, kaw[4])
        cv.p(ax + 1, y, kaw[2])

    # 7) Crumpled Scorched 3/4 Hood & Exposed Engine Gap (x=44..59, y=11..17)
    #    Buckled V-ridge rising at x=49..52, y=10..11!
    for x in range(44, 60):
        top_y = 12
        if 48 <= x <= 53:
            top_y = 10 if x in (50, 51) else 11  # buckled upward fold!
        elif x >= 56:
            top_y = 13 + (x - 56) // 2
        cv.p(x, top_y, kuro[1] if x >= 48 else kaw[1])
        for y in range(top_y + 1, 17):
            h = phash(x, y, 41)
            # Heavy burn soot & rust gradient across hood 3/4 top plane
            if x >= 52 and y <= 15:
                if h < 85:
                    c = kuro[1]
                elif h < 155:
                    c = asph[2]
                else:
                    c = cha[2] if y >= 14 else ibu[2]
            elif 48 <= x <= 53:
                # Buckled ridge catches smoky highlight on left slope, soot on right slope
                if x <= 50:
                    c = ibu[4] if y == top_y + 1 else cha[4]
                else:
                    c = kuro[2] if y <= 14 else cha[2]
            else:
                c = kaw[4] if y == top_y + 1 else (tile[3] if h < 128 else cha[3])
            cv.p(x, y, c)

    # Dark popped hood gap & exposed smoking engine block / orange wire (x=47..58, y=15..16)
    cv.hline(47, 58, 16, kuro[0])
    cv.p(50, 15, kuro[0])
    cv.p(51, 15, steel[3])
    cv.p(52, 15, steel[4])
    cv.p(53, 16, org[3])   # snapped copper/orange cable
    cv.p(55, 16, steel[3])

    # 8) Sculpted Side Body Panels, Beltline Crease, Rust Rocker & Door Seams (x=4..59, y=15..24)
    for y in range(15, 25):
        for x in range(4, 60):
            # Skip above hood/trunk on ends
            if x >= 45 and y <= 16:
                continue
            if x == 59 and y <= 16:
                continue
            h = phash(x, y, 67)
            # Base horizontal 3D cylindrical car-door shading:
            if y == 15:
                c = kaw[5] if x < 44 else ibu[3]
            elif y == 16:
                c = cw[3] if (18 <= x <= 38 and h < 90) else kaw[6]
            elif y == 17:
                c = tile[4] if h < 150 else kaw[4]
            elif y in (18, 19):
                c = tile[3] if h < 160 else kaw[3]
            elif y in (20, 21):
                c = kaw[2] if h < 150 else ibu[2]
            elif y == 22:
                c = kaw[1] if h < 140 else soil[2]
            else:
                c = earth[1] if h < 120 else kuro[1]

            # Burned front fender blackening & rust transition (x=45..59)
            if x >= 46:
                if x >= 52 and h < 150:
                    c = kuro[1] if y >= 20 else asph[2]
                elif h < 135:
                    c = cha[2] if y >= 20 else cha[3]
                elif y == 17 and x < 53:
                    c = ibu[4]

            # Rust corrosion patches along lower doors, wheel arches & rocker panel
            if y >= 20 and ((18 <= x <= 26 and h < 150) or (33 <= x <= 41 and h < 140)):
                c = cha[3] if y == 20 else (cha[2] if h < 90 else brick[2])
            if y in (18, 19) and x in (22, 23, 36) and h < 180:
                c = roof[3]

            cv.p(x, y, c)

    # Body outlines (non-black warm/cool darks)
    cv.vline(3, 15, 22, kaw[0])
    cv.vline(59, 16, 21, kuro[1])

    # Vertical door shut-lines & recessed door handles
    for dx in (19, 30, 42):
        cv.vline(dx, 16, 23, kaw[1] if dx < 42 else kuro[1])
    # Door handles
    cv.hline(21, 22, 18, steel[1])
    cv.p(21, 17, steel[4])
    cv.hline(32, 33, 18, steel[1])
    cv.p(32, 17, steel[4])

    # Dangling broken side mirror at A-pillar (x=40..41, y=15..18)
    cv.p(40, 15, kuro[1])
    cv.p(40, 16, steel[1])
    cv.p(40, 17, kaw[2])
    cv.p(41, 17, glass[5])
    cv.p(40, 18, kuro[0])

    # 9) Broken Taillight (left x=3..5, y=16..20) & Shattered Front Headlight (right x=58..60, y=17..20)
    cv.rect(3, 16, 4, 19, red[1])
    cv.p(3, 16, red[4])
    cv.p(4, 17, red[3])
    cv.p(3, 18, kuro[0])  # smashed taillight lens gap
    cv.p(3, 19, org[3])

    # Front broken headlight & radiator corner
    cv.rect(58, 17, 60, 20, kuro[0])
    cv.p(58, 17, glass[6])
    cv.p(59, 18, cw[4])
    cv.p(58, 19, org[3])  # cracked amber blinker
    cv.p(60, 19, steel[2])

    # Sagging Rear Bumper (x=2..7, y=21..24) & Dangling Front Bumper (x=55..62, y=21..26)
    cv.rect(2, 21, 6, 23, asph[2])
    cv.hline(2, 6, 21, steel[3])
    cv.hline(2, 5, 24, kuro[1])

    # Front bumper broken loose on right bracket, tilting diagonally down to y=26!
    cv.hline(55, 58, 22, steel[3])
    cv.hline(55, 59, 23, asph[2])
    cv.hline(57, 61, 24, steel[2])
    cv.hline(58, 62, 25, asph[1])
    cv.p(61, 23, steel[4])
    cv.p(60, 26, kuro[1])

    # 10) Recessed Wheel Arches & Deflated/Flat Rubber Tires (rear cx=13, front cx=49)
    for cx, is_flat in [(13, False), (49, True)]:
        # Dark recessed wheel-house arch (r=5.5)
        for wy in range(19, 27):
            for wx in range(cx - 6, cx + 7):
                dist2 = (wx - cx) ** 2 + (wy - 24) ** 2
                if dist2 <= 32 and wy <= 25:
                    cv.p(wx, wy, kuro[0])
                elif 32 < dist2 <= 42 and wy <= 24:
                    # Rusted fender lip highlight/patina
                    cv.p(wx, wy, cha[2] if (wx + wy) % 2 == 0 else kaw[1])

        # Tire rubber + squashed flat bulge at bottom
        ty_center = 24
        for wy in range(20, 29):
            for wx in range(cx - 5, cx + 6):
                rx = 5.2 if (is_flat and wy >= 26) else 4.6
                ry = 3.8 if is_flat else 4.3
                d = ((wx - cx) / rx) ** 2 + ((wy - (24.5 if is_flat else 24.0)) / ry) ** 2
                if d <= 1.0:
                    if d > 0.48:
                        # Tire tread rubber
                        tc = asph[2] if (wy <= 22 and wx <= cx) else (asph[1] if wy <= 25 else kuro[1])
                        if wy == 28:
                            tc = kuro[0]
                        cv.p(wx, wy, tc)
                    else:
                        # Steel wheel rim + lug recesses + rusted hubcap
                        rc = steel[4] if (wx <= cx and wy <= 24) else steel[2]
                        if wx == cx and wy == 24:
                            rc = cha[2]  # rusty axle hub
                        elif abs(wx - cx) + abs(wy - 24) == 2:
                            rc = kuro[1] if (wx + wy) % 2 == 0 else steel[5]
                        cv.p(wx, wy, rc)

    return cv


# ==============================================================================
# 2. wreck-sedan-ns (32x48, 2x3 car-nose)
#    Front-facing abandoned sedan matching mc-prop-kr-porter-nose.png
# ==============================================================================
def build_wreck_sedan_ns() -> Canvas:
    cv = Canvas(32, 48)

    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    kaw = R["kawara"]
    tile = R["tile"]
    ibu = R["ibushi"]
    glass = R["glass"]
    cw = R["coolwhite"]
    cha = R["cha"]
    roof = R["rooftile"]
    brick = R["brick"]
    org = R["orange"]
    yel = R["yellow"]
    cream = R["cream"]
    dw = R["darkwood"]

    # 1) Grounded 3/4 Opaque Cast Shadow (extending right x=27..30 and bottom y=43..46)
    cv.rect(5, 43, 28, 45, kuro[0])
    cv.hline(6, 27, 46, asph[0])
    cv.hline(4, 29, 44, kuro[0])
    cv.p(4, 45, asph[1])
    cv.p(29, 45, asph[0])
    # Right-side 3/4 drop shadow alongside vehicle body (matching Porter nose reference)
    cv.vline(28, 14, 44, kuro[0])
    cv.vline(29, 18, 44, asph[0])
    cv.vline(30, 29, 43, asph[1])

    # Tiny shattered headlight glass shards on pavement shadow
    cv.p(7, 46, glass[5])
    cv.p(9, 46, cw[4])
    cv.p(24, 46, org[3])

    # 2) Rear Trunk Decklid & Rear Window Edge visible behind roof (y=3..9, x=6..25)
    cv.hline(8, 23, 3, kaw[1])
    for y in range(4, 8):
        x0 = 7 if y >= 5 else 8
        x1 = 24 if y >= 5 else 23
        cv.p(x0 - 1, y, kaw[1])
        cv.p(x1 + 1, y, kuro[1])
        for x in range(x0, x1 + 1):
            h = phash(x, y, 13)
            c = kaw[4] if x < 17 else kaw[3]
            if y == 4:
                c = kaw[5] if x < 16 else kaw[4]
            if x in (13, 14, 19) and h < 170:
                c = cha[3]  # rear trunk rust spots
            cv.p(x, y, c)
    # Sliver of dark rear backlight glass seal at y=8
    cv.hline(7, 24, 8, glass[1])
    cv.p(10, 8, glass[4])

    # 3) Broad 3/4 Cabin Roof Plane with Longitudinal Rust Streaks & Dent (y=9..18, x=5..26)
    cv.hline(6, 25, 9, kaw[5])
    for y in range(10, 19):
        cv.p(5, y, kaw[2] if y < 15 else kaw[1])
        cv.p(26, y, kuro[1])
        for x in range(6, 26):
            h = phash(x, y, 29)
            # Top-left lit 3/4 roof surface gradient
            if x <= 11 and y <= 14:
                c = cw[3] if (x <= 8 and y <= 11) else kaw[6]
            elif x <= 18:
                c = tile[5] if y <= 13 else tile[4]
            else:
                c = kaw[4] if y <= 13 else kaw[3]

            # Longitudinal roof rust streaks bleeding forward toward windshield!
            if x in (11, 12) and 11 <= y <= 18:
                c = cha[3] if y >= 15 else (cha[4] if x == 11 else roof[3])
            elif x in (19, 20, 21) and 10 <= y <= 17:
                if x == 20 and 12 <= y <= 16:
                    c = cha[2]
                elif h < 185:
                    c = cha[3] if y % 2 == 0 else brick[2]
            elif x == 15 and 14 <= y <= 18:
                c = cha[4]

            # Caved-in scorch dent on right roof quarter
            if 17 <= x <= 22 and 12 <= y <= 15 and h < 120:
                c = ibu[2] if x < 20 else kuro[2]

            cv.p(x, y, c)

    # Front roof header & rusted windshield weatherstrip (y=18)
    cv.hline(6, 15, 18, kaw[5])
    cv.hline(16, 20, 18, cha[3])
    cv.hline(21, 25, 18, kaw[3])

    # 4) Cracked Diagonal-Glint Front Windshield (y=19..28, x=5..26) & Side Mirrors
    cv.rect(5, 19, 26, 28, kuro[0])
    # A-pillars on left (x=4..5) and right (x=26..27)
    for y in range(19, 29):
        cv.p(4, y, kaw[2])
        cv.p(5, y, kaw[4] if y < 25 else cha[3])
        cv.p(26, y, kaw[2])
        cv.p(27, y, kuro[1])

    # Interior dashboard, seats & steering wheel visible through dark glass
    for y in range(20, 28):
        for x in range(6, 26):
            c = glass[1] if y <= 24 else glass[0]
            # Burnt headrests inside cabin
            if y in (21, 22, 23) and (8 <= x <= 11 or 19 <= x <= 22):
                c = dw[2] if y > 21 else dw[3]
            # Driver steering wheel rim (right-hand/left-hand silhouette at x=19..22, y=25..26)
            if y == 25 and 19 <= x <= 22:
                c = steel[2]
            # Bold dual diagonal sky reflection glints (matching Porter nose gold ref!)
            d = (x - 6) + (y - 20)
            if d in (5, 6, 7):
                c = cw[5] if d == 6 else glass[5]
            elif d in (12, 13):
                c = glass[6] if d == 12 else glass[4]
            elif d == 17:
                c = glass[3]
            cv.p(x, y, c)

    # Spiderweb impact crack on passenger side of windshield (center at x=10, y=23)
    cv.p(10, 23, kuro[0])
    cv.p(11, 23, kuro[0])
    for cx, cy, cc in [
        (9, 22, cw[5]), (8, 21, glass[6]), (12, 22, cw[5]), (13, 21, glass[5]),
        (9, 24, cw[4]), (8, 25, glass[5]), (12, 24, glass[6]), (13, 25, glass[4]),
        (10, 21, glass[5]), (11, 25, cw[4]),
    ]:
        cv.p(cx, cy, cc)

    # Bent windshield wipers along bottom cowl (y=27..28)
    cv.hline(7, 14, 28, kuro[1])
    cv.line(8, 28, 13, 26, steel[2])  # bent sticking-up wiper blade!
    cv.hline(16, 24, 28, kuro[1])
    cv.hline(17, 22, 27, steel[1])

    # Side Mirrors: Left mirror intact (x=1..3, y=23..26), Right mirror broken/dangling (x=28..30, y=25..29)
    cv.rect(1, 23, 3, 26, kuro[1])
    cv.p(1, 23, kaw[4])
    cv.p(2, 23, kaw[5])
    cv.p(2, 24, kaw[3])
    cv.p(3, 24, steel[2])
    # Dangling right mirror hanging by wire
    cv.p(27, 25, steel[2])
    cv.p(28, 26, kuro[1])
    cv.rect(28, 27, 30, 29, kuro[1])
    cv.p(29, 27, kaw[3])
    cv.p(29, 28, glass[5])

    # 5) Dented Rusted 3/4 Hood Plane (y=29..36, x=4..27)
    for y in range(29, 37):
        cv.p(3, y, kaw[1] if y >= 31 else CLEAR)
        cv.p(4, y, kaw[3] if y < 34 else cha[2])
        cv.p(27, y, kuro[1])
        for x in range(5, 27):
            h = phash(x, y, 53)
            # Base sculpted hood lighting (top-left bright, right shaded, center power-dome)
            if x <= 10 and y <= 33:
                c = kaw[6] if (x <= 8 and y <= 31) else tile[5]
            elif 11 <= x <= 20:
                c = tile[4] if y <= 33 else kaw[4]
            else:
                c = kaw[3] if y <= 33 else kaw[2]

            # Sculpted hood character lines at x=9 and x=22
            if x == 9:
                c = cw[3] if y <= 33 else kaw[5]
            elif x == 22:
                c = kaw[2] if y <= 33 else ibu[1]

            # Crumpled & burned hood crater on front-left/center (x=12..21, y=31..36)
            if 13 <= x <= 21 and 31 <= y <= 36:
                if 15 <= x <= 19 and 33 <= y <= 35:
                    c = kuro[1] if (x + y) % 2 == 0 else cha[1]
                elif h < 145:
                    c = cha[3] if y <= 33 else cha[2]
                else:
                    c = roof[3] if x <= 16 else ibu[2]

            # Left fender rust blister
            if 5 <= x <= 8 and 34 <= y <= 36 and h < 170:
                c = cha[3] if y == 34 else brick[2]

            cv.p(x, y, c)

    # Popped crumpled hood gap at y=36..37 showing dark engine slit & copper wire
    cv.hline(5, 25, 36, kuro[0])
    cv.p(6, 36, kaw[3])
    cv.p(7, 36, kaw[3])
    cv.p(15, 36, steel[3])
    cv.p(17, 36, org[3])
    cv.p(24, 36, kaw[2])

    # 6) Broken Headlights, Rusted Radiator Grille & Crooked Front Bumper (y=37..43)
    # Left headlight (x=4..9, y=37..39): smashed out dark socket + jagged glass glint + amber blinker
    cv.rect(4, 37, 9, 39, kuro[0])
    cv.p(4, 37, org[3])
    cv.p(4, 38, org[2])
    cv.p(6, 37, glass[6])
    cv.p(8, 38, cw[4])
    cv.p(5, 39, steel[2])
    cv.vline(3, 37, 40, kaw[1])

    # Right headlight (x=22..26, y=37..39): cracked yellowed oxidized lens
    cv.rect(22, 37, 26, 39, cream[3])
    cv.p(23, 37, cream[5])
    cv.p(24, 38, yel[3])
    cv.p(25, 38, kuro[1])  # crack line
    cv.p(26, 37, org[3])
    cv.p(26, 38, org[2])
    cv.vline(27, 37, 40, kuro[1])

    # Center Radiator Grille (x=10..21, y=37..39) with missing slat & rust
    cv.rect(10, 37, 21, 39, kuro[0])
    for gx in range(11, 21):
        if gx not in (14, 15):  # broken gap in grille!
            cv.p(gx, 37, steel[3] if gx < 17 else steel[2])
            cv.p(gx, 39, steel[2] if gx < 17 else cha[2])
    cv.p(15, 38, steel[4])  # crooked car badge emblem
    cv.p(16, 38, cha[3])

    # Crooked Front Bumper (sagging lower on left y=40..43, right y=40..42)
    for x in range(3, 28):
        drop = 1 if x <= 13 else 0
        cv.p(x, 40 + drop, steel[4] if x < 12 else (cha[3] if x in (14, 15) else steel[3]))
        cv.p(x, 41 + drop, asph[2] if x < 20 else asph[1])
        cv.p(x, 42 + drop, kuro[1])

    # Bent Front License Plate (x=12..19, y=41..43)
    cv.rect(12, 41, 19, 42, cw[4])
    cv.hline(12, 19, 43, R["concrete"][3])
    for lx in (13, 15, 17, 18):
        cv.p(lx, 42, R["green"][1])

    # Front Tires under fenders (left x=4..8, right x=23..27, y=42..45)
    cv.rect(4, 43, 8, 45, kuro[1])
    cv.vline(5, 43, 45, asph[2])
    cv.vline(7, 43, 45, asph[1])
    cv.rect(23, 42, 27, 45, kuro[1])
    cv.vline(24, 42, 45, asph[2])
    cv.vline(26, 42, 45, kuro[0])

    return cv


# ==============================================================================
# 3. sandbag-checkpoint (48x32, 3x2)
#    Weathered guard booth (corrugated roof + diagonal-glint window) +
#    red/white striped drop-arm barrier + curved sewn sandbags + coiled barbed wire
# ==============================================================================
def build_sandbag_checkpoint() -> Canvas:
    cv = Canvas(48, 32)

    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    ibu = R["ibushi"]
    moss = R["moss"]
    mid = R["midori"]
    flag = R["flagstone"]
    glass = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    straw = R["straw"]
    cream = R["cream"]
    earth = R["earth"]
    soil = R["soil"]
    cha = R["cha"]
    wood = R["wood"]

    # 1) Grounded Opaque Cast Shadow (y=26..30 across booth, sandbags & under drop-arm bar)
    cv.rect(3, 26, 34, 29, kuro[0])
    cv.hline(5, 33, 30, asph[0])
    cv.p(2, 27, asph[1])
    cv.p(2, 28, asph[0])
    cv.p(35, 28, kuro[0])
    cv.p(35, 29, asph[0])
    # Cast shadow of the red/white drop-arm barrier across the road lane (x=34..46, y=27..28)
    cv.hline(34, 46, 27, asph[0])
    cv.hline(35, 45, 28, asph[1])

    # 2) Weathered Military Guard Booth on Left (x=2..18, y=2..26)
    #    a) 3/4 Slanted Corrugated Metal Roof (x=1..19, y=2..9) — 8px tall top plane!
    cv.hline(3, 18, 2, steel[1])
    for y in range(3, 9):
        x0 = 2 if y <= 4 else 1
        x1 = 18 if y <= 4 else 19
        cv.p(x0, y, steel[1])
        cv.p(x1, y, kuro[1])
        for x in range(x0 + 1, x1):
            # Corrugated vertical ribs every 3px!
            rib = (x - 2) % 3
            if rib == 0:
                c = steel[6] if y <= 5 else steel[5]
            elif rib == 1:
                c = ibu[4] if y <= 5 else steel[3]
            else:
                c = steel[2] if y <= 5 else ibu[2]
            # Weathering rust patches on corrugated roof
            if (x in (7, 8) and y in (5, 6)) or (x in (14, 15) and y in (4, 5)):
                c = cha[3] if rib == 0 else cha[2]
            cv.p(x, y, c)
    # Roof front fascia lip (y=8..9) + deep overhang shadow (y=9)
    for x in range(1, 20):
        cv.p(x, 8, steel[4] if (x % 3 == 0) else steel[2])
    cv.hline(2, 18, 9, kuro[0])

    #    b) Guard Booth Olive-Drab & Steel Cabin Walls (x=2..18, y=10..25)
    for y in range(10, 26):
        cv.p(2, y, moss[0])
        cv.p(18, y, kuro[1])
        for x in range(3, 18):
            h = phash(x, y, 31)
            if x <= 4:
                c = moss[3] if y < 19 else moss[2]
            elif x >= 16:
                c = moss[1] if h < 160 else flag[1]
            else:
                c = moss[2] if h < 150 else flag[2]
            # Rust & grime near booth base
            if y >= 22 and h < 100:
                c = cha[2]
            cv.p(x, y, c)

    #    c) Booth Observation Window with Diagonal Glass Reflection (x=4..15, y=11..17)
    cv.rect(4, 11, 15, 17, steel[1])  # steel window frame
    for y in range(12, 17):
        for x in range(5, 15):
            c = glass[1] if y <= 14 else glass[0]
            # Silhouette of guard / radio inside booth
            if x in (11, 12) and y >= 14:
                c = kuro[1]
            # Crisp diagonal glass glints
            d = (x - 5) + (y - 12)
            if d in (3, 4):
                c = cw[5] if d == 3 else glass[6]
            elif d == 7:
                c = glass[4]
            cv.p(x, y, c)
    # Window sill & yellow/black hazard warning stripe below window (y=18..20)
    cv.hline(4, 15, 18, steel[4])
    for x in range(4, 16):
        stripe = ((x + 0) // 2) % 2 == 0
        cv.p(x, 19, yel[4] if stripe else kuro[1])
        cv.p(x, 20, yel[3] if stripe else kuro[0])

    # Small red alarm beacon / spotlight mounted on booth roof corner (x=16..18, y=1..3)
    cv.p(16, 1, red[4])
    cv.p(17, 1, red[5])
    cv.p(16, 2, red[2])
    cv.p(17, 2, steel[2])

    # 3) Motorized Barrier Pedestal (x=18..22, y=13..24) & Red/White Drop-Arm Bar (x=20..46, y=14..17)
    #    Heavy yellow/orange steel pedestal box
    cv.rect(18, 13, 22, 24, kuro[1])
    cv.hline(19, 21, 13, yel[4])
    for y in range(14, 24):
        cv.p(19, y, yel[4] if y < 19 else org[3])
        cv.p(20, y, yel[3] if y < 19 else org[2])
        cv.p(21, y, org[1])
    # Pivot wheel bolt
    cv.rect(19, 15, 21, 17, steel[2])
    cv.p(20, 16, steel[5])

    #    Red/White Striped Drop-Arm Barrier Bar (x=21..46, y=14..17)
    #    3D beveled bar: top highlight y=14, main face y=15..16, bottom shadow y=17
    for x in range(21, 47):
        band = ((x - 21) // 4) % 2  # alternating 4px red & white chevrons
        if band == 0:
            c_top = aka[5]
            c_mid = red[3]
            c_bot = red[1]
        else:
            c_top = wh[6]
            c_mid = cw[4]
            c_bot = steel[2]
        cv.p(x, 14, c_top)
        cv.p(x, 15, c_mid)
        cv.p(x, 16, c_bot)
    # End cap at x=46 + dark under-edge outline
    cv.vline(46, 14, 16, red[2])
    cv.hline(22, 45, 13, steel[1])
    cv.hline(22, 46, 17, kuro[1])

    # Hanging Red/White Quarantine STOP Warning Disc under barrier bar (x=34..38, y=17..22)
    cv.p(35, 17, steel[3])
    cv.p(37, 17, steel[3])
    cv.rect(34, 18, 38, 22, red[2])
    cv.p(34, 18, CLEAR)
    cv.p(38, 18, CLEAR)
    cv.p(34, 22, CLEAR)
    cv.p(38, 22, CLEAR)
    cv.hline(35, 37, 18, red[4])
    cv.hline(35, 37, 20, wh[6])  # crisp white DO-NOT-ENTER bar!
    cv.hline(35, 37, 22, red[0])

    # 4) Coiled Concertina Barbed Wire along Top of Sandbag Wall (x=8..31, y=16..21)
    #    Helical steel wire loops with sharp bright barb glints!
    for loop_cx in (10, 14, 18, 22, 26, 29):
        for deg_pt in [
            (-2, 0, steel[2]), (-1, -2, steel[4]), (0, -2, steel[5]),
            (1, -2, steel[3]), (2, -1, kuro[2]), (2, 1, steel[2]),
            (1, 2, kuro[1]), (-1, 2, steel[1]), (-2, 1, steel[3]),
        ]:
            wx = loop_cx + deg_pt[0]
            wy = 19 + deg_pt[1]
            cv.p(wx, wy, deg_pt[2])
        # Razor barb specular X-glint at crest of coil
        cv.p(loop_cx, 17, cw[5])
        cv.p(loop_cx - 1, 16, steel[5])
        cv.p(loop_cx + 2, 18, steel[6])

    # Wooden X-picket stakes holding barbed wire coils at x=9 and x=28
    cv.line(8, 20, 11, 17, wood[3])
    cv.line(27, 20, 30, 17, wood[3])

    # 5) Stacked Curved Individual Sandbags with Sewn Seams & Twine Shadows (x=3..34, y=20..29)
    def draw_sandbag(bx: int, by: int, bw: int = 7, bh: int = 4, tint: int = 0) -> None:
        """Sculpt one plump 3/4 burlap sandbag with sewn ear, twine choke, and pillow crease."""
        for dy in range(bh):
            for dx in range(bw):
                px_x = bx + dx
                px_y = by + dy
                # Rounded pillow corners
                if (dx == 0 or dx == bw - 1) and (dy == 0 or dy == bh - 1):
                    cv.p(px_x, px_y, soil[1])
                    continue
                # Top sunlit burlap curve
                if dy == 0:
                    c = cream[4] if (1 <= dx <= bw - 3 and tint == 0) else straw[4]
                elif dy == 1:
                    c = straw[3] if dx < bw - 2 else straw[2]
                    # Horizontal sewn burlap weave/seam stitch
                    if dx in (2, 4):
                        c = cream[3] if tint == 0 else straw[4]
                elif dy == 2:
                    c = earth[2] if dx < bw - 2 else straw[1]
                else:
                    c = straw[0] if dx > 1 else soil[1]

                # Twine tie-neck pinch near right end of bag (dx == bw - 2)
                if dx == bw - 2 and dy in (1, 2):
                    c = wood[1] if dy == 2 else straw[1]
                elif dx == bw - 1 and dy in (1, 2):
                    # Flared tied burlap ear!
                    c = straw[3] if dy == 1 else earth[1]
                cv.p(px_x, px_y, c)

    # 3 staggered curved courses of sandbags (curving slightly up at left & right flanks!)
    # Course 1 (top tier, y=20..23)
    for idx, sx in enumerate([6, 12, 18, 24]):
        ky = 20 if idx in (0, 3) else 21
        draw_sandbag(sx, ky, 7, 3, tint=idx % 2)

    # Course 2 (middle staggered tier, y=23..26)
    for idx, sx in enumerate([4, 10, 16, 22, 28]):
        ky = 22 if idx in (0, 4) else 23
        draw_sandbag(sx, ky, 7, 4, tint=(idx + 1) % 2)

    # Course 3 (grounded bottom tier, y=25..29)
    for idx, sx in enumerate([3, 9, 15, 21, 27]):
        ky = 25 if idx in (0, 4) else 26
        draw_sandbag(sx, ky, 7, 4, tint=idx % 2)

    return cv


# ==============================================================================
# 4. quarantine-tent (48x48, 3x3)
#    Pitched olive-drab military relief canvas tent — taut ridgepole & catenary folds,
#    guy-ropes & ground stakes, parted doorway with interior cot/crates, medical cross
# ==============================================================================
def build_quarantine_tent() -> Canvas:
    cv = Canvas(48, 48)

    kuro = R["kuro"]
    asph = R["asphalt"]
    moss = R["moss"]
    mid = R["midori"]
    fol = R["foliage"]
    flag = R["flagstone"]
    straw = R["straw"]
    cream = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    aka = R["aka"]
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    earth = R["earth"]
    soil = R["soil"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]

    # 1) Grounded Opaque Cast Shadow (y=38..46, x=4..45)
    cv.ellipse_fill(25.0, 42.5, 20.0, 3.8, kuro[0])
    cv.hline(7, 43, 45, asph[0])
    cv.hline(10, 40, 46, asph[1])
    cv.rect(6, 39, 43, 43, kuro[0])
    cv.vline(44, 38, 43, asph[0])

    # 2) Rear Guy-Ropes & Driven Wooden Stakes (drawn behind tent walls, x=1..7 & x=40..46)
    #    Upper-left & upper-right eave guy-lines
    cv.line(6, 20, 1, 31, straw[3])
    cv.line(6, 21, 1, 32, soil[2])
    # Stake 1 (left rear x=1..2, y=30..34)
    cv.vline(1, 30, 33, wood[4])
    cv.vline(2, 31, 34, wood[1])
    cv.p(1, 29, org[4])  # high-vis safety ribbon on tent stake!
    cv.p(1, 34, kuro[0])

    cv.line(41, 20, 46, 31, straw[3])
    cv.line(41, 21, 46, 32, soil[2])
    # Stake 2 (right rear x=45..46, y=30..34)
    cv.vline(46, 30, 33, wood[3])
    cv.vline(45, 31, 34, wood[1])
    cv.p(46, 29, org[3])
    cv.p(46, 34, kuro[0])

    # 3) Broad 3/4 Pitched Olive-Drab Canvas Roof (y=5..22, widening from ridge x=10..37 to eaves x=5..42)
    #    Roof occupies y=5..23 (19px = 45% of tent height!) for unmistakable 3/4 top-plane volume!
    rafter_xs = [10, 19, 28, 37]  # internal wooden/steel tent frame poles pressing upward

    for y in range(6, 22):
        t = (y - 6) / 15.0  # 0.0 at ridgepole -> 1.0 at front eaves
        xL = int(round(10 - 5 * t))
        xR = int(round(37 + 5 * t))
        cv.p(xL - 1, y, moss[0])
        cv.p(xR + 1, y, fol[0])

        for x in range(xL, xR + 1):
            h = phash(x, y, 71)
            # Map x back to ridge coordinate to compute catenary rafter ridges & sag valleys!
            rx = 10.0 + (x - xL) * 27.0 / max(1, (xR - xL))
            dist_rafter = min(abs(rx - rf) for rf in rafter_xs)

            # Top-left sunlight gradient + catenary fabric sag folds
            is_left_lit = x < (xL + xR) // 2 + 3
            if dist_rafter <= 0.8:
                # Raised taut canvas over rafter pole catches warm sunlight!
                c = moss[5] if (y <= 12 and is_left_lit) else (moss[4] if is_left_lit else mid[4])
            elif dist_rafter <= 1.9:
                c = moss[3] if is_left_lit else mid[3]
            else:
                # Catenary valley crease between rafters
                if y >= 15 and not is_left_lit:
                    c = moss[1] if h < 160 else fol[1]
                else:
                    c = moss[2] if (is_left_lit and h < 170) else mid[2]

            # Diagonal fabric tension wrinkle lines radiating from eave corners
            if (x - xL) == (21 - y) // 2 or (xR - x) == (21 - y) // 2:
                c = moss[4] if is_left_lit else moss[1]

            # Stitched khaki canvas repair patch on upper-left roof slope (x=12..16, y=11..14)
            if 12 <= x <= 16 and 11 <= y <= 14:
                if x in (12, 16) or y in (11, 14):
                    c = straw[2] if (x + y) % 2 == 0 else moss[2]  # stitched border
                else:
                    c = straw[4] if x <= 14 else straw[3]

            # Subtle rain/weathering patina near lower eaves
            if y >= 19 and h < 65:
                c = flag[2]

            cv.p(x, y, c)

    # Taut Reinforced Canvas Ridgepole Seam (x=10..37, y=5..6) & Upright Pole Finials
    cv.hline(10, 37, 5, moss[1])
    for x in range(10, 38):
        cv.p(x, 6, straw[4] if x < 26 else straw[3])
        if x % 4 == 0:
            cv.p(x, 7, moss[4])  # ridge grommet reinforcement
    # Protruding steel/wood pole spikes along ridgepole (x=10, 24, 37 at y=3..5)
    for px_pole in (10, 24, 37):
        cv.p(px_pole, 3, steel[5])
        cv.p(px_pole, 4, steel[3])
        cv.p(px_pole - 1, 5, straw[4])
        cv.p(px_pole + 1, 5, moss[2])

    # Scalloped Canvas Eave Valance Fringe (y=21..24, x=5..42) + deep under-eave shadow (y=24..25)
    for x in range(5, 43):
        scallop = (x % 4) in (1, 2)
        cv.p(x, 21, straw[3] if x < 28 else moss[3])  # eave hem tape
        cv.p(x, 22, moss[3] if scallop else moss[2])
        cv.p(x, 23, moss[2] if scallop else moss[0])
        cv.p(x, 24, moss[0] if scallop else kuro[0])

    # 4) Vertical Canvas Front Walls (x=6..41, y=24..41)
    for y in range(24, 42):
        cv.p(6, y, moss[0])
        cv.p(41, y, kuro[1])
        for x in range(7, 41):
            h = phash(x, y, 89)
            # Vertical fabric drape folds every 5px
            fold = (x % 5)
            if x < 24:
                c = moss[3] if fold in (1, 2) else (moss[2] if fold != 4 else moss[1])
            else:
                c = moss[2] if fold == 1 else (mid[1] if fold == 4 else moss[1])
            # Under-eave cast shadow at y=24..25
            if y == 24:
                c = kuro[0]
            elif y == 25:
                c = moss[0]
            # Mud-splashed canvas skirt along bottom ground hem (y=39..41)
            elif y >= 39:
                if y == 41:
                    c = soil[1] if h < 160 else earth[0]
                elif h < 140:
                    c = earth[1] if y == 40 else flag[2]
            cv.p(x, y, c)

    # Rolled-up Mesh Ventilation Window on Left Front Wall (x=8..14, y=27..33)
    cv.rect(8, 28, 14, 33, kuro[1])  # dark mosquito mesh screen
    for wy in range(29, 33):
        for wx in range(9, 14):
            if (wx + wy) % 2 == 0:
                cv.p(wx, wy, flag[1])  # fine mesh weave!
    # Rolled canvas window flap tied at top (y=26..28) with two khaki straps
    cv.hline(8, 14, 26, straw[4])
    cv.hline(8, 14, 27, straw[2])
    cv.vline(9, 26, 28, cedar[4])
    cv.vline(13, 26, 28, cedar[4])

    # 5) Crisp Medical Cross Emblem Placard on Right Front Wall (x=32..39, y=26..33)
    #    White/cream weatherproof vinyl banner tied to tent wall with bold red medical cross!
    cv.rect(32, 26, 39, 33, wh[1])       # placard border
    cv.rect(32, 26, 38, 32, wh[5])       # crisp bright white cloth field
    cv.hline(32, 38, 26, wh[6])
    cv.vline(38, 27, 32, cw[3])          # subtle cloth fold shading on right
    cv.hline(32, 38, 32, cream[4])
    # Corner brass grommets
    cv.p(32, 26, straw[3])
    cv.p(38, 26, straw[3])
    # Bold 5x5 Red Medical Cross centered at (35, 29)
    cv.rect(35, 27, 35, 31, red[3])
    cv.rect(33, 29, 37, 29, red[3])
    # Give cross 1px bevel highlight/depth so it pops cleanly at 1x and 4x!
    cv.p(35, 27, aka[4])
    cv.p(33, 29, aka[4])
    cv.p(35, 29, red[4])
    cv.p(35, 31, red[2])
    cv.p(37, 29, red[2])

    # 6) Parted Tie-Back Fabric Doorway & Shaded Interior Cot + Medical Crates (x=16..30, y=22..41)
    #    Shaded interior floor & back depth (x=18..29, y=24..41)
    cv.rect(18, 24, 29, 41, kuro[0])
    # Interior wooden duckboard / dirt floor at bottom (y=36..41)
    for y in range(36, 42):
        for x in range(19, 29):
            cv.p(x, y, dw[1] if (y % 2 == 0) else soil[0])

    # Interior Left: Shaded Military Field Cot with White Sheet/Pillow & Olive Blanket (x=19..24, y=32..39)
    cv.hline(19, 21, 33, cw[4])      # crisp white field pillow!
    cv.hline(19, 21, 34, cw[2])
    cv.rect(21, 34, 24, 36, mid[3])  # olive medical blanket
    cv.hline(21, 24, 34, mid[4])
    cv.hline(19, 24, 37, wood[3])    # cot wooden side rail
    cv.p(20, 38, steel[2])           # folding X-leg
    cv.p(23, 38, steel[2])

    # Interior Right: Stacked Medical Supply Crate & Warm Hanging Lantern Glow (x=25..28, y=27..39)
    # Warm glowing brass lantern hanging inside tent peak (x=25..26, y=27..29)
    cv.p(25, 26, steel[2])
    cv.p(25, 27, yel[5])
    cv.p(26, 27, yel[4])
    cv.p(25, 28, org[4])
    cv.p(26, 28, org[3])
    # Interior supply crate bathed in warm lantern light (x=25..28, y=33..39)
    cv.rect(25, 33, 28, 38, wood[2])
    cv.hline(25, 28, 33, cedar[4])
    cv.vline(25, 34, 38, wood[4])
    cv.p(26, 35, wh[4])              # tiny medical label inside

    # Parted Draped Tent Door Flaps pulled outward & cinched with rope knots at waist (y=22..41)
    # Center ridge pole split at y=22..24
    for y in range(22, 42):
        # Left flap curves from x=23 at top (y=22) out to x=16..18 at cinch (y=32), then hangs x=16..19
        if y <= 32:
            w_in = 23 - (y - 22) * 5 // 10
        else:
            w_in = 18 + (y - 32) // 5
        for x in range(16, w_in + 1):
            c = moss[4] if x == w_in else (moss[3] if x >= 17 else moss[2])
            if x == w_in - 1:
                c = straw[3]  # inner canvas hem trim!
            cv.p(x, y, c)

        # Right flap mirrors from x=24 at top (y=22) out to x=29..31 at cinch (y=32)
        if y <= 32:
            r_in = 24 + (y - 22) * 5 // 10
        else:
            r_in = 29 - (y - 32) // 5
        for x in range(r_in, 32):
            c = moss[3] if x == r_in else (moss[2] if x <= 30 else moss[1])
            if x == r_in + 1:
                c = straw[2]
            cv.p(x, y, c)

    # Rope Tie-Back Cinch Knots wrapping flaps at y=32..33
    cv.hline(16, 19, 32, straw[5])
    cv.hline(16, 18, 33, cedar[4])
    cv.hline(28, 31, 32, straw[4])
    cv.hline(29, 31, 33, cedar[3])

    # 7) Foreground Taut Guy-Ropes & Driven Ground Stakes (left x=2..6, right x=41..45, y=23..43)
    cv.line(6, 23, 2, 39, cream[4])
    cv.line(7, 24, 3, 39, straw[2])
    # Foreground left stake (x=2..3, y=38..43)
    cv.vline(2, 38, 42, wood[5])
    cv.vline(3, 39, 42, wood[2])
    cv.p(2, 37, org[4])
    cv.hline(1, 4, 43, kuro[0])

    cv.line(41, 23, 45, 39, straw[4])
    cv.line(40, 24, 44, 39, straw[2])
    # Foreground right stake (x=44..45, y=38..43)
    cv.vline(45, 38, 42, wood[4])
    cv.vline(44, 39, 42, wood[1])
    cv.p(45, 37, org[3])
    cv.hline(43, 46, 43, kuro[0])

    return cv


# ==============================================================================
# 5. supply-crates (32x32, 2x2)
#    Stacked olive military wooden/steel supply crates — beveled lid rims,
#    corner steel brackets, stencil stripes, rope lashing, waterproof tarp folds
# ==============================================================================
def build_supply_crates() -> Canvas:
    cv = Canvas(32, 32)

    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    moss = R["moss"]
    mid = R["midori"]
    tile = R["tile"]
    straw = R["straw"]
    cream = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    wh = R["white"]

    # 1) Multi-lobed Grounded Opaque Cast Shadow (y=25..30, x=2..30)
    cv.rect(3, 26, 29, 29, kuro[0])
    cv.hline(4, 28, 30, asph[0])
    cv.p(2, 27, asph[1])
    cv.p(2, 28, asph[0])
    cv.p(30, 27, kuro[0])
    cv.p(30, 28, asph[0])
    cv.p(30, 29, asph[1])

    # 2) Bottom-Left Large Olive/Wood Heavy Military Crate (x=2..20, y=11..27)
    #    a) 3/4 Beveled Slatted Lid Top Plane (x=2..20, y=11..16)
    cv.hline(3, 19, 11, dw[1])
    for y in range(12, 17):
        cv.p(2, y, dw[1])
        cv.p(20, y, kuro[1])
        for x in range(3, 20):
            # Beveled olive-painted perimeter rim + warm cedar inner lid planks
            if y == 12 or x == 3:
                c = moss[4] if x < 14 else moss[3]
            elif y == 16:
                c = moss[3] if x < 14 else moss[2]
            else:
                c = cedar[4] if y == 14 else wood[4]
                if x in (8, 14):
                    c = wood[2]  # plank seam
            cv.p(x, y, c)

    #    b) Crate Front Vertical Face with Recessed Panel, Cross-Brace & Stencil (x=2..20, y=17..27)
    cv.hline(2, 20, 17, dw[1])  # under-lid shadow lip
    for y in range(18, 28):
        cv.p(2, y, dw[1])
        cv.p(20, y, kuro[0])
        for x in range(3, 20):
            # Outer olive-wood structural frame stiles (x=3..4, x=18..19, y=18, y=26..27)
            if x in (3, 4) or x in (18, 19) or y == 18 or y >= 26:
                c = moss[3] if (x <= 4 and y < 26) else (moss[1] if y >= 26 else moss[2])
            else:
                # Recessed wooden slat panel with horizontal plank groove at y=22
                if y == 22:
                    c = dw[2]
                else:
                    c = wood[3] if x < 13 else wood[2]
                # Diagonal wooden batten brace from (5,25) to (15,19)
                if abs((x - 5) - (25 - y) * 5 // 3) <= 1:
                    c = cedar[4] if (x + y) % 2 == 0 else wood[4]
            cv.p(x, y, c)
    cv.hline(3, 19, 27, dw[0])

    #    c) Bolted Corner Steel L-Brackets on Lower-Left Crate
    for bx, by in [(2, 12), (18, 12), (2, 18), (2, 25)]:
        cv.rect(bx, by, bx + 2, by + 1, steel[2])
        cv.p(bx, by, steel[5])      # bright rivet glint!
        cv.p(bx + 2, by + 1, kuro[1])

    #    d) Crisp Yellow/White Military Stencil Stripes & Markings on Front Panel (x=5..12, y=19..21)
    cv.hline(5, 10, 20, yel[4])
    cv.p(6, 21, wh[5])
    cv.p(8, 21, wh[5])
    cv.p(10, 21, yel[3])
    cv.p(12, 20, yel[4])

    # 3) Upper Stacked Supply Crate (x=5..19, y=3..13) + Half-Draped Waterproof Canvas Tarp
    #    a) Left Exposed Wooden/Steel Half of Upper Crate (x=5..12, y=4..13)
    cv.hline(6, 12, 3, dw[1])
    # 3/4 lid top plane (y=4..7)
    for y in range(4, 8):
        cv.p(5, y, dw[1])
        for x in range(6, 13):
            c = cedar[5] if y == 4 else (cedar[4] if y == 5 else wood[4])
            if y == 7:
                c = cedar[5]  # beveled front rim highlight
            cv.p(x, y, c)
    # Upper crate front face (y=8..13)
    for y in range(8, 14):
        cv.p(5, y, dw[1])
        for x in range(6, 13):
            c = wood[2] if y == 8 else (wood[4] if x <= 8 else wood[3])
            if y == 11:
                c = dw[2]  # horizontal slat seam
            cv.p(x, y, c)
    cv.hline(5, 13, 13, dw[0])  # AO shadow sitting on lower crate lid!
    # Corner steel bracket + white stencil dot on upper crate
    cv.rect(5, 4, 6, 5, steel[4])
    cv.rect(5, 8, 6, 9, steel[3])
    cv.p(5, 8, steel[5])
    cv.hline(8, 10, 9, wh[5])

    #    b) Half-Draped Waterproof Slate-Teal/Olive Canvas Tarp cascading diagonally (x=10..24, y=3..19)
    #       Sculpted with 3 distinct hanging fabric ridges & deep shadow folds!
    for y in range(3, 20):
        # Tarp covers x=11..20 on top lid (y=3..8), drapes over right edge down to x=12..24 (y=9..19)
        if y <= 7:
            tx0 = 11 - (y - 3) // 2
            tx1 = 19 + (y - 3) // 2
        elif y <= 14:
            tx0 = 10 + (y - 8) // 3
            tx1 = 21 + (y - 8) // 2
        else:
            tx0 = 12 + (y - 14)
            tx1 = 23 - (y - 15) // 2

        for x in range(tx0, tx1 + 1):
            # Outline edges in dark teal/slate
            if x == tx0 or y == 3 or (y == 19) or (x == tx1):
                cv.p(x, y, mid[0] if x < tx1 else kuro[1])
                continue
            # 3D canvas folds: diagonal fold crests & troughs
            fold_v = (x + y // 2) % 4
            if y <= 7:
                # Sunlit 3/4 top surface of tarp!
                c = mid[6] if fold_v in (0, 1) else (mid[5] if fold_v == 2 else tile[4])
            elif y <= 13:
                c = mid[5] if fold_v == 0 else (mid[4] if fold_v in (1, 2) else mid[2])
            else:
                c = mid[3] if fold_v == 0 else (mid[2] if fold_v == 1 else mid[1])
            cv.p(x, y, c)

    # Brass tarp grommets along bottom hem of tarp
    cv.p(13, 15, yel[4])
    cv.p(17, 17, yel[4])
    cv.p(21, 16, yel[3])

    # 4) Bottom-Right Heavy Pressed-Steel Olive Ammo/Medical Chest (x=15..29, y=16..28)
    #    Overlaps foreground right for rich 3/4 cluster silhouette!
    #    a) 3/4 Steel Lid Top Plane (x=15..29, y=16..20)
    cv.hline(16, 28, 16, moss[0])
    for y in range(17, 21):
        cv.p(15, y, moss[0])
        cv.p(29, y, kuro[1])
        for x in range(16, 29):
            c = moss[5] if (y == 17 and x < 25) else (moss[4] if y <= 18 else moss[3])
            # Pressed steel stiffening ribs on lid top
            if y == 18 and x in (18, 19, 21, 22, 24, 25):
                c = moss[5] if x % 3 != 0 else moss[2]
            cv.p(x, y, c)

    #    b) Pressed-Steel Ammo Case Front Face, Toggle Latches & Hazard Stencil (x=15..29, y=21..28)
    cv.hline(15, 29, 21, kuro[1])  # lid seam
    for y in range(22, 29):
        cv.p(15, y, moss[0])
        cv.p(29, y, kuro[0])
        for x in range(16, 29):
            if y == 28:
                c = kuro[0]
            elif y == 22:
                c = moss[3] if x < 24 else moss[2]
            elif y in (24, 26):
                c = moss[1]  # stamped horizontal steel rib shadow
            else:
                c = moss[2] if x < 25 else moss[1]
            cv.p(x, y, c)

    # Silver steel toggle latches at x=18 and x=26 (y=20..23)
    for lx in (18, 26):
        cv.p(lx, 20, steel[4])
        cv.p(lx, 21, steel[6])
        cv.p(lx, 22, steel[4])
        cv.p(lx, 23, kuro[1])

    # Orange/Yellow Ordinance Stencil Band on Ammo Chest (x=20..24, y=23..25)
    cv.hline(20, 24, 23, org[4])
    cv.hline(20, 24, 24, yel[4])
    cv.p(22, 24, kuro[1])

    # Rope side carry-handle loop on right side (x=29..30, y=23..25)
    cv.p(29, 23, straw[3])
    cv.p(30, 24, straw[4])
    cv.p(29, 25, cedar[2])

    # 5) Criss-Crossed Hemp Rope Lashing binding Upper Crate + Tarp down to Lower Crate!
    #    Vertical/diagonal taut hemp ropes with 1px drop shadow for crisp physical relief
    #    Strap A: goes across upper crate & tarp top (x=9..17, y=3..7) and down front (x=9, y=7..14; x=16, y=7..17)
    cv.line(9, 4, 15, 7, cream[4])
    cv.line(15, 4, 9, 7, straw[4])
    cv.p(12, 5, cream[5])  # rope X-knot highlight on top!
    cv.vline(9, 7, 14, straw[4])
    cv.vline(10, 8, 13, dw[1])  # 1px rope shadow
    cv.vline(15, 7, 16, straw[4])
    cv.vline(16, 8, 15, mid[1])
    # Diagonal lashing across tarp corner
    cv.line(12, 13, 21, 9, straw[5])
    cv.line(12, 14, 21, 10, cedar[3])

    return cv


# ==============================================================================
# 4x QA Contact Sheet Builder (_qa_b1_4x.png)
# ==============================================================================
def paste_alpha(dst: Image.Image, src: Image.Image, ox: int, oy: int) -> None:
    dst.alpha_composite(src, (ox, oy))


def build_qa_sheet(rendered: dict[str, Image.Image]) -> None:
    """Compose a clean dual-background (tarmac + earth) 1x showcase upscaled 4x."""
    w1, h1 = 220, 128
    canvas_1x = Image.new("RGBA", (w1, h1), R["tarmac"][1])
    cpx = canvas_1x.load()

    # Subtle low-contrast asphalt & dirt quarantine roadbed zones for realistic context check
    for y in range(h1):
        for x in range(w1):
            h = phash(x, y, 99)
            if y < 68:
                # Tarmac asphalt zone (top row: vehicles + checkpoint)
                c = R["tarmac"][2] if h < 150 else (R["tarmac"][1] if h < 215 else R["tarmac"][3])
                if y in (36, 37) and (x // 8) % 2 == 0:
                    c = R["lane"][2]  # faded road lane dashes
            else:
                # Packed earth encampment zone (bottom row: quarantine tent + supply crates + checkerboard strip)
                if x < 140:
                    c = R["earth"][1] if h < 150 else (R["earth"][2] if h < 215 else R["earth"][0])
                else:
                    # Neutral dark/mid slate checker box on bottom-right to inspect alpha silhouette cleanly
                    chk = ((x // 4) + (y // 4)) % 2 == 0
                    c = R["asphalt"][2] if chk else R["asphalt"][3]
            cpx[x, y] = c

    frame_c = R["steel"][3]
    slots = [
        ("wreck-sedan-ew", 8, 12),        # 64x32
        ("wreck-sedan-ns", 84, 6),        # 32x48
        ("sandbag-checkpoint", 128, 12),  # 48x32
        ("quarantine-tent", 12, 74),      # 48x48
        ("supply-crates", 76, 82),        # 32x32
        # Duplicate silhouette check on neutral checker pad (right side)
        ("supply-crates", 148, 82),
    ]
    for idx, (slug, sx, sy) in enumerate(slots):
        im = rendered[slug]
        sw, sh = im.size
        if idx < 5:
            for bx in range(sx - 1, sx + sw + 1):
                if 0 <= bx < w1:
                    if 0 <= sy - 1 < h1:
                        cpx[bx, sy - 1] = frame_c
                    if 0 <= sy + sh < h1:
                        cpx[bx, sy + sh] = frame_c
            for by in range(sy - 1, sy + sh + 1):
                if 0 <= by < h1:
                    if 0 <= sx - 1 < w1:
                        cpx[sx - 1, by] = frame_c
                    if 0 <= sx + sw < w1:
                        cpx[sx + sw, by] = frame_c
        paste_alpha(canvas_1x, im, sx, sy)

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    QA_SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(QA_SHEET_PATH)


def main() -> None:
    allowed = load_palette(PALETTE_PATH)

    specs = [
        ("wreck-sedan-ew", build_wreck_sedan_ew(), (64, 32)),
        ("wreck-sedan-ns", build_wreck_sedan_ns(), (32, 48)),
        ("sandbag-checkpoint", build_sandbag_checkpoint(), (48, 32)),
        ("quarantine-tent", build_quarantine_tent(), (48, 48)),
        ("supply-crates", build_supply_crates(), (32, 32)),
    ]

    rendered: dict[str, Image.Image] = {}
    for slug, cv, expected_size in specs:
        out_path = PACK_DIR / slug / f"{slug}.png"
        assert (cv.w, cv.h) == expected_size, (
            f"{slug}: size {(cv.w, cv.h)} != expected {expected_size}"
        )
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        print(
            f"[PASS] {slug:20s} size={rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
        )
        assert rep.ok, f"verify_sprite failed for {slug}: {rep.errors}"
        assert rep.palette_violations == 0
        assert rep.alpha_violations == 0
        assert rep.pure_black_pixels == 0
        assert rep.unique_colors >= 18, (
            f"{slug}: unique_colors={rep.unique_colors} < 18"
        )
        rendered[slug] = cv.to_image()

    build_qa_sheet(rendered)
    print(f"[QA_SHEET] {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
