#!/usr/bin/env python3
"""1-pass Carbon Medium generator for c39_modern_in1 (7 modern_city interior music, hospital & industrial sprites).

Rules enforced:
- True 3/4 top-down perspective (25-45%+ visible top planes, crisp angled depth, sunlit top-left shading).
- Material-tinted outlines (ZERO #000000 pixels).
- 100% locked palette from harness/object-gen-v2/palettes/fable-city.json + strict binary alpha (0 or 255).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [CLEAR] * (w * h)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y * self.w + x] = c

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y * self.w + x][3] == 0:
            self.buf[y * self.w + x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def cast_ground_shadow(self, y_min: int, dx_max: int = 2, dy_max: int = 2) -> None:
        """Cast opaque 2-tone ground shadow (ink[0] core, asphalt[0] soft outer rim) below/right of base."""
        snap = list(self.buf)
        ink0 = P["ink"][0]
        asp0 = P["asphalt"][0]
        for y in range(y_min, self.h):
            for x in range(self.w):
                if snap[y * self.w + x][3] == 255:
                    for oy in range(0, dy_max + 1):
                        for ox in range(0, dx_max + 1):
                            if ox == 0 and oy == 0:
                                continue
                            col = ink0 if (ox <= 1 and oy <= 1) else asp0
                            self.px_under(x + ox, y + oy, col)

    def save(self, name: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        out = OUT_DIR / name
        im.save(out, format="PNG")
        return out


# ---------------------------------------------------------------------------
# 1. mc-ogv2-in-opus-music-drum-kit.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_music_drum_kit() -> Path:
    c = Canvas(32, 32)
    maple = P["maple"]
    red = P["red"]
    cream = P["cream"]
    white = P["white"]
    cool = P["coolwhite"]
    steel = P["steel"]
    kuro = P["kuro"]
    asp = P["asphalt"]
    yellow = P["yellow"]
    orange = P["orange"]
    cedar = P["cedar"]
    navy = P["navy"]

    # Ground shadow pool beneath drum rug / stands
    c.rect(5, 25, 27, 29, asp[0])
    c.rect(7, 26, 25, 28, P["ink"][0])
    c.px(4, 26, asp[0])
    c.px(28, 27, asp[0])

    # Drummer throne tucked behind center (x=13..18, y=2..9)
    c.vline(15, 6, 9, steel[4])
    c.vline(16, 6, 9, kuro[1])
    c.line(15, 8, 13, 10, steel[3])
    c.line(16, 8, 18, 10, steel[2])
    # 3/4 oval padded dark-navy/charcoal stool seat (x=13..18, y=2..5)
    c.hline(14, 17, 2, navy[2])
    c.hline(13, 18, 3, navy[3])
    c.px(14, 3, navy[4])
    c.hline(13, 18, 4, kuro[2])
    c.hline(14, 17, 5, kuro[0])

    # Slender chrome cymbal & hi-hat stand stems (drawn behind drums)
    # Left crash boom stand (x=6..8, y=7..25)
    c.vline(6, 7, 25, steel[5])
    c.vline(7, 8, 25, kuro[1])
    c.line(6, 23, 4, 26, steel[4])
    c.line(7, 23, 9, 26, steel[2])
    # Far-left hi-hat rod & pedal (x=3..4, y=10..27)
    c.vline(3, 10, 26, steel[5])
    c.px(2, 26, steel[3])
    c.rect(3, 25, 5, 27, kuro[2])
    c.px(4, 26, steel[4])  # hi-hat footboard
    # Right ride cymbal stand (x=25..26, y=8..26)
    c.vline(25, 8, 25, steel[5])
    c.vline(26, 9, 25, kuro[1])
    c.line(25, 23, 23, 26, steel[3])
    c.line(26, 23, 28, 26, steel[2])

    # Floor Tom on right (x=21..27, y=14..24): 3/4 white head + deep crimson lacquer shell
    # Crimson cylindrical shell (y=17..23)
    for y in range(17, 24):
        c.px(21, y, maple[2])
        c.px(22, y, red[3])
        c.px(23, y, maple[4])
        c.px(24, y, maple[3])
        c.px(25, y, maple[2])
        c.px(26, y, maple[1])
        c.px(27, y, maple[0])
    # Chrome tension lugs on floor tom + thin floor legs
    c.vline(22, 18, 22, steel[5])
    c.vline(25, 18, 22, steel[4])
    c.hline(22, 26, 23, steel[3])  # bottom chrome hoop
    c.vline(21, 23, 26, steel[4])
    c.vline(27, 23, 26, steel[2])
    # Floor tom 3/4 oval white batter drumhead (x=21..27, y=14..17)
    c.hline(22, 26, 14, steel[4])
    c.hline(21, 27, 15, cool[5])
    c.hline(22, 26, 15, white[6])
    c.hline(21, 27, 16, cool[4])
    c.hline(22, 25, 16, white[5])
    c.hline(22, 26, 17, steel[6])

    # Snare Drum on left (x=4..10, y=14..20) + chrome tripod stand (y=20..26)
    c.vline(7, 20, 25, steel[5])
    c.line(7, 23, 5, 26, steel[4])
    c.line(7, 23, 9, 26, steel[3])
    # Shallow brushed-chrome snare shell (y=17..19)
    for x, scol in [(4, steel[2]), (5, steel[5]), (6, cool[5]), (7, steel[5]), (8, steel[4]), (9, steel[3]), (10, kuro[1])]:
        c.px(x, 18, scol)
        c.px(x, 19, steel[2] if scol != kuro[1] else kuro[0])
    # Snare 3/4 oval coated-white drumhead (x=4..10, y=14..17)
    c.hline(5, 9, 14, steel[4])
    c.hline(4, 10, 15, steel[5])
    c.hline(5, 9, 15, white[6])
    c.hline(4, 10, 16, cool[4])
    c.hline(5, 8, 16, white[6])
    c.hline(5, 9, 17, steel[6])

    # Central Crimson-Lacquered Bass Drum (x=10..21, y=14..27)
    # 1) Curved top crimson shell viewed from above-front (y=14..19)
    for y in range(14, 20):
        x0 = 11 if y == 14 else 10
        x1 = 20 if y == 14 else 21
        for x in range(x0, x1 + 1):
            if x == x0:
                col = maple[1]
            elif x == x1:
                col = maple[0]
            elif y == 14:
                col = red[3] if x < 17 else maple[2]
            elif y == 15:
                col = red[4] if 12 <= x <= 16 else red[3]
            elif y == 16:
                col = maple[4] if 12 <= x <= 17 else maple[3]
            else:
                col = maple[2] if x < 18 else maple[1]
            c.px(x, y, col)
    # Chrome tom-mount post & horizontal tension rods on bass shell top
    c.rect(15, 13, 16, 15, steel[5])
    c.hline(12, 13, 16, cool[5])
    c.hline(18, 19, 16, steel[4])

    # 2) Front resonant cream drumhead + maple hoop in 3/4 perspective (x=10..21, y=18..27)
    for y in range(18, 28):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.6
            dy = (y - 22.5) / 4.8
            r = math.hypot(dx, dy)
            if r <= 1.06:
                if r > 0.86:
                    # Warm maple bass hoop + chrome claw hooks
                    if (x in (11, 20) and y in (20, 25)) or (y == 18 and x in (14, 17)):
                        c.px(x, y, steel[6])
                    else:
                        c.px(x, y, cedar[5] if (x < 16 and y < 23) else (cedar[3] if y < 26 else cedar[1]))
                elif r > 0.74:
                    c.px(x, y, cream[2] if y < 21 else cream[3])
                else:
                    # Cream resonant drumhead
                    col = cream[6] if (x + y) < 38 else (cream[5] if (x + y) < 41 else cream[4])
                    c.px(x, y, col)
    # Resonant port hole (dark mic port on lower-right) + crisp studio crest at center-top
    c.rect(17, 23, 18, 24, kuro[0])
    c.px(16, 23, cream[3])
    c.hline(14, 17, 21, kuro[2])
    c.px(15, 20, red[3])
    # Bass drum front telescopic spurs (left x=9..10, right x=21..22)
    c.line(10, 25, 8, 28, steel[4])
    c.px(8, 28, kuro[0])
    c.line(21, 25, 23, 28, steel[3])
    c.px(23, 28, kuro[0])

    # Twin Mounted Rack Toms above bass drum:
    # Left High Tom (x=10..15, y=8..13) & Right Mid Tom (x=16..21, y=8..14)
    for tx0, tx1, ty_bot in [(10, 15, 13), (16, 21, 14)]:
        # Crimson shell
        for y in range(11, ty_bot + 1):
            c.px(tx0, y, maple[1])
            c.px(tx0 + 1, y, red[4] if y == 11 else red[3])
            c.px(tx0 + 2, y, maple[4])
            c.px(tx0 + 3, y, maple[3])
            c.px(tx0 + 4, y, maple[2])
            c.px(tx1, y, maple[0])
        c.hline(tx0 + 1, tx1 - 1, ty_bot, steel[4])  # bottom chrome rim
        # 3/4 oval white batter head (y=8..11)
        c.hline(tx0 + 1, tx1 - 1, 8, steel[4])
        c.hline(tx0, tx1, 9, steel[5])
        c.hline(tx0 + 1, tx1 - 1, 9, white[6])
        c.hline(tx0, tx1, 10, cool[4])
        c.hline(tx0 + 1, tx1 - 2, 10, white[5])
        c.hline(tx0 + 1, tx1 - 1, 11, steel[6])

    # Hi-Hat Twin Brass Cymbals on far left (x=1..6, y=10..13)
    c.hline(2, 5, 10, yellow[4])
    c.hline(1, 6, 11, yellow[5])
    c.px(3, 10, cream[6])  # bell glint
    c.hline(1, 6, 12, yellow[2])  # crisp seam between top/bottom hats
    c.hline(2, 5, 13, yellow[3])
    c.px(3, 9, steel[6])   # clutch nut

    # Shimmering Brass Crash Cymbal on upper-left (x=2..10, y=3..7)
    for y in range(3, 8):
        for x in range(2, 11):
            nd = math.hypot((x - 6.0) / 4.3, (y - 5.0) / 2.2)
            if nd <= 1.05:
                if nd > 0.85:
                    c.px(x, y, yellow[2] if y >= 5 else yellow[4])
                elif nd < 0.28:
                    c.px(x, y, cream[6])  # bright brass bell
                else:
                    sheen = abs((x - 6.0) + (y - 5.0) * 1.3) < 1.2
                    c.px(x, y, yellow[5] if sheen else (yellow[4] if x < 7 else orange[4]))
    c.px(6, 4, steel[6])  # wingnut

    # Shimmering Brass Ride Cymbal on upper-right (x=21..30, y=4..9)
    for y in range(4, 10):
        for x in range(21, 31):
            nd = math.hypot((x - 25.5) / 4.8, (y - 6.5) / 2.6)
            if nd <= 1.04:
                if nd > 0.86:
                    c.px(x, y, yellow[1] if y >= 7 else yellow[3])
                elif nd < 0.26:
                    c.px(x, y, cream[6])  # bell highlight
                else:
                    sheen = abs((x - 25.5) + (y - 6.5) * 1.4) < 1.3
                    c.px(x, y, yellow[5] if sheen else (yellow[4] if y <= 6 else orange[4]))
    c.px(25, 6, steel[6])

    return c.save("mc-ogv2-in-opus-music-drum-kit.png")


# ---------------------------------------------------------------------------
# 2. mc-ogv2-in-opus-music-guitar-stand.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_music_guitar_stand() -> Path:
    c = Canvas(16, 32)
    red = P["red"]
    maple = P["maple"]
    orange = P["orange"]
    yellow = P["yellow"]
    cream = P["cream"]
    white = P["white"]
    cool = P["coolwhite"]
    steel = P["steel"]
    kuro = P["kuro"]
    asp = P["asphalt"]
    cedar = P["cedar"]
    wood = P["wood"]

    # Ground contact shadow beneath A-frame stand legs (y=26..30, x=2..14)
    c.rect(3, 27, 13, 29, asp[0])
    c.rect(4, 27, 12, 28, P["ink"][0])
    c.px(14, 28, asp[0])
    c.px(2, 28, asp[0])

    # Dark-steel A-frame stand rear strut & neck yoke (behind guitar)
    c.line(9, 12, 13, 27, kuro[1])
    c.line(8, 12, 12, 27, steel[2])
    c.px(13, 27, kuro[0])
    # A-frame horizontal crossbar behind lower body
    c.hline(4, 11, 24, kuro[1])
    # Upper padded neck cradle yoke (x=5..10, y=10..11)
    c.hline(5, 10, 10, kuro[1])
    c.px(5, 11, orange[3])   # amber rubber yoke tip left
    c.px(10, 11, orange[3])  # amber rubber yoke tip right

    # Angled 3/4 Maple Headstock & Tuning Pegs (x=6..11, y=1..6)
    # 1px dark wood 3/4 right-side thickness + warm maple face
    c.vline(7, 2, 5, cedar[5])
    c.vline(8, 1, 5, cedar[6])
    c.vline(9, 1, 4, cedar[4])
    c.vline(10, 2, 5, wood[1])  # 3/4 side depth of headstock
    c.px(7, 1, wood[2])
    # 6 metallic tuning pegs along left edge of headstock
    for py in (1, 3, 5):
        c.px(6, py, cool[5])
    for py in (2, 4):
        c.px(6, py, steel[4])

    # Angled Fretboard Neck (running slightly diagonal from headstock x=7..9 down to body x=6..8, y=6..15)
    c.hline(7, 9, 6, cream[6])  # bone nut
    for y in range(7, 16):
        nx = 7 if y < 11 else 6
        # Rosewood/maple fretboard + silver fret wires + 1px 3/4 right neck depth
        is_fret = (y % 2 == 1)
        c.px(nx, y, cedar[4] if not is_fret else cool[4])
        c.px(nx + 1, y, wood[3] if not is_fret else steel[5])
        c.px(nx + 2, y, wood[1])  # 3/4 neck thickness on right side

    # Curved Double-Cutaway Cherry-Red Sunburst Body turned 3/4 (x=2..13, y=13..26)
    # Row-by-row sculpted Strat/PRS silhouette: (y, x_left, x_right_face, x_right_3d_side)
    # Notice the 2px dark crimson/mahogany side wall on the right & bottom proving 3/4 depth!
    body_rows = [
        (13, 3, 5, 6),    # left upper bass horn tip
        (14, 3, 6, 7),    # bass horn + neck pocket gap + treble horn start
        (15, 3, 11, 12),  # joined upper bouts (treble cutaway horn at x=10..11)
        (16, 3, 11, 12),
        (17, 4, 10, 11),  # sculpted waist curve!
        (18, 3, 10, 12),  # flaring into lower bout
        (19, 2, 11, 13),
        (20, 2, 11, 13),
        (21, 2, 11, 13),
        (22, 2, 11, 13),
        (23, 2, 11, 13),
        (24, 3, 10, 12),
        (25, 4, 9, 11),   # rounded bottom bout + 3/4 bottom rim
    ]
    for y, xl, xrf, xrs in body_rows:
        # Paint 3/4 extruded mahogany/crimson side rim first
        for xs in range(xrf + 1, xrs + 1):
            c.px(xs, y, maple[1] if xs == xrf + 1 else maple[0])
        # Paint cherry-red / amber sunburst top face
        for x in range(xl, xrf + 1):
            if x == xl:
                # Sunlit cream/red top-left bevel outline
                c.px(x, y, red[3] if y < 21 else maple[1])
                continue
            # Distance from warm sunburst center (cx=6.5, cy=20.0)
            dist = math.hypot((x - 6.5) / 3.8, (y - 20.0) / 4.2)
            if dist < 0.42:
                col = yellow[4]
            elif dist < 0.68:
                col = orange[4]
            elif dist < 0.92:
                col = red[4]
            else:
                col = red[3] if (x + y) < 28 else red[2]
            c.px(x, y, col)

    # Bottom 3/4 thickness rim along y=26 (x=5..10)
    c.hline(5, 9, 26, maple[0])
    c.px(4, 25, maple[1])
    # Treble horn notch carve at y=14 (x=10..11) so double-cutaway silhouette pops cleanly!
    c.px(10, 14, red[4])
    c.px(11, 14, maple[2])
    c.px(8, 14, CLEAR)
    c.px(9, 14, CLEAR)
    # Re-lay neck pocket cleanly over y=13..16 (x=6..8)
    for y in range(13, 17):
        c.px(6, y, cedar[4] if y % 2 == 0 else cool[4])
        c.px(7, y, wood[3] if y % 2 == 0 else steel[5])
        c.px(8, y, wood[1])

    # Crisp diagonal gloss highlight on upper bass bout
    c.px(4, 15, white[6])
    c.px(4, 16, red[5])
    c.px(3, 19, red[5])

    # Sculpted Cream Pickguard on right/center face (x=6..10, y=17..23)
    for px_x, px_y, pcol in [
        (8, 16, cream[6]), (9, 16, cream[5]),
        (8, 17, cream[6]), (9, 17, cream[5]),
        (6, 18, cream[6]), (7, 18, cream[6]), (8, 18, cream[5]), (9, 18, cream[5]),
        (6, 19, cream[6]), (7, 19, cream[5]), (8, 19, cream[5]), (9, 19, cream[4]), (10, 19, cream[4]),
        (6, 20, cream[5]), (7, 20, cream[5]), (8, 20, cream[5]), (9, 20, cream[4]), (10, 20, cream[4]),
        (8, 21, cream[5]), (9, 21, cream[4]), (10, 21, cream[3]),
        (9, 22, cream[4]), (10, 22, cream[3]),
    ]:
        c.px(px_x, px_y, pcol)

    # Metallic Pickups (neck & bridge humbucker/single-coils) + Chrome Bridge + Strings + Knobs
    c.hline(6, 8, 17, steel[6])  # neck pickup silver bar
    c.hline(6, 8, 19, kuro[1])   # middle pickup dark coil
    c.px(7, 19, steel[5])
    # Chrome tremolo bridge (x=5..8, y=21..22)
    c.rect(5, 21, 7, 22, steel[6])
    c.px(5, 22, steel[4])
    c.px(7, 22, steel[3])
    # Subtle silver string glint running from neck to bridge
    c.vline(6, 7, 20, white[5])
    # Volume & tone knobs + output jack glint
    c.px(9, 21, white[6])
    c.px(9, 23, cream[5])
    c.px(10, 24, steel[5])

    # Foreground Dark-Steel A-Frame Stand Legs & Padded Lower Cradle Hooks (y=23..28)
    # Left front stand leg & cradle hook (x=2..4, y=24..28)
    c.vline(3, 25, 28, kuro[1])
    c.px(2, 28, kuro[0])
    c.px(3, 24, steel[4])    # upward cradle hook catching guitar bottom-left
    c.px(3, 25, orange[3])   # padded cushion ring
    # Right front stand leg & cradle hook (x=9..11, y=24..28)
    c.vline(10, 25, 28, kuro[1])
    c.px(11, 28, kuro[0])
    c.px(9, 24, steel[4])    # upward cradle hook catching guitar bottom-right
    c.px(9, 25, orange[3])

    return c.save("mc-ogv2-in-opus-music-guitar-stand.png")


# ---------------------------------------------------------------------------
# 3. mc-ogv2-in-r10b-hosp-ct-scanner.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_hosp_ct_scanner() -> Path:
    c = Canvas(48, 48)
    white = P["white"]
    cool = P["coolwhite"]
    cream = P["cream"]
    steel = P["steel"]
    kuro = P["kuro"]
    glass = P["glass"]
    teal = P["teal"]
    tile = P["tile"]
    navy = P["navy"]
    green = P["green"]
    yellow = P["yellow"]
    red = P["red"]
    asp = P["asphalt"]
    ink = P["ink"]

    # Ground shadow under gantry + rightward patient table base
    c.rect(6, 38, 27, 42, asp[0])
    c.rect(8, 39, 25, 41, ink[0])
    c.rect(25, 39, 45, 44, asp[0])
    c.rect(27, 40, 43, 43, ink[0])

    # -----------------------------------------------------------------------
    # A. BULKY SCULPTED 3/4 RING GANTRY (x=3..28, y=4..40)
    # Extruded from rear-left ellipse (cx=12.5, cy=20.0, rx=9.5, ry=15.0)
    # to front-right ellipse (cx=18.5, cy=23.5, rx=9.5, ry=15.0).
    # This gives a broad 8-9px curved cream-white & cool-silver 3/4 upper roof
    # AND curved left side housing!
    # -----------------------------------------------------------------------
    # Gantry heavy floor pedestal skirt first (x=5..26, y=35..40)
    for y in range(35, 41):
        x0 = 5 + (y - 35) // 2
        x1 = 26
        for x in range(x0, x1 + 1):
            if y == 40 or x in (x0, x1):
                c.px(x, y, steel[1] if x < 14 else kuro[0])
            elif x < 12:
                c.px(x, y, steel[4] if y < 38 else steel[3])
            else:
                c.px(x, y, steel[3] if y < 38 else steel[2])

    # Extrude 3/4 torus/cylinder outer housing from back-left (t=0) to front-right (t=1)
    steps = 16
    for s in range(steps + 1):
        t = s / steps
        cx = 12.0 + t * 6.5
        cy = 19.5 + t * 4.0
        rx = 9.2
        ry = 14.5
        is_front = (s == steps)
        for y in range(3, 40):
            for x in range(2, 29):
                nd = math.hypot((x - cx) / rx, (y - cy) / ry)
                if nd <= 1.0:
                    if not is_front:
                        # Sculpted 3/4 top & left upper housing depth!
                        # Determine surface normal angle around ellipse
                        ang = math.atan2((y - cy) / ry, (x - cx) / rx)
                        # Silver metallic mid-seam band along t in [0.42..0.62]
                        if 0.42 <= t <= 0.60:
                            col = steel[5] if ang < -0.5 else (steel[4] if ang < 0.8 else steel[3])
                        elif ang < -1.1:
                            # Sunlit upper top arch crown!
                            col = white[6] if t < 0.7 else cream[6]
                        elif ang < -0.35:
                            col = cream[6] if x < cx + 2 else cool[5]
                        elif ang < 0.35:
                            col = cool[5] if x < cx else cool[4]
                        elif ang < 1.2:
                            col = cool[4] if x < cx else steel[4]
                        else:
                            col = steel[3]
                        c.px(x, y, col)
                    else:
                        # Front-right angled gantry face (cx=18.5, cy=23.5)
                        if nd > 0.90:
                            # Outer bevel of front gantry face
                            c.px(x, y, white[6] if (x < 18 and y < 20) else cool[3])
                        else:
                            # Cream-white clinical molded face
                            if x + y < 38:
                                c.px(x, y, cream[6])
                            elif x + y < 45:
                                c.px(x, y, cool[5])
                            else:
                                c.px(x, y, cool[4] if y < 33 else cool[3])

    # Crisp material-tinted outer contour along gantry silhouette (zero #000000)
    snap_g = list(c.buf)
    for y in range(3, 41):
        for x in range(2, 29):
            if snap_g[y * c.w + x][3] == 255:
                is_edge = any(
                    not c.in_bounds(x + dx, y + dy) or snap_g[(y + dy) * c.w + (x + dx)][3] == 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge and y < 40:
                    if y <= 14 and x <= 20:
                        c.px(x, y, cool[1])  # sunlit top/left soft steel-slate contour
                    else:
                        c.px(x, y, steel[1])

    # Top housing 3/4 architectural details: cooling louvers + teal medical band + status LED bar
    for ly in (7, 9):
        c.hline(9, 13, ly, steel[3])
    # Teal diagnostic accent arc on upper-left shoulder
    for ax, ay in [(6, 15), (7, 14), (8, 13), (9, 12), (10, 12)]:
        c.px(ax, ay, teal[4])
        c.px(ax, ay + 1, teal[3])
    # Top laser-ready status indicator bar (x=16..20, y=9..10)
    c.hline(16, 20, 10, glass[5])
    c.px(18, 10, teal[5])

    # Recessed Glowing Cyan-Lit Circular Bore Opening on front face (cx=18.5, cy=23.5, rx=5.4, ry=7.6)
    bcx, bcy = 18.5, 23.5
    brx, bry = 5.4, 7.6
    for y in range(15, 33):
        for x in range(12, 25):
            nd = math.hypot((x - bcx) / brx, (y - bcy) / bry)
            if nd <= 1.08:
                if nd > 0.88:
                    # Chamfered silver/cream funnel lip
                    c.px(x, y, steel[2] if (x < bcx and y < bcy) else white[6])
                elif nd > 0.72:
                    # Glowing cyan diagnostic LED ring inside gantry bore!
                    c.px(x, y, glass[6] if (x + y) % 2 == 0 else teal[5])
                else:
                    # 3/4 inner tunnel cylinder wall: we see the right/bottom inner wall lit in cyan,
                    # and deep dark tunnel recess toward rear-left!
                    shift_d = math.hypot((x - (bcx - 1.8)) / (brx * 0.65), (y - (bcy - 1.0)) / (bry * 0.65))
                    if shift_d < 0.72:
                        c.px(x, y, glass[0] if x < 17 else glass[1])
                    elif shift_d < 1.02:
                        c.px(x, y, glass[3] if y > bcy else teal[3])
                    else:
                        c.px(x, y, glass[5] if x >= bcx else glass[4])

    # Touchscreen operator panel & red E-stop on front-left gantry cheek (x=10..13, y=20..25)
    c.rect(10, 20, 12, 24, kuro[1])
    c.rect(10, 21, 12, 23, glass[2])
    c.px(11, 21, teal[5])
    c.px(11, 22, glass[6])
    c.px(11, 19, red[4])  # red emergency stop button

    # -----------------------------------------------------------------------
    # B. SLEEK MOTORIZED PADDED PATIENT TABLE EXTENDING RIGHTWARD (x=16..45, y=22..42)
    # Emerges directly out of the glowing bore at x=16 and extends right to x=45!
    # -----------------------------------------------------------------------
    # Motorized Pedestal Column & Weighted Base under table (x=26..44, y=32..42)
    # Wide beveled floor base plate (x=25..44, y=38..42)
    for y in range(38, 43):
        bx0 = 26 if y == 38 else 25
        bx1 = 43 if y == 38 else 44
        for x in range(bx0, bx1 + 1):
            if y == 42 or x in (bx0, bx1):
                c.px(x, y, kuro[0] if y >= 41 else steel[1])
            elif y == 38:
                c.px(x, y, cool[5] if x < 38 else steel[5])
            elif y == 39:
                c.px(x, y, steel[4] if x < 37 else steel[3])
            else:
                c.px(x, y, steel[2])
    # Foot-pedal switches on floor base
    c.hline(31, 33, 40, teal[4])
    c.hline(36, 38, 40, yellow[4])

    # Angled cream/silver telescopic pedestal column (x=29..39, y=32..39)
    for y in range(32, 39):
        for x in range(29, 40):
            if x == 29:
                c.px(x, y, steel[1])
            elif x == 39:
                c.px(x, y, kuro[1])
            elif x in (30, 31):
                c.px(x, y, cool[5])
            elif x <= 36:
                c.px(x, y, cool[4] if y % 3 != 0 else steel[4])
            else:
                c.px(x, y, steel[3])

    # Patient Couch Cradle & Blue-Teal Medical Mat in 3/4 Top-Down (x=16..45, y=22..32)
    # Visible horizontal top surface: y=22..29 (8px broad top plane!), front skirt: y=30..32
    for y in range(22, 33):
        x0 = 17 if y in (22, 32) else 16
        x1 = 44 if y in (22, 32) else 45
        for x in range(x0, x1 + 1):
            # Outer perimeter
            if y == 22:
                c.px(x, y, steel[2] if x > 22 else glass[3])
                continue
            if y == 32 or x == x1:
                c.px(x, y, steel[1] if x < 44 else kuro[0])
                continue
            if x == x0 and y >= 29:
                c.px(x, y, steel[2])
                continue

            # Front sculpted cream/silver cradle skirt (y=29..31)
            if y == 29:
                c.px(x, y, white[6] if x > 21 else glass[6])  # crisp front cradle lip catching bore glow on left
            elif y == 30:
                c.px(x, y, teal[4] if 22 <= x <= 42 else cool[4])  # sleek medical teal trim stripe
            elif y == 31:
                c.px(x, y, cool[3] if x < 39 else steel[3])
            else:
                # y=23..28: 3/4 top surface of cradle + padded blue-teal medical mattress!
                if y in (23, 28) and x > 20:
                    # White sculpted side rails of cradle
                    c.px(x, y, white[6] if y == 23 else cool[5])
                else:
                    # Blue-teal padded patient mat (x=17..43, y=24..27)
                    if x <= 21:
                        # Contoured white/cyan-lit head cradle inside bore mouth!
                        c.px(x, y, glass[6] if x <= 18 else (white[6] if y <= 25 else cool[4]))
                    elif 33 <= x <= 35:
                        # Raised ergonomic knee bolster cushion
                        c.px(x, y, teal[5] if y <= 25 else teal[4])
                    elif x == 28:
                        # Velcro patient safety strap across midsection
                        c.px(x, y, navy[2] if y < 27 else navy[1])
                    else:
                        # Quilted blue-teal medical cushion
                        c.px(x, y, teal[4] if (y <= 25 and (x + y) % 5 != 0) else (tile[4] if y == 26 else teal[3]))

    # Subtle cyan bore-light reflection cast onto head cushion & inner cradle (x=16..20)
    c.hline(16, 19, 23, glass[5])
    c.hline(16, 19, 28, glass[5])

    return c.save("mc-ogv2-in-r10b-hosp-ct-scanner.png")


# ---------------------------------------------------------------------------
# 4. mc-ogv2-in-r10b-hosp-op-table.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_hosp_op_table() -> Path:
    c = Canvas(48, 32)
    teal = P["teal"]
    tile = P["tile"]
    glass = P["glass"]
    white = P["white"]
    cool = P["coolwhite"]
    steel = P["steel"]
    kuro = P["kuro"]
    asp = P["asphalt"]
    ink = P["ink"]
    orange = P["orange"]
    green = P["green"]

    # Soft 2-tone ground shadow under wide weighted surgical base & overhang
    c.rect(9, 25, 39, 29, asp[0])
    c.rect(11, 26, 37, 28, ink[0])
    c.px(8, 27, asp[0])
    c.px(40, 27, asp[0])

    # Wide Weighted Stainless Floor Base (x=11..37, y=23..27)
    for y in range(23, 28):
        bx0 = 13 if y == 23 else (12 if y == 24 else 11)
        bx1 = 35 if y == 23 else (36 if y == 24 else 37)
        for x in range(bx0, bx1 + 1):
            if y == 27:
                c.px(x, y, kuro[0])  # dark rubber floor seal gasket
            elif x in (bx0, bx1):
                c.px(x, y, steel[1])
            elif y == 23:
                c.px(x, y, steel[3])
            elif y == 24:
                c.px(x, y, cool[5] if x < 28 else steel[5])  # sunlit 3/4 base top plane
            elif y == 25:
                c.px(x, y, white[6] if 14 <= x <= 26 else cool[4])  # base bevel highlight
            else:
                c.px(x, y, steel[4] if x < 26 else steel[3])
    # Floor lock brake pedal (left) & green power LED (right) on surgical base
    c.rect(14, 25, 16, 26, orange[4])
    c.px(16, 26, orange[2])
    c.px(33, 25, green[4])

    # Central Hydraulic Telescopic Stainless Column (x=20..28, y=16..24)
    cyl_cols = [steel[1], steel[4], cool[5], white[6], steel[5], steel[4], steel[3], steel[2], kuro[1]]
    for y in range(16, 25):
        for i, scol in enumerate(cyl_cols):
            x = 20 + i
            if y in (17, 21) and 0 < i < 8:
                # Black rubber accordion bellows / telescopic ring seams
                c.px(x, y, kuro[1] if i > 3 else kuro[2])
            else:
                c.px(x, y, scol)

    # Under-table articulated steel sub-frame & hydraulic tilt struts (x=10..38, y=15..17)
    c.rect(11, 15, 37, 16, kuro[1])
    c.hline(12, 36, 15, steel[3])
    c.line(15, 16, 20, 19, steel[4])  # left hydraulic tilt ram
    c.line(33, 16, 28, 19, steel[3])  # right hydraulic tilt ram

    # Rear accessory rail glimpse along north edge (y=4, x=11..41)
    c.hline(11, 41, 4, steel[3])

    # -----------------------------------------------------------------------
    # SEGMENTED 3/4 TOP-DOWN PADDED SURGICAL MATTRESS (y=5..15 -> 11px top plane!)
    # 1) Contoured Head Rest on LEFT (x=2..9, y=6..13) + neck articulation hinge (x=9..10)
    # 2) Torso & Pelvic Sections in CENTER (x=10..34, y=5..14) + White Sterile Sheet
    # 3) Articulated Split Leg Rests on RIGHT (x=35..45, y=5..14)
    # -----------------------------------------------------------------------
    # 1) Contoured Head Rest (x=2..8, y=6..13)
    for y in range(6, 14):
        hx0 = 3 if y in (6, 13) else 2
        for x in range(hx0, 9):
            if y == 6 or x == hx0:
                c.px(x, y, tile[1])
            elif y == 13:
                c.px(x, y, teal[2])
            elif y == 12:
                c.px(x, y, teal[5])  # front cushion bevel
            else:
                # Contoured face/occiput cradle depression in center of headrest
                if 4 <= x <= 6 and 8 <= y <= 10:
                    c.px(x, y, teal[2] if y == 8 else teal[3])
                else:
                    c.px(x, y, teal[4] if y <= 9 else glass[4])
    # Chrome neck articulation hinge bar (x=9, y=7..12)
    c.vline(9, 7, 12, steel[5])
    c.px(9, 12, kuro[1])

    # 2) Main Torso & Pelvic Segmented Mattress (x=10..34, y=5..14)
    for y in range(5, 15):
        for x in range(10, 35):
            if y == 5:
                c.px(x, y, tile[1])
            elif x in (10, 22, 34):
                # Segment cushion seams
                c.px(x, y, tile[1] if y < 13 else kuro[1])
            elif y == 14:
                c.px(x, y, teal[2])  # mattress front thickness
            elif y == 13:
                c.px(x, y, teal[5] if x < 28 else glass[4])  # sunlit front cushion bevel
            elif y == 6:
                c.px(x, y, glass[5] if x < 25 else teal[4])
            else:
                c.px(x, y, teal[4] if (x + y) % 6 != 0 else teal[3])

    # 3) Contoured Twin/Split Leg Rests on RIGHT (x=35..45, y=5..14)
    for y in range(5, 15):
        lx1 = 44 if y in (5, 14) else 45
        for x in range(35, lx1 + 1):
            if y in (5, 9) or x == lx1:
                # Split seam at y=9 divides upper/lower leg pads!
                c.px(x, y, tile[1] if x < lx1 else kuro[1])
            elif y == 14:
                c.px(x, y, teal[2])
            elif y in (8, 13):
                c.px(x, y, teal[5] if x < 42 else teal[4])
            else:
                c.px(x, y, teal[4] if x < 41 else teal[3])

    # Brushed Stainless-Steel Front Accessory Rail (x=10..43, y=15..16)
    # Mounted on short chrome standoffs at x=11, 21, 33, 42
    c.hline(10, 43, 15, white[6])
    c.hline(10, 43, 16, steel[3])
    for rx in (11, 21, 33, 42):
        c.px(rx, 14, kuro[1])
        c.px(rx, 15, cool[5])
        c.px(rx, 16, kuro[0])

    # Crisp White Draped Sterile Surgical Sheet folded across midsection (x=15..28, y=5..17)
    # Overlaps mattress top and drapes cleanly 2px over the front rail!
    for y in range(5, 18):
        for x in range(15, 29):
            if y == 5:
                c.px(x, y, cool[2])
            elif x in (15, 28):
                c.px(x, y, cool[3] if y < 14 else cool[2])
            elif y == 17:
                c.px(x, y, cool[2])  # crisp lower hem shadow
            elif y in (13, 14):
                # Bright 3/4 fold over front mattress edge
                c.px(x, y, white[6])
            elif y in (15, 16):
                # Vertical front drape with pale-cyan sterile boundary stripe at y=16
                c.px(x, y, glass[5] if y == 16 and 16 < x < 27 else cool[4])
            else:
                # Broad sunlit sterile white top drape with subtle cloth crease
                crease = (x == 20 and 7 <= y <= 11) or (x == 24 and 8 <= y <= 12)
                c.px(x, y, cool[4] if crease else (white[6] if (x + y) < 34 else white[5]))

    return c.save("mc-ogv2-in-r10b-hosp-op-table.png")


# ---------------------------------------------------------------------------
# 5. mc-ogv2-in-r10b-mci-hosp-bed-e.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_hosp_bed_e() -> Path:
    """Horizontal 3/4 hospital inpatient bed: HEAD on LEFT (west), FOOT on RIGHT (east)."""
    c = Canvas(32, 32)
    cream = P["cream"]
    white = P["white"]
    cool = P["coolwhite"]
    glass = P["glass"]
    blue = P["blue"]
    tile = P["tile"]
    teal = P["teal"]
    steel = P["steel"]
    kuro = P["kuro"]
    asp = P["asphalt"]
    ink = P["ink"]
    cedar = P["cedar"]

    # Ground contact shadow beneath frame & 4 casters (x=3..30, y=24..29)
    c.rect(4, 25, 29, 28, asp[0])
    c.rect(5, 26, 27, 27, ink[0])
    c.px(3, 27, asp[0])
    c.px(30, 27, asp[0])

    # Rear casters peeking at back (y=22..24)
    c.rect(6, 22, 7, 24, kuro[1])
    c.rect(24, 22, 25, 24, kuro[1])

    # Rear chrome safety rail peeking along far (north) side of mattress (x=9..21, y=5..7)
    c.hline(9, 21, 5, cool[5])
    c.hline(9, 21, 6, steel[3])
    for rx in (10, 15, 20):
        c.px(rx, 7, steel[3])

    # 1) PALE CREAM HEADBOARD ON LEFT / WEST (x=2..5, y=3..22)
    # Angled in 3/4 view: rear post at (x=3..4, y=3..7), stepping down-left to front post (x=2..4, y=7..22)
    c.rect(3, 3, 5, 19, cream[5])
    c.rect(2, 6, 4, 22, cream[5])
    # Outline & 3/4 top/front bevels of cream headboard
    c.hline(3, 5, 3, cream[2])
    c.hline(3, 5, 4, cream[6])   # sunlit top arch of headboard
    c.vline(2, 6, 22, cream[2])
    c.vline(3, 6, 21, cream[6])  # sunlit front-left vertical stile
    c.px(2, 5, cream[3])
    # Molded recessed bumper slot in headboard + blue medical stripe
    c.vline(4, 7, 17, cream[4])
    c.vline(5, 5, 15, cream[3])
    c.px(4, 8, blue[4])
    c.px(4, 9, blue[4])

    # 2) BROAD 3/4 MATTRESS TOP: WHITE SHEET, PLUMP PILLOW (LEFT) & SKY-BLUE BLANKET (x=5..27, y=7..20)
    for y in range(7, 21):
        for x in range(5, 28):
            if y == 7:
                c.px(x, y, cool[2] if x < 13 else tile[2])
                continue
            # Head / white sheet zone on left (x=5..11)
            if x <= 10:
                if y >= 19:
                    c.px(x, y, cool[3])
                elif y == 18:
                    c.px(x, y, white[6])
                else:
                    c.px(x, y, white[5] if y <= 14 else cool[4])
            # Crisp white folded turn-down top sheet cuff (x=11..13)
            elif x <= 13:
                if x == 13 and 8 <= y <= 19:
                    c.px(x, y, cool[3] if y >= 18 else cool[4])  # crisp cuff edge shadow
                elif y >= 19:
                    c.px(x, y, cool[4])
                else:
                    c.px(x, y, white[6] if x == 11 else white[5])
            # Sky-blue quilted hospital blanket across broad 3/4 mattress top (x=14..27)
            else:
                if y == 20:
                    c.px(x, y, blue[2])  # tucked bottom edge
                elif y == 19:
                    c.px(x, y, blue[3] if x % 3 != 0 else tile[3])  # vertical front blanket drape
                elif y == 18:
                    c.px(x, y, glass[6] if x < 24 else glass[5])  # sunlit 3/4 front fold highlight!
                elif y == 8:
                    c.px(x, y, glass[5])
                else:
                    # Subtle woven hospital blanket diamond/quilt texture
                    q = (x + y) % 5
                    if q == 0:
                        c.px(x, y, glass[5])
                    elif q == 3:
                        c.px(x, y, tile[4])
                    else:
                        c.px(x, y, blue[5] if x < 23 else blue[4])

    # Plump White Pillow resting against left headboard (x=5..10, y=9..16)
    for y in range(9, 17):
        px0 = 6 if y in (9, 16) else 5
        px1 = 9 if y in (9, 16) else 10
        for x in range(px0, px1 + 1):
            if y == 9 or x == px0:
                c.px(x, y, cool[3])
            elif y == 16 or x == px1:
                c.px(x, y, cool[4])
            elif x <= 8 and y <= 13:
                c.px(x, y, white[6])  # plump sunlit pillow crown
            else:
                c.px(x, y, white[5])
    c.px(7, 13, cool[4])  # soft head-indent dimple

    # 3) LOWER PALE-CREAM FOOTBOARD ON RIGHT / EAST (x=27..29, y=8..23) + Patient Chart
    for y in range(8, 24):
        for x in range(27, 30):
            if y == 8:
                c.px(x, y, cream[2])
            elif y == 9:
                c.px(x, y, cream[6] if x < 29 else cream[4])
            elif x == 29 or y == 23:
                c.px(x, y, cream[1])
            elif x == 27:
                c.px(x, y, cream[5] if y < 19 else cream[4])
            else:
                c.px(x, y, cream[4])
    # Clip-on medical chart hanging on footboard exterior (x=28..30, y=12..17)
    c.rect(28, 12, 30, 17, cedar[3])
    c.px(29, 12, steel[6])  # silver clipboard clip
    c.rect(28, 13, 29, 16, white[6])
    c.px(29, 14, teal[4])   # vitals line on chart

    # 4) RAISED CHROME SIDE SAFETY RAIL IN FOREGROUND (x=9..22, y=15..20)
    # Open tubular design so the white sheet cuff & sky-blue blanket remain clearly visible behind!
    c.hline(10, 21, 15, white[6])  # bright tubular chrome top rail
    c.hline(9, 22, 16, steel[4])
    c.px(9, 16, white[6])
    c.px(22, 16, steel[3])
    for rx in (9, 13, 17, 22):
        c.vline(rx, 17, 20, cool[5] if rx in (9, 13) else steel[4])
    c.hline(9, 22, 20, steel[4])

    # 5) STEEL BED CHASSIS SKIRT & DARK MEDICAL CASTER WHEELS (y=21..27)
    c.hline(3, 27, 21, cool[4])
    c.hline(3, 28, 22, steel[3])
    c.hline(4, 27, 23, kuro[1])
    # Red emergency CPR release lever on frame center
    c.hline(15, 17, 22, P["red"][4])
    # Front-left caster wheel (x=3..5, y=23..27)
    c.hline(3, 4, 23, steel[5])
    c.rect(3, 24, 5, 26, kuro[1])
    c.px(4, 25, steel[4])
    c.px(3, 26, kuro[0])
    # Front-right caster wheel (x=26..28, y=23..27)
    c.hline(26, 27, 23, steel[5])
    c.rect(26, 24, 28, 26, kuro[1])
    c.px(27, 25, steel[4])
    c.px(28, 26, kuro[0])

    return c.save("mc-ogv2-in-r10b-mci-hosp-bed-e.png")


# ---------------------------------------------------------------------------
# 6. mc-ogv2-in-r11-ind-lathe.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_ind_lathe() -> Path:
    """Modern enclosed industrial CNC metal lathe in 3/4 top-down (32x32)."""
    c = Canvas(32, 32)
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    teal = P["teal"]
    tile = P["tile"]
    glass = P["glass"]
    kuro = P["kuro"]
    asp = P["asphalt"]
    ink = P["ink"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    red = P["red"]

    # Ground shadow beneath heavy cast-iron machine base (x=3..30, y=25..30)
    c.rect(4, 26, 29, 29, asp[0])
    c.rect(5, 27, 27, 28, ink[0])
    c.px(30, 27, asp[0])
    c.px(30, 28, asp[0])

    # -----------------------------------------------------------------------
    # 1) VISIBLE SLOPED COOL-GREY & TEAL TOP HOUSING ROOF (x=2..28, y=5..12 -> 8px top plane!)
    # Left headstock hood (x=2..9): industrial teal enameled steel
    # Center/right enclosure roof (x=10..27): cool-grey sheet metal sloping slightly forward
    # -----------------------------------------------------------------------
    for y in range(5, 13):
        x0 = 3 if y == 5 else 2
        x1 = 27 if y == 5 else 28
        for x in range(x0, x1 + 1):
            if y == 5:
                c.px(x, y, teal[1] if x <= 9 else steel[2])
            elif x == x0:
                c.px(x, y, teal[1])
            elif x == x1:
                c.px(x, y, kuro[0])
            elif x <= 9:
                # Teal spindle headstock roof
                if y == 12:
                    c.px(x, y, glass[5])  # sunlit front-top bevel of teal hood
                elif y <= 7:
                    c.px(x, y, teal[4] if x < 8 else teal[3])
                else:
                    c.px(x, y, teal[3] if (x + y) % 4 != 0 else tile[3])
            elif x == 10:
                # Panel seam between teal headstock & cool-grey enclosure
                c.px(x, y, kuro[1] if y < 12 else steel[3])
            else:
                # Sloped cool-grey sheet-metal enclosure roof
                if y == 12:
                    c.px(x, y, cool[5] if x < 24 else steel[5])  # bright 3/4 roof lip
                elif x >= 26:
                    c.px(x, y, steel[3])
                else:
                    band = (x + y * 2) % 8
                    c.px(x, y, cool[4] if band in (0, 1, 2) else (steel[5] if band in (3, 4, 5) else steel[4]))

    # Recessed motor exhaust vent on left teal roof (x=4..7, y=7..9)
    c.rect(4, 7, 7, 9, kuro[1])
    c.hline(4, 7, 8, teal[2])
    # Top enclosure sliding-door rail seam (x=11..20, y=10)
    c.hline(11, 20, 10, steel[2])

    # Amber Status Beacon Tower mounted on roof (x=8..10, y=1..6)
    c.rect(8, 5, 10, 6, kuro[1])     # flange mount
    c.hline(8, 10, 4, green[4])      # lower green cycle-OK ring
    c.px(10, 4, green[2])
    c.hline(8, 10, 2, yellow[5])     # bright amber beacon dome
    c.hline(8, 10, 3, orange[4])
    c.px(8, 2, white[6])             # crisp beacon specular glint
    c.px(9, 1, yellow[4])            # rounded beacon cap

    # -----------------------------------------------------------------------
    # 2) UPPER ENCLOSURE FRONT: TEAL HEADSTOCK + SLIDING WINDOW DOOR + CNC PENDANT (y=13..22)
    # -----------------------------------------------------------------------
    for y in range(13, 23):
        # Right 3/4 side return wall (x=27..28)
        c.px(27, y, steel[2])
        c.px(28, y, kuro[0])
        # Left teal headstock face (x=2..7)
        c.px(2, y, teal[0])
        for x in range(3, 8):
            c.px(x, y, teal[3] if x < 6 and y < 20 else teal[2])
        # Sliding cool-grey operator door (x=8..20)
        for x in range(8, 21):
            c.px(x, y, cool[4] if y < 15 else steel[4])
        # Right angled CNC control console face (x=21..26)
        for x in range(21, 27):
            c.px(x, y, steel[3] if x > 21 else kuro[1])

    # Yellow high-voltage / spindle badge on left teal headstock (x=4..5, y=15..16)
    c.rect(4, 15, 5, 16, yellow[4])
    c.px(5, 16, orange[3])
    # Sliding door top & bottom heavy guide tracks + vertical grab handle
    c.hline(8, 20, 22, kuro[1])
    c.vline(19, 15, 20, kuro[0])  # ergonomic door pull bar
    c.vline(20, 15, 20, steel[5])

    # RECESSED SAFETY-GLASS VIEWING WINDOW (x=9..18, y=14..20)
    c.rect(9, 14, 18, 20, kuro[0])
    # Lit machining chamber interior (x=10..17, y=15..19)
    for y in range(15, 20):
        for x in range(10, 18):
            c.px(x, y, glass[2] if y <= 16 else kuro[2])
    # Top chamber LED worklight bar
    c.hline(11, 16, 15, glass[5])

    # Spinning Steel 3-Jaw Chuck on left inside window (x=10..12, y=16..19) + bright workpiece (x=13..15, y=17..18)
    c.rect(10, 16, 12, 19, steel[4])
    c.hline(10, 12, 16, cool[5])   # top jaw highlight
    c.hline(10, 12, 17, white[6])  # spinning specular streak
    c.hline(10, 12, 19, steel[2])  # bottom jaw shadow
    # Turned cylindrical alloy shaft held in chuck
    c.hline(13, 15, 17, white[6])
    c.hline(13, 15, 18, steel[4])

    # Angled Turret Toolholder & Brass Coolant Nozzle on upper-right inside window (x=15..17, y=15..17)
    c.rect(16, 15, 17, 16, steel[3])
    c.px(15, 16, yellow[4])  # brass coolant nozzle tip
    # Crisp cyan/white coolant spray jet hitting spinning workpiece!
    c.px(14, 16, glass[6])
    c.px(15, 17, glass[5])
    c.px(14, 19, glass[5])   # splashing coolant droplet

    # RIGHT-SIDE ANGLED CNC CONTROL KEYPAD & GLOWING READOUT SCREEN (x=21..26, y=13..21)
    c.frame(21, 13, 26, 21, kuro[1])
    # Glowing green/cyan CNC coordinate screen (x=22..25, y=14..16)
    c.rect(22, 14, 25, 16, glass[0])
    c.hline(22, 24, 14, teal[5])
    c.px(25, 14, green[5])
    c.hline(22, 25, 15, green[4])
    c.px(23, 16, glass[5])
    # Tactile keypad matrix + Cycle Start (green), Feed Hold (amber), E-Stop (red) & MPG wheel
    c.px(22, 18, cool[4])
    c.px(23, 18, cool[4])
    c.px(24, 18, yellow[4])
    c.px(25, 18, green[4])
    c.px(22, 20, red[4])     # red mushroom E-stop
    c.rect(24, 19, 25, 20, steel[5])  # silver MPG jog handwheel

    # -----------------------------------------------------------------------
    # 3) HEAVY STEEL BASE CABINET & CHIP PAN (x=2..28, y=23..28)
    # -----------------------------------------------------------------------
    for y in range(23, 28):
        for x in range(2, 29):
            if x == 2 or x == 28 or y == 27:
                c.px(x, y, kuro[0])
            elif y == 23:
                c.px(x, y, teal[4] if x <= 20 else steel[4])  # industrial teal accent trim along chip pan lip
            elif x >= 26:
                c.px(x, y, kuro[1])
            else:
                c.px(x, y, kuro[2] if y < 26 else kuro[1])
    # Recessed hydraulic louver grille on lower-left (x=4..9, y=24..26)
    for lx in range(4, 10, 2):
        c.vline(lx, 24, 26, kuro[0])
    # Coolant/chip drawer recessed pull handle (x=12..18, y=25)
    c.hline(12, 18, 25, steel[5])
    # Heavy leveling feet pads
    c.rect(3, 27, 5, 28, kuro[0])
    c.px(4, 27, steel[3])
    c.rect(24, 27, 26, 28, kuro[0])
    c.px(25, 27, steel[3])

    return c.save("mc-ogv2-in-r11-ind-lathe.png")


# ---------------------------------------------------------------------------
# 7. mc-ogv2-in-r11-train-cab-seat-w.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_train_cab_seat_w() -> Path:
    """Subway/train driver's ergonomic swivel cab seat facing LEFT (west) in 3/4 top-down (16x32)."""
    c = Canvas(16, 32)
    navy = P["navy"]
    blue = P["blue"]
    kuro = P["kuro"]
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    asp = P["asphalt"]
    ink = P["ink"]
    yellow = P["yellow"]
    orange = P["orange"]

    # Ground shadow beneath bolted pedestal plate (x=3..14, y=26..30)
    c.rect(4, 27, 14, 29, asp[0])
    c.rect(5, 27, 13, 28, ink[0])
    c.px(3, 28, asp[0])
    c.px(14, 28, asp[0])

    # -----------------------------------------------------------------------
    # 1) BOLTED FLOOR PLATE & BRUSHED-STEEL PNEUMATIC PEDESTAL (y=20..29)
    # -----------------------------------------------------------------------
    # 3/4 Oval/Octagonal Bolted Steel Floor Flange (x=3..13, y=25..29 -> 5px 3/4 base!)
    c.hline(5, 11, 25, steel[2])
    c.hline(4, 12, 26, cool[4])  # sunlit upper base plane
    c.hline(3, 13, 27, steel[4])
    c.hline(4, 12, 28, steel[2])
    c.hline(5, 11, 29, kuro[0])
    c.px(3, 27, steel[1])
    c.px(13, 27, kuro[0])
    # 4 bright corner anchor bolts on floor flange
    for bx, by in [(5, 26), (11, 26), (5, 28), (11, 28)]:
        c.px(bx, by, white[6] if by == 26 else steel[5])

    # Central Brushed-Steel Pneumatic Column + Accordion Suspension Boot (x=6..10, y=20..26)
    col_ramp = [steel[1], cool[5], steel[5], steel[3], kuro[1]]
    for y in range(20, 27):
        for i, scol in enumerate(col_ramp):
            x = 6 + i
            if y in (21, 23) and 0 < i < 4:
                # Ribbed black rubber suspension bellows
                c.px(x, y, kuro[2] if i == 1 else kuro[1])
            else:
                c.px(x, y, scol)

    # Under-seat mechanical swivel & height-adjust lever (x=4..11, y=19..20)
    c.rect(5, 19, 11, 20, kuro[1])
    c.hline(6, 10, 19, steel[3])
    c.px(4, 20, orange[4])  # orange ergonomic height/swivel adjustment lever tip!
    c.px(5, 20, steel[4])

    # -----------------------------------------------------------------------
    # 2) FAR (NORTH) ARMREST PEEKING BEHIND SEAT (x=4..10, y=10..12)
    # Immediately establishes 3/4 depth across the seat width!
    # -----------------------------------------------------------------------
    c.hline(5, 10, 10, kuro[1])
    c.hline(4, 10, 11, kuro[3])
    c.px(4, 11, asp[4])
    c.hline(5, 10, 12, kuro[0])

    # -----------------------------------------------------------------------
    # 3) CONTOURED NAVY/CHARCOAL PADDED SEAT CUSHION (x=2..11, y=12..19)
    # Broad 3/4 top cushion (y=12..17) facing LEFT (west) with waterfall front lip!
    # -----------------------------------------------------------------------
    for y in range(12, 19):
        x0 = 3 if y in (12, 18) else 2
        for x in range(x0, 12):
            if y == 12:
                c.px(x, y, navy[1])
            elif y == 18:
                c.px(x, y, kuro[0] if x > 3 else navy[0])
            elif x == x0:
                # Rounded waterfall front cushion edge facing west
                c.px(x, y, navy[3] if y <= 15 else navy[1])
            elif y == 17:
                # Cushion side bolster thickness
                c.px(x, y, navy[2] if x < 8 else navy[1])
            elif y == 13:
                # Sunlit far thigh bolster
                c.px(x, y, blue[4] if 4 <= x <= 8 else navy[4])
            else:
                # Contoured ergonomic seat pan center + stitch seam at y=15
                if y == 15 and 4 <= x <= 9:
                    c.px(x, y, navy[2])
                else:
                    c.px(x, y, navy[3] if x < 9 else navy[2])

    # -----------------------------------------------------------------------
    # 4) HIGH CONTOURED BACKREST & HEADREST ON RIGHT / EAST (x=9..14, y=2..18)
    # Angled in 3/4 view: shows quilted navy inner cushion facing west-up (x=9..11),
    # sunlit side bolster ridge (x=11..12), AND dark molded rear polymer shell (x=12..14)!
    # -----------------------------------------------------------------------
    # Integrated Contoured Headrest (x=9..13, y=2..6)
    c.hline(10, 12, 2, navy[2])
    for y in range(3, 7):
        c.px(9, y, navy[1] if y == 3 else navy[3])     # west-facing headrest cushion front
        c.px(10, y, blue[4] if y <= 4 else navy[4])    # sunlit cushion bolster
        c.px(11, y, navy[3] if y == 3 else kuro[3])    # 3/4 side seam
        c.px(12, y, kuro[2])                           # rear hard shell
        c.px(13, y, kuro[0])                           # rear outline
    # Chrome dual headrest posts at y=7 (x=10..12)
    c.px(10, 7, cool[5])
    c.px(11, 7, kuro[1])
    c.px(12, 7, steel[4])

    # Sculpted Lumbar Backrest (x=9..14, y=8..18)
    for y in range(8, 19):
        bx0 = 9 if y <= 15 else 10
        bx1 = 13 if y in (8, 18) else 14
        for x in range(bx0, bx1 + 1):
            if y == 8:
                c.px(x, y, navy[4] if x <= 11 else kuro[2])  # sunlit top shoulder of backrest
            elif y == 18 or x == bx1:
                c.px(x, y, kuro[0])
            elif x == bx0:
                # Horizontal ribbed navy lumbar cushion facing west
                c.px(x, y, navy[2] if y % 3 == 0 else navy[3])
            elif x == bx0 + 1:
                # Sunlit foreground side bolster of backrest
                c.px(x, y, blue[4] if y <= 12 else navy[4])
            elif x == 12:
                c.px(x, y, steel[3] if y in (10, 15) else kuro[2])  # molded rear shell + steel trim
            else:
                c.px(x, y, kuro[1])

    # -----------------------------------------------------------------------
    # 5) FOREGROUND (SOUTH) ARMREST WITH STEEL PIVOT & CONTROL TIP (x=4..12, y=15..18)
    # -----------------------------------------------------------------------
    # Brushed-steel pivot bracket anchored to backrest at x=11..12, y=15..17
    c.rect(11, 15, 12, 17, steel[4])
    c.px(11, 15, cool[5])
    # Padded charcoal armrest extending west over seat side (x=4..10, y=15..17)
    c.hline(5, 10, 15, asp[4])   # sunlit padded armrest top!
    c.hline(4, 10, 16, kuro[2])  # armrest side
    c.hline(5, 11, 17, kuro[0])  # armrest shadow under-edge
    c.px(4, 15, yellow[4])       # train cab horn/vigilance thumb micro-button on armrest tip!

    return c.save("mc-ogv2-in-r11-train-cab-seat-w.png")


def main() -> None:
    paths = [
        build_music_drum_kit(),
        build_music_guitar_stand(),
        build_hosp_ct_scanner(),
        build_hosp_op_table(),
        build_hosp_bed_e(),
        build_ind_lathe(),
        build_train_cab_seat_w(),
    ]
    for p in paths:
        print(f"Wrote {p}")


if __name__ == "__main__":
    main()
