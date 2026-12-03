#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel Art Generator — G43 (`wasteland-ruins` Power/Gate Structures, Armored Vehicles & Watchtower).

Target batch: `tiledata/wasteland-ruins/ogv2-w12` (ONLY 6 sprites)
Palette lock: `harness/object-gen-v2/palettes/wasteland-ruins.json`
  - palette_violations == 0
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black_pixels == 0 (zero #000000; material-colored [0] soft contours)

Gold Standard Anchors:
  - `harness/object-gen-v2/SKILL.md`
  - `harness/object-gen-v2/references/mc-prop-kr-porter-blue-r.png` (5x2 3/4 vehicle proportions)
  - `harness/object-gen-v2/references/mc-c-campus-bus-shelter.png` (3/4 shelter & glass/frame craft)
  - `harness/object-gen-v2/palettes/wasteland-ruins.json`

Generated Sprites (1x native 16px-grid pixel art):
  1. `wl-w12-wind-solar-station.png`  (5x6 = 80x96px)
     Improvised survivor off-grid power plant: 3/4 concrete/steel skid pad, tapered 4-leg
     lattice steel mast, 3-blade salvaged sheet-metal wind turbine rotor w/ red warning tips
     & hazard tail vane, tilted 3/4 dark-blue solar panel rack, MPPT cabinet w/ green LEDs,
     and 3/4 battery bank w/ copper busbars.
  2. `wl-w12-scrap-gatehouse.png`     (6x4 = 96x64px)
     Fortified settlement double scrap-gatehouse w/ passable center portal (`dx=2..3, ry=2..3`):
     twin sandbagged & corrugated-iron guard bastions, overhead 3/4 timber-and-steel catwalk
     w/ razor barbed-wire coils, red STOP & yellow diamond road-sign armor patches, and
     swung-open arched iron double gates.
  3. `wl-w12-armored-rig-truck.png`   (5x2 = 80x32px, `--urban-class truck-side`)
     Mad-Max style 3/4 armored heavy cargo truck anchored 1:1 to `mc-prop-kr-porter-blue-r`:
     welded steel V-plow ram, louver/mesh armored cab windows, ~30% 3/4 cab & cargo roof w/
     roof rack, spare tire & twin vertical exhaust stacks, riveted rusted box w/ hazard
     stencil, and rugged dual rear tires + front wheel.
  4. `wl-w12-rusted-bus-shelter.png`  (6x2 = 96x32px, `--urban-class bus-side`)
     Classic yellow school bus converted into a 3/4 fortified barricade shelter: ~30% 3/4
     curved yellow roof w/ escape hatches, solar/scrap patch & stove pipe, steel/mesh plated
     passenger windows w/ warm interior light slits, kuro rub-rails, and wheelless chassis
     resting on cinderblocks & stacked burlap sandbags.
  5. `wl-w12-wrecked-sedan.png`       (4x2 = 64x32px, `--urban-class car-side`)
     Sun-bleached teal-and-rust post-apocalyptic wrecked sedan: ~30% 3/4 roof & trunk top
     planes, propped-open front hood revealing rusted V8 engine block & brass radiator hoses,
     spiderweb-cracked windshield, flat hubcapless steel wheels, and desert sand drift at base.
  6. `wl-w12-sniper-watchtower.png`   (3x5 = 48x80px)
     Tall cross-braced rusted steel-scaffolding watchtower: concrete footers, steel access
     ladder, elevated 3/4 timber plank platform ringed by stacked burlap sandbags w/ sniper
     rifle embrasure, draped woodland camo netting strip, slanted 3/4 corrugated tin sun-roof,
     and mounted swiveling halogen searchlight.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from PIL import Image

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g43"

RAMP_ALIASES: dict[str, str] = {
    "terracotta": "aka",
    "slate": "kawara",
    "tan": "cream",
    "brass": "yellow",
}


# =============================================================================
# Locked Palette Loader & Ramp Accessors
# =============================================================================


class FablePalette:
    """Strictly locked color lookup against `palettes/wasteland-ruins.json`."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {}
        self.allowed_rgb: set[RGB] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[Color] = []
            for hx in hex_list:
                s = hx.strip()
                r = int(s[1:3], 16)
                g = int(s[3:5], 16)
                b = int(s[5:7], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def resolve_ramp(self, ramp: str) -> str:
        if ramp in self.ramps:
            return ramp
        mapped = RAMP_ALIASES.get(ramp)
        if mapped and mapped in self.ramps:
            return mapped
        raise KeyError(f"Unknown palette ramp {ramp!r}")

    def c(self, ramp: str, idx: int) -> Color:
        """Return RGBA color `(r, g, b, 255)` from named ramp and step index."""
        key = self.resolve_ramp(ramp)
        arr = self.ramps[key]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {key!r} (from {ramp!r}) index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]

    def ramp(self, name: str) -> list[Color]:
        """Return full list of RGBA steps for a named material ramp."""
        return list(self.ramps[self.resolve_ramp(name)])


# =============================================================================
# Pixel Canvas & Crisp 1x Drawing Primitives (Zero Anti-Aliasing)
# =============================================================================


class PixelCanvas:
    """Integer-grid RGBA pixel canvas guaranteeing binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int, pal: FablePalette) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Invalid sprite dimensions {width}x{height}; must be positive multiples of 16")
        self.w = width
        self.h = height
        self.pal = pal
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(width)] for _ in range(height)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> Color:
        if not self.in_bounds(x, y):
            return TRANSPARENT
        return self.px[y][x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.px[y][x][3] == 255

    def put(self, x: int, y: int, color: Color) -> None:
        """Plot a single opaque or transparent pixel safely within canvas bounds."""
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            self.px[y][x] = TRANSPARENT
            return
        if color[3] != 255:
            raise ValueError(f"Alpha violation at ({x}, {y}): {color}")
        rgb = (color[0], color[1], color[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"Palette violation at ({x}, {y}): {rgb}")
        self.px[y][x] = color

    def put_rc(self, x: int, y: int, ramp: str, idx: int) -> None:
        """Shorthand to plot `pal.c(ramp, idx)` at `(x, y)`."""
        self.put(x, y, self.pal.c(ramp, idx))

    def put_under(self, x: int, y: int, color: Color) -> None:
        """Plot pixel only if `(x, y)` is currently transparent."""
        if self.in_bounds(x, y) and self.px[y][x][3] == 0:
            self.put(x, y, color)

    def clear_pixel(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.px[y][x] = TRANSPARENT

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.clear_pixel(x, y)

    def hline(self, x0: int, x1: int, y: int, color: Color) -> None:
        """Draw inclusive horizontal span `x0..x1` at row `y`."""
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def hline_under(self, x0: int, x1: int, y: int, color: Color) -> None:
        """Draw inclusive horizontal span `x0..x1` only on transparent pixels."""
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put_under(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: Color) -> None:
        """Draw inclusive vertical span `y0..y1` at column `x`."""
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Fill inclusive axis-aligned rectangle `(x0, y0)..(x1, y1)`."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Draw 1px inclusive border around `(x0, y0)..(x1, y1)`."""
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Crisp integer Bresenham line with zero anti-aliasing."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def to_image(self) -> Image.Image:
        """Convert pixel grid into a crisp RGBA Pillow Image."""
        im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat: list[Color] = [px for row in self.px for px in row]
        im.putdata(flat)
        return im


# =============================================================================
# Shared Wasteland 3/4 Craft Primitives (Shadows, Sandbags, Tires, Signs, Coils)
# =============================================================================


def draw_grounded_shadow_spans(
    cv: PixelCanvas,
    spans: Sequence[tuple[int, int, int]],
    outer_col: Color,
    core_col: Color,
) -> None:
    """Render 2-step grounded contact shadow spans `(y, x0, x1)` under structures/vehicles."""
    for idx, (y, x0, x1) in enumerate(spans):
        cv.hline_under(x0, x1, y, outer_col)
        if x1 - x0 >= 4 and 0 < idx < len(spans) - 1:
            cv.hline_under(x0 + 2, x1 - 2, y, core_col)


def draw_burlap_sandbag(
    cv: PixelCanvas,
    pal: FablePalette,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    tone_bias: int = 0,
    tie_right: bool = True,
) -> None:
    """Sculpt a plump 3D 3/4 burlap sandbag (`x0..x0+w-1, y0..y0+h-1`) with tied mouth seam."""
    if w < 4 or h < 3:
        return
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    c_outline = pal.c("soil", 0)
    c_deep = pal.c("straw", max(0, 1 + tone_bias))
    c_mid = pal.c("cream", min(5, max(1, 2 + tone_bias)))
    c_lit = pal.c("cream", min(6, max(2, 3 + tone_bias)))
    c_hi = pal.c("cream", min(6, max(3, 4 + tone_bias)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Rounded pillow corners on wider bags
            if w >= 6 and h >= 4 and (x in (x0, x1)) and (y in (y0, y1)):
                continue
            if y == y0:
                cv.put(x, y, c_outline if x in (x0, x1) else c_hi)
            elif y == y1:
                cv.put(x, y, c_outline)
            elif x == x0 or x == x1:
                cv.put(x, y, c_outline)
            elif y == y0 + 1:
                cv.put(x, y, c_hi if x < x0 + (w * 2) // 3 else c_lit)
            elif y == y1 - 1 and h >= 4:
                cv.put(x, y, c_deep)
            else:
                cv.put(x, y, c_lit if (x + y) % 3 == 0 else c_mid)

    # Cinched burlap tie knot & ear fold on one end
    tx = x1 - 1 if tie_right else x0 + 1
    ty = (y0 + y1) // 2
    cv.put(tx, ty, pal.c("soil", 1))
    if w >= 7:
        stitch_x = x0 + w // 2
        cv.put(stitch_x, y0 + 1, c_mid)


def draw_razor_wire_coil_run(
    cv: PixelCanvas,
    pal: FablePalette,
    x0: int,
    x1: int,
    y_top: int,
    *,
    loop_w: int = 6,
    loop_h: int = 6,
) -> None:
    """Draw overlapping 3D concertina razor barbed-wire loops across `x0..x1`."""
    st0 = pal.c("steel", 0)
    st2 = pal.c("steel", 2)
    st4 = pal.c("steel", 4)
    st6 = pal.c("steel", 6)
    cw5 = pal.c("coolwhite", 5)
    rs2 = pal.c("terracotta", 2)

    # Tension core wire running horizontally through center of loops
    y_mid = y_top + loop_h // 2
    for x in range(x0, x1 + 1):
        if x % 2 == 0:
            cv.put(x, y_mid, st2)

    step = max(4, loop_w - 1)
    for lx in range(x0, x1 - loop_w + 2, step):
        rx = lx + loop_w - 1
        by = y_top + loop_h - 1
        # Back shaded half-arc of coil
        cv.hline(lx + 1, rx - 1, y_top, st2)
        cv.vline(rx, y_top + 1, by - 1, st0)
        cv.hline(lx + 1, rx - 1, by, rs2 if (lx // step) % 3 == 1 else st0)
        # Front sunlit half-arc of coil
        cv.vline(lx, y_top + 1, by - 1, st4)
        cv.put(lx + 1, y_top, st6)
        cv.put(lx, y_top + 1, st6)
        # Crisp metallic razor barbs glinting at top-left & bottom-right
        cv.put(lx + 2, y_top, cw5)
        if by - 1 > y_top + 1:
            cv.put(rx - 1, by - 1, st4)


def draw_offroad_wheel_3q(
    cv: PixelCanvas,
    pal: FablePalette,
    cx: int,
    cy: int,
    *,
    style: str = "armored",
) -> None:
    """Render a crisp 9px-diameter (`cx-4..cx+4, cy-4..cy+4`) 3/4 off-road tire & wheel arch.

    Matches `mc-prop-kr-porter-blue-r.png` exact 9px wheel proportion (`y=20..28` at `cy=24`)
    with notched mud-terrain rubber lugs and bolted heavy steel rim.
    """
    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    kr2 = pal.c("kuro", 2)
    kr3 = pal.c("kuro", 3)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)
    rs2 = pal.c("terracotta", 2)
    rs3 = pal.c("terracotta", 3)

    # Dark recessed wheel-arch shadow crescent (`r=5` upper arch)
    for ax in range(cx - 4, cx + 5):
        cv.put(ax, cy - 5, kr0)
    for ay in range(cy - 4, cy + 2):
        cv.put(cx - 5, ay, kr0)
        cv.put(cx + 5, ay, kr0)

    # 9x9 circular off-road tire silhouette (`dx, dy in -4..4`)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            dist2 = dx * dx + dy * dy
            if dist2 > 20:
                continue
            px, py = cx + dx, cy + dy
            if dist2 >= 13:
                # Outer tire tread ring w/ alternating lug highlights on top-left
                if dy <= -2 and (dx + dy) % 2 == 0:
                    cv.put(px, py, kr3)
                elif dx <= -2 and dy <= 1:
                    cv.put(px, py, kr2)
                elif dy >= 3:
                    cv.put(px, py, kr0)
                else:
                    cv.put(px, py, kr1)
            elif dist2 >= 5:
                # Heavy steel wheel dish
                if style == "rusted":
                    cv.put(px, py, rs3 if (dx + dy < 0) else st1)
                else:
                    cv.put(px, py, st4 if (dx <= 0 and dy <= 0) else st2)
            else:
                # Center hub & lug ring
                if dx == 0 and dy == 0:
                    cv.put(px, py, kr0 if style != "rusted" else rs2)
                elif abs(dx) + abs(dy) == 1:
                    cv.put(px, py, st5 if style == "armored" else st3)
                else:
                    cv.put(px, py, st1)


def draw_hazard_chevron_bar(
    cv: PixelCanvas,
    pal: FablePalette,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    period: int = 6,
) -> None:
    """Fill inclusive bar `(x0, y0)..(x1, y1)` with weathered yellow/kuro 45-degree hazard stripes."""
    yl3 = pal.c("yellow", 3)
    yl4 = pal.c("yellow", 4)
    yl5 = pal.c("yellow", 5)
    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    half = max(2, period // 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            phase = (x + y) % period
            if phase < half:
                if y == y0:
                    cv.put(x, y, yl5)
                elif y == y1:
                    cv.put(x, y, yl3)
                else:
                    cv.put(x, y, yl4)
            else:
                cv.put(x, y, kr1 if y == y0 else kr0)


# =============================================================================
# 1. wl-w12-wind-solar-station.png (5x6 = 80x96px — 고철 풍력·태양광 발전 스테이션)
# =============================================================================


def build_wl_w12_wind_solar_station(pal: FablePalette) -> PixelCanvas:
    """Build `wl-w12-wind-solar-station.png` (`80x96` px = `5x6` tiles).

    Improvised survivor off-grid hybrid power plant:
      - 3/4 weathered concrete & riveted rusted steel skid pad (`x=5..75, y=68..92`)
      - 4-leg 3/4 tapered steel lattice wind mast (`x=11..32, y=27..77`) w/ rust gussets & orange HV conduit
      - Salvaged drum generator nacelle (`x=17..35, y=19..28`) + chevron sheet-metal tail vane (`x=35..58, y=17..26`)
      - 3-blade salvaged sheet-metal wind turbine rotor (`cx=20, cy=24`) w/ crimson-red warning tips
      - Angled 3/4 dark-blue monocrystalline solar array rack (`x=37..74, y=42..75`) w/ aluminum frame & sky glints
      - 3/4 MPPT inverter cabinet (`x=33..48, y=64..88`) w/ glowing green charge LEDs + 3-cell battery bank (`x=50..72, y=71..88`)
    """
    cv = PixelCanvas(80, 96, pal)

    # Material palette shortcuts
    cn0 = pal.c("concrete", 0)
    cn1 = pal.c("concrete", 1)
    cn2 = pal.c("concrete", 2)
    cn3 = pal.c("concrete", 3)
    cn4 = pal.c("concrete", 4)
    cn5 = pal.c("concrete", 5)
    pv1 = pal.c("pavement", 1)
    pv2 = pal.c("pavement", 2)
    pv3 = pal.c("pavement", 3)

    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)
    st6 = pal.c("steel", 6)

    rs0 = pal.c("terracotta", 0)
    rs1 = pal.c("terracotta", 1)
    rs2 = pal.c("terracotta", 2)
    rs3 = pal.c("terracotta", 3)
    rs4 = pal.c("terracotta", 4)
    rs5 = pal.c("terracotta", 5)

    cw1 = pal.c("coolwhite", 1)
    cw2 = pal.c("coolwhite", 2)
    cw3 = pal.c("coolwhite", 3)
    cw4 = pal.c("coolwhite", 4)
    cw5 = pal.c("coolwhite", 5)
    wh5 = pal.c("white", 5)
    wh6 = pal.c("white", 6)

    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    kr2 = pal.c("kuro", 2)
    kr3 = pal.c("kuro", 3)

    # -------------------------------------------------------------------------
    # 1. Grounded 2-Step Contact Shadow & 3/4 Concrete + I-Beam Skid Platform
    # -------------------------------------------------------------------------
    shadow_spans = [
        (90, 7, 76),
        (91, 6, 77),
        (92, 6, 77),
        (93, 8, 76),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # 1a. 3/4 Foundation Top Deck Plane (`y=68..79`, 12px deep visible top surface!)
    for y in range(68, 80):
        # Subtle 3/4 foreshortened side taper on concrete deck (`x=7..73` at back -> `x=5..75` at front)
        inset = (79 - y) // 5
        lx = 5 + inset
        rx = 75 - inset
        for x in range(lx, rx + 1):
            if y == 68 or x == lx or x == rx:
                cv.put(x, y, cn0)
            elif y == 69:
                cv.put(x, y, cn5 if x < 42 else cn4)
            elif y == 79:
                # Crisp sunlit front slab arris separating top plane from vertical plinth face
                cv.put(x, y, cn5 if (x % 18 != 0) else cn3)
            else:
                # Subtle weathered concrete slab grain + expansion seams at x=29, x=52
                if x in (29, 52):
                    cv.put(x, y, pv2)
                elif y == 74 and 8 <= x <= 72:
                    cv.put(x, y, cn3)
                elif (x * 5 + y * 3) % 13 == 0:
                    cv.put(x, y, pv3)
                elif (x * 7 + y * 11) % 17 == 0:
                    cv.put(x, y, cn3)
                else:
                    cv.put(x, y, cn4)

    # Rust & oil stains pooled under wind mast & battery bank on top deck
    for rx_p, ry_p, rcol in (
        (14, 76, rs2), (15, 76, rs3), (16, 77, pv2), (27, 75, rs2), (28, 76, rs3),
        (21, 73, pv2), (22, 73, pv1), (56, 77, pv2), (64, 77, rs2),
    ):
        cv.put(rx_p, ry_p, rcol)

    # Bolted steel base-plate pad under lattice mast (`x=9..33, y=71..78`)
    cv.stroke_rect(9, 71, 33, 78, st1)
    cv.fill_rect(10, 72, 32, 77, st2)
    cv.hline(10, 32, 72, st4)
    for bx, by in ((11, 73), (31, 73), (11, 76), (31, 76), (21, 73), (21, 76)):
        cv.put(bx, by, st5)
        cv.put(bx, by + 1, st0)

    # 1b. Vertical Concrete Plinth & Rusted Steel Skid Face (`x=5..75, y=80..90`)
    for y in range(80, 91):
        for x in range(5, 76):
            if x in (5, 75) or y == 90:
                cv.put(x, y, cn0)
            elif y == 80:
                cv.put(x, y, cn3)
            elif y in (87, 88, 89):
                # Heavy rusted I-beam skid channel along bottom perimeter
                if y == 87:
                    cv.put(x, y, st3 if (x % 9 != 0) else rs3)
                elif y == 88:
                    cv.put(x, y, st1 if (x % 7 != 0) else rs2)
                else:
                    cv.put(x, y, rs1 if (x % 5 == 0) else st0)
            else:
                # Vertical concrete wall w/ expansion joints, anchor bolts & rust streaks
                if x in (29, 52):
                    cv.put(x, y, cn1)
                elif x in (12, 31, 68) and y in (82, 83, 84):
                    cv.put(x, y, rs2 if y > 82 else rs3)
                elif x > 62:
                    cv.put(x, y, pv1 if y > 84 else cn2)
                else:
                    cv.put(x, y, cn2 if (x + y) % 5 != 0 else pv2)

    # Skid lifting lugs & hazard corner markers on front plinth (`x=7..13` and `x=67..73`)
    draw_hazard_chevron_bar(cv, pal, 7, 87, 14, 89, period=4)
    draw_hazard_chevron_bar(cv, pal, 66, 87, 73, 89, period=4)
    for lx in (19, 41, 61):
        cv.fill_rect(lx, 83, lx + 2, 85, st0)
        cv.put(lx + 1, 84, st4)

    # -------------------------------------------------------------------------
    # 2. Angled 3/4 Dark-Blue Solar Panel Array Rack (`x=36..74, y=42..76`)
    # -------------------------------------------------------------------------
    # Cast shadow of solar array on concrete deck (`x=39..72, y=69..75`)
    for sy in range(70, 76):
        cv.hline(39, 72, sy, pv1 if sy < 74 else cn2)

    # Rear & front galvanized steel A-frame support struts (`x=41, 56, 70`, `y=63..74`)
    for sx in (41, 56, 70):
        # Rear vertical leg
        cv.vline(sx + 2, 62, 72, st1)
        cv.put(sx + 2, 72, st0)
        # Front angled leg + bolted footplate
        cv.vline(sx - 1, 64, 74, st0)
        cv.vline(sx, 64, 74, st4)
        cv.vline(sx + 1, 64, 74, st2)
        cv.fill_rect(sx - 2, 74, sx + 2, 75, st3)
        cv.hline(sx - 2, 75, sx + 2, st0)
        cv.hline(sx - 2, sx + 2, 75, st0)

    # Horizontal steel torque tube under solar array (`x=38..73, y=65..66`)
    cv.hline(38, 73, 65, st3)
    cv.hline(38, 73, 66, st1)

    # Tilted 3/4 Aluminum Solar Array Frame (`y=42..64`, foreshortened top-back -> wider front-bottom!)
    # Top row `y=42` spans `x=40..71`; front lip `y=63..64` spans `x=36..74`
    for y in range(42, 65):
        t = (y - 42) / 21.0
        lx = int(round(40 - 4 * t))
        rx = int(round(71 + 3 * t))
        if y == 42:
            cv.hline(lx, rx, y, st0)
        elif y == 43:
            cv.hline(lx, rx, y, cw5)
            cv.put(lx, y, st0)
            cv.put(rx, y, st1)
        elif y == 63:
            # Sunlit front aluminum bezel
            cv.hline(lx, rx, y, cw4)
            cv.put(lx, y, st0)
            cv.put(rx, y, st0)
        elif y == 64:
            # 3D bottom frame thickness lip showing tilted slab depth!
            cv.hline(lx, rx, y, st1)
            cv.hline(lx + 1, rx - 1, y, st2)
        else:
            # Outer aluminum side rails
            cv.put(lx, y, st0)
            cv.put(lx + 1, y, cw4)
            cv.put(rx - 1, y, cw2)
            cv.put(rx, y, st0)
            # Photovoltaic silicon interior (`lx+2 .. rx-2`)
            inner_w = (rx - 2) - (lx + 2)
            for x in range(lx + 2, rx - 1):
                rel_x = (x - (lx + 2)) / max(1, inner_w)
                # 4 module columns separated by silver busbars; horizontal split at y=53
                col_idx_f = rel_x * 4.0
                is_v_bus = abs(col_idx_f - round(col_idx_f)) < 0.055 and 0 < round(col_idx_f) < 4
                if y == 53 or is_v_bus:
                    cv.put(x, y, cw3 if y != 53 else cw4)
                    continue
                # Subtle micro-grid lines inside cells
                is_subgrid = ((y - 44) % 3 == 0)
                # Crisp 45-degree sky reflection bands across angled glass!
                diag = (x - lx) + (y - 44)
                if diag in (10, 11, 25):
                    cv.put_rc(x, y, "glass", 5 if diag == 10 else 4)
                elif diag == 12 or diag == 26:
                    cv.put_rc(x, y, "blue", 4)
                elif x >= rx - 8 and y <= 49 and (x + y) % 2 == 0:
                    # Weathered salvaged amber/rust corner repair patch on module 4!
                    cv.put(x, y, rs3 if y == 45 else pal.c("glass", 3))
                elif is_subgrid:
                    cv.put_rc(x, y, "blue", 2)
                else:
                    cv.put_rc(x, y, "navy", 1 if (x + y) % 4 == 0 else 2)

    # Corner steel mounting clamps on solar frame
    for cy_c in (46, 59):
        t = (cy_c - 42) / 21.0
        lx = int(round(40 - 4 * t))
        rx = int(round(71 + 3 * t))
        cv.fill_rect(lx - 1, cy_c, lx, cy_c + 1, rs3)
        cv.fill_rect(rx, cy_c, rx + 1, cy_c + 1, rs2)

    # -------------------------------------------------------------------------
    # 3. 4-Leg 3/4 Tapered Lattice Steel Wind Mast (`x=11..32, y=27..76`)
    # -------------------------------------------------------------------------
    # Back lattice legs (darker steel[1..2] recessed in 3/4 depth)
    for y in range(28, 73):
        t = (y - 28) / 44.0
        blx = int(round(20 - 6 * t))
        brx = int(round(24 + 6 * t))
        cv.put(blx, y, st1)
        cv.put(brx, y, st1)
        if (y - 28) % 9 < 5:
            bx = int(round(blx + (brx - blx) * (((y - 28) % 9) / 8.0)))
            cv.put(bx, y, st1)

    # Horizontal gusset collars & X-braces between front legs (`y=28..75`)
    collar_ys = (29, 38, 47, 56, 65, 73)
    for bi in range(len(collar_ys) - 1):
        y0_b = collar_ys[bi]
        y1_b = collar_ys[bi + 1]
        t0 = (y0_b - 28) / 47.0
        t1 = (y1_b - 28) / 47.0
        lx0, rx0 = int(round(18 - 7 * t0)), int(round(24 + 8 * t0))
        lx1, rx1 = int(round(18 - 7 * t1)), int(round(24 + 8 * t1))
        # Crisp X-cross angle-iron diagonals
        cv.line(lx0 + 1, y0_b + 1, rx1 - 1, y1_b - 1, st2)
        cv.line(rx0 - 1, y0_b + 1, lx1 + 1, y1_b - 1, st3)
        # Center X-bolt gusset
        mx = (lx0 + rx0 + lx1 + rx1) // 4
        my = (y0_b + y1_b) // 2
        cv.put(mx, my, rs3 if bi % 2 == 0 else st4)

    # Front left & right heavy angle-iron mast legs (`y=28..75`)
    for y in range(28, 76):
        t = (y - 28) / 47.0
        lx = int(round(18 - 7 * t))
        rx = int(round(24 + 8 * t))
        # Left front leg: contour st0, sunlit face st4/rs3
        cv.put(lx - 1, y, st0)
        cv.put(lx, y, rs4 if (y % 11 in (3, 4)) else st4)
        cv.put(lx + 1, y, st2)
        # Right front leg: inner edge st3, shaded face st2/rs2, outer contour st0
        cv.put(rx - 1, y, st3)
        cv.put(rx, y, rs2 if (y % 9 in (2, 3)) else st2)
        cv.put(rx + 1, y, st0)
        # Service climbing rungs protruding on left leg every 5px
        if y % 5 == 0 and y >= 33:
            cv.hline(lx - 2, lx - 1, y, st3)
            cv.put(lx - 2, y + 1, st0)

    # Bolted horizontal collar plates at `collar_ys`
    for cy_col in collar_ys:
        t = (cy_col - 28) / 47.0
        lx = int(round(18 - 7 * t))
        rx = int(round(24 + 8 * t))
        cv.hline(lx - 1, rx + 1, cy_col, st0)
        cv.hline(lx, rx, cy_col, st4 if cy_col != 47 else rs4)
        if cy_col < 73:
            cv.hline(lx, rx, cy_col + 1, st1)

    # Heavy orange/copper insulated HV cable snaking down mast into MPPT cabinet!
    cable_pts = [
        (22, 28), (22, 34), (23, 40), (21, 46), (22, 52),
        (24, 58), (26, 64), (29, 68), (33, 70),
    ]
    for i in range(len(cable_pts) - 1):
        x0_c, y0_c = cable_pts[i]
        x1_c, y1_c = cable_pts[i + 1]
        cv.line(x0_c, y0_c, x1_c, y1_c, pal.c("orange", 4))
        cv.put(x0_c + 1, y0_c, pal.c("orange", 2))

    # -------------------------------------------------------------------------
    # 4. 3/4 MPPT Charge Controller Cabinet & 3-Battery Bank (`x=33..72, y=64..88`)
    # -------------------------------------------------------------------------
    # 4a. 3/4 Steel Inverter / MPPT Charge Controller Cabinet (`x=33..48, y=64..88`)
    # 3/4 Cabinet Top Lid (`y=64..68`, 5px visible top plane!)
    cv.hline(34, 47, 64, st0)
    cv.fill_rect(34, 65, 47, 67, st4)
    cv.hline(34, 47, 65, st5)
    cv.hline(33, 48, 68, st6)
    cv.vline(33, 65, 68, st0)
    cv.vline(48, 65, 68, st0)
    # Rain hood lip & rust patch on cabinet roof
    cv.hline(39, 43, 66, rs3)

    # Cabinet Front Door & Side Bevel (`x=33..48, y=69..88`)
    cv.fill_rect(33, 69, 48, 88, st2)
    cv.stroke_rect(33, 69, 48, 88, st0)
    # Recessed door panel (`x=35..45, y=70..86`) + 3/4 right side cheek (`x=46..47`)
    cv.fill_rect(35, 70, 45, 86, st3)
    cv.vline(35, 70, 86, st4)
    cv.vline(46, 69, 87, st1)
    cv.vline(47, 69, 87, st1)

    # Dark OLED Display Bezel w/ Glowing Green LED Charge Bars (`x=36..44, y=71..76`)
    cv.fill_rect(36, 71, 44, 76, kr0)
    cv.stroke_rect(36, 71, 44, 76, st1)
    # 3 crisp glowing green charge status LEDs + amber solar input LED!
    cv.hline(37, 38, 73, pal.c("green", 5))
    cv.hline(37, 38, 74, pal.c("green", 3))
    cv.put_rc(40, 73, "green", 5)
    cv.put_rc(40, 74, "green", 4)
    cv.put_rc(42, 73, "green", 4)
    cv.put_rc(43, 73, "yellow", 5)  # MPPT tracking active LED

    # Analog Voltmeter Dial (`x=36..39, y=78..80`) + Red Rotary Disconnect Switch (`x=41..44, y=78..80`)
    cv.fill_rect(36, 78, 39, 80, wh5)
    cv.put_rc(38, 79, "red", 3)
    cv.fill_rect(41, 78, 44, 80, pal.c("yellow", 4))
    cv.fill_rect(42, 78, 43, 79, pal.c("red", 4))

    # High-voltage hazard chevron plate on lower cabinet door (`x=36..44, y=82..85`)
    draw_hazard_chevron_bar(cv, pal, 36, 82, 44, 85, period=4)

    # 4b. 3/4 Deep-Cycle Lead-Acid Battery Bank Rack (`x=50..72, y=71..88`)
    # Steel battery tray frame
    cv.fill_rect(50, 84, 72, 88, st1)
    cv.stroke_rect(50, 84, 72, 88, st0)
    cv.hline(51, 71, 85, rs3)

    # 3 Side-by-Side 3/4 Heavy Salvaged Batteries (`x=51..57`, `x=58..64`, `x=65..71`)
    for bi, bx0 in enumerate((51, 58, 65)):
        bx1 = bx0 + 6
        # 3/4 Battery Yellow/Dark Top Lid (`y=73..76`)
        cv.stroke_rect(bx0, 73, bx1, 76, kr0)
        cv.fill_rect(bx0 + 1, 74, bx1 - 1, 75, pal.c("yellow", 4 if bi != 1 else 3))
        cv.hline(bx0 + 1, bx1 - 1, 74, pal.c("yellow", 5))
        # Red (+) and Blue (-) terminal posts protruding at y=72..73
        cv.put_rc(bx0 + 1, 72, "red", 4)
        cv.put_rc(bx0 + 1, 73, "red", 3)
        cv.put_rc(bx1 - 1, 72, "blue", 4)
        cv.put_rc(bx1 - 1, 73, "blue", 3)
        # Battery front ribbed dark-ebonite casing (`y=77..84`)
        cv.fill_rect(bx0, 77, bx1, 84, kr2)
        cv.vline(bx0, 77, 84, kr0)
        cv.vline(bx1, 77, 84, kr0)
        cv.vline(bx0 + 1, 77, 83, kr3)
        # White/green charge sight-glass label on front
        cv.hline(bx0 + 2, bx1 - 2, 79, wh5)
        cv.put_rc(bx0 + 2, 80, "green", 4 if bi < 2 else 3)
        cv.hline(bx0 + 2, bx1 - 2, 82, kr1)

    # Copper parallel busbars & cables linking MPPT cabinet (`x=48`) + Solar array (`x=56, y=65`) -> Battery bank!
    cv.hline(48, 70, 70, pal.c("orange", 4))
    cv.hline(48, 70, 71, pal.c("orange", 2))
    # Vertical jumper drops to battery (+) terminals + dark negative bus
    for tx_p in (52, 59, 66):
        cv.vline(tx_p, 70, 72, pal.c("orange", 5))
    cv.hline(55, 70, 72, st3)
    # Solar array output cable dropping from junction box at `(55, 65)` into MPPT cabinet `(46, 67)`
    cv.line(55, 65, 51, 68, pal.c("orange", 4))
    cv.line(51, 68, 48, 68, pal.c("orange", 4))

    # -------------------------------------------------------------------------
    # 5. Salvaged Generator Nacelle, Anemometer & Hazard Tail Vane (`x=17..58, y=15..28`)
    # -------------------------------------------------------------------------
    # Anemometer wind-cup mast atop nacelle (`x=30..34, y=14..19`)
    cv.vline(32, 15, 19, st2)
    cv.hline(30, 34, 15, st4)
    cv.put(29, 15, kr0)
    cv.put(35, 15, kr0)
    cv.put(32, 14, st5)

    # Tubular steel tail boom (`x=35..46, y=22..24`)
    cv.hline(35, 46, 22, st4)
    cv.hline(35, 46, 23, st1)
    cv.hline(35, 45, 24, st0)
    # Guy strut bracing tail fin
    cv.line(34, 20, 46, 19, st2)

    # Salvaged Road-Sign Hazard Tail Vane Fin (`x=45..58, y=17..26`)
    cv.stroke_rect(45, 17, 58, 26, kr0)
    draw_hazard_chevron_bar(cv, pal, 46, 18, 57, 25, period=5)
    # Riveted terracotta rust patch along top-right corner of tail fin
    cv.hline(52, 57, 17, rs1)
    cv.hline(53, 57, 18, rs4)
    cv.put(47, 19, st5)
    cv.put(56, 24, st5)

    # 3/4 Cylindrical Rusted Drum Generator Nacelle (`x=17..35, y=19..28`)
    # 3/4 Top curved surface (`y=19..23`)
    cv.hline(18, 34, 19, rs0)
    cv.fill_rect(18, 20, 34, 22, rs4)
    cv.hline(19, 33, 20, pal.c("rooftile", 5))
    cv.hline(19, 33, 21, rs5)
    # Front curved side housing (`y=23..28`)
    cv.fill_rect(18, 23, 34, 27, rs2)
    cv.hline(18, 34, 23, pal.c("rooftile", 4))
    cv.hline(18, 34, 28, rs0)
    cv.vline(17, 20, 27, rs0)
    cv.vline(35, 20, 27, rs0)
    # Two galvanized steel clamping straps + cooling louver slots on nacelle
    for sx_n in (25, 31):
        cv.vline(sx_n, 19, 28, st4)
        cv.vline(sx_n + 1, 19, 28, st1)
    for lx_n in (27, 29):
        cv.vline(lx_n, 24, 26, kr0)

    # -------------------------------------------------------------------------
    # 6. 3-Blade Salvaged Sheet-Metal Wind Turbine Rotor (`cx=20, cy=24`)
    # -------------------------------------------------------------------------
    # Blade A: Upper-Vertical Salvaged Galvanized Blade (`x=16..21, y=2..21`) w/ Crimson-Red Tip (`y=2..8`)
    for y in range(2, 21):
        # Tapered width: 3px at tip (`y=2..4`), 5px through mid-chord (`y=5..17`), 3px root neck (`y=18..20`)
        if y <= 3:
            bx0, bx1 = 17, 19
        elif y <= 17:
            bx0, bx1 = 16, 20
        else:
            bx0, bx1 = 18, 20
        for x in range(bx0, bx1 + 1):
            is_tip = y <= 7
            is_stripe = y == 8
            if x == bx0 or (y == 2):
                cv.put(x, y, pal.c("red", 0) if is_tip else st0)
            elif x == bx1:
                cv.put(x, y, pal.c("red", 1) if is_tip else st1)
            elif is_tip:
                cv.put_rc(x, y, "red", 5 if x == bx0 + 1 else 3)
            elif is_stripe:
                cv.put(x, y, wh6 if x == bx0 + 1 else cw3)
            else:
                # Riveted galvanized + rust patch sheet metal
                if 12 <= y <= 14 and x == bx0 + 2:
                    cv.put(x, y, rs3)
                elif x == bx0 + 1:
                    cv.put(x, y, cw5 if y % 3 != 0 else st5)
                else:
                    cv.put(x, y, st3)

    # Blade B: Upper-Right Salvaged Blue-Fender Sheet Blade (`(23, 22) -> (42, 10)`) w/ Red/Yellow Tip!
    for step_i in range(1, 21):
        cx_b = 21 + step_i
        cy_b = int(round(23 - step_i * 0.62))
        is_tip = step_i >= 15
        is_stripe = step_i == 14
        # 4px perpendicular thickness (`cy_b - 2 .. cy_b + 1`)
        y_lo = cy_b - 1 if step_i >= 18 else cy_b - 2
        y_hi = cy_b + 1
        for py in range(y_lo, y_hi + 1):
            if py == y_lo:
                cv.put(cx_b, py, pal.c("red", 0) if is_tip else st0)
            elif py == y_hi:
                cv.put(cx_b, py, pal.c("red", 1) if is_tip else pal.c("tile", 1))
            elif is_tip:
                cv.put_rc(cx_b, py, "red", 5 if py == y_lo + 1 else 3)
            elif is_stripe:
                cv.put_rc(cx_b, py, "yellow", 5 if py == y_lo + 1 else 3)
            else:
                # Salvaged blue car-fender steel (`tile[3..6]`) w/ rivet dots
                if step_i in (6, 10) and py == y_lo + 1:
                    cv.put(cx_b, py, st6)
                else:
                    cv.put_rc(cx_b, py, "tile", 5 if py == y_lo + 1 else 3)
    cv.put_rc(42, 10, "red", 0)
    cv.put_rc(42, 11, "red", 4)

    # Blade C: Lower-Left Salvaged Corrugated Steel Blade (`(17, 26) -> (2, 37)`) w/ Crimson-Red Tip!
    for step_i in range(1, 18):
        cx_b = 19 - step_i
        cy_b = int(round(25 + step_i * 0.68))
        is_tip = step_i >= 13
        is_stripe = step_i == 12
        y_lo = cy_b - 1
        y_hi = cy_b + (1 if step_i >= 15 else 2)
        for py in range(y_lo, y_hi + 1):
            if py == y_lo:
                cv.put(cx_b, py, pal.c("red", 0) if is_tip else st0)
            elif py == y_hi:
                cv.put(cx_b, py, pal.c("red", 1) if is_tip else st1)
            elif is_tip:
                cv.put_rc(cx_b, py, "red", 4 if py == y_lo + 1 else 3)
            elif is_stripe:
                cv.put(cx_b, py, wh5)
            else:
                if step_i in (5, 9) and py == y_lo + 1:
                    cv.put(cx_b, py, rs4)
                else:
                    cv.put(cx_b, py, cw4 if py == y_lo + 1 else st3)
    cv.put_rc(2, 36, "red", 0)
    cv.put_rc(2, 37, "red", 3)

    # Heavy Bolted 3/4 Rotor Spinner Hub (`x=17..23, y=21..27`)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 > 10:
                continue
            px, py = 20 + dx, 24 + dy
            if d2 >= 6:
                cv.put(px, py, st0 if (dx > 0 or dy > 1) else st2)
            elif dx <= 0 and dy <= 0:
                cv.put(px, py, cw5 if (dx == -1 and dy == -1) else st5)
            else:
                cv.put(px, py, st3)
    cv.put(20, 24, st1)

    return cv


# =============================================================================
# 2. wl-w12-scrap-gatehouse.png (6x4 = 96x64px — 가시철망·표지판 보강 고철 성문)
# =============================================================================


def build_wl_w12_scrap_gatehouse(pal: FablePalette) -> PixelCanvas:
    """Build `wl-w12-scrap-gatehouse.png` (`96x64` px = `6x4` tiles).

    Fortified settlement double scrap-gatehouse with PASSABLE center portal (`dx=2..3, ry=2..3`,
    i.e., `x=32..63, y=32..63`):
      - Left (`x=2..31`) & Right (`x=64..93`) corrugated-iron & I-beam guard bastions
      - Overhead 3/4 timber-plank & steel-girder catwalk bridge (`x=3..92, y=8..19`)
      - Rooftop stacked burlap sandbag parapets (`cream`/`straw`/`soil`) + concertina razor-wire coils (`y=1..8`)
      - Patched red octagonal `STOP` sign, yellow diamond warning plates, hazard chevron lintel & freeway sign armor
      - Swung-open 3/4 arched heavy iron double gates (`x=32..40` & `x=55..63, y=28..60`) framing an open passable central portal (`x=41..54, y=31..63` completely clear!)
    """
    cv = PixelCanvas(96, 64, pal)

    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)

    rs0 = pal.c("terracotta", 0)
    rs1 = pal.c("terracotta", 1)
    rs2 = pal.c("terracotta", 2)
    rs3 = pal.c("terracotta", 3)
    rs4 = pal.c("terracotta", 4)
    rs5 = pal.c("terracotta", 5)

    wd0 = pal.c("wood", 0)
    wd1 = pal.c("wood", 1)
    wd2 = pal.c("wood", 2)
    wd3 = pal.c("wood", 3)
    wd4 = pal.c("wood", 4)
    wd5 = pal.c("wood", 5)
    cd4 = pal.c("cedar", 4)
    cd5 = pal.c("cedar", 5)

    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    kr2 = pal.c("kuro", 2)
    wh5 = pal.c("white", 5)
    wh6 = pal.c("white", 6)

    # -------------------------------------------------------------------------
    # 1. Grounded Contact Shadows ONLY Under Left (`x=2..32`) & Right (`x=63..93`) Bastions
    #    (Leaving center portal roadway `x=40..55, y=32..63` 100% open & passable!)
    # -------------------------------------------------------------------------
    draw_grounded_shadow_spans(
        cv,
        [(60, 3, 39), (61, 2, 40), (62, 4, 38)],
        pal.c("asphalt", 1),
        pal.c("asphalt", 0),
    )
    draw_grounded_shadow_spans(
        cv,
        [(60, 56, 92), (61, 55, 93), (62, 57, 91)],
        pal.c("asphalt", 1),
        pal.c("asphalt", 0),
    )

    # -------------------------------------------------------------------------
    # 2. Overhead 3/4 Plank-and-Steel Catwalk Deck (`x=2..93, y=8..20`)
    # -------------------------------------------------------------------------
    # Rear steel guardrail beam along `y=8..9`
    cv.hline(3, 92, 8, st0)
    cv.hline(4, 91, 9, st3)

    # 3/4 Staggered Timber Plank Catwalk Deck (`y=10..17`, 8px visible top surface!)
    for y in range(10, 18):
        for x in range(3, 93):
            if x in (3, 92):
                cv.put(x, y, wd0)
            elif x in (31, 64):
                # Steel expansion splice plates where center bridge meets twin bastions
                cv.put(x, y, st3 if y < 14 else st1)
            elif y in (12, 15):
                # Horizontal plank gap lines
                cv.put(x, y, wd1)
            else:
                # Staggered vertical plank joints + weathered wood grain
                joint_off = 5 if y < 12 else (11 if y < 15 else 2)
                if (x + joint_off) % 13 == 0:
                    cv.put(x, y, wd1)
                elif (x + joint_off) % 13 == 1:
                    cv.put(x, y, cd5 if y < 14 else wd5)
                elif y == 10:
                    cv.put(x, y, cd4 if x % 3 != 0 else wd4)
                else:
                    cv.put(x, y, wd4 if (x * 3 + y) % 4 != 0 else wd3)

    # Steel grate inspection patch on center bridge deck (`x=42..53, y=11..16`)
    cv.stroke_rect(42, 11, 53, 16, st1)
    for gx in range(43, 53):
        for gy in range(12, 16):
            cv.put(gx, gy, kr1 if (gx + gy) % 2 == 0 else st3)

    # Front steel I-beam catwalk fascia (`y=18..20`)
    cv.hline(2, 93, 18, st5)
    cv.hline(2, 93, 19, st2)
    cv.hline(2, 93, 20, st0)
    for rx_r in range(6, 91, 8):
        cv.put(rx_r, 19, st4)

    # -------------------------------------------------------------------------
    # 3. Rooftop Stacked Burlap Sandbag Parapets & Concertina Razor-Wire Coils (`y=1..17`)
    # -------------------------------------------------------------------------
    # Left bastion roof sandbag firing parapet (2 staggered courses at `x=4..29, y=9..17`)
    for bx in (5, 13, 21):
        draw_burlap_sandbag(cv, pal, bx, 9, 8, 4, tone_bias=0, tie_right=True)
    for bx in (4, 11, 19, 25):
        draw_burlap_sandbag(cv, pal, bx, 13, 7 if bx < 25 else 5, 5, tone_bias=1, tie_right=False)

    # Right bastion roof sandbag firing parapet (`x=66..91, y=9..17`)
    for bx in (67, 75, 83):
        draw_burlap_sandbag(cv, pal, bx, 9, 8, 4, tone_bias=0, tie_right=False)
    for bx in (66, 73, 81, 87):
        draw_burlap_sandbag(cv, pal, bx, 13, 7 if bx < 87 else 5, 5, tone_bias=1, tie_right=True)

    # Center catwalk low steel toe-rail & sniper sandbag pair (`x=34..40` & `x=55..61`)
    draw_burlap_sandbag(cv, pal, 33, 13, 8, 5, tone_bias=0, tie_right=True)
    draw_burlap_sandbag(cv, pal, 55, 13, 8, 5, tone_bias=0, tie_right=False)

    # Angled steel Y-posts holding continuous overhead concertina razor-wire coils (`y=2..8`)
    for px_w in (7, 19, 31, 43, 52, 64, 76, 88):
        cv.vline(px_w, 4, 9, st1)
        cv.put(px_w - 1, 3, st3)
        cv.put(px_w + 1, 3, st2)
    draw_razor_wire_coil_run(cv, pal, 4, 91, 2, loop_w=6, loop_h=6)

    # -------------------------------------------------------------------------
    # 4. Left Fortified Corrugated-Iron & Sign-Armored Bastion (`x=2..31, y=21..60`)
    # -------------------------------------------------------------------------
    # Heavy vertical corner H-beam columns (`x=2..5` outer, `x=28..31` portal jamb)
    for bx0 in (2, 28):
        cv.fill_rect(bx0, 21, bx0 + 3, 60, st2)
        cv.vline(bx0, 21, 60, st0)
        cv.vline(bx0 + 1, 21, 59, st4)
        cv.vline(bx0 + 3, 21, 60, st0)
        for ry_b in range(24, 58, 6):
            cv.put(bx0 + 2, ry_b, rs3 if (ry_b // 6) % 2 == 0 else st5)

    # Corrugated Rusted Terracotta Iron Wall (`x=6..27, y=21..58`)
    cv.hline(6, 27, 21, rs0)
    cv.hline(6, 27, 22, rs1)
    for y in range(23, 59):
        for x in range(6, 28):
            rib = (x - 6) % 4
            if y == 39:
                # Horizontal welded angle-iron girt
                cv.put(x, y, st3)
            elif y == 40:
                cv.put(x, y, st0)
            elif rib == 0:
                cv.put(x, y, rs4 if y < 48 else rs3)
            elif rib == 1:
                cv.put(x, y, rs3 if (x + y) % 7 != 0 else st3)
            elif rib == 2:
                cv.put(x, y, rs1)
            else:
                cv.put(x, y, rs2)

    # Patched Octagonal Red `STOP` Road-Sign Armor Plate (`x=7..17, y=24..34`, 11x11 octagon!)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            adx, ady = abs(dx), abs(dy)
            if adx + ady > 7:
                continue
            px, py = 12 + dx, 29 + dy
            if adx == 5 or ady == 5 or adx + ady == 7:
                cv.put_rc(px, py, "red", 0)
            elif adx == 4 or ady == 4 or adx + ady == 6:
                cv.put(px, py, wh6)
            else:
                cv.put_rc(px, py, "red", 4 if dy <= 0 else 3)
    # Crisp micro-readable white `STOP` pixel bar at y=28..30
    for sx_s in (9, 11, 13, 15):
        cv.vline(sx_s, 28, 30, wh6)
    cv.put(13, 29, pal.c("red", 3))  # Hollow center of 'O'

    # Patched Rotated Yellow Diamond Road-Sign Armor Plate (`x=16..26, y=34..44`)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            manh = abs(dx) + abs(dy)
            if manh > 5:
                continue
            px, py = 21 + dx, 39 + dy
            if manh == 5:
                cv.put_rc(px, py, "yellow", 0)
            elif manh == 4:
                cv.put_rc(px, py, "yellow", 2)
            else:
                cv.put_rc(px, py, "yellow", 5 if (dx + dy <= 0) else 4)
    # Crisp dark exclamation/hazard mark inside yellow diamond
    cv.vline(21, 37, 39, kr0)
    cv.put(21, 41, kr0)

    # Left Bastion Base Barricade: Stacked Burlap Sandbags + Rubber Truck Tire (`x=3..29, y=49..60`)
    draw_burlap_sandbag(cv, pal, 13, 50, 8, 5, tone_bias=0, tie_right=True)
    draw_burlap_sandbag(cv, pal, 20, 50, 8, 5, tone_bias=1, tie_right=False)
    draw_burlap_sandbag(cv, pal, 11, 55, 9, 5, tone_bias=0, tie_right=False)
    draw_burlap_sandbag(cv, pal, 19, 55, 9, 5, tone_bias=0, tie_right=True)
    # Salvaged heavy rubber tire stack at outer-left corner (`x=4..12, y=50..60`)
    for ty_off in (50, 55):
        cv.stroke_rect(4, ty_off, 12, ty_off + 4, kr0)
        cv.fill_rect(5, ty_off + 1, 11, ty_off + 3, kr2)
        cv.hline(6, 10, ty_off + 1, st3)
        cv.hline(6, 10, ty_off + 3, kr1)

    # -------------------------------------------------------------------------
    # 5. Right Fortified Corrugated-Steel & Highway-Sign Bastion (`x=64..93, y=21..60`)
    # -------------------------------------------------------------------------
    # Heavy vertical H-beam columns (`x=64..67` portal jamb, `x=90..93` outer corner)
    for bx0 in (64, 90):
        cv.fill_rect(bx0, 21, bx0 + 3, 60, st2)
        cv.vline(bx0, 21, 60, st0)
        cv.vline(bx0 + 1, 21, 59, st4)
        cv.vline(bx0 + 3, 21, 60, st0)
        for ry_b in range(24, 58, 6):
            cv.put(bx0 + 2, ry_b, rs3 if (ry_b // 6) % 2 == 1 else st5)

    # Corrugated Slate-Steel & Rust Bastion Wall (`x=68..89, y=21..58`)
    cv.hline(68, 89, 21, st0)
    cv.hline(68, 89, 22, st1)
    for y in range(23, 59):
        for x in range(68, 90):
            rib = (x - 68) % 4
            if y == 40:
                cv.put(x, y, st3)
            elif y == 41:
                cv.put(x, y, st0)
            elif rib == 0:
                cv.put_rc(x, y, "slate", 5 if y < 44 else 4)
            elif rib == 1:
                cv.put(x, y, st3 if (x + y) % 8 != 0 else rs3)
            elif rib == 2:
                cv.put_rc(x, y, "slate", 1)
            else:
                cv.put_rc(x, y, "slate", 2 if (x + y) % 6 != 0 else 3)

    # Armored Horizontal Guard Vision Slit (`x=71..85, y=23..26`)
    cv.hline(70, 86, 23, st4)
    cv.fill_rect(71, 24, 85, 25, kr0)
    cv.put_rc(75, 24, "yellow", 4)  # Guard lantern glint inside embrasure
    cv.hline(71, 85, 26, st1)

    # Salvaged Green Highway Exit Sign Armor Plate (`x=69..88, y=28..38`)
    cv.stroke_rect(69, 28, 88, 38, pal.c("midori", 0))
    cv.stroke_rect(70, 29, 87, 37, wh5)
    cv.fill_rect(71, 30, 86, 36, pal.c("midori", 3))
    cv.hline(72, 81, 31, wh6)
    cv.hline(72, 78, 34, wh5)
    # White highway exit arrow on right side of sign (`x=83..85, y=32..35`)
    cv.line(82, 35, 85, 32, wh6)
    cv.hline(83, 85, 32, wh6)
    cv.vline(85, 32, 34, wh6)
    # Rust bolt dents on highway sign
    cv.put(71, 30, rs3)
    cv.put(86, 36, rs3)

    # Bolted Yellow/Black Hazard Chevron Armor Plate (`x=70..81, y=42..48`)
    cv.stroke_rect(70, 42, 81, 48, kr0)
    draw_hazard_chevron_bar(cv, pal, 71, 43, 80, 47, period=4)

    # Right Bastion Base Barricade: Stacked Burlap Sandbags + Salvage Blue Drum (`x=66..92, y=49..60`)
    draw_burlap_sandbag(cv, pal, 68, 50, 8, 5, tone_bias=0, tie_right=True)
    draw_burlap_sandbag(cv, pal, 75, 50, 8, 5, tone_bias=1, tie_right=False)
    draw_burlap_sandbag(cv, pal, 67, 55, 9, 5, tone_bias=0, tie_right=True)
    draw_burlap_sandbag(cv, pal, 75, 55, 9, 5, tone_bias=0, tie_right=False)
    # Rusted blue steel barricade drum at outer-right corner (`x=83..89, y=48..60`)
    cv.stroke_rect(83, 48, 89, 60, pal.c("blue", 0))
    cv.fill_rect(84, 49, 88, 59, pal.c("blue", 2))
    cv.vline(85, 49, 59, pal.c("blue", 4))
    cv.hline(83, 89, 52, st3)
    cv.hline(83, 89, 56, rs3)
    cv.hline(84, 88, 49, pal.c("blue", 5))

    # -------------------------------------------------------------------------
    # 6. Center Portal Arch Header (`y=21..33`) & Swung-Open Arched Iron Double Gates!
    #    CRITICAL: `x=41..54, y=32..63` (`dx=2..3, ry=2..3` core) is OPEN PASSABLE PORTAL!
    # -------------------------------------------------------------------------
    # Heavy Steel & Hazard-Chevron Portal Lintel (`x=32..63, y=21..27`)
    cv.fill_rect(32, 21, 63, 27, st1)
    draw_hazard_chevron_bar(cv, pal, 33, 22, 62, 25, period=6)
    cv.hline(32, 63, 26, st3)
    cv.hline(32, 63, 27, st0)

    # Caged Warm Amber Gatehouse Lantern hanging at arch keystone (`x=46..49, y=27..31`)
    cv.fill_rect(46, 27, 49, 28, st2)
    cv.stroke_rect(46, 28, 49, 31, kr0)
    cv.fill_rect(47, 29, 48, 30, pal.c("yellow", 5))
    cv.put_rc(47, 28, "orange", 4)

    # Riveted Curved Steel Arch Spandrels (`x=32..41` & `x=54..63`, `y=28..35`)
    arch_rows = {
        28: 9,
        29: 7,
        30: 6,
        31: 4,
        32: 3,
        33: 2,
    }
    for ay, span_w in arch_rows.items():
        # Left spandrel (`32 .. 32 + span_w`)
        cv.hline(32, 32 + span_w, ay, rs2 if ay % 2 == 0 else st2)
        cv.put(32 + span_w, ay, st0)
        if span_w >= 4:
            cv.put(32 + span_w - 1, ay, st4)
        # Right spandrel (`63 - span_w .. 63`)
        cv.hline(63 - span_w, 63, ay, rs2 if ay % 2 == 0 else st2)
        cv.put(63 - span_w, ay, st0)
        if span_w >= 4:
            cv.put(63 - span_w + 1, ay, st4)

    # Swung-Open Heavy Iron Double Gate Leaves (`x=32..40` left leaf, `x=55..63` right leaf, `y=31..60`)
    # Foreshortened in 3/4 perspective so both gates visibly swing open inward!
    # Left Gate Leaf (`x=32..40`):
    cv.vline(32, 31, 60, rs0)  # Hinge post against left jamb
    cv.vline(40, 33, 58, st0)  # Swung-open inner leading stile (foreshortened 2px higher at bottom!)
    cv.line(32, 32, 40, 34, st4)  # Top arched iron rail
    cv.line(32, 45, 40, 46, rs3)  # Middle lock rail
    cv.line(32, 59, 40, 57, rs2)  # Bottom kick rail
    # Vertical iron spear-bars & rusted diagonal brace on open left gate leaf
    for gx in (34, 36, 38):
        cv.vline(gx, 32, 58, st3 if gx != 36 else rs4)
        cv.put(gx, 31, st5)  # Spear finial tip
    cv.line(33, 34, 39, 56, rs3)
    # Dangling iron chain loop on left open gate (`x=39..40, y=46..50`)
    cv.vline(39, 46, 49, st5)
    cv.put(40, 48, st3)

    # Right Gate Leaf (`x=55..63`):
    cv.vline(63, 31, 60, rs0)  # Hinge post against right jamb
    cv.vline(55, 33, 58, st0)  # Swung-open inner leading stile
    cv.line(63, 32, 55, 34, st4)  # Top arched iron rail
    cv.line(63, 45, 55, 46, rs3)  # Middle lock rail
    cv.line(63, 59, 55, 57, rs2)  # Bottom kick rail
    for gx in (57, 59, 61):
        cv.vline(gx, 32, 58, st3 if gx != 59 else rs4)
        cv.put(gx, 31, st5)  # Spear finial tip
    cv.line(62, 34, 56, 56, rs3)
    # Dangling iron padlock & chain on right open gate (`x=55..56, y=46..50`)
    cv.vline(56, 46, 49, st5)
    cv.put_rc(55, 48, "yellow", 3)

    # Guarantee center portal walk-lane (`x=41..54, y=32..63`) is 100% transparent!
    cv.clear_rect(41, 32, 54, 63)

    return cv


# =============================================================================
# 3. wl-w12-armored-rig-truck.png (5x2 = 80x32px, `--urban-class truck-side`)
# =============================================================================


def build_wl_w12_armored_rig_truck(pal: FablePalette) -> PixelCanvas:
    """Build `wl-w12-armored-rig-truck.png` (`80x32` px = `5x2` tiles, `--urban-class truck-side`).

    Anchored 1:1 to `mc-prop-kr-porter-blue-r.png` (`80x32`):
      - Clear ~30% 3/4 cargo container & cab roof top planes (`y=4..10` vs total `y=4..27`)
      - Welded tubular roof rack w/ 3/4 spare off-road tire (`orange` strap) & jerrycans
      - Twin vertical perforated steel exhaust stacks (`x=49..52, y=2..23`) behind cab
      - Riveted rusted steel/slate heavy cargo box (`x=4..48, y=11..24`) w/ hazard chevron stencil
      - Armored 3/4 cab (`x=53..71`) w/ louver/mesh windshield & door gun-slit
      - Welded steel V-plow battering ram (`x=70..78, y=15..27`) w/ hazard stripes & jagged teeth
      - Rugged 9px off-road dual rear tires (`cx=14`, `cx=25`, `cy=24`) + front wheel (`cx=61, cy=24`)
    """
    cv = PixelCanvas(80, 32, pal)

    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)
    st6 = pal.c("steel", 6)

    sl1 = pal.c("slate", 1)
    sl2 = pal.c("slate", 2)
    sl3 = pal.c("slate", 3)
    sl4 = pal.c("slate", 4)
    sl5 = pal.c("slate", 5)

    rs0 = pal.c("terracotta", 0)
    rs1 = pal.c("terracotta", 1)
    rs2 = pal.c("terracotta", 2)
    rs3 = pal.c("terracotta", 3)
    rs4 = pal.c("terracotta", 4)
    rs5 = pal.c("terracotta", 5)

    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    kr2 = pal.c("kuro", 2)
    kr3 = pal.c("kuro", 3)

    # 1. Grounded 2-Step Contact Shadow (`y=27..30, x=4..78` — exact Porter footprint!)
    shadow_spans = [
        (27, 5, 77),
        (28, 4, 78),
        (29, 5, 77),
        (30, 7, 76),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # Heavy undercarriage armored fuel tank & tool cage between axles (`x=31..53, y=24..26`)
    cv.fill_rect(31, 24, 52, 26, st1)
    cv.hline(32, 47, 24, st3)
    cv.hline(32, 47, 25, sl2)
    cv.vline(36, 24, 26, rs3)
    cv.vline(43, 24, 26, rs3)

    # 2. Heavy Armored Cargo Box (`x=4..48, y=4..24`)
    # 2a. Clear 3/4 Cargo Roof Top Plane (`x=5..48, y=4..10` -> 7px tall = ~30% top plane!)
    cv.hline(6, 47, 4, sl1)
    cv.fill_rect(5, 5, 48, 9, sl4)
    cv.hline(6, 47, 5, sl5)
    # Transverse corrugated container roof ribs + terracotta rust patches
    for rx_rib in range(9, 46, 5):
        cv.vline(rx_rib, 5, 9, sl3)
        cv.vline(rx_rib + 1, 5, 9, st5)
    cv.fill_rect(18, 6, 22, 8, rs3)
    cv.hline(19, 21, 6, rs4)
    # Crisp sunlit 3/4 roof front brow ridge at `y=10`!
    cv.hline(5, 48, 10, st5)
    cv.vline(4, 5, 10, st0)

    # Welded Tubular Roof Rack (`x=7..45, y=3..9`) w/ Jerrycans & 3/4 Spare Tire!
    cv.hline(8, 44, 3, st0)
    cv.hline(8, 44, 4, st4)
    # Red & olive fuel jerrycans strapped in left rack bay (`x=9..17, y=4..8`)
    cv.stroke_rect(9, 4, 13, 8, pal.c("red", 0))
    cv.fill_rect(10, 5, 12, 7, pal.c("red", 3))
    cv.put_rc(10, 5, "red", 4)
    cv.stroke_rect(14, 4, 18, 8, pal.c("moss", 0))
    cv.fill_rect(15, 5, 17, 7, pal.c("moss", 3))
    cv.put_rc(15, 5, "moss", 4)

    # 3/4 Foreshortened Spare Off-Road Tire lying flat on roof (`x=25..37, y=4..9`)
    for ty in range(4, 10):
        for tx in range(25, 38):
            dx = (tx - 31) / 6.0
            dy = (ty - 6.5) / 2.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.45:
                    cv.put(tx, ty, kr2 if ty <= 6 else kr0)
                else:
                    cv.put(tx, ty, st4 if tx <= 31 else st1)
    # Bright orange ratchet tie-down straps across spare tire & cargo roof (`x=23, x=39`)
    cv.vline(31, 4, 9, pal.c("orange", 4))
    cv.vline(41, 4, 9, pal.c("orange", 4))

    # 2b. Riveted Rusted Cargo Container Side Wall (`x=4..48, y=11..24`)
    cv.fill_rect(5, 11, 48, 23, sl3)
    cv.hline(5, 48, 11, st4)
    cv.vline(4, 11, 24, st0)
    cv.vline(48, 5, 24, st0)

    # 3 Modular Welded Armor Plates on Container Side (`x=6..18`, `x=20..33`, `x=35..47`)
    # Plate 1 (`x=6..18, y=12..19`): Olive-drab salvaged military steel + gun port
    cv.stroke_rect(6, 12, 18, 19, pal.c("moss", 0))
    cv.fill_rect(7, 13, 17, 18, pal.c("moss", 2))
    cv.hline(7, 17, 13, pal.c("moss", 4))
    cv.fill_rect(10, 15, 14, 16, kr0)
    cv.hline(10, 14, 17, st4)

    # Plate 2 (`x=20..33, y=12..21`): Brushed slate steel w/ bold yellow/kuro hazard stencil!
    cv.stroke_rect(20, 12, 33, 21, st0)
    cv.fill_rect(21, 13, 32, 20, st2)
    cv.hline(21, 32, 13, st4)
    draw_hazard_chevron_bar(cv, pal, 22, 17, 31, 19, period=4)
    # Rivet corners
    for rx_p in (21, 32):
        cv.put(rx_p, 14, st5)
        cv.put(rx_p, 20, st5)

    # Plate 3 (`x=35..47, y=12..22`): Heavy terracotta-rusted iron armor patch + latch!
    cv.stroke_rect(35, 12, 47, 22, rs0)
    cv.fill_rect(36, 13, 46, 21, rs2)
    cv.hline(36, 46, 13, rs4)
    cv.hline(36, 42, 14, rs3)
    cv.fill_rect(39, 16, 43, 18, kr0)
    cv.hline(39, 43, 18, st4)
    for rx_p in (36, 46):
        cv.put(rx_p, 14, rs5)
        cv.put(rx_p, 20, rs5)

    # Rear Caged Taillight & Mudguard (`x=3..5, y=15..25`)
    cv.stroke_rect(3, 15, 4, 21, rs0)
    cv.vline(3, 16, 19, pal.c("red", 4))
    cv.put_rc(3, 20, "orange", 4)
    cv.hline(5, 47, 23, st1)
    cv.hline(5, 47, 24, st0)

    # 3. Twin Vertical Perforated Exhaust Stacks (`x=49..52, y=2..24`)
    for sx_e in (49, 51):
        cv.vline(sx_e, 2, 24, st5 if sx_e == 49 else st4)
        cv.vline(sx_e + 1, 2, 24, st1)
        cv.put(sx_e, 2, kr0)  # Curved exhaust mouth
        # Heat-shield rust patina & perforation dots (`y=9..17`)
        for hy in range(9, 18):
            cv.put(sx_e, hy, rs4 if hy % 2 == 0 else rs2)

    # 4. 3/4 Armored Heavy Cab (`x=53..72, y=5..24`) — Exact Porter Cab Geometry!
    # 4a. Cab Roof Rack & Amber Roof Spotlights (`x=54..64, y=4..6`)
    cv.hline(54, 63, 5, st1)
    cv.fill_rect(61, 4, 64, 6, kr0)
    cv.put_rc(64, 4, "yellow", 5)
    cv.put_rc(64, 5, "orange", 4)

    # 4b. Clear 3/4 Cab Roof Top Plane (`x=53..65, y=6..10` -> 5px top plane!)
    cv.hline(53, 64, 6, st0)
    cv.fill_rect(53, 7, 65, 9, sl3)
    cv.hline(54, 63, 7, sl4)
    cv.fill_rect(56, 8, 61, 9, rs3)  # Welded rust roof armor plate
    cv.hline(53, 65, 10, st5)  # Crisp cab brow highlight

    # 4c. Sloped 3/4 Armored Louver Windshield (`x=64..71, y=8..15`)
    ws_rows = {
        8: (64, 66),
        9: (64, 67),
        10: (65, 68),
        11: (65, 69),
        12: (65, 70),
        13: (65, 70),
        14: (65, 71),
        15: (65, 71),
    }
    for wy, (wx0, wx1) in ws_rows.items():
        for wx in range(wx0, wx1 + 1):
            if wx == wx1:
                cv.put(wx, wy, st0)
            elif wy % 2 == 0:
                # Welded horizontal steel armor louver slat!
                cv.put(wx, wy, st4 if wx == wx0 + 1 else st2)
            else:
                # Glinting armored glass behind louvers
                cv.put_rc(wx, wy, "glass", 5 if (wx - wy == 55) else 2)

    # 4d. Cab Side Door, Wire-Mesh Window & Rusted Armor Skirt (`x=53..71, y=11..24`)
    cv.fill_rect(53, 11, 70, 24, sl2)
    # Armored Cab Side Window (`x=54..63, y=11..15`) w/ diamond steel mesh!
    cv.stroke_rect(54, 11, 63, 15, kr0)
    for wy in range(12, 15):
        for wx in range(55, 63):
            if (wx + wy) % 2 == 0:
                cv.put(wx, wy, st4 if wx < 59 else st3)
            else:
                cv.put_rc(wx, wy, "glass", 4 if (wx - wy == 44) else 1)
    # Side armored wing mirror (`x=63..65, y=13..15`)
    cv.fill_rect(63, 13, 65, 15, kr0)
    cv.put(64, 14, st4)

    # 3/4 Front Hood Top Plane (`x=66..73, y=15..17`) + Terracotta Lower Door Armor (`x=53..70, y=17..23`)
    cv.fill_rect(66, 15, 72, 17, st4)
    cv.hline(66, 73, 16, st5)
    cv.put(73, 16, st0)
    cv.fill_rect(53, 17, 69, 23, rs3)
    cv.hline(53, 68, 17, rs4)
    cv.hline(55, 57, 18, kr0)  # Cab door handle
    draw_hazard_chevron_bar(cv, pal, 64, 20, 70, 22, period=4)

    # 5. Welded Steel V-Plow Battering Ram on Front Bumper (`x=70..78, y=16..27`)
    # Caged headlight slit above plow (`x=71..73, y=17..19`)
    cv.fill_rect(71, 17, 73, 19, pal.c("yellow", 5))
    cv.put_rc(72, 18, "white", 6)
    cv.vline(74, 17, 19, st0)

    # Angled forward-jutting steel wedge plow (`x=71..78, y=19..26`)
    plow_spans = {
        19: (71, 75),
        20: (71, 76),
        21: (71, 76),
        22: (70, 77),
        23: (70, 77),
        24: (70, 78),
        25: (71, 78),
        26: (72, 78),
    }
    for py, (px0, px1) in plow_spans.items():
        for px in range(px0, px1 + 1):
            if px == px1:
                # Razor-sharp sunlit steel wedge edge + jagged sawtooth points!
                cv.put(px, py, st6 if py % 2 == 0 else st0)
            elif px == px1 - 1:
                cv.put(px, py, st5 if py < 24 else rs4)
            elif px <= px0 + 2 and 20 <= py <= 24:
                # Yellow/black hazard chevron stripe on plow cheek
                cv.put(px, py, pal.c("yellow", 4) if (px + py) % 2 == 0 else kr0)
            else:
                cv.put(px, py, st2 if py < 24 else st1)
    # Rusted weld gusset bolts connecting plow to chassis
    cv.hline(69, 72, 24, rs3)
    cv.hline(71, 77, 26, st0)

    # 6. Rugged Off-Road Dual Rear Tires (`cx=14`, `cx=25`, `cy=24`) + Front Wheel (`cx=60, cy=24`)
    draw_offroad_wheel_3q(cv, pal, cx=14, cy=24, style="armored")
    draw_offroad_wheel_3q(cv, pal, cx=25, cy=24, style="rusted")
    draw_offroad_wheel_3q(cv, pal, cx=60, cy=24, style="armored")

    return cv


# =============================================================================
# 4. wl-w12-rusted-bus-shelter.png (6x2 = 96x32px, `--urban-class bus-side`)
# =============================================================================


def build_wl_w12_rusted_bus_shelter(pal: FablePalette) -> PixelCanvas:
    """Build `wl-w12-rusted-bus-shelter.png` (`96x32` px = `6x2` tiles, `--urban-class bus-side`).

    Classic yellow snout-nose school bus converted into a 3/4 fortified barricade shelter:
      - Clear ~30% 3/4 curved yellow bus roof (`x=5..78, y=4..10`) w/ 2 escape hatches,
        improvised solar/galvanized patch (`x=35..51, y=5..9`), terracotta rust & stove pipe
      - 6 fortified passenger windows (`y=12..17`) alternating riveted steel plates w/ glowing
        warm interior light slits and wire-mesh/wood barricades + red octagonal `STOP` paddle
      - Classic `yellow`/`orange` lower body w/ twin `kuro` rub-rails & weathered rust patches
      - 3/4 sloped armored windshield & dog-nose yellow hood (`x=77..92, y=8..25`)
      - Wheelless chassis resting on 2-hole concrete cinderblock piers & stacked burlap sandbags!
    """
    cv = PixelCanvas(96, 32, pal)

    yl0 = pal.c("yellow", 0)
    yl1 = pal.c("yellow", 1)
    yl2 = pal.c("yellow", 2)
    yl3 = pal.c("yellow", 3)
    yl4 = pal.c("yellow", 4)
    yl5 = pal.c("yellow", 5)

    or2 = pal.c("orange", 2)
    or3 = pal.c("orange", 3)
    or4 = pal.c("orange", 4)
    or5 = pal.c("orange", 5)

    rs1 = pal.c("terracotta", 1)
    rs2 = pal.c("terracotta", 2)
    rs3 = pal.c("terracotta", 3)
    rs4 = pal.c("terracotta", 4)

    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)

    cn0 = pal.c("concrete", 0)
    cn1 = pal.c("concrete", 1)
    cn2 = pal.c("concrete", 2)
    cn3 = pal.c("concrete", 3)
    cn4 = pal.c("concrete", 4)
    cn5 = pal.c("concrete", 5)

    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    wh5 = pal.c("white", 5)
    wh6 = pal.c("white", 6)

    # 1. Grounded 2-Step Contact Shadow (`y=27..30, x=4..93`)
    shadow_spans = [
        (27, 6, 92),
        (28, 4, 93),
        (29, 5, 93),
        (30, 7, 91),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # 2. Survivor Wood-Stove Chimney Pipe on Rear Roof (`x=11..14, y=1..6`)
    cv.vline(12, 2, 6, st4)
    cv.vline(13, 2, 6, rs2)
    cv.hline(11, 14, 1, st3)
    cv.hline(11, 14, 2, st0)

    # 3. Clear 3/4 Curved Yellow School Bus Roof (`x=5..78, y=4..10` -> 7px tall = ~30% top plane!)
    cv.hline(6, 77, 4, yl0)
    for y in range(5, 11):
        for x in range(5, 79):
            if x in (5, 78):
                cv.put(x, y, yl0 if y < 8 else yl1)
            elif y in (5, 6):
                cv.put(x, y, yl5 if y == 6 else yl4)
            elif y in (7, 8):
                cv.put(x, y, yl4)
            elif y == 9:
                cv.put(x, y, or4)
            else:
                # Crisp sunlit roof gutter brow at `y=10`!
                cv.put(x, y, yl5)

    # Transverse riveted bus roof ribs every 11px
    for rx_b in range(15, 76, 11):
        cv.vline(rx_b, 5, 9, yl2)
        cv.vline(rx_b + 1, 5, 9, yl5)

    # Sun-baked terracotta rust oxidation patches on curved yellow roof
    for rx_r, ry_r, rw_r in ((8, 7, 6), (10, 8, 5), (66, 6, 8), (68, 7, 6)):
        cv.hline(rx_r, rx_r + rw_r - 1, ry_r, rs3)
        cv.hline(rx_r + 1, rx_r + rw_r - 2, ry_r + 1, rs2)

    # Two Rooftop Emergency Escape Hatches (`x=20..27, y=5..8` & `x=57..64, y=5..8`)
    # Rear hatch (`x=20..27`): propped slightly open for survivor ventilation!
    cv.stroke_rect(20, 5, 27, 8, st1)
    cv.hline(21, 26, 5, wh6)
    cv.hline(21, 26, 6, wh5)
    cv.hline(21, 26, 7, kr0)
    # Front hatch (`x=57..64`): sealed white fiberglass lid
    cv.stroke_rect(57, 5, 64, 8, st1)
    cv.fill_rect(58, 6, 63, 7, wh5)
    cv.hline(58, 63, 6, wh6)

    # Improvised Rooftop Solar Panel & Galvanized Scrap Patch (`x=34..52, y=5..9`)
    # Galvanized corrugated scrap sheet (`x=34..42, y=5..9`)
    cv.stroke_rect(34, 5, 42, 9, st0)
    for sx_s in range(35, 42):
        cv.vline(sx_s, 6, 8, st5 if sx_s % 2 == 0 else st3)
    # Bolted rooftop dark-blue solar panel (`x=43..53, y=5..9`)
    cv.stroke_rect(43, 5, 53, 9, pal.c("coolwhite", 4))
    cv.fill_rect(44, 6, 52, 8, pal.c("navy", 2))
    cv.vline(48, 6, 8, pal.c("coolwhite", 3))
    cv.line(45, 8, 47, 6, pal.c("glass", 5))
    cv.put_rc(50, 7, "blue", 4)

    # 4. School Bus Side Body, Plated Windows & Kuro Rub-Rails (`x=4..78, y=11..24`)
    cv.fill_rect(5, 11, 78, 24, yl4)
    cv.hline(5, 78, 11, yl3)
    cv.vline(4, 6, 24, yl0)
    # Lower golden-orange shade below beltline (`y=19..24`) + twin black `kuro` rub-rails!
    cv.fill_rect(5, 19, 78, 24, or4)
    cv.hline(5, 78, 18, kr0)  # Upper rub-rail under windows
    cv.hline(5, 78, 21, kr0)  # Lower crash rub-rail
    cv.hline(5, 78, 24, yl1)

    # Rear emergency tail-lamps & rust streaks (`x=4..6, y=13..23`)
    cv.fill_rect(4, 14, 5, 16, pal.c("red", 4))
    cv.put_rc(4, 17, "orange", 5)
    for rx_s, ry_s in ((7, 19), (8, 20), (31, 19), (32, 20), (54, 19), (65, 20)):
        cv.put(rx_s, ry_s, rs3)
        cv.put(rx_s, ry_s + 1, rs2)

    # 6 Fortified Passenger Window Bays (`y=12..17`)
    win_specs = [
        (7, 15, "wood"),
        (17, 25, "steel_slit"),
        (27, 35, "mesh_glass"),
        (37, 45, "steel_slit"),
        (47, 55, "wood"),
        (57, 65, "mesh_glass"),
    ]
    for wx0, wx1, wmode in win_specs:
        cv.stroke_rect(wx0, 12, wx1, 17, kr0)
        if wmode == "steel_slit":
            # Riveted steel armor plate w/ warm glowing survivor firing/light slit!
            cv.fill_rect(wx0 + 1, 13, wx1 - 1, 16, st3)
            cv.hline(wx0 + 1, wx1 - 1, 13, st5)
            cv.hline(wx0 + 2, wx1 - 2, 14, kr0)
            cv.hline(wx0 + 3, wx1 - 3, 15, yl5)
            cv.put(wx0 + 2, 15, or4)
        elif wmode == "wood":
            # Nailed timber planks w/ warm amber interior glow peeking between boards!
            cv.fill_rect(wx0 + 1, 13, wx1 - 1, 16, pal.c("wood", 4))
            cv.hline(wx0 + 1, wx1 - 1, 13, pal.c("cedar", 5))
            cv.hline(wx0 + 1, wx1 - 1, 15, kr0)
            cv.hline(wx0 + 2, wx0 + 4, 15, yl5)
            cv.put_rc(wx1 - 2, 14, "terracotta", 3)
        else:
            # Cracked glass + diagonal steel wire mesh + warm interior lamp pinpoint
            cv.fill_rect(wx0 + 1, 13, wx1 - 1, 16, pal.c("glass", 1))
            cv.line(wx0 + 2, 16, wx0 + 5, 13, pal.c("glass", 5))
            for mx in range(wx0 + 1, wx1):
                for my in range(13, 17):
                    if (mx + my) % 2 == 0:
                        cv.put(mx, my, st3)
            cv.put(wx1 - 2, 16, yl5)

    # Bi-Fold Boarding Door (`x=70..76, y=12..24`) + Red Octagonal `STOP` Paddle (`x=66..69, y=14..17`)
    cv.stroke_rect(70, 12, 76, 24, kr0)
    cv.fill_rect(71, 13, 75, 23, st2)
    cv.vline(73, 12, 24, kr0)  # Bi-fold center seam
    cv.fill_rect(71, 13, 72, 17, pal.c("glass", 2))
    cv.fill_rect(74, 13, 75, 17, pal.c("glass", 3))
    # Red `STOP` swing-arm sign bolted beside door
    cv.fill_rect(66, 14, 69, 17, pal.c("red", 4))
    cv.hline(67, 68, 15, wh6)
    cv.put_rc(66, 14, "red", 0)
    cv.put_rc(69, 17, "red", 0)

    # 5. 3/4 Sloped Windshield & Classic Dog-Nose Engine Hood (`x=77..92, y=8..26`)
    # Sloped 3/4 armored windshield (`x=78..83, y=8..15`)
    for wy in range(8, 16):
        wx1 = 80 + (wy - 8) // 2
        for wx in range(78, wx1 + 1):
            if wx == wx1:
                cv.put(wx, wy, kr0)
            elif wy % 2 == 0:
                cv.put(wx, wy, st3)
            else:
                cv.put_rc(wx, wy, "glass", 5 if wx == 79 else 2)

    # 3/4 Snout Engine Hood (`x=79..91, y=16..24`): top plane (`y=16..18`) + side & grille (`y=19..24`)
    cv.hline(79, 90, 16, yl5)
    cv.fill_rect(79, 17, 91, 18, yl4)
    cv.hline(83, 88, 17, rs3)  # Rusted engine hood patch
    cv.put(91, 17, yl0)
    cv.fill_rect(79, 19, 90, 24, or3)
    cv.hline(79, 89, 19, yl4)
    for gx_l in (82, 84, 86):
        cv.vline(gx_l, 20, 22, rs2)  # Engine side louver vents
    # Front radiator grille & round headlight (`x=89..92, y=18..24`)
    cv.fill_rect(89, 18, 92, 24, kr0)
    cv.vline(90, 19, 23, st3)
    cv.put(89, 19, yl5)
    cv.put_rc(90, 19, "white", 6)
    # Heavy steel front bumper (`x=88..93, y=24..26`)
    cv.fill_rect(88, 24, 93, 26, st2)
    cv.hline(89, 92, 24, st4)
    cv.hline(88, 93, 26, st0)

    # 6. Wheelless Arches on 2-Hole Concrete Cinderblocks & Center Burlap Sandbag Wall!
    for wcx in (20, 72):
        # Empty dark wheel-well arch (`y=19..24`) + rusted brake drum rotor (`rs3/st3`)
        for dy in range(-5, 1):
            for dx in range(-5, 6):
                if dx * dx + dy * dy <= 26:
                    cv.put(wcx + dx, 24 + dy, kr0)
        cv.fill_rect(wcx - 2, 21, wcx + 2, 23, rs2)
        cv.put(wcx, 22, st4)
        cv.hline(wcx - 3, wcx + 3, 23, rs3)

        # Twin 3/4 Two-Hole Concrete Cinderblock Piers (`wcx-6 .. wcx+6, y=24..29`)
        for bx0 in (wcx - 6, wcx):
            bx1 = bx0 + 6
            cv.stroke_rect(bx0, 24, bx1, 29, cn0)
            cv.hline(bx0 + 1, bx1 - 1, 24, cn5)  # 3/4 top bevel of cinderblock
            cv.fill_rect(bx0 + 1, 25, bx1 - 1, 28, cn3)
            # Iconic twin dark rectangular cinderblock core holes!
            cv.fill_rect(bx0 + 1, 26, bx0 + 2, 27, kr0)
            cv.fill_rect(bx1 - 2, 26, bx1 - 1, 27, kr0)

    # 2-Course Stacked Burlap Sandbag Barricade Sealing Center Undercarriage (`x=28..64, y=22..29`)
    for bx in (31, 39, 47, 55):
        draw_burlap_sandbag(cv, pal, bx, 22, 8, 4, tone_bias=0, tie_right=True)
    for bx in (28, 36, 44, 52, 58):
        draw_burlap_sandbag(cv, pal, bx, 25, 8 if bx < 58 else 7, 5, tone_bias=1, tie_right=False)

    return cv


# =============================================================================
# 5. wl-w12-wrecked-sedan.png (4x2 = 64x32px, `--urban-class car-side`)
# =============================================================================


def build_wl_w12_wrecked_sedan(pal: FablePalette) -> PixelCanvas:
    """Build `wl-w12-wrecked-sedan.png` (`64x32` px = `4x2` tiles, `--urban-class car-side`).

    Strict `car-side` scale (`64x32` canvas, body `x=3..60` = `58px` width):
      - Sun-bleached oxidized teal-and-rust post-apocalyptic sedan facing right
      - Clear ~30% 3/4 cabin roof (`x=18..39, y=7..11`) & trunk top deck (`x=5..17, y=13..16`)
      - Propped-open 3/4 front hood (`x=41..56, y=3..12`) w/ steel prop rod (`x=54, y=6..15`)
      - Exposed rusted V8 engine block, round air filter, brass radiator top tank & orange hoses (`x=42..58, y=13..19`)
      - Spiderweb-cracked 3/4 front windshield (`x=38..45, y=8..16`) & shattered side glass
      - Squashed flat tires w/ missing hubcaps (`cx=14`, `cx=49`) & windblown desert sand drift at base!
    """
    cv = PixelCanvas(64, 32, pal)

    tl0 = pal.c("teal", 0)
    tl1 = pal.c("teal", 1)
    tl2 = pal.c("teal", 2)
    tl3 = pal.c("teal", 3)
    tl4 = pal.c("teal", 4)
    tl5 = pal.c("teal", 5)

    md3 = pal.c("midori", 3)
    md5 = pal.c("midori", 5)

    rs0 = pal.c("terracotta", 0)
    rs1 = pal.c("terracotta", 1)
    rs2 = pal.c("terracotta", 2)
    rs3 = pal.c("terracotta", 3)
    rs4 = pal.c("terracotta", 4)

    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)

    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    kr2 = pal.c("kuro", 2)

    # 1. Grounded Shadow + Sculpted Desert Sand Drift Banking Base (`x=3..60, y=25..30`)
    shadow_spans = [
        (27, 4, 59),
        (28, 3, 60),
        (29, 4, 59),
        (30, 6, 57),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # 2. Propped-Open 3/4 Front Hood (`x=40..56, y=3..12`) — Hinged at `(41, 12)` tilting up-right!
    for step_i in range(0, 16):
        hx = 41 + step_i
        hy_top = int(round(11 - step_i * 0.52))
        # Outer sunlit sun-bleached teal top edge of raised hood (`2px` thick)
        cv.put(hx, hy_top - 1, tl0 if step_i < 12 else rs0)
        cv.put(hx, hy_top, tl5 if step_i < 9 else (rs4 if step_i < 13 else tl4))
        # Shaded rusted underside of raised hood (`3px` thick) showing inner stamping ribs!
        for u_off in (1, 2, 3):
            cv.put(hx, hy_top + u_off, rs1 if (step_i + u_off) % 3 == 0 else kr1)
    cv.vline(56, 3, 6, rs0)

    # Thin steel hood prop-rod (`x=54, y=6..14`) holding hood open above radiator!
    cv.vline(54, 6, 14, st5)
    cv.vline(53, 8, 13, st1)

    # 3. Clear 3/4 Cabin Roof (`x=18..39, y=7..11`) & Trunk Deck (`x=5..17, y=13..16`)
    # 3a. 3/4 Sedan Roof Top Plane (`y=7..11`, 5px visible roof!)
    cv.hline(19, 38, 7, tl0)
    for y in range(8, 12):
        for x in range(18, 40):
            if x in (18, 39):
                cv.put(x, y, tl0)
            elif y == 11:
                # Sunlit roof brow ridge
                cv.put(x, y, tl5 if not (25 <= x <= 31) else rs4)
            elif 24 <= x <= 32 and 8 <= y <= 10:
                # Sun-burnt terracotta rust blister patch on roof center!
                cv.put(x, y, rs2 if (x in (27, 28) and y == 9) else rs3)
            else:
                cv.put(x, y, tl4 if y == 8 else md5)

    # Sloped rear C-pillar & broken backlight (`x=15..19, y=9..14`)
    cv.line(18, 8, 15, 13, tl0)
    cv.line(19, 9, 16, 13, tl3)
    cv.line(20, 10, 17, 14, pal.c("glass", 2))

    # 3b. 3/4 Trunk Top Deck (`x=5..17, y=13..16`, 4px visible top plane!)
    cv.hline(6, 16, 13, tl0)
    cv.fill_rect(5, 14, 17, 16, tl3)
    cv.hline(6, 16, 14, tl4)
    cv.fill_rect(8, 14, 12, 15, rs3)  # Trunk lid rust patch
    cv.hline(5, 17, 16, md5)
    cv.vline(4, 14, 24, tl0)

    # 4. Spiderweb-Cracked 3/4 Front Windshield (`x=38..45, y=8..16`) & Shattered Cabin Windows!
    ws_sedan = {
        8: (38, 40),
        9: (38, 41),
        10: (39, 42),
        11: (39, 43),
        12: (39, 43),
        13: (39, 44),
        14: (39, 44),
        15: (39, 45),
        16: (39, 45),
    }
    for wy, (wx0, wx1) in ws_sedan.items():
        for wx in range(wx0, wx1 + 1):
            if wx == wx1:
                cv.put(wx, wy, tl0)
            else:
                cv.put_rc(wx, wy, "glass", 2 if wx < wx1 - 1 else 3)
    # Radiating Spiderweb Impact Fracture centered at `(41, 12)`!
    cv.put_rc(41, 12, "white", 6)
    for fx, fy, g_idx in (
        (40, 10, 6), (39, 9, 5), (42, 11, 6), (43, 10, 5),
        (40, 13, 6), (39, 15, 5), (42, 13, 6), (44, 15, 5),
        (40, 12, 5), (43, 12, 5),
    ):
        cv.put_rc(fx, fy, "glass", g_idx)

    # Side Cabin Windows (`x=18..38, y=12..16`): shattered dark openings w/ jagged glass shards!
    cv.stroke_rect(18, 12, 38, 16, kr0)
    cv.fill_rect(19, 13, 37, 15, kr0)
    cv.vline(28, 12, 16, tl2)  # B-pillar
    # Jagged cyan glass shards clinging to window corners
    for gx, gy, gi in (
        (19, 13, 5), (20, 13, 4), (19, 14, 3), (26, 15, 4), (27, 15, 5),
        (30, 13, 6), (31, 13, 4), (30, 14, 4), (36, 15, 5), (37, 14, 5),
    ):
        cv.put_rc(gx, gy, "glass", gi)

    # 5. Exposed Rusted V8 Engine Bay & Brass Radiator Hoses (`x=42..59, y=13..19`)
    cv.fill_rect(42, 13, 58, 19, kr0)
    cv.hline(42, 58, 13, st1)
    # Cast-iron rusted V8 block & round air-cleaner housing (`x=44..51, y=14..18`)
    cv.fill_rect(44, 15, 51, 18, rs2)
    cv.hline(45, 50, 14, st4)  # Round chrome/steel air cleaner lid
    cv.hline(45, 50, 15, st2)
    cv.put(47, 14, rs3)
    # Corroded Brass Radiator Tank & Cap at nose (`x=55..58, y=14..18`)
    cv.fill_rect(56, 14, 58, 18, pal.c("brass", 2))
    cv.hline(56, 58, 14, pal.c("brass", 4))
    cv.put_rc(57, 13, "brass", 5)  # Radiator pressure cap
    # Curved Copper/Orange Coolant Hoses & Salvaged Blue Battery Stub
    cv.line(51, 15, 55, 15, pal.c("orange", 4))
    cv.line(51, 17, 55, 17, pal.c("red", 3))
    cv.fill_rect(42, 16, 43, 18, pal.c("blue", 3))

    # 6. Lower Sun-Bleached Teal Body, Rust Doors, Bumpers & Flat Steel Wheels (`x=3..60, y=17..26`)
    cv.fill_rect(5, 17, 57, 24, tl2)
    cv.hline(5, 42, 17, md5)  # Sunlit beltline crease along trunk & doors
    cv.hline(43, 56, 19, tl3)  # Cut-down front fender top edge below open engine bay
    # Vertical door seams (`x=18, 28, 41`) & recessed door handles
    for dx_s in (18, 28, 41):
        cv.vline(dx_s, 17, 23, tl0)
    cv.hline(20, 21, 18, st4)
    cv.hline(30, 31, 18, st4)

    # Heavy Terracotta Rust Perforation along Door Bottoms & Rocker Sill (`y=20..24`)
    for rx0, rx1 in ((19, 26), (30, 39), (42, 46)):
        cv.fill_rect(rx0, 21, rx1, 23, rs2)
        cv.hline(rx0 + 1, rx1 - 1, 20, rs3)
    cv.hline(5, 56, 24, rs1)

    # Broken Rear Taillight (`x=4..5, y=17..20`), Rear Bumper (`x=3..6, y=22..24`) & Dangling Front Grille/Bumper (`x=56..60, y=19..25`)
    cv.fill_rect(4, 17, 5, 19, pal.c("red", 3))
    cv.put_rc(4, 18, "red", 4)
    cv.fill_rect(3, 22, 6, 24, st2)
    cv.hline(3, 6, 22, st4)
    # Crooked front grille & hanging steel bumper
    cv.fill_rect(57, 19, 59, 22, kr1)
    cv.put(58, 20, pal.c("glass", 4))  # Cracked single headlight
    cv.fill_rect(56, 23, 60, 25, st2)
    cv.hline(57, 60, 23, st4)
    cv.put(60, 25, st0)

    # Squashed Flat Hubcapless Tires (`cx=13` rear, `cx=49` front, `cy=24`)
    for wcx in (13, 49):
        # Dark wheel arch cutout (`y=19..24`)
        for dy in range(-4, 1):
            for dx in range(-5, 6):
                if dx * dx + dy * dy <= 22:
                    cv.put(wcx + dx, 24 + dy, kr0)
        # Squashed flat rubber tire (`w=9, h=7` w/ bulging flat bottom at `y=26..27`)
        cv.fill_rect(wcx - 4, 21, wcx + 4, 26, kr1)
        cv.hline(wcx - 5, wcx + 5, 26, kr0)  # Bulging deflated tire sidewall!
        cv.hline(wcx - 3, wcx + 3, 21, kr2)
        # Bare rusted 5-lug steel wheel rim (missing hubcap!)
        cv.fill_rect(wcx - 2, 22, wcx + 2, 25, rs2 if wcx == 13 else st2)
        cv.put(wcx, 23, kr0)
        cv.put(wcx - 1, 22, st4)
        cv.put(wcx + 1, 24, st3)

    # Windblown Desert Sand Drift Mounds Banking Against Flat Tires & Chassis (`y=25..29`)
    sand_mounds = [
        (6, 27, 19, 29, 3),
        (17, 25, 34, 29, 4),
        (22, 26, 30, 28, 5),
        (33, 26, 46, 29, 3),
        (44, 26, 58, 29, 4),
    ]
    for sx0, sy0, sx1, sy1, hi_c in sand_mounds:
        for sy in range(sy0, sy1 + 1):
            for sx in range(sx0, sx1 + 1):
                if (sx in (sx0, sx1)) and sy == sy0:
                    continue
                if sy == sy0:
                    cv.put_rc(sx, sy, "tan", hi_c)
                elif sy == sy1:
                    cv.put_rc(sx, sy, "earth", 1)
                else:
                    cv.put_rc(sx, sy, "earth", 4 if (sx + sy) % 3 != 0 else 3)

    return cv


# =============================================================================
# 6. wl-w12-sniper-watchtower.png (3x5 = 48x80px — 철골 모래주머니 감시 망루)
# =============================================================================


def build_wl_w12_sniper_watchtower(pal: FablePalette) -> PixelCanvas:
    """Build `wl-w12-sniper-watchtower.png` (`48x80` px = `3x5` tiles).

    Tall cross-braced rusted steel-scaffolding sniper watchtower:
      - 4 3/4 concrete pier footers (`x=5..42, y=68..77`) + base stabilizer sandbags
      - 2-bay 3/4 4-column rusted steel scaffolding (`x=7..40, y=35..73`) w/ front & rear X-braces
      - Chipped safety-yellow/steel vertical access ladder (`x=20..27, y=35..74`)
      - Elevated 3/4 heavy timber plank platform (`x=3..44, y=26..35`)
      - 3/4 wrap-around burlap sandbag parapet (`x=4..43, y=19..31`) w/ scoped sniper rifle barrel
      - Draped tattered woodland/wasteland camo netting strip (`moss`/`foliage`, `x=5..36, y=31..41`)
      - Slanted 3/4 corrugated tin & rust sun-roof (`x=2..45, y=3..15`, ~32% top plane) + red wind flag
      - Mounted swiveling halogen searchlight (`x=35..46, y=15..23`) w/ glowing yellow/coolwhite lens!
    """
    cv = PixelCanvas(48, 80, pal)

    st0 = pal.c("steel", 0)
    st1 = pal.c("steel", 1)
    st2 = pal.c("steel", 2)
    st3 = pal.c("steel", 3)
    st4 = pal.c("steel", 4)
    st5 = pal.c("steel", 5)
    st6 = pal.c("steel", 6)

    rs0 = pal.c("terracotta", 0)
    rs1 = pal.c("terracotta", 1)
    rs2 = pal.c("terracotta", 2)
    rs3 = pal.c("terracotta", 3)
    rs4 = pal.c("terracotta", 4)
    rs5 = pal.c("terracotta", 5)

    cn0 = pal.c("concrete", 0)
    cn2 = pal.c("concrete", 2)
    cn3 = pal.c("concrete", 3)
    cn4 = pal.c("concrete", 4)
    cn5 = pal.c("concrete", 5)

    wd0 = pal.c("wood", 0)
    wd1 = pal.c("wood", 1)
    wd3 = pal.c("wood", 3)
    wd4 = pal.c("wood", 4)
    wd5 = pal.c("wood", 5)
    cd5 = pal.c("cedar", 5)

    ms0 = pal.c("moss", 0)
    ms1 = pal.c("moss", 1)
    ms2 = pal.c("moss", 2)
    ms3 = pal.c("moss", 3)
    ms4 = pal.c("moss", 4)

    kr0 = pal.c("kuro", 0)
    kr1 = pal.c("kuro", 1)
    kr2 = pal.c("kuro", 2)

    # -------------------------------------------------------------------------
    # 1. Grounded Contact Shadow & 4 3/4 Concrete Pier Footings (`x=4..44, y=68..78`)
    # -------------------------------------------------------------------------
    shadow_spans = [
        (75, 6, 43),
        (76, 4, 44),
        (77, 5, 44),
        (78, 7, 42),
    ]
    draw_grounded_shadow_spans(cv, shadow_spans, pal.c("asphalt", 1), pal.c("asphalt", 0))

    # Rear-left (`x=10..15, y=68..73`) & Rear-right (`x=32..37, y=68..73`) recessed concrete footings
    for rfx in (10, 32):
        cv.stroke_rect(rfx, 68, rfx + 5, 73, cn0)
        cv.hline(rfx + 1, rfx + 4, 69, cn4)
        cv.fill_rect(rfx + 1, 70, rfx + 4, 72, cn2)

    # -------------------------------------------------------------------------
    # 2. 3/4 4-Column Cross-Braced Rusted Steel Scaffolding (`x=7..40, y=35..73`)
    # -------------------------------------------------------------------------
    # 2a. Recessed Rear Scaffolding Columns (`x=12..13` & `x=34..35`) + Rear X-Braces
    for rcx in (12, 34):
        cv.vline(rcx, 35, 69, st0)
        cv.vline(rcx + 1, 35, 69, st2)
    # Rear bay diagonal braces in deep shadow (`st1`)
    cv.line(13, 36, 34, 51, st1)
    cv.line(34, 36, 13, 51, st1)
    cv.line(13, 53, 34, 67, st1)
    cv.line(34, 53, 13, 67, st1)
    # Side depth ledgers connecting front & rear columns (`x=9..12` & `x=35..38`)
    for ly in (36, 51, 65):
        cv.hline(9, 12, ly, st2)
        cv.hline(35, 38, ly, st1)

    # 2b. Vertical Chipped-Yellow/Steel Access Ladder (`x=20..27, y=35..74`)
    for lx_r in (20, 26):
        cv.vline(lx_r, 35, 74, st0)
        for ly_r in range(35, 75):
            # Chipped safety-yellow & rust paint over steel side rails
            if ly_r % 7 in (2, 3):
                cv.put(lx_r + 1, ly_r, rs3)
            elif ly_r % 5 == 0:
                cv.put(lx_r + 1, ly_r, st4)
            else:
                cv.put_rc(lx_r + 1, ly_r, "yellow", 3 if lx_r == 20 else 2)
    # Crisp non-slip steel ladder rungs every 4px
    for rung_y in range(38, 74, 4):
        cv.hline(21, 26, rung_y, st5)
        cv.hline(21, 26, rung_y + 1, st0)

    # 2c. Front Scaffolding X-Cross Braces (`y=36..51` upper bay, `y=53..67` lower bay)
    cv.line(9, 37, 38, 50, st2)
    cv.line(9, 38, 38, 51, st0)
    cv.line(38, 37, 9, 50, st4)
    cv.line(9, 53, 38, 66, st2)
    cv.line(38, 53, 9, 66, st4)
    # Bolted center X-gusset plates (`x=22..25, y=43..44` & `y=59..60`)
    for gy_c in (43, 59):
        cv.fill_rect(22, gy_c, 25, gy_c + 1, rs3)
        cv.put(23, gy_c, st5)

    # 2d. Front-Left (`x=7..9`) & Front-Right (`x=38..40`) Heavy Rusted Steel Columns + Horizontal Ledgers
    for fcx in (7, 38):
        cv.vline(fcx, 35, 71, st0)
        cv.vline(fcx + 2, 35, 71, st0)
        for fy in range(35, 72):
            if fy % 11 in (4, 5, 6):
                cv.put(fcx + 1, fy, rs4 if fcx == 7 else rs3)
            else:
                cv.put(fcx + 1, fy, st4 if fcx == 7 else st3)

    # Horizontal Steel Ledger Beams & Bolted Corner Gussets (`y=51..52` & `y=66..67`)
    for hy_l in (51, 66):
        cv.hline(7, 40, hy_l, st4)
        cv.hline(7, 40, hy_l + 1, st1)
        cv.fill_rect(8, hy_l - 1, 10, hy_l + 1, rs3)
        cv.fill_rect(37, hy_l - 1, 39, hy_l + 1, rs2)
        cv.put(9, hy_l, st5)
        cv.put(38, hy_l, st5)

    # Front Concrete Pier Footings (`x=5..12, y=71..77` & `x=35..42, y=71..77`) + Base Sandbags!
    for ffx in (5, 35):
        cv.stroke_rect(ffx, 71, ffx + 7, 77, cn0)
        cv.hline(ffx + 1, ffx + 6, 71, cn5)
        cv.hline(ffx + 1, ffx + 6, 72, cn4)
        cv.fill_rect(ffx + 1, 73, ffx + 6, 76, cn3)
        # Steel column baseplate & anchor bolts
        cv.hline(ffx + 2, ffx + 5, 71, st3)
    draw_burlap_sandbag(cv, pal, 12, 72, 8, 5, tone_bias=0, tie_right=True)
    draw_burlap_sandbag(cv, pal, 28, 72, 8, 5, tone_bias=1, tie_right=False)

    # -------------------------------------------------------------------------
    # 3. Elevated 3/4 Timber Plank Platform (`x=3..44, y=26..35`)
    # -------------------------------------------------------------------------
    # Cantilevered rusted steel support I-beam joists (`y=34..35`)
    cv.hline(4, 43, 34, rs3)
    cv.hline(5, 42, 35, st0)
    for jx in (8, 16, 24, 31, 39):
        cv.fill_rect(jx, 34, jx + 1, 35, st4)

    # 3/4 Timber Plank Deck (`y=26..33`, visible top planks + front plank end-grain at `y=32..33`)
    for y in range(26, 32):
        inset = (31 - y) // 2
        lx = 3 + inset
        rx = 44 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 26:
                cv.put(x, y, wd0)
            elif (x + (y % 2) * 4) % 7 == 0:
                cv.put(x, y, wd1)
            else:
                cv.put(x, y, cd5 if y <= 28 else wd4)
    # Front vertical plank fascia (`y=32..33`)
    cv.hline(3, 44, 32, wd5)
    cv.hline(3, 44, 33, wd0)
    for px_j in range(9, 42, 6):
        cv.vline(px_j, 32, 33, wd1)

    # -------------------------------------------------------------------------
    # 4. Ringed Stacked Burlap Sandbag Parapet, Sniper Rifle & Draped Camo Netting!
    # -------------------------------------------------------------------------
    # Back & side sandbag walls (`y=20..25`) framing dark interior sniper nest (`x=10..37, y=21..26`)
    cv.fill_rect(9, 20, 38, 26, wd1)
    draw_burlap_sandbag(cv, pal, 6, 20, 8, 4, tone_bias=-1, tie_right=True)
    draw_burlap_sandbag(cv, pal, 34, 20, 8, 4, tone_bias=-1, tie_right=False)
    draw_burlap_sandbag(cv, pal, 5, 23, 8, 4, tone_bias=0, tie_right=False)
    draw_burlap_sandbag(cv, pal, 35, 23, 8, 4, tie_right=True)

    # Front 2-Course Stacked Burlap Sandbag Breastwork (`y=24..31`) w/ Center Sniper Embrasure (`x=20..27`)!
    # Upper front sandbag course (`y=24..27`, leaving `x=20..26` open for rifle!)
    draw_burlap_sandbag(cv, pal, 5, 24, 8, 4, tone_bias=1, tie_right=True)
    draw_burlap_sandbag(cv, pal, 13, 24, 7, 4, tone_bias=0, tie_right=True)
    draw_burlap_sandbag(cv, pal, 27, 24, 8, 4, tone_bias=1, tie_right=False)
    draw_burlap_sandbag(cv, pal, 35, 24, 8, 4, tone_bias=0, tie_right=False)
    # Lower front sandbag course (`y=28..31`, full width across platform!)
    for bx in (4, 12, 20, 28, 36):
        draw_burlap_sandbag(cv, pal, bx, 28, 8, 4, tone_bias=0 if (bx // 8) % 2 == 0 else 1)

    # Long Scoped Sniper Rifle Barrel & Bipod Resting in Embrasure (`x=18..26, y=23..30`)
    cv.fill_rect(20, 23, 24, 25, kr2)  # Receiver & optic scope (`glass[5]` lens glint!)
    cv.put_rc(21, 23, "glass", 5)
    # Angled dark-steel rifle barrel + muzzle brake projecting forward-down (`(22, 25) -> (28, 30)`)
    cv.line(21, 24, 28, 30, kr0)
    cv.line(22, 24, 29, 30, st4)
    cv.put(29, 30, st6)  # Muzzle glint
    # Folding bipod legs resting on lower sandbag (`x=23, x=26, y=27..28`)
    cv.put(23, 27, st2)
    cv.put(26, 27, st2)

    # Draped Perforated Woodland Camo Netting Strip (`moss[0..4]` + `foliage[2]`, `x=5..35, y=31..40`)!
    camo_spans = {
        31: (5, 34),
        32: (5, 35),
        33: (6, 34),
        34: (6, 32),
        35: (7, 29),
        36: (8, 25),
        37: (9, 20),
        38: (10, 16),
        39: (11, 14),
    }
    for cy_n, (cx0, cx1) in camo_spans.items():
        for cx_n in range(cx0, cx1 + 1):
            # Scalloped ragged bottom silhouette + perforated camo net holes
            wave = (cx_n * 3 + cy_n * 5) % 7
            if cy_n >= 35 and wave in (0, 1):
                continue
            if (cx_n + cy_n) % 4 == 0 and cy_n >= 33:
                continue  # Perforated mesh cutout showing scaffolding behind!
            if cx_n in (cx0, cx1) or cy_n == 39:
                cv.put(cx_n, cy_n, ms0)
            elif wave in (2, 3):
                cv.put(cx_n, cy_n, ms4 if cy_n <= 34 else ms3)
            elif wave == 4:
                cv.put_rc(cx_n, cy_n, "foliage", 2)
            else:
                cv.put(cx_n, cy_n, ms2 if cy_n <= 35 else ms1)

    # -------------------------------------------------------------------------
    # 5. Roof Posts, Slanted 3/4 Corrugated Tin Sun-Roof & Swiveling Searchlight!
    # -------------------------------------------------------------------------
    # Rear (`x=11, 36`) & Front (`x=7..8, 39..40`) steel angle-iron canopy posts (`y=15..24`)
    cv.vline(11, 15, 20, st1)
    cv.vline(36, 15, 20, st1)
    for fpx in (7, 39):
        cv.vline(fpx, 15, 24, st0)
        cv.vline(fpx + 1, 15, 24, st4 if fpx == 7 else rs3)

    # Tattered Crimson Wind-Sock / Flag + Whip Radio Antenna (`y=1..5`)
    cv.vline(9, 1, 4, st3)
    cv.hline(10, 16, 1, pal.c("red", 4))
    cv.hline(10, 18, 2, pal.c("red", 3))
    cv.hline(10, 15, 3, pal.c("red", 1))
    cv.vline(38, 1, 4, st4)
    cv.put_rc(38, 1, "orange", 5)

    # Slanted 3/4 Corrugated Tin & Terracotta-Rust Sun-Roof (`x=2..45, y=4..15` -> 12px 3/4 roof plane!)
    for y in range(4, 15):
        # Foreshortened trapezoid: `x=6..41` at top ridge (`y=4`) -> `x=2..45` at front eaves (`y=14`)
        spread = (y - 4) * 4 // 10
        lx = 6 - spread
        rx = 41 + spread
        for x in range(lx, rx + 1):
            if y == 4 or x in (lx, rx):
                cv.put(x, y, st0)
            elif y == 5:
                # Sunlit upper ridge flashing
                cv.put_rc(x, y, "coolwhite", 5 if x < 30 else 4)
            else:
                rib = (x - lx) % 3
                is_rust_sheet = (15 <= x <= 26 and y >= 6)
                if is_rust_sheet:
                    if rib == 0:
                        cv.put(x, y, rs5 if y < 10 else rs4)
                    elif rib == 1:
                        cv.put(x, y, rs3)
                    else:
                        cv.put(x, y, rs1)
                else:
                    if rib == 0:
                        cv.put(x, y, st6 if y < 9 else st5)
                    elif rib == 1:
                        cv.put(x, y, st4 if y < 11 else st3)
                    else:
                        cv.put(x, y, st2)

    # Scalloped corrugated front eaves lip (`y=15`) + cast roof shadow (`y=16`)
    for x in range(2, 46):
        cv.put(x, 15, st4 if (x % 3 == 0) else st0)
    cv.hline(7, 40, 16, kr0)

    # Mounted Swiveling Halogen Searchlight (`x=34..46, y=15..24`)!
    # Steel swivel U-bracket bolted to front-right roof post (`x=38..40, y=21..24`)
    cv.hline(38, 41, 23, st3)
    cv.vline(40, 21, 23, st4)
    cv.vline(41, 21, 23, st0)

    # Cylindrical dark-steel searchlight drum (`x=34..40, y=16..21`)
    cv.stroke_rect(34, 16, 40, 21, kr0)
    cv.fill_rect(35, 17, 39, 20, kr2)
    cv.hline(35, 39, 17, st4)  # Sunlit top drum highlight
    cv.vline(36, 17, 20, st1)  # Cooling fin groove
    cv.vline(38, 17, 20, st1)

    # Radiant Angled Halogen Lens Face (`x=39..45, y=15..22`) — Glowing `coolwhite` + `yellow`!
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 > 11:
                continue
            px, py = 42 + dx, 18 + dy
            if d2 >= 7:
                cv.put_rc(px, py, "yellow", 2 if dy > 0 else 3)
            elif d2 >= 3:
                cv.put_rc(px, py, "yellow", 4 if dy > 0 else 5)
            else:
                cv.put_rc(px, py, "coolwhite", 5)
    cv.put_rc(42, 18, "white", 6)

    return cv


# =============================================================================
# Batch Registry, Self-Verification & CLI Output
# =============================================================================


@dataclass(frozen=True)
class SpriteJob:
    filename: str
    expected_w: int
    expected_h: int
    urban_class: str | None
    builder_name: str


SPRITE_JOBS: tuple[SpriteJob, ...] = (
    SpriteJob("wl-w12-wind-solar-station.png", 80, 96, None, "build_wl_w12_wind_solar_station"),
    SpriteJob("wl-w12-scrap-gatehouse.png", 96, 64, None, "build_wl_w12_scrap_gatehouse"),
    SpriteJob("wl-w12-armored-rig-truck.png", 80, 32, "truck-side", "build_wl_w12_armored_rig_truck"),
    SpriteJob("wl-w12-rusted-bus-shelter.png", 96, 32, "bus-side", "build_wl_w12_rusted_bus_shelter"),
    SpriteJob("wl-w12-wrecked-sedan.png", 64, 32, "car-side", "build_wl_w12_wrecked_sedan"),
    SpriteJob("wl-w12-sniper-watchtower.png", 48, 80, None, "build_wl_w12_sniper_watchtower"),
)


def validate_image_strict(im: Image.Image, pal: FablePalette, job: SpriteJob) -> tuple[int, int]:
    """Assert dimensions, zero palette violations, zero alpha violations, and zero `#000000`."""
    if im.size != (job.expected_w, job.expected_h):
        raise AssertionError(f"{job.filename}: expected {job.expected_w}x{job.expected_h}, got {im.size}")
    opaque = 0
    colors: set[RGB] = set()
    data = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    for idx, (r, g, b, a) in enumerate(data):
        if a not in (0, 255):
            raise AssertionError(f"{job.filename}: alpha violation a={a} at pixel index {idx}")
        if a == 255:
            opaque += 1
            rgb = (r, g, b)
            if rgb == (0, 0, 0):
                raise AssertionError(f"{job.filename}: forbidden pure black #000000 at pixel index {idx}")
            if rgb not in pal.allowed_rgb:
                raise AssertionError(f"{job.filename}: palette violation {rgb} at pixel index {idx}")
            colors.add(rgb)
    if opaque == 0:
        raise AssertionError(f"{job.filename}: sprite has 0 opaque pixels")
    return opaque, len(colors)


def generate_all(out_dir: Path, palette_path: Path, emit_x4: bool = False) -> None:
    pal = FablePalette(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    builders = {
        "build_wl_w12_wind_solar_station": build_wl_w12_wind_solar_station,
        "build_wl_w12_scrap_gatehouse": build_wl_w12_scrap_gatehouse,
        "build_wl_w12_armored_rig_truck": build_wl_w12_armored_rig_truck,
        "build_wl_w12_rusted_bus_shelter": build_wl_w12_rusted_bus_shelter,
        "build_wl_w12_wrecked_sedan": build_wl_w12_wrecked_sedan,
        "build_wl_w12_sniper_watchtower": build_wl_w12_sniper_watchtower,
    }
    for job in SPRITE_JOBS:
        cv = builders[job.builder_name](pal)
        im = cv.to_image()
        opaque, n_cols = validate_image_strict(im, pal, job)
        out_path = out_dir / job.filename
        im.save(out_path, format="PNG")
        if emit_x4:
            x4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
            x4.save(out_dir / f"{out_path.stem}-x4.png", format="PNG")
        u_tag = f" [urban={job.urban_class}]" if job.urban_class else ""
        print(f"[GENERATED] {job.filename:34s} {im.width:3d}x{im.height:<3d} opaque={opaque:4d} colors={n_cols:2d}{u_tag}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate G43 wasteland-ruins Gold Standard sprites")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_STAGE_DIR, help="Staging output directory")
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH, help="Locked wasteland-ruins.json path")
    parser.add_argument("--x4", action="store_true", help="Also save 4x NEAREST preview PNGs")
    args = parser.parse_args()
    generate_all(args.out_dir, args.palette, emit_x4=args.x4)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
