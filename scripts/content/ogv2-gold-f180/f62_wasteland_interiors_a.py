#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F62 — Wasteland-Ruins Seamless Indoor Walls & Bio-Lab Furniture A
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/wasteland-ruins.json (pv=0, av=0, #000000=0, zero text/letters,
emerald/teal medical cross ONLY):

  1. wl-f18-in-wall-scrap-shanty.png       (64x48, 4x3, structure) — Patched Corrugated-Tin, Rusted Steel & Wood Shanty Indoor Wall (mod-64 seamless, 100% opaque)
  2. wl-f18-in-wall-biolab-cleanroom.png   (64x48, 4x3, structure) — Cracked Pre-War Bio-Containment Lab Indoor Wall with Duct Header, Glass Port & Hazard Dado (mod-64 seamless, 100% opaque)
  3. wl-f18-in-mutant-stasis-vat.png       (48x64, 3x4, furniture) — Glowing Cyan-Emerald Cylindrical Bio-Stasis Specimen Tank over Steel Console Base
  4. wl-f18-in-chem-distillery-bench.png   (64x48, 4x3, furniture) — Wasteland Chemist Workbench with Copper/Glass Still, Bunsen Burner, Glowing Vials & Microscope
  5. wl-f18-in-cryo-sleep-pod.png          (48x64, 3x4, furniture) — Tilted 3/4 Pre-War Vault Cryogenic Stasis Pod with Frosted Armored Canopy, Gauges & Coolant Hoses
  6. wl-f18-in-fusion-reactor-cabinet.png  (64x64, 4x4, furniture) — Heavy Riveted Vault Micro-Fusion Power Core Rack with Cyan Plasma Window, Copper Busbars, Voltmeters & Knife-Switch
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


def load_wasteland_ramps(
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

    # Semantic Wasteland-Ruins / Pre-War Vault / Bio-Lab material aliases (100% wasteland-ruins.json):
    ramps["gunmetal"] = [
        ramps["kuro"][0],   # 0: deep gunmetal contour (#0e141e)
        ramps["kuro"][1],   # 1: dark duct / console recess
        ramps["steel"][1],  # 2: shadowed armor steel
        ramps["steel"][2],  # 3: mid-dark brushed gunmetal
        ramps["steel"][3],  # 4: vault gunmetal face
        ramps["steel"][4],  # 5: 3/4 steel top plane
        ramps["steel"][5],  # 6: brushed steel bevel
        ramps["steel"][6],  # 7: bright steel rivet / specular
    ]
    ramps["tin_sheet"] = [
        ramps["ibushi"][0],  # 0: corrugated tin crease contour
        ramps["ibushi"][1],  # 1: deep tin flute trough
        ramps["ibushi"][2],  # 2: weathered zinc-tin shadow
        ramps["ibushi"][3],  # 3: galvanized tin mid
        ramps["ibushi"][4],  # 4: galvanized tin ridge
        ramps["ibushi"][5],  # 5: sunlit tin flute crest
        ramps["ibushi"][6],  # 6: bright zinc highlight
        ramps["ibushi"][7],  # 7: tin edge glint
    ]
    ramps["rust_plate"] = [
        ramps["cha"][0],  # 0: dark oxidized iron contour
        ramps["cha"][1],  # 1: deep pitted rust shadow
        ramps["cha"][2],  # 2: maroon-brown rust dark
        ramps["cha"][3],  # 3: weathered rust plate mid
        ramps["cha"][4],  # 4: warm iron-oxide orange-brown
        ramps["cha"][5],  # 5: sunlit ochre-rust bevel
        ramps["cha"][6],  # 6: ochre / hazard yellow-amber
        ramps["cha"][7],  # 7: bright amber-gold / filament glow
    ]
    ramps["copper"] = [
        ramps["aka"][0],     # 0: dark tarnished copper contour
        ramps["orange"][0],  # 1: deep copper shadow
        ramps["orange"][1],  # 2: oxidized copper body dark
        ramps["aka"][4],     # 3: warm hammered copper mid
        ramps["aka"][5],     # 4: burnished copper coil / busbar
        ramps["aka"][6],     # 5: sunlit copper specular band
        ramps["aka"][7],     # 6: bright polished copper highlight
    ]
    ramps["shanty_wood"] = [
        ramps["darkwood"][0],   # 0: dark charred timber contour (#120d13)
        ramps["darkwood"][2],   # 1: deep plank gap shadow
        ramps["floorwood"][1],  # 2: weathered shanty board dark
        ramps["floorwood"][2],  # 3: salvaged plank mid
        ramps["floorwood"][3],  # 4: dry ash-brown timber top
        ramps["floorwood"][4],  # 5: sunlit plank bevel
        ramps["floorwood"][5],  # 6: bleached driftwood edge
    ]
    ramps["enamel_lab"] = [
        ramps["kuro"][0],       # 0: dark cleanroom seam / fissure
        ramps["coolwhite"][0],  # 1: stained enamel shadow
        ramps["coolwhite"][1],  # 2: aged lab panel mid-dark
        ramps["coolwhite"][2],  # 3: pre-war sterile grey-white panel
        ramps["coolwhite"][3],  # 4: cleanroom enamel face
        ramps["coolwhite"][4],  # 5: lit enamel bevel
        ramps["white"][5],      # 6: crisp sterile highlight
        ramps["white"][6],      # 7: specular glass / chipped enamel glint
    ]
    ramps["vault_blue"] = [
        ramps["navy"][0],  # 0: deep vault armor contour
        ramps["blue"][0],  # 1: dark vault-blue shadow
        ramps["tile"][1],  # 2: desaturated bunker slate-blue
        ramps["blue"][2],  # 3: classic pre-war vault blue mid
        ramps["blue"][3],  # 4: sunlit vault blue armor
        ramps["blue"][4],  # 5: vault blue bevel highlight
        ramps["blue"][5],  # 6: icy vault blue rim glint
    ]
    ramps["cryo_glass"] = [
        ramps["glass"][0],  # 0: deep cryo chamber void (#0e1630)
        ramps["glass"][1],  # 1: dark armored blue glass
        ramps["glass"][2],  # 2: deep cyan-blue cryo tint
        ramps["glass"][3],  # 3: mid cryo canopy glass
        ramps["glass"][4],  # 4: luminous cyan-blue glass
        ramps["glass"][5],  # 5: frost rime / plasma cyan arc
        ramps["glass"][6],  # 6: bright ice-cyan frost highlight
        ramps["white"][6],  # 7: pure specular / plasma core white
    ]
    ramps["bio_emerald"] = [
        ramps["foliage"][0],  # 0: deep bio-tank outer contour (#0a2028)
        ramps["foliage"][1],  # 1: dark stasis fluid shadow
        ramps["foliage"][2],  # 2: deep emerald medical cross / fluid
        ramps["foliage"][3],  # 3: rich emerald-teal stasis bath
        ramps["foliage"][4],  # 4: glowing emerald-cyan bio-fluid
        ramps["foliage"][5],  # 5: radiant cyan-emerald glow / cross
        ramps["foliage"][6],  # 6: bright bioluminescent seafoam
        ramps["teal"][5],     # 7: pale seafoam meniscus glint
    ]
    ramps["mutant_flesh"] = [
        ramps["pink"][0],   # 0: dark organic specimen contour
        ramps["pink"][1],   # 1: deep spore-sac crease
        ramps["pink"][2],   # 2: muted magenta-rose tendril mid
        ramps["pink"][3],   # 3: pale mutant tissue
        ramps["pink"][4],   # 4: translucent spore-sac highlight
        ramps["pink"][5],   # 5: pale organic membrane glint
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to wasteland-ruins.json tuples."""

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
        img.putdata([px for row in self.buf for px in row])
        return img

    def save(self, out_path: Path, also_x4: bool = False, require_opaque: bool = False) -> None:
        img = self.to_image(require_opaque=require_opaque)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4.save(out_path.with_name(out_path.stem + "-x4.png"), format="PNG")


# =============================================================================
# 1. wl-f18-in-wall-scrap-shanty.png (64x48, 4x3 — Survivor Scrap Shanty Wall)
#    Horizontally seamless mod 64 & 100% opaque indoor structure wall:
#    - y=0..4: 3/4 top rusted steel I-beam girder header with splice plates & rivets
#    - Seam-straddling welded H-column post (x=61..63, 0..2) for crisp mod-64 continuity
#    - Corrugated galvanized-tin wall siding patched with riveted rusted boiler plates
#      and nailed salvaged wood-plank patchwork
#    - Barred shutter window (x=11..39, y=10..29) with iron bars & louvered wood shutters
#    - Hanging wire-cage filament bulb (cx=50, y=6..24) casting warm radial amber glow
#    - Salvaged timber stringer rail, corrugated wainscot & riveted steel floor sill
# =============================================================================
def build_wall_scrap_shanty(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Top Rusted I-Beam Girder Header (y=0..4) & Soffit Shadow (y=5..6) ---
    cv.hline_w(0, 63, 0, c("gunmetal", 0))
    for y in (1, 2, 3):
        for x in range(64):
            n = hnoise(x, y, 17)
            rust_patch = ((x + y * 3) % 16 in (3, 4, 5)) or (n > 205)
            if rust_patch:
                col = c("rust_plate", 4 if y == 3 else 3)
            else:
                col = c("gunmetal", 5 if y == 3 else (4 if n > 90 else 3))
            cv.pset_w(x, y, col)
    cv.hline_w(0, 63, 4, c("tin_sheet", 6))

    # 16px-periodic girder splice plates & bright hex rivets on top header
    for k in range(4):
        sx = k * 16 + 7
        cv.rect_w(sx, 1, sx + 2, 3, c("rust_plate", 3))
        cv.pset_w(sx, 1, c("gunmetal", 7))
        cv.pset_w(sx + 2, 3, c("gunmetal", 7))
        cv.pset_w(sx + 1, 4, c("rust_plate", 5))

    # Lower girder web & soffit shadow band (y=5..6)
    for x in range(64):
        cv.pset_w(x, 5, c("rust_plate", 2 if (x % 8 in (2, 3)) else 1))
        cv.pset_w(x, 6, c("gunmetal", 0) if x % 4 != 2 else c("gunmetal", 1))

    # --- 1B. Vertical Corrugated Galvanized-Tin Main Wall Field (y=7..35, mod-64) ---
    # 16 flutes of 4px period (64 / 4 = 16 exact seamless flutes)
    bulb_cx, bulb_cy = 50.0, 18.5
    for y in range(7, 36):
        for x in range(64):
            flute = x % 4
            sheet_joint = (y == 21 and (x // 16) in (0, 2))
            n = hnoise(x, y // 2, 43)
            rust_bleed = (y >= 32 and n > 145) or (sheet_joint and n > 95) or (n > 236)

            if flute == 0:
                idx = 1 if y > 9 else 0
                base = c("rust_plate", 1) if rust_bleed else c("tin_sheet", idx)
            elif flute == 1:
                idx = 5 if n > 70 else 4
                base = c("rust_plate", 4) if rust_bleed else c("tin_sheet", idx)
            elif flute == 2:
                idx = 4 if n > 120 else 3
                base = c("rust_plate", 3) if rust_bleed else c("tin_sheet", idx)
            else:
                idx = 2 if n > 80 else 1
                base = c("rust_plate", 2) if rust_bleed else c("tin_sheet", idx)

            # Warm incandescent radial light wash around hanging bulb (cx=50, cy=18.5)
            dx_b = ((x - bulb_cx + 32) % 64) - 32
            dist_b = math.hypot(dx_b, y - bulb_cy)
            if dist_b < 9.8 and flute in (1, 2):
                base = c("rust_plate", 6 if dist_b < 5.5 else 5)
            elif dist_b < 6.5 and flute == 3:
                base = c("rust_plate", 4)

            if y == 7:
                base = c("gunmetal", 0)
            cv.pset_w(x, y, base)

    # --- 1C. Salvaged Wood-Plank & Riveted Rusted Boiler-Plate Patchwork ---
    # Patch 1: Nailed horizontal salvaged planks on upper-left / across seam (x=53..69, y=9..18)
    for py_top, seed_p in ((9, 71), (14, 89)):
        for dy in range(5):
            y = py_top + dy
            for x in range(53, 70):
                grain = hnoise(x, y, seed_p)
                if dy in (0, 4) or x in (53, 69):
                    col = c("shanty_wood", 0 if dy == 4 else 1)
                elif dy == 1:
                    col = c("shanty_wood", 5 if grain > 80 else 4)
                else:
                    col = c("shanty_wood", 4 if grain > 135 else (3 if grain > 55 else 2))
                cv.pset_w(x, y, col)
        for nx in (55, 67):
            cv.pset_w(nx, py_top + 2, c("gunmetal", 6))

    # Patch 2: Heavy riveted oxidized boiler-steel patch plate at lower-left (x=4..16, y=24..34)
    for y in range(24, 35):
        for x in range(4, 17):
            n = hnoise(x, y, 113)
            if x in (4, 16) or y in (24, 34):
                cv.pset_w(x, y, c("rust_plate", 0))
            elif y == 25 or x == 5:
                cv.pset_w(x, y, c("rust_plate", 5 if n > 90 else 4))
            else:
                cv.pset_w(x, y, c("rust_plate", 4 if n > 165 else (3 if n > 65 else 2)))
    for rx in (6, 10, 14):
        cv.pset_w(rx, 26, c("gunmetal", 7))
        cv.pset_w(rx, 32, c("gunmetal", 6))

    # Patch 3: Rusted steel repair plate below bulb (x=42..57, y=26..34)
    for y in range(26, 35):
        for x in range(42, 58):
            n = hnoise(x, y, 131)
            if x in (42, 57) or y in (26, 34):
                cv.pset_w(x, y, c("rust_plate", 0))
            elif y == 27:
                cv.pset_w(x, y, c("rust_plate", 6 if 46 <= x <= 53 else 5))
            else:
                cv.pset_w(x, y, c("rust_plate", 4 if (46 <= x <= 53 and y <= 30) else (3 if n > 85 else 2)))
    for rx in (44, 49, 55):
        cv.pset_w(rx, 28, c("gunmetal", 7))
        cv.pset_w(rx, 32, c("gunmetal", 6))

    # --- 1D. Seam-Straddling Welded Steel H-Column Upright (x=61..63, 0..2, y=5..44) ---
    for y in range(5, 45):
        cv.pset_w(61, y, c("gunmetal", 0))
        cv.pset_w(62, y, c("gunmetal", 5 if y % 6 != 0 else 6))
        cv.pset_w(63, y, c("rust_plate", 3 if (y % 7 in (2, 3)) else 2))
        cv.pset_w(0, y, c("gunmetal", 3))
        cv.pset_w(1, y, c("gunmetal", 1))
        cv.pset_w(2, y, c("gunmetal", 0))
        if y in (9, 17, 25, 33, 41):
            cv.pset_w(62, y, c("gunmetal", 7))
            cv.pset_w(0, y, c("gunmetal", 6))
    # Diagonal gusset brackets under top girder flanking seam post
    cv.line(58, 6, 61, 9, c("rust_plate", 4), wrap_x=True)
    cv.line(5, 6, 2, 9, c("gunmetal", 3), wrap_x=True)

    # --- 1E. Barred Survivor Shutter Window (x=9..40, y=10..30) ---
    # Heavy salvaged timber lintel (y=10..11) & projecting 3/4 sill (y=27..29)
    cv.rect_w(14, 10, 35, 27, c("shanty_wood", 0))
    cv.hline_w(15, 34, 11, c("shanty_wood", 5))
    cv.hline_w(14, 35, 27, c("shanty_wood", 6))
    cv.hline_w(14, 35, 28, c("shanty_wood", 3))
    cv.hline_w(14, 35, 29, c("shanty_wood", 0))
    cv.hline_w(15, 36, 30, c("gunmetal", 0))

    # Recessed dusty wasteland twilight view inside window opening (x=17..32, y=12..26)
    for y in range(12, 27):
        for x in range(17, 33):
            if y <= 15:
                col = c("cryo_glass", 1 if (x + y) % 5 != 0 else 2)
            elif y <= 19:
                col = c("vault_blue", 2 if x < 27 else 1)
            elif y <= 22:
                # Distant ruined skyline silhouette outside window
                ruin_h = 20 if x in (19, 20, 21, 27, 28) else 22
                col = c("gunmetal", 1) if y >= ruin_h else c("cryo_glass", 3)
            else:
                col = c("gunmetal", 1 if y < 25 else 0)
            cv.pset_w(x, y, col)
    # Faint diagonal dustbeam / moonlight streak across upper opening
    cv.line(18, 13, 23, 18, c("cryo_glass", 4))

    # Welded horizontal iron tie-bar (y=19) & 3 vertical iron security bars (x=20, 24, 29)
    cv.hline_w(17, 32, 19, c("rust_plate", 3))
    cv.hline_w(17, 32, 20, c("gunmetal", 0))
    for bx in (20, 24, 29):
        for y in range(12, 27):
            cv.pset_w(bx, y, c("gunmetal", 5 if y % 4 != 0 else 6))
            cv.pset_w(bx + 1, y, c("gunmetal", 0))
        cv.pset_w(bx, 19, c("gunmetal", 7))

    # Hinged louvered wood-and-tin shutters propped open on Left (x=9..15) & Right (x=34..40)
    for sx0, is_left in ((9, True), (34, False)):
        for y in range(11, 28):
            for dx in range(7):
                x = sx0 + dx
                if dx in (0, 6) or y in (11, 27):
                    cv.pset_w(x, y, c("shanty_wood", 0))
                elif y % 3 == 0:
                    cv.pset_w(x, y, c("shanty_wood", 1))
                elif y % 3 == 1:
                    cv.pset_w(x, y, c("shanty_wood", 5 if is_left else 4))
                else:
                    cv.pset_w(x, y, c("shanty_wood", 3 if is_left else 2))
        # Wrought-iron strap hinges on shutters
        for hy in (14, 24):
            hx_a, hx_b = (13, 16) if is_left else (33, 36)
            cv.hline_w(hx_a, hx_b, hy, c("gunmetal", 5))
            cv.pset_w(hx_a + 1, hy, c("gunmetal", 7))

    # --- 1F. Hanging Braided Wire Cord & Caged Incandescent Bulb (cx=50, y=5..24) ---
    # Conduit junction box at girder (x=48..52, y=5..7) + looping electrical wire across wall
    cv.rect_w(48, 5, 52, 7, c("gunmetal", 3))
    cv.pset_w(50, 6, c("gunmetal", 6))
    for x in range(0, 64):
        wy = 7 + (1 if 12 <= x <= 46 else 0)
        if not (48 <= x <= 52):
            cv.pset_w(x, wy, c("gunmetal", 0))
    cv.vline_w(50, 8, 14, c("gunmetal", 0))
    cv.vline_w(51, 9, 14, c("gunmetal", 2))

    # Brass/ceramic bulb socket (x=49..51, y=14..16) & glowing caged amber bulb (y=16..23)
    cv.rect_w(49, 14, 51, 15, c("copper", 4))
    cv.hline_w(48, 52, 16, c("gunmetal", 5))
    bulb_glyph = [
        ".2552.",
        "257752",
        "478874",
        "478874",
        "257652",
        ".2442.",
        "..22..",
    ]
    bulb_leg = {
        "2": c("gunmetal", 4),
        "4": c("rust_plate", 5),
        "5": c("rust_plate", 6),
        "6": c("copper", 5),
        "7": c("rust_plate", 7),
        "8": c("yellow", 5),
    }
    cv.draw_glyph_map(47, 17, bulb_glyph, bulb_leg, wrap_x=True)

    # --- 1G. Salvaged Timber Dado Stringer & Riveted Steel Kickplate (y=36..47, mod-64) ---
    cv.hline_w(0, 63, 36, c("shanty_wood", 0))
    cv.hline_w(0, 63, 37, c("shanty_wood", 5))
    cv.hline_w(0, 63, 38, c("shanty_wood", 3))
    for k in range(8):
        cv.pset_w(k * 8 + 4, 37, c("gunmetal", 6))

    # Vertical tarred wood & rusted sheet wainscot (y=39..43) + heavy angle-iron plinth (y=44..47)
    for y in range(39, 44):
        for x in range(64):
            bx = x % 8
            n = hnoise(x, y, 191)
            if y == 39:
                col = c("shanty_wood", 0)
            elif bx == 0:
                col = c("shanty_wood", 0)
            elif bx == 1:
                col = c("shanty_wood", 4 if n > 90 else 3)
            else:
                col = c("rust_plate", 2) if (bx in (5, 6) and y >= 42) else c("shanty_wood", 2 if n > 70 else 1)
            cv.pset_w(x, y, col)

    cv.hline_w(0, 63, 44, c("gunmetal", 5))
    cv.hline_w(0, 63, 45, c("gunmetal", 3))
    cv.hline_w(0, 63, 46, c("rust_plate", 2))
    cv.hline_w(0, 63, 47, c("gunmetal", 0))
    for k in range(8):
        rx = k * 8 + 3
        cv.pset_w(rx, 45, c("gunmetal", 7))
        cv.pset_w(rx + 1, 46, c("gunmetal", 1))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 2. wl-f18-in-wall-biolab-cleanroom.png (64x48, 4x3 — Pre-War Bio-Lab Cleanroom Wall)
#    Horizontally seamless mod 64 & 100% opaque indoor structure wall:
#    - y=0..6: 3/4 gunmetal HVAC bio-filter duct header with bolted flange ribs & louvers
#    - Seam-straddling stainless bulkhead pilaster (x=61..63, 0..2) with pipe clamps
#    - Cracked sterile off-white enamel cleanroom panels + emerald-teal medical cross plaque
#    - Reinforced octagonal observation glass port (x=7..36, y=9..28) with cyan lab glow & crack
#    - Twin horizontal pressurized cryo-coolant & copper return pipes + analog pressure dial
#    - Yellow/dark diagonal chevron hazard dado stripe (y=36..40) & stainless floor baseboard
# =============================================================================
def build_wall_biolab_cleanroom(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. 3/4 Gunmetal Ventilation & Bio-Scrubber Duct Header (y=0..7, mod-64) ---
    cv.hline_w(0, 63, 0, c("gunmetal", 0))
    cv.hline_w(0, 63, 1, c("gunmetal", 4))
    cv.hline_w(0, 63, 2, c("gunmetal", 5))
    cv.hline_w(0, 63, 3, c("gunmetal", 6))
    cv.hline_w(0, 63, 4, c("enamel_lab", 6))

    # 16px-periodic raised gunmetal duct seam collars & hex bolts across 3/4 top
    for k in range(4):
        fx = k * 16 + 15
        cv.vline_w(fx, 1, 4, c("gunmetal", 2))
        cv.vline_w(fx + 1, 1, 4, c("gunmetal", 7))
        cv.pset_w(k * 16 + 4, 2, c("gunmetal", 7))
        cv.pset_w(k * 16 + 11, 2, c("gunmetal", 7))

    # Duct front fascia with recessed air-scrubber louver grilles & emerald bio-LEDs (y=5..7)
    cv.hline_w(0, 63, 5, c("gunmetal", 3))
    cv.hline_w(0, 63, 6, c("gunmetal", 2))
    cv.hline_w(0, 63, 7, c("gunmetal", 0))
    for lx0 in (8, 26, 44):
        for x in range(lx0, lx0 + 9):
            cv.pset_w(x, 5, c("gunmetal", 0) if x % 2 == 0 else c("gunmetal", 4))
            cv.pset_w(x, 6, c("gunmetal", 1))
    cv.pset_w(20, 5, c("bio_emerald", 5))
    cv.pset_w(21, 5, c("bio_emerald", 6))
    cv.pset_w(56, 5, c("rust_plate", 6))

    # --- 2B. Cracked Sterile Enamel Cleanroom Wall Panels (y=8..35, mod-64) ---
    for y in range(8, 36):
        for x in range(64):
            seam_x = (x in (38, 60))
            seam_y = (y == 21 and x >= 38)
            n = hnoise(x, y, 211)
            stain = (x in (39, 40, 58, 59) and y >= 22) or (y in (8, 9) and n > 150)

            if y == 8:
                col = c("enamel_lab", 1)
            elif seam_x or seam_y:
                col = c("enamel_lab", 1)
            elif (x == 39) or (y == 22 and x > 38):
                col = c("enamel_lab", 6)
            elif stain:
                col = c("moss", 2) if (n > 180 and y > 24) else c("enamel_lab", 2)
            else:
                idx = 5 if (y < 16 and n > 120) else (4 if n > 65 else 3)
                col = c("enamel_lab", idx)
            cv.pset_w(x, y, col)

    # Branching structural post-war stress cracks across right cleanroom panel (x=42..57, y=9..25)
    crack_coords = [
        (53, 9), (52, 10), (52, 11), (51, 12), (50, 13), (49, 14),
        (48, 15), (47, 16), (46, 17), (45, 18), (45, 19), (44, 20), (43, 21), (43, 22),
        (50, 13), (52, 14), (53, 15), (55, 16), (56, 17),
        (46, 17), (44, 16), (42, 15),
    ]
    for cx_k, cy_k in crack_coords:
        cv.pset_w(cx_k, cy_k, c("gunmetal", 0))
        cv.pset_w(cx_k + 1, cy_k + 1, c("enamel_lab", 7))

    # --- 2C. Emerald/Teal Bio-Medical Cross Plaque (x=45..55, y=12..22 — ZERO red, ZERO text!) ---
    cv.rect_w(46, 13, 54, 21, c("gunmetal", 1))
    cv.rect_w(47, 14, 53, 20, c("enamel_lab", 5))
    # Crisp 5x5 emerald-teal medical cross inside sterile stainless frame
    for d in range(-2, 3):
        cv.pset_w(50 + d, 17, c("bio_emerald", 5 if d <= 0 else 4))
        cv.pset_w(50, 17 + d, c("bio_emerald", 5 if d <= 0 else 4))
    for dx_c, dy_c in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        # Keep crisp Swiss-cross arm thickness (3px wide arms on 5x5 -> wait: 1px arms on 5x5 is cleanest!)
        pass
    cv.pset_w(50, 17, c("bio_emerald", 6))
    cv.pset_w(49, 17, c("bio_emerald", 6))
    cv.pset_w(50, 16, c("bio_emerald", 6))

    # --- 2D. Reinforced Bio-Containment Observation Glass Port (x=7..36, y=9..28) ---
    for y in range(9, 29):
        chamfer = 2 if y in (9, 28) else (1 if y in (10, 27) else 0)
        xa, xb = 7 + chamfer, 36 - chamfer
        for x in range(xa, xb + 1):
            on_outer = x in (xa, xb) or y in (9, 28)
            in_glass = (10 <= x <= 33) and (12 <= y <= 25) and not (
                (x in (10, 33)) and (y in (12, 25))
            )
            if on_outer:
                cv.pset_w(x, y, c("gunmetal", 0))
            elif not in_glass:
                bevel = (y == 10) or (x == xa + 1)
                sill = (y == 26)
                cv.pset_w(x, y, c("gunmetal", 6 if (bevel or sill) else 3))
            else:
                # Deep cyan-emerald backlit bio-chamber visible behind armored glass
                dist_glow = math.hypot((x - 21.5) * 0.7, y - 18.5)
                if x in (17, 18) and y >= 14:
                    # Inner containment column silhouette behind glass
                    col = c("bio_emerald", 1 if x == 18 else 2)
                elif y == 16 and 18 <= x <= 31:
                    # Inner lab conduit silhouette
                    col = c("bio_emerald", 2)
                elif dist_glow < 5.2:
                    col = c("bio_emerald", 5 if dist_glow < 2.8 else 4)
                elif dist_glow < 9.0:
                    col = c("cryo_glass", 4 if y < 20 else 3)
                else:
                    col = c("cryo_glass", 2 if y < 22 else 1)
                cv.pset_w(x, y, col)

    # Diagonal laminated glass specular streaks & hairline corner spider-crack
    cv.line(12, 23, 21, 14, c("cryo_glass", 6))
    cv.line(13, 24, 22, 15, c("enamel_lab", 7))
    cv.line(25, 24, 31, 18, c("cryo_glass", 5))
    for gx, gy in ((31, 13), (30, 14), (29, 14), (32, 15), (30, 16)):
        cv.pset_w(gx, gy, c("cryo_glass", 6))
    # Corner blast bolts around observation port bezel
    for bx_p in (10, 16, 22, 27, 33):
        cv.pset_w(bx_p, 10, c("gunmetal", 7))
        cv.pset_w(bx_p, 27, c("gunmetal", 6))

    # --- 2E. Seam-Straddling Stainless Cleanroom Pilaster (x=61..63, 0..2, y=7..45) ---
    for y in range(7, 46):
        cv.pset_w(61, y, c("gunmetal", 1))
        cv.pset_w(62, y, c("gunmetal", 6))
        cv.pset_w(63, y, c("enamel_lab", 5 if y % 8 != 0 else 2))
        cv.pset_w(0, y, c("gunmetal", 4))
        cv.pset_w(1, y, c("gunmetal", 2))
        cv.pset_w(2, y, c("gunmetal", 0))
        if y in (12, 20, 28, 43):
            cv.pset_w(62, y, c("enamel_lab", 7))
            cv.pset_w(0, y, c("gunmetal", 6))

    # --- 2F. Horizontal Cryo-Coolant & Copper Return Pipes + Pressure Gauge (y=29..35) ---
    # Upper insulated frosted-cyan coolant pipe (y=30..31) & lower copper pipe (y=33..34)
    cv.hline_w(0, 63, 29, c("gunmetal", 0))
    cv.hline_w(0, 63, 30, c("cryo_glass", 6))
    cv.hline_w(0, 63, 31, c("bio_emerald", 3))
    cv.hline_w(0, 63, 32, c("gunmetal", 0))
    cv.hline_w(0, 63, 33, c("copper", 5))
    cv.hline_w(0, 63, 34, c("copper", 2))
    cv.hline_w(0, 63, 35, c("gunmetal", 0))

    # 16px-periodic gunmetal pipe clamp collars (wrapping cleanly across seam)
    for k in range(4):
        cx_p = k * 16 + 1
        cv.rect_w(cx_p, 29, cx_p + 1, 35, c("gunmetal", 4))
        cv.pset_w(cx_p, 30, c("gunmetal", 7))
        cv.pset_w(cx_p, 33, c("gunmetal", 7))

    # Analog round pressure dial & shutoff handwheel mounted on pipes (x=40..46, y=24..30)
    cv.vline_w(43, 28, 30, c("copper", 4))
    cv.rect_w(41, 24, 45, 28, c("gunmetal", 0))
    cv.rect_w(42, 25, 44, 27, c("yellow", 5))
    cv.pset_w(44, 25, c("bio_emerald", 5))
    cv.pset_w(43, 26, c("gunmetal", 0))
    # Red emergency valve wheel at x=53..55, y=31..33
    cv.rect_w(53, 31, 55, 33, c("red", 3))
    cv.pset_w(54, 32, c("gunmetal", 7))

    # --- 2G. Yellow/Dark Diagonal Hazard Dado Stripe & Stainless Plinth (y=36..47, mod-64) ---
    cv.hline_w(0, 63, 36, c("gunmetal", 6))
    for y in range(37, 41):
        for x in range(64):
            stripe = ((x + y) % 8) < 4
            scuff = hnoise(x, y, 277) > 220
            if stripe:
                col = c("rust_plate", 4 if scuff else (6 if y <= 38 else 5))
            else:
                col = c("gunmetal", 2 if scuff else (1 if y <= 38 else 0))
            cv.pset_w(x, y, col)
    cv.hline_w(0, 63, 41, c("gunmetal", 5))

    # Recessed dark stainless baseboard & floor drain slots (y=42..47)
    for y in range(42, 48):
        for x in range(64):
            if y == 47:
                col = c("gunmetal", 0)
            elif y == 45:
                col = c("gunmetal", 5 if x % 8 != 0 else 7)
            elif y == 43 and (x % 16 in (6, 7, 8, 9)):
                col = c("gunmetal", 0)  # cleanroom floor-scupper drain slot
            else:
                col = c("gunmetal", 3 if y == 42 else 2)
            cv.pset_w(x, y, col)

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 3. wl-f18-in-mutant-stasis-vat.png (48x64, 3x4 — Mutant Bio-Stasis Specimen Tank)
#    3/4 Cylindrical Glowing Cyan-Emerald Bio-Stasis Vat over Steel Console Base:
#    - Top (y=2..16): 3/4 elliptical riveted steel dome cap, copper umbilical manifold,
#      twin arched ribbed bio-hoses, and emerald-teal medical cross badge
#    - Tank (x=10..37, y=14..45): Luminous cyan-emerald glass cylinder with visible 3/4
#      upper meniscus ring, external tie-rods, curved glass specular & fizzing bubbles
#    - Specimen (cx=24, cy=29): Suspended curled mutant spore-sac & writhing tendrils
#    - Base (x=5..42, y=43..61): Heavy octagonal gunmetal console with ECG waveform CRT
# =============================================================================
def build_mutant_stasis_vat(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Ground Contact Shadow Beneath Octagonal Console Base (y=58..62) ---
    cv.ellipse_fill(24.5, 59.5, 19.5, 3.2, c("gunmetal", 0))
    cv.ellipse_fill(24.0, 58.8, 17.5, 2.4, c("gunmetal", 1))

    # --- 3B. Rear Arched Ribbed Bio-Feed Hoses (x=6..41, y=4..22) ---
    for side, hx0, hx1 in ((-1, 16, 8), (1, 31, 39)):
        for t_step in range(16):
            t = t_step / 15.0
            hx = int(round(hx0 + (hx1 - hx0) * math.sin(t * math.pi * 0.65)))
            hy = int(round(5 + t * 17))
            cv.pset(hx - 1, hy, c("gunmetal", 0))
            cv.pset(hx, hy, c("gunmetal", 5 if t_step % 2 == 0 else 2))
            cv.pset(hx + 1, hy, c("gunmetal", 0))

    # --- 3C. Glowing Cyan-Emerald Cylindrical Glass Tank Body (x=10..37, y=13..45) ---
    for y in range(13, 46):
        arc_drop = int(round(2.4 * math.sqrt(max(0.0, 1.0 - 0.0))))
        for x in range(10, 38):
            nx = (x - 23.5) / 13.5
            abs_nx = abs(nx)
            curve_y = int(round(2.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y < 15 - curve_y or y > 43 + curve_y:
                continue

            if x in (10, 37):
                col = c("bio_emerald", 0)
            elif abs_nx > 0.84:
                col = c("bio_emerald", 1 if nx > 0 else 2)
            elif abs_nx > 0.62:
                col = c("bio_emerald", 2 if nx > 0 else 3)
            elif abs_nx > 0.34:
                col = c("bio_emerald", 4 if y < 38 else 3)
            else:
                col = c("bio_emerald", 5 if (19 <= y <= 37) else 4)

            # Deep core bioluminescence around suspended mutant specimen
            if math.hypot((x - 23.5) * 0.85, (y - 28.5) * 0.75) < 5.8:
                col = c("bio_emerald", 6)
            cv.pset(x, y, col)

    # 3/4 Top Elliptical Nutrient Fluid Meniscus Ring visible inside upper glass (cy=17.0)
    cv.ellipse_fill(23.5, 17.2, 12.2, 2.7, c("bio_emerald", 5))
    cv.ellipse_fill(23.5, 17.2, 10.6, 1.9, c("bio_emerald", 6))
    cv.ellipse_fill(23.5, 17.4, 8.2, 1.2, c("bio_emerald", 7))

    # --- 3D. Suspended Curled Mutant Spore-Tendril Specimen (x=15..32, y=19..41) ---
    # Umbilical neural tether descending from upper dome into specimen crown
    cv.vline(24, 15, 20, c("bio_emerald", 1))
    cv.vline(23, 16, 20, c("mutant_flesh", 2))

    specimen_glyph = [
        "....01233210....",
        "...0245543210...",
        "..013554433210..",
        "..02443gG32210..",
        "..024321123420..",
        "...01344324530..",
        "....0123345420..",
        "...02310013420..",
        "..02420..02310..",
        "..01310.01320...",
        "...020.02310....",
        "..02100210120...",
        ".0210.010..020..",
        ".010..020...010.",
        "..0....010...0..",
    ]
    spec_leg = {
        "0": c("mutant_flesh", 0),
        "1": c("mutant_flesh", 1),
        "2": c("mutant_flesh", 2),
        "3": c("mutant_flesh", 3),
        "4": c("mutant_flesh", 4),
        "5": c("mutant_flesh", 5),
        "g": c("green", 4),
        "G": c("green", 5),
    }
    cv.draw_glyph_map(16, 21, specimen_glyph, spec_leg)
    # Extra glowing mutagenic spore pustules on specimen carapace
    cv.pset(21, 23, c("green", 5))
    cv.pset(27, 26, c("green", 5))
    cv.pset(26, 29, c("bio_emerald", 7))

    # Rising oxygen/stasis micro-bubbles & vertical glass specular highlight
    for bx_b, by_b, bcol in (
        (15, 38, c("bio_emerald", 6)),
        (16, 33, c("bio_emerald", 7)),
        (15, 26, c("enamel_lab", 7)),
        (31, 39, c("bio_emerald", 6)),
        (32, 31, c("bio_emerald", 7)),
        (29, 20, c("enamel_lab", 7)),
        (19, 36, c("bio_emerald", 7)),
    ):
        cv.pset(bx_b, by_b, bcol)

    # Curved left-front specular reflection bar along armored glass cylinder (x=13..14)
    for y in range(17, 42):
        if y not in (25, 26, 34):
            cv.pset(13, y, c("enamel_lab", 7) if y < 31 else c("cryo_glass", 6))
        if 19 <= y <= 39 and y % 2 == 0:
            cv.pset(14, y, c("bio_emerald", 7))
        if 20 <= y <= 40:
            cv.pset(34, y, c("bio_emerald", 5))

    # External vertical steel containment tie-rods flanking glass cylinder (x=9..10, x=37..38)
    for rx_rod, is_left in ((9, True), (38, False)):
        for y in range(13, 45):
            cv.pset(rx_rod, y, c("gunmetal", 6 if is_left else 4))
            cv.pset(rx_rod + (-1 if is_left else 1), y, c("gunmetal", 0))
            if y in (21, 30, 39):
                cv.pset(rx_rod, y, c("gunmetal", 7))

    # --- 3E. 3/4 Top Riveted Containment Dome Cap & Emerald Medical Cross (y=2..16) ---
    cv.ellipse_fill(23.5, 11.5, 15.2, 4.5, c("gunmetal", 0))
    cv.ellipse_fill(23.5, 11.2, 14.2, 3.7, c("gunmetal", 3))
    cv.ellipse_fill(23.5, 9.2, 14.2, 4.2, c("gunmetal", 0))
    cv.ellipse_fill(23.5, 9.0, 13.2, 3.4, c("gunmetal", 5))
    cv.ellipse_fill(22.5, 8.4, 9.5, 2.2, c("gunmetal", 6))

    # Central copper/steel pressurized bio-injector cap on top of dome (x=19..28, y=2..8)
    cv.rect(20, 4, 27, 8, c("gunmetal", 0))
    cv.rect(21, 5, 26, 7, c("copper", 4))
    cv.hline(21, 26, 3, c("gunmetal", 0))
    cv.hline(21, 26, 4, c("copper", 6))
    cv.pset(22, 6, c("copper", 6))

    # Rivets along front dome collar + Emerald-Teal Medical Cross Badge (cx=24, cy=12)
    for rx_d in (12, 16, 31, 35):
        cv.pset(rx_d, 12, c("gunmetal", 7))
    cv.rect(21, 10, 26, 14, c("gunmetal", 1))
    cv.hline(22, 25, 12, c("bio_emerald", 5))
    cv.vline(23, 11, 13, c("bio_emerald", 6))
    cv.vline(24, 11, 13, c("bio_emerald", 5))

    # --- 3F. Heavy Stepped Steel Base Collar & 3/4 Sloped Instrument Console (y=43..60) ---
    # Upper glowing base socket ring (y=43..48) catching cyan-emerald under-glow from vat
    cv.ellipse_fill(23.5, 45.2, 16.5, 4.2, c("gunmetal", 0))
    cv.ellipse_fill(23.5, 44.6, 15.5, 3.4, c("gunmetal", 5))
    cv.ellipse_fill(23.5, 44.0, 13.0, 2.3, c("bio_emerald", 5))

    # Heavy octagonal gunmetal pedestal body (x=6..41, y=46..59)
    for y in range(46, 60):
        chamfer = 3 if y == 46 else (2 if y in (47, 59) else (1 if y == 58 else 0))
        xa, xb = 6 + chamfer, 41 - chamfer
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 59:
                cv.pset(x, y, c("gunmetal", 0))
            elif y == 47:
                cv.pset(x, y, c("gunmetal", 6 if x < 34 else 4))
            elif y in (56, 57) and ((x + y) % 6 < 3):
                # Subtle hazard bumper chevron along lower plinth skirt
                cv.pset(x, y, c("rust_plate", 5))
            else:
                cv.pset(x, y, c("gunmetal", 4 if x < 14 else (3 if x < 34 else 2)))

    # Projecting 3/4 Sloped Bio-Monitor Console Apron (x=11..36, y=48..57)
    cv.rect(11, 48, 36, 57, c("gunmetal", 0))
    cv.rect(12, 49, 35, 56, c("gunmetal", 2))
    cv.hline(12, 35, 49, c("gunmetal", 6))

    # Left: Dark CRT Bio-Waveform Screen (x=13..24, y=50..55) with continuous glowing ECG pulse!
    cv.rect(13, 50, 24, 55, c("gunmetal", 0))
    cv.hline(14, 23, 53, c("bio_emerald", 2))
    cv.line(16, 53, 17, 51, c("bio_emerald", 4))
    cv.line(17, 51, 18, 54, c("bio_emerald", 3))
    cv.line(18, 54, 19, 50, c("bio_emerald", 5))
    cv.line(19, 50, 20, 53, c("bio_emerald", 4))
    for ex, ey, ecol in (
        (14, 53, c("bio_emerald", 5)),
        (15, 53, c("bio_emerald", 5)),
        (17, 51, c("bio_emerald", 6)),
        (18, 54, c("bio_emerald", 5)),
        (19, 50, c("bio_emerald", 7)),
        (21, 52, c("bio_emerald", 6)),
        (22, 53, c("bio_emerald", 5)),
        (23, 53, c("bio_emerald", 5)),
    ):
        cv.pset(ex, ey, ecol)

    # Right: Twin analog dial gauges + status LEDs + side copper drain valve
    cv.rect(26, 50, 29, 53, c("yellow", 5))
    cv.pset(27, 51, c("gunmetal", 0))
    cv.pset(28, 52, c("red", 3))
    cv.rect(31, 50, 34, 53, c("yellow", 4))
    cv.pset(32, 51, c("bio_emerald", 4))
    cv.pset(26, 55, c("bio_emerald", 6))
    cv.pset(28, 55, c("bio_emerald", 5))
    cv.pset(31, 55, c("rust_plate", 6))
    cv.pset(33, 55, c("red", 4))

    # Right-side brass/copper sample drain cock (x=41..44, y=51..55)
    cv.rect(41, 52, 43, 54, c("copper", 4))
    cv.hline(41, 44, 51, c("red", 3))
    cv.pset(43, 55, c("bio_emerald", 5))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 4. wl-f18-in-chem-distillery-bench.png (64x48, 4x3 — Chemist Distillery Workbench)
#    3/4 Salvaged Timber & Steel Wasteland Chemist Workbench:
#    - Generous 3/4 tabletop (x=4..59, y=18..31) with heat-proof slate/steel burner mat
#    - Left (x=7..24, y=5..28): Brass Bunsen burner with blue gas flame, iron tripod,
#      boiling green-cyan round-bottom flask & domed copper moonshine alembic cap + lyne arm
#    - Center (x=25..39, y=7..28): Helical copper worm condenser coil in glass water jacket
#      dripping glowing anti-rad serum into corked collection jar
#    - Right (x=40..58, y=9..29): Rack of 4 glowing chem vials + brass/steel lab microscope
#    - Under-bench drawers, emerald medical-cross chem locker & lower carboy shelf
# =============================================================================
def build_chem_distillery_bench(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Ground Contact Shadow Beneath Workbench Legs & Carboys (y=43..46) ---
    cv.hline(5, 60, 45, c("gunmetal", 0))
    cv.hline(4, 59, 44, c("gunmetal", 1))
    cv.hline(6, 58, 43, c("gunmetal", 1))

    # --- 4B. Under-Bench Frame, Lower Carboy Shelf, Drawers & Chem Locker (y=30..44) ---
    # Rear shadow recess & open lower stretcher shelf (x=8..43, y=36..43)
    cv.rect(7, 32, 56, 42, c("shanty_wood", 0))
    cv.rect(8, 39, 43, 42, c("shanty_wood", 2))
    cv.hline(8, 43, 39, c("shanty_wood", 4))

    # Props stored on lower shelf: glass acid carboy (x=11..18) & rusted solvent cans (x=23..38)
    cv.ellipse_fill(14.5, 38.5, 3.2, 2.8, c("cryo_glass", 3))
    cv.ellipse_fill(13.8, 37.8, 1.6, 1.4, c("bio_emerald", 5))
    cv.rect(14, 34, 15, 36, c("copper", 4))
    cv.rect(22, 36, 28, 41, c("rust_plate", 3))
    cv.hline(22, 28, 36, c("rust_plate", 5))
    cv.rect(31, 37, 37, 41, c("vault_blue", 3))
    cv.hline(31, 37, 37, c("gunmetal", 6))

    # Two front utility drawers under tabletop (x=9..25 and x=27..42, y=32..37)
    for dx0, dx1 in ((9, 25), (27, 42)):
        cv.rect(dx0, 32, dx1, 37, c("shanty_wood", 0))
        cv.rect(dx0 + 1, 33, dx1 - 1, 36, c("shanty_wood", 3))
        cv.hline(dx0 + 1, dx1 - 1, 33, c("shanty_wood", 4))
        mid_x = (dx0 + dx1) // 2
        cv.hline(mid_x - 1, mid_x + 1, 35, c("copper", 5))

    # Right Under-Bench White Enamel First-Aid / Chems Locker with EMERALD Cross (x=44..54, y=32..42)
    cv.rect(44, 32, 54, 42, c("gunmetal", 0))
    cv.rect(45, 33, 53, 41, c("enamel_lab", 4))
    cv.hline(45, 53, 33, c("enamel_lab", 6))
    # Crisp 5x5 Emerald-Teal Medical Cross on locker door (cx=49, cy=37) — ZERO red!
    cv.hline(47, 51, 37, c("bio_emerald", 4))
    cv.vline(49, 35, 39, c("bio_emerald", 5))
    cv.pset(49, 37, c("bio_emerald", 6))
    cv.pset(46, 37, c("gunmetal", 2))

    # Four sturdy welded angle-iron corner legs (x=5..8 & x=55..58, y=31..44)
    for lx in (5, 55):
        cv.rect(lx, 31, lx + 3, 44, c("gunmetal", 0))
        cv.vline(lx + 1, 31, 43, c("gunmetal", 5))
        cv.vline(lx + 2, 31, 43, c("rust_plate", 2))
        cv.pset(lx + 1, 33, c("gunmetal", 7))
        cv.pset(lx + 1, 41, c("gunmetal", 6))

    # --- 4C. Generous 3/4 Workbench Tabletop Slab & Rear Splash-Lip (x=4..59, y=15..31) ---
    # Rear raised wooden splashback & iron apparatus support rail (x=5..58, y=14..18)
    cv.rect(5, 15, 58, 18, c("shanty_wood", 0))
    cv.hline(6, 57, 16, c("shanty_wood", 5))
    cv.hline(6, 57, 17, c("shanty_wood", 3))

    # 3/4 Top Plank Surface (x=4..59, y=18..29) + Front Timber Edge Fascia (y=30..31)
    for y in range(18, 30):
        for x in range(4, 60):
            n = hnoise(x, y, 313)
            if x in (4, 59) or y == 18:
                col = c("shanty_wood", 0)
            elif 7 <= x <= 32 and 19 <= y <= 28:
                # Riveted dark gunmetal heat-shield mat under Bunsen burner & still
                if x in (7, 32) or y in (19, 28):
                    col = c("gunmetal", 1)
                else:
                    col = c("gunmetal", 4 if (n > 150 and y < 25) else 3)
            elif y in (22, 26):
                col = c("shanty_wood", 2)  # horizontal plank joint groove
            else:
                col = c("shanty_wood", 5 if (y < 22 and n > 95) else (4 if n > 60 else 3))
            cv.pset(x, y, col)

    # Rivets on steel burner mat + front edge bevel (y=29..31)
    for rx_m in (9, 20, 30):
        cv.pset(rx_m, 20, c("gunmetal", 7))
        cv.pset(rx_m, 27, c("gunmetal", 6))
    cv.hline(4, 59, 29, c("shanty_wood", 6))
    cv.hline(4, 59, 30, c("shanty_wood", 3))
    cv.hline(4, 59, 31, c("shanty_wood", 0))

    # --- 4D. Left: Bunsen Burner, Iron Tripod, Boiling Flask & Copper Alembic Still ---
    # Brass Bunsen burner base & barrel (x=12..16, y=23..27) + vivid blue-cyan gas flame
    cv.hline(12, 16, 27, c("copper", 3))
    cv.vline(14, 24, 26, c("copper", 5))
    cv.pset(13, 23, c("vault_blue", 5))
    cv.pset(15, 23, c("vault_blue", 5))
    cv.pset(14, 23, c("cryo_glass", 7))
    cv.pset(14, 22, c("cryo_glass", 6))

    # Wrought-iron tripod stand & wire-gauze heating ring (x=9..19, y=20..27)
    cv.hline(9, 19, 20, c("gunmetal", 5))
    cv.hline(9, 19, 21, c("gunmetal", 0))
    cv.line(10, 21, 8, 27, c("gunmetal", 0))
    cv.line(18, 21, 20, 27, c("gunmetal", 2))

    # Round-bottom boiling glass flask (cx=14.0, cy=16.0, r=4.6) half-full of glowing anti-rad brew
    for y in range(11, 21):
        for x in range(9, 20):
            d = math.hypot(x - 14.0, y - 16.0)
            if d <= 4.7:
                if d >= 3.7:
                    col = c("bio_emerald", 0) if y >= 15 else c("cryo_glass", 1)
                elif y >= 15:
                    col = c("bio_emerald", 6 if (x + y) % 3 == 0 else (5 if x <= 14 else 4))
                else:
                    col = c("cryo_glass", 5 if x <= 12 else 3)
                cv.pset(x, y, col)
    cv.pset(11, 14, c("enamel_lab", 7))
    cv.pset(13, 17, c("bio_emerald", 7))

    # Riveted Domed Copper Moonshine Alembic Cap (x=11..17, y=6..11) + Swan-Neck Lyne Pipe -> Condenser
    for y in range(6, 12):
        hw = 2 if y == 6 else 3
        for x in range(14 - hw, 14 + hw + 1):
            if x in (14 - hw, 14 + hw) or y == 6:
                cv.pset(x, y, c("copper", 0))
            else:
                cv.pset(x, y, c("copper", 6 if x == 13 else (4 if x <= 15 else 2)))
    # Arched copper lyne arm pipe connecting alembic cap (15,6) over to condenser top (29,9)
    lyne_pts = [
        (15, 6), (16, 5), (17, 5), (18, 5), (19, 5), (20, 5), (21, 6),
        (22, 6), (23, 6), (24, 7), (25, 7), (26, 7), (27, 8), (28, 8), (29, 9),
    ]
    for lx_p, ly_p in lyne_pts:
        cv.pset(lx_p, ly_p - 1, c("copper", 0))
        cv.pset(lx_p, ly_p, c("copper", 5))
        cv.pset(lx_p, ly_p + 1, c("copper", 2))

    # --- 4E. Center: Glass Condenser Column with Helical Copper Coil & Receiver Jar ---
    # Iron ring-stand post (x=25, y=8..26) supporting clear glass water-jacket cylinder (x=26..33, y=9..23)
    cv.vline(25, 8, 26, c("gunmetal", 0))
    cv.hline(24, 27, 26, c("gunmetal", 4))
    for y in range(9, 24):
        for x in range(26, 34):
            if x in (26, 33) or y in (9, 23):
                cv.pset(x, y, c("cryo_glass", 1))
            else:
                cv.pset(x, y, c("cryo_glass", 4 if x <= 28 else 2))
    # Helical copper worm coil spiraling down inside glass condenser jacket!
    for cy_c in (11, 14, 17, 20):
        cv.hline(28, 31, cy_c, c("copper", 5))
        cv.hline(28, 31, cy_c + 1, c("copper", 2))
        cv.pset(28, cy_c, c("copper", 6))
    cv.vline(27, 10, 22, c("enamel_lab", 7))

    # Copper drip spout -> Corked Glass Receiver Jar filled with glowing cyan-teal distillate (x=34..39, y=19..27)
    cv.line(32, 22, 36, 20, c("copper", 4))
    cv.rect(34, 20, 39, 27, c("bio_emerald", 0))
    cv.rect(35, 21, 38, 23, c("cryo_glass", 4))
    cv.rect(35, 23, 38, 26, c("bio_emerald", 5))
    cv.pset(36, 24, c("bio_emerald", 7))
    cv.pset(35, 21, c("enamel_lab", 7))
    cv.hline(35, 38, 19, c("rust_plate", 5))  # cork stopper

    # --- 4F. Right: Glowing Chem Vial Rack (x=41..49) & Brass/Steel Microscope (x=50..58) ---
    # Wooden test-tube rack (x=41..49, y=21..27) with 4 multicolor glowing wasteland vials!
    cv.hline(41, 49, 22, c("shanty_wood", 5))
    cv.hline(41, 49, 26, c("shanty_wood", 3))
    cv.vline(41, 21, 27, c("shanty_wood", 0))
    cv.vline(49, 21, 27, c("shanty_wood", 0))
    vials = [
        (42, c("green", 5), c("green", 3)),
        (44, c("bio_emerald", 6), c("bio_emerald", 4)),
        (46, c("rust_plate", 7), c("rust_plate", 5)),
        (48, c("mutant_flesh", 4), c("mutant_flesh", 2)),
    ]
    for vx, v_hi, v_lo in vials:
        cv.pset(vx, 18, c("enamel_lab", 6))
        cv.pset(vx, 19, c("cryo_glass", 5))
        cv.pset(vx, 20, v_hi)
        cv.pset(vx, 21, v_hi)
        cv.pset(vx, 23, v_lo)
        cv.pset(vx, 24, v_lo)
        cv.pset(vx, 25, c("gunmetal", 0))

    # Classic Pre-War Monocular Brass & Gunmetal Microscope (x=50..58, y=9..27)
    scope_glyph = [
        "..bB....",
        "..bB....",
        "...bB...",
        "...0560.",
        "..043560",
        "..bB..50",
        "......50",
        ".0ggg050",
        ".0111450",
        "...0450.",
        "..056540",
        ".0123320",
    ]
    scope_leg = {
        "0": c("gunmetal", 0),
        "1": c("gunmetal", 2),
        "2": c("gunmetal", 3),
        "3": c("gunmetal", 4),
        "4": c("gunmetal", 5),
        "5": c("gunmetal", 6),
        "6": c("enamel_lab", 7),
        "b": c("copper", 5),
        "B": c("copper", 3),
        "g": c("bio_emerald", 6),
    }
    cv.draw_glyph_map(50, 15, scope_glyph, scope_leg)
    # Brass fine-focus knob on microscope arm
    cv.pset(57, 21, c("rust_plate", 7))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 5. wl-f18-in-cryo-sleep-pod.png (48x64, 3x4 — Vault Cryogenic Stasis Pod)
#    Tilted 3/4 Pre-War Vault Cryogenic Stasis Pod:
#    - 3/4 Top Cryo-Header & Dewar Manifold (y=2..16): Clear horizontal top hood plane,
#      pressurized cryo-nitrogen dome cap, golden-ochre Vault trim & emerald stasis cross
#    - Reclined Frosted Blue-Cyan Armored Canopy (x=11..36, y=15..45): Stepped 3/4 taper
#      widening toward the foreground footwell, internal cushioned berth & frost rime
#    - Left Side Biometric Gauge Console (x=3..9, y=20..39) with twin analog dials & LEDs
#    - Hydraulic Tilt Struts, Ribbed Cryo-Coolant Hoses & Projecting 3/4 Footwell Deck
# =============================================================================
def build_cryo_sleep_pod(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Ground Contact Shadow Beneath Reclined Hydraulic Pod Base (y=58..62) ---
    cv.ellipse_fill(24.5, 59.6, 20.0, 3.3, c("gunmetal", 0))
    cv.ellipse_fill(24.0, 58.8, 18.0, 2.4, c("gunmetal", 1))

    # --- 5B. Flanking Ribbed Cryo-Coolant Hoses & Frosted Floor Manifold (x=3..45, y=27..58) ---
    # Left flexible armored cryo hose descending from gauge pod to floor port (x=4..7, y=39..56)
    for y in range(39, 57):
        hx_l = 5 + (1 if y >= 49 else 0)
        cv.pset(hx_l - 1, y, c("gunmetal", 0))
        if y in (42, 48, 54):
            cv.pset(hx_l, y, c("cryo_glass", 5))
        else:
            cv.pset(hx_l, y, c("gunmetal", 5 if y % 2 == 0 else 2))
        cv.pset(hx_l + 1, y, c("gunmetal", 1))
        cv.pset(hx_l + 2, y, c("gunmetal", 0))

    # Right twin ribbed liquid-nitrogen hoses + copper deck valve & frost vapor wisps
    for y in range(27, 56):
        hx_r = 40 + int(round(math.sin((y - 27) * 0.24) * 1.4))
        cv.pset(hx_r - 1, y, c("gunmetal", 0))
        cv.pset(hx_r, y, c("gunmetal", 5 if y % 2 == 0 else 2))
        cv.pset(hx_r + 1, y, c("cryo_glass", 5) if y % 4 == 0 else c("gunmetal", 1))
        cv.pset(hx_r + 2, y, c("gunmetal", 0))
    cv.rect(39, 54, 44, 58, c("gunmetal", 0))
    cv.rect(40, 55, 43, 57, c("copper", 4))
    cv.hline(40, 43, 54, c("copper", 6))
    for vx_m, vy_m in ((43, 52), (44, 50), (42, 49)):
        cv.pset(vx_m, vy_m, c("cryo_glass", 6 if vy_m >= 50 else 5))

    # --- 5C. Reclined 3/4 Vault-Blue & Gunmetal Pod Body (Tapered for 3/4 Reclined Tilt!) ---
    # Upper hood starts narrower at rear-top (x=11..36) and widens down to foreground footwell (x=7..40)
    for y in range(3, 60):
        if y <= 8:
            xa, xb = 11 + (8 - y), 36 - (8 - y)
        elif y <= 46:
            spread = (y - 8) // 13  # gradual 3/4 reclined perspective flare toward viewer!
            xa, xb = 10 - spread, 37 + spread
        elif y <= 55:
            xa, xb = 7, 40
        else:
            chamfer = y - 55
            xa, xb = 7 + chamfer, 40 - chamfer

        for x in range(xa, xb + 1):
            if x in (xa, xb) or y in (3, 59):
                col = c("vault_blue", 0) if y < 46 else c("gunmetal", 0)
            elif y <= 11:
                # 3/4 Horizontal Top Vault-Blue Hood Surface (seen from above!)
                if y == 11:
                    col = c("rust_plate", 6 if x < 28 else 5)  # golden-ochre Vault collar trim
                elif y == 10:
                    col = c("enamel_lab", 6) if 14 <= x <= 33 else c("vault_blue", 5)
                elif 18 <= x <= 29 and 5 <= y <= 8:
                    col = c("gunmetal", 6 if y <= 6 else 4)
                else:
                    col = c("vault_blue", 5 if y <= 7 and x < 26 else (4 if x < 31 else 3))
            elif y in (12, 13, 14):
                # Sloped Hood Brow Fascia above canopy
                col = c("rust_plate", 5) if y == 12 else c("vault_blue", 3 if x < 28 else 2)
            elif y >= 46:
                # Projecting 3/4 Foreground Footwell Deck (y=46..49 top lip, y=50..58 front bulkhead)
                if y == 46:
                    col = c("gunmetal", 7 if 11 <= x <= 35 else 5)
                elif y in (47, 48):
                    col = c("vault_blue", 5 if y == 47 else 4)
                elif y == 49:
                    col = c("gunmetal", 0)
                elif y in (53, 54) and (11 <= x <= 36):
                    col = c("rust_plate", 6) if ((x + y) % 6 < 3) else c("gunmetal", 1)
                else:
                    col = c("gunmetal", 4 if x < 16 else (3 if x < 33 else 2))
            else:
                # Side Vault-blue armor cowling rails flanking the reclined canopy
                if x <= xa + 2:
                    col = c("vault_blue", 5 if x == xa + 1 else 4)
                elif x >= xb - 2:
                    col = c("vault_blue", 2 if x == xb - 2 else 1)
                else:
                    col = c("gunmetal", 4)
            cv.pset(x, y, col)

    # Top Cryo-Dewar Pressure Cap (x=20..27, y=2..6) + Arched Copper Return Lines + Stasis Cross
    cv.rect(20, 2, 27, 5, c("gunmetal", 0))
    cv.rect(21, 3, 26, 4, c("copper", 5))
    cv.pset(22, 3, c("copper", 6))
    # Overhead continuous copper cryo-return pipes from top dewar to side manifolds
    cv.line(19, 4, 12, 7, c("gunmetal", 0))
    cv.line(19, 3, 12, 6, c("copper", 5))
    cv.line(11, 7, 7, 19, c("gunmetal", 0))
    cv.line(10, 7, 6, 19, c("copper", 5))
    cv.line(28, 4, 35, 7, c("gunmetal", 0))
    cv.line(28, 3, 35, 6, c("copper", 4))
    cv.line(36, 7, 41, 26, c("gunmetal", 0))
    cv.line(35, 7, 40, 26, c("copper", 4))
    for vx in (19, 21, 26, 28):
        cv.pset(vx, 7, c("cryo_glass", 5))
    cv.rect(21, 11, 26, 14, c("gunmetal", 1))
    cv.hline(22, 25, 12, c("bio_emerald", 5))
    cv.vline(23, 11, 13, c("bio_emerald", 6))
    cv.vline(24, 11, 13, c("bio_emerald", 5))

    # Brushed steel structural rivets along Vault-blue left & right side armor cowlings
    for ry_cow in (18, 29, 41):
        taper_c = (ry_cow - 8) // 13
        cv.pset(11 - taper_c, ry_cow, c("gunmetal", 7))
        cv.pset(36 + taper_c, ry_cow, c("gunmetal", 6))

    # --- 5D. Frosted Blue-Cyan Armored Canopy Glass & Cushioned Cryo-Berth (y=15..45) ---
    for y in range(15, 46):
        taper = (y - 15) // 16
        g_chamfer = 2 if y in (15, 45) else (1 if y in (16, 44) else 0)
        xa, xb = (13 - taper) + g_chamfer, (34 + taper) - g_chamfer
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y in (15, 45):
                cv.pset(x, y, c("gunmetal", 0))
                continue
            if x in (xa + 1, xb - 1) or y in (16, 44):
                cv.pset(x, y, c("gunmetal", 6 if (x == xa + 1 or y == 16) else 2))
                continue

            # Inside cryo pod: contoured stasis headrest, shoulder harness & edge frost rime
            dist_edge = min(x - (xa + 2), (xb - 2) - x, y - 17, 43 - y)
            frost_n = hnoise(x, y, 409)
            in_pillow = (19 <= x <= 28) and (18 <= y <= 23)
            in_harness = (17 <= x <= 30) and (25 <= y <= 40) and (abs(x - 23.5) <= 5.5 - (y - 25) * 0.1)

            if dist_edge == 0 and frost_n > 70:
                col = c("enamel_lab", 7) if frost_n > 165 else c("cryo_glass", 6)
            elif dist_edge == 1 and frost_n > 130:
                col = c("cryo_glass", 6 if frost_n > 190 else 5)
            elif dist_edge == 2 and frost_n > 205:
                col = c("cryo_glass", 5)
            elif in_pillow:
                col = c("cryo_glass", 3 if (y == 19 and 21 <= x <= 26) else (2 if abs(x - 23.5) > 2.0 else 1))
            elif in_harness:
                col = c("cryo_glass", 1 if x > 23 else 2)
            else:
                col = c("cryo_glass", 4 if (x < 24 and y < 34) else 3)
            cv.pset(x, y, col)

    # Crisp diagonal armored-glass specular streaks & frost crystal clusters
    cv.line(15, 29, 25, 18, c("cryo_glass", 6))
    cv.line(16, 30, 26, 19, c("enamel_lab", 7))
    cv.line(16, 42, 30, 28, c("cryo_glass", 5))
    cv.line(17, 43, 27, 33, c("cryo_glass", 6))

    # Two external arched gunmetal canopy clamp ribs & copper latches (y=25 & y=35)
    for ry_rib in (25, 35):
        cv.hline(11, 36, ry_rib, c("gunmetal", 6))
        cv.hline(11, 36, ry_rib + 1, c("gunmetal", 0))
        cv.pset(15, ry_rib, c("enamel_lab", 7))
        cv.rect(9, ry_rib - 1, 11, ry_rib + 1, c("copper", 4))
        cv.rect(36, ry_rib - 1, 38, ry_rib + 1, c("gunmetal", 5))

    # --- 5E. Left Side Biometric Status Gauge Pod & Foreground Hydraulic Pistons ---
    cv.rect(3, 20, 9, 39, c("gunmetal", 0))
    cv.rect(4, 21, 8, 38, c("gunmetal", 3))
    cv.hline(4, 8, 21, c("gunmetal", 6))
    for gy_d in (23, 29):
        cv.rect(5, gy_d, 7, gy_d + 3, c("enamel_lab", 6))
        cv.pset(6, gy_d + 1, c("gunmetal", 0))
        cv.pset(7, gy_d, c("bio_emerald", 5))
    cv.pset(5, 35, c("bio_emerald", 6))
    cv.pset(7, 35, c("cryo_glass", 6))
    cv.pset(5, 37, c("rust_plate", 6))

    # Twin foreground silver hydraulic tilt cylinders flanking footwell (x=8..9 & x=38..39, y=46..57)
    for px_h in (8, 38):
        cv.vline(px_h, 46, 57, c("gunmetal", 7))
        cv.vline(px_h + 1, 46, 57, c("gunmetal", 2))
    # Footwell glowing cryo-bar & floor anchor bolts
    cv.rect(18, 50, 29, 52, c("gunmetal", 0))
    cv.hline(19, 28, 51, c("cryo_glass", 6))
    for bx_f in (12, 18, 29, 35):
        cv.pset(bx_f, 57, c("gunmetal", 7))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 6. wl-f18-in-fusion-reactor-cabinet.png (64x64, 4x4 — Micro-Fusion Reactor Rack)
#    Heavy Riveted Vault Micro-Fusion Power Core Cabinet:
#    - 3/4 Top Deck (x=7..56, y=3..20): Brushed gunmetal roof crowned with twin ceramic
#      & copper step-up transformer coils + central exhaust louver grille
#    - Upper Instrument Header (x=10..53, y=21..30): Twin analog voltmeters & indicator lamps
#    - Left-Center Bay (x=11..39, y=31..50): Octagonal bolted blast window framing a
#      blazing white-cyan magnetic pinch micro-fusion plasma sphere & crackling arcs
#    - Right Bay (x=41..53, y=31..50): Exposed parallel copper busbars & crimson-handled
#      two-pole high-voltage knife-switch lever with side throw grip & contact spark
#    - Lower Hazard Chevron Kickplate, Cooling Louvers, Heavy Skids & Floor Cables
# =============================================================================
def build_fusion_reactor_cabinet(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 6A. Ground Contact Shadow & Exiting Armored Floor Power Cables (y=55..62) ---
    cv.hline(6, 60, 61, c("gunmetal", 0))
    cv.hline(5, 59, 60, c("gunmetal", 1))
    # Heavy braided power cables snaking out from bottom-right conduit gland (x=55..62, y=54..60)
    for cy_cab, ccol in ((56, c("gunmetal", 4)), (58, c("copper", 4))):
        cv.line(55, cy_cab - 1, 61, cy_cab + 1, c("gunmetal", 0))
        cv.line(55, cy_cab - 2, 61, cy_cab, ccol)

    # Side forged steel lifting lugs bolted to upper left & right flanks (y=23..28)
    for lx_lug, is_left in ((4, True), (58, False)):
        cv.rect(lx_lug, 23, lx_lug + 1, 28, c("gunmetal", 0))
        cv.vline(lx_lug + (1 if is_left else 0), 24, 27, c("gunmetal", 5))

    # --- 6B. Main 3/4 Riveted Vault Gunmetal Cabinet Chassis & Top Deck (x=6..57, y=8..60) ---
    # 3/4 Horizontal Top Roof Deck (x=6..57, y=8..20 — 13px visible top plane!)
    for y in range(8, 21):
        inset = max(0, (14 - y) // 2)
        xa, xb = 6 + inset, 57 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 8:
                col = c("gunmetal", 0)
            elif y == 19:
                col = c("gunmetal", 7)
            elif y == 20:
                col = c("gunmetal", 0)
            elif 26 <= x <= 37 and 10 <= y <= 17:
                # Recessed top exhaust louver vents + warm copper coil busbar bridge
                if y == 10:
                    col = c("copper", 5)
                else:
                    col = c("gunmetal", 1 if y % 2 == 0 else 5)
            else:
                n = hnoise(x, y, 503)
                col = c("gunmetal", 6 if (y >= 16 and x < 44) else (5 if n > 80 else 4))
            cv.pset(x, y, col)

    # Twin Top Ceramic Bushings & Copper-Wound Transformer Coils (x=12..23 & x=40..51, y=3..16)
    for tx0 in (12, 40):
        for bx_ins in (tx0 + 2, tx0 + 7):
            for y in range(3, 9):
                cv.pset(bx_ins - 1, y, c("gunmetal", 0))
                cv.pset(bx_ins, y, c("enamel_lab", 6 if y % 2 == 1 else 3))
                cv.pset(bx_ins + 1, y, c("enamel_lab", 4 if y % 2 == 1 else 1))
                cv.pset(bx_ins + 2, y, c("gunmetal", 0))
            cv.hline(bx_ins, bx_ins + 1, 3, c("copper", 6))
        for y in range(8, 17):
            for x in range(tx0, tx0 + 12):
                if x in (tx0, tx0 + 11) or y in (8, 16):
                    cv.pset(x, y, c("copper", 0))
                elif x in (tx0 + 1, tx0 + 10):
                    cv.pset(x, y, c("gunmetal", 5 if x == tx0 + 1 else 2))
                else:
                    cv.pset(x, y, c("copper", 6 if (x % 2 == 0 and y < 13) else (4 if x % 2 == 0 else 2)))

    # Front Vertical Riveted Cabinet Body (x=6..57, y=21..59)
    for y in range(21, 60):
        for x in range(6, 58):
            if x in (6, 57) or y == 59:
                col = c("gunmetal", 0)
            elif x in (7, 8, 9):
                col = c("gunmetal", 6 if x == 7 else 4)
            elif x in (54, 55, 56):
                col = c("gunmetal", 3 if x == 54 else 2)
            else:
                col = c("gunmetal", 3 if x < 41 else 2)
            cv.pset(x, y, col)

    # Corner structural steel rivets every 5px down left & right angle-iron posts
    for ry_r in range(23, 58, 5):
        cv.pset(8, ry_r, c("gunmetal", 7))
        cv.pset(55, ry_r, c("gunmetal", 6))

    # --- 6C. Upper Instrument Header: Twin Analog Voltmeters & Status Lamps (y=21..30) ---
    cv.rect(10, 21, 53, 30, c("gunmetal", 0))
    cv.rect(11, 22, 52, 29, c("gunmetal", 1))

    # Two pre-war analog voltmeter / megawatt dials (x=12..24 & x=26..38, y=22..29)
    for vx0, needle_dx in ((12, -2), (26, 2)):
        cv.rect(vx0, 22, vx0 + 12, 29, c("gunmetal", 0))
        cv.rect(vx0 + 1, 23, vx0 + 11, 28, c("yellow", 5))
        cv.hline(vx0 + 2, vx0 + 7, 24, c("bio_emerald", 4))
        cv.hline(vx0 + 8, vx0 + 10, 24, c("red", 3))
        mid_v = vx0 + 6
        cv.line(mid_v, 28, mid_v + needle_dx, 24, c("gunmetal", 0))
        cv.pset(mid_v, 28, c("copper", 5))

    # Right instrument cluster: Emerald online lamp, Amber load lamp, Red HV lamp & toggle switches
    for lx_i, lcol_hi, lcol_lo in (
        (41, c("bio_emerald", 6), c("bio_emerald", 4)),
        (45, c("rust_plate", 7), c("rust_plate", 5)),
        (49, c("red", 5), c("red", 3)),
    ):
        cv.rect(lx_i, 23, lx_i + 2, 25, lcol_lo)
        cv.pset(lx_i + 1, 23, lcol_hi)
        cv.vline(lx_i + 1, 27, 28, c("gunmetal", 6))

    # --- 6D. Central Glowing Cyan Plasma Containment Window (x=11..39, y=31..50) ---
    for y in range(31, 51):
        chamfer = 2 if y in (31, 50) else (1 if y in (32, 49) else 0)
        xa, xb = 11 + chamfer, 39 - chamfer
        for x in range(xa, xb + 1):
            on_outer = x in (xa, xb) or y in (31, 50)
            in_core_win = (14 <= x <= 36) and (34 <= y <= 47) and not (
                (x in (14, 36)) and (y in (34, 47))
            )
            if on_outer:
                cv.pset(x, y, c("gunmetal", 0))
            elif not in_core_win:
                if y == 48 and 16 <= x <= 34:
                    cv.pset(x, y, c("cryo_glass", 5))
                else:
                    cv.pset(x, y, c("gunmetal", 6 if (y == 32 or x == xa + 1) else 4))
            else:
                d_core = math.hypot(x - 25.0, y - 40.5)
                if d_core <= 2.3:
                    col = c("cryo_glass", 7)
                elif d_core <= 4.2:
                    col = c("cryo_glass", 6)
                elif d_core <= 6.2:
                    col = c("bio_emerald", 6) if (x + y) % 3 == 0 else c("cryo_glass", 5)
                elif d_core <= 8.5:
                    col = c("vault_blue", 5 if d_core < 7.3 else 4)
                else:
                    col = c("vault_blue", 1 if (x + y) % 4 == 0 else 0)
                cv.pset(x, y, col)

    # Top & Bottom Copper Magnetic Pinch Electrodes + Crackling Cyan Plasma Arcs
    for ey_top, ey_bot in ((34, 36), (45, 47)):
        cv.rect(23, ey_top, 27, ey_bot, c("copper", 4))
        cv.vline(24, ey_top, ey_bot, c("copper", 6))
    cv.line(21, 40, 15, 36, c("cryo_glass", 6))
    cv.line(29, 39, 35, 36, c("cryo_glass", 6))
    cv.line(21, 42, 16, 45, c("bio_emerald", 6))
    cv.line(29, 42, 35, 45, c("cryo_glass", 5))
    for bx_w in (15, 25, 35):
        cv.pset(bx_w, 32, c("gunmetal", 7))
        cv.pset(bx_w, 49, c("gunmetal", 6))

    # --- 6E. Right Bay: Copper Busbars (Lower/Upper) & Distinct Knife-Switch Lever (x=40..59, y=31..50) ---
    cv.rect(40, 31, 53, 50, c("gunmetal", 0))
    cv.rect(41, 32, 52, 49, c("gunmetal", 0))

    # Three crisp vertical copper busbars at bottom (y=43..49) & top feeder stubs (y=32..34)
    for bx_bus in (42, 46, 50):
        for y in range(43, 49):
            cv.pset(bx_bus, y, c("copper", 6))
            cv.pset(bx_bus + 1, y, c("copper", 3))
        cv.hline(bx_bus, bx_bus + 1, 45, c("enamel_lab", 5))  # ceramic busbar clamp
        for y in range(32, 35):
            cv.pset(bx_bus, y, c("copper", 5))
            cv.pset(bx_bus + 1, y, c("copper", 2))

    # Distinct Two-Pole Knife-Switch on dark slate backplate (y=35..42) + external side throw handle!
    for kx in (43, 48):
        cv.rect(kx, 41, kx + 1, 42, c("gunmetal", 6))  # lower hinge jaw
        cv.rect(kx, 35, kx + 1, 36, c("copper", 6))    # upper contact jaw
        cv.line(kx, 41, kx + 1, 36, c("copper", 6))    # gleaming angled knife blade
    # Thick insulated crimson bakelite crossbar + projecting right-side throw handle (x=42..60, y=35..38)
    cv.rect(42, 36, 52, 38, c("red", 2))
    cv.hline(43, 51, 36, c("red", 5))
    cv.hline(53, 58, 37, c("gunmetal", 5))
    cv.rect(58, 35, 60, 39, c("red", 3))
    cv.pset(59, 36, c("red", 5))
    # Bright cyan-white electric arc spark at left knife-switch jaw
    cv.pset(44, 35, c("cryo_glass", 7))
    cv.pset(45, 34, c("cryo_glass", 6))

    # --- 6F. Lower Hazard Chevron Trim, Cooling Intake Louvers & Anchored Skids (y=51..60) ---
    for y in range(51, 54):
        for x in range(10, 54):
            stripe = ((x + y) % 6) < 3
            cv.pset(x, y, c("rust_plate", 6 if y == 51 else 5) if stripe else c("gunmetal", 1))

    for ly_v in (55, 57):
        cv.hline(12, 38, ly_v, c("gunmetal", 0))
        cv.hline(41, 51, ly_v, c("gunmetal", 0))
    for sx_foot in (6, 48):
        cv.rect(sx_foot, 58, sx_foot + 9, 60, c("gunmetal", 0))
        cv.hline(sx_foot + 1, sx_foot + 8, 58, c("gunmetal", 5))
        cv.pset(sx_foot + 2, 59, c("gunmetal", 7))
        cv.pset(sx_foot + 7, 59, c("gunmetal", 7))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# CLI Entry Point — Stage in TemporaryDirectory, Verify, Emit 1x & 4x Previews
# =============================================================================
BUILDERS = [
    ("wl-f18-in-wall-scrap-shanty.png", build_wall_scrap_shanty, True),
    ("wl-f18-in-wall-biolab-cleanroom.png", build_wall_biolab_cleanroom, True),
    ("wl-f18-in-mutant-stasis-vat.png", build_mutant_stasis_vat, False),
    ("wl-f18-in-chem-distillery-bench.png", build_chem_distillery_bench, False),
    ("wl-f18-in-cryo-sleep-pod.png", build_cryo_sleep_pod, False),
    ("wl-f18-in-fusion-reactor-cabinet.png", build_fusion_reactor_cabinet, False),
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
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
    default_pieces = repo_root / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "pieces"

    ap = argparse.ArgumentParser(
        description="Generate F62 Wasteland-Ruins Seamless Indoor Walls & Bio-Lab Furniture A (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to wasteland-ruins.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_wasteland_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f62_wasteland_") as tmp:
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
