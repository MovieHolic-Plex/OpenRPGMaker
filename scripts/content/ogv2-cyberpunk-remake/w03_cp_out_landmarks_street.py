#!/usr/bin/env python3
"""Generate 12 Cyberpunk Neon City (`cyberpunk_city`) outdoor plaza landmarks,
neon infrastructure & street furniture remake pixel-art sprites (`cp-ogv2-prop-*`)
using the `object-gen-v2` Pure 1-Pass discipline.

Locked palette: `tiledata/cyberpunk-city/cyberpunk-fable-night.json`
Outputs (`tiledata/cyberpunk-city/ogv2-remake/outdoor/`):
  1.  cp-ogv2-prop-holo-koi-fountain.png   (64x64)
  2.  cp-ogv2-prop-holo-ad-totem-cyan.png  (32x48)
  3.  cp-ogv2-prop-holo-ad-totem-pink.png  (32x48)
  4.  cp-ogv2-prop-neon-streetlamp-l.png   (16x48)
  5.  cp-ogv2-prop-neon-streetlamp-r.png   (16x48)
  6.  cp-ogv2-prop-security-mech-turret.png(32x32)
  7.  cp-ogv2-prop-delivery-drone-pad.png  (32x32)
  8.  cp-ogv2-prop-cyber-dumpster.png      (48x32)
  9.  cp-ogv2-prop-concrete-bench-led.png  (32x32)
  10. cp-ogv2-prop-ramen-table-red.png     (32x32)
  11. cp-ogv2-prop-izakaya-table-cyan.png  (32x32)
  12. cp-ogv2-prop-atm-crypto-kiosk.png    (16x32)
"""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "tiledata" / "cyberpunk-city" / "cyberpunk-fable-night.json"
OUT_DIR = ROOT / "tiledata" / "cyberpunk-city" / "ogv2-remake" / "outdoor"
CONTACT_SHEET_PATH = Path("/tmp/cp_remake_out_b_4x.png")

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

RAMP_ALIASES: dict[str, str] = {
    "kuro": "ink",
    "steel": "vsteel",
    "glass": "vglass",
    "pink": "magenta",
}


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, cols in raw.items():
        out[k] = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
    for alias, target in RAMP_ALIASES.items():
        if alias not in out:
            out[alias] = out[target]
    return out


RAMPS: dict[str, list[RGBA]] = load_ramps()
ALLOWED_RGB: set[RGB] = load_palette(PALETTE_PATH)


def R(ramp: str, idx: int) -> RGBA:
    cols = RAMPS[ramp]
    c = cols[max(0, min(len(cols) - 1, idx))]
    if c[:3] not in ALLOWED_RGB or c[:3] == (0, 0, 0):
        raise ValueError(f"Invalid palette lookup {ramp}[{idx}] -> {c}")
    return c


OUTLINE = R("ink", 0)      # #0e0a1c crisp dark-indigo outline (never #000000)
OUTLINE_MID = R("ink", 1)  # #191330 inner dark line
SHADOW = R("tarmac", 0)    # #0c0f17 grounded base shadow


class Canvas:
    def __init__(self, w: int, h: int, bg: RGBA = TRANSPARENT) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        px = self.im.load()
        if px is None:
            raise RuntimeError("Failed to access PIL pixels")
        self.px = px

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = R(ramp, idx)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def fill_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, lo), min(self.w - 1, hi) + 1):
            self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo), min(self.h - 1, hi) + 1):
            self.px[x, y] = c

    def stroke_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        self.hline(x0, x0 + w - 1, y0, c)
        self.hline(x0, x0 + w - 1, y0 + h - 1, c)
        self.vline(x0, y0, y0 + h - 1, c)
        self.vline(x0 + w - 1, y0, y0 + h - 1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


def draw_box_3d(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str,
    *,
    top_idx: int = 4,
    hi_idx: int = 5,
    front_idx: int = 2,
    sh_idx: int = 1,
    out_col: RGBA = OUTLINE,
    chamfer: bool = True,
) -> None:
    """Draw a crisp 3/4 top-down rectangular volume with visible top plane + front elevation."""
    total_h = top_h + front_h
    x1 = x0 + w - 1
    y_split = y0 + top_h
    y1 = y0 + total_h - 1

    cv.fill_rect(x0, y0, w, total_h, out_col)
    if chamfer and w >= 8:
        cv.set(x0, y0, TRANSPARENT)
        cv.set(x1, y0, TRANSPARENT)
        cv.set(x0 + 1, y0, out_col)
        cv.set(x1 - 1, y0, out_col)
        cv.set(x0, y0 + 1, out_col)
        cv.set(x1, y0 + 1, out_col)

    cv.fill_rect(x0 + 1, y0 + 1, w - 2, max(1, top_h - 1), R(ramp, top_idx))
    cv.hline(x0 + (2 if chamfer else 1), x1 - (2 if chamfer else 1), y0 + 1, R(ramp, hi_idx))
    if top_h >= 4:
        cv.hline(x0 + 1, x1 - 1, y_split - 1, R(ramp, hi_idx))

    if front_h > 0:
        cv.hline(x0 + 1, x1 - 1, y_split, R(ramp, sh_idx))
        if front_h >= 2:
            cv.fill_rect(x0 + 1, y_split + 1, w - 2, max(1, front_h - 2), R(ramp, front_idx))
        if front_h >= 3:
            cv.hline(x0 + 1, x1 - 1, y1 - 1, R(ramp, sh_idx))
            cv.vline(x0 + 1, y_split + 1, y1 - 1, R(ramp, min(len(RAMPS[ramp]) - 1, front_idx + 1)))
            cv.vline(x1 - 1, y_split + 1, y1 - 1, R(ramp, sh_idx))


def draw_panel_inset(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    fill_c: RGBA,
    top_shadow: RGBA,
    bot_hi: RGBA,
) -> None:
    cv.fill_rect(x0, y0, w, h, fill_c)
    cv.hline(x0, x0 + w - 1, y0, top_shadow)
    cv.vline(x0, y0, y0 + h - 1, top_shadow)
    if h >= 3:
        cv.hline(x0 + 1, x0 + w - 1, y0 + h - 1, bot_hi)


def oct_span(y: int, y_top: int, y_bot: int, x_left: int, x_right: int, bev_y: int, bev_x: int) -> tuple[int, int]:
    """Return horizontal (xl, xr) span of a foreshortened 3/4 octagon at row y."""
    inset = 0
    if y < y_top + bev_y:
        dy = (y_top + bev_y) - y
        inset = round(dy * bev_x / max(1, bev_y))
    elif y > y_bot - bev_y:
        dy = y - (y_bot - bev_y)
        inset = round(dy * bev_x / max(1, bev_y))
    return x_left + inset, x_right - inset


# ===========================================================================
# 1. cp-ogv2-prop-holo-koi-fountain.png (64x64)
# ===========================================================================
def gen_holo_koi_fountain() -> Image.Image:
    """Centerpiece octagonal dark granite & brushed steel plaza fountain basin (64x64)
    filled with shimmering cyan water, projecting a luminous neon-magenta & cyan
    holographic koi fish leaping above a glowing holo-lotus emitter.
    """
    cv = Canvas(64, 64)

    # --- 1) Grounded Plaza Base Shadow & Wet-Pavement Reflection (y=53..62) ---
    for y in range(34, 63):
        xl, xr = oct_span(y, 28, 61, 2, 61, 10, 14)
        if y >= 50:
            cv.hline(xl, xr, y, SHADOW)
            if y == 62:
                cv.hline(xl + 2, xr - 2, y, R("cyanwash", 1))

    # --- 2) 3/4 Octagonal Dark Granite & Brushed Steel Basin ---
    # Top coping rim octagon: y=23..53, x=3..60, bevel=(9, 13)
    # Front 3D elevation skirt drops 8px down to y=61!
    wall_drop = 8
    # Draw front elevation wall first (for rows y_rim=38..53 extruded downward by wall_drop)
    for y_rim in range(36, 54):
        xl, xr = oct_span(y_rim, 23, 53, 3, 60, 9, 13)
        for dy in range(1, wall_drop + 1):
            yy = y_rim + dy
            for x in range(xl, xr + 1):
                if x in (xl, xr) or dy == wall_drop:
                    cv.set(x, yy, OUTLINE)
                else:
                    # 3 octagonal front facets: left angled (x < 17), center flat (17..46), right angled (x > 46)
                    if x < 17:
                        c = R("wetslate", 4 if dy < 4 else 3)
                    elif x <= 46:
                        c = R("wetslate", 2 if dy < 6 else 1)
                    else:
                        c = R("tarmac", 2 if dy < 5 else 1)
                    cv.set(x, yy, c)

    # Decorative front facet architectural details (center flat wall x=17..46, y=54..60; angled facets)
    # Vertical facet corner seams
    cv.vline(16, 53, 60, OUTLINE)
    cv.vline(17, 54, 60, R("vsteel", 4))
    cv.vline(46, 54, 60, OUTLINE)
    cv.vline(47, 53, 59, R("tarmac", 1))
    # Brushed steel lower plinth trim & recessed cyan fountain ground-wash LED slit on center front wall
    cv.hline(18, 45, 55, R("vsteel", 3))
    draw_panel_inset(cv, 21, 56, 22, 4, R("ink", 1), OUTLINE, R("vsteel", 3))
    cv.hline(23, 40, 58, R("cyan", 5))
    cv.hline(27, 36, 58, R("cyan", 7))
    # Angled side-front recessed cyan marker slits
    for i in range(5):
        cv.p(9 + i, 51 + (i // 2), "cyan", 4)
        cv.p(50 + i, 53 - (i // 2), "cyan", 3)

    # Draw 3/4 Top Coping Rim Plane (y=23..53)
    for y in range(23, 54):
        xl, xr = oct_span(y, 23, 53, 3, 60, 9, 13)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (23, 53):
                cv.set(x, y, OUTLINE)
            elif x in (xl + 1, xr - 1) or y == 24:
                # Brushed steel outer bevel highlight on upper-left, darker steel on lower-right
                cv.set(x, y, R("vsteel", 5 if (x + y < 68) else 3))
            elif y == 52:
                cv.set(x, y, R("vsteel", 5))
            else:
                # Dark polished granite coping deck
                shade = 3 if (x < 30 and y < 38) else (2 if y < 46 else 3)
                cv.set(x, y, R("stone", shade))

    # Recessed LED ring channel inlaid into octagonal granite coping rim
    for y in range(25, 52):
        xl, xr = oct_span(y, 25, 51, 6, 57, 8, 11)
        if y in (25, 51):
            cv.hline(xl + 1, xr - 1, y, R("cyan", 4 if y == 25 else 5))
        else:
            cv.p(xl, y, "cyan", 5 if x < 32 else 4)
            cv.p(xr, y, "cyan", 4)

    # Brushed-steel clamp brackets at the 8 octagon vertices
    for bx, by in ((16, 24), (47, 24), (5, 32), (58, 32), (5, 44), (58, 44), (16, 52), (47, 52)):
        cv.fill_rect(bx - 1, by, 3, 2, R("vsteel", 6))
        cv.p(bx, by, "cyan", 6)

    # --- 3) Inner Fountain Pool & 3/4 Visible Rear Inner Basin Wall (y=27..49) ---
    for y in range(27, 50):
        xl, xr = oct_span(y, 27, 49, 8, 55, 7, 10)
        cv.p(xl, y, "ink", 0)
        cv.p(xr, y, "ink", 0)
        for x in range(xl + 1, xr):
            if y == 27:
                cv.set(x, y, OUTLINE)
            elif y <= 30:
                # 3/4 interior rear granite wall dropping down to water meniscus!
                wall_c = R("wetslate", 1 if y == 28 else 2)
                if (x - xl) < 4:
                    wall_c = R("wetslate", 3)
                cv.set(x, y, wall_c)
            elif y == 31:
                # Glowing cyan water meniscus line along rear wall
                cv.set(x, y, R("cyan", 6 if 18 <= x <= 45 else 4))
            else:
                # Shimmering nocturnal cyan/teal water pool with radial luminosity around center (31.5, 40)
                dx = (x - 31.5) / 22.0
                dy = (y - 40.0) / 9.5
                dist = math.hypot(dx, dy)
                if dist < 0.35:
                    c = R("cyan", 5)
                elif dist < 0.58:
                    c = R("teal", 5)
                elif dist < 0.80:
                    c = R("teal", 4)
                else:
                    c = R("canal_petrol", 3 if y < 44 else 4)
                cv.set(x, y, c)
        if y == 49:
            cv.hline(xl + 1, xr - 1, y, OUTLINE)

    # Concentric elliptical water ripple rings & magenta holo-reflection shimmer on the water
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        # Outer ripple ring
        rx1 = round(31.5 + 17.5 * math.cos(rad))
        ry1 = round(40.5 + 6.2 * math.sin(rad))
        if 32 <= ry1 <= 48 and deg % 15 != 0:
            cv.p(rx1, ry1, "cyan", 6 if ry1 < 40 else 5)
        # Mid ripple ring (tinted magenta/pink on upper-left under leaping koi!)
        rx2 = round(31.5 + 11.5 * math.cos(rad))
        ry2 = round(40.0 + 4.2 * math.sin(rad))
        if 33 <= ry2 <= 47 and deg % 10 != 0:
            if 150 <= deg <= 320:
                cv.p(rx2, ry2, "magenta", 5)
            else:
                cv.p(rx2, ry2, "cyan", 6)

    # Small cyber-lily pads floating at outer left & right water corners
    for lx, ly in ((14, 41), (48, 38), (45, 44)):
        cv.hline(lx - 1, lx + 1, ly, R("emerald", 4))
        cv.hline(lx - 1, lx + 1, ly + 1, R("emerald", 3))
        cv.p(lx, ly, "emerald", 6)

    # --- 4) Central Glowing Holo-Lotus Emitter Pedestal (x=22..41, y=33..45) ---
    # Submerged octagonal brushed-steel emitter plinth beneath the blooming holo-lotus (y=40..45)
    cv.fill_rect(25, 40, 14, 5, OUTLINE)
    cv.set(25, 44, R("teal", 4))
    cv.set(38, 44, R("teal", 4))
    cv.hline(26, 37, 41, R("vsteel", 4))
    cv.hline(26, 37, 42, R("vsteel", 2))
    cv.hline(26, 37, 43, R("cyan", 6))  # bright water-line splash collar

    # Blooming 3/4 Holographic Neon-Magenta & Crimson Lotus Flower (x=22..41, y=33..42)
    # Dark-violet holo contrast bed so every petal reads razor-sharply against cyan water
    for ly, lx0, lx1 in ((35, 27, 36), (36, 24, 39), (37, 23, 40), (38, 22, 41), (39, 23, 40), (40, 25, 38), (41, 28, 35)):
        cv.hline(lx0, lx1, ly, R("neonpurp", 1))

    # Back upright lotus petals (3 pointed neon tips at x=28, 31..32, 35)
    for px, py, rmp, idx in (
        (31, 33, "magenta", 7), (32, 33, "magenta", 7),
        (30, 34, "magenta", 6), (31, 34, "magenta", 7), (32, 34, "magenta", 7), (33, 34, "magenta", 6),
        (27, 34, "magenta", 6), (28, 34, "magenta", 7), (35, 34, "magenta", 7), (36, 34, "magenta", 6),
        (26, 35, "crimson", 5), (27, 35, "magenta", 6), (28, 35, "magenta", 6),
        (35, 35, "magenta", 6), (36, 35, "magenta", 6), (37, 35, "crimson", 5),
    ):
        cv.p(px, py, rmp, idx)

    # Wide Left & Right Lateral Blooming Petals (x=22..27 & x=36..41, y=36..39)
    for px, py, rmp, idx in (
        (23, 36, "magenta", 6), (24, 36, "magenta", 7), (25, 36, "crimson", 5),
        (38, 36, "crimson", 5), (39, 36, "magenta", 7), (40, 36, "magenta", 6),
        (22, 38, "magenta", 7), (23, 38, "magenta", 7), (24, 38, "magenta", 6), (25, 38, "crimson", 5),
        (38, 38, "crimson", 5), (39, 38, "magenta", 6), (40, 38, "magenta", 7), (41, 38, "magenta", 7),
        (24, 39, "crimson", 5), (25, 39, "magenta", 6),
        (38, 39, "magenta", 6), (39, 39, "crimson", 5),
    ):
        cv.p(px, py, rmp, idx)

    # Intense White-Cyan Holographic Projector Core Lens in Lotus Heart (x=28..35, y=36..38)
    cv.fill_rect(28, 36, 8, 3, R("cyan", 5))
    cv.fill_rect(29, 36, 6, 2, R("cyan", 7))
    cv.hline(30, 33, 37, R("white", 7))

    # Foreground Overlapping Front Lotus Petals (3 scalloped luminous petals at y=39..41)
    for px, py, rmp, idx in (
        # Front-left petal
        (26, 39, "magenta", 6), (27, 39, "magenta", 7), (28, 40, "magenta", 6), (27, 40, "crimson", 5),
        # Front-right petal
        (36, 39, "magenta", 7), (37, 39, "magenta", 6), (35, 40, "magenta", 6), (36, 40, "crimson", 5),
        # Center-front main petal
        (30, 39, "magenta", 6), (31, 39, "magenta", 7), (32, 39, "magenta", 7), (33, 39, "magenta", 6),
        (29, 40, "crimson", 5), (30, 40, "magenta", 7), (31, 40, "magenta", 7), (32, 40, "magenta", 7), (33, 40, "magenta", 7), (34, 40, "crimson", 5),
        (31, 41, "magenta", 7), (32, 41, "magenta", 7),
    ):
        cv.p(px, py, rmp, idx)

    # --- 5) Vertical Volumetric Projection Beams & Splash Arcs (y=18..35) ---
    for by in range(20, 35):
        if by % 2 == 0:
            cv.p(31, by, "cyan", 6 if by > 28 else 4)
            cv.p(32, by, "holoblue", 6 if by > 28 else 4)
        if by >= 25 and by % 3 == 0:
            cv.p(28, by, "cyan", 5)
            cv.p(35, by, "magenta", 5)

    # --- 6) Dramatic Luminous Neon-Magenta & Cyan Holographic Leaping Koi (y=2..32, x=15..49) ---
    # S-curve spine points from tapered koi snout (upper-left) through muscular arch to sweeping forked tail (lower-right)
    spine: list[tuple[float, float, float]] = [
        (19.2, 13.0, 1.7),  # tapered koi snout tip pointing down-left
        (21.0, 11.4, 2.8),  # fore-head / eyes
        (23.5,  9.6, 3.8),  # head / gill cover
        (26.8,  8.2, 4.6),  # thick anterior shoulder
        (30.5,  8.0, 4.7),  # apex of muscular arch
        (34.0,  9.4, 4.3),  # mid-body arch
        (37.0, 12.0, 3.7),  # posterior body curving down
        (39.0, 15.4, 3.0),  # lower posterior body
        (39.6, 18.8, 2.3),  # caudal peduncle
        (39.0, 21.6, 1.7),  # tail base above lotus
    ]

    # Rasterize koi body silhouette
    body_mask: set[tuple[int, int]] = set()
    for y in range(3, 25):
        for x in range(16, 47):
            best_diff = 999.0
            for (sx, sy, sr) in spine:
                diff = math.hypot(x - sx, y - sy) - sr
                if diff < best_diff:
                    best_diff = diff
            if best_diff <= 0.0:
                body_mask.add((x, y))

    # Draw selective dark-holo outline (`neonpurp[0]`) around koi body (above tail split y <= 21)
    for (bx, by) in body_mask:
        if by <= 21:
            for nx, ny in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
                if (nx, ny) not in body_mask:
                    cv.p(nx, ny, "neonpurp", 0)

    # Shade koi body with luminous neon-magenta dorsal ridge + electric-cyan holographic belly + scanline scale facets
    for (bx, by) in sorted(body_mask):
        nearest_i = min(range(len(spine)), key=lambda i: math.hypot(bx - spine[i][0], by - spine[i][1]))
        sx, sy, sr = spine[nearest_i]
        dorsal_score = (sy - by) + 0.45 * (bx - sx)
        scan = (by % 2 == 0)
        if dorsal_score > 1.7:
            c = R("magenta", 7 if scan else 6)
        elif dorsal_score > 0.25:
            c = R("magenta", 6 if (bx + by) % 2 == 0 else 5)
        elif dorsal_score > -1.1:
            c = R("neonpurp", 6) if (bx + by) % 2 == 0 else R("cyan", 6)
        else:
            c = R("cyan", 7 if scan else 5)
        cv.set(bx, by, c)

    # Flowing Holographic Dorsal Fin Banner cresting along top of arch (x=25..41, y=2..11)
    dorsal_pixels = [
        (25, 4, "cyan", 6), (26, 3, "cyan", 7), (27, 2, "cyan", 7), (28, 2, "magenta", 7),
        (29, 2, "magenta", 6), (30, 2, "cyan", 7), (31, 3, "cyan", 6), (32, 3, "magenta", 6),
        (33, 3, "cyan", 6), (34, 4, "cyan", 7), (35, 5, "magenta", 6), (36, 6, "cyan", 6),
        (37, 7, "cyan", 5), (38, 8, "magenta", 5), (39, 9, "cyan", 5),
        (26, 4, "magenta", 6), (27, 3, "magenta", 7), (28, 3, "cyan", 6), (29, 3, "cyan", 6),
        (30, 3, "magenta", 6), (31, 4, "magenta", 5), (32, 4, "cyan", 5), (33, 4, "magenta", 6),
        (34, 5, "magenta", 5), (35, 6, "cyan", 5), (36, 7, "magenta", 5),
    ]
    for fx, fy, rmp, idx in dorsal_pixels:
        if (fx, fy) not in body_mask:
            cv.p(fx, fy, rmp, idx)

    # Wide Wing-like Holographic Pectoral & Ventral Fins
    pec_pixels = [
        # Outer-left pectoral fin sweeping out from gill (x=15..20, y=9..12)
        (19, 9, "cyan", 7), (18, 8, "cyan", 7), (17, 8, "magenta", 6), (16, 7, "cyan", 6),
        (18, 9, "cyan", 6), (17, 9, "holoblue", 5),
        # Lower pectoral fin sweeping down-right from throat (x=21..26, y=14..19)
        (22, 14, "cyan", 7), (22, 15, "cyan", 7), (21, 16, "cyan", 6), (20, 17, "magenta", 6), (19, 18, "cyan", 5),
        (23, 15, "cyan", 6), (23, 16, "magenta", 6), (22, 17, "holoblue", 5),
        # Inner-arch pelvic fin (x=28..33, y=13..18)
        (30, 13, "cyan", 7), (29, 14, "cyan", 6), (28, 15, "magenta", 6), (27, 16, "cyan", 5),
        (31, 14, "holoblue", 6), (30, 15, "cyan", 5),
        (34, 16, "cyan", 6), (33, 17, "magenta", 6), (32, 18, "cyan", 5),
    ]
    for fx, fy, rmp, idx in pec_pixels:
        cv.p(fx, fy, rmp, idx)

    # Grand Bifurcated Flowing Caudal Tail Veil (x=34..48, y=21..30) seamlessly attached to peduncle!
    tail_pixels = [
        # Tail root bridge (clearing any dark outline gap at y=21..23)
        (38, 21, "magenta", 6), (39, 21, "cyan", 7), (40, 21, "magenta", 7),
        (38, 22, "cyan", 7), (39, 22, "magenta", 7), (40, 22, "magenta", 7),
        # Left sweeping tail fork -> (34..38, 23..29)
        (37, 23, "magenta", 7), (36, 24, "cyan", 7), (35, 25, "cyan", 6), (34, 26, "magenta", 6), (34, 27, "cyan", 5),
        (38, 23, "cyan", 6), (37, 24, "magenta", 6), (36, 25, "magenta", 5), (35, 26, "cyan", 6), (35, 28, "cyan", 5),
        # Right expansive tail veil -> (40..48, 21..29)
        (41, 22, "magenta", 6), (42, 22, "cyan", 7), (43, 23, "cyan", 6), (44, 23, "magenta", 6),
        (45, 24, "cyan", 6), (46, 25, "cyan", 5), (47, 26, "magenta", 5),
        (40, 23, "cyan", 7), (41, 23, "magenta", 7), (42, 24, "magenta", 6), (43, 25, "cyan", 7), (44, 26, "cyan", 6),
        (45, 27, "magenta", 6), (46, 28, "cyan", 5),
        (39, 23, "neonpurp", 6), (40, 24, "cyan", 6), (41, 25, "cyan", 5), (42, 26, "neonpurp", 5), (43, 27, "magenta", 5),
    ]
    for fx, fy, rmp, idx in tail_pixels:
        cv.p(fx, fy, rmp, idx)

    # Koi Head Details: Crisp dark eye + glowing cyan iris + Kohaku crown diamond + flowing neon barbels!
    cv.p(20, 11, "ink", 0)
    cv.p(21, 11, "cyan", 7)
    cv.p(21, 10, "magenta", 7)
    cv.p(22, 10, "magenta", 7)
    for wx, wy, rmp, idx in (
        (17, 13, "cyan", 7), (16, 13, "cyan", 6), (15, 12, "magenta", 6),
        (18, 15, "cyan", 7), (17, 16, "cyan", 5),
    ):
        cv.p(wx, wy, rmp, idx)

    # Sparkling Holographic Data-Droplets & Pixel Motes around the leaping koi
    for mx, my, rmp, idx in (
        (15, 16, "cyan", 7), (19, 6, "magenta", 6), (23, 3, "cyan", 7),
        (36, 2, "magenta", 7), (43, 12, "cyan", 6), (46, 19, "magenta", 6),
        (48, 24, "cyan", 7), (26, 24, "cyan", 7), (24, 29, "magenta", 6),
        (39, 30, "cyan", 7), (29, 28, "cyan", 6),
    ):
        cv.p(mx, my, rmp, idx)

    return cv.im


# ===========================================================================
# 2. cp-ogv2-prop-holo-ad-totem-cyan.png (32x48)
# ===========================================================================
def gen_holo_ad_totem_cyan() -> Image.Image:
    """Sleek armored gunmetal street advertising pylon (32x48) projecting a crisp
    glowing electric-cyan vertical holographic display screen with geometric waveform graphics.
    """
    cv = Canvas(32, 48)

    # Grounded base shadow & cyan pavement bounce light (y=45..47)
    cv.hline(4, 27, 46, SHADOW)
    cv.hline(6, 25, 47, R("cyanwash", 2))

    # --- Heavy Armored Gunmetal Base Pedestal (x=4..27, y=35..45) ---
    draw_box_3d(cv, 4, 35, 24, 4, 7, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Upward holo-emitter trench on base top deck (y=36..37)
    cv.hline(8, 23, 36, OUTLINE)
    cv.hline(9, 22, 37, R("cyan", 7))
    # Armored front skirt vents, hazard ticks & cyan floor-underglow strip
    draw_panel_inset(cv, 7, 40, 18, 4, R("wetslate", 1), OUTLINE, R("vsteel", 3))
    for vx in (9, 11, 13, 18, 20, 22):
        cv.vline(vx, 41, 42, OUTLINE)
    cv.p(6, 41, "amber", 5)
    cv.p(25, 41, "amber", 5)
    cv.hline(8, 23, 44, R("cyan", 5))

    # --- Top Armored Cantilever Crown (x=5..26, y=2..8) ---
    draw_box_3d(cv, 5, 2, 22, 4, 3, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Top cooling channels & twin telemetry beacons
    cv.hline(9, 22, 4, R("wetslate", 2))
    cv.p(8, 3, "cyan", 6)
    cv.p(23, 3, "cyan", 6)
    cv.hline(8, 23, 7, R("cyan", 6))  # downward holo-projector emitter bar

    # --- Twin Armored Side Gunmetal Pylon Pillars (x=5..7 & x=24..26, y=8..35) ---
    for px0, hi_x, sh_x in ((5, 6, 7), (24, 24, 25)):
        cv.fill_rect(px0, 8, 3, 28, OUTLINE)
        cv.vline(hi_x, 8, 35, R("vsteel", 4 if px0 == 5 else 3))
        cv.vline(sh_x, 8, 35, R("vsteel", 2 if px0 == 5 else 1))
    # Heavy clamp brackets gripping the holo-field at y=13, 21, 29
    for cy in (13, 21, 29):
        cv.fill_rect(4, cy, 4, 3, OUTLINE)
        cv.hline(5, 7, cy + 1, R("vsteel", 5))
        cv.p(7, cy + 1, "cyan", 6)
        cv.fill_rect(24, cy, 4, 3, OUTLINE)
        cv.hline(24, 26, cy + 1, R("vsteel", 4))
        cv.p(24, cy + 1, "cyan", 6)

    # --- Crisp Glowing Electric-Cyan Vertical Holographic Display Screen (x=8..23, y=8..35) ---
    cv.fill_rect(8, 8, 16, 28, R("holoblue", 0))
    # Subtle horizontal holo-scanlines
    for sy in range(9, 35, 2):
        cv.hline(9, 22, sy, R("cyan", 0))
    # Bright electric-cyan outer holographic frame border
    cv.stroke_rect(8, 8, 16, 28, R("cyan", 5))
    cv.hline(9, 22, 8, R("cyan", 7))
    cv.hline(9, 22, 35, R("cyan", 7))
    # Bright corner targeting brackets
    for cx, cy in ((8, 8), (23, 8), (8, 35), (23, 35)):
        cv.p(cx, cy, "cyan", 7)

    # 1) Top Cyber-Header Bar (y=10..11): Neo-glyph ticks + status dot
    cv.hline(10, 13, 10, R("cyan", 7))
    cv.hline(15, 18, 10, R("holoblue", 6))
    cv.p(21, 10, "emerald", 6)
    cv.hline(10, 21, 11, R("holoblue", 3))

    # 2) Center 3D Wireframe Octahedron / Geometric Prism (x=10..21, y=13..23)
    # Outer diamond wireframe
    cv.line(15, 13, 10, 18, R("cyan", 6))
    cv.line(16, 13, 21, 18, R("cyan", 7))
    cv.line(10, 18, 15, 23, R("holoblue", 5))
    cv.line(21, 18, 16, 23, R("cyan", 5))
    # Equator ring & vertical 3D axis of octahedron
    cv.hline(11, 20, 18, R("cyan", 4))
    cv.vline(15, 14, 22, R("holoblue", 5))
    cv.vline(16, 14, 22, R("cyan", 6))
    # Luminous core energy node
    cv.fill_rect(15, 17, 2, 2, R("cyan", 7))
    cv.p(10, 18, "cyan", 7)
    cv.p(21, 18, "cyan", 7)

    # 3) Lower Geometric Spectrum Waveform Equalizer & Data Ticker (y=25..33)
    bar_heights = [3, 5, 7, 4, 6, 8, 5, 3, 6, 4, 5, 2]  # 12 columns at x=10..21
    for i, bh in enumerate(bar_heights):
        bx = 10 + i
        y_bot = 32
        y_top = y_bot - bh + 1
        for yy in range(y_top, y_bot + 1):
            if yy == y_top:
                cv.p(bx, yy, "cyan", 7)
            elif yy <= y_top + 2:
                cv.p(bx, yy, "cyan", 5)
            else:
                cv.p(bx, yy, "teal", 4)
    # Bottom telemetry baseline
    cv.hline(10, 21, 33, R("holoblue", 5))
    cv.p(11, 33, "cyan", 7)
    cv.p(15, 33, "cyan", 7)
    cv.p(19, 33, "emerald", 6)

    return cv.im


# ===========================================================================
# 3. cp-ogv2-prop-holo-ad-totem-pink.png (32x48)
# ===========================================================================
def gen_holo_ad_totem_pink() -> Image.Image:
    """Sleek armored gunmetal street advertising pylon (32x48) projecting a crisp
    glowing neon-magenta/violet vertical holographic fashion/synth display.
    """
    cv = Canvas(32, 48)

    # Grounded base shadow & magenta pavement bounce light (y=45..47)
    cv.hline(4, 27, 46, SHADOW)
    cv.hline(6, 25, 47, R("pinkwash", 2))

    # --- Sleek Obsidian-Gunmetal Base Pedestal (x=4..27, y=35..45) ---
    draw_box_3d(cv, 4, 35, 24, 4, 7, "vkawara", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0, chamfer=True)
    # Brushed steel corner armor & upward magenta holo-emitter trench
    cv.hline(8, 23, 36, OUTLINE)
    cv.hline(9, 22, 37, R("magenta", 7))
    draw_panel_inset(cv, 7, 40, 18, 4, R("ink", 1), OUTLINE, R("vsteel", 3))
    cv.hline(10, 21, 41, R("vsteel", 4))
    cv.p(8, 42, "magenta", 5)
    cv.p(23, 42, "cyan", 5)
    cv.hline(8, 23, 44, R("magenta", 5))

    # --- Top Armored Header with Twin Synth-Antenna Ears (x=5..26, y=1..8) ---
    # Twin compact corner antenna fins (y=1..3)
    cv.vline(7, 1, 3, R("vsteel", 5))
    cv.vline(8, 1, 3, OUTLINE)
    cv.p(7, 1, "magenta", 6)
    cv.vline(24, 1, 3, R("vsteel", 4))
    cv.vline(23, 1, 3, OUTLINE)
    cv.p(24, 1, "magenta", 6)

    draw_box_3d(cv, 5, 3, 22, 3, 3, "vkawara", top_idx=3, hi_idx=5, front_idx=2, sh_idx=1, chamfer=True)
    cv.hline(8, 23, 7, R("magenta", 6))

    # --- Twin Armored Gunmetal Side Columns (x=5..7 & x=24..26, y=8..35) ---
    for px0, hi_x, sh_x in ((5, 6, 7), (24, 24, 25)):
        cv.fill_rect(px0, 8, 3, 28, OUTLINE)
        cv.vline(hi_x, 8, 35, R("vsteel", 4 if px0 == 5 else 3))
        cv.vline(sh_x, 8, 35, R("vkawara", 2 if px0 == 5 else 1))
    for cy in (14, 26):
        cv.fill_rect(4, cy, 4, 3, OUTLINE)
        cv.hline(5, 7, cy + 1, R("vsteel", 5))
        cv.p(7, cy + 1, "magenta", 6)
        cv.fill_rect(24, cy, 4, 3, OUTLINE)
        cv.hline(24, 26, cy + 1, R("vsteel", 4))
        cv.p(24, cy + 1, "magenta", 6)

    # --- Glowing Neon-Magenta / Violet Holographic Fashion / Synth Display (x=8..23, y=8..35) ---
    cv.fill_rect(8, 8, 16, 28, R("ultraviolet", 0))
    for sy in range(9, 35, 2):
        cv.hline(9, 22, sy, R("neonpurp", 0))
    # Crisp glowing neon-magenta & violet double-tone border
    cv.stroke_rect(8, 8, 16, 28, R("neonpurp", 5))
    cv.hline(9, 22, 8, R("magenta", 7))
    cv.hline(9, 22, 35, R("magenta", 7))
    cv.vline(8, 10, 33, R("magenta", 5))
    cv.vline(23, 10, 33, R("magenta", 5))

    # 1) Holographic Cyber-Fashion Idol / Synth Visor Portrait (x=10..21, y=10..24)
    # Radiant violet halo ring behind head
    cv.hline(13, 18, 10, R("neonpurp", 4))
    # Asymmetric cyber-bob hair silhouette (`neonpurp[4..6]` + `magenta[6]` highlights)
    cv.hline(12, 19, 11, R("magenta", 6))
    cv.fill_rect(11, 12, 10, 6, R("neonpurp", 4))
    cv.vline(11, 12, 18, R("magenta", 6))  # bright left neon hair locks
    cv.vline(12, 12, 17, R("neonpurp", 6))
    cv.vline(20, 13, 17, R("neonpurp", 3))
    # Stylized luminous holo-face (x=13..18, y=13..18)
    cv.fill_rect(13, 13, 6, 5, R("pinkwash", 6))
    cv.hline(14, 17, 18, R("pinkwash", 5))  # chin
    # Iconic Glowing Electric-Cyan Cyber-Visor Shades across eyes (x=12..19, y=14..15)!
    cv.hline(12, 19, 14, R("cyan", 7))
    cv.hline(13, 18, 15, R("cyan", 5))
    cv.p(14, 14, "white", 7)  # visor specular glint
    # Neon magenta lip pixel
    cv.hline(15, 16, 17, R("magenta", 6))
    # High-collar futuristic synth-jacket shoulders (y=19..24)
    cv.hline(12, 19, 19, R("crimson", 5))
    cv.p(12, 19, "magenta", 7)  # upturned glowing collar left
    cv.p(19, 19, "magenta", 6)  # upturned glowing collar right
    cv.fill_rect(10, 20, 12, 5, R("crimson", 4))
    cv.vline(10, 20, 24, R("magenta", 6))  # neon shoulder piping
    cv.vline(21, 21, 24, R("crimson", 2))
    # Glowing cyan V-neck synth core emblem
    cv.vline(15, 19, 22, R("cyan", 6))
    cv.vline(16, 19, 22, R("magenta", 7))

    # 2) Lower Synthwave Horizon Sun & Neon Fashion Glyph Banner (y=26..34)
    cv.hline(10, 21, 26, R("magenta", 7))
    # Stylized segmented synthwave ribbon / fashion katakana strokes (y=28..31)
    # Glyph 1 (left)
    cv.hline(10, 13, 28, R("magenta", 7))
    cv.vline(12, 28, 31, R("magenta", 6))
    cv.p(10, 31, "neonpurp", 6)
    # Glyph 2 (center)
    cv.hline(15, 17, 28, R("cyan", 6))
    cv.hline(15, 17, 30, R("magenta", 7))
    cv.vline(16, 28, 31, R("magenta", 6))
    # Glyph 3 (right)
    cv.vline(19, 28, 31, R("neonpurp", 6))
    cv.hline(19, 21, 29, R("magenta", 7))
    cv.p(21, 31, "magenta", 6)
    # Bottom violet/magenta synth pulse bar (y=33)
    cv.hline(10, 21, 33, R("neonpurp", 5))
    cv.hline(12, 19, 33, R("magenta", 6))

    return cv.im


# ===========================================================================
# 4. cp-ogv2-prop-neon-streetlamp-l.png (16x48)
# ===========================================================================
def gen_neon_streetlamp_l() -> Image.Image:
    """Slender dark-steel cyberpunk streetlamp (16x48) with left-angled cantilevered
    head glowing bright cyan LED & crisp base bollard.
    """
    cv = Canvas(16, 48)

    # Grounded base shadow (y=46..47) under right-positioned bollard
    cv.hline(6, 14, 46, SHADOW)
    cv.hline(3, 13, 47, R("cyanwash", 1))

    # --- Crisp Armored Base Bollard (x=8..14, y=35..46) ---
    draw_box_3d(cv, 8, 35, 7, 3, 8, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=False)
    # Stepped floor anchor flange at y=44..45
    cv.fill_rect(7, 43, 8, 3, OUTLINE)
    cv.hline(8, 14, 44, R("vsteel", 3))
    cv.p(8, 44, "vsteel", 5)
    # Recessed cyan bollard power ring at y=39
    cv.hline(9, 13, 39, R("cyan", 6))
    cv.p(10, 39, "cyan", 7)

    # --- Slender Dark-Steel Mast Column (x=10..13, y=10..35) ---
    cv.fill_rect(10, 10, 4, 26, OUTLINE)
    cv.vline(11, 10, 34, R("vsteel", 5))
    cv.vline(12, 10, 34, R("vsteel", 2))
    # Subtle cyan conduit ticks & structural collar rings along shaft
    for cy in (18, 27):
        cv.fill_rect(9, cy, 6, 2, OUTLINE)
        cv.hline(10, 13, cy, R("vsteel", 4))
    for ly in (14, 22, 31):
        cv.p(11, ly, "cyan", 5)

    # --- Angled 45-Degree Knee Brace & Left-Cantilevered Luminaire Head (x=1..14, y=2..12) ---
    # Diagonal steel support strut underneath neck: (10, 12) -> (6, 8)
    cv.line(10, 12, 6, 8, OUTLINE)
    cv.line(10, 11, 7, 8, R("vsteel", 4))

    # Upper 3/4 cantilevered luminaire housing (x=1..13, y=2..8)
    # Angled chamfered dark-steel hood tapering cleanly toward left tip
    cv.fill_rect(2, 2, 11, 6, OUTLINE)
    cv.vline(1, 3, 7, OUTLINE)
    cv.vline(13, 4, 10, OUTLINE)
    # 3/4 Top brushed-steel luminaire cap (y=3..4)
    cv.hline(3, 11, 3, R("vsteel", 6))
    cv.hline(2, 12, 4, R("vsteel", 4))
    # Top micro-photo-sensor beacon
    cv.p(10, 1, "ink", 0)
    cv.p(10, 2, "cyan", 6)
    # Dark gunmetal front fascia strip (y=5)
    cv.hline(2, 12, 5, R("wetslate", 2))
    # Bright glowing electric-cyan LED emitter bar along underside (x=2..10, y=6..7)
    cv.hline(2, 10, 6, R("cyan", 7))
    cv.hline(2, 9, 7, R("cyan", 5))
    cv.hline(3, 8, 8, R("holoblue", 4))
    # Seamless bend transition into vertical mast (x=11..12, y=5..10)
    cv.vline(11, 5, 10, R("vsteel", 5))
    cv.vline(12, 5, 10, R("vsteel", 2))

    return cv.im


# ===========================================================================
# 5. cp-ogv2-prop-neon-streetlamp-r.png (16x48)
# ===========================================================================
def gen_neon_streetlamp_r() -> Image.Image:
    """Sleek cyberpunk twin-arm pedestrian light column (16x48) with paired
    magenta & cyan vertical LED light strips.
    """
    cv = Canvas(16, 48)

    # Grounded base shadow (y=46..47)
    cv.hline(3, 12, 46, SHADOW)
    cv.hline(4, 7, 47, R("pinkwash", 2))
    cv.hline(8, 11, 47, R("cyanwash", 2))

    # --- Armored Pedestrian Plinth Base (x=3..12, y=37..45) ---
    draw_box_3d(cv, 3, 37, 10, 3, 6, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Dual micro-beacon indicators on base plinth
    cv.p(5, 42, "magenta", 6)
    cv.p(10, 42, "cyan", 6)
    cv.hline(5, 10, 44, R("wetslate", 1))

    # --- Central Column with Paired Magenta & Cyan Vertical LED Light Strips (x=4..11, y=10..37) ---
    cv.fill_rect(4, 10, 8, 28, OUTLINE)
    # Central dark-steel structural spine (x=7..8)
    cv.vline(7, 10, 36, R("vsteel", 4))
    cv.vline(8, 10, 36, R("vsteel", 2))
    # Left Vertical Neon-Magenta LED Tube (x=5..6, y=12..35)
    cv.vline(5, 12, 35, R("crimson", 4))
    cv.vline(6, 12, 35, R("magenta", 7))
    # Right Vertical Electric-Cyan LED Tube (x=9..10, y=12..35)
    cv.vline(9, 12, 35, R("cyan", 7))
    cv.vline(10, 12, 35, R("holoblue", 4))

    # Horizontal dark-steel retaining collar bands segmenting the LED tubes cleanly
    for by in (18, 26, 33):
        cv.fill_rect(4, by, 8, 2, OUTLINE)
        cv.hline(5, 10, by, R("vsteel", 4))
        cv.p(6, by, "vsteel", 6)

    # --- Twin-Arm Pedestrian Luminaire Crown (x=1..14, y=2..10) ---
    # Central crown cap (x=5..10, y=2..6)
    cv.fill_rect(5, 2, 6, 4, OUTLINE)
    cv.hline(6, 9, 2, OUTLINE)
    cv.hline(6, 9, 3, R("vsteel", 6))
    cv.p(7, 1, "magenta", 6)
    cv.p(8, 1, "cyan", 6)

    # Symmetrical twin gull-wing arms (x=1..14, y=4..9)
    cv.fill_rect(1, 4, 14, 5, OUTLINE)
    cv.set(1, 4, TRANSPARENT)
    cv.set(14, 4, TRANSPARENT)
    # 3/4 Top brushed-steel wing plane (y=5..6)
    cv.hline(2, 13, 5, R("vsteel", 5))
    cv.hline(2, 13, 6, R("vsteel", 3))
    cv.vline(7, 4, 9, R("vsteel", 5))
    cv.vline(8, 4, 9, R("vsteel", 2))
    # Left wing glowing magenta LED underside (x=2..5, y=7..8)
    cv.hline(2, 5, 7, R("magenta", 7))
    cv.hline(2, 5, 8, R("magenta", 5))
    # Right wing glowing cyan LED underside (x=10..13, y=7..8)
    cv.hline(10, 13, 7, R("cyan", 7))
    cv.hline(10, 13, 8, R("cyan", 5))
    # Diagonal under-wing support gussets at y=9..10
    cv.p(5, 9, "vsteel", 3)
    cv.p(10, 9, "vsteel", 2)

    return cv.im


# ===========================================================================
# 6. cp-ogv2-prop-security-mech-turret.png (32x32)
# ===========================================================================
def gen_security_mech_turret() -> Image.Image:
    """Armored quadrupedal megacorp security drone turret (32x32) in dark slate-steel
    with glowing red/cyan optical sensor eye & dual compact barrels.
    """
    cv = Canvas(32, 32)

    # --- Grounded Base Shadow under Chassis & 4 Splayed Footpads (y=17..30) ---
    for sx0, sx1, sy in ((2, 8, 18), (23, 29, 18), (9, 22, 24), (8, 23, 25), (1, 8, 29), (23, 30, 29)):
        cv.hline(sx0, sx1, sy, SHADOW)

    # --- Rear Quadrupedal Stabilizer Legs (Upper-Left x=2..9, Upper-Right x=22..29, y=8..18) ---
    # Rear-left leg
    cv.fill_rect(4, 9, 5, 4, OUTLINE)
    cv.fill_rect(5, 10, 3, 2, R("wetslate", 4))
    cv.p(5, 10, "vsteel", 6)  # knee servo cap
    cv.fill_rect(2, 12, 5, 6, OUTLINE)
    cv.fill_rect(3, 13, 3, 4, R("wetslate", 3))
    cv.hline(3, 5, 16, R("vsteel", 5))  # planted rear-left footpad

    # Rear-right leg
    cv.fill_rect(23, 9, 5, 4, OUTLINE)
    cv.fill_rect(24, 10, 3, 2, R("wetslate", 3))
    cv.p(25, 10, "vsteel", 5)
    cv.fill_rect(25, 12, 5, 6, OUTLINE)
    cv.fill_rect(26, 13, 3, 4, R("wetslate", 2))
    cv.hline(26, 28, 16, R("vsteel", 4))

    # --- Central Armored Turret Carapace & Sensor Pod (x=8..23, y=4..22) ---
    # Tactical micro-antenna mast on rear-right top (x=20..21, y=1..4)
    cv.vline(20, 1, 4, OUTLINE)
    cv.vline(21, 2, 4, R("vsteel", 5))
    cv.p(20, 1, "red", 6)

    # 3/4 Octagonal Dark Slate-Steel Upper Turret Dome (x=8..23, y=4..13)
    draw_box_3d(cv, 8, 4, 16, 7, 10, "wetslate", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Top armored hatch plate & brushed-steel dorsal spine (y=5..10)
    cv.fill_rect(11, 6, 10, 4, R("vsteel", 3))
    cv.hline(12, 19, 6, R("vsteel", 6))
    cv.p(12, 8, "cyan", 6)  # top IFF telemetry beacon
    cv.p(19, 8, "amber", 5)

    # Recessed Dark Armored Visor Trench (x=10..21, y=12..17)
    cv.fill_rect(10, 12, 12, 6, OUTLINE)
    cv.hline(10, 21, 12, R("vsteel", 2))
    # Glowing Red Primary Targeting Optical Eye (x=12..16, y=13..16)
    cv.fill_rect(12, 13, 5, 4, R("red", 3))
    cv.fill_rect(13, 14, 3, 2, R("red", 6))
    cv.p(14, 14, "lantern", 7)  # intense targeting core glint
    # Paired Cyan Laser Rangefinder Micro-Optic on Right of Visor (x=18..19, y=14..15)
    cv.fill_rect(18, 14, 2, 2, R("cyan", 6))
    cv.p(18, 14, "cyan", 7)

    # Lower Chassis Yaw Ring (x=10..21, y=18..22)
    cv.fill_rect(10, 18, 12, 5, OUTLINE)
    cv.hline(11, 20, 19, R("vsteel", 3))
    cv.hline(11, 20, 20, R("wetslate", 2))

    # --- Dual Compact Forward Auto-Cannon Barrels (x=11..13 & x=18..20, y=18..26) ---
    for bx in (11, 18):
        cv.fill_rect(bx, 18, 3, 8, OUTLINE)
        cv.vline(bx + 1, 18, 24, R("vsteel", 6 if bx == 11 else 5))
        cv.p(bx + 1, 21, "wetslate", 2)  # perforated cooling jacket slot
        cv.p(bx + 1, 24, "vsteel", 7)    # bright steel muzzle tip
        cv.p(bx + 1, 25, "ink", 0)       # dark bore opening

    # --- Front Quadrupedal Armored Legs & Clawed Hydraulic Footpads (y=17..29) ---
    # Front-left leg: shoulder joint (7..9, 17..20) -> tibia plate (3..7, 20..25) -> footpad (1..7, 25..28)
    cv.fill_rect(6, 17, 4, 4, OUTLINE)
    cv.fill_rect(7, 18, 2, 2, R("vsteel", 5))
    cv.p(7, 19, "amber", 5)  # hazard servo stripe
    cv.fill_rect(3, 20, 5, 6, OUTLINE)
    cv.fill_rect(4, 21, 3, 4, R("wetslate", 4))
    cv.vline(4, 21, 24, R("vsteel", 6))
    # Planted front-left footpad
    cv.fill_rect(1, 25, 7, 4, OUTLINE)
    cv.hline(2, 6, 26, R("vsteel", 5))
    cv.hline(2, 6, 27, R("wetslate", 2))
    cv.p(4, 27, "cyan", 6)  # magnetic ground-lock LED

    # Front-right leg: shoulder joint (22..25, 17..20) -> tibia plate (24..28, 20..25) -> footpad (24..30, 25..28)
    cv.fill_rect(22, 17, 4, 4, OUTLINE)
    cv.fill_rect(23, 18, 2, 2, R("vsteel", 4))
    cv.p(24, 19, "amber", 5)
    cv.fill_rect(24, 20, 5, 6, OUTLINE)
    cv.fill_rect(25, 21, 3, 4, R("wetslate", 3))
    cv.vline(25, 21, 24, R("vsteel", 5))
    # Planted front-right footpad
    cv.fill_rect(24, 25, 7, 4, OUTLINE)
    cv.hline(25, 29, 26, R("vsteel", 4))
    cv.hline(25, 29, 27, R("wetslate", 1))
    cv.p(27, 27, "cyan", 6)

    return cv.im


# ===========================================================================
# 7. cp-ogv2-prop-delivery-drone-pad.png (32x32)
# ===========================================================================
def gen_delivery_drone_pad() -> Image.Image:
    """Octagonal dark metal landing pad (32x32) with cyan LED perimeter markings
    and a parked 4-rotor industrial cargo delivery quadcopter carrying a sealed parcel.
    """
    cv = Canvas(32, 32)

    # --- 1) 3/4 Foreshortened Octagonal Dark Metal Landing Pad (x=1..30, y=8..30) ---
    # Grounded shadow under front bevel (y=30)
    for y in range(28, 31):
        xl, xr = oct_span(y - 2, 8, 27, 1, 30, 5, 7)
        cv.hline(xl, xr, y, SHADOW)

    # Raised 2px front metal skirt of octagonal pad (extruded from rows y=20..27)
    for y_top in range(20, 28):
        xl, xr = oct_span(y_top, 8, 27, 1, 30, 5, 7)
        for dy in (1, 2):
            yy = y_top + dy
            for x in range(xl, xr + 1):
                if x in (xl, xr) or dy == 2:
                    cv.set(x, yy, OUTLINE)
                else:
                    cv.set(x, yy, R("vsteel", 3 if x < 10 else (2 if x <= 21 else 1)))

    # Top deck of octagonal landing pad (y=8..27)
    for y in range(8, 28):
        xl, xr = oct_span(y, 8, 27, 1, 30, 5, 7)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (8, 27):
                cv.set(x, y, OUTLINE)
            elif x in (xl + 1, xr - 1) or y in (9, 26):
                cv.set(x, y, R("vsteel", 4 if (x + y) < 34 else 3))
            else:
                cv.set(x, y, R("tarmac", 2 if (x + y) % 8 != 0 else 3))

    # Glowing Electric-Cyan LED Octagonal Perimeter Markings (y=10..25)
    for y in range(10, 26):
        xl, xr = oct_span(y, 10, 25, 3, 28, 4, 6)
        if y in (10, 25):
            for x in range(xl + 1, xr):
                if x not in (14, 15, 16, 17):  # crisp break at center cardinal ticks
                    cv.p(x, y, "cyan", 6 if y == 25 else 5)
        else:
            if y not in (17, 18):
                cv.p(xl, y, "cyan", 6)
                cv.p(xr, y, "cyan", 5)

    # Subtle pad deck crosshair guide & 4 corner beacon LEDs
    cv.hline(9, 22, 18, R("holoblue", 2))
    cv.vline(15, 12, 23, R("holoblue", 2))
    cv.vline(16, 12, 23, R("holoblue", 2))
    for bx, by in ((8, 10), (23, 10), (8, 25), (23, 25)):
        cv.p(bx, by, "amber", 6)

    # Cast shadow of parked quadcopter onto pad deck (x=10..21, y=20..23)
    cv.fill_rect(10, 20, 12, 3, R("tarmac", 0))

    # --- 2) Parked 4-Rotor Industrial Cargo Delivery Quadcopter (y=2..21) ---
    # Helper to draw a crisp 3/4 elliptical armored rotor shroud (8x5) with clear silhouette separation
    def draw_rotor(rx0: int, ry0: int, led_ramp: str) -> None:
        # Outer dark silhouette halo (8x5 chamfered) so rotor pops cleanly off the pad deck!
        for dx in range(8):
            for dy in range(5):
                if dx in (0, 7) and dy in (0, 4):
                    continue
                is_outer = (dy in (0, 4)) or (dx in (0, 7))
                if is_outer:
                    cv.set(rx0 + dx, ry0 + dy, OUTLINE)
                elif dy == 1 or dx in (1, 6):
                    cv.set(rx0 + dx, ry0 + dy, R("vsteel", 6 if dy == 1 else 4))
                else:
                    cv.set(rx0 + dx, ry0 + dy, R("ink", 1))
        # Crisp rotor blades + central hub spinner + nav beacon LED
        cv.hline(rx0 + 2, rx0 + 5, ry0 + 2, R("cyanwash", 5))
        cv.fill_rect(rx0 + 3, ry0 + 2, 2, 1, R("vsteel", 7))
        cv.p(rx0 + (1 if rx0 < 16 else 6), ry0 + 2, led_ramp, 6)

    # Rear rotor booms & shrouds (y=2..6)
    cv.line(13, 8, 9, 5, OUTLINE)
    cv.line(18, 8, 22, 5, OUTLINE)
    cv.line(13, 7, 9, 4, R("vsteel", 5))
    cv.line(18, 7, 22, 4, R("vsteel", 4))
    draw_rotor(3, 2, "magenta")
    draw_rotor(21, 2, "magenta")

    # Twin Landing Skids & Sealed Cargo Parcel in Belly Cradle (x=11..20, y=13..21)
    cv.hline(10, 13, 21, R("vsteel", 5))
    cv.hline(18, 21, 21, R("vsteel", 4))
    cv.vline(11, 17, 21, OUTLINE)
    cv.vline(20, 17, 21, OUTLINE)

    # Sealed industrial parcel box (`warm_sandstone` carton + white/cyan smart-waybill & clamping strap, x=12..19, y=14..20)
    draw_box_3d(cv, 12, 14, 8, 2, 5, "warm_sandstone", top_idx=6, hi_idx=7, front_idx=5, sh_idx=3, chamfer=False)
    cv.vline(16, 15, 19, OUTLINE)  # dark cargo clamp strap
    cv.fill_rect(13, 16, 2, 2, R("coolwhite", 7))  # crisp shipping waybill label
    cv.p(14, 17, "cyan", 6)                        # glowing smart-seal QR dot
    cv.p(18, 17, "amber", 6)

    # Central Industrial Quadcopter Fuselage Canopy above parcel (x=11..20, y=6..14)
    draw_box_3d(cv, 11, 6, 10, 5, 4, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    cv.hline(13, 18, 8, R("amber", 5))
    cv.p(15, 7, "cyan", 6)
    cv.p(16, 7, "cyan", 6)
    cv.hline(14, 17, 12, R("cyan", 7))  # front LiDAR optical bar

    # Front rotor booms & foreground rotor shrouds (y=13..17)
    cv.line(12, 12, 9, 14, OUTLINE)
    cv.line(19, 12, 22, 14, OUTLINE)
    cv.line(12, 11, 9, 13, R("vsteel", 6))
    cv.line(19, 11, 22, 13, R("vsteel", 5))
    draw_rotor(2, 13, "cyan")
    draw_rotor(22, 13, "cyan")

    return cv.im


# ===========================================================================
# 8. cp-ogv2-prop-cyber-dumpster.png (48x32)
# ===========================================================================
def gen_cyber_dumpster() -> Image.Image:
    """Heavy dark blue-steel alley industrial dumpster (48x32) with slanted double lids,
    warning hazard stripes, neon street stickers & subtle wet-alley shadow.
    """
    cv = Canvas(48, 32)

    # --- Subtle Wet-Alley Base Shadow & Damp Sheen (x=2..45, y=27..30) ---
    cv.fill_rect(3, 28, 42, 2, SHADOW)
    cv.hline(5, 42, 30, R("wetslate", 0))
    # Subtle wet neon reflection ticks on damp asphalt
    cv.hline(28, 33, 30, R("pinkwash", 2))
    cv.hline(35, 39, 30, R("cyanwash", 2))

    # --- 4 Heavy-Duty Industrial Caster Wheel Blocks (y=26..29) ---
    for wx in (7, 17, 28, 38):
        cv.fill_rect(wx, 26, 3, 4, OUTLINE)
        cv.vline(wx + 1, 27, 28, R("vsteel", 4))

    # --- Side Forklift Lifting Channels (Left x=1..4, Right x=43..46, y=16..20) ---
    draw_box_3d(cv, 1, 16, 4, 2, 3, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=False)
    draw_box_3d(cv, 43, 16, 4, 2, 3, "vsteel", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0, chamfer=False)

    # --- Main Heavy Dark Blue-Steel Dumpster Tub (x=4..43, y=11..27) ---
    # Front wall + rim bumper rail in `petrol_slate` / `vurethane`
    cv.fill_rect(4, 12, 40, 16, OUTLINE)
    # Upper reinforced rolled-steel rim bumper (y=13..14)
    cv.hline(5, 42, 13, R("vsteel", 5))
    cv.hline(5, 42, 14, R("petrol_slate", 2))

    # Blue-steel front body panel (x=5..42, y=15..26)
    for y in range(15, 27):
        if y <= 17:
            c = R("vurethane", 3)
        elif y <= 22:
            c = R("petrol_slate", 3)
        elif y <= 24:
            c = R("petrol_slate", 2)
        else:
            c = R("wetslate", 1)  # wet alley grime along lower weld seam
        cv.hline(5, 42, y, c)

    # Left vertical edge highlight & subtle lower rust/grime weathering patches
    cv.vline(5, 15, 25, R("vurethane", 4))
    cv.vline(42, 15, 26, R("petrol_slate", 1))
    for rx, ry in ((8, 25), (9, 26), (19, 26), (20, 25), (39, 26), (40, 25)):
        cv.p(rx, ry, "rust", 2)

    # Vertical structural corrugation ribs across front wall (x=15, 24, 33)
    for rx in (15, 24, 33):
        cv.vline(rx - 1, 15, 26, R("petrol_slate", 1))
        cv.vline(rx, 15, 26, R("vurethane", 4))

    # --- Slanted Ribbed Double Lids in 3/4 Perspective (x=5..23 & x=24..42, y=3..13) ---
    # Rear steel hinge bar spanning top back (x=6..41, y=3..4)
    cv.fill_rect(6, 3, 36, 2, OUTLINE)
    cv.hline(7, 40, 4, R("vsteel", 4))
    for hx in (9, 19, 28, 38):
        cv.fill_rect(hx, 3, 2, 2, R("vsteel", 6))

    # Two slanted polymer/dark-slate lids sloping forward from y=5..12
    for lid_x0, lid_x1 in ((5, 23), (24, 42)):
        cv.fill_rect(lid_x0, 4, lid_x1 - lid_x0 + 1, 9, OUTLINE)
        for y in range(5, 12):
            # Slight perspective taper at rear rows y=5..6
            inset = 1 if y == 5 else 0
            shade = 3 if y <= 7 else (2 if y <= 10 else 4)  # front bevel catchlight at y=11
            cv.hline(lid_x0 + 1 + inset, lid_x1 - 1 - inset, y, R("wetslate", shade))
        # Raised structural lid ribs (3 ribs per lid)
        for r_off in (4, 9, 14):
            rx = lid_x0 + r_off
            cv.vline(rx, 5, 11, R("vsteel", 4))
            cv.vline(rx + 1, 5, 11, R("ink", 1))

    # --- Industrial Warning Hazard Stripes Plate (Left Panel x=7..13, y=16..18) ---
    cv.stroke_rect(6, 15, 8, 5, OUTLINE)
    for hx in range(7, 14):
        for hy in range(16, 19):
            is_amber = ((hx + hy) % 3 != 0)
            cv.set(hx, hy, R("amber", 6 if hy == 16 else 5) if is_amber else OUTLINE)

    # --- Neon Street Stickers, Holo-Tags & Cyber Graffiti Slaps (Panels 2..4) ---
    # Center panel (x=17..22, y=17..21): Cyan Holo-QR / Corp Bio-Waste Stencil
    cv.fill_rect(17, 17, 5, 4, R("cyan", 1))
    cv.hline(17, 21, 17, R("cyan", 6))
    cv.p(18, 19, "cyan", 7)
    cv.p(20, 19, "cyan", 5)

    # Mid-right panel (x=26..31, y=16..22): Vivid Neon-Magenta Cyber-Punk Sticker Slap
    cv.fill_rect(26, 17, 5, 5, R("magenta", 5))
    cv.hline(27, 30, 16, R("magenta", 7))
    cv.p(27, 18, "ink", 0)       # punk visor eye left
    cv.p(29, 18, "ink", 0)       # punk visor eye right
    cv.hline(27, 29, 20, R("cyan", 7))  # neon grin

    # Far-right panel (x=35..40, y=18..23): Acid-Lime & Violet Street Tag Decals
    cv.hline(35, 39, 18, R("cyberlime", 6))
    cv.hline(36, 40, 19, R("cyberlime", 5))
    cv.p(35, 20, "cyberlime", 5)
    cv.fill_rect(37, 21, 3, 2, R("neonpurp", 6))

    return cv.im


# ===========================================================================
# 9. cp-ogv2-prop-concrete-bench-led.png (32x32)
# ===========================================================================
def gen_concrete_bench_led() -> Image.Image:
    """Brutalist dark-concrete & gunmetal street bench (32x32) with recessed
    electric-cyan LED underglow strip along the seat edge.
    """
    cv = Canvas(32, 32)

    # --- Grounded Base Shadow & Wet-Pavement Cyan Underglow Pool (y=23..28) ---
    cv.fill_rect(3, 25, 26, 3, SHADOW)
    # Bright cyan light pool cast onto wet concrete inside the open under-bench span (x=9..22, y=23..27)
    cv.fill_rect(9, 23, 14, 4, R("cyanwash", 2))
    cv.hline(10, 21, 24, R("cyan", 3))
    cv.hline(11, 20, 25, R("cyanwash", 4))
    cv.hline(7, 24, 28, R("cyanwash", 1))

    # --- Twin Brutalist Trapezoidal Concrete & Gunmetal Base Piers (Left x=4..9, Right x=22..27, y=19..26) ---
    for px0 in (4, 22):
        cv.fill_rect(px0, 19, 6, 8, OUTLINE)
        cv.fill_rect(px0 + 1, 20, 4, 6, R("sconcrete", 2))
        cv.vline(px0 + 1, 20, 25, R("sconcrete", 4))
        cv.hline(px0 + 1, px0 + 4, 25, R("vsteel", 3))  # gunmetal floor shoe

    # --- Wide 3/4 Brutalist Concrete & Gunmetal Seat Slab (x=2..29, y=12..20) ---
    draw_box_3d(cv, 2, 12, 28, 6, 3, "sconcrete", top_idx=3, hi_idx=5, front_idx=2, sh_idx=1, chamfer=True)
    # Architectural dark-gunmetal end-caps & expansion seams on 3/4 seat top plane (y=13..17)
    cv.fill_rect(3, 13, 3, 4, R("vsteel", 3))
    cv.vline(3, 13, 16, R("vsteel", 5))
    cv.fill_rect(26, 13, 3, 4, R("vsteel", 2))
    # Subtle recessed slat lines & expansion joint across concrete seat
    cv.vline(15, 13, 17, R("sconcrete", 2))
    cv.vline(16, 13, 17, R("sconcrete", 4))
    cv.hline(6, 25, 15, R("sconcrete", 4))
    # Crisp front seat overhang lip highlight (y=17)
    cv.hline(3, 28, 17, R("sconcrete", 5))

    # --- Recessed Electric-Cyan LED Underglow Strip along Full Seat Front Edge (x=4..27, y=19..20) ---
    cv.hline(3, 28, 18, OUTLINE)
    cv.hline(4, 27, 19, R("cyan", 7))
    cv.hline(5, 26, 20, R("cyan", 5))
    cv.p(3, 19, "vsteel", 4)
    cv.p(28, 19, "vsteel", 3)

    # --- Low Brutalist Chamfered Gunmetal & Concrete Backrest Bolster (x=4..27, y=7..13) ---
    #Twin brushed-steel support struts connecting seat to backrest at x=7..8 and x=23..24
    cv.fill_rect(7, 11, 2, 3, R("vsteel", 5))
    cv.fill_rect(23, 11, 2, 3, R("vsteel", 4))
    draw_box_3d(cv, 4, 7, 24, 3, 3, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Concrete inlay strip along backrest front + tiny cyan accentpip
    cv.hline(7, 24, 10, R("sconcrete", 3))
    cv.hline(13, 18, 9, R("cyan", 5))

    return cv.im


# ===========================================================================
# 10. cp-ogv2-prop-ramen-table-red.png (32x32)
# ===========================================================================
def gen_ramen_table_red() -> Image.Image:
    """Compact outdoor alley ramen dining table (32x32) under a crimson neon glow
    with steaming ramen bowls, chopsticks & 2 matching stools.
    """
    cv = Canvas(32, 32)

    # --- Grounded Shadows & Crimson Neon Alley Floor Bounce (y=25..29) ---
    cv.hline(1, 7, 26, SHADOW)
    cv.hline(24, 30, 26, SHADOW)
    cv.fill_rect(9, 26, 14, 3, SHADOW)
    cv.hline(11, 20, 29, R("scarletwash", 2))

    # --- 2 Matching Red-Cushioned Yatai Street Stools (Left x=1..7, Right x=24..30, y=15..26) ---
    for sx0 in (1, 24):
        # Tubular dark-steel stool legs + footrest crossbar (y=19..25)
        cv.vline(sx0 + 1, 19, 25, OUTLINE)
        cv.vline(sx0 + 2, 19, 25, R("vsteel", 4))
        cv.vline(sx0 + 5, 19, 25, R("vsteel", 2))
        cv.vline(sx0 + 6, 19, 25, OUTLINE)
        cv.hline(sx0 + 2, sx0 + 5, 23, R("vsteel", 3))
        # Round/octagonal crimson-red vinyl stool cushion in 3/4 view (7x5 at y=15..19)
        cv.fill_rect(sx0, 15, 7, 5, OUTLINE)
        cv.set(sx0, 15, TRANSPARENT)
        cv.set(sx0 + 6, 15, TRANSPARENT)
        cv.hline(sx0 + 1, sx0 + 5, 16, R("redvend", 6 if sx0 == 1 else 5))
        cv.hline(sx0 + 1, sx0 + 5, 17, R("redvend", 4))
        cv.hline(sx0 + 1, sx0 + 5, 18, R("aka", 2))
        cv.p(sx0 + 2, 16, "crimson", 6)  # crimson neon specular catchlight

    # --- Central Ramen Table Base & Pedestal Legs (x=10..21, y=19..27) ---
    cv.fill_rect(14, 19, 4, 8, OUTLINE)
    cv.vline(15, 19, 26, R("vsteel", 4))
    cv.vline(16, 19, 26, R("vsteel", 2))
    # 4 splayed tubular steel base feet (y=25..27)
    cv.fill_rect(10, 25, 12, 3, OUTLINE)
    cv.hline(11, 20, 26, R("vsteel", 4))
    cv.p(15, 26, "crimson", 5)

    # --- 3/4 Round/Octagonal Red-Lacquer Tabletop under Crimson Neon Glow (x=7..24, y=8..19) ---
    for y in range(8, 20):
        xl, xr = oct_span(y, 8, 19, 7, 24, 3, 4)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (8, 19):
                cv.set(x, y, OUTLINE)
            elif y == 18:
                # Front dark-red lacquer apron lip
                cv.set(x, y, R("aka", 2 if x > 15 else 3))
            elif y == 9 or x == xl + 1:
                # Luminous crimson-pink neon rim glow on upper-left edge
                cv.set(x, y, R("crimson", 6 if y == 9 else 5))
            elif y == 17:
                cv.set(x, y, R("redvend", 5))
            else:
                cv.set(x, y, R("aka", 4 if (x + y) < 26 else 3))

    # --- Steaming Ramen Bowls, Chopsticks & Chili Jar on Tabletop ---
    # Small shichimi spice/chili oil jar at rear-center (x=15..16, y=9..11)
    cv.p(15, 9, "lantern", 6)
    cv.p(16, 9, "vsteel", 6)
    cv.p(15, 10, "aka", 3)
    cv.p(16, 10, "ink", 0)

    # Helper to draw a rounded 3/4 ceramic ramen bowl (5x3) without blocky dark corners
    def draw_ramen_bowl(bx: int, by: int, topping1: RGBA, topping2: RGBA) -> None:
        cv.hline(bx + 1, bx + 3, by, R("coolwhite", 7))      # upper ceramic lip
        cv.p(bx, by + 1, "coolwhite", 6)
        cv.p(bx + 4, by + 1, "coolwhite", 5)
        cv.hline(bx + 1, bx + 3, by + 1, R("amber", 6))      # golden broth
        cv.set(bx + 1, by + 1, topping1)
        cv.set(bx + 3, by + 1, topping2)
        cv.hline(bx + 1, bx + 3, by + 2, R("ink", 0))        # rounded dark ceramic base
        cv.p(bx, by + 2, "aka", 2)                           # subtle bowl shadow on red table
        cv.p(bx + 4, by + 2, "aka", 2)

    # Bowl 1 (Left x=9..13, y=11..13) + paired bamboo chopsticks below at y=15
    draw_ramen_bowl(9, 11, R("magenta", 6), R("emerald", 6))
    cv.hline(9, 13, 15, R("straw", 6))

    # Bowl 2 (Right x=17..21, y=12..14) + paired bamboo chopsticks above at y=11
    draw_ramen_bowl(17, 12, R("cream", 7), R("lantern", 6))
    cv.hline(17, 21, 11, R("straw", 6))

    # Delicate rising steam wisps above both hot ramen bowls (y=4..9)
    for sx, sy, rmp, idx in (
        (10, 9, "coolwhite", 6), (11, 7, "pinkwash", 6), (10, 5, "pinkwash", 5),
        (12, 8, "pinkwash", 5),
        (18, 9, "coolwhite", 6), (19, 7, "pinkwash", 6), (18, 5, "pinkwash", 5),
        (20, 8, "pinkwash", 5),
    ):
        cv.p(sx, sy, rmp, idx)

    return cv.im


# ===========================================================================
# 11. cp-ogv2-prop-izakaya-table-cyan.png (32x32)
# ===========================================================================
def gen_izakaya_table_cyan() -> Image.Image:
    """Outdoor cyber-izakaya dark metal table (32x32) with cyan neon rim,
    glowing synth-drink glasses, bottle & 2 matching stools.
    """
    cv = Canvas(32, 32)

    # --- Grounded Shadows & Cyan Neon Alley Bounce (y=25..29) ---
    cv.hline(1, 7, 27, SHADOW)
    cv.hline(24, 30, 27, SHADOW)
    cv.fill_rect(9, 26, 14, 3, SHADOW)
    cv.hline(10, 21, 29, R("cyanwash", 3))

    # --- 2 Matching Dark-Metal Cyber-Crate Stools with Cyan Neon Seat Rim (Left x=1..7, Right x=24..30) ---
    for sx0 in (1, 24):
        draw_box_3d(cv, sx0, 16, 7, 3, 8, "wetslate", top_idx=3, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
        # Glowing electric-cyan neon collar directly below stool seat (y=19)
        cv.hline(sx0 + 1, sx0 + 5, 19, R("cyan", 6))
        # Industrial crate cross-slat detail on stool front (y=21..24)
        cv.vline(sx0 + 3, 20, 25, OUTLINE)
        cv.vline(sx0 + 2, 20, 25, R("vsteel", 3))

    # --- Central Dark-Metal Cyber-Izakaya Table Pedestal (x=10..21, y=18..27) ---
    cv.fill_rect(10, 18, 12, 10, OUTLINE)
    cv.fill_rect(11, 19, 10, 7, R("wetslate", 2))
    # Ribbed industrial cyber-crate vertical slats + cyan power core slit
    for vx in (13, 18):
        cv.vline(vx, 19, 25, OUTLINE)
        cv.vline(vx + 1, 19, 25, R("vsteel", 3))
    cv.vline(15, 20, 24, R("cyan", 5))
    cv.vline(16, 20, 24, R("holoblue", 4))
    cv.hline(11, 20, 26, R("cyan", 5))  # glowing base floor-wash strip

    # --- 3/4 Chamfered Dark Brushed-Metal Tabletop with Electric-Cyan Neon Rim (x=7..24, y=9..18) ---
    draw_box_3d(cv, 7, 9, 18, 7, 3, "wetslate", top_idx=2, hi_idx=4, front_idx=1, sh_idx=0, chamfer=True)
    # Dark obsidian brushed tabletop center (x=9..22, y=11..14)
    cv.fill_rect(9, 11, 14, 4, R("ink", 1))
    # Continuous Glowing Electric-Cyan Neon Rim encircling the 3/4 tabletop!
    cv.hline(9, 22, 10, R("cyan", 7))
    cv.hline(9, 22, 15, R("cyan", 7))
    cv.vline(8, 11, 14, R("cyan", 6))
    cv.vline(23, 11, 14, R("cyan", 6))
    cv.hline(8, 23, 16, R("holoblue", 5))  # neon rim front glow

    # --- Tall Glowing Synth-Sake Bottle, 2 Synth-Drink Glasses & Skewer Dish ---
    # 1) Tall Bioluminescent Synth-Sake Bottle rising cleanly from rear-center (x=15..16, y=4..13)
    cv.p(15, 4, "magenta", 7)               # glowing neon stopper cap
    cv.p(16, 4, "ink", 0)
    cv.vline(14, 5, 12, OUTLINE)
    cv.vline(17, 7, 12, OUTLINE)
    cv.p(15, 5, "vglass", 7)                # slender glass neck
    cv.p(15, 6, "cyan", 6)
    cv.p(16, 6, "ink", 0)
    cv.fill_rect(15, 7, 2, 6, R("cyan", 6)) # bottle body
    cv.p(15, 7, "vglass", 7)                # glass shoulder highlight
    cv.hline(15, 16, 9, R("magenta", 6))    # glowing magenta synth-brand label
    cv.hline(15, 16, 12, R("teal", 4))      # bottle base inside dark tabletop

    # 2) Left Glowing Cyan Synth-Cocktail Tumbler sitting cleanly on tabletop (x=10..11, y=11..13)
    cv.p(10, 11, "vglass", 7)
    cv.p(11, 11, "cyan", 7)
    cv.p(10, 12, "cyan", 7)
    cv.p(11, 12, "cyan", 5)
    cv.hline(10, 11, 13, OUTLINE)

    # 3) Right Glowing Neon-Magenta Synth-Highball Glass (x=19..20, y=11..13)
    cv.p(19, 11, "pinkwash", 7)
    cv.p(20, 11, "magenta", 7)
    cv.p(19, 12, "magenta", 7)
    cv.p(20, 12, "neonpurp", 5)
    cv.hline(19, 20, 13, OUTLINE)

    # 4) Small Brushed-Steel Izakaya Edamame Dish at front-center (x=14..16, y=13..14)
    cv.hline(14, 16, 14, R("vsteel", 5))
    cv.p(14, 13, "emerald", 6)
    cv.p(16, 13, "amber", 6)

    return cv.im


# ===========================================================================
# 12. cp-ogv2-prop-atm-crypto-kiosk.png (16x32)
# ===========================================================================
def gen_atm_crypto_kiosk() -> Image.Image:
    """Slim armored street crypto-credit ATM terminal (16x32) with glowing cyan
    holo-interface screen, keypad & armored rain visor.
    """
    cv = Canvas(16, 32)

    # Grounded base shadow (y=30..31)
    cv.hline(2, 13, 30, SHADOW)
    cv.hline(3, 12, 31, R("cyanwash", 2))

    # --- Outer Slim Armored Terminal Body (x=1..14, y=2..30) ---
    # Protruding 3/4 Top Armored Rain Visor (x=1..14, y=2..8)
    draw_box_3d(cv, 1, 2, 14, 4, 3, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Top wireless encrypted uplink antenna node (y=1..2)
    cv.p(11, 1, "cyan", 6)
    cv.p(12, 1, "ink", 0)
    # Glowing cyan crypto marquee header strip under rain visor brow (y=7)
    cv.hline(3, 12, 7, R("cyan", 6))
    cv.hline(6, 9, 7, R("cyan", 7))

    # --- Recessed Glowing Cyan Holo-Interface Screen & Armored Side Cheeks (y=8..16) ---
    cv.fill_rect(1, 8, 14, 9, OUTLINE)
    # Heavy side armor cheek plates (x=2, x=13)
    cv.vline(2, 8, 16, R("vsteel", 4))
    cv.vline(13, 8, 16, R("vsteel", 2))
    # Holo-screen aperture (x=3..12, y=8..15)
    cv.fill_rect(3, 8, 10, 8, R("holoblue", 0))
    cv.stroke_rect(3, 8, 10, 8, R("holoblue", 4))
    # Crisp Crypto Hexagon / Coin Emblem on Left of Screen (x=5..8, y=10..13)
    cv.hline(6, 7, 10, R("cyan", 7))
    cv.vline(5, 11, 12, R("cyan", 6))
    cv.vline(8, 11, 12, R("cyan", 7))
    cv.hline(6, 7, 13, R("cyan", 6))
    cv.p(6, 11, "amber", 6)  # crisp golden-amber crypto core dot (1px accent, no wash!)
    # Mini exchange chart ticks on right of screen (x=10..11, y=10..13)
    cv.p(10, 12, "emerald", 6)
    cv.vline(11, 10, 12, R("cyan", 7))

    # --- Angled 3/4 Control Shelf, Illuminated Keypad & Card/Wallet Scanner (x=1..14, y=16..20) ---
    cv.fill_rect(1, 16, 14, 5, OUTLINE)
    cv.fill_rect(2, 17, 12, 3, R("wetslate", 3))
    cv.hline(2, 13, 17, R("vsteel", 5))
    # 3x2 Illuminated micro-keypad matrix (x=4..8, y=17..18)
    for kx in (4, 6, 8):
        cv.p(kx, 17, "vsteel", 7)
        cv.p(kx, 18, "cyan", 5)
    # Glowing emerald/cyan contactless crypto-wallet pad on right (x=10..12, y=17..18)
    cv.fill_rect(10, 17, 2, 2, R("emerald", 6))
    # Credit chip / cash dispenser slot under lip (y=20)
    cv.hline(4, 9, 20, R("ink", 0))
    cv.hline(5, 8, 20, R("cyan", 5))

    # --- Lower Armored Vault Pedestal (x=2..13, y=21..30) ---
    cv.fill_rect(2, 21, 12, 9, OUTLINE)
    cv.fill_rect(3, 21, 10, 8, R("wetslate", 2))
    # Vertical electric-cyan side accent LED piping (x=3 & x=12, y=22..27)
    cv.vline(3, 22, 27, R("cyan", 5))
    cv.vline(12, 22, 27, R("holoblue", 4))
    # Recessed armored vault door & bolt rivets (x=5..10, y=22..27)
    draw_panel_inset(cv, 5, 22, 6, 6, R("vsteel", 2), OUTLINE, R("vsteel", 4))
    cv.p(9, 24, "magenta", 5)  # security lock status LED
    # Heavy floor anchor flange (y=28..29)
    cv.hline(3, 12, 28, R("vsteel", 4))
    cv.hline(2, 13, 29, OUTLINE)

    return cv.im


# ===========================================================================
# Save, Strict Verification & 4x Labeled Contact Sheet
# ===========================================================================
def save_and_verify(im: Image.Image, filename: str, expected_size: tuple[int, int]) -> tuple[Path, SpriteReport]:
    if im.size != expected_size:
        raise RuntimeError(f"{filename}: expected size {expected_size}, got {im.size}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(OUT_DIR))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        im.save(tmp_path, format="PNG")
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

    rep = verify_sprite(target, ALLOWED_RGB, forbid_pure_black=True)
    if not rep.ok:
        raise RuntimeError(
            f"Verification failed for {filename}: pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
        )
    return target, rep


def render_contact_sheet_4x(paths: list[Path], out_path: Path) -> None:
    """Render a crisp 4x nearest-neighbor labeled QA contact sheet at out_path."""
    cols = 4
    rows = (len(paths) + cols - 1) // cols
    cell_w = 300
    cell_h = 310
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (18, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Card background (dark nocturnal plaza slate so dark outlines & neon glows read accurately)
        draw.rectangle(
            [x0 + 8, y0 + 28, x0 + cell_w - 8, y0 + cell_h - 8],
            fill=(34, 38, 58, 255),
            outline=(72, 82, 114, 255),
        )
        # Subtle 16px*4 = 64px tile grid lines inside preview stage
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 28 + ((cell_h - 36) - scaled.height) // 2

        draw.rectangle(
            [px - 1, py - 1, px + scaled.width, py + scaled.height],
            outline=(54, 62, 88, 255),
        )
        for gx in range(64, scaled.width, 64):
            draw.line([(px + gx, py), (px + gx, py + scaled.height - 1)], fill=(44, 50, 74, 255))
        for gy in range(64, scaled.height, 64):
            draw.line([(px, py + gy), (px + scaled.width - 1, py + gy)], fill=(44, 50, 74, 255))

        sheet.alpha_composite(scaled, (px, py))
        short = p.stem.replace("cp-ogv2-prop-", "")
        label = f"{idx + 1}. {short} ({w}x{h})"
        draw.text((x0 + 10, y0 + 8), label, fill=(226, 234, 250, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def main() -> None:
    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("cp-ogv2-prop-holo-koi-fountain.png", (64, 64), gen_holo_koi_fountain()),
        ("cp-ogv2-prop-holo-ad-totem-cyan.png", (32, 48), gen_holo_ad_totem_cyan()),
        ("cp-ogv2-prop-holo-ad-totem-pink.png", (32, 48), gen_holo_ad_totem_pink()),
        ("cp-ogv2-prop-neon-streetlamp-l.png", (16, 48), gen_neon_streetlamp_l()),
        ("cp-ogv2-prop-neon-streetlamp-r.png", (16, 48), gen_neon_streetlamp_r()),
        ("cp-ogv2-prop-security-mech-turret.png", (32, 32), gen_security_mech_turret()),
        ("cp-ogv2-prop-delivery-drone-pad.png", (32, 32), gen_delivery_drone_pad()),
        ("cp-ogv2-prop-cyber-dumpster.png", (48, 32), gen_cyber_dumpster()),
        ("cp-ogv2-prop-concrete-bench-led.png", (32, 32), gen_concrete_bench_led()),
        ("cp-ogv2-prop-ramen-table-red.png", (32, 32), gen_ramen_table_red()),
        ("cp-ogv2-prop-izakaya-table-cyan.png", (32, 32), gen_izakaya_table_cyan()),
        ("cp-ogv2-prop-atm-crypto-kiosk.png", (16, 32), gen_atm_crypto_kiosk()),
    ]

    print(f"Palette loaded: {len(ALLOWED_RGB)} unique RGB colors from {PALETTE_PATH.name}")
    print("-" * 118)
    written_paths: list[Path] = []
    for filename, exp_size, im in specs:
        target, rep = save_and_verify(im, filename, exp_size)
        written_paths.append(target)
        print(
            f"{filename:38s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:5.2f} | "
            f"sha256={rep.pixel_sha256}"
        )
    print("-" * 118)
    render_contact_sheet_4x(written_paths, CONTACT_SHEET_PATH)
    print(f"4x QA contact sheet rendered to: {CONTACT_SHEET_PATH}")
    print(f"All {len(specs)} Cyberpunk Neon City outdoor landmark & street props verified PASS.")


if __name__ == "__main__":
    main()
