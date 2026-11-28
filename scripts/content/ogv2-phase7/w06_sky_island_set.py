#!/usr/bin/env python3
"""OGv2 Phase-7 P7-06: Sky-Island Architecture, Cloud-Skiff & Celestial Relics Set.

Pure 1-Pass generation of 6 16px-grid 3/4 top-down RPG pixel-art buildings & props
for `sky_island`, locked 100% to `harness/object-gen-v2/palettes/fable-city.json`
(binary alpha 0/255 only, zero #000000, zero Latin text/numerals):
  1. si-ogv2-bld-wind-windmill.png     (80x128, 5x8) - Marble & azure wind-sail windmill tower (door dx=2)
  2. si-ogv2-bld-celestial-sanctum.png (112x112, 7x7) - Domed marble & azure-gold sanctum (steps/portal dx=3)
  3. si-ogv2-bld-skyship-dock.png      (96x96, 6x6)  - Stone-and-cedar skyship mooring pavilion (arch dx=2..3)
  4. si-ogv2-cloud-skiff-vessel.png    (80x48, 5x3)  - Sleek wooden sky-skiff with wing-fins & cyan core
  5. si-ogv2-sunstone-astrolabe.png    (48x48, 3x3)  - Golden interlocking astrolabe rings over octagram pedestal
  6. si-ogv2-floating-crystal-fountain.png (48x48, 3x3) - Marble octagram fountain with levitating cyan prism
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
CLEAR: Color = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.dot(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.dot(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color, brush: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if brush <= 1:
                self.dot(x, y, col)
            else:
                r = brush // 2
                for oy in range(-r, r + 1):
                    for ox in range(-r, r + 1):
                        if ox * ox + oy * oy <= r * r + 1:
                            self.dot(x + ox, y + oy, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.dot(x, y, col)

    def ring_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        thickness: float,
        col: Color,
        tilt_deg: float = 0.0,
        y_half: str = "all",
    ) -> None:
        rad = math.radians(tilt_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        max_r = max(rx, ry) + thickness + 2
        x0 = int(math.floor(cx - max_r))
        x1 = int(math.ceil(cx + max_r))
        y0 = int(math.floor(cy - max_r))
        y1 = int(math.ceil(cy + max_r))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = x - cx
                dy = y - cy
                ux = dx * ca + dy * sa
                uy = -dx * sa + dy * ca
                if y_half == "back" and uy > 0.3:
                    continue
                if y_half == "front" and uy < -0.3:
                    continue
                d = math.sqrt((ux / rx) ** 2 + (uy / ry) ** 2)
                avg_r = 0.5 * (rx + ry)
                if abs(d - 1.0) * avg_r <= thickness * 0.5:
                    self.dot(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: Color) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.dot(x, y, col)

    def octagram_pts(self, cx: float, cy: float, rx: float, ry: float, rot_offset: float = 0.0) -> list[tuple[float, float]]:
        """16-vertex regular octagram star polygon in 3/4 foreshortened space."""
        pts: list[tuple[float, float]] = []
        # Inner concave radius for two overlapping squares is cos(45)/cos(22.5) * R * ~0.78
        inner_scale = 0.765
        for i in range(16):
            ang = rot_offset + i * (math.pi / 8.0)
            r_mul = 1.0 if (i % 2 == 0) else inner_scale
            pts.append((cx + math.cos(ang) * rx * r_mul, cy + math.sin(ang) * ry * r_mul))
        return pts

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")
        return path


def draw_crate_34(cv: Canvas, x: int, y: int, w: int, h_top: int, h_front: int) -> None:
    """Crisp 3/4 wooden sky-cargo crate with cedar planks & steel corner brackets."""
    # Contact shadow
    cv.hline(x + 1, x + w, y + h_top + h_front, c("pavement", 0))
    # Top plane
    cv.rect(x, y, x + w - 1, y + h_top - 1, c("cedar", 5))
    cv.hline(x, x + w - 1, y, c("cedar", 1))
    cv.vline(x, y, y + h_top - 1, c("cedar", 1))
    cv.vline(x + w - 1, y, y + h_top - 1, c("cedar", 1))
    cv.hline(x + 1, x + w - 2, y + 1, c("cedar", 6))
    for py in range(y + 2, y + h_top - 1, 2):
        cv.hline(x + 1, x + w - 2, py, c("cedar", 4))
    # Front face
    fy0 = y + h_top
    fy1 = fy0 + h_front - 1
    cv.rect(x, fy0, x + w - 1, fy1, c("cedar", 3))
    cv.hline(x, x + w - 1, fy0, c("cedar", 1))
    cv.hline(x, x + w - 1, fy1, c("wood", 0))
    cv.vline(x, fy0, fy1, c("wood", 1))
    cv.vline(x + w - 1, fy0, fy1, c("wood", 0))
    # Inner recessed panel + diagonal brace
    if w >= 8 and h_front >= 6:
        cv.rect(x + 2, fy0 + 2, x + w - 3, fy1 - 2, c("cedar", 2))
        cv.line(x + 2, fy0 + 2, x + w - 3, fy1 - 2, c("cedar", 4))
        cv.vline(x + 1, fy0 + 1, fy1 - 1, c("cedar", 4))
        cv.vline(x + w - 2, fy0 + 1, fy1 - 1, c("wood", 2))
    # Steel corner clasps
    for cx, cy in [(x, y), (x + w - 2, y), (x, fy0), (x + w - 2, fy0), (x, fy1 - 1), (x + w - 2, fy1 - 1)]:
        cv.dot(cx, cy, c("steel", 4))
        cv.dot(cx + 1, cy, c("steel", 2))


# ==============================================================================
# 1. si-ogv2-bld-wind-windmill.png (80x128, 5x8 tiles, door at dx=2 x=32..47)
# ==============================================================================
def build_wind_windmill() -> Path:
    cv = Canvas(80, 128)
    cx = 40.0

    # --- 1) Ground Contact Shadow & Stepped Octagonal Marble Terrace (y=108..126) ---
    cv.ellipse(cx + 2, 120, 29, 6.5, c("pavement", 0))
    cv.rect(30, 123, 51, 126, c("pavement", 0))

    # Plinth vertical wall + 3/4 top terrace ring
    for dy in range(6, -1, -1):
        col = c("coolwhite", 0) if dy == 6 else (c("coolwhite", 1) if dy >= 4 else c("white", 3))
        cv.ellipse(cx, 114 + dy, 27, 6.5, col)
    # Left-side sunlit plinth facet
    for y in range(114, 120):
        for x in range(14, 38):
            if cv.get(x, y) != CLEAR and y < 119:
                cv.dot(x, y, c("white", 4) if x < 28 else c("white", 3))
    # Top terrace plane (3/4 ellipse)
    cv.ellipse(cx, 113, 27, 6.5, c("coolwhite", 0))
    cv.ellipse(cx, 113, 26, 5.8, c("white", 5))
    cv.ellipse(cx - 2, 112.5, 22, 4.5, c("white", 6))
    # Gold inlay ring on terrace floor
    cv.ring_ellipse(cx, 113, 23.5, 5.0, 1.1, c("yellow", 3))

    # Flanking terrace marble bollards & azure flower/crystal urns (left x=15..22, right x=57..64)
    for bx in (17, 61):
        cv.rect(bx - 2, 108, bx + 2, 115, c("coolwhite", 0))
        cv.rect(bx - 1, 109, bx + 1, 114, c("white", 5) if bx < 40 else c("coolwhite", 3))
        cv.hline(bx - 2, bx + 2, 108, c("yellow", 4))
        # Glowing small sky-crystal finial on bollard
        cv.rect(bx - 1, 105, bx + 1, 107, c("glass", 4))
        cv.dot(bx - 1, 105, c("glass", 6))
        cv.dot(bx, 104, c("white", 6))

    # --- 2) Tapered Cylindrical White-Marble Tower Body (y=49..114) ---
    for y in range(49, 115):
        t = (y - 49) / 65.0  # 0 at top cornice, 1 at base
        half_w = 18.5 + t * 3.5  # 37px wide at top -> 44px wide at base
        # Slight 3/4 bottom curve per row
        x_left = int(round(cx - half_w))
        x_right = int(round(cx + half_w - 1))
        for x in range(x_left, x_right + 1):
            nx = (x - cx) / half_w  # -1.0 .. +1.0
            if x == x_left:
                col = c("coolwhite", 0)
            elif x == x_right:
                col = c("concrete", 0)
            elif nx < -0.65:
                col = c("white", 4)
            elif nx < -0.18:
                col = c("white", 6)
            elif nx < 0.25:
                col = c("white", 5)
            elif nx < 0.60:
                col = c("coolwhite", 3)
            elif nx < 0.84:
                col = c("coolwhite", 2)
            else:
                col = c("coolwhite", 1)

            # Subtle staggered ashlar stone courses every 6px
            course = (y - 49) % 6
            brick_shift = 5 if ((y - 49) // 6) % 2 else 0
            if course == 0 and x_left + 1 < x < x_right - 1:
                col = c("coolwhite", 3) if nx < 0.2 else c("coolwhite", 1)
            elif (x + brick_shift) % 10 == 0 and x_left + 2 < x < x_right - 2 and course in (1, 2, 3, 4, 5):
                if ((x + y) % 3) != 0:
                    col = c("white", 3) if nx < 0.1 else c("coolwhite", 2)
            cv.dot(x, y, col)

    # Rounded tower base moulding (y=112..116 curved skirt)
    for dx in range(-22, 23):
        curve = int(round(3.2 * math.sqrt(max(0.0, 1.0 - (dx / 22.5) ** 2))))
        x = int(cx + dx)
        y_bot = 113 + curve
        cv.dot(x, y_bot, c("coolwhite", 0))
        cv.dot(x, y_bot - 1, c("yellow", 3) if dx < 4 else c("yellow", 1))
        cv.dot(x, y_bot - 2, c("white", 5) if dx < 2 else c("coolwhite", 2))

    # Gilded & Azure Ornamental Frieze Bands around Tower (y=71..74 & y=92..95)
    for band_y in (71, 92):
        t = (band_y - 49) / 65.0
        hw = int(round(18.5 + t * 3.5)) + 1
        for dx in range(-hw, hw):
            x = int(cx + dx)
            curve = int(round(2.2 * math.sqrt(max(0.0, 1.0 - (dx / (hw + 0.5)) ** 2))))
            yb = band_y + curve
            shade_g = 4 if dx < -3 else (3 if dx < 8 else 1)
            shade_b = 4 if dx < -2 else (3 if dx < 8 else 1)
            cv.dot(x, yb, c("yellow", 1))
            cv.dot(x, yb + 1, c("yellow", shade_g))
            cv.dot(x, yb + 2, c("blue", shade_b) if (dx % 4 != 0) else c("yellow", min(5, shade_g + 1)))
            cv.dot(x, yb + 3, c("yellow", max(0, shade_g - 1)))

    # Flanking Arched Lancet Stained-Glass Windows (left x=24..28, right x=51..55, y=78..89)
    for wx in (24, 51):
        is_left = wx < 40
        frame_c = c("yellow", 3 if is_left else 1)
        cv.rect(wx, 80, wx + 4, 89, frame_c)
        cv.hline(wx + 1, wx + 3, 79, frame_c)
        cv.rect(wx + 1, 80, wx + 3, 88, c("glass", 1))
        cv.vline(wx + 1, 81, 87, c("glass", 5 if is_left else 4))
        cv.vline(wx + 2, 80, 88, c("glass", 4 if is_left else 3))
        cv.vline(wx + 3, 81, 87, c("blue", 3 if is_left else 2))
        cv.dot(wx + 1, 81, c("white", 6))
        cv.hline(wx + 1, wx + 3, 84, frame_c)
        # Marble window sill
        cv.hline(wx - 1, wx + 5, 90, c("white", 5 if is_left else 3))
        cv.hline(wx - 1, wx + 5, 91, c("coolwhite", 0))

    # Vertical Aether Conduit Pipe linking Hub to Door Arch (x=38..41, y=57..96)
    cv.rect(38, 57, 41, 96, c("yellow", 1))
    cv.vline(39, 57, 96, c("glass", 5))
    cv.vline(40, 57, 96, c("glass", 4))
    for ry in (62, 68, 79, 86):
        cv.hline(37, 42, ry, c("yellow", 4))
        cv.hline(37, 42, ry + 1, c("yellow", 1))

    # --- 3) Central Arched Door & Steps at dx=2 (x=32..47, y=97..125) ---
    # Grand Marble Entrance Steps (x=31..48, y=117..125)
    for step_i, sy in enumerate((117, 120, 123)):
        sx0 = 32 - step_i
        sx1 = 47 + step_i
        cv.rect(sx0, sy, sx1, sy + 1, c("white", 6 if step_i == 0 else 5))
        cv.hline(sx0, sx1, sy + 2, c("coolwhite", 1))
        cv.dot(sx0, sy, c("coolwhite", 0))
        cv.dot(sx1, sy, c("coolwhite", 0))
    # Cheek blocks flanking stairs
    for cx0 in (29, 48):
        cv.rect(cx0, 115, cx0 + 2, 123, c("coolwhite", 0))
        cv.rect(cx0 + 1, 116, cx0 + 1, 122, c("white", 5) if cx0 < 40 else c("coolwhite", 3))
        cv.hline(cx0, cx0 + 2, 115, c("yellow", 4))

    # Arched Portal Frame (x=32..47, y=97..117)
    for y in range(97, 118):
        for x in range(32, 48):
            dx = x - 39.5
            dy = y - 104.0
            in_body = y >= 104
            r = math.sqrt(dx * dx + (dy * 1.05) ** 2)
            if in_body or r <= 8.2:
                # Outer contour
                if x in (32, 47) and y >= 104 or (not in_body and r >= 7.2):
                    cv.dot(x, y, c("yellow", 0))
                # Gilded archivolt / pilaster trim
                elif x in (33, 34, 45, 46) and y >= 104 or (not in_body and r >= 5.3):
                    cv.dot(x, y, c("yellow", 4 if dx < 1 else 2))
                # Inner door recess
                else:
                    if y < 104:
                        # Glowing cyan aether lunette window above door
                        cv.dot(x, y, c("glass", 5 if r < 3.0 else 3))
                    else:
                        # Cedar double doors
                        cv.dot(x, y, c("cedar", 3 if dx < 0 else 2))
    # Lunette star highlight & mullion
    cv.dot(39, 101, c("white", 6))
    cv.dot(40, 101, c("glass", 6))
    cv.hline(34, 45, 104, c("yellow", 3))
    # Cedar door plank details & center seam + golden knockers
    cv.vline(39, 105, 116, c("wood", 0))
    cv.vline(40, 105, 116, c("cedar", 4))
    for vx in (36, 43):
        cv.vline(vx, 106, 115, c("wood", 2))
    cv.hline(35, 44, 116, c("stone", 1))
    # Golden ring knockers
    for kx in (37, 42):
        cv.dot(kx, 110, c("yellow", 5))
        cv.dot(kx, 111, c("yellow", 3))
    # Portal keystone at top of arch
    cv.rect(38, 96, 41, 98, c("yellow", 4))
    cv.dot(39, 96, c("yellow", 5))

    # --- 4) 3/4 Conical-Domed Azure Roof & Gilded Cornice (y=10..55) ---
    # Overhanging 3/4 roof eave shadow on tower top
    for dx in range(-19, 20):
        curve = int(round(3.5 * math.sqrt(max(0.0, 1.0 - (dx / 19.5) ** 2))))
        cv.hline(int(cx + dx), int(cx + dx), 51 + curve, c("navy", 0))
        cv.hline(int(cx + dx), int(cx + dx), 52 + curve, c("coolwhite", 1))

    # Conical-domed roof body (y=18..51) with wide 3/4 curvature
    for y in range(18, 52):
        t = (y - 18) / 33.0  # 0 at tip, 1 at eaves
        # Slight dome curve + cone flare for generous 3/4 top surface
        hw = 2.0 + (t ** 0.78) * 20.5
        xl = int(round(cx - hw))
        xr = int(round(cx + hw - 1))
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            # Elliptical eave drop at bottom of cone
            drop = int(round(4.2 * t * math.sqrt(max(0.0, 1.0 - nx * nx))))
            py = y + drop
            if x == xl:
                col = c("blue", 0)
            elif x == xr:
                col = c("navy", 0)
            else:
                # Sunlit top-left azure tiles -> royal blue -> deep navy right
                light = -nx * 0.65 + (1.0 - t) * 0.35
                # Scalloped roof tile shingle pattern
                shingle_row = (y - 18) % 4
                shingle_col = (x + ((y - 18) // 4) * 3) % 6
                if shingle_row == 0 and t > 0.12:
                    light -= 0.18
                elif shingle_col == 0 and shingle_row in (1, 2):
                    light -= 0.12
                if light > 0.45:
                    col = c("blue", 5)
                elif light > 0.20:
                    col = c("blue", 4)
                elif light > -0.05:
                    col = c("blue", 3)
                elif light > -0.30:
                    col = c("blue", 2)
                else:
                    col = c("blue", 1)
            cv.dot(x, py, col)

    # Golden scalloped eave rim along bottom of azure cone
    for dx in range(-22, 23):
        nx = dx / 22.5
        if abs(nx) <= 1.0:
            drop = int(round(4.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            py = 50 + drop
            x = int(cx + dx)
            cv.dot(x, py, c("yellow", 4 if dx < 0 else 2))
            cv.dot(x, py + 1, c("yellow", 1))

    # Golden Roof Spire & Cyan Sky-Crystal Finial (y=8..19)
    cv.vline(39, 11, 18, c("yellow", 4))
    cv.vline(40, 11, 18, c("yellow", 2))
    cv.hline(37, 42, 17, c("yellow", 4))
    cv.hline(38, 41, 14, c("yellow", 5))
    # Floating tip crystal
    cv.rect(39, 7, 40, 10, c("glass", 5))
    cv.dot(39, 7, c("white", 6))
    cv.dot(40, 10, c("glass", 3))

    # --- 5) 4 Crisp White-and-Gold Canvas Wind-Sails + Glowing Cyan Aether Hub ---
    # Hub centered at (39.5, 48.0). Sails extend in X at (-32,-38), (+32,-38), (+32,+38), (-32,+38)
    # Lowest point of bottom sails is y ~ 88, leaving the portal (y=96..118) 100% clear!
    hx, hy = 39.5, 48.0
    sail_angles = [
        math.radians(-132),  # Upper-Left
        math.radians(-48),   # Upper-Right
        math.radians(48),    # Lower-Right
        math.radians(132),   # Lower-Left
    ]
    spar_len = 46.0
    sail_r0 = 9.0
    sail_r1 = 44.5
    sail_w = 11.5  # Trailing canvas width perpendicular to spar

    for ang in sail_angles:
        ux, uy = math.cos(ang), math.sin(ang)
        # Clockwise pinwheel trailing normal
        nx, ny = -uy, ux

        # Canvas polygon (slight graceful taper + billow)
        p0 = (hx + ux * sail_r0 + nx * 1.5, hy + uy * sail_r0 + ny * 1.5)
        p1 = (hx + ux * sail_r1 + nx * 1.0, hy + uy * sail_r1 + ny * 1.0)
        p2 = (hx + ux * (sail_r1 - 1.5) + nx * (sail_w * 0.88), hy + uy * (sail_r1 - 1.5) + ny * (sail_w * 0.88))
        p3 = (hx + ux * (sail_r0 + 2.0) + nx * sail_w, hy + uy * (sail_r0 + 2.0) + ny * sail_w)

        # Shadow/outline base of sail
        s_pts = [
            (p0[0] - ux * 0.6, p0[1] - uy * 0.6),
            (p1[0] + ux * 0.6, p1[1] + uy * 0.6),
            (p2[0] + nx * 0.8, p2[1] + ny * 0.8),
            (p3[0] + nx * 0.8, p3[1] + ny * 0.8),
        ]
        cv.poly(s_pts, c("yellow", 1))

        # Fill crisp white & cream canvas with subtle top-left sun shading
        is_upper = uy < 0
        canvas_main = c("white", 6) if is_upper else c("cream", 6)
        canvas_mid = c("white", 5) if is_upper else c("cream", 5)
        cv.poly([p0, p1, p2, p3], canvas_main)

        # Inner canvas shading + azure wind-crest band near outer third
        b0 = (hx + ux * 33.0 + nx * 1.5, hy + uy * 33.0 + ny * 1.5)
        b1 = (hx + ux * 38.0 + nx * 1.3, hy + uy * 38.0 + ny * 1.3)
        b2 = (hx + ux * 37.0 + nx * (sail_w * 0.86), hy + uy * 37.0 + ny * (sail_w * 0.86))
        b3 = (hx + ux * 32.0 + nx * (sail_w * 0.90), hy + uy * 32.0 + ny * (sail_w * 0.90))
        cv.poly([b0, b1, b2, b3], c("blue", 4 if is_upper else 3))

        # Subtle fold shade along trailing edge
        cv.line(int(round(p2[0])), int(round(p2[1])), int(round(p3[0])), int(round(p3[1])), canvas_mid, 1)
        # Golden outer hem border
        cv.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), c("yellow", 4), 1)
        cv.line(int(round(p2[0])), int(round(p2[1])), int(round(p3[0])), int(round(p3[1])), c("yellow", 3), 1)
        cv.line(int(round(p3[0])), int(round(p3[1])), int(round(p0[0])), int(round(p0[1])), c("yellow", 3), 1)

        # Transverse golden lattice ribs across canvas
        for r_dist in (15.0, 22.0, 29.0, 36.0, 42.0):
            t_r = (r_dist - sail_r0) / (sail_r1 - sail_r0)
            w_here = sail_w * (1.0 - 0.12 * t_r)
            rx0 = int(round(hx + ux * r_dist + nx * 1.0))
            ry0 = int(round(hy + uy * r_dist + ny * 1.0))
            rx1 = int(round(hx + ux * (r_dist - 1.0) + nx * w_here))
            ry1 = int(round(hy + uy * (r_dist - 1.0) + ny * w_here))
            cv.line(rx0, ry0, rx1, ry1, c("yellow", 3 if is_upper else 2), 1)

        # Main Cedar & Sunstone-Gold Spar Arm
        sx0, sy0 = int(round(hx + ux * 5.0)), int(round(hy + uy * 5.0))
        sx1, sy1 = int(round(hx + ux * spar_len)), int(round(hy + uy * spar_len))
        cv.line(sx0, sy0, sx1, sy1, c("wood", 1), 2)
        cv.line(sx0, sy0, sx1, sy1, c("cedar", 4), 1)
        # Golden tip finial on each spar
        cv.dot(sx1, sy1, c("yellow", 5))
        cv.dot(sx1 + (1 if ux > 0 else -1), sy1, c("yellow", 3))

    # Central Glowing Cyan Aether Hub (cx=39.5, cy=48.0, radius ~7.5)
    cv.ellipse(hx + 0.5, hy + 1.0, 8.2, 8.2, c("navy", 0))
    cv.ellipse(hx, hy, 7.6, 7.6, c("yellow", 1))
    cv.ellipse(hx - 0.3, hy - 0.3, 6.6, 6.6, c("yellow", 4))
    # 8 golden gear teeth around hub
    for k in range(8):
        ga = k * (math.pi / 4.0)
        tx = int(round(hx + math.cos(ga) * 7.8))
        ty = int(round(hy + math.sin(ga) * 7.8))
        cv.rect(tx - 1, ty - 1, tx, ty, c("yellow", 5 if math.sin(ga) < 0 else 2))
    # Inner bevel & glowing cyan aether crystal core
    cv.ellipse(hx, hy, 5.0, 5.0, c("teal", 1))
    cv.ellipse(hx, hy, 4.1, 4.1, c("glass", 4))
    cv.ellipse(hx - 0.4, hy - 0.4, 2.8, 2.8, c("glass", 5))
    cv.rect(38, 46, 40, 48, c("glass", 6))
    cv.dot(38, 46, c("white", 6))
    cv.dot(39, 47, c("white", 6))

    return cv.save(OUT_DIR / "si-ogv2-bld-wind-windmill.png")


# ==============================================================================
# 2. si-ogv2-bld-celestial-sanctum.png (112x112, 7x7 tiles, portal at dx=3 x=48..63)
# ==============================================================================
def build_celestial_sanctum() -> Path:
    cv = Canvas(112, 112)
    cx = 55.5

    # --- 1) Ground Shadow & 3-Tier White-Marble Stylobate Platform (y=76..109) ---
    cv.rect(8, 105, 105, 108, c("pavement", 0))
    cv.rect(44, 107, 68, 110, c("pavement", 0))

    # Tier 1 (lowest widest marble base: x=6..105, y=82..106)
    cv.rect(6, 82, 105, 106, c("coolwhite", 0))
    cv.rect(7, 83, 104, 98, c("white", 5))  # 3/4 terrace deck surface
    cv.rect(7, 99, 104, 105, c("white", 3))  # Front riser wall
    cv.rect(70, 99, 104, 105, c("coolwhite", 2))  # Right shade on riser
    cv.hline(7, 104, 99, c("white", 6))
    cv.hline(7, 104, 103, c("yellow", 3))  # Gold plinth band
    for sx in range(14, 102, 10):
        cv.vline(sx, 100, 105, c("coolwhite", 1))

    # Tier 2 (inner sanctuary podium: x=10..101, y=78..97)
    cv.rect(10, 78, 101, 97, c("coolwhite", 0))
    cv.rect(11, 79, 100, 92, c("white", 5))
    # Azure & gold mosaic border on terrace floor
    cv.hline(12, 99, 90, c("blue", 3))
    cv.hline(12, 99, 91, c("yellow", 4))
    cv.rect(11, 93, 100, 96, c("white", 4))
    cv.rect(68, 93, 100, 96, c("coolwhite", 2))
    cv.hline(11, 100, 93, c("white", 6))

    # --- 2) Sanctuary Main Marble Wall, Golden Wing Reliefs & Fluted Columns (y=52..91) ---
    # Rear sanctuary cella body (x=13..98, y=52..91)
    cv.rect(13, 52, 98, 91, c("coolwhite", 0))
    for y in range(53, 91):
        for x in range(14, 98):
            col = c("white", 5) if x < 42 else (c("white", 4) if x < 72 else c("coolwhite", 3))
            if (y - 53) % 5 == 0:
                col = c("coolwhite", 3) if x < 68 else c("coolwhite", 2)
            elif ((x + ((y // 5) * 4)) % 9 == 0):
                col = c("white", 3) if x < 68 else c("coolwhite", 2)
            cv.dot(x, y, col)

    # Recessed Azure-Lapis Wall Panels in Left (x=22..41) & Right (x=70..89) Bays (y=60..86)
    for px0, px1 in ((22, 41), (70, 89)):
        cv.rect(px0, 60, px1, 86, c("yellow", 2))
        cv.rect(px0 + 1, 61, px1 - 1, 85, c("blue", 1 if px0 > 50 else 2))
        # Arched azure top glow inside panel
        for x in range(px0 + 2, px1 - 1):
            cv.vline(x, 62, 68, c("blue", 3 if px0 < 50 else 2))

        # Sculpted Golden Wing Relief + Cyan Sun-Medallion inside each bay!
        mcx = (px0 + px1) // 2
        mcy = 72
        # Sweeping golden relief wings (left & right of medallion)
        for side in (-1, 1):
            for feather in range(4):
                fy = mcy - 5 + feather * 3
                flen = 8 - feather * 1
                fx_end = mcx + side * (2 + flen)
                cv.line(mcx + side * 2, mcy - 1 + feather, fx_end, fy - 2, c("yellow", 1), 2)
                cv.line(mcx + side * 2, mcy - 1 + feather, fx_end, fy - 2, c("yellow", 5 if feather == 0 else 4), 1)
        # Central cyan sun-medallion
        cv.ellipse(mcx, mcy, 3.2, 3.2, c("yellow", 4))
        cv.ellipse(mcx, mcy, 2.0, 2.0, c("glass", 5))
        cv.dot(mcx - 1, mcy - 1, c("white", 6))

    # 6 Tall Fluted White-Marble Columns across Front Colonnade (y=56..91)
    col_xs = [15, 28, 41, 65, 78, 91]
    for cx0 in col_xs:
        in_sun = cx0 < 60
        # Attic marble base (y=88..91)
        cv.rect(cx0 - 1, 89, cx0 + 6, 91, c("coolwhite", 0))
        cv.hline(cx0, cx0 + 5, 89, c("white", 6 if in_sun else 4))
        cv.hline(cx0 - 1, cx0 + 6, 90, c("yellow", 3 if in_sun else 2))
        # Fluted column shaft (6px wide: cx0 .. cx0+5, y=60..88)
        flutes = [
            c("coolwhite", 1),
            c("white", 6 if in_sun else 5),
            c("coolwhite", 3 if in_sun else 2),
            c("white", 5 if in_sun else 4),
            c("coolwhite", 2 if in_sun else 1),
            c("coolwhite", 0),
        ]
        for dx_f, fcol in enumerate(flutes):
            cv.vline(cx0 + dx_f, 60, 88, fcol)
        # Golden Celestial Ionic/Winged Capital (y=56..59)
        cv.rect(cx0 - 1, 56, cx0 + 6, 59, c("yellow", 1))
        cv.hline(cx0 - 1, cx0 + 6, 56, c("yellow", 5 if in_sun else 4))
        cv.hline(cx0, cx0 + 5, 57, c("yellow", 4 if in_sun else 3))
        cv.dot(cx0 - 1, 57, c("yellow", 5))
        cv.dot(cx0 + 6, 57, c("yellow", 3))
        cv.hline(cx0, cx0 + 5, 59, c("orange", 2))

    # --- 3) Central Portal & Ceremonial Steps at dx=3 (x=48..63) ---
    # Sweeping Grand Staircase (x=45..66, y=91..109) with central treads x=48..63
    for i, sy in enumerate(range(91, 109, 3)):
        cv.rect(48, sy, 63, sy + 1, c("white", 6 if i < 2 else 5))
        cv.hline(48, 63, sy + 2, c("coolwhite", 2 if i < 4 else 1))
        # Central azure-gold carpet/inlay runner down the stairs!
        cv.hline(53, 58, sy, c("blue", 4))
        cv.hline(53, 58, sy + 1, c("blue", 3))
        cv.dot(52, sy, c("yellow", 4))
        cv.dot(59, sy, c("yellow", 3))

    # Stepped Marble Cheek-Walls + Levitating Cyan Crystal Braziers (left x=44..47, right x=64..67)
    for wx0 in (44, 64):
        cv.rect(wx0, 90, wx0 + 3, 108, c("coolwhite", 0))
        cv.rect(wx0 + 1, 91, wx0 + 2, 107, c("white", 5) if wx0 < 55 else c("coolwhite", 3))
        cv.hline(wx0, wx0 + 3, 90, c("yellow", 4))
        # Golden brazier bowl at y=87..90
        cv.rect(wx0, 88, wx0 + 3, 89, c("yellow", 3))
        cv.hline(wx0 - 1, wx0 + 4, 87, c("yellow", 5))
        # Hovering cyan flame/crystal above brazier
        cv.rect(wx0 + 1, 83, wx0 + 2, 86, c("glass", 5))
        cv.dot(wx0 + 1, 82, c("white", 6))
        cv.dot(wx0, 85, c("teal", 4))

    # Grand Sanctum Portal at dx=3 (x=48..63, y=58..91)
    cv.rect(48, 60, 63, 91, c("yellow", 1))
    cv.rect(49, 61, 62, 91, c("yellow", 4))
    cv.rect(50, 63, 61, 91, c("navy", 0))
    # Star-indigo & radiant cyan sanctum inner portal threshold
    for y in range(64, 91):
        for x in range(51, 61):
            dx = abs(x - 55.5)
            dy = (y - 77.0) / 14.0
            dist = math.sqrt((dx / 5.0) ** 2 + dy * dy)
            if dist < 0.35:
                col = c("white", 6)
            elif dist < 0.58:
                col = c("glass", 6)
            elif dist < 0.80:
                col = c("glass", 4)
            elif dist < 1.02:
                col = c("blue", 3)
            else:
                col = c("navy", 1)
            cv.dot(x, y, col)
    # Golden arched inner portal moulding (y=63..69)
    for x in range(50, 62):
        arch_h = int(round(4.0 * (1.0 - math.sqrt(max(0.0, 1.0 - ((x - 55.5) / 6.0) ** 2)))))
        for y in range(63, 63 + arch_h + 1):
            cv.dot(x, y, c("yellow", 4 if x < 56 else 2))

    # Sculpted Triangular Pediment & Giant Golden Celestial Wings over Portal (x=38..73, y=45..60)
    cv.poly([(39, 58), (55.5, 46), (72, 58)], c("yellow", 1))
    cv.poly([(41, 57), (55.5, 47.5), (70, 57)], c("yellow", 4))
    cv.poly([(44, 56), (55.5, 49), (67, 56)], c("blue", 2))
    # Winged solar emblem in pediment center
    for side in (-1, 1):
        for w_row in range(3):
            cv.line(
                int(55.5 + side * 2),
                53 + w_row,
                int(55.5 + side * (9 - w_row * 2)),
                50 + w_row * 2,
                c("yellow", 5 if w_row == 0 else 4),
            )
    cv.rect(54, 52, 57, 55, c("glass", 5))
    cv.dot(55, 53, c("white", 6))

    # --- 4) Wide 3/4 Marble Roof Terrace & Flanking Cupolas (y=34..55) ---
    # Entablature & gilded frieze across building width (x=10..101, y=50..55)
    cv.rect(10, 50, 101, 55, c("coolwhite", 0))
    cv.hline(11, 100, 50, c("white", 6))
    cv.hline(11, 100, 51, c("yellow", 4))
    cv.hline(11, 100, 52, c("blue", 3))
    for tx in range(13, 99, 4):
        cv.dot(tx, 52, c("yellow", 5))
    cv.hline(11, 100, 53, c("white", 4))
    cv.hline(11, 100, 54, c("coolwhite", 2))

    # Generous 3/4 Flat Roof Terrace Plane (x=11..100, y=35..49)
    cv.rect(11, 35, 100, 49, c("coolwhite", 0))
    cv.rect(12, 36, 99, 48, c("white", 5))
    # Coffered marble roof slab grid + azure inlays
    for rx in range(18, 96, 8):
        cv.vline(rx, 36, 48, c("coolwhite", 3))
    for ry in (39, 43, 47):
        cv.hline(12, 99, ry, c("coolwhite", 3))
    # Roof perimeter balustrade & corner golden wing-acroteria
    cv.hline(11, 100, 35, c("white", 6))
    for bx in range(13, 100, 5):
        cv.rect(bx, 33, bx + 1, 35, c("white", 5))
        cv.dot(bx, 32, c("yellow", 4))

    # Twin Side Azure-Gold Mini-Cupolas on Roof Terrace (left cx=22, right cx=89, y=24..42)
    for scx in (22.0, 89.0):
        cv.ellipse(scx, 41, 8.0, 3.0, c("coolwhite", 0))
        cv.rect(int(scx - 7), 34, int(scx + 7), 41, c("white", 4 if scx < 55 else 3))
        for vx in (-5, -2, 2, 5):
            cv.vline(int(scx + vx), 35, 40, c("blue", 2))
        # Small azure dome
        for dy in range(0, 9):
            t = dy / 8.0
            rw = math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2)) * 8.0
            for x in range(int(round(scx - rw)), int(round(scx + rw)) + 1):
                nx = (x - scx) / max(1.0, rw)
                b_idx = 5 if nx < -0.35 else (4 if nx < 0.15 else (3 if nx < 0.55 else 1))
                cv.dot(x, 26 + dy, c("blue", b_idx))
        cv.hline(int(scx - 8), int(scx + 8), 34, c("yellow", 4))
        cv.vline(int(scx), 21, 25, c("yellow", 4))
        cv.dot(int(scx), 20, c("glass", 6))

    # --- 5) Grand Central Azure-Gold Ribbed Celestial Dome (cx=55.5, y=3..45) ---
    # Octagonal Marble Drum under Main Dome (cx=55.5, y=32..44, rx=28)
    cv.ellipse(cx + 1, 43, 29.0, 7.5, c("coolwhite", 1))
    for dy in range(0, 10):
        y = 34 + dy
        cv.ellipse(cx, y, 28.0, 6.5, c("coolwhite", 0) if dy == 9 else c("white", 4))
    # Drum windows & pilasters around curved front
    for ang_deg in range(20, 165, 20):
        rad = math.radians(ang_deg)
        wx = int(round(cx - math.cos(rad) * 25.5))
        wy = int(round(36 + math.sin(rad) * 5.2))
        cv.rect(wx - 1, wy - 2, wx + 1, wy + 2, c("blue", 2))
        cv.vline(wx, wy - 1, wy + 1, c("glass", 5 if wx < 56 else 3))
        cv.vline(wx - 2, wy - 3, wy + 3, c("yellow", 4 if wx < 56 else 2))

    # Golden Drum Cornice Ring at Dome Base (y=34)
    cv.ellipse(cx, 34, 29.0, 6.8, c("yellow", 1))
    cv.ellipse(cx, 33.5, 28.2, 6.2, c("yellow", 4))

    # Hemispherical 3/4 Azure Dome with 7 Curved Golden Meridian Ribs (y=11..34)
    dome_base_y = 33.5
    dome_h = 22.0
    dome_rx = 27.5
    dome_ry_drop = 5.8
    rib_lons = [-1.25, -0.82, -0.40, 0.0, 0.40, 0.82, 1.25]

    for y in range(11, 39):
        for x in range(26, 86):
            # Test spherical dome in 3/4 projection
            # Map (x, y) back to normalized dome coordinates
            best_col: Color | None = None
            dx = (x - cx) / dome_rx
            if abs(dx) > 1.02:
                continue
            # Iterate latitude phi from 0 (equator) to pi/2 (crown)
            # Quick direct solve: approximate drop from front cosine
            # Check if inside dome silhouette:
            # Upper hemisphere outline: (x-cx)^2/rx^2 + ((y - dome_base_y)/dome_h)^2 <= 1 (for y <= dome_base_y)
            # Lower front eave curve: y <= dome_base_y + dome_ry_drop * sqrt(1 - dx^2)
            max_y = dome_base_y + dome_ry_drop * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            min_y = dome_base_y - dome_h * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            if min_y <= y <= max_y:
                span = max(1.0, max_y - min_y)
                v = (max_y - y) / span  # 0 at front rim, 1 at top silhouette
                phi = v * (math.pi * 0.5)
                cos_phi = max(0.08, math.cos(phi))
                lon = math.asin(max(-1.0, min(1.0, dx / max(0.12, math.sqrt(1.0 - (v * 0.92) ** 2)))))

                # Contour check
                is_edge = (y <= min_y + 1.0) or (abs(dx) > 0.96)
                # Meridian rib check
                near_rib = min(abs(lon - rl) for rl in rib_lons) * cos_phi < 0.085

                if is_edge:
                    best_col = c("navy", 0)
                elif near_rib:
                    best_col = c("yellow", 5 if (dx < -0.15 and v > 0.3) else (4 if dx < 0.3 else 2))
                else:
                    # Lush glazed azure tiles + upper-left celestial sheen
                    light = -dx * 0.62 + v * 0.48
                    if ((x + y) % 5 == 0) and 0.15 < v < 0.85:
                        light -= 0.08
                    if light > 0.58:
                        best_col = c("glass", 5)
                    elif light > 0.35:
                        best_col = c("blue", 5)
                    elif light > 0.10:
                        best_col = c("blue", 4)
                    elif light > -0.16:
                        best_col = c("blue", 3)
                    elif light > -0.40:
                        best_col = c("blue", 2)
                    else:
                        best_col = c("blue", 1)
                cv.dot(x, y, best_col)

    # Golden Oculus Crown, Hovering Halo Ring & Celestial Star Spire (y=2..14)
    cv.ellipse(cx, 12, 7.5, 2.5, c("yellow", 1))
    cv.ellipse(cx, 11.5, 6.5, 2.0, c("yellow", 4))
    cv.ellipse(cx, 11.5, 4.0, 1.2, c("glass", 5))
    # Hovering golden halo ring around spire
    cv.ring_ellipse(cx, 7.5, 6.5, 2.2, 1.2, c("yellow", 4))
    # Spire & blazing cyan star crystal
    cv.vline(55, 3, 11, c("yellow", 5))
    cv.vline(56, 3, 11, c("yellow", 3))
    cv.rect(54, 4, 57, 7, c("glass", 5))
    cv.rect(55, 5, 56, 6, c("white", 6))
    cv.dot(55, 2, c("white", 6))

    return cv.save(OUT_DIR / "si-ogv2-bld-celestial-sanctum.png")


# ==============================================================================
# 3. si-ogv2-bld-skyship-dock.png (96x96, 6x6 tiles, boarding arch dx=2..3 x=32..63)
# ==============================================================================
def build_skyship_dock() -> Path:
    cv = Canvas(96, 96)

    # --- 1) Sky-Harbor Cut-Stone Pier Foundation & Cedar Mooring Deck (y=64..94) ---
    # Contact shadow
    cv.rect(7, 89, 91, 92, c("pavement", 0))
    cv.rect(34, 91, 63, 94, c("pavement", 0))

    # Heavy cut-stone harbor quay wall (x=5..90, y=77..90)
    cv.rect(5, 77, 90, 90, c("stone", 0))
    for y in range(78, 90):
        for x in range(6, 90):
            col = c("stone", 5) if x < 34 else (c("stone", 4) if x < 66 else c("stone", 2))
            if (y - 78) % 4 == 0:
                col = c("stone", 2) if x < 66 else c("stone", 1)
            elif (x + ((y // 4) * 5)) % 10 == 0:
                col = c("stone", 3) if x < 66 else c("stone", 1)
            cv.dot(x, y, col)
    cv.hline(6, 89, 78, c("white", 5))

    # Iron harbor mooring rings hanging on stone quay front (left x=18, right x=77)
    for mx in (18, 77):
        cv.rect(mx - 1, 81, mx + 1, 83, c("steel", 2))
        cv.dot(mx, 81, c("steel", 5))
        cv.ring_ellipse(mx, 85, 2.2, 2.2, 1.1, c("steel", 4))

    # Cedar Planked Harbor Forecourt Deck (3/4 top surface x=6..89, y=64..77)
    cv.rect(6, 64, 89, 77, c("wood", 1))
    for y in range(65, 77):
        plank_tone = 5 if (y % 3 != 0) else 4
        cv.hline(7, 88, y, c("cedar", plank_tone))
    for px in range(12, 88, 8):
        cv.vline(px, 65, 76, c("cedar", 2))
    cv.hline(6, 89, 76, c("cedar", 6))

    # Cantilevered Boarding Jetty / Brow at dx=2..3 (x=34..61, y=75..93)
    cv.rect(34, 75, 61, 93, c("wood", 0))
    for y in range(76, 92):
        col = c("floorwood", 5 if (y % 2 == 0) else 4)
        cv.hline(36, 59, y, col)
    # Brass guide-rails & mooring bumpers flanking boarding ramp (x=34..36 & x=59..61)
    for rx in (35, 60):
        cv.vline(rx, 75, 92, c("yellow", 4 if rx < 48 else 2))
        cv.vline(rx - 1 if rx < 48 else rx + 1, 75, 92, c("wood", 1))
        # Glowing cyan docking guide-lamps at jetty tip (y=90..92)
        cv.rect(rx - 1, 89, rx + 1, 91, c("yellow", 2))
        cv.dot(rx, 90, c("glass", 6))
    # Geometric brass docking threshold stripes (zero letters!) at jetty tip y=89..91
    for sx in range(38, 58, 4):
        cv.rect(sx, 90, sx + 1, 91, c("yellow", 4))

    # --- 2) Stone-and-Cedar Pavilion Flanking Wings & Central Boarding Arch (y=40..76) ---
    # Left Pavilion Wing (x=8..33, y=44..72) & Right Pavilion Wing (x=62..87, y=44..72)
    for wx0, wx1 in ((8, 33), (62, 87)):
        in_sun = wx0 < 48
        # Lower stone dado (y=60..71)
        cv.rect(wx0, 44, wx1, 71, c("wood", 0))
        cv.rect(wx0 + 1, 61, wx1 - 1, 70, c("white", 4 if in_sun else 3))
        cv.hline(wx0 + 1, wx1 - 1, 60, c("yellow", 3))
        # Upper cedar timber-framed wall (y=45..59)
        cv.rect(wx0 + 1, 45, wx1 - 1, 59, c("cedar", 4 if in_sun else 3))
        # Timber posts
        for tx in (wx0 + 1, (wx0 + wx1) // 2, wx1 - 2):
            cv.rect(tx, 45, tx + 1, 70, c("wood", 2 if in_sun else 1))
        # Harbor workshop window / open bay
        bx0, bx1 = wx0 + 5, wx1 - 5
        cv.rect(bx0, 48, bx1, 58, c("ink", 1))
        cv.hline(bx0, bx1, 48, c("yellow", 3))
        # Warm lantern glow / cyan sky-glass inside bay
        cv.rect(bx0 + 2, 50, bx0 + 5, 56, c("glass", 4))
        cv.dot(bx0 + 3, 51, c("glass", 6))
        cv.rect(bx1 - 5, 51, bx1 - 2, 56, c("orange", 4))
        cv.dot(bx1 - 4, 52, c("yellow", 5))

    # Central Boarding Arch at dx=2..3 (x=32..63, y=40..76)
    # Twin stout stone-and-cedar arch piers (x=30..36 & x=59..65, y=42..76)
    for px0 in (30, 59):
        in_sun = px0 < 48
        cv.rect(px0, 42, px0 + 6, 76, c("stone", 0))
        cv.rect(px0 + 1, 43, px0 + 5, 75, c("white", 5 if in_sun else 3))
        cv.vline(px0 + 5, 43, 75, c("coolwhite", 2))
        # Banded cedar & brass collars
        for by in (47, 56, 65, 73):
            cv.hline(px0, px0 + 6, by, c("wood", 1))
            cv.hline(px0 + 1, px0 + 5, by + 1, c("yellow", 4 if in_sun else 2))

    # Recessed Boarding Passage inside Arch (x=37..58, y=44..75)
    cv.rect(37, 44, 58, 63, c("ink", 0))
    cv.rect(37, 52, 58, 63, c("navy", 1))
    # Open sky horizon / cloud-glow visible through back of boarding arch!
    cv.rect(39, 54, 56, 63, c("blue", 4))
    cv.rect(41, 57, 54, 63, c("glass", 5))
    cv.hline(42, 53, 60, c("white", 5))
    cv.hline(37, 58, 64, c("wood", 1))
    # Planked floor continuing under arch (y=65..75)
    for y in range(65, 76):
        cv.hline(37, 58, y, c("floorwood", 4 if (y % 2 == 0) else 3))

    # Sweeping Timber & Brass Boarding Arch Span (x=35..60, y=42..56)
    for y in range(42, 57):
        for x in range(36, 60):
            dx = (x - 47.5) / 12.5
            arch_curve = 46.0 + 9.0 * (dx * dx)
            if y <= arch_curve:
                if y >= arch_curve - 2.0:
                    cv.dot(x, y, c("yellow", 4 if x < 48 else 2))
                elif y >= arch_curve - 4.5:
                    cv.dot(x, y, c("cedar", 3 if x < 48 else 2))
                else:
                    cv.dot(x, y, c("white", 4 if x < 48 else 3))

    # Hanging Cyan Harbor Beacon Lantern at Crown of Boarding Arch (x=45..50, y=44..53)
    cv.rect(46, 43, 49, 45, c("yellow", 4))
    cv.rect(45, 46, 50, 52, c("yellow", 1))
    cv.rect(46, 47, 49, 51, c("glass", 5))
    cv.rect(47, 48, 48, 50, c("white", 6))
    cv.hline(45, 50, 46, c("yellow", 5))
    cv.hline(46, 49, 53, c("yellow", 3))

    # --- 3) Left Forecourt: Heavy Brass & Iron Rope Winches + Bollards (x=9..29, y=67..87) ---
    # Geared Rope Winch 1 (x=10..21, y=68..78)
    cv.hline(10, 22, 78, c("pavement", 0))
    # Iron side A-frames + gear wheel
    cv.rect(10, 69, 12, 77, c("steel", 1))
    cv.vline(11, 70, 76, c("steel", 4))
    cv.rect(20, 69, 22, 77, c("steel", 1))
    cv.vline(21, 70, 76, c("steel", 3))
    # Spoked brass gear on left side
    cv.ellipse(10, 72, 2.5, 3.5, c("yellow", 1))
    cv.ellipse(10, 72, 1.5, 2.5, c("yellow", 4))
    # Thick coiled hemp rope drum in center (x=13..19, y=70..75)
    cv.rect(13, 70, 19, 75, c("straw", 1))
    for rx in range(13, 20):
        cv.vline(rx, 71, 74, c("straw", 4 if (rx % 2 == 0) else 2))
        cv.dot(rx, 70, c("straw", 5))
    # Winch hand-crank
    cv.hline(22, 24, 72, c("steel", 4))
    cv.vline(24, 72, 75, c("cedar", 5))

    # Brass Mooring Bollard & Coiled Rope on Deck (x=23..30, y=78..85)
    cv.ellipse(26, 83, 4.0, 2.0, c("straw", 2))
    cv.ellipse(26, 82.5, 3.0, 1.4, c("straw", 4))
    cv.rect(14, 79, 17, 84, c("yellow", 1))
    cv.rect(15, 79, 16, 83, c("yellow", 4))
    cv.hline(13, 18, 80, c("yellow", 5))
    # Rope hawser line from winch to bollard
    cv.line(16, 75, 16, 80, c("straw", 4), 1)
    cv.line(17, 82, 24, 82, c("straw", 3), 1)

    # --- 4) Right Forecourt: Stacked Cargo Crates & Azure Tarp Bale (x=65..88, y=65..87) ---
    # Large bottom-left crate
    draw_crate_34(cv, 65, 71, 11, 5, 8)
    # Large bottom-right azure-tarped sky-cargo crate (x=77..87, y=72..84)
    draw_crate_34(cv, 77, 72, 11, 5, 8)
    cv.rect(77, 72, 87, 77, c("blue", 3))
    cv.hline(78, 86, 73, c("blue", 5))
    cv.hline(77, 87, 77, c("blue", 1))
    # Rope lashing over azure tarp
    cv.vline(80, 72, 79, c("straw", 4))
    cv.vline(84, 72, 79, c("straw", 4))
    # Upper stacked small crate (x=70..79, y=64..73)
    draw_crate_34(cv, 70, 64, 9, 4, 6)
    # Brass-bound cyan aether fuel cask in front (x=67..73, y=79..86)
    cv.ellipse(70, 85, 3.8, 1.5, c("pavement", 0))
    cv.rect(67, 80, 73, 85, c("wood", 1))
    cv.rect(68, 80, 72, 84, c("cedar", 3))
    cv.hline(67, 73, 81, c("yellow", 4))
    cv.hline(67, 73, 84, c("yellow", 3))
    cv.ellipse(70, 79.5, 3.0, 1.3, c("cedar", 5))
    cv.rect(69, 82, 71, 83, c("glass", 5))
    cv.dot(70, 82, c("white", 6))

    # --- 5) Wide 3/4 Cedar-and-Azure Pavilion Roof + Central Gable (y=20..46) ---
    # Hipped 3/4 azure slate roof spanning x=5..90, y=22..45 (24px tall visible 3/4 roof!)
    for y in range(22, 46):
        t = (y - 22) / 23.0  # 0 at ridge, 1 at eaves
        inset = int(round((1.0 - t) * 10.0))
        xl, xr = 5 + inset, 90 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = c("cedar", 2)
            elif y in (22, 23):
                col = c("yellow", 4 if y == 22 else 2)  # Brass ridge crest
            elif y == 45:
                col = c("cedar", 5 if x < 55 else 3)    # Cedar eave fascia
            elif y == 44:
                col = c("wood", 1)
            else:
                # Azure-slate roof shingles with top-left sun gradient
                shingle_r = (y - 24) % 4
                shingle_c = (x + ((y - 24) // 4) * 3) % 6
                shade = 4 if (x < 45 and t < 0.6) else (3 if x < 68 else 2)
                if shingle_r == 0:
                    shade -= 1
                elif shingle_c == 0:
                    shade -= 1
                col = c("blue", max(1, min(5, shade + 1))) if (x + y) % 7 != 0 else c("tile", max(2, shade + 2))
            cv.dot(x, y, col)

    # Central Dormer Gable above Boarding Arch (x=33..62, y=20..45)
    cv.poly([(33, 45), (47.5, 21), (62, 45)], c("wood", 1))
    cv.poly([(35, 45), (47.5, 23), (60, 45)], c("cedar", 5))
    cv.poly([(37, 44), (47.5, 26), (58, 44)], c("white", 5))
    # Winged anchor / compass rose emblem (geometric, zero text!) in gable tympanum
    cv.ellipse(47.5, 36, 4.5, 4.5, c("blue", 2))
    cv.ring_ellipse(47.5, 36, 4.5, 4.5, 1.1, c("yellow", 4))
    cv.hline(43, 52, 36, c("yellow", 5))
    cv.vline(47, 32, 40, c("yellow", 5))
    cv.rect(46, 35, 48, 37, c("glass", 5))
    cv.dot(47, 35, c("white", 6))
    # Gable golden finial
    cv.vline(47, 17, 22, c("yellow", 4))
    cv.vline(48, 18, 22, c("yellow", 2))
    cv.dot(47, 16, c("glass", 6))

    # --- 6) Tall Brass Wind-Vane Mast & Windsock on Left Roof Turret (x=14..38, y=2..28) ---
    # Octagonal cupola base on roof (x=19..27, y=21..28)
    cv.rect(19, 22, 27, 28, c("wood", 1))
    cv.rect(20, 23, 26, 27, c("white", 5))
    cv.hline(18, 28, 22, c("yellow", 4))
    # Brass lattice mast (x=22..24, y=3..22)
    cv.vline(22, 4, 22, c("yellow", 2))
    cv.vline(23, 3, 22, c("yellow", 5))
    cv.vline(24, 5, 22, c("orange", 2))
    for my in range(7, 22, 4):
        cv.hline(21, 25, my, c("yellow", 3))
    # Spinning brass anemometer cups at y=11..13
    cv.hline(17, 29, 12, c("yellow", 4))
    cv.rect(16, 11, 17, 13, c("yellow", 5))
    cv.rect(29, 11, 30, 13, c("orange", 3))
    # Ornate Brass Directional Wind-Vane Arrow at Mast Peak (x=14..31, y=5..9)
    cv.hline(15, 31, 7, c("yellow", 4))
    cv.hline(16, 30, 6, c("yellow", 5))
    # Arrowhead pointing left-into-wind (x=14..17)
    cv.poly([(13, 7), (17, 5), (17, 9)], c("yellow", 5))
    # Feathered brass tail-fin at right (x=27..32)
    cv.poly([(27, 7), (32, 4), (31, 7), (32, 10)], c("yellow", 4))
    cv.dot(23, 2, c("glass", 6))
    # Fluttering Striped Azure-and-White Sky-Harbor Windsock (x=25..38, y=14..19)
    cv.line(24, 15, 26, 15, c("straw", 4))
    cv.line(24, 18, 26, 17, c("straw", 4))
    sock_pts = [(26, 14), (38, 15), (38, 18), (26, 19)]
    cv.poly(sock_pts, c("blue", 4))
    for sx in (28, 29, 32, 33, 36):
        cv.vline(sx, 15, 18, c("white", 6 if sx in (28, 32, 36) else 4))
    cv.hline(26, 37, 14, c("blue", 1))
    cv.hline(26, 37, 19, c("navy", 1))

    return cv.save(OUT_DIR / "si-ogv2-bld-skyship-dock.png")


# ==============================================================================
# 4. si-ogv2-cloud-skiff-vessel.png (80x48, 5x3 tiles)
# ==============================================================================
def build_cloud_skiff_vessel() -> Path:
    cv = Canvas(80, 48)

    # --- 1) Hovering Ground Contact Shadow + Under-Keel Cyan Shimmer (y=40..45) ---
    cv.ellipse(42, 43, 26, 2.6, c("pavement", 0))
    cv.ellipse(42, 43, 16, 1.5, c("ink", 0))
    # Cyan anti-gravity glow reflected on shadow center
    cv.hline(36, 44, 43, c("teal", 1))
    cv.hline(38, 42, 43, c("glass", 3))

    # --- 2) Far-Side (Port / Upper) White-and-Gold Wing-Fin (x=35..59, y=3..14) ---
    far_wing = [(35, 14), (43, 5), (56, 3), (59, 5), (53, 11), (45, 14)]
    cv.poly(far_wing, c("yellow", 1))
    cv.poly([(37, 13), (44, 6), (55, 4), (57, 5), (52, 10), (44, 13)], c("white", 4))
    # Feather ribs & golden leading spar on far wing
    cv.line(36, 13, 44, 5, c("yellow", 4), 1)
    cv.line(44, 5, 56, 3, c("yellow", 5), 1)
    for fx in (43, 47, 51):
        cv.line(fx, 12, fx + 4, 6, c("coolwhite", 2), 1)

    # --- 3) Sleek 3/4 Cedar & Mahogany Skiff Hull + Open Top Deck (x=4..75, y=11..38) ---
    # Helper functions for hull sheer & keel curves across x=8..73
    def sheer_far(x: float) -> float:
        # Far-side gunwale (top edge of open 3/4 deck)
        t = (x - 8.0) / 65.0
        base = 17.5 - 4.5 * math.sin(math.pi * t)
        if x > 55:
            base -= (x - 55) * 0.18  # Raised stern poop deck
        if x < 18:
            base += (18 - x) * 0.22  # Pointed bow convergence
        return base

    def sheer_near(x: float) -> float:
        # Near-side gunwale (front rim of open 3/4 deck, showing ~8-9px wide deck!)
        t = (x - 8.0) / 65.0
        base = 20.0 + 5.2 * math.sin(math.pi * t)
        if x > 55:
            base -= (x - 55) * 0.22
        if x < 18:
            base -= (18 - x) * 0.12
        return base

    def keel_y(x: float) -> float:
        t = (x - 8.0) / 65.0
        if t <= 0 or t >= 1:
            return 22.0
        belly = math.sin(math.pi * (t ** 0.85))
        return 21.5 + 15.2 * belly

    # Fill Open 3/4 Top Deck (between sheer_far and sheer_near, x=10..72)
    for x in range(10, 73):
        yf = int(round(sheer_far(x)))
        yn = int(round(sheer_near(x)))
        # Far-side inner bulwark wall (2px)
        cv.dot(x, yf, c("wood", 1))
        cv.dot(x, yf + 1, c("yellow", 3 if x < 55 else 4))
        cv.dot(x, yf + 2, c("cedar", 3))
        for y in range(yf + 3, yn + 1):
            is_stern = x >= 55
            plank = c("floorwood", 5 if (y % 2 == 0) else 4) if not is_stern else c("cedar", 5 if (y % 2 == 0) else 4)
            if x % 9 == 0:
                plank = c("cedar", 3)
            cv.dot(x, y, plank)

    # Thwart benches across open deck (x=22..25 and x=48..51)
    for bx in (23, 49):
        yf = int(round(sheer_far(bx))) + 2
        yn = int(round(sheer_near(bx)))
        cv.rect(bx - 1, yf, bx + 1, yn, c("cedar", 5))
        cv.vline(bx + 2, yf, yn, c("wood", 2))

    # Raised Stern Quarterdeck Bulkhead Step at x=55 + Brass Railings (x=55..73)
    yf55 = int(round(sheer_far(55)))
    yn55 = int(round(sheer_near(55)))
    cv.rect(54, yf55, 56, yn55, c("wood", 2))
    cv.vline(55, yf55 + 1, yn55 - 1, c("yellow", 4))
    # Stern golden taffrail & balusters along far stern (x=56..73)
    for x in range(56, 74):
        ry = int(round(sheer_far(x))) - 2
        cv.dot(x, ry, c("yellow", 5))
        if x % 3 == 0:
            cv.vline(x, ry + 1, ry + 2, c("yellow", 3))

    # Curved Wooden Hull Side (between sheer_near and keel_y, x=9..73)
    for x in range(9, 74):
        yn = int(round(sheer_near(x)))
        yk = int(round(keel_y(x)))
        if yk < yn:
            continue
        # Golden sheer rub-rail along near gunwale
        cv.dot(x, yn - 1, c("wood", 1))
        cv.dot(x, yn, c("yellow", 5 if x < 50 else 4))
        cv.dot(x, yn + 1, c("yellow", 2))
        span = max(1, yk - (yn + 2))
        for y in range(yn + 2, yk + 1):
            v = (y - (yn + 2)) / span  # 0 at top strake, 1 at keel
            if y == yk:
                col = c("wood", 0)
            elif y == yk - 1:
                col = c("yellow", 2)  # Brass keel strip
            elif v < 0.30:
                col = c("cedar", 5 if x < 48 else 4)
            elif v < 0.62:
                col = c("cedar", 3 if ((y + (x // 12)) % 3 != 0) else 2)
            elif v < 0.85:
                col = c("wood", 3 if x < 48 else 2)
            else:
                col = c("wood", 1)
            # Clinker strake seam line
            if (y - yn) in (5, 9) and y < yk - 1:
                col = c("wood", 2)
            cv.dot(x, y, col)

    # Ornate Gilded Bowsprit & Winged Scroll Figurehead (x=3..13, y=15..23)
    cv.line(3, 16, 12, 19, c("wood", 1), 2)
    cv.line(3, 16, 12, 18, c("cedar", 5), 1)
    cv.poly([(6, 19), (12, 17), (12, 23), (8, 22)], c("yellow", 4))
    cv.dot(7, 19, c("yellow", 5))
    cv.dot(3, 16, c("yellow", 5))
    cv.dot(4, 15, c("glass", 6))  # Bow star-light

    # Transom Stern & Brass Rudder Fin at Right (x=71..77, y=13..31)
    cv.poly([(72, 13), (75, 15), (74, 26), (71, 27)], c("wood", 1))
    cv.poly([(72, 14), (74, 15), (73, 25), (71, 25)], c("cedar", 3))
    # Golden rudder blade with white feather trim
    cv.poly([(73, 21), (77, 22), (76, 30), (72, 28)], c("yellow", 3))
    cv.hline(74, 76, 23, c("white", 5))
    cv.hline(73, 76, 26, c("yellow", 5))

    # --- 4) Glowing Cyan Levitation Crystal Core (Midships Deck + Under-Keel Dome) ---
    # Under-keel glowing cyan levitation crystal pod (x=35..43, y=35..39)
    cv.ellipse(39, 37, 4.5, 2.2, c("yellow", 1))
    cv.ellipse(39, 37.5, 3.2, 1.5, c("glass", 5))
    cv.hline(38, 40, 37, c("white", 6))

    # Midships Deck Octagonal Golden Gimbal Housing & Cyan Crystal Core (x=32..45, y=15..24)
    cv.ellipse(38.5, 20.0, 6.8, 4.2, c("yellow", 1))
    cv.ellipse(38.5, 19.8, 5.8, 3.4, c("yellow", 4))
    cv.ellipse(38.5, 19.8, 4.5, 2.6, c("teal", 1))
    # Faceted glowing cyan levitation crystal rising from gimbal (x=35..42, y=14..21)
    cv.poly([(35, 19), (38.5, 13), (42, 19), (38.5, 22)], c("glass", 3))
    cv.poly([(35, 19), (38.5, 13), (38.5, 22)], c("glass", 5))
    cv.line(37, 17, 38, 14, c("white", 6), 1)
    cv.dot(38, 16, c("white", 6))
    cv.dot(39, 17, c("glass", 6))
    # Brass energy conduits fore & aft along deck centerline
    cv.hline(25, 32, 20, c("yellow", 4))
    cv.hline(45, 54, 19, c("yellow", 4))

    # --- 5) Ornate Brass Helm & Compass Binnacle on Stern Quarterdeck (x=58..66, y=7..19) ---
    # Turned cedar & brass helm pedestal
    cv.rect(61, 13, 63, 19, c("wood", 1))
    cv.vline(62, 13, 18, c("cedar", 4))
    cv.hline(60, 64, 18, c("yellow", 3))
    # Spoked brass ship's wheel (3/4 ellipse cx=60, cy=12)
    cv.ring_ellipse(60, 12, 3.2, 4.2, 1.2, c("yellow", 1))
    cv.ring_ellipse(60, 12, 3.0, 4.0, 1.0, c("yellow", 5))
    cv.hline(57, 63, 12, c("yellow", 4))
    cv.vline(60, 8, 16, c("yellow", 4))
    cv.dot(60, 12, c("glass", 6))
    # Cyan compass binnacle just forward of wheel (x=56..58, y=14..18)
    cv.rect(56, 15, 58, 18, c("yellow", 3))
    cv.dot(57, 14, c("glass", 6))

    # --- 6) Near-Side (Starboard / Foreground) White-and-Gold Wing-Fin (x=28..58, y=26..39) ---
    # Brass pivot mount on hull side (x=28..33, y=26..31)
    cv.ellipse(31, 28.5, 3.2, 2.6, c("yellow", 1))
    cv.ellipse(31, 28.5, 2.2, 1.8, c("yellow", 5))
    cv.dot(31, 28, c("glass", 5))

    # Swept-back sculpted white-and-gold outrigger wing-fin
    near_wing_outer = [(31, 27), (46, 27), (58, 31), (55, 35), (43, 38), (32, 32)]
    cv.poly(near_wing_outer, c("coolwhite", 0))
    # Golden leading spar along top edge of wing
    cv.line(31, 27, 46, 27, c("yellow", 5), 2)
    cv.line(46, 27, 58, 31, c("yellow", 4), 2)
    cv.line(31, 28, 46, 28, c("orange", 2), 1)
    # Crisp layered white feathers on wing top/front
    cv.poly([(33, 29), (46, 29), (56, 32), (53, 34), (43, 37), (33, 31)], c("white", 6))
    cv.poly([(35, 31), (47, 31), (54, 33), (43, 37), (34, 32)], c("white", 5))
    # Feather separation notches & underside cool shade
    for fx, fy in [(39, 35), (44, 36), (49, 35), (54, 33)]:
        cv.line(fx - 3, fy - 4, fx, fy, c("coolwhite", 2), 1)
        cv.dot(fx, fy + 1, c("yellow", 4))

    return cv.save(OUT_DIR / "si-ogv2-cloud-skiff-vessel.png")


# ==============================================================================
# 5. si-ogv2-sunstone-astrolabe.png (48x48, 3x3 tiles)
# ==============================================================================
def build_sunstone_astrolabe() -> Path:
    cv = Canvas(48, 48)
    cx = 23.5

    # --- 1) Carved White-Stone 3/4 Octagram Pedestal (y=29..46) ---
    # Ground contact shadow
    s_pts = cv.octagram_pts(cx + 1.5, 39.5, 19.0, 7.2)
    cv.poly(s_pts, c("pavement", 0))

    # Extruded vertical stone walls of 3/4 octagram base (dy = 5 down to 1)
    for dy in range(5, 0, -1):
        pts_d = cv.octagram_pts(cx, 37.0 + dy, 18.5, 6.8)
        cv.poly(pts_d, c("coolwhite", 0) if dy == 5 else c("coolwhite", 2))

    # Sunlit left-side vertical facets of octagram base
    for y in range(37, 43):
        for x in range(5, 24):
            if cv.get(x, y) == c("coolwhite", 2):
                cv.dot(x, y, c("white", 4) if x < 16 else c("white", 3))

    # Crisp 3/4 Octagram Top Deck Plane (cy=37.0, rx=18.5, ry=6.8)
    top_border = cv.octagram_pts(cx, 37.0, 18.5, 6.8)
    top_fill = cv.octagram_pts(cx, 37.0, 17.2, 6.2)
    cv.poly(top_border, c("coolwhite", 1))
    cv.poly(top_fill, c("white", 5))
    cv.poly(cv.octagram_pts(cx - 0.5, 36.7, 13.5, 4.8), c("white", 6))

    # Golden octagram inlay lines & 8 point finials on stone top
    inlay_pts = cv.octagram_pts(cx, 37.0, 15.0, 5.4)
    for i in range(0, 16, 2):
        px, py = int(round(top_fill[i][0])), int(round(top_fill[i][1]))
        cv.dot(px, py, c("yellow", 4))
        ix, iy = int(round(inlay_pts[i][0])), int(round(inlay_pts[i][1]))
        cv.dot(ix, iy, c("yellow", 3))

    # Inner Raised Carved Altar Plinth & Concave Levitation Dish (y=29..37)
    cv.ellipse(cx, 35.5, 9.2, 3.4, c("coolwhite", 0))
    for dy in range(4, -1, -1):
        cv.ellipse(cx, 31.5 + dy, 8.5, 3.0, c("coolwhite", 2 if dy > 0 else 0))
    for y in range(32, 36):
        for x in range(16, 24):
            if cv.get(x, y) != CLEAR:
                cv.dot(x, y, c("white", 4))
    # Top dish emitter (y=31)
    cv.ellipse(cx, 31.2, 8.2, 2.8, c("yellow", 2))
    cv.ellipse(cx, 31.2, 6.5, 2.1, c("yellow", 4))
    cv.ellipse(cx, 31.2, 4.5, 1.4, c("glass", 4))
    cv.hline(22, 25, 31, c("glass", 6))

    # --- 2) Hovering Levitation Gap Motes (y=28..30) ---
    # Clear transparent air gap between pedestal (y=31) and astrolabe bottom (y=27)!
    cv.dot(19, 29, c("glass", 5))
    cv.dot(28, 28, c("yellow", 5))
    cv.dot(24, 29, c("white", 6))

    # --- 3) Golden Interlocking Sunstone Astrolabe Rings & Cyan Star Core (cy=14.5) ---
    acx, acy = 23.5, 14.5

    # Back halves of tilted rings (drawn BEFORE star core for authentic 3D interlocking!)
    # Ring B (tilted +30 deg, back half)
    cv.ring_ellipse(acx, acy, 13.8, 5.5, 2.4, c("yellow", 0), tilt_deg=28.0, y_half="back")
    cv.ring_ellipse(acx, acy, 13.8, 5.5, 1.4, c("yellow", 3), tilt_deg=28.0, y_half="back")
    # Ring C (counter-tilted -32 deg, warm amber-gold, back half)
    cv.ring_ellipse(acx, acy, 10.5, 4.6, 2.2, c("orange", 1), tilt_deg=-32.0, y_half="back")
    cv.ring_ellipse(acx, acy, 10.5, 4.6, 1.2, c("orange", 4), tilt_deg=-32.0, y_half="back")

    # Outer Main Vertical Meridian Sunstone Ring (rx=14.2, ry=12.0 -> y=2..27, x=8..39)
    cv.ring_ellipse(acx, acy, 14.2, 12.0, 2.9, c("yellow", 0))
    cv.ring_ellipse(acx, acy, 14.2, 12.0, 1.8, c("yellow", 4))
    # Top-left sunlit specular arc on outer ring
    for ang_d in range(-170, -35, 4):
        ra = math.radians(ang_d)
        sx = int(round(acx + math.cos(ra) * 14.2))
        sy = int(round(acy + math.sin(ra) * 12.0))
        cv.dot(sx, sy, c("yellow", 5))
    # Bottom-right warm amber shade on outer ring
    for ang_d in range(15, 135, 5):
        ra = math.radians(ang_d)
        sx = int(round(acx + math.cos(ra) * 14.2))
        sy = int(round(acy + math.sin(ra) * 12.0))
        cv.dot(sx, sy, c("orange", 3))

    # 4 Cardinal Sunstone Finials on Outer Ring (top, bottom-pivot, left, right)
    # Top crown sun-finial (y=1..3)
    cv.rect(22, 1, 25, 3, c("yellow", 4))
    cv.hline(23, 24, 1, c("yellow", 5))
    cv.dot(23, 2, c("glass", 6))
    # Left & right sun-ray pointers
    cv.poly([(6, 14), (9, 13), (9, 16)], c("yellow", 5))
    cv.poly([(41, 14), (38, 13), (38, 16)], c("yellow", 3))
    # Bottom hovering plumb-finial at y=26..27 (still 3px above pedestal y=30!)
    cv.rect(23, 26, 24, 27, c("yellow", 4))

    # Diagonal golden axis needle passing through star core
    cv.line(14, 21, 33, 8, c("yellow", 2), 1)

    # Radiant Cyan Star Core at (23.5, 14.5)
    cv.ellipse(acx, acy, 4.6, 4.6, c("teal", 1))
    cv.ellipse(acx, acy, 3.6, 3.6, c("glass", 4))
    cv.ellipse(acx, acy, 2.4, 2.4, c("glass", 6))
    # Crisp 4-point star flare
    cv.hline(18, 29, 14, c("glass", 5))
    cv.vline(23, 9, 20, c("glass", 5))
    cv.vline(24, 10, 19, c("glass", 5))
    cv.rect(22, 13, 25, 16, c("glass", 6))
    cv.rect(23, 14, 24, 15, c("white", 6))
    cv.dot(21, 14, c("white", 6))
    cv.dot(26, 14, c("white", 6))
    cv.dot(23, 12, c("white", 6))
    cv.dot(24, 17, c("white", 6))

    # Front halves of tilted rings (drawn AFTER star core so they wrap convincingly in front!)
    # Ring C front half
    cv.ring_ellipse(acx, acy, 10.5, 4.6, 2.2, c("orange", 1), tilt_deg=-32.0, y_half="front")
    cv.ring_ellipse(acx, acy, 10.5, 4.6, 1.2, c("yellow", 4), tilt_deg=-32.0, y_half="front")
    # Ring B front half + degree ticks
    cv.ring_ellipse(acx, acy, 13.8, 5.5, 2.4, c("yellow", 1), tilt_deg=28.0, y_half="front")
    cv.ring_ellipse(acx, acy, 13.8, 5.5, 1.3, c("yellow", 5), tilt_deg=28.0, y_half="front")
    for deg_t in (20, 55, 90, 125, 160):
        rt = math.radians(deg_t)
        rad = math.radians(28.0)
        ux, uy = math.cos(rt) * 13.8, math.sin(rt) * 5.5
        tx = int(round(acx + ux * math.cos(rad) - uy * math.sin(rad)))
        ty = int(round(acy + ux * math.sin(rad) + uy * math.cos(rad)))
        cv.dot(tx, ty, c("orange", 2))

    return cv.save(OUT_DIR / "si-ogv2-sunstone-astrolabe.png")


# ==============================================================================
# 6. si-ogv2-floating-crystal-fountain.png (48x48, 3x3 tiles)
# ==============================================================================
def build_floating_crystal_fountain() -> Path:
    cv = Canvas(48, 48)
    cx = 23.5

    # --- 1) White-Marble Octagram Sky Fountain Basin (y=25..46) ---
    # Ground contact shadow
    cv.poly(cv.octagram_pts(cx + 1.5, 37.5, 20.5, 8.8), c("pavement", 0))

    # Extruded carved marble basin outer walls (dy = 6 down to 1)
    for dy in range(6, 0, -1):
        wall_c = c("coolwhite", 0) if dy == 6 else (c("coolwhite", 1) if dy >= 4 else c("coolwhite", 2))
        cv.poly(cv.octagram_pts(cx, 35.0 + dy, 20.0, 8.5), wall_c)

    # Sunlit left-front marble facets + gold base trim
    for y in range(35, 41):
        for x in range(4, 25):
            if cv.get(x, y) in (c("coolwhite", 1), c("coolwhite", 2)):
                cv.dot(x, y, c("white", 4) if x < 16 else c("white", 3))

    # 3/4 Octagram Marble Coping Rim (cy=34.5, rx=20.0, ry=8.5)
    rim_outer = cv.octagram_pts(cx, 34.5, 20.0, 8.5)
    rim_top = cv.octagram_pts(cx, 34.5, 19.0, 8.0)
    cv.poly(rim_outer, c("coolwhite", 0))
    cv.poly(rim_top, c("white", 5))
    cv.poly(cv.octagram_pts(cx - 0.6, 34.2, 18.0, 7.4), c("white", 6))

    # Golden corner finials on the 8 octagram star tips
    for i in range(0, 16, 2):
        px, py = int(round(rim_top[i][0])), int(round(rim_top[i][1]))
        cv.dot(px, py, c("yellow", 4))
        if py > 34:
            cv.dot(px, py + 1, c("yellow", 2))

    # Inner Basin Wall Shadow + Sparkling Azure Water Pool (cy=34.8, rx=15.6, ry=6.4)
    cv.poly(cv.octagram_pts(cx, 34.8, 16.2, 6.7), c("blue", 1))
    pool_pts = cv.octagram_pts(cx, 35.0, 15.2, 6.2)
    cv.poly(pool_pts, c("blue", 3))
    cv.ellipse(cx, 35.2, 12.8, 5.0, c("glass", 4))
    # Concentric sparkling water ripples inside lower basin
    cv.ring_ellipse(cx, 35.2, 11.2, 4.3, 1.0, c("glass", 5))
    cv.ring_ellipse(cx, 35.2, 7.8, 3.0, 1.0, c("glass", 6))

    # --- 2) Raised Inner Marble & Gold Tier + Azure Water Cascades (y=19..36) ---
    # Pedestal stem rising out of pool center (x=19..28, y=25..34)
    cv.rect(19, 25, 28, 34, c("coolwhite", 0))
    cv.rect(20, 25, 24, 33, c("white", 4))
    cv.rect(25, 25, 27, 33, c("coolwhite", 2))
    cv.hline(19, 28, 33, c("glass", 5))  # Foam collar at stem base

    # Upper Lotus/Octagon Marble Basin (cy=23.5, rx=9.2, ry=3.6)
    cv.ellipse(cx, 25.0, 9.2, 3.6, c("coolwhite", 0))
    cv.ellipse(cx, 24.3, 9.2, 3.6, c("white", 4))
    cv.ellipse(cx, 23.5, 9.2, 3.5, c("yellow", 3))
    cv.ellipse(cx, 23.3, 8.4, 3.1, c("white", 6))
    # Upper basin brimming cyan water
    cv.ellipse(cx, 23.3, 6.8, 2.4, c("glass", 4))
    cv.ellipse(cx, 23.3, 4.8, 1.6, c("glass", 6))

    # 4 Sparkling Azure & White Water Cascades pouring from Upper Basin into Lower Pool
    cascade_xs = [17, 22, 26, 30]
    for idx_c, wx in enumerate(cascade_xs):
        y_top = 25 if idx_c in (0, 3) else 26
        y_bot = 34 if idx_c in (0, 3) else 36
        cv.vline(wx, y_top, y_bot, c("blue", 4))
        cv.vline(wx + 1, y_top, y_bot, c("glass", 5))
        # Animated-looking white water sparkles & frothy splash foam at bottom!
        for sy in range(y_top + 1, y_bot, 3):
            cv.dot(wx + (sy % 2), sy, c("white", 6))
        cv.hline(wx - 1, wx + 2, y_bot, c("glass", 6))
        cv.dot(wx, y_bot, c("white", 6))
        cv.dot(wx + 1, y_bot + 1, c("glass", 5))

    # Extra shimmer sparkles on outer pool water
    for sx, sy in [(12, 35), (15, 37), (33, 36), (35, 34), (24, 38)]:
        cv.dot(sx, sy, c("white", 6))

    # --- 3) Levitating Faceted Cyan Prism Crystal + Water Arcs (y=2..22) ---
    # Delicate arcing ribbons of azure water descending from crystal ring into upper tier (y=14..23)
    for side in (-1, 1):
        ax0 = int(round(cx + side * 4))
        ax1 = int(round(cx + side * 6))
        cv.line(ax0, 12, ax1, 22, c("glass", 5), 1)
        cv.dot(ax1, 18, c("white", 6))
        cv.dot(ax0, 15, c("glass", 6))
    # Hovering mist/sparkle droplets in the levitation gap (y=17..21) — center stays airy!
    cv.dot(23, 19, c("glass", 6))
    cv.dot(25, 21, c("white", 6))
    cv.dot(21, 21, c("glass", 5))

    # Back half of Golden Levitation Halo Ring around Crystal Waist (cy=10.5)
    cv.ring_ellipse(cx, 10.5, 7.2, 2.4, 1.3, c("yellow", 2), y_half="back")

    # Tall Double-Terminated Hexagonal Cyan Prism Crystal (x=19..28, y=2..17)
    # Left sunlit facet, center radiant facet, right deep sapphire facet
    left_facet = [(23.5, 2), (19, 7), (19, 12), (23.5, 17), (22, 12), (22, 7)]
    mid_facet = [(23.5, 2), (22, 7), (22, 12), (23.5, 17), (25, 12), (25, 7)]
    right_facet = [(23.5, 2), (25, 7), (25, 12), (23.5, 17), (28, 12), (28, 7)]

    # Crisp dark-cyan crystal contour (never #000000!)
    cv.poly([(23.5, 1), (18, 7), (18, 12), (23.5, 18), (29, 12), (29, 7)], c("glass", 1))
    cv.poly(left_facet, c("glass", 6))
    cv.poly(mid_facet, c("glass", 5))
    cv.poly(right_facet, c("glass", 3))
    # Upper-right secondary facet highlight & pure white specular gleam
    cv.poly([(23.5, 2), (25, 7), (28, 7)], c("glass", 4))
    cv.line(23, 2, 20, 7, c("white", 6), 1)
    cv.vline(20, 7, 11, c("white", 6))
    cv.dot(23, 3, c("white", 6))
    cv.dot(23, 9, c("white", 6))
    # Internal teal prism refraction near bottom tip
    cv.vline(24, 11, 15, c("teal", 4))

    # Front half of Golden Levitation Halo Ring wrapping across Crystal Waist (cy=10.5)
    cv.ring_ellipse(cx, 10.5, 7.2, 2.4, 1.8, c("yellow", 1), y_half="front")
    cv.ring_ellipse(cx, 10.5, 7.2, 2.4, 1.0, c("yellow", 5), y_half="front")
    cv.dot(17, 10, c("white", 6))
    cv.dot(30, 10, c("yellow", 4))

    return cv.save(OUT_DIR / "si-ogv2-floating-crystal-fountain.png")


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_wind_windmill,
        build_celestial_sanctum,
        build_skyship_dock,
        build_cloud_skiff_vessel,
        build_sunstone_astrolabe,
        build_floating_crystal_fountain,
    ]
    all_ok = True
    for fn in builders:
        path = fn()
        rep = verify_sprite(path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {path.name} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels} | colors={rep.unique_colors} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pure_black={rep.pure_black_pixels} | "
            f"pixel_sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
