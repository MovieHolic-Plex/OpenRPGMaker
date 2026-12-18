#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J06 Onsen, Ryokan & Sento — Batch j06_b07
(목욕 용품·케로린 대야·유노하나·타월 거치대·보일러 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - No baked-in people
  - Form-Class 3/4 top-down orthographic RPG perspective (zero trapezoid / isometric side faces)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ==============================================================================
# 1. jp-j06-kerorin-stack (32x32, 2x2, Class C)
# Unmistakable Japanese sento icon: tidy stack of bright-yellow round Kerorin
# bath basins beside stacked cedar bath stools
# ==============================================================================
def gen_kerorin_stack() -> None:
    c = Canvas(32, 32)
    sh = P["asphalt"][1]

    # Grounding shadows (bottom-right offset for top-left light source)
    c.fill_ellipse(9.5, 28.5, 7.0, 2.2, sh)
    c.fill_rect(17, 27, 30, 29, sh)
    c.hline(18, 29, 30, sh)

    # --- RIGHT: Stacked Cedar Bath Stools (3 nested Japanese hinoki sento stools, x=17..29, y=9..28) ---
    wd_out = P["wood"][1]
    wd_dk = P["wood"][2]
    cd_sh = P["cedar"][2]
    cd_md = P["cedar"][4]
    cd_lt = P["cedar"][5]
    cd_hi = P["cedar"][6]
    cr_hi = P["cream"][5]

    # Back arch shadow / inner cavity under stacked stools
    c.fill_rect(19, 19, 27, 26, P["darkwood"][1])
    # Back inner leg depth hints
    c.fill_rect(19, 20, 20, 25, wd_dk)
    c.fill_rect(26, 20, 27, 25, wd_dk)

    # Left & Right vertical slab legs of the bottom stool (x=17..19, x=27..29, y=19..28)
    for lx0 in (17, 27):
        c.fill_rect(lx0, 19, lx0 + 2, 28, cd_md)
        c.vline(lx0, 19, 28, wd_out)
        c.vline(lx0 + 2, 19, 28, wd_out)
        c.vline(lx0 + 1, 20, 27, cd_lt if lx0 == 17 else cd_sh)
        c.hline(lx0, lx0 + 2, 28, wd_out)
        # Dark rubber/wet wood foot pad
        c.hline(lx0, lx0 + 2, 27, wd_dk)

    # Front arch apron under bottom stool
    c.hline(19, 27, 21, wd_out)
    c.hline(20, 26, 20, cd_sh)

    # Nested Stool #1 (bottom seat rim, y=17..19)
    c.fill_rect(17, 17, 29, 19, cd_md)
    c.stroke_rect(17, 17, 29, 19, wd_out)
    c.hline(18, 28, 18, cd_lt)

    # Nested Stool #2 (middle seat rim, y=14..17)
    c.fill_rect(17, 14, 29, 16, cd_md)
    c.stroke_rect(17, 14, 29, 17, wd_out)
    c.hline(18, 28, 15, cd_lt)
    c.hline(18, 28, 16, cd_sh)

    # Top Stool #3: Full 3/4 rectangular cypress seat top (x=17..29, y=8..14 -> 6px top plane + front bevel)
    c.fill_rect(17, 8, 29, 14, wd_out)
    c.fill_rect(18, 9, 28, 13, cd_lt)
    # Wood plank grain lines across top seat
    c.hline(18, 28, 9, cd_hi)
    c.hline(18, 28, 11, cd_md)
    c.hline(18, 28, 13, cr_hi)  # bright front bevel edge
    # Iconic central oval finger/drainage slot in top sento stool
    c.hline(21, 25, 11, wd_out)
    c.set(22, 11, P["darkwood"][1])
    c.set(23, 11, P["darkwood"][1])
    c.set(24, 11, P["darkwood"][1])
    # Side leg flares peeking slightly on Nested Stools #2 & #3
    c.vline(17, 14, 28, wd_out)
    c.vline(29, 14, 28, wd_out)

    # --- LEFT: Tidy Stack of 5 Bright-Yellow Round Kerorin Bath Basins (x=2..15, y=6..28) ---
    yl_out = P["yellow"][0]    # #4a3020 warm dark amber-brown outline (no #000000)
    yl_sep = P["orange"][1]    # #783420 crisp separation groove between nested yellow tubs
    yl_sh = P["orange"][3]     # #d07a2c warm golden-orange right-side curve shade
    yl_dk = P["yellow"][2]     # #aa8024 deeper yellow
    yl_md = P["yellow"][3]     # #d4ac38 rich Kerorin mid yellow
    yl_br = P["yellow"][4]     # #ecd060 signature bright Kerorin yellow
    yl_hi = P["yellow"][5]     # #f8eca0 specular yellow rim gleam
    rd_dk = P["red"][2]        # #8e2a30 Kerorin red print
    rd_br = P["red"][3]        # #b84434 bright vermilion logo

    # Build 5 nested basins from bottom (idx=0 at base y=24) up to top (idx=4 at y=12)
    # Continuous smooth cylinder stack body first so side walls have zero sawtooth gaps
    c.fill_rect(2, 9, 15, 25, yl_out)
    for yy in range(10, 25):
        c.set(3, yy, yl_hi if yy % 3 != 0 else yl_sep)
        c.fill_rect(4, yy, 10, yy, yl_br)
        c.fill_rect(11, yy, 13, yy, yl_md)
        c.set(14, yy, yl_sh)

    base_ys = [24, 21, 18, 15, 12]
    for b_idx, by in enumerate(base_ys):
        # Lower tapered tub bowl visible below bottom rim (y=25..28)
        if b_idx == 0:
            for dy in range(1, 5):
                yy = by + dy
                inset = 1 if dy < 3 else 2
                x1, x2 = 2 + inset, 15 - inset
                c.hline(x1, x2, yy, yl_md)
                c.set(x1, yy, yl_out)
                c.set(x2, yy, yl_out)
                if x1 + 1 <= x2 - 1:
                    c.set(x1 + 1, yy, yl_br)
                    c.set(x2 - 1, yy, yl_sh)
            c.hline(4, 13, by + 4, yl_out)

        # Curved 3/4 nested rim lip + separation groove for each stacked Kerorin basin
        for x in range(3, 15):
            curve = 0 if x in (3, 14) else (1 if x in (4, 5, 12, 13) else 2)
            yy = by + curve - 1
            lip_tone = yl_hi if x <= 7 else (yl_br if x <= 11 else yl_sh)
            c.set(x, yy - 1, lip_tone)
            c.set(x, yy, yl_br if x <= 9 else yl_md)
            c.set(x, yy + 1, yl_sep if b_idx > 0 else yl_dk)

    # Top Kerorin Basin Full 3/4 Elliptical Open Rim & Interior (x=2..15, y=6..14)
    # Outer rim outline ellipse
    c.hline(5, 12, 6, yl_out)
    c.hline(3, 14, 7, yl_out)
    for yy in range(8, 12):
        c.hline(2, 15, yy, yl_out)
    c.hline(3, 14, 12, yl_out)
    c.hline(5, 12, 13, yl_out)

    # Bright yellow rolled rim lip
    c.hline(5, 12, 7, yl_hi)
    c.set(3, 8, yl_hi)
    c.set(4, 8, yl_hi)
    c.set(13, 8, yl_br)
    c.set(14, 8, yl_sh)
    for yy in range(9, 12):
        c.set(3, yy, yl_hi if yy == 9 else yl_br)
        c.set(14, yy, yl_sh)
    c.hline(4, 10, 12, yl_hi)
    c.hline(11, 13, 12, yl_br)

    # Concave interior wall & flat yellow inner bottom of top Kerorin basin (x=4..13, y=8..11)
    c.hline(5, 12, 8, yl_dk)   # inner back shadow wall under upper rim
    c.hline(4, 13, 9, yl_md)
    c.hline(4, 13, 10, yl_br)
    c.hline(5, 12, 11, yl_br)

    # Iconic Red "ケロリン" (Kerorin) Printed Mark inside the yellow basin bottom!
    # Red outer arc / oval frame hint + bold red katakana characters across center (x=6..11, y=9..10)
    c.set(6, 9, rd_br)
    c.set(8, 9, rd_dk)
    c.set(9, 9, rd_br)
    c.set(11, 9, rd_dk)
    c.hline(6, 11, 10, rd_br)
    c.set(7, 10, yl_br)
    c.set(10, 10, rd_dk)

    c.save("jp-j06-kerorin-stack")


# ==============================================================================
# 2. jp-j06-hinoki-bucket-set (32x32, 2x2, Class C)
# Refined hot-spring inn cypress-wood soaking pail with copper hoops, matching
# hinoki bath stool, and neatly folded white towel
# ==============================================================================
def gen_hinoki_bucket_set() -> None:
    c = Canvas(32, 32)
    sh = P["asphalt"][1]

    # Ground shadows for 3-piece diagonal composition
    c.fill_rect(4, 19, 19, 21, sh)          # under hinoki stool (back-left)
    c.fill_ellipse(22.5, 28.5, 7.5, 2.2, sh)  # under copper-hooped pail (front-right)
    c.fill_rect(3, 27, 14, 29, sh)          # under folded white towel (front-left)

    wd_out = P["wood"][1]
    wd_dk = P["wood"][2]
    cd_dk = P["cedar"][2]
    cd_md = P["cedar"][4]
    cd_lt = P["cedar"][5]
    cd_hi = P["cedar"][6]
    cr_lt = P["cream"][5]
    cr_hi = P["cream"][6]

    # --- 1. Back-Left: Matching Hinoki Cypress Bath Stool (x=3..18, y=5..20) ---
    # Open underside shadow & back arch depth
    c.fill_rect(6, 13, 15, 18, P["darkwood"][1])
    c.hline(6, 15, 13, wd_out)
    c.hline(7, 14, 14, cd_dk)  # recessed brace bar under seat

    # Left slab leg (x=4..6, y=12..20) & Right slab leg (x=15..17, y=12..20)
    for lx in (4, 15):
        c.fill_rect(lx, 12, lx + 2, 20, cd_md)
        c.vline(lx, 12, 20, wd_out)
        c.vline(lx + 2, 12, 20, wd_out)
        c.vline(lx + 1, 13, 19, cd_lt if lx == 4 else cd_dk)
        c.hline(lx, lx + 2, 19, wd_dk)
        c.hline(lx, lx + 2, 20, wd_out)

    # Stool 6px 3/4 rectangular top seat (x=3..18, y=5..11) + 1px front underside lip (y=12)
    c.fill_rect(3, 5, 18, 12, wd_out)
    c.fill_rect(4, 6, 17, 10, cd_lt)
    c.hline(4, 17, 6, cd_hi)
    c.hline(4, 17, 8, cd_md)   # cypress wood plank seam
    c.hline(4, 17, 10, cr_lt)  # crisp 1px front bevel highlight
    c.hline(4, 17, 11, cd_dk)  # 1px front thickness edge
    # Central oval drainage/carry slot in seat top
    c.hline(9, 12, 8, wd_out)
    c.set(10, 8, P["darkwood"][1])
    c.set(11, 8, P["darkwood"][1])

    # --- 2. Front-Left: Neatly Folded White Ryokan Guest Towel (x=2..13, y=22..28) ---
    wh_out = P["coolwhite"][0]
    wh_sh = P["coolwhite"][2]
    wh_md = P["white"][4]
    wh_lt = P["white"][5]
    wh_hi = P["white"][6]
    nv_md = P["navy"][3]

    # Small dark-slate/bamboo soap coaster or folded towel stack directly
    c.fill_rect(2, 22, 13, 28, wh_out)
    # 3px 3/4 top face of folded towel (y=23..25)
    c.fill_rect(3, 23, 12, 25, wh_hi)
    c.hline(3, 12, 23, wh_lt)
    # Woven indigo ryokan crest stripe across folded towel top
    c.vline(10, 23, 25, nv_md)
    c.set(5, 24, P["red"][3])  # tiny red onsen seal stitch
    # Layered front folded edge (y=26..27) showing fluffy double fold!
    c.hline(3, 12, 26, wh_sh)  # fold crease
    c.hline(3, 12, 27, wh_md)
    c.set(10, 27, P["navy"][2])

    # --- 3. Front-Right: Hinoki Cypress Soaking Pail with Copper Hoops (x=15..29, y=12..28) ---
    # Cylindrical stave body (x=15..29, y=16..28)
    for y in range(16, 28):
        inset = 1 if y >= 27 else 0
        x1, x2 = 15 + inset, 29 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                c.set(x, y, wd_out)
            elif x <= 17:
                c.set(x, y, cd_lt)
            elif x <= 20:
                c.set(x, y, cd_hi)  # left-center sunlit stave gleam
            elif x <= 24:
                c.set(x, y, cd_md)
            elif x <= 26:
                c.set(x, y, cd_dk)
            else:
                c.set(x, y, wd_dk)

    # Subtle vertical stave seam lines on cypress pail
    for sx in (18, 22, 26):
        for sy in range(18, 27):
            c.set(sx, sy, cd_md if sx == 18 else wd_dk)

    # Bottom curved base outline of pail
    c.hline(17, 27, 28, wd_out)
    c.set(16, 27, wd_out)
    c.set(28, 27, wd_out)

    # Two gleaming hammered Copper Hoops (銅タガ) wrapping around cylinder!
    # Upper copper hoop at y=20..21, lower copper hoop at y=24..25
    cp_out = P["brick"][1]
    cp_dk = P["orange"][1]
    cp_md = P["orange"][3]
    cp_br = P["orange"][4]
    cp_hi = P["orange"][5]
    for hy in (20, 24):
        for x in range(15, 30):
            curve_y = hy + (1 if 18 <= x <= 26 else 0)
            if x in (15, 29):
                c.set(x, curve_y, cp_out)
            elif x in (18, 19, 20):
                c.set(x, curve_y, cp_hi)  # bright metallic copper sheen
            elif x < 24:
                c.set(x, curve_y, cp_br if x < 22 else cp_md)
            else:
                c.set(x, curve_y, cp_dk)

    # 3/4 Elliptical Open Top of Hinoki Pail (x=15..29, y=12..18 -> 7px deep ellipse!)
    c.hline(18, 26, 12, wd_out)
    c.hline(16, 28, 13, wd_out)
    for yy in range(14, 17):
        c.hline(15, 29, yy, wd_out)
    c.hline(16, 28, 17, wd_out)
    c.hline(18, 26, 18, wd_out)

    # Thick cypress wood top rim ring
    c.hline(18, 26, 13, cd_hi)
    c.set(16, 14, cd_hi)
    c.set(17, 14, cr_lt)
    c.set(27, 14, cd_md)
    c.set(28, 14, cd_dk)
    c.set(16, 15, cd_hi)
    c.set(28, 15, cd_dk)
    c.set(16, 16, cd_lt)
    c.set(17, 16, cr_lt)
    c.set(27, 16, cd_md)
    c.set(28, 16, cd_dk)
    c.hline(18, 26, 17, cr_lt)

    # Warm clear hot-spring water filling the pail interior (x=17..27, y=14..16)
    c.hline(18, 26, 14, cd_dk)  # inner wet wood back wall above water line
    c.hline(17, 27, 15, P["teal"][4])
    c.hline(18, 26, 16, P["glass"][5])
    # Water surface sparkle
    c.set(19, 15, P["glass"][6])
    c.set(20, 15, cr_hi)
    c.set(24, 16, P["teal"][5])

    c.save("jp-j06-hinoki-bucket-set")


# ==============================================================================
# 3. jp-j06-towel-rack-dry (32x32, 2x2, Class C)
# Classic collapsible wooden ryokan towel-drying horse neatly draped with
# printed '♨' white guest bath towels
# ==============================================================================
def gen_towel_rack_dry() -> None:
    c = Canvas(32, 32)
    sh = P["asphalt"][1]

    # Ground shadow under front-to-back skid feet & hanging towels
    c.fill_rect(4, 25, 8, 29, sh)
    c.fill_rect(25, 25, 29, 29, sh)
    c.fill_rect(7, 27, 26, 28, sh)

    wd_out = P["wood"][1]
    wd_dk = P["wood"][2]
    cd_dk = P["cedar"][2]
    cd_md = P["cedar"][4]
    cd_lt = P["cedar"][5]
    cd_hi = P["cedar"][6]

    wh_out = P["coolwhite"][0]
    wh_dk = P["coolwhite"][1]
    wh_sh = P["coolwhite"][2]
    wh_cr = P["coolwhite"][3]
    wh_lt = P["white"][5]
    wh_hi = P["white"][6]
    rd_dk = P["red"][2]
    rd_br = P["red"][3]
    nv_md = P["navy"][3]

    # --- Back Structural Elements (drawn first for accurate 3/4 occlusion) ---
    # Left & right rear legs / front-to-back stabilizer feet (back portion higher & darker: y=23..25)
    c.fill_rect(4, 23, 6, 25, wd_dk)
    c.stroke_rect(4, 23, 6, 25, wd_out)
    c.fill_rect(25, 23, 27, 25, wd_dk)
    c.stroke_rect(25, 23, 27, 25, wd_out)

    # Lower rear tie-dowel bar (y=21..22, x=5..26)
    c.hline(5, 26, 21, wd_out)
    c.hline(5, 26, 22, wd_dk)

    # Rear vertical posts rising to top-back rail (y=5..24)
    for rx in (5, 25):
        c.fill_rect(rx, 5, rx + 1, 24, cd_dk)
        c.vline(rx, 5, 24, wd_out)
        c.vline(rx + 2, 5, 24, wd_out)

    # Upper-Back Horizontal Drying Rail (y=5..6, x=5..26)
    c.hline(5, 26, 5, wd_out)
    c.hline(6, 25, 6, cd_lt)
    c.hline(6, 25, 7, wd_out)

    # Back Towel draped over upper-back rail (x=10..21, y=4..14, peeking above front rail!)
    c.fill_rect(10, 4, 21, 12, wh_out)
    c.fill_rect(11, 5, 20, 8, wh_lt)
    c.hline(11, 20, 5, wh_hi)  # rounded top fold over back dowel
    c.vline(13, 5, 8, nv_md)   # blue ryokan stripe on back towel
    c.vline(18, 5, 8, nv_md)

    # --- Front Upright Posts & Stepped Front Drying Rail ---
    # Front-to-back skid feet extending forward to y=28 (brighter front foot)
    for fx in (3, 25):
        c.fill_rect(fx, 25, fx + 3, 28, wd_out)
        c.fill_rect(fx + 1, 25, fx + 2, 27, cd_lt)
        c.set(fx + 1, 25, cd_hi)

    # Front vertical posts (x=3..5 on left, x=26..28 on right, y=8..28)
    for px in (3, 26):
        c.fill_rect(px, 8, px + 2, 27, wd_out)
        c.vline(px + 1, 9, 26, cd_lt if px == 3 else cd_md)
        # Brass/wood folding hinge pin at mid-height (y=16)
        c.set(px + 1, 16, P["yellow"][4])

    # Front Main Drying Rail (x=2..29, y=9..11, protruding 1px past uprights with dowel caps)
    c.fill_rect(2, 9, 29, 11, wd_out)
    c.hline(3, 28, 10, cd_hi)
    c.set(2, 10, cd_lt)
    c.set(29, 10, cd_md)

    # Middle-lower auxiliary towel bar (x=4..27, y=17..18, visible in gap between towels)
    c.hline(4, 27, 17, wd_out)
    c.hline(5, 26, 18, cd_md)
    c.hline(4, 27, 19, wd_out)

    # --- TWO CRISP WHITE GUEST TOWELS WITH RED '♨' ONSEN SYMBOL ON FRONT RAIL ---
    # Towel 1 (Left: x=6..15, y=9..24)
    c.fill_rect(6, 9, 15, 24, wh_out)
    # Back hanging layer peeking 1px on right/bottom for 3D folded cloth depth
    c.vline(15, 11, 23, wh_dk)
    # Rounded top wrap over front rail (y=9..10)
    c.hline(7, 14, 9, wh_hi)
    c.hline(7, 14, 10, wh_hi)
    # Front hanging cloth face (x=7..14, y=11..23)
    c.fill_rect(7, 11, 14, 23, wh_hi)
    c.vline(7, 11, 22, wh_lt)
    c.vline(14, 11, 22, wh_cr)  # subtle cloth edge shade
    # Bottom woven hem stripe & tasseled edge
    c.hline(7, 14, 22, wh_sh)
    for tx in range(7, 15, 2):
        c.set(tx, 24, wh_lt)

    # Clear Red '♨' Onsen Crest on Left Towel (x=8..13, y=14..19)
    # 3 rising steam waves (x=9, 11, 13 at y=14..16)
    c.vline(9, 14, 16, rd_br)
    c.vline(11, 13, 16, rd_dk)
    c.vline(13, 14, 16, rd_br)
    # Curved hot-spring tub bowl arc underneath (x=8..13, y=17..19)
    c.set(8, 17, rd_dk)
    c.set(13, 17, rd_dk)
    c.set(8, 18, rd_br)
    c.set(13, 18, rd_br)
    c.hline(9, 12, 19, rd_dk)

    # Towel 2 (Right: x=17..25, y=9..23 — slightly shorter tenugui towel)
    c.fill_rect(17, 9, 25, 23, wh_out)
    c.hline(18, 24, 9, wh_hi)
    c.hline(18, 24, 10, wh_hi)
    c.fill_rect(18, 11, 24, 22, wh_lt)
    c.fill_rect(18, 11, 22, 21, wh_hi)
    c.vline(24, 11, 22, wh_cr)
    # Indigo horizontal guest stripe near hem + compact red '♨' mark
    c.hline(18, 24, 20, nv_md)
    # Red '♨' on Right Towel (x=19..23, y=13..18)
    c.vline(19, 14, 15, rd_br)
    c.vline(21, 13, 15, rd_dk)
    c.vline(23, 14, 15, rd_br)
    c.set(19, 17, rd_br)
    c.set(23, 17, rd_br)
    c.hline(20, 22, 18, rd_dk)

    c.save("jp-j06-towel-rack-dry")


# ==============================================================================
# 4. jp-j06-onsen-sake-float (32x16, 2x1, Class C)
# Iconic luxury hot-spring vignette: floating hinoki wood tray carrying a
# ceramic sake flask (tokkuri) and two tiny ochoko cups on steaming water
# ==============================================================================
def gen_onsen_sake_float() -> None:
    c = Canvas(32, 16)

    # --- Steaming Hot-Spring Water Ripple Ring (x=2..29, y=8..15) ---
    wt_dp = P["teal"][2]
    wt_md = P["teal"][3]
    wt_lt = P["teal"][4]
    gl_md = P["glass"][4]
    gl_lt = P["glass"][5]
    gl_hi = P["glass"][6]
    wh_hi = P["white"][6]

    # Outer & inner concentric elliptical water ripples cradling the floating tray
    c.fill_ellipse(15.5, 11.5, 13.5, 3.6, gl_md)
    c.fill_ellipse(15.5, 11.5, 11.8, 3.0, wt_lt)
    # Crisp bright ripple arcs on outer water edge
    for rx in (3, 4, 5, 26, 27, 28):
        c.set(rx, 11, gl_hi)
    c.hline(6, 11, 14, gl_lt)
    c.hline(20, 25, 14, gl_hi)
    c.hline(11, 20, 15, wt_md)
    c.set(8, 14, wh_hi)
    c.set(23, 13, wh_hi)
    # Submerged dark water contact shadow directly beneath tray hull
    c.hline(7, 24, 13, wt_dp)
    c.set(6, 12, wt_dp)
    c.set(25, 12, wt_dp)

    # --- Floating Rimmed Hinoki Cypress Tray (浮き盆, x=6..25, y=5..12) ---
    wd_out = P["wood"][1]
    wd_dk = P["wood"][2]
    cd_dk = P["cedar"][2]
    cd_md = P["cedar"][4]
    cd_lt = P["cedar"][5]
    cd_hi = P["cedar"][6]
    cr_lt = P["cream"][5]

    # Tray outer rounded-corner 3/4 rectangular frame
    c.fill_rect(7, 5, 24, 12, wd_out)
    c.vline(6, 6, 11, wd_out)
    c.vline(25, 6, 11, wd_out)

    # Back gallery rim (y=5..6) & side rims
    c.hline(7, 24, 6, cd_lt)
    c.set(7, 7, cd_hi)
    c.set(24, 7, cd_md)

    # Sunken hinoki wood tray deck (x=8..23, y=7..10 -> 4px flat 3/4 deck!)
    c.fill_rect(8, 7, 23, 10, cd_md)
    c.hline(8, 23, 8, cd_lt)
    c.hline(8, 23, 10, cd_dk)  # inner shadow behind front gallery rim

    # Raised Front Gallery Rim & Wet Lower Cypress Hull (y=11..12)
    c.hline(7, 24, 11, cr_lt)  # crisp bright front rim top edge
    c.hline(7, 24, 12, wd_dk)  # wet cypress side dipping into water
    c.set(8, 12, cd_dk)
    c.set(9, 12, cd_dk)

    # Contact shadows on tray deck under tokkuri and ochoko cups
    c.hline(10, 15, 10, wd_dk)
    c.hline(16, 19, 9, wd_dk)
    c.hline(19, 22, 10, wd_dk)

    # --- Ceramic Sake Flask (徳利 Tokkuri) on Left-Center of Tray (x=9..14, y=1..10) ---
    ck_out = P["kuro"][2]
    ck_sh = P["coolwhite"][2]
    ck_md = P["coolwhite"][4]
    ck_hi = P["white"][6]
    nv_bd = P["navy"][3]
    nv_dk = P["navy"][2]

    # Bulbous lower flask belly (x=9..14, y=5..9)
    c.fill_rect(10, 5, 13, 9, ck_md)
    c.vline(9, 6, 8, ck_out)
    c.vline(14, 6, 8, ck_out)
    c.hline(10, 13, 10, ck_out)
    c.set(9, 9, ck_out)
    c.set(14, 9, ck_out)
    # Glazed ceramic shading & indigo hand-painted belly band
    c.vline(10, 5, 8, ck_hi)   # sunlit left ceramic gleam
    c.vline(13, 5, 8, ck_sh)   # shaded right curve
    c.hline(10, 13, 7, nv_bd)  # classic blue Tokkuri stripe
    c.set(13, 7, nv_dk)

    # Slender neck (x=11..12, y=3..4) & flared pouring mouth (x=10..13, y=1..2)
    c.set(10, 4, ck_out)
    c.set(11, 4, ck_hi)
    c.set(12, 4, ck_sh)
    c.set(13, 4, ck_out)
    c.set(10, 3, ck_out)
    c.set(11, 3, ck_hi)
    c.set(12, 3, ck_md)
    c.set(13, 3, ck_out)
    # Flared top lip (y=1..2)
    c.hline(10, 13, 1, ck_out)
    c.set(10, 2, ck_hi)
    c.set(11, 2, P["kuro"][1])  # dark hollow sake spout opening
    c.set(12, 2, ck_hi)
    c.set(13, 2, ck_sh)

    # --- Two Tiny Ceramic Ochoko Sake Cups (お猪口) Staggered in 3/4 Depth ---
    # Cup 1 (back-right: x=16..19, y=5..8)
    c.fill_rect(16, 5, 19, 8, ck_out)
    c.set(17, 5, ck_hi)
    c.set(18, 5, P["cream"][5])  # warm sake liquid gleam inside cup!
    c.set(17, 6, ck_hi)
    c.set(18, 6, ck_md)
    c.set(17, 7, nv_bd)
    c.set(18, 7, nv_dk)

    # Cup 2 (front-right: x=19..22, y=7..10)
    c.fill_rect(19, 7, 22, 10, ck_out)
    c.set(20, 7, ck_hi)
    c.set(21, 7, P["cream"][5])  # warm sake surface inside cup
    c.set(20, 8, ck_hi)
    c.set(21, 8, ck_md)
    c.set(20, 9, nv_bd)
    c.set(21, 9, nv_dk)

    # --- Delicate Escaping White Steam Wisps (binary alpha, y=0..6) ---
    st_lt = P["white"][5]
    st_md = P["coolwhite"][4]
    # Left steam curl rising from hot water
    c.set(4, 6, st_md)
    c.set(3, 5, st_lt)
    c.set(4, 4, wh_hi)
    c.set(5, 2, st_lt)
    c.set(4, 1, st_md)
    # Right steam curl rising past tray & cups
    c.set(27, 6, st_md)
    c.set(28, 5, st_lt)
    c.set(27, 3, wh_hi)
    c.set(26, 2, st_lt)
    c.set(27, 0, st_md)
    # Tiny warm wisp above hot sake tokkuri
    c.set(15, 2, st_lt)
    c.set(16, 0, st_md)

    c.save("jp-j06-onsen-sake-float")


# ==============================================================================
# 5. jp-j06-shampoo-basket-on (32x16, 2x1, Class C)
# Charming guest bath-hopping woven bamboo caddy packed with amber shampoo
# bottles, rolled white towel, and bar soap
# ==============================================================================
def gen_shampoo_basket_on() -> None:
    c = Canvas(32, 16)
    sh = P["asphalt"][1]

    # Grounding shadow beneath woven bamboo caddy (x=5..28, y=13..15)
    c.fill_rect(6, 14, 27, 15, sh)
    c.set(5, 14, sh)
    c.set(28, 14, sh)

    wd_out = P["wood"][1]
    wd_dk = P["wood"][2]
    st_dk = P["straw"][1]
    st_md = P["straw"][3]
    st_lt = P["straw"][4]
    st_hi = P["straw"][5]
    cd_md = P["cedar"][4]
    cd_lt = P["cedar"][5]

    # --- Rear Arched Bamboo Carry Handle & Back Basket Rim (drawn behind contents) ---
    # Rear rim of oval-rectangular caddy (x=6..25, y=5..6)
    c.hline(7, 24, 5, wd_out)
    c.hline(7, 24, 6, st_md)
    # Dark interior basket cavity (x=7..24, y=6..8)
    c.fill_rect(7, 6, 24, 8, P["darkwood"][1])

    # Overarching woven bamboo handle rising at x=5..26, y=0..7 (side arches framing bottles!)
    # Left handle upright & arch shoulder
    c.vline(5, 4, 8, wd_out)
    c.vline(6, 3, 7, st_lt)
    c.set(7, 2, wd_out)
    c.set(7, 3, st_hi)
    c.set(8, 1, wd_out)
    c.set(8, 2, st_hi)
    # Top bamboo handle span (x=9..22, y=0..1)
    c.hline(9, 22, 0, wd_out)
    c.hline(9, 22, 1, st_hi)
    c.hline(10, 21, 2, wd_dk)
    # Right handle arch shoulder & upright
    c.set(23, 1, wd_out)
    c.set(23, 2, st_lt)
    c.set(24, 2, wd_out)
    c.set(24, 3, st_md)
    c.vline(25, 3, 7, st_md)
    c.vline(26, 4, 8, wd_out)

    # --- Packed Bath-Hopping Amenities Inside Caddy (x=7..24, y=2..9) ---
    # 1. Tall Amber Shampoo Pump Bottle (left, x=8..11, y=2..8)
    am_out = P["brick"][0]
    am_dk = P["orange"][1]
    am_md = P["orange"][3]
    am_lt = P["orange"][4]
    am_hi = P["orange"][5]
    # Pump head & spout at y=2..3
    c.hline(8, 10, 2, P["kuro"][2])
    c.set(7, 2, P["kuro"][3])  # tiny pump nozzle beak pointing left
    c.set(9, 3, P["steel"][5])
    # Amber bottle body (x=8..11, y=4..8)
    c.fill_rect(8, 4, 11, 8, am_out)
    c.vline(9, 4, 8, am_lt)
    c.vline(10, 4, 8, am_md)
    c.set(9, 4, am_hi)
    # Minimalist cream apothecary label on bottle
    c.fill_rect(9, 6, 10, 7, P["cream"][6])

    # 2. Second Amber Conditioner Bottle (center-left, x=12..15, y=3..8)
    c.hline(13, 14, 3, P["kuro"][2])
    c.set(12, 3, P["kuro"][3])
    c.fill_rect(12, 4, 15, 8, am_out)
    c.vline(13, 5, 8, am_hi)
    c.vline(14, 5, 8, am_dk)
    c.fill_rect(13, 6, 14, 7, P["white"][5])

    # 3. Fluffy Rolled White Bath Towel (center-right, x=16..20, y=3..8)
    # Shows 3/4 circular spiral roll end on top + plump white cylinder!
    wh_out = P["coolwhite"][0]
    wh_sh = P["coolwhite"][2]
    wh_lt = P["white"][5]
    wh_hi = P["white"][6]
    c.fill_rect(16, 3, 20, 8, wh_out)
    c.fill_rect(17, 4, 19, 8, wh_hi)
    # Spiral swirl dot inside top of rolled towel
    c.set(18, 4, wh_sh)
    c.set(19, 5, wh_lt)
    # Blue yukata band wrapping rolled towel
    c.hline(17, 19, 7, P["navy"][3])

    # 4. Pastel Bar Soap in Dish / Hinoki Soap Bar (right, x=21..24, y=5..8)
    # Charming sakura-pink & cream bath soap bar angled neatly in corner
    c.fill_rect(21, 5, 24, 8, P["pink"][1])
    c.fill_rect(21, 5, 23, 7, P["pink"][4])
    c.hline(21, 23, 5, P["pink"][5])
    c.set(22, 6, wh_hi)  # glossy soap highlight

    # --- Front Woven Bamboo Basket Rim & Basketwork Body (x=5..26, y=8..14) ---
    # Braided front gallery rim (y=8..9) wrapping in front of contents!
    c.hline(5, 26, 8, wd_out)
    for x in range(6, 26):
        c.set(x, 9, st_hi if x % 2 == 0 else cd_lt)
    c.set(5, 9, wd_out)
    c.set(26, 9, wd_out)

    # Woven lattice bamboo body (y=10..13) with unmistakable crisscross plaiting!
    for y in range(10, 14):
        inset = 1 if y == 13 else 0
        x1, x2 = 5 + inset, 26 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                c.set(x, y, wd_out)
            else:
                # Alternating woven bamboo strip texture shaded left-to-right
                even = (x + y) % 2 == 0
                if x < 11:
                    tone = st_hi if even else cd_lt
                elif x < 20:
                    tone = st_lt if even else cd_md
                else:
                    tone = st_md if even else st_dk
                c.set(x, y, tone)

    # Bottom woven foot rim (y=14)
    c.hline(7, 24, 14, wd_out)

    c.save("jp-j06-shampoo-basket-on")


# ==============================================================================
# 6. jp-j06-yumomi-boards (48x32, 3x2, Class C)
# Authentic Kusatsu-Onsen wooden stand leaning three tall flat wooden yumomi
# water-stirring paddles painted with red crest
# ==============================================================================
def gen_yumomi_boards() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]

    # Grounding shadow under A-frame rack skid feet & bottom trough
    c.fill_rect(6, 26, 43, 30, sh)
    c.hline(8, 42, 31, sh)

    dw_out = P["darkwood"][0]
    dw_dk = P["darkwood"][2]
    dw_md = P["darkwood"][4]
    dw_lt = P["darkwood"][5]
    wd_md = P["wood"][4]
    wd_lt = P["wood"][5]
    wd_hi = P["wood"][6]

    # --- 1. Traditional Dark-Cedar Kusatsu Rack Stand (Rear & Side Frame, x=5..42, y=10..30) ---
    # Front-to-back wooden skid feet on Left (x=5..9, y=24..30) & Right (x=38..42, y=24..30)
    # Rear of skid higher & darker (y=24..26), front of skid lower & brighter (y=27..30)
    for sx in (5, 38):
        c.fill_rect(sx, 24, sx + 4, 30, dw_out)
        c.fill_rect(sx + 1, 24, sx + 3, 26, dw_dk)   # rear receding foot
        c.fill_rect(sx + 1, 27, sx + 3, 28, wd_lt)   # 2px 3/4 front skid top face
        c.hline(sx + 1, sx + 3, 27, wd_hi)
        c.hline(sx + 1, sx + 3, 29, dw_md)           # 1px front skid vertical toe

    # Rear angled brace posts behind upper crossbar (x=7..8 and x=39..40, y=11..25)
    for bx in (7, 39):
        c.fill_rect(bx, 11, bx + 1, 25, dw_dk)
        c.vline(bx - 1, 11, 25, dw_out)
        c.vline(bx + 2, 11, 25, dw_out)

    # Upper Notched Leaning Crossbar (x=4..43, y=11..14 -> 2px 3/4 top + 1px front face)
    c.fill_rect(4, 11, 43, 14, dw_out)
    c.hline(5, 42, 12, wd_hi)
    c.hline(5, 42, 13, wd_md)

    # Front upright A-frame posts (left x=5..8, right x=39..42, y=10..28)
    for ux in (5, 39):
        c.fill_rect(ux, 10, ux + 3, 27, dw_out)
        c.fill_rect(ux + 1, 10, ux + 2, 11, wd_hi)   # post top end-grain cap
        c.vline(ux + 1, 12, 26, wd_lt)
        c.vline(ux + 2, 12, 26, dw_md)

    # Lower Slotted Footrest Trough / Ledger (back rail drawn before paddles: x=8..39, y=25..28)
    c.fill_rect(8, 25, 39, 29, dw_out)
    c.hline(9, 38, 26, dw_dk)  # recessed slot channel where paddle tips sit!

    # --- 2. Three Tall Flat Wooden Yumomi Water-Stirring Paddles (湯もみ板) ---
    # Paddles at x0 in (10, 20, 30), each 8px wide (x0..x0+7), spanning y=2..28!
    # Built from aged hinoki/pine planks with bevelled grip shoulders, 1px right-side
    # plank thickness edge, subtle damp lower wood tone, and vermilion Kusatsu '♨' crest!
    pd_out = P["wood"][1]
    pd_edge = P["cedar"][3]    # 1px side thickness edge of flat wooden plank
    pd_damp = P["cedar"][4]    # slightly darker water-seasoned lower blade
    pd_mid = P["cedar"][5]     # warm pine/hinoki mid blade
    pd_lt = P["cedar"][6]      # sunlit upper plank face
    pd_hi = P["cream"][5]      # crisp left bevel highlight
    rd_dk = P["red"][2]
    rd_br = P["red"][3]
    rd_lt = P["red"][4]

    for idx, x0 in enumerate((10, 20, 30)):
        # Top rounded grip handle of yumomi paddle (x0+2..x0+5, y=2..6)
        c.hline(x0 + 2, x0 + 5, 2, pd_out)
        for gy in range(3, 7):
            c.set(x0 + 1, gy, pd_out)
            c.set(x0 + 2, gy, pd_hi)
            c.set(x0 + 3, gy, pd_lt)
            c.set(x0 + 4, gy, pd_mid)
            c.set(x0 + 5, gy, pd_edge)
            c.set(x0 + 6, gy, pd_out)

        # Tapered paddle shoulder transition (y=7..8) widening to full 8px blade (x0..x0+7)
        c.set(x0, 8, pd_out)
        c.set(x0 + 1, 7, pd_out)
        c.hline(x0 + 2, x0 + 5, 7, pd_lt)
        c.set(x0 + 6, 7, pd_out)
        c.set(x0 + 1, 8, pd_hi)
        c.hline(x0 + 2, x0 + 5, 8, pd_lt)
        c.set(x0 + 6, 8, pd_edge)
        c.set(x0 + 7, 8, pd_out)

        # Main tall flat wooden stirring blade (x0..x0+7, y=9..27)
        for by in range(9, 28):
            c.set(x0, by, pd_out)
            c.set(x0 + 7, by, pd_out)
            # 1px right plank thickness edge so it reads as solid 3D timber board
            c.set(x0 + 6, by, pd_edge if by < 22 else P["wood"][3])
            # Main flat front face (x0+1..x0+5)
            face_c = pd_lt if by < 16 else (pd_mid if by < 23 else pd_damp)
            for fx in range(x0 + 1, x0 + 6):
                c.set(fx, by, face_c)
            # Crisp left sunlit edge highlight & subtle vertical wood grain streak
            c.set(x0 + 1, by, pd_hi if by < 20 else pd_lt)
            if by in (10, 11, 21, 22, 24):
                c.set(x0 + 4, by, pd_mid if by < 16 else pd_damp)

        # Decorative Painted Vermilion Kusatsu Crest & Bands on Each Paddle Face (x0+1..x0+5)
        # Upper & lower thin red accent bands (y=11 and y=22)
        c.hline(x0 + 2, x0 + 5, 11, rd_br)
        c.set(x0 + 5, 11, rd_dk)
        c.hline(x0 + 2, x0 + 5, 22, rd_br)
        c.set(x0 + 5, 22, rd_dk)

        # Central Red Kusatsu Onsen Crest ('♨' / Diamond Medallion at y=13..20, x0+1..x0+5)
        # Steam waves (y=14..16)
        c.vline(x0 + 2, 14, 16, rd_br)
        c.vline(x0 + 3, 13, 16, rd_dk)
        c.vline(x0 + 4, 14, 16, rd_lt)
        # Hot-spring bowl emblem (y=17..19)
        c.set(x0 + 1, 17, rd_br)
        c.set(x0 + 5, 17, rd_dk)
        c.set(x0 + 1, 18, rd_dk)
        c.set(x0 + 5, 18, rd_dk)
        c.hline(x0 + 2, x0 + 4, 19, rd_dk)
        c.hline(x0 + 2, x0 + 4, 18, rd_br)
        # Slight center variation on middle paddle (#2): red crest circle top accent
        if idx == 1:
            c.hline(x0 + 2, x0 + 4, 10, rd_dk)

    # Front retaining lip of lower footrest trough overlapping the very bottom tips of paddles (y=27..29)
    c.hline(8, 39, 27, wd_hi)
    c.hline(8, 39, 28, dw_lt)
    c.hline(8, 39, 29, dw_out)

    c.save("jp-j06-yumomi-boards")


# ==============================================================================
# 7. jp-j06-onsen-rule-board (48x32, 3x2, Class B)
# Traditional Japanese hot-spring bathhouse wall signboard framed in dark cedar
# detailing mineral spring contents and bathing etiquette pictograms
# ==============================================================================
def gen_onsen_rule_board() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]

    # Wall/ground drop shadow under dark cedar signboard & mounting brackets
    c.fill_rect(4, 28, 45, 30, sh)
    c.vline(45, 7, 29, sh)

    dw_out = P["darkwood"][0]
    dw_dk = P["darkwood"][2]
    dw_md = P["darkwood"][3]
    dw_lt = P["darkwood"][4]
    dw_hi = P["darkwood"][5]
    wd_hi = P["wood"][5]

    # --- 1. Traditional Sloped Cedar Shingle Protective Eave Hood (庇屋根, x=2..45, y=2..6) ---
    # Class B slim architectural signboard canopy (4px 3/4 sloped cedar cap + 1px eave trim)
    c.fill_rect(3, 2, 44, 3, dw_out)
    c.fill_rect(2, 3, 45, 6, dw_out)
    c.hline(4, 43, 3, wd_hi)     # top ridge beam highlight
    c.hline(3, 44, 4, dw_hi)     # sloped cedar roof plane
    c.hline(3, 44, 5, dw_lt)
    # Vertical cedar roof plank seams across the eave hood
    for rx in range(6, 43, 4):
        c.set(rx, 4, dw_md)
        c.set(rx, 5, dw_dk)
    c.hline(3, 44, 6, P["cedar"][4])  # crisp 1px front fascia edge

    # --- 2. Dark Cedar Signboard Frame & Short Wall/Stand Brackets (x=3..44, y=7..29) ---
    c.fill_rect(3, 7, 44, 28, dw_out)
    # 1px eave cast shadow at y=7
    c.hline(4, 43, 7, P["darkwood"][1])
    # Outer dark-cedar frame rails & stiles
    c.fill_rect(4, 8, 43, 27, dw_md)
    c.hline(4, 43, 8, dw_hi)
    c.vline(4, 8, 27, dw_lt)
    c.vline(43, 8, 27, dw_dk)
    c.hline(4, 43, 27, dw_lt)

    # Two sturdy dark-cedar bottom mounting brackets / short feet (y=28..30)
    for mx in (7, 38):
        c.fill_rect(mx, 28, mx + 2, 30, dw_out)
        c.set(mx + 1, 28, dw_lt)
        c.set(mx + 1, 29, dw_dk)

    # Decorative antique brass corner plates on cedar frame
    br_hi = P["yellow"][4]
    br_md = P["yellow"][2]
    for cx, cy in ((4, 8), (43, 8), (4, 27), (43, 27)):
        c.set(cx, cy, br_hi)
    c.set(5, 8, br_md)
    c.set(42, 8, br_md)

    # Central dark-cedar vertical divider mullion (x=23..24, y=8..27)
    c.vline(23, 8, 27, dw_out)
    c.vline(24, 8, 27, dw_lt)

    # --- 3. LEFT PANEL (x=6..22, y=9..25): Mineral Spring Analysis Chart (温泉成分表) ---
    cr_bg = P["cream"][6]
    cr_md = P["cream"][5]
    cr_ln = P["cream"][3]
    ink_dk = P["kuro"][2]
    ink_md = P["kuro"][4]
    rd_st = P["red"][3]

    c.fill_rect(6, 9, 22, 25, cr_bg)
    c.hline(6, 22, 9, cr_md)  # subtle inner frame bevel shadow

    # Header title bar ("温泉分析書") + vermilion official hanko seal stamp
    c.hline(8, 17, 10, ink_dk)
    c.hline(8, 15, 11, ink_md)
    c.fill_rect(19, 10, 20, 11, rd_st)  # 2x2 vermilion red certification stamp!

    # Ruled Mineral Analysis Grid Table (x=7..21, y=13..24)
    c.stroke_rect(7, 13, 21, 24, cr_ln)
    c.hline(7, 21, 16, cr_ln)
    c.hline(7, 21, 19, cr_ln)
    c.hline(7, 21, 22, cr_ln)
    c.vline(12, 13, 24, cr_ln)

    # Crisp mineral data rows inside table cells (pH / Temp / Sulfur / Sodium ions)
    # Row 1: Spring temperature (red thermometer bar!)
    c.hline(8, 10, 14, ink_dk)
    c.hline(14, 18, 14, rd_st)
    c.set(19, 14, P["orange"][4])
    # Row 2: pH / Alkaline mineral level (blue/teal indicator)
    c.hline(8, 11, 17, ink_dk)
    c.hline(14, 19, 17, P["teal"][3])
    # Row 3: Sulfur / Yunohana content (golden sulfur bar + text)
    c.hline(8, 10, 20, ink_md)
    c.hline(14, 17, 20, P["yellow"][3])
    c.set(19, 20, ink_md)
    # Row 4: Mineral summary text dots
    c.hline(8, 11, 23, ink_md)
    c.hline(14, 20, 23, ink_dk)
    c.set(17, 23, cr_bg)

    # --- 4. RIGHT PANEL (x=25..41, y=9..25): Bathing Etiquette Pictograms (入浴心得 2x2 Grid) ---
    wh_bg = P["white"][6]
    wh_bd = P["coolwhite"][3]
    c.fill_rect(25, 9, 41, 25, wh_bg)
    c.hline(25, 41, 9, P["white"][4])

    # 2x2 Pictogram Cards:
    # Card 1 (Top-Left, x=26..32, y=10..16): Blue Kakeyu / Rinse Body First Icon
    c.fill_rect(26, 10, 32, 16, P["glass"][6])
    c.stroke_rect(26, 10, 32, 16, wh_bd)
    c.hline(28, 30, 11, P["blue"][2])   # shower/ladle head
    c.set(28, 13, P["blue"][4])         # water drops
    c.set(30, 13, P["blue"][3])
    c.set(27, 14, P["blue"][4])
    c.set(29, 15, P["blue"][3])
    c.set(31, 14, P["blue"][4])

    # Card 2 (Top-Right, x=34..40, y=10..16): No Towel / No Diving Red Prohibition Circle Icon
    c.fill_rect(34, 10, 40, 16, P["cream"][6])
    c.stroke_rect(34, 10, 40, 16, wh_bd)
    # Red circle + diagonal slash over blue water wave
    c.hline(36, 38, 11, rd_st)
    c.hline(36, 38, 15, rd_st)
    c.vline(35, 12, 14, rd_st)
    c.vline(39, 12, 14, rd_st)
    c.hline(36, 38, 14, P["teal"][4])
    c.set(36, 12, rd_st)
    c.set(37, 13, rd_st)
    c.set(38, 14, rd_st)

    # Card 3 (Bottom-Left, x=26..32, y=18..24): Wash & Keep Clean Green Check/Soap Icon
    c.fill_rect(26, 18, 32, 24, P["midori"][7])
    c.stroke_rect(26, 18, 32, 24, wh_bd)
    c.fill_rect(28, 21, 30, 22, P["green"][3])  # green soap/pail emblem
    c.set(28, 19, P["white"][6])                # clean bubble dots
    c.set(30, 20, P["green"][4])
    c.set(27, 22, P["green"][2])

    # Card 4 (Bottom-Right, x=34..40, y=18..24): Warm '♨' Calm Soaking Pictogram
    c.fill_rect(34, 18, 40, 24, P["cream"][6])
    c.stroke_rect(34, 18, 40, 24, wh_bd)
    c.vline(36, 19, 20, P["orange"][4])
    c.vline(37, 19, 20, rd_st)
    c.vline(38, 19, 20, P["orange"][4])
    c.hline(35, 39, 22, rd_st)
    c.hline(36, 38, 23, rd_st)

    c.save("jp-j06-onsen-rule-board")


# ==============================================================================
# 8. jp-j06-bath-salt-shelf (48x32, 3x2, Class A)
# Warm wooden onsen shop shelf neatly displaying colorful paper packets of
# mineral bath salts, cedar soaps, and bath sponges
# ==============================================================================
def gen_bath_salt_shelf() -> None:
    c = Canvas(48, 32)
    sh = P["asphalt"][1]

    # Grounding shadow beneath shop display cabinet (x=4..45, y=29..31)
    c.fill_rect(5, 30, 45, 31, sh)
    c.vline(45, 10, 30, sh)
    c.vline(44, 6, 30, sh)

    wd_out = P["wood"][1]
    wd_dk = P["wood"][2]
    wd_md = P["wood"][4]
    cd_dk = P["cedar"][2]
    cd_md = P["cedar"][4]
    cd_lt = P["cedar"][5]
    cd_hi = P["cedar"][6]
    cr_hi = P["cream"][5]

    # --- 1. Class A Wooden Display Shelf Cabinet (x=4..43, y=3..29) ---
    # Strictly vertical parallel left/right sides (zero trapezoid, zero side face!)
    c.fill_rect(4, 3, 43, 29, wd_out)

    # Deep 6px Flat Rectangular 3/4 Top Plane (y=3..8, x=4..43 -> interior y=4..8)
    c.fill_rect(5, 4, 42, 7, cd_lt)
    c.hline(5, 42, 4, cd_hi)      # back-top rim gleam
    c.hline(5, 42, 6, cd_md)      # horizontal hinoki plank seam across top surface
    for gx in (13, 25, 36):
        c.set(gx, 5, cd_md)
        c.set(gx + 3, 7, cd_hi)
    # 1px Crisp Front Bevel Highlight Edge (y=8) + 1px Overhang Eave Shadow (y=9)
    c.hline(5, 42, 8, cr_hi)
    c.hline(5, 42, 9, wd_dk)

    # Outer Side Stiles (x=5..6 and x=41..42, y=10..28) & Bottom Kickboard Plinth (y=27..28)
    c.fill_rect(5, 10, 6, 28, cd_md)
    c.vline(5, 10, 28, cd_lt)
    c.fill_rect(41, 10, 42, 28, cd_dk)
    c.vline(41, 10, 28, cd_md)

    # Recessed Dark-Wood Display Cubbies (x=7..40, y=10..26)
    c.fill_rect(7, 10, 40, 26, P["darkwood"][1])
    # Subtle vertical wood backing planks inside display bay
    for bx in range(11, 40, 5):
        c.vline(bx, 10, 26, P["darkwood"][2])

    # Middle Horizontal Shelf Plank (y=18..19: 1px bright front edge + 1px dark thickness)
    c.hline(7, 40, 18, cd_hi)
    c.hline(7, 40, 19, wd_md)

    # Bottom Shelf Ledge & Cabinet Base Plinth (y=27..29)
    c.hline(5, 42, 27, cd_hi)
    c.hline(5, 42, 28, wd_md)
    # Sturdy corner block feet at y=29..30
    c.fill_rect(5, 29, 8, 30, wd_out)
    c.hline(6, 7, 29, cd_md)
    c.fill_rect(39, 29, 42, 30, wd_out)
    c.hline(40, 41, 29, cd_dk)

    # --- 2. UPPER SHELF (y=11..17): Colorful Paper Packets of Yunohana Mineral Bath Salts ---
    # Four retail cedar display caddy trays holding upright colorful paper packets!
    packets = [
        # (x0, main_light, main_mid, main_dark, accent)
        (8,  P["yellow"][5], P["yellow"][4], P["orange"][3], P["red"][3]),   # Sulfur Yunohana Yellow
        (16, P["teal"][5],   P["teal"][4],   P["teal"][2],   P["white"][6]), # Kusatsu Emerald Herb
        (25, P["pink"][5],   P["pink"][4],   P["pink"][2],   P["red"][3]),   # Sakura Milky Spring
        (33, P["blue"][5],   P["blue"][4],   P["blue"][2],   P["white"][6]), # Beppu Mineral Blue
    ]
    for px0, c_lt, c_md, c_dk, c_acc in packets:
        # Back row packet peeking 1px higher (y=11..16)
        c.fill_rect(px0 + 1, 11, px0 + 6, 16, c_dk)
        # Two crisp front upright paper sachets side-by-side (px0..px0+2 and px0+4..px0+6, y=12..17)
        for sx in (px0, px0 + 4):
            c.fill_rect(sx, 12, sx + 2, 16, c_md)
            c.hline(sx, sx + 2, 12, c_lt)           # crimped paper sachet top seal
            c.set(sx + 1, 14, P["white"][6])        # tiny white washi label
            c.set(sx + 1, 15, c_acc)                # mineral seal dot
        # Small low cedar display tray lip across bottom (y=17)
        c.hline(px0, px0 + 6, 17, cd_md)
        c.set(px0, 17, cd_lt)

    # Tiny center vertical divider stile between packet bays (x=23..24)
    c.vline(23, 10, 17, wd_dk)
    c.vline(24, 10, 17, cd_md)

    # --- 3. LOWER SHELF (y=20..26): Artisanal Cedar Soaps, Bath Sponges & Mineral Jars ---
    # Left (x=8..18): Stacked Hinoki & Charcoal Cedar Soaps wrapped in white paper belly-bands
    # Stack 1 (golden hinoki soap bars, x=8..12, y=22..26)
    c.fill_rect(8, 24, 12, 26, cd_md)
    c.hline(8, 12, 24, cd_hi)
    c.vline(10, 24, 26, P["white"][6])  # paper belly-band
    c.fill_rect(9, 21, 12, 23, cr_hi)   # top stacked cream cedar soap
    c.vline(10, 21, 23, P["red"][3])
    # Stack 2 (herb green & cedar soap blocks, x=14..18, y=22..26)
    c.fill_rect(14, 24, 18, 26, P["midori"][5])
    c.hline(14, 18, 24, P["midori"][6])
    c.vline(16, 24, 26, P["white"][6])
    c.fill_rect(14, 22, 17, 23, cd_lt)
    c.vline(15, 22, 23, P["white"][6])

    # Center (x=20..30): Natural Honeycomb Sea Sponges & Pale Pumice Stones
    # Plump golden sea sponge #1 (x=20..25, y=22..26)
    c.fill_rect(21, 22, 24, 26, P["straw"][4])
    c.fill_rect(20, 23, 25, 25, P["straw"][4])
    c.set(21, 22, P["straw"][5])
    c.set(22, 23, P["straw"][5])
    c.set(22, 24, P["straw"][2])  # natural sponge pore dots
    c.set(24, 23, P["straw"][2])
    c.set(21, 25, P["straw"][2])
    # Sea sponge #2 / volcanic pumice stone (x=26..30, y=23..26)
    c.fill_rect(26, 23, 30, 26, P["stone"][5])
    c.hline(27, 29, 23, P["stone"][6])
    c.set(27, 25, P["stone"][3])
    c.set(29, 24, P["stone"][3])

    # Right (x=32..39): Two Cork-Stoppered Glass Apothecary Jars of Bath Salts
    for jx, salt_c, salt_hi in ((32, P["orange"][4], P["yellow"][5]), (36, P["teal"][4], P["glass"][6])):
        c.hline(jx + 1, jx + 2, 20, cd_md)          # cork stopper
        c.fill_rect(jx, 21, jx + 3, 26, P["glass"][4])
        c.fill_rect(jx + 1, 22, jx + 2, 25, salt_c)  # colorful bath crystals visible inside glass
        c.set(jx, 22, P["white"][6])                 # glass reflection highlight
        c.set(jx + 1, 23, salt_hi)

    c.save("jp-j06-bath-salt-shelf")


# ==============================================================================
# 9. jp-j06-sento-chimney-base (48x48, 3x3, Class A)
# Nostalgic backstage Japanese bathhouse brick furnace base stacked high with
# split firewood logs for heating bath water
# ==============================================================================
def gen_sento_chimney_base() -> None:
    c = Canvas(48, 48)
    sh = P["asphalt"][1]

    # Grounding shadow beneath brick boiler furnace & high firewood rack (x=4..46, y=42..46)
    c.fill_rect(4, 44, 46, 46, sh)
    c.fill_rect(45, 22, 46, 45, sh)

    br_out = P["brick"][0]     # #2e1830 deep soot-plum brick outline (zero #000000)
    br_mrt = P["brick"][1]     # #4a2236 dark mortar / soot joint
    br_dk = P["brick"][2]      # #6b2c2b deep weathered brick
    br_md = P["brick"][3]      # #893437 classic sento red brick
    br_lt = P["brick"][4]      # #a8503e sunlit terracotta brick
    br_hi = P["brick"][5]      # #c47452 bright brick edge
    br_top = P["brick"][6]     # #dc9c74 top brick highlight

    st_out = P["stone"][0]
    st_dk = P["stone"][2]
    st_md = P["stone"][3]
    st_lt = P["stone"][5]
    st_hi = P["stone"][6]

    # --- 1. Upper Brick Chimney Shaft Pedestal (x=7..25, y=3..16) — Class A 6px Top Cap ---
    c.fill_rect(7, 3, 25, 16, br_out)
    # 6px Flat 3/4 Stone/Concrete Coping Top Plane of Chimney Base (y=3..8, interior x=8..24, y=4..8)
    c.fill_rect(8, 4, 24, 8, st_lt)
    c.hline(8, 24, 4, st_hi)
    c.hline(8, 24, 8, st_hi)       # 1px crisp front coping highlight edge (y=8)
    c.hline(8, 24, 9, st_dk)       # 1px coping overhang shadow (y=9)
    # Dark square cast-iron flue opening / damper collar on top plane (x=12..20, y=5..7)
    c.fill_rect(12, 5, 20, 7, P["steel"][1])
    c.fill_rect(13, 5, 19, 6, P["kuro"][0])
    c.hline(12, 20, 7, P["steel"][4])

    # Brick shaft front courses (x=8..24, y=10..15)
    for y in range(10, 16):
        if y % 3 == 0:
            c.hline(8, 24, y, br_mrt)
        else:
            row_idx = y // 3
            for x in range(8, 25):
                if (x + row_idx * 2) % 5 == 0:
                    c.set(x, y, br_mrt)
                else:
                    tone = br_lt if x < 14 else (br_md if x < 21 else br_dk)
                    c.set(x, y, tone)

    # --- 2. Main Lower Brick Furnace Chamber (x=3..29, y=15..43) — Class A 6px Top Ledge ---
    c.fill_rect(3, 15, 29, 43, br_out)
    # 6px Deep 3/4 Brick/Stone Top Shoulder Plane (y=15..20) wrapping around upper shaft!
    c.fill_rect(4, 16, 28, 20, br_hi)
    c.hline(4, 7, 16, br_top)
    c.hline(25, 28, 16, br_lt)
    # Keep upper chimney shaft seated cleanly onto the furnace top plane (x=7..25, y=15..17)
    c.hline(7, 25, 17, br_out)
    for bx in range(6, 28, 4):
        c.vline(bx, 18, 19, br_lt)
    # Crisp 1px front shoulder edge highlight (y=20) + 1px overhang shadow (y=21)
    c.hline(4, 28, 20, br_top)
    c.hline(4, 28, 21, br_mrt)

    # Running-bond weathered red brick facade (x=4..28, y=22..40)
    for y in range(22, 41):
        if (y - 22) % 3 == 2:
            c.hline(4, 28, y, br_mrt)
        else:
            course = (y - 22) // 3
            offset = 2 if (course % 2 == 1) else 0
            for x in range(4, 29):
                if (x + offset) % 5 == 0:
                    c.set(x, y, br_mrt)
                else:
                    # Soot darkening around central firebox, sunlit brick on upper-left
                    if 8 <= x <= 21 and y >= 24:
                        tone = br_dk
                    elif x < 11:
                        tone = br_lt if (x + course) % 3 != 0 else br_hi
                    elif x < 23:
                        tone = br_md
                    else:
                        tone = br_dk
                    c.set(x, y, tone)

    # Heavy Cast-Iron Boiler Firebox Arch & Door (釜口, x=8..21, y=26..39)
    ir_out = P["kuro"][0]
    ir_dk = P["kuro"][2]
    ir_md = P["steel"][2]
    ir_lt = P["steel"][4]
    ir_hi = P["steel"][5]

    # Brick arch header above iron door (y=25..26)
    c.hline(9, 20, 25, br_mrt)
    for ax in range(9, 21, 2):
        c.set(ax, 25, br_lt)

    # Cast-iron doorframe & heavy riveted boiler door (x=8..21, y=26..39)
    c.fill_rect(8, 26, 21, 39, ir_out)
    c.stroke_rect(9, 27, 20, 38, ir_md)
    c.fill_rect(10, 28, 19, 37, ir_dk)
    # Iron corner rivets & door latch bar
    for rx, ry in ((9, 27), (20, 27), (9, 38), (20, 38)):
        c.set(rx, ry, ir_lt)
    c.hline(17, 20, 32, ir_hi)  # heavy iron latch handle

    # Glowing Amber Firewood Embers Visible Through Draft Grate Slits! (x=11..17, y=33..36)
    for gx in (11, 13, 15, 17):
        c.set(gx, 34, P["orange"][4])
        c.set(gx, 35, P["yellow"][5] if gx in (13, 15) else P["orange"][3])
        c.set(gx, 36, P["red"][3])
    # Upper peep-hole ember dot
    c.set(14, 30, P["orange"][4])
    c.set(15, 30, P["yellow"][4])

    # Boiler Pressure Gauge & Insulated Hot-Water Riser Pipe on Right of Furnace (x=23..27, y=11..38)
    c.fill_rect(24, 12, 26, 38, P["steel"][1])
    c.vline(25, 12, 38, ir_lt)
    c.hline(24, 26, 24, ir_hi)  # pipe collar
    # Round white pressure dial gauge (x=23..26, y=26..29)
    c.fill_rect(23, 26, 26, 29, ir_out)
    c.fill_rect(24, 27, 25, 28, P["white"][6])
    c.set(25, 27, P["red"][3])  # red pressure needle

    # Stone Hearth Apron Slab at Base of Furnace (x=3..29, y=40..44)
    c.fill_rect(3, 40, 29, 44, st_out)
    c.hline(4, 28, 41, st_lt)   # 2px 3/4 stone hearth top
    c.hline(4, 28, 42, st_hi)   # front edge
    c.hline(4, 28, 43, st_md)   # 1px vertical stone curb
    # Warm fire glow reflection on hearth stone in front of firebox
    c.hline(11, 18, 41, P["orange"][5])

    # --- 3. Stacked High Split Firewood Logs Beside Furnace (薪棚, x=29..45, y=18..44) ---
    dw_out = P["darkwood"][0]
    dw_dk = P["darkwood"][2]
    dw_md = P["darkwood"][4]
    wd_bk = P["wood"][2]
    wd_md = P["wood"][4]
    cd_md = P["cedar"][4]
    cd_lt = P["cedar"][5]
    cd_hi = P["cedar"][6]
    cr_lt = P["cream"][5]

    # Simple open iron/timber firewood rack posts & base pallet (NO building roof!)
    c.fill_rect(29, 41, 45, 44, dw_out)
    c.hline(30, 44, 42, dw_md)
    c.hline(30, 44, 43, dw_dk)

    # Back rack posts (y=17..23) & front retaining posts (x=29..30 and x=44..45, y=21..43)
    c.fill_rect(30, 17, 31, 22, dw_dk)
    c.fill_rect(43, 17, 44, 22, dw_dk)

    # 3/4 Receding Bark Tops of the Topmost Layer of Firewood Logs (x=30..44, y=18..23 -> 6px 3/4 depth!)
    c.fill_rect(30, 18, 44, 23, dw_out)
    log_x_spans = [(31, 33), (34, 36), (37, 40), (41, 43)]
    for lx1, lx2 in log_x_spans:
        for ly in range(19, 24):
            c.set(lx1, ly, wd_md)
            for mx in range(lx1 + 1, lx2 + 1):
                c.set(mx, ly, wd_bk if mx == lx2 else P["wood"][3])
        c.hline(lx1, lx2, 18, dw_out)

    # Densely Stacked Split Firewood Cut-End Faces (5 staggered rows, x=30..44, y=23..41)
    c.fill_rect(30, 23, 44, 41, dw_out)
    rows_y = [24, 28, 32, 36, 39]
    for r_idx, ry in enumerate(rows_y):
        rh = 2 if ry == 39 else 3
        x_cursor = 31 if (r_idx % 2 == 0) else 30
        l_num = 0
        while x_cursor <= 42:
            lw = 3 if (l_num + r_idx) % 2 == 0 else 2
            lx2 = min(43, x_cursor + lw)
            if lx2 - x_cursor >= 1:
                # Split heartwood cut face
                face_hi = cr_lt if (l_num + r_idx) % 3 == 0 else cd_hi
                face_md = cd_lt if (l_num % 2 == 0) else cd_md
                c.fill_rect(x_cursor, ry, lx2, min(40, ry + rh - 1), face_md)
                c.set(x_cursor, ry, face_hi)
                if x_cursor + 1 <= lx2:
                    c.set(x_cursor + 1, ry, face_hi)
                # Pith / split crack dot inside larger logs
                if lx2 - x_cursor >= 2 and ry + 1 <= 40:
                    c.set(x_cursor + 1, ry + 1, wd_md)
            x_cursor = lx2 + 2  # 1px dark bark gap between logs
            l_num += 1

    # Front rack side posts framing the tall woodpile (x=29..30 and x=44..45, y=21..43)
    for px in (29, 44):
        c.fill_rect(px, 21, px + 1, 42, dw_out)
        c.vline(px + 1 if px == 29 else px, 22, 41, dw_md)
        c.set(px, 21, wd_md)

    # Iron stoker / ash shovel leaning against brick furnace corner (x=27..29, y=31..44)
    c.vline(28, 31, 41, ir_lt)
    c.fill_rect(27, 41, 29, 44, ir_md)
    c.set(27, 42, ir_hi)

    c.save("jp-j06-sento-chimney-base")


# ==============================================================================
# 10. jp-j06-onsen-pipe-steam (64x16, 4x1, Class C)
# Authentic mountain hot-spring town insulated mineral-water conduit pipes
# encrusted with pale sulfur deposits and wisps of escaping steam
# ==============================================================================
def gen_onsen_pipe_steam() -> None:
    c = Canvas(64, 16)
    sh = P["asphalt"][1]

    # Grounding shadow along trestle cradle blocks & conduit span (x=2..62, y=14..15)
    c.hline(3, 61, 15, sh)
    for sx in (6, 22, 38, 54):
        c.fill_rect(sx, 13, sx + 6, 15, sh)

    kr_out = P["kuro"][0]
    kr_dk = P["kuro"][2]
    st_dk = P["steel"][1]
    st_sh = P["steel"][2]
    st_md = P["steel"][3]
    st_lt = P["steel"][4]
    st_br = P["steel"][5]
    st_hi = P["steel"][6]

    # --- 1. Four Weathered Stone/Timber Cradle Trestle Supports (x=5..9, 21..25, 37..41, 53..57) ---
    for tx in (5, 21, 37, 53):
        c.fill_rect(tx, 10, tx + 4, 14, P["stone"][0])
        c.fill_rect(tx + 1, 11, tx + 3, 13, P["stone"][3])
        c.set(tx + 1, 11, P["stone"][5])

    # --- 2. Secondary Rear/Upper Hot-Water Return Pipe (y=3..6, x=1..62) for 3/4 Depth ---
    c.hline(1, 62, 3, kr_out)
    c.hline(1, 62, 4, P["kawara"][5])  # upper highlight of back pipe
    c.hline(1, 62, 5, P["kawara"][3])  # mid body of back pipe
    c.hline(1, 62, 6, kr_out)

    # --- 3. Main Insulated Mineral-Water Conduit Pipe (引湯管, y=6..12, x=1..62) ---
    c.hline(1, 62, 6, kr_out)
    c.hline(1, 62, 7, st_hi)   # sunlit cylindrical top highlight
    c.hline(1, 62, 8, st_br)   # upper cylinder face
    c.hline(1, 62, 9, st_lt)   # mid cylinder face
    c.hline(1, 62, 10, st_md)  # lower-mid shade
    c.hline(1, 62, 11, st_dk)  # cylinder core underside shadow
    c.hline(1, 62, 12, kr_out)

    # Insulated lagging wrap bands every 6px along the conduit pipe
    for bx in range(4, 60, 6):
        c.set(bx, 7, st_lt)
        c.set(bx, 8, st_md)
        c.set(bx, 9, st_sh)
        c.set(bx, 10, st_dk)

    # End Coupling Collars at Left (x=1..3) and Right (x=60..62)
    for ex in (1, 60):
        c.fill_rect(ex, 5, ex + 2, 13, kr_out)
        c.vline(ex + 1, 6, 12, st_lt)
        c.set(ex + 1, 7, st_hi)
        c.set(ex + 1, 11, st_dk)

    # Heavy Bolted Pipe Flanges at x=15..17, x=31..33, x=47..49
    for fx in (15, 31, 47):
        c.fill_rect(fx, 5, fx + 2, 13, kr_out)
        c.vline(fx + 1, 6, 12, st_br)
        c.set(fx + 1, 6, st_hi)
        c.set(fx, 7, st_lt)
        c.set(fx + 2, 7, st_md)
        c.set(fx + 1, 11, st_dk)

    # Iconic Red Cast-Iron Pressure Valve Handwheel at Center Flange (x=30..34, y=1..5)
    c.vline(32, 3, 5, st_lt)               # brass/steel valve stem
    c.hline(30, 34, 1, P["red"][2])        # red valve wheel rim
    c.hline(30, 34, 2, P["red"][3])
    c.set(30, 1, P["red"][4])              # sunlit left rim gleam
    c.set(32, 1, P["yellow"][4])           # brass center nut

    # --- 4. Pale Sulfur & Yunohana Mineral Encrustations (硫黄・湯の花析出) ---
    sf_hi = P["yellow"][5]     # #f8eca0 bright pale sulfur crystal
    sf_yl = P["yellow"][4]     # #ecd060 rich sulfur yellow
    sf_cr = P["cream"][6]      # #faf3dc chalky yunohana white-cream
    sf_md = P["cream"][4]      # #e4d6a8 aged mineral crust
    sf_sh = P["straw"][3]      # #857644 shadowed sulfur underside

    # Joint 1 sulfur crust cluster (x=13..19, y=8..14)
    c.hline(14, 18, 9, sf_cr)
    c.hline(13, 19, 10, sf_hi)
    c.hline(14, 18, 11, sf_yl)
    c.hline(15, 17, 12, sf_md)
    c.set(16, 13, sf_yl)       # sulfur stalactite drip!
    c.set(16, 14, sf_sh)
    c.set(14, 12, sf_hi)

    # Joint 2 sulfur crust around center valve & cradle (x=29..36, y=9..14)
    c.hline(30, 34, 9, sf_hi)
    c.hline(29, 35, 10, sf_yl)
    c.hline(30, 35, 11, sf_md)
    c.hline(31, 34, 12, sf_cr)
    c.set(32, 13, sf_hi)
    c.set(33, 13, sf_yl)
    c.set(33, 14, sf_sh)

    # Joint 3 heavy sulfur mineral crust (x=45..52, y=8..14)
    c.hline(46, 50, 8, sf_cr)
    c.hline(45, 51, 9, sf_hi)
    c.hline(46, 52, 10, sf_yl)
    c.hline(46, 50, 11, sf_md)
    c.set(48, 12, sf_hi)
    c.set(49, 12, sf_yl)
    c.set(48, 13, sf_md)
    c.set(54, 11, sf_hi)       # sulfur dust on adjacent stone support
    c.set(55, 12, sf_yl)

    # --- 5. Wisps of Escaping White Hot-Spring Steam (binary alpha, y=0..6) ---
    wh_hi = P["white"][6]
    wh_lt = P["white"][5]
    cw_lt = P["coolwhite"][4]
    cw_md = P["coolwhite"][3]

    # Organic S-curve Steam plume 1 escaping from Joint 1 (x=15..20, y=0..5)
    c.set(16, 5, wh_hi)
    c.set(16, 4, wh_hi)
    c.set(17, 4, wh_lt)
    c.set(15, 3, cw_lt)
    c.set(16, 3, wh_lt)
    c.set(17, 2, wh_hi)
    c.set(18, 2, cw_lt)
    c.set(18, 1, wh_lt)
    c.set(17, 0, cw_lt)
    c.set(19, 0, cw_md)

    # Steam plume 2 puffing near center red valve (x=34..37, y=0..4)
    c.set(34, 4, wh_lt)
    c.set(35, 3, wh_hi)
    c.set(34, 2, cw_lt)
    c.set(35, 1, wh_lt)
    c.set(36, 0, cw_md)

    # Organic billowing Steam plume 3 from Joint 3 vent (x=47..53, y=0..5)
    c.set(48, 5, wh_hi)
    c.set(49, 5, wh_lt)
    c.set(48, 4, wh_hi)
    c.set(47, 3, cw_lt)
    c.set(48, 3, wh_lt)
    c.set(49, 2, wh_hi)
    c.set(50, 2, wh_lt)
    c.set(51, 2, cw_lt)
    c.set(50, 1, wh_hi)
    c.set(51, 1, cw_lt)
    c.set(49, 0, cw_lt)
    c.set(52, 0, cw_md)

    c.save("jp-j06-onsen-pipe-steam")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j06-kerorin-stack", 2, 2, "C"),
    ("jp-j06-hinoki-bucket-set", 2, 2, "C"),
    ("jp-j06-towel-rack-dry", 2, 2, "C"),
    ("jp-j06-onsen-sake-float", 2, 1, "C"),
    ("jp-j06-shampoo-basket-on", 2, 1, "C"),
    ("jp-j06-yumomi-boards", 3, 2, "C"),
    ("jp-j06-onsen-rule-board", 3, 2, "B"),
    ("jp-j06-bath-salt-shelf", 3, 2, "A"),
    ("jp-j06-sento-chimney-base", 3, 3, "A"),
    ("jp-j06-onsen-pipe-steam", 4, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 316
    cell_h = 330
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J06 Onsen, Ryokan & Sento - Batch j06_b07 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_kerorin_stack()
    gen_hinoki_bucket_set()
    gen_towel_rack_dry()
    gen_onsen_sake_float()
    gen_shampoo_basket_on()
    gen_yumomi_boards()
    gen_onsen_rule_board()
    gen_bath_salt_shelf()
    gen_sento_chimney_base()
    gen_onsen_pipe_steam()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
