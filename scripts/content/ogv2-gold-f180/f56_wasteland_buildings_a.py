#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F56) — Wasteland-Ruins Part 2 Buildings A (5 Buildings).

Handcrafted 3/4 post-apocalyptic RPG pixel-art generator strictly locked 100% to
`harness/object-gen-v2/palettes/wasteland-ruins.json` (`pv=0, av=0, #000000=0`):
  - Cold fallout ash-grey, gunmetal steel, oxidized rust & cyan/emerald rad-glow
    (ZERO yellow cast!).
  - Material-colored soft contours (`ramp[0]`), generous 3/4 top planes (40–55% height),
    centered south entrances, and 2-tone ground contact shadows.
  - CRITICAL SIGNBOARD & GENEVA CROSS RULES:
      * ZERO text/letters (no English/Hangul words or digits).
      * Crisp Post-Apocalyptic Pictogram Signs aligned cleanly to `signSlot` in `meta_f56.json`.
      * Medical/clinic emblems strictly use emerald/teal crosses (`green[3..4]` / `teal[3..4]`),
        NEVER red-on-white `+`.

Generates 5 Hero Buildings:
  1. wl-f18-bld-thunderdome-arena-gate.png    (8x7 tiles = 128x112px, signSlot: dx=2, dy=3, w=4, h=1)
  2. wl-f18-bld-railcar-diner-shack.png       (8x5 tiles = 128x80px,  signSlot: dx=2, dy=0, w=4, h=1)
  3. wl-f18-bld-rad-medbay-clinic.png         (6x6 tiles =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  4. wl-f18-bld-hydro-greenhouse-dome.png     (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  5. wl-f18-bld-corrugated-survivor-shack.png (5x5 tiles =  80x80px)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "meta_f56.json"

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
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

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

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.p(x, y, c)

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Shared Wasteland Architectural & Material Primitives
# ---------------------------------------------------------------------------


def draw_wasteland_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone cold ash/tarmac ground contact shadow with bottom-right bias."""
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        inset = int(round(t * 4))
        for x in range(x0 + inset, x1 - inset // 2 + 2):
            edge = x <= x0 + inset + 1 or x >= x1 - inset // 2 or y == y1
            cv.p_under(x, y, C("pavement", 0) if edge else C("kuro", 0))


def fill_corrugated_v(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "ibushi",
    base_idx: int = 3,
    rust_prob: int = 35,
    seed: int = 11,
) -> None:
    """Vertical corrugated sheet-metal siding with rivet seams and oxidized rust."""
    for y in range(y0, y1 + 1):
        dy_top = y - y0
        dy_bot = y1 - y
        for x in range(x0, x1 + 1):
            wave = (x - x0) % 4
            if wave == 0:
                idx = base_idx + 2
            elif wave == 1:
                idx = base_idx + 1
            elif wave == 2:
                idx = base_idx - 1
            else:
                idx = base_idx
            if dy_top == 0:
                idx = max(0, base_idx - 2)
            elif dy_top == 1:
                idx += 1
            elif dy_bot == 0:
                idx = 0
            h = _hnoise(x, y, seed)
            use_rust = (dy_bot <= 4 and h < rust_prob + 45) or (h < rust_prob)
            if use_rust and dy_bot > 0 and dy_top > 0:
                r_idx = 2 + (1 if wave in (0, 1) else 0) + (1 if h % 3 == 0 else 0)
                cv.p(x, y, C("aka" if (h & 1) else "cha", r_idx))
            else:
                cv.p(x, y, C(ramp, idx))
    # Horizontal overlap seam & rivets if tall enough
    if y1 - y0 >= 14:
        ym = (y0 + y1) // 2
        cv.hline(x0 + 1, x1 - 1, ym, C(ramp, max(0, base_idx - 2)))
        for rx in range(x0 + 2, x1 - 1, 6):
            cv.p(rx, ym - 1, C(ramp, min(6, base_idx + 2)))


def draw_hazard_chevrons(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, period: int = 6
) -> None:
    """Cold wasteland decon/industrial hazard stripes (olive-khaki vs dark gunmetal)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y in (y0, y1) and (y1 - y0 >= 3):
                cv.p(x, y, C("kuro", 0))
                continue
            band = ((x + y) // (period // 2)) % 2
            if band == 0:
                cv.p(x, y, C("yellow", 4 if y == y0 + 1 else 3))
            else:
                cv.p(x, y, C("kuro", 1 if y == y0 + 1 else 0))


def draw_riveted_plate(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "steel",
    base: int = 3,
    seed: int = 7,
) -> None:
    """Beveled gunmetal/concrete armor plate with corner rivets and subtle grime."""
    cv.rect(x0, y0, x1, y1, C(ramp, 0))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            n = _hnoise(x, y, seed)
            delta = 1 if n > 210 else (-1 if n < 38 else 0)
            cv.p(x, y, C(ramp, base + delta))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C(ramp, base + 2))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, C(ramp, base + 1))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C(ramp, max(1, base - 1)))
    if x1 - x0 >= 5 and y1 - y0 >= 5:
        for rx, ry in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)):
            cv.p(rx, ry, C(ramp, min(6, base + 3)))


def draw_roof_tire(cv: Canvas, cx: int, cy: int, rx: int = 7, ry: int = 4) -> None:
    """3/4 foreshortened old radial rubber tire weighing down corrugated roofing."""
    cv.ellipse(cx + 1, cy + 2, rx, ry, C("kuro", 0))
    cv.ellipse(cx, cy + 1, rx, ry, C("asphalt", 0))
    cv.ellipse(cx, cy, rx, ry, C("asphalt", 2))
    cv.ellipse(cx - 0.5, cy - 0.5, rx - 1, max(1.5, ry - 1), C("asphalt", 3))
    # Tread notches around outer shoulder
    for dx in range(-rx + 1, rx, 2):
        cv.p(cx + dx, cy + ry - 1, C("kuro", 0))
        if abs(dx) <= rx - 2:
            cv.p(cx + dx, cy - ry + 1, C("asphalt", 4))
    # Hollow tire center hole
    cv.ellipse(cx, cy, max(2.0, rx * 0.45), max(1.2, ry * 0.42), C("kuro", 0))
    cv.p(cx - 1, cy, C("asphalt", 1))


# ===========================================================================
# 1. wl-f18-bld-thunderdome-arena-gate.png (8x7 tiles = 128x112px)
#    Scrap-Metal Gladiator Dome & Cage Entrance — welded rebar/corrugated
#    geodesic cage roof, flaming oil-drum braziers, skull-and-exhaust trophies,
#    Crossed Sawblades & Horned Skull Pictogram (`signSlot`: dx=2, dy=3, w=4, h=1).
# ===========================================================================


def _draw_horned_skull_trophy(cv: Canvas, cx: int, cy: int) -> None:
    """Mounted wasteland beast/raider skull over crossed rusted exhaust pipes."""
    # Crossed rusted exhaust pipes behind skull
    cv.line(cx - 7, cy + 5, cx + 7, cy - 5, C("cha", 2))
    cv.line(cx - 7, cy + 4, cx + 6, cy - 5, C("aka", 4))
    cv.line(cx - 7, cy - 5, cx + 7, cy + 5, C("cha", 2))
    cv.line(cx - 6, cy - 5, cx + 7, cy + 4, C("aka", 4))
    for ex, ey in ((cx - 7, cy - 5), (cx + 7, cy - 5), (cx - 7, cy + 5), (cx + 7, cy + 5)):
        cv.p(ex, ey, C("kuro", 0))
    # Sweeping horns
    for dx, dy in ((-6, -3), (-7, -4), (-7, -6), (-6, -7), (-5, -6), (-4, -3)):
        cv.p(cx + dx, cy + dy, C("cha", 6 if dy <= -5 else 5))
        cv.p(cx - dx, cy + dy, C("cha", 5 if dy <= -5 else 4))
    # Skull cranium & jaw
    cv.rect(cx - 3, cy - 4, cx + 3, cy + 1, C("coolwhite", 4))
    cv.hline(cx - 2, cx + 2, cy - 5, C("coolwhite", 5))
    cv.hline(cx - 2, cx + 2, cy + 2, C("coolwhite", 3))
    cv.hline(cx - 2, cx + 2, cy + 3, C("concrete", 3))
    # Eye sockets + nasal + teeth
    cv.rect(cx - 2, cy - 2, cx - 1, cy - 1, C("ink", 0))
    cv.rect(cx + 1, cy - 2, cx + 2, cy - 1, C("ink", 0))
    cv.p(cx - 2, cy - 2, C("red", 4))
    cv.p(cx + 1, cy - 2, C("red", 4))
    cv.p(cx, cy, C("ink", 0))
    for tx in (-2, 0, 2):
        cv.p(cx + tx, cy + 3, C("ink", 0))


def _draw_flaming_brazier_drum(cv: Canvas, x0: int, y0: int) -> None:
    """Rusted 55-gallon oil drum (`12x16`) with punched vent slots & roaring fire."""
    x1 = x0 + 11
    y1 = y0 + 15
    # Contact shadow
    cv.ellipse(x0 + 6, y1 + 1, 7, 2.5, C("kuro", 0))
    # Drum cylinder
    for y in range(y0 + 2, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - x0
            if dx in (0, 11) or y == y1:
                col = C("cha", 0)
            elif dx in (1, 2):
                col = C("aka", 4)
            elif dx in (3, 4, 5):
                col = C("aka", 5 if (x + y) % 5 else 3)
            elif dx in (6, 7, 8):
                col = C("cha", 3)
            else:
                col = C("cha", 2)
            # Ribbed drum hoops
            if y in (y0 + 6, y0 + 11) and 0 < dx < 11:
                col = C("kuro", 2 if dx < 5 else 1)
            cv.p(x, y, col)
    # Glowing punched air-draft holes in upper drum wall
    for hx in (x0 + 2, x0 + 5, x0 + 8):
        cv.p(hx, y0 + 4, C("red", 5))
        cv.p(hx, y0 + 5, C("red", 3))
        cv.p(hx + 1, y0 + 8, C("red", 4))
    # Open burning rim
    cv.ellipse(x0 + 5.5, y0 + 2, 5.5, 2.0, C("kuro", 1))
    cv.ellipse(x0 + 5.5, y0 + 2, 4.2, 1.3, C("red", 3))
    # Continuous roaring pixel flames rising above rim (`y0 - 10 .. y0 + 2`, zero scanline gaps)
    flame_rows = [
        (-10, [(5, C("red", 3))]),
        (-9, [(5, C("red", 4)), (6, C("red", 3))]),
        (-8, [(4, C("red", 3)), (5, C("aka", 6)), (6, C("red", 4)), (8, C("red", 3))]),
        (-7, [(4, C("red", 4)), (5, C("aka", 6)), (6, C("red", 5)), (7, C("red", 4))]),
        (-6, [(3, C("red", 3)), (4, C("red", 5)), (5, C("aka", 7)), (6, C("aka", 6)), (7, C("red", 4)), (8, C("red", 3))]),
        (-5, [(3, C("red", 4)), (4, C("aka", 6)), (5, C("aka", 7)), (6, C("aka", 6)), (7, C("red", 5)), (8, C("red", 3))]),
        (-4, [(2, C("red", 3)), (3, C("red", 5)), (4, C("aka", 7)), (5, C("white", 6)), (6, C("aka", 7)), (7, C("aka", 6)), (8, C("red", 4)), (9, C("red", 2))]),
        (-3, [(2, C("red", 4)), (3, C("aka", 6)), (4, C("aka", 7)), (5, C("white", 6)), (6, C("aka", 7)), (7, C("red", 5)), (8, C("red", 4)), (9, C("red", 3))]),
        (-2, [(2, C("red", 4)), (3, C("aka", 6)), (4, C("white", 6)), (5, C("white", 6)), (6, C("aka", 7)), (7, C("aka", 6)), (8, C("red", 5)), (9, C("red", 3))]),
        (-1, [(2, C("red", 4)), (3, C("aka", 6)), (4, C("white", 6)), (5, C("white", 6)), (6, C("white", 6)), (7, C("aka", 6)), (8, C("red", 5)), (9, C("red", 3))]),
        (0, [(2, C("red", 4)), (3, C("aka", 6)), (4, C("aka", 7)), (5, C("white", 6)), (6, C("aka", 7)), (7, C("aka", 6)), (8, C("red", 4)), (9, C("red", 3))]),
        (1, [(2, C("red", 3)), (3, C("red", 5)), (4, C("aka", 6)), (5, C("aka", 7)), (6, C("aka", 7)), (7, C("aka", 6)), (8, C("red", 4))]),
    ]
    for fy, cols in flame_rows:
        for fx, fc in cols:
            cv.p(x0 + fx, y0 + fy, fc)
    # Floating ember sparks
    for fx, fy, fc in ((2, -7, C("aka", 6)), (9, -6, C("red", 5)), (6, -11, C("red", 4))):
        cv.p(x0 + fx, y0 + fy, fc)


def build_thunderdome_arena_gate() -> Canvas:
    cv = Canvas(128, 112)
    draw_wasteland_shadow(cv, 6, 102, 121, 109)

    # ------------------------------------------------------------------
    # A. 3/4 Welded Rebar & Patched Corrugated Geodesic Cage Dome (y=4..60)
    # ------------------------------------------------------------------
    cx_d, cy_d = 63.5, 58.0
    rx_d, ry_d = 56.0, 53.0

    for y in range(4, 60):
        for x in range(6, 122):
            nx = (x - cx_d) / rx_d
            ny = (y - cy_d) / ry_d
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - r2))
            # Spherical geodesic coordinates for faceted panels
            lon = math.atan2(nx, max(0.12, nz))  # -1.35 .. +1.35
            lat = math.acos(min(1.0, max(-1.0, -ny)))  # 0 at crown .. pi/2 at equator

            ring_id = int(lat / 0.34)
            sec_id = int((lon + 1.6) / 0.42)
            d_ring = abs((lat / 0.34) - round(lat / 0.34))
            d_sec = abs(((lon + 1.6) / 0.42) - round((lon + 1.6) / 0.42))
            # Diagonal geodesic truss brace inside each trapezoid
            u_cell = (lat / 0.34) % 1.0
            v_cell = ((lon + 1.6) / 0.42) % 1.0
            on_diag = abs(u_cell - v_cell) < 0.09

            # Sunlit top-left hemisphere lighting
            lit = (-0.55 * nx - 0.50 * ny + 0.66 * nz)

            # Crown oculus opening (`lat < 0.30`)
            if lat < 0.30:
                if lat > 0.24:
                    cv.p(x, y, C("steel", 5 if lit > 0.35 else 2))
                else:
                    # Deep arena pit interior seen through open crown oculus
                    bar = (x + y) % 5 == 0 or (x - y) % 5 == 0
                    if bar:
                        cv.p(x, y, C("kuro", 3 if lit > 0.3 else 1))
                    else:
                        glow = _hnoise(x, y, 31)
                        cv.p(x, y, C("aka", 2) if glow > 210 else C("ink", 0))
                continue

            # Outer silhouette contour
            if r2 > 0.945:
                cv.p(x, y, C("kuro", 0))
                continue

            # Primary welded I-beam / rebar ribs
            if d_ring < 0.085 or d_sec < 0.075 or on_diag:
                if d_ring < 0.04 and d_sec < 0.045:
                    cv.p(x, y, C("white", 5))  # weld gusset bolt glint
                elif lit > 0.42:
                    cv.p(x, y, C("steel", 5 if d_ring < 0.05 else 4))
                elif lit > 0.15:
                    cv.p(x, y, C("steel", 3))
                else:
                    cv.p(x, y, C("kuro", 1))
                continue

            # Alternate between open rebar mesh sectors and welded corrugated scrap plates
            patch_hash = (ring_id * 7 + sec_id * 13) % 5
            if patch_hash in (0, 3):
                # Open cage rebar mesh revealing shadowy arena pit + ember/cyan spotlights
                mesh = ((x % 3 == 0) or (y % 3 == 0))
                if mesh:
                    cv.p(x, y, C("kuro", 4 if lit > 0.38 else 2))
                else:
                    if y > 40 and abs(x - 64) < 34:
                        cv.p(x, y, C("red", 1) if (x + y) % 3 == 0 else C("ink", 0))
                    elif (ring_id == 2 and sec_id in (2, 5)) and (x + y) % 4 == 0:
                        cv.p(x, y, C("teal", 2))
                    else:
                        cv.p(x, y, C("ink", 1 if lit > 0.35 else 0))
            elif patch_hash == 1:
                # Rusted oxidized iron armor patch
                rib = (x + ring_id) % 3 == 0
                base = 4 if lit > 0.38 else (3 if lit > 0.12 else 2)
                cv.p(x, y, C("aka" if rib else "cha", base))
            else:
                # Corrugated galvanized tin scrap plate
                wave = (x + sec_id) % 3
                base = 5 if lit > 0.42 else (4 if lit > 0.18 else 2)
                if wave == 0:
                    base = min(6, base + 1)
                elif wave == 2:
                    base = max(1, base - 1)
                if _hnoise(x, y, 99) < 34:
                    cv.p(x, y, C("cha", 3))
                else:
                    cv.p(x, y, C("ibushi", base))

    # Rebar cage spikes jutting around the dome crown oculus & perimeter shoulders
    for sx in range(44, 85, 6):
        sy = int(15 - 3 * math.sin((sx - 44) / 40.0 * math.pi))
        cv.vline(sx, sy - 5, sy, C("kuro", 1))
        cv.p(sx, sy - 6, C("steel", 5))
    for side, bx in ((-1, 14), (1, 113)):
        cv.line(bx, 34, bx + side * 6, 24, C("kuro", 1))
        cv.line(bx + 1, 34, bx + side * 6 + 1, 25, C("cha", 4))
        cv.line(bx - side * 3, 25, bx + side * 3, 15, C("kuro", 1))
        cv.p(bx + side * 3, 14, C("steel", 5))

    # Heavy circumferential steel equator ring beam (`y=52..57`)
    cv.rect(8, 52, 119, 57, C("kuro", 0))
    cv.hline(9, 118, 53, C("steel", 5))
    cv.hline(9, 118, 54, C("steel", 3))
    cv.hline(9, 118, 55, C("kuro", 2))
    cv.hline(9, 118, 56, C("aka", 2))
    for rx in range(12, 117, 6):
        cv.p(rx, 54, C("white", 5))
        cv.p(rx, 56, C("cha", 4))

    # ------------------------------------------------------------------
    # B. Armored Gatehouse Bastions, Twin Truck Exhausts & Skull Trophies
    # ------------------------------------------------------------------
    # Left (`x=10..35`) & right (`x=92..117`) scrap-clad concrete bastions (`y=57..104`)
    for bx0, bx1, seed in ((10, 35, 201), (92, 117, 202)):
        cv.rect(bx0, 57, bx1, 104, C("kuro", 0))
        fill_corrugated_v(cv, bx0 + 1, 58, bx1 - 1, 96, ramp="steel", base_idx=3, rust_prob=42, seed=seed)
        # Heavy concrete & rusted steel plinth
        draw_riveted_plate(cv, bx0, 95, bx1, 104, ramp="concrete", base=2, seed=seed + 5)
        draw_hazard_chevrons(cv, bx0 + 2, 91, bx1 - 2, 94, period=6)
        # Horizontal steel belt girder
        cv.rect(bx0, 77, bx1, 80, C("kuro", 1))
        cv.hline(bx0 + 1, bx1 - 1, 78, C("steel", 4))

    # Twin perforated vertical diesel exhaust stacks on outer flanks (`x=8..14`, `x=113..119`)
    for ex0 in (7, 115):
        cv.rect(ex0, 28, ex0 + 5, 95, C("kuro", 0))
        for y in range(29, 95):
            cv.p(ex0 + 1, y, C("steel", 5 if y % 8 != 0 else 2))
            cv.p(ex0 + 2, y, C("steel", 4))
            cv.p(ex0 + 3, y, C("cha", 3 if (y % 5 == 0) else 2))
            cv.p(ex0 + 4, y, C("kuro", 1))
            # Perforated muffler heat-shield slots (`y=46..74`)
            if 46 <= y <= 74 and y % 3 == 0:
                cv.p(ex0 + 2, y, C("kuro", 0))
                cv.p(ex0 + 3, y, C("aka", 4))
        # Curved exhaust flapper cap + tiny cold ash smoke puff
        cv.hline(ex0 - 1, ex0 + 6, 28, C("kuro", 2))
        cv.hline(ex0, ex0 + 5, 27, C("steel", 5))
        cv.p(ex0 + 2, 24, C("concrete", 4))
        cv.p(ex0 + 3, 22, C("concrete", 3))

    # Mounted Horned Skull & Crossed-Exhaust Trophies on both bastions
    _draw_horned_skull_trophy(cv, 24, 68)
    _draw_horned_skull_trophy(cv, 103, 68)

    # Barbed chain swags hanging under belt girder (`y=81..88`)
    for cx_b in (24, 103):
        for dx in range(-7, 8):
            sag = int(3 - (dx * dx) / 18.0)
            cv.p(cx_b + dx, 81 + sag, C("steel", 4 if dx % 2 == 0 else 1))

    # ------------------------------------------------------------------
    # C. Central Gladiator Cage Gatehouse & Raised Spiked Portcullis
    #    Entrance aligned to `dx=3..4` (`x=48..79`), arch `x=36..91, y=64..105`
    # ------------------------------------------------------------------
    draw_riveted_plate(cv, 35, 63, 92, 104, ramp="concrete", base=2, seed=77)
    # Hazard chevron lintel beam across portal
    draw_hazard_chevrons(cv, 38, 64, 89, 68, period=8)
    cv.hline(37, 90, 69, C("kuro", 0))

    # Deep recessed arena tunnel (`x=44..83, y=70..103`)
    cv.rect(42, 70, 85, 103, C("kuro", 0))
    cv.rect(44, 71, 83, 101, C("ink", 0))
    # Riveted steel jamb pilasters (`x=38..43` and `x=84..89`)
    draw_riveted_plate(cv, 37, 69, 43, 104, ramp="steel", base=2, seed=81)
    draw_riveted_plate(cv, 84, 69, 90, 104, ramp="steel", base=2, seed=82)

    # Distant glowing arena pit arch, torches & sandy combat floor inside tunnel (`y=82..97`)
    for y in range(83, 98):
        for x in range(47, 81):
            dx_c = abs(x - 63.5)
            # Inner arched pit opening (`dx_c <= 13`)
            arch_r = (dx_c / 13.5) ** 2 + ((max(0, 89 - y)) / 7.5) ** 2
            if arch_r <= 1.0:
                if y >= 93:
                    # Lit dusty combat pit sand floor
                    grit = _hnoise(x, y, 560)
                    cv.p(x, y, C("cha", 4 if grit > 150 else 3))
                elif y >= 89:
                    cv.p(x, y, C("red", 2 if dx_c < 8 else 1))
                else:
                    cv.p(x, y, C("ink", 1))
            elif dx_c <= 15.5:
                cv.p(x, y, C("kuro", 2 if y % 3 == 0 else 1))  # inner arch masonry
    # Twin distant pit torches inside arena arch
    for tx in (55, 72):
        cv.p(tx, 89, C("aka", 7))
        cv.p(tx, 90, C("red", 4))
        cv.vline(tx, 91, 93, C("kuro", 2))
    # Cyan floodlight lamps mounted inside upper corners of tunnel
    cv.rect(46, 82, 48, 84, C("teal", 4))
    cv.p(47, 83, C("white", 6))
    cv.rect(79, 82, 81, 84, C("teal", 4))
    cv.p(80, 83, C("white", 6))

    # Raised Spiked Rebar Portcullis Grate (`y=71..83`)
    cv.hline(44, 83, 73, C("steel", 3))
    cv.hline(44, 83, 79, C("steel", 4))
    for gx in range(46, 83, 4):
        cv.vline(gx, 71, 82, C("steel", 4))
        cv.vline(gx + 1, 71, 81, C("kuro", 1))
        # Wicked downward iron spike tip
        cv.p(gx, 83, C("white", 5))
        cv.p(gx, 84, C("steel", 5))

    # Steel diamond-plate entrance threshold ramp (`x=42..85, y=98..107`)
    for y in range(98, 108):
        inset = (y - 98) // 3
        for x in range(43 - inset, 85 + inset):
            if y in (98, 107) or x in (43 - inset, 84 + inset):
                cv.p(x, y, C("kuro", 0))
            else:
                tread = (x + y) % 4 == 0
                cv.p(x, y, C("steel", 4 if tread else 2))
    cv.hline(45, 82, 106, C("yellow", 3))
    for sx in range(47, 82, 4):
        cv.rect(sx, 106, sx + 1, 106, C("kuro", 0))

    # ------------------------------------------------------------------
    # D. Signboard (`signSlot`: dx=2, dy=3, w=4, h=1 -> x=32..95, y=48..63)
    #    Pictogram: Crossed Sawblades & Horned Skull (ZERO text/letters!)
    # ------------------------------------------------------------------
    cv.rect(32, 48, 95, 63, C("kuro", 0))
    cv.rect(33, 49, 94, 62, C("steel", 2))
    cv.hline(33, 94, 49, C("steel", 5))
    cv.vline(33, 49, 62, C("steel", 4))
    cv.hline(34, 93, 62, C("cha", 2))
    cv.rect(35, 51, 92, 60, C("ink", 0))
    # Neon cyan rad-glow corner brackets inside sign frame
    for bx, sx_d in ((36, 1), (91, -1)):
        cv.hline(bx, bx + sx_d * 3, 51, C("teal", 4))
        cv.vline(bx, 51, 53, C("teal", 5))
        cv.hline(bx, bx + sx_d * 3, 60, C("aka", 5))
        cv.vline(bx, 58, 60, C("aka", 4))

    # Left & Right Circular Buzzsaw Blades (`cx=46, cy=55.5` and `cx=81, cy=55.5`)
    for scx in (46, 81):
        cv.disc(scx, 55.5, 4.6, C("steel", 3))
        cv.disc(scx, 55.5, 3.3, C("steel", 5))
        # Jagged sawblade teeth around circumference (8 cardinal/diagonal teeth)
        for tx, ty in (
            (0, -5), (4, -4), (5, 0), (4, 4),
            (0, 5), (-4, 4), (-5, 0), (-4, -4),
        ):
            cv.p(scx + tx, 55 + (1 if ty > 0 else 0) + ty // 1, C("white", 6 if ty <= 0 else 4))
        # Rust/blood edge stain + center arbor hole
        cv.p(scx + 3, 53, C("aka", 4))
        cv.p(scx - 3, 58, C("aka", 3))
        cv.rect(scx - 1, 55, scx, 56, C("ink", 0))

    # Crossed steel saw-shafts behind central skull (`x=51..76`)
    cv.line(50, 59, 77, 52, C("steel", 4))
    cv.line(50, 52, 77, 59, C("steel", 4))
    cv.line(51, 58, 76, 52, C("white", 5))

    # Central Horned Gladiator Skull (`cx=63..64, y=50..60`)
    # Sweeping bull horns (`x=53..74`)
    for dx, dy, col in (
        (-5, -3, C("cha", 5)), (-6, -3, C("cha", 6)), (-8, -4, C("cha", 6)),
        (-9, -5, C("cha", 7)), (-10, -4, C("cha", 5)), (-7, -2, C("cha", 4)),
        (6, -3, C("cha", 5)), (7, -3, C("cha", 6)), (9, -4, C("cha", 6)),
        (10, -5, C("cha", 7)), (11, -4, C("cha", 5)), (8, -2, C("cha", 4)),
    ):
        cv.p(63 + dx, 55 + dy, col)
    # Skull cranium (`x=59..68, y=50..57`) & jaw (`x=60..67, y=58..60`)
    cv.rect(59, 51, 68, 56, C("coolwhite", 4))
    cv.hline(60, 67, 50, C("white", 6))
    cv.hline(60, 67, 51, C("white", 5))
    cv.rect(60, 57, 67, 59, C("coolwhite", 3))
    cv.hline(61, 66, 60, C("concrete", 3))
    # Fierce dark eye sockets with red ember glints + nasal + jaw teeth
    cv.rect(60, 53, 62, 55, C("ink", 0))
    cv.rect(65, 53, 67, 55, C("ink", 0))
    cv.p(61, 54, C("red", 5))
    cv.p(66, 54, C("red", 5))
    cv.rect(63, 56, 64, 57, C("ink", 0))
    for jx in (61, 63, 65):
        cv.vline(jx, 59, 60, C("ink", 0))

    # ------------------------------------------------------------------
    # E. Twin Flaming Oil-Drum Braziers Flanking the Arena Entrance
    # ------------------------------------------------------------------
    _draw_flaming_brazier_drum(cv, 26, 90)
    _draw_flaming_brazier_drum(cv, 90, 90)

    return cv


# ===========================================================================
# 2. wl-f18-bld-railcar-diner-shack.png (8x5 tiles = 128x80px)
#    Retrofitted Derelict Subway/Train-Car Settlement Diner — riveted
#    stainless/rusted railcar hull on timber blocks, rooftop exhaust fan,
#    neon Coffee-Mug & Burger/Fork Pictogram Sign (`signSlot`: dx=2, dy=0, w=4, h=1),
#    striped scrap awning.
# ===========================================================================


def _draw_timber_crib(cv: Canvas, x0: int, y0: int, w: int = 12) -> None:
    """Stacked creosote railroad-tie timber blocks under railcar chassis."""
    x1 = x0 + w - 1
    cv.rect(x0, y0, x1, y0 + 6, C("darkwood", 0))
    # Top cross-ties (end-grain squares)
    for tx in range(x0 + 1, x1 - 1, 4):
        cv.rect(tx, y0 + 1, tx + 2, y0 + 2, C("cedar", 3))
        cv.p(tx, y0 + 1, C("cedar", 4))
    # Bottom longitudinal sleeper beam
    cv.hline(x0 + 1, x1 - 1, y0 + 4, C("wood", 4))
    cv.hline(x0 + 1, x1 - 1, y0 + 5, C("wood", 2))


def build_railcar_diner_shack() -> Canvas:
    cv = Canvas(128, 80)
    draw_wasteland_shadow(cv, 6, 72, 122, 78)

    # ------------------------------------------------------------------
    # A. Undercarriage Chassis & Timber Railroad-Tie Crib Blocks (y=67..76)
    # ------------------------------------------------------------------
    cv.rect(10, 67, 117, 71, C("kuro", 0))
    cv.hline(11, 116, 68, C("kuro", 2))
    cv.hline(11, 116, 69, C("cha", 2))
    # Remnant rusted bogie wheel discs tucked under chassis
    for wx in (29, 98):
        cv.disc(wx, 72, 3.8, C("kuro", 0))
        cv.disc(wx, 72, 2.5, C("cha", 2))
        cv.p(wx, 72, C("steel", 4))
    for bx in (11, 35, 81, 105):
        _draw_timber_crib(cv, bx, 70, w=12)

    # ------------------------------------------------------------------
    # B. 3/4 Barrel-Vaulted Corrugated Stainless & Rusted Railcar Roof (y=16..36)
    # ------------------------------------------------------------------
    for y in range(16, 37):
        t = (y - 16) / 20.0
        # Rounded streamliner end-taper at top and bottom of barrel vault
        end_inset = int(round((1.0 - math.sin(min(1.0, t * 1.35) * math.pi * 0.5)) * 6))
        xa, xb = 6 + end_inset, 121 - end_inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 16:
                cv.p(x, y, C("steel", 0))
                continue
            # Curved end-cap hoods (`x < xa + 6` or `x > xb - 6`)
            if x < xa + 5 or x > xb - 5:
                cv.p(x, y, C("steel", 4 if y < 24 else 2))
                continue
            # Longitudinal fluted stainless roof ribs every 3px
            rib = (y - 16) % 3
            if y <= 20:
                base = 6 if rib == 1 else 5
            elif y <= 26:
                base = 5 if rib == 0 else 4
            elif y <= 31:
                base = 4 if rib == 0 else 3
            else:
                base = 2 if rib == 2 else 3
            # Riveted cross-seams every 20px
            if (x - 12) % 20 == 0:
                base = max(1, base - 1)
            elif (x - 12) % 20 == 1 and y % 2 == 0:
                base = min(6, base + 1)
            # Oxidized rust streaks & bolted repair plates on roof
            nh = _hnoise(x, y, 502)
            in_patch_l = (43 <= x <= 55 and 22 <= y <= 30)
            in_patch_r = (81 <= x <= 93 and 25 <= y <= 33)
            if in_patch_l or in_patch_r:
                px0, py0, px1, py1 = (43, 22, 55, 30) if in_patch_l else (81, 25, 93, 33)
                if x in (px0, px1) or y in (py0, py1):
                    cv.p(x, y, C("cha", 1))
                elif (x in (px0 + 1, px1 - 1)) and (y in (py0 + 1, py1 - 1)):
                    cv.p(x, y, C("steel", 5))  # corner repair rivets
                else:
                    cv.p(x, y, C("aka" if rib == 0 else "cha", 4 if nh > 90 else 3))
            elif nh < 28 or (nh < 65 and ((x - 49) ** 2 + (y - 26) ** 2 < 68)):
                cv.p(x, y, C("cha", 3 if nh & 1 else 2))
            else:
                cv.p(x, y, C("steel" if (x + y) % 2 == 0 else "ibushi", base))

    # Left Rooftop Kitchen Grease-Hood Exhaust Fan & Stovepipe (`x=12..29, y=7..29`)
    cv.rect(16, 15, 29, 27, C("steel", 0))
    draw_riveted_plate(cv, 16, 15, 29, 27, ramp="steel", base=3, seed=91)
    cv.disc(22.5, 21.0, 4.2, C("kuro", 0))
    cv.disc(22.5, 21.0, 3.2, C("kuro", 2))
    # 4-blade fan rotor
    for dx, dy in ((-2, -1), (-1, -2), (2, 1), (1, 2), (-2, 1), (2, -1)):
        cv.p(22 + dx, 21 + dy, C("steel", 5))
    cv.p(22, 21, C("white", 5))
    # Bent grease flue pipe rising on left (`x=11..15, y=6..23`)
    cv.rect(11, 8, 15, 23, C("kuro", 0))
    cv.vline(12, 9, 22, C("steel", 4))
    cv.vline(13, 9, 22, C("cha", 3))
    cv.hline(10, 16, 7, C("steel", 5))
    cv.hline(11, 15, 6, C("kuro", 1))

    # Right Rooftop Salvaged Water Barrel & Jury-Rigged Antenna (`x=98..115, y=10..28`)
    cv.rect(99, 17, 111, 27, C("navy", 0))
    for y in range(18, 27):
        for x in range(100, 111):
            stripe = x in (103, 107)
            cv.p(x, y, C("steel", 4) if stripe else C("blue", 4 if y < 22 else 2))
    cv.hline(111, 114, 24, C("steel", 4))
    cv.vline(114, 24, 34, C("steel", 3))
    # Radio / TV aerial mast
    cv.vline(114, 7, 19, C("steel", 4))
    cv.hline(111, 117, 9, C("steel", 5))
    cv.hline(112, 116, 12, C("steel", 5))

    # Angle-iron rooftop mounting struts under neon marquee (`x=36, 63, 91`, `y=14..18`)
    for sx in (37, 63, 64, 90):
        cv.vline(sx, 14, 18, C("kuro", 0))
        cv.p(sx, 18, C("steel", 5))

    # ------------------------------------------------------------------
    # C. Rooftop Neon Marquee (`signSlot`: dx=2, dy=0, w=4, h=1 -> x=32..95, y=0..15)
    #    Pictogram: Steaming Coffee-Mug, Diner Burger & Stainless Fork (ZERO text!)
    # ------------------------------------------------------------------
    cv.rect(32, 1, 95, 15, C("kuro", 0))
    cv.rect(33, 2, 94, 14, C("steel", 2))
    cv.hline(33, 94, 2, C("steel", 5))
    cv.hline(34, 93, 14, C("cha", 2))
    cv.rect(35, 3, 92, 13, C("ink", 0))
    # Glowing cyan neon corner border brackets
    for bx, d in ((36, 1), (91, -1)):
        cv.hline(bx, bx + d * 4, 4, C("teal", 5))
        cv.vline(bx, 4, 7, C("teal", 4))
        cv.hline(bx, bx + d * 4, 12, C("teal", 4))
        cv.vline(bx, 10, 12, C("teal", 3))

    # 1) Left Pictogram (`x=41..53, y=4..12`): Steaming Cyan/Enamel Coffee Mug
    cv.p(44, 4, C("teal", 5))
    cv.p(45, 5, C("white", 5))
    cv.p(48, 4, C("teal", 5))
    cv.p(49, 5, C("white", 5))
    cv.rect(42, 6, 50, 12, C("teal", 4))
    cv.rect(43, 7, 49, 11, C("white", 5))
    cv.hline(43, 49, 6, C("cha", 2))  # dark roast coffee surface
    cv.vline(43, 7, 11, C("white", 6))  # specular highlight
    cv.hline(43, 49, 12, C("teal", 3))
    # Mug D-handle (`x=51..52, y=7..10`)
    cv.hline(51, 52, 7, C("white", 5))
    cv.vline(52, 8, 9, C("teal", 4))
    cv.hline(51, 52, 10, C("teal", 3))

    # 2) Center Pictogram (`x=57..71, y=4..12`): Wasteland Diner Burger
    # Sesame top bun (`y=4..7`)
    cv.hline(60, 68, 4, C("cha", 6))
    cv.hline(58, 70, 5, C("cha", 6))
    cv.hline(57, 71, 6, C("cha", 5))
    for sx, sy in ((61, 4), (65, 4), (59, 5), (63, 5), (68, 5)):
        cv.p(sx, sy, C("white", 6))  # sesame seeds
    # Crisp emerald lettuce ruffle (`y=7..8`)
    for lx in range(57, 72):
        cv.p(lx, 7, C("green", 5 if lx % 2 == 0 else 3))
    # Melted tang cheese + seared burger patty (`y=8..10`)
    cv.hline(58, 70, 8, C("aka", 6))
    cv.p(62, 9, C("aka", 6))
    cv.p(63, 9, C("aka", 7))
    cv.hline(57, 71, 9, C("cha", 2))
    cv.hline(58, 70, 10, C("cha", 3))
    cv.p(62, 9, C("aka", 6))
    # Bottom bun (`y=11..12`)
    cv.hline(58, 70, 11, C("cha", 6))
    cv.hline(59, 69, 12, C("cha", 4))

    # 3) Right Pictogram (`x=76..88, y=4..12`): Upright Diner Fork & Knife
    # 3-tine stainless fork (`x=77..81`)
    for fx in (77, 79, 81):
        cv.vline(fx, 4, 7, C("white", 6 if fx == 77 else 5))
    cv.hline(77, 81, 7, C("steel", 5))
    cv.vline(79, 8, 9, C("steel", 4))
    cv.rect(78, 10, 80, 12, C("aka", 5))
    cv.vline(78, 10, 12, C("aka", 6))
    # Diner steak knife (`x=84..86`)
    cv.vline(85, 4, 8, C("white", 6))
    cv.vline(86, 5, 8, C("steel", 4))
    cv.vline(85, 9, 12, C("aka", 5))
    cv.vline(86, 9, 12, C("aka", 3))

    # ------------------------------------------------------------------
    # D. Riveted Stainless & Rusted Railcar Hull (x=6..121, y=35..68)
    # ------------------------------------------------------------------
    cv.rect(6, 35, 121, 68, C("kuro", 0))
    for y in range(36, 68):
        for x in range(7, 121):
            # Rounded cab end-pillars (`x=7..12` and `x=115..120`)
            if x <= 12 or x >= 115:
                shade = 4 if x <= 10 else 2
                if 50 <= y <= 55:
                    cv.p(x, y, C("aka", 4 if x <= 10 else 3))
                else:
                    cv.p(x, y, C("steel", shade))
                continue
            # Faded transit belt-stripe (`y=59..61`): salvaged metro blue + oxide red
            if 59 <= y <= 61:
                if _hnoise(x, y, 601) < 55:
                    cv.p(x, y, C("cha", 3))
                elif y == 59:
                    cv.p(x, y, C("aka", 5))
                else:
                    cv.p(x, y, C("blue", 3 if y == 60 else 2))
            # Lower fluted stainless skirt (`y=62..67`)
            elif y >= 62:
                flute = (y - 62) % 2
                nh = _hnoise(x, y, 603)
                if nh < 65 or (y >= 66 and nh < 120):
                    cv.p(x, y, C("cha" if flute else "aka", 3))
                else:
                    cv.p(x, y, C("steel", 5 if flute == 0 else 3))
            else:
                # Upper brushed stainless window band (`y=36..58`)
                panel_seam = (x - 13) % 16 == 0
                if panel_seam:
                    cv.p(x, y, C("steel", 1))
                else:
                    cv.p(x, y, C("ibushi", 5 if (x + y) % 7 != 0 else 4))

    # Cab end-door windows & grab-iron ladders on left/right noses
    for ex in (8, 116):
        cv.rect(ex, 40, ex + 3, 48, C("glass", 1))
        cv.p(ex + 1, 41, C("glass", 4))
    for ly in range(38, 66, 4):
        cv.hline(7, 9, ly, C("steel", 5))
        cv.hline(118, 120, ly, C("steel", 4))

    # ------------------------------------------------------------------
    # E. Striped Scrap Awning Over Service Counter & Door (`x=14..113, y=36..46`)
    # ------------------------------------------------------------------
    for y in range(36, 46):
        dy = y - 36
        xa = 15 - dy // 3
        xb = 112 + dy // 3
        for x in range(xa, xb + 1):
            if y == 36:
                cv.p(x, y, C("kuro", 1))
                continue
            # Salvaged corrugated tin repair patch on awning (`x=56..68`)
            if 56 <= x <= 68 and 38 <= y <= 43:
                cv.p(x, y, C("ibushi", 5 if (x % 2 == 0) else 3))
                continue
            stripe = ((x + (9 - dy) // 2) // 4) % 2
            if stripe == 0:
                sh = 4 if dy < 5 else (3 if dy < 8 else 2)
                cv.p(x, y, C("aka" if dy < 7 else "red", sh))
            else:
                sh = 4 if dy < 5 else (3 if dy < 8 else 1)
                cv.p(x, y, C("coolwhite", sh))
    # Jagged scalloped valance & deep awning cast shadow (`y=46..48`)
    for x in range(13, 115):
        if (x // 4) % 2 == 0:
            cv.p(x, 46, C("red" if ((x // 4) % 4 == 0) else "coolwhite", 1))
        cv.p(x, 47, C("kuro", 0))
    cv.darken_rect(14, 48, 113, 49, steps=2)
    # Warm string bulbs hanging under awning (`y=47..48`)
    for lx in range(19, 111, 10):
        cv.p(lx, 47, C("aka", 7))
        cv.p(lx, 48, C("teal" if lx % 20 == 9 else "orange", 5))

    # ------------------------------------------------------------------
    # F. Left Pass-Through Diner Counter (`x=17..45`), Center Subway Doors
    #    (`dx=3..4 -> x=48..79`), and Right Dining Booth Windows (`x=82..111`)
    # ------------------------------------------------------------------
    # 1) Left Open Pass-Through Kitchen Window + External Counter & Stools
    cv.rect(17, 49, 45, 61, C("kuro", 0))
    cv.rect(18, 50, 44, 59, C("orange", 3))
    cv.rect(19, 51, 43, 58, C("orange", 4))
    cv.hline(19, 43, 50, C("white", 5))  # bright kitchen hood strip light
    cv.hline(19, 29, 55, C("cha", 2))    # back spice/bottle shelf
    cv.hline(36, 43, 56, C("kuro", 2))   # flat-top grill surface
    cv.hline(37, 42, 55, C("aka", 6))    # sizzling burger patties on grill
    # Hanging cast-iron skillet + cleaver on overhead pot rack (`x=37..42, y=51..53`)
    cv.disc(38, 52.5, 1.4, C("kuro", 1))
    cv.rect(41, 51, 42, 53, C("steel", 5))
    # Condiment bottles & Chef Silhouette inside kitchen window
    for bx, bcol in ((20, C("red", 4)), (23, C("teal", 4)), (26, C("green", 4))):
        cv.vline(bx, 53, 54, bcol)
    cv.rect(30, 53, 34, 58, C("coolwhite", 5))  # diner cook apron silhouette
    cv.rect(31, 51, 33, 52, C("orange", 5))
    cv.hline(31, 33, 50, C("white", 6))         # paper diner chef cap
    # Stainless steel external counter shelf (`x=16..46, y=60..62`)
    cv.hline(16, 46, 60, C("white", 5))
    cv.hline(16, 46, 61, C("steel", 3))
    cv.hline(17, 45, 62, C("kuro", 0))
    # Two welded rebar diner stools in front of counter (`x=22`, `x=37`)
    for sx in (22, 37):
        cv.rect(sx - 2, 65, sx + 2, 66, C("red", 4))
        cv.hline(sx - 2, sx + 2, 65, C("aka", 6))
        cv.vline(sx, 67, 74, C("steel", 3))
        cv.hline(sx - 2, sx + 2, 74, C("kuro", 1))

    # 2) Centered South Sliding Subway Pocket Doors (`x=50..77, y=48..69` -> `dx=3..4`)
    cv.rect(49, 48, 78, 68, C("kuro", 0))
    draw_riveted_plate(cv, 50, 49, 62, 67, ramp="steel", base=3, seed=31)
    draw_riveted_plate(cv, 65, 49, 77, 67, ramp="steel", base=3, seed=32)
    # Dark rubber center pocket-door seam & open center gap (`x=63..64`)
    cv.rect(63, 49, 64, 67, C("kuro", 0))
    # Warm lit diner upper door windows (`y=51..58`)
    for dx0, dx1 in ((53, 59), (68, 74)):
        cv.rect(dx0, 51, dx1, 58, C("kuro", 0))
        cv.rect(dx0 + 1, 52, dx1 - 1, 57, C("orange", 5))
        cv.p(dx0 + 1, 52, C("white", 6))
        cv.hline(dx0 + 1, dx1 - 1, 56, C("aka", 4))
    # Push-bars & kick-plates
    cv.hline(52, 61, 61, C("white", 5))
    cv.hline(66, 75, 61, C("white", 5))
    draw_hazard_chevrons(cv, 51, 65, 61, 66, period=4)
    draw_hazard_chevrons(cv, 66, 65, 76, 66, period=4)
    # Salvaged wood-pallet & steel entry steps (`x=48..79, y=69..76`)
    cv.rect(48, 69, 79, 76, C("darkwood", 0))
    for sy, col in ((70, C("steel", 4)), (72, C("cedar", 4)), (74, C("cedar", 3))):
        cv.hline(49, 78, sy, col)
        cv.hline(49, 78, sy + 1, C("wood", 2))

    # 3) Right Panoramic Rounded Subway Booth Windows (`x=82..95` & `x=98..111`, `y=49..59`)
    for wx0, wx1 in ((82, 95), (98, 111)):
        cv.rect(wx0, 49, wx1, 58, C("steel", 4))
        cv.rect(wx0 + 1, 50, wx1 - 1, 57, C("glass", 1))
        # Warm booth tabletop lamp + red vinyl seatbacks inside
        cv.rect(wx0 + 2, 55, wx0 + 5, 56, C("red", 3))
        cv.rect(wx1 - 5, 55, wx1 - 2, 56, C("red", 3))
        mx = (wx0 + wx1) // 2
        cv.hline(mx - 1, mx + 1, 53, C("teal", 5))
        cv.p(mx, 54, C("white", 6))
        # Diagonal glass reflection
        cv.line(wx0 + 2, 55, wx0 + 6, 51, C("glass", 5))

    return cv


# ===========================================================================
# 3. wl-f18-bld-rad-medbay-clinic.png (6x6 tiles = 96x96px)
#    Prefab Hazmat & Radiation Medbay Building — weathered white/slate modular
#    bunker roof with air-scrubber unit, yellow/dark decon stripes,
#    Emerald Medical Cross (`green[3..4]`, ZERO red cross!) & Radiation/Heartbeat
#    Pictogram (`signSlot`: dx=1, dy=3, w=4, h=1).
# ===========================================================================


def _draw_emerald_cross(cv: Canvas, cx: int, cy: int, arm_len: int = 5, arm_half_w: int = 1) -> None:
    """Strict Geneva-safe Emerald/Teal Medical Cross (`green[1..5]`, ZERO red!)."""
    # Outer dark emerald bevel
    cv.rect(cx - arm_half_w - 1, cy - arm_len - 1, cx + arm_half_w + 1, cy + arm_len + 1, C("green", 1))
    cv.rect(cx - arm_len - 1, cy - arm_half_w - 1, cx + arm_len + 1, cy + arm_half_w + 1, C("green", 1))
    # Main emerald body (`green[3..4]`)
    cv.rect(cx - arm_half_w, cy - arm_len, cx + arm_half_w, cy + arm_len, C("green", 3))
    cv.rect(cx - arm_len, cy - arm_half_w, cx + arm_len, cy + arm_half_w, C("green", 3))
    # Brighter emerald upper/left arms (`green[4..5]`)
    cv.rect(cx - arm_half_w, cy - arm_len, cx, cy, C("green", 4))
    cv.rect(cx - arm_len, cy - arm_half_w, cx, cy, C("green", 4))
    cv.hline(cx - arm_half_w, cx + arm_half_w, cy - arm_len, C("green", 5))
    cv.hline(cx - arm_len, cx - arm_half_w - 1, cy - arm_half_w, C("green", 5))
    cv.p(cx, cy, C("teal", 5))


def build_rad_medbay_clinic() -> Canvas:
    cv = Canvas(96, 96)
    draw_wasteland_shadow(cv, 5, 86, 91, 93)

    # ------------------------------------------------------------------
    # A. 3/4 Weathered White/Slate Modular Bunker Roof (`x=6..89, y=5..44`)
    # ------------------------------------------------------------------
    for y in range(5, 45):
        # Perspective taper on north-receding modular bunker roof (`y=5..20`)
        taper = max(0, (21 - y) // 2)
        xa, xb = 6 + taper, 89 - taper
        for x in range(xa, xb + 1):
            # Outer chamfered steel parapet contour
            if y == 5 or x in (xa, xb):
                cv.p(x, y, C("tile", 0))
            elif y in (6, 7) or x in (xa + 1, xb - 1):
                cv.p(x, y, C("coolwhite", 4 if y == 6 else 3))
            elif y >= 41:
                # South roof cornice overhang
                if y == 41:
                    cv.p(x, y, C("white", 5))
                elif y == 42:
                    cv.p(x, y, C("coolwhite", 3))
                elif y == 43:
                    cv.p(x, y, C("tile", 2))
                else:
                    cv.p(x, y, C("tile", 0))
            else:
                # Recessed slate-white modular roof deck (`y=8..40`)
                seam_x = (x - 48) % 18 == 0
                seam_y = y in (8, 24, 40)
                nh = _hnoise(x, y, 701)
                if seam_x or seam_y:
                    cv.p(x, y, C("tile", 2))
                elif nh < 28:
                    cv.p(x, y, C("concrete", 3))  # fallout ash stain
                elif nh > 225:
                    cv.p(x, y, C("coolwhite", 4))
                else:
                    cv.p(x, y, C("coolwhite", 3 if y < 25 else 2))

    # Painted Rooftop Med-Evac Helipad Ring + Emerald Cross (`cx=27, cy=25`)
    cv.disc(27, 25, 10.5, C("tile", 2))
    cv.disc(27, 25, 9.2, C("coolwhite", 4))
    cv.disc(27, 25, 7.8, C("coolwhite", 3))
    _draw_emerald_cross(cv, 27, 25, arm_len=5, arm_half_w=1)

    # Rooftop HEPA Air-Scrubber & Positive-Pressure Filtration Rig (`x=46..82, y=8..37`)
    cv.darken_rect(47, 16, 83, 38, steps=1)
    # Main gunmetal blower manifold box (`x=47..67, y=12..33`)
    draw_riveted_plate(cv, 47, 12, 67, 33, ramp="steel", base=3, seed=710)
    # Dark intake louver slats (`x=50..60, y=16..29`)
    cv.rect(50, 16, 60, 29, C("kuro", 0))
    for ly in range(17, 29, 2):
        cv.hline(51, 59, ly, C("steel", 3))
    # Glowing cyan HEPA pressure status gauge (`x=62..65, y=16..21`)
    cv.rect(62, 16, 65, 21, C("ink", 0))
    cv.rect(63, 17, 64, 19, C("teal", 5))
    cv.p(63, 20, C("green", 4))
    # Twin emerald-teal cylindrical HEPA scrubber canisters (`x=69..81, y=10..33`)
    for cy0 in (10, 22):
        cv.rect(69, cy0, 81, cy0 + 9, C("teal", 0))
        for y in range(cy0 + 1, cy0 + 9):
            sh = 4 if y <= cy0 + 3 else (3 if y <= cy0 + 6 else 1)
            cv.hline(70, 80, y, C("teal", sh))
        cv.vline(73, cy0 + 1, cy0 + 8, C("steel", 4))
        cv.vline(77, cy0 + 1, cy0 + 8, C("steel", 4))
        cv.hline(67, 69, cy0 + 4, C("steel", 4))
    # Heavy ribbed decon duct plunging into roof collar (`x=54..59, y=33..39`)
    cv.rect(53, 33, 60, 39, C("kuro", 0))
    for dy in range(34, 39):
        cv.hline(54, 59, dy, C("steel", 4 if dy % 2 == 0 else 2))

    # ------------------------------------------------------------------
    # B. Prefab Hazmat Modular Bunker Facade (`x=6..89, y=45..87`)
    # ------------------------------------------------------------------
    cv.rect(6, 45, 89, 87, C("tile", 0))
    for y in range(45, 87):
        for x in range(7, 89):
            # Armored chamfered corner pilasters (`x=7..12` and `x=83..88`)
            if x <= 12 or x >= 83:
                cv.p(x, y, C("tile", 3 if x in (8, 9, 84, 85) else 2))
                continue
            # Modular panel seams (`x=28, 67`, `y=65`)
            if x in (28, 67) or y == 65:
                cv.p(x, y, C("tile", 1))
                continue
            nh = _hnoise(x, y, 733)
            # Subtle fallout weathering & rust drip under roof cornice
            if y <= 46:
                cv.p(x, y, C("tile", 1))
            elif nh < 24 and y > 76:
                cv.p(x, y, C("cha", 3))
            elif nh < 45:
                cv.p(x, y, C("coolwhite", 2))
            else:
                cv.p(x, y, C("coolwhite", 4 if y < 64 else 3))

    # Lower decon hazard stripe skirt across left & right wings (`y=82..85`)
    draw_hazard_chevrons(cv, 13, 82, 28, 85, period=6)
    draw_hazard_chevrons(cv, 67, 82, 82, 85, period=6)

    # ------------------------------------------------------------------
    # C. Signboard (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63)
    #    Pictogram: Emerald Medical Cross (`green[3..4]`, ZERO red!) +
    #    Cyan/Mint Heartbeat ECG Wave + Trefoil Radiation Emblem (ZERO text!)
    # ------------------------------------------------------------------
    cv.rect(16, 48, 79, 63, C("tile", 0))
    cv.rect(17, 49, 78, 62, C("steel", 3))
    cv.hline(17, 78, 49, C("white", 5))
    cv.hline(18, 77, 62, C("tile", 1))
    cv.rect(19, 50, 76, 61, C("ink", 0))
    # Subtle diagnostic grid lines inside screen
    for gx in range(37, 62, 6):
        cv.vline(gx, 51, 60, C("teal", 0))
    cv.hline(36, 62, 56, C("teal", 1))

    # 1) Left (`x=21..34, y=50..61`): Sterile White Badge + Bold EMERALD Medical Cross
    cv.rect(22, 51, 32, 60, C("coolwhite", 4))
    cv.hline(23, 31, 50, C("white", 5))
    cv.hline(23, 31, 61, C("coolwhite", 2))
    cv.vline(21, 52, 59, C("white", 5))
    cv.vline(33, 52, 59, C("coolwhite", 2))
    _draw_emerald_cross(cv, 27, 55, arm_len=4, arm_half_w=1)

    # 2) Center (`x=36..61, y=51..60`): Continuous Cyan/Emerald ECG Heartbeat Pulse
    ecg_nodes = [
        (36, 56), (39, 56), (40, 55), (41, 56), (42, 58),
        (45, 51), (47, 60), (49, 56), (51, 54), (52, 56),
        (54, 56), (55, 58), (57, 52), (59, 59), (60, 56), (62, 56),
    ]
    for (ax, ay), (bx, by) in zip(ecg_nodes, ecg_nodes[1:]):
        cv.line(ax, ay + 1, bx, by + 1, C("green", 2))
    for (ax, ay), (bx, by) in zip(ecg_nodes, ecg_nodes[1:]):
        peak = min(ay, by) <= 53
        cv.line(ax, ay, bx, by, C("foliage", 6) if peak else C("teal", 5))
    cv.p(45, 51, C("white", 6))
    cv.p(57, 52, C("white", 6))

    # 3) Right (`x=64..74, y=50..60`): Crisp 3-Blade Radiation Trefoil Emblem
    cv.disc(69, 55.5, 5.0, C("teal", 2))
    cv.disc(69, 55.5, 4.1, C("ink", 0))
    # 3 crisp radiation fan blades: top-left, top-right, bottom
    for bx, by, bcol in (
        (-3, -3, C("teal", 5)), (-2, -3, C("yellow", 4)), (-3, -2, C("teal", 5)), (-2, -2, C("teal", 4)), (-1, -2, C("teal", 4)), (-2, -1, C("teal", 3)),
        (3, -3, C("teal", 5)), (2, -3, C("yellow", 4)), (3, -2, C("teal", 5)), (2, -2, C("teal", 4)), (1, -2, C("teal", 4)), (2, -1, C("teal", 3)),
        (-1, 2, C("teal", 4)), (0, 2, C("teal", 5)), (1, 2, C("teal", 4)), (-2, 3, C("teal", 3)), (-1, 3, C("teal", 5)), (0, 3, C("yellow", 4)), (1, 3, C("teal", 5)), (2, 3, C("teal", 3)),
    ):
        cv.p(69 + bx, 55 + by, bcol)
    cv.rect(68, 54, 70, 56, C("ink", 0))
    cv.p(69, 55, C("white", 6))

    # ------------------------------------------------------------------
    # D. Centered South Sealed Decon Airlock Door (`dx=2..3 -> x=32..63`)
    # ------------------------------------------------------------------
    # Hazard chevron portal frame (`x=29..66, y=65..88`)
    cv.rect(29, 65, 66, 88, C("kuro", 0))
    draw_hazard_chevrons(cv, 30, 66, 65, 69, period=6)
    cv.vline(30, 70, 87, C("yellow", 3))
    cv.vline(65, 70, 87, C("yellow", 3))
    for hy in range(71, 87, 4):
        cv.rect(30, hy, 31, hy + 1, C("kuro", 0))
        cv.rect(64, hy, 65, hy + 1, C("kuro", 0))

    # Double sliding hazmat airlock doors (`x=32..47` & `x=48..63`, `y=70..87`)
    draw_riveted_plate(cv, 32, 70, 47, 87, ramp="coolwhite", base=3, seed=741)
    draw_riveted_plate(cv, 48, 70, 63, 87, ramp="coolwhite", base=3, seed=742)
    cv.vline(47, 70, 87, C("kuro", 0))
    cv.vline(48, 70, 87, C("steel", 1))
    # Twin cyan decon mist portholes (`cx=39.5` & `cx=55.5`, `cy=76.5`)
    for pcx in (39.5, 55.5):
        cv.disc(pcx, 76.5, 3.6, C("steel", 1))
        cv.disc(pcx, 76.5, 2.5, C("teal", 4))
        cv.p(int(pcx) - 1, 75, C("white", 6))
        cv.p(int(pcx) + 1, 77, C("foliage", 5))
    # Central locking wheel / airlock latch (`cx=47..48, cy=81`)
    cv.disc(47.5, 81, 2.3, C("steel", 1))
    cv.disc(47.5, 81, 1.4, C("white", 5))

    # Grated steel decon footbath ramp (`x=30..65, y=88..92`)
    cv.rect(30, 88, 65, 92, C("kuro", 0))
    for rx in range(32, 64, 2):
        cv.vline(rx, 89, 91, C("steel", 4 if rx % 4 == 0 else 2))
        cv.p(rx + 1, 90, C("teal", 2))  # decon disinfectant tray gleam

    # ------------------------------------------------------------------
    # E. Left Bio-Tank Window + Oxygen Tanks & Right Decon Shower Station
    # ------------------------------------------------------------------
    # Left frosted bio-window (`x=14..26, y=67..77`) + strapped emerald O2 cylinders
    cv.rect(14, 67, 26, 76, C("steel", 1))
    cv.rect(15, 68, 25, 75, C("glass", 2))
    cv.rect(17, 69, 21, 74, C("foliage", 4))  # glowing rad-scrubber tank inside
    cv.vline(18, 69, 73, C("teal", 5))
    cv.p(16, 69, C("white", 6))
    # Chained medical oxygen & decon gas cylinders (`x=13..23, y=76..87`)
    for tx, tramp in ((14, "green"), (19, "teal")):
        cv.rect(tx, 77, tx + 3, 87, C(tramp, 0))
        cv.vline(tx + 1, 78, 86, C(tramp, 4))
        cv.vline(tx + 2, 78, 86, C(tramp, 3))
        cv.hline(tx + 1, tx + 2, 76, C("steel", 5))
    cv.hline(13, 23, 82, C("steel", 4))  # retaining chain

    # Right Outdoor Emergency Decon Shower & Emerald First-Aid Locker (`x=69..85`)
    # Exposed decon shower pipe + yellow spray head (`x=77..83, y=66..87`)
    cv.vline(81, 67, 86, C("steel", 4))
    cv.vline(82, 67, 86, C("steel", 2))
    cv.hline(76, 81, 67, C("steel", 4))
    cv.hline(75, 78, 68, C("yellow", 4))  # decon shower bell
    cv.hline(74, 79, 69, C("teal", 4))
    # Pull-rod & valve wheel
    cv.vline(79, 68, 76, C("steel", 5))
    cv.rect(80, 77, 82, 79, C("yellow", 4))
    # Wall-mounted sterile medkit box (`x=69..75, y=72..79`) with tiny EMERALD `+`
    cv.rect(69, 72, 75, 79, C("tile", 1))
    cv.rect(70, 73, 74, 78, C("white", 5))
    cv.hline(71, 73, 75, C("green", 3))
    cv.vline(72, 74, 76, C("green", 4))

    return cv


# ===========================================================================
# 4. wl-f18-bld-hydro-greenhouse-dome.png (7x6 tiles = 112x96px)
#    Patched Geodesic Glass-and-Scrap Survivor Greenhouse — 3/4 faceted
#    glass/steel frame revealing lush green crop beds & UV grow-lamps inside,
#    rooftop water tank, Sprout-Leaf & Water-Drop Pictogram (`signSlot`: dx=2, dy=3, w=3, h=1).
# ===========================================================================


def _draw_crop_bed(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int) -> None:
    """Lush hydroponic green crops + purple/cyan UV grow-lamp bar inside glass."""
    # Overhead glowing UV grow-lamp tube (`pink[4..5]` + `blue[4..5]`)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("pink", 4))
    cv.hline(x0 + 2, x1 - 2, y0 + 2, C("white", 6))
    # Dark interior glass shadow backdrop
    cv.rect(x0, y0 + 3, x1, y1, C("glass", 1))
    # Clustered lush green foliage rows (`y1 - 8 .. y1 - 2`)
    for y in range(max(y0 + 4, y1 - 8), y1 - 1):
        for x in range(x0 + 1, x1):
            h = _hnoise(x, y, seed)
            lobe = ((x // 3) + (y // 2)) % 3
            if y == y1 - 8 and h < 95:
                continue
            if h > 232 and y >= y1 - 5:
                cv.p(x, y, C("aka", 5))  # ripe hydroponic tomato
            elif lobe == 0:
                cv.p(x, y, C("green", 5 if y <= y1 - 6 else 4))
            elif lobe == 1:
                cv.p(x, y, C("lawn", 4 if h > 120 else 3))
            else:
                cv.p(x, y, C("foliage", 5 if h > 150 else 3))
    # Galvanized hydroponic nutrient trough (`y1 - 1 .. y1`)
    cv.hline(x0, x1, y1 - 1, C("steel", 4))
    cv.hline(x0, x1, y1, C("teal", 3))


def build_hydro_greenhouse_dome() -> Canvas:
    cv = Canvas(112, 96)
    draw_wasteland_shadow(cv, 6, 86, 106, 93)

    # ------------------------------------------------------------------
    # A. 3/4 Faceted Geodesic Glass-and-Steel Greenhouse Dome (`x=8..103, y=8..52`)
    # ------------------------------------------------------------------
    cx_g, cy_g = 55.5, 52.0
    rx_g, ry_g = 48.0, 43.0

    for y in range(8, 53):
        for x in range(7, 105):
            nx = (x - cx_g) / rx_g
            ny = (y - cy_g) / ry_g
            # Octagonal-faceted dome profile (L2 + L-infinity blend for crisp geodesic facets)
            r_oct = 0.78 * math.sqrt(nx * nx + ny * ny) + 0.22 * max(abs(nx), abs(ny))
            if r_oct > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            lit = -0.52 * nx - 0.48 * ny + 0.70 * nz

            # Outer steel rib contour
            if r_oct > 0.945 or y == 52:
                cv.p(x, y, C("steel", 0))
                continue

            # Faceted geodesic mullions (4 meridian ribs + 3 horizontal purlin rings + diagonals)
            lon = math.atan2(nx, max(0.15, nz))
            lat = math.acos(min(1.0, max(-1.0, -ny)))
            u = lat / 0.42
            v = (lon + 1.55) / 0.44
            du = abs(u - round(u))
            dv = abs(v - round(v))
            diag = abs((u % 1.0) - (v % 1.0)) < 0.08

            if du < 0.08 or dv < 0.075 or diag:
                if du < 0.045 and dv < 0.045:
                    cv.p(x, y, C("white", 5))
                else:
                    cv.p(x, y, C("steel", 5 if lit > 0.42 else (3 if lit > 0.15 else 1)))
                continue

            cell_r = int(u)
            cell_c = int(v)
            # Survivor scrap repairs on select broken glass facets
            if (cell_r == 1 and cell_c == 2) or (cell_r == 2 and cell_c == 5):
                # Corrugated tin & rusted iron patch
                wave = (x + cell_r) % 3
                if cell_r == 2:
                    cv.p(x, y, C("aka" if wave == 0 else "cha", 4 if lit > 0.25 else 3))
                else:
                    cv.p(x, y, C("ibushi", 5 if wave == 0 else 3))
                continue

            # Translucent faceted greenhouse glass revealing UV lamps & lush canopy!
            spec = ((x + y * 2) % 17 in (0, 1)) and lit > 0.30
            if spec:
                cv.p(x, y, C("white", 6) if (x + y) % 2 == 0 else C("glass", 6))
            elif cell_r >= 2 and y >= 31:
                # Lush tall greenhouse foliage & UV glow visible through lower dome panes
                if y in (32, 33) and (cell_c in (1, 3, 4)):
                    cv.p(x, y, C("pink", 4 if x % 2 == 0 else 3))
                else:
                    h = _hnoise(x, y, 804)
                    if h > 165:
                        cv.p(x, y, C("green", 4 if lit > 0.2 else 3))
                    elif h > 85:
                        cv.p(x, y, C("foliage", 4 if lit > 0.25 else 2))
                    else:
                        cv.p(x, y, C("glass", 3 if lit > 0.3 else 2))
            else:
                g_idx = 5 if lit > 0.52 else (4 if lit > 0.28 else (3 if lit > 0.08 else 2))
                cv.p(x, y, C("glass", g_idx))

    # Left Roof Vent Louver (`x=14..27, y=15..25`)
    draw_riveted_plate(cv, 14, 15, 27, 25, ramp="steel", base=3, seed=811)
    for vy in (18, 20, 22):
        cv.hline(16, 25, vy, C("kuro", 0))
        cv.hline(16, 25, vy - 1, C("teal", 3))

    # Right Rooftop Gravity Water Tank & Copper Drip-Feed Pipe (`x=74..101, y=5..31`)
    # Rusted steel support trestle legs
    cv.vline(76, 22, 32, C("cha", 2))
    cv.vline(98, 22, 34, C("cha", 2))
    cv.line(76, 29, 98, 23, C("steel", 2))
    # Cylindrical riveted water tank (`x=74..100, y=6..23`)
    cv.rect(74, 7, 100, 23, C("tile", 0))
    for y in range(8, 23):
        for x in range(75, 100):
            dx = x - 75
            sh = 5 if dx < 6 else (4 if dx < 14 else (3 if dx < 20 else 2))
            if y in (12, 18):
                cv.p(x, y, C("kuro", 2 if dx < 12 else 1))  # iron tank hoops
            elif _hnoise(x, y, 815) < 35:
                cv.p(x, y, C("cha", 3))
            else:
                cv.p(x, y, C("tile", sh))
    cv.ellipse(87, 7, 12.5, 2.5, C("tile", 5))
    cv.rect(85, 4, 89, 6, C("steel", 4))
    # Glowing cyan water-level sight glass (`x=81..82, y=9..21`)
    cv.vline(81, 9, 21, C("kuro", 0))
    cv.vline(82, 9, 13, C("glass", 2))
    cv.vline(82, 14, 21, C("teal", 5))
    # Copper/steel gravity irrigation pipe feeding into greenhouse roof (`x=60..75, y=20..27`)
    cv.hline(61, 74, 21, C("cha", 5))
    cv.hline(61, 74, 22, C("cha", 3))
    cv.vline(61, 21, 26, C("cha", 5))
    cv.vline(62, 22, 26, C("cha", 3))
    cv.rect(59, 26, 64, 28, C("steel", 4))  # flanged roof inlet collar
    cv.hline(59, 64, 28, C("kuro", 1))

    # ------------------------------------------------------------------
    # B. Lower Glazed Side Wings + Concrete/Rust Planter Knee-Wall (`y=52..87`)
    # ------------------------------------------------------------------
    cv.rect(8, 52, 103, 87, C("steel", 0))
    # Left (`x=10..32`) & Right (`x=79..101`) glazed crop bays (`y=53..74`)
    _draw_crop_bed(cv, 10, 53, 32, 74, seed=821)
    _draw_crop_bed(cv, 79, 53, 101, 74, seed=822)
    # Vertical steel mullions & diagonal glass glints over side crop bays
    for mx in (17, 25, 86, 94):
        cv.vline(mx, 53, 74, C("steel", 3))
        cv.vline(mx + 1, 53, 74, C("kuro", 1))
    cv.line(11, 68, 16, 58, C("white", 6))
    cv.line(80, 68, 85, 58, C("white", 6))
    # Patched plywood/tin pane on lower-right bay (`x=95..101, y=64..74`)
    fill_corrugated_v(cv, 95, 64, 101, 74, ramp="ibushi", base_idx=3, rust_prob=50, seed=829)

    # Concrete & Rusted-Steel Knee-Wall Foundation (`y=75..87`)
    draw_riveted_plate(cv, 8, 75, 34, 87, ramp="concrete", base=2, seed=831)
    draw_riveted_plate(cv, 77, 75, 103, 87, ramp="concrete", base=2, seed=832)

    # Exterior Rainwater Catch-Barrel (`x=10..19, y=75..88`) & Sprout Crate (`x=91..102`)
    cv.rect(10, 76, 18, 88, C("navy", 0))
    for y in range(77, 88):
        cv.hline(11, 17, y, C("blue", 4 if y in (78, 83) else 3))
    cv.vline(12, 77, 87, C("blue", 5))
    cv.vline(9, 52, 77, C("steel", 3))  # gutter downspout feeding rain barrel
    # Wooden planter crate with fresh green shoots on right (`x=90..102, y=79..88`)
    cv.rect(90, 81, 102, 88, C("darkwood", 0))
    cv.rect(91, 82, 101, 87, C("cedar", 3))
    cv.hline(91, 101, 84, C("wood", 2))
    for sx in range(92, 101, 2):
        cv.vline(sx, 78, 81, C("green", 4))
        cv.p(sx - 1, 79, C("lawn", 5))

    # ------------------------------------------------------------------
    # C. Signboard (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Pictogram: Lush Twin-Leaf Hydroponic Sprout & Pure Water-Drop (ZERO text!)
    # ------------------------------------------------------------------
    cv.rect(32, 48, 79, 63, C("steel", 0))
    cv.rect(33, 49, 78, 62, C("steel", 3))
    cv.hline(33, 78, 49, C("steel", 5))
    cv.hline(34, 77, 62, C("cha", 3))
    cv.rect(35, 50, 76, 61, C("ink", 0))
    for rx, ry in ((34, 50), (77, 50), (34, 61), (77, 61)):
        cv.p(rx, ry, C("cha", 5))  # copper rivets

    # 1) Left Pictogram (`x=39..55, y=51..60`): Twin-Leaf Hydroponic Sprout
    # Terracotta/soil hydro pod base (`x=44..50, y=59..60`)
    cv.hline(44, 50, 59, C("cha", 5))
    cv.hline(45, 49, 60, C("cha", 3))
    # Central stem (`x=47, y=54..58`)
    cv.vline(47, 54, 58, C("green", 4))
    cv.p(47, 53, C("green", 5))
    # Left plump leaf (`x=40..46, y=52..56`)
    for lx, ly, lcol in (
        (41, 52, C("green", 5)), (42, 52, C("green", 5)), (43, 52, C("green", 4)),
        (40, 53, C("green", 5)), (41, 53, C("foliage", 6)), (42, 53, C("green", 4)),
        (43, 53, C("green", 4)), (44, 53, C("green", 3)),
        (41, 54, C("green", 4)), (42, 54, C("green", 4)), (43, 54, C("foliage", 5)),
        (44, 54, C("green", 3)), (45, 54, C("green", 3)),
        (43, 55, C("green", 3)), (44, 55, C("green", 3)), (45, 55, C("green", 4)), (46, 55, C("green", 3)),
    ):
        cv.p(lx, ly, lcol)
    # Right plump leaf (`x=48..54, y=51..55`)
    for lx, ly, lcol in (
        (51, 51, C("green", 5)), (52, 51, C("green", 5)), (53, 51, C("green", 4)),
        (49, 52, C("green", 4)), (50, 52, C("green", 5)), (51, 52, C("foliage", 6)),
        (52, 52, C("green", 4)), (53, 52, C("green", 4)), (54, 52, C("green", 3)),
        (49, 53, C("green", 4)), (50, 53, C("foliage", 5)), (51, 53, C("green", 4)),
        (52, 53, C("green", 3)), (53, 53, C("green", 3)),
        (48, 54, C("green", 3)), (49, 54, C("green", 3)), (50, 54, C("green", 2)),
    ):
        cv.p(lx, ly, lcol)

    # 2) Right Pictogram (`x=60..71, y=51..60`): Crisp Cyan/Blue Water Droplet
    drop_rows = [
        (65, 65, 51, C("glass", 6)),
        (64, 66, 52, C("glass", 5)),
        (63, 67, 53, C("glass", 5)),
        (62, 68, 54, C("glass", 4)),
        (61, 69, 55, C("glass", 4)),
        (61, 69, 56, C("blue", 4)),
        (61, 69, 57, C("blue", 3)),
        (62, 68, 58, C("blue", 3)),
        (63, 67, 59, C("teal", 4)),
        (64, 66, 60, C("teal", 5)),
    ]
    for xa, xb, dy, dcol in drop_rows:
        cv.hline(xa, xb, dy, dcol)
    # Specular curved highlight on upper-left of droplet
    cv.p(63, 54, C("white", 6))
    cv.p(62, 55, C("white", 6))
    cv.p(62, 56, C("glass", 6))

    # ------------------------------------------------------------------
    # D. South Protruding Greenhouse Airlock Vestibule (`x=33..78, y=64..89`)
    #    Aligned cleanly with `dx=2..3` (`x=32..63`)
    # ------------------------------------------------------------------
    draw_riveted_plate(cv, 33, 64, 78, 88, ramp="steel", base=3, seed=845)
    # Double Glazed Greenhouse Airlock Doors (`x=37..54` & `x=55..72`, `y=66..87`)
    cv.rect(36, 66, 73, 87, C("kuro", 0))
    for dx0, dx1 in ((37, 54), (55, 72)):
        cv.rect(dx0, 67, dx1, 86, C("steel", 3))
        cv.hline(dx0, dx1, 67, C("steel", 5))
        # Glazed upper window showing UV grow-bar & clustered green crops inside
        cv.rect(dx0 + 2, 69, dx1 - 2, 78, C("glass", 2))
        cv.hline(dx0 + 3, dx1 - 3, 70, C("pink", 4))
        for py in range(73, 78):
            for px in range(dx0 + 3, dx1 - 2):
                h = _hnoise(px, py, 860)
                if py == 73 and h < 110:
                    continue
                cv.p(px, py, C("green", 5 if h > 170 else 3) if (px + py) % 2 == 0 else C("foliage", 4))
        # Center mullion & diagonal glass glint
        mx = (dx0 + dx1) // 2
        cv.vline(mx, 69, 78, C("steel", 2))
        cv.line(dx0 + 3, 75, dx0 + 6, 71, C("white", 6))
        cv.rect(dx0 + 2, 80, dx1 - 2, 84, C("ibushi", 2))
        cv.hline(dx0 + 2, dx1 - 2, 80, C("steel", 4))
    # Brass/copper door handles + slatted duckboard threshold ramp (`x=34..75, y=88..92`)
    cv.vline(52, 78, 80, C("cha", 6))
    cv.vline(57, 78, 80, C("cha", 6))
    cv.rect(34, 88, 75, 92, C("darkwood", 0))
    for sy in (89, 91):
        cv.hline(35, 74, sy, C("cedar", 4 if sy == 89 else 3))

    return cv


# ===========================================================================
# 5. wl-f18-bld-corrugated-survivor-shack.png (5x5 tiles = 80x80px)
#    Patched Corrugated-Tin & Tire-Roof Settler Shanty — weighted old tires on
#    slanted tin roof, stovepipe chimney, barred window & riveted scrap door.
# ===========================================================================


def build_corrugated_survivor_shack() -> Canvas:
    cv = Canvas(80, 80)
    draw_wasteland_shadow(cv, 6, 70, 74, 77)

    # ------------------------------------------------------------------
    # A. Cinderblock Plinth & Patched Corrugated/Scrap-Timber Walls (y=41..72)
    # ------------------------------------------------------------------
    # Cracked concrete cinderblock base (`x=8..71, y=68..72`)
    cv.rect(8, 68, 71, 72, C("kuro", 0))
    for bx in range(9, 70, 8):
        cv.rect(bx, 69, min(70, bx + 6), 71, C("concrete", 3 if (bx // 8) % 2 == 0 else 2))
        cv.p(bx + 1, 69, C("concrete", 4))

    # Main shanty wall (`x=9..70, y=41..68`)
    cv.rect(9, 41, 70, 68, C("darkwood", 0))
    # Left section (`x=10..31`): rusted corrugated iron
    fill_corrugated_v(cv, 10, 42, 31, 68, ramp="ibushi", base_idx=3, rust_prob=52, seed=901)
    # Right upper section (`x=49..69, y=42..57`): salvaged horizontal pallet planks
    for y in range(42, 58):
        plank_row = (y - 42) // 4
        for x in range(49, 70):
            if (y - 42) % 4 == 3:
                cv.p(x, y, C("darkwood", 1))
            else:
                sh = 3 + ((plank_row + (x // 9)) % 2)
                cv.p(x, y, C("cedar" if plank_row % 2 == 0 else "wood", sh))
    # Right lower section (`x=49..69, y=58..68`): salvaged blue container corrugated patch
    fill_corrugated_v(cv, 49, 58, 69, 68, ramp="tile", base_idx=3, rust_prob=38, seed=905)

    # Heavy salvaged timber corner posts (`x=9..11` and `x=68..70`)
    for px in (9, 68):
        cv.rect(px, 41, px + 2, 69, C("darkwood", 0))
        cv.vline(px + 1, 42, 68, C("wood", 3))

    # Cast shadow directly under ragged tin roof eaves (`y=41..44`)
    cv.darken_rect(10, 41, 69, 44, steps=2)

    # ------------------------------------------------------------------
    # B. Slanted Patched Corrugated-Tin Roof (`x=5..74, y=9..42`)
    # ------------------------------------------------------------------
    for y in range(9, 42):
        # Perspective slope: slightly narrower at north ridge (`y=9`) than south eaves (`y=41`)
        taper = (41 - y) // 7
        xa, xb = 5 + taper, 74 - taper
        for x in range(xa, xb + 1):
            if y == 9 or x in (xa, xb):
                cv.p(x, y, C("kuro", 0))
                continue
            wave = (x - 5) % 4
            # 4 overlapping salvaged roof sheets with distinct material stories:
            if x < 34 and y < 27:
                # Sheet 1 (top-left): heavily oxidized rusted iron sheet
                sh = 5 if wave == 0 else (4 if wave == 1 else (2 if wave == 2 else 3))
                cv.p(x, y, C("aka" if (x + y) % 3 else "cha", sh))
            elif x >= 34 and y < 25:
                # Sheet 2 (top-right): dark tar-paper & galvanized zinc sheet
                if 48 <= x <= 68 and 12 <= y <= 22:
                    cv.p(x, y, C("asphalt", 3 if (x + y) % 5 == 0 else 2))
                else:
                    sh = 6 if wave == 0 else (4 if wave in (1, 3) else 2)
                    cv.p(x, y, C("ibushi", sh))
            elif x < 42:
                # Sheet 3 (bottom-left): weathered galvanized corrugated tin
                if y == 27:
                    cv.p(x, y, C("kuro", 1))  # sheet overlap shadow
                else:
                    sh = 5 if wave == 0 else (4 if wave == 1 else (2 if wave == 2 else 3))
                    if _hnoise(x, y, 912) < 42:
                        cv.p(x, y, C("cha", 3))
                    else:
                        cv.p(x, y, C("ibushi", sh))
            else:
                # Sheet 4 (bottom-right): faded blue container roof sheet + rust patch
                if y == 25 or x == 42:
                    cv.p(x, y, C("kuro", 1))
                else:
                    sh = 4 if wave == 0 else (3 if wave in (1, 3) else 1)
                    if _hnoise(x, y, 915) < 48:
                        cv.p(x, y, C("aka", 3))
                    else:
                        cv.p(x, y, C("tile", sh))

    # Ragged corrugated drip-edge teeth along south eaves (`y=41..42`)
    for x in range(6, 74):
        wave = (x - 5) % 4
        if wave in (0, 1):
            cv.p(x, 41, C("ibushi", 5 if wave == 0 else 3))
            cv.p(x, 42, C("kuro", 0))
        else:
            cv.p(x, 41, C("kuro", 1))

    # Timber plank batten & 3 Weighted Old Rubber Tires on Roof!
    cv.hline(15, 58, 25, C("wood", 4))
    cv.hline(15, 58, 26, C("darkwood", 1))
    draw_roof_tire(cv, 22, 21, rx=7, ry=4)
    draw_roof_tire(cv, 43, 18, rx=7, ry=4)
    draw_roof_tire(cv, 55, 32, rx=7, ry=4)
    # Cinderblock weight sitting near bottom-left eaves
    draw_riveted_plate(cv, 14, 32, 21, 36, ramp="concrete", base=3, seed=920)

    # ------------------------------------------------------------------
    # C. Jury-Rigged Rusted Stovepipe Chimney (`x=58..67, y=2..22`)
    # ------------------------------------------------------------------
    # Flashed roof collar (`x=58..66, y=19..22`)
    cv.ellipse(62, 20, 4.5, 2.0, C("kuro", 0))
    cv.ellipse(62, 19.5, 3.5, 1.4, C("steel", 3))
    # Segmented iron stovepipe (`x=60..64, y=5..20`)
    cv.rect(60, 5, 64, 20, C("kuro", 0))
    for y in range(6, 20):
        joint = y in (10, 15)
        cv.p(61, y, C("steel", 5 if not joint else 2))
        cv.p(62, y, C("aka" if y > 13 else "steel", 3))
        cv.p(63, y, C("cha" if y > 12 else "kuro", 2))
    # Conical rain-cap (`x=58..66, y=3..5`) + guy-wire + cold ash smoke wisps
    cv.hline(58, 66, 5, C("kuro", 1))
    cv.hline(59, 65, 4, C("steel", 4))
    cv.hline(61, 63, 3, C("white", 5))
    cv.line(60, 11, 52, 20, C("steel", 2))  # guy wire
    for sx, sy, scol in ((63, 1, C("concrete", 4)), (65, 0, C("concrete", 5)), (67, 1, C("concrete", 3))):
        cv.p(sx, sy, scol)

    # ------------------------------------------------------------------
    # D. Barred Window (`x=13..27`), Centered Riveted Scrap Door (`dx=2 -> x=32..47`),
    #    and Exterior Jerrycan / Propane Tank (`x=52..69`)
    # ------------------------------------------------------------------
    # 1) Left Barred Survivor Window (`x=14..27, y=48..59`) + Scrap Tin Shutter
    cv.rect(10, 48, 13, 59, C("kuro", 0))
    fill_corrugated_v(cv, 11, 49, 12, 58, ramp="aka", base_idx=3, rust_prob=80, seed=930)
    cv.rect(14, 48, 27, 59, C("kuro", 0))
    # Warm oil-lantern interior glow
    cv.rect(15, 49, 26, 58, C("orange", 4))
    cv.rect(17, 50, 23, 55, C("aka", 6))
    cv.p(20, 52, C("white", 6))
    # Iron security bars (vertical + horizontal cross-bar)
    cv.hline(15, 26, 53, C("kuro", 1))
    for bx in (17, 20, 23):
        cv.vline(bx, 49, 58, C("kuro", 0))
        cv.vline(bx + 1, 49, 58, C("steel", 3))
    cv.hline(13, 28, 60, C("wood", 4))  # wooden sill

    # 2) Centered South Riveted Scrap Door (`x=31..48, y=46..71` -> `dx=2`)
    # Small corrugated tin rain-hood + warm cage bulb (`y=43..46`)
    cv.hline(30, 49, 44, C("steel", 4))
    cv.hline(29, 50, 45, C("kuro", 1))
    cv.rect(39, 45, 40, 46, C("aka", 7))
    # Heavy patchwork steel door (`x=31..48, y=47..70`)
    cv.rect(31, 47, 48, 70, C("kuro", 0))
    draw_riveted_plate(cv, 32, 48, 47, 59, ramp="steel", base=3, seed=941)
    draw_riveted_plate(cv, 32, 60, 47, 69, ramp="aka", base=3, seed=942)
    # Welded diagonal steel Z-brace + peep-slot + heavy brass padlock latch
    cv.line(33, 59, 46, 49, C("steel", 4))
    cv.line(34, 59, 46, 50, C("kuro", 1))
    cv.rect(37, 52, 42, 54, C("kuro", 0))  # armored peep-slit
    cv.hline(38, 41, 53, C("orange", 5))
    cv.rect(44, 59, 46, 62, C("cha", 6))    # heavy latch & padlock
    cv.p(45, 61, C("kuro", 0))
    # Wooden pallet doorstep (`x=29..50, y=71..75`)
    cv.rect(29, 71, 50, 75, C("darkwood", 0))
    cv.hline(30, 49, 72, C("cedar", 4))
    cv.hline(30, 49, 73, C("wood", 3))
    for px in range(32, 49, 4):
        cv.p(px, 74, C("kuro", 0))

    # 3) Right Wall Louver Vent + Rusted Propane Tank & Blue Water Jerrycan (`x=52..69`)
    draw_riveted_plate(cv, 53, 47, 64, 54, ramp="steel", base=2, seed=951)
    for vy in (49, 51):
        cv.hline(55, 62, vy, C("kuro", 0))
    # Strapped rusted propane cylinder (`x=53..59, y=58..72`)
    cv.rect(53, 60, 59, 72, C("cha", 0))
    for y in range(61, 72):
        cv.hline(54, 58, y, C("aka", 4 if y < 66 else 3))
    cv.vline(55, 61, 71, C("aka", 5))
    cv.rect(55, 58, 57, 60, C("steel", 4))  # valve collar
    cv.hline(52, 60, 66, C("steel", 3))     # wall strap
    # Hanging tin-can perimeter rattle alarm under left eaves (`x=12..15, y=42..46`)
    for cx_can, cy_can in ((12, 44), (15, 45)):
        cv.vline(cx_can, 42, cy_can - 1, C("kuro", 2))
        cv.rect(cx_can, cy_can, cx_can + 1, cy_can + 2, C("ibushi", 5))
    # Nail heads along right pallet planks
    for ny in (43, 47, 51, 55):
        cv.p(51, ny, C("kuro", 1))
        cv.p(66, ny, C("kuro", 1))
    # Blue plastic water jerrycan (`x=61..68, y=63..72`)
    cv.rect(61, 63, 68, 72, C("navy", 0))
    cv.rect(62, 64, 67, 71, C("blue", 3))
    cv.vline(62, 65, 70, C("blue", 4))
    cv.line(63, 66, 66, 70, C("blue", 2))   # molded X-rib on jerrycan
    cv.line(66, 66, 63, 70, C("blue", 2))
    cv.hline(63, 64, 63, C("yellow", 4))    # cap & carry handle
    cv.hline(65, 67, 64, C("navy", 0))

    return cv


# ===========================================================================
# Metadata (`meta_f56.json`) & Verified Staging Pipeline
# ===========================================================================

METADATA_F56 = [
    {
        "id": "wl-f18-bld-thunderdome-arena-gate",
        "name": "황무지 썬더돔 검투장 대문",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "wasteland-ruins",
            "wasteland",
            "building",
            "arena",
            "thunderdome",
            "cage",
            "gladiator",
            "gate",
        ],
        "description": "용접 철근 격자와 녹슨 골함석 패치로 엮은 지오데식 돔 지붕, 불타오르는 드럼통 화로 한 쌍, 뿔 달린 해골·배기관 전리품 장식, 교차 원형 톱날·뿔해골 픽토그램 현판과 쇠창살 성문을 갖춘 황무지 검투장 대문",
    },
    {
        "id": "wl-f18-bld-railcar-diner-shack",
        "name": "폐전철 객차 정착지 다이너",
        "type": "building",
        "w": 8,
        "h": 5,
        "signSlot": {"dx": 2, "dy": 0, "w": 4, "h": 1},
        "tags": [
            "wasteland-ruins",
            "wasteland",
            "building",
            "diner",
            "railcar",
            "subway",
            "restaurant",
            "shack",
        ],
        "description": "침목 각재 받침 위에 얹힌 리벳 스테인리스·산화철 폐전철 객차 동체, 옥상 주방 환풍기와 물탱크, 줄무늬 고철 차양과 야외 스툴 카운터, 네온 커피잔·버거·포크 픽토그램 옥상 간판을 갖춘 정착지 다이너",
    },
    {
        "id": "wl-f18-bld-rad-medbay-clinic",
        "name": "방사능 제독 응급 의무동",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "wasteland-ruins",
            "wasteland",
            "building",
            "medbay",
            "clinic",
            "hazmat",
            "decon",
            "bunker",
        ],
        "description": "옥상 에메랄드 의무 패드와 대형 HEPA 공기정화 스크러버가 설치된 백색·슬레이트 조립식 방호 벙커 지붕, 제독 경고 줄무늬 에어록 이중문과 야외 제독 샤워기, 에메랄드 십자·심전도 파형·방사능 픽토그램 현판을 갖춘 의무동",
    },
    {
        "id": "wl-f18-bld-hydro-greenhouse-dome",
        "name": "수경재배 유리돔 생존자 온실",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "wasteland-ruins",
            "wasteland",
            "building",
            "greenhouse",
            "hydroponics",
            "dome",
            "farm",
            "water",
        ],
        "description": "골함석으로 덧댄 다면체 유리·강철 지오데식 온실 지붕 너머로 보랏빛 UV 생장등과 푸른 수경재배 작물단이 비치고, 옥상 중력식 물탱크와 빗물받이 드럼통, 새싹 잎·물방울 픽토그램 현판을 갖춘 생존자 온실",
    },
    {
        "id": "wl-f18-bld-corrugated-survivor-shack",
        "name": "폐타이어 양철 생존자 판잣집",
        "type": "building",
        "w": 5,
        "h": 5,
        "tags": [
            "wasteland-ruins",
            "wasteland",
            "building",
            "shack",
            "shanty",
            "corrugated",
            "survivor",
            "house",
        ],
        "description": "바람에 날리지 않도록 헌 타이어와 시멘트 블록을 얹은 경사 골함석 패치 지붕, 철사로 고정한 녹슨 연통 굴뚝, 쇠창살 방범창과 리벳 강철문, 외부 프로판통·물통을 갖춘 황무지 정착민 판잣집",
    },
]

BUILDERS = [
    ("wl-f18-bld-thunderdome-arena-gate.png", build_thunderdome_arena_gate, (128, 112)),
    ("wl-f18-bld-railcar-diner-shack.png", build_railcar_diner_shack, (128, 80)),
    ("wl-f18-bld-rad-medbay-clinic.png", build_rad_medbay_clinic, (96, 96)),
    ("wl-f18-bld-hydro-greenhouse-dome.png", build_hydro_greenhouse_dome, (112, 96)),
    ("wl-f18-bld-corrugated-survivor-shack.png", build_corrugated_survivor_shack, (80, 80)),
]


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
        help="Destination path for meta_f56.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f56_wl_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_F56, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_F56)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
