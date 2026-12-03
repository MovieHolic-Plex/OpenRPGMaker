#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F26 — Prehistoric Seamless Indoor Walls & Chieftain Lodge Interiors A
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/prehistoric.json (pv=0, av=0, #000000=0, zero text):

  1. pr-f18-in-wall-cave-mural.png        (64x48, 4x3, structure) — Torchlit Limestone Cavern Indoor Wall (mod-64 seamless, 100% opaque)
  2. pr-f18-in-wall-hide-lodge.png        (64x48, 4x3, structure) — Chieftain Lodge Stitched Mammoth-Hide & Lashed-Log Wall (mod-64 seamless, 100% opaque)
  3. pr-f18-in-chieftain-bone-throne.png  (48x64, 3x4, furniture) — Mammoth-Skull & Twin Ivory-Tusk Chieftain Throne on Basalt Dais
  4. pr-f18-in-central-hearth-cauldron.png(64x48, 4x3, furniture) — Ringed-Basalt Clan Fire-Pit & Lashed Bone Tripod Stew Cauldron
  5. pr-f18-in-pelt-sleeping-platform.png (64x48, 4x3, furniture) — Raised Log-and-Rawhide Sleeping Bed with Bear/Mammoth Fur Pelts
  6. pr-f18-in-feast-slab-table.png       (64x48, 4x3, furniture) — Split-Redwood Slab Feast Table with Roast Rib-Rack, Fruit & Bone Goblets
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


def load_prehistoric_ramps(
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

    # Semantic prehistoric material aliases mapped 100% to exact prehistoric.json colors:
    ramps["ivory"] = [
        ramps["straw"][0],     # 0: deep bone crevice shadow
        ramps["cream"][1],     # 1: aged bone shadow
        ramps["cream"][2],     # 2: warm bone mid-shadow
        ramps["cream"][3],     # 3: bleached mammoth bone body
        ramps["cream"][4],     # 4: sunlit ivory
        ramps["cream"][5],     # 5: bright polished tusk
        ramps["cream"][6],     # 6: ivory specular highlight
    ]
    ramps["basalt"] = [
        ramps["kuro"][0],      # 0: volcanic basalt contour (#0d141f)
        ramps["kuro"][1],      # 1: deep basalt shadow
        ramps["kuro"][2],      # 2: dark slate basalt
        ramps["kuro"][3],      # 3: basalt mid-plane
        ramps["kuro"][4],      # 4: sunlit basalt facet
        ramps["kuro"][5],      # 5: basalt bevel highlight
        ramps["kuro"][6],      # 6: sharp flint/basalt rim glint
    ]
    ramps["limestone"] = [
        ramps["ibushi"][0],    # 0: cavern fissure contour
        ramps["ibushi"][1],    # 1: deep damp rock shadow
        ramps["ibushi"][2],    # 2: dark cavern limestone
        ramps["ibushi"][3],    # 3: limestone mid-shadow
        ramps["ibushi"][4],    # 4: limestone rock face
        ramps["ibushi"][5],    # 5: lit limestone shelf
        ramps["ibushi"][6],    # 6: warm chalky limestone highlight
        ramps["ibushi"][7],    # 7: pale calcite edge
    ]
    ramps["ochre"] = [
        ramps["aka"][0],       # 0: charred red-ochre contour
        ramps["aka"][1],       # 1: deep terracotta shadow
        ramps["aka"][2],       # 2: dark red-ochre clay
        ramps["aka"][3],       # 3: rich iron-oxide ochre
        ramps["aka"][4],       # 4: warm red-ochre body
        ramps["aka"][5],       # 5: sunlit ochre clay
        ramps["aka"][6],       # 6: pale kaolin-ochre rim
    ]
    ramps["hide"] = [
        ramps["cha"][0],       # 0: dark hide seam contour
        ramps["cha"][1],       # 1: deep leather shadow
        ramps["cha"][2],       # 2: smoked hide shadow
        ramps["cha"][3],       # 3: tanned mammoth hide
        ramps["cha"][4],       # 4: warm buckskin mid
        ramps["cha"][5],       # 5: lit tawny hide
        ramps["cha"][6],       # 6: soft chamois highlight
        ramps["cha"][7],       # 7: pale stretched buckskin
    ]
    ramps["redwood"] = [
        ramps["darkwood"][0],  # 0: bark/heartwood contour (#130d13)
        ramps["floorwood"][0], # 1: deep split redwood shadow
        ramps["floorwood"][1], # 2: rich dark heartwood
        ramps["floorwood"][2], # 3: warm redwood grain
        ramps["floorwood"][3], # 4: planed redwood slab top
        ramps["floorwood"][4], # 5: sunlit amber redwood
        ramps["floorwood"][5], # 6: blonde sapwood highlight
    ]
    ramps["fire"] = [
        ramps["red"][1],       # 0: deep coal crimson
        ramps["red"][3],       # 1: glowing red ember
        ramps["orange"][2],    # 2: deep flame orange
        ramps["orange"][3],    # 3: bright hearth orange
        ramps["orange"][4],    # 4: golden flame tongue
        ramps["orange"][5],    # 5: incandescent amber-yellow
        ramps["yellow"][5],    # 6: white-hot flame core
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to prehistoric.json tuples."""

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
# 1. pr-f18-in-wall-cave-mural.png (64x48, 4x3 — Torchlit Limestone Cavern Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 top rock overhang shelf & jagged stalactite brow (mod-64)
#    - Seamless vertical limestone pillar straddling seam x=60..63, 0..3
#    - Torchlit smoothed limestone mural alcove (x=5..45, y=8..37)
#    - Red/white ochre Lascaux steppe-bison & spear-hunter mural silhouettes (ZERO letters!)
#    - Lit femur-bone wall torch (x=48..57, y=10..33) casting warm amber rock glow
#    - Mossy damp cavern rock plinth & baseboard (y=38..47, mod-64 seamless)
# =============================================================================
def build_wall_cave_mural(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. Base Limestone Cavern Rock Strata with Radial Torchlight Warmth (y=0..47) ---
    # Torch flame light center at (52, 14) warms nearby limestone into ochre-cedar tones!
    torch_cx, torch_cy = 52.0, 14.5
    for y in range(48):
        for x in range(64):
            # Shortest horizontal wrap-around distance to torch on mod-64 torus!
            dx_raw = abs(x - torch_cx)
            dx_torus = min(dx_raw, 64.0 - dx_raw)
            dist = math.hypot(dx_torus, (y - torch_cy) * 1.15)
            # Periodic mod-64 rock strata wave + fine pixel facet grain
            wave = math.sin((x / 64.0) * math.tau * 2.0 + y * 0.22) * 1.4
            n = hnoise(x % 64, y, 101)
            grain = -1 if n < 52 else (1 if n > 205 else 0)

            if y <= 4:
                # 3/4 Top Rock Overhang Shelf (y=0..4)
                if y == 0:
                    cv.pset_w(x, y, c("limestone", 0))
                elif y == 1:
                    cv.pset_w(x, y, c("limestone", 6 if (n & 3) else 5))
                elif y in (2, 3):
                    idx = 5 + (1 if y == 2 and n > 140 else 0) + (grain if y == 3 else 0)
                    cv.pset_w(x, y, c("limestone", max(4, min(6, idx))))
                else:
                    # y == 4: chiseled overhang lip before stalactite brow
                    cv.pset_w(x, y, c("limestone", 3 if n < 128 else 4))
            else:
                # Vertical cavern limestone face (y=5..47)
                if dist < 9.5:
                    # Intense warm golden-amber torchlight halo on rock
                    idx = 5 if dist < 5.5 else 4
                    cv.pset_w(x, y, c("hide", min(7, idx + max(0, grain))))
                elif dist < 18.5:
                    # Warm cedar-limestone transition wash
                    idx = 4 if dist < 13.5 else 3
                    cv.pset_w(x, y, c("cedar", max(2, min(5, idx + grain))))
                elif dist < 29.0:
                    # Soft torch-grazed warm cavern stone
                    base_i = 4 if (y + wave) < 28 else 3
                    cv.pset_w(x, y, c("limestone", max(2, min(5, base_i + grain))))
                else:
                    # Cooler shadowed cavern limestone further from torch
                    base_i = 3 if (y + wave) < 26 else 2
                    cv.pset_w(x, y, c("limestone", max(1, min(4, base_i + grain))))

    # --- 1B. Top 3/4 Overhang Fissures & Hanging Stalactite Brow (y=1..10, mod-64 seamless) ---
    # Natural diagonal fractures across the 3/4 horizontal ceiling ledge (y=1..4)
    for fx in (7, 19, 33, 47, 60):
        cv.pset_w(fx, 1, c("limestone", 3))
        cv.pset_w(fx + 1, 2, c("limestone", 2))
        cv.pset_w(fx + 1, 3, c("limestone", 3))
        cv.pset_w(fx + 2, 1, c("limestone", 6))

    # Jagged overhanging rock brow & mini stalactites casting deep ceiling shadow (y=4..10)
    brow_depths = [
        7, 8, 6, 5, 6, 7, 9, 7, 6, 5, 6, 8, 6, 5, 5, 6,
        7, 6, 5, 5, 6, 8, 6, 5, 5, 6, 7, 5, 5, 6, 8, 6,
        5, 5, 6, 7, 6, 5, 5, 6, 8, 7, 5, 5, 6, 7, 6, 5,
        6, 7, 6, 5, 6, 8, 7, 6, 5, 6, 8, 9, 8, 7, 7, 7,
    ]
    for x, b_end in enumerate(brow_depths):
        # Lit upper brow ridge at y=4, stepped stone teeth down to b_end, deep shadow below
        cv.pset_w(x, 4, c("limestone", 5 if x % 3 else 4))
        for yy in range(5, b_end):
            tone = 3 if yy == 5 else (2 if yy < b_end - 1 else 1)
            cv.pset_w(x, yy, c("limestone", tone))
        cv.pset_w(x, b_end, c("limestone", 0))
        cv.pset_w(x, b_end + 1, c("limestone", 1))

    # --- 1C. Seamless Cavern Rock Buttress Straddling x=59..63, 0..4 (mod-64) ---
    buttress_spans = [
        (6, 12, 60, 66),
        (13, 21, 61, 66),
        (22, 30, 60, 65),
        (31, 39, 59, 66),
    ]
    for y0, y1, xa, xb in buttress_spans:
        for y in range(y0, y1 + 1):
            for x in range(xa, xb + 1):
                if x == xa:
                    # Left edge illuminated by nearby wall torch at x=52!
                    cv.pset_w(x, y, c("cedar", 4 if y < 24 else 3))
                elif x == xa + 1:
                    cv.pset_w(x, y, c("limestone", 4 if (y % 5) else 3))
                elif x >= xb - 1:
                    cv.pset_w(x, y, c("limestone", 1 if x == xb else 2))
                else:
                    cv.pset_w(x, y, c("limestone", 3 if ((x + y) % 3) else 2))
    # Horizontal strata cracks across the seam buttress so left/right connect organically
    for sy in (11, 19, 27, 35):
        cv.hline_w(60, 65, sy, c("limestone", 1))
        cv.hline_w(60, 64, sy + 1, c("limestone", 4))

    # --- 1D. Smoothed Ochre-Stained Mural Rock Panel & Cracks (x=6..44, y=9..36) ---
    for y in range(10, 36):
        x_left = 6 + (1 if y in (10, 35) else 0)
        x_right = 44 - (1 if y in (10, 35) else 0)
        for x in range(x_left, x_right + 1):
            n = hnoise(x, y, 211)
            # Warm prepared cave-wall rock ground rubbed with pale ochre earth
            if x > 35:
                col = c("cedar", 4 if n > 95 else 3)
            elif x > 20:
                col = c("cedar", 3 if n > 110 else 2)
            else:
                col = c("soil", 3 if n > 90 else 2)
            cv.pset_w(x, y, col)
    # Subtle natural rock fissures behind mural (drawn BEFORE pigment so ochre paints over cracks!)
    cv.line(12, 10, 16, 16, c("limestone", 1))
    cv.line(31, 9, 28, 14, c("limestone", 1))
    cv.line(23, 31, 26, 36, c("limestone", 1))

    # --- 1E. Lascaux-Style Red/White Ochre Steppe-Bison & Hunter Mural (ZERO letters!) ---
    # 1) Sacred Ochre Stenciled 5-Finger Handprint in upper-left mural corner (x=8..14, y=10..16)
    hand_rows = [
        "..W.W.W..",
        ".r.W.W.W.",
        ".WrWWWWW.",
        "..rWWWWr.",
        "..rrWWrr.",
        "...rrrr..",
    ]
    hand_leg = {
        "r": c("ochre", 4),
        "W": c("ivory", 5),
    }
    cv.draw_glyph_map(7, 10, hand_rows, hand_leg, wrap_x=True)

    # 2) Dynamic Running Prehistoric Spear-Hunter Silhouette (x=7..19, y=19..32)
    hunter_rows = [
        "....WW......",
        "...WWWW.....",
        "..W.rrrW....",
        ".W..rrrrW...",
        "....rrrr....",
        "...rr..rr...",
        "..rr....rr..",
        ".rr......rr.",
        ".W........W.",
    ]
    hunter_leg = {
        "W": c("ivory", 5),     # white chalk head, hands & feet accents
        "r": c("ochre", 3),     # red-ochre painted hunter torso & running legs
    }
    cv.draw_glyph_map(7, 21, hunter_rows, hunter_leg, wrap_x=True)
    # Thrusting bone/flint hunting spear held by hunter + high arc spear above bison!
    cv.line(9, 25, 19, 21, c("ivory", 5), wrap_x=True)
    cv.pset_w(20, 21, c("ivory", 6))
    cv.line(16, 13, 22, 14, c("ochre", 5), wrap_x=True)
    cv.pset_w(23, 14, c("ivory", 6))

    # 3) Charging Ice-Age Steppe Bison / Humped Bull Mural (x=22..44, y=14..32)
    #    Rich iron-oxide red ochre body, charcoal dorsal spine, white-kaolin horns & hump highlight!
    bison_rows = [
        "...W...W..............",
        "..W...W.dd............",
        "..WW.ddHHHHdd.........",
        "...ddHRRRRRRRRdd......",
        "..dRRRRRoOOOOORRRdd...",
        ".dKWRRRRoOOOOOOORRRd..",
        ".dRRRRRRoOOOOOOOORRRdd",
        "..ddRRRRoOOOOOOOORRR.d",
        "...ddRRRRRRRRRRRRRR..d",
        "....ddRRRRWWWWWRRR....",
        ".....dRRR......RRR....",
        "....ddRR........RRd...",
        "...dd..dd......dd.dd..",
        "..WW....WW....WW...WW.",
    ]
    bison_leg = {
        "W": c("ivory", 6),     # white kaolin chalk horns, eye, belly & hooves
        "K": c("ochre", 0),     # dark charcoal nostril/muzzle accent
        "d": c("ochre", 0),     # charcoal-manganese dorsal contour
        "H": c("ochre", 5),     # bright ochre-kaolin shoulder hump highlight
        "R": c("ochre", 3),     # rich iron-oxide red ochre body pigment
        "o": c("ochre", 4),     # warm red-ochre flank
        "O": c("rooftile", 4),  # golden-ochre sunlit rib shading
    }
    cv.draw_glyph_map(22, 16, bison_rows, bison_leg, wrap_x=True)

    # --- 1F. Lit Femur-Bone Wall Torch & Lashed Stone Sconce (x=47..57, y=9..33) ---
    # Soot smudge on rock above torch flame (x=50..54, y=7..10)
    for sx in range(50, 55):
        cv.pset_w(sx, 8, c("basalt", 1))
        if 51 <= sx <= 53:
            cv.pset_w(sx, 9, c("basalt", 0))

    # Roaring Multi-Tongued Cavern Torch Flame (x=49..56, y=9..18)
    flame_rows = [
        "...o....",
        "..oYo...",
        ".rYYYo..",
        ".oYWYo..",
        "roYWWYor",
        "roYYYYor",
        ".roYYor.",
        "..rrrr..",
    ]
    flame_leg = {
        "r": c("fire", 1),
        "o": c("fire", 3),
        "Y": c("fire", 5),
        "W": c("fire", 6),
    }
    cv.draw_glyph_map(49, 10, flame_rows, flame_leg, wrap_x=True)
    # Floating glowing ember sparks above flame
    cv.pset_w(48, 11, c("fire", 4))
    cv.pset_w(56, 9, c("fire", 5))
    cv.pset_w(54, 7, c("fire", 2))

    # Pitch-wrapped resin torch head (x=50..54, y=18..20)
    cv.rect_w(50, 18, 54, 20, c("darkwood", 1))
    cv.hline_w(51, 53, 18, c("fire", 2))
    cv.hline_w(50, 54, 20, c("straw", 3))

    # Chiseled basalt wall ring-bracket (x=48..55, y=23..26) + angled femur-bone torch shaft
    cv.rect_w(48, 24, 55, 26, c("basalt", 2))
    cv.hline_w(48, 55, 24, c("basalt", 4))
    cv.hline_w(48, 55, 26, c("basalt", 0))
    # Bleached femur-bone torch handle angled slightly forward out of bracket (y=21..32)
    for ty in range(21, 32):
        cv.pset_w(51, ty, c("ivory", 5))
        cv.pset_w(52, ty, c("ivory", 4))
        cv.pset_w(53, ty, c("ivory", 2))
    #Sinew X-lashing across bracket & twin bone condyle knobs at bottom of femur (y=31..33)
    cv.hline_w(50, 54, 25, c("straw", 4))
    cv.pset_w(52, 24, c("ivory", 5))
    cv.rect_w(50, 31, 54, 32, c("ivory", 4))
    cv.pset_w(50, 31, c("ivory", 5))
    cv.pset_w(54, 32, c("ivory", 2))

    # --- 1G. Mossy Cavern Rock Ledge & Damp Limestone Baseboard (y=37..47, mod-64 seamless) ---
    moss_profile = [
        39, 38, 38, 39, 40, 39, 38, 37, 38, 39, 40, 39, 38, 38, 39, 40,
        39, 38, 37, 38, 39, 40, 40, 39, 38, 38, 39, 40, 39, 38, 37, 38,
        39, 40, 39, 38, 38, 39, 40, 39, 38, 38, 39, 40, 39, 38, 38, 39,
        40, 39, 38, 38, 39, 40, 39, 38, 37, 38, 39, 39, 38, 38, 39, 39,
    ]
    for x, my in enumerate(moss_profile):
        n = hnoise(x, my, 307)
        # Lush clustered emerald cavern moss cushion along projecting 3/4 plinth ledge
        cv.pset_w(x, my - 1, c("moss", 0))
        cv.pset_w(x, my, c("green", 4 if (n & 1) else 3))
        cv.pset_w(x, my + 1, c("green", 3 if (n & 2) else 2))
        cv.pset_w(x, my + 2, c("moss", 2 if (n & 4) else 1))
        if x % 5 in (1, 2):
            cv.pset_w(x, my + 3, c("green", 2))
            cv.pset_w(x, my + 4, c("moss", 1))
        # Damp dark cavern boulder courses down to y=47 (100% opaque, mod-64)
        for by in range(my + 3, 48):
            if cv.pget_w(x, by) not in (c("green", 2), c("moss", 1)):
                b_idx = 3 if (by == my + 3 and n > 110) else (2 if by < 46 else 1)
                cv.pset_w(x, by, c("basalt", b_idx))
        cv.pset_w(x, 47, c("basalt", 0))

    # Mortar crevices between fitted base boulders (wrapping seamlessly mod-64)
    for jx in (5, 16, 27, 39, 51, 62):
        cv.vline_w(jx, 42, 46, c("basalt", 0))
        cv.vline_w(jx + 1, 42, 45, c("basalt", 3))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 2. pr-f18-in-wall-hide-lodge.png (64x48, 4x3 — Chieftain Mammoth-Hide Lodge Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..6: 3/4 debarked cedar/redwood top header log lashed with rawhide cord
#    - Curved mammoth rib-bone post straddling seam x=61..63, 0..2 + framing ribs
#    - Stretched tawny mammoth-hide panels with vertical & horizontal sinew X-lacing
#    - Central hung giant-elk / stag skull & sweeping palmate antler trophy (x=18..45)
#    - Geometric red-ochre & bone-chalk chevron dado border (y=33..39, ZERO letters!)
#    - Lashed redwood base sill log & basalt draft foundation (y=40..47, mod-64)
# =============================================================================
def build_wall_hide_lodge(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. 3/4 Top Lashed-Redwood Header Log Cornice (y=0..6, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("redwood", 0))
    for x in range(64):
        n = hnoise(x, 2, 401)
        # 3/4 Top horizontal rounded timber face (y=1..3)
        cv.pset_w(x, 1, c("redwood", 6 if (n & 3) == 0 else 5))
        cv.pset_w(x, 2, c("redwood", 5 if n > 90 else 4))
        cv.pset_w(x, 3, c("redwood", 4 if n > 110 else 3))
        # Rounded front log belly & underside shadow (y=4..6)
        cv.pset_w(x, 4, c("redwood", 3 if (x % 9) else 2))
        cv.pset_w(x, 5, c("redwood", 1))
        cv.pset_w(x, 6, c("redwood", 0))

    # Rawhide lashings wrapped around top header beam at x=14..16, 47..49, and seam 62..65
    for lx in (14, 47, 62):
        for dx in range(3):
            cv.pset_w(lx + dx, 1, c("ivory", 5))
            cv.pset_w(lx + dx, 2, c("straw", 4 if dx != 2 else 3))
            cv.pset_w(lx + dx, 3, c("straw", 3 if dx == 0 else 2))
            cv.pset_w(lx + dx, 4, c("straw", 2))
            cv.pset_w(lx + dx, 5, c("straw", 1))

    # --- 2B. Stretched Mammoth-Hide Wall Panels & Suede Grain (y=7..32, mod-64) ---
    for y in range(7, 33):
        for x in range(64):
            # Panel bays: Left (3..15), Center Trophy Bay (16..47), Right (48..60)
            n = hnoise(x, y, 419)
            grain = 1 if n > 210 else (-1 if n < 45 else 0)
            # Subtle taut drum-like hide shading (warmer sunlit upper-center, deeper near seams)
            edge_dist = min(abs(x - 15), abs(x - 48), min(x, 64 - x))
            if y <= 8:
                idx = 2  # tucked under header log shadow
            elif edge_dist <= 2:
                idx = 3 + max(0, grain)
            elif y < 18:
                idx = 6 + (1 if (n > 175 and edge_dist > 5) else 0) + min(0, grain)
            elif y < 27:
                idx = 5 + grain
            else:
                idx = 4 + min(0, grain)
            cv.pset_w(x, y, c("hide", max(2, min(7, idx))))

    # Horizontal sinew lacing tying top edge of mammoth hide to header beam (y=7..8)
    for sx in range(4, 60, 4):
        cv.pset_w(sx, 7, c("hide", 0))
        cv.pset_w(sx + 1, 8, c("ivory", 5))
        cv.pset_w(sx + 2, 7, c("ivory", 4))

    # --- 2C. Vertical Patchwork Seams with Crisp Sinew X-Lacing (x=13..17 & x=45..49) ---
    for seam_x in (15, 47):
        # Dark recessed leather seam channel so 5x5 ivory sinew X-stitches pop unmistakably!
        cv.rect_w(seam_x - 2, 7, seam_x + 2, 32, c("hide", 2))
        cv.vline_w(seam_x, 7, 32, c("hide", 0))
        cv.vline_w(seam_x + 3, 7, 32, c("hide", 6))
        # Repeating 6px-tall crisp 5x5 Sinew X-Lacing cross-stitches!
        for sy in range(9, 29, 6):
            for step_s in range(5):
                cv.pset_w(seam_x - 2 + step_s, sy + step_s, c("ivory", 4))
                cv.pset_w(seam_x + 2 - step_s, sy + step_s, c("ivory", 6))
            # Dark awl punch holes beside stitch tips
            for hx, hy in ((seam_x - 2, sy), (seam_x + 2, sy), (seam_x - 2, sy + 4), (seam_x + 2, sy + 4)):
                cv.pset_w(hx, hy, c("ivory", 5))

    # --- 2D. Geometric Red-Ochre & Bone-Chalk Tribal Dado Frieze (y=33..39, mod-64, ZERO letters!) ---
    cv.hline_w(0, 63, 33, c("hide", 0))
    cv.hline_w(0, 63, 34, c("ochre", 5))
    cv.rect_w(0, 35, 63, 38, c("ochre", 2))
    cv.hline_w(0, 63, 39, c("hide", 0))
    # 8px-periodic mod-64 Zigzag Chevron & Diamond Ochre Motif (8 repeats x 8px = 64px exact!)
    frieze_tile = [
        "W..rr..W",
        ".W.RR.W.",
        "..WRRW..",
        "rr.WW.rr",
    ]
    frieze_leg = {
        "W": c("ivory", 5),
        "R": c("ochre", 5),
        "r": c("ochre", 0),
    }
    for rep_x in range(0, 64, 8):
        cv.draw_glyph_map(rep_x, 35, frieze_tile, frieze_leg, wrap_x=True)

    # --- 2E. Lashed Horizontal Sill Log & Basalt Baseboard (y=40..47, mod-64 seamless) ---
    for x in range(64):
        n = hnoise(x, 42, 433)
        cv.pset_w(x, 40, c("redwood", 5 if (n & 3) == 0 else 4))
        cv.pset_w(x, 41, c("redwood", 4 if n > 100 else 3))
        cv.pset_w(x, 42, c("redwood", 3))
        cv.pset_w(x, 43, c("redwood", 2))
        cv.pset_w(x, 44, c("redwood", 1))
        cv.pset_w(x, 45, c("basalt", 3 if (x % 8) else 1))
        cv.pset_w(x, 46, c("basalt", 2 if n > 85 else 1))
        cv.pset_w(x, 47, c("basalt", 0))
    # Rawhide sill-log lashings aligned with vertical seams
    for lx in (14, 46):
        for dx in range(3):
            cv.vline_w(lx + dx, 40, 44, c("straw", 4 if dx == 0 else 2))
            cv.pset_w(lx + dx, 40, c("ivory", 5))

    # --- 2F. Curved Mammoth Rib-Bone Posts Straddling Seam (x=61..63, 0..2) + Arch Ribs ---
    for y in range(2, 45):
        # Slight inward organic rib bow near mid-wall
        bow = 1 if 12 <= y <= 30 else 0
        rx0 = 61 + bow
        cv.pset_w(rx0 - 1, y, c("ivory", 0))
        cv.pset_w(rx0, y, c("ivory", 6 if y < 22 else 5))
        cv.pset_w(rx0 + 1, y, c("ivory", 4))
        cv.pset_w(rx0 + 2, y, c("ivory", 3))
        cv.pset_w(rx0 + 3, y, c("ivory", 1))
        cv.pset_w(rx0 + 4, y, c("ivory", 0))

    # Diagonal curved rib-bone knee braces arcing from seam post up into header beam!
    for step in range(8):
        # Right-side of seam post curving up-right (x=3..10, y=13..6)
        cv.pset_w(3 + step, 13 - step, c("ivory", 5))
        cv.pset_w(3 + step, 14 - step, c("ivory", 3))
        cv.pset_w(3 + step, 15 - step, c("ivory", 1))
        # Left-side of seam post curving up-left (x=60..53, y=13..6)
        cv.pset_w(60 - step, 13 - step, c("ivory", 4))
        cv.pset_w(60 - step, 14 - step, c("ivory", 2))
        cv.pset_w(60 - step, 15 - step, c("ivory", 0))

    # Rawhide X-lashing collar binding the seam rib-bone post at top (y=4..7), dado (y=33..36) & base (y=40..43)
    for cy_band in (5, 34, 41):
        cv.rect_w(61, cy_band, 65, cy_band + 2, c("straw", 3))
        cv.hline_w(61, 65, cy_band, c("ivory", 5))
        cv.hline_w(61, 65, cy_band + 2, c("straw", 1))

    # --- 2G. Hung Giant-Stag / Megaloceros Antler Trophy (x=18..45, y=8..29) ---
    # 1) Charred-redwood & ochre-bordered shield mount behind skull (x=27..36, y=14..26)
    mount_rows = [
        "..dddd..",
        ".dRRRRd.",
        "dRwwwwRd",
        "dRwwwwRd",
        "dRwwwwRd",
        "dRwwwwRd",
        "dRwwwwRd",
        "dRwwwwRd",
        ".dRRRRd.",
        "..dddd..",
    ]
    mount_leg = {
        "d": c("redwood", 0),
        "R": c("ochre", 4),
        "w": c("redwood", 2),
    }
    cv.draw_glyph_map(28, 15, mount_rows, mount_leg, wrap_x=True)

    # 2) Sweeping Palmate Multi-Tine Antlers & Bleached Stag Skull (x=18..45, y=8..27)
    trophy_rows = [
        "..W.....W..............W.....W..",
        ".WW....WW....W....W....WW....WW.",
        ".WWs..sWW...WW....WW...WWs..sWW.",
        "..WWssWWW..sWW....WWs..WWWssWW..",
        "...WWWWWWssWWs....sWWssWWWWWW...",
        "....sWWWWWWWWs....sWWWWWWWWs....",
        "......ssWWWWWdWWWWdWWWWWss......",
        ".........sssWWWWWWWWsss.........",
        "............WIIIIIIW............",
        "............dKKWWKKd............",
        ".............WIIIIW.............",
        ".............sIIIIs.............",
        "..............WIWW..............",
        "..............sKKs..............",
    ]
    trophy_leg = {
        "W": c("ivory", 6),
        "I": c("ivory", 4),
        "s": c("ivory", 2),
        "d": c("ivory", 0),
        "K": c("redwood", 0),   # hollow eye sockets & nasal aperture
    }
    cv.draw_glyph_map(16, 9, trophy_rows, trophy_leg, wrap_x=True)

    # Hanging red-ochre feather & bone-bead fetishes dangling from left & right antler beams!
    for fx in (21, 42):
        cv.vline_w(fx, 19, 23, c("straw", 4))
        cv.pset_w(fx, 22, c("ivory", 6))
        cv.pset_w(fx, 24, c("ochre", 4))
        cv.pset_w(fx - 1, 25, c("ochre", 5))
        cv.pset_w(fx, 25, c("ochre", 3))
        cv.pset_w(fx, 26, c("ochre", 1))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 3. pr-f18-in-chieftain-bone-throne.png (48x64, 3x4 — Chieftain Mammoth-Skull Throne)
#    Imposing Mammoth-Skull & Twin Ivory-Tusk Chieftain Throne draped with
#    striped saber-cat / tiger pelt on stepped volcanic basalt dais:
#    - Stepped polygonal basalt dais (x=2..45, y=46..62) with ochre war triangles
#    - Fanned mammoth rib-bone halo & colossal mammoth skull crest (y=2..28)
#    - Twin sweeping ivory tusks bound with crimson-ochre sinew bands (x=3..44)
#    - Plush striped saber-cat pelt with fanged head draped across seat onto dais
# =============================================================================
def build_chieftain_bone_throne(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Stepped Polygonal Volcanic Basalt Dais (x=2..46, y=45..62) ---
    # Soft bottom-right floor contact shadow (kuro[0], zero #000000!)
    cv.hline(5, 45, 62, c("basalt", 0))
    cv.hline(7, 46, 61, c("basalt", 0))
    cv.vline(46, 51, 61, c("basalt", 0))

    # Outer polygonal 3/4 basalt dais top plane (y=46..55) & chiselled front riser (y=56..61)
    for y in range(46, 62):
        chamfer = max(0, 49 - y) if y < 49 else (1 if y == 61 else 0)
        x0 = 2 + chamfer
        x1 = 45 - chamfer
        for x in range(x0, x1 + 1):
            n = hnoise(x, y, 503)
            if x in (x0, x1) or y == 46 or y == 61:
                cv.pset(x, y, c("basalt", 0))
            elif y == 47:
                cv.pset(x, y, c("basalt", 5 if x < 34 else 4))
            elif y <= 54:
                # 3/4 Horizontal basalt platform top surface with stone facet variation
                tone = 4 if (x + y < 82 and n > 70) else 3
                if x > 36 and y > 51:
                    tone = 2
                cv.pset(x, y, c("basalt", tone))
            elif y == 55:
                # Crisp 3/4 bullnose step highlight along front lip of basalt dais
                cv.pset(x, y, c("basalt", 5 if x < 35 else 4))
            else:
                # Vertical chiselled basalt front riser (y=56..60)
                tone = 2 if (y <= 58 and x < 36) else 1
                cv.pset(x, y, c("basalt", tone))

    # Carved polygonal basalt slab joints on dais top + red-ochre clan chevron marks on riser
    for jx in (12, 24, 35):
        cv.vline(jx, 48, 54, c("basalt", 1))
        cv.vline(jx + 1, 48, 54, c("basalt", 4))
        cv.vline(jx, 56, 60, c("basalt", 0))
    for tx in (7, 15, 32, 39):
        cv.pset(tx, 57, c("ochre", 4))
        cv.hline(tx - 1, tx + 1, 58, c("ochre", 3))
        cv.pset(tx, 59, c("ivory", 5))

    # Raised inner throne plinth step (x=7..40, y=41..49)
    for y in range(41, 50):
        for x in range(7, 41):
            if x in (7, 40) or y in (41, 49):
                cv.pset(x, y, c("basalt", 0))
            elif y <= 45:
                cv.pset(x, y, c("basalt", 4 if x < 30 else 3))
            elif y == 46:
                cv.pset(x, y, c("basalt", 5))
            else:
                cv.pset(x, y, c("basalt", 2 if x < 30 else 1))

    # --- 3B. Fanned Mammoth Rib-Bone Backrest Frame & Hardwood Core (x=9..38, y=5..44) ---
    # Heavy smoked-redwood & bone throne seat-box core (x=11..36, y=22..46)
    for y in range(22, 47):
        for x in range(11, 37):
            if x in (11, 36):
                cv.pset(x, y, c("redwood", 0))
            else:
                cv.pset(x, y, c("redwood", 2 if x < 28 else 1))

    # Seven fanned bleached mammoth ribs radiating behind the skull crown!
    rib_rays = [
        (18, 22, 9, 9),
        (19, 20, 12, 5),
        (21, 18, 16, 3),
        (23, 17, 23, 2),
        (26, 18, 31, 3),
        (28, 20, 35, 5),
        (29, 22, 38, 9),
    ]
    for x0, y0, x1, y1 in rib_rays:
        cv.line(x0 - 1, y0, x1 - 1, y1, c("ivory", 5))
        cv.line(x0, y0, x1, y1, c("ivory", 3))
        cv.line(x0 + 1, y0, x1 + 1, y1, c("ivory", 1))
        cv.pset(x1, y1, c("ivory", 6))

    # --- 3C. Plush Striped Saber-Cat / Tiger Pelt Draped Over Seat & Front Step (x=12..35, y=24..58) ---
    # 1) Upper backrest & 3/4 cushioned seat pelt (x=13..34, y=24..45)
    for y in range(24, 46):
        for x in range(13, 35):
            n = hnoise(x, y, 521)
            # 3/4 Seat bend at y=33..41 (brightest horizontal fur plane!)
            if 33 <= y <= 40:
                fur_col = c("fire", 4 if (x < 28 and n > 80) else 3)
                if n > 205:
                    fur_col = c("fire", 5)
            elif y < 33:
                fur_col = c("rooftile", 4 if x < 27 else 3)
            else:
                fur_col = c("rooftile", 3 if x < 26 else 2)

            # Bold jagged tiger / saber-cat stripes!
            stripe_wave = (y + abs(x - 23) // 2) % 5
            if stripe_wave == 0 and 15 <= x <= 32 and (x + y) % 3 != 0:
                fur_col = c("redwood", 0)
            elif (x in (13, 14, 33, 34)) and y >= 28:
                # Cream-white belly fur fringe along pelt edges!
                fur_col = c("ivory", 5 if x < 24 else 4)
            cv.pset(x, y, fur_col)

    # 2) Cascading Saber-Cat Head Trophy & Twin Ivory Sabre-Fangs on Front Dais (x=16..31, y=43..58)
    saber_rows = [
        "..wOOOOOOOOOOw..",
        ".wOOddOOOOddOOw.",
        ".OOdOOOOOOOdOOO.",
        "..OOddOOOOddOO..",
        "..OOkkOOOOkkOO..",
        "...OOYYYYYYOO...",
        "...sOOkkkkOOs...",
        "....FFsrrsFF....",
        "....FF.ss.FF....",
        "....FW....WF....",
        ".....W....W.....",
    ]
    saber_leg = {
        "w": c("ivory", 5),
        "O": c("fire", 3),
        "Y": c("fire", 5),
        "d": c("redwood", 0),   # dark tiger forehead stripes
        "k": c("basalt", 0),    # fierce squinting eyes & nose leather
        "r": c("ochre", 3),     # open roar muzzle
        "s": c("ivory", 2),
        "F": c("ivory", 5),     # long curved saber-cat canine fangs!
        "W": c("ivory", 6),
    }
    cv.draw_glyph_map(16, 44, saber_rows, saber_leg)

    # --- 3D. Femur-Bone & Lashed-Log Armrests (x=9..15 & x=32..38, y=29..47) ---
    for ax0, is_left in ((9, True), (33, False)):
        # Vertical bone front post supporting armrest (y=34..46)
        cv.vline(ax0 + 1, 34, 46, c("ivory", 5 if is_left else 4))
        cv.vline(ax0 + 2, 34, 46, c("ivory", 4 if is_left else 3))
        cv.vline(ax0 + 3, 34, 46, c("ivory", 2))
        cv.vline(ax0, 34, 46, c("ivory", 0))
        cv.vline(ax0 + 4, 34, 46, c("ivory", 0))
        # 3/4 Horizontal Femur-Bone Armrest Top Bar (y=29..33)
        cv.rect(ax0, 30, ax0 + 5, 33, c("ivory", 4 if is_left else 3))
        cv.hline(ax0, ax0 + 4, 30, c("ivory", 6 if is_left else 5))
        cv.hline(ax0, ax0 + 5, 29, c("ivory", 0))
        cv.hline(ax0, ax0 + 5, 34, c("straw", 3))  # rawhide lashing under armrest knob
        # Knobby bone joint ball at front of armrest
        cv.rect(ax0 - (1 if is_left else 0), 30, ax0 + (2 if is_left else 5), 33, c("ivory", 5))
        cv.pset(ax0, 30, c("ivory", 6))

    # --- 3E. Colossal Mammoth-Skull Crown Backrest (x=12..35, y=4..29) ---
    skull_rows = [
        "......dddddddddddd......",
        "....ddWWWWWWWWWWWWdd....",
        "...dWWIIIIrrrrIIIIWWd...",
        "..dWIIIIIrRRRRrIIIIIWd..",
        ".dWWIIIIrrRRRRrrIIIIWWd.",
        ".dWIIIIIIrRRRRrIIIIIIWd.",
        ".dWWIIIIIIIIIIIIIIIIWWd.",
        "dWWWddddIIIIIIIIddddWWWd",
        "dWWdKKKKdIIIIIIIdKKKKdWd",
        "dWWdKKKKdIIdddIIdKKKKdWd",
        ".dWWddddIIdKKKdIIddddWd.",
        "..dWWIIIIIdKKKdIIIIIWd..",
        "..dWWIIIIIIdddIIIIIIWd..",
        "..dWWWIIIIsWWWsIIIIWWd..",
        ".dWWWWsIIsWWWWWsIIsWWWd.",
        ".dWIIWWssWWsssWWssWWIIWd",
        ".dWIIIWWWWd...dWWWWIIIWd",
        "..dWIIIWWd.....dWWIIIWd.",
        "..ddWWWWd.......dWWWWdd.",
    ]
    skull_leg = {
        "d": c("ivory", 0),
        "s": c("ivory", 2),
        "I": c("ivory", 4),
        "W": c("ivory", 5),
        "K": c("basalt", 0),    # deep hollow mammoth eye sockets & central nasal cavity
        "r": c("ochre", 2),     # sacred red-ochre sun-diamond war paint on cranium
        "R": c("ochre", 4),
    }
    cv.draw_glyph_map(12, 5, skull_rows, skull_leg)
    # Specular ivory highlights on cranium dome & zygomatic arches
    cv.hline(18, 26, 6, c("ivory", 6))
    cv.pset(15, 11, c("ivory", 6))

    # --- 3F. Sweeping Twin Spiraling Mammoth Ivory Tusks (x=3..15 & x=32..44, y=10..36) ---
    # Two-pass rendering (Pass 1: continuous ivory[0] contour; Pass 2: smooth continuous ivory fill
    # + crimson-ochre sinew war-bands) so tusks sweep cleanly with zero internal segment lines!
    tusk_pts_left = [
        (14, 22, 2), (13, 24, 2), (12, 26, 2), (11, 29, 2), (10, 31, 2),
        (8, 33, 2), (6, 33, 2), (5, 31, 2), (4, 28, 2), (4, 25, 2),
        (4, 22, 2), (5, 19, 2), (6, 16, 1), (7, 13, 1), (8, 11, 1),
    ]
    # Pass 1: Continuous dark ivory[0] outer silhouette
    for lx, ly, rad in tusk_pts_left:
        rx = 47 - lx
        r_out = rad + 1
        for dy in range(-r_out, r_out + 1):
            for dx in range(-r_out, r_out + 1):
                if dx * dx + dy * dy <= r_out * r_out - 1:
                    cv.pset(lx + dx, ly + dy, c("ivory", 0))
                    cv.pset(rx - dx, ly + dy, c("ivory", 0))

    # Pass 2: Smooth gleaming ivory core + crimson-ochre war-bindings
    for idx_t, (lx, ly, rad) in enumerate(tusk_pts_left):
        rx = 47 - lx
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad:
                    if idx_t in (3, 8):
                        col_l = c("ochre", 5 if (dx + dy <= 0) else 3)
                        col_r = c("ochre", 5 if (-dx + dy <= 0) else 3)
                    else:
                        col_l = c("ivory", 6 if (dx + dy < 0) else (4 if dy <= 0 else 2))
                        col_r = c("ivory", 6 if (dx + dy < 0) else (4 if dy <= 0 else 2))
                    cv.pset(lx + dx, ly + dy, col_l)
                    cv.pset(rx - dx, ly + dy, col_r)
    # Gleaming sharp ivory tusk tips!
    cv.pset(8, 10, c("ivory", 6))
    cv.pset(39, 10, c("ivory", 6))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 4. pr-f18-in-central-hearth-cauldron.png (64x48, 4x3 — Clan Fire-Pit & Bone Tripod)
#    Indoor Ringed-Basalt Clan Fire-Pit & Lashed Bone Tripod suspending a
#    bubbling red-ochre clay stew pot:
#    - 3/4 elliptical ring of 12 sculpted basalt boulders (cx=31.5, cy=35)
#    - Rear tripod bone leg behind pot + roaring ember & split-log fire bed
#    - Globular red-ochre coiled terracotta cauldron with kaolin chevron band
#    - 3/4 open mouth brimming with bubbling golden broth, marrow bone & steam
#    - Twin front lashed mammoth-bone tripod legs & rawhide apex lashing
# =============================================================================
def build_central_hearth_cauldron(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Ground Contact Shadow & Ash Pit Floor (cx=31.5, cy=35.5) ---
    cv.ellipse_fill(32.5, 37.0, 27.0, 9.8, c("basalt", 0))
    cv.ellipse_fill(31.5, 35.5, 24.5, 8.5, c("basalt", 1))
    # Dark soot & glowing ash bed inside the basalt ring
    cv.ellipse_fill(31.5, 35.0, 19.5, 6.2, c("redwood", 0))
    cv.ellipse_fill(31.5, 35.2, 16.5, 5.0, c("ochre", 1))

    # --- 4B. Rear-half Basalt Ring Boulders (y < 35, illuminated on inner face by firelight!) ---
    def draw_basalt_boulder(bx: float, by: float, rx: float, ry: float, inner_dir_y: int) -> None:
        x0, x1 = int(bx - rx - 1), int(bx + rx + 1)
        y0, y1 = int(by - ry - 1), int(by + ry + 1)
        for y in range(max(0, y0), min(47, y1) + 1):
            for x in range(max(0, x0), min(63, x1) + 1):
                nd = ((x - bx) / rx) ** 2 + ((y - by) / ry) ** 2
                if nd <= 1.05:
                    if nd >= 0.78:
                        cv.pset(x, y, c("basalt", 0))
                    else:
                        # Firelight glow on side facing pit center (31.5, 35.0)
                        to_fire = (31.5 - x) * (bx - 31.5) < 0 or (inner_dir_y > 0 and y > by + 0.5)
                        if inner_dir_y > 0 and y >= by + 0.8:
                            cv.pset(x, y, c("ochre", 4 if nd < 0.45 else 3))
                        elif y < by - 0.5 and x <= bx + 1:
                            # 3/4 Top sunlit basalt facet!
                            cv.pset(x, y, c("basalt", 5 if nd < 0.35 else 4))
                        elif y < by + 0.8:
                            cv.pset(x, y, c("basalt", 3))
                        else:
                            cv.pset(x, y, c("basalt", 2 if x < bx else 1))

    rear_stones = [
        (10.0, 33.0, 4.6, 3.2),
        (16.0, 29.5, 4.8, 3.0),
        (23.5, 27.5, 5.0, 2.8),
        (31.5, 27.0, 5.2, 2.8),
        (39.5, 27.5, 5.0, 2.8),
        (47.0, 29.5, 4.8, 3.0),
        (53.0, 33.0, 4.6, 3.2),
    ]
    for bx, by, rx, ry in rear_stones:
        draw_basalt_boulder(bx, by, rx, ry, inner_dir_y=1)

    # --- 4C. Rear Center Mammoth-Bone Tripod Leg (planted at (32, 26) -> apex (31, 4)) ---
    for y in range(5, 28):
        t = (y - 5) / 22.0
        lx = int(round(31.5 + t * 0.8))
        cv.pset(lx - 2, y, c("ivory", 0))
        cv.pset(lx - 1, y, c("ivory", 3))
        cv.pset(lx, y, c("ivory", 2))
        cv.pset(lx + 1, y, c("ivory", 1))
        cv.pset(lx + 2, y, c("ivory", 0))

    # --- 4D. Charred Split Firewood Logs & Incandescent Hearth Flames (x=14..49, y=28..39) ---
    # Crisscrossed charred split logs with glowing ember fissures
    log_segments = [
        (15, 36, 29, 32),
        (48, 36, 34, 32),
        (18, 32, 45, 37),
        (20, 38, 43, 33),
    ]
    for x0, y0, x1, y1 in log_segments:
        cv.line(x0, y0 - 1, x1, y1 - 1, c("fire", 2))
        cv.line(x0, y0, x1, y1, c("redwood", 1))
        cv.line(x0, y0 + 1, x1, y1 + 1, c("redwood", 0))

    # Bed of glowing coals & dancing curved hearth flames licking around the cauldron base!
    coal_rows = [
        "..o....oYYYYYo....o..",
        ".oYo.roYYWWWWWYYor.oYo",
        ".rYYroYYWWWWWWWYYorYYr",
        "rroYYYYYYWWWWWYYYYYYorr",
        "rrooYYYYYYYYYYYYYYYoorr",
        ".rrrrooooooooooooorrrr.",
    ]
    coal_leg = {
        "r": c("fire", 1),
        "o": c("fire", 3),
        "Y": c("fire", 5),
        "W": c("fire", 6),
    }
    cv.draw_glyph_map(20, 31, coal_rows, coal_leg)
    # Tapered organic side flame tongues hugging left & right flanks of clay cauldron
    left_tongue = [
        "..r.",
        ".ro.",
        ".oYo",
        "roYY",
        ".oYY",
    ]
    right_tongue = [
        ".r..",
        ".or.",
        "oYo.",
        "YYor",
        "YYo.",
    ]
    cv.draw_glyph_map(18, 27, left_tongue, coal_leg)
    cv.draw_glyph_map(42, 27, right_tongue, coal_leg)

    # --- 4E. Suspended Red-Ochre Coiled Clay Stew Cauldron (x=19..44, y=14..33) ---
    # Twisted sinew & bone-hook suspension cords from apex (31..32, 8) to pot lug handles (20,18 & 43,18)
    cv.line(31, 8, 21, 18, c("straw", 4))
    cv.line(32, 8, 42, 18, c("straw", 3))
    cv.vline(31, 8, 15, c("straw", 2))

    # Globular Terracotta Stew Pot Body (cx=31.5, y=16..32)
    for y in range(16, 33):
        # Rounded amphora/cauldron profile widest around y=24..26
        profile_rx = 10.8 - ((y - 24.0) / 8.5) ** 2 * 3.2 if y >= 19 else 9.6
        x0 = int(round(31.5 - profile_rx))
        x1 = int(round(31.5 + profile_rx))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 32:
                cv.pset(x, y, c("ochre", 0))
            elif y >= 30:
                # Fire-blackened soot & glowing under-belly reflection!
                cv.pset(x, y, c("fire", 2) if 27 <= x <= 36 and y == 31 else c("ochre", 1))
            elif y in (23, 24):
                # Decorative prehistoric white-kaolin & dark-ochre geometric chevron belt (zero text!)
                pat = (x + y) % 4
                cv.pset(x, y, c("ivory", 5) if pat == 0 else (c("ochre", 0) if pat == 2 else c("ochre", 3)))
            else:
                # Smooth 3D cylindrical terracotta shading (sunlit left + warm fire-lit bottom)
                norm_x = (x - 31.5) / max(1.0, profile_rx)
                if norm_x < -0.45:
                    col = c("ochre", 5)
                elif norm_x < 0.15:
                    col = c("ochre", 4 if y < 27 else 5)
                elif norm_x < 0.60:
                    col = c("ochre", 3)
                else:
                    col = c("ochre", 2)
                cv.pset(x, y, col)

    # Molded clay & bone lug handles on left & right shoulders of cauldron (x=18..20, 43..45, y=18..22)
    for hx0, is_l in ((18, True), (43, False)):
        cv.rect(hx0, 18, hx0 + 2, 21, c("ochre", 4 if is_l else 2))
        cv.pset(hx0 + 1, 18, c("ivory", 5))  # bone suspension ring!
        cv.pset(hx0 + (0 if is_l else 2), 20, c("ochre", 0))

    # Wide 3/4 Open Terracotta Rim & Bubbling Golden Hunter's Stew (x=21..42, y=14..20)
    cv.ellipse_fill(31.5, 17.5, 10.5, 3.4, c("ochre", 0))
    cv.ellipse_fill(31.5, 17.5, 9.6, 2.7, c("ochre", 5))
    cv.ellipse_fill(31.5, 17.7, 8.2, 2.0, c("fire", 3))
    cv.ellipse_fill(31.2, 17.7, 6.8, 1.5, c("fire", 4))
    # Bubbling stew broth blisters, marrow bone knob & chopped jungle herbs inside pot!
    for bx, by, bcol in (
        (27, 17, c("fire", 5)), (28, 17, c("fire", 6)),
        (33, 18, c("fire", 5)), (34, 18, c("fire", 6)),
        (30, 17, c("ivory", 6)), (31, 17, c("ivory", 5)),  # floating marrow bone!
        (26, 18, c("green", 4)), (36, 17, c("green", 3)),  # stew herbs
    ):
        cv.pset(bx, by, bcol)

    # Delicate rising wisps of aromatic stew steam above cauldron mouth (y=9..14)
    for sx, sy in ((27, 13), (26, 11), (35, 13), (36, 11), (34, 9)):
        cv.pset(sx, sy, c("ivory", 5))

    # --- 4F. Front Ring Basalt Boulders (y >= 35, occluding bottom of fire bed in true 3/4!) ---
    front_stones = [
        (12.5, 37.5, 5.0, 3.4),
        (20.0, 40.5, 5.4, 3.5),
        (28.0, 42.0, 5.5, 3.5),
        (36.0, 42.0, 5.5, 3.5),
        (44.0, 40.5, 5.4, 3.5),
        (51.5, 37.5, 5.0, 3.4),
    ]
    for bx, by, rx, ry in front_stones:
        draw_basalt_boulder(bx, by, rx, ry, inner_dir_y=-1)

    # --- 4G. Twin Foreground Mammoth-Bone Tripod Legs & Lashed Apex Knot (y=2..44) ---
    # Left front leg: (8, 43) -> (30, 4); Right front leg: (55, 43) -> (33, 4)
    for is_left in (True, False):
        x_foot = 8.0 if is_left else 55.0
        x_top = 30.0 if is_left else 33.0
        # Ground contact shadow under tripod bone foot
        cv.ellipse_fill(x_foot + 0.5, 44.0, 3.2, 1.5, c("basalt", 0))
        for step in range(42):
            t = step / 41.0
            cy_f = 43.0 - step * 0.95
            # Subtle organic bone curvature
            curve = math.sin(t * math.pi) * (-1.4 if is_left else 1.4)
            cx_f = x_foot + (x_top - x_foot) * t + curve
            ix, iy = int(round(cx_f)), int(round(cy_f))
            # Knobby bone epiphysis joints at foot (step <= 2) and apex tip (step >= 39)
            half_w = 2 if (step <= 2 or step >= 39) else 1
            for dx in range(-half_w - 1, half_w + 2):
                if abs(dx) == half_w + 1:
                    cv.pset(ix + dx, iy, c("ivory", 0))
                elif dx < 0:
                    cv.pset(ix + dx, iy, c("ivory", 6 if dx == -half_w else 5))
                elif dx == 0:
                    cv.pset(ix + dx, iy, c("ivory", 4))
                else:
                    cv.pset(ix + dx, iy, c("ivory", 2))

    # Heavy criss-crossed rawhide & sinew apex lashing binding all 3 bone poles (x=28..35, y=4..9)
    for ly in range(5, 10):
        cv.hline(28, 35, ly, c("straw", 3 if ly % 2 else 4))
        cv.pset(28, ly, c("ivory", 0))
        cv.pset(35, ly, c("ivory", 0))
    cv.line(29, 5, 34, 9, c("ivory", 5))
    cv.line(34, 5, 29, 9, c("ivory", 5))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 5. pr-f18-in-pelt-sleeping-platform.png (64x48, 4x3 — Raised Log & Fur Sleeping Bed)
#    Raised Log-and-Rawhide Sleeping Bed piled with plush brown bear/mammoth fur
#    pelts & rolled hide pillow:
#    - Elevated 4-post debarked cedar/redwood log frame with clear under-bed shadow
#    - Lashed log headboard at left (x=4..11, y=5..32) with bone fetishes
#    - Stretched rawhide strap lattice & golden fern-straw mattress edge
#    - Plush shaggy grizzly-bear & rust-mammoth fur pelts + rolled buckskin pillow
# =============================================================================
def build_pelt_sleeping_platform(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Grounded 2-Tone Floor Contact Shadow & Open Raised Air Clearance (y=39..46) ---
    # Leave y=39..41 transparent between posts so the bed unmistakably reads as a RAISED platform!
    cv.ellipse_fill(7.0, 45.0, 4.2, 1.5, c("basalt", 0))
    cv.ellipse_fill(56.5, 45.0, 4.2, 1.5, c("basalt", 0))
    cv.hline(8, 56, 43, c("basalt", 1))
    cv.hline(6, 58, 44, c("basalt", 0))
    cv.hline(10, 54, 45, c("basalt", 0))

    # --- 5B. Back Corner Log Posts & Lashed Headboard Totem Frame (x=4..59, y=4..42) ---
    # Back-right vertical cedar log post including rear leg foot peeking under frame at y=39..42!
    for y in range(9, 43):
        cv.pset(53, y, c("redwood", 0))
        cv.pset(54, y, c("redwood", 3 if y < 38 else 1))
        cv.pset(55, y, c("redwood", 2 if y < 38 else 1))
        cv.pset(56, y, c("redwood", 1))
        cv.pset(57, y, c("redwood", 0))
    cv.hline(54, 56, 42, c("redwood", 0))
    # 3/4 circular growth-ring top of back-right post (x=53..57, y=7..9)
    cv.hline(54, 56, 7, c("redwood", 0))
    cv.rect(54, 8, 56, 9, c("ivory", 4))
    cv.pset(55, 9, c("redwood", 4))
    cv.pset(53, 8, c("redwood", 0))
    cv.pset(57, 8, c("redwood", 0))

    # Back-left elevated headboard totem post + rear leg foot peeking at y=39..42!
    for y in range(6, 43):
        cv.pset(5, y, c("redwood", 0))
        cv.pset(6, y, c("redwood", 5 if y < 38 else 2))
        cv.pset(7, y, c("redwood", 4 if y < 38 else 1))
        cv.pset(8, y, c("redwood", 2 if y < 38 else 1))
        cv.pset(9, y, c("redwood", 0))
    cv.hline(6, 8, 4, c("redwood", 0))
    cv.hline(6, 8, 5, c("ivory", 5))
    cv.hline(6, 8, 42, c("redwood", 0))

    # Horizontal rear log rail (x=9..53, y=10..14) + foot-end log cross-bar (x=51..55, y=13..32)
    for x in range(9, 54):
        cv.pset(x, 10, c("redwood", 0))
        cv.pset(x, 11, c("redwood", 5 if x % 7 else 4))
        cv.pset(x, 12, c("redwood", 3))
        cv.pset(x, 13, c("redwood", 2))
        cv.pset(x, 14, c("redwood", 0))
    for y in range(14, 33):
        cv.pset(52, y, c("redwood", 4))
        cv.pset(53, y, c("redwood", 3))
        cv.pset(54, y, c("redwood", 2))

    # Elevated 3/4 Slanted Log-and-Sinew Headboard Rack at Left (x=5..11, y=7..24)
    for step in range(14):
        hy = 7 + step
        cv.hline(5, 9, hy, c("redwood", 4 if step < 7 else 3))
        cv.pset(4, hy, c("redwood", 0))
        cv.pset(10, hy, c("straw", 4 if step % 3 == 0 else 2))
    # Dangling bone-fang & ochre bead dream-charm hung on headboard post (x=10..11, y=8..13)
    cv.pset(10, 8, c("ochre", 4))
    cv.pset(10, 9, c("ivory", 6))
    cv.pset(11, 10, c("ivory", 5))

    # --- 5C. 3/4 Woven Rawhide Strap Webbing & Dried-Fern Mattress (x=9..52, y=13..33) ---
    for y in range(13, 34):
        for x in range(9, 53):
            lattice = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            if lattice:
                cv.pset(x, y, c("straw", 4 if y < 24 else 3))
            else:
                cv.pset(x, y, c("yellow", 2 if (x + y) & 1 else 1))

    # --- 5D. Plush Layered Grizzly-Bear & Woolly-Mammoth Fur Pelts (x=15..51, y=12..39) ---
    # 1) Deep Shaggy Dark Grizzly-Bear Pelt Base (x=16..51, y=12..34) with organic paw/edge!
    for y in range(12, 35):
        for x in range(16, 52):
            # Rounded organic bear-hide silhouette (tapers naturally at corners & right tail)
            dx_r = x - 49
            dy_c = abs(y - 23.0)
            if dx_r > 0 and (dx_r * 2.5 + dy_c) > 10.5:
                continue
            if y == 12 and (x < 19 or x > 48 or x % 5 == 0):
                continue
            tuft = hnoise(x // 2, y, 613)
            run = (x + (y % 3)) % 4
            if y in (12, 13) and x % 5 != 0 and y == 12:
                col = c("redwood", 0)
            elif x >= 50 or (dx_r >= 0 and (dx_r * 2.5 + dy_c) > 8.5):
                col = c("redwood", 0)
            elif run == 0 and tuft > 125:
                col = c("wood", 5 if y < 25 else 4)
            elif tuft > 160:
                col = c("wood", 4)
            elif tuft > 80:
                col = c("wood", 3 if y < 28 else 2)
            else:
                col = c("wood", 2 if y < 24 else 1)
            cv.pset(x, y, col)

    # 2) Rich Shaggy Rust-Amber Woolly Mammoth Fur Blanket (x=19..46, y=13..39, draping over front rail!)
    for y in range(13, 40):
        for x in range(19, 47):
            lock_len = hnoise(x // 2, 0, 631) % 5
            max_y = 34 + lock_len if 21 <= x <= 44 else 32
            # Organic wavy right edge of mammoth fur blanket around x=44..46
            right_wave = 45 + (1 if (y // 3) % 2 == 0 else 0) - (1 if y in (13, 14, 31, 32) else 0)
            if y > max_y or x > right_wave:
                continue
            if y == max_y or x == 19 or x == right_wave or y == 13:
                cv.pset(x, y, c("hide", 0))
                continue
            lock_val = hnoise((x + (y // 2)) // 2, y // 2, 641)
            detail = (x * 3 + y * 5) % 7
            if y >= 33:
                col = c("hide", 5 if detail in (1, 2) else (3 if y < max_y - 1 else 2))
            elif lock_val > 180 or detail == 0:
                col = c("hide", 6 if x < 38 else 5)
            elif lock_val > 100:
                col = c("ochre", 5 if y < 23 else 4)
            elif lock_val > 48:
                col = c("hide", 4)
            else:
                col = c("hide", 2)
            cv.pset(x, y, col)

    # 3) Organic Scalloped Snow-Wolf Fur Throw Draped Across Foot-End (x=37..49, y=15..31)
    wolf_rows = [
        "...ddddddd...",
        "..dWWWWWWWd..",
        ".dWWsWWWWWWd.",
        ".dWWWWWWsWWd.",
        "dWWsWWWWWWWWd",
        "dWWWWWWsWWWWd",
        "dWWWWWWWWsWWd",
        "dWWsWWWWIIIId",
        ".dWWWWIIsIId.",
        ".dWWIIIIIIId.",
        "..dIIIIIIId..",
        "...ddIIIdd...",
    ]
    wolf_leg = {
        "d": c("ivory", 1),
        "W": c("ivory", 5),
        "I": c("ivory", 4),
        "s": c("ivory", 2),
    }
    cv.draw_glyph_map(37, 16, wolf_rows, wolf_leg)

    # --- 5E. Plump Rounded Tan-Buckskin & Sinew-Tied Bolster Pillow (x=10..20, y=13..31) ---
    for y in range(13, 32):
        # Tapered rounded bolster ends at top (y=13..14) and spiral bottom (y=30..31)
        inset = 2 if y in (13, 31) else (1 if y in (14, 30) else 0)
        xa, xb = 10 + inset, 20 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y in (13, 31):
                cv.pset(x, y, c("hide", 1))
            elif y >= 26:
                # Visible 3/4 coiled leather spiral roll end facing south!
                dist_sp = math.hypot(x - 15.0, y - 28.2)
                if dist_sp < 1.3:
                    cv.pset(x, y, c("hide", 1))
                elif dist_sp < 2.6:
                    cv.pset(x, y, c("hide", 6))
                else:
                    cv.pset(x, y, c("hide", 4))
            else:
                tone = 7 if x in (12, 13) else (6 if x <= 15 else (5 if x <= 17 else 3))
                cv.pset(x, y, c("hide", tone))
    # Twin sinew tie-cords & bone toggles cinching the rolled hide bolster (y=18 & y=23)
    for py in (18, 23):
        cv.hline(11, 19, py, c("straw", 2))
        cv.pset(14, py, c("ivory", 6))
        cv.pset(15, py, c("ivory", 4))

    # --- 5F. Foreground Side-Rail Log (where exposed) & Sturdy Front Corner Posts (y=21..45) ---
    for x in range(9, 54):
        lock_len = hnoise(x // 2, 0, 631) % 5
        for ry, rtone in ((33, 0), (34, 5), (35, 4), (36, 3), (37, 1), (38, 0)):
            fur_overhang = (21 <= x <= 44) and (ry <= 34 + lock_len)
            if not fur_overhang:
                cv.pset(x, ry, c("redwood", rtone))

    # Front-left (x=4..9, y=21..45) & Front-right (x=54..59, y=22..45) sturdy round log posts
    for px0, top_y in ((4, 21), (54, 22)):
        for y in range(top_y + 2, 46):
            cv.pset(px0, y, c("redwood", 0))
            cv.pset(px0 + 1, y, c("redwood", 5))
            cv.pset(px0 + 2, y, c("redwood", 4))
            cv.pset(px0 + 3, y, c("redwood", 3))
            cv.pset(px0 + 4, y, c("redwood", 1))
            cv.pset(px0 + 5, y, c("redwood", 0))
        cv.hline(px0 + 1, px0 + 4, 45, c("redwood", 0))
        # 3/4 Circular sawn end-grain & pale sapwood ring on top of front posts!
        cv.hline(px0 + 1, px0 + 4, top_y, c("redwood", 0))
        cv.rect(px0 + 1, top_y + 1, px0 + 4, top_y + 2, c("ivory", 4))
        cv.pset(px0 + 2, top_y + 2, c("redwood", 4))
        cv.pset(px0, top_y + 1, c("redwood", 0))
        cv.pset(px0 + 5, top_y + 1, c("redwood", 0))
        # Crisscross rawhide X-lashing binding rail joints at y=33..37!
        cv.rect(px0 + 1, 33, px0 + 4, 37, c("straw", 3))
        cv.line(px0 + 1, 33, px0 + 4, 37, c("ivory", 5))
        cv.line(px0 + 4, 33, px0 + 1, 37, c("ivory", 4))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 6. pr-f18-in-feast-slab-table.png (64x48, 4x3 — Split-Redwood Slab Feast Table)
#    Heavy Split-Redwood Slab Feast Table on boulder supports laden with
#    roast rib-rack, tropical fruits & bone goblets:
#    - Twin massive chiseled basalt/granite boulder supports & recessed floor shadow
#    - Colossal organic live-edge split-redwood slab top (y=13..28) & bark apron (y=29..34)
#    - Sizzling roast dinosaur/mammoth rib-rack with 4 gleaming curved white ribs
#    - Palm-leaf platter of tropical cycad/pitaya/banana fruits + carved bone goblets
# =============================================================================
def build_feast_slab_table(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 6A. Ground Contact Shadow & Twin Massive Boulder Supports (x=6..58, y=32..46) ---
    # Grounded 2-tone floor shadow under boulder supports + clean open arch space under table!
    cv.ellipse_fill(14.5, 44.5, 8.5, 2.0, c("basalt", 0))
    cv.ellipse_fill(49.5, 44.5, 8.5, 2.0, c("basalt", 0))
    cv.hline(14, 50, 44, c("basalt", 0))
    cv.hline(18, 46, 43, c("basalt", 1))

    # Left (x=8..20, y=33..45) & Right (x=43..55, y=33..45) Massive Faceted Support Boulders
    for bx0, bx1 in ((8, 20), (43, 55)):
        bcx = (bx0 + bx1) * 0.5
        for y in range(33, 46):
            taper = 1 if y == 45 else 0
            xa, xb = bx0 + taper, bx1 - taper
            for x in range(xa, xb + 1):
                if x in (xa, xb) or y == 45:
                    cv.pset(x, y, c("basalt", 0))
                elif y <= 35:
                    # Deep cast shadow directly underneath overhanging redwood slab!
                    cv.pset(x, y, c("basalt", 1))
                else:
                    facet = (x - bx0) * 2 + (y - 34)
                    if x < bcx - 1 and y < 41:
                        col = c("stone", 4 if facet % 5 else 5)
                    elif x < bcx + 2:
                        col = c("stone", 3 if (x + y) % 4 else 2)
                    else:
                        col = c("basalt", 2 if y < 41 else 1)
                    cv.pset(x, y, col)
        cv.line(bx0 + 2, 39, bx1 - 3, 42, c("basalt", 1))
        cv.line(bx0 + 2, 40, bx1 - 4, 43, c("stone", 4))

    # Heavy timber cross-stretcher beam recessed in shadow under the slab (x=21..42, y=35..36)
    cv.hline(21, 42, 35, c("redwood", 0))
    cv.hline(21, 42, 36, c("redwood", 1))
    cv.hline(21, 42, 37, c("redwood", 0))

    # --- 6B. Colossal Live-Edge Split-Redwood Table Slab (x=3..60, y=13..34) ---
    # Natural wavy trunk live-edge x-bounds per row so it reads as an ancient split tree trunk!
    left_live = [6, 5, 4, 4, 3, 3, 3, 3, 4, 4, 3, 3, 3, 4, 4, 5]   # y=13..28 (16 rows)
    right_live = [57, 58, 59, 59, 60, 60, 60, 59, 59, 60, 60, 60, 59, 59, 58, 57]

    # 1) Planed 3/4 Heartwood Slab Top Surface (y=13..28)
    for dy_s in range(16):
        y = 13 + dy_s
        xa, xb = left_live[dy_s], right_live[dy_s]
        for x in range(xa, xb + 1):
            if x in (xa, xb) or dy_s == 0:
                cv.pset(x, y, c("redwood", 0))
            elif x in (xa + 1, xb - 1) or dy_s == 1 or dy_s == 15:
                # Pale golden-blonde sapwood border framing the red heartwood!
                cv.pset(x, y, c("redwood", 6 if dy_s < 14 and x < 50 else 5))
            else:
                # Flowing longitudinal cathedral heartwood grain rings & warm sheen
                ring = math.sin((x - 31.5) * 0.14) * 2.2 + (y - 20.5)
                grain_mod = int(round(ring)) % 4
                n = hnoise(x, y, 709)
                if grain_mod == 0:
                    col = c("redwood", 3)
                elif dy_s <= 6 and x < 42 and n > 70:
                    col = c("redwood", 5)
                else:
                    col = c("redwood", 4 if n > 55 else 3)
                cv.pset(x, y, col)

    # Natural heartwood knot whorl on left-front & right-rear of slab
    for kx, ky in ((17, 25), (46, 16)):
        cv.hline(kx - 1, kx + 1, ky, c("redwood", 2))
        cv.pset(kx, ky, c("redwood", 1))

    # 2) Thick Rough-Bark Live-Edge Front Slab Apron (y=29..34)
    for dy_b in range(6):
        y = 29 + dy_b
        xa = left_live[-1] - (0 if dy_b < 4 else 1) + (1 if dy_b == 5 else 0)
        xb = right_live[-1] - (1 if dy_b == 5 else 0)
        for x in range(xa, xb + 1):
            if x in (xa, xb) or dy_b == 5:
                cv.pset(x, y, c("redwood", 0))
            else:
                # Craggy vertical redwood bark ridges & fissures!
                fissure = (x * 3 + (dy_b // 2)) % 5 == 0
                if fissure:
                    cv.pset(x, y, c("redwood", 0 if dy_b >= 3 else 1))
                elif dy_b == 0:
                    cv.pset(x, y, c("redwood", 3 if x < 46 else 2))
                elif dy_b <= 2:
                    cv.pset(x, y, c("wood", 3 if (x % 4 == 1 and x < 48) else 2))
                else:
                    cv.pset(x, y, c("redwood", 1))

    # --- 6C. Centerpiece: Roast Dinosaur/Mammoth Rib-Rack on Basalt Platter (x=20..43, y=5..26) ---
    # Chiseled dark slate platter + fresh jungle fern bed (x=20..43, y=17..26)
    cv.ellipse_fill(31.5, 22.0, 11.5, 4.2, c("basalt", 0))
    cv.ellipse_fill(31.5, 21.5, 10.6, 3.6, c("basalt", 3))
    cv.ellipse_fill(31.5, 21.5, 9.2, 2.8, c("green", 2))
    for fx, fy in ((22, 21), (24, 23), (39, 23), (41, 21), (26, 19), (37, 19)):
        cv.pset(fx, fy, c("green", 4))

    # Juicy fire-glazed roast rib meat slab (x=23..39, y=13..23)
    for y in range(13, 24):
        rx_m = 8.2 - abs(y - 18.5) * 0.45
        x0, x1 = int(round(31.5 - rx_m)), int(round(31.5 + rx_m))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 23:
                cv.pset(x, y, c("ochre", 0))
            elif y <= 15:
                # Honey-ember glazed crust highlight!
                cv.pset(x, y, c("fire", 4 if (x + y) % 3 else 5))
            elif y <= 19:
                cv.pset(x, y, c("red", 3 if x < 35 else 2))
            else:
                cv.pset(x, y, c("ochre", 2 if x < 34 else 1))

    # Four Gleaming Curved Bleached Rib-Bones arcing cleanly out of the roast rack (y=6..16)!
    rib_specs = ((23, 2.0), (28, 1.0), (34, -1.0), (39, -2.0))
    # Pass 1: Crisp dark bone contours above the slab
    for rx_base, max_bend in rib_specs:
        for step in range(9):
            ry = 15 - step
            bend = int(round((step / 8.0) ** 1.5 * max_bend))
            bx = rx_base + bend
            if ry <= 12:
                cv.pset(bx - 1, ry, c("ivory", 0))
                cv.pset(bx + 2, ry, c("ivory", 0))
        tip_x = rx_base + int(round(max_bend))
        cv.hline(tip_x, tip_x + 1, 6, c("ivory", 0))
    # Pass 2: Bright gleaming ivory rib shafts emerging from glazed meat
    for rx_base, max_bend in rib_specs:
        for step in range(9):
            ry = 15 - step
            bend = int(round((step / 8.0) ** 1.5 * max_bend))
            bx = rx_base + bend
            cv.pset(bx, ry, c("ivory", 6 if step >= 4 else 5))
            cv.pset(bx + 1, ry, c("ivory", 4 if step >= 4 else 3))

    # --- 6D. Left Spread: Woven Leaf Platter of Tropical Prehistoric Fruits (x=7..20, y=12..25) ---
    # Broad emerald palm-leaf mat (x=7..19, y=17..25)
    cv.ellipse_fill(13.5, 21.5, 6.2, 3.3, c("green", 0))
    cv.ellipse_fill(13.5, 21.2, 5.4, 2.7, c("green", 3))
    cv.line(8, 21, 18, 21, c("green", 4))

    # 1) Crimson Pitaya / Spiky Prehistoric Dragon-Fruit (x=9..13, y=15..20)
    cv.ellipse_fill(11.0, 18.0, 2.4, 2.2, c("red", 0))
    cv.ellipse_fill(11.0, 18.0, 1.8, 1.6, c("pink", 3))
    cv.pset(10, 17, c("pink", 5))
    cv.pset(11, 15, c("green", 4))  # leafy crown

    # 2) Plump Golden-Amber Cycad / Mango Fruit (x=13..18, y=14..19)
    cv.ellipse_fill(15.5, 17.0, 2.5, 2.0, c("ochre", 0))
    cv.ellipse_fill(15.5, 17.0, 1.9, 1.4, c("fire", 4))
    cv.pset(15, 16, c("fire", 6))

    # 3) Curved Bunch of Sun-Ripened Jungle Bananas & Berries in foreground (x=10..18, y=19..23)
    for bx, by in ((11, 21), (12, 22), (13, 22), (14, 22), (15, 21), (16, 20)):
        cv.pset(bx, by, c("fire", 5))
        cv.pset(bx, by + 1, c("yellow", 3))
    cv.pset(16, 19, c("green", 4))
    for rx_b, ry_b in ((9, 20), (10, 20), (17, 22), (18, 21)):
        cv.pset(rx_b, ry_b, c("red", 4))

    # --- 6E. Right Spread: Carved Ivory-Bone Goblets, Berry Mead Jug & Flint Knife (x=42..57) ---
    # 1) Ochre Clay Berry-Mead Pitcher at rear-right (x=49..56, y=10..19)
    jug_rows = [
        "..dddd..",
        ".dOOOOd.",
        "..dOOd..",
        ".dOOOOdd",
        "dOOOOOOd",
        "dOOWWOOd",
        "dOOOOOOd",
        ".dOOOOd.",
        "..dddd..",
    ]
    jug_leg = {
        "d": c("ochre", 0),
        "O": c("ochre", 4),
        "W": c("ivory", 5),
    }
    cv.draw_glyph_map(49, 10, jug_rows, jug_leg)
    cv.hline(51, 54, 11, c("red", 3))  # dark berry wine inside pitcher neck!

    # 2) Twin Carved Ivory-Bone Goblets Brimming with Ruby Berry Mead (x=43..48 & x=49..54)
    for gx, gy in ((44, 16), (50, 19)):
        goblet_rows = [
            "dWWWWd",
            "dWRRWd",
            "dIIIIs",
            ".drrs.",
            "..II..",
            ".dWWs.",
            ".dddd.",
        ]
        gob_leg = {
            "d": c("ivory", 0),
            "W": c("ivory", 6),
            "I": c("ivory", 4),
            "s": c("ivory", 2),
            "R": c("red", 3),    # ruby berry wine meniscus in 3/4 cup opening!
            "r": c("ochre", 4),  # carved ochre ring around bone stem
        }
        cv.draw_glyph_map(gx, gy, goblet_rows, gob_leg)

    # 3) Knapped Obsidian/Flint Carving Knife with Bone Handle beside Platter (x=41..47, y=24..26)
    cv.hline(41, 44, 25, c("basalt", 5))
    cv.hline(42, 44, 26, c("basalt", 2))
    cv.pset(41, 25, c("ivory", 6))  # razor flint tip glint
    cv.hline(45, 47, 25, c("ivory", 5))
    cv.hline(45, 47, 26, c("ivory", 2))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# CLI Entry Point — Stage, Verify (pv=0, av=0, #000000=0, mod-64 seam), Emit PNGs
# =============================================================================
BUILDERS = [
    ("pr-f18-in-wall-cave-mural.png", build_wall_cave_mural, True),
    ("pr-f18-in-wall-hide-lodge.png", build_wall_hide_lodge, True),
    ("pr-f18-in-chieftain-bone-throne.png", build_chieftain_bone_throne, False),
    ("pr-f18-in-central-hearth-cauldron.png", build_central_hearth_cauldron, False),
    ("pr-f18-in-pelt-sleeping-platform.png", build_pelt_sleeping_platform, False),
    ("pr-f18-in-feast-slab-table.png", build_feast_slab_table, False),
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
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
    default_pieces = repo_root / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

    ap = argparse.ArgumentParser(
        description="Generate F26 Prehistoric Seamless Indoor Walls & Chieftain Lodge Interiors A (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to prehistoric.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_prehistoric_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f26_prehistoric_") as tmp:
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
                # For seamless walls, also emit a 2x-wide tiled 4x seam-check strip!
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
