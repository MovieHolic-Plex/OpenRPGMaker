#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F52 — Murim-Wuxia Seamless Indoor Walls & Sect Hall Interiors A
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/murim-wuxia.json (pv=0, av=0, #000000=0, ZERO text/Hanja):

  1. mu-f18-in-wall-sect-vermilion.png       (64x48, 4x3, structure) — Grand Orthodox Sect Hall Indoor Wall (mod-64 seamless, 100% opaque)
  2. mu-f18-in-wall-huizhou-study.png        (64x48, 4x3, structure) — Jiangnan Scholar/Master Study Indoor Wall (mod-64 seamless, 100% opaque)
  3. mu-f18-in-patriarch-tiger-throne.png    (64x64, 4x4, furniture) — Carved Rosewood Sect Leader Grand Chair with White-Tiger Pelt & Dragon Posts
  4. mu-f18-in-landscape-folding-screen.png  (80x48, 5x3, furniture) — 6-Panel Carved Rosewood & Silk Mount Hua Landscape Folding Screen
  5. mu-f18-in-eight-immortals-feast-table.png (64x48, 4x3, furniture) — Square Rosewood Banquet Table & 2 Drum Stools with Roast Duck & Celadon Wine
  6. mu-f18-in-guzheng-zither-table.png      (64x32, 4x2, furniture) — Carved Paulownia & Rosewood 21-String Guzheng Zither with Jade Bridges & Censer
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from PIL import Image


RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden!")
    return (r, g, b, 255)


def hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def load_murim_ramps(
    palette_path: Path,
) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, colors in raw["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))

    # Semantic Murim / Wuxia material aliases mapped 100% to exact murim-wuxia.json colors:
    ramps["rosewood"] = [
        ramps["darkwood"][0],   # 0: deep zitan rosewood contour (#130d13)
        ramps["darkwood"][1],   # 1: carved mortise recess shadow
        ramps["darkwood"][2],   # 2: dark aged rosewood face
        ramps["darkwood"][3],   # 3: polished rosewood mid-dark
        ramps["darkwood"][4],   # 4: rich rosewood rail mid
        ramps["wood"][4],       # 5: warm rosewood 3/4 top plane
        ramps["floorwood"][3],  # 6: sunlit rosewood bevel
        ramps["floorwood"][4],  # 7: satin rosewood edge catchlight
    ]
    ramps["paulownia"] = [
        ramps["darkwood"][0],   # 0: scorched paulownia contour
        ramps["cha"][1],        # 1: deep roasted wood / glaze shadow
        ramps["cha"][2],        # 2: dark honey heartwood
        ramps["cha"][3],        # 3: warm paulownia / duck shadow
        ramps["cha"][4],        # 4: golden paulownia grain mid
        ramps["cha"][5],        # 5: sunlit soundboard / bamboo weave
        ramps["cha"][6],        # 6: warm golden soundboard top
        ramps["cha"][7],        # 7: pale blonde wood / silk string glint
    ]
    ramps["vermilion"] = [
        ramps["darkwood"][0],   # 0: deep cinnabar lacquer contour
        ramps["brick"][1],      # 1: dark vermilion column turn-away
        ramps["brick"][2],      # 2: shaded juchil lacquer
        ramps["brick"][3],      # 3: rich orthodox sect vermilion
        ramps["brick"][4],      # 4: sunlit cinnabar-vermilion shaft
        ramps["brick"][5],      # 5: warm lacquer highlight
        ramps["brick"][6],      # 6: glossy vermilion specular strip
        ramps["aka"][7],        # 7: warm lantern-lit lacquer glint
    ]
    ramps["crimson_silk"] = [
        ramps["maple"][0],      # 0: deep imperial brocade contour
        ramps["maple"][1],      # 1: crimson carpet step-riser shadow
        ramps["maple"][2],      # 2: rich crimson silk fold
        ramps["red"][2],        # 3: crimson carpet / cushion mid
        ramps["red"][3],        # 4: sunlit crimson brocade
        ramps["red"][4],        # 5: bright silk highlight
        ramps["red"][5],        # 6: pale rose silk sheen
    ]
    ramps["gold"] = [
        ramps["orange"][0],     # 0: dark gilded bronze contour
        ramps["orange"][1],     # 1: deep gold-leaf recess
        ramps["orange"][2],     # 2: burnished brass/gold shadow
        ramps["orange"][3],     # 3: rich gilded dougong / dragon relief
        ramps["orange"][4],     # 4: bright imperial gold
        ramps["orange"][5],     # 5: radiant gold-leaf highlight
        ramps["aka"][7],        # 6: warm specular glint
    ]
    ramps["bronze"] = [
        ramps["cha"][0],        # 0: antique bronze contour
        ramps["cha"][1],        # 1: dark patinated bronze shadow
        ramps["cha"][2],        # 2: cast bronze body dark
        ramps["cha"][3],        # 3: antique bronze mid
        ramps["orange"][2],     # 4: warm burnished bronze
        ramps["orange"][3],     # 5: polished bronze rim
        ramps["orange"][4],     # 6: sunlit bronze highlight
        ramps["orange"][5],     # 7: glowing lantern core / glint
    ]
    ramps["huizhou"] = [
        ramps["coolwhite"][0],  # 0: crisp cool fur/paper contour
        ramps["coolwhite"][1],  # 1: deep plaster/fur fold shadow
        ramps["white"][1],      # 2: cool whitewash under-shadow
        ramps["white"][3],      # 3: shaded Huizhou plaster / tiger pelt
        ramps["white"][4],      # 4: clean Jiangnan whitewash mid
        ramps["white"][5],      # 5: sunlit Huizhou plaster / Xuan paper
        ramps["white"][6],      # 6: pure crisp snow-white highlight
    ]
    ramps["bluestone"] = [
        ramps["kuro"][0],       # 0: Jiangnan bluestone contour (#0e141e)
        ramps["stone"][0],      # 1: deep ashlar joint shadow
        ramps["stone"][1],      # 2: dark bluestone riser
        ramps["stone"][2],      # 3: carved bluestone mid-dark
        ramps["stone"][3],      # 4: dressed bluestone face
        ramps["stone"][4],      # 5: 3/4 horizontal bluestone deck
        ramps["stone"][5],      # 6: sunlit bluestone bevel lip
        ramps["stone"][6],      # 7: pale bluestone rim glint
    ]
    ramps["sumi"] = [
        ramps["kuro"][0],       # 0: concentrated pine-soot sumi ink
        ramps["ink"][1],        # 1: dark sumi cliff stroke
        ramps["kuro"][2],       # 2: medium-dark ink wash
        ramps["kuro"][3],       # 3: dry-brush crag shadow
        ramps["kuro"][4],       # 4: mid-tone mountain ink wash
        ramps["kuro"][5],       # 5: misty grey ink wash
        ramps["kuro"][6],       # 6: pale distant cloud-ink wash
        ramps["kuro"][7],       # 7: faint watery ink tint
    ]
    ramps["celadon"] = [
        ramps["teal"][0],       # 0: dark celadon contour
        ramps["midori"][2],     # 1: deep bamboo / celadon shadow
        ramps["midori"][4],     # 2: bamboo shadow on Xuan paper
        ramps["teal"][3],       # 3: Longquan celadon glaze mid
        ramps["teal"][4],       # 4: luminous celadon porcelain
        ramps["teal"][5],       # 5: pale celadon rim highlight
        ramps["midori"][7],     # 6: soft celadon-silk brocade border
    ]
    ramps["jade"] = [
        ramps["foliage"][0],    # 0: deep imperial jade contour
        ramps["foliage"][1],    # 1: dark pine / jade shadow
        ramps["foliage"][2],    # 2: rich pine needle / dark jade
        ramps["foliage"][3],    # 3: carved green jade mid
        ramps["foliage"][4],    # 4: translucent emerald jade
        ramps["foliage"][5],    # 5: bright polished jade bridge
        ramps["foliage"][6],    # 6: jade crystal glint
    ]
    ramps["mist_peak"] = [
        ramps["kawara"][0],     # 0: deep indigo contour
        ramps["kawara"][1],     # 1: dark slate-blue shadow
        ramps["kawara"][2],     # 2: cobalt porcelain / deep peak
        ramps["kawara"][3],     # 3: Mount Hua distant blue-slate
        ramps["kawara"][4],     # 4: misty mountain blue-grey
        ramps["kawara"][5],     # 5: pale azure mountain mist
        ramps["kawara"][6],     # 6: silvery-blue cloud veil
        ramps["kawara"][7],     # 7: bright porcelain / waterfall sheen
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to murim-wuxia.json tuples."""

    def __init__(
        self,
        width: int,
        height: int,
        ramps: dict[str, list[RGBA]],
        allowed_rgb: set[tuple[int, int, int]],
    ) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.allowed_rgb = allowed_rgb
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pget(self, x: int, y: int) -> RGBA:
        if self.in_bounds(x, y):
            return self.buf[y][x]
        return TRANSPARENT

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_w(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            self.buf[y][x % self.w] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_w(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(xa, xb + 1):
            self.buf[y][x % self.w] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def vline_w(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        xw = x % self.w
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][xw] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, wrap_x: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            if wrap_x:
                self.pset_w(cx, cy, col)
            else:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                row[x] = col

    def rect_w(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x % self.w] = col

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.buf[y][x] = col

    def draw_glyph_map(
        self, ox: int, oy: int, rows: list[str], legend: dict[str, RGBA], wrap_x: bool = False
    ) -> None:
        for dy, line_str in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(line_str):
                if ch in (".", " "):
                    continue
                col = legend.get(ch)
                if col is not None:
                    if wrap_x:
                        self.pset_w(ox + dx, y, col)
                    else:
                        self.pset(ox + dx, y, col)

    def assert_locked_invariants(self, require_opaque: bool = False) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    if require_opaque:
                        raise AssertionError(f"Opaque wall violation at ({x},{y})")
                    continue
                if a != 255:
                    raise AssertionError(f"Alpha violation at ({x},{y}): a={a}")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"Pure black violation at ({x},{y})")
                if (r, g, b) not in self.allowed_rgb:
                    raise AssertionError(f"Palette violation at ({x},{y}): {(r, g, b)}")

    def to_image(self, require_opaque: bool = False) -> Image.Image:
        self.assert_locked_invariants(require_opaque=require_opaque)
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img

    def save(self, out_path: Path, also_x4: bool = False, require_opaque: bool = False) -> None:
        img = self.to_image(require_opaque=require_opaque)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4_path = out_path.with_name(out_path.stem + "-x4.png")
            x4.save(x4_path, format="PNG")


# =============================================================================
# 1. mu-f18-in-wall-sect-vermilion.png (64x48, 4x3 — Orthodox Sect Hall Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 top rosewood & gilded dougong bracket tie-beam
#    - y=5..8: Gilded & vermilion stepped dougong frieze over deep rosewood soffit
#    - Seam-straddling cylindrical vermilion juchil column (x=60..63, 0..3)
#    - Flanking carved rosewood fretwork side bays + Xuan-paper circular lattice
#      moon-window (cx=32, cy=21.5) casting crisp swaying bamboo shadows
#    - Carved rosewood & gilded lotus-panel baseboard + bluestone plinth
# =============================================================================
def build_wall_sect_vermilion(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Top Rosewood & Gilded Bracket Beam (y=0..4, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("rosewood", 0))
    for y in (1, 2, 3):
        for x in range(64):
            grain = hnoise(x // 2, y, 17)
            tone = 6 if (y == 2 and grain > 150) else (5 if y >= 2 else 4)
            cv.pset_w(x, y, c("rosewood", tone))
    cv.hline_w(0, 63, 4, c("gold", 4))
    for x in range(64):
        if (x % 8) in (2, 3, 4, 5):
            cv.pset_w(x, 4, c("gold", 5))

    # 16px-periodic gilded bronze dougong saddle cleats across 3/4 top beam (y=1..4)
    for k in range(4):
        bx = k * 16 + 8
        cv.rect_w(bx - 2, 1, bx + 1, 3, c("gold", 3))
        cv.hline_w(bx - 1, bx, 2, c("gold", 5))
        cv.vline_w(bx - 3, 1, 3, c("rosewood", 2))
        cv.vline_w(bx + 2, 1, 3, c("rosewood", 2))

    # --- 1B. Gilded & Vermilion Stepped Dougong Frieze (y=5..8, 16px-periodic) ---
    frieze_rows = [
        "3345543312455421",
        "1234432101244210",
        "0123321000122100",
        "0001100000000000",
    ]
    fr_legend = {
        "0": c("rosewood", 0),
        "1": c("rosewood", 1),
        "2": c("vermilion", 2),
        "3": c("vermilion", 4),
        "4": c("gold", 3),
        "5": c("gold", 5),
    }
    for dy, pat in enumerate(frieze_rows, start=5):
        for x in range(64):
            cv.pset_w(x, dy, fr_legend[pat[x % 16]])

    # --- 1C. Main Hall Wall Bay: Huizhou Plaster & Rosewood Side Fretwork (y=9..34) ---
    for y in range(9, 35):
        for x in range(4, 60):
            n = hnoise(x // 2, y // 2, 41)
            if y == 9:
                col = c("huizhou", 2)
            elif y == 10:
                col = c("huizhou", 4)
            else:
                col = c("huizhou", 5 if n > 75 else 4)
            cv.pset_w(x, y, col)

    # Vertical rosewood framing stiles & narrow lattice side panels (x=5..15 and x=49..58)
    for sx0, sx1 in ((5, 14), (49, 58)):
        cv.rect_w(sx0, 10, sx1, 33, c("rosewood", 1))
        cv.rect_w(sx0 + 1, 11, sx1 - 1, 32, c("huizhou", 4))
        cv.vline_w(sx0, 10, 33, c("rosewood", 0))
        cv.vline_w(sx1, 10, 33, c("rosewood", 0))
        cv.vline_w(sx0 + 1, 10, 33, c("rosewood", 5))
        cv.hline_w(sx0, sx1, 10, c("rosewood", 0))
        cv.hline_w(sx0, sx1, 33, c("rosewood", 0))
        # Delicate orthodox wuxia geometric lattice muntins inside side bays
        for ly in range(12, 32):
            for lx in range(sx0 + 2, sx1 - 1):
                rel_x = lx - (sx0 + 2)
                rel_y = ly - 12
                if rel_y in (4, 9, 14) or rel_x in (2, 5):
                    cv.pset_w(lx, ly, c("rosewood", 4 if (rel_x + rel_y) % 2 == 0 else 2))
                elif rel_y in (1, 18) and rel_x in (1, 4):
                    cv.pset_w(lx, ly, c("gold", 3))
        cv.pset_w(sx0 + 2, 12, c("gold", 4))
        cv.pset_w(sx1 - 2, 12, c("gold", 4))
        cv.pset_w(sx0 + 2, 31, c("gold", 4))
        cv.pset_w(sx1 - 2, 31, c("gold", 4))

    # --- 1D. Xuan-Paper Circular Lattice Moon-Window with Bamboo Shadow (cx=32, cy=21.5) ---
    cx_m, cy_m = 31.5, 21.5
    for y in range(9, 35):
        for x in range(18, 46):
            d = math.hypot(x - cx_m, y - cy_m)
            if 11.4 <= d <= 12.5:
                if x > cx_m and y > cy_m:
                    cv.pset_w(x, y, c("huizhou", 2))
            elif 10.3 <= d < 11.4:
                cv.pset_w(x, y, c("rosewood", 0))
            elif 9.2 <= d < 10.3:
                is_lit = (x - cx_m) + (y - cy_m) < 0.0
                cv.pset_w(x, y, c("rosewood", 6 if is_lit else 3))
            elif 8.4 <= d < 9.2:
                cv.pset_w(x, y, c("gold", 5 if (x + y < 53) else 3))
            elif d < 8.4:
                # Backlit translucent Xuan-paper glow before bamboo & lattice overlay
                glow_d = math.hypot(x - (cx_m - 2.2), y - (cy_m - 2.2))
                paper_idx = 6 if glow_d < 5.5 else (5 if glow_d < 9.2 else 4)
                cv.pset_w(x, y, c("huizhou", paper_idx))

    # Crisp swaying bamboo culm & leaf shadows behind the Xuan paper (within d < 8.3)
    def pset_moon_paper(px: int, py: int, col: RGBA) -> None:
        if math.hypot(px - cx_m, py - cy_m) < 8.25:
            cv.pset_w(px, py, col)

    # Primary & secondary segmented bamboo stalks behind paper
    for step in range(18):
        by = 13 + step
        bx1 = 29 + (step // 5)
        bx2 = 34 - (step // 6)
        pset_moon_paper(bx1, by, c("celadon", 1 if step % 5 != 0 else 0))
        pset_moon_paper(bx1 + 1, by, c("celadon", 2))
        if step >= 3:
            pset_moon_paper(bx2, by, c("celadon", 2))

    # Sharp 3-leaf wuxia bamboo shadow clusters radiating clearly in center window
    bamboo_leaves = [
        (29, 17, -1, -1, 4), (29, 18, -1, 0, 4), (29, 19, -1, 1, 3),
        (30, 22, 1, -1, 4), (30, 22, 1, 0, 4), (30, 23, 1, 1, 3),
        (33, 19, 1, -1, 3), (33, 20, -1, 0, 3), (30, 25, -1, 1, 3),
    ]
    for lx0, ly0, dx_s, dy_s, llen in bamboo_leaves:
        for k in range(1, llen + 1):
            lx = lx0 + dx_s * k
            ly = ly0 + (dy_s * k) // 2
            pset_moon_paper(lx, ly, c("celadon", 1 if k <= 2 else 2))

    # Airy classic 정자문 (井字紋) rosewood lattice muntins leaving center bamboo clear!
    for y in range(13, 31):
        for x in range(23, 41):
            d = math.hypot(x - cx_m, y - cy_m)
            if d >= 8.4:
                continue
            on_cross_v = x in (27, 36)
            on_cross_h = y in (17, 26)
            on_corner_fret = (x in (25, 38) and y in (16, 27)) or (x in (26, 37) and y in (15, 28))
            if on_cross_v or on_cross_h or on_corner_fret:
                cv.pset_w(x, y, c("rosewood", 5 if (x + y) % 3 == 0 else 2))
    for gx_m in (27, 36):
        for gy_m in (17, 26):
            cv.pset_w(gx_m, gy_m, c("gold", 4))

    # --- 1E. Carved Rosewood Dado Rail, Gilded Lotus Baseboard & Bluestone Plinth (y=35..47) ---
    cv.hline_w(0, 63, 35, c("rosewood", 0))
    cv.hline_w(0, 63, 36, c("rosewood", 7))
    cv.hline_w(0, 63, 37, c("rosewood", 2))
    cv.rect_w(4, 38, 59, 43, c("rosewood", 1))
    cv.hline_w(4, 59, 43, c("rosewood", 0))

    # Three recessed cinnabar-vermilion baseboard panels with gilded lotus/cloud motifs
    for px0, px1 in ((6, 20), (24, 39), (43, 57)):
        cv.rect_w(px0, 38, px1, 42, c("rosewood", 3))
        cv.rect_w(px0 + 1, 39, px1 - 1, 41, c("vermilion", 2))
        mcx = (px0 + px1) // 2
        cv.hline_w(mcx - 2, mcx + 2, 40, c("gold", 4))
        cv.pset_w(mcx, 39, c("gold", 5))
        cv.pset_w(mcx, 40, c("gold", 6))
        cv.pset_w(mcx - 3, 40, c("vermilion", 4))
        cv.pset_w(mcx + 3, 40, c("vermilion", 4))

    # Dressed Jiangnan bluestone plinth course (y=44..47, mod-64 seamless)
    cv.hline_w(0, 63, 44, c("bluestone", 6))
    for y in (45, 46):
        for x in range(64):
            if x % 16 == 8:
                cv.pset_w(x, y, c("bluestone", 1))
            elif x % 16 == 9:
                cv.pset_w(x, y, c("bluestone", 5))
            else:
                cv.pset_w(x, y, c("bluestone", 4 if y == 45 else 3))
    cv.hline_w(0, 63, 47, c("bluestone", 0))

    # --- 1F. Seam-Straddling Cylindrical Vermilion Juchil Column (x=60..63, 0..3) ---
    col_xs = (60, 61, 62, 63, 0, 1, 2, 3)
    # Cast shadow onto adjacent wall bay at x=4 and x=59
    cv.vline_w(59, 9, 43, c("rosewood", 0))
    cv.vline_w(4, 9, 43, c("huizhou", 1))

    # Top gilded dougong column capital (y=0..8)
    for idx_c, sx in enumerate(col_xs):
        cv.pset_w(sx, 0, c("rosewood", 0))
        cv.pset_w(sx, 1, c("rosewood", 6 if 1 <= idx_c <= 5 else 3))
        cv.pset_w(sx, 2, c("gold", 5 if 1 <= idx_c <= 4 else 3))
        cv.pset_w(sx, 3, c("rosewood", 5))
        cv.pset_w(sx, 4, c("gold", 6 if 1 <= idx_c <= 4 else 4))
        cv.pset_w(sx, 5, c("vermilion", 5 if 1 <= idx_c <= 4 else 2))
        cv.pset_w(sx, 6, c("gold", 4 if 1 <= idx_c <= 5 else 2))
        cv.pset_w(sx, 7, c("vermilion", 3))
        cv.pset_w(sx, 8, c("rosewood", 0))

    # Cylindrical glossy vermilion juchil shaft (y=9..37) + gilded cloud bands
    shaft_tones = [0, 2, 4, 6, 5, 4, 2, 0]
    gold_tones = [0, 2, 4, 6, 5, 4, 2, 0]
    for y in range(9, 38):
        for idx_c, sx in enumerate(col_xs):
            if y in (10, 11, 34, 35):
                col = c("gold", gold_tones[idx_c])
                if y in (10, 34) and idx_c == 3:
                    col = c("gold", 6)
            elif y in (12, 36):
                col = c("vermilion", 1 if idx_c not in (0, 7) else 0)
            else:
                tone = shaft_tones[idx_c]
                if idx_c == 3 and (y % 7 == 0):
                    tone = 5
                col = c("vermilion", tone)
            cv.pset_w(sx, y, col)

    # Carved octagonal Jiangnan bluestone column drum base (주춧돌, y=38..47)
    base_tones = [0, 3, 5, 7, 6, 5, 3, 0]
    for y in range(38, 48):
        for idx_c, sx in enumerate(col_xs):
            if y in (38, 47):
                col = c("bluestone", 0)
            elif y == 39:
                col = c("bluestone", base_tones[idx_c])
            elif y == 40:
                col = c("gold", 4 if 2 <= idx_c <= 5 else 1)
            elif y in (41, 42):
                lotus_pet = (idx_c + y) % 2 == 0 and 1 <= idx_c <= 6
                col = c("bluestone", 6 if lotus_pet else max(1, base_tones[idx_c] - 1))
            else:
                col = c("bluestone", max(1, base_tones[idx_c] - (1 if y >= 45 else 0)))
            cv.pset_w(sx, y, col)

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 2. mu-f18-in-wall-huizhou-study.png (64x48, 4x3 — Jiangnan Scholar Study Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 top dark-rosewood ceiling beam with jade/gold dovetail keys
#    - y=5..7: Carved rosewood geometric fretwork frieze
#    - Seam-straddling square dark-rosewood pilaster (x=61..63, 0..2)
#    - Crisp Huizhou whitewash field (zero yellow sepia!)
#    - Framed sumi-e mountain, cliff-pine & soaring cranes ink painting (zero Hanja!)
#    - Suspended bronze hexagonal wall lantern with warm silk glow & crimson tassel
# =============================================================================
def build_wall_huizhou_study(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. 3/4 Top Dark-Rosewood Beam & Fretwork Frieze (y=0..7, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("rosewood", 0))
    for y in (1, 2, 3):
        for x in range(64):
            g = hnoise(x // 3, y, 73)
            tone = 6 if (y == 2 and g > 165) else (5 if y == 3 else 3 + (1 if g > 110 else 0))
            cv.pset_w(x, y, c("rosewood", tone))
    cv.hline_w(0, 63, 4, c("rosewood", 7))

    # 16px-periodic inlaid celadon-jade & brass butterfly keys along top beam
    for k in range(4):
        kx = k * 16 + 10
        cv.pset_w(kx - 1, 2, c("gold", 4))
        cv.pset_w(kx, 2, c("celadon", 4))
        cv.pset_w(kx + 1, 2, c("gold", 4))

    # 8px-periodic carved rosewood key-fret (회문) molding strip (y=5..7)
    fret_pat = ["15553513", "15131531", "00000000"]
    fret_map = {
        "0": c("rosewood", 0),
        "1": c("rosewood", 2),
        "3": c("rosewood", 4),
        "5": c("rosewood", 6),
    }
    for dy, pat in enumerate(fret_pat, start=5):
        for x in range(64):
            cv.pset_w(x, dy, fret_map[pat[x % 8]])

    # --- 2B. Crisp Jiangnan Huizhou Whitewash Wall Field (x=3..60, y=8..34) ---
    for y in range(8, 35):
        for x in range(3, 61):
            trowel = hnoise(x // 3, y // 2, 109)
            if y == 8:
                col = c("huizhou", 2)
            elif y == 9:
                col = c("huizhou", 4)
            else:
                col = c("huizhou", 6 if (trowel > 175 and y < 26) else (5 if trowel > 55 else 4))
            # Subtle warm lantern glow wash centered around (50, 19)
            ld = math.hypot(x - 50.0, (y - 19.0) * 1.08)
            if ld <= 4.6:
                col = c("gold", 6)
            elif ld <= 7.8 and (x + y) % 2 == 0:
                col = c("huizhou", 6)
            cv.pset_w(x, y, col)

    # --- 2C. Framed Horizontal Sumi-e Mountain-Pine-Crane Painting (x=7..39, y=10..30) ---
    # 1px bottom-right cast shadow of frame on whitewash
    cv.hline_w(8, 40, 31, c("huizhou", 2))
    cv.vline_w(40, 11, 31, c("huizhou", 2))

    # Carved dark-rosewood mitered outer frame (x=7..39, y=10..30) + brass corner L-brackets
    cv.rect_w(7, 10, 39, 30, c("rosewood", 0))
    cv.rect_w(8, 11, 38, 29, c("rosewood", 4))
    cv.hline_w(8, 38, 11, c("rosewood", 6))
    cv.vline_w(8, 11, 29, c("rosewood", 5))
    for cx_b, cy_b in ((7, 10), (38, 10), (7, 29), (38, 29)):
        cv.rect_w(cx_b, cy_b, cx_b + 1, cy_b + 1, c("gold", 4))

    # Pale celadon-silk brocade mat border (x=9..37, y=12..28) & Xuan-paper field (x=10..36, y=13..27)
    cv.rect_w(9, 12, 37, 28, c("celadon", 6))
    for y in range(13, 28):
        for x in range(10, 37):
            p_tex = hnoise(x, y, 131)
            if y <= 16 and x >= 19:
                cv.pset_w(x, y, c("mist_peak", 7 if y <= 14 else 6))
            else:
                cv.pset_w(x, y, c("huizhou", 6 if (y <= 19 or p_tex > 90) else 5))

    # 1) Distant misty blue-slate Mount Hua peaks on right half (x=23..36, y=15..24)
    dist_crest = {
        23: 21, 24: 19, 25: 18, 26: 16, 27: 15, 28: 16, 29: 18,
        30: 19, 31: 17, 32: 16, 33: 17, 34: 19, 35: 20, 36: 22,
    }
    for x, top_y in dist_crest.items():
        for y in range(top_y, 24):
            dy = y - top_y
            if dy == 0:
                cv.pset_w(x, y, c("mist_peak", 4))
            elif dy <= 2:
                cv.pset_w(x, y, c("mist_peak", 5 if x % 2 == 0 else 6))
            else:
                cv.pset_w(x, y, c("mist_peak", 7))

    # 2) Bold foreground sumi-e craggy cliff peak on left-center (x=10..24, y=14..26)
    fg_crest = {
        10: 21, 11: 19, 12: 18, 13: 16, 14: 14, 15: 14, 16: 15,
        17: 17, 18: 18, 19: 16, 20: 17, 21: 19, 22: 21, 23: 23, 24: 25,
    }
    for x, top_y in fg_crest.items():
        for y in range(top_y, 27):
            dy = y - top_y
            stroke = (x * 3 + y * 2) % 5
            if dy == 0:
                col = c("sumi", 0 if x <= 16 else 1)
            elif x in (16, 17) and 17 <= y <= 24:
                # Silver waterfall ribbon plunging down sumi cliff cleft!
                col = c("huizhou", 6 if x == 16 else 5)
            elif dy <= 3:
                col = c("sumi", 1 if stroke in (0, 1) else 3)
            elif y >= 24:
                col = c("huizhou", 6)  # swirling cloud-sea mist at cliff foot
            else:
                col = c("sumi", 3 if stroke == 0 else (4 if dy < 6 else 5))
            cv.pset_w(x, y, col)

    # 3) Overhanging gnarled scholar's pine branch from left crag (x=11..21, y=18..22)
    cv.line(11, 22, 18, 19, c("sumi", 0), wrap_x=True)
    cv.line(15, 20, 20, 20, c("sumi", 1), wrap_x=True)
    for px_n, py_n in ((16, 18), (17, 18), (18, 18), (19, 19), (20, 19), (21, 19), (14, 19)):
        cv.pset_w(px_n, py_n, c("celadon", 1 if (px_n + py_n) % 2 == 0 else 2))

    # 4) Calm misty river ripples along bottom right + two soaring sumi-and-white cranes (ZERO text!)
    cv.hline_w(24, 34, 26, c("sumi", 6))
    cv.hline_w(27, 32, 25, c("sumi", 7))
    crane_study = [
        "0..0R",
        ".2WW0",
        "..2..",
    ]
    crane_s_map = {
        "0": c("sumi", 0),
        "2": c("sumi", 2),
        "W": c("huizhou", 6),
        "R": c("crimson_silk", 4),
    }
    cv.draw_glyph_map(20, 13, crane_study, crane_s_map, wrap_x=True)
    cv.draw_glyph_map(29, 13, crane_study, crane_s_map, wrap_x=True)

    # --- 2D. Ornate Bronze & Gold Hexagonal Wall Lantern (cx=50, y=11..28) ---
    # Carved rosewood & bronze dragon-scroll wall bracket (x=49..54, y=11..14)
    cv.hline_w(49, 54, 11, c("rosewood", 0))
    cv.hline_w(49, 53, 12, c("bronze", 5))
    cv.pset_w(54, 12, c("rosewood", 2))
    cv.vline_w(54, 11, 15, c("rosewood", 1))
    cv.vline_w(50, 12, 14, c("gold", 4))

    lantern_glyph = [
        "...0550...",
        "..046640..",
        ".02455420.",
        "0134554310",
        ".05777750.",
        ".05766750.",
        ".05777750.",
        ".04677640.",
        ".02455420.",
        "..013310..",
        "...0440...",
        "....RR....",
        "....rr....",
        "....r.....",
    ]
    lan_legend = {
        "0": c("bronze", 0),
        "1": c("bronze", 2),
        "2": c("bronze", 3),
        "3": c("bronze", 4),
        "4": c("gold", 3),
        "5": c("gold", 4),
        "6": c("gold", 5),
        "7": c("gold", 6),
        "R": c("crimson_silk", 4),
        "r": c("crimson_silk", 2),
    }
    cv.draw_glyph_map(45, 14, lantern_glyph, lan_legend, wrap_x=True)

    # --- 2E. Rosewood Dado Molding, Huizhou Scholar Wainscot & Bluestone Plinth (y=35..47) ---
    cv.hline_w(0, 63, 35, c("rosewood", 0))
    cv.hline_w(0, 63, 36, c("rosewood", 6))
    cv.hline_w(0, 63, 37, c("rosewood", 2))
    cv.rect_w(3, 38, 60, 43, c("rosewood", 1))
    cv.hline_w(3, 60, 43, c("rosewood", 0))

    # Three clean Huizhou scholar carved bluestone-and-rosewood wainscot panels
    for wx0, wx1 in ((5, 20), (23, 40), (43, 58)):
        cv.rect_w(wx0, 38, wx1, 42, c("rosewood", 3))
        cv.rect_w(wx0 + 1, 39, wx1 - 1, 41, c("bluestone", 5))
        wcx = (wx0 + wx1) // 2
        cv.hline_w(wcx - 2, wcx + 2, 40, c("rosewood", 4))
        cv.pset_w(wcx, 39, c("celadon", 4))
        cv.pset_w(wcx, 40, c("gold", 4))
        cv.pset_w(wcx, 41, c("celadon", 3))

    # Dressed Jiangnan bluestone plinth course (y=44..47, mod-64 seamless)
    cv.hline_w(0, 63, 44, c("bluestone", 6))
    for y in (45, 46):
        for x in range(64):
            if x % 16 == 0:
                cv.pset_w(x, y, c("bluestone", 1))
            elif x % 16 == 1:
                cv.pset_w(x, y, c("bluestone", 5))
            else:
                cv.pset_w(x, y, c("bluestone", 4 if y == 45 else 3))
    cv.hline_w(0, 63, 47, c("bluestone", 0))

    # --- 2F. Seam-Straddling Square Rosewood Pilaster (x=61..63, 0..2, y=0..47) ---
    pil_xs = (61, 62, 63, 0, 1, 2)
    cv.vline_w(60, 8, 43, c("huizhou", 2))
    cv.vline_w(3, 8, 43, c("huizhou", 2))
    pil_tones = [0, 5, 4, 3, 2, 0]
    for y in range(0, 48):
        for idx_p, sx in enumerate(pil_xs):
            if y in (0, 7, 43, 47):
                col = c("rosewood", 0) if y < 44 else c("bluestone", 0)
            elif y in (1, 2, 3):
                col = c("rosewood", 6 if 1 <= idx_p <= 4 else 2)
            elif y == 4:
                col = c("gold", 5 if 1 <= idx_p <= 4 else 3)
            elif y in (5, 6):
                col = c("rosewood", 4 if 1 <= idx_p <= 4 else 1)
            elif y in (9, 10, 33, 34):
                col = c("gold", [0, 4, 6, 5, 3, 0][idx_p])
            elif y >= 44:
                col = c("bluestone", [0, 5, 6, 5, 3, 0][idx_p])
            else:
                col = c("rosewood", pil_tones[idx_p])
                if idx_p == 2 and (y % 6 == 0):
                    col = c("rosewood", 6)
            cv.pset_w(sx, y, col)

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 3. mu-f18-in-patriarch-tiger-throne.png (64x64, 4x4 — Patriarch Tiger Throne)
#    Carved Rosewood Sect Leader Grand Chair (장문인 백호피 태사의) on stepped
#    bluestone & imperial crimson-carpet dais, backed by twin dragon-head posts:
#    - y=40..62: 2-step chamfered Jiangnan bluestone dais + gold-trimmed red carpet
#    - y=2..44: Twin carved rosewood screen posts topped with golden dragon heads
#    - y=6..25: Stepped carved rosewood crest-back with jade & gold Bagua medallion
#    - y=16..50: Wide Ming-style rosewood throne draped in striped white-tiger pelt
#      with sculpted 3/4 white-tiger head & forepaws cascading over front apron
# =============================================================================
def build_patriarch_tiger_throne(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. 2-Tone Ground Contact Shadow & Stepped Bluestone Dais (x=4..59, y=40..62) ---
    cv.hline(7, 57, 62, c("sumi", 0))
    cv.hline(5, 59, 61, c("bluestone", 0))

    # 3/4 Horizontal Top Platform Deck (y=40..50) + Two Carved Front Risers (y=51..60)
    for y in range(40, 61):
        if y <= 50:
            chamfer = max(0, 46 - y) + 2  # chamfered 3/4 depth from x=10..53 widening to x=6..57
            xa, xb = 4 + chamfer, 59 - chamfer
        elif y <= 55:
            xa, xb = 6, 57
        else:
            xa, xb = 4, 59

        for x in range(xa, xb + 1):
            is_border = x in (xa, xb) or y in (40, 60) or (y == 56 and x in (4, 5, 58, 59))
            if is_border:
                cv.pset(x, y, c("bluestone", 0))
            elif y in (50, 55):
                # Crisp sunlit 3/4 step bullnose bevels
                cv.pset(x, y, c("bluestone", 6 if x < 48 else 5))
            elif y in (51, 56):
                cv.pset(x, y, c("bluestone", 2))
            elif y < 50:
                tile_joint = (x in (16, 47)) or (y == 45 and x not in range(17, 47))
                n = hnoise(x // 2, y // 2, 211)
                cv.pset(x, y, c("bluestone", 3 if tile_joint else (6 if n > 175 else 5)))
            else:
                lotus_carve = (x % 4 in (1, 2)) and y in (53, 58)
                cv.pset(x, y, c("bluestone", 5 if lotus_carve else (4 if x < 44 else 3)))

    # --- 3B. Imperial Crimson & Gold Brocade Carpet Runner Down Dais Center (x=17..46, y=40..60) ---
    for y in range(40, 61):
        for x in range(17, 47):
            if y == 60:
                # Golden silk fringe along bottom carpet hem!
                cv.pset(x, y, c("gold", 5 if x % 2 == 0 else 2))
            elif x in (17, 46):
                cv.pset(x, y, c("crimson_silk", 0))
            elif x in (18, 45):
                cv.pset(x, y, c("gold", 5 if y in (50, 55) else 3))
            elif y in (51, 56):
                cv.pset(x, y, c("crimson_silk", 1))
            elif y in (50, 55):
                cv.pset(x, y, c("crimson_silk", 5))
            else:
                medallion = abs(x - 31.5) + abs(y - 53.0) <= 2.6 or (
                    y in (58,) and abs(x - 31.5) <= 4.5 and x % 2 == 0
                )
                if medallion:
                    cv.pset(x, y, c("gold", 4))
                else:
                    cv.pset(x, y, c("crimson_silk", 4 if y < 50 else 3))

    # --- 3C. Twin Carved Rosewood Screen Posts & Outward Golden Dragon Heads (y=2..45) ---
    for post_x0 in (9, 49):
        for y in range(12, 46):
            for dx in range(6):
                px = post_x0 + dx
                if dx in (0, 5) or y == 45:
                    col = c("rosewood", 0)
                elif y in (13, 14, 26, 27, 43, 44):
                    col = c("gold", [0, 3, 5, 4, 2, 0][dx])
                else:
                    cloud_spiral = ((dx + y) % 5 == 0) and (16 <= y <= 40)
                    col = c("gold", 4) if cloud_spiral else c("rosewood", [0, 5, 6, 4, 2, 0][dx])
                cv.pset(px, y, col)

    # Sculpted Left & Right Outward-Facing Golden Dragon Heads (y=2..13)
    dragon_left = [
        ".....0560...",
        "...0456540..",
        ".045654450..",
        "056530R5430.",
        "04420045640.",
        ".0W0W035430.",
        "..0r2456530.",
        ".0456432340.",
        "..0340.04540",
        ".......03530",
        ".......02420",
    ]
    dragon_legend = {
        "0": c("gold", 0),
        "2": c("gold", 2),
        "3": c("gold", 3),
        "4": c("gold", 4),
        "5": c("gold", 5),
        "6": c("gold", 6),
        "R": c("crimson_silk", 5),
        "r": c("crimson_silk", 3),
        "W": c("huizhou", 6),
    }
    dragon_right = [row[::-1] for row in dragon_left]
    cv.draw_glyph_map(4, 2, dragon_left, dragon_legend)
    cv.draw_glyph_map(48, 2, dragon_right, dragon_legend)

    # --- 3D. Stepped Carved Rosewood Crest-Back & Jade/Gold Bagua Medallion (x=15..48, y=6..28) ---
    for y in range(6, 29):
        step_in = 8 if y <= 8 else (5 if y <= 11 else (2 if y <= 14 else 0))
        xa, xb = 15 + step_in, 48 - step_in
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 6 or (y in (9, 12, 15) and (x <= xa + 2 or x >= xb - 2)):
                cv.pset(x, y, c("rosewood", 0))
            elif y in (7, 10, 13, 16) and (x <= xa + 3 or x >= xb - 3 or y == 7):
                cv.pset(x, y, c("gold", 5 if y == 7 else 4))
            else:
                fret = ((x + y) % 3 == 0) and (x % 2 == 0)
                cv.pset(x, y, c("rosewood", 5 if fret else (4 if y < 16 else 2)))

    # Auspicious Gilded & Jade Octagonal Bagua/Taiji Medallion in Upper Backrest (cx=31.5, cy=12.5)
    for y in range(8, 18):
        for x in range(27, 37):
            d = math.hypot(x - 31.5, y - 12.5)
            if 3.6 <= d <= 4.6:
                cv.pset(x, y, c("gold", 5 if (x + y < 44) else 3))
            elif 2.3 <= d < 3.6:
                cv.pset(x, y, c("rosewood", 1 if (x + y) % 2 == 0 else 5))
            elif d < 2.3:
                # Dual jade-and-white swirling Taiji gem core (ZERO characters!)
                cv.pset(x, y, c("jade", 5) if x <= 31 else c("huizhou", 6))

    # --- 3E. Grand Rosewood Throne Seat, Carved Apron, Cabriole Legs & Footstool (y=25..50) ---
    # 3/4 Horizontal Rosewood Seat Frame (x=14..49, y=30..39)
    cv.rect(14, 30, 49, 39, c("rosewood", 4))
    cv.hline(14, 49, 30, c("rosewood", 0))
    cv.hline(14, 49, 38, c("rosewood", 6))
    cv.hline(14, 49, 39, c("rosewood", 0))

    # Carved Front Apron & Four Heavy Rosewood Legs + Central Footstool (y=39..50)
    for y in range(40, 45):
        for x in range(15, 49):
            if y == 44 or x in (15, 48):
                cv.pset(x, y, c("rosewood", 0))
            elif y == 41 and x % 4 in (1, 2):
                cv.pset(x, y, c("gold", 4))
            else:
                cv.pset(x, y, c("rosewood", 3 if y <= 42 else 1))

    for lx0 in (15, 45):
        for y in range(38, 49):
            cv.vline(lx0, y, y, c("rosewood", 0))
            cv.vline(lx0 + 1, y, y, c("rosewood", 6))
            cv.vline(lx0 + 2, y, y, c("rosewood", 4))
            cv.vline(lx0 + 3, y, y, c("rosewood", 0))
        cv.hline(lx0, lx0 + 3, 48, c("gold", 4))
        cv.hline(lx0, lx0 + 3, 49, c("rosewood", 0))

    # Carved Rosewood Footstool (답교, x=21..42, y=46..50)
    cv.rect(21, 46, 42, 50, c("rosewood", 0))
    cv.hline(22, 41, 47, c("rosewood", 6))
    cv.hline(22, 41, 48, c("gold", 3))
    cv.hline(22, 41, 49, c("rosewood", 2))

    # Sweeping S-Curved Rosewood Horseshoe Armrests (Left x=13..19, Right x=44..50, y=25..38)
    for arm_x0, is_left in ((13, True), (45, False)):
        for y in range(25, 39):
            shift = 0 if y >= 31 else (31 - y) // 2
            ax = arm_x0 + (shift if is_left else -shift)
            cv.pset(ax, y, c("rosewood", 0))
            cv.pset(ax + 1, y, c("rosewood", 7 if y <= 30 else 5))
            cv.pset(ax + 2, y, c("rosewood", 6 if y <= 30 else 4))
            cv.pset(ax + 3, y, c("gold", 4) if y in (26, 33) else c("rosewood", 3))
            cv.pset(ax + 4, y, c("rosewood", 0))

    # --- 3F. Draped White-Tiger Pelt with Sumi Stripes, 3/4 Head & Claws (x=19..44, y=17..50) ---
    for y in range(17, 45):
        widen = 2 if 30 <= y <= 39 else 0
        xa, xb = 21 - widen, 42 + widen
        if y >= 40:
            xa, xb = 23 + (y - 40), 40 - (y - 40)
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 17:
                cv.pset(x, y, c("huizhou", 0))
                continue
            # Bold symmetric white-tiger black-ink stripes across back & seat cushion
            dx_c = abs(x - 31.5)
            stripe = (
                (int(dx_c + y * 0.65) % 5 == 0 and dx_c >= 2.2 and y < 38)
                or (y in (21, 26, 34) and 1.5 <= dx_c <= 4.5)
            )
            if stripe:
                cv.pset(x, y, c("sumi", 0 if dx_c > 4.0 else 2))
            elif 30 <= y <= 37:
                cv.pset(x, y, c("huizhou", 6 if dx_c < 7.5 else 5))
            else:
                cv.pset(x, y, c("huizhou", 5 if y < 27 else 4))

    # Hanging White-Tiger Forepaws on Left & Right of Front Apron + Sculpted 3/4 Tiger Head
    for paw_x in (20, 41):
        cv.rect(paw_x, 39, paw_x + 2, 43, c("huizhou", 5))
        cv.vline(paw_x - 1, 39, 43, c("huizhou", 0))
        cv.vline(paw_x + 3, 39, 43, c("huizhou", 0))
        cv.pset(paw_x, 41, c("sumi", 1))
        cv.pset(paw_x, 44, c("huizhou", 6))
        cv.pset(paw_x + 2, 44, c("huizhou", 6))
        cv.pset(paw_x + 1, 44, c("sumi", 0))

    tiger_head = [
        ".00660..06600.",
        "06P6S6006S6P60",
        "066S66SS66S660",
        ".0S66S00S66S0.",
        ".06J066660J60.",
        "..0665RR5660..",
        "..0W60rr06W0..",
        "...00666600...",
        ".....0000.....",
    ]
    th_legend = {
        "0": c("huizhou", 0),
        "5": c("huizhou", 4),
        "6": c("huizhou", 6),
        "W": c("huizhou", 6),
        "S": c("sumi", 0),
        "J": c("jade", 5),
        "P": c("crimson_silk", 5),
        "R": c("crimson_silk", 4),
        "r": c("sumi", 1),
    }
    cv.draw_glyph_map(25, 39, tiger_head, th_legend)

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 4. mu-f18-in-landscape-folding-screen.png (80x48, 5x3 — 6-Panel Folding Screen)
#    6-Panel Carved Rosewood & Silk Folding Screen (산수화 병풍) painted with
#    misty Mount Hua peaks, cliff pine, waterfall & soaring cranes (ZERO text!):
#    - Authentic 3/4 accordion zigzag geometry across 6 panels (x=4..75, 12px/panel)
#    - Visible 2px 3/4 horizontal rosewood top bevel & brass fold hinges
#    - Panoramic silk landscape across panels 0..5 + carved gilded lotus apron & feet
# =============================================================================
def build_landscape_folding_screen(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(80, 48, ramps, allowed_rgb)
    c = cv.c

    def panel_y_top(x: int) -> int:
        p = (x - 4) // 12
        lx = (x - 4) % 12
        if p % 2 == 0:
            return 4 + (lx * 3) // 11
        return 7 - (lx * 3) // 11

    # --- 4A. Grounded 2-Tone Contact Shadow & Brass-Shod Rosewood Feet (x=3..76, y=38..46) ---
    for x in range(4, 76):
        yb = panel_y_top(x) + 35
        cv.hline(x, min(76, x + 1), yb + 3, c("sumi", 1))
        cv.hline(x, min(76, x + 1), yb + 4, c("sumi", 0))
        lx = (x - 4) % 12
        if lx in (0, 1, 10, 11):
            for fy in range(yb, yb + 4):
                if fy == yb + 3:
                    cv.pset(x, fy, c("rosewood", 0))
                elif fy == yb + 2:
                    cv.pset(x, fy, c("gold", 4 if lx in (1, 10) else 2))
                else:
                    cv.pset(x, fy, c("rosewood", 5 if lx in (1, 10) else 0))

    # --- 4B. Continuous Panoramic Silk Landscape Helper Sampled at Relative (x, ry) ---
    #     ry in 0..21 maps cleanly inside each zigzag panel's Xuan-silk window!
    fg_hua = {
        29: 15, 30: 12, 31: 10, 32: 8, 33: 5, 34: 3, 35: 2, 36: 2, 37: 4,
        38: 7, 39: 9, 40: 6, 41: 4, 42: 3, 43: 5, 44: 8, 45: 11, 46: 13, 47: 16,
    }
    dist_hua = {
        17: 14, 18: 13, 19: 11, 20: 9, 21: 8, 22: 7, 23: 8, 24: 10, 25: 11, 26: 9, 27: 8, 28: 10,
        48: 12, 49: 10, 50: 8, 51: 7, 52: 6, 53: 7, 54: 9, 55: 10, 56: 8, 57: 9,
        58: 11, 59: 13, 60: 14, 61: 12, 62: 11, 63: 12, 64: 14, 65: 15, 66: 13, 67: 12, 68: 13, 69: 15,
    }
    left_crag = {
        5: 11, 6: 10, 7: 9, 8: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 15, 14: 17, 15: 18,
    }
    right_shoal = {
        65: 16, 66: 15, 67: 15, 68: 16, 69: 16, 70: 17, 71: 17, 72: 18, 73: 18, 74: 19,
    }

    def sample_silk_landscape(x: int, ry: int, even_panel: bool) -> RGBA:
        # Smooth pale azure-mist upper sky grading into sunlit Xuan silk (no checkerboard!)
        n = hnoise(x // 2, ry, 307)
        if ry <= 4:
            col = c("mist_peak", 7 if ry <= 2 else 6)
        elif ry <= 8:
            col = c("mist_peak", 7) if x >= 50 else c("huizhou", 6)
        else:
            col = c("huizhou", 6 if (even_panel and ry < 15) or n > 90 else 5)

        # Distant azure-slate Mount Hua mountain range across background
        if x in dist_hua and dist_hua[x] <= ry <= 17:
            dy = ry - dist_hua[x]
            col = c("mist_peak", 3 if dy == 0 else (4 if dy == 1 else (5 if dy <= 3 else 6)))

        # Left crag granite boulder supporting gnarled cliff pine (Panels 0..1)
        if x in left_crag and left_crag[x] <= ry <= 20:
            dy = ry - left_crag[x]
            col = c("sumi", 0 if dy == 0 else (2 if (x + ry) % 3 != 0 else 4))

        # Towering central Mount Hua sword-peaks + silver waterfall (Panels 2..3)
        if x in fg_hua and fg_hua[x] <= ry <= 19:
            dy = ry - fg_hua[x]
            if x in (38, 39) and 8 <= ry <= 17:
                col = c("huizhou", 6) if x == 38 else c("mist_peak", 7)
            elif dy == 0:
                col = c("sumi", 0 if x <= 37 else 1)
            elif dy <= 4:
                axe_stroke = (x * 2 + ry) % 4 == 0
                col = c("sumi", 1 if axe_stroke else (2 if even_panel else 3))
            else:
                col = c("sumi", 3 if (x + ry) % 3 == 0 else 5)

        # Far-right misty pine promontory jutting into cloud-sea (Panel 5)
        if x in right_shoal and right_shoal[x] <= ry <= 19:
            dy = ry - right_shoal[x]
            col = c("sumi", 2 if dy == 0 else 4)

        # Swirling white cloud-sea (운해) drifting across mid-lower valley (ry=16..20)
        wave = int(1.3 * math.sin(x * 0.22))
        if 16 + wave <= ry <= 19 + wave and 13 <= x <= 68:
            col = c("huizhou", 6 if ry <= 17 + wave else 5)
        elif ry >= 20:
            col = c("mist_peak", 6 if (x // 2 + ry) % 2 == 0 else 7)

        return col

    # --- 4C. Render All 6 Accordion-Folded Panels Frame + Silk + Lower Dado (x=4..75) ---
    for p in range(6):
        px0 = 4 + p * 12
        even_p = (p % 2 == 0)
        for lx in range(12):
            x = px0 + lx
            yt = panel_y_top(x)
            is_outer_edge = (p == 0 and lx == 0) or (p == 5 and lx == 11)
            is_fold_stile = lx in (0, 11)

            # 2px 3/4 Top Rosewood Frame Bevel + Gilded Corner Caps (yt..yt+2)
            cv.pset(x, yt, c("rosewood", 0))
            if lx in (0, 1, 10, 11):
                cv.pset(x, yt + 1, c("gold", 5 if even_p else 4))
            else:
                cv.pset(x, yt + 1, c("rosewood", 7 if even_p else 5))
            cv.pset(x, yt + 2, c("rosewood", 4 if even_p else 2))

            # Main Panel Body (yt+3 .. yt+35)
            for dy in range(3, 36):
                y = yt + dy
                if dy == 35 or is_outer_edge:
                    col = c("rosewood", 0)
                elif is_fold_stile:
                    # Brass hinge leaves at dy in (7,8, 16,17, 25,26) along internal fold seams!
                    if dy in (7, 8, 16, 17, 25, 26) and not is_outer_edge:
                        col = c("gold", 5 if lx == 0 else 3)
                    else:
                        col = c("rosewood", 5 if (lx == 0 and even_p) else (2 if lx == 11 else 3))
                elif dy in (3, 28, 29):
                    col = c("rosewood", 4 if even_p else 3)
                elif dy in (4, 27):
                    # Pale celadon-silk brocade mount border above & below painting
                    col = c("celadon", 6 if even_p else 5)
                elif 5 <= dy <= 26:
                    col = sample_silk_landscape(x, dy - 5, even_p)
                else:
                    # Lower carved rosewood & gilded lotus dado plaque (dy=30..34)
                    if dy in (30, 34):
                        col = c("rosewood", 1)
                    elif dy == 32 and 3 <= lx <= 8:
                        col = c("gold", 5 if lx in (5, 6) else (4 if lx in (4, 7) else 2))
                    elif dy in (31, 33) and lx in (5, 6):
                        col = c("gold", 4)
                    else:
                        col = c("rosewood", 3 if even_p else 2)
                cv.pset(x, y, col)

    # --- 4D. Cliffside Pavilion Silhouette, Ancient Pine & Soaring Cranes Across Panels ---
    def pset_silk(x: int, ry: int, col: RGBA) -> None:
        p = (x - 4) // 12
        lx = (x - 4) % 12
        if 0 <= p < 6 and 1 <= lx <= 10 and 0 <= ry <= 21:
            cv.pset(x, panel_y_top(x) + 5 + ry, col)

    # Tiny Wuxia Cliff-Pavilion Eave perched on Mount Hua shoulder (Panel 2, x=29..33, ry=7..10)
    for px_v, py_v, pcol in (
        (31, 7, c("sumi", 0)),
        (30, 8, c("sumi", 0)), (31, 8, c("vermilion", 3)), (32, 8, c("sumi", 0)),
        (29, 9, c("sumi", 1)), (30, 9, c("vermilion", 4)), (31, 9, c("gold", 4)), (32, 9, c("vermilion", 3)), (33, 9, c("sumi", 1)),
        (30, 10, c("vermilion", 2)), (32, 10, c("vermilion", 2)),
    ):
        pset_silk(px_v, py_v, pcol)

    # Twisting ancient pine trunk & emerald-ink needle clusters reaching across Panels 0..1 & 5
    for sx0, sy0, sx1, sy1 in ((9, 10, 14, 6), (14, 6, 22, 7), (13, 8, 20, 11), (71, 15, 67, 12)):
        steps = max(abs(sx1 - sx0), abs(sy1 - sy0))
        for k in range(steps + 1):
            tx = sx0 + (sx1 - sx0) * k // max(1, steps)
            ty = sy0 + (sy1 - sy0) * k // max(1, steps)
            pset_silk(tx, ty, c("sumi", 0))

    pine_pads = [(12, 4, 3), (18, 5, 3), (22, 6, 3), (19, 10, 2), (68, 11, 2)]
    for pcx, pcy, pr in pine_pads:
        for dx in range(-pr, pr + 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= pr:
                    pset_silk(pcx + dx, pcy + dy, c("jade", 2 if dy == 1 else (4 if dx < 0 else 3)))

    # Three crisp soaring white-and-ink cranes against the pale azure sky (Panels 4..5, ZERO text!)
    crane_screen = [
        "0...0R",
        ".2WWW1",
        "..23..",
    ]
    crane_map = {
        "0": c("sumi", 0),
        "1": c("sumi", 1),
        "2": c("sumi", 2),
        "3": c("sumi", 4),
        "W": c("huizhou", 6),
        "R": c("crimson_silk", 4),
    }
    for crx, cry in ((54, 2), (61, 5), (67, 2)):
        for dy_c, row_c in enumerate(crane_screen):
            for dx_c, ch_c in enumerate(row_c):
                if ch_c != ".":
                    pset_silk(crx + dx_c, cry + dy_c, crane_map[ch_c])

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 5. mu-f18-in-eight-immortals-feast-table.png (64x48, 4x3 — Banquet Table)
#    Square Rosewood Eight-Immortals Table (팔선탁) & 2 Carved Drum Stools
#    laden with glazed Peking roast duck, Longquan celadon wine pot, jade cups,
#    whole steamed fish & bamboo steamer basket of snow-white buns:
#    - Left & Right (x=2..12, x=51..61): Barrel-curved rosewood drum stools (좌돈)
#    - Center (x=14..49, y=8..43): Square 3/4 rosewood table + red-gold silk runner
# =============================================================================
def build_eight_immortals_feast_table(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Ground Contact Shadows Under Table & Twin Drum Stools (y=37..45) ---
    cv.hline(3, 12, 38, c("sumi", 0))
    cv.hline(4, 11, 39, c("sumi", 1))
    cv.hline(51, 60, 38, c("sumi", 0))
    cv.hline(52, 59, 39, c("sumi", 1))
    cv.hline(15, 49, 44, c("sumi", 0))
    cv.hline(16, 48, 43, c("sumi", 1))

    # --- 5B. Twin Carved Rosewood Barrel/Drum Stools (좌돈, Left cx=7, Right cx=56) ---
    for sx0 in (2, 51):
        for y in range(20, 38):
            bulge = 0 if 25 <= y <= 33 else (1 if y in (23, 24, 34, 35) else 2)
            xa, xb = sx0 + bulge, sx0 + 10 - bulge
            for x in range(xa, xb + 1):
                dx = x - xa
                w_row = xb - xa
                if x in (xa, xb) or y in (20, 37):
                    col = c("rosewood", 0)
                elif 21 <= y <= 24:
                    # 3/4 Elliptical Crimson-Silk Brocade Seat Cushion + Gold Piping!
                    if y == 24:
                        col = c("gold", 5 if 2 <= dx <= w_row - 2 else 3)
                    elif y == 21:
                        col = c("crimson_silk", 6 if 2 <= dx <= w_row - 2 else 4)
                    else:
                        col = c("crimson_silk", 5 if dx <= w_row // 2 else 3)
                elif y in (26, 35):
                    # Brass drum-nail studs (고정) around upper & lower barrel rings
                    col = c("gold", 5) if (x % 2 == 0) else c("rosewood", 4)
                elif 29 <= y <= 32 and dx in (3, 4, 6, 7):
                    # Openwork carved ruyi window cutouts showing dark interior recess
                    col = c("rosewood", 1)
                else:
                    col = c("rosewood", 6 if dx in (1, 2) else (4 if dx <= w_row - 2 else 2))
                cv.pset(x, y, col)

    # --- 5C. Square 3/4 Rosewood Eight-Immortals Table (팔선탁, x=14..49, y=8..43) ---
    # Rear legs & side stretchers visible in 3/4 depth behind front apron
    for rlx in (19, 43):
        cv.rect(rlx, 32, rlx + 2, 39, c("rosewood", 1))
        cv.vline(rlx, 32, 39, c("rosewood", 0))
        cv.vline(rlx + 2, 32, 39, c("rosewood", 0))

    # Generous 3/4 Horizontal Polished Rosewood Tabletop (x=14..49, y=8..27)
    for y in range(8, 28):
        inset = 2 if y == 8 else (1 if y == 9 else 0)
        xa, xb = 14 + inset, 49 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 8:
                cv.pset(x, y, c("rosewood", 0))
            elif y == 27:
                cv.pset(x, y, c("rosewood", 7))  # crisp sunlit south tabletop lip
            elif x in (xa + 1, xb - 1) or y == 9:
                cv.pset(x, y, c("rosewood", 6 if x < 42 else 5))  # mitered outer frame
            elif x in (17, 46) or y in (11, 25):
                cv.pset(x, y, c("rosewood", 2))  # floating panel expansion groove
            else:
                g = hnoise(x // 3, y, 409)
                cv.pset(x, y, c("rosewood", 5 if g > 135 else 4))

    # Carved Rosewood Waist, Openwork Fretwork Apron & Horse-Hoof Front Legs (y=28..43)
    for y in range(28, 34):
        for x in range(15, 49):
            if y in (28, 33) or x in (15, 48):
                cv.pset(x, y, c("rosewood", 0))
            elif y == 30 and x % 4 in (1, 2):
                cv.pset(x, y, c("gold", 4))
            elif y == 31 and x % 3 == 0:
                cv.pset(x, y, c("rosewood", 5))
            else:
                cv.pset(x, y, c("rosewood", 3 if y <= 30 else 1))

    # Carved corner spandrel brackets (아자문 귀잡이) beneath apron corners
    for spx in (19, 43):
        cv.rect(spx, 34, spx + 1, 35, c("gold", 3))
        cv.pset(spx, 34, c("gold", 5))

    # High horizontal front/side stretcher rail (장정, y=36..37) + Front Legs (x=15..18, 45..48)
    cv.hline(18, 45, 36, c("rosewood", 4))
    cv.hline(18, 45, 37, c("rosewood", 0))
    for flx in (15, 45):
        for y in range(28, 44):
            cv.pset(flx, y, c("rosewood", 0))
            cv.pset(flx + 1, y, c("rosewood", 6 if y < 41 else 7))
            cv.pset(flx + 2, y, c("rosewood", 4 if y < 41 else 5))
            cv.pset(flx + 3, y, c("rosewood", 0))
        # Horse-hoof (마제족) flared foot + brass pad
        cv.hline(flx, flx + 3, 42, c("gold", 4))
        cv.hline(flx, flx + 3, 43, c("rosewood", 0))

    # Imperial Crimson & Gold Silk Table Runner cascading over front apron (x=27..36, y=8..35)
    for y in range(8, 36):
        taper = max(0, y - 32)
        xa, xb = 27 + taper, 36 - taper
        for x in range(xa, xb + 1):
            if y == 8 or x in (xa, xb):
                cv.pset(x, y, c("crimson_silk", 0) if y >= 28 else c("gold", 3))
            elif y == 35:
                cv.pset(x, y, c("gold", 5))
            elif y == 27:
                cv.pset(x, y, c("crimson_silk", 5))
            elif y == 28:
                cv.pset(x, y, c("crimson_silk", 1))
            elif x in (xa + 1, xb - 1) and y <= 32:
                cv.pset(x, y, c("gold", 4))
            else:
                cv.pset(x, y, c("crimson_silk", 4 if y < 27 else 3))

    # --- 5D. Feast Dishes on 3/4 Tabletop: Roast Duck, Celadon Wine Pot, Fish, Baozi & Jade Cups ---
    # 1) Centerpiece Oval Blue-and-White Porcelain Platter + Glazed Peking Roast Duck (cx=31.5, cy=17.2)
    cv.ellipse_fill(31.5, 18.0, 7.0, 3.8, c("rosewood", 1))
    cv.ellipse_fill(31.5, 17.3, 6.8, 3.5, c("mist_peak", 2))
    cv.ellipse_fill(31.5, 17.3, 5.9, 2.8, c("huizhou", 6))
    # Fresh emerald scallion/cucumber garnish around platter rim
    for gx, gy in ((26, 17), (27, 18), (36, 18), (37, 17), (28, 19), (35, 19)):
        cv.pset(gx, gy, c("jade", 4 if (gx + gy) % 2 == 0 else 5))
    # Plump glossy amber-mahogany roast duck resting cleanly inside porcelain dish!
    duck_glyph = [
        "..035530..",
        ".02567643W",
        ".02456543W",
        "..0123210.",
    ]
    duck_map = {
        "0": c("vermilion", 1),
        "1": c("vermilion", 2),
        "2": c("vermilion", 3),
        "3": c("vermilion", 4),
        "4": c("gold", 3),
        "5": c("gold", 4),
        "6": c("gold", 5),
        "7": c("gold", 6),
        "W": c("huizhou", 6),
    }
    cv.draw_glyph_map(27, 15, duck_glyph, duck_map)

    # 2) Upper-Left Tall Longquan Celadon Wine Ewer (청자 주호, x=18..25, y=6..15)
    ewer_glyph = [
        "...0G0..",
        "..04530.",
        "...0300.",
        "04035400",
        ".0356530",
        "..046530",
        "..035420",
        "..024310",
        "...0330.",
    ]
    ewer_map = {
        "0": c("celadon", 0),
        "1": c("celadon", 1),
        "2": c("celadon", 2),
        "3": c("celadon", 3),
        "4": c("celadon", 4),
        "5": c("celadon", 5),
        "6": c("huizhou", 6),
        "G": c("gold", 5),
    }
    cv.draw_glyph_map(18, 6, ewer_glyph, ewer_map)

    # 3) Upper-Right Whole Steamed Fish with Scallions & Chili (청증어, cx=42, cy=12.5)
    cv.ellipse_fill(42.0, 12.8, 5.2, 2.5, c("mist_peak", 2))
    cv.ellipse_fill(42.0, 12.6, 4.4, 1.8, c("huizhou", 6))
    cv.hline(39, 44, 12, c("mist_peak", 4))
    cv.hline(40, 43, 13, c("mist_peak", 6))
    cv.pset(45, 11, c("mist_peak", 4))      # forked fish tail
    cv.pset(45, 13, c("mist_peak", 3))
    cv.pset(41, 12, c("jade", 5))           # shredded scallion
    cv.pset(42, 12, c("crimson_silk", 4))   # chili garnish

    # 4) Lower-Right Woven Bamboo Steamer Basket with 3 Plump White Baozi (cx=43, cy=21.5)
    cv.ellipse_fill(43.0, 22.0, 4.2, 2.6, c("paulownia", 0))
    cv.ellipse_fill(43.0, 21.5, 3.6, 2.1, c("paulownia", 5))
    cv.ellipse_fill(43.0, 21.3, 2.8, 1.5, c("paulownia", 3))
    for bx, by in ((42, 21), (44, 21), (43, 22)):
        cv.pset(bx, by, c("huizhou", 6))
        cv.pset(bx, by - 1, c("huizhou", 5))

    # 5) Four Luminous Green Jade Wine Cups (야광배) & Ivory/Bamboo Chopsticks
    for jx, jy in ((20, 21), (25, 23), (37, 23), (36, 10)):
        cv.rect(jx, jy, jx + 2, jy + 2, c("jade", 0))
        cv.pset(jx + 1, jy, c("jade", 6))
        cv.pset(jx + 1, jy + 1, c("jade", 4))
    cv.hline(28, 33, 24, c("paulownia", 7))
    cv.hline(28, 33, 25, c("paulownia", 5))
    cv.hline(29, 34, 10, c("paulownia", 7))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 6. mu-f18-in-guzheng-zither-table.png (64x32, 4x2 — 21-String Guzheng & Censer)
#    Carved Paulownia & Rosewood 21-String Guzheng Zither (고쟁/거문고) on twin
#    curved cloud stands with diagonal jade bridges & bronze tripod incense burner:
#    - Left/Center (x=2..50, y=8..29): Long arched paulownia soundboard framed in
#      inlaid rosewood, diagonal S-curve of 7 emerald-jade bridges (비취 안족),
#      plucked silk strings, crimson silk phoenix-tail tassel & twin S-curved stands
#    - Right (x=52..61, y=1..29): Slender rosewood incense table + bronze tripod
#      censer (청동 삼족 향로) wafting delicate S-curved celadon smoke wisps
# =============================================================================
def build_guzheng_zither_table(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 32, ramps, allowed_rgb)
    c = cv.c

    # --- 6A. Ground Contact Shadows Beneath Twin Zither Stands, Cushion & Censer Stand ---
    cv.hline(8, 18, 29, c("sumi", 0))
    cv.hline(35, 45, 29, c("sumi", 0))
    cv.hline(21, 32, 30, c("sumi", 1))
    cv.hline(52, 61, 29, c("sumi", 0))

    # Round Crimson-and-Gold Silk Player Cushion + Lacquer Plectrum Box Under Zither Center
    cv.ellipse_fill(25.5, 27.0, 4.8, 2.5, c("crimson_silk", 0))
    cv.ellipse_fill(25.5, 26.5, 4.0, 1.9, c("crimson_silk", 3))
    cv.ellipse_fill(25.5, 26.2, 2.6, 1.1, c("crimson_silk", 5))
    cv.pset(25, 26, c("gold", 5))
    cv.pset(26, 26, c("gold", 4))
    # Small carved rosewood & jade zither-pick case (고쟁 가조 합, x=31..34, y=26..28)
    cv.rect(31, 26, 34, 28, c("rosewood", 0))
    cv.hline(32, 33, 27, c("jade", 5))

    # --- 6B. Twin Curved Carved-Rosewood Cloud Stands (Left x=9..17, Right x=36..44, y=19..28) ---
    stand_glyph = [
        ".0455540.",
        ".0364630.",
        "..03G30..",
        "..04G40..",
        ".0354530.",
        ".0430340.",
        "0350.0530",
        "0420.0240",
        "0G40.04G0",
        "000...000",
    ]
    stand_legend = {
        "0": c("rosewood", 0),
        "2": c("rosewood", 2),
        "3": c("rosewood", 3),
        "4": c("rosewood", 5),
        "5": c("rosewood", 6),
        "6": c("rosewood", 7),
        "G": c("gold", 4),
    }
    cv.draw_glyph_map(9, 19, stand_glyph, stand_legend)
    cv.draw_glyph_map(36, 19, stand_glyph, stand_legend)

    # --- 6C. Long Arched Paulownia & Rosewood 21-String Guzheng Body (x=2..50, y=8..20) ---
    for x in range(2, 51):
        arch = -1 if 12 <= x <= 41 else 0
        yt = 9 + arch
        yb = 19 + (0 if 8 <= x <= 45 else -1)

        for y in range(yt, yb + 1):
            dy = y - yt
            is_outer = x in (2, 50) or y in (yt, yb)
            is_tail_box = x <= 8
            is_head_box = x >= 44

            if is_outer:
                col = c("rosewood", 0)
            elif dy >= 7:
                # 3/4 Front Carved Rosewood Sideboard (측판) inlaid with gold & mother-of-pearl!
                if dy == 7:
                    col = c("rosewood", 7 if not (is_tail_box or is_head_box) else 6)
                elif dy == 8 and (x in (14, 15, 26, 27, 38, 39)):
                    col = c("huizhou", 6) if x % 2 == 0 else c("celadon", 4)
                elif dy == 8 and x in (6, 20, 32, 47):
                    col = c("gold", 5)
                else:
                    col = c("rosewood", 4 if dy == 8 else 2)
            elif is_tail_box:
                # Left Phoenix-Tail End-Box (봉미, x=3..8) with mother-of-pearl & gold inlay
                if x in (5, 6) and dy == 3:
                    col = c("gold", 5)
                elif x == 4 and dy == 4:
                    col = c("celadon", 5)
                else:
                    col = c("rosewood", 5 if dy <= 3 else 3)
            elif is_head_box:
                # Right Tuning-Peg Box Cover (수부 현침, x=44..49) + Bone Fixed Bridge at x=44
                if x == 44:
                    col = c("paulownia", 7) if dy % 2 == 1 else c("gold", 5)
                elif x in (46, 47) and dy in (2, 4):
                    col = c("gold", 5)
                elif x == 48 and dy == 3:
                    col = c("jade", 5)
                else:
                    col = c("rosewood", 6 if dy <= 3 else 4)
            elif x == 9:
                col = c("paulownia", 7) if dy % 2 == 1 else c("gold", 4)
            else:
                # Scorched Golden Paulownia Soundboard (오동나무 상판, x=10..43, dy=1..6)
                grain = hnoise(x // 3, dy, 521)
                if dy in (1, 3, 5):
                    # Crisp horizontal plucked silk-steel string sheen rows
                    col = c("paulownia", 7 if (x + dy) % 4 != 0 else 6)
                else:
                    col = c("paulownia", 5 if grain > 110 else 4)
            cv.pset(x, y, col)

    # Diagonal S-Curve of 7 Luminous Emerald-Jade Movable Bridges (비취 안족 雁足, inside soundboard!)
    jade_bridges = [
        (14, 14),
        (18, 13),
        (22, 13),
        (26, 12),
        (30, 12),
        (34, 11),
        (38, 10),
    ]
    for jx, jy in jade_bridges:
        cv.pset(jx, jy - 1, c("huizhou", 6))    # gleaming white string-notch apex (never breaks yt=8!)
        cv.pset(jx, jy, c("jade", 5))           # bright emerald jade upper leg
        cv.pset(jx - 1, jy + 1, c("jade", 4))   # splayed left jade foot
        cv.pset(jx + 1, jy + 1, c("jade", 2))   # splayed right jade foot + shadow

    # Crimson & Celadon-Jade Ornamental Silk Tassel (유수) hanging from left Phoenix Tail (x=3..5, y=19..26)
    cv.pset(4, 19, c("gold", 5))
    cv.pset(4, 20, c("jade", 5))
    cv.vline(4, 21, 25, c("crimson_silk", 4))
    cv.vline(3, 23, 25, c("crimson_silk", 3))
    cv.pset(4, 26, c("crimson_silk", 2))

    # --- 6D. Slender Carved Rosewood Incense Stand & Bronze Tripod Censer (x=52..61, y=1..28) ---
    # Tall Square Rosewood Corner Stand (향탁, x=52..61, y=13..28) with carved apron & scroll shelf
    cv.rect(52, 13, 61, 17, c("rosewood", 0))
    cv.hline(53, 60, 14, c("rosewood", 7))
    cv.hline(53, 60, 15, c("gold", 4))
    cv.pset(56, 16, c("gold", 5))
    cv.pset(57, 16, c("gold", 5))
    for lx_s in (53, 59):
        cv.vline(lx_s, 17, 28, c("rosewood", 0))
        cv.vline(lx_s + 1, 17, 28, c("rosewood", 5 if lx_s == 53 else 3))
    cv.hline(54, 59, 21, c("rosewood", 5))
    cv.hline(54, 59, 22, c("rosewood", 0))
    cv.hline(54, 59, 26, c("rosewood", 3))
    cv.pset(52, 28, c("rosewood", 0))
    cv.pset(61, 28, c("rosewood", 0))

    # Rolled Celadon-Silk Zither Score Scroll (금보 두루마리) resting on middle stand shelf
    for scx, scy, sccol in (
        (55, 19, c("gold", 4)),
        (56, 19, c("celadon", 6)),
        (57, 19, c("crimson_silk", 4)),
        (58, 19, c("celadon", 5)),
        (55, 20, c("gold", 3)),
        (56, 20, c("huizhou", 5)),
        (57, 20, c("crimson_silk", 3)),
        (58, 20, c("celadon", 4)),
    ):
        cv.pset(scx, scy, sccol)

    # Antique Gilded-Bronze 3-Legged Censer (박산향로, x=53..60, y=5..13)
    censer_glyph = [
        "...070..",
        "..05640.",
        ".0356420",
        "05467530",
        ".0356420",
        "..02420.",
        "..05.40.",
        "..00.00.",
    ]
    censer_legend = {
        "0": c("bronze", 0),
        "2": c("bronze", 2),
        "3": c("bronze", 4),
        "4": c("bronze", 5),
        "5": c("gold", 4),
        "6": c("gold", 5),
        "7": c("gold", 6),
    }
    cv.draw_glyph_map(53, 6, censer_glyph, censer_legend)

    # Delicate S-Curved Pale Celadon-Silver Incense Smoke Wisps Rising Above Censer (y=1..5)
    for smx, smy, smcol in (
        (57, 5, c("huizhou", 5)),
        (56, 4, c("mist_peak", 7)),
        (56, 3, c("huizhou", 6)),
        (57, 2, c("mist_peak", 6)),
        (58, 1, c("mist_peak", 7)),
    ):
        cv.pset(smx, smy, smcol)

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# CLI Entry Point — Stage, Verify (pv=0, av=0, #000000=0, mod-64 seam), Emit PNGs
# =============================================================================
BUILDERS = [
    ("mu-f18-in-wall-sect-vermilion.png", build_wall_sect_vermilion, True),
    ("mu-f18-in-wall-huizhou-study.png", build_wall_huizhou_study, True),
    ("mu-f18-in-patriarch-tiger-throne.png", build_patriarch_tiger_throne, False),
    ("mu-f18-in-landscape-folding-screen.png", build_landscape_folding_screen, False),
    ("mu-f18-in-eight-immortals-feast-table.png", build_eight_immortals_feast_table, False),
    ("mu-f18-in-guzheng-zither-table.png", build_guzheng_zither_table, False),
]


def verify_png_against_palette(
    png_path: Path,
    allowed_rgb: set[tuple[int, int, int]],
    require_opaque: bool = False,
) -> dict[str, int]:
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        pxs = (
            list(rgba.get_flattened_data())
            if hasattr(rgba, "get_flattened_data")
            else list(rgba.getdata())
        )
    pv = 0
    av = 0
    pure_black = 0
    transparent = 0
    for r, g, b, a in pxs:
        if a == 0:
            transparent += 1
            continue
        if a != 255:
            av += 1
        if (r, g, b) == (0, 0, 0):
            pure_black += 1
        if (r, g, b) not in allowed_rgb:
            pv += 1
    if pv != 0 or av != 0 or pure_black != 0:
        raise AssertionError(
            f"{png_path.name}: pv={pv}, av={av}, pure_black={pure_black}"
        )
    if require_opaque and transparent != 0:
        raise AssertionError(
            f"{png_path.name}: expected 100% opaque wall, found {transparent} transparent px"
        )
    return {
        "w": w,
        "h": h,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
        "transparent": transparent,
    }


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
    default_pieces = repo_root / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"

    ap = argparse.ArgumentParser(
        description="Generate F52 Murim-Wuxia Seamless Indoor Walls & Sect Hall Interiors A (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to murim-wuxia.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_murim_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f52_murim_") as tmp:
        stage_dir = Path(tmp)
        for filename, builder_fn, req_opaque in BUILDERS:
            canvas = builder_fn(ramps, allowed_rgb)
            staged_png = stage_dir / filename
            canvas.save(staged_png, also_x4=(args.preview_dir is not None), require_opaque=req_opaque)
            stats = verify_png_against_palette(staged_png, allowed_rgb, require_opaque=req_opaque)
            dest_png = args.out_dir / filename
            shutil.copy2(staged_png, dest_png)
            if args.preview_dir is not None:
                staged_x4 = stage_dir / (staged_png.stem + "-x4.png")
                shutil.copy2(staged_x4, args.preview_dir / staged_x4.name)
                if req_opaque:
                    with Image.open(staged_png) as im1:
                        tiled = Image.new("RGBA", (im1.width * 2, im1.height))
                        tiled.paste(im1, (0, 0))
                        tiled.paste(im1, (im1.width, 0))
                        tiled_x4 = tiled.resize(
                            (tiled.width * 4, tiled.height * 4),
                            resample=Image.Resampling.NEAREST,
                        )
                        tiled_x4.save(args.preview_dir / (staged_png.stem + "-seamless-x4.png"))
            print(
                f"OK {filename}: {stats['w']}x{stats['h']} "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['pure_black']} "
                f"transparent={stats['transparent']}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
