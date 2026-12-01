#!/usr/bin/env python3
"""
Carbon Pixel-Art Animator W8 — Wave 1 (18 Monster-Collect Props)
Generates horizontal N-frame RGBA PNG strips in tiledata/ambient-anim/w8/strips/.

Strict invariants:
  - Frame 0 is 100% byte-identical to origPng.
  - Binary alpha only (0 or 255).
  - Zero newly introduced #000000 pixels.
  - Respects -1 tile holes in multi-tile upper-layer stamps so bake_all.py captures all motion.
  - Smooth cyclic phase t = f / N with localized physical motion (no whole-sprite shake, no noise).
"""

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "wave1_manifest.json"


def hex_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


TRANSPARENT = (0, 0, 0, 0)


def lerp_rgb(c1: tuple[int, int, int, int], c2: tuple[int, int, int, int], u: float) -> tuple[int, int, int, int]:
    u = max(0.0, min(1.0, u))
    r = int(round(c1[0] + (c2[0] - c1[0]) * u))
    g = int(round(c1[1] + (c2[1] - c1[1]) * u))
    b = int(round(c1[2] + (c2[2] - c1[2]) * u))
    if r == 0 and g == 0 and b == 0:
        b = 8
    return (r, g, b, 255)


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
            if tid > 0:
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
# 0. monster_coast__mk-monster-coast-fountain (48x48, 12f)
# =============================================================================
def anim_fountain(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    t = f / N
    tau = 2.0 * math.pi * t

    c_white = hex_rgba("#ffffff")
    c_foam = hex_rgba("#c4ecfc")
    c_light = hex_rgba("#3aa8f0")
    c_mid = hex_rgba("#1286e4")
    c_deep = hex_rgba("#0b70d6")
    c_dark = hex_rgba("#0a5fc2")
    c_mist = hex_rgba("#b8b8c8")

    water_orig_set = {c_white, c_foam, c_light, c_mid, c_deep, c_dark}

    # 1) Top spout crown surge (y=2..4, x=20..27)
    crest_rise = math.sin(tau * 2.0)  # 2 gentle pulses per 12f cycle
    # Clear dynamic crown droplets at y=2
    if crest_rise > 0.25:
        fc.set_px(22, 2, c_foam)
        fc.set_px(25, 2, c_foam)
        if crest_rise > 0.7:
            fc.set_px(23, 2, c_white)
            fc.set_px(24, 2, c_white)
    elif crest_rise < -0.35:
        fc.set_px(20, 4, TRANSPARENT)
        fc.set_px(26, 4, TRANSPARENT)
        fc.set_px(23, 3, c_white)

    # Foam shimmer in y=3..4
    for y in (3, 4):
        for x in range(20, 27):
            if fc.get_orig(x, y)[3] > 0:
                w = math.sin(tau * 2.0 + (x - 23) * 0.9 - y * 1.1)
                fc.set_px(x, y, c_white if w > 0.35 else (c_foam if w > -0.4 else c_light))

    # 2) Upper column & parabolic side water arcs (y=5..15)
    # Animate water pixels (and mist highlights) flowing outward & downward
    for y in range(5, 16):
        for x in range(12, 36):
            oc = fc.get_orig(x, y)
            if oc in water_orig_set or oc == c_mist:
                # Distance along stream from spout (23.5, 4)
                dist = math.hypot((x - 23.5) * 0.7, y - 4.0)
                # 2 crests per 12-frame loop moving downward (+dist - 2*tau)
                wave = math.sin(dist * 1.15 - 2.0 * tau)
                if abs(x - 23.5) <= 2.6:
                    # Central vertical jet column
                    if wave > 0.35:
                        fc.set_px(x, y, c_white)
                    elif wave > -0.2:
                        fc.set_px(x, y, c_foam)
                    else:
                        fc.set_px(x, y, c_light)
                else:
                    # Left & right parabolic arcs
                    if oc == c_dark:
                        # Outer water outline stays crisp dark/deep blue
                        fc.set_px(x, y, c_deep if wave > 0.5 else c_dark)
                    else:
                        if wave > 0.45:
                            fc.set_px(x, y, c_white)
                        elif wave > 0.0:
                            fc.set_px(x, y, c_foam)
                        elif wave > -0.45:
                            fc.set_px(x, y, c_light)
                        else:
                            fc.set_px(x, y, c_mid)

    # Falling droplet sparkles in the air beside the arcs (within row 0: y=8..13)
    # Stagger left & right on full 12-frame period so all 12 frames are 100% unique!
    if 1 <= f <= 7:
        lx = 16 - ((f - 1) // 2)
        dy_l = 7 + (f - 1)
        if 7 <= dy_l <= 13 and fc.get_orig(lx, dy_l)[3] == 0:
            fc.set_px(lx, dy_l, c_foam if f <= 4 else c_light)
    if 4 <= f <= 10:
        sf = f - 4
        rx = 31 + (sf // 2)
        dy_r = 7 + sf
        if 7 <= dy_r <= 13 and fc.get_orig(rx, dy_r)[3] == 0:
            fc.set_px(rx, dy_r, c_foam if sf <= 3 else c_light)

    # 3) Lower basin concentric expanding ripples (y=18..37, valid tiles only -> skips 16..31,16..31)
    # Modulate around orig's calm royal-blue water tones so Frame 11 -> Frame 0 -> Frame 1 has zero brightness pop!
    cx, cy = 23.5, 25.5
    tone_Order = [c_dark, c_deep, c_mid, c_light, c_foam, c_white]
    tone_idx = {col: i for i, col in enumerate(tone_Order)}

    for y in range(18, 38):
        for x in range(6, 42):
            if not fc.in_valid_tile(x, y):
                continue
            oc = fc.get_orig(x, y)
            if oc not in water_orig_set:
                continue

            # Splash zone where upper basin spills hit (y=18..22 on left x=11..15 & right x=32..36)
            if (18 <= y <= 22) and (11 <= x <= 15 or 32 <= x <= 36):
                sp = math.sin((y - 18) * 1.3 - 2.0 * tau + x * 0.6)
                if sp > 0.55:
                    fc.set_px(x, y, c_white)
                elif sp > 0.10:
                    fc.set_px(x, y, c_light)
                else:
                    fc.set_px(x, y, c_deep)
                continue

            # Keep outer shallow rim y >= 36 gentle
            r_ell = math.hypot((x - cx) * 0.78, (y - cy) * 1.25)
            ang = math.atan2(y - cy, x - cx)
            # Combine 1-cycle angular shimmer + 2-cycle radial ripple for 12-frame uniqueness & organic water
            ripple = 0.75 * math.sin(r_ell * 0.95 - 2.0 * tau) + 0.30 * math.sin(2.0 * ang + tau)

            base_i = tone_idx.get(oc, 2)
            if y >= 36:
                shift = 1 if ripple > 0.72 else (-1 if ripple < -0.65 else 0)
                ni = max(1, min(4, base_i + shift))
            else:
                if ripple > 0.86 and 9.5 <= r_ell <= 14.8 and ((x + y + f) % 3 == 0):
                    ni = 5  # sparse crisp white sparkle like orig
                elif ripple > 0.48:
                    ni = min(3, base_i + 1)
                elif ripple < -0.52:
                    ni = max(0, base_i - 1)
                else:
                    ni = base_i
            fc.set_px(x, y, tone_Order[ni])

    return fc.im


# =============================================================================
# 1. monster_coast__mk-monster-coast-lighthouse (48x80, 12f)
# =============================================================================
def anim_lighthouse(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    # Beacon rotates 360 deg over 12 frames.
    # At f=0, angle = -pi/2 (pointing away/north), matching orig's uniform warm glow with no outer cone.
    theta = -0.5 * math.pi + (2.0 * math.pi * f / N)
    bx = math.cos(theta)  # -1 = left, +1 = right
    bz = math.sin(theta)  # -1 = back (f=0), +1 = front (f=6)

    c_white = hex_rgba("#ffffff")
    c_glow = hex_rgba("#fff0a0")
    c_gold = hex_rgba("#edd078")
    c_dim = hex_rgba("#bfa878")
    c_glass = hex_rgba("#888ea6")
    c_glass_lit = hex_rgba("#b8c2d8")
    c_rail_lit = hex_rgba("#dfe2ec")

    # 1) Cylindrical lantern glass panes (y=7..12, x=17..30; mullions at x=21, 26 stay untouched!)
    mullions = {16, 21, 26, 31}
    for x in range(17, 31):
        if x in mullions:
            continue
        # Map x in [17..30] around front semicircle nx in [-0.92 .. +0.92]
        nx = (x - 23.5) / 7.0
        nz = math.sqrt(max(0.05, 1.0 - nx * nx))
        # Alignment of rotating lens normal with this window column
        align = nx * bx + nz * bz  # in [-1, 1]
        for y in range(7, 13):
            vy = 1.0 - abs(y - 9.5) * 0.08
            val = align * vy
            if x in (17, 18, 29, 30):
                # Outer side glass columns (orig is #888ea6)
                if val > 0.55:
                    fc.set_px(x, y, c_white if (9 <= y <= 10 and val > 0.78) else c_glow)
                elif val > 0.20:
                    fc.set_px(x, y, c_glass_lit)
                else:
                    fc.set_px(x, y, c_glass)
            else:
                # Inner 3 panes (orig is #fff0a0 when bz == -1)
                if val > 0.62:
                    fc.set_px(x, y, c_white)
                elif val > 0.15:
                    fc.set_px(x, y, c_glow)
                elif val > -0.35:
                    fc.set_px(x, y, c_gold)
                else:
                    fc.set_px(x, y, c_dim)

    # 2) Directional outer beacon rays in Row 0 sky (x=0..15 and x=32..47, y=6..13 — all valid tiles!)
    # Left sweep (bx < -0.25 => f=2,3,4)
    if bx < -0.25:
        reach = int(round((-bx - 0.20) * 14.0))  # up to ~11px left of x=16
        for dx in range(1, reach + 1):
            x = 16 - dx
            spread = 1 + (dx // 4)
            for y in range(10 - spread, 10 + spread + 1):
                if 6 <= y <= 13 and fc.get_orig(x, y)[3] == 0:
                    # Crisp horizontal light beam lines with clean pixel taper
                    dist_center = abs(y - 9.5)
                    if dx <= 3 and dist_center <= 1.6:
                        fc.set_px(x, y, c_white if dist_center < 0.8 else c_glow)
                    elif (x + y) % 2 == 0 and dist_center <= spread - 0.2:
                        fc.set_px(x, y, c_glow)

    # Right sweep (bx > 0.25 => f=8,9,10)
    if bx > 0.25:
        reach = int(round((bx - 0.20) * 14.0))
        for dx in range(1, reach + 1):
            x = 31 + dx
            spread = 1 + (dx // 4)
            for y in range(10 - spread, 10 + spread + 1):
                if 6 <= y <= 13 and fc.get_orig(x, y)[3] == 0:
                    dist_center = abs(y - 9.5)
                    if dx <= 3 and dist_center <= 1.6:
                        fc.set_px(x, y, c_white if dist_center < 0.8 else c_glow)
                    elif (x + y) % 2 == 0 and dist_center <= spread - 0.2:
                        fc.set_px(x, y, c_glow)

    # 3) Front-facing lens flare & gallery rail reflection (bz > 0.35 => f=5,6,7)
    if bz > 0.35:
        # Gallery deck y=14 & lower frame y=13 catch warm light
        span = int(round(bz * 6))
        for x in range(24 - span, 24 + span):
            if 15 <= x <= 32:
                fc.set_px(x, 14, c_white if abs(x - 23.5) < 2.5 and bz > 0.85 else c_rail_lit)
                if 18 <= x <= 29 and bz > 0.7:
                    fc.set_px(x, 13, c_glass_lit)
        # Subtle star glint just outside mullions when dead-front (f=6)
        if bz > 0.9:
            fc.set_px(15, 9, c_glow)
            fc.set_px(15, 10, c_glow)
            fc.set_px(32, 9, c_glow)
            fc.set_px(32, 10, c_glow)

    return fc.im


# =============================================================================
# 2. monster_gyms__mk-monster-gyms-gyp_brazier (16x32, 12f)
# =============================================================================
def anim_brazier(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_out = hex_rgba("#4a4a62")
    c_red = hex_rgba("#e04040")
    c_org = hex_rgba("#e87830")
    c_gold = hex_rgba("#f8d048")
    c_core = hex_rgba("#fff0a0")

    # Clear upper flame canvas (y=1..14) before redrawing crisp outlined flame
    for y in range(1, 15):
        for x in range(1, 15):
            fc.set_px(x, y, TRANSPARENT)

    # Build interior flame mask for y=4..14, then add 1px #4a4a62 outline around it!
    flame_interior: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    for y in range(5, 15):
        # Normalized height u = 0 at base (y=14), u = 1 at top (y=5)
        u = (14.0 - y) / 9.0
        # Travelling upward lick wave
        sway = 0.85 * math.sin(tau - u * 3.4) + 0.35 * math.sin(2.0 * tau - u * 5.0)
        cx = 7.7 + sway * (0.25 + 0.95 * u)
        half_w = 4.6 * (1.0 - 0.72 * (u ** 1.15)) + 0.35 * math.cos(2.0 * tau - u * 4.0)

        x_min = int(round(cx - half_w))
        x_max = int(round(cx + half_w))
        for x in range(max(3, x_min), min(13, x_max + 1)):
            dx = abs(x - cx) / max(0.8, half_w)
            if y == 14:
                col = c_core if dx < 0.28 else (c_gold if dx < 0.45 and math.sin(tau) > 0 else c_red)
            elif u < 0.48:
                if dx < 0.32:
                    col = c_core
                elif dx < 0.58:
                    col = c_gold
                else:
                    col = c_org
            elif u < 0.78:
                if dx < 0.36:
                    col = c_gold
                else:
                    col = c_org
            else:
                col = c_gold if dx < 0.25 and math.sin(tau + y) > 0.2 else c_org
            flame_interior[(x, y)] = col

    # Side flame tongues (left tongue around x=4..5, right tongue around x=10..11)
    l_tip = 8 - int(round(0.8 + 0.9 * math.sin(tau + 0.8)))
    for ty in range(l_tip, 11):
        flame_interior[(4 if ty < 9 else 4, ty)] = c_org
        if ty >= l_tip + 1:
            flame_interior[(5, ty)] = c_gold if ty >= 9 else c_org

    r_tip = 8 - int(round(0.7 + 0.9 * math.sin(tau + 3.7)))
    for ty in range(r_tip, 11):
        flame_interior[(10, ty)] = c_org if ty < 10 else c_gold
        if ty >= r_tip + 1:
            flame_interior[(11, ty)] = c_org

    # Tall center spire tip
    c_tip = 5 - int(round(0.6 + 0.8 * math.sin(2.0 * tau)))
    tx = int(round(7.5 + 0.7 * math.sin(tau - 2.5)))
    for ty in range(max(4, c_tip), 7):
        flame_interior[(tx, ty)] = c_org

    # Stamp 1px #4a4a62 outline around all flame_interior pixels (above bowl y <= 14)
    for (x, y) in list(flame_interior.keys()):
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 1 <= ox <= 14 and 2 <= oy <= 14 and (ox, oy) not in flame_interior:
                fc.set_px(ox, oy, c_out)

    # Stamp flame interior
    for (x, y), col in flame_interior.items():
        fc.set_px(x, y, col)

    # Rising detached ember spark (2 staggered sparks over 12 frames)
    if 1 <= f <= 4:
        sy = 5 - f
        sx = 6 + (f % 2)
        fc.set_px(sx, sy, c_gold if f <= 2 else c_out)
    if 7 <= f <= 10:
        sf = f - 6
        sy = 6 - sf
        sx = 10 - (sf % 2)
        fc.set_px(sx, sy, c_gold if sf <= 2 else c_out)

    # Glowing coal bed shimmer at y=15 (x=3..13)
    for x in range(3, 14):
        if fc.get_orig(x, 15) == c_red:
            glow = math.sin(tau * 2.0 + x * 0.9)
            if glow > 0.55 and 5 <= x <= 10:
                fc.set_px(x, 15, c_org)

    return fc.im


# =============================================================================
# 3. monster_overworld__mk-monster-overworld-c_screen (32x32, 8f)
# =============================================================================
def anim_c_screen(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_blue = hex_rgba("#5888c0")
    c_blue_hi = hex_rgba("#6da0d8")
    c_green = hex_rgba("#58b068")
    c_green_hi = hex_rgba("#86da94")
    c_green_dk = hex_rgba("#3e8c50")
    c_glare = hex_rgba("#e8f8ff")

    # Screen interior is x=5..26, y=8..18
    # 1) Subtle horizontal scan-line sweeping downward (y = 8..18)
    scan_y = 8 + int((f * 11) // N)

    for y in range(8, 19):
        for x in range(5, 27):
            oc = fc.get_orig(x, y)
            if oc == c_blue and y == scan_y:
                fc.set_px(x, y, c_blue_hi)
            elif oc == c_green and y == scan_y:
                fc.set_px(x, y, c_green_hi)

    # 2) Right telemetry window (x=16..22, y=12..16): live scrolling ECG / energy wave on green background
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

    # 3) Left upper radar box (x=7..12, y=10..13): pulsing target blip (preserve glare pixels)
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
# 4. monster_rooms__mk-monster-rooms-lab_server (16x32, 8f)
# =============================================================================
def anim_lab_server(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)

    c_slot = hex_rgba("#a0a0b0")
    c_slot_dk = hex_rgba("#707080")
    c_grn = hex_rgba("#88d090")
    c_grn_hi = hex_rgba("#c4f8ca")
    c_red = hex_rgba("#f88080")
    c_amb = hex_rgba("#f4c878")
    c_cyan = hex_rgba("#88c8f0")
    c_top_panel = hex_rgba("#b8b8c8")

    # 4 server blade LED rows at y = 12, 15, 20, 23 (x = 4..11)
    blade_rows = [
        (12, 0),  # (y, phase_offset)
        (15, 2),
        (20, 5),
        (23, 3),
    ]
    for ry, poff in blade_rows:
        pos = (f + poff) % 8  # 0..7 maps across x = 4..11
        for dx in range(8):
            x = 4 + dx
            oc = fc.get_orig(x, ry)
            if dx == pos:
                fc.set_px(x, ry, c_grn_hi if oc in (c_grn, c_slot) else c_amb)
            elif dx == (pos - 1) % 8:
                fc.set_px(x, ry, c_cyan if oc == c_slot else oc)
            else:
                # Subtle state alternation on fixed LED columns x=5, x=8
                if x in (5, 8) and ((f + poff) % 4 == 2):
                    fc.set_px(x, ry, c_grn_hi if oc == c_grn else c_amb)
                elif oc == c_slot and dx % 2 == (f % 2) and dx >= 6:
                    fc.set_px(x, ry, c_slot_dk)

    # Top-right vertical load bar (x=12..13, y=2..5, orig is #b8b8c8)
    bar_level = [1, 2, 3, 4, 3, 2, 3, 1][f % 8]
    for idx, y in enumerate([5, 4, 3, 2]):
        col = c_grn if idx < bar_level else c_top_panel
        if idx == bar_level - 1 and bar_level >= 3:
            col = c_grn_hi
        fc.set_px(12, y, col)
        fc.set_px(13, y, col)

    return fc.im


# =============================================================================
# 5. monster_dungeon__mk-monster-dungeon-pw_coil (16x32, 8f)
# =============================================================================
def anim_pw_coil(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_white = hex_rgba("#ffffff")
    c_cyan = hex_rgba("#90d8ff")
    c_blue = hex_rgba("#5888c0")
    c_gold = hex_rgba("#f8d048")
    c_gold_hi = hex_rgba("#fff0a0")
    c_amber = hex_rgba("#d8a030")

    # 1) Rising electromagnetic surge across the 3 insulator rings:
    # Ring 2 (bot): y=12..13, Ring 1 (mid): y=8..9, Ring 0 (top): y=4..5
    # Surge center rises smoothly from y=14 -> y=3 over f=1..7
    surge_y = 14.5 - (f / N) * 12.0

    for y in range(4, 15):
        for x in range(3, 13):
            oc = fc.get_orig(x, y)
            if oc in (c_white, c_blue):
                dist = abs(y - surge_y)
                if dist < 1.6:
                    fc.set_px(x, y, c_white)
                elif dist < 3.0:
                    fc.set_px(x, y, c_cyan)
                else:
                    # Shimmering horizontal rotation along coil discs
                    rot = math.sin(tau + (x - 7.5) * 0.65)
                    fc.set_px(x, y, c_white if (oc == c_white and rot > -0.3) else c_blue)

    # 2) Crisp climbing electric arcs along left (x=1..3), right (x=12..14), and crown (y=1..2)
    left_arcs = {
        1: [(2, 13), (1, 12), (2, 11)],
        2: [(2, 11), (1, 10), (2, 9)],
        3: [(2, 9), (1, 8), (2, 7)],
        4: [(2, 7), (1, 6), (2, 5)],
        5: [(2, 5), (3, 3), (5, 2)],
        6: [(6, 2), (7, 1), (8, 2)],
        7: [(4, 10), (3, 11)],
    }
    right_arcs = {
        1: [(13, 9), (14, 8), (13, 7)],
        2: [(13, 7), (14, 6), (13, 5)],
        3: [(13, 5), (12, 3), (10, 2)],
        4: [(9, 2), (8, 1), (7, 2)],
        5: [(13, 13), (14, 12), (13, 11)],
        6: [(13, 11), (14, 10), (13, 9)],
        7: [(11, 6), (12, 7)],
    }
    for i, (ax, ay) in enumerate(left_arcs.get(f, [])):
        if fc.get_orig(ax, ay)[3] == 0:
            fc.set_px(ax, ay, c_white if i == 1 else c_cyan)
    for i, (ax, ay) in enumerate(right_arcs.get(f, [])):
        if fc.get_orig(ax, ay)[3] == 0:
            fc.set_px(ax, ay, c_white if i == 1 else c_blue)

    # 3) Base yellow hazard/power badge pulse (x=3..5, y=26..27)
    pulse = math.sin(tau)
    for y in (26, 27):
        for x in (3, 4, 5):
            if pulse > 0.35:
                fc.set_px(x, y, c_gold_hi if (x == 4 and y == 26) else c_gold)
            elif pulse < -0.35:
                fc.set_px(x, y, c_amber if y == 27 else c_gold)

    return fc.im


# =============================================================================
# 6. monster_gyms__mk-monster-gyms-g_pylon (16x32, 8f)
# =============================================================================
def anim_g_pylon(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_white = hex_rgba("#ffffff")
    c_ice = hex_rgba("#9cf2ff")
    c_cyan = hex_rgba("#40d8f0")
    c_mid = hex_rgba("#1e829c")
    c_dark = hex_rgba("#103040")

    plasma_set = {c_white, c_cyan, c_dark}

    # Orbiting plasma wave around the 3 torus coils + upward phase cascade
    # Coils at y=4..8 (top), y=11..15 (mid), y=18..22 (bot), necks at y=9..10, 16..17, 23
    hx_center = 5.5 + 3.5 * math.sin(tau)  # specular highlight orbits left-right around cylinder

    for y in range(4, 24):
        # Determine coil phase rising bottom -> top
        up_wave = math.sin(tau - (23 - y) * 0.42)
        for x in range(2, 14):
            oc = fc.get_orig(x, y)
            if oc not in plasma_set:
                continue
            # Neck vs torus body
            if 6 <= x <= 9 and y in (9, 10, 16, 17, 23):
                # Central plasma conduit necks! Light up as wave passes upward
                if up_wave > 0.45:
                    fc.set_px(x, y, c_white if x in (7, 8) else c_cyan)
                elif up_wave > -0.1:
                    fc.set_px(x, y, c_cyan if x in (7, 8) else c_mid)
                else:
                    fc.set_px(x, y, c_dark)
            else:
                # Torus ring shading with orbiting specular spot
                dx = abs(x - hx_center)
                local_top = ((y - 4) % 7)  # 0..4 within each torus
                val = (1.0 - dx * 0.16) - local_top * 0.14 + 0.25 * up_wave
                if val > 0.76:
                    fc.set_px(x, y, c_white)
                elif val > 0.56:
                    fc.set_px(x, y, c_ice)
                elif val > 0.26:
                    fc.set_px(x, y, c_cyan)
                elif val > 0.04:
                    fc.set_px(x, y, c_mid)
                else:
                    fc.set_px(x, y, c_dark)

    # Side electric arcs bridging between adjacent coils in empty gap rows (y=7..11, y=14..18) & crown (y=1..2)
    arc_frames = {
        1: [(1, 18), (1, 17), (2, 16)],
        2: [(14, 17), (14, 16), (13, 15)],
        3: [(1, 11), (1, 10), (2, 9)],
        4: [(14, 10), (14, 9), (13, 8)],
        5: [(6, 2), (7, 1), (9, 2)],
        6: [(8, 1), (7, 2), (1, 16)],
        7: [(14, 9), (2, 17)],
    }
    for i, (ax, ay) in enumerate(arc_frames.get(f, [])):
        if fc.get_orig(ax, ay)[3] == 0:
            fc.set_px(ax, ay, c_white if i == 1 else c_cyan)

    return fc.im


# =============================================================================
# 7. monster_gyms__mk-monster-gyms-gyp_crystal (16x32, 8f)
# =============================================================================
def anim_gyp_crystal(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_pure = hex_rgba("#ffffff")
    c_hi = hex_rgba("#f0faff")
    c_mid = hex_rgba("#c4e6fa")
    c_low = hex_rgba("#9ccff0")
    c_deep = hex_rgba("#7ebae6")
    c_collar = hex_rgba("#f4f2fc")
    c_ped = hex_rgba("#b8b0dc")
    c_ped_hi = hex_rgba("#d6d0f0")

    facet_set = {c_hi, c_mid, c_low}

    # Diagonal prismatic light wave sweeping smoothly across facets
    for y in range(5, 24):
        for x in range(3, 13):
            oc = fc.get_orig(x, y)
            if oc not in facet_set:
                continue
            # Facet index gives distinct normal angle per vertical facet!
            if x <= 4:
                facet_phase = 0.0
            elif x <= 6:
                facet_phase = 1.3
            elif x <= 8:
                facet_phase = 2.4
            elif x <= 10:
                facet_phase = 3.5
            else:
                facet_phase = 4.7

            shimmer = math.sin(tau - facet_phase * 0.7 - y * 0.22)
            # Diagonal gleam line sweeping top-left -> bottom-right
            gleam_pos = 6.0 + (f / N) * 24.0
            diag_dist = abs((x + y * 0.65) - gleam_pos)

            if diag_dist < 1.15:
                fc.set_px(x, y, c_pure)
            elif shimmer > 0.55:
                fc.set_px(x, y, c_hi)
            elif shimmer > -0.05:
                fc.set_px(x, y, c_mid)
            elif shimmer > -0.60:
                fc.set_px(x, y, c_low)
            else:
                fc.set_px(x, y, c_deep)

    # Pedestal collar & upper stone glow (y=24..26)
    breath = math.sin(tau)
    for x in range(4, 12):
        if fc.get_orig(x, 24) == c_collar:
            fc.set_px(x, 24, c_pure if breath > 0.3 else c_collar)
        if breath > 0.45 and fc.get_orig(x, 25) == c_ped:
            fc.set_px(x, 25, c_ped_hi)

    # Rising tiny crystal starlight motes outside upper facets
    motes = {
        1: [(3, 9)],
        2: [(3, 8), (13, 8)],
        3: [(3, 7), (13, 7)],
        4: [(4, 5), (12, 6)],
        5: [(12, 5)],
        6: [(2, 11)],
        7: [(2, 10)],
    }
    for mx, my in motes.get(f, []):
        if fc.get_orig(mx, my)[3] == 0:
            fc.set_px(mx, my, c_hi if f % 2 == 0 else c_mid)

    return fc.im


# =============================================================================
# 8. monster_gyms__mk-monster-gyms-gyp_orb (16x32, 8f)
# =============================================================================
def anim_gyp_orb(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_out = hex_rgba("#4a4a62")
    c_white = hex_rgba("#ffffff")
    c_pink_hi = hex_rgba("#eaa0d4")
    c_pink = hex_rgba("#d070b4")
    c_mag = hex_rgba("#a8448c")
    c_deep = hex_rgba("#7a2868")
    c_gold = hex_rgba("#f0c840")
    c_gold_hi = hex_rgba("#ffe478")

    # Smooth levitation bob: orb in orig occupies y=7..18 (gap at y=19, pedestal at y=20..31)
    # Max 1px step per frame: 0, -1, -1, -2, -2, -1, -1, 0 -> combined with internal swirl!
    bob_table = [0, -1, -1, -2, -2, -1, -1, 0]
    dy = bob_table[f % 8]

    # Clear orb zone y=4..19
    for y in range(4, 20):
        for x in range(1, 15):
            fc.set_px(x, y, TRANSPARENT)

    # Copy shifted orb & animate swirling psychic nebula inside sphere (orig center ~ (7.5, 12.5))
    swirl_x = 6.2 + 1.8 * math.cos(tau)
    swirl_y = 11.2 + 1.4 * math.sin(tau)

    for oy in range(7, 19):
        ny = oy + dy
        for ox in range(2, 14):
            oc = fc.get_orig(ox, oy)
            if oc[3] == 0:
                continue
            if oc == c_out:
                fc.set_px(ox, ny, c_out)
            else:
                # Distance from orbiting psychic core inside orb
                d = math.hypot(ox - swirl_x, oy - swirl_y)
                spiral = math.sin(d * 1.1 - tau + math.atan2(oy - 12.5, ox - 7.5))
                if d < 1.15:
                    fc.set_px(ox, ny, c_white)
                elif d < 2.4:
                    fc.set_px(ox, ny, c_pink_hi if spiral > 0.2 else c_pink)
                elif oy <= 14 and spiral > 0.45:
                    fc.set_px(ox, ny, c_pink)
                elif oy >= 15 or d > 4.6:
                    fc.set_px(ox, ny, c_deep if spiral < 0.2 else c_mag)
                else:
                    fc.set_px(ox, ny, c_mag)

    # Floating psychic energy motes in the levitation gap (y=17..19) & beside orb
    gap_motes = {
        1: [(6, 19, c_pink)],
        2: [(9, 19, c_pink), (5, 18, c_mag)],
        3: [(7, 19, c_gold), (10, 18, c_pink)],
        4: [(8, 18, c_pink_hi), (6, 19, c_mag)],
        5: [(9, 18, c_pink)],
        6: [(7, 19, c_mag)],
        7: [(8, 19, c_pink)],
    }
    for mx, my, mc in gap_motes.get(f, []):
        if fc.im.getpixel((mx, my))[3] == 0:
            fc.set_px(mx, my, mc)

    # Golden pedestal ring shimmer (y=27, x=5..10)
    gx = 5 + (f % 6)
    fc.set_px(gx, 27, c_gold_hi)

    return fc.im


# =============================================================================
# 9. monster_overworld__mk-monster-overworld-c_healer (32x32, 8f)
# =============================================================================
def anim_c_healer(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_white = hex_rgba("#ffffff")
    c_dome_hi = hex_rgba("#e8f8ff")
    c_dome_mid = hex_rgba("#a8d0f0")
    c_dome_deep = hex_rgba("#7eb4e8")
    c_gold = hex_rgba("#fff0a0")
    c_gold_mid = hex_rgba("#f8d468")
    c_cyan_hi = hex_rgba("#9cf0ff")
    c_slot_top = hex_rgba("#6890e0")
    c_slot_bot = hex_rgba("#3858b0")
    c_rim = hex_rgba("#58b068")
    c_rim_hi = hex_rgba("#86e096")

    # 1) 6 Pokeball slots on tray:
    # Cols: 0 -> x=7..10, 1 -> x=14..17, 2 -> x=21..24; Rows: y=14..16 and y=18..20
    col_ranges = [(7, 10), (14, 17), (21, 24)]
    row_ranges = [(14, 16), (18, 20)]

    # Slot intensity per column across frames 1..7:
    # f=1: col 0 lights up; f=2: col 1 lights up; f=3: col 2 lights up;
    # f=4: ALL 3 golden-white full heal; f=5: ALL 3 soothing cyan-emerald resonance;
    # f=6: warm afterglow; f=7: cool settle back toward f=0
    for c_idx, (x0, x1) in enumerate(col_ranges):
        if f == c_idx + 1:
            mode = "gold_peak"
        elif f > c_idx + 1 and f <= 3:
            mode = "warm_hold"
        elif f == 4:
            mode = "all_flash"
        elif f == 5:
            mode = "all_cyan"
        elif f == 6:
            mode = "afterglow"
        else:
            mode = "settle"

        for (y0, y1) in row_ranges:
            for y in range(y0, y1 + 1):
                ry = y - y0  # 0, 1, 2
                for x in range(x0, x1 + 1):
                    rx = x - x0  # 0..3
                    if mode == "gold_peak":
                        col = c_white if ry == 0 or (ry == 1 and rx in (1, 2)) else c_gold
                    elif mode == "warm_hold":
                        col = c_white if (rx == 0 and ry == 0) else (c_gold if ry <= 1 else c_gold_mid)
                    elif mode == "all_flash":
                        col = c_white if ry <= 1 else c_gold
                    elif mode == "all_cyan":
                        col = c_white if (rx in (1, 2) and ry == 0) else (c_cyan_hi if ry <= 1 else c_slot_top)
                    elif mode == "afterglow":
                        col = c_dome_hi if (rx == 0 and ry == 0) else (c_dome_mid if ry <= 1 else c_slot_top)
                    else:  # settle (f=7, or unlit cols in f=1,2)
                        if f == 7:
                            col = c_white if (rx == 0 and ry == 0) else (c_slot_top if ry == 0 else (c_slot_top if ry == 1 and rx <= 1 else c_slot_bot if ry == 2 else c_slot_top))
                            if ry == 1 and rx == 3:
                                col = c_dome_mid
                        else:
                            col = fc.get_orig(x, y)
                    fc.set_px(x, y, col)

    # 2) Green tray rim (y=13, x=5..26) resonance sweep
    if f in (4, 5):
        for x in range(5, 27):
            fc.set_px(x, 13, c_rim_hi if (x + f) % 2 == 0 or f == 4 else c_rim)
    else:
        sweep_x = 5 + int((f / N) * 22)
        for x in range(max(5, sweep_x - 2), min(27, sweep_x + 3)):
            fc.set_px(x, 13, c_rim_hi)

    # 3) Upper glass dome concentric healing energy pulse (y=3..12, x=6..25)
    dome_set = {c_dome_hi, c_dome_mid}
    dcx, dcy = 15.0, 7.0
    for y in range(3, 13):
        for x in range(6, 26):
            oc = fc.get_orig(x, y)
            if oc not in dome_set:
                continue
            r = math.hypot((x - dcx) * 0.75, y - dcy)
            ring = math.sin(r * 0.9 - tau)
            if f in (4, 5) and r < 5.2:
                fc.set_px(x, y, c_white if r < 3.0 else c_dome_hi)
            elif ring > 0.45:
                fc.set_px(x, y, c_white if r < 4.2 else c_dome_hi)
            elif ring > -0.25:
                fc.set_px(x, y, c_dome_hi if r < 5.0 else c_dome_mid)
            else:
                fc.set_px(x, y, c_dome_mid if r < 6.0 else c_dome_deep)

    return fc.im


# =============================================================================
# 10. monster_dungeon__mk-monster-dungeon-pw_console (32x32, 8f)
# =============================================================================
def anim_pw_console(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_scr_bg = hex_rgba("#5888c0")
    c_scr_top = hex_rgba("#a8d0f0")
    c_grn = hex_rgba("#88d090")
    c_grn_hi = hex_rgba("#d8ffe0")
    c_white = hex_rgba("#ffffff")

    # 3 CRT Monitors: L (x=5..9), M (x=14..18), R (x=23..27), y=7..11 (y=6 is top glare #a8d0f0)
    screens = [(5, 0.0), (14, 2.1), (23, 4.2)]
    for x0, phase_off in screens:
        # Clear screen body y=7..11 to blue background
        for y in range(7, 12):
            for x in range(x0, x0 + 5):
                fc.set_px(x, y, c_scr_bg)
        # Draw scrolling oscilloscope trace across 5 columns
        head_dx = (f + int(phase_off)) % 5
        for dx in range(5):
            x = x0 + dx
            w = math.sin(tau - dx * 1.15 + phase_off)
            wy = 9 - int(round(w * 1.4))
            wy = max(7, min(11, wy))
            fc.set_px(x, wy, c_grn_hi if dx == head_dx else c_grn)
        # Subtle top-glare shimmer at y=6
        gx = x0 + (f % 5)
        fc.set_px(gx, 6, c_white if f % 2 == 1 else c_scr_top)

    # Control desk button pads at y=20..21:
    # 7 pairs at x = 3, 7, 11, 15, 19, 23, 27
    pad_xs = [3, 7, 11, 15, 19, 23, 27]
    active_pad = pad_xs[(f - 1) % len(pad_xs)]
    for px in pad_xs:
        base_col = fc.get_orig(px, 20)
        if px == active_pad:
            hi_col = lerp_rgb(base_col, c_white, 0.55)
            fc.set_px(px, 20, c_white)
            fc.set_px(px + 1, 20, hi_col)
            fc.set_px(px, 21, hi_col)

    return fc.im


# =============================================================================
# 11. monster_dungeon__mk-monster-dungeon-pw_gen (32x32, 8f)
# =============================================================================
def anim_pw_gen(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_white = hex_rgba("#ffffff")
    c_silver_hi = hex_rgba("#e8e8f0")
    c_silver = hex_rgba("#d0d8e0")
    c_vent = hex_rgba("#687080")
    c_cop_hi = hex_rgba("#e8a058")
    c_cop_mid = hex_rgba("#c07030")
    c_cop_dk = hex_rgba("#8a4a20")
    c_plasma = hex_rgba("#b8f0ff")
    c_plasma_mid = hex_rgba("#68c4ec")

    # 1) Spinning top flywheel dome (y=4..7): rotate vent slots across cylindrical cap
    dome_set = {c_silver_hi, c_silver, c_vent}
    for y in range(4, 8):
        for x in range(6, 26):
            oc = fc.get_orig(x, y)
            if oc not in dome_set:
                continue
            # 3 rotor blades around cylinder -> 3*theta + 2*pi*f/8
            nx = (x - 15.5) / 10.5
            nx = max(-0.98, min(0.98, nx))
            ang = math.asin(nx)
            blade = math.cos(2.0 * ang - tau)
            # Keep left highlight bias for 3D cylinder lighting
            lit_bias = -0.35 * nx
            if blade > 0.62:
                fc.set_px(x, y, c_vent)
            elif blade + lit_bias > 0.05:
                fc.set_px(x, y, c_silver_hi)
            else:
                fc.set_px(x, y, c_silver)

    # 2) Upper (y=10..12) and lower (y=18..20) spinning copper rotor bands (x=5..26)
    for band_idx, (y0, y1) in enumerate([(10, 12), (18, 20)]):
        direction = 1.0 if band_idx == 0 else -1.0  # counter-rotating or phase-shifted bands!
        for x in range(5, 27):
            nx = (x - 15.5) / 11.5  # -1 (left lit) to +1 (right shadow)
            ang = math.asin(max(-0.98, min(0.98, nx)))
            groove = math.sin(6.0 * ang - direction * tau)
            # Base 3D lighting: left=cop_hi, mid=cop_mid, right=cop_dk, modulated by rotating commutator grooves
            if nx < -0.52:
                col = c_cop_mid if groove < -0.65 else c_cop_hi
            elif nx < 0.45:
                if groove > 0.68:
                    col = c_cop_hi
                elif groove < -0.68:
                    col = c_cop_dk
                else:
                    col = c_cop_mid
            else:
                col = c_cop_mid if groove > 0.72 else c_cop_dk
            for y in range(y0, y1 + 1):
                fc.set_px(x, y, col)

    # 3) Central plasma core viewport (x=13..18, y=15)
    spark_x = 13 + int(round(2.5 + 2.5 * math.sin(tau)))
    for x in range(13, 19):
        d = abs(x - spark_x)
        if d == 0:
            fc.set_px(x, 15, c_white)
        elif d == 1:
            fc.set_px(x, 15, c_plasma)
        else:
            fc.set_px(x, 15, c_plasma_mid)

    return fc.im


# =============================================================================
# 12. monster_gyms__mk-monster-gyms-gyp_quiz (16x32, 8f)
# =============================================================================
def anim_gyp_quiz(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)

    c_scr = hex_rgba("#5888c0")
    c_scr_hi = hex_rgba("#6c9cd4")
    c_white = hex_rgba("#ffffff")
    c_gold = hex_rgba("#fff0a0")
    c_red = hex_rgba("#e04040")
    c_red_hi = hex_rgba("#f88080")
    c_red_dim = hex_rgba("#b83238")
    c_blue = hex_rgba("#6890e0")
    c_blue_hi = hex_rgba("#a8c8f8")
    c_blue_dim = hex_rgba("#486cb8")

    # 1) Screen interior x=4..10, y=7..13: clear to blue + horizontal scanline + animated '?' mark
    scan_y = 7 + (f % 7)
    for y in range(7, 14):
        for x in range(4, 11):
            fc.set_px(x, y, c_scr_hi if y == scan_y else c_scr)

    # '?' glyph bobs 1px upward on frames 3, 4, 5 and shimmers gold/white
    q_dy = -1 if f in (3, 4, 5) else 0
    q_pixels = [(6, 8), (7, 8), (8, 8), (8, 9), (7, 10), (7, 12)]
    for idx, (qx, qy) in enumerate(q_pixels):
        ny = qy + q_dy
        if 7 <= ny <= 13:
            is_gold = (idx == (f % len(q_pixels))) or (f == 4 and ny == 11)
            fc.set_px(qx, ny, c_gold if is_gold else c_white)

    # 2) Alternating invitation glow on Red button (x=3..5, y=17..18) & Blue button (x=9..11, y=17..18)
    if f in (1, 2, 3):
        # Red button highlighted
        fc.set_px(3, 17, c_white if f == 2 else c_red_hi)
        fc.set_px(4, 17, c_red_hi)
        fc.set_px(5, 17, c_red_hi if f == 2 else c_red)
        fc.set_px(9, 18, c_blue_dim)
        fc.set_px(10, 18, c_blue_dim)
        fc.set_px(11, 18, c_blue_dim)
    elif f in (5, 6, 7):
        # Blue button highlighted
        fc.set_px(9, 17, c_white if f == 6 else c_blue_hi)
        fc.set_px(10, 17, c_blue_hi)
        fc.set_px(11, 17, c_blue_hi if f == 6 else c_blue)
        fc.set_px(3, 18, c_red_dim)
        fc.set_px(4, 18, c_red_dim)
        fc.set_px(5, 18, c_red_dim)
    elif f == 4:
        # Both buttons poised with crisp top sheen
        fc.set_px(4, 17, c_red_hi)
        fc.set_px(10, 17, c_blue_hi)

    return fc.im


# =============================================================================
# 13. monster_overworld__mk-monster-overworld-c_pc (16x32, 8f)
# =============================================================================
def anim_c_pc(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)

    c_scr = hex_rgba("#a8d0f0")
    c_glare = hex_rgba("#e8f8ff")
    c_white = hex_rgba("#ffffff")
    c_ui_dk = hex_rgba("#5888c0")
    c_ui_mid = hex_rgba("#7aaad8")
    c_led = hex_rgba("#88d090")
    c_led_hi = hex_rgba("#c6fad0")
    c_led_dim = hex_rgba("#58a868")

    # 1) CRT Screen (x=3..12, y=6..13):
    # Subtle downward refresh bar + live PC storage box cursor scanning across 3 mini slots
    scan_y = 6 + f  # f=1..7 -> y=7..13
    for y in range(6, 14):
        for x in range(3, 13):
            if y == scan_y:
                fc.set_px(x, y, c_glare)

    # Draw 3 tiny storage data bars on rows y=8, 10, 12 (x=5..11) with active cursor
    cursor_row = [8, 8, 10, 10, 12, 12, 10][f - 1]
    cursor_len = [3, 5, 4, 6, 3, 5, 2][f - 1]
    for ry in (8, 10, 12):
        length = cursor_len if ry == cursor_row else 3
        for dx in range(length):
            x = 5 + dx
            if x <= 11:
                fc.set_px(x, ry, c_ui_dk if ry == cursor_row else c_ui_mid)
        # Blinking white cursor head on active row
        if ry == cursor_row and 5 + length <= 11:
            fc.set_px(5 + length, ry, c_white)

    # 2) Green power LED at (12, 26) + drive read tick on y=19
    if f in (2, 3):
        fc.set_px(12, 26, c_led_hi)
        fc.set_px(4 + f, 19, c_led)
    elif f in (5, 6):
        fc.set_px(12, 26, c_led_dim)
    else:
        fc.set_px(12, 26, c_led_hi if f == 4 else c_led)

    return fc.im


# =============================================================================
# 14. monster_overworld__mk-monster-overworld-h_tv (16x32, 8f)
# =============================================================================
def anim_h_tv(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_border = hex_rgba("#5888c0")
    c_scr = hex_rgba("#a8d0f0")
    c_mid = hex_rgba("#7aa8d8")
    c_glare = hex_rgba("#e8f8ff")
    c_white = hex_rgba("#ffffff")
    c_led_hi = hex_rgba("#ff7878")
    c_led_dim = hex_rgba("#b83038")

    # TV screen inner region x=4..11, y=8..14:
    # Keep #a8d0f0 luminous screen base so Frame 0 transition is seamless; animate moving broadcast wave & scanline!
    c_wave = hex_rgba("#82b4e4")
    scan_y = 8 + (f % 7)
    for y in range(8, 15):
        for x in range(4, 12):
            oc = fc.get_orig(x, y)
            wave_y = 11.2 + 1.3 * math.sin(tau - x * 0.85)
            if y == scan_y:
                fc.set_px(x, y, c_white if oc == c_glare else c_glare)
            elif abs(y - wave_y) < 0.75:
                fc.set_px(x, y, c_glare if (x + f) % 4 == 0 else c_wave)
            elif y > wave_y + 1.2 and (x + y + f) % 2 == 0:
                fc.set_px(x, y, c_wave)
            else:
                fc.set_px(x, y, oc)

    # Red power LED at (13, 17)
    if f in (2, 3, 4):
        fc.set_px(13, 17, c_led_hi)
    elif f in (6, 7):
        fc.set_px(13, 17, c_led_dim)

    # Lower cabinet glass reflection subtle glint (x=4..6, y=23..26)
    if f in (3, 4, 5):
        fc.set_px(5, 24, c_glare)

    return fc.im


# =============================================================================
# 15. monster_rooms__mk-monster-rooms-lab_bigmachine (48x48, 8f)
# =============================================================================
def anim_lab_bigmachine(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_white = hex_rgba("#ffffff")
    c_glare = hex_rgba("#e8f8ff")
    c_pale = hex_rgba("#a8d0f0")
    c_glow = hex_rgba("#a8c8f8")
    c_mid = hex_rgba("#6890e0")
    c_glass = hex_rgba("#5888c0")
    c_deep = hex_rgba("#3858b0")

    dome_liquid_set = {c_white, c_glare, c_pale, c_glow, c_mid, c_glass, c_deep}

    # 1) Upper glass containment dome (y=6..15, x=10..37 — all in Row 0 valid tiles!)
    # In orig, bright plasma core sits at (19..20, 10..11). Let it orbit smoothly on a 3D ellipse:
    # At f=0, angle=0 -> (19.5, 10.5). Over f=1..7 it orbits right -> back -> left -> front!
    orb_x = 23.0 - 3.5 * math.cos(tau)
    orb_y = 10.8 + 1.3 * math.sin(tau)

    for y in range(6, 16):
        for x in range(10, 38):
            oc = fc.get_orig(x, y)
            if oc not in dome_liquid_set:
                continue
            # Keep far-left outer glass specular highlights (x <= 15 where orig is e/b) crisp
            if x <= 15 and oc in (c_glare, c_pale):
                fc.set_px(x, y, c_white if (f in (3, 4) and oc == c_glare and 8 <= y <= 11) else oc)
                continue

            d = math.hypot((x - orb_x) * 0.88, y - orb_y)
            if d < 1.45:
                fc.set_px(x, y, c_white)
            elif d < 2.9:
                fc.set_px(x, y, c_glow)
            elif d < 5.6:
                fc.set_px(x, y, c_mid)
            elif d < 8.4:
                fc.set_px(x, y, c_glass)
            else:
                # Preserve right-side shadow depth in dome
                fc.set_px(x, y, c_deep if x >= 27 else c_glass)

    # Rising tiny containment bubbles inside dome (y=7..14, x=18..29)
    for b_idx, base_x in enumerate([18, 23, 27]):
        by = 14 - ((f + b_idx * 3) % 7)
        bx = base_x + ((f + b_idx) % 2)
        if fc.get_orig(bx, by) in dome_liquid_set:
            fc.set_px(bx, by, c_glare)

    # 2) Side pillar energy rings at y=22..23 (left x=10..15 in tile 3, right x=32..35 in tile 5;
    #    center tile (16..31, 16..31) is -1 and automatically untouched!)
    ring_pulse = math.sin(tau)
    sweep_pos = f % 6
    for idx, x in enumerate(range(10, 16)):
        if idx == sweep_pos or ring_pulse > 0.55:
            fc.set_px(x, 22, c_white)
            fc.set_px(x, 23, c_glow)
        else:
            fc.set_px(x, 22, c_glow)
            fc.set_px(x, 23, c_mid)

    for idx, x in enumerate(range(32, 36)):
        if idx == (sweep_pos % 4) or ring_pulse > 0.55:
            fc.set_px(x, 22, c_white)
            fc.set_px(x, 23, c_glow)
        else:
            fc.set_px(x, 22, c_glow)
            fc.set_px(x, 23, c_mid)

    return fc.im


# =============================================================================
# 16. monster_rooms__mk-monster-rooms-lab_machine (32x32, 8f)
# =============================================================================
def anim_lab_machine(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    c_scr_blue = hex_rgba("#5888c0")
    c_scr_grn = hex_rgba("#88d090")
    c_scr_hi = hex_rgba("#d2fce0")
    c_coral = hex_rgba("#f09888")
    c_coral_hi = hex_rgba("#ffd0c4")
    c_dial_lt = hex_rgba("#d0d8e0")
    c_dial_mid = hex_rgba("#a0a8b8")
    c_status_lt = hex_rgba("#d0d0d8")

    # 1) Top monitor (x=12..18, y=4..6): scroll the orig 7-column waveform horizontally by f columns!
    for y in (4, 5, 6):
        for dx in range(7):
            src_x = 12 + ((dx - f) % 7)
            col = fc.get_orig(src_x, y)
            if col == c_scr_grn and dx == (f % 7) and y == 5:
                col = c_scr_hi
            fc.set_px(12 + dx, y, col)

    # 2) Left circular centrifuge rotor (x=2..9, y=12..14, center=(5.5, 13.0))
    dial_set = {c_coral, c_dial_lt, c_dial_mid}
    cx, cy = 5.5, 13.0
    for y in range(12, 15):
        for x in range(2, 10):
            oc = fc.get_orig(x, y)
            if oc not in dial_set:
                continue
            ang = math.atan2(y - cy, x - cx)
            r = math.hypot(x - cx, y - cy)
            # 3 coral rotor sample tubes spinning clockwise
            spoke = math.cos(3.0 * ang - tau)
            if r < 1.1:
                fc.set_px(x, y, c_dial_lt)
            elif spoke > 0.62 and 1.1 <= r <= 3.1:
                fc.set_px(x, y, c_coral_hi if spoke > 0.88 else c_coral)
            elif r <= 2.3:
                fc.set_px(x, y, c_dial_lt)
            else:
                fc.set_px(x, y, c_dial_mid)

    # 3) Right small status indicator window (x=24..26, y=8, orig is #d0d0d8)
    sx = 24 + (f % 3)
    fc.set_px(sx, 8, c_scr_grn if f % 2 == 1 else c_scr_blue)

    return fc.im


# =============================================================================
# 17. monster_climate__mk-monster-climate-steam_vent (16x32, 8f)
# =============================================================================
def anim_steam_vent(orig: Image.Image, item: dict, f: int, N: int) -> Image.Image:
    fc = FrameCanvas(orig, item)
    tau = 2.0 * math.pi * (f / N)

    # Orig steam uses semi-transparent #faf8f6/#d2cccc (alpha 68..200 -> soft mist luminance).
    # Match that gentle mist luminance ramp with strict opaque alpha=255 so Frame 0 -> Frame 1 has zero glare pop!
    c_core = hex_rgba("#dedad8")
    c_lit = hex_rgba("#c4bec0")
    c_mid = hex_rgba("#9c969a")
    c_wisp = hex_rgba("#767076")
    c_lava = hex_rgba("#c8481c")
    c_lava_hi = hex_rgba("#e86a34")
    c_lava_dk = hex_rgba("#9c3414")

    # Clear upper steam region y=0..24 (leave rock crater y=25..31 intact!)
    for y in range(0, 25):
        for x in range(0, 16):
            fc.set_px(x, y, TRANSPARENT)

    # Continuous upward S-wave steam plume anchored at crater throat (y=20..24, x=7..10)
    for y in range(2, 25):
        if y >= 20:
            # Dense hot steam throat right above volcanic vent
            sway = int(round(0.35 * math.sin(tau - (24 - y) * 0.6)))
            bx = 7 + sway
            fc.set_px(bx, y, c_core if y >= 22 else c_lit)
            fc.set_px(bx + 1, y, c_mid)
            fc.set_px(bx + 2, y, c_lit)
            fc.set_px(bx + 3, y, c_mid if y >= 22 else c_wisp)
        else:
            u = (20.0 - y) / 18.0  # 0 at y=20 -> 1 at y=2 (fades cooler/wispier as it rises, matching orig alpha gradient!)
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

    # Secondary right-hand wisp rising from y=19 -> y=13 across frames and evaporating
    wisp_top = 17 - (f % 5)
    wisp_bot = min(19, wisp_top + 2)
    for wy in range(wisp_top, wisp_bot + 1):
        wx = 10 + (1 if wy <= 15 else 0)
        if fc.im.getpixel((wx, wy))[3] == 0:
            fc.set_px(wx, wy, c_mid if wy >= 17 else c_wisp)
        if wy >= 17 and fc.im.getpixel((wx + 1, wy))[3] == 0:
            fc.set_px(wx + 1, wy, c_wisp)

    # Subtle top-most evaporating wisp at y=1 on frames 1, 2
    if f in (1, 2):
        fc.set_px(7 + (f - 1), 1, c_wisp)

    # Geothermal magma glow pulse on crater rim (y=27..29 where orig has #c8481c)
    heat = math.sin(tau)
    for y in range(27, 30):
        for x in range(2, 14):
            if fc.get_orig(x, y) == c_lava:
                if heat > 0.35:
                    fc.set_px(x, y, c_lava_hi if y <= 28 else c_lava)
                elif heat < -0.40:
                    fc.set_px(x, y, c_lava_dk if y == 29 else c_lava)

    return fc.im


# =============================================================================
# Dispatch Table
# =============================================================================
ANIMATORS = {
    "monster_coast__mk-monster-coast-fountain": anim_fountain,
    "monster_coast__mk-monster-coast-lighthouse": anim_lighthouse,
    "monster_gyms__mk-monster-gyms-gyp_brazier": anim_brazier,
    "monster_overworld__mk-monster-overworld-c_screen": anim_c_screen,
    "monster_rooms__mk-monster-rooms-lab_server": anim_lab_server,
    "monster_dungeon__mk-monster-dungeon-pw_coil": anim_pw_coil,
    "monster_gyms__mk-monster-gyms-g_pylon": anim_g_pylon,
    "monster_gyms__mk-monster-gyms-gyp_crystal": anim_gyp_crystal,
    "monster_gyms__mk-monster-gyms-gyp_orb": anim_gyp_orb,
    "monster_overworld__mk-monster-overworld-c_healer": anim_c_healer,
    "monster_dungeon__mk-monster-dungeon-pw_console": anim_pw_console,
    "monster_dungeon__mk-monster-dungeon-pw_gen": anim_pw_gen,
    "monster_gyms__mk-monster-gyms-gyp_quiz": anim_gyp_quiz,
    "monster_overworld__mk-monster-overworld-c_pc": anim_c_pc,
    "monster_overworld__mk-monster-overworld-h_tv": anim_h_tv,
    "monster_rooms__mk-monster-rooms-lab_bigmachine": anim_lab_bigmachine,
    "monster_rooms__mk-monster-rooms-lab_machine": anim_lab_machine,
    "monster_climate__mk-monster-climate-steam_vent": anim_steam_vent,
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
