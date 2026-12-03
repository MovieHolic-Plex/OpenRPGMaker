#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator W8 — Wave 2 (18 Monster-Collect Props)
Generates horizontal N-frame RGBA PNG strips in tiledata/ambient-anim/w8/strips/.

Strict invariants:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced #000000 pixels.
  - Respects -1 tile holes in multi-tile upper-layer stamps and full-tile opacity on lower-layer tiles.
  - Smooth cyclic phase t = f / N with localized physical motion (no whole-sprite shake, no noise).
"""

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave2_manifest.json"


def hex_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


TRANSPARENT = (0, 0, 0, 0)


class FrameCanvas:
    """Safe wrapper around a single frame copy of origPng."""

    def __init__(self, orig: Image.Image, item: dict):
        self.orig = orig
        self.W, self.H = orig.size
        self.im = orig.copy()
        self.px = self.im.load()
        self.opx = orig.load()
        self.tsize = item.get("tileSize", 16)
        self.tw = item["w"]
        self.th = item["h"]
        self.tiles = item["tiles"]

        self.valid_cells = set()
        for idx, tid in enumerate(self.tiles):
            if tid >= 0:
                self.valid_cells.add((idx % self.tw, idx // self.tw))

        self.orig_black = set()
        for y in range(self.H):
            for x in range(self.W):
                r, g, b, a = self.opx[x, y]
                if a == 255 and r == 0 and g == 0 and b == 0:
                    self.orig_black.add((x, y))
                elif 0 < a < 255:
                    # Sanitize semi-transparent pixels in frames 1..N-1 to strict binary alpha (0 or 255)
                    # while matching perceptual shadow density (~28% alpha -> 1/3 static dither in #12141a)
                    if r == 0 and g == 0 and b == 0:
                        self.px[x, y] = (18, 20, 26, 255) if ((x + y) % 3 == 0) else TRANSPARENT
                    elif a >= 110:
                        self.px[x, y] = (max(r, 12) if (r == 0 and g == 0 and b == 0) else r, g, b, 255)
                    else:
                        self.px[x, y] = TRANSPARENT

    def in_valid_tile(self, x: int, y: int) -> bool:
        if x < 0 or x >= self.W or y < 0 or y >= self.H:
            return False
        return (x // self.tsize, y // self.tsize) in self.valid_cells

    def set_px(self, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
        if not self.in_valid_tile(x, y):
            return
        r, g, b, a = rgba
        if a == 0:
            self.px[x, y] = TRANSPARENT
            return
        if r == 0 and g == 0 and b == 0 and (x, y) not in self.orig_black:
            rgba = (16, 18, 26, 255)
        else:
            rgba = (r, g, b, 255)
        self.px[x, y] = rgba

    def get_orig(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.W and 0 <= y < self.H:
            return self.opx[x, y]
        return TRANSPARENT


# =============================================================================
# 0. monster_dungeon__mk-monster-dungeon-gh_censer (16x32, 8f)
# =============================================================================
def anim_gh_censer(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    # Opaque lavender-smoke ramp matching perceptual density of #ece8f4 alpha 35..193
    c_dense = hex_rgba("#e6e0f2")
    c_lit = hex_rgba("#cac2de")
    c_mid = hex_rgba("#a8a0be")
    c_wisp = hex_rgba("#867ea0")

    c_ash = hex_rgba("#4e4462")
    c_ember_dk = hex_rgba("#b84818")
    c_ember = hex_rgba("#e86820")
    c_ember_hi = hex_rgba("#ffc040")
    c_ember_core = hex_rgba("#ffe478")

    # Clear upper ghostly smoke region y=0..17 (censer rim starts at y=18)
    for y in range(0, 18):
        for x in range(0, 16):
            fc.set_px(x, y, TRANSPARENT)

    # 1) Main rising S-curve incense smoke tendril (y=1..17)
    for y in range(1, 18):
        u = (17.0 - y) / 16.0  # 0 at base (y=17) -> 1 at top (y=1)
        # Travelling upward S-wave matching orig's left-bowing curve (x~6 at base -> x~5 mid -> x~9 top)
        base_curve = 6.2 - 1.6 * math.sin(u * math.pi) + 2.8 * (u ** 1.6)
        wave = math.sin(u * math.pi * 1.6 - tau)
        cx = int(round(base_curve + 1.05 * wave))
        cx = max(3, min(12, cx))

        if y == 1 and f in (3, 4, 5):
            continue
        if y == 2 and f == 4:
            fc.set_px(cx, y, c_wisp)
            continue

        if u < 0.25:
            c1, c2 = c_dense, c_lit
        elif u < 0.58:
            c1, c2 = c_lit, c_mid
        elif u < 0.82:
            c1, c2 = c_mid, c_wisp
        else:
            c1, c2 = c_wisp, TRANSPARENT

        fc.set_px(cx, y, c1)
        if c2 != TRANSPARENT:
            fc.set_px(cx + 1, y, c2)
        if 12 <= y <= 16 and abs(wave) < 0.65:
            fc.set_px(cx + 2, y, c_mid if y >= 14 else c_wisp)

    # 2) Right-side secondary incense curl rising from (11, 17) -> merging / curling around y=8..13
    for y in range(8, 18):
        v = (17.0 - y) / 9.0
        rx = int(round(11.0 - 1.4 * math.sin(v * math.pi * 0.85) + 0.75 * math.cos(tau - v * 2.6)))
        rx = max(7, min(13, rx))
        if y <= 10 and ((y + f) % 3 == 0):
            continue
        col = c_lit if y >= 16 else (c_mid if y >= 12 else c_wisp)
        if fc.im.getpixel((rx, y))[3] == 0:
            fc.set_px(rx, y, col)
        if y >= 15 and rx + 1 <= 13 and fc.im.getpixel((rx + 1, y))[3] == 0:
            fc.set_px(rx + 1, y, c_wisp)

    # 3) Delicate left detached curl wisp (around x=4..5, y=6..10, matching orig's split loop)
    wisp_y_top = 10 - (f % 4)
    for wy in range(wisp_y_top, wisp_y_top + 2):
        wx = 4 + (1 if wy == wisp_y_top else 0)
        if 5 <= wy <= 11 and fc.im.getpixel((wx, wy))[3] == 0:
            fc.set_px(wx, wy, c_wisp if wy == wisp_y_top else c_mid)

    # 4) Breathing incense coals at y=19 (x=3..12) + tiny rising spark
    for x in range(3, 13):
        oc = fc.get_orig(x, 19)
        if oc in (c_ember, c_ember_hi, c_ash):
            glow = math.sin(tau + x * 0.85)
            if oc == c_ember_hi:
                fc.set_px(x, 19, c_ember_core if glow > 0.25 else (c_ember if glow < -0.4 else c_ember_hi))
            elif oc == c_ember:
                fc.set_px(x, 19, c_ember_hi if glow > 0.35 else (c_ember_dk if glow < -0.45 else c_ember))
            elif x in (6, 9) and glow > 0.65:
                fc.set_px(x, 19, c_ember_dk)

    if f in (2, 3):
        fc.set_px(7, 18 - (f - 1), c_ember_hi if f == 2 else c_ember)
    elif f in (6, 7):
        fc.set_px(10, 18 - (f - 5), c_ember_hi if f == 6 else c_ember)

    return fc.im


# =============================================================================
# 1. monster_dungeon__mk-monster-dungeon-lv_vent (16x32, 8f)
# =============================================================================
def anim_lv_vent(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    # Match orig's soft volcanic steam luminance (#faf8f6/#d2cccc @ alpha 68..200) with binary alpha=255
    c_core = hex_rgba("#ece6e4")
    c_lit = hex_rgba("#d2cacb")
    c_mid = hex_rgba("#b0a8aa")
    c_wisp = hex_rgba("#8e868a")

    c_lava = hex_rgba("#e0481a")
    c_lava_hi = hex_rgba("#ff7a28")
    c_lava_gold = hex_rgba("#ffb438")
    c_lava_dk = hex_rgba("#b03212")

    # Clear upper steam region y=0..24 (keep rock crater y=25..29 intact)
    for y in range(0, 25):
        for x in range(0, 16):
            fc.set_px(x, y, TRANSPARENT)

    # 1) Continuous upward S-wave volcanic steam plume anchored at throat (y=20..24, x=7..10)
    for y in range(2, 25):
        if y >= 20:
            sway = int(round(0.38 * math.sin(tau - (24 - y) * 0.6)))
            bx = 7 + sway
            fc.set_px(bx, y, c_core if y >= 22 else c_lit)
            fc.set_px(bx + 1, y, c_mid)
            fc.set_px(bx + 2, y, c_lit)
            fc.set_px(bx + 3, y, c_mid if y >= 22 else c_wisp)
        else:
            u = (20.0 - y) / 18.0
            wave = math.sin(u * math.pi * 1.35 - tau)
            cx = int(round(6.3 - 1.3 * wave))
            cx = max(4, min(9, cx))

            if y == 2 and f in (3, 4):
                continue
            if y == 3 and f == 4:
                fc.set_px(cx, y, c_wisp)
                continue

            left_col = c_lit if u < 0.45 else (c_mid if u < 0.78 else c_wisp)
            right_col = c_mid if u < 0.45 else c_wisp
            fc.set_px(cx, y, left_col)
            if not (u > 0.82 and (y + f) % 2 == 1):
                fc.set_px(cx + 1, y, right_col)

            if 8 <= y <= 15 and abs(wave) > 0.80 and (y + f) % 2 == 0:
                if wave > 0:
                    fc.set_px(cx - 1, y, c_mid)
                else:
                    fc.set_px(cx + 2, y, c_wisp)

    # 2) Secondary right-hand wisp rising from y=19 -> y=13 and evaporating
    wisp_top = 17 - (f % 5)
    wisp_bot = min(19, wisp_top + 2)
    for wy in range(wisp_top, wisp_bot + 1):
        wx = 10 + (1 if wy <= 15 else 0)
        if fc.im.getpixel((wx, wy))[3] == 0:
            fc.set_px(wx, wy, c_mid if wy >= 17 else c_wisp)
        if wy >= 17 and fc.im.getpixel((wx + 1, wy))[3] == 0:
            fc.set_px(wx + 1, wy, c_wisp)

    if f in (1, 2):
        fc.set_px(7 + (f - 1), 1, c_wisp)

    # 3) Tiny volcanic ember spark popping out of crater throat
    if f in (1, 2, 3):
        sy = 24 - f
        sx = 8 + (f % 2)
        fc.set_px(sx, sy, c_lava_gold if f == 1 else c_lava_hi)
    elif f in (5, 6):
        sy = 24 - (f - 4)
        fc.set_px(7, sy, c_lava_hi if f == 5 else c_lava)

    # 4) Magma veins pulsing hot on crater base (y=27..29)
    heat = math.sin(tau)
    for y in range(27, 30):
        for x in range(2, 14):
            if fc.get_orig(x, y) == c_lava:
                v_wave = heat + 0.35 * math.cos(x * 0.8)
                if v_wave > 0.55:
                    fc.set_px(x, y, c_lava_gold if (y == 27 and x in (3, 12)) else c_lava_hi)
                elif v_wave < -0.45:
                    fc.set_px(x, y, c_lava_dk if y == 29 else c_lava)

    return fc.im


# =============================================================================
# 2. monster_overworld__mk-monster-overworld-c_escalator (32x48, 8f)
#    Note: tiles = [-1, -1, -1, -1, 1819, 1820] -> ONLY y=32..47 are valid!
# =============================================================================
def anim_c_escalator(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    t = f / N  # 0..1

    c_dark = hex_rgba("#4a4a62")
    c_mid_dk = hex_rgba("#585e72")
    c_slate = hex_rgba("#687080")
    c_slate_hi = hex_rgba("#848c9c")
    c_silver = hex_rgba("#a0a8b8")
    c_silver_hi = hex_rgba("#bcc4d2")
    c_rail = hex_rgba("#d8d8e0")
    c_rail_hi = hex_rgba("#f0f2f8")

    c_org = hex_rgba("#e87830")
    c_org_hi = hex_rgba("#f8b060")
    c_org_dk = hex_rgba("#b04818")

    # Continuous rightward belt phase: 2 full 3px treads per 8 frames -> shift = 6.0 * t
    # At f=0 (t=0) and f=8 (t=1), shift mod 3 == 0 -> seamless!
    shift = 6.0 * t
    # Travelling subtle specular wave across the 24px conveyor span (x=4..27)
    gleam_x = 4.0 + 24.0 * t

    for x in range(4, 28):
        # Local phase u in [0, 3) for dark tracks (orig has groove '0' at x=5,8,11.. -> (x - 5) % 3 == 0)
        u_dk = (x - 5.0 - shift) % 3.0
        if u_dk < 0.45 or u_dk > 2.55:
            col_dk = c_dark
        elif u_dk < 0.95 or u_dk > 2.05:
            col_dk = c_mid_dk
        else:
            col_dk = c_slate_hi if abs(x - gleam_x) < 2.2 else c_slate

        fc.set_px(x, 33, col_dk)
        fc.set_px(x, 34, col_dk)

        # Lower return track moves in lockstep (or subtle phase offset matching orig groove at x=5,8,11..)
        u_bot = (x - 5.0 - shift) % 3.0
        if u_bot < 0.45 or u_bot > 2.55:
            col_bot = c_dark
        elif u_bot < 0.95 or u_bot > 2.05:
            col_bot = c_mid_dk
        else:
            col_bot = c_slate
        fc.set_px(x, 39, col_bot)
        fc.set_px(x, 40, col_bot)

        # Center bright divider rail (y=35) catches travelling highlight
        fc.set_px(x, 35, c_rail_hi if abs(x - gleam_x) < 2.5 else c_rail)

        # Illuminated silver tread track y=36..37 (orig has groove '3' at x=6,9,12,15,18,21,24 -> (x - 6) % 3 == 0)
        u_lt = (x - 6.0 - shift) % 3.0
        if u_lt < 0.45 or u_lt > 2.55:
            col_lt = c_slate
        elif u_lt < 0.95 or u_lt > 2.05:
            col_lt = c_silver
        else:
            col_lt = c_silver_hi if abs(x - gleam_x) < 3.0 else c_silver
        fc.set_px(x, 36, col_lt)
        fc.set_px(x, 37, col_lt)

    # Moving handrail grip indicator along left (x=1) and right (x=30) orange posts (y=33..40)
    grip_y = 33 + (f % 8)
    for y in range(33, 41):
        if y == grip_y:
            fc.set_px(1, y, c_org_hi)
            fc.set_px(30, y, c_org_hi)
        elif y == 33 + ((f + 4) % 8):
            fc.set_px(1, y, c_org_dk)
            fc.set_px(30, y, c_org_dk)
        else:
            fc.set_px(1, y, c_org)
            fc.set_px(30, y, c_org)

    return fc.im


# =============================================================================
# 3. monster_rooms__mk-monster-rooms-dp_escalator (32x32, 8f)
# =============================================================================
def anim_dp_escalator(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    t = f / N

    c_well = hex_rgba("#181820")
    c_well_edge = hex_rgba("#383c4c")
    c_riser = hex_rgba("#687080")
    c_mid_dk = hex_rgba("#848c9c")
    c_tread = hex_rgba("#a0a8b8")
    c_mid_lt = hex_rgba("#b8c0ce")
    c_top = hex_rgba("#d0d8e0")
    c_top_hi = hex_rgba("#e6eef6")

    c_rail_lt = hex_rgba("#88d090")
    c_rail_hi = hex_rgba("#b8f0be")
    c_rail_dk = hex_rgba("#58b068")

    # Continuous upward escalator step motion: 2 full 3px steps per 8f cycle (shift = 6.0 * t upward)
    # In orig, y=10,13,16,19,22,25,28 is top (#d0d8e0), +1 is tread (#a0a8b8), +2 is riser (#687080).
    shift = 6.0 * t
    sheen_y = 29.0 - 20.0 * t  # subtle specular band gliding upward with the steps

    # Comb transition row y=9: show emerging/receding step disappearing into the dark upper landing!
    phase9 = (9.0 + shift - 10.0) % 3.0
    if 0.15 < phase9 < 1.15:
        comb_col = c_riser if phase9 < 0.65 else c_well_edge
        for x in range(5, 27):
            fc.set_px(x, 9, comb_col)

    for y in range(10, 30):
        u = (y + shift - 10.0) % 3.0  # at f=0: u=0 -> top, u=1 -> tread, u=2 -> riser
        near_sheen = abs(y - sheen_y) < 2.2
        if u < 0.45:
            row_col = c_top_hi if near_sheen else c_top
        elif u < 0.95:
            row_col = c_mid_lt
        elif u < 1.55:
            row_col = c_tread
        elif u < 1.95:
            row_col = c_mid_dk
        elif u < 2.55:
            row_col = c_riser
        else:
            row_col = c_mid_lt

        for x in range(5, 27):
            # Subtle center-lit metallic sheen when sheen band passes
            if near_sheen and row_col == c_top_hi and (x < 8 or x > 23):
                fc.set_px(x, y, c_top)
            else:
                fc.set_px(x, y, row_col)

    # Green rubber handrails (x=2 and x=29, y=4..30) moving upward in sync (-y, period 8px -> 1px/frame)
    for y in range(4, 31):
        hp = (y + f) % 8
        if hp == 0:
            col_h = c_rail_hi
        elif hp == 4:
            col_h = c_rail_dk
        else:
            col_h = c_rail_lt
        fc.set_px(2, y, col_h)
        fc.set_px(29, y, col_h)

    return fc.im


# =============================================================================
# 4. monster_coast__mk-monster-coast-sailboat (48x48, 8f)
# =============================================================================
def anim_sailboat(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_red_dk = hex_rgba("#a02830")
    c_red = hex_rgba("#e04040")
    c_red_hi = hex_rgba("#f46868")
    c_white = hex_rgba("#ffffff")
    c_sail_mid = hex_rgba("#e8e8f0")
    c_sail_sh = hex_rgba("#b8b8c8")
    c_blue = hex_rgba("#6890e0")
    c_blue_hi = hex_rgba("#8cb0f4")
    c_blue_dk = hex_rgba("#3858b0")
    c_foam = hex_rgba("#c4ecfc")

    # 1) Red masthead pennant fluttering in sea breeze (y=1..2, x=22..28)
    for y in range(0, 3):
        for x in range(21, 30):
            fc.set_px(x, y, TRANSPARENT)

    # Mast pole top stays anchored at x=22..23; pennant trails right x=22..27 with travelling wave
    for dx in range(6):
        px = 22 + dx
        flutter = int(round(0.55 * math.sin(tau - dx * 1.1)))
        py_top = 1 + (flutter if dx >= 2 else 0)
        py_top = max(0, min(2, py_top))
        if dx == 0:
            fc.set_px(px, 2, c_red_dk)
        elif dx <= 3:
            fc.set_px(px, py_top, c_red_dk)
            if py_top + 1 <= 2:
                fc.set_px(px, py_top + 1, c_red_hi if dx == (1 + (f % 3)) else c_red)
        else:
            # Tapered pennant tail tip
            if dx == 4 or f % 2 == 1:
                fc.set_px(px, min(2, py_top + 1), c_red if dx == 4 else c_red_dk)

    # 2) Wind ripple billowing across jib (x=10..20, y=9..26) & mainsail (x=25..40, y=5..25)
    for y in range(5, 26):
        for x in range(10, 41):
            oc = fc.get_orig(x, y)
            if oc in (c_white, c_sail_mid):
                # Travelling wind wave from left-to-right across the canvas
                gust = math.sin(tau - (x - 18) * 0.38 + y * 0.12)
                if oc == c_white and gust < -0.58 and x >= 16 and x not in (25, 26):
                    fc.set_px(x, y, c_sail_mid)
                elif oc == c_sail_mid and gust > 0.42:
                    fc.set_px(x, y, c_white)
            elif oc == c_blue and 19 <= y <= 20:
                gust = math.sin(tau - (x - 25) * 0.45)
                if gust > 0.45:
                    fc.set_px(x, y, c_blue_hi)
                elif gust < -0.55:
                    fc.set_px(x, y, c_blue_dk)

    # Subtle 1px mainsail leech flutter at outer edge (y=12..22)
    if f in (2, 3, 4):
        for y in range(14, 21):
            # Find rightmost sail outline pixel on this row
            for x in range(41, 30, -1):
                if fc.get_orig(x, y) == c_sail_sh:
                    if (y + f) % 2 == 0:
                        fc.set_px(x + 1, y, c_sail_sh)
                        fc.set_px(x, y, c_sail_mid)
                    break

    # 3) Waterline wave & whitecap foam lapping along the hull (y=38..42, x=6..42)
    for x in range(8, 41):
        wave = math.sin(tau * 1.0 - x * 0.42)
        # Hull waterline shimmer on y=39..40
        if fc.get_orig(x, 39) == c_blue_dk and wave > 0.48:
            fc.set_px(x, 39, c_foam if wave > 0.78 else c_blue)
        if fc.get_orig(x, 40) == c_blue_dk:
            if wave > 0.35:
                fc.set_px(x, 40, c_white if wave > 0.72 else c_foam)

    # Bow wake spray (left side x=6..11, y=39..41) & stern wake trail (right side x=38..43, y=40..41)
    bow_shift = f % 4
    fc.set_px(8 - (bow_shift // 2), 39 + (bow_shift % 2), c_white if bow_shift < 2 else c_foam)
    fc.set_px(9 - (bow_shift // 2), 40, c_foam)

    stern_shift = (f + 2) % 4
    fc.set_px(39 + stern_shift, 40, c_white if stern_shift < 2 else c_foam)
    fc.set_px(40 + stern_shift, 41, c_foam if stern_shift < 3 else c_blue)

    return fc.im


# =============================================================================
# 5. monster_gyms__mk-monster-gyms-gyp_lamp (16x32, 8f)
# =============================================================================
def anim_gyp_lamp(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_cap = hex_rgba("#584878")
    c_cap_hi = hex_rgba("#74609c")
    c_rim = hex_rgba("#3e3058")
    c_deep = hex_rgba("#5a2898")
    c_purp = hex_rgba("#7838c0")
    c_glow = hex_rgba("#b070f0")
    c_core = hex_rgba("#e8c8ff")
    c_white = hex_rgba("#ffffff")

    # Spirit flame core sways gently inside lantern glass chamber (x=4..11, y=5..12)
    fx = 7.5 + 0.95 * math.sin(tau)
    fy = 8.8 - 0.85 * math.sin(tau * 1.0 - 0.6)

    for y in range(5, 13):
        for x in range(4, 12):
            # Elongated flame distance (taller than wide, flickering tongue at top)
            lick = 0.35 * math.sin(tau * 2.0 - (12 - y) * 0.9) if y <= 8 else 0.0
            d = math.hypot((x - (fx + lick)) * 1.05, (y - fy) * 0.78)
            if d < 1.05:
                fc.set_px(x, y, c_white if (f in (2, 3, 6) and y in (8, 9)) else c_core)
            elif d < 1.95:
                fc.set_px(x, y, c_core)
            elif d < 3.05:
                fc.set_px(x, y, c_glow)
            elif d < 4.25:
                fc.set_px(x, y, c_purp)
            else:
                fc.set_px(x, y, c_deep if y in (5, 12) else c_purp)

    # Cap underside reflection pulse (y=3..4)
    if math.sin(tau - 0.6) > 0.35:
        for x in range(5, 11):
            fc.set_px(x, 4, c_cap)
            if 6 <= x <= 9:
                fc.set_px(x, 3, c_cap_hi)

    # Floating ghostly motes drifting upward beside lantern glass (x=1..2 and x=13..14)
    left_motes = {
        1: (2, 10, c_purp),
        2: (2, 9, c_glow),
        3: (1, 8, c_core),
        4: (2, 7, c_glow),
        5: (2, 6, c_purp),
    }
    right_motes = {
        3: (13, 11, c_purp),
        4: (13, 10, c_glow),
        5: (14, 9, c_core),
        6: (13, 8, c_glow),
        7: (13, 7, c_purp),
    }
    if f in left_motes:
        mx, my, mc = left_motes[f]
        if fc.get_orig(mx, my)[3] == 0:
            fc.set_px(mx, my, mc)
    if f in right_motes:
        mx, my, mc = right_motes[f]
        if fc.get_orig(mx, my)[3] == 0:
            fc.set_px(mx, my, mc)

    return fc.im


# =============================================================================
# 6. monster_overworld__mk-monster-overworld-h_clock (16x16, 8f)
# =============================================================================
def anim_h_clock(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)

    c_hand = hex_rgba("#4a4a62")
    c_hand_soft = hex_rgba("#8a8ca2")
    c_face = hex_rgba("#ffffff")
    c_glint = hex_rgba("#e4f0fc")
    c_hub = hex_rgba("#a06830")

    # Reset white dial interior (preserve wooden bezel corners #a06830 & dark outline #4a4a62)
    dial_white_coords = []
    for y in range(4, 12):
        for x in range(4, 12):
            oc = fc.get_orig(x, y)
            # In orig, dial interior is #ffffff plus hand pixels at (8,5..8) and (9..10,8)
            if oc == c_face or (x == 8 and 5 <= y <= 8) or (y == 8 and 8 <= x <= 10):
                fc.set_px(x, y, c_face)
                dial_white_coords.append((x, y))

    # Subtle diagonal glass sheen sweeping across top-left of clock face
    sheen_pos = 9 + (f % 8)
    for (x, y) in dial_white_coords:
        if x + y == sheen_pos and (x, y) != (8, 8):
            fc.set_px(x, y, c_glint)

    # Keep short hour hand steady pointing right (3 o'clock): (9, 8), (10, 8)
    fc.set_px(9, 8, c_hand)
    fc.set_px(10, 8, c_hand)

    # Rotate long minute hand clockwise around pivot (8, 8) across all 8 frames!
    # f=0 is 12:00 [(8,7),(8,6),(8,5)]; f=1..7 step 45 deg clockwise:
    minute_hands = {
        1: ([(9, 7), (10, 6)], [(9, 6)]),          # 1:30 (NE)
        2: ([(9, 8), (10, 8), (11, 8)], [(10, 7)]), # 3:00 (E, extends to x=11)
        3: ([(9, 9), (10, 10)], [(9, 10)]),         # 4:30 (SE)
        4: ([(8, 9), (8, 10), (8, 11)], []),        # 6:00 (S)
        5: ([(7, 9), (6, 10)], [(7, 10)]),          # 7:30 (SW)
        6: ([(7, 8), (6, 8), (5, 8)], []),          # 9:00 (W)
        7: ([(7, 7), (6, 6)], [(7, 6)]),            # 10:30 (NW)
    }
    main_pts, aa_pts = minute_hands[f]
    for hx, hy in aa_pts:
        fc.set_px(hx, hy, c_hand_soft)
    for hx, hy in main_pts:
        fc.set_px(hx, hy, c_hand)

    # Center pivot pin (alternates dark / brass glint on cardinal vs diagonal ticks)
    fc.set_px(8, 8, c_hub if f == 4 else c_hand)

    return fc.im


# =============================================================================
# 7. monster_rooms__mk-monster-rooms-mu_tank (32x32, 8f)
# =============================================================================
def anim_mu_tank(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_deep = hex_rgba("#3868a0")
    c_sky = hex_rgba("#a8d0f0")
    c_mid = hex_rgba("#88c0e8")
    c_bub = hex_rgba("#e8f8ff")
    c_white = hex_rgba("#ffffff")

    c_fish = hex_rgba("#c05850")
    c_fish_hi = hex_rgba("#f09888")
    c_eye = hex_rgba("#3858b0")

    c_kelp_lt = hex_rgba("#88d090")
    c_kelp_dk = hex_rgba("#58b068")
    c_sand_top = hex_rgba("#fff8e8")

    # 1) Upper sloped glass hood water surface shimmer (y=4..9, x=2..27)
    hood_water = {c_sky, c_mid, c_bub}
    for y in range(4, 10):
        for x in range(2, 28):
            oc = fc.get_orig(x, y)
            if oc not in hood_water:
                continue
            caustic = math.sin(tau - x * 0.35 + y * 0.7)
            if caustic > 0.62:
                fc.set_px(x, y, c_bub)
            elif caustic < -0.35:
                fc.set_px(x, y, c_mid)
            else:
                fc.set_px(x, y, c_sky)

    # 2) Clear dynamic tank interior water zone (x=3..27, y=13..18) to clean horizontal water bands
    #    so fish, bubbles, and swaying kelp leave zero ghost trails!
    for y in range(13, 19):
        base_col = c_deep if y in (13, 18) else c_mid
        for x in range(3, 28):
            fc.set_px(x, y, base_col)

    # Also restore y=19 sand line around kelp (x=19..22) before drawing kelp base
    for x in range(19, 23):
        fc.set_px(x, 19, c_sand_top)

    # 3) Swaying tall green kelp stalk anchored at x=20..21, y=20..21 (sways across y=14..19)
    for y in range(14, 20):
        height_u = (19.0 - y) / 5.0  # 0 at y=19, 1 at top y=14
        sway_px = int(round(0.95 * height_u * math.sin(tau - height_u * 1.4)))
        kx = 20 + sway_px
        fc.set_px(kx, y, c_kelp_lt)
        fc.set_px(kx + 1, y, c_kelp_dk)

    # 4) Swimming red coral fish (orig at x=8..13, y=14..16 facing left)
    #    Smooth cruise & gentle bob: dx in [-1, 0, +1], dy in [0, -1], with wagging tail fin!
    fish_dx = [0, -1, -1, -1, 0, 1, 1, 0][f % 8]
    fish_dy = [0, 0, -1, -1, 0, 0, 1, 0][f % 8]
    tail_open = (f % 2 == 0)

    bx = 8 + fish_dx
    by = 14 + fish_dy

    # Dorsal & body top row (by)
    fc.set_px(bx, by, c_fish)
    fc.set_px(bx + 1, by, c_fish_hi)
    fc.set_px(bx + 2, by, c_fish)
    fc.set_px(bx + 3, by, c_fish)
    # Mid body row (by + 1) with dark blue eye
    fc.set_px(bx, by + 1, c_fish)
    fc.set_px(bx + 1, by + 1, c_eye)
    fc.set_px(bx + 2, by + 1, c_fish)
    fc.set_px(bx + 3, by + 1, c_fish_hi if f in (2, 3, 6) else c_fish)
    fc.set_px(bx + 4, by + 1, c_fish)
    # Belly row (by + 2)
    fc.set_px(bx + 1, by + 2, c_fish)
    fc.set_px(bx + 2, by + 2, c_fish)
    fc.set_px(bx + 3, by + 2, c_fish)
    fc.set_px(bx + 4, by + 2, c_fish)

    # Wagging tail fin at bx + 5
    if tail_open:
        fc.set_px(bx + 5, by, c_fish)
        fc.set_px(bx + 5, by + 2, c_fish)
    else:
        fc.set_px(bx + 5, by + 1, c_fish_hi)

    # 5) Preserve crisp diagonal front-glass glare streak [(6,13),(6,14),(5,15),(5,16),(4,17),(4,18)]
    #    with a subtle travelling reflection shimmer, plus true rising round aeration bubbles!
    glare_pts = [(6, 13), (6, 14), (5, 15), (5, 16), (4, 17), (4, 18)]
    for idx, (gx, gy) in enumerate(glare_pts):
        fc.set_px(gx, gy, c_white if idx == (f % len(glare_pts)) else c_bub)

    # Center-left & center-right rising aeration bubbles (staggered upward motion y=18 -> 13)
    for b_idx, (base_x, poff) in enumerate(((15, 0), (16, 4), (24, 1), (23, 5))):
        by_b = 18 - ((f + poff) % 6)
        bx_b = base_x + (((18 - by_b) + b_idx) % 2) - (1 if base_x == 16 else 0)
        # Only draw bubble over water background (never overwrite fish or kelp!)
        cur_rgb = fc.im.getpixel((bx_b, by_b))[0:3]
        if cur_rgb in ((56, 104, 160), (136, 192, 232)):
            fc.set_px(bx_b, by_b, c_white if by_b == 13 else c_bub)

    return fc.im


# =============================================================================
# 8. monster_coast__mk-monster-coast-buoy (16x16, 8f)
# =============================================================================
def anim_buoy(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)

    c_red = hex_rgba("#e04040")
    c_red_dk = hex_rgba("#a02830")
    c_beacon_warm = hex_rgba("#f46464")
    c_beacon_hi = hex_rgba("#ff9898")
    c_white = hex_rgba("#ffffff")
    c_foam = hex_rgba("#c4ecfc")

    # Ocean swell vertical bob (max 1px step between adjacent frames, smooth wave cycle)
    bob_dy = [0, 0, 1, 1, 1, 0, -1, 0][f % 8]

    # Clear entire 16x16 canvas and redraw shifted buoy (y=1..12) clipped at waterline y=12
    for y in range(16):
        for x in range(16):
            fc.set_px(x, y, TRANSPARENT)

    for oy in range(1, 13):
        ny = oy + bob_dy
        if 0 <= ny <= 12:
            for ox in range(3, 13):
                oc = fc.get_orig(ox, oy)
                if oc[3] > 0:
                    fc.set_px(ox, ny, oc)

    # Navigation warning beacon flash at top (x=7..8, y = 1 + bob_dy) — unique across every frame!
    by = 1 + bob_dy
    if f == 1:
        fc.set_px(7, by, c_beacon_warm)
        fc.set_px(8, by, c_red)
    elif f == 2:
        fc.set_px(7, by, c_beacon_hi)
        fc.set_px(8, by, c_beacon_warm)
    elif f == 3:
        fc.set_px(7, by, c_white)
        fc.set_px(8, by, c_beacon_hi)
        fc.set_px(6, by, c_beacon_warm)
        fc.set_px(9, by, c_beacon_warm)
    elif f == 4:
        fc.set_px(7, by, c_beacon_warm)
        fc.set_px(8, by, c_beacon_hi)
    elif f == 5:
        fc.set_px(7, by, c_red)
        fc.set_px(8, by, c_beacon_warm)
    elif f == 6:
        fc.set_px(7, by, c_red_dk)
        fc.set_px(8, by, c_red)
    elif f == 7:
        fc.set_px(7, by, c_red)
        fc.set_px(8, by, c_red_dk)

    # Dynamic sea foam & splash rings at waterline (y=13..14) — distinct on all 8 frames!
    foam_frames = {
        1: [(3, 13, c_foam), (4, 13, c_white), (5, 13, c_white), (6, 13, c_foam),
            (9, 13, c_foam), (10, 13, c_white), (11, 13, c_white), (12, 13, c_foam)],
        2: [(2, 13, c_foam), (3, 13, c_white), (4, 13, c_white), (5, 13, c_foam), (6, 13, c_foam),
            (9, 13, c_foam), (10, 13, c_foam), (11, 13, c_white), (12, 13, c_white), (13, 13, c_foam)],
        3: [(2, 13, c_white), (3, 13, c_white), (4, 13, c_foam), (7, 13, c_foam), (8, 13, c_foam),
            (11, 13, c_foam), (12, 13, c_white), (13, 13, c_white), (4, 14, c_foam), (11, 14, c_foam)],
        4: [(1, 13, c_foam), (2, 13, c_foam), (3, 13, c_white), (5, 13, c_foam),
            (10, 13, c_foam), (12, 13, c_white), (13, 13, c_foam), (14, 13, c_foam)],
        5: [(3, 13, c_foam), (4, 13, c_foam), (5, 13, c_white), (6, 13, c_foam),
            (9, 13, c_foam), (10, 13, c_white), (11, 13, c_foam), (12, 13, c_foam)],
        6: [(4, 13, c_foam), (5, 13, c_white), (6, 13, c_white), (7, 13, c_foam),
            (8, 13, c_foam), (9, 13, c_white), (10, 13, c_white), (11, 13, c_foam)],
        7: [(3, 13, c_foam), (4, 13, c_white), (5, 13, c_foam), (6, 13, c_white),
            (9, 13, c_white), (10, 13, c_foam), (11, 13, c_white), (12, 13, c_foam)],
    }
    for sx, sy, sc in foam_frames[f]:
        fc.set_px(sx, sy, sc)

    return fc.im


# =============================================================================
# 9. monster_coast__mk-monster-coast-sea_whirl (16x16, 8f)
# =============================================================================
def anim_sea_whirl(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    # True elliptical 3/4-perspective spiral rotation of the whirlpool!
    # Center of orig whirlpool is (7.5, 8.0) with aspect rx=5.6, ry=4.0.
    cx, cy = 7.5, 8.0
    rx, ry = 5.6, 4.0
    theta = 2.0 * math.pi * (f / N)  # clockwise rotation across 8 frames
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    c_deep = hex_rgba("#073f8e")
    c_blue = hex_rgba("#0a4ea6")
    c_grey = hex_rgba("#888ea6")
    c_mid = hex_rgba("#b6bacb")
    c_lt = hex_rgba("#dfe2ec")
    c_foam = hex_rgba("#c4ecfc")
    c_white = hex_rgba("#ffffff")

    palette = [c_deep, c_blue, c_grey, c_mid, c_lt, c_foam, c_white]

    # Clear canvas and inverse-map in elliptical vortex space with bilinear RGB + alpha threshold
    # snapped cleanly to the exact 7-color palette!
    for y in range(16):
        for x in range(16):
            fc.set_px(x, y, TRANSPARENT)

    for y in range(2, 15):
        uy = (y - cy) / ry
        for x in range(1, 15):
            ux = (x - cx) / rx
            # Inverse-rotate in normalized elliptical plane
            sux = ux * cos_t + uy * sin_t
            suy = -ux * sin_t + uy * cos_t
            sx = cx + sux * rx
            sy = cy + suy * ry

            x0 = int(math.floor(sx))
            y0 = int(math.floor(sy))
            fx_w = sx - x0
            fy_w = sy - y0

            # Bilinear alpha & premultiplied color from orig
            a_sum = 0.0
            r_sum = 0.0
            g_sum = 0.0
            b_sum = 0.0
            for dy_i, wy in ((0, 1.0 - fy_w), (1, fy_w)):
                for dx_i, wx in ((0, 1.0 - fx_w), (1, fx_w)):
                    w = wx * wy
                    or_, og_, ob_, oa_ = fc.get_orig(x0 + dx_i, y0 + dy_i)
                    if oa_ > 0:
                        a_sum += w * oa_
                        r_sum += w * or_ * oa_
                        g_sum += w * og_ * oa_
                        b_sum += w * ob_ * oa_

            if a_sum >= 122.0:
                mr = r_sum / a_sum
                mg = g_sum / a_sum
                mb = b_sum / a_sum
                # Snap to nearest color in orig's 7-color palette
                best_col = min(
                    palette,
                    key=lambda c: (c[0] - mr) ** 2 + (c[1] - mg) ** 2 + (c[2] - mb) ** 2,
                )
                fc.set_px(x, y, best_col)

    return fc.im


# =============================================================================
# 10. monster_rooms__mk-monster-rooms-lg_lamp (16x16, 8f)
# =============================================================================
def anim_lg_lamp(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_glass_dk = hex_rgba("#8ac0e8")
    c_glass = hex_rgba("#a8d0f0")
    c_glass_lt = hex_rgba("#ceeafa")
    c_glare = hex_rgba("#e8f8ff")
    c_white = hex_rgba("#ffffff")
    c_bulb = hex_rgba("#fff0a0")
    c_bulb_hi = hex_rgba("#fffad4")
    c_bulb_warm = hex_rgba("#f4d478")

    # 1) Orbiting specular glass sheen + warm internal glow across the conical blue shade (y=7..11)
    gleam_x = 7.5 + 4.2 * math.sin(tau)
    warmth = math.sin(tau * 1.0)

    for y in range(7, 12):
        for x in range(3, 13):
            oc = fc.get_orig(x, y)
            if oc not in (c_glare, c_glass):
                continue
            dx = abs(x - gleam_x)
            if y <= 8:
                # Upper crown of glass shade
                fc.set_px(x, y, c_white if dx < 1.2 else (c_glare if warmth > -0.3 else c_glass_lt))
            else:
                if dx < 1.15:
                    fc.set_px(x, y, c_white if y == 9 else c_glare)
                elif dx < 2.3:
                    fc.set_px(x, y, c_glass_lt)
                elif warmth < -0.45 and x >= 9:
                    fc.set_px(x, y, c_glass_dk)
                else:
                    fc.set_px(x, y, c_glass)

    # 2) Glowing bulb (y=13, x=6..9) & underside diffuser rim (y=12, x=5..10)
    for x in range(6, 10):
        if warmth > 0.35:
            fc.set_px(x, 13, c_white if x in (7, 8) else c_bulb_hi)
        elif warmth < -0.40:
            fc.set_px(x, 13, c_bulb_warm if x in (6, 9) else c_bulb)
        else:
            fc.set_px(x, 13, c_bulb_hi if x == 6 + (f % 4) else c_bulb)

    for x in range(5, 11):
        fc.set_px(x, 12, c_bulb_hi if (warmth < -0.35 and x in (5, 10)) else c_white)

    # 3) Soft floating warm light motes beneath/beside the lamp rim (y=13..15)
    mote_pts = {
        1: [(4, 13, c_bulb)],
        2: [(3, 13, c_bulb_hi), (11, 13, c_bulb)],
        3: [(4, 14, c_bulb), (12, 13, c_bulb_hi)],
        4: [(11, 14, c_bulb)],
        5: [(4, 13, c_glare)],
        6: [(11, 13, c_glare), (7, 15, c_bulb)],
        7: [(8, 15, c_bulb)],
    }
    for mx, my, mc in mote_pts.get(f, []):
        if fc.get_orig(mx, my)[3] == 0:
            fc.set_px(mx, my, mc)

    return fc.im


# =============================================================================
# 11. monster_wild__mk-monster-wild-berry_bloom (16x16, 8f, layer=lower!)
# =============================================================================
def anim_berry_bloom(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_leaf_dk = hex_rgba("#2f4d12")
    c_leaf = hex_rgba("#3b8a3c")
    c_leaf_lt = hex_rgba("#5eae4c")
    c_leaf_hi = hex_rgba("#82c85c")
    c_petal = hex_rgba("#fffaf0")
    c_petal_sh = hex_rgba("#e6e2d4")
    c_gold = hex_rgba("#f8d040")
    c_gold_hi = hex_rgba("#ffe878")

    # IMPORTANT: lower-layer full ground tile — keep outer border (x=0,15 & y=0,15) untouched and alpha=255!
    # 1) Gentle breeze rustling across shrub leaves (x=4..12, y=4..9)
    for y in range(4, 10):
        for x in range(4, 13):
            oc = fc.get_orig(x, y)
            if oc in (c_leaf, c_leaf_lt):
                breeze = math.sin(tau - x * 0.65 + y * 0.35)
                if oc == c_leaf_lt:
                    fc.set_px(x, y, c_leaf_hi if breeze > 0.52 else (c_leaf if breeze < -0.55 else c_leaf_lt))
                else:
                    fc.set_px(x, y, c_leaf_lt if breeze > 0.58 else (c_leaf_dk if breeze < -0.68 and y >= 8 else c_leaf))

    # 2) Two blossoms swaying gently in the breeze:
    #    Blossom A at orig (6,6)=petal, (7,6)=gold
    #    Blossom B at orig (10,8)=petal, (11,8)=gold
    # Clear orig blossom spots to underlying leaf green first
    fc.set_px(6, 6, c_leaf)
    fc.set_px(7, 6, c_leaf)
    fc.set_px(10, 8, c_leaf)
    fc.set_px(11, 8, c_leaf)

    dx_a = 1 if f in (2, 3, 4) else 0
    dx_b = 1 if f in (3, 4, 5) else 0

    # Stamp Blossom A (with subtle petal bloom shimmer)
    fc.set_px(6 + dx_a, 6, c_petal)
    fc.set_px(7 + dx_a, 6, c_gold_hi if f in (2, 3) else c_gold)
    if f in (2, 3):
        fc.set_px(6 + dx_a, 5, c_petal)
    elif f == 6:
        fc.set_px(6, 6, c_petal_sh)

    # Stamp Blossom B
    fc.set_px(10 + dx_b, 8, c_petal)
    fc.set_px(11 + dx_b, 8, c_gold_hi if f in (5, 6) else c_gold)
    if f in (4, 5):
        fc.set_px(10 + dx_b, 7, c_petal)

    # 3) Tiny golden pollen mote drifting across the shrub canopy (stays strictly inside x=3..13, y=3..9)
    pollen_track = {
        1: (8, 5, c_gold),
        2: (9, 5, c_gold_hi),
        3: (10, 5, c_petal),
        5: (5, 7, c_gold),
        6: (6, 8, c_gold_hi),
        7: (7, 8, c_petal),
    }
    if f in pollen_track:
        px, py, pc = pollen_track[f]
        fc.set_px(px, py, pc)

    return fc.im


# =============================================================================
# Helper for berry_blue & berry_red (16x16, 8f, layer=lower!)
# =============================================================================
def _anim_berry_bush(
    orig: Image.Image,
    item: dict,
    f: int,
    N: int,
    c_berry_hi: tuple[int, int, int, int],
    c_berry_gleam: tuple[int, int, int, int],
    c_berry_mid: tuple[int, int, int, int],
    c_berry_dk: tuple[int, int, int, int],
    phase_shift: int = 0,
) -> Image.Image:
    fc = FrameCanvas(orig, item)
    pf = (f + phase_shift) % N
    tau = 2.0 * math.pi * (f / N)

    c_leaf_dk = hex_rgba("#2f4d12")
    c_leaf = hex_rgba("#3b8a3c")
    c_leaf_lt = hex_rgba("#5eae4c")
    c_leaf_top = hex_rgba("#92cf68")

    # Three 2x2 berries in orig:
    #   B1 (top-right): (10..11, 4..5)
    #   B2 (mid-left):  (5..6,   7..8)
    #   B3 (low-mid):   (8..9,   8..9)
    berry_boxes = [(10, 4), (5, 7), (8, 8)]
    berry_orig_px = set()
    for bx, by in berry_boxes:
        for dy in (0, 1):
            for dx in (0, 1):
                berry_orig_px.add((bx + dx, by + dy))

    # 1) Rustling leaf canopy breeze (x=4..13, y=2..9) — skip berry pixels first, then redraw berries
    for y in range(2, 10):
        for x in range(4, 14):
            if (x, y) in berry_orig_px:
                fc.set_px(x, y, c_leaf_lt if x <= 8 and y <= 6 else c_leaf)
                continue
            oc = fc.get_orig(x, y)
            if oc in (c_leaf_top, c_leaf_lt, c_leaf):
                gust = math.sin(tau - x * 0.58 + y * 0.32 + phase_shift * 0.7)
                if oc == c_leaf_top:
                    fc.set_px(x, y, c_leaf_lt if gust < -0.35 else c_leaf_top)
                elif oc == c_leaf_lt:
                    if gust > 0.58 and y <= 5:
                        fc.set_px(x, y, c_leaf_top)
                    elif gust < -0.52:
                        fc.set_px(x, y, c_leaf)
                    else:
                        fc.set_px(x, y, c_leaf_lt)
                else:
                    if gust > 0.55 and y <= 7:
                        fc.set_px(x, y, c_leaf_lt)
                    elif gust < -0.65 and y >= 8:
                        fc.set_px(x, y, c_leaf_dk)
                    else:
                        fc.set_px(x, y, c_leaf)

    # 2) Staggered gentle pendulum sway/bob on the 3 ripe berries + travelling specular gleam!
    #    At f=0 (not called here since main pastes orig, and smoothly returns at f=7 -> f=0):
    sway_offsets = [
        # B1 (top-right, catches breeze earliest)
        [(0, 0), (0, 0), (1, 0), (1, 1), (0, 1), (0, 0), (0, 0), (0, 0)],
        # B2 (mid-left)
        [(0, 0), (0, 0), (0, 0), (1, 0), (1, 0), (0, 1), (0, 0), (0, 0)],
        # B3 (lower-mid)
        [(0, 0), (0, 0), (0, 0), (0, 0), (1, 0), (1, 0), (0, 1), (0, 0)],
    ]

    for idx, (bx0, by0) in enumerate(berry_boxes):
        ox, oy = sway_offsets[idx][(f + phase_shift * idx) % 8]
        bx = bx0 + ox
        by = by0 + oy
        gleam_active = ((pf + idx * 3) % 8) in (2, 3)

        fc.set_px(bx, by, c_berry_gleam if gleam_active else c_berry_hi)
        fc.set_px(bx + 1, by, c_berry_mid if gleam_active else c_berry_dk)
        fc.set_px(bx, by + 1, c_berry_mid if (f + idx) % 4 == 1 else c_berry_dk)
        fc.set_px(bx + 1, by + 1, c_berry_dk)

    return fc.im


def anim_berry_blue(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    return _anim_berry_bush(
        orig,
        item,
        f,
        N,
        c_berry_hi=hex_rgba("#a8c8f8"),
        c_berry_gleam=hex_rgba("#eaf4ff"),
        c_berry_mid=hex_rgba("#3864c4"),
        c_berry_dk=hex_rgba("#1e3a8a"),
        phase_shift=0,
    )


def anim_berry_red(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    return _anim_berry_bush(
        orig,
        item,
        f,
        N,
        c_berry_hi=hex_rgba("#ffc0c4"),
        c_berry_gleam=hex_rgba("#fff0f2"),
        c_berry_mid=hex_rgba("#d84048"),
        c_berry_dk=hex_rgba("#a02830"),
        phase_shift=2,
    )


# =============================================================================
# 14. monster_dungeon__mk-c-dn-pw-gen (32x32, 12f)
# =============================================================================
def anim_c_dn_pw_gen(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    t = f / N  # 12 frames!
    tau = 2.0 * math.pi * t

    c_blk = hex_rgba("#14121f")
    c_void = hex_rgba("#201e30")
    c_dk = hex_rgba("#30303f")
    c_slate_dk = hex_rgba("#484a58")
    c_slate = hex_rgba("#646874")
    c_steel = hex_rgba("#848a92")
    c_silver = hex_rgba("#a8aeb0")
    c_hi = hex_rgba("#cdd2d0")
    c_white = hex_rgba("#f2eeea")

    c_furn_dk = hex_rgba("#783420")
    c_furn = hex_rgba("#d07a2c")
    c_furn_hi = hex_rgba("#e8a448")
    c_gold = hex_rgba("#ecd060")
    c_gold_dk = hex_rgba("#a85420")
    c_led_red = hex_rgba("#d86a44")

    # 1) Heavy horizontal stator-cage & internal spinning turbine rotor (x=3..18, y=8..21):
    #    - Odd x (3,5,7..17) are fixed vertical steel stator fins: keep them crisp on ALL 12 frames
    #      with a smooth axial magnetic sheen sweeping left->right so fins never strobe!
    #    - Even x (4,6,8..18) are recessed stator slots through which the internal helical copper/steel
    #      rotor spins rapidly downward along y=9..20!
    pulse_x = 3.0 + 16.0 * t

    for y in range(8, 22):
        ny = (y - 14.5) / 6.8
        for x in range(3, 19):
            oc = fc.get_orig(x, y)
            if x % 2 == 1:
                # Fixed vertical stator fin — preserve crisp vertical rib silhouette + travelling axial sheen
                near_pulse = abs(x - pulse_x)
                if near_pulse < 1.3 and 9 <= y <= 18:
                    if oc == c_hi:
                        fc.set_px(x, y, c_white)
                    elif oc == c_steel:
                        fc.set_px(x, y, c_silver)
                    elif oc == c_slate:
                        fc.set_px(x, y, c_steel)
                elif near_pulse < 2.5 and 9 <= y <= 16 and oc == c_steel:
                    fc.set_px(x, y, c_silver)
            else:
                # Recessed slot (even x = 4,6,8,10,12,14,16,18): spinning internal helical turbine rotor!
                if y in (8, 21):
                    continue
                helix_phase = (y - 9.0) * 0.68 - (x - 4.0) * 0.22 - 2.0 * tau
                blade = math.cos(helix_phase)  # [-1..+1] spinning downward through the slots

                if 8 <= x <= 16 and 12 <= y <= 17:
                    # Central copper/plasma commutator zone inside slots
                    surge = 0.55 * blade + 0.45 * math.sin(tau - (x - 8) * 0.45)
                    if y in (13, 14, 15, 16):
                        if surge > 0.52:
                            col = c_gold if y == 14 else c_furn_hi
                        elif surge > 0.05:
                            col = c_furn_hi if y == 14 else c_furn
                        elif surge > -0.42:
                            col = c_furn if y == 14 else c_furn_dk
                        else:
                            col = c_furn_dk if y == 14 else c_void
                    else:
                        col = c_furn_dk if surge > 0.45 else (c_slate_dk if blade > 0.2 else c_void)
                    fc.set_px(x, y, col)
                else:
                    # Outer steel turbine blades spinning behind side slots (x=4,6,18 and top/bottom of slots)
                    if y <= 11:
                        col = c_steel if blade > 0.52 else (c_slate if blade > 0.0 else c_slate_dk)
                    elif y >= 19:
                        col = c_slate_dk if blade > 0.55 else (c_dk if y == 20 else c_blk)
                    else:
                        col = c_slate if blade > 0.55 else (c_slate_dk if blade > 0.05 else c_void)
                    fc.set_px(x, y, col)

    # 2) Right-side golden dynamo flywheel hub (x=27..29, y=14..16, center=(28, 15))
    #    Spin bright #ecd060 / #f2eeea highlight and #a85420 counterweight clockwise around the 3x3 hub!
    ring_pts = [(28, 14), (29, 14), (29, 15), (29, 16), (28, 16), (27, 16), (27, 15), (27, 14)]
    hi_idx = int((f * 8) // N) % 8
    lo_idx = (hi_idx + 4) % 8
    for idx, (rx, ry) in enumerate(ring_pts):
        if idx == hi_idx:
            fc.set_px(rx, ry, c_white if f % 3 == 0 else c_gold)
        elif idx == (hi_idx - 1) % 8:
            fc.set_px(rx, ry, c_gold)
        elif idx == lo_idx:
            fc.set_px(rx, ry, c_gold_dk)
        else:
            fc.set_px(rx, ry, c_furn_hi)
    fc.set_px(28, 15, c_gold if f % 2 == 0 else c_furn_hi)

    # 3) Control module indicator LEDs at x=23, y=13..15
    if f in (2, 3, 8, 9):
        fc.set_px(23, 13, c_gold)
        fc.set_px(23, 14, c_led_red)
    elif f in (5, 6, 11):
        fc.set_px(23, 13, c_white)
        fc.set_px(23, 14, c_furn_hi)

    # 4) Twin top copper coil towers (x=6..9 and x=13..16, y=4..5) & exhaust ports (y=2): subtle alternating surge
    for tower_idx, tx0 in enumerate((6, 13)):
        surge = math.sin(tau + tower_idx * math.pi)
        if surge > 0.45:
            # Brighten copper coil highlight & tiny exhaust spark in port y=2
            fc.set_px(tx0, 4, c_furn_hi)
            fc.set_px(tx0, 5, c_furn_hi)
            fc.set_px(tx0 + 1 + (f % 2), 2, c_slate if surge < 0.8 else c_silver)

    return fc.im


# =============================================================================
# 15. monster_rooms__mk-c-c-screen (32x32, 8f)
# =============================================================================
def anim_c_c_screen(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_bg_a = hex_rgba("#0e1630")
    c_bg_b = hex_rgba("#0e1030")
    c_scan = hex_rgba("#224868")
    c_white = hex_rgba("#fcfaf4")
    c_ice = hex_rgba("#c4e0e4")
    c_mint = hex_rgba("#a4dcc0")
    c_grn_lt = hex_rgba("#a0dca0")
    c_grn = hex_rgba("#68bc74")
    c_grn_dk = hex_rgba("#3c9858")
    c_teal = hex_rgba("#3c9888")
    c_teal_lt = hex_rgba("#6cbca0")
    c_gold_hi = hex_rgba("#f8eca0")
    c_gold = hex_rgba("#ecd060")
    c_gold_dk = hex_rgba("#d4ac38")
    c_led_org = hex_rgba("#d86a44")
    c_led_hi = hex_rgba("#ee9a6a")
    c_bezel = hex_rgba("#dde2e8")

    # 1) Left upper holographic Pokéball icon (x=6..15, y=8..16):
    #    Sweeping horizontal scan gleam + pulsing center button at (9,11),(11,11)
    holo_set = {c_white, c_ice, c_mint}
    scan_row = 8 + f  # sweeps y=9..15 across frames 1..7
    for y in range(8, 17):
        for x in range(6, 16):
            oc = fc.get_orig(x, y)
            if oc in holo_set:
                if y == scan_row:
                    fc.set_px(x, y, c_white)
                elif y == scan_row - 1 and oc == c_mint:
                    fc.set_px(x, y, c_ice)
                elif f in (4, 5) and oc == c_ice and y <= 10:
                    fc.set_px(x, y, c_white)

    # Center Pokéball hub pulse around (10, 11)
    if f in (2, 3, 4):
        fc.set_px(10, 11, c_white)

    # 2) Left lower live ECG / vitality waveform (x=4..17, y=18..21)
    #    Clear waveform box to alternating CRT dark rows (#0e1030 on even y, #0e1630 on odd y) and draw scrolling wave!
    for y in range(18, 22):
        bg = c_bg_b if (y % 2 == 0) else c_bg_a
        for x in range(4, 18):
            fc.set_px(x, y, bg)

    for idx, x in enumerate(range(4, 18)):
        wave_v = math.sin(tau - idx * 0.72) + 0.35 * math.sin(2.0 * tau - idx * 1.4)
        wy = 19.5 - wave_v * 1.15
        iy = max(18, min(21, int(round(wy))))
        head = (idx == ((f * 2) % 14))
        fc.set_px(x, iy, c_white if head else (c_mint if iy <= 19 else c_teal_lt))
        if iy + 1 <= 21:
            fc.set_px(x, iy + 1, c_teal if idx % 2 == 0 else c_scan)

    # 3) Right 6 party-slot status cards: diagnostic highlight cycling smoothly across the 6 slots!
    slots = [
        (20, 8),   # slot 0: top-left (green)
        (24, 8),   # slot 1: top-right (green)
        (20, 13),  # slot 2: mid-left (green)
        (24, 13),  # slot 3: mid-right (teal)
        (20, 18),  # slot 4: bot-left (green)
        (24, 18),  # slot 5: bot-right (gold)
    ]
    active_slot = (f - 1) % 6
    sx0, sy0 = slots[active_slot]
    for dy in range(4):
        for dx in range(3):
            px, py = sx0 + dx, sy0 + dy
            oc = fc.get_orig(px, py)
            if oc in (c_grn_dk, c_grn):
                fc.set_px(px, py, c_grn_lt if dy < 3 else c_mint)
            elif oc in (c_grn_lt, c_mint):
                fc.set_px(px, py, c_white)
            elif oc in (c_teal, c_teal_lt):
                fc.set_px(px, py, c_ice if dy < 2 else c_mint)
            elif oc in (c_gold_dk, c_gold):
                fc.set_px(px, py, c_gold_hi if dy < 3 else c_white)
            elif oc == c_gold_hi:
                fc.set_px(px, py, c_white)

    # Also subtly pulse slot 5 (amber attention card at 24..26, 18..21) on frame 7 so all 8 frames feel rich
    if f == 7:
        fc.set_px(25, 18, c_white)
        fc.set_px(25, 19, c_gold_hi)

    # 4) Lower bezel status LED strip (y=24: left orange bar x=5..8, right green LEDs x=26, 28)
    lit_led = 5 + (f % 4)
    for x in range(5, 9):
        fc.set_px(x, 24, c_led_hi if x == lit_led else c_led_org)
    if f % 2 == 1:
        fc.set_px(26, 24, c_white)
        fc.set_px(28, 24, c_grn)
    else:
        fc.set_px(26, 24, c_grn)
        fc.set_px(28, 24, c_white)

    return fc.im


# =============================================================================
# 16. monster_rooms__mk-c-lab-server (16x32, 8f)
# =============================================================================
def anim_c_lab_server(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)

    c_glass_bg = hex_rgba("#162a4a")
    c_scan = hex_rgba("#5490a8")
    c_scan_hi = hex_rgba("#86b8c8")
    c_ice = hex_rgba("#c4e0e4")
    c_grn_hi = hex_rgba("#a0dca0")
    c_grn = hex_rgba("#68bc74")
    c_yel_hi = hex_rgba("#f8eca0")
    c_yel = hex_rgba("#ecd060")
    c_amb = hex_rgba("#e8a448")
    c_coral = hex_rgba("#ee9a6a")
    c_red = hex_rgba("#d86a44")
    c_track = hex_rgba("#14121f")
    c_dim = hex_rgba("#2f2e42")

    # 1) Upper magnetic tape deck chamber (x=3..12, y=7..12):
    #    Spin both reel-to-reel tape spools (left hub x=5..6,y=9..10; right hub x=9..10,y=9..10)
    #    plus subtle glass scan reflection on #162a4a background!
    c_flange_hi = hex_rgba("#eef2f2")
    c_flange_mid = hex_rgba("#dde2e8")
    c_flange_sh = hex_rgba("#c4cad6")
    c_tape_lt = hex_rgba("#7e5536")
    c_tape_dk = hex_rgba("#633f2e")
    c_hub_silver = hex_rgba("#cdd2d0")
    c_hub_mid = hex_rgba("#a8aeb0")

    scan_y = 7 + (f % 6)
    for y in range(7, 13):
        for x in range(3, 13):
            if fc.get_orig(x, y) == c_glass_bg and y == scan_y:
                fc.set_px(x, y, c_scan_hi if x in (3, 12) else c_scan)

    # Rotate 2x2 hub spoke cutouts on Left Reel (5..6, 9..10) & Right Reel (9..10, 9..10)
    if f % 2 == 1:
        # Opposite diagonal spoke orientation (NE/SW slots)
        fc.set_px(5, 9, c_tape_lt)
        fc.set_px(6, 9, c_track)
        fc.set_px(5, 10, c_track)
        fc.set_px(6, 10, c_tape_lt)

        fc.set_px(9, 9, c_tape_dk)
        fc.set_px(10, 9, c_track)
        fc.set_px(9, 10, c_track)
        fc.set_px(10, 10, c_tape_dk)
    else:
        # Even non-zero frames (2, 4, 6): NW/SE slots with shimmering hub bevel
        fc.set_px(5, 9, c_track)
        fc.set_px(6, 9, c_tape_dk if f == 4 else c_tape_lt)
        fc.set_px(5, 10, c_tape_lt)
        fc.set_px(6, 10, c_track)

        fc.set_px(9, 9, c_track)
        fc.set_px(10, 9, c_tape_lt if f == 4 else c_tape_dk)
        fc.set_px(9, 10, c_tape_dk)
        fc.set_px(10, 10, c_track)

    # Orbiting specular glint around the 8 rim pixels of each tape reel
    left_rim = [(5, 8), (6, 8), (7, 9), (7, 10), (6, 11), (5, 11), (4, 10), (4, 9)]
    right_rim = [(9, 8), (10, 8), (11, 9), (11, 10), (10, 11), (9, 11), (8, 10), (8, 9)]
    for idx in range(8):
        lx, ly = left_rim[idx]
        rx, ry = right_rim[idx]
        l_phase = (idx - f) % 8
        r_phase = (idx - f - 2) % 8
        fc.set_px(lx, ly, c_flange_hi if l_phase in (0, 1) else (c_flange_mid if l_phase in (2, 3, 7) else c_flange_sh))
        fc.set_px(rx, ry, c_flange_hi if r_phase == 0 else (c_flange_mid if r_phase in (1, 7) else c_flange_sh))

    # Tape capstan / read-head shimmer at y=12 (x=7..8)
    if f % 2 == 1:
        fc.set_px(7, 12, c_hub_mid)
        fc.set_px(8, 12, c_hub_silver)

    # 2) Middle telemetry LED matrix (y=14..15, LED columns x = 4, 6, 8, 10, 12)
    led_palette_top = [c_grn_hi, c_yel_hi, c_coral, c_ice, c_grn, c_amb, c_yel, c_scan_hi]
    led_palette_bot = [c_grn, c_grn_hi, c_amb, c_yel, c_ice, c_grn_hi, c_red, c_yel_hi]
    for idx, lx in enumerate((4, 6, 8, 10, 12)):
        fc.set_px(lx, 14, led_palette_top[(idx + f) % 8])
        fc.set_px(lx, 15, led_palette_bot[(idx * 2 + f) % 8])

    # Mini cyan throughput meter at y=16, x=4..7 + status LED at (11, 16)
    meter_len = [3, 4, 2, 3, 4, 3, 1][f - 1]
    for dx in range(4):
        mx = 4 + dx
        if dx < meter_len:
            fc.set_px(mx, 16, c_ice if dx == meter_len - 1 else c_scan)
        else:
            fc.set_px(mx, 16, c_glass_bg)
    fc.set_px(11, 16, c_yel_hi if f in (2, 3, 6) else (c_coral if f in (4, 7) else c_red))

    # 3) Dual storage drive bays at y=19 and y=22 (optical seek head on x=4..9, LEDs at x=10..11)
    seek_1 = 4 + (f % 6)
    seek_2 = 9 - (f % 6)
    for x in range(4, 10):
        fc.set_px(x, 19, c_grn_hi if x == seek_1 else (c_scan if x == seek_1 - 1 else c_track))
        fc.set_px(x, 22, c_yel_hi if x == seek_2 else (c_scan if x == seek_2 + 1 else c_track))

    fc.set_px(10, 19, c_yel_hi if f % 2 == 1 else c_amb)
    fc.set_px(11, 19, c_grn if f % 3 == 0 else c_grn_hi)
    fc.set_px(10, 22, c_grn_hi if f % 2 == 0 else c_amb)
    fc.set_px(11, 22, c_amb if f % 2 == 1 else c_yel_hi)

    return fc.im


# =============================================================================
# 17. monster_rooms__mk-monster-rooms-c_screen (32x32, 8f)
# =============================================================================
def anim_rooms_c_screen(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_blue = hex_rgba("#5888c0")
    c_blue_hi = hex_rgba("#6da0d8")
    c_green = hex_rgba("#58b068")
    c_green_hi = hex_rgba("#86da94")
    c_green_dk = hex_rgba("#3e8c50")
    c_glare = hex_rgba("#e8f8ff")

    # 1) Subtle horizontal CRT scanline sweeping downward across x=5..26, y=8..18
    scan_y = 8 + int((f * 11) // N)
    for y in range(8, 19):
        for x in range(5, 27):
            oc = fc.get_orig(x, y)
            if oc == c_blue and y == scan_y:
                fc.set_px(x, y, c_blue_hi)
            elif oc == c_green and y == scan_y:
                fc.set_px(x, y, c_green_hi)

    # 2) Right telemetry window (x=16..22, y=12..16): live scrolling ECG / energy wave
    for idx, x in enumerate(range(16, 23)):
        w_val = math.sin(tau - idx * 0.95)
        wy = 14 - int(round(w_val * 1.6))
        wy = max(12, min(16, wy))
        for y in range(12, 17):
            if y == wy:
                fc.set_px(x, y, c_glare if idx == (f % 7) else c_green_hi)
            elif y == wy + 1 and idx % 2 == 0:
                fc.set_px(x, y, c_green_dk)
            else:
                fc.set_px(x, y, c_green)

    # 3) Left upper radar box (x=7..12, y=10..13): orbiting radar blip (preserving white glare line)
    blip_pts = [(8, 11), (10, 11), (11, 11), (11, 12), (10, 12), (9, 12), (8, 12)]
    bx, by = blip_pts[f % len(blip_pts)]
    if fc.get_orig(bx, by) == c_green:
        fc.set_px(bx, by, c_glare)

    # 4) Lower left ticker bar (x=8..11, y=15..16): scrolling progress indicator
    prog = f % 4
    for dx in range(4):
        tx = 8 + dx
        fc.set_px(tx, 15, c_green_hi if dx == prog else c_green)

    return fc.im


# =============================================================================
# Dispatch Table
# =============================================================================
ANIMATORS = {
    "monster_dungeon__mk-monster-dungeon-gh_censer": anim_gh_censer,
    "monster_dungeon__mk-monster-dungeon-lv_vent": anim_lv_vent,
    "monster_overworld__mk-monster-overworld-c_escalator": anim_c_escalator,
    "monster_rooms__mk-monster-rooms-dp_escalator": anim_dp_escalator,
    "monster_coast__mk-monster-coast-sailboat": anim_sailboat,
    "monster_gyms__mk-monster-gyms-gyp_lamp": anim_gyp_lamp,
    "monster_overworld__mk-monster-overworld-h_clock": anim_h_clock,
    "monster_rooms__mk-monster-rooms-mu_tank": anim_mu_tank,
    "monster_coast__mk-monster-coast-buoy": anim_buoy,
    "monster_coast__mk-monster-coast-sea_whirl": anim_sea_whirl,
    "monster_rooms__mk-monster-rooms-lg_lamp": anim_lg_lamp,
    "monster_wild__mk-monster-wild-berry_bloom": anim_berry_bloom,
    "monster_wild__mk-monster-wild-berry_blue": anim_berry_blue,
    "monster_wild__mk-monster-wild-berry_red": anim_berry_red,
    "monster_dungeon__mk-c-dn-pw-gen": anim_c_dn_pw_gen,
    "monster_rooms__mk-c-c-screen": anim_c_c_screen,
    "monster_rooms__mk-c-lab-server": anim_c_lab_server,
    "monster_rooms__mk-monster-rooms-c_screen": anim_rooms_c_screen,
}


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest["items"]
    assert len(items) == 18, f"Expected 18 items, found {len(items)}"

    for it in items:
        slug = it["slug"]
        orig = Image.open(it["origPng"]).convert("RGBA")
        W, H = orig.size
        N = it["frames"]
        anim_fn = ANIMATORS[slug]

        strip = Image.new("RGBA", (W * N, H), TRANSPARENT)
        # Frame 0 MUST be byte-for-byte identical to origPng
        strip.paste(orig, (0, 0))

        for fi in range(1, N):
            frame_im = anim_fn(orig, it, fi, N)
            strip.paste(frame_im, (fi * W, 0))

        out_path = Path(it["stripPng"])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        strip.save(out_path, "PNG")
        print(f"Generated {slug}: {W * N}x{H} ({N}f @ {it['fps']}fps)")


if __name__ == "__main__":
    main()
