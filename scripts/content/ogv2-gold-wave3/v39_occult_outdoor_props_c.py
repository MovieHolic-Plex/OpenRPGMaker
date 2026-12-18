#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V39) — Occult-Zombie Mountain Bridges, Shrine Walls & Outdoor Props C.

Handcrafted 3/4 top-down RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0`, `av=0`, `#000000=0`),
featuring material-specific dark contours (`ramp[0]`), top-left directional lighting,
2-tone opaque ground contact shadows, and ZERO text/letters/Hanja/Hangul/numbers.

Generates 12 Occult-Zombie Pieces:
  1.  oz-f18-str-mountain-rope-bridge-h.png   (5x3 = 80x48px, structure, place: ground)
  2.  oz-f18-str-mountain-stone-bridge-v.png  (3x5 = 48x80px, structure, place: ground)
  3.  oz-f18-str-sealed-tunnel-mouth.png      (5x4 = 80x64px, structure)
  4.  oz-f18-str-giwa-stone-wall-h.png        (3x2 = 48x32px, structure)
  5.  oz-f18-str-giwa-stone-wall-v.png        (1x3 = 16x48px, structure)
  6.  oz-f18-prop-stone-lantern-seokdeung.png (2x3 = 32x48px, tall_furniture)
  7.  oz-f18-prop-cursed-mirror-stand.png     (2x3 = 32x48px, tall_furniture)
  8.  oz-f18-prop-ritual-drum-buk.png         (2x2 = 32x32px, low_furniture)
  9.  oz-f18-prop-quarantine-watchtower.png   (3x4 = 48x64px, structure)
  10. oz-f18-prop-shopping-cart-barricade.png (3x2 = 48x32px, low_furniture)
  11. oz-f18-prop-funeral-wreath-trio.png     (3x3 = 48x48px, tall_furniture)
  12. oz-f18-prop-bloodstained-gurney-out.png (3x2 = 48x32px, low_furniture)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v39.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas strictly locked to occult-zombie palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_wrap_x(self, x: int, y: int, c: Color) -> None:
        if 0 <= y < self.h:
            self.px[y][x % self.w] = c

    def p_wrap_y(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w:
            self.px[y % self.h][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_under(
        self, cx: float, cy: float, rx: float, ry: float, c: Color
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.p_under(x, y, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: Color
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.p(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ============================================================================
# Shared Micro-Helpers
# ============================================================================
def _draw_shadow_oval(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float
) -> None:
    """2-tone opaque contact shadow (ink[0] core + pavement[0] penumbra)."""
    cv.ellipse_under(cx + 1.0, cy + 0.5, rx + 1.2, ry + 0.8, C("pavement", 0))
    cv.ellipse_under(cx + 0.4, cy + 0.2, rx, ry, C("ink", 0))


def _draw_moss_cluster(
    cv: Canvas, x: int, y: int, w: int, h: int, seed: int = 1, wrap_x: bool = False
) -> None:
    """Clustered 2-4px mountain moss pad with top-left sunlit cushion."""
    put = cv.p_wrap_x if wrap_x else cv.p
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1) and dy in (0, h - 1)) and w >= 3 and h >= 3:
                continue
            n = _hnoise(x + dx, y + dy, seed) % 5
            if dy == 0 and dx < w - 1:
                idx = 4 if n < 2 else 3
            elif dy == h - 1 or dx == w - 1:
                idx = 1 if n < 3 else 2
            else:
                idx = 3 if n < 3 else 2
            put(x + dx, y + dy, C("moss", idx))


def _draw_hanji_strip(cv: Canvas, x: int, y: int, length: int = 5, sway: int = 0) -> None:
    """Folded sacred white hanji paper strip (지전/코사리) on geumjul — pure zig-zag fold, ZERO text."""
    for i in range(length):
        sx = x + ((i + sway) % 2)
        hi = 5 if i < 2 else (4 if i < length - 1 else 3)
        cv.p(sx, y + i, C("kinari", hi))
        cv.p(sx + 1, y + i, C("coolwhite", max(1, hi - 2)))
    cv.p(x, y - 1, C("straw", 4))


def _draw_chili_charcoal(cv: Canvas, x: int, y: int, is_chili: bool = True) -> None:
    """Tiny dried red chili pepper or charcoal lump tucked into sacred straw geumjul."""
    if is_chili:
        cv.p(x, y, C("foliage", 2))
        cv.p(x, y + 1, C("red", 3))
        cv.p(x + 1, y + 2, C("red", 2))
        cv.p(x + 1, y + 3, C("red", 1))
    else:
        cv.p(x, y, C("kuro", 2))
        cv.p(x, y + 1, C("kuro", 1))
        cv.p(x + 1, y + 1, C("kuro", 0))
        cv.p(x, y + 2, C("kuro", 1))


def _draw_talisman_seal(cv: Canvas, x: int, y: int, w: int = 4, h: int = 6) -> None:
    """Yellow paper talisman with pure symmetric cinnabar seal dot (ZERO text/Hanja/digits)."""
    for dy in range(h):
        for dx in range(w):
            is_edge = dx == w - 1 or dy == h - 1
            col = C("yellow", 3 if is_edge else (5 if (dx == 0 and dy < 2) else 4))
            cv.p(x + dx, y + dy, col)
    # Single solid cinnabar diamond/dot stamp in the center — cannot resemble any character or digit
    if w >= 4 and h >= 6:
        cv.hline(x + 1, x + 2, y + 1, C("red", 3))
        cv.rect(x + 1, y + 3, x + 2, y + 4, C("red", 2))
    else:
        cv.p(x + 1, y + 2, C("red", 3))


# ============================================================================
# 1. oz-f18-str-mountain-rope-bridge-h (5x3 = 80x48px, place: ground)
#    산골 계곡 출렁 나무다리 가로
# ============================================================================
def _draw_bridge_timber_post(cv: Canvas, x0: int, y_top: int, y_bot: int) -> None:
    """3/4 weathered square timber suspension post (width 6px) with end-grain top cap & rope collar."""
    # Outline + body
    cv.rect(x0, y_top, x0 + 5, y_bot, C("darkwood", 0))
    # 3/4 Top end-grain cap (4px deep: y_top..y_top+3)
    cv.hline(x0 + 1, x0 + 4, y_top, C("darkwood", 1))
    cv.hline(x0 + 1, x0 + 4, y_top + 1, C("cedar", 5))
    cv.hline(x0 + 1, x0 + 4, y_top + 2, C("cedar", 4))
    cv.p(x0 + 2, y_top + 2, C("wood", 3))  # concentric wood pith
    cv.hline(x0 + 1, x0 + 4, y_top + 3, C("wood", 2))
    # Vertical post shaft with top-left wood bevel lighting
    for y in range(y_top + 4, y_bot):
        cv.p(x0 + 1, y, C("cedar", 4 if (y % 5 != 0) else 3))
        cv.p(x0 + 2, y, C("cedar", 3))
        cv.p(x0 + 3, y, C("wood", 3))
        cv.p(x0 + 4, y, C("wood", 1))
    # Twisted straw rope lashing collar near top & mid
    for ry in (y_top + 5, y_top + 6):
        if ry < y_bot:
            cv.hline(x0, x0 + 5, ry, C("straw", 1))
            cv.hline(x0 + 1, x0 + 3, ry, C("straw", 4 if ry == y_top + 5 else 3))
            cv.p(x0 + 4, ry, C("straw", 2))


def build_mountain_rope_bridge_h() -> Canvas:
    cv = Canvas(80, 48)

    # --- A) Stone Cliff Abutment Sills at Left (x=0..6) & Right (x=73..79) ---
    for side_x0, side_x1 in ((0, 6), (73, 79)):
        for y in range(13, 37):
            for x in range(side_x0, side_x1 + 1):
                n = _hnoise(x, y, 17) % 5
                if y in (13, 36):
                    c = C("stone", 0)
                elif y <= 16:
                    c = C("stone", 4 if n < 2 else 3)
                elif y >= 32:
                    c = C("stone", 1 if n < 3 else 2)
                else:
                    c = C("flagstone", 3 if n < 3 else 2)
                cv.p(x, y, c)
        _draw_moss_cluster(cv, side_x0 + 1, 14, 3, 2, seed=21 + side_x0)
        _draw_moss_cluster(cv, side_x0 + 1, 31, 3, 2, seed=29 + side_x0)

    # --- B) Under-Bridge Ravine Shadow, Cross-Stringers & 3/4 Deck Thickness (dy=2: y=32..42) ---
    for x in range(0, 80):
        sag = int(round(1.8 * math.sin(math.pi * x / 79.0)))
        yb = 32 + sag
        # Horizontal longitudinal rope-bound log stringer visible in 3/4 front elevation
        cv.p(x, yb, C("darkwood", 1))
        cv.p(x, yb + 1, C("wood", 3 if (x % 7 != 0) else 2))
        cv.p(x, yb + 2, C("wood", 2))
        cv.p(x, yb + 3, C("darkwood", 1))
        cv.p(x, yb + 4, C("darkwood", 0))
        # Opaque ravine drop-off shadow under the bridge beam
        cv.p(x, yb + 5, C("ink", 0))
        if x % 2 == 0 or (12 <= x <= 68):
            cv.p(x, yb + 6, C("pavement", 0))

    # --- C) Walkable Center Timber Plank Deck (dy=1: y=16..31, 100% opaque x=0..79) ---
    # 16 vertical weathered planks (5px pitch across 80px), restrained low-contrast wood/cedar/floorwood
    # so player sprites stand out crisply while keeping authentic hand-hewn bridge craft.
    for plank_idx in range(16):
        px0 = plank_idx * 5
        px1 = px0 + 4
        seed_p = 100 + plank_idx * 13
        is_patched = plank_idx in (5, 11)
        rmp = "cedar" if is_patched else ("floorwood" if plank_idx % 2 == 0 else "wood")
        base_mid = 3 if rmp != "wood" else 4
        base_hi = base_mid + 1
        base_lo = base_mid - 1

        for y in range(15, 33):
            for x in range(px0, px1 + 1):
                if x == px0:
                    # Plank seam groove (darkwood[2] / wood[2], not harsh pure black)
                    col = C("wood", 1 if y in (16, 31) else 2)
                elif x == px0 + 1:
                    n = _hnoise(x, y, seed_p) % 6
                    col = C(rmp, base_hi if n < 4 else base_mid)
                elif x == px1:
                    col = C(rmp, base_lo)
                else:
                    n = _hnoise(x, y, seed_p + 3) % 7
                    col = C(rmp, base_hi if n == 0 else (base_lo if n == 6 else base_mid))
                cv.p(x, y, col)

        # Iron spike heads / rope deck bindings along north (y=17) & south (y=30) stringers
        cv.p(px0 + 2, 17, C("steel", 2))
        cv.p(px0 + 3, 17, C("straw", 3))
        cv.p(px0 + 2, 30, C("steel", 2))
        cv.p(px0 + 3, 30, C("straw", 3))

    # Continuous twisted straw side-binding ropes clamping plank ends at y=16 and y=31
    for x in range(0, 80):
        twist = (x % 3 == 0)
        cv.p(x, 15, C("darkwood", 1))
        cv.p(x, 16, C("straw", 4 if twist else 3))
        cv.p(x, 31, C("straw", 3 if twist else 2))

    # Subtle moss tufts on outer damp plank corners
    _draw_moss_cluster(cv, 7, 16, 3, 2, seed=41)
    _draw_moss_cluster(cv, 69, 29, 3, 2, seed=43)

    # --- D) North Railing Posts, Suspension Cables & Sacred Straw Geumjul (dy=0: y=0..15) ---
    post_xs = [4, 26, 48, 70]
    for px in post_xs:
        _draw_bridge_timber_post(cv, px, 2, 16)

    # Catenary upper handrail rope + mid safety rope + vertical hanger ropes across spans
    spans = [(9, 26), (31, 48), (53, 70)]
    for idx_s, (sx0, sx1) in enumerate(spans):
        span_len = max(1, sx1 - sx0)
        for x in range(sx0, sx1 + 1):
            t = (x - sx0) / span_len
            sag = int(round(3.2 * 4.0 * t * (1.0 - t)))
            ry_top = 4 + sag
            ry_mid = 10 + int(round(1.8 * 4.0 * t * (1.0 - t)))

            # Vertical rope hangers every 4px tying handrail to deck edge
            if (x - sx0) % 4 == 2:
                for hy in range(ry_top + 1, 16):
                    cv.p(x, hy, C("straw", 2 if hy % 2 == 0 else 1))

            # Mid waist rope
            cv.p(x, ry_mid, C("straw", 3 if x % 2 == 0 else 2))
            cv.p(x, ry_mid + 1, C("darkwood", 1))

            # Main thick twisted sacred geumjul straw cable
            cv.p(x, ry_top - 1, C("straw", 1))
            cv.p(x, ry_top, C("straw", 5 if x % 3 == 0 else 4))
            cv.p(x, ry_top + 1, C("straw", 2))

        # Hang folded white hanji strips (코사리), red chilies & charcoal along north geumjul
        mid_x = (sx0 + sx1) // 2
        _draw_hanji_strip(cv, sx0 + 4, 7, length=5, sway=0)
        _draw_chili_charcoal(cv, mid_x - 2, 8, is_chili=True)
        _draw_hanji_strip(cv, mid_x + 1, 8, length=5, sway=1)
        _draw_chili_charcoal(cv, sx1 - 4, 7, is_chili=(idx_s % 2 == 0))

    # --- E) South Foreground Railing Posts, Catenary Rope & Geumjul (dy=2: y=26..46) ---
    for px in post_xs:
        _draw_bridge_timber_post(cv, px, 26, 43)
        _draw_shadow_oval(cv, px + 3, 43, 3.5, 1.5)

    for idx_s, (sx0, sx1) in enumerate(spans):
        span_len = max(1, sx1 - sx0)
        for x in range(sx0, sx1 + 1):
            t = (x - sx0) / span_len
            sag = int(round(3.0 * 4.0 * t * (1.0 - t)))
            ry_top = 28 + sag
            ry_mid = 34 + int(round(1.6 * 4.0 * t * (1.0 - t)))

            if (x - sx0) % 4 == 2:
                for hy in range(ry_top + 1, 39):
                    cv.p(x, hy, C("straw", 2 if hy % 2 == 0 else 1))

            cv.p(x, ry_mid, C("straw", 3 if x % 2 == 0 else 2))
            cv.p(x, ry_mid + 1, C("darkwood", 0))

            cv.p(x, ry_top - 1, C("darkwood", 1))
            cv.p(x, ry_top, C("straw", 5 if x % 3 == 1 else 4))
            cv.p(x, ry_top + 1, C("straw", 2))

        mid_x = (sx0 + sx1) // 2
        _draw_hanji_strip(cv, sx0 + 5, 31, length=5, sway=1)
        _draw_chili_charcoal(cv, mid_x, 32, is_chili=True)
        _draw_hanji_strip(cv, sx1 - 5, 31, length=5, sway=0)

    # Guarantee 100% opaque walkable center row (dy=1: y=16..31, x=0..79)
    for y in range(16, 32):
        for x in range(80):
            if cv.get(x, y)[3] == 0:
                cv.p(x, y, C("floorwood", 3))

    return cv


# ============================================================================
# 2. oz-f18-str-mountain-stone-bridge-v (3x5 = 48x80px, place: ground)
#    이끼 낀 산사 돌다리 세로
# ============================================================================
def _draw_temple_newel_post(cv: Canvas, x0: int, y0: int) -> None:
    """Carved Korean temple granite bridge newel post (엄지기둥 + 연봉 보주, 10x12px) in 3/4 view."""
    # Pedestal base & shaft (x0..x0+9, y0+3..y0+11)
    cv.rect(x0, y0 + 3, x0 + 9, y0 + 11, C("stone", 0))
    # 3/4 Square stone cap top plane (y0+4..y0+7)
    cv.hline(x0 + 1, x0 + 8, y0 + 4, C("stone", 6))
    cv.hline(x0 + 1, x0 + 8, y0 + 5, C("stone", 5))
    cv.hline(x0 + 1, x0 + 8, y0 + 6, C("stone", 4))
    # Front bevel & carved shaft (y0+7..y0+10)
    cv.hline(x0 + 1, x0 + 8, y0 + 7, C("stone", 2))
    for y in range(y0 + 8, y0 + 11):
        cv.p(x0 + 1, y, C("stone", 4))
        cv.hline(x0 + 2, x0 + 6, y, C("stone", 3))
        cv.p(x0 + 7, y, C("stone", 2))
        cv.p(x0 + 8, y, C("stone", 1))
    # Carved lotus-bud finial (연꽃 보주) rising from center of 3/4 cap
    cv.rect(x0 + 3, y0, x0 + 6, y0 + 4, C("stone", 0))
    cv.hline(x0 + 4, x0 + 5, y0, C("stone", 5))
    cv.p(x0 + 3, y0 + 1, C("stone", 6))
    cv.p(x0 + 4, y0 + 1, C("stone", 6))
    cv.p(x0 + 5, y0 + 1, C("stone", 4))
    cv.p(x0 + 6, y0 + 1, C("stone", 2))
    cv.p(x0 + 3, y0 + 2, C("stone", 5))
    cv.p(x0 + 4, y0 + 2, C("stone", 4))
    cv.p(x0 + 5, y0 + 2, C("stone", 3))
    cv.p(x0 + 6, y0 + 2, C("stone", 1))
    # Lotus petal collar
    cv.hline(x0 + 3, x0 + 6, y0 + 3, C("moss", 3))


def build_mountain_stone_bridge_v() -> Canvas:
    cv = Canvas(48, 80)

    # --- A) Outer Arched Granite Spandrel Flanks (dx=0: x=1..6, dx=2: x=41..46) ---
    # Twin arch indents around y=19..29 and y=51..61 show the curved stone arch bridge profile!
    for y in range(80):
        indent = 0
        for ac in (24, 56):
            dist = abs(y - ac)
            if dist <= 6:
                indent = max(indent, 2 if dist <= 3 else 1)
        xl = 2 + indent
        xr = 45 - indent

        # Left outer arch stone masonry (x = xl .. 6)
        cv.p(xl, y, C("stone", 0))
        for x in range(xl + 1, 7):
            is_joint = (y % 6 == 0)
            col = C("stone", 1 if is_joint else (4 if x == xl + 1 else 3))
            cv.p(x, y, col)

        # Right outer arch stone masonry + east shadow (x = 41 .. xr)
        for x in range(41, xr):
            is_joint = (y % 6 == 3)
            col = C("stone", 1 if is_joint else (2 if x < xr - 1 else 1))
            cv.p(x, y, col)
        cv.p(xr, y, C("stone", 0))
        if xr + 1 < 48:
            cv.p(xr + 1, y, C("ink", 0))

    # --- B) Walkable Center Flagstone Lane (dx=1: x=16..31, y=0..79, 100% opaque low-contrast) ---
    # Low-contrast granite courses using lane[0..5] + flagstone[2..3] so actors read cleanly
    for y in range(80):
        row_band = y // 8
        is_h_seam = (y % 8 == 0)
        v_seam = 23 if (row_band % 2 == 0) else 25
        for x in range(16, 32):
            if x in (16, 31):
                # Raised curb stone gutter line
                col = C("flagstone", 2 if x == 16 else 1)
            elif is_h_seam or x == v_seam:
                col = C("lane", 0)
            elif (y % 8 == 1) and x != v_seam + 1:
                col = C("lane", 4)
            else:
                n = _hnoise(x, y, 307) % 6
                col = C("lane", 4 if n == 0 else (1 if n == 5 else 2 + (n % 2)))
            cv.p(x, y, col)

    # Carved temple lotus-diamond center medallions at y=24 and y=56 (low-contrast stone inlay)
    for cy in (24, 56):
        for dy in range(-4, 5):
            span = 4 - abs(dy)
            for dx in range(-span, span + 1):
                d = abs(dx) + abs(dy)
                if d == 4:
                    cv.p(23 + dx, cy + dy, C("flagstone", 1))
                elif d == 2:
                    cv.p(23 + dx, cy + dy, C("lane", 5))
                elif d == 0:
                    cv.p(23 + dx, cy + dy, C("moss", 3))
                else:
                    cv.p(23 + dx, cy + dy, C("lane", 3))

    # --- C) Left (x=6..15) & Right (x=32..41) Carved Granite Parapet Rails (돌난간) ---
    for px0, is_left in ((6, True), (32, False)):
        for y in range(80):
            # Outer contour & inner curb contour
            cv.p(px0, y, C("stone", 0))
            cv.p(px0 + 9, y, C("stone", 0))
            # 3/4 Top flat granite coping rail (두겁석: px0+1 .. px0+6) + east bevel (px0+7..8)
            if y % 10 == 0:
                # Stone rail block joint
                cv.hline(px0 + 1, px0 + 6, y, C("stone", 2))
                cv.hline(px0 + 7, px0 + 8, y, C("stone", 1))
            else:
                n = _hnoise(px0, y, 509) % 5
                cv.p(px0 + 1, y, C("stone", 6 if n < 2 else 5))
                cv.hline(px0 + 2, px0 + 5, y, C("stone", 5 if n == 0 else 4))
                cv.p(px0 + 6, y, C("stone", 3))
                # Shaded inner/east drop face with pierced lotus baluster rhythm (하엽동자)
                baluster = (y % 8 in (3, 4))
                cv.p(px0 + 7, y, C("stone", 3 if baluster else 2))
                cv.p(px0 + 8, y, C("stone", 2 if baluster else 1))

        # 3 carved granite newel posts with lotus finials along each parapet
        for py in (3, 34, 65):
            _draw_temple_newel_post(cv, px0, py)

    # --- D) Mountain Temple Moss Cushions & Crevice Lichen ---
    moss_spots = [
        (7, 16, 5, 4, 11),
        (13, 18, 4, 3, 12),
        (34, 15, 5, 3, 13),
        (8, 28, 4, 4, 14),
        (31, 29, 5, 3, 15),
        (7, 47, 5, 4, 16),
        (14, 49, 3, 3, 17),
        (33, 48, 6, 4, 18),
        (8, 60, 4, 3, 19),
        (30, 61, 4, 3, 20),
        (35, 76, 4, 3, 21),
    ]
    for mx, my, mw, mh, mseed in moss_spots:
        _draw_moss_cluster(cv, mx, my, mw, mh, seed=mseed)

    # Ensure 100% opaque center walkable lane (dx=1: x=16..31, y=0..79)
    for y in range(80):
        for x in range(16, 32):
            if cv.get(x, y)[3] == 0:
                cv.p(x, y, C("lane", 2))

    return cv


# ============================================================================
# 3. oz-f18-str-sealed-tunnel-mouth (5x4 = 80x64px, structure)
#    금줄·철판 봉쇄 폐터널 입구
# ============================================================================
def build_sealed_tunnel_mouth() -> Canvas:
    cv = Canvas(80, 64)

    # --- A) Cracked Asphalt Approach Apron & 2-Tone Ground Shadow (y=54..62) ---
    _draw_shadow_oval(cv, 40, 58, 37, 4.0)
    for y in range(53, 61):
        span = 36 - max(0, (y - 56) * 3)
        for x in range(40 - span, 40 + span):
            n = _hnoise(x, y, 71) % 6
            if y >= 59:
                cv.p(x, y, C("ink", 0 if n < 4 else 1))
            else:
                cv.p(x, y, C("asphalt", 1 if n == 0 else (3 if n == 5 else 2)))

    # --- B) Jagged Mountain Rockface & Earthen Slope Framing Portal (y=2..56) ---
    for y in range(2, 57):
        # Organic mountain mound silhouette wider at base, craggy at crown
        t = (y - 2) / 54.0
        half_w = int(round(20 + 19 * math.sin(min(1.0, t * 1.25) * math.pi * 0.5)))
        jag_l = (_hnoise(y, 1, 91) % 3) - 1
        jag_r = (_hnoise(y, 2, 97) % 3) - 1
        xl = max(1, 40 - half_w + jag_l)
        xr = min(78, 39 + half_w + jag_r)

        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 2:
                cv.p(x, y, C("stone", 0))
                continue
            # Faceted crag rock clusters using cellular planes
            cell_x = (x + (y // 3)) // 6
            cell_y = y // 5
            facet = _hnoise(cell_x, cell_y, 131) % 5
            micro = _hnoise(x, y, 137) % 5
            is_left_lit = (x < 40 and y < 28) or (x - xl < 7 and y < 44)
            if (x + y * 2) % 13 == 0 and micro < 2:
                col = C("stone", 0)  # rock fissure
            elif is_left_lit:
                col = C("stone", 4 if (facet < 2 and micro < 3) else 3)
            elif x > 58 and y > 30:
                col = C("asphalt", 1 if micro < 3 else 2)
            else:
                rmp = "soil" if facet == 4 else "stone"
                idx = 2 if micro < 3 else (3 if facet < 2 else 1)
                col = C(rmp, idx)
            cv.p(x, y, col)

    # Mountain moss & dry scrub tufts on hillside crags
    for mx, my, mw, mh, ms in (
        (16, 8, 6, 3, 1),
        (26, 5, 7, 3, 2),
        (48, 6, 6, 3, 3),
        (8, 22, 5, 4, 4),
        (64, 18, 5, 3, 5),
        (5, 38, 5, 4, 6),
        (68, 36, 5, 4, 7),
    ):
        _draw_moss_cluster(cv, mx, my, mw, mh, seed=ms)

    # --- C) 3/4 Brutalist Concrete Tunnel Portal & Stepped Wing Walls ---
    # 1) 3/4 Top Concrete Headwall Slab (y=9..15, x=15..64 — unmistakable 3/4 top plane!)
    cv.rect(15, 9, 64, 15, C("concrete", 0))
    cv.hline(16, 63, 10, C("concrete", 5))
    cv.hline(16, 63, 11, C("concrete", 4))
    cv.hline(16, 63, 12, C("concrete", 4))
    cv.hline(16, 63, 13, C("concrete", 3))
    # Front parapet lip & overhang shadow
    cv.hline(16, 63, 14, C("concrete", 2))
    cv.hline(15, 64, 15, C("concrete", 0))

    # 2) Concrete Portal Front Facade & Stepped Retaining Wing Walls (x=11..68, y=16..56)
    for y in range(16, 57):
        wing_ext = (y - 16) // 9
        wxl = max(9, 15 - wing_ext)
        wxr = min(70, 64 + wing_ext)
        for x in range(wxl, wxr + 1):
            if x in (wxl, wxr) or y == 56:
                cv.p(x, y, C("concrete", 0))
            elif x in (15, 64):
                cv.p(x, y, C("concrete", 1))  # vertical expansion joint
            elif y % 8 == 0:
                cv.p(x, y, C("concrete", 1))  # formwork tie-rod seam
            else:
                n = _hnoise(x, y, 211) % 7
                lit = 4 if (x < 36 and y < 28) else (2 if x > 54 else 3)
                if n == 0:
                    lit = min(5, lit + 1)
                elif n == 6:
                    lit = max(1, lit - 1)
                cv.p(x, y, C("concrete", lit))

    # 3/4 Top caps on stepped wing walls
    for step_y, lx, rx in ((25, 13, 15), (34, 12, 15), (43, 10, 15), (25, 64, 66), (34, 64, 67), (43, 64, 69)):
        cv.hline(lx, rx, step_y, C("concrete", 4 if lx < 40 else 3))
        cv.hline(lx, rx, step_y + 1, C("concrete", 1))

    # Concrete arch ring voussoirs around tunnel mouth (center=(39.5, 36), rx=19, arch top y=18)
    for y in range(17, 57):
        for x in range(18, 62):
            dx = x - 39.5
            dy = min(0.0, y - 35.0)
            dist = math.hypot(dx / 19.5, dy / 17.5)
            if 0.88 <= dist <= 1.03:
                ang = int((math.atan2(dy, dx) + math.pi) * 5.0)
                col = C("concrete", 1 if ang % 2 == 0 else (4 if x < 40 else 2))
                cv.p(x, y, col)
            elif dist < 0.88:
                # Deep pitch-dark cursed tunnel void (kuro[0]/ink[0], zero pure black!)
                depth_c = C("kuro", 0) if (x + y) % 5 != 0 else C("ink", 0)
                cv.p(x, y, depth_c)

    # Eerie ghostly pale-cyan miasma eyes/mist deep inside upper tunnel void (y=21..30)
    for mx, my, cidx in ((33, 25, 3), (34, 25, 4), (45, 26, 3), (46, 26, 4), (39, 28, 2), (40, 27, 3)):
        cv.p(mx, my, C("glass", cidx))

    # --- D) Rusted Corrugated Steel Plates Bolted Over Lower-Mid Tunnel Mouth (y=30..56) ---
    plates = [
        (21, 32, 33, 56, "steel", True),
        (32, 30, 47, 56, "ibushi", False),
        (46, 33, 58, 56, "steel", True),
    ]
    for px0, py0, px1, py1, rmp, heavy_rust in plates:
        cv.rect(px0, py0, px1, py1, C("steel", 0))
        cv.hline(px0 + 1, px1 - 1, py0 + 1, C(rmp, 4))  # top cut-steel bevel
        for y in range(py0 + 2, py1):
            for x in range(px0 + 1, px1):
                rib = (x - px0) % 3
                base = 3 if rib == 1 else (2 if rib == 0 else 1)
                n = _hnoise(x, y, 313 + px0) % 9
                if heavy_rust and (n == 0 or (y > py1 - 6 and n < 4)):
                    col = C("cha", 3 if rib == 1 else 2)
                elif n == 1 and y > py0 + 6:
                    col = C("aka", 2)
                else:
                    col = C(rmp, base)
                cv.p(x, y, col)
        # Rivet bolts along plate perimeter
        for bx in (px0 + 2, px1 - 2):
            for by in (py0 + 3, (py0 + py1) // 2, py1 - 3):
                cv.p(bx, by, C("steel", 5))
                cv.p(bx, by + 1, C("steel", 0))

    # --- E) Heavy Crossed Timber Barricade Beams (X-Brace + Horizontal Lock Bar) ---
    def _draw_plank_beam(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            bx = int(round(x0 + (x1 - x0) * i / steps))
            by = int(round(y0 + (y1 - y0) * i / steps))
            cv.p(bx, by - 2, C("darkwood", 0))
            cv.p(bx, by - 1, C("cedar", 4 if i % 4 != 0 else 5))
            cv.p(bx, by, C("cedar", 3))
            cv.p(bx, by + 1, C("wood", 2))
            cv.p(bx, by + 2, C("darkwood", 0))

    # Horizontal heavy crossbeam across mid-portal
    _draw_plank_beam(17, 42, 62, 42)
    # Diagonal X-beams nailed across steel plates
    _draw_plank_beam(19, 29, 60, 54)
    _draw_plank_beam(19, 54, 60, 29)
    # Iron nail plates at intersections
    for nx, ny in ((39, 41), (20, 42), (59, 42)):
        cv.rect(nx - 1, ny - 1, nx + 1, ny + 1, C("steel", 1))
        cv.p(nx, ny, C("steel", 5))

    # --- F) Sacred Straw Geumjul Rope Across Upper Cave Mouth + Yellow Talisman Seals ---
    for x in range(16, 64):
        t = (x - 16) / 47.0
        sag = int(round(4.0 * 4.0 * t * (1.0 - t)))
        gy = 21 + sag
        cv.p(x, gy - 1, C("darkwood", 0))
        cv.p(x, gy, C("straw", 5 if x % 3 == 0 else 4))
        cv.p(x, gy + 1, C("straw", 2))

    # Folded white hanji strips, pine twigs & charcoal along the tunnel geumjul
    for hx, hy in ((22, 24), (30, 26), (39, 26), (48, 26), (56, 24)):
        _draw_hanji_strip(cv, hx, hy, length=5, sway=hx % 2)
    for cx_p, cy_p, ch in ((26, 25, True), (35, 26, False), (44, 26, True), (52, 25, False)):
        _draw_chili_charcoal(cv, cx_p, cy_p, is_chili=ch)

    # Yellow paper talisman seals pasted over beams & steel seams (ZERO text/Hanja!)
    for tx, ty in ((25, 35), (38, 38), (50, 35), (33, 47), (45, 48), (16, 27), (60, 28)):
        _draw_talisman_seal(cv, tx, ty, w=4, h=6)

    return cv


# ============================================================================
# 4. oz-f18-str-giwa-stone-wall-h (3x2 = 48x32px, structure)
#    기와 얹은 신당 돌담 가로 (Horizontally Seamless x=0..47)
# ============================================================================
def _draw_fieldstone_wrap_x(
    cv: Canvas, x0: int, y0: int, w: int, h: int, rmp: str, seed: int
) -> None:
    """Rounded mud-mortared Korean granite/fieldstone block wrapping seamlessly in X."""
    for dy in range(h):
        for dx in range(w):
            # Rounded corner chinking showing warm earthen mud mortar underneath
            if (dx in (0, w - 1) and dy in (0, h - 1)) and w >= 4 and h >= 4:
                continue
            if dy == h - 1 or dx == w - 1:
                col = C("stone", 1)
            elif dy == 0 and dx < w - 1:
                col = C(rmp, 5 if dx <= 2 else 4)
            elif dx == 0:
                col = C(rmp, 4)
            else:
                n = _hnoise(x0 + dx, y0 + dy, seed) % 5
                col = C(rmp, 4 if n == 0 else (2 if n == 4 else 3))
            cv.p_wrap_x(x0 + dx, y0 + dy, col)


def build_giwa_stone_wall_h() -> Canvas:
    cv = Canvas(48, 32)

    # --- A) Seamless 2-Tone South Ground Contact Shadow & Plinth (y=27..30) ---
    for x in range(48):
        cv.p(x, 27, C("stone", 2 if x % 8 != 0 else 1))
        cv.p(x, 28, C("stone", 0))
        cv.p(x, 29, C("ink", 0))
        if _hnoise(x, 30, 19) % 4 != 0:
            cv.p(x, 30, C("pavement", 0))

    # --- B) Traditional Earthen Mud-Mortar Wall Face + Embedded Stones + Broken Giwa Courses (y=14..26) ---
    for y in range(14, 27):
        for x in range(48):
            n = _hnoise(x, y, 67) % 6
            if y == 14:
                col = C("darkwood", 0)  # deep giwa eave overhang shadow
            elif y == 15:
                col = C("soil", 1)
            elif y == 20:
                # Decorative horizontal wafer-giwa course (와편담 줄눈)
                col = C("kawara", 2 if (x % 6 != 0) else 1)
            else:
                col = C("soil", 4 if n == 0 else (2 if n == 5 else 3))
            cv.p(x, y, col)

    # Upper fieldstone course (y=16..19) & Lower boulder course (y=21..26), wrapping cleanly mod 48
    upper_stones = [(1, 6, "stone"), (9, 5, "flagstone"), (16, 7, "stone"), (25, 6, "ibushi"), (33, 6, "stone"), (41, 6, "flagstone")]
    for sx, sw, srmp in upper_stones:
        _draw_fieldstone_wrap_x(cv, sx, 16, sw, 4, srmp, seed=101 + sx)

    lower_stones = [(0, 7, "stone"), (8, 7, "ibushi"), (16, 6, "flagstone"), (23, 8, "stone"), (32, 7, "ibushi"), (40, 8, "stone")]
    for sx, sw, srmp in lower_stones:
        _draw_fieldstone_wrap_x(cv, sx, 21, sw, 6, srmp, seed=201 + sx)

    # --- C) Broad 3/4 Curved Korean Giwa Roof Cap (y=3..13, 11px tall = ~39% of wall height!) ---
    # 8 exact 6px courses (8 * 6 = 48px) of concave 암키와 + convex 수키와 + round 수막새 eave bosses!
    # 1) North ridge spine (용마루 적새: y=3..6)
    for x in range(48):
        joint = (x % 6 == 0)
        cv.p(x, 3, C("kawara", 0))
        cv.p(x, 4, C("kawara", 4 if joint else 6))  # sunlit top of ridge
        cv.p(x, 5, C("kawara", 3 if joint else 4))  # ridge mid course
        cv.p(x, 6, C("kawara", 1))                  # shadow under ridge onto giwa slope

    # 2) Downward-sloping 3/4 giwa bays (y=7..13, 6px period: dx=0..1 convex 수키와, dx=2..5 concave 암키와)
    for bay in range(8):
        bx = bay * 6
        for y in range(7, 13):
            prog = y - 7  # 0..5 down the slope
            # Convex round ridge tile (수키와, cols bx+0..bx+1)
            cv.p_wrap_x(bx + 0, y, C("kawara", 5 if prog < 3 else 4))
            cv.p_wrap_x(bx + 1, y, C("kawara", 2 if prog < 4 else 1))
            # Concave pan tile valley (암키와, cols bx+2..bx+5) with horizontal tile-lap step at y=9
            if y == 9:
                cv.p_wrap_x(bx + 2, y, C("ibushi", 1))
                cv.p_wrap_x(bx + 3, y, C("ibushi", 2))
                cv.p_wrap_x(bx + 4, y, C("ibushi", 2))
                cv.p_wrap_x(bx + 5, y, C("ibushi", 1))
            else:
                pan_hi = 4 if prog in (0, 3) else 3
                cv.p_wrap_x(bx + 2, y, C("ibushi", pan_hi - 1))
                cv.p_wrap_x(bx + 3, y, C("ibushi", pan_hi))
                cv.p_wrap_x(bx + 4, y, C("ibushi", pan_hi))
                cv.p_wrap_x(bx + 5, y, C("ibushi", 2))

        # Eave drip line (y=12..13): round lotus 수막새 boss under 수키와 + curved 암막새 lip
        cv.p_wrap_x(bx + 0, 12, C("kawara", 6))
        cv.p_wrap_x(bx + 1, 12, C("kawara", 4))
        cv.p_wrap_x(bx + 0, 13, C("kawara", 3))
        cv.p_wrap_x(bx + 1, 13, C("kawara", 1))
        for dx in range(2, 6):
            cv.p_wrap_x(bx + dx, 13, C("kawara", 0))

    # Shrine moss tufts on weathered giwa eaves & damp base stones
    _draw_moss_cluster(cv, 10, 10, 3, 2, seed=51, wrap_x=True)
    _draw_moss_cluster(cv, 34, 9, 4, 2, seed=53, wrap_x=True)
    _draw_moss_cluster(cv, 21, 25, 3, 2, seed=55, wrap_x=True)

    return cv


# ============================================================================
# 5. oz-f18-str-giwa-stone-wall-v (1x3 = 16x48px, structure)
#    기와 얹은 신당 돌담 세로 (Vertically Seamless y=0..47)
# ============================================================================
def build_giwa_stone_wall_v() -> Canvas:
    cv = Canvas(16, 48)

    # Layout across 16px width (seamless Y = 0..47, 8 giwa bays of 6px = 48px):
    #   x = 1       : west giwa eave contour (kawara[0])
    #   x = 2..5    : sunlit west giwa slope (kawara/ibushi 3..6)
    #   x = 6..7    : raised central 용마루 ridge spine running N-S
    #   x = 8..10   : shaded east giwa slope + round 수막새 eave edge
    #   x = 11..12  : 3/4 visible east mud-and-fieldstone wall flank (soil + stone)
    #   x = 13      : east base contour (stone[0])
    #   x = 14..15  : 2-tone east cast shadow (ink[0], pavement[0])

    # 1) East cast shadow & mud-stone side flank (x=11..15)
    for y in range(48):
        cv.p(13, y, C("stone", 0))
        cv.p(14, y, C("ink", 0))
        if _hnoise(15, y, 73) % 3 != 0:
            cv.p(15, y, C("pavement", 0))

        # Staggered fieldstone & mud mortar visible under east eave overhang (x=11..12)
        stone_band = (y % 8)
        if stone_band in (0, 4):
            cv.p(11, y, C("soil", 2))
            cv.p(12, y, C("soil", 1))
        else:
            rmp = "stone" if (y // 8) % 2 == 0 else "flagstone"
            cv.p(11, y, C(rmp, 3 if stone_band == 1 else 2))
            cv.p(12, y, C(rmp, 2 if stone_band == 1 else 1))

    # 2) 3/4 Giwa Roof Cap Running N-S (8 courses * 6px = 48px seamless Y)
    for bay in range(8):
        by = bay * 6
        for dy in range(6):
            yy = (by + dy) % 48
            is_rib = dy in (0, 1)  # convex 수키와 roll running E-W across the slopes

            # West eave outer contour
            cv.p(1, yy, C("kawara", 0))

            # Sunlit west slope (x=2..5)
            if dy == 0:
                cv.p(2, yy, C("kawara", 5))
                cv.hline(3, 5, yy, C("kawara", 6))
            elif dy == 1:
                cv.hline(2, 5, yy, C("kawara", 3))
            else:
                cv.p(2, yy, C("ibushi", 5))
                cv.p(3, yy, C("ibushi", 4))
                cv.p(4, yy, C("ibushi", 4))
                cv.p(5, yy, C("ibushi", 3))

            # Raised central 용마루 stacked ridge spine (x=6..7)
            ridge_joint = (yy % 4 == 0)
            cv.p(6, yy, C("kawara", 3 if ridge_joint else 6))
            cv.p(7, yy, C("kawara", 2 if ridge_joint else 4))

            # Shaded east slope (x=8..10) + eave overhang shadow on x=11 when rib protrudes
            if is_rib:
                cv.p(8, yy, C("kawara", 4 if dy == 0 else 2))
                cv.p(9, yy, C("kawara", 3 if dy == 0 else 2))
                cv.p(10, yy, C("kawara", 4 if dy == 0 else 1))  # 수막새 boss highlight at dy=0
            else:
                cv.p(8, yy, C("ibushi", 3))
                cv.p(9, yy, C("ibushi", 2))
                cv.p(10, yy, C("kawara", 0))

    # Moss cushions tucked onto weathered giwa tiles
    _draw_moss_cluster(cv, 3, 13, 3, 3, seed=81)
    _draw_moss_cluster(cv, 8, 32, 3, 3, seed=83)

    return cv


# ============================================================================
# 6. oz-f18-prop-stone-lantern-seokdeung (2x3 = 32x48px, tall_furniture)
#    창백한 불빛 사찰 석등
# ============================================================================
def build_stone_lantern_seokdeung() -> Canvas:
    cv = Canvas(32, 48)

    # 1) 2-Tone Opaque Ground Contact Shadow (y=42..46)
    _draw_shadow_oval(cv, 16.5, 43.5, 11.0, 2.5)

    # 2) 지대석 & 하대석 (Wide 3/4 Square Granite Plinth + Downward Lotus Pedestal, y=36..44)
    cv.rect(5, 38, 26, 44, C("stone", 0))
    # 3/4 Top slab surface (y=39..41)
    cv.hline(6, 25, 39, C("stone", 5))
    cv.hline(6, 25, 40, C("stone", 4))
    cv.hline(6, 25, 41, C("stone", 3))
    # Front stone riser (y=42..43)
    for x in range(6, 26):
        cv.p(x, 42, C("stone", 3 if x < 14 else (1 if x > 21 else 2)))
        cv.p(x, 43, C("stone", 1))

    # Carved 복련 (downward lotus petals) collar (y=35..39, x=8..23)
    cv.rect(8, 35, 23, 39, C("stone", 0))
    for x in range(9, 23):
        petal = ((x - 9) % 3 == 1)
        cv.p(x, 36, C("stone", 5 if (petal and x < 18) else 4))
        cv.p(x, 37, C("stone", 4 if petal else 2))
        cv.p(x, 38, C("stone", 2 if x < 17 else 1))

    # 3) 간주석 (Octagonal Carved Granite Shaft, y=28..35, x=11..20)
    cv.rect(11, 28, 20, 35, C("stone", 0))
    for y in range(29, 35):
        cv.p(12, y, C("stone", 5))
        cv.p(13, y, C("stone", 5))
        cv.p(14, y, C("stone", 4))
        cv.p(15, y, C("stone", 4))
        cv.p(16, y, C("stone", 3))
        cv.p(17, y, C("stone", 3))
        cv.p(18, y, C("stone", 2))
        cv.p(19, y, C("stone", 1))

    # 4) 상대석 (Upper Upturned Lotus Pedestal 앙련, y=25..28, x=8..23) — bathed in spirit glow!
    cv.rect(8, 25, 23, 28, C("stone", 0))
    for x in range(9, 23):
        in_glow = 12 <= x <= 19
        if in_glow:
            cv.p(x, 25, C("glass", 5 if 14 <= x <= 17 else 4))
            cv.p(x, 26, C("teal", 3))
        else:
            cv.p(x, 25, C("stone", 5 if x < 16 else 3))
            cv.p(x, 26, C("stone", 4 if x < 16 else 2))
        cv.p(x, 27, C("stone", 2 if x < 17 else 1))

    # 5) 화사석 (Octagonal Stone Light Chamber + Pale-Cyan/Amber Spirit Flame, y=16..24, x=9..22)
    cv.rect(9, 16, 22, 24, C("stone", 0))
    for y in range(17, 25):
        # Left & right carved stone corner mullions (x=10..11, x=20..21)
        cv.p(10, y, C("stone", 4))
        cv.p(11, y, C("glass", 3))  # inner window jamb catching cyan glow
        cv.p(20, y, C("glass", 2))
        cv.p(21, y, C("stone", 2))
        # Dark interior stone backwall inside window (x=12..19)
        for x in range(12, 20):
            cv.p(x, y, C("glass", 1 if (x in (12, 19) or y == 17) else 2))

    # Lattice side window slits on outer stone facets
    for y in (19, 21):
        cv.p(10, y, C("teal", 3))
        cv.p(21, y, C("teal", 2))

    # Eerie pale-cyan spirit flame (도깨비불/귀불) with warm amber core flickering inside (x=13..18, y=18..24)
    flame_px = [
        (15, 18, C("teal", 4)),
        (15, 19, C("glass", 6)), (16, 19, C("teal", 5)),
        (14, 20, C("teal", 4)),  (15, 20, C("white", 6)), (16, 20, C("glass", 6)), (17, 20, C("teal", 3)),
        (13, 21, C("glass", 4)), (14, 21, C("glass", 6)), (15, 21, C("yellow", 5)), (16, 21, C("white", 6)), (17, 21, C("glass", 5)), (18, 21, C("teal", 3)),
        (13, 22, C("teal", 3)),  (14, 22, C("glass", 5)), (15, 22, C("yellow", 4)), (16, 22, C("yellow", 5)), (17, 22, C("glass", 5)), (18, 22, C("glass", 3)),
        (14, 23, C("glass", 4)), (15, 23, C("orange", 4)), (16, 23, C("yellow", 4)), (17, 23, C("glass", 4)),
        (15, 24, C("stone", 2)), (16, 24, C("stone", 2)),  # tiny oil dish base
    ]
    for fx, fy, fc in flame_px:
        cv.p(fx, fy, fc)

    # 6) 옥개석 (Broad 3/4 Curved Octagonal Granite Canopy Roof + Upturned 귀꽃 Corners, y=7..16)
    roof_rows = [
        (7, 12, 19),
        (8, 10, 21),
        (9, 9, 22),
        (10, 7, 24),
        (11, 5, 26),
        (12, 3, 28),
        (13, 3, 28),
        (14, 4, 27),
        (15, 6, 25),
    ]
    for ry, xl, xr in roof_rows:
        cv.hline(xl, xr, ry, C("stone", 0))
        for x in range(xl + 1, xr):
            if ry == 15:
                # Underside eave shadow + faint cyan bounce light in center
                cv.p(x, ry, C("glass", 2) if 12 <= x <= 19 else C("stone", 1))
            elif ry == 14:
                cv.p(x, ry, C("stone", 3 if x < 16 else 2))
            else:
                # 3/4 Octagonal roof facets: NW bright (stone[5..6]), center mid (stone[4]), SE shaded (stone[2..3])
                if x < 13:
                    idx = 6 if ry <= 11 else 5
                elif x <= 18:
                    idx = 5 if ry <= 10 else 4
                else:
                    idx = 3 if ry <= 11 else 2
                # Subtle diagonal hip-ridge lines on octagonal canopy
                if abs((x - 15) - (ry - 7)) == 1 or abs((16 - x) - (ry - 7)) == 1:
                    idx = min(6, idx + 1) if x <= 16 else max(1, idx - 1)
                cv.p(x, ry, C("stone", idx))

    # Upturned corner lotus-ear finials (귀꽃) on W and E canopy tips
    for gx, hi in ((3, 5), (28, 3)):
        cv.p(gx, 10, C("stone", 0))
        cv.p(gx, 11, C("stone", hi))
        cv.p(gx + (1 if gx < 16 else -1), 11, C("stone", hi))

    # 7) 보주 / 상륜부 (Top Carved Lotus Jewel Finial, y=2..7, x=13..18)
    cv.rect(14, 2, 17, 3, C("stone", 0))
    cv.rect(13, 3, 18, 7, C("stone", 0))
    cv.p(15, 2, C("stone", 5))
    cv.p(14, 3, C("stone", 6))
    cv.p(15, 3, C("stone", 6))
    cv.p(16, 3, C("stone", 4))
    cv.p(17, 3, C("stone", 2))
    cv.p(14, 4, C("stone", 5))
    cv.p(15, 4, C("stone", 5))
    cv.p(16, 4, C("stone", 3))
    cv.p(17, 4, C("stone", 2))
    cv.hline(14, 17, 5, C("stone", 3))
    cv.hline(13, 18, 6, C("stone", 4))

    # Temple moss patches on aged canopy & plinth
    _draw_moss_cluster(cv, 6, 11, 4, 2, seed=91)
    _draw_moss_cluster(cv, 21, 12, 3, 2, seed=93)
    _draw_moss_cluster(cv, 7, 39, 4, 2, seed=95)
    _draw_moss_cluster(cv, 20, 33, 2, 3, seed=97)

    return cv


# ============================================================================
# 7. oz-f18-prop-cursed-mirror-stand (2x3 = 32x48px, tall_furniture)
#    천 덮인 원혼 청동거울 대
# ============================================================================
def build_cursed_mirror_stand() -> Canvas:
    cv = Canvas(32, 48)

    # 1) 2-Tone Ground Contact Shadow (y=41..46)
    _draw_shadow_oval(cv, 16.0, 43.0, 11.5, 2.5)

    # 2) Carved Darkwood Ritual Stand Base & Splayed 3/4 Feet (y=35..44)
    # Left & right 3/4 splayed shoe feet (x=4..10 and x=21..27)
    for fx0 in (4, 21):
        cv.rect(fx0, 36, fx0 + 6, 43, C("darkwood", 0))
        cv.hline(fx0 + 1, fx0 + 5, 37, C("wood", 4))  # 3/4 top of wooden foot
        cv.hline(fx0 + 1, fx0 + 5, 38, C("wood", 3))
        cv.hline(fx0 + 1, fx0 + 5, 39, C("darkwood", 3))
        cv.hline(fx0 + 1, fx0 + 5, 40, C("darkwood", 2))
        cv.hline(fx0 + 1, fx0 + 5, 41, C("darkwood", 1))
        # Brass toe fitting
        cv.hline(fx0 + 2, fx0 + 4, 42, C("yellow", 3))

    # Lower ritual offering stretcher shelf (x=7..24, y=34..39)
    cv.rect(7, 34, 24, 39, C("darkwood", 0))
    cv.hline(8, 23, 35, C("wood", 4))   # sunlit 3/4 shelf top
    cv.hline(8, 23, 36, C("wood", 3))
    cv.hline(8, 23, 37, C("darkwood", 2))
    cv.hline(8, 23, 38, C("darkwood", 1))

    # Small white porcelain ritual offering cup + brass incense burner on lower shelf
    cv.rect(11, 32, 14, 35, C("kinari", 1))
    cv.hline(12, 13, 32, C("white", 6))
    cv.hline(12, 13, 33, C("kinari", 4))
    cv.rect(16, 32, 19, 35, C("cha", 1))
    cv.hline(17, 18, 32, C("yellow", 4))
    cv.hline(17, 18, 33, C("cha", 4))

    # 3) Twin Carved Darkwood Uprights & Top Cloud Crossbar (y=5..36)
    for px0 in (6, 23):
        cv.rect(px0, 6, px0 + 2, 36, C("darkwood", 0))
        for y in range(7, 36):
            cv.p(px0 + 0, y, C("darkwood", 0))
            cv.p(px0 + 1, y, C("wood", 4 if (y % 6 != 0) else 5))
            cv.p(px0 + 2, y, C("darkwood", 2))
        # Carved finial knob at top of post
        cv.rect(px0, 4, px0 + 3, 6, C("darkwood", 0))
        cv.p(px0 + 1, 4, C("yellow", 4))
        cv.p(px0 + 2, 4, C("cha", 4))
        cv.p(px0 + 1, 5, C("wood", 4))
        cv.p(px0 + 2, 5, C("darkwood", 2))

    # Upper carved crossbeam (x=5..26, y=7..10)
    cv.rect(5, 7, 26, 10, C("darkwood", 0))
    cv.hline(6, 25, 8, C("wood", 4))
    cv.hline(6, 25, 9, C("darkwood", 3))

    # 4) Tarnished Octagonal Bronze Mirror (청동 팔화경, center=(15.5, 21.5), rx=7.5, ry=9.5)
    for y in range(11, 32):
        for x in range(8, 24):
            dx = abs(x - 15.5)
            dy = abs(y - 21.5)
            # Octagonal chamfer distance
            oct_d = max(dx / 7.5, dy / 9.5, (dx + dy) / 12.2)
            if oct_d <= 1.0:
                if oct_d >= 0.86:
                    cv.p(x, y, C("cha", 0))
                elif oct_d >= 0.68:
                    # Tarnished bronze bevel with verdigris green patina spots
                    n = _hnoise(x, y, 401) % 6
                    if n == 0:
                        col = C("moss", 3)  # verdigris bronze oxidation
                    elif x + y < 35:
                        col = C("yellow", 4 if n < 3 else 3)
                    else:
                        col = C("cha", 4 if n < 3 else 2)
                    cv.p(x, y, col)
                else:
                    # Haunted dark bronze/cyan mirror glass with diagonal spectral reflection & pale face-like mist
                    diag = (x - 8) + (y - 12)
                    if diag in (8, 9):
                        col = C("glass", 5)
                    elif diag == 10:
                        col = C("teal", 3)
                    elif 12 <= x <= 15 and 19 <= y <= 24:
                        # Subtle eerie pale apparition silhouette inside the uncovered left half
                        col = C("glass", 4 if (x == 13 and y in (20, 21)) else 2)
                    else:
                        col = C("glass", 1 if (x + y) % 3 == 0 else 0)
                    cv.p(x, y, col)

    # 5) Ritual Crimson & Bleached-White Silk Shroud Partially Draping Upper-Right Half (x=12..28, y=6..36)
    # Leaves lower-left & left octagonal bronze mirror ominously exposed!
    for y in range(6, 37):
        # Diagonal drape edge sweeping from (x=11, y=7) down-right across mirror to (x=21, y=27) then hanging down x=21..27
        if y <= 27:
            x_start = 11 + (y - 6) // 2
            x_end = min(27, 25 + (y - 6) // 7)
        else:
            x_start = 21 + ((y - 27) // 5)
            x_end = 27 - ((y - 33) if y > 33 else 0)

        for x in range(x_start, x_end + 1):
            is_border = x == x_start or x == x_end or y == 6 or y == 36
            # Inner white silk lining strip along the diagonal fold edge (x_start..x_start+2)
            in_white_band = (x - x_start) <= 2 and y <= 31
            fold = (x + y // 2) % 4
            if is_border:
                col = C("coolwhite", 1) if in_white_band else C("red", 0)
            elif in_white_band:
                col = C("white", 5 if fold in (0, 1) else 3)
            else:
                # Rich crimson mudang silk with soft vertical folds & top-left highlight
                idx = 4 if (y < 14 and fold in (0, 1)) else (3 if fold != 3 else 2)
                if x >= x_end - 1:
                    idx = max(1, idx - 1)
                col = C("red", idx)
            cv.p(x, y, col)

    # Small yellow talisman pinned at top-right corner of the silk shroud (ZERO text!)
    _draw_talisman_seal(cv, 20, 11, w=3, h=5)

    return cv


# ============================================================================
# 8. oz-f18-prop-ritual-drum-buk (2x2 = 32x32px, low_furniture)
#    무당 굿판 큰북·징 가대
# ============================================================================
def build_ritual_drum_buk() -> Canvas:
    cv = Canvas(32, 32)

    # 1) 2-Tone Ground Contact Shadow (y=26..30)
    _draw_shadow_oval(cv, 15.5, 27.5, 13.0, 2.5)

    # 2) Wooden Ritual Frame Stand (Left drum cradle x=2..19 + Right gong gallows arm x=19..29)
    # Back legs & horizontal stretchers
    cv.rect(3, 21, 5, 28, C("darkwood", 0))
    cv.vline(4, 22, 27, C("wood", 3))
    cv.rect(17, 4, 19, 28, C("darkwood", 0))  # central shared post
    cv.vline(18, 5, 27, C("wood", 4))
    cv.rect(27, 5, 29, 28, C("darkwood", 0))  # right gong post
    cv.vline(28, 6, 27, C("wood", 3))

    # Top crossbar over brass gong (x=17..30, y=5..7)
    cv.rect(17, 5, 30, 7, C("darkwood", 0))
    cv.hline(18, 29, 5, C("cedar", 4))
    cv.hline(18, 29, 6, C("wood", 3))
    # Lower foot rails
    cv.rect(2, 25, 20, 27, C("darkwood", 0))
    cv.hline(3, 19, 25, C("wood", 3))
    cv.rect(18, 24, 29, 26, C("darkwood", 0))
    cv.hline(19, 28, 24, C("wood", 3))

    # 3) Traditional Korean Painted Barrel Drum (큰북, 3/4 cylinder: shell x=3..12 + front head x=6..17, y=6..23)
    # 3/4 Barrel wooden shell (visible on upper-left behind/beside the drumhead)
    for y in range(6, 23):
        dy = (y - 14.0) / 8.5
        if abs(dy) > 1.0:
            continue
        arc = int(round(2.5 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        xl = 5 - arc
        xr = 12
        for x in range(xl, xr + 1):
            if x == xl or abs(dy) > 0.90:
                col = C("red", 0)
            else:
                # Lacquered crimson barrel staves + diagonal rawhide tension cords (부전/가죽끈)
                cord = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
                if cord and x < 11:
                    col = C("straw", 4 if y < 14 else 3)
                else:
                    col = C("red", 4 if y < 11 else (3 if y < 18 else 2))
            cv.p(x, y, col)

    # Front circular/elliptical rawhide drumhead (x=7..17, y=7..22, center=(12.0, 14.5), rx=5.2, ry=7.2)
    for y in range(7, 23):
        for x in range(7, 18):
            nx = (x - 12.0) / 5.2
            ny = (y - 14.5) / 7.2
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.78:
                    # Studded leather rim + iron tacks
                    tack = ((x + y) % 3 == 0)
                    cv.p(x, y, C("darkwood", 1) if tack else C("wood", 3))
                elif r2 <= 0.42:
                    # Crisp Sam-Taegeuk (삼태극) swirl in center of drumhead (red, blue, yellow — ZERO text!)
                    ang = math.atan2(ny, nx) + 0.9 * math.sqrt(r2)
                    sector = int(((ang + math.pi) / (2.0 * math.pi)) * 3.0) % 3
                    if sector == 0:
                        cv.p(x, y, C("red", 3 if ny < 0 else 2))
                    elif sector == 1:
                        cv.p(x, y, C("blue", 4 if ny < 0 else 3))
                    else:
                        cv.p(x, y, C("yellow", 4 if ny < 0 else 3))
                else:
                    # Aged warm rawhide drum skin with top-left light falloff
                    cv.p(x, y, C("cream", 5 if (nx + ny < -0.2) else (4 if ny < 0.4 else 3)))

    # Colorful mudang silk tassel hanging from top drum ring
    cv.vline(10, 4, 6, C("yellow", 4))
    cv.p(9, 5, C("red", 3))
    cv.p(9, 6, C("blue", 4))

    # 4) Hanging Hammered Brass Gong (징, center=(23.5, 15.5), r=4.2) + Cloth-Head Mallet
    # Red suspension cords from crossbar
    cv.vline(22, 7, 11, C("red", 3))
    cv.vline(25, 7, 11, C("red", 2))
    for y in range(11, 21):
        for x in range(19, 28):
            dx = (x - 23.2) / 4.0
            dy = (y - 15.5) / 4.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.75:
                    cv.p(x, y, C("cha", 1))
                elif r2 <= 0.18:
                    cv.p(x, y, C("yellow", 5))  # central hammered boss
                else:
                    shine = (dx + dy < -0.25)
                    cv.p(x, y, C("yellow", 4) if shine else C("cha", 5 if dy < 0.2 else 4))

    # Padded mallet (징채/북채) leaning against central post (x=15..21, y=19..28)
    cv.line(16, 27, 21, 20, C("cedar", 4))
    cv.line(17, 27, 21, 21, C("darkwood", 1))
    # Soft white cloth-wrapped mallet head with red tie band
    cv.rect(20, 18, 22, 20, C("white", 5))
    cv.p(21, 19, C("red", 3))

    return cv


# ============================================================================
# 9. oz-f18-prop-quarantine-watchtower (3x4 = 48x64px, structure)
#    방역 초소 철제 감시 망루
# ============================================================================
def _draw_sandbag(cv: Canvas, x: int, y: int, w: int = 7, h: int = 4, seed: int = 1) -> None:
    """Plump 3/4 khaki/straw sandbag with tied neck seam & top-left sunlight."""
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1) and dy in (0, h - 1)) and w >= 5:
                continue
            if dy == h - 1 or dx == w - 1:
                col = C("straw", 0)
            elif dy == 0:
                col = C("straw", 4 if dx < w - 2 else 3)
            elif dy == 1 and 1 <= dx <= w - 3:
                col = C("yellow", 3 if (_hnoise(x + dx, y + dy, seed) % 2 == 0) else 4)
            else:
                col = C("straw", 2 if dx > w // 2 else 3)
            cv.p(x + dx, y + dy, col)


def build_quarantine_watchtower() -> Canvas:
    cv = Canvas(48, 64)

    # 1) 2-Tone Ground Contact Shadow & Concrete Footing Pads (y=51..61)
    _draw_shadow_oval(cv, 24.5, 56.5, 19.5, 4.5)

    # Back footing pads (y=50..53) & Front footing pads (y=56..60)
    for fx, fy in ((11, 50), (32, 50), (6, 56), (36, 56)):
        cv.rect(fx, fy, fx + 5, fy + 3, C("concrete", 0))
        cv.hline(fx + 1, fx + 4, fy + 1, C("concrete", 4))
        cv.hline(fx + 1, fx + 4, fy + 2, C("concrete", 2))

    # 2) Back Pair of Steel Scaffolding Columns & Back X-Braces (x=12..14, x=33..35, y=18..51)
    for bx in (12, 33):
        for y in range(18, 51):
            cv.p(bx, y, C("steel", 0))
            cv.p(bx + 1, y, C("steel", 2))
            cv.p(bx + 2, y, C("steel", 0))
    cv.line(14, 22, 33, 36, C("steel", 1))
    cv.line(33, 22, 14, 36, C("steel", 1))
    cv.line(14, 36, 33, 49, C("steel", 1))
    cv.line(33, 36, 14, 49, C("steel", 1))
    cv.hline(13, 34, 36, C("steel", 2))

    # Side 3/4 perspective struts connecting back columns to front columns
    for y_back, y_front in ((20, 24), (35, 39), (49, 54)):
        cv.line(8, y_front, 13, y_back, C("steel", 2))
        cv.line(38, y_front, 34, y_back, C("steel", 1))

    # 3) Front Steel X-Bracing, Mid Girders & Front Angle-Iron Columns (x=7..10, x=37..40, y=22..57)
    # Front X-braces (two vertical bays: y=24..40 and y=40..55)
    for ya, yb in ((25, 39), (41, 55)):
        cv.line(10, ya, 37, yb, C("steel", 3))
        cv.line(10, ya + 1, 37, yb + 1, C("steel", 0))
        cv.line(37, ya, 10, yb, C("steel", 3))
        cv.line(37, ya + 1, 10, yb + 1, C("steel", 0))

    # Horizontal front girder with yellow-dark diagonal quarantine hazard stripe (y=39..42, ZERO text!)
    cv.rect(8, 39, 39, 42, C("steel", 0))
    for x in range(9, 39):
        stripe = ((x + 0) // 2) % 2 == 0
        cv.p(x, 40, C("yellow", 4) if stripe else C("kuro", 1))
        stripe2 = ((x + 1) // 2) % 2 == 0
        cv.p(x, 41, C("yellow", 3) if stripe2 else C("kuro", 0))

    # Front steel columns with rust weathering spots
    for fx in (7, 37):
        for y in range(21, 57):
            rust = _hnoise(fx, y, 503) % 9 == 0
            cv.p(fx, y, C("steel", 0))
            cv.p(fx + 1, y, C("cha", 3) if rust else C("steel", 5 if fx == 7 else 4))
            cv.p(fx + 2, y, C("cha", 2) if rust else C("steel", 3))
            cv.p(fx + 3, y, C("steel", 0))

    # 4) Vertical Steel Access Ladder (x=19..25, y=21..59)
    for y in range(21, 59):
        cv.p(19, y, C("steel", 0))
        cv.p(20, y, C("steel", 5))
        cv.p(24, y, C("steel", 4))
        cv.p(25, y, C("steel", 0))
        if y % 4 == 1:
            cv.hline(21, 23, y, C("steel", 5))
            cv.hline(21, 23, y + 1, C("steel", 1))

    # Base sandbag reinforcement pile around left leg (x=4..16, y=53..59)
    _draw_sandbag(cv, 4, 55, w=7, h=4, seed=11)
    _draw_sandbag(cv, 10, 56, w=7, h=4, seed=12)
    _draw_sandbag(cv, 6, 52, w=7, h=4, seed=13)

    # 5) 3/4 Top Lookout Platform Deck & Sandbagged Perimeter Parapet (y=7..24, x=5..42)
    # Back guardrail & rear sandbag wall (y=7..13, x=9..38)
    cv.rect(9, 7, 38, 12, C("steel", 0))
    cv.hline(10, 37, 8, C("steel", 5))
    for sx in (10, 17, 24, 31):
        _draw_sandbag(cv, sx, 9, w=7, h=4, seed=20 + sx)

    # 3/4 Walkable diamond-plate steel & timber lookout deck floor (y=12..21, x=7..40)
    for y in range(12, 22):
        inset = max(0, (16 - y) // 2)
        xl = 6 + inset
        xr = 41 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                cv.p(x, y, C("steel", 0))
            else:
                checker = (x + y) % 3 == 0
                cv.p(x, y, C("steel", 4 if checker else 3))

    # Open trapdoor hatch head at top of ladder (x=19..25, y=17..20)
    cv.rect(19, 17, 25, 20, C("kuro", 0))
    cv.hline(19, 25, 17, C("steel", 2))

    # Left & right side sandbags + front sandbag breastwork (leaving ladder gap at x=19..25!)
    _draw_sandbag(cv, 6, 13, w=6, h=4, seed=31)
    _draw_sandbag(cv, 36, 13, w=6, h=4, seed=32)
    _draw_sandbag(cv, 5, 17, w=7, h=4, seed=33)
    _draw_sandbag(cv, 12, 18, w=7, h=4, seed=34)
    _draw_sandbag(cv, 26, 18, w=7, h=4, seed=35)
    _draw_sandbag(cv, 33, 17, w=8, h=4, seed=36)

    # Steel platform fascia & front safety rail (y=21..24)
    cv.hline(5, 42, 21, C("steel", 1))
    cv.hline(5, 42, 22, C("steel", 3))
    cv.hline(5, 42, 23, C("steel", 0))
    # Front waist handrail posts & top rail (y=14..18)
    for rx in (6, 18, 26, 41):
        cv.vline(rx, 13, 21, C("steel", 4 if rx < 25 else 3))
    cv.hline(6, 18, 14, C("steel", 5))
    cv.hline(26, 41, 14, C("steel", 5))

    # 6) Swivel Quarantine Searchlight (탐조등, x=33..44, y=3..13) + Amber Strobe Beacon (x=8..11, y=4..7)
    # Amber warning strobe on NW post
    cv.rect(8, 4, 11, 7, C("orange", 1))
    cv.p(9, 4, C("yellow", 5))
    cv.p(10, 4, C("orange", 4))
    cv.p(9, 5, C("yellow", 4))
    cv.p(10, 5, C("orange", 3))

    # Heavy barrel searchlight aimed SE with glowing pale-cyan/white halogen lens
    cv.vline(36, 10, 14, C("steel", 2))
    cv.vline(37, 10, 14, C("steel", 4))
    cv.rect(33, 4, 43, 10, C("steel", 0))
    cv.hline(34, 41, 5, C("steel", 5))   # top housing highlight
    cv.hline(34, 40, 6, C("steel", 3))
    cv.hline(34, 40, 7, C("steel", 2))
    cv.hline(34, 40, 8, C("steel", 1))
    # Glowing round front lens face on right/SE side (x=40..43, y=5..9)
    cv.rect(40, 5, 43, 9, C("glass", 4))
    cv.rect(41, 6, 42, 8, C("white", 6))
    cv.p(43, 6, C("glass", 6))
    cv.p(43, 7, C("white", 6))
    cv.p(43, 8, C("glass", 5))

    return cv


# ============================================================================
# 10. oz-f18-prop-shopping-cart-barricade (3x2 = 48x32px, low_furniture)
#     쇠사슬 묶인 마트 카트 바리케이드
# ============================================================================
def _draw_tire_chunk(cv: Canvas, cx: int, cy: int, rx: int = 4, ry: int = 3) -> None:
    """Dark rubber car tire stuffed inside/against shopping cart barricade."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2
            if d <= 1.0:
                if d <= 0.25:
                    cv.p(x, y, C("steel", 2))  # inner hub
                elif d >= 0.72:
                    cv.p(x, y, C("kuro", 0))
                else:
                    tread = (x + y) % 2 == 0
                    cv.p(x, y, C("asphalt", 3 if (y < cy and tread) else 1))


def _draw_wire_cart(
    cv: Canvas, x0: int, y0: int, w: int, h: int, handle_ramp: str, handle_left: bool = True
) -> None:
    """3/4 Wire-mesh supermarket shopping cart basket + undercarriage + caster wheels."""
    # Undercarriage frame & 4 caster wheels
    wy = y0 + h + 2
    cv.hline(x0 + 2, x0 + w - 2, y0 + h, C("steel", 3))
    cv.hline(x0 + 2, x0 + w - 2, y0 + h + 1, C("steel", 1))
    for wx in (x0 + 2, x0 + 5, x0 + w - 5, x0 + w - 2):
        cv.rect(wx, wy, wx + 1, wy + 1, C("kuro", 0))
        cv.p(wx, wy, C("steel", 3))

    # Wire basket outline + open chrome mesh grid
    # Top 3/4 rim rectangle (3px deep)
    cv.hline(x0 + 1, x0 + w - 1, y0, C("steel", 5))
    cv.hline(x0, x0 + w, y0 + 1, C("coolwhite", 4))
    cv.hline(x0, x0 + w, y0 + 2, C("steel", 4))

    # Front & side wire grid (y0+3 .. y0+h-1)
    for y in range(y0 + 3, y0 + h):
        taper = (y - (y0 + 3)) // 4
        xl = x0 + taper
        xr = x0 + w - taper
        cv.p(xl, y, C("steel", 1))
        cv.p(xr, y, C("steel", 1))
        for x in range(xl + 1, xr):
            is_v_wire = (x - x0) % 3 == 0
            is_h_wire = (y - y0) % 3 == 0
            if is_v_wire and is_h_wire:
                cv.p(x, y, C("coolwhite", 5))
            elif is_v_wire or is_h_wire:
                cv.p(x, y, C("steel", 4 if x < x0 + w // 2 else 3))

    cv.hline(x0 + 1, x0 + w - 1, y0 + h - 1, C("steel", 2))

    # Colored plastic supermarket push-handle bar (red or blue)
    hx = x0 - 1 if handle_left else x0 + w
    cv.vline(hx, y0 - 2, y0 + 3, C("steel", 3))
    cv.rect(hx - (1 if handle_left else 0), y0 - 3, hx + (0 if handle_left else 1), y0 - 1, C(handle_ramp, 3))
    cv.p(hx, y0 - 3, C(handle_ramp, 4))


def build_shopping_cart_barricade() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Continuous 2-Tone Alley Ground Contact Shadow (y=26..30)
    _draw_shadow_oval(cv, 12.0, 27.5, 10.0, 2.2)
    _draw_shadow_oval(cv, 25.0, 27.5, 10.5, 2.4)
    _draw_shadow_oval(cv, 37.5, 27.5, 9.0, 2.2)

    # 2) Dark Stuffed Cargo Inside Carts (Tires & Splintered Pallet Planks Drawn First Behind Wire Mesh!)
    _draw_tire_chunk(cv, 10, 13, rx=4, ry=3)
    _draw_tire_chunk(cv, 22, 12, rx=4, ry=4)
    _draw_tire_chunk(cv, 36, 15, rx=4, ry=3)

    # Wooden pallet planks wedged diagonally inside & behind baskets
    for i in range(16):
        cv.hline(6 + i, 8 + i, 19 - i // 2, C("cedar", 4))
        cv.p(9 + i, 19 - i // 2, C("wood", 2))
    for i in range(15):
        cv.hline(25 + i, 27 + i, 8 + i // 2, C("cedar", 4))
        cv.p(28 + i, 8 + i // 2, C("wood", 1))

    # 3) Three Interlocked Wire Supermarket Carts Blocking the 48px Span
    # Cart 1 (Left, red plastic handle on left): x=4..18, y=9..23
    _draw_wire_cart(cv, 4, 9, 14, 14, handle_ramp="red", handle_left=True)
    # Cart 2 (Center, blue plastic handle, nested slightly higher): x=16..31, y=7..22
    _draw_wire_cart(cv, 16, 7, 15, 15, handle_ramp="blue", handle_left=False)
    # Cart 3 (Right, overturned/wedged on its side with red child-seat flap): x=30..44, y=10..24
    _draw_wire_cart(cv, 30, 10, 14, 14, handle_ramp="red", handle_left=False)
    # Red plastic child-seat flap inside Cart 2 & Cart 3
    cv.rect(26, 9, 28, 13, C("red", 3))
    cv.rect(32, 12, 34, 16, C("blue", 3))

    # Extra splintered wooden barricade board nailed across front of carts (x=7..40, y=15..17)
    for x in range(7, 41):
        dy = (x - 24) // 12
        by = 15 + dy
        cv.p(x, by - 1, C("darkwood", 0))
        cv.p(x, by, C("cedar", 5 if x % 5 != 0 else 4))
        cv.p(x, by + 1, C("wood", 3))
        cv.p(x, by + 2, C("darkwood", 1))

    # 4) Heavy Iron Link Chain + Brass Padlock Binding All Three Carts Together (x=3..44, y=18..22)
    for x in range(3, 45):
        sag = int(round(1.6 * math.sin((x - 3) * math.pi / 20.0)))
        cy = 19 + abs(sag)
        is_open_link = (x % 3 == 1)
        cv.p(x, cy - 1, C("steel", 0))
        cv.p(x, cy, C("coolwhite", 5) if not is_open_link else C("steel", 2))
        cv.p(x, cy + 1, C("steel", 4 if is_open_link else 1))
        cv.p(x, cy + 2, C("steel", 0))

    # Heavy brass padlock hanging at center knot (x=23..25, y=20..24)
    cv.rect(23, 21, 25, 24, C("cha", 1))
    cv.p(24, 20, C("steel", 5))
    cv.p(23, 22, C("yellow", 5))
    cv.p(24, 22, C("yellow", 4))
    cv.p(23, 23, C("cha", 5))
    cv.p(24, 23, C("cha", 3))

    return cv


# ============================================================================
# 11. oz-f18-prop-funeral-wreath-trio (3x3 = 48x48px, tall_furniture)
#     쓰러진 백국화 화환 열 (ZERO Text/Hanja!)
# ============================================================================
def _draw_chrysanthemum_bloom(cv: Canvas, cx: int, cy: int, r: int = 2, seed: int = 0) -> None:
    """Crisp white/ivory chrysanthemum blossom cluster with subtle pale center."""
    if r == 1:
        cv.p(cx, cy, C("white", 6))
        cv.p(cx - 1, cy, C("white", 4))
        cv.p(cx + 1, cy, C("coolwhite", 3))
        cv.p(cx, cy - 1, C("white", 5))
        cv.p(cx, cy + 1, C("coolwhite", 2))
        return
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) > 3:
                continue
            if dx == 0 and dy == 0:
                cv.p(cx, cy, C("yellow", 5 if seed % 2 == 0 else 4))
            elif dx + dy < 0:
                cv.p(cx + dx, cy + dy, C("white", 6 if abs(dx) + abs(dy) == 1 else 5))
            else:
                cv.p(cx + dx, cy + dy, C("coolwhite", 4 if abs(dx) + abs(dy) == 1 else 2))


def _draw_upright_wreath(cv: Canvas, cx: int, y_top: int) -> None:
    """Tall Korean 3-tier white chrysanthemum condolence stand (근조 3단 화환) with 100% BLANK silk ribbons."""
    # 1) Wood/bamboo tripod easel legs (y_top+14 .. y_top+39)
    for i in range(25):
        ly = y_top + 14 + i
        spread = 2 + (i * 5) // 24
        cv.p(cx - spread, ly, C("wood", 4))
        cv.p(cx - spread + 1, ly, C("darkwood", 1))
        cv.p(cx + spread, ly, C("wood", 3))
        cv.p(cx + spread + 1, ly, C("darkwood", 0))
        if i < 21:
            cv.p(cx, ly, C("darkwood", 2))  # rear third tripod leg
    # Horizontal easel brace
    cv.hline(cx - 5, cx + 5, y_top + 31, C("wood", 3))
    cv.hline(cx - 5, cx + 5, y_top + 32, C("darkwood", 0))

    # 2) Tier 3 (Lower green fern pad + white mums, y_top+27..y_top+32)
    cv.ellipse_fill(cx, y_top + 29.5, 5.8, 2.8, C("foliage", 0))
    cv.ellipse_fill(cx, y_top + 29.2, 5.0, 2.2, C("foliage", 2))
    for bx, by in ((cx - 3, y_top + 29), (cx, y_top + 29), (cx + 3, y_top + 29)):
        _draw_chrysanthemum_bloom(cv, bx, by, r=1, seed=bx)

    # 3) Tier 2 (Middle green fern pad + white mums, y_top+20..y_top+25)
    cv.ellipse_fill(cx, y_top + 22.5, 6.2, 3.0, C("foliage", 0))
    cv.ellipse_fill(cx, y_top + 22.2, 5.4, 2.3, C("foliage", 3))
    for bx, by in ((cx - 3, y_top + 22), (cx, y_top + 21), (cx + 3, y_top + 22), (cx, y_top + 23)):
        _draw_chrysanthemum_bloom(cv, bx, by, r=1, seed=bx + 7)

    # 4) Tier 1 (Large top circular chrysanthemum wreath ring, center=(cx, y_top+9), r_out=7.2, r_in=2.2)
    for y in range(y_top, y_top + 19):
        for x in range(cx - 8, cx + 9):
            d = math.hypot((x - cx) / 7.2, (y - (y_top + 9.0)) / 7.8)
            if 0.28 <= d <= 1.04:
                if d >= 0.90 or d <= 0.35:
                    cv.p(x, y, C("foliage", 0))
                else:
                    n = _hnoise(x, y, 601 + cx) % 4
                    cv.p(x, y, C("foliage", 3 if (x + y < cx + y_top + 9 and n < 2) else (2 if n < 3 else 1)))

    # Ring of dense white chrysanthemum blooms around Tier 1
    for deg in range(0, 360, 36):
        rad = math.radians(deg)
        bx = int(round(cx + 4.7 * math.cos(rad)))
        by = int(round((y_top + 9.0) + 5.2 * math.sin(rad)))
        _draw_chrysanthemum_bloom(cv, bx, by, r=2 if deg % 72 == 0 else 1, seed=deg + cx)

    # 5) Twin Splayed Blank White & Somber Black Condolence Ribbons (100% BLANK — ZERO text!)
    # Black mourning bow knot at base of top wreath ring
    cv.rect(cx - 2, y_top + 13, cx + 2, y_top + 15, C("kuro", 1))
    cv.p(cx, y_top + 14, C("kuro", 3))
    # Gently splayed left & right vertical silk streamers framing the 3 floral tiers cleanly
    for i in range(19):
        ry = y_top + 15 + i
        splay = 2 + (i // 5)  # splays smoothly from offset 2 to 5 so center flowers stay visible
        lx = cx - splay - 2
        rx = cx + splay
        # Left blank white/black-trimmed ribbon
        cv.p(lx, ry, C("kuro", 1))
        cv.p(lx + 1, ry, C("white", 6 if i < 10 else 5))
        cv.p(lx + 2, ry, C("coolwhite", 4 if i < 12 else 3))
        # Right blank white/black-trimmed ribbon
        cv.p(rx, ry, C("white", 5 if i < 10 else 4))
        cv.p(rx + 1, ry, C("coolwhite", 3))
        cv.p(rx + 2, ry, C("kuro", 1))


def build_funeral_wreath_trio() -> Canvas:
    cv = Canvas(48, 48)

    # 1) 2-Tone Ground Contact Shadows (y=40..46)
    _draw_shadow_oval(cv, 9.5, 42.5, 7.0, 2.2)
    _draw_shadow_oval(cv, 23.0, 41.5, 7.0, 2.2)
    _draw_shadow_oval(cv, 36.5, 39.5, 9.5, 4.5)

    # 2) Upright Stand 2 (Center-Back: cx=23, y_top=2) & Upright Stand 1 (Left-Front: cx=9, y_top=4)
    _draw_upright_wreath(cv, 23, 2)
    _draw_upright_wreath(cv, 9, 4)

    # 3) Fallen / Knocked-Over 3rd Wreath Stand on Right Ground (x=28..46, y=21..45)
    # Splintered bamboo tripod legs sticking out toward top-right (x=32..46, y=20..34)
    cv.line(33, 33, 45, 21, C("cedar", 4))
    cv.line(34, 33, 45, 22, C("darkwood", 1))
    cv.line(31, 35, 46, 28, C("wood", 3))
    cv.line(31, 36, 46, 29, C("darkwood", 0))
    cv.line(35, 37, 44, 38, C("cedar", 3))

    # Fallen 3/4 tilted oval wreath lying flat-ish on pavement (center=(36.5, 36.0), rx=8.0, ry=5.2)
    for y in range(30, 43):
        for x in range(28, 46):
            d = math.hypot((x - 36.5) / 8.0, (y - 36.0) / 5.2)
            if 0.25 <= d <= 1.04:
                if d >= 0.88 or y >= 41:
                    cv.p(x, y, C("foliage", 0))
                else:
                    cv.p(x, y, C("foliage", 3 if y < 36 else 1))

    # Crushed white chrysanthemum blooms around the fallen wreath + scattered loose petals on ground
    for bx, by, br in (
        (31, 35, 2), (35, 32, 2), (40, 33, 1), (42, 36, 2),
        (38, 39, 2), (33, 39, 1), (29, 43, 1), (43, 43, 1),
    ):
        _draw_chrysanthemum_bloom(cv, bx, by, r=br, seed=bx + by)

    # Loose scattered white petals on asphalt
    for px, py in ((27, 44), (32, 44), (33, 45), (40, 44), (45, 42)):
        cv.p(px, py, C("white", 5))
        cv.p(px + 1, py, C("coolwhite", 2))

    # Crumpled blank white & black silk ribbon draped diagonally over the fallen wreath (ZERO text!)
    for i in range(12):
        rx = 31 + i
        ry = 34 + (i * 2) // 3
        cv.p(rx, ry - 1, C("kuro", 1))
        cv.p(rx, ry, C("white", 5 if i < 7 else 4))
        cv.p(rx, ry + 1, C("coolwhite", 3))

    return cv


# ============================================================================
# 12. oz-f18-prop-bloodstained-gurney-out (3x2 = 48x32px, low_furniture)
#     병원 마당 방치 응급 카트
# ============================================================================
def build_bloodstained_gurney_out() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Cracked Pavement Patch & 2-Tone Ground Contact Shadow (y=20..30)
    _draw_shadow_oval(cv, 19.5, 25.5, 16.5, 4.0)
    _draw_shadow_oval(cv, 39.5, 25.0, 6.0, 2.5)
    # Subtle broken asphalt crack line & pebbles under the abandoned gurney
    for cx, cy in ((6, 27), (7, 27), (8, 28), (24, 28), (25, 29), (26, 29), (33, 27)):
        cv.p(cx, cy, C("asphalt", 0))

    # 2) Collapsed / Tilted Tubular Aluminum Ambulance Gurney Frame (x=3..34, y=7..28)
    # Tilted left-downward (left head end dropped to ground on broken wheel, right foot end raised!)
    # Scissor X-legs & lower undercarriage rails
    cv.line(7, 25, 29, 23, C("steel", 2))
    cv.line(9, 15, 27, 25, C("steel", 4))
    cv.line(9, 16, 27, 26, C("steel", 1))
    cv.line(9, 25, 27, 13, C("steel", 5))
    cv.line(9, 26, 27, 14, C("steel", 1))

    # 4 ambulance caster wheels (with orange/red medical wheel locks)
    for wx, wy in ((5, 25), (12, 23), (25, 24), (30, 21)):
        cv.rect(wx, wy, wx + 2, wy + 2, C("kuro", 0))
        cv.p(wx + 1, wy, C("orange", 4))
        cv.p(wx, wy + 1, C("steel", 4))

    # 3) 3/4 Tilted Padded Hospital Mattress, Pillow & Bloodstains (x=3..33, y=7..19)
    # Mattress slopes subtly from y=10..18 on left (x=4) up to y=7..15 on right (x=32)
    for x in range(4, 33):
        lift = (x - 4) // 9  # 0..3 px tilt upward toward right
        yt = 10 - lift
        yb = 17 - lift

        # Outer tubular aluminum frame rim around mattress
        cv.p(x, yt - 1, C("steel", 1))
        cv.p(x, yb + 1, C("steel", 4))
        cv.p(x, yb + 2, C("steel", 0))

        for y in range(yt, yb + 1):
            if x in (4, 32):
                col = C("coolwhite", 1)
            elif y == yt:
                col = C("white", 6)
            elif y == yb:
                col = C("coolwhite", 2)
            else:
                col = C("white", 5 if y <= yt + 3 else 4)
            cv.p(x, y, col)

    # Raised foam head-pillow on left end (x=5..11, y=9..15)
    cv.rect(5, 9, 11, 15, C("coolwhite", 1))
    cv.rect(6, 10, 10, 14, C("white", 6))
    cv.hline(6, 10, 14, C("coolwhite", 3))

    # Dried crimson bloodstains & smears across mattress & pillow (red[0..3], brick[1..3])
    blood_blobs = [
        (8, 12, 2), (9, 12, 1), (9, 13, 2),
        (14, 11, 2), (15, 11, 1), (16, 11, 0), (17, 11, 1), (18, 12, 2),
        (13, 12, 3), (14, 12, 1), (15, 12, 0), (16, 12, 1), (17, 12, 2), (19, 12, 3),
        (14, 13, 2), (15, 13, 1), (16, 13, 2), (17, 13, 3),
        (22, 10, 2), (23, 10, 1), (23, 11, 2), (24, 11, 3),
    ]
    for bx, by, bidx in blood_blobs:
        cv.p(bx, by, C("red", bidx))

    # Crumpled blood-flecked hospital sheet hanging down over front rail (x=13..22, y=15..23)
    for x in range(13, 23):
        drop = 22 if 15 <= x <= 19 else 20
        for y in range(15, drop + 1):
            if x in (13, 22) or y == drop:
                cv.p(x, y, C("coolwhite", 1))
            elif (x in (16, 17) and 16 <= y <= 19):
                cv.p(x, y, C("red", 1 if y == 17 else 2))
            else:
                fold = (x + y) % 3
                cv.p(x, y, C("white", 5 if fold == 0 else 3))

    # Folded chrome side safety rail along front edge
    cv.line(7, 16, 29, 13, C("steel", 6))
    for rx in (8, 15, 22, 28):
        ry = 16 - (rx - 7) // 7
        cv.vline(rx, ry, ry + 2, C("steel", 4))

    # 4) Green Medical Oxygen Cylinder Cart on Right (x=34..45, y=4..26)
    # Wheeled steel L-frame hand truck
    cv.vline(42, 6, 24, C("steel", 4))
    cv.vline(43, 6, 24, C("steel", 1))
    cv.hline(41, 45, 6, C("steel", 5))  # push handle
    cv.hline(35, 43, 24, C("steel", 3))  # toe plate
    cv.hline(35, 43, 25, C("steel", 0))
    cv.rect(41, 24, 43, 26, C("kuro", 0))
    cv.p(42, 25, C("steel", 4))

    # Tall green medical O2 cylinder (x=36..41, y=5..24) with white medical shoulder dome
    cv.rect(36, 7, 41, 24, C("green", 0))
    for y in range(8, 24):
        is_shoulder = y <= 10
        cv.p(37, y, C("white", 6) if is_shoulder else C("green", 4))
        cv.p(38, y, C("white", 5) if is_shoulder else C("green", 3))
        cv.p(39, y, C("coolwhite", 3) if is_shoulder else C("green", 2))
        cv.p(40, y, C("coolwhite", 2) if is_shoulder else C("green", 1))
    # Brass pressure regulator valve & gauge dial on top (y=3..7)
    cv.rect(38, 4, 39, 7, C("yellow", 3))
    cv.p(38, 4, C("yellow", 5))
    cv.rect(35, 4, 37, 6, C("steel", 1))
    cv.p(36, 5, C("white", 6))  # pressure gauge face
    # Coiled clear-cyan oxygen tubing trailing from tank onto gurney (x=28..37, y=7..16)
    for tx, ty in ((35, 7), (34, 8), (33, 10), (32, 11), (31, 12), (30, 12), (29, 11), (28, 10)):
        cv.p(tx, ty, C("glass", 5))

    # 5) Torn Yellow Quarantine Caution Tape Draped Across Gurney & Pavement (ZERO text!)
    tape_pts = [
        (3, 21), (4, 21), (5, 20), (6, 20), (7, 19), (8, 19), (9, 18), (10, 18),
        (11, 18), (12, 19), (22, 22), (23, 23), (24, 24), (25, 25), (26, 26),
        (27, 26), (28, 27), (29, 27), (30, 27), (31, 28), (32, 28),
        (36, 16), (37, 16), (38, 17), (39, 17), (40, 17), (41, 17),
    ]
    for idx_t, (tx, ty) in enumerate(tape_pts):
        hazard = (idx_t % 3 == 0)
        cv.p(tx, ty, C("kuro", 1) if hazard else C("yellow", 5))
        cv.p(tx, ty + 1, C("yellow", 3) if hazard else C("yellow", 4))

    return cv


# ============================================================================
# Registry, Metadata & Structural Assertions
# ============================================================================
BUILDERS: list[tuple[str, object, tuple[int, int]]] = [
    ("oz-f18-str-mountain-rope-bridge-h.png", build_mountain_rope_bridge_h, (80, 48)),
    ("oz-f18-str-mountain-stone-bridge-v.png", build_mountain_stone_bridge_v, (48, 80)),
    ("oz-f18-str-sealed-tunnel-mouth.png", build_sealed_tunnel_mouth, (80, 64)),
    ("oz-f18-str-giwa-stone-wall-h.png", build_giwa_stone_wall_h, (48, 32)),
    ("oz-f18-str-giwa-stone-wall-v.png", build_giwa_stone_wall_v, (16, 48)),
    ("oz-f18-prop-stone-lantern-seokdeung.png", build_stone_lantern_seokdeung, (32, 48)),
    ("oz-f18-prop-cursed-mirror-stand.png", build_cursed_mirror_stand, (32, 48)),
    ("oz-f18-prop-ritual-drum-buk.png", build_ritual_drum_buk, (32, 32)),
    ("oz-f18-prop-quarantine-watchtower.png", build_quarantine_watchtower, (48, 64)),
    ("oz-f18-prop-shopping-cart-barricade.png", build_shopping_cart_barricade, (48, 32)),
    ("oz-f18-prop-funeral-wreath-trio.png", build_funeral_wreath_trio, (48, 48)),
    ("oz-f18-prop-bloodstained-gurney-out.png", build_bloodstained_gurney_out, (48, 32)),
]

METADATA_V39: list[dict] = [
    {
        "id": "oz-f18-str-mountain-rope-bridge-h",
        "name": "산골 계곡 출렁 나무다리 가로",
        "type": "structure",
        "w": 5,
        "h": 3,
        "place": "ground",
        "tags": [
            "occult-zombie",
            "structure",
            "bridge",
            "rope-bridge",
            "mountain",
            "geumjul",
            "horizontal",
            "ground",
        ],
        "description": "상·하단 행(dy=0, dy=2)의 통나무 말뚝과 한지 코사리·홍고추·숯을 꿴 새끼 금줄 난간 사이로 보행 가능한 풍화 널빤지 상판(dy=1)이 이어지는 산골 계곡 출렁 나무다리 가로.",
    },
    {
        "id": "oz-f18-str-mountain-stone-bridge-v",
        "name": "이끼 낀 산사 돌다리 세로",
        "type": "structure",
        "w": 3,
        "h": 5,
        "place": "ground",
        "tags": [
            "occult-zombie",
            "structure",
            "bridge",
            "stone-bridge",
            "temple",
            "moss",
            "vertical",
            "ground",
        ],
        "description": "연꽃 보주 엄지기둥과 이끼 낀 화강석 돌난간(dx=0, dx=2) 및 홍예 아치 측면 사이로 저대비 연화 문양 판석 보행로(dx=1)가 남북으로 놓인 산사 돌다리 세로.",
    },
    {
        "id": "oz-f18-str-sealed-tunnel-mouth",
        "name": "금줄·철판 봉쇄 폐터널 입구",
        "type": "structure",
        "w": 5,
        "h": 4,
        "tags": [
            "occult-zombie",
            "structure",
            "tunnel",
            "cave",
            "sealed",
            "geumjul",
            "talisman",
            "barricade",
        ],
        "description": "이끼 낀 암벽 비탈과 3/4 콘크리트 갱문 입구를 녹슨 파형 철판, X자 각목, 무문자 주사 부적, 한지 코사리 새끼 금줄로 겹겹이 봉쇄한 폐터널 입구.",
    },
    {
        "id": "oz-f18-str-giwa-stone-wall-h",
        "name": "기와 얹은 신당 돌담 가로",
        "type": "structure",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "structure",
            "wall",
            "fence",
            "giwa",
            "shrine",
            "stone-wall",
            "horizontal",
        ],
        "description": "용마루와 암키와·수키와·수막새 골이 살아 있는 3/4 전통 기와 지붕 상판 아래 황토 줄눈과 자연석·와편을 가로 심리스로 쌓은 신당 돌담 가로.",
    },
    {
        "id": "oz-f18-str-giwa-stone-wall-v",
        "name": "기와 얹은 신당 돌담 세로",
        "type": "structure",
        "w": 1,
        "h": 3,
        "tags": [
            "occult-zombie",
            "structure",
            "wall",
            "fence",
            "giwa",
            "shrine",
            "stone-wall",
            "vertical",
        ],
        "description": "남북으로 이어지는 용마루·기와 지붕 상판과 동측 황토 호박돌 측면 및 동향 접지 그림자를 세로 심리스로 조형한 1x3 신당 돌담 세로.",
    },
    {
        "id": "oz-f18-prop-stone-lantern-seokdeung",
        "name": "창백한 불빛 사찰 석등",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "prop",
            "lantern",
            "seokdeung",
            "temple",
            "shrine",
            "spirit-flame",
        ],
        "description": "보주·귀꽃 팔각 옥개석과 연화대·팔각 간주석을 갖추고 화사석 창 안에서 창백한 청록 귀불과 호박빛 불씨가 흔들리는 고찰 화강암 석등.",
    },
    {
        "id": "oz-f18-prop-cursed-mirror-stand",
        "name": "천 덮인 원혼 청동거울 대",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "prop",
            "mirror",
            "cursed",
            "ritual",
            "shaman",
            "bronze",
        ],
        "description": "청록 녹이 슨 팔화 청동거울이 조각 흑단 경대 위에 걸려 있고 우상단 절반을 붉고 흰 무속 비단 천과 무문자 부적으로 덮은 원혼 청동거울 대.",
    },
    {
        "id": "oz-f18-prop-ritual-drum-buk",
        "name": "무당 굿판 큰북·징 가대",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "occult-zombie",
            "prop",
            "drum",
            "gong",
            "ritual",
            "shaman",
            "music",
        ],
        "description": "삼태극 문양이 그려진 주칠 통북과 붉은 끈에 매단 황동 징, 흰 천을 감은 징채를 목재 가대에 함께 거치한 무당 굿판 큰북·징 가대.",
    },
    {
        "id": "oz-f18-prop-quarantine-watchtower",
        "name": "방역 초소 철제 감시 망루",
        "type": "structure",
        "w": 3,
        "h": 4,
        "tags": [
            "occult-zombie",
            "structure",
            "watchtower",
            "quarantine",
            "scaffolding",
            "searchlight",
            "sandbag",
        ],
        "description": "X자 트러스 철골 비계와 수직 사다리 위에 모래주머니 진지·방위 난간·고광도 탐조등·경광등을 갖춘 3/4 방역 초소 철제 감시 망루.",
    },
    {
        "id": "oz-f18-prop-shopping-cart-barricade",
        "name": "쇠사슬 묶인 마트 카트 바리케이드",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "prop",
            "barricade",
            "shopping-cart",
            "urban",
            "chain",
            "alley",
        ],
        "description": "폐타이어와 각목을 채워 넣은 철망 마트 쇼핑카트 3대를 맞물려 굵은 쇠사슬과 황동 자물쇠로 단단히 묶은 골목 봉쇄 바리케이드.",
    },
    {
        "id": "oz-f18-prop-funeral-wreath-trio",
        "name": "쓰러진 백국화 화환 열",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": [
            "occult-zombie",
            "prop",
            "wreath",
            "funeral",
            "chrysanthemum",
            "hospital",
            "memorial",
        ],
        "description": "무문자 백색·흑색 근조 리본이 달린 3단 백국화 조화 화환 두 기와 바닥에 쓰러져 꽃잎이 흩어진 화환 한 기로 구성된 백국화 화환 열.",
    },
    {
        "id": "oz-f18-prop-bloodstained-gurney-out",
        "name": "병원 마당 방치 응급 카트",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "prop",
            "gurney",
            "stretcher",
            "hospital",
            "oxygen-tank",
            "quarantine",
        ],
        "description": "한쪽 다리가 꺾여 기울어진 혈흔 묻은 구급 들것 침대와 녹색 의료용 산소통 핸드카트, 끊어진 황색 방역 테이프가 엉킨 병원 마당 방치 응급 카트.",
    },
]


def _assert_structural_invariants(filename: str, cv: Canvas) -> None:
    if filename == "oz-f18-str-mountain-rope-bridge-h.png":
        # Center walkable timber lane (dy=1: y=16..31, x=0..79) must be 100% opaque
        holes = sum(
            1 for y in range(16, 32) for x in range(80) if cv.get(x, y)[3] != 255
        )
        assert holes == 0, f"{filename}: dy=1 walkable deck has {holes} transparent px"
    elif filename == "oz-f18-str-mountain-stone-bridge-v.png":
        # Center walkable flagstone lane (dx=1: x=16..31, y=0..79) must be 100% opaque
        holes = sum(
            1 for y in range(80) for x in range(16, 32) if cv.get(x, y)[3] != 255
        )
        assert holes == 0, f"{filename}: dx=1 walkable lane has {holes} transparent px"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v39.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    # Stage inside out_dir.parent so os.replace is guaranteed same-filesystem atomic
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v39_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            _assert_structural_invariants(filename, cv)
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pb={rep.pure_black_pixels}"
            )
            if not rep.ok:
                return 1
            staged_pngs.append((stage_path, out_dir / filename))

        stage_meta = stage_dir / meta_out.name
        stage_meta.write_text(
            json.dumps(METADATA_V39, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomic os.replace into final destinations
        for src, dst in staged_pngs:
            os.replace(src, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                with Image.open(dst) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(pdir / dst.name)

        os.replace(stage_meta, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V39)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
