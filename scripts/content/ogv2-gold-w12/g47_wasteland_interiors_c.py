#!/usr/bin/env python3
"""Gold Standard object-gen-v2 generator G47: Wasteland-Ruins Bunker & Vault Interiors C.

Authors 4 bespoke 3/4 top-down pixel-art sprites locked strictly to palettes/wasteland-ruins.json:
  1. wl-w12-in-water-filter-rig.png    (3x3 = 48x48 px — 실내 정수 설비)
  2. wl-w12-in-medbay-cot.png          (3x2 = 48x32 px — 의무실 야전 들것 침대)
  3. wl-w12-in-ammo-crate-stack.png    (3x2 = 48x32 px — 탄약 상자·보급품 더미)
  4. wl-w12-in-vault-overseer-desk.png (4x2 = 64x32 px — 볼트 관리자 데스크)

Crafted under strict Carbon Medium Gold Standard rules:
  - 100% locked palette (wasteland-ruins.json, pv=0), strict binary alpha (0 or 255, av=0)
  - Zero #000000 pure black (--no-pure-black)
  - Material-colored [0] soft contours (steel[0], glass[0], moss[0], blue[0], brass[0], cedar[0], red[0])
  - Unmistakable 32-42% visible horizontal 3/4 top surfaces across every frame, mattress, crate, and console
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g47"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

# Semantic ramp aliases mapped strictly onto wasteland-ruins.json ramps
RAMP_ALIASES: dict[str, str] = {
    "brass": "yellow",
    "copper": "orange",
    "bronze": "floorwood",
    "slate": "kawara",
    "tan": "straw",
    "leather": "cha",
}


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Typed ramp accessor backed strictly by palettes/wasteland-ruins.json."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {
            name: [hex_to_rgba(col) for col in cols]
            for name, cols in raw["ramps"].items()
        }
        for alias, target in RAMP_ALIASES.items():
            self.ramps[alias] = self.ramps[target]
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (col[0], col[1], col[2])
            for cols in self.ramps.values()
            for col in cols
        }

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class PixelCanvas:
    """Binary-alpha pixel-art canvas with 3/4 shading & material contour helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px = self.img.load()

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def set_px(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get_px(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def is_empty(self, x: int, y: int) -> bool:
        return self.get_px(x, y)[3] == 0

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        self.set_px(x, y, self.pal.c(ramp, idx))

    def p_if_empty(self, x: int, y: int, ramp: str, idx: int) -> None:
        if self.in_bounds(x, y) and self.px[x, y][3] == 0:
            self.px[x, y] = self.pal.c(ramp, idx)

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        col = self.pal.c(ramp, idx)
        for x in range(x0, x1 + 1):
            self.set_px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.pal.c(ramp, idx)
        for y in range(y0, y1 + 1):
            self.set_px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        """Bresenham integer pixel line without anti-aliasing."""
        col = self.pal.c(ramp, idx)
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set_px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect_fill(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.pal.c(ramp, idx)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set_px(x, y, col)

    def rect_outline(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        self.hline(x0, x1, y0, ramp, idx)
        self.hline(x0, x1, y1, ramp, idx)
        self.vline(x0, y0, y1, ramp, idx)
        self.vline(x1, y0, y1, ramp, idx)

    def ellipse_shadow(self, cx: float, cy: float, rx: float, ry: float, ramp: str = "asphalt") -> None:
        """Grounded binary-alpha contact shadow on empty background pixels."""
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d2 = nx * nx + ny * ny
                if d2 <= 0.62:
                    self.p_if_empty(x, y, ramp, 0)
                elif d2 <= 1.0:
                    self.p_if_empty(x, y, ramp, 1)

    def cylinder_v(
        self,
        x0: int,
        x1: int,
        y0: int,
        y1: int,
        ramp: str,
        shades: list[int],
        contour_ramp: str | None = None,
    ) -> None:
        """Vertical cylinder body with top-left specular highlight & soft [0] side contours."""
        c_ramp = contour_ramp or ramp
        width = x1 - x0 + 1
        for y in range(y0, y1 + 1):
            self.p(x0, y, c_ramp, 0)
            self.p(x1, y, c_ramp, 0)
            inner_w = max(1, width - 2)
            for i in range(inner_w):
                s_idx = min(len(shades) - 1, int(i * len(shades) / inner_w))
                self.p(x0 + 1 + i, y, ramp, shades[s_idx])

    def verify_strict(self, name: str) -> dict[str, int]:
        pv = 0
        av = 0
        pure_black = 0
        opaque = 0
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                if a not in (0, 255):
                    av += 1
                if a == 255:
                    opaque += 1
                    if (r, g, b) == (0, 0, 0):
                        pure_black += 1
                    if (r, g, b) not in self.pal.allowed_rgb:
                        pv += 1
        if pv != 0 or av != 0 or pure_black != 0:
            raise ValueError(
                f"{name} failed strict check: pv={pv}, av={av}, pure_black={pure_black}"
            )
        return {"opaque": opaque, "pv": pv, "av": av, "pure_black": pure_black}


# ==============================================================================
# SPRITE 1: wl-w12-in-water-filter-rig.png (3x3 tiles = 48x48 px — 실내 정수 설비)
# ==============================================================================
def build_water_filter_rig(pal: PaletteBank) -> PixelCanvas:
    """Compact bunker RO water-purification skid (48x48 px):
    - Heavy 3/4 grated steel skid platform (y=33..45) with caution chevrons & rubber feet
    - 3/4 tubular steel & brass upper manifold rack (y=5..13) showing clear horizontal deck
    - 3 vertical glass/acrylic filtration columns:
        1) Raw wasteland water (moss/tan sediment + red cast-iron shutoff wheel valve)
        2) Multi-media sand & activated charcoal bed (cream/kuro/slate granules + pre-filter water)
        3) Pure RO drinking water (sparkling cyan/blue/teal/glass + oxygen glints)
    - Overhead 3/4 copper crossover pipes, dual white-face dial pressure gauges,
      brass dispensing gooseneck tap, and translucent 5-gal pure water carboy on right!
    """
    cv = PixelCanvas(48, 48, pal)

    # 1. Grounded contact shadow beneath the skid & feet
    cv.ellipse_shadow(24.0, 45.2, 22.0, 2.3, "asphalt")
    for x in range(4, 44):
        cv.p_if_empty(x, 46, "asphalt", 0)

    # 2. Heavy-Duty 3/4 Steel Skid Platform & Drainage Grate Deck (y=33..45, x=2..45)
    # Rear & side stepped 3/4 deck border (depth from y=33 at rear to y=40 at front lip)
    cv.hline(5, 42, 33, "steel", 0)
    for dy, (lx, rx) in enumerate([(4, 43), (4, 43), (3, 44), (3, 44), (2, 45), (2, 45), (2, 45)]):
        y = 34 + dy
        cv.p(lx, y, "steel", 0)
        cv.p(rx, y, "steel", 0)
        # Sunlit top-left steel deck rim + inner perforated grate floor
        for x in range(lx + 1, rx):
            if dy == 0:
                cv.p(x, y, "steel", 5 if x < 26 else 4)
            elif dy == 6:
                # Front bullnose lip of horizontal top skid plane
                cv.p(x, y, "steel", 6 if x < 22 else (5 if x < 36 else 4))
            else:
                # Recessed industrial diamond-grate deck
                if x in (lx + 1, rx - 1):
                    cv.p(x, y, "steel", 4 if x < 24 else 3)
                else:
                    is_slot = ((x + dy * 2) % 4 in (0, 1)) and (dy in (2, 4))
                    if is_slot:
                        cv.p(x, y, "kuro", 1)
                    else:
                        shade = 4 if (x + dy) % 3 == 0 else 3
                        if x < 18 and dy <= 2:
                            shade = 5
                        cv.p(x, y, "steel", shade)

    # Front vertical skid channel-iron apron (y=41..44, x=2..45)
    for y in range(41, 45):
        cv.p(2, y, "steel", 0)
        cv.p(45, y, "steel", 0)
        for x in range(3, 45):
            if y == 41:
                cv.p(x, y, "steel", 3 if x < 28 else 2)
            elif y == 44:
                cv.p(x, y, "steel", 0)
            else:
                cv.p(x, y, "steel", 2 if x < 26 else 1)

    # Yellow/black bunker safety chevrons on left (x=4..12) and right (x=35..43) front apron
    for x in range(4, 13):
        for y in (42, 43):
            stripe = ((x + (y - 42)) // 2) % 2 == 0
            cv.p(x, y, "brass" if stripe else "kuro", 4 if stripe else 1)
    for x in range(35, 44):
        for y in (42, 43):
            stripe = ((x + (y - 42)) // 2) % 2 == 0
            cv.p(x, y, "brass" if stripe else "kuro", 4 if stripe else 1)

    # Center skid serial badge & rivets
    for rx in (15, 20, 27, 32):
        cv.p(rx, 42, "steel", 5)
    cv.rect_fill(22, 42, 25, 43, "brass", 2)
    cv.hline(22, 25, 42, "brass", 4)

    # Heavy rubber vibration isolation feet (4 corners/mid)
    for fx in (4, 17, 30, 41):
        cv.rect_fill(fx, 45, fx + 2, 46, "kuro", 1)
        cv.p(fx, 45, "kuro", 3)
        cv.p(fx + 2, 46, "kuro", 0)

    # 3. Rear Structural Frame Stanchions (drawn before columns so columns sit cleanly inside)
    for sx in (5, 41):
        for y in range(6, 35):
            cv.p(sx, y, "steel", 0)
            cv.p(sx + 1, y, "steel", 3 if sx == 5 else 2)
    # Rear horizontal brace bars behind columns (y=19, y=28)
    for by in (19, 28):
        cv.hline(6, 41, by, "steel", 1)
        cv.hline(6, 41, by + 1, "steel", 0)

    # 4. 3/4 Upper Tubular Steel & Brass Manifold Rack Frame (y=5..12, x=3..43)
    # Unmistakable 8px-deep 3/4 horizontal top frame plane!
    cv.hline(5, 41, 5, "steel", 0)
    cv.hline(5, 41, 6, "steel", 4)
    # Open 3/4 top manifold bay interior (y=7..10) with cross-tie struts at x=16, x=28
    for y in range(7, 11):
        lx = 5 - (y - 6) // 2
        rx = 41 + (y - 6) // 2
        cv.p(lx, y, "steel", 0)
        cv.p(lx + 1, y, "steel", 5)
        cv.p(lx + 2, y, "steel", 2)
        cv.p(rx - 2, y, "steel", 4)
        cv.p(rx - 1, y, "steel", 2)
        cv.p(rx, y, "steel", 0)
        # Internal 3/4 divider crossbars between columns
        for mx in (16, 28):
            cv.p(mx, y, "steel", 3)
            cv.p(mx + 1, y, "steel", 1)

    # Front upper crossbeam of the 3/4 frame (y=11..12, x=3..43)
    cv.p(3, 11, "steel", 0)
    cv.p(43, 11, "steel", 0)
    cv.hline(4, 42, 11, "steel", 6)
    cv.p(3, 12, "steel", 0)
    cv.p(43, 12, "steel", 0)
    cv.hline(4, 42, 12, "steel", 3)
    # Brass corner gusset rivets on upper front rail
    for gx in (5, 16, 28, 41):
        cv.p(gx, 11, "brass", 4)
        cv.p(gx, 12, "brass", 2)

    # Left front vertical stanchion (x=3..4, y=13..39)
    for y in range(13, 40):
        cv.p(3, y, "steel", 0)
        cv.p(4, y, "steel", 4 if y < 28 else 3)

    # Raw wasteland intake pipe entering left side into Column 1 (x=0..6, y=16..20)
    cv.hline(1, 5, 16, "copper", 0)
    cv.hline(1, 5, 17, "copper", 4)
    cv.hline(1, 5, 18, "copper", 2)
    cv.hline(1, 5, 19, "copper", 0)
    # Wall flange at x=0..1
    cv.vline(0, 15, 20, "steel", 0)
    cv.vline(1, 15, 20, "steel", 4)

    # ==========================================================================
    # 5. THREE BESPOKE 3/4 VERTICAL FILTRATION COLUMNS (y=11..38)
    # ==========================================================================
    def draw_column_caps(x0: int, x1: int, cap_ramp: str) -> None:
        """Draws 3/4 elliptical top cap (y=11..15) and seated bottom flange (y=35..38)."""
        # 3/4 Top cylinder cap with visible oval top plane (y=11..13) + collar (y=14..15)
        cv.hline(x0 + 1, x1 - 1, 11, cap_ramp, 0)
        cv.p(x0, 12, cap_ramp, 0)
        cv.p(x1, 12, cap_ramp, 0)
        for x in range(x0 + 1, x1):
            cv.p(x, 12, cap_ramp, 5 if x < (x0 + x1) // 2 else 4)
        cv.p(x0, 13, cap_ramp, 0)
        cv.p(x1, 13, cap_ramp, 0)
        for x in range(x0 + 1, x1):
            cv.p(x, 13, cap_ramp, 4 if x < (x0 + x1) // 2 else 3)
        # Beveled lower rim of top cap
        cv.p(x0, 14, cap_ramp, 0)
        cv.p(x1, 14, cap_ramp, 0)
        for i, x in enumerate(range(x0 + 1, x1)):
            sh = [3, 5, 4, 3, 2, 2, 1, 1][min(7, i)]
            cv.p(x, 14, cap_ramp, sh)
        cv.hline(x0, x1, 15, cap_ramp, 0)

        # Bottom 3/4 collar flange seated onto skid grate (y=35..38)
        cv.hline(x0, x1, 35, cap_ramp, 0)
        cv.p(x0, 36, cap_ramp, 0)
        cv.p(x1, 36, cap_ramp, 0)
        for i, x in enumerate(range(x0 + 1, x1)):
            sh = [3, 5, 4, 3, 3, 2, 2, 1][min(7, i)]
            cv.p(x, 36, cap_ramp, sh)
        cv.p(x0, 37, cap_ramp, 0)
        cv.p(x1, 37, cap_ramp, 0)
        for x in range(x0 + 1, x1):
            cv.p(x, 37, cap_ramp, 2 if x < (x0 + x1) // 2 else 1)
        cv.hline(x0 + 1, x1 - 1, 38, cap_ramp, 0)

    # --- COLUMN 1 (Left, x=6..15): Murky Brownish-Green Raw Water & Sediment ---
    draw_column_caps(6, 15, "brass")
    for y in range(16, 35):
        cv.p(6, y, "moss", 0)
        cv.p(15, y, "moss", 0)
        for x in range(7, 15):
            dx = x - 7  # 0..7 across inner glass bore
            if y == 16:
                # Meniscus headspace under glass dome
                cv.p(x, y, "glass", 5 if dx in (1, 2) else 3)
            elif y <= 24:
                # Turbid murky olive-green raw water
                sh = [2, 4, 4, 3, 3, 2, 2, 1][dx]
                cv.p(x, y, "moss", sh)
            elif y <= 29:
                # Settling brownish-tan suspended silt transition
                use_tan = ((x + y) % 2 == 0) or (y >= 27)
                if use_tan:
                    sh = [2, 4, 3, 3, 2, 2, 1, 1][dx]
                    cv.p(x, y, "tan", sh)
                else:
                    sh = [1, 3, 3, 2, 2, 1, 1, 1][dx]
                    cv.p(x, y, "moss", sh)
            else:
                # Heavy brown-ochre raw sludge & rust sediment at bottom
                sh = [2, 4, 3, 3, 2, 2, 1, 1][dx]
                cv.p(x, y, "soil" if (x + y) % 3 == 0 else "tan", sh)

    # Suspended floc particles + crisp cylindrical glass specular bar at x=8
    for px_xy in [(10, 19), (12, 21), (11, 24), (13, 27)]:
        cv.p(px_xy[0], px_xy[1], "moss", 5)
    for y in range(17, 34):
        if y % 5 != 0:
            cv.p(8, y, "cream" if y > 26 else "moss", 5)
    cv.vline(8, 17, 21, "coolwhite", 4)

    # Red cast-iron shutoff wheel valve mounted on front of Column 1 (cx=11, cy=28)
    wheel_pts_outer = [
        (10, 25), (11, 25), (12, 25),
        (9, 26), (13, 26),
        (8, 27), (8, 28), (8, 29),
        (14, 27), (14, 28), (14, 29),
        (9, 30), (13, 30),
        (10, 31), (11, 31), (12, 31),
    ]
    # Soft red[0] valve shadow/contour halo
    for wx, wy in wheel_pts_outer:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (wx + ox - 11) ** 2 + (wy + oy - 28) ** 2 <= 15:
                cv.p(wx + ox, wy + oy, "red", 0)
    # Bright spoked red wheel rim + spokes + center brass stem nut
    for wx, wy in wheel_pts_outer:
        shade = 5 if (wx <= 11 and wy <= 28) else (4 if wy <= 29 else 3)
        cv.p(wx, wy, "red", shade)
    for sx, sy in [(11, 26), (11, 30), (9, 28), (10, 28), (12, 28), (13, 28), (10, 27), (12, 29)]:
        cv.p(sx, sy, "red", 3)
    cv.p(11, 28, "steel", 6)
    cv.p(11, 27, "red", 5)

    # --- COLUMN 2 (Center, x=18..27): Stratified Quartz Sand & Charcoal Bed ---
    draw_column_caps(18, 27, "steel")
    # Accent brass band on center cap
    cv.hline(19, 26, 14, "brass", 4)
    for y in range(16, 35):
        cv.p(18, y, "glass" if y < 22 else "kuro", 0)
        cv.p(27, y, "glass" if y < 22 else "kuro", 0)
        for x in range(19, 27):
            dx = x - 19  # 0..7
            if y <= 21:
                # Clarified teal-green pre-filtered water above bed
                sh = [2, 4, 4, 3, 3, 2, 2, 1][dx]
                cv.p(x, y, "teal", sh)
            elif y <= 24:
                # Fine silica/quartz sand filtration layer
                sh = [3, 5, 5, 4, 4, 3, 2, 2][dx]
                if (x * 3 + y) % 4 == 0:
                    sh = max(1, sh - 1)
                cv.p(x, y, "cream", sh)
            elif y <= 31:
                # Deep granular activated CHARCOAL BED (kuro + slate carbon granules)
                is_slate = ((x * 5 + y * 3) % 3 == 0)
                if is_slate:
                    sh = [2, 4, 3, 3, 2, 2, 1, 1][dx]
                    cv.p(x, y, "slate", sh)
                else:
                    sh = [1, 3, 3, 2, 2, 1, 1, 0][dx]
                    cv.p(x, y, "kuro", sh)
            else:
                # Coarse underdrain gravel support bed
                sh = [2, 5, 4, 4, 3, 3, 2, 1][dx]
                if (x + y) % 2 == 0:
                    sh = max(1, sh - 1)
                cv.p(x, y, "steel", sh)

    # Micro-bubbles + glass specular highlight on Column 2
    cv.p(23, 18, "white", 5)
    cv.p(24, 20, "teal", 5)
    for y in range(17, 34):
        if y <= 21:
            cv.p(20, y, "teal", 5)
        elif y <= 24:
            cv.p(20, y, "white", 6)
        elif y <= 31:
            cv.p(20, y, "slate", 5)
        else:
            cv.p(20, y, "steel", 6)

    # --- COLUMN 3 (Right, x=30..39): Sparkling Pure Cyan-Blue Drinking Water ---
    draw_column_caps(30, 39, "brass")
    for y in range(16, 35):
        cv.p(30, y, "glass", 0)
        cv.p(39, y, "blue", 0)
        for x in range(31, 39):
            dx = x - 31  # 0..7
            if y == 16:
                cv.p(x, y, "glass", 6 if dx <= 3 else 5)
            else:
                # Luminous crystal-clear cyan-blue drinking water with RO membrane core
                if dx in (3, 4) and 19 <= y <= 31 and y % 2 == 0:
                    # Subtle gleaming silver/white internal RO membrane candle
                    cv.p(x, y, "coolwhite", 5 if dx == 3 else 4)
                elif dx in (0, 1, 2):
                    sh = [4, 6, 5][dx]
                    cv.p(x, y, "glass" if (y + dx) % 3 != 0 else "teal", min(5, sh) if (y + dx) % 3 == 0 else sh)
                elif dx in (3, 4, 5):
                    sh = [4, 4, 3][dx - 3]
                    cv.p(x, y, "teal" if (x + y) % 2 == 0 else "blue", sh)
                else:
                    sh = 3 if dx == 6 else 2
                    cv.p(x, y, "blue", sh)

    # Crisp pure-water specular reflection bar + sparkling oxygen bubbles!
    cv.vline(32, 17, 33, "white", 6)
    for bx, by in [(34, 18), (36, 21), (35, 25), (37, 28), (34, 31)]:
        cv.p(bx, by, "white", 6)
        cv.p(bx, by + 1, "glass", 6)

    # ==========================================================================
    # 6. OVERHEAD 3/4 COPPER CROSSOVER MANIFOLD PIPING & DUAL PRESSURE GAUGES
    # ==========================================================================
    # Vertical copper risers from top of each column (x=10..11, x=22..23, x=34..35, y=7..11)
    for rx in (10, 22, 34):
        for y in range(8, 12):
            cv.p(rx - 1, y, "copper", 0)
            cv.p(rx, y, "copper", 4)
            cv.p(rx + 1, y, "copper", 2)
            cv.p(rx + 2, y, "copper", 0)
        # Brass union hex nut at y=10
        cv.p(rx, 10, "brass", 5)
        cv.p(rx + 1, 10, "brass", 3)

    # Horizontal 3/4 copper crossover manifold pipes across top rack (x=10..35, y=7..9)
    cv.hline(10, 35, 6, "copper", 0)
    cv.hline(10, 35, 7, "copper", 5)
    cv.hline(10, 35, 8, "copper", 3)
    cv.hline(12, 21, 9, "copper", 0)
    cv.hline(24, 33, 9, "copper", 0)

    # Primary Round White-Face Pressure Dial Gauge #1 (cx=16, cy=4, radius 3.5 -> x=13..19, y=1..7)
    for y in range(1, 8):
        for x in range(13, 20):
            dist2 = (x - 16) ** 2 + (y - 4) ** 2
            if dist2 <= 5:
                cv.p(x, y, "white", 6 if (x <= 16 and y <= 4) else 5)
            elif dist2 <= 11:
                if y <= 3 and x <= 16:
                    cv.p(x, y, "brass", 4)
                elif y >= 6 or x >= 18:
                    cv.p(x, y, "brass", 0)
                else:
                    cv.p(x, y, "brass", 2)
    # Gauge #1 tick marks + red pressure needle
    cv.p(15, 2, "steel", 2)
    cv.p(18, 4, "red", 4)
    cv.p(16, 4, "red", 2)
    cv.p(17, 3, "red", 3)
    # Brass stem connecting Gauge #1 to copper manifold
    cv.p(16, 8, "brass", 4)

    # Secondary Round White-Face Pressure Dial Gauge #2 (cx=29, cy=4, x=26..32, y=1..7)
    for y in range(1, 8):
        for x in range(26, 33):
            dist2 = (x - 29) ** 2 + (y - 4) ** 2
            if dist2 <= 5:
                cv.p(x, y, "white", 6 if (x <= 29 and y <= 4) else 5)
            elif dist2 <= 11:
                if y <= 3 and x <= 29:
                    cv.p(x, y, "steel", 5)
                elif y >= 6 or x >= 31:
                    cv.p(x, y, "steel", 0)
                else:
                    cv.p(x, y, "steel", 3)
    # Gauge #2 green safe-pressure arc + needle
    cv.p(28, 2, "green", 4)
    cv.p(29, 2, "green", 3)
    cv.p(29, 4, "red", 3)
    cv.p(30, 3, "red", 4)
    cv.p(29, 8, "steel", 4)

    # ==========================================================================
    # 7. CLEAN WATER DISPENSING TAP & 3/4 POLYCARBONATE JUG (x=37..46, y=22..40)
    # ==========================================================================
    # Copper/brass outlet pipe emerging right from Column 3 at y=24..25
    cv.hline(39, 43, 23, "brass", 0)
    cv.hline(39, 44, 24, "brass", 5)
    cv.hline(39, 43, 25, "brass", 2)
    cv.hline(39, 42, 26, "brass", 0)
    # Downward gooseneck spout tip at x=43..44, y=25..27
    cv.p(45, 24, "brass", 0)
    cv.p(45, 25, "brass", 0)
    cv.p(44, 25, "brass", 4)
    cv.p(43, 26, "brass", 4)
    cv.p(44, 26, "brass", 2)
    cv.p(45, 26, "brass", 0)
    cv.p(43, 27, "brass", 0)
    cv.p(44, 27, "brass", 3)
    # Blue quarter-turn dispensing lever above tap (x=41..42, y=21..23)
    cv.p(41, 21, "blue", 5)
    cv.p(42, 21, "blue", 4)
    cv.p(41, 22, "blue", 4)
    cv.p(42, 22, "blue", 2)
    cv.p(40, 21, "blue", 0)
    cv.p(43, 22, "blue", 0)

    # Sparkling falling pure water droplet into jug neck!
    cv.p(43, 28, "white", 6)
    cv.p(43, 29, "glass", 6)

    # 3/4 Translucent Cyan-Blue Polycarbonate Water Carboy on right drip pad (x=39..46, y=30..40)
    # Jug neck & open collar (x=41..44, y=30..31)
    cv.p(41, 30, "glass", 0)
    cv.p(42, 30, "white", 6)
    cv.p(43, 30, "glass", 5)
    cv.p(44, 30, "glass", 0)
    cv.p(41, 31, "glass", 0)
    cv.p(42, 31, "glass", 6)
    cv.p(43, 31, "glass", 4)
    cv.p(44, 31, "glass", 0)
    # 3/4 sloped shoulder of carboy (x=39..46, y=32..33)
    cv.p(40, 32, "glass", 0)
    cv.p(41, 32, "white", 6)
    cv.p(42, 32, "glass", 6)
    cv.p(43, 32, "glass", 5)
    cv.p(44, 32, "blue", 4)
    cv.p(45, 32, "blue", 0)
    # Cylindrical ribbed carboy body filled with pure cyan water (x=39..46, y=33..39)
    for y in range(33, 40):
        cv.p(39, y, "glass", 0)
        cv.p(46, y, "blue", 0)
        for x in range(40, 46):
            dx = x - 40
            if y == 33:
                cv.p(x, y, "glass", 6 if dx <= 2 else 5)
            else:
                sh_map = [("white", 6), ("glass", 6), ("teal", 4), ("blue", 4), ("blue", 3), ("blue", 2)]
                r_name, r_idx = sh_map[dx]
                if y == 36 and dx in (2, 3, 4):
                    # Molded horizontal carboy rib
                    r_name, r_idx = ("glass", 5) if dx == 2 else ("blue", 5 if dx == 3 else 4)
                cv.p(x, y, r_name, r_idx)
    cv.hline(40, 45, 40, "blue", 0)

    return cv


# ==============================================================================
# SPRITE 2: wl-w12-in-medbay-cot.png (3x2 tiles = 48x32 px — 의무실 야전 들것 침대)
# ==============================================================================
def build_medbay_cot(pal: PaletteBank) -> PixelCanvas:
    """Wasteland clinic field cot (48x32 px):
    - Flanked at the head (left) by:
        1) Compact 3/4 green-screen ECG vitals monitor on wheeled cart (x=1..11, y=5..28)
           with crisp glowing foliage/white QRS heartbeat spike blip & sensor cable
        2) Tall chrome IV pole (x=11..21, y=0..29) hanging translucent cyan saline (teal)
           and amber plasma (orange/brass) drip bags with drip chamber & IV tubing
    - Unmistakable 3/4 folding field cot (x=11..46, y=11..30):
        - 10px-deep horizontal mattress top plane (olive canvas + plump white pillow +
          folded khaki-cream blanket with turned-back white sheet cuff & red cross patch +
          clean white rolled bandage strip)
        - Aluminum stretcher handles at head & foot
        - Three 3/4 folding steel scissor X-legs with brass pivot rivets & floor shadow
    """
    cv = PixelCanvas(48, 32, pal)

    # 1. Grounded contact shadows beneath monitor cart, IV pole base, and cot X-legs
    cv.ellipse_shadow(7.0, 28.0, 6.2, 1.8, "asphalt")
    cv.ellipse_shadow(16.0, 29.0, 5.5, 1.6, "asphalt")
    cv.ellipse_shadow(30.0, 29.2, 16.5, 2.0, "asphalt")

    # ==========================================================================
    # 2. TALL CHROME IV POLE & DUAL PLASMA / SALINE DRIP BAGS (Head-Rear, x=11..21)
    # ==========================================================================
    # Wheeled 3-prong spider base peeking behind/under head of cot (y=26..29, x=12..19)
    cv.hline(13, 18, 27, "steel", 3)
    cv.hline(12, 19, 28, "steel", 1)
    cv.p(12, 29, "kuro", 1)
    cv.p(16, 29, "kuro", 1)
    cv.p(19, 29, "kuro", 1)

    # Vertical chrome IV mast shaft (x=15..16, y=1..27 — upper portion rises cleanly above cot!)
    for y in range(1, 28):
        cv.p(15, y, "coolwhite" if y < 12 else "steel", 5 if y % 3 != 0 else 4)
        cv.p(16, y, "steel", 2)
        if y < 11:
            cv.p_if_empty(14, y, "steel", 0)
            cv.p_if_empty(17, y, "steel", 0)

    # Twin-ram-horn top crossbar (x=11..20, y=0..2)
    cv.hline(12, 19, 0, "steel", 0)
    cv.hline(11, 20, 1, "coolwhite", 5)
    cv.p(11, 0, "steel", 4)
    cv.p(20, 0, "steel", 4)
    cv.p(10, 1, "steel", 0)
    cv.p(21, 1, "steel", 0)
    cv.p(12, 2, "steel", 3)
    cv.p(19, 2, "steel", 3)

    # Left Hanging Bag: Translucent Cyan-Teal Electrolyte / Saline Drip Bag (x=11..14, y=2..8)
    cv.hline(11, 14, 2, "glass", 0)
    for y in range(3, 8):
        cv.p(10, y, "glass", 0)
        cv.p(14, y, "teal", 0)
        if y == 3:
            # Clear headspace bubble inside bag
            cv.p(11, y, "white", 6)
            cv.p(12, y, "glass", 6)
            cv.p(13, y, "glass", 4)
        else:
            cv.p(11, y, "white" if y == 4 else "teal", 6 if y == 4 else 5)
            cv.p(12, y, "teal", 4)
            cv.p(13, y, "teal", 3)
    cv.hline(11, 13, 8, "teal", 0)
    # Drip chamber below cyan bag
    cv.p(12, 9, "white", 6)
    cv.p(12, 10, "teal", 4)

    # Right Hanging Bag: Translucent Glowing Amber Blood-Plasma Drip Bag (x=17..20, y=2..8)
    cv.hline(17, 20, 2, "copper", 0)
    for y in range(3, 8):
        cv.p(17, y, "copper", 0)
        cv.p(21, y, "copper", 0)
        if y == 3:
            cv.p(18, y, "white", 6)
            cv.p(19, y, "cream", 5)
            cv.p(20, y, "brass", 4)
        else:
            cv.p(18, y, "brass" if y == 4 else "copper", 5 if y == 4 else 4)
            cv.p(19, y, "copper", 3)
            cv.p(20, y, "copper", 2)
    cv.hline(18, 20, 8, "copper", 0)
    # Drip chamber + thin translucent IV line curving onto head of cot
    cv.p(19, 9, "brass", 5)
    cv.p(19, 10, "copper", 3)
    cv.p(18, 11, "glass", 5)

    # ==========================================================================
    # 3. COMPACT 3/4 GREEN-SCREEN ECG VITALS MONITOR & CART (Head-Left, x=1..11, y=5..28)
    # ==========================================================================
    # 3/4 Top casing plane of ECG monitor (x=2..10, y=5..8 — crisp 4px visible top!)
    cv.hline(3, 10, 5, "steel", 0)
    cv.p(2, 6, "steel", 0)
    cv.hline(3, 9, 6, "coolwhite", 5)
    cv.p(10, 6, "coolwhite", 3)
    cv.p(11, 6, "steel", 0)

    cv.p(1, 7, "steel", 0)
    cv.hline(2, 9, 7, "coolwhite", 4)
    cv.p(10, 7, "steel", 4)
    cv.p(11, 7, "steel", 0)
    # Top alarm beacon LED on monitor roof
    cv.p(9, 6, "green", 5)
    cv.p(8, 6, "coolwhite", 5)

    # Front monitor bezel & recessed green-phosphor ECG screen (x=1..11, y=8..16)
    cv.p(1, 8, "steel", 0)
    cv.hline(2, 10, 8, "coolwhite", 3)
    cv.p(11, 8, "steel", 0)
    for y in range(9, 16):
        cv.p(1, y, "steel", 0)
        cv.p(2, y, "coolwhite", 3 if y < 14 else 2)
        cv.p(10, y, "steel", 3)
        cv.p(11, y, "steel", 0)
        if y < 15:
            for x in range(3, 10):
                cv.p(x, y, "foliage", 0)
        else:
            cv.hline(2, 10, 15, "steel", 2)

    # Crisp glowing QRS Heartbeat Waveform Blip inside screen (x=3..9, y=9..14)!
    # Baseline y=12, dip at x=5 (y=13), tall R-wave spike at x=6 (y=9..11), S-dip x=7 (y=13)
    cv.p(3, 12, "foliage", 4)
    cv.p(4, 12, "foliage", 5)
    cv.p(5, 13, "foliage", 4)
    cv.p(6, 11, "foliage", 6)
    cv.p(6, 10, "white", 6)     # Bright phosphor QRS peak!
    cv.p(7, 12, "foliage", 6)
    cv.p(7, 13, "foliage", 4)
    cv.p(8, 12, "teal", 4)
    # Right-column numeric BPM / SpO2 micro-readout dots
    cv.p(9, 10, "green", 5)
    cv.p(9, 12, "brass", 4)
    cv.p(9, 14, "red", 4)

    # Monitor lower control lip (y=16)
    cv.p(1, 16, "steel", 0)
    cv.hline(2, 10, 16, "steel", 1)
    cv.p(4, 16, "green", 4)
    cv.p(6, 16, "brass", 4)
    cv.p(11, 16, "steel", 0)

    # Wheeled medical stand pedestal & supply tray under ECG (x=2..10, y=17..28)
    for y in range(17, 26):
        cv.p(2, y, "steel", 0)
        cv.p(3, y, "steel", 4)
        cv.p(9, y, "steel", 2)
        cv.p(10, y, "steel", 0)
        if y in (17, 21):
            cv.hline(4, 8, y, "steel", 3)
        elif y in (18, 19, 20):
            # White gauze kit box with tiny red dot on upper shelf
            cv.rect_fill(4, 18, 8, 20, "white", 5 if y == 18 else 3)
            cv.p(6, 19, "red", 3)
        elif y in (22, 23, 24):
            cv.rect_fill(4, y, 8, y, "kuro", 1)
            if y == 23:
                # Amber antiseptic bottle + cyan vial on lower shelf
                cv.p(5, 23, "copper", 4)
                cv.p(7, 23, "teal", 4)
        elif y == 25:
            cv.hline(3, 9, 25, "steel", 2)

    # Monitor cart base & twin caster wheels (y=26..28)
    cv.hline(2, 10, 26, "steel", 0)
    cv.rect_fill(2, 27, 3, 28, "kuro", 1)
    cv.rect_fill(9, 27, 10, 28, "kuro", 1)

    # Coiled dark ECG lead cable curving from monitor (x=10, y=15) onto cot head!
    cv.p(11, 15, "kuro", 1)
    cv.p(12, 16, "kuro", 2)

    # ==========================================================================
    # 4. WASTELAND CLINIC 3/4 FOLDING FIELD COT (x=10..47, y=11..30)
    # ==========================================================================
    # Protruding aluminum/wood stretcher carrying handles (left x=10..12, right x=45..47)
    # Rear handle poles (y=12..13)
    cv.p(11, 12, "cedar", 0)
    cv.p(12, 12, "cedar", 4)
    cv.p(11, 13, "cedar", 2)
    cv.p(45, 12, "cedar", 4)
    cv.p(46, 12, "cedar", 0)
    cv.p(45, 13, "cedar", 2)
    # Front handle poles (y=20..22)
    for hx in (10, 11, 12):
        cv.p(hx, 19, "cedar", 0)
        cv.p(hx, 20, "cedar", 5 if hx < 12 else 4)
        cv.p(hx, 21, "cedar", 2)
        cv.p(hx, 22, "cedar", 0)
    for hx in (45, 46, 47):
        cv.p(hx, 19, "cedar", 0)
        cv.p(hx, 20, "cedar", 4 if hx < 47 else 2)
        cv.p(hx, 21, "cedar", 2 if hx < 47 else 0)
        cv.p(hx, 22, "cedar", 0)

    # 4A. Unmistakable 3/4 Horizontal Cot Mattress Top Surface (x=13..44, y=11..20 — 10px deep!)
    # Rear steel stretcher rail & olive canvas perimeter contour
    cv.hline(13, 44, 11, "moss", 0)
    cv.p(12, 12, "moss", 0)
    cv.p(45, 12, "moss", 0)

    for y in range(12, 21):
        cv.p(12, y, "moss", 0)
        cv.p(45, y, "moss" if y < 14 else "tan", 0)
        for x in range(13, 45):
            if y == 12:
                # Sunlit rear aluminum/canvas rail edge with grommet dots
                cv.p(x, y, "steel" if x % 5 == 0 else "moss", 5 if x % 5 == 0 else 4)
            elif y == 20:
                # Front horizontal edge crease before front skirt
                cv.p(x, y, "moss", 5 if x < 27 else 4)
            else:
                # Taut olive-drab canvas mattress base (visible on head/mid zone x=13..27)
                shade = 4 if (y <= 15 and x < 24) else 3
                if (x + y) % 6 == 0:
                    shade = max(2, shade - 1)
                cv.p(x, y, "moss", shade)

    # 4B. Plump 3/4 Clinical White/Cream Pillow at Head of Cot (x=14..22, y=12..18)
    cv.hline(15, 21, 12, "white", 1)
    for y in range(13, 19):
        cv.p(14, y, "white", 1 if y < 17 else 0)
        cv.p(22, y, "white", 1 if y < 16 else 0)
        for x in range(15, 22):
            if y == 13:
                cv.p(x, y, "white", 6)
            elif y in (14, 15):
                # Soft pillow crown + subtle center sleep indentation
                if x in (17, 18) and y == 15:
                    cv.p(x, y, "cream", 5)
                else:
                    cv.p(x, y, "white", 6 if x < 20 else 5)
            elif y == 16:
                cv.p(x, y, "white", 5 if x < 19 else 4)
            elif y == 17:
                cv.p(x, y, "white", 3)
            else:
                cv.p(x, y, "moss", 2)  # Soft cast shadow of pillow onto olive canvas!

    # Connect translucent cyan IV line neatly to pillow corner
    cv.p(17, 12, "glass", 6)
    cv.p(16, 13, "teal", 4)

    # 4C. Clean Rolled & Draped White Bandage Strip Across Mid-Mattress (x=23..26, y=13..19)
    # Coiled gauze roll at (24..26, 13..15) + clean bandage tail draping across canvas
    cv.rect_fill(24, 13, 26, 15, "white", 6)
    cv.p(25, 14, "kinari", 2)  # Spiral roll core!
    cv.p(23, 14, "white", 2)
    for y in range(16, 20):
        cv.p(23, y, "white", 5)
        cv.p(24, y, "white", 6 if y < 18 else 4)
        cv.p(25, y, "moss", 2)  # Crisp 1px shadow beside bandage strip

    # 4D. Folded Khaki-Cream Blanket + Turned-Back White Sheet Cuff + Red Medical Cross (x=27..44, y=11..22)
    # Blanket wraps over top plane (y=12..20) AND drapes 2px down the front edge (y=21..22)!
    cv.hline(27, 43, 11, "tan", 0)
    for y in range(12, 23):
        cv.p(27, y, "white" if y <= 20 else "tan", 1 if y <= 20 else 0)
        cv.p(44, y, "tan", 0)
        for x in range(28, 44):
            if x in (28, 29):
                # Crisp turned-back white hospital sheet cuff!
                if y <= 19:
                    cv.p(x, y, "white", 6 if x == 28 else 5)
                elif y == 20:
                    cv.p(x, y, "white", 4)
                else:
                    cv.p(x, y, "white", 2)
            else:
                # Warm cream/khaki wool field blanket
                if y == 12:
                    cv.p(x, y, "cream", 5)
                elif y <= 19:
                    sh = 5 if (x < 37 and y < 17) else 4
                    if x == 42:
                        # Folded foot-end blanket pleat seam
                        sh = 3
                    cv.p(x, y, "cream" if sh >= 4 else "tan", sh)
                elif y == 20:
                    # Sunlit bullnose fold of blanket turning downward
                    cv.p(x, y, "cream", 6 if x < 38 else 5)
                elif y == 21:
                    cv.p(x, y, "tan", 3)
                else:
                    cv.p(x, y, "tan", 1)

    # Stitched white patch + crisp emerald medical cross on blanket top plane (cx=36, cy=16)
    cv.rect_fill(34, 14, 38, 18, "white", 5)
    cv.hline(34, 38, 14, "white", 6)
    cv.p(36, 15, "green", 3)
    cv.hline(35, 37, 16, "green", 3)
    cv.p(36, 16, "green", 4)
    cv.p(36, 17, "green", 2)

    # 4E. Front Cot Side-Rail & Three Folding Steel Scissor X-Legs (y=21..30)
    # Exposed front olive canvas skirt on left half (x=13..27, y=21..22)
    for x in range(13, 28):
        cv.p(x, 21, "moss", 2)
        cv.p(x, 22, "moss", 0)
    cv.hline(28, 43, 23, "tan", 0)

    # Horizontal brushed-steel stretcher frame bar (x=12..45, y=22..23)
    for x in range(13, 45):
        if x < 28:
            cv.p(x, 22, "steel", 5 if x < 22 else 4)
            cv.p(x, 23, "steel", 1)
        else:
            cv.p(x, 23, "steel", 4)
            cv.p(x, 24, "steel", 0)
    # Hinge brackets along rail
    for bx in (15, 20, 27, 32, 38, 43):
        cv.p(bx, 22, "steel", 6)

    # Rear depth X-leg hints (darker steel[1..2] 2px behind front legs for true 3D depth)
    for lx in (17, 29, 40):
        cv.line(lx, 24, lx + 3, 28, "steel", 1)
        cv.line(lx + 3, 24, lx, 28, "steel", 1)

    # Three crisp foreground folding scissor X-legs: x=(14..19), (26..31), (37..42), y=24..29
    for lx in (14, 26, 37):
        # Rear diagonal of pair (\ from top-right to bottom-left)
        for step in range(6):
            rx = lx + 5 - step
            ry = 24 + step
            cv.p(rx, ry, "steel", 3)
            cv.p_if_empty(rx + 1, ry, "steel", 0)
        # Front diagonal of pair (/ from top-left to bottom-right, sunlit steel[5])
        for step in range(6):
            fx = lx + step
            fy = 24 + step
            cv.p(fx, fy, "steel", 5 if step < 4 else 4)
            cv.p_if_empty(fx - 1, fy, "steel", 0)
        # Gleaming brass scissor pivot rivet at center intersection!
        cv.p(lx + 2, 26, "brass", 4)
        cv.p(lx + 3, 26, "brass", 2)
        # Rubber non-slip floor glides at bottom ends (y=29..30)
        cv.rect_fill(lx - 1, 29, lx + 1, 30, "kuro", 1)
        cv.p(lx, 29, "kuro", 3)
        cv.rect_fill(lx + 4, 29, lx + 6, 30, "kuro", 1)
        cv.p(lx + 5, 29, "kuro", 3)

    return cv


# ==============================================================================
# SPRITE 3: wl-w12-in-ammo-crate-stack.png (3x2 tiles = 48x32 px — 탄약 상자·보급품 더미)
# ==============================================================================
def build_ammo_crate_stack(pal: PaletteBank) -> PixelCanvas:
    """Tactical bunker armory supply cache on a 3/4 wooden pallet (48x32 px):
    - Slatted 3/4 cedar/wood shipping pallet (x=2..45, y=21..30) with forklift pockets
    - Heavy bottom olive-drab military ammo footlocker (x=4..29, y=12..25) with 6px 3/4 top lid,
      steel corner brackets, toggle latches & yellow stencil bars
    - Upper ammo box (x=6..25, y=1..14) with 3/4 lid SLIGHTLY AJAR revealing a dense row of
      gleaming brass cartridge tips & copper jackets inside!
    - Bright red NATO steel 20L jerrycan (x=31..44, y=6..25) with 3/4 top shoulder, triple-bar
      handle, angled brass/steel pour spout, and raised X-embossed side panel
    - Dark protective CBRN gas-mask case (x=21..32, y=16..27) in foreground with 3/4 hinged lid,
      olive canvas strap, and crisp yellow respirator/hazard badge!
    """
    cv = PixelCanvas(48, 32, pal)

    # 1. Grounded contact shadow beneath the wooden pallet
    cv.ellipse_shadow(24.0, 29.8, 22.5, 2.0, "asphalt")
    for x in range(4, 44):
        cv.p_if_empty(x, 30, "asphalt", 0)

    # ==========================================================================
    # 2. 3/4 SLATTED WOODEN ARMORY PALLET (x=2..45, y=21..29)
    # ==========================================================================
    # Visible 3/4 horizontal wooden deck slats (stepping from y=21 at rear to y=26 at front lip)
    cv.hline(5, 42, 21, "wood", 0)
    for dy in range(5):
        y = 22 + dy
        lx = 4 - dy // 2
        rx = 43 + dy // 2
        cv.p(lx, y, "wood", 0)
        cv.p(rx, y, "wood", 0)
        is_gap = (dy == 2)
        for x in range(lx + 1, rx):
            if is_gap:
                # 1px gap between top deck planks showing dark stringer underneath
                cv.p(x, y, "wood", 1 if x in (6, 7, 23, 24, 40, 41) else 0)
            else:
                grain = 5 if (dy in (0, 4) and x < 28) else 4
                if (x * 3 + dy) % 7 == 0:
                    grain -= 1
                cv.p(x, y, "cedar", grain)
                # Nail heads at stringer positions
                if x in (6, 24, 41) and dy in (1, 3):
                    cv.p(x, y, "steel", 3)

    # Front vertical pallet fascia & forklift entry pockets (y=27..29, x=2..45)
    cv.hline(2, 45, 27, "cedar", 3)
    cv.p(2, 27, "wood", 0)
    cv.p(45, 27, "wood", 0)
    for y in (28, 29):
        cv.p(2, y, "wood", 0)
        cv.p(45, y, "wood", 0)
        for x in range(3, 45):
            if y == 29:
                # Pallet runner blocks sit on floor at left (3..8), center (21..26), right (39..44)
                in_block = (3 <= x <= 8) or (21 <= x <= 26) or (39 <= x <= 44)
                cv.p(x, y, "wood" if in_block else "asphalt", 0)
            else:
                # Forklift tunnel cutouts at x=9..20 and x=27..38!
                in_pocket = (9 <= x <= 20) or (27 <= x <= 38)
                if in_pocket:
                    cv.p(x, y, "darkwood", 0)
                else:
                    cv.p(x, y, "wood", 3 if x < 26 else 2)
    # Bottom runner sole plate visible inside pockets
    cv.hline(9, 20, 29, "wood", 1)
    cv.hline(27, 38, 29, "wood", 1)

    # ==========================================================================
    # 3. BOTTOM-LEFT HEAVY OLIVE-DRAB MILITARY AMMO FOOTLOCKER (x=4..29, y=12..25)
    # ==========================================================================
    # 6px-deep 3/4 horizontal top lid surface (x=4..29, y=12..17)
    cv.hline(5, 28, 12, "moss", 0)
    for y in range(13, 18):
        cv.p(4, y, "moss", 0)
        cv.p(29, y, "moss", 0)
        for x in range(5, 29):
            if y == 13:
                cv.p(x, y, "moss", 5)
            elif y == 17:
                # Sunlit front-top lid lip
                cv.p(x, y, "moss", 5 if x < 22 else 4)
            else:
                # Stamped reinforcing lid ribs
                sh = 4 if x < 20 else 3
                if y == 15 and x in (8, 9, 14, 15, 20, 21):
                    sh = 5
                cv.p(x, y, "moss", sh)

    # Brushed steel corner brackets on 3/4 lid corners
    for cx0, cx1 in [(4, 6), (27, 29)]:
        cv.p(cx0 + 1, 13, "steel", 5)
        cv.p(cx1 - 1, 17, "steel", 4)
        cv.p(cx0, 17, "steel", 2)

    # Lid-to-body overhang seam at y=18
    cv.hline(4, 29, 18, "moss", 0)

    # Front vertical crate face (x=4..29, y=19..25)
    for y in range(19, 25):
        cv.p(4, y, "moss", 0)
        cv.p(29, y, "moss", 0)
        for x in range(5, 29):
            # End vertical wood/steel battens at x=5..6 and x=27..28
            if x in (5, 6):
                cv.p(x, y, "moss", 3 if x == 5 else 2)
            elif x in (27, 28):
                cv.p(x, y, "moss", 2 if x == 27 else 1)
            else:
                # Horizontal plank seam at y=22
                if y == 22:
                    cv.p(x, y, "foliage", 1)
                else:
                    cv.p(x, y, "moss", 2 if y < 22 else 1)
    cv.hline(4, 29, 25, "moss", 0)

    # Gleaming vertical steel toggle latches on footlocker (x=9 and x=23, y=17..20)
    for lx in (9, 23):
        cv.p(lx, 17, "steel", 6)
        cv.p(lx, 18, "steel", 5)
        cv.p(lx, 19, "steel", 4)
        cv.p(lx, 20, "steel", 2)
        cv.p(lx + 1, 19, "steel", 1)

    # Crisp yellow military ordnance stencil bars on left-center front face (x=12..19, y=20..23)
    cv.hline(12, 19, 20, "brass", 5)
    cv.p(12, 21, "brass", 4)
    cv.p(14, 21, "brass", 4)
    cv.p(15, 21, "brass", 5)
    cv.p(17, 21, "brass", 4)
    cv.p(19, 21, "brass", 3)
    cv.hline(12, 17, 23, "brass", 3)
    # Left rope/steel side handle hint at x=3, y=20..22
    cv.vline(3, 20, 22, "steel", 2)
    cv.p(3, 19, "steel", 0)
    cv.p(3, 23, "steel", 0)

    # ==========================================================================
    # 4. UPPER AMMO CRATE — LID SLIGHTLY AJAR REVEALING BRASS CARTRIDGES (x=6..25, y=1..14)
    # ==========================================================================
    # Cast shadow of upper crate onto lower footlocker lid (y=15, x=7..25)
    cv.hline(7, 25, 15, "moss", 1)

    # 4A. Tilted/Propped-Open 3/4 Lid (x=5..24, y=1..6 — angled 1px back-left!)
    cv.hline(6, 23, 1, "moss", 0)
    for y in range(2, 6):
        cv.p(5, y, "moss", 0)
        cv.p(24, y, "moss", 0)
        for x in range(6, 24):
            if y == 2:
                cv.p(x, y, "moss", 5)
            elif y == 5:
                # Bright sunlit underside/front lip of propped lid!
                cv.p(x, y, "cedar", 5 if x < 18 else 4)
            else:
                sh = 4 if (x + y) % 5 != 0 else 5
                cv.p(x, y, "moss", sh if x < 19 else sh - 1)
    # Steel corner clasps on ajar lid
    cv.p(6, 2, "steel", 5)
    cv.p(23, 2, "steel", 4)
    cv.p(6, 5, "steel", 6)
    cv.p(23, 5, "steel", 4)
    cv.hline(6, 23, 6, "wood", 0)

    # 4B. OPEN INTERIOR CAVITY PACKED WITH GLEAMING BRASS CARTRIDGE TIPS (x=6..25, y=7..9)!
    # Dark interior liner + row of bright pointed gold/brass bullet tips & copper/brass casings!
    for y in range(7, 10):
        cv.p(6, y, "wood", 0)
        cv.p(25, y, "wood", 0)
        cv.p(7, y, "cedar", 3)   # Thick wooden crate left wall thickness
        cv.p(24, y, "cedar", 2)  # Thick wooden crate right wall thickness
        for x in range(8, 24):
            cv.p(x, y, "darkwood", 0)

    # 8 gleaming vertical 5.56 / 7.62mm brass cartridges packed side-by-side (x=8..23, every 2px)!
    for bx in range(8, 24, 2):
        # Pointed copper-gilded / gleaming brass bullet tip at y=7
        cv.p(bx, 7, "brass", 5)
        cv.p(bx + 1, 7, "copper", 2)
        # Bright polished brass cartridge shoulder & casing at y=8..9
        cv.p(bx, 8, "brass", 5 if bx < 18 else 4)
        cv.p(bx + 1, 8, "brass", 3)
        cv.p(bx, 9, "brass", 4)
        cv.p(bx + 1, 9, "brass", 2)

    # 4C. Lower Front Face of Upper Stenciled Wooden/Olive Ammo Box (x=6..25, y=10..14)
    cv.hline(6, 25, 10, "cedar", 4)
    cv.p(6, 10, "moss", 0)
    cv.p(25, 10, "moss", 0)
    for y in range(11, 14):
        cv.p(6, y, "moss", 0)
        cv.p(25, y, "moss", 0)
        for x in range(7, 25):
            if x in (7, 24):
                cv.p(x, y, "steel", 3 if x == 7 else 2)
            else:
                cv.p(x, y, "moss", 3 if y == 11 else 2)
    cv.hline(6, 25, 14, "moss", 0)

    # Unlatched hanging steel hasp in center (x=15..16) + yellow stencil stripe (x=9..13)
    cv.p(15, 10, "steel", 6)
    cv.p(15, 11, "steel", 5)
    cv.p(15, 12, "steel", 3)
    cv.p(16, 11, "steel", 2)
    cv.hline(9, 13, 12, "brass", 5)
    cv.hline(18, 21, 12, "brass", 4)

    # ==========================================================================
    # 5. BRIGHT RED STEEL FUEL JERRYCAN WITH X-EMBOSSED SIDE (x=31..44, y=6..25)
    # ==========================================================================
    # Angled brass/steel pouring spout & screw cap on top-left shoulder (x=31..34, y=5..8)
    cv.p(31, 5, "steel", 0)
    cv.p(32, 5, "brass", 5)
    cv.p(33, 5, "brass", 3)
    cv.p(34, 5, "steel", 0)
    cv.p(31, 6, "steel", 0)
    cv.p(32, 6, "steel", 5)
    cv.p(33, 6, "steel", 3)
    cv.p(32, 7, "steel", 4)
    cv.p(33, 7, "steel", 2)

    # Triple-bar NATO steel carry handle & 3/4 rounded top dome shoulder (x=33..43, y=6..11)
    cv.hline(34, 42, 6, "red", 0)
    cv.p(34, 7, "red", 4)
    cv.hline(35, 41, 7, "red", 5)
    cv.p(42, 7, "red", 3)
    cv.p(43, 7, "red", 0)
    # Open handle cutout slot at y=8 (x=36..40) showing 3D handle bar depth!
    cv.p(34, 8, "red", 4)
    cv.p(35, 8, "red", 5)
    cv.hline(36, 40, 8, "red", 0)
    cv.p(38, 8, "red", 3)  # Center bar divider of 3-handle grip
    cv.p(41, 8, "red", 4)
    cv.p(42, 8, "red", 2)
    cv.p(43, 8, "red", 0)

    # Broad 3/4 sunlit top shoulder of jerrycan (y=9..11, x=31..44)
    for y, sh_left, sh_right in [(9, 5, 4), (10, 5, 4), (11, 4, 3)]:
        cv.p(31, y, "red", 0)
        cv.p(44, y, "red", 0)
        for x in range(32, 44):
            if y == 9 and x in (32, 43):
                cv.p(x, y, "red", 3 if x == 32 else 2)
            else:
                cv.p(x, y, "red", sh_left if x < 39 else sh_right)
    # Bright specular gleam on rounded top-left shoulder
    cv.hline(33, 37, 9, "white", 5)
    cv.p(33, 10, "red", 5)

    # Vertical jerrycan body + recessed rectangular panel + RAISED X-EMBOSSED RIBS (y=12..25)
    for y in range(12, 25):
        cv.p(31, y, "red", 0)
        cv.p(44, y, "red", 0)
        for x in range(32, 44):
            # Rounded outer body frame + center vertical weld seam hint at x=32
            if x == 32:
                cv.p(x, y, "red", 4 if y < 20 else 3)
            elif x == 43:
                cv.p(x, y, "red", 1)
            elif x in (33, 42) or y in (12, 24):
                cv.p(x, y, "red", 3 if (x == 33 or y == 12) else 2)
            else:
                # Recessed inner stamping (x=34..41, y=13..23)
                cv.p(x, y, "red", 2 if x < 39 else 1)

    # Raised X-embossed stiffening ribs inside (x=34..41, y=14..21) + center square boss!
    for i in range(7):
        # Diagonal \ (34+i, 14+i) and diagonal / (40-i, 14+i)
        x_a, y_a = 34 + i, 14 + i
        x_b, y_b = 40 - i, 14 + i
        cv.p(x_a, y_a, "red", 5 if i < 5 else 4)
        cv.p(x_a, y_a + 1, "red", 1)
        cv.p(x_b, y_b, "red", 5 if i < 4 else 4)
        cv.p(x_b + 1, y_b + 1, "red", 1)
    # Center square stamp boss of the X
    cv.rect_fill(37, 17, 38, 18, "red", 4)
    cv.p(37, 17, "red", 5)
    # Yellow flammable diamond sticker at top-right of jerrycan chest (x=40..41, y=13..14)
    cv.p(40, 13, "brass", 5)
    cv.p(41, 13, "brass", 4)
    cv.hline(31, 44, 25, "red", 0)

    # ==========================================================================
    # 6. FOREGROUND DARK PROTECTIVE GAS-MASK CASE (x=21..32, y=15..27)
    # ==========================================================================
    # Rugged dark kuro/steel hard-shell CBRN respirator canister resting in front
    # 3/4 Hinged Top Lid (x=21..32, y=15..19 — 4px visible top dome!)
    cv.hline(23, 30, 15, "kuro", 0)
    cv.p(22, 16, "kuro", 0)
    cv.hline(23, 30, 16, "kuro", 5)
    cv.p(31, 16, "kuro", 0)

    cv.p(21, 17, "kuro", 0)
    cv.hline(22, 31, 17, "kuro", 4)
    cv.p(23, 17, "kuro", 6)
    cv.p(24, 17, "kuro", 6)
    cv.p(32, 17, "kuro", 0)

    cv.p(21, 18, "kuro", 0)
    cv.hline(22, 31, 18, "kuro", 3)
    cv.p(32, 18, "kuro", 0)
    # Lid gasket seam + bright steel spring latch in center (x=26..27)
    cv.hline(21, 32, 19, "kuro", 0)
    cv.rect_fill(26, 18, 27, 20, "steel", 5)
    cv.p(26, 18, "white", 5)

    # Ribbed dark polymer/steel canister body (x=21..32, y=20..26)
    for y in range(20, 27):
        cv.p(21, y, "kuro", 0)
        cv.p(32, y, "kuro", 0)
        for x in range(22, 32):
            dx = x - 22  # 0..9
            sh = [3, 4, 3, 3, 2, 2, 2, 1, 1, 1][dx]
            if y in (21, 25):
                # Raised horizontal reinforcing ribs around canister
                sh = min(5, sh + 1)
            cv.p(x, y, "kuro", sh)
    cv.hline(22, 31, 27, "kuro", 0)

    # Olive-drab canvas carry strap slung over left side of gas-mask case (x=20..22, y=17..25)
    for sy in range(18, 25):
        cv.p(21, sy, "moss", 3 if sy < 22 else 2)
        cv.p(20, sy, "moss", 0)
    cv.p(22, 17, "moss", 4)
    cv.p(21, 19, "brass", 4)  # Brass strap buckle!

    # Crisp Yellow Gas-Mask / CBRN Respirator Stencil Icon on front (x=25..28, y=21..25)
    cv.rect_fill(25, 22, 28, 24, "brass", 4)
    cv.hline(26, 27, 21, "brass", 5)
    # Dual dark goggle eye lenses + snout filter dot -> unmistakable gas mask icon!
    cv.p(25, 22, "brass", 5)
    cv.p(26, 23, "kuro", 0)
    cv.p(28, 23, "kuro", 0)
    cv.p(26, 25, "brass", 4)
    cv.p(27, 25, "brass", 3)

    return cv


# ==============================================================================
# SPRITE 4: wl-w12-in-vault-overseer-desk.png (4x2 tiles = 64x32 px — 볼트 관리자 데스크)
# ==============================================================================
def build_vault_overseer_desk(pal: PaletteBank) -> PixelCanvas:
    """Iconic retro-futuristic Vault Overseer command console (64x32 px):
    - High-backed tufted cognac-leather executive swivel chair peeking behind (x=28..43, y=0..8)
    - Unmistakable 3/4 curved bow-front / kidney brushed-steel & Vault-blue desktop (x=3..60, y=8..20)
      with gleaming continuous brass bullnose trim molding along the curved front arc!
    - Curved cylindrical brushed-steel side pedestals (art-deco chrome louver bars) flanking a
      recessed Vault-blue center command bay bearing the golden Vault gear-cog emblem!
    - Hooded green-phosphor CRT terminal (x=17..31, y=3..13) with glowing text lines + chunky
      3/4 mechanical keyboard (x=19..32, y=14..17)
    - Red emergency Vault lockdown button under hinged translucent flip-guard (left wing)
    - Brushed-steel Vault intercom with gooseneck mic, classified folders, and polished
      triangular brass Overseer desk nameplate (right wing)!
    """
    cv = PixelCanvas(64, 32, pal)

    # 1. Grounded elliptical contact shadow following the curved bow-front footprint
    cv.ellipse_shadow(31.5, 29.5, 29.0, 2.4, "asphalt")
    for x in range(8, 56):
        cv.p_if_empty(x, 30, "asphalt", 0)

    # ==========================================================================
    # 2. HIGH-BACKED TUFTED LEATHER SWIVEL CHAIR PEEKING BEHIND (x=28..43, y=0..9)
    # ==========================================================================
    # Arched brushed-steel & brass outer chair frame + sculpted cognac leather cushions
    cv.hline(31, 40, 0, "leather", 0)
    for y in range(1, 9):
        if y == 1:
            lx, rx = 30, 41
        elif y <= 3:
            lx, rx = 29, 42
        else:
            lx, rx = 28, 43
        cv.p(lx, y, "leather", 0)
        cv.p(rx, y, "leather", 0)
        # Brushed steel / brass outer piping along wing bolsters
        cv.p(lx + 1, y, "steel" if y >= 4 else "brass", 5 if y < 5 else 4)
        cv.p(rx - 1, y, "steel" if y >= 4 else "brass", 3)
        for x in range(lx + 2, rx - 1):
            if y == 1:
                cv.p(x, y, "leather", 6 if x < 37 else 5)
            elif y in (3, 6):
                # Deep horizontal tufted leather seam channels
                cv.p(x, y, "leather", 2)
            else:
                sh = 5 if x < 36 else (4 if x < 39 else 3)
                if y == 2 and x in (33, 34, 35):
                    sh = 6  # Supple top-left headrest leather highlight!
                cv.p(x, y, "leather", sh)
        # Brass upholstery studs at bolster corners
        if y == 4:
            cv.p(lx + 1, y, "brass", 5)
            cv.p(rx - 1, y, "brass", 4)

    # ==========================================================================
    # 3. UNMISTAKABLE 3/4 CURVED KIDNEY / BOW-FRONT DESKTOP & PEDESTAL GEOMETRY
    # ==========================================================================
    # Compute smooth per-column rear_y(x) and front_y(x) across x=3..60 so the
    # entire console has a genuine, organic curved bow-front kidney silhouette!
    top_y_map: dict[int, int] = {}
    front_y_map: dict[int, int] = {}
    base_y_map: dict[int, int] = {}

    for x in range(3, 61):
        nx = (x - 31.5) / 28.5  # -1.0 .. +1.0
        # Rear edge curves forward at outer rounded wings, slight kidney dip in center
        if abs(nx) > 0.86:
            ty = 11 + int((abs(nx) - 0.86) * 16.0)
        elif abs(nx) > 0.72:
            ty = 10
        elif abs(nx) < 0.28:
            ty = 9  # Subtle inward kidney curve where Overseer sits
        else:
            ty = 8  # Sweeping twin wing lobes!

        # Front bullnose edge bows prominently forward in center (y=20) & curves up at wings (y=15..17)
        bow = math.cos(nx * (math.pi * 0.48))
        fy = int(round(15.2 + 4.8 * bow))
        by = int(round(25.5 + 3.5 * bow))

        top_y_map[x] = ty
        front_y_map[x] = max(ty + 3, fy)
        base_y_map[x] = min(29, max(front_y_map[x] + 5, by))

    # 3A. Draw Curved Pedestal Base & Recessed Kick-Plinth First (x=5..58, y=front_y..base_y)
    for x in range(5, 59):
        fy = front_y_map[x]
        by = base_y_map[x]
        nx = (x - 31.5) / 27.0

        # Outer pedestal side contours
        if x in (5, 58):
            for y in range(fy, by + 1):
                cv.p(x, y, "steel", 0)
            continue

        for y in range(fy + 1, by + 1):
            if y == by:
                # Bottom dark recessed kick-plinth contour
                cv.p(x, y, "kuro", 0)
            elif y == by - 1:
                cv.p(x, y, "kuro", 1 if abs(nx) < 0.75 else 0)
            elif 22 <= x <= 41:
                # --- RECESSED VAULT-BLUE CENTER COMMAND BAY (x=22..41) ---
                if x in (22, 41):
                    # Polished vertical brass pilasters framing center bay!
                    cv.p(x, y, "brass", 4 if x == 22 else 2)
                elif x in (23, 40):
                    cv.p(x, y, "blue", 0)
                else:
                    if y == fy + 1:
                        cv.p(x, y, "blue", 0)  # Deep overhang shadow under brass bullnose
                    else:
                        cv.p(x, y, "blue", 2 if x < 33 else 1)
            else:
                # --- CURVED BRUSHED-STEEL WING PEDESTALS (Left x=6..21, Right x=42..57) ---
                # Cylindrical horizontal shading across each curved turret wing!
                if x < 22:
                    t = (x - 6) / 15.0  # 0..1 across left curved drum
                    sh = [2, 4, 5, 5, 4, 4, 3, 3][min(7, int(t * 8))]
                else:
                    t = (x - 42) / 15.0  # 0..1 across right curved drum
                    sh = [3, 4, 4, 3, 3, 2, 2, 1][min(7, int(t * 8))]
                if y == fy + 1:
                    sh = max(1, sh - 2)  # Crisp shadow directly below brass bullnose trim!
                cv.p(x, y, "steel", sh)

    # Art-deco horizontal chrome & brass louver trim bars wrapping around both curved wing drums!
    for x in range(8, 20):
        for ly in (22, 25):
            if ly < base_y_map[x] - 1:
                cv.p(x, ly, "steel", 6 if x < 15 else 5)
                cv.p(x, ly + 1, "steel", 1)
        cv.p(8, 22, "brass", 4)
        cv.p(8, 25, "brass", 4)
    for x in range(44, 56):
        for ly in (22, 25):
            if ly < base_y_map[x] - 1:
                cv.p(x, ly, "steel", 5 if x < 51 else 4)
                cv.p(x, ly + 1, "steel", 1)
        cv.p(55, 22, "brass", 3)
        cv.p(55, 25, "brass", 3)

    # Iconic Golden VAULT GEAR-COG EMBLEM in Center Bay (cx=31.5, cy=24.5, x=25..38, y=22..27)
    # Horizontal Vault wing bars: ═══☼═══
    cv.hline(25, 28, 24, "brass", 5)
    cv.hline(25, 28, 25, "brass", 3)
    cv.hline(35, 38, 24, "brass", 4)
    cv.hline(35, 38, 25, "brass", 2)
    # 6x6 Gear cog body (x=29..34, y=22..27) with gear teeth & Vault-blue center bore
    cv.rect_fill(30, 22, 33, 27, "brass", 4)
    cv.rect_fill(29, 23, 34, 26, "brass", 4)
    # Bright top-left sunlit gold teeth
    cv.p(30, 22, "brass", 5)
    cv.p(32, 22, "brass", 5)
    cv.p(29, 23, "brass", 5)
    cv.p(29, 25, "brass", 5)
    cv.p(34, 26, "brass", 2)
    cv.p(33, 27, "brass", 2)
    # Inner dark Vault-blue bore + central brass Vault numeral dot
    cv.rect_fill(30, 23, 33, 26, "blue", 0)
    cv.rect_fill(31, 24, 32, 25, "brass", 5)

    # 3B. Draw Unmistakable 3/4 Curved Kidney Desktop Surface & Brass Bullnose Rim (x=3..60)
    for x in range(3, 61):
        ty = top_y_map[x]
        fy = front_y_map[x]

        # Outer left/right rounded wing contour
        if x in (3, 60):
            for y in range(ty, fy + 1):
                cv.p(x, y, "steel", 0)
            continue

        # Rear contour of curved desktop
        cv.p(x, ty, "steel", 0)

        for y in range(ty + 1, fy + 1):
            if y == fy:
                # Continuous gleaming BRASS BULLNOSE TRIM MOLDING following the bow-front arc!
                if x < 14:
                    b_sh = 4
                elif x < 34:
                    b_sh = 5  # Brightest golden gleam across sunlit front-left bow!
                elif x < 50:
                    b_sh = 4
                else:
                    b_sh = 3
                cv.p(x, y, "brass", b_sh)
            elif y == fy - 1:
                # Brushed stainless front bevel just above brass trim
                cv.p(x, y, "steel", 6 if x < 34 else (5 if x < 50 else 4))
            elif y == ty + 1:
                # Sunlit rear brushed-steel rim
                cv.p(x, y, "steel", 5 if x < 42 else 4)
            else:
                # Inset Vault-Blue & Slate Command Blotter Inlay (x=15..48) vs Brushed Steel Wings!
                in_blotter = (15 <= x <= 48) and (ty + 2 <= y <= fy - 2)
                if in_blotter:
                    if x in (15, 48) or y == ty + 2:
                        cv.p(x, y, "brass" if y == ty + 2 and x % 4 == 0 else "blue", 3 if y == ty + 2 and x % 4 == 0 else 1)
                    else:
                        b_tone = 3 if (x + y < 48) else 2
                        cv.p(x, y, "tile" if (x + y) % 5 == 0 else "blue", b_tone)
                else:
                    # Smooth brushed-steel curved wing surface with diagonal sheen
                    sheen = 5 if (x < 22 and (x + y) % 4 != 0) else 4
                    if x > 48:
                        sheen = 4 if (x + y) % 3 == 0 else 3
                    cv.p(x, y, "steel", sheen)

    # Extra crisp specular glint along the brass bullnose curve
    for gx in (19, 20, 21, 26, 27):
        cv.p(gx, front_y_map[gx], "white", 5)

    # ==========================================================================
    # 4. HOODED GREEN-PHOSPHOR CRT TERMINAL & MECHANICAL KEYBOARD (x=17..32, y=3..17)
    # ==========================================================================
    # 4A. Cast-Steel Curved CRT Sun-Hood & 3/4 Top Shell (x=17..31, y=3..13)
    cv.hline(19, 29, 3, "steel", 0)
    cv.p(18, 4, "steel", 0)
    cv.hline(19, 29, 4, "steel", 6)
    cv.p(30, 4, "steel", 0)

    cv.p(17, 5, "steel", 0)
    cv.hline(18, 29, 5, "steel", 5)
    cv.p(30, 5, "steel", 3)
    cv.p(31, 5, "steel", 0)
    # Cooling louver slots on 3/4 top shell
    for vx in (20, 22, 26, 28):
        cv.p(vx, 5, "steel", 2)

    cv.p(17, 6, "steel", 0)
    cv.hline(18, 30, 6, "brass", 4)  # Retro brass brow trim over CRT hood!
    cv.p(31, 6, "steel", 0)

    # Recessed Green-Phosphor CRT Screen & Side Control Bezel (y=7..12)
    for y in range(7, 13):
        cv.p(17, y, "steel", 0)
        cv.p(18, y, "steel", 4 if y < 11 else 3)
        cv.p(30, y, "steel", 2)
        cv.p(31, y, "steel", 0)
        if y < 12:
            # Dark phosphor CRT glass (x=19..28) + right instrument strip (x=29)
            for x in range(19, 29):
                cv.p(x, y, "foliage", 0)
            cv.p(29, y, "kuro", 1)
        else:
            # Lower monitor chin bezel
            cv.hline(18, 30, 12, "steel", 2)

    # Crisp Glowing Green-Phosphor Vault-OS Text Lines & Cursor inside CRT (x=20..27, y=7..11)!
    # Header bar y=7
    cv.hline(20, 25, 7, "teal", 4)
    cv.p(20, 7, "white", 6)  # Top-left curved glass glint
    # Text line 1 (y=8)
    cv.hline(20, 27, 8, "foliage", 6)
    cv.p(24, 8, "foliage", 0)  # Word break!
    # Text line 2 (y=9)
    cv.hline(20, 24, 9, "foliage", 5)
    # Prompt + active blinking block cursor (y=10)
    cv.p(20, 10, "white", 6)
    cv.p(22, 10, "foliage", 6)
    cv.p(23, 10, "white", 6)
    # Right bezel tuning knob & power LED (x=29)
    cv.p(29, 8, "brass", 5)
    cv.p(29, 10, "green", 5)
    # Monitor swivel neck base (y=13)
    cv.hline(19, 29, 13, "steel", 0)
    cv.hline(21, 27, 13, "steel", 2)

    # 4B. Chunky 3/4 Mechanical Keyboard in front of CRT (x=19..32, y=14..17)
    cv.hline(20, 31, 14, "steel", 0)
    # Row 1 of staggered mechanical keycaps (y=15)
    cv.p(19, 15, "steel", 0)
    cv.p(20, 15, "red", 4)  # Iconic red ESC key!
    for kx in range(21, 31):
        cv.p(kx, 15, "white" if kx % 2 == 1 else "coolwhite", 6 if kx % 2 == 1 else 4)
    cv.p(31, 15, "steel", 3)
    cv.p(32, 15, "steel", 0)
    # Row 2 + spacebar (y=16)
    cv.p(19, 16, "steel", 0)
    cv.p(20, 16, "coolwhite", 4)
    cv.p(21, 16, "white", 5)
    cv.p(22, 16, "coolwhite", 3)
    cv.hline(23, 28, 16, "white", 6)  # Bright spacebar!
    cv.p(29, 16, "coolwhite", 4)
    cv.p(30, 16, "white", 5)
    cv.p(31, 16, "steel", 2)
    cv.p(32, 16, "steel", 0)
    # Keyboard front wedge lip (y=17)
    cv.hline(19, 32, 17, "steel", 1)

    # ==========================================================================
    # 5. LEFT WING: RED EMERGENCY LOCKDOWN BUTTON UNDER FLIP-GUARD (x=8..15, y=9..15)
    # ==========================================================================
    # Hinged translucent raised safety flip-cover (x=9..14, y=9..11)
    cv.hline(10, 13, 9, "glass", 4)
    cv.p(9, 10, "glass", 5)
    cv.p(10, 10, "white", 6)
    cv.p(11, 10, "glass", 6)
    cv.p(12, 10, "glass", 5)
    cv.p(13, 10, "glass", 4)
    cv.p(14, 10, "glass", 2)
    cv.p(9, 11, "brass", 4)   # Left brass hinge pin
    cv.p(14, 11, "brass", 3)  # Right brass hinge pin

    # Hazard yellow/black rectangular lockdown collar base (x=8..15, y=12..15)
    cv.rect_outline(8, 12, 15, 15, "kuro", 0)
    for x in range(9, 15):
        cv.p(x, 12, "brass" if x % 2 == 0 else "kuro", 4 if x % 2 == 0 else 1)
        cv.p(x, 15, "brass" if x % 2 == 1 else "kuro", 4 if x % 2 == 1 else 1)

    # Glowing Bright Red Mushroom Lockdown Button inside guard (x=10..13, y=12..14)
    cv.rect_fill(10, 12, 13, 14, "red", 4)
    cv.p(10, 12, "red", 5)
    cv.p(11, 12, "white", 5)  # Glossy red dome highlight!
    cv.p(13, 14, "red", 2)

    # ==========================================================================
    # 6. RIGHT WING: CLASSIFIED FOLDERS, VAULT INTERCOM & BRASS NAMEPLATE (x=35..56)
    # ==========================================================================
    # Stack of Vault-Tec blue binder & manila classified dossier on blotter (x=35..42, y=11..15)
    cv.rect_fill(35, 12, 41, 15, "blue", 4)
    cv.hline(35, 41, 15, "blue", 1)
    cv.rect_fill(36, 11, 42, 14, "cream", 5)
    cv.hline(36, 42, 11, "white", 6)
    cv.hline(37, 40, 12, "red", 3)  # Red "TOP SECRET" stamp bar!
    cv.p(42, 14, "tan", 2)

    # Retro-Futuristic Vault Intercom & Gooseneck Mic (x=44..52, y=6..14)
    # Slanted brushed-steel speaker console box (x=45..52, y=9..13)
    cv.hline(46, 51, 9, "steel", 0)
    cv.p(45, 10, "steel", 0)
    cv.hline(46, 51, 10, "steel", 5)
    cv.p(52, 10, "steel", 0)
    for y in (11, 12):
        cv.p(45, y, "steel", 0)
        cv.p(46, y, "steel", 4)
        # Speaker grille slots + talk LED
        cv.p(47, y, "kuro", 1)
        cv.p(48, y, "steel", 4)
        cv.p(49, y, "kuro", 1)
        cv.p(50, y, "green" if y == 11 else "brass", 4)
        cv.p(51, y, "steel", 2)
        cv.p(52, y, "steel", 0)
    cv.hline(45, 52, 13, "steel", 0)

    # Gooseneck chrome microphone stalk arcing up-left from intercom (x=43..46, y=6..10)
    cv.p(46, 9, "steel", 5)
    cv.p(46, 8, "steel", 5)
    cv.p(45, 7, "coolwhite", 5)
    cv.p(44, 6, "coolwhite", 5)
    cv.p(43, 6, "kuro", 2)  # Foam/mesh mic capsule head!
    cv.p(43, 7, "kuro", 0)

    # Polished 3/4 Triangular Brass "OVERSEER" Desk Nameplate (x=44..54, y=14..17)
    cv.hline(45, 53, 14, "brass", 0)
    cv.p(44, 15, "brass", 0)
    cv.hline(45, 53, 15, "brass", 5)  # Gleaming sunlit brass top bevel
    cv.p(54, 15, "brass", 0)

    cv.p(44, 16, "brass", 0)
    cv.p(45, 16, "brass", 4)
    # Crisp dark engraved "OVERSEER" nameplate lettering bar (x=46..52, y=16)
    for nx_p in range(46, 53):
        cv.p(nx_p, 16, "brass" if nx_p == 49 else "wood", 4 if nx_p == 49 else 0)
    cv.p(53, 16, "brass", 3)
    cv.p(54, 16, "brass", 0)
    cv.hline(44, 54, 17, "brass", 1)

    return cv


# ==============================================================================
# BATCH RUNNER & STRICT MECHANICAL VALIDATION
# ==============================================================================
SPRITE_BUILDERS = [
    ("wl-w12-in-water-filter-rig.png", (48, 48), build_water_filter_rig),
    ("wl-w12-in-medbay-cot.png", (48, 32), build_medbay_cot),
    ("wl-w12-in-ammo-crate-stack.png", (48, 32), build_ammo_crate_stack),
    ("wl-w12-in-vault-overseer-desk.png", (64, 32), build_vault_overseer_desk),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate Wasteland-Ruins Bunker & Vault Interiors C (4 Gold Standard sprites)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Output staging directory for 1x PNGs.",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE,
        help="Locked palette JSON path.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[G47] Generating {len(SPRITE_BUILDERS)} Gold Standard sprites -> {args.out_dir}")
    for filename, expected_size, builder_fn in SPRITE_BUILDERS:
        canvas = builder_fn(pal)
        if (canvas.w, canvas.h) != expected_size:
            raise AssertionError(
                f"{filename}: expected {expected_size}, got {(canvas.w, canvas.h)}"
            )
        stats = canvas.verify_strict(filename)
        out_path = args.out_dir / filename
        canvas.img.save(out_path, format="PNG")
        print(
            f"  OK {filename:<34} {canvas.w}x{canvas.h}px  "
            f"opaque={stats['opaque']:<4} pv={stats['pv']} av={stats['av']} black={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
