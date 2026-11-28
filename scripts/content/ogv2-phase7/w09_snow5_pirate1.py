#!/usr/bin/env python3
"""OGv2 Phase 7 Worker P7-09 — 5 Northern Snow Props & 1 Pirate Isles Tavern (Pure 1-Pass).

Generates 5 `snow_north` outdoor props + 1 `pirate_isles` 3/4 architectural building
strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255,
pv=0, av=0, pure_black=0, zero English/Latin letters or numerals):
  1. sn-ogv2-husky-dogsled.png          (64x32,  4x2) — Northern ash-wood expedition dogsled
  2. sn-ogv2-ice-fishing-hole-tent.png  (48x32,  3x2) — Ice fishing hole w/ hide windbreak, rod, stool & fish bucket
  3. sn-ogv2-aurora-runestone-shrine.png(48x48,  3x3) — Snow-dusted granite runestone w/ aurora sigils & pine offerings
  4. sn-ogv2-hot-spring-snow-tub.png    (64x48,  4x3) — Steaming cedar-plank hot-spring bath ringed w/ snowy boulders
  5. sn-ogv2-mammoth-fur-drying-rack.png(48x32,  3x2) — Camp timber A-frame rack w/ shaggy winter pelts & smoked salmon
  6. pi-ogv2-bld-smuggler-tavern.png    (112x96, 7x6) — Pirate cove 2-story shipwreck-timber tavern w/ inverted hull roof (dx=3)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Craft & Material Helpers
# ---------------------------------------------------------------------------


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def draw_snow_cushion(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1
) -> None:
    """Sculpted 3/4 snow drift cushion with cool blue-slate shadow rim and sunlit white crest."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                h = _hash2(x, y, seed)
                if d2 > 0.82:
                    c = rc("coolwhite", 0 if ny > 0.2 else 1)
                elif ny > 0.35 or nx > 0.45:
                    c = rc("coolwhite", 2 if (h & 3) == 0 else 3)
                elif ny < -0.15 and nx < 0.25:
                    c = rc("white", 6 if (h & 1) == 0 else 5)
                else:
                    c = rc("coolwhite", 4 if (h & 3) == 0 else 5)
                cv.px(x, y, c)


def draw_pine_sprig(cv: Canvas, cx: int, cy: int, rad: int, snow: bool = True, seed: int = 5) -> None:
    """Layered evergreen northern spruce/pine bough cluster with optional frost tips."""
    for dy in range(-rad + 1, rad):
        for dx in range(-rad - 1, rad + 2):
            dist = abs(dx) * 0.75 + abs(dy) * 1.05
            if dist <= rad + ((_hash2(cx + dx, cy + dy, seed) & 1) * 0.5):
                h = _hash2(cx + dx, cy + dy, seed + 17)
                if dy >= rad - 2 or dx >= rad:
                    c = rc("foliage", 0 if (h & 1) else 1)
                elif dy < 0 and dx <= 0:
                    c = rc("foliage", 4 if (h & 3) == 0 else 3)
                else:
                    c = rc("foliage", 2 if (h & 1) else 3)
                cv.px(cx + dx, cy + dy, c)
    if snow:
        cv.px(cx - 1, cy - rad + 2, rc("white", 6))
        cv.px(cx, cy - rad + 2, rc("coolwhite", 4))
        cv.px(cx + 1, cy - rad + 3, rc("coolwhite", 3))


def draw_barrel_34(cv: Canvas, x0: int, y0: int, w: int, h: int, horizontal: bool = False) -> None:
    """3/4 oak rum barrel (standing or horizontal on chocks) with iron hoops and stave shading."""
    if not horizontal:
        cx = x0 + (w - 1) / 2.0
        top_ry = max(2.2, w * 0.24)
        # Ground shadow
        cv.ellipse(cx + 1.0, y0 + h - 1.2, w * 0.52, 2.0, rc("ink", 0))
        # Barrel body
        for y in range(int(y0 + top_ry), y0 + h - 1):
            bulge = 1.0 if (y0 + top_ry + 2 <= y <= y0 + h - 4) else 0.0
            xa = int(x0 - bulge * 0.5)
            xb = int(x0 + w - 1 + bulge * 0.5)
            is_hoop = y in (int(y0 + top_ry) + 2, y0 + h - 4)
            for x in range(xa, xb + 1):
                rel = (x - xa) / max(1, xb - xa)
                if x in (xa, xb) or y == y0 + h - 2:
                    c = rc("darkwood", 0)
                elif is_hoop:
                    c = rc("steel", 3 if rel < 0.35 else (2 if rel < 0.7 else 1))
                else:
                    stave = ((x - x0) % 3 == 0)
                    if rel < 0.25:
                        c = rc("cedar", 4 if not stave else 3)
                    elif rel < 0.55:
                        c = rc("cedar", 5 if not stave else 4)
                    elif rel < 0.8:
                        c = rc("wood", 4 if not stave else 3)
                    else:
                        c = rc("wood", 2)
                cv.px(x, y, c)
        # 3/4 Elliptical barrel head (top plane!)
        tcy = y0 + top_ry
        rx = w * 0.5
        for y in range(int(tcy - top_ry - 1), int(tcy + top_ry + 2)):
            for x in range(x0 - 1, x0 + w + 1):
                d = ((x - cx) / rx) ** 2 + ((y - tcy) / top_ry) ** 2
                if d <= 1.05:
                    if d > 0.72:
                        c = rc("darkwood", 1 if y < tcy else 2)
                    elif d > 0.52:
                        c = rc("steel", 3 if y < tcy else 2)
                    else:
                        c = rc("cedar", 5 if (x + y) % 3 != 0 else 4)
                    cv.px(x, y, c)
        # Dark oak bung plug on top plane
        cv.px(int(cx) + 1, int(tcy), rc("darkwood", 1))
    else:
        # Horizontal rum cask facing right-front
        cv.rect(x0 + 1, y0 + h - 1, x0 + w, y0 + h, rc("ink", 0))
        for y in range(y0, y0 + h - 1):
            rel_y = (y - y0) / max(1, h - 2)
            for x in range(x0, x0 + w - 2):
                is_hoop = x in (x0 + 2, x0 + w - 5)
                if y in (y0, y0 + h - 2) or x == x0:
                    c = rc("darkwood", 0)
                elif is_hoop:
                    c = rc("steel", 4 if rel_y < 0.4 else (2 if rel_y < 0.75 else 1))
                else:
                    if rel_y < 0.35:
                        c = rc("cedar", 5 if (y % 2 == 0) else 4)
                    elif rel_y < 0.7:
                        c = rc("cedar", 3)
                    else:
                        c = rc("wood", 2)
                cv.px(x, y, c)
        # Right circular/oval front cask head + brass spigot
        hcx = x0 + w - 3.0
        hcy = y0 + (h - 2) / 2.0
        ry = (h - 1) * 0.48
        for y in range(y0, y0 + h - 1):
            for x in range(x0 + w - 5, x0 + w):
                d = ((x - hcx) / 2.3) ** 2 + ((y - hcy) / ry) ** 2
                if d <= 1.08:
                    c = rc("darkwood", 0) if d > 0.72 else rc("cedar", 4 if y < hcy else 3)
                    cv.px(x, y, c)
        cv.px(x0 + w - 2, int(hcy) + 1, rc("yellow", 4))
        cv.px(x0 + w - 1, int(hcy) + 1, rc("yellow", 3))


# ---------------------------------------------------------------------------
# 1. sn-ogv2-husky-dogsled.png (64x32, 4x2 tiles)
# ---------------------------------------------------------------------------


def make_sn_husky_dogsled() -> Canvas:
    """Northern ash-wood expedition dogsled on curved runners loaded w/ pelts, lantern, axes & harness."""
    cv = Canvas(64, 32)

    # Compact snow patches under runners & harness coil
    draw_snow_cushion(cv, 15.0, 27.5, 10.5, 2.8, seed=11)
    draw_snow_cushion(cv, 36.0, 27.5, 12.0, 2.8, seed=12)
    draw_snow_cushion(cv, 54.0, 24.5, 7.5, 3.8, seed=13)

    # Contact shadow beneath runners & cargo frame
    cv.hline(7, 47, 29, rc("ink", 0))
    cv.hline(9, 49, 30, rc("coolwhite", 0))
    cv.hline(48, 59, 27, rc("ink", 0))

    # --- Far (North) Ash-Wood Runner & Brush-Bow (visible in 3/4 depth) ---
    cv.hline(6, 44, 21, rc("wood", 2))
    cv.hline(6, 44, 22, rc("darkwood", 1))
    # Far curved front prow rising from (44,21) up to brush-bow (49,11)
    far_curve = [(44, 20), (46, 19), (47, 17), (48, 15), (49, 13), (48, 11), (46, 10)]
    for x, y in far_curve:
        cv.px(x, y, rc("cedar", 3))
        cv.px(x + 1, y, rc("darkwood", 1))

    # --- Rear Musher Handlebar & Stanchion Arch (x=3..10, y=4..27) ---
    # Far handlebar upright (x=7..8, y=4..21)
    cv.vline(7, 5, 21, rc("cedar", 3))
    cv.vline(8, 5, 21, rc("darkwood", 2))
    # Near handlebar upright (x=4..5, y=6..27) curving back at top
    cv.vline(4, 8, 27, rc("darkwood", 1))
    cv.vline(5, 7, 27, rc("cream", 4))
    cv.vline(6, 8, 26, rc("cedar", 3))
    # Top 3/4 handlebar cross-grip wrapped in dark rawhide
    cv.line(4, 7, 8, 4, rc("darkwood", 2))
    cv.line(5, 7, 9, 4, rc("cha", 4))
    cv.px(3, 8, rc("cream", 5))
    # Iron snow-brake claw between rear uprights
    cv.vline(7, 22, 27, rc("steel", 2))
    cv.px(6, 27, rc("steel", 4))
    cv.px(7, 28, rc("steel", 1))

    # --- 3/4 Ash-Wood Slatted Basket Bed (Top Plane y=8..19, x=7..46) ---
    # Basket floor slats & far rail
    for y in range(9, 19):
        for x in range(8, 46):
            if y == 9:
                c = rc("darkwood", 1)
            elif y == 10:
                c = rc("cream", 5 if x % 4 != 0 else 3)
            elif y == 18:
                c = rc("cream", 4)
            else:
                c = rc("cedar", 4 if (x + y) % 3 != 0 else 3)
            cv.px(x, y, c)

    # Front curved ash-wood brush-bow bumper (3/4 arc connecting far prow to near prow)
    bow_pts = [
        (45, 10), (47, 11), (49, 12), (50, 14), (50, 16), (49, 18), (47, 19), (45, 19)
    ]
    for x, y in bow_pts:
        cv.px(x, y, rc("cream", 5))
        cv.px(x + 1, y, rc("darkwood", 1))
        cv.px(x, y + 1, rc("cedar", 3))

    # --- Thick Shaggy Furry Pelts & Expedition Cargo Bundle (x=9..42, y=5..19) ---
    # Rear crimson wool expedition roll (x=9..16, y=6..18)
    for y in range(6, 18):
        for x in range(9, 17):
            if x == 9 or y in (6, 17):
                c = rc("maple", 1)
            elif y <= 9:
                c = rc("red", 4 if (x + y) % 2 == 0 else 5)
            elif y <= 14:
                c = rc("red", 3)
            else:
                c = rc("maple", 2)
            cv.px(x, y, c)
    # Leather cinch strap & brass buckle on wool roll
    cv.vline(13, 6, 17, rc("darkwood", 2))
    cv.px(13, 11, rc("yellow", 4))

    # Heaped shaggy brown bear/caribou pelt + frosty white wolf pelt (x=15..41, y=5..19)
    for y in range(5, 19):
        for x in range(15, 42):
            # Organic rounded mound silhouette
            top_lim = 5 + int(abs(x - 27) * 0.18) + (_hash2(x, 0, 31) & 1)
            bot_lim = 18 + ((_hash2(x, 1, 33) & 1) if 18 <= x <= 37 else 0)
            if y < top_lim or y > bot_lim:
                continue
            h = _hash2(x, y, 41)
            # Frosty silver-white wolf pelt layered over right half (x=28..40)
            is_white_pelt = (x >= 28 and y <= 16 and (x + (h & 1)) >= 29)
            if y == top_lim:
                c = rc("coolwhite", 2) if is_white_pelt else rc("darkwood", 2)
            elif y == bot_lim:
                c = rc("coolwhite", 1) if is_white_pelt else rc("darkwood", 1)
            elif is_white_pelt:
                if y <= top_lim + 4:
                    c = rc("white", 6 if (h & 3) != 0 else 5)
                elif y <= 13:
                    c = rc("coolwhite", 4 if (h & 1) else 3)
                else:
                    c = rc("coolwhite", 2)
            else:
                # Rich shaggy brown-russet winter fur tufts
                if y <= top_lim + 3:
                    c = rc("cha", 6 if (h & 3) == 0 else 5)
                elif y <= 13:
                    c = rc("cha", 4 if (h & 1) else 3)
                else:
                    c = rc("wood", 2 if (h & 1) else 3)
            cv.px(x, y, c)

    # Criss-cross rawhide lashing cords over pelts
    cv.line(18, 6, 26, 18, rc("darkwood", 2))
    cv.line(26, 6, 18, 18, rc("straw", 3))
    cv.line(31, 6, 38, 17, rc("darkwood", 2))
    cv.line(38, 7, 30, 17, rc("straw", 4))

    # --- Crossed Steel Ice Axes Strapped on Top Plane (x=17..37, y=8..14) ---
    # Shaft 1
    cv.line(18, 12, 34, 9, rc("floorwood", 4))
    cv.line(18, 13, 34, 10, rc("wood", 2))
    # Curved steel pick & adze head at x=33..37, y=7..12
    cv.line(33, 7, 37, 11, rc("steel", 5))
    cv.px(34, 7, rc("steel", 6))
    cv.px(37, 12, rc("steel", 3))
    cv.px(32, 8, rc("steel", 4))
    # Steel spike ferrule at left end
    cv.px(17, 12, rc("steel", 5))
    # Second ice axe parallel below
    cv.line(20, 15, 35, 13, rc("floorwood", 5))
    cv.line(34, 11, 37, 15, rc("steel", 5))
    cv.px(35, 11, rc("steel", 6))

    # --- Near (South) Side Rail, Stanchions & Curved Iron-Shod Runner ---
    # Near ash-wood top side rail (y=18..19, x=6..46)
    cv.hline(6, 46, 18, rc("cream", 5))
    cv.hline(6, 46, 19, rc("cedar", 3))
    cv.hline(6, 45, 20, rc("darkwood", 1))
    # Vertical ash-wood stanchions with rawhide bindings
    for sx in (11, 20, 29, 38):
        cv.vline(sx, 20, 26, rc("cream", 4))
        cv.vline(sx + 1, 20, 26, rc("darkwood", 1))
        cv.px(sx, 20, rc("straw", 4))
        cv.px(sx, 26, rc("straw", 3))

    # Near bottom runner (y=26..28, x=4..45) + sweeping front prow curve up to bow!
    cv.hline(4, 44, 26, rc("cream", 5))
    cv.hline(4, 45, 27, rc("cedar", 3))
    cv.hline(4, 45, 28, rc("steel", 2))  # iron runner shoe!
    near_curve = [
        (45, 26), (47, 25), (49, 24), (50, 22), (51, 20), (51, 18), (50, 16), (48, 15)
    ]
    for x, y in near_curve:
        cv.px(x, y, rc("cream", 5))
        cv.px(x, y + 1, rc("cedar", 3))
        cv.px(x + 1, y + 1, rc("steel", 2))

    # --- Glowing Brass Expedition Lantern on Front Post (x=41..46, y=12..21) ---
    cv.px(43, 12, rc("yellow", 4))  # hanging ring
    cv.hline(42, 45, 13, rc("yellow", 3))  # brass cap
    cv.hline(41, 46, 14, rc("yellow", 4))
    # Warm glowing glass globe
    for y in range(15, 19):
        cv.px(41, y, rc("darkwood", 1))
        cv.px(46, y, rc("darkwood", 1))
        for x in range(42, 46):
            cv.px(x, y, rc("yellow", 5 if (x in (43, 44) and y in (16, 17)) else 4))
    cv.px(43, 16, rc("white", 6))
    cv.px(44, 17, rc("orange", 4))
    cv.hline(41, 46, 19, rc("yellow", 3))  # brass base fount
    cv.hline(42, 45, 20, rc("orange", 2))

    # --- Coiled Leather & Hemp Dog-Team Harness Lines (x=48..60, y=19..27) ---
    # Taut lead line from sled bow to ground coil
    cv.line(50, 19, 53, 22, rc("straw", 4))
    cv.line(50, 20, 53, 23, rc("darkwood", 2))
    # Nested elliptical rope & leather harness coils on snow
    for rx, ry, col in [(6.0, 3.2, rc("darkwood", 1)), (5.2, 2.6, rc("straw", 4)), (4.0, 1.9, rc("cream", 4)), (2.8, 1.2, rc("darkwood", 2))]:
        for deg in range(0, 360, 8):
            rad = math.radians(deg)
            px = int(round(55.0 + rx * math.cos(rad)))
            py = int(round(23.5 + ry * math.sin(rad)))
            cv.px(px, py, col)
    # Padded leather dog-collar harness yokes & brass snap swivels
    cv.line(52, 21, 58, 20, rc("red", 3))
    cv.px(59, 20, rc("yellow", 5))
    cv.px(60, 21, rc("yellow", 4))
    cv.px(57, 25, rc("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 2. sn-ogv2-ice-fishing-hole-tent.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------


def make_sn_ice_fishing_hole_tent() -> Canvas:
    """Round blue-water ice fishing hole cut into snow rim w/ hide windbreak, rod, stool & fish bucket."""
    cv = Canvas(48, 32)

    # --- Broad Snow & Ice Shelf Base ---
    draw_snow_cushion(cv, 29.0, 22.0, 16.5, 8.2, seed=21)
    draw_snow_cushion(cv, 13.0, 19.0, 11.0, 7.5, seed=22)

    # --- Back-Left Curved Hide Windbreak Shelter (x=2..27, y=2..21) ---
    # Ground shadow behind/right of shelter
    cv.hline(4, 26, 20, rc("ink", 0))
    # Semi-dome 3/4 hide tent body: top snow-dusted roof plane (y=2..10) + open SE interior + hide skirt
    for y in range(2, 20):
        for x in range(2, 27):
            # Outer dome boundary
            nx = (x - 14.0) / 12.2
            ny = (y - 13.5) / 11.5
            if nx * nx + ny * ny > 1.04 and y < 14:
                continue
            if y >= 14 and (x < 3 or x > 25):
                continue
            if y >= 18 and x > 20:
                continue

            # Open south-east mouth cavity (x=9..23, y=10..19)
            in_mouth = (9 <= x <= 23 and y >= 10 and ((x - 16.0) / 7.5) ** 2 + ((y - 16.5) / 6.8) ** 2 <= 1.0)
            h = _hash2(x, y, 52)

            if in_mouth:
                # Warm dark interior hide shadow + crossed spruce support poles
                if x in (11, 18) or y == 18:
                    c = rc("wood", 2)
                elif y <= 12:
                    c = rc("ink", 0)
                else:
                    c = rc("darkwood", 1 if (h & 1) else 0)
            else:
                # Outer stretched caribou hide + thick snow cap on top 3/4 roof plane (y=2..8)
                on_border = (
                    x in (2, 3, 25)
                    or y == 2
                    or (y < 14 and nx * nx + ny * ny > 0.84)
                )
                is_rib_seam = ((x + y // 2) % 6 == 0)
                snow_line = 7 + int((x - 14) * 0.08) + (h & 1)
                if on_border:
                    c = rc("coolwhite", 1) if y <= snow_line else rc("darkwood", 1)
                elif y <= snow_line:
                    c = rc("white", 6 if (y <= 5 and x < 18) else 5) if (h & 3) != 0 else rc("coolwhite", 4)
                elif y == snow_line + 1:
                    c = rc("coolwhite", 3)
                elif is_rib_seam:
                    c = rc("darkwood", 2)
                else:
                    # Tanned caribou hide panels
                    if x < 11:
                        c = rc("cha", 5 if (h & 3) == 0 else 4)
                    elif x < 19:
                        c = rc("cha", 4 if (h & 1) else 3)
                    else:
                        c = rc("wood", 3 if (h & 1) else 2)
            cv.px(x, y, c)

    # Spruce ridge pole tips poking from windbreak apex & lashed front guy-post
    cv.line(13, 1, 16, 3, rc("cedar", 4))
    cv.line(16, 1, 13, 3, rc("wood", 3))
    cv.vline(24, 9, 19, rc("cedar", 4))
    cv.vline(25, 9, 19, rc("darkwood", 1))
    cv.px(24, 10, rc("straw", 4))

    # --- 3/4 Round Blue-Water Ice Fishing Hole (cx=32.5, cy=22.5) ---
    hcx, hcy = 32.5, 22.5
    # Raised chipped snow/ice berm around hole
    for y in range(15, 30):
        for x in range(21, 45):
            d = ((x - hcx) / 10.8) ** 2 + ((y - hcy) / 6.6) ** 2
            if 0.56 < d <= 1.08:
                h = _hash2(x, y, 61)
                if d > 0.90:
                    c = rc("coolwhite", 1 if y > hcy else 2)
                elif y < hcy:
                    c = rc("white", 6 if (h & 1) == 0 else 5)
                else:
                    c = rc("coolwhite", 4 if (h & 1) == 0 else 3)
                cv.px(x, y, c)

    # Cut ice interior: north vertical ice-thickness cliff (y=17..20) + deep arctic blue water!
    for y in range(17, 28):
        for x in range(24, 42):
            d = ((x - hcx) / 8.0) ** 2 + ((y - hcy) / 4.8) ** 2
            if d <= 1.0:
                if d > 0.84:
                    c = rc("glass", 3 if y >= hcy else 2)
                elif y <= 19 and ((x - hcx) / 7.5) ** 2 + ((y - (hcy + 1.8)) / 4.2) ** 2 > 0.85:
                    # Translucent cyan-white cut ice thickness wall visible on north lip!
                    c = rc("glass", 6 if (x + y) % 2 == 0 else 5)
                else:
                    # Deep arctic water gradient + concentric bobber ripple
                    wd = math.hypot((x - 31.5) * 0.8, (y - 23.0) * 1.35)
                    if 2.3 <= wd <= 3.1:
                        c = rc("glass", 5)
                    elif wd < 1.5:
                        c = rc("blue", 3)
                    elif y < 22:
                        c = rc("navy", 1)
                    elif y < 25:
                        c = rc("blue", 1 if (x + y) % 3 else 2)
                    else:
                        c = rc("glass", 3)
                cv.px(x, y, c)

    # Ice auger / chisel lying on snow mound at top-right (x=35..45, y=11..16)
    cv.line(35, 15, 42, 12, rc("wood", 3))
    cv.line(42, 12, 45, 11, rc("steel", 5))
    cv.px(45, 12, rc("steel", 3))

    # --- Wooden Camp Stool (x=12..19, y=16..25) ---
    cv.hline(13, 19, 25, rc("ink", 0))
    # Angled wooden legs
    cv.line(13, 19, 12, 24, rc("darkwood", 1))
    cv.line(14, 19, 13, 24, rc("wood", 4))
    cv.line(18, 19, 19, 24, rc("darkwood", 1))
    cv.line(17, 19, 18, 24, rc("wood", 3))
    cv.vline(15, 19, 23, rc("darkwood", 2))
    # 3/4 Oval fur-padded wooden seat top plane (y=16..19)
    cv.ellipse(15.5, 17.5, 3.8, 1.8, rc("darkwood", 1))
    cv.ellipse(15.5, 17.2, 3.2, 1.3, rc("cedar", 5))
    cv.hline(14, 17, 17, rc("cream", 5))

    # --- Propped Ice-Fishing Rod, Forked Stick & Red/White Bobber ---
    # Forked stick rest in snow (x=21, y=18..24)
    cv.vline(21, 19, 24, rc("wood", 2))
    cv.px(20, 18, rc("wood", 3))
    cv.px(22, 18, rc("wood", 3))
    # Cork butt on snow/stool -> slender rod tip over hole (x=17..31, y=19..14)
    cv.line(17, 20, 20, 19, rc("cedar", 4))
    cv.px(19, 20, rc("steel", 4))  # brass/steel reel
    cv.line(20, 19, 31, 14, rc("floorwood", 5))
    cv.px(31, 14, rc("red", 4))  # rod tip guide
    # Vertical fishing line dropping to bobber at (31, 22)
    for ly in range(15, 22, 2):
        cv.px(31, ly, rc("coolwhite", 5))
    cv.px(31, 22, rc("white", 6))
    cv.px(31, 23, rc("red", 4))
    cv.px(32, 23, rc("red", 3))

    # --- Stave Bucket Brimming with Silver Arctic Fish (x=3..12, y=19..30) ---
    cv.ellipse(8.0, 29.5, 4.8, 1.5, rc("ink", 0))
    # Wooden bucket body (x=4..11, y=22..29)
    for y in range(22, 30):
        for x in range(4, 12):
            if x in (4, 11) or y == 29:
                c = rc("darkwood", 1)
            elif y in (24, 27):
                c = rc("steel", 3 if x < 8 else 2)
            else:
                c = rc("cedar", 5 if x in (6, 7) else (4 if x < 9 else 3))
            cv.px(x, y, c)
    # 3/4 Elliptical bucket rim + crushed ice bed
    cv.ellipse(7.5, 21.5, 4.0, 1.6, rc("darkwood", 1))
    cv.ellipse(7.5, 21.5, 3.2, 1.0, rc("coolwhite", 4))
    # Two gleaming silver fish sticking out of bucket (tails & dorsal sheen!)
    # Fish 1 leaning left-up (x=4..7, y=18..22)
    cv.line(6, 21, 5, 19, rc("steel", 6))
    cv.line(7, 21, 6, 19, rc("teal", 3))
    cv.px(4, 18, rc("steel", 5))  # forked tail fin
    cv.px(6, 18, rc("steel", 4))
    # Fish 2 head/body leaning right-up (x=8..11, y=18..22)
    cv.line(8, 21, 10, 19, rc("steel", 6))
    cv.line(9, 21, 10, 20, rc("coolwhite", 5))
    cv.px(10, 18, rc("teal", 4))
    cv.px(11, 19, rc("steel", 4))
    cv.px(10, 19, rc("ink", 0))  # tiny fish eye dot

    return cv


# ---------------------------------------------------------------------------
# 3. sn-ogv2-aurora-runestone-shrine.png (48x48, 3x3 tiles)
# ---------------------------------------------------------------------------


def make_sn_aurora_runestone_shrine() -> Canvas:
    """Snow-dusted ancient northern granite runestone etched w/ glowing cyan-emerald aurora sigils."""
    cv = Canvas(48, 48)

    # Outer snow drift cushions around shrine plinth
    draw_snow_cushion(cv, 24.0, 38.0, 19.5, 7.5, seed=31)
    draw_snow_cushion(cv, 11.0, 35.0, 8.0, 4.5, seed=32)
    draw_snow_cushion(cv, 37.0, 36.0, 8.0, 4.5, seed=33)

    # Ground contact shadow under stepped stone pedestal
    cv.hline(8, 41, 44, rc("ink", 0))
    cv.hline(10, 42, 45, rc("coolwhite", 0))

    # --- 3/4 Stepped Ancient Granite Shrine Plinth (x=7..40, y=28..43) ---
    # Top flat flagstone platform plane (y=28..36, x=8..39)
    for y in range(28, 37):
        inset = max(0, (31 - y) * 2)
        xa, xb = 8 + inset, 39 - inset
        for x in range(xa, xb + 1):
            h = _hash2(x, y, 71)
            if x in (xa, xb) or y == 28:
                c = rc("kuro", 1)
            elif y == 36:
                c = rc("ibushi", 5)  # sunlit top front lip
            elif (x - 8) % 8 == 0 or y == 32:
                c = rc("ibushi", 2)  # flagstone joint
            else:
                c = rc("ibushi", 4 if (h & 3) != 0 else 3)
            cv.px(x, y, c)

    # Vertical chiseled stone riser blocks (y=37..43, x=8..39)
    for y in range(37, 44):
        for x in range(8, 40):
            h = _hash2(x, y, 72)
            is_joint = (y == 40 and x % 2 == 0) or ((x + (3 if y >= 40 else 0)) % 8 == 0)
            if x in (8, 39) or y == 43:
                c = rc("kuro", 0)
            elif x >= 35:
                c = rc("kuro", 2 if not is_joint else 1)  # shaded east riser
            elif is_joint:
                c = rc("kuro", 1)
            else:
                c = rc("ibushi", 3 if y < 40 else 2) if (h & 3) != 0 else rc("kawara", 3)
            cv.px(x, y, c)

    # Subtle cyan-emerald aurora bounce-light cast onto snow/stone in front of monolith!
    for y in range(32, 36):
        for x in range(18, 30):
            if ((x - 23.5) / 6.0) ** 2 + ((y - 33.5) / 2.2) ** 2 <= 1.0:
                cv.px(x, y, rc("teal", 5 if y == 33 else 4))

    # --- Towering Tapered Northern Granite Runestone Monolith (x=14..33, y=2..33) ---
    # Shadow cast by monolith onto plinth right-back
    cv.rect(31, 29, 36, 33, rc("kuro", 1))

    for y in range(3, 34):
        # Tapered silhouette narrower near crown
        taper = max(0, (14 - y) // 3)
        xa = 14 + taper
        xb_front = 30 - taper
        xb_side = min(33, xb_front + 3)  # 3px east 3/4 thickness plane!
        for x in range(xa, xb_side + 1):
            h = _hash2(x, y, 77)
            if x == xa or x == xb_side or y == 33:
                c = rc("kuro", 0)
            elif x > xb_front:
                # Shaded east 3/4 thickness slab face
                c = rc("kuro", 2 if (h & 3) != 0 else 1)
            elif x == xb_front:
                c = rc("ibushi", 4 if y < 18 else 3)  # crisp front-east arris bevel
            elif x == xa + 1:
                c = rc("ibushi", 5)  # sunlit west bevel highlight
            else:
                # Ancient carved northern granite front plane
                crack = (x == 18 and 16 <= y <= 21) or (x == 27 and 22 <= y <= 27)
                if crack:
                    c = rc("kuro", 2)
                elif (h & 7) == 0:
                    c = rc("kawara", 4)
                elif y < 16:
                    c = rc("ibushi", 4 if (h & 1) == 0 else 3)
                else:
                    c = rc("ibushi", 3 if (h & 3) != 0 else 2)
            cv.px(x, y, c)

    # --- Thick Sculpted Snow Cap on 3/4 Beveled Monolith Crown (y=2..10, x=15..32) ---
    for y in range(2, 11):
        taper = max(0, (9 - y) // 2)
        xa, xb = 15 + taper, 31 - taper
        for x in range(xa, xb + 1):
            if y == 10 and (x + _hash2(x, 10, 79)) % 3 == 0:
                continue  # organic dripping snow fringe
            if x in (xa, xb) or y == 2:
                c = rc("coolwhite", 1 if x > 26 else 2)
            elif y <= 6 and x <= 27:
                c = rc("white", 6 if (x + y) % 3 != 0 else 5)
            elif x >= 28:
                c = rc("coolwhite", 3)
            else:
                c = rc("coolwhite", 5 if y <= 8 else 4)
            cv.px(x, y, c)

    # --- Luminous Cyan-Emerald Aurora Geometric Sigils (ZERO Latin/Runic Alphabet!) ---
    # Pure symmetric boreal star-knot, diamond-eye, and twin-wave channels along center x=22..23
    recess_pts: list[tuple[int, int]] = []
    bright_pts: list[tuple[int, int]] = []
    core_pts: list[tuple[int, int]] = []

    # Upper Boreal 4-Point Aurora Star (center 22, 14)
    core_pts += [(22, 14), (23, 14)]
    bright_pts += [(22, 12), (22, 13), (22, 15), (22, 16), (20, 14), (21, 14), (24, 14), (25, 14)]
    recess_pts += [(21, 13), (23, 13), (21, 15), (23, 15), (22, 11), (19, 14), (26, 14)]

    # Central Interlocking Boreal Diamond Knot (y=18..25, symmetric around x=22.5)
    diamond_ring = [
        (22, 18), (23, 18),
        (20, 19), (21, 19), (24, 19), (25, 19),
        (19, 20), (26, 20),
        (19, 21), (22, 21), (23, 21), (26, 21),
        (19, 22), (22, 22), (23, 22), (26, 22),
        (20, 23), (21, 23), (24, 23), (25, 23),
        (22, 24), (23, 24),
    ]
    bright_pts += diamond_ring
    core_pts += [(22, 21), (23, 21), (22, 22), (23, 22), (22, 18), (22, 24)]
    recess_pts += [
        (21, 18), (24, 18), (18, 20), (27, 20), (18, 22), (27, 22), (21, 24), (24, 24)
    ]

    # Lower Twin Crescent / Wave Spiral Sigil (y=26..30)
    bright_pts += [
        (20, 27), (21, 26), (22, 27), (23, 27), (24, 26), (25, 27),
        (19, 28), (22, 29), (23, 29), (26, 28),
        (21, 30), (22, 30), (23, 30), (24, 30),
    ]
    core_pts += [(21, 26), (24, 26), (22, 29), (23, 29)]
    recess_pts += [(19, 27), (26, 27), (20, 29), (25, 29), (22, 31), (23, 31)]

    # Paint carved stone glow halo -> emerald-cyan rune -> white-cyan core
    for x, y in recess_pts:
        cv.px(x, y, rc("teal", 2))
    for x, y in bright_pts:
        cv.px(x, y, rc("teal", 4 if (x + y) % 2 == 0 else 5))
    for x, y in core_pts:
        cv.px(x, y, rc("glass", 6) if (x + y) % 2 == 0 else rc("green", 5))

    # --- Pine-Bough Offerings, Red Winter Berries & Votive Stone Bowls (y=29..37) ---
    draw_pine_sprig(cv, 13, 33, 4, snow=True, seed=81)
    draw_pine_sprig(cv, 18, 34, 3, snow=False, seed=82)
    draw_pine_sprig(cv, 29, 34, 3, snow=False, seed=83)
    draw_pine_sprig(cv, 34, 33, 4, snow=True, seed=84)

    # Red ceremonial holly berries & braided cord ties on pine boughs
    for bx, by in [(12, 33), (15, 34), (19, 35), (28, 35), (33, 34), (35, 32)]:
        cv.px(bx, by, rc("red", 4))
    cv.hline(21, 25, 34, rc("red", 3))
    cv.px(23, 35, rc("yellow", 4))

    # Twin carved stone offering bowls w/ glowing aurora-cyan & warm amber incense
    for lx in (10, 36):
        cv.rect(lx, 34, lx + 2, 35, rc("stone", 2))
        cv.hline(lx, lx + 2, 33, rc("stone", 4))
        cv.px(lx + 1, 33, rc("yellow", 5))
        cv.px(lx + 1, 32, rc("orange", 4))

    # Snow cushions draped over front plinth corners
    draw_snow_cushion(cv, 10.5, 37.5, 3.2, 1.8, seed=88)
    draw_snow_cushion(cv, 37.5, 37.5, 3.2, 1.8, seed=89)

    return cv


# ---------------------------------------------------------------------------
# 4. sn-ogv2-hot-spring-snow-tub.png (64x48, 4x3 tiles)
# ---------------------------------------------------------------------------


def make_sn_hot_spring_snow_tub() -> Canvas:
    """Steaming cedar-plank outdoor hot-spring bath ringed w/ snow-capped boulders, milky-cyan water & bucket."""
    cv = Canvas(64, 48)

    # Surrounding ground snow cushions & contact shadow
    draw_snow_cushion(cv, 31.0, 29.0, 27.5, 14.5, seed=91)
    draw_snow_cushion(cv, 54.0, 36.0, 8.0, 6.5, seed=92)
    cv.ellipse(31.5, 41.5, 22.0, 4.2, rc("ink", 0))

    # Helper for craggy dark volcanic boulder w/ snowy 3/4 cap
    def draw_snow_boulder(bx: float, by: float, rx: float, ry: float, seed: int) -> None:
        for y in range(int(by - ry - 1), int(by + ry + 2)):
            for x in range(int(bx - rx - 1), int(bx + rx + 2)):
                nx = (x - bx) / rx
                ny = (y - by) / ry
                d2 = nx * nx + ny * ny + ((_hash2(x, y, seed) & 3) - 1.5) * 0.06
                if d2 <= 1.02:
                    h = _hash2(x, y, seed + 5)
                    if d2 > 0.80:
                        c = rc("kuro", 0 if ny > 0 else 1)
                    elif ny < -0.15 + ((h & 1) * 0.12):
                        # Plump snow cap on boulder top plane!
                        c = rc("white", 6 if (nx < 0.2 and ny < -0.35) else 5) if (h & 3) != 0 else rc("coolwhite", 4)
                    elif ny < 0.05:
                        c = rc("coolwhite", 3)
                    elif nx < 0.1:
                        c = rc("ibushi", 3 if (h & 1) else 2)
                    else:
                        c = rc("kuro", 2 if (h & 1) else 1)
                    cv.px(x, y, c)

    # --- Back/Side Ring of Snow-Capped Boulders Framing the Cedar Bath ---
    draw_snow_boulder(16.0, 13.5, 6.5, 4.8, 101)
    draw_snow_boulder(28.0, 11.5, 7.2, 4.5, 102)
    draw_snow_boulder(40.5, 12.5, 6.8, 4.6, 103)
    draw_snow_boulder(49.5, 17.5, 6.2, 4.8, 104)
    draw_snow_boulder(9.5, 20.0, 6.0, 5.0, 105)
    draw_snow_boulder(8.5, 29.0, 6.2, 5.2, 106)
    draw_snow_boulder(51.5, 26.5, 5.8, 4.8, 107)

    # --- 3/4 Oval Cedar-Plank Hot-Spring Tub (`cx=30.5, cy=23.0`) ---
    tcx, tcy = 30.5, 23.0
    orx, ory = 19.5, 9.5
    irx, iry = 15.8, 6.8

    # Vertical front cedar-stave tub wall (y=23..40) bound with twin iron hoops!
    for y in range(23, 41):
        for x in range(11, 51):
            dx_norm = abs(x - tcx) / orx
            if dx_norm > 1.0:
                continue
            y_rim_bot = tcy + ory * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            y_tub_bot = y_rim_bot + 8.5
            if y_rim_bot - 0.5 <= y <= y_tub_bot:
                rel_x = (x - (tcx - orx)) / (2.0 * orx)
                dy_wall = y - y_rim_bot
                is_hoop = (1.8 <= dy_wall <= 2.9) or (5.6 <= dy_wall <= 6.7)
                is_stave = ((x - 11) % 3 == 0)
                if dx_norm > 0.95 or y >= y_tub_bot - 1.0:
                    c = rc("darkwood", 0)
                elif is_hoop:
                    c = rc("kuro", 3 if rel_x < 0.35 else (2 if rel_x < 0.72 else 1))
                elif dy_wall >= 7.0:
                    c = rc("wood", 2)  # wet base cedar tone
                else:
                    if rel_x < 0.28:
                        c = rc("cedar", 4 if not is_stave else 3)
                    elif rel_x < 0.62:
                        c = rc("cedar", 5 if not is_stave else 4)
                    elif rel_x < 0.84:
                        c = rc("cedar", 3 if not is_stave else 2)
                    else:
                        c = rc("wood", 2)
                cv.px(x, y, c)

    # Wide 3/4 Flat Cedar Rim Top Plane + Inner Cedar Wall + Milky-Cyan Mineral Water!
    for y in range(12, 34):
        for x in range(10, 52):
            do2 = ((x - tcx) / orx) ** 2 + ((y - tcy) / ory) ** 2
            di2 = ((x - tcx) / irx) ** 2 + ((y - tcy) / iry) ** 2
            if do2 > 1.04:
                continue
            h = _hash2(x, y, 112)
            if do2 > 0.90:
                c = rc("darkwood", 1 if y < tcy else 0)
            elif di2 > 1.0:
                # Wide 3/4 flat cedar-plank rim top plane!
                plank_seam = ((x + y // 3) % 5 == 0)
                if plank_seam:
                    c = rc("cedar", 3)
                elif y < tcy:
                    c = rc("cedar", 6 if (h & 3) != 0 else 5)
                else:
                    c = rc("cedar", 5 if x < tcx + 6 else 4)
            elif di2 > 0.86:
                c = rc("darkwood", 1)  # inner rim lip
            else:
                # Check if on inner north vertical cedar wall above water level (water sits 2.5px below rim!)
                dw2 = ((x - tcx) / (irx - 0.5)) ** 2 + ((y - (tcy + 2.3)) / (iry - 1.1)) ** 2
                if y < tcy + 1.5 and dw2 > 1.0:
                    # Wet inner cedar stave wall visible on north side!
                    c = rc("cedar", 2 if (x % 3 == 0) else 3)
                else:
                    # Luminous milky-cyan mineral hot-spring water!
                    splash_d = math.hypot((x - 19.0) * 0.85, (y - 22.0) * 1.45)
                    if 2.2 <= splash_d <= 3.1 or 4.6 <= splash_d <= 5.3:
                        c = rc("white", 6)
                    elif splash_d < 2.2:
                        c = rc("glass", 6)
                    elif dw2 > 0.78:
                        c = rc("glass", 5 if (h & 1) else 6)  # milky mineral meniscus along cedar wall
                    elif (x + y * 2) % 9 in (0, 1) and y >= 21:
                        c = rc("glass", 6)  # gentle milky-cyan surface swirl
                    elif y < 22:
                        c = rc("teal", 4)
                    elif y < 26:
                        c = rc("teal", 5 if (h & 3) != 0 else 4)
                    else:
                        c = rc("glass", 5)
            cv.px(x, y, c)

    # --- Cedar/Bamboo Hot-Spring Inflow Spout on Left Boulder (x=9..19, y=13..22) ---
    # Upright wooden post + angled bamboo spout pouring steaming water
    cv.rect(10, 12, 12, 18, rc("wood", 2))
    cv.vline(11, 12, 17, rc("cedar", 4))
    cv.line(10, 14, 18, 17, rc("cedar", 5))
    cv.line(10, 15, 18, 18, rc("cedar", 3))
    cv.line(10, 16, 17, 19, rc("darkwood", 1))
    # Sparkling hot water stream pouring into tub at x=18..19, y=18..22
    cv.vline(18, 18, 22, rc("white", 6))
    cv.vline(19, 18, 22, rc("glass", 6))

    # --- Floating Hinoki Sake Tray on Water (x=35..41, y=22..25) ---
    cv.rect(35, 23, 41, 25, rc("cedar", 4))
    cv.hline(35, 41, 23, rc("cedar", 6))
    cv.hline(35, 41, 25, rc("wood", 2))
    # White porcelain tokkuri carafe & tiny ochoko cup
    cv.vline(37, 20, 23, rc("white", 6))
    cv.px(38, 22, rc("coolwhite", 4))
    cv.px(37, 20, rc("teal", 4))
    cv.rect(39, 22, 40, 23, rc("white", 6))

    # --- Foreground Snow-Topped Boulders Accenting Front Corners ---
    draw_snow_boulder(12.5, 36.5, 5.5, 4.0, 108)
    draw_snow_boulder(46.0, 37.5, 5.2, 3.8, 109)

    # --- Flat Stepping Stone, Hinoki Wash Bucket & Folded Towel (x=50..61, y=31..43) ---
    # Flat flagstone in snow
    cv.ellipse(55.5, 39.5, 5.8, 3.0, rc("kuro", 1))
    cv.ellipse(55.5, 39.0, 5.2, 2.5, rc("ibushi", 4))
    # Small cedar wash bucket (x=52..58, y=32..39)
    for y in range(33, 39):
        for x in range(52, 59):
            if x in (52, 58) or y == 38:
                c = rc("darkwood", 1)
            elif y in (35, 37):
                c = rc("kuro", 2)
            else:
                c = rc("cedar", 5 if x in (54, 55) else 4)
            cv.px(x, y, c)
    cv.ellipse(55.0, 33.0, 3.0, 1.2, rc("cedar", 6))
    cv.hline(54, 56, 33, rc("glass", 5))
    # Folded cream cotton bath towel beside bucket (x=49..53, y=38..41)
    cv.rect(49, 38, 53, 40, rc("cream", 5))
    cv.hline(49, 53, 38, rc("white", 6))
    cv.hline(49, 53, 40, rc("cream", 3))

    # --- Delicate Opaque Pixel-Art Steam Wisps Rising Above Hot Water (alpha=255!) ---
    steam_wisps = [
        # Left wisp above inflow splash
        [(22, 16), (21, 15), (21, 14), (22, 13), (23, 12), (23, 11), (22, 10), (22, 9)],
        # Center tall wisp rising above boulders
        [(29, 17), (28, 16), (28, 14), (29, 13), (30, 11), (30, 9), (29, 7), (28, 5), (29, 4)],
        # Right gentle wisp
        [(39, 18), (40, 17), (40, 15), (39, 14), (38, 12), (39, 10), (40, 9)],
    ]
    for wisp in steam_wisps:
        for idx, (sx, sy) in enumerate(wisp):
            cv.px(sx, sy, rc("white", 6 if idx < len(wisp) - 2 else 5))
            if idx % 2 == 1:
                cv.px(sx + 1, sy, rc("coolwhite", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. sn-ogv2-mammoth-fur-drying-rack.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------


def make_sn_mammoth_fur_drying_rack() -> Canvas:
    """Northern camp timber A-frame drying rack hung w/ shaggy winter furs & red smoked salmon fillets."""
    cv = Canvas(48, 32)

    # Snow patches around A-frame timber feet
    draw_snow_cushion(cv, 9.0, 27.5, 6.5, 2.6, seed=121)
    draw_snow_cushion(cv, 22.0, 28.0, 8.0, 2.4, seed=122)
    draw_snow_cushion(cv, 39.5, 27.5, 6.8, 2.6, seed=123)

    # Contact shadows under legs, hanging pelts & smoking fire-ring
    cv.hline(5, 44, 29, rc("ink", 0))
    cv.hline(12, 27, 27, rc("ink", 0))

    # --- Far (North) A-Frame Legs & Lower Smoking Cross-Rail (3/4 Depth!) ---
    # Left far leg: apex (9, 4) -> foot (13, 25)
    cv.line(9, 4, 13, 25, rc("wood", 3))
    cv.line(10, 4, 14, 25, rc("darkwood", 1))
    # Right far leg: apex (39, 4) -> foot (44, 25)
    cv.line(39, 4, 44, 25, rc("wood", 3))
    cv.line(40, 4, 45, 25, rc("darkwood", 1))

    # Lower horizontal smoking rail on right half (y=14..15, x=26..42)
    cv.hline(26, 42, 14, rc("cedar", 4))
    cv.hline(26, 42, 15, rc("darkwood", 1))

    # --- Heavy Peeled-Spruce Top Ridgepole (x=3..44, y=4..6) ---
    cv.hline(3, 44, 4, rc("cedar", 6))
    cv.hline(3, 44, 5, rc("cedar", 4))
    cv.hline(3, 44, 6, rc("darkwood", 1))
    # Log end-grain circles on left & right tips
    cv.rect(3, 4, 4, 6, rc("cream", 5))
    cv.px(3, 5, rc("cedar", 3))
    cv.rect(43, 4, 44, 6, rc("cedar", 3))

    # --- Shaggy Brown Mammoth Pelt + Frost-White Wolf Pelt Draped Over Ridgepole (x=10..27, y=3..26) ---
    # Draped 3/4 top saddle fold over ridgepole (y=3..8) + ragged shaggy hanging front (y=8..26)!
    for y in range(3, 27):
        for x in range(10, 28):
            h = _hash2(x, y, 131)
            # Ragged furry hem & side tufts
            if x == 10 and (y < 5 or y > 22 or (h & 1)):
                continue
            if x == 27 and (y < 5 or y > 21 or (h & 1)):
                continue
            hem_y = 25 - (1 if x in (11, 18, 19, 26) else 0) + ((h & 1) if 13 <= x <= 24 else 0)
            if y > hem_y:
                continue
            if y == 3 and (x in (10, 11, 19, 26, 27)):
                continue

            # Left larger pelt (x=10..20): thick shaggy mammoth russet-brown wool!
            # Overlapping right pelt (x=20..27): snowy arctic silver-white wolf/bear fur!
            is_white_fur = (x >= 20 and not (x == 20 and (y % 3 == 0)))
            if y == 3 or (y == 4 and x in (11, 26)):
                c = rc("coolwhite", 2) if is_white_fur else rc("darkwood", 1)
            elif y >= hem_y - 1:
                c = rc("coolwhite", 1) if is_white_fur else rc("darkwood", 0)
            elif is_white_fur:
                if y <= 8:
                    # 3/4 Curved top fold over pole!
                    c = rc("white", 6 if (h & 3) != 0 else 5)
                elif y <= 16:
                    c = rc("coolwhite", 5 if (h & 1) == 0 else 4)
                else:
                    c = rc("coolwhite", 3 if (h & 1) == 0 else 2)
            else:
                # Shaggy mammoth wool locks (vertical tuft grain!)
                tuft = ((x * 3 + y // 2 + (h & 1)) % 4)
                if y <= 8:
                    # Sunlit 3/4 rounded top fold over pole!
                    c = rc("cha", 6 if tuft == 0 else 5)
                elif y == 9:
                    c = rc("cha", 3)  # subtle fold crease below ridgepole
                elif y <= 18:
                    c = rc("cha", 5 if tuft == 0 else (4 if tuft == 1 else 3))
                else:
                    c = rc("wood", 3 if tuft < 2 else 2)
            cv.px(x, y, c)

    # Rawhide stretching thongs tying pelt corners down toward frame
    cv.line(11, 23, 8, 25, rc("straw", 4))
    cv.line(26, 22, 28, 25, rc("straw", 3))

    # --- Red Smoked Salmon Fillets Hanging in Two Tiers (x=28..38, y=6..23) ---
    def draw_salmon_fillet(fx: int, fy: int, h_len: int) -> None:
        # Twine loop over rail
        cv.px(fx + 1, fy - 2, rc("straw", 5))
        cv.px(fx + 1, fy - 1, rc("straw", 3))
        for dy in range(h_len):
            y = fy + dy
            w = 2 if dy in (0, h_len - 1) else 3
            for dx in range(w):
                x = fx + dx
                if dx == w - 1:
                    c = rc("steel", 4 if dy % 2 == 0 else 2)  # silver salmon skin edge!
                elif dy == 0 or dy == h_len - 1:
                    c = rc("maple", 2)
                elif dy % 2 == 1 and dx == 1:
                    c = rc("aka", 6)  # pale smoked salmon fat striation!
                else:
                    c = rc("red", 4 if dx == 0 else 3)
                cv.px(x, y, c)

    # Upper row hanging from top ridgepole (y=7..13)
    draw_salmon_fillet(29, 7, 7)
    draw_salmon_fillet(33, 7, 7)
    draw_salmon_fillet(37, 7, 6)
    # Lower row hanging from middle smoking rail (y=16..22)
    draw_salmon_fillet(28, 16, 7)
    draw_salmon_fillet(32, 16, 7)
    draw_salmon_fillet(36, 16, 6)

    # --- Smoldering Stone Fire-Pit Beneath Salmon (x=29..38, y=24..28) ---
    cv.ellipse(33.5, 26.5, 5.2, 2.2, rc("kuro", 1))
    # Ring of camp stones
    for sx, sy in [(29, 26), (30, 27), (32, 28), (35, 28), (37, 27), (38, 26), (31, 25), (36, 25)]:
        cv.px(sx, sy, rc("ibushi", 4 if sy == 25 else 3))
    # Warm glowing alder-smoke embers & ash
    cv.hline(31, 36, 26, rc("red", 3))
    cv.px(32, 26, rc("orange", 4))
    cv.px(34, 26, rc("yellow", 5))
    cv.px(33, 27, rc("orange", 3))
    # Tiny rising smoke curl toward salmon (opaque coolwhite!)
    cv.px(33, 24, rc("coolwhite", 3))
    cv.px(34, 23, rc("coolwhite", 4))

    # --- Near (South) A-Frame Legs, 3/4 Cross-Braces & Rawhide Lashings ---
    # Left front leg: apex (8, 4) -> foot (4, 28) + 3/4 tie-bars to far leg
    cv.line(6, 14, 11, 12, rc("cedar", 4))
    cv.line(6, 15, 11, 13, rc("darkwood", 1))
    cv.line(8, 4, 4, 28, rc("cedar", 5))
    cv.line(9, 4, 5, 28, rc("cedar", 3))
    cv.line(10, 5, 6, 28, rc("darkwood", 1))
    # Left apex rawhide X-lashing
    cv.rect(7, 4, 10, 7, rc("straw", 4))
    cv.px(8, 5, rc("straw", 5))
    cv.px(10, 7, rc("darkwood", 2))

    # Right front leg: apex (39, 4) -> foot (37, 28) + 3/4 tie-bar to far leg
    cv.line(38, 15, 42, 13, rc("cedar", 4))
    cv.line(38, 16, 42, 14, rc("darkwood", 1))
    cv.line(39, 4, 36, 28, rc("cedar", 5))
    cv.line(40, 4, 37, 28, rc("cedar", 3))
    cv.line(41, 5, 38, 28, rc("darkwood", 1))
    # Right apex rawhide X-lashing
    cv.rect(38, 4, 41, 7, rc("straw", 4))
    cv.px(39, 5, rc("straw", 5))
    cv.px(41, 7, rc("darkwood", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. pi-ogv2-bld-smuggler-tavern.png (112x96, 7x6 tiles, entrance at dx=3: x=48..63)
# ---------------------------------------------------------------------------


def make_pi_smuggler_tavern() -> Canvas:
    """Caribbean pirate cove 2-story shipwreck-timber tavern w/ inverted wooden hull roof (dx=3)."""
    cv = Canvas(112, 96)

    # --- Ground Contact Shadow & Sea-Moss Stone Pier Foundation (y=86..94) ---
    cv.hline(9, 105, 92, rc("ink", 0))
    cv.hline(11, 106, 93, rc("kuro", 1))
    for sy in range(42, 93):
        cv.px(104, sy, rc("ink", 0))
        if sy >= 62:
            cv.px(105, sy, rc("kuro", 1))

    # Stone sea-wall & barnacle/moss pier foundation (x=8..103, y=85..91)
    for y in range(85, 92):
        for x in range(8, 104):
            h = _hash2(x, y, 201)
            joint = (y == 88) or ((x + (4 if y >= 88 else 0)) % 9 == 0)
            if x in (8, 103) or y == 91:
                c = rc("kuro", 0)
            elif joint:
                c = rc("stone", 1)
            elif y >= 89 and (h & 3) == 0:
                c = rc("moss", 2 if (h & 4) else 3)  # sea-moss tide patches
            elif x > 96:
                c = rc("stone", 2)
            else:
                c = rc("stone", 4 if (y == 86 and (h & 1) == 0) else 3)
            cv.px(x, y, c)

    # --- 1st & 2nd Story Shipwreck-Timber Driftwood Facade (x=9..102, y=39..85) ---
    for y in range(39, 86):
        is_plank_seam = (y % 4 == 0)
        for x in range(9, 103):
            h = _hash2(x, y, 205)
            if x in (9, 102):
                c = rc("darkwood", 0)
            elif x >= 99:
                # Narrow shaded east side thickness of shipwreck wall
                c = rc("darkwood", 2 if not is_plank_seam else 1)
            elif y in (39, 40, 62, 63):
                # Deep eave & balcony cast shadows!
                c = rc("darkwood", 0 if y in (39, 62) else 1)
            elif is_plank_seam:
                c = rc("darkwood", 2 if x < 90 else 1)
            else:
                # Sun-bleached & tar-patched shipwreck hull planks reused as walls
                plank_id = (y // 4) * 7 + (x // 15)
                tone = _hash2(plank_id, y // 4, 209) & 3
                if (x + (y // 4) * 5) % 15 == 0:
                    c = rc("darkwood", 2)  # butt joint w/ treenail peg
                elif tone == 0:
                    c = rc("cedar", 4 if (h & 3) != 0 else 3)
                elif tone == 1:
                    c = rc("wood", 4 if (h & 1) == 0 else 3)
                elif tone == 2:
                    c = rc("cha", 4 if y < 60 else 3)
                else:
                    c = rc("wood", 3 if x < 85 else 2)
            cv.px(x, y, c)

    # Heavy Ship-Mast Corner Timbers & Mid Pilasters w/ Tarred Hemp Rope Bindings
    for px0 in (9, 45, 65, 98):
        y_top = 40 if px0 in (9, 98) else 62
        for y in range(y_top, 87):
            cv.px(px0, y, rc("darkwood", 1))
            cv.px(px0 + 1, y, rc("wood", 4 if px0 < 90 else 3))
            cv.px(px0 + 2, y, rc("wood", 3 if px0 < 90 else 2))
            cv.px(px0 + 3, y, rc("darkwood", 1))
            # Rope lashing bands around masts
            if y in (45, 46, 55, 56, 68, 69, 81, 82):
                cv.hline(px0, px0 + 3, y, rc("straw", 4 if y % 2 == 1 else 2))

    # =========================================================================
    # INVERTED SHIPWRECK WOODEN HULL ROOF (`y=2..38`, 37px tall = ~39% 3/4 Top Plane!)
    # =========================================================================
    # Overturned brigantine hull resting upside-down as the tavern's grand roof!
    for y in range(5, 39):
        t = (y - 5) / 33.0  # 0 at keel ridge -> 1 at gunwale eaves
        # Curved hull profile: narrower bowed prow/stern at keel, flaring out to gunwales
        half_span = 41.0 + 10.5 * math.sin(t * math.pi * 0.62)
        xa = int(round(55.5 - half_span))
        xb = int(round(55.5 + half_span))
        is_strake = (y in (9, 13, 17, 21, 25, 29, 33, 36))
        for x in range(xa, xb + 1):
            h = _hash2(x, y, 220)
            rel_x = (x - xa) / max(1, xb - xa)
            # Curved hull rib frames every 11px curving inward toward keel
            rib_shift = int((1.0 - t) * ((x - 55) * 0.14))
            is_rib = ((x + rib_shift) % 11 == 0) and (8 <= y <= 36)

            if x in (xa, xb) or y == 38:
                c = rc("darkwood", 0)
            elif y in (5, 6, 7):
                # Heavy upturned ship KEEL beam running down the spine!
                if y == 5:
                    c = rc("darkwood", 1)
                elif y == 6:
                    c = rc("cedar", 5 if rel_x < 0.72 else 4)
                else:
                    c = rc("wood", 3)
            elif y == 37:
                # Heavy gunwale eave trim w/ brass/iron scupper studs
                c = rc("cedar", 4 if x % 4 != 0 else 2)
            elif is_strake:
                c = rc("darkwood", 2 if rel_x < 0.75 else 1)
            elif is_rib:
                c = rc("wood", 2 if rel_x > 0.65 else 3)
            else:
                # Weathered curved carvel hull strakes + sea-copper verdigris patches
                verdigris = (
                    (22 <= x <= 33 and 24 <= y <= 32 and (h & 3) != 0)
                    or (72 <= x <= 81 and 27 <= y <= 34 and (h & 3) == 0)
                )
                if verdigris:
                    c = rc("teal", 4 if y < 29 else 3)
                elif t < 0.30:
                    # Sunlit upper 3/4 hull turn near keel!
                    c = rc("cedar", 5 if (rel_x < 0.68 and (h & 3) != 0) else 4)
                elif t < 0.68:
                    c = rc("wood", 5 if (rel_x < 0.55 and (h & 1) == 0) else 4)
                else:
                    c = rc("wood", 3 if rel_x < 0.75 else 2)
            cv.px(x, y, c)

    # Iron rivet dots along hull ribs
    for rx in range(18, 98, 11):
        for ry in (11, 19, 27, 34):
            cv.px(rx, ry, rc("steel", 4))

    # Patched canvas sailcloth & copper repair plate nailed over hull breach (x=37..49, y=14..23)
    for y in range(14, 24):
        for x in range(37, 50):
            if x in (37, 49) or y in (14, 23):
                c = rc("darkwood", 2) if (x + y) % 2 == 0 else rc("steel", 4)
            else:
                c = rc("cream", 4 if (x + y) % 3 != 0 else 3)
            cv.px(x, y, c)
    # Stitched X-seam on canvas patch (diagonal stitch, not text!)
    cv.line(40, 16, 46, 21, rc("cha", 3))

    # Jutting Carved Shipwreck Prow / Bowsprit Stub on Left Roof Apex (x=2..15, y=3..13)
    cv.line(2, 5, 15, 7, rc("cedar", 5))
    cv.line(2, 6, 15, 8, rc("wood", 4))
    cv.line(3, 7, 15, 9, rc("darkwood", 1))
    # Trailing hemp rigging rope from bowsprit down to eave!
    cv.line(5, 8, 9, 36, rc("straw", 3))
    # Jutting Carved Sternpost & Rudder-Pintle Stub on Right Roof Apex (x=96..108, y=4..14)
    cv.line(96, 7, 108, 5, rc("cedar", 4))
    cv.line(96, 8, 108, 6, rc("wood", 3))
    cv.line(96, 9, 107, 8, rc("darkwood", 1))
    cv.vline(106, 6, 13, rc("steel", 2))

    # Brick & Riveted Iron Stovepipe Chimney Piercing Right Hull Roof (x=82..90, y=2..21)
    for y in range(6, 21):
        for x in range(83, 90):
            if x in (83, 89) or y == 20:
                c = rc("kuro", 0)
            elif y in (10, 15):
                c = rc("steel", 2)
            else:
                c = rc("brick", 4 if x < 86 else (3 if x < 88 else 2))
            cv.px(x, y, c)
    # Conical iron smoke cowl at top (y=2..6)
    cv.hline(82, 90, 5, rc("kuro", 2))
    cv.hline(83, 89, 4, rc("steel", 4))
    cv.hline(84, 88, 3, rc("steel", 5))
    cv.px(86, 2, rc("coolwhite", 4))  # tiny smoke puff

    # =========================================================================
    # 2ND STORY: Brass Portholes, Captain's Casement & Rope-Rail Balcony (`y=41..61`)
    # =========================================================================
    # Twin Brass Ship Porthole Windows (left cx=25, cy=49; right cx=85, cy=49)
    for pcx in (25.0, 85.0):
        cv.disc(pcx, 49.0, 5.2, rc("darkwood", 0))
        cv.disc(pcx, 49.0, 4.3, rc("yellow", 3))
        cv.disc(pcx, 49.0, 3.6, rc("yellow", 4))
        cv.disc(pcx, 49.0, 2.7, rc("orange", 4))
        cv.disc(pcx - 0.5, 48.5, 1.5, rc("yellow", 5))
        cv.px(int(pcx) - 1, 48, rc("white", 6))
        # Brass bolts & cross mullion
        for bx, by in [(-4, 0), (4, 0), (0, -4), (0, 4)]:
            cv.px(int(pcx) + bx, 49 + by, rc("yellow", 5))

    # Central 2nd-Story Sea-Captain Casement Window w/ Weathered Teal Shutters (x=46..65, y=43..55)
    # Left & right louvered teal shutters
    for sx0 in (44, 62):
        for y in range(44, 55):
            for x in range(sx0, sx0 + 4):
                if x in (sx0, sx0 + 3) or y in (44, 54):
                    c = rc("teal", 0)
                else:
                    c = rc("teal", 3 if y % 2 == 0 else 2)
                cv.px(x, y, c)
    # Warm glowing leaded casement window (x=48..61, y=43..55)
    cv.frame(48, 43, 61, 55, rc("darkwood", 0))
    for y in range(44, 55):
        for x in range(49, 61):
            if x in (54, 55) or y == 49:
                c = rc("darkwood", 1)
            elif (x + y) % 4 == 0:
                c = rc("yellow", 5)
            else:
                c = rc("orange", 4 if y < 50 else 3)
            cv.px(x, y, c)
    cv.hline(47, 62, 55, rc("cedar", 5))  # wooden window sill

    # Projecting 2nd-Floor Ship-Deck Balcony / Canopy Band (x=7..104, y=58..62)
    cv.hline(7, 104, 58, rc("cedar", 5))
    cv.hline(7, 104, 59, rc("floorwood", 4))
    cv.hline(7, 104, 60, rc("wood", 3))
    cv.hline(7, 104, 61, rc("darkwood", 1))
    # Rope-swag festoons along balcony edge
    for rx in range(14, 96, 14):
        if 46 <= rx <= 66:
            continue
        cv.px(rx, 61, rc("straw", 4))
        cv.px(rx + 2, 62, rc("straw", 4))
        cv.px(rx + 4, 63, rc("straw", 3))
        cv.px(rx + 6, 62, rc("straw", 4))
        cv.px(rx + 8, 61, rc("straw", 4))

    # =========================================================================
    # ICONIC SHIP-WHEEL CREST (above dx=3 door) & HANGING TANKARD SIGN (ZERO TEXT!)
    # =========================================================================
    # 1) Carved Wooden Ship's Helm Wheel mounted centered over dx=3 entrance (`cx=55.5, cy=61.0`)
    wcx, wcy = 55.5, 61.0
    # 8-spoke helm handles radiating out first
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        for dist in range(4, 8):
            px = int(round(wcx + dist * math.cos(rad)))
            py = int(round(wcy + dist * math.sin(rad)))
            cv.px(px, py, rc("cedar", 5 if dist == 7 else 3))
    # Outer dark rim + sunlit cedar wheel ring + brass hub
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        cv.px(int(round(wcx + 5.2 * math.cos(rad))), int(round(wcy + 5.2 * math.sin(rad))), rc("darkwood", 0))
        cv.px(int(round(wcx + 4.3 * math.cos(rad))), int(round(wcy + 4.3 * math.sin(rad))), rc("cedar", 5))
    cv.disc(wcx, wcy, 1.6, rc("yellow", 5))
    cv.px(55, 61, rc("orange", 3))

    # 2) Wrought-Iron Bracket & Hanging Wooden Signboard w/ Foaming Golden Tankard (`x=66..78, y=62..74`)
    # Iron crane arm jutting right from pilaster at x=66
    cv.hline(66, 78, 63, rc("kuro", 1))
    cv.px(68, 64, rc("steel", 4))  # chain left
    cv.px(76, 64, rc("steel", 4))  # chain right
    # Dark-framed oak signboard (x=67..77, y=65..74)
    cv.rect(67, 65, 77, 74, rc("darkwood", 1))
    cv.frame(67, 65, 77, 74, rc("darkwood", 0))
    cv.frame(68, 66, 76, 73, rc("wood", 2))
    # Crisp Pixel-Art Foaming Rum/Ale Tankard Emblem inside signboard (pure graphic, zero letters!)
    # Frothy white foam head at y=67..68
    cv.hline(70, 73, 67, rc("white", 6))
    cv.hline(69, 74, 68, rc("white", 5))
    cv.px(74, 69, rc("white", 6))  # foam drip!
    # Golden brass/amber mug body (x=70..73, y=69..72) + handle on right (x=74..75, y=69..71)
    cv.rect(70, 69, 73, 72, rc("yellow", 4))
    cv.vline(70, 69, 72, rc("yellow", 5))
    cv.hline(70, 73, 72, rc("orange", 3))
    cv.px(74, 69, rc("yellow", 4))
    cv.px(75, 70, rc("yellow", 4))
    cv.px(74, 71, rc("yellow", 3))

    # =========================================================================
    # SWINGING TAVERN ENTRANCE CENTERED STRICTLY AT `dx=3` (`x=48..63`, `y=67..91`)
    # =========================================================================
    # Heavy shipwreck-timber portal architrave (x=48..63, y=67..90)
    cv.rect(48, 67, 63, 90, rc("darkwood", 1))
    cv.hline(48, 63, 67, rc("cedar", 4))
    cv.vline(48, 67, 90, rc("wood", 3))
    cv.vline(63, 67, 90, rc("wood", 2))

    # Warm glowing tavern interior visible above (`y=69..73`) & below (`y=86..89`) batwing doors!
    for y in range(69, 90):
        for x in range(50, 62):
            if y <= 73:
                c = rc("yellow", 5 if (53 <= x <= 58 and y <= 71) else 4)
            elif y >= 86:
                c = rc("orange", 4 if y <= 87 else 3)
            else:
                c = rc("orange", 4)
            cv.px(x, y, c)

    # Double Swinging Louvered Wooden Batwing Doors (`x=50..54` left leaf, `x=57..61` right leaf, `y=73..85`)
    # Leaving 2px glowing center gap `x=55..56` so warm tavern light & lively saloon feel shine through!
    for leaf_x0, leaf_x1 in [(50, 54), (57, 61)]:
        for y in range(73, 86):
            # Curved dip at top edge of saloon doors (y=73 dipped in center)
            if y == 73 and ((leaf_x0 == 50 and x >= 52) if False else True):
                pass
            for x in range(leaf_x0, leaf_x1 + 1):
                if y == 73 and x in (53, 54, 57, 58):
                    continue  # classic curved saloon-door top!
                if x in (leaf_x0, leaf_x1) or y in (74 if x in (53, 54, 57, 58) else 73, 85):
                    c = rc("darkwood", 1)
                elif y % 2 == 0:
                    c = rc("cedar", 5 if leaf_x0 == 50 else 4)  # sunlit louver slat
                else:
                    c = rc("wood", 3)  # louver shadow
                cv.px(x, y, c)
    # Brass saloon spring hinges at door jambs
    for hy in (75, 83):
        cv.px(49, hy, rc("yellow", 4))
        cv.px(62, hy, rc("yellow", 4))

    # Twin Warm Glowing Brass Bulkhead Lanterns Flanking Entrance (`x=44..46` & `x=65..67`, `y=71..76`)
    for lx in (45, 66):
        cv.px(lx, 71, rc("kuro", 1))
        cv.rect(lx - 1, 72, lx + 1, 75, rc("yellow", 3))
        cv.rect(lx, 73, lx, 74, rc("white", 6))
        cv.px(lx, 75, rc("orange", 4))
        cv.px(lx, 76, rc("darkwood", 1))

    # Broad Wooden Pier-Plank Doorstep Spanning `dx=3` (`x=48..63`, `y=90..93`)
    for y in range(90, 94):
        for x in range(48, 64):
            if y == 93 or x in (48, 63):
                c = rc("darkwood", 0)
            elif y == 90:
                c = rc("cedar", 5 if x % 3 != 0 else 3)
            else:
                c = rc("wood", 4 if y == 91 else 3)
            cv.px(x, y, c)

    # =========================================================================
    # 1ST STORY WINGS: Bottle-Glass Windows, Striped Awning, Rum Barrels & Anchor
    # =========================================================================
    # Left Bay Window (x=17..35, y=69..81) w/ Red-and-Cream Sailcloth Sun-Awning (y=64..69)
    cv.frame(17, 69, 35, 81, rc("darkwood", 0))
    for y in range(70, 81):
        for x in range(18, 35):
            if x == 26 or y == 75:
                c = rc("darkwood", 1)
            elif y >= 78 and x in (20, 21, 29, 30, 32):
                c = rc("green", 2)  # dark green rum bottle silhouettes on inner sill!
            elif (x + y) % 4 == 0:
                c = rc("yellow", 5)
            else:
                c = rc("orange", 4 if y < 76 else 3)
            cv.px(x, y, c)
    cv.hline(16, 36, 81, rc("cedar", 4))

    # Sloped 3/4 Striped Sailcloth Awning above left window (x=15..37, y=64..69)
    for y in range(64, 70):
        dy = y - 64
        xa, xb = 16 - (dy // 3), 36 + (dy // 3)
        for x in range(xa, xb + 1):
            stripe = ((x - 16) // 3) % 2 == 0
            if y == 69 and (x % 3 == 2):
                c = rc("darkwood", 1)  # scalloped fringe notch
            elif x in (xa, xb) or y == 64:
                c = rc("maple", 1) if stripe else rc("cream", 2)
            elif y <= 67:
                c = rc("red", 4 if y < 66 else 3) if stripe else rc("cream", 5 if y < 66 else 4)
            else:
                c = rc("maple", 2) if stripe else rc("cream", 3)
            cv.px(x, y, c)

    # Right Bay Window (x=78..93, y=69..80) w/ Weathered Teal Shutter
    cv.frame(78, 69, 93, 80, rc("darkwood", 0))
    for y in range(70, 80):
        for x in range(79, 93):
            if x == 85 or y == 75:
                c = rc("darkwood", 1)
            elif (x + y) % 5 == 0:
                c = rc("yellow", 5)
            else:
                c = rc("orange", 4 if y < 75 else 3)
            cv.px(x, y, c)
    cv.hline(77, 94, 80, rc("cedar", 4))
    # Open right teal shutter (x=94..97, y=69..80)
    for y in range(69, 81):
        for x in range(94, 98):
            cv.px(x, y, rc("teal", 0 if (x in (94, 97) or y in (69, 80)) else (3 if y % 2 == 0 else 2)))

    # --- Left Foreground Pirate Cove Props: Stacked Oak Rum Barrels & Iron Ship Anchor ---
    # Two standing rum barrels side-by-side + horizontal tap cask on top!
    draw_barrel_34(cv, 10, 80, 9, 13, horizontal=False)
    draw_barrel_34(cv, 20, 81, 9, 12, horizontal=False)
    draw_barrel_34(cv, 14, 73, 11, 9, horizontal=True)

    # Heavy Wrought-Iron Ship Anchor Leaning Against Pilaster (`x=34..43`, `y=79..92`)
    cv.px(38, 79, rc("steel", 5))  # anchor ring
    cv.hline(36, 40, 81, rc("wood", 4))  # wooden anchor stock crossbar
    cv.hline(36, 40, 82, rc("darkwood", 1))
    cv.vline(38, 80, 90, rc("steel", 4))  # iron shank
    cv.vline(39, 80, 90, rc("steel", 2))
    # Curved iron flukes at bottom (y=88..91, x=34..42)
    cv.line(34, 88, 38, 91, rc("steel", 4))
    cv.line(42, 88, 38, 91, rc("steel", 3))
    cv.px(34, 87, rc("steel", 5))
    cv.px(42, 87, rc("steel", 4))

    # --- Right Foreground Smuggler Cargo: Wooden Rum Crate, Standing Barrel, Rope & Demijohn ---
    # Smuggler wooden cargo crate (x=68..78, y=82..92) w/ 3/4 top lid & diagonal brace
    cv.rect(69, 91, 79, 92, rc("ink", 0))
    for y in range(82, 86):
        for x in range(68, 78):
            cv.px(x, y, rc("darkwood", 1) if (x in (68, 77) or y == 82) else rc("cedar", 5 if x % 3 != 0 else 4))
    for y in range(86, 92):
        for x in range(68, 78):
            if x in (68, 77) or y in (86, 91):
                c = rc("darkwood", 1)
            elif x - 68 == (y - 86) * 2 or x - 69 == (y - 86) * 2:
                c = rc("cedar", 4)
            else:
                c = rc("wood", 3 if y % 2 == 0 else 2)
            cv.px(x, y, c)

    # Green glass rum demijohn bottle in wicker basket on crate/step (`x=79..84, y=84..92`)
    cv.rect(80, 88, 84, 91, rc("straw", 3))
    cv.hline(80, 84, 88, rc("straw", 5))
    cv.rect(80, 86, 84, 87, rc("green", 3))
    cv.px(81, 86, rc("glass", 6))  # bottle glint
    cv.rect(81, 84, 83, 85, rc("green", 4))
    cv.px(82, 83, rc("cedar", 5))  # cork stopper

    # Standing rum barrel & coiled hawser rope at far right (`x=86..102, y=80..92`)
    draw_barrel_34(cv, 86, 80, 9, 13, horizontal=False)
    cv.ellipse(98.5, 89.5, 4.0, 2.2, rc("darkwood", 1))
    cv.ellipse(98.5, 89.0, 3.3, 1.7, rc("straw", 4))
    cv.ellipse(98.5, 88.8, 2.0, 1.0, rc("cream", 5))
    cv.px(98, 89, rc("darkwood", 2))

    return cv


# ---------------------------------------------------------------------------
# Entrypoint & Strict Verification
# ---------------------------------------------------------------------------


SPRITES = [
    ("sn-ogv2-husky-dogsled.png", (64, 32), make_sn_husky_dogsled),
    ("sn-ogv2-ice-fishing-hole-tent.png", (48, 32), make_sn_ice_fishing_hole_tent),
    ("sn-ogv2-aurora-runestone-shrine.png", (48, 48), make_sn_aurora_runestone_shrine),
    ("sn-ogv2-hot-spring-snow-tub.png", (64, 48), make_sn_hot_spring_snow_tub),
    ("sn-ogv2-mammoth-fur-drying-rack.png", (48, 32), make_sn_mammoth_fur_drying_rack),
    ("pi-ogv2-bld-smuggler-tavern.png", (112, 96), make_pi_smuggler_tavern),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, expected_size, builder in SPRITES:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {filename:36s} | {rep.width:3d}x{rep.height:<3d} | "
            f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
