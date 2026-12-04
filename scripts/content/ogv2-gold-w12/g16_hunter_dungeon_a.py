#!/usr/bin/env python3
"""
Gold Standard object-gen-v2 Wave 12 — Worker G16 (Hunter-Gate Raid Dungeon A)
Generates ONLY the 6 assigned 3/4 top-down pixel-art sprites:
  1. hg-dng-mana-vein-blue.png     (3x3 = 48x48px)
  2. hg-dng-mana-vein-crimson.png  (3x3 = 48x48px)
  3. hg-dng-mining-ore-cart.png    (3x2 = 48x32px)
  4. hg-dng-rune-pillar-pair.png   (4x4 = 64x64px)
  5. hg-dng-boss-chest-mythic.png  (3x2 = 48x32px)
  6. hg-dng-return-waystone.png    (3x3 = 48x48px)

Strict invariants:
  - Locked palette: harness/object-gen-v2/palettes/hunter-gate.json (pv == 0)
  - Binary alpha: strictly 0 or 255 (av == 0)
  - Zero pure black (#000000 == 0px); material-colored dark contours only
  - Authentic 3/4 top-down perspective (25-45% visible top planes, top-left daylight)
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
Point = Tuple[float, float]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# =============================================================================
# 1. LOCKED PALETTE & PIXEL-EXACT SCULPTING ENGINE
# =============================================================================


class FablePalette:
    """Strict wrapper around palettes/hunter-gate.json guaranteeing pv == 0."""

    def __init__(self, json_path: Path) -> None:
        data = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: set[Tuple[int, int, int]] = set()
        for name, hex_list in data["ramps"].items():
            cols: List[RGBA] = []
            for hx in hex_list:
                h = hx.lstrip("#")
                rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black forbidden in ramp {name}")
                self.allowed_rgb.add(rgb)
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class PixelCanvas:
    """Deterministic integer RGBA pixel canvas with zero anti-aliasing."""

    def __init__(self, width: int, height: int, pal: FablePalette) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: List[List[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def px(self, x: int, y: int, color: Optional[RGBA]) -> None:
        if color is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = color

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = TRANSPARENT

    def hspan(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = color

    def vspan(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = color

    def box(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        xa, xb = sorted((x0, x1))
        ya, yb = sorted((y0, y1))
        for y in range(ya, yb + 1):
            self.hspan(xa, xb, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        """Integer Bresenham line — strictly crisp 1px steps."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, pts: Sequence[Point], color: RGBA) -> None:
        """Half-open integer scanline polygon fill (zero AA)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sample_y = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sample_y < y2) or (y2 <= sample_y < y1):
                    t = (sample_y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hspan(xa, xb, y, color)

    def poly_shader(
        self,
        pts: Sequence[Point],
        shader_fn: Callable[[int, int], Optional[RGBA]],
    ) -> None:
        """Scanline polygon fill evaluated per pixel via shader_fn(x, y) -> RGBA."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sample_y = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sample_y < y2) or (y2 <= sample_y < y1):
                    t = (sample_y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    col = shader_fn(x, y)
                    if col is not None:
                        self.px(x, y, col)

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: Dict[str, Optional[RGBA]],
    ) -> None:
        """Blit an explicit ASCII pixel-art grid at (ox, oy). '.' or ' ' = skip."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(ox + dx, oy + dy, col)

    def verify_and_save(self, out_path: Path) -> None:
        """Enforce pv == 0, av == 0, and #000000 == 0px before writing PNG."""
        img = Image.new("RGBA", (self.w, self.h))
        flat: List[RGBA] = []
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    flat.append(TRANSPARENT)
                elif a == 255:
                    if (r, g, b) not in self.pal.allowed_rgb:
                        raise AssertionError(
                            f"Palette violation at ({x},{y}) in {out_path.name}: {(r,g,b)}"
                        )
                    if (r, g, b) == (0, 0, 0):
                        raise AssertionError(f"Pure black at ({x},{y}) in {out_path.name}")
                    flat.append((r, g, b, 255))
                else:
                    raise AssertionError(
                        f"Alpha violation a={a} at ({x},{y}) in {out_path.name}"
                    )
        img.putdata(flat)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")


def draw_faceted_prism(
    cv: PixelCanvas,
    tip: Point,
    crown_l: Point,
    crown_ml: Point,
    crown_mr: Point,
    crown_r: Point,
    base_l: Point,
    base_ml: Point,
    base_mr: Point,
    base_r: Point,
    *,
    cap_left_col: RGBA,
    cap_mid_col: RGBA,
    cap_right_col: RGBA,
    shaft_left_fn: Callable[[int, int], RGBA],
    shaft_mid_fn: Callable[[int, int], RGBA],
    shaft_right_fn: Callable[[int, int], RGBA],
    edge_dark: RGBA,
    ridge_bright: RGBA,
    ridge_mid: RGBA,
    sparkle_tip: Optional[RGBA] = None,
) -> None:
    """
    Render a true 3/4 hexagonal crystal prism with:
      - 3 pyramidal top termination facets (cap_left, cap_mid, cap_right)
      - 3 longitudinal prism faces (shaft_left, shaft_mid, shaft_right)
      - Crisp material-colored outer silhouette edges & internal specular facet ridges
    """
    # 1) Shaft longitudinal faces
    cv.poly_shader([crown_l, crown_ml, base_ml, base_l], shaft_left_fn)
    cv.poly_shader([crown_ml, crown_mr, base_mr, base_ml], shaft_mid_fn)
    cv.poly_shader([crown_mr, crown_r, base_r, base_mr], shaft_right_fn)

    # 2) 3/4 Pyramidal top cap facets (unmistakable 3/4 top crystal termination!)
    cv.poly([tip, crown_ml, crown_l], cap_left_col)
    cv.poly([tip, crown_mr, crown_ml], cap_mid_col)
    cv.poly([tip, crown_r, crown_mr], cap_right_col)

    # 3) Outer dark crystal contour (material dark, never pure black)
    tx, ty = round(tip[0]), round(tip[1])
    clx, cly = round(crown_l[0]), round(crown_l[1])
    cml_x, cml_y = round(crown_ml[0]), round(crown_ml[1])
    cmr_x, cmr_y = round(crown_mr[0]), round(crown_mr[1])
    crx, cry = round(crown_r[0]), round(crown_r[1])
    blx, bly = round(base_l[0]), round(base_l[1])
    bml_x, bml_y = round(base_ml[0]), round(base_ml[1])
    bmr_x, bmr_y = round(base_mr[0]), round(base_mr[1])
    brx, bry = round(base_r[0]), round(base_r[1])

    cv.line(tx, ty, clx, cly, edge_dark)
    cv.line(clx, cly, blx, bly, edge_dark)
    cv.line(tx, ty, crx, cry, edge_dark)
    cv.line(crx, cry, brx, bry, edge_dark)

    # 4) Specular internal facet ridges (jewelry-grade crisp crystal geometry!)
    cv.line(tx, ty + 1, cml_x, cml_y, ridge_bright)
    cv.line(clx + 1, cly, cml_x, cml_y, ridge_bright)
    cv.line(cml_x, cml_y, cmr_x, cmr_y, ridge_mid)
    cv.line(tx, ty + 1, cmr_x, cmr_y, ridge_mid)
    cv.line(cml_x, cml_y, bml_x, bml_y - 1, ridge_bright)
    cv.line(cmr_x, cmr_y, bmr_x, bmr_y - 1, ridge_mid)

    cv.px(tx, ty, edge_dark)
    if sparkle_tip is not None:
        cv.px(tx, ty + 1, sparkle_tip)
        cv.px(cml_x, cml_y, sparkle_tip)


# =============================================================================
# 2. SPRITE 1 — hg-dng-mana-vein-blue.png (3x3 = 48x48px)
#    Faceted cluster of 5 glowing high-purity azure/cyan mana crystals
#    (navy/blue/teal/glass/white crisp geometric crystal facets & specular edge
#    highlights!) erupting from dark basalt rock base (asphalt/stone).
# =============================================================================


def build_mana_vein_blue(pal: FablePalette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    c = pal.c

    # --- A. Grounded Contact Shadow & Sculpted Hexagonal Basalt Outcrop Base ---
    cv.poly([(5, 43), (43, 43), (45, 45), (39, 47), (9, 47), (3, 45)], c("kuro", 0))
    cv.poly([(4, 41), (44, 41), (46, 44), (41, 46), (7, 46), (2, 44)], c("asphalt", 0))

    # Back-top rock collar plane (y=29..38)
    cv.poly(
        [(7, 34), (14, 30), (24, 29), (35, 30), (41, 34), (39, 38), (9, 38)],
        c("asphalt", 3),
    )
    # Left 3/4 sunlit basalt shelf (top plane + vertical cleavage face)
    cv.poly([(3, 37), (9, 33), (17, 34), (15, 38), (5, 39)], c("stone", 3))
    cv.poly([(3, 38), (15, 38), (16, 44), (6, 45), (3, 42)], c("asphalt", 2))
    cv.line(4, 37, 14, 37, c("stone", 4))
    cv.line(9, 38, 10, 44, c("asphalt", 0))

    # Center-left basalt step block
    cv.poly([(13, 36), (23, 35), (24, 39), (14, 39)], c("asphalt", 4))
    cv.poly([(14, 39), (24, 39), (24, 45), (14, 45)], c("asphalt", 2))
    cv.line(14, 38, 23, 38, c("stone", 3))
    cv.line(14, 39, 14, 44, c("asphalt", 1))

    # Center-right basalt step block
    cv.poly([(23, 36), (34, 35), (35, 39), (24, 40)], c("asphalt", 3))
    cv.poly([(24, 40), (35, 39), (34, 45), (24, 46)], c("asphalt", 1))
    cv.line(24, 39, 34, 38, c("asphalt", 4))
    cv.line(24, 40, 24, 45, c("asphalt", 0))

    # Right basalt crag block (shaded side)
    cv.poly([(33, 34), (41, 33), (44, 37), (35, 39)], c("asphalt", 3))
    cv.poly([(35, 39), (44, 37), (44, 43), (39, 45), (34, 45)], c("asphalt", 1))
    cv.line(35, 38, 43, 37, c("asphalt", 4))
    cv.line(39, 38, 39, 44, c("asphalt", 0))

    # Diagonal refraction shaders for azure/cyan quartz crystals (zero horizontal banding!)
    def azure_left_fn(y0: int, y1: int) -> Callable[[int, int], RGBA]:
        span = max(1, y1 - y0)

        def _f(x: int, y: int) -> RGBA:
            d = ((y - y0) * 2 + (x % 5)) / (span * 2.0)
            if d < 0.25:
                return c("white", 5)
            if d < 0.62:
                return c("glass", 6) if (x + y) % 6 == 0 else c("glass", 5)
            return c("teal", 5)

        return _f

    def azure_mid_fn(y0: int, y1: int) -> Callable[[int, int], RGBA]:
        span = max(1, y1 - y0)

        def _f(x: int, y: int) -> RGBA:
            diag = (2 * (y - y0) + (x - 18)) / (span * 2.0)
            if (x + y) % 7 in (0, 1):
                return c("glass", 5)
            if diag > 0.72:
                return c("teal", 5)
            if diag > 0.42:
                return c("teal", 3)
            return c("blue", 4)

        return _f

    def azure_right_fn(y0: int, y1: int) -> Callable[[int, int], RGBA]:
        span = max(1, y1 - y0)

        def _f(x: int, y: int) -> RGBA:
            diag = (2 * (y - y0) - (x - 24)) / (span * 2.0)
            if diag < 0.35:
                return c("blue", 3)
            if diag < 0.70:
                return c("blue", 2)
            return c("navy", 1)

        return _f

    # --- B. 5 High-Purity Azure/Cyan Hexagonal Mana Crystals ---
    # CRYSTAL 3 (Left Jutting Prism, angled -24 deg, x=6..20, y=13..36)
    draw_faceted_prism(
        cv,
        tip=(7, 13),
        crown_l=(6, 19),
        crown_ml=(10, 18),
        crown_mr=(13, 17),
        crown_r=(15, 16),
        base_l=(12, 35),
        base_ml=(15, 35),
        base_mr=(18, 34),
        base_r=(20, 33),
        cap_left_col=c("white", 6),
        cap_mid_col=c("glass", 5),
        cap_right_col=c("blue", 4),
        shaft_left_fn=azure_left_fn(17, 35),
        shaft_mid_fn=azure_mid_fn(17, 35),
        shaft_right_fn=azure_right_fn(16, 34),
        edge_dark=c("navy", 0),
        ridge_bright=c("white", 6),
        ridge_mid=c("glass", 5),
        sparkle_tip=c("white", 6),
    )

    # CRYSTAL 2 (Back-Right Tall Secondary Spire, angled +14 deg, x=24..37, y=7..35)
    draw_faceted_prism(
        cv,
        tip=(34, 7),
        crown_l=(27, 13),
        crown_ml=(31, 14),
        crown_mr=(35, 14),
        crown_r=(37, 13),
        base_l=(24, 34),
        base_ml=(28, 35),
        base_mr=(32, 35),
        base_r=(34, 34),
        cap_left_col=c("glass", 6),
        cap_mid_col=c("teal", 5),
        cap_right_col=c("blue", 3),
        shaft_left_fn=azure_left_fn(13, 35),
        shaft_mid_fn=azure_mid_fn(13, 35),
        shaft_right_fn=azure_right_fn(13, 35),
        edge_dark=c("navy", 0),
        ridge_bright=c("white", 6),
        ridge_mid=c("glass", 5),
        sparkle_tip=c("white", 6),
    )

    # CRYSTAL 1 (Sovereign Center Spire, tallest, x=15..27, y=2..36)
    draw_faceted_prism(
        cv,
        tip=(20, 2),
        crown_l=(15, 10),
        crown_ml=(19, 11),
        crown_mr=(24, 11),
        crown_r=(27, 9),
        base_l=(16, 35),
        base_ml=(20, 36),
        base_mr=(24, 36),
        base_r=(27, 35),
        cap_left_col=c("white", 6),
        cap_mid_col=c("glass", 6),
        cap_right_col=c("blue", 4),
        shaft_left_fn=azure_left_fn(10, 36),
        shaft_mid_fn=azure_mid_fn(10, 36),
        shaft_right_fn=azure_right_fn(9, 36),
        edge_dark=c("navy", 0),
        ridge_bright=c("white", 6),
        ridge_mid=c("glass", 6),
        sparkle_tip=c("white", 6),
    )
    # Diagonal internal quartz refraction streaks on Sovereign Spire
    cv.line(16, 15, 19, 18, c("white", 6))
    cv.line(20, 16, 23, 19, c("glass", 6))
    cv.line(20, 23, 23, 26, c("teal", 4))

    # CRYSTAL 4 (Front-Right Wide 3/4 Jutting Prism, angled +28 deg, x=28..43, y=18..38)
    draw_faceted_prism(
        cv,
        tip=(42, 18),
        crown_l=(33, 21),
        crown_ml=(36, 23),
        crown_mr=(40, 25),
        crown_r=(43, 24),
        base_l=(28, 35),
        base_ml=(31, 37),
        base_mr=(35, 37),
        base_r=(38, 36),
        cap_left_col=c("white", 6),
        cap_mid_col=c("glass", 5),
        cap_right_col=c("blue", 3),
        shaft_left_fn=azure_left_fn(21, 37),
        shaft_mid_fn=azure_mid_fn(22, 37),
        shaft_right_fn=azure_right_fn(24, 37),
        edge_dark=c("navy", 0),
        ridge_bright=c("white", 6),
        ridge_mid=c("glass", 5),
        sparkle_tip=c("white", 6),
    )

    # CRYSTAL 5 (Foreground Center-Left Jewel Prism — bold 3/4 top termination! x=13..24, y=20..39)
    draw_faceted_prism(
        cv,
        tip=(18, 20),
        crown_l=(13, 25),
        crown_ml=(17, 27),
        crown_mr=(22, 27),
        crown_r=(24, 24),
        base_l=(14, 37),
        base_ml=(18, 39),
        base_mr=(22, 39),
        base_r=(24, 37),
        cap_left_col=c("white", 6),
        cap_mid_col=c("glass", 6),
        cap_right_col=c("teal", 4),
        shaft_left_fn=azure_left_fn(25, 39),
        shaft_mid_fn=azure_mid_fn(26, 39),
        shaft_right_fn=azure_right_fn(24, 39),
        edge_dark=c("navy", 0),
        ridge_bright=c("white", 6),
        ridge_mid=c("glass", 6),
        sparkle_tip=c("white", 6),
    )
    # Crisp diagonal refraction glint across foreground prism mid-face
    cv.line(18, 29, 21, 32, c("glass", 6))
    cv.line(18, 33, 21, 36, c("teal", 4))

    # --- C. Foreground Basalt Collar Overlap & Luminous Mana Vein Fissures ---
    rock_lips = [
        "..ssSSss....ssSSs....sSSss....ssSs..",
        ".sAAAAAAss.sAAAAAss.sAAAAAss.sAAAAs.",
        "..aaddddaaaadddddaaaadddddaaaaddda..",
    ]
    lip_map = {
        "S": c("stone", 4),
        "s": c("asphalt", 4),
        "A": c("asphalt", 3),
        "a": c("asphalt", 2),
        "d": c("asphalt", 1),
    }
    cv.stamp(6, 36, rock_lips, lip_map)

    splinter_l = [
        "..N..",
        ".NWN.",
        ".GTB.",
        "NGTBN",
    ]
    splinter_map = {
        "N": c("navy", 0),
        "W": c("white", 6),
        "G": c("glass", 5),
        "T": c("teal", 4),
        "B": c("blue", 2),
    }
    cv.stamp(7, 33, splinter_l, splinter_map)
    cv.stamp(37, 32, splinter_l, splinter_map)

    # Glowing cyan/azure mana fissures snaking down the dark basalt front faces
    fissures = [
        (11, 39, c("teal", 5)), (12, 40, c("glass", 6)), (13, 41, c("teal", 4)),
        (13, 42, c("blue", 4)), (14, 43, c("teal", 3)), (12, 41, c("blue", 2)),
        (21, 39, c("white", 6)), (21, 40, c("glass", 6)), (22, 41, c("teal", 5)),
        (23, 42, c("teal", 4)), (23, 43, c("blue", 4)), (24, 44, c("teal", 2)),
        (20, 40, c("blue", 3)),
        (33, 39, c("glass", 5)), (34, 40, c("teal", 4)), (35, 41, c("teal", 3)),
        (36, 42, c("blue", 3)), (37, 43, c("blue", 2)),
        (7, 41, c("glass", 6)), (8, 41, c("teal", 4)), (8, 42, c("blue", 3)),
        (40, 40, c("glass", 5)), (41, 40, c("teal", 3)),
    ]
    for fx, fy, fcol in fissures:
        cv.px(fx, fy, fcol)

    # Crisp 1-2px star glints near top crystal points
    for gx, gy, gcol in [
        (12, 7, c("glass", 6)), (11, 7, c("teal", 4)), (12, 6, c("teal", 4)),
        (39, 10, c("white", 6)), (40, 10, c("glass", 5)),
        (5, 24, c("teal", 5)), (43, 28, c("glass", 5)),
    ]:
        cv.px(gx, gy, gcol)

    return cv


# =============================================================================
# 3. SPRITE 2 — hg-dng-mana-vein-crimson.png (3x3 = 48x48px)
#    Jagged Red-Gate blood-mana crystal cluster (red/maple/orange/pink/yellow
#    internal glow facets) jutting from scorched obsidian crag (kuro/asphalt).
# =============================================================================


def build_mana_vein_crimson(pal: FablePalette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    c = pal.c

    # --- A. Scorched Volcanic Obsidian Crag Base (kuro / asphalt + ember cracks) ---
    cv.poly([(3, 43), (45, 43), (46, 45), (40, 47), (8, 47), (2, 45)], c("kuro", 0))
    cv.poly([(2, 40), (45, 40), (46, 43), (42, 46), (6, 46), (1, 43)], c("asphalt", 0))

    cv.poly([(5, 34), (15, 29), (28, 29), (39, 31), (44, 36), (40, 39), (6, 39)], c("kuro", 2))
    # Left obsidian fang crag
    cv.poly([(2, 36), (8, 32), (15, 35), (13, 39), (4, 40)], c("kuro", 3))
    cv.poly([(2, 37), (13, 39), (14, 45), (5, 45), (2, 42)], c("kuro", 1))
    cv.line(3, 36, 9, 33, c("kuro", 5))
    cv.line(9, 33, 14, 35, c("asphalt", 4))

    # Center-left scorched obsidian slab
    cv.poly([(13, 36), (26, 35), (27, 40), (13, 40)], c("asphalt", 2))
    cv.poly([(13, 40), (27, 40), (26, 46), (14, 45)], c("kuro", 1))
    cv.line(14, 36, 25, 36, c("kuro", 4))

    # Right sharp obsidian shelf
    cv.poly([(26, 36), (38, 34), (45, 36), (43, 40), (27, 40)], c("kuro", 2))
    cv.poly([(27, 40), (43, 40), (44, 44), (38, 46), (26, 46)], c("kuro", 0))
    cv.line(28, 36, 39, 35, c("kuro", 4))
    cv.line(39, 35, 44, 37, c("asphalt", 3))

    # Diagonal internal blood-glow shaders (angled refraction planes, zero boxy blocks!)
    def blood_left_shader(y_top: int, y_bot: int) -> Callable[[int, int], RGBA]:
        span = max(1, y_bot - y_top)

        def _fn(x: int, y: int) -> RGBA:
            t = (2 * (y - y_top) + ((x - 12) % 5)) / (span * 2.0)
            if t < 0.24:
                return c("pink", 4)
            if t < 0.56:
                return c("pink", 4) if (x + y) % 6 == 0 else c("red", 4)
            if t < 0.80:
                return c("orange", 4)
            return c("yellow", 4)

        return _fn

    def blood_mid_shader(y_top: int, y_bot: int) -> Callable[[int, int], RGBA]:
        span = max(1, y_bot - y_top)

        def _fn(x: int, y: int) -> RGBA:
            t = (2 * (y - y_top) + (x - 20) * 0.4) / (span * 2.0)
            if t > 0.78:
                return c("yellow", 4) if (x + y) % 3 == 0 else c("orange", 4)
            if t > 0.54:
                return c("orange", 3) if (x - y) % 5 in (0, 1) else c("red", 3)
            if (x + y) % 7 in (0, 1):
                return c("red", 4)
            return c("maple", 3) if t < 0.28 else c("red", 2)

        return _fn

    def blood_right_shader(y_top: int, y_bot: int) -> Callable[[int, int], RGBA]:
        span = max(1, y_bot - y_top)

        def _fn(x: int, y: int) -> RGBA:
            t = (2 * (y - y_top) - (x - 26) * 0.4) / (span * 2.0)
            if t > 0.82:
                return c("red", 2)
            if t > 0.44:
                return c("maple", 2)
            return c("maple", 1)

        return _fn

    # --- B. Asymmetric Jagged S-Rank Blood-Mana Shards ---
    # SHARD C (Far-Left Aggressive Low Reckless Spike, angled -36 deg, x=3..17, y=18..35)
    draw_faceted_prism(
        cv,
        tip=(3, 18),
        crown_l=(3, 23),
        crown_ml=(6, 22),
        crown_mr=(9, 21),
        crown_r=(11, 19),
        base_l=(10, 35),
        base_ml=(13, 35),
        base_mr=(16, 34),
        base_r=(17, 32),
        cap_left_col=c("pink", 5),
        cap_mid_col=c("red", 4),
        cap_right_col=c("maple", 3),
        shaft_left_fn=blood_left_shader(19, 35),
        shaft_mid_fn=blood_mid_shader(19, 35),
        shaft_right_fn=blood_right_shader(19, 35),
        edge_dark=c("maple", 0),
        ridge_bright=c("pink", 5),
        ridge_mid=c("orange", 4),
        sparkle_tip=c("yellow", 5),
    )

    # SHARD B (Left-Center Twin-Cleaved Blood Fang, angled -14 deg, x=10..22, y=6..36)
    draw_faceted_prism(
        cv,
        tip=(13, 6),
        crown_l=(10, 13),
        crown_ml=(14, 14),
        crown_mr=(18, 13),
        crown_r=(20, 11),
        base_l=(13, 35),
        base_ml=(17, 36),
        base_mr=(20, 35),
        base_r=(22, 34),
        cap_left_col=c("pink", 5),
        cap_mid_col=c("orange", 4),
        cap_right_col=c("red", 2),
        shaft_left_fn=blood_left_shader(11, 36),
        shaft_mid_fn=blood_mid_shader(11, 36),
        shaft_right_fn=blood_right_shader(11, 36),
        edge_dark=c("maple", 0),
        ridge_bright=c("pink", 5),
        ridge_mid=c("orange", 5),
        sparkle_tip=c("pink", 5),
    )

    # SHARD A (Right-Center Sweeping S-Rank Titan Blade! x=20..35, y=2..36)
    draw_faceted_prism(
        cv,
        tip=(30, 2),
        crown_l=(23, 10),
        crown_ml=(27, 11),
        crown_mr=(32, 12),
        crown_r=(35, 10),
        base_l=(20, 35),
        base_ml=(24, 36),
        base_mr=(29, 36),
        base_r=(32, 35),
        cap_left_col=c("pink", 5),
        cap_mid_col=c("red", 4),
        cap_right_col=c("maple", 2),
        shaft_left_fn=blood_left_shader(9, 36),
        shaft_mid_fn=blood_mid_shader(9, 36),
        shaft_right_fn=blood_right_shader(9, 36),
        edge_dark=c("maple", 0),
        ridge_bright=c("yellow", 5),
        ridge_mid=c("pink", 4),
        sparkle_tip=c("yellow", 5),
    )
    cv.line(26, 15, 25, 22, c("orange", 4))
    cv.line(25, 23, 24, 31, c("yellow", 4))
    cv.line(24, 28, 24, 34, c("yellow", 5))

    # SHARD D (Far-Right Serrated Outcrop Blade, angled +32 deg, x=30..45, y=14..36)
    draw_faceted_prism(
        cv,
        tip=(44, 14),
        crown_l=(36, 18),
        crown_ml=(39, 20),
        crown_mr=(42, 21),
        crown_r=(45, 20),
        base_l=(30, 34),
        base_ml=(33, 36),
        base_mr=(37, 36),
        base_r=(40, 35),
        cap_left_col=c("pink", 5),
        cap_mid_col=c("red", 4),
        cap_right_col=c("maple", 2),
        shaft_left_fn=blood_left_shader(18, 36),
        shaft_mid_fn=blood_mid_shader(18, 36),
        shaft_right_fn=blood_right_shader(18, 36),
        edge_dark=c("maple", 0),
        ridge_bright=c("pink", 5),
        ridge_mid=c("orange", 4),
        sparkle_tip=c("pink", 5),
    )

    # SHARD E (Foreground Blazing Blood-Core Cluster — wide 3/4 chisel top! x=17..30, y=19..39)
    draw_faceted_prism(
        cv,
        tip=(23, 19),
        crown_l=(17, 24),
        crown_ml=(22, 26),
        crown_mr=(27, 26),
        crown_r=(30, 23),
        base_l=(18, 37),
        base_ml=(22, 39),
        base_mr=(27, 39),
        base_r=(29, 37),
        cap_left_col=c("yellow", 5),
        cap_mid_col=c("pink", 5),
        cap_right_col=c("red", 3),
        shaft_left_fn=blood_left_shader(23, 39),
        shaft_mid_fn=blood_mid_shader(24, 39),
        shaft_right_fn=blood_right_shader(23, 39),
        edge_dark=c("maple", 0),
        ridge_bright=c("yellow", 5),
        ridge_mid=c("pink", 5),
        sparkle_tip=c("yellow", 5),
    )
    # Crisp diagonal blood-refraction streak across foreground shard
    cv.line(23, 28, 26, 31, c("pink", 4))
    cv.line(23, 32, 26, 35, c("orange", 5))

    # Secondary sharp foreground left-spur
    spur_rows = [
        "...M....",
        "..MPM...",
        ".MPORM..",
        ".MORrMM.",
        "MORyrmM.",
        "MRyYrmM.",
    ]
    spur_map = {
        "M": c("maple", 0),
        "P": c("pink", 5),
        "O": c("orange", 4),
        "R": c("red", 3),
        "r": c("maple", 2),
        "m": c("maple", 1),
        "y": c("orange", 5),
        "Y": c("yellow", 5),
    }
    cv.stamp(9, 29, spur_rows, spur_map)

    # --- C. Scorched Obsidian Collar & Molten Crimson/Amber Crag Fissures ---
    obs_collar = [
        "..kkKrk....krKRrk....krKkk...kkKkk..",
        ".kKKKKKkk.kKKKKKKkk.kKKKKKk.kKKKKKk.",
        "..kddddkkkkddddddkkkkdddddkkkddddk..",
    ]
    obs_map = {
        "K": c("kuro", 3),
        "k": c("kuro", 2),
        "d": c("kuro", 1),
        "r": c("red", 3),
        "R": c("orange", 4),
    }
    cv.stamp(5, 36, obs_collar, obs_map)

    ember_cracks = [
        (8, 38, c("orange", 4)), (9, 39, c("yellow", 5)), (10, 40, c("orange", 4)),
        (11, 41, c("red", 4)), (12, 42, c("red", 3)), (12, 43, c("maple", 3)),
        (10, 41, c("maple", 2)),
        (22, 39, c("yellow", 5)), (23, 40, c("yellow", 5)), (23, 41, c("orange", 4)),
        (24, 42, c("red", 4)), (25, 43, c("red", 3)), (25, 44, c("maple", 3)),
        (22, 41, c("red", 3)), (21, 42, c("maple", 2)),
        (33, 38, c("orange", 5)), (34, 39, c("orange", 4)), (35, 40, c("red", 4)),
        (36, 41, c("red", 3)), (37, 42, c("maple", 3)), (38, 43, c("maple", 2)),
        (34, 41, c("red", 2)), (33, 42, c("maple", 2)),
        (5, 41, c("orange", 4)), (6, 42, c("red", 3)),
        (41, 39, c("orange", 4)), (42, 40, c("red", 3)),
    ]
    for ex, ey, ecol in ember_cracks:
        cv.px(ex, ey, ecol)

    for sx, sy, scol in [
        (8, 10, c("pink", 5)), (8, 11, c("red", 3)),
        (38, 7, c("yellow", 5)), (39, 7, c("orange", 4)), (38, 8, c("red", 4)),
        (43, 25, c("orange", 4)),
    ]:
        cv.px(sx, sy, scol)

    return cv


# =============================================================================
# 4. SPRITE 3 — hg-dng-mining-ore-cart.png (3x2 = 48x32px)
#    Riveted iron minecart on short rail tie base (steel/asphalt/wood)
#    overflowing with sparkling blue & cyan raw mana-stone chunks
#    (blue/teal/white), with a steel pickaxe resting beside it.
# =============================================================================


def build_mining_ore_cart(pal: FablePalette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    c = pal.c

    # --- A. 3/4 Short Wooden Rail-Tie Track Bed & Parallel Steel Rails ---
    cv.hspan(2, 45, 29, c("asphalt", 0))
    cv.hspan(3, 46, 30, c("kuro", 0))
    cv.hspan(6, 37, 28, c("asphalt", 0))

    # 5 angled 3/4 wooden sleepers/ties (wood / darkwood) showing top + front thickness
    for tx in (4, 11, 18, 25, 32):
        cv.hspan(tx + 1, tx + 4, 23, c("wood", 4))
        cv.hspan(tx, tx + 4, 24, c("wood", 5))
        cv.hspan(tx, tx + 3, 25, c("wood", 4))
        cv.hspan(tx - 1, tx + 3, 26, c("wood", 5))
        cv.hspan(tx - 1, tx + 3, 27, c("wood", 4))
        cv.hspan(tx - 1, tx + 3, 28, c("darkwood", 2))
        cv.px(tx - 1, 29, c("darkwood", 1))
        cv.px(tx + 3, 29, c("darkwood", 1))
        cv.hspan(tx, tx + 2, 29, c("wood", 2))

    # Back 3/4 Steel Rail (y=23..24)
    cv.hspan(1, 38, 23, c("steel", 5))
    cv.hspan(1, 38, 24, c("steel", 2))
    cv.px(1, 23, c("steel", 3))
    cv.px(38, 23, c("steel", 3))

    # Front 3/4 Steel Rail (y=26..28)
    cv.hspan(1, 38, 26, c("steel", 6))
    cv.hspan(1, 38, 27, c("steel", 3))
    cv.hspan(1, 38, 28, c("steel", 0))
    for rx in (5, 12, 19, 26, 33):
        cv.px(rx, 27, c("steel", 1))

    # --- B. 3/4 Open-Top Trough & Overflowing Raw Mana-Stone Chunks ---
    # Back steel rim & dark trough interior visible around crystal heap
    cv.hspan(7, 33, 7, c("steel", 0))
    cv.hspan(7, 33, 8, c("steel", 4))
    cv.box(6, 9, 34, 13, c("navy", 0))

    # 8 Individually Sculpted Sparkling Raw Mana-Stone Chunks heaped inside trough
    ore_heap = [
        ".........nn..........nn.......",
        "........nWWn..nn....nWGn......",
        "...nn..nWGGTnnWWn..nWGTBn.nn..",
        "..nWWnnWGTTTWWGGTnnGTTTBBnWWn.",
        ".nWGGTWGTTTTGTTTTWGTTTBBnWGGTn",
        "nWGTTBGGTTbbGTTTbbGTTBBnnGTTTB",
        "nGTTBBnGTbbbGTTbbbGTBBnWWGTTTb",
        "WGTTBBnWGGTTWGGTTbGTTBnWGGTTbb",
        "GTTTbnnGTTTTGTTTTbGTBBnGTTTTbb",
    ]
    ore_map = {
        "n": c("navy", 0),
        "W": c("white", 6),
        "G": c("glass", 6),
        "T": c("teal", 4),
        "B": c("blue", 4),
        "b": c("blue", 2),
    }
    cv.stamp(7, 2, ore_heap, ore_map)

    for ox, oy, ocol in [
        (16, 4, c("glass", 5)), (17, 5, c("teal", 5)), (22, 5, c("white", 6)),
        (27, 4, c("teal", 5)), (28, 5, c("glass", 5)), (11, 6, c("teal", 5)),
        (20, 7, c("blue", 3)), (25, 7, c("navy", 2)), (32, 6, c("white", 6)),
        (14, 9, c("teal", 5)), (23, 9, c("glass", 6)), (30, 8, c("teal", 5)),
    ]:
        cv.px(ox, oy, ocol)

    # --- C. 3/4 Riveted Iron Minecart Body (Clear 3/4 Rim Collar + Trapezoidal Body) ---
    # Left 3/4 angled side rim & side wall (x=4..9, y=8..22)
    cv.line(7, 7, 4, 12, c("steel", 0))
    cv.line(8, 8, 5, 12, c("steel", 6))  # bright sunlit left 3/4 top rim!
    cv.line(9, 8, 6, 12, c("steel", 4))
    cv.line(9, 9, 7, 12, c("steel", 1))  # inner rim shadow
    # Left side wall trapezoidal panel
    cv.poly([(4, 13), (9, 13), (10, 22), (6, 21)], c("asphalt", 3))
    cv.line(4, 13, 6, 21, c("steel", 0))
    cv.line(5, 13, 7, 21, c("steel", 4))
    cv.px(6, 15, c("steel", 6))
    cv.px(7, 19, c("steel", 6))

    # Right 3/4 angled side rim connecting back corner (33,8) to front-right corner (35,12)
    cv.line(33, 7, 36, 12, c("steel", 0))
    cv.line(32, 8, 35, 12, c("steel", 5))
    cv.line(31, 9, 34, 12, c("steel", 2))

    # Front Horizontal Rolled-Steel Top Rim Lip (y=12..13, x=5..35)
    cv.hspan(5, 35, 12, c("steel", 6))
    cv.hspan(5, 35, 13, c("steel", 3))
    cv.hspan(6, 34, 14, c("steel", 0))
    # 2 raw crystal chunks spilling slightly over the front lip
    cv.px(17, 12, c("white", 6))
    cv.px(18, 12, c("teal", 4))
    cv.px(27, 12, c("glass", 6))
    cv.px(28, 12, c("blue", 4))

    # Front Trapezoidal Riveted Iron Body (x=8..35, y=15..22)
    cv.poly([(8, 15), (35, 15), (33, 22), (9, 22)], c("asphalt", 3))
    for bay_x0, bay_x1 in ((10, 16), (18, 24), (26, 32)):
        cv.box(bay_x0, 15, bay_x1, 16, c("asphalt", 2))
        cv.box(bay_x0, 17, bay_x1, 19, c("asphalt", 3))
        cv.box(bay_x0, 20, bay_x1, 21, c("asphalt", 2))
        cv.hspan(bay_x0, bay_x1 - 1, 17, c("asphalt", 4))

    # Vertical Steel Rib Straps + Crisp Rivets
    for rib_x in (9, 17, 25, 33):
        cv.vspan(rib_x, 14, 22, c("steel", 4))
        cv.vspan(rib_x + 1, 15, 22, c("steel", 1))
        for ry in (15, 18, 21):
            cv.px(rib_x, ry, c("steel", 6))
    cv.line(35, 14, 34, 22, c("steel", 0))

    # Lower Iron Chassis Frame & Left Hitch Coupler
    cv.hspan(7, 34, 22, c("steel", 2))
    cv.hspan(7, 34, 23, c("steel", 0))
    cv.box(2, 19, 5, 21, c("steel", 1))
    cv.hspan(2, 5, 19, c("steel", 4))
    cv.px(2, 20, c("steel", 5))
    cv.px(1, 20, c("steel", 0))

    # --- D. Two Heavy Flanged Cast-Iron Rail Wheels (y=21..28) ---
    wheel_rows = [
        "..sSSSs..",
        ".sSdddSs.",
        "sSdWWWdSs",
        "sSdWdWdSs",
        "sSddWddSs",
        ".sSdddSs.",
        "..sssss..",
    ]
    wheel_map = {
        "s": c("steel", 0),
        "S": c("steel", 4),
        "d": c("asphalt", 1),
        "W": c("steel", 5),
    }
    cv.stamp(9, 21, wheel_rows, wheel_map)
    cv.stamp(23, 21, wheel_rows, wheel_map)
    cv.px(11, 21, c("steel", 6))
    cv.px(10, 22, c("steel", 6))
    cv.px(25, 21, c("steel", 6))
    cv.px(24, 22, c("steel", 6))

    # --- E. Forged Steel Pickaxe (100% Continuous Hardwood Shaft + Forged Head) ---
    # Spilled cyan/blue mana crystal chunks at foot (x=33..41, y=25..29)
    spilled_rows = [
        "...nWWn..",
        "..nWGGTn.",
        ".nWGTTBBn",
        "nWGTbbbBn",
        ".nnnnnnn.",
    ]
    cv.stamp(33, 25, spilled_rows, ore_map)

    # Continuous solid diagonal hardwood shaft on EVERY row y=12..29!
    for hy in range(12, 30):
        hx = 39 + (hy - 12) // 3  # smooth continuous 39 -> 44 diagonal shaft
        cv.px(hx - 1, hy, c("darkwood", 1))
        cv.px(hx, hy, c("cedar", 5))      # sunlit hardwood grain
        cv.px(hx + 1, hy, c("wood", 4))   # warm mid-wood
        cv.px(hx + 2, hy, c("darkwood", 0))
    # Rounded wooden pommel cap at bottom of handle (y=29..30)
    cv.hspan(44, 46, 30, c("darkwood", 0))

    # Curved Double-Pointed Forged Steel Pickaxe Head + Socket Collar (x=33..47, y=9..16)
    pick_head = [
        "......sss......",  # y=9   top of iron socket + wooden tenon tip
        "....ssSwSss....",  # y=10  wooden handle tip peeking through iron eye!
        "..ssSSsSsSSss..",  # y=11  heavy forged iron collar + curved arms
        ".sWWWWsSsSSSSs.",  # y=12  gleaming sunlit left pick blade & right adze blade
        "sWWSSssSssSSWWs",  # y=13  forged bevel + central collar grip
        "sWSss.....ssSWs",  # y=14  curved sharp steel points
        "Wss.........ssW",  # y=15  gleaming white-steel pick tips!
    ]
    pick_map = {
        "s": c("steel", 0),
        "S": c("steel", 4),
        "W": c("steel", 6),
        "w": c("cedar", 5),
    }
    cv.stamp(33, 9, pick_head, pick_map)
    cv.px(33, 15, c("white", 6))
    cv.px(47, 15, c("white", 6))
    cv.px(40, 12, c("steel", 6))  # central socket rivet

    return cv


# =============================================================================
# 5. SPRITE 4 — hg-dng-rune-pillar-pair.png (4x4 = 64x64px)
#    Twin 3/4 carved ancient dungeon obelisk columns (stone/kawara, square 3/4
#    top capitals & stepped bases) etched with luminous cyan arcane runes.
# =============================================================================


def _draw_single_rune_obelisk(
    cv: PixelCanvas,
    ox: int,
    pal: FablePalette,
    rune_glyphs: Sequence[Sequence[str]],
    crack_side: str,
) -> None:
    """
    Draw one monumental 3/4 square dungeon obelisk column at x=ox..ox+22, y=2..62.
    Includes unmistakable 7px-deep 3/4 square top capital slab, dentil cornice,
    ashlar shaft + 3px right-side 3/4 depth wall, recessed cyan rune channel,
    and two-tier 3/4 stepped plinth base.
    """
    c = pal.c

    # 1) Grounded Bottom-Right Contact Shadow (y=59..62)
    cv.box(ox + 1, 60, ox + 22, 62, c("kuro", 0))
    cv.box(ox + 21, 56, ox + 23, 61, c("asphalt", 0))

    # 2) Lower Tier 3/4 Stepped Pedestal Base (y=52..60)
    cv.poly(
        [(ox, 55), (ox + 3, 52), (ox + 21, 52), (ox + 18, 55)],
        c("stone", 5),
    )
    cv.hspan(ox + 1, ox + 18, 55, c("stone", 6))
    cv.box(ox, 56, ox + 18, 60, c("kawara", 3))
    cv.hspan(ox + 1, ox + 17, 56, c("stone", 4))
    cv.hspan(ox + 1, ox + 17, 59, c("kawara", 2))
    cv.hspan(ox, ox + 18, 60, c("kawara", 0))
    cv.vspan(ox, 55, 60, c("kawara", 0))
    cv.vspan(ox + 1, 56, 59, c("stone", 5))
    cv.vspan(ox + 6, 56, 59, c("kawara", 1))
    cv.vspan(ox + 13, 56, 59, c("kawara", 1))
    cv.poly(
        [(ox + 19, 55), (ox + 21, 52), (ox + 21, 58), (ox + 19, 60)],
        c("kawara", 1),
    )
    cv.vspan(ox + 18, 55, 60, c("kawara", 2))
    cv.vspan(ox + 21, 52, 58, c("kawara", 0))

    # 3) Upper Tier 3/4 Torus / Plinth Molding (y=48..54)
    cv.poly(
        [(ox + 1, 51), (ox + 4, 48), (ox + 20, 48), (ox + 17, 51)],
        c("kawara", 6),
    )
    cv.hspan(ox + 2, ox + 17, 51, c("stone", 6))
    cv.box(ox + 1, 52, ox + 17, 54, c("stone", 3))
    cv.hspan(ox + 2, ox + 16, 52, c("stone", 4))
    cv.hspan(ox + 1, ox + 17, 54, c("kawara", 1))
    cv.vspan(ox + 1, 51, 54, c("kawara", 0))
    cv.poly(
        [(ox + 18, 51), (ox + 20, 48), (ox + 20, 52), (ox + 18, 54)],
        c("kawara", 2),
    )
    cv.vspan(ox + 20, 48, 52, c("kawara", 0))

    # 4) Carved Ancient Obelisk Shaft (y=15..49)
    cv.box(ox + 2, 15, ox + 16, 49, c("kawara", 4))
    cv.vspan(ox + 2, 15, 49, c("kawara", 0))
    cv.vspan(ox + 3, 15, 49, c("stone", 5))
    cv.vspan(ox + 4, 15, 49, c("kawara", 5))
    cv.vspan(ox + 5, 15, 49, c("kawara", 3))
    cv.vspan(ox + 13, 15, 49, c("kawara", 5))
    cv.vspan(ox + 14, 15, 49, c("kawara", 4))
    cv.vspan(ox + 15, 15, 49, c("kawara", 3))
    cv.vspan(ox + 16, 15, 49, c("kawara", 2))
    # Right 3/4 Side Depth Face of Shaft
    cv.box(ox + 17, 14, ox + 18, 49, c("kawara", 1))
    cv.vspan(ox + 17, 15, 49, c("stone", 1))
    cv.vspan(ox + 19, 13, 49, c("kawara", 0))

    # Horizontal weathered ashlar masonry course joints
    for jy in (22, 30, 38, 45):
        cv.hspan(ox + 3, ox + 5, jy, c("kawara", 2))
        cv.hspan(ox + 3, ox + 5, jy + 1, c("stone", 6))
        cv.hspan(ox + 13, ox + 16, jy, c("kawara", 1))
        cv.hspan(ox + 13, ox + 15, jy + 1, c("kawara", 5))
        cv.line(ox + 17, jy, ox + 18, jy - 1, c("kawara", 0))

    if crack_side == "left":
        cv.px(ox + 3, 26, c("kawara", 1))
        cv.px(ox + 4, 27, c("kawara", 1))
        cv.px(ox + 5, 28, c("kawara", 0))
        cv.px(ox + 15, 41, c("kawara", 1))
        cv.px(ox + 16, 42, c("kawara", 0))
    else:
        cv.px(ox + 15, 25, c("kawara", 1))
        cv.px(ox + 14, 26, c("kawara", 1))
        cv.px(ox + 3, 35, c("kawara", 2))
        cv.px(ox + 4, 36, c("kawara", 1))

    # 5) Recessed Central Dark-Slate Rune Channel & 4 Luminous Cyan Glyphs
    cv.box(ox + 6, 16, ox + 12, 48, c("navy", 0))
    cv.vspan(ox + 6, 16, 48, c("kawara", 0))
    cv.vspan(ox + 12, 16, 48, c("blue", 1))
    cv.hspan(ox + 6, ox + 12, 16, c("kawara", 0))
    cv.hspan(ox + 6, ox + 12, 48, c("teal", 2))

    rune_map = {
        "W": c("white", 6),
        "G": c("glass", 6),
        "T": c("teal", 5),
        "t": c("teal", 3),
        "B": c("blue", 4),
        "b": c("blue", 2),
    }
    for gy, glyph in zip((18, 26, 34, 41), rune_glyphs):
        cv.stamp(ox + 7, gy, glyph, rune_map)
        cv.vspan(ox + 5, gy + 1, gy + 4, c("glass", 4))
        cv.vspan(ox + 13, gy + 1, gy + 4, c("teal", 4))

    # 6) Square 3/4 Top Capital Slab & Overhanging Cornice (y=2..15)
    cv.poly(
        [(ox, 8), (ox + 3, 2), (ox + 21, 2), (ox + 18, 8)],
        c("stone", 5),
    )
    cv.hspan(ox + 3, ox + 21, 2, c("kawara", 0))
    cv.line(ox + 3, 2, ox, 8, c("kawara", 0))
    cv.line(ox + 4, 3, ox + 1, 8, c("stone", 6))
    cv.hspan(ox + 4, ox + 20, 3, c("stone", 6))

    cv.poly(
        [(ox + 4, 7), (ox + 6, 4), (ox + 17, 4), (ox + 15, 7)],
        c("kawara", 3),
    )
    cv.hspan(ox + 6, ox + 16, 4, c("kawara", 1))
    cv.hspan(ox + 8, ox + 13, 5, c("teal", 4))
    cv.hspan(ox + 7, ox + 12, 6, c("glass", 5))
    cv.px(ox + 10, 5, c("white", 6))
    cv.px(ox + 9, 6, c("white", 6))

    cv.hspan(ox + 1, ox + 18, 8, c("stone", 6))
    cv.hspan(ox + 1, ox + 18, 9, c("stone", 4))
    cv.px(ox, 9, c("kawara", 0))

    cv.box(ox + 1, 10, ox + 18, 12, c("kawara", 4))
    cv.hspan(ox + 1, ox + 18, 12, c("kawara", 1))
    cv.vspan(ox, 8, 12, c("kawara", 0))
    cv.vspan(ox + 1, 9, 11, c("stone", 5))
    cv.box(ox + 2, 13, ox + 17, 14, c("kawara", 2))
    for dx in (3, 7, 11, 15):
        cv.box(ox + dx, 13, ox + dx + 1, 14, c("stone", 4))
        cv.px(ox + dx, 15, c("kawara", 0))
    cv.hspan(ox + 2, ox + 16, 15, c("kawara", 0))

    cv.poly(
        [(ox + 19, 8), (ox + 21, 2), (ox + 21, 9), (ox + 19, 13)],
        c("kawara", 2),
    )
    cv.line(ox + 18, 8, ox + 21, 2, c("kawara", 3))
    cv.vspan(ox + 21, 2, 10, c("kawara", 0))
    cv.vspan(ox + 20, 10, 13, c("kawara", 0))
    cv.vspan(ox + 19, 9, 13, c("kawara", 1))


def build_rune_pillar_pair(pal: FablePalette) -> PixelCanvas:
    cv = PixelCanvas(64, 64, pal)

    left_runes = [
        ["..W..", ".GWG.", "WTbTW", ".GTG.", "b.T.b", "..B.."],
        ["bWTWb", ".G.G.", ".WWW.", "BT.TB", ".GWG.", "..t.."],
        ["..W..", ".WGW.", "B.W.B", ".GTG.", "T.W.T", ".bBb."],
        [".GWG.", "B.W.B", ".WWW.", "..T..", "bGTGb", "..B.."],
    ]

    right_runes = [
        [".W.W.", "GWTWG", "..W..", ".GTG.", "BWTWB", "..b.."],
        ["WGGGW", ".BWB.", "..W..", ".GWG.", "TBBBT", "..b.."],
        ["W.W.W", "GWWWG", ".BTB.", ".GWG.", "b.T.b", "..B.."],
        [".WWW.", "G.T.G", ".GWG.", "..T..", ".BWB.", "b...b"],
    ]

    _draw_single_rune_obelisk(cv, ox=4, pal=pal, rune_glyphs=left_runes, crack_side="left")
    _draw_single_rune_obelisk(cv, ox=37, pal=pal, rune_glyphs=right_runes, crack_side="right")

    return cv


# =============================================================================
# 6. SPRITE 5 — hg-dng-boss-chest-mythic.png (3x2 = 48x32px)
#    Ornate Mythic Boss Drop Treasure Chest (kuro/navy dark-iron body, sculpted
#    golden dragon/wing trim yellow/orange, glowing teal rune lock, resting
#    beside an engraved glowing skill-rune stone tablet).
# =============================================================================


def build_boss_chest_mythic(pal: FablePalette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    c = pal.c

    # --- A. Solid Grounded Undercarriage & Drop Shadow (zero peepholes!) ---
    cv.poly([(2, 26), (46, 26), (47, 29), (43, 30), (5, 30), (1, 29)], c("kuro", 0))
    cv.box(4, 24, 32, 28, c("kuro", 0))

    # --- B. Ornate Mythic Boss Drop Treasure Chest (x=1..33, y=3..28) ---
    chest_rows = [
        # y=3..13: 3/4 Vaulted Dark-Iron/Navy Lid + Sweeping Golden Dragon-Wing Reliefs
        "......kkkkkkkkkkkkkkkkkkkkkk......",  # y=3  back lid contour
        "....kkYYYYnnnnnnnnYYYYnnnnYYkk....",  # y=4  3/4 top lid back gold band
        "...kYYooKKNNNNNNNNYYooNNNNYYook...",  # y=5  sunlit 3/4 top abyssal lid
        "..kYooKKKKnnnnnBBBYYoonnnnYYoook..",  # y=6  3/4 top plane metallic sheen
        ".yZYokKKKnnTTTnnnnYYoonTTnYYooYZy.",  # y=7  flared dragon wing tips + top rune!
        "yZZYokKKKnnnnnnnnnYYoonnnnYYooYZZy",  # y=8  upper golden dragon wing pinions
        "yZYYooYYYYooooYYYYZZZZYYYYooYYYYZy",  # y=9  sweeping wing arch into lid crest
        ".yooZZZZYYYYZZZZYYYYYYYYZZZZYYooy.",  # y=10 gleaming sunlit gold lid rim!
        "..kkooooYYYYooooYYYYYYYYooooookk..",  # y=11 warm gold bevel + wing notch
        ".yZZYYkkkkkkkkkYZZZZZZZZYkkkYYZZy.",  # y=12 lower dragon wing pinion + lock top
        ".yYYoooooooooooYoBTTTTBoYoooooYYy.",  # y=13 golden dragon-crest lock bezel
        # y=14..24: Dark-Iron Coffer Body + Glowing Teal Rune Lock + Wing Side Straps
        "..kYooKKKnnnnnnYTGWWWWGTYnnnnYook.",  # y=14 faceted glowing teal rune lock!
        "..kYooKKnnBTnnYotTWWWWGtoYnnBYook.",  # y=15 brilliant teal/cyan lock core!
        "..kYooKKnBTGBnYoBTTTTTTBoYnBTYook.",  # y=16 deep emerald-teal lower facet!
        "..kYooKKnnBBnnnYYottttoYYnnnBYook.",  # y=17 golden shield bevel under gem
        "..kYooKKKnnnnnnnYYooooYYnnnnnYook.",  # y=18 dragon-fang escutcheon point
        "..kYooKKKnnnnnnnnnYYYYnnnnnnnYook.",  # y=19 abyssal navy/dark-iron front panel
        "..kYooKKKnnTTnnnnnnooonnnnTTnYook.",  # y=20 lower teal rune trim inlays
        "..kYooKKKKnnnnnnnnnnnnnnnnnnnYook.",  # y=21 dark-iron lower coffer belly
        "..kZZZZYYYYYYYYYYYYYYYYYYYYYYZZok.",  # y=22 heavy gilded base molding
        "..koooooooooooooooooooooooooooook.",  # y=23 warm bronze-gold base bevel
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk.",  # y=24 dark-iron under-frame
        # y=25..27: 4 Clawed Golden Dragon-Paw Feet over solid kuro[0] undercarriage!
        "..kZZYookkkZZYookkkkkkYYZookkZZYk.",  # y=25 clawed golden dragon feet top
        "..kYYoookkkYYoookkkkkkYYoookkYYok.",  # y=26 clawed golden toes
        "..koooookkkoooookkkkkkoooookkoook.",  # y=27 bronze claw tips
    ]
    chest_map = {
        "k": c("kuro", 0),
        "K": c("kuro", 3),
        "n": c("navy", 1),
        "N": c("navy", 3),
        "B": c("blue", 3),
        "t": c("teal", 2),
        "T": c("teal", 4),
        "G": c("teal", 5),
        "W": c("white", 6),
        "Z": c("yellow", 5),
        "Y": c("yellow", 4),
        "y": c("yellow", 2),
        "o": c("orange", 2),
    }
    cv.stamp(1, 3, chest_rows, chest_map)

    # Enhance 3/4 left-front corner bevel ridge so 3/4 perspective reads crisply
    for ly in range(5, 9):
        cv.px(8, ly, c("kuro", 4))
    for ly in range(14, 22):
        cv.px(6, ly, c("kuro", 4))
    # Jewel-crisp 2px specular highlight on the teal rune lock (keeps teal rich!)
    cv.px(19, 14, c("white", 6))
    cv.px(20, 14, c("glass", 6))
    cv.px(21, 14, c("teal", 5))
    cv.px(22, 14, c("teal", 4))
    cv.px(19, 15, c("glass", 6))
    cv.px(20, 15, c("teal", 5))
    cv.px(21, 15, c("teal", 4))
    cv.px(22, 15, c("teal", 3))

    # --- C. Engraved Glowing Skill-Rune Stone Tablet (x=34..46, y=9..28) ---
    tablet_rows = [
        "...kkkkkkkk..",  # y=9   notched archaic top contour
        "..kSSSSSSssK.",  # y=10  sunlit 3/4 top thickness plane!
        ".kSSpppppppsK",  # y=11  beveled front-top stone brow
        ".kSpnnnnnnpsK",  # y=12  recessed dark-slate rune face top
        ".kSpnBTTBnpsK",  # y=13  skill-rune upper halo
        ".kSpnTWWTnpsK",  # y=14  glowing skill-rune crown
        "kSSpnBWWWBpsK",  # y=15  stepped stone shoulder + rune crossbar
        "kSpnnGTWTGnps",  # y=16  radiant arcane skill glyph center
        "kSpnnBWWWBnps",  # y=17  nexus diamond core
        "kSpnnTWGWTnps",  # y=18  twin rune tails
        "kSpnnBTnTBnps",  # y=19  lower rune prongs
        "kSpnnnBWBnnps",  # y=20  bottom rune focus spark
        "kSpnnnnnnnnps",  # y=21
        "kSpnbtbtbtnps",  # y=22  etched arcane sub-script!
        "kSpnnnnnnnnps",  # y=23
        "kSpppppppppps",  # y=24  carved lower stone frame
        "kSSSSSSSSSSss",  # y=25  stepped stone tablet plinth ledge
        "kppppppppppdd",  # y=26  plinth front face
        "kdddddddddddd",  # y=27  plinth shadow base
        ".kkkkkkkkkkkk",  # y=28  grounded contour
    ]
    tablet_map = {
        "k": c("kuro", 0),
        "K": c("kawara", 1),
        "S": c("stone", 5),
        "s": c("kawara", 4),
        "p": c("kawara", 3),
        "d": c("kawara", 1),
        "n": c("navy", 0),
        "b": c("blue", 2),
        "B": c("blue", 4),
        "t": c("teal", 3),
        "T": c("teal", 5),
        "G": c("glass", 6),
        "W": c("white", 6),
    }
    cv.stamp(34, 9, tablet_rows, tablet_map)
    cv.px(36, 10, c("stone", 6))
    cv.px(37, 10, c("stone", 6))
    cv.px(35, 15, c("stone", 6))

    # --- D. Spilled Mythic Gold Coins & Mana Gem Between Chest & Tablet ---
    for cx, cy, ccol in [
        (30, 27, c("orange", 2)), (31, 27, c("yellow", 5)), (32, 27, c("yellow", 4)),
        (30, 28, c("yellow", 1)), (31, 28, c("orange", 3)), (32, 28, c("orange", 2)),
        (33, 28, c("yellow", 5)), (34, 28, c("yellow", 4)),
        (33, 29, c("orange", 2)), (34, 29, c("orange", 1)),
        (28, 28, c("glass", 6)), (29, 28, c("teal", 4)), (28, 29, c("blue", 3)),
    ]:
        cv.px(cx, cy, ccol)

    return cv


# =============================================================================
# 7. SPRITE 6 — hg-dng-return-waystone.png (3x3 = 48x48px)
#    3/4 circular carved stone teleport pad (stone/pavement) with floating
#    split rune stele & luminous cyan/white return magic circle (teal/blue/white).
# =============================================================================


def build_return_waystone(pal: FablePalette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    c = pal.c

    cx, cy = 23.5, 35.0
    rx, ry = 21.0, 9.0

    # --- A. 3/4 Circular Carved Stone Teleport Pad (x=2..45, y=25..47) ---
    for y in range(28, 48):
        for x in range(1, 47):
            dx = (x - cx) / (rx + 1.0)
            dy = (y - (cy + 3.2)) / (ry + 1.2)
            if dx * dx + dy * dy <= 1.0:
                cv.px(x, y, c("pavement", 0))

    # Vertical Cylindrical Carved Stone Curb Wall
    for y in range(34, 46):
        for x in range(2, 46):
            dx = (x - cx) / rx
            dy_bot = (y - (cy + 2.6)) / ry
            if dx * dx + dy_bot * dy_bot <= 1.0:
                angle = math.atan2(y - cy, x - cx)
                joint = any(
                    abs(angle - a) < 0.06
                    for a in (0.35, 0.95, 1.57, 2.19, 2.79)
                )
                if dy_bot > 0.90 or abs(dx) > 0.95:
                    cv.px(x, y, c("stone", 0))
                elif joint:
                    cv.px(x, y, c("pavement", 0))
                elif x < cx - 5:
                    cv.px(x, y, c("pavement", 3))
                elif x < cx + 5:
                    cv.px(x, y, c("pavement", 2))
                else:
                    cv.px(x, y, c("pavement", 1))

    # 3/4 Top Circular Carved Stone Surface + Radial Masonry Joints
    for y in range(25, 45):
        for x in range(2, 46):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            r = math.sqrt(r2)
            angle = math.atan2(dy, dx)

            if r > 0.93:
                cv.px(x, y, c("stone", 0) if y >= cy else c("pavement", 1))
                continue

            if r > 0.78:
                spoke = any(
                    abs(((angle - k * math.pi / 4 + math.pi) % (2 * math.pi)) - math.pi) < 0.07
                    for k in range(8)
                )
                if spoke:
                    cv.px(x, y, c("pavement", 2))
                elif dx + dy < -0.35:
                    cv.px(x, y, c("stone", 6))
                elif dx + dy < 0.35:
                    cv.px(x, y, c("stone", 5))
                else:
                    cv.px(x, y, c("pavement", 4))
                continue

            if r > 0.72:
                cv.px(x, y, c("pavement", 1) if dy < 0 else c("pavement", 3))
            else:
                spoke = any(
                    abs(((angle - k * math.pi / 3 + math.pi) % (2 * math.pi)) - math.pi) < 0.06
                    for k in range(6)
                )
                if spoke and r > 0.28:
                    cv.px(x, y, c("pavement", 1))
                elif dx + dy < -0.2:
                    cv.px(x, y, c("pavement", 2))
                else:
                    cv.px(x, y, c("pavement", 1))

    # --- B. Luminous Cyan/White Return Magic Circle Etched on 3/4 Pad ---
    for y in range(27, 44):
        for x in range(6, 42):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.sqrt(dx * dx + dy * dy)
            if r > 0.73:
                continue
            if 0.58 <= r <= 0.69:
                ang_deg = (math.degrees(math.atan2(dy, dx)) + 360) % 360
                if int(ang_deg) % 45 < 10:
                    cv.px(x, y, c("white", 6))
                elif 0.61 <= r <= 0.66:
                    cv.px(x, y, c("glass", 6))
                else:
                    cv.px(x, y, c("teal", 4))
            elif 0.30 <= r <= 0.41:
                cv.px(x, y, c("white", 6) if 0.33 <= r <= 0.38 else c("teal", 5))
            elif r < 0.24:
                cv.px(x, y, c("white", 6) if r < 0.13 else c("glass", 6))

    hex_pts: List[Tuple[int, int]] = []
    for k in range(6):
        ang = math.radians(30 + k * 60)
        hx = round(cx + math.cos(ang) * (rx * 0.62))
        hy = round(cy + math.sin(ang) * (ry * 0.62))
        hex_pts.append((hx, hy))
    for i in (0, 2, 4):
        p1, p2 = hex_pts[i], hex_pts[(i + 2) % 6]
        cv.line(p1[0], p1[1], p2[0], p2[1], c("blue", 4))
    for i in (1, 3, 5):
        p1, p2 = hex_pts[i], hex_pts[(i + 2) % 6]
        cv.line(p1[0], p1[1], p2[0], p2[1], c("teal", 4))
    for hx, hy in hex_pts:
        cv.px(hx, hy, c("white", 6))

    # Cardinal Carved Stone Anchor Bosses on Pad Rim
    anchor_w = [
        ".sSSs.",
        "sSWGSs",
        "spTTps",
        ".ssss.",
    ]
    anchor_map = {
        "s": c("stone", 0),
        "S": c("stone", 5),
        "p": c("pavement", 3),
        "W": c("white", 6),
        "G": c("glass", 6),
        "T": c("teal", 4),
    }
    cv.stamp(2, 33, anchor_w, anchor_map)
    cv.stamp(40, 33, anchor_w, anchor_map)
    cv.stamp(21, 41, anchor_w, anchor_map)

    # --- C. Levitating 3/4 Split Rune Stele & Suspended Diamond Portal Core ---
    # Clear 4px levitation gap between monolith bottoms (y=25) and pad center (y=30..35)
    # crossed only by a delicate luminous cyan/white levitation tether!
    for by in range(26, 33):
        cv.px(23, by, c("white", 6) if by % 2 == 0 else c("glass", 6))
        cv.px(24, by, c("teal", 5))

    # Distinctly SPLIT twin monolith shards (4px clear rift gap at top & bottom!)
    # with a faceted cyan/white Return Core suspended in the middle!
    stele_rows = [
        "........ss......ss........",  # y=2   distinct twin cleaved monolith tips!
        "......ssSSs....sSSss......",  # y=3   sunlit 3/4 top stone bevels
        ".....sSSppGs..sGSppSs.....",  # y=4   4px open rift gap between shards!
        "....sSSppTGs..sGTpdpSs....",  # y=5
        "...sSSpnWTGs..sGTWndpSs...",  # y=6   carved cyan runes on both halves
        "...sSpnGTWGsBBsGTWndpSs...",  # y=7   arcane lightning arcs bridge rift
        "..sSSpnBTWGTTTTGTBndppSs..",  # y=8   top apex of suspended Return Core
        "..sSpnpnGbsGWWGsbGnddpSs..",  # y=9   dark stone inner edge vs bright core!
        "..sSpnWTGsbWWWWbsGTWndSs..",  # y=10  faceted cyan/white diamond core
        "..sSpnGTGsGWWWWGsGTGddSs..",  # y=11
        "..sSpnBTGTWWWWWWWTBTddSs..",  # y=12  equatorial arcane surge!
        "..sSpnpnGsGWWWWGsGnddpSs..",  # y=13
        "..sSpnWTGsbWWWWbsGTWndSs..",  # y=14
        "..sSpnGTWbsGWWGsbnTGddSs..",  # y=15
        "..sSpnBTWGTTTTTTGBnddpSs..",  # y=16  bottom apex of suspended Return Core
        "...sSSpnpGs.BB.sGpndpSs...",  # y=17  clear split rift resumes below core!
        "...sSpnWTGs....sGTWndps...",  # y=18
        "...sSpnGTGs....sGTGndps...",  # y=19
        "....sSpBTGs....sGTBndps...",  # y=20
        "....sSppTGs.GG.sGTpddps...",  # y=21
        ".....sSpdGs.TT.sGddps.....",  # y=22  tapered floating monolith bases
        "......ssds......sdss......",  # y=23
        ".......ss........ss.......",  # y=24  levitating stone bottom tips!
    ]
    stele_map = {
        "s": c("stone", 0),
        "S": c("stone", 6),
        "p": c("pavement", 4),
        "d": c("pavement", 2),
        "n": c("navy", 0),
        "b": c("blue", 3),
        "B": c("blue", 4),
        "T": c("teal", 4),
        "G": c("glass", 6),
        "W": c("white", 6),
    }
    cv.stamp(11, 2, stele_rows, stele_map)

    # Add 3/4 right-side depth shadow + weathered masonry cracks on monoliths
    for ry in range(8, 17):
        cv.px(33, ry, c("pavement", 1))
        cv.px(19, ry, c("pavement", 2))
    cv.hspan(14, 16, 13, c("pavement", 2))
    cv.hspan(30, 32, 14, c("pavement", 1))

    # --- D. Delicate Unboxed Rising Mana Motes ---
    for mx, my, mcol in [
        (8, 15, c("white", 6)), (8, 16, c("glass", 5)), (8, 17, c("teal", 3)),
        (10, 23, c("glass", 6)), (10, 24, c("blue", 4)),
        (39, 12, c("white", 6)), (39, 13, c("glass", 5)), (39, 14, c("teal", 3)),
        (37, 21, c("glass", 6)), (37, 22, c("teal", 4)),
        (23, 1, c("glass", 6)), (24, 1, c("teal", 4)),
    ]:
        cv.px(mx, my, mcol)

    return cv


# =============================================================================
# 8. BATCH ORCHESTRATOR (ONLY THE 6 ASSIGNED G16 SPRITES)
# =============================================================================


SPRITE_BUILDERS = [
    ("hg-dng-mana-vein-blue.png", (48, 48), build_mana_vein_blue),
    ("hg-dng-mana-vein-crimson.png", (48, 48), build_mana_vein_crimson),
    ("hg-dng-mining-ore-cart.png", (48, 32), build_mining_ore_cart),
    ("hg-dng-rune-pillar-pair.png", (64, 64), build_rune_pillar_pair),
    ("hg-dng-boss-chest-mythic.png", (48, 32), build_boss_chest_mythic),
    ("hg-dng-return-waystone.png", (48, 48), build_return_waystone),
]


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness/object-gen-v2/palettes/hunter-gate.json"
    default_out = repo_root / "tiledata/hunter-gate/ogv2-w12/_stage_g16"

    parser = argparse.ArgumentParser(
        description="Generate G16 Hunter-Gate Raid Dungeon A Gold Standard sprites (6 PNGs)."
    )
    parser.add_argument("--palette", type=Path, default=default_palette)
    parser.add_argument("--out-dir", type=Path, default=default_out)
    args = parser.parse_args()

    pal = FablePalette(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for filename, expected_wh, builder in SPRITE_BUILDERS:
        cv = builder(pal)
        if (cv.w, cv.h) != expected_wh:
            raise AssertionError(
                f"Dimension mismatch for {filename}: {(cv.w, cv.h)} != {expected_wh}"
            )
        out_path = args.out_dir / filename
        cv.verify_and_save(out_path)
        print(f"[G16] Wrote {out_path} ({cv.w}x{cv.h})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
