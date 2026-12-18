#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F40 — Snow-North Seamless Indoor Walls & Mead-Hall Interiors A
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/snow-north.json (pv=0, av=0, #000000=0, zero text):

  1. sn-f18-in-wall-stave-meadhall.png   (64x48, 4x3, structure) — Nordic Stave-Timber Mead-Hall Indoor Wall (mod-64 seamless, 100% opaque)
  2. sn-f18-in-wall-frost-sanctum.png    (64x48, 4x3, structure) — Glacial Granite & Frost-Crystal Cathedral Indoor Wall (mod-64 seamless, 100% opaque)
  3. sn-f18-in-jarl-dragon-throne.png    (48x64, 3x4, furniture) — Carved Dark-Spruce Viking Jarl High-Seat (Hasaeti) on Granite Dais
  4. sn-f18-in-meadhall-banquet-table.png(96x48, 6x3, furniture) — Long 3/4 Spruce Trestle Feast Table with Roast Boar, Horns & Bench
  5. sn-f18-in-longhouse-hearth-pit.png  (64x48, 4x3, furniture) — Curb-Stone Longhouse Central Fire-Pit with Iron Spit & Stew Cauldron
  6. sn-f18-in-polar-pelt-fur-bed.png    (64x48, 4x3, furniture) — Carved Nordic Spruce Bedstead with Polar/Wolf Furs, Red Bolster & Foot Chest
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


def load_snow_ramps(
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

    # Semantic Nordic / Snow-North material aliases mapped 100% to exact snow-north.json colors:
    ramps["spruce_dark"] = [
        ramps["darkwood"][0],  # 0: tarred stave timber contour (#120d14)
        ramps["darkwood"][1],  # 1: deep stave recess shadow
        ramps["darkwood"][2],  # 2: dark tarred spruce plank
        ramps["darkwood"][3],  # 3: tarred spruce mid-tone
        ramps["darkwood"][4],  # 4: lit dark spruce plank
        ramps["darkwood"][5],  # 5: dark spruce bevel highlight
        ramps["wood"][5],      # 6: warm spruce edge glint
    ]
    ramps["spruce_warm"] = [
        ramps["darkwood"][0],   # 0: carved spruce contour
        ramps["floorwood"][0],  # 1: deep spruce shadow
        ramps["floorwood"][1],  # 2: aged spruce heartwood
        ramps["floorwood"][2],  # 3: planed spruce mid
        ramps["floorwood"][3],  # 4: warm spruce plank top
        ramps["floorwood"][4],  # 5: sunlit spruce bevel
        ramps["floorwood"][5],  # 6: blonde spruce highlight
    ]
    ramps["knot_amber"] = [
        ramps["cha"][0],  # 0: deep carved knotwork groove
        ramps["cha"][1],  # 1: dark honey-pine shadow
        ramps["cha"][2],  # 2: roasted crust / dark amber wood
        ramps["cha"][3],  # 3: carved knotwork mid-shadow
        ramps["cha"][4],  # 4: warm amber wood / bread crust
        ramps["cha"][5],  # 5: sunlit knotwork relief
        ramps["cha"][6],  # 6: golden carved spruce highlight
        ramps["cha"][7],  # 7: pale golden horn/knotwork glint
    ]
    ramps["granite"] = [
        ramps["kuro"][0],   # 0: cold fjord granite contour (#091424)
        ramps["stone"][0],  # 1: deep granite joint shadow
        ramps["stone"][1],  # 2: dark granite riser
        ramps["stone"][2],  # 3: granite ashlar mid-shadow
        ramps["stone"][3],  # 4: dressed fjord granite face
        ramps["stone"][4],  # 5: 3/4 horizontal granite top
        ramps["stone"][5],  # 6: sunlit granite bullnose bevel
        ramps["stone"][6],  # 7: icy granite rim highlight
    ]
    ramps["iron"] = [
        ramps["kuro"][0],   # 0: wrought-iron contour
        ramps["kuro"][1],   # 1: deep forged iron shadow
        ramps["kuro"][2],   # 2: cast-iron body dark
        ramps["kuro"][3],   # 3: forged iron mid
        ramps["steel"][3],  # 4: brushed iron bevel
        ramps["steel"][4],  # 5: forged steel rivet / rim
        ramps["steel"][5],  # 6: polished Nordic silver-steel
        ramps["steel"][6],  # 7: bright steel/silver specular
    ]
    ramps["polar_fur"] = [
        ramps["stone"][1],      # 0: crisp cool outer fur contour
        ramps["coolwhite"][0],  # 1: deep arctic fur under-shadow
        ramps["coolwhite"][1],  # 2: cool fur fold shadow
        ramps["coolwhite"][2],  # 3: arctic fur mid-shadow
        ramps["coolwhite"][3],  # 4: plush polar-bear fur mid
        ramps["white"][4],      # 5: sunlit polar-bear fur cluster
        ramps["white"][5],      # 6: bright polar-bear crown fur
        ramps["white"][6],      # 7: pure snow-white fur tuft tip
    ]
    ramps["wolf_fur"] = [
        ramps["ibushi"][0],  # 0: dark wolf guard-hair contour
        ramps["ibushi"][1],  # 1: dark dorsal wolf fur
        ramps["ibushi"][2],  # 2: slate wolf fur shadow
        ramps["ibushi"][3],  # 3: mid timber-wolf grey
        ramps["ibushi"][4],  # 4: grizzled silver-grey fur
        ramps["ibushi"][5],  # 5: sunlit silver wolf tuft
        ramps["ibushi"][6],  # 6: pale wolf ruff highlight
    ]
    ramps["brass"] = [
        ramps["orange"][0],  # 0: dark bronze contour
        ramps["orange"][1],  # 1: antique brass shadow
        ramps["orange"][2],  # 2: burnished brass mid-dark
        ramps["orange"][3],  # 3: rich Viking brass
        ramps["orange"][4],  # 4: polished golden brass
        ramps["orange"][5],  # 5: bright brass rim glint
        ramps["yellow"][5],  # 6: specular brass highlight
    ]
    ramps["fire"] = [
        ramps["red"][1],     # 0: deep glowing coal
        ramps["red"][3],     # 1: hot red ember
        ramps["orange"][2],  # 2: deep flame orange
        ramps["orange"][3],  # 3: hearth flame orange
        ramps["orange"][4],  # 4: golden flame tongue
        ramps["orange"][5],  # 5: incandescent amber flame
        ramps["yellow"][5],  # 6: white-hot flame core
    ]
    ramps["aurora"] = [
        ramps["glass"][0],    # 0: arctic night sky void
        ramps["glass"][1],    # 1: deep polar night blue
        ramps["foliage"][2],  # 2: deep emerald aurora veil
        ramps["foliage"][4],  # 3: rich cyan-emerald aurora band
        ramps["foliage"][5],  # 4: luminous aurora curtain
        ramps["foliage"][6],  # 5: radiant cyan-emerald crest
        ramps["teal"][5],     # 6: pale seafoam aurora shimmer
        ramps["white"][6],    # 7: polar star / frost crystal glint
    ]
    ramps["wool_red"] = [
        ramps["maple"][0],  # 0: deep madder-wool contour
        ramps["maple"][1],  # 1: dark crimson fold shadow
        ramps["maple"][2],  # 2: rich Nordic crimson wool
        ramps["red"][2],    # 3: crimson wool mid
        ramps["red"][3],    # 4: sunlit crimson bolster/shield
        ramps["red"][4],    # 5: warm vermilion wool highlight
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to snow-north.json tuples."""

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
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pget(self, x: int, y: int) -> RGBA:
        if self.in_bounds(x, y):
            return self.buf[y][x]
        return TRANSPARENT

    def pget_w(self, x: int, y: int) -> RGBA:
        if 0 <= y < self.h:
            return self.buf[y][x % self.w]
        return TRANSPARENT

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_w(self, x: int, y: int, col: RGBA) -> None:
        """Horizontal mod-W wrap-around pixel setter for seamless indoor walls."""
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
                        raise AssertionError(f"Opaque wall violation (transparent pixel) at ({x},{y})")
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
# 1. sn-f18-in-wall-stave-meadhall.png (64x48, 4x3 — Stave-Timber Mead-Hall Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 top carved dragon-knotwork timber cornice & wall thickness
#    - y=5..7: Carved Oseberg serpent-interlace frieze & cornice soffit shadow
#    - Seam-straddling cylindrical stave mast (x=60..63, 0..3) with iron bands
#    - Vertical tarred dark-spruce stave planks (y=8..31) + warm torchlight glow
#    - Hung round Viking linden-shield + crossed forged-steel spears (cx=23, cy=19)
#    - Wrought-iron wall torch sconce with blazing flame (cx=49, y=10..27)
#    - Projecting 3/4 spruce dado rail (y=32..34), carved wainscot & granite plinth
# =============================================================================
def build_wall_stave_meadhall(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Top Carved Dragon-Knotwork Cornice (y=0..4, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("spruce_dark", 0))
    cv.hline_w(0, 63, 1, c("spruce_warm", 3))
    cv.hline_w(0, 63, 2, c("spruce_warm", 4))
    cv.hline_w(0, 63, 3, c("spruce_warm", 5))
    cv.hline_w(0, 63, 4, c("knot_amber", 6))

    # 8px-periodic interwoven dragon-knotwork relief on the 3/4 top timber beam (y=1..3)
    knot_top_pat = ["35643465", "26314632", "45256254"]
    kt_map = {
        "1": c("spruce_dark", 2), "2": c("knot_amber", 3), "3": c("spruce_warm", 4),
        "4": c("knot_amber", 5), "5": c("spruce_warm", 5), "6": c("knot_amber", 6),
    }
    for dy, pat in enumerate(knot_top_pat, start=1):
        for x in range(64):
            cv.pset_w(x, dy, kt_map[pat[x % 8]])

    # 16px-periodic forged-iron strap cleats & brass rivets across top wall plate
    for k in range(4):
        bx = k * 16 + 8
        cv.vline_w(bx - 1, 1, 3, c("spruce_dark", 1))
        cv.vline_w(bx, 1, 3, c("iron", 4))
        cv.pset_w(bx, 2, c("iron", 7))
        cv.pset_w(bx, 4, c("iron", 5))

    # Carved Serpent-Interlace Frieze & Cornice Throat (y=5..7, 8px periodic -> mod-64 seamless)
    frieze_pat = ["d5631365", "13564653", "00110011"]
    fr_map = {
        "0": c("spruce_dark", 0), "1": c("spruce_dark", 1), "d": c("knot_amber", 2),
        "3": c("knot_amber", 4), "4": c("brass", 4), "5": c("knot_amber", 5), "6": c("knot_amber", 6),
    }
    for dy, pat in enumerate(frieze_pat, start=5):
        for x in range(64):
            cv.pset_w(x, dy, fr_map[pat[x % 8]])

    # --- 1B. Vertical Dark-Spruce Stave Plank Field (y=8..31, mod-64 seamless) ---
    # 8 boards of 8px width across 64px, with vertical woodgrain, knots & V-grooves
    for y in range(8, 32):
        for x in range(64):
            bx = x % 8
            board_idx = (x // 8) % 4
            grain = hnoise(x, y // 3, 101 + board_idx * 17)
            streak = hnoise(x * 2, y // 4, 137)
            if bx == 0:
                col = c("spruce_dark", 1)  # deep V-groove plank joint
            elif bx == 1:
                col = c("spruce_dark", 4 if grain > 85 else 3)  # left bevel catchlight
            elif bx == 7:
                col = c("spruce_dark", 1 if grain < 90 else 2)  # right bevel shadow
            else:
                base_idx = 3 if (board_idx in (0, 2) and grain > 105) else 2
                if grain > 212 or (streak > 228 and bx in (3, 4)):
                    base_idx = 4
                elif grain < 38:
                    base_idx = 1
                col = c("spruce_dark", base_idx)
            cv.pset_w(x, y, col)

            # Horizontal wrought-iron nail pegs along top & bottom of stave boards
            if y in (10, 29) and bx == 4:
                cv.pset_w(x, y, c("iron", 5))
                cv.pset_w(x, y + 1, c("spruce_dark", 0))

    # Organic dark-spruce woodgrain knots on subtle background boards
    for kx, ky in ((9, 25), (37, 14), (43, 26), (55, 23)):
        cv.pset_w(kx, ky, c("spruce_dark", 0))
        cv.pset_w(kx, ky - 1, c("spruce_dark", 4))
        cv.pset_w(kx, ky + 1, c("spruce_dark", 1))

    # Cornice overhang shadow on upper plank tops (y=8..9)
    cv.hline_w(0, 63, 8, c("spruce_dark", 0))
    for x in range(64):
        if x % 8 != 0:
            cv.pset_w(x, 9, c("spruce_dark", 1))

    # Warm radial torchlight falloff centered at wall sconce (cx=49, cy=15)
    for y in range(8, 31):
        for x in range(38, 60):
            if x % 8 == 0:
                continue  # preserve vertical plank V-groove seams!
            dist = math.hypot(x - 49.0, (y - 15.0) * 1.12)
            if dist <= 3.8:
                cv.pset_w(x, y, c("knot_amber", 5 if (x + y) % 2 == 0 else 4))
            elif dist <= 6.8:
                cv.pset_w(x, y, c("knot_amber", 3 if dist < 5.2 else 2))
            elif dist <= 9.8 and (x + y) % 2 == 0:
                cv.pset_w(x, y, c("spruce_warm", 2))

    # --- 1C. Seam-Straddling Carved Stave Column (x=60..63, 0..3, y=0..47) ---
    # Projecting abacus cap on 3/4 cornice (y=0..7)
    for sx in (60, 61, 62, 63, 0, 1, 2, 3):
        cv.pset_w(sx, 0, c("spruce_dark", 0))
        cv.pset_w(sx, 1, c("spruce_warm", 5))
        cv.pset_w(sx, 2, c("knot_amber", 6))
        cv.pset_w(sx, 3, c("spruce_warm", 5))
        cv.pset_w(sx, 4, c("knot_amber", 7 if sx in (61, 62, 63) else 5))
        cv.pset_w(sx, 5, c("brass", 4 if sx in (61, 62, 63, 0) else 2))
        cv.pset_w(sx, 6, c("spruce_dark", 2))
        cv.pset_w(sx, 7, c("spruce_dark", 0))

    # Cast shadow from stave column onto plank bays at x=59 and x=4
    cv.vline_w(59, 8, 31, c("spruce_dark", 0))
    cv.vline_w(4, 8, 31, c("spruce_dark", 0))

    # Cylindrical dark-spruce stave mast shaft (y=8..31) with iron rings & knotwork band
    col_profile = [1, 3, 5, 5, 4, 3, 2, 1]
    for y in range(8, 32):
        for idx_s, sx in enumerate((60, 61, 62, 63, 0, 1, 2, 3)):
            if y in (10, 11, 28, 29):
                iron_idx = [1, 4, 6, 5, 4, 3, 2, 1][idx_s]
                col = c("iron", iron_idx)
                if y in (10, 28) and idx_s in (2, 5):
                    col = c("iron", 7)
            elif 17 <= y <= 22:
                braid = ((idx_s + y) % 3 == 0) or ((idx_s - y) % 3 == 0)
                if idx_s in (0, 7):
                    col = c("spruce_dark", 1)
                elif braid:
                    col = c("knot_amber", 6 if idx_s <= 4 else 4)
                else:
                    col = c("spruce_dark", 2)
            else:
                col = c("spruce_dark", col_profile[idx_s])
                if idx_s == 2 and y % 5 != 0:
                    col = c("spruce_warm", 4)
            cv.pset_w(sx, y, col)

    # --- 1D. Hung Round Viking Shield + Crossed Iron Spears (cx=23, cy=19) ---
    # Wrought-iron wall spike & leather hanging strap above shield (x=21..25, y=9..12)
    cv.pset_w(23, 9, c("iron", 6))
    cv.line(23, 9, 20, 12, c("knot_amber", 3), wrap_x=True)
    cv.line(23, 9, 26, 12, c("knot_amber", 2), wrap_x=True)

    # 1) Crossed Ash-Wood Spear Shafts behind shield: (11,29)->(35,9) and (35,29)->(11,9)
    for step in range(21):
        sy = 29 - step
        lx = 11 + int(round(step * 24.0 / 20.0))
        rx = 35 - int(round(step * 24.0 / 20.0))
        cv.pset_w(lx + 1, sy + 1, c("spruce_dark", 0))
        cv.pset_w(rx + 1, sy + 1, c("spruce_dark", 0))
        cv.pset_w(lx, sy, c("knot_amber", 6 if step > 10 else 5))
        cv.pset_w(lx, sy - 1, c("spruce_warm", 3))
        cv.pset_w(rx, sy, c("knot_amber", 5 if step > 10 else 4))
        cv.pset_w(rx, sy - 1, c("spruce_warm", 2))
    # Forged-iron spear butt-caps at bottom ends (10..11, 29..30) & (35..36, 29..30)
    cv.pset_w(10, 30, c("iron", 5))
    cv.pset_w(36, 30, c("iron", 4))

    # Leaf-shaped Forged Nordic Steel Spearheads at upper-left & upper-right
    spear_l_rows = ["SSWW..", "SWWIs.", ".WIIss", "..ssbb"]
    spear_r_rows = ["..WWSS", ".sIWWS", "ssIIW.", "bbss.."]
    sp_leg = {
        "S": c("iron", 7), "W": c("polar_fur", 7), "I": c("iron", 5),
        "s": c("iron", 3), "b": c("brass", 4),
    }
    cv.draw_glyph_map(9, 8, spear_l_rows, sp_leg, wrap_x=True)
    cv.draw_glyph_map(32, 8, spear_r_rows, sp_leg, wrap_x=True)

    # 2) Iconic Round Viking Linden-Wood Shield (cx=23.0, cy=19.5, r=8.2)
    scx, scy = 23.0, 19.5
    for y in range(11, 30):
        for x in range(14, 34):
            if math.hypot(x - (scx + 1.2), y - (scy + 1.2)) <= 8.4:
                cv.pset_w(x, y, c("spruce_dark", 0))

    for y in range(11, 29):
        for x in range(14, 33):
            dx = x - scx
            dy = y - scy
            dist = math.hypot(dx, dy)
            if dist <= 8.3:
                if dist >= 7.3:
                    cv.pset_w(x, y, c("iron", 0 if (dx + dy > 2) else 2))
                elif dist >= 6.1:
                    rim_t = 6 if (dx + dy < -2) else (5 if (dx + dy < 3) else 3)
                    cv.pset_w(x, y, c("iron", rim_t))
                elif dist <= 2.5:
                    if dist >= 2.0:
                        cv.pset_w(x, y, c("iron", 1))
                    elif dx <= -0.4 and dy <= -0.4:
                        cv.pset_w(x, y, c("polar_fur", 7))
                    elif dx + dy <= 0.8:
                        cv.pset_w(x, y, c("iron", 6))
                    else:
                        cv.pset_w(x, y, c("iron", 3))
                elif abs(dx) <= 0.5 or abs(dy) <= 0.5:
                    # Forged iron cross-straps quartering the painted shield planks!
                    cv.pset_w(x, y, c("brass", 4 if (dx + dy < 0) else 2))
                else:
                    is_crimson = (dx < 0 and dy < 0) or (dx >= 0 and dy >= 0)
                    plank_seam = (int(round(dx)) % 3 == 0)
                    light_bias = 1 if (dx + dy < -1.5) else (0 if (dx + dy < 3.0) else -1)
                    t_idx = max(1, min(5, 3 + light_bias - (1 if plank_seam else 0)))
                    cv.pset_w(x, y, c("wool_red" if is_crimson else "navy", t_idx))
    for rx_r, ry_r in ((23, 13), (23, 26), (16, 19), (30, 19), (18, 14), (28, 14), (18, 24), (28, 24)):
        cv.pset_w(rx_r, ry_r, c("iron", 7))

    # --- 1E. Wrought-Iron Wall Torch Sconce (cx=49, y=9..27) ---
    sconce_rows = ["..i..", ".iSi.", "iSSSi", ".iBi.", ".iwi.", "..w..", ".iSi.", "..i..", "..d.."]
    sc_leg = {
        "i": c("iron", 0), "S": c("iron", 5), "B": c("brass", 4),
        "w": c("knot_amber", 3), "d": c("spruce_dark", 0),
    }
    cv.draw_glyph_map(47, 18, sconce_rows, sc_leg, wrap_x=True)

    flame_rows = ["...4...", "..5.5..", "..464..", ".35653.", ".24642.", "..131..", ".iSSSi.", "..iii.."]
    fl_leg = {
        "1": c("fire", 1), "2": c("fire", 2), "3": c("fire", 3), "4": c("fire", 4),
        "5": c("fire", 5), "6": c("fire", 6), "i": c("iron", 1), "S": c("iron", 5),
    }
    cv.draw_glyph_map(46, 11, flame_rows, fl_leg, wrap_x=True)
    cv.pset_w(48, 9, c("fire", 5))  # tiny rising hearth ember spark

    # --- 1F. Projecting 3/4 Dado Rail (y=32..34), Carved Wainscot & Granite Plinth (y=35..47) ---
    cv.hline_w(0, 63, 32, c("spruce_warm", 5))
    cv.hline_w(0, 63, 33, c("knot_amber", 4))
    cv.hline_w(0, 63, 34, c("spruce_dark", 0))
    for x in range(2, 64, 8):
        cv.pset_w(x, 32, c("spruce_warm", 6))
        cv.pset_w(x, 33, c("iron", 6))
        cv.pset_w(x + 4, 33, c("knot_amber", 6))

    # Recessed Dark-Spruce Carved Diamond Wainscot Panels (y=35..42, 16px bays)
    for y in range(35, 43):
        for x in range(64):
            bx = (x - 4) % 16
            by = y - 35
            if bx in (0, 15) or by in (0, 7):
                col = c("spruce_dark", 3 if (bx == 0 or by == 0) else 1)
            elif bx in (1, 14) or by in (1, 6):
                col = c("spruce_dark", 0)
            else:
                md = abs(bx - 7.5) + abs(by - 3.5)
                if md <= 1.2:
                    col = c("brass", 4)
                elif md <= 2.4:
                    col = c("knot_amber", 5 if (bx <= 7 and by <= 3) else 3)
                elif md <= 3.6:
                    col = c("spruce_dark", 4 if bx <= 7 else 2)
                else:
                    col = c("spruce_dark", 2)
            cv.pset_w(x, y, col)

    # Chiseled Fjord-Granite Base Plinth (y=43..47, mod-64 seamless)
    cv.hline_w(0, 63, 43, c("granite", 6))
    for y in range(44, 47):
        for x in range(64):
            joint = ((x + 6) % 16 == 0)
            if joint:
                cv.pset_w(x, y, c("granite", 1))
            elif ((x + 6) % 16 == 1):
                cv.pset_w(x, y, c("granite", 5))
            else:
                cv.pset_w(x, y, c("granite", 4 if y == 44 else (3 if y == 45 else 2)))
    cv.hline_w(0, 63, 47, c("granite", 0))

    # Seam-straddling Stave Column Base Block across Dado & Plinth (x=60..63, 0..3, y=32..47)
    for sx in (60, 61, 62, 63, 0, 1, 2, 3):
        is_edge = sx in (60, 3)
        cv.pset_w(sx, 32, c("knot_amber", 6 if not is_edge else 4))
        cv.pset_w(sx, 33, c("brass", 4 if not is_edge else 2))
        cv.pset_w(sx, 34, c("spruce_dark", 0))
        for y in range(35, 42):
            cv.pset_w(sx, y, c("spruce_dark", 1 if is_edge else (4 if sx in (61, 62) else 3)))
        cv.pset_w(sx, 42, c("iron", 5 if not is_edge else 2))
        cv.pset_w(sx, 43, c("granite", 7 if sx in (61, 62, 63) else 5))
        for y in range(44, 47):
            cv.pset_w(sx, y, c("granite", 2 if is_edge else (5 if sx in (61, 62, 63) else 3)))
        cv.pset_w(sx, 47, c("granite", 0))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 2. sn-f18-in-wall-frost-sanctum.png (64x48, 4x3 — Frost-Crystal Cathedral Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 glacial granite cornice & inlaid frost-crystal ice channel
#    - y=5..7: Pointed Gothic stone corbel frieze & soffit shadow
#    - Seam-straddling clustered granite vault pier (x=60..63, 0..3)
#    - Frosted pointed lancet window (x=13..35, y=8..31) glowing with cyan-emerald aurora sky
#    - Ornate 3-candle silver candelabrum sconce on frost-shield plate (cx=47, y=10..27)
#    - 3/4 granite stringcourse (y=32..34) & carved blind-arcade plinth (y=35..47)
# =============================================================================
def build_wall_frost_sanctum(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. 3/4 Glacial Granite & Frost-Crystal Cornice (y=0..4, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("granite", 1))
    cv.hline_w(0, 63, 1, c("granite", 5))
    cv.hline_w(0, 63, 2, c("glass", 5))
    cv.hline_w(0, 63, 3, c("granite", 6))
    cv.hline_w(0, 63, 4, c("polar_fur", 6))

    # 16px-periodic dressed coping joints & frost-crystal prism inlays on 3/4 top plane
    for k in range(4):
        bx = k * 16
        cv.pset_w(bx, 1, c("granite", 3))
        cv.pset_w(bx, 2, c("glass", 3))
        cv.pset_w(bx, 3, c("granite", 4))
        cv.hline_w(bx + 4, bx + 11, 2, c("glass", 6))
        cv.pset_w(bx + 7, 2, c("aurora", 7))
        cv.pset_w(bx + 8, 2, c("aurora", 5))
        cv.pset_w(bx + 8, 4, c("polar_fur", 7))

    # Carved Gothic Trefoil/Corbel Stone Frieze (y=5..7, 4px repeat -> mod-64 seamless)
    cv.hline_w(0, 63, 5, c("granite", 5))
    cv.hline_w(0, 63, 6, c("granite", 3))
    cv.hline_w(0, 63, 7, c("granite", 1))
    for x in range(0, 64, 4):
        cv.pset_w(x, 5, c("polar_fur", 6))
        cv.pset_w(x + 1, 5, c("glass", 6))
        cv.pset_w(x + 2, 5, c("granite", 3))
        cv.pset_w(x, 6, c("granite", 5))
        cv.pset_w(x + 1, 6, c("granite", 4))
        cv.pset_w(x + 2, 6, c("granite", 1))

    # --- 2B. Dressed Glacial Granite Ashlar Field (y=8..31, mod-64 seamless) ---
    ashlar_pat = [
        "5554556555455554",
        "4444545444445444",
        "4434444443444544",
        "4444544434445444",
        "5444554344454444",
        "2222222222222222",
    ]
    a_map = {
        "2": c("granite", 2),
        "3": c("granite", 3),
        "4": c("granite", 4),
        "5": c("granite", 5),
        "6": c("granite", 6),
    }
    for y in range(8, 32):
        ry = (y - 8) % 6
        shift = 8 if (((y - 8) // 6) % 2 == 1) else 0
        prow = ashlar_pat[ry]
        for x in range(64):
            col = a_map[prow[(x + shift) % 16]]
            if ry != 5 and ((x + shift) % 16 == 0):
                col = c("granite", 2)
            elif ry != 5 and ((x + shift) % 16 == 1):
                col = c("granite", 5)
            cv.pset_w(x, y, col)
    cv.hline_w(0, 63, 8, c("granite", 1))

    # Subtle frost-crystal glints on upper granite blocks near window arch
    for fx, fy in ((9, 11), (11, 15), (37, 12), (38, 17)):
        cv.pset_w(fx, fy, c("glass", 6))

    # Subtle silver-candlelight reflection on granite behind candelabrum sconce (cx=47, cy=14)
    for y in range(9, 25):
        for x in range(39, 56):
            dist = math.hypot(x - 47.0, (y - 14.0) * 1.15)
            if dist <= 5.8 and (y - 8) % 6 != 5:
                cv.pset_w(x, y, c("granite", 5 if dist <= 3.5 else 4))

    # --- 2C. Seam-Straddling Clustered Glacial Granite Vault Pier (x=60..63, 0..3, y=0..47) ---
    for sx in (60, 61, 62, 63, 0, 1, 2, 3):
        cv.pset_w(sx, 0, c("granite", 0))
        cv.pset_w(sx, 1, c("polar_fur", 6))
        cv.pset_w(sx, 2, c("glass", 6))
        cv.pset_w(sx, 3, c("polar_fur", 6))
        cv.pset_w(sx, 4, c("polar_fur", 7 if sx in (61, 62, 63, 0) else 5))

    # Sculpted Frost-Crystal Foliate Pier Capital (y=5..9, x=60..63, 0..3)
    cap_rows = [
        "sWWWWWWs",
        "gWCCCCWg",
        "sWcWWcWs",
        ".gWWWWg.",
        ".sggggs.",
    ]
    cap_leg = {
        "s": c("granite", 2),
        "g": c("granite", 5),
        "W": c("polar_fur", 6),
        "c": c("aurora", 4),
        "C": c("glass", 6),
    }
    cv.draw_glyph_map(60, 5, cap_rows, cap_leg, wrap_x=True)

    # Drop shadow cast by clustered pier onto adjacent ashlar bays (x=59 and x=4)
    cv.vline_w(59, 8, 31, c("granite", 1))
    cv.vline_w(4, 8, 31, c("granite", 1))

    # Clustered Triple-Colonnette Granite Shaft (y=10..29, x=60..63, 0..3)
    pier_tones = [3, 6, 3, 7, 6, 3, 5, 2]
    for y in range(10, 30):
        for idx_p, sx in enumerate((60, 61, 62, 63, 0, 1, 2, 3)):
            if y in (19, 20):
                cv.pset_w(sx, y, c("glass", 6 if idx_p in (1, 3, 4) else 4))
            else:
                t = pier_tones[idx_p]
                cv.pset_w(sx, y, c("polar_fur", 6) if t == 7 else c("granite", t))
    cv.hline_w(60, 67, 30, c("polar_fur", 6))
    cv.hline_w(60, 67, 31, c("granite", 3))

    # --- 2D. Frosted Pointed Lancet Window Glowing with Cyan-Emerald Aurora Sky (x=13..35, y=8..31) ---
    # Exact 23px wide x 24px tall Gothic pointed-arch lancet window with quatrefoil & aurora curtains!
    lancet_rows = [
        ".........ssWss.........",
        ".......ssWWGWWss.......",
        "......sWWGiiiGWWs......",
        ".....sWGii151iiGWs.....",
        "....sWGi1357531iGWs....",
        "...sWGi124565421iGWs...",
        "..sWGi0134iii4310iGWs..",
        ".sWWGi012i464i210iGWWs.",
        ".sWGi0012i575i2100iGWs.",
        "sWWGi0123iiiii3210iGWWs",
        "sWGi012345iG0134531iGWs",
        "sWGi013456iG0245642iGWs",
        "sWGi024565iG1356531iGWs",
        "sWGi134543iG2454320iGWs",
        "sWGiiiiiiiiGiiiiiiiiGWs",
        "sWGi001234iG0123431iGWs",
        "sWGi012345iG1245642iGWs",
        "sWGi123454iG2356531iGWs",
        "sWGi234321iG344321riGWs",
        "sWGir3210riG4321rRRiGWs",
        "sWGirRRrRriGRrRRrRRiGWs",
        "sGGGGGGGGGGGGGGGGGGGGGs",
        "WWWWWWWWWWWWWWWWWWWWWWW",
        ".sssssssssssssssssssss.",
    ]
    lan_leg = {
        "s": c("granite", 1),
        "G": c("granite", 5),
        "W": c("polar_fur", 6),
        "i": c("aurora", 0),
        "0": c("aurora", 0),
        "1": c("aurora", 1),
        "2": c("aurora", 2),
        "3": c("aurora", 3),
        "4": c("aurora", 4),
        "5": c("aurora", 5),
        "6": c("aurora", 6),
        "7": c("aurora", 7),
        "r": c("glass", 5),
        "R": c("glass", 6),
    }
    cv.draw_glyph_map(13, 8, lancet_rows, lan_leg, wrap_x=True)
    # Twinkling arctic stars inside dark polar-sky corners + frosted arch icicles
    cv.pset_w(18, 18, c("aurora", 7))
    cv.pset_w(26, 18, c("aurora", 7))
    cv.pset_w(17, 23, c("aurora", 7))
    # Cyan-emerald aurora glow spilling onto bevelled granite window sill (x=16..32, y=30)
    for sx in range(16, 33):
        cv.pset_w(sx, 30, c("aurora", 6 if 20 <= sx <= 28 else 5))
    cv.hline_w(23, 25, 8, c("polar_fur", 7))

    # --- 2E. Silver Three-Branch Candelabrum Wall Sconce (cx=47, y=11..26) ---
    sconce_ag_rows = [
        "..5...5...5..",
        ".464.464.464.",
        "..3...3...3..",
        ".dYd.dYd.dYd.",
        ".dYd.dYd.dYd.",
        "dWWd.dWWd.dWWd"[0:13],
        ".dsSSSSSSSSsd.",
        "..ddsSSSSsdd..",
        "....dCCCd.....",
        "....dSCSd.....",
        ".....dSd......",
        "......d.......",
    ]
    sconce_ag_rows[5] = ".dWWddWWddWWd"
    sconce_ag_rows[6] = "..dsSSSSSSsd."
    sconce_ag_rows[7] = "...ddsSSsdd.."
    ag_leg = {
        "3": c("fire", 3),
        "4": c("fire", 4),
        "5": c("fire", 5),
        "6": c("fire", 6),
        "Y": c("yellow", 5),
        "W": c("polar_fur", 7),
        "S": c("iron", 7),
        "s": c("iron", 5),
        "d": c("iron", 1),
        "C": c("glass", 6),
    }
    cv.draw_glyph_map(41, 12, sconce_ag_rows, ag_leg, wrap_x=True)
    cv.pset_w(43, 19, c("iron", 6))
    cv.pset_w(51, 19, c("iron", 6))

    # --- 2F. 3/4 Frost-Stone Stringcourse (y=32..34) & Blind-Arcade Plinth (y=35..47) ---
    cv.hline_w(0, 63, 32, c("polar_fur", 6))
    cv.hline_w(0, 63, 33, c("granite", 5))
    cv.hline_w(0, 63, 34, c("granite", 1))
    for x in range(0, 64, 8):
        cv.pset_w(x + 3, 32, c("polar_fur", 7))
        cv.pset_w(x + 4, 33, c("glass", 6))

    # Carved Gothic Blind-Arcade Granite Dado (y=35..44, 8px pointed mini-arches!)
    arcade_pat = [
        "45211254",
        "42100124",
        "51033015",
        "51366315",
        "51375315",
        "51344315",
        "51333315",
        "51233215",
        "44444444",
        "22222222",
    ]
    ar_map = {
        "0": c("granite", 1),
        "1": c("granite", 2),
        "2": c("granite", 3),
        "3": c("granite", 4),
        "4": c("granite", 5),
        "5": c("granite", 6),
        "6": c("glass", 5),
        "7": c("glass", 6),
    }
    for dy, pat in enumerate(arcade_pat, start=35):
        for x in range(64):
            cv.pset_w(x, dy, ar_map[pat[(x - 4) % 8]])

    # Stepped Glacial Granite Plinth Base (y=45..47, mod-64 seamless)
    cv.hline_w(0, 63, 45, c("granite", 6))
    for x in range(64):
        cv.pset_w(x, 46, c("granite", 2 if (x + 4) % 16 == 0 else 3))
    cv.hline_w(0, 63, 47, c("granite", 0))

    # Seam-straddling Clustered Pier Plinth Pedestal (x=60..63, 0..3, y=32..47)
    for sx in (60, 61, 62, 63, 0, 1, 2, 3):
        is_edge = sx in (60, 3)
        cv.pset_w(sx, 32, c("polar_fur", 7 if not is_edge else 5))
        cv.pset_w(sx, 33, c("glass", 6 if sx in (62, 63, 0, 1) else 4))
        cv.pset_w(sx, 34, c("granite", 1))
        for y in range(35, 44):
            cv.pset_w(sx, y, c("granite", 2 if is_edge else (6 if sx in (61, 62, 63) else 4)))
        cv.pset_w(sx, 44, c("polar_fur", 6 if not is_edge else 4))
        cv.pset_w(sx, 45, c("granite", 6 if not is_edge else 3))
        cv.pset_w(sx, 46, c("granite", 3 if not is_edge else 1))
        cv.pset_w(sx, 47, c("granite", 0))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 3. sn-f18-in-jarl-dragon-throne.png (48x64, 3x4 — Viking Jarl High-Seat)
#    Carved Dark-Spruce Viking Jarl High-Seat (Hasaeti) on Iron-Studded Granite Dais:
#    - Stepped octagonal fjord-granite dais (x=2..45, y=46..62) with iron straps & studs
#    - Tall carved dark-spruce Hasaeti backrest & gabled golden knotwork pediment
#    - Twin soaring Ondvegissulur stave posts topped with fierce carved Dragon Heads (y=2..15)
#    - Thick arctic-white polar-bear fur pelt + sculpted bear head draped down front step
# =============================================================================
def build_jarl_dragon_throne(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Ground Contact Shadow & Iron-Studded Glacial Granite Dais (x=2..46, y=46..62) ---
    cv.hline(5, 45, 62, c("granite", 0))
    cv.hline(7, 46, 61, c("granite", 0))
    cv.vline(46, 51, 61, c("granite", 0))

    # Outer 3/4 stepped granite platform: horizontal top plane (y=47..55) & front riser (y=56..61)
    for y in range(47, 62):
        chamfer = max(0, 50 - y) if y < 50 else (1 if y == 61 else 0)
        x0 = 2 + chamfer
        x1 = 45 - chamfer
        for x in range(x0, x1 + 1):
            n = hnoise(x, y, 307)
            if x in (x0, x1) or y == 47 or y == 61:
                cv.pset(x, y, c("granite", 0))
            elif y == 48:
                cv.pset(x, y, c("granite", 6 if x < 34 else 5))
            elif y <= 54:
                tone = 5 if (x + y < 82 and n > 75) else 4
                if x > 36 and y > 51:
                    tone = 3
                cv.pset(x, y, c("granite", tone))
            elif y == 55:
                cv.pset(x, y, c("granite", 7 if x < 28 else 6))
            else:
                cv.pset(x, y, c("granite", 3 if (y <= 58 and x < 34) else 2))

    # Ashlar slab joints on 3/4 dais top + forged iron strap brackets & steel rivet studs!
    for jx in (13, 24, 34):
        cv.vline(jx, 49, 54, c("granite", 2))
        cv.vline(jx + 1, 49, 54, c("granite", 6))
    cv.hline(4, 43, 57, c("iron", 2))
    cv.hline(4, 43, 59, c("iron", 1))
    for sx in (6, 12, 18, 29, 35, 41):
        cv.rect(sx, 56, sx + 1, 60, c("iron", 3))
        cv.pset(sx, 56, c("iron", 6))
        cv.pset(sx, 58, c("iron", 7))

    # Inner raised granite throne plinth (x=7..40, y=42..50) with corner iron brackets
    for y in range(42, 51):
        for x in range(7, 41):
            if x in (7, 40) or y in (42, 50):
                cv.pset(x, y, c("granite", 0))
            elif y <= 46:
                cv.pset(x, y, c("granite", 5 if x < 30 else 4))
            elif y == 47:
                cv.pset(x, y, c("granite", 6))
            else:
                cv.pset(x, y, c("granite", 3 if x < 28 else 2))
    for ix in (9, 38):
        cv.vline(ix, 47, 49, c("iron", 5))
        cv.pset(ix, 48, c("iron", 7))

    # --- 3B. Carved Dark-Spruce Hasaeti Throne Backrest & Gabled Pediment (x=9..38, y=6..46) ---
    # Solid tarred-spruce seat box & tall backrest panel (x=12..35, y=14..46)
    for y in range(14, 47):
        for x in range(12, 36):
            if x in (12, 35):
                cv.pset(x, y, c("spruce_dark", 0))
            else:
                plank = (x - 13) % 4 == 0
                cv.pset(x, y, c("spruce_dark", 1 if plank else (3 if x < 26 else 2)))

    # Steeply Pitched 3/4 Carved Gabled Pediment Crest between the Dragon Posts (x=13..34, y=6..21)
    for y in range(6, 22):
        half_w = min(11, (y - 6) + 2)
        xa, xb = 24 - half_w, 23 + half_w
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 6:
                cv.pset(x, y, c("spruce_dark", 0))
            elif x in (xa + 1, xb - 1) or y == 7:
                cv.pset(x, y, c("knot_amber", 6 if x <= 24 else 4))
            else:
                d_sun = math.hypot(x - 23.5, y - 15.0)
                if d_sun <= 2.3:
                    cv.pset(x, y, c("brass", 6 if (x <= 23 and y <= 15) else 4))
                elif d_sun <= 3.4:
                    cv.pset(x, y, c("brass", 2))
                elif ((x + y) % 3 == 0) or ((x - y) % 3 == 0):
                    cv.pset(x, y, c("knot_amber", 5 if x < 25 else 3))
                else:
                    cv.pset(x, y, c("spruce_dark", 2))
    # Carved bronze ridge finial crowning apex of the throne pediment (x=23..24, y=4..6)
    cv.hline(23, 24, 4, c("spruce_dark", 0))
    cv.hline(23, 24, 5, c("brass", 5))

    # Twin Tall Carved Ondvegissulur Stave Pillars (left x=9..13, right x=34..38, y=13..45)
    for px0, is_left in ((9, True), (34, False)):
        for y in range(13, 46):
            cv.pset(px0, y, c("spruce_dark", 0))
            cv.pset(px0 + 4, y, c("spruce_dark", 0))
            if y in (16, 25, 38):
                cv.pset(px0 + 1, y, c("iron", 6 if is_left else 5))
                cv.pset(px0 + 2, y, c("iron", 5))
                cv.pset(px0 + 3, y, c("iron", 3))
            else:
                knot = ((y + (0 if is_left else 1)) % 4) in (1, 2)
                cv.pset(px0 + 1, y, c("knot_amber", 5) if knot else c("spruce_dark", 4))
                cv.pset(px0 + 2, y, c("spruce_dark", 3) if knot else c("knot_amber", 4))
                cv.pset(px0 + 3, y, c("spruce_dark", 2))

    # --- 3C. Twin Outward-Facing Carved Nordic Dragon-Head Post Finials (y=2..14) ---
    dragon_left_rows = [
        ".....ddKKdd.",
        "....dKKGGKKd",
        ".dd.dKGGGGKd",
        "dKKddKGYYGKd",
        "dGGGKKGGGGd.",
        "dGwwwwGGGdd.",
        ".dd..rrwGKd.",
        "..ddwwGGGKd.",
        "...ddddddKd.",
        ".......dGGKd",
        ".......dKKKd",
    ]
    dragon_right_rows = [row[::-1] for row in dragon_left_rows]
    drag_leg = {
        "d": c("spruce_dark", 0),
        "K": c("spruce_dark", 3),
        "G": c("knot_amber", 5),
        "Y": c("fire", 6),
        "w": c("polar_fur", 7),
        "r": c("wool_red", 4),
    }
    cv.draw_glyph_map(2, 2, dragon_left_rows, drag_leg)
    cv.draw_glyph_map(34, 2, dragon_right_rows, drag_leg)
    cv.hline(7, 9, 3, c("knot_amber", 7))
    cv.hline(38, 40, 3, c("knot_amber", 6))

    # --- 3D. Plush White Polar-Bear Fur Pelt Drape & Crimson Wool Trim (x=13..34, y=21..57) ---
    # Madder-crimson Nordic wool seat cloth & brass fringe peeking under fur pelt
    cv.rect(13, 34, 34, 43, c("wool_red", 3))
    cv.hline(13, 34, 42, c("brass", 4))

    # Thick sculpted pure-white Polar-Bear Pelt across backrest (y=21..32) & 3/4 seat (y=33..42)
    for y in range(21, 44):
        inset = 2 if y in (21, 22) else (1 if y in (23, 24) else 0)
        xa, xb = 14 + inset, 33 - inset
        for x in range(xa, xb + 1):
            tuft = hnoise(x // 2, y // 2, 331)
            if x in (xa, xb) or y == 21:
                cv.pset(x, y, c("polar_fur", 0))
            elif y == 32:
                # 3/4 seat-to-backrest fur fold crease for unmistakable chair depth!
                cv.pset(x, y, c("polar_fur", 2 if x % 3 != 0 else 3))
            elif 33 <= y <= 40:
                if y == 33 and x < 31:
                    col = c("polar_fur", 7 if x % 2 == 0 else 6)
                elif tuft > 175 and x < 30:
                    col = c("polar_fur", 7)
                elif tuft > 85:
                    col = c("polar_fur", 6 if x < 29 else 5)
                else:
                    col = c("polar_fur", 4)
                cv.pset(x, y, col)
            elif y < 32:
                col = c("polar_fur", 6 if (tuft > 155 and x < 28) else (5 if tuft > 75 else 3))
                cv.pset(x, y, col)
            else:
                cv.pset(x, y, c("polar_fur", 4 if y == 41 else 2))

    # Cascading Polar-Bear Head, Rounded Ears & Claws Draped Onto Front Granite Dais (x=15..32, y=43..55)
    bear_rows = [
        ".oWWoWWWWWWWWoWWo.",
        "oWsWWsWWWWWWsWWsWo",
        "oWWWWWWWWWWWWWWWWo",
        ".oCWWsWWWWWWsWWCo.",
        ".CCoWWkWWWWkWWoCC.",
        "...oWWWWssWWWWo...",
        "....oWWssssWWo....",
        "....ooWWkkWWoo....",
        "......oWWWWo......",
        ".......oooo.......",
    ]
    bear_leg = {
        "o": c("polar_fur", 0),
        "s": c("polar_fur", 3),
        "W": c("polar_fur", 6),
        "k": c("iron", 0),
        "C": c("iron", 6),
    }
    cv.draw_glyph_map(15, 43, bear_rows, bear_leg)
    cv.hline(20, 27, 45, c("polar_fur", 7))

    # --- 3E. Carved Beast-Paw Spruce Armrests & Iron Ring Pulls (x=8..14 & x=33..39, y=29..47) ---
    for ax0, is_left in ((8, True), (34, False)):
        cv.vline(ax0, 34, 46, c("spruce_dark", 0))
        cv.vline(ax0 + 5, 34, 46, c("spruce_dark", 0))
        for y in range(34, 46):
            cv.pset(ax0 + 1, y, c("spruce_warm", 4 if is_left else 3))
            cv.pset(ax0 + 2, y, c("spruce_dark", 4))
            cv.pset(ax0 + 3, y, c("spruce_dark", 3))
            cv.pset(ax0 + 4, y, c("spruce_dark", 2))
        cv.hline(ax0, ax0 + 5, 46, c("spruce_dark", 0))

        # 3/4 Horizontal Carved Armrest Bar (y=29..33) + Brass Studded Beast-Knuckle Front
        cv.hline(ax0, ax0 + 5, 29, c("spruce_dark", 0))
        cv.hline(ax0 + 1, ax0 + 4, 30, c("knot_amber", 6 if is_left else 5))
        cv.hline(ax0 + 1, ax0 + 4, 31, c("spruce_warm", 4))
        cv.hline(ax0 + 1, ax0 + 4, 32, c("knot_amber", 4))
        cv.hline(ax0, ax0 + 5, 33, c("spruce_dark", 0))
        for ry_a in (30, 31, 32):
            cv.pset(ax0, ry_a, c("spruce_dark", 0))
            cv.pset(ax0 + 5, ry_a, c("spruce_dark", 0))
        cv.pset(ax0 + 2, 31, c("brass", 6))
        cv.pset(ax0 + 3, 31, c("brass", 4))
        # Forged iron ring hanging under front armrest knuckle (y=35..37)
        cv.pset(ax0 + 2, 35, c("iron", 6))
        cv.pset(ax0 + 3, 36, c("iron", 5))
        cv.pset(ax0 + 2, 37, c("iron", 4))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 4. sn-f18-in-meadhall-banquet-table.png (96x48, 6x3 — Spruce Trestle Feast Table)
#    Long 3/4 Nordic Spruce Trestle Banquet Table & Longhouse Bench (96x48):
#    - Broad 3/4 4-plank spruce tabletop (x=3..92, y=9..26) with iron end-cleats & runner
#    - Three heavy cross-braced trestle legs & pegged stretcher beam
#    - Whole glazed roast wild boar on silver platter with tusks & herb garnish (cx=47)
#    - Wrought-iron 3-candle feast candelabrum (cx=66), braided bread loaves, cheese,
#      mead flagon, pewter plates, and 3 foaming brass-rimmed curved drinking horns
#    - Foreground 3/4 spruce longhouse bench (x=11..84, y=33..45) with wolf-fur pelt
# =============================================================================
def build_meadhall_banquet_table(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(96, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Ground Contact Shadows & Rear Bench Back-Edge Hints (y=6..46) ---
    cv.hline(8, 89, 37, c("iron", 0))
    cv.hline(10, 87, 36, c("iron", 1))
    cv.hline(12, 86, 45, c("iron", 0))
    cv.hline(14, 85, 44, c("iron", 1))

    # Two rear longhouse bench segments peeking behind the feast table (y=6..9) for 3/4 depth
    for bx0, bx1 in ((12, 41), (54, 83)):
        cv.hline(bx0, bx1, 6, c("spruce_dark", 0))
        cv.hline(bx0 + 1, bx1 - 1, 7, c("spruce_warm", 4))
        cv.hline(bx0 + 1, bx1 - 1, 8, c("spruce_warm", 2))
        for ry_b in (7, 8):
            cv.pset(bx0, ry_b, c("spruce_dark", 0))
            cv.pset(bx1, ry_b, c("spruce_dark", 0))

    # --- 4B. Heavy Trestle Substructure & Pegged Stretcher Under Table (y=28..37) ---
    cv.hline(14, 81, 31, c("spruce_dark", 4))
    cv.hline(14, 81, 32, c("spruce_dark", 2))
    cv.hline(14, 81, 33, c("spruce_dark", 0))

    # Three sturdy Nordic A-frame trestle legs at x=12..18, x=45..51, x=77..83 (y=28..37)
    for tx0 in (12, 45, 77):
        for y in range(28, 38):
            cv.pset(tx0, y, c("spruce_dark", 0))
            cv.pset(tx0 + 1, y, c("spruce_warm", 3 if y > 29 else 1))
            cv.pset(tx0 + 2, y, c("spruce_dark", 3))
            cv.pset(tx0 + 3, y, c("spruce_dark", 2))
            cv.pset(tx0 + 4, y, c("spruce_dark", 3))
            cv.pset(tx0 + 5, y, c("spruce_dark", 1))
            cv.pset(tx0 + 6, y, c("spruce_dark", 0))
        cv.hline(tx0, tx0 + 6, 37, c("spruce_dark", 0))
        cv.pset(tx0 + 3, 32, c("knot_amber", 6))

    # --- 4C. Broad 3/4 Spruce Plank Tabletop (x=3..92, y=9..28) ---
    for y in range(9, 29):
        for x in range(3, 93):
            if x in (3, 92) or y in (9, 28):
                cv.pset(x, y, c("spruce_dark", 0))
            elif y == 10:
                cv.pset(x, y, c("spruce_warm", 6 if x < 72 else 5))
            elif y <= 25:
                if y in (14, 18, 22):
                    col = c("spruce_warm", 2)
                else:
                    n = hnoise(x // 4, y, 409)
                    col = c("spruce_warm", 5 if (n > 155 and x < 75) else (4 if n > 55 else 3))
                cv.pset(x, y, col)
            elif y == 26:
                cv.pset(x, y, c("spruce_warm", 6 if x < 68 else 5))
            else:
                cv.pset(x, y, c("spruce_warm", 2 if x < 70 else 1))

    # Forged-iron end breadboard cleats & steel rivets on left (x=4..6) & right (x=89..91) ends
    for cx0 in (4, 89):
        cv.rect(cx0, 10, cx0 + 2, 27, c("iron", 3))
        cv.vline(cx0, 10, 27, c("iron", 5))
        cv.vline(cx0 + 2, 10, 27, c("iron", 1))
        for ry_r in (12, 16, 20, 24):
            cv.pset(cx0 + 1, ry_r, c("iron", 7))

    # Embroidered Madder-Crimson & Gold Woven Viking Runner Down Center of Table (x=8..87, y=16..20)
    for x in range(8, 88):
        cv.pset(x, 16, c("brass", 4 if x % 2 == 0 else 2))
        cv.pset(x, 17, c("wool_red", 4))
        cv.pset(x, 18, c("brass", 5) if (x % 6 in (0, 3)) else c("wool_red", 3))
        cv.pset(x, 19, c("wool_red", 2))
        cv.pset(x, 20, c("wool_red", 0))

    # Individual pewter/iron feast trencher plates set along front & rear places!
    for px_c, py_c in ((22.0, 22.8), (64.0, 22.8), (31.0, 12.6)):
        cv.ellipse_fill(px_c, py_c, 3.3, 1.6, c("iron", 1))
        cv.ellipse_fill(px_c, py_c, 2.5, 1.1, c("iron", 5))
        cv.pset(int(px_c - 1), int(py_c), c("iron", 7))

    # --- 4D. Centerpiece: Glazed Roast Wild Boar on Hammered Silver Platter (x=34..59, y=10..24) ---
    cv.ellipse_fill(46.5, 19.0, 12.5, 4.6, c("iron", 0))
    cv.ellipse_fill(46.5, 18.6, 11.5, 3.9, c("iron", 6))
    cv.ellipse_fill(46.5, 18.8, 9.8, 3.0, c("foliage", 3))
    for gx, gy in ((37, 18), (39, 20), (54, 20), (56, 18), (42, 21), (51, 21)):
        cv.pset(gx, gy, c("green", 4))
    # Roasted red apples & golden root garnish around the boar
    for ax_g, ay_g, acol in ((40, 20, c("wool_red", 5)), (53, 20, c("fire", 4)), (47, 21, c("wool_red", 4))):
        cv.pset(ax_g, ay_g, acol)

    boar_rows = [
        "......dddddddddd......",
        "....ddGGGGGGGGGGdd....",
        "..ddGGYYYYGGGGGGGGdd..",
        ".dCCGGYGGGGGccccccccd.",
        "dWrrCCCCCCCCccccccsssd",
        "WddRRRRcccccccssssssd.",
        "...ssssssRRRRssssss...",
    ]
    boar_leg = {
        "d": c("spruce_dark", 0),
        "Y": c("fire", 5),
        "G": c("knot_amber", 6),
        "C": c("knot_amber", 4),
        "c": c("wool_red", 4),
        "s": c("knot_amber", 2),
        "W": c("polar_fur", 7),
        "r": c("wool_red", 5),
        "R": c("wool_red", 3),
    }
    cv.draw_glyph_map(36, 12, boar_rows, boar_leg)

    # --- 4E. Wrought-Iron Three-Candle Feast Candelabrum (x=61..71, y=3..18) ---
    candel_rows = [
        ".5...5...5.",
        "464.464.464",
        ".3...3...3.",
        ".Y...Y...Y.",
        ".Y...Y...Y.",
        ".b...b...b.",
        ".iiiiiiiii.",
        "..iiSSSii..",
        "....iSi....",
        "....iSi....",
        "...iSSSi...",
        "..iiiiiii..",
    ]
    can_leg = {
        "3": c("fire", 3),
        "4": c("fire", 4),
        "5": c("fire", 5),
        "6": c("fire", 6),
        "Y": c("yellow", 5),
        "b": c("brass", 4),
        "i": c("iron", 1),
        "S": c("iron", 5),
    }
    cv.draw_glyph_map(61, 4, candel_rows, can_leg)

    # --- 4F. Braided Nordic Bread Loaves, Cheese Wheel, Mead Flagon & 3 Foaming Drinking Horns ---
    # 1) Left Wooden Trencher with Two Braided Barley/Rye Bread Loaves (x=9..21, y=13..23)
    cv.ellipse_fill(15.0, 19.0, 6.2, 3.2, c("spruce_dark", 0))
    cv.ellipse_fill(15.0, 18.7, 5.4, 2.5, c("spruce_warm", 3))
    for lx, ly in ((13.0, 16.2), (16.2, 18.8)):
        cv.ellipse_fill(lx, ly, 3.2, 2.1, c("knot_amber", 1))
        cv.ellipse_fill(lx, ly - 0.2, 2.5, 1.5, c("knot_amber", 5))
        cv.pset(int(lx - 1), int(ly - 1), c("knot_amber", 7))
        cv.pset(int(lx + 1), int(ly), c("knot_amber", 7))

    # 2) Three Foaming Brass-Rimmed Curved Drinking Horns on Iron Stands!
    horn_rows = [
        "WWWWW...",
        "bBBBb...",
        ".dYYdd..",
        "..dYYKd.",
        "...iiKKd",
        "..i..ddd",
    ]
    horn_leg = {
        "W": c("polar_fur", 7),
        "B": c("brass", 5),
        "b": c("brass", 3),
        "Y": c("knot_amber", 7),
        "K": c("knot_amber", 3),
        "d": c("spruce_dark", 0),
        "i": c("iron", 4),
    }
    for hx, hy in ((22, 11), (26, 19), (73, 19)):
        cv.draw_glyph_map(hx, hy, horn_rows, horn_leg)

    # 3) Right Spread: Golden Cheese Wheel (x=71..78, y=12..17) & Brass-Hooped Oak Mead Flagon (x=80..87)
    cv.ellipse_fill(74.5, 14.8, 3.5, 2.2, c("brass", 1))
    cv.ellipse_fill(74.5, 14.4, 2.8, 1.6, c("brass", 5))
    cv.pset(74, 14, c("fire", 6))

    flagon_rows = [
        ".dWWWWd.",
        ".dBBBBd.",
        ".dKKKKdd",
        "dKKKKKKd",
        "dBBBBBBd",
        "dKKKKKKd",
        "dBBBBBBd",
        ".dddddd.",
    ]
    flagon_leg = {
        "d": c("spruce_dark", 0),
        "W": c("polar_fur", 7),
        "B": c("brass", 4),
        "K": c("knot_amber", 4),
    }
    cv.draw_glyph_map(80, 11, flagon_rows, flagon_leg)

    # Forged steel carving knife beside platter (x=57..61, y=22..23)
    cv.hline(57, 59, 22, c("iron", 7))
    cv.hline(60, 61, 22, c("knot_amber", 4))
    cv.hline(58, 61, 23, c("spruce_dark", 0))

    # --- 4G. Foreground 3/4 Spruce Longhouse Bench with Grey Wolf-Pelt Cushion (x=11..84, y=33..45) ---
    cv.hline(18, 77, 42, c("spruce_dark", 2))
    cv.hline(18, 77, 43, c("spruce_dark", 0))
    for lx0 in (16, 46, 75):
        cv.rect(lx0, 39, lx0 + 4, 44, c("spruce_dark", 2))
        cv.vline(lx0, 39, 44, c("spruce_dark", 0))
        cv.vline(lx0 + 4, 39, 44, c("spruce_dark", 0))
        cv.vline(lx0 + 1, 40, 44, c("spruce_warm", 3))
        cv.hline(lx0, lx0 + 4, 45, c("spruce_dark", 0))

    for y in range(33, 40):
        for x in range(11, 85):
            if x in (11, 84) or y in (33, 39):
                cv.pset(x, y, c("spruce_dark", 0))
            elif y <= 36:
                cv.pset(x, y, c("spruce_warm", 5 if (y == 34 and x < 68) else 4))
            elif y == 37:
                cv.pset(x, y, c("spruce_warm", 6 if x < 65 else 5))
            else:
                cv.pset(x, y, c("spruce_warm", 2))
    for bx_c in (13, 82):
        cv.vline(bx_c, 34, 38, c("iron", 5))
        cv.pset(bx_c, 35, c("iron", 7))

    # Draped Silver-Grey Wolf Pelt Cushion across middle of bench (x=34..60, y=33..41)
    for y in range(33, 42):
        for x in range(34, 61):
            wave = hnoise(x // 2, 0, 463) % 3
            if y > 38 + wave:
                continue
            if x in (34, 60) or y == 33 or y == 38 + wave:
                cv.pset(x, y, c("wolf_fur", 0))
            else:
                t = hnoise(x, y, 479)
                cv.pset(x, y, c("wolf_fur", 6 if t > 185 else (5 if t > 95 else 3)))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 5. sn-f18-in-longhouse-hearth-pit.png (64x48, 4x3 — Longhouse Central Hearth-Pit)
#    Curb-Stone Longhouse Central Fire-Pit (Langeldar) with Wrought-Iron Spit Frame,
#    Blazing Logs, Hanging Belly-Forged Iron Stew Cauldron & Soup Ladle:
#    - 3/4 sunken fjord-granite curb-stone pit (x=4..59, y=19..44) with bevelled blocks
#    - Sunken charcoal/ember bed, crossed split-spruce firewood logs & blazing hearth fire
#    - Twin wrought-iron dragon-scroll spit uprights (x=11 & x=52) + crossbar (y=6..8)
#    - Hanging round-bellied cast-iron cauldron brimming with savory golden stew + ladle
# =============================================================================
def build_longhouse_hearth_pit(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Ground Contact Shadow & Sunken Ash/Ember Bed (x=4..60, y=19..46) ---
    cv.hline(7, 59, 45, c("granite", 0))
    cv.hline(6, 60, 44, c("granite", 0))
    cv.vline(60, 25, 44, c("granite", 0))

    # Sunken dark soot & glowing ember bed inside pit (x=9..54, y=23..38)
    cv.rect(9, 23, 54, 38, c("spruce_dark", 0))
    cv.ellipse_fill(31.5, 32.0, 20.0, 5.5, c("wool_red", 1))
    cv.ellipse_fill(31.5, 32.2, 15.5, 4.2, c("fire", 0))
    for ex in range(15, 49, 2):
        ey = 30 + (hnoise(ex, 1, 503) % 5)
        cv.pset(ex, ey, c("fire", 2 if ex % 4 == 0 else 1))

    # --- 5B. Rear & Side Dressed Fjord-Granite Curb Stones (y=19..40) ---
    for y in range(19, 26):
        chamfer = 2 if y == 19 else (1 if y == 20 else 0)
        xa, xb = 5 + chamfer, 58 - chamfer
        for x in range(xa, xb + 1):
            joint = (x % 9 == 0)
            if x in (xa, xb) or y == 19:
                cv.pset(x, y, c("granite", 0))
            elif y <= 22:
                cv.pset(x, y, c("granite", 2 if joint else (6 if y == 20 else 5)))
            else:
                dist_f = abs(x - 31.5)
                if joint:
                    cv.pset(x, y, c("spruce_dark", 1))
                elif dist_f < 11:
                    cv.pset(x, y, c("knot_amber", 5 if y == 24 else 4))
                elif dist_f < 19:
                    cv.pset(x, y, c("knot_amber", 3))
                else:
                    cv.pset(x, y, c("granite", 2))

    # Left (x=4..10) & Right (x=53..59) 3/4 Side Curb-Stone Walls (y=21..40)
    for sx0, is_left in ((4, True), (53, False)):
        for y in range(21, 41):
            joint_y = (y % 6 == 0)
            for dx in range(7):
                x = sx0 + dx
                if dx in (0, 6):
                    cv.pset(x, y, c("granite", 0))
                elif joint_y:
                    cv.pset(x, y, c("granite", 2))
                elif (is_left and dx == 5) or (not is_left and dx == 1):
                    cv.pset(x, y, c("knot_amber", 4 if 26 <= y <= 35 else 2))
                else:
                    cv.pset(x, y, c("granite", 6 if dx <= 2 else (5 if dx <= 4 else 4)))

    # --- 5C. Blazing Split-Spruce Firewood Logs & Layered Hearth Flames (x=14..49, y=24..37) ---
    log_segments = [
        (15, 34, 29, 29),
        (48, 34, 34, 29),
        (18, 31, 45, 35),
        (20, 35, 43, 31),
    ]
    for x0, y0, x1, y1 in log_segments:
        cv.line(x0, y0 + 1, x1, y1 + 1, c("spruce_dark", 0))
        cv.line(x0, y0, x1, y1, c("spruce_dark", 2))
        cv.line(x0, y0 - 1, x1, y1 - 1, c("knot_amber", 3))
    for lx, ly in ((15, 34), (48, 34), (20, 35), (43, 35)):
        cv.rect(lx - 1, ly - 1, lx + 1, ly + 1, c("knot_amber", 5))
        cv.pset(lx, ly, c("fire", 3))

    # Vivid Multi-Tongued Hearth Flames licking up beneath & beside the cauldron
    hearth_flames = [
        "....4...5.......5...4....",
        "...353.464..5..464.353...",
        "..246435653464356534642..",
        ".13565466655655666456531.",
        ".12456666666666666665421.",
        "..123455665565566554321..",
    ]
    hf_leg = {
        "1": c("fire", 1),
        "2": c("fire", 2),
        "3": c("fire", 3),
        "4": c("fire", 4),
        "5": c("fire", 5),
        "6": c("fire", 6),
    }
    cv.draw_glyph_map(19, 27, hearth_flames, hf_leg)
    # Rising golden hearth sparks beside cauldron
    for spx, spy in ((19, 23), (44, 22), (17, 26), (46, 25)):
        cv.pset(spx, spy, c("fire", 5))

    # --- 5D. Foreground 3/4 Granite Curb Wall (x=4..59, y=36..44) ---
    for y in range(36, 45):
        chamfer = 1 if y == 44 else 0
        xa, xb = 4 + chamfer, 59 - chamfer
        for x in range(xa, xb + 1):
            joint = ((x + 3) % 9 == 0)
            if x in (xa, xb) or y in (36, 44):
                cv.pset(x, y, c("granite", 0))
            elif y <= 38:
                if joint:
                    cv.pset(x, y, c("granite", 2))
                elif ((x + 3) % 9 == 1):
                    cv.pset(x, y, c("granite", 7))
                else:
                    cv.pset(x, y, c("granite", 6 if x < 44 else 5))
            elif y == 39:
                cv.pset(x, y, c("granite", 3 if joint else 7))
            else:
                if joint:
                    cv.pset(x, y, c("granite", 1))
                else:
                    cv.pset(x, y, c("granite", 3 if (y <= 41 and x < 45) else 2))

    # --- 5E. Wrought-Iron Spit Frame (Twin Forged Uprights + Crossbar, x=8..55, y=3..38) ---
    for ux in (11, 52):
        cv.rect(ux - 2, 35, ux + 2, 37, c("iron", 2))
        cv.hline(ux - 2, ux + 2, 35, c("iron", 5))
        cv.line(ux - 2, 35, ux, 28, c("iron", 3))
        cv.line(ux + 2, 35, ux, 28, c("iron", 1))
        for y in range(5, 36):
            cv.pset(ux - 1, y, c("iron", 0))
            cv.pset(ux, y, c("iron", 6 if y % 3 == 0 else 4))
            cv.pset(ux + 1, y, c("iron", 1))
            if y in (16, 23):
                # Spit height-adjustment iron hooks forged onto inner side of uprights
                hook_dx = 2 if ux < 32 else -2
                cv.pset(ux + hook_dx, y, c("iron", 5))
        dir_s = -1 if ux < 32 else 1
        cv.pset(ux, 4, c("iron", 6))
        cv.pset(ux + dir_s, 3, c("iron", 5))
        cv.pset(ux + dir_s * 2, 4, c("iron", 6))
        cv.pset(ux + dir_s * 2, 5, c("iron", 3))
        cv.pset(ux + dir_s, 6, c("iron", 5))

    # Horizontal Wrought-Iron Spit Crossbar (x=8..55, y=6..8) + Central Chain & Hook
    cv.hline(8, 55, 6, c("iron", 6))
    cv.hline(8, 55, 7, c("iron", 3))
    cv.hline(8, 55, 8, c("iron", 0))
    # Forged S-hooks hanging on left & right of crossbar (x=18, x=46)
    for hx_s in (18, 46):
        cv.vline(hx_s, 8, 11, c("iron", 5))
        cv.pset(hx_s + 1, 11, c("iron", 6))
    for y in range(8, 13):
        cv.pset(31, y, c("iron", 6 if y % 2 == 0 else 3))
        cv.pset(32, y, c("iron", 1))

    # --- 5F. Hanging Belly-Forged Iron Stew Cauldron & Long Soup Ladle (x=21..45, y=9..30) ---
    for x in range(23, 41):
        by = 10 + int(round(((x - 31.5) / 8.5) ** 2 * 5.0))
        cv.pset(x, by, c("iron", 5 if x < 33 else 3))
        if x in (23, 40) or by <= 11:
            cv.pset(x, by + 1, c("iron", 0))

    for y in range(16, 30):
        t = (y - 16) / 13.0
        half_w = int(round(7.5 + math.sin(t * math.pi) * 3.2))
        if y <= 17:
            half_w = 9
        xa, xb = 32 - half_w, 31 + half_w
        for x in range(xa, xb + 1):
            dx_n = (x - 31.5) / max(1.0, half_w)
            if x in (xa, xb) or y == 29:
                cv.pset(x, y, c("iron", 0))
            elif y == 28 and abs(dx_n) < 0.65:
                cv.pset(x, y, c("fire", 3 if abs(dx_n) < 0.35 else 2))
            elif y == 27 and abs(dx_n) < 0.55:
                cv.pset(x, y, c("knot_amber", 3 if abs(dx_n) < 0.3 else 2))
            elif y == 20:
                cv.pset(x, y, c("iron", 6 if (x % 3 == 0 and dx_n < 0.4) else 3))
            else:
                tone = 5 if dx_n < -0.35 else (4 if dx_n < 0.0 else (2 if dx_n < 0.45 else 1))
                cv.pset(x, y, c("iron", tone))
    # Forged iron ring handles on left & right cauldron ears (x=21, 42, y=18..20)
    cv.vline(21, 18, 20, c("iron", 5))
    cv.vline(42, 18, 20, c("iron", 3))

    # 3/4 Open Cauldron Rim & Rich Bubbling Savory Stew (cx=31.5, cy=17.2)
    cv.ellipse_fill(31.5, 17.2, 9.2, 2.8, c("iron", 0))
    cv.ellipse_fill(31.5, 17.2, 8.2, 2.1, c("iron", 5))
    cv.ellipse_fill(31.5, 17.4, 7.2, 1.6, c("fire", 3))
    for sx, sy, scol in (
        (27, 17, c("fire", 5)),
        (29, 17, c("fire", 6)),
        (31, 18, c("knot_amber", 6)),
        (33, 17, c("foliage", 4)),
        (30, 17, c("foliage", 5)),
        (35, 18, c("fire", 5)),
    ):
        cv.pset(sx, sy, scol)

    # Long Carved-Wood & Iron Soup Ladle resting diagonally out of stew pot ((34,18)->(44,9))
    cv.ellipse_fill(34.0, 18.0, 1.8, 1.0, c("iron", 6))
    cv.line(35, 17, 44, 10, c("spruce_dark", 0))
    cv.line(35, 16, 44, 9, c("knot_amber", 6))
    cv.pset(44, 9, c("brass", 5))
    # Subtle rising steam wisps above cauldron bail (x=27..35, y=8..9)
    cv.pset(27, 9, c("glass", 6))
    cv.pset(36, 8, c("glass", 6))

    # Wrought-iron fire poker resting across front-right granite curb (x=45..56, y=37..39)
    cv.line(45, 37, 56, 39, c("iron", 5))
    cv.line(45, 38, 56, 40, c("iron", 0))
    cv.pset(56, 39, c("brass", 4))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 6. sn-f18-in-polar-pelt-fur-bed.png (64x48, 4x3 — Spruce Bedstead & Foot Chest)
#    Heavy Carved Nordic Spruce Bedstead piled with thick white polar-bear /
#    grey wolf fur blankets, red wool bolster & iron-bound carved chest at foot:
#    - Left/Center (x=3..47, y=4..42): Heavy dark-spruce 3/4 bedstead with tall carved
#      dragon-knotwork headboard (x=3..11), plump crimson wool bolster (x=10..19),
#      layered silver-grey wolf fur + thick tufted white polar-bear fur pelt drape
#    - Right/Foot (x=44..61, y=20..45): Iron-bound carved Nordic spruce foot chest
# =============================================================================
def build_polar_pelt_fur_bed(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 6A. Ground Contact Shadows Beneath Bedstead & Foot Chest (y=40..46) ---
    cv.hline(5, 49, 42, c("iron", 0))
    cv.hline(7, 48, 41, c("iron", 1))
    cv.hline(45, 61, 45, c("iron", 0))
    cv.hline(46, 61, 44, c("iron", 1))

    # --- 6B. Carved Dark-Spruce Bedstead Rear Frame & Tall Headboard (x=3..47, y=4..42) ---
    # Rear-right bedpost (x=43..47, y=10..32) & Carved Rear Side-Rail (x=9..45, y=12..15)
    cv.rect(43, 10, 47, 32, c("spruce_dark", 2))
    cv.vline(43, 10, 32, c("spruce_dark", 0))
    cv.vline(47, 10, 32, c("spruce_dark", 0))
    cv.vline(44, 11, 31, c("spruce_warm", 4))
    cv.hline(43, 47, 10, c("spruce_dark", 0))
    cv.hline(44, 46, 11, c("brass", 5))

    for x in range(9, 45):
        cv.pset(x, 12, c("spruce_dark", 0))
        cv.pset(x, 13, c("spruce_warm", 5))
        cv.pset(x, 14, c("knot_amber", 4 if x % 4 != 0 else 6))
        cv.pset(x, 15, c("spruce_dark", 2))

    # Tall Carved Nordic Headboard at Left (x=3..11, y=4..35) with Dragon-Scroll Crest!
    cv.rect(6, 4, 10, 24, c("spruce_dark", 3))
    cv.vline(6, 4, 24, c("spruce_dark", 0))
    cv.vline(10, 4, 24, c("spruce_dark", 0))
    cv.hline(6, 10, 4, c("spruce_dark", 0))
    cv.hline(7, 9, 5, c("brass", 6))
    cv.hline(6, 10, 6, c("brass", 4))
    cv.pset(6, 5, c("spruce_dark", 0))
    cv.pset(10, 5, c("spruce_dark", 0))
    cv.vline(7, 7, 22, c("knot_amber", 5))

    # 3/4 Slanted Carved Urnes-Knotwork Headboard Panel spanning rear post (6,9) -> front post (3,21)
    for y in range(9, 35):
        cv.hline(5, 10, y, c("spruce_dark", 2))
        if (y % 4) in (1, 2):
            cv.pset(7, y, c("knot_amber", 5))
            cv.pset(8, y, c("knot_amber", 6))
        elif y % 4 == 3:
            cv.pset(6, y, c("spruce_warm", 4))
        cv.pset(5, y, c("spruce_dark", 0))

    # Base linen mattress sheet & madder-crimson turn-down edge (x=9..45, y=15..34)
    cv.rect(9, 15, 45, 34, c("polar_fur", 4))
    cv.rect(18, 15, 22, 33, c("wool_red", 3))  # crimson wool sheet fold beside bolster!

    # --- 6C. Plump Dyed Madder-Red Nordic Wool Bolster Pillow (x=10..19, y=14..33) ---
    for y in range(14, 34):
        inset = 2 if y in (14, 33) else (1 if y in (15, 32) else 0)
        xa, xb = 10 + inset, 19 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y in (14, 33):
                cv.pset(x, y, c("wool_red", 0))
            elif y >= 28:
                d_end = math.hypot(x - 14.5, y - 30.2)
                if d_end <= 1.2:
                    cv.pset(x, y, c("brass", 5))
                elif d_end <= 2.6:
                    cv.pset(x, y, c("wool_red", 4))
                else:
                    cv.pset(x, y, c("wool_red", 2))
            else:
                tone = 5 if x in (12, 13) else (4 if x <= 15 else (3 if x <= 17 else 2))
                cv.pset(x, y, c("wool_red", tone))
    for by_b in (18, 24):
        cv.hline(11, 18, by_b, c("brass", 4))
        cv.pset(13, by_b, c("brass", 6))
        cv.pset(14, by_b, c("brass", 6))

    # --- 6D. Layered Grey Wolf Fur Blanket & Thick White Polar-Bear Pelt (x=19..45, y=14..40) ---
    # 1) Silvery-Grey Nordic Wolf-Fur Under-Blanket covering foot/right half (x=27..45, y=14..36)
    for y in range(14, 37):
        for x in range(27, 46):
            tail_hang = hnoise(x // 2, 0, 607) % 3
            max_y = 33 + tail_hang if x <= 43 else 32
            if y > max_y:
                continue
            if y in (14, max_y) or x == 45:
                cv.pset(x, y, c("wolf_fur", 0))
            else:
                tuft = hnoise(x, y // 2, 619)
                tone = 6 if (tuft > 190 and y < 27) else (5 if tuft > 110 else (4 if tuft > 50 else 2))
                cv.pset(x, y, c("wolf_fur", tone))

    # 2) Thick Plush Pure-White Polar-Bear Fur Top Pelt (x=19..39, y=14..40, cascading over front rail!)
    for y in range(14, 41):
        for x in range(19, 40):
            drape_len = (hnoise(x // 2, 1, 641) % 5) if 21 <= x <= 36 else 0
            max_y = 34 + drape_len
            right_edge = 38 + (1 if (y // 3) % 2 == 0 else 0) - (1 if y in (14, 15, 33, 34) else 0)
            if y > max_y or x > right_edge:
                continue
            if y in (14, max_y) or x in (19, right_edge):
                cv.pset(x, y, c("polar_fur", 0))
                continue
            tuft = hnoise((x + y // 2) // 2, y // 2, 653)
            detail = (x * 3 + y * 5) % 7
            if y >= 34:
                col = c("polar_fur", 6 if detail in (1, 2) else (4 if y < max_y - 1 else 2))
            elif tuft > 170 or detail == 0:
                col = c("polar_fur", 7 if x < 33 else 6)
            elif tuft > 85:
                col = c("polar_fur", 6 if y < 26 else 5)
            else:
                col = c("polar_fur", 4 if y < 29 else 3)
            cv.pset(x, y, col)

    # --- 6E. Carved Front Bed Rail (where exposed) & Heavy Front-Left Corner Post (y=19..42) ---
    for x in range(8, 46):
        drape_len = (hnoise(x // 2, 1, 641) % 5) if 21 <= x <= 36 else 0
        wolf_hang = (hnoise(x // 2, 0, 607) % 3) if 27 <= x <= 43 else 0
        for ry, rcol in (
            (33, c("spruce_dark", 0)),
            (34, c("spruce_warm", 5)),
            (35, c("knot_amber", 5 if x % 4 in (1, 2) else 3)),
            (36, c("spruce_dark", 3)),
            (37, c("spruce_dark", 1)),
            (38, c("spruce_dark", 0)),
        ):
            covered_white = (19 <= x <= 39) and (ry <= 34 + drape_len)
            covered_wolf = (27 <= x <= 43) and (ry <= 33 + wolf_hang)
            if not (covered_white or covered_wolf):
                cv.pset(x, ry, rcol)

    # Heavy Front-Left Carved Spruce Corner Post (x=3..8, y=19..42) with brass finial & iron strap
    for y in range(21, 43):
        cv.pset(3, y, c("spruce_dark", 0))
        cv.pset(4, y, c("spruce_warm", 5))
        cv.pset(5, y, c("knot_amber", 5 if y % 4 in (1, 2) else 3))
        cv.pset(6, y, c("spruce_dark", 3))
        cv.pset(7, y, c("spruce_dark", 1))
        cv.pset(8, y, c("spruce_dark", 0))
    cv.hline(3, 8, 42, c("spruce_dark", 0))
    cv.hline(4, 7, 19, c("spruce_dark", 0))
    cv.hline(4, 7, 20, c("brass", 6))
    cv.hline(3, 8, 21, c("brass", 4))
    cv.pset(3, 20, c("spruce_dark", 0))
    cv.pset(8, 20, c("spruce_dark", 0))
    cv.rect(4, 34, 7, 37, c("iron", 4))
    cv.pset(5, 35, c("iron", 7))

    # --- 6F. Iron-Bound Carved Nordic Spruce Chest at Foot of Bed (x=44..61, y=20..44) ---
    for y in range(20, 45):
        inset = 1 if y in (20, 21) else 0
        xa, xb = 44 + inset, 61 - inset
        for x in range(xa, xb + 1):
            is_strap = x in (47, 48, 57, 58)
            if x in (xa, xb) or y in (20, 44):
                cv.pset(x, y, c("spruce_dark", 0))
            elif y == 31:
                cv.pset(x, y, c("iron", 6) if is_strap else c("spruce_warm", 6))
            elif y == 32:
                cv.pset(x, y, c("spruce_dark", 0))
            elif y < 31:
                if is_strap:
                    cv.pset(x, y, c("iron", 6 if (x in (47, 57) and y < 28) else 4))
                else:
                    cv.pset(x, y, c("spruce_warm", 5 if y <= 25 else 4))
            else:
                if is_strap:
                    cv.pset(x, y, c("iron", 5 if x in (47, 57) else 3))
                elif 51 <= x <= 54 and 32 <= y <= 37:
                    if (x in (52, 53)) and (y in (34, 35)):
                        cv.pset(x, y, c("brass", 5 if y == 34 else 2))
                    else:
                        cv.pset(x, y, c("iron", 6))
                else:
                    knot_c = ((x + y) % 3 == 0) and (35 <= y <= 41)
                    cv.pset(x, y, c("knot_amber", 5) if knot_c else c("spruce_dark", 3 if x < 55 else 2))

    # Gleaming steel rivets along chest's wrought-iron straps + side iron ring handle!
    for rx_c in (47, 57):
        for ry_c in (23, 28, 35, 41):
            cv.pset(rx_c, ry_c, c("iron", 7))
    cv.vline(61, 35, 38, c("iron", 4))
    cv.pset(60, 36, c("iron", 6))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# CLI Entry Point — Stage, Verify (pv=0, av=0, #000000=0, mod-64 seam), Emit PNGs
# =============================================================================
BUILDERS = [
    ("sn-f18-in-wall-stave-meadhall.png", build_wall_stave_meadhall, True),
    ("sn-f18-in-wall-frost-sanctum.png", build_wall_frost_sanctum, True),
    ("sn-f18-in-jarl-dragon-throne.png", build_jarl_dragon_throne, False),
    ("sn-f18-in-meadhall-banquet-table.png", build_meadhall_banquet_table, False),
    ("sn-f18-in-longhouse-hearth-pit.png", build_longhouse_hearth_pit, False),
    ("sn-f18-in-polar-pelt-fur-bed.png", build_polar_pelt_fur_bed, False),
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
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
    default_pieces = repo_root / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"

    ap = argparse.ArgumentParser(
        description="Generate F40 Snow-North Seamless Indoor Walls & Mead-Hall Interiors A (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to snow-north.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_snow_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f40_snownorth_") as tmp:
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
