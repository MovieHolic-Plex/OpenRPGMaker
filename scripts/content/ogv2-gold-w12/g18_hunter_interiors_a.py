#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker G18 — Hunter-Gate Awakening & Guild Interiors A
Produces ONLY these 5 strict 3/4 top-down pixel-art sprites locked to hunter-gate.json:
  1. hg-in-mana-orb-chamber.png   (64x64, 4x4) — Hunter Awakening Rank-Measurement Platform
  2. hg-in-reception-counter.png  (80x48, 5x3) — Hunter Association Curved Registration Desk
  3. hg-in-raid-holo-table.png    (64x48, 4x3) — Tactical Raid Briefing 3D Gate Wireframe Table
  4. hg-in-artifact-glass-case.png(64x48, 4x3) — Bulletproof S-Rank Artifact Museum Vitrine
  5. hg-in-healing-pod.png        (48x48, 3x3) — High-Tech Angled Mana-Regeneration Capsule Bed

Anchored to references/mc-c-campus-aid-counter.png & references/mc-c-campus-scoreboard.png:
  - Strict 3/4 top-down perspective (28-45% visible top plane + detailed front risers)
  - Material-colored soft contours (zero #000000 pure-black rectangular boxes)
  - Binary alpha (0 or 255) & exact RGB lock to harness/object-gen-v2/palettes/hunter-gate.json
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from PIL import Image


RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_fable_ramps(palette_path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, colors in raw["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in colors]
    return ramps


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to palette ramp tuples."""

    def __init__(self, width: int, height: int, ramps: dict[str, list[RGBA]]) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pget(self, x: int, y: int) -> RGBA:
        if self.in_bounds(x, y):
            return self.buf[y][x]
        return TRANSPARENT

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y][x][3] == 0:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_dashed(
        self, x0: int, x1: int, y: int, col: RGBA, period: int = 2, duty: int = 1, phase: int = 0
    ) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            if ((x + phase) % period) < duty:
                self.buf[y][x] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, step_skip: int = 1) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        n = 0
        cx, cy = x0, y0
        while True:
            if step_skip <= 1 or (n % step_skip == 0):
                self.pset(cx, cy, col)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy
            n += 1

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(ya, yb + 1):
            self.hline(x0, x1, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_col: RGBA,
        left_col: RGBA,
        right_col: RGBA,
        bot_col: RGBA,
        fill_col: RGBA | None = None,
    ) -> None:
        if fill_col is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill_col)
        self.hline(x0, x1, y0, top_col)
        self.hline(x0, x1, y1, bot_col)
        self.vline(x0, y0 + 1, y1 - 1, left_col)
        self.vline(x1, y0 + 1, y1 - 1, right_col)

    def poly_fill(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            if abs(dy) > 1.0:
                continue
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.pset(x, y, col)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        thickness: float = 1.0,
        dash_mod: int = 1,
        y_min: int | None = None,
        y_max: int | None = None,
    ) -> None:
        steps = max(48, int((rx + ry) * 8))
        for i in range(steps):
            if dash_mod > 1 and (i % dash_mod) >= (dash_mod // 2 + 1):
                continue
            ang = 2.0 * math.pi * i / steps
            px = int(round(cx + rx * math.cos(ang)))
            py = int(round(cy + ry * math.sin(ang)))
            if y_min is not None and py < y_min:
                continue
            if y_max is not None and py > y_max:
                continue
            self.pset(px, py, col)
            if thickness > 1.2:
                self.pset(px, py + 1, col)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat: list[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def save(self, out_path: Path, also_x4: bool = False) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img = self.to_image()
        img.save(out_path)
        if also_x4:
            x4_path = out_path.with_name(f"{out_path.stem}-x4.png")
            img.resize((self.w * 4, self.h * 4), Image.Resampling.NEAREST).save(x4_path)


# =============================================================================
# 1. hg-in-mana-orb-chamber.png (64x64, 4x4)
#    Iconic Hunter Awakening Rank-Measurement Platform:
#    Stepped octagonal metallic-marble dais (coolwhite/steel/navy), central
#    pedestal cradling a large luminous concentric crystal sphere (blue/teal/
#    glass/white) connected by golden conduits (yellow) & side readout console.
# =============================================================================
def build_mana_orb_chamber(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(64, 64, ramps)
    c = cv.c

    # --- 1A. Grounded octagonal bottom-right contact shadow (y=46..62) ---
    cx_d, cy_d = 28.5, 42.0
    shadow_pts = [
        (19, 34), (40, 34), (54, 41), (56, 51),
        (43, 61), (17, 61), (5, 52), (5, 42),
    ]
    cv.poly_fill([(x + 2, y + 1) for (x, y) in shadow_pts], c("pavement", 0))
    cv.poly_fill([(x + 1, y + 1) for (x, y) in shadow_pts], c("ink", 0))
    # Shadow under right readout console & front steps
    cv.rect(45, 52, 61, 56, c("ink", 0))
    cv.hline(47, 60, 57, c("pavement", 0))
    cv.rect(18, 60, 41, 62, c("ink", 0))
    cv.hline(20, 40, 62, c("pavement", 0))

    # --- 1B. Stepped Lower Octagonal Metallic-Marble Dais (x=3..54, y=30..59) ---
    # Octagon top vertices (3/4 foreshortened: width 50px, depth 22px)
    top_oct = [
        (17, 30),  # NW-N
        (40, 30),  # NE-N
        (53, 37),  # ENE
        (53, 45),  # ESE
        (40, 52),  # SE-S
        (17, 52),  # SW-S
        (4, 45),   # WSW
        (4, 37),   # WNW
    ]
    riser_h = 7

    # Left angled riser facet: (4,45)->(17,52) extruded down by riser_h (lit cool steel/navy)
    left_riser = [(4, 45), (17, 52), (17, 52 + riser_h), (4, 45 + riser_h)]
    cv.poly_fill(left_riser, c("steel", 2))
    # Shade left riser with material contour + metallic panel ribs
    cv.vline(4, 38, 45 + riser_h, c("steel", 0))
    cv.line(4, 45 + riser_h, 17, 52 + riser_h, c("navy", 0))
    cv.line(5, 46, 16, 52, c("coolwhite", 3))
    cv.line(5, 48, 16, 54, c("navy", 2))
    cv.line(5, 49, 16, 55, c("teal", 3))  # glowing mana strip on left facet
    cv.line(5, 50, 16, 56, c("navy", 1))
    for rx in (8, 12):
        ry_top = 45 + (rx - 4) * 7 // 13
        cv.vline(rx, ry_top + 1, ry_top + riser_h - 1, c("steel", 3))

    # Center front riser facet: (17,52)->(40,52) extruded down by riser_h
    cv.rect(17, 52, 40, 52 + riser_h, c("navy", 1))
    cv.hline(17, 40, 53, c("steel", 3))
    cv.hline(17, 40, 54, c("navy", 2))
    cv.hline(17, 40, 55, c("teal", 4))
    cv.hline(17, 40, 56, c("navy", 0))
    cv.hline(17, 40, 58, c("steel", 1))
    cv.hline(17, 40, 59, c("navy", 0))

    # Right angled riser facet: (40,52)->(53,45) extruded down by riser_h (deep shaded navy/steel)
    right_riser = [(40, 52), (53, 45), (53, 45 + riser_h), (40, 52 + riser_h)]
    cv.poly_fill(right_riser, c("navy", 0))
    cv.poly_fill([(40, 53), (52, 46), (52, 50), (40, 57)], c("navy", 1))
    cv.line(41, 54, 52, 48, c("teal", 2))
    cv.vline(53, 38, 45 + riser_h, c("ink", 0))
    cv.line(40, 52 + riser_h, 53, 45 + riser_h, c("ink", 0))

    # Fill Lower Octagon Top Surface in Coolwhite / White Marble
    cv.poly_fill(top_oct, c("coolwhite", 4))
    # Subtle top-left sunlit gradient + marble veining across the octagon top
    for y in range(31, 52):
        for x in range(5, 53):
            if cv.pget(x, y) != c("coolwhite", 4):
                continue
            # Directional top-left light
            bias = (28 - x) + (40 - y) * 2
            if bias > 16:
                cv.pset(x, y, c("white", 6))
            elif bias > 5:
                cv.pset(x, y, c("coolwhite", 5))
            elif bias < -18:
                cv.pset(x, y, c("coolwhite", 3))
            # Delicate diagonal Carrara marble veins (clustered 2px steps, low contrast)
            vein = (x + y * 2) % 19
            if vein in (0, 1) and (x + y) % 3 != 0:
                cv.pset(x, y, c("coolwhite", 3) if bias > 0 else c("coolwhite", 2))

    # Radial marble slab joints from center to octagon vertices
    for vx, vy in top_oct:
        cv.line(28, 41, vx, vy, c("coolwhite", 2), step_skip=2)

    # Outer octagonal rim bevel + material-colored contour (no pure black)
    cv.line(17, 30, 40, 30, c("coolwhite", 1))
    cv.line(17, 31, 40, 31, c("white", 6))
    cv.line(4, 37, 17, 30, c("coolwhite", 1))
    cv.line(5, 37, 17, 31, c("white", 6))
    cv.line(40, 30, 53, 37, c("steel", 1))
    cv.vline(4, 37, 45, c("steel", 1))
    cv.vline(5, 38, 44, c("white", 6))
    cv.vline(53, 37, 45, c("navy", 0))
    # Crisp sunlit front-top marble bevel lip!
    cv.line(4, 45, 17, 52, c("white", 6))
    cv.hline(17, 40, 51, c("white", 6))
    cv.hline(17, 40, 52, c("coolwhite", 2))
    cv.line(40, 52, 53, 45, c("coolwhite", 3))

    # Inlaid Navy & Brass Mana-Circuit Ring on the Lower Dais Top
    cv.ellipse_ring(28.5, 41.0, 19.0, 7.5, c("navy", 2), thickness=1.0)
    cv.ellipse_ring(28.5, 41.0, 18.0, 7.0, c("teal", 4), dash_mod=3)
    cv.ellipse_ring(28.5, 41.0, 16.5, 6.2, c("yellow", 3), dash_mod=4)
    # 4 compass rune nodes on the marble ring
    for nx, ny in ((9, 41), (48, 41), (20, 34), (37, 34), (19, 48), (38, 48)):
        cv.rect(nx - 1, ny, nx + 1, ny + 1, c("navy", 1))
        cv.pset(nx, ny, c("teal", 5))
        cv.pset(nx - 1, ny, c("yellow", 4))

    # --- 1C. Front Center Approach Steps (x=20..37, y=50..61) ---
    # Step 1 (upper tread meeting dais edge)
    cv.box(21, 50, 36, 53, c("yellow", 4), c("steel", 2), c("navy", 0), c("navy", 1), c("coolwhite", 5))
    cv.hline(22, 35, 51, c("white", 6))
    cv.hline(22, 35, 53, c("navy", 2))
    cv.hline(23, 34, 54, c("teal", 4))
    # Step 2 (middle tread)
    cv.box(20, 54, 37, 57, c("yellow", 4), c("steel", 2), c("navy", 0), c("navy", 1), c("coolwhite", 4))
    cv.hline(21, 36, 55, c("white", 5))
    cv.hline(21, 36, 57, c("navy", 2))
    cv.hline(22, 35, 58, c("teal", 4))
    # Step 3 (bottom threshold)
    cv.box(19, 58, 38, 60, c("coolwhite", 5), c("steel", 1), c("ink", 0), c("ink", 0), c("steel", 3))
    cv.hline(21, 36, 59, c("navy", 2))
    # Side brass handrails / cheek blocks flanking the steps
    for sx in (19, 38):
        cv.vline(sx, 50, 59, c("steel", 1) if sx == 38 else c("steel", 4))
        cv.pset(sx, 50, c("yellow", 4))
        cv.pset(sx, 54, c("yellow", 3))

    # --- 1D. Left Auxiliary Resonance Pylon (x=6..12, y=28..44) ---
    # Balances the composition and projects a mana reference beam to the central pedestal
    cv.rect(7, 42, 12, 44, c("ink", 0))  # contact shadow on marble
    cv.box(6, 33, 11, 43, c("steel", 5), c("steel", 4), c("navy", 0), c("navy", 0), c("navy", 2))
    cv.vline(7, 34, 42, c("steel", 4))
    cv.vline(8, 35, 41, c("teal", 4))
    cv.vline(9, 35, 41, c("teal", 5))
    # Golden coil cap on left pylon (with crisp material-colored outer top contour)
    cv.box(6, 29, 11, 33, c("yellow", 2), c("yellow", 3), c("yellow", 1), c("yellow", 1), c("yellow", 3))
    cv.hline(7, 10, 30, c("yellow", 5))
    cv.pset(8, 28, c("teal", 5))
    cv.pset(9, 28, c("teal", 4))
    # Golden floor conduit connecting left pylon to central pedestal
    cv.hline(12, 17, 40, c("yellow", 4))
    cv.hline(12, 17, 41, c("yellow", 2))
    cv.pset(14, 40, c("teal", 5))

    # --- 1E. Central Raised Pedestal Plinth & Golden Claw Cradle (x=17..40, y=25..46) ---
    # Contact shadow of central pedestal on marble dais
    cv.ellipse_fill(29.5, 42.5, 12.5, 5.2, c("coolwhite", 2))
    cv.ellipse_fill(29.0, 42.0, 11.5, 4.6, c("navy", 0))
    # Glowing mana under-ring beneath pedestal
    cv.ellipse_ring(28.5, 41.5, 11.2, 4.4, c("teal", 4))
    cv.ellipse_ring(28.5, 41.5, 10.2, 3.8, c("teal", 5), dash_mod=2)

    # Pedestal metallic cylinder/octagon body (y=33..42)
    for py in range(34, 42):
        hw = 10 if py >= 37 else 9
        for px in range(28 - hw, 29 + hw + 1):
            rel = px - 28.5
            if rel < -hw + 1.5:
                col = c("steel", 1)
            elif rel < -3.5:
                col = c("steel", 4)
            elif rel < 1.5:
                col = c("navy", 2)
            elif rel < 6.0:
                col = c("navy", 1)
            else:
                col = c("navy", 0)
            cv.pset(px, py, col)
    # Brass collar bands & glowing core slot on pedestal front
    cv.ellipse_ring(28.5, 34.5, 9.0, 3.3, c("yellow", 3))
    cv.hline(22, 35, 37, c("yellow", 4))
    cv.hline(22, 35, 38, c("yellow", 1))
    # Glowing rank-energy window on front of pedestal
    cv.box(25, 38, 32, 41, c("yellow", 3), c("yellow", 2), c("yellow", 1), c("navy", 0), c("teal", 4))
    cv.hline(26, 31, 39, c("teal", 5))
    cv.pset(28, 39, c("white", 6))
    cv.pset(29, 39, c("white", 6))

    # Recessed luminescent mana basin on top of pedestal (cradles bottom of sphere)
    cv.ellipse_fill(28.5, 33.5, 8.2, 3.0, c("navy", 0))
    cv.ellipse_fill(28.5, 33.5, 6.8, 2.3, c("teal", 3))
    cv.ellipse_fill(28.5, 33.5, 4.8, 1.5, c("teal", 5))

    # Rear-left & rear-right golden cradle prongs (drawn BEFORE the sphere so sphere sits in front!)
    for sign, col_hi, col_lo in ((-1, c("yellow", 4), c("yellow", 2)), (1, c("yellow", 3), c("yellow", 1))):
        bx = int(28.5 + sign * 8)
        cv.line(bx, 33, bx + sign * 3, 25, col_hi)
        cv.line(bx + sign, 33, bx + sign * 4, 26, col_lo)
        cv.pset(bx + sign * 3, 24, c("yellow", 5))

    # --- 1F. Large Luminous Concentric Mana Crystal Sphere (cx=28.5, cy=20.0, r=13.0) ---
    cx_s, cy_s, rad = 28.5, 20.0, 13.0
    # Light focus slightly upper-left at (25.0, 16.5) for concentric 3D glow + internal mana core at (28.0, 19.5)
    for y in range(6, 35):
        for x in range(14, 43):
            dx = x - cx_s
            dy = y - cy_s
            dist = math.hypot(dx, dy)
            if dist > rad:
                continue

            # Outer 1.1px sphere silhouette (soft material-colored glass/blue/navy rim)
            if dist >= rad - 1.05:
                if dx + dy < -4.0:
                    cv.pset(x, y, c("blue", 3))
                elif dx + dy < 4.0:
                    cv.pset(x, y, c("blue", 1))
                elif dy > 7.5:
                    # Bottom bounce-light from glowing teal pedestal basin!
                    cv.pset(x, y, c("teal", 2))
                else:
                    cv.pset(x, y, c("navy", 0))
                continue

            # Concentric internal crystal layers + swirling mana rings
            core_d = math.hypot(x - 27.8, y - 19.2)
            angle = math.atan2(dy, dx)
            swirl = math.sin(angle * 3.0 + core_d * 0.65)

            if core_d < 2.4:
                col = c("white", 6)
            elif core_d < 4.3:
                col = c("yellow", 5) if (x + y) % 4 == 0 else c("glass", 6)
            elif core_d < 6.4:
                col = c("teal", 5) if swirl > -0.2 else c("glass", 5)
            elif core_d < 8.6:
                col = c("teal", 4) if swirl > 0.15 else c("blue", 4)
            elif core_d < 10.6:
                if dy > 5.5 and abs(dx) < 6.5:
                    # Teal upward refraction from pedestal basin
                    col = c("teal", 3)
                else:
                    col = c("blue", 3) if swirl > 0.0 else c("blue", 2)
            else:
                if dy > 7.0 and abs(dx) < 7.5:
                    col = c("teal", 4)
                elif dx + dy < -2.0:
                    col = c("blue", 3)
                else:
                    col = c("blue", 1)
            cv.pset(x, y, col)

    # Smooth curved concentric crystal refraction arcs (no boxy grid inside the sphere!)
    for deg in range(25, 160, 12):
        rad_a = math.radians(deg)
        rx_a = int(round(28.5 + 8.6 * math.cos(rad_a)))
        ry_a = int(round(20.0 + 7.8 * math.sin(rad_a)))
        cv.pset(rx_a, ry_a, c("teal", 5))
    for deg in range(205, 330, 14):
        rad_a = math.radians(deg)
        rx_a = int(round(28.5 + 6.8 * math.cos(rad_a)))
        ry_a = int(round(20.0 + 6.4 * math.sin(rad_a)))
        cv.pset(rx_a, ry_a, c("glass", 6))

    # Curved upper-left bulletproof crystal specular highlight + secondary glint
    for hx, hy in (
        (21, 13), (22, 12), (23, 11), (24, 11), (20, 14), (20, 15),
        (21, 12), (22, 11), (21, 14),
    ):
        cv.pset(hx, hy, c("white", 6))
    for gx, gy in ((25, 10), (19, 16), (22, 13), (23, 12), (34, 28), (35, 27)):
        cv.pset(gx, gy, c("glass", 6))

    # Front-left & front-right golden mana-claw prongs cradling the lower hemisphere (y=27..35)
    # Left front claw
    cv.line(20, 35, 17, 29, c("yellow", 4))
    cv.line(21, 35, 18, 29, c("yellow", 5))
    cv.line(21, 36, 18, 30, c("yellow", 2))
    cv.pset(17, 28, c("white", 6))
    cv.pset(18, 28, c("teal", 5))
    # Right front claw
    cv.line(37, 35, 40, 29, c("yellow", 3))
    cv.line(36, 35, 39, 29, c("yellow", 4))
    cv.line(37, 36, 40, 30, c("yellow", 1))
    cv.pset(40, 28, c("yellow", 5))
    cv.pset(39, 28, c("teal", 4))

    # Floating awakening mana sparkles around the upper sphere (crisp 1-2px cross/motes)
    for mx, my, mc in (
        (13, 14, c("teal", 5)),
        (15, 9, c("blue", 5)),
        (23, 5, c("teal", 5)),
        (35, 6, c("yellow", 5)),
        (42, 12, c("teal", 4)),
        (44, 19, c("blue", 5)),
        (12, 23, c("glass", 6)),
    ):
        cv.pset(mx, my, mc)
    # 3px star glint at upper-left of sphere
    cv.pset(16, 9, c("white", 6))
    cv.pset(15, 8, c("glass", 5))
    cv.pset(16, 10, c("glass", 5))

    # --- 1G. Twin Golden Conduits Connecting Pedestal -> Side Readout Console (x=36..48, y=39..48) ---
    # Upper conduit pipe (yellow brass + specular core + coupler rings)
    cv.hline(37, 45, 40, c("yellow", 5))
    cv.hline(37, 45, 41, c("yellow", 3))
    cv.hline(37, 45, 42, c("yellow", 1))
    # Lower heavy conduit curving along dais step into console base
    cv.hline(36, 46, 44, c("yellow", 4))
    cv.hline(36, 46, 45, c("yellow", 2))
    cv.hline(37, 46, 46, c("steel", 0))
    # Glowing mana coupler rings along the conduits
    for cx_ring in (40, 43):
        cv.vline(cx_ring, 40, 42, c("teal", 5))
        cv.vline(cx_ring + 1, 44, 45, c("teal", 4))

    # --- 1H. Side Readout Console Podium (x=45..60, y=22..55) ---
    # Console pedestal column & heavy armored base (y=38..55)
    cv.box(46, 49, 60, 55, c("steel", 4), c("steel", 3), c("ink", 0), c("ink", 0), c("navy", 1))
    cv.hline(47, 59, 50, c("coolwhite", 4))
    cv.hline(48, 58, 53, c("yellow", 3))
    # Fluted column trunk (y=38..49)
    cv.box(48, 38, 58, 49, c("steel", 3), c("steel", 4), c("navy", 0), c("navy", 0), c("navy", 2))
    cv.vline(50, 39, 48, c("steel", 4))
    cv.vline(52, 39, 48, c("teal", 4))
    cv.vline(53, 39, 48, c("navy", 0))
    cv.vline(55, 39, 48, c("steel", 2))

    # Slanted 3/4 Control Keyboard Deck (x=44..60, y=34..39)
    cv.box(44, 34, 60, 39, c("white", 6), c("coolwhite", 4), c("navy", 0), c("navy", 0), c("coolwhite", 3))
    cv.hline(45, 59, 35, c("coolwhite", 5))
    # Tiny rank-lock buttons & mini trackpad on deck
    cv.pset(46, 36, c("green", 4))
    cv.pset(48, 36, c("yellow", 4))
    cv.pset(50, 36, c("red", 4))
    cv.rect(52, 36, 57, 37, c("navy", 1))
    cv.hline_dashed(52, 57, 36, c("teal", 5), period=2, duty=1)

    # Upper 3/4 Readout Monitor Head (x=45..60, y=21..34)
    # 3/4 top hood of the console monitor (3px deep top plane + crisp outer contour!)
    cv.poly_fill([(47, 21), (59, 21), (60, 23), (45, 23)], c("coolwhite", 5))
    cv.hline(47, 59, 21, c("coolwhite", 1))
    cv.line(47, 21, 45, 23, c("coolwhite", 1))
    cv.line(59, 21, 60, 23, c("steel", 1))
    cv.hline(46, 59, 23, c("white", 6))
    # Monitor outer bezel in coolwhite + brass accent
    cv.box(45, 23, 60, 34, c("white", 6), c("coolwhite", 2), c("navy", 0), c("steel", 1), c("coolwhite", 3))
    cv.pset(45, 23, c("coolwhite", 1))
    cv.box(46, 24, 59, 33, c("yellow", 3), c("yellow", 3), c("yellow", 1), c("yellow", 1), c("ink", 0))
    # Screen content: S-Rank Mana Surge Bar Graph + Live Waveform!
    cv.rect(47, 25, 58, 32, c("navy", 0))
    # Ascending rank bars (E -> D -> C -> B -> A -> S!)
    bars = [
        (48, 31, 31, c("blue", 3)),
        (50, 30, 31, c("blue", 4)),
        (52, 29, 31, c("teal", 4)),
        (54, 27, 31, c("teal", 5)),
        (56, 26, 31, c("yellow", 5)),
        (57, 25, 31, c("red", 4)),
    ]
    for bx, by0, by1, bcol in bars:
        cv.vline(bx, by0, by1, bcol)
    cv.pset(57, 25, c("white", 6))  # S-rank peak flash!
    # Top status header line on monitor
    cv.hline(48, 54, 26, c("glass", 5))
    cv.pset(48, 28, c("yellow", 4))
    cv.pset(49, 28, c("white", 6))

    return cv


# =============================================================================
# 2. hg-in-reception-counter.png (80x48, 5x3)
#    Sleek curved white-marble & navy-steel Hunter Association registration
#    desk (white/coolwhite/navy/yellow brass trim, dual monitors, hunter
#    license scanner pad, crystal desk lamp & ergonomic chairs behind).
# =============================================================================
def build_reception_counter(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(80, 48, ramps)
    c = cv.c

    # Helper: bow-front curve offset dy(x) in [0..3] so center bows forward gracefully!
    def bow_dy(x: int) -> int:
        dist = abs(x - 39.5)
        if dist < 16:
            return 3
        if dist < 26:
            return 2
        if dist < 33:
            return 1
        return 0

    # --- 2A. Two Ergonomic High-Back Guild Staff Chairs Behind the Desk (y=3..20) ---
    def draw_ergonomic_chair(cx: int) -> None:
        # Outer contoured steel spine & headrest frame
        # Headrest (y=3..7)
        cv.box(cx - 3, 3, cx + 3, 7, c("steel", 4), c("steel", 4), c("navy", 0), c("navy", 0), c("navy", 2))
        cv.hline(cx - 2, cx + 2, 4, c("navy", 3))
        cv.pset(cx, 5, c("yellow", 4))  # tiny gold guild pin on headrest cushion
        # Neck spine connector
        cv.rect(cx - 2, 7, cx + 2, 8, c("steel", 2))
        cv.pset(cx, 7, c("steel", 5))
        # Sculpted lumbar backrest (y=8..18)
        cv.poly_fill(
            [(cx - 5, 9), (cx + 5, 9), (cx + 6, 17), (cx - 6, 17)],
            c("navy", 2),
        )
        # Left sunlit steel trim & right shaded trim
        cv.line(cx - 5, 9, cx - 6, 17, c("steel", 4))
        cv.line(cx + 5, 9, cx + 6, 17, c("navy", 0))
        cv.hline(cx - 4, cx + 4, 8, c("steel", 5))
        # Quilted ergonomic cushion ribs inside backrest
        cv.rect(cx - 3, 10, cx + 3, 15, c("navy", 3))
        cv.hline(cx - 3, cx + 3, 12, c("navy", 1))
        cv.hline(cx - 3, cx + 3, 14, c("navy", 1))
        cv.vline(cx - 3, 10, 15, c("navy", 4))
        # Curved armrests peeking at y=15..18
        cv.rect(cx - 7, 15, cx - 6, 18, c("steel", 3))
        cv.pset(cx - 7, 15, c("steel", 5))
        cv.rect(cx + 6, 15, cx + 7, 18, c("steel", 1))

    draw_ergonomic_chair(23)
    draw_ergonomic_chair(56)

    # --- 2B. Curved Bottom-Right Contact Shadow (x=4..77, y=40..46) ---
    for x in range(5, 78):
        dy = bow_dy(min(74, max(5, x - 2)))
        cv.vline(x, 41 + dy, 43 + dy, c("ink", 0))
        cv.pset(x, 44 + dy, c("pavement", 0))
    # Right side drop shadow
    cv.rect(75, 22, 77, 42, c("ink", 0))
    cv.vline(78, 24, 41, c("pavement", 0))

    # --- 2C. Sleek Curved Counter Architectural Body (x=3..75, y=15..44) ---
    # Rear inner staff work-deck (x=6..73, y=15..22) slightly recessed behind raised transaction lip
    for x in range(6, 74):
        rear_y = 15 + (0 if 14 <= x <= 65 else 1)
        front_inner_y = 21 + bow_dy(x)
        cv.vline(x, rear_y, front_inner_y, c("coolwhite", 3))
        cv.pset(x, rear_y, c("coolwhite", 1))
        cv.pset(x, rear_y + 1, c("coolwhite", 4))

    # Keyboard & mouse mats on the recessed staff work-deck behind monitors!
    cv.rect(16, 19, 28, 21, c("navy", 1))
    cv.hline_dashed(17, 25, 20, c("coolwhite", 4), period=2, duty=1)
    cv.pset(27, 20, c("steel", 4))  # mouse
    cv.rect(51, 19, 60, 21, c("navy", 1))
    cv.hline_dashed(52, 58, 20, c("coolwhite", 4), period=2, duty=1)

    # Raised Curved White-Marble Transaction Countertop (x=3..75, y=20..27 + bow_dy)
    for x in range(4, 76):
        dy = bow_dy(x)
        y_top = 19 + dy
        y_lip = 24 + dy
        # Subtle inner step shadow where raised marble ledge meets lower work-deck
        cv.pset(x, y_top - 1, c("coolwhite", 2))
        cv.pset(x, y_top, c("white", 6))  # crisp rear-top highlight of raised ledge
        for y in range(y_top + 1, y_lip):
            # Directional marble shading: bright white[6] left-center, coolwhite[4..5] right
            if x < 34:
                col = c("white", 6) if (x + y) % 7 != 0 else c("coolwhite", 4)
            elif x < 58:
                col = c("white", 5) if (x + y * 2) % 9 != 0 else c("coolwhite", 4)
            else:
                col = c("coolwhite", 5) if (x + y) % 6 != 0 else c("coolwhite", 3)
            # Delicate Carrara marble diagonal veins
            if (x - y * 2) % 17 in (0, 1) and (x + y) % 2 == 0:
                col = c("coolwhite", 3)
            cv.pset(x, y, col)

        # Front overhang bevel of the marble slab + inlaid brass trim!
        cv.pset(x, y_lip, c("white", 6) if x < 62 else c("coolwhite", 5))
        cv.pset(x, y_lip + 1, c("coolwhite", 3) if x < 60 else c("coolwhite", 2))
        cv.pset(x, y_lip + 2, c("yellow", 4) if x < 55 else c("yellow", 3))

    # Side curved marble cheek wings (x=3..5 left lit with crisp outer contour, x=74..76 right shaded)
    cv.vline(3, 18, 40, c("coolwhite", 1))
    cv.vline(4, 16, 41, c("white", 6))
    cv.pset(4, 16, c("coolwhite", 1))
    cv.pset(5, 15, c("coolwhite", 1))
    cv.vline(5, 16, 21, c("coolwhite", 5))
    cv.vline(75, 18, 41, c("navy", 0))
    cv.pset(74, 16, c("steel", 1))
    cv.vline(74, 17, 22, c("coolwhite", 2))

    # --- 2D. Curved Front Facade: Fluted Marble Wings + Deep Navy Steel + Brass Crest ---
    for x in range(4, 75):
        dy = bow_dy(x)
        y_f0 = 27 + dy  # right under the brass countertop trim
        y_f1 = 41 + dy  # bottom above toe-kick plinth

        # Left & Right Curved Fluted Marble Corner Pilasters (x=4..14 and x=65..74)
        if x <= 14:
            flute = (
                c("white", 5)
                if x in (5, 6, 9, 10, 13)
                else (c("coolwhite", 3) if x in (7, 11, 14) else c("coolwhite", 4))
            )
            cv.vline(x, y_f0, y_f1 - 1, flute)
            cv.pset(x, y_f0, c("coolwhite", 2))  # under-lip shadow
            cv.pset(x, y_f1 - 1, c("yellow", 4))  # lower brass trim
            cv.pset(x, y_f1, c("steel", 1))       # recessed plinth
            continue

        if x >= 65:
            flute = (
                c("coolwhite", 3)
                if x in (66, 69, 72)
                else (c("coolwhite", 1) if x in (68, 71, 74) else c("coolwhite", 2))
            )
            cv.vline(x, y_f0, y_f1 - 1, flute)
            cv.pset(x, y_f0, c("coolwhite", 0))
            cv.pset(x, y_f1 - 1, c("yellow", 2))
            cv.pset(x, y_f1, c("ink", 0))
            continue

        # Center Curved Navy-Steel Facade (x=15..64)
        # Architectural under-counter LED cove glow (teal/glass)!
        cv.pset(x, y_f0, c("navy", 0))
        cv.pset(x, y_f0 + 1, c("teal", 5) if (x % 4 != 0) else c("glass", 6))
        cv.pset(x, y_f0 + 2, c("navy", 3) if x < 42 else c("navy", 2))

        # Main navy steel body
        base_navy = c("navy", 2) if x < 38 else (c("navy", 1) if x < 54 else c("navy", 0))
        cv.vline(x, y_f0 + 3, y_f1 - 2, base_navy)

        # Vertical brass divider pilasters framing the central emblem panel (x=15, x=30, x=49, x=64)
        if x in (15, 30, 49, 64):
            bcol = c("yellow", 4) if x <= 30 else c("yellow", 3)
            cv.vline(x, y_f0 + 2, y_f1 - 1, bcol)

        # Recessed decorative horizontal trim on side navy bays (x=17..28 and x=51..62)
        if 17 <= x <= 28:
            cv.pset(x, y_f0 + 5, c("navy", 3))
            cv.pset(x, y_f0 + 6, c("teal", 3))
            cv.pset(x, y_f0 + 7, c("navy", 0))
            cv.pset(x, y_f0 + 10, c("navy", 3))
        elif 51 <= x <= 62:
            cv.pset(x, y_f0 + 5, c("navy", 2))
            cv.pset(x, y_f0 + 6, c("teal", 2))
            cv.pset(x, y_f0 + 7, c("navy", 0))
            cv.pset(x, y_f0 + 10, c("navy", 2))

        # Bottom brass kickplate molding & dark toe-kick plinth
        cv.pset(x, y_f1 - 1, c("yellow", 4) if x < 45 else c("yellow", 2))
        cv.pset(x, y_f1, c("navy", 0))
        cv.pset(x, y_f1 + 1, c("ink", 0))

    # --- 2E. Central Hunter Association Golden Winged-Sword Crest (x=31..48, y=32..42) ---
    cv.box(31, 32, 48, 42, c("navy", 3), c("navy", 3), c("ink", 0), c("ink", 0), c("navy", 0))
    # Central vertical golden sword / star spire
    cv.vline(39, 33, 41, c("yellow", 5))
    cv.vline(40, 33, 41, c("yellow", 3))
    cv.pset(39, 33, c("white", 6))
    cv.hline(37, 42, 36, c("yellow", 4))  # crossguard
    # Sweeping golden wings left & right
    for dx, wy0, wy1 in ((2, 35, 38), (3, 35, 39), (4, 34, 38), (5, 34, 37), (6, 33, 36)):
        cv.vline(39 - dx, wy0, wy1, c("yellow", 5) if dx % 2 == 0 else c("yellow", 4))
        cv.vline(40 + dx, wy0, wy1, c("yellow", 4) if dx % 2 == 0 else c("yellow", 2))
    # Glowing mana gem at the heart of the Association crest
    cv.pset(39, 36, c("teal", 5))
    cv.pset(40, 36, c("teal", 4))

    # --- 2F. Countertop Props (Dual Monitors, License Scanner Pad, Brochure Stand, Crystal Lamp) ---
    # 1) Dual Sleek Guild Monitors at Left Workstation (x=9..32, y=8..23)
    # Left monitor (angled inward at x=9..19, y=9..19, crisp steel[2] outer contour + inner white[6] bevel)
    cv.rect(12, 20, 17, 21, c("coolwhite", 2))  # stand shadow on marble
    cv.rect(13, 18, 15, 20, c("steel", 2))      # monitor neck
    cv.hline(11, 17, 20, c("steel", 4))         # V-base
    cv.box(9, 9, 19, 18, c("steel", 2), c("steel", 2), c("steel", 1), c("steel", 0), c("steel", 3))
    cv.hline(10, 18, 10, c("white", 6))
    cv.vline(10, 10, 16, c("coolwhite", 4))
    cv.hline(11, 17, 13, c("teal", 4))          # futuristic glowing rear status bar on monitor back
    cv.pset(14, 13, c("white", 6))
    cv.vline(19, 10, 17, c("blue", 4))          # sliver of glowing screen visible on inner angled edge!

    # Right monitor of dual pair (angled so Gate-assignment UI screen partially faces viewer! x=21..32, y=8..18)
    cv.rect(24, 19, 29, 20, c("coolwhite", 2))
    cv.rect(25, 17, 27, 19, c("steel", 2))
    cv.hline(23, 29, 19, c("steel", 4))
    cv.box(21, 8, 32, 17, c("steel", 2), c("coolwhite", 2), c("navy", 0), c("steel", 1), c("navy", 0))
    cv.hline(22, 31, 9, c("white", 6))
    # Gate radar UI on screen
    cv.rect(22, 10, 31, 16, c("navy", 1))
    cv.box(23, 11, 27, 15, c("teal", 5), c("teal", 4), c("blue", 3), c("blue", 3), c("blue", 2))
    cv.pset(25, 13, c("red", 4))                # red gate alert blip!
    cv.hline(28, 30, 11, c("yellow", 4))
    cv.hline(28, 30, 13, c("teal", 4))
    cv.hline(28, 30, 15, c("green", 4))

    # 2) Central Hunter License Scanner Pad & Gold S-Rank Card (x=35..48, y=18..26)
    cv.rect(36, 25, 48, 26, c("coolwhite", 3))  # soft shadow on raised marble ledge
    cv.box(35, 19, 46, 25, c("steel", 5), c("steel", 4), c("navy", 0), c("navy", 0), c("navy", 1))
    # Glowing holographic scanner glass bed (left half of pad)
    cv.box(36, 20, 41, 24, c("teal", 5), c("teal", 4), c("blue", 2), c("blue", 2), c("teal", 3))
    cv.hline(37, 40, 21, c("glass", 6))
    cv.pset(38, 22, c("white", 6))
    # Verification LEDs + keypad on right half of scanner
    cv.pset(43, 20, c("green", 5))
    cv.pset(44, 20, c("yellow", 4))
    cv.pset(43, 22, c("coolwhite", 4))
    cv.pset(44, 22, c("coolwhite", 4))
    cv.pset(43, 23, c("coolwhite", 3))
    cv.pset(44, 23, c("coolwhite", 3))
    # Gold S-Rank Hunter License Card slotted / resting right beside scanner (x=47..51, y=20..24)
    cv.box(47, 20, 51, 24, c("yellow", 5), c("yellow", 4), c("yellow", 1), c("yellow", 1), c("yellow", 3))
    cv.pset(48, 21, c("white", 6))
    cv.hline(48, 50, 22, c("blue", 4))          # holographic stripe on license card

    # 3) Acrylic Raid-Permit Holder & Brass Call Bell (x=54..61, y=15..23)
    cv.box(54, 15, 59, 22, c("glass", 6), c("glass", 5), c("glass", 2), c("steel", 2), c("white", 5))
    cv.hline(55, 58, 16, c("blue", 4))          # header band on raid registration forms
    cv.hline(55, 58, 18, c("coolwhite", 3))
    cv.hline(55, 57, 20, c("red", 3))           # S-rank stamp!
    # Tiny brass reception bell at (61..63, 21..23)
    cv.hline(61, 63, 23, c("steel", 1))
    cv.hline(61, 63, 22, c("yellow", 4))
    cv.pset(62, 21, c("white", 6))

    # 4) Luxury Faceted Crystal Desk Lamp at Right Wing (x=65..73, y=9..23)
    # Warm light pool on marble around lamp base
    cv.ellipse_fill(69.0, 22.0, 4.2, 1.8, c("cream", 6))
    # Stepped brass lamp base & stem (y=16..22)
    cv.hline(67, 71, 22, c("yellow", 1))
    cv.hline(67, 71, 21, c("yellow", 4))
    cv.pset(68, 21, c("yellow", 5))
    cv.vline(69, 15, 20, c("yellow", 4))
    cv.vline(70, 15, 20, c("yellow", 2))
    # Faceted crystal lamp shade (x=65..73, y=9..15, seamless brass collar & faceted crystal contour!)
    shade_pts = [(67, 9), (71, 9), (73, 15), (65, 15)]
    cv.poly_fill(shade_pts, c("glass", 5))
    cv.poly_fill([(67, 9), (69, 9), (68, 15), (65, 15)], c("glass", 6))
    cv.poly_fill([(68, 10), (70, 10), (70, 14), (68, 14)], c("cream", 6))  # warm internal bulb glow!
    cv.line(67, 9, 65, 14, c("glass", 3))
    cv.line(71, 9, 73, 14, c("glass", 2))
    cv.pset(69, 11, c("white", 6))
    cv.pset(69, 12, c("white", 6))
    cv.hline(65, 73, 15, c("yellow", 4))        # brass lower shade rim
    cv.pset(65, 15, c("yellow", 2))
    cv.pset(73, 15, c("yellow", 2))
    cv.hline(67, 71, 9, c("glass", 2))
    cv.pset(69, 8, c("yellow", 4))              # brass finial

    return cv


# =============================================================================
# 3. hg-in-raid-holo-table.png (64x48, 4x3)
#    3/4 tactical briefing table (steel/navy) projecting a multi-layered
#    translucent-look cyan & red 3D Gate wireframe hologram (teal/blue/red/
#    white) surrounded by data tablets.
# =============================================================================
def build_raid_holo_table(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps)
    c = cv.c

    # --- 3A. Grounded Elliptical Contact Shadow (y=37..46) ---
    cv.ellipse_fill(32.5, 41.5, 25.5, 4.5, c("pavement", 0))
    cv.ellipse_fill(32.0, 41.0, 23.5, 3.8, c("ink", 0))

    # --- 3B. Heavy Armored Pedestal Reactor & 4 Angled Support Struts (y=32..44) ---
    # Central armored projector hub under the table
    cv.box(22, 34, 41, 43, c("steel", 3), c("steel", 3), c("ink", 0), c("ink", 0), c("navy", 1))
    cv.rect(24, 36, 39, 41, c("navy", 0))
    # Glowing cyan reactor cooling louvers in central base
    for vx in (25, 27, 29, 34, 36, 38):
        cv.vline(vx, 37, 40, c("teal", 4) if vx < 32 else c("teal", 3))
    # Center brass power busbar
    cv.box(31, 36, 32, 41, c("yellow", 5), c("yellow", 4), c("yellow", 2), c("yellow", 1))

    # Left & Right heavy angled steel gusset legs
    # Left leg (sunlit steel)
    cv.poly_fill([(11, 33), (18, 34), (21, 43), (13, 43)], c("steel", 3))
    cv.line(11, 33, 13, 43, c("steel", 1))
    cv.line(12, 34, 14, 42, c("steel", 5))
    cv.hline(13, 21, 43, c("navy", 0))
    cv.pset(15, 41, c("yellow", 4))
    # Right leg (shaded steel/navy)
    cv.poly_fill([(45, 34), (52, 33), (50, 43), (42, 43)], c("steel", 1))
    cv.line(46, 35, 44, 42, c("steel", 2))
    cv.line(52, 33, 50, 43, c("ink", 0))
    cv.hline(42, 50, 43, c("ink", 0))
    cv.pset(48, 41, c("yellow", 2))

    # --- 3C. 3/4 Beveled Tactical Briefing Tabletop (cx=31.5, cy=27.0, rx=27.5, ry=9.5) ---
    cx_t, cy_t, rx_t, ry_t = 31.5, 26.5, 27.5, 9.5
    skirt_h = 4

    # Outer vertical skirt thickness (y from tabletop front arc down +4px)
    for y in range(26, 41):
        for x in range(3, 60):
            # Check if (x, y - k) is inside top ellipse for some k in 1..skirt_h
            in_skirt = False
            for k in range(1, skirt_h + 1):
                dx = (x - cx_t) / rx_t
                dy = (y - k - cy_t) / ry_t
                if dx * dx + dy * dy <= 1.0:
                    in_skirt = True
                    break
            if in_skirt:
                if x < 14:
                    scol = c("steel", 2)
                elif x < 32:
                    scol = c("navy", 2)
                elif x < 48:
                    scol = c("navy", 1)
                else:
                    scol = c("navy", 0)
                cv.pset(x, y, scol)

    # Bottom contour of tabletop skirt
    cv.ellipse_ring(cx_t, cy_t + skirt_h, rx_t, ry_t, c("ink", 0), y_min=30)
    # Tactical LED status indicators along the front skirt
    cv.hline(26, 37, 38, c("navy", 0))
    for lx, lcol in ((27, c("teal", 5)), (29, c("teal", 4)), (32, c("yellow", 5)), (35, c("red", 4)), (36, c("red", 5))):
        cv.pset(lx, 38, lcol)

    # Tabletop Upper Surface (Armored Steel & Navy Bevel Deck)
    for y in range(16, 37):
        for x in range(3, 60):
            dx = (x - cx_t) / rx_t
            dy = (y - cy_t) / ry_t
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            r = math.sqrt(r2)
            # Outer material-colored contour + sunlit bevel
            if r > 0.93:
                if dx + dy < -0.2:
                    col = c("steel", 1)
                elif dy > 0.35:
                    col = c("steel", 6) if dx < 0.2 else c("steel", 4)
                else:
                    col = c("navy", 0)
            elif r > 0.86:
                col = c("steel", 5) if (dx + dy * 1.4 < 0.15) else c("steel", 3)
            elif r > 0.62:
                # Tactical slate deck ring where data tablets sit
                col = c("navy", 2) if (dx + dy < 0.1) else c("navy", 1)
            elif r > 0.55:
                # Brass emitter bezel ring!
                col = c("yellow", 4) if (dx + dy < 0.0) else c("yellow", 2)
            else:
                # Deep recessed holo-projector lens well
                col = c("ink", 0) if r < 0.38 else c("navy", 0)
            cv.pset(x, y, col)

    # Radial panel seam lines on the steel/navy tabletop rim
    for ang_deg in (25, 155, 205, 335):
        ar = math.radians(ang_deg)
        x_in = int(round(cx_t + rx_t * 0.63 * math.cos(ar)))
        y_in = int(round(cy_t + ry_t * 0.63 * math.sin(ar)))
        x_out = int(round(cx_t + rx_t * 0.90 * math.cos(ar)))
        y_out = int(round(cy_t + ry_t * 0.90 * math.sin(ar)))
        cv.line(x_in, y_in, x_out, y_out, c("steel", 2))

    # Glowing concentric lens rings inside the central emitter pit (y=21..31)
    cv.ellipse_ring(cx_t, cy_t, 13.5, 4.6, c("blue", 3), dash_mod=2)
    cv.ellipse_ring(cx_t, cy_t, 9.5, 3.2, c("teal", 4))
    cv.ellipse_fill(cx_t, cy_t, 4.5, 1.6, c("blue", 4))
    cv.ellipse_fill(cx_t, cy_t, 2.2, 0.9, c("white", 6))

    # --- 3D. Six Tactical Data Tablets Around the Perimeter Rim ---
    def draw_tablet(tx: int, ty: int, alert_col: RGBA) -> None:
        cv.box(tx, ty, tx + 5, ty + 3, c("steel", 5), c("steel", 4), c("navy", 0), c("navy", 0), c("blue", 3))
        cv.hline(tx + 1, tx + 3, ty + 1, c("teal", 5))
        cv.pset(tx + 4, ty + 1, alert_col)
        cv.hline(tx + 1, tx + 4, ty + 2, c("blue", 4))

    draw_tablet(11, 19, c("yellow", 5))  # NW tablet
    draw_tablet(46, 19, c("red", 4))     # NE tablet
    draw_tablet(5, 25, c("teal", 5))     # W tablet
    draw_tablet(53, 25, c("yellow", 5))  # E tablet
    draw_tablet(15, 31, c("red", 5))     # SW tablet
    draw_tablet(43, 31, c("teal", 5))    # SE tablet

    # --- 3E. Multi-Layered Translucent-Look Cyan & Red 3D Gate Wireframe Hologram ---
    # Crucial technique for translucent-look hologram with binary alpha (0/255):
    # Open wireframe contours, dashed perspective grid lines, and vertical scan rays
    # so dark well / transparent air shows cleanly between glowing cyan & red lines!

    # Layer 1: Vertical upward projection rays from emitter well (step-skipped = airy light beams)
    for rx_ray, y_top_ray, rcol in (
        (20, 15, c("blue", 3)),
        (24, 9, c("teal", 3)),
        (28, 6, c("red", 3)),
        (35, 6, c("red", 3)),
        (39, 9, c("teal", 3)),
        (43, 15, c("blue", 3)),
    ):
        cv.line(rx_ray, 25, rx_ray, y_top_ray, rcol, step_skip=2)

    # Layer 2: Floating Cyan 3D Topographic Dungeon Grid & Contour Ridges (y=18..27)
    # Perspective horizontal & converging grid wires hovering above emitter pit
    cv.hline_dashed(16, 47, 24, c("teal", 4), period=2, duty=1)
    cv.hline_dashed(18, 45, 22, c("blue", 4), period=2, duty=1, phase=1)
    cv.hline_dashed(21, 42, 20, c("teal", 3), period=3, duty=2)
    # Left & right wireframe canyon / dungeon spire contours in cyan (`teal`/`blue`)
    # Left cyan wireframe peak (peak at (21, 15))
    cv.line(16, 24, 21, 15, c("teal", 5))
    cv.line(21, 15, 25, 23, c("teal", 4))
    cv.hline_dashed(18, 23, 19, c("glass", 6), period=2, duty=1)
    cv.pset(21, 15, c("white", 6))
    # Right cyan wireframe peak (peak at (42, 16))
    cv.line(38, 23, 42, 16, c("teal", 4))
    cv.line(42, 16, 47, 24, c("blue", 5))
    cv.hline_dashed(39, 45, 20, c("teal", 5), period=2, duty=1)
    cv.pset(42, 16, c("white", 6))

    # Floating outer cyan containment & target-lock ring around base of Gate (y=16..26)
    cv.ellipse_ring(31.5, 22.0, 15.5, 4.5, c("teal", 5), dash_mod=2)
    cv.ellipse_ring(31.5, 18.0, 12.0, 3.2, c("blue", 5), dash_mod=3)

    # Layer 3: Central 3D Red-Gate Dimensional Rift Wireframe Sphere/Portal (cx=31.5, cy=11.5, y=2..21)
    # Dark holographic scanline backdrop inside the upper projection cone so cyan & crimson
    # wireframes glow with razor-sharp contrast on BOTH light and dark backgrounds!
    for hy in range(4, 21):
        for hx in range(19, 45):
            dx_h = (hx - 31.5) / 11.2
            dy_h = (hy - 11.5) / 8.2
            d2 = dx_h * dx_h + dy_h * dy_h
            if d2 <= 1.0:
                if d2 <= 0.48:
                    # Deep crimson-void dimensional core backdrop (scanline-interleaved)
                    cv.pset(hx, hy, c("red", 0) if hy % 2 == 0 else c("navy", 0))
                elif (hx + hy) % 2 == 0 or hy % 2 == 0:
                    # Semi-open holo-scanline field (leaves airy perimeter gaps for translucency!)
                    cv.pset(hx, hy, c("blue", 0) if hy % 2 == 0 else c("teal", 0))

    # Outer cyan analyzer containment ring orbiting the Red Gate!
    cv.ellipse_ring(31.5, 11.5, 11.5, 8.5, c("teal", 4), dash_mod=2)
    # Tilted 3D cyan orbital ring
    for i in range(48):
        if i % 4 == 3:
            continue
        ang = 2.0 * math.pi * i / 48.0
        ox = int(round(31.5 + 12.5 * math.cos(ang)))
        oy = int(round(11.5 + 3.8 * math.sin(ang) - 2.2 * math.cos(ang)))
        cv.pset(ox, oy, c("teal", 5) if math.sin(ang) > 0 else c("blue", 4))

    # Crimson 3D Wireframe Gate Sphere + Dimensional Singularity Core!
    # Outer crimson wireframe meridian & latitude rings (luminous against dark rift scanlines!)
    cv.ellipse_ring(31.5, 11.5, 8.2, 7.5, c("red", 4))
    cv.ellipse_ring(31.5, 11.5, 4.5, 7.5, c("red", 3), dash_mod=2)  # vertical meridian wire
    cv.ellipse_ring(31.5, 11.5, 8.2, 3.0, c("red", 5), dash_mod=2)  # horizontal equator wire
    # Inner hot S-Rank Red-Gate rift core (compact radiant diamond/vortex at (31.5, 11.5))
    cv.ellipse_ring(31.5, 11.5, 4.2, 3.8, c("orange", 4))
    for dy_c in range(-2, 3):
        for dx_c in range(-2, 3):
            dist_c = abs(dx_c) + abs(dy_c)
            if dist_c == 0:
                cv.pset(31 + dx_c, 11 + dy_c, c("white", 6))
                cv.pset(32, 11, c("white", 6))
            elif dist_c == 1:
                cv.pset(31 + dx_c, 11 + dy_c, c("yellow", 5))
            elif dist_c == 2:
                cv.pset(31 + dx_c, 11 + dy_c, c("red", 5))

    # Red energy spire vector connecting emitter lens core (31.5, 26) up into Gate vortex (31.5, 14)
    cv.line(31, 25, 31, 15, c("red", 4), step_skip=2)
    cv.line(32, 24, 32, 15, c("orange", 5), step_skip=2)

    # Layer 4: Crisp White/Cyan Target Reticle Brackets & Floating HUD Readouts (y=3..14)
    # Top-left, top-right, bottom-left, bottom-right `[ ]` reticle corners around the Gate
    for bx, by, sx, sy in ((19, 3, 1, 1), (44, 3, -1, 1), (19, 19, 1, -1), (44, 19, -1, -1)):
        cv.pset(bx, by, c("white", 6))
        cv.pset(bx + sx, by, c("teal", 5))
        cv.pset(bx + 2 * sx, by, c("teal", 4))
        cv.pset(bx, by + sy, c("teal", 5))
        cv.pset(bx, by + 2 * sy, c("teal", 4))

    # Left floating holographic telemetry card (x=9..17, y=7..12, dark holo-glass fill!)
    cv.box(9, 7, 17, 12, c("teal", 5), c("teal", 4), c("blue", 3), c("blue", 3), c("navy", 0))
    cv.hline(11, 15, 8, c("white", 6))
    cv.hline(11, 14, 10, c("teal", 5))
    cv.pset(15, 10, c("yellow", 5))
    cv.line(18, 10, 21, 11, c("teal", 4))                # callout leader line

    # Right floating S-Rank danger callout tag (x=46..54, y=6..11, dark crimson-void holo fill!)
    cv.box(46, 6, 54, 11, c("red", 5), c("red", 4), c("red", 2), c("red", 2), c("red", 0))
    cv.vline(48, 7, 8, c("white", 6))
    cv.pset(48, 10, c("yellow", 5))                      # crisp `!` warning glyph
    cv.hline(50, 52, 8, c("red", 5))
    cv.hline(50, 53, 9, c("orange", 5))
    cv.line(45, 9, 42, 10, c("red", 4))                  # callout leader line

    return cv


# =============================================================================
# 4. hg-in-artifact-glass-case.png (64x48, 4x3)
#    Bulletproof museum-grade S-Rank Artifact display case (steel/yellow brass
#    base, glass/coolwhite bevel vitrine with specular streaks) housing a
#    floating crimson demon dagger, golden crown-relic & glowing mana tome on
#    velvet cushions.
# =============================================================================
def build_artifact_glass_case(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps)
    c = cv.c

    # --- 4A. Bottom-Right Grounded Contact Shadow (x=6..61, y=42..46) ---
    cv.rect(6, 44, 60, 45, c("ink", 0))
    cv.hline(8, 59, 46, c("pavement", 0))
    cv.rect(58, 15, 60, 44, c("ink", 0))
    cv.vline(61, 18, 43, c("pavement", 0))

    # --- 4B. True 3/4 Top Plane of the Armored Glass & Brass Vitrine (x=4..58, y=3..12) ---
    # 3/4 perspective recessed roof: rear edge x=7..55 at y=3, stepping forward to x=4..58 at y=11!
    top_frame = [(7, 3), (55, 3), (58, 11), (4, 11)]
    cv.poly_fill(top_frame, c("steel", 3))
    # Outer top contour (material-colored steel/navy, never #000000)
    cv.hline(7, 55, 3, c("steel", 1))
    cv.line(7, 3, 4, 11, c("steel", 2))
    cv.line(8, 4, 5, 11, c("coolwhite", 4))
    cv.line(55, 3, 58, 11, c("navy", 0))

    # Brass perimeter inlay on the 3/4 roof frame
    cv.hline(9, 53, 4, c("yellow", 3))
    cv.hline(6, 56, 10, c("yellow", 4))
    cv.hline(4, 58, 11, c("white", 6))   # bright sunlit front-top vitrine cornice bevel
    cv.hline(4, 58, 12, c("yellow", 5))  # gleaming brass upper gallery rail
    cv.hline(4, 58, 13, c("yellow", 2))

    # Recessed bulletproof skylight glass panels on the 3/4 roof (3 bays!)
    for bx0, bx1 in ((9, 21), (25, 37), (41, 53)):
        glass_roof = [(bx0 + 1, 5), (bx1 - 1, 5), (bx1, 9), (bx0, 9)]
        cv.poly_fill(glass_roof, c("glass", 3))
        cv.hline(bx0 + 1, bx1 - 1, 5, c("glass", 1))
        cv.hline(bx0 + 1, bx1 - 1, 9, c("glass", 5))
        # Diagonal roof specular glint
        cv.line(bx0 + 2, 6, bx0 + 5, 9, c("glass", 6))
        # Overhead museum LED spotlight puck shining down into each bay
        mid_x = (bx0 + bx1) // 2
        cv.rect(mid_x - 1, 7, mid_x + 1, 8, c("yellow", 5))
        cv.pset(mid_x, 7, c("white", 6))

    # Brass corner finials on the 4 top corners of the vitrine (flush within cornice!)
    for fx, fy in ((7, 3), (54, 3), (4, 11), (57, 11)):
        cv.rect(fx, fy, fx + 1, fy + 1, c("yellow", 5) if fx < 30 else c("yellow", 4))

    # --- 4C. Vitrine Interior Chamber: 3/4 Velvet Deck & Back Wall (x=5..57, y=14..31) ---
    # Deep museum navy-ink rear wall (y=14..24) + subtle spotlight cones
    cv.rect(5, 14, 57, 24, c("navy", 0))
    for mid_x in (15, 31, 47):
        # Subtle overhead light cone on dark velvet backdrop
        cv.poly_fill([(mid_x - 2, 14), (mid_x + 2, 14), (mid_x + 6, 24), (mid_x - 6, 24)], c("navy", 1))
        cv.hline(mid_x - 2, mid_x + 2, 14, c("glass", 5))
        cv.pset(mid_x, 14, c("white", 6))

    # Visible 3/4 Interior Royal Velvet Floor Deck (y=24..31, rear seam y=24 -> front glass y=31)
    cv.rect(5, 24, 57, 31, c("maple", 1))
    cv.hline(6, 56, 24, c("maple", 0))
    cv.hline(6, 56, 25, c("maple", 2))
    cv.hline(6, 56, 30, c("maple", 3))
    cv.hline(6, 56, 31, c("maple", 0))

    # Three Stepped Royal Velvet Display Cushions on the 3/4 Deck
    def draw_velvet_cushion(cx0: int, cx1: int, cy0: int) -> None:
        # Contact shadow on deck
        cv.hline(cx0, cx1 + 1, cy0 + 4, c("ink", 0))
        # Plump beveled crimson-velvet pillow + golden corner tassels
        cv.box(cx0, cy0, cx1, cy0 + 3, c("red", 4), c("red", 3), c("maple", 1), c("maple", 0), c("red", 2))
        cv.hline(cx0 + 1, cx1 - 1, cy0 + 1, c("red", 3))
        # Gold braided trim & corner tassels
        cv.pset(cx0, cy0 + 2, c("yellow", 4))
        cv.pset(cx1, cy0 + 2, c("yellow", 3))
        cv.hline_dashed(cx0 + 1, cx1 - 1, cy0 + 3, c("yellow", 3), period=2, duty=1)

    draw_velvet_cushion(9, 20, 26)   # Left cushion
    draw_velvet_cushion(25, 37, 25)  # Center raised monarch cushion
    draw_velvet_cushion(42, 53, 26)  # Right cushion

    # --- 4D. Three Iconic S-Rank Relics Inside the Vitrine ---
    # 1) LEFT BAY (x=9..20): Floating Crimson Demon Dagger (hovering above cushion!)
    # Subtle glowing stasis ring on cushion underneath floating dagger
    cv.hline(13, 16, 27, c("teal", 5))
    cv.pset(12, 27, c("blue", 4))
    cv.pset(17, 27, c("blue", 4))
    # Sculpted curved S-Rank Crimson Demon Dagger (pointed tip at (17, 15) -> pommel at (12, 25))
    for px_d, py_d, dcol in (
        # Razor tip & upper curved crimson blade
        (17, 15, c("white", 6)),
        (16, 16, c("orange", 5)), (17, 16, c("red", 4)),
        (15, 17, c("white", 6)),  (16, 17, c("red", 5)),    (17, 17, c("red", 2)),
        (15, 18, c("orange", 5)), (16, 18, c("red", 4)),    (18, 18, c("red", 3)),  # wicked demon fang barb!
        (14, 19, c("yellow", 5)), (15, 19, c("red", 5)),    (16, 19, c("red", 2)),
        (14, 20, c("orange", 5)), (15, 20, c("red", 4)),    (16, 20, c("red", 1)),
        (13, 21, c("red", 5)),    (14, 21, c("red", 3)),    (15, 21, c("red", 1)),
        # Horned golden-obsidian demon crossguard
        (11, 21, c("yellow", 5)), (12, 22, c("yellow", 4)), (13, 22, c("red", 5)),
        (14, 22, c("yellow", 4)), (15, 22, c("yellow", 3)), (16, 23, c("yellow", 3)),
        # Wrapped dark grip + crimson ruby pommel
        (12, 23, c("kuro", 2)),   (13, 23, c("darkwood", 3)),
        (11, 24, c("yellow", 4)), (12, 24, c("red", 5)),
    ):
        cv.pset(px_d, py_d, dcol)
    # Floating crimson mana embers around blade
    cv.pset(12, 17, c("red", 5))
    cv.pset(19, 20, c("orange", 4))

    # 2) CENTER BAY (x=25..37): Golden Crown-Relic on Raised Velvet Cushion (y=17..26)
    # Back inner arch of crown (3/4 perspective!)
    cv.ellipse_ring(31.0, 21.0, 4.5, 1.5, c("yellow", 2), y_max=21)
    # Main golden circlet band (x=26..36, y=21..25)
    cv.box(26, 22, 36, 25, c("yellow", 5), c("yellow", 4), c("yellow", 1), c("yellow", 2), c("yellow", 3))
    cv.hline(27, 35, 23, c("yellow", 4))
    # 5 regal spires rising from the circlet (`x=26, 28, 31, 34, 36`)
    cv.vline(26, 19, 22, c("yellow", 4))
    cv.vline(28, 18, 22, c("yellow", 5))
    cv.vline(31, 16, 22, c("yellow", 5))  # tall center monarch spire
    cv.vline(32, 17, 22, c("yellow", 3))
    cv.vline(34, 18, 22, c("yellow", 4))
    cv.vline(36, 19, 22, c("yellow", 2))
    # Specular tips + inlaid S-Rank mana gems (`teal` center sapphire, `red` flanking rubies)
    cv.pset(31, 16, c("white", 6))
    cv.pset(28, 18, c("white", 6))
    cv.pset(34, 18, c("yellow", 5))
    cv.rect(30, 22, 32, 23, c("teal", 5))
    cv.pset(31, 22, c("white", 6))
    cv.pset(28, 23, c("red", 4))
    cv.pset(34, 23, c("red", 4))

    # 3) RIGHT BAY (x=42..53): Glowing Mana Tome on Brass Lectern & Cushion (y=17..27)
    # Angled brass mini-lectern cradle on cushion
    cv.hline(45, 50, 26, c("yellow", 4))
    cv.pset(47, 25, c("yellow", 3))
    cv.pset(48, 25, c("yellow", 2))
    # Open 3/4 Grimoire covers (`blue[1..3]` + `yellow[4]` gold corners, `x=42..53, y=19..25`)
    cv.box(42, 19, 53, 25, c("blue", 3), c("blue", 2), c("navy", 0), c("darkwood", 1), c("blue", 1))
    cv.pset(42, 19, c("yellow", 4))
    cv.pset(53, 19, c("yellow", 3))
    cv.pset(42, 25, c("yellow", 4))
    cv.pset(53, 25, c("yellow", 3))
    # Left & Right open parchment pages (`cream[5..6]` / `white[6]`) + spine crease at x=47..48
    cv.rect(43, 19, 46, 24, c("cream", 6))
    cv.vline(43, 19, 24, c("white", 6))
    cv.rect(49, 19, 52, 24, c("cream", 5))
    cv.vline(47, 19, 25, c("darkwood", 2))
    cv.vline(48, 19, 25, c("yellow", 3))
    # Glowing arcane runes inscribed on the pages (`teal` & `blue`)
    cv.hline(44, 46, 20, c("teal", 4))
    cv.hline(44, 45, 22, c("blue", 4))
    cv.pset(45, 23, c("teal", 5))
    cv.hline(49, 51, 20, c("blue", 4))
    cv.rect(50, 22, 51, 23, c("teal", 4))
    # Floating luminous rune motes rising from the open Mana Tome!
    cv.pset(45, 17, c("teal", 5))
    cv.pset(48, 16, c("white", 6))
    cv.pset(50, 17, c("teal", 4))
    cv.pset(47, 15, c("glass", 6))

    # --- 4E. Bulletproof Bevel Glass Vitrine Mullions, Specular Streaks & Security Lock ---
    # Left & Right armored steel + beveled glass corner stanchions (y=11..31)
    cv.vline(4, 11, 31, c("steel", 2))
    cv.vline(5, 13, 31, c("glass", 6))
    cv.vline(6, 14, 30, c("glass", 4))
    cv.vline(56, 14, 30, c("glass", 3))
    cv.vline(57, 13, 31, c("steel", 3))
    cv.vline(58, 11, 31, c("navy", 0))

    # Subtle internal bulletproof glass vertical bevel seams separating the 3 bays (x=22 and x=39)
    for gx in (22, 39):
        cv.vline(gx, 14, 30, c("glass", 3))
        cv.vline(gx + 1, 14, 30, c("glass", 5))
        cv.pset(gx + 1, 14, c("white", 6))
        cv.pset(gx + 1, 30, c("glass", 6))

    # Crisp diagonal specular streaks on the front glass (carefully placed clear of the 3 relics!)
    cv.line(7, 15, 10, 18, c("white", 6))
    cv.line(8, 15, 11, 18, c("glass", 5))
    cv.line(19, 26, 21, 28, c("glass", 6))
    cv.line(24, 15, 27, 18, c("white", 6))
    cv.line(36, 26, 38, 28, c("glass", 5))
    cv.line(41, 15, 43, 17, c("white", 6))
    cv.line(53, 26, 55, 28, c("glass", 6))

    # Biometric S-Rank Vault Keypad on right armored stanchion (x=56..59, y=20..26)
    cv.box(56, 20, 59, 26, c("steel", 4), c("steel", 3), c("ink", 0), c("ink", 0), c("navy", 1))
    cv.pset(57, 21, c("teal", 5))
    cv.pset(58, 21, c("teal", 4))
    cv.pset(57, 23, c("green", 4))
    cv.pset(58, 23, c("red", 4))
    cv.hline(57, 58, 25, c("yellow", 4))

    # --- 4F. Heavy Steel & Brass Museum Vault Plinth Base (x=3..58, y=31..44) ---
    # Stepped brass waist molding between glass vitrine & steel vault base
    cv.hline(3, 58, 31, c("yellow", 5))
    cv.hline(3, 58, 32, c("yellow", 3))
    cv.hline(4, 58, 33, c("steel", 5))
    # Vault base body
    cv.box(3, 33, 58, 43, c("steel", 5), c("steel", 3), c("ink", 0), c("ink", 0), c("navy", 1))
    cv.vline(4, 34, 42, c("steel", 4))
    cv.vline(57, 34, 42, c("navy", 0))
    # Vertical steel pilaster ribs aligned with bay dividers
    for px in (22, 23, 39, 40):
        cv.vline(px, 34, 42, c("steel", 2) if px % 2 == 0 else c("navy", 0))

    # Three Polished Brass Museum Plaque Plates + Security Louvers under each bay!
    for px0, px1 in ((9, 19), (26, 36), (43, 53)):
        # Brass plaque
        cv.box(px0, 35, px1, 38, c("yellow", 5), c("yellow", 4), c("yellow", 1), c("yellow", 1), c("yellow", 3))
        cv.hline_dashed(px0 + 2, px1 - 2, 36, c("yellow", 1), period=2, duty=1)
        # Recessed climate-control louver slot below plaque
        cv.rect(px0 + 1, 40, px1 - 1, 41, c("navy", 0))
        cv.hline(px0 + 1, px1 - 1, 40, c("steel", 2))

    # Recessed dark vault plinth foot (y=43..44)
    cv.hline(4, 57, 43, c("steel", 1))
    cv.hline(5, 58, 44, c("ink", 0))

    return cv


# =============================================================================
# 5. hg-in-healing-pod.png (48x48, 3x3)
#    High-tech angled mana-regeneration medical capsule bed (white/coolwhite/
#    teal glowing canopy glass, vital-sign hologram monitor & mana infusion
#    tubes).
# =============================================================================
def build_healing_pod(ramps: dict[str, list[RGBA]]) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps)
    c = cv.c

    # Smooth 3/4 aerodynamic capsule dome arch & tapered medical chassis (zero vertical stair seams!)
    def dome_top_y(x: int) -> int:
        # Smooth dome crown across x=13..37: peaks at y=14 in middle-left, gently curves to y=16 at ends
        norm = (x - 24.5) / 13.0
        return 14 + int(round(1.8 * norm * norm + (0.6 if x > 28 else 0.0)))

    # --- 5A. Grounded 3/4 Capsule Contact Shadow (x=4..45, y=40..46) ---
    cv.poly_fill([(6, 39), (44, 40), (45, 44), (8, 44)], c("ink", 0))
    cv.hline(9, 44, 45, c("pavement", 0))
    cv.rect(42, 25, 44, 43, c("ink", 0))
    cv.vline(45, 27, 42, c("pavement", 0))

    # --- 5B. Rear Mana Infusion Reservoir Cylinders & Articulated Holo-Monitor (y=2..18) ---
    # 1) Twin Glowing Mana Infusion Cylinders mounted behind head cowl (x=5..15, y=3..16)
    for tx in (5, 11):
        # Cylinder cap with crisp steel[2] outer contour so white cap never bleeds into light floors!
        cv.box(tx, 3, tx + 4, 15, c("steel", 2), c("coolwhite", 2), c("navy", 0), c("steel", 1), c("teal", 3))
        cv.hline(tx + 1, tx + 3, 4, c("white", 6))
        cv.hline(tx, tx + 4, 5, c("steel", 3))
        # Luminous mana-regeneration solution + specular tube highlight + rising bubble!
        cv.vline(tx + 1, 6, 13, c("glass", 6))
        cv.vline(tx + 2, 6, 13, c("teal", 5))
        cv.vline(tx + 3, 6, 13, c("teal", 2))
        cv.pset(tx + 2, 8 if tx == 5 else 10, c("white", 6))  # mana bubble
        cv.hline(tx, tx + 4, 14, c("yellow", 3))              # brass manifold valve

    # 2) Floating Vital-Sign Hologram Monitor on Articulated Medical Arm (x=18..37, y=2..16)
    cv.vline(26, 12, 16, c("steel", 4))
    cv.vline(27, 12, 16, c("steel", 1))
    cv.rect(25, 12, 28, 13, c("coolwhite", 4))
    # Translucent-look cyan/navy Vital-Sign Hologram Screen (x=18..37, y=2..12)
    cv.box(18, 2, 37, 12, c("teal", 5), c("teal", 4), c("blue", 3), c("blue", 3), c("navy", 0))
    for hx, hy in ((18, 2), (37, 2), (18, 12), (37, 12)):
        cv.pset(hx, hy, c("white", 6))
    # ECG Heartbeat Waveform (`green[4..5]` + `white[6]` spike) across upper holo-screen!
    ecg_pts = [
        (20, 7), (21, 7), (22, 7), (23, 5), (24, 9), (25, 4),
        (26, 8), (27, 7), (28, 7), (29, 6), (31, 7),
    ]
    for i in range(len(ecg_pts) - 1):
        x0, y0 = ecg_pts[i]
        x1, y1 = ecg_pts[i + 1]
        cv.line(x0, y0, x1, y1, c("green", 5))
    cv.pset(25, 4, c("white", 6))
    # Mana-sync bar & numeric vital pips on right side of holo-screen
    cv.hline(33, 35, 4, c("teal", 5))
    cv.hline(33, 35, 6, c("yellow", 5))
    cv.hline(33, 35, 8, c("green", 4))
    # Lower mana saturation progress bar on holo-screen
    cv.hline(20, 32, 10, c("teal", 3))
    cv.hline(20, 28, 10, c("teal", 5))
    cv.pset(28, 10, c("white", 6))

    # --- 5C. Sleek 3/4 Angled Aerospace-White Capsule Bed Chassis & Bulkhead Cowls ---
    # 1) Sculpted Head Cowl Bulkhead on Left (x=3..13, y=13..40)
    head_pts = [(6, 13), (13, 14), (13, 40), (5, 39), (3, 35), (3, 17)]
    cv.poly_fill(head_pts, c("coolwhite", 4))
    # Sunlit 3/4 top bevel on head cowl (`white[6]` & `white[5]`)
    cv.poly_fill([(6, 14), (13, 15), (13, 21), (4, 21), (4, 17)], c("white", 6))
    cv.poly_fill([(4, 21), (13, 21), (13, 30), (4, 30)], c("white", 5))
    # Continuous soft coolwhite/steel outer contour around head cowl (never #000000, never vanishes on white!)
    cv.line(6, 13, 13, 14, c("coolwhite", 1))
    cv.line(6, 13, 3, 17, c("coolwhite", 1))
    cv.vline(3, 17, 35, c("coolwhite", 0))
    cv.line(3, 35, 5, 39, c("steel", 1))
    cv.hline(5, 13, 39, c("steel", 1))
    cv.hline(6, 13, 40, c("navy", 0))
    # Recessed diagnostic port + LED indicators on head cowl
    cv.box(5, 22, 11, 28, c("coolwhite", 2), c("coolwhite", 2), c("white", 6), c("white", 6), c("navy", 1))
    cv.hline(6, 10, 24, c("teal", 5))
    cv.pset(6, 26, c("green", 5))
    cv.pset(8, 26, c("yellow", 4))
    cv.pset(10, 26, c("teal", 4))

    # 2) Seamless Arched Glowing Canopy Glass Dome & Interior Regeneration Bed (x=13..37, y=14..30)
    y_canopy_bot = 30
    for x in range(13, 38):
        y_top = dome_top_y(x)
        span = max(1.0, float(y_canopy_bot - y_top))
        for y in range(y_top, y_canopy_bot + 1):
            rel_y = (y - y_top) / span
            if y == y_top:
                cv.pset(x, y, c("glass", 2))
                continue
            if y == y_canopy_bot:
                cv.pset(x, y, c("coolwhite", 2))
                continue

            # Interior contoured white headrest pillow (x=15..20) & submerged ergonomic mattress (x=21..35)
            if 15 <= x <= 20 and 0.42 <= rel_y <= 0.82:
                cv.pset(x, y, c("white", 6) if rel_y < 0.62 else c("coolwhite", 4))
            elif 21 <= x <= 35 and 0.60 <= rel_y <= 0.85:
                cv.pset(x, y, c("glass", 6) if rel_y < 0.70 else c("teal", 4))
            else:
                # Smooth horizontal concentric mana-vapor glow (zero noisy checkerboard!)
                if rel_y < 0.24:
                    col = c("glass", 5)
                elif rel_y < 0.50:
                    col = c("teal", 5) if (x < 32) else c("teal", 4)
                elif rel_y < 0.76:
                    col = c("teal", 4) if (x < 30) else c("teal", 3)
                else:
                    col = c("teal", 3) if (x < 28) else c("teal", 2)
                cv.pset(x, y, col)

        # Smooth curved specular highlight ribbon along upper canopy dome!
        cv.pset(x, y_top + 2, c("white", 6))
        if 15 <= x <= 34:
            cv.pset(x, y_top + 3, c("glass", 6))

    # Two sleek curved aerospace-white arch ribs spanning over the canopy glass (`x=21` and `x=30`)
    for rx_rib in (21, 30):
        rt = dome_top_y(rx_rib)
        cv.vline(rx_rib, rt, y_canopy_bot, c("coolwhite", 5))
        cv.vline(rx_rib + 1, rt, y_canopy_bot, c("coolwhite", 2))
        cv.pset(rx_rib, rt, c("coolwhite", 1))
        cv.pset(rx_rib, rt + 1, c("white", 6))

    # Subtle rising mana regeneration sparkles inside canopy
    for bx, by in ((17, 19), (24, 19), (26, 22), (33, 20), (35, 23), (19, 22)):
        cv.pset(bx, by, c("white", 6) if bx % 2 == 1 else c("green", 5))

    # 3) Sculpted Foot Bulkhead Cowl on Right (x=37..44, y=16..41)
    foot_pts = [(37, 16), (42, 18), (44, 24), (43, 40), (37, 40)]
    cv.poly_fill(foot_pts, c("coolwhite", 3))
    cv.poly_fill([(37, 16), (42, 18), (43, 24), (37, 23)], c("coolwhite", 5))
    cv.line(37, 16, 42, 18, c("coolwhite", 1))
    cv.line(42, 18, 44, 24, c("steel", 1))
    cv.vline(43, 24, 40, c("navy", 0))
    cv.hline(37, 43, 40, c("navy", 0))
    # Crisp Emerald Medical Cross Emblem on the Foot Cowl (`green[3]` on `white[6]` badge!)
    cv.box(38, 25, 42, 29, c("coolwhite", 4), c("white", 6), c("coolwhite", 1), c("coolwhite", 1), c("white", 6))
    cv.hline(39, 41, 27, c("green", 3))
    cv.vline(40, 26, 28, c("green", 3))

    # 4) Seamless Lower Medical Bed Chassis Skirt, Control Bay & Shock Plinth (x=13..37, y=31..41)
    cv.hline(13, 37, 31, c("white", 6))        # continuous bright upper chassis lip!
    cv.hline(13, 37, 32, c("coolwhite", 4))
    cv.rect(13, 33, 26, 38, c("coolwhite", 3))
    cv.rect(27, 33, 37, 38, c("coolwhite", 2))
    # Continuous dark shock-absorber plinth at y=39..40
    cv.hline(13, 37, 39, c("steel", 1))
    cv.hline(13, 37, 40, c("navy", 0))

    # Recessed dark navy Mana-Flow Control Bay on front chassis skirt (x=16..34, y=33..38)
    cv.box(16, 33, 34, 38, c("coolwhite", 1), c("coolwhite", 1), c("coolwhite", 4), c("steel", 2), c("navy", 0))
    # Dual glowing mana & vitals bars + golden emergency release latch!
    cv.hline(18, 29, 35, c("teal", 3))
    cv.hline(18, 26, 35, c("teal", 5))
    cv.pset(26, 35, c("white", 6))
    cv.hline(18, 29, 36, c("blue", 3))
    cv.hline(18, 24, 36, c("green", 4))
    cv.box(31, 34, 33, 37, c("yellow", 5), c("yellow", 4), c("yellow", 1), c("yellow", 1), c("yellow", 3))

    # --- 5D. Braided Glowing Mana Infusion Tubes (Snaking from Tanks -> Head Cowl -> Canopy & Chassis) ---
    # Tube 1: Upper luminous cyan infusion tube curving from tank 1/2 manifold into canopy intake (x=7..16, y=15..18)
    tube1 = [(7, 15), (8, 16), (9, 17), (11, 18), (13, 18), (15, 18)]
    for tx, ty in tube1:
        cv.pset(tx, ty, c("teal", 5))
        cv.pset(tx, ty + 1, c("blue", 2))
    cv.pset(11, 18, c("white", 6))
    cv.rect(15, 17, 16, 19, c("yellow", 4))  # brass intake nozzle on canopy rim

    # Tube 2: Lower braided mana circulation tube looping from head diagnostic port into front control bay
    tube2 = [(8, 29), (8, 31), (9, 33), (10, 34), (12, 35), (14, 35), (16, 35)]
    for tx, ty in tube2:
        cv.pset(tx, ty, c("teal", 4))
        cv.pset(tx, ty + 1, c("navy", 0))
    cv.pset(10, 34, c("glass", 6))
    cv.pset(13, 35, c("teal", 5))
    cv.pset(16, 35, c("yellow", 4))  # brass manifold coupler into chassis bay

    return cv


# =============================================================================
# CLI Entry Point — Generates all 5 Gold Standard G18 Hunter Interiors A PNGs
# =============================================================================
BUILDERS = [
    ("hg-in-mana-orb-chamber.png", build_mana_orb_chamber),
    ("hg-in-reception-counter.png", build_reception_counter),
    ("hg-in-raid-holo-table.png", build_raid_holo_table),
    ("hg-in-artifact-glass-case.png", build_artifact_glass_case),
    ("hg-in-healing-pod.png", build_healing_pod),
]


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
    default_out = repo_root / "tiledata" / "hunter-gate" / "ogv2-w12" / "_stage_g18"

    ap = argparse.ArgumentParser(description="Generate G18 Hunter-Gate Interiors A (5 Gold PNGs)")
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to hunter-gate.json")
    ap.add_argument("--out-dir", type=Path, default=default_out, help="Staging output directory")
    ap.add_argument("--also-x4", action="store_true", help="Also emit *-x4.png previews")
    args = ap.parse_args()

    ramps = load_fable_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for filename, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = args.out_dir / filename
        canvas.save(out_path, also_x4=args.also_x4)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
